# Bedah Anime.js — `src/` baris per baris

Dibedah 2026-12-21 langsung dari halaman GitHub repo
`juliangarnier/anime` (branch default `master`, versi paket 5.1.0 menurut
catatan sebelumnya) memakai `browser.open`/`browser.search` saja.
**Tidak ada instal, clone, atau menjalankan script repo. Tidak ada WASM.**
Catatan pendahulu: `~/workspace/ilmu-github/anime.md` (13 file `src` inti
sudah dibaca penuh di sana; file-file itu tidak diulang di sesi ini,
tapi masuk hitungan cakupan di bawah).

Metode & kejujuran baca:

- Daftar file dipetakan dari halaman folder GitHub `src/` dan tiap
  subfolder, lalu file yang belum tercakup dibuka satu per satu
  (berurutan, diberi jeda, karena permintaan rapat memicu 429).
- "Penuh" = halaman file terbaca sampai ekornya (semua chunk
  `line_start`). Catatan: hasil crawl GitHub sering **menyatukan
  beberapa baris kode jadi satu baris teks** dan kadang deklarasi
  pembuka fungsi hilang tertelan di baris gabungan itu. Kesimpulan
  hanya diambil dari bagian yang benar-benar terbaca; tidak ada klaim
  bug dari potongan yang hilang.
- "Terpotong" = halaman berhenti di tengah file (file besar) atau isi
  file kecil tidak ter-render teksnya (hanya ukuran file yang tampil).
- Angka "baris" = jumlah baris sumber menurut daftar nomor baris di
  halaman GitHub.

## 1. Peta `src/` dan cakupan jujur

Struktur nyata (17 folder + `index.js`):

```
src/
  index.js
  adapters/   (index, registry, three/{adapter,helpers,index,instance,object3d,resolvers,uniform})
  animatable/ (animatable, index)
  animation/  (additive, animation, composition, index)
  core/       (clock, colors, consts, globals, helpers, render, styles, targets, transforms, units, values)
  draggable/  (draggable, index)
  easings/    (index, none, cubic-bezier/index, eases/{index,parser},
               irregular/index, linear/{factory,index}, spring/index, steps/index)
  engine/     (engine, index)
  events/     (index, scroll)
  layout/     (index, layout)
  scope/      (listing 429; dari impor di file lain diketahui ada scope.js + index.js)
  svg/        (listing 429; isi folder belum terpetakan)
  text/       (index, scramble, split)
  timeline/   (composition, index, position, timeline)
  timer/      (index, timer)
  types/      (index)
  utils/      (chainable, index, number, random, stagger, target, time)
  waapi/      (composition, index, waapi — dari pemetaan sesi sebelumnya)
```

### Hitungan

| Kategori | Jumlah file |
|---|---|
| Dibaca **penuh** sampai ekor (sesi ini 34 + sesi sebelumnya 13) | **47** |
| **Terpotong / tidak ter-render** (2 file besar + 14 file kecil) | **16** |
| **Belum dibuka** yang sudah terpetakan namanya (scope 2 + waapi 2) | **4** |
| Folder `svg/` — isi belum terpetakan (429) | ? |
| **Total terpetakan (di luar svg)** | **67** |

Jadi **47/67 file terpetakan terbaca penuh**, 16 terpotong/tidak
ter-render, 4 belum dibuka, plus folder `svg/` yang belum terpetakan
isinya sama sekali.

### Kena 429

Tiga listing folder gagal 429 di awal sesi dan tidak diulang sesuai
aturan rate-limit: `src/scope/`, `src/svg/`, `src/waapi/` (isi waapi
sudah dikenal dari sesi sebelumnya: composition, index, waapi).
Akibatnya `scope/*`, `svg/*`, `waapi/composition.js`, dan
`waapi/index.js` masuk antrean sisa (§5).

### Terpotong / tidak ter-render

- `src/draggable/draggable.js` — halaman berhenti di tengah
  `handleMove`; ekornya (release/enable/disable/revert/factory)
  tidak ter-render. Terbaca ±1000 baris pertama.
- `src/layout/layout.js` — halaman berhenti di tengah
  `LayoutSnapshot.record()`; kelas `AutoLayout` dan factory-nya
  tidak ter-render. Terbaca ±1000 baris pertama.
- File kecil yang isinya tidak ter-render (hanya "N lines · N Bytes"
  yang tampil), hampir pasti re-export tapi **tidak diklaim dibaca**:
  `adapters/index.js` (1 baris), `animatable/index.js` (1),
  `animation/index.js` (1), `draggable/index.js` (1),
  `easings/index.js` (6, dari sesi sebelumnya),
  `easings/eases/index.js` (1), `easings/none.js` (8),
  `engine/index.js` (1), `events/index.js` (1), `layout/index.js` (1),
  `text/index.js` (2), `timer/index.js` (1),
  `timeline/index.js` (1, sesi sebelumnya), `utils/index.js` (7).

## 2. Tabel per file — sesi ini

Format: path | baris | status | fungsi/API/konsep | pelajaran buat
pipeline animasi deterministik kita (Three.js headless CPU,
`seek(t)` per frame).

### Engine, timer, timeline

