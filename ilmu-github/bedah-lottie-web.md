# Bedah lottie-web `player/js` — baris per baris (sebagian, jujur)

Dibaca 2026-12-21 langsung dari halaman GitHub `airbnb/lottie-web`
(browser.open/browser.search saja; tautan file GitHub diikuti dari halaman
DeepWiki repo ini dan dari URL blob yang muncul verbatim di hasil pencarian).
Tidak diinstal, tidak di-clone, tidak ada script repo yang dijalankan.
WASM tidak dipakai. Catatan sebelumnya: `lottie-web.md` di folder ini
(elements/utils kemarin kena 429).

- Branch default terkonfirmasi dari halaman repo: **`master`**,
  commit `bede03d25d232826e0c9dca1733d542d8a7754fb`, MIT, 33.241 bintang.
- **429 terjadi berulang** di layanan browser (paging AnimationItem,
  halaman DeepWiki Shape Properties, DeepWiki SVG Renderer). Sesuai aturan:
  dicatat, lanjut ke file independen, dicoba lagi dengan jeda — sebagian
  berhasil sesudah jeda (AnimationItem tuntas, renderer tuntas).
  Dua permintaan yang kena 429 tidak diulang persis sama.
- **Listing folder `player/js/` dari halaman GitHub master tidak berhasil
  diambil** (pencarian tidak mengembalikan URL tree; yang kembali halaman
  repo/README). Jadi **total file `player/js` tidak terverifikasi** —
  angka "tercakup/total" di bawah memakai penyebut yang jujur:
  file yang terpetakan namanya dari listing lama + import + pencarian,
  bukan total repo. Jangan kutip sebagai total resmi.

## Peta folder (dari catatan kemarin + import file yang dibaca + pencarian)

```
player/js/
  3rd_party/   BezierEaser.js, seedrandom.js, transformation-matrix.js, howler.js
  animation/   AnimationItem.js, AnimationItemWorkerOverride.js,
               AnimationManager.js, AnimationManagerWorkerOverride.js
  effects/     (EffectsManagerPlaceholder, SliderEffect, ... dari pencarian)
  elements/    BaseElement, CompElement, ImageElement, ShapeElement,
               SolidElement, NullElement, TextElement, AudioElement,
               BaseTextElement,
               svgElements/ (SVGBaseElement, SVGCompElement, SVGShapeElement,
                             SVGTextElement, effects/),
               canvasElements/ (CVBaseElement, CVCompElement, CVShapeElement,
                                CVTextElement, CVImageElement, CVSolidElement,
                                CVMaskElement, CVContextData),
               htmlElements/ (HBaseElement, HCompElement, HShapeElement,
                              HTextElement, HImageElement, HSolidElement),
               helpers/ (TransformElement, HierarchyElement, FrameElement,
                         RenderableDOMElement, shapes/*StyleData, SVGShapeData,
                         SVGElementsRenderer, ShapeGroupData, ProcessedElement)
  modules/     main.js, full.js, canvas_light.js, ... (varian build)
  renderers/   BaseRenderer, SVGRenderer(+Base), CanvasRenderer(+Base,
               +WorkerOverride), HybridRenderer(+Base), renderersManager
  utils/       bez.js, common.js, DataManager.js, PropertyFactory.js,
               TransformProperty.js, MatrixManager.js, FontManager.js,
               imagePreloader.js, BaseEvent.js, functionExtensions.js,
               text_helper.js, animationFramePolyFill.js, getFontProperties.js,
               expressions/ (ExpressionManager, ExpressionPropertyDecorator,
                 ExpressionValue, ExpressionValueFactory, LayerInterface,
                 ShapeInterface, TextInterface, TransformInterface,
                 EffectInterface, ProjectInterface, ...),
               shapes/ (ShapeProperty, ShapeModifiers, RepeaterModifier,
                 TrimModifier, MouseModifier, ...),
               text/ (TextProperty, LetterProps, TextAnimatorProperty),
               pooling/, helpers/ (arrays, svg_elements, html_elements,
                 blendModes, shapeEnums, propTypes), markers/markerParser,
               audio/AudioController
  EffectsManager.js, main.js, mask.js, module.js, worker_wrapper.js
```

Catatan: nama di atas campuran listing lama (cermin googlesource),
import nyata file yang dibaca penuh, dan snippet pencarian — bukan
listing master terverifikasi. `howler.js` hanya dari diagram pihak ketiga.

## Tabel cakupan jujur

Terbaca **penuh baris per baris** dari halaman GitHub (15 file, 4.521 baris sumber):

