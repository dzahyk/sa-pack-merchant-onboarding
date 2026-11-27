#!/usr/bin/env python3
"""Mock API Merchant Onboarding (prototipe tipis, data di memori).

Simulated engagement by one person, fictional client, no real client.
Prototipe tipis untuk eksperimen, bukan sistem produksi.

Pemakaian: python3 server.py 8081 [--auto-verify]
"""
import hashlib
import ipaddress
import json
import re
import secrets
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

# ---------------------------------------------------------------- konstanta
ROLES = {"OWNER", "DEVELOPER", "REVIEWER", "COMPLIANCE", "ADMIN"}
DOC_TYPES = ["OWNER_ID", "TAX_ID", "BANK_PROOF", "DEED_OR_STATEMENT", "BENEFICIAL_OWNER_DECL"]
BASE_REQUIRED_DOCS = ["OWNER_ID", "TAX_ID", "BANK_PROOF", "DEED_OR_STATEMENT"]
ENTITY_TYPES = {"PT", "CV", "PERORANGAN"}
HIGH_CATEGORIES = {"HIGH_VALUE_DIGITAL", "MONEY_TRANSFER", "CRYPTO_RELATED"}
CONTENT_TYPES = {"application/pdf", "image/jpeg", "image/png"}
MAX_FILE_BYTES = 5 * 1024 * 1024
HIGH_VOLUME = 5_000_000_000
MEDIUM_VOLUME = 500_000_000
MAX_REVISIONS = 3
CLAIM_TIMEOUT = 4 * 3600
EXPIRY_AFTER = 14 * 86400
REAPPLY_AFTER = 30 * 86400
KEY_GRACE = 24 * 3600
MAX_BANK_UNAVAILABLE = 3

LOCK = threading.RLock()
AUTO_VERIFY = False


class ApiError(Exception):
    def __init__(self, status, code, message, **extra):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.extra = extra


# ------------------------------------------------------------------- state
class State:
    def __init__(self):
        self.clock_offset = 0.0
        self.verified_users = set()
        self.merchants = {}
        self.applications = {}
        self.audit = []
        self.app_seq = 0
        self.key_seq = 0


S = State()


def now():
    return time.time() + S.clock_offset


def audit(event, **data):
    S.audit.append({"seq": len(S.audit) + 1, "at": now(), "event": event, **data})


# ------------------------------------------------------------------ helper
def is_verified(uid):
    return AUTO_VERIFY or uid in S.verified_users


def parse_auth(headers):
    h = headers.get("Authorization", "")
    if not h.startswith("Bearer "):
        raise ApiError(401, "UNAUTHORIZED", "Header Authorization Bearer ROLE:USER_ID diperlukan")
    token = h[len("Bearer "):].strip()
    role, sep, uid = token.partition(":")
    if not sep or role not in ROLES or not uid.strip():
        raise ApiError(401, "UNAUTHORIZED", "Token tidak valid")
    return role, uid.strip()


def need_role(auth, *roles):
    if auth[0] not in roles:
        raise ApiError(403, "FORBIDDEN", "Peran %s tidak berhak melakukan aksi ini" % auth[0])


def get_merchant(mid, auth=None):
    m = S.merchants.get(mid)
    if m is None and auth and auth[0] == "OWNER" and mid == "mer-" + auth[1]:
        m = {"id": mid, "ownerId": auth[1], "developers": set(), "status": "PENDING",
             "apiKeys": [], "webhook": None}
        S.merchants[mid] = m
    if m is None:
        raise ApiError(404, "NOT_FOUND", "Merchant tidak ditemukan")
    return m


def ensure_own_merchant(uid):
    return get_merchant("mer-" + uid, ("OWNER", uid))


def merchant_access(m, auth, owner_only=False):
    role, uid = auth
    if role == "OWNER" and m["ownerId"] == uid:
        return
    if role == "DEVELOPER" and not owner_only and uid in m["developers"]:
        return
    raise ApiError(403, "FORBIDDEN", "Tidak berhak mengakses merchant ini")


