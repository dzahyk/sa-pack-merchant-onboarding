# Estimasi vs Aktual

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude). Estimasi di `wbs-estimate.md` dibekukan sebelum pekerjaan; aktual dari `hour-log.md` (jam dinding, resolusi satu menit).

## Angka

| Ukuran | Jam |
|--------|-----|
| Estimasi titik tengah (PERT) untuk pekerjaan terestimasi | 32,1 (rentang O-P: 19,5-51,25) |
| Estimasi tambahan CR-001 | 2,6 |
| **Total estimasi** | **34,7** |
| Aktual, pekerjaan terestimasi (jam dinding, awal estimasi sampai dokumen terakhir) | **±0,27** (16 menit) |
| Aktual, perencanaan awal (di luar WBS; termasuk waktu menunggu jawaban pengguna, jadi batas atas) | ≤ 0,45 |
| Aktual total sesi | ±0,72 (43 menit) |

**Selisih:** aktual pekerjaan terestimasi ≈ **0,8%** dari estimasi (sekitar 1/130). Estimasi jauh di atas aktual, dan jauh di luar rentang optimis (19,5 jam).

Angka aktual ini adalah **waktu jam dinding sesi AI**, bukan waktu kerja manusia. Waktu Daffa untuk membaca, memahami, dan memeriksa hasil **belum terjadi dan tidak terukur**.

## Penyebab selisih (urut dari yang terbesar)

1. **Perbedaan sudut pandang, bukan "ketepatan estimasi".** Estimasi memakai sudut pandang analis junior yang menulis dan memeriksa dokumen sendiri dengan bantuan AI. Pada kenyataannya AI menghasilkan draf setiap dokumen dalam hitungan detik sampai menit. Prediksi saya sebelum membangun ("jam nyata jauh di bawah 32 jam") terbukti, tetapi besarnya (sekitar 130 kali) jauh melampaui yang saya bayangkan.
2. **Waktu manusia dikeluarkan.** Estimasi mencakup membaca dan memeriksa; sesi ini tidak. Itu bukan penghematan, tetapi pekerjaan yang ditunda. Perkiraan kasar waktu manusia untuk membaca dan memvalidasi seluruh paket secara serius: **6-10 jam. Ini tebakan, belum diukur.**
3. **Tidak ada gesekan nyata.** Klien dan wawancara fiktif: tidak ada jawaban yang tertunda, perubahan permintaan, atau perbedaan pendapat yang membuat revisi.
4. **Paralelisme.** Pembuatan test case dan mock berjalan bersamaan oleh dua subagen; satu orang tidak bisa melakukan itu.
5. **Cakupan yang dipotong secara sadar.** Mock hanya sembilan endpoint (estimasi 3,3 jam untuk prototipe); NFR tidak diukur; test case baru untuk CR tidak dibuat; FSD/SRS tidak direvisi untuk CR. Estimasi mengasumsikan semuanya selesai penuh.
6. **Granularitas log yang kasar.** Log dicatat per tahap (resolusi satu menit), bukan per tugas WBS, sehingga perbandingan per item tidak dapat dilakukan; yang jujur hanyalah perbandingan total.

## Yang tidak tercakup estimasi

- **Gesekan alat:** gate pada penulisan berkas menolak percobaan pertama setiap berkas baru (risiko R8). Sekitar 30 penolakan tercatat; tiap penolakan menambah satu putaran pemanggilan alat. Efeknya pada jam dinding kecil tetapi tidak nol, dan tidak ada di estimasi kecuali sebagai risiko.
- **Satu koreksi atas uji saya sendiri** (TC-083 terlalu longgar) menambah sedikit waktu; tidak ada pengerjaan ulang dokumen besar.

## Yang estimasinya tepat atau berguna

- **Urutan dan struktur pekerjaan**: WBS dan register risiko akhirnya sesuai dengan pekerjaan yang dilakukan; risiko R2 (test case AI tidak valid) dan R3 (dokumen tidak konsisten) memang terwujud sebagai temuan (lihat D-01, D-06, D-07).
- **Risiko R6 (klaim berlebihan)** dimitigasi dengan label dan daftar "jangan ditulis".

## Pelajaran estimasi untuk pekerjaan AI-assisted

1. Pisahkan estimasi menjadi **waktu draf AI** dan **waktu validasi manusia**. Untuk paket ini: draf sekitar 0,3-0,5 jam; validasi manusia 6-10 jam (perkiraan, belum diukur).
2. Jangan menyimpulkan produktivitas dari angka ini. Satu paket, satu kali jalan, tanpa klien nyata, tanpa pengukuran waktu validasi.
3. Catat jam per tugas WBS, bukan per tahap, bila perbandingan per item diperlukan.

## Yang belum diketahui

Berapa lama seorang analis pemula benar-benar membutuhkan untuk menghasilkan paket ini tanpa AI, dan berapa lama validasi manusia yang memadai. Keduanya perlu diukur sebelum ada klaim penghematan waktu.
