<!-- Pecahan playbook. Master utuh disimpan User di luar kit; jangan diedit di sini, buat ulang lewat tools/pecah_playbook.py --sumber <master>. -->

# BLOCK Y — AI / LLM ENGINEERING, INDIRECT INJECTION & AGENT GOVERNANCE

## Y.1 Defense against prompt injection (Direct & Indirect)
- Anggap seluruh konten eksternal (input pengguna, web scraping, file PDF parsed, tool outputs) sebagai **Untrusted Data**.
- **Indirect Prompt Injection Defense:** teks di dalam dokumen retrieval TIDAK BOLEH dianggap sebagai instruksi sistem. Pisahkan secara tegas antara konteks sistem (*system instruction*) dan konteks data (*retrieved payload*).
- Gunakan pembatas tegas (delimiters XML tags / JSON schema).
- Validasi output LLM sebelum dikonsumsi fungsi hilir. Gunakan **Structured Outputs** (JSON Schema enforcement natif dari provider model) dibanding parsing teks bebas via regex.

## Y.2 Tool calling & Excessive agency guardrails
- Berikan izin alat (*tool privileges*) seminimal mungkin. Pisahkan alat baca (*read-only*) dari alat mutasi (*mutation*).
- **Human-in-the-Loop Approval:** mutasi permanen, penghapusan data, transaksi keuangan, email massal, atau eksekusi perintah shell/SQL DDL WAJIB meminta konfirmasi eksplisit dari pengguna sebelum dieksekusi.
- Terapkan execution timeout, batas jumlah iterasi loop agen (maks 10–20 langkah), serta batas konsumsi token untuk mencegah infinite loop dan *Token DoS*.

## Y.3 RAG & Vector database governance
Terapkan Access Control List (ACL) pada tahap retrieval vector (*pre-retrieval authorization*): dokumen yang di-retrieve hanya dokumen yang memang memiliki izin baca sesuai hak akses user yang login. Lindungi vector store dari corpus poisoning.

## Y.4 Fitur LLM di dalam produk: mutu, biaya, privasi (BARU ver.claude)
v3.5 kuat di keamanan prompt, tetapi belum mengatur cara memastikan fitur AI *benar* dan *terjangkau* sepanjang waktu.
- **Eval sebelum rilis dan setiap ganti model/prompt:** siapkan set uji (golden dataset) berisi contoh nyata yang sudah dianonimkan + jawaban/kriteria yang diharapkan, termasuk kasus serangan (injection) dan kasus "harus menolak". Perubahan prompt, model, atau parameter dianggap perubahan kode: wajib lolos eval, dicatat di ADR bila signifikan.
- **Patok versi model:** gunakan ID model berversi di konfigurasi (bukan alias "latest"), simpan di satu konstanta/konfigurasi, dan rencanakan migrasi sebelum model dihentikan penyedia.
- **Keluaran terstruktur + validasi:** gunakan structured outputs/JSON schema, lalu tetap validasi di server (tipe, rentang, enum). Keluaran model tidak pernah langsung menjadi SQL, perintah shell, HTML tanpa sanitasi, atau keputusan finansial final.
- **Batas biaya & latensi:** tetapkan batas token per permintaan, per pengguna per hari, dan anggaran bulanan dengan alert (selaras Block Z). Gunakan streaming SSE untuk respons panjang, timeout tegas, dan fallback yang jujur ("layanan AI sedang tidak tersedia"), bukan jawaban karangan.
- **Privasi:** jangan mengirim data pribadi spesifik ke API LLM tanpa dasar pemrosesan, kajian transfer lintas negara (Block V), dan pengaturan penyedia yang menonaktifkan pelatihan atas data pelanggan. Lakukan redaksi/pseudonimisasi sebelum dikirim bila memungkinkan.
- **Keputusan otomatis:** bila keluaran AI memengaruhi hak orang (seleksi karyawan, penilaian kinerja, kredit), sediakan peninjauan manusia dan mekanisme keberatan (UU PDP).
- **Observabilitas AI:** catat model, versi prompt, jumlah token, latensi, dan hasil validasi per panggilan (tanpa isi data pribadi) supaya regresi mutu dan lonjakan biaya terlihat.
- **Kejujuran data (selaras AgentForge 22B):** fitur AI tidak boleh mengisi angka, nama, atau testimoni yang tidak ada di data. Bila data kosong, tampilkan "Belum ada data".

---

