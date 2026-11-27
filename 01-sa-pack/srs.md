# Software Requirements Specification (SRS): Merchant Onboarding Portal

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude). Versi 1.0 (sebelum CR-001).

Dokumen ini **berdiri sendiri**: setiap kebutuhan memuat aturan dan angka yang diperlukan untuk diuji. Rujukan perilaku dan alasan ada di `fsd.md`.

## 1. Definisi

- **Pengajuan (application):** permohonan onboarding satu merchant.
- **Status pengajuan:** DRAFT, SUBMITTED, IN_REVIEW, NEEDS_REVISION, PENDING_COMPLIANCE, APPROVED, ACTIVE, REJECTED, EXPIRED.
- **Tingkat risiko:** LOW, MEDIUM, HIGH.
- **Jenis dokumen:** OWNER_ID, TAX_ID, BANK_PROOF, DEED_OR_STATEMENT, BENEFICIAL_OWNER_DECL.
- **Bentuk usaha:** PT, CV, PERORANGAN.
- **Kategori usaha berisiko tinggi:** HIGH_VALUE_DIGITAL, MONEY_TRANSFER, CRYPTO_RELATED. Kategori lain (contoh: RETAIL, FOOD, SERVICES, EDUCATION) tidak termasuk.
- Peran: OWNER, DEVELOPER, REVIEWER, COMPLIANCE, ADMIN.

## 2. Kebutuhan fungsional

Tiap kebutuhan memiliki kriteria penerimaan (AC) yang dapat diuji.

### FR-01 Registrasi akun
- AC-01.1 Registrasi menerima email, kata sandi, nama usaha. Email harus unik; duplikat ditolak.
- AC-01.2 Kata sandi minimal 10 karakter dan memuat huruf besar, huruf kecil, dan angka; selain itu ditolak.
- AC-01.3 Tautan verifikasi email berlaku 24 jam; setelah itu ditolak.
- AC-01.4 Akun belum dapat membuat pengajuan sebelum email terverifikasi.

### FR-02 Login dan penguncian
- AC-02.1 Kredensial benar menghasilkan token sesi.
- AC-02.2 Lima kali gagal berturut-turut mengunci akun 15 menit; login benar saat terkunci tetap ditolak.
- AC-02.3 Pesan gagal tidak membedakan "email tidak ada" dan "kata sandi salah".
- AC-02.4 Login berhasil mengatur ulang hitungan gagal.

### FR-03 Profil usaha
- AC-03.1 Field: nama usaha, bentuk usaha (PT/CV/PERORANGAN), kategori usaha, perkiraan volume bulanan (rupiah, bilangan bulat ≥ 0), alamat, kontak.
- AC-03.2 Profil hanya dapat diubah pada status DRAFT atau NEEDS_REVISION; selain itu ditolak.
- AC-03.3 Volume negatif atau non-bilangan bulat ditolak.

### FR-04 Unggah dokumen
- AC-04.1 Format yang diterima: PDF, JPG, PNG. Format lain ditolak.
- AC-04.2 Ukuran maksimal 5 MB (5.242.880 byte). Tepat 5 MB diterima; lebih ditolak.
- AC-04.3 Satu berkas aktif per jenis dokumen; unggahan baru menggantikan yang lama.
- AC-04.4 Berkas yang terdeteksi malware ditolak.
- AC-04.5 Unggah hanya pada status DRAFT atau NEEDS_REVISION.

### FR-05 Submit pengajuan
- AC-05.1 Submit hanya jika semua dokumen wajib ada: OWNER_ID, TAX_ID, BANK_PROOF, DEED_OR_STATEMENT; ditambah BENEFICIAL_OWNER_DECL jika risiko awal HIGH.
- AC-05.2 Jika ada yang kurang, submit ditolak dan respons memuat daftar jenis dokumen yang kurang.
- AC-05.3 Submit berhasil mengubah status menjadi SUBMITTED dan mencatat waktu submit.
- AC-05.4 Profil harus lengkap (semua field wajib terisi) sebelum submit.

