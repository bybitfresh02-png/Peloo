# Ilmu GitHub: remotion-dev/remotion

> Dibaca langsung dari halaman GitHub pada 2026-12-21, tanpa clone / instal / menjalankan script repo. WASM tidak dipakai.
> Tujuan: mencuri *konsep* untuk pipeline Three.js headless CPU deterministik `seek(t)`, motion typography, horor chibi vertikal, dan meme kucing label kuning — bukan menyalin kode Remotion (lihat jebakan lisensi).

## 1. Identitas repo (terbaca di halaman utama)

- Repo: `remotion-dev/remotion` — "Make videos programmatically with React".
- Bintang: **80.598**; fork 7.107; watcher 216; commit 44.675; release 709; tag 944.
- Branch default: `main`; commit saat dibaca `f7bf0e882db6f7b06e0069bb418c6792f1ec2473`.
- Dibuat 2020-06-23, publik, tidak diarsipkan, bukan fork.
- Lisensi di GitHub: **Other (NOASSERTION)** — bukan MIT, bukan lisensi OSI standar. Detail di §3.
- Topik: `javascript`, `react`, `video`. Bahasa persentase tidak ditampilkan halaman yang terbaca; dari isi repo terlihat dominan TypeScript/TSX (packages/core, renderer), compositor adalah binary Rust, dan ada `go.work`/`go.work.sum` di root (ada komponen Go, mis. `lambda-go`). Jangan kutip persentase bahasa — tidak terverifikasi dari bacaan ini.
- Root: `packages/` (inti monorepo), `patches/`, `scripts/`, `LICENSE.md`, `README.md`, `package.json`, `turbo.json`, `bun.lock`/`bunfig.toml`, `tsconfig.json`, plus folder agen/editor (`.agents/skills`, `.claude`, `.codex`, `.cursorignore`, `.zed`, `.vscode`, `AGENTS.md`, `DESIGN.md`).

### README (terbaca penuh)
Posisi produk tiga jalur: membuat video secara *agentik* (lewat agen AI), *interaktif* (seperti editor video biasa), dan *programatik* (teknologi web, video sebagai kode). Klaim otomasi: design system aset animasi, batch rendering "jutaan video di infrastruktur sendiri", dan membangun aplikasi/editor video. Mulai: `npx create-video@latest` (ini perintah instalasi — **tidak dijalankan**, hanya dicatat). Dokumentasi diklaim 1.200+ halaman di remotion.dev (tidak dibaca dalam tugas ini, tugasnya repo GitHub). README sendiri memperingatkan: "Remotion has a special license and requires obtaining a company license in some cases."

## 2. Struktur `packages/` (daftar terbaca sampai `studio-protocol`, alfabet s; ekor t–z tidak terlihat)

Monorepo raksasa, 100+ entri terlihat. Yang relevan:

- **Inti**: `core` (API React: Composition, Sequence, Series, interpolate, spring, Audio/Video/Img), `renderer` (render headless + ffmpeg), `compositor` + `compositor-<platform>` (binary Rust per OS/arsitektur: darwin arm64/x64, linux arm64/x64 gnu+musl, win32 x64 msvc), `bundler`, `cli`, `player`, `studio-protocol`, `create-video`.
- **Render farm / cloud**: `lambda`, `lambda-client`, `lambda-binaries`, `lambda-go`/`lambda-php`/`lambda-python`/`lambda-ruby` (+ contohnya), `cloudrun`.
- **Media**: `media`, `media-parser`, `media-utils`, `remotion-media`, `captions`, `fonts`, `google-fonts`, `gif`, `lottie`, `rive`, `skia`, `shapes`, `paths`, `noise`, `motion-blur`, `light-leaks`, `luts`, `effects`, `sfx`, `elevenlabs`, `openai-whisper`, `install-whisper-cpp`.
- **Lain**: `animation-utils`, `layout-utils`, `rounded-text-box`, `rough-notation`, `animated-emoji`, `gsap`, `maptiler`, `preload`, `streaming`, `licensing`, `sdk`, `skills`, contoh-contoh (`example`, `example-videos`, `jonnys-videos`), plugin agen/editor, `eslint-*`, `it-tests`.

