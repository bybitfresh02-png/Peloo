# Ilmu GitHub: pixijs/pixijs (PixiJS)

> Dibaca 2026-12-21 dari halaman GitHub + hasil pencarian web. **Tidak** di-clone, tidak diinstal, tidak ada script repo yang dijalankan. WASM tidak dipakai.

## 1. Identitas repo (dari halaman GitHub langsung)

- Repo: `pixijs/pixijs` — "The HTML5 Creation Engine: Create beautiful games, apps and interactive digital content with the fastest WebGPU/WebGL engine."
- Bintang: **49.210** · Fork: 5.242 · Watchers: 995 · Commit: 8.890 · Release: 314 · Tag: 339
- Lisensi: **MIT License**
- Branch default: **`dev`** · commit saat dibaca: `faa85b9db4656c4cfcca7ad21a2d0049b18ff85b`
- Dibuat: 2013-01-21 · publik, tidak diarsipkan, bukan fork
- Bahasa: **TypeScript** (sumber sekunder menyebut ±96% repo per byte; halaman root yang ter-fetch tidak menampilkan statistik bahasa, jadi angka % itu bukan dari GitHub langsung)
- Versi: garis **v8** (satu paket `pixi.js`); changelog hasil pencarian menunjukkan v8.24.0 rilis 2026-12-18, dan README menyebut `@pixi/3d` butuh `pixi.js` 8.24.0+. Versi persis di `package.json` branch `dev` tidak terbaca langsung (lihat cakupan).
- Topik GitHub: canvas, canvas2d, data-visualization, game, game-engine, glsl, javascript, pixi, pixijs, renderer, rendering, rendering-2d-graphics, rendering-engine, webgl, webgpu.

### Struktur root

```
.configs/ .github/ .husky/ .stackblitz/ .vscode/
examples/ playground/ scripts/ skills/pixijs/ src/ tests/ transcoders/ types/
.editorconfig .gitattributes .gitignore .huskyrc .npmrc .nvmrc
LICENSE README.md eslint.config.mjs package-lock.json package.json tsconfig.json
```

Catatan: ada folder `transcoders/` di root — itu jalur tekstur terkompresi (Basis/KTX2) yang memakai transcoder WASM. **Untuk pengguna: hindari**, sesuai penolakan WASM. Fitur itu opt-in lewat import terpisah (`pixi.js/ktx2`, `pixi.js/basis`, dst.), bukan bawaan default.

### Struktur `src/` (dari `src/index.ts` + peta arsitektur hasil pencarian)

Satu pohon `src/`, ±30 folder domain, tiap modul re-export lewat `index.ts`-nya, `src/index.ts` me-re-export semuanya. Ini perubahan besar v8: dulu (v7) terpecah jadi puluhan paket `@pixi/core`, `@pixi/display`, `@pixi/sprite`, dst.; v8 melebur jadi **satu paket `pixi.js`**, dijahit sistem ekstensi runtime, bukan dependensi antar-paket.

| Domain | Folder | Isi |
|---|---|---|
| Inti | `app/`, `ticker/`, `extensions/`, `environment/`, `environment-browser/`, `environment-webworker/` | Siklus hidup aplikasi, jam frame, registry ekstensi, deteksi runtime (browser/worker) |
| Rendering | `rendering/`, `filters/`, `advanced-blend-modes/`, `compressed-textures/`, `culling/`, `prepare/` | Renderer WebGL/WebGPU/Canvas, batcher, mask, filter, tekstur terkompresi, culling, pre-upload GPU |
| Scene graph | `scene/` (container, sprite, graphics, text, mesh, layers, particle, dom) | Hierarki display, sprite, vektor, teks |
| Aset | `assets/`, `spritesheet/` | Loader/resolver/cache, atlas |
| Interaksi | `events/`, `accessibility/`, `dom/` | Pointer/touch/wheel, a11y, DOMContainer |
| Matematika & util | `maths/`, `color/`, `utils/` | Matrix, Point, bentuk, warna, pooling |

Juga ada `gif/` dan `math-extras/` sebagai bundle opt-in side-effect import.

### `package.json` (garis besar, dari hasil pencarian — bukan dibaca utuh)

