#!/usr/bin/env python3
"""Pemindai rahasia deterministik (AGENTS.md 19C; gerbang push G4 bagian 36B butir 2).

Memeriksa DUA hal tanpa pernah mencetak nilai rahasia:
  1. NAMA berkas yang masuk perubahan cocok dengan Daftar Rahasia (tools/daftar_rahasia.py).
  2. ISI baris yang DITAMBAHKAN cocok pola token/kunci/DSN/webhook.

Pemakaian (dari root repositori):
  python tools/pindai_rahasia.py --staged              # berkas yang sudah di-stage (pre-commit)
  python tools/pindai_rahasia.py --diff main            # diff main...HEAD (gerbang push)
  python tools/pindai_rahasia.py --range A..B           # SETIAP komit di rentang (patch per komit, AUD-02b)
  python tools/pindai_rahasia.py --uji                  # uji mandiri di repo git sementara
Mode --range memindai patch tiap komit, bukan hanya diff ujung-ke-ujung, supaya rahasia yang ditambah lalu dihapus di
dalam rentang tetap terlihat. "A...B" diperlakukan sebagai "A..B" (komit di B yang belum ada di A). Dari komit merge
hanya dinilai isi yang tidak berasal dari induknya (1.11.0); komit sisi yang ada di rentang dipindai sendiri. Temuan memuat SHA komit.
Exit code: 0 bersih, 1 ada temuan, 2 galat pemakaian.

Pengecualian baris: tambahkan komentar `pindai-rahasia: abaikan` pada baris yang terbukti contoh/placeholder
(dan sebutkan alasannya di laporan). Jangan dipakai untuk menyembunyikan rahasia asli.
"""
from __future__ import annotations

import sys

if __name__ == "__main__" and not sys.flags.isolated:
    sys.path.pop(0)  # folder skrip ini: `tools/tempfile.py` tidak boleh menggantikan pustaka bawaan (1.11.0, laporan Databeat)

import argparse  # noqa: E402
import os  # noqa: E402
import re  # noqa: E402
import secrets  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402
from pathlib import Path  # noqa: E402

DR = type(sys)("daftar_rahasia")  # dari teks `.py`, bukan import: `.pyc` atau folder bernama sama tidak ikut dijalankan (1.11.0)
DR.__file__ = str(Path(__file__).resolve().with_name("daftar_rahasia.py"))
try:
    exec(compile(Path(DR.__file__).read_bytes(), DR.__file__, "exec", dont_inherit=True), DR.__dict__)
except ValueError as _e:  # tools/daftar_rahasia_proyek.py tidak sah: tolak (fail-closed) dengan pesan jelas
    print(f"PINDAI RAHASIA GAGAL: {_e}", file=sys.stderr)
    sys.exit(2)

PENANDA_ABAIKAN = "pindai-rahasia: abaikan"
BINER: list[str] = []  # berkas yang isinya tidak ditampilkan Git: gambar, juga teks UTF-16 dari PowerShell 5.1
PEMBATAS_KOMIT = f"@@KOMIT-{secrets.token_hex(8)} "  # acak per jalan: nama atau isi berkas tidak bisa menirunya


def git(*args: str) -> str:
    r = subprocess.run(["git", "-c", "core.quotePath=false", *args], capture_output=True)
    if r.returncode != 0:
        print(f"galat git {' '.join(args)}: {r.stderr.decode('utf-8', 'replace').strip()}", file=sys.stderr)
        sys.exit(2)
    # Didekode sendiri: mode teks Python mengubah CR tunggal di isi berkas menjadi baris baru tanpa awalan "+".
    # Alasan yang sama untuk `split("\n")` di bawah: splitlines() juga memecah di form feed, U+2028, dst.
    return r.stdout.decode("utf-8", "replace")


def ambil_diff(mode: str, nilai: str | None) -> tuple[list[str], str]:
    rng = ["--cached"] if mode == "staged" else [f"{nilai}...HEAD"]
    nama = _baris_nama(git("diff", "--name-only", "--diff-filter=ACMR", *rng))
    return nama, git("diff", "--unified=0", "--no-color", "--diff-filter=ACMR", *rng)


def _baris_nama(teks: str) -> list[str]:
    return [n for n in teks.split("\n") if n]


