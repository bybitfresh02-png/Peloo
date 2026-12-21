# Ilmu GitHub: motion-canvas/motion-canvas

Tanggal baca: 2026-12-21. Metode: hanya `browser.open`/`browser.search` ke halaman GitHub dan dokumentasi resmi. **Tidak clone, tidak instal, tidak menjalankan script repo, tidak memakai WASM.**

## Identitas repo

- Repo: https://github.com/motion-canvas/motion-canvas — "Visualize Your Ideas With Code"
- Bintang: **21.445** (saat dibaca), fork 1.091, watcher 89, commit 955, rilis 94, tag 64
- Lisensi: **MIT License**
- Branch default: `main`; commit kepala yang terbaca: `7b91435c301d530351dcf5ebb91dd139c002e405`
- Dibuat: 2022-08-03. Topik: animation, presentation, visualization
- Bahasa utama: **TypeScript** (library TypeScript menurut README; persentase bahasa GitHub tidak tampil di halaman yang terbaca, jadi tidak diklaim)
- Versi paket yang terbaca dari cuplikan `packages/core/package.json`: `@motion-canvas/core` **3.17.2**

Inti jualan README (dibaca penuh dari halaman repo): Motion Canvas adalah dua hal — (1) library TypeScript yang memakai **generator** untuk memprogram animasi, (2) **editor** dengan preview real-time. Alat khusus untuk animasi vektor informatif yang disinkronkan dengan voice-over. Editor juga mengedit aspek yang menyebalkan bila diatur lewat kode (terutama timing).

## Struktur root

Root berisi: `.github/`, `.husky/`, `packages/`, `.eslintrc.json`, `.gitignore`, `.npmrc`, `.prettierignore`, `.prettierrc`, `CHANGELOG.md`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `FUNDING.yml`, `LICENSE`, `README.md`, `SECURITY.md`, `commitlint.config.js`, `lerna.json`, `package-lock.json`, `package.json`, `tsdoc.json`.

`package.json` root (terbaca sebagian lewat hasil pencarian yang mengutip file itu): nama `motion-canvas`, `private: true`, workspaces `packages/*`, script per paket pola `core:dev`, `core:build`, `2d:dev`, `ui:dev`, `template:dev`, `template:build`, `player:dev`, dst. Monorepo dikelola **Lerna + npm workspaces**, semua paket berbagi nomor versi yang sama (3.17.2). README menyebut `npm install` di root lalu `npx lerna run build`; editor dikembangkan lewat `npm run template:dev` (Vite me-watch core, 2d, ui, vite-plugin).

## Struktur packages/

Dari tabel README:

| Paket | Peran |
|---|---|
| `2d` | Renderer default motion graphics 2D: semua node (Circle, Rect, Txt, Line, Layout, Img, Video, Code, Path, Spline, Camera, Grid...), runtime JSX kustom, mesin layout Flexbox |
| `core` | Semua logika menjalankan & me-render animasi: runtime/playback, signals, flow, tweening/easing, matematika (Vector2, Matrix2D, Color), refs, konfigurasi proyek, Renderer/Exporter |
| `create` | Bootstrap proyek baru (`npm create @motion-canvas@latest`) |
| `docs` | Situs dokumentasi |
| `e2e` | Tes end-to-end |
| `examples` | Contoh animasi untuk dokumentasi |
| `internal` | Helper internal build |
| `player` | Custom element menampilkan animasi di browser |
| `template` | Proyek templat untuk pengembangan editor |
| `ui` | Antarmuka editor (preview, timeline, waveform audio, time events, kontrol render) |
| `vite-plugin` | Plugin Vite untuk mengembangkan & membundel animasi; juga jembatan editor |
| `ffmpeg` | **Tidak ada di tabel README**, tapi terbukti ada di repo (file `packages/ffmpeg/client/FFmpegExporterClient.ts`, `server/FFmpegBridge.ts`, `server/FFmpegExporterServer.ts`, `server/ImageStream.ts`, `package.json`): exporter video opsional `@motion-canvas/ffmpeg` |

