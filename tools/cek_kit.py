#!/usr/bin/env python3
"""Pemeriksa otomatis AgentForge: aturan yang DIPAKSA, bukan hanya ditulis (AgentForge 1.2).

    python tools/cek_kit.py --kit     di folder KIT (CI kit, sebelum rilis): rujukan + ukuran + aturan kunci
    python tools/cek_kit.py           di PROYEK (KIT_UPDATE langkah 6/8B, /mulai-sesi): ukuran + status pengaturan
    python tools/cek_kit.py --uji     uji mandiri

Pemeriksaan:
  RUJUKAN  (kit)     setiap jalur kit yang disebut dalam `backtick` harus ada (satu aturan satu tempat).
  UKURAN   (keduanya) AGENTS.md dan tiap modul .agents/rules/*.md <= 24.000 byte (batas Antigravity); total AGENTS.md
                     + modul always_on <= 60.000 byte. PERINGATAN di 90% supaya dipecah sebelum terpotong.
  ATURAN   (kit)     daftar ATURAN_KUNCI di bawah: kalimat yang menyalahi keputusan User ditolak di berkas mana pun.
  PROYEK   (proyek)  identitas proyek terisi, git hook aktif, perintah-cek ada, status pengaturan kit tercatat.
Exit 0 = lulus (peringatan boleh ada), 1 = ada GAGAL. Hanya pustaka standar.
"""
from __future__ import annotations

import argparse
import re
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

BATAS_BERKAS = 24000
BATAS_TOTAL = 60000
# Jatah kit sendiri: sisa 15.000 byte untuk proyek (proyek-identitas + modul proyek-* always_on). Kit yang lebih besar
# dari ini GAGAL di mode --kit supaya proyek tidak kehabisan ruang (laporan Databeat 26 Nov 2026).
BATAS_KIT_ALWAYS_ON = BATAS_TOTAL - 15000
AMBANG = 0.9

# ---- RUJUKAN -------------------------------------------------------------------------------------------------
DIPERIKSA = ["*.md", "*.txt", ".agents/**/*.md", ".claude/**/*.md", "templates/**/*.md"]
LEWATI_RUJUKAN = {"CHANGELOG.md", "RESOURCES.md"}  # riwayat dan katalog boleh menyebut berkas lama/luar
AWALAN = (".agents/", ".claude/", "tools/", "templates/", "playbook/")
ROOT_BERKAS = re.compile(r"^[A-Z][A-Z_]+(_ver\.claude)?\.(md|txt)$")
ALIAS = {".agents/HANDOVER_PROTOCOL.md": "HANDOVER_PROTOCOL.md", ".agents/init_prompt.txt": "init_prompt.txt",
         "docs/standards/pagar_proyek.contoh.py": "templates/pagar_proyek.contoh.py",
         "docs/standards/laporan.md": "templates/laporan.md"}
# Berkas yang DIBUAT di proyek (bukan bagian kit), jadi wajar tidak ada di folder kit.
MILIK_PROYEK = {"PROJECT.md", "SPRINT_LOG.md", "HANDOVER.md", "GEMINI.md", "README.md", "TECH_DEBT.md", "OPERATIONS.md",
                "THREAT_MODEL.md", "SECURITY.md", "DESIGN.md", "KAMUS.md", "SKILL.md", "ASAL-PEMASANGAN.txt",
                "SOFTWARE_ENGINEERING_PLAYBOOK.md", "tools/perintah-cek", "tools/default-branch",
                ".claude/settings.local.json", ".claude/hooks/pagar_proyek.py", ".claude/hooks/pagar_proyek_daftar.txt",
                ".claude/hooks/test_pagar_proyek.py", "tools/daftar_rahasia_proyek.py",
                ".agents/mcp_config.json", ".agents/workflows", ".agents/rules/ponytail.md", ".agents/hooks/.stop_state.json"}

# ---- ATURAN KUNCI (keputusan User; satu baris = satu aturan yang dipaksa) ------------------------------------
# (kode, keterangan, regex pelanggaran, berkas yang dikecualikan)
LUAR_ATURAN = ("CHANGELOG.md", "RESOURCES.md", "playbook/", "tools/cek_kit.py")
ATURAN_KUNCI = [
    ("HIGH-MANDIRI", "task HIGH dikerjakan mandiri + review wajib; hanya CRITICAL/daftar 11 yang menunggu ACC (25 Nov 2026)",
     re.compile(r"\bHIGH\b(?:/CRITICAL)?[^\n.]{0,80}\btunggu ACC", re.I), LUAR_ATURAN),
    ("BATAS-SUBAGEN", "batas mutlak subagen paralel = 10 (25 Nov 2026)",
     re.compile(r"(?:maks(?:imal|imum)?\.?|batas mutlak)\s*(?!10\b)\d+\s*subagen", re.I), LUAR_ATURAN),
    ("PLATFORM", "platform agent hanya Claude Code dan Antigravity; Cursor/Copilot dihapus (26 Nov 2026)",
     re.compile(r"\b(?:Cursor|Copilot)\b|cursorrules|copilot-instructions|windsurf", re.I),
     ("CHANGELOG.md", "RESOURCES.md", "tools/cek_kit.py", "ESSENTIAL_STACK.md")),
    ("SATU-BERKAS", "struktur standar wajib; opsi 'AGENTS.md tetap satu berkas' dihapus (26 Nov 2026)",
     re.compile(r"opsi \(a\) 1D|SAMPAI HABIS"), LUAR_ATURAN + (".agents/hooks/test_antigravity.py",)),
    ("INTI-19E-23B", "19E dan 23B ada di standar-rekayasa.md, bukan inti always_on (26 Nov 2026)",
     re.compile(r"\b(?:14-19F|22B-45|14 SAMPAI 19F|22B SAMPAI 45(?!,? KECUALI))\b(?![^\n]{0,12}kecuali)"), LUAR_ATURAN),
    ("NAMA-PROYEK-DI-KIT", "nama proyek hanya di proyek-identitas.md, bukan di AGENTS.md/init_prompt (26 Nov 2026)",
     re.compile(r"\[NAMA PROYEK\]"), LUAR_ATURAN + (".agents/rules/proyek-identitas.md", "README.md", "TASKS.md",
                                                   "templates/OPERATIONS.md", "tools/cek_kit.py")),
]
# Model subagen (modul delegasi-dan-subagen, keputusan User 25 Nov 2026).
MODEL_SUBAGEN = {"independent-reviewer": "sonnet", "worker-kuat": "sonnet", "worker": "sonnet",
                 "specialist-security": "opus", "pencari": "haiku", "worker-ringan": "haiku"}
