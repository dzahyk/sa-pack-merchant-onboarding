# Functional Specification Document (FSD): Merchant Onboarding Portal

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude). Versi 1.0 (sebelum change request CR-001).

Rujukan: `client-brief.md` (tujuan G-xx), `interviews.md` (konflik K-1, K-2, O-1). Kebutuhan teknis yang bisa diuji ada di `srs.md`.

## 1. Tujuan dokumen

Menjelaskan **bagaimana sistem berperilaku** dari sudut pandang pengguna dan proses bisnis: alur, aturan bisnis, layar, validasi, notifikasi. SRS menurunkan ini menjadi kebutuhan yang dapat diuji.

## 2. Aktor dan hak akses

| Aktor | Kemampuan utama |
|-------|-----------------|
| Merchant Owner | Daftar, isi profil, unggah dokumen, submit, lihat status, perbaiki dokumen, konfigurasi webhook |
| Merchant Developer | Lihat/putar kunci API, konfigurasi webhook (diundang oleh Owner) |
| Reviewer | Ambil pengajuan dari antrean, verifikasi dokumen, minta revisi, setujui (risiko rendah/sedang), tolak |
| Compliance Officer | Persetujuan akhir risiko tinggi, tolak, lihat audit |
| Admin | Suspend/aktifkan merchant, kelola pengguna internal |
| Sistem | Penghitung risiko, notifikasi, pengingat, kedaluwarsa, pengiriman webhook |

Matriks hak akses:

| Aksi | Owner | Developer | Reviewer | Compliance | Admin |
|------|:-----:|:---------:|:--------:|:----------:|:-----:|
| Isi profil, unggah dokumen, submit | ✔ | ✘ | ✘ | ✘ | ✘ |
| Lihat status pengajuan sendiri | ✔ | ✔ | ✘ | ✘ | ✘ |
| Ambil dan review pengajuan | ✘ | ✘ | ✔ | ✘ | ✘ |
| Setujui risiko rendah/sedang | ✘ | ✘ | ✔ | ✘ | ✘ |
| Setujui risiko tinggi (tahap akhir) | ✘ | ✘ | ✘ | ✔ | ✘ |
| Tolak | ✘ | ✘ | ✔ | ✔ | ✘ |
| Kunci API sandbox | ✔ | ✔ | ✘ | ✘ | ✘ |
| Kunci API produksi | ✔ | ✔ | ✘ | ✘ | ✘ |
| Webhook | ✔ | ✔ | ✘ | ✘ | ✘ |
| Suspend/aktifkan merchant | ✘ | ✘ | ✘ | ✘ | ✔ |
| Lihat log audit | ✘ | ✘ | ✘ | ✔ | ✔ |

## 3. Siklus status pengajuan

```mermaid
stateDiagram-v2
    [*] --> DRAFT
    DRAFT --> SUBMITTED: submit (dokumen lengkap)
    SUBMITTED --> IN_REVIEW: reviewer ambil
    IN_REVIEW --> SUBMITTED: klaim lepas (4 jam tanpa aktivitas)
    IN_REVIEW --> NEEDS_REVISION: minta revisi (maks 3x)
    NEEDS_REVISION --> SUBMITTED: merchant perbaiki dan submit ulang
    NEEDS_REVISION --> EXPIRED: 14 hari tanpa tanggapan
    IN_REVIEW --> REJECTED: tolak
    IN_REVIEW --> APPROVED: setujui (risiko rendah/sedang)
    IN_REVIEW --> PENDING_COMPLIANCE: setujui reviewer (risiko tinggi)
    PENDING_COMPLIANCE --> APPROVED: compliance setuju
    PENDING_COMPLIANCE --> REJECTED: compliance tolak
    APPROVED --> ACTIVE: verifikasi rekening lolos
    EXPIRED --> DRAFT: ajukan ulang
    REJECTED --> [*]
    ACTIVE --> [*]
```

Status merchant terpisah: `ACTIVE` atau `SUSPENDED` (oleh Admin).

## 4. Alur utama (ringkas)

