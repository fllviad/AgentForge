<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK X — MOBILE (KEYCHAIN/KEYSTORE) & DESKTOP (ELECTRON CONTEXT ISOLATION)

## X.1 Mobile security (iOS / Android)
Simpan token sensitif menggunakan OS secure storage: **Keychain** (iOS) dan **EncryptedSharedPreferences / Android Keystore** (Android). DILARANG menyimpan credentials di SharedPreferences biasa atau NSUserDefaults. Terapkan Certificate Pinning untuk endpoint API bernilai tinggi.

## X.2 Desktop security (Electron / Tauri)
Pada aplikasi berbasis web runtime (Electron): wajib aktifkan `contextIsolation: true`, setel `nodeIntegration: false`, dan gunakan `preload.js` dengan ekspos API minimal via `contextBridge`. Installer (.exe, .dmg) yang dibagikan ke pihak lain wajib ditandatangani dengan Code Signing Certificate resmi (sama dengan AG.5); untuk dipakai sendiri tidak wajib.

---