| Path | Baris | Fungsi | Format/API kunci | Pelajaran pipeline kita |
|---|---|---|---|---|
| `animation/AnimationItem.js` | 809/809 | Satu instance: state, timeline frame, segmen, marker, event, renderer, audio, imagePreloader | `setParams({container,renderer,loop,autoplay,path\|animationData})`; `totalFrames=floor(op-ip)`, `firstFrame=round(ip)`, `frameMult=fr/1000`; `gotoFrame`: subframe mati = `~~currentRawFrame`; `renderFrame(currentFrame+firstFrame)`; `goToAndStop(value,isFrame\|markerName)`; `playSegments(arr,forceFlag)` antre segmen, segmen terbalik membalik arah; `advanceTime` loop/complete/loopComplete; `updateDocumentData(path,data,index)`; event enterFrame/drawnFrame/complete/loopComplete/segmentStart/destroy | Jam frame deterministik persis pola ekspor kita: set frame integer, render sekali. Marker bernama = shot bernama. Segmen antre = daftar shot. `timeCompleted` = render progresif per segmen. |
| `utils/DataManager.js` | 676/676 | Load + normalisasi JSON, bisa di Web Worker (Blob) atau proxy sinkron | `loadAnimation/loadData/completeAnimation`; `completeData`: `checkColors` (versi <4.1.9 warna /255), `checkText` (<4.4.14 bungkus `t.d` jadi keyframe `{s,t:0}`), `checkChars`, `checkPathProperties` (<5.7.15 `t.p.a/p/r` jadi `{a:0,k}`), `checkShapes` (closed flag), `completeLayers`: precomp `ty:0` ambil layers dari assets (clone JSON bila sudah dipakai), shape `ty:4`, text `ty:5`, mask path absolut; `convertPathsToAbsoluteValues`: tangent relatif `i/o` += vertex `v`; `__complete` flag anti-proses-ulang | Normalisasi sekali di pintu masuk + migrasi versi format. Tangent path disimpan relatif di file, diabsolutkan saat load — format ringkas, runtime sederhana. Clone precomp yang dipakai ulang (akar jebakan repeater). |
| `utils/bez.js` | 251/251 | Geometri bezier spasial: panjang segmen, titik di kurva, potong segmen (trim) | Ekspor: `getSegmentsLength({c,v,i,o,_length})`, `getNewSegment`, `getPointInSegment`, `buildBezierData(pt1,pt2,to,ti)`, `pointOnLine2D/3D`. Sampling `curveSegments` dari `getDefaultCurveSegments()` (quality), cache `storedData` per koordinat, garis lurus kolinear dipangkas jadi 2 segmen, panjang busur untuk parametrisasi jarak (`getDistancePerc`), rounding 3 desimal, pooling array | Gerak sepanjang lintasan melengkung butuh parametrisasi panjang busur, bukan t mentah. Cache + pangkas kasus lurus. Pooling = hindari alokasi per frame di CPU. |
| `utils/PropertyFactory.js` | 489/489 | Jantung keyframe: 4 tipe properti + interpolasi | `getProp(elem,data,type,mult,container)`: `!data.k.length`→Value, `k[0]` number→MultiDimensional, else Keyframed (type 0 uni / 1 multi); slot `data.sid`. Keyframe `{t,s,e?,i:{x,y},o:{x,y},h,to,ti}`; easing per dimensi via `BezierFactory.getBezierEasing(o.x,o.y,i.x,i.y)` di-cache di `keyframesMetadata.__fnct`; hold `h:1` nilai tetap; tangent spasial `to/ti` → `bez.buildBezierData` + jalan menurut panjang busur; rotasi 3D `sh` → quaternion slerp; `offsetTime=elem.data.st`; caching `lastIndex/lastFrame`; `_mdf` flag berubah (ambang 1e-5); `effectsSequence` rantai fungsi nilai (expression nempel di sini); tangent kolinear/nol dinull-kan saat konstruksi | Satu pola `{a,k}` untuk semua properti. Easing dibelah dua keyframe + per sumbu. Hold = step label/teks. `_mdf` = skip render yang tak berubah. Rantai efek nilai = tempat sisip modifikasi tanpa ubah data. |
| `utils/expressions/ExpressionManager.js` | 752/752 | Expression AE: lingkungan + kompilasi + eksekusi per frame | `initiateExpression(elem,data,property)`: bail bila `runExpressions` mati; **`eval('[function _expression_function(){'+val+';scoped_bm_rt=$bm_rt}]')`** — kode arbitrer dari JSON; `window/document/XMLHttpRequest/fetch` di-shadow null (bukan sandbox sungguhan); vektor sum/sub/mul/div, `linear/ease/easeIn/easeOut` (bezier tetap), `random` via BMMath+seedrandom, `wiggle` (freq dipaksa 5!), `loopIn/Out`, `smooth`, `key()/nearestKey()`, `framesToTime/timeToFrames`, `posterizeTime`, `seedRandom`, `valueAtTime/velocityAtTime`, `thisLayer/thisComp/parent`, cache per `frameId`, `randSeed` acak per inisialisasi | Jangan pernah jalankan JSON tak tepercaya; untuk kita: bake expression jadi keyframe atau tiru fungsi murninya (linear/ease/loop) sebagai data. `posterizeTime` = kuantisasi waktu, berguna gaya step. Wiggle mereka cacat (freq diabaikan) — jangan ditiru. |
| `elements/BaseElement.js` | 78/78 | Fondasi semua elemen: mask check, expression interface, blend mode, effects manager | `initBaseData(data,globalData,comp)`, `sr` default 1, `checkMasks` (mode `n`/cl false = abaikan), `initExpressions` per `ty` (0 comp, 4 shape, 5 text) | Mixin prototipe (`extendPrototype`) bukan class inheritance dalam. |
| `elements/CompElement.js` | 107/107 | Precomp: anak-anak, time remap, stretch | `prepareFrame(num)`: `renderedFrame = tm.v` (time remap, clamp `op-1`) atau `num/sr`; anak `prepareFrame(renderedFrame - layers[i].st)` iterasi **mundur** (expression saling taut), render maju; `progressiveLoad` tunda build | Time remap + start offset + stretch = tiga knob waktu per shot/precomp. Urutan evaluasi vs urutan gambar dipisah. |
| `elements/ImageElement.js` | 42/42 | Layer gambar (SVG `<image>`) | `refId`→asset, slot `sid`, `w/h/pr` preserveAspectRatio, `sourceRectAtTime` | Aset dirujuk id, bukan disematkan per layer. |
| `elements/ShapeElement.js` | 76/76 | Interface shape bersama: modifier | `renderModifiers`: reset semua `sh`, proses modifier mundur, `shouldBreakProcess` workaround repeater; cache processed element | Modifier (trim/repeater/dll) jalan sesudah shape mentah, urutan terbalik. |
| `elements/svgElements/SVGShapeElement.js` | 366/366 | Shape SVG: bangun pohon shape/style/transform/modifier, render path `d` | `searchShapes` mundur: `fl/st/gf/gs/no` style, `gr` grup rekursi, `tr` transform (`TransformPropertyFactory`), `sh/rc/el/sr` shape (ty 4/5/6/7 → ShapePropertyFactory), `tm/rd/ms/pb/zz/op` modifier, `rp` repeater (render=false); `filterUniqueShapes`: style dipakai banyak shape + ada yang animasi → semua ditandai animasi; render hanya `_isFirstFrame\|\|_isAnimated`; `d` diawali `M0 0` fix mask | Pohon shape = data rekursif `ty` 2 huruf. Hanya gambar ulang yang animasi/berubah. Style menempel ke shape sesudahnya dalam grup (semantik urutan!). |
| `renderers/SVGRenderer.js` | 82/82 | Renderer SVG: elemen `<svg>`, defs, config | `preserveAspectRatio xMidYMid meet`, `imagePreserveAspectRatio slice`, `hideOnTransparent` default true, `progressiveLoad`, `runExpressions`, title/desc aria; `createComp`→SVGCompElement; sisanya di SVGRendererBase (belum dibaca) | Renderer tipis, logika di Base bersama. |
| `renderers/CanvasRenderer.js` | 60/60 | Renderer Canvas: config, DPR, context data | `clearCanvas`, `context`, `dpr` dari devicePixelRatio, `transformMat` Matrix, bind metode CVContextData bila clearCanvas; `createComp`→CVCompElement | Canvas = satu permukaan, gambar ulang penuh; DPR eksplisit. |
| `renderers/HybridRenderer.js` | 47/47 | Renderer HTML: DOM + CSS 3D, fallback SVG | `rendererType:'html'`, `supports3d`, `threeDElements`, camera; `createComp`: HCompElement atau SVGCompElement bila tak dukung 3D; filterSize 400% | HTML hanya menang untuk 3D DOM; bukan untuk kita. |
| `3rd_party/seedrandom.js` | 237/237 | PRNG ARC4 terseed (David Bau, MIT) untuk expression `random/seedRandom` | `initialize(BMMath)` memasang `Math.seedrandom`; prng [0,1), int32, quick, state save/restore | Random deterministik per seed — pola yang kita butuhkan untuk variasi acak yang reproducible. |
| `3rd_party/transformation-matrix.js` | 449/449 | Matriks 4x4 (Epistemex/Ken Fyrstenberg, MIT) — ini "Matrix" mereka | `props` Float32Array(16), reset/rotate/rotateX/Y/Z/skew/skewFromAxis/scale/translate/transform/multiply, `applyToPoint/X/Y/Z/TriplePoints`, inverse 2D, `toCSS matrix3d`/`to2dCSS matrix`, `isIdentity` cache, fast-path translasi murni, rounding 1e-4 | Matriks datar typed-array + identity fast-path. Urutan props column-ish: translasi di [12,13,14]. |

