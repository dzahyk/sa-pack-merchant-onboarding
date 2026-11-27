# Simulated engagement by one person, fictional client, no real client.
# Menggabungkan test-cases-raw.md + results.json + hasil review manual (di bawah) menjadi
# test-case-matrix.md dan mencetak metrik. Angka dihitung dari data, bukan diketik tangan.
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent

# Review (oleh Claude, bukan manusia independen). V = valid dan sepenuhnya berdasar SRS;
# VA = valid, tetapi hasil yang diharapkan bergantung pada asumsi/ambiguitas SRS yang tercatat;
# PI = sebagian diciptakan (ada pernyataan yang tidak ada di SRS); I = diciptakan; X = tidak valid.
VA = {"TC-005", "TC-006", "TC-010", "TC-018", "TC-021", "TC-022", "TC-025", "TC-027", "TC-034", "TC-035",
      "TC-037", "TC-041", "TC-046", "TC-047", "TC-053", "TC-056", "TC-060", "TC-061", "TC-064", "TC-067",
      "TC-069", "TC-071", "TC-072", "TC-073", "TC-076", "TC-077", "TC-078", "TC-082", "TC-087", "TC-088",
      "TC-094", "TC-096"}
PI = {"TC-089"}
INVENTED = set()
INVALID = set()

# Defect: ID -> (jenis, severity, ringkasan, [TC])
DEFECTS = {
    "D-01": ("Implementasi", "Medium", "Permintaan revisi tanpa dokumen ditolak dan tanpa alasan umum diterima (melanggar AC-10.1)", ["TC-045"]),
    "D-02": ("Implementasi", "Low", "Reviewer memutuskan pengajuan PENDING_COMPLIANCE mendapat 409, bukan 403 (pemeriksaan status mendahului peran; AC-13.1, NFR-07)", ["TC-055"]),
    "D-03": ("Implementasi", "Low", "Waktu pada log audit berupa epoch desimal, bukan ISO 8601 UTC (NFR-08)", ["TC-098"]),
    "D-04": ("Spesifikasi", "Medium", "AC-14.4/AC-18.3/AC-18.4: 'diulang N kali' ambigu (apakah percobaan pertama dihitung); mock memberi 3 percobaan total", ["TC-061", "TC-072", "TC-073"]),
    "D-05": ("Spesifikasi", "Medium", "Status pengajuan setelah MISMATCH/UNAVAILABLE tidak didefinisikan; diagram status FSD tidak punya transisi dari APPROVED kembali ke reviewer", ["TC-060"]),
    "D-06": ("Spesifikasi", "Medium", "FSD 6.5 menyebut antrean compliance, tetapi SRS AC-07.1/07.3 tidak memberi COMPLIANCE akses melihat PENDING_COMPLIANCE", ["TC-038"]),
    "D-07": ("Spesifikasi + implementasi", "Medium", "Membuka kembali EXPIRED: FSD menggambarkan pengajuan yang sama kembali ke DRAFT; SRS diam soal data lama; mock membuat pengajuan baru tanpa dokumen lama", ["TC-078"]),
    "D-08": ("Spesifikasi", "Low", "Ubah risiko tidak punya operasi tersendiri; AC-06.5 'harus lewat revisi' ambigu otomatis/manual (mock mengubah otomatis jadi revisi)", ["TC-035"]),
    "D-09": ("Spesifikasi", "Low", "AC-12.2: apakah tepat hari ke-30 sudah boleh mengajukan ulang", ["TC-053"]),
    "D-10": ("Spesifikasi", "Low", "AC-05.4: field profil wajib tidak ditegaskan (AC-03.1 tidak menandai wajib)", ["TC-027"]),
    "D-11": ("Spesifikasi", "Low", "AC-01.3/AC-02.2: perilaku tepat di batas 24 jam / 15 menit tidak ditentukan", ["TC-005", "TC-010"]),
    "D-12": ("Spesifikasi", "Low", "AC-24.1: peran yang boleh melihat laporan SLA tidak disebut", ["TC-088"]),
    "D-13": ("Desain (OpenAPI)", "Low", "Skema OpenAPI memberi maximum 5242880 pada sizeBytes, sedangkan SRS meminta 413 FILE_TOO_LARGE; validator skema akan menghasilkan 4xx lain", ["TC-020"]),
    "D-14": ("Desain (OpenAPI)", "Low", "AC-05.3 meminta waktu submit tercatat, tetapi skema Application tidak memuat field itu sehingga tidak dapat diverifikasi lewat API", ["TC-024"]),
    "D-15": ("Desain (OpenAPI)", "Low", "AC-16.2 'respons berikutnya tidak memuat rahasia' tetapi tidak ada operasi baca kunci di API", ["TC-063"]),
    "D-16": ("Spesifikasi (lintas bidang)", "Low", "Kode kesalahan banyak penolakan tidak dipetakan eksplisit di SRS", ["TC-006", "TC-022", "TC-046", "TC-064", "TC-067"]),
    # Ditambahkan setelah review ulang 10 sampel (oleh Claude, koreksi disetujui Daffa).
    "D-17": ("Desain (ERD)", "Medium", "ERD memberi USER satu kolom role, sehingga satu orang tidak mungkin reviewer sekaligus compliance; AC-13.2 (empat mata per pengguna) jadi tidak bermakna, atau ERD harus mendukung banyak peran. Uji lolos hanya karena token mock mengizinkan id yang sama memakai dua peran", ["TC-056"]),
}


