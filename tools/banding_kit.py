#!/usr/bin/env python3
"""Bandingkan proyek berjalan dengan folder kit AgentForge baru (BACA-SAJA, kecuali --pasang-baru dan --terapkan).

Dipakai di jalur pembaruan `KIT_UPDATE.md`: bandingkan -> laporkan -> timpa hanya atas ACC User.

Jalankan dari root proyek:
    python tools/banding_kit.py --kit <folder AgentForge baru> [--proyek .] [--rinci]
    python <folder kit>/tools/banding_kit.py --kit <folder kit> --proyek <proyek baru> --pasang-baru
    python <folder kit>/tools/banding_kit.py --kit <folder kit> --proyek . --terapkan   (sesudah ACC laporan banding)
    python tools/banding_kit.py --uji          (uji mandiri di folder sementara)
    python tools/banding_kit.py --uji-salin    (dari folder KIT: salin kit ke proyek sementara sesuai peta,
                                                tambah skill pihak ketiga, lalu jalankan semua uji pagar di sana)

Keluaran: tabel per berkas dengan KELAS (TIMPA / BANDING / PROYEK), STATUS (SAMA / BEDA-NAMA / BEDA-ISI / BARU /
GANTI-NAMA / HANYA-PROYEK), dan saran tindakan, ditambah temuan warisan (nama lama, celah keamanan) yang perlu
ditangani. BEDA-NAMA = isi sama setelah nama kit dinormalkan (DevAgentCore/AgentForge, "kit 1.x"). Exit 0 selalu kecuali galat argumen.
Hanya pustaka standar.
"""
from __future__ import annotations

import argparse
import contextlib
import difflib
import fnmatch
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# Berkas kit di root yang dipetakan ke lokasi lain di proyek (PROMPT_PROYEK_BARU.txt, tabel salin).
PETA_ROOT = {
    "AGENTS.md": "AGENTS.md",
    "CLAUDE.md": "CLAUDE.md",
    "GLOSSARY.md": "GLOSSARY.md",
    ".gitattributes": ".gitattributes",
    "init_prompt.txt": ".agents/init_prompt.txt",
    "HANDOVER_PROTOCOL.md": ".agents/HANDOVER_PROTOCOL.md",
    "ESSENTIAL_STACK.md": "docs/standards/ESSENTIAL_STACK.md",
    "KIT_UPDATE.md": "docs/standards/KIT_UPDATE.md",
    "PITFALLS.md": "docs/standards/PITFALLS.md",  # jebakan umum lintas proyek (1.4.0); milik kit, tidak diedit proyek
    # Templat dokumen untuk developer/engineer (1.4.0, modul dokumentasi-dan-laporan 29 F)
    "templates/manusia/ENGINEERING_OVERVIEW.md": "docs/standards/templat-manusia/ENGINEERING_OVERVIEW.md",
    "templates/manusia/TECHNICAL_DESIGN.md": "docs/standards/templat-manusia/TECHNICAL_DESIGN.md",
    "templates/manusia/RELEASE_NOTES.md": "docs/standards/templat-manusia/RELEASE_NOTES.md",
    "templates/manusia/ONBOARDING_DEV.md": "docs/standards/templat-manusia/ONBOARDING_DEV.md",
    # Dipakai test_guards.py (kontrak pagar_proyek); ikut terdistribusi ke proyek (laporan Pochi, 24 Nov 2026).
    "templates/pagar_proyek.contoh.py": "docs/standards/pagar_proyek.contoh.py",
    "templates/laporan.md": "docs/standards/laporan.md",
    "CARA_PAKAI.md": "docs/standards/CARA_PAKAI.md",
    ".agentforge-version": ".agentforge-version",
}
# Folder kit yang dipetakan ke lokasi lain di proyek.
FOLDER_PETA = {"playbook": "docs/standards/playbook"}
# Folder kit yang disalin dengan jalur sama.
FOLDER_SAMA = [".agents", ".claude", "tools"]
# Tidak pernah dibandingkan (milik kit acuan saja, atau templat dokumen proyek yang sudah diisi).
LEWATI = ["RESOURCES.md", "PROMPT_PROYEK_BARU.txt", "PROMPT_PERBARUI_PROYEK.txt", "CHANGELOG.md", "TUGAS_USER_*.md", "README.md", "PRD.md",
          "APP_FLOW.md", "DESIGN_SYSTEM.md", "ARCHITECTURE.md", "TASKS.md", "DATABASE.md", "CODE.md", "LESSONS.md", "templates/*", "*/__pycache__/*",
          "*.pyc", ".claude/settings.local.json", "tools/pecah_playbook.py", "CLAUDE.local.md", "*/CLAUDE.local.md",
          ".claude/worktrees/*", "*mcp_config.json", "*/.stop_state.json"]

# Kelas kepemilikan (pola pertama yang cocok menang). Jalur = jalur di PROYEK.
KELAS = [
    # Milik proyek: tidak pernah ditimpa. Sejak AgentForge 1.2 SEMUA isi khusus proyek tinggal di berkas proyek:
    # modul `.agents/rules/proyek-*.md`, `pagar_proyek*`, `test_pagar_proyek*`, `tools/daftar_rahasia_proyek.py`.
    ("PROYEK", [".agents/rules/proyek-*", ".claude/hooks/pagar_proyek*", ".claude/hooks/test_pagar_proyek*",
                "tools/daftar_rahasia_proyek.py", "tools/perintah-cek", "tools/default-branch", "GEMINI.md",
                "GLOSSARY.md", ".claude/settings.local.json", "docs/*", "logs/*"]),
    # Milik kit tetapi berisi tambahan proyek yang tidak bisa dipisah: bandingkan dan gabungkan.
    ("BANDING", [".claude/settings.json", ".gitattributes"]),
    # Milik kit: timpa setelah laporan + ACC (isi khusus proyek dipindah dulu ke berkas proyek di atas).
    ("TIMPA", ["AGENTS.md", "CLAUDE.md", ".agents/*", ".claude/*", "tools/*", ".agentforge-version",
               "docs/standards/*"]),
]
# docs/standards harus dicek sebelum docs/* (PROYEK); urutan khusus:
URUTAN_KHUSUS = [("TIMPA", ["docs/standards/*"])]

# Padanan nama berkas kit -> nama lama/alternatif di proyek (subagen yang pernah dinamai lain).
PADANAN = {
    ".claude/agents/independent-reviewer.md": [".claude/agents/reviewer-independen.md"],
    ".agents/agents/independent-reviewer.md": [".agents/agents/reviewer-independen.md"],
    ".claude/agents/specialist-security.md": [".claude/agents/spesialis-keamanan.md"],
    ".agents/agents/specialist-security.md": [".agents/agents/spesialis-keamanan.md"],
}

SARAN = {
    ("TIMPA", "BEDA-NAMA"): "timpa dari kit (hanya beda nama kit; setelah ACC)",
    ("TIMPA", "BEDA-ISI"): "TINJAU: perbaikan lokal = bawa ke kit dulu; isi khusus proyek = pindahkan ke berkas proyek "
                           "(proyek-*.md, pagar_proyek.py, test_pagar_proyek.py, daftar_rahasia_proyek.py); lalu timpa (ACC)",
    ("TIMPA", "BARU"): "salin dari kit (setelah ACC)",
    ("BANDING", "BEDA-NAMA"): "ambil versi kit (hanya beda nama kit; setelah ACC)",
    ("BANDING", "BEDA-ISI"): "gabungkan: ambil versi kit + pertahankan tambahan proyek (lihat temuan); ACC",
    ("BANDING", "BARU"): "salin dari kit (setelah ACC)",
    ("PROYEK", "BEDA-NAMA"): "biarkan (milik proyek)",
    ("PROYEK", "BEDA-ISI"): "biarkan (milik proyek); tambahkan istilah/isi kit baru secara manual bila perlu",
    ("PROYEK", "BARU"): "biarkan (templat kit; buat hanya bila dibutuhkan)",
}
# Berkas aturan yang dipasang alat Essential Stack di `.agents/rules/` (ESSENTIAL_STACK.md 3G), bukan aturan proyek.
MODUL_ALAT = {"ponytail.md"}
# Sengaja dihapus dari kit 1.7.3 (KIT_UPDATE.md "Pembaruan ke 1.7.3" butir 1): sarannya hapus, bukan biarkan.
DIHAPUS_KIT = {".claude/skills/tutup-sesi/SKILL.md", ".agents/skills/tutup-sesi/SKILL.md", "tools/kandidat_pelajaran.py"}
SARAN_IDENTITAS = "salin templat dari kit lalu ISI identitas proyek (wajib; nama proyek tidak lagi ditulis di AGENTS.md)"
REPO_RESMI = r"(https://github\.com/|git@github\.com:)fllviad/AgentForge(\.git)?/?"  # sumber --terapkan
SARAN_GANTI_NAMA = "pilih SATU nama (usul: nama kit), lalu perbarui semua rujukan; jangan pasang keduanya"


def normal(teks: str) -> str:
    """Samakan penyebutan nama/versi kit agar beda nama tidak dihitung beda isi."""
    t = teks.replace("\r\n", "\n")
    t = re.sub(r"DevAgentCore_ver\.claude|DevAgentCore_1\.\d+|AgentForge_1\.\d+", "<KITDIR>", t)
    t = re.sub(r"(?i)devagentcore|agentforge", "<KIT>", t)
    t = re.sub(r"(?i)(?:\bai starter kit|\bkit|<KIT>) 1\.\d+(?:\.\d+)?\b", "<KIT-VERSI>", t)
    return t


def kelas_dari(jalur: str) -> str:
    for kelas, pola in URUTAN_KHUSUS + KELAS:
        if any(fnmatch.fnmatchcase(jalur, p) for p in pola):
            return kelas
    return "PROYEK"


def dilewati(jalur: str) -> bool:
    return any(fnmatch.fnmatchcase(jalur, p) for p in LEWATI)


def status_isi(target: Path, sumber: Path) -> str:
    a, b = target.read_bytes(), sumber.read_bytes()
    if a == b:
        return "SAMA"
    try:
        return "BEDA-NAMA" if normal(a.decode("utf-8")) == normal(b.decode("utf-8")) else "BEDA-ISI"
    except UnicodeDecodeError:
        return "BEDA-ISI"


def peta_kit(kit: Path) -> dict[str, Path]:
    """Jalur proyek -> berkas di kit."""
    hasil: dict[str, Path] = {}
    for nama, tujuan in PETA_ROOT.items():
        if (kit / nama).is_file():
            hasil[tujuan] = kit / nama
    for folder in FOLDER_SAMA:
        for f in sorted((kit / folder).rglob("*")):
            if f.is_file():
                rel = f.relative_to(kit).as_posix()
                if not dilewati(rel):
                    hasil[rel] = f
    for folder, tujuan in FOLDER_PETA.items():
        for f in sorted((kit / folder).rglob("*")):
            if f.is_file():
                hasil[f"{tujuan}/{f.relative_to(kit / folder).as_posix()}"] = f
    return hasil


def versi(folder: Path) -> str:
    p = folder / ".agentforge-version"
    return p.read_text(encoding="utf-8").strip() if p.is_file() else "tidak tercatat"