Terpetakan tapi **belum dibaca baris per baris** (hanya nama/fungsi dari
pencarian, DeepWiki, import, atau catatan kemarin — jangan dianggap bedah):
`TransformProperty.js` (hanya snippet diff fork: `precalculateMatrix`,
anchor `a.v`, effectsSequence), `BezierEaser.js` (dipakai PropertyFactory/
ExpressionManager untuk easing waktu), `howler.js`, semua
`elements/canvasElements/*`, `htmlElements/*`, `SVGBaseElement`,
`SVGCompElement`, `SVGTextElement`, `TextElement/BaseTextElement`,
`SolidElement/NullElement/AudioElement`, `helpers/*`,
`renderers/*Base.js`, `BaseRenderer`, `renderersManager`,
`animation/AnimationManager*`, `*WorkerOverride`, `mask.js`,
`EffectsManager.js`, `main.js/module.js/modules/*`, `utils/common.js`,
`TransformProperty`, `FontManager`, `imagePreloader`, `text/*`,
`shapes/*` (ShapeProperty: path/rect/ellipse/star → bezier `v/i/o`,
dari snippet), `expressions/*Interface`, `ExpressionPropertyDecorator`
(loopIn/Out, smooth), `pooling/*`, `audio/*`, `effects/*`.

## Temuan terpenting buat pipeline kita

1. **Interpolasi keyframe lengkapnya**: segmen aktif dicari dengan cache
   indeks terakhir; easing waktu = cubic-bezier dari `o` keyframe awal +
   `i` keyframe tujuan, per dimensi, fungsi easing di-cache per keyframe;
   nilai = `s + (e-s)*perc`; hold `h:1` tanpa interpolasi; posisi
   bertangent `to/ti` jalan di kurva spasial menurut **panjang busur**
   (bez.js), bukan lerp lurus; rotasi 3D pakai quaternion slerp.
2. **Normalisasi data sekali** (DataManager): migrasi versi, tangent
   relatif→absolut, precomp di-clone bila dipakai ulang, flag `__complete`.
   Data yang dikasih **dimutasi** — clone di pintu masuk wajib.
3. **Jam frame + segmen + marker** (AnimationItem): `goToAndStop(frame)`,
   subframe bisa dimatikan (floor), segmen antre/terbalik, marker bernama
   bisa dilompat/dimainkan sebagai segmen. Persis kebutuhan shot list kita.
4. **Expression = `eval` kode dari JSON** dengan shadow global seadanya,
   `randSeed` acak, wiggle cacat. Untuk determinisme: bake, jangan jalankan.
   Fungsi murninya (linear/ease/loopIn-Out/posterizeTime/seedRandom)
   layak ditiru sebagai data/fungsi kita sendiri.
5. **Render hanya yang berubah**: `_mdf`, `_isAnimated`, `hideOnTransparent`,
   `progressiveLoad`, pooling typed-array, identity fast-path matriks.
   Di CPU headless ini beda antara render cepat dan lambat.
6. **Semantik urutan shape**: style (`fl/st`) berlaku ke shape-shape
   sebelumnya dalam grup; modifier diproses mundur; repeater mematikan
   render langsung. Kalau menulis JSON sendiri, urutan `it[]` bukan hiasan.

## Sisa antrean (prioritas)

1. `utils/TransformProperty.js` + `3rd_party/BezierEaser.js` — pasangan
   PropertyFactory/Matrix yang belum terbaca.
2. `renderers/BaseRenderer.js`, `SVGRendererBase.js`, `CanvasRendererBase.js`,
   `HybridRendererBase.js`, `renderersManager.js`.
3. `elements/svgElements/SVGBaseElement.js`, `SVGCompElement.js`,
   `SVGTextElement.js`; `elements/TextElement.js` + `utils/text/*`.
4. `elements/canvasElements/*` (CVBase/CVShape/CVText/CVMask) dan
   `htmlElements/*`.
5. `utils/common.js`, `FontManager.js`, `imagePreloader.js`, `mask.js`,
   `EffectsManager.js`, `utils/shapes/*`, `expressions/*Interface` +
   `ExpressionPropertyDecorator.js`.
6. Listing folder master terverifikasi untuk total file sebenarnya
   (butuh halaman tree GitHub yang tidak kembali dari pencarian/429).

---

## Pembaruan antrean 2026-12-21 (sesi lanjutan, menggantikan "Sisa antrean" di atas)

Metode sama: hanya `browser.open`/`browser.search` ke halaman GitHub
`master` (blob per file) + DeepWiki untuk menemukan nama file modifier.
Tidak instal/clone/script/WASM. Dua permintaan pertama sesi ini kena
**429**: listing tree `player/js` dan `utils/TransformProperty.js`.
Sesudah jeda, file independen lain dikerjakan dan berhasil; dua yang
kena 429 itu **tidak diulang** dalam sesi ini, jadi keduanya tetap sisa
antrean terblokir (lihat bawah). Ekstraksi teks GitHub kadang memampatkan
beberapa baris sumber jadi satu baris halaman dan sesekali melompat
definisi kecil — jumlah baris di bawah dari daftar nomor baris kepala
halaman GitHub; detail yang tidak terlihat tidak diklaim.

### Cakupan jujur baru

Sesi ini menambah **56 file terbaca penuh, 10.267 baris sumber**.
Total gabungan dengan sesi sebelumnya: **71 file, 14.788 baris sumber**
terbaca penuh. Total file `player/js` tetap **tidak terverifikasi**
(tree kena 429). Satu file terbaca sebagian: `CVEffects.js` (halaman
50 baris, definisi internal `Effect` terlewat ekstraksi) — tidak masuk
hitungan penuh.

