"""Daftar pola berkas & isi rahasia - SATU sumber teknis untuk semua kunci kit.

Sumber kebijakan tetap `AGENTS.md` bagian 19C (Daftar Rahasia). Berkas ini adalah
salinan TEKNIS daftar itu yang dipakai bersama oleh:
  - .claude/hooks/guard_files.py   (kunci baca/tulis Claude Code)
  - .claude/hooks/guard_bash.py    (kunci perintah shell Claude Code)
  - tools/pindai_rahasia.py        (pemindai isi diff / berkas)
  - tools/git-hooks/pre-commit     (kunci level Git, berlaku untuk SEMUA platform agent)

Aturan paritas (AGENTS.md 19C butir 2-3): bila daftar bawaan di 19C berubah, ubah berkas ini
dalam task yang sama, lalu jalankan `python .claude/hooks/test_guards.py`. Tambahan khusus proyek TIDAK ditulis di
sini, melainkan di `tools/daftar_rahasia_proyek.py` (dibaca sebagai DATA di bagian bawah berkas ini).

Hanya pustaka standar Python 3.8+. Tidak membaca isi berkas apa pun.
"""
from __future__ import annotations

import fnmatch
import re
from pathlib import PurePosixPath

# --- Pola NAMA berkas rahasia (19C daftar bawaan) -----------------------------
# Dicocokkan ke nama berkas (basename), tidak peka huruf besar/kecil.
POLA_BERKAS_RAHASIA = [
    ".env",
    ".env.*",
    "*.pem",
    "*.key",
    "id_rsa*",
    "id_ed25519*",
    "credentials.json",
    "service-account*.json",
    ".npmrc",
    ".pypirc",
    # Keystore & kredensial mesin (masuk daftar 19C sejak DevAgentCore 1.8, ACC User 23 Nov 2026):
    "*.p12",
    "*.pfx",
    "*.jks",
    "*.keystore",
    ".netrc",
    # Kredensial CLI (sejak DevAgentCore 1.8, ACC User 23 Nov 2026):
    ".git-credentials",
    # Sejak AgentForge 1.0 (dari Databeat D7, 24 Nov 2026):
    ".htpasswd*",
    "*kredensial*",
    # Kunci dan profil penandatanganan Apple (sejak AgentForge 1.8.1, ACC User 31 Des 2026):
    "*.p8",
    "*.mobileprovision",
]

# Folder yang SELURUH isinya rahasia, dicocokkan sebagai segmen jalur (mis. "deploy/secrets").
# Kosong di kit; proyek mengisinya di `tools/daftar_rahasia_proyek.py` (bawah berkas ini).
POLA_FOLDER_RAHASIA: list = []

# Pola JALUR (akhiran jalur, bukan basename) untuk berkas yang namanya terlalu umum bila berdiri sendiri,
# mis. `config.json`. Dicocokkan ke akhir jalur yang sudah dinormalkan (huruf kecil, pemisah `/`).
POLA_JALUR_RAHASIA = [
    ".aws/credentials",
    ".docker/config.json",
]

# Templat tanpa nilai asli yang BOLEH dibaca (19C butir 1-2).
POLA_PENGECUALIAN = [
    ".env.example", ".env.example.*",
    ".env.sample", ".env.sample.*",
    ".env.template", ".env.template.*",
    ".env.dist", ".env.dist.*",
]