def temuan_warisan(proyek: Path, kit: Path | None = None) -> list[str]:
    t = []
    if kit is not None and versi(proyek) != versi(kit):
        t.append(f"Versi kit proyek: {versi(proyek)}; versi kit acuan: {versi(kit)}. Baca CHANGELOG kit sejak versi "
                 "proyek; `.agentforge-version` ikut diperbarui saat pembaruan selesai.")
    if (proyek / ".claude" / "hooks" / "pagar.py").is_file():
        t.append("`.claude/hooks/pagar.py` ditemukan: pindahkan ke `.claude/hooks/pagar_proyek.py` dan sesuaikan ke kontrak "
                 "(modul platform-claude-code.md); hapus pemanggilannya dari settings.json/guard_antigravity.py.")
    hj = proyek / ".agents" / "hooks.json"
    if hj.is_file() and "devagentcore-" in hj.read_text(encoding="utf-8", errors="replace"):
        t.append("`.agents/hooks.json` masih memakai nama hook `devagentcore-*`: ganti ke `agentforge-*`.")
    for f in list((proyek / ".claude" / "hooks").glob("*.py")) + list((proyek / ".agents" / "hooks").glob("*.py")):
        if "PAGAR DevAgentCore" in f.read_text(encoding="utf-8", errors="replace"):
            t.append(f"`{f.relative_to(proyek).as_posix()}` masih berpesan \"PAGAR DevAgentCore\" (nama lama).")
    st = proyek / ".claude" / "settings.json"
    if st.is_file():
        isi = st.read_text(encoding="utf-8", errors="replace")
        if '"command": "python"' in isi:
            t.append("`.claude/settings.json` memakai hook bentuk exec `python`: bawaan kit `sh run_hook.sh` (fail-closed); "
                     "bentuk exec hanya alternatif Windows dengan alasan tercatat.")
    # Celah keamanan PowerShell (AgentForge 1.0): matcher tanpa PowerShell atau guard_bash yang hanya menerima Bash
    # = perintah PowerShell TIDAK terjaga. Perbaiki SEGERA walau bagian lain kit ditunda (KIT_UPDATE.md 3).
    if st.is_file():
        try:
            cfg = json.loads(st.read_text(encoding="utf-8-sig"))
            m = [e.get("matcher", "") for e in cfg.get("hooks", {}).get("PreToolUse", [])
                 if any("guard_bash" in (h.get("command", "") + " ".join(h.get("args", []))) for h in e.get("hooks", []))]
            if m and not any("PowerShell" in x for x in m):
                t.append("KEAMANAN SEGERA: matcher hook guard_bash di `.claude/settings.json` tanpa `PowerShell` = perintah "
                         "PowerShell tidak terjaga pagar kit. Perbarui settings.json + guard_bash.py lebih dulu (KIT_UPDATE.md 3).")
            deny = {x.replace("(//**/", "(**/") for x in cfg.get("permissions", {}).get("deny", [])}  # `//` = semua folder (1.11.0)
            if not {"Read(**/.env.local)", "Read(**/.env.production)", "Read(**/.env.*.local)"} <= deny \
                    and "Read(**/.env.*)" not in deny:
                t.append("Daftar deny `.env.*` di `.claude/settings.json` belum lengkap (lapis kedua); penjamin utama tetap "
                         "guard_files.py. Gabungkan entri deny `.env` dari kit.")
        except (ValueError, AttributeError, TypeError):
            t.append("`.claude/settings.json` tidak bisa dibaca sebagai JSON; periksa manual.")
    gb = proyek / ".claude" / "hooks" / "guard_bash.py"
    isi_gb = gb.read_text(encoding="utf-8", errors="replace") if gb.is_file() else ""
    if re.search(r"not in \(None, \"Bash\"\)", isi_gb):
        t.append("KEAMANAN SEGERA: `.claude/hooks/guard_bash.py` hanya memeriksa alat `Bash` (alat PowerShell dilewati). "
                 "GABUNGKAN perbaikan PowerShell kit ke guard_bash.py proyek (terima `tool_name` PowerShell + matcher "
                 "`Bash|PowerShell`); jangan timpa utuh bila statusnya BEDA-ISI (KIT_UPDATE.md 3).")
    if isi_gb and "KODE_JARAK_JAUH" not in isi_gb:
        t.append("PERUBAHAN PERILAKU YANG DISENGAJA: guard_bash.py kit menanyakan (ASK) semua `ssh`/`scp`/`sftp`; "
                 "guard_bash.py proyek belum (perintah jarak jauh, termasuk `-i <kunci>`, bisa lolos). Setelah "
                 "digabung, perintah jarak jauh akan ditanyakan: ini disengaja (keputusan User 24 Nov 2026), bukan "
                 "regresi. Lolos otomatis baca-saja hanya lewat `pagar_proyek.py`.")
    ut = proyek / "docs" / "standards" / "SOFTWARE_ENGINEERING_PLAYBOOK_ver.claude.md"
    if ut.is_file() or (proyek / "tools" / "pecah_playbook.py").is_file():
        t.append("Playbook di kit 1.1 hanya berupa pecahan (`docs/standards/playbook/`). Berkas utuh "
                 "`docs/standards/SOFTWARE_ENGINEERING_PLAYBOOK_ver.claude.md` dan `tools/pecah_playbook.py` di proyek ini "
                 "tidak dipakai lagi: hapus setelah ACC (satu sumber, tanpa duplikat, hemat token).")
    agents_md = proyek / "AGENTS.md"
    if agents_md.is_file() and len(agents_md.read_bytes()) > 24000:
        t.append("`AGENTS.md` > 24.000 byte (tidak dipecah): sejak 1.2 proyek kembali ke struktur standar kit (keputusan "
                 "User 26 Nov 2026). Pindahkan blok khusus proyek ke `.agents/rules/proyek-*.md`, lalu timpa AGENTS.md "
                 "dan salin modul inti `inti-*.md` dari kit.")
    for f in sorted((proyek / ".agents" / "rules").glob("*.md")) if (proyek / ".agents" / "rules").is_dir() else []:
        if kit is not None and not (kit / ".agents" / "rules" / f.name).is_file() and not f.name.startswith("proyek-") \
                and f.name not in MODUL_ALAT:
            t.append(f"Modul `{f.relative_to(proyek).as_posix()}` milik proyek tanpa awalan `proyek-`: ganti nama menjadi "
                     f"`.agents/rules/proyek-{f.name}` dan perbarui rujukannya (pola tunggal, keputusan User 26 Nov 2026).")
    cl = proyek / "CLAUDE.md"
    if cl.is_file():
        imp = [x.strip() for x in cl.read_text(encoding="utf-8", errors="replace").splitlines() if x.startswith("@")]
        lain = [x for x in imp if x not in ("@AGENTS.md", "@.agents/rules/inti-keamanan-dan-operasional.md",
                                            "@.agents/rules/inti-verifikasi-git-dan-perilaku.md",
                                            "@.agents/rules/proyek-identitas.md")]
        if lain:
            t.append(f"`CLAUDE.md` mengimpor berkas proyek ({', '.join(lain)}): pindahkan baris import itu ke "
                     "`.agents/rules/proyek-identitas.md` dengan jalur RELATIF terhadap berkas itu (mis. `@proyek-x.md`, "
                     "bukan `@.agents/rules/proyek-x.md`), lalu timpa CLAUDE.md dari kit.")
    return t


_NAMA_NILAI = (r"[\w.-]*(?:TOKEN|KEYS?|SECRETS?|PASS(?:W(?:OR)?D)?|(?<=_)PWD|PASSPHRASE|SANDI|CREDENTIALS?)(?![A-Za-z])[\w.-]*")
_NILAI = r"""(?!["']?[$*<%])(?:"[^"]*"?|'[^']*'?|(?!:\*)[^\s"'\\|;&])+"""  # variabel, `*`, dan akhiran izin `:*` dibiarkan
SAMAR = [(re.compile(p, re.IGNORECASE), g) for p, g in (
    (r"(\bAuthorization\s*:\s*)[^\"'\\]+", r"\1***"),
    (r"\b(Bearer\s+)(?![$*<])[^\s\"'\\]+", r"\1***"),
    (rf"({_NAMA_NILAI}=){_NILAI}", r"\1***"),
    (rf"((?:(?<=[\"']){_NAMA_NILAI}\s*:\s*|{_NAMA_NILAI}\s*:\s+)){_NILAI}", r"\1***"),
    (rf"(--{_NAMA_NILAI}\s+)(?!-){_NILAI}", r"\1***"),
    (r"(\s(?:-u|--user)[\s=]?[\"']?(?!\d+:)[^\s:\"']+:)(?![$*])[^\s\"'\\]+", r"\1***"))]
SAMAR.append((re.compile(r"\b(?:gh[pousr]_|github_pat_|glpat-|xox[abprs]-|sk-|[sr]k_(?:live|test)_|AKIA|ASIA|AIza|pypi-|eyJ)[\w.-]{12,}"
                         r"|\b(?:npm|hf)_[A-Za-z0-9]{20,}|\b\d{8,10}:AA[\w-]{20,}"), "***"))


def samar(entri: str) -> str:
    """Entri izin yang dicetak: URL tinggal skema + host (userinfo, jalur, query bisa memuat token; 19C butir 8), sisa
    entri sesudah URL ikut dibuang; di luar URL, nilai yang bentuknya seperti token/sandi menjadi `***` (1.7.1)."""
    akhir = ")" if entri.endswith(")") else ""
    isi = entri[:-1] if akhir else entri
    m = re.search(r"([A-Za-z][A-Za-z0-9+.-]*)://([^/?#\s\"'`()]*)", isi)
    if m:
        host = m.group(2).rsplit("@", 1)[-1]
        if not re.fullmatch(r"(\[[0-9A-Fa-f:.]+\]|[\w.*-]*)(:(\d+|\*))?", host):
            host = "***"  # bukan bentuk host[:port]: bisa jadi userinfo yang memuat `/`
        isi = f"{isi[:m.start()]}{m.group(1)}://{host}/..."
    for pola, ganti in SAMAR:
        isi = pola.sub(ganti, isi)
    return isi + akhir


def matcher_tambahan(cp: dict, ck: dict, skrip_kit: set[str]) -> list[str]:
    """Matcher yang ada di settings proyek untuk skrip hook KIT tetapi tidak di settings kit (hilang bila ditimpa)."""
    def per_skrip(cfg: dict) -> dict[tuple[str, str], set[str]]:
        hasil: dict[tuple[str, str], set[str]] = {}
        for acara, daftar in cfg.get("hooks", {}).items():
            for e in daftar:
                token = {x.strip() for x in str(e.get("matcher") or "*").split("|") if x.strip()}
                if token & {"*", ".*"}:
                    token = {"*"}
                for h in e.get("hooks", []):
                    for skrip in skrip_kit & set(re.findall(r"[\w.-]+\.py\b", json.dumps(h))):
                        hasil.setdefault((acara, skrip), set()).update(token)
        return hasil

    kit_, proyek_ = per_skrip(ck), per_skrip(cp)
    dipakai = {skrip for _, skrip in kit_}  # skrip yang didaftarkan settings kit (bukan pagar.py lama)
    hasil = []
    for (acara, skrip), token in sorted(proyek_.items()):
        punya = kit_.get((acara, skrip), set())
        lebih = sorted(token - punya)
        if skrip in dipakai and "*" not in punya and lebih:
            hasil.append(f"{acara} {skrip}: {', '.join('semua alat' if x == '*' else x for x in lebih)}")
    return hasil


def temuan_isi(proyek: Path, kit: Path, b: dict[str, tuple[str, str]]) -> list[str]:
    """Saran pemindahan isi khusus proyek untuk berkas yang beda isi (agar bisa ditimpa)."""
    t = []
    st = lambda j: b.get(j, ("", ""))[1]
    # Berkas yang identik dengan kit versi proyek hanya tertinggal versi, tanpa isi proyek untuk dipindah (P3).
    pindah = lambda j: st(j) == "BEDA-ISI" and keadaan_lokal(proyek, kit, j) != "tertinggal"
    if pindah("AGENTS.md"):
        t.append("`AGENTS.md` beda dari kit: nama/identitas proyek dan aturan khusus proyek dipindah ke "
                 "`.agents/rules/proyek-identitas.md` / `proyek-*.md`, perbaikan umum dibawa ke kit, lalu timpa.")
    if pindah("tools/daftar_rahasia.py"):
        t.append("`tools/daftar_rahasia.py` beda: tambahan proyek (pola/folder rahasia) dipindah ke "
                 "`tools/daftar_rahasia_proyek.py` (POLA_BERKAS_RAHASIA, POLA_JALUR_RAHASIA, POLA_FOLDER_RAHASIA, "
                 "POLA_ISI_RAHASIA; hanya menambah), lalu timpa.")
    if pindah(".claude/hooks/test_guards.py"):
        t.append("`.claude/hooks/test_guards.py` beda: kasus uji khusus proyek dipindah ke "
                 "`.claude/hooks/test_pagar_proyek.py` (dijalankan di langkah uji), lalu timpa.")
    drp = proyek / "tools" / "daftar_rahasia_proyek.py"
    if drp.is_file() and (kit / "tools" / "daftar_rahasia.py").is_file():
        import importlib.util
        spec = importlib.util.spec_from_file_location("daftar_rahasia_kit", kit / "tools" / "daftar_rahasia.py")
        modul = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(modul)  # type: ignore[union-attr]
            isi = modul.baca_tambahan_proyek(str(drp))
            t.append("`tools/daftar_rahasia_proyek.py` (tinjau; hanya menambah): " + "; ".join(
                f"{k}: {', '.join(x if isinstance(x, str) else f'{x[0]} (regex {len(x[1].pattern)} karakter)' for x in v)}" for k, v in isi.items()))
        except Exception as e:  # noqa: BLE001
            t.append(f"`tools/daftar_rahasia_proyek.py` TIDAK SAH ({e}): pagar akan menolak semua perintah; perbaiki dulu.")
    sp, sk = proyek / ".claude" / "settings.json", kit / ".claude" / "settings.json"
    if st(".claude/settings.json") == "BEDA-ISI" and sp.is_file() and sk.is_file():
        try:
            cp = json.loads(sp.read_text(encoding="utf-8-sig"))
            ip = cp.get("permissions", {})
            ck = json.loads(sk.read_text(encoding="utf-8"))
            ik = ck.get("permissions", {})
            tambah = {k: sorted(set(ip.get(k, [])) - set(ik.get(k, []))) for k in ("deny", "ask", "allow")}
            # Entri yang ada di kit versi proyek tetapi dihapus di kit baru bukan "izin milik proyek" (temuan Databeat
            # 1.3.2: ask git push dihapus kit 1.3.2 lalu disarankan dikembalikan).
            # Riwayat semua tag kit, bukan hanya tag versi proyek: entri yang dipertahankan proyek tetap dikenali
            # pada pembaruan berikutnya (temuan Databeat 1.3.3).
            riwayat = izin_settings_per_tag(kit)
            dihapus: dict[str, list[str]] = {}
            for k, v in tambah.items():
                for x in v:
                    di = tag_penghapusan(riwayat, k, x)
                    if di:
                        dihapus.setdefault(di, []).append(f"{k}: {x}")
            sudah = {x.split(": ", 1)[1] for v in dihapus.values() for x in v}
            tambah = {k: [x for x in v if x not in sudah] for k, v in tambah.items()}
            tambah = {k: v for k, v in tambah.items() if v}
            for di, isi in sorted(dihapus.items()):
                t.append(f"`.claude/settings.json`: DIPERTAHANKAN PROYEK, dihapus kit di {di} (sah bila disengaja; ikuti "
                         "kit bila setuju dengan perubahannya, lihat CHANGELOG): " + ", ".join(map(samar, isi)) + ".")
            if tambah:
                t.append("`.claude/settings.json`: ambil versi kit lalu tambahkan kembali izin milik proyek: "
                         + "; ".join(f"{k}: {', '.join(map(samar, v))}" for k, v in tambah.items())
                         + ". Izin `allow` tambahan proyek perlu alasan tercatat.")
            # Hook proyek hilang diam-diam bila versi kit diambil (temuan Spectrack). `pagar.py` lama: lihat temuan_warisan.
            # Hanya nama skripnya yang dicetak: perintah hook bisa memuat URL webhook atau token (19C butir 8).
            skrip_kit = {f.name for f in (kit / ".claude" / "hooks").glob("*.py")} | {"pagar.py"}
            nama = lambda h: re.findall(r"[\w.-]+\.(?:py|mjs|cjs|js|ts|sh|ps1)\b", json.dumps(h))
            milik = [f"{acara} ({e.get('matcher', 'semua')}): {', '.join(nama(h)) or h.get('type', '?') + ' tanpa nama skrip'}"
                     for acara, daftar in cp.get("hooks", {}).items()
                     for e in daftar for h in e.get("hooks", []) if not skrip_kit & set(nama(h))]
            if milik:
                t.append("`.claude/settings.json`: HOOK MILIK PROYEK, tidak ada di kit dan hilang bila versi kit diambil "
                         "begitu saja; tambahkan kembali: " + "; ".join(milik) + ".")
            lebih = matcher_tambahan(cp, ck, {f.name for f in (kit / ".claude" / "hooks").glob("*.py")})
            if lebih:
                t.append("`.claude/settings.json`: MATCHER TAMBAHAN PROYEK pada skrip hook kit, hilang bila versi kit "
                         "diambil begitu saja; tambahkan kembali: " + "; ".join(lebih) + ".")
        except (ValueError, AttributeError, TypeError):
            pass  # temuan_warisan sudah melaporkan settings.json yang tidak terbaca
    return t


