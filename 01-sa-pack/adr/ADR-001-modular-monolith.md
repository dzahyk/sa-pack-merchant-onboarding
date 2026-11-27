# ADR-001: Modular monolith, bukan mikroservis

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude).

- **Status:** Diterima
- **Konteks:** Beban sekitar 25 pengajuan/hari (wawancara fiktif Head of Operations), satu tim engineering kecil, kebutuhan konsistensi data tinggi (status dan audit harus atomik).
- **Keputusan:** Satu layanan (Onboarding Service) dengan modul terpisah jelas (Identity, Application, Review, Activation, Credentials, Webhook, Notification, Audit).
- **Alternatif yang ditolak:**
  - *Mikroservis per modul:* biaya operasional (deployment, tracing, transaksi terdistribusi) tidak sebanding dengan beban; transisi status dan audit sulit atomik.
  - *Serverless per endpoint:* sulit menjaga transaksi dan antrean dengan retry terkontrol.
- **Konsekuensi:** Sederhana dioperasikan dan dites. Skala vertikal cukup untuk beban saat ini. Batas modul dijaga lewat antarmuka internal agar bisa dipecah kelak bila beban tumbuh jauh di atas perkiraan.
- **Yang perlu divalidasi klien nyata:** Perkiraan beban jangka panjang.