Pelajaran struktur: satu repo memisahkan *authoring API* (core), *render engine* (renderer), *native compositor* (Rust), *distribusi render* (lambda/cloudrun), dan *ekosistem* (captions/fonts/shapes) sebagai paket terpisah. Pipeline Jono bisa meniru pemisahan ini secara longgar: `timeline/` (seek+sequence), `render/` (frame→ffmpeg), `audio/`, `captions/`, tanpa meniru nama/kode.

## 3. LISENSI — persisnya (LICENSE.md terbaca penuh, 63 baris)

Ini bagian terpenting. Remotion **source-available dengan lisensi dua tingkat**, bukan MIT murni:

- Pembuka: tergantung jenis entitas hukum; individu dan perusahaan kecil boleh memakai Remotion membuat video gratis (bahkan komersial), perusahaan for-profit ukuran tertentu wajib **Company License**. Disebut juga: di Remotion 5.0 lisensi akan sedikit berubah (tautan detail perubahan tidak dibuka — celah bacaan).
- **Free License** — yang berhak: (1) individu; (2) organisasi for-profit dengan **hingga 3 karyawan**; (3) organisasi non-profit/not-for-profit; (4) yang sedang mengevaluasi dan belum memakai secara komersial.
- **Penggunaan yang diizinkan** (bagi yang berhak Free License): memakai software secara non-komersial atau komersial untuk membuat video dan gambar, dan memodifikasi software sesuka hati untuk kebutuhan sendiri atau menyumbang perbaikan kembali ke Remotion.
- **Penggunaan yang dilarang**: menyalin atau memodifikasi kode Remotion untuk tujuan **menjual, menyewakan, melisensikan, melisensikan ulang, atau mensublisensikan derivatif Remotion sendiri**.
- Tanpa garansi ("as is"); support best-effort via GitHub Issues/Discord. Copyright © 2026 Remotion.
- **Company License**: wajib bila tidak masuk kelompok Free License; memberi hak pakai yang sama seperti Free License + support prioritas; harga/pembelian lewat remotion.dev (harga tidak dibaca).

### Jebakan lisensi untuk pengguna/Jono
1. Sebagai **individu**, pengguna saat ini masuk Free License — bahkan untuk video komersial (mis. clipping/monetisasi atas nama pribadi). Tapi status itu berubah bila jadi badan usaha for-profit >3 karyawan; saat itu wajib Company License berbayar. Jangan anggap "gratis selamanya untuk semua skala".
2. **Dilarang membuat produk turunan untuk dijual/dilisensikan** dari kode Remotion. Jadi jangan fork lalu jual "Remotion versi Jono", dan jangan tempel kode sumbernya ke produk yang dilisensikan ke orang lain.
3. Mencuri **konsep/ide** (frame-driven, interpolate, spring, sequence) dan menulis implementasi sendiri dari nol adalah jalur aman yang dipakai catatan ini; menyalin file `interpolate.ts`/`spring-utils.ts` apa adanya bukan.
4. Catatan asal-usul di dalam kode: `interpolate.ts` dan `easing.ts` berkomentar diambil dari React Native (`facebook/react-native` AnimatedInterpolation/Easing). Rumus easing/spring adalah matematika umum; tetap tulis ulang sendiri, jangan copy-paste badan file Remotion.
5. Lisensi 5.0 akan berubah — sebelum keputusan adopsi nyata, baca ulang LICENSE versi yang dipakai.

## 4. API inti `packages/core` (dari daftar `src/` + file yang dibuka)

Daftar `core/src` terbaca alfabet a–l (terpotong di `loading-indicator.tsx`); file m–z (termasuk berkas hook `useCurrentFrame` itu sendiri) **tidak terlihat langsung** — konsepnya terkonfirmasi dari `SequenceContext.tsx`, `TimelineContext.tsx`, `Composition.tsx`, dan hasil pencarian pihak ketiga, ditandai sebagai begitu di bawah.

Komponen/konsep yang terlihat dari nama file: `Composition`, `Still`, `Sequence`, `series/` (Series), `loop/`, `freeze.tsx`, `AbsoluteFill`, `Img`, `audio/`, `video/`, `animated-image/`, `canvas-image/`, `Artifact`, `Folder`, `delay-render.ts`, `cancel-render.ts`, `interpolate.ts`, `interpolate-colors.ts`, `easing.ts`, `bezier.ts`, `spring/`, `buffering.tsx`, `RenderAssetManager`, `get-static-files.ts`, `codec.ts`.

