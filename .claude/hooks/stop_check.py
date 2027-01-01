#!/usr/bin/env python3
"""Hook Stop - cek cepat proyek WAJIB hijau sebelum agent boleh mengakhiri giliran (sejak DevAgentCore 1.8).

Sumber pola: dokumentasi resmi Claude Code "Give Claude a check to run / Enforce the check with a Stop hook".
Aturan yang ditegakkan: AGENTS.md 23 (Evidence over claims) dan 23B (exit code dibaca, bukan ditebak).

Cara kerja:
- Membaca daftar perintah dari `tools/perintah-cek` (satu perintah per baris; baris diawali # diabaikan).
  Contoh isi:  pnpm tsc --noEmit      atau      python -m pytest -q tests/unit
- Berkas TIDAK ADA atau kosong -> hook diam (exit 0). Kit tidak memaksakan perintah tertentu; proyek mengisi
  berkas ini saat Sprint 1 (modul siklus-hidup-proyek.md 50 C.1). Mengisi/mengubahnya = ACC User.
- Perintah gagal -> exit 2, keluaran (dipotong) dikirim ke stderr sehingga agent melihatnya dan memperbaiki.
- Claude Code membatasi blokir Stop berturut-turut (bawaan 8 kali); setelah itu giliran tetap berakhir.
- Cek dilewati bila isi pohon kerja sama persis dengan cek HIJAU terakhir (1.7.3): HEAD, berkas berubah dan baru yang
  tidak diabaikan Git, dan tools/perintah-cek. Sidiknya disimpan di folder git. Yang TIDAK terlihat: berkas yang
  diabaikan Git (dependensi, .env), layanan di luar repo, dan worktree lain (hook ini hanya memeriksa folder proyek).
  Memaksa cek jalan lagi: hapus `agentforge-cek-hijau` di folder git.
- `python .claude/hooks/stop_check.py --uji` = uji mandiri.
Pilih perintah yang CEPAT (typecheck, lint, tes unit pengunci), bukan regresi penuh.
"""
from __future__ import annotations

import hashlib
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
BERKAS = ROOT / "tools" / "perintah-cek"
BATAS_DETIK = 300


def _sidik() -> tuple[str, Path | None]:
    """(sidik isi yang dicek, berkas simpanan di folder git): HEAD, berkas berubah dan baru yang tidak diabaikan Git, dan
    tools/perintah-cek. ("", None) = tidak bisa dipastikan (bukan repo, submodul berubah, galat apa pun): cek dijalankan."""
    def git(*args: str) -> bytes:
        return subprocess.run(["git", "--no-optional-locks", *args], cwd=ROOT, capture_output=True, check=True,
                              timeout=60).stdout

    try:
        atas = Path(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\r\n")))
        status = git("status", "--porcelain", "-z", "--untracked-files=all", "--no-renames", "--ignore-submodules=none")
        h = hashlib.sha256(git("rev-parse", "HEAD") + status + BERKAS.read_bytes())
        for entri in filter(None, status.split(b"\0")):
            p = atas / os.fsdecode(entri[3:])
            if p.is_symlink():
                isi = os.fsencode(os.readlink(p))
            else:
                isi = p.read_bytes() if p.exists() else b""  # folder (submodul, repo di dalam repo) -> galat
            h.update(hashlib.sha256(isi).digest())
        return h.hexdigest(), ROOT / os.fsdecode(git("rev-parse", "--git-path", "agentforge-cek-hijau").rstrip(b"\r\n"))
    except Exception:  # noqa: BLE001 - gagal menghitung tidak boleh melewati atau menahan cek
        return "", None


def _jalankan(cmd: str, sisa: float) -> tuple[int | None, str]:
    """(kode keluar, keluaran); kode None = waktu habis. Keluaran ke berkas, bukan pipa: pipa baru tertutup sesudah program di
    dalam shell selesai, jadi batas waktunya dulu tidak berlaku (1.11.0, laporan Spectrack)."""
    with tempfile.TemporaryFile() as f:
        p = subprocess.Popen(cmd, shell=True, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, start_new_session=os.name != "nt")
        try:
            kode = p.wait(max(0.1, sisa))
        except subprocess.TimeoutExpired:
            kode = None
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, timeout=10)
            else:
                os.killpg(p.pid, signal.SIGKILL)
        f.seek(0)
        return kode, f.read().decode("utf-8", "replace").strip()


