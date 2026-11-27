# ADR-003: Pekerjaan latar lewat antrean (webhook, email, pengingat)

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude).

- **Status:** Diterima
- **Konteks:** Webhook butuh retry bertahap (1, 5, 30, 120, 600 detik, BR-11), email dan pengingat tidak boleh menahan respons API (p95 ≤ 500 ms, NFR-01).
- **Keputusan:** Perubahan status menaruh event ke antrean; worker memproses pengiriman, email, pengingat, dan kedaluwarsa dengan penjadwalan ulang berjeda.
- **Alternatif yang ditolak:**
  - *Kirim sinkron saat request:* endpoint lambat dan gagal bila endpoint merchant lambat.
  - *Cron polling tabel:* jeda tidak presisi dan beban basis data bertambah.
- **Konsekuensi:** Event bersifat *at-least-once*; penerima webhook harus idempoten (ID event disertakan). Perlu pemantauan antrean.
- **Risiko:** Antrean macet menunda notifikasi; dimitigasi dengan alarm kedalaman antrean.