| Kelompok | File (baris) |
|---|---|
| Easing | `3rd_party/BezierEaser.js` 158 |
| Renderers | `BaseRenderer.js` 187, `SVGRendererBase.js` 255, `CanvasRendererBase.js` 317, `HybridRendererBase.js` 344, `renderersManager.js` 29 |
| SVG elements | `SVGBaseElement.js` 181, `SVGCompElement.js` 28, `SVGTextElement.js` 322 |
| Text | `elements/TextElement.js` 94, `utils/text/TextProperty.js` 461, `LetterProps.js` 60, `TextAnimatorProperty.js` 610, `TextAnimatorDataProperty.js` 34, `TextSelectorProperty.js` 179 |
| Canvas elements | `CVBaseElement.js` 170, `CVCompElement.js` 57, `CVShapeElement.js` 521, `CVTextElement.js` 244, `CVImageElement.js` 58, `CVSolidElement.js` 30, `CVMaskElement.js` 72, `CVContextData.js` 239; `CVEffects.js` sebagian |
| HTML elements | `HBaseElement.js` 88, `HCompElement.js` 61, `HShapeElement.js` 261, `HTextElement.js` 290, `HImageElement.js` 42, `HSolidElement.js` 36, `HCameraElement.js` 170 |
| Utils umum | `utils/common.js` 280, `utils/FontManager.js` 443, `utils/imagePreloader.js` 213, `mask.js` 239, `EffectsManager.js` 83 |
| Shapes | `utils/shapes/ShapeProperty.js` 546, `ShapeModifiers.js` 71, `TrimModifier.js` 359, `RepeaterModifier.js` 232, `RoundCornersModifier.js` 122, `GradientProperty.js` 93, `DashProperty.js` 63, `shapePathBuilder.js` 20 |
| Expressions | `ExpressionPropertyDecorator.js` 463, `LayerInterface.js` 179, `TransformInterface.js` 126, `ShapeInterface.js` 543, `TextInterface.js` 35, `EffectInterface.js` 111, `ProjectInterface.js` 31, `MaskInterface.js` 50, `ExpressionValueFactory.js` 102, `expressionHelpers.js` 86, `PropertyGroupFactory.js` 13, `PropertyInterface.js` 19, `shapes/ShapePathInterface.js` 47 |

Catatan ekstraksi per file: `renderersManager.js` dan awal
`ShapeProperty.js`/`expressionHelpers.js`/`ProjectInterface.js`/
`LayerInterface.js` terkompresi atau melompat definisi kecil
(mis. `isSafari` di `common.js`, inti `getValueAtTime` di
`expressionHelpers.js`, awal `getShapeValueAtTime` di decorator) —
logika besarnya terlihat, detail yang melompat tidak diklaim.
`TextProperty.js` memakai nama `frameNum` yang definisinya tidak
terlihat di potongan ekstraksi.

### Temuan sesi ini

1. **BezierEaser**: easing waktu = inversi x(t) lalu evaluasi y(t);
   tabel sampel 11 titik + Newton-Raphson (4 iterasi, slope min 0.001)
   + binary subdivision; fungsi di-cache global per kurva
   (`bez_a_b_c_d`). Pola murah untuk pipeline CPU kita.
2. **Arsitektur mixin prototipe** (`extendPrototype`) di mana-mana;
   comp element adalah renderer sekaligus element. Dispatch layer
   `ty`: 0 comp, 1 solid, 2 image, 3 null, 4 shape, 5 text, 6 audio,
   13 camera, 15 footage. Kamera 3D hanya di HTML renderer.
3. **Dua fase konsisten**: `prepareFrame` iterasi mundur (evaluasi,
   parenting, expression saling taut), render maju (SVG/HTML) atau
   mundur (canvas). SVG hanya render bila `_mdf`; canvas menggambar
   ulang permukaan tapi dengan state virtual (`CVContextData`, stack
   15 entri digandakan, setter style di-batch sampai fill/stroke) dan
   cache node/style.
4. **`_mdf` mata uang utama optimasi**: properti, transform, opacity,
   huruf, style, path, mask, kamera — semua hanya menulis DOM/canvas
   bila berubah. Pooling/reuse objek di shape, huruf, span, style,
   stack canvas, matriks.
5. **Track matte titik mahal**: SVG pakai `<mask>`/`<use>`/filter di
   defs (termasuk fallback mask-type dan matte berurutan yang di AE
   tak terdefinisi); canvas menyalin seluruh canvas ke **dua buffer
   penuh** lalu composite ulang (`source-in/out`, luma lewat filter
   RGB-ke-alpha); HTML sering fallback ke SVG bila ada mask.
6. **Teks subsistem besar**: segmentasi Unicode (surrogate, skin-tone,
   flag, ZWJ, variation selector, combined Hindi), word wrap + resize
   font per 1px, anchor grouping karakter/kata/baris, selector shape
   (square/ramp/triangle/round/smooth + easing overshoot + smoothness),
   animator per huruf dengan multiplier per sumbu, text-on-path menurut
   panjang busur, glyph shape vs font asli (deteksi font termuat pakai
   node ukur tersembunyi, polling 20 ms maks 5 dtk).
7. **Determinisme tidak penuh**: urutan acak text animator
   (`s.rn===1`) memakai `Math.random` langsung; id `CVContextData`
   `Math.random`; expression `randSeed` acak. Untuk render deterministik
   bagian ini wajib di-bake/diganti seed sendiri.
8. **Shape modifier yang ada filenya**: trim (`tm`, potong menurut
   panjang busur, mode `m===2` per shape), repeater (`rp`, clone grup
   via JSON stringify, transform+opacity per salinan, offset pecahan),
   round corners (`rd`, hanya vertex sudut tajam, `roundCorner=0.5519`).
   Modifier `ms/pb/zz/op` disebut di `SVGShapeElement` tapi file
   implementasinya tidak ditemukan dari pencarian/import sesi ini;
   `MouseModifier.js` dari peta lama tidak terkonfirmasi.
9. **ShapeProperty**: path keyframed diinterpolasi linear per vertex/
   tangent dengan easing bezier di-cache; rect/ellipse/star/polygon
   dikonversi ke path `v/i/o` hanya bila properti `_mdf`;
   `roundCorner=0.5519` untuk aproksimasi lingkaran/sudut.
10. **Expression plugin = monkey-patch factory**:
    `ExpressionPropertyDecorator` membungkus `PropertyFactory.getProp`,
    `TransformPropertyFactory.getTransformProperty`, dan
    `ShapePropertyFactory.getShapeProp` untuk menyisipkan
    `loopIn/loopOut` (cycle/pingpong/offset/continue), `smooth`,
    `getValueAtTime/velocity/speed`, `points()/pointOnPath()/
    tangentOnPath()` (panjang busur), dan `searchExpressions`
    (data `x` → `effectsSequence`). Interface (`Layer/Shape/Text/
    Transform/Effect/Project/Mask`) adalah fungsi callable yang
    meniru hierarki properti AE (`ADBE ...`, nama, atau indeks `ix`),
    dengan getter nilai yang mengembalikan `Number`/typed-array
    ber-`.value`. `sampleImage()` stub `[1,1,1,1]`.
11. **Data dimutasi langsung** di banyak tempat: skala glyph teks,
    tangent orientation kamera di-null-kan, document data teks, shape
    data. Clone di pintu masuk tetap wajib.