| File | Baris | Status | Isi & pelajaran |
|---|---|---|---|
| `src/engine/engine.js` | 209 | penuh | `Engine extends Clock`: daftar tickable (linked list), `update(time = now())`, `wake/pause/resume`, setter `speed` (0 → `minValue` supaya tidak NaN), `timeUnit` ms/s (global, mengubah `defaults.duration`), `precision`, `pauseOnDocumentHidden` (visibilitychange), loop rAF di browser / `setTimeout(K/fps)` di Node, `holdLateTimers` menjaga timer yang mulai setelah timestamp frame tidak mundur. Pelajaran: `update(t)` eksplisit bisa, tapi tetap stateful (delta, slot fps, `_lastStartTime`); untuk render offline `seek` per frame lebih murni. Matikan `pauseOnDocumentHidden` + `useDefaultMainLoop` bila engine dipakai headless. |
| `src/timer/timer.js` | 572 | penuh | Basis semua playback. `seekTimer`: revive bila cancelled, `completed` hanya direset bila seek ke sebelum akhir, timer yang sedang main **di-resume lagi sesudah seek** (hati-hati: seek saat tidak paused menyalakan engine). Getter `currentTime` dibulatkan ke ms bulat dan di-clamp `[-delay, duration]`; `progress` bulat 10 desimal. `resume()` menggeser `_startTime -= 12` (paksa maju ≥1 frame). `init()` me-render anak ke akhir lalu reset ke 0 (nilai awal terbaca). `complete()` = seek ke akhir + `cancel()`. `muted` mengganti semua callback jadi noop sekali di konstruktor. Prioritas urutan tick (`priority`, default 1). `.then()` promise penyelesaian. Pelajaran: pastikan timeline dalam keadaan paused sebelum scrub render; jangan andalkan `currentTime` sub-ms dari getter. |
| `src/timeline/timeline.js` | 731 | penuh | `Timeline extends Timer`: `add/set/call/label/sync/remove/stretch/refresh/revert`, `defaults` anak, `composition` on/off, `playbackEase`. `set`/`call` = anak durasi 0 yang digeser `-minValue` supaya nilai akhir sejajar posisi. `sync` = tween `currentTime` anak (termasuk WAAPI/native Animation, `persist` dipaksa). `renderChildren`: anak dirender urut maju/mundur sesuai arah, loop yang terlewati memaksa callback anak yang terlewat, snap waktu dalam `timeTolerance` ke batas, **gate fps anak hanya berlaku saat engine ticking — seek dari luar selalu me-render** (kunci determinisme kita). `stretch` menempatkan anak dari ujung terskala supaya akhir pas. Hook editor proprietari (`globals.editor.*`) menyusup di semua jalur add/call/label/sync. |
| `src/timeline/composition.js` | 253 | penuh | Takeover kepemilikan properti antar anak timeline. Komentar kuncinya: pemilik diturunkan **dari waktu saja**, jadi seek arah mana pun memberi hasil sama — persis syarat pipeline kita. `sampleTween` mengevaluasi nilai tween pada waktu timeline mana pun tanpa menulis (termasuk loop/alternate/playbackEase/keyframe). Cut-in di awal tween (atau posisi anak bila reversed/playbackEase). Rebuild takeover sesudah stretch/remove/revive. Pelajaran: pola "daftar takeover terurut waktu + indeks" bisa dicuri untuk track yang saling menimpa (mis. kamera: dolly → shake → cut). |

### Adapters + Three.js

| File | Baris | Status | Isi & pelajaran |
|---|---|---|---|
| `src/adapters/registry.js` | 140 | penuh* | `registerAdapter(detect?)` → `registerTargetAdapter(detect).registerProperty(name, get, set, gate?)` + `registerPropertyResolver(fn)`. Resolusi: target adapter semua adapter (urutan registrasi, first match), lalu resolver, lalu jalur properti biasa. Setter skalar menerima angka; warna/kompleks membaca `tween._numbers`. Tidak ada unregister; registry global. Detail penting: begitu satu target adapter cocok deteksinya, pencarian target adapter lain berhenti (`break outer`) walau propertinya tidak ada — urutan registrasi menentukan. |
| `src/adapters/three/adapter.js` | 14 | penuh* | Detektor target Three: tolak DOM (`nodeType`), terima flag `isObject3D/isMaterial/isTexture/isFog/isFogExp2/isUniformNode/isAnimejsInstanceProxy`. Flag, bukan `instanceof` → tahan salinan three ganda. |
| `src/adapters/three/helpers.js` | 294 | penuh | Klasifikasi properti target → kind (color/scalar/vector) × path (direct/uniform/TSL node), descriptor **mutable bersama** (konsumsi segera). Baca/tulis skalar/warna/vektor-per-sumbu; target array: tulis ke semua, baca dari pertama. Warna ditulis `setRGB(..., SRGBColorSpace)`, alpha diabaikan. `applySkewOrigin`: patch elemen Matrix4 column-major untuk skewX/Y/Z + transform-origin. |
| `src/adapters/three/instance.js` | 501 | penuh | `getInstances(mesh)` / `commitChanges(mesh)` untuk InstancedMesh & BatchedMesh. Proxy per instance dengan properti datar sama seperti mesh. Jalur cepat: animasi posisi saja menulis langsung ke buffer `instanceMatrix` tanpa alokasi; rotasi/skala/skew mempromosikan ke mode composed (Float64Array pos/rot/scl + dirty flags, compose sekali per instance per flush). Flush digantungkan dengan **monkey-patch `mesh.layers.test`** (dipanggil renderer sebelum upload) — untuk capture headless, panggil `commitChanges` eksplisit sesudah seek supaya tidak bergantung urutan render. `opacity` instance menulis material bersama; `visible` no-op di InstancedMesh (pakai scale 0). Slot BatchedMesh terhapus = `null` (membaca internal `_instanceInfo`). |
| `src/adapters/three/object3d.js` | 268 | penuh* | Peta datar Object3D: `x/y/z`, `rotateX/Y/Z` **derajat**, `scale*`, `visible`, `opacity` (material; Group tanpa material disimpan di Symbol, hanya menggerakkan visible), `color`/`groundColor`/`background` (Scene), kamera (`fov/aspect/near/far/zoom/left/right/top/bottom` + `updateProjectionMatrix`, `focalLength`), audio (`volume`, PositionalAudio `refDistance/rolloffFactor/maxDistance` — dari komentar index), skew/transformOrigin via **monkey-patch `updateMatrix`**. Auto-hide: scale/opacity 0 → `visible=false`, naik lagi hanya bila yang menyembunyikan adalah 0 itu. Caveat seek: state `visible` hasil interaksi auto-hide + tween visible harus diuji maju/mundur. |
| `src/adapters/three/resolvers.js` | 114 | penuh* | Resolver global: deteksi Color/Vector-sumbu/uniform/UniformNode di target, lalu di `target.material` (nama yang sudah ada di mesh menang atas material). Nama `rotation`/`angle` dikonversi derajat↔radian; `rotationX` dsb untuk Euler non-Object3D. Entry di-cache per nama+path (descriptor pertama menang). Material array: tulis semua, baca pertama. |
| `src/adapters/three/uniform.js` | 31 | penuh | UniformNode telanjang (TSL): `value` skalar/bool lewat jalur objek biasa, `color`, sumbu `x/y/z/w` vektor. Di luar cakupan: node ekspresi, Matrix, Texture, UniformArray/Buffer. |
| `src/adapters/three/index.js` | 48 | penuh | Side-effect import mendaftarkan semua adapter; ekspor `adapter.js` + `instance.js` (`getInstances`, `commitChanges`). Komentar caveat resmi: rotasi asumsi Euler XYZ, opacity perlu `transparent=true` sendiri, fade Group tidak merambat ke anak, nama di mesh menutupi nama material. |

