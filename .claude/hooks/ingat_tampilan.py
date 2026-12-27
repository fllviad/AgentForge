#!/usr/bin/env python3
"""Hook PostToolUse Edit/Write (AgentForge 1.7.3): saat berkas tampilan pertama kali diubah di satu sesi, ingatkan
standar tampilan sekali. Subagen dihitung tersendiri karena tidak melihat pengingat agent utama.

PostToolUse berjalan sesudah berkas tersimpan, jadi hook ini tidak bisa menahan pekerjaan (code.claude.com/docs/en/hooks).
Selalu exit 0; galat apa pun = tidak ada pengingat. Penandanya berkas kosong di folder sementara, bukan di proyek.
"""
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

TAMPILAN = re.compile(r"\.(?:tsx|jsx|vue|svelte|astro|css|scss|html|jinja|blade\.php)$", re.I)
PESAN = ("AgentForge: berkas tampilan baru saja diubah. Halaman, komponen, gaya baru, atau perombakan: buka .agents/rules/"
         "ui-desain-dan-visual.md bagian 20 dan DESIGN_SYSTEM.md, lalu panggil skill antislop-ui bila terpasang. Ubahan teks atau satu dua baris: cukup token "
         "yang ada, kontras, dan satu foto (mengubah token atau CSS bersama = gaya baru). Menambah gerak: playbook D.7.5. Menambah halaman, gambar, font, atau pustaka: ukur waktu "
         "muat (D.7.7).")


def main() -> None:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))  # bukan sys.stdin.read(): di Windows bawaannya cp1252
    berkas = str((data.get("tool_input") or {}).get("file_path") or "").replace("\\", "/")
    sesi = data.get("session_id")
    # laporan HTML di logs/, berkas tes, dan cerita Storybook bukan tampilan
    if not sesi or not TAMPILAN.search(berkas) or re.search(r"(?:^|/)logs/.*\.html$|\.(?:test|spec|stories)\.\w+$", berkas, re.I):
        return
    kunci = hashlib.sha256(f"{sesi}/{data.get('agent_id') or ''}".encode()).hexdigest()[:20]
    (Path(tempfile.gettempdir()) / f"agentforge-tampilan-{kunci}").touch(exist_ok=False)  # sudah ada = sudah diingatkan
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": PESAN}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001 - pengingat tidak boleh mengganggu kerja
        pass
