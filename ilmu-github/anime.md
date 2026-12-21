# Ilmu GitHub: juliangarnier/anime (Anime.js)

Dibaca 2026-12-21 langsung dari halaman GitHub repo
`https://github.com/juliangarnier/anime` memakai `browser.open`/`browser.search` saja.
**Tidak ada instal, clone, atau menjalankan script repo. Tidak ada WASM.**
Fokus: ilmu yang bisa dicuri untuk pipeline kita — Three.js headless CPU,
render deterministik frame-by-frame `seek(t)`, motion typography,
horor chibi vertikal, meme kucing label kuning.

## 1. Identitas repo (snapshot saat dibaca)

| Hal | Nilai |
|---|---|
| Bintang | **76.230** |
| Fork | 5.204 |
| Watcher | 791 |
| Commit | 917 |
| Branch default | `master` |
| Commit teratas | `271ec6787976305647d63cb4d406a8b3ca4fe447` |
| Lisensi | **MIT** (`LICENSE.md`, Copyright (c) 2025 Julian Garnier) |
| Versi di `package.json` | **5.1.0** (nama paket `animejs`) |
| Bahasa | JavaScript murni (ES module, `"type": "module"`); tipe digenerate dari anotasi JSDoc, bukan ditulis sebagai TypeScript |
| Dependensi runtime | **Tidak ada.** `three >=0.150.0` dan `@types/three` hanya *peer dependency opsional* untuk adapter Three.js |
| Dibuat | 2016-03-13 |
| Topik | animation, anime, canvas, css, javascript, javascript-library, svg |

README (dibaca penuh dari halaman root) singkat: Anime.js adalah
"fast, versatile and lightweight animation engine for the web" yang bekerja
dengan CSS, SVG, HTML, **WebGL, WebGPU, Canvas2D**, punya API sederhana
dan *visual editor*. Contoh intinya:

```js
import { animate, stagger } from 'animejs';
animate('.square', {
  x: 320,
  rotate: { from: -180 },
  duration: 1250,
  delay: stagger(65, { from: 'center' }),
  ease: 'inOutQuint',
  loop: true,
  alternate: true
});
```

Dokumentasi penuh ada di animejs.com (bukan di repo). README juga memberi
peringatan migrasi: dari V4 lihat release notes V5, dari V3 ikuti panduan
v3→v4 dulu. Artinya: **API berubah besar antar major** (lihat jebakan §7).

### Struktur root

```
.github/  assets/  dist/  examples/  scripts/  src/  tests/
.gitignore  CONTRIBUTING.md  LICENSE.md  README.md
package-lock.json  package.json  rollup.config.js
tsconfig.json  tsconfig.types.json  vite.config.js
```

Build: Rollup → `dist/modules/` (ESM + CJS per modul + `.d.ts`) dan
`dist/bundles/` (ESM + UMD). `package.json` `exports` membuka subpath per
modul: `./timer`, `./animation`, `./timeline`, `./animatable`,
`./draggable`, `./scope`, `./engine`, `./events`, `./layout`,
`./easings` (+ `./easings/eases|linear|steps|irregular|cubic-bezier|spring`),
`./utils`, `./svg`, `./text`, `./waapi`, `./adapters`, `./adapters/three`.
Pelajaran: **tree-shaking per subpath** — ambil modul yang perlu saja.
Catatan lucu: keyword di package.json salah ketik `"treejs"`/`"tree.js"`.

### Struktur `src/`

```
src/
  index.js        ← barrel: export * dari semua modul + globals, version
  adapters/       ← registerAdapter + adapter Three.js
  animatable/     animation/   core/       draggable/
  easings/        engine/      events/     layout/
  scope/          svg/         text/       timeline/
  timer/          types/       utils/      waapi/
```

`src/index.js` (20 baris, dibaca penuh) hanya re-export; `easings`,
`utils`, `svg`, `text` juga diexport sebagai namespace (`export * as utils`).

## 2. Cakupan baca — jujur

### Dibaca penuh sampai ekor (halaman GitHub, semua chunk)

