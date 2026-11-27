# Arsitektur Sistem

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude).

## Konteks dan komponen

```mermaid
flowchart LR
    subgraph Pengguna
      M[Merchant Owner / Developer]
      R[Reviewer / Compliance / Admin]
    end
    M --> PORTAL[Merchant Portal - web]
    R --> BO[Back-office - web]
    PORTAL --> GW[API Gateway]
    BO --> GW
    EXT[Sistem merchant - webhook] <-- HMAC --> WORK
    GW --> SVC[Onboarding Service - modular monolith]
    SVC --> DB[(PostgreSQL)]
    SVC --> OBJ[(Object storage - dokumen terenkripsi)]
    SVC --> Q[[Antrean pekerjaan]]
    Q --> WORK[Worker: webhook, email, pengingat, kedaluwarsa]
    WORK --> MAIL[Penyedia email]
    SVC --> SCAN[Pemindai malware]
    SVC --> BANK[Adaptor verifikasi rekening - simulasi]
    SVC --> AUD[(Tabel audit append-only)]
```

## Modul di dalam Onboarding Service

| Modul | Tanggung jawab | FR |
|-------|----------------|----|
| Identity | Registrasi, login, penguncian, peran | FR-01, FR-02 |
| Application | Profil, dokumen, submit, status, risiko | FR-03 s/d FR-06, FR-23 |
| Review | Antrean, klaim, keputusan, empat mata | FR-07 s/d FR-13 |
| Activation | Verifikasi rekening, aktivasi, suspend | FR-14, FR-21 |
| Credentials | Kunci sandbox/produksi, rotasi | FR-15, FR-16 |
| Webhook | Konfigurasi, pengiriman, retry | FR-17, FR-18 |
| Notification | Email, pengingat, kedaluwarsa | FR-19, FR-20 |
| Audit & Report | Log audit, laporan SLA | FR-22, FR-24 |

## Catatan desain

- **Modular monolith**, bukan mikroservis, karena satu tim kecil dan beban sekitar 25 pengajuan/hari (ADR-001).
- Pekerjaan asinkron (webhook, email, pengingat) lewat antrean agar API cepat dan retry terkelola (ADR-003).
- Dokumen tidak disimpan di basis data, tetapi di object storage terenkripsi (ADR-004).
- Audit memakai tabel append-only; izin tulis hanya INSERT (ADR-005).
- Adaptor verifikasi rekening diisolasi di balik antarmuka sehingga layanan nyata bisa menggantikan simulasi (ADR-002).