### 4.1 Frame-driven rendering (konsep nomor satu)
Video = fungsi murni dari nomor frame. `useCurrentFrame()` mengembalikan frame saat ini (0-indexed; di dalam `<Sequence>` relatif terhadap awal sequence — terkonfirmasi pencarian pihak ketiga + adanya `SequenceContext`), `useVideoConfig()` memberi `{fps, width, height, durationInFrames}`. Semua animasi diturunkan dari frame; timer/CSS animation/`Date.now`/`Math.random` dilarang karena render headless bisa paralel/out-of-order dan harus deterministik.

**Curi untuk Three.js:** ini persis `seek(t)` Jono, tapi Remotion menegaskan kontraknya: satu sumber kebenaran `frame`, bukan detik mengambang. Adopsi: `seekFrame(f)` sebagai API primer, `t = f / fps` turunan; state scene = fungsi murni `(frame, props)`; RNG harus seeded per frame/shot; tidak ada akumulasi state antar-frame (kecuali checkpoint eksplisit, lihat spring). Ini yang membuat render bisa di-chunk dan diulang identik.

### 4.2 `interpolate` (file dibuka, 1.000 baris; terbaca bagian awal ±450 baris tampilan)
Memetakan rentang input ke rentang output: `interpolate(frame, [0, 30], [0, 1], options)`. Opsi yang terlihat di tipe:
- `easing`: satu fungsi atau array per segmen.
- `extrapolateLeft` / `extrapolateRight`: `'extend' | 'identity' | 'clamp' | 'wrap'` — perilaku di luar rentang eksplisit, bukan diam-diam clamp.
- `output`: `'linear' | 'perceptual-scale'`; `outputType`: `'font-weight' | 'scale' | 'translate' | 'rotate' | 'transform-origin'`; `posterize` (kuantisasi langkah — berguna gaya stop-motion/chibi).
- Versi sekarang juga menginterpolasi string CSS (scale/translate/rotate/transform-origin dengan unit) — bagian besar file adalah parser itu; tidak relevan untuk Three.js, jangan tiru kompleksitasnya.
- Ada `interpolate-colors.ts` terpisah untuk warna.

**Curi:** satu fungsi `interp(frame, [f0,f1,...], [v0,v1,...], {easing, extrapolate})` multi-segmen untuk semua properti (posisi kamera, opacity label, skala kepala chibi, intensitas jump scare). Default aman untuk film: `clamp` kedua sisi; `wrap` untuk loop tekstur/air; `extend` hanya sadar risiko. `posterize` untuk gerakan patah-patah disengaja. Tulis sendiri ±40 baris; jangan salin parser CSS-nya.

### 4.3 `Easing` (file terbaca penuh, 168 baris)
Katalog: `step0`, `step1`, `linear`, `ease` (bezier 0.42,0,1,1), `quad`, `cubic`, `poly(n)`, `sin`, `circle`, `exp`, `elastic(bounciness)`, `back(s=1.70158)`, `bounce` (konstanta klasik 7.5625, ambang 1/2.75 dst.), `bezier(x1,y1,x2,y2)`, `spring({...})` sebagai easing, dan pembungkus `in` / `out` (`1-easing(1-t)`) / `inOut` (belah di 0.5). Detail bagus: kurva yang hanya terdefinisi di [0,1] (circle, bounce) di-clamp inputnya agar extrapolate `extend` tidak menghasilkan NaN; `Easing.spring` punya `allowTail` + `durationRestThreshold` dan menandai `remotionShouldExtendRight`.

**Curi:** tabel easing yang sama sebagai fungsi murni `t→t` (rumus matematika umum), plus aturan clamp-anti-NaN. Untuk horor: `out(exp)` untuk hantu menyergap, `step0/step1` untuk flicker lampu/kedip frame, `back`/`elastic` untuk label meme dan pop teks kata-per-kata, `bounce` untuk kucing mendarat. Motion typography: `out(cubic)` masuk, `in(cubic)` keluar adalah pola dasarnya.