- Nama paket `pixi.js`; `main` → `lib/index.js` (CJS), `module` → `lib/index.mjs` (ESM); `files` mengirim `lib/`, `dist/`, `transcoders/`.
- Ada peta `exports` granular untuk bundle opt-in: `pixi.js/gif`, `pixi.js/advanced-blend-modes`, `pixi.js/unsafe-eval`, `pixi.js/prepare`, `pixi.js/text-bitmap`, `pixi.js/events`, `pixi.js/filters`, dll. Sebagian fitur **hanya aktif setelah side-effect import** — jebakan klasik: lupa import = fitur diam-diam tidak ada.
- Dependensi runtime sengaja minimal: `eventemitter3` (event), `earcut` (triangulasi poligon untuk Graphics), `tiny-lru` (cache), `@pixi/colord` (warna), `@webgpu/types` (tipe), plus yang terisolasi di bundle opsional seperti `gifuct-js` (GIF) dan `ismobilejs`.
- Build: pipeline kustom (Rollup/esbuild, `scripts/build.mts`) menghasilkan ESM + CJS + deklarasi tipe.

## 2. README (dibaca penuh dari halaman repo)

- Klaim: renderer **WebGL & WebGPU**, "fastest, most lightweight 2D library", jalan di semua device.
- Fitur yang ditonjolkan: asset loader, mouse & multi-touch penuh, text rendering fleksibel, primitive & SVG drawing, dynamic textures, masking, filters, advanced blend modes, dan 3D lewat ekstensi resmi terpisah `@pixi/3d` (`View3D` adalah display object yang ditambahkan ke stage seperti sprite; load glTF, PBR, lights/shadows, skinned animation, post-processing).
- Setup: `npm create pixi.js@latest` atau `npm install pixi.js`.
- Contoh resmi (pola v8 yang wajib dihafal):

```js
import { Application, Assets, Sprite } from 'pixi.js';

const app = new Application();
await app.init({ background: '#1099bb', resizeTo: window }); // init ASYNC di v8
document.body.appendChild(app.canvas);                        // app.canvas, bukan app.view (v7)

const texture = await Assets.load('https://pixijs.com/assets/bunny.png'); // load dulu, await
const bunny = new Sprite(texture);
bunny.anchor.set(0.5);
bunny.x = app.screen.width / 2;
bunny.y = app.screen.height / 2;
app.stage.addChild(bunny);

app.ticker.add((time) => { bunny.rotation += 0.1 * time.deltaTime; }); // callback terima Ticker
```

- TypeScript + WebGPU: TS5 tidak punya tipe WebGPU bawaan → PixiJS menambahkan `@webgpu/types`. TS6/7 tipe WebGPU sudah di lib `dom` tapi ada yang kurang (mis. `GPUTextureUsage`) → disarankan `@types/web` menggantikan `dom`, dan `@webgpu/types` harus dicabut karena konflik.
- Lisensi README: MIT. Kontribusi lewat Contributing Guide. Changelog = halaman Releases.

## 3. API inti per file/modul terpenting

### `src/app/Application.ts` — Application
- Wrapper kenyamanan: membuat **renderer + stage (Container akar) + ticker** sekaligus. Properti kunci: `canvas`, `stage`, `renderer`, `ticker`, `screen`.
- v8: konstruktor **tanpa opsi**, lalu `await app.init(options)`. Opsi konstruktor gaya v7 deprecated. Alasan async: dynamic import backend + deteksi fitur GPU.
- Plugin aplikasi: `TickerPlugin` (render otomatis tiap tick), `ResizePlugin` (`resizeTo`), `CullerPlugin` (opt-in). Plugin didaftarkan lewat sistem `extensions`.
- Opsi penting: `width/height`, `background`, `resizeTo`, `resolution`, `autoDensity`, `antialias`, `preference: 'webgl' | 'webgpu' | 'canvas'` (atau array rantai fallback), `sharedTicker`, `autoStart`.
- Default backend: **WebGL dulu**, lalu WebGPU, lalu Canvas (`renderPriority = ['webgl', 'webgpu', 'canvas']`); backend terpilih di-dynamic-import supaya yang tidak dipakai tidak masuk bundle. WebGPU masih dilabeli eksperimental di panduan; produksi disarankan WebGL. Canvas fallback: filter dilewati, `Mesh` tidak digambar — jangan anggap paritas fitur.