def _bagian(teks: str) -> dict[str, list[str]]:
    """Pecah teks markdown menurut baris judul (`#...`), di luar blok kode; garis pemisah `# ====` diabaikan."""
    hasil: dict[str, list[str]] = {"(awal berkas)": []}
    judul, dalam = "(awal berkas)", False
    for ln in normal(teks).split("\n"):
        if ln.startswith("```"):
            dalam = not dalam
        if not dalam and ln.startswith("#") and not re.fullmatch(r"#\s*[=\-_*~]{3,}\s*", ln):
            judul = re.sub(r"\s+", " ", ln.strip())
            hasil.setdefault(judul, [])
            continue
        if ln.strip():
            hasil[judul].append(ln.strip())
    return hasil


def _dasar_kit(proyek: Path, kit: Path, jalur: str, sumber: Path) -> tuple[str, str]:
    """Teks pembanding: kit versi proyek (tag git v<versi> di folder kit) bila ada, kalau tidak kit sekarang.
    Dengan dasar versi proyek, perubahan kit yang sah tidak dihitung sebagai isi proyek."""
    lama = isi_kit_pada_versi_proyek(proyek, kit, jalur)
    if lama is not None:
        return lama.decode("utf-8", "replace"), f"kit {rujukan_dasar(proyek)[0]}"
    return sumber.read_text(encoding="utf-8", errors="replace"), "kit sekarang"


def isi_proyek_per_berkas(proyek: Path, kit: Path, b: dict[str, tuple[str, str]]) -> dict[str, str]:
    """Isi khusus proyek yang menumpang di berkas markdown KELAS TIMPA (akan hilang saat ditimpa): bagian (judul)
    yang tidak ada di kit, dan bagian yang ada tetapi punya baris tambahan. Mis. blok `# D1.` di modul kit."""
    t: dict[str, str] = {}
    peta = peta_kit(kit)
    for jalur, (kelas, status) in sorted(b.items()):
        if kelas != "TIMPA" or status != "BEDA-ISI" or not jalur.endswith(".md") or jalur.startswith("docs/standards/playbook/"):
            continue
        if not (proyek / jalur).is_file() or jalur not in peta:
            continue
        dasar, asal = _dasar_kit(proyek, kit, jalur, peta[jalur])
        a, k = _bagian((proyek / jalur).read_text(encoding="utf-8", errors="replace")), _bagian(dasar)
        baru = [j for j in a if j not in k and a[j]]
        tambah = []
        for j in a:
            if j in k:
                n = len(set(a[j]) - set(k[j]))
                if n:
                    tambah.append((n, j))
        if not baru and not tambah:
            continue
        potong = lambda x: x if len(x) <= 70 else x[:67] + "..."
        bagian_teks = []
        if baru:
            bagian_teks.append("bagian yang tidak ada di kit: " + "; ".join(potong(j) for j in baru[:12]) +
                               (f" (+{len(baru) - 12} lagi)" if len(baru) > 12 else ""))
        if tambah:
            tambah.sort(reverse=True)
            bagian_teks.append("baris tambahan di bagian kit: " + "; ".join(f"{potong(j)} (+{n} baris)" for n, j in tambah[:12]) +
                               (f" (+{len(tambah) - 12} lagi)" if len(tambah) > 12 else ""))
        t[jalur] = (f"`{jalur}` ISI PROYEK DI BERKAS KIT (pembanding: {asal}); hilang bila ditimpa: " + " | ".join(bagian_teks) +
                    ". Pindahkan dulu ke `.agents/rules/proyek-*.md` (bagian ini ada di berkas TIMPA).")
    return t


TEMPLAT_DOKUMEN_DOCS = ("DATABASE.md", "CODE.md", "LESSONS.md")  # sejak 1.3.0: templat root kit -> docs/ proyek


def temuan_templat_docs(proyek: Path, kit: Path) -> list[str]:
    """Templat dokumen proyek (sejak 1.3.0) yang ada di kit tetapi belum ada di `docs/` proyek."""
    kurang = [n for n in TEMPLAT_DOKUMEN_DOCS if (kit / n).is_file() and not (proyek / "docs" / n).is_file()]
    if not kurang:
        return []
    return [f"DOKUMEN BARU belum ada di proyek: {', '.join('docs/' + n for n in kurang)}. Buat dari templat kit dan isi "
            "dari kode nyata proyek (KIT_UPDATE.md langkah 8B butir 10; proyek tanpa database mengisi DATABASE.md "
            "dengan \"Tidak berlaku: <alasan>\")."]


BAGIAN_BARU_PROYEK = {"docs/PROJECT.md": [("Daftar Risiko", "1.3.0", "modul dokumentasi-dan-laporan B3")]}


def temuan_bagian_baru(proyek: Path) -> list[str]:
    """Bagian baru (sejak versi kit tertentu) yang diharapkan ada di berkas PROYEK yang tidak pernah ditimpa kit."""
    t = []
    for jalur, daftar in BAGIAN_BARU_PROYEK.items():
        f = proyek / jalur
        if not f.is_file():
            continue
        isi = f.read_text(encoding="utf-8", errors="replace").lower()
        for judul, sejak, rujukan in daftar:
            if judul.lower() not in isi:
                t.append(f"BAGIAN BARU belum ada di `{jalur}`: \"{judul}\" (sejak AgentForge {sejak}; {rujukan}).")
    return t


def temuan_isi_proyek(proyek: Path, kit: Path, b: dict[str, tuple[str, str]]) -> list[str]:
    return list(isi_proyek_per_berkas(proyek, kit, b).values())


DASAR_TAG: str | None = None  # --dasar <tag kit lama>; bawaan: tag dari .agentforge-version proyek


def rujukan_dasar(proyek: Path) -> list[str]:
    """Rujukan git di folder kit untuk "kit versi proyek": --dasar bila diberikan, kalau tidak v<versi> lalu <versi>."""
    if DASAR_TAG:
        return [DASAR_TAG] if re.fullmatch(r"[A-Za-z0-9][\w./-]*", DASAR_TAG) else []
    v = versi(proyek)
    return [f"v{v}", v] if re.fullmatch(r"\d+(\.\d+){1,2}", v) else []


def jalur_asal_di_kit(kit: Path, jalur: str) -> str:
    """Jalur berkas di kit untuk jalur proyek (balikan arah salin: berkas root, folder sama, dan folder yang dipetakan
    ulang seperti playbook/ -> docs/standards/playbook/). Bila berkasnya sudah tidak ada di kit sekarang, tebak dari
    PETA_ROOT lalu jalur yang sama."""
    asal = peta_kit(kit).get(jalur)
    if asal is not None:
        return asal.relative_to(kit).as_posix()
    return next((k for k, tujuan in PETA_ROOT.items() if tujuan == jalur), jalur)


def tag_ada(kit: Path, rujukan: str) -> bool:
    try:
        r = subprocess.run(["git", "-C", str(kit), "rev-parse", "--verify", "--quiet", f"{rujukan}^{{commit}}"],
                           capture_output=True, timeout=20)
    except Exception:  # noqa: BLE001
        return False
    return r.returncode == 0


def isi_kit_pada_versi_proyek(proyek: Path, kit: Path, jalur: str) -> bytes | None:
    """Isi berkas kit pada tag versi proyek (`v<versi>` di folder kit), atau None bila tidak bisa dipastikan."""
    if not rujukan_dasar(proyek) or not (kit / ".git").exists():
        return None
    asal = jalur_asal_di_kit(kit, jalur)
    for rujukan in rujukan_dasar(proyek):
        try:
            r = subprocess.run(["git", "-C", str(kit), "show", f"{rujukan}:{asal}"], capture_output=True, timeout=20)
        except Exception:  # noqa: BLE001
            return None
        if r.returncode == 0:
            return r.stdout
    return None


def _kunci_versi(tag: str) -> tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", tag))


def izin_settings_per_tag(kit: Path) -> list[tuple[str, dict]]:
    """[(tag, permissions)] untuk semua tag `v<angka>` di folder kit, urut versi naik; kosong bila bukan repo git."""
    if not (kit / ".git").exists():
        return []
    try:
        r = subprocess.run(["git", "-C", str(kit), "tag", "-l", "v[0-9]*"], capture_output=True, text=True, timeout=20)
    except Exception:  # noqa: BLE001
        return []
    hasil = []
    for tag in sorted((x for x in r.stdout.split() if re.fullmatch(r"v\d+(\.\d+)*", x)), key=_kunci_versi):
        try:
            s = subprocess.run(["git", "-C", str(kit), "show", f"{tag}:.claude/settings.json"], capture_output=True,
                               timeout=20)
            izin = json.loads(s.stdout.decode("utf-8")).get("permissions", {}) if s.returncode == 0 else None
        except Exception:  # noqa: BLE001
            izin = None
        if isinstance(izin, dict):
            hasil.append((tag, izin))
    return hasil


def tag_penghapusan(riwayat: list[tuple[str, dict]], jenis: str, entri: str) -> str | None:
    """Tag pertama yang tidak lagi memuat entri yang pernah ada di tag kit sebelumnya; None bila tidak pernah ada."""
    pernah = False
    for tag, izin in riwayat:
        ada = entri in izin.get(jenis, [])
        if pernah and not ada:
            return tag
        pernah = pernah or ada
    return None


def beda_baris(a: str, b: str) -> tuple[int, int]:
    """Jumlah baris (ditambah, dihapus) dari a ke b setelah nama kit dinormalkan."""
    tambah = hapus = 0
    for ln in difflib.unified_diff(normal(a).splitlines(), normal(b).splitlines(), lineterm="", n=0):
        if ln.startswith("+") and not ln.startswith("+++"):
            tambah += 1
        elif ln.startswith("-") and not ln.startswith("---"):
            hapus += 1
    return tambah, hapus


def ket_beda_kit_baru(proyek: Path, jalur: str, sumber: Path) -> str:
    """"beda dengan kit baru: N baris": terlihat langsung bila perbaikan lokal sudah diadopsi kit."""
    t, h = beda_baris((proyek / jalur).read_text(encoding="utf-8", errors="replace"),
                      sumber.read_text(encoding="utf-8", errors="replace"))
    return f"beda dengan kit baru: {t + h} baris (+{t}/-{h})" if t + h else "isi sama dengan kit baru (hanya beda penulisan)"


def keadaan_lokal(proyek: Path, kit: Path, jalur: str) -> str:
    """Untuk berkas TIMPA yang beda: "tertinggal" (sama dengan kit versi proyek), "diubah" (diubah lokal), atau
    "tidak-pasti" (tag kit versi proyek tidak ada di folder kit) atau "tidak-ada-di-tag" (tag ada, berkas tidak ada
    di tag itu)."""
    lama = isi_kit_pada_versi_proyek(proyek, kit, jalur)
    if lama is None:
        rujukan = rujukan_dasar(proyek)
        if rujukan and (kit / ".git").exists() and any(tag_ada(kit, r) for r in rujukan):
            return "tidak-ada-di-tag"
        return "tidak-pasti"
    sama = normal(lama.decode("utf-8", "replace")) == normal((proyek / jalur).read_bytes().decode("utf-8", "replace"))
    return "tertinggal" if sama else "diubah"


