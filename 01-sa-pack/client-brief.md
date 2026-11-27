# Client Brief: Merchant Onboarding Portal

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude). Semua nama perusahaan, angka, dan peran di dokumen ini fiktif.

| Item | Isi |
|------|-----|
| Klien (fiktif) | PT Arunika Bayar, penyedia payment gateway menengah |
| Proyek | Portal onboarding merchant (self-service + back-office review) |
| Peran penulis | System Analyst (simulasi) |
| Versi | 1.0 |

## 1. Latar belakang

Arunika Bayar menerima merchant baru lewat email dan spreadsheet. Data fiktif yang diberikan klien di awal proyek:

- Rata-rata onboarding 9 hari kerja dari pendaftaran sampai merchant bisa bertransaksi.
- Sekitar 35% pengajuan dikembalikan karena dokumen tidak lengkap, dan baru ketahuan setelah 2-3 hari.
- Tidak ada jejak audit yang rapi: siapa menyetujui apa, kapan, tidak tercatat terstruktur.
- Kredensial API dikirim lewat email, yang dinilai tim keamanan klien sebagai risiko.

(Angka-angka ini fiktif dan berfungsi sebagai baseline untuk target; bukan data nyata.)

## 2. Tujuan bisnis

| ID | Tujuan | Ukuran keberhasilan (target fiktif) |
|----|--------|-------------------------------------|
| G-01 | Mempercepat onboarding | Median ≤ 3 hari kerja untuk merchant risiko rendah |
| G-02 | Mengurangi pengembalian karena dokumen tidak lengkap | Kelengkapan saat submit ≥ 80% |
| G-03 | Jejak audit lengkap | 100% perubahan status tercatat siapa/kapan/alasan |
| G-04 | Kredensial API tidak lewat email | 0 kredensial dikirim via email |
| G-05 | Kepatuhan: persetujuan risiko tinggi memakai dua orang | 100% merchant risiko tinggi disetujui dua pihak |

## 3. Ruang lingkup

**Dalam lingkup:** pendaftaran akun merchant, profil bisnis, unggah dokumen, review dan keputusan oleh tim onboarding, penilaian tingkat risiko, aktivasi, penerbitan kunci API (sandbox dan produksi), konfigurasi webhook, notifikasi, log audit, laporan SLA dasar.

**Di luar lingkup (dikunci, perubahan lewat change request):** pemrosesan pembayaran, settlement, penagihan/biaya, aplikasi mobile, integrasi ke layanan KYC pihak ketiga (dimodelkan sebagai layanan simulasi), multi-bahasa selain Indonesia.

## 4. Pemangku kepentingan

| Peran | Kepentingan |
|-------|-------------|
| Pemilik merchant | Cepat aktif, tahu apa yang kurang |
| Developer merchant | Kunci API dan webhook yang jelas |
| Reviewer onboarding (ops) | Antrean yang jelas, beban terukur |
| Compliance officer | Persetujuan risiko tinggi, jejak audit |
| Admin platform | Suspend/aktifkan merchant |
| Tim engineering klien | Integrasi, keamanan, operasional |

## 5. Batasan dan asumsi

- Layanan verifikasi identitas/bank pihak ketiga dimodelkan sebagai antarmuka; di prototipe diganti simulasi.
- Hanya satu lingkungan produksi dan satu sandbox.
- Kepatuhan regulasi (mis. pelindungan data pribadi, ketentuan otoritas) mengikuti prinsip umum; **validasi hukum di luar kemampuan simulasi ini** dan harus dikonfirmasi tim legal klien nyata.
- Klien fiktif, jadi tidak ada keputusan bisnis nyata; keputusan yang diambil penulis dicatat di ADR.

## 6. Keluaran yang diminta

Wawancara pemangku kepentingan, FSD, SRS, desain sistem (arsitektur, ERD, sequence diagram, OpenAPI), ADR, laporan teknis, estimasi, rencana dan hasil uji.