### `src/scene/container/Container.ts` — Container (scene graph 2D)
- **Kelas dasar semua display object v8** (menggantikan `DisplayObject` v7). `app.stage` adalah Container akar.
- Properti: `children`, `parent`, `position/x/y`, `scale`, `rotation`, `pivot` (piksel), `skew`, `alpha`, `visible`, `renderable`, `tint`, `blendMode`, `zIndex` + `sortableChildren`, `label`, `filters`, `mask`, `eventMode`, `hitArea`, `cullable/cullArea`.
- Metode: `addChild/removeChild/swapChildren/setChildIndex`, `getLocalBounds/getBounds`, `toGlobal/toLocal`, `destroy({children})`, `cacheAsTexture()`, `enableRenderGroup()`.
- Kemampuan dirakit dari ±12 **mixin** (childrenHelper, collectRenderables, effects/filters-mask, culling, dll.) yang ditempel ke prototype lewat `extensions.mixin()` — komposisi, bukan hierarki kelas dalam.
- **Dirty flags bitmask**: `UPDATE_COLOR=0b0001`, `UPDATE_BLEND=0b0010`, `UPDATE_VISIBLE=0b0100`, `UPDATE_TRANSFORM=0b1000`. Menggeser sprite hanya menyalakan flag; tidak ada yang dihitung ulang sampai frame benar-benar dirender. Ini pola yang sangat bisa dicuri untuk pipeline CPU.
- Tiga matriks per node: `localTransform`, `relativeGroupTransform`, `groupTransform`.
- **Leaf tidak boleh punya anak** di v8: `Sprite`, `Graphics`, `Text`, `Mesh` adalah daun (`allowChildren=false`); mau mengelompokkan = bungkus `Container`. Yang benar-benar menggambar piksel turun dari `ViewContainer`.
- **RenderGroup** (inovasi performa v8): `container.enableRenderGroup()` menjadikan container itu akar render terpisah dengan `InstructionSet` sendiri, mirip stage mini. Transform grup bisa diangkat ke GPU sehingga pan/geser dunia berisi 100 ribu sprite nyaris gratis; daftar `childrenToUpdate` diorganisasi per kedalaman sehingga hanya cabang yang berubah yang diperbarui.
- **RenderLayer**: memisahkan urutan render dari hierarki scene graph (mis. HUD/label selalu di atas walau secara struktur di dalam grup dunia).
- `cacheAsTexture(true/{resolution, antialias})`: membekukan subtree statis jadi satu tekstur (pengganti `cacheAsBitmap` v7). Wajib `updateCacheTexture()` setelah anak berubah; jangan toggle berulang; hati-hati batas ukuran tekstur GPU (±4096) dan kombinasi dengan mask yang rapuh.
- Event siklus hidup tanpa `eventMode`: `added`, `removed`, `childAdded`, `childRemoved`, `visibleChanged`.

### Sprite (`src/scene/sprite/`)
- `Sprite(texture)` / `new Sprite({texture, anchor, tint, ...})`: quad bertekstur, daun, satuan batching utama.
- `anchor` ternormalisasi 0–1 (0,0 kiri-atas; 0,5 tengah) — menggeser asal gambar & rotasi. Beda dari `pivot` (piksel, menggeser asal transform **dan** posisi visual). Untuk memusatkan sprite: selalu `anchor.set(0.5)`.
- `tint` mengalikan warna (0xffffff = tanpa tint) dan **tidak memecah batch** karena dikerjakan di shader. `blendMode`: `normal`, `add`, `multiply`, `screen`, plus advanced (`overlay`, `color-burn`, dst. via ekstensi filter).
- Varian: `AnimatedSprite` (frame dari array tekstur/spritesheet, `animationSpeed`, `gotoAndPlay`, tanpa tween), `TilingSprite` (tekstur berulang, `tilePosition` untuk scroll/parallax), `NineSliceSprite` (panel UI yang bisa di-resize, sudut utuh, tengah melar — pas untuk label/dialog).
- Jebakan v8: `Sprite.from(url)` / `Texture.from(url)` **hanya membaca cache Assets**, tidak fetch. Belum di-load = tekstur kosong. Selalu `await Assets.load(...)` dulu.
- Tekstur dinamis: mengubah `frame`/source tidak otomatis memberi tahu sprite; perlu `texture.dynamic = true`.

### Graphics (`src/scene/graphics/`)
- API v8 **shape-first, lalu fill/stroke** (kebalikan v7 `beginFill().drawRect().endFill()` yang sudah mati):
  ```js
  new Graphics().rect(50, 50, 100, 100).fill(0xff0000).stroke({ width: 2, color: 0xffffff });
  ```
- Primitif: `rect`, `roundRect`, `circle`, `ellipse`, `poly`, `star`, `regularPoly`, dll.; path: `moveTo/lineTo/bezierCurveTo/quadraticCurveTo/arc/closePath`; `.cut()` membuat lubang; `FillGradient` (linear/radial), `FillPattern`, fill tekstur; import SVG sebagian (bentuk/path/gradien dasar; `transform`, `<style>`, teks, gambar, clip, mask SVG tidak didukung).
- **`GraphicsContext`** memegang daftar perintah gambar + gaya, bisa **dibagi banyak `Graphics`** (geometri tertesselasi dipakai bersama, ganti `graphic.context = frames[i]` itu murah). Tanpa context eksplisit, tiap Graphics punya context sendiri.
- Performa: jangan `.clear()` + gambar ulang tiap frame — memicu re-triangulasi CPU (earcut) + rebuild geometri GPU. Bentuk statis → `cacheAsTexture()` / `renderer.generateTexture()`. Bentuk semi-transparan yang tumpang tindih di-blend satu-satu; mau blend sebagai satu unit, render dulu ke tekstur.
- Tepi halus mengandalkan MSAA (`antialias: true`); ada `SmoothGraphics` yang anti-alias di shader (jalan juga di render texture & garis tipis).
- Graphics juga dipakai sebagai **mask** (stencil) untuk container lain.

