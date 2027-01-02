#!/usr/bin/env python3
"""Hook PreToolUse (matcher: Read|Edit|Write|MultiEdit|NotebookEdit|Grep|Glob) - pagar berkas.

Menegakkan:
  AGENTS.md 19C   : DILARANG membaca/mengubah isi berkas di Daftar Rahasia (kecuali templat
                    seperti .env.example). Kunci ini adalah "kunci teknis" platform Claude Code.
  AGENTS.md 11    : mengubah AGENTS.md / modul .agents/rules/ butuh ACC User  -> ask
  HANDOVER 4.4    : mengubah hook/konfigurasi agent butuh ACC User          -> ask
  Integritas Git  : agent tidak menulis langsung ke folder .git/            -> deny

Keputusan: deny = exit 2 + stderr; ask = JSON permissionDecision "ask"; lolos = exit 0.
Uji: python .claude/hooks/test_guards.py
"""
from __future__ import annotations

import fnmatch
import json
import posixpath
import os
import re
import sys
from pathlib import Path

root = os.environ.get("CLAUDE_PROJECT_DIR") or str(Path(__file__).resolve().parents[2])


def muat_teks(jalur: Path):
    """Modul dari teks `.py`-nya, bukan lewat import: `.pyc` dan folder paket bernama sama tidak ikut dijalankan (1.11.0, laporan Spectrack)."""
    modul = type(sys)(jalur.stem)
    modul.__file__ = str(jalur)
    exec(compile(jalur.read_bytes(), str(jalur), "exec", dont_inherit=True), modul.__dict__)
    return modul


try:
    DR, GALAT_DR = muat_teks(Path(root) / "tools" / "daftar_rahasia.py"), ""
except FileNotFoundError:
    DR, GALAT_DR = None, "tools/daftar_rahasia.py tidak ditemukan"
except Exception as _e:  # noqa: BLE001 - mis. tools/daftar_rahasia_proyek.py tidak sah (fail-closed)
    DR, GALAT_DR = None, str(_e)

TULIS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}

# Berkas yang mengubahnya = mengubah aturan atau pagar (butuh ACC User)
POLA_KONFIG_AGENT = [
    r"(^|/)AGENTS\.md$",
    r"(^|/)CLAUDE\.md$",
    r"(^|/)\.agents/rules/[^/]+\.md$",
    r"(^|/)\.agents/rules\.json$",
    r"(^|/)\.agents/hooks\.json$",
    r"(^|/)\.agents/(hooks|agents|skills|workflows)/",
    # Konfigurasi global Antigravity/Gemini (hook, izin CLI, aturan global) - paritas dengan ~/.claude (review 4, S2)
    r"(^|/)\.gemini/",
    r"(^|/)GEMINI\.md$",
    r"(^|/)\.claude/settings(\.local)?\.json$",
    r"(^|/)\.husky/",
    r"(^|/)\.git/hooks/",
    r"(^|/)\.claude/hooks/",
    r"(^|/)\.claude/agents/",
    r"(^|/)tools/git-hooks/",
    r"(^|/)tools/daftar_rahasia(_proyek)?(\.py$|/)",  # folder paket didahulukan Python dari berkas `.py`
    r"(^|/)\.mcp\.json$",
    r"(^|/)\.claude/skills/",
    r"(^|/)\.claude/hooks/",
    r"(^|/)\.agents/prompts/",
    r"(^|/)tools/default-branch$",
    r"(^|/)tools/perintah-cek$",
    r"(^|/)tools/(cek_|pindai_|bukti_review|jalankan_regresi|run_hook|sinkron_adapter|izin_pagar)",
]


def izin_sementara(jalur: str, cwd: str, alat_tulis: str, masukan: dict) -> bool:
    """User sedang mengizinkan ubahan berkas aturan di folder ini (tools/izin_pagar.py, 1.8.0). Galat = tetap bertanya."""
    try:
        alat = muat_teks(Path(root) / "tools" / "izin_pagar.py")
        return alat.diizinkan(jalur, cwd, [root, str(Path(__file__).resolve().parents[2])], alat_tulis, masukan)
    except BaseException:  # noqa: BLE001 - alat belum terpasang, rusak, atau menghentikan program sendiri (SystemExit)
        return False