def keterangan_versi(proyek: Path, kit: Path, jalur: str, kelas: str, sumber: Path) -> str:
    """Keterangan untuk BEDA-ISI: TIMPA tertinggal versi / diubah lokal / tidak bisa dipastikan; BANDING yang di kit
    tidak berubah sejak versi proyek = beda hanya tambahan proyek (temuan Databeat 1.2.5-1.3.0)."""
    dasar = (rujukan_dasar(proyek) or ["(tidak ada)"])[0]
    if kelas == "TIMPA":
        k = keadaan_lokal(proyek, kit, jalur)
        if k == "tertinggal":
            return f" [TERTINGGAL VERSI: identik dengan kit {dasar}, tanpa perubahan lokal; aman ditimpa]"
        if k == "diubah":
            return (f" [DIUBAH LOKAL: beda dengan kit {dasar}; {ket_beda_kit_baru(proyek, jalur, sumber)}; JANGAN ditimpa "
                    "sebelum perbaikan lokal dibawa ke kit (skrip PowerShell menulisnya sebagai komentar)]")
        if k == "tidak-ada-di-tag":
            return (f" [TIDAK BISA DIPASTIKAN: tag kit {dasar} ada, tetapi berkas ini tidak ada di tag itu (berkas buatan "
                    "proyek atau dari versi lain); periksa manual sebelum menimpa]")
        return (f" [TIDAK BISA DIPASTIKAN: tag kit {dasar} tidak ada di folder kit (jalankan `git -C <kit> fetch --tags` "
                "atau beri --dasar <tag>); periksa manual sebelum menimpa]")
    lama = isi_kit_pada_versi_proyek(proyek, kit, jalur)
    if kelas == "BANDING" and lama is not None and \
            normal(lama.decode("utf-8", "replace")) == normal(sumber.read_bytes().decode("utf-8", "replace")):
        return f" [KIT TIDAK BERUBAH sejak {dasar}: beda = tambahan proyek saja; pertahankan versi proyek]"
    return ""


def banding(kit: Path, proyek: Path) -> tuple[list[tuple[str, str, str, str]], list[str]]:
    baris = []
    peta = peta_kit(kit)
    dipadankan: set[str] = set()
    for jalur, sumber in sorted(peta.items()):
        kelas = kelas_dari(jalur)
        target = proyek / jalur
        lama = [p for p in PADANAN.get(jalur, []) if (proyek / p).is_file()]
        if not target.is_file() and lama:
            dipadankan.update(lama)
            baris.append((jalur, kelas, "GANTI-NAMA", f"padanan di proyek: {', '.join(lama)}; {SARAN_GANTI_NAMA}"))
            continue
        status = "BARU" if not target.is_file() else status_isi(target, sumber)
        if jalur == ".agents/rules/proyek-identitas.md" and status == "BARU":
            baris.append((jalur, kelas, status, SARAN_IDENTITAS))
            continue
        if lama:  # dua nama berdampingan
            dipadankan.update(lama)
            baris.append((jalur, kelas, "GANTI-NAMA", f"nama lama juga ada: {', '.join(lama)}; {SARAN_GANTI_NAMA}"))
        saran = SARAN.get((kelas, status), "-")
        if status == "BEDA-ISI" and kelas in ("TIMPA", "BANDING"):
            ket = keterangan_versi(proyek, kit, jalur, kelas, sumber)
            if ket.startswith(" [TERTINGGAL VERSI"):  # aman ditimpa: jangan diawali "TINJAU"
                saran = "timpa dari kit (setelah ACC)"
            saran += ket
        baris.append((jalur, kelas, status, saran))
    # Berkas proyek di folder kelolaan kit yang tidak ada di kit (mis. modul tambahan, subagen bernama lain).
    for folder in (".claude/hooks", ".claude/agents", ".claude/skills", ".agents/rules", ".agents/hooks",
                   ".agents/agents", ".agents/skills", "tools"):
        for f in sorted((proyek / folder).rglob("*")) if (proyek / folder).is_dir() else []:
            rel = f.relative_to(proyek).as_posix()
            if f.is_file() and rel not in peta and rel not in dipadankan and not dilewati(rel):
                baris.append((rel, "PROYEK", "HANYA-PROYEK",
                              "dihapus dari kit 1.7.3; hapus setelah rujukannya dibetulkan (KIT_UPDATE.md)" if rel in DIHAPUS_KIT
                              else "biarkan; periksa apakah padanan kit bernama lain (mis. nama subagen)"))
    b = {j: (k, s) for j, k, s, _ in baris}
    return baris, (temuan_warisan(proyek, kit) + temuan_isi(proyek, kit, b) + temuan_isi_proyek(proyek, kit, b)
                   + temuan_templat_docs(proyek, kit) + temuan_bagian_baru(proyek))


def _versi_tidak_valid_aman(kit: Path) -> bool:
    """Uji: .agentforge-version berisi opsi git -> pembanding jatuh ke 'kit sekarang' (tanpa menyentuh proyek asli)."""
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / ".agentforge-version").write_text("--output=x\n", encoding="utf-8")
        return _dasar_kit(Path(t), kit, "AGENTS.md", kit / "AGENTS.md")[1] == "kit sekarang"


def _uji_settings_dihapus_kit() -> bool:
    with tempfile.TemporaryDirectory() as t:
        k, p = Path(t) / "kit", Path(t) / "proyek"
        for d in (k / ".claude", p / ".claude"):
            d.mkdir(parents=True)
        g = lambda *a: subprocess.run(["git", "-c", "user.email=u@x", "-c", "user.name=u", "-C", str(k), *a], capture_output=True)
        g("init", "-q")
        lama = {"permissions": {"deny": ["Read(.env)"], "ask": ["Bash(git push)"]}}
        (k / ".claude" / "settings.json").write_text(json.dumps(lama), encoding="utf-8")
        g("add", "."); g("commit", "-q", "-m", "v1"); g("tag", "v1.0")
        (k / ".claude" / "settings.json").write_text(json.dumps({"permissions": {"deny": ["Read(.env)"], "ask": []}}), encoding="utf-8")
        g("commit", "-qam", "v2"); g("tag", "v2.0")
        proyek_set = {"permissions": {"deny": ["Read(.env)"], "ask": ["Bash(git push)", "Bash(npm publish)"]}}
        (p / ".claude" / "settings.json").write_text(json.dumps(proyek_set), encoding="utf-8")
        (p / ".agentforge-version").write_text("1.0\n", encoding="utf-8")
        ok = True
        for versi_proyek in ("1.0", "2.0"):  # 2.0: proyek sudah memakai kit tanpa entri itu (temuan Databeat 1.3.3)
            (p / ".agentforge-version").write_text(versi_proyek + "\n", encoding="utf-8")
            w = [x for x in temuan_isi(p, k, {".claude/settings.json": ("BANDING", "BEDA-ISI")}) if "settings.json" in x]
            dh = [x for x in w if "DIPERTAHANKAN PROYEK, dihapus kit di v2.0" in x]
            mp = [x for x in w if "izin milik proyek" in x]
            ok = ok and len(dh) == 1 and "git push" in dh[0] and len(mp) == 1 and "npm publish" in mp[0] \
                and "git push" not in mp[0]
        return ok


def _uji_hook_proyek() -> bool:
    """Hook milik proyek di settings.json disebut; hook kit (bentuk apa pun) dan pagar.py lama tidak (temuan Spectrack)."""
    with tempfile.TemporaryDirectory() as t:
        k, p = Path(t) / "kit", Path(t) / "proyek"
        h = lambda cocok, **x: {"matcher": cocok, "hooks": [{"type": "command", **x}]}
        for d, hook in ((k, {"PreToolUse": [h("Bash", command="sh run_hook.sh guard_bash.py")]}),
                        (p, {"PreToolUse": [h("Bash", command="python", args=[".claude/hooks/guard_bash.py"]),
                                            h("Bash", command="python .claude/hooks/pagar.py"),
                                            h(".*", command="node", args=[".claude/hooks/pagar.mjs"], onFailure="block"),
                                            h("Edit", command="python cek_guard_bash.py --url https://contoh.uji/kait/RAHASIA")],
                             "Stop": [{"hooks": [{"type": "command", "command": "sh catat-proyek.sh"}]}]})):
            (d / ".claude" / "hooks").mkdir(parents=True)
            (d / ".claude" / "settings.json").write_text(json.dumps({"hooks": hook}), encoding="utf-8")
        (k / ".claude" / "hooks" / "guard_bash.py").write_text("x\n", encoding="utf-8")
        def temuan(kata: str) -> list[str]:
            return [x for x in temuan_isi(p, k, {".claude/settings.json": ("BANDING", "BEDA-ISI")}) if kata in x]
        w = temuan("HOOK MILIK PROYEK")
        ok = len(w) == 1 and "pagar.mjs" in w[0] and "PreToolUse" in w[0] and "catat-proyek.sh" in w[0] \
            and " guard_bash.py" not in w[0] and "pagar.py" not in w[0] \
            and "cek_guard_bash.py" in w[0] and "RAHASIA" not in w[0]  # nama skrip utuh; isi perintah tidak dicetak
        sp = p / ".claude" / "settings.json"
        sp.write_text(sp.read_text(encoding="utf-8"), encoding="utf-8-sig")  # PowerShell 5 menulis BOM
        ok = ok and temuan("HOOK MILIK PROYEK") == w
        sp.write_text("{rusak", encoding="utf-8")
        return ok and any("tidak bisa dibaca sebagai JSON" in x for x in temuan_warisan(p))


def _temuan_settings(kit_set: dict, proyek_set: dict) -> str:
    with tempfile.TemporaryDirectory() as t:
        k, p = Path(t) / "kit", Path(t) / "proyek"
        for d, isi in ((k, kit_set), (p, proyek_set)):
            (d / ".claude" / "hooks").mkdir(parents=True)
            (d / ".claude" / "settings.json").write_text(json.dumps(isi), encoding="utf-8")
        for n in ("guard_bash.py", "guard_files.py", "stop_check.py"):
            (k / ".claude" / "hooks" / n).write_text("x\n", encoding="utf-8")
        return "\n".join(temuan_isi(p, k, {".claude/settings.json": ("BANDING", "BEDA-ISI")}))


def _uji_samar_url() -> bool:
    izin = ["Bash(curl https://pemakai:sandi-uji@contoh.uji:8443/kait/jalur-uji?k=nilai-uji)",  # data palsu uji penyamaran; pindai-rahasia: abaikan
            "WebFetch(https://contoh.uji/a/jalur-uji:*)", "Bash(git ls-remote ssh://nama-uji@[::1]/repo-uji.git)",
            "Bash(curl https://nama-uji:san/di-uji@contoh.uji/x)", "Read(docs/**)"]
    teks = _temuan_settings({"permissions": {}}, {"permissions": {"allow": izin}})
    return ("Bash(curl https://contoh.uji:8443/...)" in teks and "WebFetch(https://contoh.uji/...)" in teks
            and "Bash(git ls-remote ssh://[::1]/...)" in teks and "Bash(curl https://***/...)" in teks
            and "Read(docs/**)" in teks
            and not any(x in teks for x in ("sandi-uji", "jalur-uji", "nilai-uji", "nama-uji", "repo-uji", "di-uji", "pemakai")))


def _uji_samar_token() -> bool:
    """Nilai mirip token/sandi di luar URL disamarkan; entri izin biasa dicetak apa adanya."""
    n = "nilai-uji7"
    t40 = "Ab1" * 14
    harus = {f"Bash(GH_TOKEN={n} gh pr list:*)": "Bash(GH_TOKEN=*** gh pr list:*)",
             f"Bash(export API_KEY='{n} x' && npm test)": "Bash(export API_KEY=*** && npm test)",
             f"Bash(MYSQL_PWD={n} mysql -u x)": "Bash(MYSQL_PWD=*** mysql -u x)",
             f"Bash(psql --password={n}:*)": "Bash(psql --password=***:*)",
             f"Bash(vercel --token {n} deploy)": "Bash(vercel --token *** deploy)",
             f"Bash(env DB_PASSWORD=a({n})b npm test)": "Bash(env DB_PASSWORD=*** npm test)",
             f'Bash(curl -H "Authorization: Bearer {n}" x)': 'Bash(curl -H "Authorization: ***" x)',
             f'Bash(curl -H \\"X-Api-Key:{n}\\" x)': 'Bash(curl -H \\"X-Api-Key:***\\" x)',
             f"Bash(cek Bearer {n})": "Bash(cek Bearer ***)",
             f"Bash(curl {'-' + 'u'} nama:{n} x)": f"Bash(curl {'-' + 'u'} nama:*** x)",  # dirakit: gitleaks curl-auth-user
             f"Bash(login ghp_{t40})": "Bash(login ***)",
             f"Bash(kirim npm_{t40} glpat-{t40})": "Bash(kirim *** ***)",
             f"Bash(X_SECRET={n} curl https://contoh.uji/{n})": "Bash(X_SECRET=*** curl https://contoh.uji/...)"}
    biasa = ["Read(**/*.key)", "Read(**/.env.*)", "Bash(npm run token:*)", "Bash(gh auth token:*)", "Bash(gh secret list:*)",
             "Bash(TOKEN=$GH_TOKEN npm test)", "Bash(API_KEY=* npm test)", "Bash(ssh -o StrictHostKeyChecking=no x:*)",
             "Bash(llm --max-tokens=4096:*)", "Bash(npm_config_cache=.cache npm ci)", "Bash(docker run -u 1000:1000 x)",
             "Bash(pytest -k token:*)", "Bash(task-runner-panjang:*)", "WebFetch(domain:contoh.uji)", "mcp__basis__get_token",
             "Bash(python -c \"print('a=b')\")", "Bash(NODE_ENV=test npm test)"]
    salah = {k: samar(k) for k, v in {**harus, **{b: b for b in biasa}}.items() if samar(k) != v}
    for k, v in salah.items():
        print(f"  samar: {k} -> {v}")
    teks = _temuan_settings({"permissions": {}}, {"permissions": {"allow": list(harus) + biasa}})
    return not salah and n not in teks and t40 not in teks


