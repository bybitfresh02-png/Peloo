# Bedah Mendalam: motion-canvas/motion-canvas — folder `packages`

Tanggal: 2026-12-21. Metode: hanya `browser.open`/`browser.search` ke halaman GitHub + cuplikan pencarian yang mengutip path repo. **Tidak instal, tidak clone, tidak menjalankan script repo, tanpa WASM.** Basis: `~/workspace/ilmu-github/motion-canvas.md` (source per-file belum dibaca baris-per-baris — sesi ini mencoba menutup celah itu, hasilnya sebagian terhalang 429, lihat tabel cakupan).

Repo terverifikasi dari halaman GitHub: commit kepala `7b91435c301d530351dcf5ebb91dd139c002e405`, branch `main`, 21.445 bintang, MIT.

## Tingkat bukti (dipakai di semua tabel)

| Tier | Arti |
|---|---|
| A | Halaman folder GitHub dibuka langsung sesi ini, isi terbaca penuh |
| B | Path + rentang baris dikutip cuplikan pencarian dari repo motion-canvas sendiri (DeepWiki motion-canvas, halaman compare GitHub, context7) — file **tidak** dibuka baris-per-baris |
| C | Path dikutip dari fork `canvas-commons/canvas-commons` (fork Motion Canvas, struktur diwarisi) — **belum terverifikasi** sama persis di `main` motion-canvas |
| D | Peran/konsep dari README/dokumentasi resmi, tanpa path file terverifikasi |

Klaim "baris terbaca" hanya untuk tier A. Tier B/C mencantumkan rentang baris yang dikutip sumber, bukan yang saya baca sendiri.

## Peta packages (tier A: halaman folder `packages`, 38 baris terbaca)

12 paket terdaftar di `packages/`: `2d`, `core`, `create`, `docs`, `e2e`, `examples`, `ffmpeg`, `internal`, `player`, `template`, `ui`, `vite-plugin`. Catatan: `ffmpeg` nyata ada di folder walau tidak ada di tabel README (mengonfirmasi catatan lama).

Folder paket yang berhasil dibuka langsung (tier A):

| Paket | Baris halaman | Isi terpetakan |
|---|---|---|
| `packages/core` | 38 | `shaders/`, `src/`, `CHANGELOG.md`, `package.json`, `project.d.ts`, `rollup.config.mjs`, `tsconfig*.json` (build/project), `tsdoc.json`, `vitest.config.ts`, `vitest.setup.ts` |
| `packages/2d` | 28 | `src/`, `CHANGELOG.md`, `package.json`, `rollup.config.mjs`, `rollup.editor.mjs`, `tsconfig.project.json`, `vitest.config.ts` |
| `packages/ui` | 38 | `src/`, `types/`, `editor.html`, `index.html`, `project.html`, `package.json`, `vite.config.ts`, `vite.showcase.ts`, tsconfig/tsdoc |
| `packages/vite-plugin` | 24 | `src/`, `CHANGELOG.md`, `package.json`, `tsconfig.json`, `tsdoc.json` |

429 (dicatat, dilanjut): membuka folder `ffmpeg`, `e2e`, `template`, `docs` (4 permintaan paralel), lalu `core/src`, `2d/src`, `ui/src` — semuanya `429 upstream` dari layanan browser (3 attempts, retry exhausted). Satu percobaan independen terakhir di akhir sesi dicatat di bagian cakupan. Akibatnya: **0 file source dibuka baris-per-baris sesi ini**; pemetaan file inti di bawah tier B/C.

## packages/core/src — prioritas

Subfolder yang diminta tugas: animation, flow, signals, scenes, threading, tweening, types, utils. Dari kutipan path terpetakan juga: `app`, `plugin`, `meta`, `transitions`, `events`, `media`, `decorators` (disebut indeks API), `index.ts`, `vite-env.d.ts`. Folder `animation` dan `utils` sebagai nama persis **belum terverifikasi** dari halaman folder (429); API `createRef` terimpor dari `@motion-canvas/core/lib/utils` menurut dokumentasi (tier D untuk path, B untuk keberadaan modul utils).

### scenes (tier B)
| Path | Baris dikutip | Fungsi/konsep | Pelajaran pipeline kita |
|---|---|---|---|
| `core/src/scenes/Scene.ts` | 134–344 | Antarmuka Scene: lifecycle reset/next/render, state Initial→Fixed→Finished | Pisahkan kontrak scene dari implementasi: scene Three.js kita cukup `reset()/next(frame)/render()` agar bisa di-seek & di-render ulang deterministik |
| `core/src/scenes/GeneratorScene.ts` | 41–383; proses 245–267; state 323–355 | Implementasi default: generator pengguna dibungkus Thread, di-step per frame, transisi menggambar scene lama+baru | Inti scheduler kita: satu generator = satu shot; `yield` = frame siap. State machine eksplisit mencegah frame setengah jadi ikut ter-render |
| `core/src/scenes/index.ts`, `Sounds.ts` | — | Ekspor modul; suara per scene | Cue audio menempel ke scene, bukan global — cocok untuk narator per shot |

### threading (tier B/C)
| Path | Baris dikutip | Fungsi/konsep | Pelajaran |
|---|---|---|---|
| `core/src/threading/Thread.ts` | API: children/parent/runner/time/value, `fixed`, `canceled/paused`, `add/cancel/drain/next/pause/runDeferred/spawn/update(dt)` | Pohon thread generator: waktu lokal per thread, `fixed` = kelipatan durasi frame, deferred callback di akhir frame, cancel/pause rekursif | **Temuan terpenting sesi ini**: bedakan waktu logis thread vs waktu frame terkuantisasi (`fixed`). Tween 0,3 dtk di 8 fps selesai di tick 0,375 — endpoint logis ≠ frame sampel. Pipeline kita harus menyimpan keduanya agar cue narator tidak meleset satu frame |
| `core/src/threading/threads.ts` | 55–58, 66–114 (tier C) | Orkestrator: majukan semua thread aktif dalam satu frame | Loop render = step semua thread latar (kedip, goyang idle) sebelum render, urutan tetap = deterministik |
| `core/src/threading/ThreadGenerator.ts` | tipe di baris ~41 (via fork Revideo, tier C) | `Generator<ThreadGenerator\|Promise\|Promisable\|void, void, Thread>` | Yield bisa berupa generator (konkuren), promise (tunggu async), atau void (frame berikutnya) — tiga mode dalam satu primitif |

### flow (tier B/C)
| Path | Baris dikutip | Fungsi/konsep | Pelajaran |
|---|---|---|---|
| `core/src/flow/loop.ts` | 28–94 (tier C) | `loop(n, factory)`/`loop(factory)`; loop tak berujung dilarang di thread utama (77–84) | Guardrail anti-freeze: idle loop wajib `yield`/`spawn`, bukan `yield*`. Terapkan sebagai lint di naskah scene kita |
| `core/src/flow/loopFor.ts`, `loopUntil.ts` | 1–20 (tier C) | Loop sampai waktu/kondisi | `loopUntil(() => cueTercapai)` untuk gerakan menunggu narator |
| `core/src/flow/every.ts`, `run.ts`, `index.ts` | — (tier C) | Interval berkala; jalankan generator; ekspor `all/any/chain/sequence/delay/waitFor/waitUntil/useDuration/beginSlide` (tier D) | `sequence` = stagger kata/label; `every` = kedip/lampu berkala tanpa hitung frame manual |
| `core/src/flow/__logs__/infinite-loop.md` | dikutip context7 (tier B) | Pesan error edukatif berisi contoh salah vs benar | Error yang mengajar: pesan gagal render kita sebaiknya berisi contoh perbaikan, bukan sekadar stack trace |

### signals (tier C untuk path, D untuk semantik)
| Path | Baris dikutip | Fungsi/konsep | Pelajaran |
|---|---|---|---|
| `core/src/signals/SignalContext.ts` | getter 133–155, setter 113–131, tween 157–173 | Signal = fungsi get/set/tween; getter mendaftarkan dependensi bila di dalam konteks; setter membersihkan dependensi lama + tandai dirty | Satu fungsi tiga mode berdasarkan jumlah argumen — API mini kita tiru persis; dirty-flag, bukan push update |
| `core/src/signals/DependencyContext.ts` | 12–126; `collectPromise` 19–45 | Pelacakan dependensi otomatis; signal boleh bergantung promise (evaluasi pause) | Computed lazy + cache; async dependency berguna menunggu aset/font sebelum frame pertama |
| `core/src/signals/ComputedContext.ts` | 3–20 | Nilai turunan, hitung ulang hanya bila dependensi berubah | Satu `fear`/`breath` menggerakkan bahu+kepala+shake tanpa drift |
| `core/src/signals/CompoundSignalContext.ts` | 22–61 | Signal majemuk (`position.x/.y` terpisah) | Animasi sumbu terpisah untuk karakter/kamera |
| `core/src/signals/EffectContext.ts`, `DeferredEffectContext.ts`, `createEffect.ts`, `createDeferredEffect.ts`, `createComputedAsync.ts`, `types.ts`, `index.ts` (+ `.test.ts`) | — | Effect langsung vs ditunda ke akhir frame; dispose via fungsi kembali | Deferred effect = pola "kumpulkan perubahan, terapkan sekali per frame" untuk layout label agar tidak thrashing |
| `DEFAULT` symbol (tier D) | — | Reset ke nilai awal, seketika/di-tween | Pose netral karakter selalu bisa dipulihkan |

### tweening (tier B/C)
| Path | Baris dikutip | Fungsi/konsep | Pelajaran |
|---|---|---|---|
| `core/src/tweening/tween.ts` | 1–15 (tier C) | Generator durasi + callback progres 0..1 tiap frame | Primitif terkecil; semua tween properti dibangun di atasnya |
| `core/src/tweening/timingFunctions.ts` | 1–303 (tier B); keluarga power 35–95, back/elastic 168–223, bounce 255–275 (tier C) | Easing [0,1]→[0,1], pabrik `createEase*` | Default `easeInOutCubic`; bounce/back untuk pop label kuning anti-kaku |
| `core/src/tweening/interpolationFunctions.ts` | textLerp 8–42, deepLerp 59–143, map 149–151, arcLerp 180–204 (tier C); +4 baris di compare v3.17 alpha (tier B) | Lerp rekursif objek/array/Map (deteksi `.lerp()` kustom), teks, busur | `deepLerp` untuk morph pose/state kompleks; `textLerp` untuk teks kata-per-kata; arc untuk lompatan pocong melengkung |
| `core/src/tweening/spring.ts` (+test) | — | Spring fisika Hooke + preset (Plop/Smooth/Beat/Bounce/Jump/Strike/Swing, tier D) | Gerakan berhenti saat settle, bukan durasi tetap — pantulan meme terasa hidup |
| `core/src/tweening/index.ts`, `interpolationFunctions.test.ts`, `spring.test.ts` | — | Ekspor + tes unit | Setiap primitif matematika punya tes — tiru untuk easing/lerp kita |