PESAN_POLA = ("Pola pencarian menyasar berkas atau folder rahasia (AGENTS.md 19C). Boleh: persempit `path` atau `glob` ke yang dicari, "
              "mis. `src/**` atau `**/*.ts`; `.env.example` untuk NAMA variabel.")


def keluar_tolak(alasan: str) -> int:
    # `Boleh:` = ada bentuk aman; sama dengan `pesan_tolak` di guard_bash.py (1.7.3)
    lapor = "" if "Boleh:" in alasan else " Tidak ada bentuk lain yang boleh dicoba: berhenti dan lapor; hanya User yang bisa memutuskan."
    print(f"DITOLAK PAGAR AgentForge: {alasan}{lapor}", file=sys.stderr)
    return 2


def keluar_tanya(alasan: str) -> int:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": f"PAGAR AgentForge (butuh ACC): {alasan}",
        }
    }, ensure_ascii=False))
    return 0


def kumpulkan_jalur(tool: str, inp: dict) -> list[str]:
    jalur = []
    for kunci in ("file_path", "notebook_path", "path"):
        v = inp.get(kunci)
        if isinstance(v, str) and v:
            jalur.append(v)
    # Glob: field "pattern" adalah pola jalur. Grep: field "glob" adalah penyaring jalur
    # (field "pattern" milik Grep adalah regex isi, bukan jalur, jadi tidak diperiksa).
    kunci_pola = "pattern" if tool == "Glob" else "glob" if tool == "Grep" else None
    if kunci_pola:
        v = inp.get(kunci_pola)
        if isinstance(v, str) and v:
            jalur.append(v)
    return jalur


