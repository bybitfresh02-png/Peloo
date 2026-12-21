---
name: muse-skills-upgrade-v4
description: Upgrade v4 sistem skill Muse dan Otak Skill — 7 layer (caching dan paralelisasi, signal tracking, health dashboard, semantic routing, interaction matrix, predictive gaps, AI meta-learning) dengan roadmap implementasi 90 hari. Dipakai saat Juant meminta upgrade, mempercepat, atau memperbaiki sistem skill/Otak Skill, routing skill, cache bacaan skill, atau kesehatan skill.
---

# MUSE SKILLS UPGRADE v4

Dipasang 2026-12-21 atas perintah Juant dari `MUSE_SKILLS_UPGRADE_v4_COMPLETE.zip`
(SHA-256 `ca2d0f54e849f0f8f11336df6db08add8e048d2cc1c90ae072fde10a8044b4e2`).
Paketnya dokumentasi saja: 5 file, tanpa script installer. Isi lengkap ada di `detail/`:

- `detail/README_UPGRADE_v4.md` — navigasi dan ringkasan, baca pertama.
- `detail/MUSE_SKILLS_UPGRADE_QUICKSTART_v4.md` — ringkasan eksekutif, roadmap 90 hari, langkah minggu pertama.
- `detail/MUSE_SKILLS_UPGRADE_ARCHITECTURE_V4.md` — desain 7 layer secara mendalam.
- `detail/MUSE_SKILLS_UPGRADE_IMPLEMENTATION_v4.md` — implementasi teknis dan contoh kode Python
  (cache_manager, signal_tracker, health_dashboard, test suite).
- `detail/INDEX_UPGRADE_v4.txt` — indeks paket.

## Tujuh layer

1. **Caching & Parallelization** — bacaan skill di-cache supaya baca ulang jauh lebih cepat,
   baca paralel untuk banyak skill.
2. **Signal Tracking** — catat sinyal pemakaian tiap skill (dipakai, berhasil, gagal, dikoreksi).
3. **Health Dashboard** — skor kesehatan tiap skill dan trennya.
4. **Semantic Routing** — routing job ke skill berbasis makna, bukan cuma kata kunci.
5. **Interaction Matrix** — peta skill yang sering dipakai bersama dan sintesis lintas skill.
6. **Predictive Gaps** — deteksi celah skill sebelum jadi masalah.
7. **AI Meta-Learning** — estimasi kualitas dan perbaikan skill otomatis dari sinyal.

## Status: TERPASANG 2026-12-21

Atas perintah eksplisit Juant ("Lah harus pasang lah"), tujuh layer diterapkan ke
`skill-brain/scripts/brain.py` (988→1283 baris) secara backward compatible; perintah lama tidak
berubah perilaku. Backup: `~/workspace/backups/skill-brain-v4-20261221-0545/`.

- L1 cache indeks `.skill-brain/cache.json` (validasi mtime_ns+size, sha untuk gate) + scan paralel
  ThreadPoolExecutor. Cache tidak melayani `read`; baca-penuh tetap utuh. Perintah `cache`.
- L2 sinyal `.skill-brain/signals.json`: job/gate/pasangan per skill, backfill dari riwayat ledger,
  dicatat saat job ditutup (finish/diganti), kegagalan sinyal tidak menggagalkan job.
- L3 `health [--n K] [--all]`: skor 0–100 = 25% umur file + 30% pemakaian + 25% lulus gate +
  10% tidak berubah + 10% beban bagian. Rata-rata awal terukur 65,3/100 (89 skill, 10 job).
- L4 routing semantik TF-IDF cosine stdlib, bonus maks +4,5, alasan `semantik 0.xx` tampil di route.
  Contoh: "film horor threejs jump scare narator" threejs-motion-mastery naik peringkat 3→2;
  "buatin motion typography yang lebih keren" wajib 6→7 (video_iklan_gacor ikut);
  "cari situs penghasil uang yang lagi viral" tetap cadangan obrolan-workflow (tidak ada skill uang).
- L5 `matrix`, L6 `gaps`, L7 `recommend`: laporan dari sinyal nyata; L6/L7 heuristik terukur,
  bukan ML/prediksi sungguhan. Data sinyal masih tipis (10 job), makin akurat seiring pemakaian.
- Benchmark median 7x jalan: index 306→235 ms, status 307→228 ms, route 320→232 ms
  (23–28% lebih cepat; klaim dokumen 90% tidak terbukti dan tidak dipakai).
- Terverifikasi: compile, index/status/route, health/matrix/gaps/recommend/cache, siklus job uji
  di home terpisah (gate gagal benar saat belum terbaca, lulus sesudah read --all, finish + baris
  bukti), job asli j0011 tetap aktif dan gate lulus.

## Aturan pakai

- Implementasi lanjutan layer mana pun ke `skill-brain/scripts/brain.py` tetap harus atas perintah
  Juant, backward compatible, dan terverifikasi (gate tetap lulus, sapuan tetap jalan).
- Klaim angka di dokumen (mis. baca 90% lebih cepat, routing 85% ke 94%) adalah target
  dokumen, bukan hasil terukur di mesin ini. Ukur sendiri sebelum mengklaim.
- Contoh kode di dokumen implementasi adalah referensi; tulis ulang dan uji sebelum dipakai,
  jangan salin buta.
- Protokol Otak Skill yang berlaku tetap yang di `skill-brain/SKILL.md` sampai Juant
  memerintahkan perubahan.
