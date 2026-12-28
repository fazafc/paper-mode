#!/usr/bin/env python3
"""Ingatan paper: mulai, status, rakit.

paper.py mulai <folder> [jenis]   buat folder paper; berkas yang sudah ada tidak ditimpa
paper.py jenis <folder> <jenis>   ganti jenis; daftar yang diubah pengguna tidak ditimpa
paper.py status <folder>   posisi sekarang dan langkah berikutnya
paper.py rakit <folder>    gabungkan bagian/ menjadi hasil/paper.docx (butuh pandoc)

Jenis: empiris, kualitatif, studi-kasus, konseptual, slr, skripsi. Lihat playbooks/jenis.md.
"""
import json, re, subprocess, sys
from pathlib import Path

UMUM = ["konflik kepentingan", "ketersediaan data", "penggunaan AI"]
JENIS = {
    "empiris": {"bagian_wajib": ["abstrak", "pendahuluan", "metode", "hasil", "pembahasan"], "pernyataan_wajib": UMUM, "batas_kata": 6000},
    "kualitatif": {"bagian_wajib": ["abstrak", "pendahuluan", "metode", "temuan", "pembahasan"], "pernyataan_wajib": UMUM + ["izin etik"], "batas_kata": 8000},
    "studi-kasus": {"bagian_wajib": ["abstrak", "pendahuluan", "metode", "kasus", "temuan", "pembahasan"], "pernyataan_wajib": UMUM + ["izin organisasi"], "batas_kata": 8000},
    "konseptual": {"bagian_wajib": ["abstrak", "pendahuluan", "landasan", "argumen", "implikasi"], "pernyataan_wajib": ["konflik kepentingan", "penggunaan AI"], "batas_kata": 8000},
    "slr": {"bagian_wajib": ["abstrak", "pendahuluan", "metode", "hasil", "pembahasan"], "pernyataan_wajib": UMUM, "batas_kata": 8000},
    "skripsi": {"bagian_wajib": ["abstrak", "pendahuluan", "tinjauan", "metode", "hasil", "kesimpulan"], "pernyataan_wajib": ["penggunaan AI"], "batas_kata": 20000},
}

AWAL = {
    "judul": "", "penulis": [], "bahasa": "id", "jenis": "empiris", "tujuan": "",
    "pertanyaan": "", "kontribusi": "", "klaim": [],
    "disetujui": {"klaim": False, "kerangka": False},
    "batas_abstrak": 250, **JENIS["empiris"],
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


def ganti_jenis(folder, jenis):
    """Terapkan susunan bawaan jenis itu, kecuali pada kunci yang sudah diubah pengguna."""
    p = baca(folder, "paper.json", {})
    lama = JENIS.get(p.get("jenis"), {})
    for k, v in JENIS[jenis].items():
        if k not in p or p[k] == lama.get(k): p[k] = v
        elif p[k] != v: print(f"{k} dipertahankan karena sudah diubah: {p[k]}")
    p["jenis"] = jenis
    (Path(folder) / "paper.json").write_text(json.dumps(p, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def mulai(folder, jenis=None):
    f = Path(folder)
    baru = not (f / "paper.json").exists()
    if jenis and not baru: sys.exit("paper.json sudah ada; pakai paper.py jenis")
    for d in ("bagian", "data", "hasil"): (f / d).mkdir(parents=True, exist_ok=True)
    for nama, isi in (("paper.json", AWAL), ("sumber.json", []), ("bacaan.json", {}), ("angka.json", [])):
        if not (f / nama).exists():
            (f / nama).write_text(json.dumps(isi, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if jenis: ganti_jenis(f, jenis)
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
    print(f"{p.get('judul') or '(belum berjudul)'} | {p.get('jenis')} | {p.get('tujuan') or 'tujuan belum ada'}")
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
    a = sys.argv[1:]
    fungsi = {("mulai", 2): mulai, ("mulai", 3): mulai, ("jenis", 3): ganti_jenis, ("status", 2): status, ("rakit", 2): rakit}.get((a[0] if a else "", len(a)))
    if not fungsi or len(a) == 3 and a[2] not in JENIS: sys.exit(__doc__)
    if a[0] != "mulai" and not (Path(a[1]) / "paper.json").exists(): sys.exit("paper.json tidak ada; jalankan paper.py mulai")
    fungsi(*a[1:])