### 4.4 `spring` (folder terbaca penuh: `index.ts`, `spring-utils.ts`; `measure-spring.ts` tidak dibuka)
- API: `spring({frame, fps, config, from=0, to=1, durationInFrames, durationRestThreshold, delay, reverse})`.
- `SpringConfig`: `damping` (default 10), `mass` (1), `stiffness` (100), `overshootClamping` (false). Damping ≤0 ditolak dengan error eksplisit (animasi tak akan pernah berhenti → infinite loop).
- Fisika analitik, bukan integrasi Euler kasar: `zeta = damping / (2√(stiffness·mass))`, `omega0 = √(stiffness/mass)`; cabang under-damped (zeta<1, berosilasi) vs critically/over-damped, dengan envelope `exp(-zeta·omega0·t)`, sin/cos `omega1·t`; langkah waktu dibatasi maks 64ms.
- Determinisme + performa seek: hasil di-cache per `(frame, fps, config)` (maks 2.048 entri, eviksi tertua), checkpoint state integer tiap 64 frame (maks 64 config × 128 checkpoint), hanya resume dari frame integer agar langkah pecahan tidak mengubah simulasi; koefisien per delta waktu di-cache (maks 32). Komentar kode eksplisit soal ini.
- `durationInFrames` menormalkan durasi alami spring (diukur `measureSpring`) ke durasi yang diminta; `reverse` dan `delay` ditangani dengan aritmetika frame sebelum fisika; `overshootClamping` memotong di 1.

**Curi:** spring adalah obat "kaku" yang paling langsung untuk keluhan pengguna (karakter/label/teks yang bergerak linear terasa robotik). Implementasi sendiri: fungsi murni `springAt(frame, fps, {damping, mass, stiffness})` dengan rumus analitik yang sama (matematika pegas teredam umum), cache per config, dan `measureSpring` untuk tahu kapan gerakan selesai agar shot berikutnya bisa dijadwalkan. Preset yang layak dicoba: label kuning meme `damping` rendah (overshoot lucu), kepala chibi angguk `stiffness` sedang, kamera horor jangan spring (terlalu playful) kecuali recoil jump scare. Ingat: spring mengembalikan nilai bisa >1 / <0 — untuk opacity wajib clamp sendiri atau `overshootClamping`.

### 4.5 `Sequence` / `Series` (Series terbaca penuh 317 baris; Sequence.tsx tidak dibuka, props terlihat dari pemakaian di Series)
- `<Series>` menyambung adegan berurutan: anak hanya boleh `<Series.Sequence durationInFrames offset?>`; `from` anak berikutnya dihitung akumulatif (`currentStartFrame = startFrame + offset`, `nextStartFrame = currentStartFrame + duration`), `offset` negatif/positif menggeser (overlap untuk transisi), durasi terakhir boleh `Infinity`, validasi keras (offset harus integer finite, anak string ditolak, `loop` dilarang di Series.Sequence — taruh Loop di dalam).
- `<Sequence from durationInFrames>` (dari props yang diteruskan Series): `name`, `hidden`, `showInTimeline`, `freeze`, `trimBefore`, `playbackRate`, `layout`, style. Di dalam sequence, frame lokal mulai dari 0.
- Ada `loop/`, `freeze.tsx`, `Track.tsx`, premount (`PremountContext`, `default-premount-in-seconds.ts`) — menyiapkan aset sebelum sequence tampil agar tidak pop-in.

**Curi:** model timeline deklaratif untuk film Jono: daftar shot `{name, durationInFrames, offset}` yang dihitung akumulatif jadi jadwal absolut, tiap shot menerima `localFrame` mulai 0 — persis kebutuhan horor chibi (shot desa→ladang→jump scare) dan meme kucing (shot berganti lokasi/prop mengikuti cerita, label per shot). `offset` negatif = overlap transisi/crossfade; `freeze` = tahan frame untuk beat komedi/seram; `premount` = preload tekstur/model shot berikutnya sebelum tampil (penting di CPU lambat: jangan decode aset di frame tampil). Validasi keras ala Series (durasi/offset NaN ditolak dengan pesan menyebut index) layak ditiru untuk script timeline Jono.