### types (tier C, sebagian B)
| Path | Baris dikutip | Fungsi/konsep | Pelajaran |
|---|---|---|---|
| `core/src/types/Vector.ts` | 1–250; symbol 36–38 | `Vector2`: parse dari skalar/array/objek, lerp, trigonometri, rotasi | Input longgar (`PossibleVector2`) dinormalisasi di konstruktor — naskah scene ringkas |
| `core/src/types/Matrix2D.ts`, `Matrix.ts` | 13–150; Float32Array baris 38 | Matriks afin 2x3 `[a,b,c,d,tx,ty]`, konversi WebGL | Transform 2D overlay (label/teks) cukup matriks 6 elemen |
| `core/src/types/Color.ts` | 32–35, 255–260 | Bungkus chroma-js; interpolasi rgb/hsl/lch/oklch/lab; `toUniform` | Interpolasi warna di ruang perseptual (oklch) agar transisi horor tidak kusam |
| `core/src/types/BBox.ts`, `Spacing.ts`, `Type.ts`, `index.ts` (+test) | Spacing 27–138; Type 14–20 | Kotak pembatas; padding/margin 4 sisi → vec4; antarmuka `Type` (serialisasi + symbol) + `WebGLConvertible` | Setiap tipe kompleks wajib: symbol, serialisasi, lerp, createSignal statis — kontrak seragam yang membuat deepLerp mungkin |

### app / plugin / meta / transitions / media (tier B)
| Path | Baris dikutip | Fungsi/konsep | Pelajaran |
|---|---|---|---|
| `core/src/app/Renderer.ts` | 47–303 | Orkestrasi render: konfigurasi → rekalkulasi scene → render frame via Stage → serahkan ke Exporter | Pipeline render 4 tahap eksplisit; rekalkulasi (seek) terpisah dari render |
| `core/src/app/Stage.ts` | 17–115 | Tiga buffer canvas: current/previous/final untuk transisi | Buffer transisi shot kita: render shot lama+baru, komposit |
| `core/src/app/PlaybackManager.ts`, `PlaybackStatus.ts` | 189–221 | Urutan scene, transisi, progres frame | Playhead tunggal pemilik waktu |
| `core/src/app/Exporter.ts` | 9–106; `start` 71, `handleFrame` 86–93 | Antarmuka exporter: start(sounds, duration)/handleFrame(canvas, frame)/cleanup | Antarmuka frame-per-frame kita: PNG sequence vs pipe FFmpeg bisa ditukar |
| `core/src/app/ImageExporter.ts`, `Player.ts`, `Project.ts`, `bootstrap.ts`, `Presenter.ts` | Player 145–180 | Exporter gambar bawaan; player real-time + sinkron audio; proyek = daftar SceneDescription; bootstrap editor/player | Pisahkan mode preview (real-time) vs render (secepat mungkin, deterministik) |
| `core/src/plugin/Plugin.ts`, `makePlugin.ts`, `DefaultPlugin.ts`, `index.ts` | Plugin 1–71; Default 9–14 | Hook lifecycle; `exporters` hook; DefaultPlugin menyediakan ImageExporter | Ekstensi lewat hook bernama, bukan fork inti |
| `core/src/meta/ExporterMetaFile.ts` | 1–106 | Representasi runtime file `.meta` (timing cue, setelan exporter) | Kode = gerakan; meta JSON = timing narator. Dua sumber kebenaran |
| `core/src/transitions/fadeTransition.ts`, `slideTransition.ts`, `index.ts` | — (tier C) | Transisi antar-scene sebagai generator | Transisi adalah animasi biasa yang di-yield, bukan fitur khusus renderer |
| `core/src/media/AudioData.ts`, `AudioManagerPool.ts`, `AudioResourceManager.ts`, `index.ts`; `core/src/events/index.ts`; `core/src/index.ts`; `core/src/vite-env.d.ts` | AudioData 1–23 | Waveform peaks + durasi; pool manajer audio; ekspor publik | Peaks waveform dihitung sekali untuk editor/cue — kita hitung dari TTS untuk tabel cue |

`animation`/`utils` (tier D): tidak ada folder `animation` yang terverifikasi; konsepnya tersebar di tweening+flow+threading. `utils` memuat refs (`createRef/makeRef/createRefArray/createRefMap`), `range`, random ber-seed (`useRandom`), logger, hooks (`useScene/useTime`). Random ber-seed = render reproduksibel, wajib untuk kita.

## packages/2d/src — prioritas

Koreksi path penting: source 2d berada di **`packages/2d/src/lib/`** (tier B/C dari kutipan `packages/2d/src/lib/components/...`, `.../lib/scenes/makeScene2D.ts`), bukan langsung `src/components`. Subfolder terpetakan: `components`, `decorators`, `scenes`, `morphers`, `utils`, `editor` (ikon), `index.ts`. Folder bernama `curves`, `partials`, `code` sebagai folder 2d **tidak terverifikasi**: Curve adalah komponen (`components/Curve.ts`), Code adalah komponen, `partials` justru folder di vite-plugin. Antrean verifikasi di bawah.

### components (tier C, sebagian B/D)
| Path | Baris dikutip | Fungsi/konsep | Pelajaran |
|---|---|---|---|
| `2d/src/lib/components/Node.ts` | 1–260; transform signal 130–170; `@signal` opacity ~43 | Akar hierarki: transform (position/scale/rotation/skew) sebagai signal lokal+absolut, parent/children, z-order, query, reparent | Scene graph retained untuk overlay 2D kita; transform absolut vs lokal harus dua-duanya tersedia |
| `2d/src/lib/components/Layout.ts` (tier D) | — | Flexbox opt-in, size/offset, gap/padding/margin | Kotak label kuning mengikuti teks; tumpukan teks vertikal chibi |
| `2d/src/lib/components/Shape.ts` | ~32 | fill/stroke/filter untuk semua bentuk | Style terpusat di kelas abstrak |
| `2d/src/lib/components/Curve.ts` | 12, 24–30, 54–158 | `CurveProfile` = segmen (line/bezier/arc); trim `start/end` 0..1 + offset piksel; arrowhead; arc-length, `getPointAtPercentage` | **Draw-on** garis/teks dan gerak mengikuti path (kamera menyusuri gang) dari satu primitif trim |
| `Rect.ts`, `Circle.ts`, `Polygon.ts`, `Line.ts`, `Ray.ts`, `Bezier.ts`, `Spline.ts`, `Path.ts`, `SVG.ts`, `Grid.ts`, `Camera.ts` | Polygon 99–137, 186–199; Camera 77–99; Spline segmen 12–17 | Primitif turunan Curve/Shape; Rect/Circle ikut Curve sehingga bisa draw-on; Spline+Knot; Path morph `data(newData, dur)`; SVG diparse jadi hierarki Node; Camera zoom/center ke node | Semua bentuk berbagi trim/arrow/morph karena satu basis Curve — jangan buat animasi garis per-bentuk |
| `Txt.ts`/`TxtLeaf`, `Img`, `Video`, `Code`, `Latex`, `Icon` (tier D) | — | Teks signal; media; Code: highlight Lezer, animasi seleksi/edit rentang, `lines()/word()` | Pola seleksi rentang untuk highlight kata narator; Code/Latex sendiri tidak relevan |
| `2d/src/lib/components/__tests__/clone.test.tsx` | — | Tes clone node | Clone/snapshot state untuk save-restore pose |

### decorators (tier C)
| Path | Baris dikutip | Fungsi/konsep | Pelajaran |
|---|---|---|---|
| `2d/src/lib/decorators/signal.ts` | metadata 13–44; `initializeSignals` 79–95; `@signal` 116–139; `@initial` 160–169; `@parser` 228–237 | Dekorator menyimpan metadata (default, parser, interpolasi, compound) di Symbol `PROPERTIES` pada prototipe; konstruktor node menginisialisasi signal dari props JSX | Deklarasi properti animatable satu baris; parser menormalisasi input longgar (warna string → Color). Di JS murni kita: tabel definisi properti per komponen |
| `2d/src/lib/decorators/compound.ts`, `spacingSignal.ts`, `index.ts`, `transformSignals.test.ts` | spacing ~48 | Signal majemuk; shorthand spacing `[top,right,bottom,left]`; `@colorSignal/@vector2Signal/@positionSignal` (`.abs()/.view()/.relativeTo()`) | Posisi relatif terhadap node lain/view sebagai signal turunan — label menempel ke karakter tanpa hitung manual |

### scenes / morphers / utils (tier B/C)
| Path | Baris dikutip | Fungsi/konsep | Pelajaran |
|---|---|---|---|
| `2d/src/lib/scenes/Scene2D.ts` | 15–43 | `View2D` akar scene, jembatan node tree ↔ canvas, `playbackState/globalTime` | Akar scene memegang konteks waktu untuk semua node |
| `2d/src/lib/scenes/makeScene2D.ts` | 1–19 (tier B) | Pabrik scene + otomatis memasang plugin editor 2d | Pabrik scene menyuntik dependensi editor hanya di mode edit |
| `2d/src/lib/morphers/PathMorpher.ts`, `defaultMorpher.ts`, `manimMorpher.ts`, `index.ts` | — | Strategi morph path bisa ditukar (default vs gaya Manim) | Morph sebagai strategi terpisah dari komponen |
| `2d/src/lib/utils/index.ts`, `withDefaults.tsx`, `2d/src/lib/index.ts`, `2d/src/editor/icons/CodeIcon.tsx` | — | Util JSX/default props; ekspor publik; ikon editor | `withDefaults` = preset komponen (label kuning standar) |

## Paket lain yang diminta

### ui (tier A folder; isi tier B/D)
Folder: `src/`, `types/`, `editor.html`, `index.html`, `project.html`, `vite.config.ts`, `vite.showcase.ts`. Terpetakan: `ui/src/plugin/makeEditorPlugin.ts` (tier B). Peran: editor browser (preview, timeline, waveform, time events, inspector, kontrol render). Pelajaran: yang ditiru pemisahannya (kode vs meta timing), bukan UI-nya. `ui/src` gagal dibuka (429).

### vite-plugin (tier A folder; isi tier B/C)
Folder: `src/` + config. Terpetakan: `vite-plugin/src/main.ts` (1–141, tier B: factory plugin, opsi `project`, partials scenes/meta), `plugins.ts`, `utils.ts` (`getProjects` membaca `.meta`, tier C), `partials/{assets,corsProxy,editor,exporter,index,meta,projects,scenes,settings}.ts` (tier C). Konsep: `?scene`/`?project` suffix transform, HMR scene/audio, endpoint dev-server untuk ekspor & penulisan `.meta`, simbol `PLUGIN_OPTIONS` untuk plugin Node. Pelajaran: jembatan browser↔Node untuk menulis file hasil render/meta — pipeline kita sudah headless, cukup pola endpoint-nya bila suatu hari ada editor.

