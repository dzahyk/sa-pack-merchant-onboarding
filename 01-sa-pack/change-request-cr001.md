# Change Request CR-001: Eskalasi pengajuan yang melewati SLA

> **Simulated engagement by one person, fictional client, no real client.** Permintaan perubahan ini dikarang penulis untuk memperagakan analisis dampak; tidak ada klien nyata yang memintanya. Disusun dengan bantuan AI (Claude).

| Item | Isi |
|------|-----|
| Diminta oleh (fiktif) | Head of Operations |
| Alasan | Pada wawancara, reviewer ingin tanda lewat SLA; setelah baseline, operasional meminta tindak lanjut otomatis agar pengajuan tidak diam |
| Dokumen dasar | FSD v1.0, SRS v1.0 (baseline yang dipakai untuk test case dan prototipe) |
| Status | Dianalisis; tidak diimplementasikan |

## 1. Permintaan

Jika pengajuan berstatus SUBMITTED atau IN_REVIEW melewati batas SLA (BR-15) lebih dari **1 hari kerja**, sistem mengeskalasi ke peran baru **SUPERVISOR**: notifikasi email, penandaan "ESCALATED", dan SUPERVISOR dapat memindahkan pemegang klaim ke reviewer lain.

## 2. Opsi yang dipertimbangkan

| Opsi | Isi | Keputusan |
|------|-----|-----------|
| A | Notifikasi dan penandaan; supervisor memindahkan manual | **Dipilih**: sederhana, mempertahankan kendali manusia, risiko rendah |
| B | Pindah otomatis ke reviewer lain | Ditolak: risiko pekerjaan ganda dan konflik dengan aturan satu pemegang klaim (BR-07) |
| C | Tidak ada eskalasi, hanya laporan | Ditolak: tidak menjawab kebutuhan |

## 3. Analisis dampak

| Area | Dampak |
|------|--------|
| FSD | Aktor baru SUPERVISOR di bagian 2 (matriks hak akses); BR-17 baru; bagian 6.4 (antrean) menampilkan penanda ESCALATED; 6.8 (notifikasi) menambah email eskalasi |
| SRS | FR-25 baru (di bawah); AC-07.2 diperluas; AC-19.1 diperluas; NFR-07 menyertakan peran baru |
| ERD | Entitas baru `ESCALATION` (application_id, escalated_at, resolved_at, reassigned_to); `USER.role` bertambah nilai SUPERVISOR |
| Arsitektur | Worker dijadwalkan memeriksa SLA; memakai antrean yang sudah ada (ADR-003); tidak perlu ADR baru |
| OpenAPI | Endpoint baru `GET /escalations` dan `POST /applications/{id}/reassign` |
| Prototipe | Perlu 2 endpoint dan satu pemeriksaan kedaluwarsa SLA; dapat memakai jam yang dimajukan seperti uji klaim 4 jam |
| Pengujian | Test case baru ±8; regresi pada TC-036, 037, 038, 041, 074 |
| Risiko | Definisi hari kerja belum ada (defect D-11 sejenis); kalender libur perlu dikonfirmasi klien nyata |

## 4. Kebutuhan baru (draf, ditambahkan ke SRS sebagai v1.1)

- **FR-25 Eskalasi SLA**
  - AC-25.1 Pengajuan SUBMITTED atau IN_REVIEW yang melewati SLA lebih dari 1 hari kerja ditandai ESCALATED dan email dikirim ke semua SUPERVISOR.
  - AC-25.2 Hanya SUPERVISOR yang dapat memindahkan pemegang klaim; alasan wajib; pemegang baru harus REVIEWER yang berbeda.
  - AC-25.3 Pemindahan mengembalikan penanda ESCALATED dan tercatat di log audit.
  - AC-25.4 Pengajuan yang sudah ESCALATED tidak memicu email eskalasi kedua.

## 5. Draf test case baru (belum dibuat oleh generator)

CR-T1 batas tepat 1 hari kerja setelah SLA; CR-T2 eskalasi tidak berulang; CR-T3 hanya SUPERVISOR yang dapat memindahkan; CR-T4 pemegang baru sama dengan lama ditolak; CR-T5 alasan wajib; CR-T6 audit tercatat; CR-T7 pengajuan selesai sebelum 1 hari tidak dieskalasi; CR-T8 akhir pekan tidak dihitung sebagai hari kerja.

## 6. Estimasi dampak (ditulis sebelum mengerjakan analisis ini)

| Pekerjaan | O | M | P | E |
|-----------|---|---|---|---|
| Analisis dampak dan dokumen CR | 1.5 | 2.5 | 4 | 2.58 |

Total estimasi paket menjadi sekitar 34,7 jam (32,1 + 2,6). Jam nyata untuk CR ini ada di `hour-log.md` dan dibandingkan di `estimate-vs-actual.md`.

## 7. Yang sengaja tidak dilakukan

FSD dan SRS v1.0 tidak diedit, karena test case dan prototipe sudah mengacu padanya dan eksperimen QC memerlukan baseline yang tetap. Perubahan dituliskan sebagai tambahan di dokumen ini. Test case baru belum dibuat dan perubahan belum diimplementasikan di prototipe.
