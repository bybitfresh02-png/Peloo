# Bedah PixiJS `src` (pixijs/pixijs, branch `dev`)

> Dibedah 2026-12-21 langsung dari halaman GitHub (`browser.open`) + `browser.search`.
> **Tidak** di-clone, tidak diinstal, tidak ada script repo yang dijalankan.
> WASM: folder `compressed-textures/` dan `transcoders/` (Basis/KTX2) hanya dicatat, tidak dibuka/dipakai.
> Pendahulu: `~/workspace/ilmu-github/pixijs.md` (arsitektur lewat docs/API, bukan baris-per-baris).

## 1. Peta `src/` dari halaman GitHub

Halaman `src` di branch `dev` memuat **26 folder + 9 file**:

- Folder: `__docs__`, `accessibility`, `advanced-blend-modes`, `app`, `assets`, `color`,
  `compressed-textures` (WASM transcoder — hindari), `culling`, `dom`, `environment-browser`,
  `environment-webworker`, `environment`, `events`, `extensions`, `filters`, `gif`, `html-source`,
  `math-extras`, `maths`, `prepare`, `rendering`, `scene`, `spritesheet`, `ticker`, `unsafe-eval`, `utils`.
- File: `bundle.advanced-blend-modes.ts`, `bundle.browser.ts`, `bundle.gif.ts`, `bundle.html-source.ts`,
  `bundle.math-extras.ts`, `bundle.unsafe-eval.ts`, `bundle.webworker.ts`, `index.docs.ts`, `index.ts`.
  Bundle opt-in = fitur hanya aktif setelah side-effect import (jebakan: lupa import = fitur diam-diam absen).

Catatan koreksi peta tugas: tidak ada `src/text/`; teks ada di `src/scene/text/` (+ `text-bitmap`, `text-html`, `text-split`).

### Subfolder terpetakan langsung (isi dari halaman GitHub)

| Folder | Isi terpetakan |
|---|---|
| `scene/` | `container`, `graphics`, `graphics-smooth`, `layers`, `mesh`, `mesh-perspective`, `mesh-plane`, `mesh-simple`, `particle-container`, `sprite`, `sprite-animated`, `sprite-nine-slice`, `sprite-tiling`, `text`, `text-bitmap`, `text-html`, `text-split`, `view`, `SceneMixins.d.ts`, `index.ts` (+ `__docs__`, `__tests__`) |
| `rendering/` | `batcher`, `high-shader`, `mask`, `renderers`, `RenderingMixins.d.ts`, `index.ts`, `init.ts` |
| `rendering/batcher/` | `canvas/`, `gl/`, `gpu/`, `shared/` — shared: `BatchGeometry.ts`, `BatchTextureArray.ts`, `Batcher.ts`, `BatcherPipe.ts`, `DefaultBatcher.ts`, `DefaultShader.ts` |
| `rendering/renderers/` | `canvas/`, `gl/`, `gpu/`, `shared/`, `autoDetectRenderer.ts`, `types.ts` |
| `scene/container/` | `bounds/`, `container-mixins/`, `utils/`, `Container.ts`, `CustomRenderPipe.ts`, `Effect.ts`, `RenderContainer.ts`, `RenderGroup.ts`, `RenderGroupPipe.ts`, `RenderGroupSystem.ts`, `destroyTypes.ts` |
| `scene/sprite/` | `BatchableSprite.ts`, `Sprite.ts`, `SpritePipe.ts` |
| `scene/graphics/` | `canvas/`, `gl/`, `gpu/`, `shared/`, `GraphicsMixins.d.ts`, `init.ts` |
| `scene/text/` | `canvas/`, `sdfShader/`, `shared/`, `utils/`, `AbstractText.ts`, `Text.ts`, `TextStyle.ts`, `TextMixins.d.ts`, `init.ts` |
| `scene/mesh/`, `scene/particle-container/` | pola sama: `gl/`, `gpu/`, `shared/` (+ `canvas/` di particle), `*Mixins.d.ts`, `init.ts` — logika bersama di `shared`, adaptor per backend |
| `ticker/` | `Ticker.ts`, `TickerListener.ts`, `const.ts`, `index.ts` |
| `assets/` | `cache/`, `detections/`, `loader/`, `resolver/`, `utils/`, `AssetExtension.ts`, `Assets.ts`, `AssetsMixins.d.ts`, `BackgroundLoader.ts`, `index.ts`, `types.ts` |
| `filters/` | `blend-modes/`, `defaults/`, `mask/`, `CanvasFilterSystem.ts`, `Filter.ts`, `FilterEffect.ts`, `FilterMixins.d.ts`, `FilterPipe.ts`, `FilterSystem.ts`, `index.ts`, `init.ts` |
| `app/` | `Application.ts`, `ApplicationMixins.d.ts`, `ResizePlugin.ts`, `TickerPlugin.ts`, `index.ts`, `init.ts` |
| `extensions/` | `Extensions.ts`, `index.ts` |
| `culling/` | `Culler.ts`, `CullerPlugin.ts`, `CullingMixins.d.ts`, `cullingMixin.ts`, `index.ts` |
| `dom/` | `CanvasObserver.ts`, `DOMContainer.ts`, `DOMMixins.d.ts`, `DOMPipe.ts`, `index.ts`, `init.ts` |
| `events/` | `EventBoundary.ts`, `EventSystem.ts`, `EventTicker.ts`, `FederatedEvent*.ts`, `FederatedMouse/Pointer/WheelEvent.ts`, `EventsMixins.d.ts`, `deprecatedTypes.ts`, `index.ts`, `init.ts` |
| `maths/` | `matrix/`, `misc/`, `point/`, `shapes/`, `index.ts` |
| `spritesheet/` | `Spritesheet.ts`, `index.ts`, `init.ts`, `spritesheetAsset.ts` |
| `utils/` | `browser/`, `canvas/`, `data/`, `global/`, `logging/`, `misc/`, `network/`, `pool/`, `const.ts`, `index.ts`, `path.ts`, `sayHello.ts`, `types.ts`, `utils.ts` |
| `color/` | **429** saat dibuka (lihat cakupan); dari impor file lain diketahui `color/Color.ts` (`Color`, `ColorSource`) |

Pola arsitektur yang terlihat dari peta saja: tiap domain punya `index.ts` (barrel), `init.ts`
(registrasi ekstensi via side-effect), `*Mixins.d.ts` (titik ekstensi tipe), dan pemisahan
`shared/` vs adaptor backend (`gl/`, `gpu/`, `canvas/`).

## 2. File inti yang dibedah

### Dibaca langsung dari halaman GitHub

| Path | Baris terbaca | Fungsi & konsep kunci |
|---|---|---|
| `src/scene/container/Container.ts` | 1.856 baris hasil ekstraksi halaman (gutter sumber ≥1.000; ekor file terpotong ekstraksi di `addChild`, jadi **belum utuh**) | Kelas dasar semua display object. Impor menunjukkan komposisi ±11 mixin (`cacheAsTexture`, `childrenHelper`, `collectRenderables`, `effects`, `find`, `getFastGlobalBounds`, `getGlobal`, `measure`, `onRender`, `sort`, `toLocalGlobal`) + `cullingMixin`, ditempel via `extensions.mixin`. Dirty-flag bitmask: `UPDATE_COLOR=0b0001`, `UPDATE_BLEND=0b0010`, `UPDATE_VISIBLE=0b0100`, `UPDATE_TRANSFORM=0b1000`; `_updateFlags` mulai `0b1111`. Optimasi alokasi: `defaultSkew/Pivot/Scale/Origin` adalah `ObservablePoint` bersama untuk properti jarang dipakai. Tiga matriks: `localTransform`, `relativeGroupTransform`/`groupTransform`, `worldTransform`. `localDisplayStatus`/`globalDisplayStatus` bitmask culled/visible/renderable (`0b111`). `boundsArea` eksplisit menghentikan pengukuran bounds rekursif. `origin` (putar tanpa menggeser posisi) dibedakan dari `pivot` (proyeksi pivot = position). Dua tick perubahan terpisah: `_didContainerChangeTick` (struktur) vs `_didViewChangeTick` (tekstur/geometri). RenderGroup: instruksi sendiri, transform di level GPU, tapi **tidak batch antar-grup** — jangan jadikan tiap container render group. |
| `src/rendering/batcher/shared/Batcher.ts` | 922 baris ekstraksi / 827 baris sumber, terbaca sampai akhir (`destroy`) | `Batch` adalah `Instruction` (`renderPipeId='batch'`, aksi `startBatch`/`renderBatch`) dengan `textures: BatchTextureArray`, `blendMode`, `topology='triangle-strip'`, `elements` (untuk Canvas). Pool inline `batchPool` + `GlobalResourceRegistry` (alokasi-nol saat steady state). `BatchableElement` wajib mendeklarasikan `batcherName`, `texture`, `blendMode`, `indexSize`, `attributeSize`, `topology`, `packAsQuad`; quad = 4 atribut/6 indeks, mesh = positions/uvs/indices. `add()` hanya mencatat offset atribut/indeks. `break()` adalah jantungnya: batch pecah bila blend mode ter-adjust berubah, topologi berubah, atau `textureBatch.count >= maxTextures`; tekstur yang sudah ada di batch dikenali via `source._batchTick === BATCH_TICK` (tanpa hash lookup). Buffer tumbuh ×2 (atribut) / ×1,5 (indeks, naik ke `Uint32Array` di atas 65.535). `checkAndUpdateTexture` memungkinkan ganti tekstur tanpa rebuild bila tekstur baru sudah ada di batch yang sama. |

### Dibedah lewat cuplikan pencarian (path + rentang baris dari hasil search)

| Path | Bukti terbaca | Konsep & pelajaran |
|---|---|---|
| `src/scene/container/RenderGroup.ts` | cuplikan L1–±230; `childrenToUpdate: Record<depth,{list,index}>`, `childrenRenderablesToUpdate`, `structureDidChange`, `instructionSet`, `textureNeedsUpdate`, `isCachedAsTexture` | Cache layer = render group yang dibekukan jadi tekstur; update hanya cabang berubah, diurutkan per kedalaman. |
| `src/scene/container/RenderGroupSystem.ts` | cuplikan alur `render()` | Tiga fase: `validateRenderables` → `updateRenderGroupTransforms` → rebuild instruksi hanya bila `structureDidChange`, selain itu `updateRenderables`; lalu `batch.upload` + `executeInstructions`. Struktur tak berubah = instruction set lama dipakai lagi. |
| `src/scene/sprite/Sprite.ts` + `SpritePipe.ts` | `renderPipeId='sprite'`, `batched=true`, `_anchor: ObservablePoint` dengan `onViewUpdate`, `_gpuData[renderer.uid]` | Sprite tidak menggambar diri; pipe membungkusnya jadi `BatchableSprite`. Data GPU per-renderer, bukan di objek scene. Anchor ternormalisasi 0–1, default dari tekstur. |
| `src/scene/graphics/shared/GraphicsContext.ts` + `Graphics.ts` | instruksi `fill`/`cut`/`stroke`/`texture`, `BatchMode='auto'\|'batch'\|'no-batch'`, `instructions[]`, state stack | Konteks gambar bisa dibagi banyak `Graphics`; tesselasi sekali, dipakai bersama. `batchMode:'batch'` untuk vektor kompleks statis. |
| `src/scene/text/Text.ts`, `text-bitmap/*`, `text-split/*` | `renderMode: 'canvas'\|'html'\|'bitmap'`; `CanvasTextPipe/System/Metrics`, `BatchableText`; `BitmapFontManager`, `getBitmapTextLayout`; `SplitText/SplitBitmapText` dengan `lines/words/chars`, `lineAnchor/wordAnchor/charAnchor`, `autoSplit` | Teks kata-per-kata: hierarki baris→kata→karakter, anchor per segmen (mis. charAnchor `{0.5,1}` untuk pop dari baseline). Split menghilangkan kerning. Bitmap = quad glyph atlas, update murah; canvas = raster ulang mahal. |
| `src/scene/mesh/shared/Mesh.ts` + `MeshPipe.ts` | `MeshOptions{geometry, shader, state, texture, roundPixels}`; pipe dua mode batched/direct, validasi L98–139, execute L185–204 | Mesh hanya ter-batch bila geometri standar, tanpa shader kustom, state tanpa depth/culling, dan (mode auto) ≤100 vertex. Shader kustom = selalu draw sendiri. |
| `src/scene/particle-container/shared/ParticleContainer.ts` | `ParticleProperties{vertex,position,rotation,uvs,color}`, default hanya `position:true` | Deklarasikan properti dinamis secara eksplisit; sisanya statis dan tidak di-upload ulang. Particle adalah struct ringan, bukan Container. |
| `src/rendering/renderers/shared/system/AbstractRenderer.ts`, `gl/WebGLRenderer.ts`, `gpu/WebGPURenderer.ts`, `SharedSystems.ts` | 11 runner, 12 shared systems + 8 shared pipes; GL +15 sistem, GPU +13 | Satu scene graph, backend dipilih saat startup; sistem = layanan siklus hidup, pipe = pembangun instruksi per tipe objek. Canvas = fallback fitur tereduksi (filter/shader kustom tidak jalan). |
| `src/rendering/renderers/shared/texture/Texture.ts` + `sources/TextureSource.ts` | Texture = view (frame/trim/UV/`rotate` groupD8), TextureSource = piksel (`ImageSource`, `CanvasSource`, `VideoSource`, `BufferImageSource`) | Pisahkan sumber piksel dari view-nya: satu atlas, banyak frame UV; batching dikenali per `source`. |
| `src/rendering/renderers/shared/renderTarget/RenderTargetSystem.ts` | `RenderSurface = ICanvas \| BindableTexture \| RenderTarget`, adaptor GL/GPU, MSAA resolve, depth/stencil | Render-to-texture adalah permukaan kelas satu, bukan hack: fondasi cache layer, filter, mask. |
| `src/ticker/Ticker.ts` + `const.ts` | `targetFPMS=0.06`, `deltaTime/deltaMS/elapsedMS`, `_maxElapsedMS=100`, prioritas 50/25/0/−25/−50, linked-list listener | Ambil struktur prioritasnya, buang jam rAF-nya: pipeline kita pakai `t=frame/fps`. Render di prioritas LOW, logika jalan duluan. |
| `src/assets/Assets.ts` | `resolver` + `loader` + `cache` + `_backgroundLoader` + detections (avif/webp/mp4/webm/ogv) | Empat tanggung jawab terpisah: resolve varian → load/parse → cache per alias → unload. Bundle/manifest + background load untuk memanaskan shot berikutnya. |
| `src/filters/Filter.ts` + `FilterSystem.ts` | Filter extends Shader; `resolution/padding/antialias/blendRequired`; push/pop instruction, flip-flop render target, padding aditif, resolusi terendah menang | Filter = pecah batch + render ke tekstur antara + quad shader. Komentar kode sendiri mencatat bug: bounds global salah saat flip-flop, RenderGroup tidak bekerja dengan filter. Terapkan di level grup/shot, bukan per objek. |
| `src/extensions/Extensions.ts` | `ExtensionType` 21 kategori, singleton objek literal, `handle/handleByList/handleByMap/handleByNamedList`, `normalizeExtension` | Seluruh engine dijahit registry runtime, bukan dependensi antar-paket. |
| `src/app/Application.ts` | `init()` async → `autoDetectRenderer`, plugin via `ExtensionType.Application`, destroy urutan terbalik | Wrapper kenyamanan: renderer + stage + ticker + resize. |
| `src/culling/cullingMixin.ts` | `cullable`, `cullableChildren`, `cullArea` | Culling opt-in per objek; area eksplisit mengalahkan pengukuran bounds. |
| `src/spritesheet/Spritesheet.ts` | `SpritesheetData/FrameData`, `sheet.textures`, `sheet.animations`, `BATCH_SIZE=1000` | Atlas JSON → banyak Texture view berbagi satu source = satu batch. |