### ffmpeg (folder 429; isi tier B dari compare GitHub + DeepWiki)
| Path | Baris dikutip | Fungsi |
|---|---|---|
| `ffmpeg/client/FFmpegExporterClient.ts` | 56–196 | Klien browser: tangkap frame, kirim ke server (POST octet-stream/WebSocket), opsi fast-start/audio/sample-rate |
| `ffmpeg/client/index.ts`, `global.d.ts`, `tsconfig.json` | 10/1/16 baris tambahan di compare | Ekspor klien |
| `ffmpeg/server/FFmpegExporterServer.ts` | 85–152 | Server Node: filter graph audio (atrim/aresample/asetrate/adelay/amix), pipe ke FFmpeg |
| `ffmpeg/server/FFmpegBridge.ts` | 21–93 | Jembatan Vite dev-server ↔ proses FFmpeg |
| `ffmpeg/server/ImageStream.ts`, `index.ts`, `global.d.ts`, `tsconfig.json` | 13–66 | Stream gambar masuk ke encoder |
| `ffmpeg/package.json`, `CHANGELOG.md`, `tsdoc.json` | — | Paket terpisah, plugin Vite `ffmpeg()` di samping `motionCanvas()` |

Pelajaran: arsitektur client-server hanya perlu karena render di browser; kita pipe langsung. Filter graph audio per-sound (trim/rate/delay/mix) adalah pola mixing narator+efek yang layak ditiru. Peringatan lama tetap: biner FFmpeg terunduh otomatis — butuh persetujuan eksplisit pengguna, jangan diam-diam.

### e2e, template, docs (folder 429; tier D/B)
- `e2e`: tes end-to-end (visual regression Playwright menurut fork, tier C). Isi file belum terpetakan.
- `template`: proyek contoh untuk pengembangan editor; terpetakan `template/vite.config.ts` (1–50, tier B), pola `template/src/project.ts` + `src/scenes/*.tsx` + `.meta` (tier C). `npm run template:dev` me-watch core/2d/ui/vite-plugin.
- `docs`: situs dokumentasi; terpetakan `docs/docs/getting-started/{quickstart,flow,tweening,signals}.mdx`, `docs/docs/components/path.mdx`, `docs/docs/components/code/grammars.{json,mdx}`, `docs/blog/2023-02-04-public-release.mdx`, `docs/src/components/Fiddle/themes.ts`, `docs/package.json` (tier B/D). Contoh di docs adalah scene nyata yang bisa dijalankan (Fiddle) — dokumentasi yang dieksekusi, bukan cuplikan mati.

Paket di luar permintaan (hanya terdaftar tier A): `create` (bootstrap), `examples` (contoh docs), `internal` (helper build), `player` (custom element embed).

## Temuan terpenting untuk pipeline kita (di luar catatan lama)

1. **Waktu logis vs waktu fixed** (`Thread.fixed`): endpoint tween/cue bisa jatuh di antara frame sampel; simpan keduanya, verifikasi pose akhir pada tick fixed, jangan klaim frame persis dari detik logis.
2. **Deferred effect & deferred thread callback**: kumpulkan mutasi, terapkan sekali di akhir frame — mencegah layout/label berkedip dan urutan update acak.
3. **Kontrak tipe seragam** (`Type` + symbol + serialisasi + lerp + createSignal): inilah yang membuat `deepLerp`/signal generik bekerja; terapkan ke tipe kita (pose, warna, spacing).
4. **CurveProfile + trim + arc-length**: satu basis untuk draw-on, arrow, dan gerak mengikuti path.
5. **Metadata dekorator di prototipe**: properti animatable dideklarasikan sekali (default/parser/interpolasi), inisialisasi dari props otomatis.
6. **Guardrail loop tak berujung + pesan error edukatif** (`__logs__/infinite-loop.md`): kegagalan naskah scene harus mengajar cara memperbaikinya.
7. **Random ber-seed + rekalkulasi terpisah dari render**: seek/scrub dan render ulang menghasilkan frame identik.

## Tabel cakupan jujur

| Unit | Total terpetakan | Tercakup langsung (tier A) | Tercakup via kutipan (tier B/C) | Belum |
|---|---|---|---|---|
| Paket di `packages/` | 12 | 12 terdaftar; 4 folder dibuka (core, 2d, ui, vite-plugin) | ffmpeg isi terpetakan | folder ffmpeg/e2e/template/docs/create/examples/internal/player belum dibuka (429 untuk 4 yang diminta) |
| Paket diminta tugas | 8 | 4/8 folder | 8/8 peran+sebagian isi | e2e/template/docs isi file |
| Area core diminta | 8 (animation, flow, signals, scenes, threading, tweening, types, utils) | 0 folder src (429) | 6/8 path terpetakan (flow, signals, scenes, threading, tweening, types) | `animation` & `utils` sebagai folder belum terverifikasi |
| Area 2d diminta | 5 (components, curves, partials, decorators, code) | 0 folder src (429) | components + decorators terpetakan di `src/lib/` | curves/partials/code sebagai folder 2d tidak terverifikasi (kemungkinan bukan folder: Curve & Code komponen, partials milik vite-plugin) |
| File source inti | ~95 path terpetakan (core ~55, 2d ~25, vite-plugin ~12, ffmpeg 11, ui/template/docs ~10; termasuk test/config) | **0 file dibuka baris-per-baris** | ~95 path + rentang baris dikutip sumber | semua isi file persisnya |
| Halaman GitHub terbaca penuh | — | repo (267 baris), packages (38), core (38), 2d (28), ui (38), vite-plugin (24) | — | — |
| 429 | 7 permintaan browser.open gagal 429 (ffmpeg, e2e, template, docs, core/src, 2d/src, ui/src) | dicatat, dilanjut via search | — | satu percobaan independen terakhir: lihat catatan di bawah |

Catatan percobaan terakhir dan antrean sisa ada di laporan akhir sesi ini; bila percobaan itu berhasil, baris tabel di atas diperbarui di revisi berikutnya, bukan diklaim retroaktif.

## Antrean sisa (urutan prioritas bila 429 reda)

1. `packages/core/src` folder → verifikasi daftar subfolder persis (animation? utils? decorators?) lalu buka `threading/Thread.ts`, `signals/SignalContext.ts`, `scenes/GeneratorScene.ts`, `flow/loop.ts` baris-per-baris.
2. `packages/2d/src` → `src/lib` folder; verifikasi curves/partials/code; buka `components/Node.ts`, `components/Curve.ts`, `decorators/signal.ts`.
3. Folder `ffmpeg`, `e2e`, `template`, `docs` (isi persis), lalu `ui/src`, `vite-plugin/src`.
4. Paket sisa: `create`, `examples`, `internal`, `player`.

## Pembaruan akhir sesi: 429 reda sebagian, file inti dibuka langsung (tier A)

Setelah tabel di atas ditulis, satu percobaan independen (`vite-plugin/src`) berhasil, lalu beberapa file inti dibuka satu per satu sebelum 429 kembali pada kelanjutan `Node.ts`. Koreksi atas klaim "0 file dibuka":

| Path | Baris terbaca langsung | Temuan terverifikasi |
|---|---|---|
| `packages/vite-plugin/src` (folder) | 30 baris halaman | `partials/`, `globals.d.ts`, `index.ts`, `main.ts`, `openInExplorer.ts`, `plugins.ts`, `utils.ts`, `versions.ts` |
| `packages/vite-plugin/src/partials` (folder) | 34 | `assets/corsProxy/editor/exporter/index/meta/projects/scenes/settings/webgl.ts` — daftar tier C sebelumnya terkonfirmasi + `webgl.ts` |
| `packages/vite-plugin/src/main.ts` | 140/140 | Config: `project` (default `./src/project.ts`, glob), `output` (`./output`), `bufferedAssets` (regex; alasan: file audio terkunci aplikasi lain), `editor` (`@motion-canvas/ui`, kontrak editor.html/styles.css/main.js), `proxy`, `buildForEditor`. Factory mengembalikan array plugin: pengumpul `PLUGIN_OPTIONS` dari plugin lain (`configResolved`, hook `config` bisa mengubah config), lalu meta/settings/scenes/exporter/editor/projects/assets/webgl/corsProxy |
| `packages/core/src/threading/Thread.ts` | 163/163 | `time` adalah signal (durasi <1 frame didukung), `fixed` kelipatan frame; canceled/paused mewarisi ancestor; generator yang dipakai ulang ditolak dengan log + remarks `__logs__/reused-generator.md` lalu diganti `noop()`; `add` menyelaraskan time/fixedTime anak ke induk; `cancel` membersihkan deferred + `runner.return()` + drain queue; impor membuktikan modul `events`, `flow` (`noop`), `signals`, `utils` (`startThread/endThread/useLogger`), `threading/names.ts` |
| `packages/core/src/signals/SignalContext.ts` | 386/386 | `invoke`: tanpa nilai=get, tanpa durasi=set, dengan durasi=antrean tween (`createQueue`: `to/back/wait/run/do`, timing/interpolasi terakhir diingat); getter hanya hitung ulang bila event raised + reactive, error ditangkap & dilog dengan `inspect: owner.key`; setter no-op bila nilai sama; `save()` membekukan nilai computed; `raw()` untuk clone signal; file terkait terverifikasi: `signals/symbols.ts` (DEFAULT), `signals/utils.ts` (`isReactive/unwrap`) |
| `packages/core/src/scenes/GeneratorScene.ts` | 383/383 | State: Initial/AfterTransitionIn/CanTransitionOut/Finished dengan peringatan transisi tak terduga; `recalculate` menjalankan scene sampai bisa transisi keluar untuk mengukur `firstFrame/transitionDuration/duration` lalu cache; `render` mengulang maks 10x sambil mengonsumsi promise dependensi; `next` menangani yield Promisable/Promise/invalid (peringatan); `reset` membuat Random dari `meta.seed` (deterministik) + runner via `threads()`; subfile scenes terverifikasi dari impor: `LifecycleEvents, Random, Scene, SceneMetadata, SceneState, Shaders, Slides, Sounds, Threadable, Variables, timeEvents`; modul core `decorators` (`decorate/threadable`) terverifikasi |
| `packages/core/src/flow/loop.ts` | 94/94 | Loop tak berujung di thread utama (`useThread().parent === null`) = error log + remarks `__logs__/infinite-loop.md` + return; factory membuat generator baru tiap iterasi; factory boleh return void → `yield` satu frame |
| `packages/core/src/tweening/tween.ts` | 29/29 | Bukti persis waktu logis vs fixed: `while (endTime > thread.fixed)` callback progres dari `fixed`, sesudahnya `thread.time(endTime)` (logis persis) + `onProgress(1, seconds)` + `onEnd` |
| `packages/2d/src/lib/components/Node.ts` | ~1–479/1000 (429 pada kelanjutan) | Impor membuktikan `2d/src/lib/partials/` ada (`Filter`, `partials/ShaderConfig.ts`), `decorators/filtersSignal.ts`, `decorators/spacingSignal.ts`, `scenes/useScene2D.ts`, `components/View2D.ts`, `components/types.ts`; dekorator: `nodeName, cloneable, colorSignal, computed, getPropertiesOf, initial, initializeSignals, inspectable, nodeName, parser, signal, vector2Signal, wrapper`; NodeProps semua `SignalValue`; `absolutePosition/absoluteRotation/absoluteScale` adalah signal wrapper yang mengonversi world↔local (pin/follow node lain); cache/cachePadding/composite/shaders sebagai props |

