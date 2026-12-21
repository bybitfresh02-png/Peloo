# Bedah Mendalam: remotion-dev/remotion — packages inti

> Tanggal: 2026-12-21. Metode: halaman GitHub lewat `browser.open` + `browser.search` saja.
> DILARANG dan TIDAK dilakukan: instal, clone, menjalankan script/perintah repo, WASM.
> Baca pendahulu: `~/workspace/ilmu-github/remotion.md` (lisensi dua tingkat, bukan MIT murni —
> jangan salin kode; curi konsep, tulis implementasi sendiri).
> Status bacaan dibedakan tegas di tiap baris: **LANGSUNG** = file/halaman GitHub dibuka,
> **SEBELUMNYA** = terbaca langsung pada sesi `remotion.md`, **SNIPPET** = hanya cuplikan
> hasil search/dokumentasi, belum verifikasi file aslinya.

## 1. Peta `packages/` (LANGSUNG sesi ini)

Halaman folder `packages` terbaca 218 baris tampilan: **100 entri** dari `.cargo` sampai
`studio-protocol` (alfabet a–s). Ekor t–z tidak tampil (batas 100 entri halaman), jadi total
sebenarnya >100 dan tidak diklaim. Lima paket prioritas semuanya ada di daftar terpetakan:
`core`, `renderer`, `player`, `cli`, `media-utils`.

Kelompok terpetakan (dari 100 entri terlihat):

- **Inti authoring/render**: `core`, `renderer`, `compositor` + 7 paket
  `compositor-<os>-<arch>` (darwin arm64/x64, linux arm64/x64 gnu+musl, win32 x64 msvc),
  `bundler`, `browser-bundler`, `cli`, `player`, `player-a11y`, `preload`, `create-video`.
- **Distribusi render**: `lambda`, `lambda-client`, `lambda-binaries`, klien
  `lambda-go/-php/-python/-ruby` (+ contoh), `cloudrun`.
- **Media/visual**: `media`, `media-parser`, `media-utils`, `remotion-media`, `captions`,
  `fonts`, `google-fonts`, `gif`, `lottie`, `rive`, `skia`, `shapes`, `paths`, `noise`,
  `motion-blur`, `light-leaks`, `luts`, `effects`, `sfx`, `animation-utils`, `layout-utils`,
  `rounded-text-box`, `rough-notation`, `animated-emoji`, `gsap`, `maptiler`.
- **Studio/editor/agen**: `studio-protocol` (ekor terlihat), `browser-studio`,
  `agent-plugin`, `claude-code-plugin`, `kimi-code-plugin`, `minimax-code-plugin`,
  `antigravity-plugin`, `skills`, `skills-evals`, `sdk`, `licensing`, `streaming`.
- **Lain**: `docs`, `example*`, `example-videos`, `jonnys-videos`, `it-tests`,
  `eslint-*`, `codemods`, `elevenlabs`, `openai-whisper`, `install-whisper-cpp`,
  `compliance/a11y`, `convert`, `design`, `brand`, `bugs`, `dockerfiles`.

Pelajaran struktur: authoring API (`core`), render engine (`renderer`), compositor native
(Rust, per platform), distribusi (`lambda`/`cloudrun`), preview (`player`), dan ekosistem
media dipisah jadi paket sendiri-sendiri. Untuk pipeline kita cukup tiru pemisahan longgar:
`timeline/` (frame+sequence), `render/` (frame→ffmpeg, chunk), `audio/`, `captions/`.

Halaman `packages/core` LANGSUNG terbaca 133 baris tampilan tetapi isinya hanya README
(posisi produk agentik/interaktif/programatik, peringatan lisensi khusus) — daftar file
folder tidak tampil di ekstraksi. Daftar `core/src` a–l dan `renderer/src` a–n berasal dari
sesi SEBELUMNYA; percobaan membuka `core/src` sesi ini kena 429 (lihat §7).

## 2. `packages/core/src` — file inti satu persatu

| Path | Baris terbaca | Status | Fungsi | Konsep kunci |
|---|---|---|---|---|
| `interpolate.ts` | ±450 dari 1.000 | SEBELUMNYA sebagian | Petakan rentang input→output multi-segmen | easing 1 fungsi / array per segmen; `extrapolateLeft/Right`: extend/identity/clamp/wrap; `posterize`; output perceptual-scale; parser string CSS (bagian besar file, tak relevan) |
| `easing.ts` | 168 penuh | SEBELUMNYA | Katalog kurva `t→t` | step0/1, linear, quad, cubic, poly, sin, circle, exp, elastic, back, bounce, bezier, spring-sebagai-easing; pembungkus in/out/inOut; clamp anti-NaN untuk kurva [0,1] |
| `spring/index.ts` + `spring/spring-utils.ts` | folder terbaca penuh | SEBELUMNYA | Gerak pegas teredam dari frame | damping=10, mass=1, stiffness=100, overshootClamping; fisika analitik zeta/omega; cache hasil + checkpoint integer tiap 64 frame; langkah maks 64ms; damping≤0 ditolak |
| `spring/measure-spring.ts` | 107 penuh | LANGSUNG | Hitung frame sampai spring settle | threshold default 0,005; harus bertahan di bawah threshold 20 frame berturut (anti overshoot sesaat); cache per config; threshold 0=Infinity, 1=0 |
| `series/index.tsx` | 317 penuh | SEBELUMNYA | Adegan berurutan akumulatif | `Series.Sequence durationInFrames offset?`; offset negatif = overlap transisi; durasi terakhir boleh Infinity; validasi keras; loop dilarang di sini |
| `Sequence.tsx` | 1.285 baris tampilan, ekor belum tampil | LANGSUNG sebagian | Jendela waktu anak di timeline | Props: from, durationInFrames, trimBefore, playbackRate (angka atau fungsi/kurva), loop+loopBehavior, freeze, premountFor/postmountFor, crop, hidden, name, showInTimeline; `frameMapping` lazy-clock dua arah (toLocal/toComposition) agar seek hanya butuh prefix; `cumulatedNegativeFrom` = pre-roll media sebelum frame terlihat pertama; validasi keras semua prop; registrasi sequence untuk timeline Studio |
| `AbsoluteFill.tsx` | 187 penuh | LANGSUNG | Layer full-canvas bertiming | Kini pembungkus: Freeze (pre/postmount) → Sequence layout=none → AbsoluteFillElement (div-nya di file terpisah); mewarisi semua props timing Sequence; di luar komposisi render elemen polos; skema interaktivitas Studio |
| `use-current-frame.ts` | 47 penuh | LANGSUNG | Frame lokal saat ini | 0-indexed; utama lewat `frameMapping.toLocal(frame)`, fallback `(frame-offset)*playbackRate`; varian optional-subscription; error jelas bila di luar Composition/Player |
| `delay-render.ts` | 331 penuh | LANGSUNG | Gerbang kesiapan aset per frame | handle berlabel + callstack token di pesan timeout; timeout efektif = pilihan −2 dtk (agar cleanup sebelum browser membunuh); suspensi timeout bisa dijeda/dilanjut; scope bisa di-dispose; `renderReady` hanya bila nol handle DAN tak ada error cancel; retries dihitung dari attempt |
| `static-file.ts` | 161 penuh | LANGSUNG | Aset folder `public/` jadi URL | validasi menolak null/undefined, URL remote, path relatif, path absolut OS, prefix `public/`, prefix static-base ganda; peringatan sekali bila path sudah ter-encode; encodeURIComponent per segmen; lookup aset virtual blob bila terdaftar |
| `random.ts` | 46 penuh | LANGSUNG | RNG deterministik dari seed | seed string di-hash 32-bit / number diskala 1e10, lalu satu langkah mulberry32; seed sama = nilai sama di tab/mesin mana pun; `random(null)` = Math.random sejati (opt-out sadar); argumen kedua ditolak |
| `buffering.tsx` | 196 penuh | LANGSUNG sesi ini | Keadaan buffering Player | `addBlock()` mengembalikan `unblock()`; saat rendering jadi no-op; event waiting/resume hanya pada transisi false→true / true→false (bukan tiap block); diagnostik handle + posisi frame/komposisi |

### Pelajaran core untuk pipeline deterministik kita

1. **Kontrak frame murni adalah fondasi.** Satu sumber kebenaran: nomor frame integer.
   `seekFrame(f)` primer, `t=f/fps` turunan. State scene = fungsi murni (frame, props).
   Tanpa timer, tanpa `Math.random`, tanpa akumulasi antar-frame. Inilah yang membuat
   render bisa paralel, out-of-order, di-chunk, dan diulang identik — syarat mutlak CPU
   headless kita yang lambat.
2. **Frame lokal per shot.** Sequence/Series: shot menerima frame mulai 0 (atau trimBefore),
   jadwal absolut dihitung akumulatif dari durasi+offset. Persis kebutuhan horor chibi
   (shot desa→ladang→jump scare) dan meme kucing (lokasi/prop berganti per shot, label
   kuning per shot). Tambahkan `freeze` untuk beat tahan, `playbackRate` untuk slow-mo
   jump scare, `premountFor` = preload tekstur/model shot berikutnya sebelum tampil
   (anti pop-in, krusial di CPU lambat).
3. **Satu bahasa gerak: interp + easing + spring.** `interp(frame, [f0,f1,...], [v0,v1,...],
   {easing, extrapolate})` untuk kamera, opacity label, skala kepala, intensitas scare.
   Default film: clamp dua sisi (default Remotion `extend` adalah jebakan opacity >1);
   wrap untuk loop air/tekstur; posterize untuk gerak patah disengaja. Spring analitik
   (bukan Euler) + cache/checkpoint adalah obat "kaku": label meme damping rendah
   (overshoot lucu), angguk chibi stiffness sedang, kamera horor jangan spring kecuali
   recoil. `measureSpring` memberi tahu kapan gerak selesai untuk penjadwalan.
   Tulis sendiri ±40–80 baris; jangan salin parser CSS interpolate.
4. **RNG sebagai hash, bukan stream.** `random(seed)` bukan urutan: nilai murni dari seed.
   Seed tanpa frame = layout stabil (posisi partikel/bintang); seed + frame = jitter
   per-frame (flicker lampu, grain horor). Pola seed `shot-objek-index[-frame]`.
5. **Gerbang kesiapan berlabel.** Frame tidak difoto sebelum font/tekstur/model siap;
   tiap penundaan punya label + timeout + jalur cancel, dan hang bisa dilacak dari label.
   Di kita: daftar `pendingAssets` per frame, timeout keras, error menyebut asetnya.
   Buffering mengajarkan pemisahan mode: saat render final gerbang ini wajib; saat
   preview boleh pause/resume — dan event hanya pada transisi keadaan.
