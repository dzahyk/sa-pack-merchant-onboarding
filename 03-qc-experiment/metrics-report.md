# Laporan Metrik Eksperimen QC

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude). Angka dihitung oleh `build_reports.py` dari data; tidak dibulatkan ke atas.

## Angka utama

| Pertanyaan | Hasil |
|------------|-------|
| Test case dihasilkan Claude dari SRS | **98** |
| Valid setelah review (V + VA) | **97 (99,0%)**; 65 sepenuhnya berdasar SRS, 32 valid dengan asumsi/ambiguitas yang dicatat |
| Sebagian diciptakan (PI) | **1 (1,0%)** |
| Diciptakan seluruhnya (I) | **0** |
| Tidak valid (X) | **0** |
| Dieksekusi terhadap mock | **60 (61,2%)**: 56 lolos, **3 gagal**, 1 ambigu (TC-061, tidak dapat diputuskan sampai D-04 dijawab) |
| Tidak dapat dieksekusi pada prototipe | **38 (38,8%)** |
| Test case yang gagal dan terkonfirmasi sebagai defect implementasi | **3** (TC-045, TC-055, TC-098), yaitu 3,1% dari 98, 5,0% dari 60 yang dieksekusi |
| Test case terkait ≥ 1 defect yang tercatat (termasuk temuan dokumen, tanpa D-16) | **19 (19,4%)**; 3 terkonfirmasi eksekusi, 16 temuan dokumen yang dinilai reviewer |
| Defect tercatat | **17**: 3 implementasi, 14 spesifikasi/desain; Medium 6, Low 11, High/Critical 0 |
| AC SRS yang tercakup | 76 dari 76 |

Alasan 38 test case tidak dapat dieksekusi: login/registrasi tidak punya endpoint (10), pengiriman webhook/email/pengingat tidak disimulasikan (6), laporan/audit untuk peran tidak punya endpoint (4), suspend Admin (4), antrean/SLA (3), autentikasi kunci API (3), NFR yang butuh lingkungan atau beban (7), pemindaian malware (1).

## Cara membaca angka ini dengan benar

1. **"Valid" bukan "terbukti benar".** 97% valid berarti hasil yang diharapkan sejalan dengan SRS menurut peninjau. Hanya 60 test case benar-benar dijalankan. 38 lainnya hanya ditinjau di atas kertas.
2. **Jumlah test case yang dikarang sangat kecil, dan itu mungkin terlalu rendah.** Alasannya: (a) SRS yang diuji ditulis dengan angka dan batas yang sangat eksplisit oleh model yang sama, sehingga test case mudah diturunkan; (b) generator disuruh mencatat asumsi sendiri, yang menekan klaim yang diciptakan diam-diam; (c) peninjau adalah model yang sama dengan generator, sehingga titik buta bersama tidak terlihat. Pada SRS nyata yang berantakan, saya memperkirakan angka yang lebih buruk, tetapi itu perkiraan, bukan pengukuran.
3. **Defect yang ditemukan sedikit dan ringan.** Tiga defect implementasi: satu Medium, dua Low. Ini sebagian karena mock dibuat oleh model yang sama dengan penulis spesifikasi; ia cenderung menafsirkan dokumen dengan cara yang sama. Ini tidak membuktikan bahwa AI-generated test case "tidak banyak menemukan bug"; yang terukur hanya hasil di setup ini.
4. **Temuan dokumen (14) lebih berharga dari temuan kode (3).** Lewat test case terlihat bahwa FSD dan SRS tidak sepenuhnya selaras (mis. D-01, D-06, D-07). Itu pelajaran SA: menulis test case dari SRS adalah cara murah menguji dokumen.
5. **Dua koreksi atas uji saya sendiri** dicatat di `test-case-review.md`: TC-083 (diperketat sebelum laporan pertama) dan TC-061 (hasil PASS diubah menjadi AMBIGUOUS setelah review terpandu).

## Hasil review ulang (10 sampel)

Review ulang dilakukan oleh Claude atas permintaan Daffa; Daffa menyetujui koreksinya tetapi belum menilai sendiri per item. Dari 10 sampel di bawah, 8 penilaian awal bertahan. Dua tidak: TC-061 (uji saya menyesuaikan diri dengan mock, sehingga PASS-nya tidak sah) dan TC-056 (membuka defect desain baru D-17 yang luput dari review pertama). Tingkat kesalahan review pertama pada sampel ini adalah **2 dari 10**. Sampel ini kecil dan dipilih karena berisiko, bukan acak, jadi angka itu tidak boleh dipukul rata ke 98 test case. Tetapi itu menunjukkan review pertama oleh model yang sama memang melewatkan hal penting.

## Keterbatasan

- Review oleh Claude, bukan manusia independen.
- Mock tipis, bukan sistem produksi; hasil eksekusi tidak mewakili sistem nyata.
- Satu SRS, satu domain, satu generator, satu kali jalan. Tidak ada pengulangan, jadi tidak ada informasi tentang variasi antar-jalan.
- Tidak ada pembanding manual (test case buatan manusia) pada SRS yang sama, jadi tidak ada klaim "AI lebih cepat/lebih baik dari manusia".

## Sampel yang disarankan untuk dicek manusia (10)

Cek apakah penilaian saya masuk akal: TC-018, TC-034, TC-037, TC-053, TC-056, TC-061, TC-072, TC-089, TC-096, dan TC-038. Untuk tiap kasus: baca AC rujukannya di `srs.md`, lalu putuskan sendiri apakah hasil yang diharapkan benar-benar tertulis di sana.