\* penuh sampai ekor, tapi beberapa deklarasi pembuka tertelan baris
gabungan crawl (mis. nama fungsi registrasi), jadi detail itu tidak
dikutip sebagai fakta baris.

### Text

| File | Baris | Status | Isi & pelajaran |
|---|---|---|---|
| `src/text/split.js` | 515 | penuh | `splitText`/`TextSplitter`: pecah DOM jadi lines/words/chars (template `wrap` clip, `clone` arah, class, fungsi template), `data-line/word/char`, `includeSpaces` (nbsp), `accessible` (asli disembunyikan visual + aria-hidden), `debug` outline, `addEffect` (dibungkus `keepTime`), `revert`, `refresh`. Segmentasi `Intl.Segmenter` kata+grapheme dengan locale `[]` = **locale lingkungan** (hasil bisa beda antar mesin); fallback regex. Baris dideteksi dari `getBoundingClientRect` (selisih top > ½ tinggi), clone per baris. Resplit async: `ResizeObserver` debounce 150ms + `document.fonts.ready`. Pelajaran: model datanya (unit berindeks stabil + data-line) yang dicuri; implementasi DOM/async-nya jangan masuk jalur render deterministik — bekukan hasil split saat build dengan locale eksplisit. |
| `src/text/scramble.js` | 283 | penuh | `scrambleText(params)` = function-based value: charset bernama (`lowercase/uppercase/numbers/symbols/braille/blocks/shades`) + sintaks range `a-z`, `from` left/center/right/random/auto/angka, `reversed`, `cursor`, `perturbation`, `override` (true/false/`''`/`' '`/custom), `revealRate` 60, `settleDuration` 300, `settleRate` 30, `seed`, `onChange`. **Jebakan determinisme terpenting sesi ini:** walau `seed` dipasang (tipe mengklaim reproducible), huruf scramble per frame diambil dari RNG **stateful yang maju tiap langkah settle yang dilewati** di dalam modifier — seek loncat/mundur/urutan frame beda menghasilkan huruf beda pada t yang sama. Seed hanya membekukan urutan awal/perturbation/cache awal. Untuk kita: tulis ulang sebagai fungsi murni `hash(seed, indeksChar, langkahWaktu)`. Juga bekerja per code unit UTF-16, bukan grapheme; teks asli pertama di-WeakMap dan lengket. |

### Core

| File | Baris | Status | Isi & pelajaran |
|---|---|---|---|
| `src/core/clock.js` | 104 | penuh | Basis Engine/Timer: fps, speed, slot frame `requestTick` (toleransi ½ frame, lead ≤1% frame). Setter `fps` **menaikkan `defaults.frameRate` global** sebagai efek samping. Speed/fps minimum `minValue`. Trik `-0` supaya V8 menyimpan double sejak awal (hindari megamorphic). |
| `src/core/colors.js` | 181 | penuh | Konversi warna → RGBA: hex 3/4/6/8, rgb, hsl (hue deg/turn/grad/rad/%), oklab, oklch, `color(srgb/srgb-linear/display-p3)` dengan clamp gamut sRGB; token `none` = 0; tidak valid → hitam `[0,0,0,1]` diam-diam. |
| `src/core/consts.js` | 147 | penuh | Enum tween/value/tick/override/composition (termasuk `muted` sebagai komposisi), Symbol cache di target, `minValue=1e-7`, `timeTolerance=5e-8`, `maxValue=1e12`, `maxFps=240`, daftar transform valid, regex nilai. |
| `src/core/globals.js` | 111 | penuh | State global: `defaults` (autoplay true, duration 1000, ease `out(2)`, frameRate 240), `precision=4`, `timeScale`, `tickThreshold=200`, `editor` hook, `scope.current/root`, `makeTweakable` (bungkus factory untuk editor), registrasi `window.AnimeJS` (deteksi salinan ganda). Satu proses = satu dunia global; render batch sebaiknya satu film per proses. |
| `src/core/helpers.js` | 358 | penuh | Util murni + linked list + promise penyelesaian. `roundTime` 7 desimal, `normalizeTime`, `toMs/fromMs` (bulat 7 desimal), `lerp` eksak di ujung, `clampInfinity` ke 1e12, `isObj` hanya plain object (`constructor===Object`), `now=performance.now`. `.then` disembunyikan saat resolusi supaya promise tidak rekursif; instance muted tidak pernah resolve. |
| `src/core/render.js` | 455 | penuh* | Jantung evaluasi. `render/tick/composeTweenValue`. Lompatan ≥ `tickThreshold` (200ms) = forced render; tween yang nilainya sudah di target dilewati (gate `_currentTime`, NaN = wajib tulis lagi). Ease bersama dipanggil sekali per frame. Warna di-lerp pseudo-linear (kuadrat→akar) per kanal RGB, alpha linear. Angka objek JS tidak dibulatkan; string dibulatkan `precision` (4) kecuali ujung 0/1. Callback arah-sensitif: onBegin/onComplete/setter call bisa terpicu ulang saat seek mundur — mute saat scrub. Loop tak hingga menggeser `_startTime` (stateful). |
| `src/core/styles.js` | 160 | penuh | `sanitizePropertyName`, `revertValues`/`cleanInlineStyles`: pulihkan nilai asli dari tween pertama per properti, termasuk lewat adapter setter (re-seed `_number/_numbers`, write ter-mute) dan transform cache. |
| `src/core/targets.js` | 151 | penuh* | `parseTargets/registerTargets/getNodeList/getReplaceLookups`. Browser: flatten + dedupe identitas (Set sesudah 128). Node: flatten tanpa dedupe. Lookup sibling disimpan di Symbol di target (proxy/copy dapat WeakMap sendiri). Selector dibatasi `scope.root`. |
| `src/core/transforms.js` | 128 | penuh | Parse inline transform CSS (dekomposisi translate/scale multi-arg, pertahankan rotate3d/matrix) + bangun string transform urutan tetap perspective→translate→rotate→scale→skew→matrix dengan shorthand gabungan. |
| `src/core/units.js` | 61 | penuh | Konversi unit: sudut matematis; unit CSS lain diukur lewat clone elemen di DOM (baseline 100). Cache global berkunci `nilai+unitAsal+unitTujuan` **tanpa konteks elemen** — bisa basi sesudah resize/ganti font/beda elemen. Jangan pakai di jalur deterministik tanpa `force`. |
| `src/core/values.js` | 325 | penuh | Dekomposisi nilai (number/unit/color/complex/relatif `+= -= *=`), baca nilai asli (adapter dulu, lalu objek/atribut/transform/CSS/computed), CSS var (fallback document root bahkan untuk target non-DOM — di Node tanpa document ini rawan), `composeComplexValue` mengisi `_numbers` sebelum string. Objek hasil dekomposisi adalah **singleton mutable bersama** — konsumsi segera, jangan disimpan. |