Catatan jujur: daftar file per paket tidak dibuka satu per satu; peran paket di atas dari README + dokumentasi resmi + cuplikan pencarian yang menyebut path file sumber.

## Konsep inti yang bisa dicuri

### 1. Scene = generator function; `yield` = "frame siap"

Ini ide terbesarnya dan paling cocok untuk pipeline render deterministik frame-by-frame:

```ts
export default makeScene2D(function* (view) {
  const circle = createRef<Circle>();
  view.add(<Circle ref={circle} width={100} height={100} />);
  yield* circle().fill('#e6a700', 1);   // tween 1 detik
  yield* waitFor(0.5);
});
```

- `yield` (tanpa bintang) = berhenti tepat satu frame: "frame saat ini siap, tampilkan, panggil saya lagi nanti."
- `yield*` = delegasikan ke generator lain (tween/flow/fungsi animasi buatan sendiri bertipe `ThreadGenerator`). Animasi yang tidak di-`yield*` tidak pernah jalan — jebakan klasiknya.
- Kode dibaca dari atas ke bawah seperti naskah: urutan baris = urutan waktu. Tidak ada keyframe, tidak ada indeks frame manual.
- Proyek = `makeProject({scenes: [...]})`, scene diimpor dengan sufiks `?scene` (konvensi Vite plugin).
- Satuan waktu **detik**, bukan frame. Renderer yang mengkuantisasi ke frame.

Untuk Three.js headless kita: scheduler kecil yang menjalankan generator scene, setiap `yield` = render satu frame pada t = frame/fps. Deterministik penuh karena tidak ada jam dinding; waktu hanya maju saat generator di-step. Ini menggantikan pola `if (t > x && t < y)` yang berserakan dengan naskah linear yang terbaca.

### 2. Flow generators (kombinator timeline)

Semua menerima/mengembalikan generator, jadi bisa disusun bersarang bebas:

- `all(...tasks)` — jalan bersamaan, selesai saat yang **paling lama** selesai. Pola utama untuk gerakan paralel (kamera + karakter + label sekaligus).
- `any(...tasks)` — bersamaan, selesai saat yang **pertama** selesai.
- `chain(...tasks)` — satu sesudah satu (setara `yield*` berurutan, tapi bisa dipakai di dalam `all`/`sequence` sebagai satu unit).
- `sequence(delay, ...tasks)` — mulai bergantian dengan jeda tetap; **tidak menunggu** tugas sebelumnya selesai. Ini stagger: huruf/kata muncul berurutan, rects.map(...). Untuk teks kata-per-kata chibi dan label kuning meme, ini primitifnya.
- `delay(time, task)` — tunggu lalu jalankan.
- `loop(factory)` / `loop(n, factory)` — ulangi; karena generator tidak bisa di-reset, factory membuat generator baru tiap iterasi. Loop tak berujung tidak boleh di thread utama; pakai `yield loop(...)` atau `spawn(...)` agar jalan konkuren sebagai thread latar (mis. kedip mata, goyang idle, lampu berkedip) sementara naskah utama lanjut.
- `waitFor(seconds)` — jeda tetap.
- `waitUntil('nama-event')` + `useDuration('nama')` — lihat time events di bawah.
- Pola massal: `yield* all(...rects.map(r => r.position.y(100, 1).to(-100, 2).to(0, 1)))`.

### 3. Signals reaktif — setiap properti node adalah signal

- `createSignal(0)` membuat nilai yang bisa berubah; tiga bentuk panggilan pada signal yang sama:
  - `signal()` baca, `signal(3)` set seketika, `yield* signal(2, 0.3)` tween selama 0,3 detik.
