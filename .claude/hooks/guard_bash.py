#!/usr/bin/env python3
"""Hook PreToolUse (matcher: Bash) - pagar perintah shell untuk Claude Code.

Menegakkan secara teknis (bukan pengganti aturan, hanya pagar):
  AGENTS.md 19C   : larangan membaca/mencetak rahasia (termasuk jalan memutar)
  AGENTS.md 34    : larangan staging massal, --no-verify, mematikan git hook
  AGENTS.md 35-36 : operasi Git destruktif, push/merge ke default branch, force push
  AGENTS.md 36B.7 : agent tidak membuat / me-merge / menutup PR lewat CLI
  AGENTS.md 43F.1 : larangan git stash di repo ber-worktree paralel
  AGENTS.md 14/14B: dependensi baru & alat pihak ketiga butuh ACC (ask)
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

import fnmatch
import functools
import json
import os
import posixpath
import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = os.environ.get("CLAUDE_PROJECT_DIR") or str(Path(__file__).resolve().parents[2])
sys.path.insert(0, str(Path(ROOT) / "tools"))
try:
    import daftar_rahasia as DR  # noqa: N812
    GALAT_DR = ""
except ModuleNotFoundError:
    DR, GALAT_DR = None, "tools/daftar_rahasia.py tidak ditemukan"
except Exception as _e:  # noqa: BLE001 - mis. tools/daftar_rahasia_proyek.py tidak sah (fail-closed)
    DR, GALAT_DR = None, str(_e)

DEFAULT_BRANCH_TETAP = {"main", "master"}
BATAS_PANJANG_PERINTAH = 16 * 1024  # byte UTF-8; di atasnya ditolak (review 1.4.2 putaran 5, keputusan User)
TENGGAT_DETIK = 10  # pemeriksaan lebih lama = tolak; batas waktu hook 30 s (review 1.4.2 putaran 6, keputusan User)
SARAN_PANJANG = ("Pecah menjadi beberapa perintah, atau tulis DATA panjang (pesan commit, teks) ke berkas lewat alat "
                 "Write lalu rujuk berkasnya (mis. `git commit -F <berkas>`); perintah terlarang tetap dilarang di "
                 "dalam skrip.")


SHELL = {"bash", "sh", "zsh", "dash", "ksh", "fish", "pwsh", "powershell", "powershell.exe", "pwsh.exe",
         "cmd", "cmd.exe", "bash.exe", "sh.exe"}
# Pembungkus: nama -> (opsi yang mengambil nilai, jumlah argumen posisi yang dilewati sebelum perintah)
PEMBUNGKUS = {
    "sudo": ({"-u", "-g", "-C", "-h", "-p"}, 0), "doas": ({"-u"}, 0), "command": (set(), 0),
    "builtin": (set(), 0), "exec": ({"-a"}, 0), "nohup": (set(), 0), "time": ({"-f", "-o"}, 0),
    "env": ({"-u", "-C", "-S", "--chdir", "--unset", "--split-string"}, 0), "nice": ({"-n"}, 0), "ionice": ({"-c", "-n", "-p"}, 0),
    "chrt": (set(), 1), "timeout": ({"-s", "-k", "--signal", "--kill-after"}, 1),
    "stdbuf": ({"-i", "-o", "-e"}, 0), "watch": ({"-n"}, 0),
    # `-i`/`-l`/`-e`/`--replace` hanya menerima nilai yang MENEMPEL (`xargs -i rm F` menjalankan rm; review R11)
    "xargs": ({"-a", "-I", "-n", "-P", "-d", "-L", "-s", "-E", "--arg-file", "--delimiter",
               "--max-args", "--max-procs", "--max-chars"}, 0),
    "parallel": ({"-j", "-S", "--jobs"}, 0),
    # Git Bash/Linux: `winpty rm X`, `setsid rm X`, `busybox rm X` menjalankan perintah sesudahnya (review R2 T6)
    "winpty": (set(), 0), "setsid": (set(), 0), "busybox": (set(), 0),
    # `taskset MASK cmd`, `flock FILE cmd` (review R3 RENDAH/security)
    "taskset": (set(), 1), "flock": ({"-w", "--wait", "--timeout", "-E", "--conflict-exit-code"}, 1),  # taskset -c = bendera
    "unbuffer": (set(), 0),
    # penjalan umum (review R10): perintah di dalamnya diperiksa seperti biasa
    "strace": ({"-e", "-o", "-p", "-s", "-u", "-E"}, 0), "ltrace": ({"-e", "-o", "-p", "-s", "-u"}, 0),
    "unshare": (set(), 0), "fakeroot": (set(), 0), "corepack": (set(), 0),
    "systemd-run": ({"-p", "-u", "-E"}, 0),
}
PEMBACA_AMAN_RAHASIA = {"ls", "dir", "test", "[", "stat", "file", "git-check-ignore", "git-ls-files", "git-status"}
TARGET_TERLINDUNG = re.compile(
    r"(^|[/\\])(default-branch|perintah-cek|sinkron_adapter\.py|guard_\w+\.py|pagar_proyek\w*\.\w+|run_hook\.sh|daftar_rahasia(_proyek)?\.py|"
    r"pre-commit|pre-push|AGENTS\.md|CLAUDE\.md)$", re.IGNORECASE)


PATH_TERLINDUNG = re.compile(
    r"(\.git[/\\]hooks|tools[/\\]git-hooks|\.claude[/\\](hooks|agents|skills|settings)|\.agents[/\\](rules|prompts|hooks|agents|skills|workflows)|\.agents[/\\](hooks|rules)\.json|\.gemini[/\\]|GEMINI\.md$|"
    r"tools[/\\](default-branch|perintah-cek|daftar_rahasia(_proyek)?\.py|cek_|pindai_|bukti_review)|(^|[/\\])(AGENTS|CLAUDE)\.md$)",
    re.IGNORECASE)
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
# `.claude/hooks/pagar_proyek.py` (opsional) dijalankan SETELAH pemeriksaan kit. DENY kit selalu menang (pagar
# proyek tidak dijalankan). Pagar proyek boleh MENAMBAH deny/ask, dan hanya boleh mengubah ASK berkode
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
    return _terlindung_tetap(target, tuple(CWD_KANDIDAT), CWD_STATUS["tidak_pasti"], os.environ.get("DEVAGENT_CWD_TIDAK_PASTI"))


@functools.lru_cache(maxsize=4096)  # target sama terhadap puluhan folder kandidat dihitung sekali; kuncinya semua masukan
def _terlindung_tetap(target: str, _kandidat: tuple, _pasti: bool, _env) -> bool:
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
                "tools/bukti_review.py", "pre-commit", "pre-push", "guard_bash.py", "run_hook.sh", "settings.json",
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
    return any(TARGET_TERLINDUNG.search(c) or PATH_TERLINDUNG.search(c) or re.search(r"(^|/)\.git/.", c, re.I)
               for c in calon if c)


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
    # kutip pembuka di kelas pendahulu: `bash -c 'cd .claude && rm settings.json'` (review R10)
    pola = r"(?:^|[;&|\n(){'\"`@]|\s)(cd|chdir|pushd|push-location|set-location|sl)(?:\s+|(?=/d\s))([^;&|\n)]*)"
    for m in re.finditer(pola, cmd, re.IGNORECASE):
        try:
            tok = shlex.split(m.group(2), posix=True)
        except ValueError:
            tok = [a.strip("'\"") for a in m.group(2).split()]
        if len(tok) > 1 and tok[0].lower() == "/d":  # cmd: `cd /d <folder>`
            tok = tok[1:]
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
        if "$" in d or "`" in d or "%" in d:
            CWD_STATUS["tidak_pasti"] = True  # tujuan cd dari variabel (review 7, RENDAH-4)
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
            hasil.append(f"{interp} -c {shlex.quote(chr(10).join(isi))}")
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
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*\+?=", t):  # `X+=1 rm F` juga penugasan awalan (review R10)
            if ENV_TERLARANG.match(t.split("=", 1)[0].rstrip("+")):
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
                if o in ambil_nilai and "=" not in o:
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
            tolak(f"Refspec glob `git {sub} ... {a}` dapat menimpa default branch lokal; tujuan glob hanya boleh "
                  "`refs/remotes/` atau `refs/tags/` (AGENTS.md 36).")
        if not dst:
            continue
        m = re.fullmatch(r"refs/remotes/([^/]+)/(.+)", dst_bersih)
        if m and m.group(2) in defaults and not (remote_bernama(sumber, cwd) and m.group(1) == sumber
                                                 and nama_ref(src).casefold() == m.group(2).casefold()):
            tolak(f"`git {sub} ... {a}` menulis salinan remote default branch dari sumber lain (AGENTS.md 36).")
        if nama_ref(dst) in defaults:
            d = nama_ref(dst)
            dari_remote = remote_bernama(sumber, cwd) and nama_ref(src).casefold() == d.casefold()
            if not dari_remote:
                tolak(f"`git {sub} {sumber} {a}` menimpa default branch lokal dari sumber selain default branch remote "
                      f"terdaftar; sinkron sah: `git pull --ff-only origin {d}` atau `git fetch origin {d}:{d}` "
                      "(AGENTS.md 36B butir 8-9).")


# Opsi global git (sebelum subperintah). Yang tidak dikenal = tolak: opsi bernilai yang tak dikenal bisa menggeser
# pembacaan subperintah (review independen 1.2.2: `git --attr-source HEAD push origin main`).
OPSI_GIT_BERNILAI = ("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--config-env", "--super-prefix",
                     "--attr-source", "--list-cmds")
OPSI_GIT_BENDERA = ("-p", "--paginate", "-P", "--no-pager", "--bare", "--no-replace-objects", "--literal-pathspecs",
                    "--glob-pathspecs", "--noglob-pathspecs", "--icase-pathspecs", "--no-optional-locks",
                    "--no-lazy-fetch", "--no-advice", "-v", "--version", "-h", "--help", "--html-path", "--man-path",
                    "--info-path", "--exec-path")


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
            i += 2 if t in ("-c", "--config-env") else 1
        elif t in ("-C", "--git-dir", "--work-tree", "--namespace") or t.startswith(("--git-dir=", "--work-tree=")):
            lokasi_lain = True
            if t == "-C" and i + 1 < len(tok):
                cwd_git = os.path.join(cwd_git, tok[i + 1])
            i += 1 if "=" in t else 2
        elif t in OPSI_GIT_BERNILAI or t.startswith(tuple(o + "=" for o in OPSI_GIT_BERNILAI if o.startswith("--"))):
            i += 1 if "=" in t else 2
        elif t.startswith("--exec-path="):
            tolak("`git --exec-path=<folder>` menjalankan program git dari folder lain (setara GIT_EXEC_PATH).")
        elif t in OPSI_GIT_BENDERA:
            i += 1
        else:
            tolak(f"Opsi global git `{t}` tidak dikenal pagar; tulis subperintah tanpa opsi itu (AGENTS.md 36).")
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
            tolak("`xargs ... git add` / `find -exec git add` menambah daftar berkas massal; pakai pathspec "
                  "spesifik yang tertulis (AGENTS.md 34).")
        for a in args:
            k = kluster_pendek(a)
            if a in (".", "./", "*", ":/", ":/*", ":(top)") or a.endswith("/.") \
                    or opsi(a, "--all", "--update", "--force", "--no-ignore-removal", "--pathspec-from-file") \
                    or (k and set(k) & set("Auf")):
                tolak("Staging massal / paksa dilarang (AGENTS.md 34). Pakai pathspec spesifik: "
                      "git add <berkas> (daftar dari `git diff --name-only`).")
            if a.startswith((":!", ":^", ":(exclude", ":(top", ":(glob", ":(icase")):
                tolak("Pathspec magic (`:!`, `:(exclude)` dll.) pada git add = staging massal (AGENTS.md 34).")
            if "$" in a or "`" in a:
                tolak("Variabel/substitusi di git add = daftar berkas tidak pasti/massal (AGENTS.md 34).")
            if re.fullmatch(r"(\.\./?)+|\*\*.*|\.\.[/\\].*", a) or (a.startswith("/") and a.rstrip("/") == git_out(["rev-parse", "--show-toplevel"], cwd)):
                tolak("Pathspec `..`/`**`/root repositori pada git add = staging massal (AGENTS.md 34).")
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
                tolak("`git commit -a`/`--all`/`--no-verify` dilarang (AGENTS.md 34; jangan melewati git hook). "
                      "Pakai: git add <berkas> lalu git commit -m \"...\" -- <berkas>.")
            for ch in kluster_pendek(a):
                if ch in "mFCct":
                    break
                if ch in "an":
                    tolak("`git commit -a...`/`-n` dilarang (AGENTS.md 34).")
            if a in (".", "./", "*", ":/", ":/*") or a.endswith("/.") or a.startswith((":!", ":^", ":(")) \
                    or "$" in a or "`" in a or re.fullmatch(r"(\.\./?)+|\*\*.*", a):
                tolak("Pathspec massal pada git commit (`.`, `:/`, `*`, magic, substitusi) setara `commit -a` "
                      "(AGENTS.md 34). Sebut berkas satu per satu setelah `--`.")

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
        cur = cabang_efektif(cwd, lokasi_lain)
        refspecs = pos[1:] if pos else []
        tujuan_list = []
        refspecs = [r_.replace("__CABANG_AKTIF__", cur) for r_ in refspecs]
        for r in refspecs:
            if "*" in r:
                tolak("Refspec push dengan `*` dapat ikut mendorong default branch (AGENTS.md 36). Sebut satu cabang literal.")
            if "$" in r or "`" in r:
                tolak("Refspec push berisi variabel/substitusi; tujuan tidak bisa dipastikan. Tulis cabang secara "
                      "literal, mis. `git push -u origin HEAD:sprint/sprint-1` (AGENTS.md 36).")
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
                tolak("Cabang tujuan push tidak bisa dipastikan (perintah berpindah cabang/folder, -C, detached HEAD). "
                      "Jalankan push sebagai perintah tersendiri dengan cabang literal, mis. "
                      "`git push -u origin HEAD:sprint/sprint-1` (AGENTS.md 36).")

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
                  "ke default branch hanya lewat PR yang di-merge User (AGENTS.md 36). Sinkron pasca-merge memakai "
                  "`git pull --ff-only origin <default>` (36B butir 8). Folder kit acuan: `git -C <folder kit> pull --ff-only`.")

    elif sub == "reset":
        if any(opsi(a, "--hard", "--merge", "--keep") for a in args):
            tolak("`git reset --hard` (dan varian yang membuang perubahan) butuh ACC eksplisit User dan "
                  "tidak dijalankan agent (AGENTS.md 35).")

    elif sub == "clean":
        if any(opsi(a, "--force") or "f" in kluster_pendek(a) for a in args):
            tolak("`git clean -f` membuang berkas yang belum dilacak (AGENTS.md 35). Laporkan ke User.")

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
            tolak("`git checkout -- <path>` / `checkout .` / `-f` membuang perubahan kerja (AGENTS.md 35). "
                  "Minta ACC User untuk membuang perubahan.")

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
            tolak("`git stash` dilarang di repositori ber-worktree paralel (AGENTS.md 43F butir 1).")
        if args and args[0] in ("drop", "clear"):
            tanya("`git stash drop/clear` membuang perubahan yang disimpan; butuh ACC User (AGENTS.md 35).")
        # stash biasa/push/pop/apply: boleh (1.3.2); tetap dilarang di repositori ber-worktree paralel (di atas).

    elif sub == "merge":
        cur = cabang_efektif(cwd, lokasi_lain)
        if cur in defaults:
            tolak(f"Merge ke default branch `{cur}` DILARANG; hanya User lewat Pull Request (AGENTS.md 36).")
        if cur == "?":
            tolak("Cabang tujuan merge tidak bisa dipastikan (perintah berpindah cabang/folder atau -C). Jalankan "
                  "`git checkout <cabang>` dan `git merge` sebagai perintah terpisah (AGENTS.md 36).")

    elif sub == "rebase":
        if any(opsi(a, "--interactive") or a == "-i" for a in args):
            tolak("Rebase interaktif tidak didukung di sesi agent dan menulis ulang histori (AGENTS.md 35).")
        tanya("Rebase menulis ulang histori; butuh ACC User (AGENTS.md 35).")

    elif sub in ("filter-branch", "filter-repo", "replace"):
        tanya("Penulisan ulang histori Git butuh ACC eksplisit User (AGENTS.md 35).")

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
            tolak("`git fetch --stdin/--refmap` membaca refspec dari luar perintah; tulis refspec langsung (AGENTS.md 36).")
        periksa_refspec_ambil("fetch", posisional(args), cwd_git, defaults)

    elif sub in ("subtree", "send-pack", "push-to-checkout"):
        if any(a.split(":")[-1].replace("refs/heads/", "") in defaults for a in args if not a.startswith("-")):
            tolak(f"`git {sub}` ke default branch dilarang (AGENTS.md 36).")
        if sub == "send-pack":
            tolak("`git send-pack` melewati alur push dan pagar; gunakan `git push` biasa (AGENTS.md 36B).")

    elif sub in ("rm", "mv") or (sub == "checkout" and args) or (sub == "restore" and any(a.startswith("--source") or a == "-s" for a in args)):
        for a in args:
            if terlindung(a):
                tolak(f"`git {sub}` pada `{a}` menghapus/memindah/membalik berkas aturan atau pagar (AGENTS.md 11; "
                      "HANDOVER_PROTOCOL 4.4). Ubah lewat alat Edit agar User ditanya.")

    elif sub in ("apply", "am"):
        tanya("`git apply/am` mengubah banyak berkas sekaligus dari patch; tinjau isinya dan pastikan tidak menyentuh "
              "berkas pagar (butuh ACC User).")

    elif sub == "config":
        pos_c = posisional(args, {"--file", "-f", "--blob", "--type", "--default", "--comment", "--value"})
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

    elif sub == "remote":
        if args and args[0] in ("add", "set-url", "rename", "set-branches", "set-head", "remove", "rm"):
            tanya(f"`git remote {args[0]}` mengubah tujuan fetch/push repo; butuh ACC User (AGENTS.md 36).")

    elif sub == "worktree":
        if args and args[0] == "remove" and any(opsi(a, "--force") or a == "-f" for a in args[1:]):
            tolak("`git worktree remove --force` dapat membuang perubahan; bersihkan hanya worktree bersih "
                  "yang sudah digabung (AGENTS.md 33).")


def cek_gh(tok: list[str]):
    if len(tok) < 2:
        return
    a1 = tok[1]
    a2 = tok[2] if len(tok) > 2 else ""
    if a1 == "pr" and a2 in ("create", "merge", "close", "ready", "edit", "review"):
        tolak(f"`gh pr {a2}` dilarang: agent tidak membuat/me-merge/menutup PR lewat CLI (AGENTS.md 36B butir 7). "
              "Buat log PR HTML dan buka tautan compare di browser User.")
    if a1 == "repo" and a2 in ("delete", "edit", "rename", "archive"):
        tolak(f"`gh repo {a2}` mengubah pengaturan repositori; agent tidak melakukannya (AGENTS.md 36B).")
    if a1 in ("secret", "variable"):
        tolak("Mengelola secret/variabel repositori adalah wewenang User (AGENTS.md 19C).")
    if a1 == "auth":
        tanya("Login/ubah autentikasi alat baru butuh ACC terpisah (AGENTS.md 36B butir 1).")
    if a1 == "api":
        tanya("`gh api` dapat mengubah repositori/remote; butuh ACC User.")


def cek_rm(tok: list[str]):
    rekursif = paksa = False
    target = []
    for a in tok[1:]:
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
        aman = target and all(
            ".." not in t and (
                re.match(r"^(/tmp/|/var/tmp/|\$TMPDIR|\$\{TMPDIR|%TEMP%|\$env:TEMP|.*[/\\]tmp[/\\])", t)
                or re.search(r"(^|[/\\])(node_modules|dist|build|\.pytest_cache|__pycache__|\.next|coverage|\.venv|venv|\.tox|\.mypy_cache|\.ruff_cache)/?$", t)
                # subfolder logs/<sub> (diabaikan Git; bukti review, skrip sekali-pakai). Dari Databeat, 24 Nov 2026:
                # fullmatch + karakter ekspansi dilarang di SELURUH token; `logs` sendiri tetap ditolak.
                or (re.fullmatch(r"(\./)?logs[/\\][^$`%~*?{}()\[\]]+", t) and not re.search(r"[$`%~{}]", t)))
            for t in target
        )
        if not aman:
            tolak("`rm -rf` di luar folder sementara/artefak build dilarang (HANDOVER_PROTOCOL 4.4). "
                  "Hapus per berkas, atau sajikan tabel penghapusan dan minta ACC (AGENTS.md 18).")


# ---------------------------------------------------------------------------
# Pemeriksa teks mentah, database, dependensi, rahasia
# ---------------------------------------------------------------------------

PEMISAH_NILAI = re.compile(r"[\s;|&<>()=,'\"`$@{}:]+")
NAMA_VAR = re.compile(r"([A-Za-z_]\w*)(?:\[[^\]]*\])?\+?=(.*)", re.DOTALL)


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
              "itu tidak bisa diperiksa pagar (AGENTS.md 19C). Sebut berkasnya langsung di perintah yang aman "
              "(`ls`, `test -f`) atau pakai `.env.example`.")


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
                  "menjalankan sesuatu atas masukannya (xargs, ForEach-Object, while read). Dilarang (AGENTS.md 19C).")


_POLA_UNDUH = re.compile(r"(curl|wget|iwr|invoke-webrequest|irm|invoke-restmethod)\b")
_POLA_PIPA_TUNGGAL = re.compile(r"(?<!\|)\|(?!\|)")  # `||` adalah OR logika, bukan pipa (review 1.4.2 putaran 4)
# Sisi kanan satu pipa: pembungkus (dengan opsi/angka), lalu interpreter, boleh berjalur, berkutip, atau .exe.
# Setiap bagian dibatasi `[^\s|]` sehingga tidak melintasi pipa lain (waktu linear; review 1.4.2 putaran 4: ReDoS).
_POLA_SISI_KANAN = re.compile(
    r"\|&?\s*((?:(?:sudo|doas|env|command|exec|nohup|time|nice|stdbuf|timeout|xargs|ionice|setsid|busybox"
    r"|[a-z_][a-z0-9_]*=[^\s|]*)(?:\.exe)?\s+(?:(?:-[^\s|]+|\d[^\s|]*)\s+)*)*)"
    r"(?:\"[^\"|\n]*[/\\]|'[^'|\n]*[/\\]|[\"']|[^\s|\"']*[/\\])?"
    r"(bash|sh|zsh|dash|ksh|fish|python3?|py|node|pwsh|powershell|iex)(?:\.exe)?[\"']?(?![a-z0-9_])(.*)")


def cari_pipa_unduhan(low: str):
    """Pipa tunggal mana pun SESUDAH kata unduhan pertama yang sisi kanannya interpreter (review 1.4.2 putaran 3-4).
    Grup: 1 pembungkus, 2 interpreter, 3 sisa teks."""
    m_u = _POLA_UNDUH.search(low)
    if not m_u:
        return None
    for m_p in _POLA_PIPA_TUNGGAL.finditer(low, m_u.end()):
        m = _POLA_SISI_KANAN.match(low, m_p.start())
        if m:
            return m
    return None


def cek_teks_mentah(cmd: str):
    low = cmd.lower()
    m_pipa = cari_pipa_unduhan(low)
    if not m_pipa:
        # Unduhan ke shell yang namanya disamarkan kutip/escape (`| b\ash`, `| ba''sh`, `| "bash"`): DITOLAK seperti
        # bentuk polosnya (korpus review R4; sebelumnya hanya DITANYA lewat aturan pipa teks)
        m_samar = cari_pipa_unduhan(re.sub(r"[\"'\\]", "", low))
        if m_samar and m_samar.group(2) in ("bash", "sh", "zsh", "dash", "ksh", "fish", "pwsh", "powershell", "iex"):
            tolak("Mengunduh lalu langsung menjalankan skrip (pipe-to-shell, nama shell disamarkan) dilarang "
                  "(HANDOVER_PROTOCOL 4.4, AGENTS.md 14B).")
    if m_pipa:
        sisa = m_pipa.group(3)
        # Data JSON dari API dibaca Python, bukan dieksekusi (laporan Pochi, 25 Nov 2026): `| python -m json.tool`
        # dan `| python -c '<kode literal>'` (stdin = data) diloloskan; kode -c yang memuat ekspansi tetap ditolak.
        # Isi kode tidak boleh melintasi `|`/`&` (review 1.4.2 putaran 4: `| python -c '..' | sh` bukan baca data).
        def kode_data(pola_c: str) -> bool:
            return bool(re.match(pola_c, sisa) and not re.search(r"\$\(|`|\$\{?\w", sisa)
                        and not re.search(r"\b(exec|eval|compile|__import__|subprocess|system|popen|runpy|importlib|"
                                          r"open|write|marshal|pickle|ctypes|code)\b", sisa))
        python = m_pipa.group(2) in ("python", "python3", "py")
        baca_data = python and (re.match(r"\s+-m\s+json\.tool\b[^|;&]*$", sisa)
                                or kode_data(r"\s+-c\s+(['\"])[^|&\n]*\1\s*$"))
        # Bendera dicek pada teks ASLI (bukan huruf kecil): `-I` (isolasi) aman, `-i` (interaktif) membaca stdin unduhan
        # sebagai kode Python sesudah -c selesai, jadi tidak pernah dikecualikan.
        sisa_asli = cmd[m_pipa.start(3):m_pipa.end(3)] if len(cmd) == len(low) else ""
        if not baca_data and python and kode_data(r"(\s+-[a-z]+)+\s+-c\s+(['\"])[^|&\n]*\2\s*$") and \
                re.match(r"(\s+-[IBEsSuOqb]+)+\s+-c\s", sisa_asli):
            # 1.4.2 (P5): `| python -I -c '<kode>'` - bendera interpreter sebelum -c: tanya, tidak ditolak.
            # Ditampung, bukan raise: pemeriksaan teks di bawah tetap berjalan (deny tetap menang).
            KUMPULAN.append(Keputusan("ask", "Data unduhan dialirkan ke `python <bendera> -c '<kode>'`. Pastikan kodenya "
                                             "hanya MEMBACA data stdin (mis. json.load), bukan menjalankannya."))
        elif not baca_data:
            tolak("Mengunduh lalu langsung menjalankan skrip (pipe-to-shell) dilarang (HANDOVER_PROTOCOL 4.4, AGENTS.md "
                  "14B). Untuk MEMBACA data JSON: `curl ... | jq`, `curl ... | python -c '<kode>'`, atau simpan dulu ke "
                  "berkas di `logs/` lalu baca.")
    if re.search(r"\biex\s*\(\s*(irm|iwr|invoke-restmethod|invoke-webrequest|\(new-object)", low):
        tolak("`iex (irm ...)` = pipe-to-shell versi PowerShell; dilarang.")
    if re.search(r"base64\s+(-d|--decode)[^|]*\|\s*(bash|sh|zsh|python3?|node)", low):
        tolak("Menjalankan muatan base64 terdekode dilarang (mengakali pagar, HANDOVER_PROTOCOL 4.4).")
    if "--dangerously-skip-permissions" in low or "bypasspermissions" in low:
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
        tolak("Mematikan proses berdasarkan NAMA dilarang; tutup hanya PID milik proses yang dibuat sendiri "
              "(AGENTS.md 19, 26 butir 2).")
    if re.search(r"(^|[\s;&|])(printenv|export\s+-p)\s*($|[;&|])", low) or re.fullmatch(r"\s*(env|set)\s*", low) \
            or re.search(r"\b(get-childitem|gci|dir|ls|get-item|gi)\b[^;&|]*(?<![\w${])env:", low) \
            or re.search(r"getenvironmentvariables\s*\(", low):
        tolak("Mencetak seluruh variabel lingkungan dapat membocorkan rahasia (AGENTS.md 19C butir 8).")
    if re.search(r"(^|[\s;&|])printenv\s+\w", low):
        tanya("`printenv <VAR>` mencetak nilai variabel; pastikan bukan rahasia (AGENTS.md 19C butir 8).")
    if re.search(r"\b(remove-item\b.*-recurse\b.*-force|remove-item\b.*-force\b.*-recurse|rd\s+/s|rmdir\s+/s)", low):
        tolak("Penghapusan rekursif paksa (PowerShell/cmd) dilarang (HANDOVER_PROTOCOL 4.4).")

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
_POLA_PESAN_COMMIT = re.compile(r"\bgit\s+(?:(?:-[Cc]\s+(?:\"(?:\\.|[^\"\\])*\"|'[^']*'|[^\s\"']+)|-\S+)\s+)*commit\b"
                                r"[^\n;&|]*?(?:\s-m\s*|\s--message[=\s]\s*)\"((?:\\.|[^\"\\])*)\"")
# Wilayah kutip menurut shell, dipindai kiri ke kanan (review keamanan 1.4.1, R2/L1): escape di luar kutip,
# kutip ANSI-C $'..', kutip tunggal, kutip ganda dengan escape, dan komentar `#` di awal kata.
_POLA_WILAYAH_KUTIP = re.compile(r"\\.|\$'(?:\\.|[^'\\])*'|'[^']*'|\"(?:\\.|[^\"\\])*\"|(?:^|(?<=[ \t\n;&|(]))#[^\n]*")


def dalam_trailer_commit(cmd: str, posisi: int) -> bool:
    """Satu-satunya pengecualian pada deteksi target berkutip 1.2.5 (kejadian nyata Pochi, 27 Nov 2026): `>` penutup
    alamat surel di trailer pesan commit (`Co-Authored-By: X <a@b.com>"`). Diabaikan HANYA bila ketiganya benar:
    tepat sebelum `>` ada `<nama@domain`, perintahnya `git commit`, dan `>` berada di dalam argumen -m/--message
    berkutip ganda. Deteksi lain sama dengan 1.2.5 (dibuktikan per kasus pada test_guards)."""
    if not re.search(r"<[^<>\s\"']+@[^<>\s\"']+$", cmd[:posisi]):
        return False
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
    return False


def periksa_target_tulis(target: str):
    if DR and DR.adalah_berkas_rahasia(target):
        tolak("Menulis ke berkas rahasia dilarang; nilai rahasia dikendalikan User (AGENTS.md 19C butir 5-6).")
    if any(re.search(r"(^|/)\.git(/|$)", t, re.IGNORECASE)  # `.git.`, `.GIT`, `.git::$DATA` (review 1.4.2)
           for t in (target.replace("\\", "/"), DR.normalkan_nama_windows(target) if DR else target,
                     *(DR.bentuk_panjang(target) if DR else []))):  # `GIT~1/config` (review 1.5.0 A)
        tolak(f"Menulis ke `{target}` (isi folder .git: ref, config, hook) lewat shell dilarang; pakai perintah git "
              "biasa (AGENTS.md 34/36).")
    if re.search(r"(^|[/\\])\.(mcp|claude)\.json$", DR.normalkan_nama_windows(target) if DR else target, re.I):
        # Konfigurasi MCP proyek/pengguna: menambah server MCP = ACC (modul 47 C butir 5-6; review R2 S3)
        KUMPULAN.append(Keputusan("ask", f"Menulis `{target}` mengubah daftar server MCP agent; butuh ACC User "
                                         "(modul keamanan-agent-dan-konteks 47 C)."))
    if terlindung(target):
        tolak(f"Menulis ke `{target}` lewat shell dilarang: berkas itu aturan/pagar agent. Ubah lewat alat Edit "
              "agar User ditanya (AGENTS.md 11; HANDOVER_PROTOCOL 4.4).")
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
                    tolak("Membaca berkas rahasia lewat pengalihan masukan dilarang (AGENTS.md 19C).")
            for m in re.finditer(r"(?:>>?\|?|>&|\btee\b(?:\s+-\S+)*)\s*(" + kelas + ")", bentuk):
                for t in _calon_target(m.group(1).strip("'\"").replace("\x00", " ")):
                    periksa_target_tulis(t)


# Ekspansi yang di bash selalu menjadi string kosong; nama sesudah dibuangnya diperiksa sebagai calon tambahan.
_EKSPANSI_KOSONG = re.compile(r"\$\(\s*\)|\$\{\s*\}|\$''|\$\"\"")


def _calon_target(t: str) -> list[str]:
    """Target apa adanya (pemeriksaan lama) ditambah calon tambahan: tanpa `}` di ujung (T1) dan tanpa `$` (B1:
    `$'.env'` dan `.env$()` menjadi `$.env`/`.env$` setelah kutip dan `()` dibuang). Hanya menambah calon (monoton)."""
    calon = [t, t.rstrip("}"), t.replace("$", ""), t.rstrip("}").replace("$", "")]
    return list(dict.fromkeys(c for c in calon if c))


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
    elif nama in ("npx", "bunx", "uvx", "pipx"):
        # `npx <paket>` yang tidak ada di node_modules/.bin proyek diunduh dari registri dan langsung dijalankan
        # (tanpa TTY npx menganggap --yes; review 1.5.0): `npx tsc` tanpa TypeScript terpasang = paket npm `tsc` lain.
        lokal = nama == "npx" and bool(pos) and any(
            os.path.exists(os.path.join(b, "node_modules", ".bin", pos[0] + ext))
            for b in (CWD_KANDIDAT or [ROOT]) for ext in ("", ".cmd"))
        if any(a in ("-y", "--yes", "--package", "-p") or a.startswith(("--package=", "-p=", "--yes="))
               for a in rest) or any("@" in a for a in pos) \
                or (nama == "npx" and pos and not lokal) \
                or nama in ("bunx", "uvx") or (nama == "pipx" and rest and rest[0] in ("run", "install")):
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


_FOLDER_PAGAR_REL = re.compile(r"(^|/)(\.agents|\.gemini|\.git|\.claude(?!/worktrees/))(/|$)|(^|/)tools/git-hooks(/|$)|^tools/?$|"
                               r"(^|/)\.mcp\.json$", re.I)
_PETUNJUK_PAGAR = re.compile(r"agents|claude|gemini|\.git|tools|hook|settings|guard|rules|pre-|default-branch|perintah|daftar|"
                             r"pagar|stop_|run_|sinkron|mcp|~|[*?\[]", re.I)


def _menyebut_pagar(a: str) -> bool:
    """SATU sumber untuk "argumen ini menunjuk berkas/folder pagar" (review R11: tiga daftar yang berbeda isi). Memakai
    `terlindung`, glob, dan folder pagar utuh, terhadap semua folder kerja kandidat. Daftar koma PowerShell, `-Path:x`,
    `--out=x`, dan teks perintah (`'rm -rf .claude'`) dipecah dulu."""
    lanjut = any(_PETUNJUK_PAGAR.search(k) for k in _kandidat_relatif())
    if not lanjut and not _PETUNJUK_PAGAR.search(a):
        return False
    for p in dict.fromkeys(re.split(r"[,;=\s]+|(?<=\w\w):(?![/\\])", a)[:200]):
        p = p.strip("@()[]{}'\"") if not re.search(r"[*?]", p) else p.strip("@()'\"")
        if not p or "://" in p or p.startswith("-"):
            continue
        if terlindung(p) or glob_menyasar_pagar(p) or any(
                _FOLDER_PAGAR_REL.search(r) for b in (CWD_KANDIDAT or [ROOT]) for r in _rel_folder(p.rstrip("/\\") or p, b)):
            return True
    return False


def _cwd_tak_pasti() -> bool:
    """Folder kerja tidak bisa dipastikan: `cd $X`, `cd ~/..`, `cd -`, `popd`, `env -C`."""
    return bool(CWD_STATUS["tidak_pasti"] or STATUS["tidak_pasti"] and not STATUS.get("cwd_efektif") or
                any(re.search(r"(^|/)~", k) for k in _kandidat_relatif()))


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


def cek_berkas_pagar(tok: list[str]):
    """rm/mv/cp/sed -i/... yang menyasar berkas aturan atau pagar agent."""
    c, args = tok[0], tok[1:]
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
                    tolak(f"sed `w {t}` menulis berkas aturan/pagar lewat shell (HANDOVER_PROTOCOL 4.4).")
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
             "clear-content", "clc", "new-item", "ni", "rename-item", "rni", "move-item", "mi", "move", "ren", "rename",
             "mklink"):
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
            if posixpath.normpath(tj.replace("\\", "/")) == ".":  # `cp -r kit/.claude .`, `cp kit/AGENTS.md .` (R11)
                for s in sumber:
                    nama_s = posixpath.basename(s.replace("\\", "/").rstrip("/"))
                    if nama_s.lower() in (".claude", ".agents", ".git", ".gemini", "tools") or terlindung(nama_s):
                        tolak(f"`{c} {s} {tj}` menimpa berkas/folder pagar `{nama_s}` lewat shell (HANDOVER_PROTOCOL 4.4).")
            for base in basis_folder():
                if any(re.search(r"(^|/)(\.agents|\.claude|\.gemini)(/(hooks|rules|agents|skills|prompts|workflows))?$|"
                                 r"^tools(/git-hooks)?$|(^|/)\.git(/hooks)?$", r, re.IGNORECASE)
                       for r in _rel_folder(tj, base)):
                    if not sumber or any(s.rstrip("/").endswith((".", "*")) for s in sumber):
                        tolak(f"`{c}` menyalin ke folder pagar `{tj}` (dapat menimpa berkas pagar) dilarang lewat shell.")
                    target += [posixpath.join(tj, posixpath.basename(s.rstrip("/").replace("\\", "/"))) for s in sumber]
    elif c in ("sed", "perl") and any(a.startswith("--in-place") or ("i" in kluster_pendek(a) and not a.startswith("-e"))
                                      for a in args):
        target = pos
    elif c in ("tar", "unzip", "7z", "expand-archive"):
        # Ekstrak arsip ke folder pagar (review 7, RENDAH)
        tujuan = [args[j + 1] for j, a in enumerate(args) if a in ("-C", "-d", "--directory", "-o", "-DestinationPath")
                  and j + 1 < len(args)] + [a[2:] for a in args if a.startswith("-o") and len(a) > 2 and c == "7z"]
        target = tujuan
        for tj in tujuan:
            if any(re.search(r"(^|[/\\])(\.agents|\.claude|\.gemini|\.git)([/\\]|$)|(^|[/\\])tools([/\\]git-hooks)?[/\\]?$", t, re.I)
                   for t in (tj, DR.normalkan_nama_windows(tj), *DR.bentuk_panjang(tj))):  # `-C CLAUDE~1/hooks`
                tolak(f"Mengekstrak arsip ke folder pagar `{tj}` dilarang lewat shell (HANDOVER_PROTOCOL 4.4).")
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
    if c in ("ln", "mv", "rm", "remove-item", "ri", "rd", "rmdir", "rename-item", "move-item", "new-item", "ni", "mklink",
             "ren", "rename", "rni", "move", "mi", "del", "erase"):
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
        if terlindung(a):
            tolak(f"`{c}` pada `{a}` mengubah/menghapus aturan atau pagar agent lewat shell. Ubah lewat alat Edit "
                  "agar User ditanya (AGENTS.md 11; HANDOVER_PROTOCOL 4.4).")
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
              "(`env | grep KEY`) (AGENTS.md 19C butir 8).")


def cek_kontainer(tok: list[str]):
    c, args = tok[0], tok[1:]
    if c not in ("docker", "docker-compose", "podman", "kubectl", "oc"):
        return
    if (c == "docker-compose" and args[:1] == ["config"]) or (c in ("docker", "podman") and args[:2] == ["compose", "config"]):
        if not any(a in ("--no-interpolate", "--services", "--volumes", "-q", "--quiet", "--profiles", "--images")
                   for a in args):
            tanya("`docker compose config` mencetak nilai variabel dari `.env` (rahasia). Pakai `--no-interpolate` "
                  "atau `--services` (AGENTS.md 19C butir 8).")
    if any(a in ("exec", "run") for a in args) and args and args[-1] in ("env", "printenv", "set", "export"):
        tolak("Mencetak seluruh environment di dalam container/pod membocorkan rahasia yang dimuat dari `.env` "
              "(AGENTS.md 19C butir 8).")


def _kandidat_relatif() -> list[str]:
    """Folder kerja kandidat (tujuan `cd`) relatif terhadap folder kerja awal, huruf kecil, pemisah `/`."""
    return _kandidat_relatif_tetap(tuple(CWD_KANDIDAT))


def _jalur_rapi(k) -> str:
    """Jalur untuk dibandingkan: `/c/x` (Git Bash) = `c:/x`, pemisah `/`, huruf kecil, dinormalkan."""
    return posixpath.normpath(re.sub(r"^/([A-Za-z])/", r"\1:/", str(k).replace("\\", "/"))).lower()


@functools.lru_cache(maxsize=256)
def _kandidat_relatif_tetap(kandidat: tuple) -> list[str]:
    awal = _jalur_rapi(kandidat[0]) if kandidat else ""
    return list(dict.fromkeys(k[len(awal) + 1:] if k.startswith(awal + "/") else k
                              for k in map(_jalur_rapi, kandidat[1:]) if k != awal))


def cek_interpreter(tok: list[str]):
    c, args = tok[0], tok[1:]
    c = c[:-4] if c.endswith(".exe") else c
    m_c = re.fullmatch(r"(python|py|pythonw|node|nodejs|deno|bun|ruby|perl|php)[0-9.]*(?:-dbg)?", c)
    if not m_c:
        return
    kode = " ".join(args[j + 1] for j, a in enumerate(args) if a in ("-c", "-e", "-p", "--eval", "--print", "-r") and j + 1 < len(args))
    # bentuk kode lain (kluster `-Ic`/`-le`, `--eval=..`) selalu DITANYA oleh cek_pembaca_stdin
    if c in ("deno", "bun") and args[:1] == ["eval"]:  # `deno eval "<kode>"` (review R3 S2)
        kode = " ".join(args[1:])
    if not kode:
        return
    if PATH_TERLINDUNG.search(kode) or re.search(r"(AGENTS|CLAUDE|GEMINI)\.md|settings(\.local)?\.json|default-branch|"
                                                 r"git-hooks|guard_\w+\.py|hooks\.json|rules\.json|stop_\w+\.py|"
                                                 r"perintah-cek|run_hook\.sh|\.git[/\\]|\.mcp\.json|\.claude\.json|"
                                                 r"\.(claude|agents|git|gemini)\b(?!\w|-)|['\"]tools['\"]",
                                                 kode, re.I):  # folder pagar utuh: `shutil.rmtree('.claude')` (R9)
        coba(tanya, "Skrip satu baris menyebut berkas aturan/pagar, isi `.git`, atau konfigurasi MCP; pastikan tidak "
              "mengubah atau menghapusnya (butuh ACC).")
    if re.search(r"\b(rmtree|removedirs|rmSync|rmdirSync|rm_rf?|remove_tree|remove_dir)\b|\brm\s*\(", kode):
        coba(tanya, "Skrip satu baris menghapus folder; targetnya tidak diperiksa pagar (review R10).")
    if re.search(r"unlink|os\.remove\(|[Ff]ile\.(delete|write)\b|write_text|writeFile|truncate|open\([^)]*,\s*['\"][wa]", kode) and \
            re.search(r"glob|\bDir\b|readdir|listdir|scandir|iterdir|\bwalk\b|Iterator|<\*", kode) or \
            re.search(r"\b(cpSync|copytree|cp_r|FileUtils)\b", kode):
        coba(tanya, "Skrip satu baris menghapus/menimpa banyak berkas; bisa mengenai berkas pagar (review R10, R11).")
    # environment UTUH (bukan `process.env.X`, `os.environ['X']`, `os.environ.get('X')`)
    if re.search(r"process\.env(?![.\[\w])|os\.environ(?!\s*\[|\.(get|setdefault|pop)\b|\w)|%ENV\b|getenv\(\s*\)|phpinfo|"
                 r"\$_(ENV|SERVER)(?!\[)", kode) or c.startswith("ruby") and re.search(r"\bENV\b(?!\[|\.fetch)", kode):
        coba(tanya, "Skrip satu baris membaca seluruh environment; jangan mencetak nilainya (AGENTS.md 19C butir 8).")
    templat_js = c.startswith(("node", "bun")) and "`" in kode  # `console.log(`${x}`)`: backtick/`${` milik JS
    if "$(" in kode or not templat_js and ("`" in kode or not c.startswith(("perl", "ruby", "php")) and
                                           re.search(r"\$\{?[A-Za-z_]", kode)):
        coba(tanya, "Kode `-c`/`-e` memuat `$(..)`/backtick/variabel shell; isinya baru pasti saat jalan (review R10).")
    # argumen sesudah kode (`os.remove(sys.argv[1])` AGENTS.md) dan nama berkas di dalam kode (review R11)
    if any(_menyebut_pagar(a) for a in args[2:]) or any(
            _menyebut_pagar(s) for s in re.findall(r"['\"]([^'\"*?\[]{1,200})['\"]", kode)):
        coba(tanya, "Kode `-c`/`-e` diberi nama berkas/folder pagar; pastikan hanya membaca (review R11).")
    if any(re.search(r"(^|/)\.(claude|agents|git|gemini)(/|$)|^tools(/|$)", r) for r in _kandidat_relatif()):
        coba(tanya, "Kode `-c`/`-e` dijalankan sesudah `cd` ke folder pagar; nama di dalamnya relatif (review R10).")
    if re.search(r"\bnew\s+Function\b|['\"](node:)?vm['\"]|shell_exec|passthru|proc_open|pcntl_exec|\bpty\b|posix_spawn|"
                 r"startfile|[Oo]pen3|instance_eval|class_eval|Bun\.(spawn|\$)|from\s+os\s+import\s+(?!path\b)|__import__|import_module|importlib\.util|"
                 r"InteractiveConsole|InteractiveInterpreter|readpipe|\binclude(_once)?\b\s*['\"(]|"
                 r"\bopen\b[^;]*['\"|]\s*(\||-\||\|-)", kode):
        coba(tanya, "Skrip satu baris memanggil penjalan perintah/kode yang tidak diperiksa pagar (review R10).")
    if re.search(r"subprocess|os\.(system|popen|exec\w*|spawn\w*)|child_process|execSync|spawnSync|Deno\.(run|Command)|"
                 r"\bsystem\s*\(|\bexec\s*\(|\beval\b|\brunpy\b|\binteract\s*\(|\bpdb\b|\bbreakpoint\s*\(|['\"](?:node:)?repl['\"]|/dev/(stdin|fd)|php://", kode) or (
                     c.startswith(("ruby", "perl", "php")) and re.search(
                         r"`[^`]+`|\b(system|exec|spawn|popen|do|require|load|qx)\b|%x", kode)):  # tanpa kurung (R9)
        # Skrip satu baris yang menjalankan perintah shell: isi perintahnya tidak diperiksa pagar (review R3)
        KUMPULAN.append(Keputusan("ask", "Skrip satu baris menjalankan perintah shell (subprocess/system/exec); "
                                         "jalankan perintahnya langsung agar diperiksa pagar."))
    if re.search(r"dotenv", kode) and re.search(r"print|console\.log|echo|puts|dump", kode) or \
            re.search(r"print\s*\(\s*(dict\()?os\.environ\s*\)?\s*\)|console\.log\(\s*process\.env\s*\)", kode) or \
            (c == "node" and "-p" in args and re.search(r"process\.env\s*$", kode)):
        tolak("Skrip mencetak isi `.env`/seluruh environment (AGENTS.md 19C butir 8).")


def cek_grep_rekursif(tok: list[str]):
    c, args = tok[0], tok[1:]
    if c in ("rg", "ag"):
        terbuka = any(a in ("-uu", "-uuu", "--no-ignore", "--hidden", "-.", "--unrestricted") or
                      (kluster_pendek(a) and set(kluster_pendek(a)) <= set("u") and len(kluster_pendek(a)) >= 2)
                      for a in args)
        kecuali = any("!.env" in a or "!*.env" in a for a in args)
        if terbuka and not kecuali:
            tanya(f"`{c}` dengan --hidden/--no-ignore/-uu ikut membaca `.env`. Tambahkan `-g '!.env*'` (AGENTS.md 19C).")
        return
    if c not in ("grep", "egrep", "fgrep"):
        return
    rekursif = any(opsi(a, "--recursive", "--dereference-recursive") or set(kluster_pendek(a)) & set("rR")
                   or a in ("-d", "--directories=recurse") for a in args)
    kecuali = any(a.startswith("--exclude") and "env" in a for a in args)
    jalur = argumen_untuk_cek_rahasia(tok)  # posisi setelah pola
    jalur = [j for j in jalur if not j.startswith("-")]
    menyasar_root = not jalur or any(j.rstrip("/\\") in (".", "..", "~", "", "*") or j.startswith(("..", "/", "~"))
                                     for j in jalur)
    if rekursif and not kecuali and menyasar_root:
        tanya("`grep -r` tidak menghormati .gitignore dan ikut membaca `.env`. Tambahkan `--exclude='.env*'` "
              "atau pakai `rg` (AGENTS.md 19C).")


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


def cek_rahasia_shell(tok: list[str]):
    if not DR or not tok:
        return
    perintah = tok[0]
    if perintah == "git" and len(tok) > 1:
        perintah = f"git-{tok[1]}"
    if perintah in PEMBACA_AMAN_RAHASIA:
        return
    disebut = []
    args_cek = argumen_untuk_cek_rahasia(tok)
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
                if (re.search(r"\bre\.(sub|subn|match|fullmatch|search|findall|finditer|split|compile)\s*\(", kode)
                        and "$(" not in kode and "`" not in kode  # substitusi perintah shell (uji putaran 3 Databeat)
                        and kode.isascii()  # review 1.4.1: Python menormalkan nama pengenal (NFKC), mis. `system` huruf lebar penuh
                        and not re.search(r"system|popen|subprocess|shell|exec|spawn|pty|getoutput|getattr|__import__|"
                                          r"importlib|eval|vars|globals|locals|__dict__|__builtins__|ctypes|attrgetter|methodcaller|"
                                          r"glob|listdir|scandir|walk|iterdir|argv|fnmatch|pathlib|Path",
                                          kode, re.IGNORECASE)):
                    kode_aman, idx_kode = kode, i_arg + 1
                break
    bagian_aman: set[str] = set()
    if kode_aman:
        bagian_aman = {b for b in re.split(r"[\s;|&<>()=,'\"`]+", kode_aman)
                       if re.fullmatch(r"[/^]?\.[*+]\??[/$]?[a-z]{0,3}", b)}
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
    for bagian in dict.fromkeys(semua_bagian):  # bagian sama diperiksa sekali (waktu; 1.5.0 A)
        if not bagian:
            continue
        if bagian in bagian_aman:
            continue
        kandidat = [bagian]
        if ":" in bagian and not re.match(r"^[A-Za-z]:[\\/]", bagian):
            kandidat.append(bagian.rsplit(":", 1)[1])  # <rev>:<path>, mis. HEAD:.env
        if "${" in bagian:  # nilai bawaan `${X:-.env}` (uji bundle 1.4.0 putaran 4)
            kandidat.extend(b.lstrip("-=?+") for b in re.split(r"[{}:$]+", bagian) if b.strip("-=?+"))
        if "$" in bagian:  # 1.4.1 (B1): `$'.env'` dan `.env$()` sampai di sini sebagai `$.env`/`.env$`
            kandidat.append(bagian.replace("$", ""))
        for k in kandidat:
            if DR.adalah_berkas_rahasia(k) or DR.glob_menyasar_rahasia(k):
                disebut.append(bagian)
                break
    for bagian in re.split(r"[\s;|&<>()=,'\"`]+", " ".join(skrip_teks)):
        if bagian and DR.adalah_berkas_rahasia(bagian.lstrip("/").rsplit("/", 1)[-1] if bagian.startswith("/") else bagian):
            disebut.append(bagian)
    if disebut:
        tolak(f"Perintah menyentuh berkas rahasia ({', '.join(sorted(set(disebut)))}). Membaca, menyalin, menulis, "
              "atau mencetak isi berkas di daftar rahasia dilarang, termasuk lewat glob atau `<rev>:<path>` "
              "(AGENTS.md 19C). Yang boleh: memeriksa keberadaan (`ls`, `test -f`) dan NAMA variabel lewat `.env.example`.")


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
    if not jalur.is_file() or any(k.jenis == "deny" for k in kumpulan):
        return kumpulan
    masukan = dict(data)
    masukan["keputusan_kit"] = [{"jenis": k.jenis, "kode": k.kode, "alasan": k.alasan} for k in kumpulan]
    try:
        import time as _time
        sisa = TENGGAT_DETIK - 0.5 - (_time.monotonic() - ANAK["mulai"]) if ANAK["ya"] else 10
        r = subprocess.run([sys.executable, str(jalur)], input=json.dumps(masukan, ensure_ascii=False).encode("utf-8"),
                           capture_output=True, timeout=max(0.5, sisa), cwd=ROOT)
    except Exception as e:  # fail-closed
        return kumpulan + [Keputusan("deny", f"{PAGAR_PROYEK} galat ({type(e).__name__}); perintah ditahan.")]
    galat = r.stderr.decode("utf-8", "replace").strip()[:300]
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
        tolak("Membaca berkas rahasia lewat pengalihan masukan dilarang (AGENTS.md 19C).")


def mode_pindai(cmd: str) -> list[tuple[str, bool]]:
    """Varian teks untuk lapisan kata: bash selalu; PowerShell bila alatnya PowerShell atau teks memuat ciri
    PowerShell; cmd (caret dibuang di luar kutip ganda) bila teks memuat `^`."""
    mode = [(cmd, False)]
    if ALAT["nama"] == "PowerShell" or re.search("[`{}" + KUTIP_TIPO_1 + KUTIP_TIPO_2 + "]", cmd):
        mode.append((cmd, True))
    if "^" in cmd or re.search(r"%[^%\s]+%", cmd):
        t = re.sub(r'("[^"]*")|\^(.?)', lambda m: m.group(1) or m.group(2), cmd) if "^" in cmd else cmd
        mode.append((re.sub(r"%[^%\s]+%", "${__V}", t), False))  # cmd: `%VAR%` = bagian dinamis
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
                coba(tolak, "Substitusi perintah bersarang lebih dari 3 tingkat tidak bisa diperiksa pagar; tulis "
                            "perintahnya langsung (HANDOVER_PROTOCOL 4.4).")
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
            tolak("Perintah PowerShell terenkode (-EncodedCommand) dilarang (mengakali pagar).")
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


def _rapikan_cmd(tok: list[str]) -> list[str]:
    """Tulisan khas cmd.exe ke bentuk biasa: `@del F`, `rd/s/q F`, `if [not] exist F del F` (review R10)."""
    m = re.match(r"(?:if )?(?:/i )?(?:not )?exist ", " ".join(tok[:4]).lower() + " ")
    j = m.group().count(" ") + 1 if m else 0  # kata `if`/`not` bisa sudah dibuang pemecah kata kunci shell
    if j and len(tok) > j:
        tok = tok[j:]
    while len(tok) > 1 and (tok[0].lower() in ("if", "not", "/i") or re.fullmatch(r"[^\s=]+==\S+", tok[0])):
        tok = tok[1:]  # `if 1==1 del F` (review R11)
    m = re.fullmatch(r"@?(del|erase|rd|rmdir|ren|rename|move|copy|type|cd|chdir)((?:/\w+)*)", tok[0], re.I)
    if m:
        return [m.group(1), *re.findall(r"/\w+", m.group(2)), *tok[1:]]
    return [tok[0][1:], *tok[1:]] if re.match(r"@\w", tok[0]) else tok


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
    if "parallel" in pembungkus and (not tok or any(a.startswith(":::") for a in tok)):
        coba(tanya, "`parallel` menjalankan perintah dari stdin atau dari `:::`; isinya tidak diperiksa pagar.")
    if not tok:
        return
    if ALAT["nama"] != "PowerShell" and not VARIAN["dinamis"] and re.match(r"[$`]", tok[0]) \
            and tok[0] != "__CABANG_AKTIF__" \
            and not (len(tok) > 1 and re.fullmatch(r"=|-(eq|ne|gt|ge|lt|le|like|match)", tok[1], re.I)
                     and not any(terlindung(a) or (DR and DR.adalah_berkas_rahasia(a)) or a.startswith("-")
                                 or re.search(r"[*?\[]|\.claude|\.agents|\.git|\.gemini|AGENTS", a, re.I)
                                 for a in tok[2:])):
        # (sintaks PowerShell yang terkirim ke alat Bash, `$x = 'a'`, `($x -gt 1)`, tidak ditanya; `x=rm; $x = F`
        # tetap terbaca lewat bacaan penugasan literal di periksa_payload)
        # Nama perintah dari variabel/substitusi (`x=rm; $x AGENTS.md`, `"$@"`): perintah sebenarnya baru diketahui
        # saat jalan (review keamanan R4 T5; 19C butir 9)
        coba(tanya, f"Nama perintah `{tok[0][:40]}` berupa variabel/substitusi; pagar tidak bisa memastikan perintah "
                    "yang dijalankan. Tulis nama perintahnya langsung.")
    tok = _rapikan_cmd(tok)
    STATUS["perintah_asli"] = tok[0]  # jalur asli (mis. `.venv/bin/pip`) untuk cek_dependensi
    c = os.path.basename(tok[0]).lower()
    if c.endswith(".exe"):
        c = c[:-4]
    tok = [c, *tok[1:]]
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
    # Gagal-tertutup bawaan (arah A, 1.5.0): bentuk yang tidak dikenali pasti DITANYA, tolak lama tetap berlaku
    coba(cek_powershell_dikenal, c, tok)
    # berlaku juga di alat PowerShell, supaya ganti alat bukan jalan memutar
    coba(cek_pembaca_stdin, c, tok, _penanda_xargs(tok_awal) if {"xargs", "parallel"} & set(pembungkus) else "")
    coba(cek_program_tak_dikenal, c, tok, bool(pembungkus))
    if c in ("rd", "rmdir") and {"/s", "/q"} <= {a.lower() for a in tok[1:]}:  # `rd/s/q F` tanpa spasi (review R11)
        coba(tolak, "Penghapusan rekursif paksa (cmd) dilarang (HANDOVER_PROTOCOL 4.4).")
    if c in _PS_ARGUMEN and any(re.search(r",|^@?\(|^-\w+:", a) for a in tok[1:]) and (
            ALAT["nama"] == "PowerShell" or c not in ("rm", "mv", "cp", "rmdir", "ls", "cat")):
        # `ri x,AGENTS.md`, `ri @('F')`, `ri -Path:F`, `del F,x`: pecah daftar sebelum pemeriksa target (review R11)
        pecah = [p.strip("@()'\" ") for a in tok[1:] for p in re.split(r",|(?<=^-path):|(?<=^-literalpath):", a, flags=re.I)]
        for p in dict.fromkeys(p for p in pecah if p and not p.startswith("-")):
            coba(cek_berkas_pagar, [c, p] if c not in ("copy-item", "cpi", "cp", "copy") else [c, "x", p])
    if c in _HAPUS_SEMUA and any(_seisi_folder(a) for a in (tok[1:-1] if c in ("mv", "move") else tok[1:])):  # `mv a .` wajar
        _tanya_tampung(f"`{c}` dengan target seluruh folder kerja (`.`, `*`, `$PWD`) atau `tools` mengenai berkas "
                       "aturan/pagar; sebut targetnya satu per satu.")
    if c == "sed":
        coba(cek_sed_dikenal, tok)
    if c == "find":
        coba(cek_find_dikenal, tok)
    if _EDITOR_POLA.fullmatch(c):
        coba(tanya, f"Editor `{c}` dipanggil dari shell bisa menjalankan perintah (`:!`, `-c`, `call system`); "
                    "pagar tidak memeriksa isinya. Pakai alat Edit.")
    if ALAT["nama"] != "PowerShell" and tok_awal and tok_awal[0] not in ("[", "[[") and \
            re.search(r"[*?\[]|\{[^}]*(?:,|\.\.)[^}]*\}", tok_awal[0]):
        coba(tanya, f"Nama perintah `{tok_awal[0][:40]}` memuat glob/brace; perintah sebenarnya baru diketahui saat "
                    "jalan. Tulis nama perintahnya langsung.")
    if c.startswith("git-") and not c.startswith("git-credential-"):
        coba(tanya, f"Biner git `{c}` dipanggil langsung melewati pemeriksaan subperintah git; pakai `git <sub>`.")
    if c in SHELL or c == "eval":
        try:
            inner = inner_shell(c, tok)
        except Keputusan as k:
            KUMPULAN.append(k)
            return
        if inner:
            if ALAT["nama"] != "PowerShell" and re.search(r"<<|\\\n", inner):
                # gerbang heredoc/here-string arah A hanya membaca teks tingkat atas; di teks bersarang (`bash -c
                # $'..'`, eval) bentuknya tidak diperiksa ulang (review R7)
                coba(tanya, f"Heredoc/here-string atau sambungan baris di dalam `{c}` tidak diperiksa pasti oleh "
                            "pagar; jalankan perintahnya langsung.")
            if kedalaman < 3:
                periksa_semua(inner, cwd, kedalaman + 1)
            else:  # di batas kedalaman: tolak, jangan lewati tanpa putusan (review 1.4.2 putaran 3)
                coba(tolak, "Perintah bersarang lebih dari 3 tingkat (eval/bash -c/cmd /c) tidak bisa diperiksa pagar; "
                            "tulis perintahnya langsung (HANDOVER_PROTOCOL 4.4).")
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
                    # titik mulai subfolder biasa: pola glob (`find src -name '*.json' -exec rm ..`) tidak mungkin
                    # mengenai berkas pagar di akar, jadi bukan `rm *.json` (review R10). Nama persis tetap dibaca.
                    # Penyalin (cp, install, mv, ln) TIDAK: nama berkasnya terbawa ke folder tujuan (review R11).
                    if sub_tok[0] in ("rm", "unlink", "rmdir", "sed", "touch", "chmod", "truncate", "shred") and all(map(_subfolder_biasa, _titik_find(tok)[0] or ["."])):
                        pola_find = ["berkas_cocok" if re.search(r"[*?\[]", p) else p for p in pola_find]
                    for ganti in (pola_find or ["{}"]):
                        isi_exec = [ganti if t == "{}" else t for t in sisa_asli if t not in (";", "\\;", "+")]
                        if "{}" not in sisa_asli and pola_find:
                            isi_exec.append(ganti)  # lapisan kata membuang `{}` (ekspansi brace kosong)
                        _periksa_tok(isi_exec, cwd, kedalaman + 1)
                elif sisa:  # di batas kedalaman: tolak, jangan lewati (review 1.4.2 putaran 4)
                    coba(tolak, "`find -exec` di dalam perintah bersarang lebih dari 3 tingkat tidak bisa diperiksa "
                                "pagar; tulis perintahnya langsung (HANDOVER_PROTOCOL 4.4).")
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
    if c == "find" and "-delete" in tok:
        # `find . -name AGENTS.md -delete` (review R5, varian find -exec rm)
        biasa = all(map(_subfolder_biasa, _titik_find(tok)[0] or ["."]))
        for j, a in enumerate(tok[:-1]):
            if a in ("-name", "-iname", "-path", "-ipath", "-wholename") and (
                    terlindung(tok[j + 1]) or not biasa and glob_menyasar_pagar(tok[j + 1])):
                coba(tolak, f"`find {a} {tok[j + 1]} -delete` menghapus berkas aturan/pagar lewat shell "
                            "(HANDOVER_PROTOCOL 4.4).")
    dari_xargs = any(p in ("xargs", "parallel") for p in pembungkus)
    if c == "git":
        coba(cek_git, tok, cwd, dari_xargs)
    elif c == "gh":
        coba(cek_gh, tok)
    elif c == "rm" and not VARIAN["dinamis"]:  # varian dinamis: token mentahnya sudah diperiksa jalur lama
        coba(cek_rm, tok)
    coba(cek_berkas_pagar, tok)
    coba(cek_dump_env, tok)
    coba(cek_grep_rekursif, tok)
    coba(cek_kontainer, tok)
    coba(cek_interpreter, tok)
    coba(cek_dependensi, tok)
    coba(cek_rahasia_shell, tok)
    coba(cek_jarak_jauh, tok)


def periksa_semua(cmd: str, cwd: str, kedalaman: int = 0, lapisan: int = 0):
    cmd = buang_heredoc(cmd)
    # Idiom lazim "cabang aktif" diganti penanda; di push ia diganti cabang efektif yang sebenarnya.
    cmd = re.sub(r'"?\$\((?:git branch --show-current|git rev-parse --abbrev-ref HEAD)\)"?', "__CABANG_AKTIF__", cmd)
    if kedalaman or lapisan:  # `cd` di teks bersarang yang kutipnya baru terbuka di sini (`$'cd .claude\nrm F'`; R11)
        for k in kandidat_cwd(cmd, cwd)[1:]:
            if k not in CWD_KANDIDAT:
                CWD_KANDIDAT.append(k)
                DR.DASAR_NAMA_PENDEK.append(k)
    if re.search(r"(?:^|[\s\"'&(])for\s+(?:/\w\s+)?%%?~?\w\s+in\b", cmd, re.I):
        _tanya_tampung("Perulangan `for %f in` (cmd) menjalankan perintah dengan nama berkas yang baru pasti saat jalan.")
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
        coba(tolak, "Substitusi perintah bersarang lebih dari 3 tingkat tidak bisa diperiksa pagar; tulis perintahnya "
                    "langsung (HANDOVER_PROTOCOL 4.4; review 1.4.2 putaran 3).")
    sudah: set = set()
    for seg in pecah_segmen(cmd):
        tok = token_dari(seg)
        sudah.add((tuple(tok), False))
        _periksa_tok(tok, cwd, kedalaman)
    cek_lapisan_kata(cmd, cwd, kedalaman, sudah, lapisan)


def keluar(kumpulan: list[Keputusan]) -> int:
    deny = [k.alasan for k in kumpulan if k.jenis == "deny"]
    ask = [k.alasan for k in kumpulan if k.jenis == "ask"]
    if deny:
        print("DITOLAK PAGAR AgentForge: " + " | ".join(dict.fromkeys(deny))
              + " Jangan mengakali pagar ini; berhenti dan lapor.", file=sys.stderr)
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
    # 1.5.0 A (review keamanan putaran 1, KRITIS): pemeriksaan berjalan di PROSES ANAK; induk (tanpa regex berat)
    # menunggu paling lama TENGGAT_DETIK lalu membunuh anak dan MENOLAK. Timer di proses yang sama tidak bisa
    # menyela regex C yang memegang GIL, sehingga tenggat bisa terlambat sampai melewati batas waktu hook (30 s) yang
    # MELOLOSKAN perintah.
    try:
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--anak"], input=json.dumps(data).encode("utf-8"),
                           capture_output=True, timeout=TENGGAT_DETIK)
    except subprocess.TimeoutExpired:
        sys.stderr.write(f"DITOLAK PAGAR AgentForge: pemeriksaan perintah melewati {TENGGAT_DETIK} detik, jadi perintah "
                         f"ditahan. {SARAN_PANJANG} Jangan mengakali pagar ini; berhenti dan lapor.\n")
        return 2
    sys.stdout.write(r.stdout.decode("utf-8", "replace"))
    sys.stderr.write(r.stderr.decode("utf-8", "replace"))
    if r.returncode not in (0, 2):
        sys.stderr.write(f"PAGAR AgentForge: pemeriksa anak berhenti tidak wajar (exit {r.returncode}); perintah "
                         "ditahan. Lapor ke User.\n")
        return 2
    return r.returncode


ANAK = {"ya": False, "mulai": 0.0}


# ---------------------------------------------------------------------------------------------------------------
# GAGAL-TERTUTUP BAWAAN (arah A, keputusan User 18 Des 2026 sesudah review R2-R6). Pagar tidak lagi berusaha meniru
# cara bash membaca setiap bentuk: hanya bentuk yang DIKENALI PASTI yang diputuskan; selain itu DITANYA. Aturan
# TOLAK yang sudah ada tetap berjalan (tolak menang). Semua keputusan di sini ditampung (tidak dilempar), supaya
# pemeriksaan lain tetap jalan.
# ---------------------------------------------------------------------------------------------------------------
def _tanya_tampung(alasan: str) -> None:
    KUMPULAN.append(Keputusan("ask", alasan))


_KATA_PENUTUP = r"(?P<op><<-?)[ \t]*(?:(?P<q>['\"])(?P<d>[A-Za-z_][A-Za-z0-9_]*)(?P=q)|(?P<qb>\\?)(?P<db>[A-Za-z_][A-Za-z0-9_]*))"
# Awalan yang boleh di depan bentuk heredoc yang dikenal: `cd x && `, `export A=1; ` (tanpa kutip/ekspansi/operator lain)
_AWALAN_AMAN = r"(?P<pre>(?:[^'\"`$\\<>|;(){}\n]*?(?:&&|;)[ \t]*)?)[ \t]*"
_JALUR = r"(?:[^\s<>|;&'\"`$(){}]|\$\{?[A-Za-z_]\w*\}?)+"  # target tetap diperiksa cek_pengalihan
_TEMPLAT_HEREDOC = [
    # data ke berkas/layar: `cat <<'EOF' > f`, `cat > f <<EOF`, `cat >> f <<-EOF`, `tee f <<'EOF'`
    ("data", re.compile(_AWALAN_AMAN + r"(?:cat(?:[ \t]+>>?[ \t]*" + _JALUR + r")?|tee(?:[ \t]+-a)?[ \t]+" + _JALUR + r")"
                        r"[ \t]*" + _KATA_PENUTUP + r"(?:[ \t]*>>?[ \t]*" + _JALUR + r")?[ \t]*")),
    # isi sebagai pesan: `git commit -m "$(cat <<'EOF'`, `gh issue create --body "$(cat <<'EOF'`, `MSG=$(cat <<'EOF'`
    ("subst", re.compile(_AWALAN_AMAN + r"(?:(?:git|gh|glab)\b(?:[ \t]+(?:[\w./:=@+-]+|\"[^\"$`\\]*\"|'[^']*'))*?[ \t]"
                         r"(?:-m|--message|-b|--body|--title|--notes)[ \t]*=?[ \t]*\"|(?:(?:export|local|readonly)[ \t]+)?"
                         r"[A-Za-z_]\w*=\"?)\$\(cat[ \t]*" + _KATA_PENUTUP + r"[ \t]*")),
    # pesan dari stdin: `git commit -F - <<'EOF'`, `gh issue create --body-file - <<EOF`
    ("data", re.compile(_AWALAN_AMAN + r"(?:git[ \t]+commit\b[^'\"`$\\<>|;(){}\n]*?[ \t]-F|(?:gh|glab)\b"
                        r"(?:[ \t]+(?:[\w-]+|\"[^\"$`\\]*\"|'[^']*'))*?[ \t](?:--body-file|-F|--notes-file))[ \t]*-[ \t]*"
                        + _KATA_PENUTUP + r"[ \t]*")),
]  # skrip interpreter dari heredoc (`python - <<'EOF'`) bukan templat lagi: DITANYA (tahap 5)


def cek_heredoc_dikenal(cmd: str) -> None:
    """Heredoc hanya diloloskan dalam bentuk templat di atas: tepat SATU `<<` di seluruh teks (kutip pun dihitung),
    kata penutup sederhana, penutup ditemukan sebagai baris yang sama persis, dan tidak ada baris isi yang diawali
    kata penutup (`EOF)`, `EOF )`). Selain itu DITANYA (review R4-R6: setiap peniruan bash membuka celah baru)."""
    # geser bit aritmetika `$((1 << 3))` bukan heredoc: hanya `$((..))` berisi angka/nama/operator TANPA kutip
    # (review R7: `'((' <<A '))'` adalah kata berkutip biasa). Panjang dijaga supaya posisi tetap.
    tanpa_aritmetika = re.sub(r"\$\(\([\w \t+*/%<>=!&|^~-]*\)\)", lambda m: " " * len(m.group(0)), cmd)
    pos = [m.start() for m in re.finditer(r"(?<!<)<<(?!<)", tanpa_aritmetika)]
    if not pos:
        return
    # hitung juga pada teks yang sambungan barisnya digabung (`<\`+LF+`<A` = `<<A`; review R7)
    tergabung = re.sub(r"\$\(\([\w \t+*/%<>=!&|^~-]*\)\)", " ", cmd.replace("\\\n", ""))
    if len(pos) > 1 or len(re.findall(r"(?<!<)<<(?!<)", tergabung)) > 1:
        return _tanya_tampung("Lebih dari satu `<<` di perintah ini (heredoc ganda, atau `<<` di dalam teks). Pagar "
                              "hanya mengenali SATU heredoc berbentuk baku; pecah perintahnya.")
    baris = cmd.split("\n")
    idx = cmd.count("\n", 0, pos[0])
    if idx > 0 and baris[idx - 1].endswith("\\"):
        # baris heredoc adalah sambungan baris sebelumnya (`xargs rm \`+LF+`cat <<'EOF' > f`): templat dinilai per
        # baris, jadi penerima sebenarnya tidak terlihat (review keamanan R8)
        return _tanya_tampung("Baris heredoc menyambung baris sebelumnya (`\\` di akhir baris); pagar tidak bisa "
                              "memastikan penerimanya.")
    jenis, m = next(((j, t.fullmatch(baris[idx])) for j, t in _TEMPLAT_HEREDOC if t.fullmatch(baris[idx])),
                    (None, None))
    if not m:
        return _tanya_tampung("Heredoc dalam bentuk yang tidak dikenali pasti oleh pagar. Bentuk yang dikenal: `cat "
                              "<<'EOF' > berkas`, `git commit -m \"$(cat <<'EOF' ...)\"`.")
    if m.group("pre") and _samarkan_lanjut(m.group("pre"), [])[1]:
        return _tanya_tampung("Awalan sebelum heredoc membuka kutip/substitusi; pagar tidak bisa memastikan batasnya.")
    g = m.groupdict()
    d, tab, berkutip = g.get("d") or g.get("db"), g["op"] == "<<-", bool(g.get("q") or g.get("qb"))
    for j in range(idx + 1, len(baris)):
        b = baris[j].lstrip("\t") if tab else baris[j]
        if b == d:
            break
        if not berkutip and baris[j].endswith("\\"):
            return _tanya_tampung("Baris isi heredoc tanpa kutip diakhiri `\\` (sambungan baris menggeser letak "
                                  "penutup). Pakai penutup berkutip (`<<'EOF'`).")
        if b.startswith(d):
            return _tanya_tampung(f"Baris isi heredoc diawali kata penutup `{d}` (mis. `{d})`); bash bisa mengakhiri "
                                  "heredoc di situ. Ganti kata penutupnya.")
    else:
        return _tanya_tampung(f"Penutup heredoc `{d}` tidak ditemukan sebagai baris tersendiri.")
    if jenis == "subst" and not (j + 1 < len(baris) and baris[j + 1].lstrip().startswith(")")):
        return _tanya_tampung("Sesudah penutup heredoc di dalam `$(cat <<..)` harus langsung `)`.")


# Here-string `<<<` hanya ke perintah baca data
_HERESTRING_DATA = {"grep", "egrep", "fgrep", "rg", "wc", "head", "tail", "jq", "yq", "tr", "cut", "read", "cat",
                    "sort", "base64", "md5sum", "sha256sum", "sha1sum", "column", "nl", "rev", "tac"}


def _awal_segmen(kiri: str) -> int:
    """Posisi sesudah pemisah perintah terakhir yang TIDAK di dalam kutip dan tidak di-escape (`\\;` = teks)."""
    awal, kutip, i = 0, "", 0
    while i < len(kiri):
        ch = kiri[i]
        if ch == "\\" and kutip != "'":
            i += 2
            continue
        if kutip:
            if ch == kutip:
                kutip = ""
        elif ch == "#" and (i == 0 or kiri[i - 1] in " \t\n;|&("):
            j = kiri.find("\n", i)  # komentar sampai akhir baris: kutip di dalamnya bukan kutip (review R8)
            if j < 0:
                break
            i = j
            continue
        elif ch in "'\"":
            kutip = ch
        elif ch in ";|&\n({`":
            awal = i + 1
        i += 1
    return awal


def cek_herestring_dikenal(cmd: str) -> None:
    for m in re.finditer(r"<<<", cmd):
        kiri = cmd[:m.start()]
        kata = kiri[_awal_segmen(kiri):].split()
        while kata and re.fullmatch(r"[A-Za-z_]\w*=[^\s'\"`$\\]*", kata[0]):
            kata = kata[1:]  # `IFS=, read -r a b <<< ..`: penugasan awalan
        if not kata or kata[0] not in _HERESTRING_DATA or any("\\" in k for k in kata):
            return _tanya_tampung("Here-string `<<<` hanya dikenali untuk perintah baca data (grep, jq, read, ..). "
                                  "Penerima lain (shell, interpreter, editor, pengalihan fd) DITANYA.")


_ENV_PEMUAT = (r"(PYTHONINSPECT|PYTHONSTARTUP|BASH_ENV|NODE_OPTIONS|BUN_OPTIONS|PERL5OPT|PERL5DB|RUBYOPT|LD_PRELOAD|LD_AUDIT|"
               r"PROMPT_COMMAND|ZDOTDIR|PS4|LESSOPEN|NPM_CONFIG_SCRIPT_SHELL|NPM_CONFIG_NODE_OPTIONS|PYTHONBREAKPOINT|"
               r"PYTHONHOME|PYTEST_PLUGINS|PYTEST_ADDOPTS|BUN_INSPECT_PRELOAD|DYLD_INSERT_LIBRARIES|JAVA_TOOL_OPTIONS|"
               r"BASH_FUNC_\w+%%)")


def cek_env_pemuat(cmd: str) -> None:
    """Variabel lingkungan yang membuat interpreter/shell membaca kode tambahan (review R8-R10), di kedua alat.
    Kutip/`\\` dibuang dulu (`env 'BASH_ENV=..'`, `B\\ASH_ENV=`); env Windows tidak peka huruf besar-kecil. Satu-satunya
    nilai yang dikenal aman: NODE_OPTIONS=--max-old-space-size=<angka> saja."""
    teks = re.sub(r"(^|[\s;&|(])(?:\$env:)?NODE_OPTIONS\s?=\s?(['\"]?)--max-old-space-size=\d+\2(?=[\s;&|)]|$)", r"\1", cmd)
    teks = re.sub(r"['\"\\]", "", teks)
    if re.search(r"\bMAKEFLAGS=\S*--ev", teks):
        _tanya_tampung("`MAKEFLAGS=--eval` menjalankan kode makefile yang tidak diperiksa pagar.")
    if re.search(r"\bscript-shell\b", teks) and re.search(r"\b(npm|pnpm|yarn)\b", teks):
        _tanya_tampung("`script-shell` mengganti shell yang menjalankan skrip npm.")
    m = re.search(rf"(?:^|[\s;&|(]){_ENV_PEMUAT}\+?=|\$\{{{_ENV_PEMUAT}:?=|\$\{{?env:{_ENV_PEMUAT}\}}?\s*\+?=|"
                  rf"(?:set-item|new-item|si|ni|set-content|sc)\s[^;|\n]*\benv:/?{_ENV_PEMUAT}\b|"
                  rf"SetEnvironmentVariable\(\s*{_ENV_PEMUAT}\b|"
                  rf"(?:^|[\s;&|(])(?:setx|read|for|printf\s+-v|mapfile|readarray)\s+(?:-\w+\s+)*{_ENV_PEMUAT}\b", teks, re.I)
    if m:
        _tanya_tampung(f"`{next(g for g in m.groups() if g)}` membuat shell/interpreter menjalankan kode tambahan yang "
                       "tidak diperiksa pagar.")


# Perintah yang argumennya sudah diperiksa pemeriksa lain, atau hanya membaca/mencetak teks. Program DI LUAR daftar ini
# yang diberi nama berkas pagar atau nama shell DITANYA (review R10: rimraf, robocopy, chronic, hyperfine, chroot ..).
_PERINTAH_DIKENAL = set("""
    echo printf cat bat head tail less more grep egrep fgrep rg ag ls dir ll tree stat file wc du df test [ [[ diff cmp comm
    colordiff sort uniq cut tr awk gawk mawk sed jq yq column fold fmt nl tac rev paste join tee xxd od hexdump strings
    md5sum sha1sum sha256sum sha512sum cksum pytest vitest jest tsc mypy pyright flake8 pylint markdownlint bandit basename dirname realpath readlink cygpath pwd which where whereis type
    command hash man help info date sleep true false : seq expr let read export declare typeset local readonly unset set
    shift return exit break continue wait cd chdir pushd popd set-location push-location pop-location sl git gh glab docker
    docker-compose podman kubectl oc rm rmdir mv cp ln mkdir touch chmod chown install dd truncate shred unlink patch attrib curl wget ssh scp sftp find fd fdfind bfs gfind make gmake nmake cmd source .
    remove-item ri del erase rd move-item mi move rename-item rni ren rename copy copy-item cpi new-item ni mklink
    set-content sc add-content ac out-file tee-object clear-content clc get-content gc get-childitem gci get-item gi
    select-string sls test-path resolve-path rvpa split-path join-path get-command gcm write-output write-host get-filehash
    select-object select where-object foreach-object % ? measure-object sort-object get-date start-sleep convertfrom-json
    pip pip3 pipx apt apt-get brew choco winget scoop dnf yum apk pacman npm ps pgrep pkill kill killall tasklist taskkill
    ed ex red iconv alias unalias complete gitleaks semgrep skillspector claude code shellcheck expand-archive
    case esac in for select while until if then elif else fi do done function eval exec trap get-process gps stop-process
    """.split())


def cek_program_tak_dikenal(c: str, tok: list[str], dibungkus: bool = False) -> None:
    nama = re.sub(r"\.(exe|cmd|bat|com)$", "", c)
    if dibungkus and re.search(r"\s", tok[0]):
        return _tanya_tampung("Pembungkus (`watch`, `parallel`, ..) diberi perintah dalam satu teks berkutip; isinya tidak "
                              "diperiksa pagar. Tulis tanpa kutip.")
    menulis = nama == "yq" and any(re.match(r"-\w*i|--inplace", a) for a in tok[1:]) or nama == "tree" and "-o" in tok
    if nama in _PERINTAH_DIKENAL and not menulis or nama in SHELL or nama in _PEMBUNGKUS_JALAN or _jenis_interp(nama) or \
            _EDITOR_POLA.fullmatch(nama) or not dibungkus and not re.match(r"[a-z]|7z", nama):
        return
    for j, a in enumerate(tok[1:], 1):
        dalam = re.sub(r"\.exe$", "", re.split(r"[/\\]", a)[-1].lower())
        if re.search(r"\s", a) and nama in ("hyperfine", "entr", "concurrently", "npm-run-all") and a.split()[:1] and \
                (a.split()[0] in _EXEC_TULIS | {"git", "bash", "sh"}):
            return _tanya_tampung(f"`{c}` menjalankan teks perintah yang tidak diperiksa pagar; jalankan langsung.")
        if dibungkus and (a.lower() == "git" or a in _EXEC_TULIS):
            # opsi pembungkus yang tidak dikenal bernilai menggeser nama perintah (`nice --adjustment 5 rm F`; R11)
            return _tanya_tampung(f"Letak perintah di belakang pembungkus tidak pasti (`{c}` atau `{a}`?); tulis perintahnya "
                                  "tanpa pembungkus.")
        if _menyebut_pagar(a):
            return _tanya_tampung(f"Pagar tidak mengenal `{c}` dan tidak tahu apakah ia mengubah `{a[:40]}` (berkas/folder "
                                  "pagar); pastikan hanya membaca.")
        if (not tok[j - 1].startswith("-") or tok[j - 1] == "--") and tok[1] not in ("install", "use", "add") and (dalam in _SHELL_DIPERIKSA | {"zsh", "fish", "cmd", "pwsh", "powershell"} or
                                               dalam in ("python", "python3", "node", "perl", "ruby", "php")):
            return _tanya_tampung(f"`{c}` tampaknya menjalankan `{a[:30]}`; isinya tidak diperiksa pagar. Jalankan langsung.")


_HAPUS_SEMUA = {"rm", "del", "erase", "rd", "rmdir", "ri", "remove-item", "mv", "move", "move-item", "mi", "rimraf", "del-cli",
                "trash", "shred", "rsync", "robocopy", "xcopy"}


def _seisi_folder(a: str) -> bool:
    """Target = seluruh isi folder kerja proyek atau `tools` (`rm -r .`, `rm *`, `rimraf tools`). Di subfolder yang pasti
    (`cd build && rm *`) tidak berlaku."""
    efektif = STATUS.get("cwd_efektif")
    if efektif and not _cwd_tak_pasti() and not (_jalur_rapi(ROOT) + "/").startswith(_jalur_rapi(efektif).rstrip("/") + "/"):
        return False  # folder kerja bukan akar repo atau induknya
    p = re.sub(r"^(?:\./|\$PWD/|\$\{PWD\}/|\$\(pwd\)/)+", "", a.strip("'\"").replace("\\", "/") + "/", flags=re.I).strip("/")
    return p.lower() in ("", ".", "*", "*.*", "tools", "tools/*", "$pwd", "${pwd}", "{*,.*}", ".*") and a not in ("", "/")


_PS_ARGUMEN = {"remove-item", "ri", "rm", "del", "erase", "rd", "rmdir", "move-item", "mi", "mv", "move", "rename-item", "rni",
               "ren", "set-content", "sc", "add-content", "ac", "clear-content", "clc", "out-file", "copy-item", "cpi", "cp", "copy",
               "new-item", "ni"}
_PS_TULIS = (r"(?:remove-item|ri|rm|del|erase|rd|rmdir|move-item|mi|mv|move|rename-item|rni|ren|set-content|sc|clear-content|"
             r"clc|out-file)")


def cek_powershell_tak_langsung(cmd: str) -> None:
    """Jalan tak langsung khas PowerShell: metode .NET, `& $x`, Start-Process shell, nama pagar lewat pipa/variabel
    (review R10). Isinya tidak dibaca pasti, jadi DITANYA."""
    if re.search(r"\[(?:system\.)?io\.[^\]]*\]::(?:delete|move|write|create|copy|replace|append|open)|"
                 r"\[[\w.]*(?:StreamWriter|FileStream|FileInfo|DirectoryInfo)\]|"
                 r"\.(?:delete|moveto|copyto)\s*\(|(?:%|\bforeach-object)\s+(?:-membername\s+)?(?:delete|moveto)\b", cmd, re.I):
        _tanya_tampung("Metode .NET yang menghapus/menulis berkas tidak diperiksa targetnya oleh pagar.")
    if re.search(r"(?:^|[;|{(\n])\s*[&.]\s*\$", cmd):
        _tanya_tampung("`& $x` menjalankan perintah dari variabel; tulis nama perintahnya langsung.")
    if re.search(r"(?:^|[;|{(\n&])\s*(?:start-process|saps|start)\s[^;|\n]*?\b(?:bash|sh|cmd|pwsh|powershell|python[\w.]*|node|"
                 r"wsl|git)\b", cmd, re.I):
        _tanya_tampung("`Start-Process` menjalankan shell/interpreter/git yang isinya tidak diperiksa pagar.")
    if re.search(r"Process\]::Start\b|\[scriptblock\]::create|\.InvokeScript\s*\(", cmd, re.I):
        _tanya_tampung("Metode .NET yang menjalankan program/teks PowerShell tidak diperiksa isinya oleh pagar.")
    if re.search(rf"\|\s*{_PS_TULIS}\b|(?:^|[;|{{(\n])\s*{_PS_TULIS}\s[^;|\n]*\$", cmd, re.I) and \
            any(_menyebut_pagar(f + k) for k in list(dict.fromkeys(re.split(r"[\s|;(){}'\"]+", cmd)))[:400] if k[:1] not in ("", "-", "$")
                for f in ("", *((".claude/", ".claude/hooks/") if re.fullmatch(r"\w[\w.-]*\.\w+", k) else ()))):
        _tanya_tampung("Nama berkas/folder pagar dipakai bersama perintah tulis lewat pipa atau variabel PowerShell; "
                       "pastikan targetnya.")
    # daftar berkas tanpa folder/pola (`gci -Force | ri`) = semua isi folder kerja, termasuk berkas pagar (review R11)
    if re.search(r"(?:^|[;{(\n])\s*(?:get-childitem|gci|dir|ls)(?:\s+-(?!path|filter|include|literalpath)\w+)*\s*"
                 r"(?:\|[^;|\n]*)*\|\s*(?:remove-item|ri|rm|del|erase|rd|rmdir|move-item|mi|mv|move)\b", cmd, re.I):
        _tanya_tampung("Menghapus/memindah semua isi folder kerja lewat pipa; termasuk berkas aturan/pagar.")


def cek_struktur_mentah(cmd: str) -> None:
    """Konstruksi yang membuat pemindai kutip pagar dan bash bisa berbeda arah (review R6 T9): DITANYA."""
    if re.search(r"\$\{[^}\n]*(\$\(|`|[\"'])", cmd):
        _tanya_tampung("`${..}` yang memuat substitusi/kutip bersarang tidak bisa dibaca pasti oleh pagar.")
    if re.search(r"(?:^|[;&|\n(`])[ \t]*\{[^\s}]*(?:,|\.\.)[^}]*\}", cmd):
        _tanya_tampung("`{..}` tanpa spasi di posisi perintah adalah ekspansi brace (`{bash,}` = `bash`), bukan grup; "
                       "nama perintahnya baru diketahui saat jalan.")
    if re.search(r"\bsqlite3?\b", cmd) and re.search(r"\.(?:shell|system|output|once|load|import|backup|save)\b", cmd):
        _tanya_tampung("Perintah titik sqlite (`.shell`/`.system`/`.output`/..) menjalankan perintah atau menulis berkas "
                       "yang tidak diperiksa pagar (review R8).")
    if re.search(r"\$\([^)]*\bcase\b", cmd) or "`#" in cmd:
        _tanya_tampung("`case` di dalam `$(..)` atau `#` di awal backtick tidak bisa dibaca pasti oleh pagar.")
    if re.search(r"(?:^|[;&|\n(])[ \t]*(?:function[ \t]+[\w-]+|[\w-]+[ \t]*\([ \t]*\))[ \t]*[{(]", cmd):
        _tanya_tampung("Definisi fungsi shell: isinya dijalankan dengan argumen yang baru diketahui saat jalan "
                       "(19C butir 9). Tulis perintahnya langsung.")


# Shell yang `-c`-nya dibaca dengan aturan bash. Shell lain (zsh, fish, rbash, tcsh, nu, wsl, ..) dan penjalan antrean
# perintah (su, at, batch, script) selalu DITANYA: tata bahasanya berbeda atau isinya tidak diperiksa (review R8, R9).
_SHELL_DIPERIKSA = {"bash", "sh", "dash", "ksh"}
_SHELL_LAIN = {"zsh", "fish", "mksh", "pdksh", "rbash", "ash", "yash", "csh", "tcsh", "posh", "oksh", "loksh", "elvish",
               "nu", "xonsh", "hush", "msh", "busybox", "wsl", "su", "at", "batch", "script"}
_OPSI_KODE = {"shell": ("-c",), "python": ("-c",), "node": ("-e",), "bun": ("-e",), "perl": ("-e",), "ruby": ("-e",),
              "php": ("-r",)}
# Pembungkus penjalan -> subperintah yang menjalankan program (None = langsung)
_PEMBUNGKUS_JALAN = {"uvx": None, "npx": None, "pnpx": None, "bunx": None,
                     "npm": ("exec", "x", "explore"),
                     "pnpm": ("exec", "dlx"), "yarn": ("exec", "dlx", "node"), "uv": ("run",), "poetry": ("run", "shell"),
                     "pipenv": ("run", "shell"), "pdm": ("run",), "hatch": ("run",), "rye": ("run",), "conda": ("run",),
                     "mamba": ("run",), "micromamba": ("run",), "pixi": ("run",), "bundle": ("exec",),
                     "mise": ("exec", "x"), "direnv": ("exec",)}
# `pnpm bash` = `pnpm exec bash` (juga yarn): tanpa subperintah ini, nama program dicari di semua argumen
_SUB_PAKET = {"add", "install", "i", "ci", "remove", "rm", "uninstall", "up", "update", "upgrade", "run", "why", "info", "view",
              "config", "link", "unlink", "list", "ls", "outdated", "init", "create", "test", "publish", "pack", "audit"}
# Satu-satunya nama yang isi `-c`/`-e`-nya sampai ke pemeriksa isi (inner_shell, cek_interpreter). Nama lain
# (`python.bat`, `node.cmd`, `php-cgi`, `python3.13t`) hanya boleh menjalankan berkas (review R10 TINGGI-1).
_NAMA_DIPERIKSA = re.compile(r"python3?(\.\d+)?|pythonw|py|node|bun|perl|ruby|php|bash|sh|dash|ksh")
_SUB_RUNTIME = {"install", "i", "add", "remove", "rm", "update", "outdated", "upgrade", "link", "unlink", "pm", "build",
                "test", "init", "create", "audit", "task", "fmt", "lint", "check", "cache", "info", "doc", "bench",
                "compile", "uninstall", "clean", "types", "why", "publish", "coverage"}
_INTERP_LAIN = re.compile(r"^(ipython[0-9.]*|pypy[0-9.]*|lua[0-9.]*|luajit|julia|rscript|r|tclsh[0-9.]*|wish|groovy|jshell|"
                          r"micropython|graalpy|jython|bpython|ptpython|wperl|jruby|truffleruby|hhvm|qjs|tsx|ts-node|"
                          r"osascript|irb|ghci|scala|kotlin|swift|elixir|iex|erl|guile|racket|sbcl|clisp)$")


def _skrip_jelas(a: str) -> bool:
    """Berkas skrip yang pasti: jalur relatif (atau absolut DI DALAM folder kerja) dari huruf biasa; bukan opsi,
    variabel, glob, stdin, /dev/fd, atau /proc."""
    if not re.fullmatch(r"[\w@%+=,./\\: -]+", a) or a.startswith(("-", "+", " ")):
        return False
    jalur = re.sub(r"^/([A-Za-z])/", r"\1:/", a.replace("\\", "/"))  # `/c/Users/..` (Git Bash) = `C:/Users/..`
    norm = posixpath.normpath(jalur).lower()
    if re.search(r"(^|/)(dev/(std\w+|fd|tty)|proc/)|(^|/)(std(in|out|err)|con(in\$)?)$", norm):
        return False
    if re.match(r"/|[a-z]:", norm):
        akar = [posixpath.normpath(os.path.abspath(k).replace("\\", "/")).lower() for k in (CWD_KANDIDAT or [ROOT])]
        return any(norm.startswith(k.rstrip("/") + "/") for k in akar if not re.match(r"/(dev|proc)(/|$)", k))
    # `cd /dev && bash ./stdin`, `env -C /dev ..`, `cd /d?v`: folder kerjanya sendiri /dev, /proc, atau glob
    folder = [str(k).replace("\\", "/") for k in [STATUS.get("cwd_efektif") or "", *CWD_KANDIDAT[1:]]]
    return ":" not in norm and not any(re.match(r"/+(dev|proc)(/|$)", k, re.I) or re.search(r"[*?\[]", k) for k in folder)


def _berkas_skrip(a: str) -> bool:
    """`_skrip_jelas` yang juga tampak seperti berkas (ada `.` atau `/`), bukan subperintah (`R CMD`, `deno task`)."""
    return _skrip_jelas(a) and bool(re.search(r"\w.*[./\\]|[./\\].*\w", a))


def _penanda_xargs(tok: list[str]) -> str:
    """Penanda pengganti xargs/parallel selain `{}` (`-I%`, `-I X`, `--replace=X`); isinya masuk ke teks kode."""
    for j, a in enumerate(tok):
        m = re.match(r"(?:-[0-9a-zA-Z]*I|-i|--replace=|--replace$)(.*)", a, re.S)
        if m and not a.startswith("--") or m and "replace" in a:
            nilai = m.group(1) or (tok[j + 1] if a.endswith("I") and j + 1 < len(tok) else "")
            if nilai and nilai != "{}":
                return nilai
    return ""


def _jenis_interp(nama: str) -> str:
    """"shell"/"python"/"node"/.. = dua bentuknya dikenal; "lain" = hanya skrip berkas; "" = bukan interpreter."""
    if nama in _SHELL_DIPERIKSA:
        return "shell"
    m = re.fullmatch(r"(python|py|node|deno|bun|perl|ruby|php)w?(?:js)?[0-9.-]*[a-z]?(?:-(?:dbg|cgi|cli|fpm))?", nama)
    if m:
        return {"py": "python"}.get(m.group(1), m.group(1))
    # `bash5`, `sh-5.2`, `python_d`, `python3-intel64`: hanya bentuk skrip berkas
    return "lain" if _INTERP_LAIN.match(nama) or re.fullmatch(r"(bash|sh|dash|ksh)[0-9.-]+|python.*", nama) else ""


def _tanya_bentuk(c: str) -> None:
    _tanya_tampung(f"`{c}` hanya dikenali dalam dua bentuk: `{c} <berkas skrip>` atau kode di argumen (`-c`/`-e`) tanpa "
                   "opsi lain. Bentuk ini bisa membaca kode dari stdin atau memuat kode yang tidak diperiksa pagar.")


def cek_pembaca_stdin(c: str, tok: list[str], penanda: str = "") -> None:
    """DAFTAR PUTIH SEMPIT (tahap 5, keputusan User 19 Des 2026 sesudah review R7-R9): shell/interpreter hanya tidak
    ditanya dalam dua bentuk, dinilai dari argumen PERTAMA: (1) berkas skrip, (2) `-c`/`-e <kode>` yang isinya
    diperiksa. Opsi interpreter TIDAK dibaca satu per satu; opsi apa pun, `--`, `-m`, versi = DITANYA."""
    nama = re.sub(r"\.(exe|cmd|bat|com)$", "", c)
    arg = list(tok[1:])
    if nama in _SHELL_LAIN:
        return _tanya_bentuk(c)
    if nama in ("source", ".") and arg and not _skrip_jelas(re.sub(r"^(~|\$HOME|\$\{HOME\})/", "", arg[0])):
        return _tanya_tampung(f"`{c} {arg[0][:30]}` menjalankan isi berkas/stdin yang tidak pasti di shell ini.")
    if nama in ("make", "gmake", "nmake") and any(
            a.startswith("--ev") or re.match(r"-[A-Za-z]*E", a) or re.fullmatch(r"-[A-Za-z]+f", a) or
            re.search(r"/(dev|proc)/|\$\(|^SHELL=", a) or
            a in ("-f", "--file", "--makefile") and not _skrip_jelas("".join(arg[j + 1:j + 2]))
            or re.match(r"-f.|--(?:make)?file=", a) and not _skrip_jelas(re.sub(r"^(-f|--(make)?file=)", "", a))
            for j, a in enumerate(arg)):
        return _tanya_tampung(f"`{c}` membaca makefile dari stdin/argumen yang tidak diperiksa pagar.")
    isi_trap = [a for a in arg if a != "--"][:1] if nama == "trap" else []
    if isi_trap and isi_trap[0] not in ("", "-", "-l", "-p") or \
            nama in ("fd", "fdfind") and any(re.match(r"-[A-Za-z]*[xX]|--exec", a) for a in arg) or \
            nama in ("bfs", "gfind") and any(re.match(r"-(exec|ok|delete|fprint|fls)", a) for a in arg):
        return _tanya_tampung(f"`{c}` menjalankan perintah lain yang tidak diperiksa pagar (review R10).")
    if nama in _PEMBUNGKUS_JALAN:
        # `uv run python ..`, `npx node ..`: interpreter di dalam pembungkus selalu DITANYA (opsi pembungkus bisa
        # bernilai, jadi letak perintah sebenarnya tidak pasti)
        sub = _PEMBUNGKUS_JALAN[nama]
        bernilai = {"-C", "--dir", "--filter", "-F", "--prefix", "-w", "--workspace", "--with", "--python", "--directory",
                    "--project", "-k"}  # nilainya bukan nama program
        if any(_menyebut_pagar(a) for a in arg):  # pada SEMUA argumen, sebelum keputusan subperintah (review R11)
            return _tanya_tampung(f"`{c}` menjalankan program dengan nama berkas/folder pagar; pastikan hanya membaca.")
        # subperintah = kata bukan opsi PERTAMA (`pnpm shx rm ..` bukan `pnpm rm`; review R11)
        pertama = next((a for j, a in enumerate(arg) if not a.startswith("-") and not (j and arg[j - 1] in bernilai)), "")
        mulai = 0 if sub is None else next((j + (a != "node") for j, a in enumerate(arg)
                                            if a in sub and (a != "x" or a == pertama)), None)
        if mulai is None:
            if nama not in ("pnpm", "yarn") or pertama in _SUB_PAKET - {"run"}:
                return
            mulai = 0
        if sub and mulai and arg[mulai - 1] == "shell":
            return _tanya_bentuk(f"{c} shell")
        if any(re.match(r"-c|--cal?l?(=|$)", a) for a in arg[:mulai]):  # `npm -c '..' exec`
            return _tanya_bentuk(c)
        program = False  # sudah lewat nama program? (kata bukan opsi yang tidak didahului opsi)
        for j, a in enumerate(arg[mulai:], mulai):
            dalam = re.sub(r"(\.exe|\.cmd|\.bat|(?<=.)@[\w.^~-]+)$", "", re.split(r"[/\\]", a)[-1].lower())
            kunci = a.split("=", 1)[0]
            berikut = arg[j + 1] if j + 1 < len(arg) else ""
            if j > mulai and arg[j - 1] in bernilai:
                continue
            if dalam in ("tsx", "ts-node") and _berkas_skrip(berikut):
                return  # `pnpm tsx scripts/seed.ts` = bentuk berkas skrip
            if program and a == "-c" and re.fullmatch(r"[\w./-]+\.(ini|toml|cfg|json|ya?ml|[cm]?[jt]s)", berikut):
                continue  # `npx jest -c jest.config.js`: berkas konfigurasi, bukan kode
            polos = "/" not in a or a.startswith(("/", "."))  # `tests/time` bukan program `time`
            if a == "-" or a.startswith("-c") or len(kunci) > 2 and "--call".startswith(kunci) or \
                    not program and (a in ("-m", "--module", "-s", "--script") or nama == "uv" and "://" in a) or \
                    dalam in _SHELL_LAIN or dalam in ("cmd", "pwsh", "powershell", "git", "del", "rd", "ren") or \
                    polos and dalam in _EXEC_TULIS - {"install"} or _jenis_interp(dalam) or \
                    polos and dalam in PEMBUNGKUS and not (program and dalam in ("watch", "time", "command")):
                return _tanya_tampung(f"`{c}` menjalankan interpreter/kode lewat pembungkus (`{a[:30]}`); tidak diperiksa "
                                      "pagar. Jalankan perintahnya langsung.")
            program = program or not a.startswith("-") and not (j > mulai and arg[j - 1].startswith("-"))
        return
    if nama == "cmd":
        # hanya `/c` sebagai sakelar PERTAMA (isi diperiksa inner_shell); `/k`, `/q`, tanpa sakelar = DITANYA
        if c != "cmd" or len(arg) < 2 or arg[0].lower() not in ("/c", "//c"):
            _tanya_bentuk(c)
        return
    jenis = _jenis_interp(nama)
    if not jenis:
        return
    if jenis in ("deno", "bun") and arg and arg[0] in ("run", "x", "serve", "repl", "eval", "exec", "jupyter"):
        # subperintah yang menjalankan kode: hanya dengan nama berkas/skrip langsung sesudahnya
        # `bun run bash`/`bun run rm ..` menjalankan program sistem bila tidak ada skrip bernama itu (review R11)
        if arg[0] in ("repl", "eval", "exec", "jupyter") or len(arg) < 2 or not _skrip_jelas(arg[1]) or \
                arg[1] in _EXEC_TULIS | _SHELL_LAIN | {"git", "cmd", "pwsh", "powershell"} or _jenis_interp(arg[1]) or \
                any(a in _EXEC_TULIS or _menyebut_pagar(a) for a in arg[1:]):
            _tanya_bentuk(c)
        return
    if jenis in ("deno", "bun") and arg and arg[0] in _SUB_RUNTIME:
        # subperintah pengelola (`bun install`, `deno task dev`): tanpa kode sebaris, URL, atau stdin
        if any(a == "-" or re.match(r"(-e|-p|-r|--eval|--print|--preload|--require|--import)(=|$)", a) or
               re.search(r"://|/(dev|proc)/", a) for a in arg[1:]):
            _tanya_bentuk(c)
        return
    if nama in ("tsx", "ts-node") and arg[:1] == ["watch"]:
        arg = arg[1:]
    # Bentuk 1: `<nama> <berkas>`; argumen sesudahnya milik skrip. Kata polos (`php artisan`, `node server`) adalah berkas
    # bagi interpreter baku; bagi yang lain bisa subperintah (`R CMD`, `deno ..`), jadi wajib memuat `.` atau `/`.
    if arg and (_berkas_skrip(arg[0]) if jenis in ("lain", "deno", "bun") else
                _skrip_jelas(arg[0]) and arg[0] not in ("inspect", "debug")):
        return
    if _NAMA_DIPERIKSA.fullmatch(c) and len(arg) > 1 and not (penanda and penanda in arg[1]) and \
            arg[0] in _OPSI_KODE.get(jenis, ()) and not re.match(r"\s*(?:$|[-+$`<>]|\{\})", arg[1]) and \
            not re.search(r"[;&|]\s*\{\}", arg[1]):
        # bentuk 2: kode di argumen, diperiksa inner_shell/cek_interpreter. Selain shell dan python, opsi SESUDAH kode
        # masih dibaca interpreter (`node -e 1 --import data:..`), jadi tidak boleh ada.
        if any(_menyebut_pagar(a) for a in arg[2:]):  # `sh -c 'echo x > "$1"' _ AGENTS.md` (review R11)
            return _tanya_tampung(f"Kode `{c} {arg[0]}` diberi nama berkas/folder pagar sebagai argumen; pastikan hanya membaca.")
        if jenis in ("shell", "python") or not any(a.startswith("-") for a in arg[2:]):
            return
    _tanya_bentuk(c)


# sed: hanya skrip sederhana yang diloloskan (cetak/hapus/substitusi tanpa flag e/w); selain itu DITANYA (R6 T10)
_SED_ALAMAT = r"(?:\d+|\$|/(?:[^/\\\n]|\\.)*/)(?:,(?:\d+|\$|/(?:[^/\\\n]|\\.)*/))?!?"
_SED_S = "|".join(r"s{d}(?:[^{d}\\\n]|\\.)*{d}(?:[^{d}\\\n]|\\.)*{d}[gpiI0-9]*".format(d=re.escape(d)) for d in "/|#,:@")
_SED_Y = r"y/(?:[^/\\\n]|\\.)*/(?:[^/\\\n]|\\.)*/"
_SED_PERINTAH = rf"(?:{_SED_ALAMAT})?[ \t]*(?:[pdqPnN=]|{_SED_S}|{_SED_Y})"
_SED_AMAN = re.compile(rf"[ \t]*{_SED_PERINTAH}(?:[ \t]*[;\n][ \t]*{_SED_PERINTAH})*[ \t]*;?[ \t]*")


def cek_sed_dikenal(tok: list[str]) -> None:
    args = tok[1:]
    skrip: list[str] = []
    ada_e = False
    j = 0
    # Opsi memakai DAFTAR PUTIH (review R7: `--fi=/dev/stdin` adalah singkatan `--file`); opsi lain DITANYA.
    _PANJANG_AMAN = ("--quiet", "--silent", "--regexp-extended", "--separate", "--null-data", "--unbuffered",
                     "--posix", "--debug", "--sandbox", "--follow-symlinks")
    posisi: list[str] = []
    while j < len(args):
        a = args[j]
        if a == "--":
            posisi += args[j + 1:]
            break
        if a.startswith("--"):
            kunci = a.split("=", 1)[0]
            if len(kunci) >= 4 and "--expression".startswith(kunci):
                ada_e = True
                if "=" in a:
                    skrip.append(a.split("=", 1)[1])
                elif j + 1 < len(args):
                    skrip.append(args[j + 1]); j += 1
            elif kunci == "--in-place":
                if "=" in a and not re.fullmatch(r"[\w.~-]*", a.split("=", 1)[1]):
                    return _tanya_tampung("Sufiks cadangan `sed --in-place=` dengan `*`/`/` menulis ke jalur lain.")
            elif len(kunci) >= 4 and "--in-place".startswith(kunci):
                # singkatan `--in`, `--in-pl`: pemeriksa tolak lama hanya mengenal `--in-place` utuh (review R8)
                return _tanya_tampung(f"Singkatan `sed {kunci}` (menulis di tempat) tidak dikenali pasti; tulis "
                                      "`-i` atau `--in-place`.")
            elif a in ("--version", "--help"):
                pass
            elif not (len(kunci) >= 4 and any(p.startswith(kunci) for p in _PANJANG_AMAN) and "=" not in a):
                return _tanya_tampung(f"Opsi sed `{a[:30]}` tidak dikenali pasti oleh pagar (mis. `--file`).")
        elif a.startswith("-") and len(a) > 1:
            m = re.fullmatch(r"-([nErsuz]*)(?:(e)(.*)|(i.*))?", a, re.S)
            if not m:
                return _tanya_tampung(f"Opsi sed `{a[:30]}` tidak dikenali pasti oleh pagar (mis. `-f`).")
            if m.group(4) and not re.fullmatch(r"i[\w.~-]*", m.group(4)):
                # GNU sed: `*` di sufiks diganti nama berkas dan `/` menulis cadangan ke folder lain (review R8)
                return _tanya_tampung("Sufiks cadangan `sed -i` dengan `*`/`/` menulis ke jalur lain; pastikan targetnya.")
            if m.group(2):
                ada_e = True
                if m.group(3):
                    skrip.append(m.group(3))  # `-e'1p'` menempel
                elif j + 1 < len(args):
                    skrip.append(args[j + 1]); j += 1
        else:
            posisi.append(a)
        j += 1
    if not ada_e:
        skrip = posisi[:1]
    for s in skrip:
        if len(s) > 2000 or not _SED_AMAN.fullmatch(s):
            return _tanya_tampung("Skrip sed di luar bentuk sederhana (p, d, q, s///[gpi], y///) bisa menulis berkas "
                                  "atau menjalankan perintah (e, w, r); pastikan isinya.")


# Semua varian editor (review R7: vimdiff, gvim, rview, vim.tiny, editor, ..); sufiks `.tiny`/`.basic`/`-nox` ikut
_EDITOR_POLA = re.compile(r"(?:[gre]|rg)?(?:vi|vim\w*|nvim\w*|view|vimdiff|ex|ed|emacs\w*|nano|rnano|nvi|elvis|mg|"
                          r"jed|joe|micro|kak|hx|helix|editor|sensible-editor|select-editor|pico|vis|neovide|"
                          r"vimr|gnvim|nvim-qt)(?:[.-]\w+)*")  # vimx/vimtutor/neovide (review R8 RENDAH)


_FOLDER_PAGAR = (".claude", ".agents", ".git", ".gemini", "tools/git-hooks")
_NAMA_DASAR_PAGAR = {"settings.json", "settings.local.json", "hooks.json", "config", "HEAD", "index", "packed-refs",
                     "ORIG_HEAD", "FETCH_HEAD", "description", "info", "hooks", "refs", "objects", "agents", "rules",
                     "skills", "commands", "run_hook.sh", "guard_bash.py", "guard_files.py", "pagar_proyek.py",
                     "pre-commit", "pre-push", "commit-msg", "AGENTS.md", "CLAUDE.md", "GEMINI.md", "CLAUDE.local.md"}


_EXEC_TULIS = {"rm", "rmdir", "unlink", "shred", "mv", "cp", "tee", "truncate", "dd", "sed", "perl", "chmod", "chown",
               "ln", "install", "touch"}


def _subfolder_biasa(t: str) -> bool:
    """Titik mulai find yang pasti subfolder biasa: jalur relatif tanpa `..`, glob, variabel, atau `~`; bukan folder
    kerja sendiri dalam tulisan apa pun (`.`, `.//`, `./.`), dan tidak memuat folder pagar (`tools`)."""
    if not re.fullmatch(r"[\w@%+=,./\\ -]+", t) or t.startswith(("/", "\\", "-")):
        return False
    norm = posixpath.normpath(t.replace("\\", "/")).lower()
    if norm == "." or ".." in re.split(r"[/\\]", t) or _cwd_tak_pasti():
        return False
    # sesudah `cd ..`, titik mulai bisa folder kerja awal sendiri atau induknya (review R10)
    awal = _jalur_rapi(CWD_KANDIDAT[0] if CWD_KANDIDAT else ROOT)
    calon = [norm]
    for k in _kandidat_relatif():  # relatif terhadap folder kerja awal, atau absolut bila di luarnya
        dasar = k if re.match(r"[a-z]:/", k) else posixpath.join(awal, k)  # `c:/x` bukan absolut bagi posixpath
        penuh = posixpath.normpath(posixpath.join(dasar, norm))
        if (awal + "/").startswith(penuh + "/"):
            return False
        calon.append(penuh[len(awal) + 1:] if penuh.startswith(awal + "/") else penuh)
    return not any((f + "/").startswith(n + "/") or re.search(r"(^|/)\.(claude|agents|git|gemini)(/|$)", n)
                   for f in _FOLDER_PAGAR for n in calon)


def _titik_find(tok: list[str]) -> tuple[list[str], int]:
    """Titik mulai find dan indeks awal ekspresinya (opsi global `-L`/`-O3`/`-D x` dilewati; review R7)."""
    i, titik = 1, []
    while i < len(tok) and (tok[i] in ("-H", "-L", "-P") or re.fullmatch(r"-O\d*", tok[i]) or tok[i] == "-D"):
        i += 2 if tok[i] == "-D" else 1
    while i < len(tok) and not (tok[i].startswith("-") or tok[i] in ("!", "(", "\\(")):
        titik.append(tok[i])
        i += 1
    if "-L" in tok or "-follow" in tok:
        titik.append(".")  # symlink diikuti: bisa keluar dari subfolder, jadi bukan titik mulai biasa
    return titik, i


def _cek_find_menurun(titik: list[str], tok: list[str], perintah: str) -> None:
    """Aksi find di luar subfolder biasa juga mengenai isi .claude/.git dst. (`find . -name settings.json -delete`
    mematikan semua hook; review R8, R9): selalu DITANYA. DITOLAK hanya bila aksinya jelas menulis DAN titik atau
    polanya cocok dengan folder/berkas pagar."""
    if titik and all(_subfolder_biasa(t) for t in titik):
        return
    _tanya_tampung("`find` dengan aksi -exec/-delete yang tidak dimulai dari subfolder biasa juga mengenai folder pagar "
                   "(.claude/.git/..); persempit titik mulainya (mis. `find src ..`).")
    if perintah not in _EXEC_TULIS:
        return
    for t in titik:
        if re.search(r"[*?\[]", t) and any(fnmatch.fnmatch(f, k) for f in _FOLDER_PAGAR
                                          for k in re.split(r"[/\\]", t) if k):
            tolak(f"`find {t}` (glob) mengenai folder pagar (HANDOVER_PROTOCOL 4.4).")
    for j, a in enumerate(tok[:-1]):
        if a not in ("-name", "-iname", "-path", "-ipath", "-wholename", "-iwholename"):
            continue
        pola = tok[j + 1]
        if a in ("-name", "-iname"):
            bandingan = (lambda n, p: fnmatch.fnmatch(n.lower(), p.lower())) if a == "-iname" else fnmatch.fnmatchcase
            if any(bandingan(n, pola) for n in _NAMA_DASAR_PAGAR):
                tolak(f"`find {a} {pola}` dari folder kerja juga mengenai berkas di dalam folder pagar "
                      "(.claude/.git/..); persempit titik mulainya (mis. `find src ..`) (HANDOVER_PROTOCOL 4.4).")
        else:
            contoh = [f"./{f}/x" for f in _FOLDER_PAGAR] + [f"./{f}/settings.json" for f in _FOLDER_PAGAR] + \
                     ["./.git/config", "./.git/HEAD", "./AGENTS.md", "./CLAUDE.md"]
            if any(fnmatch.fnmatchcase(p, pola) or fnmatch.fnmatchcase(p.lower(), pola.lower()) for p in contoh):
                tolak(f"`find {a} {pola}` mengenai folder/berkas pagar (HANDOVER_PROTOCOL 4.4).")


def cek_find_dikenal(tok: list[str]) -> None:
    """find yang MENGUBAH/MENJALANKAN (-exec/-delete/..) hanya dikenali dengan ekspresi AND sederhana (-name/-iname/
    -path/-type/-maxdepth/-mindepth/-newer/-mtime/-size) dan SATU klausa aksi. Selain itu DITANYA (R6 T11)."""
    aksi = [a for a in tok[1:] if a in ("-exec", "-execdir", "-ok", "-okdir", "-delete", "-fprint", "-fprint0",
                                         "-fprintf", "-fls")]
    if not aksi:
        return
    if len(aksi) > 1:
        return _tanya_tampung("`find` dengan lebih dari satu aksi (-exec/-delete) tidak dikenali pasti oleh pagar.")
    titik, i = _titik_find(tok)
    # ekspresi: DAFTAR PUTIH predikat AND sederhana (review R7: dulu daftar hitam, `-iwholename` lolos)
    bernilai = {"-name", "-iname", "-path", "-ipath", "-type", "-maxdepth", "-mindepth", "-mtime", "-mmin", "-atime",
                "-amin", "-ctime", "-cmin", "-size", "-newer", "-user", "-group", "-perm", "-uid", "-gid",
                "-fprint", "-fprint0", "-fls"}  # target -fprint diperiksa pemeriksa tulis lama
    tunggal = {"-empty", "-print", "-print0", "-true", "-xdev", "-mount", "-daystart", "-depth", "-nouser",
               "-nogroup", "-readable", "-writable", "-executable", "-a", "-and", "-delete", "-ls"}
    while i < len(tok):
        a = tok[i]
        if a in ("-exec", "-execdir", "-ok", "-okdir"):
            j = i + 1
            while j < len(tok) and tok[j] not in (";", "\\;", "+"):
                j += 1
            i = j + 1
            continue
        if a in bernilai:
            i += 2
            continue
        if a == "-fprintf":  # berkas dan format
            i += 3
            continue
        if a in tunggal:
            i += 1
            continue
        return _tanya_tampung(f"`find` dengan aksi -exec/-delete dan predikat `{a[:20]}` di luar ekspresi AND sederhana "
                              "(-name/-path/-type/-maxdepth/..) tidak dikenali pasti oleh pagar.")
    pola = [tok[j + 1] for j, a in enumerate(tok[:-1]) if a in ("-name", "-iname", "-path", "-ipath")]
    perintah, isi = "rm" if aksi[0] == "-delete" else "", []
    if aksi[0] in ("-exec", "-execdir", "-ok", "-okdir") and tok.index(aksi[0]) + 1 < len(tok):
        isi = [a for a in tok[tok.index(aksi[0]) + 1:] if a not in (";", "\\;", "+")]
        perintah = os.path.basename(isi[0]).lower() if isi else ""
    exec_baca = perintah in ("grep", "egrep", "fgrep", "rg", "ls", "cat", "wc", "head", "tail", "file", "stat", "du",
                             "echo", "md5sum", "sha1sum", "sha256sum", "basename", "dirname", "realpath", "readlink")
    # sed tanpa `-i` dan `cp {} tujuan` hanya MEMBACA yang ditemukan: cukup DITANYA (review R10; perl bisa unlink, R11)
    if perintah == "sed" and not any(re.match(r"-\w*i|--i", a) for a in isi[1:]) or \
            perintah == "cp" and isi[-1] != "{}" and not any(a.startswith(("-t", "--t")) for a in isi):
        perintah = ""
    for t in titik:
        if not exec_baca and not (isi and not perintah) and (
                terlindung(t) or glob_menyasar_pagar(t) or
                re.search(r"(^|[/\\])(\.git|\.claude|\.agents|\.gemini)([/\\]|$)", t, re.I)):
            tolak(f"`find {t} ... {aksi[0]}` bekerja di dalam berkas/folder pagar (HANDOVER_PROTOCOL 4.4).")
    if perintah in ("cat", "head", "tail", "grep", "egrep", "fgrep", "rg") and not all(map(_subfolder_biasa, titik or ["."])) \
            and not any(re.sub(r"[*?.\[\]/]", "", p) for p in pola) and not (
                perintah not in ("cat", "head", "tail") and any(re.match(r"-\w*[lLqc]", a) for a in isi[1:])):
        _tanya_tampung("`find` mencetak isi SEMUA berkas dari folder kerja, termasuk `.env`; beri pola -name atau mulai "
                       "dari subfolder (AGENTS.md 19C).")
    if not exec_baca and aksi[0] not in ("-fprint", "-fprint0", "-fls", "-fprintf"):
        _cek_find_menurun(titik, tok, perintah)
    if aksi[0] in ("-fprint", "-fprint0", "-fls", "-fprintf"):
        sasaran = tok[tok.index(aksi[0]) + 1] if tok.index(aksi[0]) + 1 < len(tok) else ""
        if not sasaran or sasaran.startswith(("~", "/", "..", "-")) or re.match(r"[A-Za-z]:", sasaran) or \
                re.search(r"[$`*?\[\]{}]", sasaran):
            _tanya_tampung(f"`find {aksi[0]} {sasaran[:30]}` menulis ke luar folder kerja atau ke jalur yang baru pasti "
                           "saat jalan.")
    if aksi[0] not in ("-ls", "-fprint", "-fprint0", "-fls", "-fprintf") and not exec_baca and not any(re.sub(r"[*?.\[\]/]", "", p) for p in pola):
        _tanya_tampung(f"`find {aksi[0]}` tanpa pola -name/-path nyata bekerja pada SEMUA yang cocok (termasuk berkas "
                       "aturan); pastikan targetnya.")


def cek_powershell_dikenal(c: str, tok: list[str]) -> None:
    """powershell/pwsh dipanggil dari shell (DAFTAR PUTIH SEMPIT, tahap 5): hanya `-Command`/`-c <kode>` (diperiksa
    inner_shell) atau `-File <berkas>` sebagai argumen PERTAMA. Opsi lain, `-Command -`, dan bentuk posisional
    DITANYA; -EncodedCommand (semua singkatan, sebelum -Command/-File) DITOLAK."""
    if not c.startswith(("pwsh", "powershell")):
        return
    arg = tok[1:]
    for a in arg:
        nama = "-" + a.lower().lstrip("-/")
        if nama in ("-c", "-command", "-f", "-file"):
            break
        if a.startswith(("-", "/")) and (nama in ("-e", "-ec") or
                                         (len(nama) >= 3 and "-encodedcommand".startswith(nama))):
            tolak("Perintah PowerShell terenkode (-EncodedCommand) dilarang (mengakali pagar).")
    if len(arg) > 1 and c in ("pwsh", "powershell"):  # `pwsh.cmd`: isinya tidak sampai ke inner_shell (review R10)
        if arg[0].lower() in ("-c", "-command") and not re.match(r"\s*(?:$|-\s*$|[$`<>]|\{\})", arg[1]):
            return
        if arg[0].lower() in ("-f", "-file") and _skrip_jelas(arg[1]):
            return
    _tanya_tampung(f"`{c}` hanya dikenali sebagai `{c} -Command <kode>` atau `{c} -File <berkas>` tanpa opsi lain.")


def _var_dipakai_tulis(n: str, teks: str) -> bool:
    """`$n` dipakai sebagai argumen perintah yang mengubah/menghapus berkas atau sebagai target pengalihan."""
    v = r"\$\{?" + re.escape(n) + r"\b"
    return bool(re.search(r"(?:^|[\s;&|(])(?:rm|rmdir|mv|cp|unlink|shred|truncate|chmod|chown|ln|install|tee|dd|git|"
                          r"sed|perl|ruby|touch|xargs|find)\b[^;\n|&]*" + v, teks) or
                re.search(r">\s*[\"']?" + v, teks))


def _pengikat_nilai(teks: str) -> list[tuple[int, str, str]]:
    """Nilai variabel dari `for X in ..`, `set -- ..` ($1, $2, ..), `read X <<< ..` (review keamanan R7 #3).
    Nilai literal dikembalikan sebagai penugasan tambahan (dicoba seperti `X=nilai`); nilai yang tidak bisa dibaca
    pasti (substitusi, `read` dari pipa, mapfile, printf -v, getopts) membuat perintah DITANYA bila variabelnya dipakai."""
    hasil: list[tuple[int, str, str]] = []
    tak_pasti: set[str] = set()
    literal = re.compile(r"[^\s;&|()<>$`'\"\\]+")
    posisi = ["@", "*", *map(str, range(1, 10))]
    for m in re.finditer(r"(?:^|[\s;&|(])(?:for|select)\s+([A-Za-z_]\w*)\s+in\s+([^;\n]*)", teks):
        nilai = m.group(2).split()
        if all(literal.fullmatch(v.strip("'\"")) for v in nilai):
            hasil += [(m.start(), m.group(1), v.strip("'\"")) for v in nilai]
        else:
            tak_pasti.add(m.group(1))
    # `for x; do`, `for x do` (dan select) mengulang "$@" (review R8)
    for m in re.finditer(r"(?:^|[\s;&|(])(?:for|select)\s+([A-Za-z_]\w*)\s*(?:;|\n|do\b)", teks):
        tak_pasti.add(m.group(1))
    # `set` dengan atau tanpa `--`: kata bukan-opsi pertama memulai parameter posisi (review R8)
    for m in re.finditer(r"(?:^|[\s;&|('\"])set\s+([^;&|\n)]*)", teks):
        kata, j, nilai = m.group(1).split(), 0, None
        while j < len(kata):
            k = kata[j]
            if k == "--":
                nilai = kata[j + 1:]
                break
            if k[:1] in "-+" and len(k) > 1:
                j += 2 if k[1:] in ("o",) or (k[-1] == "o" and len(k) > 2) else 1
                continue
            nilai = kata[j:]
            break
        if nilai is None:
            continue
        if all(literal.fullmatch(v.strip("'\"")) for v in nilai):
            hasil += [(m.start(), str(k), v.strip("'\"")) for k, v in enumerate(nilai, 1)]
            hasil += [(m.start(), "@", " ".join(v.strip("'\"") for v in nilai)),
                      (m.start(), "*", " ".join(v.strip("'\"") for v in nilai))]
            # `"$@"` mengembang per kata: tiap kata juga dicoba sebagai nilai (review R8)
            hasil += [(m.start(), n, v.strip("'\"")) for v in nilai for n in ("@", "*")]
        else:
            tak_pasti.update(posisi)
    if re.search(r"(?:^|[\s;&|(])shift\b", teks):  # nilai posisi bergeser
        tak_pasti.update(posisi)
    for m in re.finditer(r"(?:^|[\s;&|(])([A-Za-z_]\w*)(?:\+=|=\$'[^']*\\)", teks):  # `x+=..`, `x=$'\x41..'`
        tak_pasti.add(m.group(1))
    for m in re.finditer(r"(?:^|[\s;&|(])(?:for|select)\s+([A-Za-z_]\w*)\s+in\s+([^;\n]*)", teks):
        # nilai glob (`for x in *`) mengembang saat jalan: semua berkas, termasuk berkas aturan (review R8)
        if any(re.search(r"[*?\[]", v) and not re.match(r"['\"]", v) for v in m.group(2).split()) and \
                _var_dipakai_tulis(m.group(1), teks):
            tak_pasti.add(m.group(1))
    for m in re.finditer(r"(?:^|[\s;&|(])read\b([^;&|\n]*)", teks):
        kata = m.group(1).replace("<<<", " <<< ").split()
        nama, isi, j = [], None, 0
        while j < len(kata):
            k = kata[j]
            if k == "<<<":
                isi = kata[j + 1].strip("'\"") if j + 1 < len(kata) else ""
                break
            if k.startswith("-"):
                if k[-1] == "a" and j + 1 < len(kata):  # -a NAMA: larik
                    nama.append(kata[j + 1])
                j += 2 if k[-1] in "adinNpt" else 1  # opsi bernilai: -a NAMA, -d DELIM, -p PROMPT, -t N, -n N
                continue
            if re.fullmatch(r"[A-Za-z_]\w*", k):
                nama.append(k)
            j += 1
        if len(nama) == 1 and isi is not None and literal.fullmatch(isi) and "-a" not in kata:
            hasil.append((m.start(), nama[0], isi))
        else:
            tak_pasti.update(nama or ["REPLY"])
    for m in re.finditer(r"(?:^|[\s;&|(])(mapfile|readarray|getopts)\b([^;&|\n)]*)", teks):
        kata = [k for k in m.group(2).split() if not k.startswith("<")]
        bukan_opsi, j = [], 0
        while j < len(kata):
            if kata[j].startswith("-") and m.group(1) != "getopts":
                j += 2 if kata[j][-1] in "dnOscu" else 1  # -d DELIM, -n N, -O AWAL, -s N, -C/-c, -u FD
                continue
            bukan_opsi.append(kata[j])
            j += 1
        if m.group(1) == "getopts":
            tak_pasti.update(bukan_opsi[1:2] or ["OPTARG"])
            tak_pasti.add("OPTARG")
        else:
            tak_pasti.update([n for n in bukan_opsi[:1] if re.fullmatch(r"[A-Za-z_]\w*", n)] or ["MAPFILE"])
    for m in re.finditer(r"printf\s+-v\s*([A-Za-z_]\w*)", teks):
        tak_pasti.add(m.group(1))
    for m in re.finditer(r"(?:^|[\s;&|(])([A-Za-z_]\w*)=\(([^)]*)\)", teks):  # larik `a=(x y)`
        nilai = m.group(2).split()
        if nilai and all(literal.fullmatch(v.strip("'\"")) for v in nilai):
            hasil += [(m.start(), m.group(1), v.strip("'\"")) for v in nilai]
        else:
            tak_pasti.add(m.group(1))
    for n in tak_pasti:
        pola = r"\$(?:\{" + re.escape(n) + r"[}:#%/^,@\[]|" + re.escape(n) + (r"(?!\w))" if n[0].isalpha() or n[0] == "_"
                                                                               else r")")
        if re.search(pola, teks):
            _tanya_tampung(f"Nilai `${n}` berasal dari for/read/set --/mapfile yang tidak bisa dibaca pasti oleh pagar, "
                           "lalu dipakai di perintah; tulis nilainya langsung (review keamanan R7).")
            break
    return hasil


def periksa_payload(data: dict, cmd: str, cwd: str) -> int:
    # Periksa dua bentuk: (1) sambungan baris digabung seperti shell, (2) apa adanya (baris baru = pemisah).
    # Keputusan digabung; tolak menang. Bentuk kedua menangkap backtick-baris-baru yang di bash bukan sambungan.
    # Bentuk ketiga (review 6, B1): `#` TIDAK dianggap komentar dan `\`+LF tetap pemisah, supaya `#` yang di shell
    # bukan komentar (`x\ #`, di dalam backtick/$'...', cmd.exe) tidak menyembunyikan perintah sesudahnya.
    # Setiap normalisasi MENAMBAH varian, tidak mengganti teks asli (review 7, RENDAH-3).
    tanpa_heredoc = buang_heredoc(cmd)
    if ALAT["nama"] != "PowerShell" and kutip_terbuka(tanpa_heredoc):
        KUMPULAN.append(Keputusan("ask", "Pagar membaca kutip/`$(`/`${`/backtick yang tidak tertutup (atau batas heredoc "
                                         "yang tidak dikenal), jadi perintah sesudahnya tidak bisa diperiksa pasti. Rapikan "
                                         "kutipnya atau pecah perintahnya (review keamanan R4)."))
    if ALAT["nama"] != "PowerShell":
        cek_heredoc_dikenal(cmd)  # gagal-tertutup bawaan (arah A): hanya bentuk heredoc baku yang tidak ditanya
        cek_herestring_dikenal(tanpa_heredoc)
        cek_struktur_mentah(tanpa_heredoc)
    cek_env_pemuat(tanpa_heredoc)
    if ALAT["nama"] == "PowerShell" or re.search(r"\b(pwsh|powershell)\b", tanpa_heredoc, re.I):
        cek_powershell_tak_langsung(tanpa_heredoc)
    varians =[(gabung_sambungan(tanpa_heredoc), True), (cmd, True), (cmd, False)]
    if re.search(r"\$\{?IFS", cmd):
        # Setiap bentuk IFS juga dibaca sebagai PEMISAH (bacaan kedua; tolak menang): `${IFS@L}`, `${IFS:+$IFS}`
        # (review R3 K4). Bacaan pertama (_IFS_PEMISAH) membaca bentuk lain sebagai teks.
        varians.append((re.sub(r"\$\{IFS(?:[^{}]|\{[^{}]*\})*\}|\$IFS\b", " ", tanpa_heredoc), True))
    if ALAT["nama"] != "PowerShell":
        # Penugasan literal sederhana di perintah yang sama dibaca sebagai nilainya (`t=AGENTS.md; rm $t`,
        # `c=push; git $c origin main`; review keamanan R4 T5). Bacaan tambahan; tolak menang.
        # nilai berkutip `x="AGENTS.md"`, `x='--force'` juga dibaca (review keamanan R8 TINGGI-7)
        penugasan = [(m.start(), m.group(1), next(g for g in m.groups()[1:] if g is not None)) for m in re.finditer(
            r"(?:^|[\s;&|('\"])([A-Za-z_]\w*)=(?:([^\s;&|()<>$`'\"\\]+)|\"([^\"$`\\]*)\"|'([^']*)'|\$'([^'\\]*)')"
            r"(?=[\s;&|)'\"]|$)",  # batas kutip: penugasan di awal `bash -c 'x=..; ..'` (review R9)
            tanpa_heredoc)]
        penugasan += _pengikat_nilai(tanpa_heredoc)
        if penugasan:
            nama_var = sorted({n for _, n, _ in penugasan})
            pola_var = r"\$(?:\{(" + "|".join(map(re.escape, nama_var)) + r")\}|(" + \
                "|".join(map(re.escape, nama_var)) + r")(?!\w))"
            # bentuk operator `${x:1}`, `${x#..}`, `${x[0]}`, `${!x}` pada variabel bernilai tidak dibaca (review R8)
            operator = r"\$\{(?:!|#?(?:" + "|".join(map(re.escape, nama_var)) + r")[^}\w])"
            if re.search(operator, tanpa_heredoc):
                _tanya_tampung("Variabel bernilai dipakai lewat bentuk operator (`${x:..}`, `${x#..}`, `${x[..]}`, "
                               "`${!x}`); pagar tidak membaca hasilnya. Tulis nilainya langsung (review R8).")

            def _nilai_terakhir(m):
                # nilai penugasan TERAKHIR sebelum posisi pemakaian (`t=A; rm $t; t=B` = `rm A`; review R5 RENDAH)
                nama = m.group(1) or m.group(2)
                sebelum = [v for pos, n, v in penugasan if n == nama and pos < m.start()]
                return sebelum[-1] if sebelum else m.group(0)
            ganti = re.sub(pola_var, _nilai_terakhir, tanpa_heredoc)
            if ganti != tanpa_heredoc:
                varians.append((ganti, True))
            # Setiap nilai literal juga dicoba (review R6: `x=A; x=ok rm $x` mengembang SEBELUM penugasan awalan,
            # `echo x=ok` bukan penugasan). Varian ke-i memakai nilai ke-i tiap nama; tolak menang.
            nilai = {n: [v for _, m, v in penugasan if m == n] for n in nama_var}
            dipakai = {m.group(1) or m.group(2) for m in re.finditer(pola_var, tanpa_heredoc)}
            if any(len(nilai[n]) > 6 for n in dipakai):
                _tanya_tampung("Satu variabel diberi lebih dari 6 nilai di perintah ini; pagar tidak mencoba semuanya "
                               "(review R7).")
            for i in [*range(min(6, max(len(v) for v in nilai.values()))), -1]:  # -1: nilai terakhir tiap nama
                g = re.sub(pola_var, lambda m: nilai[m.group(1) or m.group(2)][
                    min(i, len(nilai[m.group(1) or m.group(2)]) - 1)], tanpa_heredoc)
                if g != tanpa_heredoc and (g, True) not in varians:
                    varians.append((g, True))
    if "<#" in cmd:
        tanpa_blok = re.sub(r"<#.*?#>", " ", cmd, flags=re.S)  # komentar blok PowerShell (review 6, B10)
        varians += [(tanpa_blok, True), (tanpa_blok, False)]
    for varian, komentar in varians:
        CWD_STATUS["tidak_pasti"] = False
        CWD_KANDIDAT[:] = kandidat_cwd(varian, cwd)
        DR.DASAR_NAMA_PENDEK[:] = CWD_KANDIDAT  # nama pendek 8.3 diselesaikan terhadap folder kandidat (1.5.0 A)
        MODE_PECAH["komentar"] = komentar
        simpan = dict(STATUS)
        periksa_semua(varian, cwd)
        STATUS.clear(); STATUS.update(simpan)
    MODE_PECAH["komentar"] = True
    return keluar(jalankan_pagar_proyek(data, KUMPULAN))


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