## 3. Pelajaran buat pipeline kita

1. **Batching berbasis kunci state, bukan jumlah objek.** Batch pecah hanya oleh blend mode,
   topologi, kehabisan slot tekstur, ganti batcher, atau efek (filter/mask). Di CPU headless:
   kelompokkan draw-op se-state, satu atlas untuk semua frame karakter/prop, tint/alpha tidak
   memecah batch karena masuk atribut vertex. Ganti frame = ganti UV, bukan ganti tekstur.
2. **Pisahkan struktur dari data.** `structureDidChange` vs update renderable: daftar instruksi
   datar dibangun ulang hanya saat struktur berubah; frame berikutnya cukup memperbarui elemen
   yang berubah. Ini pola cache draw-list per shot.
3. **Dirty flags + tick perubahan.** Bitmask color/blend/visible/transform dan dua tick
   (container vs view) membuat perubahan murah dideteksi tanpa membandingkan nilai.
4. **Cache layer = RenderGroup + cacheAsTexture.** Latar statis dibekukan jadi satu tekstur;
   kamera bergerak = geser grup, anak tidak dihitung ulang. Tapi render group tidak batch
   antar-grup dan filter tidak bekerja di dalamnya — pakai di level shot/lapisan besar saja.
5. **Teks kata-per-kata ala SplitText.** Hierarki baris→kata→karakter dengan anchor per segmen;
   pre-render kata/glyph sekali (model BitmapText), animasikan transform quad-nya. Jangan
   rasterisasi string per frame; sadari kerning hilang saat di-split, jadi ukur lebar kata utuh
   sebelum dipecah bila perlu presisi.
6. **Deklarasikan yang dinamis.** `dynamicProperties` partikel dan `boundsArea`/`cullArea`
   eksplisit: yang diketahui jangan diukur/di-upload ulang tiap frame.
7. **Pool & buffer tumbuh.** Objek batch, buffer atribut/indeks dipakai ulang; alokasi per frame
   mendekati nol. Terjemahan CPU: reuse array/buffer antar-frame, jangan buat-buang objek.
8. **Jam deterministik.** Struktur prioritas Ticker (interaksi > logika > render > utilitas)
   dipertahankan, sumber waktunya diganti timestep tetap.

## 4. Cakupan jujur

| Ukuran | Tercakup | Total terpetakan | Catatan |
|---|---|---|---|
| Folder tingkat atas `src/` dibuka langsung | 13 | 26 | `app, assets, culling, dom, events, extensions, filters, maths, rendering, scene, spritesheet, ticker, utils`; `color` kena 429 |
| Folder bernama di tugas | 14 | 15 | `color` gagal 429; `text` ternyata di `scene/text` dan terpetakan |
| Halaman folder GitHub dibuka | 23 | — | termasuk subfolder prioritas scene/rendering |
| Entri (file+subfolder) terpetakan dari halaman folder | ±233 | bukan total repo | total file repo tidak terpetakan (tidak clone) |
| File dibaca langsung dari GitHub | 2 | — | `Container.ts` (belum utuh, ekor terpotong ekstraksi), `Batcher.ts` (utuh 827 baris sumber) |
| File dibedah via cuplikan pencarian | ±18 | — | path + rentang baris tercatat di tabel; bukan baca utuh |

- **429**: membuka 5 folder paralel di awal semuanya 429; `scene/container` dan `ticker/Ticker.ts`
  juga 429 pada percobaan pertama; `color` 429 lagi di tengah. Sesudah jeda, pembukaan sekuensial
  dengan spasi ±12 detik berhasil untuk folder lain. `color/` tidak diulang sesuai instruksi
  pemulihan alat; isinya hanya diketahui dari impor (`color/Color.ts`).
- **Tidak terbaca**: isi file satu per satu selain dua di atas, `__tests__`/`__docs__` di tiap
  folder, backend `gl/`/`gpu/`/`canvas/` secara mendalam, `compressed-textures/` (sengaja,
  WASM), dan total jumlah file/baris `src` secara keseluruhan.
- Jadi ini bedah peta + file inti prioritas, **bukan** baca tuntas seluruh `src`.

## 5. Sisa antrean (prioritas lanjutan)

1. `src/color/` (429) dan folder atas lain yang belum dibuka: `accessibility`,
   `advanced-blend-modes`, `environment*`, `gif`, `html-source`, `math-extras`, `prepare`,
   `unsafe-eval`, `__docs__`.
2. Ekor `Container.ts` + `container-mixins/` (terutama `cacheAsTextureMixin`, `effectsMixin`,
   `collectRenderablesMixin`) dan `container/utils/` (`buildInstructions`, `validateRenderables`,
   `updateRenderGroupTransforms`, `executeInstructions`).
3. `scene/sprite/BatchableSprite.ts`, `scene/graphics/shared/` (tesselasi/earcut),
   `scene/text/canvas/` + `text-bitmap/` + `text-split/` file per file.
4. `rendering/renderers/shared/` (instructions, shader, texture, renderTarget, system) dan
   adaptor `gl/` vs `gpu/` vs `canvas/`; `rendering/mask/`, `high-shader/`.
5. `assets/loader/parsers/`, `assets/resolver/`, `assets/cache/`; `filters/defaults/`.
6. `maths/matrix/Matrix.ts`, `maths/point/ObservablePoint.ts`, `utils/pool/`.

## 6. Pembaruan antrean (sesi lanjutan 2026-12-21)

Dikerjakan hanya dengan `browser.open`/`browser.search` dari GitHub; tidak clone/instal/script/WASM.
`compressed-textures/` tetap tidak dibuka. Tempo dijaga jeda ±12–20 detik antar-buka sesudah 429.

### 6.1 `src/color/` — tuntas listing + `Color.ts` nyaris utuh

- Listing: `__docs__/`, `__tests__/`, `Color.ts`, `index.ts` saja.
- `Color.ts`: gutter sumber 1.000 baris, ekstraksi 1.708 baris, terpotong di awal `_normalize`
  (ekor `_normalize`/`_refreshInt`/`_clamp`/`isColorLike`/`Color.shared` dilengkapi cuplikan pencarian).
- Impor `colord` + plugin `names` (bukan `@pixi/colord` seperti cuplikan lama). `ColorSource` =
  string/number/number[]/Float32Array/Uint8Array/Uint8ClampedArray/HSL(A)/HSV(A)/RGB(A)/Color.
- Internal: `_components: Float32Array(4)` ternormalisasi 0–1, `_int` cache 24-bit, `_value`
  format asal dipertahankan; setter `value` meng-clone sumber dan melewati `_normalize` bila
  `_isSourceEqual` (perbandingan struktural per tipe). `multiply`/`premultiply`/`setAlpha` destruktif
  dan mengosongkan `_value=null`. `toPremultiplied(alpha, applyToRGB)` non-destruktif → `0xAARRGGBB`,
  jalan pintas alpha 1 dan 0. `toArray/toRgbArray/toUint8RgbArray(out?)` menulis ke buffer pakai-ulang
  (cache internal bila `out` kosong). `Color.shared`/`_temp` singleton sementara — jangan disimpan.
  `isColorLike` hanya cek bentuk struktural, bukan validitas nama CSS/range.
- Pelajaran: satu representasi kanonik (Float32 RGBA) + cache int + buffer out = konversi warna
  tanpa alokasi; format asal hanya untuk round-trip, bukan untuk hitung.

### 6.2 Folder atas yang tadinya belum dibuka

| Folder | Isi terpetakan | Catatan |
|---|---|---|
| `accessibility/` | `AccessibilityMixins.d.ts`, `AccessibilitySystem.ts`, `accessibilityTarget.ts`, `index.ts`, `init.ts` (+docs/tests) | Opt-in `pixi.js/accessibility`; DOM bayangan untuk screen reader/keyboard (`accessibleTitle`, `tabIndex`) |
| `advanced-blend-modes/` | 21 file `*Blend.ts` (Color, ColorBurn, ColorDodge, Darken, Difference, Divide, Exclusion, HardLight, HardMix, Lighten, LinearBurn, LinearDodge, LinearLight, Luminosity, Negation, Overlay, PinLight, Saturation, SoftLight, Subtract, VividLight) + `index.ts`, `init.ts` | Filter-based, bukan persamaan blend GPU; WebGL butuh `useBackBuffer:true` atau diam-diam fallback; tanpa side-effect import mode absen |
| `environment/` | `canvas/`, `ImageLike.ts`, `adapter.ts`, `autoDetectEnvironment.ts`, `index.ts` (+docs) | Abstraksi DOM/canvas/fetch agar jalan di browser/worker/headless |
| `environment-webworker/` | `WebWorkerAdapter.ts`, `index.ts`, `webworkerAll.ts`, `webworkerExt.ts` | Pasangan adapter untuk OffscreenCanvas/worker |
| `html-source/` | `ElementImageSource.ts`, `HTMLSource.ts`, `HTMLSourceMixins.d.ts`, `HTMLSourceTypes.ts`, `glUploadHTMLResource.ts`, `gpuUploadHTMLResource.ts`, `index.ts`, `init.ts` (+docs/tests) | Elemen HTML hidup/snapshot jadi TextureSource; uploader terpisah GL vs GPU |
| `math-extras/` | `MathExtraMixins.d.ts`, `pointExtras.ts`, `rectangleExtras.ts`, `util.ts`, `index.ts`, `init.ts` (+tests) | Metode vektor Point/Rectangle via mixin opt-in; banyak yang mengembalikan point baru (pakai argumen out untuk in-place) |
| `prepare/` | `PrepareBase.ts`, `PrepareMixins.d.ts`, `PrepareQueue.ts`, `PrepareSystem.ts`, `PrepareUpload.ts`, `index.ts`, `init.ts` (+tests) | Pre-upload tekstur/kompilasi sebelum tampil (anti-jank frame pertama); opt-in `pixi.js/prepare` |
| `unsafe-eval/` | `particle/`, `shader/`, `ubo/`, `uniforms/`, `index.ts`, `init.ts` | Pengganti jalur codegen `eval`/`new Function` untuk CSP ketat; nama folder = peringatan, isinya justru jalur aman |
| `__docs__/` | `concepts/`, `examples/`, `media/`, `migrations/` | Sumber dokumentasi, bukan kode runtime |
| `environment-browser/`, `gif/` | **429, tidak terbaca sesi ini** | Lihat cakupan jujur; dari pencarian hanya diketahui `GifSprite/GifSource` ada di modul gif opt-in |

### 6.3 Ekor `Container.ts` + mixin + utils

- Ekor `Container.ts` tetap terpotong ekstraksi di `addChild` (1.856 baris ekstraksi); dilengkapi
  cuplikan: `removeChild` splice + `renderGroup.removeChild` + emit `childRemoved`/`removed`;
  `_onUpdate(point)` hanya `_updateSkew` bila point adalah `_skew`, lalu `_didChangeId++`;
  `updateTransform(opts)` parsial; `destroy(options)` idempoten (`if destroyed return`),
  `removeChildren` massal (lebih cepat dari `removeChild` per anak), opsi children/texture/context.
  Field yang terbaca di potongan 1300–1856: `uid`, `_updateFlags=0b1111`, `renderGroup` vs
  `parentRenderGroup` + index/depth, `didChange` vs `didViewUpdate`, `includeInBuild`, `measurable`,
  `isSimple`, `updateTick=-1`, tiga matriks, `_cx/_sx/_cy/_sy` basis ternormalisasi, warna
  `localColor/groupColor/groupColorAlpha` (ABGR), `localBlendMode='inherit'`, display status 3 bit,
  dua tick perubahan + shim deprecated `_didChangeId` (12 bit + 12 bit).
- `container-mixins/` listing utuh 11 file. Dibaca utuh tiga yang diantrekan:
  - `cacheAsTextureMixin.ts` (124 baris): `cacheAsTexture(false)` = `disableRenderGroup()`;
    selain itu `enableRenderGroup()` + `renderGroup.enableCacheAsTexture(options)`.
    `updateCacheTexture` mendelegasi ke renderGroup; `cacheAsBitmap` alias deprecated.
  - `effectsMixin.ts` (439 baris): efek terurut `priority` (mask 0 < filter 1), add/remove memicu
    `_markStructureAsChanged()` (set `structureDidChange` di renderGroup pemilik/induk) +
    `_updateIsSimple()`. Mask diganti = efek lama dikembalikan ke pool `MaskEffectManager`.
    `setMask` merge options, mask null membersihkan, options tanpa mask mempertahankan mask lama.
    Setter `filters` clone+freeze array; struktur hanya berubah bila ada↔tidak ada filter
    (ganti isi filter tidak rebuild instruksi).
  - `collectRenderablesMixin.ts` (128 baris): skip bila layer beda / `globalDisplayStatus < 0b111` /
    `!includeInBuild`; `sortableChildren` sort dulu; tiga jalur: `isSimple` → rekursi anak,
    punya `renderGroup` → `renderPipes.renderGroup.addRenderGroup`, selain itu effects
    `push` berurutan → rekursi → `pop` terbalik. Catatan: mixin ini tidak menambahkan dirinya;
    leaf renderable (Sprite dsb.) yang menambahkan diri lewat pipe-nya.
- `container/utils/` listing utuh: `assignWithIgnore`, `checkChildrenDidChange`, `clearList`,
  `collectAllRenderables`, `definedProps`, `executeInstructions`, `multiplyColors`,
  `multiplyHexColors`, `updateLocalTransform`, `updateRenderGroupTransforms`, `updateWorldTransform`,
  `validateRenderables` (+tests). **Tidak ada `buildInstructions.ts`** — yang ada metode
  `RenderGroupSystem._buildInstructions()` (±L245): rebuild penuh hanya saat `structureDidChange`.
  - `validateRenderables.ts` (38 baris, utuh): loop `childrenRenderablesToUpdate`, tanya
    `pipe.validateRenderable`, berhenti di rebuild pertama, tulis hasilnya ke `structureDidChange`.
  - `executeInstructions.ts` (21 baris, utuh): loop `instructionSize`, dispatch
    `renderer[instruction.renderPipeId].execute(instruction)`. Selesai — tidak ada logika lain.
  - `updateRenderGroupTransforms.ts` (201 baris, utuh): proses `childrenToUpdate` per kedalaman,
    abaikan anak yang sudah re-parent/depth berubah, `clearList` sesudahnya; `updateTick`
    mencegah update dobel; flags color/blend/visible diwariskan ke bawah (`updateFlags |=`),
    di-reset 0 sesudah dipakai; alpha di-clamp 0–1 dan dipaket `groupColorAlpha` ABGR;
    blend `inherit` mewarisi induk; `globalDisplayStatus = local & parent`;
    renderable di-update hanya bila struktur tidak berubah. Anak renderGroup tidak dituruni di sini.