6. **Aset lewat satu pintu tervalidasi.** staticFile menolak path salah bentuk dengan
   pesan jelas dan meng-encode nama file. Tiru: resolver aset tunggal yang memvalidasi
   path relatif terhadap folder aset proyek, gagal keras bila file tak ada — bukan
   render diam-diam dengan tekstur hilang.
7. **Layer full-canvas eksplisit.** AbsoluteFill = tumpukan layer urutan gambar.
   Di Three.js padanannya: urutan pass/renderOrder latar→scene→label→grain/vignette
   yang dinyatakan eksplisit per shot, bukan efek samping urutan kode.

## 3. `packages/renderer/src` — garis besar

Empat dari lima file prioritas terbaca langsung sesi ini sesudah 429 terangkat;
`render-frames.ts` masih SNIPPET. Daftar nama `renderer/src` a–n dari sesi SEBELUMNYA.

| Path | Status | Fungsi garis besar |
|---|---|---|
| `render-media.ts` | LANGSUNG sebagian (435 dari 1.343 baris tampilan: impor+tipe opsi) | Orkestrasi penuh: bundle/serveUrl → pilih komposisi → render frame → encode ffmpeg → mux audio. Opsi codec (default h264), pixelFormat (default yuv420p), crf, concurrency, frameRange, onProgress {renderedFrames, encodedFrames, stitchStage}, ffmpegOverride |
| `render-frames.ts` | SNIPPET | Render deretan gambar (headless browser, screenshot per frame) + kumpulkan info aset audio untuk mixing; concurrency default separuh thread CPU, maks 8; `forSeamlessAacConcatenation` memangkas audio ke batas frame AAC |
| `stitch-frames-to-video.ts` | LANGSUNG sebagian (383 dari 774 baris tampilan) | Encode folder gambar + info audio jadi video via ffmpeg; parallel encoding: proses stitcher bisa mulai sebelum semua frame selesai (frame di-stream ke stdin ffmpeg) |
| `chunk.ts` | LANGSUNG penuh 7 baris | BUKAN chunk render: util generik memecah array jadi kelompok ukuran n. Koreksi dari dugaan nama file |
| `combine-chunks.ts` | LANGSUNG penuh 307 baris | Gabung chunk video+audio render terdistribusi: concat seamless bila codec/framesPerChunk memungkinkan, audio+video digabung paralel lalu mux; progres gabungan 3 tahap; temp filelist dibersihkan di finally; sampleRate default 48000 |
| pendukung (nama) | SEBELUMNYA | `seek-to-frame.ts` (SNIPPET: tunggu ready → setFrame → tunggu ready → fonts.ready → foto), `ensure-frames-in-order.ts`, `next-frame-to-render.ts`, `get-concurrency.ts`, `cycle-browser-tabs.ts`, `prespawn-ffmpeg.ts`, `finalize-fast-start.ts`, `create/combine/merge-audio*.ts`, `aac-priming.ts`, `locks.ts`, `memory/` |

Pelajaran renderer:

1. **Dua jalur encode**: stream frame ke ffmpeg sambil render (cepat, hemat disk) vs
   simpan gambar lalu stitch (bisa inspeksi/post-proses frame, resume mudah). Untuk kita:
   jalur gambar+stitch lebih aman untuk audit frame grid sebelum encode final.
2. **Concurrency dari CPU, dibatasi.** Default separuh thread, cap 8; tab browser di-cycle
   melawan kebocoran memori. Di VM 4 core kita: 2 worker realistis, ukur dengan benchmark,
   jangan angka ajaib.
3. **Urutan frame dijamin eksplisit** walau selesai tak berurutan; nama file padded index.
4. **Chunk = unit resume.** Chunk gagal cukup diulang chunk itu; syaratnya determinisme §2.
   Catatan koreksi: `chunk.ts` sendiri hanya util array generik — logika chunk render ada
   di pemanggil/`combine-chunks.ts`, jangan menebak isi dari nama file.
   Perhatian AAC: potong audio di batas frame AAC agar concat chunk mulus — relevan bila
   kita chunk film bernarator; ingat preferensi pengguna tanpa trek sunyi untuk ekspornya.
5. **Faststart langkah final**, sejalan format kompatibel pengguna (960×540, H.264 Main,
   tanpa B-frame, faststart). Codec/pixelFormat divalidasi kombinasinya sebelum render,
   bukan gagal di tengah encode.
6. **Progres terstruktur** (rendered vs encoded vs stitch) untuk laporan progres visual
   ke pengguna saat render panjang, bukan persen tunggal yang menipu.

## 4. `packages/player` — garis besar (daftar src LANGSUNG 44 entri; isi SNIPPET)

Daftar `player/src` terbaca penuh: `Player.tsx`, `PlayerUI/Controls/SeekBar/TimeLabel`,
`Thumbnail.tsx`, `calculate-next-frame.ts`, `calculate-scale.ts`, `use-playback.ts`,
`player-methods.ts`/`use-player-methods.ts`, `event-emitter.ts`, `use-buffer-state-emitter.ts`,
`BufferingIndicator.tsx`, `error-boundary.tsx`, `validate.ts`, `volume-persistence.ts`,
`browser-mediasession.ts`, `set-global-time-anchor.ts`, `license-blacklist.tsx` dll.
Isi file-file itu belum dibaca (429 saat membuka `calculate-next-frame.ts`).

`<Player component durationInFrames fps compositionWidth/Height inputProps controls>`:
memutar komposisi yang sama di browser tanpa file video, jam frame virtual, tanpa
`<Composition>` (metadata lewat props). `PlayerRef`: play/pause/toggle/seekTo(frame)/
getCurrentFrame/isPlaying/mute/volume/fullscreen/getScale. Event: play, pause, ended,
seeked, frameupdate (tiap frame), timeupdate (throttle ≥250ms), ratechange,
volumechange, waiting/resume (buffering, nyambung `buffering.tsx` LANGSUNG di §2).
Ada `<Thumbnail frameToDisplay>` untuk still satu frame. Client-only (bukan SSR).

Pelajaran: preview dan render final memakai fungsi frame yang sama persis — yang dilihat
di preview = yang di-render. Untuk kita: halaman preview `seekFrame(f)` + scrubber +
tombol still per frame untuk audit, sebelum render penuh CPU yang mahal. Pisahkan event
frameupdate (sinkron UI) dari timeupdate ter-throttle (label waktu) agar UI tak banjir.

## 5. `packages/cli` — garis besar (SNIPPET)

Perintah inti: `studio` (preview interaktif), `render` (video/audio, `--frames` rentang,
`--concurrency`, codec/crf), `still` (satu frame, `--frame`), `compositions` (daftar id),
`bundle` (bundle sekali, render berkali-kali), `benchmark` (uji concurrency×runs),
plus `add`/`upgrade` (samakan versi semua paket), `ffmpeg`/`ffprobe`/`gpu`, `skills`.
File per perintah di `cli/src` (`render.tsx`, `still.ts`, `compositions.tsx`,
`benchmark.ts`, `studio.ts`, `render-flows/`) — nama dari SNIPPET, isi belum dibaca.
Konfigurasi proyek di `remotion.config.ts`; flag tak dikenal kini diperingatkan/ditolak.

Pelajaran: CLI tipis di atas API renderer yang sama; `still` dan `compositions` sebagai
perintah kelas satu untuk audit cepat; `benchmark` untuk memilih concurrency dari data,
bukan tebakan; validasi flag keras agar typo tidak diam-diam mengubah hasil render.
Padanan kita: satu CLI render dengan subcommand still/frames/render/benchmark + config
proyek tunggal (fps, ukuran, codec kompatibel pengguna sebagai default).

## 6. `packages/media-utils` — ada (daftar src + index LANGSUNG; isi SNIPPET)

Daftar `media-utils/src` terbaca penuh 24 entri (folder `audio-buffer/`, `fft/`, `test/`
+ 21 file) dan `index.ts` 27 baris penuh: ekspor persis audioBufferToDataUrl,
createSmoothSvgPath, getAudioData, getAudioDuration(InSeconds), getImageDimensions,
getVideoMetadata, getWaveformPortion, useAudioData, useWindowedAudioData, visualizeAudio,
visualizeAudioWaveform. File pendukung terlihat dari nama: `get-partial-audio-data.ts`,
`get-wave-form-samples.ts`, `normalize-data.ts`, `p-limit.ts`, `fetch-with-cors-catch.ts`,
`media-tag-error-handling.ts`, `validate-channel.ts`.

Ada di daftar packages LANGSUNG. API: `getAudioData()` (decode audio: channelWaveforms
Float32Array, sampleRate default 48000 tetap — bukan default perangkat, demi determinisme
antar-mesin — durationInSeconds, numberOfChannels), hook `useAudioData()` /
`useWindowedAudioData()` (jendela untuk file panjang), `visualizeAudio()` (spektrum
frekuensi per frame, numberOfSamples pangkat dua, optimizeFor speed/accuracy, smoothing),
`visualizeAudioWaveform()`, `getWaveformPortion()` (amplitudo 0–1 per bar),
`audioBufferToDataUrl()`, `getImageDimensions()`, dan yang mulai deprecated
`getVideoMetadata()`/`getAudioDurationInSeconds()` (pengganti berbasis Mediabunny).
Lisensi paket ini disebut MIT di dokumentasi (beda dari core) — belum verifikasi file
lisensinya langsung, jangan kutip sebagai kepastian hukum.

Pelajaran: visual bereaksi audio harus fungsi murni (audioData, frame, fps) dengan
sampleRate dipatok tetap; data audio dimuat sekali lewat gerbang delayRender, bukan
decode ulang per frame; untuk file panjang pakai jendela waktu, bukan seluruh waveform
di memori. Relevan untuk motion typography/musik dan beat label meme; untuk horor,
amplitudo narator per frame bisa menggerakkan flicker/getar kamera secara deterministik.
Metadata durasi audio untuk menentukan durasi komposisi dihitung sebelum render
(calculateMetadata), bukan ditebak.

## 7. Cakupan jujur + 429

### Antrean prioritas terpetakan dan statusnya