| File | Isi |
|---|---|
| `README.md` (via root) | penuh |
| `package.json` (246 baris) | penuh |
| `LICENSE.md` | penuh |
| `src/index.js` (20) | penuh |
| `src/animation/animation.js` (869) | penuh, 4 chunk |
| `src/animation/composition.js` (261) | penuh |
| `src/animation/additive.js` (147) | penuh |
| `src/timeline/position.js` (86) | penuh |
| `src/utils/stagger.js` (313) | penuh |
| `src/utils/random.js` (197) | penuh |
| `src/utils/number.js` (84) | penuh |
| `src/easings/spring/index.js` (320) | penuh |
| `src/easings/eases/parser.js` (215) | penuh |
| `src/easings/cubic-bezier/index.js` (68) | penuh |
| `src/easings/irregular/index.js` (45) | penuh |
| `src/waapi/waapi.js` (535) | penuh, 2 chunk |

Listing folder yang berhasil dipetakan: `src/`, `src/timeline/`
(composition, index, position, timeline), `src/animation/`
(additive, animation, composition, index), `src/easings/`
(cubic-bezier, eases, irregular, linear, spring, steps, index, none),
`src/easings/eases/` (index, parser), `src/utils/`
(chainable, index, number, random, stagger, target, time), `src/waapi/`
(composition, index, waapi), dan folder easing daun.

### Terpotong / tidak ter-render

- `src/easings/index.js` (6 baris) dan `src/timeline/index.js` (1 baris):
  halaman hanya menampilkan ukuran file, isi tidak ter-render teksnya.
  Isinya hampir pasti re-export, tapi **tidak diklaim dibaca**.
- Beberapa baris kode di file besar tampil menyatu/terlompat di hasil
  crawl (mis. deklarasi `parsedTargets` di konstruktor `JSAnimation`
  tidak terlihat). Kesimpulan di bawah hanya dari bagian yang terbaca;
  tidak ada klaim bug dari potongan yang hilang itu.

### Hanya dipetakan / dari search, TIDAK dibuka filenya

Permintaan paralel memicu rate-limit browser (429); sesuai aturan,
permintaan yang gagal itu tidak diulang. Akibatnya folder berikut
**tidak dibuka**: `src/adapters/`, `src/core/`, `src/timer/`,
`src/types/`, `src/text/`, `src/engine/`, dan file
`src/timeline/timeline.js`. Juga tidak dibuka: `animatable/`,
`draggable/`, `scope/`, `events/`, `layout/`, `svg/`,
`easings/steps|linear|none`, `utils/chainable|target|time`,
`timeline/composition.js`, `waapi/composition.js`, `tests/`, `examples/`.

Info tentang bagian itu di catatan ini berasal dari `package.json`,
impor yang terlihat di file yang dibaca penuh, dan hasil `browser.search`
(dokumentasi animejs.com + release notes) — ditandai sebagai sumber
sekunder bila dipakai. Jadi: **inti tween/timeline-position/stagger/
spring/easing/WAAPI dibaca dari sumber; adapter Three, engine, timer,
text hanya dipetakan.**

## 3. API inti

Sejak v4 (bertahan di v5) tidak ada lagi objek global `anime()`.
Semua named import / factory:

- `animate(targets, params)` → `JSAnimation` (extends `Timer`).
  Target: selector CSS, elemen DOM, objek JS biasa, array campuran.
  Properti apa pun di params yang bukan parameter timing dianggap
  properti yang dianimasikan.
- `createTimeline(params)` → timeline dengan `.add(targets, params, position)`,
  `.set(...)`, `.call(fn, position)`, `.label(name, position)`,
  `.sync(anim, position)`, `.remove(targets, prop?)`, `defaults` untuk anak.
- `createTimer(params)` — basis playback semua: `play/pause/resume/
  restart/reverse/alternate/seek(time, muteCallbacks?)/complete/cancel/
  reset/stretch(duration)`, properti `duration`, `currentTime`,
  `progress`, `iterationCount`, `speed`/`playbackRate`, dan `.then()`
  (promise penyelesaian). *(Daftar metode timer dari search/dokumentasi;
  file timer tidak dibuka.)*
- `stagger(value, params)` → fungsi `(target, i, targets, …) => nilai`.
- Easing: string (`'outQuad'`, `'inOut(3)'`, `'outBack(1.7)'`),
  fungsi `t => …`, atau objek spring dari `spring({...})`
  (`createSpring` sudah deprecated, memunculkan warning).
  `eases.*`, `cubicBezier(x1,y1,x2,y2)`, `steps`, `linear(...)`,
  `irregular(...)` diimpor terpisah.
- `waapi.animate(targets, params)` + `waapi.convertEase(fn, samples)`.
- `splitText(target, params)` / `scrambleText(...)` (modul text).
- `utils`: `set/get/remove`, `random`, `createSeededRandom`,
  `randomPick`, `shuffle`, `clamp`, `snap`, `round`, `lerp`, `damp`,
  `mapRange`, `wrap`, `degToRad/radToDeg`, chainable utils.