### 6.4 Sprite, Graphics, Text

- `scene/sprite/BatchableSprite.ts` utuh (55 baris): struct pool-able, `batcherName='default'`,
  `topology='triangle-list'`, `attributeSize=4`, `indexSize=6`, `packAsQuad=true`;
  `blendMode`/`color` getter langsung dari `renderable.groupBlendMode/groupColorAlpha`
  (tidak disalin — selalu segar); `reset()` mengosongkan referensi untuk pool.
- `scene/graphics/shared/` listing: `buildCommands/`, `fill/`, `path/`, `svg/`, `utils/`,
  `AbstractBatchableGraphics`, `AbstractGraphicsContextSystem`, `AbstractGraphicsPipe`,
  `BatchableGraphics`, `FillTypes`, `Graphics`, `GraphicsContext`, `GraphicsContextSystem`,
  `GraphicsPipe`, `const`. `utils/`: `buildContextBatches`, `buildGeometryFromPath`,
  `convertFillInputToFillStyle`, `generateTextureFillMatrix`, `getMaxMiterRatio`,
  `triangulateWithHoles`. Listing `buildCommands/` terpotong ekstraksi (hanya
  `buildAdaptiveQuadratic.ts` terlihat); dari impor `buildContextBatches` diketahui
  `buildCircle/buildLine/buildPolygon/buildRectangle/buildTriangle/ShapeBuildCommand`,
  peta bentuk: ellipse & roundedRectangle ikut `buildCircle`.
  - `triangulateWithHoles.ts` utuh (47 baris): `earcut(points, holes, 2)` dari `utils/utils`
    (JavaScript murni, bukan WASM), indeks digeser `verticesOffset`, vertex ditulis dengan stride.
  - `buildContextBatches`: reset array (length=0, bukan alokasi baru), instruksi texture → quad,
    fill/stroke → shapePath + hole; stroke ber-hole digambar dua kali (hole sebagai stroke sendiri).
- `scene/text/canvas/` listing: `utils/`, `BatchableText`, `CanvasTextGenerator`,
  `CanvasTextMetrics`, `CanvasTextPipe`, `CanvasTextSystem` (+tests).
  `CanvasTextPipe.ts` utuh (163 baris): `validateRenderable` = `styleKey` berubah atau
  `_didTextUpdate`; tekstur teks terkelola bersama via `canvasText.getManagedTexture` +
  reference count per `styleKey` (teks+style sama berbagi tekstur); `GCManagedHash` untuk unload;
  context loss → unload semua (canvas pool sudah dibersihkan, tidak bisa re-upload);
  resolution change hanya menyentuh teks `_autoResolution`.
- `scene/text-bitmap/` listing terpotong ekstraksi (hanya `AbstractBitmapTextPipe.ts` terlihat);
  dari cuplikan: `AbstractBitmapFont`, `BitmapFont`, `BitmapFontManager`, `BitmapText`,
  `DynamicBitmapFont`, `asset/` (parser XML/FNT), `utils/getBitmapTextLayout`.
  Pipe-nya mem-proxy ke `Graphics` (`BitmapTextGraphics`), layout per grapheme
  (`CanvasTextMetrics.graphemeSegmenter`), shader SDF hanya untuk GL/GPU (canvas tidak bisa MSDF).
- `scene/text-split/` listing utuh: `AbstractSplitText`, `SplitBitmapText`, `SplitText`, `types`
  (+tests). Konsep terkonfirmasi: hierarki lines→words→chars, anchor per segmen 0–1,
  `autoSplit` default true, eksperimental, kerning hilang; `SplitText` tiap char = `Text` penuh
  (mahal), `SplitBitmapText` untuk string panjang/banyak.

### 6.5 Rendering shared, mask, high-shader

- `rendering/renderers/shared/` listing utuh: 14 subfolder (`background`, `blendModes`, `buffer`,
  `extract`, `geometry`, `instructions`, `renderTarget`, `shader`, `startup`, `state`, `system`,
  `texture`, `utils`, `view`) + `GCSystem.ts`, `Renderable.ts`, `SchedulerSystem.ts` (+tests).
- `instructions/` hanya 3 file. `InstructionSet.ts` utuh (79 baris): array tidak pernah menyusut,
  `reset()` hanya `instructionSize=0`, `add` menulis menimpa slot lama; `destroy()` memberi tahu
  tiap pipe lewat `destroyInstructionSet?.()`; ada `renderables[]` dan `gcTick` untuk GC.
- `rendering/mask/` listing: `alpha/`, `color/`, `scissor/`, `stencil/`, `utils/`,
  `MaskEffectManager.ts`. Manager memilih implementasi via `test()` tiap ekstensi MaskEffect
  terdaftar dan mem-pool efeknya. Urutan biaya: scissor (rect sejajar sumbu, termurah) <
  stencil (bentuk Graphics, tanpa render-to-texture, 4 instruksi push/pop begin/end) <
  alpha/sprite (render mask ke tekstur + `MaskFilter` baca channel red/alpha, termahal);
  color mask = color-write-mask per channel. Mask priority 0, filter priority 1.
- `rendering/high-shader/` listing: `compiler/`, `shader-bits/`, `compileHighShaderToProgram.ts`,
  `defaultProgramTemplate.ts`. Shader disusun dari potongan (bits) yang dikompilasi ke program
  GL/GPU — satu sumber, dua backend; isi compiler/bits tidak dibedah file-per-file sesi ini.

### 6.6 Assets, filters/defaults

- `assets/loader/`: `parsers/`, `workers/`, `Loader.ts`, `types.ts`.
  `loader/parsers/`: `textures/`, `LoaderParser.ts`, `loadJson.ts`, `loadTxt.ts`, `loadWebFont.ts`
  (+tests). `assets/resolver/`: `parsers/`, `Resolver.ts`, `types.ts`.
  `assets/cache/`: `parsers/`, `Cache.ts`, `CacheParser.ts`.
- Alur parser terkonfirmasi: resolver `test(url)→parse` jadi `ResolvedAsset{alias,src,loadParser}`;
  loader `test→load→testParse→parse`, `unload` pasangan parse; cache `test(asset)→
  getCacheableAssets` (mis. spritesheet mendaftarkan semua sub-teksturnya). Satu `AssetExtension`
  mengikat cache+resolver+loader+detection sekaligus. Folder `loader/parsers/textures/` hanya
  dicatat namanya; parser tekstur terkompresi/transcoder tidak dibuka (WASM).
- `filters/defaults/` listing: `alpha/`, `blur/`, `color-matrix/`, `displacement/`, `noise/`,
  `passthrough/`, `defaultFilter.vert`. Filter bawaan sedikit dan masing-masing folder sendiri
  (shader + kelas); sisanya ekosistem eksternal.

### 6.7 Maths & pool

- `maths/matrix/Matrix.ts`: gutter 1.000 baris, ekstraksi 1.658, ekor terpotong sesudah
  `IDENTITY`/`tempMatrix`. Terbaca: `a,b,c,d,tx,ty` + `array: Float32Array` cache malas;
  `fromArray` urutan [a,b,tx,c,d,ty]; `toArray(transpose,out)`; `apply/applyInverse` dengan
  out-point pakai-ulang; `appendFrom(a,b)`; `decompose` memilih rotasi vs skew dari delta sudut
  basis (termasuk kasus cermin → scaleX negatif); `invert` tanpa cek determinan nol;
  `clone/copyTo/copyFrom/equals/isIdentity`; `Matrix.IDENTITY` getter me-reset matriks bersama
  tiap diakses (jangan disimpan/dimodifikasi).
- `maths/point/ObservablePoint.ts` utuh (302 baris): observer tunggal `_onUpdate(point)`,
  dipanggil hanya bila nilai benar berubah (cek `!==` di setter/`set`/`copyFrom`);
  `set(x)` mengisi y=x; clone bisa ganti observer. Inilah mekanisme dirty-marking Container:
  ubah position/scale/pivot/skew/origin → callback → tick/flags.
- `utils/pool/` listing terpotong ekstraksi (hanya `GlobalResourceRegistry.ts` terlihat);
  dari impor/cuplikan: `Pool.ts`, `PoolGroup.ts` (`BigPool`), `GlobalResourceRegistry.ts`.
  `PoolGroupClass` memetakan kelas→Pool, `get(Class,data)/return(item)` (return mencari pool dari
  `item.constructor`), `prepopulate`, `stats()` free/used/size. Registry global mendaftarkan
  callback `clear` per pool (mis. batchPool) agar `releaseGlobalResources` membersihkan semuanya;
  tanpa itu pool lama bocor ke aplikasi baru.

### 6.8 Cakupan jujur (pembaruan)

| Ukuran | Tercakup | Total | Catatan |
|---|---|---|---|
| Folder tingkat atas `src/` dibuka langsung | 23 | 26 | Sisa: `environment-browser`, `gif` (429 sesi ini), `compressed-textures` (sengaja, WASM) |
| Halaman listing dibuka sesi ini | 28 | — | 3 terpotong ekstraksi: `graphics/shared/buildCommands`, `scene/text-bitmap`, `utils/pool` (dilengkapi cuplikan impor/pencarian) |
| File dibaca langsung sesi ini | 13 | — | Utuh: cacheAsTextureMixin, effectsMixin, collectRenderablesMixin, validateRenderables, executeInstructions, updateRenderGroupTransforms, BatchableSprite, triangulateWithHoles, CanvasTextPipe, InstructionSet, ObservablePoint. Nyaris utuh, ekor terpotong ekstraksi: Color.ts, Matrix.ts (+ Container.ts ekor via cuplikan) |
| Kelompok cuplikan pencarian sesi ini | 10 | — | Ekor Color/Container, buildInstructions, graphics buildCommands, text-bitmap, text-split, mask, assets parser, pool, folder opt-in |
| 429 sesi ini | 2 folder | — | `environment-browser`, `gif`; sesudah jeda 45 detik + tempo jeda, folder lain berhasil. Kedua folder itu tidak diulang dalam sesi ini |

- Masih **bukan** baca tuntas seluruh `src`: isi file satu per satu di luar yang disebut,
  `__tests__`/`__docs__` per folder, backend `gl/`/`gpu/`/`canvas/` mendalam,
  `high-shader/compiler` + `shader-bits` file-per-file, `assets/loader/workers`,
  `loader/parsers/textures`, dan total file/baris repo tetap tidak terpetakan (tidak clone).

### 6.9 Sisa antrean persis

1. `src/environment-browser/` dan `src/gif/` — listing + file kunci (429 sesi ini, coba sesi berikut).
2. Ekor persis `Color.ts` (`_normalize` dst.), `Container.ts` (sesudah `addChild`), `Matrix.ts`
   (sesudah `tempMatrix`) — ekstraksi GitHub memotong; perlu jalur cuplikan per metode.
3. Listing utuh `scene/text-bitmap/`, `scene/graphics/shared/buildCommands/`, `utils/pool/`
   (terpotong ekstraksi) + file kunci `BitmapFontManager.ts`, `getBitmapTextLayout.ts`,
   `AbstractSplitText.ts`, `buildContextBatches.ts`, `Pool.ts`.
4. `rendering/high-shader/compiler/` + `shader-bits/`, `rendering/mask/{alpha,color,scissor,stencil}/`
   file per file, `rendering/renderers/shared/{shader,texture,renderTarget,system,geometry,state}/`
   file kunci, adaptor `gl/` vs `gpu/` vs `canvas/`.
5. `assets/loader/Loader.ts`, `resolver/Resolver.ts`, `cache/Cache.ts` utuh;
   `filters/defaults/{blur,color-matrix,displacement,noise}/` file kunci.
6. Folder atas file kunci yang baru listing: `accessibility/AccessibilitySystem.ts`,
   satu `advanced-blend-modes/*Blend.ts`, `environment/adapter.ts`, `html-source/HTMLSource.ts`,
   `math-extras/pointExtras.ts`, `prepare/PrepareSystem.ts`, `unsafe-eval/` subfolder.
7. `compressed-textures/` tetap di luar antrean (WASM, keputusan pengguna).

## 7. Ronde 2 (2026-12-21) — Raw GitHub + `line_start`

Metode kunci terverifikasi: `raw.githubusercontent.com/pixijs/pixijs/dev/<path>` ter-render
penuh (baris kosong ganda, jadi nomor render ≈ 2× baris sumber) dan `line_start` membuka ekor
file panjang yang dulu terpotong ekstraksi halaman GitHub. Listing folder tetap dari halaman
tree GitHub; sebagian listing lama dari cache terpotong satu entri (lihat cakupan).
Tanpa clone/instal/script; `compressed-textures/` tidak dibuka.

### 7.1 `environment-browser/` dan `gif/` (dulu 429) — listing tuntas

- `environment-browser/`: hanya `BrowserAdapter.ts`, `browserAll.ts`, `browserExt.ts`, `index.ts`.
  - `BrowserAdapter.ts` utuh (84 baris render): implementasi `Adapter` murni delegasi DOM —
    `createCanvas` (`document.createElement`), `createImage`, `getCanvasRenderingContext2D`,
    `getWebGLRenderingContext`, `getNavigator`, `getBaseUrl` (`document.baseURI ?? location.href`),
    `getFontFaceSet` (`document.fonts`), `fetch`, `parseXML` (`DOMParser`).
  - `browserExt.ts` utuh: ekstensi Environment prioritas −1, `test: () => true` (fallback terakhir),
    `load()` dynamic-import `browserAll`. `browserAll.ts` utuh: side-effect import
    accessibility/dom/events/spritesheet/rendering/filters init — inilah yang membuat fitur
    browser-only tidak masuk bundle worker.
  - `environment/adapter.ts` utuh: antarmuka `Adapter` 9 metode + singleton `DOMAdapter`
    get/set, default `BrowserAdapter`. Pelajaran: semua akses DOM lewat satu pintu sempit;
    headless/worker cukup mengganti satu objek, bukan menyebar `typeof window` di mana-mana.
