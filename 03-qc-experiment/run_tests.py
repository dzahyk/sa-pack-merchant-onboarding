# Simulated engagement by one person, fictional client, no real client.
# Runner uji otomatis terhadap mock API (prototype/server.py). Hanya stdlib.
# Pemakaian: python3 run_tests.py   -> menulis results.json dan mencetak ringkasan.
# Setiap fungsi tc_XXX memetakan satu test case di test-cases-raw.md.
import json
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).parent
PORT = 8099
BASE = f"http://127.0.0.1:{PORT}"
PROFILE = dict(businessName="Toko Uji", entityType="PT", businessCategory="RETAIL",
               expectedMonthlyVolume=100000000, address="Jl. Uji 1", contact="uji@example.test")
DOC4 = ["OWNER_ID", "TAX_ID", "BANK_PROOF", "DEED_OR_STATEMENT"]
META = dict(fileName="berkas.pdf", contentType="application/pdf", sizeBytes=1000)


def call(method, path, body=None, tok=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            raw = r.read().decode()
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, {"raw": raw}


def code(body):
    return (body or {}).get("error", {}).get("code")


def reset():
    call("POST", "/v1/_test/reset")


def verify(u):
    call("POST", f"/v1/_test/users/{u}/verify-email", {"verified": True})


def advance(**kw):
    call("POST", "/v1/_test/clock/advance", kw)


def new_app(owner="own-1"):
    verify(owner)
    s, a = call("POST", "/v1/applications", tok=f"OWNER:{owner}")
    assert s == 201, f"buat pengajuan gagal {s} {a}"
    return a["id"]


def put_profile(app, owner="own-1", **kw):
    p = dict(PROFILE)
    p.update(kw)
    return call("PUT", f"/v1/applications/{app}/profile", p, f"OWNER:{owner}")


def put_doc(app, dt, owner="own-1", **kw):
    m = dict(META)
    m.update(kw)
    return call("PUT", f"/v1/applications/{app}/documents/{dt}", m, f"OWNER:{owner}")


def submit(app, owner="own-1"):
    return call("POST", f"/v1/applications/{app}/submit", tok=f"OWNER:{owner}")


def get(app, owner="own-1"):
    return call("GET", f"/v1/applications/{app}", tok=f"OWNER:{owner}")[1]


def draft_ready(owner="own-1", docs=DOC4, **prof):
    app = new_app(owner)
    s, b = put_profile(app, owner, **prof)
    assert s == 200, f"profil gagal {s} {b}"
    for d in docs:
        s, b = put_doc(app, d, owner)
        assert s == 200, f"dokumen {d} gagal {s} {b}"
    return app


def submitted(owner="own-1", docs=DOC4, **prof):
    app = draft_ready(owner, docs, **prof)
    s, b = submit(app, owner)
    assert s == 200, f"submit gagal {s} {b}"
    return app


def claim(app, rev="rev-1"):
    return call("POST", f"/v1/applications/{app}/claim", tok=f"REVIEWER:{rev}")


def decide(app, body, tok="REVIEWER:rev-1"):
    return call("POST", f"/v1/applications/{app}/decision", body, tok)


def accept_all(docs):
    return [dict(docType=d, result="ACCEPTED") for d in docs]


def approve_body(docs=DOC4, **extra):
    b = dict(decision="APPROVE", documentReviews=accept_all(docs))
    b.update(extra)
    return b


def in_review(owner="own-1", docs=DOC4, rev="rev-1", **prof):
    app = submitted(owner, docs, **prof)
    s, b = claim(app, rev)
    assert s == 200, f"klaim gagal {s} {b}"
    return app


def to_approved(owner="own-1"):
    app = in_review(owner)
    s, b = decide(app, approve_body())
    assert s == 200 and b.get("status") == "APPROVED", f"setuju gagal {s} {b}"
    return app


def to_active(owner="own-1"):
    app = to_approved(owner)
    call("POST", f"/v1/_test/applications/{app}/bank-verification", {"result": "MATCH"})
    return app


def to_revision(owner="own-1", rev="rev-1"):
    app = in_review(owner, rev=rev)
    docs = [dict(docType="OWNER_ID", result="REJECTED", reason="buram")] + accept_all(DOC4[1:])
    s, b = decide(app, dict(decision="REQUEST_REVISION", documentReviews=docs), f"REVIEWER:{rev}")
    assert s == 200 and b.get("status") == "NEEDS_REVISION", f"revisi gagal {s} {b}"
    return app


RESULTS = {}
REG = {}


def tc(tid):
    def deco(fn):
        REG[tid] = fn
        return fn
    return deco


def NE(reason):
    """Tidak dapat dijalankan pada prototipe."""
    return ("NOT_EXECUTABLE", reason)


def ok(cond, note=""):
    return ("PASS" if cond else "FAIL", note)


# ---------- FR-01/02: tidak ada endpoint pada mock ----------
for t in ["TC-001", "TC-002", "TC-003", "TC-004", "TC-005", "TC-007", "TC-008", "TC-009", "TC-010", "TC-011"]:
    REG[t] = (lambda: NE("Endpoint registrasi/login tidak ada di OpenAPI maupun mock"))


@tc("TC-006")
def _():
    reset()
    s, b = call("POST", "/v1/applications", tok="OWNER:own-9")
    return ok(s in (403, 409), f"status {s} {code(b)}")


@tc("TC-012")
def _():
    reset()
    bad = []
    for et in ["PT", "CV", "PERORANGAN"]:
        app = new_app("own-%s" % et.lower())
        s, b = put_profile(app, "own-%s" % et.lower(), entityType=et)
        g = get(app, "own-%s" % et.lower())
        if s != 200 or g.get("profile", {}).get("entityType") != et:
            bad.append((et, s))
    return ok(not bad, f"gagal: {bad}")


@tc("TC-013")
def _():
    reset()
    app = to_revision()
    s, b = put_profile(app, address="Jl. Baru 2")
    return ok(s == 200, f"status {s}")


@tc("TC-014")
def _():
    reset()
    res = {}
    app = submitted("own-1")
    res["SUBMITTED"] = put_profile(app, "own-1", address="X")[0]
    app2 = in_review("own-2")
    res["IN_REVIEW"] = put_profile(app2, "own-2", address="X")[0]
    app3 = to_approved("own-3")
    res["APPROVED"] = put_profile(app3, "own-3", address="X")[0]
    app4 = to_active("own-4")
    res["ACTIVE"] = put_profile(app4, "own-4", address="X")[0]
    return ok(all(v == 409 for v in res.values()), str(res))


@tc("TC-015")
def _():
    reset()
    app = new_app()
    res = [put_profile(app, expectedMonthlyVolume=v)[0] for v in (-1, 1000.5, "abc")]
    return ok(res == [422, 422, 422], str(res))


@tc("TC-016")
def _():
    reset()
    app = new_app()
    s, _b = put_profile(app, expectedMonthlyVolume=0)
    return ok(s == 200, f"status {s}")


@tc("TC-017")
def _():
    reset()
    app = new_app()
    put_profile(app)
    res = [put_doc(app, dt, contentType=ct)[0] for dt, ct in
           [("OWNER_ID", "application/pdf"), ("TAX_ID", "image/jpeg"), ("BANK_PROOF", "image/png")]]
    return ok(res == [200, 200, 200], str(res))


@tc("TC-018")
def _():
    reset()
    app = new_app()
    res = [put_doc(app, "OWNER_ID", contentType=ct)[0] for ct in
           ["image/gif", "application/x-msdownload",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]]
    return ok(res == [415, 415, 415], str(res))


@tc("TC-019")
def _():
    reset()
    app = new_app()
    s, _b = put_doc(app, "OWNER_ID", sizeBytes=5242880)
    return ok(s == 200, f"status {s}")


@tc("TC-020")
def _():
    reset()
    app = new_app()
    s, b = put_doc(app, "OWNER_ID", sizeBytes=5242881)
    return ok(s == 413, f"status {s} {code(b)}")


@tc("TC-021")
def _():
    reset()
    app = new_app()
    put_doc(app, "OWNER_ID", fileName="a.pdf")
    put_doc(app, "OWNER_ID", fileName="b.pdf")
    docs = [d for d in get(app).get("documents", []) if d.get("docType") == "OWNER_ID"]
    return ok(len(docs) == 1 and docs[0].get("fileName") == "b.pdf", str(docs))


REG["TC-022"] = lambda: NE("Pemindaian malware tidak disimulasikan di mock (NOTES #14)")


@tc("TC-023")
def _():
    reset()
    app = submitted()
    s, b = put_doc(app, "OWNER_ID")
    return ok(s == 409, f"status {s} {code(b)}")


@tc("TC-024")
def _():
    reset()
    app = submitted(expectedMonthlyVolume=1000)
    g = get(app)
    return ok(g.get("status") == "SUBMITTED" and g.get("riskTier") == "LOW",
              f"{g.get('status')} {g.get('riskTier')}; waktu submit tidak terlihat di respons (tidak ada field)")


@tc("TC-025")
def _():
    reset()
    app = draft_ready(docs=["OWNER_ID", "TAX_ID"])
    s, b = submit(app)
    miss = set(b.get("error", {}).get("missing", []))
    return ok(s == 422 and {"BANK_PROOF", "DEED_OR_STATEMENT"} <= miss and get(app)["status"] == "DRAFT",
              f"{s} missing={sorted(miss)}")


@tc("TC-026")
def _():
    reset()
    app = draft_ready(businessCategory="CRYPTO_RELATED")
    s1, b1 = submit(app)
    miss = b1.get("error", {}).get("missing", [])
    put_doc(app, "BENEFICIAL_OWNER_DECL")
    s2, _b2 = submit(app)
    return ok(s1 == 422 and "BENEFICIAL_OWNER_DECL" in miss and s2 == 200, f"{s1} {miss} {s2}")


@tc("TC-027")
def _():
    reset()
    app = new_app()
    for d in DOC4:
        put_doc(app, d)
    s0, _ = put_profile(app, address="")
    s, b = submit(app)
    return ok(s == 422 and get(app)["status"] == "DRAFT", f"PUT alamat kosong={s0}; submit={s}")


def _risk(vol, cat="RETAIL"):
    reset()
    app = submitted(expectedMonthlyVolume=vol, businessCategory=cat,
                    docs=DOC4 + (["BENEFICIAL_OWNER_DECL"] if cat in
                                 ("HIGH_VALUE_DIGITAL", "MONEY_TRANSFER", "CRYPTO_RELATED") or vol >= 5000000000 else []))
    return get(app).get("riskTier")


for _tid, _vol, _exp in [("TC-028", 499999999, "LOW"), ("TC-029", 500000000, "MEDIUM"),
                         ("TC-030", 4999999999, "MEDIUM"), ("TC-031", 5000000000, "HIGH")]:
    REG[_tid] = (lambda v=_vol, e=_exp: (lambda r: ok(r == e, f"hasil {r}"))(_risk(v)))


@tc("TC-032")
def _():
    out = {c: _risk(0, c) for c in ["HIGH_VALUE_DIGITAL", "MONEY_TRANSFER", "CRYPTO_RELATED", "FOOD", "SERVICES", "EDUCATION"]}
    exp = {"HIGH_VALUE_DIGITAL": "HIGH", "MONEY_TRANSFER": "HIGH", "CRYPTO_RELATED": "HIGH",
           "FOOD": "LOW", "SERVICES": "LOW", "EDUCATION": "LOW"}
    return ok(out == exp, str(out))


@tc("TC-033")
def _():
    reset()
    app = in_review(expectedMonthlyVolume=1000)
    s, b = decide(app, dict(decision="REQUEST_REVISION", note="cek",
                            riskOverride=dict(tier="MEDIUM", reason="volume tampak lebih tinggi")))
    return ok(s == 200 and get(app).get("riskTier") == "MEDIUM", f"{s} tier={get(app).get('riskTier')}")


@tc("TC-034")
def _():
    reset()
    app = in_review(expectedMonthlyVolume=1000)
    res = []
    for r in ("", "   ", None):
        ro = dict(tier="MEDIUM")
        if r is not None:
            ro["reason"] = r
        res.append(decide(app, dict(decision="REQUEST_REVISION", note="x", riskOverride=ro))[0])
    return ok(res == [422, 422, 422] and get(app).get("riskTier") == "LOW", f"{res} tier={get(app).get('riskTier')}")


@tc("TC-035")
def _():
    reset()
    app = in_review(expectedMonthlyVolume=1000)
    s, b = decide(app, approve_body(riskOverride=dict(tier="HIGH", reason="kategori sebenarnya berisiko")))
    st = get(app).get("status")
    return ok(st not in ("APPROVED", "PENDING_COMPLIANCE"), f"respons {s}, status akhir {st}")


for t in ["TC-036", "TC-037", "TC-038"]:
    REG[t] = (lambda: NE("Endpoint antrean/SLA tidak ada di OpenAPI maupun mock"))


@tc("TC-039")
def _():
    reset()
    app = submitted()
    s, b = claim(app, "rev-1")
    return ok(s == 200 and b.get("status") == "IN_REVIEW" and b.get("claimedBy") == "rev-1", f"{s} {b.get('status')} {b.get('claimedBy')}")


@tc("TC-040")
def _():
    reset()
    app = submitted()
    claim(app, "rev-1")
    s, b = claim(app, "rev-2")
    seq_ok = s == 409 and code(b) == "ALREADY_CLAIMED"
    wins = 0
    trials = 15
    for i in range(trials):
        a = submitted(f"own-c{i}")
        out = []
        ths = [threading.Thread(target=lambda r=r: out.append(claim(a, r)[0])) for r in ("rev-1", "rev-2")]
        [t.start() for t in ths]
        [t.join() for t in ths]
        if sorted(out) == [200, 409]:
            wins += 1
    return ok(seq_ok and wins == trials, f"sekuensial={s} {code(b)}; simultan benar {wins}/{trials}")


@tc("TC-041")
def _():
    reset()
    app = in_review()
    advance(hours=3, minutes=59)
    s1 = get(app).get("status")
    advance(minutes=2)
    g = get(app)
    return ok(s1 == "IN_REVIEW" and g.get("status") == "SUBMITTED" and not g.get("claimedBy"), f"{s1} -> {g.get('status')} {g.get('claimedBy')}")


@tc("TC-042")
def _():
    reset()
    app = in_review()
    docs = accept_all(DOC4[1:]) + [dict(docType="OWNER_ID", result="REJECTED", reason="buram")]
    s, b = decide(app, dict(decision="REQUEST_REVISION", documentReviews=docs))
    d = {x["docType"]: (x.get("reviewResult"), x.get("reviewReason")) for x in get(app).get("documents", [])}
    return ok(s == 200 and d.get("OWNER_ID") == ("REJECTED", "buram") and d.get("TAX_ID", (None,))[0] == "ACCEPTED", str(d))


@tc("TC-043")
def _():
    reset()
    app = in_review()
    s, b = decide(app, dict(decision="REQUEST_REVISION", documentReviews=[dict(docType="OWNER_ID", result="REJECTED")]))
    return ok(s == 422, f"status {s} {code(b)}")


@tc("TC-044")
def _():
    reset()
    app = to_revision()
    return ok(get(app)["status"] == "NEEDS_REVISION")


@tc("TC-045")
def _():
    reset()
    app = in_review()
    s1, b1 = decide(app, dict(decision="REQUEST_REVISION", documentReviews=accept_all(DOC4)))
    reset()
    app = in_review()
    s2, b2 = decide(app, dict(decision="REQUEST_REVISION", note="mohon lengkapi data", documentReviews=accept_all(DOC4)))
    return ok(s1 == 422 and s2 == 200, f"tanpa alasan umum={s1}; dengan alasan={s2}")


def _round(app, owner="own-1"):
    """satu putaran: reviewer klaim, minta revisi, owner unggah ulang & submit."""
    s, b = claim(app)
    assert s == 200, f"klaim {s} {b}"
    docs = [dict(docType="OWNER_ID", result="REJECTED", reason="buram")] + accept_all(DOC4[1:])
    s, b = decide(app, dict(decision="REQUEST_REVISION", documentReviews=docs))
    if s != 200:
        return s, b
    put_doc(app, "OWNER_ID", owner)
    s2, b2 = submit(app, owner)
    assert s2 == 200, f"submit ulang {s2} {b2}"
    return s, b


@tc("TC-046")
def _():
    reset()
    app = submitted()
    r = [_round(app)[0] for _ in range(3)]
    claim(app)
    docs = [dict(docType="OWNER_ID", result="REJECTED", reason="buram")] + accept_all(DOC4[1:])
    s4, b4 = decide(app, dict(decision="REQUEST_REVISION", documentReviews=docs))
    return ok(r == [200, 200, 200] and s4 >= 400, f"tiga revisi={r}; keempat={s4} {code(b4)}")


@tc("TC-047")
def _():
    reset()
    app = to_revision()
    put_doc(app, "OWNER_ID")
    s, b = submit(app)
    return ok(s == 200 and get(app)["status"] == "SUBMITTED", f"{s}")


@tc("TC-048")
def _():
    reset()
    app = in_review()
    docs = [dict(docType="OWNER_ID", result="REJECTED", reason="buram")] + accept_all(DOC4[1:])
    s1, _b = decide(app, dict(decision="APPROVE", documentReviews=docs))
    reset()
    app = in_review()
    s2, _b = decide(app, dict(decision="APPROVE"))
    return ok(s1 >= 400 and s2 >= 400, f"ada ditolak={s1}; belum direview={s2}")


@tc("TC-049")
def _():
    reset()
    a = in_review(expectedMonthlyVolume=1000)
    s1, b1 = decide(a, approve_body())
    reset()
    a = in_review(expectedMonthlyVolume=600000000)
    s2, b2 = decide(a, approve_body())
    return ok(b1.get("status") == "APPROVED" and b2.get("status") == "APPROVED", f"LOW={b1.get('status')} MEDIUM={b2.get('status')}")


@tc("TC-050")
def _():
    reset()
    d5 = DOC4 + ["BENEFICIAL_OWNER_DECL"]
    a = in_review(docs=d5, businessCategory="MONEY_TRANSFER")
    s, b = decide(a, approve_body(d5))
    return ok(b.get("status") == "PENDING_COMPLIANCE", f"{s} {b.get('status')}")


@tc("TC-051")
def _():
    reset()
    a = in_review()
    s, b = decide(a, dict(decision="REJECT", reasonCode="INCOMPLETE_PROFILE"))
    return ok(s == 200 and b.get("status") == "REJECTED", f"{s} {b.get('status')}")


@tc("TC-052")
def _():
    reset()
    a = in_review()
    s, b = decide(a, dict(decision="REJECT"))
    return ok(s == 422 and get(a)["status"] == "IN_REVIEW", f"{s}")


@tc("TC-053")
def _():
    reset()
    a = in_review()
    decide(a, dict(decision="REJECT", reasonCode="INCOMPLETE_PROFILE"))
    advance(days=29)
    s1, _b = call("POST", "/v1/applications", tok="OWNER:own-1")
    advance(days=1)
    s2, _b = call("POST", "/v1/applications", tok="OWNER:own-1")
    return ok(s1 >= 400 and s2 == 201, f"hari 29={s1}; hari 30={s2}")


@tc("TC-054")
def _():
    reset()
    a = in_review()
    decide(a, dict(decision="REJECT", reasonCode="FRAUDULENT_DOCUMENT"))
    advance(days=31)
    s1, _b = call("POST", "/v1/applications", tok="OWNER:own-1")
    advance(days=369)
    s2, _b = call("POST", "/v1/applications", tok="OWNER:own-1")
    return ok(s1 >= 400 and s2 >= 400, f"hari 31={s1}; hari 400={s2}")


def _pending_compliance(rev="rev-1"):
    d5 = DOC4 + ["BENEFICIAL_OWNER_DECL"]
    a = in_review(docs=d5, businessCategory="MONEY_TRANSFER", rev=rev)
    s, b = decide(a, approve_body(d5), f"REVIEWER:{rev}")
    assert b.get("status") == "PENDING_COMPLIANCE", f"{s} {b}"
    return a


@tc("TC-055")
def _():
    reset()
    a = _pending_compliance()
    res = [decide(a, dict(decision="APPROVE"), t)[0] for t in ("REVIEWER:rev-2", "ADMIN:adm-1", "OWNER:own-1")]
    return ok(res == [403, 403, 403] and get(a)["status"] == "PENDING_COMPLIANCE", str(res))


@tc("TC-056")
def _():
    reset()
    a = _pending_compliance(rev="u-1")
    s1, b1 = decide(a, dict(decision="APPROVE"), "COMPLIANCE:u-1")
    s2, b2 = decide(a, dict(decision="APPROVE"), "COMPLIANCE:c-2")
    return ok(s1 == 403 and s2 == 200, f"user sama={s1}; user lain={s2}")


@tc("TC-057")
def _():
    reset()
    a = _pending_compliance()
    s, b = decide(a, dict(decision="APPROVE"), "COMPLIANCE:c-2")
    return ok(b.get("status") == "APPROVED", f"{s} {b.get('status')}")


@tc("TC-058")
def _():
    reset()
    a = _pending_compliance()
    s1, _b = decide(a, dict(decision="REJECT"), "COMPLIANCE:c-2")
    s2, b2 = decide(a, dict(decision="REJECT", reasonCode="RISK_TOO_HIGH"), "COMPLIANCE:c-2")
    return ok(s1 == 422 and b2.get("status") == "REJECTED", f"tanpa alasan={s1}; dengan alasan={s2} {b2.get('status')}")


@tc("TC-059")
def _():
    reset()
    a = to_approved()
    s, b = call("POST", f"/v1/_test/applications/{a}/bank-verification", {"result": "MATCH"})
    return ok(get(a)["status"] == "ACTIVE", f"{s}; verifikasi dipicu lewat endpoint bantu, bukan otomatis")


@tc("TC-060")
def _():
    reset()
    a = to_approved()
    call("POST", f"/v1/_test/applications/{a}/bank-verification", {"result": "MISMATCH"})
    return ok(get(a)["status"] != "ACTIVE", f"status {get(a)['status']}")


@tc("TC-061")
def _():
    reset()
    a = to_approved()
    seq = []
    for _ in range(4):
        call("POST", f"/v1/_test/applications/{a}/bank-verification", {"result": "UNAVAILABLE"})
        seq.append(get(a)["status"])
    # Koreksi setelah review terpandu: test case mengharapkan 3 percobaan ULANG (4 panggilan total),
    # sedangkan mock menyerahkan ke manual setelah 3 panggilan total. Versi awal uji ini menyesuaikan
    # diri dengan mock dan memberi PASS; itu tidak jujur terhadap test case. Hasil tidak dapat
    # diputuskan sampai ambiguitas SRS D-04 dijawab.
    handed_after = next((i + 1 for i, s in enumerate(seq) if s != "APPROVED"), None)
    if handed_after == 4:
        return ("PASS", f"diserahkan setelah 4 panggilan: {seq}")
    return ("AMBIGUOUS", f"mock menyerahkan ke manual setelah {handed_after} panggilan (tafsiran '3 total'); "
                         f"test case menafsirkan '3 percobaan ulang' = 4 panggilan; status per panggilan: {seq}; lihat D-04")


@tc("TC-062")
def _():
    reset()
    verify("own-1")
    s, b = call("POST", "/v1/merchants/mer-own-1/api-keys", dict(environment="SANDBOX"), "OWNER:own-1")
    return ok(s == 201 and b.get("secret"), f"{s}")


@tc("TC-063")
def _():
    reset()
    a = to_active()
    s, b = call("POST", "/v1/merchants/mer-own-1/api-keys", dict(environment="PRODUCTION"), "OWNER:own-1")
    return ok(s == 201 and b.get("secret"), f"{s}; langkah 2 (baca detail kunci) tidak ada endpoint")


@tc("TC-064")
def _():
    reset()
    app = in_review()
    s1, _b = call("POST", "/v1/merchants/mer-own-1/api-keys", dict(environment="PRODUCTION"), "OWNER:own-1")
    decide(app, approve_body())
    s2, _b = call("POST", "/v1/merchants/mer-own-1/api-keys", dict(environment="PRODUCTION"), "OWNER:own-1")
    reset()
    a = in_review()
    decide(a, dict(decision="REJECT", reasonCode="X"))
    s3, _b = call("POST", "/v1/merchants/mer-own-1/api-keys", dict(environment="PRODUCTION"), "OWNER:own-1")
    return ok(min(s1, s2, s3) >= 400, f"in_review={s1} approved={s2} rejected={s3}")


for t in ["TC-065", "TC-066", "TC-067"]:
    REG[t] = (lambda: NE("Autentikasi dengan kunci API (dan suspend oleh Admin) tidak diimplementasikan di mock"))


@tc("TC-068")
def _():
    reset()
    verify("own-1")
    s1, _b = call("PUT", "/v1/merchants/mer-own-1/webhook", dict(url="https://example.test/hook"), "OWNER:own-1")
    s2, _b = call("PUT", "/v1/merchants/mer-own-1/webhook", dict(url="http://example.test/hook"), "OWNER:own-1")
    return ok(s1 == 200 and s2 == 422, f"https={s1} http={s2}")


@tc("TC-069")
def _():
    reset()
    verify("own-1")
    bad_hosts = ["localhost", "127.0.0.1", "10.0.0.1", "172.16.0.1", "172.31.255.255", "192.168.1.1"]
    good_hosts = ["172.15.255.255", "172.32.0.1", "11.0.0.1"]
    wrong = []
    for h in bad_hosts:
        s, _b = call("PUT", "/v1/merchants/mer-own-1/webhook", dict(url=f"https://{h}/hook"), "OWNER:own-1")
        if s != 422:
            wrong.append((h, s))
    for h in good_hosts:
        s, _b = call("PUT", "/v1/merchants/mer-own-1/webhook", dict(url=f"https://{h}/hook"), "OWNER:own-1")
        if s != 200:
            wrong.append((h, s))
    return ok(not wrong, f"salah: {wrong}")


@tc("TC-070")
def _():
    reset()
    verify("own-1")
    s, b = call("PUT", "/v1/merchants/mer-own-1/webhook", dict(url="https://example.test/hook"), "OWNER:own-1")
    return ok(s == 200 and b.get("signingSecret"), f"{s}; langkah 2-3 (baca ulang, event uji) tidak ada endpoint")


for t in ["TC-071", "TC-072", "TC-073", "TC-074", "TC-075", "TC-076"]:
    REG[t] = (lambda: NE("Pengiriman webhook, email, dan pengingat tidak disimulasikan di mock"))


@tc("TC-077")
def _():
    reset()
    a = to_revision()
    advance(days=13)
    s1 = get(a)["status"]
    advance(days=2)
    s2 = get(a)["status"]
    return ok(s1 == "NEEDS_REVISION" and s2 == "EXPIRED", f"hari 13={s1}; hari 15={s2}")


@tc("TC-078")
def _():
    reset()
    a = to_revision()
    advance(days=15)
    st = get(a)["status"]
    s, b = call("POST", "/v1/applications", tok="OWNER:own-1")
    return ok(st == "EXPIRED" and s == 201 and b.get("status") == "DRAFT", f"lama={st}; baru={s} {b.get('status')}; membuka kembali = pengajuan BARU, data lama tidak dibawa")


for t in ["TC-079", "TC-080", "TC-081", "TC-082"]:
    REG[t] = (lambda: NE("Endpoint suspend/aktifkan oleh Admin tidak ada di OpenAPI maupun mock"))


@tc("TC-083")
def _():
    # AC-22.1: entri harus memuat pelaku, waktu, objek, dan alasan (bila ada alasan).
    reset()
    a = in_review()
    decide(a, dict(decision="REJECT", reasonCode="ALASAN-UJI-083"))
    s, b = call("GET", "/v1/_test/audit")
    ents = b if isinstance(b, list) else b.get("entries", b.get("audit", []))
    if not ents:
        return ("FAIL", f"audit kosong/format tak dikenal: {str(b)[:120]}")
    has_reason = any("ALASAN-UJI-083" in json.dumps(e) for e in ents)
    has_actor_time = all("actor" in e and "at" in e for e in ents)
    return ok(has_reason and has_actor_time,
              f"{len(ents)} entri; alasan penolakan tercatat={has_reason}; pelaku+waktu di semua entri={has_actor_time}; field contoh={sorted(ents[-1].keys())}")


for t in ["TC-084", "TC-085", "TC-088", "TC-089"]:
    REG[t] = (lambda: NE("Endpoint audit untuk peran/laporan SLA tidak ada di OpenAPI maupun mock"))


@tc("TC-086")
def _():
    reset()
    a = to_revision()
    call("POST", "/v1/_test/merchants/mer-own-1/developers", {"userId": "dev-1"})
    o = call("GET", f"/v1/applications/{a}", tok="OWNER:own-1")
    d = call("GET", f"/v1/applications/{a}", tok="DEVELOPER:dev-1")
    def good(x):
        return x[0] == 200 and any(z.get("reviewReason") == "buram" for z in x[1].get("documents", []))
    return ok(good(o) and good(d), f"owner={o[0]} developer={d[0]}")


@tc("TC-087")
def _():
    reset()
    a = submitted("own-1")
    verify("own-2")
    s1, b1 = call("GET", f"/v1/applications/{a}", tok="OWNER:own-2")
    s2, _b = put_profile(a, "own-2", address="Z")
    return ok(s1 in (403, 404) and s2 in (403, 404), f"baca={s1} ubah={s2}")


for t in ["TC-090", "TC-091", "TC-092", "TC-093", "TC-094", "TC-095", "TC-096"]:
    REG[t] = (lambda: NE("NFR memerlukan lingkungan/beban/akses penyimpanan yang tidak ada pada mock"))


@tc("TC-097")
def _():
    reset()
    a = new_app()
    wrong = []
    checks = [
        ("POST", "/v1/applications", "REVIEWER:r1", None),
        ("PUT", f"/v1/applications/{a}/profile", "REVIEWER:r1", PROFILE),
        ("PUT", f"/v1/applications/{a}/profile", "DEVELOPER:d1", PROFILE),
        ("PUT", f"/v1/applications/{a}/documents/OWNER_ID", "REVIEWER:r1", META),
        ("POST", f"/v1/applications/{a}/submit", "REVIEWER:r1", None),
        ("POST", f"/v1/applications/{a}/claim", "OWNER:own-1", None),
        ("POST", f"/v1/applications/{a}/claim", "ADMIN:adm-1", None),
        ("POST", f"/v1/applications/{a}/decision", "OWNER:own-1", dict(decision="REJECT", reasonCode="X")),
        ("POST", "/v1/merchants/mer-own-1/api-keys", "REVIEWER:r1", dict(environment="SANDBOX")),
        ("PUT", "/v1/merchants/mer-own-1/webhook", "REVIEWER:r1", dict(url="https://example.test/h")),
    ]
    for m, p, t, bd in checks:
        s, _b = call(m, p, bd, t)
        if s != 403:
            wrong.append((m, p.split("/")[-1], t.split(":")[0], s))
    for m, p, bd in [("POST", "/v1/applications", None), ("GET", f"/v1/applications/{a}", None)]:
        s, _b = call(m, p, bd, None)
        if s != 401:
            wrong.append((m, p.split("/")[-1], "no-token", s))
    return ok(not wrong, f"menyimpang: {wrong}")


@tc("TC-098")
def _():
    reset()
    to_active()
    s, b = call("GET", "/v1/_test/audit")
    ents = b if isinstance(b, list) else b.get("entries", b.get("audit", []))
    ts = [e.get("at") or e.get("time") or e.get("timestamp") or e.get("occurredAt") for e in ents]
    good = [isinstance(t, str) and t.endswith(("Z", "+00:00")) and "T" in t for t in ts]
    return ok(bool(ts) and all(good), f"contoh={ts[:2]}; hanya audit yang dicek (field waktu lain tidak terlihat di API)")


def main():
    srv = subprocess.Popen([sys.executable, str(HERE / "prototype" / "server.py"), str(PORT)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                call("POST", "/v1/_test/reset")
                break
            except Exception:
                time.sleep(0.1)
        for tid in sorted(REG):
            try:
                res = REG[tid]()
            except AssertionError as e:
                res = ("ERROR", "setup: " + str(e))
            except Exception as e:  # noqa
                res = ("ERROR", f"{type(e).__name__}: {e}")
            RESULTS[tid] = {"status": res[0], "note": res[1]}
    finally:
        srv.terminate()
    (HERE / "results.json").write_text(json.dumps(RESULTS, indent=1, ensure_ascii=False), encoding="utf-8")
    cnt = {}
    for v in RESULTS.values():
        cnt[v["status"]] = cnt.get(v["status"], 0) + 1
    print(len(RESULTS), "test case dipetakan;", cnt)
    for tid, v in sorted(RESULTS.items()):
        if v["status"] in ("FAIL", "ERROR"):
            print(tid, v["status"], v["note"])


if __name__ == "__main__":
    main()