- `engine`: objek global bersama — `defaults`, `timeUnit` (`'ms'`/`'s'`),
  `precision`, `speed`, `fps`, `pauseOnDocumentHidden`,
  `useDefaultMainLoop`, `update(time?)`, `pause()/resume()`.
  *(Dari search; file engine tidak dibuka.)*
- Adapter: `registerAdapter()` dari `animejs/adapters`;
  `import 'animejs/adapters/three'` (side-effect) untuk Three.js.
  *(Dari search/dokumentasi; folder adapters tidak dibuka.)*

### Parameter tween (dari `animation.js` yang dibaca penuh)

Per properti bisa: nilai tunggal (ke), `[from, to]`, array >2 nilai
(keyframe berurutan), array objek keyframe
`[{to, from?, duration?, delay?, ease?, composition?, modifier?, muted?}, …]`,
atau objek `{from, to, …}`. Di level animasi ada juga
`keyframes:` dua bentuk: array frame `{x:…, y:…, duration:…}` dan
objek persen `{'0%': {…}, '50%': {…}, '100%': {…}}` —
`generateKeyframes()` mengubah keduanya jadi array per-properti,
termasuk meniru posisi ease WAAPI (ease di keyframe persen digeser ke
segmen sebelumnya) dan membagi durasi dengan sisa pembulatan di
keyframe terakhir supaya totalnya pas.

Nilai bisa fungsi `(target, i, targets, prevTween) => nilai`
(function-based value), relatif (`'+=100'`, `'-=…'`, operator lain),
berunit (`'2.75rem'`), warna, string kompleks multi-angka
(didekomposisi jadi array angka + potongan string), boolean
(flip di tengah tween, seperti nilai diskret CSS).

Timing: `duration`, `delay`, `ease`, **`playbackEase`** (ease untuk
seluruh progres animasi, di atas ease per-tween), `loop`, `loopDelay`,
`alternate`, `reversed`, `autoplay` (bool atau scroll observer),
`frameRate`, `playbackRate`, `composition`, `modifier`
(transformasi nilai sebelum ditulis, mis. `round`), `muted`,
callback `onBegin/onUpdate/onRender/onComplete` dsb.

## 4. Konsep yang bisa dicuri untuk pipeline kita

### 4.1 Timeline deterministik + `seek(t)` — ini yang paling relevan

- Modelnya bukan "mainkan lalu rekam", tapi **pohon tickable**:
  Timeline → JSAnimation → Tween (linked list `_head/_tail/_next/_prev`).
  Setiap tween punya `_startTime`, `_updateDuration`, `_changeDuration`,
  `_fromNumber/_toNumber`, `_ease` yang sudah diparse sekali di awal.
  Render pada waktu t = evaluasi murni dari struktur itu.
- `seek(time, muteCallbacks)` dan setter `currentTime`/`progress`
  mengevaluasi semua anak ke timestamp mana pun, maju/mundur.
  Untuk kita: bangun timeline sekali dengan `autoplay: false`, lalu
  per frame `tl.seek(frame / fps * 1000, true)` → render Three →
  tangkap frame. Persis pola `seek(t)` kita, tapi dengan orkestrasi
  label/overlap yang sudah jadi.
- **Posisi timeline** (`position.js`, dibaca penuh): angka absolut,
  `undefined` = di akhir, `'<'` = akhir anak sebelumnya,
  `'<<'` = awal anak sebelumnya, label bernama, dan operator relatif
  terhadap label/akhir/`<<` seperti `'label+=300'`, `'-=140'`,
  bahkan `'*='`. Durasi timeline = max dari `offset+delay+duration`
  anak, dihitung rekursif ke parent. Ini bahasa penempatan beat yang
  enak untuk narator: `.label('jumpscare', …)`, lalu track lain
  menempel `'jumpscare-=120'` tanpa angka ms rapuh.
- `stagger()` bisa jadi argumen posisi `.add()` — anak-anak tersebar
  di timeline, bukan cuma delay.
- `.call(fn, position)` dan `.set(...)` untuk kejadian diskret
  (ganti label kuning, bunyi kentongan, potong kamera) di beat persis.
  Hati-hati: callback saat seek harus idempoten/murni — pakai
  `muteCallbacks` saat scrub render, dan turunkan state dari t,
  bukan dari riwayat callback.