Koreksi cakupan akhir: file source dibuka baris-per-baris **6 file penuh** (main, Thread, SignalContext, GeneratorScene, loop, tween) + Node sebagian ~479/1000 dari ~95 path terpetakan; folder tier A bertambah vite-plugin/src + partials. Area 2d `partials` terverifikasi ada di `src/lib/partials` (bukan hanya vite-plugin); `curves`/`code` sebagai folder 2d tetap belum terverifikasi. Sisa antrean tidak berubah, ditambah kelanjutan Node.ts baris 480–1000 dan file inti berikutnya: `signals/DependencyContext.ts`, `threading/threads.ts`, `tweening/spring.ts`, `types/Vector.ts`, `2d decorators/signal.ts`, `2d components/Curve.ts`.

## Pembaruan antrean sesi lanjutan (2026-12-21, tier A kecuali disebut lain)

Metode sama: hanya `browser.open`/`browser.search`, tanpa instal/clone/script/WASM. Dua permintaan kena 429 sesi ini dan **tidak diulang dalam sesi yang sama**: `packages/2d/src/lib/decorators/signal.ts` dan folder `packages/ffmpeg`. Keduanya tetap antrean persis (lihat bawah). Jeda + pindah folder lain berhasil untuk sisanya.

### core/src listing — verifikasi subfolder tuntas
14 subfolder: `app, decorators, events, flow, media, meta, plugin, scenes, signals, threading, transitions, tweening, types, utils` + `globals.d.ts, index.ts, vite-env.d.ts`. **Tidak ada folder `animation`**; `utils` dan `decorators` terverifikasi ada. Koreksi tabel lama: area core diminta 7/8 folder nyata (animation memang bukan folder).

### File inti core dibuka penuh
| Path | Baris file | Temuan terverifikasi |
|---|---|---|
| `core/src/signals/DependencyContext.ts` | 126/126 | Stack+set koleksi statis; `collectPromise` menyimpan stack trace + owner, promise selesai → `markDirty`; `consumePromises` snapshot lalu filter; `startCollecting` menolak dependensi sirkular dengan `DetailedError` edukatif; `collect()` mendaftarkan event signal yang dibaca ke konteks teratas; `toPromise()` loop konsumsi promise → invoke sampai tidak ada promise baru. Pelajaran: deteksi siklus + stack asal wajib di signal kita; async dependency = gerbang aset sebelum frame pertama |
| `core/src/threading/threads.ts` | 115/115 | Scope konkuren: queue LIFO (`pop`), yield generator → thread anak + induk & anak sama-sama di-queue ulang; yield nilai (promise/promisable) → `thread.value = yield value`; yield void → `update(dt)` + `drain` tugas spawn (unshift = urutan spawn dipertahankan) lalu `runDeferred` untuk semua thread selamat, baru `yield` frame. Callback root untuk debug; `setTaskName(root,'root')`. Pelajaran: urutan step+drain+deferred tetap = determinisme; spawn tidak langsung jalan di tengah frame |
| `core/src/tweening/spring.ts` | 168/168 | Hooke `F=-kx-cv`, integrasi semi-implicit Euler substep tetap 120 Hz sampai `thread.fixed`, langkah terakhir dipotong persis ke fixed; settle bila \|posisi-target\| dan \|velocity\| < toleransi (default 0,001) lalu `thread.time(simulationTime)`; validasi mass>0, stiffness/damping ≥0 via logger (return, bukan throw); default mass 0,05/stiffness 10/damping 0,5; preset terverifikasi persis: Beat(0,13/5,7/1,2/v10), Plop(0,2/20/0,68), Bounce(0,08/4,75/0,05), Swing(0,39/19,85/2,82), Jump(0,04/10/0,7/v8), Strike(0,03/20/0,9/v4,8), Smooth(0,16/15,35/1,88). Pelajaran: substep tetap 120 Hz = spring sama di fps berapa pun; initialVelocity untuk hentakan (Strike/Jump/Beat) |
| `core/src/types/Vector.ts` | 556/556 | `PossibleVector2` = {x,y}\|{width,height}\|skalar\|[x,y]\|undefined, dinormalisasi konstruktor; konstanta arah/origin (y ke bawah: up=(0,-1) via top, down=(0,1)); `createSignal` compound x/y; lerp per-sumbu (t bisa Vector2), arcLerp (ratio default ctg), polarLerp (sudut+magnitudo, arah putar eksplisit, origin); fromOrigin bitmask Direction; getter width/height alias x/y, safe (NaN→0), perpendicular; transformAsPoint vs transform (tanpa translasi); rotate via Matrix2D; toSymbol/serialize/toUniform/exactlyEquals/equals(EPSILON)/iterator. Pelajaran: polarLerp untuk orbit kamera/ayunan; `safe` anti-NaN merambat ke render |

### 2d: Node kelanjutan + Curve
| Path | Cakupan | Temuan |
|---|---|---|
| `2d/src/lib/components/Node.ts` | halaman baris 480–1474 (akhir halaman; file bernomor 1–1000 di header) | zIndex/cache/cachePadding(spacing)/composite+compositeOperation (tween operasi komposit via signal override 0→1)/opacity clamp parser/absoluteOpacity computed perkalian ancestor/filters/shadow/shaders parser; children signal dengan spawn reaktif vs statis, sortedChildren by zIndex (sort stabil, sign saja); konstruktor: useScene2D, creationStack, initializeSignals, peringatan spawner deprecated; matriks computed localToWorld/worldToLocal/worldToParent/parentToWorld/localToParent (translate→rotate→scale→skew DOMMatrix), compositeRoot/compositeToWorld/compositeToLocal; add/insert/remove/move/moveUp/Down/ToTop/ToBottom/moveTo/moveBelow/moveAbove (validasi parent sama + log error), reparent menjaga transform absolut, removeChildren. Catatan jujur: halaman berakhir di `removeChildren` tanpa kurung penutup kelas dan impor `all/easeInOutCubic` + `stateStack` belum terpakai di bagian terbaca — kemungkinan ekstraksi halaman terpotong di 1000 baris file; sisa Node sesudah itu belum terverifikasi |
| `2d/src/lib/components/Curve.ts` | 455/455 | **Impor membuktikan folder `2d/src/lib/curves/` ada**: `CurveDrawingInfo, CurvePoint, CurveProfile, getPointAtDistance` (koreksi catatan lama yang bilang curves belum terverifikasi). Signal closed/start/startOffset/startArrow/end/endOffset/endArrow/arrowSize(24); abstrak `profile()`+`childrenBBox()`; percentage↔distance menghormati offset piksel; base/offset/visible arcLength, completion; `curveDrawingInfo` computed: swap start>end, arrow memakan separuh arrowSize di tiap ujung, jalan segmen profile, clamp relatif per segmen, subpath bila canHaveSubpath & titik tak menyambung, closePath hanya bila closed dan semua trim masih initial; getPointAtPercentage/Distance; cache BBox diperluas arrow/lineWidth; `requiresProfile()` = optimasi: profile hanya dibangun bila trim/arrow non-initial (cek `isInitial()`), selain itu gambar langsung; drawArrows segitiga dari tangent+normal, fill warna stroke |
| `2d/src/lib/decorators/signal.ts` | **429, belum dibuka** | Tetap tier C dari sesi lalu |

