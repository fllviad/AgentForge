#!/bin/sh
# AgentForge - peluncur hook lintas OS (Windows Git Bash, macOS, Linux).
# Pemakaian (dari .claude/settings.json):  sh "<proyek>/.claude/hooks/run_hook.sh" guard_bash.py
# Mencari Python 3.8+ yang BENAR-BENAR jalan: python3 -> python -> py (Windows launcher).
# Stub Microsoft Store "python3" yang gagal dilewati.
# Tidak ada Python = perintah DITAHAN (exit 2, fail-closed), bukan diloloskan diam-diam.
# stdin (JSON dari Claude Code) diteruskan apa adanya.

# Pesan dibedakan (laporan pilot Pochi 1.4.0): "skrip tidak ada" vs "perintah sistem gagal dijalankan" (mis. proses
# tidak bisa dibuat saat mesin sangat sibuk). Keduanya tetap fail-closed (exit 2).
case "$0" in
  */*) DIR=${0%/*} ;;  # tanpa proses tambahan: 0,1 detik lebih cepat di Windows (1.11.0)
  *) DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) ;;
esac
SKRIP="$1"
if [ -z "$SKRIP" ]; then
  echo "PAGAR AgentForge: nama skrip hook tidak diberikan di .claude/settings.json; perintah ditahan. Lapor ke User." >&2
  exit 2
fi
if [ -z "$DIR" ]; then
  echo "PAGAR AgentForge: folder hook tidak dapat ditentukan (perintah sistem gagal dijalankan, mis. mesin sangat sibuk); perintah ditahan. Coba lagi sekali; bila berulang, lapor ke User." >&2
  exit 2
fi
if [ ! -f "$DIR/$SKRIP" ]; then
  echo "PAGAR AgentForge: skrip hook '$SKRIP' tidak ada di $DIR; perintah ditahan. Lapor ke User." >&2
  exit 2
fi
# Pagar yang kosong atau terpotong berjalan tanpa galat dan meloloskan semua perintah (1.7.1, laporan Spectrack).
# Pagar kit selalu berakhir dengan blok __main__; pagar proyek bebas bentuknya, jadi hanya diperiksa tidak kosong.
rusak=""
case "$SKRIP" in
  guard_*) grep -q '__main__' "$DIR/$SKRIP" || rusak=1 ;;
  pagar_*) [ -s "$DIR/$SKRIP" ] || rusak=1 ;;
esac
if [ -n "$rusak" ]; then
  echo "PAGAR AgentForge: skrip hook '$SKRIP' kosong atau terpotong; perintah ditahan. Lapor ke User: pulihkan berkasnya dari Git (CARA_PAKAI.md)." >&2
  exit 2
fi
# Pagar PreToolUse (kit `guard_*`, proyek `pagar_*` sejak 1.7.0) dijalankan induk tipis ini (1.11.0): cek versi Python, tenggat, dan gagal-tertutup.
# Exit selain 0/2 (mis. crash) dan hook yang habis waktu dibaca Claude Code sebagai galat non-blok, jadi perintahnya LOLOS; induk menahannya.
# Putusan induk: 10 = lolos, 12 = ditahan. Kode lain = Python ini tidak bisa dipakai, calon berikutnya dicoba; tidak pernah berarti lolos.
# `-I -S`: berkas di folder pengguna, PYTHONPATH, dan `.pth` tidak ikut dijalankan (laporan Spectrack). Tanpa kutip tunggal di dalam teksnya.
INDUK='
import subprocess, sys
if sys.version_info < (3, 8):
    sys.exit(1)
masukan, batas = sys.stdin.buffer.read(), int(sys.argv[1])
try:
    r = subprocess.run([sys.executable] + sys.argv[2:], input=masukan, capture_output=True, timeout=batas)
except subprocess.TimeoutExpired:
    sys.stderr.write("DITOLAK PAGAR AgentForge: pemeriksaan perintah melewati %d detik, jadi perintah ditahan. Boleh: pecah menjadi beberapa "
                     "perintah, atau tulis DATA panjang (pesan commit, teks) ke berkas lewat alat Write lalu rujuk berkasnya. "
                     "Perintah terlarang tetap dilarang di dalam skrip." % batas)
    sys.exit(12)
sys.stdout.buffer.write(r.stdout)
sys.stderr.buffer.write(r.stderr)
if r.returncode not in (0, 2):
    sys.stderr.write("PAGAR AgentForge: pagar berhenti tidak wajar (exit %d); perintah ditahan. Lapor ke User." % r.returncode)
sys.exit(12 if r.returncode else 10)
'
case "$SKRIP" in
  guard_*) set -- 10 -I -S "$DIR/$SKRIP" --anak ;;  # 10 = TENGGAT_DETIK di guard_bash.py
  pagar_*) set -- 25 -s "$DIR/$SKRIP" ;;  # pagar proyek boleh memakai paket terpasang dan berkas di sebelahnya
esac
ada_python=""
for c in python3 python py; do
  command -v "$c" >/dev/null 2>&1 || continue
  ada_python="$c"
  case "$SKRIP" in
    guard_*|pagar_*)
      { galat=$("$c" -I -S -c "$INDUK" "$@" 2>&1 >&3 3>&-); rc=$?; } 3>&1
      if [ "$rc" -eq 10 ] || [ "$rc" -eq 12 ]; then
        [ -z "$galat" ] || printf '%s\n' "$galat" >&2
        exit $((rc - 10))
      fi
      ;;
    *)  # hook lain (Stop, SessionEnd) tetap exec: di sana exit 2 bermakna lain
      if "$c" -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" >/dev/null 2>&1; then
        exec "$c" "$DIR/$SKRIP"
      fi
      ;;
  esac
done
if [ -n "$ada_python" ]; then
  echo "PAGAR AgentForge: Python ditemukan ($ada_python) tetapi gagal dijalankan atau bukan 3.8+ (mis. mesin sangat sibuk, atau stub Microsoft Store); perintah ditahan. Coba lagi sekali; bila berulang, lapor ke User." >&2
else
  echo "PAGAR AgentForge: Python 3.8+ tidak ditemukan (python3/python/py). Perintah ditahan sampai Python terpasang. Lapor ke User." >&2
fi
exit 2
