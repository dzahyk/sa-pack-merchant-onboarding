# Matriks Keterlacakan

> **Simulated engagement by one person, fictional client, no real client.** Dibuat dengan bantuan AI (Claude); tabel dihasilkan dari data (daftar test case dan hasil eksekusi), pemetaan tujuan/desain diketik penulis.

Rantai: tujuan bisnis (G) → kebutuhan (FR) → aturan FSD → modul desain / endpoint OpenAPI → diagram urutan / ADR → test case → hasil → defect.

| FR | Tujuan | FSD | Modul | OpenAPI | SD | ADR | Test case | Hasil (PASS/FAIL/NE) | Defect |
|----|--------|-----|-------|---------|----|-----|-----------|----------------------|--------|
| FR-01 | G-04 | BR-13, 6.1 | Identity | - | - | - | TC-001, TC-002, TC-003, TC-004, TC-005, TC-006 | 1/0/5 | D-11, D-16 |
| FR-02 | G-03 | BR-12 | Identity | - | - | - | TC-007, TC-008, TC-009, TC-010, TC-011 | 0/0/5 | D-11 |
| FR-03 | G-02 | 6.2 | Application | PUT /applications/{id}/profile | SD-1 | - | TC-012, TC-013, TC-014, TC-015, TC-016 | 5/0/0 | - |
| FR-04 | G-02 | BR-03 | Application | PUT /applications/{id}/documents/{docType} | SD-1 | ADR-004 | TC-017, TC-018, TC-019, TC-020, TC-021, TC-022, TC-023 | 6/0/1 | D-13, D-16 |
| FR-05 | G-01, G-02 | BR-01 | Application | POST /applications/{id}/submit | SD-1 | - | TC-024, TC-025, TC-026, TC-027 | 4/0/0 | D-10, D-14 |
| FR-06 | G-05 | BR-02 | Application | submit; decision.riskOverride | SD-1 | - | TC-028, TC-029, TC-030, TC-031, TC-032, TC-033, TC-034, TC-035 | 8/0/0 | D-08 |
| FR-07 | G-01 | BR-15 | Review | - | - | - | TC-036, TC-037, TC-038 | 0/0/3 | D-06 |
| FR-08 | G-01 | BR-07 | Review | POST /applications/{id}/claim | SD-2 | - | TC-039, TC-040, TC-041 | 3/0/0 | - |
| FR-09 | G-02 | 6.4 | Review | POST /applications/{id}/decision | SD-2 | - | TC-042, TC-043 | 2/0/0 | - |
| FR-10 | G-02 | BR-04 | Review | POST /applications/{id}/decision | SD-2 | - | TC-044, TC-045, TC-046, TC-047 | 3/1/0 | D-01, D-16 |
| FR-11 | G-01, G-05 | 6.4 | Review | POST /applications/{id}/decision | SD-2 | - | TC-048, TC-049, TC-050 | 3/0/0 | - |
| FR-12 | G-03 | BR-05 | Review | POST /applications/{id}/decision | SD-2 | - | TC-051, TC-052, TC-053, TC-054 | 4/0/0 | D-09 |
| FR-13 | G-05 | BR-08, 6.5 | Review | POST /applications/{id}/decision | SD-2 | - | TC-055, TC-056, TC-057, TC-058 | 3/1/0 | D-02, D-17 |
| FR-14 | G-01 | BR-14 | Activation | - | SD-3 | ADR-002 | TC-059, TC-060, TC-061 | 2/0/0 (+1 AMBIGUOUS) | D-04, D-05 |
| FR-15 | G-04 | BR-09 | Credentials | POST /merchants/{id}/api-keys | - | - | TC-062 | 1/0/0 | - |
| FR-16 | G-04 | BR-09, BR-10 | Credentials | POST /merchants/{id}/api-keys | SD-3 | - | TC-063, TC-064, TC-065, TC-066, TC-067 | 2/0/3 | D-15, D-16 |
| FR-17 | G-04 | BR-11 | Webhook | PUT /merchants/{id}/webhook | - | - | TC-068, TC-069, TC-070 | 3/0/0 | - |
| FR-18 | G-04 | BR-11 | Webhook | - | SD-4 | ADR-003 | TC-071, TC-072, TC-073 | 0/0/3 | D-04 |
| FR-19 | G-02 | 6.8 | Notification | - | - | ADR-003 | TC-074, TC-075 | 0/0/2 | - |
| FR-20 | G-02 | BR-06 | Notification | - | - | ADR-003 | TC-076, TC-077, TC-078 | 2/0/1 | D-07 |
| FR-21 | G-03 | 6.9 | Activation | - | - | - | TC-067, TC-079, TC-080, TC-081, TC-082 | 0/0/5 | D-16 |
| FR-22 | G-03 | BR-16 | Audit & Report | - | - | ADR-005 | TC-083, TC-084, TC-085 | 1/0/2 | - |
| FR-23 | G-02 | 6.4 | Application | GET /applications/{id} | - | - | TC-086, TC-087 | 2/0/0 | - |
| FR-24 | G-01 | 6.10 | Audit & Report | - | - | - | TC-088, TC-089 | 0/0/2 | D-12 |

## Temuan dari matriks

- FR tanpa kontrak di OpenAPI (10 dari 24): FR-01, FR-02, FR-07, FR-14, FR-18, FR-19, FR-20, FR-21, FR-22, FR-24. OpenAPI memang hanya mencakup API kunci, tetapi akibatnya fungsi-fungsi ini tidak dapat diuji pada prototipe (lihat alasan 38 test case yang tidak dapat dieksekusi di `metrics-report.md`).
- Setiap FR punya minimal satu test case; setiap tujuan G-01 s/d G-05 punya minimal satu FR.
- Rantai terputus yang ditemukan lewat matriks: FSD 6.5 (antrean compliance) tidak punya FR di SRS (D-06); aturan revisi di AC-10.1 tidak ada di FSD maupun OpenAPI (D-01).
- Kolom Defect memakai pemetaan AC-ke-defect dari `defect-log.md`; satu defect dapat muncul di beberapa FR bila test case-nya mencakup beberapa AC.

NFR-01 s/d NFR-08 dipetakan ke TC-090 s/d TC-098 (semuanya NFR, tidak dapat dieksekusi pada mock kecuali TC-097 dan TC-098).
