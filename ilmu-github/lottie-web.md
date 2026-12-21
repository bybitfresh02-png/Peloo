# Ilmu GitHub: airbnb/lottie-web

Dibaca 2026-12-21 langsung dari halaman GitHub (browser.open/browser.search saja).
Tidak diinstal, tidak di-clone, tidak ada script repo yang dijalankan. WASM tidak dipakai.

## Identitas repo

- Repo: `airbnb/lottie-web` — "Render After Effects animations natively on Web, Android and iOS, and React Native."
- Bintang: **33.241** (saat halaman di-crawl 2026-12-21), fork 3.060, watcher 432.
- Lisensi: **MIT License** (halaman repo + `package.json` `"license": "MIT"`).
- Bahasa utama: JavaScript.
- Branch default: `master`. Commit yang terbaca: `bede03d25d232826e0c9dca1733d542d8a7754fb`, 2.436 commit, dibuat 2015-02-20, tidak diarsipkan.
- Versi paket (`package.json`): `lottie-web` **5.13.0**, `main: ./build/player/lottie.js`, `types: ./index.d.ts`, `sideEffects: false`.
- **Tidak ada runtime dependency** di `package.json`; semua devDependency: Babel 7, Rollup 2, ESLint 7 (airbnb-base), Puppeteer 20, pixelmatch + pngjs (tes visual), cheerio, express, terser/uglify. Build: `eslint ./player/js/** && rollup -c && node tasks/build_worker`.
- Inti idenya: animasi After Effects diekspor plugin **Bodymovin** jadi JSON, lalu player JS mem-parse JSON itu dan me-render natively (SVG / Canvas / HTML), bukan video/GIF.

## Struktur folder

Root:

```
.github/  build/  demo/  docs/json/  gifs/  player/  projects/  tasks/  test/
.babelrc.json  .eslintrc.json  .gitignore  .npmignore
CHANGELOG.md  History.md  LICENSE.md  README.md  bower.json
index.d.ts  package.json  rollup.config.js
```

`player/js/` (listing terbaca; catatan kejujuran di bawah soal sumber listing ini):

```
3rd_party/  animation/  effects/  elements/  modules/  renderers/  utils/
EffectsManager.js  main.js  mask.js  module.js  worker_wrapper.js
```

`player/js/animation/`:

```
AnimationItem.js
AnimationItemWorkerOverride.js
AnimationManager.js
AnimationManagerWorkerOverride.js
```

`player/js/renderers/`:

```
BaseRenderer.js
CanvasRenderer.js        CanvasRendererBase.js        CanvasRendererWorkerOverride.js
HybridRenderer.js        HybridRendererBase.js        (Hybrid = renderer 'html')
SVGRenderer.js           SVGRendererBase.js
renderersManager.js
```

Pola arsitekturnya yang penting: **data animasi dipisah total dari renderer**. Satu JSON yang sama bisa digambar SVG, Canvas, atau HTML karena di tengah ada lapisan elemen bersama: `BaseElement` -> `SVGBaseElement` / `CVBaseElement` / `HBaseElement`, lalu elemen spesifik (Shape, Text, Image, Comp/precomp). Renderer cuma bertugas: bikin elemen dari data, pasang properti (posisi/skala/opacity), terapkan transform+efek, gambar frame.

Komponen inti lain:

- `AnimationItem` — satu instance animasi: data, state playback, timeline/frame, event, renderer.
- `dataManager` (`utils/DataManager.js`) — load + normalisasi JSON, dukung Web Worker, urus segmented animation.
- `ImagePreloader` — load/cache gambar aset.
- `AudioController` (`utils/audio/`) — audio dipisah dari visual.
- Expression system — `ExpressionManager` + property interface: ekspresi After Effects dikompilasi/dijalankan sebagai JS.
- Varian build: `build/player/lottie.js` (penuh: 3 renderer + expressions) dan `lottie_light.js` (SVG saja, tanpa expressions). Pelajaran: fitur mahal (expression engine) dibuat opsional per-build, bukan dipaksa ke semua pemakai.

## API inti (dari README penuh)

Muat animasi:

```js
const anim = lottie.loadAnimation({
  container: element,        // elemen DOM penampung
  renderer: 'svg',           // 'svg' | 'canvas' | 'html'
  loop: true,                // true | false | angka
  autoplay: true,
  path: 'data.json',         // ATAU animationData: {...} (saling eksklusif)
  name: 'nama',              // buat target kontrol global
  rendererSettings: { /* context canvas 2d, preserveAspectRatio,
                         clearCanvas, progressiveLoad, hideOnTransparent,
                         className, id, title, description */ }
});
```