### Folder paket antrean
| Paket | Listing tier A | File kunci terbaca | Temuan |
|---|---|---|---|
| `ffmpeg` | **429, belum** | — | Isi tetap tier B sesi lalu (client/server) |
| `e2e` | root (`src/, tests/, package.json, tsconfig.json, vite.config.ts`), `src/` (`__image_snapshots__/, app.ts, global.d.ts, rendering.test.ts`), `tests/` (`scenes/, motion-canvas.d.ts, project.meta, project.ts`), `tests/scenes/` (circle/rect .tsx+.meta) | `src/rendering.test.ts` 49/49 | Vitest + jest-image-snapshot (bukan Playwright langsung di file ini): start app, klik `#render`, tunggu `data-rendering` hilang, snapshot `output/project/<scene>/000000.png` per scene. Pelajaran: visual regression cukup frame pertama per scene + nama snapshot = nama folder; tiru untuk grid QA kita. Isi file kecil (package.json 21 baris, vite.config 15, project.ts 8) tidak terekstrak browser |
| `template` | root (`src/, package.json, tsconfig.json, tsdoc.json, vite.config.ts`), `src/` (`scenes/, motion-canvas.d.ts, project.meta, project.ts`), `src/scenes/` (example.tsx+.meta) | `vite.config.ts` 50/50 | Alias semua paket ke source (`core→core/src`, `2d→2d/src/lib`, `ui→ui/src/main.tsx`, `ffmpeg/lib/client→ffmpeg/client`), plugin markdown internal + preact (hanya ui/editor tsx) + motionCanvas `buildForEditor:true` + ffmpeg dari `../ffmpeg/server` relatif; build minify false. Pelajaran: dev monorepo tanpa build per paket via alias |
| `docs` | root listing **terpotong ekstraksi** (hanya `release-blog-generator.js` tampil); `docs/docs/` terverifikasi (`advanced/, components/, getting-started/, migration/, intro.md`) | `docusaurus.config.js` 202/202 | Docusaurus: onBrokenLinks/MarkdownLinks `throw`, mermaid, dark default, Algolia, prism glsl + magic comments, plugin lokal `./typedoc`, `./bundle`, `./editor` (contoh Random/Quickstart/Logging/Presentation), docs exclude api md hasil typedoc, editUrl ke GitHub. Pelajaran: link rusak = build gagal; API docs digenerate, bukan ditulis |
| `create` | root (`template-2d-js/, template-2d-ts/, CHANGELOG.md, index.js, package.json`) | `index.js` 270/270 | Scaffolder prompts: nama (validasi npm), path (harus kosong), bahasa ts/js, plugin render (core wajib/disabled-selected, ffmpeg terpilih default, versi ^1.1.0); salin template, rename gitignore/.gitkeep dibuang, generate vite.config dari tabel PLUGINS, cloneVersions menyelaraskan versi @motion-canvas dari manifest sendiri, deteksi package manager dari user-agent. Pelajaran: config digenerate dari tabel deklaratif, versi satu sumber |
| `examples` | root (`assets/, src/, package.json, tsconfig.json, vite.config.ts`); `src/` 21 proyek .ts+.meta (code, layout, logging, media, node-signal, positioning, presentation, quickstart, random, tex, transitions, tweening-*) + `components/`, `scenes/` | `vite.config.ts` 41/41 | Semua contoh didaftarkan sebagai project motionCanvas, build output ke `../docs/static/examples` entry `[name].js` — contoh docs adalah build nyata paket ini. quickstart.ts 7 baris tidak terekstrak |
| `internal` | root (`common/, rollup/, transformers/, vite/, index.d.ts, package.json`); tiap subfolder 1 file: `common/marked.js`, `rollup/typescript.mjs`, `transformers/markdown-literals.js`, `vite/markdown-literals.js` | file kecil tidak terekstrak (markdown-literals 10 baris, index.d.ts 4) | Helper build bersama: markdown literals untuk vite+transformer TS, marked, rollup typescript. Dipakai template via `@motion-canvas/internal/vite/markdown-literals` |
| `player` | root (`src/, types/, CHANGELOG.md, index.html, package.json, tsconfig, tsdoc, vite.config.ts`); `src/` (`global.d.ts, main.ts, styles.scss, template.html`) | `src/main.ts` 263/263 | Custom element `motion-canvas-player` shadow DOM: atribut src/quality/width/height/auto/variables(JSON); state Initial/Loading/Ready/Error; auto=hover untuk play saat hover; dynamic import project dengan jeda loading 200ms (`Promise.any`), AbortController untuk ganti src; Player+Stage dari core, render current+previous scene; klik toggle + animasi tombol WAAPI; overlay sembunyi setelah mouse diam 2 dtk. Pelajaran: embed player = web component tipis di atas Player/Stage core |
| `ui/src` | listing: `components/, contexts/, hooks/, img/, plugin/, signals/, utils/` + `Editor.tsx, ProjectSelection.tsx, main.tsx` + scss/d.ts | — (hanya listing diminta) | Editor Preact terstruktur per peran; isi subfolder belum dibuka |

### Cakupan jujur diperbarui
- Folder paket tier A sekarang: core, 2d, ui, vite-plugin (+src+partials), e2e (+src/tests/scenes), template (+src/scenes), create, examples (+src), internal (+4 subfolder), player (+src), ui/src, core/src. **Belum: folder ffmpeg (429), root docs listing utuh (ekstraksi terpotong)**.
- File source dibuka penuh kumulatif: 6 sesi lalu + 11 sesi ini (DependencyContext, threads, spring, Vector, Curve, rendering.test, template/vite.config, docusaurus.config, create/index, examples/vite.config, player/main) = **17 file penuh** + Node.ts halaman 0–1474 (kemungkinan terpotong ekstraksi, lihat catatan).
- File kecil (<~25 baris) berulang tidak terekstrak isinya oleh browser.open (hanya metadata baris/byte): e2e package/vite/project, examples quickstart, internal markdown-literals/index.d.ts. Dicatat sebagai belum terbaca isinya.
- Koreksi fakta lama: folder `animation` di core **tidak ada**; folder `curves` di 2d **ada** (`src/lib/curves/`); e2e memakai Vitest+jest-image-snapshot di file tesnya.

### Sisa antrean persis
1. `packages/ffmpeg` listing + file kunci (429 sesi ini, jangan ulang dalam sesi yang sama; sesi berikut).
2. `packages/2d/src/lib/decorators/signal.ts` (429 sesi ini; sesi berikut).
3. Root `packages/docs` listing utuh (ekstraksi terpotong) + subfolder `blog/`, `src/`, `config/`, `static/` bila perlu.
4. Kelanjutan `Node.ts` sesudah `removeChildren` bila file memang >1000 baris (verifikasi total baris).
5. Isi file kecil yang tidak terekstrak: e2e `package.json`/`vite.config.ts`/`tests/project.ts`, examples `src/quickstart.ts`, internal `vite/markdown-literals.js`+`index.d.ts`.
6. Di luar antrean tugas ini (belum dibuka): isi `ui/src/*`, `2d/src/lib/curves/*`, `core/src/utils/*`, `core/src/decorators/*`.

## Ronde 2 (2026-12-21): Raw GitHub + API listing, tutup antrean

Metode: hanya `browser.open` ke `raw.githubusercontent.com/.../main/...` (file ter-render penuh; nomor baris render kira-kira 2× baris file karena baris kosong disisipkan ekstraksi) dan `api.github.com/.../contents/...` untuk listing folder (JSON satu baris, dilanjut `line_start=1` bila terpotong). Tanpa instal/clone/script/WASM. 429 terjadi 5× ronde ini (Node.ts kelanjutan, e2e/package.json, ui/src listing ulang, ui/src/main.tsx, ui/src/plugin/makeEditorPlugin.ts); jeda 15–45 dtk + pindah folder membuat permintaan independen berikutnya berhasil, file yang kena 429 **tidak diulang dalam ronde ini** dan tetap antrean persis di bawah.

### ffmpeg — listing + file kunci tuntas
- Listing tier A: root `CHANGELOG.md, client/, package.json, server/, tsdoc.json`; `client/` = `FFmpegExporterClient.ts, global.d.ts, index.ts, tsconfig.json`; `server/` = `FFmpegBridge.ts, FFmpegExporterServer.ts, ImageStream.ts, global.d.ts, index.ts, tsconfig.json`.
- `client/FFmpegExporterClient.ts` penuh: meta `fastStart=true, includeAudio (disable bila project tanpa audio), audioSampleRate=48000`; `EXPORT_FRAME_LIMIT=256` frame konkuren, polling 1000 ms (backpressure kasar); frame dikirim raw RGBA `getImageData` via POST octet-stream `/ffmpeg/handleFrame`, metode lain via WebSocket HMR `motion-canvas/ffmpeg` + ack `motion-canvas/ffmpeg-ack`; error frame disimpan lalu dilempar di frame/stop berikutnya; hanya bisa lokal (`import.meta.hot` wajib). Pelajaran: backpressure + error-latching untuk pipe render kita; jangan kirim PNG bila raw RGBA cukup.
- `server/FFmpegExporterServer.ts` penuh: `ffmpeg-ffprobe-static` + `fluent-ffmpeg`; input `rawvideo rgba` fps proyek; per-sound: `-ss` trim (offset negatif menggeser trim × playbackRate), filter `atrim→aresample→volume(gain dB)→asetrate+aresample (rate≠1)→adelay (offset>0)`, lalu `amix inputs=N dropout_transition=0 normalize=0`, map `0:v + [a]`; output mp4 `yuv420p`, `-t duration/fps`, faststart opsional; `end(result=1)` = kill SIGKILL. Pelajaran: `normalize=0` wajib agar mixing narator tidak mengecil sendiri; durasi output dipatok `-t`, bukan percaya stream.
- `server/FFmpegBridge.ts` penuh: middleware `/ffmpeg` (res.end dulu, lalu proses) + WS; `start` membuat proses, metode lain divalidasi `method in process`, `end` mengosongkan proses. `server/ImageStream.ts` penuh: antrean frame `Uint8Array(w*h*4)`, `_read` hanya push frame `finished`, item `end` push null — urutan frame terjaga walau POST konkuren. Pelajaran: antrean finished-flag = pola pipe aman kita.
- `package.json` penuh: `@motion-canvas/ffmpeg` 3.17.2, **lisensi GPLv3** (beda dari MIT repo), deps `ffmpeg-ffprobe-static ^6.1.1-rc.5` (biner terunduh — tetap butuh persetujuan eksplisit pengguna), `fluent-ffmpeg`.

### 2d decorators/signal.ts — penuh
`PropertyMetadata` (default/interpolation/parser/getter/setter/tweener/cloneable/inspectable/compound) disimpan di `Symbol.for('@motion-canvas/2d/decorators/properties')`; `getPropertyMetaOrCreate` menyalin metadata warisan prototipe (copy-on-write per subclass, FIXME: metadata tidak diwarisi sempurna); `initializeSignals`: reset semua signal lalu terapkan props + compoundEntries (`positionX`→`position.x`); `@signal` mendaftarkan initializer: initial dari `@initial` atau metode `getDefault<Name>`, interpolasi default `deepLerp`, parser terikat instance, ekstensi via `makeSignalExtensions` (impor membuktikan `2d/src/lib/utils/makeSignalExtensions.ts` + `decorators/initializers.ts`); `@initial/@interpolation/@parser/@wrapper/@cloneable/@inspectable` semuanya error-log bila `@signal` belum ada (urutan dekorator wajib, pesan menyebut nama properti). `@wrapper(Kelas)` = parser `new Kelas(raw)` + interpolasi `Kelas.lerp` bila ada. Pelajaran: tabel definisi properti JS murni kita harus punya copy-on-write warisan + validasi urutan dengan pesan bernama.

### docs root listing utuh
17 entri: `.gitignore, babel.config.js, blog/, bundle.js, config/, docs/, docusaurus.config.js, editor.js, package.json, release-blog-generator.js, sidebars.js, src/, static/, tsconfig.json, tsdoc.json, typedoc-standalone.js, typedoc.js`. Isi subfolder blog/src/config/static belum dibuka.

### File kecil via Raw — 5/6 tuntas
- `examples/src/quickstart.ts`: `makeProject({scenes:[scene]})`, scene diimpor `./scenes/quickstart?scene` (suffix `?scene` vite-plugin).
- `e2e/vite.config.ts`: plugin motionCanvas project `./tests/project.ts`, `testTimeout 60000`. `e2e/tests/project.ts`: scenes circle+rect via `?scene`.
- `internal/vite/markdown-literals.js`: transform `.md` → `export default JSON.stringify(marked.parse(code))`. `internal/index.d.ts`: deklarasi modul `*.md` string. Jadi `__logs__/*.md` diimpor sebagai HTML string hasil marked saat build.
- `e2e/package.json`: **429, belum terbaca**.