| Kelompok | Total terpetakan | Langsung GitHub (sesi ini + sebelumnya) | Snippet/outline saja | Belum tersentuh |
|---|---|---|---|---|
| Entri `packages/` | 100 terlihat (total >100, ekor t–z tak tampil) | 100 nama terpetakan | — | ekor t–z |
| Paket prioritas | 5 (core, renderer, player, cli, media-utils) | 5/5 ada di daftar; folder core README, player/src 44 entri, media-utils/src 24 entri + index terbaca | cli garis besar | daftar+isi `cli/src`, isi file player |
| File core prioritas | 13 (tabel §2) | 13/13 langsung: 11 penuh, interpolate ±450/1.000 + Sequence 1.285 baris tampilan (ekor belum) sebagian | — | ekor interpolate & Sequence |
| File renderer prioritas | 5 (render-media, render-frames, stitch, chunk, combine-chunks) | 4/5 langsung: chunk 7 + combine-chunks 307 penuh; render-media 435/1.343 + stitch 383/774 tampilan sebagian | render-frames garis besar | isi render-frames + ekor render-media/stitch |
| Daftar folder src | core/src, renderer/src, player/src, cli/src, media-utils/src | core/src a–l + renderer/src a–n (sebelumnya), player/src + media-utils/src penuh (sesi ini) | nama file cli dari snippet | core/src m–z, renderer/src o–z, cli/src |

Ringkas: **topik prioritas tercakup 18/18** (13 core + 5 renderer) pada level konsep;
**verifikasi file langsung 17/18** (13 penuh, 4 sebagian), 1 masih snippet
(`render-frames.ts`). Itu angka jujurnya, bukan "sudah bedah semua file".

### Kejadian 429

`browser.open` kena **429 rate-limit layanan browser** (upstream, bukan bukti GitHub
memblokir) pada: `packages/core/src`, `core/src/interpolate.ts`, `core/src/random.ts`,
`core/src/AbsoluteFill.tsx` — 4 kegagalan, masing-masing sesudah 3 percobaan internal alat.
Sesuai aturan: dicatat, tidak diulang paksa, lanjut lewat `browser.search` (tetap jalan).
Percobaan lagi di akhir (`Sequence.tsx`) **berhasil** — 429 terangkat, sehingga file core
kecil + renderer + daftar player/media-utils sempat dibaca langsung sesudahnya. 429
kambuh lagi saat membuka `player/src/calculate-next-frame.ts`; berhenti di situ.

### Sisa antrean (urutan nilai)

1. `TimelineContext.tsx` + `playback-rate.ts` langsung (frameMapping & mekanisme
   setFrame→commit→continueRender adalah jantung determinisme); ekor `Sequence.tsx`.
2. Ekor `interpolate.ts` (±550 baris: badan numerik + validasi).
3. `renderer/src/render-frames.ts` + `seek-to-frame.ts` langsung; ekor
   `render-media.ts`/`stitch-frames-to-video.ts`.
4. Isi `player/src/Player.tsx` + `calculate-next-frame.ts` + `use-playback.ts`;
   daftar+isi `cli/src`; isi `media-utils/src/get-audio-data.ts` + `visualize-audio.ts`.
6. Ekor daftar `packages/` t–z (studio, transitions, three, web-renderer, zod-types dll.
   diduga ada di sana — belum terpetakan, jangan diklaim).

## 8. Temuan terpenting (untuk pipeline kita)

1. Determinisme bukan fitur, tapi kontrak arsitektur: frame integer murni + RNG hash-seed
   + gerbang aset berlabel = render bisa di-chunk, paralel, resume, dan diaudit per frame.
2. Timing model tunggal (from/trimBefore/duration/playbackRate/loop/freeze/premount)
   dipakai semua komponen — satu rumus frame lokal untuk semua shot/layer/media.
3. Spring analitik dengan cache/checkpoint + measureSpring: gerak hidup yang tetap
   seek-able acak tanpa simulasi dari awal — obat kaku yang tidak merusak determinisme.
4. Renderer memisahkan render frame, encode, dan mux audio, dengan dua jalur
   (stream vs stitch), concurrency terukur, dan chunk sebagai unit kegagalan.
5. Preview (Player) dan render memakai fungsi frame yang sama; still per frame adalah
   alat audit kelas satu sebelum render mahal.
6. Lisensi tetap jebakan utama (detail di `remotion.md`): konsep boleh dicuri dan ditulis
   ulang, kode tidak boleh disalin untuk derivatif yang dijual/dilisensikan, dan skala
   perusahaan >3 karyawan wajib lisensi berbayar.

## 9. Pembaruan antrean (sesi lanjutan 2026-12-21 12:15 WIB)

Metode sama: `browser.open`/`browser.search` saja, tanpa instal/clone/script/WASM.
Ekstraksi GitHub memotong file besar di ±1.285–1.343 baris tampilan walau nomor baris
sumber mencapai 1.000; itu dicatat per file, bukan diklaim penuh.

| Antrean | Status sesi ini | Temuan kunci |
|---|---|---|
| `core/src/TimelineContext.tsx` | LANGSUNG penuh, 208 baris sumber | Empat konteks: Timeline (frame per komposisi `Record<string,number>`, isPlaying, isInsideFreeze, registry tag audio/video), PlaybackRate, AbsoluteTime, SetTimeline (seek hanya Studio; null saat render/thumbnail). Jantung determinisme terkonfirmasi langsung: `window.remotion_setFrame(f, composition, attempt)` membuka `delayRender("Setting the current frame to f")`, set state React, lalu `continueRender` hanya di callback `requestAnimationFrame` sesudah commit; bila frame sama, langsung continue tanpa clone. Playing/buffering disimpan di runtime-value-store di luar React state agar baca sinkron tanpa re-render; setter hanya publish bila nilai berubah. |
| `core/src/playback-rate.ts` | LANGSUNG penuh, 505 baris sumber | `PlaybackRate = number \| (frame)=>number`. Kurva fungsi diintegralkan jadi prefix-sum lazy yang di-cache per identitas callback (WeakMap; dua closure se-sumber bisa beda tangkapan), penjumlahan Kahan anti-drift, validasi rate positif-finite per frame, snap toleransi epsilon di batas loop. `getPlaybackState` membedakan position kontinu vs sourceFrame ter-wrap dan behavior repeat/extend; `getPlaybackSegments` memecah rentang jadi segmen afin per perubahan rate/reset loop; `createFrameMapping` memberi toLocal/toComposition/ranges dua arah, fast-path null untuk rate konstan tanpa parent/loop (satu perkalian di useCurrentFrame). Pelajaran: speed-ramp yang seek-able = integral prefix + inversi biner, bukan akumulasi langkah. |
| Ekor `core/src/Sequence.tsx` | LANGSUNG 1.285 baris tampilan (sumber s.d. baris 1.000); ekstraksi berhenti di tengah objek registrasi, export wrapper akhir TIDAK tampil | Bagian tengah-ekor terbaca: `getLoopWindow` menyelesaikan pass loop dari props timing saja tanpa mount tree berikutnya; validasi keras layout/crop/duration/from/trimBefore/loop/freeze; contextValue memoized berisi frameMapping, cumulatedNegativeFrom (pre-roll efektif, positif anak membatalkan negatif induk), premount/postmount; registrasi TSequence untuk timeline Studio (type sequence/image/video/audio, playbackRateCurve, frozenMediaFrame, autoDuration untuk Series/TransitionSeries, kontrol/effects). Sisa tak terbaca hanya ekor registrasi+render wrapper. |
| Ekor `core/src/interpolate.ts` | LANGSUNG 1.325 baris tampilan; inti numerik penuh, berhenti di awal `interpolateFontWeight`, validasi/export akhir TIDAK tampil | Badan numerik terkonfirmasi: extrapolate identity/clamp/wrap/extend per sisi, wrap sebelum pilih segmen agar seluruh rentang keyframe berulang, posterize = floor ke kelipatan, perceptual-scale = interpolasi di ruang signed-area (sign·x²), easing array per segmen, easing `remotionShouldExtendRight` (spring) memaksa extend kanan dan kontribusi segmen sebelumnya ditambahkan agar overshoot tak terpotong di keyframe. Parser string CSS (scale/translate/rotate/transform-origin/axis-rotation) mendominasi file — tak perlu ditiru. |
| `renderer/src/render-frames.ts` + `seek-to-frame.ts` | KENA 429 sesi ini, belum langsung; SNIPPET dokumentasi diperbarui | renderFrames: gambar via headless browser + info mixing audio; onStart {frameCount, parallelEncoding, resolvedConcurrency}; onFrameUpdate(framesRendered, frame, timeToRenderMs); imageSequencePattern `[frame]`/`[ext]` default `element-[frame].[ext]`; concurrency default separuh thread cap 8. seek-to-frame tetap SNIPPET sesi lalu (ready→setFrame→ready→fonts.ready→foto), kini pasangan browser-nya (TimelineContext) sudah LANGSUNG. |
| Ekor `renderer/src/render-media.ts` | LANGSUNG 1.343 baris tampilan; orkestrasi inti terbaca, wrapper akhir terpotong ekstraksi | Validasi semua kombinasi codec/pixelFormat/preset/ProRes/bitrate/gop sebelum render; parallelEncoding = prespawn ffmpeg, frame di-stream berurutan via ensureFramesInOrder (waitForRightTime/setFrameToStitch), raw shared-memory frame dengan retirement race; progres gabungan berbobot render 70/encode 30, encoded = 0,8·encoded+0,2·muxed; ETA dari rata-rata 150 timing frame terakhir; slowestFrames top-10; cancel membatalkan pre-stitcher+render sekaligus; sesudah frame selesai baru stitch/mux, telemetri lisensi hanya bila licenseKey ada. |
| Ekor `renderer/src/stitch-frames-to-video.ts` | LANGSUNG penuh, 741 baris sumber | Audio dibuat dulu (createAudio, trim offset, seamless AAC), lalu satu perintah ffmpeg: input image2 `-start_number firstFrameIndex` atau pre-encoded, audio `-c:a copy` dengan AAC priming args atau `-an`, `-map_metadata -1`, metadata sendiri; faststart dikerjakan di file intermediate terpisah dari path publik (anti lock Windows) lalu finalize; progres diparse dari stderr, frame akhir tercatat dua kali = kirim `q` (bug hang ffmpeg); audio-only dan separateAudioTo adalah jalur cabang tersendiri; cleanup downloadMap di finally. |
| `player/src/Player.tsx` | LANGSUNG penuh, 662 baris sumber | Player adalah pemilik state frame/playing/buffering/playbackRate yang sama bentuknya dengan TimelineContextProvider, tapi seek selalu aktif dan `remotion_isPlayer=true`; metadata komposisi lewat props (menolak `<Composition>` dan defaultProps dengan error jelas); validasi keras semua prop; inFrame/outFrame, poster states, bufferStateDelay default 300ms, sampleRate default 48000, defaultPremount dari konstanta core; render = SetTimelineContext + SharedPlayerContexts + PlayerUI di dalam PlaybackRange/DefaultPremount provider. |
| `player/src/calculate-next-frame.ts` | KENA 429 sesi ini; kontraknya terbaca LANGSUNG dari pemanggil di use-playback | Signature terverifikasi dari dua call-site: masuk {elapsedFrames, currentFrame, playbackSpeed, actualFirstFrame, actualLastFrame, previousElapsedFrames, shouldLoop}, keluar {nextFrame, framesToAdvance, hasEnded}. Badan file belum dibaca. |
| `player/src/use-playback.ts` | LANGSUNG penuh, 705 baris sumber | Jam playback: PlaybackClock (startedTime, elapsedFramesAtLastAdvance, frame, seekRevision) dipertahankan lintas re-run effect agar fraksi frame tak hilang; elapsed dari performance.now/rAF timestamp dengan toleransi kadens 0,25ms dan cap interval refresh 50ms; buffering dan resume AudioContext dikeluarkan dari jam (startedTime digeser); tab background memakai setTimeout; anchor audio global hanya di-re-anchor pada batas (play/pause/seek/jump/rate/mute), bukan tiap commit; ended = stop+pause+dispatchEnded, frame akhir ditahan persis; frameupdate tiap frame, timeupdate ter-throttle 250ms. |
| `cli/src` listing + isi | Listing LANGSUNG penuh 82 entri (9 folder: browser, chalk, config, elements, hyperlinks, render-flows, render-queue, test, whisper; 73 file); `index.ts` LANGSUNG penuh 303 baris | Dispatcher satu pintu: parseCommandFlags → validasi versi semua paket sebelum perintah (kecuali versions) → initializeCli → switch perintah bundle/compositions/studio(+preview)/lambda/cloudrun/render/still/whisper/ffmpeg/ffprobe/gpu/upgrade/add/skills/canvas-capture/open-timeline/versions/browser/elements/benchmark; perintah tak dikenal = error+help+exit 1; Ctrl-C, cleanup, error symbolication lock dikelola terpusat; CliInternals mengekspor util untuk studio-server. Isi file perintah satu-satu (render.tsx, still.ts, benchmark.ts, studio.ts) belum dibaca. |
| `media-utils/src/get-audio-data.ts` | KENA 429 sesi ini; SNIPPET dokumentasi diperbarui | Decode via AudioContext sampleRate default 48000 tetap (sebelum v4.0.121 default perangkat = nondeterministik antar-mesin); hasil {channelWaveforms, sampleRate, durationInSeconds, numberOfChannels, resultId, isRemote}; cache per src+sampleRate (file berubah pun cache lama dipakai); file tanpa trek audio melempar error; remote butuh CORS. |
| `media-utils/src/visualize-audio.ts` | LANGSUNG penuh, 99 baris sumber | Tipis di atas fft/get-visualization: hanya channel 0, sampleSize = numberOfSamples×2, normalisasi getMaxPossibleMagnitude; smoothing default true = rata-rata frame −1/0/+1; optimizeFor default accuracy (speed di v5); cache per resultId+frame+fps+numberOfSamples — kunci tanpa pemisah dan tanpa optimizeFor/dataOffset, jadi dua panggilan beda offset bisa berbagi hasil (catatan audit, bukan ditiru). |
| Ekor daftar `packages/` t–z | Listing LANGSUNG lagi tetap terpotong 100 entri (.cargo s.d. studio-protocol); t–z hanya SNIPPET | Dari snippet dokumentasi/API: studio, studio-protocol (sudah terlihat), tailwind(+v4), three, transitions, vercel, video-matting, webcodecs (deprecated), whisper-web, zod-types, timeline-utils, canvas. Nama-nama ini SNIPPET, bukan listing terverifikasi; total entri packages tetap tidak diklaim. |