### Modul lain

| File | Baris | Status | Isi & pelajaran |
|---|---|---|---|
| `src/animatable/animatable.js` | 161 | penuh | `createAnimatable`: properti jadi fungsi getter/setter yang me-retarget tween dari nilai kini (`_number/_numbers`), durasi via `stretch`, callback gabungan lewat animasi dummy. Interaktif/stateful — bukan untuk seek; idenya (retarget dari nilai terbaca) berguna untuk koreksi manual antar beat. |
| `src/draggable/draggable.js` | >1000 | **terpotong** di `handleMove` | Drag DOM (+proxy objek `{x,y}`): container/bounds/friction/snap/threshold mouse-touch, velocity stack 3 sampel (min interval 17ms, ambil max), release spring/ease, autoscroll tepi, normalisasi titik lewat invers matriks leluhur, ResizeObserver. Ekor (release/settle/enable/revert/factory) belum terbaca. Tidak relevan render offline; pola velocity+snap saja yang mungkin dicuri untuk gerak lempar. |
| `src/easings/linear/factory.js` | 53 | penuh | Piecewise linear multi-titik (`"nilai persen%"`), tanpa titik → `none`. Tanpa sort/clamp x: persen duplikat/tidak urut = pembagi nol/perilaku liar — validasi sendiri bila dicuri. Fondasi `irregular` + hasil convertEase. |
| `src/easings/linear/index.js` | 28 | penuh | `linear()` tanpa argumen = `none`; dengan argumen = factory (tweakable editor). |
| `src/easings/steps/index.js` | 30 | penuh | `steps(n=10, fromStart)`: floor/ceil atas t ter-clamp. Catatan: `fromStart` di t=0 memberi 0, bukan 1/n seperti CSS jump-start. Berguna gerak patah-patah pocong/hantu yang eksak per frame. |
| `src/events/scroll.js` | 993 | penuh | `onScroll` ScrollObserver + ScrollContainer bersama per elemen (Map global): threshold enter/leave (`'end start'` dsb, min/max, relatif, unit), sync mode (metode `'play pause'`/4 arah, ease, smooth numerik via `damp` log-scale, linear), velocity/arah, debug overlay marker, resize debounce. Smooth sync stateful (damp dari progres kini) — tidak seek-murni. Untuk kita hanya konsep threshold/progress yang relevan. |
| `src/layout/layout.js` | >1000 | **terpotong** di `record()` | FLIP auto-layout: snapshot pohon node (id dataset), ukur rect+computed style dengan transform/transition di-mute, deteksi entering/leaving/visibility swap, elemen scalable (img/video/canvas tanpa dekorasi px) dianimasikan via scale supaya persis, `swapAt/enterFrom/leaveTo`, dibangun di atas timeline + WAAPI. Kelas `AutoLayout`/factory belum terbaca. Konsep snapshot→diff→tween bisa dicuri untuk transisi label/panel meme, bukan implementasi DOM-nya. |
| `src/types/index.js` | 722 | penuh | Semua tipe JSDoc (sumber `.d.ts`): Defaults/Timer/Tween/Timeline/WAAPI/Animatable/Scope/Scroll/Draggable/Text/SVG. Dari sini terkonfirmasi `scope/scope.js` ada dan parameter `priority`, `persist`, `seed` stagger/scramble. Klaim tipe `seed` scramble "reproducible" bertentangan dengan implementasi stateful-nya (lihat scramble). |
| `src/utils/chainable.js` | 174 | penuh | Util angka bisa dirantai sebagai modifier lewat Proxy+curry (`clamp(...).round(...)` sebagai fungsi nilai). `damp` chainable mengonversi dt ke ms. |
| `src/utils/target.js` | 176 | penuh* | `utils.get/set/remove/cleanInlineStyles`. `get` warna selalu `rgba(...)`; `set` = animasi durasi 0 komposisi `none` (tidak menimpa tween aktif) yang langsung di-resume; `remove` membersihkan WAAPI + renderable. |
| `src/utils/time.js` | 57 | penuh | `sync(cb)` = timer 1ms onComplete (tunda seframe engine); `keepTime(fn)` = bangun ulang effect sambil mempertahankan iterasi/progres/arah — pola resplit teks tanpa lompat waktu. |

