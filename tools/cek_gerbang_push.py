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
  G3 regresi hijau pada pohon yang sama -> beri --hasil-tes <berkas> buatan `tools/jalankan_regresi.py` (boleh
     diulang; semuanya harus lolos): HEAD sebelum = sesudah tes, pohon bersih saat mulai dan selesai, exit code 0, dan
     SHA tes = ujung cabang. SHA lain dihitung pohon yang sama HANYA bila ia leluhur ujung cabang dan semua berkas yang
     berubah di antaranya (termasuk yang dihapus atau diganti nama) adalah dokumen biasa: .md di akar repo atau docs/,
     bukan AGENTS.md, CLAUDE.md, GEMINI.md, .agents/, .claude/, dan tidak terdaftar di docs/PROJECT.md pada baris
     `Dokumen yang dibaca kode: <jalur atau glob, dipisah koma>` (1.7.1). Log buatan tangan ditolak. Bila docs/PROJECT.md
     memuat `Perintah regresi: <perintah>`, G3 mengingatkan bila perintah itu tidak ada buktinya (1.7.2; tidak menggagalkan).
     Sejak 1.7.3 bukti lama juga tetap sah bila tambahannya hanya CI (.github/), berkas tes (tests/ di akar, test_*.py,
     *.test.*, *.spec.*), atau berkas kit, ASAL ada bukti hijau di SHA ujung dari penjalan tes (pytest, unittest, vitest,
     jest, playwright, node --test, npm test) atas tiap tes yang berubah atau foldernya, tanpa opsi penyaring (-k, --ignore),
     dan uji kit untuk berkas kit yang berubah. Berkas lain = regresi penuh di ujung.
     Bukti lama yang SHA-nya tidak sah lagi diabaikan bila di ujung ada bukti hijau dari perintah yang sama, atau dari SEMUA perintah di
     `Perintah regresi:`. Bukti merah, pohon kotor, atau rusak tetap menggagalkan. Bila semua bukti jelas sebagian
     (opsi penyaring, atau hanya sebagian berkas tes disebut) = GAGAL, kecuali perintahnya sama dengan `Perintah regresi:`.
  G6 .md tanpa kalimat usang yang menyesatkan -> daftar .md yang berubah ditampilkan; agent melampirkan `git grep` kalimat usang
  G9 review AI seluruh diff cabang (sejak 1.4.0) -> beri --review <berkas> hasil subagen independent-reviewer untuk
     rentang <default>...<cabang>; berkas harus memuat SHA ujung cabang dan baris "VERDICT: LULUS" atau
     "VERDICT: LULUS DENGAN CATATAN". SHA lain (ditulis penuh) diterima bila ia komit cabang ini dan sesudahnya hanya
     dokumen biasa (aturan G3) yang berubah, di luar docs/standards/ dan berkas aturan kit di akar repo kit (1.7.1).
     Praktik tim besar: setiap PR direview AI sebelum User me-merge.

Pemakaian:
  python tools/cek_gerbang_push.py --default main [--remote origin] [--cabang sprint/sprint-1]
         [--hasil-tes logs/regresi.txt ...] [--review logs/review/sprint/HASIL.md] [--offline]
  python tools/cek_gerbang_push.py --uji    (uji mandiri di repo git sementara)
Hasil: ringkasan di layar + laporan logs/gerbang_push_<cabang>_<waktu>.md. Exit 0 hanya bila
semua gerbang mesin LULUS dan G3 punya bukti exit code 0.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKRIP = Path(__file__).resolve()  # yang diuji --uji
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


# Kelompok: menjorok, awalan (butir, judul, nomor, sel tabel), titik dua, batas sel, isi. Penutup tebal/backtick hanya dibuang bila
# berdiri sendiri: `**/emas.md` tetap glob.
_LABEL_DOKUMEN = re.compile(
    r"(\s*)((?:(?:[-*]|#{1,6}|>|\d+[.)]|\[[ xX]\])\s+)+|\|(?:\s*\d+\s*\|)?\s*)?(?:\*{1,2}|_{1,2}|`)?Dokumen yang dibaca kode(?:\*{1,2}|_{1,2}|`)?"
    r"(?:\s\([^)]*\))?\s*(:?)\s*(?:(?:\*{1,2}|_{1,2}|`)(?=\s|\||$))?\s*(\|?)(.*)$", re.IGNORECASE)


def _tanpa_tebal(teks: str) -> str:
    return re.sub(r"^\*\*(?!/)|(?<!/)\*\*$", "", teks)


def _tanpa_catatan(teks: str) -> str:
    """Tanpa keterangan `(..)`; kurung yang lupa ditutup dibiarkan, supaya entri sesudahnya tidak ikut hilang."""
    return re.sub(r"\s\([^)]*\)", "", teks)


def _jalur_di_teks(teks: str) -> list[str]:
    """Potongan yang berbentuk jalur atau glob (dipisah spasi/koma; isi backtick utuh); angka versi dan URL tidak dihitung. Teks
    sesudah `jalur: ` hanya keterangan, kecuali yang jelas dokumen, folder, atau glob."""
    hasil: list[str] = []
    for bagian in re.split(r":(?:\*\*)?\s", _tanpa_catatan(teks)):
        kata = [_tanpa_tebal(k.strip(" `").rstrip(".:;")).rstrip(".:;") for k in re.findall(r"`[^`]+`|[^\s,`|]+", bagian)]
        hasil += [k for k in kata if re.search(r"[./*]", k) and not re.fullmatch(r"[*.\-]*|v?[\d.]+", k) and "://" not in k
                  and (not hasil or re.search(r"\.md$|/$|\*", k, re.I))]
    return hasil


def _pola_dokumen(isi: str) -> list[str]:
    """Entri `Dokumen yang dibaca kode: <jalur atau glob, dipisah koma>` (butir, tebal, backtick, baris tabel, dilipat, atau butir di
    bawahnya). Entri yang tidak berbentuk jalur tetap disimpan, dan label tanpa entri menjadi `(kosong)`, supaya `daftar_salah`
    menyebutnya."""
    pola = []
    baris = isi.splitlines()
    for i, b in enumerate(baris):
        m = _LABEL_DOKUMEN.match(b)
        if not m or not (m[3] or m[4] or "#" in (m[2] or "")):
            continue
        nilai = re.sub(r"<br\s*/?>", ",", _tanpa_catatan(m[5]), flags=re.I).split("|")[0].strip()
        entri, sisa, bebas = [], baris[i + 1:], None
        if nilai:
            while sisa and sisa[0].strip() and not re.match(r"\s*(?:[-*#|>]\s|\|)", sisa[0]) and (  # baris yang dilipat
                    nilai.endswith(",") or (sisa[0][:1].isspace() and _jalur_di_teks(sisa[0]))):
                nilai += "," + _tanpa_catatan(sisa.pop(0).strip())
            isian = re.sub(r"<[^<>]*>", "", nilai)  # placeholder templat
            if not isian.strip(" ,`"):
                continue
            # `Tidak berlaku: <alasan>` (1.7.3): hanya bila alasannya, termasuk isi kurung, tidak menyebut dokumen atau pengecualian
            bebas = re.match(r"[`*\s]*tidak berlaku\b", isian, re.I) and not re.search(
                r"\w\*(?!\*)|\*[/.]|[\w-]\.md\b|\bdocs\b|\bkecuali\b", f"{m[5].split('|')[0]} {isian}", re.I)
            entri = [] if bebas else [_tanpa_tebal(p.strip().strip("` ")).rstrip(".") for p in isian.split(",")]
        for bawah in sisa:
            butir = re.match(r"(\s*)(?:[-*]|\d+[.)])\s+(.*)", bawah)
            if butir and len(butir[1]) <= len(m[1]) and re.match(r"[-*]", m[2] or ""):
                break  # butir setingkat label = label lain
            jalur = _jalur_di_teks(bawah) if butir or (bawah[:1].isspace() and entri) else []
            if nilai and not (butir and len(jalur) == 1 and re.fullmatch(
                    r"[*`]*" + re.escape(jalur[0]) + r"[*`.]*", _tanpa_catatan(butir[2]).strip())):
                if bebas and butir and len(butir[1]) > len(m[1]):  # anak `Tidak berlaku`: `[label:] jalur dokumen` + keterangan apa pun
                    if jalur and re.match(r"(?:[^:]{1,30}:[*\s]*)?[*`]*" + re.escape(jalur[0]), butir[2]) and re.search(
                            r"\w\.md$|\w/$|\*", jalur[0], re.I):
                        entri += jalur
                    continue
                break  # sesudah isi satu baris, hanya butir yang seluruhnya jalur
            if jalur:
                entri += jalur
            elif butir and ":" in butir[2]:
                if not re.search(r":[*`]*\s*$", butir[2]):
                    break  # label lain, mis. `- **CI:** ada`; `- Prompt AI:` = judul kelompok
            elif butir:
                entri.append(butir[2].strip("` ").rstrip("."))
            elif bawah.strip() and not (bawah[:1].isspace() and entri):
                break
        entri = [p.replace("\\", "/").lower() for p in entri if p]
        entri = [p[2:] if p.startswith("./") else p for p in entri]
        if bebas and not entri:
            continue
        pola += [p for p in entri if p not in ("-", "tidak ada", "belum ada")] if entri else ["(kosong)"]
    return pola


def dokumen_dibaca_kode(*rev: str) -> list[str]:
    """Daftar milik proyek di docs/PROJECT.md pada tiap komit; digabung, supaya menghapus baris sesudah tes tidak melonggarkan."""
    hasil = [git("show", f"{r}:docs/PROJECT.md", boleh_gagal=True) for r in rev]
    return [p for kode, isi in hasil if kode == 0 for p in _pola_dokumen(isi)]