### 4.6 Audio, aset, delayRender (dari nama file/paket; isi tidak dibuka)
`core/src/audio/` + `video/`, `RenderAssetManager`, `delay-render.ts`/`cancel-render.ts`, `buffering.tsx`: pola "tunda render frame ini sampai aset siap, dengan timeout dan label" dan pembatalan render. Di renderer terlihat `create-audio.ts`, `combine-audio.ts`, `merge-audio-track.ts`, `create-silent-audio.ts`, `get-silent-parts.ts`, `aac-priming.ts`, `extract-audio.ts`, `compress-audio.ts`.

**Curi:** (1) kontrak `delayRender(label)`/`continueRender` untuk font/tekstur/model yang belum termuat — frame tidak boleh difoto sebelum aset siap, dan label membuat hang bisa dilacak; (2) audio dibangun sebagai trek terpisah yang digabung di akhir (narator + SFX + musik sebagai aset berjadwal frame, bukan diputar real-time), termasuk trek sunyi eksplisit bila perlu dan perhatian priming AAC (relevan dengan riwayat kompatibilitas audio pengguna — tapi ingat preferensi pengguna: tanpa trek audio sunyi untuk ekspornya; Remotion justru membuatnya bila codec menuntut, jadi sadari bedanya).

## 5. Renderer + compositor (daftar `renderer/src` terbaca a–n; compositor README terbaca)

`packages/compositor`: "Rust binary for Remotion", paket internal tanpa dokumentasi; binary per platform dipisah jadi paket `compositor-<os>-<arch>[-gnu|-musl|-msvc]`. Renderer mengorkestrasi: browser headless (`browser/`, `ensure-browser.ts`, `make-page.ts`, `cycle-browser-tabs.ts`, `apply-chromium-options.ts`), pembagian kerja (`chunk.ts`, `combine-chunks.ts`, `can-use-parallel-encoding.ts`, `get-concurrency.ts`, `get-cpu-count.ts`, `next-frame-to-render.ts`, `ensure-frames-in-order.ts`, `frame-range.ts`, `get-frame-padded-index.ts`), encoding ffmpeg (`call-ffmpeg.ts`, `ffmpeg-args.ts`, `create-ffmpeg-complex-filter.ts`, `codec.ts`, `crf.ts`, `bitrate.ts`, `finalize-fast-start.ts`, `can-concat-seamlessly.ts`, `combine-video-streams*.ts`), aset (`collect-assets.ts`, `compress-assets.ts`), dan folder `memory/`, `locks.ts`, `error-handling/`. (Semua ini inferensi dari nama file yang terbaca, bukan isi file.)

**Curi untuk CPU headless Jono:**
1. **Chunk + combine**: render rentang frame sebagai chunk mandiri lalu gabung; chunk gagal cukup diulang chunk itu. Di satu VM CPU, ini berarti paralelisme terbatas (mis. 2–4 worker tab/proses) + resume per chunk — jauh lebih tahan banting untuk render 2–3 menit daripada satu proses monolit.
2. **Concurrency dari jumlah CPU**, bukan angka ajaib; tab browser di-cycle berkala (melawan kebocoran memori Chromium/Three.js software rendering).
3. **Frames in order dijamin eksplisit** walau selesai tidak berurutan; penamaan frame padded index.
4. **Faststart di langkah final** (`finalize-fast-start.ts`) — sejalan format kompatibel pengguna (960×540, H.264 Main, tanpa B-frame, faststart).
5. Compositor native terpisah = pelajaran arsitektur: pekerjaan piksel/encode jangan di JS; serahkan ke ffmpeg/native. Jono sudah begitu; pertahankan.

## 6. Lambda / render farm (hanya daftar paket terlihat; isi tidak dibuka karena rate-limit)

Paket `lambda` + `lambda-client` + `lambda-binaries` + klien multi-bahasa (Go/PHP/Python/Ruby) + `cloudrun` menunjukkan model: bundle komposisi sekali, render dipecah ke banyak fungsi cloud paralel per chunk frame, hasil digabung. README mengklaim batch rendering skala besar di infrastruktur sendiri.

**Curi sebatas konsep:** karena frame adalah fungsi murni, render bisa dipecah horizontal tanpa koordinasi state — syaratnya determinisme §4.1 dan aset yang bisa diakses semua worker. Untuk Jono hari ini (satu VM CPU, tanpa GPU) ini belum praktis dan berbayar; nilai nyatanya adalah disiplin chunking lokal §5. Jangan adopsi Lambda/CloudRun tanpa keputusan biaya eksplisit pengguna. Klien multi-bahasa dan `licensing` package tidak relevan.

