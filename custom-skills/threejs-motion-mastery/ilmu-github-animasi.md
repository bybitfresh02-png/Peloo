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

## Bedah mendalam 2026-12-21 (putaran kedua)

- GSAP: fisika tanpa friction rumus tertutup; dengan friction fixed-step 30 sps +
  rewind hitung maju dari awal = pola seek-aman semua simulasi iteratif. Ease sebagai
  data (CustomBounce squash sinkron posisi+skala). RoughEase/Wiggle random/ScrambleText
  non-deterministik tanpa seed.
- Anime.js: seek timeline paused + mute callback = deterministik resmi; scrambleText
  TIDAK seek-murni (RNG stateful), tulis ulang hash(seed,char,langkah). Adapter Three
  headless: commitChanges eksplisit sesudah seek. State global: satu film per proses.
- Lottie: easing bezier belah o/i per dimensi di-cache, hold h:1, tangent spasial
  arc-length, quaternion slerp, _mdf skip tak berubah. DataManager memutasi data,
  clone di pintu masuk. Expression = eval, bake jadi keyframe.
- Motion Canvas: simpan waktu logis cue + waktu frame terkuantisasi; SignalContext
  antrean tween mengingat timing terakhir; GeneratorScene recalculate+cache;
  Random dari meta.seed.
- Manim: introducer/remover + Add = masuk/keluar aktor di timeline; AnimationGroup+
  lag_ratio satu mekanisme komposisi; arah Manager + timeline JSON + evaluate()
  audit-sebelum-render.
- PixiJS: batch pecah hanya oleh blend ter-adjust/topologi/slot tekstur/filter;
  structureDidChange vs dirty-flag; cacheAsTexture di level shot, filter di level grup;
  BitmapText quad atlas untuk kata-per-kata; TextureSource vs Texture view UV.
- Remotion: frame integer + frameMapping lazy-clock + RNG mulberry32 hash-seed +
  delayRender berlabel timeout-2s = chunk/paralel/resume/audit per frame.
  measureSpring threshold 0,005 bertahan 20 frame.

## Ronde antrean 1–3 (2026-12-21)

- Metode baca GitHub: Raw + `line_start` melewati potongan blob ±1000 baris;
  listing via api.github.com/contents. GSAP 34/34 dan anime.js 72/72 file
  src tuntas; Lottie 174/177; Manim 91 file penuh; Motion Canvas 77 penuh;
  PixiJS/Remotion antrean prioritas tuntas, bukan seluruh repo.
- Inertia/lemparan: hitung titik akhir + snap dulu, kurva kuadratik tertutup
  menyusul — deterministik tanpa integrasi.
- Spring: substep tetap 120 Hz terhadap waktu fixed = hasil sama lintas fps.
- Play tak teramati (cache/skip tanpa updater): lompat satu langkah ke frame
  terakhir, jangan melangkah semua frame.
- Tangkap snapshot keadaan awal di `begin()`, bukan konstruksi — objek bisa
  pindah sebelum play.
- Transisi antar shot = fungsi murni (progress, direction); waspadai konvensi
  prev/next terbalik pada shader transisi.
- Three.js di pipeline frame: frameloop mati + advance manual per frame +
  gerbang aset berlabel sebelum frame dianggap siap.
- Validasi geometri/path eksplisit dan gagal di build; jangan warn+undefined
  diam-diam seperti getPath anime.js.

## Ronde penutup (2026-12-21)

- Lottie 177/177, Remotion antrean prioritas, Motion Canvas antrean, Manim
  175/191 Python penuh + GLSL 41/41, PixiJS antrean §8.13 tuntas; sisa
  persis per repo di dokumen bedah masing-masing.
- Transisi shot: fungsi murni (progress, direction), easing di timing
  terpisah; epsilon tumpang 0,01% satu sisi anti garis putih 1px, snap di
  frame akhir; wipe komplementer dua sisi hemat piksel CPU.
- Kunci cache = hash isi + semua parameter piksel + versi alat; metadata
  turunan ikut cache; tulis atomik. Cache segmen ketat, cache aset longgar
  adalah sumber bug basi.
- Seed semua random/shuffle/spring layout; nondeterminisme diam-diam adalah
  musuh render deterministik.
- Teks kata-per-kata: animasikan transform quad/kata, bukan posisi glyph
  yang di-round ke piksel bulat.
- Cue narator: waitUntil(event) + offset di meta + drag menggeser event dan
  sesudahnya; simpan asal/stack tiap cue untuk QA menunjuk baris naskah.
- Koleksi per-frame: pool + kapasitas ganda, nol alokasi sesudah warm-up;
  jangan tahan referensi basi di slot lama.

## Ronde 2 (2026-12-21): ComfyUI, Whisper, yt-dlp, OpenCV, Godot, MoviePy, Tone.js

Detail: ~/workspace/ilmu-github/RINGKASAN-RONDE2.md + ronde2-<repo>.md.

- yt-dlp (217rb, Unlicense, 9/10): manifest render.json satu dict kontrak;
  DSL profil render + dry-run; segmen berlabel hook/jumpscare/cta mode
  mark/remove memotong media+subtitle; chapter kelas satu → clip otomatis;
  postprocessor chain bertahap; render-archive idempoten.
- ComfyUI (152rb, GPL-3.0, 8/10): graf resep JSON per film, cache
  tanda-tangan input + partial re-execution (ubah node terakhir, hanya
  hilirnya jalan), lazy input, subgraph per format, resep+seed tertanam MP4.
  Ambil konsep tulis ulang bersih, jangan tempel kode GPL/custom node.
- Godot (122rb, MIT, 9/10): AnimationPlayer→Mixer→AnimationTree; urutan
  klip→blend→IK→spring→constraint; root motion, klip RESET, OneShot,
  Blend2 berfilter per track, state switch Immediate/Sync/At End;
  Movie Maker fixed-fps + audio lockstep memvalidasi render deterministik.
- Whisper (115rb, MIT, 9/10): word_timestamps DTW = aligner teks
  kata-per-kata chibi; probability rendah penanda QC; initial_prompt kunci
  ejaan lokal; anti-halusinasi berlapis; clip_timestamps presisi kata;
  transkripsi sekali simpan JSON, temperature 0, fp16 mati di CPU.
- OpenCV (92rb, Apache-2.0, 9/10): chroma key berlapis soft-alpha→despill→
  morphology→feather→temporal anti-flicker; LK/DIS optical flow, MOG2,
  FaceDetectorYN landmark mata; stabilisasi dan kebalikannya shake horor;
  QA flow magnitude anti-diam. Haar/HOG keluar core di 5.x.
- MoviePy (15rb, MIT, 8/10): Clip=frame_function(t) murni, Effect dataclass
  idempoten, mask adalah clip, TextClip auto-fit bisection+ascent/descent,
  detect_scenes, MakeLoopable. Default encode-nya jangan dipakai.
- Tone.js (15rb, MIT, 9/10): Transport + bahasa waktu musikal, Sequence
  sub-array pattern jedag, MembraneSynth resep kick, sintesis nol sampel;
  satu daftar event → audio + frame round(t×30) nol drift; Offline render
  WAV lalu mux; acak ber-seed, node di closure bukan di callback.