### Cakupan jujur sesudah pembaruan

- Antrean sesi ini 14 baris: **10 baris LANGSUNG** (TimelineContext, playback-rate,
  Player, use-playback, cli listing+index, visualize-audio, stitch penuh; Sequence,
  interpolate, render-media sebagian besar dengan ekor wrapper terpotong ekstraksi),
  **4 file kena 429** (render-frames, seek-to-frame, calculate-next-frame, get-audio-data)
  yang statusnya naik hanya di level SNIPPET/kontrak pemanggil, dan ekor packages t–z
  tetap SNIPPET karena listing GitHub terpotong 100 entri.
- 429 terjadi 4 kali pada browser.open (masing-masing sesudah 3 percobaan internal alat)
  di awal sesi lanjutan; sesudah jeda + search, browser.open pulih untuk file lain.
  Empat file yang kena 429 tidak dicoba ulang dalam sesi ini, jadi belum boleh
  diklaim terbaca langsung.
- Gabungan dengan sesi sebelumnya: file core prioritas kini 15 topik (13 lama +
  TimelineContext + playback-rate) semuanya langsung pada level konsep, 13 penuh,
  Sequence+interpolate ekor wrapper belum tampil; renderer 5 prioritas: stitch penuh,
  chunk+combine-chunks penuh, render-media inti langsung, render-frames masih snippet.

### Sisa antrean persis (urutan nilai)

1. `renderer/src/render-frames.ts` + `seek-to-frame.ts` langsung (429 sesi ini).
2. `player/src/calculate-next-frame.ts` badan file langsung (kontrak sudah terverifikasi
   dari use-playback); `media-utils/src/get-audio-data.ts` langsung.
3. Ekor wrapper yang terpotong ekstraksi: `Sequence.tsx`, `interpolate.ts`
   (validasi+export), `render-media.ts` — nilai rendah, konsepnya sudah terbaca.
4. Isi file perintah cli satu-satu: `render.tsx`, `still.ts`, `benchmark.ts`,
   `studio.ts`, `parse-command-flags.ts`; daftar folder `render-flows/`.
5. Ekor daftar `packages/` t–z terverifikasi listing (butuh cara melewati batas
   100 entri halaman), lalu `transitions`/`three` bila relevan untuk pipeline kita.

## 10. Ronde 2 (2026-12-21 12:31 WIB) — Raw GitHub + `line_start`

Metode ronde ini: `browser.open` ke Raw GitHub (`raw.githubusercontent.com/remotion-dev/remotion/main/...`)
+ `browser.search` saja; tanpa instal/clone/script repo/WASM. Raw ter-render dengan baris
kosong di antara tiap baris sumber, jadi angka "baris tampilan" ≈ 2× baris sumber; file
panjang dilanjutkan dengan `line_start` pada page-id yang sama sampai ekor tampil.
429 layanan browser kambuh di tengah ronde (detail di akhir §10): sesuai aturan jeda +
file lain + search; request yang sudah kena 429 tidak diulang dalam ronde ini.

