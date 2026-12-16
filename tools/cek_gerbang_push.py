#!/usr/bin/env python3
"""Pemeriksa gerbang push deterministik (modul .agents/rules/git-dan-push.md, Bagian 36B butir 2).

Skrip ini TIDAK mem-push. Push hanya setelah User mengetik "push" dan semua gerbang lolos.

Gerbang yang diperiksa mesin:
  G1 cabang yang di-push bukan default branch
  G2 cakupan berkas: tidak ada berkas sampah/sementara/rahasia di diff
  G4 pemindaian rahasia pada diff default...cabang
  G5 akhir baris CR/LF per byte
  G7 git merge-tree terhadap default branch bersih
  G8 default branch ada di remote dan sama dengan catatan (git ls-remote --symref)
Gerbang yang butuh bukti dari agent (dilaporkan sebagai PERLU-BUKTI, bukan LULUS):
  G3 regresi hijau pada pohon yang sama -> beri --hasil-tes <berkas> berisi keluaran + baris "[exit code: 0]"
  G6 semua .md sinkron -> daftar .md yang berubah ditampilkan; agent melampirkan `git grep` kalimat usang
  G9 review AI seluruh diff cabang (sejak 1.4.0) -> beri --review <berkas> hasil subagen independent-reviewer untuk
     rentang <default>...<cabang>; berkas harus memuat SHA ujung cabang dan baris "VERDICT: LULUS" atau
     "VERDICT: LULUS DENGAN CATATAN". Praktik tim besar: setiap PR direview AI sebelum User me-merge.

Pemakaian:
  python tools/cek_gerbang_push.py --default main [--remote origin] [--cabang sprint/sprint-1]
         [--hasil-tes logs/regresi.txt] [--review logs/review/sprint/HASIL.md] [--offline]
Hasil: ringkasan di layar + laporan logs/gerbang_push_<cabang>_<waktu>.md. Exit 0 hanya bila
semua gerbang mesin LULUS dan G3 punya bukti exit code 0.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
POLA_SAMPAH = [
    r"(^|/)node_modules/", r"(^|/)__pycache__/", r"\.pyc$", r"(^|/)\.DS_Store$", r"(^|/)Thumbs\.db$",
    r"\.log$", r"(^|/)logs/", r"(^|/)dist/", r"(^|/)build/", r"(^|/)coverage/", r"(^|/)\.pytest_cache/",
    r"\.tmp$", r"\.bak$", r"\.swp$", r"~$", r"(^|/)tmp/", r"(^|/)\.idea/", r"(^|/)\.vscode/settings\.json$",
    r"(^|/)\.claude/settings\.local\.json$", r"(^|/)CLAUDE\.local\.md$",
]


def git(*args: str, boleh_gagal: bool = False) -> tuple[int, str]:
    r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 and not boleh_gagal:
        return r.returncode, r.stderr.strip()
    return r.returncode, r.stdout.strip()



def periksa_review(berkas: str, sha: str) -> tuple[str, str, str]:
    """G9: hasil review independen harus untuk SHA ujung cabang yang sama dan berverdict lulus."""
    nama = "G9 review AI seluruh diff"
    if not berkas:
        return (nama, "PERLU-BUKTI", "jalankan /review-independen untuk <default>...<cabang>, lalu beri --review <berkas>")
    p = Path(berkas)
    if not p.is_file():
        return (nama, "GAGAL", f"{berkas} tidak ada")
    isi = p.read_text(encoding="utf-8", errors="replace")
    if not sha or (sha not in isi and sha[:12] not in isi):
        return (nama, "GAGAL", f"review bukan untuk ujung cabang {sha[:12]}; ulangi review setelah komit terakhir")
    m = re.findall(r"^\s*VERDICT:\s*(LULUS DENGAN CATATAN|LULUS|TIDAK LULUS|TIDAK DAPAT DIVERIFIKASI)", isi, re.MULTILINE)
    if not m:
        return (nama, "GAGAL", f"{berkas} tidak memuat baris VERDICT")
    if m[-1] in ("LULUS", "LULUS DENGAN CATATAN"):
        return (nama, "LULUS", f"{m[-1]} untuk {sha[:12]} ({berkas})")
    return (nama, "GAGAL", f"VERDICT {m[-1]}; perbaiki temuan lalu review ulang")

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--default", required=True, help="nama default branch sesuai docs/PROJECT.md")
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--cabang", default="")
    ap.add_argument("--hasil-tes", default="")
    ap.add_argument("--offline", action="store_true", help="lewati G8 (tidak ada jaringan); G8 jadi PERLU-BUKTI")
    ap.add_argument("--review", default="", help="hasil review independen seluruh diff cabang (G9)")
    a = ap.parse_args()

    _, cur = git("branch", "--show-current")
    cabang = a.cabang or cur
    hasil: list[tuple[str, str, str]] = []  # (gerbang, status, catatan)

    # Basis pembanding = default branch REMOTE terbaru (default lokal bisa basi).
    # --offline tidak fetch, tetapi tetap memakai ref remote-tracking bila ada (default lokal bisa tertinggal ratusan
    # komit dan membuat G2/G4/G5/G6 memeriksa ratusan berkas yang bukan bagian cabang; temuan Databeat 1.3.1).
    basis = a.default
    if not a.offline:
        kode_f, out_f = git("fetch", "--quiet", a.remote, a.default, boleh_gagal=True)
    _, ada = git("rev-parse", "--verify", "--quiet", f"refs/remotes/{a.remote}/{a.default}", boleh_gagal=True)
    if ada:
        basis = f"{a.remote}/{a.default}"
    _, ver = git("version")
    m_ver = re.search(r"(\d+)\.(\d+)", ver)
    git_baru = bool(m_ver) and (int(m_ver.group(1)), int(m_ver.group(2))) >= (2, 38)

    # G1
    if not cabang or cabang == a.default:
        hasil.append(("G1 bukan default branch", "GAGAL", f"cabang `{cabang}` adalah default branch"))
    else:
        hasil.append(("G1 bukan default branch", "LULUS", f"cabang `{cabang}`"))

    # ACMR: berkas yang DIHAPUS di cabang tidak boleh dihitung "mencurigakan" (menghapus rahasia/sampah itu benar)
    kode, files = git("-c", "core.quotePath=false", "diff", "--name-only", "--diff-filter=ACMR", f"{basis}...{cabang}")
    daftar = files.splitlines() if kode == 0 else []
    if kode != 0:
        hasil.append(("G2 cakupan berkas", "GAGAL", f"git diff gagal: {files}"))
    else:
        sys.path.insert(0, str(HERE))
        try:
            import daftar_rahasia as DR  # noqa: E402
        except Exception as e:  # noqa: BLE001 - mis. tools/daftar_rahasia_proyek.py tidak sah (fail-closed)
            DR = None
            hasil.append(("G2 cakupan berkas", "GAGAL", f"daftar rahasia tidak dapat dimuat: {e}"))
        if DR is not None:
            sampah = [f for f in daftar if any(re.search(p, f) for p in POLA_SAMPAH) or DR.adalah_berkas_rahasia(f)]
            hasil.append(("G2 cakupan berkas", "GAGAL" if sampah else "LULUS",
                          f"{len(daftar)} berkas; mencurigakan: {', '.join(sampah) if sampah else 'tidak ada'}"))

    # G3
    if a.hasil_tes and Path(a.hasil_tes).is_file():
        teks = Path(a.hasil_tes).read_text(encoding="utf-8", errors="replace")
        m = re.findall(r"\[exit code:\s*(-?\d+)\]", teks)
        if m and m[-1] == "0":
            hasil.append(("G3 regresi hijau", "LULUS", f"bukti {a.hasil_tes} (exit code 0, dibaca dari berkas)"))
        else:
            hasil.append(("G3 regresi hijau", "GAGAL", f"{a.hasil_tes}: exit code {m[-1] if m else 'tidak ditemukan'}"))
    else:
        hasil.append(("G3 regresi hijau", "PERLU-BUKTI", "beri --hasil-tes <berkas> dengan baris '[exit code: N]'"))

    # G4
    # Alat anak mencetak UTF-8 (P9); dibaca UTF-8, bukan cp1252, agar nama berkas non-ASCII tidak membuat gerbang crash.
    r = subprocess.run([sys.executable, str(HERE / "pindai_rahasia.py"), "--range", f"{basis}...{cabang}"],
                       capture_output=True, encoding="utf-8", errors="replace")
    ringkas = r.stdout.strip().splitlines()[0] if r.stdout else r.stderr.strip()
    konfig = [f for f in daftar if re.search(r"(\.ya?ml|\.properties|\.ini|\.toml|\.conf|\.cfg|\.json|"
                                             r"docker-compose[^/]*|\.env\.example)$", f, re.IGNORECASE)]
    if r.returncode != 0:
        hasil.append(("G4 pindai rahasia", "GAGAL", ringkas))
    elif konfig:
        hasil.append(("G4 pindai rahasia", "PERLU-TINJAU", ringkas + "; pola lolos, tetapi berkas konfigurasi berubah: "
                      + ", ".join(konfig) + " - tinjau manual baris yang ditambahkan"))
    else:
        hasil.append(("G4 pindai rahasia", "LULUS", ringkas))

    # G5
    # --diff membaca daftar berkas di dalam alatnya sendiri: daftar panjang tidak dikirim sebagai argumen (di Windows
    # diff besar gagal dengan WinError 206, baris perintah terlalu panjang; kejadian nyata, AgentForge 1.3.1).
    r = subprocess.run([sys.executable, str(HERE / "cek_akhir_baris.py"), "--diff", basis, "--ref", cabang],
                       capture_output=True, encoding="utf-8", errors="replace")
    hasil.append(("G5 akhir baris", "LULUS" if r.returncode == 0 else "GAGAL", r.stdout.strip().splitlines()[-1] if r.stdout else r.stderr.strip()))

    # G6
    md = [f for f in daftar if f.lower().endswith(".md")]
    hasil.append(("G6 dokumen sinkron", "PERLU-BUKTI",
                  f".md berubah: {', '.join(md) if md else 'TIDAK ADA - pastikan memang tidak ada dokumen yang usang'}; "
                  "lampirkan `git grep` kalimat usang per fitur + SHA komit dokumen"))

    # G7
    if not git_baru:
        hasil.append(("G7 merge-tree vs default", "PERLU-BUKTI",
                      f"git {ver} < 2.38 tidak mendukung `merge-tree --write-tree`; perbarui Git atau uji merge di worktree sementara"))
    else:
        kode, out = git("merge-tree", "--write-tree", "--name-only", basis, cabang, boleh_gagal=True)
        hasil.append(("G7 merge-tree vs default", "LULUS" if kode == 0 else "GAGAL",
                      f"bersih tanpa konflik terhadap {basis}" if kode == 0 else f"konflik terhadap {basis}: {out[:300]}"))

    # G8
    if a.offline:
        hasil.append(("G8 default branch di remote", "PERLU-BUKTI", "--offline: jalankan `git ls-remote --symref "
                      f"{a.remote} HEAD` saat ada jaringan"))
    else:
        kode, out = git("ls-remote", "--symref", a.remote, "HEAD", boleh_gagal=True)
        m = re.search(r"ref:\s+refs/heads/(\S+)\s+HEAD", out)
        if kode != 0 or not m:
            hasil.append(("G8 default branch di remote", "GAGAL",
                          "remote belum punya default branch / tidak terjangkau; User mem-push default branch dulu"))
        elif m.group(1) != a.default:
            hasil.append(("G8 default branch di remote", "GAGAL",
                          f"remote menunjuk `{m.group(1)}`, catatan `{a.default}`; User mengganti di pengaturan repositori"))
        else:
            hasil.append(("G8 default branch di remote", "LULUS", f"remote HEAD -> {m.group(1)}"))

    # G9 review AI seluruh diff cabang (praktik tim besar: setiap PR direview AI; AgentForge 1.4.0)
    _, sha_penuh = git("rev-parse", cabang, boleh_gagal=True)
    hasil.append(periksa_review(a.review, sha_penuh.strip()))

    waktu = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    _, sha = git("rev-parse", "--short", cabang)
    baris = [f"# Laporan gerbang push - {cabang} @ {sha} - {waktu}", "",
             f"Perintah: python tools/cek_gerbang_push.py --default {a.default} --remote {a.remote}"
             + (f" --hasil-tes {a.hasil_tes}" if a.hasil_tes else "") + (f" --review {a.review}" if a.review else "")
             + (" --offline" if a.offline else ""), "",
             "| Gerbang | Status | Catatan |", "|---|---|---|"]
    baris += [f"| {g} | {s} | {c.replace('|', '/')} |" for g, s, c in hasil]
    Path("logs").mkdir(exist_ok=True)
    laporan = Path("logs") / f"gerbang_push_{cabang.replace('/', '_')}_{waktu}.md"
    laporan.write_text("\n".join(baris) + "\n", encoding="utf-8")

    for g, s, c in hasil:
        print(f"{s:<12} {g:<28} {c}")
    gagal = [g for g, s, _ in hasil if s == "GAGAL"]
    g3 = next(s for g, s, _ in hasil if g.startswith("G3"))
    print(f"Basis pembanding: {basis}" + (" (offline: tanpa fetch, memakai ref remote-tracking terakhir)"
                                          if a.offline and basis != a.default else ""))
    print(f"\nLaporan: {laporan}")
    if gagal:
        print("HASIL: BERHENTI - gerbang gagal: " + ", ".join(gagal) + ". DILARANG push (36B butir 2).")
        return 1
    if g3 != "LULUS":
        print("HASIL: BELUM SIAP - bukti regresi (G3) belum ada. Jangan menawarkan push.")
        return 1
    tinjau = [g for g, s, _ in hasil if s in ("PERLU-TINJAU", "PERLU-BUKTI") and not g.startswith("G3")]
    print("HASIL: tidak ada gerbang mesin yang GAGAL. Lengkapi dulu: " + ", ".join(tinjau)
          + ". Setelah itu baru tawarkan push dan tunggu kata \"push\" dari User.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