- Signal turunan: `const area = createSignal(() => Math.PI * radius() ** 2)` — computed dengan **dependency tracking otomatis, evaluasi malas (lazy), dan caching**: hanya dihitung ulang bila dependensinya berubah dan nilainya diminta.
- Prop node menerima nilai atau fungsi: `<Rect width={() => progress() * 400} />`, `<Txt text={() => ...} />` — binding hidup tanpa kode update manual. Satu signal sumber menggerakkan banyak node yang tidak akan pernah drift satu sama lain (pointer + labelnya, bar + angkanya).
- `DEFAULT` symbol: reset signal ke nilai awalnya, seketika atau di-tween: `yield* signal(DEFAULT, 2)`.
- Tipe kompleks punya `createSignal` statis (mis. `Vector2.createSignal(...)`) dan signal majemuk: `position.x(...)`, `position.y(...)` bisa dianimasikan terpisah.
- API terkait yang terbaca: `createComputed`, `createEffect`, `createDeferredEffect`, `createRef`, `makeRef`, `createRefArray`, `createRefMap`, `isReactive`.
- Rantai tween signal: `.to(target, dur)` lanjut ke target berikutnya, plus `.wait(dur)`, `.back(...)`, `.do(callback)`, `.run(task)` pada SignalGenerator.

Untuk kita: signal versi mini (get/set/tween + computed lazy) di JavaScript murni sangat bisa ditulis sendiri tanpa library. Gunanya nyata di motion typography (satu `progress` menggerakkan skala, warna, posisi label) dan di karakter (satu `breath`/`fear` menggerakkan bahu, kepala, kamera shake sekaligus secara konsisten).

### 4. Tween, timing function, interpolation function, spring

- `tween(duration, value => {...})`: callback dipanggil tiap frame dengan progres 0..1; `map(value, from, to)` memetakan ke rentang tujuan.
- **Timing function** (easing) memetakan [0,1]→[0,1]: `linear`, keluarga `easeIn/Out/InOut` (Quad, Cubic, Quart, Expo, Back, Bounce, Elastic...), ada varian pabrik `createEaseInBack(s)`, `createEaseOutBounce(...)` dll. Default tween properti: `easeInOutCubic`. Fungsi JS biasa apa pun boleh jadi easing.
- **Interpolation function** (lerp) untuk tipe non-skalar: tiap tipe kompleks punya `lerp` statis (`Color.lerp`, `Vector2.lerp`), plus `Vector2.arcLerp` (bergerak mengikuti busur, bukan garis lurus), `deepLerp` (objek/array/Map rekursif, kunci hilang/baru ditangani), `textLerp`, `boolLerp`, `clamp`, `cos`.
- `spring(preset, from, to, onProgress)`: interpolasi fisika hukum Hooke, bukan durasi tetap; preset `PlopSpring`, `SmoothSpring`, `BeatSpring`, `BounceSpring`, `JumpSpring`, `StrikeSpring`, `SwingSpring`; bisa bikin sendiri via `makeSpring(mass, stiffness, damping, initialVelocity)`. Gerakan berhenti saat settle. Cocok untuk pop label kuning dan pantulan karakter meme agar tidak kaku — keluhan utama pengguna soal kekakuan bisa dilawan di sini.

### 5. Time events — sinkronisasi voice-over tanpa angka hardcode

Fitur khas editornya: `yield* waitUntil('event')` menghentikan animasi tanpa menyebut durasi; event muncul sebagai pill di timeline editor di atas waveform audio, digeser manual ke kata yang tepat. Menggeser satu event menggeser semua event sesudahnya (ripple; tahan SHIFT untuk menggeser satu saja). `useDuration('event')` mengambil durasi event untuk mengendalikan lama animasi. Timing hasil geseran disimpan di file `.meta` di samping kode scene.

Untuk pipeline kita (narator TTS + teks kata-per-kata): tiru konsepnya sebagai tabel cue bernama di JSON (`{"pocong-muncul": 12.40, ...}`) yang dihasilkan dari timestamp TTS/subtitle; kode scene hanya menyebut nama cue, bukan detik. Narator diganti/direvisi → tabel cue diperbarui, kode tidak disentuh. Ini persis obat untuk sinkronisasi dialog yang selama ini rapuh.