12. **Fallback kompatibilitas** di mana-mana: Safari polling `getBBox`
    untuk image SVG, font `@font-face`/stylesheet dari origin `p/g/t`,
    image error diganti canvas proxy 1×1 transparan dan tetap dihitung
    loaded, footage `t===3` dimuat sebagai data.

### Sisa antrean persis (sesudah sesi ini)

Terblokir 429 sesi ini, belum terbaca:
1. Listing tree `player/js` (total file belum terverifikasi).
2. `utils/TransformProperty.js` (baru diketahui dari import:
   `TransformPropertyFactory.getTransformProperty(elem,data,container)`
   dipakai CVShape/Repeater/decorator; catatan lama menyebut
   `precalculateMatrix`, anchor `a.v`, effectsSequence).

Terbaca sebagian:
3. `elements/canvasElements/CVEffects.js` — definisi internal `Effect`
   terlewat ekstraksi.

Terpetakan dari import/peta lama, di luar antrean prioritas sesi ini,
belum dibaca: `utils/SlotManager.js`, `elements/FootageElement.js`,
`elements/svgElements/SVGEffects.js`, `utils/filters.js`,
`utils/featureSupport.js`, `effects/SliderEffect.js` (+ `effects/*`),
`utils/pooling/*`, `utils/helpers/*`, `elements/helpers/*`,
`SolidElement/NullElement/AudioElement/BaseTextElement`,
`animation/AnimationManager*`, `*WorkerOverride`, `modules/*`,
`main.js/module.js/worker_wrapper.js`, `utils/MatrixManager.js`,
`functionExtensions.js`, `BaseEvent.js`, `audio/*`, `markers/*`,
`3rd_party/howler.js` (hanya dari diagram pihak ketiga).

---

## Ronde 2 — 2026-12-21 (raw GitHub + `line_start`)

Metode: hanya `browser.open`/`browser.search`. Kunci yang bekerja:
tautan **Raw GitHub** (`raw.githubusercontent.com/airbnb/lottie-web/master/player/js/...`)
ter-render penuh (baris sumber diselingi baris kosong, jadi angka di
bawah = **baris tampilan raw**, kira-kira 2× baris sumber kecuali
howler minified), dan `line_start` untuk melewati potongan
(`worker_wrapper.js` 2001 baris tampilan 3 potongan, `howler.js` 275
baris minified 3 potongan). Tidak instal/clone/script/WASM.
429 kena beberapa kali (paralel 4 listing, `SlotManager.js`,
`functionExtensions.js`, `shapeCollection_pool.js`): jeda ±55 detik,
kerjakan file independen lain, yang kena 429 **tidak diulang** sesi
ini sesuai aturan layanan — ketiganya sisa persis di bawah.

### Listing tree + total file

Tree `player/js` akhirnya terbuka. Listing penuh terverifikasi:
root (5 file + 7 folder), `3rd_party` 4, `animation` 4, `elements`
10 + 4 subfolder, `modules` 9, `utils` 20 + 7 subfolder,
`elements/canvasElements` 10 + `effects/`, `utils/pooling` 7,
`utils/helpers` 9, `utils/audio` 2, `utils/markers` 1,
`utils/expressions` 20 + `shapes/` 1, `elements/helpers/shapes` 14,
`elements/svgElements/effects` 10.
Listing yang ekstraksinya terpotong jadi 1 file (tidak diulang):
`effects/` (tampil `EffectsManagerPlaceholder.js`; dari import
terbukti juga `TransformEffect.js`, `SliderEffect.js`),
`renderers/` (tampil `CanvasRendererWorkerOverride.js`; 9 file
terpetakan dari sesi lalu + override ini), `utils/shapes/` (tampil
`PuckerAndBloatModifier.js`; 12 terpetakan), `utils/text/` (tampil
`TextAnimatorDataProperty.js`; 5 terpetakan).
Listing yang kena 429 dan tidak diulang: `elements/helpers/`
(5 file terpetakan dari import: Transform/Hierarchy/Frame/
Renderable/RenderableDOM + `shapes/` 14 terverifikasi),
`elements/htmlElements/` (7 dari sesi lalu), `elements/svgElements/`
(5 dari sesi lalu + `SVGEffects.js`), `elements/canvasElements/effects/`
(1 terpetakan: `CVTransformEffect.js`).

**Total terpetakan: 173 file** (penjumlahan per folder di atas;
folder terpotong/429 memakai hitungan import/sesi lalu, jadi ini
total terpetakan yang sangat rapat, bukan listing rekursif resmi
satu halaman). Koreksi peta lama: `utils/MatrixManager.js` dan
`utils/text_helper.js` **tidak ada** di listing `utils` master;
`effects/` bukan hanya placeholder; file baru yang belum terpetakan
sebelumnya: `PolynomialBezier.js`, `asset_loader.js` (+worker
override), `CVCompBaseElement.js`, `utils/shapes/ShapePath.js`,
modifier `pb/zz/op`, `Expressions/InterfacesProvider/CompInterface/
FootageInterface/ExpressionValue/ExpressionTextPropertyDecorator/
TextSelectorPropertyDecorator`, `SVGComposableEffect.js`.

### Cakupan jujur ronde 2

**98 file baru terbaca penuh, 12.767 baris tampilan raw**
(≈6.500 baris sumber; howler 275 baris minified dihitung apa adanya).
Gabungan: **169 dari 173 file terpetakan terbaca penuh**
(71 sesi sebelumnya + 98 ronde ini; `CVEffects.js` yang tadinya
sebagian kini penuh — ternyata tidak ada definisi `Effect` internal,
ia murni registri). `modules/full_worker.js` dicoba: HTTP 200 body
kosong (file kosong). Sisa belum terbaca persis 3 file kena 429:
`utils/SlotManager.js`, `utils/functionExtensions.js`,
`utils/pooling/shapeCollection_pool.js`.

Kelompok ronde ini: TransformProperty; Footage/Solid/Null/Audio/
BaseTextElement; SVGEffects+CVEffects+filters+featureSupport;
main/module/worker_wrapper + modules 8 dari 9 (full, main, canvas,
canvas_light, svg, svg_light, html, html_light); AnimationManager +
2 worker override + CanvasRenderer/DataManager/FontManager/
imagePreloader/asset_loader worker override; effects placeholder/
Transform/Slider + 9 efek SVG + SVGComposableEffect +
CVTransformEffect; pooling 6 dari 7; utils/helpers 9 dari 9;
elements/helpers 5 + helpers/shapes 14 dari 14; audio 2 + markers 1
+ howler; BaseEvent; asset_loader, animationFramePolyFill,
getFontProperties, PolynomialBezier; modifier Pucker/ZigZag/Offset +
ShapePath; expressions baru 7; CVCompBaseElement.

### Temuan ronde 2