- `gif/`: `GifAsset.ts`, `GifSource.ts`, `GifSprite.ts`, `index.ts`, `init.ts` (+docs/tests).
  - `GifSprite.ts` utuh (1.745 baris render): extends `Sprite`, frame = tekstur per frame dari
    `GifSource.frames[]` (`start`/`end` ms), `duration` = end frame terakhir.
    `update(ticker)`: `elapsed = animationSpeed * deltaTime / Ticker.targetFPMS`, posisi
    `localTime = currentTime % duration`, cari frame via `findIndex(start<=t<end)` (linear,
    bukan binary search). Loop → `onLoop`, non-loop → frame terakhir + `onComplete` + `stop()`.
    Ganti tekstur ditunda: `_updateFrameIndex` hanya set `dirty=true` + `onFrameChange`;
    tekstur benar-benar diganti di `onRender` (`_updateFrame`) — pola dirty-flag yang sama
    dengan Container. `play/stop` menyambung/melepas `Ticker.shared` prioritas HIGH;
    `autoUpdate` bisa dimatikan untuk jam manual/deterministik. `clone()` berbagi source,
    state playback sendiri; `destroy(destroyData)` opsional menghancurkan source bersama.
    Catatan: `fps` di options tidak dipakai di badan kelas (timing murni dari frame GIF);
    `scaleMode` deprecated sejak 8.13.0.
  - `GifSource.ts`/`GifAsset.ts`: **429 ronde ini, tidak diulang** (aturan alat); sisa persis §7.9.

### 7.2 Ekor `Color.ts` — tuntas; `Container.ts`/`Matrix.ts` — 429

- `Color.ts` ekor terbaca utuh via Raw+`line_start` (total 2.319 baris render):
  `_normalize` empat jalur — number 0..0xffffff (bit-shift /255), array/Float32Array 3–4
  (clamp 0–1, alpha default 1), Uint8/Clamped (clamp 0–255 lalu /255), string/objek lewat
  `colord` (hex string dinormalkan regex `HEX_PATTERN` dulu); gagal → throw
  `Unable to convert color`. `_refreshInt`: clamp komponen lalu
  `round(r*255)<<16|...` (komentar: agar `toNumber/toHex` sepakat dengan `toBgrNumber`).
  `_clamp` generik number|array|typed-array, **memutasi input di tempat** (array pemanggil
  ikut ter-clamp — efek samping tersembunyi). `isColorLike` murni struktural: string/number
  apa pun lolos (termasuk `'not-a-color'` dan angka >0xffffff) meski dokumentasinya
  mengklaim sebaliknya — jangan pakai sebagai validator. `toPremultiplied`: jalan pintas
  alpha 1/0, rounding `(r*alpha+0.5)|0`, hasil `0xAARRGGBB` bisa negatif sebagai int32
  (bit alpha ≥0x80) — konsumen harus memperlakukannya unsigned.
- `Container.ts` (ekor sesudah `addChild`) dan `Matrix.ts` (ekor sesudah `tempMatrix`):
  Raw kena **429** ronde ini dan tidak diulang; keduanya tetap sisa persis, bukan tuntas.

### 7.3 Text-bitmap, split, graphics batches, pool — file kunci utuh

- Listing `scene/text-bitmap/`, `graphics/shared/buildCommands/`, `utils/pool/` dari tree
  masih terpotong cache (satu entri); direkonstruksi dari impor Raw (bukan listing utuh):
  buildCommands = `buildAdaptiveQuadratic`, `buildCircle` (juga ellipse/roundedRectangle),
  `buildLine`, `buildPixelLine`, `buildPolygon`, `buildRectangle`, `buildTriangle`,
  `ShapeBuildCommand`; pool = `Pool`, `PoolGroup` (`BigPool`), `GlobalResourceRegistry`.
- `BitmapFontManager.ts` utuh (1.058 render): singleton; `getFont` memilih kunci cache
  `${family}-bitmap`, ditambah `styleKey` fill bila fill bertekstur, atau styleKey penuh
  bila ada stroke/dropShadow (tidak bisa tint), + fontStyle/Variant/Weight.
  Font dinamis dibuat malas (`DynamicBitmapFont`, `overrideSize`), `ensureCharacters(text)`
  menambah glyph yang belum ada, peringatan bila >50 font dinamis, destroy menghapus cache.
  `getLayout`: cache LRU 1.000 entri berkunci `${text}-${styleKey}-${trimEnd}`, segmentasi
  grapheme, lalu `getBitmapTextLayout`. `install` wajib `name`, `dynamicFill` otomatis dari
  `_canUseTintForStyle` (tanpa stroke, shadow hitam saja, fill putih polos).
  Pelajaran: satu atlas putih + tint jauh lebih hemat daripada atlas per warna;
  stroke/shadow memaksa bake.
- `getBitmapTextLayout.ts` utuh (692 render): layout di ruang font dasar
  (`scale = fontSize/baseMeasurementFontSize`, semua ukuran style dibagi scale).
  Collapse spasi/newline sesuai `whiteSpace`; kata dibangun terpisah (`currentWord`)
  lalu ditempel (`nextWord`) agar wrap per kata; `breakWords` memecah kata kepanjangan;
  `isBreakAfterChar` untuk peluang putus CJK; kerning dari `charData.kerning[previousChar]`;
  glyph hilang (`charData` undefined) **dilewati diam-diam**. `trimEnd` membuang spasi
  ekor baris; align center/right menggeser `charPositions`, justify mendistribusikan sisa
  lebar ke spasi (baris konten terakhir dikecualikan). Loop `chars.length+1` memaksa
  flush kata terakhir. Ini mesin layout kata-per-kata yang bisa ditiru persis untuk
  subtitle: posisi char hasil layout, bukan ukur ulang per frame.
- `AbstractSplitText.ts` utuh (1.098 render): hierarki lines→words→chars, `splitFn()`
  abstrak per backend (canvas/bitmap). Anchor diterapkan sebagai `element.origin` dari
  bounds lokal (`min + size*anchor`), bukan pivot. Ganti `text` menghancurkan semua segmen
  (`_canReuseChars=false`); ganti `style` hanya menghancurkan container word/line dan
  memakai ulang char. `autoSplit=false` = manual `split()`. Catatan rapuh: `split()`
  memaksa ketiga anchor setter walau opsi anchor tidak diberikan — subclass wajib
  mengisi default, kalau tidak `_setOrigin` membaca `value.x` dari undefined.
- `buildContextBatches.ts` utuh (517 render): `shapeBuilders` registry ekstensi
  `ExtensionType.ShapeBuilder` (bentuk kustom bisa didaftarkan). Reset array dengan
  `length=0`. Instruksi texture → quad rectangle + UV tekstur; fill/stroke → per primitif:
  `build` titik → transform matriks → triangulasi (earcut bila ada hole) atau
  `buildLine`/`buildPixelLine` (topology `line-list`) → UV (matriks fill atau simple) →
  `BatchableGraphics` dari `BigPool` dengan offset/atribut/indeks. Stroke ber-hole digambar
  dua kali. Komentar TODO di kode sendiri: titik dibangun dua kali (fill+stroke) dan
  transform hole belum diterapkan di `getHoleArrays` — bug/limitasi yang diakui.
- `Pool.ts` utuh (268 render): stack LIFO (`_index` sebagai penunjuk), `get` pop atau
  `new` + `init?.(data)`, `return` = `reset?.()` lalu push, `prepopulate`,
  `totalSize/Free/Used`, `clear` memanggil `destroy` hanya pada item bebas.
  Tanpa cek double-return: mengembalikan item yang sama dua kali membuat dua `get`
  menyerahkan objek yang sama — disiplin pemanggil adalah satu-satunya penjaga.

### 7.4 High-shader, mask, renderers shared + adaptor

- `high-shader/compiler/` listing utuh: `utils/`, `compileHighShader.ts`, `types.ts`.
  Keduanya dibaca utuh. Bit = potongan vertex/fragment dengan slot
  `header/start/main/end`. `compileHighShader` (WebGPU) mengompilasi inputs/outputs dulu,
  `compileHighShaderGl` melewatinya; keduanya menyuntik bit ke hook template
  (`compileHooks`→`addBits`→`injectBits`, isi utils belum dibedah).
  **Temuan cache**: kedua fungsi berbagi `cacheMap` dengan kunci yang sama
  (id bit terurut + teks template) — hasil GL dan GPU untuk template+bit yang sama bisa
  saling menimpa/mengembalikan versi backend yang salah; urutan bit juga hilang dari kunci
  (di-sort) padahal urutan suntikan berpengaruh. Cache tidak pernah dibersihkan.
- `shader-bits/` listing terpotong (hanya `generateTextureBatchBit.ts` terlihat) dan file
  itu kena 429; daftar bit lengkap = sisa.
- Mask per strategi, listing utuh: `alpha/` (`AlphaMask`, `AlphaMaskPipe`),
  `stencil/` (`StencilMask`, `StencilMaskPipe`, `CanvasStencilMaskPipe`, `StencilMaskTypes`),
  `scissor/` (hanya `ScissorMask`), `color/` (`ColorMask`, `ColorMaskPipe`,
  `CanvasColorMaskPipe`, `ColorMaskTypes`). `ScissorMask.ts` utuh: Effect prioritas 0,
  pipe `scissorMask`, mask container dimatikan `renderable/measurable`, bounds dan
  hit-test didelegasikan; `reset()` mengembalikan `measurable` tapi **tidak**
  mengembalikan `renderable=false` — asimetri yang perlu diingat saat mask dipakai ulang.
  Pipe alpha/stencil/color belum dibaca file-per-file.
- `renderers/shared/shader/` listing: `utils/`, `Shader`, `ShaderOverrides`, `ShaderSystem`,
  `UboSystem`, `UniformGroup`, `const`, `types`. `shared/texture/`: `sources/`, `utils/`,
  `CanvasPool`, `CubeTexture`, `GenerateCanvas`, `RenderTexture`, `RenderableGCSystem`,
  `Texture`, `TextureGCSystem`, `TextureMatrix`, `TexturePool`, `TextureStyle`,
  `TextureUvs`, `TextureView`, `const`. `shared/system/`: `utils/`, `AbstractRenderer`,
  `SharedSystems`, `System`, `SystemRunner`. (geometry/state/renderTarget belum listing ronde ini.)
- Adaptor listing utuh: `gl/` = subfolder buffer/context/geometry/renderTarget/shader/state/
  texture + `GlBackBuffer/ColorMask/Encoder/Limits/Stencil/UboSystem`, `GlRenderTarget`,
  `WebGLRenderer`, `const`. `gpu/` = buffer/pipeline/renderTarget/shader/state/texture +
  `BindGroup/GpuColorMask/GpuDevice/GpuEncoder/GpuLimits/GpuStencil/GpuUboSystem`,
  `GpuExtensions`, `GpuUniformBatchPipe`, `RenderBundle`, `WebGPURenderer`.
  `canvas/` jauh lebih ramping: renderTarget/texture/utils + `CanvasContext/LimitsSystem`,
  `CanvasRenderer` — bukti struktural canvas adalah backend tereduksi (tanpa shader/state/
  pipeline). Isi file adaptor belum dibedah.

### 7.5 Assets: Loader/Resolver/Cache

- `Cache.ts` utuh (381 render): dua Map — `_cache` (kunci→aset) dan `_cacheMap`
  (alias→{keys,cacheKeys}) agar `remove(alias)` menghapus semua sub-aset turunan parser
  (mis. frame spritesheet). Parser pertama yang `test`-nya lolos menang; tanpa parser,
  semua alias menunjuk nilai yang sama. `get` yang meleset hanya warn di debug dan
  mengembalikan undefined; `set` menimpa kunci lama dengan warn saja. Tanpa reference
  counting — menghapus alias yang masih dipakai tidak dicegah.
- `Loader.ts` utuh (888 render): `promiseCache` per URL absolut = aset yang sama tidak
  pernah dimuat dua kali bersamaan. Parser dipilih dari `data.parser` eksplisit atau
  `test` pertama yang lolos; sesudah `load`, **semua** parser ditawari `testParse/parse`
  berurutan (rantai transformasi, parser terakhir yang parse jadi pemilik `unload`).
  Strategi gagal `throw|skip|retry` (default throw, retry 3× jeda 250ms); retry menghapus
  promiseCache agar percobaan baru benar-benar memuat ulang. Progress berbobot
  `progressSize`. `unload` menunggu promise selesai lalu memanggil `parser.unload`.
  Jebakan: `load` dedup cek `assets[asset.src]` sebelum await, jadi duplikat dalam satu
  batch tetap berbagi promiseCache (aman), tapi hasil akhir hanya satu entri per src.
- `Resolver.ts` nyaris utuh (1.662 render; tengah render ±655–1000 belum terbaca):
  alias→daftar varian, `prefer` (priority format/resolution) menyaring varian berurutan,
  hasil di-cache di `_resolverHash` dan dibatalkan saat `prefer`/`add` berubah.
  `createStringVariations` mengembangkan pola `{png,webp}`; parser URL mengekstrak
  format/resolusi `@2x` dari nama file. Bundle/manifest: id gabungan `bundle-asset`
  dengan connector yang bisa diganti (divalidasi round-trip saat diset).
  `resolve` kunci tak dikenal mengembalikan kunci itu sendiri sebagai src (tanpa error).
  `_getPreferredOrder` memilih prefer pertama yang formatnya cocok dengan salah satu
  varian — prefer untuk format lain diam-diam diabaikan. `basePath/rootPath` dan
  `defaultSearchParams` (kecuali data:/blob:) ditempel di `_buildResolvedAsset`.

### 7.6 Filters/defaults + file kunci folder atas

- `filters/defaults/blur/` listing: `gl/`, `gpu/`, `BlurFilter`, `BlurFilterPass`, `const`.
  `BlurFilterPass.ts` utuh (507 render): program GL/GPU digenerate per arah+kernelSize
  (5–15). Dua jalur apply: legacy (strength/passes rata) vs optimized (strength awal
  `strength/sqrt(Σσ²)` lalu dihalving tiap pass — variansi Gaussian aditif, hasil akhir
  sama dengan pass lebih sedikit efektif). Flip-flop satu `TexturePool` texture,
  blend dimatikan di pass antara, WebGPU perlu UBO resource diset ulang tiap pass.
  `padding = 1 + |blur|*2`, `quality` = jumlah pass. Filter default lain
  (color-matrix/displacement/noise/alpha/passthrough) belum dibaca.
- `AccessibilitySystem.ts` sebagian besar terbaca (render 0–700 dan 1200–1709; tengah
  700–1200 belum): lapisan DOM bayangan di atas canvas, aktif saat Tab (atau
  `enabledByDefault`), mati saat mouse bergerak; hook sentuh untuk mobile; div per
  container accessible dari pool per `accessibleType`, atribut ARIA disesuaikan per
  browser (Chrome/Firefox/IE), klik/fokus DOM diterjemahkan balik jadi event federated
  Pixi (`click/pointertap/tap`, `mouseover/mouseout`); update di `postrender` runner,
  Android di-throttle 2fps. Hanya terdaftar untuk WebGL/WebGPU system, bukan canvas.
