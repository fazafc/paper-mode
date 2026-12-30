#!/usr/bin/env python3
"""Periksa jejak bukti naskah. cek.py <folder> [--final]; keluar 1 kalau ada ERROR.

ERROR: sitasi tidak terdaftar atau belum dibaca, angka di Hasil dan Abstrak tanpa asal, berkas asal hilang,
       klaim tanpa bukti, kutipan partisipan yang tidak ada di transkrip, aturan pengguna. Dengan --final juga: bagian, persetujuan, pernyataan, KONFIRMASI,
       dan batas kata.
WARN:  hanya abstrak yang dibaca, kata yang terlalu kuat, klaim tanpa batas atau tandingan, sumber tidak dipakai.
Yang tidak diperiksa: kebenaran klaim, ketepatan statistik, dan apakah sumber mendukung kalimatnya.
"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper import JENIS, baca, bagian, kata

SITASI = re.compile(r"(?<![\w.])@([A-Za-z0-9_][\w:.#$%&+?<>~/-]*)")
# Persen, desimal, dan bilangan 2 digit ke atas. Satu digit dilewati: terlalu sering berupa hitungan biasa.
ANGKA = re.compile(r"(?<![\w.,])[-−]?\d+(?:[.,]\d+)*\s?%|(?<![\w.,])[-−]?\d+(?:[.,]\d+)+(?![\w%])|(?<![\w.,])[-−]?\d{2,}(?![\w%]|[.,]\d)")
KUAT = re.compile(r"\b(membuktikan|terbukti|tidak diragukan|belum pernah (?:ada|diteliti|dilakukan)|pertama kali(?:nya)?|selalu|proves?|proven|undoubtedly|for the first time|never been studied)\b", re.I)
SIGNIFIKAN = re.compile(r"\b(signifikan|significant(?:ly)?)\b", re.I)
UJI = re.compile(r"\bp\s*[<=>]|\bCI\b|interval kepercayaan|confidence interval|statisti", re.I)


def bersih(t):
    return re.sub(r"<!--.*?-->|```.*?```", " ", t, flags=re.S)


def kunci_sitasi(t):
    return {k.rstrip(".,:;?/") for k in SITASI.findall(bersih(t))}


def normal(a):
    return re.sub(r"\s", "", str(a)).replace("−", "-")


def angka(t):
    t = re.sub(r"\[(?:KONFIRMASI|PENDING)[^\]]*\]|!?\[[^\]]*\]\([^)]*\)(?:\{[^}]*\})?|https?://\S+", " ", bersih(t))
    t = re.sub(r"\b(Tabel|Gambar|Table|Figure|Bagian|Section|Persamaan|Equation)\s+\d+(?:\.\d+)*", " ", t, flags=re.I)
    for baris in t.splitlines():
        if baris.startswith("#"): continue
        for k in re.split(r"(?<=[.!?])\s+", baris):
            if SITASI.search(k): continue  # angka milik sumber yang disitasi
            for m in ANGKA.finditer(k):
                n = normal(m.group())
                if not re.fullmatch(r"(19|20)\d\d", n): yield n


def huruf(t):
    return " ".join(re.findall(r"\w+", t.lower()))


def kutipan(t):
    """Blok > "..." (P3) tanpa sitasi: teks tanpa keterangan penutur di ujungnya."""
    for blok in re.findall(r"(?:^>.*\n?)+", bersih(t), re.M):
        q = " ".join(b.lstrip("> ").strip() for b in blok.splitlines()).strip()
        if q and not SITASI.search(q): yield re.sub(r"\s*\([^()]*\)[.\s]*$", "", q)


def periksa(folder, final=False):
    f, h = Path(folder), []
    def add(tingkat, di, pesan): h.append((tingkat, di, pesan))
    p, b = baca(f, "paper.json", {}), bagian(f)
    sumber = {s.get("id") for s in baca(f, "sumber.json", [])}
    bacaan, daftar = baca(f, "bacaan.json", {}), baca(f, "angka.json", [])
    wajib = "ERROR" if final else "WARN"

    for x in ("pertanyaan", "kontribusi"):
        if not p.get(x): add(wajib, "paper.json", f"{x} kosong")
    if not p.get("klaim"): add(wajib, "paper.json", "klaim kosong")
    for i, k in enumerate(p.get("klaim", []), 1):
        if not k.get("bukti"): add("ERROR", "paper.json", f"klaim {i} tanpa bukti")
        if not k.get("batas"): add("WARN", "paper.json", f"klaim {i} tanpa batas")
        if p.get("jenis") in ("studi-kasus", "konseptual") and not k.get("tandingan"): add("WARN", "paper.json", f"klaim {i} tanpa tandingan (penjelasan lain atau bantahan terkuat)")
    if p.get("jenis", "empiris") not in JENIS: add("ERROR", "paper.json", f"jenis '{p['jenis']}' tidak dikenal; pilihan: {', '.join(JENIS)}")
    transkrip = [huruf(x.read_text(encoding="utf-8")) for x in sorted((f / "data/transkrip").glob("*")) if x.suffix in (".txt", ".md")]
    for n, t in b.items():
        for q in kutipan(t):
            potong = [f" {huruf(x)} " for x in re.split(r"\[?(?:\.{3}|…)\]?", q) if huruf(x)]
            if not any(all(x in f" {s} " for x in potong) for s in transkrip): add("ERROR", n, f"kutipan tidak ada di data/transkrip: {q[:60]}")
    if b:
        for x in ("klaim", "kerangka"):
            if not p.get("disetujui", {}).get(x): add(wajib, "paper.json", f"{x} belum disetujui pengguna")

    dipakai = set()
    for n, t in b.items():
        for k in sorted(kunci_sitasi(t)):
            dipakai.add(k)
            if k not in sumber: add("ERROR", n, f"sitasi @{k} tidak ada di sumber.json"); continue
            d = bacaan.get(k, {}).get("dibaca", "belum")
            if d == "abstrak": add("WARN", n, f"@{k} baru dibaca abstraknya")
            elif d != "penuh": add("ERROR", n, f"@{k} disitasi tetapi belum dibaca")
            elif not bacaan[k].get("temuan"): add("WARN", n, f"@{k} belum punya temuan di bacaan.json")
        c = bersih(t)
        tanda = len(re.findall(r"\[(?:KONFIRMASI|PENDING)", c))
        if tanda: add(wajib, n, f"{tanda} [KONFIRMASI] atau [PENDING] terbuka")
        for kal in re.split(r"(?<=[.!?])\s+", c):
            m = KUAT.search(kal)
            if m: add("WARN", n, f"kata terlalu kuat '{m.group()}': {kal.strip()[:80]}")
            if SIGNIFIKAN.search(kal) and not UJI.search(kal) and not SITASI.search(kal):
                add("WARN", n, f"'signifikan' tanpa uji: {kal.strip()[:80]}")
        for a in p.get("aturan", []):
            if re.search(a["pola"], c, re.I): add("ERROR", n, f"aturan pengguna: {a['ganti']}")
    for k in sorted(sumber - dipakai) if b else []: add("WARN", "sumber.json", f"{k} tidak disitasi")

    tahu = {normal(a.get("nilai", "")) for a in daftar}
    for a in daftar:
        if not a.get("asal") or not (f / a["asal"]).is_file(): add("ERROR", "angka.json", f"{a.get('nilai')}: berkas asal tidak ada ({a.get('asal') or 'kosong'})")
    pilih = lambda *kata2: {n: t for n, t in b.items() if any(x in n.lower() for x in kata2)}
    abstrak = pilih("abstrak", "abstract")
    for n, t in {**pilih("hasil", "result", "temuan", "finding", "kasus"), **abstrak}.items():
        for a in dict.fromkeys(angka(t)):
            if a not in tahu: add("ERROR", n, f"angka {a} tanpa asal di angka.json")
    isi = {a for n, t in b.items() if n not in abstrak for a in angka(t)}
    for n, t in abstrak.items():
        if len(b) > len(abstrak):
            for a in dict.fromkeys(angka(t)):
                if a not in isi: add(wajib, n, f"angka {a} di abstrak tidak ada di isi")
        if p.get("batas_abstrak") and kata(t) > p["batas_abstrak"]: add(wajib, n, f"abstrak {kata(t)} kata, batas {p['batas_abstrak']}")
    total = sum(kata(t) for t in b.values())
    if p.get("batas_kata") and total > p["batas_kata"]: add(wajib, "bagian", f"{total} kata, batas {p['batas_kata']}")
    if final:
        if (f / "jejak.tsv").exists():
            import jejak
            h += jejak.periksa(f)
        if p.get("jenis") == "slr":
            import prisma
            h += prisma.periksa(f)[0]
        for w in p.get("bagian_wajib", []):
            if not any(w.lower() in n.lower() and kata(t) for n, t in b.items()): add("ERROR", "bagian", f"bagian {w} belum ada")
        semua = " ".join(map(bersih, b.values())).lower()
        for w in p.get("pernyataan_wajib", []):
            if w.lower() not in semua: add("ERROR", "bagian", f"pernyataan '{w}' belum ada")
    return h


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--final"]
    if len(a) != 1: sys.exit(__doc__)
    if not (Path(a[0]) / "paper.json").exists(): sys.exit("paper.json tidak ada; jalankan paper.py mulai")
    h = periksa(a[0], "--final" in sys.argv)
    for t, di, m in sorted(h, key=lambda x: x[0]): print(f"{t:5} {di}: {m}")
    e = sum(t == "ERROR" for t, _, _ in h)
    print(f"{'GAGAL' if e else 'LOLOS'}: {e} ERROR, {len(h) - e} WARN. Kebenaran klaim dan isi sumber tidak diperiksa.")
    sys.exit(bool(e))
