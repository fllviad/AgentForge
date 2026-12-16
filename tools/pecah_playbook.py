#!/usr/bin/env python3
"""Pecah playbook menjadi satu berkas per BLOCK/PART + INDEKS, supaya agent membaca hanya bagian yang relevan.

Alat PEMELIHARA kit (tidak disalin ke proyek). Master utuh disimpan User di luar kit; pecahan di kit adalah
satu-satunya salinan. Hasil: folder `playbook/` di sebelah master (tulis ke kit: --tujuan <kit>/playbook). Berkas hasil DIBUAT OTOMATIS;
jangan diedit langsung, edit sumbernya lalu jalankan ulang alat ini.

    python tools/pecah_playbook.py            (tulis/perbarui)
    python tools/pecah_playbook.py --cek      (exit 1 bila hasil tidak sinkron dengan sumber)
    python tools/pecah_playbook.py --sumber <jalur playbook>
Hanya pustaka standar.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAMA = "SOFTWARE_ENGINEERING_PLAYBOOK_ver.claude.md"
KEPALA = "<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->\n\n"


def cari_sumber(arg: str | None) -> Path:
    if arg:
        return Path(arg).resolve()
    for p in (ROOT / NAMA, ROOT / "docs" / "standards" / NAMA):
        if p.is_file():
            return p
    raise SystemExit(f"Master {NAMA} disimpan User di luar kit: berikan lewat --sumber <jalur>.")


def slug(judul: str) -> str:
    m = re.match(r"(BLOCK|PART)\s+([0-9A-Z]+)", judul)
    if m:
        return f"{m.group(1).lower()}-{m.group(2).lower()}"
    return re.sub(r"[^a-z0-9]+", "-", judul.lower()).strip("-")[:40] or "bagian"


def pecah(teks: str) -> list[tuple[str, str, str]]:
    """Daftar (nama berkas, judul, isi). Bagian pembuka (sebelum BLOCK A) = 00-pendahuluan."""
    baris = teks.splitlines(keepends=True)
    potong = [i for i, b in enumerate(baris) if re.match(r"# (BLOCK [A-Z]+|PART [0-9]+[A-Z]?) ", b)]
    hasil = []
    if potong:
        hasil.append(("00-pendahuluan.md", "Pendahuluan, daftar isi, bagian 0", "".join(baris[:potong[0]])))
    for n, i in enumerate(potong):
        j = potong[n + 1] if n + 1 < len(potong) else len(baris)
        judul = baris[i][2:].strip()
        hasil.append((f"{slug(judul)}.md", judul, "".join(baris[i:j])))
    return hasil


def susun(sumber: Path) -> dict[str, str]:
    teks = sumber.read_text(encoding="utf-8")
    rel = sumber.name
    berkas = {}
    indeks = ["# INDEKS PLAYBOOK (dibaca per bagian)\n\n",
              KEPALA.format(sumber=rel),
              "Baca berkas yang relevan saja (peta jenis task -> blok: modul `standar-rekayasa.md` bagian 46). "
              "Rujukan seperti \"Playbook H.2\" berarti berkas `block-h.md` bagian H.2.\n\n",
              "| Berkas | Isi |\n|---|---|\n"]
    for nama, judul, isi in pecah(teks):
        berkas[nama] = KEPALA.format(sumber=rel) + isi
        indeks.append(f"| `{nama}` | {judul} |\n")
    berkas["INDEKS.md"] = "".join(indeks)
    return berkas


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cek", action="store_true")
    ap.add_argument("--sumber")
    ap.add_argument("--tujuan", help="folder hasil (bawaan: playbook/ di sebelah master)")
    a = ap.parse_args()
    sumber = cari_sumber(a.sumber)
    tujuan = Path(a.tujuan).resolve() if a.tujuan else sumber.parent / "playbook"
    berkas = susun(sumber)
    beda = [n for n, isi in berkas.items()
            if not (tujuan / n).is_file() or (tujuan / n).read_text(encoding="utf-8") != isi]
    lebih = sorted(p.name for p in tujuan.glob("*.md") if p.name not in berkas) if tujuan.is_dir() else []
    if a.cek:
        for n in beda:
            print(f"BEDA: playbook/{n}")
        for n in lebih:
            print(f"TANPA SUMBER: playbook/{n}")
        ok = not beda and not lebih
        print(f"RINGKASAN: {'SINKRON' if ok else 'BELUM SINKRON'} ({len(berkas)} berkas playbook).")
        return 0 if ok else 1
    tujuan.mkdir(exist_ok=True)
    for n in beda:
        (tujuan / n).write_text(berkas[n], encoding="utf-8", newline="\n")
    for n in lebih:
        (tujuan / n).unlink()
    print(f"RINGKASAN: {len(beda)} berkas ditulis, {len(lebih)} dihapus, {len(berkas)} total.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