def refresh(app):
    """Transisi berbasis waktu dievaluasi saat pengajuan diakses."""
    t = now()
    if app["status"] == "IN_REVIEW" and t - app["lastActivity"] > CLAIM_TIMEOUT:
        app["status"] = "SUBMITTED"
        app["claimedBy"] = None
        audit("CLAIM_RELEASED", applicationId=app["id"])
    if app["status"] == "NEEDS_REVISION" and t - app["revisionRequestedAt"] > EXPIRY_AFTER:
        app["status"] = "EXPIRED"
        audit("STATUS_CHANGED", applicationId=app["id"], to="EXPIRED")


def get_app(aid):
    app = S.applications.get(aid)
    if app is None:
        raise ApiError(404, "NOT_FOUND", "Pengajuan tidak ditemukan")
    refresh(app)
    return app


def app_view(app):
    docs = []
    for dt in DOC_TYPES:
        d = app["documents"].get(dt)
        if d:
            docs.append({"docType": dt, "fileName": d["fileName"],
                         "reviewResult": d["reviewResult"], "reviewReason": d["reviewReason"]})
    return {
        "id": app["id"],
        "merchantId": app["merchantId"],
        "status": app["status"],
        "riskTier": app["riskTier"],
        "revisionCount": app["revisionCount"],
        "claimedBy": app["claimedBy"],
        "profile": app["profile"],
        "documents": docs,
    }


def set_status(app, new, actor=None):
    old = app["status"]
    app["status"] = new
    audit("STATUS_CHANGED", applicationId=app["id"], **{"from": old}, to=new, actor=actor)


def compute_risk(p):
    vol = p["expectedMonthlyVolume"]
    if p["businessCategory"].upper() in HIGH_CATEGORIES or vol >= HIGH_VOLUME:
        return "HIGH"
    if vol >= MEDIUM_VOLUME:
        return "MEDIUM"
    return "LOW"


def required_docs(tier):
    return BASE_REQUIRED_DOCS + (["BENEFICIAL_OWNER_DECL"] if tier == "HIGH" else [])


def is_nonempty_str(v):
    return isinstance(v, str) and v.strip() != ""


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def need_object(body):
    if not isinstance(body, dict):
        raise ApiError(422, "VALIDATION_ERROR", "Body harus berupa objek JSON")
    return body


# --------------------------------------------------------------- endpoints
def create_application(auth, body):
    need_role(auth, "OWNER")
    if not is_verified(auth[1]):
        raise ApiError(403, "FORBIDDEN", "Email belum terverifikasi")
    m = ensure_own_merchant(auth[1])
    for a in S.applications.values():
        if a["merchantId"] != m["id"]:
            continue
        refresh(a)
        if a["status"] == "REJECTED":
            if a["rejectReasonCode"] == "FRAUDULENT_DOCUMENT":
                raise ApiError(409, "STATE_CONFLICT",
                               "Pengajuan ulang tidak diizinkan (FRAUDULENT_DOCUMENT)")
            if now() - a["rejectedAt"] < REAPPLY_AFTER:
                raise ApiError(409, "STATE_CONFLICT",
                               "Pengajuan ulang baru boleh setelah 30 hari sejak penolakan")
        elif a["status"] != "EXPIRED":
            raise ApiError(409, "STATE_CONFLICT", "Sudah ada pengajuan aktif untuk merchant ini")
    S.app_seq += 1
    app = {
        "id": "app-%d" % S.app_seq, "merchantId": m["id"], "status": "DRAFT", "riskTier": None,
        "riskOverridden": False, "revisionCount": 0, "claimedBy": None, "profile": None,
        "documents": {}, "lastActivity": now(), "revisionRequestedAt": None,
        "approvedBy": None, "rejectedAt": None, "rejectReasonCode": None,
        "bankAttempts": 0, "manualBankReview": False,
    }
    S.applications[app["id"]] = app
    audit("APPLICATION_CREATED", applicationId=app["id"], actor=auth[1])
    return 201, app_view(app)


def view_application(auth, aid):
    app = get_app(aid)
    role, uid = auth
    if role in ("OWNER", "DEVELOPER"):
        merchant_access(S.merchants[app["merchantId"]], auth)
    elif role not in ("REVIEWER", "COMPLIANCE"):
        raise ApiError(403, "FORBIDDEN", "Peran tidak berhak melihat pengajuan")
    return 200, app_view(app)


def owner_app(auth, aid):
    need_role(auth, "OWNER")
    app = get_app(aid)
    merchant_access(S.merchants[app["merchantId"]], auth, owner_only=True)
    return app


