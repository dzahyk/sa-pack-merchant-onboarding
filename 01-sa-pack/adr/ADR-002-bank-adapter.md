# ADR-002: Verifikasi rekening lewat adaptor yang dapat diganti

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude).

- **Status:** Diterima
- **Konteks:** Aktivasi (FR-14) bergantung pada verifikasi rekening oleh pihak ketiga. Penyedia belum dipilih klien, dan hasil bisa `MATCH`, `MISMATCH`, atau `UNAVAILABLE`.
- **Keputusan:** Definisikan antarmuka `BankVerifier` dengan tiga hasil di atas dan satu implementasi simulasi. Kegagalan layanan diperlakukan sebagai `UNAVAILABLE` (retry 3 kali, lalu manual).
- **Alternatif yang ditolak:**
  - *Integrasi langsung ke satu penyedia:* mengunci desain ke penyedia yang belum dipilih.
  - *Verifikasi manual saja:* melanggar tujuan G-01 (kecepatan).
- **Konsekuensi:** Penyedia nyata dapat ditukar tanpa mengubah alur status. Perilaku `UNAVAILABLE` perlu diuji eksplisit.
- **Validasi klien nyata:** Penyedia, biaya per verifikasi, dan SLA mereka.