### curves / utils / decorators core / ui — listing + file kunci
- `2d/src/lib/curves/` 21 file: ArcSegment, CircleSegment, CubicBezierSegment, CurveDrawingInfo, CurvePoint, CurveProfile, KnotInfo, LineSegment, Polynomial, Polynomial2D, PolynomialSegment, QuadBezierSegment, Segment, UniformPolynomialCurveSampler, createCurveProfileLerp, getBezierSplineProfile, getCircleProfile, getPathProfile, getPointAtDistance, getPolylineProfile (+test), getRectProfile, index. Terbaca penuh: `Segment.ts` (abstrak: points/draw(start,end,move)→[titik awal,akhir]/getPoint(distance)/arcLength), `getPointAtDistance.ts` (clamp jarak, jalan segmen akumulasi arcLength, fallback zero/up), `PolynomialSegment.ts` (sampler uniform untuk jarak→t, trim = split dua kali di t hasil konversi jarak, tangent dari turunan ternormalisasi, normal=perpendicular). Pelajaran: trim berbasis jarak busur, bukan t mentah — kecepatan draw-on konstan.
- `core/src/utils/` 28 entri: DetailedError, ExperimentalError, Semaphore, `__logs__/`, beginSlide, capitalize, createRef, createRefArray, createRefMap, debug (+test), deprecate, errorToLog, experimentalLog, getContext, index, math, proxyUtils (+test), range (+test), useContext, useDuration, usePlayback, useRandom, useScene, useThread, useTime. Terbaca penuh: `createRef.ts` (ref = fungsi get/set satu argumen, `makeRef` menulis ke properti objek, `makeRefs` untuk refs komponen), `range.ts` (overload 1/2/3 argumen, step default ±1, panjang `ceil((to-from)/step)`), `useRandom.ts` (seed tetap vs seed+meta.seed scene; tanpa seed = random scene), `proxyUtils.ts` (viaProxy: hanya host remote di allow-list yang di-rewrite ke `/cors-proxy/<encoded>`, allow-list kosong = semua, cache parse env, `useLogger` ternyata dari `useScene.ts`).
- `core/src/decorators/` 5 file: decorate, deprecated, index, lazy, threadable. Terbaca penuh: `threadable.ts` (menandai `prototype.threadable=true` + nama kustom untuk debug thread), `lazy.ts` (getter sekali-inisialisasi, untuk properti statis butuh DOM, read-only).
- `ui/src/components/` 14 subfolder: animations, console, controls, fields, footer, icons, layout, meta, playback, presentation, sidebar, tabs, timeline, viewport. Isi file ui belum terbaca ronde ini (main.tsx + makeEditorPlugin.ts 429).

### Cakupan jujur ronde 2
- File dibuka penuh ronde ini: **20** (ffmpeg 5, signal.ts 1, file kecil 5, curves 3, utils 4, decorators core 2). Kumulatif file penuh: 17 + 20 = **37** + Node.ts sebagian (halaman lama 0–1474).
- Listing tier A baru: ffmpeg root/client/server, docs root utuh, curves, core utils, core decorators, ui/src/components.
- Antrean lama tertutup: ffmpeg, signal.ts, docs root, 5/6 file kecil. Belum tertutup: Node.ts kelanjutan, e2e/package.json.

### Sisa antrean persis (ronde 3)
1. `packages/2d/src/lib/components/Node.ts` sesudah `removeChildren` via Raw + `line_start` besar (429 ronde 2; verifikasi total baris + metode sesudahnya, mis. clone/dispose bila ada).
2. `packages/e2e/package.json` via Raw (429 ronde 2).
3. `packages/ui/src/main.tsx` + `packages/ui/src/plugin/makeEditorPlugin.ts` via Raw (429 ronde 2); lalu isi `ui/src/{contexts,hooks,signals,utils}` listing + file kunci, dan subfolder components (timeline/viewport/playback prioritas).
4. curves sisa 18 file (prioritas: Polynomial, UniformPolynomialCurveSampler, createCurveProfileLerp, getPathProfile, ArcSegment); utils sisa (useScene/useThread/useTime/math/Semaphore/DetailedError); decorators core sisa (decorate/deprecated/index).
5. docs subfolder `blog/ src/ config/ static/` listing bila perlu.

## Ronde 3 (2026-12-21): tutup sisa Node/e2e/ui/curves/utils/decorators

Metode: hanya `browser.open` ke Raw GitHub (`raw.githubusercontent.com/.../main/...`, `line_start` besar untuk Node) + `api.github.com/.../contents/...` untuk listing. Tanpa instal/clone/script repo/WASM (jeda antar-permintaan memakai `sleep` lokal). 429 terjadi 3× dan file itu **tidak diulang dalam ronde ini**: `ui/src/signals/storedSignal.ts`, listing `ui/src/components/timeline`, `2d/src/lib/curves/getBezierSplineProfile.ts`.

### Node.ts — tuntas sampai akhir file
Raw total 3708 baris render (≈1854 baris file; render ≈2× karena baris kosong ekstraksi). Dibaca render 1900–3708, mulai tepat sesudah `removeChildren`: `peekChildren` (tanpa efek samping/dependensi/spawn, untuk debug), `findAll/findFirst/findLast` (DFS iteratif queue terbalik), `findAncestor`, `childAs/childrenAs/parentAs`, `dispose` (unregister + dispose semua signal + rekursif anak; dipanggil otomatis saat scene refresh walau tak terpasang), tiga rasa clone — `clone` (raw non-initial saja, children rekursif; children reaktif diteruskan apa adanya), `snapshotClone` (nilai terhitung saat itu via `getState`), `reactiveClone` (props = `() => signal()`), `instantiate`, `spawnChildren` (reparent anak dari induk lama, anak lama tak terpakai di-`parent(null)`, kunci `key`), `requiresCache` (cache/opacity<1/composite/filter/shadow/shader), cache canvas computed + `cacheBBox/fullCacheBBox/worldSpaceCacheBBox` (bbox anak ditransformasi, expand blur+shadow, interseksi view, `pixelPerfect.expand(2)`), `setupDrawFromCache/renderFromSource` (compositeOverride digambar dua kali: operasi komposit lalu source-over ber-alpha), `shaderCanvas` (uniform number/Vector/`toUniform`/array 1–4, setup/teardown, matriks kamera cache↔world), `render` (skip bila absoluteOpacity≤0; cache+shader atau draw langsung), `drawOverlay` (kotak putih cacheBBox + biru getCacheBBox, ruang layar), `hit` (anak terakhir dulu), `collectAsyncResources/toPromise` (loop konsumsi promise dependensi sampai habis — gerbang aset), `getState/applyState/save/restore` (state stack; applyState berdurasi = `all(...tween)` default easeInOutCubic), iterator properti. Diakhiri `Node.prototype.isClass = true`.
- **Bug kandidat terverifikasi baca**: (1) `applyState` tanpa durasi menerapkan nilai seketika lalu **tetap jatuh** ke loop tween dengan `duration!` undefined (tidak ada `return`/`else`); `restore()` tanpa durasi mewarisi perilaku ini. (2) `shaderCanvas` menulis uniform frame sebagai `gl.uniform1i(UNIFORM_TIME, scene.playback.frame)` — lokasi yang sama dengan uniform waktu float sebelumnya, menimpanya; hampir pasti maksudnya konstanta uniform frame lain.
- Pelajaran: tiga rasa clone (raw/snapshot/reactive) + save/restore state stack adalah pola pose karakter kita; `peekChildren` vs `children` = baca debug tanpa mengotori dependensi.

### e2e/package.json — tuntas
`@motion-canvas/e2e` private 0.0.0, module; scripts `dev: vite`, `test: vitest`; deps `@motion-canvas/2d+core *`, `jest-image-snapshot ^6.2.0`, `playwright ^1.46.1`, `vitest ^0.34.6`; devDeps ui+vite-plugin. Jadi Playwright memang dipakai (di `src/app.ts` yang belum dibaca), Vitest hanya runner-nya. Antrean file kecil lama kini tertutup semua.

### ui — main, plugin, contexts/hooks/signals/utils, components kunci
- `ui/src/main.tsx` penuh: `editor(project)` — logger proyek diteruskan ke console, peringatan hook eksperimental plugin non-`@motion-canvas` (tabs/provider/previewOverlay/presenterOverlay/inspectors/shortcuts) bila `experimentalFeatures` mati, buat Renderer+Presenter+Player dan panggil hook plugin masing-masing, tema CSS var dari settings appearance, query `?present`/`?render` langsung jalan, state+frame Player dipersist localStorage per nama proyek, meta berubah → `player.configure`, render Preact `ApplicationProvider>PanelsProvider>ShortcutsProvider>Editor`, GridPlugin selalu disisipkan pertama. `index(projects)` = ProjectSelection. Re-ekspor publik: animations/controls/fields/icons/layout/meta/tabs/contexts/hooks/plugin/signals/utils.
- `ui/src/plugin/makeEditorPlugin.ts` penuh: normalisasi objek-atau-factory jadi factory; contoh di doc-nya salah tulis `makePlugin` (bukan `makeEditorPlugin`) — bug dokumentasi kecil.
- Listing tier A: `contexts/` 6 file (application, index, panels, shortcuts 11,1 KB, timeline, viewport); `hooks/` 18 file (index, useClickOutside, useCurrentFrame, useDuration, useFormattedNumber, useHover, usePlayerState, usePlayerTime, usePresenterState, useReducedMotion, useRendererState, useScenes, useSettings, useSize, useStateChange, useStorage, useSubscribable, useViewportMatrix); `signals/` 5 (EditorPanel, index, labelClip, projectName, storedSignal); `utils/` 10 (LoggerManager, clamp, compareVersions, formatDuration, index, localStorage, mouse, openOutputPath, sourceMaps 4,8 KB, withLoader); `components/viewport/` 11 (ColorPicker, Coordinates, EditorPreview, Inspector, OverlayCanvas, PreviewStage, StageView, Timestamp, Viewport, index, scss); `components/playback/` 6 (CurrentTime, Framerate, PlaybackControls, PlaybackProgress, index, scss). Listing `components/timeline/` 429.
- Terbaca penuh: `contexts/application.tsx` (Application = project/player/renderer/presenter/meta/settings/plugins + LoggerManager + signal inspection; provider plugin dibungkus berurutan via reduce; log dibersihkan saat player recalculated), `contexts/timeline.tsx` (TimelineState: viewLength/offset/first-lastVisibleFrame+Time/density pangkat-dua/segmentDensity + 8 fungsi konversi frame↔detik↔piksel↔persen↔pointer; default identitas), `contexts/viewport.ts` (x/y/rect/zoom/grid/resolutionScale), `hooks/useSubscribable.ts` (jembatan event core→Preact: subscribe di useEffect, unsubscribe = return subscribe; versi value menyimpan current), `hooks/useViewportMatrix.ts` (matriks overlay→scene: translate tengah+pan, scale zoom/resolutionScale, offset -size/2 — gizmo tetap tajam saat zoom), `utils/localStorage.ts` (getItem/setItem JSON; catatan: kunci hilang → `JSON.parse(null)` = `null`, **bukan** initial — initial hanya untuk JSON rusak), `components/viewport/EditorPreview.tsx` (zoom-to-fit/pan drag tengah-atau-shift/wheel zoom ke pointer dengan rasio 0,1, state persist useStorage, drawHook overlay dari plugin, highlight 300 ms saat recalculated, pixelated bila zoom>1), `components/playback/PlaybackControls.tsx` (speed 0,25–2, volume/mute, frame stepping, seek Infinity untuk akhir, loop, framerate, snapshot = `renderer.renderFrame` pada waktu player).
- Pelajaran: editor = cangkang tipis; semua keadaan hidup di Player/Renderer/Presenter core + meta. Konversi timeline dipusatkan satu objek state agar komponen timeline tidak menghitung sendiri-sendiri.