def put_profile(auth, aid, body):
    app = owner_app(auth, aid)
    if app["status"] not in ("DRAFT", "NEEDS_REVISION"):
        raise ApiError(409, "STATE_CONFLICT", "Profil hanya dapat diubah saat DRAFT atau NEEDS_REVISION")
    body = need_object(body)
    bad = []
    for f in ("businessName", "businessCategory", "address", "contact"):
        if not is_nonempty_str(body.get(f)):
            bad.append(f)
    if body.get("entityType") not in ENTITY_TYPES:
        bad.append("entityType")
    v = body.get("expectedMonthlyVolume")
    if not is_int(v) or v < 0:
        bad.append("expectedMonthlyVolume")
    if bad:
        raise ApiError(422, "VALIDATION_ERROR", "Field tidak valid: " + ", ".join(bad), missing=bad)
    app["profile"] = {k: body[k] for k in ("businessName", "entityType", "businessCategory",
                                           "expectedMonthlyVolume", "address", "contact")}
    app["lastActivity"] = now()
    audit("PROFILE_UPDATED", applicationId=aid, actor=auth[1])
    return 200, app_view(app)


def put_document(auth, aid, doc_type, body):
    app = owner_app(auth, aid)
    if doc_type not in DOC_TYPES:
        raise ApiError(422, "VALIDATION_ERROR", "docType tidak dikenal")
    if app["status"] not in ("DRAFT", "NEEDS_REVISION"):
        raise ApiError(409, "STATE_CONFLICT", "Dokumen hanya dapat diubah saat DRAFT atau NEEDS_REVISION")
    body = need_object(body)
    if not is_nonempty_str(body.get("fileName")):
        raise ApiError(422, "VALIDATION_ERROR", "fileName wajib diisi")
    if not is_nonempty_str(body.get("contentType")):
        raise ApiError(422, "VALIDATION_ERROR", "contentType wajib diisi")
    size = body.get("sizeBytes")
    if not is_int(size) or size < 1:
        raise ApiError(422, "VALIDATION_ERROR", "sizeBytes harus bilangan bulat >= 1")
    if body["contentType"] not in CONTENT_TYPES:
        raise ApiError(415, "UNSUPPORTED_MEDIA_TYPE", "Hanya PDF, JPG, atau PNG")
    if size > MAX_FILE_BYTES:
        raise ApiError(413, "FILE_TOO_LARGE", "Ukuran berkas maksimal 5 MB")
    app["documents"][doc_type] = {"fileName": body["fileName"], "contentType": body["contentType"],
                                  "sizeBytes": size, "reviewResult": None, "reviewReason": None}
    app["lastActivity"] = now()
    audit("DOCUMENT_UPLOADED", applicationId=aid, docType=doc_type, actor=auth[1])
    return 200, app_view(app)


def submit(auth, aid):
    app = owner_app(auth, aid)
    if app["status"] not in ("DRAFT", "NEEDS_REVISION"):
        raise ApiError(409, "STATE_CONFLICT", "Pengajuan tidak dalam status yang dapat disubmit")
    if app["profile"] is None:
        raise ApiError(422, "VALIDATION_ERROR", "Profil belum diisi", missing=["profile"])
    computed = compute_risk(app["profile"])
    # penilaian risiko oleh reviewer dipertahankan pada pengajuan ulang
    tier = app["riskTier"] if app["riskOverridden"] else computed
    missing = []
    for dt in required_docs(tier):
        d = app["documents"].get(dt)
        if d is None or d["reviewResult"] == "REJECTED":
            missing.append(dt)
    if missing:
        raise ApiError(422, "VALIDATION_ERROR", "Dokumen wajib belum lengkap", missing=missing)
    app["riskTier"] = tier
    app["claimedBy"] = None
    app["lastActivity"] = now()
    set_status(app, "SUBMITTED", auth[1])
    return 200, app_view(app)


def claim(auth, aid):
    need_role(auth, "REVIEWER")
    app = get_app(aid)
    if app["status"] == "IN_REVIEW":
        if app["claimedBy"] == auth[1]:
            app["lastActivity"] = now()
            return 200, app_view(app)
        raise ApiError(409, "ALREADY_CLAIMED", "Pengajuan sudah diambil reviewer lain")
    if app["status"] != "SUBMITTED":
        raise ApiError(409, "STATE_CONFLICT", "Hanya pengajuan SUBMITTED yang dapat diambil")
    app["claimedBy"] = auth[1]
    app["lastActivity"] = now()
    set_status(app, "IN_REVIEW", auth[1])
    return 200, app_view(app)


