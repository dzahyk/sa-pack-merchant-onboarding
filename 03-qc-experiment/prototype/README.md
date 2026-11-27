# Mock API Merchant Onboarding

> **Simulated engagement by one person, fictional client, no real client. Prototipe tipis untuk eksperimen, bukan sistem produksi.**

Mock API berbasis Python 3 standar (`http.server` + `json`), data di memori, mengikuti FSD dan OpenAPI.

## Menjalankan

```
python3 server.py 8081            # port lewat argumen (default 8081)
python3 server.py 8081 --auto-verify   # semua email dianggap terverifikasi
```

Server mendengarkan di `127.0.0.1`. Data hilang saat server berhenti (atau lewat `POST /v1/_test/reset`).

## Otentikasi

Header `Authorization: Bearer ROLE:USER_ID`, contoh `OWNER:own-1`, `DEVELOPER:dev-1`, `REVIEWER:rev-1`, `COMPLIANCE:comp-1`, `ADMIN:adm-1`. Token hilang/salah format memberi 401 `UNAUTHORIZED`.

Merchant dimiliki Owner dengan id `mer-<USER_ID>` (contoh Owner `own-1` memiliki `mer-own-1`); dibuat otomatis saat Owner pertama kali memakainya. Respons kesalahan: `{"error":{"code","message","missing?"}}`.

## Endpoint produk

| Method | Path |
|--------|------|
| POST | `/v1/applications` |
| GET | `/v1/applications/{id}` |
| PUT | `/v1/applications/{id}/profile` |
| PUT | `/v1/applications/{id}/documents/{docType}` |
| POST | `/v1/applications/{id}/submit` |
| POST | `/v1/applications/{id}/claim` |
| POST | `/v1/applications/{id}/decision` |
| POST | `/v1/merchants/{id}/api-keys` |
| PUT | `/v1/merchants/{id}/webhook` |

## Endpoint bantu pengujian (`/v1/_test/...`, tanpa otentikasi)

| Method | Path | Body | Fungsi |
|--------|------|------|--------|
| POST | `/v1/_test/reset` | - | Kosongkan semua data |
| POST | `/v1/_test/users/{userId}/verify-email` | `{"verified":true}` (opsional) | Setel email terverifikasi (atau cabut dengan `false`) |
| POST | `/v1/_test/merchants/{merchantId}/status` | `{"status":"PENDING\|ACTIVE\|SUSPENDED"}` | Setel status merchant |
| POST | `/v1/_test/merchants/{merchantId}/developers` | `{"userId":"dev-1"}` | Tautkan Developer ke merchant (undangan Owner) |
| POST | `/v1/_test/clock/advance` | `{"seconds","minutes","hours","days"}` | Majukan jam sistem (uji klaim 4 jam, kedaluwarsa 14 hari, ajukan ulang 30 hari, kunci lama 24 jam) |
| POST | `/v1/_test/applications/{id}/bank-verification` | `{"result":"MATCH\|MISMATCH\|UNAVAILABLE"}` | Simulasi hasil verifikasi rekening (BR-14) untuk pengajuan `APPROVED` |
| GET | `/v1/_test/audit` | - | Lihat log audit memori (BR-16) |

## Contoh alur cepat

```
H='Content-Type: application/json'
curl -X POST localhost:8081/v1/_test/users/own-1/verify-email
curl -X POST -H 'Authorization: Bearer OWNER:own-1' localhost:8081/v1/applications
curl -X PUT  -H 'Authorization: Bearer OWNER:own-1' -H "$H" localhost:8081/v1/applications/app-1/profile \
  -d '{"businessName":"Toko A","entityType":"PT","businessCategory":"RETAIL","expectedMonthlyVolume":100000000,"address":"Jl. X","contact":"08123"}'
curl -X PUT  -H 'Authorization: Bearer OWNER:own-1' -H "$H" localhost:8081/v1/applications/app-1/documents/OWNER_ID \
  -d '{"fileName":"id.pdf","contentType":"application/pdf","sizeBytes":1000}'
# ... TAX_ID, BANK_PROOF, DEED_OR_STATEMENT, lalu submit, claim, decision
```

## Cakupan aturan bisnis

BR-01 (dokumen wajib), BR-02 (risiko awal dan override), BR-03 (format/ukuran), BR-04 (maks 3 revisi), BR-05 (alasan tolak, ajukan ulang 30 hari, FRAUDULENT_DOCUMENT), BR-06 (kedaluwarsa 14 hari; pengingat tidak disimulasikan), BR-07 (satu reviewer, klaim lepas 4 jam), BR-08 (empat mata), BR-09, BR-10 (hash, tampil sekali, rotasi 24 jam), BR-11 (validasi URL dan secret; pengiriman webhook tidak disimulasikan), BR-14 (via endpoint bantu), BR-16 (log audit memori). BR-12/BR-13 (login/kata sandi) dan BR-15 (SLA/antrean) tidak berlaku pada endpoint ini.

Asumsi dan titik ambigu: lihat `NOTES.md`.
