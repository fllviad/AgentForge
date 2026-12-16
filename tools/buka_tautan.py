#!/usr/bin/env python3
"""Buka tautan compare/PR di peramban bawaan User (AGENTS.md 36B butir 5). Hanya pustaka standar.

Pakai:
    python tools/buka_tautan.py logs/pr_url_<id>.txt      (berkas berisi satu URL)
    python tools/buka_tautan.py "<url>"
    python tools/buka_tautan.py --uji

Hanya URL forge yang dikenal dengan jalur compare/PR yang dibuka (github.com, gitlab.com, bitbucket.org;
jalur berisi /compare/, /pull/, /merge_requests/, /pull-requests/). Selain itu ditolak, supaya alat ini
tidak bisa dipakai membuka alamat sembarang. Alat ini diizinkan di `.claude/settings.json`, sehingga langkah
buka tautan tidak tersendat pengklasifikasi izin mode otomatis. Bila tetap gagal: agent TIDAK mencoba ulang dan
TIDAK memanggil peramban langsung; ia memberi jalur `logs/buka_pr_<id>.html` dan tautan polos di chat.
"""
from __future__ import annotations

import re
import sys
import webbrowser
from pathlib import Path
from urllib.parse import urlparse

HOST_DIKENAL = {"github.com", "gitlab.com", "bitbucket.org"}
JALUR_PR = re.compile(r"/(compare|pull|merge_requests|pull-requests)(/|$)")


def url_sah(url: str) -> bool:
    if any(c in url for c in "\r\n\t ") or len(url) > 8000:
        return False
    u = urlparse(url)
    return u.scheme == "https" and (u.hostname or "").lower() in HOST_DIKENAL and not u.username \
        and not u.password and u.port is None and bool(JALUR_PR.search(u.path))


def ambil_url(arg: str) -> str:
    p = Path(arg)
    if not arg.startswith("https://") and p.is_file():
        return p.read_text(encoding="utf-8").strip()
    return arg.strip()


def uji() -> int:
    kasus = [
        ("https://github.com/a/b/compare/main...sprint/s7?expand=1&title=x", True),
        ("https://github.com/a/b/pull/12", True),
        ("https://gitlab.com/a/b/-/merge_requests/new", True),
        ("http://github.com/a/b/compare/x", False),
        ("https://evil.com/a/b/compare/x", False),
        ("https://github.com.evil.com/a/b/compare/x", False),
        ("https://user:pw@github.com/a/b/compare/x", False),
        ("https://github.com/a/b/settings", False),
        ("https://github.com/a/b/compare/x\nhttps://evil.com", False),
        ("file:///etc/passwd", False),
    ]
    gagal = 0
    for url, harap in kasus:
        ok = url_sah(url) == harap
        gagal += not ok
        print(f"{'LULUS' if ok else 'GAGAL'}  {url[:70]!r} -> {harap}")
    print(f"\nRINGKASAN: {len(kasus) - gagal}/{len(kasus)} kasus sesuai harapan.")
    return 1 if gagal else 0


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    if sys.argv[1] == "--uji":
        return uji()
    url = ambil_url(sys.argv[1])
    if not url_sah(url):
        print("DITOLAK: bukan tautan compare/PR forge yang dikenal (https, github.com/gitlab.com/bitbucket.org).")
        return 1
    if not webbrowser.open(url, new=2):
        print(f"Peramban tidak bisa dibuka otomatis. Buka manual: {url}")
        return 1
    print(f"Dibuka di peramban bawaan: {url[:120]}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