Kontrol per-instance: `play()`, `stop()`, `pause()`, `setSpeed(speed)` (1 = normal),
`goToAndStop(value, isFrame)`, `goToAndPlay(value, isFrame)`,
`setDirection(1|-1)`, `playSegments(segments, forceFlag)`,
`setSubframe(useSubFrames)`, `destroy()`, `getDuration(inFrames)`,
`updateDocumentData` (ganti isi layer teks saat runtime).

Kontrol global (semua instance / per nama): `lottie.play/stop/goToAndStop/setSpeed/setDirection/destroy(name?)`,
`searchAnimations()` (cari elemen class `lottie`/`bodymovin`),
`registerAnimation()` (elemen ber-atribut `data-animation-path`),
`getRegisteredAnimations()`, `setQuality('high'|'medium'|'low'|angka>1)`,
`setLocationHref()` (perbaikan mask Safari), `freeze()/unfreeze()`, `inBrowser()`, `resize()`.

Event: `complete`, `loopComplete`, `enterFrame`, `drawnFrame`, `segmentStart`,
`config_ready`, `data_ready`, `data_failed`, `loaded_images`, `DOMLoaded`, `destroy`
(juga callback lama `onComplete/onLoopComplete/onEnterFrame/onSegmentStart`).

Jebakan yang diakui README sendiri: kalau animasi punya **repeater** dan `loadAnimation`
dipanggil berkali-kali dengan objek `animationData` yang sama, objeknya **harus di-deep-clone
dulu** — player memutasi data yang dikasih. Ini pelajaran umum: parser yang menormalisasi
data in-place merusak pemakaian ulang; clone di batas masuk.

## Format JSON animasi (yang paling bisa dicuri)

Satu dokumen JSON, root = objek Animation. Kunci sengaja pendek (1-2 huruf) biar file kecil:

```json
{
  "v": "5.13.0",        // versi Bodymovin pengekspor
  "fr": 30,             // frame rate (fps)
  "ip": 0,              // in point (frame mulai)
  "op": 90,             // out point (frame berhenti/loop); durasi = (op-ip)/fr detik
  "w": 540, "h": 960,   // ukuran komposisi = sistem koordinat, bukan piksel final
  "nm": "nama",
  "ddd": 0,             // ada layer 3D atau tidak
  "assets": [],         // gambar + precomp yang dirujuk layer (punya id + nm)
  "layers": [ /* layer pertama = paling atas (urutan After Effects) */ ],
  "markers": []         // penanda bernama di timeline (segmen bernama)
}
```

Layer: `ty` menentukan jenis — `0` precomp, `1` solid, `2` image, `3` null, `4` shape, `5` text
(+ camera/light di spek). Tiap layer punya `ip`/`op` sendiri (kelihatan hanya saat
`ip <= frame < op`), `st` (start time), `parent` (transform anak menempel ke parent,
jangan sampai siklus), dan blok transform `ks`:

- `ks.o` opacity (0-100), `ks.r` rotasi, `ks.p` posisi, `ks.a` anchor point, `ks.s` skala.
- Shape layer (`ty:4`) punya `shapes[]`: grup `gr`, path bezier, fill `fl`, stroke `st`,
  transform grup `tr`, repeater, trim path, dst. Warna = float RGB(A) 0..1.
- Path bezier: `{ c: closed, v: [vertex...], i: [tangent masuk relatif...], o: [tangent keluar relatif...] }`.

### Properti animatable: pola `{a, k}`

Ini jantung formatnya. **Setiap** properti yang bisa dianimasikan bentuknya sama:

```json
{ "a": 0, "k": [100, 200, 0] }                       // statis: k = nilai langsung
{ "a": 1, "k": [ /* array keyframe */ ], "x": "..." } // animasi; x = expression (opsional)
```

Keyframe:

```json
{ "t": 0,  "s": [0],   "o": {"x":[0.42], "y":[0]} }    // t=frame, s=nilai (selalu array)
{ "t": 30, "s": [100], "i": {"x":[0.58], "y":[1]} }    // i/o = handle easing bezier
{ "t": 45, "s": [100], "h": 1 }                          // h=1: hold (step, tanpa interpolasi)
```

- Easing adalah **cubic-bezier (0,0)->(1,1)** yang dibelah ke dua keyframe: handle keluar
  keyframe awal `o:{x:[x1],y:[y1]}` + handle masuk keyframe tujuan `i:{x:[x2],y:[y2]}`.
  Sumbu x = waktu (0..1), sumbu y = faktor nilai; y boleh keluar 0..1 untuk overshoot/anticipation.
