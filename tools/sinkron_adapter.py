#!/usr/bin/env python3
"""Sinkronkan adapter Antigravity dari sumber Claude Code (AgentForge 1.0).

SATU sumber, dua platform: skill dan subagen ditulis SEKALI di `.claude/skills/` dan `.claude/agents/`.
Skrip ini membuat salinan berformat Antigravity di `.agents/skills/` dan `.agents/agents/`, supaya
keduanya tidak pernah berbeda isi (masalah utama bila kit dipisah per platform).

  python tools/sinkron_adapter.py          # tulis ulang salinan Antigravity
  python tools/sinkron_adapter.py --cek    # hanya periksa; exit 1 bila salinan tidak sama (dipakai uji)

Aturan: JANGAN mengedit `.agents/skills/` atau `.agents/agents/` langsung; edit sumbernya lalu jalankan skrip ini.
Mengubah skill/subagen = ACC User (pagar menanyakan), lalu jalankan `--cek` dan uji pagar.

Pemetaan (dokumentasi resmi antigravity.google/docs/skills dan /docs/subagents, dicek 23 Nov 2026):
- Skill: frontmatter `name`, `description`. Antigravity tidak punya `disable-model-invocation` atau
  `argument-hint`; skill yang khusus dipanggil User diberi kalimat penanda di description. `$ARGUMENTS` diganti
  teks yang ditulis User setelah perintah slash.
- Subagen: `name`, `description`, `tools` (nama alat Antigravity), `model` (inherit | flash | pro),
  `mainAgent: false`, `subagent: true`. Nama alat salah dapat membuat subagen macet, jadi hanya nama yang
  terdokumentasi dipakai.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_SKILL = ROOT / ".claude" / "skills"
SRC_AGENT = ROOT / ".claude" / "agents"
DST_SKILL = ROOT / ".agents" / "skills"
DST_AGENT = ROOT / ".agents" / "agents"

PETA_ALAT = {
    "Read": ["view_file"], "Grep": ["grep_search"], "Glob": ["find_by_name", "list_dir"],
    "Bash": ["run_command"], "Write": ["write_to_file"],
    "Edit": ["replace_file_content", "multi_replace_file_content"],
    "MultiEdit": ["multi_replace_file_content"],
}
SEMUA_ALAT = ["view_file", "grep_search", "find_by_name", "list_dir", "run_command", "write_to_file",
              "replace_file_content", "multi_replace_file_content"]
PETA_MODEL = {"opus": "pro", "sonnet": "inherit", "haiku": "flash"}


def pisah(teks: str, sumber: str = "") -> tuple[dict, str]:
    """Frontmatter SKALAR satu baris saja. Nilai multi-baris (`>`, `|`, daftar YAML) ditolak dengan pesan jelas,
    supaya tidak diterjemahkan diam-diam menjadi nilai yang salah (review 4, R1)."""
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", teks, re.S)
    if not m:
        return {}, teks
    fm = {}
    for baris in m.group(1).splitlines():
        if not baris.strip():
            continue
        if baris[:1] in (" ", "\t", "-") or ":" not in baris:
            raise SystemExit(f"{sumber}: frontmatter multi-baris/daftar tidak didukung (`{baris.strip()}`). "
                             "Tulis setiap nilai dalam satu baris, daftar alat dipisah koma.")
        k, v = baris.split(":", 1)
        if v.strip() in (">", "|", ">-", "|-", ">+", "|+"):
            raise SystemExit(f"{sumber}: nilai blok YAML (`{k.strip()}: {v.strip()}`) tidak didukung; tulis satu baris.")
        fm[k.strip()] = v.strip()
    return fm, m.group(2)


def kutip(s: str) -> str:
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "'\"":
        s = s[1:-1]
    return "'" + s.replace("'", "''") + "'"


def kepala(sumber: str) -> str:
    return (f"<!-- DIBUAT OTOMATIS dari `{sumber}` oleh `tools/sinkron_adapter.py`. Jangan diedit di sini;\n"
            f"     edit sumbernya lalu jalankan `python tools/sinkron_adapter.py`. -->\n\n")


def baca_sumber(src: Path) -> str:
    """Isi sumber dengan sebutan `model: opus` di teksnya diganti nama tingkat Antigravity (1.7.0)."""
    return re.sub(r"`model: (opus|sonnet|haiku)`", lambda m: f"`model: {PETA_MODEL[m[1]]}`", src.read_text(encoding="utf-8"))


def buat_skill(src: Path) -> str:
    fm, isi = pisah(baca_sumber(src), src.as_posix())
    nama = fm.get("name", src.parent.name).strip("'\"")
    desk = fm.get("description", "").strip().strip("'\"")
    if fm.get("disable-model-invocation", "").lower() == "true":
        desk += f" HANYA dipanggil User lewat /{nama}; agent tidak memanggilnya sendiri."
    isi = isi.replace("$ARGUMENTS", f"(teks yang User tulis setelah /{nama}; kosong bila tidak ada)")
    catatan = ("Catatan Antigravity: subagen dipanggil lewat `invoke_subagent` dengan nama di `.agents/agents/`; "
               "pagar ada di `.agents/hooks.json` (modul `platform-antigravity.md` bagian 51).\n\n")
    return (f"---\nname: {nama}\ndescription: {kutip(desk)}\n---\n" + kepala(src.relative_to(ROOT).as_posix())
            + catatan + isi.lstrip("\n"))


def peta(daftar: str, src: Path) -> list[str]:
    hasil: list[str] = []
    for t in [x.strip() for x in daftar.split(",") if x.strip()]:
        if t not in PETA_ALAT:
            if t in ("NotebookEdit", "WebFetch", "WebSearch", "Task", "Agent"):
                continue  # tidak punya padanan yang dipakai kit; tidak memberi alat apa pun
            raise SystemExit(f"Alat `{t}` di {src} belum punya padanan Antigravity; tambahkan ke PETA_ALAT.")
        hasil += [a for a in PETA_ALAT[t] if a not in hasil]
    return hasil


def buat_agent(src: Path) -> str:
    fm, isi = pisah(baca_sumber(src), src.as_posix())
    if not fm.get("name"):
        raise SystemExit(f"{src}: frontmatter `name` wajib ada.")
    alat = peta(fm["tools"], src) if "tools" in fm else list(SEMUA_ALAT)
    # disallowedTools selalu dikurangkan (agent tanpa `tools` tetapi dengan disallowedTools tidak boleh dapat semua alat)
    if fm.get("disallowedTools"):
        larang = set(peta(fm["disallowedTools"], src))
        if "Edit" in fm["disallowedTools"] or "MultiEdit" in fm["disallowedTools"]:
            larang |= {"replace_file_content", "multi_replace_file_content"}
        alat = [a for a in alat if a not in larang]
    model = PETA_MODEL.get(fm.get("model", "").strip(), "inherit")
    baris_alat = "\n".join(f"  - {a}" for a in alat)
    return (f"---\nname: {fm['name']}\ndescription: {kutip(fm.get('description', ''))}\ntools:\n{baris_alat}\n"
            f"mainAgent: false\nsubagent: true\nmodel: {model}\n---\n" + kepala(src.relative_to(ROOT).as_posix())
            + isi.lstrip("\n"))


def rencana() -> dict[Path, str]:
    out = {}
    for s in sorted(SRC_SKILL.glob("*/SKILL.md")):
        out[DST_SKILL / s.parent.name / "SKILL.md"] = buat_skill(s)
    for a in sorted(SRC_AGENT.glob("*.md")):
        out[DST_AGENT / a.name] = buat_agent(a)
    return out


def main() -> int:
    cek = "--cek" in sys.argv[1:]
    target = rencana()
    tanpa_sumber = [p for d in (DST_SKILL, DST_AGENT) if d.exists()
                    for p in (d.glob("*/SKILL.md") if d == DST_SKILL else d.glob("*.md")) if p not in target]
    # Hanya salinan buatan alat ini (berkepala "DIBUAT OTOMATIS ... sinkron_adapter.py") yang dianggap yatim.
    # Skill/agen pihak ketiga (mis. dari ESSENTIAL_STACK) bukan milik kit: dilaporkan sebagai INFO, bukan kegagalan.
    yatim, pihak_ketiga = [], []
    for p in tanpa_sumber:
        try:
            kepala_berkas = p.read_text(encoding="utf-8", errors="replace")[:3000]
        except OSError:
            kepala_berkas = ""
        (yatim if "DIBUAT OTOMATIS dari" in kepala_berkas and "tools/sinkron_adapter.py" in kepala_berkas else pihak_ketiga).append(p)
    beda = [p for p, isi in target.items() if not p.is_file() or p.read_text(encoding="utf-8") != isi]
    if cek:
        for p in beda:
            print(f"TIDAK SAMA: {p.relative_to(ROOT).as_posix()}")
        for p in yatim:
            print(f"TANPA SUMBER: {p.relative_to(ROOT).as_posix()}")
        if pihak_ketiga:
            print(f"INFO: {len(pihak_ketiga)} skill/agen pihak ketiga di folder adapter (bukan milik kit, tidak diperiksa).")
        ok = not beda and not yatim
        print(f"RINGKASAN: {'SINKRON' if ok else 'BELUM SINKRON'} ({len(target)} berkas adapter).")
        return 0 if ok else 1
    for p in beda:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(target[p], encoding="utf-8", newline="\n")
    for p in yatim:
        print(f"PERINGATAN: {p.relative_to(ROOT).as_posix()} tidak punya sumber; hapus manual bila memang usang.")
    print(f"RINGKASAN: {len(beda)} berkas ditulis, {len(target) - len(beda)} sudah sama.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