def parse_cases():
    rows = []
    for line in (HERE / "test-cases-raw.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("| TC-"):
            c = [x.strip() for x in line.strip().strip("|").split(" | ")]
            rows.append(dict(id=c[0], ac=c[1], title=c[2], kind=c[6], layer=c[7], prio=c[8]))
    return rows


def fr_of(ac):
    out = []
    for a in re.findall(r"(AC-\d+|NFR-\d+)", ac):
        out.append("FR-" + a[3:] if a.startswith("AC") else a)
    return ", ".join(dict.fromkeys(out))


def verdict(t):
    if t in INVALID:
        return "X"
    if t in INVENTED:
        return "I"
    if t in PI:
        return "PI"
    if t in VA:
        return "VA"
    return "V"


def main():
    cases = parse_cases()
    res = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    linked = {}
    for d, (_k, _s, _txt, tcs) in DEFECTS.items():
        for t in tcs:
            linked.setdefault(t, []).append(d)
    vc = Counter(verdict(c["id"]) for c in cases)
    ec = Counter(res[c["id"]]["status"] for c in cases)
    confirmed = sorted(t for t in res if res[t]["status"] == "FAIL")
    exposed = sorted(t for t in linked if not all(d == "D-16" for d in linked[t]))
    exposed_all = sorted(linked)
    ne_reasons = Counter(res[c["id"]]["note"] for c in cases if res[c["id"]]["status"] == "NOT_EXECUTABLE")
    sev = Counter(v[1] for v in DEFECTS.values())
    kinds = Counter(v[0] for v in DEFECTS.values())

    out = ["# Matriks Test Case", "",
           "> Simulated engagement by one person, fictional client, no real client. Dihasilkan oleh `build_reports.py` dari `test-cases-raw.md`, `results.json`, dan review manual.", "",
           "Legenda review: V valid; VA valid dengan asumsi/ambiguitas SRS; PI sebagian diciptakan; I diciptakan; X tidak valid. "
           "Eksekusi: PASS/FAIL terhadap mock; NOT_EXECUTABLE = tidak dapat dijalankan pada prototipe; AMBIGUOUS = dijalankan tetapi hasil tidak dapat diputuskan karena ambiguitas SRS.", "",
           "| TC | Kebutuhan | AC | Judul | Jenis | Lapisan | Prio | Review | Eksekusi | Defect |",
           "|----|-----------|----|-------|-------|---------|------|--------|----------|--------|"]
    for c in cases:
        out.append(f"| {c['id']} | {fr_of(c['ac'])} | {c['ac']} | {c['title']} | {c['kind']} | {c['layer']} | {c['prio']} | "
                   f"{verdict(c['id'])} | {res[c['id']]['status']} | {', '.join(linked.get(c['id'], [])) or '-'} |")
    (HERE / "test-case-matrix.md").write_text("\n".join(out) + "\n", encoding="utf-8")

    n = len(cases)
    print(f"Total test case: {n}")
    print("Review:", dict(vc))
    print("Eksekusi:", dict(ec))
    print("FAIL terkonfirmasi:", confirmed)
    print("TC terkait defect (tanpa D-16):", len(exposed), exposed)
    print("TC terkait defect (dengan D-16):", len(exposed_all))
    print("Defect:", len(DEFECTS), dict(kinds), dict(sev))
    print("Alasan tidak executable:")
    for k, v in ne_reasons.items():
        print("  ", v, k)
    ac_all = {a for c in cases for a in re.findall(r"AC-\d+\.\d+", c["ac"])}
    print("AC tercakup test case:", len(ac_all))


if __name__ == "__main__":
    main()