def folder_rahasia_sebagian(jalur: str) -> bool:
    """`deploy/secret*/**` = folder rahasia `deploy/secrets` (1.7.3, laporan Databeat). Glob dengan potongan harfiah di bawah 4 huruf
    (`*`, `s*`) terlalu umum, jadi tidak dihitung."""
    bagian = jalur.lower().split("/")
    for pola in DR.POLA_FOLDER_RAHASIA:
        p = pola.strip("/").split("/")
        jendela = [bagian[j:j + len(p)] for j in range(len(bagian) - len(p) + 1)]
        a = bagian.index("**") if "**" in bagian else len(p)
        if a < len(p) and len(bagian) > a + 2:  # `**/secret*/**`, `deploy/**/secret*/**`: `**` mewakili folder di antaranya
            jendela.append(bagian[:a] + p[a:-1] + [bagian[a + 1]])
        for kata in jendela:
            if all(map(fnmatch.fnmatchcase, p, kata)) and all(
                    max(map(len, re.split(r"\[[^\]]*\]|[*?]", k))) >= 4 for k, asli in zip(kata, p) if k != asli):
                return True
    return False


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # peluncur mengabaikan PYTHONIOENCODING (`-I`, 1.11.0)
    sys.stderr.reconfigure(encoding="utf-8")
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))  # UTF-8 eksplisit (Windows: bukan cp1252)
    tool = data.get("tool_name") or ""
    inp = data.get("tool_input") or {}
    if DR is None:
        return keluar_tolak(f"PAGAR GAGAL DIMUAT: {GALAT_DR}; pagar berkas tidak bisa memeriksa. "
                            "Perbaiki pagar dulu (lapor ke User).")

    DR.DASAR_NAMA_PENDEK[:] = [data.get("cwd") or os.getcwd()]  # nama pendek 8.3 (1.5.0 A)
    jalur = kumpulkan_jalur(tool, inp)
    if tool == "Grep" and jalur and inp.get("glob"):  # folder induk + glob ke folder rahasia di dalamnya (1.7.2)
        induk = jalur[0].replace("\\", "/").rstrip("/") if len(jalur) == 2 else "."
        for g in re.split(r"[\s,]+(?![^{]*\})", jalur[-1].replace("\\", "/")):
            m = re.search(r"\{([^{}]*)\}", g)
            for alt in ([g[:m.start()] + a + g[m.end():] for a in m.group(1).split(",")] if m else [g]):
                gabung = posixpath.normpath(f"{induk}/{re.sub(r'^(?:/|[*][*]/)+', '', alt)}")
                folder = re.sub(r"/[^/]*[*?\[].*$", "", gabung)
                if alt[:1] != "!" and (DR.adalah_folder_rahasia(folder) or DR.adalah_folder_rahasia(gabung) or DR.adalah_berkas_rahasia(gabung)
                                       or folder_rahasia_sebagian(gabung) or folder_rahasia_sebagian(posixpath.normpath(f"{induk}/{alt}"))):
                    return keluar_tolak(PESAN_POLA)
    for p in jalur:
        norm = p.replace("\\", "/")
        if norm and (tool not in ("Glob", "Grep") or not any(ch in norm for ch in "*?[{")):
            # Read/Edit/Write: SELALU dinormalkan (jalur berkarakter glob pun; review 6, B4)
            norm = posixpath.normpath(norm)  # `.agents/./hooks.json`, `.agents//hooks.json` (review 5, N8)
        if DR.adalah_berkas_rahasia(norm) or (tool == "Grep" and DR.adalah_folder_rahasia(norm)):
            return keluar_tolak(
                f"`{Path(norm).name}` ada di Daftar Rahasia (AGENTS.md 19C). Agent tidak membaca maupun "
                "mengubah isinya. Boleh: baca `.env.example` untuk NAMA variabel (templat tanpa nilai asli), atau dokumentasi "
                "konfigurasi proyek bila proyek menutup `.env.example`; yang harus diisi atau diubah, minta User mengisinya sendiri.")
        # Pola glob yang sengaja menyasar rahasia: "**/.env*", "*.env*", "*.key", "{.env,x}"
        if tool in ("Glob", "Grep"):
            calon = [norm]
            m = re.search(r"\{([^{}]*)\}", norm)
            if m:
                calon += [norm[:m.start()] + alt + norm[m.end():] for alt in m.group(1).split(",")]
            for c in calon:
                if DR.adalah_berkas_rahasia(c) or DR.glob_menyasar_rahasia(c) or \
                        re.search(r"(^|/)\*?\.env(\*|\.\*|$)|\*\.(pem|key|p12|pfx|jks|keystore)$", c, re.I):
                    return keluar_tolak(PESAN_POLA)
        if tool in TULIS:
            # Bentuk Win32 juga diperiksa: `AGENTS.md.`, `.git./config`, `settings.json::$DATA` (1.4.2 P1)
            varian = [norm, posixpath.normpath(DR.normalkan_nama_windows(norm) or ".")]
            # Nama pendek 8.3 (`.claude/SETTIN~1.JSO`, `CLAUDE~1/hooks`) diselesaikan ke nama panjang (1.5.0 A)
            varian += [v for b in DR.bentuk_panjang(norm) for v in (b, posixpath.normpath(DR.normalkan_nama_windows(b) or "."))]
            if any(re.search(r"(^|/)\.git/", v, re.IGNORECASE) for v in varian):  # `.GIT/` (review 1.4.2)
                return keluar_tolak("Menulis langsung ke folder `.git/` dilarang (AGENTS.md 34/36). Boleh: perintah git biasa untuk tujuan "
                                    "yang sama.")
            if any(re.search(r"(^|/)\.agentforge/izin_aturan\.json$", v, re.IGNORECASE) for v in varian):
                return keluar_tolak("Izin sementara milik User; hanya User yang membukanya, di terminal sendiri.")
            for pola in POLA_KONFIG_AGENT:
                if any(re.search(pola, v, re.IGNORECASE) for v in varian):  # Windows/macOS tidak peka huruf (review 6, B4)
                    if izin_sementara(norm, data.get("cwd") or os.getcwd(), tool, inp):
                        break
                    return keluar_tanya(
                        f"Mengubah `{norm}` = mengubah aturan atau pagar agent. Butuh ACC User beserta analisis "
                        "risiko (AGENTS.md 11; HANDOVER_PROTOCOL 4.4). Setelah diubah, jalankan "
                        "`python .claude/hooks/test_guards.py`. User yang mau meninggalkan laptop: izin sementara, lihat "
                        "CARA_PAKAI.md bagian \"Mau meninggalkan laptop\".")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except BaseException as e:  # fail-closed: galat pagar = alat ditahan
        print(f"PAGAR AgentForge galat ({type(e).__name__}); alat ditahan. Lapor ke User.", file=sys.stderr)
        sys.exit(2)