1. **TransformProperty** (489 tampilan): urutan matriks
   anchor(−a) → scale → skew(−sk,sa) → rotate(−r) atau
   rz/ry/rx + orientation(or, `sh` clamp ±180, tangent or di-null-kan)
   → translate(p, z dibalik tanda; atau px/py/pz terpisah `p.s`).
   `precalculateMatrix`: awalan transform yang **tanpa
   effectsSequence** (statis) dipra-hitung ke matriks `pre` +
   `appliedTransformations` 0–4, sisanya diterapkan per frame hanya
   bila `_mdf`/force; cache per `frameId`. Opacity sengaja di luar
   dynamicProperties transform. **Auto-orient** (`ao`): sudut dari
   `atan2` selisih posisi frame ini vs −0,01 frame (atau tepi
   keyframe), untuk p utuh maupun px/py. Default p/a [0,0,0],
   s [100,100,100]×0,01, o ×0,01; tanpa dynamic property langsung
   `getValue(true)` sekali. Pelajaran: pra-hitung awalan statis
   rantai transform + cache frameId = pola CPU kita.
2. **Registrasi plugin di mana-mana**: renderer, shape modifier
   (tm/pb/rp/rd/zz/op — `ms` merge tidak terdaftar, jadi tidak
   diimplementasikan di build ini), efek SVG ty 20 tint/21 fill/
   22 stroke/23 tritone/24 proLevels/25 dropShadow/28 matte3/
   29 gaussianBlur/35 transform (canvas hanya 35), expression
   plugin + decorator. Varian `*_light` = renderer+modifier tanpa
   expression/efek; varian penuh menambah expression+efek.
   `module.js` ≈ `modules/main.js` (API global, quality
   high/medium/low = curveSegments 200/50/10 + rounding,
   standalone placeholder `__[STANDALONE]__`, polling readyState
   100 ms, `window.bodymovin` legacy). `main.js` hanya state global
   kecil (svgNS, locationHref, useWebWorker, initialDefaultFrame).
3. **Efek = feColorMatrix/feComponentTransfer**: tint (grayscale
   0,3333 lalu remap black→white + merge), fill (matriks konstan
   warna, opacity dari elemen [6] tanpa /100 — beda tint /100),
   tritone (tabel 3 titik), proLevels (tabel 256 titik
   inputBlack/White/gamma/output per kanal, hanya dibuat bila
   non-default), dropShadow (blur SourceAlpha σ=blur/4, offset
   polar angle−90, flood), gaussian (σ=0,3×blurriness empiris,
   dimensi H/V, edgeMode wrap/duplicate, region −100%/300%),
   stroke (bukan filter: path mask digambar ulang, dasharray
   dihitung dari `getTotalLength`, mode paint 1/2/3), matte3
   (layer lain jadi `<symbol>`+`<use>` dalam mask alpha, registry
   global `_svgMatteSymbols` tidak pernah dibersihkan),
   transform effect (anchor/pos/scale/skew+90/rotasi/opacity dari
   9 effectElements, jadi localTransform). Parameter efek dibaca
   **per indeks** `effectElements[i]` — rapuh, jangan ditiru;
   Slider/Angle/Color/Point/LayerIndex/MaskIndex/Checkbox/NoValue
   semua hanya membungkus satu PropertyFactory prop.
   `SVGComposableEffect.createMergeNode` appendChild node yang sama
   dua kali (bug jinak). Efek hanya render bila `_mdf`/force.
4. **Modifier pb/zz/op + PolynomialBezier**: pucker/bloat = vertex
   ditarik ke centroid ×amount%, tangent menjauh −amount%.
   Zigzag = titik berselang-seling ±amplitude sepanjang normal
   segmen (PolynomialBezier point/normalAngle), frequency per
   segmen, pointType 2 = tangent halus sebanding jarak.
   Offset path = offset poligon kontrol per segmen, belah di titik
   infleksi (maks 2), prune interseksi antar-segmen (rekursi
   bounding-box, toleransi 2, kedalaman 7), join bevel/round
   (roundCorner)/miter (miterLimit); path terbuka di-offset dua
   arah. PolynomialBezier: koefisien polinom, point/derivative/
   tangent/normal angle, inflection, split de Casteljau, bounds
   dari akar turunan, intersections rekursif, lineIntersection
   homogen. ShapePath: v/i/o typed-array pooling, kapasitas
   digandakan dari 8, reverse menukar i/o. Ini geometri yang
   layak ditiru untuk outline/zigzag/pucker di pipeline kita.
5. **Pooling**: poolFactory (stack, kapasitas digandakan saat
   release penuh, hook release), point Float32[2] pool 8, shape
   pool 4 (release mengembalikan semua point), bezier/segments
   length pool 8 (percents/lengths Float32 sebesar curveSegments).
   `shapeCollection_pool` belum terbaca (429).
6. **Helpers**: dynamicProperties = pohon `_mdf` (addDynamicProperty
   merambat ke container, iterate = getValue semua + OR `_mdf`);
   blendModes 0–15 nama canvas; lineCap/Join enum; arrays
   typed-array dengan fallback array biasa bernilai 1/1,1;
   assetManager luma: filter feColorMatrix 0,3 semua kanal di SVG
   tersembunyi + canvas buffer (komentar jujur: luma matte tidak
   jalan di offscreen/worker) — dan `lumaLoader` tampak tidak
   di-invoke (`});` tanpa `()`), patut dicurigai bug.
   elements/helpers: FrameElement.prepareProperties hanya
   mengevaluasi transform parent tak terlihat; RenderableElement
   ip/op−st, hideOnTransparent; RenderableDOM urutan render
   transform→komponen→localTransform→element→inner; Hierarchy
   parenting via comp.buildElementParenting; TransformElement
   matriks final = lokal × rantai parent hanya bila ada `_mdf`,
   localTransforms dari transform effect, `globalToLocal` kasar
   (hanya translasi origin, bukan invers penuh).
   helpers/shapes: data style/shape/group/transform + 
   SVGElementsRenderer (renderPath cache string per style, matriks
   level grup, gradient linear/radial + focal h/a, dash, fill/
   stroke hanya tulis atribut bila `_mdf`); gradient opacity
   non-collapsable = mask path kedua. ShapeTransformManager:
   sequence transform di-cache per kunci gabungan, matriks final
   dihitung mundur hanya bila berubah.
7. **AnimationManager + worker**: satu rAF bersama, hitung animasi
   bermain via event `_active/_idle`, freeze/unfreeze, broadcast
   play/pause/speed/direction/stop/destroy/volume/mute ke semua
   (filter nama di AnimationItem), searchAnimations kelas
   `lottie`/`bodymovin`. Worker override: hanya canvas, tanpa
   path URL/setData/segmen ganda/font/image preload (null),
   searchAnimations throw. worker_wrapper: ProxyElement DOM palsu
   (dirty-tracking atribut/style/anak, serialize), CanvasContext
   perekam instruksi, diff SVG per drawnFrame via postMessage,
   OffscreenCanvas transfer bila ada, sisanya replay instruksi
   canvas di main thread; API proxy loadAnimation saja.
   DataManagerWorkerOverrides.completeData menghilangkan checkText.