| Antrean | Status ronde 2 | Temuan kunci |
|---|---|---|
| `player/src/calculate-next-frame.ts` | LANGSUNG penuh, 112 baris tampilan (≈56 sumber) | Fungsi murni kecil: `framesToAdvance = (floor(elapsed)−floor(prevElapsed)) × sign(playbackSpeed)` — magnitudo kecepatan sudah dilipat pemanggil ke elapsed, di sini hanya arah; `hasEnded` hanya pada transisi dalam→luar rentang dan bukan loop; loop = modulo dua arah atas rentang inklusif `last−first+1` (maju/mundur, lompatan >1 rentang ikut ter-wrap); non-loop keluar rentang: maju mengembalikan `actualFirstFrame`, mundur `actualLastFrame` (pemanggil use-playback yang menahan frame akhir saat ended — jangan tiru mentah tanpa kontrak pemanggil itu); bila frame awal sudah di luar rentang, tidak loop dan tidak ended, langsung snap ke batas sesuai arah. |
| `renderer/src/seek-to-frame.ts` | LANGSUNG penuh, 442 baris tampilan (≈221 sumber) | `waitForReady`: race tiga janji — page disposed, browser closed-silent, dan `waitForFunction` token cancelled/ready (`remotion_cancelledError` diprioritaskan di atas `remotion_renderReady`); timeout tunggu = timeout render +3 dtk agar timeout `delayRender()` di dalam halaman meledak duluan dengan labelnya; saat timeout, label semua handle delayRender terbuka diambil dan dimasukkan ke pesan error; error cancel diambil stack-nya dan dijadikan `SymbolicateableError`. `seekToFrame`: tunggu ready awal → dalam satu task yang sama `remotion_setMediaEnabled(video,audio)` + `remotion_setFrame(frame,composition,attempt)` agar React commit sekali → tunggu ready lagi → `remotion_renderMediaSources.onFrameReady()` + `document.fonts.ready` hanya bila videoEnabled. Catatan audit: pesan timeout memakai `frame ? ... : 'initially'` sehingga frame 0 terbaca "initially". Pelajaran: protokol seek = ready→set→ready→fonts, dan kegagalan harus menyebut handle yang menggantung. |
| `media-utils/src/get-audio-data.ts` | LANGSUNG penuh, 142 baris tampilan (≈71 sumber) | Di balik `pLimit(3)`: maks 3 decode bersamaan. Cache modul per `JSON.stringify([src, sampleRate])`, sampleRate default 48000 tetap; `requestInit` TIDAK masuk kunci cache (src sama beda header/auth berbagi hasil — catatan audit); cek cache di dalam limit sehingga dua panggilan bersamaan sama persis bisa sama-sama decode sebelum cache terisi. Browser-only (error jelas bila tanpa document), fetch CORS-catch, non-2xx = error status, `decodeAudioData`, AudioContext selalu ditutup di `finally` dengan error cleanup ditelan agar tak menimpa hasil/error asli. Hasil: channelWaveforms = referensi `getChannelData` per kanal (bukan salinan), sampleRate/duration/numberOfChannels dari AudioBuffer, `resultId = String(Math.random())` (id cache visualisasi, satu-satunya nondeterminisme dan tidak menyentuh piksel), isRemote. |
| `renderer/src/render-frames.ts` | LANGSUNG 1.572 dari 1.797 baris tampilan (≈786/899 sumber); ekor wrapper publik 225 baris tampilan kena 429, belum terbaca | Inti `innerRenderFrames` + `internalRenderFramesRaw` terbaca penuh. Frame terpilih: `frames[]` tervalidasi ATAU rentang×everyNthFrame; frame ekstra depan/belakang untuk capture aset audio (seamless AAC: chunkLength+trimLeft/RightOffset dari `getExtraFramesToCapture`) dirender berurutan mengelilingi frame asli demi mengurangi flicker media tak-frame-perfect; rentang disjoint/muted mematikan renderFrameRange bersama. Pool tab = min(concurrency, jumlah frame), tab mulai di frame yang kemungkinan direndernya pertama (padding audio-only melewatkan kerja visual: videoEnabled hanya untuk frame asli, muted untuk frame ≥ durasi). Semua frame dipetakan jadi janji `renderFrameAndRetryTargetClose` (retry maks 1 per frame) yang berebut pool lewat `nextFrameToRenderState`; aset per frame dikumpulkan + indeks firstAssetBySrc/firstArtifactFrame; hasil aset diurutkan per frame di akhir. Penomoran file: countType from-zero untuk sequence/everyNth≠1 (ffmpeg butuh urutan rapat), actual-frames selain itu; pola default `element-[frame].[ext]` → `%0Nd`. Wrapper internal: validasi dimensi/fps/durasi/jpegQuality/scale sebelum apa pun; server+browser dibuka paralel; cancel = race yang menolak + stoppedSignal; tab di-cycle; crash browser diganti (`handleBrowserCrash`, hanya menutup browser bila milik sendiri — instance pinjaman hanya tab-nya ditutup); compositor `CloseAllVideos` sesudah selesai; download dir sengaja tidak dibersihkan karena dipakai stitch. |
| Ekor wrapper `core/src/Sequence.tsx` | LANGSUNG Raw baris tampilan 1.800–3.134/3.134 (ekor tuntas; file kini ±1.567 baris sumber, lebih besar dari bacaan §9) | Registrasi timeline tiga bentuk (media/sequence/track) dengan parent, frozenFrame, controls/effects, autoDuration/canInferDuration; registrasi hanya bila Studio atau registrationEnabled. Activity admission hanya Studio non-render: scene yang pernah dikunjungi tetap mount+terdaftar saat keluar viewport. Render: hidden tetap mendaftarkan metadata tapi anak null; freeze membungkus Freeze; loop context; layout none tanpa div, selain itu AbsoluteFillElement+crop clipPath; ref+layout none ditolak. Wrapper luar: premount/postmount hanya bila BUKAN rendering dan layout bukan none, default premount = `round(defaultPremountInSeconds×fps)`, disembunyikan via opacity dalam Freeze. Subscriber timing dipisah kecil (SequenceFrameCommit layout-effect) agar registrasi anak tak membaca frame basi; playbackRate angka dan loopBehavior wajib konstan antar-frame (speed-ramp harus callback); batas terlihat eksklusif dengan boundaryTolerance untuk jam fraksional/subframe beku; export `Sequence`/`SequenceWithoutFrom` via withInteractivitySchema, supportsEffects false. |
| Ekor wrapper `core/src/interpolate.ts` | LANGSUNG Raw 2.000–2.789/2.789 (ekor tuntas) | Di luar inti numerik §9: output boolean/string-non-numerik = interpolasi diskret (step di keyframe, identity ditolak untuk keduanya); tuple numerik diinterpolasi per sumbu dengan validasi dimensi seragam+finite; font-weight jalur sendiri; string CSS gagal parse tapi semua string → jatuh ke diskret, campuran angka+string tetap error. Validasi ekspor: inputRange strictly increasing + finite, panjang input=output, easing array tepat 1 per segmen, posterize positif finite, output/outputType dari daftar tertutup. `prepareNumericInterpolation` memvalidasi sekali di depan lalu mengembalikan fungsi input→angka tanpa validasi ulang — pola hot-path untuk interp per-frame berulang. |
| Ekor wrapper `renderer/src/render-media.ts` | LANGSUNG Raw 2.000–2.357/2.357 (ekor tuntas) | Wrapper publik murni pemetaan default eksplisit ke internal: null untuk opsi tak diisi (bukan undefined bocor), everyNthFrame 1, scale 1, muted/enforceAudioTrack/disallowParallelEncoding false, hardwareAcceleration 'disable', chromeMode 'headless-shell', sampleRate = opsi ?? composition.defaultSampleRate ?? 48000, props input+resolved diserialisasi terpisah dengan special-types, `quality` lama diperingatkan pindah ke jpegQuality, licenseKey/apiKey dinormalisasi dan di mode v5 tanpa licenseKey ada peringatan (termasuk opsi 'free-license'). Pelajaran: satu pintu default, internal menerima bentuk total tanpa optional. |
| `cli/src/render.tsx`/`still.ts`/`benchmark.ts`/`studio.ts` | KENA 429 ronde ini, isi belum langsung; kontraknya terbaca dari flow+flag di bawah | File perintah tipis di atas flow bersama (bukti: render-flows menerima semua opsi ter-resolve + compositionIdFromUi/outputLocationFromUI, jadi CLI dan Studio UI memakai flow yang sama). Benchmark dari SNIPPET dokumentasi: render berulang `--runs` default 3 × `--concurrencies` daftar koma × banyak komposisi, flag encode sama dengan render. Studio SNIPPET: alias preview, `--port/--no-open/--browser/--force-new/--props/--env-file`, tekan `s` untuk buka ulang. Still SNIPPET: `--frame` default 0, negatif dari akhir, format png default/jpeg/webp/pdf, scale 0<×≤16. |
| `cli/src/parse-command-flags.ts` | TIDAK ADA sebagai nama itu (search tak menemukan; request Raw-nya kena 429 jadi 404 pun belum terverifikasi langsung) — pengganti aslinya terbaca LANGSUNG: `parse-command-line.ts` penuh 48 baris tampilan + `parsed-cli.ts` penuh 899 + `command-flags.ts` penuh 653 | Arsitektur opsi satu sumber: tiap opsi didefinisikan sekali di renderer (`BrowserSafeApis.options`: cliFlag, getValue dengan sumber cli/config/default, setter Config, docLink), cli hanya mendaftarkan tipe+daftar boolean/string. Parse = minimist vendored, hasil di-cache singleton, boolean default `null` = tri-state belum-diisi vs false agar preseden flag>config>default bekerja. Flag terhapus (`--quality`, `--png`, `--experimental-rspack`) melempar error berisi perintah migrasi persis. `command-flags.ts`: allowlist flag per perintah bertipe (render/still/benchmark/studio/compositions/bundle/gpu/whisper/...), inilah dasar peringatan flag tak dikenal; benchmark = runs+concurrencies+sequence+videoFlags+sharedFlags, still = frame+output+sharedFlags, studio daftar terpanjang termasuk renderDefaultFlags. Shim kompatibilitas `isIgnoredFlagValue` untuk flag studio yang bocor ke render/still. parse-command-line sendiri hanya: tolak flag terhapus, validasi double-click-action, license key publik `rm_pub_` dari CLI diteruskan ke Config. |
| `cli/src/render-flows/` | Listing LANGSUNG via GitHub API contents: tepat 3 file; `render.ts` LANGSUNG penuh 1.729 baris tampilan, `still.ts` LANGSUNG penuh 947, `add-log-to-aggregate-progress.ts` (584 byte) belum dibuka, fungsinya terbaca dari pemanggil | Flow bersama CLI+Studio: state progres agregat satu objek (browser download, bundling, copying, downloads, rendering, stitching, artifacts, logs) yang sama untuk terminal dan UI. Urutan render: validasi concurrency terhadap mesin → ensure browser → buka browser → bundle/serveUrl (cache) → server → pilih komposisi+override dimensi/fps/durasi → resolusi codec/imageFormat/sampleRate lewat option getValue dengan masukan berlapis (flag, config, ekstensi nama output, UI, default komposisi) dan alasan sumbernya dicetak verbose → validasi dimensi genap vs codec → nama output+overwrite → cabang sequence (`internalRenderFrames`, tolak imageFormat none) vs video (`internalRenderMedia`) → laporan ukuran file, slowestFrames, perf. Tiap sumber daya (bundle, browser, server, folder temp) mendaftarkan cleanup callback berlabel saat dibuat. Still flow sejajar: format akhir dari konfigurasi/nama output/UI dengan sumbernya, progres 0/1 frame, sampleRate server dipatok 48000. |
| Listing `packages/` t–z | LANGSUNG terverifikasi via GitHub API contents (JSON satu baris; nama segmen t–z dibaca lewat find per segmen, total entri tidak dihitung/diklaim) | Sesudah `studio-protocol`: `studio-server`, `studio-shared`, `studio`, `svg-3d-engine`, `tailwind-v4`, `tailwind`, 21 `template-*` (audiogram, blank, code-hike, electron, element-library, helloworld, music-visualization, next-app-tailwind, overlay, prompt-to-motion-graphics, prompt-to-video, react-router, recorder, render-server, sdk-starter, skia, stargazer, still, three, tiktok, vercel), `test-utils`, `three`, `timeline-utils`, `transitions`, `tsconfig.settings.json`, `typescript-tools`, `vercel`, `video-matting`, `web-renderer`, `webcodecs`, `whisper-web`, `whisper-webgpu`, `zod-types-v3`, `zod-types`. Koreksi §9: `canvas` bukan folder packages (yang ada canvas-capture-extension di segmen a–s); whisper-web berbasis WASM = jangan dipakai untuk pengguna. |
| `transitions/src/index.ts` + `TransitionSeries.tsx` | LANGSUNG: index penuh 74 baris tampilan; TransitionSeries penuh 2.302 baris tampilan (4 potongan line_start) | Index hanya mengekspor timing (linear/spring), TransitionSeries, useTransitionProgress, makeHtmlInCanvasPresentation, dan sebagian presentasi baru (blurSlide, crossZoom, dreamyZoom, filmBurn, linearBlur, pushCut); presentasi klasik fade/slide/wipe/flip/clockWipe/iris/none lewat subpath masing-masing. Mekanika: anak di-flatten, hanya Sequence/Transition/Overlay (string non-spasi ditolak); transisi menggeser startFrame sequence berikutnya mundur sebesar durasinya (total = Σdurasi − Σtransisi; transisi pertama membuat start negatif lalu dinormalisasi jadi enter-animation yang menambah durasi); progress entering dihitung dari awal sequence, exiting dari akhir; presentasi default slide; kedua presentasi membungkus sequence yang sama bersarang dengan konteks progress entering/exiting; validasi keras: transisi/overlay tak boleh berdampingan sesama/seberang jenis, sequence tak boleh lebih pendek dari transisi tetangganya, overlay berpusat di cut point (setengah sebelum/setengah sesudah + offset integer) dan tak boleh melewati sequence tetangga/frame 0, motionBlur butuh sequence dua sisi dan tak boleh overlap. Presentasi canvas (HTML-in-canvas) berbagi satu output canvas: gambar prev/next disinkronkan per indeks+progress, yang aktif digambar terakhir; overlay di-portal ke kontainer akhir agar urutan DOM di atas tapi registrasi tetap urutan sumber. Sebagian besar file adalah skema interaktivitas Studio, bukan logika transisi. |
| `three/src/ThreeCanvas.tsx` | LANGSUNG penuh 593 baris tampilan | Relevan langsung untuk pipeline Three.js kita. Saat rendering `frameloop='never'`: R3F tidak jalan sendiri, ManualFrameRenderer memanggil `advance()` tepat sekali per frame Remotion sesudah commit, dan capture ditahan delayRender per frame (`Waiting for R3F to render frame N`) sampai draw selesai; hold terpisah untuk canvas belum created; `invalidate()` ditimpa jadi permintaan draw ter-coalesce (microtask, satu handle, tak menggambar ulang bila frame effect akan menggambar) untuk perubahan scene asinkron. Ukuran dipaksa width/height wajib lalu setSize dinonaktifkan (anti layout Studio scale); konteks Remotion dijembatani masuk renderer R3F; preserveDrawingBuffer dipaksa hanya client-side rendering; props timing Sequence diwarisi lewat Interactive.create. Pelajaran: jam 3D harus di-advance manual sinkron frame + gerbang kesiapan, bukan rAF bebas — persis pola seekFrame kita, dan invalidate-coalescing adalah cara aman menangani tekstur/model selesai dimuat di tengah frame. |

