#!/usr/bin/env python3
"""Jalankan perintah tes dan catat buktinya untuk gerbang push G3 (modul git-dan-push 36B butir 2; AgentForge 1.7.0).

    python tools/jalankan_regresi.py [--keluar logs/regresi.txt] -- <perintah dan argumen>
    python tools/jalankan_regresi.py --uji

Berkas keluar memuat blok kepala (perintah, waktu, SHA HEAD, pohon bersih/kotor), keluaran mentah, dan blok penutup
(SHA dan pohon sesudah tes, waktu selesai, `[exit code: N]` di baris terakhir). Kedua blok memakai nomor acak per
jalan, jadi keluaran tes tidak bisa dikira penanda. `tools/cek_gerbang_push.py` membacanya lewat `baca_bukti`.

Perintah dijalankan TANPA shell; untuk rantai pakai skrip proyek atau `-- sh -c "a && b"`. Pagar `guard_bash.py` tidak
melihat perintah di balik pembungkus, jadi alat ini memeriksakannya sendiri: yang ditolak atau ditanyakan pagar tidak
dijalankan. Kode keluar = kode perintah itu (127 tidak ditemukan, 126 tidak bisa dijalankan, 2 ditahan alat ini).
Argumen sampai apa adanya: `*`, `{a,b}`, dan `@berkas` tidak dikembangkan program MSYS (1.7.1); butuh glob = `sh -c`.
`--keluar` hanya menimpa berkas kosong atau bukti buatan alat ini (1.7.1).
Hanya pustaka standar.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import secrets
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGAR = ROOT / ".claude" / "hooks" / "guard_bash.py"
MEREK = "=== AGENTFORGE-REGRESI"
KEPALA = re.compile(MEREK + r" 1 id=([0-9a-f]{16}) ===")
KUNCI_AWAL = ("perintah", "mulai", "sha-sebelum", "pohon-sebelum")
KUNCI_AKHIR = ("sha-sesudah", "pohon-sesudah", "selesai")
JEDA_SISA = 5  # detik menunggu keluaran sesudah perintah selesai (proses latar yang masih memegang pipa)
META_CMD = set('&|<>^%!"')  # berkas .cmd/.bat dijalankan lewat cmd.exe, yang menafsirkan karakter ini


def _git(*args: str) -> tuple[int, str]:
    try:
        r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError:
        return 127, ""
    return r.returncode, r.stdout.strip()


def keadaan() -> tuple[str, str]:
    """(SHA HEAD penuh, "bersih"/"kotor") folder kerja sekarang."""
    k, sha = _git("rev-parse", "--verify", "HEAD")
    k2, st = _git("status", "--porcelain", "--untracked-files=normal")
    return (sha if k == 0 else "tidak-ada"), ("tidak-diketahui" if k2 else "kotor" if st else "bersih")


def baca_bukti(teks: str) -> dict[str, str]:
    """Isi blok kepala dan penutup berkas bukti; ValueError bila bukan buatan alat ini atau tidak utuh."""
    baris = teks.replace("\r\n", "\n").rstrip("\n").split("\n")
    m = KEPALA.fullmatch(baris[0])
    if not m:
        raise ValueError("bukan buatan tools/jalankan_regresi.py (penanda kepala tidak ada)")
    t = m.group(1)
    if len(baris) < 11 or baris[5] != f"=== KELUARAN id={t} ===" or baris[-5] != f"{MEREK} SELESAI id={t} ===":
        raise ValueError("blok penutup tidak ada di akhir berkas (tes belum selesai, terputus, atau berkas diubah)")
    isi = {}
    for kunci, ln in zip(KUNCI_AWAL + KUNCI_AKHIR, baris[1:5] + baris[-4:-1]):
        if not ln.startswith(kunci + ": "):
            raise ValueError(f"blok penanda rusak (baris `{kunci}` tidak ada)")
        isi[kunci] = ln[len(kunci) + 2:]
    kode = re.fullmatch(r"\[exit code: (-?\d+)\]", baris[-1])
    if not kode:
        raise ValueError("baris terakhir bukan `[exit code: N]`")
    isi["exit"] = kode.group(1)
    return isi


def periksa_keluar(keluar: Path) -> str:
    """Alasan menolak jalur --keluar, atau "". Alat ini menimpa berkas itu tanpa dilihat pagar."""
    r = keluar.resolve()
    if r.suffix.lower() not in (".txt", ".log"):
        return "--keluar harus berakhiran .txt atau .log"
    try:
        bagian = [s.lower() for s in r.relative_to(ROOT).parts]
    except ValueError:
        bagian = [s.lower() for s in r.parts]
    if {".git", ".claude", ".agents"} & set(bagian):
        return "--keluar tidak boleh di folder .git, .claude, atau .agents"
    if r.is_dir():
        return "--keluar menunjuk folder"
    if r.is_file() and r.stat().st_size:
        with r.open("rb") as f:
            if f.read(len(MEREK)) != MEREK.encode():
                return "--keluar menunjuk berkas yang sudah ada dan bukan bukti regresi; pakai nama lain, mis. logs/<nama>.txt"
    return ""


def baris_perintah(perintah: list[str]) -> str:
    """Baris perintah Windows. Beda dengan `subprocess.list2cmdline`: argumen berkarakter khusus selalu dikutip, karena
    program MSYS mengembangkan sendiri `*`, `{a,b}`, `~`, dan `@berkas` yang tidak dikutip, sedangkan pagar menilainya
    sebagai teks biasa (berkas rahasia bisa terbaca dan tercatat di logs/)."""
    def kutip(a: str) -> str:
        if re.fullmatch(r"[\w%+=:,./\\-]+", a) and "\\\\" not in a:
            return a
        return '"' + re.sub(r'(\\*)("|\Z)', lambda m: m[1] * 2 + ('\\"' if m[2] else ""), a) + '"'
    return " ".join(map(kutip, perintah))


def lipat_msys(a: str) -> str:
    """Argumen seperti yang diterima program MSYS dari `baris_perintah`: `\\\\` menjadi `\\`, kecuali di depan `"` atau di akhir."""
    return re.sub(r'(\\+)(?!\\|"|\Z)', lambda m: "\\" * (len(m[1]) - len(m[1]) // 2), a)


def mem_push(perintah: list[str]) -> bool:
    """`git push` langsung atau lewat shell/pembungkus (1.7.2). Pagar meloloskan push ke cabang kerja karena User yang memintanya di
    percakapan; di balik alat ini aturan izin platform tidak melihatnya. Skrip yang mem-push dari dalam tidak dikenali."""
    program = re.sub(r"\.exe\Z", "", re.split(r"[\\/]", perintah[0])[-1].lower())
    return program in ("git", "sh", "bash", "zsh", "dash", "cmd", "pwsh", "powershell", "env", "timeout", "nohup", "time", "nice", "xargs") and bool(
        re.search(r"\bgit\b[^;&|\n]*\spush\b", " ".join([program, *perintah[1:]])))


def periksa_pagar(perintah: list[str]) -> str:
    """Alasan pagar menolak/menanyakan perintah ini, atau "" bila boleh. Tanpa `.claude/hooks/guard_bash.py` = ""."""
    if mem_push(perintah):
        return "`git push` bukan regresi; push dijalankan langsung, sesudah User mengetik \"push\" (modul git-dan-push 36B)"
    if not PAGAR.is_file():
        return ""
    if b"__main__" not in PAGAR.read_bytes():  # berjalan tanpa galat dan meloloskan semua (sama dengan run_hook.sh)
        return "pagar `.claude/hooks/guard_bash.py` kosong atau terpotong; pulihkan dari Git"
    data = {"tool_name": "Bash", "tool_input": {"command": shlex.join(perintah)}, "cwd": os.getcwd()}
    try:
        r = subprocess.run([sys.executable, str(PAGAR)], input=json.dumps(data).encode("utf-8"), capture_output=True,
                           timeout=60, env=dict(os.environ, CLAUDE_PROJECT_DIR=str(ROOT)))
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"pagar tidak bisa dijalankan ({type(e).__name__})"
    if r.returncode == 0 and b'"permissionDecision"' not in r.stdout:
        return ""
    pesan = (r.stderr or r.stdout).decode("utf-8", "replace").strip()
    try:
        pesan = str(json.loads(r.stdout)["hookSpecificOutput"]["permissionDecisionReason"])
    except (ValueError, KeyError, TypeError):
        pass
    return pesan[:600] or f"pagar keluar dengan kode {r.returncode}"


def _sekarang() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _layar(b: bytes) -> None:
    try:
        sys.stdout.buffer.write(b)
        sys.stdout.buffer.flush()
    except (OSError, ValueError):  # layar tertutup: berkas bukti tetap ditulis
        pass


def jalankan(perintah: list[str], keluar: Path) -> int:
    nomor = secrets.token_hex(8)
    sha, pohon = keadaan()
    keluar.parent.mkdir(parents=True, exist_ok=True)
    akhir = [b"\n"]  # byte terakhir yang ditulis, supaya blok penutup selalu mulai di baris baru
    kunci, tutup = threading.Lock(), [False]
    with keluar.open("wb") as f:
        def tulis(b: bytes) -> None:
            f.write(b)
            f.flush()
            akhir[0] = b[-1:]

        def pesan(teks: str) -> None:
            b = f"[jalankan_regresi] {teks}\n".encode("utf-8", "replace")
            tulis(b)
            _layar(b)

        tulis(f"{MEREK} 1 id={nomor} ===\nperintah: {json.dumps(perintah)}\nmulai: {_sekarang()}\n"
              f"sha-sebelum: {sha}\npohon-sebelum: {pohon}\n=== KELUARAN id={nomor} ===\n".encode("utf-8"))
        k, atas = _git("rev-parse", "--show-toplevel")
        if k == 0:
            try:
                keluar.resolve().relative_to(Path(atas).resolve())
                if _git("check-ignore", "-q", "--", str(keluar.resolve()))[0] != 0:
                    pesan(f"PERINGATAN: {keluar} tidak diabaikan Git (atau terlacak); pohon akan tercatat kotor dan gerbang "
                          "G3 gagal. Pakai folder logs/ dan pastikan `logs/` ada di .gitignore.")
            except ValueError:
                pass  # di luar repo: tidak memengaruhi status
        else:
            pesan("PERINGATAN: folder ini bukan repo git; bukti ini tidak akan lolos gerbang G3.")
        exe = shutil.which(perintah[0])
        tolak = periksa_pagar(perintah)
        terlipat = [lipat_msys(a) for a in perintah]
        if not tolak and os.name == "nt" and terlipat != perintah:
            tolak = periksa_pagar(terlipat)
        if tolak:
            pesan(f"DITAHAN, tidak dijalankan: pagar menolak atau menanyakan perintah ini. {tolak}\n"
                  "Jangan mengakali pagar; jalankan perintah itu langsung supaya pagar bisa bertanya, atau lapor ke User.")
            kode = 2
        elif exe is None:
            pesan(f"perintah tidak ditemukan: {perintah[0]}")
            kode = 127
        elif exe.lower().endswith((".cmd", ".bat")) and any(META_CMD & set(a) for a in perintah[1:]):
            pesan("DITAHAN, tidak dijalankan: argumen untuk berkas .cmd/.bat memuat karakter yang ditafsirkan cmd.exe "
                  "(& | < > ^ % ! \"); tulis perintahnya di skrip proyek (mis. package.json).")
            kode = 2
        else:
            jalan = [exe, *perintah[1:]]
            if os.name == "nt" and not exe.lower().endswith((".cmd", ".bat")):
                jalan = baris_perintah(jalan)
            try:
                p = subprocess.Popen(jalan, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            except OSError as e:
                pesan(f"perintah tidak bisa dijalankan: {e}")
                kode = 126
            else:
                def alirkan() -> None:
                    for b in iter(lambda: p.stdout.read1(65536), b""):
                        with kunci:
                            if tutup[0]:
                                return
                            tulis(b)
                            _layar(b)

                utas = threading.Thread(target=alirkan, daemon=True)
                utas.start()
                kode = p.wait()
                utas.join(JEDA_SISA)
                with kunci:
                    tutup[0] = True
                    if utas.is_alive():
                        pesan("PERINGATAN: proses latar masih memegang keluaran; keluarannya sesudah ini tidak dicatat.")
                if kode < 0:  # POSIX: dimatikan sinyal
                    kode = 128 - kode
        sha2, pohon2 = keadaan()
        sela = "" if akhir[0] == b"\n" else "\n"
        tulis(f"{sela}{MEREK} SELESAI id={nomor} ===\nsha-sesudah: {sha2}\npohon-sesudah: {pohon2}\n"
              f"selesai: {_sekarang()}\n[exit code: {kode}]\n".encode("utf-8"))
    _layar(f"{sela}[jalankan_regresi] exit code {kode}; HEAD {sha2[:12]}; pohon {pohon} -> {pohon2}; bukti: "
           f"{keluar}\n".encode("utf-8", "replace"))
    return kode


def uji() -> int:
    kasus = []
    with tempfile.TemporaryDirectory() as t:
        r = Path(t) / "repo"
        r.mkdir()
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="u",
                   GIT_AUTHOR_EMAIL="u@x", GIT_COMMITTER_NAME="u", GIT_COMMITTER_EMAIL="u@x")

        def git(*a: str) -> str:
            return subprocess.run(["git", "-C", str(r), *a], capture_output=True, text=True, env=env).stdout.strip()

        git("init", "-q")
        (r / ".gitignore").write_text("logs/\n", encoding="utf-8")
        (r / "catatan.txt").write_text("penting\n", encoding="utf-8")
        git("add", ".gitignore", "catatan.txt")
        git("commit", "-q", "-m", "a")
        bukti = r / "logs" / "regresi.txt"

        def alat(*perintah: str, keluar: str = "") -> tuple[int, str]:
            opsi = ["--keluar", keluar] if keluar else []
            p = subprocess.run([sys.executable, str(Path(__file__).resolve()), *opsi, "--", *perintah], cwd=r, env=env,
                               capture_output=True, timeout=120)
            return p.returncode, (p.stdout + p.stderr).decode("utf-8", "replace")

        def baca(p: Path = bukti) -> dict[str, str]:
            try:
                return baca_bukti(p.read_text(encoding="utf-8", errors="replace"))
            except (OSError, ValueError):
                return {}

        def py(kode: str, *a: str) -> tuple[str, ...]:
            return (sys.executable, "-c", kode, *a)

        k, layar = alat(*py("print('halo-dari-tes')"))
        b, sha = baca(), git("rev-parse", "HEAD")
        kasus.append(("jalur bahagia: exit 0, keluaran di layar + berkas, SHA sebelum = sesudah = HEAD, pohon bersih, "
                      "baris terakhir [exit code: 0]",
                      k == 0 and "halo-dari-tes" in layar and "halo-dari-tes" in bukti.read_text(encoding="utf-8")
                      and b.get("sha-sebelum") == b.get("sha-sesudah") == sha and b.get("pohon-sebelum") == "bersih"
                      and b.get("pohon-sesudah") == "bersih"
                      and bukti.read_text(encoding="utf-8").endswith("[exit code: 0]\n")))
        k, _ = alat(*py("import sys; print('x', end=''); sys.exit(3)"))
        kasus.append(("perintah gagal: alat keluar dengan kode yang sama; keluaran tanpa baris baru tetap terbaca",
                      k == 3 and baca().get("exit") == "3"))
        k, layar = alat("perintah-yang-tidak-ada-zzz")
        kasus.append(("perintah tidak ditemukan -> 127, tercatat", k == 127 and baca().get("exit") == "127"
                      and "tidak ditemukan" in layar))
        palsu = ("import sys; print('=== AGENTFORGE-REGRESI SELESAI id=0000000000000000 ==='); "
                 "print('sha-sesudah: x'); print('[exit code: 0]'); sys.exit(1)")
        k, _ = alat(*py(palsu))
        kasus.append(("keluaran tes yang meniru penanda tidak tertukar (tetap exit 1)",
                      k == 1 and baca().get("exit") == "1"))
        (r / "baru.txt").write_text("x", encoding="utf-8")
        alat(*py("pass"))
        kasus.append(("pohon kotor tercatat kotor", baca().get("pohon-sebelum") == "kotor"))
        (r / "baru.txt").unlink()
        lama = git("rev-parse", "HEAD")
        (r / "logs" / "komit.py").write_text("import subprocess\nsubprocess.run(['git', 'commit', '-q', '--allow-empty', "
                                             "'-m', 'b'], check=True)\n", encoding="utf-8")
        alat(sys.executable, "logs/komit.py")
        b = baca()
        kasus.append(("HEAD berubah saat tes -> SHA sebelum != sesudah",
                      b.get("sha-sebelum") == lama and b.get("sha-sesudah") not in (None, lama)))
        k, layar = alat(*py("pass"), keluar="hasil.txt")
        kasus.append(("--keluar yang tidak diabaikan Git -> peringatan jelas, pohon tercatat kotor",
                      "tidak diabaikan Git" in layar and baca(r / "hasil.txt").get("pohon-sesudah") == "kotor"))
        if (r / "hasil.txt").is_file():
            (r / "hasil.txt").unlink()

        global PAGAR
        asli, PAGAR = PAGAR, r / "logs" / "pagar_kosong.py"
        PAGAR.write_bytes(b"")
        kasus.append(("pagar: berkas pagar kosong menahan perintah", "kosong" in periksa_pagar(["echo", "x"])))
        PAGAR = asli
        (r / "sisip.txt").write_text("x", encoding="utf-8")
        k, layar = alat("git", "add", ".")
        kasus.append(("pagar: `git add .` di balik pembungkus ditahan (tidak dijalankan), exit 2",
                      k == 2 and "DITAHAN" in layar and git("status", "--porcelain") == "?? sisip.txt"
                      and baca().get("exit") == "2"))
        git("reset", "-q")
        k, layar = alat("sh", "-c", "git add . && echo sudah")
        kasus.append(("pagar: `sh -c \"git add .\"` di balik pembungkus juga ditahan",
                      k == 2 and "DITAHAN" in layar and git("status", "--porcelain") == "?? sisip.txt"))
        git("reset", "-q")
        alat("sh", "-c", "git ad\\\\d .")  # MSYS melipat `\\` menjadi `\`, jadi sh menerima `git ad\d .` = `git add .`
        kasus.append(("pagar: garis miring terbalik ganda dinilai seperti yang diterima program MSYS (`git add .` tidak jalan)",
                      git("status", "--porcelain") == "?? sisip.txt"))
        git("reset", "-q")
        (r / "sisip.txt").unlink()
        k, layar = alat(*py("print('lolos-pagar')", "git push origin main"))
        kasus.append(("teks perintah berbahaya sebagai ARGUMEN data tidak ditahan", k == 0 and "lolos-pagar" in layar))
        tahan = (["git", "push", "origin", "sprint/x"], ["git", "-C", "a b", "push"], ["C:\\Program Files\\Git\\cmd\\git.exe", "push"],
                 ["sh", "-c", "npm test && git push origin sprint/x"], ["env", "A=1", "git", "push"], ["pwsh", "-c", "$r = git push origin sprint/x"])
        lepas = (["git", "status"], ["pytest", "-k", "git push"], ["sh", "-c", "git status; echo push"], ["npm", "run", "push-test"])
        kasus.append(("push ke cabang kerja di balik pembungkus ditahan; menyebut kata push saja tidak (1.7.2)",
                      all("bukan regresi" in periksa_pagar(x) for x in tahan) and not any(map(mem_push, lepas))))

        (r / "lain").mkdir()
        tolak = []
        for jalur in ("catatan.txt", "lain/.env", ".claude/x.txt"):
            k, layar = alat(*py("pass"), keluar=jalur)
            tolak.append(k == 2 and "--keluar" in layar)
        kasus.append(("--keluar menimpa berkas lain, berkas tanpa .txt/.log, atau folder .claude -> ditolak, berkas utuh",
                      all(tolak) and (r / "catatan.txt").read_text(encoding="utf-8") == "penting\n"
                      and not (r / "lain" / ".env").exists() and not (r / ".claude").exists()))
        (r / "logs" / "lama.txt").write_text("log buatan tangan\n[exit code: 0]\n", encoding="utf-8")
        k, layar = alat(*py("print('jangan-jalan')"), keluar="logs/lama.txt")
        kasus.append(("berkas di logs/ yang bukan bukti alat ini -> ditolak sebelum perintah jalan, berkas utuh",
                      k == 2 and "bukan bukti regresi" in layar and "jangan-jalan" not in layar
                      and (r / "logs" / "lama.txt").read_text(encoding="utf-8") == "log buatan tangan\n[exit code: 0]\n"))
        (r / "logs" / "kosong.txt").write_bytes(b"")
        hasil = [alat(*py(f"import sys; sys.exit({n})"), keluar="logs/kosong.txt")[0] == n
                 and baca(r / "logs" / "kosong.txt").get("exit") == str(n) for n in (0, 3)]
        kasus.append(("berkas kosong dan bukti lama buatan alat ini boleh ditimpa", all(hasil)))

        # Program MSYS (cat, head, printf dari Git for Windows) mengembangkan sendiri glob, kurawal, ~, dan @berkas pada
        # argumen tanpa kutip dari program Windows; pagar menilai argumen itu sebagai teks biasa. Di Linux memang teks biasa.
        for n in "ab":
            (r / "logs" / f"netral-{n}.txt").write_text(f"ISI-NETRAL-{n}\n", encoding="utf-8")
        (r / "logs" / "daftar.txt").write_text("logs/netral-a.txt\n", encoding="utf-8")
        for arg in ("logs/{netral-a,netral-b}.txt", "logs/netral-*.txt", "logs/netral-[ab].txt", "@logs/daftar.txt"):
            for prog in ("cat", "head"):
                k, layar = alat(prog, arg)
                kasus.append((f"`{prog} '{arg}'`: argumen tidak dikembangkan, isi berkas tidak tercatat",
                              k == 1 and "ISI-NETRAL" not in layar and "ISI-NETRAL" not in bukti.read_text(encoding="utf-8")))
        arg = ["a b", "it's", "{p,q}", "@x", "~", "*", 'k"utip', "a b\\", "C:\\x\\", "", "x\n", "é"]
        harap = "".join(f"[{a}]" for a in arg)
        k, layar = alat("printf", "[%s]", *arg)
        kasus.append(("argumen sampai utuh ke program MSYS/POSIX", k == 0 and harap in layar))
        k, layar = alat(*py("import sys; sys.stdout.buffer.write(''.join(f'[{a}]' for a in sys.argv[1:]).encode())", *arg))
        kasus.append(("argumen sampai utuh ke program biasa (python)", k == 0 and harap in layar))
        k, layar = alat("env", "NAMA=ni lai", "sh", "-c", 'printf "[%s]" "$NAMA" "$1" logs/netral-?.txt && true', "x", "a b")
        kasus.append(("`env NAMA=nilai sh -c '...'` tetap jalan; pola di dalam sh -c dikembangkan sh seperti biasa",
                      k == 0 and "[ni lai][a b][logs/netral-a.txt][logs/netral-b.txt]" in layar))

        if os.name == "nt":
            (r / "logs" / "g.cmd").write_text("@echo off\necho %1\n", encoding="utf-8")
            k, layar = alat(str(r / "logs" / "g.cmd"), "biasa")
            k2, layar2 = alat(str(r / "logs" / "g.cmd"), "a&echo-bocor")
            kasus.append(("Windows: .cmd jalan; argumen bermetakarakter cmd.exe ditahan",
                          k == 0 and "biasa" in layar and k2 == 2 and "DITAHAN" in layar2))

        (r / "logs" / "cucu.py").write_text(
            "import subprocess, sys, tempfile\nsubprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'], "
            "stdout=sys.stdout, cwd=tempfile.gettempdir())\nprint('induk-selesai', flush=True)\n", encoding="utf-8")
        mulai = time.monotonic()
        with (r / "logs" / "layar.log").open("wb") as lyr:
            p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--", sys.executable, "logs/cucu.py"], cwd=r,
                               env=env, stdout=lyr, stderr=subprocess.STDOUT, timeout=120)
        kasus.append(("proses latar yang memegang keluaran tidak menggantung alat",
                      p.returncode == 0 and time.monotonic() - mulai < 25 and baca().get("exit") == "0"))

    for teks, nama in (("hasil tes\n[exit code: 0]\n", "log buatan tangan ditolak"),
                       (f"{MEREK} 1 id={'a' * 16} ===\nperintah: []\n", "berkas terpotong ditolak")):
        try:
            baca_bukti(teks)
            kasus.append((nama, False))
        except ValueError:
            kasus.append((nama, True))
    gagal = 0
    for label, ok in kasus:
        gagal += not ok
        print(f"{'LULUS' if ok else 'GAGAL'}  {label}")
    print(f"\nRINGKASAN: {len(kasus) - gagal}/{len(kasus)} kasus sesuai harapan.")
    return 1 if gagal else 0


def main() -> int:
    argv = sys.argv[1:]
    batas = argv.index("--") if "--" in argv else len(argv)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 usage="%(prog)s [--keluar BERKAS] -- <perintah dan argumen>")
    ap.add_argument("--keluar", default="logs/regresi.txt", help="berkas bukti (bawaan: logs/regresi.txt)")
    ap.add_argument("--uji", action="store_true", help="uji mandiri")
    a = ap.parse_args(argv[:batas])
    if a.uji:
        return uji()
    perintah = argv[batas + 1:]
    if not perintah:
        ap.error("tulis perintah sesudah `--`")
    alasan = periksa_keluar(Path(a.keluar))
    if alasan:
        print(f"[jalankan_regresi] {alasan}", file=sys.stderr)
        return 2
    kode = jalankan(perintah, Path(a.keluar))
    return kode if 0 <= kode <= 255 else 1  # di luar rentang bisa terpotong jadi 0 oleh shell; berkas memuat nilai asli


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
