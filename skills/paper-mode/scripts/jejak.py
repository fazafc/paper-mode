#!/usr/bin/env python3
"""Jejak analisis: semua uji yang dijalankan, termasuk yang tidak berhasil.

jejak.py catat <folder> <jenis> "<keputusan>" "<alasan>" <bukti> "<hasil>"
         jenis: rencana (sebelum melihat hasil), analisis (uji yang dijalankan), ubah (rencana atau data berubah)
         bukti: berkas di dalam folder paper, misalnya data/uji-t.txt
jejak.py lapor <folder> <no> <bagian/04-hasil.md | "tidak: alasannya">
jejak.py cek <folder>      keluar 1 kalau ada ERROR

Tersimpan di jejak.tsv, hanya bisa ditambah. Salah catat: tambahkan baris `ubah` yang menjelaskannya.
Tiap baris membawa sidik baris sebelumnya, jadi baris yang diedit atau dihapus di tengah akan ketahuan.
Tidak ketahuan: analisis yang tidak pernah dicatat, dan baris terakhir yang dihapus.
"""
import hashlib, re, sys
from datetime import datetime
from pathlib import Path

KOLOM = ["no", "waktu", "jenis", "keputusan", "alasan", "bukti", "hasil", "sidik"]
JENIS = ("rencana", "analisis", "ubah")


def sidik(lalu, isi):
    return hashlib.sha256("\t".join([lalu, *isi]).encode()).hexdigest()[:12]


def baris(folder):
    p = Path(folder) / "jejak.tsv"
    if not p.exists(): return []
    return [b.split("\t") for b in p.read_text(encoding="utf-8").splitlines()[1:] if b.strip()]


def tambah(folder, jenis, *isi):
    lama = baris(folder)
    # Sel yang diawali = + - @ dibaca sebagai rumus oleh Excel.
    isi = [("'" + s if s[:1] in "=+-@" and s else s) for s in (" ".join(x.split()) for x in isi)]
    b = [str(len(lama) + 1), datetime.now().astimezone().isoformat(timespec="seconds"), jenis, *isi]
    b.append(sidik(lama[-1][-1] if lama else "", b))
    p = Path(folder) / "jejak.tsv"
    if not p.exists(): p.write_text("\t".join(KOLOM) + "\n", encoding="utf-8")
    with p.open("a", encoding="utf-8") as f: f.write("\t".join(b) + "\n")
    return int(b[0])


def berkas(folder, nama):
    """Berkas itu ada dan memang di dalam folder paper."""
    f = Path(folder).resolve(); p = (f / nama).resolve()
    return bool(nama) and p.is_file() and f in p.parents


def catat(folder, jenis, keputusan, alasan, bukti, hasil):
    if jenis not in JENIS: sys.exit(f"jenis harus salah satu dari: {', '.join(JENIS)}")
    if not all(x.strip() for x in (keputusan, alasan, hasil)): sys.exit("keputusan, alasan, dan hasil wajib diisi")
    if jenis == "analisis" and not berkas(folder, bukti): sys.exit(f"bukti tidak ada di folder paper: {bukti or '(kosong)'}")
    print("baris", tambah(folder, jenis, keputusan, alasan, bukti, hasil))


def lapor(folder, no, di):
    if not any(b[0] == no and b[2] == "analisis" for b in baris(folder)): sys.exit(f"baris {no} bukan analisis")
    if not berkas(folder, di) and not re.match(r"tidak:\s*\S+(\s+\S+){2,}", di): sys.exit('isi berkas bagian yang ada, atau "tidak: alasannya" (paling sedikit 3 kata)')
    print("baris", tambah(folder, "lapor", no, "", di, ""))


def periksa(folder):
    h, lalu, b = [], "", baris(folder)
    def add(t, m): h.append((t, "jejak.tsv", m))
    for i, x in enumerate(b, 1):
        if len(x) != len(KOLOM) or x[0] != str(i) or x[-1] != sidik(lalu, x[:-1]):
            add("ERROR", f"baris {i} diubah atau ada baris yang dihapus sebelum ini"); return h
        lalu = x[-1]
    akhir = {x[3]: x[5] for x in b if x[2] == "lapor"}
    uji = [x for x in b if x[2] == "analisis"]
    for x in uji:
        if not berkas(folder, x[5]): add("ERROR", f"baris {x[0]}: bukti hilang ({x[5]})")
        di = akhir.get(x[0])
        if not di: add("ERROR", f"baris {x[0]}: analisis belum dilaporkan di naskah: {x[3][:60]}")
        elif di.startswith("tidak:"): add("WARN", f"baris {x[0]}: tidak dilaporkan ({di[6:].strip()[:60]}); sebutkan di Metode atau Keterbatasan")
        elif not berkas(folder, di): add("ERROR", f"baris {x[0]}: bagian {di} tidak ada")
    if uji and not any(x[2] == "rencana" and int(x[0]) < int(uji[0][0]) for x in b): add("WARN", "analisis dimulai tanpa rencana tercatat; tulis sebagai eksploratif")
    return h


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or {"catat": 7, "lapor": 4, "cek": 2}.get(a[0]) != len(a): sys.exit(__doc__)
    if not (Path(a[1]) / "paper.json").exists(): sys.exit("paper.json tidak ada; jalankan paper.py mulai")
    if a[0] == "catat": catat(*a[1:])
    elif a[0] == "lapor": lapor(*a[1:])
    else:
        h, n = periksa(a[1]), sum(b[2] == "analisis" for b in baris(a[1]))
        for t, _, m in h: print(f"{t:5} {m}")
        e = sum(t == "ERROR" for t, _, _ in h)
        print(f"{'GAGAL' if e else 'LOLOS'}: {n} analisis tercatat, {e} ERROR, {len(h) - e} WARN. Analisis yang tidak dicatat tidak terlihat di sini.")
        sys.exit(bool(e))