### Cakupan jujur ronde 2

- LANGSUNG penuh ronde ini: calculate-next-frame, seek-to-frame, get-audio-data,
  transitions/index, three/ThreeCanvas, cli parse-command-line + parsed-cli +
  command-flags, render-flows/render + still, listing render-flows (3 file),
  listing packages t–z (nama segmen, bukan total).
- LANGSUNG ekor tuntas: Sequence (1.800–3.134), interpolate (2.000–2.789),
  render-media (2.000–2.357), TransitionSeries (0–2.302 empat potongan).
- LANGSUNG sebagian: render-frames 1.572/1.797 baris tampilan; inti+internal tuntas,
  ekor wrapper publik 225 baris tampilan belum.
- KENA 429 dan tidak diulang ronde ini (aturan jeda+file lain dipatuhi; sesudah jeda
  ±3 menit + search, open pulih untuk file lain): ekor render-frames,
  cli/render.tsx, cli/still.ts, cli/benchmark.ts, cli/studio.ts,
  cli/parse-command-flags.ts (nama itu diduga memang tidak ada; arsitektur flag
  aslinya sudah terbaca langsung lewat tiga file pengganti di atas).
- Gabungan semua ronde: antrean §9 nomor 1–3 dan 5 tuntas pada level file langsung
  kecuali ekor wrapper render-frames; nomor 4 (isi perintah cli) tuntas di level
  flow+flag, file perintah tipisnya sendiri masih belum dibuka langsung.

### Sisa antrean persis

1. Ekor wrapper publik `renderer/src/render-frames.ts` (225 baris tampilan terakhir:
   pemetaan default opsi publik ke internal, pola sama dengan render-media).
2. Isi file perintah tipis `cli/src/render.tsx`, `still.ts`, `benchmark.ts`,
   `studio.ts` langsung (kontrak+flow+flag sudah terbaca; nilai tambah kecil).
3. `cli/src/render-flows/add-log-to-aggregate-progress.ts` (584 byte, fungsi sudah
   terbaca dari pemanggil).
4. Di luar antrean lama, belum dibedah dan hanya bila relevan: presentasi
   transitions satu-satu, `three/src/use-video-texture.ts`, paket t–z lain
   (web-renderer, timeline-utils, zod-types) — nama terverifikasi, isi belum.

## 11. Ronde 3 (2026-12-21 12:57 WIB) — tutup sisa §10

Metode sama: Raw GitHub + `line_start` dan `browser.search` saja; tanpa
instal/clone/script repo/WASM. Angka baris = baris tampilan Raw (≈2× sumber).
429 kambuh 3 kali (detail akhir §11); request yang kena 429 tidak diulang
dalam ronde ini, dilanjutkan file independen sesudah jeda/search.