VAR_MODEL_SUBAGEN = ("CLAUDE_CODE_SUBAGENT_MODEL", "CLAUDE_CODE_SUBAGENT_MODEL_FORCE")
LINGKUNGAN_UJI: dict | None = None  # --uji: {} supaya variabel lingkungan mesin penguji tidak memengaruhi hasil


class Hasil:
    def __init__(self) -> None:
        self.gagal: list[str] = []
        self.peringatan: list[str] = []
        self.lulus: list[str] = []


def _md_kit(root: Path):
    for pola in DIPERIKSA:
        for p in root.glob(pola):
            if p.is_file():
                yield p


def cek_rujukan(root: Path, h: Hasil) -> None:
    def ada(t: str):
        t = ALIAS.get(t, t)
        if t.startswith("docs/standards/templat-manusia"):  # PETA_ROOT banding_kit: templates/manusia -> sini
            t = "templates/manusia" + t[len("docs/standards/templat-manusia"):]
        elif t.startswith("docs/standards/"):
            t = t[len("docs/standards/"):]
        elif not t.startswith(AWALAN) and not ROOT_BERKAS.match(t):
            return None
        t = t.split("#", 1)[0].rstrip("/")
        if t in MILIK_PROYEK:
            return None
        return (root / t).exists()

    n = 0
    for p in sorted(set(_md_kit(root))):
        rel = p.relative_to(root).as_posix()
        if p.name in LEWATI_RUJUKAN or rel.startswith("playbook/"):
            continue
        n += 1
        for m in re.finditer(r"`([^`\s]+)`", p.read_text(encoding="utf-8", errors="replace")):
            t = m.group(1).strip().rstrip(".,;:)")
            if any(c in t for c in "<>*{}$[]|") or "://" in t:
                continue
            if ada(t) is False:
                h.gagal.append(f"RUJUKAN {rel}: `{t}` tidak ada")
    h.lulus.append(f"RUJUKAN: {n} berkas diperiksa")


def _always_on(p: Path) -> bool:
    return p.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n").startswith("---\ntrigger: always_on")


def cek_ukuran(root: Path, h: Hasil, mode_kit: bool = False) -> None:
    berkas = [root / "AGENTS.md"] + sorted((root / ".agents" / "rules").glob("*.md"))
    total = 0
    for p in berkas:
        if not p.is_file():
            continue
        n = len(p.read_bytes())
        rel = p.relative_to(root).as_posix()
        if p.name == "AGENTS.md" or _always_on(p):
            total += n
        if n > BATAS_BERKAS:
            h.gagal.append(f"UKURAN {rel}: {n} byte > {BATAS_BERKAS} (dipotong Antigravity; pecah ke modul)")
        elif n >= BATAS_BERKAS * AMBANG:
            h.peringatan.append(f"UKURAN {rel}: {n} byte (>= 90% batas {BATAS_BERKAS}); pecah sebelum penuh")
    if total > BATAS_TOTAL:
        h.gagal.append(f"UKURAN total AGENTS.md + modul always_on: {total} byte > {BATAS_TOTAL}")
    elif total >= BATAS_TOTAL * AMBANG:
        h.peringatan.append(f"UKURAN total AGENTS.md + modul always_on: {total} byte (>= 90% batas {BATAS_TOTAL})")
    if mode_kit and total > BATAS_KIT_ALWAYS_ON:
        h.gagal.append(f"UKURAN kit: always_on {total} byte > jatah kit {BATAS_KIT_ALWAYS_ON}; proyek harus punya sisa "
                       f"minimal {BATAS_TOTAL - BATAS_KIT_ALWAYS_ON} byte (rampingkan inti atau pindahkan ke modul model_decision)")
    h.lulus.append(f"UKURAN: {len(berkas)} berkas, total always_on {total} byte, sisa untuk proyek {BATAS_TOTAL - total} byte")


