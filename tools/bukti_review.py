#!/usr/bin/env python3
"""Kumpulkan bukti mentah untuk Independent Reviewer (AGENTS.md 43 "Pola Pakai Subagen").

Reviewer bernama `independent-reviewer` sengaja TIDAK punya shell. Main Agent menjalankan skrip ini,
lalu menunjuk folder hasilnya di prompt review. Setiap berkas: baris pertama = perintah persis,
baris kedua = exit code, sisanya keluaran mentah (tidak diringkas).

Pemakaian:
  python tools/bukti_review.py --id T102 --basis <SHA-atau-cabang> [--ujung HEAD] [--default main]
         [--tes "pytest -q tests/unit/test_x.py"]
Hasil: logs/review/<id>/ berisi diff.patch, files.txt, merge-base.txt, merge-tree.txt, eol.txt,
       secrets.txt, log.txt, dan tests.txt (bila --tes diberikan).
Folder logs/ wajib diabaikan Git (.gitignore). Skrip tidak membaca berkas rahasia.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.cwd()


def jalankan(cmd: list[str] | str, shell: bool = False) -> tuple[int, str]:
    r = subprocess.run(cmd, shell=shell, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, (r.stdout or "") + (("\n[stderr]\n" + r.stderr) if r.stderr else "")


def tulis(folder: Path, nama: str, cmd_teks: str, isi: str, kode: int):
    (folder / nama).write_text(f"$ {cmd_teks}\n[exit code: {kode}]\n{isi}\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--basis", required=True)
    ap.add_argument("--ujung", default="HEAD")
    ap.add_argument("--default", default="main")
    ap.add_argument("--tes", default="")
    a = ap.parse_args()

    folder = ROOT / "logs" / "review" / a.id
    folder.mkdir(parents=True, exist_ok=True)
    rng = f"{a.basis}..{a.ujung}"  # dipakai untuk git log
    rng3 = f"{a.basis}...{a.ujung}"  # tiga titik, sama dengan cek_akhir_baris/cek_gerbang_push agar daftar berkas konsisten

    pasang = [
        ("diff.patch", ["git", "diff", "--no-color", rng3]),
        ("files.txt", ["git", "diff", "--name-status", rng3]),
        ("log.txt", ["git", "log", "--oneline", "--no-decorate", rng]),
        ("merge-tree.txt", ["git", "merge-tree", "--write-tree", "--name-only", a.default, a.ujung]),
    ]
    for nama, cmd in pasang:
        kode, out = jalankan(cmd)
        tulis(folder, nama, " ".join(cmd), out, kode)

    kode, _ = jalankan(["git", "merge-base", "--is-ancestor", a.basis, a.ujung])
    tulis(folder, "merge-base.txt", f"git merge-base --is-ancestor {a.basis} {a.ujung}",
          "basis ADALAH leluhur ujung" if kode == 0 else "basis BUKAN leluhur ujung (BERHENTI)", kode)

    py = sys.executable
    here = Path(__file__).resolve().parent
    kode, out = jalankan([py, str(here / "cek_akhir_baris.py"), "--diff", a.basis, "--ref", a.ujung])
    tulis(folder, "eol.txt", f"python tools/cek_akhir_baris.py --diff {a.basis} --ref {a.ujung}", out, kode)
    kode, out = jalankan([py, "-I", "-S", str(here / "pindai_rahasia.py"), "--range", rng3])
    tulis(folder, "secrets.txt", f"python tools/pindai_rahasia.py --range {rng3}", out, kode)

    if a.tes:
        kode, out = jalankan(a.tes, shell=True)  # shell: agar `npm test` (npm.cmd) jalan di Windows
        tulis(folder, "tests.txt", a.tes, out, kode)

    waktu = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    (folder / "README.txt").write_text(
        f"Bukti review {a.id} | dibuat {waktu} | rentang {rng} | default {a.default}\n"
        "Berkas: diff.patch files.txt log.txt merge-base.txt merge-tree.txt eol.txt secrets.txt"
        + (" tests.txt" if a.tes else " (tests.txt tidak dibuat: --tes tidak diberikan)") + "\n",
        encoding="utf-8")
    print(f"Bukti tersimpan di {folder.relative_to(ROOT)}  (tunjuk folder ini di prompt reviewer)")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