### 6. Node tree retained + JSX kustom (bukan React)

- Scene adalah pohon node dengan `view` sebagai akar, mirip DOM. `Node` dasar: transform, opacity, parent/children, render, caching, query (`findAll(is(Txt))`), manipulasi `add/insert/remove/reparent` (reparent mempertahankan transform absolut), urutan z `moveUp/moveDown/moveToTop/moveToBottom/moveTo`.
- JSX di sini **bukan React**: tidak ada virtual DOM/rekonsiliasi; tag JSX langsung menjadi instance Node (`<Circle/>` ≡ `new Circle({...})`). Refs lewat `createRef<T>()`, diakses `ref()`.
- Hierarki kelas: `Node` → `Layout` (size/offset + Flexbox) → `Shape` (fill/stroke/lineWidth) → primitif (`Rect`, `Circle`, `Polygon`, `Line`, `Path`, `Spline`, `Bezier`, `Ray`, `Grid`); `Txt`/`TxtLeaf` teks; `Img`, `Video`, `SVG`, `Latex`, `Code`; `Camera`, `Icon`. `Rect`/`Circle` turunan `Curve` sehingga punya signal `start`/`end` 0..1 untuk animasi menggambar garis (draw-on).
- Komponen kustom: subclass `Node`/`Shape`/`Layout`, implementasikan `draw(context)`, properti reaktif dideklarasikan dengan dekorator `@signal()`, `@initial(v)`, `@colorSignal()`, `@vectorSignal()` dari paket 2d.
- Origin koordinat di **tengah scene** (x=0,y=0 = tengah), bukan pojok kiri atas.
- `Txt`: `text`, `fontSize`, `fontFamily`, `fontWeight`, `fill`, `textWrap`; teks bisa berupa fungsi signal. `Code` mendukung animasi edit/seleksi rentang (`selection(lines(1,2), 0.3)`, `findFirstRange`) — menarik sebagai pola, tapi domainnya bukan kebutuhan kita.

### 7. Layout Flexbox opt-in

- Node turunan `Layout` bisa ikut Flexbox; layout **opt-in** lewat properti `layout` pada akar layout. Akar: ukurannya dikendalikan Flexbox, posisinya tidak. Node non-Layout (grup `Node` polos) transparan bagi layout — anak-anaknya dianggap saudara langsung, jadi filter/transform grup tidak merusak hierarki layout.
- Properti: `direction`, `gap`, `padding`, `margin`, `alignItems`, `justifyContent`, `size` (width/height, bisa persen), `offset` (origin default di tengah).
- Untuk kita: label kuning meme (kotak + teks yang selalu pas), tumpukan teks kata-per-kata vertikal, dan panel dialog bisa dihitung dengan flex mini sendiri alih-alih koordinat manual yang gampang meleset. Ukuran kotak mengikuti teks = label tidak pernah kepotong.

### 8. Renderer & exporter

- Rendering di **browser** dengan Canvas2D per node (WebGL2 hanya untuk shader pass). `Renderer` mengorkestrasi, `PlaybackManager` mengendalikan playback/transisi/timing, `Stage` mengelola tiga canvas: `currentBuffer`, `previousBuffer`, `finalBuffer` — pola buffer ganda untuk transisi antar-scene (scene lama + baru dikomposit). Transisi bawaan antara lain `slideTransition(Direction.Left)`, `fadeTransition(dur)`.
- Exporter adalah antarmuka yang bisa diperluas (`packages/core/src/app/Exporter.ts`, `handleFrame(canvas, frame, ...)`). Dua implementasi:
  - **`ImageExporter`** (bawaan, default): urutan gambar PNG/JPEG/WebP lewat `canvas.toDataURL(...)`, opsi kualitas dan pengelompokan per scene.
  - **`FFmpegExporter`** (paket terpisah `@motion-canvas/ffmpeg`, dipasang sebagai plugin Vite `ffmpeg()` di samping `motionCanvas()`): arsitektur client-server — klien di browser mengirim frame ke server Node di dev-server Vite, yang mem-pipe ke proses FFmpeg (biner FFmpeg terpasang otomatis, tidak perlu instal sendiri menurut docs). Opsi: fast start, sertakan audio, sample rate audio. Docs menyebut exporter ini "masih relatif baru".
