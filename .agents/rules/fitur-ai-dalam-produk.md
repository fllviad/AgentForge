---
trigger: model_decision
description: 'FITUR AI / LLM DI DALAM PRODUK: KEAMANAN, MUTU (EVAL), BIAYA, PRIVASI. Wajib dibaca bila: Membangun atau mengubah fitur aplikasi yang memanggil model AI (chat, ringkasan, klasifikasi, RAG, agent di dalam produk), mengganti model/prompt produksi, atau menambah penyedia LLM.'
---
# FITUR AI / LLM DI DALAM PRODUK: KEAMANAN, MUTU (EVAL), BIAYA, PRIVASI
# Modul aturan DevAgentCore 1.8 (BARU di ver.claude; menunggu penerimaan User). Bagian 49.
# Aturan inti `AGENTS.md` menang bila bertentangan. Wajib dibaca bila: Membangun atau mengubah fitur aplikasi yang memanggil model AI (chat, ringkasan, klasifikasi, RAG, agent di dalam produk), mengganti model/prompt produksi, atau menambah penyedia LLM.

# ============================================================
# 49. FITUR AI DI DALAM PRODUK
# ============================================================

Modul ini tentang AI yang menjadi FITUR aplikasi User (bukan agent coding yang mengerjakan repo;
itu modul 47). Rujukan: Playbook Block Y (Y.1-Y.4) dan OWASP Top 10 for LLM Applications 2025.

### A. Keputusan desain (dicatat di ARCHITECTURE.md + ADR)
1. Penyedia & model: nama penyedia, ID model BERVERSI (bukan alias "latest"), negara pemrosesan
   (transfer lintas negara, modul 46C butir 4), pengaturan retensi/pelatihan data penyedia.
2. Data apa yang dikirim ke model; data pribadi spesifik tidak dikirim tanpa keputusan User;
   redaksi/pseudonimisasi bila memungkinkan.
3. Batas biaya: token per permintaan, per pengguna per hari, anggaran bulanan + alert. Saklar fitur
   berbiaya bawaan MATI (19E butir 4). Panggilan API berbayar saat pengembangan/uji tetap butuh ACC
   per panggilan (bagian 17).
4. Fallback jujur saat model gagal/timeout ("layanan AI sedang tidak tersedia"), bukan jawaban karangan.
5. Masukan yang melebihi batas konteks model ditangani sengaja: dihitung sebelum dikirim, lalu ditolak, dibagi, atau
   diringkas dengan pemberitahuan. Jawaban yang terpotong tidak ditampilkan seolah lengkap.

### B. Keamanan
1. Masukan pengguna dan dokumen yang diambil (RAG) = data tak tepercaya; pisahkan dengan tegas dari
   instruksi sistem (delimiter/struktur pesan).
2. Keluaran model divalidasi di server (structured output/JSON schema + validasi tipe/rentang/enum)
   sebelum dipakai. Keluaran model tidak pernah langsung dijalankan sebagai SQL, perintah shell,
   HTML tanpa sanitasi, atau keputusan finansial final.
3. Tool yang bisa dipanggil model di dalam produk: izin minimum, pisah baca/ubah, konfirmasi manusia
   untuk tindakan permanen/finansial/massal, batas iterasi dan token (Playbook Y.2).
4. RAG: otorisasi SEBELUM retrieval (pengguna hanya mendapat dokumen yang boleh ia baca); lindungi
   korpus dari peracunan.

### C. Mutu (eval)
1. Set uji (golden dataset) dibuat sebelum rilis: contoh nyata yang sudah dianonimkan + kriteria jawaban,
   termasuk kasus serangan dan kasus "harus menolak". Disimpan di repo (tanpa data pribadi riil).
2. Ganti prompt, model, atau parameter = perubahan kode: wajib lolos eval; hasil (skor sebelum/sesudah)
   jadi bukti task. Dilarang mengubah set uji demi lolos (setara melemahkan tes, Playbook AJ 22).
3. Eval yang memanggil API berbayar mengikuti bagian 17 (estimasi biaya + ACC).

### D. Operasi
1. Catat per panggilan: model, versi prompt, token, latensi, hasil validasi, tanpa isi data pribadi.
2. Pantau biaya harian dan tingkat kegagalan validasi; lonjakan = alert.
3. Keputusan otomatis yang memengaruhi hak orang (seleksi, penilaian kinerja, kredit) wajib punya
   peninjauan manusia dan jalur keberatan (UU PDP; modul 46C).
4. Kejujuran data (22B): fitur AI tidak mengarang angka, nama, sumber, atau testimoni.
