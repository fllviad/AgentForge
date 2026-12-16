#!/usr/bin/env python3
"""Ringkas `logs/delegasi.jsonl` (ditulis hook catat_delegasi.py): berapa subagen dipanggil per model dan per
subagen, dalam rentang tanggal opsional. Dipakai untuk mengukur porsi kerja Haiku/Sonnet/Opus (AgentForge 1.4.0).

    python tools/ringkas_delegasi.py [--dari YYYY-MM-DD] [--sampai YYYY-MM-DD] [--berkas logs/delegasi.jsonl]
    python tools/ringkas_delegasi.py --uji
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def baca(berkas: Path, dari: str | None = None, sampai: str | None = None) -> tuple[list[dict], int]:
    baris, rusak = [], 0
    if not berkas.is_file():
        return baris, rusak
    for ln in berkas.read_text(encoding="utf-8", errors="replace").splitlines():
        if not ln.strip():
            continue
        try:
            d = json.loads(ln)
        except ValueError:
            rusak += 1
            continue
        tgl = str(d.get("waktu", ""))[:10]
        if (dari and tgl < dari) or (sampai and tgl > sampai):
            continue
        baris.append(d)
    return baris, rusak


def ringkas(baris: list[dict], rusak: int = 0) -> str:
    if not baris:
        return "Belum ada pemanggilan subagen tercatat." + (f" ({rusak} baris rusak dilewati)" if rusak else "")
    n = len(baris)
    per_model = Counter(d.get("model", "?") for d in baris)
    per_sub = Counter((d.get("subagen", "?"), d.get("model", "?")) for d in baris)
    out = [f"Pemanggilan subagen: {n} ({baris[0].get('waktu', '?')[:10]} s.d. {baris[-1].get('waktu', '?')[:10]})", "",
           "| Model | Jumlah | Porsi |", "|---|---|---|"]
    out += [f"| {m} | {c} | {c * 100 // n}% |" for m, c in per_model.most_common()]
    out += ["", "| Subagen | Model | Jumlah |", "|---|---|---|"]
    out += [f"| {s} | {m} | {c} |" for (s, m), c in per_sub.most_common()]
    if rusak:
        out.append(f"\n{rusak} baris rusak dilewati.")
    return "\n".join(out)


def _uji() -> int:
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "d.jsonl"
        f.write_text("\n".join([
            json.dumps({"waktu": "2026-12-10T01:00:00Z", "subagen": "worker-ringan", "model": "haiku"}),
            json.dumps({"waktu": "2026-12-11T01:00:00Z", "subagen": "worker-ringan", "model": "haiku"}),
            json.dumps({"waktu": "2026-12-12T01:00:00Z", "subagen": "worker", "model": "sonnet"}),
            "bukan json", ""]), encoding="utf-8")
        semua, rusak = baca(f)
        sebagian, _ = baca(f, dari="2026-12-11", sampai="2026-12-11")
        teks = ringkas(semua, rusak)
        kasus = [
            ("3 baris sah, 1 rusak", len(semua) == 3 and rusak == 1),
            ("saring rentang tanggal", len(sebagian) == 1),
            ("porsi haiku 66%", "| haiku | 2 | 66% |" in teks),
            ("berkas tidak ada -> pesan kosong", ringkas(*baca(Path(t) / "x.jsonl")).startswith("Belum ada")),
        ]
    for nama, ok in kasus:
        print(("LULUS " if ok else "GAGAL ") + nama)
    lulus = sum(ok for _, ok in kasus)
    print(f"RINGKASAN: {lulus}/{len(kasus)} kasus sesuai harapan.")
    return 0 if lulus == len(kasus) else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dari"); ap.add_argument("--sampai")
    ap.add_argument("--berkas", default=str(ROOT / "logs" / "delegasi.jsonl"))
    ap.add_argument("--uji", action="store_true")
    a = ap.parse_args()
    if a.uji:
        return _uji()
    print(ringkas(*baca(Path(a.berkas), a.dari, a.sampai)))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