- Multi-dimensi: `x`/`y` berupa array per dimensi, jadi tiap sumbu bisa easing sendiri.
- Keyframe terurut naik menurut `t`; keyframe terakhir tidak butuh handle keluar.
- Posisi bisa punya tangent spasial (`ti`/`to`) untuk lintasan melengkung, bukan cuma easing waktu.
- Interpolasi di player dikerjakan modul bezier (`utils/bez.js`) + PropertyFactory/KeyframeEffect:
  cari segmen keyframe aktif untuk frame sekarang, selesaikan bezier waktu->faktor, lerp nilai.

### Mask & matte

- Layer mask: shape mask menempel langsung di layer (mode add/subtract/intersect/invert;
  README: mask + inverted mask didukung, mode lain "huge performance hit").
- Track matte: layer ber-`td` jadi matte untuk layer berikutnya yang ber-`tt`:
  `tt=1` alpha, `2` inverted alpha, `3` luma, `4` inverted luma.
- Implementasi beda per renderer (SVG pakai elemen `<mask>`, Canvas pakai buffer compositing
  tambahan) — perilaku mask/matte memang titik paling rapuh antar-renderer.

### Expressions

Properti bisa membawa `x`: string ekspresi gaya After Effects yang dikompilasi dan dijalankan
player (property linking, hitungan math, berbasis waktu, kondisional). README mengarahkan ke
wiki untuk batas dukungannya. Ini fitur paling berbahaya buat pipeline deterministik:
ekspresi = kode arbitrer di dalam data (di build penuh dievaluasi sebagai JS), hasil bisa
tergantung state/waktu, dan build `lottie_light` membuangnya sama sekali.

### Dukungan fitur AE (README)

Didukung: precomp, shape, solid, image, null, text, mask + inverted mask, time remapping,
rectangle/ellipse/star, expressions (sebagian). Tidak didukung: image sequence, video, audio
(sebagai isi komposisi), negative layer stretching. Rekomendasi performa: jangan pakai shape
raksasa cuma buat mask bagian kecil; terlalu banyak node = lambat; gzip JSON + player.

## Konsep yang bisa dicuri untuk pipeline kita

Konteks: Three.js headless CPU, render deterministik frame-by-frame, motion typography,
horor chibi vertikal, meme kucing label kuning.

1. **Jam frame, bukan jam dinding.** Timeline dinyatakan dalam frame (`fr`, `ip`, `op`),
   dan `goToAndStop(frame, true)` + `setSubframe(false)` (hormati fps asli, jangan
   interpolasi antar-requestAnimationFrame) adalah persis pola render deterministik kita:
   untuk frame N, set waktu = N, gambar sekali, tangkap. Subframe/sub-frame interpolation
   harus jadi pilihan eksplisit yang default-nya mati saat ekspor video.
2. **Satu pola properti untuk semua hal: `{a, k}`.** Statis dan animasi bentuknya sama,
   jadi kode evaluasi cukup satu jalur. Terapkan ke rig kita: posisi/rotasi/skala/opacity/
   warna/label semuanya "properti" dengan keyframe `{t, s, i, o, h}`. Ini fondasi
   timeline JSON sendiri untuk shot chibi/meme tanpa menulis ulang easing di tiap scene.
3. **Easing bezier dibelah dua keyframe** (`o` di awal, `i` di tujuan, y boleh overshoot).
   Lebih ekspresif daripada daftar nama easing, dan tetap data murni. Hold keyframe `h:1`
   = ganti label/pose secara step — cocok untuk label kuning meme dan teks kata-per-kata.
4. **Segment + marker bernama.** `playSegments([[a,b],[c,d]], forceFlag)` dan markers
   mengubah satu timeline panjang jadi daftar shot bernama yang bisa dimainkan antre
   (forceFlag=false: tunggu segmen sekarang selesai) atau dilompat paksa. Persis kebutuhan
   cerita multi-shot: satu file, segmen per shot, antrean deterministik.
5. **Layer `ip/op` + parent + precomp/assets.** Visibilitas per layer dari rentang frame,
   transform menempel ke parent (null layer = rig pengendali), precomp = komposisi bersarang
   yang dipakai ulang lewat `assets`. Untuk kita: karakter kucing/chibi sebagai "precomp"
   (satu definisi, banyak instance), label menempel ke parent karakter, shot = layer
   yang `ip/op`-nya bergantian.
6. **Data dipisah dari renderer.** JSON yang sama digambar SVG/Canvas/HTML lewat lapisan
   elemen bersama. Versi kita: deskripsi scene/timeline JSON yang sama bisa di-render
   Three.js untuk video dan canvas 2D untuk preview cepat/grid frame, tanpa duplikasi logika gerak.
7. **Teks sebagai data yang bisa diganti runtime** (`updateDocumentData`, layer `ty:5`).
   Motion typography dan label dialog cukup ganti string + keyframe, bukan bikin ulang scene.
