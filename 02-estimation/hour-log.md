# Hour Log (jam kerja nyata)

> Simulated engagement by one person, fictional client, no real client.
> Jam dicatat dari jam dinding sesi kerja bersama Claude; bukan perkiraan setelah kejadian.

| # | Mulai | Selesai | Durasi | Aktivitas | WBS ref |
|---|-------|---------|--------|-----------|---------|
| 1 | 12:46 | 13:13 | 0.45 | Perencanaan awal: checklist, opsi domain, diskusi lingkup dengan pengguna. Rentang jam dinding; sebagian adalah menunggu jawaban pengguna, jadi ini batas atas kerja aktif | 0.1 |
| 2 | 13:13 | 13:14 | 0.02 | Menulis wbs-estimate.md (hitungan PERT lewat skrip). Terukur dari jam dinding | 2.0 |
| 3 | 13:14 | 13:18 | 0.07 | Brief, wawancara, FSD, SRS, arsitektur, ERD, sequence diagram, OpenAPI (penulisan oleh AI; termasuk percobaan Write yang ditolak gate) | 1.1-1.5d |
| 4 | 13:18 | 13:21 | 0.05 | 5 ADR + indeks; meluncurkan 2 subagen independen (test case dari SRS, mock dari FSD+OpenAPI); menunggu dan membaca 98 test case. Waktu subagen berjalan paralel dan termasuk di sini | 1.6, 3.2, 3.3 |
| 5 | 13:21 | 13:25 | 0.07 | Skrip uji `run_tests.py`, eksekusi (57/3/38), memperketat TC-083 setelah memeriksa keluaran, `build_reports.py`, metrik | 3.3, 3.4 |
| 6 | 13:25 | 13:26 | 0.02 | Rencana uji, review, defect log, laporan metrik | 3.1, 3.4, 3.5, 3.6 |
| 7 | 13:26 | 13:27 | 0.02 | CR-001, matriks keterlacakan, laporan teknis | 1.9, 1.8, 1.7 |
| 8 | 13:27 | 13:29 | 0.03 | README, ringkasan portofolio, briefing, estimate-vs-actual | 4.1, 2.1 |

Total pekerjaan terestimasi (entri 2-8): 13:13 sampai 13:29 = 16 menit = 0.27 jam. Total sesi termasuk perencanaan awal (entri 1): 0.72 jam.

## Waktu review manusia (setelah paket selesai)

| # | Mulai | Selesai | Durasi | Aktivitas |
|---|-------|---------|--------|-----------|
| R1 | 14:04 | 14:10 | 0.10 | Review ulang 10 sampel oleh Claude, lalu menerapkan koreksi setelah Daffa menyetujui (TC-061 → AMBIGUOUS, defect baru D-17, pembaruan laporan) |

Catatan: R1 adalah waktu kerja Claude. Waktu Daffa membaca hasil review berada di antara pesan dan tidak terukur di sini; Daffa perlu mencatatnya sendiri.

Catatan metode: durasi = selisih jam dinding. Jeda saat menunggu jawaban pengguna dicatat terpisah bila terjadi dan tidak dihitung sebagai kerja.
