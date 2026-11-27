# Review Test Case

> **Simulated engagement by one person, fictional client, no real client.** Review dilakukan oleh Claude (bukan manusia independen). Kode kategori ada di `test-plan.md`; hasil per test case ada di `test-case-matrix.md`.

## Hasil review (98 test case)

| Kategori | Jumlah | Persentase |
|----------|--------|------------|
| V valid | 65 | 66,3% |
| VA valid dengan asumsi/ambiguitas SRS | 32 | 32,7% |
| PI sebagian diciptakan | 1 | 1,0% |
| I diciptakan | 0 | 0% |
| X tidak valid | 0 | 0% |

## Test case yang bukan V

**PI (1):** TC-089 menguji "rentang tanggal akhir sebelum awal ditolak 422". AC-24.1 hanya menyebut rentang yang dipilih; penolakan rentang terbalik adalah pernyataan baru dari generator (catatan generator sendiri menyebutnya "asumsi QA").

**VA (32):** hasil yang diharapkan bergantung pada hal yang tidak ditegaskan SRS. Pengelompokan:
- Batas waktu tepat (24 jam, 15 menit, 14 hari): TC-005, 010, 077
- Hitungan "diulang N kali": TC-061, 072, 073
- Kode HTTP tidak dipetakan: TC-006, 022, 046, 064, 067
- Perilaku data/status yang tidak didefinisikan: TC-021, 060, 078, 082
- Asumsi QA lain (hari kerja, aktivitas klaim, field wajib, alasan spasi, dua peran satu akun, dsb.): TC-018, 025, 027, 034, 035, 037, 041, 047, 053, 056, 069, 071, 076, 087, 088, 094, 096

## Perubahan hasil setelah ditelaah (sebelum laporan pertama)

Saya mengoreksi **satu uji saya sendiri** sebelum angka akhir: TC-083 (isi log audit) awalnya hanya memeriksa jumlah entri dan lolos. Setelah saya periksa keluaran mock yang sebenarnya, uji itu diperketat agar memeriksa pelaku, waktu, dan alasan; setelah itu uji tetap lolos untuk pelaku/waktu/alasan penolakan, sehingga hasil akhirnya tidak berubah. Perubahan ini dicatat karena menunjukkan bahwa uji otomatis awal saya bisa terlalu longgar.

## Review ulang (10 sampel)

Dilakukan oleh Claude atas permintaan Daffa; Daffa menyetujui penerapan koreksinya, tetapi belum memberi penilaian sendiri per item. Jadi ini tetap review oleh model yang sama, hanya lebih teliti.

Sampel dipilih karena berisiko (asumsi, ambiguitas, atau berkaitan dengan defect), bukan acak: TC-018, 034, 037, 053, 056, 061, 072, 089, 096, 038.

| TC | Penilaian awal | Setelah review ulang | Catatan |
|----|----------------|----------------------|---------|
| TC-018 | VA | VA (tetap) | Uji yang dijalankan hanya memeriksa `contentType` yang dideklarasikan, bukan isi berkas; berkas EXE bernama `.pdf` tidak akan tertangkap. Keterbatasan uji, bukan kesalahan test case |
| TC-034 | VA | VA (tetap) | "Spasi saja = kosong" masuk akal, tidak tertulis |
| TC-037 | VA | VA (tetap) | Langkah kurang presisi: jam pengecekan MEDIUM/HIGH tidak disebut |
| TC-053 | VA | VA (tetap) | Hari ke-30 boleh: tafsiran wajar |
| TC-056 | VA | VA, **membuka D-17** | ERD satu `role` per USER bertentangan dengan asumsi satu akun dua peran; uji lolos hanya karena model token mock |
| TC-061 | VA; eksekusi PASS | VA; eksekusi **AMBIGUOUS** | Uji awal menerima perilaku mock (3 panggilan total), padahal test case mengharapkan 3 percobaan ulang (4 panggilan). PASS itu tidak sah |
| TC-072 | VA | VA (tetap) | Konflik AC-18.3 vs AC-18.4 sudah di D-04 |
| TC-089 | PI | PI (tetap) | Rentang terbalik → 422 diciptakan |
| TC-096 | VA | VA (tetap) | |
| TC-038 | V | V (tetap) | Benar menurut SRS; justru membuka D-06 |

Kesimpulan: 8 dari 10 penilaian awal bertahan; 2 kesalahan ada di **uji dan review saya**, bukan di test case generator. Kategori V/VA/PI tidak berubah, jadi angka review (65/32/1) tetap; yang berubah hasil eksekusi (TC-061) dan jumlah defect (17).

## Hal yang tidak dapat saya nilai dengan baik

- Apakah ada **test case yang seharusnya ada tetapi tidak dibuat** (kekurangan cakupan). Cakupan AC lengkap (76 dari 76 AC punya minimal satu test case), tetapi cakupan kasus tepi tidak bisa saya buktikan lengkap.
- Titik buta bersama: generator, pembuat mock, SRS, dan reviewer semuanya Claude.

## Catatan prompt

Generator diminta mencatat asumsi secara eksplisit. Instruksi itu hampir pasti menekan jumlah test case yang "diciptakan secara diam-diam": asumsi tampil sebagai catatan, bukan sebagai klaim. Dengan prompt yang tidak meminta ini, saya tidak bisa memastikan hasilnya sama baik.