# --- Pola ISI rahasia (dipakai pemindai diff, bukan untuk membaca .env) -------
# Tiap entri: (nama, regex). Regex sengaja konservatif agar false positive rendah.
POLA_ISI_RAHASIA = [
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY-----")),
    ("aws-access-key-id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b")),
    ("github-fine-grained", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{60,}\b")),
    ("gitlab-token", re.compile(r"\bglpat-[A-Za-z0-9_\-]{20,}\b")),
    ("slack-token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("slack-webhook", re.compile(r"https://hooks\.slack\.com/services/[A-Za-z0-9/_\-]{20,}")),
    ("discord-webhook", re.compile(r"https://(?:ptb\.|canary\.)?discord(?:app)?\.com/api/webhooks/\d+/[A-Za-z0-9_\-]{20,}")),
    ("telegram-bot-token", re.compile(r"\b\d{8,10}:AA[A-Za-z0-9_\-]{33}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("stripe-secret", re.compile(r"\b(?:sk|rk)_live_[0-9A-Za-z]{20,}\b")),
    ("openai-key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_\-]{32,}\b")),
    ("anthropic-key", re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{32,}\b")),
    # Nama sengaja lain dari `supabase-secret`/`supabase-access-token` yang sudah dipakai proyek: nama bentrok menahan semua perintah
    # Tanpa `\b` di depan: kunci sesudah `\n` di teks JSON menempel ke huruf n (1.9.0, laporan Sootea)
    ("supabase-kunci-rahasia", re.compile(r"sb_secret_[A-Za-z0-9_\-]{16,}")),
    ("supabase-token-akun", re.compile(r"sbp_[A-Za-z0-9_]{32,}")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\b")),
    # DSN dengan password: skema://user:password@host  (password bukan placeholder)
    ("dsn-with-password", re.compile(
        r"\b(?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|redis|rediss|amqps?|mssql|sqlserver)://"
        r"[^\s:/@]+:(?!\*|<|\$\{|\{\{|password\b|changeme\b|xxx)[^\s@/]{3,}@",
        re.IGNORECASE)),
    # Penugasan generik BERKUTIP: API_KEY = "nilai-panjang"  (abaikan placeholder)  pindai-rahasia: abaikan
    ("generic-assignment", re.compile(
        r"(?i)\b[A-Z0-9_]*(?:SECRET|TOKEN|PASSWORD|PASSWD|API_?KEY|PRIVATE_?KEY|ACCESS_?KEY)[A-Z0-9_]*"
        r"\s*[:=]\s*['\"](?!<|\$\{|\{\{|changeme|your[_-]|xxx|placeholder|example|dummy|redacted)[^'\"\s]{12,}['\"]")),
    # Penugasan generik TANPA kutip (.env, YAML, properties): nilai >= 12, campuran huruf & angka
    ("generic-assignment-unquoted", re.compile(
        r"(?i)\b[A-Z0-9_]*(?:SECRET|TOKEN|PASSWORD|PASSWD|API_?KEY|PRIVATE_?KEY|ACCESS_?KEY)[A-Z0-9_]*"
        r"\s*[:=]\s*(?![\'\"<$\{])(?!changeme|your[_-]|xxx|placeholder|example|dummy|redacted|null|none|true|false)"
        r"(?=[^\s#]*\d)(?=[^\s#]*[A-Za-z])[^\s#'\"]{12,}")),
    # ID chat Telegram/Discord sebagai nilai rahasia (36B butir 2 menyebut "ID chat")
    ("chat-id", re.compile(r"(?i)\b[A-Z0-9_]*CHAT_?ID[A-Z0-9_]*\s*[:=]\s*['\"]?-?\d{6,}")),
    # Kredensial di URL http(s): https://user:pass@host
    ("url-userinfo", re.compile(
        r"https?://[^\s:/@'\"]+:(?!\*|<|\$\{|\{\{|password\b|pass\b|changeme\b|xxx)[^\s@/'\"]{3,}@", re.IGNORECASE)),
]



# --- Tambahan khusus proyek (AgentForge 1.2) -----------------------------------
# Pola milik proyek ditulis di `tools/daftar_rahasia_proyek.py` (kelas PROYEK, tidak pernah ditimpa kit) supaya
# berkas ini bisa ditimpa utuh saat pembaruan kit. Berkas itu dibaca sebagai DATA, TIDAK dijalankan: hanya boleh
# berisi penugasan literal ke nama di bawah (string, atau pasangan (nama, regex) untuk POLA_ISI_RAHASIA), plus
# docstring/komentar. Isinya hanya MENAMBAH daftar bawaan (tidak bisa menghapus atau menambah pengecualian).
# Berkas yang tidak sah = galat = pagar menolak (fail-closed).
NAMA_TAMBAHAN = ("POLA_BERKAS_RAHASIA", "POLA_JALUR_RAHASIA", "POLA_FOLDER_RAHASIA", "POLA_ISI_RAHASIA")
CONTOH_FORMAT = ('POLA_FOLDER_RAHASIA = ["deploy/secrets"]  |  POLA_BERKAS_RAHASIA = ["*.kunci"]  |  '
                 'POLA_ISI_RAHASIA = [("nama-pola", r"REGEX")]  (satu penugasan "=" per nama; tanpa +=, .extend(), import)')


class DaftarProyekTidakSah(ValueError):
    """tools/daftar_rahasia_proyek.py tidak sah: pagar menahan semua perintah sampai diperbaiki (fail-closed)."""


_NAMA_ISI_BAWAAN = frozenset(n for n, _ in POLA_ISI_RAHASIA)  # nama pola isi bawaan kit (sebelum tambahan proyek)


def baca_tambahan_proyek(jalur: str) -> dict:
    """Baca daftar_rahasia_proyek.py sebagai data. Galat (ValueError/SyntaxError) bila ada yang tidak sah."""
    import ast
    with open(jalur, encoding="utf-8-sig") as f:  # utf-8-sig: BOM dari editor Windows diterima
        pohon = ast.parse(f.read(), filename=jalur)
    hasil: dict = {}
    for simpul in pohon.body:
        if isinstance(simpul, ast.Expr) and isinstance(simpul.value, ast.Constant) and isinstance(simpul.value.value, str):
            continue  # docstring
        sasaran = simpul.targets if isinstance(simpul, ast.Assign) else [simpul.target] \
            if isinstance(simpul, ast.AnnAssign) and simpul.value is not None else None
        if not sasaran or len(sasaran) != 1 or not isinstance(sasaran[0], ast.Name) or sasaran[0].id not in NAMA_TAMBAHAN:
            raise ValueError(f"baris {getattr(simpul, 'lineno', '?')}: hanya penugasan literal ke {', '.join(NAMA_TAMBAHAN)}")
        nilai = ast.literal_eval(simpul.value)
        if not isinstance(nilai, (list, tuple)):
            raise ValueError(f"{sasaran[0].id} harus list")
        nama = sasaran[0].id
        if nama == "POLA_ISI_RAHASIA":
            if not all(isinstance(x, (list, tuple)) and len(x) == 2 and all(isinstance(y, str) for y in x) for x in nilai):
                raise ValueError("POLA_ISI_RAHASIA berisi pasangan (nama, regex) string")
            nama_proyek = [n for n, _ in nilai]
            bentrok = sorted({n for n in nama_proyek if n in _NAMA_ISI_BAWAAN} |
                             {n for n in nama_proyek if nama_proyek.count(n) > 1})
            if bentrok:
                raise ValueError(f"nama POLA_ISI_RAHASIA bentrok dengan pola bawaan kit atau ganda: {', '.join(bentrok)}; "
                                 "pakai nama lain (pola bawaan tidak bisa ditimpa)")
            nilai = [(n, re.compile(rx)) for n, rx in nilai]
        elif not all(isinstance(x, str) and x.strip() for x in nilai):
            raise ValueError(f"{nama} hanya berisi string tidak kosong")
        else:
            nilai = [x.lower() for x in nilai]  # pencocokan jalur/nama memakai huruf kecil
        hasil.setdefault(nama, []).extend(nilai)
    return hasil


def _muat_tambahan_proyek() -> None:
    import os
    jalur = os.path.join(os.path.dirname(os.path.abspath(__file__)), "daftar_rahasia_proyek.py")
    if not os.path.isfile(jalur):
        return
    tujuan = {"POLA_BERKAS_RAHASIA": POLA_BERKAS_RAHASIA, "POLA_JALUR_RAHASIA": POLA_JALUR_RAHASIA,
              "POLA_FOLDER_RAHASIA": POLA_FOLDER_RAHASIA, "POLA_ISI_RAHASIA": POLA_ISI_RAHASIA}
    try:
        isi = baca_tambahan_proyek(jalur)
    except Exception as e:  # noqa: BLE001 - apa pun (mis. OverflowError) = berkas tidak sah, fail-closed
        raise DaftarProyekTidakSah(
            f"tools/daftar_rahasia_proyek.py tidak sah ({type(e).__name__}: {e}). Pagar menahan semua perintah sampai "
            f"berkas itu diperbaiki atau dihapus User. Format sah: {CONTOH_FORMAT}") from e
    for nama, tambahan in isi.items():
        if nama == "POLA_ISI_RAHASIA":
            ada = {n for n, _ in POLA_ISI_RAHASIA}
            POLA_ISI_RAHASIA.extend(x for x in tambahan if x[0] not in ada)
        else:
            tujuan[nama].extend(x for x in tambahan if x not in tujuan[nama])


_muat_tambahan_proyek()

def _nama(path: str) -> str:
    """Ambil basename dari jalur Windows atau POSIX."""
    p = str(path).strip().strip("'\"").replace("\\", "/")
    while p.endswith("/"):
        p = p[:-1]
    return PurePosixPath(p).name.lower() if p else ""


def _jalur(path: str) -> str:
    p = str(path).strip().strip("'\"").replace("\\", "/").lower()
    while p.endswith("/"):
        p = p[:-1]
    return p


def normalkan_nama_windows(path: str) -> str:
    """Bentuk jalur yang dipakai Win32: titik dan spasi di akhir tiap komponen dibuang, akhiran aliran NTFS
    (`::$DATA`, `:<aliran>`) dibuang. PowerShell membuka berkas ASLI lewat `.env.`, `"x.pem "`, `x.pem::$DATA`
    (uji Pochi 16 Des 2026, AgentForge 1.4.2 P1). Huruf `C:` di awal jalur tetap."""
    bagian = str(path).strip().strip("'\"").replace("\\", "/").split("/")
    for i, b in enumerate(bagian):
        if i == 0 and re.fullmatch(r"[A-Za-z]:.+", b):
            b = b[2:]  # `C:AGENTS.md` = jalur relatif-drive, bukan aliran NTFS (1.5.0 A)
        if ":" in b and not (i == 0 and re.fullmatch(r"[A-Za-z]:", b)):
            b = b.split(":", 1)[0]
        if b.strip("."):  # `.` dan `..` tetap
            b = b.rstrip(" .")
        bagian[i] = b
    return "/".join(bagian)


# Folder dasar untuk menyelesaikan jalur relatif berisi nama pendek 8.3 (diisi pagar: cwd kandidat). Kosong = cwd proses.
DASAR_NAMA_PENDEK: list = []
_POLA_NAMA_PENDEK = re.compile(r"~\d")


def nama_panjang(path: str, dasar: str = "") -> str:
    """Windows: bentuk panjang jalur yang memuat nama pendek 8.3 (`SETTIN~1.JSO`, `CLAUDE~1`), lewat
    GetLongPathNameW. Bagian akhir yang belum ada disambung apa adanya (`CLAUDE~1/settings.json` untuk berkas baru).
    '' bila bukan Windows, tidak ada `~<angka>`, atau tidak bisa diselesaikan (1.5.0 A, laporan Databeat 1.4.2)."""
    import os
    p = str(path).strip().strip("'\"")
    if os.name != "nt" or not _POLA_NAMA_PENDEK.search(p):
        return ""
    import ctypes
    p = os.path.normpath(p if os.path.isabs(p) or not dasar else os.path.join(dasar, p))
    sisa: list = []
    for _ in range(64):
        buf = ctypes.create_unicode_buffer(32768)
        n = ctypes.windll.kernel32.GetLongPathNameW(p, buf, 32768)
        if 0 < n < 32768:
            return os.path.join(buf.value, *reversed(sisa)).replace("\\", "/") if sisa else buf.value.replace("\\", "/")
        induk, nama = os.path.split(p)
        if not nama or induk == p:
            return ""
        sisa.append(nama)
        p = induk
    return ""


def bentuk_panjang(path: str) -> list:
    """Semua bentuk panjang jalur 8.3 terhadap DASAR_NAMA_PENDEK (atau cwd proses). Kosong bila tidak relevan."""
    if not _POLA_NAMA_PENDEK.search(str(path)):
        return []
    hasil = [nama_panjang(path, d) for d in (DASAR_NAMA_PENDEK or [""])]
    return [h for h in dict.fromkeys(hasil) if h]


_CACHE_RAHASIA: dict = {}


def adalah_berkas_rahasia(path: str) -> bool:
    """True bila NAMA berkas cocok daftar rahasia (atau akhiran JALUR cocok POLA_JALUR_RAHASIA)
    dan bukan templat pengecualian. Bentuk asli, bentuk Win32 (`normalkan_nama_windows`), dan bentuk panjang
    nama pendek 8.3 (`bentuk_panjang`) diperiksa. Hasil di-cache per proses (kunci: jalur + folder dasar 8.3)."""
    kunci = (path, tuple(DASAR_NAMA_PENDEK) if _POLA_NAMA_PENDEK.search(str(path)) else ())
    if kunci not in _CACHE_RAHASIA:
        _CACHE_RAHASIA[kunci] = _rahasia_mentah(path) or _rahasia_mentah(normalkan_nama_windows(path)) or any(
            _rahasia_mentah(p) or _rahasia_mentah(normalkan_nama_windows(p)) for p in bentuk_panjang(path))
    return _CACHE_RAHASIA[kunci]


def _rahasia_mentah(path: str) -> bool:
    nama = _nama(path)
    if not nama:
        return False
    jalur = _jalur(path)
    if any(jalur == pola or jalur.endswith("/" + pola) for pola in POLA_JALUR_RAHASIA):
        return True
    if any(("/" + pola.strip("/") + "/") in ("/" + jalur) for pola in POLA_FOLDER_RAHASIA):
        return True
    if any(fnmatch.fnmatchcase(nama, pola) for pola in POLA_PENGECUALIAN):
        return False
    return any(fnmatch.fnmatchcase(nama, pola) for pola in POLA_BERKAS_RAHASIA)


def adalah_folder_rahasia(path: str) -> bool:
    """True bila `path` adalah folder di POLA_FOLDER_RAHASIA itu sendiri (isinya sudah dinilai `adalah_berkas_rahasia`)."""
    return any(("/" + _jalur(p).rstrip("/")).endswith("/" + pola.strip("/")) for pola in POLA_FOLDER_RAHASIA
               for p in (path, normalkan_nama_windows(path)) if p)


_CONTOH_NAMA_RAHASIA = [".env", ".env.local", ".env.production", "id_rsa", "id_ed25519", "server.pem",
                        "server.key", "credentials.json", "service-account.json", ".npmrc", ".pypirc",
                        "app.p12", "app.pfx", "app.jks", "release.keystore", ".netrc", ".git-credentials"]
_CONTOH_RAHASIA_AWAL = tuple(_CONTOH_NAMA_RAHASIA)  # contoh sampai 1.6.0; putusannya tidak boleh melonggar
_CONTOH_NAMA_RAHASIA += [".htpasswd", "kredensial.txt", "zx.p8"]  # `zx`: awalan yang tidak dipakai glob harian
# Pola nama milik proyek ikut punya contoh (1.7.0): `*.kunci` -> `data.kunci`. Pola ber-`?`/`[` tidak dibuatkan contoh, juga
# `*.mobileprovision`: glob harian `*mobile*` dan `*vision*` akan ikut tertolak (1.8.1).
_CONTOH_NAMA_RAHASIA += [p.replace("*", "data") for p in POLA_BERKAS_RAHASIA if not re.search(r"[?\[]|^\*\.mobileprovision$", p)
                         and not any(fnmatch.fnmatchcase(n, p) for n in _CONTOH_NAMA_RAHASIA)]
_CONTOH_NAMA_BIASA = ["readme.md", "main.py", "index.js", "app.ts", "notes.txt", "package.json", "config.yaml",
                      "data.csv", "index.html", "style.css", "makefile", "a", "x.md", "app.log", "main.go", "lib.rs",
                      "ci.yml", "foto.png", "build"]
_PETUNJUK_GLOB = ("env", "key", "pem", "rsa", "ed25519", "cred", "secret", "netrc", "npmrc", "pypirc",
                  "p12", "pfx", "jks", "keystore", "service-account")


_CACHE_GLOB: dict = {}


def glob_menyasar_rahasia(token: str) -> bool:
    """True bila token berupa glob (*, ?, [) yang SENGAJA menyasar berkas rahasia, mis. `.env*`, `.en?`,
    `*.key`, `.*`. Glob umum seperti `*` atau `src/*.ts` tidak dihitung (mengurangi false positive)."""
    if token not in _CACHE_GLOB:
        _CACHE_GLOB[token] = _glob_menyasar(token)
    return _CACHE_GLOB[token]


_KELAS_POSIX = {"alpha": "a-zA-Z", "upper": "a-zA-Z", "lower": "a-zA-Z", "digit": "0-9", "alnum": "a-zA-Z0-9",
                "xdigit": "0-9a-fA-F", "space": " \t", "blank": " \t", "punct": ":-@^-`{-~!-/", "word": "a-zA-Z0-9_"}


# Nama simbol kolasi POSIX yang dikenal bash; nama lain = karakter tampak apa saja (gagal-tertutup)
_SIMBOL_KOLASI = {"period": ".", "full-stop": ".", "underscore": "_", "low-line": "_", "hyphen": "-",
                  "hyphen-minus": "-", "slash": "/", "solidus": "/", "space": " ", "tilde": "~", "plus-sign": "+",
                  "commercial-at": "@", "dollar-sign": "$", "number-sign": "#", "colon": ":", "comma": ","}


def glob_bash(pola: str) -> str:
    """Terjemahkan glob bash ke bentuk fnmatch: `[^x]` menjadi `[!x]`, kelas POSIX `[[:alpha:]]` menjadi rentang
    (huruf besar/kecil disamakan; kelas tak dikenal = semua karakter tampak). fnmatch tidak mengenal keduanya, jadi
    `cat .[^x]nv` dulu tidak dikenali sebagai glob yang mengenai `.env` (review 1.5.0 putaran 2)."""
    # `!` tidak boleh di awal isi kurung (fnmatch membacanya sebagai negasi): punct diurutkan ulang, kelas tak
    # dikenal = " -~". Kelas ekuivalen `[=e=]` dan simbol kolasi `[.e.]` = karakter itu sendiri (review R2).
    pola = re.sub(r"\[:(\w+):\]", lambda m: _KELAS_POSIX.get(m.group(1).lower(), " -~"), pola)
    pola = re.sub(r"\[([=.])([^\]]+?)\1\]", lambda m: m.group(2) if len(m.group(2)) == 1 else
                  _SIMBOL_KOLASI.get(m.group(2).lower(), " -~"), pola)  # `[[.period.]]` (review R3 T2)
    # extglob `+(a|b)`, `@(..)`, `?(..)`, `*(..)`, `!(..)`: didekati dengan `*` (lebih luas = sisi aman; review R2 S6)
    pola = re.sub(r"[+@?*!]\([^()]*\)", "*", pola)
    return re.sub(r"\[\^", "[!", pola)


def _glob_menyasar(token: str) -> bool:
    nama = glob_bash(_nama(token))
    if not nama or not any(ch in nama for ch in "*?["):
        return False
    # Kurung `[c]redentials.json`, `*.[k]ey` menyembunyikan petunjuk: glob berkurung dihitung, KECUALI glob umum yang
    # juga cocok dengan nama berkas biasa (`[a-z]*`, `[a-z]*.md`; review R2 positif palsu, R3 regresi panjang harfiah)
    # `*.pe?`, `i?_rs?` juga (review R3): syarat satu-satunya = tidak cocok nama berkas biasa
    if any(fnmatch.fnmatchcase(b, nama) for b in _CONTOH_NAMA_BIASA):
        return False
    if any(fnmatch.fnmatchcase(contoh, nama) for contoh in _CONTOH_RAHASIA_AWAL):
        return True
    # Contoh baru hanya MENAMBAH penolakan. `k*` dan `ko*` tetap biasa; menaruh `kontrak.txt` di daftar nama biasa akan
    # melonggarkan glob lama seperti `*nt*` (review 1.7.0 r3 dan r4). Potongan harfiah di bawah 4 huruf (`*si*`, `*l.txt`;
    # akhiran `.txt` tidak ikut dihitung) dilewati untuk contoh baru: terlalu sering mengenai berkas biasa (uji susulan).
    return (max(map(len, re.split(r"\[[^\]]*\]|[*?]", re.sub(r"\.txt$", "", nama)))) >= 4 and not fnmatch.fnmatchcase("kontrak.txt", nama)
            and any(fnmatch.fnmatchcase(contoh, nama) for contoh in _CONTOH_NAMA_RAHASIA))


def menyebut_berkas_rahasia(teks: str) -> list[str]:
    """Cari token di teks perintah yang menunjuk berkas rahasia. Mengembalikan daftar token."""
    hasil = []
    for token in re.split(r"[\s;|&<>()=,'\"`]+", teks):
        if token and adalah_berkas_rahasia(token):
            hasil.append(token)
    return hasil


def pindai_isi(teks: str) -> list[tuple[str, int]]:
    """Pindai teks (mis. diff). Kembalikan [(nama_pola, nomor_baris)] TANPA menampilkan nilainya."""
    temuan = []
    for nomor, baris in enumerate(teks.splitlines(), 1):
        for nama, pola in POLA_ISI_RAHASIA:
            if pola.search(baris):
                temuan.append((nama, nomor))
    return temuan