- `OverlayBlend.ts` utuh sebagai wakil advanced-blend-modes: kelas tipis di atas
  `BlendModeFilter`, rumus overlay per channel ditulis dua kali (GLSL + WGSL),
  terdaftar sebagai ekstensi BlendMode bernama `overlay`; tanpa side-effect import
  mode ini tidak ada. Biaya = filter (baca back-buffer), bukan blend persamaan GPU.
- `HTMLSource.ts` utuh (766 render): eksperimental HTML-in-Canvas; elemen DOM hidup di
  dalam `<canvas content="drawable">` jadi TextureSource (prioritas deteksi −10, paling
  akhir; img/video/canvas ditolak karena punya source khusus). Event `paint` →
  `update()` hanya bila elemen berubah; `requestPaint()` manual untuk animasi;
  konstruktor throw bila elemen tidak di dalam canvas pemilik. Tanpa API browser ini,
  uploader throw saat render pertama — jangan jadikan fondasi pipeline.
- `pointExtras.ts` utuh (249 render): mixin vektor add/subtract/multiply/multiplyScalar/
  dot/cross/normalize/magnitude/project/reflect/rotate, semua menerima `outPoint`
  opsional (tanpa out = alokasi baru). `normalize` vektor nol dan `project` onto nol
  menghasilkan NaN (tanpa penjaga); `reflect` mengasumsikan normal ternormalisasi.
- `PrepareSystem.ts` utuh (114 render): cangkang tipis di atas `PrepareUpload`,
  terdaftar WebGL/WebGPU saja; logika antrean ada di `PrepareBase/Queue/Upload`
  (belum dibaca).
- `unsafe-eval/init.ts` utuh (113 render): monkey-patch prototype —
  menonaktifkan cek unsafe-eval di `AbstractRenderer`/`UboSystem` dan mengganti
  generator codegen (`_generateUniformsSync`, `_generateUboSync` STD40/WGSL,
  `_generateShaderSync`, `generateParticleUpdate`) dengan polyfill tanpa `eval`.
  Isi polyfill per subfolder (particle/shader/ubo/uniforms) belum dibaca;
  pola ini = jalur CSP ketat dengan biaya kecepatan sync.

### 7.7 Pelajaran tambahan buat pipeline kita

1. **Satu pintu DOM** (`Adapter`/`DOMAdapter` + browserExt fallback): lingkungan
   headless cukup satu objek pengganti; fitur browser-only di-dynamic-import terpisah.
2. **Dirty-flag untuk ganti frame**: tandai kotor saat logika berubah, terapkan tekstur
   saat render — sama di GifSprite dan Container.
3. **Layout teks sekali, posisi char disimpan** (`getBitmapTextLayout` + LRU layout):
   subtitle kata-per-kata = layout ter-cache + animasi transform, bukan ukur ulang.
4. **Atlas putih + tint** untuk teks/karakter; stroke/shadow memaksa bake terpisah.
5. **Cache harus tahu turunannya** (`_cacheMap` alias→cacheKeys) agar unload bersih;
   promiseCache mencegah muat ganda; retry harus membuang promise gagal.
6. **Waspadai cache shader bersama antar-backend** dan kunci yang membuang urutan —
   kunci cache harus memuat backend + urutan bila keduanya berpengaruh.
7. **Pool tanpa penjaga double-return** dan `_clamp` yang memutasi input: disiplin
   kepemilikan harus eksplisit di kode kita, jangan meniru kelonggarannya.

### 7.8 Cakupan jujur ronde 2

| Ukuran | Tercakup | Catatan |
|---|---|---|
| Listing folder dibuka ronde ini | 16 | env-browser, gif, high-shader/compiler, mask×4, blur, shared shader/texture/system, gl, gpu, canvas; 5 listing terpotong cache (text-bitmap, buildCommands, pool, shader-bits, unsafe-eval/shader) direkonstruksi dari impor, bukan utuh |
| File Raw dibaca utuh ronde ini | 21 | BrowserAdapter, browserAll, browserExt, GifSprite, BitmapFontManager, getBitmapTextLayout, AbstractSplitText, buildContextBatches, Pool, compileHighShader, compiler/types, ScissorMask, Cache, Loader, BlurFilterPass, OverlayBlend, adapter, HTMLSource, pointExtras, PrepareSystem, unsafe-eval/init |
| File Raw nyaris utuh | 3 | Color (ekor tuntas ronde ini; tengah dari ronde sebelumnya), Resolver (tengah render ±655–1000 belum), AccessibilitySystem (tengah render 700–1200 belum) |
| 429 ronde ini | 5 file | GifSource, GifAsset, Container, Matrix, generateTextureBatchBit; sesudah jeda 20–45 detik folder lain berhasil; file 429 tidak diulang sesuai aturan alat |
| Folder atas `src/` kini terpetakan | 25/26 | sisa hanya `compressed-textures` (sengaja, WASM) |

Tetap bukan baca tuntas seluruh `src`: mayoritas file per folder belum dibuka satu-satu,
`__tests__`/`__docs__` dilewati, adaptor gl/gpu/canvas baru listing.

### 7.9 Sisa antrean persis sesudah ronde 2

1. 429 ronde ini: `gif/GifSource.ts`, `gif/GifAsset.ts`, ekor `Container.ts` sesudah
   `addChild`, ekor `Matrix.ts` sesudah `tempMatrix`,
   `high-shader/shader-bits/generateTextureBatchBit.ts` + listing utuh shader-bits.
2. Listing utuh `scene/text-bitmap/`, `graphics/shared/buildCommands/`, `utils/pool/`
   (tree terpotong cache; coba lagi sesi berikut) + file buildCommands satu-satu.
3. Tengah `Resolver.ts` (render ±655–1000) dan `AccessibilitySystem.ts` (render 700–1200).
4. `high-shader/compiler/utils/` (addBits/compileHooks/compileInputs/compileOutputs/injectBits),
   `compileHighShaderToProgram.ts`, `defaultProgramTemplate.ts`.
5. Mask pipe file-per-file: AlphaMaskPipe, StencilMaskPipe, ColorMaskPipe (+varian canvas),
   `mask/utils/`.
6. `renderers/shared/{geometry,state,renderTarget,buffer,background,blendModes,extract,startup,utils,view}/`
   listing + file kunci; isi adaptor `gl/` vs `gpu/` vs `canvas/` (WebGLRenderer,
   WebGPURenderer, CanvasRenderer, encoder/pipeline).
7. `filters/defaults/{color-matrix,displacement,noise,alpha,passthrough}/` + BlurFilter/gl/gpu generator.
8. `prepare/PrepareBase|PrepareQueue|PrepareUpload.ts`, polyfill `unsafe-eval/{particle,shader,ubo,uniforms}/`,
   `assets/loader/workers/` dan parser tekstur non-WASM.
9. `compressed-textures/` tetap di luar antrean (WASM, keputusan pengguna).

## 8. Ronde 3 (2026-12-21) — tutup sisa ronde 2

Metode sama: Raw GitHub + `line_start` untuk ekor/tengah file panjang, API contents
(`api.github.com/repos/pixijs/pixijs/contents/<path>?ref=dev`) untuk listing utuh.
Hanya `browser.open`/`browser.search`; tanpa clone/instal/script; `compressed-textures/`
tidak dibuka (WASM).

### 8.1 `gif/GifSource.ts` + `GifAsset.ts` — tuntas (dulu 429)

- `GifSource.ts` utuh (417 baris render): parse via `gifuct-js` (`parseGIF` +
  `decompressFrames(gif, true)`), dengan perbaikan manual bug gifuct-js#30: graphic
  control extension yang hilang diwarisi dari frame sebelumnya.
- Komposit frame di CPU: canvas utama + patchCanvas; tiap frame patch ditempel di
  `dims.left/top`, lalu **seluruh** canvas disalin jadi canvas+`CanvasSource`+`Texture`
  baru per frame (satu tekstur penuh per frame, bukan atlas/UV). Disposal: type 2
  (default bila hilang) = clear seluruh canvas sesudah snapshot; type 3 = simpan
  `previousFrame` sebelum tempel lalu pulihkan; type 0/1 = biarkan (akumulasi).
  Catatan: disposal 2 di sini membersihkan full-canvas, bukan hanya rect frame —
  GIF dengan patch parsial + disposal 2 akan kehilangan latar frame sebelumnya.
- Timing: `delay` per frame dari GIF, fallback `1000/fps` (fps default 30);
  `start/end` kumulatif ms, `duration` = end frame terakhir.
- `destroy()`: destroy semua tekstur (`texture.destroy(true)`), nol-kan frame/texture
  array dan field via `Object.assign` (field `readonly` ditimpa paksa).
- `GifAsset.ts` utuh (78 render): `AssetExtension` opt-in; detection selalu true dan
  menambah format `'gif'`; loader test ekstensi `.gif` atau `data:image/gif`,
  fetch via `DOMAdapter` → arrayBuffer → `GifSource.from(buffer, asset.data)`;
  unload = `asset.destroy()`. Tidak ada cache/resolver parser khusus.
- Pelajaran: model frame GIF Pixi = pre-komposit semua frame jadi tekstur sendiri-sendiri
  di muka (memori besar, playback murah). Untuk pipeline kita: komposit sekali di
  persiapan shot, jangan per frame render; disposal semantics harus eksplisit.

### 8.2 Ekor `Container.ts` dan `Matrix.ts` — tuntas

- `Container.ts` total 4.072 baris render; ekor sesudah `addChild` (render ±1956–4072)
  terbaca utuh. Isi: `removeChild` (+ detach dari render layer), `_onUpdate`
  (skew → `_updateSkew`, tick++, daftarkan ke parentRenderGroup sekali lewat
  `didChange`), `enable/disableRenderGroup` (RenderGroup dari `BigPool`,
  `groupTransform` ditukar `Matrix.IDENTITY` ↔ `relativeGroupTransform`, keluar-masuk
  parentRenderGroup), getter/setter transform (x/y/position/rotation/angle/pivot/skew/
  scale/origin — lazy-alloc ObservablePoint menggantikan default bersama; pivot+origin
  bersama hanya diperingatkan di debug), width/height/getSize/setSize (mengubah scale
  dari bounds lokal), `_updateSkew` (basis `_cx/_sx/_cy/_sy` dari rotation±skew),
  `updateTransform` parsial, `setFromMatrix`→`decompose`, `updateLocalTransform`
  (cache per `_didContainerChangeTick`; rumus tx/ty memuat offset pivot dan origin
  sekaligus), alpha/tint (jalur cepat number: `bgr2rgb` langsung, komentar hemat
  ~40ns/set di jumlah partikel; selain itu `Color.shared`), blendMode, visible/culled/
  renderable (bit toggle `^=` sesudah cek sama; ketiganya set `structureDidChange`
  di parentRenderGroup), `isRenderable`, `destroy` idempoten, dan registrasi
  12 mixin di akhir file.
- Temuan/rapuh: (1) `worldTransform` hanya dihitung bila ada `renderGroup` atau
  `parentRenderGroup`; container lepas mengembalikan matriks cache lama (bisa basi).
  (2) `updateTransform` menyentuh semua getter scale/skew/pivot/origin sehingga
  mengalokasikan ObservablePoint default walau opsi itu tidak diberikan.
  (3) `isRenderable` hanya cek status lokal + `groupAlpha>0`, bukan status global/induk.
  (4) Setter `scale` mengganti default dengan `ObservablePoint(0,0)` (bukan 1,1) lalu
  langsung set/copy — aman hanya karena kedua cabang menulis x dan y.
  (5) `destroy` men-null-kan effects/position/scale/pivot/origin/skew sebelum
  destroy anak dan emit `destroyed`; handler yang menyentuh properti itu akan crash.
- `Matrix.ts` total 1.951 baris render; ekor terbaca utuh: `invert` (tanpa cek
  determinan nol → Infinity/NaN), `isIdentity`/`identity`/`clone`/`copyTo`/`copyFrom`/
  `equals` (semua eksak `===`, tanpa epsilon), `toString` hanya debug,
  `Matrix.IDENTITY` dan `Matrix.shared` sama-sama mengembalikan matriks bersama yang
  di-reset `identity()` tiap akses — menyimpan referensinya = aliasing bug;
  `identityMatrix`/`tempMatrix` dideklarasikan sesudah kelas di akhir file.

### 8.3 Shader-bits: listing utuh + `generateTextureBatchBit.ts` tuntas

- Listing API utuh: 6 file — `colorBit.ts`, `generateTextureBatchBit.ts`,
  `globalUniformsBit.ts`, `localUniformBit.ts`, `roundPixelsBit.ts`, `textureBit.ts`.
- `generateTextureBatchBit.ts` utuh (338 render): dua generator ter-cache per
  `maxTextures` (cache GL dan GPU terpisah). GPU/WGSL: binding `textureSourceN`+
  `textureSamplerN` berpasangan di group 1, sampling via `switch vTextureId`
  (kasus terakhir jadi `default`) dengan `textureSampleGrad` + derivatif `dpdx/dpdy`
  yang dihitung sebelum branch (menghindari masalah mipmap di dalam control flow
  non-uniform). GL/GLSL: `uniform sampler2D uTextures[maxTextures]`, rantai
  if/else `vTextureId < i.5`. Keduanya menyuntik roundPixels di slot vertex `end`.
- Rancu nama: atribut `aTextureIdAndRound` — `.x` adalah flag round, `.y` adalah
  texture id (kebalikan urutan namanya). Kedua bit bernama sama `'texture-batch-bit'`
  untuk GL dan GPU; digabung temuan ronde 2 soal `cacheMap` compile bersama,
  nama bit tidak membedakan backend maupun `maxTextures`.
- Pelajaran: batch multi-tekstur = satu draw dengan id tekstur per vertex +
  branch sampling; di CPU headless padanannya: satu pass, pilih sumber per piksel/quad
  dari id, derivatif/LOD diputuskan sebelum branch.

### 8.4 Listing utuh text-bitmap / buildCommands / pool (API contents)

- `scene/text-bitmap/` 13 entri: `AbstractBitmapFont`, `AbstractBitmapTextPipe`,
  `BitmapFont`, `BitmapFontManager`, `BitmapText`, `CanvasBitmapTextPipe`,
  `DynamicBitmapFont`, `GpuBitmapTextPipe`, `TextBitmapMixins.d.ts`, `__tests__/`,
  `asset/`, `init.ts`, `utils/`. Catatan: tidak ada `GlBitmapTextPipe` terpisah —
  hanya Canvas dan Gpu (GL tampaknya berbagi jalur Gpu/abstract).
- `scene/graphics/shared/buildCommands/` 12 file: `ShapeBuildCommand`,
  `buildAdaptiveBezier`, `buildAdaptiveQuadratic`, `buildArc`, `buildArcTo`,
  `buildArcToSvg`, `buildCircle`, `buildLine` (terbesar, ±17,5 KB), `buildPixelLine`,
  `buildPolygon`, `buildRectangle`, `buildTriangle`. Jadi kurva adaptif dan arc
  punya builder sendiri, bukan hanya bentuk dasar rekonstruksi ronde 2.