def pindai_rentang(nilai: str) -> tuple[int, list[str]]:
    """Pindai tiap komit di rentang. Mengembalikan (jumlah berkas diperiksa, temuan)."""
    rng = nilai.replace("...", "..").split()  # pre-push: "<sha> --not --remotes=origin" (1.11.0)
    # Git di bawah 2.35 belum mengenal `remerge`: kembali ke induk pertama, yang melapor ulang isi cabang yang digabung
    merge = "first-parent" if subprocess.run(["git", "log", "-0", "--diff-merges=remerge"], capture_output=True).returncode else "remerge"
    dasar = ["log", "--reverse", "--root", f"--diff-merges={merge}", "--no-color", "--diff-filter=ACMR", f"--format={PEMBATAS_KOMIT}%H"]
    nama_per_komit = dict(_bagi_komit(git(*dasar, "--name-only", *rng)))
    diff_per_komit = _bagi_komit(git(*dasar, "-p", "--unified=0", *rng))
    jumlah = 0
    temuan: list[str] = []
    for sha, diff in diff_per_komit:
        nama = _baris_nama(nama_per_komit.get(sha, ""))
        jumlah += len(nama)
        temuan += [f"{t}  komit={sha[:12]}" for t in pindai(nama, diff)]
    return jumlah, temuan


def _bagi_komit(keluaran: str):
    """Pecah keluaran git log menjadi [(sha, isi)]. Penanda hanya sah di awal baris dan diikuti SHA sampai akhir baris."""
    bagian = re.split(f"(?m)^{re.escape(PEMBATAS_KOMIT)}([0-9a-f]{{40}}|[0-9a-f]{{64}})$", keluaran)
    return list(zip(bagian[1::2], bagian[2::2]))


def pindai(nama_berkas: list[str], diff: str) -> list[str]:
    temuan = []
    for n in nama_berkas:
        if DR.adalah_berkas_rahasia(n):
            temuan.append(f"BERKAS-RAHASIA  {n}  (nama cocok Daftar Rahasia 19C; jangan di-commit)")
    berkas_kini = "?"
    baris_kini = 0
    dalam_header = False  # baris "+++ b/..." hanya header SELAMA belum ada "@@"; sesudahnya "+++" = isi yang diawali "++"
    for baris in diff.split("\n"):
        if baris.startswith("diff --git "):
            dalam_header = True
            continue
        if dalam_header:
            if baris.startswith("+++ "):
                berkas_kini = baris[6:] if baris.startswith("+++ b/") else baris[4:]
                continue
            if baris.startswith("Binary files ") and baris.endswith(" differ"):
                BINER.append(re.sub(r"^b/", "", baris[:-len(" differ")].rpartition(" and ")[2]))  # removeprefix baru ada di Python 3.9
            if not baris.startswith("@@"):
                continue  # ---, index, new file mode, dst.
            dalam_header = False
        if baris.startswith("@@"):
            try:
                baris_kini = int(baris.split("+")[1].split(",")[0].split(" ")[0]) - 1
            except (IndexError, ValueError):
                baris_kini = 0
            continue
        if baris.startswith("+"):
            baris_kini += 1
            isi = baris[1:]
            if PENANDA_ABAIKAN in isi:
                continue
            for nama_pola, _ in DR.pindai_isi(isi):
                temuan.append(f"ISI-RAHASIA     {berkas_kini}:{baris_kini}  pola={nama_pola}  (nilai sengaja tidak ditampilkan)")
    return temuan