def _cocok(j: str, p: str) -> bool:
    return (j.startswith(p.rstrip("/") + "/") or fnmatch.fnmatchcase(j, p) or j == p or fnmatch.fnmatchcase(j, p.replace("**/", ""))
            or ("/" not in p and fnmatch.fnmatchcase(j.split("/")[-1], p)))


def daftar_salah(ujung: str) -> str:
    """Pesan bila entri daftar di komit `ujung` tidak cocok berkas mana pun: salah tulis berarti dokumennya tidak terjaga."""
    kode, isi = git("ls-tree", "-r", "-z", "--name-only", ujung, boleh_gagal=True)
    berkas = isi.lower().split("\0") if kode == 0 else []
    salah = [p for p in dokumen_dibaca_kode(ujung) if not any(_cocok(b, p) for b in berkas)]
    return (f"entri `Dokumen yang dibaca kode:` di docs/PROJECT.md tidak cocok berkas mana pun: {_sebut(salah)}; "
            "tulis jalur atau glob dipisah koma, atau `tidak ada`; `Tidak berlaku: <alasan>` juga boleh, asal alasannya tidak menyebut "
            "jalur, `.md`, `docs`, atau kata \"kecuali\"") if salah else ""


def daftar_terbaca(ujung: str) -> str:
    """Catatan untuk G3/G9 (1.7.2): entri yang benar-benar terbaca, supaya daftar yang ditulis dengan bentuk tidak baku ketahuan."""
    kode, isi = git("show", f"{ujung}:docs/PROJECT.md", boleh_gagal=True)
    if kode != 0 or "dokumen yang dibaca kode" not in isi.lower():
        return ""
    pola = _pola_dokumen(isi)
    if not pola and re.search(  # sengaja kosong, atau placeholder templat
            r"(?i)dokumen yang dibaca kode[^\n]*(?:tidak ada|belum ada|tidak berlaku|<)", isi):
        return ""
    return f"; dokumen yang dibaca kode: {_sebut(pola)}" if pola else (
        "; PERHATIKAN: docs/PROJECT.md menyebut `Dokumen yang dibaca kode` tetapi tidak ada entri yang terbaca; bila seharusnya ada, "
        "tulis `Dokumen yang dibaca kode: <jalur>, <jalur>` di satu baris")


def _hanya_dokumen(jalur: str, dibaca_kode: list[str]) -> bool:
    """.md biasa (akar repo atau docs/): perubahannya tidak mengubah yang dites atau aturan agent."""
    j = jalur.lower()
    bagian = j.split("/")
    return (bagian[-1].endswith(".md") and bagian[-1] not in ("agents.md", "claude.md", "gemini.md")
            and not {".agents", ".claude"} & set(bagian) and (len(bagian) == 1 or bagian[0] == "docs")
            and not any(_cocok(j, p) for p in dibaca_kode))


def berubah_sejak(lama: str, ujung: str) -> list[str] | None:
    """Berkas yang berubah dari `lama` ke `ujung` (yang dihapus dan nama lama ikut); None bila `lama` tidak dikenal, bukan
    leluhur `ujung`, atau git gagal."""
    if git("merge-base", "--is-ancestor", lama, ujung, boleh_gagal=True)[0] != 0:
        return None
    kode, keluaran = git("diff-tree", "-r", "-z", "--name-only", "--no-renames", "--ignore-submodules=none", lama, ujung,
                         boleh_gagal=True)
    return None if kode != 0 else [f for f in keluaran.split("\0") if f]


def _sebut(berkas: list[str]) -> str:
    return ", ".join(berkas[:5]) + (f" (+{len(berkas) - 5} lagi)" if len(berkas) > 5 else "")


# Berkas milik kit di proyek (kelas TIMPA/BANDING banding_kit.py). Alat dan hook ditulis per nama: skrip milik proyek di
# tools/ atau .claude/hooks/ (juga pagar_proyek*, daftar_rahasia_proyek.py, proyek-*.md) tidak ikut = regresi penuh.
_MILIK_KIT = re.compile(
    r"agents\.md|claude\.md|\.agentforge-version|docs/standards/.+|\.agents/(?!rules/proyek-).+|\.claude/(?:agents|skills)/.+|"
    r"\.claude/settings\.json|\.claude/hooks/run_hook\.sh|tools/git-hooks/.+|tools/perintah-cek\.contoh|"
    r"\.claude/hooks/(?:guard_bash|guard_files|stop_check|catat_delegasi|catat_sesi|ingat_clear|ingat_tampilan|test_guards)\.py|"
    r"tools/(?:banding_kit|buat_pdf|buka_tautan|bukti_review|cek_akhir_baris|cek_gerbang_push|cek_kit|cek_pembaruan|"
    r"cek_proteksi_branch|daftar_rahasia|izin_pagar|jalankan_regresi|kandidat_pelajaran|pecah_playbook|pindai_rahasia|"
    r"ringkas_delegasi|siapkan_workspace|sinkron_adapter)\.py")
# Berkas tes (pola sempit): isi tests/ di akar, plus berkas yang namanya sendiri menyebut dirinya tes. Folder `tests` di tempat lain
# bisa berisi halaman aplikasi (src/app/tests/page.tsx): isinya yang tidak bernama tes = regresi penuh.
_NAMA_TES = r"(?:^|/)test_[^/]*\.py$|\.(?:test|spec)\.[cm]?[jt]sx?$"
_PENJALAN_TES = re.compile(
    r"(?:^|[\s/])(?!test_)[\w-]*(?:pytest|unittest|vitest|jest|playwright)(?:\.(?:exe|cmd|py|m?js))?(?=\s|$)|\s--test(?=\s|$)|"
    r"(?:^|[\s/])(?:npm|pnpm|yarn|bun)(?:\.cmd)?\s+(?:run\s+)?test\S*")
# Opsi yang membuat sebagian tes tidak jalan: opsi panjang dikenali dari kata di namanya, di mana pun letaknya; opsi pendek dan
# subperintah `list`/`related` hanya sesudah penjalannya (`python -m pytest` bukan penyaring). Nama yang mirip tetapi tidak menyaring
# dikecualikan di depan. Lalu opsi yang nilainya jalur bukan tes.
_OPSI_SARING = re.compile(
    r"(?i)\s--(?!(?:pass-?with-?no-?tests|forbid-only|(?:no-)?allow-?only|only-rerun|ignore-(?:snapshots|scripts)|max-failures|failed-first|"
    r"coverage\w*|collect-?(?:coverage\w*|in-virtualenv)|doctest-ignore-import-errors)(?:[=\s]|$))(?:co|lf|sw|stepwise|[\w-]*(?:pattern|only|grep|ignore|exclude|skip|deselect|shard|changed|failed|failures|collect|list|"
    r"filter|related|notests|no-tests|fixtures|setup-plan|help|version)[\w-]*)(?=[=\s]|$)")
_OPSI_SARING_PENDEK = re.compile(r"^\s+(?:list|related)(?=\s|$)|\s-[kmtg]\S*")
_OPSI_BERNILAI = re.compile(r"(?:^|\s)(?:-[cpot]|--(?:cov|rootdir|confcutdir|root|dir|config|project|basetemp))\s+\S+")


def _urai_tes(ruas: str) -> tuple[str, bool, list[str]]:
    """(penjalan tes, disaring?, kata sesudahnya) untuk satu ruas perintah; ("", False, []) bila bukan penjalan yang dikenali."""
    m = _PENJALAN_TES.search(ruas)
    if not m:
        return "", False, []
    ekor = ruas[m.end():]
    if "unittest" in m[0]:  # `-p` = pola berkas (menyaring, kecuali pola umum); `-t` = folder akar, bukan nama tes
        saring = re.search(r"\s-k|\s-p(?!\s*test_?\*\.py(?:\s|$))", ekor)
    else:
        saring = _OPSI_SARING_PENDEK.search(ekor)
    if re.search("vitest|playwright", m[0]):  # `vitest run`, `playwright test`: subperintah, bukan jalur
        ekor = re.sub(r"^\s+(?:run|test)(?=\s|$)", "", ekor)
    return m[0].strip(" /"), bool(saring or _OPSI_SARING.search(ruas)), _OPSI_BERNILAI.sub(" ", ekor).split()


def _jalur_dites(perintah: str) -> set[tuple[bool, str]]:
    """(penjalan Python?, jalur) yang diberikan ke penjalan tes tanpa penyaring: `pytest tests` tidak menjalankan *.spec.ts di sana."""
    hasil: set[tuple[bool, str]] = set()
    for ruas in perintah.split("&&"):
        penjalan, saring, kata = _urai_tes(ruas)
        if not saring:
            hasil |= {(bool(re.search("pytest|unittest", penjalan)), re.sub(r"^\./", "", k).rstrip("/")) for k in kata}
    return hasil


# Ruas yang jelas bukan tes: tidak membuat bukti sebagian terhitung penuh (`cd web && npx vitest run a.test.ts`)
_BUKAN_TES = re.compile(
    r"\s*(?:\S*sh(?:\.exe)?\s+-\w*c\s+)?(?:(?:cd|export|echo|true)(?=\s|$)|"
    r"(?:npx\s+|\S*py(?:thon[\d.]*)?(?:\.exe)?\s+-m\s+)?(?:(?:ruff|eslint|tsc|mypy|prettier|black)(?=\s|$)|pip3?\s+install\s)|"
    r"(?:npm|pnpm|yarn|bun)\s+(?:ci|i|add|install|(?:run\s+)?(?:lint|build|typecheck|format))(?=[\s:]|$))")