### Text / BitmapText (`src/scene/text/`)
Lima kelas, beda trade-off — ini bagian paling relevan untuk motion typography & label:
| Kelas | Cara kerja | Cocok | Biaya |
|---|---|---|---|
| `Text` | Rasterisasi Canvas 2D → tekstur GPU | Label kaya gaya, jarang berubah | Ganti `.text`/`.style` = raster ulang + upload GPU (mahal per frame) |
| `BitmapText` | Quad glyph dari atlas font pre-baked | Skor/timer/label yang berubah tiap frame, banyak instance | Update sangat murah (geser quad); gaya terbatas; butuh MSDF agar tajam di segala skala |
| `HTMLText` | HTML via SVG `foreignObject` | Markup kaya, emoji, CSS | Async (telat ±1 frame), biaya mirip Text |
| `SplitText` | Per-karakter/kata/baris jadi Container berisi Text | Animasi per huruf gaya kaya | Mahal untuk string panjang (N Text) |
| `SplitBitmapText` | Per-karakter dari BitmapText | Animasi per huruf string panjang/dinamis | Murah; warisi batas atlas glyph |

- Konstruktor v8 options-object: `new Text({ text, style: { fontFamily, fontSize, fill, stroke, dropShadow, align, wordWrap, ... }, resolution })`. Bentuk posisional v7 `(string, style)` mati.
- `TextStyle` bisa dibagi antar-instance; `tagStyles` untuk gaya per-tag. `resolution` = kepadatan piksel tekstur teks (default ikut renderer; naikkan untuk ketajaman, bayar memori). `autoGenerateMipmaps` mengurangi shimmer saat teks di-scale turun.
- `BitmapText` butuh font terdaftar dulu: load `.fnt` via Assets atau generate dinamis dari nama font sistem; resolusi tidak bisa diubah setelah dibuat.
- Aturan praktis resmi: ragu → mulai `Text`; pindah `BitmapText` saat update per frame / instance banyak. Jaga update Text dengan cek kesamaan string dulu.
- Font custom dimuat via Assets (woff2 disarankan).

### Ticker (`src/ticker/Ticker.ts`)
- Loop `requestAnimationFrame`; callback menerima **instance Ticker**, bukan delta mentah (perubahan v8).
- `deltaTime`: skalar tak berdimensi, ≈1,0 pada 60fps (2,0 pada 30fps) — pengali gerak bebas frame-rate. `deltaMS`: milidetik antar-frame. `elapsedMS`: mentah untuk profiling. `FPS`, `lastTime`, `speed` (0,5 = slow-motion).
- Prioritas listener `UPDATE_PRIORITY`: INTERACTION > HIGH > NORMAL > LOW > UTILITY; render aplikasi jalan di prioritas rendah sehingga logika pengguna jalan duluan. `add(fn, context, priority)`, `addOnce`, `remove(fn, context)` (fn+context harus cocok).
- `maxFPS` membatasi kecepatan tick (hemat CPU/GPU); `minFPS` (default 10) membatasi delta maksimum supaya frame drop besar tidak menghasilkan lompatan raksasa. Keduanya saling meng-clamp.
- `Ticker.shared` singleton global (dipakai Application secara default, terlindung dari destroy), `Ticker.system` untuk tugas latar engine, atau `new Ticker()` sendiri. Implementasi: linked-list listener, loop polos tanpa alokasi/event dispatch per frame.
- **Untuk pipeline deterministik pengguna: jangan pakai delta rAF apa adanya.** Curi strukturnya (prioritas, pemisahan update vs render), tapi ganti jamnya dengan timestep tetap `t = frame / fps`.

