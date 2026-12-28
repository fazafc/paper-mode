#!/usr/bin/env python3
"""Ingatan paper: mulai, status, rakit.

paper.py mulai <folder>    buat folder paper; berkas yang sudah ada tidak ditimpa
paper.py status <folder>   posisi sekarang dan langkah berikutnya
paper.py rakit <folder>    gabungkan bagian/ menjadi hasil/paper.docx (butuh pandoc)
"""
import json, re, subprocess, sys
from pathlib import Path

AWAL = {
    "judul": "", "penulis": [], "bahasa": "id", "jenis": "empiris", "tujuan": "",
    "pertanyaan": "", "kontribusi": "", "klaim": [],
    "disetujui": {"klaim": False, "kerangka": False},
    "batas_kata": 6000, "batas_abstrak": 250,
    "bagian_wajib": ["abstrak", "pendahuluan", "metode", "hasil", "pembahasan"],
    "pernyataan_wajib": ["konflik kepentingan", "ketersediaan data", "penggunaan AI"],
    "aturan": [],
}


def baca(folder, nama, kosong):
    p = Path(folder) / nama
    if not p.exists(): return kosong
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        sys.exit(f"{p} bukan JSON yang sah: {e}")


def bagian(folder):
    return {p.stem: p.read_text(encoding="utf-8") for p in sorted((Path(folder) / "bagian").glob("*.md"))}


def kata(teks):
    teks = re.sub(r"<!--.*?-->|```.*?```|\[[^\]]*@[^\]]*\]", " ", teks, flags=re.S)
    return len(re.findall(r"\w+(?:[-.,]\w+)*", teks))


def mulai(folder):
    f = Path(folder)
    for d in ("bagian", "data", "hasil"): (f / d).mkdir(parents=True, exist_ok=True)
    for nama, isi in (("paper.json", AWAL), ("sumber.json", []), ("bacaan.json", {}), ("angka.json", [])):
        if not (f / nama).exists():
            (f / nama).write_text(json.dumps(isi, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if not (f / "pustaka.md").exists():
        (f / "pustaka.md").write_text("# Catatan pencarian\n\n| Tanggal | Basis data | Kata kunci | Rentang | Hasil |\n|---|---|---|---|---|\n", encoding="utf-8")


def langkah(folder):
    from cek import periksa
    p, b = baca(folder, "paper.json", {}), bagian(folder)
    ok = p.get("disetujui", {})
    if not p.get("pertanyaan") or not p.get("kontribusi"): return "Isi pertanyaan dan kontribusi (playbooks/mulai.md)"
    if not p.get("klaim"): return "Tulis klaim beserta bukti dan batasnya (playbooks/mulai.md)"
    if not ok.get("klaim"): return "Minta persetujuan pengguna atas klaim"
    if not baca(folder, "sumber.json", []): return "Cari dan baca pustaka (playbooks/pustaka.md)"
    if not ok.get("kerangka"): return "Susun kerangka dan minta persetujuan pengguna"
    kurang = [w for w in p.get("bagian_wajib", []) if not any(w.lower() in n.lower() and kata(t) for n, t in b.items())]
    if kurang: return "Tulis bagian: " + ", ".join(kurang)
    if any(t == "ERROR" for t, _, _ in periksa(folder, final=True)): return "Bereskan ERROR dari cek.py --final"
    return "Reviu (playbooks/reviu.md), lalu kirim (playbooks/kirim.md)"


def status(folder):
    from cek import periksa
    p, b = baca(folder, "paper.json", {}), bagian(folder)
    bacaan = baca(folder, "bacaan.json", {})
    print(f"{p.get('judul') or '(belum berjudul)'} | {p.get('tujuan') or 'tujuan belum ada'}")
    for n, t in b.items(): print(f"  {n}: {kata(t)} kata, {t.count('[KONFIRMASI') + t.count('[PENDING')} KONFIRMASI")
    print(f"Total {sum(map(kata, b.values()))} dari {p.get('batas_kata', '?')} kata")
    tingkat = [v.get("dibaca", "belum") for v in bacaan.values()]
    print(f"Sumber {len(baca(folder, 'sumber.json', []))}: " + ", ".join(f"{tingkat.count(x)} {x}" for x in ("penuh", "abstrak", "belum")))
    print("Disetujui: " + ", ".join(f"{k} {'ya' if v else 'belum'}" for k, v in p.get("disetujui", {}).items()))
    h = periksa(folder)
    print(f"Pemeriksaan: {sum(t == 'ERROR' for t, _, _ in h)} ERROR, {sum(t == 'WARN' for t, _, _ in h)} WARN")
    print("Berikutnya: " + langkah(folder))


def rakit(folder):
    f, p = Path(folder).resolve(), baca(folder, "paper.json", {})
    berkas = [str(x) for x in sorted((f / "bagian").glob("*.md"))]
    if not berkas: sys.exit("bagian/ masih kosong")
    (f / "hasil").mkdir(exist_ok=True)
    keluar = f / "hasil/paper.docx"
    cmd = ["pandoc", "--file-scope", "--citeproc", f"--bibliography={f / 'sumber.json'}", f"--resource-path={f}",
           "-M", f"title={p.get('judul', '')}", "-M", f"lang={p.get('bahasa', 'id')}",
           "-M", "reference-section-title=" + ("References" if p.get("bahasa") == "en" else "Daftar Pustaka")]
    for a in p.get("penulis", []): cmd += ["-M", f"author={a}"]
    if (f / "gaya.csl").exists(): cmd.append(f"--csl={f / 'gaya.csl'}")
    try:
        r = subprocess.run(cmd + berkas + ["-o", str(keluar)], capture_output=True, text=True)
    except FileNotFoundError:
        sys.exit("pandoc belum terpasang")
    if r.stderr: print(r.stderr.strip())
    if r.returncode: sys.exit(r.returncode)
    print(keluar)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("mulai", "status", "rakit"): sys.exit(__doc__)
    if sys.argv[1] != "mulai" and not (Path(sys.argv[2]) / "paper.json").exists(): sys.exit("paper.json tidak ada; jalankan paper.py mulai")
    {"mulai": mulai, "status": status, "rakit": rakit}[sys.argv[1]](sys.argv[2])
