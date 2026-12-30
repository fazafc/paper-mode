#!/usr/bin/env python3
"""Tanam kesalahan di paper contoh dan pastikan pemeriksa menangkapnya. Tanpa jaringan."""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "scripts"))
from cek import periksa
from paper import JENIS, ganti_jenis, langkah, mulai
from sumber import nilai

B = {
    "01-abstrak": "# Abstrak\n\nWaktu tunggu turun 12,4% pada 48 peserta.\n",
    "02-pendahuluan": "# Pendahuluan\n\nAntrean memengaruhi kepuasan [@sari2020]. Sebanyak 73% orang mengeluh [@sari2020].\n",
    "03-metode": "# Metode\n\nKami mengukur waktu tunggu pada 48 peserta.\n",
    "04-hasil": "# Hasil\n\nTabel 12 menunjukkan waktu tunggu turun 12,4% pada 48 peserta. Data diambil pada 2025.\n",
    "05-pembahasan": "# Pembahasan\n\nHasil ini berlaku di satu lokasi.\n",
    "06-pernyataan": "# Pernyataan\n\nKonflik kepentingan: tidak ada. Ketersediaan data: atas permintaan. Penggunaan AI: penyuntingan bahasa.\n",
}


def buat(ganti=None, p=None, bacaan=None, angka=None):
    f = Path(tempfile.mkdtemp()) / "paper"; mulai(f)
    d = json.loads((f / "paper.json").read_text())
    d.update(judul="Uji", pertanyaan="Apakah turun?", kontribusi="Ukuran baru",
             klaim=[{"isi": "turun", "bukti": "data/a.csv", "batas": "satu lokasi"}], disetujui={"klaim": True, "kerangka": True})
    d.update(p or {})
    tulis = lambda n, x: (f / n).write_text(json.dumps(x))
    tulis("paper.json", d)
    tulis("sumber.json", [{"id": "sari2020", "type": "article-journal", "title": "Antrean", "author": [{"family": "Sari"}], "issued": {"date-parts": [[2020]]}}])
    tulis("bacaan.json", {"sari2020": bacaan or {"dibaca": "penuh", "temuan": "ada hubungan"}})
    tulis("angka.json", angka if angka is not None else [{"nilai": "12,4%", "asal": "data/a.csv"}, {"nilai": "48", "asal": "data/a.csv"}])
    (f / "data/a.csv").write_text("x\n1\n")
    for n, t in {**B, **(ganti or {})}.items():
        if t is not None: (f / f"bagian/{n}.md").write_text(t)
    return f


def plus(n, t): return {n: B[n] + "\n" + t + "\n"}


