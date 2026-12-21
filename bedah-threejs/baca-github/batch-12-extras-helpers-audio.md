# Batch 12 — src/extras + src/helpers + src/audio (branch dev)

Tanggal baca: 2026-12-21. Metode: hanya `browser.open` halaman tree/blob GitHub
mrdoob/three.js branch `dev`. Tidak clone/instal/menjalankan script repo.
Perbandingan lokal: three 0.187.0 di
`~/workspace/motion_video/practice/exporter/node_modules/three/` (daftar file +
grep + hitung baris saja).

## Status pembacaan (jujur)

### Penuh (seluruh isi file terbaca)
- extras: `PMREMGenerator.js` (589 baris sumber), `core/CurvePath.js` (327),
  `core/Path.js` (329), `core/Shape.js` (165), `core/ShapePath.js` (356),
  `Earcut.js` (28, wrapper tipis ke `lib/earcut.js`).
- helpers (13/13): BoxHelper, CameraHelper, DirectionalLightHelper, GridHelper,
  PolarGridHelper, SkeletonHelper, SpotLightHelper, HemisphereLightHelper,
  PointLightHelper, PlaneHelper, ArrowHelper, AxesHelper, Box3Helper.
- audio (4/4 diminta): Audio (781), AudioListener (218), AudioAnalyser (98),
  PositionalAudio (254). Tree `src/audio` terbaca penuh: 5 file
  (Audio, AudioAnalyser, AudioContext, AudioListener, PositionalAudio) —
  sama persis dengan lokal.

### Terpotong
- `core/Curve.js`: terbaca sampai tengah `computeFrenetFrames()`
  (ekstraksi baris 0–568 dari 658); ekor file (sisa Frenet + copy/toJSON/
  fromJSON) kena 429 saat mau dilanjutkan. Inti API terbaca semua.
- Tree `src/extras` dan `src/helpers`: ekstraksi hanya menampilkan entri
  pertama (extras: `BackgroundBlurGenerator.js`; helpers:
  `DirectionalLightHelper.js`). Daftar file dev lengkap untuk dua folder ini
  TIDAK terkonfirmasi dari tree; yang terkonfirmasi adalah file-file yang
  berhasil dibuka satu per satu di bawah.
- Catatan path: Curve/CurvePath/Path/Shape/ShapePath TIDAK ada di
  `src/extras/` langsung (404) — mereka di `src/extras/core/`
  (tree core terbaca penuh: Curve, CurvePath, Interpolations, Path, Shape,
  ShapePath — sama dengan lokal). Extrude/Lathe/TubeGeometry di geometries,
  dilewati sesuai tugas.

### Kena 429 (rate-limit), tidak dibaca, tidak dipaksa ulang
- `extras/ShapeUtils.js`, `extras/ImageUtils.js`, `extras/DataUtils.js`
  (429 pada percobaan pertama; lokal: 114/137/217 baris).
- `extras/BackgroundBlurGenerator.js` dan `extras/CubeMapGenerator.js`
  (429 pada percobaan pertama) — dua file ini BARU di dev, tidak ada di
  lokal 0.187.0; isinya belum terbaca, hanya keberadaannya + perannya
  sebagai dependensi PMREMGenerator yang terkonfirmasi.
- `SceneUtils.js`: tidak ada di `src/extras` lokal (itu util examples/jsm);
  di dev belum terkonfirmasi karena tree extras terpotong + 429.

## Beda dev vs lokal 0.187.0 (yang terlihat)

1. **PMREMGenerator direfaktor besar**: dev 589 baris vs lokal 770. Algoritme
   sama (konstanta identik: MIN_SIZE 256, LOD_MIN 3, BLUR_SAMPLES 20,
   GGX_SAMPLES 256, INTEGRATION_SIZE 16/LEVELS 3; GGX VNDF Heitz 2018 untuk
   mip tajam, integrasi mip kecil untuk mip kasar, blur spiral golden-angle),
   tapi infrastruktur cubemap dipindah ke modul bersama baru
   `CubeMapGenerator.js` (`createCubeRenderTarget`, `createCubeMaterial`),
   dan ada `BackgroundBlurGenerator.js` baru. API publik sama:
   `fromScene(scene, sigma, near, far, {size=256, position})`,
   `fromEquirectangular`, `fromCubemap`, `compileCubemapShader()`,
   `compileEquirectangularShader()`, `dispose()`, statik
   `lodToRoughness(lod, maxLod) = 1 - sqrt(1 - lod/maxLod)`.
