#!/usr/bin/env python3
"""Hook Stop AgentForge untuk Antigravity (`.agents/hooks.json`; AgentForge 1.0).

Menjalankan perintah di `tools/perintah-cek` (sama dengan `.claude/hooks/stop_check.py`) saat agent hendak
berhenti. Gagal -> {"decision": "continue", "reason": <keluaran>} sehingga agent kembali memperbaiki.
Antigravity tidak mendokumentasikan batas blokir berturut-turut, jadi hook ini membatasi sendiri: paling banyak
BATAS kali berturut-turut per percakapan, lalu agent boleh berhenti dan WAJIB melapor ke User (mencegah putaran
tanpa akhir). Berkas `tools/perintah-cek` tidak ada = diam. Galat hook = agent boleh berhenti (bukan pagar
keamanan; pagar keamanan ada di PreToolUse yang gagal-tertutup).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BATAS = 3
BATAS_TOTAL = 280  # di bawah timeout hook 320 detik di hooks.json


def keluar(obj: dict) -> int:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False))
    return 0


def main() -> int:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    # Hanya bertindak saat agent benar-benar selesai normal: bukan saat User menekan stop atau loop berhenti
    # karena galat (review 4, S3). Proyek selalu = lokasi skrip ini (bukan workspacePaths[0]; review 4, S1).
    if data.get("fullyIdle") is not True or data.get("error"):
        return keluar({})
    alasan = str(data.get("terminationReason") or "").lower()
    # Nilai terdokumentasi: model_stop (normal), max_steps_exceeded, error (review 5, N6).
    if any(k in alasan for k in ("cancel", "abort", "interrupt", "user", "error", "timeout", "limit", "max",
                                 "exceed", "step")):
        return keluar({})
    root = HERE.parents[1]
    berkas = root / "tools" / "perintah-cek"
    if not berkas.is_file():
        return keluar({})
    state = root / ".agents" / "hooks" / ".stop_state.json"
    try:
        st = json.loads(state.read_text(encoding="utf-8"))
    except Exception:
        st = {}
    cid = str(data.get("conversationId") or "-")
    perintah = [b.strip() for b in berkas.read_text(encoding="utf-8").splitlines()
                if b.strip() and not b.strip().startswith("#")]
    gagal = ""
    import time
    mulai = time.monotonic()
    for cmd in perintah:
        sisa = BATAS_TOTAL - (time.monotonic() - mulai)
        if sisa <= 5:
            gagal = f"waktu cek total melewati {BATAS_TOTAL} detik sebelum `{cmd}`."
            break
        try:
            r = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=sisa)
            if r.returncode != 0:
                gagal = f"`{cmd}` exit {r.returncode}. Keluaran (akhir):\n{(r.stdout + chr(10) + r.stderr).strip()[-3000:]}"
                break
        except subprocess.TimeoutExpired:
            gagal = f"`{cmd}` melewati batas waktu (total {BATAS_TOTAL} detik)."
            break
    if not gagal:
        st.pop(cid, None)
        state.write_text(json.dumps(st), encoding="utf-8")
        return keluar({})
    n = int(st.get(cid, 0)) + 1
    st[cid] = n
    state.write_text(json.dumps(st), encoding="utf-8")
    if n > BATAS:
        st.pop(cid, None)
        state.write_text(json.dumps(st), encoding="utf-8")
        return keluar({})
    return keluar({"decision": "continue",
                   "reason": f"CEK SELESAI GAGAL ({n}/{BATAS}): {gagal}\nPerbaiki sebelum menyatakan selesai "
                             f"(AGENTS.md 23). Bila tetap gagal setelah {BATAS} kali, berhenti dan laporkan ke User."})


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except BaseException:
        sys.stdout.write("{}")
        sys.exit(0)
