#!/usr/bin/env python3
"""Cek lapis 3: apakah default branch di GitHub benar-benar terproteksi di server (AgentForge 1.0).

BACA-SAJA. Hanya memanggil `gh api` dengan metode GET; tidak mengubah pengaturan repositori
(AGENTS.md 36B: pengaturan repositori = tugas User). Dipakai untuk T014 dan gerbang Sprint 0 setelah remote dibuat.

Pemakaian:
  python tools/cek_proteksi_branch.py               # remote `origin`, default branch dari tools/default-branch atau main
  python tools/cek_proteksi_branch.py --branch master --remote origin
  python tools/cek_proteksi_branch.py --uji         # uji mandiri logika (tanpa jaringan)

Yang diperiksa (ruleset ATAU proteksi branch klasik):
  - wajib Pull Request (ruleset `pull_request` / klasik `required_pull_request_reviews`)
  - blokir force push (ruleset `non_fast_forward` / klasik `allow_force_pushes` = false)
  - larang hapus branch (ruleset `deletion` / klasik `allow_deletions` = false)
  - tanpa jalan pintas admin/pemilik (ruleset: `current_user_can_bypass` = never; klasik: `enforce_admins` aktif)
  - status CI wajib (ruleset `required_status_checks` / klasik `required_status_checks`) -> SARAN bila CI sudah ada

Catatan paket GitHub: ruleset dan proteksi branch tersedia untuk repo PUBLIK di GitHub Free, dan untuk repo
PRIVAT hanya di GitHub Pro/Team/Enterprise. Repo privat di paket Free -> lapis 3 tidak tersedia; skrip
melaporkannya sebagai RISIKO TERBUKA agar User memutuskan (upgrade Pro, atau terima risiko dan catat di ADR).
Exit: 0 = LULUS, 1 = BELUM LULUS / tidak bisa dicek, 2 = galat pemakaian.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WAJIB = {"pull_request": "wajib Pull Request", "non_fast_forward": "blokir force push",
         "deletion": "larang hapus default branch",
         "tanpa_bypass": "aturan juga berlaku untuk admin/pemilik (agent memakai kredensial pemilik)"}


def owner_repo(url: str) -> tuple[str, str] | None:
    m = re.search(r"github\.com[:/]+([^/\s]+)/([^/\s]+?)(?:\.git)?/?$", url.strip())
    return (m.group(1), m.group(2)) if m else None


def nilai_ruleset(rules: list) -> set[str]:
    return {r.get("type") for r in rules if isinstance(r, dict)}


def id_ruleset(rules: list) -> set:
    return {r.get("ruleset_id") for r in rules if isinstance(r, dict) and r.get("ruleset_id") is not None}


def bypass_aman(detail_ruleset: list) -> bool:
    """True bila User yang menjalankan TIDAK bisa melewati satu pun ruleset (current_user_can_bypass == never)."""
    return bool(detail_ruleset) and all(d.get("current_user_can_bypass") == "never" for d in detail_ruleset)


def nilai_klasik(prot: dict) -> set[str]:
    ada = set()
    if prot.get("required_pull_request_reviews"):
        ada.add("pull_request")
    if not (prot.get("allow_force_pushes") or {}).get("enabled", False):
        ada.add("non_fast_forward")
    if not (prot.get("allow_deletions") or {}).get("enabled", False):
        ada.add("deletion")
    if prot.get("required_status_checks"):
        ada.add("required_status_checks")
    # enforce_admins false (bawaan) = admin/pemilik melewati wajib-PR; agent memakai kredensial pemilik (review 4, S5)
    if (prot.get("enforce_admins") or {}).get("enabled") is True:
        ada.add("tanpa_bypass")
    return ada


def gh_get(path: str) -> tuple[int, str]:
    r = subprocess.run(["gh", "api", "--method", "GET", path], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=60)
    return r.returncode, (r.stdout if r.returncode == 0 else r.stderr)


def laporan(ada: set[str], sumber: str) -> int:
    kurang = [v for k, v in WAJIB.items() if k not in ada]
    print(f"Sumber aturan: {sumber}")
    for k, v in WAJIB.items():
        print(f"  [{'ADA' if k in ada else 'TIDAK ADA'}] {v}")
    print(f"  [{'ADA' if 'required_status_checks' in ada else 'SARAN'}] status CI wajib hijau (pasang begitu CI ada)")
    if kurang:
        print("HASIL: BELUM LULUS - lapis 3 belum lengkap: " + ", ".join(kurang))
        return 1
    print("HASIL: LULUS - default branch terproteksi di server.")
    return 0


def evaluasi(o: str, n: str, branch: str, get=None):
    get = get or gh_get
    # Ruleset dan proteksi klasik dinilai TERPISAH: LULUS bila salah satu sumber lengkap sendirian, termasuk
    # "tanpa bypass" pada sumber yang sama (review 5, N3b).
    hasil_sumber: list[tuple[str, set]] = []
    gagal_ambil = False
    kode, out = get(f"repos/{o}/{n}/rules/branches/{branch}")
    if kode == 0:
        rules = json.loads(out or "[]")
        ada_r = nilai_ruleset(rules)
        ids = id_ruleset(rules)
        detail = []
        for rid in sorted(ids):
            k_r, o_r = get(f"repos/{o}/{n}/rulesets/{rid}")
            if k_r == 0:
                detail.append(json.loads(o_r))
        # Semua ruleset harus terbaca; satu saja gagal = tidak bisa dipastikan aman (review 5, N3a)
        if ids and len(detail) != len(ids):
            gagal_ambil = True
        elif bypass_aman(detail):
            ada_r.add("tanpa_bypass")
        hasil_sumber.append(("ruleset", ada_r))
    kode2, out2 = get(f"repos/{o}/{n}/branches/{branch}/protection")
    if kode2 == 0:
        hasil_sumber.append(("proteksi klasik", nilai_klasik(json.loads(out2))))
    if not hasil_sumber:
        return "TIDAK_BISA", "", set(), out.strip()[:300]
    lengkap = [(nm, a) for nm, a in hasil_sumber if set(WAJIB) <= a]
    nama_sumber, ada = lengkap[0] if lengkap else max(hasil_sumber, key=lambda x: len(x[1] & set(WAJIB)))
    if not lengkap and gagal_ambil:
        return "TIDAK_BISA", nama_sumber, ada, ("detail sebagian ruleset gagal dibaca (izin/rate limit); status "
                                                 "bypass tidak bisa dipastikan. Ulangi, atau kirim tangkapan layar.")
    return ("LULUS" if lengkap else "BELUM"), nama_sumber, ada, ""


def uji() -> int:
    cek = [
        owner_repo("git@github.com:budi/toko.git") == ("budi", "toko"),
        owner_repo("https://github.com/budi/toko") == ("budi", "toko"),
        owner_repo("https://gitlab.com/budi/toko.git") is None,
        nilai_ruleset([{"type": "pull_request"}, {"type": "deletion"}, {"type": "non_fast_forward"}]) == {"pull_request", "deletion", "non_fast_forward"},
        nilai_klasik({"allow_force_pushes": {"enabled": True}, "allow_deletions": {"enabled": False}}) == {"deletion"},
        nilai_klasik({"required_pull_request_reviews": {}, "allow_force_pushes": {"enabled": False},
                      "allow_deletions": {"enabled": False}}) == {"non_fast_forward", "deletion"},
        nilai_klasik({"required_pull_request_reviews": {"x": 1}}) == {"pull_request", "non_fast_forward", "deletion"},
        nilai_klasik({"required_pull_request_reviews": {"x": 1}, "enforce_admins": {"enabled": True}}) >= set(WAJIB),
        bypass_aman([{"current_user_can_bypass": "never"}, {"current_user_can_bypass": "never"}]),
        not bypass_aman([{"current_user_can_bypass": "never"}, {"current_user_can_bypass": "always"}]),
        not bypass_aman([]),
        id_ruleset([{"type": "deletion", "ruleset_id": 7}, {"type": "pull_request", "ruleset_id": 7}]) == {7},
    ]
    def palsu(peta):
        return lambda path: (0, json.dumps(peta[path])) if path in peta else (1, "404")
    rb = "repos/o/r/rules/branches/main"
    aturan = [{"type": x, "ruleset_id": 1} for x in ("pull_request", "non_fast_forward", "deletion")]
    cek += [
        evaluasi("o", "r", "main", palsu({rb: aturan, "repos/o/r/rulesets/1": {"current_user_can_bypass": "never"}}))[0] == "LULUS",
        evaluasi("o", "r", "main", palsu({rb: aturan, "repos/o/r/rulesets/1": {"current_user_can_bypass": "always"}}))[0] == "BELUM",
        evaluasi("o", "r", "main", palsu({rb: aturan}))[0] == "TIDAK_BISA",
        evaluasi("o", "r", "main", palsu({rb: aturan, "repos/o/r/rulesets/1": {"current_user_can_bypass": "always"},
                                         "repos/o/r/branches/main/protection": {"enforce_admins": {"enabled": True},
                                         "allow_force_pushes": {"enabled": False}, "allow_deletions": {"enabled": False}}}))[0] == "BELUM",
        evaluasi("o", "r", "main", palsu({rb: [], "repos/o/r/branches/main/protection": {
            "required_pull_request_reviews": {}, "enforce_admins": {"enabled": True},
            "allow_force_pushes": {"enabled": False}, "allow_deletions": {"enabled": False}}}))[0] == "BELUM",
        evaluasi("o", "r", "main", palsu({rb: [], "repos/o/r/branches/main/protection": {
            "required_pull_request_reviews": {"required_approving_review_count": 0}, "enforce_admins": {"enabled": True},
            "allow_force_pushes": {"enabled": False}, "allow_deletions": {"enabled": False}}}))[0] == "LULUS",
    ]
    print(f"RINGKASAN: {sum(cek)}/{len(cek)} kasus sesuai harapan.")
    return 0 if all(cek) else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--branch")
    ap.add_argument("--uji", action="store_true")
    a = ap.parse_args()
    if a.uji:
        return uji()
    branch = a.branch
    if not branch:
        f = ROOT / "tools" / "default-branch"
        branch = f.read_text(encoding="utf-8").strip().splitlines()[0].strip() if f.is_file() else "main"
    r = subprocess.run(["git", "remote", "get-url", a.remote], cwd=ROOT, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"HASIL: BELUM BISA DICEK - remote `{a.remote}` belum ada. Lapis 3 dipasang begitu remote dibuat.")
        return 1
    orr = owner_repo(r.stdout)
    if not orr:
        print("HASIL: BELUM BISA DICEK OTOMATIS - remote bukan GitHub. GitLab: Settings -> Repository -> "
              "Protected branches (Allowed to push: No one; Allowed to merge: Maintainers). Minta tangkapan layar.")
        return 1
    o, n = orr
    tautan = f"https://github.com/{o}/{n}/settings/rules"
    print(f"Repositori: https://github.com/{o}/{n}  | default branch: {branch}")
    print(f"Halaman pengaturan (dibuka User): {tautan}")
    if not shutil.which("gh"):
        print("HASIL: BELUM BISA DICEK - GitHub CLI `gh` tidak terpasang. User buka tautan di atas dan kirim tangkapan layar.")
        return 1
    status, nama_sumber, ada, pesan = evaluasi(o, n, branch)
    if status == "TIDAK_BISA":
        print("HASIL: BELUM BISA DICEK - " + pesan)
        return 1
    hasil = laporan(ada, nama_sumber)
    if hasil != 0:
        kode3, out3 = gh_get(f"repos/{o}/{n}")
        if kode3 == 0 and json.loads(out3).get("private"):
            print("CATATAN: repo PRIVAT. Di paket GitHub Free, ruleset/proteksi branch untuk repo privat tidak "
                  "tersedia (perlu GitHub Pro/Team). User memutuskan: upgrade, atau terima risiko dan catat di ADR "
                  "(lapis 1-2 tetap aktif). Ini RISIKO TERBUKA, bukan lulus.")
    return hasil

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