### FR-06 Risiko awal
- AC-06.1 HIGH jika kategori ∈ {HIGH_VALUE_DIGITAL, MONEY_TRANSFER, CRYPTO_RELATED} atau volume ≥ 5.000.000.000.
- AC-06.2 MEDIUM jika bukan HIGH dan volume ≥ 500.000.000.
- AC-06.3 Selain itu LOW. Volume 499.999.999 → LOW; 500.000.000 → MEDIUM; 4.999.999.999 → MEDIUM; 5.000.000.000 → HIGH.
- AC-06.4 Reviewer dapat mengubah tingkat risiko dengan alasan tertulis wajib; tanpa alasan ditolak.
- AC-06.5 Jika risiko dinaikkan menjadi HIGH dan BENEFICIAL_OWNER_DECL belum ada, pengajuan tidak dapat disetujui; harus lewat revisi.

### FR-07 Antrean reviewer
- AC-07.1 Antrean memuat pengajuan SUBMITTED, diurutkan berdasarkan sisa waktu SLA terkecil lebih dulu.
- AC-07.2 SLA sejak submit: LOW 2 hari kerja, MEDIUM 3, HIGH 5. Yang melewati SLA ditandai.
- AC-07.3 Hanya REVIEWER (dan ADMIN untuk lihat) yang dapat melihat antrean.

### FR-08 Pengambilan pengajuan
- AC-08.1 REVIEWER mengambil pengajuan SUBMITTED; status menjadi IN_REVIEW dan tercatat pemegangnya.
- AC-08.2 Permintaan ambil kedua oleh reviewer lain ditolak dengan kode konflik "sudah diambil".
- AC-08.3 Tanpa aktivitas selama 4 jam, klaim dilepas dan status kembali SUBMITTED.

### FR-09 Verifikasi dokumen
- AC-09.1 Tiap dokumen diberi ACCEPTED atau REJECTED.
- AC-09.2 REJECTED wajib beralasan; tanpa alasan ditolak.

### FR-10 Permintaan revisi
- AC-10.1 Status menjadi NEEDS_REVISION; minimal satu dokumen REJECTED atau alasan umum wajib.
- AC-10.2 Maksimal 3 permintaan revisi per pengajuan; permintaan keempat ditolak (hanya setujui/tolak).
- AC-10.3 Merchant mengunggah ulang dokumen yang ditolak lalu submit ulang; status kembali SUBMITTED.

### FR-11 Persetujuan
- AC-11.1 Setuju hanya jika semua dokumen ACCEPTED.
- AC-11.2 Risiko LOW/MEDIUM: status menjadi APPROVED.
- AC-11.3 Risiko HIGH: status menjadi PENDING_COMPLIANCE.

### FR-12 Penolakan
- AC-12.1 Penolakan wajib kode alasan; status menjadi REJECTED.
- AC-12.2 Pengajuan baru oleh merchant yang sama ditolak sebelum 30 hari sejak penolakan.
- AC-12.3 Alasan FRAUDULENT_DOCUMENT melarang pengajuan ulang selamanya.

### FR-13 Persetujuan compliance (risiko tinggi)
- AC-13.1 Hanya COMPLIANCE yang dapat memutuskan pengajuan PENDING_COMPLIANCE.
- AC-13.2 COMPLIANCE yang sama dengan REVIEWER pengambil pengajuan tidak boleh memutuskan (user yang sama ditolak).
- AC-13.3 Setuju → APPROVED; tolak → REJECTED (alasan wajib).

### FR-14 Verifikasi rekening dan aktivasi
- AC-14.1 Setelah APPROVED, sistem menjalankan verifikasi rekening.
- AC-14.2 Hasil MATCH → status ACTIVE.
- AC-14.3 MISMATCH → kembali ke REVIEWER untuk keputusan.
- AC-14.4 UNAVAILABLE → diulang sampai 3 kali; setelah itu diserahkan ke reviewer manual.

### FR-15 Kunci sandbox
- AC-15.1 Kunci sandbox dapat dibuat setelah email terverifikasi, tanpa menunggu persetujuan.

### FR-16 Kunci produksi
- AC-16.1 Kunci produksi hanya dapat dibuat jika merchant ACTIVE; selain itu ditolak.
- AC-16.2 Rahasia kunci tampil sekali saat dibuat; respons berikutnya tidak memuatnya.
- AC-16.3 Rotasi menerbitkan kunci baru; kunci lama masih valid 24 jam lalu tidak valid.
- AC-16.4 Merchant SUSPENDED: permintaan memakai kunci produksi ditolak.