- `utils/pool/` 4 entri: `GlobalResourceRegistry`, `Pool`, `PoolGroup`, `__tests__/`
  — mengonfirmasi rekonstruksi ronde 2 persis.

### 8.5 Tengah `Resolver.ts` tuntas; `AccessibilitySystem.ts` 429

- `Resolver.ts` render 600–1245 terbaca (total 1.662), menutup celah tengah ronde 2:
  `removeAlias` (hanya hapus mapping, aset cache tetap hidup; kondisional terhadap
  `_resolverHash[alias]`), `addManifest`/`addBundle` (alias ganda: nama polos +
  `bundleId-assetId`; bentuk record dikonversi), `add` (variasi string `{png,webp}`,
  parser URL pertama yang test-nya lolos, merge data/format/loadParser dari src objek,
  alias tak terdefinisi = throw, `_assetMap[alias]` ditimpa + `_resolverHash` dibuang).
- Rapuh: (1) `removeAlias(alias, asset)` membandingkan dengan `_resolverHash` yang
  hanya terisi sesudah `resolve` — alias belum pernah di-resolve tidak akan terhapus
  walau asset-nya benar. (2) `addManifest`/`addBundle` menimpa daftar bundle tapi
  alias bundle lama tetap tertinggal di `_assetMap`. (3) Di `add`, variabel
  `data/format/userDefinedLoadParser/userDefinedParser` dimutasi di dalam loop src
  sehingga nilai dari satu varian src bocor ke varian berikutnya.
- `AccessibilitySystem.ts` tengah (render 700–1200): Raw kena **429 ronde ini,
  tidak diulang** sesuai aturan alat; tetap sisa persis.

### 8.6 High-shader compiler/utils + template — tuntas

- Listing `compiler/utils/` kena 429 ronde ini (tidak diulang); lima file yang
  diantrekan dibaca langsung utuh: `addBits`, `compileHooks`, `injectBits`,
  `compileInputs`, `compileOutputs`. `compileHighShaderToProgram.ts` (120 render)
  dan `defaultProgramTemplate.ts` (237 render) juga utuh.
- Template: hook `{{header}} {{start}} {{main}} {{end}}` (+ `{{struct}} {{in}}
  {{return}}` khusus WGSL). Urutan penting: `vColor` di-reset sesudah `start`
  (bit start tidak bisa menetapkan warna), MVP dihitung sesudah `main`, `end`
  sesudah posisi final (tempat roundPixels), fragment `finalColor = outColor*vColor`
  sebelum `end`. `outColor` tidak diinisialisasi — bit yang lupa menulisnya =
  warna tak terdefinisi.
- `compileHighShaderToProgram`: `globalUniformsBit` selalu disisipkan pertama;
  GPU entryPoint `main` vertex+fragment; GL menyebar hasil compile ke `GlProgram`.
- `compileHooks`: regex `{{(.*?)}}`, nama hook dibersihkan dari `{()}` saja
  (spasi di dalam hook akan membuat nama tidak cocok dengan bit).
- `addBits`: hook dicocokkan case-insensitive, tapi pembersihan `@in/@out` dari
  header hanya bila nama persis `'header'`; hook tak dikenal hanya warn di debug
  dan **dibuang diam-diam** di produksi; komentar penanda nama bit disisipkan.
- `injectBits`: `String.replace` hanya mengganti kemunculan pertama tiap hook,
  dan pola `$` di kode shader suntikan (`$&`, `$'` dst.) akan ditafsirkan replace —
  shader berisi `$` bisa rusak diam-diam.
- `compileInputs` (WGSL): `@in` dikumpulkan dari template lalu header bit,
  diberi `@location(i)` menurut urutan (atau urutan alfabet bila `sort`);
  tanpa dedup — `@in` ganda = parameter ganda.
- `compileOutputs` (WGSL vertex): `@out` diurutkan alfabet, builtin tanpa location,
  sisanya `@location` berurutan; struct VSOutput + deklarasi `var` + return
  dibangkitkan dari daftar yang sama (sort berulang di tempat). Ia mengganti
  `{{start}}` template dengan deklarasi var — jadi ketersediaan hook `start`
  untuk bit vertex GPU bergantung urutan compile di `compileHighShader`
  (perlu verifikasi ulang urutan persisnya; dicatat sebagai pertanyaan terbuka,
  bukan klaim bug).
- Pelajaran: compiler shader berbasis string-replace itu rapuh di tepi
  (hook hilang, `$`, duplikat) tapi sangat sederhana; kunci cache dan urutan bit
  adalah bagian dari semantik, bukan detail.

### 8.7 Mask pipe file-per-file (alpha/stencil/color)

- `AlphaMaskPipe.ts` utuh (579 render): alpha mask diimplementasikan sebagai
  `FilterEffect` berisi `MaskFilter` (channel default `'red'`, inverse dari
  `_maskOptions`). Dua jalur: mask sprite langsung dipakai sebagai sprite filter;
  mask container di-render dulu ke tekstur pool seukuran bounds global yang
  di-`ceil`, dengan `globalUniforms.push({offset: bounds, worldColor: putih})`,
  lalu sprite filter diposisikan di `bounds.minX/minY`. Instruksi:
  pushMaskBegin → (renderables mask) → pushMaskEnd → isi → popMaskEnd
  (tipe `popMaskBegin` ada tapi tidak pernah diterbitkan). Batch di-break di
  kedua sisi, `canBundle:false`. WebGL perlu `finishRenderPass` manual sebelum
  pop render target, WebGPU blit otomatis.