## 3. File sesi sebelumnya (sudah penuh, tidak diulang)

`src/index.js` (20), `src/animation/animation.js` (869),
`src/animation/composition.js` (261), `src/animation/additive.js`
(147), `src/timeline/position.js` (86), `src/utils/stagger.js` (313),
`src/utils/random.js` (197), `src/utils/number.js` (84),
`src/easings/spring/index.js` (320), `src/easings/eases/parser.js`
(215), `src/easings/cubic-bezier/index.js` (68),
`src/easings/irregular/index.js` (45), `src/waapi/waapi.js` (535).
Detailnya di `anime.md`.

## 4. Temuan terpenting buat pipeline kita

1. **Seek memang jalur resmi yang deterministik** — gate fps anak
   timeline hanya berlaku saat engine ticking; seek dari luar selalu
   me-render, dan pemilik properti timeline diturunkan dari waktu
   saja. Syaratnya: timeline paused (seek saat main akan resume),
   callback di-mute, dan state tidak digantungkan ke callback.
2. **Scramble tidak seek-murni walau ber-seed** (RNG stateful di
   modifier). Tulis ulang murni berbasis hash(seed, char, langkah).
3. **Adapter Three sekarang terbaca dari sumber**, bukan lagi
   sekunder: nama datar + derajat, material/uniform/TSL otomatis,
   instance proxy dengan flush via monkey-patch `layers.test`
   (panggil `commitChanges` eksplisit sesudah seek), auto-hide
   scale/opacity 0, skew via monkey-patch `updateMatrix`.
4. **State global di mana-mana**: engine, defaults, precision,
   timeUnit, registry adapter, cache unit/property/resolver,
   `window.AnimeJS`. Satu film per proses untuk render batch.
5. **Efek samping tersembunyi**: setter fps menaikkan default global;
   cache konversi unit tanpa konteks elemen; splitText locale
   lingkungan + resplit async font/resize; `visible` auto-hide.
   Semua harus dibekukan/dimatikan saat build.
6. **Hook editor proprietari** menyusup ke timeline/layout/set/
   tweakable — tanpa editor jalurnya bersih, tapi jangan anggap
   editor ikut MIT (lihat `anime.md` §7).
7. Disiplin performa yang bisa dicuri: linked list tickable/tween,
   ease bersama sekali per frame, gate tulis-ulang via NaN,
   descriptor/singleton mutable yang dikonsumsi segera, `-0` untuk
   bentuk objek V8, pembulatan waktu 7 desimal + toleransi batas.

## 5. Sisa antrean

1. `src/scope/` — listing 429; diketahui ada `scope.js` + `index.js`
   dari impor. Belum dibuka.
2. `src/svg/` — listing 429; isi folder belum terpetakan sama sekali
   (dari dokumentasi: morph/draw/motion-path, belum dari sumber).
3. `src/waapi/composition.js` + `src/waapi/index.js` — belum dibuka
   (listing waapi 429 sesi ini; nama file dari sesi sebelumnya).
4. Ekor `src/draggable/draggable.js` sesudah `handleMove` dan ekor
   `src/layout/layout.js` sesudah `LayoutSnapshot.record()` —
   halaman GitHub terpotong; perlu cara baca lain yang tetap
   halaman GitHub (mis. anchor baris) di sesi berikut.
5. 14 file kecil tidak ter-render (§1) — isinya belum terverifikasi
   teksnya, hanya ukuran; jangan diklaim re-export sebelum terbaca.

## 6. Pembaruan antrean (sesi lanjutan 2026-12-21)

Dikerjakan sesudah §5, tetap hanya `browser.open`/`browser.search`
dari GitHub `juliangarnier/anime` branch `master`. **Tidak ada
instal, clone, menjalankan script, atau WASM.** Kunci pembukanya:
tautan **Raw** di halaman blob GitHub (`.../raw/refs/heads/master/...`)
ter-render sebagai teks penuh dan bisa di-`line_start`, sedangkan
halaman blob terpotong di ±1000 baris sumber pertama dan file kecil
1 baris tidak ter-render isinya. Jadi ekor file besar dan file kecil
dibaca lewat Raw; file lain lewat blob biasa. Permintaan rapat
memicu 429 dua kali (lihat sisa di bawah); sesudah itu jeda
12–45 detik antar-`browser.open`.

### Cakupan jujur baru

Folder `svg/` sekarang terpetakan: `drawable.js`, `helpers.js`,
`index.js`, `morphto.js`, `motionpath.js` (5 file). Total
terpetakan naik 67 → **72 file**.

| Kategori | Jumlah file |
|---|---|
| Dibaca **penuh** sampai ekor | **70** |
| Belum terbaca (429 sesi ini, tidak diulang) | **2** |
| **Total terpetakan** | **72** |

Rincian kenaikan dari 47 penuh: scope 2 + waapi 2 + svg 3
(drawable/morphto/motionpath) + ekor 2 file besar
(draggable/layout, sekarang penuh) + 14 file kecil = +23 → 70.
**Sisa antrean persis: `src/svg/helpers.js` dan
`src/svg/index.js`** — keduanya kena 429 saat dibuka sesi ini dan
tidak diulang; isi `helpers.js` baru dikenal sebatas impornya di
file lain (`getPath` dipakai morphto/motionpath), `index.js` belum
terverifikasi teksnya. §5 nomor 1–5 selain dua file itu tuntas.