def main() -> int:
    selesai = time.monotonic() + BATAS_DETIK  # untuk SEMUA perintah; harus di bawah batas hook di settings.json (320)
    try:
        sys.stdin.buffer.read()  # masukan JSON hook tidak dipakai
    except Exception:
        pass
    if not BERKAS.is_file():
        return 0
    perintah = [b.strip() for b in BERKAS.read_text(encoding="utf-8").splitlines()
                if b.strip() and not b.strip().startswith("#")]
    sidik, simpanan = _sidik()
    if simpanan:
        try:
            if simpanan.read_text(encoding="ascii") == sidik:
                return 0
            simpanan.unlink()  # cek merah tidak boleh meninggalkan sidik hijau lama
        except (OSError, UnicodeError):
            pass
    for cmd in perintah:
        kode, keluaran = _jalankan(cmd, selesai - time.monotonic())
        if kode is None:
            print(f"CEK SELESAI GAGAL: seluruh cek melewati {BATAS_DETIK} detik, terhenti di `{cmd}`. Pilih cek yang lebih cepat atau laporkan ke User.",
                  file=sys.stderr)
            return 2
        if kode != 0:
            print(f"CEK SELESAI GAGAL: `{cmd}` exit {kode}. Perbaiki sebelum menyatakan selesai "
                  f"(AGENTS.md 23). Keluaran (akhir):\n{keluaran[-3000:]}", file=sys.stderr)
            return 2
    if simpanan and _sidik()[0] == sidik:  # pohon berubah selama cek (lint --fix, agent lain) = tidak disimpan
        try:
            simpanan.write_text(sidik, encoding="ascii")
        except OSError:
            pass
    return 0