- Pooling hati-hati: efek dari `BigPool`, tapi pengembalian ditunda ke
  `postrender` karena uniform buffer WebGPU baru dibaca saat submit — memakai
  ulang efek di frame yang sama membuat semua mask membaca matriks filter
  terakhir (komentar menyebut #12145). `reset()` memarkir filter ke sprite
  placeholder `Texture.EMPTY` agar efek pool tidak mem-pin sprite/tekstur mask
  lama. Terdaftar untuk WebGL+WebGPU+Canvas pipes.
- `StencilMaskPipe.ts` utuh (359 render): mask digambar dengan colorMask=0,
  blend `'none'`, mode stencil ADD; sesudahnya MASK_ACTIVE/INVERSE_MASK_ACTIVE
  dan colorMask=0xF. Depth/stencil buffer dibuat JIT (`ensureDepthStencil`).
  Pop menggambar ulang instruksi mask yang sama (disalin referensinya dari
  rentang instruksi push) dengan mode REMOVE, atau clear stencil bila stack 0.
  `maskStackIndex` disimpan per render target GPU.
- Rapuh stencil: (1) pop menyalin instruksi sambil memajukan
  `maskData.instructionsStart++` — rentang sumber terkonsumsi; pemakaian ulang
  efek yang sama di build berikutnya bergantung push menulis ulang start.
  (2) Instruksi `popMaskEnd` diterbitkan **tanpa** field `inverse`, padahal
  execute membacanya untuk memulihkan mode — mask bersarang dengan inverse
  akan pulih ke mode normal. (3) `popMaskBegin` membawa inverse tapi execute
  tidak memakainya.
- `ColorMaskPipe.ts` utuh (184 render): stack channel 4-bit, push = AND dengan
  mask (bersarang hanya bisa mempersempit), instruksi hanya diterbitkan bila
  nilai berubah, `buildStart` reset ke 0xF. State stack dihitung saat build,
  execute hanya `colorMask.setMask`. Batch break tetap dilakukan walau
  instruksi tidak diterbitkan.
- Pelajaran: tiga strategi mask = tiga titik biaya yang sama seperti ronde 2,
  tapi detailnya menunjukkan biaya tersembunyi: alpha = filter+tekstur antara,
  stencil = gambar mask dua kali, color = nyaris gratis tapi hanya channel.
  Penundaan pool sampai postrender adalah pola umum untuk sumber daya yang
  masih dibaca GPU sesudah CPU selesai menulis instruksi.

### 8.8 Shared geometry/state/renderTarget + adaptor gl/gpu/canvas

- Listing API: `shared/geometry/` = `Geometry.ts`, `const.ts`, `utils/`;
  `shared/state/` = `State.ts`, `const.ts`, `getAdjustedBlendModeBlend.ts`,
  `__tests__/`; `shared/renderTarget/` = `GlobalUniformSystem.ts`,
  `RenderTarget.ts` (±21 KB), `RenderTargetSystem.ts` (±48 KB, terbesar),
  `isRenderingToScreen.ts`.
- `State.ts` utuh (472 render): state GPU dipaket ke bitmask `data`
  (blend/offset/culling/depthTest/winding/depthMask, layout di `STATE_BITS`
  sebagai sumber kebenaran bersama sistem cache). Tapi `blendModeId` dan nilai
  `polygonOffset` **tidak** masuk `data` — membandingkan `data` saja tidak cukup.
  Blend mode tak dikenal/advanced jatuh ke id 0 (`normal`); `overlay` ada di tabel
  walau implementasinya filter. `State.default2d` singleton bersama yang mutable.
  Setter boolean toggle bit hanya bila berubah; `blendMode='none'` mematikan blend,
  `polygonOffset!=0` menyalakan offsets.
- `Geometry.ts` utuh (728 render): atribut bernama → `Buffer` + format/stride/offset/
  instance/divisor (divisor WebGL-only); `indexCount` memungkinkan menggambar
  prefix index buffer bersama (pool quad batch) tanpa re-upload; `vertexCount`
  di-cache dan diturunkan dari atribut non-instance pertama
  (`data.length / (stride/4 || size)` — mengasumsikan elemen 4 byte);
  bounds di-cache, dihitung dari atribut bernama persis `'aPosition'`;
  buffer update/change menandai bounds+vertexCount kotor dan emit `update`;
  `_gpuData` per renderer + GC (`autoGarbageCollect`, `_gcLastUsed`);
  destroy melepas listener buffer sebelum unload agar buffer bersama tidak
  memanggil geometri mati. Rapuh: `addAttribute` menimpa nama lama tanpa melepas
  buffer/listener lama; `addIndex` push buffer tanpa dedup/listener.
- Adaptor file kunci utuh ketiganya, pola sama (daftar sistem/pipe/adaptor +
  `extensions.handleByNamedList` + `extensions.add` saat modul dimuat):
  - `CanvasRenderer` (224 render): SharedSystems + 4 sistem canvas
    (context/limits/texture/renderTarget), 8 pipe (blendMode, batcher, sprite,
    renderGroup, alphaMask, canvasStencilMask, canvasColorMask, customRender),
    2 adaptor (batch, graphics). Tidak ada pipe filter/mesh/text bawaan di daftar
    ini — mereka masuk lewat ekstensi/init lain.
  - `WebGLRenderer` (352 render): SharedSystems + 14 sistem GL (ubo, backBuffer,
    context, limits, buffer, texture, renderTarget, geometry, uniformGroup,
    shader, encoder, state, stencil, colorMask), pipe = SharedRenderPipes,
    adaptor batch/mesh/graphics. Encoder GL meniru paradigma WebGPU agar pipe
    bersama bisa jalan di kedua backend.
  - `WebGPURenderer` (344 render): SharedSystems + 13 sistem GPU (ubo, encoder,
    device, limits, buffer, texture, renderTarget, shader, state, pipeline,
    colorMask, stencil, bindGroup), pipe = SharedRenderPipes +
    `GpuUniformBatchPipe`, adaptor batch/mesh/graphics. Tidak ada sistem geometry/
    backBuffer/uniformGroup terpisah — digantikan pipeline+bindGroup.
- Pelajaran: renderer = komposisi registry, bukan kelas monolit; perbedaan backend
  terlihat dari daftar sistemnya. Untuk pipeline kita: satu daftar tahap bersama +
  adaptor per keluaran (preview/final) dengan kemampuan yang dinyatakan eksplisit,
  bukan if-backend tersebar.

### 8.9 Filters/defaults lain

- Listing API: `color-matrix/` = `ColorMatrixFilter.ts` (±39 KB, preset),
  `.frag`, `.wgsl`, tests; `displacement/` = `DisplacementFilter.ts`, `.vert`,
  `.frag`, `.wgsl`, tests; `noise/` = `NoiseFilter.ts`, `.frag`, `.wgsl`
  (tanpa tests); `alpha/` = `AlphaFilter.ts`, `.frag`, `.wgsl`, tests;
  `passthrough/` = `PassthroughFilter.ts`, `.frag`, `.wgsl`.
  Pola: tiap filter menulis shader dua kali (GLSL + WGSL), vertex bersama
  `defaultFilter.vert` kecuali displacement punya vertex sendiri.
- `DisplacementFilter.ts` utuh (459 render): map dari sprite (R=geser X, G=geser Y),
  scale default 20, uniform `uFilterMatrix` dihitung ulang tiap `apply` lewat
  `calculateSpriteMatrix`, `uRotation` = basis worldTransform ternormalisasi
  (tetap matriks nol bila scale sprite 0). Efek samping konstruktor:
  `sprite.renderable=false`. Sumber tekstur diperbarui tiap apply, sampler/style
  tidak. Scale berupa objek dipakai apa adanya (tidak di-clone).
- `noise.frag` utuh: hash `fract(sin(dot(co, vec2(12.9898,78.233)))*43758.5453)`
  dari `gl_FragCoord.xy * uSeed`, satu `diff` monokrom ditambahkan ke RGB sesudah
  un-premultiply alpha lalu di-premultiply lagi. Seed 0 = noise konstan;
  pola terikat piksel layar, bukan UV — bergerak relatif terhadap objek saat
  objek bergerak. Untuk film deterministik: seed per frame dari nomor frame,
  bukan waktu.
- `ColorMatrixFilter.ts` dan kelas Alpha/Noise/Passthrough belum dibaca utuh
  ronde ini (listing + shader noise saja); masuk sisa.

### 8.10 Prepare + unsafe-eval polyfill

- `PrepareBase.ts` utuh (408 render): antrean upload async, maks
  `uploadsPerFrame=4` (static, bisa diubah global), diproses lewat
  `Ticker.system` prioritas UTILITY lalu `setTimeout(0)`; dedupe per `uid`
  sebelum jalan; semua promise `upload()` di-resolve bersama saat antrean kosong.
  Rapuh: `destroy()` tidak me-resolve promise yang menunggu (menggantung
  selamanya), tidak ada jalur reject bila upload throw, `queue.shift()` O(n).
- `PrepareQueue.ts` utuh (219 render): resolusi sumber → item antrean
  (sprite/tiling/mesh → texture source, Text → dirinya, Graphics → context,
  AnimatedSprite → semua frame). Rapuh: cabang AnimatedSprite **tidak terjangkau**
  karena AnimatedSprite adalah Sprite dan cabang Sprite lebih dulu — hanya
  tekstur frame aktif yang disiapkan. `resolveGraphicsContextQueueItem` hanya
  mengembalikan tekstur pertama dan mengasumsikan fill selalu punya texture.
- `PrepareUpload.ts` utuh (183 render): upload = `texture.initSource`,
  `renderPipes.text/bitmapText/htmlText.initGpuText`, graphics context
  `getGpuContext` + upload semua tekstur instruksi texture/fill.
  Cabang BitmapText/HTMLText tidak pernah terisi dari `PrepareQueue`
  (yang hanya memasukkan Text) kecuali subclass lain; fill tanpa texture
  akan crash di `texture.source`. Konteks graphics yang sudah destroy dilewati.
- `unsafe-eval/` listing subfolder utuh: `shader/` 1 polyfill + tests,
  `uniforms/` 2 file, `ubo/` 2 file + tests, `particle/` 2 file.
  Tiga generator dibaca utuh:
  - `generateShaderSyncPolyfill` (190 render): loop grup/resource shader,
    dispatch per tipe (UniformGroup non-UBO → updateUniformGroup; UBO/BufferResource
    → bindUniformBlock bila program mendeklarasikannya; TextureSource/View →
    bind ke unit `textureCount` + set uniform sampler bila ada;
    TextureStyle → no-op dengan TODO). Rapuh: `textureCount` hanya naik bila
    uniform sampler ditemukan, padahal bind sudah terjadi — tekstur berikutnya
    bisa menimpa unit yang sama.
  - `generateUniformsSyncPolyfill` (127 render): peta nama→fungsi upload dipilih
    sekali dari parser yang cocok; kopling indeks `uniformParsers[j]` ↔
    `uniformParserFunctions[j]` rapuh, tipe tak dikenal menghasilkan fungsi
    undefined yang crash saat sync, bukan saat generate.
  - `generateParticleUpdatePolyfill` (107 render): pisah properti dynamic/static,
    tiap properti jadi fungsi update dengan offset+stride terhitung di muka;
    jalur tanpa codegen tetap menghindari hitung ulang layout per frame.
- Pelajaran: polyfill tanpa eval = tabel dispatch yang dibangun sekali;
  biayanya loop+branch per sync, bukan per piksel. Pola yang sama untuk
  pipeline kita bila codegen tidak diinginkan: bangun rencana sekali, eksekusi
  tabelnya tiap frame.

### 8.11 Varian canvas mask (pelengkap 8.7)

- `CanvasStencilMaskPipe.ts` utuh (724 render): stencil di Canvas2D =
  `context.clip()` dari path Graphics mask (rect/roundedRect/circle/ellipse/
  triangle/polygon dibangun manual; stroke diubah jadi segitiga lewat
  `buildLine` lalu path per segitiga; hole memakai clip `evenodd`).
  Hanya mask Graphics yang didukung, inverse diabaikan — keduanya warn sekali
  lalu diam. Stack boolean mengingat clip benar-benar terjadi agar pop
  seimbang (save/restore).
- `CanvasColorMaskPipe.ts` utuh (169 render): logika stack channel disalin
  persis dari versi GPU, tapi `execute` no-op — color mask di canvas diam-diam
  tidak berpengaruh, batch tetap di-break. Duplikasi logika stack di dua file.

### 8.12 Cakupan jujur ronde 3

| Ukuran | Tercakup | Catatan |
|---|---|---|
| File Raw dibaca utuh ronde ini | 28 | GifSource, GifAsset, generateTextureBatchBit, compileHighShaderToProgram, defaultProgramTemplate, addBits, compileHooks, injectBits, compileInputs, compileOutputs, AlphaMaskPipe, StencilMaskPipe, ColorMaskPipe, CanvasStencilMaskPipe, CanvasColorMaskPipe, State, Geometry, CanvasRenderer, WebGLRenderer, WebGPURenderer, DisplacementFilter, noise.frag, PrepareBase, PrepareQueue, PrepareUpload, generateShaderSyncPolyfill, generateUniformsSyncPolyfill, generateParticleUpdatePolyfill |
| Ekor/tengah ditutup | 3 | Container sesudah addChild (total 4.072 render), Matrix (total 1.951), Resolver tengah (600–1245 dari 1.662) |
| Listing API contents utuh | 16 | shader-bits, text-bitmap, buildCommands, pool, shared geometry/state/renderTarget, filters color-matrix/displacement/noise/alpha/passthrough, unsafe-eval shader/uniforms/ubo/particle |
| 429 ronde ini | 2 | Tengah AccessibilitySystem, listing compiler/utils; tidak diulang sesuai aturan alat, file independen lain dilanjutkan sesudah jeda ±12–25 detik |
| Pencarian | 1 | Tidak menghasilkan cuplikan berguna untuk compiler/utils |

- Antrean §7.9 yang kini **tuntas**: GifSource/GifAsset, ekor Container/Matrix,
  generateTextureBatchBit + listing shader-bits, listing text-bitmap/buildCommands/
  pool, tengah Resolver, compiler/utils (5 file) + compileHighShaderToProgram +
  defaultProgramTemplate, mask pipe alpha/stencil/color + varian canvas,
  listing shared geometry/state/renderTarget + State/Geometry utuh, tiga renderer
  adaptor, listing filters/defaults lain + DisplacementFilter/noise.frag,
  PrepareBase/Queue/Upload, listing unsafe-eval + 3 generator polyfill.
- Tetap bukan baca tuntas seluruh `src`: mayoritas file per folder belum dibuka
  satu-satu, `__tests__`/`__docs__` dilewati, total file/baris repo tidak
  terpetakan (tidak clone).

### 8.13 Sisa antrean persis sesudah ronde 3

1. Tengah `accessibility/AccessibilitySystem.ts` (render 700–1200, 429 ronde ini)
   dan listing utuh `high-shader/compiler/utils/` (429; lima file dikenal sudah
   dibaca, file lain di folder itu belum terkonfirmasi) + verifikasi urutan
   compileInputs/Outputs vs injectBits di `compileHighShader.ts` (hook `start`
   vertex GPU).
2. Mask: `mask/utils/`, kelas efek `AlphaMask`/`StencilMask`/`ColorMask`/
   `ScissorMask` (selain ScissorMask ronde 2), `MaskEffectManager` utuh,
   `filters/mask/MaskFilter`.
3. Shared renderer lain: `buffer/`, `background/`, `blendModes/`, `extract/`,
   `startup/`, `utils/`, `view/` listing+file kunci; `renderTarget/RenderTarget.ts`,
   `RenderTargetSystem.ts`, `GlobalUniformSystem.ts` utuh; `geometry/const.ts` +
   `geometry/utils/`; `state/const.ts` + `getAdjustedBlendModeBlend.ts`;
   `shader/` dan `texture/` file per file.
4. Isi sistem adaptor: encoder/pipeline/bindGroup/state/texture/shader GL vs GPU
   vs canvas file per file (baru kelas renderer-nya yang utuh).
5. Filters: `ColorMatrixFilter.ts` utuh, `AlphaFilter/NoiseFilter/PassthroughFilter`
   + shader `.frag/.wgsl` sisanya, blur `gl/`+`gpu/` generator + `BlurFilter.ts`.
6. Unsafe-eval: `ubo/generateUboSyncPolyfill.ts`, `uboSyncFunctions.ts`,
   `uniformSyncFunctions.ts`, `particleUpdateFunctions.ts`.
7. BuildCommands file per file (12 file), text-bitmap file selain
   BitmapFontManager/getBitmapTextLayout, `assets/loader/workers/` dan parser
   tekstur non-WASM.
8. `compressed-textures/` tetap di luar antrean (WASM, keputusan pengguna).

## 9. Ronde penutup (2026-12-21) — sisa §8.13

Metode sama: Raw GitHub + `line_start`, API contents untuk listing. Hanya membaca;
tidak clone/instal/script. Parser tekstur terkompresi/transcoder (`compressed-textures/`,
Basis/KTX2) **dilewati dan dicatat** sesuai keputusan WASM pengguna. Ronde ini tidak
kena 429.

### 9.1 Tengah `AccessibilitySystem.ts` — tuntas; `compiler/utils` — tuntas

- Tengah render 650–1302 terbaca, menutup celah 700–1200: `_deactivate` melepas div
  pool + parent tapi listener keydown sengaja dipertahankan agar Tab mengaktifkan lagi;
  `_updateAccessibleObjects` rekursi hanya bila `visible && accessibleChildren`, menandai
  `_renderId`; `postrender` membuang container yang tidak ter-update frame ini
  (div kembali ke pool), memosisikan div dari `hitArea`+worldTransform atau bounds.
- Rapuh: `postrender` memakai `activeIds.add(this._children.indexOf(child))` di dalam
  loop (O(n²)); posisi hitArea hanya memakai `wt.a/wt.d` (rotasi/skew diabaikan, lebar
  negatif bila scale negatif); `_capHitArea` memutasi rectangle bounds yang diberikan;
  `init()` di akhir melepas dirinya dari runner postrender (dipasang lagi oleh
  `_initAccessibilitySetup`).
- Listing API `high-shader/compiler/utils/` utuh: hanya 6 file — lima yang sudah dibaca
  ronde 3 + `formatShader.ts` (63 render, dibaca utuh: pretty-print shader dengan
  split `[\n{}]` + indentasi; merusak string/komentar berisi kurung, hanya untuk debug).
- Verifikasi urutan compile (pertanyaan terbuka §8.6) **terjawab**: `compileHighShader`
  menjalankan `compileInputsAndOutputs` (yang di dalamnya `compileOutputs` mengganti
  `{{start}}` template vertex dengan deklarasi `var` output) **sebelum** `compileBits`
  menyuntik bit. Akibatnya slot `start` bit vertex WebGPU tidak pernah menemukan hook-nya
  dan dibuang (warn hanya di debug) — bit yang menulis kode di `vertex.start` diam-diam
  tidak jalan di GPU, jalan di GL. Ditambah temuan ronde 2: `cacheMap` bersama GL/GPU
  dengan kunci bit terurut (urutan + backend hilang dari kunci), cache tak pernah dibersihkan.

### 9.2 Mask: utils, kelas efek, manager, MaskFilter — tuntas

- `mask/utils/` hanya 2 file, keduanya utuh: `addMaskBounds` (44 render) dan
  `addMaskLocalBounds` (99 render). Keduanya menyalakan `mask.measurable=true` sesaat
  untuk mengukur lalu mematikannya — tanpa try/finally, jadi exception saat ukur
  meninggalkan mask measurable. Versi lokal menghitung matriks relatif ke root dengan
  rekursi parent (root sendiri tidak ikut) dan pool bounds/matrix.
- `MaskEffectManager.ts` utuh (155 render): test ekstensi MaskEffect dicoba urut
  registrasi, yang pertama lolos menang, efek diambil dari `BigPool`. Rapuh: `init()`
  hanya sekali — kelas mask yang diregistrasi sesudah `getMaskEffect` pertama tidak
  pernah masuk daftar test. Tanpa test yang lolos, item dikembalikan apa adanya.
- `AlphaMask.ts` utuh (169 render): `test` hanya Sprite, tapi `init` juga mendukung
  container (`renderMaskToTexture`). `reset()` hanya memulihkan `measurable`, tidak
  `renderable/includeInBuild/inverse/channel` — state bocor ke pemakaian pool berikutnya.
  `addBounds` melewatkan mask inverse, `addLocalBounds` tidak; `containsPoint`
  mengabaikan inverse.
- `StencilMask.ts` utuh (144 render): test = Container apa pun (jadi urutan registrasi
  menentukan Sprite jadi alpha atau stencil); reset-nya lengkap (measurable +
  includeInBuild). `ColorMask.ts` utuh (81 render): test = number, tanpa `reset()`,
  dan `mask: 0` falsy sehingga konstruktor tidak meng-init.
- `filters/mask/MaskFilter.ts` utuh (325 render) + `mask.frag` utuh: channel red/alpha,
  inverse, clamp frame via `step()` berjumlah, hasil premultiplied `original * a`.
  `setSprite`/`apply` me-rebind tekstur tiap pakai; tekstur hancur degradasi ke
  `Texture.EMPTY` + warn debug. Opsi `scale` di interface tidak dipakai; `uAlpha`
  tidak pernah diubah dari 1. `clipToViewport:false`.

### 9.3 Shared renderer: listing lengkap + file kunci

- Listing API utuh: `buffer/` (Buffer, BufferResource, const, utils/),
  `background/` (BackgroundSystem), `blendModes/` (BlendModePipe),
  `extract/` (ExtractSystem ±28,6 KB, GenerateTextureSystem ±10,5 KB),
  `startup/` (HelloSystem), `utils/` (createIdFromString, parseFunctionBody),
  `view/` (View, ViewSystem).
- `BlendModePipe.ts` utuh (441 render): advanced blend = renderable berurutan
  dikumpulkan ke satu FilterEffect per mode (di-cache `_filterHash`), batch di-break
  di kedua sisi. **Bug nyata**: `popBlendMode` membaca
  `this._blendModeStack[this._activeBlendMode.length - 1]` — panjang string nama mode,
  bukan panjang stack — jadi mode yang dipulihkan sesudah pop praktis selalu salah/
  `normal`. Pop kembali ke mode advanced juga tidak memulai ulang filter (renderable
  null), dan `buildStart`/`prerender` tidak mereset stack.
- `buffer/Buffer.ts` utuh (756 render): CPU data + descriptor + event
  change/update/unload/destroy; `shrinkToFit`, GC hanya bila ada data CPU (buffer
  GPU-only tidak pernah di-GC). Rapuh: `setDataWithSize` membandingkan `length`
  bukan `byteLength` (ganti tipe elemen sama-panjang tidak terdeteksi resize),
  `descriptor.size` diisi byteLength penuh bukan `size` yang diminta, event `change`
  tetap diterbitkan walau `syncGPU=false`; `dataInt32` mengabaikan byteOffset/length
  view asal.
- `BackgroundSystem.ts` utuh (295 render): warna+alpha+clearBeforeRender.
  `options.background || options.backgroundColor` membuat warna 0 (hitam eksplisit)
  jatuh ke fallback; setter `color` menimpa alpha dari sumber warna.
- `renderTarget/RenderTargetSystem.ts` utuh (2.308 render, 4 potongan): bind/push/pop
  dengan BindState yang bisa di-capture (`getBindState`, replay `CLEAR.NONE`),
  frame mip-0 → viewport ter-clamp (rounding `+0.5` lalu trunc — negatif bias),
  proyeksi dari ukuran viewport saja (offset frame ditangani viewport),
  `isFrontFaceInverted = flipY XOR (WebGL && !isRoot)`, hash surface→RenderTarget,
  GC hash GPU target, copyToTexture/copyDepthTexture, ensureDepthStencil JIT.
  Rapuh: dokumentasi mengklaim bind idempoten tapi kode selalu memanggil
  `adaptor.startRenderPass` (reuse-nya di adaptor, bukan di sini); `clear(target)`
  memakai viewport binding saat ini walau target lain; `copyToTexture` memutasi
  `size/originSrc/originDest` pemanggil (versi depth justru memakai lokal);
  `ensureDepthStencil` me-restart pass di mip 0, bukan mip aktif; `pop()` yang
  tidak seimbang melempar sesudah stack terlanjur kosong; surface tak dikenal
  menghasilkan RenderTarget null yang tetap disimpan di hash.
- `renderTarget/GlobalUniformSystem.ts` utuh (466 render): stack data global
  (proyeksi, world transform, world color, resolution, offset) + pool UniformGroup/
  BindGroup yang di-reset per render. Rapuh: `worldColor || warisan` membuat warna 0
  tidak bisa diset; `pop()` underflow menghasilkan undefined (crash di jalur WebGL);
  `bind()` tidak mendorong stack sehingga pewarisan membaca puncak stack, bukan bind
  terakhir; proyeksi/resolution di-alias, bukan disalin; offset hanya menggeser
  tx/ty (tidak dirotasi/diskala); `destroy()` tidak menghancurkan isi pool.

### 9.4 Filters/defaults — tuntas kelasnya

- `AlphaFilter.ts` utuh (246 render): alpha grup utuh (bukan per elemen) — pola yang
  benar untuk fade satu kesatuan. Setter tidak meng-clamp walau dokumentasi bilang begitu.
- `NoiseFilter.ts` utuh (393 render): seed default `Math.random()` — **tidak
  deterministik** kecuali seed diset; digabung shader ronde 3 (hash dari
  `gl_FragCoord * uSeed`), pola terikat piksel layar. Buat film: seed = fungsi nomor frame.
- `PassthroughFilter.ts` utuh (67 render): filter identitas, tetap membayar biaya
  render-to-texture bila dipakai.
- `BlurFilter.ts` utuh (905 render): dua pass X→temp→Y (temp dari TexturePool),
  blend mode hanya di pass terakhir, padding `max(|blurX|,|blurY|)*2`.
  Rapuh: konstruktor memakai `BlurFilterPass.defaultOptions`, bukan
  `BlurFilter.defaultOptions` (mengubah yang terakhir tidak berpengaruh);
  `repeatEdgePixels` hanya mengubah padding jadi 0 — clamp tepi di shader selalu aktif;
  getter `strength` melempar error bila X≠Y; strength 0/0 tetap menjalankan pass X.
- Generator blur GL utuh: `generateBlurVertSource` (131 render, offset kernel
  dihitung di vertex, kernel genap asimetris, tanpa validasi) dan
  `generateBlurFragSource` (80 render, bobot Gaussian simetris, clamp
  `uInputClamp` selalu; kernelSize di luar tabel crash di `kernel.length`).
- `ColorMatrixFilter.ts` utuh (2.052 render): matriks 5×4 + alpha blend, preset
  brightness/tint/greyscale/blackAndWhite/hue/contrast/saturate/desaturate/negative/
  sepia/technicolor/polaroid/toBGR/kodachrome/browni/vintage/colorTone/night/
  predator/lsd/reset. Pelajaran: grade warna satu matriks yang dikomposisi di CPU
  (`multiply`) jauh lebih murah daripada rantai filter. Rapuh/dokumentasi salah:
  metode mengembalikan void walau contoh memakai chaining; `greyscale(scale)` =
  `scale*(r+g+b)` per channel (putih di scale 1/3, bukan luminansi); `contrast(0)`
  adalah normal, bukan flat gray; `negative` memakai kolom alpha (`-r + a`), bukan
  offset 1; `colorTone`/`night` memperlakukan 0 sebagai default (`||=`);
  baris alpha `colorTone` merusak alpha; setter `matrix` tidak memanggil `update()`.

### 9.5 Unsafe-eval polyfill — tuntas

- `ubo/generateUboSyncPolyfill.ts` utuh (253 render): tabel dispatch dibangun sekali
  (parser → fungsi, offset terhitung di muka), varian STD40 dan WGSL beda padding.
  Tipe tak dikenal = fungsi undefined yang crash saat sync, bukan saat generate;
  ukuran elemen array STD40 dibekukan dari panjang nilai saat generate.
- Tiga tabel auto-generated dibaca utuh sampai ekor: `ubo/uboSyncFunctions.ts`
  (500 render; i32 ditulis lewat Float32Array, slot padding tidak dinolkan),
  `uniforms/uniformSyncFunctions.ts` (625 render; dirty-check per komponen untuk
  skalar/vektor, matriks/array selalu upload, array u32 keliru memakai
  `uniform1iv` bukan `uniform1uiv`), `particle/particleUpdateFunctions.ts`
  (231 render; aVertex/aPosition/aRotation/aUV/aColor ditulis per 4 vertex quad,
  aVertex mengabaikan rotasi atlas `texture.rotate`).

### 9.6 BuildCommands — 12/12 file utuh

- `ShapeBuildCommand.ts` (33 render): kontrak `build(shape, points)->bool` +
  `triangulate(points, vertices, stride, offset, indices, offset)`.
- Bentuk dasar: `buildRectangle` (161; menolak w/h ≤ 0, triangulasi quad urut ulang),
  `buildTriangle` (117), `buildPolygon` (84; earcut via triangulateWithHoles),
  `buildCircle` (402; juga ellipse/roundedRectangle — jumlah segmen
  `ceil(2.3*sqrt(rx+ry))` untuk deviasi ±0,029 satuan lokal, **tidak sadar skala
  zoom**, triangulasi fan dari pusat rata-rata titik). Semua `build` menulis
  `points[0..]` tanpa memotong sisa array lama — pemanggil wajib me-reset panjang.
- Kurva: `buildAdaptiveQuadratic` (256) dan `buildAdaptiveBezier` (473) — subdivisi
  de Casteljau adaptif ala AGG, toleransi jarak dari `bezierSmoothness`, skala
  hardcoded 1 (toleransi satuan lokal, bukan piksel layar), batas rekursi 8 yang
  membuang titik diam-diam (jadi chord lurus).
- Arc: `buildArc` (110; langkah ∝ akar pangkat tiga radius, sudut >2π tidak
  dinormalisasi), `buildArcTo` (124; tangen canvas, degenerat → lineTo),
  `buildArcToSvg` (471; konversi endpoint→center SVG, pecah per 90°, aproksimasi
  bezier κ=0,5519; radius 0 kembali tanpa garis ke endpoint; objek `out` bersama).
- Garis: `buildPixelLine` (101; line-list 1px, mengasumsikan stride vertex 2) dan
  `buildLine` (1.032 render, terbesar): stroke jadi pasangan vertex triangle-strip
  dengan cap butt/square/round, join miter/bevel/round, alignment yang dibalik
  mengikuti orientasi poligon, path tertutup ditangani menyisipkan titik tengah
  segmen terakhir, segitiga luas-nol dibuang di akhir. Rapuh: segmen panjang-nol
  menghasilkan NaN (pembagian dist 0), satu titik tidak ditangani, akuntansi
  `indexCount` manual rapuh. Pelajaran buat kita: stroke vektor = geometri strip
  yang dibangun sekali per bentuk, bukan digambar ulang per frame; yang berubah
  per frame cukup transform + warna di atribut.

### 9.7 Text-bitmap — file kunci tuntas

- Listing `asset/` (bitmapFontTextParser, bitmapFontXMLParser,
  bitmapFontXMLStringParser, loadBitmapFont) dan `utils/` (bitmapTextSplit,
  getBitmapTextLayout, resolveCharacters) utuh via API.
- `BitmapText.ts` utuh (476 render): bounds dari `BitmapFontManager.measureText`,
  stroke menambah lebar/tinggi sekali (bukan dua sisi), anchor Y asimetris terhadap
  offsetY, setter resolution no-op + warn.
- `AbstractBitmapTextPipe.ts` utuh (429 render): teks di-proxy ke `Graphics`
  (satu instruksi texture per glyph, tint bila font putih), layout dihitung langsung
  (bukan lewat cache LRU manager). **Penting buat teks kata-per-kata**: posisi glyph
  di-`Math.round` — animasi subpiksel akan patah-patah; yang dianimasikan harus
  transform quad/kata, bukan posisi glyph mentah. Rapuh: ganti anchor tidak
  memvalidasi ulang (TODO di kode), customShader SDF tidak pernah dilepas saat font
  berganti non-SDF, `_updateDistanceField` mengasumsikan font ada di Cache sebagai
  `${fontFamily}-bitmap` (font MSDF hasil load bisa tidak ada → crash), skala dunia
  dirata-rata dx/dy (anisotropik salah).
- `DynamicBitmapFont.ts` utuh (884 render): atlas shelf-packing 512×512, padding 4
  + stroke/shadow, italic dapat lebar glyph 2×, halaman baru saat penuh, glyph
  kosong (spasi/tab/newline) tanpa tekstur, advance dari `measureText` asli.
  **Bug kerning**: arah kedua memakai total `first+second` yang sama lalu menulis
  `kerning[second][first]` — kerning dianggap simetris, padahal pasangan terbalik
  belum diukur. Biaya kerning O(baru × semua) measureText. Glyph lebih lebar dari
  halaman meluber tanpa penanganan.

### 9.8 Assets parser non-WASM + adaptor kunci

- `loader/parsers/textures/` listing utuh: loadSVG, loadTextures, loadVideoTextures,
  utils/ — tidak ada parser terkompresi di sini; yang terkompresi ada di
  `compressed-textures/` (WASM, dilewati). `loadTextures.ts` utuh (338 render):
  worker ImageBitmap → createImageBitmap → Image; resolusi dari `@2x` URL;
  unload = destroy(true). Rapuh: gambar rusak yang `complete` langsung resolve;
  `resolution ||` menolak 0. `loadJson.ts` utuh (72 render): tanpa cek
  `response.ok`. `loader/workers/` listing utuh: WorkerManager +
  checkImageBitmap.worker + loadImageBitmap.worker.
- Adaptor: listing `gl/` root dan `gpu/pipeline/` utuh. `GlEncoderSystem.ts` utuh
  (136 render): encoder GL adalah shim immediate-mode agar pipe bersama jalan —
  bind shader → bind geometry → set state → draw; `firstInstance` diabaikan,
  state opsional meninggalkan state lama. `gpu/pipeline/PipelineSystem.ts` dibaca
  kepala + mekanisme kuncinya (512 dari 1.447 render): cache pipeline dua tingkat
  dengan kunci integer terpaket (geometryLayout+shaderKey, drawState
  override/state/blend/topology, globalState format/stencil/colorMask/MSAA/
  invertFrontFace), interning id format warna, `bakeOverridesIntoSource` untuk
  Safari (regex nama override tidak di-escape; literal f32 NaN/Infinity tidak valid
  WGSL); `contextChange` tidak membersihkan cache layout/binding-names.
  Pelajaran: kunci cache state harus memuat **semua** yang memengaruhi hasil —
  Pixi sendiri berulang kali menambah field (flipY, format depth) setelah bug.

### 9.9 Cakupan jujur ronde penutup

| Ukuran | Tercakup | Catatan |
|---|---|---|
| File Raw dibaca utuh ronde ini | 45 | formatShader, compileHighShader, compileOutputs, addMaskBounds, addMaskLocalBounds, MaskEffectManager, AlphaMask, StencilMask, ColorMask, MaskFilter, mask.frag, BlendModePipe, Buffer, BackgroundSystem, RenderTargetSystem, GlobalUniformSystem, AlphaFilter, NoiseFilter, PassthroughFilter, BlurFilter, ColorMatrixFilter, generateBlurVertSource, generateBlurFragSource, generateUboSyncPolyfill, uboSyncFunctions, uniformSyncFunctions, particleUpdateFunctions, 12 buildCommands, BitmapText, AbstractBitmapTextPipe, DynamicBitmapFont, loadTextures, loadJson, GlEncoderSystem |
| Potongan ditutup | 2 | Tengah AccessibilitySystem (650–1302); kepala+cache PipelineSystem (0–512 dari 1.447) |
| Listing API contents utuh | 19 | compiler/utils, mask/utils, filters/mask, shared buffer/background/blendModes/extract/startup/utils/view, blur/gl, unsafe-eval uniforms/particle, text-bitmap asset/utils, assets textures/workers, gl root, gpu/pipeline |
| 429 ronde ini | 0 | Tempo sekuensial; tidak ada file yang perlu diulang |
| WASM dilewati | 1 kelompok | `compressed-textures/` + transcoder Basis/KTX2 — dicatat, tidak dibuka |

Antrean §8.13 yang kini **tuntas**: tengah AccessibilitySystem, listing+isi
compiler/utils, mask/utils + kelas efek + manager + MaskFilter, listing shared
buffer/background/blendModes/extract/startup/utils/view + Buffer/BlendModePipe/
Background/RenderTargetSystem/GlobalUniformSystem utuh, filters/defaults kelas
alpha/noise/passthrough/blur/color-matrix + generator blur GL, unsafe-eval
ubo/uniforms/particle, buildCommands 12/12, text-bitmap file kunci
(BitmapText/AbstractBitmapTextPipe/DynamicBitmapFont + listing asset/utils),
parser tekstur non-WASM (listing + loadTextures) + loadJson + listing workers.

### 9.10 Sisa persis sesudah ronde penutup

1. Adaptor file-per-file di luar GlEncoderSystem + kepala PipelineSystem:
   `gl/{buffer,context,geometry,renderTarget,shader,state,texture}/` dan sistem
   root GL lain (BackBuffer/Limits/Stencil/Ubo/ColorMask), `gpu/{buffer,renderTarget,
   shader,state,texture}/` + GpuEncoder/Device/Limits/Stencil/ColorMask/Ubo/
   BindGroup/RenderBundle + ekor PipelineSystem (512–1447), sistem `canvas/`.
2. Shared lain: `shader/` + `texture/` + `system/` file per file,
   `renderTarget/RenderTarget.ts`, `extract/{Extract,GenerateTexture}System.ts`,
   `view/{View,ViewSystem}.ts`, `startup/HelloSystem.ts`, `utils/` 2 file,
   `buffer/{BufferResource,const,utils/}`, `geometry/{const,utils/}`,
   `state/{const,getAdjustedBlendModeBlend}`.
3. Filters: shader `.frag/.wgsl/.vert` sisa (alpha/color-matrix/displacement/
   noise/passthrough/mask vert+wgsl), blur `gpu/` generator + `const.ts`,
   `filters/blend-modes/BlendModeFilter`.
4. Text-bitmap: AbstractBitmapFont, BitmapFont, CanvasBitmapTextPipe,
   GpuBitmapTextPipe, `asset/` 4 parser, `utils/{bitmapTextSplit,resolveCharacters}`.
5. Assets: loadSVG, loadVideoTextures, loadTxt, loadWebFont, WorkerManager +
   2 worker, `resolver/parsers/`, `cache/parsers/`, detections.
6. `compressed-textures/` tetap di luar antrean (WASM, keputusan pengguna).
   `__tests__`/`__docs__` per folder tetap dilewati; total file/baris repo tidak
   terpetakan (tidak clone) — jadi tetap bukan baca tuntas seluruh `src`.
