#!/usr/bin/env python3
"""CONTOH pagar tambahan proyek (AgentForge 1.0). Salin ke `.claude/hooks/pagar_proyek.py` HANYA atas ACC User.

Kontrak (dijalankan oleh guard_bash.py, juga di Antigravity lewat guard_antigravity.py):
- Masukan stdin: payload hook + `keputusan_kit` (daftar {jenis, kode, alasan}). DENY kit selalu menang;
  berkas ini tetap dipanggil supaya larangan proyek ikut tampil di pesannya. Jadi jangan berefek samping (mis. mencatat isi perintah).
- Keluaran: exit 2 = tolak (alasan di stderr); exit 0 + stdout kosong = tidak menambah apa pun;
  exit 0 + JSON {"tambah": [{"jenis": "deny"|"ask", "alasan": "..."}], "penanda": "allow-ssh-bacasaja"}.
- Penanda hanya dihormati bila SEMUA keputusan tersisa adalah ASK berkode "jarak-jauh" (ssh/scp/sftp).
  Pagar ini tidak bisa melonggarkan aturan lain.
- Alasan penolakan yang punya bentuk aman WAJIB memuat `Boleh: <bentuknya>`; tanpa itu pagar kit menambahkan
  "berhenti dan lapor" di belakangnya.

Pendekatan contoh ini: COCOK PERSIS. Perintah jarak jauh hanya lolos bila teksnya SAMA PERSIS (setelah spasi di
tepi dibuang) dengan satu baris di `.claude/hooks/pagar_proyek_daftar.txt`. Tidak ada penguraian, jadi celah
penguraian (ekspansi, pemisah tersembunyi, opsi ssh berbahaya) tidak bisa dipakai untuk menyelundupkan perintah.
Isi daftar putih tetap WAJIB mengikuti panduan di modul `platform-claude-code.md` ("Pagar tambahan proyek").
Berkas ini dan daftar putihnya terlindung: Edit/Write = ACC, tulis lewat shell = ditolak.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

DAFTAR = Path(__file__).resolve().parent / "pagar_proyek_daftar.txt"
KARAKTER_TERLARANG = set("\n\r;&|`$<>(){}\\")  # baris berisi karakter ini tidak pernah lolos otomatis


def daftar_putih() -> set[str]:
    if not DAFTAR.is_file():
        return set()
    hasil = set()
    for baris in DAFTAR.read_text(encoding="utf-8").splitlines():
        baris = baris.strip()
        if baris and not baris.startswith("#") and not (set(baris) & KARAKTER_TERLARANG):
            hasil.add(baris)
    return hasil


def main() -> int:
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    cmd = str((data.get("tool_input") or {}).get("command") or "")
    keluaran: dict = {}
    if not (set(cmd) & KARAKTER_TERLARANG) and cmd.strip() in daftar_putih():
        keluaran["penanda"] = "allow-ssh-bacasaja"
    # Contoh larangan tambahan proyek (opsional):
    # keluaran["tambah"] = [{"jenis": "deny", "alasan": "Dilarang <apa>. Boleh: <bentuk aman>."}]
    if keluaran:
        print(json.dumps(keluaran, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