1. Owner mendaftar dan memverifikasi email → akun aktif, kunci sandbox tersedia.
2. Owner mengisi profil usaha dan mengunggah dokumen → submit.
3. Sistem menghitung **risiko awal** dari kategori usaha dan perkiraan volume bulanan.
4. Reviewer mengambil dari antrean, memeriksa tiap dokumen (terima/tolak + alasan), lalu memilih: minta revisi, tolak, atau setujui.
5. Risiko tinggi: setelah reviewer setuju, compliance menyetujui (orang berbeda dari reviewer).
6. Setelah disetujui, sistem memverifikasi rekening bank (simulasi). Lolos → `ACTIVE`, kunci produksi bisa dibuat.
7. Setiap perubahan status memicu email dan catatan audit.

## 5. Aturan bisnis

| ID | Aturan |
|----|--------|
| BR-01 | Dokumen wajib untuk submit: OWNER_ID, TAX_ID, BANK_PROOF, DEED_OR_STATEMENT (akta untuk badan hukum, surat pernyataan untuk usaha perorangan). Risiko tinggi menambah BENEFICIAL_OWNER_DECL. (Menyelesaikan K-1.) |
| BR-02 | Risiko awal: **HIGH** jika kategori ∈ {HIGH_VALUE_DIGITAL, MONEY_TRANSFER, CRYPTO_RELATED} **atau** perkiraan volume bulanan ≥ Rp 5.000.000.000; **MEDIUM** jika volume ≥ Rp 500.000.000 dan < Rp 5.000.000.000; selain itu **LOW**. Reviewer boleh menaikkan atau menurunkan dengan alasan tertulis. |
| BR-03 | Berkas: PDF, JPG, atau PNG; maksimal 5 MB per berkas; satu berkas aktif per jenis dokumen (unggahan baru menggantikan yang lama). |
| BR-04 | Maksimal 3 permintaan revisi per pengajuan. Setelah itu reviewer hanya dapat menyetujui atau menolak. |
| BR-05 | Penolakan wajib memuat kode alasan. Pengajuan ulang boleh setelah 30 hari, kecuali alasan `FRAUDULENT_DOCUMENT` (tidak boleh). |
| BR-06 | Pengajuan di `NEEDS_REVISION` mendapat pengingat hari ke-3 dan ke-7; kedaluwarsa (`EXPIRED`) pada hari ke-14. (Menyelesaikan O-1.) |
| BR-07 | Satu pengajuan hanya bisa diambil satu reviewer. Klaim lepas otomatis setelah 4 jam tanpa aktivitas. |
| BR-08 | Risiko tinggi: persetujuan akhir oleh compliance yang **bukan** reviewer yang sama (empat mata). |
| BR-09 | Kunci sandbox tersedia setelah email terverifikasi. Kunci produksi hanya setelah merchant `ACTIVE`. |
| BR-10 | Rahasia kunci hanya ditampilkan sekali saat dibuat, disimpan dalam bentuk hash. Rotasi menerbitkan kunci baru; kunci lama tetap berlaku 24 jam. |
| BR-11 | URL webhook harus HTTPS dan bukan alamat lokal/privat. Payload ditandatangani HMAC-SHA256. Gagal kirim dicoba ulang 5 kali dengan jeda 1, 5, 30, 120, 600 detik; setelah itu status `FAILED` dan merchant bisa kirim ulang manual. (Menyelesaikan K-2.) |
| BR-12 | Login: 5 kali gagal berturut-turut mengunci akun 15 menit. |
| BR-13 | Kata sandi minimal 10 karakter dengan huruf besar, huruf kecil, dan angka. |
| BR-14 | Verifikasi rekening menghasilkan `MATCH`, `MISMATCH`, atau `UNAVAILABLE`. `MATCH` → aktif. `MISMATCH` → kembali ke reviewer untuk keputusan. `UNAVAILABLE` → diulang sampai 3 kali, lalu diserahkan ke reviewer manual. |
| BR-15 | Target SLA review sejak submit: LOW 2 hari kerja, MEDIUM 3, HIGH 5. Antrean menandai pengajuan yang melewati target. |
| BR-16 | Semua perubahan status, keputusan, penerbitan/rotasi kunci, dan penguncian akun dicatat di log audit yang tidak dapat diubah, disimpan 5 tahun. |