### Scope

| File | Baris | Status | Isi & pelajaran |
|---|---|---|---|
| `src/scope/scope.js` | 262 | penuh | `Scope`/`createScope({root, defaults, mediaQueries})`. Root: React ref (`.current`) / Angular ref (`.nativeElement`) / selector / fallback `doc`. `defaults` scope = `mergeObjects(scopeDefaults, globals.defaults)` saat konstruksi (snapshot; perubahan global sesudahnya tidak masuk), tanpa defaults scope memakai objek global yang sama persis. Inti `execute(cb)`: tukar global `scope.current/root` + `globals.defaults`, segarkan `matches`, pulihkan di `finally` (aman bila cb throw). `add(fn)` simpan constructor + jalankan sekarang, return fn = cleanup; `add(name, fn)` = method yang selalu jalan di dalam `execute`. `refresh()` (dipicu event `change` media query via `handleEvent`): revert revertibles+cleanup urutan terbalik, jalankan ulang constructors; yang `addOnce`/`keepTime` tidak diulang. Identitas once berbasis **indeks urutan panggilan** (`onceIndex`) — panggilan kondisional yang berubah urutan/jumlah menggeser pasangan once-nya. `register(revertible)` dirutekan ke daftar once/normal menurut flag `this.once` terakhir yang diset `add`/`addOnce`/`keepTime` (stateful, bukan parameter). `revert()`: semua daftar di-revert terbalik, listener media query dilepas, `methods/data/matches` dikosongkan. Pelajaran: pola tukar-global + pulihkan-di-finally ini yang membuat defaults per-film aman; tapi scope tetap state global, bukan konteks murni — satu film per proses tetap berlaku. |
| `src/scope/index.js` | 1 | penuh (Raw) | `export * from './scope.js'`. |

### SVG

| File | Baris | Status | Isi & pelajaran |
|---|---|---|---|
| `src/svg/drawable.js` | 118 | penuh | `createDrawable(selector, start=0, end=0)` → Proxy per elemen geometri; atribut virtual `draw: "v1 v2"` diterjemahkan di `setAttribute` jadi `stroke-dashoffset`/`stroke-dasharray` dengan `pathLength` dipaksa konstanta `K`. Gap dash ditambah `10*scale` kecuali draw penuh (0→1 / 1→0) supaya ujung tidak bocor; `stroke-linecap` non-butt dipaksa `butt` saat `v1===v2` (titik nol tidak menggambar dot). Faktor skala CTM (rata-rata skala X/Y) hanya diterapkan bila `vector-effect: non-scaling-stroke`. Jebakan: draw awal hanya dipasang bila `pathLength` belum sama dengan `K` — elemen yang sudah ber-`pathLength=K` tidak menerima start/end awal. Proxy hanya trap `get` (fungsi di-`Reflect.apply` ke target, `proxyTargetSymbol` membuka target asli). Murni fungsi dari (v1,v2) → seek-aman; idenya (dashoffset ternormalisasi) bisa dicuri untuk garis/rute yang menggambar dirinya di Three.js. |
| `src/svg/morphto.js` | 59 | penuh | `morphTo(path2, precision=.33)` = function-value pengembali `[v1, v2]`. Hanya `path/polygon/polyline`, selain itu throw (target invalid juga throw). `precision=0`: pakai atribut `d`/`points` mentah (jumlah titik harus cocok sendiri). Selain itu: resample kedua bentuk per panjang busur seragam, `maxPoints = max(ceil(len1*p), ceil(len2*p))`, jadi polyline `M/L` (atau points koma); korespondensi titik murni fraksi panjang, bukan fitur bentuk — morph bisa melintir bila titik awal/arah beda. `prevTween._value` dipasang balik dulu sebelum ukur. Catatan jujur: tidak ada cek path1/path2 setipe (path→polygon membaca `d` dari polygon), `isPath` cek `tagName==='path'` case-sensitive, x dibulatkan 3 desimal tapi y tidak, `maxPoints=1` membuat `t=i/(maxPoints-1)` NaN. Untuk kita: resample arc-length ini persis resep morph siluet 2D deterministik, bekukan hasil sampling saat build. |
| `src/svg/motionpath.js` | 97 | penuh | `createMotionPath(path, offset=0)` → `{translateX, translateY, rotate}` function-value, tween 0→`getTotalLength()` (kecepatan konstan per panjang busur), modifier membaca `getPointAtLength`. `offset=0`: posisi di-clamp ke ujung; `offset≠0`: wrap modulo (loop mulus, tapi offset kecil pun mengubah perilaku ujung). Sudut = beda hingga ±1 satuan panjang, derajat; sudut **tidak** dikoreksi CTM path, sedangkan x/y menerapkan CTM hanya untuk target non-SVG. Cache `xLookup` bersama: y memakai titik x bila panjangnya sama (hemat `getPointAtLength`, tapi urutan evaluasi x/y menentukan siapa menghitung). Path invalid → return `undefined` diam-diam (beda dari morphTo yang throw). `totalLength`/CTM ditangkap saat function-value dievaluasi per target, titik dibaca ulang tiap modifier (path berubah diikuti). Resep gerak mengikuti kurva seek-murni untuk kamera/karakter kita: posisi = f(panjang busur), sudut = beda hingga. |
| `src/svg/helpers.js` | ±23 (45 baris teks Raw) | penuh (Raw, ronde 2) | Satu-satunya isi: `getPath(path)` internal. Detail §7. |
| `src/svg/index.js` | 3 | penuh (Raw, ronde 2) | Re-export motionpath + drawable + morphto; `helpers.js`/`getPath` **tidak** diekspor publik. Detail §7. |

### WAAPI