### FR-17 Konfigurasi webhook
- AC-17.1 URL harus HTTPS; HTTP ditolak.
- AC-17.2 URL ke alamat lokal/privat (localhost, 127.0.0.0/8, 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16) ditolak.
- AC-17.3 Rahasia tanda tangan tampil sekali.
- AC-17.4 Event uji dapat dikirim ke endpoint.

### FR-18 Pengiriman webhook
- AC-18.1 Event: application.status_changed, merchant.activated, merchant.suspended.
- AC-18.2 Payload ditandatangani HMAC-SHA256 dengan rahasia webhook.
- AC-18.3 Respons non-2xx atau timeout: dicoba ulang 5 kali dengan jeda 1, 5, 30, 120, 600 detik.
- AC-18.4 Setelah percobaan ke-5 gagal, status pengiriman FAILED; merchant dapat mengirim ulang manual.

### FR-19 Notifikasi email
- AC-19.1 Setiap perubahan status mengirim email ke Owner.
- AC-19.2 Email revisi memuat daftar dokumen ditolak beserta alasan.

### FR-20 Pengingat dan kedaluwarsa
- AC-20.1 Pada NEEDS_REVISION, pengingat dikirim di hari ke-3 dan ke-7.
- AC-20.2 Hari ke-14 tanpa submit ulang: status EXPIRED.
- AC-20.3 Pengajuan EXPIRED dapat dibuka kembali sebagai DRAFT (diajukan ulang).

### FR-21 Suspend dan aktifkan
- AC-21.1 Hanya ADMIN yang dapat suspend/aktifkan; alasan wajib.
- AC-21.2 Merchant SUSPENDED tidak dapat memakai kunci produksi (lihat AC-16.4).
- AC-21.3 Aktivasi kembali memulihkan akses.

### FR-22 Log audit
- AC-22.1 Perubahan status, keputusan, penerbitan/rotasi kunci, dan penguncian akun dicatat: pelaku, waktu, objek, alasan.
- AC-22.2 Log tidak dapat diubah atau dihapus oleh peran apa pun.
- AC-22.3 Hanya COMPLIANCE dan ADMIN dapat melihat log audit.

### FR-23 Status pengajuan
- AC-23.1 OWNER/DEVELOPER dapat melihat status, dokumen dan alasan penolakan per dokumen untuk pengajuannya sendiri.
- AC-23.2 Akses ke pengajuan merchant lain ditolak.

### FR-24 Laporan SLA
- AC-24.1 Laporan menampilkan median durasi per tingkat risiko, persentase melewati SLA, jumlah per status, untuk rentang tanggal yang dipilih.

## 3. Kebutuhan non-fungsional

| ID | Kebutuhan |
|----|-----------|
| NFR-01 | Kinerja: p95 latensi API ≤ 500 ms pada 50 permintaan/detik |
| NFR-02 | Ketersediaan: 99,5% per bulan |
| NFR-03 | Keamanan: TLS 1.2+; kata sandi di-hash; rahasia kunci/webhook hanya disimpan sebagai hash atau terenkripsi |
| NFR-04 | Rate limit 60 permintaan/menit per kunci/pengguna; melebihi → 429 |
| NFR-05 | Data pribadi dan dokumen terenkripsi saat disimpan |
| NFR-06 | Retensi log audit 5 tahun |
| NFR-07 | Otorisasi berbasis peran ditegakkan di sisi server pada setiap endpoint |
| NFR-08 | Seluruh waktu disimpan UTC; format ISO 8601 |

## 4. Format kesalahan API

Respons kesalahan berbentuk `{"error":{"code":"...","message":"..."}}`. Kode: `VALIDATION_ERROR` (422), `UNAUTHORIZED` (401), `FORBIDDEN` (403), `NOT_FOUND` (404), `STATE_CONFLICT` (409), `ALREADY_CLAIMED` (409), `FILE_TOO_LARGE` (413), `UNSUPPORTED_MEDIA_TYPE` (415), `RATE_LIMITED` (429).

## 5. Di luar lingkup

Pembayaran, settlement, penagihan, aplikasi mobile, KYC pihak ketiga sungguhan.