2. Sisanya nyaris identik: jumlah baris dev = lokal persis untuk Curve (521),
   Path (329), Shape (165), ShapePath (356), Earcut (28), dan hampir semua
   helper (Box 151, Camera 347, Directional 152, Grid 84, Polar 128,
   Skeleton 196, Spot 156, Hemisphere 134, Point 115, Plane 98, Arrow 173,
   Axes 98, Box3 85) serta AudioListener (218). Selisih kecil: CurvePath
   327 vs 309, Audio 781 vs 778, AudioAnalyser 98 vs 97, PositionalAudio
   254 vs 253 — dari yang terbaca isinya setara (kemungkinan tambahan
   dokumentasi); tidak ditemukan API baru di file-file itu.
3. `CameraHelper.update()` menangani `camera.reversedDepth` dan
   `coordinateSystem` WebGL (-1..1) vs WebGPU (0..1), melempar error untuk
   sistem lain — ini juga sudah ada di lokal 0.187.0 (terverifikasi grep).
4. `ShapePath.toShapes()` versi modern: point-in-polygon even-odd,
   interior point gaya paper.js, fill-rule SVG `nonzero`/`evenodd` dari
   `userData.style.fillRule`, klasifikasi outer/hole dari winding + nesting
   (solid di dalam hole jadi shape baru). Juga sudah di lokal.

## Temuan terpenting buat animasi/film

### PMREM / IBL
- `fromScene` menerima `options.size` (dibulatkan ke bawah pangkat-2,
  minimum 256 — input kecil di-upsample supaya mip cukup) dan
  `options.position` (posisi CubeCamera internal). Untuk set horor:
  generate PMREM sekali dari scene/set, pakai sebagai `scene.environment`,
  jangan generate per frame (di CPU software-render ini mahal).
- Hasil PMREM milik pemanggil: `generator.dispose()` TIDAK membuang target
  hasil; target harus di-dispose sendiri. `fromEquirectangular/fromCubemap`
  bisa menerima renderTarget lama untuk dipakai ulang (ukuran harus sama).
- `compileCubemapShader()/compileEquirectangularShader()` bisa dipanggil
  selagi tekstur di-fetch untuk menyembunyikan biaya kompilasi.
- Sigma blur `fromScene` di-clamp ke PI, dibagi dua pass; background null
  diganti clear color renderer, dan state autoClear dipulihkan sesudahnya.

### Kurva untuk jalur kamera / gerak
- `Curve.getPointAt(u)` = posisi berjarak-sama (arc-length), ini yang bikin
  kecepatan kamera konstan; `getPoint(t)` mentah bikin kecepatan naik-turun
  mengikuti kerapatan titik kontrol. Pasangkan dengan easing di u untuk
  dolly sinematik yang terkendali.
- `arcLengthDivisions` default 200 — naikkan untuk kurva besar/panjang demi
  presisi `getPointAt/getSpacedPoints`; cache panjang harus diinvalidasi
  manual: ubah titik kontrol → `updateArcLengths()` (dan pada CurvePath
  kompositnya juga), kalau tidak kamera "melompat" diam-diam.
- `getTangentAt(u)` untuk lookAt searah jalur; `computeFrenetFrames()` untuk
  Tube/Extrude (rel/kabel/ular) dengan normal yang berputar perlahan
  (parallel transport), opsi `closed`.
- `CurvePath.getPoint(t)` sudah berbasis panjang total antar-subkurva
  (beda dari Curve biasa) dan `closePath()` menyambung ujung dengan
  LineCurve/LineCurve3. `getPoints(divisions)` memberi resolusi adaptif:
  ellipse 2×, garis 1, spline ×jumlah titik, duplikat berurutan dibuang.
