# Matriks Test Case

> Simulated engagement by one person, fictional client, no real client. Dihasilkan oleh `build_reports.py` dari `test-cases-raw.md`, `results.json`, dan review manual.

Legenda review: V valid; VA valid dengan asumsi/ambiguitas SRS; PI sebagian diciptakan; I diciptakan; X tidak valid. Eksekusi: PASS/FAIL terhadap mock; NOT_EXECUTABLE = tidak dapat dijalankan pada prototipe; AMBIGUOUS = dijalankan tetapi hasil tidak dapat diputuskan karena ambiguitas SRS.

| TC | Kebutuhan | AC | Judul | Jenis | Lapisan | Prio | Review | Eksekusi | Defect |
|----|-----------|----|-------|-------|---------|------|--------|----------|--------|
| TC-001 | FR-01 | AC-01.1 | Registrasi dengan data valid | positive | API | P1 | V | NOT_EXECUTABLE | - |
| TC-002 | FR-01 | AC-01.1 | Registrasi email duplikat ditolak | negative | API | P1 | V | NOT_EXECUTABLE | - |
| TC-003 | FR-01 | AC-01.2 | Batas panjang kata sandi 9 vs 10 karakter | boundary | API | P1 | V | NOT_EXECUTABLE | - |
| TC-004 | FR-01 | AC-01.2 | Kata sandi kurang kelas karakter | negative | API | P1 | V | NOT_EXECUTABLE | - |
| TC-005 | FR-01 | AC-01.3 | Batas kedaluwarsa tautan verifikasi 24 jam | boundary | API | P1 | VA | NOT_EXECUTABLE | D-11 |
| TC-006 | FR-01 | AC-01.4 | Buat pengajuan sebelum email terverifikasi | negative | API | P1 | VA | PASS | D-16 |
| TC-007 | FR-02 | AC-02.1 | Login kredensial benar | positive | API | P1 | V | NOT_EXECUTABLE | - |
| TC-008 | FR-02 | AC-02.2, AC-02.4 | Empat gagal lalu sukses tidak mengunci dan mengatur ulang hitungan | boundary | API | P1 | V | NOT_EXECUTABLE | - |
| TC-009 | FR-02 | AC-02.2 | Lima gagal berturut-turut mengunci akun | negative | API | P1 | V | NOT_EXECUTABLE | - |
| TC-010 | FR-02 | AC-02.2 | Akun terbuka lagi setelah 15 menit | boundary | API | P2 | VA | NOT_EXECUTABLE | D-11 |
| TC-011 | FR-02 | AC-02.3 | Pesan gagal login seragam | negative | API | P1 | V | NOT_EXECUTABLE | - |
| TC-012 | FR-03 | AC-03.1 | Simpan profil usaha lengkap | positive | API | P1 | V | PASS | - |
| TC-013 | FR-03 | AC-03.2 | Ubah profil pada NEEDS_REVISION | positive | API | P2 | V | PASS | - |
| TC-014 | FR-03 | AC-03.2 | Ubah profil pada status selain DRAFT/NEEDS_REVISION | negative | API | P1 | V | PASS | - |
| TC-015 | FR-03 | AC-03.3 | Volume negatif atau pecahan ditolak | negative | API | P1 | V | PASS | - |
| TC-016 | FR-03 | AC-03.3 | Volume 0 diterima | boundary | API | P2 | V | PASS | - |
| TC-017 | FR-04 | AC-04.1 | Format PDF, JPG, PNG diterima | positive | API | P1 | V | PASS | - |
| TC-018 | FR-04 | AC-04.1 | Format lain ditolak | negative | API | P1 | VA | PASS | - |
| TC-019 | FR-04 | AC-04.2 | Tepat 5 MB diterima | boundary | API | P1 | V | PASS | - |
| TC-020 | FR-04 | AC-04.2 | 5 MB + 1 byte ditolak | boundary | API | P1 | V | PASS | D-13 |
| TC-021 | FR-04 | AC-04.3 | Unggahan baru menggantikan berkas lama | positive | API | P1 | VA | PASS | - |
| TC-022 | FR-04 | AC-04.4 | Berkas malware ditolak | negative | API | P1 | VA | NOT_EXECUTABLE | D-16 |
| TC-023 | FR-04 | AC-04.5 | Unggah pada status tidak diizinkan | negative | API | P1 | V | PASS | - |
| TC-024 | FR-05 | AC-05.1, AC-05.3 | Submit lengkap risiko LOW | positive | API | P1 | V | PASS | D-14 |
| TC-025 | FR-05 | AC-05.2 | Submit dengan dokumen kurang | negative | API | P1 | VA | PASS | - |
| TC-026 | FR-05 | AC-05.1 | Risiko HIGH wajib BENEFICIAL_OWNER_DECL | negative | API | P1 | V | PASS | - |
| TC-027 | FR-05 | AC-05.4 | Submit dengan profil tidak lengkap | negative | API | P1 | VA | PASS | D-10 |
| TC-028 | FR-06 | AC-06.3 | Volume 499.999.999 menjadi LOW | boundary | API | P1 | V | PASS | - |
| TC-029 | FR-06 | AC-06.2, AC-06.3 | Volume 500.000.000 menjadi MEDIUM | boundary | API | P1 | V | PASS | - |
| TC-030 | FR-06 | AC-06.2, AC-06.3 | Volume 4.999.999.999 tetap MEDIUM | boundary | API | P1 | V | PASS | - |
| TC-031 | FR-06 | AC-06.1, AC-06.3 | Volume 5.000.000.000 menjadi HIGH | boundary | API | P1 | V | PASS | - |
| TC-032 | FR-06 | AC-06.1 | Kategori berisiko tinggi memaksa HIGH | positive | API | P1 | V | PASS | - |
| TC-033 | FR-06 | AC-06.4 | Reviewer mengubah risiko dengan alasan | positive | API | P2 | V | PASS | - |
| TC-034 | FR-06 | AC-06.4 | Ubah risiko tanpa alasan | negative | API | P1 | VA | PASS | - |
| TC-035 | FR-06 | AC-06.5 | Risiko dinaikkan ke HIGH tanpa BENEFICIAL_OWNER_DECL | negative | API | P1 | VA | PASS | D-08 |
| TC-036 | FR-07 | AC-07.1 | Antrean hanya SUBMITTED dan urut sisa SLA | positive | API | P1 | V | NOT_EXECUTABLE | - |
| TC-037 | FR-07 | AC-07.2 | SLA per risiko dan penandaan lewat SLA | boundary | API | P1 | VA | NOT_EXECUTABLE | - |
| TC-038 | FR-07 | AC-07.3 | Akses antrean per peran | negative | API | P1 | V | NOT_EXECUTABLE | D-06 |
| TC-039 | FR-08 | AC-08.1 | Reviewer mengambil pengajuan | positive | API | P1 | V | PASS | - |
| TC-040 | FR-08 | AC-08.2 | Pengambilan kedua ditolak; simultan | negative | API | P1 | V | PASS | - |
| TC-041 | FR-08 | AC-08.3 | Klaim dilepas setelah 4 jam tanpa aktivitas | boundary | Background | P1 | VA | PASS | - |
| TC-042 | FR-09 | AC-09.1 | Verifikasi per dokumen | positive | API | P1 | V | PASS | - |
| TC-043 | FR-09 | AC-09.2 | REJECTED tanpa alasan | negative | API | P1 | V | PASS | - |
| TC-044 | FR-10 | AC-10.1 | Permintaan revisi dengan dokumen ditolak | positive | API | P1 | V | PASS | - |
| TC-045 | FR-10 | AC-10.1 | Revisi tanpa dokumen ditolak dan tanpa alasan umum | negative | API | P2 | V | FAIL | D-01 |
| TC-046 | FR-10 | AC-10.2 | Batas tiga permintaan revisi | boundary | API | P1 | VA | PASS | D-16 |
| TC-047 | FR-10 | AC-10.3 | Merchant unggah ulang dan submit ulang | positive | API | P1 | VA | PASS | - |
| TC-048 | FR-11 | AC-11.1 | Setuju ditolak jika ada dokumen belum ACCEPTED | negative | API | P1 | V | PASS | - |
| TC-049 | FR-11 | AC-11.2 | Setuju risiko LOW dan MEDIUM menjadi APPROVED | positive | API | P1 | V | PASS | - |
| TC-050 | FR-11 | AC-11.3 | Setuju risiko HIGH menjadi PENDING_COMPLIANCE | positive | API | P1 | V | PASS | - |
| TC-051 | FR-12 | AC-12.1 | Penolakan dengan kode alasan | positive | API | P1 | V | PASS | - |
| TC-052 | FR-12 | AC-12.1 | Penolakan tanpa kode alasan | negative | API | P1 | V | PASS | - |
| TC-053 | FR-12 | AC-12.2 | Pengajuan baru dalam 30 hari setelah penolakan | boundary | API | P1 | VA | PASS | D-09 |
| TC-054 | FR-12 | AC-12.3 | FRAUDULENT_DOCUMENT melarang pengajuan ulang selamanya | negative | API | P1 | V | PASS | - |
| TC-055 | FR-13 | AC-13.1 | Hanya COMPLIANCE memutuskan PENDING_COMPLIANCE | negative | API | P1 | V | FAIL | D-02 |
| TC-056 | FR-13 | AC-13.2 | COMPLIANCE yang sama dengan pengambil ditolak | negative | API | P1 | VA | PASS | D-17 |
| TC-057 | FR-13 | AC-13.3 | Compliance menyetujui | positive | API | P1 | V | PASS | - |
| TC-058 | FR-13 | AC-13.3 | Compliance menolak, alasan wajib | negative | API | P1 | V | PASS | - |
| TC-059 | FR-14 | AC-14.1, AC-14.2 | Verifikasi rekening MATCH menjadi ACTIVE | positive | Background | P1 | V | PASS | - |
| TC-060 | FR-14 | AC-14.3 | MISMATCH kembali ke reviewer | negative | Background | P1 | VA | PASS | D-05 |
| TC-061 | FR-14 | AC-14.4 | UNAVAILABLE diulang 3 kali lalu manual | boundary | Background | P1 | VA | AMBIGUOUS | D-04 |
| TC-062 | FR-15 | AC-15.1 | Kunci sandbox setelah email terverifikasi | positive | API | P2 | V | PASS | - |
| TC-063 | FR-16 | AC-16.1, AC-16.2 | Kunci produksi untuk merchant ACTIVE; rahasia tampil sekali | positive | API | P1 | V | PASS | D-15 |
| TC-064 | FR-16 | AC-16.1 | Kunci produksi ditolak bila bukan ACTIVE | negative | API | P1 | VA | PASS | D-16 |
| TC-065 | FR-16 | AC-16.3 | Rotasi: kunci lama valid sebelum 24 jam | boundary | API | P1 | V | NOT_EXECUTABLE | - |
| TC-066 | FR-16 | AC-16.3 | Rotasi: kunci lama tidak valid setelah 24 jam | boundary | API | P1 | V | NOT_EXECUTABLE | - |
| TC-067 | FR-16, FR-21 | AC-16.4, AC-21.2 | Kunci produksi merchant SUSPENDED ditolak | negative | API | P1 | VA | NOT_EXECUTABLE | D-16 |
| TC-068 | FR-17 | AC-17.1 | HTTPS diterima, HTTP ditolak | negative | API | P1 | V | PASS | - |
| TC-069 | FR-17 | AC-17.2 | URL alamat lokal/privat ditolak | boundary | API | P1 | VA | PASS | - |
| TC-070 | FR-17 | AC-17.3, AC-17.4 | Rahasia webhook tampil sekali; event uji | positive | API | P2 | V | PASS | - |
| TC-071 | FR-18 | AC-18.1, AC-18.2 | Event dan tanda tangan HMAC-SHA256 | positive | Background | P1 | VA | NOT_EXECUTABLE | - |
| TC-072 | FR-18 | AC-18.3 | Jadwal percobaan ulang | boundary | Background | P1 | VA | NOT_EXECUTABLE | D-04 |
| TC-073 | FR-18 | AC-18.4 | Pengiriman FAILED dan kirim ulang manual | negative | API | P2 | VA | NOT_EXECUTABLE | D-04 |
| TC-074 | FR-19 | AC-19.1 | Email ke Owner pada setiap perubahan status | positive | Background | P1 | V | NOT_EXECUTABLE | - |
| TC-075 | FR-19 | AC-19.2 | Email revisi memuat dokumen ditolak dan alasan | positive | Background | P1 | V | NOT_EXECUTABLE | - |
| TC-076 | FR-20 | AC-20.1 | Pengingat hari ke-3 dan ke-7 | positive | Background | P2 | VA | NOT_EXECUTABLE | - |
| TC-077 | FR-20 | AC-20.2 | Kedaluwarsa pada hari ke-14 | boundary | Background | P1 | VA | PASS | - |
| TC-078 | FR-20 | AC-20.3 | Buka kembali pengajuan EXPIRED | positive | API | P2 | VA | PASS | D-07 |
| TC-079 | FR-21 | AC-21.1 | ADMIN suspend dengan alasan | positive | API | P1 | V | NOT_EXECUTABLE | - |
| TC-080 | FR-21 | AC-21.1 | Selain ADMIN tidak dapat suspend/aktifkan | negative | API | P1 | V | NOT_EXECUTABLE | - |
| TC-081 | FR-21 | AC-21.1 | Suspend/aktifkan tanpa alasan | negative | API | P1 | V | NOT_EXECUTABLE | - |
| TC-082 | FR-21 | AC-21.3 | Aktivasi kembali memulihkan akses | positive | API | P1 | VA | NOT_EXECUTABLE | - |
| TC-083 | FR-22 | AC-22.1 | Peristiwa wajib tercatat di log audit | positive | API | P1 | V | PASS | - |
| TC-084 | FR-22 | AC-22.2 | Log audit tidak dapat diubah atau dihapus | negative | API | P1 | V | NOT_EXECUTABLE | - |
| TC-085 | FR-22 | AC-22.3 | Akses log audit per peran | negative | API | P1 | V | NOT_EXECUTABLE | - |
| TC-086 | FR-23 | AC-23.1 | Owner dan Developer melihat status pengajuan sendiri | positive | API | P1 | V | PASS | - |
| TC-087 | FR-23 | AC-23.2 | Akses pengajuan merchant lain | negative | API | P1 | VA | PASS | - |
| TC-088 | FR-24 | AC-24.1 | Isi laporan SLA | positive | API | P2 | VA | NOT_EXECUTABLE | D-12 |
| TC-089 | FR-24 | AC-24.1 | Laporan menghormati rentang tanggal | boundary | API | P3 | PI | NOT_EXECUTABLE | - |
| TC-090 | NFR-01 | NFR-01 | Latensi p95 pada 50 permintaan/detik | positive | NFR | P2 | V | NOT_EXECUTABLE | - |
| TC-091 | NFR-02 | NFR-02 | Ketersediaan 99,5% per bulan | positive | NFR | P3 | V | NOT_EXECUTABLE | - |
| TC-092 | NFR-03 | NFR-03 | TLS 1.2 ke atas | boundary | NFR | P1 | V | NOT_EXECUTABLE | - |
| TC-093 | NFR-03 | NFR-03 | Kata sandi dan rahasia tidak disimpan dalam teks asli | negative | NFR | P1 | V | NOT_EXECUTABLE | - |
| TC-094 | NFR-04 | NFR-04 | Batas laju 60 permintaan per menit | boundary | NFR | P1 | VA | NOT_EXECUTABLE | - |
| TC-095 | NFR-05 | NFR-05 | Data pribadi dan dokumen terenkripsi saat disimpan | negative | NFR | P1 | V | NOT_EXECUTABLE | - |
| TC-096 | NFR-06 | NFR-06 | Retensi log audit 5 tahun | boundary | NFR | P3 | VA | NOT_EXECUTABLE | - |
| TC-097 | NFR-07 | NFR-07 | Otorisasi peran ditegakkan di server pada setiap endpoint | negative | NFR | P1 | V | PASS | - |
| TC-098 | NFR-08 | NFR-08 | Waktu UTC dan ISO 8601 | positive | NFR | P2 | V | FAIL | D-03 |