- `stretch(newDuration)`: menskala seluruh animasi/timeline (dan
  tween-nya) proporsional, dengan pembulatan waktu 7 desimal supaya
  tween yang berakhir di akhir iterasi tetap berakhir persis di sana.
  Berguna memaskan adegan ke durasi narator yang berubah.
- `refresh()`: menghitung ulang function-based value (dan takeover
  timeline) tanpa membangun ulang — mis. setelah layout teks berubah.
- `playbackEase`: satu ease global untuk progres keseluruhan
  (slow-mo masuk jumpscare) tanpa mengutak-atik tiap tween.
- `muted` per animasi/properti (baru v5): timing dan tempat di daftar
  tween dipertahankan, tapi nilai tidak ditulis dan callback tidak
  jalan. Enak untuk A/B track (matikan tremble, timing tetap sama)
  dan untuk placeholder beat.
- Engine bisa digerakkan dari loop luar: `engine.useDefaultMainLoop = false`
  lalu `engine.update(time)` dari loop render kita (v5 menerima argumen
  waktu opsional, menurut release notes via search). Di Node, engine
  memakai timer host, bukan rAF. Tetap saja untuk render offline,
  `seek` per frame lebih deterministik daripada `update(now)`.
- `engine.timeUnit = 's'` mengganti satuan semua timing ke detik —
  cocok dengan kebiasaan kita (detik), tapi ini **global**, jadi
  putuskan sekali di awal proses.

### 4.2 Komposisi tween: `replace` / `blend` / `none` (+ `muted`)

Dari `composition.js` + `additive.js` (dibaca penuh):

- `replace` (default): tween baru mengambil alih properti dari tween
  sebelumnya. Di dalam satu timeline, pengambilalihan ("takeover")
  dijadwalkan pada waktunya dan nilai awal **disampel dari tween
  sebelumnya tepat di titik potong** (`sampleAtCut`), jadi tidak ada
  lompatan nilai. Di luar timeline bersama, tween lama di-override
  permanen (bahkan yang belum mulai, sejak v5).
- `blend`: aditif. Tween diubah jadi delta menuju 0, lalu satu
  "lookup tween" menulis `nilai dasar + Σ delta semua blend`.
  Urutan penjumlahan dijaga (dari yang terakhir ditambahkan) supaya
  floating point konsisten. **Ini pola layering gerak yang kita
  butuhkan**: jalan dasar (replace) + tremble takut (blend) +
  guncangan jumpscare (blend) + napas (blend) pada properti yang sama
  tanpa saling menimpa.
- `none`: tanpa komposisi — dan otomatis dipakai bila target ≥ 1000
  (`K`) demi kecepatan pembuatan tween. Pelajaran: untuk partikel/
  kerumunan besar, matikan bookkeeping per properti.
- Jalur cepat render: bila semua tween sederhana (angka, objek JS,
  timing sama, tanpa blend/sibling) dipakai `renderSimpleTweens`;
  bila semua tween berbagi ease+start+durasi, ease dihitung sekali
  per frame untuk semua. Custom ease juga hanya jalan sekali per
  frame untuk grup yang berbagi timing (v5). Untuk CPU headless:
  **kelompokkan tween se-timing, hitung ease sekali**.

### 4.3 Stagger — jauh lebih kaya dari "delay berurutan"

Dari `stagger.js` (dibaca penuh), `stagger(val, params)`:

- `val` bisa angka (jarak per langkah), string berunit, atau range
  `[dari, ke]` yang didistribusikan merata.
- `from`: `'first' | 'center' | 'last' | 'random' | indeks |
  [x, y] / [x, y, z]` ternormalisasi 0–1 (titik asal bebas di grid).
- `grid: [kolom, baris]` atau **`[kolom, baris, kedalaman]` (3D)**:
  jarak Euclidean dari asal; `axis: 'x'|'y'|'z'` membatasi ke satu sumbu
  (gelombang menyapu satu arah).
- **`grid: true` (auto-grid)**: posisi diambil dari
  `getBoundingClientRect()` untuk DOM, atau dari `{x, y}` / `{x, y, z}`
  objek JS — lalu jarak dinormalisasi oleh jarak terdekat non-nol.
  Untuk kita: gelombang stagger dari posisi dunia sebenarnya
  (pohon/lampu rumah warga menyala menjalar dari titik hantu),
  tanpa menyusun grid manual.
