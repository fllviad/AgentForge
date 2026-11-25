#!/usr/bin/env python3
"""Cek rujukan berkas di dokumen kit: setiap jalur kit yang disebut dalam `backtick` harus ada.

Menjaga prinsip "satu aturan satu tempat" (AGENTS.md indeks): berkas lain MERUJUK, jadi rujukan yang rusak
(berkas dipindah/diganti nama) harus ketahuan. Dijalankan di folder KIT (CI kit dan sebelum rilis).

    python tools/cek_rujukan.py           (exit 1 bila ada rujukan rusak)
Hanya pustaka standar.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIPERIKSA = ["*.md", "*.txt", ".agents/**/*.md", ".claude/**/*.md", "templates/**/*.md"]
LEWATI = {"CHANGELOG.md", "RESOURCES.md"}  # riwayat dan katalog boleh menyebut berkas lama/luar
AWALAN = (".agents/", ".claude/", "tools/", "templates/", "playbook/")
ROOT_BERKAS = re.compile(r"^[A-Z][A-Z_]+(_ver\.claude)?\.(md|txt)$")
# Jalur di PROYEK yang setara berkas kit (PROMPT_PROYEK_BARU.txt, KIT_UPDATE.md).
ALIAS = {"docs/standards/": "", ".agents/HANDOVER_PROTOCOL.md": "HANDOVER_PROTOCOL.md",
         ".agents/init_prompt.txt": "init_prompt.txt", "docs/standards/pagar_proyek.contoh.py": "templates/pagar_proyek.contoh.py",
         "docs/standards/laporan.md": "templates/laporan.md"}
# Berkas yang DIBUAT di proyek (bukan bagian kit), jadi wajar tidak ada di folder kit.
MILIK_PROYEK = {"PROJECT.md", "SPRINT_LOG.md", "HANDOVER.md", "GEMINI.md", "README.md", "TECH_DEBT.md", "OPERATIONS.md",
                "THREAT_MODEL.md", "SECURITY.md", "DESIGN.md", "KAMUS.md", "SKILL.md", "ASAL-PEMASANGAN.txt",
                "SOFTWARE_ENGINEERING_PLAYBOOK.md", "tools/perintah-cek", "tools/default-branch",
                ".claude/settings.local.json", ".claude/hooks/pagar_proyek.py", ".claude/hooks/pagar_proyek_daftar.txt",
                ".agents/mcp_config.json", ".agents/workflows", ".agents/rules/ponytail.md", ".agents/hooks/.stop_state.json"}


def kandidat(teks: str):
    for m in re.finditer(r"`([^`\s]+)`", teks):
        t = m.group(1).strip().rstrip(".,;:)")
        if any(c in t for c in "<>*{}$[]|") or "://" in t:
            continue
        yield t


def ada(t: str) -> bool | None:
    """True/False bila t jalur kit; None bila bukan jalur kit (tidak diperiksa)."""
    if t in ALIAS:
        t = ALIAS[t]
    elif t.startswith("docs/standards/"):
        t = t[len("docs/standards/"):]
    elif not t.startswith(AWALAN) and not ROOT_BERKAS.match(t):
        return None
    t = t.split("#", 1)[0].rstrip("/")
    if t in MILIK_PROYEK:
        return None
    return (ROOT / t).exists()


def main() -> int:
    rusak = []
    berkas = sorted({p for pola in DIPERIKSA for p in ROOT.glob(pola)
                     if p.is_file() and p.name not in LEWATI and "playbook" not in p.relative_to(ROOT).parts[:1]})
    for p in berkas:
        teks = p.read_text(encoding="utf-8", errors="replace")
        for t in sorted(set(kandidat(teks))):
            if ada(t) is False:
                rusak.append(f"{p.relative_to(ROOT).as_posix()}: `{t}`")
    for r in rusak:
        print(f"RUSAK: {r}")
    print(f"RINGKASAN: {'BERSIH' if not rusak else f'{len(rusak)} rujukan rusak'} ({len(berkas)} berkas diperiksa).")
    return 1 if rusak else 0


if __name__ == "__main__":
    sys.exit(main())
