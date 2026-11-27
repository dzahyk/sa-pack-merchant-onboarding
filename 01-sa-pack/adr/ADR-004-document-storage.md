# ADR-004: Dokumen di object storage terenkripsi

> **Simulated engagement by one person, fictional client, no real client.** Disusun dengan bantuan AI (Claude).

- **Status:** Diterima
- **Konteks:** Dokumen identitas dan bukti rekening bersifat sensitif; batas 5 MB per berkas (BR-03); retensi mengikuti kebijakan klien.
- **Keputusan:** Berkas disimpan di object storage dengan enkripsi saat disimpan; basis data hanya menyimpan metadata dan kunci objek. Akses lewat URL bertanda tangan berumur pendek, dan berkas dipindai malware sebelum dianggap valid.
- **Alternatif yang ditolak:**
  - *BLOB di PostgreSQL:* membengkakkan basis data dan cadangan, mempersulit pembatasan akses.
  - *Disk server aplikasi:* sulit direplikasi dan diaudit.
- **Konsekuensi:** Ada komponen tambahan; unggah dua langkah (metadata lalu berkas). Prototipe hanya menyimulasikan langkah metadata.
- **Validasi klien nyata:** Lokasi data (residensi) dan masa simpan dokumen merchant yang ditolak.
