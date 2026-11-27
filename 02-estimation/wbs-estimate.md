# Estimasi WBS (ditulis SEBELUM membangun)

> Simulated engagement by one person, fictional client, no real client. Disusun dengan bantuan AI (Claude).
> Dokumen ini dibekukan sebelum ada dokumen lain di paket dibuat. Setelah itu tidak diedit; selisih dibahas di `estimate-vs-actual.md`.

Domain: onboarding merchant payment gateway (klien fiktif "PT Arunika Bayar", dibuat di brief).

## Dasar estimasi

- Satuan: jam kerja. Metode: tiga titik, O (optimis), M (paling mungkin), P (pesimis).
- Rumus PERT: E = (O + 4M + P) / 6; SD = (P - O) / 6.
- **Perspektif estimasi:** usaha seorang analis junior yang bekerja sendiri dengan asisten AI, termasuk membaca dan memeriksa hasil. Bukan estimasi waktu tayang mesin.
- Estimasi disusun sebelum pekerjaan dimulai. Perencanaan awal (checklist dan pilihan domain, sekitar 0,5 jam) sudah berjalan dan dicatat di hour log sebagai pos 0.1, di luar tabel ini.

## WBS dan estimasi tiga titik

| ID | Pekerjaan | O | M | P | E | SD |
|----|-----------|---|---|---|---|----|
| 1.1 | Brief klien fiktif | 0.5 | 1 | 1.5 | 1.00 | 0.17 |
| 1.2 | Pertanyaan dan catatan wawancara | 1 | 1.5 | 2.5 | 1.58 | 0.25 |
| 1.3 | FSD | 2 | 3 | 5 | 3.17 | 0.50 |
| 1.4 | SRS | 2 | 3 | 5 | 3.17 | 0.50 |
| 1.5a | Diagram arsitektur | 0.5 | 1 | 1.5 | 1.00 | 0.17 |
| 1.5b | ERD | 0.5 | 1 | 1.5 | 1.00 | 0.17 |
| 1.5c | Sequence diagram (4) | 1 | 1.5 | 2.5 | 1.58 | 0.25 |
| 1.5d | OpenAPI API kunci | 1 | 1.5 | 2.5 | 1.58 | 0.25 |
| 1.6 | ADR (5) | 0.75 | 1 | 1.5 | 1.04 | 0.12 |
| 1.7 | Laporan teknis | 1 | 1.5 | 2.5 | 1.58 | 0.25 |
| 1.8 | Matriks keterlacakan | 0.5 | 1 | 1.5 | 1.00 | 0.17 |
| 1.9 | Satu putaran change request | 0.75 | 1 | 2 | 1.12 | 0.21 |
| 3.1 | Test plan | 0.5 | 1 | 1.5 | 1.00 | 0.17 |
| 3.2 | Generate test case dari SRS | 0.5 | 0.75 | 1.5 | 0.83 | 0.17 |
| 3.3 | Prototipe mock API | 2 | 3 | 6 | 3.33 | 0.67 |
| 3.4 | Jalankan dan review test case | 2 | 3 | 5 | 3.17 | 0.50 |
| 3.5 | Defect log | 0.5 | 1 | 1.5 | 1.00 | 0.17 |
| 3.6 | Laporan metrik QC | 0.5 | 0.75 | 1.25 | 0.79 | 0.12 |
| 2.1 | Laporan estimasi vs aktual | 0.75 | 1 | 1.5 | 1.04 | 0.12 |
| 4.1 | README, ringkasan portofolio, briefing | 1 | 1.5 | 2.5 | 1.58 | 0.25 |
| 2.2 | Overhead pencatatan jam | 0.25 | 0.5 | 1 | 0.54 | 0.12 |
| | **Total** | 19.5 | 30.5 | 51.25 | **32.1** | |

Rentang kasar yang saya pakai: **sekitar 20 jam (semua optimis) sampai 51 jam (semua pesimis); titik tengah 32 jam.**
Akar kuadrat jumlah varians (1.3 jam) tidak dipakai sebagai rentang kepercayaan, karena menganggap semua pekerjaan saling lepas padahal tidak (SRS bergantung pada FSD, test case pada SRS). Rentang yang jujur adalah rentang O-P di atas.

## Asumsi

1. Satu orang dengan asisten AI; tidak ada waktu tunggu klien karena klien fiktif.
2. Domain dan lingkup ditetapkan di awal: onboarding merchant (pendaftaran, verifikasi dokumen, aktivasi, kredensial API, webhook). Pembayaran/settlement di luar lingkup.
3. Prototipe adalah mock API kecil, bukan sistem produksi.
4. Test case dibuat dari SRS oleh Claude, lalu dinilai manual satu per satu.
5. "Defect" berasal dari celah/kontradiksi dokumen dan hasil menjalankan test terhadap mock; saya tidak mengklaim defect pada sistem nyata.
6. Wawancara dan klien fiktif; tidak ada tekanan, perubahan, atau ambiguitas nyata dari manusia lain.
7. Tidak ada tanggal, kontak, atau identitas pribadi di dokumen.

## Prediksi yang akan diuji

Estimasi di atas memakai perspektif analis junior. Saya menduga **jam nyata di sesi ini akan jauh di bawah 32 jam**, karena AI menyusun draf jauh lebih cepat daripada manusia. Dugaan ini akan dibandingkan dengan log jam nyata. Kalau benar, selisihnya bukan "efisiensi analis", melainkan perbedaan antara waktu menulis manual dan waktu menghasilkan draf oleh AI, dan itu yang akan saya tulis.

## Register risiko

| ID | Risiko | Kemungkinan | Dampak | Mitigasi |
|----|--------|-------------|--------|----------|
| R1 | Cakupan melebar (fitur tambahan masuk FSD/SRS) | Sedang | Tinggi | Lingkup dikunci di brief; hal di luar lingkup dicatat di daftar "out of scope" |
| R2 | Test case yang dihasilkan AI banyak yang tidak valid atau dikarang | Tinggi | Sedang | Review manual tiap test case; angka dilaporkan apa adanya |
| R3 | Dokumen tidak konsisten satu sama lain (FSD vs SRS vs OpenAPI) | Tinggi | Sedang | Matriks keterlacakan dan ID kebutuhan tunggal; pemeriksaan silang sebelum selesai |
| R4 | Prototipe mock memakan lebih lama dari rencana | Sedang | Sedang | Batasi ke 4 endpoint kunci; potong fitur sebelum memperpanjang jam |
| R5 | Catatan jam tidak akurat karena lupa mencatat | Sedang | Sedang | Catat saat pindah pekerjaan, pakai jam dinding |
| R6 | Klaim berlebihan di ringkasan portofolio/CV | Sedang | Tinggi | Setiap dokumen berlabel simulasi + bantuan AI; butir CV ditinjau terhadap daftar batasan |
| R7 | Pengguna tidak sempat membaca dan memahami hasil | Sedang | Tinggi | Dokumen briefing berisi keputusan utama dan alasannya |
| R8 | Alat/hook menghambat penulisan berkas (gate) | Sedang | Rendah | Terima sebagai overhead dan catat di log jika berarti |
