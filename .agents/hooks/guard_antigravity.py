#!/usr/bin/env python3
"""Pagar AgentForge untuk Antigravity (hook PreToolUse di `.agents/hooks.json`; AgentForge 1.1).

Adapter tipis: menerjemahkan panggilan alat Antigravity ke format yang dipahami mesin pagar bersama
`.claude/hooks/guard_bash.py` dan `.claude/hooks/guard_files.py`, lalu menerjemahkan keputusannya kembali.
Aturan TIDAK ditulis ulang di sini, supaya Claude Code dan Antigravity selalu memakai aturan yang sama
(AGENTS.md 19C butir 2: paritas kunci antar-platform).

Format Antigravity (dokumentasi resmi antigravity.google/docs/hooks):
- stdin JSON (camelCase): toolCall {name, args}, workspacePaths, conversationId, ...
- stdout JSON: {"decision": "allow" | "deny" | "force_ask" | ..., "reason": "..."}
Pemetaan: guard exit 2 -> "deny"; guard minta ACC -> "force_ask" (selalu bertanya, tidak ikut "Always Allow");
lolos -> "allow" (kebijakan bawaan Antigravity tetap berlaku). Galat apa pun -> "deny" (gagal-tertutup).

Alat yang dipetakan: run_command (CommandLine, Cwd), manage_task, read_file / write_file / edit_file (Path), dan nama lamanya:
view_file (AbsolutePath), write_to_file / replace_file_content / multi_replace_file_content (TargetFile).
Alat lain: setiap argumen bernama jalur/berkas/pola yang menunjuk Daftar Rahasia tetap ditolak.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
ROOT_BAWAAN = HERE.parents[1]
KUNCI_JALUR = re.compile(r"(path|file|dir|target|search|pattern|include|glob|ur[il]|workspace)", re.IGNORECASE)
ALAT_TULIS = {"write_file": "Write", "edit_file": "Edit",
              "write_to_file": "Write", "replace_file_content": "Edit", "multi_replace_file_content": "Edit"}  # nama lama


def keluar(decision: str, reason: str = "") -> int:
    out = {"decision": decision}
    if reason:
        out["reason"] = reason
    sys.stdout.buffer.write(json.dumps(out, ensure_ascii=False).encode("utf-8"))  # bukan cp1252: jalur berhuruf lain (1.11.0)
    return 0


def jalankan_guard(root: Path, skrip: str, data: dict, cwd_tidak_pasti: bool = False) -> tuple[str, str]:
    """Kembalikan (keputusan, alasan) dari mesin pagar bersama: allow / ask / deny."""
    path = root / ".claude" / "hooks" / skrip
    if not path.is_file():
        return "deny", f"Mesin pagar `.claude/hooks/{skrip}` tidak ditemukan; alat ditahan (salin `.claude/hooks/` ke proyek)."
    if b"__main__" not in path.read_bytes():  # kosong/terpotong = berjalan tanpa galat dan meloloskan semua (sama dengan run_hook.sh)
        return "deny", f"Mesin pagar `.claude/hooks/{skrip}` kosong atau terpotong; alat ditahan (pulihkan dari Git: CARA_PAKAI.md)."
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(root), PYTHONIOENCODING="utf-8", DEVAGENT_PLATFORM="antigravity")
    if cwd_tidak_pasti:
        env["DEVAGENT_CWD_TIDAK_PASTI"] = "1"  # nama berkas pagar polos dianggap terlindung (review 5, N4)
    # `-I -S`: pustaka tiruan di folder pagar atau folder paket pengguna tidak ikut dijalankan (1.11.0)
    r = subprocess.run([sys.executable, "-I", "-S", str(path)], input=json.dumps(data).encode("utf-8"),
                       capture_output=True, timeout=25, env=env, cwd=str(root))
    err = r.stderr.decode("utf-8", "replace").strip()
    out = r.stdout.decode("utf-8", "replace").strip()
    if r.returncode == 2:
        return "deny", err or "Ditolak pagar AgentForge."
    if r.returncode != 0:
        return "deny", f"Pagar galat (exit {r.returncode}); alat ditahan. {err[:300]}"
    if out:
        try:
            hso = json.loads(out).get("hookSpecificOutput") or {}
        except ValueError:
            return "deny", "Keluaran pagar tidak terbaca; alat ditahan."
        if hso.get("permissionDecision") == "ask":
            return "ask", hso.get("permissionDecisionReason") or "Butuh ACC User."
        if hso.get("permissionDecision") == "deny":
            return "deny", hso.get("permissionDecisionReason") or "Ditolak pagar AgentForge."
    return "allow", ""


def argumen_jalur(args, kunci: str = "", kedalaman: int = 0) -> list[str]:
    """Kumpulkan nilai argumen bernama jalur/berkas/pola/URL, termasuk di dalam dict/list bertingkat (review 4, R4)."""
    hasil: list[str] = []
    if kedalaman > 6:
        return hasil
    if isinstance(args, dict):
        for k, v in args.items():
            hasil += argumen_jalur(v, str(k), kedalaman + 1)
    elif isinstance(args, list):
        for v in args:
            hasil += argumen_jalur(v, kunci, kedalaman + 1)
    elif isinstance(args, str) and KUNCI_JALUR.search(kunci) and args and "\n" not in args and len(args) < 2048:
        nilai = re.sub(r"^file:/{2,3}", "/", args.strip(), flags=re.IGNORECASE)
        hasil.append(nilai)
        dekode = unquote(nilai)  # percent-encoding: `%2Eenv` (review 5, N5)
        if dekode != nilai:
            hasil.append(dekode)
    return hasil


def main() -> int:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    call = data.get("toolCall") or {}
    nama = str(call.get("name") or "")
    args = call.get("args") or {}
    if not isinstance(args, dict):
        args = {}
    # Mesin pagar & konfigurasi SELALU dari proyek tempat skrip ini berada, bukan workspacePaths[0]
    # (multi-root / workspace lain tidak boleh mengganti pagar; review 4, S1).
    root = ROOT_BAWAAN

    keputusan: list[tuple[str, str]] = []
    # Pagar tambahan proyek `.claude/hooks/pagar_proyek.py` ikut berlaku karena dijalankan DI DALAM guard_bash.py
    # (kontrak: DENY kit menang; proyek hanya boleh melonggarkan ASK ssh/scp/sftp). Tidak dipanggil terpisah di sini.
    if nama == "run_command":
        cmd = str(args.get("CommandLine") or "")
        keputusan.append(jalankan_guard(root, "guard_bash.py", {
            "tool_name": "Bash", "tool_input": {"command": cmd}, "cwd": str(args.get("Cwd") or root)}))
        # Padanan aturan izin Claude Code `ask: Bash(git push *)`: Antigravity tidak punya berkas izin per proyek,
        # jadi setiap push yang lolos pagar tetap ditanyakan (36B: push hanya setelah User mengetik "push").
        if re.search(r"\bgit\b[^;&|\n]*\bpush\b", cmd):
            keputusan.append(("ask", "Setiap `git push` butuh ACC: hanya setelah User mengetik \"push\" dan 9 gerbang "
                                     "36B lolos (modul git-dan-push.md)."))
    # manage_task Action send_input mengirim teks ke terminal persisten = perintah shell (review 4, T2).
    if nama == "manage_task":
        aksi = str(args.get("Action") or "")
        teks = args.get("Input")
        if aksi == "send_input" or (isinstance(teks, str) and teks.strip()):
            teks = str(teks or "")
            if not teks.strip():
                keputusan.append(("ask", "manage_task send_input tanpa isi yang bisa diperiksa; butuh ACC."))
            else:
                keputusan.append(jalankan_guard(root, "guard_bash.py", {
                    "tool_name": "Bash", "tool_input": {"command": teks}, "cwd": str(root)}, cwd_tidak_pasti=True))
                if re.search(r"\bgit\b[^;&|\n]*\bpush\b", teks):
                    keputusan.append(("ask", "Setiap `git push` butuh ACC (36B)."))
    # Nama argumen baru (`Path`) dan lama diterima untuk kedua nama alat: hook yang tidak mengenali = lolos (1.8.1)
    berkas = [str(args[k]) for k in ("Path", "TargetFile", "AbsolutePath") if args.get(k)]
    alat = "Read" if nama in ("read_file", "view_file") else ALAT_TULIS.get(nama)
    if alat:
        # Bentuk Claude Code, supaya izin sementara bisa menilai hasil akhirnya (1.11.0); daftar ubahan tidak dipetakan = tetap ditanya
        isi = {baru: args[lama] for lama, baru in (("Content", "content"), ("CodeContent", "content"), ("Target", "old_string"), ("TargetContent", "old_string"),
                                                   ("Replacement", "new_string"), ("ReplacementContent", "new_string")) if lama in args}
        keputusan += [jalankan_guard(root, "guard_files.py", {"tool_name": alat, "tool_input": {**isi, "file_path": b}}) for b in berkas]
        if not berkas and nama in ALAT_TULIS:
            keputusan.append(("ask", f"Alat tulis `{nama}` tanpa nama berkas yang dikenali pagar; butuh ACC."))
    # Semua alat (termasuk find_by_name, grep_search, list_dir, dan alat yang belum dikenal): argumen jalur/pola
    # diperiksa sebagai Glob agar pola yang menyasar rahasia (mis. `.env*`) ikut ditolak.
    # `Target` milik edit_file = teks yang diganti, bukan jalur.
    for j in argumen_jalur({k: v for k, v in args.items() if (nama, k) != ("edit_file", "Target")}):
        keputusan.append(jalankan_guard(root, "guard_files.py", {"tool_name": "Glob", "tool_input": {"pattern": j}}))

    deny = [a for k, a in keputusan if k == "deny"]
    ask = [a for k, a in keputusan if k == "ask"]
    if deny:
        return keluar("deny", " | ".join(dict.fromkeys(deny)))
    if ask:
        return keluar("force_ask", " | ".join(dict.fromkeys(ask)))
    return keluar("allow")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except BaseException as e:  # gagal-tertutup
        keluar("deny", f"PAGAR AgentForge galat ({type(e).__name__}); alat ditahan. Lapor ke User.")
        sys.exit(0)
