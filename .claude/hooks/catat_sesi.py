#!/usr/bin/env python3
"""Hook SessionEnd (Claude Code): catat jejak sesi otomatis ke `logs/sesi/` (AgentForge 1.1).

Bahan mentah untuk session log/HANDOVER bila agent lupa menulisnya: cabang, berkas berubah (belum di-commit),
commit terakhir, alasan sesi berakhir. Tidak memuat isi berkas atau nilai rahasia. `logs/` diabaikan Git.
Tidak pernah memblokir (selalu exit 0). Hanya pustaka standar.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def git(root: Path, *args: str) -> str:
    try:
        r = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=root, capture_output=True,
                           text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else ""
    except Exception:
        return ""


def main() -> int:
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        data = {}
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".").resolve()
    try:
        waktu = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        sesi = str(data.get("session_id") or "tanpa-id")[:8]
        tujuan = root / "logs" / "sesi"
        tujuan.mkdir(parents=True, exist_ok=True)
        status = git(root, "status", "--porcelain") or "(bersih)"
        isi = [
            f"# Jejak sesi {waktu} ({sesi})",
            f"Alasan berakhir: {data.get('reason', 'tidak diketahui')}",
            f"Cabang: {git(root, 'branch', '--show-current') or '-'}",
            "",
            "## Berkas berubah (belum di-commit)",
            "```", status, "```",
            "",
            "## 5 commit terakhir",
            "```", git(root, "log", "--oneline", "-5") or "-", "```",
            "",
            "Dipakai /mulai-sesi berikutnya bila session log/HANDOVER sesi ini belum ditulis.",
        ]
        (tujuan / f"{waktu}-{sesi}.md").write_text("\n".join(isi) + "\n", encoding="utf-8", newline="\n")
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