- Render dipicu dari tab Video Settings di editor (range frame, resolusi, frame rate, scale, color space, tombol RENDER, hasil ke `/output`, snapshot ke `/output/still`). **Tidak ada CLI render headless resmi** yang terbaca di dokumentasi — ini kelemahan terbesar untuk pipeline otomatis kita.
- Loop render men-seek playback ke tiap frame integer lalu membaca Stage kembali (frame capture/readback), jadi tiap frame deterministik terhadap waktu.

Untuk kita: pola yang dicuri adalah antarmuka exporter-nya (frame masuk satu per satu, exporter yang memutuskan PNG sequence vs pipe FFmpeg) dan buffer transisi current/previous/final. Sisanya pipeline kita (headless CPU, pipe ke FFmpeg, format kompatibel 960×540) justru lebih cocok daripada editor browser mereka.

### 9. Editor & vite-plugin (konsep saja)

- `ui`: preview real-time, timeline scrub, waveform audio, editor time events, inspector scene graph, kontrol render. `vite-plugin`: menyajikan editor, menangani impor `?scene`, HMR, dan jembatan ke exporter FFmpeg di sisi Node.
- Yang layak ditiru bukan UI-nya, melainkan pemisahannya: **kode = struktur & gerakan; metadata editor = timing cue & pengaturan video**. Dua sumber kebenaran yang tidak saling menginjak.

## API inti (ringkasan)

- Proyek/scene: `makeProject`, `makeScene2D(function* (view) {...})`, `ThreadGenerator`, `createRef`, `makeRef`, `createRefArray`, `createRefMap`
- Flow: `all`, `any`, `chain`, `sequence`, `delay`, `loop`, `spawn`, `waitFor`, `waitUntil`, `useDuration`, `every`, `beginSlide` (presentasi)
- Signals: `createSignal`, `createComputed`, `createEffect`, `createDeferredEffect`, `DEFAULT`; panggilan signal `()`, `(v)`, `(v, dur, timing?, interpolation?)`, rantai `.to/.wait/.back/.do/.run`
- Tweening: `tween`, `map`, `clamp`, keluarga `ease*` + `createEase*`, `linear`, `spring`, `makeSpring`, preset `*Spring`, `deepLerp`, `textLerp`, `boolLerp`, `arcLerp`, `Color.lerp`, `Vector2.lerp/arcLerp`
- Node 2d: `Node`, `Layout`, `Shape`, `Rect`, `Circle`, `Line`, `Txt`, `Img`, `Video`, `Path`, `Spline`, `Knot`, `Ray`, `Grid`, `Camera`, `Code`, `Latex`, `SVG`, `Icon`; dekorator `@signal/@initial/@colorSignal/@vectorSignal`; filter `blur/brightness/grayscale/...`
- Render: `Renderer`, `Stage`, `PlaybackManager`, `Exporter`, `ImageExporter`, `FFmpegExporterClient` + server `FFmpegBridge/ImageStream`

## Jebakan lisensi & risiko

- Lisensi repo **MIT**: boleh dipakai, dimodifikasi, komersial, closed-source; syaratnya mempertahankan pemberitahuan copyright & teks lisensi bila menyalin kode. Meniru **konsep/API** dengan implementasi sendiri tidak mewajibkan apa-apa, tapi tetap sopan mencantumkan inspirasi.
- MIT repo tidak otomatis menutupi: dependensi pihak ketiga di `package.json` tiap paket (lisensinya sendiri-sendiri), biner FFmpeg yang diunduh paket `ffmpeg` beserta codec-nya (FFmpeg/codec bisa LGPL/GPL tergantung build), font, dan aset contoh/dokumentasi. Bila suatu hari benar-benar memakai paketnya, audit dependensi dulu — apalagi mengingat keberatan pengguna pada biner tak terbaca (WASM): paket ffmpeg mengunduh biner FFmpeg otomatis, itu harus disetujui eksplisit, jangan diam-diam.
- Risiko teknis, bukan lisensi: rilis terakhir yang terbaca 3.17.2 (Desember 2024) walau repo masih ada aktivitas 2026; ekosistem kecil; render hanya dari editor browser (tidak headless); 2D Canvas2D saja — bukan pengganti Three.js untuk horor 3D/chibi kita. JSX-nya bukan React, jadi contoh React di internet tidak berlaku.