# nama, argumen buat(), tingkat, potongan pesan (None berarti harus bersih)
K = [
    ("bersih", {}, None, None),
    ("sitasi tidak terdaftar", {"ganti": plus("02-pendahuluan", "Lihat [@hantu2021].")}, "ERROR", "@hantu2021"),
    ("sitasi naratif tidak terdaftar", {"ganti": plus("02-pendahuluan", "Menurut @hantu2021, antre lama.")}, "ERROR", "@hantu2021"),
    ("email bukan sitasi", {"ganti": plus("06-pernyataan", "Kontak: a@contoh.id.")}, None, None),
    ("sumber belum dibaca", {"bacaan": {"dibaca": "belum"}}, "ERROR", "belum dibaca"),
    ("baru baca abstrak", {"bacaan": {"dibaca": "abstrak"}}, "WARN", "abstraknya"),
    ("angka hasil tanpa asal", {"ganti": plus("04-hasil", "Kepuasan naik 31%.")}, "ERROR", "31%"),
    ("angka negatif tanpa asal", {"ganti": plus("04-hasil", "Selisihnya -2,5 menit.")}, "ERROR", "-2,5"),
    ("berkas asal hilang", {"angka": [{"nilai": "12,4%", "asal": "data/x.csv"}, {"nilai": "48", "asal": "data/a.csv"}]}, "ERROR", "berkas asal"),
    ("angka abstrak beda dari isi", {"ganti": {"04-hasil": "# Hasil\n\nWaktu tunggu turun pada 48 peserta.\n"}}, "ERROR", "tidak ada di isi"),
    ("klaim tanpa bukti", {"p": {"klaim": [{"isi": "x", "batas": "y"}]}}, "ERROR", "tanpa bukti"),
    ("klaim belum disetujui", {"p": {"disetujui": {"kerangka": True}}}, "ERROR", "klaim belum disetujui"),
    ("konfirmasi terbuka", {"ganti": plus("03-metode", "[KONFIRMASI: nomor izin etik]")}, "ERROR", "KONFIRMASI"),
    ("bagian hilang", {"ganti": {"03-metode": None}}, "ERROR", "metode"),
    ("pernyataan hilang", {"ganti": {"06-pernyataan": None}}, "ERROR", "penggunaan AI"),
    ("kata terlalu kuat", {"ganti": plus("05-pembahasan", "Ini membuktikan teori kami.")}, "WARN", "membuktikan"),
    ("signifikan tanpa uji", {"ganti": plus("05-pembahasan", "Penurunannya signifikan.")}, "WARN", "tanpa uji"),
    ("signifikan dengan uji", {"ganti": plus("05-pembahasan", "Penurunannya signifikan (p < 0,05).")}, None, None),
    ("aturan pengguna", {"p": {"aturan": [{"pola": r"\bobyek\b", "ganti": "Pakai objek."}]}, "ganti": plus("05-pembahasan", "Obyek kami.")}, "ERROR", "Pakai objek"),
    ("abstrak kepanjangan", {"p": {"batas_abstrak": 3}}, "ERROR", "batas 3"),
    ("naskah kepanjangan", {"p": {"batas_kata": 10}}, "ERROR", "batas 10"),
]
gagal = 0
def lapor(nama, ok, x=""):
    global gagal; gagal += not ok; print("OK   " if ok else "GAGAL", nama, "" if ok else x)

for nama, arg, tingkat, harap in K:
    h = periksa(buat(**arg), final=True)
    lapor(nama, not h if harap is None else any(t == tingkat and harap in m for t, _, m in h), h)

s = {"title": "Deep learning"}
lapor("DOI tidak dikenal", nilai(s, None)[0][0] == "ERROR")
lapor("judul cocok", nilai(s, {"title": ["Deep Learning"]}) == [])
lapor("judul beda", "judul beda" in nilai(s, {"title": ["Soil chemistry of rice"]})[0][1])
ditarik = nilai(s, {"title": ["RETRACTED: Deep learning"], "updated-by": [{"type": "retraction"}]})
lapor("artikel ditarik", [x[1] for x in ditarik] == ["artikel ini sudah ditarik"], ditarik)
lapor("artikel dikoreksi", nilai(s, {"title": ["Deep learning"], "updated-by": [{"type": "correction"}]})[0][0] == "WARN")

import prisma
C = "basis,tanggal,kueri,filter,jumlah,berkas\nScopus,2026-01-02,SME,,3,data/a.csv\n"
SK = ",".join(prisma.SARING) + "\n"
R1, R2, R3 = "1,10.1/A,A,Scopus,,Ani,ya,Budi,ya,ya,dapat,ya,ya,ya,\n", "2,10.1/B,B,Scopus,,Ani,ya,Budi,tidak,ya,dapat,tidak,tidak,tidak,bukan UMKM\n", "3,10.1/a,A,Scopus,1,,,,,,,,,,\n"
def slr(skrining=SK + R1 + R2 + R3, cari=C):
    f = buat(p={"jenis": "slr"}); (f / "pencarian.csv").write_text(cari); (f / "skrining.csv").write_text(skrining); return f