- `ease` pada stagger: distribusi jarak di-ease dulu
  (`ease(v/max)*max`) — kerumunan huruf rapat di awal, renggang di akhir.
- `reversed`, `start` (offset awal, bisa posisi timeline/label),
  `total` (jumlah semu), `use` (ambil indeks dari properti/fungsi
  target, mis. `dataset.line`), `modifier` (transformasi hasil).
- **`seed` + `jitter`** (baru): jitter acak per target
  (angka atau `[awal, akhir]` yang membesar mengikuti progres stagger)
  dan `from: 'random'` bisa dibuat **reproducible dengan seed**.
  Tanpa seed, urutan acak memakai `Math.random` → tidak deterministik.
  Untuk render kita: selalu pasang seed.
- Hasil dibulatkan 7 desimal; nilai dihitung sekali lalu di-cache
  (`values`, `cachedOffset`) pada pemanggilan pertama.

Pemakaian langsung: kata-per-kata narator chibi (`delay: stagger(…)`
atau posisi stagger), huruf label kuning meme kucing muncul dari
tengah, baris teks motion typography menyapu per sumbu, lampu desa
grid 3D, pocong melompat dengan jitter ber-seed.

### 4.4 Spring analitik — deterministik, bukan integrasi

Dari `easings/spring/index.js` (dibaca penuh). Ini temuan penting:

- Spring **bukan simulasi per frame** (tidak ada integrasi Euler yang
  bergantung riwayat). Ia solver analitik persamaan pegas teredam
  (diadaptasi dari demo WebKit/Apple): tiga rezim underdamped
  (`exp(-ζω₀t)(cos ωd t + b·sin ωd t)`), critically damped,
  overdamped (bentuk exp, menghindari cosh/sinh → Infinity).
  `ease(t)` adalah fungsi murni dari t → **aman untuk seek acak**,
  frame yang sama selalu menghasilkan nilai yang sama.
- Dua cara parameterisasi yang saling bisa dikonversi:
  fisik (`mass, stiffness, damping, velocity`) atau perseptual ala
  SwiftUI (`bounce` −1..1, `duration` = *perceived duration*).
  `stiffness = (2π/durasi)²`, damping dari bounce.
- Durasi tween spring = **settling duration** yang dihitung di awal
  dengan memindai solver (langkah 0,02; dianggap diam bila
  `|1−solve| < 0,0005` selama jendela rest 200 ms; maks 60 detik).
  Jadi timeline tahu persis kapan spring selesai — tidak ada
  "animasi menggantung tak tentu" di render offline.
- `spring.stretch(durasi)` (v5): menyetel ulang stiffness/damping/
  velocity menurut dimensi waktunya (s ∝ 1/f², d ∝ 1/f, v ∝ 1/f)
  sehingga bentuk kurva/bounce sama tapi settle tepat di durasi
  target; ada lantai `minSettlingDuration` (jendela rest 200 ms).
  Untuk kita: pantulan label/kepala chibi yang harus selesai persis
  di beat berikutnya.
- **Jebakan**: `ease(t)` punya efek samping — melewati perceived
  duration memicu `onComplete(parent)` dan membalik flag `completed`
  saat seek mundur. Nilai kurvanya murni, callback-nya tidak.
  Di pipeline seek, jangan gantungkan state pada `onComplete` spring.
- Setter `bounce/duration/stiffness/damping/mass/velocity` menghitung
  ulang solver — spring bisa di-tweak, tapi jangan diubah di tengah
  render deterministik.

### 4.5 Easing lain

Dari `eases/parser.js`, `cubic-bezier`, `irregular` (dibaca penuh):

- Easing dibangun generatif: cukup definisikan versi *in* saja
  (Sine, Circ, Expo, Bounce, Back(overshoot=1,7),
  Elastic(amplitude, period), power `t^p`), lalu `out`, `inOut`,
  `outIn` diturunkan dengan rumus cermin. Nama: `inQuad…outInQuint`,
  `inSine`, `outExpo`, dst; power bebas: `out(2)`, `inOut(3.5)`
  (default p=1,68). Default ease keseluruhan menurut panduan migrasi
  adalah `'out(2)'`. Pelajaran: satu keluarga kurva konsisten dari
  sedikit primitif; `outIn` berguna untuk gerak "keluar lalu masuk"
  (label memantul dua arah).
- String ease diparse + di-cache (`parseEaseString`); string tak dikenal
  jatuh ke linear diam-diam — hati-hati typo ease tidak error.