| File | Baris | Status | Isi & pelajaran |
|---|---|---|---|
| `src/waapi/composition.js` | 93 | penuh | Registry global linked-list semua `Animation` native per (elemen, properti, parent). `addWAAPIAnimation`: buat animasi native dulu, set `playbackRate`/pause mengikuti parent, catat durasi terpanjang sebagai `controlAnimation`, **baru** hapus animasi lama properti yang sama (lookup baru belum terdaftar, jadi yang terhapus pasti yang lama), lalu daftar. `removeWAAPIAnimation`: `commitStyles()` kecuali `playState==='idle'` (komentar: commit sesudah cancel menimpa perubahan inline sesudahnya), `cancel()`, dan penghapusan **dihitung sebagai selesai** — parent yang semua animasinya terhapus jadi `completed`, `onComplete` + resolve promise (kecuali muted). Jadi replace/cancel bisa memicu onComplete parent lama. `onfinish` hanya dipasang bila tidak `persist`; handler finish basi sesudah seek dibuang dengan cek `playState/currentTime`. Pelajaran: kepemilikan properti WAAPI = satu animasi native per properti, yang baru menang; penyelesaian bersifat hitungan penghapusan, bukan waktu — jangan gantungkan state render ke callback-nya. |
| `src/waapi/index.js` | 1 | penuh (Raw) | `export * from './waapi.js'`. |

### Ekor file besar (sekarang penuh)

| File | Ukuran | Status | Ekor yang baru terbaca |
|---|---|---|---|
| `src/draggable/draggable.js` | ±1239 baris sumber (2478 baris teks Raw) | **penuh** (blob s.d. tengah `handleMove` + Raw ekornya) | Sisa `handleMove`: arbitrase scroll sentuh (leluhur scrollable di tepi/tengah menentukan drag vs scroll), threshold mouse/touch sebelum `dragged`, `pointerEvents:none` di trigger + listener `preventDefault` sentuh. `handleUp` = fisika release: jarak lempar `ds = velocity*150` searah sudut, tujuan di-snap lalu clamp bounds, durasi dari spring (`settlingDuration`, dikurangi `minSettlingDuration` bila spring bukan dari user; ease spring hanya bila user memberi spring), overshoot keluar bounds dianimasikan dua `JSAnimation` composition `blend` (ke titik overshoot 65% durasi + ke tujuan) yang digerakkan `overshootTicker`, `onRelease` dipanggil **sesudah** animasi release dibuat supaya bisa dibatalkan dari callback. Lalu `reset/enable/disable/revert/handleEvent/createDraggable`; `disable()` mengasumsikan `touchActionStyles` sudah ada. Untuk kita tetap tidak relevan render offline; pola velocity→jarak lempar + snap/clamp + overshoot blend yang bisa dicuri buat gerak lempar deterministik. |
| `src/layout/layout.js` | ±1720 baris sumber (3439 baris teks Raw) | **penuh** (blob s.d. tengah `LayoutSnapshot.record()` + Raw ekornya) | Sisa `record()`: mute transform leluhur root, register pohon node + node detached yang id-nya cocok, tandai target+leluhurnya, simpan scroll, pulihkan transform. `AutoLayout`: default durasi 350ms, ease `inOut(3.5)`, `swapAt/enterFrom/leaveTo` default `{opacity:0}` (swapAt ease `inOut(1.75)`), set properti transisi (opacity/fontSize/color/backgroundColor/borderRadius/border/filter/clipPath + dari params), konstruktor langsung `oldState.record()`. `record()`: cancel transformAnimation + timeline, pulihkan inline style, snapshot segar khusus jalur editor. `animate()`: diff old/new jadi entering/leaving/animating/swapping (toleransi ukuran 1px), semua target diposisikan absolute (grid dipaksa block, inline tidak dipindah), properti non-transform dianimasikan timeline `composition:'none'`, transform/translate + scaling lewat WAAPI yang di-`sync` ke timeline, node non-target di-swap lewat `timeline.call` di tengah durasi (`delay+duration/2`) dengan ease terbalik `1-ease(1-t)` untuk paruh kedua, scroll dipulihkan via rAF, `muted:false` dipaksa, hook editor di `animate/update/createLayout`. `update(cb)` = record→cb→animate; `revert()` = complete timeline+WAAPI, revert snapshot, pulihkan transition via rAF. Pelajaran: FLIP-nya seek-able sebatas timeline-nya, tapi pembangunan animate memutasi DOM (absolute/swap call/rAF) — untuk pipeline kita ambil model snapshot→diff→tween-nya saja, bekukan di build. |

### 14 file kecil (semua penuh via Raw)

Semuanya re-export, sekarang terverifikasi teksnya, bukan dugaan:

- `adapters/index.js`: `export { registerAdapter } from './registry.js'`
- `animatable/index.js`: `export * from './animatable.js'`
- `animation/index.js`: `export * from './animation.js'`
- `draggable/index.js`: `export * from './draggable.js'`
- `easings/index.js` (6 baris): re-export cubic-bezier, steps,
  linear, irregular, spring, eases
- `easings/eases/index.js`: `export { eases, parseEaseString } from './parser.js'`
- `easings/none.js`: `export const none = t => t`
- `engine/index.js`: `export * from './engine.js'`
- `events/index.js`: `export * from './scroll.js'`
- `layout/index.js`: `export * from './layout.js'`
- `text/index.js` (2 baris): re-export split + scramble
- `timer/index.js`: `export { Timer, createTimer } from './timer.js'`
- `timeline/index.js`: `export * from './timeline.js'`
- `utils/index.js` (7 baris): re-export chainable, random, time,
  target, stagger, plus `forEachChildren/addChild/removeChild` dari
  `core/helpers.js` dan `parseColor` (alias
  `convertColorStringValuesToRgbaArray`) dari `core/colors.js`;
  `utils/number.js` tidak ikut diekspor di sini.

### Temuan tambahan buat pipeline kita

1. **Raw GitHub adalah jalur baca penuh yang sah** untuk file
   >1000 baris dan file 1 baris; blob saja tidak cukup. Tetap
   baca-saja, tanpa clone/instal/script.