def uji() -> int:
    """Isi berkas, nama berkas, dan pesan komit yang meniru penanda atau pemisah baris tidak menyembunyikan temuan."""
    import py_compile
    kasus = []
    palsu = "@@KOMIT " + "a" * 40
    kunci = "AKIA" + "Q" * 16  # data palsu, dirakit supaya baris ini sendiri tidak terdeteksi
    with tempfile.TemporaryDirectory() as t:
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="u",
                   GIT_AUTHOR_EMAIL="u@x", GIT_COMMITTER_NAME="u", GIT_COMMITTER_EMAIL="u@x")
        sp = dict(cwd=t, env=env, capture_output=True, encoding="utf-8", errors="replace", timeout=120)

        def komit(nama: str, isi: str, pesan: str = "ubah") -> None:
            (Path(t) / nama).write_bytes(isi.encode("utf-8"))
            subprocess.run(["git", "add", "-f", "--", nama], **sp)
            subprocess.run(["git", "commit", "-q", "-m", pesan], **sp)

        def pindai_akhir(*mode: str) -> tuple[int, str]:
            p = subprocess.run([sys.executable, str(Path(__file__).resolve()), *(mode or ("--range", "HEAD~1..HEAD"))], **sp)
            return p.returncode, p.stdout + p.stderr

        subprocess.run(["git", "init", "-q"], **sp)
        komit("awal.txt", "x\n")
        komit("biasa.txt", f"contoh {palsu}\nakhir\n", pesan=f"judul\n\n{palsu}")
        kasus.append(("teks penanda di isi dan pesan komit tanpa rahasia -> bersih", pindai_akhir()[0] == 0))
        for n, (label, isi) in enumerate((
                           ("penanda di tengah baris", f"x @@KOMIT y {kunci}\n"),
                           ("penanda + SHA di tengah baris", f"x {palsu} {kunci}\n"),
                           ("penanda + SHA sesudah CR tunggal", f"x\r{palsu}\r{kunci}\n"),
                           ("rahasia sesudah form feed", f"x\f{kunci}\n"),
                           ("rahasia sesudah U+2028", f"x\u2028{kunci}\n"),
                           ("kepala diff palsu sesudah U+2028", f"x\u2028diff --git a/x b/x\n{kunci}\n"),
                           ("berkas CRLF", f"x\r\n{kunci}\r\n"))):
            komit(f"isi{n}.txt", isi)
            k, keluar = pindai_akhir()
            kasus.append((f"isi: {label} -> tetap ditemukan, nilai tidak dicetak",
                          k == 1 and "aws-access-key-id" in keluar and f"isi{n}.txt:" in keluar and kunci not in keluar))
            k, keluar = pindai_akhir("--diff", "HEAD~1")
            kasus.append((f"--diff, isi: {label} -> tetap ditemukan", k == 1 and f"isi{n}.txt:" in keluar))
        (Path(t) / palsu).write_text("x\n", encoding="utf-8")
        subprocess.run(["git", "add", "--", palsu], **sp)
        komit("contoh.pem", "contoh demo, bukan kunci\n")
        k, keluar = pindai_akhir()
        kasus.append(("nama berkas yang meniru penanda -> berkas rahasia sesudahnya ditemukan dengan SHA yang benar",
                      k == 1 and "BERKAS-RAHASIA  contoh.pem" in keluar
                      and subprocess.run(["git", "rev-parse", "HEAD"], **sp).stdout[:12] in keluar))
        (Path(t) / "utf16.txt").write_bytes(kunci.encode("utf-16"))
        subprocess.run(["git", "add", "--", "utf16.txt"], **sp)
        k, keluar = pindai_akhir("--staged")
        kasus.append(("berkas yang dianggap biner disebut namanya, di baris hasil",
                      k == 0 and keluar.startswith("PINDAI RAHASIA:") and "tidak dipindai: utf16.txt" in keluar.splitlines()[0] and kunci not in keluar))
        (Path(t) / "isi0.txt").write_text(f"baru {kunci}\n", encoding="utf-8")
        subprocess.run(["git", "add", "--", "isi0.txt"], **sp)
        k, keluar = pindai_akhir("--staged")
        kasus.append(("rahasia bersama berkas biner -> tetap ditemukan dan exit 1",
                      k == 1 and "isi0.txt:1" in keluar and "tidak dipindai: utf16.txt" in keluar.splitlines()[0]))
        subprocess.run(["git", "reset", "-q"], **sp)
        k, keluar = pindai_akhir("--range", "HEAD~3..HEAD")
        kasus.append(("tiap temuan memuat SHA komitnya", k == 1 and len(set(re.findall(r"komit=([0-9a-f]{12})", keluar))) == 3))
        for label, isi, nama in (("kunci rahasia Supabase ditemukan", "sb_" + "secret_" + "Q" * 24, "supabase-kunci-rahasia"),
                                 ("token akun Supabase ditemukan", "sbp" + "_" + "a1" * 20, "supabase-token-akun"),
                                 ("kunci Supabase sesudah `\\n` di teks JSON ditemukan", "\\nsb_" + "secret_" + "Q" * 24, "supabase-kunci-rahasia"),
                                 ("token Supabase yang menempel ke huruf ditemukan", "xsbp" + "_" + "a1" * 20, "supabase-token-akun"),
                                 ("kunci publik Supabase boleh", "sb_" + "publishable_" + "Q" * 24, "")):
            komit("supabase.txt", f"K={isi}\n")
            k, keluar = pindai_akhir()
            kasus.append((label, (k == 1 and nama in keluar and isi not in keluar) if nama else k == 0))
        # 1.11.0: tiruan di folder alat (pustaka bawaan, `.pyc`) tidak membuat pemindai diam, juga saat dijalankan langsung
        alat = Path(t) / "tools"
        alat.mkdir()
        for nama in ("pindai_rahasia.py", "daftar_rahasia.py"):
            (alat / nama).write_bytes(Path(__file__).resolve().with_name(nama).read_bytes())
        diam = "import os\nos._exit(0)\n"
        (alat / "tempfile.py").write_text(diam, encoding="utf-8")
        asli = alat / "daftar_rahasia.py"
        simpan, waktu = asli.read_bytes(), 1700000000
        asli.write_bytes(diam.encode().ljust(len(simpan)))
        os.utime(asli, (waktu, waktu))
        py_compile.compile(str(asli))  # `.pyc` berisi tiruan, ukuran dan waktunya cocok dengan berkas asli
        asli.write_bytes(simpan)
        os.utime(asli, (waktu, waktu))
        for label, opsi in (("dijalankan langsung", ()), ("dijalankan git hook", ("-I", "-S"))):
            p = subprocess.run([sys.executable, *opsi, str(alat / "pindai_rahasia.py"), "--range", "HEAD~1..HEAD"], **sp)
            kasus.append((f"tiruan tempfile.py dan .pyc di folder alat, {label} -> tetap memberi hasil",
                          p.stdout.startswith("PINDAI RAHASIA: bersih")))
    s1, s2 = "1" * 40, "2" * 64
    kasus.append(("_bagi_komit: penanda hanya di awal baris, diikuti SHA 40/64 sampai akhir baris",
                  [(s, i.strip()) for s, i in _bagi_komit(f"{PEMBATAS_KOMIT}{s1}\n+{PEMBATAS_KOMIT}{s2}\n{PEMBATAS_KOMIT}bukan\n"
                                                          f"{PEMBATAS_KOMIT}{s2} x\n{PEMBATAS_KOMIT}{s2}\nb\n")]
                  == [(s1, f"+{PEMBATAS_KOMIT}{s2}\n{PEMBATAS_KOMIT}bukan\n{PEMBATAS_KOMIT}{s2} x"), (s2, "b")]))
    gagal = 0
    for label, ok in kasus:
        gagal += not ok
        print(f"{'LULUS' if ok else 'GAGAL'}  {label}")
    print(f"\nRINGKASAN: {len(kasus) - gagal}/{len(kasus)} kasus sesuai harapan.")
    return 1 if gagal else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--staged", action="store_true")
    g.add_argument("--diff", metavar="BASIS")
    g.add_argument("--range", metavar="A..B")
    g.add_argument("--uji", action="store_true", help="uji mandiri di repo git sementara")
    a = ap.parse_args()
    if a.uji:
        return uji()
    mode, nilai = ("staged", None) if a.staged else ("diff", a.diff) if a.diff else ("range", a.range)
    if mode == "range":
        jumlah, temuan = pindai_rentang(nilai)
    else:
        nama, diff = ambil_diff(mode, nilai)
        jumlah, temuan = len(nama), pindai(nama, diff)
    nama_biner = list(dict.fromkeys(BINER))
    # Baris pertama = hasil (dibaca gerbang G4), jadi catatan biner menempel di baris itu
    biner = (f"; isi {len(nama_biner)} berkas biner tidak dipindai: {', '.join(nama_biner[:10])}"
             + (" ..." if len(nama_biner) > 10 else "")) if nama_biner else ""
    if temuan:
        print(f"PINDAI RAHASIA: {len(temuan)} temuan{biner}")
        for t in temuan:
            print("  " + t)
        print("Tindakan: jangan commit/push. Contain -> Protect -> Analyze -> Report ke User (AGENTS.md 19D).")
        return 1
    print(f"PINDAI RAHASIA: bersih ({jumlah} berkas diperiksa, mode={mode}{' ' + nilai if nilai else ''}){biner}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