_BERKAS_TES = _NAMA_TES + r"|_test\.py$"


def _ruas_sebagian(ruas: str, ada: list[str]) -> bool:
    """Penjalan tes yang dikenali dengan penyaring, atau yang hanya diberi berkas tes dan ada tes sebahasa di repo yang tidak disebut."""
    penjalan, saring, kata = _urai_tes(re.split(r"\||\s\d?>", ruas)[0])
    if not re.match(r"pytest|unittest|vitest|jest|playwright|npm|pnpm|yarn|bun|--test", penjalan):
        return False  # tidak dikenali, atau skrip proyek seperti jalankan_pytest.py
    kata = [re.sub(r"^\./|::.*|(?::\d+)+$", "", k) for k in kata]
    if penjalan == "unittest" and "discover" not in kata:  # modul: tests.test_a.Kelas = tests/test_a.py
        kata = [re.sub(r"^((?:\w+\.)*test_\w+)(?:\.[A-Z]\w*(?:\.\w+)?)?$", lambda m: m[1].replace(".", "/") + ".py", k) for k in kata]
    berkas = [k for k in kata if re.search(_BERKAS_TES, k) and not re.search(r"^-|\*", k)]
    # Kata lain = folder atau pola, kecuali nilai opsi (`--reporter verbose`, `-n 4`)
    lain = [k for s, k in zip(["", *kata], kata) if k[:1] != "-" and k not in berkas and not re.match(r"--\w[^=]*$|-[nrW]$", s)]
    if saring or not berkas or lain:
        return saring
    semua = [f for f in ada if re.search(_BERKAS_TES, f) and f.endswith(".py") == berkas[0].endswith(".py")
             and not _MILIK_KIT.fullmatch(f.lower())]
    return not semua or any(not f"/{f}".endswith(tuple(f"/{k}" for k in berkas)) for f in semua)


def _hanya_sebagian(perintah: list[str], ada: list[str]) -> bool:
    """Semua ruas tes di seluruh bukti jelas sebagian; ruas tak dikenali dihitung penuh, ruas bukan tes dan uji kit tidak ikut dihitung."""
    ruas = [r for p in perintah for r in re.split(r"&&|;", _rapi(p)) if r.strip() and not _BUKAN_TES.match(r)
            and (_urai_tes(r)[0] or not any(_MILIK_KIT.fullmatch(k.lower()) for k in r.split()))]
    return bool(ruas) and all(_ruas_sebagian(r, ada) for r in ruas)


def _sudah_dites(f: str, dites: set[tuple[bool, str]]) -> bool:
    """Berkas tes: dirinya atau foldernya; pembantu tes (conftest, data): seluruh tests/. Bahasanya harus cocok dengan penjalannya."""
    bahasa = True if f.lower().endswith(".py") else False if re.search(r"\.[cm]?[jt]sx?$", f.lower()) else None
    jalur = {k for python, k in dites if bahasa in (None, python)} - {"", "."}
    if not re.search(_NAMA_TES, f.lower()):
        return f.split("/")[0] in jalur
    return any(f == k or f.startswith(k + "/") for k in jalur)


def _rapi(perintah: str) -> str:
    return " ".join(re.sub(r"[\"'`]", "", perintah).replace("\\", "/").split())


def periksa_ubahan(ubah: list[str], ujung: str, dibaca: list[str], di_ujung: list[str]) -> tuple[list[str], list[str]]:
    """(berkas yang membatalkan bukti lama, bukti yang belum ada di SHA ujung) untuk berkas yang berubah sesudah tes (1.7.3).
    Dokumen biasa dan CI (.github/) bebas; berkas tes wajib dijalankan (berkasnya atau foldernya) oleh penjalan tes di ujung,
    pembantunya (conftest, data) lewat seluruh tests/; berkas kit wajib uji kit di ujung; selain itu, atau yang didaftarkan proyek sebagai dibaca kode = regresi penuh."""
    kode, isi = git("ls-tree", "-r", "-z", "--name-only", ujung, boleh_gagal=True)
    ada = set(isi.split("\0")) if kode == 0 else set(ubah)
    penuh, tes, kit = [], [], []
    for f in ubah:
        j = f.lower()
        if _hanya_dokumen(f, dibaca):
            continue
        if any(_cocok(j, p) for p in dibaca):
            penuh.append(f)
        elif _MILIK_KIT.fullmatch(j):
            kit.append(f)
        elif j.startswith(".github/"):
            continue
        elif re.search(r"^tests/|" + _NAMA_TES, j):
            tes.append(f)
        else:
            penuh.append(f)
    di_ujung = [p for p in di_ujung if not re.search(r"[|;]", p)]  # `|| true`, `;`, dan pipa bisa menutupi tes yang merah
    dites = {k for p in di_ujung for k in _jalur_dites(p)}
    belum = [f for f in tes if not _sudah_dites(f, dites)]
    if kit:
        wajib = [".claude/hooks/test_guards.py", "tools/git-hooks/test_git_hooks.py", "tools/sinkron_adapter.py --cek",
                 "tools/cek_kit.py"]
        if "PROMPT_PROYEK_BARU.txt" in ada:  # repo kit; proyek memasang rilis jadi (uji kitnya = KIT_UPDATE.md langkah 6)
            if any(f.startswith((".agents/hooks", ".claude/hooks/guard_", "tools/daftar_rahasia")) for f in kit):
                wajib.append(".agents/hooks/test_antigravity.py")
            wajib += [f"{f} --uji" for f in kit if re.fullmatch(r"tools/\w+\.py|\.claude/hooks/stop_check\.py", f)
                      and "--uji" in git("show", f"{ujung}:{f}", boleh_gagal=True)[1]]
        belum += [w for w in wajib  # `x.py --uji` menguji alatnya, bukan menjalankan `x.py` atas proyek
                  if not any(re.search(rf"(?:^|\s)(?:\./)?{re.escape(w)}(?!\s+--uji)(?=\s|$)", p) for p in di_ujung)]
    return penuh, belum


_LABEL_PERINTAH = re.compile(r"(?im)^[ \t>|*_`-]*Perintah regresi[*_`]*(?:[ \t]*\([^)\n]*\))?[*_`]*[ \t]*[:|](?:[*_]+|`(?=\s))?[ \t]*(\S.*?)[ \t]*\|?[ \t]*$")


def perintah_terdaftar(isi: str) -> list[str]:
    """Isi `Perintah regresi:` di docs/PROJECT.md: tiap potongan berbacktick satu perintah; tanpa backtick, seluruh isinya satu perintah."""
    hasil = []
    for nilai in _LABEL_PERINTAH.findall(isi):
        if not re.match(r"[`(]*(?:<|tidak ada|belum ada|-$|[*_]+$)", nilai, re.I):  # kosong, sengaja kosong, atau placeholder templat
            hasil += re.findall(r"`([^`]+)`", nilai) or [nilai]
    return hasil


def _memuat(dipakai: str, terdaftar: str) -> bool:
    # Sesudahnya hanya boleh `&&`: `pytest -q tests/satu.py` bukan `pytest -q`, dan `pytest -q || true` menutupi kegagalan
    return bool(re.search(rf"(?:^|\s){re.escape(_rapi(terdaftar))}(?:\s*&&.*)?$", _rapi(dipakai)))


def catatan_perintah(dipakai: list[str], ujung: str) -> str:
    """Catatan G3 (1.7.2): perintah regresi proyek yang tidak ada buktinya. Hanya mengingatkan."""
    kode, isi = git("show", f"{ujung}:docs/PROJECT.md", boleh_gagal=True)
    daftar = perintah_terdaftar(isi) if kode == 0 else []
    tanpa = [p for p in daftar if not any(_memuat(d, p) for d in dipakai)]
    if tanpa:
        return f"; PERHATIKAN: `Perintah regresi:` di docs/PROJECT.md belum ada buktinya: {_sebut(tanpa)}"
    if not daftar and kode == 0 and re.search(r"(?im)^[ \t>|*_`-]*Perintah regresi[*_`]*(?:[ \t]*\([^)\n]*\))?[*_` \t]*:[*_` \t]*$", isi):
        return "; PERHATIKAN: `Perintah regresi:` di docs/PROJECT.md kosong; tulis perintahnya di baris yang sama"
    return "; sesuai `Perintah regresi:` di docs/PROJECT.md" if daftar else ""