def parse_reviews(body, app):
    reviews = {}
    raw = body.get("documentReviews")
    if raw is None:
        return reviews
    if not isinstance(raw, list):
        raise ApiError(422, "VALIDATION_ERROR", "documentReviews harus berupa array")
    for r in raw:
        if not isinstance(r, dict) or r.get("docType") not in DOC_TYPES \
                or r.get("result") not in ("ACCEPTED", "REJECTED"):
            raise ApiError(422, "VALIDATION_ERROR", "Item documentReviews tidak valid")
        if r["docType"] not in app["documents"]:
            raise ApiError(422, "VALIDATION_ERROR", "Dokumen %s belum diunggah" % r["docType"])
        if r["result"] == "REJECTED" and not is_nonempty_str(r.get("reason")):
            raise ApiError(422, "VALIDATION_ERROR", "reason wajib untuk dokumen REJECTED")
        reviews[r["docType"]] = (r["result"], r.get("reason") if r["result"] == "REJECTED" else None)
    return reviews


def decision(auth, aid, body):
    need_role(auth, "REVIEWER", "COMPLIANCE")
    role, uid = auth
    app = get_app(aid)
    body = need_object(body)
    d = body.get("decision")
    if d not in ("APPROVE", "REQUEST_REVISION", "REJECT"):
        raise ApiError(422, "VALIDATION_ERROR", "decision harus APPROVE, REQUEST_REVISION, atau REJECT")

    if role == "COMPLIANCE":
        if d == "REQUEST_REVISION":
            raise ApiError(403, "FORBIDDEN", "Compliance hanya dapat menyetujui atau menolak")
        if app["status"] != "PENDING_COMPLIANCE":
            raise ApiError(409, "STATE_CONFLICT", "Pengajuan tidak menunggu compliance")
        if uid == app["approvedBy"]:
            raise ApiError(403, "FORBIDDEN", "Persetujuan akhir harus oleh orang berbeda dari reviewer (empat mata)")
        if d == "REJECT":
            return do_reject(app, body, uid)
        set_status(app, "APPROVED", uid)
        audit("DECISION", applicationId=aid, decision="APPROVE", actor=uid, role=role)
        app["lastActivity"] = now()
        return 200, app_view(app)

    # REVIEWER
    if app["status"] != "IN_REVIEW":
        raise ApiError(409, "STATE_CONFLICT", "Pengajuan tidak sedang IN_REVIEW")
    if app["claimedBy"] != uid:
        raise ApiError(403, "FORBIDDEN", "Pengajuan diambil reviewer lain")
    reviews = parse_reviews(body, app)
    override = body.get("riskOverride")
    new_tier = app["riskTier"]
    if override is not None:
        if not isinstance(override, dict) or override.get("tier") not in ("LOW", "MEDIUM", "HIGH") \
                or not is_nonempty_str(override.get("reason")):
            raise ApiError(422, "VALIDATION_ERROR", "riskOverride butuh tier valid dan reason")
        new_tier = override["tier"]

    def effective(dt):
        if dt in reviews:
            return reviews[dt][0]
        return app["documents"][dt]["reviewResult"]

    def apply_common():
        for dt, (res, reason) in reviews.items():
            app["documents"][dt]["reviewResult"] = res
            app["documents"][dt]["reviewReason"] = reason
        if override is not None:
            app["riskTier"] = new_tier
            app["riskOverridden"] = True
            audit("RISK_OVERRIDDEN", applicationId=aid, tier=new_tier, reason=override["reason"], actor=uid)
        app["lastActivity"] = now()

    if d == "REJECT":
        if not is_nonempty_str(body.get("reasonCode")):
            raise ApiError(422, "VALIDATION_ERROR", "reasonCode wajib untuk REJECT")
        apply_common()
        return do_reject(app, body, uid)

    def revise():
        if app["revisionCount"] >= MAX_REVISIONS:
            raise ApiError(409, "STATE_CONFLICT", "Batas 3 permintaan revisi tercapai; hanya setujui atau tolak")
        apply_common()
        app["revisionCount"] += 1
        app["revisionRequestedAt"] = now()
        app["claimedBy"] = None
        audit("DECISION", applicationId=aid, decision="REQUEST_REVISION", actor=uid, role=role)
        set_status(app, "NEEDS_REVISION", uid)
        return 200, app_view(app)

    if d == "REQUEST_REVISION":
        return revise()

    # APPROVE
    if new_tier == "HIGH" and app["riskTier"] != "HIGH" and "BENEFICIAL_OWNER_DECL" not in app["documents"]:
        # kenaikan risiko ke HIGH menuntut dokumen tambahan -> otomatis revisi
        if app["revisionCount"] >= MAX_REVISIONS:
            raise ApiError(422, "VALIDATION_ERROR", "Dokumen tambahan diperlukan tetapi batas revisi tercapai",
                           missing=["BENEFICIAL_OWNER_DECL"])
        return revise()
    needed = set(required_docs(new_tier)) | set(app["documents"].keys())
    not_ok = [dt for dt in DOC_TYPES if dt in needed and
              (dt not in app["documents"] or effective(dt) != "ACCEPTED")]
    if not_ok:
        raise ApiError(422, "VALIDATION_ERROR", "Semua dokumen harus ACCEPTED sebelum disetujui", missing=not_ok)
    apply_common()
    audit("DECISION", applicationId=aid, decision="APPROVE", actor=uid, role=role)
    if new_tier == "HIGH":
        app["approvedBy"] = uid
        app["claimedBy"] = None
        set_status(app, "PENDING_COMPLIANCE", uid)
    else:
        app["approvedBy"] = uid
        set_status(app, "APPROVED", uid)
    return 200, app_view(app)


