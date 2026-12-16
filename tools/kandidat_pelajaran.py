#!/usr/bin/env python3
"""Daftar entri `docs/LESSONS.md` bertanda `Berlaku umum: ya` yang belum dinaikkan ke kit, untuk butir
"Kandidat pelajaran untuk kit" di laporan UNTUK PEMELIHARA KIT (AgentForge 1.4.0). Hanya membaca.

    python tools/kandidat_pelajaran.py [--berkas docs/LESSONS.md]
    python tools/kandidat_pelajaran.py --uji
"""
from __future__ import annotations

import argparse
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def kandidat(teks: str) -> list[tuple[str, str, str]]:
    """[(nomor L-NNN, judul, label)] untuk entri Berlaku umum: ya yang statusnya bukan dinaikkan/usang."""
    hasil = []
    bagian = re.split(r"^### ", teks, flags=re.MULTILINE)[1:]
    for b in bagian:
        kepala = b.splitlines()[0]
        m = re.match(r"(L-\d+)\s*:\s*(.*)", kepala)
        if not m:
            continue
        umum = re.search(r"^- Berlaku umum:\s*(\S+)", b, re.MULTILINE | re.IGNORECASE)
        status = re.search(r"^- Status:\s*(.*)$", b, re.MULTILINE | re.IGNORECASE)
        label = re.search(r"^- Label:\s*(.*)$", b, re.MULTILINE)
        if not umum or umum.group(1).lower().strip("`.") != "ya":
            continue
        if status and re.match(r"\s*(dinaikkan|usang)", status.group(1), re.IGNORECASE):
            continue
        hasil.append((m.group(1), m.group(2).strip(), label.group(1).strip() if label else "-"))
    return hasil


def _uji() -> int:
    contoh = """# LESSONS
### L-NNN: [judul singkat
- Berlaku umum: ya | tidak
### L-001: Kunci SQLite di Windows
- Label: `database`
- Berlaku umum: ya
- Status: berlaku
### L-002: Nama tabel proyek
- Label: `database`
- Berlaku umum: tidak
- Status: berlaku
### L-003: Sudah naik
- Label: `tes`
- Berlaku umum: ya
- Status: dinaikkan ke kit (P-005)
### L-004: Tanpa penanda
- Label: `ui`
"""
    k = kandidat(contoh)
    kasus = [("hanya L-001 yang kandidat", [x[0] for x in k] == ["L-001"]),
             ("judul dan label terbaca", k and k[0][1] == "Kunci SQLite di Windows" and "database" in k[0][2])]
    with tempfile.TemporaryDirectory() as t:
        kasus.append(("berkas tidak ada -> kosong", main_inti(Path(t) / "x.md") == []))
    for nama, ok in kasus:
        print(("LULUS " if ok else "GAGAL ") + nama)
    lulus = sum(ok for _, ok in kasus)
    print(f"RINGKASAN: {lulus}/{len(kasus)} kasus sesuai harapan.")
    return 0 if lulus == len(kasus) else 1


def main_inti(berkas: Path) -> list[tuple[str, str, str]]:
    return kandidat(berkas.read_text(encoding="utf-8", errors="replace")) if berkas.is_file() else []


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--berkas", default=str(ROOT / "docs" / "LESSONS.md"))
    ap.add_argument("--uji", action="store_true")
    a = ap.parse_args()
    if a.uji:
        return _uji()
    k = main_inti(Path(a.berkas))
    if not k:
        print("Kandidat pelajaran untuk kit: tidak ada.")
        return 0
    print("Kandidat pelajaran untuk kit:")
    for no, judul, label in k:
        print(f"- {no}: {judul} (label {label})")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
