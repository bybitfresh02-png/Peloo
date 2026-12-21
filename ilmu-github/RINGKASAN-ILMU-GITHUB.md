# Ringkasan Ilmu GitHub Berbintang Banyak — untuk Pipeline Animasi Jono

Dibaca langsung dari GitHub 2026-12-21, satu persatu, tanpa instal/clone/menjalankan script, tanpa WASM.
Konteks: Three.js headless CPU, render deterministik frame-by-frame seek(t), motion typography,
horor chibi vertikal, meme kucing label kuning.

## Peringkat kegunaan

| Peringkat | Repo | Bintang | Lisensi | Nilai | Inti yang dicuri |
|---|---|---:|---|---:|---|
| 1 | greensock/GSAP | 32.646 | Standard no-charge (Webflow), gratis penuh termasuk bekas Club | 9/10 | Position parameter timeline, label babak, nested timeline, stagger distribusi, modifiers/snap, seek deterministik |
| 1 | ManimCommunity/manim | 44.600 | MIT dobel | 9/10 | Model play/alpha, rate functions unik, lag_ratio, updater/ValueTracker, kamera-frame, cache partial-movie per segmen |
| 3 | remotion-dev/remotion | 80.598 | Source-available dua tingkat (gratis individu/≤3 karyawan) | 8/10 | Frame murni, interpolate multi-segmen, spring analitik, Series/Sequence, render chunk-combine |
| 3 | juliangarnier/anime | 76.230 | MIT (editor visual proprietari) | 8/10 | Timeline seek + stretch ke durasi narator, blend aditif, stagger grid 3D ber-seed, spring perseptual, irregular easing horor |
| 3 | pixijs/pixijs | 49.210 | MIT | 8/10 | Instruction-based batching, RenderGroup/Layer, cacheAsTexture, BitmapText/SplitText, GraphicsContext bersama |
| 3 | airbnb/lottie-web | 33.241 | MIT | 8/10 | Format keyframe JSON {a,k}, goToAndStop deterministik, segments/markers, precomp, data terpisah dari renderer |
| 3 | motion-canvas/motion-canvas | 21.445 | MIT | 8/10 | Scene generator, flow kombinator all/chain/sequence, signals, time events cue narator, flex layout label |

## Pelajaran yang langsung bisa diterapkan

1. **Timeline bahasa adegan (GSAP + anime.js)**: susun shot dengan position parameter
   (`<`, `>-0.1`, `label+=0.2`), label = penanda babak yang bisa di-seek, nested timeline
   per shot dengan timeScale sendiri, `stretch()` timeline dipaskan ke durasi narator TTS.
   Seek selalu mute callback; efek samping jangan di onUpdate; pakai fromTo bukan from.
2. **Frame murni (Remotion)**: video = fungsi nomor frame. seekFrame(f) primer, detik turunan,
   RNG wajib seeded. interpolate multi-segmen dengan extrapolate eksplisit clamp/extend/wrap.
3. **Spring analitik (Remotion + anime.js + Motion Canvas)**: fungsi murni dari t, aman seek
   acak, parameter perseptual bounce+duration, settling dihitung di muka. Obat kaku label
   kuning, pop chibi, jumpscare. Bukan integrasi numerik.
4. **Rate functions unik Manim**: smooth sigmoid, there_and_back_with_pause (hantu muncul-diam-pulang),
   running_start (anticipation), wiggle, squish_rate_func (kompres animasi ke jendela dalam
   shot panjang), lag_ratio = stagger kata-per-kata.
5. **Blend aditif (anime.js) + lapisan additive**: gerakan dasar replace, tremble/gemetar/
   napas dijumlahkan sebagai delta. Anti-kaku tanpa saling menimpa.
6. **Stagger kaya (GSAP + anime.js)**: from center/edges/grid, ease distribusi, seed+jitter
   reproducible. Untuk huruf label, kata narator, lampu desa menjalar, kerumunan chibi.
7. **Cache per segmen (Manim)**: hash tiap shot/play, ubah shot 7 tanpa render ulang 1-6.
   Penghemat terbesar mesin CPU. Frozen frame untuk wait/diam.
8. **Time events (Motion Canvas)**: cue bernama dari timestamp TTS dalam tabel JSON,
   waitUntil('nama'). Obat sinkron narator hardcode.