h, alur = prisma.periksa(slr())
lapor("SLR bersih dan alurnya benar", not h and list(alur.values()) == [3, 1, 2, 0, 2, 0, 2, 1, 1], (h, alur))
for nama, arg, harap in [
    ("SLR tanpa pencarian", {"cari": C.splitlines()[0]}, "alur PRISMA = NA"),
    ("SLR jumlah beda dari log", {"skrining": SK + R1 + R2}, "log pencarian 3"),
    ("SLR ekspor hilang", {"cari": C.replace("a.csv", "z.csv")}, "tidak ada"),
    ("SLR duplikat DOI tak ditandai", {"skrining": SK + R1 + R2 + R1.replace("1,10.1/A", "3,https://doi.org/10.1/a", 1)}, "tanpa ditandai"),
    ("SLR AI jadi penilai", {"skrining": SK + R1.replace("Budi", "Claude Opus") + R2 + R3}, "AI tidak dihitung"),
    ("SLR satu penilai", {"skrining": SK + R1.replace("Budi", "Ani") + R2 + R3}, "dua penilai"),
    ("SLR keluar tanpa alasan", {"skrining": SK + R1 + R2.replace("bukan UMKM", "") + R3}, "tanpa alasan"),
    ("SLR belum selesai", {"skrining": SK + R1 + "2,10.1/B,B,Scopus,,,,,,,,,,,\n" + R3}, "belum selesai")]:
    h = periksa(slr(**arg), final=True); lapor(nama, any(t == "ERROR" and harap in m for t, _, m in h), h)
lapor("penanda PENDING", any("PENDING" in m for _, _, m in periksa(buat(ganti=plus("03-metode", "[PENDING: 77 studi]")))))

TR = "P3: Saya takut salah, jadi saya tunda dulu. Besoknya lupa.\n"
KOSONG = {n: None for n in B}
def susun(jenis, temuan="Pemilik menunda.", klaim=None):
    """Naskah lengkap untuk satu jenis, dari susunan bawaannya."""
    j = JENIS[jenis]
    g = {f"{i:02d}-{w}": f"# {w}\n\nIsi bagian.\n" for i, w in enumerate(j["bagian_wajib"], 10)}
    g["20-pernyataan"] = "Pendahuluan memakai [@sari2020]. " + ". ".join(j["pernyataan_wajib"])
    for n in g:
        if "temuan" in n: g[n] = f"# Temuan\n\n{temuan}\n"
    f = buat(ganti={**KOSONG, **g}, p={"jenis": jenis, **j, "klaim": klaim or [{"isi": "a", "bukti": "b", "batas": "c", "tandingan": "d"}]})
    (f / "data/transkrip").mkdir(); (f / "data/transkrip/p3.txt").write_text(TR)
    return f
for j in JENIS:
    if j != "slr": h = periksa(susun(j), final=True); lapor(f"jenis {j} bersih", not h, h)
for nama, q, ok in [("kutipan persis", '> "Saya takut salah, jadi saya tunda dulu." (P3)', True),
                    ("kutipan dipotong", '> "Saya takut salah [...] Besoknya lupa." (P3)', True),
                    ("kutipan dua baris", '> "Saya takut salah,\n> jadi saya tunda dulu." (P3)', True),
                    ("kutipan dikarang", '> "Saya sangat senang memakai aplikasi." (P3)', False),
                    ("kutipan penggalan kata", '> "aya takut salah" (P3)', False),
                    ("kutipan dari pustaka", '> "Antrean itu mahal" [@sari2020]', True)]:
    h = periksa(susun("kualitatif", q), final=True); lapor(nama, (not h) if ok else any("data/transkrip" in m for _, _, m in h), h)
lapor("angka di temuan tanpa asal", any("31%" in m for _, _, m in periksa(susun("studi-kasus", "Naik 31%."))))
for j in ("studi-kasus", "konseptual"): lapor(f"{j} tanpa tandingan", any("tandingan" in m for _, _, m in periksa(susun(j, klaim=[{"isi": "a", "bukti": "b", "batas": "c"}]))))
lapor("jenis tidak dikenal", any("tidak dikenal" in m for _, _, m in periksa(buat(p={"jenis": "esai"}))))
import contextlib, io
f = Path(tempfile.mkdtemp()) / "j"; mulai(f, "konseptual"); d = json.loads((f / "paper.json").read_text())
lapor("mulai dengan jenis", "argumen" in d["bagian_wajib"] and d["jenis"] == "konseptual")
d["batas_kata"] = 4321; (f / "paper.json").write_text(json.dumps(d))
with contextlib.redirect_stdout(io.StringIO()): ganti_jenis(f, "kualitatif")
d = json.loads((f / "paper.json").read_text())
lapor("ganti jenis menjaga pilihan pengguna", d["batas_kata"] == 4321 and "temuan" in d["bagian_wajib"], d)

