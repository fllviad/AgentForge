#!/usr/bin/env python3
"""Hook SessionStart (AgentForge 1.7.3): sesudah percakapan diringkas, ingatkan soal /clear. Sejak 1.11.0 juga menampilkan izin sementara
(tools/izin_pagar.py) yang masih terbuka, di sesi mana pun, supaya User ingat menutupnya.

Claude Code memasukkan stdout hook SessionStart ke konteks agent, dan menampilkan `systemMessage` ke User (code.claude.com/docs/en/hooks).
Selalu exit 0; galat apa pun = tidak menampilkan izin.
"""
import json
import sys
import time
from pathlib import Path

CLEAR = ("AgentForge: percakapan ini baru diringkas otomatis. Bila tidak ada pekerjaan latar dan HANDOVER.md sudah "
         "diperbarui, tawarkan /clear ke User (HANDOVER_PROTOCOL 2.5).")


def izin_terbuka() -> str:
    alat = Path(__file__).resolve().parents[2] / "tools" / "izin_pagar.py"
    try:
        modul = type(sys)("izin_pagar")  # dari teks `.py`, sama dengan guard_files.py
        modul.__file__ = str(alat)
        exec(compile(alat.read_bytes(), str(alat), "exec", dont_inherit=True), modul.__dict__)
        sisa = {f: int(i["habis"] - time.time()) // 60 for f, i in modul.baca().items() if modul.berlaku(i)}
    except Exception:  # noqa: BLE001
        return ""
    daftar = "; ".join(f"{f} (sisa {m // 60} jam {m % 60} menit)" for f, m in sisa.items())
    return f'AgentForge: izin sementara berkas aturan masih terbuka di {daftar}. Menutup sekarang: python "{alat}" tutup' if sisa else ""


def main() -> None:
    try:
        sumber = json.loads(sys.stdin.buffer.read()).get("source")
    except (ValueError, AttributeError):
        sumber = "compact"  # masukan tidak terbaca: perilaku sebelum 1.11.0
    clear, izin = CLEAR if sumber == "compact" else "", izin_terbuka()
    if izin:
        print(json.dumps({"systemMessage": izin, "hookSpecificOutput": {
            "hookEventName": "SessionStart", "additionalContext": "\n".join(filter(None, (izin, clear)))}}))
    elif clear:
        print(clear)


if __name__ == "__main__":
    main()
