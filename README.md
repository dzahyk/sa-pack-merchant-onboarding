# SA Pack: Merchant Onboarding Portal

![SA Pack cover: the headline “A spec you can test.” beside five frosted-glass sheets standing for the documents from brief to API contract, joined by navy threads, with one thread broken and glowing orange to mark a gap found by testing](assets/cover.webp)

> **Simulated engagement by one person, fictional client, no real client.**
> Seluruh paket disusun dengan bantuan AI (Claude). Klien (PT Arunika Bayar), wawancara, dan angka bisnis adalah rekaan. Tidak ada klien, tim, atau sistem produksi nyata di balik dokumen ini.

**English summary.** An end-to-end System Analyst exercise for a fictional payment-gateway client that wants to replace email-and-spreadsheet merchant onboarding. It contains a client brief, simulated interviews, FSD, SRS, system design (architecture, ERD, sequence diagrams, OpenAPI, ADRs), a traceability matrix, a change request, a three-point WBS estimate written before the work and compared with a real hour log, and an AI-assisted QC experiment: 98 test cases generated from the SRS, 60 executed against a thin mock API, 17 defects logged. Documents are written in Indonesian. AI assistance and all limitations are stated explicitly.

---

## Daftar isi

1. [Konteks](#konteks)
2. [Hasil utama](#hasil-utama)
3. [Struktur repositori](#struktur-repositori)
4. [Urutan membaca yang disarankan](#urutan-membaca-yang-disarankan)
5. [Menjalankan ulang eksperimen QC](#menjalankan-ulang-eksperimen-qc)
6. [Metode eksperimen QC](#metode-eksperimen-qc)
7. [Peran AI dan penulis](#peran-ai-dan-penulis)
8. [Keterbatasan](#keterbatasan)

## Konteks

Klien fiktif, sebuah payment gateway menengah, menerima merchant baru lewat email dan spreadsheet: lambat, banyak pengajuan dikembalikan karena dokumen kurang, tanpa jejak audit, dan kunci API dikirim lewat email. Paket ini merancang portal onboarding self-service dan back-office review, mulai dari pendaftaran sampai merchant aktif dan menerima kunci API produksi.

Lingkup: pendaftaran, profil usaha, unggah dokumen, review dan keputusan, penilaian risiko, persetujuan empat mata untuk risiko tinggi, verifikasi rekening, kunci API, webhook, notifikasi, audit. Di luar lingkup: pembayaran, settlement, penagihan.

## Hasil utama

| Bagian | Hasil |
|--------|-------|
| Kebutuhan | 24 kebutuhan fungsional, 76 kriteria penerimaan, 8 NFR, 16 aturan bisnis |
| Desain | Arsitektur modular monolith, ERD 13 entitas, 4 sequence diagram, OpenAPI 9 endpoint kunci, 5 ADR |
| Estimasi | 34,7 jam (PERT, termasuk CR-001) vs **±0,27 jam** jam dinding sesi AI. Selisih besar dan penyebabnya dibahas di [estimate-vs-actual.md](02-estimation/estimate-vs-actual.md); waktu validasi manusia belum terukur |
| Test case | 98 dihasilkan dari SRS: 65 valid, 32 valid dengan asumsi/ambiguitas SRS, 1 sebagian dikarang, 0 dikarang seluruhnya |
| Eksekusi | 60 dijalankan terhadap mock: 56 lolos, 3 gagal, 1 ambigu; 38 tidak dapat dijalankan pada prototipe |
| Defect | 17: 3 implementasi, 14 spesifikasi/desain; Medium 6, Low 11; tidak ada High/Critical |
| Review ulang | 10 sampel berisiko ditinjau ulang; 2 kesalahan pada uji/review pertama ditemukan dan dikoreksi |

Pelajaran terbesar: celah paling berarti ada di **dokumen**, bukan di kode. Contoh: aturan alasan revisi ada di SRS tetapi tidak di FSD maupun OpenAPI, sehingga implementasi independen tidak menerapkannya (D-01).

## Struktur repositori

```
.
├── assets/cover.webp           Cover proyek (artwork disediakan penulis, judul ditambahkan)
├── 01-sa-pack/                 Paket System Analyst
│   ├── client-brief.md         Brief klien fiktif, tujuan G-01..G-05, lingkup
│   ├── interviews.md           Pertanyaan dan catatan wawancara fiktif, konflik K-1, K-2, O-1
│   ├── fsd.md                  Spesifikasi fungsional: aktor, hak akses, status, aturan bisnis
│   ├── srs.md                  Kebutuhan yang dapat diuji (FR-01..FR-24, NFR-01..NFR-08)
│   ├── design/
│   │   ├── architecture.md     Diagram komponen dan modul
│   │   ├── erd.md              Model data
│   │   ├── sequence-diagrams.md  SD-1..SD-4
│   │   └── openapi.yaml        Kontrak API kunci
│   ├── adr/                    ADR-001..ADR-005
│   ├── traceability.md         Tujuan → kebutuhan → desain → test → defect
│   ├── change-request-cr001.md Analisis dampak satu change request
│   └── technical-report.md     Laporan teknis
├── 02-estimation/
│   ├── wbs-estimate.md         Estimasi tiga titik, asumsi, register risiko (dibekukan sebelum kerja)
│   ├── hour-log.md             Log jam nyata
│   └── estimate-vs-actual.md   Selisih dan penyebabnya
└── 03-qc-experiment/
    ├── test-plan.md            Desain eksperimen, definisi kategori, keparahan
    ├── test-cases-raw.md       98 test case keluaran AI, apa adanya
    ├── test-case-review.md     Hasil review dan review ulang
    ├── test-case-matrix.md     Matriks per test case (dihasilkan skrip)
    ├── defect-log.md           17 defect dengan keparahan
    ├── metrics-report.md       Metrik dan cara membacanya
    ├── prototype/              Mock API (Python stdlib), README, NOTES asumsi
    ├── run_tests.py            Uji otomatis terhadap mock → results.json
    ├── build_reports.py        Matriks dan metrik dari data
    └── results.json            Hasil eksekusi terakhir
```

Diagram ditulis dalam Mermaid dan dirender langsung oleh GitHub.

## Urutan membaca yang disarankan

| Waktu yang dimiliki | Baca |
|---------------------|------|
| 5 menit | README ini, lalu [metrics-report.md](03-qc-experiment/metrics-report.md) |
| 20 menit | + [client-brief.md](01-sa-pack/client-brief.md), [fsd.md](01-sa-pack/fsd.md) bagian 3 dan 5, [architecture.md](01-sa-pack/design/architecture.md), [defect-log.md](03-qc-experiment/defect-log.md) |
| 1 jam | + [srs.md](01-sa-pack/srs.md), [ADR](01-sa-pack/adr/README.md), [traceability.md](01-sa-pack/traceability.md), [estimate-vs-actual.md](02-estimation/estimate-vs-actual.md), [technical-report.md](01-sa-pack/technical-report.md) |

## Menjalankan ulang eksperimen QC

Butuh Python 3 saja, tanpa pustaka tambahan.

```bash
cd 03-qc-experiment
python3 run_tests.py        # menyalakan mock di port 8099, menjalankan uji, menulis results.json
python3 build_reports.py    # menulis test-case-matrix.md dan mencetak metrik
```

Menjalankan mock secara manual: lihat [prototype/README.md](03-qc-experiment/prototype/README.md).

## Metode eksperimen QC

| Peran | Pelaku | Hanya membaca |
|-------|--------|---------------|
| Generator test case | Subagen Claude A | `srs.md` |
| Pembuat mock API | Subagen Claude B | `fsd.md`, `openapi.yaml` |
| Skrip uji, review, log defect | Claude (sesi utama) | Semuanya |

Subagen A dan B tidak saling melihat hasil kerja, dan tidak ada bug yang sengaja ditanam. Ketidakcocokan muncul dari tafsiran independen atas dokumen. Definisi kategori review (V/VA/PI/I/X) dan keparahan ada di [test-plan.md](03-qc-experiment/test-plan.md).

## Peran AI dan penulis

- **Claude** menulis draf seluruh dokumen, test case, mock, skrip uji, dan review.
- **Penulis** (Daffa Zahy Khairy) menetapkan tujuan paket, menyerahkan keputusan desain kepada Claude, meminta review ulang, dan menyetujui koreksinya. Penilaian per item oleh manusia independen belum dilakukan.

## Keterbatasan

- Satu proyek simulasi; tidak ada klien, tim, tekanan jadwal, atau Jira nyata.
- SRS, FSD, mock, test case, dan review dibuat atau ditinjau oleh model yang sama, sehingga titik buta bersama mungkin ada. Review ulang 10 sampel menemukan 2 kesalahan pada review pertama.
- Prototipe tipis: 9 endpoint, data di memori; NFR tidak diukur; 38 test case tidak dapat dijalankan.
- Satu kali jalan, tanpa pembanding test case buatan manusia; tidak ada klaim "AI lebih cepat/lebih baik".
- Kepatuhan regulasi tidak divalidasi; ambang risiko dan aturan lain adalah asumsi.
- Jam aktual adalah jam dinding sesi AI dengan resolusi satu menit; waktu validasi manusia belum terukur.