| Antrean | Status ronde 3 | Temuan kunci |
|---|---|---|
| Ekor wrapper `renderer/src/render-frames.ts` | LANGSUNG 1.550–1.797/1.797 (ekor tuntas; file kini utuh) | Wrapper publik pola sama render-media: tolak tanpa composition, `frames`×`frameRange` dan `frames`×`everyNthFrame` saling eksklusif, `validateSelectedFrames`, jpegQuality hanya untuk imageFormat jpeg, logLevel verbose bila verbose/dumpBrowserLogs, peringatan `quality` lama (pesannya keliru menyebut renderStill — catatan audit). Default eksplisit ke internal: everyNthFrame 1, imageFormat jpeg, jpegQuality DEFAULT, scale 1, muted false, chromeMode headless-shell, preferredEffectBackend auto, sampleRate opsi ?? composition.defaultSampleRate ?? 48000, parallelEncodingEnabled false, forSeamlessAacConcatenation false, compositionStart 0, onFrame/remotionSharedMemory null, props input+resolved diserialisasi special-types terpisah, outputFramesInSequence hanya bila frameRange multi-rentang. |
| `cli/src/render.tsx` | LANGSUNG penuh 604 | Tipis persis dugaan §10: ambil licenseKey, findEntryPoint (allowDirectory, arg pertama boleh compositionId; tanpa entry = error+contoh perintah+exit 1), getCliOptions isStill false (frameRange/selectedFrames/imageSequence/props/env/ffmpegOverride), lalu ±50 opsi dibaca satu-satu lewat `BrowserSafeApis.options.*.getValue({commandLine})` (preseden flag>config>default dari §10), chromiumOptions dirakit Required, crf/gop di-null-kan untuk image sequence, crfIsFromConfigFile diteruskan, dan satu panggilan `renderVideoFlow` dengan compositionIdFromUi/outputLocationFromUI/uiCodec/uiImageFormat/cancelSignal null, onProgress no-op, cleanup dijembatani ke registerCleanupJob. Tidak ada logika render di file perintah. |
| `cli/src/still.ts` | LANGSUNG penuh 457 | Kembaran render.tsx yang lebih ramping: peringatan license-key still deprecated, findEntryPoint sama (pesan errornya menyalin teks render — catatan audit), getCliOptions isStill true memberi stillFrame, opsi subset still (tanpa codec/crf/concurrency), satu panggilan `renderStillFlow` dengan imageFormatFromUi/outputLocationFromUi/cancelSignal null. |
| `cli/src/benchmark.ts` | LANGSUNG penuh 1.347 (2 potongan) | Bukan flow bersama: benchmark merakit sendiri ensureBrowser→openBrowser→bundle (cache)→getCompositions (server sengaja undefined agar tak cache), id komposisi dari arg koma atau picker multi, lalu loop komposisi × concurrencies (daftar koma `--concurrencies`, default resolveConcurrency(concurrency)) × runs. runBenchmark: image sequence = internalRenderFrames outputDir null + onFrameBuffer no-op (frame dibuang, hanya dihitung), video = internalRenderMedia outputLocation null; waktu per run performance.now, laporan mean±σ populasi + min...max + jumlah runs, progres gabungan (run+progress)/totalRuns. Codec/crf/imageFormat/pixelFormat diresolusi per komposisi dengan alasan sumber; licenseKey null, repro false, separateAudioTo null. Pelajaran: benchmark yang jujur membuang output, memakai bundle/browser yang sama untuk semua run, dan melaporkan sebaran bukan satu angka. |
| `cli/src/studio.ts` | LANGSUNG penuh 935 (2 potongan) | Bukan sekadar buka server: findEntryPoint ketat (allowDirectory false, arg pertama bukan compositionId), peringatan skill proyek yang ter-shadow skill global Claude (dibaca dari .claude/skills, gagal baca tidak memblokir startup), port flag>config, inputProps/envVariables live: perubahan file diteruskan ke klien lewat live-events listener, StudioRuntimeConfig dirakit dari opsi+config (termasuk salinan configFileStudioSettings untuk UI), watcher config file: reload diklasifikasi (classifyConfigFileChange+fingerprint), hasil/error dikirim ke klien dengan renderDefaults+runtimeConfig baru tanpa restart bila bisa, lalu satu panggilan `StudioServerInternals.startStudio` (previewEntry, render queue add/cancel/remove dengan fixedConfig, gitSource, getRenderDefaults 'both', getter audio/editor/agent). Bila hasil 'restarted', proses di-restart dengan argumen yang sama + port hasil. |
| `cli/src/render-flows/add-log-to-aggregate-progress.ts` | LANGSUNG penuh 47 | Persis dugaan pemanggil: push {logLevel, previewString, tag} hanya bila level log lolos filter isEqualOrBelowLogLevel, lalu shift sampai tersisa maks 3 log terakhir. Ring buffer kecil untuk UI/terminal. |
| `transitions/src/presentations/` listing | LANGSUNG via GitHub API: 23 file = 21 presentasi + 2 helper | Presentasi: blur-slide, book-flip, clock-wipe, cross-zoom, crosswarp, cube, dissolve, dreamy-zoom, fade, film-burn, flip, iris, linear-blur, none, push-cut, ripple, slide, swap, wipe, zoom-blur, zoom-in-out. Helper: three-dimensional-scene.ts, upload-element-image.ts. |
| Presentasi klasik CSS+canvas: fade, flip, clock-wipe, iris, none (+cube, push-cut) | LANGSUNG penuh: fade 159, flip 287, clock-wipe 272, iris 279, none 121, cube 348, push-cut 677 | Pola dua jalur: komponen React CSS (AbsoluteFill, style dari presentationProgress+direction) + varian `canvas` HTML-in-canvas (2D atau WebGL2) untuk render client-side; canvas DIBUANG bila pengguna memberi enter/exitStyle kustom (fade/none/flip/clock/iris/push-cut) karena style CSS tak bisa direplikasi shader. fade: entering opacity=progress, exiting tetap 1 kecuali shouldFadeOutExitingScene. flip: rotateX/Y ±180°, backface hidden, perspective 1000. clock-wipe/iris: clipPath path pie/lingkaran radius diagonal/2 dari makePie/makeCircle+translatePath, wajib props width/height, exiting tanpa clip. none: tanpa efek, untuk useTransitionProgress manual. cube: seperti flip tapi ±90° + translate 100% + transformOrigin di tepi bersama, direction wajib. push-cut: hard cut di cutProgress default 5/11, outgoing scale 1→1.04 easing in-quad, incoming 1.04→1.07 out-quad, flash #f5f2ed opacity 0.2 naik 1 frame sebelum cut turun selama flashFrames (default 2), validasi keras semua prop; canvas-nya menyelesaikan transformOrigin CSS lewat elemen div tersembunyi+getComputedStyle. |
| Helper presentasi | LANGSUNG penuh: three-dimensional-scene 317, upload-element-image 26 | Renderer WebGL2 bersama flip/cube: satu quad fullscreen, vertex shader memutar titik di sekitar origin (cos/sin angle, translation, perspective lewat w=1−depth/perspective), fragment hanya sample tekstur, cull face CW (backface), premultiplied alpha, cleanup eksplisit. uploadElementImage = satu texImage2D OffscreenCanvas→tekstur. |
| Presentasi shader murni (makeHtmlInCanvasPresentation) | LANGSUNG penuh: blur-slide 739, book-flip 592, cross-zoom 474, crosswarp 388, dissolve 501, dreamy-zoom 428, film-burn 604, linear-blur 415, ripple 418, swap 513, zoom-blur 453, zoom-in-out 380 | Semua adaptasi gl-transitions (MIT, atribusi di file) kecuali blur-slide/zoom-blur. Konvensi kritis terkonfirmasi tertulis di crosswarp/dissolve/ripple: di HTML-in-canvas `prevImage/u_prev` = scene MASUK, `nextImage/u_next` = scene KELUAR (kebalikan intuisi nama); sebagian shader menginversi progress=1−time, sebagian memakai time langsung dengan binding ditukar — jebakan nomor satu bila menulis transisi shader sendiri. Boilerplate per file nyaris identik (compileShader/createProgram/createTexture 1×1 transparan/VAO quad/upload dua tekstur/effectiveTime paksa 0 atau 1 bila satu sisi hilang/cleanup) dan diduplikasi, bukan diabstraksi. Isi per presentasi: blur-slide = slide+crossfade smoothstep(0.3,0.7) dengan box blur dua pass 32×32 tap (anti-moiré), progress quintic smootherstep, blurLength puncak di tengah, direction default from-left blur 0.5, validasi keras, satu-satunya dengan effects/effectsOutputSize. book-flip = skew halaman + shade min 0.7, arah dinormalisasi ke UV kanonik, default from-right. cross-zoom = 41 tap radial ke pusat yang bergeser, dissolve exponential, strength sinusoidal default 0.4, jitter hash per piksel. crosswarp = x=smoothstep(2p+uv.x−1), dua scene warp skala berlawanan dari pusat, tanpa props. dissolve = burn dari luminansi scene keluar, garis spread merah→hot kuning pow 5, warna hex divalidasi #rrggbb. dreamy-zoom = dua fase rotasi+scale 1.2 dengan flash putih aditif di tengah, rotation default 6 (konstanta DEG2RAD-nya 0.0393 ≈ 2.25×π/180, bukan π/180 murni — catatan audit). film-burn = noise smooth-random ber-seed (default 2.31) + blur lingkaran 50 tap + sigmoid mix, deterministik dari seed. linear-blur = box blur 20×20 dua scene, disp puncak di tengah, intensity default 0.1 (800 sample/piksel, mahal di CPU). ripple = offset sinus radial amplitude 100 speed 50 hanya pada scene keluar, mix smoothstep(0.2,1). swap = dua kartu perspektif bertukar tempat + refleksi lantai, reflection 0.4 perspective 0.2 depth 3, urutan gambar berbalik di p=0.5. zoom-blur = radial zoom blur 16 tap strength 0.35 + rotasi berlawanan maks π/6 dengan coverScale anti-tepi kosong. zoom-in-out = zoom smoothstep dua arah + crossfade 0.4–0.6, tanpa props. |
| `presentations/slide.tsx` + `wipe.tsx` | KENA 429 ronde ini, isi belum langsung; SNIPPET search | slide: direction from-left/right/top/bottom + enter/exitStyle, entering mendorong exiting keluar (translate viewport), default from-left. wipe: direction sama, clip-path polygon/canvas path mengungkap entering secara linear, exiting diam di bawah. Keduanya presentasi klasik pola CSS+canvas seperti fade/flip di atas (pola itu terbaca langsung dari 7 file sekeluarga, tapi badan kedua file ini sendiri belum terverifikasi). |
| `three/src/use-video-texture.ts` | LANGSUNG penuh 259 | Hook sinkron tekstur video R3F: tolak client-side rendering; VideoTexture diimpor dinamis; delayRender berlabel sampai loadeddata/readyState≥2 lalu buat tekstur + set element width/height = videoWidth/Height + continueRender; cleanup cancel+dispose+continueRender; error import = cancelRender. Per frame hanya mendaftarkan requestVideoFrameCallback dengan callback kosong (komentar: memaksa render baru) — sinkronisasi frame sebenarnya datang dari elemen Video Remotion + frameloop manual ThreeCanvas §10, bukan dari hook ini. Tanpa requestVideoFrameCallback: warn sekali + return null; videoEnabled false = null. Pelajaran: tekstur video deterministik = gerbang kesiapan + jam frame eksternal, hook-nya sendiri tipis. |
| `web-renderer/src` listing + `index.ts` | LANGSUNG: listing API (nama a–w terbaca, total tidak dihitung) + index penuh 182 | Render client-side di browser (bukan headless server): ekspor canRenderMediaOnWeb, renderMediaOnWeb, renderStillOnWeb/renderFramesOnWeb, getEncodableAudio/VideoCodecs, tipe container/codec/quality/outputTarget; pemetaan codec/container Mediabunny kini internal (ekspor lama deprecated). File pendukung terlihat: create-scaffold, take-screenshot, walk-tree/walk-over-node, compose, drawing/, audio, html-in-canvas, background-keepalive, page-responsiveness, render-operations-queue, web-fs-target, register-aac/flac/mp3-encoder. |
| `web-renderer/src/render-media-on-web.tsx` | LANGSUNG penuh 1.774 (3 potongan) | Orkestrasi render di tab pengguna via Mediabunny+WebCodecs: antrean hanya satu render media pada satu waktu; default container mp4, codec default per container, timeout delayRender 30 dtk, keyframe 5 dtk, bitrate 'medium', sampleRate 48000, allowHtmlInCanvas false. Validasi codec×container dan transparan hanya webm/mkv+vp8/vp9 sebelum render; dimensi ganjil di-crop ke genap dengan peringatan menyebut piksel terpotong. Scaffold DOM dirender per frame berurutan (bukan paralel): update(frame)→waitForReady (delayRender scope)→createLayer (DOM composer sendiri atau HTML-in-canvas eksperimental drawElementImage bila diizinkan+tersedia, dengan peringatan piksel bisa beda)→VideoFrame timestamp µs dari frame/fps→onFrame opsional tervalidasi dimensi+timestamp→collectAssets→audioMixer.addFrame→encode video+audio siap secara paralel per frame. Progres berbobot render 70/encode 30 (sama renderer server), ETA rata-rata 150 timing terakhir, progres di-throttle, page-responsiveness menyela loop agar tab tak beku, background keepalive melawan throttling tab latar. Output: StreamTarget ke writable pengguna / OPFS web-fs / BufferTarget di memori; getBlob ditolak untuk outputWritable. AbortSignal dicek di tiap tahap; VideoFrame/canvas selalu ditutup/dinolkan di finally; telemetri lisensi sukses/gagal (bukan saat abort). |
| `web-renderer/src/can-render-media-on-web.ts` | LANGSUNG penuh 310 | Preflight tanpa render: kumpulkan issues ber-severity (bukan throw) — WebCodecs tak ada, codec×container mismatch, dimensi, canEncodeVideo sungguhan ke browser, transparan butuh vp8/vp9, audio codec diresolusi, WebGL support, outputTarget web-fs butuh File System Access; hasil {canRender, issues, resolvedVideoCodec, resolvedAudioCodec, resolvedOutputTarget}. Pola yang sama layak ditiru sebelum render mahal: laporkan semua masalah sekaligus. |
| `timeline-utils/src` listing + file kunci | LANGSUNG: listing API penuh (19 entri: 16 file + audio-waveform/, persistent-cache/, test/); speed-ramp 65, frame-database 152, extract-frames 300 penuh; `index.ts` KENA 429 | Util timeline Studio, bukan timeline komposisi: speed-ramp = prefix-sum posisi dari playbackRates (Float64Array) + interpolasi posisi fraksional dengan rate tepi diteruskan (padanan kecil playback-rate core §9). frame-database = cache VideoFrame LRU maks 10 MiB kunci `src|timestamp`, evict tertua sambil close() frame, plus cache aspectRatio/duration. extract-frames = ambil VideoSample di timestamp tertentu via Mediabunny VideoSampleSink.samplesAtTimestamps, input di-lease dari globalMediaResourceManager (berbagi antar pemanggil, release di finally), tolak live/UNIX-timestamp stream, repeatLastFrame = clamp timestamp ke durasi, abort menutup sample dan berhenti, InputDisposedError ditelan. File lain dari nama: render-frame-strip(+to-canvas), render-animated-image-frame-strip, extract-animated-image-frames, audio-waveform-worker, loop-display, device-pixel-alignment, timeline-media-source, resize-video-frame. |
| `zod-types/src` | LANGSUNG penuh 4/4 file (index 26, z-color 62, z-matrix 30, z-textarea 8) | Tiga schema Zod ber-brand lewat `.describe('__remotion-*')` agar Studio tahu kontrol UI-nya: zColor string yang lolos parseColor (processColor core → ARGB hex → {a,r,g,b}), zMatrix array number step 0.01 yang panjangnya kuadrat sempurna >0, zTextarea string polos. Index mengekspor ketiganya + ZodZypesInternals (ejaan persis begitu di sumber) berisi brand+parseColor. Pelajaran: metadata UI ditempel sebagai brand string pada schema validasi yang sama, satu definisi untuk validasi+editor. |

### Cakupan jujur ronde 3

- LANGSUNG penuh ronde ini: ekor render-frames (file kini utuh), cli
  render/still/benchmark/studio, add-log-to-aggregate-progress,
  21 dari 23 file presentations (19 presentasi + 2 helper),
  three/use-video-texture, web-renderer index+render-media-on-web+
  can-render-media-on-web, timeline-utils listing+speed-ramp+
  frame-database+extract-frames, zod-types 4/4.
- KENA 429 dan tidak diulang ronde ini: `presentations/slide.tsx`,
  `presentations/wipe.tsx` (keduanya naik hanya ke SNIPPET kontrak),
  `timeline-utils/src/index.ts` (isi ekspornya belum terbaca; nama file
  paketnya sudah terpetakan dari listing). 429 terjadi di awal presentasi
  klasik dan sekali lagi di timeline-utils; sesudah jeda ±90 detik +
  search, open pulih untuk file independen lain.