## Yang tidak relevan untuk kita

`Code`/`Latex` (animasi kode & rumus), `player` (embed web), `create` (scaffolding), `docs`/`e2e`/`examples` sebagai produk, editor `ui` sebagai aplikasi, mode presentasi/slide, shader WebGL kustom, dan seluruh renderer Canvas2D-nya (kita sudah punya Three.js + overlay). Yang diambil hanya model waktunya.

## Penerapan konkret ke pipeline kita (urutan nilai)

1. **Scheduler generator deterministik** untuk scene Three.js: `function* scene()` + `yield` = satu frame; `all/chain/sequence/delay/loop/spawn/waitFor` ditulis ulang mini di JS murni. Naskah film terbaca linear; stagger kata/label gratis lewat `sequence`.
2. **Tabel cue bernama** ala time events untuk narator: kode menyebut `waitUntil('pocong-lompat')`, detiknya dari JSON hasil timestamp TTS. Sinkron dialog tidak lagi hardcode.
3. **Signal mini + computed lazy** untuk satu sumber kebenaran gerakan (napas/takut/progress) yang menggerakkan banyak properti tanpa drift; `.to()` untuk rantai gerakan karakter.
4. **Spring preset** (plop/smooth) untuk pop label kuning & pantulan meme agar tidak kaku.
5. **Flex layout mini** untuk kotak label mengikuti teks dan tumpukan teks vertikal chibi.
6. **Antarmuka exporter** frame-per-frame + buffer transisi current/previous/final untuk perpindahan shot yang halus.

## Cakupan baca (jujur)

- Dibaca penuh: halaman repo GitHub (metadata, struktur root, README utuh) dan halaman dokumentasi resmi "Animation flow".
- Dibaca lewat cuplikan hasil pencarian dari dokumentasi resmi & file repo: signals, tweening/spring, layouts, hierarchy, time events, rendering/exporter, `package.json` root (sebagian), `packages/core/package.json` (versi), path file `packages/ffmpeg/*`, daftar API flow/tweening/signals.
- **Tidak** dibaca: isi source tiap file di `packages/core/src`, `packages/2d/src`, `packages/ui`, `packages/vite-plugin` baris per baris (halaman GitHub per-file tidak terjangkau lewat tautan yang tersedia dalam sesi ini), CHANGELOG, CONTRIBUTING, dan contoh-contoh. Klaim di catatan ini sebatas yang didukung halaman yang benar-benar terbaca; detail implementasi internal (mis. persisnya dependency tracking signal) disimpulkan dari dokumentasi resmi, bukan dari membaca kodenya.

## Peringkat kegunaan: 8/10

Alasan: model generator-timeline + signals + time events + flex layout adalah persis obat untuk tiga penyakit pipeline kita — naskah animasi yang susah dibaca/dirawat, sinkronisasi narator yang hardcode, dan label/teks yang kaku serta gampang meleset — dan semuanya bisa diimplementasikan ulang kecil-kecilan di JavaScript murni tanpa instal apa pun dan tanpa WASM, di bawah lisensi MIT yang longgar. Dikurangi dua poin karena produknya sendiri tidak bisa dipakai langsung: renderer Canvas2D 2D di editor browser, tanpa CLI render headless, rilis melambat, dan paket ffmpeg-nya mengunduh biner. Yang dicuri ilmunya, bukan alatnya.
