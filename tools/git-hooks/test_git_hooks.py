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

        r = sh(["git", "push", "-q", "-u", "origin", "sprint/sprint-1"], kerja, ok=False)
        hasil.append(("push sprint branch LOLOS", r.returncode == 0, r.stderr.strip()[-200:]))
        r = sh(["git", "push", "-q", "origin", "sprint/sprint-1:main"], kerja, ok=False)
        hasil.append(("push ke default branch DITOLAK", r.returncode != 0, r.stderr.strip()[-200:]))
        sh(["git", "commit", "-q", "--amend", "-m", "amend"], kerja)
        r = sh(["git", "push", "-q", "--force", "origin", "sprint/sprint-1"], kerja, ok=False)
        hasil.append(("force push (non-fast-forward) DITOLAK", r.returncode != 0, r.stderr.strip()[-200:]))
        r = sh(["git", "push", "-q", "origin", "--delete", "sprint/sprint-1"], kerja, ok=False)
        hasil.append(("hapus cabang remote DITOLAK", r.returncode != 0, r.stderr.strip()[-200:]))
        env_akal = dict(os.environ, DEVAGENT_DEFAULT_BRANCH="tidakada")
        sh(["git", "checkout", "-q", "main"], kerja)
        r = sh(["git", "commit", "-q", "--allow-empty", "-m", "komit langsung di main"], kerja, ok=False)
        hasil.append(("reference-transaction: commit langsung di main DITOLAK", r.returncode != 0, r.stderr.strip()[-200:]))
        env_ubah = dict(os.environ, DEVAGENT_UBAH_DEFAULT_OLEH_USER="1")
        sh(["git", "commit", "-q", "--allow-empty", "-m", "komit baru di main"], kerja, env=env_ubah)  # agar ada yang di-push
        r = sh(["git", "push", "-q", "origin", "HEAD"], kerja, env=env_akal, ok=False)
        hasil.append(("env DEVAGENT_DEFAULT_BRANCH tidak bisa membuka push ke main", r.returncode != 0, r.stderr.strip()[-200:]))
        (kerja / "tools" / "default-branch").write_text("produksi\n", encoding="utf-8")
        r = sh(["git", "push", "-q", "origin", "HEAD:produksi"], kerja, ok=False)
        hasil.append(("default branch kustom (tools/default-branch) DITOLAK", r.returncode != 0, r.stderr.strip()[-200:]))
        (kerja / "tools" / "default-branch").unlink()

        # reference-transaction: perubahan default branch lokal dinilai dari HASIL, bukan teks perintah.
        sh(["git", "checkout", "-q", "sprint/sprint-1"], kerja)
        sh(["git", "commit", "-q", "--allow-empty", "-m", "serang"], kerja)
        sh(["git", "branch", "uji/main"], kerja)

        def ref(label, args, harap_lolos, env=None):
            sebelum = sh(["git", "rev-parse", "-q", "--verify", "refs/heads/main"], kerja, ok=False).stdout.strip()
            r = sh(args, kerja, env=env, ok=False)
            sesudah = sh(["git", "rev-parse", "-q", "--verify", "refs/heads/main"], kerja, ok=False).stdout.strip()
            berubah = sebelum != sesudah
            hasil.append((f"reference-transaction: {label}", (r.returncode == 0 and berubah) == harap_lolos
                          and (harap_lolos or not berubah), (r.stdout + r.stderr).strip()[-200:]))

        for label, args in (
                ("fetch . x:MAIN DITOLAK", ["git", "fetch", "-q", ".", "sprint/sprint-1:MAIN"]),
                ("fetch glob uji/* ke refs/heads/* DITOLAK", ["git", "fetch", "-q", ".", "+refs/heads/uji/*:refs/heads/*"]),
                ("branch -f main DITOLAK", ["git", "branch", "-f", "main", "sprint/sprint-1"]),
                ("update-ref refs/heads/main DITOLAK", ["git", "update-ref", "refs/heads/main", "sprint/sprint-1"]),
                ("checkout -B main DITOLAK", ["git", "checkout", "-q", "-B", "main", "sprint/sprint-1"]),
                ("switch -C main DITOLAK", ["git", "switch", "-q", "-C", "main", "sprint/sprint-1"]),
                ("branch -D main DITOLAK", ["git", "branch", "-q", "-D", "main"])):
            sh(["git", "checkout", "-q", "sprint/sprint-1"], kerja, ok=False)
            ref(label, args, False)
        # Simulasi PR di-merge di GitHub: main remote maju ke sprint/sprint-1. main lokal disamakan dulu dengan
        # origin/main oleh User (komit User di main di atas belum pernah di-push).
        sh(["git", "checkout", "-q", "sprint/sprint-1"], kerja, ok=False)
        sh(["git", "fetch", "-q", "origin"], kerja)
        sh(["git", "branch", "-f", "main", "origin/main"], kerja, env=env_ubah)
        sh(["git", "fetch", "-q", str(kerja), "+sprint/sprint-1:refs/heads/main"], remote)
        sh(["git", "fetch", "-q", "origin"], kerja)
        ref("sinkron sah: fetch . origin/main:main (fast-forward) LOLOS", ["git", "fetch", "-q", ".", "origin/main:main"], True)
        sh(["git", "commit", "-q", "--allow-empty", "-m", "lagi"], kerja)
        sh(["git", "fetch", "-q", str(kerja), "+sprint/sprint-1:refs/heads/main"], remote)
        sh(["git", "checkout", "-q", "main"], kerja)
        ref("sinkron sah: pull --ff-only origin main LOLOS", ["git", "pull", "-q", "--ff-only", "origin", "main"], True)

    # Bit executable berkas ASLI (Git mengabaikan hook tanpa +x di Linux/macOS secara diam-diam).
    for nama in ("pre-commit", "pre-push", "reference-transaction"):
        f = ROOT / "tools" / "git-hooks" / nama
        mode = subprocess.run(["git", "ls-files", "-s", "--", str(f)], cwd=ROOT, capture_output=True, text=True).stdout
        if mode.strip():
            ok = mode.startswith("100755")
            cat = f"mode di indeks Git: {mode.split()[0]} (perbaiki: git update-index --chmod=+x tools/git-hooks/{nama})"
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