- Gabungan semua ronde: seluruh antrean §9+§10 tuntas pada level file
  langsung kecuali slide.tsx, wipe.tsx, dan timeline-utils/index.ts.
  Di luar antrean itu masih banyak paket/file yang belum dibedah
  (studio, lambda, bundler, compositor, media-parser, drawing/walk-tree
  web-renderer, isi folder audio-waveform/persistent-cache timeline-utils
  dll.) — bedah ini menutup antrean yang ditetapkan, bukan seluruh repo.

### Sisa persis

1. `transitions/src/presentations/slide.tsx` + `wipe.tsx` langsung (429 ronde 3).
2. `timeline-utils/src/index.ts` langsung (429 ronde 3).
3. Hanya bila ada kebutuhan baru: paket di luar antrean lama (studio,
   lambda/cloudrun, bundler, compositor Rust, media/media-parser,
   web-renderer drawing/walk-tree/take-screenshot, timeline-utils
   audio-waveform/persistent-cache/render-frame-strip).

### Temuan terpenting ronde 3

1. File perintah CLI benar-benar tipis: semua keputusan ada di flow +
   definisi opsi satu sumber; benchmark/studio adalah pengecualian yang
   merakit sendiri karena kebutuhan picker/queue/watcher-nya.
2. Presentasi transisi = fungsi murni (progress, direction) dengan dua
   jalur render (CSS DOM dan canvas shader) yang harus menghasilkan
   piksel sama; style kustom mematikan jalur canvas. Konvensi
   prev=masuk/next=keluar di shader adalah jebakan utama.
3. Web-renderer membuktikan kontrak frame yang sama bisa dirender di tab
   pengguna: loop frame berurutan + gerbang ready + encode WebCodecs,
   dengan preflight canRender yang melaporkan semua issue sekaligus.
4. Cache media timeline dibatasi byte + LRU + close() eksplisit;
   VideoFrame adalah sumber daya yang harus ditutup, bukan GC biasa.

## 12. Ronde penutup (2026-12-21) — slide, wipe, timeline-utils/index

Metode sama: `browser.open` Raw GitHub
(`raw.githubusercontent.com/remotion-dev/remotion/main/packages/...`)
dengan jeda antar-open; tanpa instal/clone/script repo/WASM.
Tidak ada 429 ronde ini. Angka baris = baris tampilan Raw
(≈2× baris sumber). Bagian ini menggantikan "Sisa persis" §11.

| Antrean | Status ronde penutup | Temuan kunci |
|---|---|---|
| `transitions/src/presentations/slide.tsx` | LANGSUNG penuh 323, sampai ekor | `SlideProps{direction?: from-left/top/right/bottom (default from-left), enterStyle?, exitStyle?}`. Dua jalur pola klasik §11: komponen CSS (`AbsoluteFill`, `translateX/Y` persen dari `presentationProgress`+`presentationDirection`) + canvas 2D HTML-in-canvas (`slideCanvas`, `drawImage` piksel), dan canvas **dibuang bila enter/exitStyle kustom** diberikan. Detail yang tidak terlihat dari SNIPPET §11: `epsilon=0.01` — kedua slide ditumpuk 0,01% agar tidak ada garis putih di sambungan, koreksi dilepas persis di progress 1; koreksi hanya diterapkan di satu sisi tergantung arah (exiting from-left/top dan entering from-right/bottom memakai nilai terkoreksi, sisi lawannya tidak) sehingga tumpang-tindihnya selalu di sisi yang benar. Di canvas, komentar eksplisit mengonfirmasi konvensi §11: `prevImage` = scene **masuk** (digambar terakhir, di atas), `nextImage` = scene keluar (digambar dulu); `corrected = time===1 ? time : time - epsilon/100`. Arah tidak valid = throw. Progress-nya sendiri linear di file ini — easing datang dari timing TransitionSeries (linear/spring, §10), presentasi hanya memetakan progress→transform. |
| `transitions/src/presentations/wipe.tsx` | LANGSUNG penuh 494, sampai ekor | Koreksi atas SNIPPET §11: bukan 4 arah dan exiting tidak diam di bawah. `WipeDirection` = **8 arah** (4 kardinal + 4 diagonal from-top-left/top-right/bottom-right/bottom-left); `WipeProps` punya **4 style**: `outerEnter/outerExit/innerEnter/innerExitStyle` (outer = pembungkus, inner = yang kena clip), dan canvas dibuang bila salah satu dari keempatnya diberikan. Mekanika: `makePolygonIn(progress,direction)` dan `makePolygonOut(progress,direction)` menghasilkan poligon persen yang **komplementer** — entering terungkap dari sisi arah, exiting terpotong menyusut ke sisi berlawanan; diagonal berupa segitiga dengan kaki `p*2` (p=progress×100) sehingga sapuan diagonal selesai tepat di progress 1. Jalur CSS: `clipPath: polygon(...)` pada AbsoluteFill dalam, progress exiting dibalik `1-presentationProgress` sebelum masuk `makePolygonOut`. Jalur canvas 2D: gambar berurutan `[nextImage, makePolygonOut(1-time)]` lalu `[prevImage, makePolygonIn(time)]`, tiap gambar di-`save/clip/drawImage/restore` — konvensi prev=masuk/next=keluar sama seperti slide, dan kedua scene sama-sama di-clip (bukan satu menimpa utuh). Arah tidak valid = throw dengan `JSON.stringify(direction)`. |
| `timeline-utils/src/index.ts` | LANGSUNG penuh 141, sampai ekor | Barrel re-export murni, nol logika — tapi peta API publik paketnya kini terverifikasi. Kelompok ekspor: **audio-waveform/** (tipe pesan worker incoming/outgoing, `TARGET_SAMPLE_RATE`, `drawBars`+tipe `WaveformDrawRange/WaveformVolume`, `getVisibleWaveformVolume`, `loadWaveformPeaks`, `sliceVisibleWaveformPeaks`, `subscribeToWaveformPeaks`, `sliceWaveformPeaks`, `createWaveformPeakProcessor`+`emitWaveformProgress`); `clampTimestampsToDuration`; device-pixel-alignment (`getDevicePixelAlignedCanvasLayout`, `snapCanvasPositionToDevicePixel`); `extractFrames`+tipe props-nya (isi sudah LANGSUNG §11); frame-database (cache + `addFrameToCache`, kunci `make/getFrameDatabaseKeyPrefix/getTimestampFromFrameDatabaseKey`, `aspectRatioCache`, `mediaDurationCache` — isi sudah LANGSUNG §11); loop-display (`getLoopDisplaySegments/Width`, `shouldTileLoopDisplay` + tipe); persistent-cache (hydrate/read/write thumbnail + metadata media); render-frame-strip (slot: `WEBCODECS_TIMESCALE`, `calculateTimestampSlots`, `drawSlot`, `ensureSlots`, `fillFrameWhereItFits`, `fillWithCachedFrames`, `getDurationOfOneFrame`, `getSlotsToExtract` + tipe) dan `renderFrameStripToCanvas`, `renderAnimatedImageFrameStrip`; `resizeVideoFrame`; speed-ramp (`accumulatePlaybackRates`, `getSpeedRampPosition` — isi sudah LANGSUNG §11); `formatAverageAudioVolume`. Isi file-file selain tiga yang sudah dibaca §11 **tidak** diklaim dari index ini; yang terverifikasi hanya nama + pengelompokan API-nya. |

### Pelajaran ronde penutup buat pipeline kita

1. **Slide/wipe = fungsi murni (progress, direction)**, persis
   pola transisi shot kita: horor chibi cukup wipe diagonal
   segitiga atau slide dorong antar-shot, meme kucing slide
   antar-lokasi dengan label kuning ikut scene masuk, motion
   typography wipe per baris teks. Easing dipisah di timing
   (spring/linear), presentasi tidak tahu soal waktu — satu
   progress yang sama bisa digerakkan easing apa pun tanpa
   mengubah geometri transisi.
2. **Epsilon anti-garis-putih** slide (tumpang 0,01%, dilepas
   di progress 1, hanya di satu sisi) adalah detail kecil
   yang membedakan transisi rapi vs bocor latar 1px — di
   Three.js padanannya overlap quad transisi sebesar fraksi
   piksel dan snap persis di frame akhir.
3. **Wipe komplementer dua sisi** (kedua scene di-clip
   poligon yang saling melengkapi) lebih murah dan lebih
   bersih daripada satu scene utuh di bawah + satu terungkap:
   tidak ada piksel yang digambar dua kali penuh. Di CPU
   headless kita: render kedua shot ke tekstur, satu pass
   komposit dengan mask poligon yang sama untuk keduanya.
4. **Style kustom mematikan jalur canvas** di kedua file:
   dua jalur render harus menghasilkan piksel sama, dan
   fitur yang tak bisa direplikasi jalur cepat mematikan
   jalur cepat secara eksplisit, bukan diam-diam beda hasil.
   Aturan yang sama untuk preview vs render final kita.
5. **Index barrel sebagai peta API**: waveform peaks yang
   di-precompute + subscribe/slice per rentang terlihat
   adalah pola audio-reaktif yang benar untuk motion
   typography (hitung peaks sekali dari narator/musik,
   slice per frame — bukan decode ulang); slot-based frame
   strip + cache thumbnail persisten adalah pola audit
   frame-grid kita; device-pixel snapping menjaga label
   kuning tetap tajam di ukuran ekspor 960×540.

### Cakupan akhir jujur (menggantikan hitungan §11)

- Presentations: **23/23 file LANGSUNG penuh** (21 presentasi
  + 2 helper; slide+wipe ronde ini menutup 2 terakhir).
- `timeline-utils/src/index.ts` LANGSUNG penuh; isi paket itu
  yang sudah LANGSUNG tetap 3 file kunci §11
  (speed-ramp, frame-database, extract-frames) + listing —
  file lain baru terpetakan namanya dari index ronde ini.
- Seluruh antrean §7+§9+§10+§11 kini **tuntas pada level file
  langsung**: tidak ada lagi file antrean berstatus SNIPPET
  atau kena 429. Itu menutup antrean yang ditetapkan, bukan
  seluruh repo — paket di luar antrean (studio, lambda/
  cloudrun, bundler, compositor Rust, media/media-parser,
  web-renderer drawing/walk-tree, isi audio-waveform/
  persistent-cache/render-frame-strip timeline-utils, dll.)
  tetap belum dibedah dan tidak diklaim.

### Sisa antrean persis

Tidak ada dari antrean lama. Bedah Remotion **tutup** untuk
cakupan yang ditetapkan (core, renderer, player, cli,
media-utils, transitions, three, web-renderer inti,
timeline-utils kunci, zod-types). Hanya bila ada kebutuhan
baru: paket/file di luar antrean di atas.
