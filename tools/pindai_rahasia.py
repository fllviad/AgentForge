#!/usr/bin/env python3
"""Pemindai rahasia deterministik (AGENTS.md 19C; gerbang push G4 bagian 36B butir 2).

Memeriksa DUA hal tanpa pernah mencetak nilai rahasia:
  1. NAMA berkas yang masuk perubahan cocok dengan Daftar Rahasia (tools/daftar_rahasia.py).
  2. ISI baris yang DITAMBAHKAN cocok pola token/kunci/DSN/webhook.

Pemakaian (dari root repositori):
  python tools/pindai_rahasia.py --staged              # berkas yang sudah di-stage (pre-commit)
  python tools/pindai_rahasia.py --diff main            # diff main...HEAD (gerbang push)
  python tools/pindai_rahasia.py --range A..B           # SETIAP komit di rentang (patch per komit, AUD-02b)
Mode --range memindai patch tiap komit, bukan hanya diff ujung-ke-ujung, supaya rahasia yang ditambah lalu dihapus di
dalam rentang tetap terlihat. "A...B" diperlakukan sebagai "A..B" (komit di B yang belum ada di A). Komit merge dipindai
terhadap induk pertamanya (tidak ada isi yang lolos tanpa dipindai; sisinya mungkin terlapor dua kali). Temuan memuat SHA komit.
Exit code: 0 bersih, 1 ada temuan, 2 galat pemakaian.

Pengecualian baris: tambahkan komentar `pindai-rahasia: abaikan` pada baris yang terbukti contoh/placeholder
(dan sebutkan alasannya di laporan). Jangan dipakai untuk menyembunyikan rahasia asli.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import daftar_rahasia as DR  # noqa: E402
except ValueError as _e:  # tools/daftar_rahasia_proyek.py tidak sah: tolak (fail-closed) dengan pesan jelas
    print(f"PINDAI RAHASIA GAGAL: {_e}", file=sys.stderr)
    sys.exit(2)

PENANDA_ABAIKAN = "pindai-rahasia: abaikan"
PEMBATAS_KOMIT = "@@KOMIT "


def git(*args: str) -> str:
    r = subprocess.run(["git", "-c", "core.quotePath=false", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print(f"galat git {' '.join(args)}: {r.stderr.strip()}", file=sys.stderr)
        sys.exit(2)
    return r.stdout


def ambil_diff(mode: str, nilai: str | None) -> tuple[list[str], str]:
    if mode == "staged":
        nama = git("diff", "--cached", "--name-only", "--diff-filter=ACMR").splitlines()
        diff = git("diff", "--cached", "--unified=0", "--no-color", "--diff-filter=ACMR")
    elif mode == "diff":
        rng = f"{nilai}...HEAD"
        nama = git("diff", "--name-only", "--diff-filter=ACMR", rng).splitlines()
        diff = git("diff", "--unified=0", "--no-color", "--diff-filter=ACMR", rng)
    return nama, diff


def pindai_rentang(nilai: str) -> tuple[int, list[str]]:
    """Pindai tiap komit di rentang. Mengembalikan (jumlah berkas diperiksa, temuan)."""
    rng = nilai.replace("...", "..")
    dasar = ["log", "--reverse", "--root", "--diff-merges=first-parent", "--no-color", "--diff-filter=ACMR", f"--format={PEMBATAS_KOMIT}%H"]
    nama_per_komit = dict(_bagi_komit(git(*dasar, "--name-only", rng)))
    diff_per_komit = _bagi_komit(git(*dasar, "-p", "--unified=0", rng))
    jumlah = 0
    temuan: list[str] = []
    for sha, diff in diff_per_komit:
        nama = [n for n in nama_per_komit.get(sha, "").splitlines() if n.strip()]
        jumlah += len(nama)
        temuan += [f"{t}  komit={sha[:12]}" for t in pindai(nama, diff)]
    return jumlah, temuan


def _bagi_komit(keluaran: str):
    """Pecah keluaran git log menjadi [(sha, isi)]."""
    hasil: list[tuple[str, str]] = []
    for blok in keluaran.split(PEMBATAS_KOMIT)[1:]:
        sha, _, isi = blok.partition(chr(10))
        hasil.append((sha.strip(), isi))
    return hasil


def pindai(nama_berkas: list[str], diff: str) -> list[str]:
    temuan = []
    for n in nama_berkas:
        if DR.adalah_berkas_rahasia(n):
            temuan.append(f"BERKAS-RAHASIA  {n}  (nama cocok Daftar Rahasia 19C; jangan di-commit)")
    berkas_kini = "?"
    baris_kini = 0
    dalam_header = False  # baris "+++ b/..." hanya header SELAMA belum ada "@@"; sesudahnya "+++" = isi yang diawali "++"
    for baris in diff.splitlines():
        if baris.startswith("diff --git "):
            dalam_header = True
            continue
        if dalam_header:
            if baris.startswith("+++ "):
                berkas_kini = baris[6:] if baris.startswith("+++ b/") else baris[4:]
                continue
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


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--staged", action="store_true")
    g.add_argument("--diff", metavar="BASIS")
    g.add_argument("--range", metavar="A..B")
    a = ap.parse_args()
    mode, nilai = ("staged", None) if a.staged else ("diff", a.diff) if a.diff else ("range", a.range)
    if mode == "range":
        jumlah, temuan = pindai_rentang(nilai)
    else:
        nama, diff = ambil_diff(mode, nilai)
        jumlah, temuan = len(nama), pindai(nama, diff)
    if temuan:
        print(f"PINDAI RAHASIA: {len(temuan)} temuan")
        for t in temuan:
            print("  " + t)
        print("Tindakan: jangan commit/push. Contain -> Protect -> Analyze -> Report ke User (AGENTS.md 19D).")
        return 1
    print(f"PINDAI RAHASIA: bersih ({jumlah} berkas diperiksa, mode={mode}{' ' + nilai if nilai else ''})")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
