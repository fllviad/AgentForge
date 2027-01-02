#!/usr/bin/env python3
"""Izin sementara: berkas aturan boleh diubah agent tanpa ditanya satu per satu, paling lama 12 jam (AgentForge 1.8.0).

DIJALANKAN USER di terminal sendiri (PowerShell atau Terminal), bukan oleh agent dan bukan lewat `!` di Claude Code:
  python tools/izin_pagar.py buka 8                  # 8 jam, folder kerja ini
  python tools/izin_pagar.py buka 8 "D:/kerja/x"     # folder kerja lain
  python tools/izin_pagar.py tutup                   # akhiri semua izin sekarang
  python tools/izin_pagar.py status                  # sisa waktu dan berkas aturan yang berubah sejak dibuka
  python tools/izin_pagar.py --uji                   # uji mandiri

Izin hanya mematikan pertanyaan per ubahan untuk pekerjaan yang lingkupnya SUDAH di-ACC User (AGENTS.md 11).
Berlaku: AGENTS.md, CLAUDE.md, modul, skill, subagen, prompt, dan alat cek di folder itu, selama cabangnya bukan default
branch. Berkas hook ikut hanya bila folder itu bukan folder yang pagarnya sedang dipakai sesi agent.
Skill dan subagen yang memuat `hooks`, `mcpServers`, `permissionMode`, atau `allowed-tools` tetap ditanya (1.8.1).
Hanya lewat alat Edit/Write; lewat shell tetap ditanya atau ditolak. Di luar daftar itu (settings, MCP, git hook, daftar dan
pemindai rahasia, default-branch, perintah-cek, alat ini) tetap ditanya. Tetap ditolak: berkas rahasia, `.git/`.
"""
from __future__ import annotations

import json
import os
import random
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAKS_JAM = 12
# Daftar izin, dicocokkan utuh dengan jalur ASLI terhadap folder izin. Yang tidak tertulis di sini tetap ditanya.
BOLEH = re.compile(r"AGENTS\.md|CLAUDE\.md|\.agents/rules/[^/]+\.md|\.agents/(?:agents|skills|workflows|prompts)/.+|"
                   r"\.claude/(?:agents|skills)/.+|tools/(?:cek_|bukti_review|jalankan_regresi|sinkron_adapter)[^/]*", re.I)
HOOK = re.compile(r"\.(?:claude|agents)/hooks/.+", re.I)


def berkas_izin() -> Path:
    return Path.home() / ".agentforge" / "izin_aturan.json"


def baca() -> dict:
    p = berkas_izin()
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def tulis(data: dict) -> None:
    p = berkas_izin()
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")


def berlaku(i: dict) -> bool:
    return i["dibuka"] <= time.time() < i["habis"] <= i["dibuka"] + MAKS_JAM * 3600


def di_cabang_kerja(folder: str) -> bool:
    """Dibaca dari berkas, tanpa menjalankan git: dipanggil pagar di setiap ubahan berkas aturan."""
    g = Path(folder, ".git")
    if g.is_file():  # worktree: `gitdir: <jalur>`
        g = Path(folder, g.read_text(encoding="utf-8").split("gitdir:", 1)[1].strip())
    m = re.fullmatch(r"ref: refs/heads/(.+)", (g / "HEAD").read_text(encoding="utf-8").strip())
    tambahan = Path(folder, "tools", "default-branch")
    default = {"main", "master", ".invalid"}  # `.invalid`: repo reftable, cabangnya tidak tertulis di HEAD
    if tambahan.exists():
        default.add(tambahan.read_text(encoding="utf-8").split("\n")[0].strip().lower())
    return bool(m) and m.group(1).lower() not in default


def hasil_akhir(lama: str, alat: str, masukan: dict) -> str | None:
    """Isi berkas sesudah ubahan Write/Edit/MultiEdit; None = tidak bisa dipastikan (1.11.0, laporan Spectrack: `hooks:` yang baru utuh
    sesudah dua potongnya bertemu)."""
    if alat == "Write":
        return masukan["content"]
    ubahan = {"Edit": [masukan], "MultiEdit": masukan.get("edits")}.get(alat)
    for u in ubahan or []:
        cari, ganti = (u[k].replace("\r\n", "\n") for k in ("old_string", "new_string"))
        jumlah = lama.count(cari) if cari else int(not lama)  # teks lama kosong = berkas baru
        if jumlah != 1 and not (jumlah and str(u.get("replace_all")).lower() == "true"):
            return None
        lama = lama.replace(cari, ganti) if cari else ganti
    return lama if ubahan else None