8. **Kualitas & beban sebagai knob**: `setQuality`, `progressiveLoad` (bangun elemen saat
   dibutuhkan), `hideOnTransparent` (sembunyikan opacity 0). Di CPU headless: lewati
   objek opacity 0 / di luar `ip-op` sebelum render, dan turunkan kualitas preview.
9. **Clone data di pintu masuk** (jebakan repeater di atas) dan normalisasi sekali di
   DataManager — jangan mutasi definisi scene asli saat menyiapkan frame.
10. **Snapshot frame sebagai poster/preview** (README "Preview": ambil snapshot SVG frame
    mana pun). Sejalan dengan grid frame bukti progres kita.

Yang jangan dicuri: expressions sebagai kode di dalam data (bunuh determinisme + keamanan),
renderer HTML/DOM, dan ketergantungan authoring ke After Effects/Bodymovin — kita menulis
JSON-nya sendiri atau meniru polanya, bukan memakai plugin AE.

## Jebakan lisensi & hal lain

- Kode player MIT: boleh dipakai/dimodifikasi/dijual, wajib menyertakan copyright + teks
  lisensi, tanpa garansi. Itu lisensi **kode repo ini saja**.
- MIT tidak memberi hak atas: aset animasi JSON buatan orang (mis. dari LottieFiles),
  font/gambar di dalam aset, After Effects/Bodymovin sebagai produk Adobe, maupun merek
  Airbnb/Lottie. Aset tetap lisensi pemiliknya masing-masing.
- Jangan tertukar dengan fork pihak ketiga yang lisensinya beda (hasil pencarian menemukan
  fork TypeScript berlisensi GPL-2.0-or-later) — yang MIT adalah repo airbnb ini.
- Formatnya sendiri kini distandardisasi komunitas (Lottie spec, JSON Schema) terpisah dari
  repo player ini; meniru format `{a,k}`/keyframe tidak butuh izin siapa pun, tapi file
  hasil ekspor orang tetap karya mereka.
- Risiko teknis, bukan lisensi: build penuh mengevaluasi expressions; jangan pernah
  menjalankan JSON Lottie dari sumber tak tepercaya di pipeline kita. Pakai pola light
  (tanpa expressions) atau bake jadi keyframe.

## Tidak relevan untuk kita

Instalasi plugin AE (aescripts/Adobe Exchange/ZXP/Homebrew, registry/plist), bower,
atribut DOM `data-animation-path`, perbaikan mask Safari (`setLocationHref`),
demo/CodePen, dukungan iOS/Android/React Native/Windows (repo saudara), audio controller
(kita urus narator sendiri), Web Worker player (render kita sudah proses sendiri).

## Cakupan baca (jujur)

Terbaca penuh dari GitHub: halaman repo (metadata, root, README 683 baris tampilan sampai
habis), `package.json` utuh, dan awal `player/js/animation/AnimationItem.js`
(konstruktor, `setParams`, `setupAnimation`, `setData`, awal `includeLayers`;
file ~809 baris, sisanya hanya diketahui posisi `goToAndStop` dll. lewat find, tidak dibaca baris demi baris).
Listing `player/js/`, `animation/`, `renderers/` terbaca, tetapi listing `player/js/` itu
dari cermin googlesource (branch lain), bukan halaman GitHub master — bisa beda tipis dari master.
Arsitektur elemen/expressions/mask-matte dan detail format keyframe dilengkapi dari ringkasan
DeepWiki repo ini + dokumentasi spek Lottie hasil pencarian, **bukan** dari membaca tiap file
`elements/`, `utils/`, `renderers/*.js`, `mask.js`, `EffectsManager.js` satu per satu:
percobaan membuka listing `elements/` dan `utils/` kena rate-limit 429 dari layanan browser
dan dihentikan sesuai aturan, jadi isi kedua folder itu tidak terverifikasi langsung.
`index.d.ts`, `rollup.config.js`, `docs/json/`, `test/`, CHANGELOG tidak dibuka.

## Peringkat kegunaan: 8/10

Alasan: ini referensi terbaik yang tersedia untuk tiga hal yang langsung kepakai —
format keyframe JSON `{a,k}` + easing bezier belah-dua + hold, jam frame deterministik
(`goToAndStop` + subframe mati) yang cocok persis dengan render frame-by-frame kita, dan
segment/marker/precomp untuk menyusun shot. Lisensi MIT bersih dan tanpa runtime dependency.
Bukan 10 karena: murni 2D vektor (tidak mengajari apa-apa soal 3D/Three.js), renderer-nya
DOM/SVG/Canvas bukan WebGL, expressions berbahaya untuk determinisme, dan kodenya legacy
besar yang tidak perlu diadopsi — yang dicuri polanya, bukan player-nya.
