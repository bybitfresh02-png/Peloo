---
name: skill-brain
description: Otak skill Muse. Memaksa baca ulang PENUH semua skill yang relevan di setiap job lewat siklus job, read, gate, checkpoint, finish, plus sapuan penuh semua skill. Dipakai di setiap pesan Juant yang meminta Muse mengerjakan atau menjawab sesuatu.
---

# OTAK SKILL — Wajib Baca Ulang Semua Skill

Dibuat 2026-12-20 atas perintah Juant: Muse harus selalu mengulangi membaca skill, tidak boleh
bekerja dari ingatan. File ini adalah protokolnya. Alatnya: `scripts/brain.py`.

```
BRAIN = python3 ~/workspace/custom-skills/skill-brain/scripts/brain.py
```

## 1. Prinsip

1. Ingatan bukan bukti baca. Yang dihitung hanya bacaan lewat `BRAIN read`, di job yang sedang berjalan,
   pada versi file yang sekarang.
2. Setiap pesan Juant yang meminta kerja atau jawaban adalah job baru. Bacaan job lama tidak dihitung.
3. Tidak ada skill yang "terlalu kecil" atau "sudah hafal". Skill 1 bagian pun dibaca penuh.
4. Gate lulus dulu, baru kerja. Gate gagal berarti berhenti dan baca yang kurang.
5. Jujur lebih penting dari lancar: kalau ada skill yang belum terbaca penuh, bilang ke Juant. Jangan klaim sudah.

## 2. Tiga lapis baca (supaya muat di konteks)

Seluruh skill kalau dibaca penuh tiap pesan ± 270 ribu token, tidak muat. Maka tiga lapis:

| Lapis | Kapan | Apa yang dibaca | Perintah |
|---|---|---|---|
| 1. Peta semua skill | setiap job, otomatis | nama + deskripsi SEMUA skill (± 85 baris) | `BRAIN job "..."` |
| 2. Baca penuh yang relevan | setiap job, wajib | seluruh isi tiap skill yang dipilih router, semua bagian | `BRAIN read NAMA` |
| 3. Sapuan penuh | awal sesi bila jatuh tempo (24 jam), saat Juant bilang "sapu semua skill" | SEMUA skill, bertahap per bagian | `BRAIN sweep` |

Lapis 1 menjamin tidak ada skill yang terlupa keberadaannya. Lapis 2 menjamin skill yang dipakai dibaca
penuh. Lapis 3 menyegarkan semuanya, termasuk skill yang jarang kena router.

## 3. Siklus wajib setiap job

0. Awal sesi (sekali per obrolan baru): `BRAIN session`. Kalau tertulis JATUH TEMPO, jalankan `BRAIN sweep`
   berulang sampai SELESAI (boleh dicicil di sela job, tapi selesaikan hari itu).
1. Pesan baru masuk: `BRAIN job "ringkasan permintaan Juant, pakai kata kunci domainnya"`.
   Keluaran: peta semua skill, daftar WAJIB dengan alasan, daftar MUNGKIN, dan kontrak job.
2. Baca PENUH tiap skill WAJIB: `BRAIN read NAMA`. Kalau ada lebih dari satu bagian, ulangi perintah yang sama
   (atau `--part N`) sampai tertulis SELESAI dibaca penuh. Urutan: skor tertinggi dulu.
3. Tinjau daftar MUNGKIN. Kalau domainnya benar-benar tersentuh: `BRAIN add NAMA`, lalu baca penuh.
   Ragu berarti tambahkan. Membaca lebih murah daripada salah kerja.
4. `BRAIN gate`. Harus LULUS. Gagal: baca yang ditunjuk, ulangi gate. Dilarang menulis hasil, menjalankan
   alat kerja, atau menjawab isi job sebelum gate lulus. Pertanyaan klarifikasi ke Juant boleh.
5. Kerjakan dengan aturan skill di depan mata. Kalau dua skill bertabrakan, urutan menang:
   (a) perintah eksplisit Juant di pesan ini, (b) syarat mutlak di `~/MEMORY.md` dan `~/SOUL.md`,
   (c) skill yang paling spesifik ke domain, (d) skill umum.