### curves — 19 file ronde ini, sisa 1
Terbaca penuh: Polynomial, UniformPolynomialCurveSampler, createCurveProfileLerp, getPathProfile, ArcSegment, CurveProfile, CurvePoint, CurveDrawingInfo, LineSegment, Polynomial2D, CubicBezierSegment, QuadBezierSegment, CircleSegment, getPolylineProfile (+test), getRectProfile, getCircleProfile, KnotInfo, index.
- `Polynomial` (dari Mathfs Freya Holmér): kubik c0..c3, differentiate/eval/split/roots (kubik depressed trig/hiperbolik, kuadratik, linear), localExtrema, outputRange01. **Bug kandidat**: `split(u)` bagian post memakai konstanta `this.eval(0)` padahal seharusnya `eval(u)`; `solveCubicRoots` memetakan `a=c0,b=c1,c=c2,d=c3` terbalik dari konvensi a=c3… sehingga rumus depressed-nya patut dicurigai (belum diuji jalan — hanya baca).
- `UniformPolynomialCurveSampler`: reparametrisasi arc-length via 20 sampel jarak kumulatif (default), `distanceToT` remap linear antar-sampel, ujung dipatok persis arcLength. Pelajaran: 20 sampel cukup untuk kecepatan draw-on konstan; naikkan hanya bila kurva ekstrem.
- `createCurveProfileLerp` (basis kute.js svgMorph): kurva→poligon (eksak bila semua LineSegment, selain itu sampling arc-length + normalisasi arah via tanda luas), samakan jumlah titik (addPoints merata per panjang), rotatePolygon meminimalkan jumlah kuadrat jarak (terbuka: coba reverse; tertutup: coba semua offset), subpath diseimbangkan dengan segmen titik, presisi 5, rounding 4 desimal, hasil akhir polyline profile per progres. Pelajaran morph bentuk kita: samakan titik + putar offset minimum = morph tidak memuntir.
- `getPathProfile`: parser SVG path lengkap m/l/h/v/q/t/c/s/a/z, relatif/absolut, refleksi control point untuk t/s, `minSin` dari sudut antar-segmen (untuk ketebalan join). `ArcSegment`: konversi endpoint→center SVG, panjang+bbox dari elemen SVG tersembunyi (`getTotalLength/getBBox`, lazy static), draw via `context.ellipse`. **Bug kandidat**: radius diskalakan pada parameter `radius` (mutasi argumen pemanggil) sedangkan `this.radius` salinan abs tidak ikut diskalakan — draw/length bisa tak konsisten bila L>1.
- Segment lain: Line (tangent sengaja tak konsisten — `CurvePoint.tangent` resmi deprecated, pakai `normal.flipped.perpendicular`; draw mengembalikan tangent ujung berbeda), Circle (angle dari dot, tangent/normal tertukar tergantung counter), Cubic/Quad Bezier (konversi koefisien polinomial + split de Casteljau + panjang via SVG `getTotalLength` — browser yang menghitung), Polynomial2D (x/y Polynomial, bounds ketat dari extrema), getPolylineProfile (sudut membulat radius aman = min(radius, tan(θ/2)·sisi·½), closed dimulai dari titik tengah), getRectProfile (radius per sudut Spacing + smooth corner Bezier sharpness vs CircleSegment), getCircleProfile (dua ArcSegment setengah + garis pusat bila closed; **bug kandidat**: `small = |fromAngle-toAngle| <= 180` membandingkan radian dengan 180), KnotInfo (position+handle+auto), index (ArcSegment/PolynomialSegment/Uniform/createCurveProfileLerp/getPathProfile **tidak** diekspor — internal). Test polyline hanya 1 kasus arcLength 400.
- Hitung ulang jujur: folder curves berisi 23 file (termasuk test+index), bukan 21 seperti catatan ronde 2. Terbaca kumulatif 22/23; sisa persis `getBezierSplineProfile.ts` (429 ronde ini).

### core utils sisa — 6/6 tuntas
`useScene.ts` (stack scene, start/end wajib berurutan atau throw, `useLogger` fallback console, `finishScene`), `useThread.ts` (stack thread, DetailedError edukatif bila di luar generator), `useTime.ts` (`thread.time()` = waktu logis termasuk offset waitFor, beda dari waktu fixed/frame), `math.ts` (hanya RAD2DEG/DEG2RAD — clamp/remap bukan di sini), `Semaphore.ts` (kapasitas 1, acquire loop await current; catatan: release membangunkan semua penunggu, yang kalah loop lagi — adil tidak dijamin), `DetailedError.ts` (message+remarks+object+durationMs+inspect, dua bentuk konstruktor).

### core decorators sisa — 3/3 tuntas
`decorate.ts` (terapkan MethodDecorator ke fungsi lepas via objek pembungkus `{[fn.name]: fn}`, urutan terbalik; tidak mengembalikan apa pun — hanya berguna untuk dekorator efek-samping seperti threadable), `deprecated.ts` (bungkus value/get/set dengan `deprecate`, nama `Class.method()`), `index.ts` (ekspor decorate/lazy/threadable; **deprecated tidak diekspor** — internal).

### Cakupan jujur ronde 3
- File dibuka penuh ronde ini: **40** (Node ekor 1, e2e package 1, ui 10, curves 19, core utils 6, core decorators 3). Kumulatif file penuh: 37 + 40 = **77**, dan Node.ts kini tuntas ujung-ke-ujung (awal dari ronde sebelumnya + ekor ronde ini).
- Listing tier A baru: ui contexts/hooks/signals/utils + components viewport/playback (6 listing).
- 429 ronde ini: 3 (storedSignal, listing components/timeline, getBezierSplineProfile) — tidak diulang dalam ronde yang sama.
- Antrean lama tertutup: Node kelanjutan, e2e/package.json, ui main+makeEditorPlugin, curves 18/19 sisa versi hitungan lama (22/23 hitungan ulang), core utils 6, core decorators 3.

### Sisa antrean persis (ronde 4)
1. `packages/2d/src/lib/curves/getBezierSplineProfile.ts` (429 ronde 3) — satu-satunya file curves belum terbaca.
2. `packages/ui/src/signals/storedSignal.ts` (429) + sisa isi ui belum terbaca: contexts panels/shortcuts/index, hooks 15 file lain, signals EditorPanel/labelClip/projectName/index, utils 8 file lain (sourceMaps prioritas), components viewport 8 file lain + playback 4 file lain, listing+isi `components/timeline/` (429), subfolder components lain (animations/console/controls/fields/footer/icons/layout/meta/presentation/sidebar/tabs), `Editor.tsx`, `ProjectSelection.tsx`, `plugin/` selain makeEditorPlugin.
3. docs subfolder `blog/ src/ config/ static/` listing bila perlu.

## Ronde penutup (2026-12-21): getBezierSplineProfile, storedSignal, ui timeline + sisa ui, docs subfolder

Metode: hanya `browser.open` Raw GitHub + halaman folder GitHub + `api.github.com/contents` untuk listing yang ekstraksinya terpotong, jeda 5–8 dtk antar-permintaan. Tanpa instal/clone/script repo/WASM. **429: 0× ronde ini.** Ekstraksi folder terpotong 3× (`ui/components/layout`, `ui/components/presentation`, `docs/static`) — ketiganya diulangi sekali via API di akhir dan berhasil utuh.

### curves tuntas 23/23: getBezierSplineProfile.ts
432 baris render (≈216 baris file), dibaca sampai ekor. `getBezierSplineProfile(knots, closed, smoothness)`: handle auto Catmull-Rom-like — `fa = smoothness·dPrev/(dPrev+dNext)`, `fb = smoothness−fa`, handle = posisi ∓ f·(next−prev), lalu **blend** dengan handle manual via `knot.auto.start/end` 0..1 (lerp), bukan saklar. Segmen pertama/terakhir spline terbuka dengan auto penuh (1,1) digambar **QuadBezier** (tanpa handle ujung), selain itu Cubic; closed menambah segmen penutup; `updateMinSin` hanya untuk join cubic-cubic yang handle-nya "broken" (dot menyimpang >0,0001 dari ±1), `minSin = min(minSin, |sin(θ/2)|)` untuk ketebalan miter. **Bug kandidat**: `calculateSmoothHandles` memutasi `knot.startHandle/endHandle` di tempat dengan lerp menuju handle auto — panggilan berulang dengan auto di antara 0..1 akan menggeser handle makin dekat ke auto tiap kali (tidak idempoten); aman hanya bila KnotInfo dibuat ulang tiap profile. Pelajaran: spline jalur kamera/gerakan karakter cukup knots + smoothness + auto-blend per knot; jangan mutasi input saat menghitung profile.

### ui signals tuntas: storedSignal + sisa
- `signals/storedSignal.ts` (66 render): signal Preact (bukan signal core) yang dipersist ke `localStorage` kunci `${projectName}-${id}`; effect-1 memuat saat nama proyek berubah (parse opsional untuk validasi, JSON rusak → tulis ulang nilai awal), effect-2 menyimpan tiap nilai/nama berubah. Catatan: dua effect terpisah tanpa gerbang "sudah dimuat" — urutan jalan effect menentukan apakah nilai awal menimpa simpanan sebelum termuat; rapuh, jangan tiru persis. Pelajaran: preferensi editor per-proyek, bukan data animasi; data cue tetap di meta.
- `signals/EditorPanel.ts`: enum 5 panel (video-settings/threads/console/settings/timeline) + `isEditorPanel`. `labelClip.ts`/`projectName.ts`: masing-masing satu signal global (posisi drag label timeline; nama proyek aktif). Sisa `signals/index.ts` belum dibuka (ekspor saja, pola sama).