def _uji_matcher_proyek() -> bool:
    h = lambda cocok, skrip: {"matcher": cocok, "hooks": [{"type": "command", "command": f"sh run_hook.sh {skrip}"}]}
    kit = {"hooks": {"PreToolUse": [h("Bash|PowerShell", "guard_bash.py"), h("Read|Edit", "guard_files.py")],
                     "Stop": [{"hooks": [{"type": "command", "command": "sh run_hook.sh stop_check.py"}]}]}}
    sama = _temuan_settings(kit, kit)
    sempit = _temuan_settings(kit, {"hooks": {"PreToolUse": [h("Bash", "guard_bash.py")]}})
    lebar = _temuan_settings(kit, {"hooks": {
        "PreToolUse": [h("Bash|PowerShell|Monitor", "guard_bash.py"), h("Read|Edit", "guard_files.py"),
                       h("mcp__berkas__baca", "guard_files.py"), h("Bash", "pagar_milik_proyek.py")],
        "PostToolUse": [h(".*", "guard_bash.py")]}})
    return ("MATCHER TAMBAHAN" not in sama and "MATCHER TAMBAHAN" not in sempit
            and "PreToolUse guard_bash.py: Monitor;" in lebar and "PreToolUse guard_files.py: mcp__berkas__baca." in lebar
            and "PostToolUse guard_bash.py: semua alat" in lebar and "pagar_milik_proyek.py: " not in lebar)


def _uji_skrip_peringatan() -> bool:
    """Peringatan "jangan sebagian" ada di atas perintah salin pertama, hanya bila ada berkas yang dikomentari."""
    with tempfile.TemporaryDirectory() as t:
        k, p = Path(t) / "kit", Path(t) / "proyek"
        for d, isi in ((k, "# 1. Aturan\nbaru\n"), (p, "# 1. Aturan\nlama\n")):
            d.mkdir()
            (d / "AGENTS.md").write_text(isi, encoding="utf-8")
        (k / "CLAUDE.md").write_text("x\n", encoding="utf-8")
        beda = skrip_powershell(k, p, [("CLAUDE.md", "TIMPA", "BARU", ""), ("AGENTS.md", "TIMPA", "BEDA-ISI", "")])
        biasa = skrip_powershell(k, p, [("CLAUDE.md", "TIMPA", "BARU", "")])
        return -1 < beda.find("JANGAN dijalankan sebagian") < beda.find("Copy-Item") and "sebagian" not in biasa


def _uji_bagian_baru() -> bool:
    with tempfile.TemporaryDirectory() as t:
        p = Path(t)
        (p / "docs").mkdir()
        (p / "docs" / "PROJECT.md").write_text("# Proyek\n", encoding="utf-8")
        ada = temuan_bagian_baru(p)
        (p / "docs" / "PROJECT.md").write_text("# Proyek\n## Daftar Risiko\n", encoding="utf-8")
        return len(ada) == 1 and "Daftar Risiko" in ada[0] and temuan_bagian_baru(p) == []


def _uji_templat_docs() -> bool:
    """docs/DATABASE.md belum ada -> disebut; docs/CODE.md ada -> tidak disebut; kit tanpa templat -> tanpa temuan."""
    with tempfile.TemporaryDirectory() as t:
        k, p = Path(t) / "kit", Path(t) / "proyek"
        k.mkdir(); (p / "docs").mkdir(parents=True)
        for n in TEMPLAT_DOKUMEN_DOCS:
            (k / n).write_text("templat\n", encoding="utf-8")
        (p / "docs" / "CODE.md").write_text("isi\n", encoding="utf-8")
        t1 = temuan_templat_docs(p, k)
        ok = len(t1) == 1 and "docs/DATABASE.md" in t1[0] and "docs/LESSONS.md" in t1[0] and "docs/CODE.md" not in t1[0]
        for n in TEMPLAT_DOKUMEN_DOCS:
            (k / n).unlink()
        return ok and temuan_templat_docs(p, k) == []


def _uji_dasar_tidak_sah() -> bool:
    with tempfile.TemporaryDirectory() as t:
        r = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--kit", t, "--proyek", t, "--dasar=--x"],
                           capture_output=True, text=True, timeout=60)
        return r.returncode == 2 and "bukan nama tag yang sah" in r.stderr


def _uji_keterangan_versi() -> bool:
    """Kit git sementara dengan tag v1.0: TIMPA proyek = isi kit v1.0 -> TERTINGGAL VERSI; BANDING kit tak berubah ->
    KIT TIDAK BERUBAH; TIMPA proyek yang diubah lokal -> tanpa keterangan."""
    with tempfile.TemporaryDirectory() as t:
        k, p = Path(t) / "kit", Path(t) / "proyek"
        for d in (k / "tools", p / "tools"):
            d.mkdir(parents=True)
        (k / "tools" / "a.py").write_text("v1\n", encoding="utf-8")
        (k / "tools" / "b.py").write_text("v1\n", encoding="utf-8")
        (k / ".gitattributes").write_text("* text=auto\n", encoding="utf-8")
        g = lambda *x: subprocess.run(["git", "-C", str(k), "-c", "user.email=u@x", "-c", "user.name=u", *x],
                                      capture_output=True)
        g("init", "-q"); g("add", "-A"); g("commit", "-q", "-m", "1"); g("tag", "v1.0")
        (k / "tools" / "a.py").write_text("v2\n", encoding="utf-8")
        (k / "tools" / "b.py").write_text("v2\n", encoding="utf-8")
        g("commit", "-qam", "2")
        (p / ".agentforge-version").write_text("1.0\n", encoding="utf-8")
        (p / "tools" / "a.py").write_text("v1\n", encoding="utf-8")
        (p / "tools" / "b.py").write_text("v1 lokal\n", encoding="utf-8")
        (p / ".gitattributes").write_text("* text=auto\nvendor/** -text\n", encoding="utf-8")
        ka = keterangan_versi(p, k, "tools/a.py", "TIMPA", k / "tools" / "a.py")
        kb = keterangan_versi(p, k, "tools/b.py", "TIMPA", k / "tools" / "b.py")
        kg = keterangan_versi(p, k, ".gitattributes", "BANDING", k / ".gitattributes")
        ok = "TERTINGGAL VERSI" in ka and "DIUBAH LOKAL" in kb and "KIT TIDAK BERUBAH" in kg
        kolom = {j: sr for j, _, _, sr in banding(k, p)[0]}  # kolom Saran (1.7.0)
        ok = ok and kolom["tools/a.py"].startswith("timpa dari kit") and "TERTINGGAL VERSI" in kolom["tools/a.py"] \
            and kolom["tools/b.py"].startswith("TINJAU")
        # skrip PowerShell: tertinggal disalin, diubah lokal dikomentari
        baris = [("tools/a.py", "TIMPA", "BEDA-ISI", ""), ("tools/b.py", "TIMPA", "BEDA-ISI", "")]
        sk = skrip_powershell(k, p, baris).splitlines()
        ok = ok and any("1 berkas disalin, 1 berkas dikomentari" in ln for ln in sk) \
            and any(ln.startswith("Copy-Item") and "a.py" in ln for ln in sk) \
            and any(ln.startswith("# Copy-Item") and "b.py" in ln for ln in sk) \
            and not any(ln.startswith("Copy-Item") and "b.py" in ln for ln in sk) and any("DIUBAH LOKAL" in ln for ln in sk)
        # tanpa tag versi proyek: tidak bisa dipastikan, dikomentari
        (p / ".agentforge-version").write_text("9.9\n", encoding="utf-8")
        kc = keterangan_versi(p, k, "tools/a.py", "TIMPA", k / "tools" / "a.py")
        sk2 = skrip_powershell(k, p, baris[:1]).splitlines()
        # BEDA-NAMA (isi sama setelah nama kit dinormalkan) tetap disalin walau tag tidak ada
        sk3 = skrip_powershell(k, p, [("tools/b.py", "TIMPA", "BEDA-NAMA", "")]).splitlines()
        ok = ok and any(ln.startswith("Copy-Item") and "b.py" in ln for ln in sk3)
        ok = ok and "TIDAK BISA DIPASTIKAN" in kc and not any(ln.startswith("Copy-Item") and "a.py" in ln for ln in sk2)
        # berkas di folder yang dipetakan ulang (playbook/ -> docs/standards/playbook/) dikenali dari tag
        (k / "playbook").mkdir(exist_ok=True)
        (k / "playbook" / "x.md").write_text("lama\n", encoding="utf-8")
        (p / "docs" / "standards" / "playbook").mkdir(parents=True, exist_ok=True)
        (p / "docs" / "standards" / "playbook" / "x.md").write_text("lama\n", encoding="utf-8")
        for perintah in (["add", "playbook/x.md"], ["commit", "-q", "-m", "pb"], ["tag", "v1.1"]):
            subprocess.run(["git", "-c", "user.email=u@x", "-c", "user.name=u", "-C", str(k), *perintah], capture_output=True)
        (p / ".agentforge-version").write_text("1.1\n", encoding="utf-8")
        ok = ok and keadaan_lokal(p, k, "docs/standards/playbook/x.md") == "tertinggal"
        ok = ok and keadaan_lokal(p, k, "docs/standards/playbook/tidak-ada.md") == "tidak-ada-di-tag"
        ok = ok and "beda dengan kit baru" in keterangan_versi(p, k, "tools/b.py", "TIMPA", k / "tools" / "b.py")
        # --dasar menimpa tag dari versi proyek
        global DASAR_TAG
        DASAR_TAG = "v1.0"
        try:
            ok = ok and "TERTINGGAL VERSI" in keterangan_versi(p, k, "tools/a.py", "TIMPA", k / "tools" / "a.py")
        finally:
            DASAR_TAG = None
        return ok


def _uji_temuan_isi_tertinggal() -> bool:
    """P3 (uji cabang 1.4.1 Pochi/Databeat): saran "pindahkan isi khusus proyek" hanya bila berkas proyek beda dari
    kit versi proyek; berkas yang identik dengan tag dasar (hanya tertinggal versi) tidak memunculkannya."""
    with tempfile.TemporaryDirectory() as t:
        k, p = Path(t) / "kit", Path(t) / "proyek"
        jalur = [".claude/hooks/test_guards.py", "AGENTS.md", "tools/daftar_rahasia.py"]
        for j in jalur:
            (k / j).parent.mkdir(parents=True, exist_ok=True)
            (p / j).parent.mkdir(parents=True, exist_ok=True)
            (k / j).write_text("lama\n", encoding="utf-8")
        g = lambda *x: subprocess.run(["git", "-C", str(k), "-c", "user.email=u@x", "-c", "user.name=u", *x],
                                      capture_output=True)
        g("init", "-q"); g("add", "-A"); g("commit", "-q", "-m", "1"); g("tag", "v1.0")
        for j in jalur:
            (k / j).write_text("baru\n", encoding="utf-8")
            (p / j).write_text("lama\n", encoding="utf-8")
        (p / ".agentforge-version").write_text("1.0\n", encoding="utf-8")
        b = {j: ("TIMPA", "BEDA-ISI") for j in jalur}
        tertinggal = temuan_isi(p, k, b)
        for j in jalur:
            (p / j).write_text("lama\nkasus proyek\n", encoding="utf-8")
        diubah = temuan_isi(p, k, b)
        (p / ".agentforge-version").write_text("9.9\n", encoding="utf-8")  # tag tidak ada: tetap disarankan
        tak_pasti = temuan_isi(p, k, b)
        kunci = ("test_guards.py", "AGENTS.md", "daftar_rahasia.py")
        ada = lambda daftar, x: any(f"`{x}" in s or f"/{x}`" in s for s in daftar)
        return (not any(ada(tertinggal, x) for x in kunci) and all(ada(diubah, x) for x in kunci)
                and all(ada(tak_pasti, x) for x in kunci))


def ps_literal(x) -> str:
    """String literal PowerShell berkutip tunggal (tanpa ekspansi $ atau backtick); ' digandakan."""
    teks = str(x)
    for q in ("'", "\u2018", "\u2019", "\u201a", "\u201b"):  # PowerShell juga menganggap kutip tunggal tipografis
        teks = teks.replace(q, q + q)
    return "'" + teks + "'"


def pasang_baru(kit: Path, proyek: Path) -> int:
    """Salin semua berkas kit ke proyek BARU. Ada satu saja yang sudah ada = tidak ada yang ditulis, kecuali dua berkas
    konfigurasi git yang wajar sudah dibuat: milik proyek dibiarkan dan disebut."""
    peta = peta_kit(kit)
    if (kit / ".gitignore").is_file():
        peta[".gitignore"] = kit / ".gitignore"
    dibiarkan = [n for n in (".gitignore", ".gitattributes") if n in peta and (proyek / n).exists()]
    for n in dibiarkan:
        del peta[n]
    ada = [j for j in peta if (proyek / j).exists()]
    if ada:
        print(f"DITOLAK: {len(ada)} berkas kit sudah ada di {proyek}, mis. {', '.join(ada[:5])}. Tidak ada yang ditulis. "
              "Proyek yang sudah memakai kit: KIT_UPDATE.md. Pemasangan sebelumnya terputus, atau folder ini punya konfigurasi "
              "sendiri: jalankan lagi tanpa --pasang-baru untuk melihat bedanya, lalu tanya User.")
        return 1
    for tujuan, sumber in peta.items():
        (proyek / tujuan).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(sumber, proyek / tujuan)
    print(f"Terpasang: {len(peta)} berkas dari AgentForge {versi(kit)} ke {proyek}.")
    if dibiarkan:
        print(f"DIBIARKAN (milik proyek): {', '.join(dibiarkan)}. Tambahkan entri dari berkas kit yang sama, terutama pola rahasia dan logs/.")
    print("Berikutnya:\n"
          "1. Isi .agents/rules/proyek-identitas.md, lalu cocokkan .gitignore dengan stack proyek.\n"
          "2. Sesudah semua berkas kit dikomit, tandai git hook bisa dijalankan dan komit TANPA nama berkas (komit dengan nama berkas\n"
          "   menghilangkan tandanya di Windows). `git diff --cached --name-only` harus hanya memuat tiga berkas ini:\n"
          "   git update-index --chmod=+x tools/git-hooks/pre-commit tools/git-hooks/pre-push .claude/hooks/run_hook.sh\n"
          "   Cek: `git ls-tree HEAD tools/git-hooks/` menampilkan 100755 untuk pre-commit dan pre-push.\n"
          "3. Uji pagar: KIT_UPDATE.md langkah 6 dan 8B butir 1-2.")
    return 0


