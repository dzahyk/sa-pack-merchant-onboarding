# ADR-005: Log audit append-only di basis data yang sama

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude).

- **Status:** Diterima
- **Konteks:** Tujuan G-03 meminta 100% perubahan status terlacak, dan log tidak boleh diubah (FR-22). Perubahan status dan catatan audit harus konsisten.
- **Keputusan:** Tabel `AUDIT_LOG` dengan izin hanya INSERT dan SELECT, ditulis dalam transaksi yang sama dengan perubahan status.
- **Alternatif yang ditolak:**
  - *Layanan log terpisah:* catatan bisa hilang jika transaksi bisnis berhasil tetapi pencatatan gagal.
  - *Event sourcing penuh:* terlalu berat untuk lingkup ini.
- **Konsekuensi:** Konsistensi kuat dengan biaya sederhana. Pembuktian "tidak dapat diubah" bergantung pada pengaturan izin basis data; untuk bukti lebih kuat (mis. rantai hash) perlu keputusan lanjutan.
- **Risiko:** Administrator basis data tetap berpotensi mengubah data; mitigasi di luar lingkup dokumen ini.
