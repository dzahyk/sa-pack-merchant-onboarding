# Laporan Teknis: Portal Onboarding Merchant

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude). Klien, wawancara, dan angka bisnis fiktif.

## 1. Ringkasan

Laporan ini merangkum hasil analisis dan desain portal onboarding merchant untuk klien fiktif PT Arunika Bayar: apa yang dibangun di atas kertas, keputusan utamanya, bukti bahwa desain dapat diuji, dan hal yang masih terbuka. Dokumen rinci: `client-brief.md`, `interviews.md`, `fsd.md`, `srs.md`, `design/`, `adr/`, `traceability.md`, `change-request-cr001.md`, serta folder `03-qc-experiment/`.

## 2. Masalah dan tujuan

Onboarding manual (email + spreadsheet) lambat, banyak pengajuan dikembalikan, tanpa jejak audit, dan kunci API dikirim lewat email (angka fiktif di brief). Lima tujuan terukur G-01 s/d G-05.

## 3. Solusi dalam satu halaman

- Portal self-service untuk merchant, back-office untuk reviewer/compliance/admin, satu **Onboarding Service** modular (ADR-001) di atas PostgreSQL, object storage terenkripsi (ADR-004), antrean untuk pekerjaan latar (ADR-003), adaptor verifikasi rekening yang dapat diganti (ADR-002), audit append-only (ADR-005).
- Siklus status pengajuan: DRAFT → SUBMITTED → IN_REVIEW → NEEDS_REVISION/APPROVED/PENDING_COMPLIANCE/REJECTED → ACTIVE (+ EXPIRED).
- Aturan yang paling menentukan: penghitungan risiko (kategori dan ambang volume), empat mata untuk risiko tinggi, maksimal 3 revisi, kunci produksi hanya untuk merchant ACTIVE dan rahasia tampil sekali, retry webhook 5 kali.

## 4. Keputusan desain penting dan alasannya

| Keputusan | Alasan singkat | Alternatif yang ditolak |
|-----------|----------------|--------------------------|
| Modular monolith | Beban kecil (±25 pengajuan/hari), konsistensi status+audit | Mikroservis |
| Antrean untuk webhook/email | API tetap cepat, retry terkelola | Kirim sinkron |
| Adaptor bank | Penyedia belum dipilih | Integrasi langsung |
| Dokumen di object storage | Sensitif, ukuran, kontrol akses | BLOB di basis data |
| Audit append-only dalam transaksi yang sama | Konsistensi dan jejak | Layanan log terpisah |

Penyelesaian konflik pemangku kepentingan (K-1 jumlah dokumen, K-2 retry webhook, O-1 merchant tidak membalas) dicatat di `interviews.md` dan menjadi aturan BR-01, BR-11, BR-06.

## 5. Pertimbangan keamanan dan kepatuhan

- Rahasia kunci dan webhook disimpan sebagai hash atau terenkripsi, tampil sekali (BR-10, NFR-03).
- Webhook ditandatangani HMAC-SHA256; URL harus HTTPS dan bukan alamat lokal/privat untuk mencegah SSRF (BR-11).
- Kunci lama berlaku 24 jam setelah rotasi.
- Otorisasi di sisi server per peran (NFR-07); empat mata untuk risiko tinggi (BR-08).
- **Kepatuhan regulasi tidak divalidasi.** Tidak ada penasihat hukum dalam simulasi ini; ambang risiko, masa simpan, dan kategori berisiko adalah asumsi.

## 6. Bukti bahwa desain dapat diuji

- 98 test case dibuat dari SRS oleh Claude (subagen yang hanya melihat SRS), mock API dibuat oleh subagen lain yang hanya melihat FSD dan OpenAPI, lalu 60 test case dijalankan. Hasil: 56 lolos, 3 gagal, 1 ambigu; 17 defect tercatat (3 implementasi, 14 spesifikasi/desain; tidak ada High atau Critical). Dua koreksi lahir dari review ulang 10 sampel (oleh Claude, koreksi disetujui Daffa): satu hasil uji yang terlalu longgar (TC-061) dan satu defect desain baru (D-17). Rincian dan keterbatasan: `03-qc-experiment/metrics-report.md`.
- Pelajaran utama: celah paling berarti ada di dokumen, bukan kode. Contoh: aturan alasan revisi (AC-10.1) ada di SRS tetapi tidak di FSD/OpenAPI, sehingga implementasi independen tidak menerapkannya (D-01); antrean compliance ada di FSD tetapi tidak di SRS (D-06).

## 7. Keterbatasan

- Simulasi satu orang dengan bantuan AI; tanpa klien, tanpa tim, tanpa tekanan jadwal.
- SRS, FSD, mock, test case, dan review semuanya dibuat atau ditinjau oleh model yang sama; titik buta bersama mungkin ada.
- Prototipe tipis (sembilan endpoint, data di memori); bukan sistem produksi; NFR tidak diukur.
- OpenAPI hanya mencakup sembilan operasi kunci; 10 dari 24 kebutuhan fungsional tidak punya kontrak API (`traceability.md`).

## 8. Pertanyaan terbuka untuk klien nyata

1. Ambang volume dan daftar kategori berisiko (BR-02).
2. Jumlah dokumen wajib per tingkat risiko (K-1).
3. Penyedia verifikasi rekening dan SLA-nya.
4. Retensi dokumen merchant yang ditolak; lokasi penyimpanan data.
5. Definisi hari kerja dan kalender libur untuk SLA.
6. Keputusan atas defect spesifikasi D-04 s/d D-16.
