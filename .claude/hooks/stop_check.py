#!/usr/bin/env python3
"""Hook Stop - cek cepat proyek WAJIB hijau sebelum agent boleh mengakhiri giliran (sejak DevAgentCore 1.8).

Sumber pola: dokumentasi resmi Claude Code "Give Claude a check to run / Enforce the check with a Stop hook".
Aturan yang ditegakkan: AGENTS.md 23 (Evidence over claims) dan 23B (exit code dibaca, bukan ditebak).

Cara kerja:
- Membaca daftar perintah dari `tools/perintah-cek` (satu perintah per baris; baris diawali # diabaikan).
  Contoh isi:  pnpm tsc --noEmit      atau      python -m pytest -q tests/unit
- Berkas TIDAK ADA atau kosong -> hook diam (exit 0). Kit tidak memaksakan perintah tertentu; proyek mengisi
  berkas ini saat Sprint 1 (modul siklus-hidup-proyek.md 50 C.1). Mengisi/mengubahnya = ACC User.
- Perintah gagal -> exit 2, keluaran (dipotong) dikirim ke stderr sehingga agent melihatnya dan memperbaiki.
- Claude Code membatasi blokir Stop berturut-turut (bawaan 8 kali); setelah itu giliran tetap berakhir.
Pilih perintah yang CEPAT (typecheck, lint, tes unit pengunci), bukan regresi penuh.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
BERKAS = ROOT / "tools" / "perintah-cek"
BATAS_DETIK = 300


def main() -> int:
    try:
        sys.stdin.buffer.read()  # masukan JSON hook tidak dipakai
    except Exception:
        pass
    if not BERKAS.is_file():
        return 0
    perintah = [b.strip() for b in BERKAS.read_text(encoding="utf-8").splitlines()
                if b.strip() and not b.strip().startswith("#")]
    for cmd in perintah:
        try:
            r = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=BATAS_DETIK)
        except subprocess.TimeoutExpired:
            print(f"CEK SELESAI GAGAL: `{cmd}` melewati {BATAS_DETIK} detik. Perbaiki atau laporkan ke User.",
                  file=sys.stderr)
            return 2
        if r.returncode != 0:
            keluaran = (r.stdout + "\n" + r.stderr).strip()
            print(f"CEK SELESAI GAGAL: `{cmd}` exit {r.returncode}. Perbaiki sebelum menyatakan selesai "
                  f"(AGENTS.md 23). Keluaran (akhir):\n{keluaran[-3000:]}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except BaseException as e:
        print(f"Hook Stop galat ({type(e).__name__}); giliran ditahan. Lapor ke User.", file=sys.stderr)
        sys.exit(2)