def _uji() -> int:
    """Lewati-bila-sama di repo git sementara; penghitung dan saklar merah ada di luar repo."""
    kasus = []
    with tempfile.TemporaryDirectory() as t:
        luar, r = Path(t), Path(t) / "repo"
        (r / "tools").mkdir(parents=True)
        env = dict(os.environ, CLAUDE_PROJECT_DIR=str(r), GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                   GIT_AUTHOR_NAME="u", GIT_AUTHOR_EMAIL="u@x", GIT_COMMITTER_NAME="u", GIT_COMMITTER_EMAIL="u@x")

        def tulis(nama: str, isi: str) -> None:
            (r / nama).write_text(isi, encoding="utf-8", newline="\n")

        def git(*a: str) -> None:
            subprocess.run(["git", *a], cwd=r, env=env, capture_output=True, check=True)

        (luar / "cek.py").write_text(
            "import pathlib, sys\nd = pathlib.Path(__file__).parent\nwith (d / 'hitung').open('a') as f: f.write('x')\n"
            "if (d / 'ubah').exists():\n    with open('app.py', 'a') as f: f.write('#')\nsys.exit((d / 'merah').exists())\n",
            encoding="utf-8")
        perintah = f'"{sys.executable}" "{luar / "cek.py"}"\n'

        def cek(label: str, jalan: bool, kode: int = 0) -> None:
            hitung = luar / "hitung"
            lama = len(hitung.read_text()) if hitung.exists() else 0
            p = subprocess.run([sys.executable, str(Path(__file__).resolve())], input="{}", env=env, capture_output=True,
                               encoding="utf-8", errors="replace", timeout=120)
            baru = len(hitung.read_text()) if hitung.exists() else 0
            kasus.append((label, p.returncode == kode and baru - lama == int(jalan) and not p.stdout))

        tulis("tools/perintah-cek", perintah)
        cek("bukan repo git -> selalu jalan", True)
        cek("bukan repo git -> jalan lagi", True)
        git("init", "-q")
        tulis(".gitignore", "logs/\n")
        tulis("app.py", "a\n")
        git("add", ".gitignore", "app.py", "tools/perintah-cek")
        git("commit", "-q", "-m", "awal")
        cek("cek pertama -> jalan", True)
        cek("tidak ada yang berubah -> dilewati", False)
        tulis("app.py", "b\n")
        cek("berkas terlacak berubah -> jalan", True)
        cek("perubahan yang sama -> dilewati", False)
        tulis("app.py", "c\n")
        cek("isi berubah lagi, status git sama -> jalan", True)
        tulis("baru.py", "a\n")
        cek("berkas baru -> jalan", True)
        tulis("baru.py", "b\n")
        cek("isi berkas baru berubah -> jalan", True)
        (r / "logs").mkdir()
        tulis("logs/x.txt", "x\n")
        cek("hanya berkas yang diabaikan Git -> dilewati", False)
        (r / "app.py").unlink()
        cek("berkas dihapus -> jalan", True)
        tulis("app.py", "c\n")
        tulis("tools/perintah-cek", "# cek\n" + perintah)
        cek("tools/perintah-cek berubah -> jalan", True)
        git("add", "app.py", "baru.py", "tools/perintah-cek")
        git("commit", "-q", "-m", "dua")
        cek("HEAD berubah, pohon bersih -> jalan", True)
        (luar / "merah").write_text("")
        tulis("app.py", "rusak\n")
        cek("cek merah -> exit 2", True, 2)
        cek("sesudah merah, pohon sama -> jalan lagi", True, 2)
        tulis("app.py", "c\n")
        cek("kembali ke isi hijau lama sesudah merah -> tetap jalan", True, 2)
        (luar / "merah").unlink()
        cek("merah diperbaiki -> jalan", True)
        cek("hijau sesudah diperbaiki -> dilewati", False)
        (luar / "ubah").write_text("")
        tulis("app.py", "d\n")
        cek("cek yang mengubah pohon -> jalan", True)
        cek("cek yang mengubah pohon tidak disimpan -> jalan lagi", True)
        # Batas waktu (1.11.0): dua perintah yang masing-masing di bawah batas, lalu program di dalam shell yang menahan keluaran
        tanda = luar / "masih-hidup"
        for label, isi, maks in (("batas waktu berlaku untuk JUMLAH semua perintah", "import time; time.sleep(3)", 15),
                                 ("program di dalam shell ikut dihentikan saat waktunya habis",
                                  f"import time; time.sleep(12); open({str(tanda)!r}, 'w').close(); time.sleep(28)", 25)):
            (luar / "tidur.py").write_text(isi, encoding="utf-8")
            tulis("tools/perintah-cek", f'"{sys.executable}" "{luar / "tidur.py"}"\n' * 2)
            kode = (f"import sys; sys.path.insert(0, {str(Path(__file__).resolve().parent)!r}); import stop_check as s; "
                    "s.BATAS_DETIK = 5; sys.exit(s.main())")
            mulai = time.monotonic()
            p = subprocess.run([sys.executable, "-c", kode], input="{}", env=env, capture_output=True, encoding="utf-8", errors="replace", timeout=120)
            kasus.append((label, p.returncode == 2 and "melewati" in p.stderr and time.monotonic() - mulai < maks))
        time.sleep(max(0.0, mulai + 16 - time.monotonic()))
        kasus.append(("program yang dihentikan benar-benar mati, bukan hanya ditinggalkan", not tanda.exists()))
    gagal = sum(not ok for _, ok in kasus)
    for label, ok in kasus:
        print(f"{'LULUS' if ok else 'GAGAL'}  {label}")
    print(f"\nRINGKASAN: {len(kasus) - gagal}/{len(kasus)} kasus sesuai harapan.")
    return 1 if gagal else 0


if __name__ == "__main__":
    if "--uji" in sys.argv[1:]:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
        sys.exit(_uji())
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except BaseException as e:
        print(f"Hook Stop galat ({type(e).__name__}); giliran ditahan. Lapor ke User.", file=sys.stderr)
        sys.exit(2)