- `Path` = API mirip Canvas2D (moveTo/lineTo/quadraticCurveTo/
  bezierCurveTo/splineThru/arc/absarc/ellipse/absellipse; absellipse
  menyambung otomatis dengan garis bila titik awalnya beda). `Shape` =
  Path + `holes` (winding hole harus berlawanan arah) untuk
  ShapeGeometry/ExtrudeGeometry — mis. siluet jendela/pintu/daun.
  Triangulasi akhirnya Earcut (wrapper 1 baris ke lib).

### Helper debug (semua `toneMapped:false`, warna tidak ikut filmic)
- Pola umum: helper cahaya/kamera TIDAK update sendiri — wajib
  `helper.update()` sesudah light/camera/target berubah. Pengecualian yang
  update otomatis di `updateMatrixWorld`: SkeletonHelper (depthTest/Write
  false, selalu terlihat menembus mesh — bagus cek rig karakter),
  PlaneHelper, Box3Helper.
- CameraHelper: frustum oranye, cone merah, up biru, target putih, cross
  abu; `setColors()` bisa diganti. Berguna verifikasi framing shot kedua
  (kamera pengamat) tanpa menebak.
- SpotLightHelper: kerucut 32 segmen; `light.distance=0` → panjang kerucut
  1000 (bisa menutupi layar saat debug, set distance eksplisit).
  DirectionalLightHelper: bidang + garis ke target, warna ikut light.
  Point/Hemisphere: wireframe sphere/octahedron dua warna (sky/ground).
- BoxHelper: AABB dunia via `Box3.setFromObject` (termasuk anak), panggil
  `update()` sesudah objek bergerak; tidak jalan untuk Sprite.
  GridHelper/PolarGridHelper/AxesHelper/ArrowHelper: referensi lantai,
  sumbu RGB=XYZ, dan arah (mis. arah hadap hantu / normal lantai) —
  ArrowHelper geometry-nya di-share statik antar-instance, hati-hati
  dispose satu bisa membuang geometry bersama.
- Semua helper punya `dispose()` yang membuang geometry+material sendiri
  (dan memanggil super.dispose()).

### Audio posisional
- Arsitektur: satu `AudioListener` ditempel ke kamera (transform kamera =
  transform pendengar), gain master + filter opsional di listener
  (`setMasterVolume` di-ramp 0.01s anti-klik). `Audio` = global/non-posisi
  (narator/musik), `PositionalAudio` = sumber 3D (langkah, bisikan, kentongan
  dari arah tertentu).
- PositionalAudio: PannerNode HRTF; `setRefDistance` (jarak mulai redup),
  `setRolloffFactor`, `setDistanceModel` linear/inverse/exponential,
  `setMaxDistance` (hanya linear), `setDirectionalCone(inner, outer,
  outerGain)` menghadap +Z lokal objek. Posisi/orientasi di-ramp dengan
  `listener.timeDelta` (dari Timer internal) supaya tidak zipper-noise;
  update dilewati bila tidak sedang main.
- Audio: sumber buffer/node/media-element/media-stream; hanya buffer yang
  punya playback control (play/pause/stop, loop + loopStart/loopEnd,
  offset/duration, detune cents, playbackRate — semua di-ramp
  setTargetAtTime). Rantai `filters[]` (mis. BiquadFilter lowpass buat suara
  dari balik dinding). `copy/clone` hanya untuk sourceType buffer.
- AudioAnalyser: FFT (default 2048), `getFrequencyData()` 0–255,
  `getAverageFrequency()` — untuk visual reaktif (lampu berkedip ikut suara).
- Peringatan produksi: semua ini WebAudio realtime; untuk ekspor film
  frame-by-frame yang deterministik, audio posisional/analyser tidak bisa
  di-render offline begitu saja — bake/mix di tahap audio terpisah, atau
  hitung gain/pan manual per frame dari jarak kamera–sumber.

## Yang masih bolong (untuk batch lanjutan bila perlu)
ShapeUtils, ImageUtils, DataUtils, BackgroundBlurGenerator, CubeMapGenerator,
ekor Curve.js, daftar file lengkap tree extras/helpers, konfirmasi
SceneUtils di dev. Semuanya terhalang 429/ekstraksi terpotong, bukan
dilewati diam-diam.
