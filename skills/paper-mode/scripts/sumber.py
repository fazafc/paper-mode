#!/usr/bin/env python3
"""Pustaka lewat Crossref. Yang dikirim hanya DOI.

sumber.py tambah <folder> <kunci> <doi>   ambil metadata ke sumber.json, tandai belum dibaca
sumber.py cek <folder>                    DOI tidak ditemukan, judul beda, ditarik, dikoreksi
"""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper import baca

SIMPAN = ("title", "author", "container-title", "volume", "issue", "page", "issued", "DOI", "URL", "publisher")
JENIS = {"journal-article": "article-journal", "proceedings-article": "paper-conference", "book-chapter": "chapter",
         "posted-content": "article", "dissertation": "thesis", "monograph": "book", "edited-book": "book"}


def rapikan(doi):
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:\s*)", "", doi.strip(), flags=re.I)


def ambil(doi):
    """Metadata, atau None kalau Crossref tidak mengenalnya. Gangguan jaringan tetap menjadi galat."""
    url = "https://api.crossref.org/works/" + urllib.parse.quote(rapikan(doi), safe="")
    for jeda in (1, 2, 4, None):  # Crossref membatasi laju: 429 dicoba lagi
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "paper-mode"}), timeout=20) as r:
                return json.load(r)["message"]
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code != 429 or jeda is None: raise
            time.sleep(jeda)


def polos(j):
    j = j[0] if isinstance(j, list) and j else j or ""
    j = re.sub(r"<[^>]+>|^\s*(retracted|withdrawn)( article)?\s*:", " ", j, flags=re.I)
    return " ".join(re.findall(r"\w+", j.lower()))


def nilai(s, m):
    if m is None: return [("ERROR", "DOI tidak ada di Crossref; cek di doi.org (DataCite tidak tercakup)")]
    h, a, b = [], polos(s.get("title")), polos(m.get("title"))
    if SequenceMatcher(None, a, b).ratio() < 0.8 and not (a and b and (a.startswith(b) or b.startswith(a))):
        h.append(("ERROR", f"judul beda; Crossref: {b[:80]}"))
    jenis = {u.get("type", "").lower() for u in m.get("updated-by", [])}
    if jenis & {"retraction", "withdrawal", "removal"}: h.append(("ERROR", "artikel ini sudah ditarik"))
    elif jenis: h.append(("WARN", "ada pembaruan: " + ", ".join(sorted(jenis))))
    return h


def tambah(folder, kunci, doi):
    daftar, bacaan = baca(folder, "sumber.json", []), baca(folder, "bacaan.json", {})
    if any(s.get("id") == kunci for s in daftar): sys.exit(f"{kunci} sudah ada")
    m = ambil(doi)
    if m is None: sys.exit("DOI tidak ada di Crossref; tidak ditambahkan")
    s = {"id": kunci, "type": JENIS.get(m.get("type"), m.get("type", "article"))}
    for x in SIMPAN:
        v = m.get(x)
        if v: s[x] = v[0] if x in ("title", "container-title") else v
    if "author" in s: s["author"] = [{k: a[k] for k in ("family", "given") if k in a} or {"literal": a.get("name", "")} for a in s["author"]]
    daftar.append(s); bacaan.setdefault(kunci, {"dibaca": "belum", "temuan": "", "lokasi": "", "batas": ""})
    for nama, isi in (("sumber.json", daftar), ("bacaan.json", bacaan)):
        (Path(folder) / nama).write_text(json.dumps(isi, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{kunci}: {s.get('title')}. Buka artikelnya, lalu isi bacaan.json.")
    for t, x in nilai(s, m): print(f"{t:5} {kunci}: {x}")


def cek(folder):
    daftar, galat = baca(folder, "sumber.json", []), 0
    def satu(s):
        if not s.get("DOI"): return [("WARN", "tanpa DOI; periksa dokumennya sendiri")]
        try: return nilai(s, ambil(s["DOI"]))
        except OSError as e: return [("ERROR", f"belum terperiksa, Crossref tidak terjangkau ({e})")]
    with ThreadPoolExecutor(2) as ex:
        for s, h in zip(daftar, ex.map(satu, daftar)):
            for t, x in h: print(f"{t:5} {s.get('id')}: {x}"); galat += t == "ERROR"
    print(f"{len(daftar)} sumber, {galat} ERROR. Cocok di Crossref belum berarti mendukung kalimatnya.")
    return galat


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 4 and a[0] == "tambah": tambah(*a[1:])
    elif len(a) == 2 and a[0] == "cek": sys.exit(bool(cek(a[1])))
    else: sys.exit(__doc__)
