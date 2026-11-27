# Log Defect

> **Simulated engagement by one person, fictional client, no real client.** Dibuat dengan bantuan AI (Claude). Status "Terbuka" berarti belum diperbaiki di dokumen/prototipe; tidak ada klien nyata yang mengonfirmasi.

Definisi keparahan ada di `test-plan.md`. Tidak ada defect Critical atau High yang ditemukan.

| ID | Jenis | Keparahan | Ditemukan oleh | Ringkasan | TC | Status |
|----|-------|-----------|----------------|-----------|----|--------|
| D-01 | Implementasi | Medium | Eksekusi | Permintaan revisi tanpa dokumen ditolak dan tanpa alasan umum diterima | TC-045 | Terbuka |
| D-02 | Implementasi | Low | Eksekusi | Reviewer memutuskan PENDING_COMPLIANCE mendapat 409, bukan 403 | TC-055 | Terbuka |
| D-03 | Implementasi | Low | Eksekusi | Waktu audit berupa epoch, bukan ISO 8601 UTC | TC-098 | Terbuka |
| D-04 | Spesifikasi | Medium | Generator + review | "Diulang N kali" ambigu pada retry bank dan webhook | TC-061, 072, 073 | Terbuka |
| D-05 | Spesifikasi | Medium | Generator + eksekusi | Status setelah MISMATCH/UNAVAILABLE tidak didefinisikan; transisi tidak ada di diagram FSD | TC-060 | Terbuka |
| D-06 | Spesifikasi | Medium | Review | FSD punya antrean compliance, SRS tidak memberi aksesnya | TC-038 | Terbuka |
| D-07 | Spesifikasi + implementasi | Medium | Generator + eksekusi | Pembukaan kembali pengajuan EXPIRED: FSD (pengajuan sama) vs mock (pengajuan baru, data lama hilang) | TC-078 | Terbuka |
| D-08 | Spesifikasi | Low | Review + eksekusi | Ubah risiko tidak punya operasi sendiri; AC-06.5 ambigu | TC-035 | Terbuka |
| D-09 | Spesifikasi | Low | Generator | Batas hari ke-30 untuk pengajuan ulang | TC-053 | Terbuka |
| D-10 | Spesifikasi | Low | Generator | Field profil wajib tidak ditegaskan | TC-027 | Terbuka |
| D-11 | Spesifikasi | Low | Generator | Perilaku tepat di batas 24 jam / 15 menit | TC-005, 010 | Terbuka |
| D-12 | Spesifikasi | Low | Generator | Peran yang boleh melihat laporan SLA tidak disebut | TC-088 | Terbuka |
| D-13 | Desain (OpenAPI) | Low | Review + eksekusi | maximum 5242880 di skema vs 413 di SRS | TC-020 | Terbuka |
| D-14 | Desain (OpenAPI) | Low | Eksekusi | Waktu submit tidak ada di skema, AC-05.3 tak terverifikasi | TC-024 | Terbuka |
| D-15 | Desain (OpenAPI) | Low | Review | Tidak ada operasi baca kunci untuk AC-16.2 | TC-063 | Terbuka |
| D-16 | Spesifikasi (lintas bidang) | Low | Generator | Kode kesalahan banyak penolakan tidak dipetakan | TC-006, 022, 046, 064, 067 | Terbuka |
| D-17 | Desain (ERD) | Medium | Review ulang 10 sampel | ERD hanya satu `role` per USER, sehingga aturan empat mata per pengguna (AC-13.2) tidak bermakna atau ERD kurang | TC-056 | Terbuka |

Ringkasan: 17 defect; 3 implementasi, 14 spesifikasi/desain (termasuk satu gabungan). Medium 6, Low 11.

### D-17 (Medium): satu peran per pengguna vs aturan empat mata
- **Ditemukan:** saat review terpandu 10 sampel, bukan oleh generator atau review pertama.
- **Masalah:** `erd.md` memberi `USER` satu kolom `role`. Jika satu pengguna hanya punya satu peran, seorang REVIEWER tidak mungkin juga COMPLIANCE, sehingga AC-13.2 ("COMPLIANCE yang sama dengan REVIEWER pengambil tidak boleh memutuskan") tidak pernah bisa terjadi. Kalau organisasi klien mengizinkan satu orang memegang dua peran (umum di tim kecil), ERD salah dan kontrol empat mata harus diperiksa per orang, bukan per peran.
- **Mengapa uji lolos:** token mock `ROLE:USER_ID` mengizinkan id pengguna yang sama dipakai dengan peran berbeda, sehingga kasusnya bisa disimulasikan meski desain data tidak mendukungnya.
- **Saran:** putuskan bersama klien apakah satu orang boleh dua peran; jika ya, ubah ERD menjadi tabel `USER_ROLE` dan tegaskan pemeriksaan empat mata berbasis `user_id`.

## Rincian defect terkonfirmasi eksekusi

### D-01 (Medium): revisi tanpa alasan
- **Diharapkan (AC-10.1):** NEEDS_REVISION hanya jika minimal satu dokumen REJECTED atau ada alasan umum.
- **Aktual:** `REQUEST_REVISION` dengan semua dokumen ACCEPTED dan tanpa catatan menghasilkan 200 dan status NEEDS_REVISION.
- **Dampak:** merchant menerima permintaan revisi tanpa tahu apa yang harus diperbaiki, padahal mengurangi kebingungan seperti ini adalah keluhan inti di wawancara (merchant pilot) dan tujuan G-02.
- **Akar masalah:** FSD 6.4 dan OpenAPI tidak menuliskan aturan ini; hanya SRS yang menuliskannya. Pembuat mock hanya membaca FSD dan OpenAPI. Ini kegagalan ketertelusuran FSD → SRS → OpenAPI, bukan semata kesalahan implementator.
- **Saran:** tambahkan aturan ke FSD dan skema `Decision`.

### D-02 (Low): kode 409 menggantikan 403
- **Diharapkan (AC-13.1, NFR-07):** peran yang tidak berhak ditolak 403.
- **Aktual:** `REVIEWER` mengirim keputusan pada pengajuan PENDING_COMPLIANCE mendapat 409 `STATE_CONFLICT`; ADMIN dan OWNER mendapat 403.
- **Dampak:** pemeriksaan status mendahului pemeriksaan peran, sehingga peran tak berhak mengetahui status pengajuan. Kebocoran kecil, tetapi menyalahi urutan pemeriksaan yang diinginkan (otorisasi sebelum status).
- **Catatan:** urutan pemeriksaan galat tercatat di NOTES.md #8 prototipe sebagai keputusan pembuat mock; FSD tidak mengaturnya.

### D-03 (Low): format waktu audit
- **Diharapkan (NFR-08):** ISO 8601 UTC.
- **Aktual:** log audit mock menyimpan `at` sebagai angka epoch desimal.
- **Catatan:** log hanya dapat dilihat lewat endpoint bantu pengujian; keparahan dinilai Low karena konversi mudah, tetapi pelanggaran NFR tetap nyata.

## Catatan tentang defect spesifikasi

D-04 s/d D-16 sebagian besar ditemukan lewat pertanyaan terbuka yang dicatat generator test case atau lewat telaah saya, bukan lewat kegagalan eksekusi. Nilainya adalah menunjukkan bahwa SRS yang "tampak lengkap" masih punya celah. Karena penulis SRS dan peninjau adalah model yang sama, mungkin ada celah lain yang tidak terlihat.