def cek_aturan(root: Path, h: Hasil) -> None:
    berkas = sorted({p for p in list(_md_kit(root)) + list(root.glob("playbook/*.md")) + list(root.glob("tools/*.py")) + list(root.glob(".agents/**/*.py"))
                     + list(root.glob(".claude/**/*.py")) if p.is_file()})
    for kode, ket, pola, kecuali in ATURAN_KUNCI:
        for p in berkas:
            rel = p.relative_to(root).as_posix()
            if any(rel == k or rel.startswith(k) for k in kecuali if k.endswith("/")) or rel in kecuali:
                continue
            for i, baris in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if pola.search(baris):
                    h.gagal.append(f"ATURAN {kode} {rel}:{i}: menyalahi \"{ket}\"")
    for nama, model in MODEL_SUBAGEN.items():
        p = root / ".claude" / "agents" / f"{nama}.md"
        if not p.is_file():
            h.gagal.append(f"ATURAN MODEL: .claude/agents/{nama}.md tidak ada")
            continue
        m = re.search(r"^model:\s*(\S+)", p.read_text(encoding="utf-8"), re.M)
        if not m or m.group(1) != model:
            h.gagal.append(f"ATURAN MODEL: {nama} harus model {model} (tertulis: {m.group(1) if m else '-'})")
    ver = (root / ".agentforge-version").read_text(encoding="utf-8").strip() if (root / ".agentforge-version").is_file() else ""
    cl = root / "CHANGELOG.md"
    if cl.is_file():
        m = re.search(r"^## AgentForge (\S+)", cl.read_text(encoding="utf-8"), re.M)
        if not m or m.group(1) != ver:
            h.gagal.append(f"ATURAN VERSI: .agentforge-version ({ver or '-'}) beda dengan rilis teratas CHANGELOG "
                           f"({m.group(1) if m else '-'})")
    h.lulus.append(f"ATURAN: {len(ATURAN_KUNCI)} aturan kunci + model subagen + versi")


def cek_templat_docs(root: Path, h: Hasil) -> None:
    """PERINGATAN (bukan GAGAL) bila docs/DATABASE.md atau docs/CODE.md masih memuat isian templat (temuan Databeat 1.3.0)."""
    for nama in ("DATABASE.md", "CODE.md"):
        f = root / "docs" / nama
        if not f.is_file():
            continue
        isi = f.read_text(encoding="utf-8", errors="replace")
        n = isi.count("`[mis.") + isi.count("`[...]`")  # hanya slot templat berkutip balik; kode nyata (params![...]) bukan slot
        if n:
            h.peringatan.append(f"PROYEK: docs/{nama} masih memuat {n} isian templat (`[mis.` / `[...]`); isi dari kode nyata "
                                "atau tulis \"Tidak berlaku: <alasan>\"")


def cek_versi_di_project(root: Path, h: Hasil) -> None:
    """PERINGATAN bila baris "Versi kit" di docs/PROJECT.md tidak memuat versi dari .agentforge-version (temuan
    Databeat 1.3.1: pembaruan kit lupa mengubah catatan versi di PROJECT.md)."""
    v = root / ".agentforge-version"
    p = root / "docs" / "PROJECT.md"
    if not v.is_file() or not p.is_file():
        return
    versi = v.read_text(encoding="utf-8", errors="replace").strip()
    # Hanya baris berlabel "Versi kit:" (boleh diawali "- " atau "**"), bukan kalimat yang sekadar menyebut "versi kit"
    # (temuan Databeat 1.3.2: kalimat pengantar di baris 4 membuat peringatan tidak pernah hilang).
    # Label yang dikenali: "Versi kit" dan "Versi AI Starter Kit" (istilah lama di PROMPT_PROYEK_BARU/T011), sebagai
    # baris berlabel (`Versi kit:`, `- **Versi kit**:`) atau baris tabel (`| **Versi AI Starter Kit** | ... |`).
    label = r"versi (?:kit|ai starter kit)"
    pola = (rf"^\s*(?:[-*]\s+)?(?:\*\*)?{label}(?:\*\*)?\s*:", rf"^\s*\|\s*(?:\*\*)?{label}(?:\*\*)?\s*\|")
    baris = [ln for ln in p.read_text(encoding="utf-8", errors="replace").splitlines()
             if any(re.match(x, ln, re.IGNORECASE) for x in pola)]
    if not baris:
        h.peringatan.append("PROYEK: docs/PROJECT.md tidak punya baris berlabel \"Versi kit:\" (atau baris tabel "
                            "\"| Versi kit |\"); tambahkan supaya versi kit proyek tercatat dan bisa diperiksa")
        return
    if versi and not any(versi in re.findall(r"\d+\.\d+(?:\.\d+)?", ln) for ln in baris):
        h.peringatan.append(f"PROYEK: docs/PROJECT.md baris \"Versi kit:\" tidak memuat {versi} (isi .agentforge-version); "
                            "perbarui catatannya setelah pembaruan kit")