def periksa_regresi(berkas: list[str], ujung: str) -> tuple[str, str, str]:
    """G3: tiap berkas bukti buatan jalankan_regresi.py harus hijau pada pohon yang sama dengan ujung cabang."""
    nama = "G3 regresi hijau"
    pakai = "python tools/jalankan_regresi.py --keluar logs/regresi.txt -- <perintah regresi>"
    if not berkas:
        return (nama, "PERLU-BUKTI", f"jalankan `{pakai}`, lalu beri --hasil-tes logs/regresi.txt")
    try:
        sys.path.insert(0, str(HERE))
        import jalankan_regresi as JR  # noqa: PLC0415 - hanya dibutuhkan bila ada bukti
    except Exception as e:  # noqa: BLE001
        return (nama, "GAGAL", f"tools/jalankan_regresi.py tidak dapat dimuat: {e}")
    lulus, gagal, dipakai, bukti, diabaikan = [], [], [], [], []
    for b in berkas:
        try:
            isi = JR.baca_bukti(Path(b).read_text(encoding="utf-8", errors="replace"))
            perintah = " ".join(map(str, json.loads(isi["perintah"])))
        except OSError:
            gagal.append(f"{b} tidak ada atau tidak terbaca")
            continue
        except (ValueError, TypeError) as e:
            gagal.append(f"{b}: {e}; buat buktinya dengan `{pakai}`")
            continue
        masalah = []
        if isi["exit"] != "0":
            masalah.append(f"exit code {isi['exit']}")
        if isi["sha-sesudah"] != isi["sha-sebelum"]:
            masalah.append("HEAD berubah saat tes berjalan")
        for saat, kunci in (("mulai", "pohon-sebelum"), ("selesai", "pohon-sesudah")):
            if isi[kunci] != "bersih":
                masalah.append(f"pohon kerja {isi[kunci]} saat {saat}")
        bukti.append((b, isi, perintah, masalah))
    # Hanya bukti hijau yang SHA-nya persis ujung cabang yang boleh menutup perubahan sesudah bukti lama
    di_ujung = [_rapi(p) for _, isi, p, masalah in bukti if not masalah and isi["sha-sebelum"] == ujung]
    terdaftar = perintah_terdaftar(git("show", f"{ujung}:docs/PROJECT.md", boleh_gagal=True)[1])
    for b, isi, perintah, masalah in bukti:
        tes, sama, rusak = isi["sha-sebelum"], "SHA = ujung cabang", bool(masalah)
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", tes) or not ujung:
            masalah.append("SHA tes atau ujung cabang tidak bisa dipastikan")
        elif tes != ujung:
            ubah = berubah_sejak(tes, ujung)
            dibaca = dokumen_dibaca_kode(tes, ujung)
            penuh, belum = periksa_ubahan(ubah, ujung, dibaca, di_ujung) if ubah is not None else ([], [])
            lain = [f for f in ubah or [] if not _hanya_dokumen(f, dibaca)]
            if ubah is None:
                masalah.append(f"SHA tes {tes[:12]} bukan leluhur ujung cabang {ujung[:12]}")
            elif penuh:
                masalah.append(f"dites di {tes[:12]}, ujung {ujung[:12]}; berubah sesudah tes: {_sebut(penuh)}")
            elif belum:
                masalah.append(f"dites di {tes[:12]}, ujung {ujung[:12]}; berubah sesudah tes: {_sebut(lain)}; belum ada "
                               f"bukti hijau di SHA ujung untuk: {', '.join(belum)} (tes dihitung bila dijalankan pytest, unittest, vitest, "
                               "jest, playwright, node --test, atau npm test sesuai bahasanya, dengan jalur dari akar repo (conftest dan data "
                               "tes: seluruh tests/), tanpa penyaring, `;`, pipa, atau penutup kegagalan)")
            elif daftar_salah(ujung):
                masalah.append(daftar_salah(ujung))
            else:
                apa = ("dokumen, tes, CI, atau berkas kit" if lain else "dokumen biasa")
                sama = (f"SHA tes {tes[:12]} leluhur ujung {ujung[:12]}; sesudahnya hanya {apa} "
                        f"({len(ubah)} berkas), dihitung pohon yang sama")
            # Hanya SHA-nya yang lama, dan di ujung hijau: perintah yang sama, atau semua yang terdaftar (`npm test` tidak menggantikan `pytest`)
            if masalah and not rusak and (_rapi(perintah) in di_ujung or terdaftar and all(any(_memuat(d, p) for d in di_ujung) for p in terdaftar)):
                diabaikan.append(f"{b} ({masalah[0]})")
                continue
        ringkas = "".join(c if c.isprintable() else "?" for c in perintah)[:80]
        if masalah:
            gagal.append(f"{b}: {'; '.join(masalah)}")
        else:
            lulus.append(f"{b} (`{ringkas}`, exit code 0, {sama})")
            dipakai.append(perintah)
    if gagal:
        kurang = [p for p in terdaftar if not any(_memuat(d, p) for d in di_ujung)]
        saran = "" if not di_ujung else f" Belum hijau di ujung cabang: {_sebut(kurang)}" if kurang else (
            " Bila tes penuh sudah hijau di ujung cabang, jangan sertakan bukti lama untuk tes yang sama")
        return (nama, "GAGAL", " | ".join(gagal) + ". Komit dulu, lalu jalankan ulang tes." + saran)
    ada = git("ls-tree", "-r", "-z", "--name-only", ujung, boleh_gagal=True)[1].split("\0")
    if not any(_memuat(d, p) for d in dipakai for p in terdaftar) and _hanya_sebagian(dipakai, ada):
        return (nama, "GAGAL", f"hanya tes sebagian ({_sebut([_rapi(d)[-80:] for d in dipakai])}); beri juga bukti tes penuh. Bila itu memang tes "
                "penuh proyek, tulis perintahnya persis di `Perintah regresi:` docs/PROJECT.md")
    lewat = f"; diabaikan karena SHA-nya lama: {', '.join(diabaikan)}" if diabaikan else ""
    return (nama, "LULUS", "; ".join(lulus) + lewat + catatan_perintah(dipakai, ujung) + daftar_terbaca(ujung))


def _review_lama(isi: str, ujung: str, basis: str) -> tuple[str, str]:
    """(SHA yang direview, "") bila sesudahnya hanya dokumen biasa yang bukan aturan agent; selain itu ("", alasan)."""
    alasan = ""
    # Hanya SHA di baris lingkup: SHA lain di laporan (mis. "komit x tidak diperiksa") bukan yang direview
    lingkup = "\n".join(re.findall(r"(?im)^\W*(?:Lingkup|SHA|Rentang)\b.*$", isi))
    for lama in dict.fromkeys(re.findall(r"(?<![0-9a-f])(?:[0-9a-f]{64}|[0-9a-f]{40})(?![0-9a-f])", lingkup)):
        # Harus komit milik cabang ini: SHA basis rentang juga tertulis di hasil review, tetapi bukan yang direview
        if git("merge-base", "--is-ancestor", lama, basis, boleh_gagal=True)[0] != 1:
            continue
        ubah = berubah_sejak(lama, ujung)
        if ubah is None:
            continue
        dibaca = dokumen_dibaca_kode(lama, ujung)
        # Aturan kit di luar daftar G3 (docs/standards/ di proyek; berkas akar di kit) tetap butuh review
        lain = [f for f in ubah if not _hanya_dokumen(f, dibaca) or f.lower().startswith("docs/standards/")
                or f.lower() in ("kit_update.md", "handover_protocol.md", "essential_stack.md")]
        if not lain:
            salah = daftar_salah(ujung)
            return ("", f" ({salah})") if salah else (lama, "")
        alasan = f" (berubah sesudah {lama[:12]}: {_sebut(lain)})"
    return "", alasan