9. **Signals + updater (Motion Canvas + Manim)**: satu sumber (tracker ketakutan, posisi
   kucing) menggerakkan banyak properti deklaratif: label mengikuti karakter, kamera
   mengikuti pocong. Cabut updater saat shot selesai.
10. **Format keyframe JSON (Lottie)**: pola {a,k}, keyframe {t,s,i,o,h}, hold h:1,
    markers/segments = antrean shot, precomp = karakter dipakai ulang, data terpisah
    dari renderer (satu deskripsi, render Three.js + preview canvas).
11. **Batching & cache layer (PixiJS)**: instruction set dipakai ulang antar-frame,
    RenderLayer urutan lepas hierarki, cacheAsTexture subtree statis, BitmapText atlas
    glyph murah, filter di level grup bukan per objek.
12. **Easing horor**: irregular(length, randomness, seed) anime.js untuk gerak hantu
    patah-patah dan flicker reproducible.

## Jebakan lisensi (ringkas)

- GSAP: gratis penuh termasuk bekas Club, tapi bukan open-source; dilarang bikin
  visual-animation-builder no-code pesaing Webflow. Aman untuk pipeline video.
- Remotion: gratis individu/organisasi ≤3 karyawan termasuk komersial; dilarang menjual
  derivatif kodenya; >3 karyawan wajib Company License. Curi konsep, tulis sendiri.
- anime.js: library MIT, editor visual @animatorkit/editor proprietari. Pin versi (churn v4→v5).
- Manim/PixiJS/Lottie/Motion Canvas: MIT, sertakan notice bila menyalin kode.
  Dependensi dan aset/font punya lisensi sendiri. Transcoder Basis/KTX2 = WASM, dihindari
  sesuai aturan pengguna. Paket ffmpeg Motion Canvas mengunduh biner, butuh persetujuan.

## Cakupan jujur

Tiap repo: halaman repo + README + lisensi + struktur folder dibaca langsung; file inti
dibaca penuh sejauh halaman GitHub memberi; beberapa file terpotong crawl atau kena
rate-limit 429 dan dicatat apa adanya di catatan per repo. Ini bukan bedah baris-per-baris
seluruh repo raksasa. Detail: anime.md, remotion.md, pixijs.md, manim.md, gsap.md,
lottie-web.md, motion-canvas.md di folder ini.

## Bedah mendalam per repo (2026-12-21, putaran kedua)

Dokumen: bedah-gsap.md, bedah-anime.md, bedah-lottie-web.md, bedah-motion-canvas.md,
bedah-manim.md, bedah-pixijs.md, bedah-remotion.md.

Cakupan terukur: GSAP 32/34 file src tercakup (24 penuh, 8 terpotong crawl, 2 kena 429:
Draggable, MotionPathPlugin). Anime.js 47/67 file terpetakan penuh, 16 terpotong,
4 belum dibuka + folder svg/ belum terpetakan. Lottie 15 file penuh 4.521 baris,
total player/js belum terverifikasi (listing kena 429). Motion Canvas ~95 path
terpetakan, 6 file inti penuh + Node.ts sebagian. Manim 1/103 file penuh baris-per-baris
(animation.py 768 baris), ±65 konsep teridentifikasi, ±38 baru nama, 429 berat.
PixiJS ±233 entri terpetakan, Batcher.ts penuh 827 baris, Container.ts terpotong,
±18 file inti via cuplikan berpath. Remotion 18/18 topik prioritas, 17/18 file
terverifikasi langsung (13 penuh, 4 sebagian).

Temuan baru terpenting: fisika GSAP deterministik fixed-step+rewind; scrambleText
anime.js ternyata tidak seek-murni walau ber-seed; expression Lottie = eval arbitrer,
bake jangan jalankan; waktu logis vs fixed Motion Canvas; Manim arah refactor
Manager+timeline JSON+evaluate tanpa render; batching PixiJS hanya pecah oleh
blend/topologi/slot tekstur/filter; determinisme Remotion = kontrak arsitektur
(frame integer, RNG hash-seed, delayRender berlabel).

Sisa antrean persis ada di tiap dokumen bedah. Belum tuntas baris-per-baris seluruh
repo; hambatan utamanya rate-limit 429 GitHub dan pemotongan crawl file >1000 baris.

## Bedah antrean ronde 1–3 (2026-12-21, sesi lanjutan)

Kunci metode baru: tautan **Raw GitHub + `line_start`** ter-render penuh melewati
potongan blob ±1000 baris; listing folder lewat `api.github.com/contents`.
429 ditangani jeda + pindah file/repo, file kena 429 tidak diulang dalam sesi
yang sama (diulang ronde berikut).

