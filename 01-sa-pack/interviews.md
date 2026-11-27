# Wawancara Pemangku Kepentingan

> **Simulated engagement by one person, fictional client, no real client.** Wawancara ini **tidak pernah terjadi**: pertanyaan dan catatan disusun penulis (dengan bantuan AI) sebagai simulasi. Tidak ada narasumber nyata.

## Daftar pertanyaan per narasumber

**Head of Operations**
- Q-O1. Dari pendaftaran sampai aktif, tahap mana yang paling lama?
- Q-O2. Dokumen apa saja yang paling sering kurang?
- Q-O3. Berapa pengajuan masuk per hari, dan berapa reviewer?
- Q-O4. Apa yang terjadi kalau merchant tidak membalas permintaan perbaikan?

**Compliance Officer**
- Q-C1. Apa kriteria risiko rendah, sedang, tinggi?
- Q-C2. Persetujuan mana yang butuh dua orang?
- Q-C3. Berapa lama data dan log harus disimpan?
- Q-C4. Merchant yang ditolak boleh mengajukan lagi kapan?

**Engineering Lead**
- Q-E1. Bagaimana kunci API dibuat dan diputar sekarang?
- Q-E2. Webhook gagal terkirim: berapa kali dicoba ulang?
- Q-E3. Batas laju (rate limit) dan target kinerja?

**Perwakilan merchant pilot**
- Q-M1. Bagian apa dari proses sekarang yang paling membingungkan?
- Q-M2. Apakah Anda perlu tahu status pengajuan tanpa menelepon?

## Catatan wawancara (fiktif)

### Head of Operations
- Tahap terlama: menunggu merchant melengkapi dokumen (rata-rata 3 hari per putaran).
- Dokumen paling sering kurang: bukti rekening bisnis dan akta.
- Sekitar 25 pengajuan masuk per hari; 4 reviewer. Reviewer ingin antrean dengan indikator batas waktu.
- Merchant yang tidak membalas: belum ada aturan; operasional ingin pengingat otomatis dan penutupan otomatis setelah waktu tertentu. **Keputusan terbuka O-1.**

### Compliance Officer
- Risiko tinggi: kategori usaha tertentu (mis. penjualan digital bernilai tinggi, transfer dana) atau volume bulanan perkiraan di atas ambang yang ditetapkan.
- Risiko tinggi wajib disetujui dua orang (reviewer lalu compliance).
- Log audit disimpan 5 tahun.
- Penolakan: boleh mengajukan lagi setelah 30 hari, kecuali penolakan karena dokumen palsu (tidak boleh).
- Compliance meminta **tiga** dokumen wajib saja untuk risiko rendah; Ops meminta tetap lima dokumen. **Konflik K-1** (diselesaikan di FSD).

### Engineering Lead
- Kunci API produksi harus ditampilkan sekali dan disimpan hash-nya; ada rotasi.
- Webhook: minta 3 kali percobaan ulang; Ops ingin 5. **Konflik K-2.** Usulan engineering: 5 kali dengan jeda eksponensial, karena beban rendah.
- Rate limit 60 permintaan/menit per kunci; target API p95 di bawah 500 ms.

### Merchant pilot
- Paling membingungkan: tidak tahu dokumen mana yang ditolak dan mengapa.
- Ingin melihat status di portal dan menerima email saat berubah.

## Keputusan terbuka dan konflik (dibawa ke FSD)

| ID | Isu | Penyelesaian (oleh penulis, dengan alasan) |
|----|-----|--------------------------------------------|
| K-1 | 3 vs 5 dokumen wajib | Risiko rendah dan sedang: 4 dokumen wajib (akta bisa digantikan surat pernyataan untuk usaha perorangan); risiko tinggi: 5. Jalan tengah; **perlu konfirmasi klien nyata** |
| K-2 | Percobaan ulang webhook 3 vs 5 | 5 kali, jeda 1, 5, 30, 120, 600 detik (usulan engineering, beban rendah) |
| O-1 | Merchant tidak membalas revisi | Pengingat di hari 3 dan 7; pengajuan ditutup otomatis di hari 14 (status `EXPIRED`, bisa diajukan ulang) |

## Catatan metode dan keterbatasan

Narasumber dan jawabannya karangan penulis. Konflik di atas sengaja realistis, tetapi tetap hasil rekaan, jadi tidak membuktikan kemampuan menghadapi pemangku kepentingan nyata yang saling bertentangan.