### Assets (`src/assets/`, `src/spritesheet/`)
- `Assets` singleton: loader + resolver + cache dalam satu API Promise. `Assets.init({basePath, manifest, texturePreference})` sekali sebelum load pertama; `Assets.load(url|alias|array|{alias,src,data,parser})`; `Assets.get(alias)` ambil dari cache; `Assets.unload(...)` bebaskan memori GPU.
- Cache per URL/alias: load kedua untuk sumber sama mengembalikan instance yang sama.
- **Bundle & manifest**: `Assets.addBundle('game', [{alias, src}, ...])`, `loadBundle(name, onProgress)`, `backgroundLoadBundle` untuk memanaskan layar berikutnya. Manifest hanya dihormati bila `init` sebelum load pertama.
- Format: tekstur png/jpg/webp/avif/svg/gif, video (mp4/webm/dst. sebagai video texture), spritesheet JSON (atlas → `sheet.textures['frame.png']`, semua frame berbagi satu tekstur GPU = satu batch), JSON, teks, font web & bitmap. Parser dipilih dari ekstensi/MIME; URL tanpa ekstensi (signed URL/blob) wajib paksa lewat field `parser` di level atas descriptor.
- Resolver memilih varian format/resolusi terbaik per device (mis. `hero.{webp,png}`, suffix `@0.5x`/`@2x`).
- Tekstur terkompresi (basis/ktx/ktx2/dds/astc) **tidak** termasuk default; harus side-effect import dulu sebelum `Assets.load`. Jalur basis/ktx2 memakai transcoder JS/WASM di worker — **hindari untuk pengguna**.
- `Texture` vs `TextureSource` (pengganti `BaseTexture` v7): sumber piksel (ImageSource, CanvasSource, VideoSource, dst.) dipisah dari view-nya (frame UV, trim). `TextureStyle.defaultOptions.scaleMode = 'nearest'` untuk pixel-art tajam; `roundPixels` untuk menghindari shimmer.

### Filters (`src/filters/`)
- Dipasang ke container mana pun: `sprite.filters = [new BlurFilter({strength: 8}), ...]`; urutan array = urutan proses, tiap filter memproses keluaran sebelumnya. Filter memaksa render ke tekstur antara → **memecah batch** dan mengisolasi objek ke render pass sendiri. Tetapkan `filterArea` bila bounds diketahui, kalau tidak bounds diukur tiap frame. Lepas dengan `filters = null`.
- Lima bawaan: `AlphaFilter` (transparansi seragam tanpa layering per anak), `BlurFilter` (Gaussian; `strength/quality/kernelSize` ganjil/`repeatEdgePixels`), `ColorMatrixFilter` (matriks 5×4; preset brightness, contrast, saturate, greyscale, sepia, negative, hue, night, vintage, predator, lsd, dst.; bisa di-stack dengan multiply, `alpha` mencampur kekuatan), `DisplacementFilter` (distorsi dari tekstur peta displacement + `scale`), `NoiseFilter` (`noise`, `seed` — seed sama = pola sama, penting untuk determinisme).
- Filter kustom: `Filter.from({gl, gpu, resources})` dengan shader GLSL ES 3.0 (`in/out`, `texture()`) dan/atau WGSL; uniform dikelompokkan di `resources`, tekstur adalah resource bukan uniform. Advanced blend modes pada dasarnya ditopang sistem filter.
- Filter komunitas ada di paket terpisah `pixi-filters` (v8); paket `@pixi/filter-*` itu v7 — jangan dicampur.

### Events (`src/events/`)
- Sistem event "federated" meniru DOM di atas scene graph: `eventMode = 'static'` untuk opt-in (default `'passive'` = tidak menerima event; `'dynamic'` hanya untuk objek bergerak di bawah kursor diam yang butuh hover kontinu; `'none'` memangkas seluruh subtree dari hit-test), lalu `.on('pointerdown', handler)`.
- Event pointer lintas device: `pointerdown/up/upoutside/move/over/out/enter/leave/tap/cancel`, plus `globalpointermove` untuk drag, fase capture dengan suffix `capture`, propagasi + `stopPropagation`.
- Hit-test berjalan dari atas pohon: `interactiveChildren=false` melewati anak, `hitArea` (Rectangle/Circle/Polygon/custom `contains`) menimpa tes bounds dan mempercepat objek kompleks, objek tak terlihat/tak renderable dilewati.
- Untuk film render offline: hampir tidak relevan, kecuali pola hitArea/bounds untuk logika klik di editor/preview interaktif.

## 4. Pipeline render WebGL/WebGPU (garis besar)

Arsitektur v8 adalah **instruction-based**, bukan traversal rekursif yang langsung menggambar seperti v7:

1. **Ticker** menjalankan callback pengguna (logika mengubah posisi/skala/rotasi → dirty flag menyala).
2. **Update scene graph**: transform dunia diperbarui hanya untuk cabang yang berubah (RenderGroup mengelompokkan yang perlu update per kedalaman).
3. **Pembangunan instruksi**: pohon diratakan jadi `InstructionSet` — array datar perintah render yang bisa dipakai ulang antar-frame. Tiap instruksi punya `renderPipeId` yang merutekannya ke pipe yang tepat. Array tidak pernah menyusut; `reset()` hanya meng-nol-kan penghitung ukuran, slot lama ditimpa. Scene statis = instruction set frame lalu dipakai lagi utuh, biaya CPU render mendekati nol.
4. **Pipe per tipe objek**: `SpritePipe`, `GraphicsPipe`, `MeshPipe`, `TextPipe`, dst. Sprite tidak menggambar dirinya; pipe membungkus datanya jadi `BatchableSprite` (quad: 4 atribut, 6 indeks, `packAsQuad`) dan menyerahkannya ke batch pipe. Kontrak pipe: `RenderPipe` (add/update/validate/destroy renderable), `InstructionPipe` (execute, push/pop efek, upload), `BatchPipe` (addToBatch, break).
5. **Batcher**: menggabungkan elemen kompatibel jadi satu draw call. Elemen batchable mendeklarasikan tekstur, blend mode, topologi, ukuran vertex/indeks. **Batch pecah bila**: tipe objek berubah (Sprite vs Graphics), tekstur sumber melewati batas per-batch (±16 tekstur, dari `renderer.limits.maxBatchableTextures` / `MAX_TEXTURE_IMAGE_UNITS`), blend mode berubah, topologi berubah, atau ada filter/mask. Tint tidak memecah batch. Atlas/spritesheet adalah cara utama menjaga satu batch: semua frame berbagi satu tekstur GPU.
6. **Eksekusi backend**: satu scene graph + satu set pipe + satu batcher berbicara ke WebGL atau WebGPU (dipilih saat startup, dynamic import). Ini yang membuat v8 rewrite total: menyelaraskan diri dengan model command-buffer WebGPU/Vulkan/Metal, lepas dari state-machine global WebGL.
7. **Culling** opt-in (`CullerPlugin` + `cullable` + `cullArea`): melewati objek di luar layar; default mati karena menukar biaya CPU cek bounds dengan hemat GPU.
8. **ParticleContainer**: jalur throughput mentah untuk ribuan sprite sederhana — hanya upload posisi/skala/rotasi/alpha/tint per partikel, tanpa filter per anak/transform bebas/tekstur campur. `dynamicProperties` menentukan properti mana yang di-upload tiap frame.
9. **Manajemen sumber daya**: `destroy()` eksplisit (GC JS tidak bisa membebaskan tekstur GPU), `GCSystem`/`TextureGCSystem` mengumpulkan tekstur idle (default cek 30 dtk, buang idle 60 dtk), `PrepareSystem` pre-upload tekstur/grafik ke GPU sebelum render untuk menghindari hitch frame pertama, object pooling (toggle `visible` + ubah properti jauh lebih murah daripada destroy/recreate).
10. Render ke `RenderTexture`/`RenderTarget` untuk cache, mask, filter, dan efek multi-pass.

## 5. Konsep yang bisa dicuri untuk pipeline pengguna

Konteks: Three.js headless CPU, render deterministik frame-by-frame, motion typography, horor chibi vertikal, meme kucing label kuning. Yang dicuri adalah **pola**, bukan library-nya mentah-mentah.

### Untuk semua pipeline (arsitektur)
1. **Instruction set datar yang bisa dipakai ulang**: pisahkan "apa yang digambar" (daftar perintah hasil flatten scene) dari "bagaimana menggambarnya" (eksekutor). Di CPU headless ini berarti: bangun daftar draw-op sekali per perubahan struktur, eksekusi per frame; frame dengan struktur sama tidak perlu traversal ulang.
2. **Dirty flags bitmask per node** (color/blend/visible/transform): hanya hitung ulang yang berubah. Ini penghemat CPU terbesar yang paling gampang ditiru.
3. **Batching berdasarkan kunci state** (tekstur/atlas, blend, topologi, tipe): urutkan/grouping draw yang se-state berurutan; sadari pemecah batch (filter, mask, ganti tekstur, ganti blend) dan tempatkan efek mahal di level grup, bukan per objek.
4. **Atlas satu tekstur untuk semua frame karakter/prop**: satu upload, satu batch, ganti frame = ganti UV. Persis kebutuhan karakter kucing yang sama persis di semua shot dan karakter chibi.
5. **RenderGroup / cache subtree statis**: latar desa/ladang yang tidak berubah di-render sekali ke tekstur, lalu ditempel sebagai satu quad; yang bergerak hanya aktor + teks. Di CPU: cache layer statis per shot, komposit per frame.
6. **RenderLayer terpisah dari hierarki**: label kuning / teks kata-per-kata / vignette selalu di lapisan atas tanpa mengotak-atik struktur scene.
7. **Culling dengan bounds eksplisit** (`cullArea`): lewati objek di luar frame vertikal sebelum rasterisasi; bounds yang diketahui jangan diukur ulang tiap frame (pelajaran `filterArea`).
8. **Pooling & reuse**: jangan buat-buang objek/tekstur per frame; toggle visible, ganti properti. Pre-warm/pre-upload aset sebelum frame pertama (PrepareSystem) agar tidak ada hitch & hasil frame pertama konsisten.
9. **Anchor ternormalisasi vs pivot piksel**: bedakan tegas asal gambar (0–1) dari asal transform; sumber bug posisi/rotasi yang klasik.
10. **Leaf vs container tegas**: hanya grup yang punya anak; daun murni menggambar. Struktur scene jadi mudah di-audit.
11. **Prioritas update terpisah dari render** (pola Ticker): urutan tetap logika → animasi → UI → render, tapi dengan jam deterministik `t = frame/fps`, bukan delta rAF. `minFPS`-style clamp diterjemahkan jadi: delta tidak pernah liar karena memang tetap.
12. **Seed eksplisit untuk noise/acak** (pola `NoiseFilter.seed`): semua grain/goyang horor harus dari seed tetap agar frame bisa di-render ulang identik.