def pilah_salin(kit: Path, proyek: Path, baris) -> list[tuple[str, Path, str]]:
    """Berkas TIMPA yang baru/beda beserta keadaannya: "" = aman disalin; "berisi" (memuat isi proyek), "diubah",
    "tidak-ada-di-tag", "tidak-pasti" = jangan ditimpa sebelum ditinjau."""
    peta = peta_kit(kit)
    berisi = isi_proyek_per_berkas(proyek, kit, {j: (k, st) for j, k, st, _ in baris})
    hasil = []
    for jalur, kelas, status, _ in baris:
        if kelas == "TIMPA" and status in ("BARU", "BEDA-ISI", "BEDA-NAMA") and jalur in peta:
            keadaan = ""
            if jalur in berisi:
                keadaan = "berisi"
            elif status == "BEDA-ISI" and (proyek / jalur).is_file():  # BEDA-NAMA = isi sama, aman disalin
                keadaan = keadaan_lokal(proyek, kit, jalur)
                keadaan = "" if keadaan == "tertinggal" else keadaan
            hasil.append((jalur, peta[jalur], keadaan))
    return hasil


def _git(folder: Path, *args: str) -> str | None:
    """Keluaran git, atau None bila gagal (pemanggil menganggapnya alasan menolak)."""
    try:
        r = subprocess.run(["git", "-C", str(folder), *args], capture_output=True, encoding="utf-8", errors="replace",
                           timeout=60, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def alasan_tolak(kit: Path, proyek: Path, pilah) -> str:
    """Alasan --terapkan ditolak, atau "" bila folder kit persis rilis resmi dan hasilnya bisa dibatalkan lewat git."""
    tag = f"v{versi(kit)}"
    if not re.fullmatch(REPO_RESMI, _git(kit, "remote", "get-url", "origin") or ""):
        return "remote `origin` folder kit bukan repo resmi AgentForge."
    if _git(kit, "status", "--porcelain") != "":
        return "folder kit berisi ubahan atau berkas asing; pakai clone yang bersih."
    ujung, lokal = _git(kit, "rev-parse", "HEAD"), _git(kit, "rev-parse", f"refs/tags/{tag}")
    if not ujung or not lokal or _git(kit, "rev-parse", f"refs/tags/{tag}^{{commit}}") != ujung:
        return f"folder kit tidak tepat di rilis {tag}; jalankan `git -C <folder kit> pull --ff-only` (jalur harfiah)."
    if (_git(kit, "ls-remote", "origin", f"refs/tags/{tag}") or "").split("\t")[0] != lokal:
        return f"tag {tag} di folder kit tidak cocok dengan GitHub, atau GitHub tidak terjangkau."
    if Path(_git(proyek, "rev-parse", "--show-toplevel") or "-").resolve() != proyek or _git(proyek, "status", "--porcelain") != "":
        return "proyek bukan root repo git, atau punya perubahan yang belum dikomit; komit dulu supaya hasilnya bisa dibatalkan."
    utama = {"main", "master"}
    if (proyek / "tools" / "default-branch").is_file():
        utama |= set((proyek / "tools" / "default-branch").read_text(encoding="utf-8").split())
    if (_git(proyek, "symbolic-ref", "--short", "HEAD") or "main") in utama:
        return "proyek tidak berada di cabang kerja; buat dulu, mis. `task/KIT-<versi>`."
    pagar = [j for j, _, k in pilah if k and (j.startswith((".claude/hooks/", ".agents/hooks/", "tools/git-hooks/"))
                                            or j in ("tools/daftar_rahasia.py", "tools/izin_pagar.py", "tools/pindai_rahasia.py"))]
    if pagar:
        return (f"kode pagar tidak aman ditimpa: {', '.join(pagar)}. Pagar campuran versi lama dan baru bisa menahan semua perintah. "
                "Tinjau dulu berkas itu (KIT_UPDATE.md langkah 2 dan 5).")
    di_kit, di_proyek = (set((_git(f, "ls-files", "-z") or "").split("\0")) for f in (kit, proyek))
    asing = [j for j, s, k in pilah if not k and (s.relative_to(kit).as_posix() not in di_kit
                                                  or (proyek / j).exists() and j not in di_proyek)]
    if asing:
        return f"berkas ini tidak tersimpan di git (folder kit atau proyek), jadi tidak bisa dipastikan atau dipulihkan: {', '.join(asing)}."
    return ""


def terapkan(kit: Path, proyek: Path, baris) -> int:
    """Salin berkas TIMPA yang aman dari rilis resmi ke proyek, menggantikan skrip PowerShell (ACC User 2 Jan 2027)."""
    pilah = pilah_salin(kit, proyek, baris)
    alasan = alasan_tolak(kit, proyek, pilah)
    if alasan:
        print(f"DITOLAK, tidak ada yang ditulis: {alasan}")
        return 1
    salin = [(proyek / j, s) for j, s, k in pilah if not k]
    lama = {t: (t.read_bytes(), t.stat().st_mode) if t.is_file() else None for t, _ in salin}
    try:
        for tujuan, sumber in salin:
            tujuan.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(sumber, tujuan)
            if tujuan.read_bytes() != sumber.read_bytes():
                raise OSError(f"isi {tujuan} tidak sama dengan kit")
    except OSError as e:
        sisa = []
        for tujuan, asal in lama.items():
            try:
                if asal is None:
                    tujuan.unlink(missing_ok=True)
                    continue
                if tujuan.read_bytes() != asal[0]:
                    tujuan.write_bytes(asal[0])
                if tujuan.stat().st_mode != asal[1]:  # `shutil.copy` ikut menyalin tanda bisa dijalankan (Linux, macOS)
                    tujuan.chmod(asal[1])
            except OSError:
                sisa.append(f"{tujuan}{' (berkas baru)' if asal is None else ''}")
        print(f"GAGAL menyalin ({e}); " + (f"TIDAK bisa dikembalikan: {', '.join(sisa)}. User: jalankan `git restore <berkas>`; yang bertanda berkas baru dihapus."
                                            if sisa else "semua berkas dikembalikan seperti semula."))
        return 1
    print(f"Tersalin dan cocok dengan AgentForge {versi(kit)}: {len(salin)} berkas.")
    for j, _, k in pilah:
        print(f"- {j}" if not k else f"- TIDAK DISALIN ({k}): {j}")
    print("Berikutnya: tinjau yang TIDAK DISALIN, gabungkan .claude/settings.json dan .gitattributes, lalu uji (KIT_UPDATE.md langkah 6).\n"
          "Yang TIDAK DISALIN: pindahkan dulu isi proyeknya ke `proyek-*.md`, kembalikan berkasnya ke isi kit versi lama lewat Edit, komit, lalu\n"
          "ulangi dengan `--dasar v<versi lama>` (langkah 5).\n"
          "Batal sebelum dikomit: User menjalankan `git restore <berkas>` dan menghapus berkas barunya.")
    return 0


def skrip_powershell(kit: Path, proyek: Path, baris) -> str:
    """Cadangan --terapkan, untuk USER: salin berkas kit kelas TIMPA yang BARU/BEDA dan ganti nama modul proyek.
    Pagar agent menolak `cp`/`mv`/`rm` ke berkas aturan dan pagar."""
    w = lambda x: str(x).replace("/", "\\")
    out = ["# Dibuat oleh tools/banding_kit.py --skrip-powershell. Jalankan SENDIRI (bukan agent) di PowerShell,",
           "# HANYA setelah laporan banding disetujui dan isi khusus proyek sudah dipindah ke proyek-*.md.",
           "# Tinjau baris demi baris dulu. Berkas PROYEK dan BANDING (settings.json, .gitattributes) tidak disentuh.",
           "$kit = " + ps_literal(kit), "$proyek = " + ps_literal(proyek), ""]
    n = nk = 0
    for jalur, sumber, keadaan in pilah_salin(kit, proyek, baris):
        asal = sumber.relative_to(kit).as_posix()
        tanda = "# " if keadaan else ""
        if keadaan == "berisi":
            out.append(f"# PERHATIAN: {jalur} berisi ISI PROYEK; pindahkan dulu ke proyek-*.md, lalu hapus tanda # di bawah.")
        elif keadaan == "diubah":
            out.append(f"# DIUBAH LOKAL: {jalur} berisi perubahan lokal ({ket_beda_kit_baru(proyek, jalur, sumber)}); "
                       "bawa perbaikannya ke kit dulu (laporan pemelihara), JANGAN timpa. Hapus tanda # di bawah "
                       "hanya bila perubahan lokal memang dibuang atau sudah diadopsi kit.")
        elif keadaan == "tidak-ada-di-tag":
            out.append(f"# TIDAK BISA DIPASTIKAN: {jalur} (tag kit versi proyek ada, tetapi berkas ini tidak ada di "
                       "tag itu). Periksa manual, lalu hapus tanda # di bawah bila aman.")
        elif keadaan == "tidak-pasti":
            out.append(f"# TIDAK BISA DIPASTIKAN: {jalur} (tag kit versi proyek tidak ada di folder kit). Periksa "
                       "manual dengan git show <tag lama>:<jalur>, lalu hapus tanda # di bawah bila aman.")
        out.append(f'{tanda}New-Item -ItemType Directory -Force -Path (Split-Path "$proyek\\{w(jalur)}") | Out-Null')
        out.append(f'{tanda}Copy-Item -LiteralPath "$kit\\{w(asal)}" -Destination "$proyek\\{w(jalur)}" -Force')
        if tanda:
            nk += 1
        else:
            n += 1
    aturan = proyek / ".agents" / "rules"
    ganti = []
    for f in sorted(aturan.glob("*.md")) if aturan.is_dir() else []:
        if not (kit / ".agents" / "rules" / f.name).is_file() and not f.name.startswith("proyek-") and f.name not in MODUL_ALAT:
            ganti.append(f'# Rename-Item -LiteralPath "$proyek\\.agents\\rules\\{f.name}" -NewName "proyek-{f.name}"')
    if ganti:
        out += ["", "# Ganti nama modul proyek (hapus tanda # bila setuju; perbarui juga rujukan import di proyek-identitas.md):"] + ganti
    if nk:
        out[3:3] = ["# JANGAN dijalankan sebagian: berkas yang dikomentari di bawah (terutama AGENTS.md, CLAUDE.md, modul aturan) dan",
                    "# .claude/settings.json harus beres di langkah yang sama, sebelum sesi agent dibuka lagi (KIT_UPDATE.md bagian 3)."]
    out += ["", f"# {n} berkas disalin, {nk} berkas dikomentari (tinjau alasannya di atas). Setelah ini beri tahu agent: ia mencocokkan dengan cmp lalu menjalankan uji."]
    return "\n".join(out) + "\n"


def cetak(baris, warisan, rinci: bool) -> None:
    hitung: dict[str, int] = {}
    for _, _, st, _ in baris:
        hitung[st] = hitung.get(st, 0) + 1
    print("LAPORAN BANDING KIT (baca-saja; tidak ada berkas yang diubah)")
    print("Ringkasan: " + ", ".join(f"{k} {v}" for k, v in sorted(hitung.items())))
    print()
    print("| Berkas | Kelas | Status | Saran |")
    print("|---|---|---|---|")
    for jalur, kelas, st, saran in baris:
        if rinci or st != "SAMA":
            print(f"| `{jalur}` | {kelas} | {st} | {saran} |")
    if warisan:
        print("\nTemuan warisan:")
        for w in warisan:
            print(f"- {w}")
    print("\nLangkah berikutnya: sajikan laporan ini ke User; timpa/gabung hanya atas ACC (KIT_UPDATE.md).")


def _uji_pasang_baru(kit: Path, baru: Path, lama: Path) -> list[tuple[str, bool]]:
    (kit / ".gitignore").write_text("logs/\n", encoding="utf-8")
    setempat = (".claude/worktrees/x/a.md", ".agents/mcp_config.json", ".agents/hooks/.stop_state.json")
    for j in setempat:
        (kit / j).parent.mkdir(parents=True, exist_ok=True)
        (kit / j).write_text("{}\n", encoding="utf-8")
    baru.mkdir()
    (baru / "catatan.txt").write_text("milik User\n", encoding="utf-8")
    (kit / ".gitattributes").write_text("kit\n", encoding="utf-8")
    for n in (".gitignore", ".gitattributes"):
        (baru / n).write_text("milik User\n", encoding="utf-8")
    satu = baru.parent / "satu-bentrok"
    (satu / "tools").mkdir(parents=True)
    (satu / "tools" / "sinkron_adapter.py").write_text("punya proyek\n", encoding="utf-8")
    kosong = baru.parent / "kosong"
    kosong.mkdir()
    hasil_satu, hasil_kosong = pasang_baru(kit, satu), pasang_baru(kit, kosong)
    sebelum = {f: f.read_bytes() for f in lama.rglob("*") if f.is_file()}
    tolak = pasang_baru(kit, lama)
    utuh = {f: f.read_bytes() for f in lama.rglob("*") if f.is_file()} == sebelum
    kode = pasang_baru(kit, baru)
    lengkap = all((baru / j).read_bytes() == f.read_bytes() for j, f in peta_kit(kit).items() if j != ".gitattributes")
    return [("--pasang-baru: proyek yang sudah punya berkas kit ditolak tanpa diubah", tolak == 1 and utuh),
            ("--pasang-baru: semua berkas di peta tersalin, settings.json dan .gitignore ikut",
             kode == 0 and lengkap and (baru / ".claude/settings.json").is_file() and hasil_kosong == 0
             and (kosong / ".gitignore").read_text(encoding="utf-8") == "logs/\n"),
            ("--pasang-baru: SATU berkas bentrok saja cukup untuk menolak, tidak ada yang ditulis",
             hasil_satu == 1 and [f.name for f in satu.rglob("*") if f.is_file()] == ["sinkron_adapter.py"]),
            ("--pasang-baru: .gitignore dan .gitattributes User yang sudah ada tidak menolak dan tidak ditimpa",
             kode == 0 and all((baru / n).read_text(encoding="utf-8") == "milik User\n" for n in (".gitignore", ".gitattributes"))),
            ("--pasang-baru: berkas User tetap, RESOURCES.md tidak ikut",
             (baru / "catatan.txt").read_text(encoding="utf-8") == "milik User\n" and not (baru / "RESOURCES.md").exists()),
            ("--pasang-baru: berkas setempat folder kit (worktree, setelan MCP, catatan hook) tidak ikut",
             not any((baru / j).exists() for j in setempat)),
            ("--pasang-baru: pemasangan kedua ditolak", pasang_baru(kit, baru) == 1)]


def _uji_terapkan() -> list[tuple[str, bool]]:
    """Kit git bertag dengan remote lokal, proyek git di v1.0 (KIT_UPDATE.md langkah 5)."""
    global REPO_RESMI, DASAR_TAG
    lama_resmi = REPO_RESMI
    hasil = []
    with tempfile.TemporaryDirectory() as t:
        akar = Path(t).resolve()  # macOS dan TEMP bernama pendek
        k, p, jauh = akar / "kit", akar / "proyek", akar / "jauh.git"

        def g(folder, *x):
            r = subprocess.run(["git", "-C", str(folder), "-c", "user.email=u@x", "-c", "user.name=u", "-c", "core.autocrlf=false", *x],
                               capture_output=True, text=True)
            if r.returncode:
                raise RuntimeError(f"git {x}: {r.stderr}")

        def tulis(folder, isi):
            for j, teks in isi.items():
                (folder / j).parent.mkdir(parents=True, exist_ok=True)
                (folder / j).write_text(teks, encoding="utf-8")

        def komit(folder):
            g(folder, "add", "-A")
            g(folder, "commit", "-q", "-m", "x")

        def coba(kode, sebut=""):
            sebelum = {f: f.read_bytes() for f in p.rglob("*") if f.is_file() and ".git" not in f.relative_to(p).parts}
            keluar = io.StringIO()
            with contextlib.redirect_stdout(keluar):
                r = terapkan(k, p, banding(k, p)[0])
            sesudah = {f: f.read_bytes() for f in p.rglob("*") if f.is_file() and ".git" not in f.relative_to(p).parts}
            return r == kode and sebut in keluar.getvalue() and (r == 0 or sebelum == sesudah)

        v1 = {"AGENTS.md": "a1\n", "CLAUDE.md": "c1\n", "tools/a.py": "a1\n", "tools/b.py": "b1\n", ".claude/hooks/guard_bash.py": "g1\n",
              ".claude/settings.json": "{}\n", ".agentforge-version": "1.0\n"}
        for d in (k, p):
            d.mkdir()
            tulis(d, v1)
        subprocess.run(["git", "init", "-q", "--bare", str(jauh)], capture_output=True)
        g(k, "init", "-q", "-b", "main"); g(k, "remote", "add", "origin", str(jauh)); komit(k); g(k, "tag", "v1.0")
        tulis(k, {**{j: x.replace("1", "2") for j, x in v1.items()}, ".claude/settings.json": '{"a": 2}\n',
                  ".agentforge-version": "2.0\n", "tools/baru.py": "n\n"})
        komit(k)
        tulis(p, {"tools/b.py": "b1 lokal\n"})
        g(p, "init", "-q", "-b", "task/kit"); komit(p)
        try:
            hasil.append(("--terapkan: remote folder kit bukan repo AgentForge DITOLAK", coba(1, "repo resmi")))
            REPO_RESMI = re.escape(str(jauh))
            hasil.append(("--terapkan: folder kit tanpa tag rilis DITOLAK", coba(1, "v2.0")))
            g(k, "tag", "v2.0")
            hasil.append(("--terapkan: tag hanya ada di laptop, belum di GitHub, DITOLAK", coba(1, "v2.0")))
            g(k, "push", "-q", "origin", "main", "v1.0", "v2.0")
            tulis(k, {"tools/a.py": "sisipan\n"})
            hasil.append(("--terapkan: folder kit berisi ubahan DITOLAK", coba(1, "folder kit")))
            g(k, "checkout", "-q", "--", "tools/a.py")
            tulis(p, {"catatan.txt": "x\n"})
            hasil.append(("--terapkan: ubahan proyek yang belum dikomit DITOLAK", coba(1, "belum dikomit")))
            (p / "catatan.txt").unlink()
            g(p, "checkout", "-q", "-b", "main")
            hasil.append(("--terapkan: di cabang utama DITOLAK", coba(1, "cabang")))
            g(p, "checkout", "-q", "task/kit")
            tulis(p, {".claude/hooks/guard_bash.py": "g1 lokal\n"}); komit(p)
            hasil.append(("--terapkan: kode pagar diubah proyek DITOLAK seluruhnya (pagar tidak boleh campuran)", coba(1, "guard_bash.py")))
            tulis(p, {".claude/hooks/guard_bash.py": "g1\n"}); komit(p)
            tulis(p, {".git/info/exclude": "tools/a.py\n"}); g(p, "rm", "-q", "--cached", "tools/a.py"); g(p, "commit", "-q", "-m", "x")
            hasil.append(("--terapkan: berkas yang tidak tersimpan di git proyek DITOLAK (tidak bisa dipulihkan)", coba(1, "tools/a.py")))
            g(p, "add", "-f", "tools/a.py"); komit(p)
            (p / "tools" / "a.py").chmod(0o444)  # hanya-baca: menyalin gagal sesudah berkas sebelumnya tersalin
            (k / "AGENTS.md").chmod(0o755)
            g(k, "config", "core.fileMode", "false")
            tanda = (p / "AGENTS.md").stat().st_mode
            hasil.append(("--terapkan: gagal di tengah = semua berkas dikembalikan, juga tanda bisa dijalankan",
                          coba(1, "semua berkas dikembalikan") and (p / "AGENTS.md").stat().st_mode == tanda))
            (p / "tools" / "a.py").chmod(0o644)
            tulis(p, {"CLAUDE.md": "c1\nbaris proyek\n"}); komit(p)
            ok = coba(0, "tools/b.py")
            isi = {j: (p / j).read_text(encoding="utf-8") for j in (*v1, "tools/baru.py")}
            hasil.append(("--terapkan: yang tertinggal dan baru disalin; diubah lokal dan settings.json dibiarkan", ok and isi == {
                "AGENTS.md": "a2\n", "CLAUDE.md": "c1\nbaris proyek\n", "tools/a.py": "a2\n", "tools/b.py": "b1 lokal\n", ".claude/hooks/guard_bash.py": "g2\n",
                ".claude/settings.json": "{}\n", ".agentforge-version": "2.0\n", "tools/baru.py": "n\n"}))
            tulis(p, {"CLAUDE.md": "c1\n"}); komit(p)  # baris proyek dipindah sesudah versi proyek terlanjur naik
            DASAR_TAG = "v1.0"
            hasil.append(("--terapkan --dasar: berkas yang tadi dilewati tersalin sesudah isi proyeknya dipindah",
                          coba(0) and (p / "CLAUDE.md").read_text(encoding="utf-8") == "c2\n"
                          and (p / "tools/b.py").read_text(encoding="utf-8") == "b1 lokal\n"))
        finally:
            REPO_RESMI, DASAR_TAG = lama_resmi, None
    return hasil


def uji() -> int:
    hasil = []
    with tempfile.TemporaryDirectory() as t:
        kit, pr = Path(t) / "kit", Path(t) / "proyek"
        for p, isi in {"AGENTS.md": "kit\n", "tools/cek_gerbang_push.py": "baru\n", ".agents/skills/a/SKILL.md": "s\n",
                       "ESSENTIAL_STACK.md": "e\n", "RESOURCES.md": "r\n", ".claude/hooks/guard_bash.py": "g\n",
                       "GLOSSARY.md": "istilah kit\n", "templates/pagar_proyek.contoh.py": "t\n",
                       ".agentforge-version": "9.9\n", "playbook/INDEKS.md": "i\n", "CLAUDE.local.md": "lokal\n",
                       ".claude/CLAUDE.local.md": "lokal\n", "tools/pecah_playbook.py": "c\n", ".claude/agents/independent-reviewer.md": "r\n",
                       ".claude/hooks/stop_check.py": "# AgentForge 1.0\nx = 1\n", "tools/sinkron_adapter.py": "y = 2\n",
                       ".agents/rules/proyek-identitas.md": "templat\n", ".agents/rules/delegasi-dan-subagen.md":
                           "---\ntrigger: model_decision\n---\n# 43. Delegasi\nmodul kit\n# 44. Peninjau\nisi kit\n",
                       ".claude/settings.json": json.dumps(
                           {"permissions": {"deny": ["Read(**/.env)"]}})}.items():
            (kit / p).parent.mkdir(parents=True, exist_ok=True)
            (kit / p).write_text(isi, encoding="utf-8")
        for p, isi in {"AGENTS.md": "kit\nbagian proyek\n", "tools/cek_gerbang_push.py": "baru\n",
                       ".claude/hooks/pagar.py": "x\n", ".claude/hooks/guard_bash.py":
                           "print('PAGAR DevAgentCore')\nif data.get('tool_name') not in (None, \"Bash\"):\n    pass\n",
                       ".claude/agents/reviewer-independen.md": "x\n", "GLOSSARY.md": "istilah domain proyek\n",
                       ".agents/rules/struktur-x.md": "m\n", ".agents/rules/delegasi-dan-subagen.md":
                           "---\ntrigger: model_decision\n---\n# 43. Delegasi\nmodul kit\nTambahan khusus proyek\n# 44. Peninjau\n"
                           "isi kit\n# D1. Aturan delegasi proyek\nisi proyek\n", "CLAUDE.md": "@AGENTS.md\n@.agents/rules/x.md\n",
                       ".claude/hooks/stop_check.py": "# kit 1.8\nx = 1\n", "tools/sinkron_adapter.py": "y = 3  # perbaikan lokal\n",
                       ".claude/settings.json": json.dumps({"permissions": {"deny": ["Read(**/.env)", "Read(rahasia/**)"]}, "hooks": {"PreToolUse": [
                           {"matcher": "Bash", "hooks": [{"command": "sh run_hook.sh guard_bash.py"}]}]}})}.items():
            (pr / p).parent.mkdir(parents=True, exist_ok=True)
            (pr / p).write_text(isi, encoding="utf-8")
        usang = (".claude/skills/tutup-sesi/SKILL.md", ".agents/skills/tutup-sesi/SKILL.md", "tools/kandidat_pelajaran.py")
        for p in usang:
            (pr / p).parent.mkdir(parents=True, exist_ok=True)
            (pr / p).write_text("lama\n", encoding="utf-8")
        sebelum = sorted(str(f) for f in pr.rglob("*"))
        baris, warisan = banding(kit, pr)
        b = {j: (k, s) for j, k, s, _ in baris}
        hasil += [
            ("AGENTS.md beda isi -> TIMPA/BEDA-ISI + saran pindah ke proyek-identitas",
             b.get("AGENTS.md") == ("TIMPA", "BEDA-ISI") and any("proyek-identitas" in w for w in warisan)),
            ("proyek-identitas.md belum ada -> PROYEK/BARU (salin lalu isi)",
             b.get(".agents/rules/proyek-identitas.md") == ("PROYEK", "BARU")),
            ("modul proyek tanpa awalan -> saran ganti nama", any("proyek-struktur-x.md" in w for w in warisan)),
            ("modul proyek-* = PROYEK", kelas_dari(".agents/rules/proyek-apa.md") == "PROYEK"),
            ("settings.json = BANDING + izin proyek dilaporkan",
             b.get(".claude/settings.json") == ("BANDING", "BEDA-ISI") and any("Read(rahasia/**)" in w for w in warisan)),
            ("daftar_rahasia_proyek.py dan test_pagar_proyek.py = PROYEK",
             kelas_dari("tools/daftar_rahasia_proyek.py") == "PROYEK"
             and kelas_dari(".claude/hooks/test_pagar_proyek.py") == "PROYEK"),
            ("CLAUDE.md mengimpor modul proyek -> saran pindah import", any("@.agents/rules/x.md" in w for w in warisan)),
            ("GLOSSARY.md = PROYEK (istilah domain proyek)", b.get("GLOSSARY.md", ("", ""))[0] == "PROYEK"),
            ("subagen padanan -> GANTI-NAMA, tidak dilaporkan BARU",
             b.get(".claude/agents/independent-reviewer.md", ("", ""))[1] == "GANTI-NAMA"),
            ("subagen lama tidak muncul sebagai HANYA-PROYEK", ".claude/agents/reviewer-independen.md" not in b),
            ("berkas yang dihapus kit 1.7.3 -> saran hapus, bukan biarkan; berkas proyek lain tetap biarkan",
             all(any(j == p and s == "HANYA-PROYEK" and x.startswith("dihapus dari kit 1.7.3") for j, _, s, x in baris)
                 for p in usang)
             and any(j == ".agents/rules/struktur-x.md" and x.startswith("biarkan") for j, _, s, x in baris)),
            ("skrip PowerShell tidak menghapus apa pun (termasuk berkas yang dihapus kit)",
             not any(x in skrip_powershell(kit, pr, baris) for x in ("Remove-Item", "tutup-sesi", "kandidat_pelajaran"))),
            ("TIMPA beda nama kit saja -> BEDA-NAMA", b.get(".claude/hooks/stop_check.py") == ("TIMPA", "BEDA-NAMA")),
            ("TIMPA beda isi -> BEDA-ISI (tinjau)", b.get("tools/sinkron_adapter.py") == ("TIMPA", "BEDA-ISI")),
            ("warisan: matcher tanpa PowerShell", any("matcher" in w and "PowerShell" in w for w in warisan)),
            ("warisan: guard_bash hanya Bash", any("hanya memeriksa alat `Bash`" in w for w in warisan)),
            ("warisan: saran gabung, bukan timpa utuh", any("jangan timpa utuh" in w for w in warisan)),
            ("warisan: ssh ASK dilaporkan sebagai perubahan disengaja",
             any("PERUBAHAN PERILAKU YANG DISENGAJA" in w for w in warisan)),
            ("warisan: deny .env belum lengkap", any("deny `.env.*`" in w for w in warisan)),
            ("isi proyek di berkas kit: bagian # D1. baru terdeteksi",
             any("delegasi-dan-subagen.md" in w and "ISI PROYEK DI BERKAS KIT" in w and "# D1. Aturan delegasi proyek" in w
                 for w in warisan)),
            ("isi proyek di berkas kit: baris tambahan di bagian kit terdeteksi",
             any("delegasi-dan-subagen.md" in w and "# 43. Delegasi (+1 baris)" in w for w in warisan)),
            ("berkas TIMPA tanpa isi proyek tidak dilaporkan", not any("`tools/sinkron_adapter.py` ISI PROYEK" in w for w in warisan)),
            ("skrip PowerShell: salin TIMPA yang beda, jalur Windows",
             "Copy-Item" in skrip_powershell(kit, pr, baris) and "AGENTS.md" in skrip_powershell(kit, pr, baris)
             and "tools\\\\cek_gerbang_push.py" not in skrip_powershell(kit, pr, baris)),
            ("skrip PowerShell: BANDING (settings.json) dan PROYEK tidak disalin",
             ".claude\\\\settings.json" not in skrip_powershell(kit, pr, baris)
             and "GLOSSARY.md" not in skrip_powershell(kit, pr, baris)),
            ("skrip PowerShell: ganti nama modul proyek ditulis sebagai komentar",
             "# Rename-Item" in skrip_powershell(kit, pr, baris) and "proyek-struktur-x.md" in skrip_powershell(kit, pr, baris)),
            ("ps_literal: kutip tunggal biasa dan tipografis digandakan, $ dan ` tidak diekspansi",
             ps_literal("C:\\a'b\u2019c $x `y") == "'C:\\a''b\u2019\u2019c $x `y'"),
            ("skrip PowerShell: $kit/$proyek berupa string kutip tunggal",
             "$kit = '" in skrip_powershell(kit, pr, baris) and "$proyek = '" in skrip_powershell(kit, pr, baris)),
            ("skrip PowerShell: berkas TIMPA berisi ISI PROYEK disalin hanya setelah tanda # dihapus",
             any(ln.startswith("# Copy-Item") and "delegasi-dan-subagen.md" in ln for ln in skrip_powershell(kit, pr, baris).splitlines())
             and not any(ln.startswith("Copy-Item") and "delegasi-dan-subagen.md" in ln for ln in skrip_powershell(kit, pr, baris).splitlines())),
            ("versi proyek tidak valid (mis. opsi git) tidak diteruskan ke git show",
             _versi_tidak_valid_aman(kit)),
            ("keterangan versi: TIMPA tertinggal versi dan BANDING kit tetap dikenali", _uji_keterangan_versi()),
            ("--dasar tidak sah -> galat argumen jelas (exit 2), bukan diabaikan diam-diam", _uji_dasar_tidak_sah()),
            ("saran pindah isi proyek hanya bila berkas beda dari kit versi proyek (P3)", _uji_temuan_isi_tertinggal()),
            ("templat dokumen 1.3.0 belum ada di proyek -> temuan DOKUMEN BARU", _uji_templat_docs()),
            ("bagian baru Daftar Risiko belum ada di docs/PROJECT.md -> temuan BAGIAN BARU", _uji_bagian_baru()),
            ("settings.json: entri yang dihapus kit -> DIHAPUS KIT, bukan izin milik proyek", _uji_settings_dihapus_kit()),
            ("settings.json: hook milik proyek disebut, hook kit tidak", _uji_hook_proyek()),
            ("skrip salin: peringatan jangan sebagian di atas", _uji_skrip_peringatan()),
            ("settings.json: URL di entri izin yang dicetak tinggal skema + host", _uji_samar_url()),
            ("settings.json: nilai mirip token/sandi di luar URL disamarkan, entri biasa utuh", _uji_samar_token()),
            ("settings.json: matcher tambahan proyek pada skrip hook kit disebut; sama/lebih sempit tidak",
             _uji_matcher_proyek()),
            ("alat sama -> SAMA", b.get("tools/cek_gerbang_push.py") == ("TIMPA", "SAMA")),
            ("skill kit belum ada -> TIMPA/BARU", b.get(".agents/skills/a/SKILL.md") == ("TIMPA", "BARU")),
            ("ESSENTIAL_STACK dipetakan ke docs/standards", b.get("docs/standards/ESSENTIAL_STACK.md") == ("TIMPA", "BARU")),
            ("versi kit tercatat dan dibandingkan", any("Versi kit proyek: tidak tercatat; versi kit acuan: 9.9" in w
                                                        for w in warisan)),
            ("playbook terpecah dipetakan ke docs/standards/playbook",
             b.get("docs/standards/playbook/INDEKS.md") == ("TIMPA", "BARU")),
            ("pecah_playbook.py (alat pemelihara) tidak dibawa ke proyek", "tools/pecah_playbook.py" not in b),
            ("templat pagar_proyek ikut didistribusikan (TIMPA)",
             b.get("docs/standards/pagar_proyek.contoh.py") == ("TIMPA", "BARU")),
            ("RESOURCES.md tidak dibawa ke repo proyek (dibaca dari folder kit acuan)",
             "RESOURCES.md" not in b and "docs/standards/RESOURCES.md" not in b),
            ("CLAUDE.local.md (berkas lokal pemelihara) tidak dibawa ke proyek, di root maupun di folder kit",
             not any(j.endswith("CLAUDE.local.md") for j in b) and not any(j.endswith("CLAUDE.local.md")
                                                                          for j in peta_kit(kit))),
            ("pagar.py lama terdeteksi", any("pagar.py" in w for w in warisan)),
            ("pesan PAGAR DevAgentCore terdeteksi", any("DevAgentCore" in w for w in warisan)),
            ("baca-saja: proyek tidak berubah", sorted(str(f) for f in pr.rglob("*")) == sebelum),
            ("pagar_proyek.py = PROYEK", kelas_dari(".claude/hooks/pagar_proyek.py") == "PROYEK"),
            *_uji_pasang_baru(kit, Path(t) / "proyek-baru", pr),
            *_uji_terapkan(),
            ("docs/standards = TIMPA, docs lain = PROYEK",
             kelas_dari("docs/standards/x.md") == "TIMPA" and kelas_dari("docs/PROJECT.md") == "PROYEK"),
        ]
    gagal = 0
    for label, ok in hasil:
        gagal += not ok
        print(f"{'LULUS' if ok else 'GAGAL'}  {label}")
    print(f"\nRINGKASAN: {len(hasil) - gagal}/{len(hasil)} kasus sesuai harapan.")
    return 1 if gagal else 0


def uji_salin() -> int:
    """Bukti bahwa proyek hasil salin lewat peta banding_kit lulus semua uji wajib KIT_UPDATE.md langkah 6."""
    kit = Path(__file__).resolve().parents[1]
    hasil = []
    with tempfile.TemporaryDirectory() as t:
        pr = Path(t) / "proyek"
        for tujuan, sumber in peta_kit(kit).items():
            (pr / tujuan).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(sumber, pr / tujuan)
        (pr / ".agents" / "skills" / "pihak-ketiga-uji").mkdir(parents=True, exist_ok=True)
        (pr / ".agents" / "skills" / "pihak-ketiga-uji" / "SKILL.md").write_text("---\nname: p\n---\nx\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q", "-b", "sprint/uji"], cwd=pr, capture_output=True)
        for label, args, batas in [
            ("test_guards.py", [".claude/hooks/test_guards.py"], 2700),  # sekitar 22 menit di laptop yang sibuk
            ("test_git_hooks.py", ["tools/git-hooks/test_git_hooks.py"], 600),
            ("sinkron_adapter.py --cek (dengan skill pihak ketiga)", ["tools/sinkron_adapter.py", "--cek"], 120),
            ("test_antigravity.py", [".agents/hooks/test_antigravity.py"], 1500),
        ]:
            try:
                r = subprocess.run([sys.executable] + args, cwd=pr, capture_output=True, text=True, timeout=batas)
                ok = r.returncode == 0
                ringkas = next((x for x in reversed(r.stdout.splitlines()) if "RINGKASAN" in x), r.stdout[-200:])
                if not ok:  # nama kasus yang gagal, bukan hanya jumlahnya (uji 1.5.1 dan 1.6.0: penyebab tidak terlacak)
                    rinci = [x for x in r.stdout.splitlines() if re.match(r"\s*(GAGAL|TIMEOUT|TENGGAT)", x)]
                    print("\n".join(f"GAGAL  rincian {label}: {x.strip()[:300]}" for x in rinci[:20]))
            except subprocess.TimeoutExpired:
                ok, ringkas = False, "waktu habis"
            hasil.append((f"proyek hasil salin: {label} -> {ringkas.strip()}", ok))
    gagal = 0
    for label, ok in hasil:
        gagal += not ok
        print(f"{'LULUS' if ok else 'GAGAL'}  {label}")
    print(f"\nRINGKASAN: {len(hasil) - gagal}/{len(hasil)} kasus sesuai harapan.")
    return 1 if gagal else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)  # pagar mengenali `--terapkan` utuh
    ap.add_argument("--kit", help="folder kit acuan (hasil clone repo AgentForge, sudah di-pull)")
    ap.add_argument("--proyek", default=".", help="root proyek (bawaan: folder kerja)")
    ap.add_argument("--rinci", action="store_true", help="tampilkan juga berkas yang SAMA")
    ap.add_argument("--skrip-powershell", action="store_true",
                    help="cetak skrip PowerShell untuk USER: salin berkas TIMPA yang baru/beda dan ganti nama modul proyek")
    ap.add_argument("--terapkan", action="store_true", help="salin berkas TIMPA yang aman dari rilis resmi ke proyek berjalan (sesudah ACC User)")
    ap.add_argument("--pasang-baru", action="store_true", help="salin semua berkas kit ke proyek BARU; menolak bila sudah ada berkas kit di sana")
    ap.add_argument("--dasar", metavar="TAG", help="tag kit versi lama sebagai pembanding (bawaan: v<.agentforge-version proyek>)")
    ap.add_argument("--uji", action="store_true", help="uji mandiri")
    ap.add_argument("--uji-salin", action="store_true", help="uji pagar di proyek sementara hasil salin kit")
    a = ap.parse_args()
    if a.uji:
        return uji()
    if a.uji_salin:
        return uji_salin()
    if not a.kit:
        ap.error("--kit wajib (atau --uji)")
    if a.dasar and not re.fullmatch(r"[A-Za-z0-9][\w./-]*", a.dasar):
        ap.error(f"--dasar {a.dasar!r} bukan nama tag yang sah (huruf/angka di depan; hanya huruf, angka, '.', '/', '_', '-')")
    kit, pr = Path(a.kit).resolve(), Path(a.proyek).resolve()
    if not (kit / "AGENTS.md").is_file():
        ap.error(f"{kit} bukan folder kit (AGENTS.md tidak ada)")
    if a.pasang_baru:
        return pasang_baru(kit, pr)
    global DASAR_TAG
    DASAR_TAG = a.dasar
    baris, warisan = banding(kit, pr)
    if a.terapkan:
        return terapkan(kit, pr, baris)
    if a.skrip_powershell:
        print(skrip_powershell(kit, pr, baris), end="")
        return 0
    cetak(baris, warisan, a.rinci)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
