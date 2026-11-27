# Sequence Diagram

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude).

## SD-1 Submit pengajuan dan penghitungan risiko (FR-03..06)

```mermaid
sequenceDiagram
    actor O as Owner
    participant GW as API Gateway
    participant S as Onboarding Service
    participant DB as PostgreSQL
    participant Q as Antrean
    O->>GW: POST /applications/{id}/submit
    GW->>S: teruskan (token, peran OWNER)
    S->>DB: ambil profil + dokumen
    S->>S: cek dokumen wajib (BR-01), hitung risiko (BR-02)
    alt dokumen kurang
        S-->>O: 422 VALIDATION_ERROR + daftar kurang
    else lengkap
        S->>DB: status=SUBMITTED, risk_tier, submitted_at + audit
        S->>Q: event status_changed (email, webhook)
        S-->>O: 200 status SUBMITTED
    end
```

## SD-2 Review dan persetujuan empat mata, risiko tinggi (FR-08..13)

```mermaid
sequenceDiagram
    actor R as Reviewer
    actor C as Compliance
    participant S as Onboarding Service
    participant DB as PostgreSQL
    R->>S: POST /applications/{id}/claim
    S->>DB: set claimed_by jika masih SUBMITTED
    alt sudah diambil
        S-->>R: 409 ALREADY_CLAIMED
    else berhasil
        S-->>R: 200 IN_REVIEW
    end
    R->>S: POST /decision APPROVE (semua dokumen ACCEPTED)
    S->>DB: risiko HIGH => PENDING_COMPLIANCE + audit
    C->>S: POST /decision APPROVE
    S->>S: pastikan C != R (BR-08)
    alt orang sama
        S-->>C: 403 FORBIDDEN
    else berbeda
        S->>DB: APPROVED + audit
        S-->>C: 200 APPROVED
    end
```

## SD-3 Verifikasi rekening dan aktivasi (FR-14, FR-16)

```mermaid
sequenceDiagram
    participant S as Onboarding Service
    participant B as Adaptor Bank (simulasi)
    participant DB as PostgreSQL
    actor D as Developer
    S->>B: verifikasi rekening (attempt 1)
    alt MATCH
        S->>DB: ACTIVE, merchant ACTIVE + audit
        S->>S: event merchant.activated
    else UNAVAILABLE
        S->>B: ulangi (maks 3 percobaan)
        S->>DB: setelah 3x gagal => antrean manual reviewer
    else MISMATCH
        S->>DB: kembali ke reviewer
    end
    D->>S: POST /merchants/{id}/api-keys (PRODUCTION)
    S->>DB: cek merchant ACTIVE
    S-->>D: 201 kunci + rahasia (sekali tampil)
```

## SD-4 Pengiriman webhook dengan retry (FR-18)

```mermaid
sequenceDiagram
    participant S as Onboarding Service
    participant Q as Antrean
    participant W as Worker
    participant M as Endpoint merchant
    S->>Q: enqueue event
    loop maksimal 5 percobaan (jeda 1, 5, 30, 120, 600 detik)
        Q->>W: ambil pekerjaan
        W->>M: POST payload + X-Signature (HMAC-SHA256)
        alt 2xx
            W->>S: DELIVERED
        else non-2xx / timeout
            W->>Q: jadwalkan ulang
        end
    end
    W->>S: FAILED setelah percobaan ke-5 (kirim ulang manual tersedia)
```