def do_reject(app, body, uid):
    code = body.get("reasonCode")
    if not is_nonempty_str(code):
        raise ApiError(422, "VALIDATION_ERROR", "reasonCode wajib untuk REJECT")
    app["rejectReasonCode"] = code
    app["rejectedAt"] = now()
    app["claimedBy"] = None
    audit("DECISION", applicationId=app["id"], decision="REJECT", reasonCode=code, actor=uid)
    set_status(app, "REJECTED", uid)
    return 200, app_view(app)


def new_secret(prefix):
    return prefix + secrets.token_urlsafe(24)


def create_api_key(auth, mid, body):
    need_role(auth, "OWNER", "DEVELOPER")
    m = get_merchant(mid, auth)
    merchant_access(m, auth)
    body = need_object(body)
    env = body.get("environment")
    if env not in ("SANDBOX", "PRODUCTION"):
        raise ApiError(422, "VALIDATION_ERROR", "environment harus SANDBOX atau PRODUCTION")
    if env == "SANDBOX":
        if not is_verified(m["ownerId"]):
            raise ApiError(403, "FORBIDDEN", "Email belum terverifikasi")
    else:
        if m["status"] == "SUSPENDED":
            raise ApiError(403, "FORBIDDEN", "Merchant SUSPENDED; kunci produksi ditolak")
        if m["status"] != "ACTIVE":
            raise ApiError(409, "STATE_CONFLICT", "Kunci produksi hanya setelah merchant ACTIVE")
    t = now()
    replaced = []
    for k in m["apiKeys"]:
        if k["environment"] == env and k["expiresAt"] is None:
            k["expiresAt"] = t + KEY_GRACE
            replaced.append(k["id"])
    S.key_seq += 1
    secret = new_secret("sk_test_" if env == "SANDBOX" else "sk_live_")
    key = {"id": "key-%d" % S.key_seq, "environment": env, "keyPrefix": secret[:12],
           "hash": hashlib.sha256(secret.encode()).hexdigest(), "expiresAt": None}
    m["apiKeys"].append(key)
    audit("API_KEY_ISSUED", merchantId=mid, keyId=key["id"], environment=env, rotated=replaced, actor=auth[1])
    return 201, {"id": key["id"], "environment": env, "keyPrefix": key["keyPrefix"], "secret": secret,
                 "replacedKeyIds": replaced}


def private_host(host):
    h = host.lower().rstrip(".")
    if h == "localhost" or h.endswith((".localhost", ".local", ".internal", ".lan", ".home", ".corp")):
        return True
    if "." not in h and ":" not in h:
        return True  # nama tanpa titik (host intranet)
    try:
        ip = ipaddress.ip_address(h)
    except ValueError:
        return bool(re.fullmatch(r"(0x[0-9a-f]+|\d+)", h))  # IP bentuk bilangan tunggal
    return (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved
            or ip.is_multicast or ip.is_unspecified)