def memuat_hook(target: str, alat: str, masukan: dict) -> bool:
    """Skill dan subagen bisa membawa pengaturan sendiri: hook (perintah yang berjalan tanpa ditanya), server MCP, mode izin, dan daftar alat
    yang diizinkan (1.8.1). Yang dinilai isi sebelum dan sesudah ubahan; hasil yang tidak pasti dihitung memuat."""
    p = Path(target)
    lama = p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""  # mode teks: CRLF sudah menjadi LF
    akhir = hasil_akhir(lama, alat, masukan)
    return akhir is None or bool(re.search(r"(?:\b|\\[nrt])(?:hooks|mcpServers|permissionMode|allowed-tools)\b[\"']?\s*:", lama + "\n" + akhir, re.I))


def diizinkan(jalur: str, cwd: str, akar_aktif: list[str], alat: str = "", masukan: dict | None = None) -> bool:
    """Dipanggil guard_files.py; `alat` dan `masukan` = nama alat tulis dan isi panggilannya. Galat apa pun = tidak diizinkan (kembali bertanya)."""
    if os.environ.get("AGENTFORGE_TANPA_IZIN"):  # dipakai uji pagar; hanya bisa memperketat
        return False
    try:
        target = os.path.realpath(os.path.join(cwd, jalur))
        for folder, i in baca().items():
            if not berlaku(i) or not os.path.normcase(target).startswith(os.path.normcase(folder) + os.sep):
                continue
            rel = os.path.relpath(target, folder).replace("\\", "/")
            if re.match(r"\.(?:claude|agents)/(?:agents|skills)/", rel, re.I) and memuat_hook(target, alat, masukan or {}):
                continue
            aktif = any(os.path.normcase(os.path.realpath(a)) == os.path.normcase(folder) for a in akar_aktif)
            if (BOLEH.fullmatch(rel) or (HOOK.fullmatch(rel) and not aktif)) and di_cabang_kerja(folder):
                return True
    except Exception:  # noqa: BLE001
        pass
    return False


def git(folder: str, *arg: str) -> str:
    r = subprocess.run(["git", "-C", folder, *arg], capture_output=True, text=True, encoding="utf-8", timeout=60)
    if r.returncode:
        raise RuntimeError(r.stderr.strip() or f"git {arg[0]} gagal di {folder}")
    return r.stdout


def berubah(folder: str, sha: str) -> list[str]:
    sys.path.insert(0, str(ROOT / ".claude" / "hooks"))
    from guard_files import POLA_KONFIG_AGENT
    nama = git(folder, "diff", "--name-only", "-z", sha) + git(folder, "ls-files", "--others", "--exclude-standard", "-z")
    return sorted(n for n in set(nama.split("\0")) if n and any(re.search(p, n, re.I) for p in POLA_KONFIG_AGENT))


def jam(t: float) -> str:
    return time.strftime("%d-%m-%Y %H:%M", time.localtime(t))


def buka(teks_jam: str, folder: str) -> int:
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print("DITOLAK: izin hanya bisa dibuka User di terminal sendiri (PowerShell atau Terminal), bukan oleh agent "
              "dan bukan lewat `!` di Claude Code.")
        return 1
    try:
        lama = float(teks_jam.replace(",", "."))
    except ValueError:
        lama = 0
    if not 0 < lama <= MAKS_JAM:
        print(f"Jumlah jam harus lebih dari 0 dan paling banyak {MAKS_JAM}. Contoh: python tools/izin_pagar.py buka 8")
        return 2
    akar = os.path.realpath(git(folder, "rev-parse", "--show-toplevel").strip())
    if not di_cabang_kerja(akar):
        print(f"DITOLAK: {akar} sedang di default branch atau tidak di cabang mana pun. Pindah ke cabang kerja dulu.")
        return 1
    sekarang = time.time()
    kode = f"{random.randrange(10000):04d}"
    print(f"Folder : {akar}\nSampai : {jam(sekarang + lama * 3600)}\n"
          "Agent boleh mengubah berkas aturan di folder ini tanpa bertanya. Rahasia, push, hapus paksa, settings, dan git "
          "hook tetap dijaga.\nHook pagar di folder ini ikut terbuka bila sesi agent berjalan dari folder lain. Jangan membuka "
          "sesi lain di folder ini selama izin berlaku.")
    if input(f"Ketik {kode} untuk membuka: ").strip() != kode:
        print("Kode tidak sama. Tidak ada yang dibuka.")
        return 1
    data = baca()
    lama_i = data.get(akar)  # diperpanjang: daftar ubahan tetap dihitung sejak izin pertama
    sha = lama_i["sha"] if lama_i and berlaku(lama_i) else git(akar, "rev-parse", "HEAD").strip()
    data[akar] = {"dibuka": sekarang, "habis": sekarang + lama * 3600, "sha": sha}
    tulis(data)
    print("Izin dibuka. Mode sesi agent harus auto. Matikan mode tidur laptop: bila laptop tidur, agent berhenti dan waktu izin tetap "
          f'berjalan.\nSaat kembali: python "{Path(__file__).resolve()}" status')
    return 0


