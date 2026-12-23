#!/usr/bin/env python3
"""Siapkan folder kerja di luar repo: ../<nama-repo>-workspace/ dengan subfolder baku (AgentForge 1.4.0, modul
dokumentasi-dan-laporan bagian 29 G). Folder ini TIDAK pernah dikomit: desain, eksperimen, uji manual, bukti,
cadangan, alat, worktree uji, PDF rilis, arsip, dan berkas sementara.

    python tools/siapkan_workspace.py              # tampilkan rencana (tidak mengubah apa pun)
    python tools/siapkan_workspace.py --buat       # buat folder yang belum ada + README.md di workspace
    python tools/siapkan_workspace.py --skrip-powershell   # cetak skrip PowerShell untuk dijalankan User
    python tools/siapkan_workspace.py --uji

Memindahkan isi folder kerja LAMA bukan tugas alat ini: agent menyusun skrip PowerShell pemindahan yang dijalankan
User, dan worktree dipindahkan lewat `git worktree move` (bukan File Explorer).
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SUBFOLDER = {
    "desain": "mockup, desain kartu/layar, aset desain UI",
    "eksperimen": "proof of concept dan percobaan teknologi",
    "uji": "hasil uji manual, log uji, keluaran tes yang perlu disimpan",
    "bukti": "bukti uji kit, rilis, dan laporan (per topik atau per versi)",
    "cadangan": "cadangan database, git bundle, salinan sebelum operasi berisiko",
    "alat": "alat bantu, alat pihak ketiga, skrip satu kali yang tidak masuk repo",
    "worktree": "worktree uji (pindah/hapus HANYA lewat git worktree move/remove)",
    "rilis": "PDF dokumen untuk manusia per versi: rilis/v<x.y.z>/ (tools/buat_pdf.py)",
    "arsip": "yang sudah tidak aktif tetapi masih disimpan (arsip/dokumen/ dokumen lama hasil konsolidasi, "
             "arsip/rilis/ versi lama)",
    "tmp": "berkas sementara; boleh dihapus kapan saja",
}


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


def folder_workspace(root: Path) -> Path:
    utama = akar_repo_utama(root)
    return utama.parent / f"{utama.name.lower()}-workspace"


def readme(nama_repo: str) -> str:
    baris = [f"# {nama_repo.lower()}-workspace", "",
             f"Folder kerja pendamping repo `{nama_repo}` (AgentForge, modul dokumentasi-dan-laporan bagian 29 G).",
             "Isi folder ini TIDAK dikomit ke repo. Jangan menaruh `.env` atau nilai rahasia di sini.", "",
             "| Folder | Isi |", "|---|---|"]
    baris += [f"| `{k}/` | {v} |" for k, v in SUBFOLDER.items()]
    return "\n".join(baris) + "\n"


def rencana(root: Path) -> list[Path]:
    ws = folder_workspace(root)
    return [ws / k for k in SUBFOLDER if not (ws / k).is_dir()]


def buat(root: Path) -> list[Path]:
    dibuat = rencana(root)
    for d in dibuat:
        d.mkdir(parents=True, exist_ok=True)
    r = folder_workspace(root) / "README.md"
    if not r.exists():
        r.write_text(readme(root.name), encoding="utf-8")
        dibuat.append(r)
    return dibuat


def skrip_powershell(root: Path) -> str:
    ws = str(folder_workspace(root)).replace("'", "''")
    out = ["# Dibuat tools/siapkan_workspace.py. Jalankan di PowerShell; hanya membuat folder yang belum ada.",
           f"$ws = '{ws}'"]
    out += [f"New-Item -ItemType Directory -Force -Path (Join-Path $ws '{k}') | Out-Null" for k in SUBFOLDER]
    out.append("Write-Output \"Workspace siap: $ws\"")
    return "\n".join(out)


def _uji() -> int:
    with tempfile.TemporaryDirectory() as t:
        r = Path(t) / "Databeat"
        r.mkdir()
        ws = Path(t) / "databeat-workspace"
        k1 = ("nama workspace = <repo huruf kecil>-workspace di folder induk", folder_workspace(r) == ws)
        k2 = ("rencana tanpa mengubah apa pun", len(rencana(r)) == len(SUBFOLDER) and not ws.exists())
        dibuat = buat(r)
        k3 = ("--buat membuat semua subfolder + README", all((ws / k).is_dir() for k in SUBFOLDER)
              and (ws / "README.md").is_file() and len(dibuat) == len(SUBFOLDER) + 1)
        k4 = ("--buat kedua kali tidak mengubah apa pun", buat(r) == [])
        k7 = ("README menyebut arsip/dokumen/ untuk dokumen lama hasil konsolidasi",
              "arsip/dokumen/" in (ws / "README.md").read_text(encoding="utf-8"))
        k5 = ("skrip PowerShell memuat New-Item per subfolder", skrip_powershell(r).count("New-Item") == len(SUBFOLDER))
        sp = dict(capture_output=True, text=True)
        subprocess.run(["git", "-C", str(r), "init", "-q"], **sp)
        subprocess.run(["git", "-C", str(r), "-c", "user.name=u", "-c", "user.email=u@x", "commit", "-q",
                        "--allow-empty", "-m", "a"], **sp)
        wt = ws / "worktree" / "TASK-1"
        subprocess.run(["git", "-C", str(r), "worktree", "add", "-q", str(wt)], **sp)
        k6 = ("dari worktree: workspace milik repo utama, bukan task-1-workspace",
              folder_workspace(wt).resolve() == ws.resolve())
    kasus = [k1, k2, k3, k4, k5, k6, k7]
    for nama, ok in kasus:
        print(("LULUS " if ok else "GAGAL ") + nama)
    lulus = sum(ok for _, ok in kasus)
    print(f"RINGKASAN: {lulus}/{len(kasus)} kasus sesuai harapan.")
    return 0 if lulus == len(kasus) else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--buat", action="store_true")
    g.add_argument("--skrip-powershell", action="store_true")
    g.add_argument("--uji", action="store_true")
    a = ap.parse_args()
    if a.uji:
        return _uji()
    root = Path.cwd()
    if a.skrip_powershell:
        print(skrip_powershell(root))
        return 0
    if a.buat:
        for p in buat(root):
            print(f"DIBUAT {p}")
        print(f"Workspace: {folder_workspace(root)}")
        return 0
    kurang = rencana(root)
    print(f"Workspace: {folder_workspace(root)}")
    print("Lengkap." if not kurang else "Belum ada: " + ", ".join(p.name for p in kurang) + " (jalankan dengan --buat)")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
