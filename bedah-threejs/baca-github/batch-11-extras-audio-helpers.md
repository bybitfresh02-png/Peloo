# Batch GitHub 11 — src/extras, src/audio, src/helpers, sisa src/scenes, sisa src/cameras

Tanggal: 2026-12-21. Metode: blob GitHub branch `dev` satu per satu,
tanpa clone/instal/jalankan script repo.

**Rate-limit:** kena 429 saat membuka `src/audio/Audio.js`. Sesuai
aturan, SEMUA permintaan GitHub dihentikan untuk sisa batch ini —
tidak retry, tidak jalur alternatif. File yang belum terbaca masuk
antrean verifikasi dev. Ringkasan file belum terbaca di bawah berasal
dari katalog lokal (`~/workspace/threejs-bedah/katalog-per-folder.md`,
versi lokal 0.187.0) dan berlabel **"dari lokal, belum terverifikasi
dev"** — bukan klaim isi dev.

## src/scenes — TUNTAS (listing GitHub: 3 file)

| File | Status dev | Baris dev | Baris lokal |
|---|---|---|---|
| Fog.js | penuh | 99 | 99 |
| FogExp2.js | penuh | 86 | 87 |
| Scene.js | penuh (batch 1) | 170 | 166 |

- `Fog(color, near=1, far=1000)`: kabut linear berdasarkan kedalaman
  arah pandang kamera; properti `isFog`, `name`, `color`, `near`,
  `far`, `clone()`, `toJSON()`. Buat horor: `near` kecil + `far`
  pendek = lorong/desa tertutup kabut, objek muncul mendadak saat
  kamera mendekat (jump scare jarak). Warna fog samakan
  `scene.background` supaya horizon menyatu.
- `FogExp2(color, density=0.00025)`: kabut eksponensial kuadrat —
  jernih dekat kamera, menebal jauh lebih cepat. Lebih natural buat
  hutan/desa malam; density ~0.02–0.05 untuk skala ruangan kecil
  (default 0.00025 untuk skala ratusan unit, hampir tak terlihat di
  set kecil — jebakan umum).
- Beda dev vs lokal: praktis nol (FogExp2 −1 baris).

## src/cameras — TUNTAS (listing GitHub: 6 file)

| File | Status dev | Baris dev | Baris lokal |
|---|---|---|---|
| Camera.js | penuh (batch 1) | 162 | 161 |
| PerspectiveCamera.js | penuh (2 halaman) | 407 | 408 |
| OrthographicCamera.js | penuh | 245 | 246 |
| ArrayCamera.js | penuh | 66 | 67 |
| CubeCamera.js | penuh | 259 | 260 |
| StereoCamera.js | penuh | 149 | 150 |

- `PerspectiveCamera(fov=50, aspect=1, near=0.1, far=2000)`:
  `setFocalLength/getFocalLength` (filmGauge 35mm — bahasa lensa
  sinematik: 24mm lebar menyeramkan, 85mm kompresi),
  `getEffectiveFOV` (perhitungkan zoom), **`getViewBounds(distance,
  min, max)` + `getViewSize(distance, target)`** — hitung lebar/tinggi
  area terlihat pada jarak tertentu; berguna memastikan karakter
  chibi/vertikal pas frame tanpa trial-error. `setViewOffset` untuk
  multi-window, `filmOffset` skew off-center (efek gelisah halus).
  `updateProjectionMatrix` wajib setelah ubah fov/aspect/near/far —
  animasi zoom/fov (dolly-zoom vertigo buat horor) harus panggil ini
  tiap frame. near tidak boleh 0.
- `OrthographicCamera(left,right,top,bottom,near=0.1,far=2000)`:
  ukuran objek konstan tak peduli jarak; near boleh 0/negatif.
  Buat film: gaya diorama/chibi datar, UI overlay, shadow camera
  directional. `zoom` + `setViewOffset` sama seperti perspektif.
- `ArrayCamera(array)`: sub-kamera PerspectiveCamera masing-masing
  dengan `viewport`; `isMultiViewCamera`, `perCameraFrustumCulled`
  (hanya nyalakan bila frustum sub-kamera nyaris tak tumpang tindih).
  Buat VR/split-screen; untuk film offline jarang, kecuali render
  beberapa sudut sekaligus dalam satu pass.
- `CubeCamera(near, far, renderTarget)`: 6 PerspectiveCamera fov −90
  render lingkungan ke cube render target = envMap refleksi realtime
  (cermin, genangan, mata basah, pisau). Dev: `updateCoordinateSystem`
  WebGL vs WebGPU (orientasi wajah beda), `activeMipmapLevel`,
  tangani reversed depth buffer, `needsPMREMUpdate` sesudah update.
  Biaya 6× render scene — untuk film CPU, update sekali saat set
  diam, jangan tiap frame.
- `StereoCamera`: bukan Object3D; `cameraL/cameraR` layer 1/2,
  `eyeSep=0.064`, `update(camera)` off-axis. Buat anaglyph/VR;
  relevansi film biasa rendah.
- Beda dev vs lokal: −1 baris hampir semua file (rapi dokumentasi),
  tidak ada API baru terlihat selain yang sudah ada di lokal.

## src/audio — SEBAGIAN (listing GitHub: 5 file; 2 penuh, 3 antre 429)

| File | Status dev | Baris dev | Baris lokal |
|---|---|---|---|
| AudioListener.js | penuh | 218 | 219 |
| PositionalAudio.js | penuh | 254 | 254 |
| Audio.js | GAGAL 429 — antre | - | 779 |
| AudioAnalyser.js | belum dibuka (stop 429) — antre | - | 98 |
| AudioContext.js | belum dibuka (stop 429) — antre | - | 41 |