### Motion typography
- Model `SplitText`/`SplitBitmapText`: pecah teks jadi container per karakter/kata/baris, animasikan transform tiap unit (pop, stagger, goyang) tanpa raster ulang.
- Model `BitmapText`: atlas glyph sekali, update teks = geser quad. Untuk teks kata-per-kata besar gaya chibi: pre-render tiap kata sebagai tekstur sekali per shot, lalu animasikan quad-nya; jangan rasterisasi string tiap frame (pelajaran biaya `Text`).
- `resolution` + mipmap teks: render teks di resolusi lebih tinggi dari tampilannya agar scale-down tidak shimmer; atau kunci skala akhir = skala render.
- Stroke + dropShadow di TextStyle untuk keterbacaan; gaya dibagi (shared style object) agar konsisten.

### Horor chibi vertikal
- Lapisan: latar statis ter-cache → aktor (AnimatedSprite/atlas) → foreground → teks kata-per-kata → vignette/grain. Kamera bergerak = geser RenderGroup dunia, HUD/teks tetap (RenderLayer).
- `TilingSprite` untuk latar berulang/parallax (ladang, jalan desa) dengan `tilePosition` mengikuti kamera.
- Filter sebagai bahasa horor: `NoiseFilter` (grain, seed tetap), `ColorMatrixFilter` preset night/desaturate/contrast untuk grade, `DisplacementFilter` untuk distorsi hantu/air, `BlurFilter` untuk latar/depth-of-field palsu, mask Graphics untuk vignette & senter. Terapkan di level grup/shot, bukan per karakter, demi batch & biaya CPU.
- `ParticleContainer` untuk hujan, debu, kunang-kunang, abu: hanya properti dinamis yang diperbarui per frame.
- `cacheAsTexture` untuk set desa padat yang statis dalam satu shot.

### Meme kucing label kuning
- Karakter = satu atlas/sprite yang sama di semua shot (konsistensi identitas), digerakkan transform container-nya (bukan gambar stiker yang digoyang asal): anchor di kaki/tengah badan, pivot untuk putaran.
- Label nama/aksi/dialog = `NineSliceSprite` panel kuning (sudut utuh walau teks beda panjang) + teks di atasnya dalam satu Container label; label mengikuti karakter lewat hierarki, urutan atas lewat RenderLayer/zIndex.
- `sortableChildren` + `zIndex` untuk urutan tumpuk yang eksplisit dan bisa diaudit per shot.

## 6. Jebakan lisensi & hal yang harus hati-hati

- **MIT**: bebas dipakai/dimodifikasi/didistribusikan, termasuk komersial, **wajib menyertakan pemberitahuan copyright + teks lisensi** pada salinan/substansial. Tidak ada garansi. Ini lisensi repo inti.
- **Dependensi punya lisensi sendiri**: mis. `earcut` ISC, `eventemitter3` MIT, `tiny-lru` MIT, `@pixi/colord` MIT. Kalau suatu hari benar-benar membundel PixiJS, notice pihak ketiga ikut wajib disertakan — jangan hanya mengandalkan kata "MIT" di README.
- **`transcoders/` + tekstur terkompresi**: transcoder Basis Universal/KTX2 adalah komponen pihak ketiga (Basis Universal berlisensi Apache-2.0) dan berbentuk **WASM** — bertabrakan langsung dengan penolakan WASM pengguna. Untungnya opt-in; jangan import `pixi.js/basis` / `pixi.js/ktx2`, pakai PNG/WebP biasa.
- **Ekstensi & ekosistem terpisah**: `@pixi/3d`, `pixi-filters`, `@pixi/react`, AssetPack, dll. adalah paket/repo sendiri dengan lisensi & versi sendiri; tidak otomatis tercakup MIT repo inti. `@pixi/filter-*` itu era v7.
- **Aset contoh bukan kode**: gambar/font di examples/playground/situs tidak otomatis bebas dipakai ulang; font yang dimuat via Assets lisensinya mengikuti font-nya.
- **`pixi.js/unsafe-eval`**: bundle untuk lingkungan CSP ketat yang mengizinkan eval — jangan dipakai sembarangan; relevan dengan kehati-hatian pengguna soal biner/kode tak terbaca.
- Merek/logo PixiJS bukan bagian dari lisensi kode; jangan pakai logo seolah endorsement.