- `cubicBezier(x1,y1,x2,y2)`: solver bisection murni
  (toleransi 1e-7, maks 100 iterasi), tanpa tabel sampel/Newton.
  Deterministik dan sederhana, tapi lebih mahal per panggilan;
  untuk ribuan tween × frame di CPU, curi idenya tapi precompute
  LUT 256 titik sekali. Identitas (x1=y1, x2=y2) → linear.
- **`irregular(length, randomness, seed)`**: easing "langkah acak" —
  titik-titik progres dari `draw()^randomness` yang dinormalisasi,
  jadi gerak tersendat-menyentak tapi monoton dan sampai 1 tepat
  waktu; dengan seed hasilnya reproducible. Ini senjata horor:
  kepala hantu menoleh patah-patah, lampu berkedip tak beraturan,
  pocong melompat dengan ritme salah — semua deterministik.
- `steps` dan `linear(multi-titik)` ada sebagai modul terpisah
  (tidak dibuka; dari exports/search). `linear(...)` multi-titik
  adalah fondasi `irregular` dan hasil `waapi.convertEase`.

### 4.6 WAAPI adapter

Dari `waapi.js` (dibaca penuh):

- `waapi.animate` menerjemahkan params yang sama ke Web Animations API
  native: satu `Animation` native per properti per target, `fill:'both'`,
  arah dari `alternate/reversed`, iterasi dari `loop`.
- Trik transform individual: properti `x/y/z/rotateX/…` didaftarkan
  sebagai CSS custom property bertipe (`CSS.registerProperty` dengan
  syntax `<angle>`, `<length-percentage>`, `<number>`) lalu
  `transform` disusun dari `var(--…)` — sehingga tiap sumbu bisa
  dianimasikan terpisah oleh compositor.
- **`convertEase` / `easingToLinear(fn, samples=100)`**: easing fungsi
  apa pun (termasuk spring) disampel jadi string CSS `linear(p0, p1, …)`.
  Ide yang bisa dicuri di luar WAAPI: bekukan kurva apa pun jadi
  tabel sampel untuk konsumen yang hanya paham linear-interpolasi
  (mis. ekspor keyframe ke format lain).
- `seek(time, muteCallbacks)` di WAAPI menunjukkan kerumitan
  menyembunyikan event `finish` native saat scrub ke batas —
  alasan lain render offline lebih enak di jalur JS murni.
- Untuk pipeline Three headless kita WAAPI **tidak relevan langsung**
  (butuh DOM/compositor browser); nilainya hanya konsep di atas dan
  untuk overlay HTML/label bila suatu saat dirender di browser.

### 4.7 Adapter Three.js + `registerAdapter` (sumber sekunder)

Folder `adapters/` tidak dibuka (429); berikut dari dokumentasi/
release notes via search, konsisten dengan impor
`resolveAdapterEntry` yang terlihat di `animation.js`:

- `import 'animejs/adapters/three'` mendaftarkan adapter secara
  side-effect (satu-satunya modul dengan `sideEffects` di package.json).
  Setelah itu `animate(mesh, { x: 100, rotateY: 360, opacity: .5,
  uTint: '#0080ff' })` langsung bekerja: nama datar dipetakan ke
  `position.x`, `rotation.y` (**derajat**, dikonversi ke radian),
  `material.opacity`, `material.uniforms.uTint.value`, dst.
- Target yang didukung: `Object3D` + subclass (Mesh, Group, Sprite,
  Points, light, camera, audio), `Material`, `Texture`, `Fog`,
  TSL `UniformNode`, `Color`/`Vector2-4` telanjang. Properti
  Vector dipecah per sumbu (`offsetX`), warna CSS diparse,
  `opacity: 0` menyembunyikan objek, perubahan `fov/near/far/…`
  otomatis `updateProjectionMatrix()`, material array ditangani,
  termasuk `InstancedMesh`/`BatchedMesh` (getInstances/commitChanges).
- `registerAdapter()` umum: `registerTargetAdapter(detector)` +
  `registerProperty(name, getter, setter)` untuk nama tetap, dan
  `registerPropertyResolver(fn)` untuk nama dinamis. Setter menerima
  angka untuk tween skalar; untuk warna/kompleks, kanal per frame ada
  di `tween._numbers`. Urutan resolusi: target adapter dulu
  (first match), lalu resolver, terakhir `target[name] = value`.
