#!/usr/bin/env python3
"""Hitung CR (\\r) per byte pada berkas yang berubah (gerbang push G5; HANDOVER_PROTOCOL 1.2).

Alasan alat ini ada: `grep -c $'\\r'` lewat shell tidak andal (dapat mencocokkan semua baris).
Python membaca byte mentah, jadi hasilnya deterministik.

Pemakaian:
  python tools/cek_akhir_baris.py --diff main [--ref sprint/sprint-1]   # berkas berubah di main...<ref>, dibaca dari BLOB <ref>
  python tools/cek_akhir_baris.py --ref HEAD berkas1 berkas2            # berkas tertentu dari blob <ref>
  python tools/cek_akhir_baris.py berkas1                               # berkas tertentu dari working tree
Dengan --diff, isi dibaca dari blob yang akan di-push (bukan working tree), jadi hasilnya sama dengan
yang diterima remote.
Asumsi bawaan kit: `.gitattributes` = `* text=auto eol=lf`, jadi berkas teks harus 0 byte CR.
Berkas biner (mengandung byte NUL) dan berkas yang ditandai `-text`/`binary`/`eol=crlf` di
.gitattributes dilewati dan dicatat.
Exit code: 0 bersih, 1 ada berkas teks ber-CR, 2 galat.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def git(*args: str) -> str:
    # quotePath=false: nama berkas non-ASCII tidak dikutip (kalau dikutip, git show/check-attr salah sasaran)
    r = subprocess.run(
        ["git", "-c", "core.quotePath=false", *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r.returncode != 0:
        print(f"galat git {' '.join(args)}: {r.stderr.strip()}", file=sys.stderr)
        sys.exit(2)
    return r.stdout


def atribut(path: str) -> dict:
    out = git("check-attr", "text", "eol", "binary", "--", path)
    hasil = {}
    for baris in out.splitlines():
        parts = baris.split(": ")
        if len(parts) == 3:
            hasil[parts[1]] = parts[2]
    return hasil


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--diff", metavar="BASIS")
    ap.add_argument("--ref", default="", help="baca isi dari blob ref ini (bawaan dengan --diff: HEAD)")
    ap.add_argument("berkas", nargs="*")
    a = ap.parse_args()
    ref = a.ref or ("HEAD" if a.diff else "")
    if a.diff:
        daftar = git("diff", "--name-only", "--diff-filter=ACMR", f"{a.diff}...{ref}").splitlines()
    else:
        daftar = a.berkas
    if not daftar:
        print("AKHIR BARIS: tidak ada berkas untuk diperiksa.")
        return 0
    buruk, lewati = [], []
    for p in daftar:
        at = atribut(p)
        if at.get("binary") == "set" or at.get("text") == "unset" or at.get("eol") == "crlf":
            lewati.append(f"{p} (atribut: {at})")
            continue
        if ref:
            r = subprocess.run(["git", "show", f"{ref}:{p}"], capture_output=True)
            if r.returncode != 0:
                # jangan diam-diam melewati: berkas yang tidak terbaca tidak boleh tampak "lolos"
                lewati.append(f"{p} (git show {ref} gagal: {r.stderr.decode('utf-8', 'replace').strip()[:80]})")
                continue
            data = r.stdout
        else:
            f = Path(p)
            if not f.is_file():
                continue
            data = f.read_bytes()
        if b"\x00" in data:
            lewati.append(f"{p} (biner)")
            continue
        cr = data.count(b"\r")
        if cr:
            buruk.append((p, cr, data.count(b"\r\n")))
    for p, cr, crlf in buruk:
        print(f"CR-DITEMUKAN  {p}: {cr} byte CR ({crlf} pasangan CRLF)")
    for x in lewati:
        print(f"DILEWATI      {x}")
    print(f"AKHIR BARIS: {len(daftar)} berkas, {len(buruk)} berkas teks ber-CR, {len(lewati)} dilewati.")
    return 1 if buruk else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