## 7. Yang tidak relevan / jangan ditiru mentah

- **Events/interaksi pointer, accessibility, DOMContainer, HTMLText**: untuk film offline nyaris tidak kepakai; HTMLText async telat frame juga musuh determinisme.
- **Ticker rAF + deltaTime**: musuh render deterministik; ambil strukturnya, buang jamnya.
- **WebGPU**: di mesin CPU-only tanpa GPU tidak memberi apa-apa; dan statusnya masih eksperimental menurut panduan. WebGL software-rendering pun bukan jalur utama pipeline Three.js pengguna saat ini.
- **Canvas fallback**: filter dilewati, Mesh tidak digambar — paritas fitur palsu.
- **Tekstur terkompresi + transcoder WASM, GIF loader, video texture**: tidak dibutuhkan, sebagian bertabrakan dengan aturan WASM.
- **3D `@pixi/3d`**: pengguna sudah di Three.js; mengganti mesin 3D tidak ada untungnya. Yang berguna hanya ide "View3D sebagai display object 2D" untuk komposit 2D-di-atas-3D (label/teks di atas render Three.js).
- **Optimasi GPU-spesifik** (batas tekstur per batch, tile-based GPU, MSAA): terjemahkan prinsipnya ke CPU (grouping state, cache layer), jangan salin angkanya.
- API v7 apa pun dari ingatan/tutorial lama (`beginFill`, `app.view`, `@pixi/*` imports, `cacheAsBitmap`, `BaseTexture`, opsi konstruktor Application): semuanya sudah mati di v8.

## 8. Cakupan baca (jujur)

- **Dibaca langsung & penuh**: halaman repo GitHub `pixijs/pixijs` termasuk README utuh (331 baris hasil fetch), metadata bintang/fork/lisensi/branch/commit, daftar file root.
- **Dibaca lewat hasil pencarian** (cuplikan halaman repo, dokumentasi resmi pixijs.com 8.x, API docs pixijs.download, dan ringkasan arsitektur pihak ketiga yang mengutip path file `src/...`): struktur `src/`, `src/index.ts`, Application, Container (+RenderGroup, dirty flags, mixin), Sprite & variannya, Graphics/GraphicsContext, Text/BitmapText/HTMLText/SplitText, Ticker, Assets/spritesheet, Filters, Events, pipeline instruksi/batcher/culling/ParticleContainer, garis besar `package.json` dan dependensinya.
- **Tidak terbaca**: isi file sumber satu per satu baris demi baris (repo sebesar ini tidak mungkin tuntas dari halaman web), `package.json` utuh dari branch `dev` (pencarian tidak mengembalikan file itu; satu percobaan `browser.open` lanjutan kena rate-limit 429 dan tidak diulang), statistik bahasa resmi GitHub, isi `tests/`, `examples/`, `playground/`, dan folder `skills/pixijs` di root.
- Jadi catatan ini adalah peta arsitektur + API inti + konsep yang bisa dicuri, **bukan** bedah kode baris-per-baris. Klaim versi persis `dev` dan persentase bahasa ditandai sebagai dari sumber sekunder di tempatnya.

## 9. Peringkat kegunaan untuk pengguna: 8/10

Alasan: PixiJS adalah referensi 2D renderer paling matang untuk persis tiga kebutuhan pengguna — scene graph 2D berlapis, sprite/atlas + batching, dan teks (BitmapText/SplitText) — dan pola arsitekturnya (instruction set, dirty flags, RenderGroup/cache layer, RenderLayer, anchor vs pivot, filter di level grup, seed noise) bisa dicuri langsung ke pipeline Three.js headless CPU untuk chibi vertikal, label meme kucing, dan motion typography. Tidak 10/10 karena: ia mesin GPU/browser dengan jam rAF non-deterministik, jadi bukan pengganti drop-in untuk render offline CPU; sebagian fiturnya (events, DOM, WebGPU, tekstur terkompresi WASM) tidak relevan atau bertabrakan dengan aturan pengguna; dan nilai terbesarnya ada di konsepnya, bukan di menginstal library-nya.