## 6. Spesifikasi fungsi

### 6.1 Pendaftaran dan login
- Field: email, kata sandi, nama usaha. Email unik. Tautan verifikasi berlaku 24 jam.
- Kata sandi mengikuti BR-13; login mengikuti BR-12.
- Kesalahan ditampilkan tanpa membocorkan apakah email terdaftar.

### 6.2 Profil usaha
- Field: nama usaha, bentuk usaha (PT, CV, PERORANGAN), kategori usaha, perkiraan volume bulanan (rupiah, bilangan bulat ≥ 0), alamat usaha, kontak.
- Hanya bisa diubah saat `DRAFT` atau `NEEDS_REVISION`.

### 6.3 Dokumen
- Unggah per jenis dokumen sesuai BR-01 dan BR-03.
- Berkas dipindai malware; hasil `INFECTED` ditolak dengan pesan.
- Tombol submit nonaktif sampai dokumen wajib lengkap.

### 6.4 Antrean dan review
- Daftar urut berdasarkan sisa waktu SLA (BR-15), memuat risiko, umur, jumlah revisi.
- Reviewer mengambil satu pengajuan (BR-07). Tiap dokumen diberi `ACCEPTED` atau `REJECTED` + alasan.
- Keputusan akhir: revisi (BR-04), tolak (BR-05), setujui. Menyetujui hanya boleh jika semua dokumen `ACCEPTED`.
- Perubahan risiko oleh reviewer dari rendah/sedang menjadi tinggi menyebabkan dokumen tambahan diminta (revisi).

### 6.5 Compliance (risiko tinggi)
- Antrean khusus. Compliance melihat catatan reviewer, memutuskan setuju atau tolak. Tidak boleh orang yang sama dengan reviewer (BR-08).

### 6.6 Aktivasi dan kunci API
- Setelah `APPROVED`, sistem menjalankan verifikasi rekening (BR-14). Hasil dan percobaan dicatat.
- Kunci produksi dibuat oleh Owner/Developer (BR-09, BR-10).

### 6.7 Webhook
- Owner/Developer mengisi URL (BR-11), melihat rahasia tanda tangan sekali, menguji dengan event uji.
- Event: `application.status_changed`, `merchant.activated`, `merchant.suspended`.

### 6.8 Notifikasi
- Email untuk setiap perubahan status, permintaan revisi (berisi daftar dokumen ditolak beserta alasan), pengingat (BR-06), kedaluwarsa, aktivasi.

### 6.9 Admin
- Suspend merchant dengan alasan; merchant `SUSPENDED` tidak dapat memakai kunci produksi (permintaan ditolak). Aktifkan kembali dengan alasan.

### 6.10 Laporan SLA dasar
- Median durasi per tingkat risiko, persentase lewat SLA, jumlah per status, rentang tanggal dapat dipilih.

## 7. Penanganan kesalahan (ringkas)

| Situasi | Perilaku |
|---------|----------|
| Berkas melebihi 5 MB atau format salah | Ditolak, pesan jelas, pengajuan tidak berubah |
| Submit dengan dokumen kurang | Ditolak, daftar dokumen yang kurang |
| Dua reviewer mengambil bersamaan | Yang kedua menerima penolakan "sudah diambil" |
| Transisi status tidak diizinkan | Ditolak dengan kode kesalahan konflik status |
| Layanan verifikasi rekening tidak tersedia | BR-14 |
| Webhook endpoint tidak merespons | BR-11 |

## 8. Di luar lingkup

Pembayaran, settlement, penagihan, aplikasi mobile, KYC pihak ketiga sungguhan, bahasa selain Indonesia.

## 9. Pertanyaan terbuka yang perlu konfirmasi klien nyata

1. Ambang volume dan daftar kategori berisiko pada BR-02 (angka di sini asumsi).
2. Kompromi jumlah dokumen (K-1).
3. Masa simpan data pribadi merchant yang ditolak.
