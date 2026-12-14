#!/usr/bin/env python3
"""Hook PreToolUse untuk alat Agent/Task (Claude Code): catat setiap pemanggilan subagen ke
`logs/delegasi.jsonl` (AgentForge 1.4.0).

Satu baris JSON per pemanggilan: waktu (UTC), sesi, subagen, model efektif, dan deskripsi singkat. Model efektif
mengikuti urutan Claude Code: parameter `model` pada pemanggilan, lalu `model:` di `.claude/agents/<subagen>.md`,
lalu "(induk)". Dipakai `tools/ringkas_delegasi.py` untuk mengukur porsi kerja tiap model. Tidak memuat isi prompt.
Tidak pernah memblokir (selalu exit 0, tanpa keluaran). Hanya pustaka standar. `logs/` diabaikan Git.
"""
from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


def model_subagen(root: Path, nama: str) -> str | None:
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,80}", nama or ""):
        return None
    f = root / ".claude" / "agents" / f"{nama}.md"
    try:
        kepala = f.read_text(encoding="utf-8", errors="replace").split("---", 2)[1]
    except (OSError, IndexError):
        return None
    m = re.search(r"^model:\s*(\S+)", kepala, re.MULTILINE)
    return m.group(1) if m else None


def main() -> int:
    try:
        data = json.loads(sys.stdin.read() or "{}")
        if data.get("tool_name") not in ("Agent", "Task"):
            return 0
        masuk = data.get("tool_input") or {}
        root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".").resolve()
        nama = str(masuk.get("subagent_type") or "(tanpa tipe)")
        model = masuk.get("model") or model_subagen(root, nama) or "(induk)"
        baris = {
            "waktu": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "sesi": str(data.get("session_id") or "")[:8],
            "subagen": nama,
            "model": str(model),
            "sumber_model": "pemanggilan" if masuk.get("model") else ("berkas agent" if model != "(induk)" else "induk"),
            "deskripsi": " ".join(str(masuk.get("description") or "").split())[:120],
        }
        tujuan = root / "logs"
        tujuan.mkdir(parents=True, exist_ok=True)
        with open(tujuan / "delegasi.jsonl", "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(baris, ensure_ascii=False) + "\n")
    except Exception:  # noqa: BLE001 - pencatat tidak boleh mengganggu kerja
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
