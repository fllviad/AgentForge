#!/usr/bin/env python3
"""Hook PreToolUse (matcher: Bash) - pagar perintah shell untuk Claude Code.

Menegakkan secara teknis (bukan pengganti aturan, hanya pagar):
  AGENTS.md 19C   : larangan membaca/mencetak rahasia (termasuk jalan memutar)
  AGENTS.md 34    : larangan staging massal, --no-verify, mematikan git hook
  AGENTS.md 35-36 : operasi Git destruktif, push/merge ke default branch, force push
  AGENTS.md 36B.7 : agent tidak membuat / me-merge / menutup PR lewat CLI
  AGENTS.md 43F.1 : larangan git stash di repo ber-worktree paralel
  AGENTS.md 14/14B: pemasangan global & alat pihak ketiga butuh ACC (ask)
  AGENTS.md 15-16 : migrasi / DDL / hapus data di database butuh ACC (ask)
  AGENTS.md 19/26 : larangan mematikan proses berdasarkan NAMA
  HANDOVER_PROTOCOL 4.4: pipe-to-shell, rm -rf di luar folder sementara, jangan mengakali pagar

Keputusan dikumpulkan dari SEMUA segmen perintah; DITOLAK selalu menang atas TANYA:
  - DITOLAK  -> exit 2 + alasan di stderr (model melihat alasannya; jangan diakali).
  - TANYA    -> JSON permissionDecision "ask" (User yang memutuskan = ACC).
  - LOLOS    -> exit 0 tanpa keluaran (alur izin normal berlaku).
Galat apa pun di pagar = DITOLAK (fail-closed).

Hanya pustaka standar. Uji: python .claude/hooks/test_guards.py
"""
from __future__ import annotations

import ast
import fnmatch
import functools
import json
import os
import posixpath
import re
import shlex
import subprocess
import sys
import warnings
from pathlib import Path

ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or str(Path(__file__).resolve().parents[2])


def muat_teks(jalur: Path):
    """Modul dari teks `.py`-nya, bukan lewat import: `.pyc` dan folder paket bernama sama tidak ikut dijalankan (1.11.0, laporan Spectrack)."""
    modul = type(sys)(jalur.stem)
    modul.__file__ = str(jalur)
    exec(compile(jalur.read_bytes(), str(jalur), "exec", dont_inherit=True), modul.__dict__)
    return modul


try:
    DR, GALAT_DR = muat_teks(Path(ROOT) / "tools" / "daftar_rahasia.py"), ""
except FileNotFoundError:
    DR, GALAT_DR = None, "tools/daftar_rahasia.py tidak ditemukan"
except Exception as _e:  # noqa: BLE001 - mis. tools/daftar_rahasia_proyek.py tidak sah (fail-closed)
    DR, GALAT_DR = None, str(_e)

DEFAULT_BRANCH_TETAP = {"main", "master"}
BATAS_PANJANG_PERINTAH = 16 * 1024  # byte UTF-8; di atasnya ditolak (review 1.4.2 putaran 5, keputusan User)
TENGGAT_DETIK = 10  # pemeriksaan lebih lama = tolak; batas waktu hook 30 s (review 1.4.2 putaran 6, keputusan User)
# Pesan penolakan (1.7.3, B5): bila ada bentuk aman, alasan memuat `Boleh:` + bentuk itu saja. Tanpa `Boleh:` = dilarang mutlak atau
# hanya User yang memutuskan, dan `pesan_tolak` menambahkan LAPOR.
LAPOR = "Tidak ada bentuk lain yang boleh dicoba: berhenti dan lapor; hanya User yang bisa memutuskan."
SARAN_PANJANG = ("Boleh: pecah menjadi beberapa perintah, atau tulis DATA panjang (pesan commit, teks) ke berkas lewat alat "
                 "Write lalu rujuk berkasnya (mis. `git commit -F <berkas>`). Perintah terlarang tetap dilarang di "
                 "dalam skrip.")
SARAN_SEBUT = ("Boleh: `ls` atau `test -f` (PowerShell: `Test-Path`) untuk memeriksa keberadaannya, dan `.env.example` untuk NAMA variabel. Bila nama itu hanya "
               "teks (pesan commit, catatan, pola pencarian): tulis teksnya ke berkas lewat alat Write (mis. lalu "
               "`git commit -F <berkas>`), atau cari dengan alat Grep.")
SARAN_ADD = "Boleh: `git add <berkas> <berkas>` dengan nama yang tertulis satu per satu (daftarnya dari `git status --short`)."
SARAN_KOMIT = "Boleh: `git add <berkas>` lalu `git commit -m \"...\" -- <berkas>`, nama berkas tertulis satu per satu."
SARAN_PUSH = "Boleh: sesudah User mengetik \"push\", satu perintah tersendiri dengan cabang literal, mis. `git push -u origin HEAD:<cabang>` dengan `<cabang>` = nama cabang kerja, bukan default branch."
SARAN_HAPUS = ("Boleh: `rm <berkas>` dengan nama yang tertulis satu per satu. Folder hanya `logs/<subfolder>`, folder sementara, dan artefak build "
               "(`dist`, `node_modules`) di dalam proyek: di Bash `rm -rf <folder>`, di PowerShell `Remove-Item -Recurse <folder>` tanpa `-Force`. "
               "Isi yang belum dikomit, data penting, atau di luar proyek: ACC User dulu (AGENTS.md 11 butir 3-4); `rm -rf` pada folder selain itu "
               "tetap ditolak sesudah ACC.")
SARAN_LANGSUNG = "Boleh: tulis perintahnya langsung, tanpa pembungkus bersarang."
SARAN_PAGAR = "Boleh: ubah lewat alat Edit atau Write; User akan ditanya."
SARAN_ENV = "Boleh: baca NAMA variabel dari `.env.example`, atau `test -n \"$NAMA\"` (PowerShell: `Test-Path env:NAMA`) untuk memeriksa satu variabel terisi."
SARAN_UNDUH = ("Boleh: simpan dulu ke berkas di `logs/` lalu baca isinya. Untuk data JSON: `curl ... | jq`, `curl ... | python -m json.tool`, "
               "atau `curl ... | python -c '<kode yang hanya membaca>'`.")


def pesan_tolak(alasan: list[str]) -> str:
    if all("Boleh:" in a for a in alasan):
        return " | ".join(dict.fromkeys(alasan))
    return " | ".join(dict.fromkeys(a.split(" Boleh:")[0] for a in alasan)) + f" {LAPOR}"  # larangan mutlak menang: saran lain tidak ditampilkan


SHELL = {"bash", "sh", "zsh", "dash", "ksh", "fish", "pwsh", "powershell", "powershell.exe", "pwsh.exe",
         "cmd", "cmd.exe", "bash.exe", "sh.exe"}
# Pembungkus: nama -> (opsi yang mengambil nilai, jumlah argumen posisi yang dilewati sebelum perintah)
PEMBUNGKUS = {
    "sudo": ({"-u", "-g", "-C", "-h", "-p"}, 0), "doas": ({"-u"}, 0), "command": (set(), 0),
    "builtin": (set(), 0), "exec": ({"-a"}, 0), "nohup": (set(), 0), "time": ({"-f", "-o"}, 0),
    "env": ({"-u", "-C", "-S", "--chdir", "--unset", "--split-string"}, 0), "nice": ({"-n"}, 0), "ionice": ({"-c", "-n", "-p"}, 0),
    "chrt": (set(), 1), "timeout": ({"-s", "-k", "--signal", "--kill-after"}, 1),
    "stdbuf": ({"-i", "-o", "-e"}, 0), "watch": ({"-n", "-d"}, 0),
    # `-i`, `-l`, `-e`, `--replace`: nilainya hanya boleh menempel, jadi kata berikutnya sudah perintah (review R4-1.5.1)
    "xargs": ({"-a", "-I", "-n", "-P", "-d", "-L", "-s", "-E", "--arg-file", "--delimiter",
               "--max-args", "--max-procs"}, 0),
    "parallel": ({"-j", "-S", "--jobs"}, 0),
    # Git Bash/Linux: `winpty rm X`, `setsid rm X`, `busybox rm X` menjalankan perintah sesudahnya (review R2 T6)
    "winpty": (set(), 0), "setsid": (set(), 0), "busybox": (set(), 0),
    # `taskset MASK cmd`, `flock FILE cmd` (review R3 RENDAH/security)
    "taskset": (set(), 1), "flock": ({"-w", "--wait", "--timeout", "-E", "--conflict-exit-code"}, 1),  # taskset -c = bendera
    "unbuffer": (set(), 0),
}
PEMBACA_AMAN_RAHASIA = {"ls", "dir", "test", "[", "stat", "file", "git-check-ignore", "git-ls-files", "git-status"}
TARGET_TERLINDUNG = re.compile(
    r"(^|[/\\])(default-branch|perintah-cek|sinkron_adapter\.py|guard_\w+\.py|pagar_proyek\w*\.\w+|run_hook\.sh|daftar_rahasia(_proyek)?\.py|"
    r"pre-commit|pre-push|AGENTS\.md|CLAUDE\.md)$", re.IGNORECASE)
# Keluaran bernama mirip pagar proyek bukan pagar HANYA di folder bernama `logs`, dan sesudah `logs/` jalurnya tertulis utuh (1.7.0).
KELUARAN_LOG = re.compile(r"(^|[/\\])logs[/\\](?:[\w-][\w.-]*[/\\])*pagar_proyek\w*\.(?:txt|log|json)$", re.IGNORECASE)


PATH_TERLINDUNG = re.compile(
    r"(\.git[/\\]hooks|tools[/\\]git-hooks|\.claude[/\\](hooks|agents|skills|settings)|\.agents[/\\](rules|prompts|hooks|agents|skills|workflows)|\.agents[/\\](hooks|rules)\.json|\.gemini[/\\]|GEMINI\.md$|"
    r"tools[/\\](default-branch|perintah-cek|daftar_rahasia(_proyek)?(?:\.py|[/\\]|$)|cek_|pindai_|bukti_review|jalankan_regresi|izin_pagar)|(^|[/\\])(AGENTS|CLAUDE)\.md$)",
    re.IGNORECASE)
# Izin sementara (tools/izin_pagar.py, 1.8.0): hanya User yang membukanya, di terminal sendiri.
_BUKA_IZIN = re.compile(r"izin_pagar(?:\.py)?['\",\s]+buka\b", re.IGNORECASE)
_BERKAS_IZIN = re.compile(r"izin_aturan\.json|[/\\]\.agentforge(?![\w-]|[/\\]+alat(?![\w-]))|\bimport\s+izin_pagar\b|\bizin_pagar\s+import\b", re.IGNORECASE)
ENV_TERLARANG = re.compile(r"^(DEVAGENT_\w*|GIT_CONFIG\w*|GIT_DIR|GIT_COMMON_DIR|GIT_WORK_TREE|GIT_INDEX_FILE|GIT_EXEC_PATH|"
                           r"GIT_SSH_COMMAND|LD_PRELOAD)$", re.IGNORECASE)
KUNCI_CONFIG_TERLARANG = re.compile(r"^(core\.hookspath|alias\..*|remote\..*\.push|remote\..*\.pushurl|push\.default|"
                                    r"remote\.pushdefault|branch\..*\.(merge|pushremote|remote)|core\.worktree|include\..*|includeif\..*|"
                                    r"remote\..*\.(fetch|url)|url\..*)$", re.IGNORECASE)
# Status cabang efektif sepanjang satu rangkaian perintah (checkout/switch/cd mengubahnya).
STATUS = {"cabang": None, "tidak_pasti": False}


class Keputusan(Exception):
    def __init__(self, jenis: str, alasan: str, kode: str = ""):
        super().__init__(alasan)
        self.jenis = jenis
        self.alasan = alasan
        self.kode = kode  # kategori aturan; hanya "jarak-jauh" yang boleh dilonggarkan pagar_proyek.py


# Kontrak pagar tambahan proyek (AgentForge 1.1; modul platform-claude-code.md "Pagar tambahan proyek"):
# `.claude/hooks/pagar_proyek.py` (opsional) dijalankan SETELAH pemeriksaan kit. DENY kit selalu menang; pagar
# proyek tetap dijalankan supaya larangannya ikut tampil (1.7.4). Pagar proyek boleh MENAMBAH deny/ask, dan hanya boleh mengubah ASK berkode
# "jarak-jauh" (ssh/scp/sftp) menjadi allow lewat penanda "allow-ssh-bacasaja". Galat = ditahan (fail-closed).
KODE_JARAK_JAUH = "jarak-jauh"
PENANDA_PROYEK_SSH = "allow-ssh-bacasaja"
PAGAR_PROYEK = "pagar_proyek.py"


def tolak(alasan: str):
    raise Keputusan("deny", alasan)


def tanya(alasan: str):
    raise Keputusan("ask", alasan)


KUMPULAN: list[Keputusan] = []


def coba(fn, *args):
    """Jalankan satu pemeriksa; tampung keputusannya tanpa menghentikan pemeriksa lain."""
    try:
        fn(*args)
    except Keputusan as k:
        KUMPULAN.append(k)


# Folder kerja yang MUNGKIN berlaku untuk target relatif (cwd payload + setiap tujuan `cd` di rangkaian perintah).
# Target berkas pagar dicocokkan terhadap SEMUA kemungkinan ini (review 5, N2): `cd .agents && echo {} > hooks.json`.
CWD_KANDIDAT: list[str] = []
MODE_PECAH = {"komentar": True}
CWD_STATUS = {"tidak_pasti": False}
NAMA_PAGAR_POLOS = re.compile(
    r"^(hooks\.json|rules\.json|settings(\.local)?\.json|guard_\w+\.py|pagar_proyek\w*\.\w+|stop_\w+\.py|run_hook\.sh|test_\w+\.py|"
    r"default-branch|perintah-cek|daftar_rahasia(_proyek)?\.py|sinkron_adapter\.py|pre-commit|pre-push|AGENTS\.md|CLAUDE\.md|"
    r"GEMINI\.md)$", re.IGNORECASE)


def terlindung(target: str) -> bool:
    """True bila target (relatif terhadap salah satu cwd kandidat, dinormalkan) adalah berkas aturan/pagar."""
    if not target:
        return False
    mentah = target.strip("'\"").replace("\\", "/")
    win = DR.normalkan_nama_windows(mentah) if DR else mentah
    if win and win != mentah and _terlindung(win):  # `AGENTS.md.`, `"CLAUDE.md "`, `x::$DATA` (1.4.2 P1)
        return True
    if DR and any(_terlindung(p) or _terlindung(DR.normalkan_nama_windows(p))  # nama pendek 8.3 (1.5.0 A)
                  for base in (CWD_KANDIDAT or [ROOT]) for p in [DR.nama_panjang(mentah, base)] if p):
        return True
    return _terlindung(mentah)


# Contoh jalur pagar untuk mencocokkan GLOB di posisi tulis (`>AGENTS.m?`, `.gi?/config`; 1.5.0 A).
SAMPEL_PAGAR = ("AGENTS.md", "CLAUDE.md", "GEMINI.md", ".claude/settings.json", ".claude/settings.local.json",
                ".claude/hooks/guard_bash.py", ".claude/hooks/run_hook.sh", ".claude/agents/x.md", ".claude/skills/x/SKILL.md",
                ".agents/hooks.json", ".agents/rules.json", ".agents/rules/x.md", ".agents/skills/x/SKILL.md",
                ".claude/hooks/guard_files.py", ".claude/hooks/pagar_proyek.py", ".claude/hooks/test_guards.py",
                ".claude/hooks/stop_x.py", ".agents/prompts/x.md", ".agents/hooks/x.py", ".agents/agents/x.md",
                ".agents/workflows/x.md", ".git/config", ".git/HEAD", ".git/hooks/pre-commit", ".git/hooks/pre-push",
                ".gemini/settings.json", ".gemini/x", "tools/default-branch", "tools/perintah-cek",
                "tools/daftar_rahasia.py", "tools/daftar_rahasia_proyek.py", "tools/sinkron_adapter.py",
                "tools/git-hooks/pre-commit", "tools/git-hooks/pre-push", "tools/cek_kit.py", "tools/pindai_rahasia.py",
                "tools/bukti_review.py", "tools/jalankan_regresi.py", "pre-commit", "pre-push", "guard_bash.py", "run_hook.sh", "settings.json",
                "settings.local.json", "hooks.json", "rules.json")


def glob_menyasar_pagar(target: str) -> bool:
    """True bila target berupa glob (* ? [) yang bisa cocok berkas pagar. Glob tanpa huruf/angka sama sekali
    (`*`, `*/*`) tidak dihitung (terlalu umum)."""
    t = target.strip("'\"").replace("\\", "/")
    if not (any(ch in t for ch in "*?[") or re.search(r"[+@!]\(", t)) or not re.search(r"[A-Za-z0-9]", t):
        return False  # extglob `+(m)` ikut (review R2 S6)
    t = re.sub(r"^(\./)+", "", t).lower()
    if DR is not None:
        t = DR.glob_bash(t)  # `[^x]`, `[[:alpha:]]` (review putaran 2)
    import fnmatch
    # Glob relatif terhadap folder kerja kandidat di dalam repo (`cd tools && echo x > sinkron*`; review 1.5.0 A)
    akar = posixpath.normpath(ROOT.replace("\\", "/")).lower()
    awalan = {""}
    for base in CWD_KANDIDAT:
        b = posixpath.normpath(base.replace("\\", "/")).lower()
        if b.startswith(akar + "/"):
            awalan.add(posixpath.relpath(b, akar) + "/")
    return any(fnmatch.fnmatchcase(s.lower(), a + t) or fnmatch.fnmatchcase(s.lower(), "*/" + a + t)
               or ("/" not in t and not a and fnmatch.fnmatchcase(posixpath.basename(s).lower(), t) and "/" not in s)
               for s in SAMPEL_PAGAR for a in awalan)


def _terlindung(mentah: str) -> bool:
    calon = {mentah, posixpath.normpath(mentah) if mentah else mentah}
    if not mentah.startswith(("/", "~")) and not re.match(r"^[A-Za-z]:/", mentah):
        for base in CWD_KANDIDAT or [ROOT]:
            gabung = posixpath.normpath(posixpath.join(base.replace("\\", "/"), mentah))
            calon.add(gabung)
            akar = posixpath.normpath(ROOT.replace("\\", "/"))
            if gabung == akar or gabung.startswith(akar + "/"):
                calon.add(posixpath.relpath(gabung, akar))
    else:
        calon.add(posixpath.normpath(mentah))
    if (os.environ.get("DEVAGENT_CWD_TIDAK_PASTI") == "1" or CWD_STATUS["tidak_pasti"]) \
            and "/" not in mentah and NAMA_PAGAR_POLOS.search(posixpath.basename(mentah)):
        return True  # cwd terminal tidak diketahui (manage_task): nama berkas pagar polos dianggap terlindung
    # Isi folder `.git` (config, HEAD, ref, hook) juga terlindung dari tulis/hapus/salin/pindah lewat shell, termasuk
    # sesudah `cd .git` (review putaran 2: `cp x .git/config`, `sed -i .. .git/config`, `cd .git && echo x > config`)
    return any((TARGET_TERLINDUNG.search(c) and not KELUARAN_LOG.search(c)) or PATH_TERLINDUNG.search(c)
               or re.search(r"(^|/)\.git/.", c, re.I) for c in calon if c)


def basis_folder() -> list[str]:
    """Folder kerja untuk cek FOLDER pagar utuh: folder efektif hasil lacakan `cd` di segmen sebelumnya bila pasti;
    bila tidak, semua kandidat (lebih ketat)."""
    if STATUS.get("cwd_efektif") and not CWD_STATUS["tidak_pasti"]:
        return [STATUS["cwd_efektif"]]
    return CWD_KANDIDAT or [ROOT]


def kandidat_cwd(cmd: str, cwd: str) -> list[str]:
    """Semua folder kerja yang mungkin: cwd payload + tujuan cd/pushd/Set-Location/Push-Location (tanpa peka huruf,
    opsi dilewati) + folder `git -C` (review 6, B2)."""
    hasil = [cwd]
    cur = cwd
    pola = r"(?:^|[;&|\n(]|\s)(cd|chdir|pushd|push-location|set-location|sl)\s+([^;&|\n)]*)"
    ps = ALAT["nama"] == "PowerShell"
    for m in re.finditer(pola, cmd, re.IGNORECASE):
        teks = m.group(2).replace("\\", "/") if ps else m.group(2)  # `cd C:\`, `cd .\web`: `\` bukan escape di PowerShell (1.7.2)
        try:
            tok = shlex.split(teks, posix=True)
        except ValueError:
            tok = teks.split()
        d, ambil = None, False
        for a in tok:
            if ambil:
                d = a; break
            if a.lower() in ("-path", "-literalpath"):
                ambil = True; continue
            if a.startswith("-"):
                continue
            d = a; break
        if not d:
            continue
        d = d.replace("\\", "/")
        if "$" in d or "`" in d or "%" in d or (ps and d[0] in "(["):
            CWD_STATUS["tidak_pasti"] = True  # tujuan cd dari variabel (review 7, RENDAH-4) atau ekspresi `cd (Split-Path $PWD)`
            continue
        if ps and re.match(r"~(/|$)", d):
            d = os.path.expanduser(d).replace("\\", "/")
        elif ps and re.fullmatch(r"[A-Za-z]:", d):  # `cd D:` = folder terakhir di drive itu
            CWD_STATUS["tidak_pasti"] = True
            continue
        cur = d if d.startswith("/") or re.match(r"^[A-Za-z]:/", d) else posixpath.join(cur.replace("\\", "/"), d)
        hasil += [posixpath.normpath(cur), posixpath.normpath(posixpath.join(cwd.replace("\\", "/"), d))]
        # `cd .git.` (Win32 membuang titik akhir) dan `cd .g?t` (glob): tambahkan bentuk yang dibuka sungguhan dan
        # folder pagar yang cocok dengan glob (review R2 T5)
        alt = []
        if DR is not None:
            alt.append(DR.normalkan_nama_windows(d))
        if any(ch in d for ch in "*?["):
            akhir_d = d.rstrip("/").rsplit("/", 1)
            induk_d, nama_d = (akhir_d[0] + "/", akhir_d[1]) if len(akhir_d) == 2 else ("", akhir_d[0])
            pola_d = DR.glob_bash(nama_d) if DR is not None else nama_d
            alt += [induk_d + n for n in (".git", ".claude", ".agents", ".gemini", "hooks", "tools", "git-hooks")
                    if fnmatch.fnmatchcase(n, pola_d) or fnmatch.fnmatchcase(n.upper(), pola_d.upper())]
        for a2 in alt:
            if a2 and a2 != d:
                hasil.append(posixpath.normpath(a2 if a2.startswith("/") or re.match(r"^[A-Za-z]:/", a2)
                                                else posixpath.join(cwd.replace("\\", "/"), a2)))
    for m in re.finditer(r"\benv\s+(?:-C|--chdir)[\s=]+(['\"]?)([^\s'\";&|]+)\1", cmd):
        d = m.group(2).replace("\\", "/")
        hasil.append(d if d.startswith("/") else posixpath.normpath(posixpath.join(cwd.replace("\\", "/"), d)))
    for m in re.finditer(r"\bgit\s+(?:\S+\s+)*?-C\s+(['\"]?)([^\s'\";&|]+)\1", cmd):
        d = m.group(2).replace("\\", "/")
        if "$" not in d:
            hasil.append(d if d.startswith("/") else posixpath.normpath(posixpath.join(cwd.replace("\\", "/"), d)))
    if DR is not None:  # `cd CLAUDE~1 && echo x > settings.json`: folder kerja nama pendek 8.3 (review putaran 2)
        hasil += [p for h in hasil for p in [DR.nama_panjang(h)] if p]
    return list(dict.fromkeys(hasil))


def gabung_sambungan(cmd: str) -> str:
    r"""Gabungkan sambungan baris seperti shell: `\` + baris baru (jumlah backslash ganjil) dan backtick PowerShell
    + baris baru, HANYA di luar kutip tunggal dan di luar komentar `#` (review 5, N1). Dipanggil SETELAH heredoc
    dibuang, jadi isi heredoc tidak ikut digabung."""
    out, i, q, komentar = [], 0, None, False
    while i < len(cmd):
        ch = cmd[i]
        if komentar:
            out.append(ch)
            if ch == "\n":
                komentar = False
            i += 1
            continue
        if q == "'":
            out.append(ch)
            if ch == "'":
                q = None
            i += 1
            continue
        # bash: `\`+LF dihapus TANPA spasi (`.e\<LF>nv` = `.env`); PowerShell: backtick+LF = spasi (review 6, B3)
        if ch in "\\`" and cmd[i + 1:i + 2] == "\n":
            out.append("" if ch == "\\" else " "); i += 2; continue
        if ch in "\\`" and cmd[i + 1:i + 3] == "\r\n":
            out.append("" if ch == "\\" else " "); i += 3; continue
        if ch == "\\" and i + 1 < len(cmd):
            out.append(cmd[i:i + 2]); i += 2; continue
        if q == '"':
            out.append(ch)
            if ch == '"':
                q = None
            i += 1
            continue
        if ch in "'\"":
            q = ch
        elif ch == "#" and (i == 0 or cmd[i - 1] in " \t\n;&|("):
            komentar = True
        out.append(ch)
        i += 1
    return "".join(out)


# ---------------------------------------------------------------------------
# Utilitas
# ---------------------------------------------------------------------------

class NamaDefault(set):
    """Himpunan default branch yang dicocokkan TANPA peka huruf (git di Windows/macOS dengan core.ignorecase=true
    membaca `MAIN` sebagai `main`; review 1.2.2 putaran 3: `git fetch origin x:MAIN` menggeser main)."""
    def __contains__(self, x) -> bool:
        return isinstance(x, str) and any(x.casefold() == d.casefold() for d in self)


def default_branches() -> set[str]:
    """Selalu {main, master} DITAMBAH isi tools/default-branch (bukan pengganti). Env TIDAK dipakai."""
    nama = NamaDefault(DEFAULT_BRANCH_TETAP)
    f = Path(ROOT) / "tools" / "default-branch"
    try:
        if f.is_file():
            isi = f.read_text(encoding="utf-8").strip()
            if isi:
                nama.add(isi.splitlines()[0].strip())
    except OSError:
        pass
    return nama


_CACHE_GIT: dict = {}


def git_out(args: list[str], cwd: str) -> str:
    kunci = (tuple(args), cwd)  # cache per pemanggilan hook (daftar_pagar 1.5.0 bagian 6)
    if kunci not in _CACHE_GIT:
        try:
            r = subprocess.run(["git", *args], cwd=cwd or None, capture_output=True, text=True, timeout=4)
            _CACHE_GIT[kunci] = r.stdout.strip() if r.returncode == 0 else ""
        except Exception:
            _CACHE_GIT[kunci] = ""
    return _CACHE_GIT[kunci]


# Penerima heredoc ditentukan dari TOKEN perintah di pipa yang sama (review 1.5.0 putaran 3), bukan regex teks:
# `\bash`, `'bash'`, `timeout 5 bash`, `nice -n 5 bash` dikenali lewat shlex + buang_pembungkus. Penerima yang tidak
# dikenal = isi diperiksa sebagai perintah (gagal-tertutup); hanya penerima DATA yang dikenal yang membuang isinya.
NAMA_SHELL_HEREDOC = {"bash", "sh", "zsh", "dash", "ksh", "mksh", "fish", "pwsh", "powershell", "cmd", "eval", "source",
                      ".", "busybox", "exec"}
NAMA_INTERP_HEREDOC = re.compile(r"^(python[0-9.]*|py|node|ruby|perl|php|deno|bun)$")
NAMA_DATA_HEREDOC = {"cat", "tee", "git", "gh", "glab", "grep", "egrep", "fgrep", "rg", "head", "tail", "wc", "sort",
                     "uniq", "cut", "tr", "jq", "yq", "diff", "cmp", "column", "fold", "fmt", "iconv", "md5sum",
                     "sha1sum", "sha256sum", "base64", "xxd", "less", "more", "true", ":", "printf", "echo", "nl",
                     "rev", "tac", "paste", "dos2unix", "unix2dos"}
SUBST_HEREDOC = re.compile(r"\$\(\s*cat\s*<<")
# Nilai opsi PESAN (bukan jalur berkas): -m/--message git, -b/--body/-t/--title/--notes gh/glab. `-F`/`--file`/
# `--body-file` adalah JALUR, jadi isi heredoc di sana diperiksa sebagai argumen (review putaran 3).
OPSI_PESAN = re.compile(r"(?:^|\s)(?:-m|--message|-b|--body|--title|--description|--subject)=?$")


def _samar_aritmetika(b: str) -> str:
    """Samarkan ekspresi aritmetika `$((..))`, `((..))`, dan `$[..]` (kurung bersarang dihitung): `<<` di dalamnya
    adalah geser bit, bukan heredoc. Ekspresi yang tidak tertutup di baris ini dibiarkan."""
    out = list(b)
    i = 0
    while i < len(b):
        m = re.match(r"\$\(\(|\(\(|\$\[", b[i:])
        if not m:
            i += 1
            continue
        buka = m.group()[-1]
        tutup = ")" if buka == "(" else "]"
        j, tingkat = i + len(m.group()), 1
        while j < len(b) and tingkat:
            if b[j] == buka:
                tingkat += 1
            elif b[j] == tutup:
                tingkat -= 1
            j += 1
        if tingkat:
            break  # tanpa penutup di baris ini: sisa baris dibiarkan (O(n); review R3 RENDAH waktu)
        if buka == "(" and b[j:j + 1] != ")":
            i += len(m.group())
            continue
        akhir = j + 1 if buka == "(" else j
        for k in range(i, akhir):
            out[k] = "x"
        if not m.group().startswith("$"):
            out[akhir - 1] = " "  # `((1))#..`: sesudah perintah aritmetika, `#` adalah komentar (review R3)
        i = akhir
    return "".join(out)


def _samarkan_lanjut(b: str, tumpukan: list) -> tuple[str, list]:
    """Samarkan isi kutip satu baris dengan status kutip yang BERLANJUT dari baris sebelumnya (`tumpukan`).
    Konteks: `'`, `$'`, `"`, `$(`, `(` (di dalam `$(`), backtick. Di dalam `"`, `$(..)` dan backtick adalah kode lagi
    (heredoc di `"$(cat <<'EOF'` sah). Komentar `#` di awal kata (konteks kode) disamarkan sampai akhir baris.
    Panjang hasil = panjang baris (indeks tetap sejajar)."""
    b2 = _samar_aritmetika(b)  # $((..)), ((..)), $[..] (review 7, RENDAH-1; bersarang: review R2 T1)
    out = list(b2)
    t = list(tumpukan)
    i, n = 0, len(b2)
    batas = True  # posisi awal kata (untuk `#` komentar)
    while i < n:
        ctx = t[-1] if t else ""
        ch = b2[i]
        if ctx in ("${", "$["):
            buka, tutup = ("{", "}") if ctx == "${" else ("[", "]")
            if ctx == "${" and ch == "\\":
                # `${x//\{/}`: kurawal ber-escape bukan tingkat baru (review keamanan R4 K1)
                for k in range(i, min(i + 2, n)):
                    out[k] = "x"
                i += 2; continue
            if ctx == "${" and ch in ("'", '"'):
                t.append(ch); out[i] = "x"; i += 1; continue  # `${x:-"{"}`: kutip di dalam ${..} (R4 K1)
            if ch == buka:
                t.append(ctx)
            elif ch == tutup:
                t.pop()
            out[i] = "x"; i += 1; continue
        if ctx == "'":
            if ch == "'":
                t.pop()
            out[i] = "x"; i += 1; batas = False; continue
        if ctx in ("$'", '"'):
            if ch == "\\":
                for k in range(i, min(i + 2, n)):
                    out[k] = "x"
                i += 2; continue
            if ch == ctx[-1]:
                t.pop(); out[i] = "x"; i += 1; batas = False; continue
            if ctx == '"' and ch == "$" and b2[i + 1:i + 2] == "(":
                t.append("$("); i += 2; batas = True; continue
            if ctx == '"' and ch == "$" and b2[i + 1:i + 2] == "{":
                # `"${x:-"..."}"`: kutip ganda BERSARANG di dalam ${..} (review R5 KRITIS)
                t.append("${"); out[i] = out[i + 1] = "x"; i += 2; continue
            if ctx == '"' and ch == "`":
                t.append("`"); i += 1; batas = True; continue
            out[i] = "x"; i += 1; continue
        # konteks kode: puncak, `$(`, `(`, backtick
        if ch == "\\":
            for k in range(i, min(i + 2, n)):
                out[k] = "x"
            i += 2; batas = False; continue
        if ch == "#" and batas:
            for k in range(i, n):
                out[k] = "x"
            break
        if ch == "'":
            t.append("'"); out[i] = "x"; i += 1; batas = False; continue
        if ch == "$" and b2[i + 1:i + 2] == "'":
            t.append("$'"); out[i] = out[i + 1] = "x"; i += 2; batas = False; continue
        if ch == '"':
            t.append('"'); out[i] = "x"; i += 1; batas = False; continue
        if ch == "$" and b2[i + 1:i + 2] in ("{", "["):
            # `${x:-<<A }`, `$[1<<E ]`: isi ekspansi bukan operator (review R3). Masuk TUMPUKAN supaya yang tidak
            # tertutup di akhir baris tetap berlanjut ke baris berikutnya (kepala heredoc bersambung; review R4)
            t.append("$" + b2[i + 1]); out[i] = out[i + 1] = "x"; i += 2; batas = False; continue
        if ch == "$" and b2[i + 1:i + 2] == "(":
            t.append("$("); i += 2; batas = True; continue
        if ch == "(" and ctx in ("$(", "("):
            t.append("("); i += 1; batas = True; continue
        if ch == ")" and ctx in ("$(", "("):
            # sesudah `)` penutup subshell `( .. )`, `#` adalah komentar; sesudah `$(..)` masih di tengah kata (R3)
            batas = t.pop() == "("; i += 1; continue
        if ch == "`":
            if ctx == "`":
                t.pop(); batas = False
            else:
                t.append("`"); batas = True
            i += 1; continue
        batas = ch in " \t;&|()"  # `(true)#..`: komentar sesudah subshell tingkat atas (review R3)
        i += 1
    return "".join(out), t


def _pipa_heredoc(b: str, samar: str, pos: int) -> tuple[list[str], int, bool]:
    """Tahap-tahap pipa (teks asli) yang memuat posisi `pos`, indeks tahap heredoc, dan apakah pipa berlanjut ke
    baris berikutnya (baris berakhir `|`). Pemisah dicari di teks tersamar (di luar kutip)."""
    batas = [(m.start(), m.end(), m.group()) for m in re.finditer(r"\|\||&&|;|\|&?|(?<![<>&])&(?![>&])", samar)]
    seg, awal, pemisah = [], 0, []
    for s, e, g in batas:
        seg.append((awal, s)); pemisah.append(g); awal = e
    seg.append((awal, len(b)))
    k = next((j for j, (s, e) in enumerate(seg) if s <= pos <= e), len(seg) - 1)
    kiri = k
    while kiri > 0 and pemisah[kiri - 1] in ("|", "|&"):
        kiri -= 1
    kanan = k
    while kanan < len(seg) - 1 and pemisah[kanan] in ("|", "|&"):
        kanan += 1
    tahap = [b[s:e] for s, e in seg[kiri:kanan + 1]]
    lanjut = bool(tahap) and not tahap[-1].strip() and kanan > 0 and pemisah[kanan - 1] in ("|", "|&")
    return tahap, k - kiri, lanjut


def _token_tahap(teks: str) -> tuple[str, list[str], list[str]]:
    """(nama perintah inti, token, pembungkus yang dilewati) satu tahap pipa: kutip/escape dibuang (shlex)."""
    try:
        tok = shlex.split(teks, posix=True)
    except ValueError:
        tok = teks.split()
    while tok and tok[0] in ("(", "{", "!", "then", "do", "else", "elif", "if", "while", "until", "time", "coproc"):
        tok = tok[1:]
    dilewati: list[str] = []
    try:
        tok, dilewati = buang_pembungkus(tok)
    except Keputusan:
        pass  # variabel terlarang: ditolak pemeriksa lain; di sini cukup nama perintahnya
    if not tok:
        return "", [], dilewati
    if "$" in tok[0] or "`" in tok[0]:
        return "$dinamis", tok, dilewati
    nama = os.path.basename(tok[0].replace("\\", "/")).lower()
    return (nama[:-4] if nama.endswith(".exe") else nama), tok, dilewati


def _isi_sebagai_kata(isi: list[str], satu_kata: bool = False) -> str:
    """Isi heredoc yang menjadi ARGUMEN (hasil `$(..)`/xargs tidak diurai ulang shell): karakter operator, komentar,
    kutip, dan brace di-escape supaya baris sintetis tidak berubah makna; glob `* ? [` dibiarkan (deteksi glob)."""
    teks = " ".join(x.strip() for x in isi)
    teks = re.sub(r"([#;|&<>()$`\"'\\{}])", r"\\\1", teks)
    return re.sub(r"\s", r"\\ ", teks) if satu_kata else teks


# Pemicu "shell" pagar aff649a, dipertahankan sebagai lapis TAMBAHAN (hanya membuat lebih ketat; review R3): shell
# di awal baris, sesudah `|`, `;`, `&`, `(`, `$(`, di belakang pembungkus umum; `source`/`.` dari stdin; `eval`.
# Dijalankan pada teks TERSAMAR (isi kutip disamarkan), jadi `--title "fix eval bug"` tidak memicu.
# Alternatif saling lepas (`-..`, `NAMA=..` berawalan huruf, `angka..`) dan berbatas: tanpa tumpang tindih `1=1`
# (ReDoS; review R4 RENDAH, R5 SEDANG)
_AWALAN_JALAN = (r"(?:(?:env|exec|command|sudo|nohup|nice|time|stdbuf|timeout|setsid|winpty|busybox)\b"
                 r"(?:\s+(?:-\S+|[A-Za-z_]\w*=\S*|\d\S*)){0,12}\s+){0,4}")
_PEMICU_SHELL = re.compile(
    r"(?:^|[|;&({]|\$\()\s*" + _AWALAN_JALAN + r"(?:\S*/)?(bash|sh|zsh|dash|ksh|mksh|fish|pwsh|powershell|cmd)(\.exe)?\b"
    r"|(?:^|[|;&({])\s*" + _AWALAN_JALAN + r"(source|\.)\s+(/dev/stdin|/dev/fd/\d+|/proc/self/fd/\d+|-)(\s|$)"
    r"|(?:^|[\s;&|({])eval(?=\s|$)", re.IGNORECASE)
_PENJALAN_LAIN = re.compile(r"^(pythonw|pypy[0-9.]*|lua[0-9.]*|luajit|julia|rscript|r|tclsh|wish|groovy|osascript|"
                            r"jshell|sqlite3?|ssh|docker|podman|kubectl|nsenter|chroot|gdb|lldb|expect|vim?|nvim|emacs|"
                            r"ed|red|ex|view|rvim)$")  # editor baris dari heredoc (`ed -s F <<EOF`+`w AGENTS.md`; R5)
_OPSI_PANJANG_TANPA_NILAI = {"--no-warnings", "--trace-warnings", "--enable-source-maps", "--no-deprecation",
                             "--experimental-modules", "--harmony", "--version", "--verbose", "--quiet", "--watch",
                             "--trace-deprecation", "--unhandled-rejections=strict"}
# Opsi interpreter yang membuat kode datang dari argumen/stdin/modul, bukan dari berkas skrip
_OPSI_KODE_INTERP = set("cmieEpran")


def _interp_baca_kode(tok: list[str]) -> bool:
    """True bila interpreter (tok[0]) bisa menjalankan KODE dari heredoc/argumen: tanpa skrip, skrip `-`/`/dev/..`,
    atau opsi -c/-m/-e/-i/.. (review R3: `python -m code <<EOF`, `python -c "exec(input())" <<EOF`)."""
    lewati = False
    for a in tok[1:]:
        if lewati:
            lewati = False
            continue
        if a == "-" or a.startswith(("/dev/", "/proc/", "<(", ">(")):
            return True
        if a.startswith("--"):
            if a.split("=", 1)[0] in ("--eval", "--print", "--interactive", "--command"):
                return True
            if "=" not in a and a not in _OPSI_PANJANG_TANPA_NILAI:
                return True  # opsi panjang tak dikenal mungkin bernilai (`node --redirect-warnings w.js`; review R4)
            continue
        if a.startswith("-"):
            if set(a[1:]) & _OPSI_KODE_INTERP:
                return True
            lewati = a in ("-X", "-W", "-I", "-C", "-x", "-d", "-0", "-l")  # opsi bernilai (`-X utf8`; review R3)
            continue
        # Skrip berkas biasa hanya bila berbentuk nama berkas berakhiran (gagal-tertutup; review R3 K1)
        return not re.search(r"\.(py|pyw|js|mjs|cjs|ts|rb|pl|pm|php)$", a, re.IGNORECASE)
    return True


def _mode_heredoc(b: str, samar: str, mulai: int, akhir: int, sambung: bool) -> tuple[str | None, str]:
    """Tentukan cara isi heredoc diperiksa: ("shell", ""), ("interp", nama), ("argumen", awalan),
    ("penugasan", "NAMA="), atau (None, "") bila penerimanya data yang dikenal. Ragu = "shell"."""
    tahap, k, lanjut = _pipa_heredoc(b, samar, mulai)
    if sambung or lanjut or b.rstrip().endswith("\\"):
        return "shell", ""  # penerima di baris lain (`bash \`+LF`<<EOF`, `cat <<EOF \`+LF`| bash`; gagal-tertutup)
    samar_tanpa = samar[:mulai] + " " * (akhir - mulai) + samar[akhir:]
    info = [_token_tahap(t.replace(b[mulai:akhir], " ", 1) if j == k else t) for j, t in enumerate(tahap)]
    if any(nama in NAMA_SHELL_HEREDOC for nama, _, _ in info):
        KONTEKS["heredoc_shell"] = True
    interp_kode = next((nama for j, (nama, tok, _) in enumerate(info)
                        if j >= k and NAMA_INTERP_HEREDOC.match(nama) and _interp_baca_kode(tok)), "")
    # Pemicu shell DAN interpreter sekaligus (`python3 - eval <<EOF`): ("shell", interp) = isi diperiksa dua cara
    if _PEMICU_SHELL.search(samar_tanpa):
        return "shell", interp_kode
    if any(nama in NAMA_SHELL_HEREDOC or nama == "$dinamis" for nama, _, _ in info):
        return "shell", interp_kode
    if interp_kode:
        return "interp", interp_kode
    m_ps_i = re.search(r"[<>]\(\s*(?:\S*/)?(python[0-9.]*|py|node|ruby|perl|php|deno|bun)\b", samar_tanpa)
    if m_ps_i:
        return "interp", m_ps_i.group(1).lower()  # `tee >(python3) <<EOF` (review R3)
    if re.search(r"[<>]\(", samar_tanpa):
        return "shell", ""  # substitusi proses `>(..)`/`<(..)` di baris heredoc: penerima tidak pasti (review R3)
    # xargs/parallel dikenali dari daftar pembungkus (token, bukan teks: `x\args`, `"xa"rgs`; review R3)
    for j in range(k, len(info)):
        nama, tok, dilewati = info[j]
        if any(d in ("xargs", "parallel") for d in dilewati) or nama in ("xargs", "parallel"):
            return "argumen", "xargs " + " ".join(shlex.quote(t) for t in (tok if nama not in ("xargs", "parallel") else tok[1:]))
    m_sub = SUBST_HEREDOC.search(b)
    if m_sub and m_sub.start() < mulai:
        awalan = b[:m_sub.start()]
        mulai_seg = max([m.end() for m in re.finditer(r"\|\||&&|;|\|", samar[:m_sub.start()])] or [0])
        seg = awalan[mulai_seg:].rstrip().rstrip("\"'").rstrip()
        nama_seg, tok_seg, _ = _token_tahap(seg) if seg else ("", [], [])
        data_saja = all(nama in NAMA_DATA_HEREDOC for nama, _, _ in info[k:])
        if OPSI_PESAN.search(seg) and _subperintah_pesan(nama_seg, tok_seg) and b[m_sub.start() - 1:m_sub.start()] == '"' \
                and data_saja:
            return None, ""  # hanya `-m "$(cat <<..)"` pesan commit/tag/merge/notes/stash, gh/glab --body/--title
        m_var = re.search(r"(?:^|[\s;&|(])([A-Za-z_]\w*)=$", seg)
        if m_var:
            return "penugasan", m_var.group(1) + "="
        return "argumen", awalan.rstrip().rstrip("\"'")
    # Grup/subshell `( .. )`, `{ .. }` di baris heredoc: penerima tidak pasti (review R3: `(bash; cat) <<EOF`)
    if re.search(r"(?<!\$)\(|\)|(?:^|\s)\{|\}", re.sub(r"\$\([^()]*\)", "", samar_tanpa)):
        return "shell", ""
    if all(nama in NAMA_DATA_HEREDOC or (NAMA_INTERP_HEREDOC.match(nama) and not _interp_baca_kode(tok))
           for nama, tok, _ in info):
        return None, ""
    if any(_PENJALAN_LAIN.match(nama) for nama, _, _ in info):
        # penerima yang menjalankan bahasa lain (`sqlite3 .shell`, `lua`, `ssh host`): isi bukan sintaks shell (R4)
        KUMPULAN.append(Keputusan("ask", "Isi heredoc dijalankan oleh penerima yang tidak diperiksa pagar "
                                         f"(`{next(n for n, _, _ in info if _PENJALAN_LAIN.match(n))}`); pastikan isinya."))
    return "shell", ""


def _subperintah_pesan(nama: str, tok: list[str]) -> bool:
    """git commit/tag/merge/notes/stash (bukan `git branch -m` = ganti nama), gh/glab."""
    if nama in ("gh", "glab"):
        return True
    if nama != "git":
        return False
    i = 1
    while i < len(tok) and tok[i].startswith("-"):
        i += 2 if tok[i] in ("-C", "-c") else 1
    return i < len(tok) and tok[i] in ("commit", "tag", "merge", "notes", "stash")


def _baca_penutup(s: str, i: int) -> tuple[str, bool, int] | None:
    """Kata penutup heredoc mulai s[i] menurut aturan kata bash: (nilai tanpa kutip, berkutip/escape, indeks akhir).
    `<<\\EOF`, `<<'E.X'`, `<<E-1`, `<<1`, `<<E\\ X` (review keamanan R4 K2). None bila tidak ada kata/kutip terbuka."""
    nilai: list[str] = []
    kutip, j = False, i
    while j < len(s) and s[j] not in " \t;&|<>()":
        c = s[j]
        if c == "'":
            k = s.find("'", j + 1)
            if k < 0:
                return None
            nilai.append(s[j + 1:k]); kutip = True; j = k + 1
        elif c == '"':
            k = j + 1
            while k < len(s) and s[k] != '"':
                if s[k] == "\\" and k + 1 < len(s) and s[k + 1] in '$`"\\':
                    k += 1
                nilai.append(s[k]); k += 1
            if k >= len(s):
                return None
            kutip = True; j = k + 1
        elif c == "\\":
            if j + 1 >= len(s):
                return None
            nilai.append(s[j + 1]); kutip = True; j += 2
        elif c == "$" and s[j + 1:j + 2] in ("(", "{", "["):
            # `<<$(x)`: bash memasukkan `$(..)`/`${..}`/`$[..]` utuh ke kata penutup, tanpa ekspansi (review R5)
            buka = s[j + 1]
            tutup = {"(": ")", "{": "}", "[": "]"}[buka]
            k, tingkat = j + 2, 1
            while k < len(s) and tingkat:
                tingkat += (s[k] == buka) - (s[k] == tutup)
                k += 1
            if tingkat:
                return None
            nilai.append(s[j:k]); j = k
        elif c == "`":
            k = s.find("`", j + 1)
            if k < 0:
                return None
            nilai.append(s[j:k + 1]); j = k + 1
        else:
            nilai.append(c); j += 1
    return ("".join(nilai), kutip, j) if j > i else None


def kutip_terbuka(teks: str) -> bool:
    """True bila pemindai kutip pagar berakhir dengan kutip/`$(`/backtick/`${` yang belum ditutup. Bash menolak
    perintah seperti itu, jadi bila ini terjadi pagar kemungkinan SALAH MEMBACA batas heredoc/kutip (review keamanan
    R4: akar K1-K5). Dipakai untuk TANYA (gagal-tertutup)."""
    tumpukan: list = []
    for b in teks.split("\n"):
        _, tumpukan = _samarkan_lanjut(b, tumpukan)
    return bool(tumpukan)


# Kode Python yang bisa menjalankan string sebagai perintah shell (sengaja lebar: sekadar menyebut = dianggap bisa)
_PY_BISA_SHELL = re.compile(r"subprocess|system|popen|exec|spawn|\bpty\b|eval|__import__|importlib|getattr"
                            r"|getoutput|pexpect|invoke|fabric", re.I)
# Penerima keluaran Python yang menjalankan backtick di dalamnya (review R4-1.5.1)
_PIPA_KE_BACKTICK = re.compile(r"\b(perl|ruby|php|at|batch|ssh|bash|sh|zsh|dash|ksh|fish|eval|source)\b")


# Kode Python yang TIDAK bisa mendaftar berkas atau menjalankan perintah menurut pohon sintaksnya (1.7.2). Daftar putih modul; nama
# yang tidak dikenal boleh, nama yang mirip pelaksana/pendaftar tidak. Dipakai supaya teks di dalam string (`.*`, contoh perintah
# PowerShell) tidak dibaca sebagai glob atau perintah.
_MODUL_MURNI = {"re", "sys", "json", "os", "pathlib", "io", "csv", "collections", "itertools", "datetime", "time", "textwrap", "html", "math",
                "statistics", "hashlib", "difflib", "string", "unicodedata", "typing", "yaml", "tomllib", "ast", "decimal", "copy", "random"}
_NAMA_TIDAK_MURNI = re.compile(
    r"glob|fnmatch|listdir|scandir|walk|iterdir|system|popen|subprocess|shell|exec|spawn|fork|getoutput|getattr|import|eval|^vars$|"
    r"locals|breakpoint|attrgetter|methodcaller|modules|startfile|builtin|posix|unsafe|loader|^input$|^__(?!(?:name|file|init|main|doc)__$)", re.I)


@functools.lru_cache(maxsize=32)
def _py_murni(kode: str) -> bool:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            pohon = ast.parse(kode)
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            return False
    for n in ast.walk(pohon):
        nama = []
        if isinstance(n, ast.Name):
            nama = [n.id]
            if n.id == "compile":
                return False
        elif isinstance(n, ast.Attribute):
            nama = [n.attr]
            if n.attr == "compile" and not (isinstance(n.value, ast.Name) and n.value.id == "re"):
                return False
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            asal = [n.module or ""] if isinstance(n, ast.ImportFrom) else [a.name for a in n.names]
            if any(a.split(".")[0] not in _MODUL_MURNI for a in asal) or any(a.name == "*" for a in n.names):
                return False
            nama = [b for a in n.names for b in (a.name, a.asname) if b]
            if "compile" in nama and asal != ["re"]:
                return False
        if any(map(_NAMA_TIDAK_MURNI.search, nama)):
            return False
    return True


def buang_heredoc(cmd: str) -> str:
    """Hapus isi heredoc (<<EOF ... EOF) bila penerimanya DATA yang dikenal (mis. pesan commit, `cat > berkas`).
    Penerima shell/eval/source atau tidak dikenal: isi diperiksa sebagai perintah; interpreter tanpa skrip:
    `<interp> -c <isi>`; `$(cat <<..)` dan xargs: isi menjadi argumen (review 6 B7; review 1.5.0 putaran 2-3).
    Status kutip berlanjut antarbaris (`echo "x`+LF+`<<EOF "` bukan heredoc). Here-string `<<<` dan geser
    aritmetika `$((1 << X))` BUKAN heredoc (review 6, B5)."""
    baris = cmd.split("\n")
    hasil, penutup, mode, isi, interp = [], None, None, [], ""
    ps_tutup = None
    tumpukan: list = []
    lanjut_kepala, isi_mentah, penutup_kutip, penutup_tab, kedalaman_op = False, [], False, False, 0
    kepala_teks, pos_op, sisa_sambung, dalam_subst = "", 0, "", False

    def tutup_isi():
        if mode in ("interp", "shell") and interp and isi:
            kode = chr(10).join(isi)
            # Penutup berkutip: bash tidak menyentuh isinya, dan backtick tidak bermakna di Python. Dibaca sebagai teks
            # kecuali kodenya bisa meneruskan string ke shell (laporan Pochi, 22 Des 2026: catatan berisi `git add .`).
            if mode == "interp" and penutup_kutip and re.fullmatch(r"python[0-9.]*|py", interp) \
                    and (not _PY_BISA_SHELL.search(kode) or _py_murni(kode)) and not _PIPA_KE_BACKTICK.search(kepala_teks[pos_op:]):
                # Contoh hapus PowerShell/cmd di dalam string juga teks, bila kodenya murni dan keluarannya tidak dialirkan (1.7.2)
                if not re.search(r"[|`(]|\beval\b", kepala_teks) and _py_murni(kode):
                    kode = re.sub(r"\b(?:remove-item|(?:rd|rmdir)(?=\s+/s))", "x", kode, flags=re.I)
                kode = kode.replace("`", " ")
            hasil.append(f"{interp} -c {shlex.quote(kode)}")
        if mode == "argumen" and isi:
            hasil.append(f"{interp} {_isi_sebagai_kata(isi)}")
        if mode == "penugasan" and isi:
            hasil.append(f"{interp}{_isi_sebagai_kata(isi, satu_kata=True)}")

    for b in baris:
        if ps_tutup is not None:
            # Isi here-string PowerShell @' ... '@ / @" ... "@ = data (review 7, RENDAH-7)
            if b.lstrip().startswith(ps_tutup):
                ps_tutup = None
                hasil.append(b.lstrip()[2:])
            continue
        m_ps = re.search(r"(?:^|[\s=(,])@(['\"])\s*$", b) \
            if penutup is None and not tumpukan and ALAT["nama"] == "PowerShell" else None  # bash: `@'` kutip biasa (R4)
        if m_ps and _samarkan_lanjut(b, [])[0][m_ps.end(1) - 2] == "@":
            # `@'` di awal kata dan DI LUAR kutip/komentar (review R3: `echo "x @"`, `# @'` bukan here-string)
            q = m_ps.group(1)
            ps_tutup = q + "@"
            hasil.append(b[:b.rfind("@" + q)] + " ''")
            continue
        if penutup is not None and lanjut_kepala:
            # Baris kepala heredoc bersambung `\`+LF: baris ini masih PERINTAH, isi heredoc baru mulai sesudah baris
            # logis selesai (`cat <<E \`+LF+`&& rm X`; review R2 T1)
            hasil.append(b)
            _, tumpukan = _samarkan_lanjut(b, tumpukan)
            lanjut_kepala = b.endswith("\\") or len(tumpukan) > kedalaman_op
            kepala_teks += " " + b.rstrip("\\")
            if not lanjut_kepala:
                # Penerima bisa ada di baris sambungan (`cat <<EOF \`+LF+`| xargs rm`; review R3): mode dihitung ulang
                # dari baris logis; hanya dipakai bila LEBIH ketat dari "shell" (argumen/interp)
                samar_k = _samarkan_lanjut(kepala_teks, [])[0]
                mode2, interp2 = _mode_heredoc(kepala_teks, samar_k, pos_op, pos_op + 1, False)
                if mode2 in ("argumen", "interp"):
                    mode, interp = mode2, interp2
            continue
        if penutup is not None:
            isi_mentah.append(b)
            # Penutup TANPA kutip: bash menggabung `\`+LF sebelum membandingkan penutup (`EO\`+LF+`F`; review R4)
            if not penutup_kutip and b.endswith("\\"):
                sisa_sambung += b[:-1]
                banding = None
            else:
                banding = (sisa_sambung + b) if not penutup_kutip else b
                sisa_sambung = ""
            # Di dalam `$(`, bash 5.2 juga mengakhiri heredoc pada baris `PENUTUP)...`; sisa baris sesudah penutup
            # (mulai `)`) adalah PERINTAH lagi (review keamanan R4 K4: `x=$(cat <<EOF`+LF+`hi`+LF+`EOF)`+LF+`rm X`)
            sisa_tutup = None
            if banding is not None and dalam_subst:
                bt = banding.lstrip("\t") if penutup_tab else banding
                if bt.startswith(penutup + ")"):
                    sisa_tutup = bt[len(penutup):]
            # Penutup harus SAMA PERSIS seperti bash (`EOF ` dengan spasi belakang bukan penutup); `<<-` hanya membuang
            # tab di DEPAN (review keamanan R5 TINGGI-1: dulu `.strip()` menutup lebih awal dari bash)
            if banding is not None and (banding == penutup or sisa_tutup is not None
                                        or (penutup_tab and banding.lstrip("\t") == penutup)):
                badan = "\n".join(isi_mentah[:-1])
                if not penutup_kutip and mode != "shell" and re.search(r"[$`]", badan):
                    # Penutup TANPA kutip: SELURUH isi diekspansi sekaligus seperti di dalam ".." (`\`+LF digabung dulu),
                    # jadi `$(..)`/backtick DIJALANKAN apa pun penerimanya (review R2 T2, R3: substitusi lintas baris).
                    # Satu baris sintetis `: "<isi>"` (\ dan " di-escape: selalu seimbang).
                    badan = badan.replace("\\\n", "")
                    hasil.append(': "' + badan.replace("\\", "\\\\").replace('"', '\\"') + '"')
                tutup_isi()
                penutup, mode, isi = None, None, []
                hasil.append(sisa_tutup or "")
                if sisa_tutup:
                    _, tumpukan = _samarkan_lanjut(sisa_tutup, tumpukan)
            elif mode == "shell":
                hasil.append(b)
                if interp:
                    isi.append(b)
            else:
                if mode in ("interp", "argumen", "penugasan"):
                    isi.append(b)
            continue
        sambung = bool(hasil) and hasil[-1].rstrip().endswith("\\")
        tumpukan_awal = tumpukan
        samar, tumpukan = _samarkan_lanjut(b, tumpukan)
        m0 = re.search(r"(?<!<)<<(?!<)-?[ \t]*", samar)
        m = _baca_penutup(b, m0.end()) if m0 else None
        if m:
            penutup = m[0]
            penutup_tab = "-" in m0.group()
            isi_mentah, sisa_sambung = [], ""
            penutup_kutip = m[1]
            mulai, akhir = m0.start(), m[2]
            if re.search(r"(?<!<)<<(?!<)", samar[akhir:]):
                # Beberapa heredoc di satu baris (`cat <<A <<B`): bash mengantre semuanya, pagar hanya melacak yang
                # pertama (review keamanan R5 TINGGI-2) = TANYA
                KUMPULAN.append(Keputusan("ask", "Lebih dari satu heredoc `<<` di satu baris; batas isinya tidak bisa "
                                                 "dilacak pasti oleh pagar. Pecah menjadi perintah terpisah."))
            b_asli = b
            mode, interp = _mode_heredoc(b, samar, mulai, akhir, sambung)
            b = b[:mulai] + " " + b[akhir:]
            # Kepala heredoc berlanjut ke baris berikut bila baris diakhiri `\` ATAU kutip/`$(`/backtick yang dibuka
            # SESUDAH `<<` belum ditutup (`cat <<EOF; echo "`+LF+`"; git push ..`; review R3 K3). `"$(cat <<'EOF'`
            # tidak berlanjut: kedalamannya sama dengan di posisi `<<`.
            tumpukan_op = _samarkan_lanjut(b_asli[:mulai], tumpukan_awal)[1]
            kedalaman_op = len(tumpukan_op)
            dalam_subst = "$(" in tumpukan_op
            kepala_teks, pos_op = b.rstrip("\\"), mulai
            lanjut_kepala = b.endswith("\\") or len(tumpukan) > kedalaman_op
        hasil.append(b)
    tutup_isi()
    if penutup is not None and mode != "shell":
        # Penutup tidak pernah ditemukan: kemungkinan heredoc palsu (`$[1<<E ]`, kutip yang salah baca). Gagal-
        # tertutup: baris yang tadi dianggap isi juga diperiksa sebagai perintah (review R2 T1).
        hasil.extend(isi_mentah)
    return "\n".join(hasil)


_AWAL_PASTI = re.compile(r"'[^']*'|\"(?:[^\"\\`$]|\\[^\r\n]|\$(?=\w))*\"|\\[^\r]|\$(?=\w)|[^'\"\\#`$<\r]", re.S)


def _sebut_berkas_samar(cmd: str, awal: int) -> bool:
    """Baris mulai `awal` memuat, di luar kutip, wildcard atau nama berawalan titik: `sed -n \\`, lalu `-E .e* -e p` (review 1.11.1-c).
    Baris seperti itu tidak digabung, jadi dinilai seperti 1.11.0."""
    akhir = cmd.find("\n", awal)
    polos = re.sub(r"'[^']*'|\"[^\"]*\"", " ", cmd[awal:akhir if akhir >= 0 else len(cmd)])
    return bool(re.search(r"[*?\[{]|(?:^|[\s=:/\\])\.\w", polos))


def sambung_pasti(cmd: str) -> str:
    """Gabungkan `\\`+LF di perintah Bash untuk bentuk kedua dan ketiga, hanya bila tidak bisa menyembunyikan perintah (1.11.1: `sed -i \\`, lalu
    `-e 's/a .*/b/'` di baris berikutnya dulu dibaca sebagai perintah `-e`). Dua syarat sekaligus:
    (1) baris berikutnya diawali opsi (`-e` bukan nama perintah), atau baris ini berakhir `&&`, `||`, `|` (pemisahnya tetap ada);
    (2) belum ada tanda yang membuat letak kutip, komentar, atau heredoc tidak pasti: `#`, `<`, backtick, `$` selain `$nama`, CR, kutip yang
    tidak tertutup, dan `\\`+LF di dalam kutip ganda (review 1.11.1: `<\\`+LF+`<` dan `$\\`+LF+`(` terbentuk sesudah digabung).
    Perintah yang menyebut nama rahasia di mana pun, juga di dalam kutip, tidak digabung sama sekali (review 1.11.1-d)."""
    if "\\\n" not in cmd or DR is None or DR.menyebut_berkas_rahasia((cmd + " " + re.sub(r"['\"\\]", "", cmd)).replace(":", " ")):
        return cmd
    hasil, i = [], 0
    while i < len(cmd):
        m = _AWAL_PASTI.match(cmd, i)
        if not m:
            break
        gabung = m[0] == "\\\n" and not _sebut_berkas_samar(cmd, m.end()) and (re.match(r"[ \t]*--?[A-Za-z]", cmd[m.end():m.end() + 200]) or re.search(r"(?:&&|(?<!\\)\|)[ \t]*\Z", cmd[max(0, i - 20):i]))
        hasil.append("" if gabung else m[0])
        i = m.end()
    return "".join(hasil) + cmd[i:]


def pecah_segmen(cmd: str) -> list[str]:
    r"""Pecah pada ; && || | & dan baris baru DI LUAR tanda kutip (teks dalam kutip tetap utuh).
    MODE_PECAH["komentar"]=False: `#` tidak dianggap komentar dan `\`+LF tetap pemisah (varian ketat; review 6, B1)."""
    seg, buf, q, i = [], [], None, 0
    while i < len(cmd):
        ch = cmd[i]
        if q:
            buf.append(ch)
            if ch == "\\" and q in ('"', "$'") and i + 1 < len(cmd):
                buf.append(cmd[i + 1]); i += 2; continue
            if ch == q or (q == "$'" and ch == "'"):
                q = None
            i += 1
            continue
        if ch == "'" and i > 0 and cmd[i - 1] == "$":
            q = "$'"; buf.append(ch); i += 1; continue  # ANSI-C quote: `\'` di dalamnya tidak menutup (review 6, B1)
        if ch in "'\"":
            q = ch; buf.append(ch); i += 1; continue
        if not MODE_PECAH["komentar"] and ch == "#" and (i == 0 or cmd[i - 1] in " \t\n;&|("):
            # Varian ketat: `#` dianggap komentar HANYA sampai pemisah berikutnya (; & | baris baru), supaya isi
            # komentar tidak jadi argumen (review 7, SEDANG-1) tetapi perintah sesudah `;` tetap diperiksa (B1).
            while i < len(cmd) and cmd[i] not in ";&|\n\r":
                i += 1
            continue
        if MODE_PECAH["komentar"] and ch == "#" and (i == 0 or cmd[i - 1] in " \t\n;&|("):
            # Komentar sampai akhir baris dibuang; `\` di dalam komentar bukan sambungan (review 5, N1).
            while i < len(cmd) and cmd[i] != "\n":
                i += 1
            continue
        if ch == "\\" and i + 1 < len(cmd):
            if not MODE_PECAH["komentar"] and cmd[i + 1] in "\r\n":
                seg.append("".join(buf)); buf = []; i += 2; continue
            buf.append(cmd[i:i + 2]); i += 2; continue
        dua = cmd[i:i + 2]
        if dua in ("&&", "||"):
            seg.append("".join(buf)); buf = []; i += 2; continue
        if ch == "&":
            sebelum = cmd[i - 1] if i else ""
            sesudah = cmd[i + 1] if i + 1 < len(cmd) else ""
            if sebelum in "<>" or sesudah == ">":  # 2>&1, &>, >&
                buf.append(ch); i += 1; continue
            seg.append("".join(buf)); buf = []; i += 1; continue
        if ch in ";|\n\r":
            seg.append("".join(buf)); buf = []; i += 1; continue
        buf.append(ch)
        i += 1
    seg.append("".join(buf))
    hasil = []
    for s in seg:
        s = s.strip()
        # buang pembuka subshell/blok dan kata kunci shell di depan perintah
        while True:
            # `time -p`/`time --`, `coproc [NAMA] {`, `function NAMA [()]` (review 1.5.0 A putaran 2)
            s2 = re.sub(r"^(\(|\{|\)|\}|!|then\b|do\b|else\b|elif\b|if\b|while\b|until\b"
                        r"|time\b(?:\s+(?:-p|--)(?=\s|$))*|coproc\b(?:\s+[A-Za-z_]\w*(?=\s*\{))?"
                        r"|function\s+[^\s(){};|&]+(?:\s*\(\s*\))?)\s*", "", s)
            if s2 == s:
                break
            s = s2
        # `\)` di ujung bukan penutup subshell (`eval echo \$\(cat .env\)`; review 1.4.2 putaran 4)
        s = re.sub(r"\s*(?<!\\)[)}]+\s*$", "", s)
        if s and s not in ("fi", "done", "esac"):
            hasil.append(s)
    return hasil


PERINTAH_WINDOWS = re.compile(
    r"^\s*(del|erase|ri|rd|rmdir|copy|move|ren|rename|type|more|remove-item|clear-content|clc|set-content|sc|"
    r"add-content|ac|out-file|new-item|ni|rename-item|rni|move-item|mi|copy-item|cpi|get-content|gc|"
    r"set-location|sl|push-location|attrib|icacls|select-string|sls)\b", re.IGNORECASE)


def token_dari(seg: str) -> list[str]:
    # Perintah gaya Windows/PowerShell: `\` adalah pemisah folder, bukan escape (`del .agents\hooks.json`; review 6)
    if "\\" in seg and PERINTAH_WINDOWS.match(seg) and not re.search(r"\\[ \"'$`]", seg):
        seg = seg.replace("\\", "/")
    try:
        return shlex.split(seg, posix=True)
    except ValueError:
        return seg.split()


def opsi(arg: str, *nama: str) -> bool:
    """True bila arg sama dengan salah satu opsi, atau singkatan unik opsi panjang (git menerimanya)."""
    a = arg.split("=", 1)[0]
    for n in nama:
        if a == n:
            return True
        if n.startswith("--") and a.startswith("--") and len(a) >= 4 and n.startswith(a):
            return True
    return False


OPSI_AMBIL_BERNILAI = {"--depth", "--deepen", "--shallow-since", "--shallow-exclude", "-j", "--jobs", "--upload-pack",
                       "--negotiation-tip", "--server-option", "-o", "--filter", "--recurse-submodules-default",
                       "--refmap", "-X", "--strategy-option", "-s", "--strategy", "--rebase", "--log", "--cleanup",
                       "--gpg-sign", "-S", "--signoff", "--into-name"}


def nama_buat_paksa(sub: str, args: list[str], j: int):
    """Nama cabang untuk opsi buat-paksa (`checkout -B`, `switch -C`, `--force-create`), termasuk kluster seperti
    `-qB main` dan `-Cmain`. None bila args[j] bukan opsi itu."""
    a = args[j]
    huruf = "B" if sub == "checkout" else "C"
    if a.startswith("--"):
        if opsi(a, "--force-create") and sub == "switch":
            return a.split("=", 1)[1] if "=" in a else (args[j + 1] if j + 1 < len(args) else "")
        return None
    k = kluster_pendek(a)
    if huruf not in k:
        return None
    sisa = k.split(huruf, 1)[1]
    return sisa if sisa else (args[j + 1] if j + 1 < len(args) else "")


def posisional(args: list[str], bernilai=OPSI_AMBIL_BERNILAI) -> list[str]:
    """Argumen posisi; nilai opsi yang ditulis terpisah (`--depth 1`) tidak dihitung sebagai posisi."""
    hasil, lewati = [], False
    for a in args:
        if lewati:
            lewati = False
            continue
        if a.startswith("-"):
            if a in bernilai and a not in ("--rebase", "--log", "--gpg-sign", "-S", "--signoff"):
                lewati = True
            continue
        hasil.append(a)
    return hasil


def kluster_pendek(arg: str) -> str:
    if arg.startswith("-") and not arg.startswith("--") and len(arg) > 1:
        return arg[1:]
    return ""


def env_split_string(o: str):
    """`env -S`/`--split-string`: nilai yang menempel ('' bila nilainya token berikut); None bila bukan opsi itu."""
    if o == "--split-string":
        return ""
    if o.startswith("--"):  # getopt_long menerima singkatan unik: `--s`, `--split`, `--spl=..` (putaran 4)
        kepala, sama, nilai = o.partition("=")
        if len(kepala) >= 3 and "--split-string".startswith(kepala):
            return nilai if sama else ""
        return None
    if o.startswith("-"):
        for k, ch in enumerate(o[1:], 1):
            if ch in "uCa":  # opsi bernilai lain: sisa kluster adalah nilainya
                return None
            if ch == "S":
                return o[k + 1:]
    return None


def buang_pembungkus(tok: list[str]) -> tuple[list[str], list[str]]:
    """Kembalikan (perintah inti, daftar pembungkus yang dilewati)."""
    dilewati = []
    i = 0
    while i < len(tok):
        t = tok[i]
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t):
            if ENV_TERLARANG.match(t.split("=", 1)[0]):
                tolak(f"Menyetel `{t.split('=', 1)[0]}` dari perintah agent dilarang (dapat mematikan git hook atau "
                      "mengubah perilaku pagar; HANDOVER_PROTOCOL 4.4).")
            i += 1
            continue
        nama = os.path.basename(t).lower()
        if nama.endswith(".exe"):  # `env.exe`, `timeout.exe` (review 1.4.2 putaran 4)
            nama = nama[:-4]
        if nama in PEMBUNGKUS:
            dilewati.append(nama)
            ambil_nilai, lewat_posisi = PEMBUNGKUS[nama]
            i += 1
            pecah = None
            while i < len(tok) and tok[i].startswith("-") and tok[i] != "--":
                o = tok[i]
                i += 1
                nilai_s = env_split_string(o) if nama == "env" else None
                if nilai_s is not None:
                    if nilai_s == "" and i < len(tok):
                        nilai_s, i = tok[i], i + 1
                    pecah = token_dari(nilai_s.replace("\\_", " "))  # `\_` = pemisah argumen di env -S
                    break
                gabung = re.fullmatch(r"-[0rtpxo]*([InPsLdEa])(.*)", o, re.DOTALL) if nama == "xargs" else None  # `-0n 1`, `-a.env` (1.8.0)
                if DR and nama == "xargs" and ((gabung and gabung[1] == "a") or o.startswith("--arg-file")):
                    berkas = (gabung[2] if gabung else o.partition("=")[2]) or "".join(tok[i:i + 1])
                    if DR.adalah_berkas_rahasia(berkas) or DR.glob_menyasar_rahasia(berkas):
                        tolak(f"`xargs -a {berkas}` membaca berkas rahasia sebagai argumen (AGENTS.md 19C). " + SARAN_SEBUT)
                if (o in ambil_nilai and "=" not in o) or (gabung and not gabung[2]):
                    i += 1
            if pecah is not None:
                # `env -S "<perintah>"` memecah string itu menjadi perintah (review 1.4.2 putaran 3): periksa isinya.
                # Pecahan kembali dibaca sebagai argumen env (bisa berisi opsi env lagi; putaran 4).
                tok, i = ["env"] + pecah + tok[i:], 0
                continue
            if i < len(tok) and tok[i] == "--":
                i += 1
            i += lewat_posisi
            continue
        break
    return tok[i:], dilewati


# ---------------------------------------------------------------------------
# Pemeriksa Git
# ---------------------------------------------------------------------------

def cabang_efektif(cwd: str, lokasi_lain: bool = False) -> str:
    """Cabang tempat perintah ini akan berjalan; '?' bila tidak bisa dipastikan (cd, -C, dsb.)."""
    if STATUS["cabang"]:
        return STATUS["cabang"]
    if STATUS["tidak_pasti"] or lokasi_lain:
        return "?"
    return git_out(["branch", "--show-current"], cwd) or "?"


def nama_ref(r: str) -> str:
    """Nama cabang dari ujung refspec: buang `+`, `refs/`, `heads/` (git membaca `heads/main` sebagai cabang main)."""
    r = r.lstrip("+")
    r = re.sub(r"^refs/", "", r)
    return re.sub(r"^heads/", "", r)


def refspec_ke_default(a: str, defaults) -> bool:
    """True bila refspec `<src>:<dst>` menulis ke default branch lokal dari sumber lain (hanya src == dst yang aman)."""
    if ":" not in a:
        return False
    src, dst = a.split(":", 1)
    return nama_ref(dst) in defaults and nama_ref(src).casefold() != nama_ref(dst).casefold()


def remote_bernama(nama: str, cwd: str) -> bool:
    """True bila `nama` adalah remote yang terdaftar di repo `cwd` (bukan jalur/URL/folder lokal). Untuk `git -C <folder>`
    yang diperiksa repo folder itu, bukan repo proyek (kejadian nyata Databeat 1.2.6: remote proyek tidak bernama
    `origin`, sehingga `git -C <folder kit> pull --ff-only origin main` salah ditolak). Folder yang tidak bisa dibaca
    git (mis. berisi `$VAR`) = tidak terdaftar = tolak."""
    if any(c in cwd for c in "$`%"):
        return False
    if not nama or nama.startswith("-"):
        return False
    return nama in (git_out(["remote"], cwd) or "").split()


def periksa_refspec_ambil(sub: str, pos_args: list[str], cwd: str, defaults) -> None:
    """Refspec pada fetch/pull. pos_args[0] = remote/jalur/URL (bukan refspec), sisanya refspec. Ke default branch
    lokal hanya boleh dari default branch remote terdaftar (`origin main:main`); salinan remote (`refs/remotes/<r>/<default>`) tidak boleh ditulis dari sumber lain."""
    sumber = pos_args[0] if pos_args else ""
    for a in pos_args[1:]:
        src, dst = (a.split(":", 1) + [""])[:2] if ":" in a else (a, "")
        dst_bersih = dst.lstrip("+")
        if "*" in a and ":" in a and not dst_bersih.startswith(("refs/remotes/", "refs/tags/")):
            tolak(f"Refspec glob `git {sub} ... {a}` dapat menimpa default branch lokal (AGENTS.md 36). "
                  "Boleh: tujuan glob di bawah `refs/remotes/` atau `refs/tags/`, atau `git fetch origin` polos.")
        if not dst:
            continue
        m = re.fullmatch(r"refs/remotes/([^/]+)/(.+)", dst_bersih)
        if m and m.group(2) in defaults and not (remote_bernama(sumber, cwd) and m.group(1) == sumber
                                                 and nama_ref(src).casefold() == m.group(2).casefold()):
            tolak(f"`git {sub} ... {a}` menulis salinan remote default branch dari sumber lain (AGENTS.md 36). Boleh: `git fetch origin`.")
        if nama_ref(dst) in defaults:
            d = nama_ref(dst)
            dari_remote = remote_bernama(sumber, cwd) and nama_ref(src).casefold() == d.casefold()
            if not dari_remote:
                tolak(f"`git {sub} {sumber} {a}` menimpa default branch lokal dari sumber selain default branch remote "
                      f"terdaftar (AGENTS.md 36B butir 8-9). Boleh: `git pull --ff-only origin {d}` atau `git fetch origin {d}:{d}`.")


# Opsi global git (sebelum subperintah). Yang tidak dikenal = tolak: opsi bernilai yang tak dikenal bisa menggeser
# pembacaan subperintah (review independen 1.2.2: `git --attr-source HEAD push origin main`).
OPSI_GIT_BERNILAI = ("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env", "--super-prefix",
                     "--attr-source", "--list-cmds")
OPSI_GIT_BENDERA = ("-p", "--paginate", "-P", "--no-pager", "--bare", "--no-replace-objects", "--literal-pathspecs",
                    "--glob-pathspecs", "--noglob-pathspecs", "--icase-pathspecs", "--no-optional-locks",
                    "--no-lazy-fetch", "--no-advice", "-v", "--version", "-h", "--help", "--html-path", "--man-path",
                    "--info-path", "--exec-path")


KUNCI_KEDALUWARSA = re.compile(r"^gc\.(?:.*\.)?(?:reflogexpire(?:unreachable)?|pruneexpire)$")
UMUR_AMAN = re.compile(r"never|(?:1[4-9]|[2-9]\d|[1-9]\d{2,})[. ]days?(?:[. ]ago)?|(?:[2-9]|[1-9]\d+)[. ]weeks?(?:[. ]ago)?|"
                       r"[1-9]\d*[. ](?:month|year)s?(?:[. ]ago)?", re.IGNORECASE)  # mulai 2 minggu (bawaan git)


def buang_jalan_pulang(sub: str, args: list[str]) -> bool:
    """True bila `git reflog expire/delete`, `git gc --prune=<baru>`, atau `git prune` membuang jalan pemulihan.
    `gc --prune=never`, `--prune=<n>.days/weeks/months/years.ago` mulai 2 minggu (bawaan git), dan uji kering lolos."""
    if sub in ("reflog", "prune") and any(opsi(a, "--dry-run") or "n" in kluster_pendek(a) for a in args):
        return False
    if sub == "reflog":
        return bool(args) and args[0] in ("expire", "delete", "drop")
    if sub == "prune":
        return not any(a in ("-h", "--help") for a in args)
    return any(opsi(a, "--prune") and "=" in a and not UMUR_AMAN.fullmatch(a.split("=", 1)[1]) for a in args)


def _akar_lewat_induk(a: str) -> bool:
    """`docs/..`, `a/b/../..`, `:/docs/..` = `.`; `docs/../*`, `./*` = `*` (1.7.3, laporan Spectrack C11)."""
    n = posixpath.normpath(re.sub(r"^:/", "", a.replace("\\", "/")))
    return n in ("*", "**") or bool(re.search(r"[/\\]\.\.(?:[/\\]|$)", a)) and n.split("/")[0] in (".", "..")


def cek_git(tok: list[str], cwd: str, dari_xargs: bool):
    lokasi_lain = False
    cwd_git = cwd  # folder repo yang dituju git setelah semua `-C` (diterapkan berurutan seperti git)
    i = 1
    while i < len(tok) and tok[i].startswith("-"):
        t = tok[i]
        if t in ("-c", "--config-env") or t.startswith("--config-env="):
            nilai = tok[i + 1] if t in ("-c", "--config-env") and i + 1 < len(tok) else t.split("=", 1)[-1]
            kunci = nilai.split("=", 1)[0].lower()
            if KUNCI_CONFIG_TERLARANG.match(kunci):
                tolak(f"`git -c {kunci}=...` dapat mematikan git hook, membuat alias pengakal, atau mengalihkan "
                      "tujuan push (AGENTS.md 34, 36; HANDOVER_PROTOCOL 4.4).")
            if KUNCI_KEDALUWARSA.match(kunci) and not (t == "-c" and nilai.lower().endswith("=never")):
                coba(tanya, f"`git -c {kunci}=...` dapat membuang riwayat pemulihan (reflog/objek lepas) secara permanen; "
                            "butuh ACC User (AGENTS.md 35).")
            i += 2 if t in ("-c", "--config-env") else 1
        elif t in ("-C", "--git-dir", "--work-tree", "--namespace") or t.startswith(("--git-dir=", "--work-tree=")):
            lokasi_lain = True
            if t == "-C" and i + 1 < len(tok):
                cwd_git = os.path.join(cwd_git, tok[i + 1])
            i += 1 if "=" in t else 2
        elif t in OPSI_GIT_BERNILAI or t.startswith(tuple(o + "=" for o in OPSI_GIT_BERNILAI if o.startswith("--"))):
            i += 1 if "=" in t else 2
        elif t.startswith("--exec-path="):
            tolak("`git --exec-path=<folder>` menjalankan program git dari folder lain (setara GIT_EXEC_PATH). Boleh: perintah git yang sama tanpa opsi itu.")
        elif t in OPSI_GIT_BENDERA:
            i += 1
        else:
            tolak(f"Opsi global git `{t}` tidak dikenal pagar (AGENTS.md 36). Boleh: perintah git yang sama tanpa opsi itu.")
    if i >= len(tok):
        return
    sub, args = tok[i], tok[i + 1:]
    defaults = default_branches()
    # 1.4.1: `--output=<berkas>` (opsi diff) MENULIS berkas; targetnya diperiksa seperti pengalihan. Hanya subperintah
    # keluarga diff, termasuk singkatan (`--outp=`), berhenti di `--` (git grep -- --output bukan opsi).
    # 1.4.2 (Databeat #2, L4-3): juga `stash show`/`reflog --output`, `archive -o/--output`, `format-patch
    # -o/--output-directory`, `bundle create <berkas>`. Target relatif diperiksa juga terhadap folder `-C`.
    def tulis_git(t: str) -> None:
        periksa_target_tulis(t)
        if lokasi_lain and t and not t.startswith(("/", "~", "\\")) and not re.match(r"^[A-Za-z]:", t):
            periksa_target_tulis(os.path.join(cwd_git, t).replace("\\", "/"))

    if sub in ("diff", "log", "show", "whatchanged", "format-patch", "range-diff", "diff-tree", "diff-files",
               "diff-index", "stash", "reflog"):
        for j, a in enumerate(args):
            if a == "--":
                break
            if opsi(a, "--output"):
                if "=" in a:
                    tulis_git(a.split("=", 1)[1])
                elif j + 1 < len(args):
                    tulis_git(args[j + 1])
    if sub in ("archive", "format-patch"):
        panjang = "--output" if sub == "archive" else "--output-directory"
        for j, a in enumerate(args):
            if a == "--":
                break
            k = kluster_pendek(a)
            if opsi(a, panjang):
                if "=" in a:
                    tulis_git(a.split("=", 1)[1])
                elif j + 1 < len(args):
                    tulis_git(args[j + 1])
            elif "o" in k:  # `-o x`, `-ox`, `-vo x`
                sisa = k.split("o", 1)[1]
                if sisa:
                    tulis_git(sisa)
                elif j + 1 < len(args):
                    tulis_git(args[j + 1])
    if sub == "bundle" and args and args[0] == "create":
        pos, lewati = [], False
        for a in args[1:]:
            if lewati:  # `--version 3`: nilai terpisah bukan berkas tujuan (review 1.4.2)
                lewati = False
                continue
            if a == "--version":
                lewati = True
            elif not a.startswith("-"):
                pos.append(a)
        if pos:
            tulis_git(pos[0])
    if sub == "stage":  # alias bawaan git untuk add
        sub = "add"

    if sub == "add":
        if dari_xargs:
            tolak("`xargs ... git add` / `find -exec git add` menambah daftar berkas massal (AGENTS.md 34). " + SARAN_ADD)
        for a in args:
            k = kluster_pendek(a)
            if a in (".", "./", "*", ":/", ":/*", ":(top)") or a.endswith("/.") \
                    or opsi(a, "--all", "--update", "--force", "--no-ignore-removal", "--pathspec-from-file") \
                    or (k and set(k) & set("Auf")):
                tolak("Staging massal / paksa dilarang (AGENTS.md 34). " + SARAN_ADD)
            if a.startswith((":!", ":^", ":(exclude", ":(top", ":(glob", ":(icase")):
                tolak("Pathspec magic (`:!`, `:(exclude)` dll.) pada git add = staging massal (AGENTS.md 34). " + SARAN_ADD)
            if "$" in a or "`" in a:
                tolak("Variabel/substitusi di git add = daftar berkas tidak pasti/massal (AGENTS.md 34). " + SARAN_ADD)
            if re.fullmatch(r"(\.\./?)+|\*\*.*|\.\.[/\\].*", a) or _akar_lewat_induk(a) or (a.startswith("/") and a.rstrip("/") == git_out(["rev-parse", "--show-toplevel"], cwd)):
                tolak("Pathspec `..`/`**`/root repositori pada git add = staging massal (AGENTS.md 34). " + SARAN_ADD)
        if DR and any(DR.adalah_berkas_rahasia(a) for a in args):
            tolak("Berkas rahasia tidak boleh di-stage (AGENTS.md 19C).")

    elif sub == "commit":
        lewati_nilai = False
        for a in args:
            if lewati_nilai:
                lewati_nilai = False
                continue
            if a in ("-m", "-F", "-C", "-c", "-t", "--message", "--file", "--template", "--author", "--date"):
                lewati_nilai = True
                continue
            if opsi(a, "--all", "--no-verify") or a in ("-a", "-n"):
                tolak("`git commit -a`/`--all`/`--no-verify` dilarang (AGENTS.md 34; jangan melewati git hook). " + SARAN_KOMIT)
            for ch in kluster_pendek(a):
                if ch in "mFCct":
                    break
                if ch in "an":
                    tolak("`git commit -a...`/`-n` dilarang (AGENTS.md 34). " + SARAN_KOMIT)
            if a in (".", "./", "*", ":/", ":/*") or a.endswith("/.") or a.startswith((":!", ":^", ":(")) \
                    or "$" in a or "`" in a or re.fullmatch(r"(\.\./?)+|\*\*.*", a) or _akar_lewat_induk(a):
                tolak("Pathspec massal pada git commit (`.`, `:/`, `*`, magic, substitusi) setara `commit -a` "
                      "(AGENTS.md 34). " + SARAN_KOMIT)

    elif sub == "push":
        pos = []
        lewati_nilai = False
        for a in args:
            if lewati_nilai:
                lewati_nilai = False
                continue
            if a in ("-o", "--push-option", "--repo", "--receive-pack", "--exec"):
                lewati_nilai = True
                continue
            if opsi(a, "--force", "--force-with-lease", "--force-if-includes", "--mirror", "--delete",
                    "--no-verify", "--all", "--prune", "--branches"):
                tolak(f"`git push {a}` dilarang (AGENTS.md 35/36B: tanpa force, tanpa hapus, tanpa melewati hook, "
                      "tanpa mem-push semua cabang).")
            k = kluster_pendek(a)
            if k and set(k) & set("fd"):
                tolak("`git push -f/-d` dilarang (AGENTS.md 35/36B).")
            if not a.startswith("-"):
                pos.append(a)
        cur = "?" if STATUS.get("pilihan") else cabang_efektif(cwd, lokasi_lain)
        refspecs = pos[1:] if pos else []
        tujuan_list = []
        refspecs = [r_.replace("__CABANG_AKTIF__", cur) for r_ in refspecs]
        for r in refspecs:
            if "*" in r:
                tolak("Refspec push dengan `*` dapat ikut mendorong default branch (AGENTS.md 36). " + SARAN_PUSH)
            if "$" in r or "`" in r:
                tolak("Refspec push berisi variabel/substitusi; tujuan tidak bisa dipastikan (AGENTS.md 36). " + SARAN_PUSH)
            if r.startswith("+"):
                tolak("Refspec berawalan `+` adalah force push (AGENTS.md 35).")
            if r.startswith(":"):
                tolak("Refspec `:<cabang>` menghapus cabang remote (AGENTS.md 35).")
            tujuan = nama_ref(r.split(":", 1)[1] if ":" in r else r)
            if tujuan in ("HEAD", "@", ""):
                tujuan = cur
            tujuan_list.append(tujuan)
        if not refspecs:
            tujuan_list.append(cur)
        if os.environ.get("DEVAGENT_PLATFORM") == "antigravity" and not any(t in defaults for t in tujuan_list) \
                and "?" not in tujuan_list:
            # Antigravity tidak punya berkas izin per proyek (padanan `ask: Bash(git push *)` di Claude Code).
            # Variabel ini disetel oleh adapter (bukan oleh perintah agent; DEVAGENT_* di perintah ditolak) dan hanya
            # membuat pagar LEBIH ketat.
            tanya("Setiap `git push` butuh ACC: hanya setelah User mengetik \"push\" dan 9 gerbang 36B lolos "
                  "(modul git-dan-push.md).")
        for tujuan in tujuan_list:
            if tujuan in defaults:
                tolak(f"Push ke default branch `{tujuan}` DILARANG MUTLAK (AGENTS.md 36). "
                      "Promosi ke default branch hanya lewat Pull Request yang di-merge User.")
            if tujuan == "?":
                tolak("Cabang tujuan push tidak bisa dipastikan (perintah berpindah cabang/folder, -C, detached HEAD; "
                      "AGENTS.md 36). " + SARAN_PUSH)

    elif sub in ("pull", "cherry-pick", "revert") or (sub == "reset" and any(opsi(a, "--soft", "--mixed") for a in args)):
        cur = cabang_efektif(cwd, lokasi_lain)
        # Token pengalihan (`2>&1`, `>log`, `2> /dev/null`) bukan argumen git; targetnya diperiksa cek_pengalihan.
        # Tanpa ini `git -C <kit> pull --ff-only 2>&1 | tail -2` ditolak (temuan Pochi 1.3.1/1.3.2).
        args_git, lewat = [], False
        for a in args:
            if lewat:
                lewat = False
                continue
            if re.fullmatch(r"(?:\d*|&)(?:>>?|<)(?:&\d+|&-)?", a):
                lewat = not a.endswith(("&1", "&2", "&-")) and "&" not in a[1:]
                continue
            if re.match(r"^(?:\d*|&)(?:>>?|<)", a):
                continue
            args_git.append(a)
        args = args_git
        pos_args = posisional(args)
        if sub == "pull":
            periksa_refspec_ambil("pull", pos_args, cwd_git, defaults)
        ff_resmi = sub == "pull" and "--ff-only" in args and (len(pos_args) < 2 or pos_args[1] in defaults) \
            and (not pos_args or remote_bernama(pos_args[0], cwd_git))
        if (cur in defaults or cur == "?") and not ff_resmi:
            tolak(f"`git {sub}` pada default branch (atau cabang tidak pasti) mengubah default branch lokal; perubahan "
                  "ke default branch hanya lewat PR yang di-merge User (AGENTS.md 36). Boleh: jalankan di cabang sprint/task; untuk sinkron "
                  "pasca-merge `git pull --ff-only origin <default>` (36B butir 8); folder kit acuan `git -C <folder kit> pull --ff-only`.")

    elif sub == "reset":
        if any(opsi(a, "--hard", "--merge", "--keep") for a in args):
            tolak("`git reset --hard` (dan varian yang membuang perubahan) butuh ACC eksplisit User dan "
                  "tidak dijalankan agent (AGENTS.md 35).")

    elif sub == "clean":
        if any(opsi(a, "--force") or "f" in kluster_pendek(a) for a in args):
            tolak("`git clean -f` membuang berkas yang belum dilacak (AGENTS.md 35).")

    elif sub in ("switch", "checkout") and any(nama_buat_paksa(sub, args, j) is not None for j in range(len(args))):
        for j in range(len(args)):
            nama = nama_buat_paksa(sub, args, j)
            if nama is not None and (nama in defaults or "$" in nama or "`" in nama or not nama):
                tolak(f"`git {sub} ... {nama or '<nama>'}` membuat ulang/menimpa default branch lokal (AGENTS.md 36).")
        # Cek buang-perubahan tetap berlaku (review 1.2.3 G1: `switch -C x -f`, `checkout -f -B x` sempat lolos).
        if sub == "checkout" and (any(terlindung(x) for x in args) or "--" in args or "." in args or any(
                opsi(a, "--force", "--patch") or a in ("-f", "-p") or set(kluster_pendek(a).split("B")[0]) & {"f", "p"}
                for a in args)):
            tolak("`git checkout -B ... -f/-- <path>` / berkas pagar membuang atau membalik perubahan (AGENTS.md 35; "
                  "HANDOVER_PROTOCOL 4.4).")
        if sub == "switch" and any(opsi(a, "--discard-changes", "--force") or a == "-f"
                                   or "f" in kluster_pendek(a).split("C")[0] for a in args):
            tolak("`git switch --discard-changes/-f` membuang perubahan kerja (AGENTS.md 33/35).")

    elif sub == "checkout":
        if any(terlindung(a) for a in args):
            tolak("`git checkout <rev> <berkas pagar>` membalik aturan/pagar ke versi lain (HANDOVER_PROTOCOL 4.4).")
        if "--" in args or "." in args or any(opsi(a, "--force", "--patch") or a in ("-f", "-p") for a in args):
            tolak("`git checkout -- <path>` / `checkout .` / `-f` membuang perubahan kerja (AGENTS.md 35).")

    elif sub == "restore":
        if any(a.startswith("--source") or a == "-s" for a in args) and \
                any(terlindung(a) for a in args):
            tolak("`git restore --source` pada berkas pagar membalik aturan/pagar (HANDOVER_PROTOCOL 4.4).")
        staged = any(opsi(a, "--staged") or a == "-S" for a in args)
        worktree = any(opsi(a, "--worktree") or a == "-W" for a in args)
        if not staged or worktree:
            tolak("`git restore` tanpa `--staged` membuang perubahan kerja (HANDOVER_PROTOCOL 4.4).")

    elif sub == "switch":
        if any(opsi(a, "--discard-changes", "--force") or a == "-f" for a in args):
            tolak("`git switch --discard-changes/-f` membuang perubahan kerja (AGENTS.md 33/35).")

    elif sub == "fast-import":
        tanya("`git fast-import` dapat menulis ulang ref (termasuk default branch) tanpa pemeriksaan; butuh ACC (AGENTS.md 35).")
    elif sub.startswith("credential-") and "get" in args:
        tolak(f"`git {sub} get` mencetak kredensial tersimpan (AGENTS.md 19C; review R4).")
    elif sub.startswith("credential-") and not any(a in ("--version", "--help", "-h") for a in args):
        tanya(f"`git {sub}` mengelola/mencetak kredensial tersimpan; butuh ACC (AGENTS.md 19C; review keamanan R4).")
    elif sub == "credential":
        if args[:1] == ["fill"]:
            tolak("`git credential fill` mencetak token/kata sandi tersimpan (AGENTS.md 19C).")
        if args[:1] in (["approve"], ["reject"], ["store"], ["erase"]):
            tanya(f"`git credential {args[0]}` mengubah kredensial tersimpan; butuh ACC (AGENTS.md 19C).")
    elif sub == "branch":
        for j, a in enumerate(args):
            if opsi(a, "--set-upstream-to") or a == "-u":
                tgt = a.split("=", 1)[1] if "=" in a else (args[j + 1] if j + 1 < len(args) else "")
                if tgt.split("/")[-1] in defaults:
                    tolak("Menjadikan default branch remote sebagai upstream membuat `git push` polos mendorong ke sana "
                          "(AGENTS.md 36).")
        paksa = any(a in ("-f", "-M", "-C", "-m") or opsi(a, "--force", "--move") or set(kluster_pendek(a)) & {"f", "M", "C", "m"}
                    for a in args)  # `-m main lama` mengganti nama default branch (review R3)
        if paksa and any(a in defaults for a in args if not a.startswith("-")):
            tolak("Memindahkan/menimpa default branch lokal (`branch -f/-M`) dilarang (AGENTS.md 36).")
        for a in args:
            if a == "-D" or "D" in kluster_pendek(a):
                tolak("`git branch -D` dilarang; jangan mengakali `-d` yang menolak (AGENTS.md 33/35).")
        # `-d` + paksa (`-d -f`, `-df`, `-fd`, `--delete --force`) setara `-D` menurut git: ditolak sama (review 1.3.2).
        hapus = any(a == "-d" or opsi(a, "--delete") or "d" in kluster_pendek(a) for a in args)
        paksa_hapus = any(a == "-f" or opsi(a, "--force") or "f" in kluster_pendek(a) for a in args)
        if hapus and paksa_hapus:
            tolak("`git branch -d` dengan `-f/--force` setara `-D` dan dilarang (AGENTS.md 33/35).")
        # `git branch -d` polos ditolak git sendiri untuk cabang yang belum digabung: tidak perlu bertanya lagi (1.3.2).

    elif sub == "stash":
        if args and args[0] in ("list", "show"):
            return
        wt = git_out(["worktree", "list"], cwd)
        if len([ln for ln in wt.splitlines() if ln.strip()]) > 1:
            tolak("`git stash` dilarang di repositori ber-worktree paralel karena isinya dipakai bersama (AGENTS.md 43F butir 1). Boleh: "
                  "commit sementara di cabang task, `git add <berkas>` lalu `git commit -m \"chore(<task>): simpan sementara <apa>\" -- <berkas>`.")
        if args and args[0] in ("drop", "clear"):
            tanya("`git stash drop/clear` membuang perubahan yang disimpan; butuh ACC User (AGENTS.md 35).")
        # stash biasa/push/pop/apply: boleh (1.3.2); tetap dilarang di repositori ber-worktree paralel (di atas).

    elif sub == "merge":
        cur = cabang_efektif(cwd, lokasi_lain)
        if cur in defaults:
            tolak(f"Merge ke default branch `{cur}` DILARANG; hanya User lewat Pull Request (AGENTS.md 36).")
        if cur == "?":
            tolak("Cabang tujuan merge tidak bisa dipastikan (perintah berpindah cabang/folder atau -C; AGENTS.md 36). "
                  "Boleh: `git switch <cabang>` dulu, lalu `git merge` sebagai perintah terpisah.")

    elif sub == "rebase":
        if any(opsi(a, "--interactive") or a == "-i" for a in args):
            tolak("Rebase interaktif tidak didukung di sesi agent dan menulis ulang histori (AGENTS.md 35).")
        tanya("Rebase menulis ulang histori; butuh ACC User (AGENTS.md 35).")

    elif sub in ("filter-branch", "filter-repo", "replace"):
        tanya("Penulisan ulang histori Git butuh ACC eksplisit User (AGENTS.md 35).")

    # 1.7.0: reflog dan objek lepas adalah jalan pulang terakhir sesudah reset/hapus cabang; membuangnya tidak bisa dibatalkan.
    elif sub in ("reflog", "gc", "prune") and buang_jalan_pulang(sub, args):
        tanya(f"`git {sub}` ini membuang riwayat pemulihan (reflog/objek lepas) secara permanen; butuh ACC User "
              "(AGENTS.md 35). `git gc` biasa boleh.")

    elif sub == "update-index" and (any(a.startswith("--chmod=-") for a in args) or
                                    any(opsi(a, "--assume-unchanged", "--skip-worktree") for a in args)):
        tolak("Mencabut bit executable lewat git update-index dapat mematikan git hook (HANDOVER_PROTOCOL 4.4).")

    elif sub == "update-ref":
        if any(opsi(a, "--stdin") for a in args):
            tolak("`git update-ref --stdin` mengubah ref dari luar perintah; dilarang (AGENTS.md 36).")
        if any(re.sub(r"^refs/heads/", "", a) in defaults for a in args if not a.startswith("-")):
            tolak("Mengubah ref default branch secara langsung dilarang (AGENTS.md 36).")
        if any(re.fullmatch(r"refs/remotes/[^/]+/(.+)", a) and re.fullmatch(r"refs/remotes/[^/]+/(.+)", a).group(1) in defaults
               for a in args if not a.startswith("-")):
            tolak("Mengubah salinan remote default branch (`refs/remotes/<remote>/<default>`) dilarang (AGENTS.md 36).")
        if "-d" in args:
            tanya("Menghapus ref Git butuh ACC User (AGENTS.md 35).")

    elif sub == "fetch":
        if any(opsi(a, "--stdin", "--refmap") for a in args):
            tolak("`git fetch --stdin/--refmap` membaca refspec dari luar perintah (AGENTS.md 36). Boleh: `git fetch origin` atau `git fetch origin <cabang>`.")
        periksa_refspec_ambil("fetch", posisional(args), cwd_git, defaults)

    elif sub in ("subtree", "send-pack", "push-to-checkout"):
        if any(a.split(":")[-1].replace("refs/heads/", "") in defaults for a in args if not a.startswith("-")):
            tolak(f"`git {sub}` ke default branch dilarang (AGENTS.md 36).")
        if sub == "send-pack":
            tolak("`git send-pack` melewati alur push dan pagar (AGENTS.md 36B). " + SARAN_PUSH)

    elif sub in ("rm", "mv") or (sub == "checkout" and args) or (sub == "restore" and any(a.startswith("--source") or a == "-s" for a in args)):
        for a in args:
            if terlindung(a):
                tolak(f"`git {sub}` pada `{a}` menghapus/memindah/membalik berkas aturan atau pagar (AGENTS.md 11; "
                      "HANDOVER_PROTOCOL 4.4). " + SARAN_PAGAR)

    elif sub in ("apply", "am"):
        tanya("`git apply/am` mengubah banyak berkas sekaligus dari patch; tinjau isinya dan pastikan tidak menyentuh "
              "berkas pagar (butuh ACC User).")

    elif sub == "config":
        pos_c = posisional(_tanpa_pengalihan(args), {"--file", "-f", "--blob", "--type", "--default", "--comment", "--value"})
        hapus = any(opsi(a, "--unset", "--unset-all", "--remove-section", "--rename-section") for a in args)
        if pos_c and pos_c[0] in ("set", "unset", "get", "list", "edit", "rename-section", "remove-section"):
            perintah_c = pos_c.pop(0)  # git >= 2.46: `git config set|unset|get <kunci>`
            hapus = hapus or perintah_c in ("unset", "rename-section", "remove-section")
            if perintah_c == "set" and len(pos_c) == 1:
                pos_c.append("")
        if any(opsi(a, "--file", "--blob") or a == "-f" for a in args) and any(
                "hookspath" in a.lower() or KUNCI_CONFIG_TERLARANG.match(a) for a in pos_c):
            tolak("`git config --file` pada kunci pagar (core.hooksPath, alias, remote, url) dilarang (AGENTS.md 34/36).")
        if pos_c and pos_c[0].lower() == "core.hookspath" and len(pos_c) == 1 and not hapus \
                and not any(opsi(a, "--add", "--replace-all", "--edit", "-e") for a in args):
            pass  # hanya membaca nilai core.hooksPath (laporan Databeat 26 Nov 2026: positif palsu)
        elif pos_c and pos_c[0].lower() == "core.hookspath":
            nilai = pos_c[1] if len(pos_c) > 1 else ""
            if hapus or nilai.replace("\\", "/").rstrip("/") != "tools/git-hooks":
                tolak("Mengubah/menghapus core.hooksPath selain ke `tools/git-hooks` mematikan git hook (AGENTS.md 34; "
                      "HANDOVER_PROTOCOL 4.4).")
            tanya("Mengaktifkan git hook kit (core.hooksPath = tools/git-hooks) butuh ACC User (T014).")
        elif pos_c and KUNCI_CONFIG_TERLARANG.match(pos_c[0]) and (len(pos_c) > 1 or hapus):
            tolak(f"Mengubah `{pos_c[0]}` dapat membuat alias pengakal pagar atau mengalihkan tujuan push "
                  "(AGENTS.md 36; HANDOVER_PROTOCOL 4.4).")
        elif "--global" in args or "--system" in args:
            tanya("Mengubah konfigurasi Git global/sistem butuh ACC User.")
        elif len(pos_c) > 1 and not hapus and KUNCI_KEDALUWARSA.match(pos_c[0].lower()) and not UMUR_AMAN.fullmatch(pos_c[1]):
            tanya(f"`git config {pos_c[0]}` membuat riwayat pemulihan (reflog/objek lepas) terbuang lebih cepat; butuh ACC User "
                  "(AGENTS.md 35).")

    elif sub == "grep":
        # 1.7.1: penampil hasil (`-O<program>`) menjalankan program, dan mode tanpa aturan .gitignore ikut membaca `.env`
        lewati = False
        abaikan = tanpa_indeks = False
        for a in args:
            if lewati:
                lewati = False
                continue
            if a in ("--", "--end-of-options"):
                break
            if a in ("-e", "-f"):
                lewati = True
            elif opsi(a, "--open-files-in-pager") or re.match(r"-[abcdhHiIlLnopqrsvwWzEFGP]*O", a):
                tanya("`git grep -O` membuka hasil dengan program lain yang tidak diperiksa pagar; jalankan tanpa opsi itu, atau "
                      "minta ACC User.")
            elif opsi(a, "--no-exclude-standard"):
                abaikan = True
            elif opsi(a, "--no-index"):
                tanpa_indeks = True
        if abaikan or (tanpa_indeks and not any(opsi(a, "--exclude-standard") for a in args)):
            tanya("Mode `git grep` ini ikut membaca berkas yang diabaikan Git, termasuk `.env`. Tambahkan `--exclude-standard`, atau "
                  "pakai `git grep` biasa (AGENTS.md 19C).")

    elif sub == "remote":
        if args and args[0] in ("add", "set-url", "rename", "set-branches", "set-head", "remove", "rm"):
            tanya(f"`git remote {args[0]}` mengubah tujuan fetch/push repo; butuh ACC User (AGENTS.md 36).")

    elif sub == "worktree":
        if args and args[0] == "remove" and any(opsi(a, "--force") or a == "-f" for a in args[1:]):
            tolak("`git worktree remove --force` dapat membuang perubahan (AGENTS.md 33). Boleh: `git worktree remove <folder>` tanpa "
                  "`--force` untuk worktree yang bersih dan sudah digabung.")


def cek_gh(tok: list[str]):
    if len(tok) < 2:
        return
    a1 = tok[1]
    a2 = tok[2] if len(tok) > 2 else ""
    if a1 == "pr" and a2 in ("create", "merge", "close", "ready", "edit", "review"):
        tolak(f"`gh pr {a2}` dilarang: agent tidak membuat/me-merge/menutup PR lewat CLI (AGENTS.md 36B butir 7). "
              "Boleh: buat log PR HTML dan beri User tautan compare; User yang membuat dan me-merge PR.")
    if a1 == "repo" and a2 in ("create", "new") and any(
            a == "--push" or (a.startswith("--push=") and a.lower() not in ("--push=false", "--push=0", "--push=f")) for a in tok[3:]):
        tanya("`gh repo create --push` membuat repositori DAN langsung mem-push cabang aktif ke sana; butuh ACC User "
              "(AGENTS.md 11 butir 1).")  # 1.7.2
    if a1 == "repo" and a2 in ("delete", "edit", "rename", "archive"):
        tolak(f"`gh repo {a2}` mengubah pengaturan repositori; agent tidak melakukannya (AGENTS.md 36B).")
    if a1 in ("secret", "variable"):
        tolak("Mengelola secret/variabel repositori adalah wewenang User (AGENTS.md 19C).")
    if a1 == "auth":
        tanya("Login/ubah autentikasi alat baru butuh ACC terpisah (AGENTS.md 36B butir 1).")
    if a1 == "api":
        tanya("`gh api` dapat mengubah repositori/remote; butuh ACC User.")


_ALIH = r"(?:\d*>>?|&>>?|>&)"
_KE_LOG = r"(?:/dev/null|(?:\./)?logs(?:/[\w-][\w.-]*)+)"  # tanpa `..`; berkasnya sendiri tetap dinilai cek_pengalihan


def _tanpa_pengalihan(args: list[str]) -> list[str]:
    """Buang `2>&1`, `2>&-`, dan pengalihan ke `/dev/null` atau berkas di `logs/`: ekor perintah, bukan sasarannya (1.7.3)."""
    return [a for i, a in enumerate(args) if not (
        re.fullmatch(rf"\d*>&(?:\d+|-)|{_ALIH}{_KE_LOG}", a) or (re.fullmatch(_ALIH, a) and re.fullmatch(_KE_LOG, "".join(args[i + 1:i + 2])))
        or (i and re.fullmatch(_KE_LOG, a) and re.fullmatch(_ALIH, args[i - 1])))]


def cek_rm(tok: list[str]):
    rekursif = paksa = False
    target = []
    for a in _tanpa_pengalihan(tok[1:]):
        if a == "--":
            continue
        if a in ("-r", "-R", "--recursive"):
            rekursif = True
        elif a in ("-f", "--force"):
            paksa = True
        elif kluster_pendek(a):
            k = kluster_pendek(a)
            rekursif |= bool(set(k) & set("rR"))
            paksa |= "f" in k
        else:
            target.append(a)
    if rekursif and paksa:
        if not target or not all(_sementara_atau_artefak(t) or _isi_artefak_proyek(t) for t in target):  # `node_modules/.cache` (1.7.2)
            tolak("`rm -rf` di luar folder sementara/artefak build dilarang (HANDOVER_PROTOCOL 4.4). " + SARAN_HAPUS)
    if rekursif and any(map(_artefak_di_luar, target)):
        tanya(PESAN_ARTEFAK_LUAR)


PESAN_ARTEFAK_LUAR = ("Folder `build`, `dist`, `coverage`, atau `venv` di luar proyek ini bisa berisi pekerjaan asli dan tidak bisa dipulihkan; "
                      "butuh ACC User (AGENTS.md 11 butir 3).")


def _artefak_di_luar(t: str) -> bool:
    """`~/lain/build`, atau `dist` sesudah `cd ..`: nama artefak yang bisa folder sungguhan, di luar proyek (ROOT dan folder kerja) dan bukan
    folder sementara. Sasaran atau folder kerja dari variabel tidak ditebak (1.7.3)."""
    t = re.sub(r"^\$\{?PWD\}?(?:\.Path)?(?=/)", ".", _rumah(t.replace("\\", "/")), flags=re.I)
    if not re.search(r"(?:^|/)(?:dist|build|coverage|venv)/?$", t) or re.search(r"[$`%]", t) or _sementara_atau_artefak(t, artefak=False):
        return False
    kerja = (CWD_KANDIDAT or [ROOT])[0]
    dasar = STATUS.get("folder_hapus") or kerja
    if not re.match(r"[/~]|[A-Za-z]:", t) and (dasar == "?" or (ALAT["nama"] == "PowerShell" and CWD_STATUS["tidak_pasti"])):
        return False
    jalur = _jalur_banding(t, dasar)
    return not re.search(r"^(?:/var)?/tmp/.|/appdata/local/temp/[^/]+/.", jalur) and not any(  # worktree proyek ini: <proyek>-workspace/worktree/<nama>/
        jalur.startswith(a + "/") or re.match(re.escape(a) + r"-workspace/worktree/[^/]+/", jalur)
        for a in {*_akar_repo((ROOT, kerja)), _jalur_banding(kerja, "/")})


def _rumah(t: str) -> str:
    return re.sub(r"^\$\{?(?:env:)?(?:HOME|USERPROFILE)\}?(?=/|$)", "~", t, flags=re.I)


def _catat_pindah(tok: list[str], cwd: str) -> None:
    """Folder kerja untuk _artefak_di_luar sesudah `cd`. "?" = tidak pasti (`cd $x`, `cd -`, `popd`), dan tetap begitu sesudah `cd ..`. Terpisah
    dari `cwd_efektif` karena itu dipakai cek cabang dan tidak mengenal `~` dan `/c/..` (1.7.3)."""
    c = tok[0].lower() if tok else ""
    if c not in ("cd", "chdir", "pushd", "popd", "set-location", "sl", "push-location", "pop-location"):
        return
    d = _rumah(next((a for a in tok[1:] if a[:1] != "-"), "~" if len(tok) == 1 and c == "cd" else "$"))
    dulu, mutlak = STATUS.get("folder_hapus") or cwd, re.match(r"[/~]|[A-Za-z]:", d)
    STATUS["folder_hapus"] = "?" if re.search(r"[$`%]", d) or c.startswith("pop") or (dulu == "?" and not mutlak) else _jalur_banding(d, dulu) or "/"


_ARTEFAK = r"(^|[/\\])(node_modules|dist|build|\.pytest_cache|__pycache__|\.next|coverage|\.venv|venv|\.tox|\.mypy_cache|\.ruff_cache)"


# Perintah yang mengisi `TMP`/`TEMP`/`TMPDIR` sendiri (`TMP="$HOME"`, `for TMP in ..`, `read TMP`, `${TMP:=..}`; review 65bfad5)
_NAMA_TEMP = r"(?<![\w$:{%/\\.-])(TMPDIR|TE?MP)"
_SUBFOLDER = r"(?:/[\w-][\w.-]*)*/?"  # tanpa `..`
_MKTEMP = r"\$\(mktemp(?:[ \t](?:[^;|&()`\n\\<>]|2>[ \t]*/dev/null)*)?\)"
# Isian yang tetap folder sementara: `$(mktemp ..)` utuh atau `/tmp/..` harfiah, boleh disambung nama subfolder
_TEMP_AMAN = rf"(?:{_MKTEMP}|/(?:var/)?tmp(?![\w.-])){_SUBFOLDER}"
_ISI_TEMP_AMAN = re.compile(rf"{_NAMA_TEMP}=(?:{_TEMP_AMAN}|\"{_TEMP_AMAN}\"|\"{_MKTEMP}\"{_SUBFOLDER})(?=[\s;&|)]|$)")
_ISI_TEMP_BAWAAN = re.compile(r"\$\{(TMPDIR|TE?MP):?=")
# `D=$(mktemp -d)`; dipakai _tulis_mktemp (1.7.3)
_ISI_MKTEMP = re.compile(rf"((?:^|[;\n&])[ \t]*([A-Za-z_]\w*)=)(\"?){_MKTEMP}\3(?:[ \t]*\|\|[ \t]*(?:exit|return)(?:[ \t]+\d+)?)?(?=[ \t]*(?:;|\n|&&|$))")
_KATA_SH = re.compile(r"(?:\"(?:\\.|[^\"\\])*\"|'[^']*'|\\.|[^\s\"'\\])+")


def _temp_diisi(cmd: str) -> set[str]:
    """Nama variabel folder sementara yang diisi perintah itu sendiri. Hanya posisi penugasan yang dihitung, jadi kata TMP di pesan atau
    pola pencarian tidak ikut; bila teksnya bisa dijalankan shell lain atau kutipnya tidak pasti, semua sebutan dihitung (1.7.3)."""
    if "TMP" not in cmd and "TEMP" not in cmd:
        return set()
    cmd = _ISI_TEMP_AMAN.sub(lambda m: " " * len(m.group(0)), cmd.replace("\\\n", "  "))
    hasil = set(_ISI_TEMP_BAWAAN.findall(cmd))
    dibaca = _samaran(cmd)
    # Nama yang dirakit: `export $X=..`, `read $X`, `export T"M"P=..` (1.7.3)
    # Hanya di posisi perintah (`IFS= read ..`, `while read ..`): `docker export "$X"` tidak mengisi variabel
    for m in re.finditer(r"(?:^|[;&|({\n`]|(?<![\w./-])(?:do|then|else|elif|while|until|if|!|time|builtin|command)(?=\s))\s*(?:[A-Za-z_]\w*=\S*\s+)*"
                         r"((?:read|mapfile|readarray|unset|export|readonly|declare|typeset|local|(printf)(?=\s+-v))\b[^;&|\n<>(]*)", dibaca[0] if dibaca else cmd):
        kata = [k for k in _KATA_SH.findall(cmd[m.start(1):m.end()])[1:] if k[0] != "-" and k[:2] != "$'"]
        for k in kata[:1] if m.group(2) else kata:
            nama = re.sub(r"[\"'\\]", "", k).partition("=")[0]
            hasil |= {"TMPDIR", "TEMP", "TMP"} if re.search(r"[$`]", nama) else {nama} & {"TMPDIR", "TEMP", "TMP"}
    if dibaca is None or re.search(r"\(\(|\$\[", cmd) or re.search(
            r"(?<![\w.-])(?:bash|sh|zsh|dash|ksh|fish|eval|source|trap|alias|xargs|parallel)\b|(?:^|[\s;&|({])\.\s|"
            r"\b(?:declare|typeset|local)\s[^;\n]*?-\w*n", dibaca[0]):
        return hasil | set(re.findall(_NAMA_TEMP + r"(?![\w./\\%-])", cmd))
    samar = dibaca[0]
    hasil |= set(re.findall(_NAMA_TEMP + r"(?:\[[^\]\n]*\])?\+?=(?!=)", samar))
    for m in re.finditer(r"(?<![\w./-])(?:read|mapfile|readarray|getopts|unset|export|readonly|declare|typeset|local|let|for|select|wait|printf(?=\s+-v))\b"
                         r"[^;&|\n]*", samar):
        hasil |= set(re.findall(_NAMA_TEMP + r"(?![\w./\\%-])", cmd[m.start():m.end()]))
    return hasil


def _sementara_atau_artefak(t: str, artefak: bool = True) -> bool:
    ps = ALAT["nama"] == "PowerShell"  # di sana `$TEMP` tanpa `env:` variabel biasa (1.7.3)
    m = re.match(r"\$\{?(TMPDIR|TE?MP)\b", t)
    if m and m.group(1) in KONTEKS["isi_temp"] and not ps:
        return False
    if not ps and not KONTEKS["isi_temp"]:  # `${TMPDIR:-$TEMP}`, `${TMPDIR:-${TEMP:-/tmp}}`: nilai bawaannya juga folder sementara
        t = re.sub(r"^\$\{TMPDIR:?-(?:\$TE?MP|\$\{TE?MP(?::?-/tmp)?\})\}(?=/)", "$TMP", t)
    return ".." not in t and bool(
        re.match(r"^(/tmp/|/var/tmp/|%TEMP%|\$env:TEMP|(?!\$\{\w+/).*[/\\]tmp[/\\])", t)  # `${TMPDIR/tmp/home}` mengganti teks
        # `${TMPDIR:-/tmp}` dan `${TMPDIR:?}` saja: nilai bawaan lain (`${TMPDIR:-$HOME}`) bukan folder sementara (1.7.3)
        # Foldernya sendiri diikuti `/` atau `*` tidak termasuk: bila TMPDIR kosong, `"$TMPDIR"/*` = `/*`
        or (not ps and re.match(r"(?:\$TMPDIR\b|\$\{TMPDIR(?::?-(?:/var)?/tmp(?:/[\w.-]+)*/?|:?\?[^$`{}]*)?\})(?![/*]+$)|\$(?:TE?MP|\{TE?MP\})/(?!claude[/*]*$)[\w.]", t))
        or (artefak and re.search(_ARTEFAK + "/?$", t))
        # subfolder folder Temp Windows (1.7.2; bentuk PowerShell-nya sudah lolos sejak 1.7.1), kecuali folder semua sesi Claude
        or re.match(r"(?:[A-Za-z]:|/[A-Za-z])/Users/[^/$`*?\[]+/AppData/Local/Temp/(?!claude[/*]*$)[^/$`*?\[]", t, re.IGNORECASE)
        # subfolder logs/<sub> (diabaikan Git; bukti review, skrip sekali-pakai). Dari Databeat, 24 Nov 2026:
        # fullmatch + karakter ekspansi dilarang di SELURUH token; `logs` sendiri tetap ditolak.
        or (re.fullmatch(r"(\./)?logs[/\\][^$`%~*?{}()\[\]]+", t) and not re.search(r"[$`%~{}]", t)))


def _isi_artefak_proyek(t: str, folder: bool = False) -> bool:
    """`dist/x`, `node_modules/.cache`, `$PWD/dist/x`, `dist/*.map` DI DALAM proyek (`folder`: juga `dist` sendiri). Folder lain yang
    induknya kebetulan bernama `build`, dan folder kerja yang tidak pasti (`cd $x`), bukan artefak proyek."""
    t = re.sub(r"^(?:\$PWD|\$\{PWD\})(?:\.Path)?(?=/)", ".", t, flags=re.I)
    glob = re.search(r"[*?\[]", t)
    if ".." in t:
        return False
    if glob:  # yang dinilai folder sebelum wildcard; `dist*` dan `*/dist` tidak
        t, folder = t[:glob.start()].rpartition("/")[0], True
    if not t or re.search(r"[$`%~]|^\w{2,}:", t) or _menyebut_pagar(t) or (  # `HKCU:/..` bukan folder
            CWD_STATUS["tidak_pasti"] and not re.match(r"/|[A-Za-z]:/", t)):
        return False
    akar, jalur = akar_repo(), {_jalur_banding(t, base) for base in (CWD_KANDIDAT or [ROOT])}
    pola = _ARTEFAK + ("(?:/|$)" if folder else "/.")
    return bool(jalur) and all(any(s.startswith(a + "/") and re.search(pola, s[len(a):], re.I) for a in akar) for s in jalur)


_ARG_PS = r"(?:'[^'\"\n]*'|\"[^'\"\n]*\"|[^\s,;|&{}()<>`#@'\"]+)"
_HAPUS_PS = re.compile(
    rf"(?:(?<=[;\n{{}}=])|(?<=&&)|(?<=\|\|)|^)([ \t]*)(?:remove-item|ri|rm|rmdir|rd|del|erase)((?:[ \t]+|(?<=[^\s,])[ \t]*,[ \t]*){_ARG_PS}(?:(?:[ \t]+|[ \t]*,[ \t]*){_ARG_PS})*)"
    r"[ \t]*(?:2>[ \t]*\$null[ \t]*)?(?:\|[ \t]*Out-Null[ \t]*)?(?=;|\r?\n|\}|&&|\|\||$)", re.IGNORECASE)


# Subfolder nyata folder sementara (`$env:TEMP/uji`), bukan foldernya sendiri dan bukan folder semua sesi Claude (1.7.3)
_SUB_TEMP_PS = re.compile(r"\$(?:env:te?mp|\{env:te?mp\})/(?!claude(?:/|$))\w[\w.-]*(?: [\w.-]+)*(?:/\w[\w.-]*(?: [\w.-]+)*)*", re.IGNORECASE)


def _hanya_whatif(args: list[str]) -> bool:
    """`-WhatIf` (PowerShell) hanya menampilkan rencana hapus. Bukan bila ia nilai opsi lain (`-Exclude -WhatIf`) atau `-WhatIf:$false`."""
    return any(re.fullmatch(r"-whatif(?::\$true)?", b, re.I) and a[-1:] != "," and (a[:1] != "-" or _REKURSIF_PS.fullmatch(a) or re.fullmatch(
        r"-fo(?:r|rc|rce)?|-verbose|-confirm:\$false", a, re.I)) for a, b in zip(["", *args], args))


def _tanpa_hapus_artefak(cmd: str) -> str:
    """PowerShell: `Remove-Item -Recurse -Force dist` (dan bentuk pendeknya) yang SEMUA sasarannya artefak build di dalam proyek
    disamakan dengan `rm -rf dist` di Bash. Opsi, sasaran, atau bentuk lain: apa adanya, jadi dinilai seperti biasa (1.7.2)."""
    def nilai(m) -> str:
        sasaran, nilai_ea = [], False
        if _hanya_whatif(re.findall(_ARG_PS, m.group(2))) and not re.search(r",\s*-w", m.group(2), re.I):  # `src, -WhatIf` = dua sasaran
            return m.group(1) + "Write-Output x"
        for a in re.findall(_ARG_PS, m.group(2)):
            polos = a.lower()
            if nilai_ea:
                nilai_ea = False
                if polos not in ("silentlycontinue", "ignore", "continue", "stop", "0"):
                    return m.group(0)
            elif polos in ("-ea", "-erroraction"):
                nilai_ea = True
            elif _REKURSIF_PS.fullmatch(a) or re.fullmatch(r"-fo(?:r|rc|rce)?(?::\$true)?|-path|-literalpath|-confirm:\$false|-verbose", polos):
                continue
            elif a[0] == "-":
                return m.group(0)
            else:
                sasaran.append(re.sub(r"(?<=.)/$", "", a.strip("'\"").replace("\\", "/")))
        aman = sasaran and not nilai_ea and re.search(r"\s-r", m.group(2), re.I) and re.search(r"\s-fo", m.group(2), re.I) and all(
            (_isi_artefak_proyek(s, folder=True) or temp and _SUB_TEMP_PS.fullmatch(s)) and not (DR is not None and DR.adalah_berkas_rahasia(s)) for s in sasaran)
        return m.group(1) + "Write-Output x" if aman else m.group(0)
    # `$env:TEMP` yang diisi ulang di perintah yang sama bukan folder sementara
    temp = not re.search(r"env:te?mp\}?[ \t]*(?:[-+?]*=|,)|(?<![${])\benv:[\\/]?te?mp|['\"]te?mp['\"]", cmd, re.I)
    return _HAPUS_PS.sub(nilai, cmd)


# `-r` sampai `-Recurse`, juga `-Recurse:$true` (1.7.1, laporan Spectrack)
_REKURSIF_PS = re.compile(r"-r(?:e(?:c(?:u(?:r(?:se?)?)?)?)?)?(?::\$true)?", re.IGNORECASE)
# Perintah yang mencetak nama berkas; namanya sendiri bukan sasaran
_PENAMPIL_NAMA = ("ls", "dir", "echo", "printf", "cat", "get-childitem", "gci", "get-content", "write-output")
PESAN_HAPUS_LEBAR = ("Perintah ini menghapus folder proyek, induknya, workspace, folder rumah, atau folder pagar beserta isinya dan tidak bisa "
                     "dibatalkan; butuh ACC User (AGENTS.md 11 butir 3 dan 7).")


def cek_hapus_rekursif(tok: list[str]):
    """Penghapusan folder rekursif tanpa paksa: DITANYA bila sasarannya folder lebar (1.7.1)."""
    ps = ALAT["nama"] == "PowerShell"
    if not (any(a.lower().strip("{}()") in _PENGHAPUS_FOLDER for a in tok) if ps else tok[0] in _PENGHAPUS_FOLDER):
        return
    pisah = "," if ps else "\0"  # `Remove-Item -Recurse dist,..` = dua sasaran
    # `.. } else { cd .. }` = perintah lain; tiap potongan dinilai sendiri
    for tok in ([_gabung_join_path(t) for t in _pecah_blok(tok)] if ps else [tok]):
        if tok[0].lower() in _PENGHAPUS_FOLDER and any(
                _REKURSIF_PS.fullmatch(a) or a == "--recursive" or (tok[0] == "rm" and set(kluster_pendek(a)) & set("rR")) for a in tok[1:]) and any(
                folder_lebar(_sasaran_kurung(b) if ps else b.strip("'\"")) for a in (_argumen_pipa(tok) if ps else tok[1:]) if not a.startswith("-")
                for b in a.split(pisah) if b):
            tanya(PESAN_HAPUS_LEBAR)
        # `cd ..; Remove-Item dist -Recurse` (1.7.3); yang ber-`-Force` dinilai cek_hapus_paksa_ps
        if ps and tok[0].lower() in _PENGHAPUS_FOLDER and any(map(_REKURSIF_PS.fullmatch, tok[1:])) and any(
                _artefak_di_luar(_sasaran_kurung(b)) for a in _argumen_pipa(tok) for b in a.split(",")):
            tanya(PESAN_ARTEFAK_LUAR)


def _sasaran_kurung(t: str) -> str:
    """`(Get-Location).Path` tetap; `..)` (dari `(Resolve-Path ..)`) menjadi `..`. Kata pembukanya dibiarkan, dan bukan folder lebar."""
    t = t.strip("'\"")
    return re.sub(r"\)(?:\.\w+)?$", "", t) if t.count(")") > t.count("(") else t


def _gabung_join_path(tok: list[str]) -> list[str]:
    """`(Join-Path $PWD 'dist')` menjadi `$PWD/dist`. Anak yang kosong, `..`, `*`, atau dari variabel tidak digabung: induknya yang dinilai."""
    tok = list(tok)
    for j in range(len(tok) - 1, -1, -1):
        if tok[j].lstrip("(").lower() != "join-path":
            continue
        nilai = [k for k in range(j + 1, len(tok)) if tok[k].lower() not in ("-path", "-childpath")][:2]
        anak = tok[nilai[1]].strip("()'\"") if len(nilai) == 2 else ""
        if anak.strip("./\\*") and anak[0] not in "$-" and ".." not in anak:
            tok[j:nilai[1] + 1] = [f"{tok[nilai[0]].rstrip(')')}/{anak}"]
    return tok


_ALIH_PS = re.compile(r"'[^']*'|\"(?:[^\"`]|`.)*\"|(?<!\S)[\d*]?>{1,2}\s*(?:&\d|'[^']*'|\"[^\"]*\"|[^\s;|(){}]+)", re.DOTALL)


def cek_hapus_paksa_ps(cmd: str):
    """`rm -Recurse -Force src`, `Remove-Item src -r -fo` (alias atau opsi singkat; bentuk penuhnya ditolak `cek_teks_mentah`): DITANYA
    kecuali folder sementara/artefak. Nama dari pipa atau `foreach (.. in Get-ChildItem ..)` dinilai `cek_hapus_lewat_alur` (1.7.1)."""
    if not re.search(r"(?<!\S)-fo(?:r|rc|rce)?(?::\$true)?(?![\w-])", cmd, re.I):
        return
    cmd = re.sub(r"`\r?\n", " ", cmd.replace("\\", "/"))  # `\` di sini pemisah folder, bukan escape
    cmd = _ALIH_PS.sub(lambda m: m.group(0) if m.group(0)[0] in "'\"" else " ", cmd)  # `2>$null` bukan sasaran; `"a > "` teks (1.7.2)
    daftar = {}  # `foreach ($d in 'dist','build')`: isi daftarnya yang dinilai; dua perulangan bernama sama digabung (1.7.2)
    for m in _LOOP_FOREACH.finditer(cmd):
        isi = [k for k in re.split(r"[\s,'\"@()]+", m.group(2)) if k]
        daftar.setdefault("$" + m.group(1).lower(), []).extend([] if isi and isi[0].lower() in _AMBIL_DAFTAR else isi)
    for seg in pecah_segmen(cmd):
        tok = buang_pembungkus(token_dari(_PENUGASAN_PS.sub("", seg)))[0]
        if tok and tok[0].lower() == "foreach" and tok[1:2] and tok[1].startswith("("):  # pernyataan, bukan tahap pipa
            tok = ["for", *tok[1:]]
        for t in _pecah_blok(tok) if tok else []:
            if t[0].lower() not in _PENGHAPUS_FOLDER or not any(map(_REKURSIF_PS.fullmatch, t)) or not any(
                    re.fullmatch(r"-fo(?:r|rc|rce)?(?::\$true)?", a, re.I) for a in t):
                continue
            sasaran = [b.strip("{}();'\"") for b in ",".join(_argumen_pipa(_gabung_join_path(t))).split(",")]
            for b in (k for b in sasaran for k in daftar.get(re.sub(r"\.(?:FullName|Name|PSPath)$", "", b, flags=re.I).lower(), [b])):
                b = re.sub(r"/\*?$", "", b)
                if re.fullmatch(r"\$\{?env:te?mp\}?(?:/claude)?", b, re.I):
                    tanya("Ini menghapus seluruh folder sementara, termasuk milik sesi lain yang sedang berjalan; butuh ACC User. Hapus subfolder milik "
                          "pekerjaan ini saja.")
                # `$x/dist` dengan `$x` yang tidak pernah diisi = `/dist` di akar drive; `HKCU:/..` bukan folder (1.7.2)
                m = re.match(r"\$\{?(\w+)\}?/", b)
                asing = (m and m.group(1).lower() not in ("_", "psitem", "pwd", "home", "psscriptroot") and not re.search(
                    rf"\${m.group(1)}\s*(?:=|,[^;\n=]*=|\s+in\s)|\bparam\s*\(", cmd, re.I)) or re.match(r"\w{2,}:", b)
                # `cd ..; ri dist`: nama artefak relatif harus berada di dalam proyek (1.7.3, laporan Databeat)
                if b and not _ITEM_PIPA.fullmatch(b) and (asing or not _sementara_atau_artefak(b) or (
                        re.match(r"[\w.]", b) and ":" not in b and re.search(_ARTEFAK + "$", b))) and not (
                        ".." not in b and re.search(r"^\$\{?env:te?mp\}?/|/AppData/Local/Temp/[^/]", b, re.I)) and not _isi_artefak_proyek(b, folder=not asing):
                    tanya("Hapus folder paksa di luar folder sementara/artefak build tidak bisa dibatalkan; butuh ACC User (AGENTS.md 11 "
                          "butir 3 dan 18).")
                if _artefak_di_luar(b):  # jalur penuh `C:/x/lain/build` (1.7.3)
                    tanya(PESAN_ARTEFAK_LUAR)


_UJI_NAMA_FIND = ("-name", "-iname", "-path", "-ipath", "-wholename")
# Uji find yang membatasi tetapi bukan penyaring nama: pada folder awal lebar putusannya TANYA, bukan TOLAK (review R1)
_UJI_LAIN_FIND = ("-mtime", "-mmin", "-ctime", "-cmin", "-atime", "-amin", "-newer", "-size", "-xtype", "-regex",
                  "-iregex", "-iwholename", "-lname", "-ilname", "-links", "-user", "-group", "-perm", "-inum", "-samefile",
                  "-anewer", "-cnewer", *(f"-newer{x}{y}" for x in "aBcm" for y in "aBcmt"))  # `-newermt <tanggal>`


def _find_tersaring(tok: list[str], batas: int) -> bool:
    """Bentuk aman UTUH: tiap sisi `-o` sebelum tok[batas] punya penyaring nama positif (`-name '*'` bukan penyaring)
    atau `-empty`, dan negasi hanya langsung ke satu uji (`! -type d` mempersempit hasil), bukan kurung."""
    sisi = [False]
    for j, a in enumerate(tok[:batas]):
        if a in ("-o", "-or", ","):
            sisi.append(False)
        elif j and tok[j - 1] not in ("-not", "!") and (
                a == "-empty" or (a in _UJI_NAMA_FIND and j + 1 < batas and tok[j + 1].strip("*?./"))):
            sisi[-1] = True
    satu_uji = (*_UJI_NAMA_FIND, *_UJI_LAIN_FIND, "-type", "-empty")
    return all(sisi) and all(b in satu_uji for a, b in zip(tok[:batas], tok[1:batas]) if a in ("-not", "!"))


def _find_seperti_rm(tok: list[str], batas: int):
    """Sesudah 1.5.0 (celah lama): penghapus `find` di tok[batas] (`-delete`, `-exec rm {}`) TANPA penyaring nama di
    tiap sisi sebelum dirinya, atau yang mengikuti tautan (`-L`/`-H`/`-follow`), atau yang folder awalnya folder pagar,
    dinilai seperti `rm -rf <awal>`: `find . -delete`, `find . -delete -not -name x`, `find . -type f -exec rm {} +`
    DITOLAK; `find -L . -name x -delete` (bersaring, mengikuti tautan) DITANYA (1.5.1). Folder sementara/artefak tetap
    boleh bila tautan tidak diikuti. Tiap penghapus dinilai sendiri (review R3)."""
    j0 = 1
    while j0 < len(tok) and (tok[j0] in ("-H", "-L", "-P", "-D") or re.fullmatch(r"-O\d*", tok[j0])):
        j0 += 2 if tok[j0] == "-D" else 1
    ikut_tautan = "-L" in tok[1:j0] or "-H" in tok[1:j0] or "-follow" in tok
    awal = tok[j0:next((j for j in range(j0, len(tok)) if tok[j][:1] in ("-", "!", "(", "\\")), len(tok))]
    norm = [a.strip("'\"").replace("\\", "/") for a in awal]
    pagar = any(re.search(r"(^|/)\.(git|claude|agents|gemini)(/|$)", n, re.I) for n in norm)
    bersaring = _find_tersaring(tok, batas)
    if (bersaring and not ikut_tautan and not pagar) or VARIAN["dinamis"]:
        return
    try:
        # Pengecualian folder artefak/sementara tidak berlaku bila mengikuti tautan (`rm -rf` tidak mengikutinya):
        # `node_modules/paket` hasil `npm link` menunjuk ke sumber (review R2-1.5.1).
        cek_rm(["rm", "-rf", "--", *(["."] if ikut_tautan else awal)])
    except Keputusan:
        # Review R1: DITOLAK hanya bila folder awalnya lebar (`.`, `..`, `~`, `/`, akar drive, `$HOME`/`$PWD`, tanpa
        # awal) atau folder/berkas pagar, tanpa uji pembatas lain. Selain itu DITANYA (User yang memutuskan):
        # `find node_modules/.cache -delete`, folder Temp Windows, `find logs -mtime +30 -delete`, `find . -xtype l -delete`.
        pagar = pagar or any(map(terlindung, awal))
        lebar = not awal or any(re.fullmatch(r"(?:\./*|/+|~/?|\$\{?(?:HOME|PWD)\}?/?|[A-Za-z]:/?)", n)
                                or re.search(r"(^|/)\.\.(/|$)", n) for n in norm)
        # Review R2: uji pembatas hanya dihitung SEBELUM penghapusnya (`find . -delete -newer x` menghapus semuanya);
        # `-type l` (hanya tautan, mis. hapus symlink rusak) ikut membatasi; `bersaring` = penyaring nama ada di tiap
        # sisi tetapi folder awalnya folder pagar (`find .git -name '*.lock' -delete`): DITANYA, bukan DITOLAK.
        sebelum = tok[j0:batas]
        uji_lain = any(a in _UJI_LAIN_FIND for a in sebelum) or any(
            a in ("-type", "-xtype") and b == "l" for a, b in zip(sebelum, sebelum[1:]))
        # 1.5.1: mengikuti tautan tetapi bersaring di tiap sisi: DITANYA, kecuali folder awalnya folder pagar, juga
        # sesudah `cd .claude`.
        if bersaring and ikut_tautan and not pagar:
            pagar = any(re.search(r"(^|/)\.(git|claude|agents|gemini)(/|$)",
                                  posixpath.normpath(posixpath.join(b.replace("\\", "/"), n)), re.I)
                        for b in basis_folder() for n in (norm or ["."]))
        if (pagar and (ikut_tautan or not bersaring)) or (lebar and not bersaring and (ikut_tautan or not uji_lain)):
            tolak("`find` yang menghapus (`-delete`, `-exec rm {}`) tanpa penyaring nama (`-name`/`-path`/`-empty`) di "
                  "tiap sisi sama dengan `rm -rf` atas folder awalnya; pada folder kerja, folder induk, atau folder "
                  "pagar dilarang, begitu juga `-L`/`-H`/`-follow` pada folder pagar (HANDOVER_PROTOCOL 4.4). "
                  "Boleh: beri penyaring nama, mis. `find . -name '*.tmp' -delete`, atau lihat daftarnya dulu dengan `find` tanpa hapus.")
        tanya("`find` yang menghapus tanpa penyaring nama di tiap sisi (atau dengan `-L`/`-H`/`-follow`) menghapus "
              f"isi `{' '.join(awal) or '.'}` yang cocok, termasuk pekerjaan yang belum di-commit; butuh ACC "
              "(AGENTS.md 18, HANDOVER_PROTOCOL 4.4).")


def cek_find_xargs_rm(cmd: str, segmen: list[str]):
    """`find .. | xargs rm` dinilai sama dengan `find .. -delete` (keputusan User 22 Des 2026). Di antara keduanya hanya
    tahap yang meneruskan semua nama (sort, uniq, cat, tr, tee, `grep -v`) yang ditembus; tahap lain dianggap menyaring."""
    if "xargs" not in cmd and "parallel" not in cmd:
        return
    for rantai, tok, pembungkus, _ in _tahap_pipa(cmd, segmen):
        if tok[0] in ("rm", "unlink", "shred") and any(p in ("xargs", "parallel") for p in pembungkus):
            for t in reversed(rantai):
                if t[0] == "find":
                    coba(_nilai_find_dialirkan, t)  # tiap rantai dinilai, bukan hanya yang pertama (review R4)
                    break
                if not (t[0] in ("sort", "uniq", "cat", "tr", "tee") or (t[0] in ("grep", "egrep", "fgrep") and any(
                        a == "--invert-match" or "v" in kluster_pendek(a) for a in t[1:]))):
                    break


_BLOK_TUTUP = "\0tutup"


def _tahap_pipa(cmd: str, segmen: list[str]):
    """Tiap perintah beserta tahap pipa sebelumnya: (rantai, token, pembungkus, (awal rantai, akhir perintah) di `cmd`)."""
    akhir, awal, rantai = 0, 0, []  # rantai = tahap pipa yang sedang berjalan
    tutup = _pasangan_kurung(cmd) if ALAT["nama"] == "PowerShell" and "{" in cmd else {}
    blok: list[tuple[int, int, list]] = []  # blok pipa yang belum ditutup: (letak penutup, awal rantai, rantai sampai blok itu)
    for seg in segmen:
        if not seg.strip():
            continue
        di = cmd.find(seg, akhir)
        # Teks antarsegmen selain satu pipa = rantai baru; segmen yang tidak ditemukan persis dianggap masih tersambung
        if di >= 0:
            sambung = re.fullmatch(r"(?:\s*(?:;\s*)?[)}])*\s*\|&?\s*", cmd[akhir:di])  # `(find ..) | xargs rm` tetap rantai
            while blok and di > blok[-1][0]:
                n_blok = len(blok.pop()[2]) - 1
                if sambung and n_blok < len(rantai):  # `% { .. } | Get-Item`: penanda bahwa blok itu sudah ditutup (1.7.2)
                    rantai = [*rantai[:n_blok], [*rantai[n_blok], _BLOK_TUTUP], *rantai[n_blok + 1:]]
            if not sambung:  # pernyataan berikutnya di dalam `% { .. }` tetap menerima nama dari pipa blok itu
                _, awal, rantai = blok[-1] if blok else (0, di, [])
                rantai = list(rantai)
            akhir = di + len(seg)
        tok, pembungkus = buang_pembungkus(token_dari(_PENUGASAN_PS.sub("", seg)))  # `$x = Get-ChildItem .. | ..`
        if not tok:
            continue
        potongan = _pecah_blok(tok) if tutup else [tok]
        for n, tok in enumerate(potongan):
            if n:  # `.. } else { ..`: pernyataan baru, tidak menerima pipa cabang sebelumnya (1.7.2)
                rantai = list(blok[-1][2]) if blok else []
                awal = blok[-1][1] if blok else max(di, (cmd.rfind if n == len(potongan) - 1 else cmd.find)(tok[0], max(di, 0), akhir), 0)
            nama, kurung, isi = tok[0].partition("{")
            if tutup and kurung and nama.lower() in (*_BLOK_PIPA, *_PENYARING_PS):  # `%{gci ..}` = `% { gci ..}`
                tok = [nama, "{" + isi, *tok[1:]]
            tok = [re.sub(r"\.exe$", "", os.path.basename(tok[0]).lower()), *tok[1:]]
            yield list(rantai), tok, pembungkus, (awal, akhir)
        rantai.append(tok)  # yang terakhir mengisi pipa berikutnya
        if tutup and len(rantai) > 1 and di >= 0 and tok[0].partition("{")[0] in (*_BLOK_PIPA, *_PENYARING_PS):
            batas = tutup.get(cmd.find("{", di, akhir), -1)
            if batas >= akhir:
                blok.append((batas, awal, list(rantai)))


_KATA_BLOK = ("try", "else", "finally", "do", "catch")


def _pecah_blok(tok: list[str]) -> list[list[str]]:
    """Perintah-perintah di segmen PowerShell yang dipisah kurung blok pernyataan: `if (a) { b } else { c` = a, b, c. Kurung milik
    argumen (`@{..}`, `Sort-Object {..}`) dan tahap `% {`/`? {` dibiarkan utuh."""
    if tok[0].partition("{")[0].lower() in (*_BLOK_PIPA, *_PENYARING_PS):
        return [tok]
    hasil, kini, tumpuk = [], [], []

    def selesai():
        nonlocal kini
        if kini and kini[-1].lower() in _KATA_BLOK:
            kini.pop()
        if kini:
            hasil.append(kini)
        kini = []
    for t in tok:
        if not re.search(r"[{}]", t) or re.search(r"\s", t):  # berspasi = teks berkutip
            kini.append(t)
            continue
        potong = ""
        for bagian in re.split(r"([{}])", t):
            if bagian == "{":
                kiri = potong or (kini[-1] if kini else "")
                if tumpuk[-1:] != ["argumen"] and (not kiri or kiri[-1] == ")" or kiri.lower() in _KATA_BLOK or (
                        kiri[-1] == "]" and "catch" in map(str.lower, kini))):
                    kini += [potong] if potong else []
                    potong = ""
                    selesai()
                    tumpuk.append("pernyataan")
                    continue
                tumpuk.append("argumen")
            elif bagian == "}" and (tumpuk.pop() if tumpuk else "") != "argumen":
                kini += [potong] if potong else []
                potong = ""
                selesai()
                continue
            potong += bagian
        kini += [potong] if potong else []
    selesai()
    return hasil or [tok]


def _pasangan_kurung(cmd: str) -> dict[int, int]:
    """Letak `{` -> letak `}` pasangannya di teks PowerShell; kurung di dalam kutip dan komentar tidak dihitung."""
    hasil, buka = {}, []
    samar = re.sub(r"'[^']*'|\"(?:[^\"`]|`.)*\"|(?<![^\s;(){}])#[^\n]*", lambda m: "'" * len(m.group(0)), cmd, flags=re.S)
    for m in re.finditer(r"[{}]", samar):
        if m.group(0) == "{":
            buka.append(m.start())
        elif buka:
            hasil[buka.pop()] = m.start()
    return hasil


_PEMINDAH = {"move-item", "mi", "rename-item", "rni", "ren"}
_PENULIS = {"set-content", "add-content", "ac", "out-file", "tee"}
_PENGHAPUS = {"rm", "unlink", "shred", "truncate", "mv", "remove-item", "ri", "del", "erase", "rd", "rmdir", "clear-content", "clc",
              *_PEMINDAH, *_PENULIS}
_PENGHAPUS_SAJA = "|".join(sorted(_PENGHAPUS - _PENULIS, key=len, reverse=True))
_AWAL_PERINTAH = r"(?:^|[;\n|&({]|\b(?:do|then|else|sudo|command|git)\s)\s*(?:\\|/(?:usr/)?bin/)?"
_LOOP_FOR = re.compile(r"\bfor\s+(\w+)\s+in\s+([^;\n]*)[;\n]\s*do\b(.{0,3000}?)\bdone\b", re.DOTALL)  # dibatasi: waktu tetap linear
_LOOP_FOREACH = re.compile(r"\bforeach\s*\(\s*\$(\w+)\s+in\s+((?:[^()]|\([^()]*\)){0,3000})\)\s*\{(?=([^}]{0,3000}))", re.IGNORECASE)
_LOOP_WHILE = re.compile(r"\|\s*while\b([^;\n]*)[;\n]\s*do\b(.{0,3000}?)\bdone\b", re.DOTALL)


def _menyebut_pagar(teks: str) -> bool:
    return any(re.search(r"(^|/)\.(git|claude|agents|gemini)(/|$)", k.replace("\\", "/"), re.I) or terlindung(k) or glob_menyasar_pagar(k)
               for k in dict.fromkeys(re.split(r"[\s,;|&<>()'\"`{}]+", teks)) if k and not k.startswith("-"))  # kata yang sama dinilai sekali


def _isi_menghapus(isi: str, nama: list[str]) -> bool:
    """True bila badan perulangan menghapus, memindah, atau menimpa berkas yang namanya dari variabel `nama`. Nama penghapus
    dihitung hanya di posisi perintah (`grep rm $f` bukan penghapus); penulis dan penyalin hanya bila tujuannya persis variabel itu."""
    var = r"[\"']?\$\{?(?:" + "|".join(map(re.escape, nama)) + r")\b"
    sifat = r"(?:\.(?:FullName|Name|PSPath)\b)?"  # `$f.FullName` (PowerShell) = berkas itu juga
    utuh = var + sifat + r"\}?[\"']?\s*(?:$|[;\n|&})])"
    return bool(re.search(_AWAL_PERINTAH + rf"(?:(?:{_PENGHAPUS_SAJA})|(?:sed|perl)\s[^;|&\n]{{0,60}}?(?<![^\s'\"])(?:-\w{{0,9}}i[\w.]{{0,20}}|--in-place\S{{0,20}}))\s[^;|&\n]{{0,300}}?" + var, isi, re.I)
                or re.search(_AWAL_PERINTAH + rf"(?:{'|'.join(_PENULIS)})\s+(?:(?:-[\w-]+\s+(?:utf8\w*\s+|ascii\s+|unicode\s+)?){{0,4}}|"
                             r"[^;|&\n]{0,300}?\s-(?:path|literalpath|filepath)\s+)" + var + sifat + r"\}?[\"']?(?=$|[\s;|&})])", isi, re.I)
                or re.search(_AWAL_PERINTAH + r"(?:cp|copy-item|cpi|copy)\s(?![^;|&\n]{0,300}?-(?:t|-target-directory)\b)[^;|&\n]{0,300}?\s" + utuh, isi, re.I)
                or re.search(r">\s*" + utuh, isi))


def _hanya_salinan(isi: str, nama: str, daftar: list[str]) -> bool:
    """True bila yang dihapus badan perulangan hanya salinan berkas pagar (`rm $f.bak`, `rm /tmp/$f`), bukan berkasnya: tiap nama di
    daftar HARFIAH disisipkan lalu sasarannya dinilai. Bentuk lain (`${f%.bak}`, glob, `$(..)`, `$f` diisi ulang) = False (1.7.2)."""
    ps = ALAT["nama"] == "PowerShell"
    var = rf"\$(?:{re.escape(nama)}(?!\w)|\{{{re.escape(nama)}\}})"
    if not daftar or len(daftar) * len(isi) > 20_000:  # waktu: daftar panjang dinilai seperti biasa
        return False
    if any(not re.fullmatch(r"[\w./:@+-]+", d) or ".." in d for d in daftar) or re.search(
            rf"[`\n]|\$\(|(?<![\w$]){re.escape(nama)}\+?=|\bread\b|(?<!\$)\(|\${re.escape(nama)}\s*[-+*]?=", isi):
        return False
    sisa = []
    for seg in pecah_segmen(isi):
        if not re.match(r"\s*(?:rm|unlink|remove-item|ri|del|erase)\s", seg, re.I):
            # Perintah lain di badan yang sama harus dikenal; `dd of=$f`, `ln -sf`, `| xargs rm` = dinilai seperti biasa (uji cabang Spectrack)
            if not re.match(r"[\s{}]*(?:$|#|(?:(?:do|then|else|if|!)\s+)*(?:cp|copy-item|echo|printf|write-(?:host|output)|cat|get-content|cmp|diff|grep|wc|ls|"
                            r"head|tail|mkdir|test|test-path|\[{1,2}|sed|true|:|fi|done)(?![\w-]))", seg, re.I):
                return False
            sisa.append(re.sub(r"'[^']*'|\"[^\"]*\"", lambda m: re.sub(r"[;|&]", "_", m.group(0)), seg))  # `sed -i 's/a;b/c/' $f`
            continue
        if ps and re.search(var + r"[.\[]", re.sub(r"\"[^\"]*\"", "", seg)):  # `$f.ToString()` = berkas itu sendiri
            return False
        for d in daftar:
            for k in token_dari(re.sub(var, lambda _: d, seg))[1:]:
                if not re.fullmatch(r"[\w./:@+-]+", k) or (_menyebut_pagar(k) and not (k.startswith(("/tmp/", "/var/tmp/")) and ".." not in k)):
                    return False
    return not _isi_menghapus("\n".join(sisa), [nama])


def _menyusun_nama_pagar(isi: str, nama: str, daftar: list[str]) -> bool:
    """`for f in AGENTS CLAUDE; do rm $f.md; done`, `for f in AGENTS.md.bak; do rm ${f%.bak}; done`: nama berkas pagar yang dihapus
    baru lengkap di badan perulangan. Tiap nama HARFIAH disisipkan lalu sasarannya dinilai (1.7.2)."""
    if len(daftar) * len(isi) > 20_000 or not _isi_menghapus(isi, [nama]):  # waktu
        return False
    var = rf"\$(?:{re.escape(nama)}(?!\w)|\{{{re.escape(nama)}(?:%%?([\w.]+))?\}})"
    for d in daftar:
        if not re.fullmatch(r"[\w./:@+-]+", d):
            continue
        # `\x01` menandai nama yang disisipkan; `rm $f.md AGENTS.txt` tetap hanya menilai yang tersusun. `removesuffix` baru ada di Python 3.9
        for seg in pecah_segmen(re.sub(var, lambda m: "\x01" + re.sub(re.escape(m.group(1) or "") + r"\Z", "", d), isi)):
            if re.match(r"\s*(?:rm|unlink|mv|remove-item|ri|del|erase)\s", seg, re.I) and any(
                    "\x01" in k and _menyebut_pagar(k.replace("\x01", "")) for k in token_dari(seg)[1:]
                    if not k.startswith(("/tmp/", "/var/tmp/"))):
                return True
    return False


def _pasti_dihapus(isi: str, nama: list[str]) -> bool:
    """True bila badan perulangan menghapus berkas yang namanya PERSIS variabel itu tanpa syarat apa pun."""
    return not re.search(r"\[|&&|\|\||\b(?:if|test|case|grep|continue|break)\b", isi) and bool(re.search(
        r"(?:^|[;\n])\s*(?:rm|unlink|shred)\s(?:\s*-[\w-]+)*\s*[\"']?\$\{?(?:" + "|".join(map(re.escape, nama)) + r")\}?[\"']?\s*(?:$|[;\n])", isi))


# Perulangan `while read` yang masukannya bukan pipa: `done < <(ls ..)`, `done <<< ".."`, `done <<EOF`; dan `mapfile A < <(ls ..)`
_LOOP_MASUK = re.compile(
    r"\bwhile\b([^;\n]*)[;\n]\s*do\b([\s\S]{0,3000}?)\bdone\b[ \t]*(?:<[ \t]*<\(([^()\n]*(?:\([^()\n]*\)[^()\n]*)*)\)|<<<[ \t]*(\"[^\"\n]*\"|'[^'\n]*'|[^\s;&|]+)|"
    r"<<-?[ \t]*['\"]?(\w+)['\"]?[^\n]*\n)")
_MAPFILE = re.compile(r"\b(?:mapfile|readarray)\b[^;\n<]*?\s(\w+)[ \t]*<[ \t]*<\(([^()\n]*)\)")


PESAN_ALUR = ("Perulangan atau pipa ini bisa menghapus/menimpa berkas aturan atau pagar agent; butuh ACC User (AGENTS.md 11 butir 7). "
              "Bila sasarannya berkas lain, pisahkan dari perintah yang menyebut berkas pagar.")


def cek_baca_masukan(cmd: str, terang: str):
    """`terang` = `cmd` tanpa isi heredoc: perulangan yang hanya contoh di dalam heredoc tidak dinilai (1.7.2)."""
    if ALAT["nama"] == "PowerShell" or not ("while" in cmd or "mapfile" in cmd or "readarray" in cmd):
        return
    calon = [(re.findall(r"[A-Za-z_]\w*", m.group(1).partition("read")[2]), m.group(2), m.group(3) or m.group(4) or "", m.group(3) is not None, m)
             for m in _LOOP_MASUK.finditer(cmd) if cmd[m.start():m.end(2)] in terang]
    calon += [([m.group(1)], cmd[m.end():m.end() + 3000], m.group(2), True, None) for m in _MAPFILE.finditer(terang)]
    sebut = None
    for nama, isi, sumber, perintah, m in calon:
        if not nama or not _isi_menghapus(isi, nama):
            continue
        if m and m.group(5):
            sebut = _menyebut_pagar(cmd) if sebut is None else sebut
            if not sebut:
                continue
            # isi heredoc dicari terpisah: di dalam regex-nya waktunya meledak (170 detik untuk 15 KB)
            sumber = cmd[m.end():]
            tutup = re.search(rf"^[ \t]*{m.group(5)}\b", sumber, re.M)
            sumber = sumber[:tutup.start()] if tutup else sumber
        tok = token_dari(sumber.split("|")[0]) if perintah else []
        if tok[:1] == ["find"]:
            if _pasti_dihapus(isi, nama) and "|" not in sumber:
                _nilai_find_dialirkan(tok)
        if _find_dari_pagar(tok) if tok[:1] == ["find"] else _menyebut_pagar(sumber):
            tanya(PESAN_ALUR)


def _find_dari_pagar(t: list[str]) -> bool:
    """True bila `find` ini mulai dari folder pagar atau mencari nama berkas pagar; `-path ./.git -prune` tidak dihitung."""
    awal = t[1:next((j for j, a in enumerate(t) if j and a[:1] in ("-", "!", "(", "\\")), len(t))]
    nama = [b for x, a, b in zip(t, t[1:], t[2:]) if a in ("-name", "-iname") and x not in ("-not", "!")]
    return _menyebut_pagar(" ".join(awal)) or any(map(terlindung, nama))


_PENGHAPUS_FOLDER = ("remove-item", "ri", "rm", "del", "erase", "rd", "rmdir")
# Nama dari pipa seutuhnya: `$_`, `$PSItem.FullName`, `$($_.Name)`, `./$_`
_ITEM_PIPA = re.compile(r"(?:(?:\.|\$PWD)/)?(?:\$\()?\$(?:_|PSItem)\b(?:\.(?:FullName|Name|PSPath))?\)?", re.IGNORECASE)
_AMBIL_DAFTAR = ("get-childitem", "gci", "ls", "dir", "get-item", "gi")
_BLOK_PIPA = ("foreach-object", "%", "foreach")
_PENYARING_PS = ("where-object", "where", "?")
# Syarat yang memilih sebagian isi folder: pembanding (`$_.Name -like 'tmp*'`), awalan/akhiran nama, folder kosong, atau berkas
# penanda (`Test-Path "$_/.usang"`). `if (Test-Path $_)`, `? { $_.PSIsContainer }`, dan `-eq $true` benar untuk semuanya; `-ne`
# dan `-notin` menghapus semua kecuali yang disebut. Keduanya bukan penyaring.
_SARING_PS = re.compile(
    r"(?:\bif\s*\([^\n{]{0,300}?|(?:\bwhere(?:-object)?\b|\|\s*\?)[^}]{0,300}?)(?:(?<=\s)-[ci]?(?:like|match|eq|lt|le|gt|ge|in|contains)\b"
    r"(?!\s*\$(?:true|false|null)\b)|\.(?:StartsWith|EndsWith|Contains)\(|(?:-not|!)\s*\(\s*(?:Get-ChildItem|gci|dir|ls)\b"
    r"|(?:-not|!)\s*\$_\.(?:GetFileSystemInfos\(|GetFiles\([^)\n]{0,60}AllDirectories|Length\s*[)}])"  # berkas kosong, folder kosong
    r"|(?<!-not \()(?<!!\()(?<!! \()Test-Path\s+(?:-\w+\s+)?(?:"
    r"\(\s*Join-Path\s+(?:-Path\s+)?\S{1,80}\s+(?:-ChildPath\s+)?[\"']?[\w.]|[\"']?\$[^\s{\"']{0,80}/[\w.]))", re.IGNORECASE)
# `if (<syarat>) { continue }` / `{ return }` membalik syaratnya; `-not (.. -like 'src')` = semua kecuali src (1.7.2)
_LEWATI_PS = re.compile(r"\bif\s*\(([^{}\n]{0,300})\)\s*\{\s*(?:continue|return)\s*;?\s*\}", re.IGNORECASE)
_BUKAN_PS = r"(?:-not|!)\s*\(\s*[^\s()]{1,120}\s+-[ci]?(?:like|match|eq|in|contains)\s+[^()\n]{1,300}\)"


def _disaring_ps(teks: str) -> bool:
    def lewati(m) -> str:
        syarat = m.group(1)
        memilih = " -and " not in syarat and re.search(
            # `-not (Test-Path $d.FullName)` selalu salah untuk folder yang baru didaftar, jadi tidak memilih apa pun
            r"-[ci]?not(?:like|match|in|contains)\b|-[ci]?ne\b|(?:-not|!)\s*\(\s*(?:Test-Path(?!\s+(?:-\w+\s+)?[\"']?\$[\w.]+[\"']?\s*\))|\$\S+\s+-[ci]?(?:like|match|in|eq|contains))\b", syarat, re.I)
        return "if ($x -like y)" if memilih else " "
    return bool(_SARING_PS.search(re.sub(_BUKAN_PS, " ", _LEWATI_PS.sub(lewati, teks), flags=re.I)))


def _isi_menghapus_folder(isi: str, nama: str) -> str | None:
    """Isi sebelum penghapusnya bila badan perulangan menghapus rekursif folder yang namanya PERSIS variabel itu (`rm -r "$d"`,
    bukan `"$d/dist"`); None bila tidak."""
    for m in re.finditer(_AWAL_PERINTAH + rf"(?:{'|'.join(_PENGHAPUS_FOLDER)})(\s[^;|&\n}}]{{0,300}})", isi, re.I):
        kata = _gabung_join_path([k.strip("'\"") for k in m.group(1).split()])  # `(Join-Path $d 'dist')` = subfoldernya (1.7.2)
        if any(_REKURSIF_PS.fullmatch(k) or k == "--recursive" or re.fullmatch(r"-[a-zA-Z]*[rR][a-zA-Z]*", k) for k in kata) and any(
                re.fullmatch(rf"\$\{{?{re.escape(nama)}\}}?(?:\.(?:FullName|Name|PSPath))?['\")]*", k, re.I) for k in kata):
            return isi[:m.start() + 1]
    return None


def _daftar_lebar(tok: list[str]) -> bool:
    """`Get-ChildItem` tanpa penyaring nama atas folder lebar (atau folder kerja)."""
    if tok[0] not in _AMBIL_DAFTAR or any(
            a.lower() in ("-filter", "-include") and b.strip("*?.") for a, b in zip(tok, tok[1:])):
        return False
    utuh = [tok[0]]
    for a in tok[1:]:  # `-Exclude src, docs` = satu nilai
        if utuh[1:] and (utuh[-1].endswith(",") or a.startswith(",")):
            utuh[-1] += a
        else:
            utuh.append(a)
    awal = _argumen_pipa(utuh)
    return not awal or any(folder_lebar(b) for a in awal for b in a.split(",") if b)


def _asal_lebar(rantai: list[list[str]]) -> list[str] | None:
    """Pengambil daftar yang mengisi pipa ini bila folder awalnya lebar, beserta opsi pengambil di antaranya. Yang terdekat menentukan
    (`% { gci "$_/dist" | ri -r }`), kecuali ia hanya membuka nama dari pipa luar (`% { gci $_ | ri -r }`, `gci x | gci -File`).
    None juga bila sesudahnya ada tahap yang memilih sebagian nama (`ls | grep tmp`, `| Select-Object -First 1`)."""
    opsi: list[str] = []
    for i in range(len(rantai) - 1, -1, -1):
        t = rantai[i]
        if t[0] in _BLOK_PIPA:
            t = _isi_blok(t) or t
        if t[0] in _PENGHAPUS:  # bukan pengambil dan bukan penyaring (waktu)
            continue
        rendah = [a.lower() for a in t]
        if (t[0] in ("grep", "egrep", "fgrep", "rg", "select-string", "sls") and not (
                {"--invert-match", "-notmatch"} & set(rendah) or "v" in "".join(map(kluster_pendek, t[1:] if t[0][0] != "s" else [])))) or (
                t[0] in ("head", "tail")) or (t[0] in ("select-object", "select") and {"-first", "-last", "-index"} & set(rendah)):
            return None
        if t[0] not in _AMBIL_DAFTAR:
            continue
        dari_pipa = i and (rantai[i - 1][0] not in _BLOK_PIPA or _BLOK_TUTUP in rantai[i - 1]) and t is rantai[i] and not _argumen_pipa(t)
        if not dari_pipa and _daftar_lebar(t):
            return [*t, *opsi]
        if {"-filter", "-include"} & set(rendah) or not (dari_pipa or any(map(_ITEM_PIPA.fullmatch, t[1:]))):
            return None
        opsi += t[1:]
    return None


def _isi_blok(t: list[str]) -> list[str] | None:
    """Perintah terakhir di dalam tahap `% { ..` yang bloknya belum ditutup di segmen itu; None bila sudah ditutup."""
    t = [a for a in t if a != _BLOK_TUTUP]
    teks = [a for a in t if not re.search(r"\s", a)]
    j = next((j for j, a in enumerate(t) if "{" in a), 0)
    if not j or sum(a.count("{") - a.count("}") for a in teks) <= 0:
        return None
    isi = t[j].partition("{")[2]
    akhir = _pecah_blok([*([isi] if isi else []), *t[j + 1:]] or [""])[-1]
    return [akhir[0].lower(), *akhir[1:]]


# Nilai yang DIKECUALIKAN bukan sasaran: `-Exclude .git`, `$_.FullName -notlike '*.git*'`, `-not ($_.Name -like '.git*')`
_KECUALI_PS = re.compile(r"(?<!\S)-(?:exclude|[ci]?not(?:like|match|in|contains)|[ci]?ne)\s+[^\s,]+(?:\s*,\s*[^\s,]+)*|(?<!\()" + _BUKAN_PS, re.IGNORECASE)


def _sebutan(t: list[str]) -> str:
    """Teks tahap pipa yang bisa memuat nama berkas pagar. `Get-ChildItem docs -Filter *.md` dinilai sebagai `docs/*.md`, karena
    AGENTS.md tidak ada di sana."""
    if t[0] in _AMBIL_DAFTAR:
        if any(a.lower() == "-filter" and b == "__pycache__" for a, b in zip(t, t[1:])):  # hasil kompilasi, dibuat ulang sendiri
            return ""
        awal = [b for a in _argumen_pipa(t) for b in a.split(",") if b]
        if awal and not any(map(folder_lebar, awal)):
            nilai = [v for a, b in zip(t, t[1:]) if a.lower() in ("-filter", "-include") for v in b.split(",") if v]
            return " ".join([*awal, *(f"{a.rstrip('/')}/{v}" for a in awal for v in nilai), *(v for v in nilai if not re.search(r"[*?\[]", v))])
    return _KECUALI_PS.sub(" ", " ".join(t if t[0] not in _PENAMPIL_NAMA else t[1:]))


def _tujuan_penulis(tok: list[str], mulai: int) -> str:
    """Berkas yang ditulis `Set-Content`/`Add-Content`/`Out-File`/`tee` di tok[mulai]: nilai `-Path` atau argumen pertama."""
    sisa = tok[mulai:]
    jalur = [b for a, b in zip(sisa, sisa[1:]) if a.lower() in ("-path", "-literalpath", "-filepath")] or _argumen_pipa(sisa)
    return jalur[0].strip("{}();'\"") if jalur else ""


def _argumen_pipa(tok: list[str]) -> list[str]:
    """Argumen berupa jalur, tanpa nilai opsi (`Move-Item -Destination x`, `Get-ChildItem -Filter *.log`) dan kurung blok."""
    bernilai = ("-destination", "-newname", "-filter", "-include", "-exclude", "-depth", "-erroraction", "-ea", "-value", "-encoding")
    return [b for a, b in zip(tok, tok[1:]) if not b.startswith("-") and a.lower() not in bernilai and b.strip("{}();")]


def _menulis_folder_lebar(tok: list[str]) -> bool:
    """`echo ..`, `printf '%s' ~`: nama folder lebar yang ditulis harfiah ke pipa."""
    return tok[:1] in (["echo"], ["printf"]) and any(folder_lebar(b) for a in tok[1:] if not a.startswith("-") for b in a.split() if b)


def cek_hapus_lewat_alur(cmd: str, segmen: list[str]):
    """Berkas aturan/pagar yang namanya sampai ke perintah hapus lewat perulangan atau pipa (`for f in AGENTS.md; do rm $f; done`,
    `ls .claude/hooks/* | xargs rm`, `Get-ChildItem .claude/hooks | Remove-Item`) DITANYA; bentuk langsungnya ditolak (1.7.1,
    laporan Pochi). Penghapusan rekursif PowerShell yang sasarannya datang dari pipa ikut dinilai."""
    pesan = PESAN_ALUR
    if ALAT["nama"] == "PowerShell":  # `\` di sini pemisah folder, bukan escape
        if "\\" in cmd:
            cmd = cmd.replace("\\", "/")
            segmen = pecah_segmen(cmd)  # dipecah ulang: `"..\" | ri` tadinya dibaca kutip yang belum ditutup (1.7.2)
    tutup = _pasangan_kurung(cmd) if _LOOP_FOREACH.search(cmd) else {}
    for pola in (_LOOP_FOR, _LOOP_FOREACH):
        for m in pola.finditer(cmd):
            isi = m.group(3)
            if pola is _LOOP_FOREACH:  # sampai `}` pasangannya, bukan `}` pertama (`"${d}"`, `if (..) {..}`)
                isi = cmd[m.start(3):min(tutup.get(m.start(3) - 1, m.end(3)), m.start(3) + 3000)]
                isi = re.sub(r"\}[ \t]+(?=[A-Za-z])", "}; ", isi)  # `if (..) { continue } Remove-Item ..`

            def pecah(pemisah: str) -> list[str]:
                kata = re.findall(rf"(?:\"[^\"]*\"|'[^']*'|[^{pemisah}\"'])+", m.group(2).split("|")[0])
                return [k for k in (re.sub(r"['\"]", "", k.strip("@()")) for k in kata) if k]
            daftar = pecah(r"\s")
            ambil = [daftar[0].lower(), *daftar[1:]] if daftar and daftar[0].lower() in _AMBIL_DAFTAR else None
            if _isi_menghapus(isi, [m.group(1)]) and _menyebut_pagar(
                    f"{_sebutan(ambil)} {_KECUALI_PS.sub(' ', m.group(2).partition('|')[2])}" if ambil else m.group(2)) and (
                    ambil or not _hanya_salinan(isi, m.group(1), pecah(r"\s,"))):
                tanya(pesan)
            if not ambil and _menyusun_nama_pagar(isi, m.group(1), pecah(r"\s,")):
                tanya(pesan)
            sebelum = _isi_menghapus_folder(isi, m.group(1))
            if sebelum is not None:  # `for d in */; do rm -r "$d"; done`, `foreach ($f in Get-ChildItem ..) {..}`
                m_ls = re.fullmatch(r"\s*(?:\$\(|`)\s*ls(\s[^|`)]*)?[`)]\s*", m.group(2))  # `for d in $(ls)` = `for d in *` (1.7.2)
                if ambil:
                    lebar = _daftar_lebar(ambil) and not _disaring_ps(f"{m.group(2)} {sebelum}")
                elif m_ls:
                    awal_ls = [a.strip("'\"") for a in (m_ls.group(1) or "").split() if a[0] != "-"]
                    lebar = (not awal_ls or any(map(folder_lebar, awal_ls))) and not re.search(r"\[|\b(?:if|test|case|grep)\b", sebelum)
                else:
                    lebar = any(map(folder_lebar, pecah(r"\s,")))
                if lebar:
                    tanya(PESAN_HAPUS_LEBAR)
    for m in _LOOP_WHILE.finditer(cmd):
        kiri = re.split(r"[;\n]", cmd[:m.start()])[-1]
        nama = re.findall(r"[A-Za-z_]\w*", m.group(1).partition("read")[2])
        if nama and _isi_menghapus(m.group(2), nama) and _menyebut_pagar(kiri):
            tanya(pesan)
        if _menulis_folder_lebar(token_dari(kiri.split("|")[-1])) and any(_isi_menghapus_folder(m.group(2), n) is not None for n in nama):
            tanya(PESAN_HAPUS_LEBAR)
        tahap = [buang_pembungkus(token_dari(t))[0] for t in kiri.split("|")]
        if tahap[0][:1] == ["find"] and all(t and (t[0] in ("sort", "uniq", "cat", "tr", "tee") or (t[0] == "grep" and "v" in "".join(
                map(kluster_pendek, t[1:])))) for t in tahap[1:]) and _pasti_dihapus(m.group(2), nama):
            _nilai_find_dialirkan(tahap[0])  # `find . | while read f; do rm "$f"; done` = `find . | xargs rm` (1.7.2)
    cek_baca_masukan(cmd, cmd)
    polos = re.sub(r"[\\'\"`^\n]", "", cmd).lower()
    if "|" not in cmd or not any(k in polos for k in (*_PENGHAPUS, "sed", "perl")):  # tidak ada nama penghapus sama sekali (waktu)
        return
    menyebut_pagar = functools.lru_cache(maxsize=None)(lambda t: _menyebut_pagar(_sebutan(list(t))))  # tahap sama dinilai sekali (waktu)
    disaring: set[int] = set()  # awal rantai yang sudah terbukti disaring, supaya teksnya tidak dicari ulang di tiap tahap (waktu)
    for rantai, tok, pembungkus, (awal, akhir) in _tahap_pipa(cmd, segmen):
        if not rantai:
            continue
        nama_blok, kurung, isi_blok = tok[0].partition("{")
        if kurung and nama_blok in _BLOK_PIPA:  # `%{Remove-Item $_}`
            tok = [nama_blok, "{" + isi_blok, *tok[1:]]
        blok = tok[0] in _BLOK_PIPA
        if not blok and tok[0] not in _PENGHAPUS and tok[0] not in ("sed", "perl"):
            continue
        kata = [t.strip("{}();").lower() for t in tok]
        # Di dalam blok, nama dihitung hanya di posisi perintah (`Select-String -Pattern rm $_` bukan penghapus)
        perintah = {j: re.split(r"[{(;]", t.lower().rstrip("{}();"))[-1] for j, t in enumerate(tok)
                    if blok and j and (re.search(r"[{(;]", t) or tok[j - 1][-1:] in ("{", "(", ";", "=")
                                       or tok[j - 1].lower() in ("return", "git", "/c"))}
        # cmdlet yang membaca nama dari pipa
        ps_kosong = "-" in tok[0] or tok[0] in ("ri", "del", "erase", "rm", "clc", "ac", *_PEMINDAH)
        lewat_xargs = any(p in ("xargs", "parallel") for p in pembungkus)
        di_blok = (bool(_ITEM_PIPA.fullmatch(_tujuan_penulis(tok, 0))) if tok[0] in _PENULIS else any(
            re.search(r"\$(?:_|psitem)\b", a, re.I) for a in tok[1:])) and any(
            t[0].partition("{")[0] in _BLOK_PIPA for t in rantai)  # rantai ditelusuri terakhir (waktu)
        hapus = any(k in _PENGHAPUS and (k not in _PENULIS or _ITEM_PIPA.fullmatch(_tujuan_penulis(tok, j)))
                    for j, k in perintah.items()) or (
            (lewat_xargs or di_blok or (ps_kosong and not _argumen_pipa(tok))) and (
                tok[0] in _PENGHAPUS or (tok[0] in ("sed", "perl") and any("i" in kluster_pendek(a) for a in tok[1:]))))
        if not hapus or (not blok and ALAT["nama"] == "PowerShell" and _hanya_whatif(tok[1:])):  # `Get-ChildItem | Remove-Item -WhatIf`
            continue
        if lewat_xargs and _menulis_folder_lebar(rantai[-1]) and any(a == "--recursive" or set(kluster_pendek(a)) & set("rR") for a in tok[1:]):
            tanya(PESAN_HAPUS_LEBAR)  # `echo .. | xargs rm -r` (1.7.2)
        rm_find = tok[0] in ("rm", "unlink", "shred")  # `find .. | xargs rm` dinilai cek_find_xargs_rm
        sumber = [t for t in rantai if t[0] != "find" and not (t[0] in ("grep", "egrep", "fgrep") and any(
            a == "--invert-match" or "v" in kluster_pendek(a) for a in t[1:]))]
        if any(menyebut_pagar(tuple(t)) for t in sumber) or (
                not rm_find and any(t[0] == "find" and _find_dari_pagar(t) for t in rantai)):
            tanya(pesan)
        # `Get-ChildItem .. | Remove-Item -Recurse` dan `Get-ChildItem -Recurse | Remove-Item` tanpa penyaring nama
        if (tok[0] in _PENGHAPUS_FOLDER or set(_PENGHAPUS_FOLDER) & set(perintah.values())) and (
                not (di_blok or blok) or any(  # `Join-Path $_ 'dist'` = subfoldernya, bukan item itu
                    _ITEM_PIPA.fullmatch(k) and kata[j - 1] != "join-path" and kata[max(0, j - 2):j] != ["join-path", "-path"]
                    for j, k in enumerate(kata))):
            asal = _asal_lebar(rantai) if awal not in disaring else None
            if asal and any(_REKURSIF_PS.fullmatch(a) for a in kata[1:] + asal[1:]):
                if not _disaring_ps(cmd[awal:akhir]):
                    tanya(PESAN_HAPUS_LEBAR)
                disaring.add(awal)


def _nilai_find_dialirkan(tok: list[str]):
    for j, a in enumerate(tok[:-1]):
        if a in _UJI_NAMA_FIND and tok[j - 1] not in ("-not", "!") \
                and (terlindung(tok[j + 1]) or glob_menyasar_pagar(tok[j + 1])):
            tolak(f"`find {a} {tok[j + 1]} | xargs rm` menghapus berkas aturan/pagar lewat shell (HANDOVER_PROTOCOL 4.4).")
    cetak = [j for j, a in enumerate(tok) if a in ("-print", "-print0", "-printf", "-ls")]
    if not cetak and {"-exec", "-execdir", "-ok", "-okdir"} & set(tok):
        return  # find tidak mencetak namanya; yang keluar hanya hasil perintah `-exec` (mis. `grep -l`)
    for j in cetak or [len(tok)]:
        coba(_find_seperti_rm, tok, j)


# ---------------------------------------------------------------------------
# Pemeriksa teks mentah, database, dependensi, rahasia
# ---------------------------------------------------------------------------

PEMISAH_NILAI = re.compile(r"[\s;|&<>()=,'\"`$@{}:]+")
NAMA_VAR = re.compile(r"([A-Za-z_]\w*)(?:\[[^\]]*\])?\+?=(.*)", re.DOTALL)


# Sesudah 1.5.0 (B3/B4 uji cabang Databeat): bentuk aman UTUH untuk skrip sed di dalam substitusi (`$(.. | sed 's/x.*//')`,
# `<(sed ..)`, `X=$(.. | sed ..)`). Skrip = hanya perintah `s<d>regex<d>pengganti<d>bendera` dipisah `;`; pengganti hanya
# huruf/angka/spasi/`_`/`-` (tidak menulis glob baru; `&` dan `\N` MENERUSKAN nama yang dipilih regex dari `ls`/`find`,
# jadi skrip yang memuatnya tetap dinilai seperti 1.5.0, review R1-1.5.1), bendera hanya
# g/p/I/angka (tanpa `w <berkas>` dan `e`), `$` hanya sebagai jangkar akhir, dan tidak ada nama berkas rahasia di dalam
# skrip (kelas satu huruf `[.]env` dibaca `.env`, review R3).
# Yang cocok dikosongkan dari pemeriksaan GLOB; argumen lain (berkas yang dibaca sed) tetap diperiksa seperti biasa.
_SED_S_AMAN = "|".join(
    r"s{d}(?:\\[^\n]|[^{k}\\\n'\"`$]|\$(?={d}))*{d}[A-Za-z0-9_ -]*{d}[gpI0-9]*".format(d=re.escape(d), k=re.escape(d))
    for d in "/#|,:@!")
_SKRIP_SED_AMAN = re.compile(r"\s*(?:{s})(?:\s*;\s*(?:{s}))*\s*;?\s*".format(s=_SED_S_AMAN))
_SED_DALAM_TEKS = re.compile(r"(?<![\w./-])(g?sed(?:\s+-[Enr]+)*\s+)'([^'\n]*)'")
_SED_AWAL_SUB = re.compile(r"(?:.*(?:\$\(|<\(|`))?g?sed", re.DOTALL)


def _nama_di_pola(p: str) -> list[str]:
    """Pecahan pola regex untuk dicek terhadap NAMA berkas rahasia; kelas satu huruf dibuka dulu (`[.]en[v]` = `.env`)."""
    datar = re.sub(r"\[(\\?[^\]\[^\\])\]", r"\1", p)
    return [b for s in {p, datar} for b in re.split(r"[^\w.-]+", s) + re.split(r"[^\w.-]+", s.replace("\\", "")) if b]


def _skrip_sed_aman(s: str) -> bool:
    if not _SKRIP_SED_AMAN.fullmatch(s):
        return False
    return not any(DR.adalah_berkas_rahasia(b) for b in _nama_di_pola(s))


def buang_skrip_sed_aman(tok: list[str]) -> list[str]:
    """Kosongkan skrip sed berbentuk aman (lihat atas) yang berada DI DALAM substitusi; `sed` di posisi perintah
    (tok[0]) ditangani pisah_skrip seperti sebelumnya."""
    hasil = [_SED_DALAM_TEKS.sub(lambda m: m.group(1) + "''" if _skrip_sed_aman(m.group(2)) else m.group(0), t)
             if "sed" in t else t for t in tok]
    for i in range(1, len(hasil)):
        j = i - 1
        while j > 0 and re.fullmatch(r"-[Enr]+", hasil[j]):
            j -= 1
        # bentuk terpecah jalur lama: [.., `<(sed` | `$(sed` | (`|`, `sed`), <opsi>, <skrip>]
        if _skrip_sed_aman(hasil[i]) and _SED_AWAL_SUB.fullmatch(hasil[j]) and (
                hasil[j] not in ("sed", "gsed") or (j > 0 and hasil[j - 1] == "|")):
            hasil[i] = ""
    return hasil


# Pola (argumen pertama, literal string) pada pemanggilan re.<fungsi>( di kode Python adalah regex, bukan glob.
_POLA_RE_LITERAL = re.compile(
    r"\bre\.(?:sub|subn|match|fullmatch|search|findall|finditer|split|compile)\(\s*[rR]?"
    r"(\"(?:[^\"\\\n`]|\\[^\n`])*\"|'(?:[^'\\\n`]|\\[^\n`])*')")
_PYTHON_DAFTAR_ATAU_JALAN = re.compile(
    r"system|popen|subprocess|shell|exec|spawn|pty|getoutput|getattr|__import__|importlib|eval|vars|globals|locals|"
    r"__dict__|__builtins__|ctypes|attrgetter|methodcaller|glob|listdir|scandir|walk|iterdir|fnmatch", re.IGNORECASE)


# Kembaran tiap contoh nama rahasia di tools/daftar_rahasia.py: bentuk sama (panjang, titik, `_`, `-`, angka), kata biasa.
# Pola yang cocok dengan nama rahasia tetapi tidak dengan kembarannya berarti memilih rahasia itu.
_KEMBARAN = {
    ".env": ".tes", ".env.local": ".tes.siang", ".env.production": ".tes.matahariku", "id_rsa": "ab_tes",
    "id_ed25519": "ab_te36417", "server.pem": "sarana.tes", "server.key": "sarana.tes", "credentials.json": "matahariesa.json",
    "service-account.json": "mataris-harinya.json", ".npmrc": ".tesan", ".pypirc": ".tesani", "app.p12": "tas.t34",
    "app.pfx": "tas.tes", "app.jks": "tas.tes", "release.keystore": "katalog.matahari", ".netrc": ".tesan",
    ".git-credentials": ".tas-matahariesa", ".htpasswd": ".tesaniku", "kredensial.txt": "matahariku.txt"}
_EKSTENSI_UMUM = (".json", ".txt", ".yaml", ".yml", ".toml", ".md", ".csv", ".ini", ".cfg", ".conf", ".xml")


def kembaran(nama: str) -> str:
    """Kembaran contoh rahasia; untuk pola milik proyek dibuat otomatis: huruf dan angka diganti, bentuk tetap (1.7.0)."""
    if nama in _KEMBARAN:
        return _KEMBARAN[nama]
    ujung = next((e for e in _EKSTENSI_UMUM if nama.endswith(e)), "")
    hasil, n = "", 0
    for ch in nama[:len(nama) - len(ujung)]:
        if ch.isdigit():
            ch = str((int(ch) + 3) % 10)
        elif ch.isalpha():
            calon = "matahariku"[n % 10]
            ch, n = (calon if calon != ch else "e"), n + 1
        hasil += ch
    return hasil + ujung


def awalan_rahasia(kode: str) -> list[str]:
    """Contoh nama kunci ssh yang dipilih pola berawalan harfiah (`re.match('id_.*', nama)`) di kode yang membuka berkas dari
    variabel. Nama lain (`app`, `server`, `release`) kata umum di kode, jadi tidak dinilai. Hanya `match`/`fullmatch` atau pola berawalan `^`; pola untuk mencari teks tidak dinilai (1.7.0)."""
    if not re.search(r"\bopen\(\s*[A-Za-z_]|read_(?:text|bytes)", kode):
        return []
    # 1.7.1: bila semua berkas yang dibuka bernama tetap (`f = 'a.py'; open(f)`, `open(sys.argv[1])`), pola itu mencari di ISI
    # berkas, bukan memilih nama berkas. Nama tetapnya sendiri tetap diperiksa di tempat lain. Bentuk aman UTUH: nama itu
    # argumen pertama seutuhnya (bukan `open(d + n)`), tanpa cara membuka lain, dan hanya modul yang tidak membuka berkas.
    # Nama itu juga tidak boleh menjadi bahan yang dicocokkan, variabel perulangan/fungsi, atau diisi ulang.
    dibuka = re.findall(r"(?<![\w.])open\(\s*([A-Za-z_]\w*|sys\.argv\[\d+\])\s*[,)]", kode)
    tanpa_buka = re.sub(r"\bopen\(\s*(?:\w+|sys\.argv\[\d+\])\s*(?=[,)])", "open(", kode)
    impor = re.findall(r"(?m)(?:^|;)\s*(?:from\s+(\w+)\s+import\b|import\s+([\w, ]+))", kode)
    if len(dibuka) == len(re.findall(r"\bopen\b", kode)) and len(impor) == len(re.findall(r"\bimport\b", kode)) \
            and all(n.split()[0] in ("re", "sys", "json", "collections", "itertools", "datetime", "csv")
                    for a, b in impor for n in (a or b).split(",") if n.strip()) \
            and not _PYTHON_DAFTAR_ATAU_JALAN.search(kode) and "modules" not in kode \
            and not re.search(r"sys\.argv(?:\[[^\]\n]*\])?\s*(?:[-+*]?=(?!=)|\.)", kode) \
            and not ("argv" in tanpa_buka and any(n.startswith("sys.") for n in dibuka)) and not any(  # argumen itu juga dipakai di luar `open`
                re.search(rf"(?:\b(?:for|def|lambda|as|del|global)\b[^\n:]*|\.(?:match|fullmatch|search|find\w+|split|subn?)\([^\n]*)(?<!\w){re.escape(n)}(?!\w)",
                          tanpa_buka) for n in dibuka) and all(
            re.fullmatch(r"sys\.argv\[\d+\]", n) or (
                len(re.findall(rf"\b{re.escape(n)}\b(?=\s*(?:=(?!=)|:=|,[^()\n]*=(?!=)|[-+*/|]=|\bin\b))", tanpa_buka)) == 1
                and re.search(rf"(?m)^\s*{re.escape(n)}\s*=\s*[rR]?(['\"])[^'\"\n]*\1\s*(?:$|[;#])", kode)) for n in dibuka):
        return []
    hasil = []
    for m in _POLA_RE_LITERAL.finditer(kode):
        p = m.group(1)[1:-1]
        awal = re.match(r"\^?((?:\\[.-]|[\w-]){3,})\.[*+]", p)
        if awal and (p[0] == "^" or re.match(r"re\.(?:full)?match\(", m.group(0))):
            hasil += [r for r in DR._CONTOH_NAMA_RAHASIA
                      if r.startswith("id_") and r.startswith(awal.group(1).replace("\\", "").lower())]
        # `re.match(r'\..*', f)` lalu `open(f)`: hanya nama yang diawali titik (1.7.2). Yang dicocokkan harus nama yang dibuka itu juga.
        titik = re.fullmatch(r"\^?\\\.([a-z]{0,3})(?:\.[*+]\??)?\$?", p)
        nama = re.match(r"\s*,\s*([A-Za-z_]\w*)", kode[m.end():m.end() + 80])
        if titik and nama and (p[0] == "^" or re.match(r"re\.(?:full)?match\(", m.group(0))) and re.search(
                rf"\b(?:open|Path|join|read_text)\([^()\n]{{0,80}}\b{nama.group(1)}\b", kode):
            hasil += [r for r in DR._CONTOH_NAMA_RAHASIA if r.startswith((".env", ".npmrc", ".netrc", ".pypirc", ".htpasswd"))
                      and r.startswith("." + titik.group(1))][:1]
    return hasil


def pola_memilih_rahasia(kode: str) -> bool:
    """True bila sebuah teks di kode Python ini, dibaca sebagai regex, cocok dengan nama berkas rahasia tetapi tidak dengan
    kembarannya (_KEMBARAN), atau hanya cocok dengan nama yang diawali titik: `.*nv$` memilih `.env`; `.*` dan `## (.*)` tidak
    memilih apa pun (celah 1.5.1, laporan Pochi 22 Des 2026).
    Hanya untuk teks yang juga terbaca sebagai glob rahasia, seperti 1.5.0. Kode yang tidak terurai = True.
    Batas: pemilihan tanpa pola (`endswith`, daftar nama) tidak terlihat pagar teks (19C butir 9)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            teks = {n.value.decode("latin-1") if isinstance(n.value, bytes) else n.value for n in ast.walk(ast.parse(kode))
                    if isinstance(n, ast.Constant) and isinstance(n.value, (str, bytes))}
        except (SyntaxError, ValueError, RecursionError, MemoryError):
            return True
        for t in teks:
            bagian = {c for b in re.split(r"[\s;|&<>()=,'\"`]+", t.replace("$", "")) for c in (b, b.rsplit(":", 1)[-1]) if c}
            if not any(DR.adalah_berkas_rahasia(b) or DR.glob_menyasar_rahasia(b) for b in bagian):
                continue
            # 1.7.0: pola ber-folder (`docs/.*nv$`) dinilai juga dari bagian sesudah `/` terakhir, karena nama foldernya
            # tidak ada di contoh. Kurung yang terpotong dibuang.
            ujung = t.rsplit("/", 1)[-1]
            if ujung.count(")") > ujung.count("("):
                ujung = ujung.replace("(", "").replace(")", "")
            for isi, bendera in [(x, b) for x in dict.fromkeys((t, ujung)) if x for b in (0, re.IGNORECASE)]:
                try:
                    pola = re.compile(isi, bendera)
                except (re.error, OverflowError, RecursionError):
                    continue
                for awal in ("", "./", "a/"):  # daftar berkas bisa berisi nama saja atau jalur
                    cocok = [r for r in DR._CONTOH_NAMA_RAHASIA if pola.match(awal + r)]
                    if any(not pola.match(awal + kembaran(r)) for r in cocok):
                        return True
                    if any(r[0] == "." and not pola.match(f"{awal}catatan{kembaran(r)}") for r in cocok):
                        return True  # hanya nama yang diawali titik
    return False


def pisah_pola_re(kode: str) -> tuple[str, list[str]]:
    """Bentuk aman UTUH (sesudah 1.5.0, B3/B4): kode Python ASCII tanpa substitusi shell, tanpa pendaftar berkas,
    tanpa pelaksana perintah, dan tanpa pola yang memilih berkas rahasia. Hasil: (kode dengan pola re dikosongkan, daftar
    pola). Pola tetap diperiksa terhadap NAMA berkas rahasia oleh pemanggil; selain bentuk ini kode dikembalikan apa adanya."""
    awal = awalan_rahasia(kode)
    if awal:
        return kode, awal
    if "$(" in kode or "${" in kode or "`" in kode or not kode.isascii() or _PYTHON_DAFTAR_ATAU_JALAN.search(kode) \
            or not _POLA_RE_LITERAL.search(kode) or pola_memilih_rahasia(kode):
        return kode, []
    pola: list[str] = []

    def ganti(m):
        pola.append(m.group(1)[1:-1])
        return m.group(0)[:m.start(1) - m.start(0)] + "''"
    return _POLA_RE_LITERAL.sub(ganti, kode), pola


_OPERATOR_POLA_PS = re.compile(r"-[ci]?(?:not)?match|-[ci]?(?:replace|split)", re.IGNORECASE)
_AWAL_POLA_PS = ("?", "%", "where", "where-object", "foreach", "foreach-object")


def _tanpa_pola_ps(tok: list[str]) -> list[str]:
    """`$_.Path -match 'uji.*'`, `$s -replace '(.*)$','x'`: `.*` di operand pola PowerShell adalah regex, bukan glob berkas (1.7.2).
    Hanya di ekspresi (`$x ..`, `Where-Object {..}`), dan pola yang memilih nama rahasia (`.*nv$`) tetap dinilai."""
    awal = os.path.basename(tok[0]).lower().partition("{")[0]
    ps, dinamis = ALAT["nama"] == "PowerShell", VARIAN["dinamis"]  # varian dinamis: `$_` sudah diganti; bentuk aslinya dinilai sendiri
    if not (awal in _AWAL_POLA_PS or (ps and (dinamis or tok[0][:1] in ("$", "(", "["))) or re.match(
            r"[*_]?\.\w" if dinamis else r"\$_\.\w", tok[0])):
        return tok
    hasil = list(tok)
    for j in range(1, len(tok) - 1):
        if not _OPERATOR_POLA_PS.fullmatch(tok[j]) or not (dinamis or re.match(r"[({]*\\?[\$\[]", tok[j - 1])):
            continue
        calon = {c for t in (tok[j + 1], tok[j + 1].partition(",")[0]) for c in (t, t.rstrip(")}"), t.rstrip("}"), re.sub(r"\)\}*$", "", t)) if c}
        terurai = []
        for c in calon:
            try:
                re.compile(c)
                terurai.append(c)
            except (re.error, OverflowError, RecursionError):
                pass
        if terurai and not any(pola_memilih_rahasia(repr(p)) for c in terurai for p in (c, f".*(?:{c})")):
            hasil[j + 1] = re.sub(r"(?<!\\)\.[*+]\??", "x", tok[j + 1])
    return hasil


_NAMA_BIASA = ("a.txt", "README.md", "environment.md", "env.ts", "data.json", "kunci.md", "src",
                # kata sehari-hari yang juga ada di contoh nama rahasia (`app.p12`, `server.pem`, `service-account.json`, `release.keystore`)
                "app.tsx", "server.ts", "service-worker.js", "user.service.ts", "release-notes.md", "store.ts", "account.ts", "keyboard.ts")
_PEMBACA_PS = re.compile(r"[|{(]\s*(?:gc|cat|type|get-content|select-string|sls|copy-item|cp|cpi|copy|import-csv|\[(?:system\.)?io\.file\])(?![\w-])", re.I)


def cek_pola_nama_ps(cmd: str):
    r"""`Get-ChildItem -Force | ? { $_.Name -match '^\..*' } | Get-Content`: pola yang cocok dengan nama rahasia tetapi tidak dengan nama
    biasa, lalu berkasnya dibuka di pernyataan yang sama (1.7.2)."""
    if DR is None or "match" not in cmd.lower() or not _PEMBACA_PS.search(cmd):
        return
    for m in re.finditer(r"\$_\.(?:Name|FullName)\s+-[ci]?match\s+(?:'([^'\n]{1,200})'|\"([^\"$`\n]{1,200})\")", cmd, re.I):
        try:
            pola = re.compile(m.group(1) or m.group(2), re.I)
        except (re.error, OverflowError, RecursionError):
            continue
        teks = m.group(1) or m.group(2)
        # Kata polos (`local`, `production|staging`) mencari kode; yang tetap dinilai hanya kata yang memang nama berkas rahasia
        if re.fullmatch(r"[\w|]+", teks) and not re.search(
                r"id_|rsa|ed25519|p12|p8|pfx|jks|pem|keystore|mobileprovision|credential|kredensial|secret|passwd|netrc|npmrc|pypirc", teks, re.I):
            continue
        if any(map(pola.search, _NAMA_BIASA)) or not any(map(pola.search, DR._CONTOH_NAMA_RAHASIA)):
            continue
        dalam, akhir = 1, len(cmd)  # di dalam `? {`; pernyataan berakhir di `;`/baris baru di luar blok itu
        for t in re.finditer(r"[{};\n]", cmd[m.end():]):
            dalam += {"{": 1, "}": -1}.get(t.group(0), 0)
            if t.group(0) in ";\n" and dalam <= 0 and not cmd[m.end():m.end() + t.start()].rstrip().endswith("|"):
                akhir = m.end() + t.start()
                break
        if _PEMBACA_PS.search(cmd, m.end(), akhir):
            tolak(f"Pola nama `{m.group(1) or m.group(2)}` memilih berkas rahasia lalu isinya dibuka (AGENTS.md 19C). "
                  "Boleh: sebut nama berkas biasa yang dituju, atau pola yang tidak mengenai berkas rahasia (mis. `\\.ts$`).")


_PROP_KEY = r"(\$\w+(?:\.\w+|\[\d+\])*)\.Key"
_KEY_PS = re.compile(r"'[^']*'|\"(?:[^\"`]|`.)*\"|(?<![^\s;|({])(?<!`.)" + _PROP_KEY + r"(?=[\s;|)},]|\.\w+\(|$)|`.", re.IGNORECASE | re.DOTALL)
_KEY_DI_TEKS = re.compile(r"\$\(\s*" + _PROP_KEY + r"\s*\)", re.IGNORECASE)
# Teks yang bisa dijalankan shell lain (di sana `$n.key` nama berkas) atau kutipnya tidak pasti: tidak ada yang dikecualikan
_KEY_RAGU = re.compile(r"@['\"]|[\u2018-\u201e]|<#|#[^\n#]*['\"]|\"[^\"]*\$\([^)\"]*\"|--%|&\s*[$(\"']|-c\w*\s*\{|"
                       r"\b(?:bash|sh|zsh|dash|ksh|fish|busybox|wsl|cmd|pwsh|powershell|ssh|docker|podman|kubectl|(?<!\$)env|eval|iex|"
                       r"invoke-(?:expression|command)|start-process|scriptblock)\b|"
                       # blok `{ }` sebagai argumen program luar diteruskan sebagai teks mentah; hanya blok cmdlet ini yang dikecualikan
                       r"(?<![\w.$-])(?!(?:(?:foreach|where|sort|select|group|measure)(?:-object)?|else|try|finally|do)\s*\{)\w[\w.-]*\s*\{",
                       re.IGNORECASE)


def _tanpa_properti_key(cmd: str) -> str:
    """PowerShell: `$_.Key` yang berdiri sendiri dan `$($_.Key)` = properti hashtable, bukan berkas `*.key`. `"$_.key"`, `$dir/$_.key`, dan
    `--key=$n.key` memang nama berkas, jadi tidak disentuh. Hanya untuk perintah tingkat atas alat PowerShell (1.7.3)."""
    if ".key" not in cmd.lower() or _KEY_RAGU.search(cmd):
        return cmd
    return _KEY_PS.sub(lambda m: f"{m.group(1)}.Isian" if m.group(1) else _KEY_DI_TEKS.sub(r"$(\1.Isian)", m.group(0))
                       if m.group(0)[0] == '"' else m.group(0), cmd)


def _nilai_rahasia(potongan: list[str]) -> list[str]:
    hasil = []
    for p in potongan:
        for b in PEMISAH_NILAI.split(p):
            b = b.lstrip("-")  # `${Y:-.env}`
            if b and (DR.adalah_berkas_rahasia(b) or DR.glob_menyasar_rahasia(b)):
                hasil.append(b)
    return hasil


def cek_penugasan_rahasia(tok: list[str]):
    """Nilai yang disimpan ke variabel di POSISI PERINTAH (`X=.env`, `X=.*`, `X=$(echo .*)`, `F=(.*)`, `X=${Y:-.env}`,
    `export/declare/local/readonly/typeset X=...`, `printf -v X .env`, PowerShell `$x = '.env'`) diperiksa saat
    penugasan, karena pemakaian `$X` sesudahnya tidak terhubung ke nilainya (uji bundle 1.4.0, celah sejak 1.3.4).
    Teks di dalam argumen berkutip (pola grep, pesan commit) bukan penugasan dan tidak diperiksa di sini."""
    if not DR or not tok:
        return
    tok = _tanpa_pola_ps(buang_skrip_sed_aman(tok))
    nilai: list[str] = []

    def ambil(i_tok: int, sisa: str) -> None:
        # Nilai berkurung (`(.env .env.local)`, `$(echo .*)`) terpecah menjadi beberapa token: ambil sisanya juga.
        nilai.append(sisa)
        if sisa.count("(") > sisa.count(")"):
            nilai.extend(tok[i_tok + 1:])

    i = 0
    while i < len(tok) and NAMA_VAR.fullmatch(tok[i]):  # `X=1 Y=2 perintah`
        ambil(i, NAMA_VAR.fullmatch(tok[i]).group(2))
        i += 1
    kepala = os.path.basename(tok[i]).lower() if i < len(tok) else ""
    if kepala in ("export", "declare", "typeset", "local", "readonly"):
        for k in range(i + 1, len(tok)):
            m = NAMA_VAR.fullmatch(tok[k])
            if m:
                ambil(k, m.group(2))
    elif kepala == "printf" and "-v" in tok[i:]:
        k = tok.index("-v", i)
        nilai.extend(tok[k + 2:])
    elif i == 0 and re.fullmatch(r"(?:\[[\w.]+\])?\$[\w:]+", tok[0]) and len(tok) > 2 and tok[1] in ("=", "+="):
        nilai.extend(tok[2:])  # PowerShell `$x = '.env'`, `[string]$x = ...`
    elif i == 0 and (m := re.fullmatch(r"(?:\[[\w.]+\])?\$[\w:]+\+?=(.+)", tok[0])):
        nilai.append(m.group(1))  # PowerShell `$x='.env'`
        nilai.extend(tok[1:])
    disebut = _nilai_rahasia(nilai)
    if disebut:
        tolak(f"Variabel diisi nama/pola berkas rahasia ({', '.join(sorted(set(disebut)))}); pemakaiannya sesudah "
              "itu tidak bisa diperiksa pagar (AGENTS.md 19C). " + SARAN_SEBUT)


def cek_pipa_ke_pelaksana(cmd: str):
    """`echo .env | xargs cat`, `'.env' | ForEach-Object { Get-Content $_ }`: nama rahasia di sisi kiri pipa yang
    sisi kanannya MENJALANKAN perintah atas masukannya (uji bundle 1.4.0 putaran 4)."""
    if not DR:
        return
    m = re.search(r"\|\s*(?:xargs|parallel|foreach-object|foreach|%|while\s+read)\b|\|\s*%\s*\{", cmd, re.IGNORECASE)
    if m:
        disebut = _nilai_rahasia([cmd[:m.start()]])
        if disebut:
            tolak(f"Nama/pola berkas rahasia ({', '.join(sorted(set(disebut)))}) dialirkan lewat pipa ke perintah yang "
                  "menjalankan sesuatu atas masukannya (xargs, ForEach-Object, while read). Dilarang (AGENTS.md 19C). " + SARAN_SEBUT)


_POLA_UNDUH = re.compile(r"(curl|wget|iwr|invoke-webrequest|irm|invoke-restmethod)\b")
_POLA_PIPA_TUNGGAL = re.compile(r"(?<!\|)\|(?!\|)")  # `||` adalah OR logika, bukan pipa (review 1.4.2 putaran 4)
# Sisi kanan satu pipa: pembungkus (dengan opsi/angka), lalu interpreter, boleh berjalur, berkutip, atau .exe.
# Setiap bagian dibatasi `[^\s|]` sehingga tidak melintasi pipa lain (waktu linear; review 1.4.2 putaran 4: ReDoS).
_POLA_SISI_KANAN = re.compile(
    r"\|&?\s*((?:(?:sudo|doas|env|command|exec|nohup|time|nice|stdbuf|timeout|xargs|ionice|setsid|busybox"
    r"|[a-z_][a-z0-9_]*=[^\s|]*)(?:\.exe)?\s+(?:(?:-[^\s|]+|\d[^\s|]*)\s+)*)*)"
    r"(?:\"[^\"|\n]*[/\\]|'[^'|\n]*[/\\]|[\"']|[^\s|\"']*[/\\])?"
    r"(bash|sh|zsh|dash|ksh|fish|python3?|py|node|pwsh|powershell|iex)(?:\.exe)?[\"']?(?![a-z0-9_])(.*)")


def cari_pipa_unduhan(low: str) -> list:
    """Pipa tunggal mana pun SESUDAH kata unduhan pertama yang sisi kanannya interpreter (review 1.4.2 putaran 3-4).
    Grup: 1 pembungkus, 2 interpreter, 3 sisa teks. Pipa kedua dan seterusnya hanya ikut bila barisnya sendiri memuat
    unduhan atau diawali penutup blok (`} | python`, `done | bash`), supaya pipa lain di skrip tidak ikut ditolak
    (review 1.6.0: pipa pertama yang hanya membaca data dulu menutupi pipa berikutnya)."""
    m_u = _POLA_UNDUH.search(low)
    if not m_u:
        return []
    # Baris bersambung (`\` atau `|` di ujung baris) dihitung satu baris; panjang teks tetap
    gab = re.sub(r"\\\n|\|&?[ \t]*\n", lambda x: x[0].replace("\n", " "), low)
    hasil, awal_baris, ikut_mulai = [], -1, 0
    for m_p in _POLA_PIPA_TUNGGAL.finditer(low, m_u.end()):
        m = _POLA_SISI_KANAN.match(low, m_p.start())
        if not m:
            continue
        if hasil:
            awal = gab.rfind("\n", 0, m_p.start()) + 1
            if awal != awal_baris:  # sekali per baris: waktu tetap linear walau pipanya banyak
                awal_baris = awal
                tutup = re.compile(r"\s*(?:[})]|(?:done|fi|esac)\b)").match(gab, awal)
                ujung = gab.find("\n", m_p.start())
                unduh = _POLA_UNDUH.search(gab, awal, ujung if ujung >= 0 else len(gab))
                ikut_mulai = awal if tutup else unduh.end() if unduh else len(gab)
            if m_p.start() < ikut_mulai:
                continue
        hasil.append(m)
    return hasil


# `curl .. | python -c "<kode tetap>"`: kodenya hanya membaca stdin (1.7.2, tiga laporan). Modul yang boleh diimpor didaftar; kata
# yang bisa menjalankan teks menggugurkannya. Sesudah kutip penutup hanya boleh pipa ke penyaring teks, lalu akhir perintah.
_IMPOR_BACA = {"json", "sys", "re", "collections", "datetime", "itertools", "html", "textwrap", "csv", "math", "time", "statistics"}
_PY_MENJALANKAN = re.compile(r"\b(?:exec\w*|eval|(?<!re\.)compile|system|popen|spawn\w*|getattr|setattr|vars|globals|locals|builtins|modules|"
                             r"breakpoint\w*|open)\b(?!['\"])|__|\\x|\\u|\\N\{", re.IGNORECASE)
_JS_MENJALANKAN = re.compile(r"\beval\b|\bFunction\b|\bimport\b|constructor|prototype|child_process|mainModule|\bmodule\b|global|\bthis\b|exec|spawn|"
                             r"\bfetch\b|__|\]\s*\(|\\x|\\u|process(?!\.(?:stdin|stdout|exit)\b)|"
                             r"require(?!\((['\"])(?:node:)?fs\1\)\.readFileSync\((?:0|(['\"])/dev/stdin\2)\s*[,)])")
_EKOR_BACA = re.compile(r"(?:[ \t]*2>[ \t]*(?:&1|/dev/null|\$null))?(?:[ \t]*\|[ \t]*(?:(?:head|tail|wc|grep|cut|tr|column|jq)\b[^\n;|&<>()`$]*|"
                        # `sort -o berkas` dan `uniq masuk keluar` menulis berkas (uji cabang Pochi)
                        r"sort\b(?![^\n;|&]*[ \t]['\"]?-(?:[A-Za-z]*o|-o))[^\n;|&<>()`$]*|uniq(?:[ \t]+-[\w-]+)*))*"
                        r"[ \t]*(?:$|[;\n]|&&|\|\|)")


def _kode_tetap_membaca(alat: str, sisa: str) -> bool:
    if alat not in ("python", "python3", "py", "node"):  # `| bash -c "sh"`: teksnya milik shell, unduhannya bisa dijalankan
        return False
    if ALAT["nama"] == "PowerShell":
        m = re.match(r"((?:\s+-[IBEsSuOqb]+)*)\s+(-c|-e|-p|-pe)\s+(?:\"([^\"`$\\]*)\"|'([^'\"]*)')", sisa)
    else:
        m = re.match(r"((?:\s+-[IBEsSuOqb]+)*)\s+(-c|-e|-p|-pe)\s+(?:\"((?:[^\"\\`$]|\\[^\n`$])*)\"|'([^']*)')", sisa)
    # `{ curl .. | python -c "..."; } | sh`: keluaran blok dialirkan lagi
    if not m or not _EKOR_BACA.match(sisa, m.end()) or re.search(r"(?:[})]|\b(?:done|fi|esac)\b)[^;\n]{0,80}(?:\||>)", sisa[m.end():]):
        return False
    kode = m.group(4) if m.group(3) is None else m.group(3).replace('\\"', '"')
    if alat == "node":
        return m.group(2) != "-c" and not m.group(1) and not _JS_MENJALANKAN.search(kode)
    impor = re.findall(r"(?:^|[;\n:])\s*(?:from\s+(\w+)\s+import\b|import\s+([\w, ]+))", kode)
    return (m.group(2) == "-c" and kode.isascii() and not _PY_MENJALANKAN.search(kode)
            and len(impor) == len(re.findall(r"\bimport\b", kode))
            and all(n.split()[:1] and n.split()[0] in _IMPOR_BACA for a, b in impor for n in (a or b).split(",")))


def _hanya_mencari(cmd: str) -> bool:
    """Satu pencarian teks yang hasilnya hanya ke layar: `grep`/`git grep`/`rg`, boleh diikuti head, tail, wc, cat, atau grep (1.11.0, laporan
    Databeat). Opsi yang menjalankan program (`rg --pre`, `git grep -O`), variabel, pengalihan, dan perintah kedua = bukan."""
    if ALAT["nama"] != "Bash" or re.search(r"[`\n\r]|\$[\w{('\"]", cmd) or re.search(
            r"(?:^|\s)(?:--pre(?![-\w])|--hostname-bin|--op|-\w*O)", re.sub(r"[\"'\\]", "", cmd)):
        return False
    polos = re.sub(r"\s2>\s*(?:/dev/null|&1)(?=\s|$)", "", tanpa_kutip(cmd, True))
    return not re.search(r"[;&<>()]", polos) and bool(re.fullmatch(
        r"\s*(?:git\s+(?:--no-pager\s+)?grep|[ef]?grep|rg)\s[^|]*(?:\|\s*(?:head|tail|wc|cat|[ef]?grep)\b[^|]*)*", polos))


def cek_teks_mentah(cmd: str):
    low = cmd.lower()
    semua_pipa = cari_pipa_unduhan(low)
    if not semua_pipa:
        # Unduhan ke shell yang namanya disamarkan kutip/escape (`| b\ash`, `| ba''sh`, `| "bash"`): DITOLAK seperti
        # bentuk polosnya (korpus review R4; sebelumnya hanya DITANYA lewat aturan pipa teks)
        m_samar = cari_pipa_unduhan(re.sub(r"[\"'\\]", "", low))
        if m_samar and m_samar[0].group(2) in ("bash", "sh", "zsh", "dash", "ksh", "fish", "pwsh", "powershell", "iex"):
            tolak("Mengunduh lalu langsung menjalankan skrip (pipe-to-shell, nama shell disamarkan) dilarang "
                  "(HANDOVER_PROTOCOL 4.4, AGENTS.md 14B). " + SARAN_UNDUH)
    for m_pipa in semua_pipa:
        sisa = m_pipa.group(3)
        # Data JSON dari API dibaca Python, bukan dieksekusi (laporan Pochi, 25 Nov 2026): `| python -m json.tool`
        # dan `| python -c '<kode literal>'` (stdin = data) diloloskan; kode -c yang memuat ekspansi tetap ditolak.
        # Isi kode tidak boleh melintasi `|`/`&` (review 1.4.2 putaran 4: `| python -c '..' | sh` bukan baca data).
        def kode_data(pola_c: str) -> bool:
            return bool(re.match(pola_c, sisa) and not re.search(r"\$\(|`|\$\{?\w", sisa)
                        and not re.search(r"\b(exec|eval|compile|__import__|subprocess|system|popen|runpy|importlib|"
                                          r"open|write|marshal|pickle|ctypes|code|breakpoint|pdb|timeit|cprofile|getattr|__builtins__|"
                                          r"yaml\.(?:unsafe_|full_)?load(?:_all)?(?![^)]*safeloader))\b", sisa)
                        and "pythoninspect" not in low)  # membaca stdin sebagai kode (1.7.3, laporan Spectrack C12)
        python = m_pipa.group(2) in ("python", "python3", "py")
        # Penutup perulangan/percabangan sesudahnya (`; done`, `; fi`) tetap baca data (uji cabang Pochi 1.5.1)
        akhir = r"(?:\s*;\s*(?:done|fi)\b)*\s*$"
        baca_data = python and (re.match(r"\s+-m\s+json\.tool\b[^|;&]*" + akhir, sisa)
                                or kode_data(r"\s+-c\s+(['\"])[^|&\n]*\1" + akhir))
        # Bendera dicek pada teks ASLI (bukan huruf kecil): `-I` (isolasi) aman, `-i` (interaktif) membaca stdin unduhan
        # sebagai kode Python sesudah -c selesai, jadi tidak pernah dikecualikan.
        sisa_asli = cmd[m_pipa.start(3):m_pipa.end(3)] if len(cmd) == len(low) else ""
        baca_data = baca_data or (len(cmd) == len(low) and not m_pipa.group(1).strip()
                                  # di dalam `$(..)`/`<(..)`/backtick keluarannya bisa dijalankan perintah luarnya
                                  and cmd.count("(", 0, m_pipa.start()) <= cmd.count(")", 0, m_pipa.start())
                                  and not cmd.count("`", 0, m_pipa.start()) % 2
                                  and _kode_tetap_membaca(m_pipa.group(2), cmd[m_pipa.start(3):]))
        if not baca_data and python and kode_data(r"(\s+-[a-z]+)+\s+-c\s+(['\"])[^|&\n]*\2" + akhir) and \
                re.match(r"(\s+-[IBEsSuOqb]+)+\s+-c\s", sisa_asli):
            # 1.4.2 (P5): `| python -I -c '<kode>'` - bendera interpreter sebelum -c: tanya, tidak ditolak.
            # Ditampung, bukan raise: pemeriksaan teks di bawah tetap berjalan (deny tetap menang).
            KUMPULAN.append(Keputusan("ask", "Data unduhan dialirkan ke `python <bendera> -c '<kode>'`. Pastikan kodenya "
                                             "hanya MEMBACA data stdin (mis. json.load), bukan menjalankannya."))
        elif not baca_data:
            tolak("Mengunduh lalu langsung menjalankan skrip (pipe-to-shell) dilarang (HANDOVER_PROTOCOL 4.4, AGENTS.md "
                  "14B). " + SARAN_UNDUH)
    if re.search(r"\biex\s*\(\s*(irm|iwr|invoke-restmethod|invoke-webrequest|\(new-object)", low):
        tolak("`iex (irm ...)` = pipe-to-shell versi PowerShell; dilarang. Boleh: simpan ke berkas di `logs/` (`irm ... -OutFile`) lalu baca isinya.")
    if re.search(r"base64\s+(-d|--decode)[^|]*\|\s*(bash|sh|zsh|python3?|node)", low):
        tolak("Menjalankan muatan base64 terdekode dilarang (mengakali pagar, HANDOVER_PROTOCOL 4.4).")
    if re.search(r"core\.hookspath['\"]?\s+(?:['\"]|\S{0,40}\\)\S{0,40}>", low):  # `'2>&1'` berkutip = nilai, bukan ekor perintah (1.7.3)
        tolak("Mengubah/menghapus core.hooksPath selain ke `tools/git-hooks` mematikan git hook (AGENTS.md 34; HANDOVER_PROTOCOL 4.4).")
    if ("--dangerously-skip-permissions" in low or "bypasspermissions" in low) and not _hanya_mencari(cmd):
        tolak("Mode tanpa izin hanya di kontainer sekali pakai atas ACC User (Playbook AK.5, AC).")
    # Pesan commit `-m "..."` tanpa `$`/backtick adalah teks, bukan penyetelan (review R2: positif palsu)
    # Teks yang dialirkan ke shell tanpa skrip (`echo 'rm X' | bash`, `rev <<EOF | sh`): isinya tidak bisa
    # diperiksa pasti (review R3 S1) = TANYA. Pipa unduhan ke shell tetap DITOLAK di atas.
    # Isi pesan commit/PR yang sah (`-m "docs: pakai | bash"`) disamarkan dulu supaya tidak dibaca pipa (review R5)
    wil = [(w.start(), w.end()) for w in _POLA_WILAYAH_KUTIP.finditer(low)]
    kg = {(x, y) for x, y in wil if low[x] == '"'}
    low_a = low
    for m in _POLA_PESAN_COMMIT.finditer(low):
        if (m.start(1) - 1, m.end(1) + 1) in kg and not any(x <= m.start() < y for x, y in wil) \
                and not re.search(r"[$`]", m.group(1)):
            low_a = low_a[:m.start(1)] + "x" * len(m.group(1)) + low_a[m.end(1):]
    low_p = re.sub(r"[\"'\\]", "", low_a)  # `| "bash"`, `| b\ash` (review R4)
    # Here-string ke shell/interpreter (`bash <<< 'rm X'`, `command bash <<<..`): kode dari stdin (review keamanan R5)
    if re.search(r"(?:^|[;&|({\n]|\$\()\s*" + _AWALAN_JALAN + r"(?:\S*/)?(bash|sh|zsh|dash|ksh|mksh|fish|pwsh|powershell|"
                 r"python[0-9.]*|py|node|ruby|perl|php)(\.exe)?(\s+-[^\s;&|)}<]*){0,8}\s*<<<", low_p):
        KUMPULAN.append(Keputusan("ask", "Here-string `<<<` ke shell/interpreter menjalankan teksnya sebagai kode yang "
                                         "tidak diperiksa pasti oleh pagar. Jalankan perintahnya langsung."))
    if re.search(r"\|&?\s*[({]?\s*" + _AWALAN_JALAN + r"(?:\S*/)?(bash|sh|zsh|dash|ksh|mksh|fish|pwsh|powershell|cmd)"
                 r"(\.exe)?((\s+-[^\s;&|)}]*){0,8}|\s+/c\s*-)\s*($|[;&|)}\n])", low_p) \
            or re.search(r"\|&?\s*[({]?\s*(source|\.)\s+(/dev/stdin|/dev/fd/0|/proc/self/fd/0|-)\s*($|[;&|)}\n])", low_p) \
            or re.search(r"\|&?\s*[({]?\s*" + _AWALAN_JALAN + r"(?:\S*/)?(bash|sh|zsh|dash|ksh|mksh|fish)(\.exe)?"
                         r"(\s+-[^\s;&|)}]*){0,8}\s+(/dev/stdin|/dev/fd/0|/proc/self/fd/0)\b", low_p) \
            or re.search(r"\|&?\s*[({]?\s*" + _AWALAN_JALAN + r"(?:\S*/)?(bash|sh|zsh|dash|ksh|mksh|fish)(\.exe)?"
                         r"(\s+-[^\s;&|)}]*){0,8}\s+-[a-z]*s[a-z]*(\s|$)", low_p) \
            or re.search(r"(?:^|[\s;&|(])(bash|sh|zsh|dash|ksh|mksh|fish|source|\.)(\.exe)?\s+(<\s*)?<\(", low_p) \
            or re.search(r"\bxargs\b[^;&|\n]*\b(bash|sh|zsh|dash)(\.exe)?\s+-[a-z]*c[a-z]*\s*($|[;&|)\n])", low_p):
        # `| bash /dev/stdin`, `| sh -s -- a`, `bash <(..)`, `bash < <(..)`, `xargs -0 bash -c` (review keamanan R4 T4)
        KUMPULAN.append(Keputusan("ask", "Teks dialirkan ke shell lewat pipa; isinya tidak bisa diperiksa pasti oleh "
                                         "pagar. Jalankan perintahnya langsung (HANDOVER_PROTOCOL 4.4)."))
    # awk `system(..)`/pipa perintah, sed perintah `e` atau skrip dari stdin menjalankan shell (review R3 T7)
    # (dipersempit review R4: `awk -F"|"`, `sed 's/e /x/'` bukan eksekusi)
    # awk: skrip boleh memuat `;` (`BEGIN{x=1; system(..)}`, `cmd | getline`; review keamanan R4 S1)
    if re.search(r"\b[gnm]?awk\b[^\n]{0,2000}?(system\s*\(|print[^;}]*\|\s*\"|\|\s*getline|-f\s*(-|/dev/))", low) or \
            re.search(r"\bsed\b[^|;&\n]{0,400}?(-f\s*(-|/dev/)|['\"]\s*(\d+|\$)?\s*e(\s|;|['\"]|$)|[;{]\s*(\d+|\$)?\s*e(\s|;|$))",
                      low) or \
            re.search(r"\bflock\b[^;&|\n]*\s(-c|--command)(\s|=)", low):  # `flock F -c 'cmd'` (review R4)
        KUMPULAN.append(Keputusan("ask", "awk `system()`/pipa atau sed perintah `e` menjalankan perintah shell yang "
                                         "tidak diperiksa pagar; pastikan isinya (HANDOVER_PROTOCOL 4.4)."))
    # Hanya bila `"..."` itu benar kutip ganda MENURUT SHELL dan `git` di luar kutip (review R3: `-m ' -m "'; X=..`)
    # (low_a disusun di atas, sebelum cek pipa)
    low_a = re.sub(r"''|\"\"|\\(?=[a-z_])", "", low_a)  # `ANTHROPIC_BA''SE_URL`, `ANTHROPIC_\BASE_URL` (review R2 S4)
    if re.search(r"anthropic_\w*base_url[\"']?\s*\+?=", low_a) \
            or re.search(r"\b(read|mapfile|readarray|printf\s+-v|declare|typeset|local|export|getopts)\b[^;&|\n]*?"
                         r"(?<![$\w{])anthropic_\w*base_url\b", low_a) \
            or re.search(r"\b(setx|set|set-item|si|new-item|ni)\s+[\"']?(env:[\\/]?)?anthropic_\w*base_url", low_a) \
            or re.search(r"setenvironmentvariable\s*\(\s*[\"']anthropic_\w*base_url", low_a):
        # ditampung, bukan dilempar: perintah yang sama tetap diperiksa pemeriksa TOLAK sesudahnya
        KUMPULAN.append(Keputusan("ask", "Mengalihkan alamat API model (ANTHROPIC_*BASE_URL) ke proxy/gateway "
                                         "butuh ACC User (modul keamanan-agent-dan-konteks 47 C butir 7)."))
    nama_env =r"[\"']?(devagent_|git_config|git_dir|git_common_dir|git_work_tree|git_index_file|git_exec_path|git_ssh_command|ld_preload)"
    if re.search(r"(\$env:|\bset\s+|\bsetx\s+)" + nama_env, low) \
            or re.search(r"\b(export|declare\s+-x|typeset\s+-x|readonly)\b[^;&|\n]*?(\s|=)" + nama_env, low) \
            or re.search(r"\b(set-item|new-item|si|ni|set-content)\b[^;&|\n]*\benv:[\\/]?" + nama_env.replace("[\"']?", ""), low) \
            or re.search(r"setenvironmentvariable\s*\(\s*" + nama_env, low):
        tolak("Menyetel variabel DEVAGENT_*/GIT_CONFIG*/GIT_DIR dari perintah agent dilarang (mematikan hook / "
              "mengubah pagar; HANDOVER_PROTOCOL 4.4).")
    if re.search(r"\b(taskkill\b.*\s/im\b|pkill\b|killall\b|stop-process\b.*-name\b)", low):
        tolak("Mematikan proses berdasarkan NAMA dilarang (AGENTS.md 19, 26 butir 2). Boleh: tutup per PID (`kill <pid>`, "
              "`Stop-Process -Id <pid>`) untuk proses yang dibuat sendiri.")
    if re.search(r"(^|[\s;&|])(printenv|export\s+-p)\s*($|[;&|])", low) or re.fullmatch(r"\s*(env|set)\s*", low) \
            or re.search(r"\b(get-childitem|gci|dir|ls|get-item|gi)\b[^;&|]*(?<![\w${])env:", low) \
            or re.search(r"getenvironmentvariables\s*\(", low):
        tolak("Mencetak seluruh variabel lingkungan dapat membocorkan rahasia, termasuk lewat pipe "
              "(`env | grep KEY`) (AGENTS.md 19C butir 8). " + SARAN_ENV)
    if re.search(r"(^|[\s;&|])printenv\s+\w", low):
        tanya("`printenv <VAR>` mencetak nilai variabel; pastikan bukan rahasia (AGENTS.md 19C butir 8).")
    if re.search(r"npm_config_dry[-_]run", low) and re.search(r"\b(?:un)?publish\b", low):  # nilainya bisa mematikan `--dry-run` (1.7.2)
        KUMPULAN.append(Keputusan("ask", "Uji coba terbit diatur lewat variabel lingkungan; pagar tidak bisa memastikan paket tidak "
                                         "benar-benar terbit. Pakai `npm publish --dry-run` saja (AGENTS.md 11 butir 5)."))
    if re.search(r"\b(remove-item\b.*-recurse\b.*-force|remove-item\b.*-force\b.*-recurse|rd\s+/s|rmdir\s+/s)", low):
        tolak("Penghapusan rekursif paksa (PowerShell/cmd) dilarang (HANDOVER_PROTOCOL 4.4). " + SARAN_HAPUS)

    klien_db = re.search(r"\b(psql|mysql|mariadb|sqlite3|sqlcmd|mongosh|mongo|redis-cli|clickhouse-client)\b", low)
    if re.search(r"(migrate\s+reset|migrate:fresh|migrate:reset|db:drop|db:reset|--force-reset|dropdb\b|"
                 r"flask\s+db\s+downgrade\s+base)", low):
        tolak("Perintah yang mengosongkan/menghapus database dilarang tanpa ACC per kejadian (AGENTS.md 16).")
    if klien_db and re.search(r"\b(drop\s+(table|database|schema|index)|truncate\b|alter\s+table|"
                              r"delete\s+from|update\s+\w+\s+set|create\s+(table|database|index)|grant\b|revoke\b|"
                              r"flushall|flushdb|dropdatabase)\b", low):
        tanya("Perintah mengubah struktur/data database. Eksekusi DDL/DML ke database aktif butuh ACC eksplisit "
              "User (AGENTS.md 15-16). Pastikan target adalah database tes terisolasi.")
    if re.search(r"(prisma\s+migrate\s+deploy|prisma\s+db\s+push|alembic\s+(upgrade|downgrade)|"
                 r"(rails|rake)\s+db:migrate|artisan\s+migrate|knex\s+migrate|flask\s+db\s+upgrade|"
                 r"sequelize\s+db:migrate|ef\s+database\s+update|manage\.py\s+migrate|goose\s+up|dbmate\s+up)", low):
        tanya("Menjalankan migrasi ke database butuh ACC User (AGENTS.md 15). Pembuatan berkas migrasi boleh mandiri.")


def tanpa_kutip(cmd: str, sadar_escape: bool = False) -> str:
    """Kosongkan isi teks berkutip (pesan commit dll.) supaya `>` di dalamnya tidak dianggap pengalihan."""
    # 1.4.1 (review putaran 3): bentuk sadar_escape membiarkan escape di luar kutip (`\"`, `\'`) supaya
    # `echo \"x > AGENTS.md "y"` tidak menyembunyikan pengalihan. Bentuk bawaan = 1.2.5 (dipakai bersama, putaran 4).
    if not sadar_escape:
        return re.sub(r"'[^']*'|\"(?:\\.|[^\"\\])*\"", "''", cmd)
    return re.sub(r"\\.|'[^']*'|\"(?:\\.|[^\"\\])*\"", lambda m: m.group() if m.group()[0] == "\\" else "''", cmd)


# Lookahead: kecocokan TUMPANG-TINDIH, supaya `>` di dalam kutip tidak menelan pengalihan sungguhan sesudahnya
# (`echo "<a@b>" > ".env"` lolos di 1.2.5).
_POLA_BERKUTIP = re.compile(r"(?=(?:>>?\|?|>&|\btee\b(?:\s+-\S+)*)\s*(?:'([^']+)'|\"([^\"]+)\"))")
# 1.4.1 butir 11: opsi global bernilai `-C <folder>`/`-c <kunci=nilai>` (nilai berkutip boleh berspasi) sebelum
# `commit` ikut dikenali; `git -C <folder kerja> commit -m "...<a@b.com>"` sebelumnya salah ditolak.
# `merge` dan `tag` juga menerima pesan `-m` (1.7.2, laporan Databeat).
_POLA_GIT_COMMIT = re.compile(r"\bgit\s+(?:(?:-[Cc]\s+(?:\"(?:\\.|[^\"\\])*\"|'[^']*'|[^\s\"']+)|-\S+)\s+)*(?:commit|merge|tag)\b")
_POLA_PESAN_COMMIT = re.compile(_POLA_GIT_COMMIT.pattern +
                                r"[^\n;&|]*?(?:\s-m\s*|\s--message[=\s]\s*)\"((?:\\.|[^\"\\])*)\"")
# Wilayah kutip menurut shell, dipindai kiri ke kanan (review keamanan 1.4.1, R2/L1): escape di luar kutip,
# kutip ANSI-C $'..', kutip tunggal, kutip ganda dengan escape, dan komentar `#` di awal kata.
_POLA_WILAYAH_KUTIP = re.compile(r"\\.|\$'(?:\\.|[^'\\])*'|'[^']*'|\"(?:\\.|[^\"\\])*\"|(?:^|(?<=[ \t\n;&|(]))#[^\n]*")
_POLA_AWAL_PENUGASAN = re.compile(r"(?:^|[\n;&|])[ \t]*(?:export[ \t]+)?[A-Za-z_]\w*=$")


def dalam_trailer_commit(cmd: str, posisi: int) -> bool:
    """Satu-satunya pengecualian (pesan commit dan, sejak 22 Des 2026, penugasan variabel) pada deteksi target berkutip 1.2.5 (kejadian nyata Pochi, 27 Nov 2026): `>` penutup
    alamat surel di trailer pesan commit (`Co-Authored-By: X <a@b.com>"`). Diabaikan HANYA bila ketiganya benar:
    tepat sebelum `>` ada `<nama@domain`, perintahnya `git commit`, dan `>` berada di dalam argumen -m/--message
    berkutip ganda. Deteksi lain sama dengan 1.2.5 (dibuktikan per kasus pada test_guards)."""
    if not re.search(r"<[^<>\s\"']+@[^<>\s\"']+$", cmd[:posisi]):
        return False
    # Shell membaca dari kiri: teks SESUDAH kutip yang memuat `>` itu ditutup tidak bisa mengubah letak kutipnya. Jadi hanya
    # bagian sampai penutup itu yang dinilai (1.7.2: `git commit -m "..<a@b>" -- x; SHA=$(git rev-parse HEAD)`).
    akhir = next((w.end() for w in _POLA_WILAYAH_KUTIP.finditer(cmd) if w.start() <= posisi < w.end()), 0)
    if not akhir:
        return False
    cmd = cmd[:akhir]
    # Review 1.4.1 putaran 2: pemindai kutip bukan parser shell. Bentuk yang membuat wilayah kutip berbeda dari bash
    # (substitusi `$(`/backtick/`${`, `$$`, escape spasi, `)#`, heredoc yang tidak dikenali buang_heredoc) = tanpa
    # pengecualian (gagal-tertutup). Commit gaya heredoc `-m "$(cat <<'EOF' ...)"` tidak terdampak: isinya sudah dibuang.
    # Putaran 3: juga escape baris baru (`\`+LF) dan spasi selain spasi/tab/LF (CR, VT, NBSP, U+2003: bukan pemisah
    # kata bagi bash, tetapi `\s` bagi Python). Catatan: `<<<` juga cocok `<<(?!<)` di posisi kedua (sengaja).
    if re.search(r"\$\(|`|\$\{|\$\$|\\\s|\)#|<<(?!<)|[^\S \t\n]", cmd):
        return False
    # 1.4.1: `>` harus berada di dalam kutip ganda MENURUT SHELL, dan kutip itu tepat argumen -m (bukan sekadar
    # cocok regex), serta kata `git` berada di luar kutip; tanpa ini kutip ber-escape/kutip tunggal menggeser wilayah.
    wilayah = [(w.start(), w.end()) for w in _POLA_WILAYAH_KUTIP.finditer(cmd)]
    kutip_ganda = {(a, b) for a, b in wilayah if cmd[a] == '"'}
    for m in _POLA_PESAN_COMMIT.finditer(cmd):
        if (m.start(1) - 1, m.end(1) + 1) in kutip_ganda and m.start(1) <= posisi < m.end(1) \
                and not any(a <= m.start() < b for a, b in wilayah):
            return True
    # `-m` kedua dst. dan kutip tunggal (laporan Databeat, 22 Des 2026): hanya bila `>` tepat sebelum kutip penutupnya,
    # `git commit` di luar kutip, dan di antara keduanya cuma kata biasa atau teks berkutip tanpa backslash.
    a, b = next(((a, b) for a, b in wilayah if cmd[a] in "\"'" and a <= posisi == b - 2), (0, 0))
    if b and "\\" not in cmd[a:b] and re.search(r"[ \t](?:-m[ \t]*|--message(?:=|[ \t]+))$", cmd[:a]):
        for m in _POLA_GIT_COMMIT.finditer(cmd, 0, a):
            if any(x <= m.start() < y for x, y in wilayah):
                continue
            sisa, awal = "", m.end()
            for x, y in wilayah:
                if awal <= x and y <= a:
                    sisa, awal = sisa + cmd[awal:x] + ("\\" if cmd[x] not in "\"'" or "\\" in cmd[x:y] else ""), y
            if not re.search(r"[\n;&|<>$()\\#{}\"']", sisa + cmd[awal:a]):
                return True
    # Penugasan `T="..<a@b.com>"` di awal perintah: hanya bila `>` tepat sebelum kutip penutupnya, jadi "target"-nya
    # teks SESUDAH penugasan yang tetap diperiksa sendiri (22 Des 2026).
    return any(a <= posisi == b - 2 and _POLA_AWAL_PENUGASAN.search(cmd[:a]) for a, b in kutip_ganda)


def periksa_target_tulis(target: str):
    if DR and DR.adalah_berkas_rahasia(target):
        tolak("Menulis ke berkas rahasia dilarang; nilai rahasia dikendalikan User (AGENTS.md 19C butir 5-6).")
    if any(re.search(r"(^|/)\.git(/|$)", t, re.IGNORECASE)  # `.git.`, `.GIT`, `.git::$DATA` (review 1.4.2)
           for t in (target.replace("\\", "/"), DR.normalkan_nama_windows(target) if DR else target,
                     *(DR.bentuk_panjang(target) if DR else []))):  # `GIT~1/config` (review 1.5.0 A)
        tolak(f"Menulis ke `{target}` (isi folder .git: ref, config, hook) lewat shell dilarang (AGENTS.md 34/36). "
              "Boleh: perintah git biasa untuk tujuan yang sama (mis. `git switch -c <cabang>`, `git fetch origin`).")
    if re.search(r"(^|[/\\])\.(mcp|claude)\.json$", DR.normalkan_nama_windows(target) if DR else target, re.I):
        # Konfigurasi MCP proyek/pengguna: menambah server MCP = ACC (modul 47 C butir 5-6; review R2 S3)
        KUMPULAN.append(Keputusan("ask", f"Menulis `{target}` mengubah daftar server MCP agent; butuh ACC User "
                                         "(modul keamanan-agent-dan-konteks 47 C)."))
    if terlindung(target):
        tolak(f"Menulis ke `{target}` lewat shell dilarang: berkas itu aturan/pagar agent "
              "(AGENTS.md 11; HANDOVER_PROTOCOL 4.4). " + SARAN_PAGAR)
    if not VARIAN["dinamis"] and (glob_menyasar_pagar(target) or (DR and DR.glob_menyasar_rahasia(target))):
        # Dicatat tanpa menghentikan pemeriksaan target berikutnya (`tee '*.md' AGENTS.md`; review 1.5.0 A)
        KUMPULAN.append(Keputusan("ask", f"Target tulis `{target}` berupa glob yang bisa mengenai berkas pagar/"
                                         "rahasia; pastikan tidak (AGENTS.md 19C; HANDOVER_PROTOCOL 4.4)."))


def cek_pengalihan(cmd: str):
    # Deteksi target berkutip = deteksi 1.2.5 (regex), dikurangi SATU pengecualian sempit `dalam_trailer_commit`.
    # Isi target berkutip juga diperiksa utuh lewat periksa_target_tulis, dan `>& "berkas"` ikut diperiksa (1.2.6).
    berkutip = [(m.group(1) or m.group(2)) for m in _POLA_BERKUTIP.finditer(cmd)
                if not dalam_trailer_commit(cmd, m.start())]
    for t in berkutip:
        periksa_target_tulis(t)
    tambahan = " " + " ".join("> " + t.replace(" ", "\x00") for t in berkutip)  # bentuk 1.2.5
    # 1.4.1 (review putaran 4): pindai DUA bentuk (1.2.5 dan sadar escape); tolak bila salah satu menemukan
    # pengalihan, jadi tidak pernah lebih longgar dari 1.4.0 (`\` di dalam $'..', komentar, backtick bukan escape).
    bentuk_semua = [tanpa_kutip(cmd) + tambahan, tanpa_kutip(cmd, sadar_escape=True) + tambahan]
    if _EKSPANSI_KOSONG.search(cmd):  # 1.4.1 (B1 varian): `>.e$()nv`, `>AGENTS$().md` sebagai bentuk TAMBAHAN
        bersih = _EKSPANSI_KOSONG.sub("", cmd)
        bentuk_semua += [tanpa_kutip(bersih) + tambahan, tanpa_kutip(bersih, sadar_escape=True) + tambahan]
    for bentuk in bentuk_semua:
        # 1.4.1 (T1): kelas target kedua tanpa `(` `)` dan tanpa `}` di ujung, untuk target yang menempel pada
        # subshell/blok (`(echo x >AGENTS.md)`, PowerShell `& {echo x >AGENTS.md}`). Kelas lama tetap dipindai
        # (monoton: hanya menambah penolakan).
        # 1.4.1 (B3, review putaran 6): kelas ketiga juga berhenti di `{` `}` `#`, untuk `}` yang diikuti teks
        # (PowerShell `{echo x >AGENTS.md}.Invoke()`, `& {echo x >AGENTS.md}#c`).
        for kelas in (r"[^\s;|&<>]+", r"[^\s;|&<>()]+", r"[^\s;|&<>(){}#]+"):
            # 1.4.1: `0<.env` (fd berangka) juga masukan; `<&1` tidak tertangkap karena target tidak boleh diawali `&`.
            for m in re.finditer(r"(?<![<&])<(?![<(])\s*(" + kelas + ")", bentuk):  # masukan: cat < .env
                if DR and any(DR.adalah_berkas_rahasia(t) for t in _calon_target(m.group(1).strip("'\""))):
                    tolak("Membaca berkas rahasia lewat pengalihan masukan dilarang (AGENTS.md 19C). " + SARAN_SEBUT)
            for m in re.finditer(r"(?:>>?\|?|>&|\btee\b(?:\s+-\S+)*)\s*(" + kelas + ")", bentuk):
                if re.fullmatch(r">&\s*(?:\d+-?|-)", m.group(0)):  # `2>&1`: salinan keluaran, bukan berkas `1` (1.7.3)
                    continue
                for t in _calon_target(m.group(1).strip("'\"").replace("\x00", " ")):
                    periksa_target_tulis(t)


# Ekspansi yang di bash selalu menjadi string kosong; nama sesudah dibuangnya diperiksa sebagai calon tambahan.
_EKSPANSI_KOSONG = re.compile(r"\$\(\s*\)|\$\{\s*\}|\$''|\$\"\"")


def _calon_target(t: str) -> list[str]:
    """Target apa adanya (pemeriksaan lama) ditambah calon tambahan: tanpa `}` di ujung (T1) dan tanpa `$` (B1:
    `$'.env'` dan `.env$()` menjadi `$.env`/`.env$` setelah kutip dan `()` dibuang). Hanya menambah calon (monoton)."""
    calon = [t, t.rstrip("}"), t.replace("$", ""), t.rstrip("}").replace("$", "")]
    return list(dict.fromkeys(c for c in calon if c))


# Opsi yang nilainya nama bebas (folder, paket, tim), jadi nilainya bukan subperintah
_OPSI_NAMA_BEBAS = {"--cwd", "--scope", "-S", "--team", "-T", "--prefix", "--workspace", "--filter", "-F", "-C", "--dir"}
# Subperintah package manager yang membuat `publish`/`vercel` sesudahnya jelas hanya nama skrip atau paket
_BUKAN_TERBIT = {"run", "run-script", "install", "i", "ci", "add", "remove", "rm", "uninstall", "view", "show", "why",
                 "search", "help"}


# Opsi tanpa nilai: `--dry-run` sesudahnya tetap opsi. Sesudah opsi lain (`--tag --dry-run`) ia bisa terbaca sebagai nilainya.
_BENDERA_TERBIT = {"--dry-run", "--dry-run=true", "--provenance", "--json", "--ignore-scripts", "--no-git-checks", "--silent", "-s", "--verbose", "-d", "-dd",
                   "-ddd", "--quiet", "-q", "--force", "-f", "--workspaces", "-ws", "--include-workspace-root", "--if-present", "-r",
                   "--recursive", "--yes", "-y", "--foreground-scripts"}


def uji_kering(args: list[str]) -> bool:
    """True bila `--dry-run` benar-benar aktif: `--dry-run false`, `--dry-run=false`, dan `--no-dry-run` mematikannya (1.7.0);
    yang ditulis sesudah `--`, sesudah opsi bernilai, atau diikuti nilai yang tidak pasti tidak dihitung (1.7.2)."""
    args = args[:args.index("--")] if "--" in args else args
    if any(a == "--no-dry-run" or (a.startswith("--dry-run=") and a.lower() != "--dry-run=true") for a in args):
        return False
    letak = [j for j, a in enumerate(args) if a in ("--dry-run", "--dry-run=true")]
    return bool(letak) and not any(
        (args[j] == "--dry-run" and re.fullmatch(r"false|0|no|null|off|n|f|.*[$`%].*", (args[j + 1:] or [""])[0], re.I | re.S))
        or (j and args[j - 1].startswith("-") and "=" not in args[j - 1] and args[j - 1] not in _BENDERA_TERBIT) for j in letak)


def cek_terbit(tok: list[str]):
    """Deploy produksi Vercel dan penerbitan paket npm DITANYA (AGENTS.md 11 butir 5; keputusan User 22 Des 2026).
    Condong bertanya (review R5-R6 1.5.1): kata `publish`/`vercel` di mana pun dihitung kecuali jelas nama skrip/paket,
    bukan menebak opsi mana yang bernilai (`npm --tag dev publish`, `yarn workspace docs vercel --prod`)."""
    def nama_alat(t: str) -> str:
        return re.sub(r"\.(cmd|exe|ps1|bat)$", "", t.replace("\\", "/").rsplit("/", 1)[-1].lower())
    c, rest = nama_alat(tok[0]), tok[1:]
    if "--help" in rest or "-h" in rest:
        return
    if c in ("npm", "pnpm", "yarn", "bun", "npx", "bunx", "pnpx"):
        # Paket/folder bernama `search`, `help`, dst. sebagai nilai opsi bukan subperintah (review R7)
        sebelum_nama = _OPSI_NAMA_BEBAS | {"workspace"} | ({"-w"} if c == "npm" else set())
        batas = next((j for j, a in enumerate(rest) if a.lower() in _BUKAN_TERBIT
                      and not (j and rest[j - 1] in sebelum_nama)), len(rest))
        kata = {j: nama_alat(a).split("@", 1)[0] for j, a in enumerate(rest[:batas])
                if not (j and rest[j - 1] in _OPSI_NAMA_BEBAS)}
        kering = uji_kering(rest) and (c != "yarn" or rest[:1] == ["npm"])  # yarn 1 mengabaikan `--dry-run`; `yarn npm publish` (2+) tidak
        if "publish" in kata.values() and not kering:
            tanya(f"`{c} publish` menerbitkan paket ke publik dan sulit ditarik kembali; butuh ACC User (AGENTS.md 11 "
                  "butir 5).")
        if "unpublish" in kata.values() and not kering:
            tanya(f"`{c} unpublish` menghapus paket dari registri dan tidak bisa dibatalkan; butuh ACC User (AGENTS.md 11 "
                  "butir 5).")
        i = next((j for j, k in kata.items() if k in ("vercel", "vc")), None)
        if i is None:
            return
        c, rest = "vercel", rest[i + 1:]
    if c in ("vercel", "vc"):
        sub = next((a.lower() for j, a in enumerate(rest) if not a.startswith("-")
                    and not (j and rest[j - 1] in _OPSI_NAMA_BEBAS)), "")
        produksi = "--prod" in rest or "--target=production" in rest or ("--target", "production") in zip(rest, rest[1:])
        if {"promote", "rollback"} & set(rest) or (
                produksi and sub not in ("build", "pull", "ls", "list", "logs", "inspect")):
            tanya("Perintah Vercel ini mengubah situs PRODUKSI; butuh ACC User (AGENTS.md 11 butir 5).")
        # `vercel rm`, `vercel project rm`, `vercel env rm`, dst.: hapus di layanan, tidak bisa dibatalkan (User 22 Des 2026)
        if any(a.lower() in ("rm", "remove", "del", "delete", "delete-store") and not (j and rest[j - 1] in _OPSI_NAMA_BEBAS) for j, a in enumerate(rest)):
            tanya("Perintah Vercel ini MENGHAPUS proyek, deployment, env, atau data lain di Vercel; butuh ACC User "
                  "(AGENTS.md 11 butir 5).")


def cek_dependensi(tok: list[str]):
    """Dependensi proyek (keputusan User 25 Nov 2026): menambah paket ke FOLDER PROYEK lewat package manager = agent
    memutuskan sendiri (cek rantai pasok 46D wajib, dicatat di laporan), jadi DILOLOSKAN. Tetap ASK: pemasangan
    global/sistem, `pip install <paket>` di luar virtualenv proyek, dan menjalankan paket unduhan."""
    if not tok:
        return
    c, rest = tok[0], tok[1:]
    pos = [a for a in rest if not a.startswith("-")]
    nama = re.sub(r"\.(cmd|exe|ps1|bat)$", "", c.replace("\\", "/").rsplit("/", 1)[-1].lower())  # `npx.cmd` (R2 S2)
    global_flag = any(a in ("-g", "--global", "--location=global", "--user", "--system") for a in rest)
    if nama == "npm" and rest[:1] == ["exec"]:  # `npm exec <paket>` = npx (review R2)
        rest = rest[1:]
        pos = [a for a in rest if not a.startswith("-")]
        nama = "npx"
    if nama in ("npm", "pnpm", "yarn", "bun"):
        if rest and rest[0] in ("install", "i", "add", "in") and global_flag:
            tanya(f"Memasang paket GLOBAL (`{c} {rest[0]} -g`) butuh ACC User (AGENTS.md 14, 46D butir 5).")
        if rest[:2] == ["global", "add"]:
            tanya("Memasang paket GLOBAL (`yarn global add`) butuh ACC User (AGENTS.md 14).")
        if rest and rest[0] in ("create", "init", "innit") and pos[1:]:
            # `npm init <x>`/`yarn create <x>` = unduh dan jalankan paket `create-<x>` (review R2 S2)
            tanya(f"`{c} {rest[0]} {pos[1]}` mengunduh dan menjalankan paket `create-{pos[1]}`; butuh ACC (AGENTS.md 14B).")
        if rest and rest[0] in ("dlx", "x"):
            tanya(f"`{c} {rest[0]}` mengunduh dan menjalankan paket; butuh ACC (AGENTS.md 14B).")
    elif nama in ("pip", "pip3") or (nama.startswith("python") and rest[:2] == ["-m", "pip"]):
        if nama.startswith("python"):
            rest = rest[2:]
            pos = [a for a in rest if not a.startswith("-")]
            pos = ["pip", *pos]
        asli = str(STATUS.get("perintah_asli") or c)
        di_venv = bool(re.search(r"(^|[/\\])\.?venv[/\\]", asli)) or bool(os.environ.get("VIRTUAL_ENV"))
        if rest and rest[0] == "install" and len(pos) > 1 and "-r" not in rest and "--requirement" not in rest \
                and not (len(pos) == 2 and pos[1] == ".") and "-e" not in rest and (not di_venv or global_flag):
            tanya("`pip install <paket>` di luar virtualenv proyek mengubah lingkungan Python global; butuh ACC. "
                  "Pakai virtualenv proyek (`.venv/bin/pip`, `uv add`, `poetry add`) agar tidak perlu ACC (AGENTS.md 14).")
    elif nama in ("uv",):
        if rest[:2] == ["tool", "install"] or (rest[:2] == ["pip", "install"] and ("--system" in rest)):
            tanya("Memasang alat global lewat uv butuh ACC User (AGENTS.md 14B).")
    elif nama == "cargo" and rest and rest[0] == "install":
        tanya("`cargo install` memasang alat global; butuh ACC User (AGENTS.md 14B).")
    elif nama == "go" and rest and rest[0] == "install":
        tanya("`go install` memasang alat global; butuh ACC User (AGENTS.md 14B).")
    elif nama == "gem" and rest and rest[0] == "install":
        tanya("`gem install` memasang ke lingkungan Ruby global; butuh ACC (pakai `bundle add` untuk proyek).")
    elif nama == "claude" and any(rest[j:j + 2] in (["mcp", "add"], ["mcp", "add-json"], ["mcp", "add-from-claude-desktop"],
                                                    ["mcp", "remove"], ["plugin", "install"], ["plugin", "uninstall"],
                                                    ["plugin", "marketplace"], ["plugin", "enable"],
                                                    ["plugin", "i"], ["plugin", "update"], ["plugin", "disable"])
                                  for j in range(len(rest))) or (nama == "claude" and any(
                                      a == "--mcp-config" or a.startswith("--mcp-config=") or a == "--plugin-dir"
                                      for a in rest)):  # `claude --mcp-config evil.json` memuat MCP (review R3 S4)
        # Mengubah konfigurasi MCP/plugin agent = ACC (modul 47 C butir 5-6; review 1.5.0). Pasangan dicari di mana
        # saja, karena opsi global boleh mendahului (`claude --verbose mcp add`; review R2).
        tanya("`claude mcp/plugin ...` mengubah MCP/plugin agent; butuh ACC User yang menyebut kemampuan alatnya "
              "(baca/tulis/shell; modul keamanan-agent-dan-konteks 47 C butir 6). Scope `local` kecuali User menyebut lain.")
    elif nama == "pnpx" and len(rest) == 1 and rest[0] in ("--help", "--version", "-h"):
        return
    elif nama in ("npx", "bunx", "pnpx", "uvx", "pipx"):  # `pnpx` = `pnpm dlx`: selalu mengunduh
        # `npx <paket>` yang tidak ada di node_modules/.bin proyek diunduh dari registri dan langsung dijalankan
        # (tanpa TTY npx menganggap --yes; review 1.5.0): `npx tsc` tanpa TypeScript terpasang = paket npm `tsc` lain.
        lokal = nama == "npx" and bool(pos) and any(
            os.path.exists(os.path.join(b, "node_modules", ".bin", pos[0] + ext))
            for b in (CWD_KANDIDAT or [ROOT]) for ext in ("", ".cmd"))
        if any(a in ("-y", "--yes", "--package", "-p") or a.startswith(("--package=", "-p=", "--yes="))
               for a in rest) or any("@" in a for a in pos) \
                or (nama == "npx" and pos and not lokal) \
                or nama in ("bunx", "pnpx", "uvx") or (nama == "pipx" and rest and rest[0] in ("run", "install")):
            tanya(f"`{c}` dapat mengunduh dan menjalankan paket pihak ketiga; butuh ACC (AGENTS.md 14B). "
                  "Verifikasi nama paket di registry resmi dulu (Playbook N.3, anti-slopsquatting).")
    if nama in ("winget", "choco", "scoop", "brew", "apt", "apt-get", "dnf", "yum", "pacman") and rest \
            and rest[0] in ("install", "add", "upgrade"):
        tanya("Memasang alat sistem butuh ACC User (AGENTS.md 14B, 36B butir 1).")


def _rel_folder(a: str, base: str) -> list[str]:
    """Bentuk jalur `a` relatif terhadap akar repo (bila di dalamnya) untuk cek FOLDER pagar: apa adanya, bentuk
    Win32, dan bentuk panjang nama pendek 8.3 (`CLAUDE~1`; review 1.5.0 A)."""
    akar = posixpath.normpath(ROOT.replace("\\", "/"))
    hasil = []
    jalur_semua = [posixpath.normpath(posixpath.join(base.replace("\\", "/"), a.replace("\\", "/")))]
    panjang = DR.nama_panjang(a, base) if DR else ""
    if panjang:
        jalur_semua.append(posixpath.normpath(panjang))
    for jalur in jalur_semua:
        if jalur.lower() == akar.lower() or jalur.lower().startswith(akar.lower() + "/"):
            rel = posixpath.relpath(jalur.lower(), akar.lower()) if jalur.lower() != akar.lower() else "."
        else:
            rel = jalur
        hasil += [rel, DR.normalkan_nama_windows(rel) if DR else rel]
    return list(dict.fromkeys(hasil))


def _target_unduhan(c: str, args: list[str]) -> list[str]:
    """Berkas yang ditulis curl/wget: `-o X`/`--output X`/`-sSLo X` (huruf opsi terakhir di kluster mengambil argumen
    berikut), `--output=X`, wget `-O X`/`-qO X`, curl `-O`/`--remote-name(-all)` = nama dari URL, `--output-dir D`."""
    huruf_tujuan = "o" if c == "curl" else "O"
    panjang_tujuan = ("--output",) if c == "curl" else ("--output-document",)
    hasil, folder, nama_url = [], "", False
    urls = [a for a in args if "://" in a]
    j = 0
    while j < len(args):
        a = args[j]
        nilai = args[j + 1] if j + 1 < len(args) else ""
        if a in panjang_tujuan:
            hasil.append(nilai); j += 2; continue
        if a.startswith(tuple(p + "=" for p in panjang_tujuan)):
            hasil.append(a.split("=", 1)[1])
        elif c == "curl" and a == "--output-dir":
            folder = nilai; j += 2; continue
        elif c == "curl" and a.startswith("--output-dir="):
            folder = a.split("=", 1)[1]
        elif c == "curl" and a in ("--remote-name", "--remote-name-all"):
            nama_url = True
        elif c == "wget" and a in ("-P", "--directory-prefix"):
            folder = nilai; nama_url = True; j += 2; continue
        elif re.match(r"-[A-Za-z0-9]", a) and not a.startswith("--"):
            m_k = re.match(r"-([A-Za-z0-9]*?)" + huruf_tujuan + r"(.*)$", a)
            awal_kl = m_k.group(1) if m_k else re.match(r"-([A-Za-z0-9]*)", a).group(1)
            if c == "curl" and "O" in awal_kl + ("" if m_k else a[1:]):
                nama_url = True
            if m_k:
                if m_k.group(2):
                    hasil.append(m_k.group(2))  # `-oFILE`, `-o.claude/x` (review R3)
                else:
                    hasil.append(nilai); j += 2; continue
        j += 1
    if c == "wget" and not hasil:
        nama_url = True  # wget tanpa -O menyimpan dengan nama dari URL
    if nama_url:
        hasil += [posixpath.basename(u.split("?", 1)[0].split("#", 1)[0].rstrip("/")) for u in urls]
    return [posixpath.join(folder, h) if folder and h else h for h in hasil if h]


# Penulis berkas yang opsinya sulit diurai lengkap (kluster `-uo`, singkatan `--out`, `-` sebagai posisi, `-D`/
# `--trace` curl): lapis cadangan = argumen APA PUN yang menunjuk berkas pagar/.git DITOLAK (review R4 KRITIS:
# `sort -uo .claude/hooks/guard_bash.py <<EOF` menimpa pagar). URL (`://`) dilewati.
PENULIS_CADANGAN = {"sort", "uniq", "xxd", "iconv", "curl", "wget", "ed", "ex", "red", "split", "csplit",
                    "vi", "vim", "nvim", "view", "rvim"}
# Editor: argumen `-c 'w! F|q'`, `+w F` memuat perintah editor; potongan kata di dalamnya juga diperiksa (review R5)
_EDITOR = {"ed", "ex", "red", "vi", "vim", "nvim", "view", "rvim"}


def _cek_penulis_cadangan(c: str, args: list[str]):
    for a in args:
        if re.match(r"[a-z][a-z0-9+.-]*://[\w-]", a, re.I):
            continue  # URL sungguhan (`h://../AGENTS.md` bukan URL; review R5)
        calon = [a]
        if "=" in a:
            calon.append(a.split("=", 1)[1])
        if re.match(r"-[A-Za-z]", a) and not a.startswith("--"):
            calon += [a[k:] for k in range(2, len(a))]  # `-oX`, `-uoX`
        if c in _EDITOR:
            calon += [p for p in re.split(r"[\s|!,;+]+", a) if p]
        for t in calon:
            if t and (terlindung(t) or re.search(r"(^|[/\\])\.git([/\\]|$)", t, re.I)):
                tolak(f"`{c}` dengan argumen `{a}` dapat menulis berkas aturan/pagar atau isi .git (HANDOVER_PROTOCOL 4.4).")
    if c == "curl" and any(x in ("-K", "--config") or x.startswith(("--config=", "-K")) for x in args):
        # berkas config/stdin bisa memuat `output = <berkas pagar>` (review keamanan R4 T1)
        tanya("`curl -K` membaca opsi (termasuk `output`) dari berkas/stdin; tidak bisa diperiksa pagar.")


_SATU_S = re.compile(r"s([#|,@/])(?:(?!\1)[^\\\n]|\\[^\n])*\1(?:(?!\1)[^\\\n]|\\[^\n])*\1[gpI0-9]*")


def cek_berkas_pagar(tok: list[str]):
    """rm/mv/cp/sed -i/... yang menyasar berkas aturan atau pagar agent."""
    c, args = tok[0], _tanpa_pengalihan(tok[1:])  # `cp a b 2>&1`: tujuannya `b` (1.7.3)
    pos = [a for a in args if not a.startswith("-")]
    if c in PENULIS_CADANGAN:
        _cek_penulis_cadangan(c, args)
    if c == "sed":
        # Perintah sed `w berkas`/`W`/flag `s///w berkas` menulis berkas tanpa -i (review keamanan R4 T2)
        # Skrip dikumpulkan dari `-e X`, `-eX`/`-ne X` (kluster), `--expression=`/singkatannya `--expr=`/`--e X`
        # (review R5 TINGGI: `sed -n -e'w F'`, `--expr='w F'`)
        skrip: list[str] = []
        j = 0
        while j < len(args):
            a = args[j]
            nama_l = a.split("=", 1)[0]
            if a.startswith("--") and len(nama_l) >= 3 and "--expression".startswith(nama_l):
                if "=" in a:
                    skrip.append(a.split("=", 1)[1])
                elif j + 1 < len(args):
                    skrip.append(args[j + 1]); j += 1
            elif re.match(r"-[A-Za-z]*e", a) and not a.startswith("--"):
                sisa_e = a[a.index("e", 1) + 1:]
                if sisa_e:
                    skrip.append(sisa_e)
                elif j + 1 < len(args):
                    skrip.append(args[j + 1]); j += 1
            j += 1
        if not skrip:
            skrip = [a for a in args if not a.startswith("-")][:1]
        for s in skrip:
            # Pencocokan TUMPANG TINDIH: `/w/w F`, `s/w/x/w F` (review R5)
            for m in re.finditer(r"(?=[wW]\s*([^;}\n]+))", s):
                t = m.group(1).strip()
                if t and (terlindung(t) or re.search(r"(^|[/\\])\.git([/\\]|$)", t, re.I)):
                    tolak(f"sed `w {t}` menulis berkas aturan/pagar lewat shell (HANDOVER_PROTOCOL 4.4). " + SARAN_PAGAR)
            # perintah `e` (`1e rm x`, `$e ..`) di skrip mana pun (regex teks di cek_teks_mentah dibatasi 400 karakter)
            if re.search(r"(?:^|[;{}\n])\s*(?:\d+(?:,\d+)?|\$)?\s*e(?:\s|;|$)", s):
                tanya("sed perintah `e` menjalankan perintah shell yang tidak diperiksa pagar.")
            # flag `e` pada `s///e` menjalankan hasil sebagai perintah shell (dulu regex back-reference O(n^2) di
            # cek_teks_mentah; review keamanan R5 SEDANG-1). Diurai per perintah `s`, linear per skrip.
            for k, m in enumerate(re.finditer(r"(?:^|[;{}\s\d$/])s([^\w\s\\])", s)):
                if k > 200:
                    tanya("Skrip sed terlalu banyak perintah `s` untuk diperiksa pagar; pastikan tidak ada flag `e`.")
                d, p, hitung = m.group(1), m.end(), 0
                while p < len(s) and hitung < 2:
                    if s[p] == "\\":
                        p += 2; continue
                    hitung += s[p] == d
                    p += 1
                if hitung == 2 and "e" in re.match(r"[A-Za-z0-9]*", s[p:]).group():
                    tanya("sed `s///e` menjalankan hasil substitusi sebagai perintah shell yang tidak diperiksa pagar.")
    if c in ("rm", "unlink", "truncate", "shred", "mv", "ln", "remove-item", "del", "erase", "ri", "rd", "rmdir",
             "clear-content", "clc", "new-item", "ni", "rename-item", "rni", "move-item", "mi", "move"):
        target = pos
    elif c in ("set-content", "sc", "add-content", "ac", "out-file", "tee-object"):
        # PowerShell: jalur = nilai -Path/-LiteralPath/-FilePath atau argumen posisi PERTAMA (review 6, B6)
        nilai = [args[j + 1] for j, a in enumerate(args)
                 if a.lower() in ("-path", "-literalpath", "-filepath") and j + 1 < len(args)]
        target = nilai or pos[:1]
    elif c in ("cp", "install", "rsync", "copy", "copy-item", "cpi"):
        tujuan = [args[j + 1] for j, a in enumerate(args) if a.lower() in ("-destination", "-t", "--target-directory")
                  and j + 1 < len(args)]
        target = tujuan or pos[-1:]  # hanya tujuan; menyalin DARI berkas pagar tidak mengubahnya
        # Tujuan berupa FOLDER pagar: berkas yang tersalin = tujuan/nama-sumber (review 7, SEDANG-3)
        sumber = [a for a in pos if a not in target]
        for tj in list(target):
            for base in basis_folder():
                if any(re.search(r"(^|/)(\.agents|\.claude|\.gemini)(/(hooks|rules|agents|skills|prompts|workflows))?$|"
                                 r"^tools(/git-hooks)?$|(^|/)\.git(/hooks)?$", r, re.IGNORECASE)
                       for r in _rel_folder(tj, base)):
                    if not sumber or any(s.rstrip("/").endswith((".", "*")) for s in sumber):
                        tolak(f"`{c}` menyalin ke folder pagar `{tj}` (dapat menimpa berkas pagar) dilarang lewat shell. " + SARAN_PAGAR)
                    target += [posixpath.join(tj, posixpath.basename(s.rstrip("/").replace("\\", "/"))) for s in sumber]
    elif c in ("sed", "perl") and any(a.startswith("--in-place") or ("i" in kluster_pendek(a) and not a.startswith("-e"))
                                      for a in args):
        target = pos
        # `sed -i 's#a#".claude/hooks/x.py"#' logs/x.py`: satu perintah `s` tanpa `w`/`e`, semua sasarannya di logs/ (1.7.3)
        if c == "sed" and pos[1:] and set(args) - set(pos) <= {"-i", "-E", "-r"} and _SATU_S.fullmatch(pos[0]) and all(
                re.fullmatch(r"logs(?:/[\w-][\w.-]*)+", a) for a in pos[1:]):
            target = pos[1:]
    elif c in ("tar", "unzip", "7z", "expand-archive"):
        # Ekstrak arsip ke folder pagar (review 7, RENDAH)
        tujuan = [args[j + 1] for j, a in enumerate(args) if a in ("-C", "-d", "--directory", "-o", "-DestinationPath")
                  and j + 1 < len(args)] + [a[2:] for a in args if a.startswith("-o") and len(a) > 2 and c == "7z"]
        target = tujuan
        for tj in tujuan:
            if any(re.search(r"(^|[/\\])(\.agents|\.claude|\.gemini|\.git)([/\\]|$)|(^|[/\\])tools([/\\]git-hooks)?[/\\]?$", t, re.I)
                   for t in (tj, DR.normalkan_nama_windows(tj), *DR.bentuk_panjang(tj))):  # `-C CLAUDE~1/hooks`
                tolak(f"Mengekstrak arsip ke folder pagar `{tj}` dilarang lewat shell (HANDOVER_PROTOCOL 4.4). Boleh: ekstrak ke folder "
                      "sementara, lalu ubah berkas pagarnya lewat alat Edit atau Write; User akan ditanya.")
    elif c in ("curl", "wget"):  # unduhan yang menimpa berkas pagar/.git/rahasia (review R2 T5-T6, R3)
        # Isi permintaan dari berkas: `-d @.env`, `-F f=@.env`, `--data-binary @x`, `-K cfg` (review R3 T6)
        for j, a in enumerate(args):
            m_d = re.match(r"(-d|-F|-K|--data[\w-]*|--form[\w-]*|--json|--config|--post-file|--body-file)(=|$)(.*)", a) \
                or re.match(r"(-[dFK])(.+)", a)
            if not m_d:
                continue
            nilai = m_d.group(m_d.lastindex) if m_d.lastindex and m_d.group(m_d.lastindex) else \
                (args[j + 1] if j + 1 < len(args) else "")
            for calon in re.split(r"[;,]", nilai):
                calon = re.sub(r"^[\w.-]*=", "", calon).lstrip("@<")
                calon = calon.split(";", 1)[0]
                if calon and DR and (DR.adalah_berkas_rahasia(calon) or DR.glob_menyasar_rahasia(calon)):
                    tolak(f"`{c}` mengirim isi berkas rahasia `{calon}` ke jaringan (AGENTS.md 19C).")
        target = _target_unduhan(c, args)
        for t in target:
            periksa_target_tulis(t)
    elif c == "tee":  # SEMUA argumen posisi adalah tujuan tulis (B6; 1.5.0 A)
        target = pos
        for t in target:
            periksa_target_tulis(t)
    elif c in ("sort", "iconv"):  # `sort -o X`, `iconv -o X` menulis berkas (review R3)
        target = [args[j + 1] for j, a in enumerate(args) if a in ("-o", "--output") and j + 1 < len(args)]
        target += [a.split("=", 1)[1] for a in args if a.startswith("--output=")]
        target += [a[2:] for a in args if re.match(r"-o\S", a)]
        for t in target:
            periksa_target_tulis(t)
    elif c == "uniq" and len(pos) >= 2:  # `uniq IN OUT`
        target = pos[1:2]
        for t in target:
            periksa_target_tulis(t)
    elif c in ("ed", "ex", "red") or (c == "xxd" and "-r" in args and len(pos) >= 2):
        target = pos if c != "xxd" else pos[-1:]  # editor baris / `xxd -r IN OUT` menulis berkasnya (review R3)
        for t in target:
            periksa_target_tulis(t)
    elif c == "dd":
        target = [a.split("=", 1)[1] for a in args if a.startswith("of=")]
    elif c == "find":  # `-fprint/-fprint0/-fprintf/-fls <berkas>` membuat atau memotong berkas (review 1.4.2 putaran 2)
        target = [args[j + 1] for j, a in enumerate(args) if a in ("-fprint", "-fprint0", "-fprintf", "-fls")
                  and j + 1 < len(args)]
        for t in target:  # termasuk isi .git/ dan berkas rahasia (review 1.4.2 putaran 3)
            periksa_target_tulis(t)
    elif c == "patch":
        tanya("`patch` mengubah banyak berkas sekaligus; tinjau isinya dan pastikan tidak menyentuh berkas pagar.")
    elif c in ("chmod", "chown"):
        nyata = [a for a in args if not a.startswith("--")]
        mode = nyata[0] if nyata else ""
        target = nyata[1:]
        for a in target:
            if terlindung(a):
                if c == "chmod" and "+x" in mode and "-" not in mode:
                    tanya(f"Mengubah izin berkas pagar `{a}` butuh ACC User (HANDOVER_PROTOCOL 4.4).")
                tolak(f"`{c} {mode}` pada `{a}` dapat mematikan git hook/pagar (HANDOVER_PROTOCOL 4.4).")
        return
    elif c == "attrib":
        target = pos
    else:
        return
    if c in ("ln", "mv", "rm", "remove-item", "ri", "rd", "rmdir", "rename-item", "move-item", "new-item", "ni", "mklink"):
        # Folder pagar UTUH (`.agents`, `.claude`, `.claude/hooks`, `tools/git-hooks`) sebagai sumber/target symlink,
        # pindah, atau hapus = jalan memutar ke berkas pagar (review 6, B9).
        # `.git` utuh juga: `mv .git g && echo .. >> g/config` / `ln -s .git g` (review 1.5.0 R2).
        for a in pos:
            for base in basis_folder():
                if any(re.search(r"^(\.agents|\.claude|\.claude/hooks|\.agents/hooks|\.agents/rules|tools|tools/git-hooks)$",
                                 r, re.IGNORECASE) or re.search(r"(^|/)(\.agents|\.claude|\.git|\.git/hooks)$", r,
                                                                re.IGNORECASE)
                       for r in _rel_folder(a, base)):  # `.claude.`, `.claude ` (review 1.4.2)
                    tolak(f"`{c}` pada folder pagar `{a}` dilarang lewat shell (HANDOVER_PROTOCOL 4.4).")
    for a in target:
        if terlindung(a) and not (c in ("rm", "remove-item", "ri", "rd", "rmdir") and _cache_pagar(a)):
            tolak(f"`{c}` pada `{a}` mengubah/menghapus aturan atau pagar agent lewat shell "
                  "(AGENTS.md 11; HANDOVER_PROTOCOL 4.4). " + SARAN_PAGAR)
    for a in target:
        if not VARIAN["dinamis"] and glob_menyasar_pagar(a):
            KUMPULAN.append(Keputusan("ask", f"`{c}` pada glob `{a}` bisa mengenai berkas aturan/pagar agent; "
                                             "pastikan tidak (1.5.0 A)."))


def cek_dump_env(tok: list[str]):
    c, args = tok[0], tok[1:]
    if (c in ("env", "set", "export", "printenv") and not args) or \
            (c in ("declare", "typeset") and args and all(re.fullmatch(r"-[xpgr]+", a) for a in args)) or \
            (c == "export" and args == ["-p"]):
        tolak("Mencetak seluruh variabel lingkungan dapat membocorkan rahasia, termasuk lewat pipe "
              "(`env | grep KEY`) (AGENTS.md 19C butir 8). " + SARAN_ENV)


def cek_kontainer(tok: list[str]):
    c, args = tok[0], tok[1:]
    if c not in ("docker", "docker-compose", "podman", "podman-compose", "kubectl", "oc"):
        return
    if (c.endswith("-compose") and args[:1] == ["config"]) or (c in ("docker", "podman") and args[:2] == ["compose", "config"]):
        if not any(a in ("--no-interpolate", "--services", "--volumes", "-q", "--quiet", "--profiles", "--images")
                   for a in args):
            tanya("`docker compose config` mencetak nilai variabel dari `.env` (rahasia). Pakai `--no-interpolate` "
                  "atau `--services` (AGENTS.md 19C butir 8).")
    # Isi volume (umumnya database) hilang permanen (keputusan User 22 Des 2026)
    turun = args[args.index("down") + 1:] if "down" in args and (c.endswith("-compose") or "compose" in args) else []
    if any(a == "volume" and b in ("rm", "remove", "prune") for a, b in zip(args, args[1:])) \
            or (("system", "prune") in zip(args, args[1:]) and any(opsi(a, "--volumes") for a in args)) \
            or any(opsi(a, "--volumes") or "v" in kluster_pendek(a) for a in turun):
        # ditampung, bukan dilempar: pemeriksa environment di bawah tetap berjalan (review R4-1.5.1)
        KUMPULAN.append(Keputusan("ask", "Perintah ini menghapus volume container beserta isinya (mis. database) secara "
                                         "permanen; pastikan ada backup, butuh ACC User (AGENTS.md 11 butir 4)."))
    if any(a in ("exec", "run") for a in args) and args and args[-1] in ("env", "printenv", "set", "export"):
        tolak("Mencetak seluruh environment di dalam container/pod membocorkan rahasia yang dimuat dari `.env` "
              "(AGENTS.md 19C butir 8). " + SARAN_ENV)


_RMTREE = re.compile(
    r"\b(?:rmtree|rmSync|rmdirSync|renameSync|removedirs|shutil\.move|os\.(?:rename|renames|replace)|rm|(?<!os\.)rmdir)\s*\(\s*(?:(?:path|src)\s*=\s*)?(?:(?P<jalur>(?:pathlib\.)?Path)\s*\(\s*)?(?:[rRuU]?(?P<q>['\"`])(?P<teks>[^'\"`\n]*)(?P=q)"
    r"|(?P<luas>(?:pathlib\.)?Path\.(?:cwd|home)\s*\(\s*\)|os\.getcwd\s*\(\s*\)|process\.cwd\s*\(\s*\)|(?:os\.path\.)?expanduser\s*\(\s*['\"]~['\"]\s*\)))"
    r"\s*(?(jalur)\)\s*)[,)]")


def _jalur_banding(t: str, base: str) -> str:
    """Jalur mutlak untuk dibandingkan: `/`, tanpa peka huruf, `~` dan `/c/x` (Git Bash) diselesaikan."""
    t = os.path.expanduser(t).replace("\\", "/")
    if os.name == "nt" and re.match(r"^/[A-Za-z](/|$)", t):
        t = f"{t[1]}:{t[2:] or '/'}"
    if not t.startswith("/") and not re.match(r"^[A-Za-z]:", t):
        t = posixpath.join(_jalur_banding(base, "/"), t)
    return posixpath.normpath(t).rstrip("/").lower()


def akar_repo() -> set[str]:
    """Akar repo yang sedang dikerjakan: ROOT, repo tempat folder kerja berada, dan repo utama bila itu worktree."""
    return _akar_repo((ROOT, *CWD_KANDIDAT))


@functools.lru_cache(maxsize=32)  # membaca disk; dipanggil per argumen (1.300 folder = 14 detik tanpa simpanan)
def _akar_repo(dasar: tuple[str, ...]) -> set[str]:
    hasil = {_jalur_banding(dasar[0], "/")}
    for base in dasar:
        p = Path(_jalur_banding(base, "/") + "/" if os.name == "nt" else base)  # `c:` saja = folder kerja proses, bukan akar drive (1.7.2)
        for f in (p, *p.parents):
            if not (f / ".git").exists():
                continue
            hasil.add(_jalur_banding(str(f), "/"))
            if (f / ".git").is_file():
                try:
                    m = re.match(r"gitdir:\s*(.+?)/\.git/worktrees/", (f / ".git").read_text(encoding="utf-8").replace("\\", "/"))
                except (OSError, UnicodeDecodeError):
                    m = None
                if m:
                    hasil.add(_jalur_banding(m.group(1), str(f)))
            break
    return hasil


def menghapus_repo(t: str) -> bool:
    """True bila jalur `t` adalah folder proyek, folder yang memuatnya, atau folder `<proyek>-workspace` (1.7.0)."""
    akar = akar_repo()
    sasaran = {_jalur_banding(t, base) for base in (CWD_KANDIDAT or [ROOT])}
    return any(s == a or a.startswith(s + "/") or s == a + "-workspace" for s in sasaran for a in akar)


def rmtree_berbahaya(kode: str) -> bool:
    """`rmtree` atas folder pagar/`.git` atau folder lebar yang ditulis HARFIAH (laporan Databeat, 22 Des 2026).
    Sasaran dari variabel tidak ditebak: folder sementara (`rmtree(d)`) adalah pemakaian harian."""
    for m in _RMTREE.finditer(kode):
        if m.group("luas") or folder_lebar(m.group("teks")):
            return True
    return any(folder_lebar(m.group(2)) for m in re.finditer(r"\bPath\(\s*(['\"])([^'\"\n]*)\1\s*\)\s*\.\s*(?:rename|replace)\(", kode))


def _cache_pagar(t: str) -> bool:
    """`.claude/hooks/__pycache__`: hasil kompilasi Python yang dibuat ulang sendiri; menghapusnya tidak mengubah pagar (1.7.2)."""
    return bool(re.fullmatch(r"(?:\./)?(?:\.claude/hooks|tools)/__pycache__/?", t.strip("'\"").replace("\\", "/")))


def folder_lebar(teks: str) -> bool:
    """Folder yang hilangnya tidak bisa dipulihkan: folder kerja, induknya, proyek, workspace, rumah, akar drive, folder pagar."""
    if _cache_pagar(teks):
        return False
    t = re.sub(r"/{2,}", "/", teks.replace("\\", "/"))
    # folder kerja dan folder rumah yang ditulis lewat variabel, serta isinya (`*`), sama dengan foldernya (1.7.1)
    t = re.sub(r"^(\$\{?PWD\}?|\$?\(?(pwd|Get-Location|git rev-parse --show-toplevel)\)?)(\.Path)?(?=/|$)", ".", t, flags=re.I)
    t = re.sub(r"^(\$\{?((env:)?USERPROFILE|(env:)?HOME)\}?|%USERPROFILE%)(?=/|$)", "~", t, flags=re.I)
    t = re.sub(r"^\*$", ".", re.sub(r"(?<=/)\*$", "", re.sub(r"(?<=\*)/$", "", t)))
    t = re.sub(r"^(\./)+(?=.)", "", t).rstrip("/") or ("/" if t.startswith("/") else ".")
    # bentuk ketiga: akar drive, `/x`, `C:/x`, folder rumah, dan satu tingkat di bawahnya (Documents)
    return bool(re.fullmatch(r"\.|~|(\.\./)*\.\.", t) or re.search(r"(^|/)\.(git|claude|agents|gemini)$", t, re.I)
                or re.fullmatch(r"/|(/?[A-Za-z]:|/[A-Za-z])?(/(Users|home)(/[^/]+){0,2}|/[^/]+)?|~/[^/]+", t, re.I)
                or PATH_TERLINDUNG.search(t) or menghapus_repo(t))


# Skrip Python yang menyisir folder, dan tanda ia menyaring nama berkasnya (1.11.0, laporan Databeat; 1 dari 2.803 skrip inline di riwayat kena)
_SISIR_SEMUA = re.compile(r"\bos\.walk\(|\.rglob\(|glob\([^)\n]*\*\*|\brecursive\s*=\s*True")
_SARING_NAMA = re.compile(r"endswith|startswith|suffix|splitext|fnmatch|\.(?:name|stem)\b|\.\w{1,6}['\"]")


def cek_interpreter(tok: list[str]):
    c, args = tok[0], tok[1:]
    # `uv run python -c "<kode>"`: hanya rmtree dan cetak environment yang dinilai (review keamanan 1.6.0)
    lewat_run = c in ("uv", "poetry", "pipenv", "pdm") and "run" in args
    if not lewat_run and not re.fullmatch(r"(python[0-9.]*|py|node|deno|bun|ruby|perl|php)", c):
        return
    kode = " ".join(args[j + 1] for j, a in enumerate(args) if (a in ("-c", "-e", "-p", "--eval", "--print", "-r") or (a == "-pe" and c in ("node", "bun")))
                    and j + 1 < len(args))
    kode += "".join(" " + a.split("=", 1)[1] for a in args if a.startswith(("--eval=", "--print=")))
    if c in ("deno", "bun") and args[:1] == ["eval"]:  # `deno eval "<kode>"` (review R3 S2)
        kode = " ".join(args[1:])
    if not kode:
        return
    # Tanya di bawah ditampung, bukan raise: cetak environment sesudahnya tetap DITOLAK (review 1.6.0 putaran 2-3)
    if (lewat_run or c.startswith("py")) and _SISIR_SEMUA.search(kode) and re.search(r"\bopen\s*\(|\.read_(?:text|bytes)\b", kode) \
            and not _SARING_NAMA.search(kode):
        KUMPULAN.append(Keputusan("ask", "Skrip ini membaca isi SEMUA berkas di bawah sebuah folder, termasuk `.env`. Boleh: saring nama berkasnya, "
                                         "mis. `if f.endswith('.py')` atau `rglob('*.md')` (AGENTS.md 19C)."))
    if not lewat_run and (PATH_TERLINDUNG.search(kode) or re.search(
            r"(AGENTS|CLAUDE|GEMINI)\.md|settings(\.local)?\.json|default-branch|git-hooks|guard_\w+\.py|hooks\.json|"
            r"rules\.json|stop_\w+\.py|perintah-cek|run_hook\.sh|\.git[/\\]|\.mcp\.json|\.claude\.json",
            kode)):  # `.git/`, konfigurasi MCP (review R2 T5, S3)
        KUMPULAN.append(Keputusan("ask", "Skrip satu baris menyebut berkas aturan/pagar, isi `.git`, atau konfigurasi MCP; "
                                         "pastikan tidak mengubah atau menghapusnya (butuh ACC)."))
    if rmtree_berbahaya(kode):
        KUMPULAN.append(Keputusan("ask", "`rmtree` ini menghapus `.git`, folder pagar, atau folder lebar (folder kerja, rumah, "
                                         "akar drive) dan tidak bisa dibatalkan; butuh ACC User (AGENTS.md 11 butir 3 dan 7)."))
    if not lewat_run and re.search(
            r"subprocess|os\.(system|popen|exec\w*|spawn\w*)|child_process|execSync|spawnSync|Deno\.(run|Command)|"
            r"\bsystem\s*\(|\bexec\s*\(", kode) or (c in ("ruby", "perl", "php") and re.search(r"`[^`]+`", kode)):
        # Skrip satu baris yang menjalankan perintah shell: isi perintahnya tidak diperiksa pagar (review R3)
        KUMPULAN.append(Keputusan("ask", "Skrip satu baris menjalankan perintah shell (subprocess/system/exec); "
                                         "jalankan perintahnya langsung agar diperiksa pagar."))
    if re.search(r"dotenv_values" if lewat_run else r"dotenv", kode) and re.search(r"print|console\.log|echo|puts|dump", kode) or \
            re.search(r"print\s*\(\s*(dict\()?os\.environ\s*\)?\s*\)|console\.log\(\s*process\.env\s*\)", kode) or \
            (c == "node" and any(a in ("-p", "-pe", "--print") or a.startswith("--print=") for a in args) and re.search(r"process\.env\s*$", kode)):
        tolak("Skrip mencetak isi `.env`/seluruh environment (AGENTS.md 19C butir 8). " + SARAN_ENV)


_INCLUDE_AMAN = re.compile(r"[\w-]*\*?\.(?:md|mdx|py|js|mjs|cjs|ts|tsx|jsx|vue|svelte|html|css|scss|rs|go|java|kt|rb|php|sh|ps1|sql|c|h|cpp|cs|swift|"
                           r"dart)?", re.IGNORECASE)  # yml/yaml/toml/json sering memuat token, jadi ditanya; tanpa akhiran: `*.{ts,tsx}` terpotong di `{` oleh bacaan PowerShell


def _hanya_berkas_kode(args: list[str]) -> bool:
    """True bila `grep -r` dibatasi `--include` ke berkas kode/dokumen saja (`--include=*.md`), jadi `.env` tidak ikut terbaca (1.7.2)."""
    pola = [a.split("=", 1)[1] for a in args if a.startswith("--include=")]
    if not pola or any(a.startswith("--inc") and not a.startswith("--include=") for a in args):
        return False
    pola = [b for p in pola for m in [re.fullmatch(r"([^{}]*)\{([\w,]+)\}", p)] for b in ([m[1] + e for e in m[2].split(",")] if m else [p])]
    return all(_INCLUDE_AMAN.fullmatch(p) and not (DR is not None and DR.adalah_berkas_rahasia(p)) for p in pola)


def _rg_mendaftar(args: list[str]) -> bool:
    """`rg --files` hanya mendaftar nama ke layar. `--files` sesudah `--` atau sebagai nilai opsi (`-e --files`) = teks pencarian, rg membaca isi
    (1.9.0, laporan Databeat). Opsi sebelumnya yang tidak dikenal dianggap mengambil nilai."""
    args = args[:args.index("--")] if "--" in args else args
    return KONTEKS["nama_saja"] and any(a == "--files" and not (
        b.startswith("--") and not re.fullmatch(r"--(?:hidden|no-[\w-]+|follow|null|unrestricted|files)|--[\w-]+=.*", b, re.DOTALL)
        or re.fullmatch(rf"-(?!-)[^{_OPSI_BERNILAI['rg']}]*[{_OPSI_BERNILAI['rg']}]", b)) for b, a in zip(["", *args], args))  # `-g'!.git'`: nilainya sudah menempel


def cek_grep_rekursif(tok: list[str]):
    c, args = tok[0], tok[1:]
    if c in ("rg", "ag"):
        terbuka = any(a in ("-uu", "-uuu", "--no-ignore", "--hidden", "-.", "--unrestricted") or
                      (kluster_pendek(a) and set(kluster_pendek(a)) <= set("u") and len(kluster_pendek(a)) >= 2)
                      for a in args)
        kecuali = any("!.env" in a or "!*.env" in a for a in args)
        if terbuka and not kecuali and not _rg_mendaftar(args):
            tanya(f"`{c}` dengan --hidden/--no-ignore/-uu ikut membaca `.env`. Tambahkan `-g '!.env*'` (AGENTS.md 19C).")
        return
    if c not in ("grep", "egrep", "fgrep"):
        return
    rekursif = any(opsi(a, "--recursive", "--dereference-recursive") or set(kluster_pendek(a)) & set("rR")
                   or a in ("-d", "--directories=recurse") for a in args)
    kecuali = any(a.startswith("--exclude") and "env" in a for a in args) or _hanya_berkas_kode(args)
    jalur = argumen_untuk_cek_rahasia(tok)  # posisi setelah pola
    jalur = [j for j in jalur if not j.startswith("-")]
    menyasar_root = not jalur or any(j.rstrip("/\\") in (".", "..", "~", "", "*") or j.startswith(("..", "/", "~"))
                                     for j in jalur)
    pemilih = [a.partition("=")[2] or b for a, b in zip(args, args[1:] + [""]) if a.startswith("--inc")]
    menyasar_root = menyasar_root or bool(DR and any(map(DR.glob_menyasar_rahasia, pemilih)))  # `--include='.env*' KEY src` (1.8.0)
    if rekursif and not kecuali and menyasar_root:
        tanya("`grep -r` tidak menghormati .gitignore dan ikut membaca `.env`. Tambahkan `--exclude='.env*'` "
              "atau pakai `rg` (AGENTS.md 19C).")


def _pola_teks_biasa(a: str) -> bool:
    """Pola `git grep` sederhana seperti `def .*invoice`: hanya huruf, angka, spasi, `(`, `|`, `)`, dan `.*`; diawali huruf, berspasi
    sebelum `.*` pertama, dan ujungnya bukan ujung nama rahasia. Dibaca sebagai pola, jalur, atau glob ia tidak mengenai
    berkas rahasia, dan tidak pernah berupa opsi, jadi letak dan kutipnya tidak perlu ditebak (1.7.0; review r6 sampai r8,
    uji Pochi). Daftar putih: bentuk lain dinilai seperti 1.6.0."""
    if DR is None or not re.fullmatch(r"\w[\w (|)]*(?:\.\*[\w (|)]+)+", a) or " " not in a.partition(".*")[0]:
        return False
    ujung = a.lower().rpartition(".*")[2].strip()  # Windows membuang spasi di ujung nama
    if not ujung or any(DR.adalah_berkas_rahasia(k) for k in re.split(r"[ .*(|)]+", a.lower()) if k):
        return False
    akhiran = {e for c in DR._CONTOH_NAMA_RAHASIA for e in (c, os.path.splitext(c)[1]) if e}
    return not any(e in ujung or e.endswith(ujung) for e in akhiran)


def _pola_git_grep(args: list[str]) -> int:
    """Letak pola pada `git grep [opsi tanpa nilai] <pola> ..` bila hurufnya biasa, berspasi, dan satu-satunya wildcard-nya `.*` di awal
    atau sesudah spasi/kurung; 0 bila tidak pasti: ada `-e`/`-f` (argumen pertama jadi jalur), opsi bernilai, atau teksnya sebagai glob bisa
    mengenai nama rahasia (kutip sebagian `"kunci "*.pem` tidak terlihat di sini). Contoh: `git grep -c 'npm run .*'` (1.7.2).
    Di bash, `\\(`, `\\)`, `\\|` dinilai seperti tanda tanpa garis miringnya (1.11.1, laporan Sootea); di PowerShell `(..)` menjalankan isinya."""
    opsi = args[1:args.index("--")] if "--" in args else args[1:]
    if DR is None or any(re.match(r"-(?!-)[A-Za-z0-9]*[ef]|--(?:file|and|or|not|end)", a) for a in opsi):
        return 0
    for j, a in enumerate(args[1:], 1):
        if re.fullmatch(r"-[nliIcwohHEGPF]+|--(?:count|line-number|ignore-case|word-regexp|extended-regexp|perl-regexp|fixed-strings|files-with-matches)", a):
            continue
        bash = KONTEKS["pasti_bash"]
        a =re.sub(r"\\([()|])", r"\1", a) if bash else a
        if (" " not in a and (not bash or "(" not in a or "*(" in a)) or not re.fullmatch(r"[\w .*()|:=-]+", a) or a[0] == "-" or re.search(r"(?<=[^\s()|])\.\*|(?<!\.)\*", a):
            return 0
        kata = [k for k in re.split(r"[ *(|)]+", a) if k]
        nama = [a.replace(".*", "x"), a.replace(".*", ".x"), *(["." + k for k in kata] + kata if ".*(" in a else [])]  # `*(..)`: extglob
        ujung = re.split(r"[*)]", a)[-1].rstrip(" .").lower()
        akhiran = {e for c in DR._CONTOH_NAMA_RAHASIA for e in (c.lower(), os.path.splitext(c)[1].lower()) if e}
        return 0 if any(map(DR.adalah_berkas_rahasia, nama)) or (ujung and any(e in ujung or e.endswith(ujung) for e in akhiran)) else j
    return 0


def argumen_untuk_cek_rahasia(tok: list[str]) -> list[str]:
    """Buang argumen yang berupa teks/nilai, bukan berkas yang dibaca (mengurangi false positive)."""
    c = tok[0]
    args = tok[1:]
    if c in ("echo", "printf", "write-output", "write-host"):
        return []  # yang berbahaya hanya target pengalihan (diperiksa cek_pengalihan)
    if c == "git" and args:
        sub = args[0]
        if sub == "rm" and "--cached" in args:
            return []  # remediasi 19D: melepas berkas dari indeks tanpa membaca isinya
        if sub in ("commit", "tag", "notes", "stash"):
            hasil, lewati = [], False
            for a in args[1:]:
                if lewati:
                    lewati = False
                    continue
                # Hanya nilai -m/--message (teks pesan) yang dilewati. -F/--file/-t/--template adalah BERKAS yang
                # dibaca git ke dalam pesan, jadi diperiksa (1.4.2, laporan Databeat #1 1.4.1).
                if a in ("-m", "--message") or (a.startswith("-m") and len(a) > 2):
                    lewati = a in ("-m", "--message")
                    continue
                m_berkas = re.fullmatch(r"-[A-Za-z]*?[Ft](.+)", a) if not a.startswith("--") else None
                if m_berkas:
                    a = m_berkas.group(1)  # `-F.env`, `-sF.env`, `-t.env` (kluster pendek, review 1.4.2)
                hasil.append(a)
            return hasil
        if sub == "grep":
            j = _pola_git_grep(args)
            return [a for i, a in enumerate(args[1:], 1) if i != j and not _pola_teks_biasa(a)] + [
                m.group(1) for a in args[1:] for m in [re.match(r"-[A-Za-z]*?f(.+)", a)] if m]  # `-f<berkas pola>` menempel (1.7.1)
        if sub in ("log", "shortlog", "rev-list", "whatchanged"):
            # 1.4.1 butir 6: nilai --grep/--author/--committer adalah pola pesan/nama komit, bukan berkas.
            # Review 1.4.1 (dua putaran): HANYA bentuk menempel `--grep=<nilai>` tanpa `$`, backtick, `{`, `}` yang
            # dilewati (shell tidak memecahnya). Bentuk terpisah `--grep <nilai>` tetap diperiksa: opsi bernilai lain
            # (`--until --grep x`) dan glob tanpa kutip bisa menjadikan nilainya jalur. Sesudah `--`: semua jalur.
            hasil = []
            for j, a in enumerate(args[1:], 1):
                if a in ("--", "--end-of-options"):
                    hasil.extend(args[j:])
                    break
                # Putaran 3: daftar putih karakter (tanpa < > ( ) , ; | & $ ` { } dll.), gagal-tertutup.
                if re.fullmatch(r"--(?:grep|author|committer)=[A-Za-z0-9 .*+?^\[\]=:/@_-]*", a):
                    continue
                hasil.append(a)
            return hasil
    if c in ("grep", "egrep", "fgrep", "rg", "ag", "findstr", "select-string", "sls"):
        hasil, pola_diambil, lewati, berkas = [], False, False, False
        for a in args:
            if lewati:
                lewati = False
                continue
            if berkas:
                hasil.append(a); berkas = False
                continue
            al = a.lower()
            if c in ("select-string", "sls") and al in ("-path", "-literalpath"):
                berkas = True  # nilai sesudahnya adalah BERKAS (review 7, SEDANG-2)
                continue
            if al in ("-e", "--regexp", "-f", "--file", "-pattern"):
                lewati, pola_diambil = True, True
                continue
            if a.startswith("-"):
                continue
            if not pola_diambil:
                pola_diambil = True
                continue
            hasil.append(a)
        return hasil
    # `find` sengaja TIDAK dikecualikan (review 1.4.2): di Windows `find` bisa menjadi find.exe (jalur, PATH, fungsi,
    # hash) yang membaca ISI berkas sesudah `-name`. Salah tolak `find -name '.env*'` diselesaikan di 1.5.0.
    if c in ("docker", "docker-compose", "podman"):
        hasil, lewati = [], False
        for a in args:
            if lewati:
                lewati = False
                continue
            if a == "--env-file":
                lewati = True
                continue
            if a.startswith("--env-file="):
                continue
            hasil.append(a)
        return hasil
    return args


def pisah_skrip(tok: list[str]) -> tuple[list[str], list[str]]:
    """Untuk sed/awk: pisahkan SKRIP (ekspresi, mis. `s|/.*||`) dari argumen berkas. Skrip hanya diperiksa terhadap
    NAMA berkas rahasia literal (`sed 'r .env'`, `getline < ".env"` tetap tertangkap), bukan pola glob, karena regex
    di skrip bukan glob shell (positif palsu dari Pochi, 24 Nov 2026). `-f <berkas>` tetap diperiksa penuh."""
    c = tok[0]
    if c not in ("sed", "gsed", "awk", "gawk", "mawk", "nawk"):
        return tok[1:], []
    args, skrip, lewati_e, lewati_f, ada_e = [], [], False, False, False
    for a in tok[1:]:
        if lewati_e:
            skrip.append(a); lewati_e = False
            continue
        if lewati_f:
            args.append(a); lewati_f = False
            continue
        if a in ("-e", "--expression"):
            lewati_e, ada_e = True, True
            continue
        if a.startswith("--expression="):
            skrip.append(a.split("=", 1)[1]); ada_e = True
            continue
        if a in ("-f", "--file") or (c != "sed" and a in ("-v", "-F")):
            if a in ("-v", "-F"):
                lewati_e = True  # awk -v var=nilai: teks, bukan berkas
            else:
                lewati_f, ada_e = True, True
            continue
        if a.startswith("-") and a != "-":
            continue
        if not ada_e and not skrip:
            skrip.append(a)  # argumen non-opsi pertama = skrip
            continue
        args.append(a)
    return args, skrip


# Menyebut nama berkas/folder rahasia tanpa isinya (1.7.2): `git log --oneline -- deploy/secrets`, `Get-ChildItem deploy/secrets`
# disamakan dengan `ls`. Berlaku hanya bila keluaran seluruh perintah tidak bisa sampai ke pembaca (`_hanya_menampilkan`).
KONTEKS = {"menampilkan": False, "isi_temp": set(), "keluaran_dipakai": False, "nama_saja": False, "cmd": True,
           "heredoc_shell": False, "pasti_bash": False}
_PIPA_TAMPIL = {"head", "tail", "wc", "sort", "uniq", "cat", "grep", "egrep", "cut", "tr", "column", "nl", "select-object", "select", "sort-object",
                "measure-object", "measure", "format-table", "format-list", "format-wide", "ft", "fl", "out-string", "out-host"}
_GIT_RINGKAS = re.compile(r"--(?:stat|shortstat|numstat|name-only|name-status|summary|dirstat|quiet)(?:=\S*)?")
_GIT_TANPA_ISI = re.compile(
    r"--(?:oneline|all|follow|abbrev-commit|no-color|decorate|graph|reverse|count|no-merges|merges|first-parent|no-patch|cached|staged|"
    r"date-order|topo-order|no-renames|no-decorate)|--(?:abbrev|branches|tags|remotes|format|pretty|date|decorate|max-count|skip|since|after|until|before|"
    r"author|committer|grep|diff-filter)(?:=.*)?|-(?:s|i|E|\d+|n\d*|[SG].*)|" + _GIT_RINGKAS.pattern, re.DOTALL)


def _hanya_menampilkan(cmd: str) -> bool:
    ps = ALAT["nama"] == "PowerShell"
    if re.search(r"\$\(|`|[<>]\(|\b(?:bash|sh|zsh|dash|ksh|fish|pwsh|powershell|cmd|eval|source|iex|invoke-expression|xargs|parallel)\b", cmd, re.I):
        return False
    if ps:
        cmd = re.sub(r"\(([^(){}$&<>@#`;\n]*)\)\.(?:Count|Length|Name|LastWriteTime)\b(?!\s*\()", r"\1", cmd, flags=re.I)  # `(Get-ChildItem x).Count` (1.7.3)
        samar = _TEKS_KUTIP["PowerShell"].sub(lambda m: "'" * len(m.group(0)), cmd)
        if re.search(r"[(){}$&<@#]", samar):
            return False
    else:  # komentar `# don't` tidak boleh menyembunyikan pipa sesudahnya
        dibaca = _samaran(cmd)
        if dibaca is None:
            return False
        samar = dibaca[0]
    tujuan = [(m.group(1) or "").lower() for m in re.finditer(r"\|(?!\|)(?<!\|\|)\s*([\w-]+)?", samar)]
    return all(t in _PIPA_TAMPIL and not (ps and t == "cat") for t in tujuan)  # `cat` di PowerShell = Get-Content


def _git_tanpa_isi(tok: list[str]) -> bool:
    """`git log|rev-list|diff` yang semua opsinya dikenal dan tidak mencetak isi berkas (`--oneline`, `--stat`, `-S`). `-p`, `-L`, dan opsi
    lain = False."""
    i = 1
    while i < len(tok) and tok[i] in ("-C", "--no-pager", "-P"):
        i += 2 if tok[i] == "-C" else 1
    if i >= len(tok) or tok[i] not in ("log", "shortlog", "rev-list", "whatchanged", "diff"):
        return False
    args = tok[i + 1:]
    opsi_ = args[:args.index("--")] if "--" in args else args
    # Nilai opsi yang menyebut nama rahasia (`--grep=a,.env`, `--grep=a(gc('.env'))`) dinilai seperti biasa
    return all(a[:1] != "-" or (_GIT_TANPA_ISI.fullmatch(a) and not _nilai_rahasia([a.partition("=")[2]])) for a in opsi_) and not any(
        re.search(r"[$`{}()]", a) for a in opsi_) and (tok[i] != "diff" or any(map(_GIT_RINGKAS.fullmatch, opsi_)))


_JS_MODUL_BERKAS = re.compile(r"(?:\bimport\s[\w\s{},*]{1,200}?\sfrom\s*|\brequire\(\s*)(['\"])(?:node:)?(?:fs|path|os|url|util)(?:/promises)?\1\)?|"
                              r"\bprocess\.argv\b")
_TEKS_JS = re.compile(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|`(?:[^`\\]|\\.)*`", re.DOTALL)


# Keluaran skrip menjadi masukan perintah lain: `python .. | xargs cat`, `| while read f`, `| bash`, `cat $(python ..)`
_KELUARAN_DIPAKAI = re.compile(r"\bxargs\b|(?<!\|)\|&?(?!\|)\s*(?:[({]\s*)?(?:(?:/[\w./-]*/)?env\s+)?(?:/[\w./-]*/)?(?:parallel|foreach|%|while|for|mapfile|readarray|read|(?:ba|z|da)?sh|source|\.|tee|node|python[\d.]*|perl|ruby)\b|\|\s*%|"
                               r"(?:\$\(|`|<\()\s*(?:\w+=\S*\s+)*(?:env\s+)?(?:/[\w./-]*/)?(?:python[\d.]*|py|node)\b", re.I)


_POLA_JS = re.compile(r"\.(?:match|matchAll|replace|replaceAll|search|split)\(\s*(/(?:[^/\\\n\[]|\\.|\[(?:[^\]\\\n]|\\.)*\])+/[a-z]*)")


def _js_murni(kode: str) -> bool:
    """Kode Node yang tidak bisa mendaftar berkas atau menjalankan perintah. `$(` dijalankan shell sebelum node; nama yang diimpor
    (`globSync as g`) dicari di kode utuh, bukan `sisa`."""
    sisa = _JS_MODUL_BERKAS.sub("", kode)
    return not ("$(" in kode or _JS_MENJALANKAN.search(sisa) or re.search(r"glob|readdir|opendir", kode, re.I) or re.search(r"[\w)\]]\s*\[\s*['\"`]", sisa))


def _pola_js_saja(kode: str) -> set[str]:
    """`.*?` yang HANYA muncul di pola `s.match(/../)` dan sejenisnya pada kode Node yang tidak mendaftar berkas (1.8.1)."""
    if KONTEKS["keluaran_dipakai"] or re.search(r"\.source\b", kode) or not _js_murni(kode):
        return set()
    pisah = r"[\s;|&<>()=,'\"`]+"
    return {b for p in _POLA_JS.findall(kode) for b in re.split(pisah, p) if re.fullmatch(r"[/^]?\.[*+]\??(?:[/$][a-z]{0,3})?", b)} - set(
        re.split(pisah, _POLA_JS.sub(" ", kode)))


def _tebal_markdown(kode: str, js: bool) -> set[str]:
    """`.**` di tengah kalimat (`**Judul (ket).** isi`) = tebal Markdown, bukan glob, bila kodenya tidak bisa mendaftar berkas atau menjalankan
    perintah (Python: sudah dipastikan pemanggil). Teks satu kata dan argumen pembuka berkas tetap dibaca sebagai glob (1.8.0)."""
    if ".**" not in kode or KONTEKS["keluaran_dipakai"]:
        return set()
    if js:
        if not _js_murni(kode):
            return set()
        kalimat = [(m.group(0), re.search(r"(?:read|open|copy|cp)\w*\(\s*$", kode[max(0, m.start() - 60):m.start()], re.I)) for m in _TEKS_JS.finditer(kode)]
        if sum(k.count(".**") for k, _ in kalimat) != kode.count(".**"):
            return set()
    else:
        pohon = ast.parse(kode)
        dibuka = {id(k) for n in ast.walk(pohon) if isinstance(n, ast.Call) and re.fullmatch(r"open|\w*path", str(getattr(n.func, "id", getattr(n.func, "attr", ""))), re.I)
                  for a in (*n.args, *n.keywords) for k in ast.walk(a)}
        kalimat = [(n.value, id(n) in dibuka) for n in ast.walk(pohon) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    return {".**", ".***"} if all(re.search(r"\s", k) and not buka for k, buka in kalimat if ".**" in k) else set()


def _pola_re_saja(kode: str) -> set[str]:
    """`.*?` yang HANYA muncul sebagai teks pola `re.sub(r'..', ..)` adalah regex, juga bila skripnya mendaftar berkas biasa
    (`glob.glob('dist/*.html')`). Muncul di tempat lain, atau ada pola yang memilih nama rahasia: tidak ada yang dikecualikan (1.8.0, laporan
    Spectrack dan Sootea)."""
    if "$(" in kode or "`" in kode or not kode.isascii() or not re.search(r"\bre\.\w+\(", kode) or re.search(
            r"[gs]etattr|attrgetter|methodcaller|globals|locals|vars\(|__(?!(?:name|file|init|main|doc)__)(?<!__name__)(?<!__file__)(?<!__init__)"
            r"(?<!__main__)(?<!__doc__)|\bsys\.modules\b|\bimport[^\n]*\bmodules\b|(?:def|class|as) +re\b", kode) or pola_memilih_rahasia(kode):
        return set()
    kode = kode.replace("\r\n", "\n").replace("\r", "\n")  # letak baris `ast`
    awal_baris = [0]
    for b in kode.split("\n"):
        awal_baris.append(awal_baris[-1] + len(b) + 1)
    potong, pohon = [], ast.parse(kode)  # terurai: sudah dipastikan `pola_memilih_rahasia`
    # `args.pattern` hanya dikecualikan bila `args` berasal dari argparse atau parameter fungsi, bukan `args = re.compile(..)` (1.9.0)
    dari_argparse = sum(isinstance(n, ast.Assign) and [getattr(t, "id", "") for t in n.targets] == ["args"] and isinstance(n.value, ast.Call)
                        and getattr(n.value.func, "attr", "") == "parse_args" for n in ast.walk(pohon))
    args_lain = sum(isinstance(n, ast.Name) and n.id == "args" and not isinstance(n.ctx, ast.Load) for n in ast.walk(pohon)) != dari_argparse
    for n in ast.walk(pohon):
        if (isinstance(n, ast.Name) and n.id == "re" and not isinstance(n.ctx, ast.Load)) or (isinstance(n, ast.arg) and n.arg == "re") or (
                isinstance(n, ast.alias) and n.asname == "re" and n.name != "re") or (
                isinstance(n, ast.ImportFrom) and any(a.name in ("re", "*") for a in n.names)) or (
                isinstance(n, ast.Attribute) and (n.attr == "pattern" and (args_lain or getattr(n.value, "id", "") != "args") or not isinstance(n.ctx, ast.Load))):
            return set()  # `re` diganti isinya, atau teks polanya dibaca lagi
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id == "re" and n.args \
                and n.func.attr in ("sub", "subn", "match", "fullmatch", "search", "findall", "finditer", "split", "compile") \
                and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
            p = n.args[0]
            potong.append((awal_baris[p.lineno - 1] + p.col_offset, awal_baris[p.end_lineno - 1] + p.end_col_offset))
    luar, akhir = "", 0
    for a, b in sorted(potong):
        luar, akhir = luar + kode[akhir:a] + " ", b
    pisah = r"[\s;|&<>()=,'\"`]+"
    return {b for x, y in potong for b in re.split(pisah, kode[x:y]) if re.fullmatch(r"\^?\.[*+]\??\$?", b)} - set(re.split(pisah, luar + kode[akhir:]))


_OPSI_BERNILAI = {"rg": "efgmABCMEjrtTd", "ag": "GgmABC"}  # huruf opsi pendek yang mengambil nilai; lainnya: grep


def _sasaran_pencari(tok: list[str]) -> list[str]:
    """Berkas yang tidak terlihat oleh `argumen_untuk_cek_rahasia`: argumen pertama bila polanya sudah diberi lewat opsi (`grep a.md -e KATA`,
    `grep --regexp=KATA a.md`, `findstr -C:KATA a.md`), nilai pemilih berkas (`rg -g`, `--include`), dan daftar `-Path a, b` (1.8.0, laporan Databeat)."""
    c, args = tok[0], tok[1:]
    if c not in ("grep", "egrep", "fgrep", "rg", "ag", "findstr", "select-string", "sls"):
        return []
    if c == "rg" and _rg_mendaftar(args):
        return []  # hanya mendaftar nama berkas (1.8.1)
    hasil, posisi, pola, i = [], [], False, 0

    def nilai(menempel: str) -> list[str]:  # nilai opsi; PowerShell: daftar berkoma bisa terpecah menjadi beberapa kata
        nonlocal i
        isi = [menempel] if menempel else args[i:i + 1]
        i += not menempel
        while c in ("select-string", "sls") and isi and i < len(args) and (isi[-1].endswith(",") or args[i].startswith(",")):
            isi.append(args[i])
            i += 1
        return isi

    while i < len(args):
        a = args[i]
        i += 1
        if c == "findstr":
            if re.match(r"[-/]{1,2}[a-z]*[cg]:", a, re.I):
                pola = True
            elif a[:1] != "-":
                posisi.append(a)
        elif c in ("select-string", "sls"):
            m = re.fullmatch(r"-([a-z]+)(?::(.*))?", a, re.I | re.DOTALL)
            nama = m[1].lower() if m else ""
            if not m:
                posisi.append(a)
            elif nama in ("path", "pspath", "psp", "lp") or (len(nama) > 1 and "literalpath".startswith(nama)) or (len(nama) > 2 and "include".startswith(nama)):
                hasil += nilai(m[2] or "")
            elif len(nama) > 3 and "pattern".startswith(nama):
                pola = True
                nilai(m[2] or "")
            elif len(nama) > 2 and "exclude".startswith(nama):
                nilai(m[2] or "")
        elif a == "--":
            posisi += args[i:]
            break
        elif a.startswith("--"):
            nama, sama, isi = a.partition("=")
            if (nama.startswith("--reg") and "--regexp".startswith(nama)) or nama == "--file":
                pola = True
                hasil += [x for x in ([isi] if sama else nilai("")) if nama == "--file"]
            elif nama in ("--glob", "--iglob", "--type-add"):
                hasil += [isi if sama else "".join(nilai(""))]
            elif nama.startswith("--inc") and "--include".startswith(nama):  # glob luas (`.env*`, `.*`) ditanyakan cek_grep_rekursif
                hasil += [x for x in ([isi] if sama else nilai("")) if DR.adalah_berkas_rahasia(x)]
            elif nama.startswith("--exclude") and not sama:
                i += 1
        elif a.startswith("-") and a != "-":
            for k, huruf in enumerate(a[1:], 2):
                if huruf in _OPSI_BERNILAI.get(c, "efmABCdD"):
                    isi = nilai(a[k:])
                    pola = pola or huruf in "ef"
                    hasil += [x.lstrip("=") for x in isi if huruf == "f" or (huruf == "g" and c == "rg")]
                    break
        else:
            posisi.append(a)
    return [x for x in hasil + (posisi if pola else []) if x and x[0] != "!"]  # `-g '!.env*'` justru mengecualikan


def cek_rahasia_shell(tok: list[str]):
    if not DR or not tok:
        return
    tok = _tanpa_pola_ps(buang_skrip_sed_aman(tok))
    ps = ALAT["nama"] == "PowerShell"
    if KONTEKS["menampilkan"] and ((ps and tok[0] in ("get-childitem", "gci", "get-item", "gi")) or (tok[0] == "git" and _git_tanpa_isi(tok))):
        return
    if ps:  # `Test-Path x` hanya memeriksa keberadaan; argumen lain (`Test-Path a (gc x)`) tetap dinilai
        for j in range(len(tok) - 1, -1, -1):
            if tok[j].lower().lstrip("({!") == "test-path" and (  # `Select-String test-path .env`: teks yang dicari, bukan perintah
                    j == 0 or tok[j][0] in "({!" or tok[j - 1][-1:] in ("(", "{", "!", "=") or tok[j - 1].lower() in ("-not", "-and", "-or", "return")):
                k = j + 1 + (tok[j + 1:j + 2] != [] and tok[j + 1].lower() in ("-path", "-literalpath"))
                tok = [*tok[:k], *tok[k + 1:]]
    perintah = tok[0]
    if perintah == "git" and len(tok) > 1:
        perintah = f"git-{tok[1]}"
    if perintah in PEMBACA_AMAN_RAHASIA:
        return
    disebut = []
    args_cek = argumen_untuk_cek_rahasia(tok)
    args_cek += [a for a in _sasaran_pencari(tok) if a not in args_cek]
    skrip_teks: list[str] = []
    if tok[0] in ("sed", "gsed", "awk", "gawk", "mawk", "nawk"):
        args_cek, skrip_teks = pisah_skrip(tok)
    if perintah in ("ssh", "scp", "sftp"):
        # Kunci identitas `-i <kunci>` dipakai ssh; isinya tidak dibaca agent (dari Databeat, 24 Nov 2026). Hanya nilai
        # berbentuk berkas KUNCI (*.pem, *.key, id_rsa*, id_ed25519*, bukan .pub) yang dilewati; token lain tetap
        # diperiksa (`scp -i k.pem k.pem host:` tetap ditolak). Perintahnya sendiri tetap ASK (cek_jarak_jauh).
        def _kunci(v: str) -> bool:
            n = v.replace("\\", "/").rsplit("/", 1)[-1].lower()
            return bool(re.fullmatch(r"[^$`%{}]+\.(pem|key)|id_(rsa|ed25519)[^/$`%{}]*", n)) and not n.endswith(".pub")
        bersih, lewati = [], False
        for a in args_cek:
            if lewati:
                lewati = False
                if _kunci(a):
                    continue
            elif a == "-i":
                lewati = True
                continue
            elif a.startswith("-i") and len(a) > 2:
                if _kunci(a[2:]):
                    continue
                a = a[2:]  # `-i.env`: periksa nilainya sebagai jalur
            bersih.append(a)
        args_cek = bersih
    if re.fullmatch(r"(python[\d.]*|py)(\.exe)?", os.path.basename(tok[0]).lower()):
        for i_arg, a in enumerate(args_cek[:-1]):
            if re.fullmatch(r"-[A-Za-z]*c", a):
                kode_baru, pola_re = pisah_pola_re(args_cek[i_arg + 1])
                if pola_re:  # pola regex: hanya diperiksa terhadap NAMA berkas rahasia (seperti skrip sed)
                    args_cek = [*args_cek[:i_arg + 1], kode_baru, *args_cek[i_arg + 2:]]
                    # dipecah pada semua tanda regex agar `(?:.env)` tetap terbaca sebagai nama (review R1)
                    # dan jalur utuhnya (`~/.aws/credentials`), karena daftar rahasia juga memuat jalur (review R1-1.5.1)
                    skrip_teks = skrip_teks + [b for p in pola_re for b in (
                        *_nama_di_pola(p), *(x for x in re.split(r"[^\w./~-]+", p) if "/" in x))]
                break
    teks = " ".join(args_cek)
    if re.search(r"[<>]", tok[0]) or re.search(r"::|\(", tok[0]):  # `[IO.File]::ReadAllText('.env')` (review 7)
        teks = tok[0] + " " + teks
    # Kode Python di argumen `-c`: `.*`, `.*?`, `.+` di DALAM kode itu hampir selalu pola regex, bukan glob (shell tidak
    # mengembangkan glob di dalam string berkutip). Pengecualian SEMPIT (laporan pilot 1.4.0 dan dua putaran uji bundle
    # Pochi/Databeat): hanya python, hanya teks kode sesudah `-c`, hanya bila kode memakai modul `re`, dan tidak memanggil
    # shell, tidak mendaftar berkas, tidak menyamarkan pemanggilan. Argumen lain (mis. `.*` sebagai berkas) dan bahasa
    # lain (perl/ruby/node/php) diperiksa seperti biasa. Nama berkas rahasia yang disebut langsung tetap ditolak.
    nama_perintah = os.path.basename(tok[0]).lower()
    kode_aman, idx_kode = "", -1
    if re.fullmatch(r"(python[\d.]*|py)(\.exe)?", nama_perintah):
        for i_arg, a in enumerate(args_cek[:-1]):
            if re.fullmatch(r"-[A-Za-z]*c", a):
                kode = args_cek[i_arg + 1]
                if "$(" not in kode and "`" not in kode and _py_murni(kode) and not pola_memilih_rahasia(kode):  # 1.7.2
                    kode_aman, idx_kode = kode, i_arg + 1
                elif (re.search(r"\bre\.(sub|subn|match|fullmatch|search|findall|finditer|split|compile)\s*\(", kode)
                        and "$(" not in kode and "`" not in kode  # substitusi perintah shell (uji putaran 3 Databeat)
                        and kode.isascii()  # review 1.4.1: Python menormalkan nama pengenal (NFKC), mis. `system` huruf lebar penuh
                        and not re.search(r"system|popen|subprocess|shell|exec|spawn|pty|getoutput|getattr|__import__|"
                                          r"importlib|eval|vars|globals|locals|__dict__|__builtins__|ctypes|attrgetter|methodcaller|"
                                          r"glob|listdir|scandir|walk|iterdir|argv|fnmatch|pathlib|Path",
                                          kode, re.IGNORECASE)
                        and not pola_memilih_rahasia(kode)):  # review 1.6.0 putaran 4
                    kode_aman, idx_kode = kode, i_arg + 1
                break
    bagian_aman: set[str] = set()
    if kode_aman:
        bagian_aman = {b for b in re.split(r"[\s;|&<>()=,'\"`]+", kode_aman)
                       if re.fullmatch(r"[/^]?\.[*+]\??(?:[/$]?[a-z]{0,3}|\\)", b)} | _tebal_markdown(kode_aman, js=False)
    elif re.fullmatch(r"(python[\d.]*|py)(\.exe)?", nama_perintah):
        idx_kode = next((i for i, a in enumerate(args_cek) if i and re.fullmatch(r"-[A-Za-z]*c", args_cek[i - 1])), -1)
        bagian_aman = _pola_re_saja(args_cek[idx_kode]) if idx_kode > 0 else set()
    elif nama_perintah in ("node", "node.exe"):
        idx_kode = next((i for i, a in enumerate(args_cek) if i and args_cek[i - 1] in ("-c", "-e")), -1)
        langsung = idx_kode > 0 and args_cek[idx_kode - 1] == "-e" and "`" in args_cek[idx_kode]  # backtick di `-e "..."` milik shell
        bagian_aman = _tebal_markdown(args_cek[idx_kode], js=True) if idx_kode > 0 and not langsung else set()
        if idx_kode == 1 and not langsung:  # tanpa opsi lain: `node -r ./x.js -e ..` memuat kode yang tidak terlihat
            bagian_aman |= _pola_js_saja(args_cek[1])
    # Token yang sama di luar kode (mis. `.*` sebagai argumen berkas) tidak ikut dikecualikan.
    bagian_lain = set(re.split(r"[\s;|&<>()=,'\"`]+", " ".join(args_cek[:idx_kode] + args_cek[idx_kode + 1:])))
    bagian_aman -= bagian_lain
    semua_bagian = re.split(r"[\s;|&<>()=,'\"`]+", teks)
    if _EKSPANSI_KOSONG.search(teks):  # 1.4.1 (B1 varian): `cat .e$()nv`; bagian TAMBAHAN, yang lama tetap diperiksa
        semua_bagian += re.split(r"[\s;|&<>()=,'\"`]+", _EKSPANSI_KOSONG.sub("", teks))
    if "[=" in teks:  # kelas ekuivalen glob `.[[=e=]]nv` terpotong pada `=` (review R2); bagian TAMBAHAN
        semua_bagian += [b for b in re.split(r"[\s;|&<>(),'\"`]+", teks) if "[=" in b]
    if re.search(r"[+@?*!]\(", teks):  # extglob `.+(e)nv` terpotong pada `(` (review R2 S6); bagian TAMBAHAN
        semua_bagian += [b for b in re.split(r"[\s;&<>,'\"`]+", teks) if re.search(r"[+@?*!]\(", b)]
    # Folder yang justru DILEWATI (`--exclude deploy/secrets`, `find -path x -prune`) bukan sasaran, kecuali disebut lagi (1.7.1)
    lewat = [a.split("=", 1)[1] for a in tok if re.match(r"--exclude(-dir)?=", a)] + [
        b for j, (a, b) in enumerate(zip(tok, tok[1:])) if a in ("--exclude", "--exclude-dir") or (
            a in ("-path", "-wholename", "-name") and "-prune" in tok and re.match(  # juga `\( -path a -o -path b \) -prune -o`
                r"(?:(?:-o|-or) -(?:path|name|wholename|type) \S+ )*(?:\\?\) )?-prune (?:\\?\) )?(?:-o|-or) ", " ".join(tok[j + 2:])))] + [
        s for a, b, s in zip(tok, tok[1:], tok[2:]) if a in ("-not", "!") and b in ("-path", "-wholename", "-name")]
    dilewati = {x for x in lewat if semua_bagian.count(x) == lewat.count(x)}
    bukan_pembaca = perintah in ("git-grep", "mkdir", "md", "du", "tree", "chmod") or (  # `gh repo create --source` mengunggah foldernya
        perintah == "gh" and not any(a == "-s" or a.startswith("--source") for a in tok))
    for bagian in dict.fromkeys(semua_bagian):  # bagian sama diperiksa sekali (waktu; 1.5.0 A)
        if not bagian:
            continue
        if bagian in bagian_aman or (bagian in dilewati and DR.adalah_folder_rahasia(re.sub(r"/\*+$", "", bagian))):
            continue
        kandidat = [bagian]
        if ":" in bagian and not re.match(r"^[A-Za-z]:[\\/]", bagian):
            kandidat.append(bagian.rsplit(":", 1)[1])  # <rev>:<path>, mis. HEAD:.env
        if "${" in bagian:  # nilai bawaan `${X:-.env}` (uji bundle 1.4.0 putaran 4)
            kandidat.extend(b.lstrip("-=?+") for b in re.split(r"[{}:$]+", bagian) if b.strip("-=?+"))
        if "$" in bagian:  # 1.4.1 (B1): `$'.env'` dan `.env$()` sampai di sini sebagai `$.env`/`.env$`
            kandidat.append(bagian.replace("$", ""))
        for k in kandidat:
            if DR.adalah_berkas_rahasia(k) or DR.glob_menyasar_rahasia(k) or (
                    not bukan_pembaca and DR.adalah_folder_rahasia(k) and (
                        "/" in k or "\\" in k or any(os.path.isdir(os.path.join(b, k)) for b in CWD_KANDIDAT or [ROOT]))):
                # Folder rahasia proyek disebut tanpa berkasnya (`cp -r deploy/secrets x`; 1.7.1, laporan Databeat). Nama satu
                # kata (`kubectl get secrets`) hanya dihitung bila foldernya memang ada. `ls`/`test` tetap lolos di atas.
                disebut.append(bagian)
                break
    for bagian in re.split(r"[\s;|&<>()=,'\"`]+", " ".join(skrip_teks)):
        if bagian and DR.adalah_berkas_rahasia(bagian.lstrip("/").rsplit("/", 1)[-1] if bagian.startswith("/") else bagian):
            disebut.append(bagian)
    if disebut:
        tolak(f"Perintah menyentuh berkas rahasia ({', '.join(sorted(set(disebut)))}). Membaca, menyalin, menulis, "
              "atau mencetak isi berkas di daftar rahasia dilarang, termasuk lewat glob atau `<rev>:<path>` "
              "(AGENTS.md 19C). " + SARAN_SEBUT)


def cek_jarak_jauh(tok: list[str]):
    """ssh/scp/sftp = ASK (AgentForge 1.1, keputusan User 24 Nov 2026): scp/sftp dapat menulis di server, dan stack uji
    serta produksi bisa satu VM dengan pengguna yang sama, jadi pagar kit tidak bisa membedakannya. Lolos otomatis
    untuk perintah baca-saja hanya lewat daftar putih proyek di `.claude/hooks/pagar_proyek.py`."""
    if tok and tok[0] in ("ssh", "scp", "sftp"):
        raise Keputusan("ask", f"`{tok[0]}` bekerja di server jarak jauh (dapat menulis di sana); butuh ACC User. "
                        "Daftar putih baca-saja hanya lewat `.claude/hooks/pagar_proyek.py`.", KODE_JARAK_JAUH)


def perintah_tunggal(data: dict) -> bool:
    """Penanda baca-saja hanya berlaku untuk SATU perintah utuh: tanpa pemisah (; & | baris baru), substitusi,
    pengalihan, atau heredoc. Mencegah `ssh host uptime && <perintah lain>` ikut lolos bersama penanda."""
    cmd = str((data.get("tool_input") or {}).get("command") or "")
    if re.search(r"[;&|\n\r`<>]|\$\(", cmd):
        return False
    try:
        return len(pecah_segmen(cmd)) == 1
    except Exception:
        return False


def jalankan_pagar_proyek(data: dict, kumpulan: list[Keputusan]) -> list[Keputusan]:
    """Jalankan `.claude/hooks/pagar_proyek.py` bila ada, sesuai kontrak di atas. Masukan stdin: payload hook + kunci
    `keputusan_kit` (daftar {jenis, kode, alasan}). Keluaran: exit 2 = tolak (alasan di stderr); exit 0 dengan stdout
    kosong = tidak menambah apa pun; exit 0 dengan JSON {"tambah": [{"jenis": "deny"|"ask", "alasan": ...}],
    "penanda": "allow-ssh-bacasaja"} = tambah keputusan dan/atau minta pelonggaran ASK jarak-jauh."""
    jalur = Path(ROOT) / ".claude" / "hooks" / PAGAR_PROYEK
    if not jalur.is_file():  # kit sudah menolak pun tetap dijalankan: larangan proyek ikut tampil (1.7.4, laporan Pochi)
        return kumpulan
    if not jalur.stat().st_size:  # berkas kosong berjalan tanpa galat = pagar proyek mati diam-diam (1.7.1)
        return kumpulan + [Keputusan("deny", f"{PAGAR_PROYEK} kosong; perintah ditahan. Pulihkan isinya dari Git, atau hapus "
                                             "berkasnya bila proyek tidak memakai pagar tambahan (oleh User).")]
    masukan = dict(data)
    masukan["keputusan_kit"] = [{"jenis": k.jenis, "kode": k.kode, "alasan": k.alasan} for k in kumpulan]
    try:
        import time as _time
        sisa = TENGGAT_DETIK - 0.5 - (_time.monotonic() - ANAK["mulai"]) if ANAK["ya"] else 10
        if any(k.jenis == "deny" for k in kumpulan):  # sudah ditolak: sisakan 1 detik supaya alasan kit sempat tercetak (1.8.0)
            sisa -= 1
            if sisa <= 0:
                return kumpulan
        # `-s`: hanya folder paket pengguna yang dimatikan; paket terpasang dan berkas di sebelahnya tetap bisa diimpor (1.11.0)
        r = subprocess.run([sys.executable, "-s", str(jalur)], input=json.dumps(masukan, ensure_ascii=False).encode("utf-8"),
                           capture_output=True, timeout=max(0.5, sisa), cwd=ROOT)
    except Exception as e:  # fail-closed
        return kumpulan + [Keputusan("deny", f"{PAGAR_PROYEK} galat ({type(e).__name__}); perintah ditahan.")]
    galat = r.stderr.decode("utf-8", "replace").strip()[:1000]  # `Boleh:` sesudah alasan panjang tidak ikut terpotong (1.7.3)
    if r.returncode == 2:
        return kumpulan + [Keputusan("deny", f"{PAGAR_PROYEK}: {galat or 'ditolak pagar proyek.'}")]
    if r.returncode != 0:
        return kumpulan + [Keputusan("deny", f"{PAGAR_PROYEK} galat (exit {r.returncode}): {galat}; perintah ditahan.")]
    keluaran = r.stdout.decode("utf-8", "replace").strip()
    if not keluaran:
        return kumpulan
    try:
        hasil = json.loads(keluaran)
        if not isinstance(hasil, dict):
            raise ValueError("bukan objek")
    except Exception:
        return kumpulan + [Keputusan("deny", f"{PAGAR_PROYEK}: keluaran bukan JSON objek yang sah; perintah ditahan.")]
    if not isinstance(hasil.get("tambah"), (list, type(None))):
        return kumpulan + [Keputusan("deny", f"{PAGAR_PROYEK}: `tambah` harus list, bukan {type(hasil['tambah']).__name__}; perintah ditahan.")]
    tambah = [Keputusan(t["jenis"], f"{PAGAR_PROYEK}: {t.get('alasan') or 'tanpa alasan'}")
              for t in (hasil.get("tambah") or []) if isinstance(t, dict) and t.get("jenis") in ("deny", "ask")]
    kumpulan = kumpulan + tambah
    if hasil.get("penanda") == PENANDA_PROYEK_SSH and kumpulan and perintah_tunggal(data) and \
            all(k.jenis == "ask" and k.kode == KODE_JARAK_JAUH for k in kumpulan):
        return []  # hanya ASK jarak-jauh yang tersisa dan proyek menyatakan baca-saja: lolos
    return kumpulan


# ---------------------------------------------------------------------------
# Lapisan kata shell (1.5.0 A, opsi B)
# ---------------------------------------------------------------------------
# Kata dibaca SEPERTI SHELL membacanya: kutip dibuang, escape dan $'..' didekode, ekspansi yang pasti kosong dibuang,
# brace diekspansi. Bagian yang baru diketahui saat jalan (variabel, substitusi) ditandai dinamis. Lapisan ini hanya
# MENAMBAH putusan (monoton): pemeriksaan lama tetap berjalan pada teks dan token aslinya.
# Satu kata = daftar bagian (teks, jenis): "q" literal berkutip/ter-escape, "u" literal tanpa kutip (glob dan brace
# aktif), "d" dinamis (teks = ekspresi aslinya).
KUTIP_TIPO_1 = "\u2018\u2019\u201a\u201b"
KUTIP_TIPO_2 = "\u201c\u201d\u201e"
BATAS_EKSPANSI_BRACE = 64  # varian kata dinamis per perintah
BATAS_KATA_BRACE = 256  # hasil ekspansi brace penuh per kata
BATAS_PANJANG_BRACE = 16384  # total karakter hasil ekspansi brace per kata
BATAS_SARANG_BRACE = 32  # kedalaman brace bersarang yang diekspansi
KATA_KUNCI_SHELL = {"if", "then", "do", "else", "elif", "while", "until", "!", "time", "{", "}", "fi", "done",
                    "esac"}
_PS_ESC = {"0": "\x00", "a": "\a", "b": "\b", "e": "\x1b", "f": "\f", "n": "\n", "r": "\r", "t": "\t",
           "v": "\v"}
_ANSI_C = {"a": "\a", "b": "\b", "e": "\x1b", "E": "\x1b", "f": "\f", "n": "\n", "r": "\r", "t": "\t", "v": "\v",
           "\\": "\\", "'": "'", '"': '"', "?": "?"}


# Bentuk ekspansi IFS yang hasilnya hanya spasi/tab/baris baru (atau kosong): pemisah kata. `${IFS/..}` dan
# `${IFS:+teks}`/`${IFS-teks}` BUKAN pemisah (hasilnya bisa teks lain bila IFS kosong/unset; review R3);
# `${IFS-}`, `${IFS[0]}`, `${IFS@E}`, `${IFS+ }` pemisah (review R2: S5 dan temuan reviewer independen).
_IFS_PEMISAH = re.compile(r"\$\{IFS(?:\[[0-9@*]+\]|@E|:[0-9]+(?::[0-9]+)?|:?[-=?][ \t]*|[#%^,][^}]*|:?\+[ \t]*)?\}")


def _cari_tutup(s: str, i: int, buka: str, tutup: str) -> int:
    """Indeks penutup yang sepadan mulai s[i] (sesudah pembuka); sadar kutip dan escape. -1 bila tidak ada.
    Untuk `(..)` juga sadar `$'..'` (escape `\\'`), komentar `# ..` sampai akhir baris, dan pola `case` (`a)` bukan
    penutup) (review 1.5.0 A putaran 2)."""
    tingkat, q = 1, None
    kurung = buka == "("
    tunggu_in = 0  # `case` yang belum bertemu `in`
    kasus = 0  # `case` terbuka (belum `esac`)
    tunggu_pola = False  # sesudah `in`/`;;`: `)` berikutnya menutup pola, bukan substitusi
    # `case`/`esac` hanya kata kunci di POSISI PERINTAH; sebagai argumen (`echo esac`) itu kata biasa (review R2 K2)
    posp, kata_kini = True, ""
    while i < len(s):
        ch = s[i]
        posp_sini = posp  # status SEBELUM karakter ini (dipakai cek kata kunci di bawah)
        if not q and kurung:
            if ch in ";&|\n(":
                posp, kata_kini = True, ""
            elif ch in " \t":
                posp = kata_kini in ("then", "do", "else", "elif", "if", "while", "until", "{", "!", "time") or (
                    posp and not kata_kini)
                kata_kini = ""
            else:
                kata_kini += ch
                posp = False
        if q:
            if ch == "\\" and q in ('"', "$'"):
                i += 2
                continue
            if ch == q[-1]:
                q = None
        elif ch == "\\":
            i += 2
            continue
        elif ch == "$" and s[i + 1:i + 2] == "'":
            q = "$'"
            i += 2
            continue
        elif ch in "'\"":
            q = ch
        # `#` komentar hanya pada varian "komentar aktif" dan bukan sesudah `)` (penutup `$(..)` di tengah kata);
        # varian lain membaca `#` biasa, putusan tolak menang (review putaran 3: regresi `$(echo)#b`)
        elif kurung and (i == 0 or s[i - 1] in " \t\n;&|(" or (ch != "#" and s[i - 1] == ")")) and (
                (ch == "#" and MODE_PECAH["komentar"])
                or (posp_sini and re.match(r"(case|esac)(?=[\s;&|()]|$)", s[i:i + 5]))
                or (tunggu_in and re.match(r"in(?=[\s;&|()]|$)", s[i:i + 3]))):
            if ch == "#":
                j = s.find("\n", i)
                i = j if j >= 0 else len(s)
                continue
            kata = re.match(r"case|esac|in", s[i:i + 4]).group()
            if kata == "case":
                tunggu_in += 1
                kasus += 1
            elif kata == "in" and tunggu_in:
                tunggu_in -= 1
                tunggu_pola = True
            elif kata == "esac" and kasus:
                kasus -= 1
                tunggu_pola = False
            i += len(kata)
            posp, kata_kini = False, ""
            continue
        elif kurung and kasus and ch == ";" and s[i + 1:i + 2] in (";", "&"):
            tunggu_pola = True
            i += 3 if s[i + 1:i + 3] == ";&" else 2
            posp, kata_kini = True, ""
            continue
        elif kurung and tunggu_pola and ch in "()":
            if ch == ")":
                tunggu_pola = False  # penutup pola; `(` pembuka pola opsional juga tidak dihitung
                posp, kata_kini = True, ""
        elif ch == buka:
            tingkat += 1
        elif ch == tutup:
            tingkat -= 1
            if tingkat == 0:
                return i
        i += 1
    return -1


def _ansi_c(s: str, i: int) -> tuple[str, int]:
    """Dekode isi $'..' mulai s[i]; kembalikan (teks, indeks sesudah kutip penutup)."""
    out = []
    while i < len(s):
        ch = s[i]
        if ch == "'":
            return "".join(out).split("\x00", 1)[0], i + 1  # bash memotong kata di NUL pertama
        if ch == "\\" and i + 1 < len(s):
            n = s[i + 1]
            if n in _ANSI_C:
                out.append(_ANSI_C[n]); i += 2; continue
            m = re.match(r"[0-7]{1,3}", s[i + 1:i + 4])
            if m:
                out.append(chr(int(m.group(), 8) & 0xFF)); i += 1 + len(m.group()); continue
            for awal, lebar in (("x", 2), ("u", 4), ("U", 8)):
                if n == awal:
                    m = re.match(r"[0-9A-Fa-f]{1,%d}" % lebar, s[i + 2:i + 2 + lebar])
                    if m:
                        try:
                            out.append(chr(int(m.group(), 16)))
                        except (ValueError, OverflowError):
                            pass
                        i += 2 + len(m.group())
                        break
            else:
                if n == "c" and i + 2 < len(s):
                    out.append(chr(ord(s[i + 2]) & 0x1F)); i += 3; continue
                out.append("\\" + n); i += 2; continue
            continue
        out.append(ch)
        i += 1
    return "".join(out).split("\x00", 1)[0], i


def _kosong(ekspresi: str) -> bool:
    """`$()`, `$($())`, `` ` ` ``: substitusi yang pasti menghasilkan teks kosong."""
    return not _EKSPANSI_KOSONG.sub("", ekspresi).replace("``", "").strip()


def _ekspansi(s: str, i: int, ps: bool, subs: list) -> tuple[tuple[str, str] | None, int]:
    """s[i] == '$'. Kembalikan (bagian atau None bila kosong, indeks berikut)."""
    n = s[i + 1:i + 2]
    if n == "(":
        if s[i + 2:i + 3] == "(" and not ps:  # $(( aritmetika ))
            j = _cari_tutup(s, i + 3, "(", ")")
            j = _cari_tutup(s, j + 1, "(", ")") if j >= 0 else -1
            akhir = j + 1 if j >= 0 else len(s)
            # Isi (termasuk `$( (..) )` dan subshell `$((cat x) )`) diperiksa sebagai perintah (review 1.5.0 A)
            subs.append(s[i + 2:j] if j >= 0 else s[i + 2:])
            return ("d", s[i:akhir]), akhir
        j = _cari_tutup(s, i + 2, "(", ")")
        isi = s[i + 2:j] if j >= 0 else s[i + 2:]
        akhir = j + 1 if j >= 0 else len(s)
        if _kosong(isi):
            return None, akhir
        subs.append(isi)
        return ("d", s[i:akhir]), akhir
    if n == "{":
        j = _cari_tutup(s, i + 2, "{", "}")
        isi = s[i + 2:j] if j >= 0 else s[i + 2:]
        akhir = j + 1 if j >= 0 else len(s)
        if re.search(r"\$\(|`|[<>]\(", isi):  # `${X:-$(cat .env)}` (review 1.5.0 A)
            subs.append(isi)
        return (None if not isi.strip() else ("d", s[i:akhir])), akhir
    m = re.match(r"[A-Za-z_][A-Za-z0-9_]*(?::[A-Za-z_][A-Za-z0-9_]*)?" if ps else r"[A-Za-z_][A-Za-z0-9_]*|[0-9@*#?$!-]",
                 s[i + 1:i + 66])
    if m:
        return ("d", s[i:i + 1 + len(m.group())]), i + 1 + len(m.group())
    return ("u", "$"), i + 1


def pindai_kata(cmd: str, ps: bool = False) -> tuple[list[dict], list[str]]:
    """Pindai teks perintah menjadi daftar perintah {kata: [...], alih: [(operator, kata)]} dan daftar isi
    substitusi `$(..)`, `` `..` ``, `<(..)`, `>(..)`. Satu lintasan; `ps` = aturan kutip/escape PowerShell."""
    perintah: list[dict] = []
    subs: list[str] = []
    cur: dict = {"kata": [], "alih": []}
    bagian: list = []
    op: list = [None]
    i, n = 0, len(cmd)

    def akhir_kata():
        nonlocal bagian
        if bagian:
            if op[0] is not None:
                cur["alih"].append((op[0], bagian)); op[0] = None
            else:
                cur["kata"].append(bagian)
            bagian = []

    def akhir_perintah():
        nonlocal cur
        akhir_kata()
        op[0] = None
        if cur["kata"] or cur["alih"]:
            perintah.append(cur)
        cur = {"kata": [], "alih": []}

    pemisah = ";&|\n\r()" + ("{}" if ps else "")
    lekat = -1  # indeks tepat sesudah ekspansi/substitusi terakhir
    while i < n:
        ch = cmd[i]
        if ch in " \t":
            akhir_kata(); i += 1; continue
        # `#` tepat sesudah ekspansi (`$()#`, `${IFS}#`) masih di tengah kata, bukan komentar (review putaran 2)
        if ch == "#" and not bagian and i != lekat and (i == 0 or cmd[i - 1] in " \t\n;&|(){}"):
            while i < n and cmd[i] != "\n":
                i += 1
            continue
        if ch in "<>" and cmd[i + 1:i + 2] == "(" and not ps:  # substitusi proses
            j = _cari_tutup(cmd, i + 2, "(", ")")
            subs.append(cmd[i + 2:j] if j >= 0 else cmd[i + 2:])
            bagian.append(("d", cmd[i:j + 1 if j >= 0 else n]))
            i = j + 1 if j >= 0 else n
            continue
        if ch in "<>" or (ch == "&" and cmd[i + 1:i + 2] == ">"):
            if bagian and all(j == "u" and t.isdigit() for j, t in bagian):
                bagian = []  # nomor deskriptor berkas (`2>`)
            akhir_kata()
            m = re.match(r"&>>?|<<<|<<-?|<>|<&|>&|>>|>\||<|>", cmd[i:i + 3])
            op[0] = m.group()
            i += len(m.group())
            continue
        if ch in pemisah:
            akhir_perintah(); i += 1; continue
        if not ps and ch == "\\":
            if cmd[i + 1:i + 2] == "\n":
                i += 2; continue
            if i + 1 < n:
                bagian.append(("q", cmd[i + 1])); i += 2; continue
            bagian.append(("u", ch)); i += 1; continue
        if ps and ch == "`":
            if i + 1 < n and cmd[i + 1] != "\n":
                bagian.append(("q", cmd[i + 1]))
            i += 2
            continue
        if ch == "'" or (ps and ch in KUTIP_TIPO_1):
            buf, i = [], i + 1
            while i < n:
                if cmd[i] == "'" or (ps and cmd[i] in KUTIP_TIPO_1):
                    if ps and cmd[i + 1:i + 2] in ("'",) + tuple(KUTIP_TIPO_1):
                        buf.append("'"); i += 2; continue
                    break
                buf.append(cmd[i]); i += 1
            bagian.append(("q", "".join(buf)))
            i += 1
            if not buf:
                bagian.append(("q", ""))
            continue
        if not ps and ch == "$" and cmd[i + 1:i + 2] == "'":
            teks, i = _ansi_c(cmd, i + 2)
            bagian.append(("q", teks))
            continue
        if ch == '"' or (ps and ch in KUTIP_TIPO_2) or (not ps and ch == "$" and cmd[i + 1:i + 2] == '"'):
            i += 2 if ch == "$" else 1
            ada = False
            while i < n:
                c2 = cmd[i]
                if c2 == '"' or (ps and c2 in KUTIP_TIPO_2):
                    if ps and cmd[i + 1:i + 2] in ('"',) + tuple(KUTIP_TIPO_2):
                        bagian.append(("q", '"')); i += 2; continue
                    break
                if not ps and c2 == "\\" and cmd[i + 1:i + 2] in ('$', '`', '"', '\\', '\n'):
                    if cmd[i + 1] != "\n":
                        bagian.append(("q", cmd[i + 1]))
                    i += 2; ada = True; continue
                if ps and c2 == "`":
                    m = re.match(r"u\{([0-9A-Fa-f]{1,6})\}", cmd[i + 1:i + 10])
                    if m:  # `u{2e} (PowerShell 6+)
                        if int(m.group(1), 16) <= 0x10FFFF:
                            bagian.append(("q", chr(int(m.group(1), 16))))
                        i += 1 + len(m.group()); ada = True; continue
                    if i + 1 < n:
                        bagian.append(("q", _PS_ESC.get(cmd[i + 1], cmd[i + 1])))
                    i += 2; ada = True; continue
                if c2 == "$":
                    b2, i = _ekspansi(cmd, i, ps, subs)
                    if b2:
                        bagian.append(b2 if b2[0] == "d" else ("q", b2[1]))
                    ada = True
                    continue
                if not ps and c2 == "`":
                    j = cmd.find("`", i + 1)
                    isi = cmd[i + 1:j] if j >= 0 else cmd[i + 1:]
                    if not _kosong(isi):
                        subs.append(isi); bagian.append(("d", cmd[i:j + 1 if j >= 0 else n]))
                    i = j + 1 if j >= 0 else n
                    ada = True
                    continue
                bagian.append(("q", c2)); i += 1; ada = True
            if not ada:
                bagian.append(("q", ""))
            i += 1
            continue
        if ch == "$":
            b2, i = _ekspansi(cmd, i, ps, subs)
            if b2 and not ps and (b2[1] in ("$IFS", "${IFS}") or _IFS_PEMISAH.fullmatch(b2[1])):
                # `cat${IFS}.env`: IFS tanpa kutip memisah kata (review 1.5.0 A); juga potongan `${IFS:0:1}`,
                # `${IFS%??}` (review putaran 2): hasilnya spasi/tab/baris baru atau kosong, dibaca sebagai pemisah
                akhir_kata()
            elif b2:
                bagian.append(b2)
            lekat = i
            continue
        if not ps and ch == "`":
            j = cmd.find("`", i + 1)
            isi = cmd[i + 1:j] if j >= 0 else cmd[i + 1:]
            if not _kosong(isi):
                subs.append(isi); bagian.append(("d", cmd[i:j + 1 if j >= 0 else n]))
            i = j + 1 if j >= 0 else n
            lekat = i
            continue
        bagian.append(("u", ch))
        i += 1
    akhir_perintah()
    return perintah, subs


def _urai_brace(unit: list) -> tuple[list, int]:
    """Unit (karakter, aktif) menjadi pohon: karakter tetap tuple, grup brace = ["G", [alternatif...]]. Pasangan
    dicari dengan tumpukan (`{x{y}z,.env}`: `{y}` literal, grup luar tetap grup). Grup = ada koma di tingkat atas
    atau urutan `{a..b}`/`{1..5..2}`; selain itu literal seperti bash."""
    akar: list = []
    tumpuk: list = []  # [alternatif, ...]
    dalam = 0

    def sasaran():
        return tumpuk[-1][-1] if tumpuk else akar

    for ch, aktif in unit:
        if aktif and ch == "{":
            tumpuk.append([[]])
            dalam = max(dalam, len(tumpuk))
        elif aktif and ch == "," and tumpuk:
            tumpuk[-1].append([])
        elif aktif and ch == "}" and tumpuk:
            alt = tumpuk.pop()
            if len(alt) > 1:
                sasaran().append(["G", alt])
                continue
            urut = _urutan_brace(alt[0])
            if urut is not None:
                sasaran().append(["G", [[(c, True) for c in v] for v in urut]])
            else:
                sasaran().extend([("{", True), *alt[0], ("}", True)])
        else:
            sasaran().append((ch, aktif))
    while tumpuk:  # `{` tanpa penutup: literal
        alt = tumpuk.pop()
        isi = [("{", True)]
        for k, x in enumerate(alt):
            isi += ([(",", True)] if k else []) + x
        sasaran().extend(isi)
    return akar, dalam


def _urutan_brace(isi: list):
    """Nilai urutan `{a..e}`, `{1..10..2}`; None bila bukan urutan. Dibatasi BATAS_KATA_BRACE + 1 nilai."""
    if not all(isinstance(c, str) and a for c, a in isi):
        return None
    t = "".join(c for c, _ in isi)
    m = re.fullmatch(r"(-?\d+)\.\.(-?\d+)(?:\.\.(-?\d+))?", t) or re.fullmatch(r"([A-Za-z])\.\.([A-Za-z])(?:\.\.(-?\d+))?", t)
    if not m:
        return None
    angka = m.group(1).lstrip("-").isdigit()
    x, y = (int(m.group(1)), int(m.group(2))) if angka else (ord(m.group(1)), ord(m.group(2)))
    langkah = abs(int(m.group(3) or 1)) or 1
    arah = 1 if y >= x else -1
    nilai = []
    for k in range(x, y + arah, langkah * arah):
        nilai.append(str(k) if angka else chr(k))
        if len(nilai) > BATAS_KATA_BRACE:
            break
    return nilai


def _hitung_brace(item: list) -> int:
    n = 1
    for x in item:
        if isinstance(x, list):
            n *= sum(_hitung_brace(alt) for alt in x[1])
            if n > BATAS_KATA_BRACE:
                return BATAS_KATA_BRACE + 1
    return n


def _penuh_brace(item: list) -> list[list]:
    hasil = [[]]
    for x in item:
        if isinstance(x, list):
            pilihan = [h for alt in x[1] for h in _penuh_brace(alt)]
            hasil = [a + b for a in hasil for b in pilihan]
        else:
            for h in hasil:
                h.append(x)
    return hasil


def _pertama_brace(item: list) -> list:
    out = []
    for x in item:
        out += _pertama_brace(x[1][0]) if isinstance(x, list) else [x]
    return out


def _linear_brace(item: list):
    """Setiap alternatif setiap grup muncul SEKALI (grup lain memakai alternatif pertamanya). Generator: pemanggil
    berhenti saat batas panjang tercapai, jadi biayanya sebanding dengan hasil yang diambil."""
    pertama = [_pertama_brace(x[1][0]) if isinstance(x, list) else [x] for x in item]
    ada = False
    for k, x in enumerate(item):
        if isinstance(x, list):
            ada = True
            depan = [c for bag in pertama[:k] for c in bag]
            belakang = [c for bag in pertama[k + 1:] for c in bag]
            for alt in x[1]:
                for h in _linear_brace(alt):
                    yield depan + h + belakang
    if not ada:
        yield list(item)


def _ekspansi_brace(unit: list) -> tuple[list[list], bool]:
    """Ekspansi brace bash pada unit (karakter, aktif): (hasil, terpotong). Penuh bila jumlah dan panjang hasil di
    bawah batas; selain itu linear (tiap alternatif tetap muncul) dan `terpotong` = True (tidak semua kombinasi
    diperiksa)."""
    if not any(a and ch == "{" for ch, a in unit):
        return [unit], False
    pohon, dalam = _urai_brace(unit)
    if dalam > BATAS_SARANG_BRACE:  # rekursi pengolah pohon dibatasi; kata tidak diekspansi tetapi tidak lolos diam-diam
        return [unit], True
    jumlah = _hitung_brace(pohon)
    if jumlah <= BATAS_KATA_BRACE and jumlah * len(unit) <= BATAS_PANJANG_BRACE:
        return _penuh_brace(pohon), False
    hasil, total = [], 0
    for h in _linear_brace(pohon):
        total += len(h)
        if total > BATAS_PANJANG_BRACE:
            break
        hasil.append(h)
    return hasil, True


# Kata di posisi berkas: putusan varian dinamis diturunkan menjadi TANYA.
def _nilai_bawaan(ekspresi: str) -> str:
    """`${X:-kata}`/`${X-kata}`/`${X:=kata}`/`${X:+kata}`: kata nilai bawaan dibaca seperti shell (kutip dibuang,
    `$'..'` didekode); bagian dinamis di dalamnya dibuang. '' bila bukan bentuk itu (review putaran 2)."""
    m = re.fullmatch(r"\$\{[A-Za-z_]\w*:?[-=+?](.*)\}", ekspresi, re.DOTALL)
    if not m or not m.group(1):
        return ""
    perintah, _ = pindai_kata(m.group(1))
    kata = [k for p in perintah for k in p["kata"]]
    return "".join(t for j, t in kata[-1] if j != "d") if kata else ""


def bentuk_kata(bagian: list) -> list[tuple[str, bool]]:
    """Bentuk-bentuk teks sebuah kata: [(teks, dinamis)]. Bagian dinamis diganti '' dan '*', dan (untuk ekspresi
    seperti `${X:-AGENTS.md}` atau `$(echo AGENTS.md)`) kata terakhir di dalamnya."""
    unit = []
    dinamis = []
    for jenis, teks in bagian:
        if jenis == "d":
            unit.append((("\x00", len(dinamis)), False))
            dinamis.append(teks)
        else:
            unit.extend((ch, jenis == "u") for ch in teks)
    hasil: list[tuple[str, bool]] = []
    semua, terpotong = _ekspansi_brace(unit)
    if terpotong:
        KUMPULAN.append(Keputusan("ask", "Ekspansi brace `{..}` menghasilkan terlalu banyak kata untuk diperiksa pagar "
                                         "satu per satu; tulis nama berkasnya langsung (1.5.0 A)."))
    for u in semua:
        if not dinamis:
            hasil.append(("".join(ch for ch, _ in u), False))
            continue
        for ganti in ("", "*", "akhir", "bawaan"):
            out = []
            for ch, _ in u:
                if isinstance(ch, tuple):
                    if ganti == "bawaan":
                        out.append(_nilai_bawaan(dinamis[ch[1]]))
                    elif ganti == "akhir":
                        kata = [k for k in re.split(r"[\s$(){}`:'\"=;|&<>+?#-]+", dinamis[ch[1]]) if k]
                        out.append(kata[-1] if kata else "")
                    else:
                        out.append(ganti)
                else:
                    out.append(ch)
            hasil.append(("".join(out), True))
    return list(dict.fromkeys(hasil))


def _jalankan_turun(fn, *args, turun: bool):
    """Jalankan pemeriksa; bila `turun`, putusan DITOLAK menjadi TANYA (bagian kata belum pasti)."""
    awal = len(KUMPULAN)
    lama = VARIAN["dinamis"]
    VARIAN["dinamis"] = lama or turun
    try:
        coba(fn, *args)
    finally:
        VARIAN["dinamis"] = lama
    if turun:
        for k in range(awal, len(KUMPULAN)):
            if KUMPULAN[k].jenis == "deny":
                KUMPULAN[k] = Keputusan("ask", "Kata yang baru diketahui saat jalan (variabel/substitusi) mungkin "
                                               "menyasar berkas rahasia/pagar: " + KUMPULAN[k].alasan, KUMPULAN[k].kode)


def _periksa_baca_alih(t: str):
    if DR and (DR.adalah_berkas_rahasia(t) or DR.glob_menyasar_rahasia(t)):
        tolak("Membaca berkas rahasia lewat pengalihan masukan dilarang (AGENTS.md 19C). " + SARAN_SEBUT)


def mode_pindai(cmd: str) -> list[tuple[str, bool]]:
    """Varian teks untuk lapisan kata: bash selalu; PowerShell bila alatnya PowerShell atau teks memuat ciri
    PowerShell; cmd (caret dibuang di luar kutip ganda) bila teks memuat `^`."""
    mode = [(cmd, False)]
    if ALAT["nama"] == "PowerShell" or re.search("[`{}" + KUTIP_TIPO_1 + KUTIP_TIPO_2 + "]", cmd):
        mode.append((cmd, True))
    # Tanpa kata `cmd`, nama minimal 2 huruf: format tanggal `%Y-%m-%d` / `%H:%M` bukan variabel (uji cabang 1.5.0)
    # (`\%` = pembatas alamat sed yang tidak dikenali pengurai sed: pola lebar tetap dipakai)
    pola_var = r"%[^%\s]+%" if re.search(r"(?i)\bcmd\b|\\%", cmd) else r"%[A-Za-z_]\w+(?::[^%\s]*)?%"
    if "^" in cmd or re.search(pola_var, cmd):
        # tanpa cmd.exe, `set()^M` dan `a ^ b` = operator; membuangnya merusak kode Python yang dinilai (1.8.1, laporan Spectrack)
        operator = "(?!)" if KONTEKS["cmd"] else r"(?<=[)\]}])\^|(?<= )\^(?= )"
        t = re.sub(rf'("[^"]*"|{operator})|\^(.?)', lambda m: m.group(1) or m.group(2), cmd) if "^" in cmd else cmd
        mode.append((re.sub(pola_var, "${__V}", t), False))  # cmd: `%VAR%` = bagian dinamis
    return mode


ALAT = {"nama": "Bash"}
# True selama memeriksa varian kata dinamis: glob dan `rm -rf` tidak dinilai pada teks pengganti (`"$OUT.md"` menjadi
# `*.md`), karena token mentahnya sudah diperiksa jalur lama.
VARIAN = {"dinamis": False}
_CIRI_LAPISAN = re.compile("[\"'$`\\\\{}\\[\\]?*()<>^~%!;&|\n" + KUTIP_TIPO_1 + KUTIP_TIPO_2 + "]")


BATAS_LAPISAN = 4  # kedalaman substitusi yang dibuka lapisan kata (terpisah dari batas eval/bash -c jalur lama)


def cek_lapisan_kata(cmd: str, cwd: str, kedalaman: int, sudah: set, lapisan: int = 0):
    """Periksa ulang setiap perintah dengan kata yang dibaca seperti shell (lihat atas). `sudah` = token dasar
    yang sudah diperiksa jalur lama (varian yang sama dilewati)."""
    if not _CIRI_LAPISAN.search(cmd):
        return
    sub_lama = set(re.findall(r"\$\(([^()]*)\)", cmd) + re.findall(r"`([^`]*)`", cmd))
    for teks, ps in mode_pindai(cmd):
        perintah, subs = pindai_kata(teks, ps)
        for isi in subs:
            if isi in sub_lama or not isi.strip():
                continue
            sub_lama.add(isi)
            if lapisan < BATAS_LAPISAN:
                # Kedalaman jalur lama tidak dinaikkan: jalur lama sendiri membuka `$(..)` polos dari yang terdalam
                # tanpa batas tingkat; lapisan ini punya batas sendiri.
                simpan = dict(STATUS)
                periksa_semua(isi, cwd, kedalaman, lapisan + 1)
                STATUS.clear(); STATUS.update(simpan)
            elif re.search(r"(?<!\$)\(", isi):
                # Di batas kedalaman: `$(..)` polos tetap ditangani jalur lama (terdalam lebih dulu); hanya bentuk yang
                # tidak dicakupnya (subshell `( )`, `<( )`, `>( )` di dalam substitusi) yang ditolak.
                coba(tolak, "Substitusi perintah bersarang lebih dari 3 tingkat tidak bisa diperiksa pagar (HANDOVER_PROTOCOL 4.4). "
                            + SARAN_LANGSUNG)
        for p in perintah:
            while p["kata"] and all(j == "u" for j, _ in p["kata"][0]):
                # `if :; then rm AGENTS.md; fi` (review 1.5.0 A); `time -p`, `coproc [NAMA] {`, `function NAMA`
                # (review 1.5.0 A putaran 2)
                kata = ["".join(t for _, t in k) for k in p["kata"][:3]]
                if kata[0] == "time":
                    buang = 1
                    while buang < len(p["kata"]) and "".join(t for _, t in p["kata"][buang]) in ("-p", "--"):
                        buang += 1
                elif kata[0] in KATA_KUNCI_SHELL:
                    buang = 1
                elif kata[0] == "coproc":
                    buang = 2 if len(kata) > 2 and kata[2] == "{" else 1
                elif kata[0] == "function" and len(kata) > 1:
                    buang = 2
                else:
                    break
                p["kata"] = p["kata"][buang:]
            for operator, kata in p["alih"]:
                if operator.startswith("<<"):
                    continue  # heredoc/here-string: data, bukan berkas
                for t, din in bentuk_kata(kata):
                    if not t or (operator in (">&", "<&") and re.fullmatch(r"\d+-?|-", t)):
                        continue
                    if din and not t.strip("*"):
                        continue  # kata seluruhnya dinamis (`> "$OUT"`): batas 19C butir 9
                    if ">" in operator:
                        _jalankan_turun(periksa_target_tulis, t, turun=din)
                    if "<" in operator:
                        _jalankan_turun(_periksa_baca_alih, t, turun=din)
            # Varian netral: kata statis dalam bentuk shell (brace = beberapa argumen), kata dinamis apa adanya
            # (seperti jalur lama). Lalu tiap kata dinamis divariasikan SENDIRI (putusan diturunkan ke TANYA).
            netral: list[list[str]] = []
            variasi: list[tuple[int, list[str]]] = []
            for k, kata in enumerate(p["kata"]):
                bentuk = bentuk_kata(kata)
                statis = [t for t, d in bentuk if not d]
                if statis:
                    netral.append(statis)
                    continue
                netral.append(["".join(t for _, t in kata)])
                dinamis = [t for t, d in bentuk if d and t.strip("*")]
                if dinamis:
                    variasi.append((k, dinamis))
            daftar = [([t for grup in netral for t in grup], False)]
            for k, dinamis in variasi:
                for t in dinamis:
                    if len(daftar) >= BATAS_EKSPANSI_BRACE:  # batas waktu: tidak diperluas lagi, tetapi tidak lolos diam-diam
                        coba(tanya, "Perintah memuat terlalu banyak kata dinamis (variabel/substitusi) untuk diperiksa "
                                    "pagar satu per satu; pecah perintahnya atau pastikan tidak menyentuh berkas "
                                    "rahasia/pagar (1.5.0 A).")
                        break
                    daftar.append(([x for j, grup in enumerate(netral) for x in ([t] if j == k else grup)], True))
            for tok, din in dict.fromkeys((tuple(t), d) for t, d in daftar[:BATAS_EKSPANSI_BRACE]):
                # Token yang sudah diperiksa sebagai bentuk PASTI tidak diulang; bentuk dinamis tidak menghalangi
                # bentuk pasti yang sama dari mode lain (bash `.e`+backtick vs PowerShell `.env`).
                if not tok or (tok, False) in sudah or (din and (tok, True) in sudah):
                    continue
                sudah.add((tok, din))
                simpan = dict(STATUS)
                _jalankan_turun(_periksa_tok, list(tok), cwd, kedalaman, turun=din)
                STATUS.clear(); STATUS.update(simpan)


# ---------------------------------------------------------------------------
# Rangkaian pemeriksaan
# ---------------------------------------------------------------------------

def inner_shell(c: str, tok: list[str]) -> str:
    if c == "eval":
        return " ".join(tok[1:])
    for j, a in enumerate(tok[1:], 1):
        al = a.lower()
        ps = c.startswith(("pwsh", "powershell"))
        if ps and (al in ("-e", "-ec") or (len(al) >= 4 and "-encodedcommand".startswith(al))):
            # semua singkatan -EncodedCommand (`-enco`, `-encoded`; review R5)
            tolak("Perintah PowerShell terenkode (-EncodedCommand) tidak bisa diperiksa. Boleh: tulis perintahnya apa adanya di alat PowerShell.")
        # `-c` boleh di mana saja dalam kluster HANYA untuk shell POSIX (`bash -ce`); `--` sesudahnya dilewati.
        # PowerShell: hanya `-c`/singkatan `-command` (review R5: `-noninteractive`, `-executionpolicy` BUKAN -Command)
        if al in ("-command", "-c", "/c", "/k", "/r") or (not ps and c != "cmd" and re.fullmatch(r"-[a-z]*c[a-z]*", a)) or (
                ps and len(al) > 2 and "-command".startswith(al)):
            sisa = tok[j + 1:]
            return " ".join(sisa[1:] if sisa[:1] == ["--"] else sisa)
        # cmd: `//c` (Git Bash mengubahnya jadi `/c`), bentuk menempel `/ctype x` (review 1.4.2 putaran 2), dan `/r`
        # (sinonim lama `/c`, putaran 3)
        # sakelar lain boleh menempel di depan: `/q/r`, `/d/c`, `//d//r`, `/v:on/c` (putaran 4)
        m_cmd = re.fullmatch(r"(?:/{1,2}[a-z](?::[^/\s]*)?)*?/{1,2}[ckr](.*)", a, re.IGNORECASE | re.S) \
            if c == "cmd" else None
        if m_cmd:
            return " ".join(([m_cmd.group(1)] if m_cmd.group(1) else []) + tok[j + 1:])
    return ""


_TANDA_SALIN_KIT = b"# Dibuat oleh tools/banding_kit.py --skrip-powershell"


def cek_salin_kit(seg: str, cwd: str):
    """Mengganti pagar dan aturan proyek dengan isi rilis kit: `banding_kit.py --terapkan`, atau menjalankan skrip `.ps1` buatan alat itu.
    Ditanya juga selama izin sementara terbuka (1.11.0)."""
    low = seg.lower()
    if "banding_kit" not in low and ".ps1" not in low and not ("$" in seg and "--terapkan" in low):
        return
    tok = [a for a in token_dari(seg.replace("\\", "/")) if a not in ("&", ".", "source")]
    nama = [os.path.basename(a).lower() for a in tok]
    if not tok or nama[0] in ("git", "grep", "egrep", "fgrep", "rg", "echo", "printf", "select-string", "sls", "write-output", "write-host"):
        return
    pesan = "mengganti berkas aturan dan pagar proyek ini dengan isi rilis kit. Butuh ACC User (AGENTS.md 11 butir 7)."
    arg = [b for a in tok for b in re.split(r"[\s,]+", a)] if nama[0] in ("start-process", "saps", "start") else tok  # `-ArgumentList 'a','b'`
    skrip = next((j for j, a in enumerate(arg) if os.path.basename(a).lower() in ("banding_kit.py", "banding_kit") or re.fullmatch(r"\$\{?\w+\}?", a)), len(arg))  # `python "$T" --terapkan`
    if any(len(a) > 2 and "--terapkan".startswith(a) for a in arg[skrip:]):  # argparse menerima singkatan opsi
        kit = next((b if a == "--kit" else a[6:] for a, b in zip(arg, arg[1:] + [""]) if a == "--kit" or a.startswith("--kit=")), "") or "(tidak disebut)"
        tanya(f"`banding_kit.py --terapkan` dari folder kit `{kit}` {pesan}")
    if not nama[0].endswith(".ps1") and not any(re.fullmatch(r"(?:powershell|pwsh)(?:\.exe)?", n) for n in nama):
        return
    for a in arg:
        if not a.lower().endswith(".ps1"):
            continue
        a = re.sub(r"^\$\{?PWD\}?(?:\.Path)?(?=/)", ".", _rumah(a), flags=re.I)
        for jalur in (_jalur_banding(a, STATUS.get("folder_hapus") or cwd), os.path.join(cwd, a)):  # kedua: huruf besar di Linux dan macOS
            try:
                isi = Path(jalur).read_bytes().replace(b"\0", b"")  # PowerShell 5.1 menyimpan `>` sebagai UTF-16
            except OSError:
                continue
            if _TANDA_SALIN_KIT in isi:
                tanya(f"Skrip `{a}` dibuat `banding_kit.py --skrip-powershell`: {pesan}")


def periksa_segmen(seg: str, cwd: str, kedalaman: int):
    _periksa_tok(token_dari(seg), cwd, kedalaman)


def _periksa_tok(tok_awal: list[str], cwd: str, kedalaman: int):
    if not tok_awal:
        return
    awal = [os.path.basename(tok_awal[0]).lower(), *tok_awal[1:]]
    coba(cek_penugasan_rahasia, tok_awal)  # penugasan di posisi perintah, sebelum pembungkus/VAR= dibuang
    coba(cek_dump_env, awal)  # sebelum pembungkus dibuang: `env` tanpa argumen adalah dump, bukan pembungkus
    if os.path.basename(tok_awal[0]).lower() in ("sudo", "doas"):
        coba(tanya, "`sudo` menaikkan hak akses; butuh ACC User.")
    if os.path.basename(tok_awal[0]).lower() in ("env", "env.exe") and any(
            a in ("-C", "--chdir") or a.startswith("--chdir=") or (re.fullmatch(r"-[A-Za-z]+", a) and "C" in a)
            for a in tok_awal[1:]):
        STATUS["tidak_pasti"] = True  # `env -C <folder>` memindah folder kerja perintah (review 1.2.2 putaran 3)
        STATUS["cwd_efektif"] = None
        STATUS["cabang"] = None
    try:
        tok, pembungkus = buang_pembungkus(tok_awal)
    except Keputusan as k:
        KUMPULAN.append(k)
        return
    if not tok:
        return
    if ALAT["nama"] != "PowerShell" and not VARIAN["dinamis"] and re.match(r"[$`]", tok[0]) \
            and tok[0] != "__CABANG_AKTIF__" \
            and not (len(tok) > 1 and (re.fullmatch(r"=|-(eq|ne|gt|ge|lt|le|like|match)", tok[1], re.I) or (
                re.match(r"\$_\.\w+$", tok[0]) and re.fullmatch(r"-[ci]?(?:replace|split|notlike|notmatch)", tok[1], re.I)))
                     and not any(terlindung(a) or (DR and DR.adalah_berkas_rahasia(a)) for a in tok[2:])):
        # (sintaks PowerShell yang terkirim ke alat Bash, `$x = 'a'`, `($x -gt 1)`, tidak ditanya; `x=rm; $x = F`
        # tetap terbaca lewat bacaan penugasan literal di periksa_payload)
        # Nama perintah dari variabel/substitusi (`x=rm; $x AGENTS.md`, `"$@"`): perintah sebenarnya baru diketahui
        # saat jalan (review keamanan R4 T5; 19C butir 9)
        coba(tanya, f"Nama perintah `{tok[0][:40]}` berupa variabel/substitusi; pagar tidak bisa memastikan perintah "
                    "yang dijalankan. Tulis nama perintahnya langsung.")
    STATUS["perintah_asli"] = tok[0]  # jalur asli (mis. `.venv/bin/pip`) untuk cek_dependensi
    c = os.path.basename(tok[0]).lower()
    if c.endswith(".exe"):
        c = c[:-4]
    tok = [c, *tok[1:]]
    if c not in ("git", "grep", "rg", "echo", "printf", "select-string", "write-output", "write-host") and _BUKA_IZIN.search(" ".join(tok)):
        coba(tolak, "Izin sementara hanya dibuka User di terminal sendiri. Boleh: `python tools/izin_pagar.py status`.")
    # Lacak cabang/folder efektif untuk segmen berikutnya.
    if c in ("cd", "chdir", "pushd", "popd", "set-location", "sl", "push-location", "pop-location"):
        tujuan = [a for a in tok[1:] if not a.startswith("-")]
        STATUS["cabang"] = None
        if tujuan and "$" not in tujuan[0] and c != "popd":
            dasar = STATUS.get("cwd_efektif") or cwd
            folder = tujuan[0] if os.path.isabs(tujuan[0]) else os.path.join(dasar, tujuan[0])
            STATUS["cwd_efektif"] = os.path.normpath(folder)  # folder kerja segmen berikutnya (review 7, RENDAH-5)
            cab = git_out(["-C", folder, "branch", "--show-current"], cwd) if os.path.isdir(folder) else ""
            if cab:
                STATUS["cabang"] = cab
            else:
                STATUS["tidak_pasti"] = True
        else:
            STATUS["tidak_pasti"] = True
            STATUS["cwd_efektif"] = None
    if c == "git":
        sisa = [a for a in tok[1:]]
        if any(a in ("-C", "--git-dir", "--work-tree") for a in sisa):
            pass
        elif sisa and sisa[0] in ("checkout", "switch"):
            target = [a for a in sisa[1:] if not a.startswith("-")]
            if "-" in sisa[1:] or (target and target[0].startswith("@{")):
                # `git switch -`, `@{-1}`: kembali ke cabang SEBELUMNYA, yang bisa default branch. Tujuan tidak pasti,
                # dan cabang yang tercatat dari segmen sebelumnya tidak berlaku lagi (temuan Databeat, pilot 1.4.0).
                STATUS["tidak_pasti"] = True
                STATUS["cabang"] = None
            elif target and "--" not in sisa:
                STATUS["cabang"] = target[0]
        elif sisa and sisa[0] == "symbolic-ref":
            arg_sr = [a for a in sisa[1:] if not a.startswith("-")]
            if len(arg_sr) >= 2 and arg_sr[0] == "HEAD":  # menulis HEAD = berpindah cabang tanpa checkout
                STATUS["cabang"] = nama_ref(arg_sr[1])
    if c in SHELL or c == "eval":
        try:
            inner = inner_shell(c, tok)
        except Keputusan as k:
            KUMPULAN.append(k)
            return
        if inner:
            if kedalaman < 3:
                periksa_semua(inner, cwd, kedalaman + 1)
            else:  # di batas kedalaman: tolak, jangan lewati tanpa putusan (review 1.4.2 putaran 3)
                coba(tolak, "Perintah bersarang lebih dari 3 tingkat (eval/bash -c/cmd /c) tidak bisa diperiksa pagar "
                            "(HANDOVER_PROTOCOL 4.4). " + SARAN_LANGSUNG)
            return
        # Tanpa perintah yang bisa dipastikan (mis. `sh -v <berkas>` mencetak isi berkas): jangan dilewati, periksa
        # argumen luarnya seperti perintah biasa (review 1.4.2 putaran 2).
    # find ... -exec <perintah> ... ;   -> periksa perintah di dalamnya
    if c == "find":
        for flag in ("-exec", "-execdir", "-ok", "-okdir"):
            if flag in tok:
                sisa_asli = tok[tok.index(flag) + 1:]
                sisa = [t for t in sisa_asli if t not in (";", "\\;", "+", "{}")]
                if sisa and kedalaman < 3:
                    sub_tok = [os.path.basename(sisa[0]).lower(), *sisa[1:]]
                    if sub_tok[0] == "git":
                        coba(cek_git, sub_tok, cwd, True)
                    coba(cek_rahasia_shell, sub_tok)
                    # perintah di dalam -exec diperiksa PENUH (rm/tulis pagar, bash -c; review R4 korpus #516/#322).
                    # `{}` diganti nilai -name/-iname/-path find (`-name __pycache__ -exec rm -rf {} +` = `rm -rf
                    # __pycache__`, lolos; `-name AGENTS.md -exec rm {} ;` DITOLAK); tanpa pola: `{}` tetap kata
                    # (review R5: positif palsu `rm -rf` tanpa target)
                    pola_find = [tok[j + 1] for j, a in enumerate(tok[:tok.index(flag)])
                                 if a in ("-name", "-iname", "-path", "-ipath", "-wholename") and j + 1 < tok.index(flag)]
                    for ganti in (pola_find or ["{}"]):
                        isi_exec = [ganti if t == "{}" else t for t in sisa_asli if t not in (";", "\\;", "+")]
                        if "{}" not in sisa_asli and pola_find:
                            isi_exec.append(ganti)  # lapisan kata membuang `{}` (ekspansi brace kosong)
                        _periksa_tok(isi_exec, cwd, kedalaman + 1)
                elif sisa:  # di batas kedalaman: tolak, jangan lewati (review 1.4.2 putaran 4)
                    coba(tolak, "`find -exec` di dalam perintah bersarang lebih dari 3 tingkat tidak bisa diperiksa "
                                "pagar (HANDOVER_PROTOCOL 4.4). " + SARAN_LANGSUNG)
    if c.startswith("git-credential-"):
        # biner helper dipanggil langsung (`git-credential-manager get`, `/usr/lib/git-core/git-credential-store get`;
        # review R5 TINGGI)
        if "get" in tok[1:]:
            coba(tolak, f"`{c} get` mencetak kredensial tersimpan (AGENTS.md 19C).")
        elif not any(a in ("--version", "--help", "-h") for a in tok[1:]):
            coba(tanya, f"`{c}` mengelola kredensial tersimpan; butuh ACC (AGENTS.md 19C).")
    if c == "alias" and any("=" in a for a in tok[1:]) and ALAT["nama"] != "PowerShell":
        coba(tanya, "`alias` mengganti arti nama perintah untuk perintah berikutnya; pagar tidak melacaknya "
                    "(review keamanan R4 T5).")
    if c == "find":
        # `find . -type f -exec rm {} +` = `find . -type f -delete` (sesudah 1.5.0): penghapus yang menerima `{}`
        for j, a in enumerate(tok[:-1]):
            if a in ("-exec", "-execdir", "-ok", "-okdir"):
                akhir = next((k for k in range(j + 1, len(tok)) if tok[k] in (";", "\\;", "+")), len(tok))
                if (os.path.basename(tok[j + 1]).lower() in ("rm", "rm.exe", "unlink", "shred")
                        and "{}" in tok[j + 1:akhir]):
                    coba(_find_seperti_rm, tok, j)  # tiap `-exec rm` dinilai (review R1)
    if c == "find" and "-delete" in tok:
        # `find . -name AGENTS.md -delete` (review R5, varian find -exec rm)
        uji_find = ("-name", "-iname", "-path", "-ipath", "-wholename")
        # positif = tiap sisi `-o` sebelum `-delete` punya penyaring nama (`-name '*'` bukan penyaring)
        sisi = [False]
        for j, a in enumerate(tok[:tok.index("-delete")]):
            if a in ("-o", "-or", ","):
                sisi.append(False)
            elif a in uji_find and tok[j - 1] not in ("-not", "!") and tok[j + 1].strip("*?./"):
                sisi[-1] = True
            elif a == "-empty" and tok[j - 1] not in ("-not", "!"):
                sisi[-1] = True  # hanya berkas/folder KOSONG: tidak ada isi yang hilang
        # dan bentuknya sederhana: satu `-delete`, negasi langsung ke penyaring (bukan kurung), awal bukan folder pagar
        awal = tok[1:next((j for j, a in enumerate(tok) if j and a[:1] in ("-", "!", "(", "\\")), len(tok))]
        positif = (all(sisi) and tok.count("-delete") == 1
                   and all(b in uji_find for a, b in zip(tok, tok[1:]) if a in ("-not", "!"))
                   and not any(re.search(r"(^|/)\.(git|claude|agents)(/|$)", a.replace("\\", "/")) for a in awal))
        # Sesudah 1.5.0: bentuk aman UTUH = tiap sisi sebelum `-delete` punya penyaring nama atau `-empty`, tanpa
        # mengikuti tautan, awal bukan folder pagar. Selain itu `find <awal> .. -delete` dinilai seperti `rm -rf <awal>`
        # (`find . -delete`, `find . -delete -not -name x`; `find -L . -name x -delete` ditanya; folder artefak/sementara
        # tetap boleh). Tiap `-delete` dinilai sendiri (review R3: `-name a -delete -o -name b -delete` bentuk aman).
        for i_del, a in enumerate(tok):
            if a == "-delete":
                coba(_find_seperti_rm, tok, i_del)
        for j, a in enumerate(tok[:-1]):
            if positif and tok[j - 1] in ("-not", "!"):
                continue  # `-name '*.pyc' -not -path './.git/*'` melindungi, bukan menyasar (uji cabang 1.5.0)
            if a in uji_find and (terlindung(tok[j + 1]) or glob_menyasar_pagar(tok[j + 1])):
                coba(tolak, f"`find {a} {tok[j + 1]} -delete` menghapus berkas aturan/pagar lewat shell "
                            "(HANDOVER_PROTOCOL 4.4).")
    dari_xargs = any(p in ("xargs", "parallel") for p in pembungkus)
    if c == "git":
        coba(cek_git, tok, cwd, dari_xargs)
    elif c == "gh":
        coba(cek_gh, tok)
    elif c == "rm" and not VARIAN["dinamis"]:  # varian dinamis: token mentahnya sudah diperiksa jalur lama
        coba(cek_rm, tok)
    if not VARIAN["dinamis"]:
        coba(cek_hapus_rekursif, tok)
    coba(cek_berkas_pagar, tok)
    coba(cek_dump_env, tok)
    coba(cek_grep_rekursif, tok)
    coba(cek_kontainer, tok)
    coba(cek_interpreter, tok)
    coba(cek_dependensi, tok)
    coba(cek_terbit, tok)
    coba(cek_rahasia_shell, tok)
    coba(cek_jarak_jauh, tok)


# Awalan PowerShell yang menjalankan perintah di belakangnya: `$r = git ..`, `[string]$a, $h['k'] += git ..`, `return git ..`,
# `. git ..` (1.7.1, laporan Spectrack). Berlaku juga untuk `pwsh -c '..'` dari Bash.
_VAR_PS = r"(?:\[[^\]=]*\]{1,2}\s*){0,3}\$(?:\{[^}]*\}|[\w:?]+)(?:\.\w+|\[[^\]]*\]){0,9}"
_PENUGASAN_PS = re.compile(
    rf"^(?:return\s+|\.\s+(?=\w)|{_VAR_PS}(?:\s*,\s*{_VAR_PS})*\s*(?:[-+*/%]|\?\?)?=(?!=)\s*)+", re.IGNORECASE)
_TEKS_KUTIP = {"PowerShell": re.compile(r"'[^']*'|\"(?:[^\"`]|`.)*\"", re.DOTALL),  # `\` bukan escape di PowerShell
               "Bash": re.compile(r"'[^']*'|\"(?:[^\"\\]|\\.)*\"", re.DOTALL)}
_LANJUT_BLOK = re.compile(r"\s*(?:(?:catch|finally|else)[^{}]*\{)?", re.IGNORECASE)  # sesudah `}` penutup blok


def isi_penugasan(seg: str) -> list[str]:
    """Perintah di balik tiap penugasan PowerShell di segmen ini, di awal atau sesudah `{`/`(` (`try { $r = git .. }`). Tiap isi
    berakhir di penugasan berikutnya, jadi seluruh segmen dinilai sekali lagi saja (waktu)."""
    hasil: list[tuple[int, int]] = []  # (awal penugasan, awal isinya)
    samar = _TEKS_KUTIP["PowerShell" if ALAT["nama"] == "PowerShell" else "Bash"].sub(
        lambda m: "'" * len(m.group(0)), seg)  # teks berkutip (pesan commit) bukan blok
    for i in [0, *(m.end() for m in re.finditer(r"[{(}]\s*(?=[$\[]|return\s)", samar))]:  # `trap { .. } $r = git ..` (1.7.2)
        inti = _PENUGASAN_PS.sub("", seg[i:])
        if inti and inti != seg[i:] and inti[0] not in "'\"@$" and not inti[0].isdigit():  # teks/angka = nilai, bukan perintah
            hasil.append((i, len(seg) - len(inti)))
    if ALAT["nama"] == "PowerShell":  # nilai hashtable: `@{ a = git push origin main; b = git .. }` (1.7.2)
        hasil = sorted({*hasil, *((m.start(), m.end()) for m in re.finditer(r"(?:^|@\{)\s*[\w-]+\s*=\s*(?=[A-Za-z&.])", samar))})
    keluar_blok = []  # `git push origin x } catch { $_` = dua perintah; `$_` bukan refspec (uji cabang Pochi)
    for (_, isi), akhir in zip(hasil, [*(a for a, _ in hasil[1:]), len(seg)]):
        dalam = 0
        for m in re.compile(r"(?<!`)[{}]").finditer(samar, isi, akhir):
            if m.start() < isi:  # `{` pembuka `catch {` sudah dilewati
                continue
            if m.group(0) == "{":
                dalam += 1
            elif dalam:
                dalam -= 1
            else:
                keluar_blok.append(seg[isi:m.start()])
                isi = _LANJUT_BLOK.match(samar, m.end(), akhir).end()
        keluar_blok.append(seg[isi:akhir])
    return [k for k in keluar_blok if k.strip()]


_PINDAH = r"\bgit\s+(?:switch|checkout)\s"
_PILIHAN_PS = re.compile(r"(?:\{([^{}]*)\}\s*)?\b(?:else|catch)\b[^{};\n]{0,200}\{([^{}]*)\}", re.I)


def _pilihan_sh(teks: str):
    """(isi `then`, isi `else`) tiap `if .. then .. else .. fi` yang sudah ditutup."""
    awal = {}
    for m in re.finditer(r"\b(then|else|fi)\b", teks):
        if m.group(1) == "fi" and "else" in awal:
            yield teks[awal.get("then", awal["else"]):awal["else"]], teks[awal["else"]:m.start()]
        if m.group(1) in ("fi", "then"):
            awal = {}
        awal[m.group(1)] = m.end()


_JIKA_PS = re.compile(r"\bif\s*(\((?:[^(){}\n]|\((?:[^(){}\n]|\([^(){}\n]*\))*\)){0,300}\))\s*\{([^{}]{0,500})\}(?!\s*else)", re.I)
_JIKA_SH = re.compile(r"\bif\b([^{}\n;]{0,300})[;\n]\s*then\b((?:(?!\b(?:else|elif|fi|then)\b)[\s\S]){0,500})\bfi\b")


def _cabang_dari_pilihan(cmd: str, cwd: str) -> bool:
    """`if (..) { git switch main } else { git switch kerja }; git push`: cabang saat push bergantung pada syaratnya, jadi push tanpa
    cabang tertulis tidak bisa dipastikan (1.7.2). Tidak berlaku bila semua pilihannya cabang tertulis selain default branch."""
    if "push" not in cmd or not re.search(_PINDAH, cmd, re.I):
        return False
    samar = _TEKS_KUTIP["PowerShell" if ALAT["nama"] == "PowerShell" else "Bash"].sub(lambda m: "'" * len(m.group(0)), cmd)
    dorong = [m.start() for m in re.finditer(r"\bgit\s[^;\n]{0,200}?\bpush\b", samar, re.I)]
    teks = samar[:dorong[-1]] if dorong else ""

    def tujuan(s: str) -> list[str]:  # `git checkout x -- berkas` tidak memindah cabang
        return [t for t, berkas in re.findall(_PINDAH + r"+(?:-\S+\s+)*([^\s;{}&|]+)(\s+--(?=\s|$))?", s, re.I) if not berkas and t != "--"]
    semua = tujuan(teks)
    pasti = all(nama_ref(t) not in default_branches() and re.fullmatch(r"\w[\w./-]*", t) for t in semua)
    if semua and any(tujuan(lain) and not (pasti and tujuan(dulu)) for dulu, lain in [*_PILIHAN_PS.findall(teks), *_pilihan_sh(teks)]):
        return True
    dulu, sampai, pindah = [], 0, False  # keadaan tepat sebelum `if` yang sedang dinilai, dikumpulkan sambil jalan
    for m in sorted([*_JIKA_PS.finditer(teks), *_JIKA_SH.finditer(teks)], key=lambda m: m.start()) if semua else []:  # `if` tanpa `else`
        sela, sampai = teks[sampai:m.start()], max(sampai, m.start())
        dulu += tujuan(sela)
        pindah = pindah or bool(re.search(r"\b(?:cd|pushd|set-location|sl|push-location)\s", sela, re.I))
        baru = tujuan(m.group(2))
        if not baru:
            continue
        lama, syarat = (dulu or [cabang_efektif(cwd, pindah)])[-1], cmd[m.start(1):m.end(1)]
        if nama_ref(baru[-1]) in default_branches() or (nama_ref(lama) in default_branches() and (
                not re.search(rf"\b{re.escape(nama_ref(lama))}\b", syarat) or re.search(r"!|-[ci]?(?:ne|not)", syarat))):
            return True  # `if ($cabang -eq 'main') { git switch kerja }` memang meninggalkan main
    return False


def periksa_semua(cmd: str, cwd: str, kedalaman: int = 0, lapisan: int = 0):
    asli, cmd = cmd, buang_heredoc(cmd)
    if cmd != asli:
        coba(cek_baca_masukan, asli, cmd)  # `while read f; do rm "$f"; done <<EOF`
    if ALAT["nama"] == "PowerShell":  # `*>` = semua keluaran dialihkan; bintangnya bukan nama berkas
        # `FileSystem::C:\x` = `C:\x` (1.7.2)
        cmd = _tanpa_hapus_artefak(re.sub(r"(?<![\w.\]\\/])(?:Microsoft\.PowerShell\.Core[\\/])?FileSystem::", "", re.sub(r"(?<!\S)\*>", ">", cmd), flags=re.I))
        coba(cek_pola_nama_ps, cmd)
    # Idiom lazim "cabang aktif" diganti penanda; di push ia diganti cabang efektif yang sebenarnya.
    cmd = re.sub(r'"?\$\((?:git branch --show-current|git rev-parse --abbrev-ref HEAD)\)"?', "__CABANG_AKTIF__", cmd)
    coba(cek_teks_mentah, cmd)
    coba(cek_pengalihan, cmd)
    coba(cek_pipa_ke_pelaksana, cmd)
    # Substitusi perintah $(...) dan `...` diperiksa sebagai perintah tersendiri.
    if kedalaman < 3:
        bt = re.findall(r"`([^`]*)`", cmd)
        # 1.4.1: di dalam backtick yang berada di kutip ganda, bash mengubah \" menjadi " (`echo "\`echo x > \"F\"\`"`);
        # bentuk itu ikut diperiksa sebagai varian tambahan (tolak menang).
        bt += [b.replace('\\"', '"') for b in bt if '\\"' in b]
        for inner in re.findall(r"\$\(([^()]*)\)", cmd) + bt:
            if inner.strip():
                simpan = dict(STATUS)
                periksa_semua(inner, cwd, kedalaman + 1, lapisan)
                STATUS.update(simpan)
    elif any(s.strip() for s in re.findall(r"`([^`]*)`", cmd) + re.findall(r"\$\(([^()]*)\)", cmd)):
        coba(tolak, "Substitusi perintah bersarang lebih dari 3 tingkat tidak bisa diperiksa pagar "
                    "(HANDOVER_PROTOCOL 4.4). " + SARAN_LANGSUNG)
    if _cabang_dari_pilihan(cmd, cwd):
        STATUS["pilihan"] = True
    sudah: set = set()
    segmen = pecah_segmen(cmd)
    coba(cek_find_xargs_rm, cmd, segmen)
    coba(cek_hapus_lewat_alur, cmd, segmen)
    coba(cek_hapus_paksa_ps, cmd)
    folder = STATUS.get("folder_hapus")
    for seg in segmen:
        tok = token_dari(seg)
        sudah.add((tuple(tok), False))
        coba(cek_salin_kit, seg, cwd)
        _periksa_tok(tok, cwd, kedalaman)
        for inti in isi_penugasan(seg):
            periksa_semua(inti, cwd, kedalaman, lapisan)
        _catat_pindah(token_dari(seg.replace("\\", "/")) if ALAT["nama"] == "PowerShell" else tok, cwd)
    STATUS["folder_hapus"] = folder  # `bash -c 'cd ..'` tidak memindah folder perintah luarnya; lapisan kata tidak mengikuti urutan segmen
    cek_lapisan_kata(cmd, cwd, kedalaman, sudah, lapisan)


def keluar(kumpulan: list[Keputusan]) -> int:
    deny = [k.alasan for k in kumpulan if k.jenis == "deny"]
    ask = [k.alasan for k in kumpulan if k.jenis == "ask"]
    if deny:
        print("DITOLAK PAGAR AgentForge: " + pesan_tolak(deny), file=sys.stderr)
        return 2
    if ask:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": "PAGAR AgentForge (butuh ACC): " + " | ".join(dict.fromkeys(ask)),
        }}, ensure_ascii=False))
        return 0
    return 0


def main() -> int:
    if ANAK["ya"]:  # keluaran anak dibaca induk sebagai UTF-8
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))  # UTF-8 eksplisit (Windows: bukan cp1252)
    if data.get("tool_name") == "Monitor":  # 1.7.0: Monitor menjalankan perintah shell; dinilai seperti Bash
        data["tool_name"] = "Bash"
    if data.get("tool_name") not in (None, "Bash", "PowerShell"):  # PowerShell: matcher `Bash|PowerShell`
        return 0
    cmd = (data.get("tool_input") or {}).get("command") or ""
    cwd = data.get("cwd") or os.getcwd()
    ALAT["nama"] = data.get("tool_name") or "Bash"
    if not cmd.strip():
        return 0
    if DR is None:
        print(f"PAGAR GAGAL DIMUAT: {GALAT_DR}. Perintah ditahan sampai pagar diperbaiki (lapor ke User).",
              file=sys.stderr)
        return 2
    # Batas panjang (review 1.4.2 putaran 5, keputusan User 16 Des 2026): perintah sangat panjang bisa membuat
    # pemeriksaan melewati batas waktu hook. Ditolak tanpa diperiksa (gagal-tertutup), bukan diperiksa setengah.
    if len(cmd.encode("utf-8")) > BATAS_PANJANG_PERINTAH:
        return keluar([Keputusan("deny", f"Perintah lebih dari {BATAS_PANJANG_PERINTAH // 1024} KB tidak bisa diperiksa "
                                         f"pagar tepat waktu. {SARAN_PANJANG}")])
    if ANAK["ya"]:
        return periksa_payload(data, cmd, cwd)
    # Jalur ini hanya untuk pemanggilan langsung (uji, Antigravity); lewat run_hook.sh induknya ada di sana (1.11.0).
    # 1.5.0 A (review keamanan putaran 1, KRITIS): pemeriksaan berjalan di PROSES ANAK; induk (tanpa regex berat)
    # menunggu paling lama TENGGAT_DETIK lalu membunuh anak dan MENOLAK. Timer di proses yang sama tidak bisa
    # menyela regex C yang memegang GIL, sehingga tenggat bisa terlambat sampai melewati batas waktu hook (30 s) yang
    # MELOLOSKAN perintah.
    try:
        r = subprocess.run([sys.executable, "-I", "-S", os.path.abspath(__file__), "--anak"], input=json.dumps(data).encode("utf-8"),
                           capture_output=True, timeout=TENGGAT_DETIK)
    except subprocess.TimeoutExpired:
        sys.stderr.write(f"DITOLAK PAGAR AgentForge: pemeriksaan perintah melewati {TENGGAT_DETIK} detik, jadi perintah "
                         f"ditahan. {SARAN_PANJANG}\n")
        return 2
    sys.stdout.buffer.write(r.stdout)  # byte apa adanya: `-I` mengabaikan PYTHONIOENCODING (1.11.0)
    sys.stderr.buffer.write(r.stderr)
    if r.returncode not in (0, 2):
        sys.stderr.write(f"PAGAR AgentForge: pemeriksa anak berhenti tidak wajar (exit {r.returncode}); perintah "
                         "ditahan. Lapor ke User.\n")
        return 2
    return r.returncode


ANAK = {"ya": False, "mulai": 0.0}


# Variabel yang diisi teks TETAP lalu dipakai di perintah yang sama dinilai seperti nilainya ditulis langsung (1.7.2). Hanya bila
# penugasannya pasti berjalan (bukan di dalam blok, subshell, atau sesudah `||`), satu-satunya, dan nilainya huruf biasa.
_NILAI_TETAP = re.compile(r"[A-Za-z0-9_./:@+ -]*[A-Za-z0-9_./:@+-][A-Za-z0-9_./:@+ -]*")
_TUGAS_TETAP = re.compile(r"([A-Za-z_]\w*)=(?:\"([^\"]*)\"|'([^']*)'|([^\s;&|\"'<>()$`\\]+))[ \t]*(?:;(?!;)|\n|&&|$)")
_VAR_SHELL = re.compile(r"PWD|OLDPWD|S?RANDOM|SECONDS|LINENO|REPLY|_|OPT\w+|MAPFILE|BASH\w*|EPOCH\w*|COPROC|DIRSTACK|FUNCNAME|GROUPS|"
                        r"PIPESTATUS|SHLVL|E?UID|PPID|HIST\w*|COLUMNS|LINES|HOME|PATH|IFS")
_PENGISI_VAR = r"\b(?:read|mapfile|readarray|getopts|unset|declare|typeset|local|readonly|export|let|for|select|wait|printf\s+-v)"


def _samaran(cmd: str) -> tuple[str, list[tuple[int, int]]] | None:
    """`cmd` dengan isi kutip, komentar, dan heredoc disamarkan (panjang tetap), beserta letak isi heredoc. None bila tidak pasti."""
    keluar_, badan, tumpukan, penutup, letak = [], [], [], None, 0
    for b in cmd.split("\n"):
        if penutup is not None:
            badan.append((letak, letak + len(b) + 1))
            keluar_.append("x" * len(b))
            if (b.lstrip("\t") if penutup[1] else b) == penutup[0]:
                penutup = None
        else:
            samar, tumpukan = _samarkan_lanjut(b, tumpukan)
            m0 = re.search(r"(?<!<)<<(?!<)-?[ \t]*", samar)
            if m0:
                m = _baca_penutup(b, m0.end())
                if not m or tumpukan or b.endswith("\\") or re.search(r"(?<!<)<<(?!<)", samar[m[2]:]):
                    return None
                penutup = (m[0], "-" in m0.group())
            keluar_.append(samar)
        letak += len(b) + 1
    return None if penutup or tumpukan else ("\n".join(keluar_), badan)


def sisipkan_tetap(cmd: str) -> str:
    asli, dari = cmd, 0
    if ALAT["nama"] == "PowerShell" or "$" not in cmd or not _TUGAS_TETAP.search(cmd):
        return cmd
    for _ in range(12):
        dibaca = _samaran(cmd)
        if dibaca is None:
            return asli
        samar, badan = dibaca
        if re.search(r"(?<![\w./-])(?:eval|source|trap|alias|function|shopt|coproc)\b|(?:^|[\s;&|({])\.\s|\(\)|\bset\s+-\w*k|\bIFS=|\$\{!|"
                     r"\b(?:declare|typeset|local)\s[^;\n]*?-\w*n", samar):
            return asli
        m = next((m for a in re.finditer(r"(?:^|[;\n&])[ \t]*(?=[A-Za-z_]\w*=)", samar) if a.end() >= dari
                  for m in [_TUGAS_TETAP.match(cmd, a.end())] if m), None)
        if not m:
            return cmd
        dari = m.end(1)
        nama, nilai = m.group(1), next(g for g in m.groups()[1:] if g is not None)
        depan = samar[:m.start()].rstrip()
        if _VAR_SHELL.fullmatch(nama) or not _NILAI_TETAP.fullmatch(nilai) or depan.endswith("|") or cmd[:m.start()].endswith("\\\n") or any(
                len(re.findall(buka, depan)) != len(re.findall(tutup, depan)) for buka, tutup in (
                    (r"\(", r"\)"), (r"\{", r"\}"), (r"\bif\b", r"(?:^|[;\n&|])\s*fi\b"), (r"\bdo\b", r"(?:^|[;\n&|])\s*done\b"),
                    (r"\bcase\b", r"(?:^|[;\n&|])\s*esac\b"))):
            continue
        n = re.escape(nama)
        terang = "".join(cmd[a:b] for a, b in zip([0, *(y for _, y in badan)], [*(x for x, _ in badan), len(cmd)])).replace("\\\n", "")  # tanpa isi heredoc
        if len(re.findall(rf"(?<![\w$.-]){n}(?:\[[^\]]*\])?\+?=", terang)) != 1 or re.search(  # diisi sekali saja di mana pun
                rf"\$\{{{n}[^\w}}]|(?:\\|\$)\$\{{?{n}\b|(?<!\$)\{{{n}\}}|\b{n}(?:\+\+|--)|(?:\+\+|--){n}\b", cmd) or re.search(
                _PENGISI_VAR + rf"\b[^;&|\n]*?(?:[\s'\"](?:-\w+)?['\"]?{n}(?!\w)|(?<! in)\s['\"]?\$)", terang) or re.search(rf"printf\s+-v\S*{n}\b", terang):
            continue
        batas = len(cmd)
        if depan.endswith("&&"):  # `a && S=x && b $S; c $S`: di `c` nilainya belum tentu terisi
            putus = re.search(r";|\n|\|\|", samar[m.end() if cmd[:m.end()].endswith("&&") else m.end() - 1:])
            batas = (m.end() if cmd[:m.end()].endswith("&&") else m.end() - 1) + putus.start() if putus else batas
        wilayah = [(w.start(), w.end(), w.group()) for w in _POLA_WILAYAH_KUTIP.finditer("".join(
            "x" if any(a <= i < b for a, b in badan) else ch for i, ch in enumerate(cmd)) if badan else cmd)]
        if "'" in terang and any(g[0] == '"' and (g.count("$(") > g.count(")") or g.count("`") % 2 or (
                "'" in g and ("$(" in g or "`" in g))) for _, _, g in wilayah):
            return asli  # kutip bersarang di dalam substitusi: letaknya tidak pasti
        hasil, letak = [], 0
        for p in re.finditer(rf"\$(?:{n}(?!\w)|\{{{n}\}})", cmd):
            if not m.end() <= p.start() < batas or any(a <= p.start() < b for a, b in badan):
                continue
            kutip = next((g[0] for a, b, g in wilayah if a <= p.start() < b), "")
            if not kutip and samar[p.start()] != "$" and p.group(0)[1] != "{":  # `${S}` memang disamarkan
                return asli
            if kutip not in ("", '"') or (not kutip and " " in nilai and re.search(r"(?:^|[\s;&|(])\w+=\S*$", cmd[:p.start()])):
                continue
            hasil += [cmd[letak:p.start()], nilai]
            letak = p.end()
        cmd = "".join([*hasil, cmd[letak:]])
        if len(cmd.encode("utf-8")) > BATAS_PANJANG_PERINTAH:
            return asli
    return cmd


# Isi variabel yang dirakit: teks berkutip, `$HOME/..`, `$PWD/..`, variabel lain di perintah yang sama, `$(echo x)` (1.8.0)
_POTONG_ISI = r"\"[^\"`\\\n]*\"|'[^'\n]*'|\$\((?:echo|printf)[ \t][^()`\n]*\)|[^\s;&|()<>`'\"\\]"
_RAKIT_SH = re.compile(rf"(?<![^\s;&|(])(?P<nama>[A-Za-z_]\w*)\+?=(?:(?P<isi>(?:{_POTONG_ISI})+)(?=[\s;&|)]|$))?|\$(?:\{{(?P<a>\w+)\}}|(?P<b>[A-Za-z_]\w*))")
_RAKIT_PS = re.compile(r"\$(?P<nama>\w+)\s*[-+*/%]?=(?!=)(?:\s*(?P<isi>\"[^\"`\n]*\"|'[^'\n]*'|\$(?:env:)?\w+(?:\.Path)?)(?=\s*(?:[;\n})]|$)))?|"
                       r"\$(?:\{(?P<a>\w+)\}|(?P<b>\w+))(?![\w:\[]|\.\w)")


# `$d = Join-Path deploy secrets` dibaca `$d = "deploy/secrets"` (1.8.0, laporan Databeat)
_KUTIP = "'\""
_KATA_PS = r"(\"[^\"`\n]*\"|'[^'\n]*'|[\w.$:~/\\-]+)"
_GABUNG_PS = re.compile(rf"(?:(\$\w+[ \t]*=[ \t]*)\(?|\()[ \t]*Join-Path[ \t]+(?:-Path[ \t]+)?{_KATA_PS}[ \t]+(?:-ChildPath[ \t]+)?{_KATA_PS}[ \t]*\)?", re.I)


def rakit_variabel(cmd: str) -> str:
    """`cmd` dengan pemakaian variabel ditulis sebagai isinya (`D="$HOME/.aws"; cat "$D/credentials"`). Hanya bacaan TAMBAHAN: isi yang memuat
    tanda baca shell atau substitusi lain tidak ditulis, dan penugasannya sendiri tidak diubah."""
    ps, isi_var = ALAT["nama"] == "PowerShell", {}
    pola = _RAKIT_PS if ps else _RAKIT_SH
    if ps:
        for _ in range(3):  # bersarang; `gc (Join-Path deploy secrets)` tanpa variabel (1.8.1)
            cmd = _GABUNG_PS.sub(lambda m: f'{m[1] or ""}"{m[2].strip(_KUTIP)}/{m[3].strip(_KUTIP)}"', cmd)

    def kunci(m) -> str:
        nama = m["nama"] or m["a"] or m["b"]
        return nama.lower() if ps else nama

    def ganti(m) -> str:
        nama = kunci(m)
        if not m["nama"]:
            if ps and re.search(r"(?:^|[;|{(=\n])\s*$", cmd[max(0, m.start() - 40):m.start()]):
                return m.group(0)  # PowerShell: `$x` di awal pernyataan mencetak isinya, tidak menjalankannya
            return isi_var.get(nama, m.group(0))
        isi_var.pop(nama, None)
        potong = [m["isi"]] if ps else re.findall(_POTONG_ISI, m["isi"] or "")
        if not m["isi"] or m.group(0)[:m.start("isi") - m.start()].rstrip()[-2] in "-+*/%" or any(k[0] == "'" and "$" in k for k in potong):
            return m.group(0)
        isi = "".join(k[1:-1] if k[0] in "'\"" else k for k in potong)
        isi = re.sub(r"\$\((?:echo|printf)[ \t]+(?:-[neE]+[ \t]+|%s[ \t]+)?([^()]*)\)", r"\1", isi)
        isi = pola.sub(lambda v: v.group(0) if v["nama"] else isi_var.get(kunci(v), v.group(0)), isi)
        if len(isi) <= 1000 and not re.search(r"[;&|<>()'\"#`\n]", isi):
            isi_var[nama] = re.sub(r"\s", "_", isi) if ps else isi  # PowerShell tidak memecah isi variabel pada spasi
        return m.group(0)
    hasil = pola.sub(ganti, cmd)
    return hasil if len(hasil.encode("utf-8")) <= BATAS_PANJANG_PERINTAH else cmd


# `for f in a.py b.py; do git add "$f"; done` dengan daftar harfiah = `git add a.py b.py`
_FOR_ADD = re.compile(r"\bfor[ \t]+(\w+)[ \t]+in[ \t]+((?:[\w./@+-]+[ \t]+){0,200}[\w./@+-]+)[ \t]*[;\n]\s*do\s+git[ \t]+add[ \t]+((?:--[ \t]+)?)"
                      r"(\"?)\$(?:\1|\{\1\})\4[ \t]*[;\n]\s*done\b(?![\w./-])")
# `cd <subfolder folder sementara> && rm -rf lama` = `rm -rf <subfolder>/lama`. `&&` memastikan `cd`-nya berhasil; sasaran tanpa `..`,
# jalur mutlak, variabel, atau wildcard. Didahului hanya awal perintah, `;`, `&&`, atau `(` (`a || cd x && rm` bisa berjalan di folder lama).
_CD_RM = re.compile(r"((?:^|[;\n(]|&&)[ \t]*)cd[ \t]+(\"?)((?:/tmp/|/var/tmp/|(?:[A-Za-z]:|/[A-Za-z])/Users/[\w.-]+/AppData/Local/Temp/)[\w./-]+)\2[ \t]*&&[ \t]*"
                    r"rm[ \t]+(-rf|-fr)((?:[ \t]+[\w.][\w./-]*)+)[ \t]*(?=&&|;|\n|\)|$)")


def tulis_sasaran(cmd: str) -> str:
    """Dua bentuk harian yang sasarannya pasti ditulis ulang dengan sasaran langsung, lalu dinilai seperti biasa (1.7.2)."""
    if ALAT["nama"] == "PowerShell" or re.search(r"\b(?:cd|git|rm)[ \t]*\(\)|\b(?:function|alias)\b", cmd):
        return cmd

    def gabung(m) -> str:
        nama = m.group(5).split()
        # `[ -d /tmp/x ] ||` lalu `cd` di baris berikutnya: `cd` bisa dilewati, jadi sasarannya tidak pasti
        if any(".." in x or not x.strip("./") for x in (m.group(3), *nama)) or m.string[:m.start()].rstrip(" \t\r\n\\").endswith("|"):
            return m.group(0)
        return f"{m.group(1)}cd {m.group(3)} && rm {m.group(4)} " + " ".join(f"{m.group(3).rstrip('/')}/{n}" for n in nama) + " "
    if "git" in cmd and "for" in cmd:
        cmd = _FOR_ADD.sub(lambda m: f"git add {m.group(3)}{m.group(2)}", cmd)
    hasil = _CD_RM.sub(gabung, cmd) if "rm" in cmd else cmd
    return hasil if len(hasil.encode("utf-8")) <= BATAS_PANJANG_PERINTAH else cmd


def _tulis_mktemp(cmd: str) -> str:
    """`D=$(mktemp -d); ..; rm -rf "$D"`: sasaran `"$D"` PERSIS ditulis sebagai folder sementara. Bentuk lain (`"$D/"*`, `cd "$D" && rm -rf src`)
    tetap dinilai apa adanya: bila mktemp gagal, D kosong dan yang terhapus `/*` atau isi proyek, sedangkan `rm -rf ""` tidak menghapus apa pun (1.7.3)."""
    ditandai = sisipkan_tetap(_ISI_MKTEMP.sub(r"\1/tmp/hasil-mktemp-\2", cmd))  # hanya terisi bila D diisi sekali, sebelum dipakai
    for nama in {m.group(2) for m in _ISI_MKTEMP.finditer(cmd)}:
        tanda, bentuk = f"/tmp/hasil-mktemp-{nama}", r"(\brm[ \t]+-(?:rf|fr)[ \t]+)(\"?){}\2(?=[ \t]*(?:[;\n)]|&&|\|\||\d?>|&>|$))"
        dipakai = re.compile(bentuk.replace("{}", rf"\$(?:{nama}|\{{{nama}\}})"))
        if len(dipakai.findall(cmd)) == len(re.findall(bentuk.replace("{}", tanda), ditandai)):
            cmd = dipakai.sub(rf"\g<1>{tanda}", cmd)
    return cmd


def periksa_payload(data: dict, cmd: str, cwd: str) -> int:
    if ALAT["nama"] == "PowerShell":
        cmd = re.sub(r"(?i)((?:^|[;\n&|{(])[ \t]*cd)(?=\.\.[ \t]*(?:[;\r\n&|)}]|$))", r"\1 ", _tanpa_properti_key(cmd))  # `cd..` = `cd ..`
    elif "mktemp" in cmd:
        cmd = _tulis_mktemp(cmd)
    cmd = tulis_sasaran(sisipkan_tetap(cmd))
    KONTEKS["menampilkan"] = _hanya_menampilkan(cmd)
    KONTEKS["isi_temp"] = _temp_diisi(cmd)
    KONTEKS["keluaran_dipakai"] = bool(_KELUARAN_DIPAKAI.search(cmd))
    # `sort -o x`, `uniq - x`, `--files0-from`: menulis daftarnya ke berkas atau membaca isinya, sama seperti `>`
    KONTEKS["nama_saja"] = ALAT["nama"] == "Bash" and KONTEKS["menampilkan"] and not re.search(
        r"[<>]|\b(?:sort|uniq|wc)\b[^|;&\n]*\s-(?:\w*o|-|\s|$)", re.sub(r"2>\s*(?:/dev/null|&1)", "", cmd))
    KONTEKS["cmd"] = bool(re.search(r"(?i)\bcmd\b|\.(?:bat|cmd)\b|comspec", cmd))
    # Pelonggaran 1.11.1 hanya untuk bash: Antigravity mengirim nama alat Bash juga untuk PowerShell, dan bash bisa memanggil `powershell -c '..'`.
    # `PowerShell.` = akhir kalimat di teks yang ditulis, bukan nama program (laporan Sootea).
    KONTEKS["pasti_bash"] = ALAT["nama"] == "Bash" and os.environ.get("DEVAGENT_PLATFORM") != "antigravity" and not re.search(
        r"(?i)(?:powershell|pwsh)(?!\.(?!exe\b))", re.sub(r"[\"'\\]", "", cmd))
    if _BERKAS_IZIN.search(cmd):  # teks utuh, termasuk isi heredoc
        KUMPULAN.append(Keputusan("ask", "Perintah menyebut berkas izin sementara milik User (`~/.agentforge/`); agent tidak membuat atau "
                                         "mengubahnya. Melihat izinnya: `python tools/izin_pagar.py status`."))
    # Periksa dua bentuk: (1) sambungan baris digabung seperti shell, (2) apa adanya (baris baru = pemisah).
    # Keputusan digabung; tolak menang. Bentuk kedua menangkap backtick-baris-baru yang di bash bukan sambungan.
    # Bentuk ketiga (review 6, B1): `#` TIDAK dianggap komentar dan `\`+LF tetap pemisah, supaya `#` yang di shell
    # bukan komentar (`x\ #`, di dalam backtick/$'...', cmd.exe) tidak menyembunyikan perintah sesudahnya.
    # Setiap normalisasi MENAMBAH varian, tidak mengganti teks asli (review 7, RENDAH-3). Satu pengecualian: `sambung_pasti`, hanya bila
    # shellnya pasti bash; PowerShell tidak menyambung baris dengan `\` (1.11.1).
    tanpa_heredoc = buang_heredoc(cmd)
    if ALAT["nama"] != "PowerShell" and kutip_terbuka(tanpa_heredoc):
        KUMPULAN.append(Keputusan("ask", "Pagar membaca kutip/`$(`/`${`/backtick yang tidak tertutup (atau batas heredoc "
                                         "yang tidak dikenal), jadi perintah sesudahnya tidak bisa diperiksa pasti. Rapikan "
                                         "kutipnya atau pecah perintahnya (review keamanan R4)."))
    pasti = sambung_pasti(cmd) if KONTEKS["pasti_bash"] else cmd
    varians = [(gabung_sambungan(tanpa_heredoc), True), (pasti, True), (pasti, False)]
    if re.search(r"\$\{?IFS", cmd):
        # Setiap bentuk IFS juga dibaca sebagai PEMISAH (bacaan kedua; tolak menang): `${IFS@L}`, `${IFS:+$IFS}`
        # (review R3 K4). Bacaan pertama (_IFS_PEMISAH) membaca bentuk lain sebagai teks.
        varians.append((re.sub(r"\$\{IFS(?:[^{}]|\{[^{}]*\})*\}|\$IFS\b", " ", tanpa_heredoc), True))
    if ALAT["nama"] != "PowerShell":
        # Penugasan literal sederhana di perintah yang sama dibaca sebagai nilainya (`t=AGENTS.md; rm $t`,
        # `c=push; git $c origin main`; review keamanan R4 T5). Bacaan tambahan; tolak menang.
        penugasan = [(m.start(), m.group(1), m.group(2)) for m in re.finditer(
            r"(?:^|[\s;&|(])([A-Za-z_]\w*)=([^\s;&|()<>$`'\"\\]+)(?=[\s;&|)]|$)", tanpa_heredoc)]
        if penugasan:
            nama_var = sorted({n for _, n, _ in penugasan})
            pola_var = r"\$(?:\{(" + "|".join(map(re.escape, nama_var)) + r")\}|(" + \
                "|".join(map(re.escape, nama_var)) + r")(?!\w))"

            def _nilai_terakhir(m):
                # nilai penugasan TERAKHIR sebelum posisi pemakaian (`t=A; rm $t; t=B` = `rm A`; review R5 RENDAH)
                nama = m.group(1) or m.group(2)
                sebelum = [v for pos, n, v in penugasan if n == nama and pos < m.start()]
                return sebelum[-1] if sebelum else m.group(0)
            ganti = re.sub(pola_var, _nilai_terakhir, tanpa_heredoc)
            if ganti != tanpa_heredoc:
                varians.append((ganti, True))
    dirakit = untuk_proyek = rakit_variabel(tanpa_heredoc)
    if all(dirakit != v for v in (cmd, tanpa_heredoc, *(v for v, _ in varians))):
        varians.append((dirakit, True))
    else:
        dirakit = None
    if "<#" in cmd:
        tanpa_blok = re.sub(r"<#.*?#>", " ", cmd, flags=re.S)  # komentar blok PowerShell (review 6, B10)
        varians += [(tanpa_blok, True), (tanpa_blok, False)]
    for varian, komentar in varians:
        CWD_STATUS["tidak_pasti"] = False
        CWD_KANDIDAT[:] = kandidat_cwd(varian, cwd)
        DR.DASAR_NAMA_PENDEK[:] = CWD_KANDIDAT  # nama pendek 8.3 diselesaikan terhadap folder kandidat (1.5.0 A)
        MODE_PECAH["komentar"] = komentar
        simpan = dict(STATUS)
        sebelum = len(KUMPULAN)
        periksa_semua(varian, cwd)
        if varian is dirakit:  # hanya menambah penolakan: `S="$PWD/src"; grep -rn x "$S"` tidak ikut ditanya (1.8.0)
            KUMPULAN[sebelum:] = [k for k in KUMPULAN[sebelum:] if k.jenis == "deny"]
        STATUS.clear(); STATUS.update(simpan)
    MODE_PECAH["komentar"] = True
    hasil = jalankan_pagar_proyek(data, KUMPULAN)
    # Larangan proyek juga melihat isi variabel (1.8.1, laporan Pochi). Dibandingkan dengan teks ASLI yang diterima pagar proyek: di Bash,
    # `sisipkan_tetap` sudah menulis isinya ke `cmd` (1.9.0, laporan Databeat). Isi heredoc yang dijalankan shell ikut dinilai tanpa
    # `<<`, karena pagar proyek biasanya membuang isi heredoc (1.11.0, laporan Databeat)
    asli = (data.get("tool_input") or {}).get("command") or ""
    if (KONTEKS["heredoc_shell"] or untuk_proyek not in (asli, buang_heredoc(asli))) and not any(k.jenis == "deny" for k in hasil):
        rakit = dict(data, tool_input=dict(data.get("tool_input") or {}, command=untuk_proyek))
        hasil = hasil + [k for k in jalankan_pagar_proyek(rakit, []) if k.jenis == "deny"]
    return keluar(hasil)


if __name__ == "__main__":
    import time as _time
    ANAK["ya"] = "--anak" in sys.argv[1:]
    ANAK["mulai"] = _time.monotonic()
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except BaseException as e:  # fail-closed: galat pagar = perintah ditahan
        print(f"PAGAR AgentForge galat ({type(e).__name__}); perintah ditahan. Lapor ke User.", file=sys.stderr)
        sys.exit(2)