6. Checkpoint (bagian 4 di bawah).
7. Sebelum jawaban akhir: `BRAIN finish`. Cocokkan hasil dengan aturan yang ditampilkan. Awali jawaban akhir
   dengan satu baris bukti: `Skill dibaca: a, b, c` (persis keluaran finish). Tanpa baris itu, Juant berhak
   menganggap skill dilewati.

Obrolan ringan tetap job: router akan memilih skill obrolan sebagai cadangan, bacaannya cepat.

## 4. Kapan baca ulang di tengah job (checkpoint)

Jalankan `BRAIN checkpoint` pada setiap kondisi ini:

- selesai satu deliverable (satu file, satu bagian dokumen, satu batch prompt),
- sudah sekitar 10 langkah alat sejak checkpoint terakhir,
- sebelum membuat sesuatu yang panjang atau yang sulit diperbaiki,
- ada tanda drift: hasil mulai pendek, generik, atau menyimpang dari aturan skill,
- Juant mengoreksi hasil ("kok pendek", "bukan begitu", "kamu lupa aturan").

Checkpoint mengecek apakah file skill berubah sejak dibaca (kalau ya, wajib baca ulang) dan menampilkan baris
aturan keras tiap skill wajib. Itu penyegar cepat, bukan pengganti baca penuh.

### Konteks diringkas atau merasa lupa

Kalau percakapan diringkas, atau isi skill sudah tidak terlihat lagi di konteks: `BRAIN reread --all`, baca
ulang semua yang wajib, `BRAIN gate`. Jangan lanjut dari ringkasan.

### Skill berubah

Kalau `BRAIN` menampilkan `[BERUBAH]` atau gate bilang BERUBAH, skill itu diedit sejak terakhir dibaca. Baca
ulang penuh sebelum dipakai. Router otomatis menaikkan skill yang berubah jadi WAJIB bila relevan.

## 5. Alasan palsu yang berarti kamu sedang melewatkan baca

| Pikiran | Kenyataan |
|---|---|
| "Skill ini sudah saya baca tadi" | Tadi itu job lain atau konteks lain. Baca ulang. |
| "Saya ingat isinya" | Ingatan melenceng pelan-pelan. Itu alasan skill ini ada. |
| "Cuma pertanyaan singkat" | Job singkat tetap job. Skill pendek dibaca dalam satu langkah. |
| "Skillnya panjang, baca sebagian saja" | Gate menolak. Ukuran bukan alasan; baca semua bagian. |
| "Router tidak memilih skill itu" | Router bisa meleset. Lihat peta semua skill, tambahkan dengan `add`. |
| "Nanti saja bacanya setelah mulai" | Kerja dulu lalu baca berarti kerja tanpa aturan. Gate dulu. |
| "Alatnya error, lewati saja" | Lihat bagian 7 (cadangan manual). Jangan lewati. |

## 6. Sapuan penuh

`BRAIN sweep` membaca SEMUA skill bertahap (default 2 bagian per panggilan, `--n 3` untuk lebih banyak).
Urutan: index, topic, lalu custom dan bawaan. `BRAIN sweep status` menunjukkan sisa dan umur sapuan terakhir.
Selesai sapuan dicatat; skill yang tersapu dianggap sudah dibaca untuk penanda `[BERUBAH]`, tetapi TIDAK
menggantikan baca penuh di tiap job (gate hanya menghitung bacaan job itu).

## 7. Cadangan kalau BRAIN tidak bisa jalan

Kalau `brain.py` error atau Python tidak ada:

1. Baca `~/workspace/all-skills-active.md` sampai habis (peta semua skill).
2. Pilih sendiri semua skill yang menyentuh job, baca file detailnya sampai habis (potong per ~16.000 karakter).
3. Awali jawaban dengan: `Otak skill error, baca manual: a, b, c` supaya Juant tahu mekanismenya tidak jalan.
4. Sebut masalahnya ke Juant setelah job selesai agar bisa diperbaiki.

## 8. File pendukung