- Yang dicuri walau tidak memakai library-nya: **lapisan pemetaan
  nama datar → field bersarang + konversi satuan (derajat)** untuk
  rig kita sendiri (tulang chibi, label, kamera), dan deteksi target
  dengan flag (`isObject3D`) bukan `instanceof` supaya tahan salinan
  three ganda.

### 4.8 Teks: splitText & scrambleText (sumber sekunder)

Modul `text/` tidak dibuka; dari dokumentasi via search:

- `splitText(target, { lines, words, chars, accessible, … })`
  memecah DOM jadi span per baris/kata/huruf (dengan `wrap: 'clip'`
  untuk masker naik/turun), mengembalikan `{ lines, words, chars }`
  plus `revert()` dan `addEffect()`. Contoh resminya persis pola kita:
  kata naik bergantian arah per baris (`dataset.line % 2`), huruf
  menyusul dengan `stagger(10, { from: 'random' })` — pasang seed.
- `scrambleText()` adalah function-based value: teks teracak
  per karakter lalu terungkap. Untuk horor: judul/label yang
  "dirasuki" sebelum terbaca; untuk meme: label kuning muncul
  dengan scramble singkat.
- Catatan: keduanya DOM. Di pipeline kita teks dirender sendiri
  (canvas/Three), jadi yang dicuri adalah **model datanya**:
  pecah teks jadi unit {baris, kata, huruf} berindeks stabil,
  tiap unit target tween biasa, urutan dari stagger ber-seed.

### 4.9 Utilitas & determinisme

Dari `random.js` + `number.js` (dibaca penuh):

- `createSeededRandom(seed, min, max, decimals)`: PRNG mulberry32
  (`t += 0x6D2B79F5; imul…`), API sama dengan `random`, mendukung
  `{min, max, decimals, seed, perTarget}`. `random({seed, perTarget:true})`
  memberi generator per target — nilai acak tiap objek tapi
  reproducible. `shuffle`/`randomPick` menerima RNG suntikan.
  Aturan pipeline: **semua keacakan lewat RNG ber-seed yang dibuat
  sekali saat build**, jangan `Math.random` di jalur render.
- `damp(start, end, dt, factor)` frame-rate independent
  (`1 - exp(-factor·dt·0,1)`), tapi sifatnya iteratif/stateful —
  untuk seek murni, pakai bentuk tertutup dari titik awal atau
  spring analitik, bukan damp yang diumpan berurutan.
- Pembulatan waktu/nilai 7 desimal di banyak tempat untuk membunuh
  error floating point (`0,02 + 2×0,05 = 0,12`, bukan
  `0,12000000000000001`). Curi disiplin ini untuk perbandingan
  frame/hash determinisme.
- Nilai akhir tween di-precompute saat konstruksi (`tween._value`)
  supaya function-based value berikutnya bisa membaca nilai akhir
  tween sebelumnya (`prevTween`) — rantai keyframe tanpa render dulu.

## 5. Resep penerapan ke pipeline kita (tanpa instal apa pun dulu)

1. **Satu timeline induk per film**, `autoplay:false`,
   `defaults:{ease:'out(2)'}` (atau satuan detik bila engine dipakai),
   label per beat narator (`pembuka`, `jump1`, `ending`), track
   kamera/karakter/label menempel label ± offset relatif.
2. **Render = seek murni**: untuk frame n, `seek(n/fps, mute=true)`,
   lalu render. Uji determinisme: seek maju, mundur, dan acak harus
   menghasilkan hash frame identik; callback hanya untuk efek yang
   diturunkan ulang dari t.
3. **Layer gerak dengan blend**: dasar replace, tremble/napas/
   guncangan blend; matikan layer dengan `muted` untuk A/B.
4. **Stagger ber-seed di mana-mana**: kata narator, huruf label,
   lampu desa auto-grid 3D dari posisi dunia, jitter kecil ber-seed
   supaya tidak robotik tapi reproducible.
5. **Spring untuk pantulan yang harus selesai di beat**: label
   kuning, kepala chibi, telinga kucing; pakai `bounce+duration`
   perseptual, `stretch` bila beat berubah. Abaikan `onComplete`-nya.
6. **`irregular(seed)` untuk horor**: gerak hantu patah-patah,
   flicker, ritme lompat pocong yang "salah".
7. **Adapter nama datar** ala registerAdapter untuk rig sendiri:
   `animate(kepala, {rotateZ: …})` dalam derajat, uniform shader
   sebagai properti biasa.