def periksa_review(berkas: str, sha: str, basis: str) -> tuple[str, str, str]:
    """G9: hasil review independen harus berverdict lulus untuk SHA ujung cabang, atau untuk SHA lama yang sesudahnya hanya
    dokumen biasa (`_review_lama`)."""
    nama = "G9 review AI seluruh diff"
    if not berkas:
        return (nama, "PERLU-BUKTI", "jalankan /review-independen untuk <default>...<cabang>, lalu beri --review <berkas>")
    p = Path(berkas)
    if not p.is_file():
        return (nama, "GAGAL", f"{berkas} tidak ada")
    isi = p.read_text(encoding="utf-8", errors="replace")
    untuk = sha[:12]
    if not sha or (sha not in isi and sha[:12] not in isi):
        lama, alasan = _review_lama(isi, sha, basis) if sha else ("", "")
        if not lama:
            return (nama, "GAGAL", f"review bukan untuk ujung cabang {sha[:12]}{alasan}; ulangi review setelah komit terakhir")
        untuk = f"{lama[:12]}, sesudahnya hanya dokumen biasa sampai ujung {sha[:12]}{daftar_terbaca(sha)}"
    m = re.findall(r"^\s*VERDICT:\s*(LULUS DENGAN CATATAN|LULUS|TIDAK LULUS|TIDAK DAPAT DIVERIFIKASI)", isi, re.MULTILINE)
    if not m:
        return (nama, "GAGAL", f"{berkas} tidak memuat baris VERDICT")
    if m[-1] in ("LULUS", "LULUS DENGAN CATATAN"):
        return (nama, "LULUS", f"{m[-1]} untuk {untuk} ({berkas})")
    return (nama, "GAGAL", f"VERDICT {m[-1]}; perbaiki temuan lalu review ulang")

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--default", default="", help="nama default branch sesuai docs/PROJECT.md (wajib)")
    ap.add_argument("--remote", default="origin")
    ap.add_argument("--cabang", default="")
    ap.add_argument("--hasil-tes", action="append", default=[], help="bukti dari jalankan_regresi.py; boleh diulang")
    ap.add_argument("--uji", action="store_true", help="uji mandiri")
    ap.add_argument("--offline", action="store_true", help="lewati G8 (tidak ada jaringan); G8 jadi PERLU-BUKTI")
    ap.add_argument("--review", default="", help="hasil review independen seluruh diff cabang (G9)")
    a = ap.parse_args()
    if a.uji:
        return _uji()
    if not a.default:
        ap.error("--default wajib")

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
        DR = type(sys)("daftar_rahasia")  # dari teks `.py`, bukan import: `.pyc` tidak ikut dijalankan (1.11.0)
        DR.__file__ = str(HERE / "daftar_rahasia.py")
        try:
            exec(compile(Path(DR.__file__).read_bytes(), DR.__file__, "exec", dont_inherit=True), DR.__dict__)
        except Exception as e:  # noqa: BLE001 - mis. tools/daftar_rahasia_proyek.py tidak sah (fail-closed)
            DR = None
            hasil.append(("G2 cakupan berkas", "GAGAL", f"daftar rahasia tidak dapat dimuat: {e}"))
        if DR is not None:
            sampah = [f for f in daftar if any(re.search(p, f) for p in POLA_SAMPAH) or DR.adalah_berkas_rahasia(f)]
            hasil.append(("G2 cakupan berkas", "GAGAL" if sampah else "LULUS",
                          f"{len(daftar)} berkas; mencurigakan: {', '.join(sampah) if sampah else 'tidak ada'}"))

    # G3
    _, ujung = git("rev-parse", "--verify", "--quiet", f"{cabang}^{{commit}}", boleh_gagal=True)
    hasil.append(periksa_regresi(a.hasil_tes, ujung))

    # G4
    # Alat anak mencetak UTF-8 (P9); dibaca UTF-8, bukan cp1252, agar nama berkas non-ASCII tidak membuat gerbang crash.
    # `-I -S` dan baris hasil wajib: pemindai yang berhenti tanpa hasil dengan exit 0 bukan bukti bersih (1.11.0).
    r = subprocess.run([sys.executable, "-I", "-S", str(HERE / "pindai_rahasia.py"), "--range", f"{basis}...{cabang}"],
                       capture_output=True, encoding="utf-8", errors="replace")
    ringkas = (r.stdout.strip() or r.stderr.strip() or "pemindai berhenti tanpa baris hasil").splitlines()[0]
    konfig = [f for f in daftar if re.search(r"(\.ya?ml|\.properties|\.ini|\.toml|\.conf|\.cfg|\.json|"
                                             r"docker-compose[^/]*|\.env\.example)$", f, re.IGNORECASE)]
    if r.returncode != 0 or not ringkas.startswith("PINDAI RAHASIA: bersih"):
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
                  "lampirkan `git grep` kalimat usang yang menyesatkan per fitur + SHA komit dokumen"))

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
    hasil.append(periksa_review(a.review, sha_penuh.strip(), basis))

    waktu = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    _, sha = git("rev-parse", "--short", cabang)
    baris = [f"# Laporan gerbang push - {cabang} @ {sha} - {waktu}", "",
             f"Perintah: python tools/cek_gerbang_push.py --default {a.default} --remote {a.remote}"
             + "".join(f" --hasil-tes {x}" for x in a.hasil_tes) + (f" --review {a.review}" if a.review else "")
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

def _uji() -> int:
    """G3 di repo git sementara, dengan bukti yang dibuat jalankan_regresi.py sungguhan."""
    kasus = []
    alat = HERE / "jalankan_regresi.py"
    with tempfile.TemporaryDirectory() as t:
        r = Path(t)
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="u",
                   GIT_AUTHOR_EMAIL="u@x", GIT_COMMITTER_NAME="u", GIT_COMMITTER_EMAIL="u@x")
        sp = dict(cwd=r, capture_output=True, encoding="utf-8", errors="replace", env=env, timeout=120)

        def sh(*x: str) -> str:
            return subprocess.run(["git", *x], **sp).stdout.strip()

        def tulis(nama: str, isi: str = "x\n") -> None:
            (r / nama).parent.mkdir(parents=True, exist_ok=True)
            (r / nama).write_text(isi, encoding="utf-8", newline="\n")

        def catat(*nama: str) -> None:
            sh("add", "--", *nama)
            p = subprocess.run(["git", "commit", "-q", "-m", "ubah"], **sp)
            if p.returncode:
                raise RuntimeError(f"penyiapan uji: git commit {', '.join(nama)} gagal (exit {p.returncode}): {(p.stderr or p.stdout).strip()}")

        def komit(*nama: str) -> None:
            for n in nama:
                tulis(n, f"{n} baru\n")
            catat(*nama)

        def mulai() -> None:  # cabang sprint/x = basis + satu komit kode; tanpa sisa bukti
            sh("checkout", "-q", "-f", "-B", "sprint/x", "main")
            sh("clean", "-q", "-fdx")
            komit("app.py")

        def tes(nama: str = "logs/regresi.txt", kode: str = "pass") -> None:
            subprocess.run([sys.executable, str(alat), "--keluar", nama, "--", sys.executable, "-c", kode], **sp)

        def gerbang(*bukti: str) -> tuple[int, str]:
            arg = [x for b in (bukti or ("logs/regresi.txt",)) for x in ("--hasil-tes", b)]
            p = subprocess.run([sys.executable, str(SKRIP), "--default", "main", "--offline", "--cabang", "sprint/x",
                                *arg], **sp)
            return p.returncode, next((ln for ln in p.stdout.splitlines() if " G3 " in ln), p.stderr[-300:])

        def cek(label: str, lulus: bool, harus: str = "", bukti: tuple = ()) -> None:
            kode, baris = gerbang(*bukti)
            ok = baris.startswith("LULUS") if lulus else baris.startswith("GAGAL")
            kasus.append((label, ok and (kode == 0) == lulus and harus in baris))

        sh("init", "-q", "-b", "main")
        tulis(".gitignore", "logs/\n")
        tulis("lama.py", "lama\n")
        sh("add", ".gitignore", "lama.py")
        sh("commit", "-q", "-m", "awal")

        mulai(); tes()
        cek("bukti sah: SHA = ujung cabang, pohon bersih, exit 0 -> LULUS", True, "SHA = ujung")
        mulai(); tes(); komit("app2.py")
        cek("SHA lama, lalu kode berubah -> GAGAL", False, "app2.py")
        mulai(); tes(); komit("docs/catatan.md", "README.md")
        cek("SHA lama, sesudahnya hanya .md biasa -> LULUS dan disebut pohon sama", True, "pohon yang sama")
        for berkas in ("AGENTS.md", "CLAUDE.md", "GEMINI.md", ".claude/skills/a/SKILL.md", ".agents/rules/a.md"):
            mulai(); tes(); komit(berkas)
            cek(f"SHA lama, sesudahnya {berkas} berubah -> GAGAL", False, berkas)
        mulai(); tes(); sh("rm", "-q", "lama.py"); sh("commit", "-q", "-m", "hapus"); komit("docs/a.md")
        cek("SHA lama, berkas kode dihapus sesudah tes -> GAGAL", False, "lama.py")
        mulai(); tes(); sh("mv", "lama.py", "lama.md"); sh("commit", "-q", "-m", "ganti nama")
        cek("SHA lama, kode diganti nama jadi .md -> GAGAL (nama lama ikut diperiksa)", False, "lama.py")
        mulai(); tulis("kotor.txt"); tes(); (r / "kotor.txt").unlink()
        cek("pohon kotor saat tes -> GAGAL", False, "kotor")
        mulai(); tes(kode="import sys; sys.exit(1)")
        cek("exit code bukan 0 -> GAGAL", False, "exit code 1")
        mulai(); tulis("logs/regresi.txt", "semua hijau\n[exit code: 0]\n")
        cek("log buatan tangan -> GAGAL dengan petunjuk memakai alat", False, "jalankan_regresi.py")
        mulai(); tes(); tulis("logs/regresi.txt", (r / "logs" / "regresi.txt").read_text(encoding="utf-8").split("=== AGENTFORGE-REGRESI SELESAI")[0] + "[exit code: 0]\n")
        cek("bukti terpotong lalu ditambal tangan -> GAGAL", False, "penutup")
        mulai(); sh("checkout", "-q", "-B", "lain", "main"); komit("lain.py"); tes(); sh("checkout", "-q", "sprint/x")
        cek("bukti dari cabang lain -> GAGAL", False, "bukan leluhur")
        mulai(); (r / "logs").mkdir(exist_ok=True)
        tulis("logs/komit.py", "import subprocess\nsubprocess.run(['git', 'commit', '-q', '--allow-empty', '-m', 'z'], check=True)\n")
        subprocess.run([sys.executable, str(alat), "--", sys.executable, "logs/komit.py"], **sp)
        cek("HEAD berubah saat tes -> GAGAL", False, "HEAD berubah")
        mulai(); tes(); tes("logs/kedua.txt")
        cek("dua --hasil-tes sah -> LULUS", True, "kedua.txt", bukti=("logs/regresi.txt", "logs/kedua.txt"))
        tes("logs/kedua.txt", "import sys; sys.exit(2)")
        cek("salah satu dari dua --hasil-tes gagal -> GAGAL", False, "kedua.txt", bukti=("logs/kedua.txt", "logs/regresi.txt"))
        cek("urutan dibalik (yang gagal terakhir) -> tetap GAGAL", False, "kedua.txt", bukti=("logs/regresi.txt", "logs/kedua.txt"))
        cek("berkas bukti tidak ada -> GAGAL", False, "tidak ada", bukti=("logs/tidak-ada.txt",))

        # Dokumen biasa = .md di akar repo atau docs/, kecuali yang didaftarkan proyek sebagai dibaca kode (1.7.1)
        mulai(); tes(); komit("src/prompt.md")
        cek("SHA lama, .md di luar akar repo dan docs/ berubah -> GAGAL", False, "src/prompt.md")
        baris_daftar = "# Proyek\n- **Dokumen yang dibaca kode:** `docs/prompt/*.md`, docs/emas.md (golden), docs/tes/\n"

        def daftar(isi: str) -> None:
            tulis("docs/PROJECT.md", isi)
            catat("docs/PROJECT.md")

        for berkas in ("docs/prompt/a.md", "docs/emas.md", "docs/tes/dalam/b.md"):
            mulai(); daftar(baris_daftar); tes(); komit(berkas)
            cek(f"dokumen terdaftar sebagai dibaca kode berubah ({berkas}) -> GAGAL", False, berkas)
        ada = ("docs/prompt/a.md", "docs/emas.md", "docs/tes/b.md")
        mulai(); komit(*ada); daftar(baris_daftar); tes(); komit("docs/lain.md")
        cek("dokumen yang tidak terdaftar berubah -> tetap LULUS", True, "pohon yang sama")
        cek("LULUS menyebut entri daftar yang terbaca (1.7.2)", True, "dokumen yang dibaca kode: docs/prompt/*.md, docs/emas.md, docs/tes/")
        mulai(); daftar("# Proyek\nDokumen yang dibaca kode\n- docs/emas.md\n"); tes()
        cek("label ada, entrinya tidak terbaca -> catatan PERHATIKAN (1.7.2)", True, "PERHATIKAN")
        mulai(); daftar("- **Dokumen yang dibaca kode:** tidak ada\n"); tes()
        kasus.append(("daftar sengaja `tidak ada` -> tanpa catatan (1.7.2)", "PERHATIKAN" not in gerbang()[1]))
        mulai(); daftar("- **Dokumen yang dibaca kode:** Tidak berlaku: web statis, tanpa prompt/konten\n"); tes(); komit("docs/lain.md")
        cek("daftar `Tidak berlaku: <alasan>`, lalu dokumen berubah -> LULUS (1.7.3, laporan Sootea)", True, "pohon yang sama")
        kasus.append(("daftar `Tidak berlaku: <alasan>` -> tanpa catatan (1.7.3)", "PERHATIKAN" not in gerbang()[1]))
        mulai(); daftar("- **Dokumen yang dibaca kode:** tidak berlaku untuk web, docs/emas.md\n"); tes(); komit("docs/emas.md")
        cek("`tidak berlaku` yang tetap menyebut jalur: jalurnya dijaga (1.7.3)", False, "berubah sesudah tes: docs/emas.md")
        label ="- **Dokumen yang dibaca kode:** "
        for isi_daftar, terjaga in (("Tidak berlaku: web\n  - docs/emas.md", True), ("tidak berlaku kecuali docs/prompt", True),
                                    ("tidak berlaku (kecuali docs/emas.md)", True), ("Tidak berlaku: aplikasi tidak membaca .md", False),
                                    ("Tidak berlaku: web statis Next.js\n- **CI:** ada", False), ("**Tidak berlaku**: web statis", False)):
            kasus.append((f"daftar `{isi_daftar!r}` {'tetap menghasilkan entri' if terjaga else 'kosong'} (1.7.3)",
                          bool(_pola_dokumen(label + isi_daftar + "\n")) is terjaga))
        # Perintah regresi proyek (1.7.2): hanya catatan, tidak menggagalkan G3
        lengkap, sebagian = f"{sys.executable} -c pass", "belum ada buktinya: npm test"
        mulai(); daftar(f"- **Perintah regresi:** `{lengkap}`\n"); tes()
        cek("bukti memakai perintah regresi proyek -> LULUS, disebut sesuai", True, "sesuai `Perintah regresi:`")
        mulai(); daftar(f"| Perintah regresi | `{lengkap}`, `npm test` |\n"); tes()
        cek("satu dari dua perintah regresi tanpa bukti -> tetap LULUS dengan PERHATIKAN", True, sebagian)
        mulai(); daftar(f"Perintah regresi (lengkap): {lengkap}\n"); tes(kode="pass; pass")
        cek("bukti memakai perintah lain -> tetap LULUS dengan PERHATIKAN", True, "PERHATIKAN: `Perintah regresi:`")
        mulai(); daftar("- **Perintah regresi:**\n  - `npm test`\n"); tes()
        cek("perintah regresi ditulis di bawah label -> tetap LULUS dengan PERHATIKAN", True, "tulis perintahnya di baris yang sama")
        mulai(); daftar("Perintah regresi: <perintah tes lengkap>\n"); tes()
        kasus.append(("perintah regresi masih placeholder -> tanpa catatan", "Perintah regresi" not in gerbang()[1]))
        mulai(); komit(*ada); daftar("Dokumen yang dibaca kode:\n- `docs/emas.md`\n- docs/tes/ (golden)\n- **Lain:** x\n"); tes(); komit("docs/tes/baru.md")
        cek("daftar ditulis sebagai butir di bawah label -> tetap berlaku, GAGAL", False, "docs/tes/baru.md")
        mulai(); komit(*ada); daftar("`Dokumen yang dibaca kode:` docs/emas.md dan docs/tes/\n"); tes(); komit("docs/lain.md")
        cek("entri daftar salah tulis -> GAGAL, entrinya disebut", False, "tidak cocok berkas mana pun: docs/emas.md dan docs/tes/")
        mulai(); daftar(baris_daftar); tes(); daftar("# Proyek\n"); komit("docs/emas.md")
        cek("daftar dihapus sesudah tes -> daftar saat tes tetap berlaku, GAGAL", False, "docs/emas.md")

        # G9: review untuk SHA lama hanya sah bila sesudahnya cuma dokumen biasa dan bukan aturan agent (1.7.1)
        def tinjau(label: str, lulus: bool, harus: str, sha: str, verdict: str = "LULUS", ekor: str = "") -> None:
            tulis("logs/HASIL.md", f"VERDICT: {verdict}\nLingkup yang diperiksa: {sh('rev-parse', 'main')}..{sha}\n{ekor}")
            p = subprocess.run([sys.executable, str(SKRIP), "--default", "main", "--offline", "--cabang", "sprint/x",
                                "--review", "logs/HASIL.md"], **sp)
            baris = next((ln for ln in p.stdout.splitlines() if " G9 " in ln), p.stderr[-300:])
            kasus.append((f"G9: {label}", baris.startswith("LULUS" if lulus else "GAGAL") and harus in baris))

        ujung = lambda: sh("rev-parse", "sprint/x")
        mulai(); tinjau("review untuk ujung persis -> LULUS", True, "LULUS untuk", ujung())
        lama = ujung(); komit("docs/catatan.md", "README.md")
        tinjau("sesudah review hanya dokumen biasa -> LULUS, disebut", True, "hanya dokumen biasa", lama)
        tinjau("sama, tetapi VERDICT TIDAK LULUS -> GAGAL", False, "TIDAK LULUS", lama, "TIDAK LULUS")
        tinjau("SHA tidak dikenal -> GAGAL", False, "bukan untuk ujung", "a" * 40)
        komit("app2.py"); tinjau("kode berubah sesudah review -> GAGAL", False, "app2.py", lama)
        kode = ujung(); komit("docs/sesudah.md")
        tinjau("SHA kode hanya disebut sebagai tidak diperiksa -> GAGAL", False, "app2.py", lama, ekor=f"Yang tidak diperiksa: komit {kode}\n")
        for berkas in ("AGENTS.md", "docs/CLAUDE.md", "GEMINI.md", "KIT_UPDATE.md", "docs/standards/ESSENTIAL_STACK.md", "HANDOVER_PROTOCOL.md",
                       ".agents/rules/proyek-x.md", ".claude/agents/a.md"):
            mulai(); lama = ujung(); komit(berkas)
            tinjau(f"berkas aturan {berkas} berubah sesudah review -> GAGAL", False, berkas, lama)
        mulai(); daftar(baris_daftar); lama = ujung(); komit("docs/emas.md")
        tinjau("dokumen yang dibaca kode berubah sesudah review -> GAGAL", False, "docs/emas.md", lama)
        mulai(); sh("checkout", "-q", "-B", "lain", "main"); komit("lain.py"); lama = sh("rev-parse", "HEAD")
        sh("checkout", "-q", "sprint/x"); tinjau("SHA dari cabang lain -> GAGAL", False, "bukan untuk ujung", lama)
        sh("checkout", "-q", "-B", "sprint/x", "main"); komit("docs/a.md")
        tinjau("cabang hanya dokumen, berkas review hanya memuat SHA basis -> GAGAL", False, "bukan untuk ujung", "b" * 40)

        # G3 (1.7.3 A1/A2): bukti lama tetap sah bila sesudahnya hanya dokumen, tes, CI, atau berkas kit
        def ujung_tes(*arg: str, kode: str = "pass", penjalan: str = "pytest") -> None:
            subprocess.run([sys.executable, str(alat), "--keluar", "logs/ujung.txt", "--", sys.executable, "-c", kode,
                            *penjalan.split(), *arg], **sp)

        def ubah_isi(nama: str, isi: str) -> None:
            tulis(nama, isi)
            catat(nama)

        dua = ("logs/regresi.txt", "logs/ujung.txt")
        belum = "belum ada bukti hijau di SHA ujung untuk: "
        # Bukti lama yang usang di samping tes penuh di ujung, dan bukti sebagian yang berdiri sendiri (1.7.3)
        mulai(); tes(); komit("app2.py"); tes("logs/ujung.txt")
        cek("bukti lama usang + perintah yang sama hijau di ujung -> LULUS, yang lama disebut diabaikan", True, "diabaikan", dua)
        ujung_tes("-q")
        cek("bukti lama usang + perintah lain yang tidak terdaftar di ujung -> GAGAL, pesannya menyebut jalan keluar", False,
            "jangan sertakan bukti lama", dua)
        ujung_tes("-q", "-k", "satu")
        cek("bukti lama usang + bukti sebagian di ujung -> GAGAL", False, "berubah sesudah tes: app2.py", dua)
        mulai(); daftar("Perintah regresi: `pytest -q`\n"); tes(); komit("app2.py"); ujung_tes("-q")
        cek("bukti lama usang + `Perintah regresi:` hijau di ujung -> LULUS, yang lama disebut diabaikan", True, "diabaikan", dua)
        mulai(); daftar("Perintah regresi: `pytest -q`, `npm test`\n"); tes(); komit("app2.py"); ujung_tes("-q")
        cek("dua perintah terdaftar, hanya satu diulang di ujung -> GAGAL, yang kurang disebut", False, "Belum hijau di ujung cabang: npm test", dua)
        mulai(); tes(kode="import sys; sys.exit(1)"); komit("app2.py"); tes("logs/ujung.txt")
        cek("bukti lama merah + tes penuh hijau di ujung -> tetap GAGAL", False, "exit code 1", dua)
        mulai(); komit("tests/test_a.py", "tests/test_b.py"); ujung_tes("tests/test_a.py")
        cek("bukti di ujung hanya satu berkas tes -> GAGAL", False, "hanya tes sebagian", dua[1:])
        komit(".claude/hooks/test_guards.py"); ujung_tes("tests/test_a.py", "tests/test_b.py")
        cek("semua berkas tes proyek disebut, tes milik kit tidak ikut dihitung -> LULUS", True, "SHA = ujung", dua[1:])
        daftar("Perintah regresi: `pytest tests/test_a.py`\n"); ujung_tes("tests/test_a.py")
        cek("perintah yang sama tetapi terdaftar sebagai `Perintah regresi:` -> LULUS", True, "sesuai `Perintah regresi:`", dua[1:])
        mulai(); tes(); komit("test/a.spec.ts"); ujung_tes(penjalan="npx playwright test e2e")
        cek("`test` pada `playwright test e2e` bukan folder test/ -> GAGAL", False, belum + "test/a.spec.ts", dua)
        mulai(); sh("checkout", "-q", "-B", "task/x"); komit("fitur.py"); tes(); sh("checkout", "-q", "sprint/x")
        sh("merge", "-q", "--ff-only", "task/x")
        cek("gabung maju lurus (SHA sama) -> bukti cabang task tetap sah", True, "SHA = ujung")
        mulai(); tes(); komit(".github/workflows/uji.yml", "docs/a.md")
        cek("sesudah tes hanya CI dan dokumen -> LULUS", True, "dokumen, tes, CI, atau berkas kit")
        for berkas in ("tests/test_a.py", "src/test_b.py", "web/a.test.ts", "web/b.spec.tsx"):
            mulai(); tes(); komit(berkas)
            cek(f"tes berubah ({berkas}) tanpa bukti di ujung -> GAGAL", False, belum + berkas)
            ujung_tes(berkas, penjalan="pytest" if berkas.endswith(".py") else "npx vitest run")
            cek(f"tes berubah ({berkas}) dan hijau di ujung -> LULUS", True, "dokumen, tes, CI", dua)
        mulai(); tes(); komit("tests/test_a.py"); ujung_tes("./tests/")
        cek("bukti ujung menyebut folder tesnya -> LULUS", True, "dokumen, tes, CI", dua)
        for perintah in ("ruff check tests", "npx eslint src tests", "ruff check tests && pytest lain", "pytest -q --ignore tests/test_a.py",
                         "pytest tests -k satu", "pytest tests -m cepat", "pytest --collect-only tests", "pytest tests || true",
                         "pytest --cov tests lain", "npm run lint tests", "vitest list tests", "npx playwright test --only-changed tests",
                         "node --test-only --test tests", "node --test --test-name-pattern=satu tests/test_a.py",
                         "npx jest --testPathPattern=b tests", "-m unittest discover -s tests -p test_b*.py"):
            ujung_tes(penjalan=perintah)
            cek(f"bukti ujung `{perintah}` tidak menjalankan tes yang berubah -> GAGAL", False, belum + "tests/test_a.py", dua)
        for perintah in ("-m pytest -q tests", "scripts/jalankan_pytest.py tests/test_a.py", "ruff check src && pytest -x tests",
                         "-m unittest discover -s tests", "pytest -p no:cacheprovider tests"):
            ujung_tes(penjalan=perintah)
            cek(f"bukti ujung `{perintah}` -> LULUS", True, "dokumen, tes, CI", dua)
        ujung_tes(penjalan="npx playwright test tests")
        cek("tes Python berubah, di ujung hanya playwright tests -> GAGAL", False, belum + "tests/test_a.py", dua)
        mulai(); tes(); komit("tests/e2e/a.spec.ts"); ujung_tes("tests")
        cek("tes TypeScript berubah, di ujung hanya pytest tests -> GAGAL", False, belum + "tests/e2e/a.spec.ts", dua)
        for perintah in ("npx vitest run tests", "npm run test:unit -- tests", "node --test tests/e2e/a.spec.ts",
                         "npx playwright test tests --reporter list"):
            ujung_tes(penjalan=perintah)
            cek(f"bukti ujung `{perintah}` untuk tes TypeScript -> LULUS", True, "dokumen, tes, CI", dua)
        mulai(); tes(); komit("tests/conftest.py"); ujung_tes("tests/conftest.py")
        cek("pembantu tes berubah, bukti hanya menyebut dirinya -> GAGAL", False, belum + "tests/conftest.py", dua)
        ujung_tes("tests")
        cek("pembantu tes berubah, seluruh tests/ hijau di ujung -> LULUS", True, "dokumen, tes, CI", dua)
        for berkas in ("src/app/tests/page.tsx", "web/templates/tests/daftar.html"):
            mulai(); tes(); komit(berkas); ujung_tes("src", "web")
            cek(f"halaman aplikasi di folder bernama tests ({berkas}) -> tetap regresi penuh", False, f"berubah sesudah tes: {berkas}", dua)
        mulai(); tes(); komit("tests/test_a.py", "tests/test_b.py"); ujung_tes("tests/test_b.py")
        cek("bukti ujung menjalankan tes lain saja -> GAGAL", False, belum + "tests/test_a.py", dua)
        ujung_tes("tests/test_a.py::satu", "tests/test_b.py")
        cek("bukti ujung hanya satu kasus dari berkas tes -> GAGAL", False, belum + "tests/test_a.py", dua)
        ujung_tes("tests", kode="import sys; sys.exit(1)")
        cek("bukti ujung merah -> GAGAL", False, "exit code 1", dua)
        mulai(); tes(); komit("tests/test_a.py"); ubah_isi("app.py", "ubah\n"); ujung_tes("tests")
        cek("kode aplikasi ikut berubah satu berkas -> GAGAL", False, "berubah sesudah tes: app.py", dua)
        mulai(); tes(); komit("api.spec.yaml")
        cek("berkas .spec. yang bukan kode -> tidak dikenali, GAGAL", False, "api.spec.yaml")
        mulai(); tes(); (r / "tests").mkdir(); sh("mv", "lama.py", "tests/lama.py"); sh("commit", "-q", "-m", "pindah"); ujung_tes("tests")
        cek("kode dipindah ke folder tes -> GAGAL (nama lama ikut diperiksa)", False, "lama.py", dua)
        mulai(); komit("tests/test_a.py"); tes(); sh("rm", "-q", "tests/test_a.py"); sh("commit", "-q", "-m", "hapus")
        cek("berkas tes dihapus sesudah tes tanpa bukti di ujung -> GAGAL", False, belum + "tests/test_a.py")
        ujung_tes("tests")
        cek("berkas tes dihapus, foldernya hijau di ujung -> LULUS", True, "dokumen, tes, CI", dua)
        mulai(); komit("tests/bantu.py"); tes(); sh("rm", "-q", "tests/bantu.py"); sh("commit", "-q", "-m", "hapus")
        cek("pembantu tes dihapus sesudah tes -> foldernya wajib dites di ujung", False, belum + "tests/bantu.py")
        mulai(); komit("tests/emas.json"); daftar("Dokumen yang dibaca kode: tests/emas.json\n"); tes()
        ubah_isi("tests/emas.json", "lain\n"); ujung_tes("tests")
        cek("berkas yang didaftarkan dibaca kode -> GAGAL walau di folder tes", False, "tests/emas.json", dua)

        uji_kit = (".claude/hooks/test_guards.py", "tools/git-hooks/test_git_hooks.py", "tools/sinkron_adapter.py", "--cek",
                   "tools/cek_kit.py")
        for berkas in ("AGENTS.md", ".claude/skills/a/SKILL.md", ".claude/settings.json", "tools/git-hooks/pre-push"):
            mulai(); tes(); komit(berkas)
            cek(f"berkas kit {berkas} berubah tanpa uji kit di ujung -> GAGAL", False, ".claude/hooks/test_guards.py")
            ujung_tes(*uji_kit)
            cek(f"berkas kit {berkas} berubah, uji kit hijau di ujung -> LULUS", True, "dokumen, tes, CI", dua)
        mulai(); tes(); komit("AGENTS.md"); ujung_tes(*uji_kit[:2])
        cek("uji kit hanya sebagian -> GAGAL, sisanya disebut", False, "tools/sinkron_adapter.py --cek, tools/cek_kit.py", dua)
        ujung_tes(*uji_kit, "||", "true")
        cek("uji kit yang kegagalannya tertutup `|| true` -> GAGAL", False, belum + ".claude/hooks/test_guards.py", dua)
        ujung_tes(*uji_kit, "--uji")
        cek("cek_kit --uji bukan pemeriksaan proyek -> GAGAL", False, belum + "tools/cek_kit.py", dua)
        mulai(); tes(); ubah_isi("tools/pindai_rahasia.py", "# --uji\n"); komit(".agents/hooks/guard_antigravity.py")
        ujung_tes(*uji_kit)
        cek("di proyek: uji mandiri alat dan test_antigravity tidak diwajibkan (KIT_UPDATE.md)", True, "dokumen, tes, CI", dua)

        def mulai_kit() -> None:  # repo kit ditandai PROMPT_PROYEK_BARU.txt yang sudah ada saat tes
            mulai(); komit("PROMPT_PROYEK_BARU.txt"); tes()

        mulai_kit(); ubah_isi("tools/pindai_rahasia.py", "# --uji\n"); ujung_tes(*uji_kit)
        cek("di repo kit: alat punya --uji berubah tanpa uji mandirinya -> GAGAL", False, "tools/pindai_rahasia.py --uji", dua)
        ujung_tes(*uji_kit, "tools/pindai_rahasia.py", "--uji")
        cek("di repo kit: alat berubah, uji mandirinya hijau di ujung -> LULUS", True, "dokumen, tes, CI", dua)
        mulai_kit(); komit(".agents/hooks/guard_antigravity.py"); ujung_tes(*uji_kit)
        cek("di repo kit: hook Antigravity berubah -> test_antigravity wajib", False, "test_antigravity.py", dua)
        for berkas, uji in ((".claude/hooks/guard_files.py", "test_antigravity.py"), ("tools/daftar_rahasia.py", "test_antigravity.py"),
                            (".claude/hooks/stop_check.py", "stop_check.py --uji")):
            mulai_kit(); ubah_isi(berkas, "# --uji\n"); ujung_tes(*uji_kit)
            cek(f"di repo kit: {berkas} berubah -> {uji} wajib", False, uji, dua)
        for berkas in ("tools/skrip_proyek.py", "tools/daftar_rahasia_proyek.py", ".claude/hooks/pagar_proyek.py",
                       ".agents/rules/proyek-x.md"):
            mulai(); tes(); komit(berkas); ujung_tes(*uji_kit)
            cek(f"milik proyek {berkas} berubah -> tetap regresi penuh", False, f"berubah sesudah tes: {berkas}", dua)
    if (HERE.parent / "PROMPT_PROYEK_BARU.txt").is_file():  # repo kit: daftar nama berkas kit tidak boleh tertinggal
        akar = HERE.parent
        nama_kit = [p.relative_to(akar).as_posix() for d in ("tools", ".claude/hooks") for p in (akar / d).rglob("*")
                    if p.is_file() and "__pycache__" not in p.parts and not p.name.startswith(("pagar_proyek", "daftar_rahasia_proyek"))]
        lupa = [n for n in nama_kit if not _MILIK_KIT.fullmatch(n.lower())]
        kasus.append((f"semua berkas tools/ dan .claude/hooks/ kit dikenali sebagai milik kit {lupa or ''}", not lupa))
    pohon = ["app.py", "tests/test_a.py", "tests/test_b.py", "web/satu.test.ts", "web/dua.test.ts"]
    ringan = ("npm test -- satu.test.ts", "pytest -k x", "pytest tests/test_a.py::uji -q", "python -m unittest tests.test_a", "pytest -m cepat; true",
              "cd web && npx vitest run satu.test.ts --reporter verbose", "bash -c cd web && npx jest -t nama", "npx playwright test --shard=1/2",
              "ruff check src && pytest tests/test_a.py | tee logs/a.txt", "node --test web/satu.test.ts")
    berat = ("npm test", "npm run test:unit", "pytest", "pytest ./", "pytest -q tests","python -m pytest -n 4 tests tests/test_a.py", "python run_tests.py -k x",
             "make test", "python tools/jalankan_pytest.py --skip-build", "pytest -k x && npm test", "make test && pytest -k x",
             "npx vitest run --passWithNoTests", "npx playwright test --forbid-only --max-failures 1", "npx jest --collectCoverage",
             "python -m unittest discover -s tests -t . -p test_*.py", "node --test web/*.test.ts", "node --test web/satu.test.ts web/dua.test.ts",
             "ruff check .", "python .claude/hooks/test_guards.py")
    salah = [p for p in ringan if not _hanya_sebagian([p], pohon)] + [p for p in berat if _hanya_sebagian([p], pohon)]
    kasus.append((f"tes sebagian dan tes penuh dibedakan dari perintahnya {salah or ''}", not salah))
    kasus.append(("uji kit di samping tes sebagian tidak membuatnya penuh; tes penuh di bukti lain membuatnya sah",
                  _hanya_sebagian(["pytest -k x", "python .claude/hooks/test_guards.py"], pohon) and not _hanya_sebagian(["pytest -k x", "pytest"], pohon)))
    pola = _pola_dokumen("Dokumen yang dibaca kode: <jalur atau glob, dipisah koma>\n"
                         "| Dokumen yang dibaca kode | docs/**/emas.md, prompt.md |\n")
    kasus.append(("daftar: placeholder diabaikan; baris tabel, `**/`, dan nama tanpa folder dikenali",
                  pola == ["docs/**/emas.md", "prompt.md"] and not _hanya_dokumen("docs/emas.md", pola)
                  and not _hanya_dokumen("docs/x/Emas.md", pola) and not _hanya_dokumen("docs/a/prompt.md", pola)
                  and _hanya_dokumen("docs/biasa.md", pola)))
    L, e = "Dokumen yang dibaca kode", ["docs/emas.md", "docs/tes/"]
    bentuk = {f"| {L}: | docs/emas.md, docs/tes/ | catatan |": e, f"| **{L}** | docs/emas.md, docs/tes/ |": e,
              f"`{L}:`\n- docs/emas.md\n- docs/tes/": e, f"- **{L}:**\n  - `docs/emas.md`: dipakai test_x\n  - docs/tes/ (golden)\n- **CI:** ada": e,
              f"{L}:\n\n- docs/emas.md: dipakai test_x\n- ./docs/tes/\nLain": e, f"**{L}:** docs/emas.md (golden, dibaca test_x), docs/tes/": e,
              f"`{L}: docs/emas.md, docs/tes/`": e, f"{L}: **/emas.md": ["**/emas.md"], f"{L}: Tidak ada.": [], f"- **{L}:**\n- **CI:** ada": ["(kosong)"],
              f"Baris `{L}` di dokumen lain": [], f"{L} dicatat di sini.": [],
              # beberapa jalur per butir, dilipat, keterangan di baris sendiri, judul, `<br>`; yang tidak terbaca disebut, bukan hilang
              f"{L}:\n- `docs/emas.md`, `docs/tes/`": e, f"- **{L}:** docs/emas.md,\n  docs/tes/\n- **CI:** ada": e,
              f"{L}:\n- docs/emas.md: dipakai test_x\n  untuk golden\n- docs/tes/\n- Versi aplikasi: 0.1.0": e,
              f"{L}:\n- docs/emas.md\n- Golden: docs/tes/\n- **CI:** ada\n- docs/zz.md": e, f"## {L}\n\n- docs/emas.md\n- docs/tes/\n\n## Lain\n- x.md": e,
              f"| 5 | {L} | docs/emas.md<br>docs/tes/ |": e, f"{L} (golden): docs/emas.md, docs/tes/": e,
              f"- {L}:\n  - docs/emas.md\n  - docs/tes/\n- Panduan: docs/b.md": e, f"{L}:\n- docs/emas.md\n- prompt emas": ["docs/emas.md", "prompt emas"],
              f"{L}: docs/a.md dan docs/b.md": ["docs/a.md dan docs/b.md"], f"{L}:\n- tidak ada.": [],
              f"{L}:\n- **docs/emas.md:** dipakai test_x\n- `docs/tes/`: dibaca Next.js": e, f"{L}: docs/emas.md\n- docs/tes/\n- Deploy ke Vercel/Netlify": e,
              f"{L}:\n- docs/emas.md\n- Prompt AI:\n  - docs/tes/": e, f"{L}:\n- `docs/Panduan Baru.md`": ["docs/panduan baru.md"],
              f"- {L}:\n  - Prompt: docs/emas.md, golden: docs/tes/": e, f"{L}: docs/emas.md\n- docs/tes/ (golden)": e,
              f"{L}: docs/emas.md (golden, docs/tes/": ["docs/emas.md (golden", "docs/tes/"],  # kurung lupa ditutup: disebut, bukan hilang
              f"## 7. {L}\n- docs/emas.md\n- docs/tes/": e, f"- [x] *{L}:* docs/emas.md, docs/tes/": e, f"{L}: belum ada\n- src/app memuat aplikasi": [],
              # anak `Tidak berlaku` (1.7.3): jalur dengan keterangan apa pun terbaca, kalimat biasa tidak
              f"- **{L}:** Tidak berlaku: web\n  - alasan: statis\n  - docs/emas.md: golden\n  - docs/tes/ dipakai test_x\n- docs/zz.md": e,
              f"- {L}: Tidak berlaku: web\n  - Golden: docs/emas.md, docs/tes/ (test_x)": e, f"- {L}: Tidak berlaku: web\n  - docs/emas.md (golden)\n  - `docs/tes/` - data": e,
              f"- {L}: Tidak berlaku: web\n  - dibuat dengan Next.js 15\n  - aplikasi tidak membaca .md": []}
    beda = {k: _pola_dokumen(k) for k, v in bentuk.items() if _pola_dokumen(k) != v}
    for k, v in beda.items():
        print(f"  bentuk: {k!r} -> {v}")
    kasus.append(("daftar: bentuk penulisan yang wajar terbaca sama; label tanpa entri tidak diabaikan", not beda))
    gagal = 0
    for label, ok in kasus:
        gagal += not ok
        print(f"{'LULUS' if ok else 'GAGAL'}  {label}")
    print(f"\nRINGKASAN: {len(kasus) - gagal}/{len(kasus)} kasus sesuai harapan.")
    return 1 if gagal else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