8. **Audio/marker/event**: AudioElement seek ulang bila drift
   >0,1 dtk, volume dari `au.lv`, time remap `tm`; AudioController
   factory opsional/`window.Howl`/stub no-op (import howler
   dikomentari — howler.js v2.2.0 minified + spatial plugin ada di
   repo tapi tidak diimpor player; API Howl play/pause/seek/rate/
   volume/fade/sprite/pool, WebAudio + fallback HTML5).
   markerParser: payload `cm` dicoba JSON → baris `kunci: nilai`
   CRLF → `{name}`. BaseEvent: add/remove/trigger sederhana,
   unsubscribe closure. FootageElement stub (prepare/render/
   destroy kosong, hanya expression interface Data→Outline);
   BaseTextElement dan utils/audio/AudioElement stub kosong;
   SolidElement = rect sw/sh/sc menumpang ImageElement;
   NullElement transform+hierarchy tanpa render (initFrame dua
   kali). featureSupport: maskType mati di IE/Edge lama,
   svgLumaHidden mati di Firefox, offscreenCanvas deteksi.
   filters: createFilter + alpha→luminance matrix. asset_loader
   XHR JSON (`['G','E','T'].join('')` hack banner), worker
   override-nya null. getFontProperties: fStyle kata → weight
   200/400/500/700/900 + italic. Expressions.js: stack
   push/pop expression + release register saat stack kosong;
   CompInterface layer(nama|ind), FootageInterface Data/Outline;
   ExpressionValue Number/typed-array ber-`.value` + key/
   valueAtTime/velocity; decorator teks mengganti `t` dokumen
   bila hasil expression berubah; text selector expression
   `t===1` mult 0,01.

### Sisa persis sesudah ronde 2

1. `utils/SlotManager.js` — 429 sesi ini, belum terbaca
   (slot `sid` dari PropertyFactory/ImageElement menunjuk ke sini).
2. `utils/functionExtensions.js` — 429; isinya terpetakan dari
   pemakaian: `extendPrototype`, `createProxyFunction`.
3. `utils/pooling/shapeCollection_pool.js` — 429.
4. Listing resmi folder terpotong/429 (`effects`, `renderers`,
   `utils/shapes`, `utils/text`, `elements/helpers`,
   `elements/htmlElements`, `elements/svgElements`,
   `elements/canvasElements/effects`) untuk memastikan total 173
   bukan 174+; semua file terpetakannya sudah terbaca kecuali
   3 di atas.

---

## Ronde 3 — 2026-12-21 (tutup sisa, raw + API contents)

Metode sama: hanya `browser.open` (raw.githubusercontent.com +
`api.github.com/repos/airbnb/lottie-web/contents/...?ref=master`),
tanpa instal/clone/script/WASM. Angka baris = baris tampilan raw
(baris sumber diselingi kosong, ≈2× baris sumber).

### Tiga file sisa ronde 2 — terbaca penuh

1. **`utils/SlotManager.js`** (32 tampilan): `slotFactory(animationData)`
   → `SlotManager`; `getProp(data)`: bila `animationData.slots[data.sid]`
   ada, `Object.assign(data, slots[sid].p)` — properti slot **menimpa
   dan memutasi data asli** (bukan clone), lalu kembalikan data yang
   sama. Slot = override properti bernama dari luar (sid) untuk
   template animasi; pelajaran: override template cukup satu
   Object.assign di pintu masuk, tapi mutasi berarti data sumber
   tidak bisa dipakai ulang untuk slot lain.
2. **`utils/functionExtensions.js`** (51 tampilan): tiga ekspor.
   `extendPrototype(sources, destination)`: salin semua own-property
   `sources[i].prototype` ke `destination.prototype` berurutan
   (sumber belakangan menimpa yang awal) — inilah mixin yang dipakai
   di seluruh codebase, bukan inheritance. `getDescriptor` =
   `Object.getOwnPropertyDescriptor` passthrough.
   `createProxyFunction(prototype)`: fungsi kosong yang
   `prototype`-nya ditukar — untuk `instanceof`/rantai prototipe
   tanpa menjalankan konstruktor.
3. **`utils/pooling/shapeCollection_pool.js`** (89 tampilan): pool
   stack kapasitas awal 4, `createSizedArray`, digandakan
   (`pooling.double`) saat release pada pool penuh — pola sama
   pool lain. `release` mengembalikan tiap shape ke `shapePool`
   lalu `_length=0`. Impor `ShapeCollection` dari
   `../shapes/ShapeCollection` — file yang belum terpetakan ronde 2
   (lihat listing di bawah).

### Listing resmi 8 folder (API contents, master)

| Folder | Resmi | Terpetakan ronde 2 | Selisih |
|---|---|---|---|
| `effects/` | 3 (Placeholder, Slider, Transform) | 3 | — |
| `renderers/` | 9 (Base, Canvas, CanvasBase, CanvasWorkerOverride, Hybrid, HybridBase, SVG, SVGBase, renderersManager) | 9 | — |
| `utils/shapes/` | **14** | 12 | +`MouseModifier.js`, +`ShapeCollection.js` |
| `utils/text/` | 5 | 5 | — |
| `elements/helpers/` | 5 file + `shapes/` | 5 | — |
| `elements/htmlElements/` | **8** | 7 | +`HEffects.js` (73 byte) |
| `elements/svgElements/` | **6** file + `effects/` | 5 | +`SVGEffectsPlaceholder.js` (53 byte) |
| `elements/canvasElements/effects/` | 1 (`CVTransformEffect.js`) | 1 | — |

**Total resmi `player/js` = 177 file**, bukan 173: penjumlahan ulang
listing terverifikasi ronde 2 (root 5, 3rd_party 4, animation 4,
elements 10, modules 9, utils 20, canvasElements 10, pooling 7,
utils/helpers 9, audio 2, markers 1, expressions 20,
expressions/shapes 1, helpers/shapes 14, svgElements/effects 10
= 126) + 8 folder ronde ini (3+9+14+5+5+8+6+1 = 51) = **177**.
Selisih +4 persis empat file di tabel. Koreksi ronde 2: `ms` merge
sebenarnya **terdaftar** — `MouseModifier.js` sendiri memanggil
`ShapeModifiers.registerModifier('ms', MouseModifier)`; apakah file
itu diimpor varian build mana pun tidak diverifikasi ronde ini,
jadi keterjangkauannya di bundle belum dipastikan.

### Dua file ekstra terbaca, dua kena 429