## 7. Yang tidak relevan / jangan ditiru

- React/DOM/CSS sebagai permukaan gambar (Jono: Three.js canvas). Parser string CSS di `interpolate`, `AbsoluteFill`, layout DOM — lewati.
- Studio/editor interaktif, Player, SDK, plugin agen/editor, `skills`/`agent-plugin` — produk, bukan ilmu render.
- Ekosistem khusus: `maptiler`, `elevenlabs`, `openai-whisper`, `lottie`/`rive`/`skia` (berisiko WASM — pengguna menolak WASM), `gsap`, `rough-notation`, `animated-emoji`, compliance a11y, codemods, eslint config.
- Skala monorepo 100+ paket dan 44 ribu commit: jangan tiru kompleksitas organisasinya; ambil 5 konsep di bawah saja.

## 8. Lima hal paling layak dicuri (urutan nilai untuk pipeline Jono)

1. **Kontrak frame murni** — `seekFrame(f)`, state = f(frame), RNG seeded, tanpa timer. Fondasi chunking/resume/determinisme.
2. **`interp` multi-segmen + extrapolate eksplisit + easing katalog** — satu bahasa gerak untuk kamera, label, teks kata-per-kata, jump scare.
3. **`spring` analitik + cache/checkpoint + measureSpring** — obat kaku untuk meme kucing & chibi; tahu durasi alami gerakan untuk penjadwalan shot.
4. **Timeline Series/Sequence** — shot berurutan akumulatif, frame lokal 0, offset overlap, freeze, premount aset, validasi keras.
5. **Renderer chunk-combine** — concurrency per CPU, cycle tab, urutan frame dijamin, faststart final, audio sebagai trek terjadwal yang dimux di akhir; `delayRender(label)` agar aset belum siap tidak terfoto.

## 9. Cakupan baca (jujur)

Terbaca penuh: halaman utama repo, README, `LICENSE.md`, daftar `packages/` (a–`studio-protocol`), daftar `core/src` (a–l), daftar `renderer/src` (a–n), `easing.ts`, `spring/index.ts`, `spring/spring-utils.ts`, `series/index.tsx`, README `compositor`.
Terbaca sebagian: `interpolate.ts` (1.000 baris; awal ±450 baris tampilan — tipe/opsi dan parser string; badan fungsi interpolasi numerik di ekor tidak terlihat).
Tidak terbaca: ekor daftar `packages/` (t–z), `core/src` m–z (termasuk berkas `useCurrentFrame`/`useVideoConfig` dan `Sequence.tsx` sendiri), isi `audio/`, `measure-spring.ts`, isi file renderer (hanya nama), isi `lambda/src`, `core/src/index.ts`, detail perubahan lisensi 5.0, harga Company License, dokumentasi remotion.dev. Penyebab: browser.open kena **429 rate-limit** setelah ±11 halaman; sesuai aturan, berhenti dan tidak mengulang. Konsep `useCurrentFrame`/`useVideoConfig` di atas ditopang hasil browser.search pihak ketiga + nama file konteks di core, bukan bacaan file aslinya — tandai sebagai belum terverifikasi langsung bila dikutip lebih jauh.
Tidak dilakukan: clone, instal, menjalankan script/perintah repo apa pun, WASM.

## 10. Peringkat kegunaan: 8/10

Alasan: ini repo yang paling langsung relevan dengan pipeline Jono — frame-driven deterministik, interpolate/easing/spring, sequence timing, dan renderer chunk adalah persis empat masalah pipeline Three.js headless saat ini (kaku, penjadwalan shot, render CPU lama, aset pop-in), dan semuanya bisa diimplementasikan ulang kecil-kecilan tanpa React. Dikurangi 2 poin: lisensi source-available dua tingkat melarang menyalin kode untuk derivatif yang dijual/dilisensikan dan mewajibkan lisensi perusahaan di atas 3 karyawan, permukaan DOM/React-nya tidak terpakai, dan skala monoreponya jauh melebihi kebutuhan. Sebagai tambang konsep: sangat kaya; sebagai dependensi langsung: hanya bila pengguna sadar lisensi dan benar-benar butuh editor/batch React.