Cakupan akhir jujur per repo:
- **GSAP: 34/34 file `src` penuh, antrean kosong.**
- **Anime.js: 72/72 file `src/` penuh, antrean kosong** (hanya src branch
  master, bukan tests/examples/dist).
- **Lottie: 174/177 file `player/js` penuh** + 1 kosong terverifikasi;
  sisa `utils/shapes/ShapeCollection.js` dan
  `elements/htmlElements/HEffects.js` (429 ronde terakhir). Total resmi 177
  (koreksi dari 173).
- **Motion Canvas: 77 file penuh** termasuk Node.ts ujung-ke-ujung, ffmpeg
  tuntas, curves 22/23; sisa `getBezierSplineProfile.ts`, sebagian ui,
  docs subfolder. Paket ffmpeg GPLv3 + biner terunduh, butuh persetujuan.
- **Manim: 91 file penuh** dari ±135 terpetakan; animation 16/16, geometry
  7/7, graphing 5/5, renderer/opengl 8/8. Sisa ekor `scene/scene.py`
  (429), ±44 file belum penuh, tests/example_scenes belum disentuh.
- **PixiJS: folder atas 25/26 terpetakan**, Container/Matrix/Color ekor
  tuntas, puluhan file kunci penuh; tetap bukan baca tuntas seluruh `src`
  (sisa di bedah-pixijs.md §8.13). compressed-textures di luar antrean (WASM).
- **Remotion: seluruh antrean prioritas tuntas level file langsung** kecuali
  `transitions slide.tsx/wipe.tsx` dan `timeline-utils/src/index.ts` (429);
  bukan klaim bedah seluruh monorepo.

Temuan baru terpenting: Inertia GSAP = kuadratik tertutup (titik akhir dulu,
kurva menyusul); spring Motion Canvas substep tetap 120 Hz deterministik
lintas fps; play Manim tak teramati dilompatkan satu langkah ke frame
terakhir (hemat CPU aman); snapshot keadaan awal Manim saat `__init__` rawan
basi — tangkap di `begin()`; presentasi transisi Remotion fungsi murni
(progress, direction) dengan jebakan prevImage=masuk/nextImage=keluar;
ThreeCanvas Remotion `frameloop='never'` + advance manual = pola persis
pipeline Three.js kita; modifier Lottie pb/zz/op geometri layak tiru;
batching/mask/pool PixiJS dengan beberapa bug kandidat tercatat per repo.

## Ronde penutup (2026-12-21, sesi lanjutan berikutnya)

Semua antrean tercatat dikerjakan beruntun, 0×429 di keempat jalur.
- **Lottie: 177/177 file `player/js` tuntas** (176 penuh + 1 kosong
  terverifikasi). Antrean kosong.
- **Remotion: seluruh antrean prioritas tuntas level file langsung**
  (presentations 23/23); bukan seluruh monorepo. Antrean kosong.
- **Motion Canvas: antrean tuntas**, kumulatif 110 file penuh, curves 23/23.
  Sisa hanya opsional di luar tugas awal (ui generik, docs lain, core/2d
  yang belum dibuka isinya).
- **Manim: paket 191 file Python — 175 penuh baris-per-baris** + 5 palet
  warna tabel data (sengaja tidak baris-per-baris) + 11 `__init__` kosong;
  GLSL 41/41 penuh. Sisa: isi tests/example_scenes (struktur saja),
  docs/packaging/CI di luar paket.
- **PixiJS: antrean §8.13 ditutup** (45 file Raw utuh ronde ini), folder
  atas 25/26 terpetakan; tetap bukan baca tuntas seluruh `src`, sisa
  persis di bedah-pixijs.md §9.10. compressed-textures di luar antrean (WASM).

Temuan baru terpenting: slide/wipe Remotion fungsi murni + epsilon 0,01%
anti-garis-putih + wipe komplementer dua sisi; kunci cache aset Manim
berulang kali tak lengkap vs cache segmen yang ketat; nondeterminisme
diam-diam Manim (Graph/StreamLines tanpa seed); bug PixiJS BlendModePipe
pop salah indeks, hook vertex.start WebGPU hilang, kerning bitmap asimetris,
glyph di-round ke piksel bulat; Time Events Motion Canvas = pola cue
narator persis + sourceMaps dobel-klik ke baris naskah.