- `AudioListener` (Object3D, tempel ke kamera): satu listener global;
  `context`, `gain` master, `setFilter/getFilter/removeFilter`
  (sisip BiquadFilter = suara teredam di bawah air/dalam ruangan),
  `get/setMasterVolume` (setTargetAtTime halus), `updateMatrixWorld`
  menulis posisi+forward+up ke WebAudio listener pakai
  linearRampToValueAtTime sepanjang `timeDelta` dari Timer internal —
  gerakan kamera mulus, tidak zipper noise.
- `PositionalAudio(listener)` extends Audio: PannerNode
  `panningModel='HRTF'` (binaural — bisikan hantu kiri/kanan terasa
  nyata di headphone), `setRefDistance` (jarak mulai redam),
  `setRolloffFactor`, `setDistanceModel('linear'|'inverse'|
  'exponential')`, `setMaxDistance` (khusus linear),
  `setDirectionalCone(inner, outer, outerGain)` — kerucut arah +Z
  lokal: suara hanya terdengar saat sumber menghadap pendengar
  (mis. kentongan/mulut hantu). `updateMatrixWorld` ramp posisi+
  orientasi; skip bila tidak playing. Tempel ke mesh sumber suara.
- Dari lokal, belum terverifikasi dev: `Audio.js` (779 baris) kelas
  dasar non-posisional — setBuffer/setMediaElementSource/
  setMediaStreamSource/setNodeSource, play/pause/stop, loop,
  playbackRate, detune, filter per-sumber, onEnded, hasPlaybackControl;
  `AudioAnalyser` FFT (getFrequencyData/getAverageFrequency — visual
  reaktif suara/jumpscare sync); `AudioContext` singleton getContext/
  setContext. Catatan produksi film offline: WebAudio realtime tidak
  ikut ter-render ke MP4; pola ini untuk versi interaktif/web, untuk
  film tetap mix di ffmpeg — tapi parameter refDistance/rolloff/cone
  bisa ditiru sebagai kurva volume/pan deterministik per frame.

## src/extras — BELUM TERBACA DEEP (stop 429 sebelum mulai)

Listing tree GitHub sempat render sebagian: terlihat file
**`BackgroundBlurGenerator.js`** di `src/extras/` — file ini TIDAK ada
di katalog lokal 0.187.0, jadi kemungkinan tambahan baru di dev
(blur latar/environment). Isinya belum terbaca; antre verifikasi.
Sisa listing tidak ter-render penuh, jadi daftar di bawah **dari
lokal, belum terverifikasi dev**:

- `src/extras/` (7 file lokal): Controls (113, basis OrbitControls
  dsb), DataUtils (218, half-float toHalfFloat/fromHalfFloat),
  Earcut (29, wrapper triangulasi), ImageUtils (138, sRGBToLinear/
  canvas resize/data URL), PMREMGenerator (771, environment PBR dari
  equirect/cube/scene — kunci material standar terlihat mahal),
  ShapeUtils (115, area/isClockWise/triangulateShape), TextureUtils
  (298, contain/cover/fill UV, getByteLength).
- `src/extras/core/` (6): Curve (522 — getPoint/getPointAt arc-length,
  getTangent, getLengths, computeFrenetFrames; fondasi gerak kamera
  menyusuri jalur + TubeGeometry), CurvePath (310), Interpolations
  (112, CatmullRom/CubicBezier/QuadraticBezier skalar), Path (330,
  perintah 2D moveTo/lineTo/bezierCurveTo/absarc), Shape (166, Path +
  holes), ShapePath (357, SVG-like ke Shape).
- `src/extras/curves/` (11): ArcCurve, CatmullRomCurve3 (328 — jalur
  kamera/karakter organik mulus lewat titik kontrol, tension/
  centripetal/chordal), CubicBezierCurve(+3), EllipseCurve,
  LineCurve(+3), QuadraticBezierCurve(+3), SplineCurve, Curves
  (barrel 11). Buat animasi: CatmullRomCurve3 + getPointAt (kecepatan
  konstan) untuk dolly/pan sinematik; Shape+ExtrudeGeometry untuk
  siluet organik (pohon, nisan, daun) dari outline 2D.
- `src/extras/lib/earcut.js` (686): triangulasi polygon Mapbox.
- Antre dev: semua file di atas + BackgroundBlurGenerator.js +
  konfirmasi listing tree extras/core/curves/lib.

## src/helpers — BELUM TERBACA DEEP (stop 429 sebelum mulai)

Listing tree GitHub render sebagian: terlihat
`DirectionalLightHelper.js`. Daftar **dari lokal, belum terverifikasi
dev** (13 file, 1930 baris): ArrowHelper (174), AxesHelper (99),
Box3Helper (86), BoxHelper (152), CameraHelper (348, frustum kamera/
shadow), DirectionalLightHelper (153), GridHelper (85),
HemisphereLightHelper (135), PlaneHelper (99), PointLightHelper
(116), PolarGridHelper (129), SkeletonHelper (197, tulang rig —
debug animasi karakter), SpotLightHelper (157).
Kegunaan: debug visual saat staging (arah cahaya, frustum shadow,
skeleton, bounding box) — matikan sebelum render final; beberapa
punya `update()` wajib dipanggil setelah objek berubah, dan
`dispose()`. Antre dev: ke-13 file.

## Antrean berikutnya

1. Verifikasi dev sisa batch 11: audio Audio/AudioAnalyser/
   AudioContext; extras ±25 file (+BackgroundBlurGenerator);
   helpers 13 file.
2. src/nodes (±220 file), renderers sisa, examples/jsm sisa.
3. Folder non-npm: editor/js, manual, docs sisa, utils, test,
   devtools, tsl, files, .github; sisa root.
4. Ekor terpotong + file 429 batch 4–10 (lihat PROGRES-GITHUB.md).