def put_webhook(auth, mid, body):
    need_role(auth, "OWNER", "DEVELOPER")
    m = get_merchant(mid, auth)
    merchant_access(m, auth)
    body = need_object(body)
    url = body.get("url")
    if not is_nonempty_str(url):
        raise ApiError(422, "VALIDATION_ERROR", "url wajib diisi")
    try:
        parts = urlsplit(url.strip())
        host = parts.hostname
        parts.port  # memicu ValueError bila port salah
    except ValueError:
        raise ApiError(422, "VALIDATION_ERROR", "URL tidak valid")
    if parts.scheme.lower() != "https" or not host:
        raise ApiError(422, "VALIDATION_ERROR", "URL webhook harus HTTPS")
    if parts.username or parts.password:
        raise ApiError(422, "VALIDATION_ERROR", "URL tidak boleh memuat kredensial")
    if private_host(host):
        raise ApiError(422, "VALIDATION_ERROR", "URL webhook tidak boleh alamat lokal/privat")
    secret = new_secret("whsec_")
    m["webhook"] = {"url": url.strip(), "signingSecret": secret}
    audit("WEBHOOK_CONFIGURED", merchantId=mid, actor=auth[1])
    return 200, {"url": url.strip(), "signingSecret": secret}


# ------------------------------------------------------------ test helpers
def test_endpoint(method, path, body):
    parts = path.split("/")  # ['', 'v1', '_test', ...]
    rest = parts[3:]
    if method == "POST" and rest == ["reset"]:
        global S
        S = State()
        return 200, {"ok": True}
    if method == "GET" and rest == ["audit"]:
        return 200, {"audit": S.audit}
    body = body if isinstance(body, dict) else {}
    if method == "POST" and len(rest) == 3 and rest[0] == "users" and rest[2] == "verify-email":
        if body.get("verified", True):
            S.verified_users.add(rest[1])
        else:
            S.verified_users.discard(rest[1])
        return 200, {"userId": rest[1], "emailVerified": rest[1] in S.verified_users}
    if method == "POST" and len(rest) == 3 and rest[0] == "merchants" and rest[2] == "status":
        m = S.merchants.get(rest[1])
        if m is None and rest[1].startswith("mer-"):
            m = ensure_own_merchant(rest[1][4:])
        if m is None:
            raise ApiError(404, "NOT_FOUND", "Merchant tidak ditemukan")
        if body.get("status") not in ("PENDING", "ACTIVE", "SUSPENDED"):
            raise ApiError(422, "VALIDATION_ERROR", "status harus PENDING, ACTIVE, atau SUSPENDED")
        m["status"] = body["status"]
        audit("MERCHANT_STATUS_SET", merchantId=m["id"], status=m["status"])
        return 200, {"merchantId": m["id"], "status": m["status"]}
    if method == "POST" and len(rest) == 3 and rest[0] == "merchants" and rest[2] == "developers":
        m = S.merchants.get(rest[1])
        if m is None and rest[1].startswith("mer-"):
            m = ensure_own_merchant(rest[1][4:])
        if m is None or not is_nonempty_str(body.get("userId")):
            raise ApiError(404 if m is None else 422, "NOT_FOUND" if m is None else "VALIDATION_ERROR",
                           "Merchant tidak ada atau userId kosong")
        m["developers"].add(body["userId"])
        return 200, {"merchantId": m["id"], "developers": sorted(m["developers"])}
    if method == "POST" and rest == ["clock", "advance"]:
        secs = 0.0
        for k, mult in (("seconds", 1), ("minutes", 60), ("hours", 3600), ("days", 86400)):
            v = body.get(k, 0)
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                secs += v * mult
        S.clock_offset += secs
        return 200, {"advancedSeconds": secs, "offsetSeconds": S.clock_offset}
    if method == "POST" and len(rest) == 3 and rest[0] == "applications" and rest[2] == "bank-verification":
        app = get_app(rest[1])
        result = body.get("result")
        if result not in ("MATCH", "MISMATCH", "UNAVAILABLE"):
            raise ApiError(422, "VALIDATION_ERROR", "result harus MATCH, MISMATCH, atau UNAVAILABLE")
        if app["status"] != "APPROVED":
            raise ApiError(409, "STATE_CONFLICT", "Verifikasi rekening hanya untuk pengajuan APPROVED")
        audit("BANK_VERIFICATION", applicationId=app["id"], result=result)
        if result == "MATCH":
            set_status(app, "ACTIVE", "system")
            m = S.merchants[app["merchantId"]]
            if m["status"] != "SUSPENDED":
                m["status"] = "ACTIVE"
        elif result == "MISMATCH":
            app["claimedBy"] = None
            app["lastActivity"] = now()
            set_status(app, "SUBMITTED", "system")
        else:
            app["bankAttempts"] += 1
            if app["bankAttempts"] >= MAX_BANK_UNAVAILABLE:
                app["manualBankReview"] = True
                app["claimedBy"] = None
                app["lastActivity"] = now()
                set_status(app, "SUBMITTED", "system")
        return 200, app_view(app)
    raise ApiError(404, "NOT_FOUND", "Endpoint bantu tidak ditemukan")


