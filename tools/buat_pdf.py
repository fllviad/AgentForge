#!/usr/bin/env python3
"""Ekspor dokumen markdown untuk manusia (docs/manusia/*.md) ke PDF (AgentForge 1.4.0, modul
dokumentasi-dan-laporan bagian 29 F).

Markdown diubah ke HTML oleh pengubah kecil bawaan (judul, paragraf, daftar, tabel, kutipan, blok kode, tautan,
tebal/miring, kode sebaris; blok ```mermaid digambar oleh mermaid.js 10.9.8 dari CDN dengan hash integritas, bila
tidak ada jaringan tampil sebagai teks dan alat memberi PERINGATAN dengan kode keluar 3). HTML lalu dicetak ke PDF oleh Chrome atau Edge mode headless yang sudah ada di komputer (tanpa alat baru).
Tidak ada browser = berkas HTML tetap dibuat dan bisa dicetak manual (Ctrl+P, Simpan sebagai PDF).

    python tools/buat_pdf.py docs/manusia/engineering-overview.md [lainnya.md ...]
           [--keluar <folder>] [--versi x.y.z] [--arsipkan-lama]
    python tools/buat_pdf.py --uji

Bawaan --keluar: ../<nama-repo>-workspace/rilis/v<versi>/ (folder workspace, modul dokumentasi-dan-laporan
bagian 29 G). Versi dari --versi atau baris "Versi aplikasi:" di docs/PROJECT.md. --arsipkan-lama memindahkan
folder versi lain (nama v<x.y.z>, termasuk -rc) di rilis/ ke arsip/rilis/; hanya bila --keluar berada di rilis/.
Dijalankan dari worktree: workspace tetap milik repo utama (git rev-parse --git-common-dir).
"""
from __future__ import annotations

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CSS = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif; font-size: 11pt; line-height: 1.5; color: #1a1a1a; }
h1 { font-size: 20pt; border-bottom: 2px solid #333; padding-bottom: 4px; }
h2 { font-size: 15pt; margin-top: 22px; border-bottom: 1px solid #ccc; padding-bottom: 2px; }
h3 { font-size: 12.5pt; margin-top: 16px; }
table { border-collapse: collapse; width: 100%; margin: 8px 0; font-size: 10pt; page-break-inside: avoid; }
th, td { border: 1px solid #bbb; padding: 4px 6px; text-align: left; vertical-align: top; }
th { background: #f0f0f0; }
code { font-family: Consolas, "Courier New", monospace; font-size: 9.5pt; background: #f4f4f4; padding: 0 2px; }
pre { background: #f4f4f4; padding: 8px; border: 1px solid #ddd; white-space: pre-wrap; font-size: 9pt; }
pre code { background: none; padding: 0; }
blockquote { border-left: 3px solid #999; margin: 8px 0; padding: 2px 10px; color: #444; }
.mermaid { text-align: center; margin: 10px 0; page-break-inside: avoid; }
.kaki { margin-top: 30px; font-size: 8.5pt; color: #777; border-top: 1px solid #ddd; padding-top: 4px; }
"""


def sebaris(t: str) -> str:
    """Format sebaris: kode, tautan, tebal, miring (setelah escape HTML)."""
    bagian = re.split(r"(`[^`]+`)", t)
    out = []
    for b in bagian:
        if b.startswith("`") and b.endswith("`") and len(b) > 1:
            out.append(f"<code>{html.escape(b[1:-1])}</code>")
            continue
        s = html.escape(b, quote=False)
        s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
        out.append(s)
    return "".join(out)


def _sel(baris: str) -> list[str]:
    isi = baris.strip()
    if isi.startswith("|"):
        isi = isi[1:]
    if isi.endswith("|"):
        isi = isi[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", isi)]


def md_ke_html(md: str) -> tuple[str, bool]:
    """Kembalikan (html_badan, ada_mermaid)."""
    baris = md.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    i, ada_mermaid = 0, False
    daftar: list[str] = []  # tumpukan jenis daftar ("ul"/"ol")

    def tutup_daftar(sampai: int = 0) -> None:
        while len(daftar) > sampai:
            out.append(f"</{daftar.pop()}>")

    while i < len(baris):
        ln = baris[i]
        pagar = re.match(r"^\s*```\s*([\w-]*)", ln)
        if pagar:
            tutup_daftar()
            bahasa = pagar.group(1).lower()
            isi = []
            i += 1
            while i < len(baris) and not re.match(r"^\s*```\s*$", baris[i]):
                isi.append(baris[i])
                i += 1
            i += 1
            teks = "\n".join(isi)
            if bahasa == "mermaid":
                ada_mermaid = True
                out.append(f'<pre class="mermaid">{html.escape(teks)}</pre>')
            else:
                out.append(f"<pre><code>{html.escape(teks)}</code></pre>")
            continue
        if not ln.strip():
            tutup_daftar()
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", ln)
        if m:
            tutup_daftar()
            n = len(m.group(1))
            out.append(f"<h{n}>{sebaris(m.group(2))}</h{n}>")
            i += 1
            continue
        if re.match(r"^\s*(-{3,}|\*{3,}|_{3,})\s*$", ln):
            tutup_daftar()
            out.append("<hr>")
            i += 1
            continue
        if ln.lstrip().startswith("|") and i + 1 < len(baris) and re.match(r"^\s*\|?\s*:?-{2,}", baris[i + 1]):
            tutup_daftar()
            kepala = _sel(ln)
            out.append("<table><thead><tr>" + "".join(f"<th>{sebaris(c)}</th>" for c in kepala) + "</tr></thead><tbody>")
            i += 2
            while i < len(baris) and baris[i].lstrip().startswith("|"):
                sel = _sel(baris[i])
                sel += [""] * (len(kepala) - len(sel))
                out.append("<tr>" + "".join(f"<td>{sebaris(c)}</td>" for c in sel[:len(kepala)]) + "</tr>")
                i += 1
            out.append("</tbody></table>")
            continue
        if ln.lstrip().startswith(">"):
            tutup_daftar()
            isi = []
            while i < len(baris) and baris[i].lstrip().startswith(">"):
                isi.append(re.sub(r"^\s*>\s?", "", baris[i]))
                i += 1
            out.append("<blockquote>" + md_ke_html("\n".join(isi))[0] + "</blockquote>")
            continue
        m = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", ln)
        if m:
            tingkat = len(m.group(1).replace("\t", "    ")) // 2 + 1
            jenis = "ol" if m.group(2)[0].isdigit() else "ul"
            if len(daftar) < tingkat:
                while len(daftar) < tingkat:
                    out.append(f"<{jenis}>")
                    daftar.append(jenis)
            else:
                tutup_daftar(tingkat)
                if daftar and daftar[-1] != jenis:
                    out.append(f"</{daftar.pop()}><{jenis}>")
                    daftar.append(jenis)
            out.append(f"<li>{sebaris(m.group(3))}</li>")
            i += 1
            continue
        tutup_daftar()
        para = [ln.strip()]
        i += 1
        while i < len(baris) and baris[i].strip() and not re.match(r"^(\s*```|#{1,6}\s|\s*[-*+]\s|\s*\d+[.)]\s|\s*\||\s*>)",
                                                                   baris[i]):
            para.append(baris[i].strip())
            i += 1
        out.append("<p>" + sebaris(" ".join(para)) + "</p>")
    tutup_daftar()
    return "\n".join(out), ada_mermaid


# Versi dipatok + hash integritas (SRI): berkas CDN yang berubah ditolak browser, diagram jatuh menjadi teks
# dan dilaporkan PERINGATAN. Hash dihitung dari paket npm mermaid@10.9.8 (dist/mermaid.min.js).
MERMAID_URL = "https://cdn.jsdelivr.net/npm/mermaid@10.9.8/dist/mermaid.min.js"
MERMAID_SRI = "sha384-N3QqR/7q+xm3BGX+CBbNI8AUmRRqcsDzToy+0z1NLDI0QmTKW8zvwLvqulJgk3dP"
POLA_VERSI = re.compile(r"v\d+\.\d+\.\d+(?:-[0-9A-Za-z.]+)?")


def halaman_html(md: str, judul: str, kaki: str) -> str:
    badan, ada_mermaid = md_ke_html(md)
    skrip = ""
    if ada_mermaid:
        skrip = (f'<script src="{MERMAID_URL}" integrity="{MERMAID_SRI}" crossorigin="anonymous"></script>'
                 "<script>if(window.mermaid){mermaid.initialize({startOnLoad:true,securityLevel:'strict'});}</script>")
    return (f"<!DOCTYPE html><html lang=\"id\"><head><meta charset=\"utf-8\"><title>{html.escape(judul)}</title>"
            f"<style>{CSS}</style></head><body>{badan}<div class=\"kaki\">{html.escape(kaki)}</div>{skrip}</body></html>")


def cari_browser() -> str | None:
    for nama in ("msedge", "chrome", "google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        p = shutil.which(nama)
        if p:
            return p
    for akar in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"), os.environ.get("LOCALAPPDATA")):
        if not akar:
            continue
        for rel in (r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe"):
            p = Path(akar) / rel
            if p.is_file():
                return str(p)
    return None


def _dasar_browser(browser: str, profil: str) -> list[str]:
    cmd = [browser, "--headless=new", "--disable-gpu", f"--user-data-dir={profil}", "--virtual-time-budget=15000"]
    if os.name != "nt":  # --no-sandbox hanya untuk Linux/kontainer (root); Windows memakai sandbox bawaan
        cmd.append("--no-sandbox")
    elif "msedge" in Path(browser).name.lower():
        # Edge meluncurkan ulang dirinya lalu langsung kembali; tanpa ini PDF/DOM dibaca sebelum selesai ditulis.
        cmd.append("--edge-skip-compat-layer-relaunch")
    return cmd


def diagram_tergambar(dom: str) -> tuple[int, int]:
    """(jumlah blok mermaid, jumlah yang sudah menjadi SVG) dari DOM setelah skrip berjalan."""
    blok = re.findall(r'<pre[^>]*class="mermaid"[^>]*>(.*?)</pre>', dom, re.DOTALL)
    return len(blok), sum("<svg" in b for b in blok)


def cek_diagram(berkas_html: Path, browser: str) -> tuple[int, int]:
    with tempfile.TemporaryDirectory() as profil:
        try:
            r = subprocess.run(_dasar_browser(browser, profil) + ["--dump-dom", berkas_html.resolve().as_uri()],
                               capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
        except Exception:  # noqa: BLE001
            return -1, 0
    return diagram_tergambar(r.stdout or "")


def cetak_pdf(berkas_html: Path, berkas_pdf: Path, browser: str) -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as profil:
        cmd = _dasar_browser(browser, profil) + ["--no-pdf-header-footer", f"--print-to-pdf={berkas_pdf}",
                                                 berkas_html.resolve().as_uri()]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        except Exception as e:  # noqa: BLE001
            return False, str(e)
    ok = berkas_pdf.is_file() and berkas_pdf.stat().st_size > 0 and berkas_pdf.read_bytes()[:5] == b"%PDF-"
    return ok, (r.stderr or r.stdout)[-300:]


def versi_aplikasi(root: Path) -> str | None:
    p = root / "docs" / "PROJECT.md"
    if not p.is_file():
        return None
    for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if re.match(r"^\s*(?:[-*|]\s*)?(?:\*\*)?versi aplikasi(?:\*\*)?\s*[:|]", ln, re.IGNORECASE):
            m = re.search(r"\d+\.\d+\.\d+(?:-[\w.]+)?", ln)
            if m:
                return m.group(0)
    return None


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


def arsipkan_lama(rilis: Path, versi_kini: str) -> list[str]:
    pindah = []
    if not rilis.is_dir():
        return pindah
    arsip = rilis.parent / "arsip" / "rilis"
    for d in sorted(rilis.iterdir()):
        if d.is_dir() and POLA_VERSI.fullmatch(d.name) and d.name != f"v{versi_kini}":
            arsip.mkdir(parents=True, exist_ok=True)
            tujuan = arsip / d.name
            if tujuan.exists():
                tujuan = arsip / f"{d.name}-{len(list(arsip.glob(d.name + '*')))}"
            shutil.move(str(d), str(tujuan))
            pindah.append(f"{d.name} -> {tujuan}")
    return pindah


def _uji() -> int:
    md = """# Judul **tebal**

Paragraf satu
baris dua dengan `kode <x>` dan [tautan](https://contoh.id).

## Tabel
| A | B |
|---|---|
| 1 | dua *miring* |

- satu
  - anak
- dua

1. pertama
2. kedua

> kutipan

```mermaid
flowchart LR
  A --> B
```

```
<tag> & teks
```
"""
    h, ada = md_ke_html(md)
    kasus = [
        ("judul dan tebal", "<h1>Judul <strong>tebal</strong></h1>" in h),
        ("paragraf digabung + kode di-escape", "baris dua dengan <code>kode &lt;x&gt;</code>" in h),
        ("tautan", '<a href="https://contoh.id">tautan</a>' in h),
        ("tabel", "<th>A</th>" in h and "<td>dua <em>miring</em></td>" in h),
        ("daftar bersarang", h.count("<ul>") == 2 and "<li>anak</li>" in h),
        ("daftar bernomor", "<ol>" in h and "<li>kedua</li>" in h),
        ("kutipan", "<blockquote><p>kutipan</p></blockquote>" in h),
        ("mermaid dikenali", ada and '<pre class="mermaid">flowchart LR\n  A --&gt; B</pre>' in h),
        ("blok kode di-escape", "<pre><code>&lt;tag&gt; &amp; teks</code></pre>" in h),
    ]
    with tempfile.TemporaryDirectory() as t:
        r = Path(t) / "Proyek"
        (r / "docs").mkdir(parents=True)
        (r / "docs" / "PROJECT.md").write_text("| **Versi aplikasi** | 0.4.0 |\n", encoding="utf-8")
        kasus.append(("versi aplikasi dari PROJECT.md (baris tabel)", versi_aplikasi(r) == "0.4.0"))
        kasus.append(("folder workspace = ../<repo>-workspace", folder_workspace(r) == Path(t) / "proyek-workspace"))
        rilis = Path(t) / "ws" / "rilis"
        (rilis / "v0.3.0").mkdir(parents=True)
        (rilis / "v0.4.0").mkdir()
        for bukan in ("venv", "video-klien", "v2", "v0.3"):
            (rilis / bukan).mkdir()
        (rilis / "v0.4.0-rc.1").mkdir()
        pindah = arsipkan_lama(rilis, "0.4.0")
        kasus.append(("arsipkan versi lama (termasuk -rc), versi kini tetap", len(pindah) == 2 and (rilis / "v0.4.0").is_dir()
                      and (Path(t) / "ws" / "arsip" / "rilis" / "v0.3.0").is_dir()))
        kasus.append(("folder bukan versi (venv, video-klien, v2, v0.3) tidak dipindah",
                      all((rilis / x).is_dir() for x in ("venv", "video-klien", "v2", "v0.3"))))
        if shutil.which("git"):
            g = Path(t) / "Induk" / "Repoku"
            g.mkdir(parents=True)
            sp = dict(capture_output=True, text=True)
            subprocess.run(["git", "-C", str(g), "init", "-q"], **sp)
            subprocess.run(["git", "-C", str(g), "-c", "user.name=u", "-c", "user.email=u@x", "commit", "-q",
                            "--allow-empty", "-m", "a"], **sp)
            wt = Path(t) / "Induk" / "repoku-workspace" / "worktree" / "TASK-1"
            subprocess.run(["git", "-C", str(g), "worktree", "add", "-q", str(wt)], **sp)
            kasus.append(("dari worktree: workspace milik repo utama, bukan task-1-workspace",
                          folder_workspace(wt).resolve() == (Path(t) / "Induk" / "repoku-workspace").resolve()))
        hm = halaman_html("```mermaid\nflowchart LR\n  A --> B\n```", "U", "k")
        kasus.append(("skrip Mermaid berversi pasti + integrity", "mermaid@10.9.8/" in hm and 'integrity="sha384-' in hm))
        dom_ok = '<pre class="mermaid" data-processed="true"><svg id="m1"></svg></pre>'
        dom_teks = '<pre class="mermaid">flowchart LR\n  A --&gt; B</pre>'
        kasus.append(("deteksi diagram: SVG terhitung tergambar, teks tidak",
                      diagram_tergambar(dom_ok + dom_teks) == (2, 1)))
        b = cari_browser()
        if b:
            fh = Path(t) / "x.html"
            fh.write_text(halaman_html("# Uji PDF\n\nIsi.", "Uji", "kaki"), encoding="utf-8")
            ok, pesan = cetak_pdf(fh, Path(t) / "x.pdf", b)
            kasus.append((f"cetak PDF lewat browser ({Path(b).name})", ok))
            fm = Path(t) / "m.html"
            fm.write_text(halaman_html("# Uji Mermaid\n\n```mermaid\nflowchart LR\n  A --> B\n```\n", "Uji", "k"),
                          encoding="utf-8")
            n, svg = cek_diagram(fm, b)
            if n == 1 and svg == 1:
                kasus.append(("Mermaid tergambar menjadi SVG lewat CDN + integrity", True))
            else:
                print("CATATAN: Mermaid belum tergambar (CDN tidak terjangkau dari mesin ini?); bukan kegagalan uji, "
                      "tetapi pada pemakaian nyata buat_pdf.py memberi PERINGATAN dan kode keluar 3.")
        else:
            print("CATATAN: tidak ada Chrome/Edge di mesin ini; uji cetak PDF dilewati.")
    for nama, ok in kasus:
        print(("LULUS " if ok else "GAGAL ") + nama)
    lulus = sum(ok for _, ok in kasus)
    print(f"RINGKASAN: {lulus}/{len(kasus)} kasus sesuai harapan.")
    return 0 if lulus == len(kasus) else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("berkas", nargs="*", help="berkas markdown (mis. docs/manusia/*.md)")
    ap.add_argument("--keluar", help="folder PDF (bawaan ../<repo>-workspace/rilis/v<versi>/)")
    ap.add_argument("--versi", help="versi aplikasi (bawaan dari docs/PROJECT.md)")
    ap.add_argument("--arsipkan-lama", action="store_true", help="pindahkan folder versi lain di rilis/ ke arsip/rilis/")
    ap.add_argument("--uji", action="store_true")
    a = ap.parse_args()
    if a.uji:
        return _uji()
    if not a.berkas:
        ap.error("beri minimal satu berkas markdown")
    root = Path.cwd()
    versi = a.versi or versi_aplikasi(root)
    if not a.keluar and not versi:
        ap.error('versi aplikasi tidak ditemukan: tulis baris "Versi aplikasi: x.y.z" di docs/PROJECT.md atau beri --versi')
    keluar = Path(a.keluar) if a.keluar else folder_workspace(root) / "rilis" / f"v{versi}"
    keluar.mkdir(parents=True, exist_ok=True)
    browser = cari_browser()
    gagal = peringatan = 0
    for b in a.berkas:
        sumber = Path(b)
        if not sumber.is_file():
            print(f"GAGAL  {b}: tidak ada")
            gagal += 1
            continue
        teks = sumber.read_text(encoding="utf-8", errors="replace")
        judul = next((ln.lstrip("# ").strip() for ln in teks.splitlines() if ln.startswith("# ")), sumber.stem)
        kaki = f"{judul} | versi {versi or '-'} | sumber {sumber.as_posix()}"
        fh = keluar / f"{sumber.stem}.html"
        fh.write_text(halaman_html(teks, judul, kaki), encoding="utf-8")
        if not browser:
            print(f"HTML   {fh} (tidak ada Chrome/Edge: buka berkas ini lalu Ctrl+P, Simpan sebagai PDF)")
            continue
        fp = keluar / f"{sumber.stem}.pdf"
        ok, pesan = cetak_pdf(fh, fp, browser)
        if ok:
            if "```mermaid" in teks:
                n, svg = cek_diagram(fh, browser)
                if n < 0 or svg < n:
                    peringatan += 1
                    print(f"PERINGATAN {sumber}: {max(n, 0) - svg if n >= 0 else '?'} diagram Mermaid tidak tergambar "
                          f"(jaringan/CDN tidak terjangkau?); di PDF tampil sebagai teks. Ulangi saat ada jaringan.")
            fh.unlink()
            print(f"PDF    {fp}")
        else:
            gagal += 1
            print(f"GAGAL  {sumber}: browser tidak menghasilkan PDF ({pesan.strip()[:200]}); HTML tetap di {fh}")
    if a.arsipkan_lama and versi:
        if keluar.parent.name != "rilis":
            print(f"LEWATI --arsipkan-lama: {keluar} tidak berada di folder rilis/ workspace")
        else:
            for p in arsipkan_lama(keluar.parent, versi):
                print(f"ARSIP  {p}")
    return 1 if gagal else (3 if peringatan else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp1252 saat dialihkan (P9)
    sys.exit(main())
