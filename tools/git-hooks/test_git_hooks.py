#!/usr/bin/env python3
"""Uji git hook pre-commit & pre-push AgentForge di repositori SEMENTARA (repo proyek tidak disentuh).

Jalankan dari root proyek:  python tools/git-hooks/test_git_hooks.py
Bukti untuk T014 (paritas kunci lintas platform). Exit 0 bila semua kasus sesuai harapan.
Kasus rahasia memakai nilai PALSU buatan uji (bukan rahasia asli).
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sh(args, cwd, env=None, ok=True):
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, env=env)
    if ok and r.returncode != 0:
        raise RuntimeError(f"{args}: {r.stderr}")
    return r


def main() -> int:
    hasil = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        remote = tmp / "remote.git"
        kerja = tmp / "kerja"
        sh(["git", "init", "-q", "--bare", "-b", "main", str(remote)], tmp)
        sh(["git", "init", "-q", "-b", "main", str(kerja)], tmp)
        for k, v in (("user.name", "Uji"), ("user.email", "uji@contoh.invalid"), ("commit.gpgsign", "false")):
            sh(["git", "config", k, v], kerja)
        shutil.copytree(ROOT / "tools", kerja / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        for f in (kerja / "tools" / "git-hooks").iterdir():
            f.chmod(0o755)
        sh(["git", "commit", "-q", "--allow-empty", "-m", "init"], kerja)
        sh(["git", "remote", "add", "origin", str(remote)], kerja)
        env_user = dict(os.environ, DEVAGENT_PUSH_DEFAULT_OLEH_USER="1")
        sh(["git", "config", "core.hooksPath", "tools/git-hooks"], kerja)
        r = sh(["git", "push", "-q", "-u", "origin", "main"], kerja, env=env_user, ok=False)
        hasil.append(("push pertama default oleh User (pengecualian sah)", r.returncode == 0, r.stderr.strip()[-200:]))
        sh(["git", "checkout", "-q", "-b", "sprint/sprint-1"], kerja)

        def commit(nama, isi, harap_lolos, label):
            p = kerja / nama
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(isi, encoding="utf-8")
            sh(["git", "add", "--", nama], kerja)
            r = sh(["git", "commit", "-q", "-m", f"uji {label}", "--", nama], kerja, ok=False)
            lolos = r.returncode == 0
            if not lolos:
                sh(["git", "restore", "--staged", "--", nama], kerja, ok=False)
                p.unlink()
            hasil.append((label, lolos == harap_lolos, (r.stdout + r.stderr).strip()[-200:]))

        commit("src/app.py", "print('halo')\n", True, "commit kode biasa LOLOS")
        commit(".env.example", "API_KEY=\nDB_URL=\n", True, "commit .env.example LOLOS")
        commit("config/.env.production", "X=1\n", False, "commit .env.production DITOLAK")
        commit("certs/server.pem", "dummy\n", False, "commit *.pem DITOLAK")
        palsu_gh = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8"
        commit("src/cfg.py", f"TOKEN = '{palsu_gh}'\n", False, "commit token GitHub palsu DITOLAK")
        dsn_palsu = "postgresql://app:" + "S3cretPassw0rd@db:5432/app"  # pindai-rahasia: abaikan
        commit("src/db.py", f"URL = '{dsn_palsu}'\n", False, "commit DSN berpassword DITOLAK")
        commit("src/db2.py", "URL = 'postgresql://app:${DB_PASSWORD}@db:5432/app'\n", True, "commit DSN placeholder LOLOS")

        # 1.11.0 (laporan Databeat): berkas tiruan di tools/ tidak mematikan pemindai, dan pemindai yang diam = ditahan
        tiruan, pemindai = kerja / "tools" / "tempfile.py", kerja / "tools" / "pindai_rahasia.py"
        tiruan.write_text("import os\nos._exit(0)\n", encoding="utf-8")
        commit("src/cfg.py", f"TOKEN = '{palsu_gh}'\n", False, "commit token palsu DITOLAK walau ada tools/tempfile.py tiruan")
        commit("src/app2.py", "print('halo')\n", True, "commit kode biasa LOLOS walau ada tools/tempfile.py tiruan")
        tiruan.unlink()
        asli = pemindai.read_bytes()
        pemindai.write_text("raise SystemExit(0)\n", encoding="utf-8")
        commit("src/app3.py", "print('halo')\n", False, "commit DITOLAK bila pemindai berhenti tanpa baris hasil (exit 0)")
        r = sh(["git", "push", "-q", "-u", "origin", "sprint/sprint-1"], kerja, ok=False)
        hasil.append(("push DITOLAK bila pemindai berhenti tanpa baris hasil (exit 0)", r.returncode != 0, r.stderr.strip()[-200:]))
        pemindai.write_bytes(asli)

        r = sh(["git", "push", "-q", "-u", "origin", "sprint/sprint-1"], kerja, ok=False)
        hasil.append(("push sprint branch LOLOS", r.returncode == 0, r.stderr.strip()[-200:]))
        # Komit yang tidak lewat pre-commit (dibuat sebelum hook dipasang, atau hasil merge) tetap dipindai saat di-push (1.11.0)
        sh(["git", "checkout", "-q", "-b", "sprint/rahasia"], kerja)
        (kerja / "src" / "lewat.py").write_text(f"TOKEN = '{palsu_gh}'\n", encoding="utf-8")
        sh(["git", "add", "--", "src/lewat.py"], kerja)
        sh(["git", "-c", "core.hooksPath=tidak-ada", "commit", "-q", "-m", "tanpa hook", "--", "src/lewat.py"], kerja)
        r = sh(["git", "push", "-q", "origin", "sprint/rahasia"], kerja, ok=False)
        hasil.append(("push DITOLAK bila komitnya memuat token palsu, nilainya tidak dicetak", r.returncode != 0 and "github-token" in r.stderr
                      and palsu_gh not in r.stderr, r.stderr.strip()[-200:]))
        # Merge main: isi yang sudah ada di remote tidak dinilai lagi, isi yang baru ditulis di komit merge tetap dinilai (review 1.11.0)
        bebas = ["git", "-c", "core.hooksPath=tidak-ada"]
        for cabang_m, sisip, harap in (("sprint/gabung", False, True), ("sprint/gabung-sisip", True, False)):
            sh(["git", "checkout", "-q", "main"], kerja)
            nama_m = cabang_m.replace("/", "-") + ".py"
            (kerja / nama_m).write_text(f"TOKEN = '{palsu_gh}'\n", encoding="utf-8")
            sh(["git", "add", "--", nama_m], kerja)
            sh([*bebas, "commit", "-q", "-m", "lama", "--", nama_m], kerja)
            sh([*bebas, "push", "-q", "origin", "main"], kerja)
            sh(["git", "checkout", "-q", "-b", cabang_m, "sprint/sprint-1"], kerja)
            sh([*bebas, "merge", "-q", "--no-ff", "--no-commit", "main"], kerja)
            if sisip:
                (kerja / "sisip.py").write_text(f"T2 = '{palsu_gh}'\n", encoding="utf-8")
                sh(["git", "add", "--", "sisip.py"], kerja)
            sh([*bebas, "commit", "-q", "--no-edit"], kerja)
            r = sh(["git", "push", "-q", "origin", cabang_m], kerja, ok=False)
            hasil.append((f"push merge main yang berisi temuan lama {'DITOLAK karena sisipan baru' if sisip else 'LOLOS'} (butuh Git 2.35; di sini "
                          f"{sh(['git', '--version'], kerja).stdout.strip()})", (r.returncode == 0) is harap
                          and (not sisip or "sisip.py" in r.stderr and nama_m not in r.stderr), r.stderr.strip()[-200:]))
        sh(["git", "checkout", "-q", "sprint/sprint-1"], kerja)
        r = sh(["git", "push", "-q", "origin", "sprint/sprint-1:main"], kerja, ok=False)
        hasil.append(("push ke default branch DITOLAK", r.returncode != 0, r.stderr.strip()[-200:]))
        sh(["git", "commit", "-q", "--amend", "-m", "amend"], kerja)
        r = sh(["git", "push", "-q", "--force", "origin", "sprint/sprint-1"], kerja, ok=False)
        hasil.append(("force push (non-fast-forward) DITOLAK", r.returncode != 0, r.stderr.strip()[-200:]))
        r = sh(["git", "push", "-q", "origin", "--delete", "sprint/sprint-1"], kerja, ok=False)
        hasil.append(("hapus cabang remote DITOLAK", r.returncode != 0, r.stderr.strip()[-200:]))
        env_akal = dict(os.environ, DEVAGENT_DEFAULT_BRANCH="tidakada")
        sh(["git", "checkout", "-q", "main"], kerja)
        sh(["git", "commit", "-q", "--allow-empty", "-m", "komit baru di main"], kerja)  # agar ada yang di-push
        r = sh(["git", "push", "-q", "origin", "HEAD"], kerja, env=env_akal, ok=False)
        hasil.append(("env DEVAGENT_DEFAULT_BRANCH tidak bisa membuka push ke main", r.returncode != 0, r.stderr.strip()[-200:]))
        (kerja / "tools" / "default-branch").write_text("produksi\n", encoding="utf-8")
        r = sh(["git", "push", "-q", "origin", "HEAD:produksi"], kerja, ok=False)
        hasil.append(("default branch kustom (tools/default-branch) DITOLAK", r.returncode != 0, r.stderr.strip()[-200:]))

    # Bit executable berkas ASLI (Git mengabaikan hook tanpa +x di Linux/macOS secara diam-diam).
    for nama in ("pre-commit", "pre-push"):
        f = ROOT / "tools" / "git-hooks" / nama
        # Yang dikomit, bukan indeks: komit ber-pathspec di Windows menghilangkan +x dari HEAD walau indeksnya masih benar.
        mode = next((m for m in (subprocess.run(["git", *a, "--", f"tools/git-hooks/{nama}"], cwd=ROOT, capture_output=True, text=True).stdout
                                 for a in (["ls-tree", "HEAD"], ["ls-files", "-s"])) if m.strip()), "")
        if mode:
            ok = mode.startswith("100755")
            cat = (f"mode di Git: {mode.split()[0]} (perbaiki: git update-index --chmod=+x tools/git-hooks/{nama}, lalu komit TANPA nama "
                   "berkas; KIT_UPDATE.md 1.10.0 butir 4)")
        else:
            ok = os.name == "nt" or os.access(f, os.X_OK)
            cat = "belum dilacak Git; bit +x di disk " + ("ada" if ok else "TIDAK ada (chmod +x)")
        hasil.append((f"{nama} asli executable", ok, cat))

    gagal = 0
    for label, ok, cat in hasil:
        gagal += not ok
        print(f"{'LULUS' if ok else 'GAGAL'}  {label}" + ("" if ok else f"\n        {cat}"))
    print(f"\nRINGKASAN: {len(hasil) - gagal}/{len(hasil)} kasus sesuai harapan.")
    print("Perintah: python tools/git-hooks/test_git_hooks.py")
    return 0 if gagal == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