def tutup() -> int:
    data = baca()
    for i in data.values():
        i["habis"] = min(i["habis"], time.time())
    if data:
        tulis(data)
    return status()


def status() -> int:
    data = baca()
    if not data:
        print("Tidak ada izin sementara. Setiap ubahan berkas aturan ditanyakan.")
    for folder, i in data.items():
        print(f"{folder}\n  dibuka {jam(i['dibuka'])}, " + (f"BERLAKU sampai {jam(i['habis'])}" if berlaku(i) else f"sudah berakhir {jam(i['habis'])}"))
        try:
            daftar = berubah(folder, i["sha"])
        except (OSError, RuntimeError) as e:  # folder kerja sudah dihapus
            print(f"  daftar ubahan tidak bisa dibaca: {e}")
            continue
        print("\n".join(["  berkas aturan yang berubah sejak dibuka:", *(f"    {n}" for n in daftar)]) if daftar
              else "  tidak ada berkas aturan yang berubah")
    return 0


def uji() -> int:
    os.environ.pop("AGENTFORGE_TANPA_IZIN", None)
    hasil: list[tuple[str, bool]] = []
    with tempfile.TemporaryDirectory(**({"ignore_cleanup_errors": True} if sys.version_info >= (3, 10) else {})) as t:
        t = os.path.realpath(t)
        os.environ["HOME"] = os.environ["USERPROFILE"] = os.path.join(t, "rumah")
        os.mkdir(os.path.join(t, "rumah"))
        repo, wt = os.path.join(t, "repo"), os.path.join(t, "wt")
        os.mkdir(repo)
        git(repo, "init", "-q", "-b", "main")
        Path(repo, "AGENTS.md").write_text("a\n", encoding="utf-8")
        git(repo, "add", "AGENTS.md")
        git(repo, "-c", "user.email=u@x", "-c", "user.name=u", "commit", "-q", "-m", "a")
        git(repo, "worktree", "add", "-q", "-b", "sprint/x", wt)
        sha, kini = git(repo, "rev-parse", "HEAD").strip(), time.time()

        def cek(nama, harap, jalur="AGENTS.md", cwd=wt, aktif=(), dibuka=kini - 60, habis=kini + 3600, isi="", edits=None):
            tulis({f: {"dibuka": dibuka, "habis": habis, "sha": sha} for f in (wt, repo)})
            ubahan = ("MultiEdit", {"edits": edits}) if edits else ("Write", {"content": isi})
            hasil.append((nama, diizinkan(jalur, cwd, list(aktif), *ubahan) is harap))

        cek("AGENTS.md di worktree cabang kerja diizinkan", True)
        cek("jalur mutlak diizinkan", True, os.path.join(wt, ".claude", "skills", "x", "SKILL.md"), cwd=t)
        cek("default branch tetap ditanya", False, cwd=repo)
        cek("folder lain tetap ditanya", False, cwd=t)
        cek("folder berawalan nama sama tetap ditanya", False, cwd=wt + "2")
        cek("izin habis", False, habis=kini - 1)
        cek("izin lebih dari batas jam tidak sah", False, habis=kini + (MAKS_JAM + 1) * 3600)
        cek("izin bertanggal nanti tidak sah", False, dibuka=kini + 600)
        cek("hook folder lain diizinkan", True, ".claude/hooks/guard_bash.py", aktif=[repo])
        cek("hook yang sedang dipakai tetap ditanya", False, ".claude/hooks/guard_bash.py", aktif=[repo, wt])
        cek("jalur memutar ke settings tetap ditanya", False, ".claude/skills/../settings.json")
        for j in (".claude/settings.json", ".mcp.json", "tools/git-hooks/pre-push", "tools/daftar_rahasia.py", "tools/pindai_rahasia.py",
                  "tools/izin_pagar.py", "tools/default-branch", "tools/perintah-cek", ".agents/hooks.json", "sub/AGENTS.md"):
            cek(f"{j} tetap ditanya", False, j)
        cek("skill biasa diizinkan", True, ".claude/skills/x/SKILL.md", isi="name: x\nBaca aturan hooks proyek.\n")
        cek("skill yang akan memuat hook tetap ditanya", False, ".claude/skills/x/SKILL.md", isi="name: x\nhooks:\n  PreToolUse: []\n")
        cek("subagen yang akan memuat hook (JSON) tetap ditanya", False, ".agents/agents/x/agent.json", isi='{"hooks" : {}}')
        for kunci in ("mcpServers", "permissionMode", "allowed-tools"):
            cek(f"skill yang akan memuat {kunci} tetap ditanya", False, ".claude/skills/x/SKILL.md", isi=f"name: x\n{kunci}: y\n")
        cek("daftar ubahan yang memuat hook tetap ditanya", False, ".claude/skills/x/SKILL.md", edits=[{"old_string": "", "new_string": "name: x\nhooks:\n"}])
        cek("daftar ubahan biasa di berkas baru diizinkan", True, ".claude/skills/x/SKILL.md", edits=[{"old_string": "", "new_string": "name: x\n"}])
        for harap, lama_u, alat_u, masukan_u in (
                ("ak", "a_", "Edit", {"old_string": "_", "new_string": "k"}), ("bb", "aa", "Edit", {"old_string": "a", "new_string": "b", "replace_all": True}),
                (None, "aa", "Edit", {"old_string": "a", "new_string": "b"}), (None, "a", "Edit", {"old_string": "x", "new_string": "b"}),
                (None, "a", "Edit", {"old_string": "", "new_string": "b"}), ("c", "a", "MultiEdit", {"edits": [
                    {"old_string": "a", "new_string": "b"}, {"old_string": "b", "new_string": "c"}]}),
                (None, "a", "MultiEdit", {"edits": []}), (None, "a", "NotebookEdit", {"new_source": "b"})):
            hasil.append((f"hasil_akhir {alat_u} {masukan_u} atas {lama_u!r} = {harap!r}", hasil_akhir(lama_u, alat_u, masukan_u) == harap))
        Path(wt, ".claude", "agents").mkdir(parents=True)
        Path(wt, ".claude", "agents", "x.md").write_text("---\nhooks:\n---\n", encoding="utf-8")
        cek("subagen yang sudah memuat hook tetap ditanya", False, ".claude/agents/x.md", isi="command: y")
        cek("kata hooks: di modul aturan tidak menahan", True, ".agents/rules/x.md", isi="hooks: lihat modul 48")
        Path(wt, ".claude", "agents", "x.md").unlink()
        os.environ["AGENTFORGE_TANPA_IZIN"] = "1"
        cek("AGENTFORGE_TANPA_IZIN mematikan izin", False)
        del os.environ["AGENTFORGE_TANPA_IZIN"]
        Path(wt, "tools").mkdir()
        Path(wt, "tools", "default-branch").write_text("sprint/x\n", encoding="utf-8")
        cek("default branch dari tools/default-branch tetap ditanya", False)
        berkas_izin().write_text("{rusak", encoding="utf-8")
        hasil.append(("berkas izin rusak = tetap ditanya", not diizinkan("AGENTS.md", wt, [])))
        Path(wt, "AGENTS.md").write_text("b\n", encoding="utf-8")
        Path(wt, "biasa.txt").write_text("b\n", encoding="utf-8")
        hasil.append(("daftar ubahan hanya memuat berkas aturan", berubah(wt, sha) == ["AGENTS.md", "tools/default-branch"]))
        berkas_izin().unlink()
        r = subprocess.run([sys.executable, __file__, "buka", "1", wt], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
        hasil.append(("buka tanpa terminal ditolak dan tidak menulis izin", r.returncode == 1 and not berkas_izin().exists()))
        tulis({wt: {"dibuka": kini - 60, "habis": kini + 3600, "sha": sha}})
        hasil.append(("izin masih berlaku sebelum ditutup", all(map(berlaku, baca().values()))))
        r = subprocess.run([sys.executable, __file__, "tutup", wt], capture_output=True, text=True, timeout=60)
        hasil.append(("tutup, juga bila diberi folder, mengakhiri izin dan menyebut ubahan", r.returncode == 0 and "AGENTS.md" in r.stdout
                      and not any(map(berlaku, baca().values()))))
    for nama, ok in hasil:
        if not ok:
            print(f"GAGAL: {nama}")
    print(f"izin_pagar --uji: {sum(ok for _, ok in hasil)}/{len(hasil)} sesuai")
    return 0 if all(ok for _, ok in hasil) else 1


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(errors="replace")
    if argv == ["--uji"]:
        return uji()
    if argv == ["status"]:
        return status()
    if argv[:1] == ["tutup"]:  # folder yang ikut ditulis diabaikan: semua izin selalu diakhiri
        return tutup()
    if len(argv) in (2, 3) and argv[0] == "buka":
        try:
            return buka(argv[1], argv[2] if len(argv) == 3 else ".")
        except (OSError, RuntimeError, ValueError) as e:
            print(f"GAGAL, izin tidak dibuka: {e}")
            return 1
    print(__doc__)
    return 0 if argv in (["-h"], ["--help"]) else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