### ui timeline — listing + 10/12 file terbaca penuh (sisa Timeline.module.scss + index.ts)
12 file: AudioTrack, Label, LabelGroup, LabelTrack, Playhead, RangeSelector, SceneTrack, SlideTrack, Timeline, Timestamps, Timeline.module.scss, index.ts.
- `Timeline.tsx` (632 render): state konversi frame↔detik↔piksel↔persen dipusatkan (sesuai contexts/timeline ronde 3); padding kiri setengah lebar agar frame 0 bisa di tengah; density pangkat-dua, virtual scroll (first/lastVisibleFrame dibulatkan ke kelipatan 256·density); zoom wheel ke pointer (ZOOM_SPEED 0,1, min 0,5, maks 128px/frame), offset+scale dipersist `useStorage`; scrub pointer-capture → `player.requestSeek(clampRange)`, peringatan animasi border bila scrub keluar range pengguna; shortcut F fokus playhead, B/N geser range ke playhead. **Bug kandidat**: `newTrackSize = rect.width * newScale * +rect.width` — hampir pasti maksudnya `rect.width * newScale + rect.width` (bandingkan `fullLength`); akibatnya maxOffset zoom jauh terlalu besar.
- `AudioTrack.tsx` (498): clip audio utama (shift+drag menggeser `meta.shared.audioOffset`, commit saat pointer-up) + clip per-scene dari `scene.sounds`; waveform canvas hanya jendela terlihat, langkah sampel `ceil(density·4)`, peaks dinormalisasi `absoluteMax`, tinggi 96px, label nama file bila lebar >8px. Pelajaran: waveform narator digambar dari peaks pra-hitung + virtualisasi jendela — pola tabel cue kita.
- `Label.tsx` (199) — **paling relevan**: time-event sebagai pill yang bisa didrag (offset ≥0, commit `scene.timeEvents.set(name, offset, shiftKey)` saat lepas), jejak durasi dari `initialTime`, target `targetTime`, klik-tengah seek ke event, dobel-klik membuka file sumber dari stack trace event. Semantik shift terkonfirmasi docs: default menggeser semua event sesudahnya, SHIFT menahan (lihat time-events.mdx di bawah).
- `LabelTrack/LabelGroup` (29/49): grup per scene, event hanya dirender bila scene terlihat di jendela virtual. `SceneTrack` (179): clip scene dari cache (firstFrame/duration/transitionDuration), nama sticky mengikuti scroll, klik-tengah menetapkan range = scene, klik nama membuka sumber. `SlideTrack` (119): clip slide di dalam scene, continuation clip bila slide pertama >0. `RangeSelector` (307): drag buat/geser/resize range render, dobel-klik reset 0..Infinity, commit ke `meta.shared.range.update` saat drop. `Playhead` (65): posisi dari seeking ?? frame player, label frame 2 desimal bila speed pecahan. `Timestamps` (64): tick per segmentDensity di jendela terlihat, pola ganjil/genap.

### Sisa ui — peta lengkap + file kunci terbaca
Listing tier A baru: `plugin/` (EditorPlugin, GridPlugin/, OverlayWrapper, index, makeEditorPlugin, scss), `components/` 14 subfolder semuanya: animations 5, console 6, controls 23, fields 12, footer 5, icons 36, layout 10 (Collapse/ElementSwitch/Header/Navigation/ResizeableLayout + scss + index), meta 12, presentation 8, sidebar 5, tabs 5, timeline 12, viewport/playback (ronde 3).
Terbaca penuh ronde ini (17): contexts/panels, contexts/shortcuts (849 render, sampai ekor), signals ×3, utils/sourceMaps, Editor, ProjectSelection, plugin/EditorPlugin, sidebar/Threads, sidebar/VideoSettings, console/Console, fields/AutoField, meta/MetaFieldView, hooks/useSettings, hooks/useStorage, viewport/Inspector.
- `contexts/panels.tsx`: sidebar+bottom panel sebagai storedSignal tervalidasi daftar opsi (tab plugin bernama `${plugin}-${tab}` + EditorPanel), hidden terpisah dari nilai tersimpan. `contexts/shortcuts.tsx`: 4 konteks (editor/presenter/timeline/viewport) + plugin, surface (hover) mengalahkan global, modifier harus persis sama, action modal (Escape batal/Enter terima, pointer update), keydown lock anti-repeat, duplikat shortcut diperingatkan. Pelajaran: shortcut per-permukaan, bukan global semua.
- `utils/sourceMaps.ts` (341): parse stack Chrome/Firefox, fetch `.map` + cache, `originalPositionFor`, file eksternal (@fs/@id/node_modules) ditandai, includeMap berantai, buka editor via `/__open-in-editor`, code frame highlight ±2 baris + penanda kolom. Inilah mesin dobel-klik label/scene/slide → sumber. Pelajaran pipeline kita: simpan stack/asal tiap cue & shot agar laporan QA bisa menunjuk baris naskah persis.
- `Editor.tsx`: Navigation + ResizeableLayout bersarang (sidebar/viewport, timeline bawah) + Footer; mode presentasi menggantikan seluruh editor; konteks shortcut global berganti editor/presenter. `ProjectSelection.tsx`: daftar proyek tautan sederhana. `plugin/EditorPlugin.ts`: kontrak eksperimental tabs/provider/previewOverlay/presenterOverlay/inspectors/shortcuts.
- `sidebar/VideoSettings.tsx`: tiga grup meta (shared/preview/rendering) dirender generik dari MetaField + tombol Render/Present + Abort (`data-rendering` yang ditunggu e2e). `sidebar/Threads.tsx`: pohon thread scene aktif dari `getTaskName(runner)` — debug generator kita layak punya tampilan sekecil ini. `console/Console.tsx`: filter level log dipersist, badge hitungan level tersembunyi (99+).
- `fields/AutoField.tsx` + `meta/MetaFieldView.tsx`: dispatch komponen editor via **symbol tipe** (Vector2/Color/Spacing; Boolean/Number/String/Enum/Color/Vector2/Range/Object) — bukti lain kontrak tipe seragam; field disabled disembunyikan total. `hooks/useSettings.ts`: shared/preview/rendering settings = subscribable meta. `hooks/useStorage.ts`: localStorage per proyek tanpa try/catch parse (JSON rusak = throw; beda dari storedSignal). `viewport/Inspector.tsx`: inspector plugin dipilih via `inspection.key`, animasi buka/tutup menghormati reduced-motion.

### docs subfolder — peta + halaman penting
- `blog/`: 45 entri — rilis versi 2.1.0 (2023-02) s.d. 3.17.0 (2024-08) + contoh .tsx pendamping fitur (cubic/quadratic, cardinal, curve/path, skew, glob/line/spawner/txt, shaders, code/defaults/loop, camera/effects/vectors, latex) + authors.yml. Tidak dibaca isinya (riwayat rilis, bukan API).
- `src/`: Icon/, components/, contexts/, css/, pages/, theme/, utils/ (situs Docusaurus; isi belum dibuka). `config/`: hanya codeTheme.js. `static/`: .nojekyll, CNAME, verifikasi Google, img/ (aset; img belum dilisting).
- `docs/docs/`: intro.md + advanced/ (code/, plugins/, custom-font, experimental, filters-and-effects, project-variables, random, shaders, spawners), components/ (code/, bezier, code-block, custom-components, latex, path, spline), getting-started/ (rendering/{index,image-sequence,video}, camera, configuration, effects, flow, hierarchy, layouts, logging, media, positioning, presentation, quickstart, references, signals, time-events, transitions, tweening), migration/.
- Terbaca penuh: `getting-started/time-events.mdx` — **temuan docs terpenting**: `waitUntil('event')` memisahkan cue dari kode; offset disimpan meta/editor, drag menggeser event + semua sesudahnya (SHIFT menahan), `useDuration('event')` mengendalikan durasi tween dari event. Ini persis pola cue narator kita: naskah menyebut nama cue, tabel timing terpisah yang bisa digeser berantai. `getting-started/media.mdx`: audio proyek tunggal + offset (shift+drag timeline), Img/Video sebagai komponen signal, Video harus `play()` eksplisit. `getting-started/flow.mdx`: yield = frame siap; all/any/chain/delay/sequence/loop via ApiSnippet (docs menarik API dari typedoc); pola map+all vs for+all vs yield tanpa bintang (spawn konkuren, tunggu manual). `getting-started/rendering/video.mdx`: exporter FFmpeg terpasang otomatis bersama paket (peringatan biner lama tetap berlaku), opsi include-audio + fast-start saja.

### Cakupan akhir jujur
| Unit | Keadaan akhir |
|---|---|
| Antrean ronde 3 (3 butir) | **Tertutup semua**: getBezierSplineProfile ✓, storedSignal + sisa ui (peta lengkap + file kunci) ✓, docs subfolder (peta + 4 halaman penting) ✓ |
| File dibuka penuh ronde ini | 33 (curves 1, ui timeline 10, ui kunci 17, signals termasuk dalam 17, docs 4, storedSignal termasuk) — rincian: 1+10+17+4 = 32, +1 storedSignal di luar hitungan 17 = 33 |
| Kumulatif file penuh | 77 + 33 = **110** + Node.ts tuntas |
| curves | 23/23 file terbaca |
| ui | Semua folder terpetakan (contexts/hooks/signals/utils/plugin + 14 subfolder components); file kunci tiap area terbaca; yang belum dibaca isinya: mayoritas controls/icons (36 ikon), fields/meta view per-tipe selain dispatcher, viewport/playback sisa, hooks 13 file lain, utils 6 file lain, animations 4, footer/tabs/layout/presentation isi, GridPlugin/, scss/index di mana-mana |
| docs | Struktur lengkap terpetakan; 4 halaman penting terbaca; blog/src/img/migration + halaman lain belum dibaca isinya |
| 429 ronde ini | 0 |

### Sisa antrean persis (opsional, di luar tugas awal)
1. Isi file ui generik: controls/*, icons/*, fields+meta per-tipe, hooks sisa, utils sisa (LoggerManager/clamp/compareVersions/formatDuration/mouse/openOutputPath/withLoader), animations/*, layout/*, presentation/*, footer/*, tabs/*, sidebar/Settings, console/Log+SourceCodeFrame+StackTrace, viewport sisa (StageView/PreviewStage/OverlayCanvas/Coordinates/Timestamp/Viewport/ColorPicker), playback sisa (CurrentTime/Framerate/PlaybackProgress), plugin/GridPlugin + OverlayWrapper, contexts/index, signals/index, Editor.module.scss dkk.
2. Docs: intro.md, quickstart/signals/tweening/configuration/hierarchy/layouts/positioning/references/transitions/camera/effects/logging/presentation, advanced/*, components/*, migration/*, blog/*, src/*, static/img listing.
3. Di luar ui/docs yang belum pernah dibuka isinya: sebagian besar core (app/plugin/meta/transitions/media/events/flow selain loop/signals selain Signal+Dependency/types selain Vector/tweening selain tween+spring/utils sisa) dan 2d (components selain Node+Curve, decorators selain signal, scenes, morphers, partials, utils, editor).