def akar_repo_utama(root: Path) -> Path:
    """Folder repo utama, juga bila dijalankan dari worktree (git rev-parse --git-common-dir). Bukan repo: root."""
    try:
        r = subprocess.run(["git", "-C", str(root), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                           capture_output=True, text=True, timeout=20)
        if r.returncode == 0 and r.stdout.strip():
            g = Path(r.stdout.strip())
            return g.parent if g.name == ".git" else root
    except Exception:  # noqa: BLE001
        pass
    return root


def cek_workspace_dan_versi_aplikasi(root: Path, h: Hasil) -> None:
    """PERINGATAN (1.4.0): folder ../<repo>-workspace belum ada, atau PROJECT.md tanpa baris "Versi aplikasi:".
    Dari worktree (1.4.1): workspace milik repo utama, sama dengan siapkan_workspace.py."""
    utama = akar_repo_utama(root)
    ws = utama.parent / f"{utama.name.lower()}-workspace"
    if not ws.is_dir():
        h.peringatan.append(f"PROYEK: folder workspace {ws.name} belum ada di samping repo (modul dokumentasi-dan-laporan "
                            "29 G); jalankan `python tools/siapkan_workspace.py`")
    p = root / "docs" / "PROJECT.md"
    if p.is_file() and not re.search(r"^\s*(?:[-*|]\s*)?(?:\*\*)?versi aplikasi(?:\*\*)?\s*[:|]",
                                     p.read_text(encoding="utf-8", errors="replace"), re.IGNORECASE | re.MULTILINE):
        h.peringatan.append("PROYEK: docs/PROJECT.md belum punya baris \"Versi aplikasi: x.y.z\" (modul siklus-hidup-proyek 50 D3)")


def cek_proyek(root: Path, h: Hasil) -> None:
    cek_templat_docs(root, h)
    cek_versi_di_project(root, h)
    cek_workspace_dan_versi_aplikasi(root, h)
    ident = root / ".agents" / "rules" / "proyek-identitas.md"
    if not ident.is_file():
        h.gagal.append("PROYEK: .agents/rules/proyek-identitas.md belum ada (salin templat kit lalu isi)")
    else:
        isi = ident.read_text(encoding="utf-8", errors="replace")
        if "[NAMA PROYEK]" in isi:
            h.gagal.append("PROYEK: proyek-identitas.md masih berisi placeholder [NAMA PROYEK]")
        diimpor = set()
        pagar_kode = ""  # pembuka blok kode yang aktif (``` atau ~~~); blok hanya ditutup pagar sejenis
        for baris in isi.splitlines():
            b0 = baris.lstrip()
            pagar = "```" if b0.startswith("```") else ("~~~" if b0.startswith("~~~") else "")
            if pagar and (not pagar_kode or pagar == pagar_kode):
                pagar_kode = "" if pagar_kode else pagar
                continue
            if pagar_kode:
                continue  # Claude Code tidak mengimpor `@berkas` di dalam blok kode
            baris = re.sub(r"`[^`]*`", "", baris)  # ...dan tidak di dalam kode sebaris
            # Import = token `@jalur.md` di mana saja pada baris (butir daftar, atau diikuti catatan seperti `@x.md (catatan)`)
            for m_imp in re.finditer(r"(?<![\w`@])@([\w./\\-]+\.md)(?![\w])", baris):
                b = "@" + m_imp.group(1)
                tujuan = ident.parent / m_imp.group(1)
                diimpor.add(tujuan.resolve())
                if not tujuan.is_file():
                    h.gagal.append(f"PROYEK: import `{b}` di proyek-identitas.md tidak menunjuk berkas yang ada (jalur "
                                   "relatif terhadap .agents/rules/, mis. `@proyek-x.md`)")
        for m in sorted(ident.parent.glob("proyek-*.md")):
            if m.name != "proyek-identitas.md" and _always_on(m) and m.resolve() not in diimpor:
                h.gagal.append(f"PROYEK: modul always_on `{m.name}` belum diimpor di proyek-identitas.md (tambahkan baris "
                               f"`@{m.name}`; tanpa itu Claude Code tidak memuatnya)")
    drp = root / "tools" / "daftar_rahasia_proyek.py"
    if drp.is_file():
        try:
            sys.path.insert(0, str(root / "tools"))
            import daftar_rahasia as DR  # noqa: N812
            tambahan = DR.baca_tambahan_proyek(str(drp))
            h.lulus.append("PROYEK: daftar_rahasia_proyek.py menambah " +
                           ", ".join(f"{k} {len(v)}" for k, v in tambahan.items()))
        except Exception as e:  # noqa: BLE001
            h.gagal.append(f"PROYEK: tools/daftar_rahasia_proyek.py tidak sah: {e}")
    if not (root / ".agentforge-version").is_file():
        h.gagal.append("PROYEK: .agentforge-version tidak ada")
    if not (root / "tools" / "perintah-cek").is_file():
        h.gagal.append("PROYEK: tools/perintah-cek belum dibuat (KIT_UPDATE.md 8B butir 3)")
    r = subprocess.run(["git", "config", "core.hooksPath"], cwd=root, capture_output=True, text=True)
    if r.stdout.strip() != "tools/git-hooks":
        h.gagal.append("PROYEK: git hook belum aktif (git config core.hooksPath harus tools/git-hooks; 8B butir 2)")
    pj = root / "docs" / "PROJECT.md"
    if not pj.is_file() or "Status pengaturan kit" not in pj.read_text(encoding="utf-8", errors="replace"):
        h.gagal.append("PROYEK: docs/PROJECT.md belum punya bagian \"Status pengaturan kit\" (KIT_UPDATE.md 8B)")
    h.lulus.append("PROYEK: identitas, versi, perintah-cek, git hook, status pengaturan")


def cek_model_paksa(root: Path, h: Hasil, lingkungan: dict | None = None) -> None:
    """Model per subagen (tabel bagian 43) tidak boleh ditimpa massal. CLAUDE_CODE_SUBAGENT_MODEL_FORCE di
    `.claude/settings.json` menimpa `model:` setiap subagen -> GAGAL; dari lingkungan mesin atau tanpa FORCE ->
    PERINGATAN (AgentForge 1.4.0)."""
    env = {}
    f = root / ".claude" / "settings.json"
    if f.is_file():
        try:
            env = json.loads(f.read_text(encoding="utf-8")).get("env") or {}
        except (ValueError, AttributeError):
            env = {}
    if env.get("CLAUDE_CODE_SUBAGENT_MODEL_FORCE"):
        h.gagal.append("MODEL: .claude/settings.json memasang CLAUDE_CODE_SUBAGENT_MODEL_FORCE; ini menimpa model setiap "
                       "subagen (tabel bagian 43). Hapus dari env.")
    elif env.get("CLAUDE_CODE_SUBAGENT_MODEL"):
        h.peringatan.append("MODEL: .claude/settings.json memasang CLAUDE_CODE_SUBAGENT_MODEL; subagen tanpa `model:` "
                            "dan subagen bawaan ikut model ini. Pastikan disengaja.")
    lingkungan = os.environ if lingkungan is None else lingkungan
    ada = [v for v in VAR_MODEL_SUBAGEN if lingkungan.get(v)]
    if ada:
        h.peringatan.append(f"MODEL: variabel lingkungan {', '.join(ada)} terpasang di mesin ini; "
                            "dengan FORCE, model per subagen diabaikan Claude Code.")


def jalankan(root: Path, mode_kit: bool, lingkungan: dict | None = None) -> Hasil:
    h = Hasil()
    cek_model_paksa(root, h, LINGKUNGAN_UJI if lingkungan is None else lingkungan)
    cek_ukuran(root, h, mode_kit)
    if mode_kit:
        cek_rujukan(root, h)
        cek_aturan(root, h)
    else:
        cek_proyek(root, h)
    return h


def cetak(h: Hasil) -> int:
    for x in h.gagal:
        print(f"GAGAL       {x}")
    for x in h.peringatan:
        print(f"PERINGATAN  {x}")
    for x in h.lulus:
        print(f"diperiksa   {x}")
    print(f"RINGKASAN: {'LULUS' if not h.gagal else f'{len(h.gagal)} GAGAL'}"
          f"{f', {len(h.peringatan)} peringatan' if h.peringatan else ''}.")
    return 1 if h.gagal else 0


def uji() -> int:
    global LINGKUNGAN_UJI
    LINGKUNGAN_UJI = {}
    kasus = []
    with tempfile.TemporaryDirectory() as t:
        r = Path(t)
        (r / ".agents" / "rules").mkdir(parents=True)
        (r / ".claude" / "agents").mkdir(parents=True)
        for nama, model in MODEL_SUBAGEN.items():
            (r / ".claude" / "agents" / f"{nama}.md").write_text(f"---\nname: {nama}\nmodel: {model}\n---\n", encoding="utf-8")
        (r / ".agentforge-version").write_text("9.9\n", encoding="utf-8")
        (r / "CHANGELOG.md").write_text("## AgentForge 9.9 - x\n", encoding="utf-8")
        (r / "AGENTS.md").write_text("Lihat `tools/ada.py`.\nTask HIGH: kerjakan mandiri.\n", encoding="utf-8")
        (r / "tools").mkdir()
        (r / "tools" / "ada.py").write_text("x = 1\n", encoding="utf-8")
        kasus.append(("kit bersih -> LULUS", not jalankan(r, True).gagal))
        (r / ".claude" / "settings.json").write_text(json.dumps({"env": {"CLAUDE_CODE_SUBAGENT_MODEL": "haiku",
                                                                        "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"}}),
                                                      encoding="utf-8")
        kasus.append(("settings.json memaksa model semua subagen -> GAGAL MODEL",
                      any("SUBAGENT_MODEL_FORCE" in x for x in jalankan(r, True).gagal)))
        (r / ".claude" / "settings.json").write_text("{}", encoding="utf-8")
        kasus.append(("variabel lingkungan FORCE di mesin -> PERINGATAN, bukan GAGAL",
                      any("variabel lingkungan" in x for x in jalankan(r, True, {"CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"}).peringatan)
                      and not any("MODEL" in x for x in jalankan(r, True, {"CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"}).gagal)))
        (r / ".claude" / "settings.json").unlink()
        (r / "AGENTS.md").write_text("Lihat `tools/hilang.py`.\n", encoding="utf-8")
        kasus.append(("rujukan rusak -> GAGAL", any("RUJUKAN" in x for x in jalankan(r, True).gagal)))
        (r / "AGENTS.md").write_text("Task HIGH/CRITICAL: plan mode, tunggu ACC User.\n", encoding="utf-8")
        kasus.append(("HIGH tunggu ACC -> GAGAL", any("HIGH-MANDIRI" in x for x in jalankan(r, True).gagal)))
        (r / "AGENTS.md").write_text("Task CRITICAL: plan mode, tunggu ACC User.\n", encoding="utf-8")
        kasus.append(("CRITICAL tunggu ACC -> lolos", not jalankan(r, True).gagal))
        (r / "AGENTS.md").write_text("Pakai maksimal 5 subagen.\n", encoding="utf-8")
        kasus.append(("batas subagen selain 10 -> GAGAL", any("BATAS-SUBAGEN" in x for x in jalankan(r, True).gagal)))
        (r / "AGENTS.md").write_text("Batas mutlak 10 subagen.\n", encoding="utf-8")
        kasus.append(("batas 10 -> lolos", not jalankan(r, True).gagal))
        (r / "AGENTS.md").write_text("Pindah ke Cursor bila kuota habis.\n", encoding="utf-8")
        kasus.append(("platform Cursor -> GAGAL", any("PLATFORM" in x for x in jalankan(r, True).gagal)))
        (r / "AGENTS.md").write_text("Adapter: `.cursorrules`.\n", encoding="utf-8")
        kasus.append(("adapter .cursorrules -> GAGAL", any("PLATFORM" in x for x in jalankan(r, True).gagal)))
        (r / "AGENTS.md").write_text("Proyek [NAMA PROYEK].\n", encoding="utf-8")
        kasus.append(("nama proyek di AGENTS.md -> GAGAL", any("NAMA-PROYEK" in x for x in jalankan(r, True).gagal)))
        (r / "AGENTS.md").write_text("Inti 14-19F dan 22B-45 selalu dibaca.\n", encoding="utf-8")
        kasus.append(("rentang inti lama 14-19F -> GAGAL", any("INTI-19E-23B" in x for x in jalankan(r, True).gagal)))
        (r / "AGENTS.md").write_text("# BAGIAN INTI LAINNYA (14 SAMPAI 19F, DAN 22B SAMPAI 45)\n", encoding="utf-8")
        kasus.append(("judul rentang inti lama '14 SAMPAI 19F' -> GAGAL", any("INTI-19E-23B" in x for x in jalankan(r, True).gagal)))
        (r / "AGENTS.md").write_text("# BAGIAN INTI LAINNYA (14 SAMPAI 19D DAN 19F; 22B SAMPAI 45 KECUALI 23B)\n", encoding="utf-8")
        kasus.append(("judul rentang inti baru -> tidak melanggar", not any("INTI-19E-23B" in x for x in jalankan(r, True).gagal)))
        (r / "AGENTS.md").write_text("ok\n", encoding="utf-8")
        (r / ".claude" / "agents" / "worker-kuat.md").write_text("---\nmodel: opus\n---\n", encoding="utf-8")
        kasus.append(("model subagen salah -> GAGAL", any("MODEL" in x for x in jalankan(r, True).gagal)))
        (r / ".claude" / "agents" / "worker-kuat.md").write_text("---\nmodel: sonnet\n---\n", encoding="utf-8")
        (r / ".agentforge-version").write_text("9.8\n", encoding="utf-8")
        kasus.append(("versi beda CHANGELOG -> GAGAL", any("VERSI" in x for x in jalankan(r, True).gagal)))
        (r / ".agentforge-version").write_text("9.9\n", encoding="utf-8")
        (r / ".agents" / "rules" / "m.md").write_text("---\ntrigger: always_on\n---\n" + "x" * 22000, encoding="utf-8")
        h = jalankan(r, True)
        kasus.append(("modul 22.000 byte -> PERINGATAN, bukan GAGAL", h.peringatan and not h.gagal))
        (r / ".agents" / "rules" / "m.md").write_text("---\ntrigger: always_on\n---\n" + "x" * 25000, encoding="utf-8")
        kasus.append(("modul > 24.000 byte -> GAGAL", any("UKURAN" in x for x in jalankan(r, True).gagal)))
        (r / ".agents" / "rules" / "m.md").unlink()
        for i in range(2):
            (r / ".agents" / "rules" / f"k{i}.md").write_text("---\ntrigger: always_on\n---\n" + "x" * 23000, encoding="utf-8")
        kasus.append(("kit always_on 46.000 byte -> GAGAL jatah kit (mode --kit)",
                      any("jatah kit" in x for x in jalankan(r, True).gagal)))
        kasus.append(("46.000 byte di proyek -> tidak melanggar jatah kit (batas total 60.000)",
                      not any("jatah kit" in x for x in jalankan(r, False).gagal)))
        for i in range(2):
            (r / ".agents" / "rules" / f"k{i}.md").unlink()
        for i in range(3):
            (r / ".agents" / "rules" / f"t{i}.md").write_text("---\ntrigger: always_on\n---\n" + "x" * 20500, encoding="utf-8")
        kasus.append(("total always_on > 60.000 -> GAGAL", any("total" in x for x in jalankan(r, True).gagal)))
        for i in range(3):
            (r / ".agents" / "rules" / f"t{i}.md").unlink()
        subprocess.run(["git", "init", "-q"], cwd=r, capture_output=True)
        hp = jalankan(r, False)
        kasus.append(("proyek belum diatur -> GAGAL identitas, perintah-cek, git hook, status",
                      sum(1 for x in hp.gagal if x.startswith("PROYEK")) == 4))
        (r / ".agents" / "rules" / "proyek-identitas.md").write_text("- Nama proyek: Uji\n", encoding="utf-8")
        (r / "tools" / "perintah-cek").write_text("true\n", encoding="utf-8")
        subprocess.run(["git", "config", "core.hooksPath", "tools/git-hooks"], cwd=r, capture_output=True)
        (r / "docs").mkdir()
        (r / "docs" / "PROJECT.md").write_text("## Status pengaturan kit\n", encoding="utf-8")
        kasus.append(("proyek lengkap -> LULUS", not jalankan(r, False).gagal))
        (r / ".agents" / "rules" / "proyek-identitas.md").write_text("- Nama proyek: Uji\n@.agents/rules/proyek-x.md\n",
                                                                     encoding="utf-8")
        (r / ".agents" / "rules" / "proyek-x.md").write_text("x\n", encoding="utf-8")
        kasus.append(("import jalur dari root (salah) -> GAGAL", any("import" in x for x in jalankan(r, False).gagal)))
        (r / ".agents" / "rules" / "proyek-identitas.md").write_text("- Nama proyek: Uji\n@proyek-x.md\n", encoding="utf-8")
        kasus.append(("import jalur relatif -> LULUS", not jalankan(r, False).gagal))
        (r / ".agents" / "rules" / "proyek-y.md").write_text("---\ntrigger: always_on\n---\nx\n", encoding="utf-8")
        kasus.append(("modul proyek always_on tanpa import -> GAGAL", any("belum diimpor" in x for x in jalankan(r, False).gagal)))
        (r / ".agents" / "rules" / "proyek-y.md").write_text("---\ntrigger: model_decision\n---\nx\n", encoding="utf-8")
        kasus.append(("modul proyek model_decision tanpa import -> lolos", not jalankan(r, False).gagal))
        (r / ".agents" / "rules" / "proyek-y.md").write_text("---\ntrigger: always_on\n---\nx\n", encoding="utf-8")
        (r / ".agents" / "rules" / "proyek-identitas.md").write_text(
            "- Nama proyek: Uji\n@proyek-x.md\n\nDaftar modul proyek:\n- @proyek-y.md\n", encoding="utf-8")
        kasus.append(("import sebagai butir daftar (- @proyek-y.md) dikenali -> LULUS", not jalankan(r, False).gagal))
        (r / ".agents" / "rules" / "proyek-identitas.md").write_text(
            "- Nama proyek: Uji\n@proyek-x.md (catatan: modul struktur)\nLihat juga @proyek-y.md untuk aturan lain.\n", encoding="utf-8")
        kasus.append(("import dengan catatan di baris yang sama (@x.md (catatan)) dikenali -> LULUS", not jalankan(r, False).gagal))
        (r / ".agents" / "rules" / "proyek-identitas.md").write_text(
            "- Nama proyek: Uji\n@proyek-x.md\n\nContoh:\n```\n@proyek-y.md\n```\nAtau `@proyek-y.md` sebaris.\n", encoding="utf-8")
        kasus.append(("import di dalam blok kode / kode sebaris TIDAK dihitung -> GAGAL belum diimpor",
                      any("belum diimpor" in x for x in jalankan(r, False).gagal)))
        (r / ".agents" / "rules" / "proyek-identitas.md").write_text(
            "- Nama proyek: Uji\n@proyek-x.md\n\n~~~\n@proyek-y.md\n~~~\n", encoding="utf-8")
        kasus.append(("import di dalam blok ~~~ TIDAK dihitung -> GAGAL belum diimpor",
                      any("belum diimpor" in x for x in jalankan(r, False).gagal)))
        (r / ".agents" / "rules" / "proyek-identitas.md").write_text(
            "- Nama proyek: Uji\n@proyek-x.md\n\n```\n~~~\n```\n@proyek-y.md\n", encoding="utf-8")
        kasus.append(("~~~ di dalam blok ``` tidak menutup/membuka blok -> import sesudahnya dihitung -> LULUS",
                      not jalankan(r, False).gagal))
        (r / ".agents" / "rules" / "proyek-identitas.md").write_text(
            "- Nama proyek: Uji\n@proyek-x.md\n- @proyek-y.md\n", encoding="utf-8")
        (r / "tools" / "daftar_rahasia.py").write_text(
            (Path(__file__).resolve().parent / "daftar_rahasia.py").read_text(encoding="utf-8"), encoding="utf-8")
        (r / "tools" / "daftar_rahasia_proyek.py").write_text('POLA_FOLDER_RAHASIA = ["deploy/secrets"]\n', encoding="utf-8")
        hp = jalankan(r, False)
        kasus.append(("daftar_rahasia_proyek.py sah -> LULUS + isinya ditampilkan",
                      not hp.gagal and any("POLA_FOLDER_RAHASIA 1" in x for x in hp.lulus)))
        (r / "tools" / "daftar_rahasia_proyek.py").write_text("import os\n", encoding="utf-8")
        kasus.append(("daftar_rahasia_proyek.py tidak sah -> GAGAL", any("tidak sah" in x for x in jalankan(r, False).gagal)))
        (r / "tools" / "daftar_rahasia_proyek.py").unlink()
        (r / "docs" / "DATABASE.md").write_text("- Database: `[mis. SQLite]`\n| `[...]` |\n", encoding="utf-8")
        hp = jalankan(r, False)
        kasus.append(("docs/DATABASE.md berisi isian templat -> PERINGATAN, bukan GAGAL",
                      not hp.gagal and any("DATABASE.md" in x and "2 isian" in x for x in hp.peringatan)))
        (r / "docs" / "DATABASE.md").write_text("- Database: SQLite 3.45\n", encoding="utf-8")
        (r / "docs" / "DATABASE.md").write_text("- Query: `conn.execute(sql, params![a, b])`, makro params![...]\n",
                                                encoding="utf-8")
        kasus.append(("docs/DATABASE.md berisi kode nyata params![...] (bukan slot berkutip balik) -> tanpa peringatan templat",
                      not any("isian templat" in x for x in jalankan(r, False).peringatan)))
        (r / ".agentforge-version").write_text("9.9\n", encoding="utf-8")
        (r / "docs" / "PROJECT.md").write_text("## Status pengaturan kit\n- Versi kit: AgentForge 9.8\n", encoding="utf-8")
        kasus.append(("Versi kit di PROJECT.md beda dengan .agentforge-version -> PERINGATAN, bukan GAGAL",
                      any("Versi kit" in x and "9.9" in x for x in jalankan(r, False).peringatan)
                      and not jalankan(r, False).gagal))
        (r / "docs" / "PROJECT.md").write_text("Isi: tech stack, kondisi terkini, versi kit, default branch.\n\n"
                                                "**Versi kit: AgentForge 9.9** (diperbarui)\n", encoding="utf-8")
        kasus.append(("kalimat pengantar menyebut 'versi kit' sebelum baris versi -> baris berlabel yang diperiksa",
                      not any("Versi kit" in x for x in jalankan(r, False).peringatan)))
        (r / "docs" / "PROJECT.md").write_text("| Aspek | Isi |\n|---|---|\n| **Versi AI Starter Kit** | AgentForge 9.8 |\n",
                                                encoding="utf-8")
        kasus.append(("baris tabel | **Versi AI Starter Kit** | dengan versi lama -> PERINGATAN",
                      any("tidak memuat 9.9" in x for x in jalankan(r, False).peringatan)))
        (r / "docs" / "PROJECT.md").write_text("| **Versi AI Starter Kit** | AgentForge 9.9 |\n", encoding="utf-8")
        kasus.append(("baris tabel dengan versi sama -> tanpa peringatan versi",
                      not any("Versi kit" in x for x in jalankan(r, False).peringatan)))
        (r / "docs" / "PROJECT.md").write_text("# Proyek\nTanpa catatan versi.\n", encoding="utf-8")
        kasus.append(("tidak ada baris versi berlabel -> PERINGATAN 'tidak punya baris', bukan diam",
                      any("tidak punya baris" in x for x in jalankan(r, False).peringatan)))
        (r / "docs" / "PROJECT.md").write_text("## Status pengaturan kit\n- **Versi kit**: AgentForge 9.9\n", encoding="utf-8")
        kasus.append(("- **Versi kit**: (label tebal, titik dua di luar) dikenali",
                      not any("Versi kit" in x for x in jalankan(r, False).peringatan)))
        (r / "docs" / "PROJECT.md").write_text("## Status pengaturan kit\n- Versi kit: AgentForge 9.9\n", encoding="utf-8")
        (r / "docs" / "PROJECT.md").write_text("- Versi kit: AgentForge 9.8\n", encoding="utf-8")
        rp = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--proyek", str(r)], capture_output=True,
                            text=True, timeout=120)
        kasus.append(("--proyek <folder>: memeriksa folder itu, bukan folder skrip (peringatan versi 9.9 muncul)",
                      "tidak memuat 9.9" in rp.stdout))
        (r / "docs" / "PROJECT.md").write_text("## Status pengaturan kit\n- Versi kit: AgentForge 9.9\n", encoding="utf-8")
        kasus.append(("Versi kit di PROJECT.md sama -> tanpa peringatan versi",
                      not any("Versi kit" in x for x in jalankan(r, False).peringatan)))
        kasus.append(("workspace belum ada + tanpa Versi aplikasi -> 2 PERINGATAN, bukan GAGAL",
                      sum(("workspace" in x or "Versi aplikasi" in x) for x in jalankan(r, False).peringatan) == 2))
        ws_uji = r.parent / f"{r.name.lower()}-workspace"  # di luar folder sementara: dibuat lalu dihapus di sini
        ws_uji.mkdir(exist_ok=True)
        (r / "docs" / "PROJECT.md").write_text("- Versi kit: AgentForge 9.9\n- Versi aplikasi: 0.4.0\n", encoding="utf-8")
        kasus.append(("workspace ada + Versi aplikasi tercatat -> tanpa peringatan itu",
                      not any(("workspace" in x or "Versi aplikasi" in x) for x in jalankan(r, False).peringatan)))
        ws_uji.rmdir()
        with tempfile.TemporaryDirectory() as t2:  # 1.4.1: dari worktree di <repo>-workspace/worktree/<nama>
            utama = Path(t2) / "Databeat"
            utama.mkdir()
            sp = dict(capture_output=True, text=True)
            subprocess.run(["git", "-C", str(utama), "init", "-q"], **sp)
            subprocess.run(["git", "-C", str(utama), "-c", "user.name=u", "-c", "user.email=u@x", "commit", "-q",
                            "--allow-empty", "-m", "a"], **sp)
            wt = Path(t2) / "databeat-workspace" / "worktree" / "rilis-1"
            subprocess.run(["git", "-C", str(utama), "worktree", "add", "-q", str(wt)], **sp)
            hw = Hasil()
            cek_workspace_dan_versi_aplikasi(wt, hw)
            kasus.append(("dari worktree: workspace milik repo utama dikenali, tanpa peringatan workspace",
                          wt.is_dir() and not any("workspace" in x for x in hw.peringatan)))
        (r / "docs" / "DATABASE.md").write_text("- Database: SQLite 3.45\n", encoding="utf-8")
        kasus.append(("docs/DATABASE.md sudah diisi -> tanpa peringatan templat",
                      not any("isian templat" in x for x in jalankan(r, False).peringatan)))
    gagal = 0
    for label, ok in kasus:
        gagal += not ok
        print(f"{'LULUS' if ok else 'GAGAL'}  {label}")
    print(f"\nRINGKASAN: {len(kasus) - gagal}/{len(kasus)} kasus sesuai harapan.")
    return 1 if gagal else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--kit", action="store_true", help="mode folder kit (rujukan + ukuran + aturan kunci)")
    ap.add_argument("--uji", action="store_true", help="uji mandiri")
    ap.add_argument("--proyek", metavar="FOLDER", help="folder yang diperiksa (bawaan: induk folder tools/ skrip ini); "
                    "dipakai untuk menguji cek_kit versi kit baru terhadap proyek sebelum berkasnya disalin")
    a = ap.parse_args()
    if a.uji:
        return uji()
    root = Path(a.proyek).resolve() if a.proyek else Path(__file__).resolve().parents[1]
    if not root.is_dir():
        ap.error(f"--proyek {a.proyek!r} bukan folder")
    return cetak(jalankan(root, a.kit))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