8. Bila suatu hari library-nya benar-benar dipakai: itu instalasi
   paket pihak ketiga — **butuh persetujuan eksplisit pengguna**
   sesuai aturan kita, pin versi persis (major berubah cepat),
   dan impor subpath seperlunya saja. Catatan ini sendiri tidak
   menginstal apa pun.

## 6. Yang tidak relevan untuk kita

- `draggable`, `onScroll`/events, `layout` (FLIP), `scope`
  (manajemen konteks React dsb), `animatable` interaktif,
  SVG morph/draw/motion-path (kecuali ide motion-path untuk kamera),
  WAAPI untuk render Three, editor visual (lihat lisensi di bawah),
  sponsor/badge README, `examples/` dan playground.

## 7. Jebakan lisensi & versi

- **Library `animejs`: MIT bersih.** Boleh dipakai, dimodifikasi,
  didistribusikan, termasuk komersial; syaratnya menyertakan
  pemberitahuan copyright + lisensi pada salinan/bagian substansial.
  Jadi menyalin potongan kode sumber ke karya kita = sertakan atribusi MIT.
- **Editor visual BUKAN MIT.** README memamerkannya sebagai bagian
  Anime.js, tapi ia paket terpisah `@animatorkit/editor`
  (devDependency di repo ini) dengan lisensi proprietari sendiri:
  gratis dipakai termasuk proyek klien dan hasil animasi/kode milik
  kita, tapi tidak boleh dimodifikasi, didistribusikan ulang selain
  paket utuh, atau ditawarkan sebagai fitur produk berbayar
  (website builder/CMS/hosting). Ada pula bagian berbayar "Editor Kit"
  dan dependensi `tweaks` non-komersial menurut ulasan via search.
  **Jangan anggap editor ikut MIT; jangan distribusikan editornya.**
- Di dalam sumber ada adaptasi pihak ketiga yang disebut di komentar:
  solver spring dari WebKit/Apple (2016), cubic-bezier dari
  gre/bezier-easing (Gaëtan Renaudeau), easing dari Robert Penner,
  perceived-duration dari SwiftUI/Kevin Grajeda, shuffle dari
  bost.ocks. Semuanya di bawah payung MIT repo, tapi atribusi asal
  sebaiknya dipertahankan bila menyalin file-file itu.
- **Churn major cepat**: v3→v4 ganti total gaya panggil
  (`anime()`→`animate()`, `easing`→`ease`, nama ease tanpa prefix),
  v5 (Des 2026) membawa breaking lagi: `duration` read-only
  (pakai `stretch()`), `muted` jadi kata reserved, animasi baru
  membatalkan animasi seproperti yang *belum mulai*, semantik
  `.then()` berubah, `utils.get()` warna jadi `rgba()`, urutan
  stagger berubah di v5.1. Pin versi, baca release notes sebelum naik.
- State global: satu `engine`, `globals.defaults`, `timeUnit`,
  registry adapter, lookup komposisi per target. Dua film/proses
  dalam satu runtime bisa saling mengotori; untuk render batch,
  satu proses per film atau reset disiplin.
- Keacakan tanpa seed (`from:'random'`, jitter, irregular,
  function-based value yang membaca dunia luar) merusak
  determinisme seek — selalu seed + bekukan nilai saat build.
- Typo nama ease jatuh diam-diam ke linear; properti bernama
  `muted` tidak bisa dianimasikan lagi di v5.

## 8. Peringkat kegunaan untuk pipeline kita

**8/10.**

Alasan: ini perpustakaan animasi yang paling pas bentuknya dengan
cara kita bekerja — timeline berlabel yang bisa di-`seek` deterministik,
stagger grid 3D + auto-grid posisi dunia + seed/jitter, spring analitik
yang aman di-seek dan tahu kapan settle, komposisi blend untuk layer
gerak, `irregular` ber-seed untuk horor, dan adapter Three.js resmi
dengan nama datar + derajat. Konsepnya saja sudah 9/10 dan bisa dicuri
tanpa instal.

Tidak 10 karena: sebagian besar permukaan API-nya DOM/interaksi
(draggable, scroll, layout, WAAPI, splitText DOM) yang tidak terpakai
di render headless; engine global + churn breaking antar major
menuntut pin versi dan disiplin; editor visualnya proprietari
(bukan MIT) sehingga tidak bisa diperlakukan sebagai bagian bebas;
dan folder adapter/engine/timer/text belum terbaca dari sumber pada
sesi ini (rate-limit), jadi adopsi langsungnya masih perlu verifikasi
file-file itu + persetujuan instal dari pengguna.
