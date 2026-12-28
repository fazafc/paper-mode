#!/usr/bin/env python3
"""Log SLR: hitungan PRISMA berasal dari catatan, tidak diketik.

prisma.py mulai <folder>   buat pencarian.csv dan skrining.csv kosong, set jenis menjadi slr
prisma.py cek <folder>     periksa log dan cetak alur; keluar 1 kalau ada ERROR

Isi kolom: playbooks/slr.md.
"""
import csv, json, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper import baca

CARI = ["basis", "tanggal", "kueri", "filter", "jumlah", "berkas"]
SARING = ["id", "doi", "judul", "asal", "duplikat_dari", "penilai_1", "awal_1", "penilai_2", "awal_2", "awal",
          "teks_penuh", "akhir_1", "akhir_2", "akhir", "alasan"]
PUTUSAN = {"", "ya", "tidak"}
AI = re.compile(r"\b(ai|claude|gpt\S*|chatgpt|gemini|llm|copilot)\b", re.I)


def tabel(folder, nama):
    p = Path(folder) / nama
    if not p.exists(): return []
    with p.open(encoding="utf-8-sig", newline="") as fh:
        return [{k: (v or "").strip() for k, v in b.items() if k} for b in csv.DictReader(fh)]


def doi(x):
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", x.lower())


def mulai(folder):
    f = Path(folder)
    for nama, kolom in (("pencarian.csv", CARI), ("skrining.csv", SARING)):
        if not (f / nama).exists(): (f / nama).write_text(",".join(kolom) + "\n", encoding="utf-8")
    p = baca(f, "paper.json", {}); p["jenis"] = "slr"
    (f / "paper.json").write_text(json.dumps(p, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def periksa(folder):
    """(temuan, alur). alur None selama belum ada pencarian yang tercatat."""
    h, cari, semua = [], tabel(folder, "pencarian.csv"), tabel(folder, "skrining.csv")
    def add(t, di, m): h.append((t, di, m))
    if not cari:
        add("ERROR", "pencarian.csv", "belum ada pencarian yang tercatat; alur PRISMA = NA")
        return h, None
    for nama, baris, kolom in (("pencarian.csv", cari, CARI), ("skrining.csv", semua, SARING)):
        kurang = [k for k in kolom if baris and k not in baris[0]]
        if kurang:
            add("ERROR", nama, "kolom hilang: " + ", ".join(kurang)); return h, None
    per, basis = Counter(b["asal"] for b in semua), Counter()
    for c in cari:
        for k in ("basis", "tanggal", "kueri", "jumlah", "berkas"):
            if not c[k]: add("ERROR", "pencarian.csv", f"{c['basis'] or '?'}: {k} kosong")
        if c["berkas"] and not (Path(folder) / c["berkas"]).is_file(): add("ERROR", "pencarian.csv", f"{c['basis']}: ekspor {c['berkas']} tidak ada")
        if c["jumlah"].isdigit(): basis[c["basis"]] += int(c["jumlah"])
        elif c["jumlah"]: add("ERROR", "pencarian.csv", f"{c['basis']}: jumlah bukan bilangan")
    for n in sorted(set(per) | set(basis)):
        if per[n] != basis[n]: add("ERROR", "skrining.csv", f"{n or '(asal kosong)'}: {per[n]} catatan, log pencarian {basis[n]}")
    ids = Counter(b["id"] for b in semua)
    for i, n in ids.items():
        if n > 1 or not i: add("ERROR", "skrining.csv", f"id '{i}' kosong atau ganda")
    unik = [b for b in semua if not b["duplikat_dari"]]
    induk = {b["id"] for b in unik}
    for b in semua:
        if b["duplikat_dari"] and b["duplikat_dari"] not in induk: add("ERROR", b["id"], f"duplikat dari {b['duplikat_dari']}, yang tidak ada atau juga duplikat")
    for d, n in Counter(doi(b["doi"]) for b in unik if b["doi"]).items():
        if n > 1: add("ERROR", "skrining.csv", f"DOI {d} muncul {n} kali tanpa ditandai duplikat")
    for b in unik:
        i = b["id"]
        for k in ("awal_1", "awal_2", "awal", "akhir_1", "akhir_2", "akhir"):
            if b[k] not in PUTUSAN: add("ERROR", i, f"{k} harus ya atau tidak")
        if b["teks_penuh"] not in ("", "dapat", "tidak"): add("ERROR", i, "teks_penuh harus dapat atau tidak")
        for t in ("awal", "akhir"):
            if b[t] and not (b[t + "_1"] and b[t + "_2"]): add("ERROR", i, f"putusan {t} tanpa dua penilaian")
        if b["awal"] or b["akhir"]:
            p1, p2 = b["penilai_1"], b["penilai_2"]
            if not p1 or not p2 or p1.lower() == p2.lower(): add("ERROR", i, "perlu dua penilai yang berbeda")
            elif AI.search(p1) or AI.search(p2): add("ERROR", i, "AI tidak dihitung sebagai penilai")
        if b["teks_penuh"] and b["awal"] != "ya": add("ERROR", i, "teks penuh dicari padahal belum lolos awal")
        if b["akhir"] and b["teks_penuh"] != "dapat": add("ERROR", i, "putusan akhir tanpa teks penuh")
        if b["akhir"] == "tidak" and not b["alasan"]: add("ERROR", i, "dikeluarkan tanpa alasan")
    hitung = lambda k, v: sum(b[k] == v for b in unik)
    alur = {"ditemukan": len(semua), "duplikat": len(semua) - len(unik), "disaring": sum(bool(b["awal"]) for b in unik),
            "keluar_awal": hitung("awal", "tidak"), "teks_dicari": hitung("awal", "ya"), "teks_tidak_didapat": hitung("teks_penuh", "tidak"),
            "dinilai_penuh": sum(bool(b["akhir"]) for b in unik), "keluar_penuh": hitung("akhir", "tidak"), "masuk": hitung("akhir", "ya")}
    sisa = hitung("awal", "") + sum(b["awal"] == "ya" and not b["teks_penuh"] or b["teks_penuh"] == "dapat" and not b["akhir"] for b in unik)
    if sisa: add("ERROR", "skrining.csv", f"{sisa} catatan belum selesai; angka di bawah sementara")
    return h, alur


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) != 2 or a[0] not in ("mulai", "cek"): sys.exit(__doc__)
    if not (Path(a[1]) / "paper.json").exists(): sys.exit("paper.json tidak ada; jalankan paper.py mulai")
    if a[0] == "mulai": sys.exit(mulai(a[1]))
    h, alur = periksa(a[1])
    for t, di, m in h: print(f"{t:5} {di}: {m}")
    for k, v in (alur or {}).items(): print(f"{k:20} {v}")
    for r, n in Counter(b["alasan"] for b in tabel(a[1], "skrining.csv") if b.get("akhir") == "tidak").most_common(): print(f"  keluar: {r or '(tanpa alasan)'} {n}")
    sys.exit(bool(h))