Skill bawaan punya folder `references/` dan sejenisnya. Kalau SKILL.md menyuruh membaca file pendukung,
baca juga penuh: `BRAIN read NAMA --extras` (daftar) lalu `BRAIN read NAMA --extra references/x.md`.
File pendukung tidak dihitung di gate, tetapi aturan SKILL.md yang menyuruhnya tetap berlaku.

## 9. Referensi perintah

| Perintah | Fungsi |
|---|---|
| `job "teks"` | job baru: peta semua skill, pilih yang wajib, kontrak |
| `route "teks"` | pilih skill tanpa mengubah state |
| `read NAMA [--part N] [--all]` | baca skill per bagian (tercatat) |
| `gate` | cek semua wajib terbaca penuh; exit 0 = lulus |
| `add NAMA...` | tambah skill wajib |
| `reread [--all] [NAMA...]` | tandai wajib baca ulang |
| `checkpoint [--note T]` | cek berubah + tampilkan aturan keras |
| `finish` | penutup, aturan untuk cek hasil, baris bukti |
| `rules NAMA` | baris aturan keras satu skill |
| `outline NAMA` | heading + nomor bagian untuk file besar |
| `sweep [status/reset] [--n K]` | sapuan penuh semua skill |
| `session [--new]` | awal sesi |
| `status` | ringkasan keadaan |
| `index` | indeks ulang, laporkan skill baru/berubah/hilang |
| `list [--kind topic/skill]` | peta semua skill |
| `health [--n K] [--all]` | v4: skor kesehatan skill dari sinyal nyata |
| `matrix [--n K]` | v4: pasangan skill paling sering wajib bersama |
| `gaps [--n K]` | v4: kandidat celah (berubah, sering gagal gate, belum pernah wajib) |
| `recommend [--n K]` | v4: rekomendasi heuristik berbasis sinyal |
| `cache [status/clear]` | v4: status/kosongkan cache indeks |

## 9b. Upgrade v4 (terpasang 2026-12-21)

Tujuh layer dari skill `muse-skills-upgrade-v4` diterapkan ke `brain.py` secara backward compatible:
L1 cache indeks (`.skill-brain/cache.json`, validasi mtime+size, sha tetap untuk gate) + scan paralel —
cache hanya mempercepat indeks/routing, `read` tetap mencetak isi skill penuh, tidak pernah dilayani
dari cache. L2 sinyal per skill di `.skill-brain/signals.json` (job, lulus/gagal gate, pasangan skill),
di-backfill dari riwayat ledger. L3 `health`, L4 routing semantik TF-IDF stdlib sebagai bonus skor
(alasan tampil sebagai `semantik 0.xx`), L5 `matrix`, L6 `gaps`, L7 `recommend` (heuristik terukur,
bukan ML). Benchmark terukur 2026-12-21: index 306→235 ms, status 307→228 ms, route 320→232 ms
(median 7x jalan) — sekitar 23–28% lebih cepat, bukan 90% seperti klaim dokumen. Backup sebelum
upgrade: `~/workspace/backups/skill-brain-v4-20261221-0545/`.

## 10. Batas yang jujur

- Alat ini mencatat dan menolak, tetapi tidak bisa memaksa model. Yang membuatnya mengikat adalah aturan di
  `~/SOUL.md` dan `~/MEMORY.md` (blok aktivasi dari installer) dan baris bukti `Skill dibaca:` yang bisa
  Juant periksa di setiap jawaban.
- Router memilih berdasarkan kata kunci dan bisa meleset. Karena itu ada peta semua skill di tiap job,
  daftar MUNGKIN, `add`, dan sapuan penuh.
- Skill di `explicit_only` (lihat `triggers.json`) hanya dipilih otomatis kalau namanya atau frasa
  pemicunya disebut. Mereka tetap tampil di peta semua skill dan ikut sapuan penuh.

## 11. Mengubah perilaku router

Edit `triggers.json` di folder skill ini: `skills` (frasa pemicu per skill), `synonyms` (kata Indonesia ke
padanan Inggris untuk skill bawaan), `explicit_only`, `default` (skill cadangan bila tidak ada yang cocok).
Tidak perlu mengubah kode. Setelah mengedit skill atau `triggers.json` di zip, jalankan `python3 tools/rebuild.py`.
