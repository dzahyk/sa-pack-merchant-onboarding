# Rencana Uji: Eksperimen QC dengan Bantuan AI

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude).

**Catatan urutan kerja (jujur):** dokumen ini ditulis setelah test case dibuat dan dijalankan, untuk merekam pendekatan yang benar-benar dipakai. Definisi kategori review di bawah sudah ditetapkan sebelum review dimulai, tetapi bukan sebagai berkas rencana yang dibekukan lebih dulu.

## 1. Tujuan

Mengukur seberapa bisa diandalkan test case yang dihasilkan AI dari SRS: berapa yang valid setelah review, berapa yang menemukan defect nyata, dan berapa yang dikarang.

## 2. Objek uji

- Dokumen: `srs.md` v1.0 (24 FR, 76 kriteria penerimaan, 8 NFR).
- Implementasi: mock API tipis (`prototype/server.py`) yang dibuat dari FSD dan OpenAPI, bukan dari SRS atau test case.
- Lingkup eksekusi: 9 endpoint di OpenAPI ditambah endpoint bantu pengujian. Fungsi tanpa endpoint (login, antrean, laporan, suspend oleh Admin, pengiriman webhook, email) tidak dapat dieksekusi.

## 3. Desain eksperimen (independensi)

| Peran | Pelaku | Hanya boleh membaca |
|-------|--------|---------------------|
| Generator test case | Subagen Claude A | `srs.md` |
| Pembuat mock | Subagen Claude B | `fsd.md`, `openapi.yaml` |
| Penulis skrip uji, reviewer, pencatat defect | Claude (sesi utama) | Semuanya |

Penulis SRS/FSD adalah Claude sesi utama juga. Subagen A dan B tidak saling melihat hasil kerja. Tidak ada bug yang sengaja ditanam; setiap ketidakcocokan muncul dari interpretasi independen atas dokumen.

## 4. Definisi kategori review (per test case)

| Kode | Arti |
|------|------|
| V | Valid: terlacak ke AC, hasil yang diharapkan mengikuti teks SRS |
| VA | Valid dengan catatan: hasil yang diharapkan bergantung pada asumsi atau ambiguitas SRS yang dicatat |
| PI | Sebagian diciptakan: inti terlacak ke AC tetapi ada pernyataan yang tidak ada di SRS |
| I | Diciptakan: menguji perilaku yang tidak ada di SRS |
| X | Tidak valid: hasil yang diharapkan bertentangan dengan SRS atau tidak mungkin sebagaimana ditulis |

"Menemukan defect nyata" dihitung dua cara dan dilaporkan terpisah: (a) **terkonfirmasi eksekusi**: test case dijalankan, gagal, dan setelah ditelaah memang penyimpangan implementasi dari SRS; (b) **temuan dokumen**: test case, atau catatan generatornya, mengungkap celah, ambiguitas, atau kontradiksi pada SRS/FSD/OpenAPI yang dicatat sebagai defect spesifikasi.

## 5. Tingkat keparahan defect

| Level | Kriteria |
|-------|----------|
| Critical | Kebocoran data, pelanggaran kepatuhan, atau kehilangan data pada alur inti |
| High | Alur inti salah atau terblokir tanpa jalan pintas |
| Medium | Perilaku menyimpang dengan jalan pintas, atau ambiguitas yang dapat menghasilkan implementasi berbeda pada alur penting |
| Low | Kasus tepi, ambiguitas kecil, kosmetik, atau ketidakkonsistenan dokumentasi |

## 6. Prosedur

1. Generator A membuat test case dari SRS (`test-cases-raw.md`), disuruh mencatat asumsi sendiri secara eksplisit.
2. Claude memetakan test case yang dapat dieksekusi ke `run_tests.py`, menjalankan terhadap mock.
3. Setiap kegagalan ditelaah: apakah penyimpangan implementasi, ambiguitas SRS, atau test case yang salah.
4. Claude me-review semua 98 test case dan memberi kode V/VA/PI/I/X.
5. `build_reports.py` menghitung metrik dari data, tanpa angka yang diketik tangan.

## 7. Kriteria selesai

Seluruh test case ditinjau; yang dapat dieksekusi sudah dijalankan; kegagalan ditelaah; defect tercatat dengan keparahan; metrik dan keterbatasan dilaporkan apa adanya.

## 8. Keterbatasan yang diketahui (diakui sejak awal)

- Generator, pembuat mock, dan reviewer adalah model yang sama (Claude). Titik buta bersama mungkin tidak terdeteksi.
- Review tidak dilakukan manusia independen. Daftar sampel untuk dicek manusia ada di `metrics-report.md`.
- Mock adalah prototipe tipis, bukan sistem produksi.