2. **SVG bertiga seek-murni sebagai fungsi**: drawable (dash
   ternormalisasi), morphTo (resample arc-length), motionPath
   (posisi/sudut dari panjang busur) — ketiganya resep langsung
   untuk garis menggambar, morph siluet, dan gerak mengikuti
   kurva di film kita, asal sampling dibekukan saat build dan
   jebakan kecilnya (draw awal, korespondensi titik, sudut tanpa
   CTM, offset wrap) ditangani.
3. **Scope = tukar global yang dipulihkan di finally**, bukan
   isolasi sejati; defaults scope adalah snapshot saat konstruksi
   dan identitas once berbasis urutan panggilan.
4. **Penyelesaian WAAPI dihitung dari penghapusan**, dan
   replace/cancel dapat memicu `onComplete` parent lama — callback
   bukan sumber kebenaran waktu.
5. **Layout/draggable penuh sekarang**, tapi keduanya mesin
   interaktif DOM (mutasi absolute, swap call di tengah timeline,
   rAF, listener pointer); yang dicuri modelnya
   (snapshot→diff→tween, velocity→lempar+snap), bukan
   implementasinya.

Sisa antrean akhir sesi itu: hanya `src/svg/helpers.js` +
`src/svg/index.js` (429). Keduanya ditutup di ronde 2 (§7):
**cakupan akhir 72/72 file `src/` terpetakan terbaca penuh,
sisa antrean kosong.**

## 7. Ronde 2 (2026-12-21) — penutup antrean: `svg/helpers.js` + `svg/index.js`

Dibaca penuh lewat Raw GitHub branch `master`
(`raw.githubusercontent.com/juliangarnier/anime/master/src/svg/...`)
dengan `browser.open` saja. **Tidak ada instal, clone, menjalankan
script, atau WASM. Tidak kena 429 ronde ini.**

### `src/svg/helpers.js` — penuh (45 baris teks Raw, ±23 baris sumber)

Isinya tepat satu fungsi, `getPath(path)`, plus impor `isSvg`
dari `core/helpers.js`, `parseTargets` dari `core/targets.js`,
dan tipe JSDoc `TargetsParam` → return `SVGGeometryElement|void`:

```js
export const getPath = path => {
  const parsedTargets = parseTargets(path);
  const $parsedSvg = parsedTargets[0];
  if (!$parsedSvg || !isSvg($parsedSvg))
    return console.warn(`${path} is not a valid SVGGeometryElement`);
  return $parsedSvg;
}
```

Temuan & jebakan:

- **Hanya target pertama yang dipakai.** `parseTargets` menerima
  selector/elemen/array (dan dibatasi `scope.root`, lihat
  `core/targets.js`), tapi `getPath` mengambil `[0]` saja —
  elemen sisanya dibuang diam-diam, tanpa peringatan.
- **Validasinya hanya `isSvg` di file ini.** Tidak ada cek
  kemampuan geometri (`getTotalLength`/`getPointAtLength` dsb)
  di sini; apakah elemen SVG non-geometri lolos bergantung
  definisi `isSvg` di `core/helpers.js`, bukan file ini.
  Pemanggil yang menanggung akibatnya — dan perilakunya beda:
  `morphTo` throw pada target invalid, `createMotionPath`
  return `undefined` diam-diam (lihat tabel SVG §6).
- **Invalid = `console.warn` + `undefined`.** Yang di-return
  adalah nilai return `console.warn` (undefined), bukan throw.
  Pesan peringatannya menginterpolasi `path` mentah: selector
  string terbaca enak, tapi elemen/array objek tampil sebagai
  `[object Object]` — debugging-nya miskin konteks.
- **Tanpa cache, tanpa state.** Tiap panggilan mem-parse ulang
  target; murni resolusi + validasi, jadi seek-aman. Yang
  diwarisi dari `parseTargets`: dedupe/flatten dan batas scope.
- Pelajaran buat pipeline kita: pola "resolusi satu target +
  validasi" ini benar bentuknya, tapi untuk render deterministik
  validasi harus lebih keras dan gagal di build: cek kemampuan
  geometri eksplisit, tolak target ganda (atau nyatakan
  first-wins dengan sadar), dan bekukan elemen hasil resolusi —
  jangan parse ulang per frame dan jangan andalkan warn+undefined
  yang baru meledak (atau diam) di pemanggil.

### `src/svg/index.js` — penuh (3 baris sumber)

```js
export * from './motionpath.js';
export * from './drawable.js';
export * from './morphto.js';
```

- Ekspor publik modul svg = tepat tiga utilitas:
  `createMotionPath`, `createDrawable`, `morphTo`.
- **`helpers.js` tidak diekspor** — `getPath` murni internal,
  tidak masuk namespace publik `svg`. Konsisten dengan pola
  modul lain (index = re-export permukaan publik saja).
- Urutan export (motionpath → drawable → morphto) tidak
  berpengaruh selama tidak ada nama bentrok antar-file
  `export *`; saat ini tidak ada bentrok.

### Cakupan akhir

| Kategori | Jumlah file |
|---|---|
| Dibaca **penuh** sampai ekor | **72** |
| Terpotong / belum terbaca | **0** |
| **Total terpetakan `src/`** | **72** |

**72/72, sisa antrean kosong.** Cakupan jujur: "penuh" berarti
halaman blob/Raw terbaca sampai ekor file untuk ke-72 file
terpetakan di `src/` (termasuk 13 file sesi pendahulu di
`anime.md`); bukan berarti hafal kata per kata, dan beberapa
deklarasi pembuka di halaman blob pernah tertelan baris gabungan
crawl (ditandai \* di tabel). Yang dibedah hanya `src/` repo
`juliangarnier/anime` branch `master` — bukan `tests/`,
`examples/`, build/dist, atau paket npm-nya.