- **`utils/shapes/MouseModifier.js`** (411 tampilan) terbaca penuh:
  modifier `ms` eksperimental — vertex/tangent `v/o/i` dijauhkan
  dari posisi mouse lokal (`globalToLocal`): arah `atan2` dari
  mouse, jarak dihaluskan per frame `dist += (distance-dist)*data.dc`
  (decay), offset `cos/sin(theta)*max(0, maxDist-dist)/2`.
  Setengah file adalah OPTION B + OPTION 2/3/4 yang dikomentari —
  kode mati eksperimen yang ikut terkirim. `processKeys` hanya
  set `_mdf=true` sekali per frameId; tanpa mouseX tidak proses.
  Pelajaran: repulsi titik dari kursor dengan smoothing decay =
  pola interaksi murah; jangan kirim opsi mati.
- **`elements/svgElements/SVGEffectsPlaceholder.js`** (5 tampilan):
  `function SVGEffects() {}` kosong, ekspor default — placeholder
  varian light, sama pola EffectsManagerPlaceholder.
- **`utils/shapes/ShapeCollection.js`** (708 byte dari listing) dan
  **`elements/htmlElements/HEffects.js`** (73 byte): kena **429**
  ronde ini, tidak diulang sesuai aturan layanan. Isinya tidak
  diklaim; dari pemakaian, ShapeCollection adalah wadah
  `shapes[]` + `_length` yang di-pool di atas, HEffects hampir
  pasti placeholder/stub efek HTML — keduanya dugaan dari konteks,
  bukan bacaan.

### Cakupan akhir jujur

- **174 dari 177 file terbaca penuh** baris per baris
  (169 ronde 1–2 + 5 ronde ini: SlotManager, functionExtensions,
  shapeCollection_pool, MouseModifier, SVGEffectsPlaceholder;
  ronde ini 588 baris tampilan raw).
- **1 file kosong terverifikasi**: `modules/full_worker.js`
  (HTTP 200 body kosong, ronde 2).
- **2 file belum terbaca**: `utils/shapes/ShapeCollection.js`,
  `elements/htmlElements/HEffects.js` (429 ronde ini).
- 174 + 1 + 2 = 177 = total resmi listing API master. Di luar
  `player/js` (build config, test, demo, docs repo) tidak dibedah.
- Batasan tetap: ekstraksi GitHub/raw kadang memampatkan baris;
  detail yang tidak terlihat di ronde 1–2 tidak diklaim ulang di
  sini. Keterjangkauan MouseModifier di bundle belum diverifikasi.

### Sisa persis

1. `utils/shapes/ShapeCollection.js` — 429, belum terbaca.
2. `elements/htmlElements/HEffects.js` — 429, belum terbaca.

---

## Ronde penutup — 2026-12-21 (2 file sisa ronde 3)

Metode sama: hanya `browser.open` Raw GitHub
(`raw.githubusercontent.com/airbnb/lottie-web/master/player/js/...`),
jeda antar-open, tanpa instal/clone/script/WASM. Tidak ada 429 ronde
ini. Angka baris = baris tampilan raw (≈2× baris sumber). Bagian ini
menggantikan "Sisa persis" ronde 3 di atas.

### Dua file terakhir — terbaca penuh sampai ekor

1. **`utils/shapes/ShapeCollection.js`** (54 baris tampilan):
   wadah shape hasil proses modifier yang di-pool oleh
   `shapeCollection_pool.js` (ronde 3). Konstruktor:
   `_length=0`, `_maxLength=4`, `shapes=createSizedArray(4)`
   (typed-array/fallback dari `helpers/arrays`).
   `addShape(shapeData)`: bila `_length===_maxLength`, array
   diperpanjang dengan `concat(createSizedArray(_maxLength))`
   lalu `_maxLength*=2` (kapasitas 4→8→16…), simpan di
   `shapes[_length++]`. `releaseShapes()`: tiap shape aktif
   dikembalikan ke `shapePool.release(...)`, lalu `_length=0`
   — slot lama **tidak di-null-kan**, jadi referensi basi di
   luar `_length` tetap tertahan sampai ditimpa (catatan audit:
   hemat alokasi, tapi menahan memori shape terbesar yang
   pernah lewat). Tidak ada remove/get/iterasi — konsumen
   membaca `shapes[0.._length)` langsung. Ekspor default.
   Pelajaran pipeline kita: pola koleksi per-frame berkapasitas
   ganda + panjang logis terpisah dari kapasitas + release
   massal ke pool adalah persis yang dibutuhkan partikel/
   outline/label per frame di CPU headless — nol alokasi
   sesudah warm-up, deterministik karena urutan sisip tetap.
   Bedanya untuk kita: null-kan slot saat release bila shape
   memegang tekstur/geometri besar, jangan tiru retensi basinya.
2. **`elements/htmlElements/HEffects.js`** (6 baris tampilan,
   73 byte sesuai listing ronde 3): stub murni —
   `function HEffects() {}` kosong +
   `HEffects.prototype.renderFrame = function () {};` no-op.
   **Tidak ada `export` sama sekali** di file ini (beda dari
   `SVGEffectsPlaceholder.js` ronde 3 yang mengekspor fungsi
   kosongnya), jadi sebagai modul ES ia tidak bisa diimpor
   sebagai nilai; apakah ada file yang mengimpornya tidak
   diverifikasi ronde ini (pencarian tidak membuktikan).
   Makna jujurnya: renderer HTML tidak mendukung efek AE —
   antarmukanya dipenuhi no-op agar pemanggil tidak crash,
   dan file ini tampaknya sisa mati dari pola placeholder
   varian light. Pelajaran: placeholder no-op eksplisit lebih
   baik daripada crash untuk fitur tak didukung, tapi
   placeholder tanpa ekspor = kode mati yang membingungkan
   audit cakupan; di pipeline kita tandai stub sebagai stub
   dan ekspor dengan benar, atau hapus.

### Cakupan akhir jujur (menggantikan hitungan ronde 3)

| Status | Jumlah |
|---|---|
| Terbaca penuh baris per baris | **176 file** (174 s.d. ronde 3 + 2 ronde ini, 60 baris tampilan raw) |
| Kosong terverifikasi | 1 file (`modules/full_worker.js`, ronde 2) |
| Belum terbaca | **0 file** |
| Total resmi `player/js` (listing API master, ronde 3) | **177 file** |

176 + 1 = 177: **`player/js` tuntas seluruhnya** pada level
baca baris per baris. Batasan yang tetap berlaku: ekstraksi
GitHub/raw kadang memampatkan baris di ronde 1–2 (detail yang
tidak terlihat tidak diklaim), keterjangkauan `MouseModifier.js`
dan `HEffects.js` di bundle build tidak diverifikasi, dan di
luar `player/js` (build config, test, demo, docs repo) tidak
dibedah.

### Sisa antrean persis

Tidak ada. Antrean bedah Lottie-web `player/js` **tutup**.
Hanya bila ada kebutuhan baru: folder di luar `player/js`,
atau verifikasi keterjangkauan bundle (butuh membaca config
build, bukan file player lagi).
