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
  PROYEK   (proyek)  identitas proyek terisi, git hook aktif, perintah-cek ada (belum ada kode = PERINGATAN), status pengaturan kit tercatat;
                     `.env*` selain templat terlacak git = GAGAL. PERINGATAN (1.5.0): jalur usang di PROJECT.md,
                     ARCHITECTURE.md, modul proyek-* (JALUR/TAUTAN), penanda [PERLU KLARIFIKASI/ASUMSI/
                     DIKECUALIKAN] (PENANDA), OPERATIONS.md bagian 5/6A belum diisi atau LIVE tanpa OPERATIONS (PULIH),
             ada manifest kode tetapi belum ada CI (CI, 1.7.0; kecuali PROJECT.md `CI: Tidak berlaku: <alasan>`);
             1.7.1: git hook atau CI yang tercatat `Hook Git:`/`CI: ditunda sampai <syarat>` di PROJECT.md, dan
             produk pribadi yang sprint Go Live-nya selesai tetapi README belum LIVE (FASE);
             1.7.3: HANDOVER.md di atas 20.000 byte atau TASKS.md di atas 150.000 byte (ARSIP);
             1.7.4: docs/arsip/ masih berisi, atau arsip workspace belum tercatat di docs/ARSIP.md (ARSIP);
             1.9.0: masalah di docs/LESSONS.md yang terulang tanpa pemeriksa mesin (BERULANG).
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
MILIK_PROYEK = {"PROJECT.md", "SPRINT_LOG.md", "HANDOVER.md", "GEMINI.md", "README.md", "TECH_DEBT.md", "OPERATIONS.md", "ARSIP.md", "ATURAN_BISNIS.md",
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
    # shortcut: hanya bentuk yang pernah lolos ke rilis; yang lain baru terlihat dengan menjalankan uji di Python 3.8
    ("PYTHON-3.8", "skrip kit jalan di Python 3.8 ke atas; bentuk ini baru ada di 3.9 atau 3.10 (2 Jan 2027)",
     re.compile(r"\.remove(?:suffix|prefix)\(|\.write_text\([^\n]*newline=|TemporaryDirectory\(ignore_cleanup_errors"), LUAR_ATURAN),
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
        isi = p.read_text(encoding="utf-8")
        m = re.search(r"^model:\s*(\S+)", isi, re.M)
        if not m or m.group(1) != model:
            h.gagal.append(f"ATURAN MODEL: {nama} harus model {model} (tertulis: {m.group(1) if m else '-'})")
        if re.search(r"^[\w-]+: +[^\s'\"|>].*: ", isi.split("\n---", 1)[0], re.M):  # 1.11.0: pembaca YAML biasa menolak nilai begini
            h.gagal.append(f"ATURAN FORMAT: .claude/agents/{nama}.md, nilai yang memuat `: ` harus diberi kutip tunggal")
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
    # Dokumen spesifikasi (audit R-4, 22 Des 2026): isian miring `*[...]*` dan tanggal/nama contoh yang belum diganti.
    # Kode sebaris dan blok kode dilewati (label status `[PLANNED]` ditulis berkutip balik), tautan `[x](y)` bukan isian.
    slot = re.compile(r"(?<!\*)\*\[[^\]\n]+\](?!\()|\[(?:YYYY-MM-DD|X hari[^\]\n]*|Nama [^\]\n]+|NAMA [^\]\n]+)\](?!\()")
    for nama in ("PRD.md", "ARCHITECTURE.md", "TASKS.md"):
        for f in (root / nama, root / "docs" / nama):
            if f.is_file():
                n = len(slot.findall(re.sub(r"`[^`\n]*`", "", _tanpa_kode(f.read_text(encoding="utf-8", errors="replace")))))
                if n:
                    h.peringatan.append(f"PROYEK: {f.relative_to(root).as_posix()} masih memuat {n} isian templat kosong; isi, "
                                        "hapus, atau tulis \"Tidak berlaku: <alasan>\"")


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


def _berkas_konteks(root: Path) -> list[Path]:
    """Berkas konteks proyek yang memuat jalur: PROJECT.md, ARCHITECTURE.md (root atau docs/), modul proyek-*."""
    hasil = [root / "docs" / "PROJECT.md", root / "ARCHITECTURE.md", root / "docs" / "ARCHITECTURE.md"]
    hasil += sorted((root / ".agents" / "rules").glob("proyek-*.md"))
    return [p for p in hasil if p.is_file()]


def _tanpa_kode(isi: str) -> str:
    """Isi tanpa blok kode berpagar (contoh perintah/keluaran bukan klaim jalur)."""
    return re.sub(r"(?ms)^\s*(```|~~~).*?^\s*\1[^\n]*$", "", isi)


# Berkas proyek opsional yang disebut templat kit (proyek-identitas.md) walau belum dibuat proyek.
OPSIONAL_PROYEK = {".claude/hooks/pagar_proyek.py", ".claude/hooks/test_pagar_proyek.py", "tools/daftar_rahasia_proyek.py",
                   "tools/perintah-cek"}


AWALAN_CABANG = re.compile(r"(?:sprint|task|maint|hotfix|rilis)/")  # awalan cabang baku kit (modul git-dan-push)


def nama_cabang(root: Path) -> set[str]:
    """Nama cabang lokal dan remote-tracking (dengan dan tanpa nama remote); kosong bila git tidak bisa ditanya."""
    try:
        r = subprocess.run(["git", "-C", str(root), "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes"],
                           capture_output=True, encoding="utf-8", errors="replace", timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return set()
    hasil = set()
    for ref in r.stdout.splitlines() if r.returncode == 0 else []:
        _, jenis, nama = ref.split("/", 2)
        hasil.add(nama)
        if jenis == "remotes" and "/" in nama:
            hasil.add(nama.split("/", 1)[1])
    return hasil


def cek_jalur_konteks(root: Path, h: Hasil) -> None:
    """PERINGATAN (1.5.0 B, P7d) untuk jalur usang di berkas konteks proyek: kode sebaris berisi `/` yang segmen
    pertamanya folder/berkas repo (nama cabang `origin/main`, paket, URL dilewati), dan tautan Markdown relatif.
    Glob dan placeholder (`*`, `<..>`, `{..}`) dilewati. Dasar: klaim jalur di berkas konteks agent cepat usang."""
    def ada(t: str) -> bool:
        if (root / t).exists():
            return True
        induk, _, nama = t.rpartition("/")
        d = root / induk
        if "." in nama:  # simbol bertitik: `app/modul.fungsi` (modul berupa folder atau modul.py)
            dasar = nama.rsplit(".", 1)[0]
            if (d / dasar).exists() or (d / (dasar + ".py")).exists():
                return True
        return d.is_dir() and any(c.name.startswith(nama) for c in d.iterdir())  # awalan: `db/migrations/003`

    def diabaikan(t: str) -> bool:
        try:  # git tidak terpasang/habis waktu: anggap tidak diabaikan (jalur tetap dilaporkan; review R1 RENDAH)
            r = subprocess.run(["git", "-C", str(root), "check-ignore", "-q", "--no-index", "--", t],
                               capture_output=True, timeout=20)
        except (OSError, subprocess.TimeoutExpired):
            return False
        return r.returncode == 0

    cabang = nama_cabang(root)
    for p in _berkas_konteks(root):
        rel = p.relative_to(root).as_posix()
        isi = _tanpa_kode(p.read_text(encoding="utf-8", errors="replace"))
        usang: list[str] = []
        for m in re.finditer(r"`([^`\s]+)`", isi):
            t = m.group(1).strip().rstrip(".,;:)").split("#", 1)[0].split("::", 1)[0]
            t = re.sub(r":\d+(?:-\d+)?$", "", t).rstrip("/")  # nomor baris `x.py:167`
            if "/" not in t or any(c in t for c in "<>*?{}$[]|=()") or "://" in t or t.startswith(("/", "~", "-")) \
                    or re.match(r"^[A-Za-z]:", t):
                continue
            t = t[2:] if t.startswith("./") else t
            # Nama cabang, bukan jalur: ada di git, atau berawalan cabang baku tanpa ekstensi berkas (`rilis/1.7.0` sah)
            if t in cabang or (AWALAN_CABANG.match(t) and not re.search(r"\.[A-Za-z]\w{0,7}$", t)):
                continue
            if t in OPSIONAL_PROYEK or not (root / t.split("/", 1)[0]).exists() or t in usang:
                continue
            if not ada(t) and not diabaikan(t):
                usang.append(t)
        if usang:
            contoh = ", ".join(f"`{x}`" for x in usang[:5]) + (" ..." if len(usang) > 5 else "")
            h.peringatan.append(f"JALUR {rel}: {len(usang)} jalur tidak ada di repo: {contoh} (perbarui atau "
                                "hapus; jalur rencana/riwayat ditulis tanpa kutip balik)")
        putus: list[str] = []
        for m in re.finditer(r"\]\(([^)\s]+)\)", isi):
            t = m.group(1).split("#", 1)[0]
            if not t or "://" in t or t.startswith(("mailto:", "/", "<")) or any(c in t for c in "*{}$"):
                continue
            if not (p.parent / t).exists() and t not in putus:
                putus.append(t)
        if putus:  # satu peringatan per berkas (review R1 RENDAH: dulu satu per tautan)
            contoh = ", ".join(f"`{x}`" for x in putus[:5]) + (" ..." if len(putus) > 5 else "")
            h.peringatan.append(f"TAUTAN {rel}: {len(putus)} tautan tidak ada: {contoh} (jalur relatif terhadap berkas itu)")


PENANDA = re.compile(r"\[(PERLU KLARIFIKASI|ASUMSI|DIKECUALIKAN):")


def cek_penanda_dokumen(root: Path, h: Hasil) -> None:
    """PERINGATAN (1.5.0 F6) per berkas yang masih memuat penanda modul dokumentasi 29 C3. Penanda di dalam kode
    (blok atau sebaris) adalah penjelasan, bukan penanda."""
    berkas = sorted((root / "docs").glob("*.md")) if (root / "docs").is_dir() else []
    berkas += [root / n for n in ("PRD.md", "APP_FLOW.md", "DESIGN_SYSTEM.md", "ARCHITECTURE.md") if (root / n).is_file()]
    for p in berkas:
        isi = re.sub(r"`[^`\n]*`", "", _tanpa_kode(p.read_text(encoding="utf-8", errors="replace")))
        jenis = PENANDA.findall(isi)
        if jenis:
            ringkas = ", ".join(f"{k} {jenis.count(k)}" for k in dict.fromkeys(jenis))
            h.peringatan.append(f"PENANDA {p.relative_to(root).as_posix()}: {ringkas} (modul dokumentasi-dan-laporan "
                                "29 C3; selesaikan sebelum fitur terkait dikerjakan)")


# Hash git untuk berkas kosong (SHA-1 dan SHA-256)
BLOB_KOSONG = (["e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"],
               ["473a0f4c3be8a93681a267e3b1e9a7dcda1185436fe141f7749120a303721813"])


def cek_env_terlacak(root: Path, h: Hasil) -> None:
    """GAGAL (1.5.0 F6) bila berkas di Daftar Rahasia (`.env`, `.env.*` selain templat, `*.pem`, `*.key`, dst.;
    pencocok yang sama dengan pagar: `tools/daftar_rahasia.py` + tambahan proyek) terlacak git (19C butir 7). Hanya
    nama dari `git ls-files`; isi tidak dibaca. Tidak bisa diperiksa = PERINGATAN, bukan dilewati diam-diam."""
    try:
        r = subprocess.run(["git", "-C", str(root), "ls-files", "-s", "-z"], capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        h.peringatan.append(f"ENV-TERLACAK tidak bisa diperiksa: {type(e).__name__}")
        return
    if r.returncode != 0:
        h.peringatan.append("ENV-TERLACAK tidak bisa diperiksa: `git ls-files` gagal (bukan repo git?)")
        return
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import daftar_rahasia as dr  # noqa: PLC0415
        cocok = dr.adalah_berkas_rahasia
    except Exception:  # noqa: BLE001 - daftar tidak terbaca: pakai aturan .env bawaan
        def cocok(f: str) -> bool:
            n = f.rsplit("/", 1)[-1].lower()
            return (n == ".env" or n.startswith(".env.")) and not re.match(
                r"\.env\.(example|sample|template|dist)(\..*)?$", n)
    # Nama berkas didekode UTF-8 sendiri (git -z mengeluarkan byte mentah; cp1252 Windows bisa gagal; review 1.5.0)
    for baris in r.stdout.decode("utf-8", errors="replace").split("\0"):
        info, _, f = baris.partition("\t")  # `<mode> <hash> <tahap>\t<nama>`
        # Penanda folder yang KOSONG (hash blob kosong, isi tidak dibaca) bukan rahasia (laporan Databeat, 22 Des 2026)
        if f.rsplit("/", 1)[-1] in (".gitkeep", ".keep") and info.split()[1:2] in BLOB_KOSONG:
            continue
        if f and cocok(f):
            label = "ENV-TERLACAK" if f.rsplit("/", 1)[-1].lower().startswith(".env") else "RAHASIA-TERLACAK"
            h.gagal.append(f"{label}: `{f}` terlacak git (19C butir 7). Jangan buka isinya; hentikan pelacakan "
                           "dengan `git rm --cached` (ACC) dan ikuti 19D bila pernah di-push")


def fase_readme(root: Path) -> list[str]:
    """Nilai sesudah label "Fase" di baris tabel atau butir README. LIVE = nilai yang DIAWALI "LIVE"; kalimat yang sekadar
    menyebut LIVE ("baru sesudah itu dinyatakan LIVE") dan baris templat berkurung siku bukan LIVE."""
    rd = root / "README.md"
    pola_fase = r"^\s*(?:\|\s*|[-*]\s+)?(?:\*\*)?Fase(?:\*\*)?\s*[:|]\s*(?:\*\*)?\s*(?:\*\*)?(.*)$"
    return [m.group(1).strip("* |") for ln in (rd.read_text(encoding="utf-8", errors="replace").splitlines() if rd.is_file() else [])
            if (m := re.match(pola_fase, ln))]


def cek_kesiapan_pulih(root: Path, h: Hasil) -> None:
    """PERINGATAN (1.5.0 I6): OPERATIONS.md (ada = ada produksi, PROMPT_PROYEK_BARU) yang bagian 5 (backup, RTO/RPO)
    atau 6A (server down) masih isian templat atau belum ada; dan README berstatus LIVE tanpa OPERATIONS.md."""
    live = any(f.startswith("LIVE") for f in fase_readme(root))
    op = next((p for p in (root / "OPERATIONS.md", root / "docs" / "OPERATIONS.md") if p.is_file()), None)
    if op is None and not live:
        return
    if op is None:
        h.peringatan.append("PULIH: proyek LIVE tanpa OPERATIONS.md (salin `templates/OPERATIONS.md` dari folder kit "
                            "acuan, isi bagian 5 "
                            "backup + RTO/RPO dan 6A server down; modul siklus-hidup-proyek 50 C)")
        return
    isi = op.read_text(encoding="utf-8", errors="replace")
    for bag, pola in (("bagian 5", r"(?ms)^## 5\..*?(?=^## |\Z)"), ("bagian 6A", r"(?ms)^## 6A\..*?(?=^## |\Z)")):
        m = re.search(pola, isi)
        if m is None or re.search(r"\[(?:mis\.|\.\.\.|YYYY-MM-DD|database utama|volume berkas)", m.group(0)):
            h.peringatan.append(f"PULIH: {op.relative_to(root).as_posix()} {bag} belum diisi (masih isian templat atau "
                                "tidak ada); proyek dengan produksi wajib punya RTO/RPO, daftar backup, dan runbook server down")


MANIFEST_KODE = ("package.json", "pyproject.toml", "requirements.txt", "Cargo.toml", "composer.json", "go.mod")
BERKAS_CI = (".github/workflows/*.yml", ".github/workflows/*.yaml", ".gitlab-ci.yml", "azure-pipelines.yml",
             "bitbucket-pipelines.yml", ".circleci/config.yml")


def cek_ci(root: Path, h: Hasil) -> None:
    """PERINGATAN (1.7.0) bila ada manifest kode (root atau satu tingkat di bawahnya) tetapi tidak ada berkas CI."""
    folder = [root] + sorted(d for d in root.iterdir()
                             if d.is_dir() and not d.name.startswith(".") and d.name not in ("node_modules", "venv"))
    manifest = [(d / n).relative_to(root).as_posix() for d in folder for n in MANIFEST_KODE if (d / n).is_file()]
    if not manifest or any(f.is_file() for pola in BERKAS_CI for f in root.glob(pola)):
        return
    pj = root / "docs" / "PROJECT.md"
    bebas = r"(?im)^\s*(?:[-*]\s+|\|\s*)?(?:\*\*)?CI(?:\*\*)?\s*[:|]\s*(?:\*\*)?\s*tidak berlaku\s*:[ \t]*[^\s<\[]"
    if pj.is_file() and re.search(bebas, _tanpa_kode(pj.read_text(encoding="utf-8", errors="replace"))):
        return
    syarat = syarat_tunda(root, "CI")
    if syarat:
        h.peringatan.append(f"CI: ditunda sampai {syarat} (docs/PROJECT.md). Begitu syaratnya terpenuhi, pasang CI yang hanya "
                            "menguji (modul siklus-hidup-proyek 50 C.1) dan hapus baris itu")
        return
    h.peringatan.append(f"CI: ada manifest kode ({', '.join(manifest[:3])}{' ...' if len(manifest) > 3 else ''}) tetapi "
                        "belum ada berkas CI. Pasang CI yang hanya menguji (modul siklus-hidup-proyek 50 C.1; contoh di "
                        "`templates/ci` folder kit acuan) atau tulis baris `CI: Tidak berlaku: <alasan>` atau "
                        "`CI: ditunda sampai <syarat>` di docs/PROJECT.md")


def syarat_tunda(root: Path, label: str) -> str:
    """Syarat di baris `<label>: ditunda sampai <syarat>` docs/PROJECT.md (1.7.1); "" bila tidak ada, kosong, placeholder,
    atau di dalam blok kode."""
    pj = root / "docs" / "PROJECT.md"
    # Baris tabel boleh punya kolom lain di antara label dan syaratnya, dan label `Hook Git kit` (1.7.2, laporan Spectrack)
    m = pj.is_file() and re.search(rf"(?im)^\s*(?:[-*]\s+|\|\s*)?(?:\*\*)?{label}(?: kit)?(?:\*\*)?\s*(?::|\|(?:[^|\n]*\|)*?)\s*(?:\*\*)?\s*ditunda sampai"
                                   r"[ \t]+(\w[^|\n]*)", _tanpa_kode(pj.read_text(encoding="utf-8", errors="replace")))
    return m.group(1).strip("* .\r") if m else ""


def cek_fase_live(root: Path, h: Hasil) -> None:
    """PERINGATAN (1.7.1): produk pribadi yang sprint Go Live-nya (baris Sprint terakhir di Sprint Calendar) SELESAI, tetapi
    baris Fase di README belum LIVE, sehingga Mode Maintenance (50 C.3) tidak pernah mulai. Data kurang = diam."""
    pj = root / "docs" / "PROJECT.md"
    tugas = next((p for p in (root / "docs" / "TASKS.md", root / "TASKS.md") if p.is_file()), None)
    fase = fase_readme(root)
    if not pj.is_file() or tugas is None or not fase or any(f.startswith("LIVE") for f in fase):
        return
    if not re.search(r"(?im)^\s*(?:[-*]\s+|\|\s*)?(?:\*\*)?Tujuan produk(?:\*\*)?\s*[:|][^\n\[<]*\bpribadi\b",
                     _tanpa_kode(pj.read_text(encoding="utf-8", errors="replace"))):
        return
    sprint = [[s.strip(" *") for s in ln.strip().strip("|").split("|")]
              for ln in tugas.read_text(encoding="utf-8", errors="replace").splitlines() if re.match(r"\s*\|\s*\**Sprint\s+\w+\**\s*\|", ln)]
    if sprint and re.search(r"\bGo[- ]?Live\b", " ".join(sprint[-1]), re.I) and sprint[-1][-1].startswith("SELESAI"):
        h.peringatan.append(f"FASE: {sprint[-1][0]} (Go Live) tercatat SELESAI di {tugas.relative_to(root).as_posix()}, tetapi README "
                            f"masih berfase \"{fase[0][:60]}\". Produk pribadi juga masuk Mode Maintenance: tulis fase "
                            "`LIVE - Maintenance (siklus M-YYYY-MM)` (modul siklus-hidup-proyek 50 C.3) atau perbaiki Sprint Calendar")


def cek_riwayat(root: Path, h: Hasil) -> None:
    """PERINGATAN (1.7.3 D1): catatan serah terima dan daftar task yang membesar dibaca ulang tiap sesi."""
    for rel, batas in (("docs/agent-operations/HANDOVER.md", 20_000), ("docs/TASKS.md", 150_000), ("TASKS.md", 150_000)):
        f = root / rel
        if f.is_file() and f.stat().st_size > batas:
            h.peringatan.append(f"ARSIP: {rel} {f.stat().st_size} byte (di atas {batas}); pindahkan riwayat lama ke arsip "
                                "workspace dan catat di docs/ARSIP.md (dokumentasi-dan-laporan 29 E)")


def cek_berulang(root: Path, h: Hasil) -> None:
    """PERINGATAN (1.9.0): entri docs/LESSONS.md yang masalahnya terulang (`- Terulang: YYYY-MM-DD (bukti); ...`) tanpa `- Pemeriksa:`."""
    f = root / "docs" / "LESSONS.md"
    isi = f.read_text(encoding="utf-8", errors="replace") if f.is_file() else ""
    belum = []
    for entri in re.split(r"(?m)^### (?=L-\d)", isi)[1:]:
        ulang = re.search(r"(?m)^- Terulang:.*(?:\n[ \t]+\S.*)*", entri)
        kali = len(re.findall(r"\b\d{4}-\d\d-\d\d\b", ulang[0])) if ulang else 0
        if kali and not re.search(r"(?m)^- Pemeriksa:[ \t]*[^\s<\[]", entri):
            belum.append(f"{entri.split(':')[0]} ({kali} kali)")
    if belum:
        h.peringatan.append(f"BERULANG: {', '.join(belum)} di docs/LESSONS.md terulang tanpa pemeriksa mesin; buat tes, skrip, atau hook lalu tulis "
                            "`- Pemeriksa: <jalur>` atau `- Pemeriksa: tidak bisa, <alasan>` (dokumentasi-dan-laporan 29)")


def cek_arsip(root: Path, h: Hasil) -> None:
    """PERINGATAN (1.7.4): docs/arsip/ masih berisi, atau dokumen arsip di workspace belum tercatat di docs/ARSIP.md (nama
    berkasnya atau foldernya). Workspace tidak ada (CI, komputer lain) = diam."""
    sisa = [p for p in (root / "docs" / "arsip").rglob("*") if p.is_file()]
    if sisa:
        h.peringatan.append(f"ARSIP: docs/arsip/ masih berisi {len(sisa)} berkas; pindahkan ke arsip workspace dan catat di "
                            "docs/ARSIP.md (dokumentasi-dan-laporan 29 E, usulkan dulu ke User)")
    utama = akar_repo_utama(root)
    folder = utama.parent / f"{utama.name.lower()}-workspace" / "arsip" / "dokumen"
    f = root / "docs" / "ARSIP.md"
    isi = f.read_text(encoding="utf-8", errors="replace") if f.is_file() else ""

    def tercatat(rel: Path) -> bool:
        return any(re.search(r"(?<![\w.-])" + re.escape(n) + r"(?![\w-])", isi)
                   for n in (rel.name, *(p.as_posix() + "/" for p in rel.parents if p.name)))
    belum = sorted(rel.as_posix() for rel in (p.relative_to(folder) for p in folder.rglob("*") if p.is_file()) if not tercatat(rel))
    if belum:
        h.peringatan.append(f"ARSIP: {len(belum)} berkas di {utama.name.lower()}-workspace/arsip/dokumen/ belum tercatat di docs/ARSIP.md: "
                            f"{', '.join(belum[:3])}{' ...' if len(belum) > 3 else ''}")


AKHIRAN_KODE = {".py", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".vue", ".svelte", ".html", ".css", ".go", ".rs",
                ".java", ".kt", ".swift", ".dart", ".php", ".rb", ".cs", ".c", ".cpp", ".h", ".sql", ".sh", ".ps1"}


def ada_kode(root: Path) -> bool:
    """Ada manifest atau berkas kode di luar folder milik kit? Belum ada = Sprint 0 (perintah-cek belum bisa diisi)."""
    for induk, folder, berkas in os.walk(root):
        lewati = {".git", "node_modules", "venv", ".venv"}
        if Path(induk) == root:
            lewati |= {".claude", ".agents", "tools", "docs", "prototipe"}
        folder[:] = [d for d in folder if d not in lewati]
        if any(n in MANIFEST_KODE or Path(n).suffix.lower() in AKHIRAN_KODE for n in berkas):
            return True
    return False


def cek_proyek(root: Path, h: Hasil) -> None:
    cek_riwayat(root, h)
    cek_berulang(root, h)
    cek_arsip(root, h)
    cek_templat_docs(root, h)
    cek_jalur_konteks(root, h)
    cek_penanda_dokumen(root, h)
    cek_env_terlacak(root, h)
    cek_kesiapan_pulih(root, h)
    cek_ci(root, h)
    cek_fase_live(root, h)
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
        daftar = h.gagal if ada_kode(root) else h.peringatan
        daftar.append("PROYEK: tools/perintah-cek belum dibuat (KIT_UPDATE.md 8B butir 3)")
    r = subprocess.run(["git", "config", "core.hooksPath"], cwd=root, capture_output=True, text=True)
    if r.stdout.strip() != "tools/git-hooks":
        syarat = syarat_tunda(root, "(?:Hook Git|Git hook)")
        if syarat:
            h.peringatan.append(f"PROYEK: git hook ditunda sampai {syarat} (docs/PROJECT.md); begitu syaratnya terpenuhi, "
                                "pasang `git config core.hooksPath tools/git-hooks` (8B butir 2) dan hapus baris itu")
        else:
            h.gagal.append("PROYEK: git hook belum aktif (git config core.hooksPath harus tools/git-hooks; 8B butir 2; bila memang "
                           "ditunda, tulis `Hook Git: ditunda sampai <syarat>` di docs/PROJECT.md)")
    pj = root / "docs" / "PROJECT.md"
    if not pj.is_file() or "Status pengaturan kit" not in pj.read_text(encoding="utf-8", errors="replace"):
        h.gagal.append("PROYEK: docs/PROJECT.md belum punya bagian \"Status pengaturan kit\" (KIT_UPDATE.md 8B)")
    h.lulus.append("PROYEK: identitas, versi, perintah-cek, git hook, status pengaturan")


def cek_model_paksa(root: Path, h: Hasil, lingkungan: dict | None = None, mode_kit: bool = False) -> None:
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
    # Nama keluarga saja (keputusan User 22 Des 2026): nomor versi tidak ditulis di settings, agen, atau skill, supaya
    # selalu memakai versi terbaru yang dikenal Claude Code. Di proyek hanya PERINGATAN: ACC User boleh mematok sementara.
    patok = [f".claude/settings.json ({k})" for k in env if re.fullmatch(r"ANTHROPIC_DEFAULT_\w+_MODEL", k)]
    for p in [f, *sorted((root / ".claude").glob("agents/*.md")), *sorted((root / ".claude").glob("skills/**/*.md"))]:
        if p.is_file() and re.search(r"\bclaude-(?:(?:opus|sonnet|haiku|fable)-)?\d", p.read_text(encoding="utf-8", errors="replace")):
            patok.append(p.relative_to(root).as_posix())
    if patok:
        (h.gagal if mode_kit else h.peringatan).append(
            f"MODEL-VERSI: versi model dipatok di {', '.join(patok)}; tulis nama keluarga saja (modul platform-claude-code, "
            "Pemetaan tingkat model) kecuali ada ACC User yang dicatat di docs/PROJECT.md")
    lingkungan = os.environ if lingkungan is None else lingkungan
    ada = [v for v in VAR_MODEL_SUBAGEN if lingkungan.get(v)]
    if ada:
        h.peringatan.append(f"MODEL: variabel lingkungan {', '.join(ada)} terpasang di mesin ini; "
                            "dengan FORCE, model per subagen diabaikan Claude Code.")


def jalankan(root: Path, mode_kit: bool, lingkungan: dict | None = None) -> Hasil:
    h = Hasil()
    cek_model_paksa(root, h, LINGKUNGAN_UJI if lingkungan is None else lingkungan, mode_kit)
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
        (r / "tools" / "ada.py").write_text("x = 'a.exe'.removesuffix('.exe')\n", encoding="utf-8")
        kasus.append(("skrip memakai fitur Python 3.9 -> GAGAL", any("PYTHON-3.8" in x for x in jalankan(r, True).gagal)))
        (r / "tools" / "ada.py").write_text("x = 1\n", encoding="utf-8")
        (r / ".claude" / "settings.json").write_text(json.dumps({"env": {"CLAUDE_CODE_SUBAGENT_MODEL": "haiku",
                                                                        "CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"}}),
                                                      encoding="utf-8")
        kasus.append(("settings.json memaksa model semua subagen -> GAGAL MODEL",
                      any("SUBAGENT_MODEL_FORCE" in x for x in jalankan(r, True).gagal)))
        (r / ".claude" / "settings.json").write_text("{}", encoding="utf-8")
        kasus.append(("variabel lingkungan FORCE di mesin -> PERINGATAN, bukan GAGAL",
                      any("variabel lingkungan" in x for x in jalankan(r, True, {"CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"}).peringatan)
                      and not any("MODEL" in x for x in jalankan(r, True, {"CLAUDE_CODE_SUBAGENT_MODEL_FORCE": "1"}).gagal)))
        (r / ".claude" / "settings.json").write_text(json.dumps({"env": {"ANTHROPIC_DEFAULT_OPUS_MODEL": "x"}}), encoding="utf-8")
        versi_patok = lambda kit: jalankan(r, kit).gagal if kit else jalankan(r, kit).peringatan
        kasus.append(("versi model dipatok di settings.json -> GAGAL di kit, PERINGATAN di proyek",
                      any("MODEL-VERSI" in x for x in versi_patok(True)) and any("MODEL-VERSI" in x for x in versi_patok(False))))
        (r / ".claude" / "settings.json").write_text("{}", encoding="utf-8")
        (r / ".claude" / "skills" / "x").mkdir(parents=True)
        (r / ".claude" / "skills" / "x" / "SKILL.md").write_text("Pakai claude-opus-5-5.\n", encoding="utf-8")
        kasus.append(("versi model dipatok di skill -> GAGAL di kit", any("skills/x/SKILL.md" in x for x in versi_patok(True))))
        (r / ".claude" / "skills" / "x" / "SKILL.md").write_text("Pakai claude-3-5-sonnet-latest.\n", encoding="utf-8")
        kasus.append(("penamaan model lama (claude-3-..) -> GAGAL di kit", any("skills/x/SKILL.md" in x for x in versi_patok(True))))
        (r / ".claude" / "skills" / "x" / "SKILL.md").write_text("Pakai `opus`; pola claude-opus-* bukan versi.\n", encoding="utf-8")
        kasus.append(("nama keluarga di skill -> lolos", not any("MODEL-VERSI" in x for x in versi_patok(True))))
        (r / ".claude" / "settings.json").unlink()
        (r / "AGENTS.md").write_text("Lihat `tools/hilang.py`.\n", encoding="utf-8")
        kasus.append(("rujukan rusak -> GAGAL", any("RUJUKAN" in x for x in jalankan(r, True).gagal)))
        (r / "AGENTS.md").write_text("Task HIGH/CRITICAL: plan mode, tunggu ACC User.\n", encoding="utf-8")
        kasus.append(("HIGH tunggu ACC -> GAGAL", any("HIGH-MANDIRI" in x for x in jalankan(r, True).gagal)))
        (r / "AGENTS.md").write_text("Task CRITICAL: plan mode, tunggu ACC User.\n", encoding="utf-8")
        kasus.append(("CRITICAL tunggu ACC -> lolos", not jalankan(r, True).gagal))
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
        for isi, gagal in (("description: pakai `model: opus`", True), ("description: 'pakai `model: opus`'", False)):
            (r / ".claude" / "agents" / "worker-kuat.md").write_text(f"---\n{isi}\nmodel: sonnet\n---\nisi: a: b\n", encoding="utf-8")
            kasus.append((f"subagen dengan `{isi[:20]}..` {'tanpa' if gagal else 'berkutip'} -> {'GAGAL' if gagal else 'lolos'}",
                          any("FORMAT" in x for x in jalankan(r, True).gagal) == gagal))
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

        def perintah_cek(berkas: str = "") -> tuple[bool, bool, int]:
            """(GAGAL?, PERINGATAN?, jumlah GAGAL PROYEK) untuk perintah-cek dengan satu berkas tambahan."""
            f = r / berkas
            if berkas:
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text("x\n", encoding="utf-8")
            hx = jalankan(r, False)
            if berkas:
                f.unlink()
            return (any("perintah-cek belum" in x for x in hx.gagal), any("perintah-cek belum" in x for x in hx.peringatan),
                    sum(1 for x in hx.gagal if x.startswith("PROYEK")))

        kasus.append(("perintah-cek: proyek tanpa kode (Sprint 0) -> PERINGATAN, bukan GAGAL", perintah_cek() == (False, True, 3)))
        kasus.append(("perintah-cek: kode hanya di folder milik kit -> tetap PERINGATAN",
                      all(perintah_cek(b) == (False, True, 3) for b in ("tools/a.py", ".claude/hooks/b.py", "docs/c.js", "prototipe/kasir/index.html"))))

        def berulang(*baris: str) -> list[str]:
            f = r / "docs" / "LESSONS.md"
            f.parent.mkdir(exist_ok=True)
            f.write_text("\n".join(("# x", "### L-001: a", "- Masalah: m", *baris, "### L-002: b", "- Masalah: 2026-01-01", "")), encoding="utf-8")
            hx = Hasil()
            cek_berulang(r, hx)
            f.unlink()
            return hx.peringatan + hx.gagal

        ulang = "- Terulang: 2026-12-26 (abc); 2026-12-27 (def)"
        kasus.append(("BERULANG: entri terulang tanpa Pemeriksa -> satu PERINGATAN menyebut nomor dan jumlahnya",
                      len(berulang(ulang)) == 1 and "L-001 (2 kali)" in berulang(ulang)[0] and "L-002" not in berulang(ulang)[0]))
        kasus.append(("BERULANG: tanggal di baris lanjutan ikut dihitung", "L-001 (2 kali)" in "".join(berulang("- Terulang: 2026-12-26 (abc);", "  2026-12-27"))))
        kasus.append(("BERULANG: Pemeriksa terisi, atau tidak pernah terulang -> diam",
                      not berulang(ulang, "- Pemeriksa: tests/test_a.py") and not berulang(ulang, "- Pemeriksa: tidak bisa, di luar kode") and not berulang()))
        kasus.append(("BERULANG: Pemeriksa kosong atau masih templat -> tetap PERINGATAN",
                      bool(berulang(ulang, "- Pemeriksa:") and berulang(ulang, "- Pemeriksa: <jalur>"))))
        kasus.append(("BERULANG: LESSONS.md belum ada -> diam", not (lambda hx: (cek_berulang(r, hx), hx.peringatan)[1])(Hasil())))
        kasus.append(("perintah-cek: ada kode atau manifest -> GAGAL",
                      all(perintah_cek(b) == (True, False, 4) for b in ("app.py", "src/tools/x.ts", "web/package.json"))))
        (r / "app.py").write_text("x\n", encoding="utf-8")
        hp = jalankan(r, False)
        kasus.append(("proyek belum diatur -> GAGAL identitas, perintah-cek, git hook, status",
                      sum(1 for x in hp.gagal if x.startswith("PROYEK")) == 4))
        (r / ".agents" / "rules" / "proyek-identitas.md").write_text("- Nama proyek: Uji\n", encoding="utf-8")
        (r / "tools" / "perintah-cek").write_text("true\n", encoding="utf-8")
        subprocess.run(["git", "config", "core.hooksPath", "tools/git-hooks"], cwd=r, capture_output=True)
        (r / "docs").mkdir(exist_ok=True)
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
    with tempfile.TemporaryDirectory() as t3:  # 1.5.0 B, F6, I6: berkas konteks proyek
        r = Path(t3)
        (r / "docs").mkdir()
        (r / "src" / "api").mkdir(parents=True)
        (r / "src" / "api" / "rute.py").write_text("x = 1\n", encoding="utf-8")
        (r / ".agents" / "rules").mkdir(parents=True)

        def jalur() -> Hasil:
            hx = Hasil()
            cek_jalur_konteks(r, hx)
            return hx

        (r / "docs" / "PROJECT.md").write_text("Rute di `src/api/rute.py`, cabang `origin/main`, perintah `npm run x`.\n",
                                                encoding="utf-8")
        kasus.append(("B: jalur ada + nama cabang (segmen pertama bukan folder repo) -> tanpa peringatan jalur",
                      not any("JALUR" in x for x in jalur().peringatan)))
        (r / "docs" / "PROJECT.md").write_text("Rute di `src/api/lama.py` dan `src/web/x.ts`.\n", encoding="utf-8")
        hx = jalur()
        kasus.append(("B: jalur usang di PROJECT.md -> PERINGATAN (satu per berkas, 2 jalur), bukan GAGAL",
                      sum("JALUR" in x for x in hx.peringatan) == 1 and any("2 jalur" in x for x in hx.peringatan)
                      and not hx.gagal))
        (r / "docs" / "PROJECT.md").write_text("ok\n", encoding="utf-8")
        (r / "ARCHITECTURE.md").write_text("Modul `src/api/hapus.py`, pola `src/*.py`, `src/<nama>.py`.\n", encoding="utf-8")
        kasus.append(("B: ARCHITECTURE.md di root diperiksa; glob/placeholder dilewati -> 1 PERINGATAN",
                      sum("JALUR" in x for x in jalur().peringatan) == 1))
        (r / "ARCHITECTURE.md").write_text(
            "`src/api/rute.py::daftar`, `src/api/rute.py:12`, `src/api/rute.daftar`, `src/api/ru` (awalan berkas), "
            "`logs/review/x.txt` (diabaikan git), `tools/daftar_rahasia_proyek.py` (opsional kit).\n", encoding="utf-8")
        (r / "tools").mkdir()
        (r / "logs").mkdir()
        (r / ".gitignore").write_text("logs/\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=r, capture_output=True)
        kasus.append(("B: simbol ::, nomor baris, simbol bertitik, awalan nama, folder diabaikan git, berkas opsional kit "
                      "-> tanpa peringatan", not any("JALUR" in x for x in jalur().peringatan)))
        (r / "ARCHITECTURE.md").write_text("".join(f"`src/hilang{i}.py` " for i in range(7)), encoding="utf-8")
        hx = jalur()
        kasus.append(("B: 7 jalur usang di satu berkas -> SATU peringatan berisi jumlah, tidak membanjiri",
                      sum("JALUR" in x for x in hx.peringatan) == 1 and any("7 jalur" in x for x in hx.peringatan)))
        (r / "ARCHITECTURE.md").unlink()
        (r / ".agents" / "rules" / "proyek-api.md").write_text("Lihat [rute](../../src/api/rute.py) dan "
                                                               "[lama](../../docs/HILANG.md).\n", encoding="utf-8")
        hx = jalur()
        kasus.append(("B/F6: tautan .md relatif rusak di modul proyek-* -> PERINGATAN; tautan yang ada -> diam",
                      sum("TAUTAN" in x for x in hx.peringatan) == 1 and not any("rute.py" in x for x in hx.peringatan)))
        (r / ".agents" / "rules" / "proyek-api.md").unlink()

        def jalur_bersih(isi: str) -> list[str]:
            (r / "docs" / "PROJECT.md").write_text(isi, encoding="utf-8")
            return [x for x in jalur().peringatan if "JALUR" in x]

        for folder in ("sprint", "task", "rilis"):  # folder bernama sama dengan awalan cabang, supaya benar-benar diuji
            (r / folder).mkdir()
        kasus.append(("B: nama cabang berawalan baku (sprint/, task/, rilis/) bukan jalur usang",
                      not jalur_bersih("Cabang `sprint/sprint-4`, `task/T1-x`, `rilis/1.7.0`.\n")))
        kasus.append(("B: berkas usang di folder berawalan cabang (ada ekstensi) tetap dilaporkan",
                      "2 jalur" in " ".join(jalur_bersih("`task/lama.py` dan `docs/lama.md`\n"))))
        kasus.append(("B: nama tidak berawalan baku dan bukan cabang git -> tetap dilaporkan",
                      bool(jalur_bersih("Cabang `docs/setup-awal`.\n"))))
        sp_git = dict(cwd=r, capture_output=True, text=True)
        pohon = subprocess.run(["git", "write-tree"], **sp_git).stdout.strip()
        komit = subprocess.run(["git", "-c", "user.name=u", "-c", "user.email=u@x", "commit-tree", "-m", "a", pohon],
                               **sp_git).stdout.strip()
        subprocess.run(["git", "update-ref", "refs/heads/docs/setup-awal", komit], **sp_git)
        subprocess.run(["git", "update-ref", "refs/remotes/origin/docs/dari-remote", komit], **sp_git)
        kasus.append(("B: cabang yang ada di git (lokal atau remote) bukan jalur usang",
                      not jalur_bersih("`docs/setup-awal`, `docs/dari-remote`\n")))
        (r / "docs" / "PROJECT.md").write_text("ok\n", encoding="utf-8")
        for folder in ("sprint", "task", "rilis"):
            (r / folder).rmdir()

        def penanda() -> Hasil:
            hx = Hasil()
            cek_penanda_dokumen(r, hx)
            return hx

        (r / "docs" / "PROJECT.md").write_text("[PERLU KLARIFIKASI: siapa admin?]\n[ASUMSI: satu zona waktu]\n",
                                                encoding="utf-8")
        (r / "PRD.md").write_text("[DIKECUALIKAN: tanpa i18n - disetujui User 2026-12-18]\n", encoding="utf-8")
        hx = penanda()
        kasus.append(("F6: penanda di docs/ dan dokumen spesifikasi root -> PERINGATAN per berkas, bukan GAGAL",
                      sum("PENANDA" in x for x in hx.peringatan) == 2 and not hx.gagal))
        (r / "docs" / "PROJECT.md").write_text("Penanda ditulis `[ASUMSI: ..]` (contoh dalam kode sebaris).\n",
                                                encoding="utf-8")
        (r / "PRD.md").unlink()
        kasus.append(("F6: penanda di dalam kode sebaris (penjelasan) tidak dihitung",
                      not any("PENANDA" in x for x in penanda().peringatan)))

        def isian(nama: str, isi: str) -> list[str]:
            (r / nama).write_text(isi, encoding="utf-8")
            hx = Hasil()
            cek_templat_docs(r, hx)
            (r / nama).unlink()
            return [x for x in hx.peringatan if nama in x and not hx.gagal]

        kasus.append(("isian kosong di PRD/ARCHITECTURE/TASKS -> PERINGATAN, bukan GAGAL (root maupun docs/)",
                      "3 isian" in " ".join(isian("PRD.md", "*[Tuliskan masalah]*\n- *[Contoh: a]*\nMulai [YYYY-MM-DD]\n"))
                      and bool(isian("docs/ARCHITECTURE.md", "| DB | *[Misal: SQLite]* | `[PLANNED]` |\n"))
                      and bool(isian("docs/TASKS.md", "**Sprint**: Sprint 1 - [Nama Sprint]\n"))))
        kasus.append(("dokumen terisi: label status, kotak centang, tautan, contoh dalam kode -> tanpa peringatan",
                      not isian("PRD.md", "**[P1]** Login\n- [ ] Simpan\n- [x] Masuk\n| DB | SQLite | `[PLANNED]` |\n[Nama berkas](a.md)\n"
                                          "Isian ditulis `*[Misal: ..]*`.\n```\n[YYYY-MM-DD]\n```\n*[tautan miring](b.md)*\n")))

        def env_terlacak() -> Hasil:
            hx = Hasil()
            cek_env_terlacak(r, hx)
            return hx

        sp = dict(cwd=r, capture_output=True, text=True)
        subprocess.run(["git", "init", "-q"], **sp)
        (r / ".env.example").write_text("A=\n", encoding="utf-8")
        subprocess.run(["git", "add", ".env.example"], **sp)
        kasus.append(("F6: hanya .env.example terlacak -> tanpa temuan", not env_terlacak().gagal))
        (r / "config").mkdir()
        (r / "config" / ".env.production").write_text("A=nilai-uji\n", encoding="utf-8")
        subprocess.run(["git", "add", "-f", "config/.env.production"], **sp)
        kasus.append(("F6: .env.production terlacak git -> GAGAL (19C butir 7)",
                      any("ENV-TERLACAK" in x for x in env_terlacak().gagal)))
        for nama in (".env.example.local", "Á.txt", "\U0001F601.png"):
            (r / nama).write_text("contoh demo\n", encoding="utf-8")
            subprocess.run(["git", "add", "-f", nama], **sp)
        hx = env_terlacak()
        kasus.append(("F6: templat .env.example.local dan nama non-ASCII terlacak -> tanpa temuan baru, tanpa crash",
                      len(hx.gagal) == 1 and not hx.peringatan))
        (r / "server.pem").write_text("contoh demo, bukan kunci\n", encoding="utf-8")
        subprocess.run(["git", "add", "-f", "server.pem"], **sp)
        kasus.append(("F6: server.pem terlacak -> GAGAL RAHASIA-TERLACAK (daftar rahasia yang sama dengan pagar)",
                      any("RAHASIA-TERLACAK" in x and "server.pem" in x for x in env_terlacak().gagal)))
        import daftar_rahasia as dr_uji  # noqa: PLC0415
        folder_asli = dr_uji.POLA_FOLDER_RAHASIA
        dr_uji.POLA_FOLDER_RAHASIA = [*folder_asli, "kunci-uji"]
        dr_uji._CACHE_RAHASIA.clear()
        try:
            (r / "kunci-uji").mkdir()
            (r / "kunci-uji" / ".gitkeep").write_bytes(b"")
            subprocess.run(["git", "add", "-f", "kunci-uji/.gitkeep"], **sp)
            kasus.append(("F6: .gitkeep kosong di folder rahasia proyek -> tanpa temuan",
                          not any("kunci-uji" in x for x in env_terlacak().gagal)))
            (r / "kunci-uji" / ".gitkeep").write_text("contoh demo\n", encoding="utf-8")
            (r / "kunci-uji" / "a.txt").write_bytes(b"")
            subprocess.run(["git", "add", "-f", "kunci-uji/.gitkeep", "kunci-uji/a.txt"], **sp)
            kasus.append(("F6: .gitkeep BERISI dan berkas kosong lain di folder rahasia -> tetap GAGAL",
                          sum("kunci-uji" in x for x in env_terlacak().gagal) == 2))
        finally:
            dr_uji.POLA_FOLDER_RAHASIA = folder_asli
            dr_uji._CACHE_RAHASIA.clear()
        with tempfile.TemporaryDirectory() as bukan_git:
            hx = Hasil()
            cek_env_terlacak(Path(bukan_git), hx)
            kasus.append(("F6: bukan repo git -> PERINGATAN, bukan dilewati diam-diam",
                          any("tidak bisa diperiksa" in x for x in hx.peringatan) and not hx.gagal))

        def pulih() -> Hasil:
            hx = Hasil()
            cek_kesiapan_pulih(r, hx)
            return hx

        jalur_tmpl = Path(__file__).resolve().parents[1] / "templates" / "OPERATIONS.md"
        # templates/ tidak disalin ke proyek: di proyek, isi templat tiruan yang memuat isian khas templat
        # (juga bila proyek punya salinan templat lama tanpa bagian 6A; laporan Databeat, 22 Des 2026)
        tmpl = jalur_tmpl.read_text(encoding="utf-8") if jalur_tmpl.is_file() else ""
        if not re.search(r"(?m)^## 6A\.", tmpl):
            tmpl = (
            "## 5. Backup\n- Target: [mis. RTO 4 jam]\n\n## 6. Insiden\nx\n\n## 6A. Server down\n1. [...]\n\n## 7. Lain\n")
        (r / "README.md").write_text("| **Fase** | Sprint 2 |\n", encoding="utf-8")
        kasus.append(("I6: belum LIVE -> tanpa peringatan kesiapan pulih", not pulih().peringatan))
        (r / "README.md").write_text("| **Fase** | LIVE - Maintenance (siklus M-2026-12) |\n", encoding="utf-8")
        kasus.append(("I6: LIVE tanpa OPERATIONS.md -> PERINGATAN", any("PULIH" in x for x in pulih().peringatan)))
        (r / "OPERATIONS.md").write_text(tmpl, encoding="utf-8")
        hx = pulih()
        kasus.append(("I6: LIVE + OPERATIONS bagian 5/6A masih templat -> PERINGATAN, bukan GAGAL",
                      any("PULIH" in x and "bagian 5" in x for x in hx.peringatan) and not hx.gagal))
        isi = re.sub(r"(?ms)^## 5\..*?^## 6\. ", "## 5. Backup\nTarget: RTO 4 jam / RPO 24 jam.\n\n## 6. ", tmpl)
        isi = re.sub(r"(?ms)^## 6A\..*?^## 7\. ", "## 6A. Server down\n1. Cek status penyedia.\n\n## 7. ", isi)
        (r / "OPERATIONS.md").write_text(isi, encoding="utf-8")
        kasus.append(("I6: LIVE + bagian 5/6A terisi -> tanpa peringatan kesiapan pulih", not pulih().peringatan))
        (r / "README.md").write_text("| **Fase** | [Sprint 0 / ... / LIVE - Maintenance (siklus M-YYYY-MM)] |\n",
                                     encoding="utf-8")
        (r / "OPERATIONS.md").unlink()
        kasus.append(("I6: baris Fase masih templat (menyebut LIVE di dalam kurung siku) -> bukan LIVE",
                      not pulih().peringatan))
        (r / "README.md").write_text("- **Fase**: LIVE - Maintenance sejak 2026-12-01\n", encoding="utf-8")
        kasus.append(("I6: format butir '- **Fase**: LIVE' dikenali -> PERINGATAN tanpa OPERATIONS",
                      any("PULIH" in x for x in pulih().peringatan)))
        (r / "README.md").write_text("- **Fase**: Sprint N (Hardening) AKTIF; baru sesudah uji dinyatakan LIVE.\n",
                                     encoding="utf-8")
        kasus.append(("I6: kalimat yang sekadar menyebut LIVE -> bukan LIVE", not pulih().peringatan))
        (r / "OPERATIONS.md").write_text("## 5. Backup\nTarget: RTO 4 jam / RPO 24 jam.\n\n## 6. Insiden\nx\n\n"
                                         "## 7. Kalender\n", encoding="utf-8")
        hx = pulih()
        kasus.append(("I6: OPERATIONS ada (produksi) walau belum LIVE, bagian 6A belum ada -> PERINGATAN 6A saja",
                      any("bagian 6A" in x for x in hx.peringatan) and not any("bagian 5" in x for x in hx.peringatan)))
    with tempfile.TemporaryDirectory() as t4:  # 1.7.0: manifest kode tanpa CI
        r = Path(t4)

        def ci() -> list[str]:
            hx = Hasil()
            cek_ci(r, hx)
            return [x for x in hx.peringatan if x.startswith("CI:") and not hx.gagal]

        def tulis(nama: str, isi: str = "x\n") -> None:
            (r / nama).parent.mkdir(parents=True, exist_ok=True)
            (r / nama).write_text(isi, encoding="utf-8")

        for d in ("node_modules", "venv", ".alat"):
            tulis(f"{d}/package.json")
        tulis("a/dalam/go.mod")
        kasus.append(("CI: tanpa manifest (node_modules/venv/folder tersembunyi/dua tingkat diabaikan) -> diam", not ci()))
        tulis("src-tauri/Cargo.toml")
        satu = ci()
        kasus.append(("CI: manifest satu tingkat di bawah root tanpa CI -> PERINGATAN, merujuk 50 C.1 dan templates/ci",
                      len(satu) == 1 and all(x in satu[0] for x in ("src-tauri/Cargo.toml", "50 C.1", "templates/ci"))))
        hasil_ci = []
        for berkas in (".github/workflows/ci.yml", ".github/workflows/u.yaml", ".gitlab-ci.yml", "azure-pipelines.yml",
                       "bitbucket-pipelines.yml", ".circleci/config.yml"):
            tulis(berkas)
            hasil_ci.append(not ci())
            (r / berkas).unlink()
        kasus.append(("CI: keenam bentuk berkas CI dikenali -> diam", all(hasil_ci) and len(ci()) == 1))
        tulis("docs/PROJECT.md", "- CI: Tidak berlaku: prototipe lokal\n")
        kasus.append(("CI: baris `CI: Tidak berlaku: <alasan>` di PROJECT.md -> diam", not ci()))
        tulis("docs/PROJECT.md", "CI: Tidak berlaku: <alasan>\nCI: Tidak berlaku:\n```\nCI: Tidak berlaku: contoh\n```\n")
        kasus.append(("CI: alasan kosong, placeholder, atau di dalam blok kode -> tetap PERINGATAN", len(ci()) == 1))
        tulis("docs/PROJECT.md", "- **CI:** ditunda sampai repo dipindah ke GitHub\n")
        satu = ci()
        kasus.append(("CI: `CI: ditunda sampai <syarat>` -> tetap satu PERINGATAN yang menyebut syaratnya",
                      len(satu) == 1 and "ditunda sampai repo dipindah ke GitHub" in satu[0]))
        tulis("docs/PROJECT.md", "CI: ditunda\nCI: ditunda sampai <syarat>\n")
        kasus.append(("CI: ditunda tanpa syarat -> peringatan biasa",
                      len(ci()) == 1 and "ditunda sampai" not in ci()[0].split("atau tulis")[0]))
        (r / "docs" / "PROJECT.md").unlink()
        kasus.append(("CI: hanya mode proyek, tidak di mode --kit",
                      any(x.startswith("CI:") for x in jalankan(r, False).peringatan)
                      and not any(x.startswith("CI:") for x in jalankan(r, True).peringatan)))

        def hook(isi: str) -> tuple[list[str], list[str]]:  # 1.7.1: git hook ditunda dengan syarat
            tulis("docs/PROJECT.md", isi)
            hx = jalankan(r, False)
            return [x for x in hx.gagal if "git hook" in x], [x for x in hx.peringatan if "git hook" in x]

        g, p = hook("- Hook Git: ditunda sampai laptop kantor siap\n")
        kasus.append(("hook Git ditunda sampai <syarat> -> PERINGATAN menyebut syarat, bukan GAGAL",
                      not g and len(p) == 1 and "laptop kantor siap" in p[0]))
        g, p = hook("| **Hook Git** | Ditunda sampai T014 selesai |\n")
        kasus.append(("hook Git ditunda, bentuk baris tabel -> PERINGATAN", not g and len(p) == 1 and "T014 selesai" in p[0]))
        g, p = hook("| Hook Git kit | 8B butir 2 | Ditunda sampai push pertama | catatan |\n")
        kasus.append(("hook Git ditunda, syarat di kolom ketiga (1.7.2) -> PERINGATAN", not g and len(p) == 1 and "push pertama" in p[0]))
        for isi in ("Hook Git: ditunda\n", "Hook Git: ditunda sampai\n", "Hook Git: ditunda sampai <syarat>\n", "ok\n",
                    "Hook Git: ditunda sampai ...\n", "```\nHook Git: ditunda sampai contoh\n```\n",
                    "Hook Git: tidak ditunda sampai besok\n", "| Hook Git | 8B | tidak ditunda sampai besok |\n",
                    "| Hook Git | 8B | aktif |\n| Lain | x | ditunda sampai besok |\n"):
            g, p = hook(isi)
            kasus.append((f"hook Git tanpa syarat sah ({isi.splitlines()[0]!r}) -> tetap GAGAL", len(g) == 1 and not p))

    with tempfile.TemporaryDirectory() as t5:  # 1.7.1: proyek pribadi, sprint Go Live selesai, README belum LIVE
        r = Path(t5)
        (r / "docs").mkdir()
        kalender = ("| Sprint | Periode | Durasi | Fokus Utama | Status |\n|---|---|---|---|---|\n"
                    "| **Sprint 2** | a | 5 hari | Siapkan bahan Go Live | SELESAI |\n"
                    "| **Sprint 3** | b | 5 hari | **Hardening & Go Live** (rilis) | {} |\n\n"
                    "| ID | Task | Status |\n|---|---|---|\n| TN04 | User ACC sebelum Go Live | DONE |\n")

        def fase(status: str, readme: str, tujuan: str = "- Tujuan produk: Pribadi\n") -> list[str]:
            (r / "docs" / "TASKS.md").write_text(kalender.format(status), encoding="utf-8")
            (r / "docs" / "PROJECT.md").write_text(tujuan, encoding="utf-8")
            (r / "README.md").write_text(readme, encoding="utf-8")
            hx = Hasil()
            cek_fase_live(r, hx)
            return [x for x in hx.peringatan if x.startswith("FASE") and not hx.gagal]

        belum, sudah = "| **Fase** | Hardening & Go Live |\n", "| **Fase** | LIVE - Maintenance (siklus M-2026-12) |\n"
        kasus.append(("FASE: pribadi, sprint Go Live SELESAI, README belum LIVE -> PERINGATAN",
                      len(fase("SELESAI", belum)) == 1 and len(fase("**SELESAI** (2026-12-01)", belum)) == 1
                      and len(fase("SELESAI", belum, "| **Tujuan produk** | Pribadi, Internal kantor |\n")) == 1))
        kasus.append(("FASE: README sudah LIVE -> diam", not fase("SELESAI", sudah)))
        kasus.append(("FASE: sprint Go Live masih AKTIF/BELUM MULAI (sprint lain yang menyebut Go Live selesai) -> diam",
                      not fase("AKTIF", belum) and not fase("BELUM MULAI", belum) and not fase("[BELUM MULAI / AKTIF / SELESAI]", belum)))
        kasus.append(("FASE: bukan pribadi, tujuan belum diisi, atau README tanpa baris Fase -> diam",
                      not fase("SELESAI", belum, "Tujuan produk: Komersial\n") and not fase("SELESAI", belum, "ok\n")
                      and not fase("SELESAI", belum, "Tujuan produk: [Pribadi / Komersial]\n") and not fase("SELESAI", "# x\n")))

    with tempfile.TemporaryDirectory() as t6:  # 1.7.3 D1: HANDOVER/TASKS yang membesar
        r = Path(t6)
        (r / "docs" / "agent-operations").mkdir(parents=True)

        def arsip(handover: int, tasks: int, di: str = "docs/TASKS.md", kit: bool = False) -> list[str]:
            (r / "docs" / "agent-operations" / "HANDOVER.md").write_bytes(b"x" * handover)
            (r / di).write_bytes(b"x" * tasks)
            hx = jalankan(r, kit)
            (r / di).unlink()
            return [x.split()[1] for x in hx.peringatan if x.startswith("ARSIP")] + [x for x in hx.gagal if x.startswith("ARSIP")]

        kasus.append(("ARSIP: HANDOVER dan TASKS tepat di batas -> diam", arsip(20_000, 150_000) == []))
        kasus.append(("ARSIP: di atas batas -> dua PERINGATAN, bukan GAGAL",
                      arsip(20_001, 150_001) == ["docs/agent-operations/HANDOVER.md", "docs/TASKS.md"]))
        kasus.append(("ARSIP: TASKS.md di root proyek juga diperiksa", arsip(1, 150_001, "TASKS.md") == ["TASKS.md"]))
        kasus.append(("ARSIP: mode --kit tidak memeriksa", arsip(20_001, 150_001, kit=True) == []))

    with tempfile.TemporaryDirectory() as t7:  # 1.7.4: arsip di workspace, daftar isinya di docs/ARSIP.md
        r, ws = Path(t7) / "Proyek", Path(t7) / "proyek-workspace" / "arsip" / "dokumen"
        (r / "docs").mkdir(parents=True)

        def daftar(isi: str | None) -> list[str]:
            (r / "docs" / "ARSIP.md").unlink(missing_ok=True)
            if isi is not None:
                (r / "docs" / "ARSIP.md").write_text(isi, encoding="utf-8")
            hx = jalankan(r, False)
            return [x for x in hx.peringatan if x.startswith("ARSIP")] + [x for x in hx.gagal if "ARSIP" in x]

        kasus.append(("ARSIP: workspace belum ada (CI) atau belum punya arsip -> diam", daftar(None) == []))
        (ws / "audit").mkdir(parents=True)
        (ws / "LAMA.md").write_text("x", encoding="utf-8")
        (ws / "audit" / "A1.md").write_text("x", encoding="utf-8")
        tanpa, sebagian = daftar(None), daftar("| Rencana lama | `LAMA.md` |\n")
        kasus.append(("ARSIP: dokumen yang belum tercatat di docs/ARSIP.md disebut namanya",
                      len(tanpa) == 1 and "2 berkas" in tanpa[0] and len(sebagian) == 1 and "audit/A1.md" in sebagian[0]
                      and "LAMA.md" not in sebagian[0]))
        kasus.append(("ARSIP: semua tercatat (nama berkas, atau foldernya) -> diam",
                      daftar("`LAMA.md` `A1.md`") == [] and daftar("`LAMA.md`, `audit/`") == []))
        kasus.append(("ARSIP: nama yang hanya ekor nama lain belum dianggap tercatat", len(daftar("`TULAMA.md`, `audit/`")) == 1))
        (ws / "audit" / "A2.md").write_text("x", encoding="utf-8")
        satu = daftar("`LAMA.md`, `audit/A1.md`")
        kasus.append(("ARSIP: menyebut satu berkas lewat jalurnya tidak mewakili seluruh folder", len(satu) == 1 and "1 berkas" in satu[0] and "audit/A2.md" in satu[0]))
        (r / "docs" / "arsip").mkdir()
        kosong = daftar("`LAMA.md`, `audit/`")
        (r / "docs" / "arsip" / "B.md").write_text("x", encoding="utf-8")
        isi_arsip = daftar("`LAMA.md`, `audit/`")
        kasus.append(("ARSIP: docs/arsip/ berisi -> PERINGATAN; kosong -> diam",
                      kosong == [] and len(isi_arsip) == 1 and "docs/arsip/ masih berisi 1 berkas" in isi_arsip[0]))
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