import sumber, urllib.error
from unittest import mock
batas = urllib.error.HTTPError("", 429, "", {}, None)
with mock.patch.object(sumber.time, "sleep"), mock.patch.object(sumber.urllib.request, "urlopen", side_effect=[batas, batas, io.BytesIO(b'{"message": {"title": ["A"]}}')]):
    lapor("Crossref 429 dicoba lagi", sumber.ambil("10.1/a") == {"title": ["A"]})
f = Path(tempfile.mkdtemp()) / "p"; mulai(f)
lapor("langkah pertama", "pertanyaan" in langkah(f), langkah(f))
(f / "paper.json").write_text('{"judul": "Jangan hilang"}'); mulai(f)
lapor("mulai tidak menimpa", "Jangan hilang" in (f / "paper.json").read_text())
lapor("langkah terakhir", "Reviu" in langkah(buat()))
import jejak
def jj(*langkah):
    f = buat()
    with contextlib.redirect_stdout(io.StringIO()):
        for n, *x in langkah: getattr(jejak, n)(f, *x)
    return f
RC, AN = ("catat", "rencana", "uji t", "dua kelompok", "", "belum"), ("catat", "analisis", "uji t", "sesuai rencana", "data/a.csv", "p = 0,40")
h = periksa(jj(RC, AN, ("lapor", "2", "bagian/04-hasil.md")), final=True); lapor("jejak bersih", not h, h)
for nama, l, t, harap in [("analisis tidak dilaporkan", (RC, AN), "ERROR", "belum dilaporkan"), ("analisis dibuang dengan alasan", (RC, AN, ("lapor", "2", "tidak: datanya ternyata salah")), "WARN", "Keterbatasan"),
                          ("analisis tanpa rencana", (AN, ("lapor", "1", "bagian/04-hasil.md")), "WARN", "eksploratif")]:
    h = periksa(jj(*l), final=True); lapor(nama, any(a == t and harap in m for a, _, m in h), h)
for nama, ubah in [("jejak diedit", lambda t: t.replace("0,40", "0,04")), ("jejak dihapus di tengah", lambda t: "".join(b for i, b in enumerate(t.splitlines(True)) if i != 1))]:
    f = jj(RC, AN, ("lapor", "2", "bagian/04-hasil.md")); p = f / "jejak.tsv"; p.write_text(ubah(p.read_text())); h = periksa(f, final=True); lapor(nama, any("diubah" in m for _, _, m in h), h)
for nama, l in [("bukti analisis tidak ada", ("catat", "analisis", "x", "y", "data/z.csv", "w")), ("bukti di luar folder", ("catat", "analisis", "x", "y", "../../../../../etc/hosts", "w")), ("alasan kosong", (*AN[:3], " ", *AN[4:]))]:
    try: jj(l); ok = False
    except SystemExit: ok = True
    lapor(nama, ok)
if shutil.which("pandoc"):
    f = buat(); r = subprocess.run([sys.executable, R / "scripts/paper.py", "rakit", f], capture_output=True, text=True)
    t = subprocess.run(["pandoc", f / "hasil/paper.docx", "-t", "plain"], capture_output=True, text=True).stdout
    lapor("rakit docx dengan pustaka", r.returncode == 0 and "Daftar Pustaka" in t and "Sari 2020" in t, r.stderr + t)
else: print("LEWAT rakit: pandoc tidak ada")
print(f"{'GAGAL' if gagal else 'LOLOS'}: {gagal} kasus gagal"); sys.exit(bool(gagal))