# ------------------------------------------------------------------ routing
ROUTES = [
    ("POST", r"/v1/applications", lambda a, m, b: create_application(a, b)),
    ("GET", r"/v1/applications/([^/]+)", lambda a, m, b: view_application(a, m[0])),
    ("PUT", r"/v1/applications/([^/]+)/profile", lambda a, m, b: put_profile(a, m[0], b)),
    ("PUT", r"/v1/applications/([^/]+)/documents/([^/]+)", lambda a, m, b: put_document(a, m[0], m[1], b)),
    ("POST", r"/v1/applications/([^/]+)/submit", lambda a, m, b: submit(a, m[0])),
    ("POST", r"/v1/applications/([^/]+)/claim", lambda a, m, b: claim(a, m[0])),
    ("POST", r"/v1/applications/([^/]+)/decision", lambda a, m, b: decision(a, m[0], b)),
    ("POST", r"/v1/merchants/([^/]+)/api-keys", lambda a, m, b: create_api_key(a, m[0], b)),
    ("PUT", r"/v1/merchants/([^/]+)/webhook", lambda a, m, b: put_webhook(a, m[0], b)),
]
COMPILED = [(meth, re.compile(p + "$"), fn) for meth, p, fn in ROUTES]


class Handler(BaseHTTPRequestHandler):
    server_version = "MockOnboarding/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def send_json(self, status, payload):
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def read_body(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n > 0 else b""
        if not raw.strip():
            return None, False
        try:
            return json.loads(raw), False
        except ValueError:
            return None, True

    def handle_any(self, method):
        try:
            body, bad_json = self.read_body()
            path = self.path.split("?", 1)[0]
            if len(path) > 1:
                path = path.rstrip("/")
            with LOCK:
                if path.startswith("/v1/_test/"):
                    if bad_json:
                        raise ApiError(422, "VALIDATION_ERROR", "JSON tidak valid")
                    status, payload = test_endpoint(method, path, body)
                else:
                    route = None
                    for meth, rx, fn in COMPILED:
                        mt = rx.match(path)
                        if mt:
                            route = (meth, fn, mt)
                            if meth == method:
                                break
                            route = None
                    if route is None:
                        raise ApiError(404, "NOT_FOUND", "Endpoint tidak ditemukan")
                    auth = parse_auth(self.headers)
                    if bad_json:
                        # JSON rusak baru dilaporkan setelah otentikasi, sebagai 422
                        body = "__INVALID__"
                    status, payload = route[1](auth, route[2].groups(), body)
            self.send_json(status, payload)
        except ApiError as e:
            err = {"code": e.code, "message": e.message}
            err.update(e.extra)
            self.send_json(e.status, {"error": err})
        except Exception as e:  # pragma: no cover
            self.send_json(500, {"error": {"code": "INTERNAL", "message": str(e)}})

    def do_GET(self):
        self.handle_any("GET")

    def do_POST(self):
        self.handle_any("POST")

    def do_PUT(self):
        self.handle_any("PUT")


def main():
    global AUTO_VERIFY
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    AUTO_VERIFY = "--auto-verify" in sys.argv[1:]
    port = int(args[0]) if args else 8081
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print("Mock Merchant Onboarding API di http://127.0.0.1:%d (auto-verify=%s)" % (port, AUTO_VERIFY),
          flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
