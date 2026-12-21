# Batch GitHub 1 — baca file mrdoob/three.js langsung dari halaman GitHub

Tanggal: 2026-12-21. Branch: `dev`. Metode: `browser.open` halaman blob
`https://github.com/mrdoob/three.js/blob/dev/<path>` satu per satu.
Tanpa clone, tanpa instal, tanpa menjalankan script repo.

Catatan cara hitung baris: halaman GitHub menampilkan nomor baris file;
angka di bawah adalah nomor baris terakhir file menurut halaman itu,
kecuali dinyatakan terpotong.

## File yang dibuka satu per satu

### 1. README.md — terbaca penuh (render 79 baris)
- Tujuan proyek: library 3D mudah dipakai, ringan, cross-browser,
  general-purpose. Build resmi hanya WebGL + WebGPU; SVG dan CSS3D
  tersedia sebagai addon.
- Contoh usage resmi: PerspectiveCamera 70, Scene, BoxGeometry,
  MeshNormalMaterial, WebGLRenderer antialias, `setAnimationLoop`,
  rotasi mesh dari parameter time.
- Clone riwayat penuh ±2 GB; disarankan `--depth=1` bila riwayat tidak
  dibutuhkan (kita tidak clone sama sekali).
- Tautan: Examples, Docs, Manual, Wiki, Migrating, Forum, Discord.

### 2. package.json — terbaca penuh (118 baris)
- name `three`, version **0.187.0**, type module, author mrdoob,
  license MIT, homepage threejs.org.
- exports: `.` → build/three.module.js (import) / three.cjs (require);
  `./addons` dan `./addons/*` → examples/jsm; `./examples/jsm/*`,
  `./examples/fonts/*`, `./src/*`, `./webgpu` → build/three.webgpu.js,
  `./tsl` → build/three.tsl.js.
- files yang diterbitkan npm: build, examples/jsm, LICENSE,
  package.json, README.md, src. (docs/manual/editor/test/utils TIDAK
  ikut npm.)
- sideEffects hanya `./src/nodes/**/*` (penting untuk tree-shaking).
- scripts (dicatat saja, tidak dijalankan): build rollup
  utils/build/rollup.config.js; build-docs jsdoc + build-llms
  (node utils/llms/build.js); dev server port 8080; lint per folder
  (core/addons/examples/editor/manual/test/utils/tsl); test-unit dan
  test-unit-addons via puppeteer headless; test-e2e, test-e2e-webgpu,
  test-treeshake, make-screenshot, make-tsl-reference.
- devDependencies: eslint 10, rollup 4, puppeteer 26, jsdoc 4,
  magic-string, pngjs, jpeg-js, turndown, plugin compat/jsdoc/html.
- browserslist: >1%, not dead, not ie 11, not op_mini all.

### 3. src/Three.js — terbaca penuh (10 baris)
Barrel tipis: `export * from './Three.Core.js'` plus WebGLRenderer,
WebGLCubeRenderTarget, ShaderLib, UniformsLib, UniformsUtils,
ShaderChunk, PMREMGenerator, WebGLUtils.

### 4. src/Three.Core.js — terbaca penuh (188 baris)
- Import REVISION dari constants.js dan warn dari utils.js.
- Re-export seluruh API inti berkelompok: render target WebGL,
  WebXRController, Fog/Scene, objects (Sprite, LOD, SkinnedMesh,
  Skeleton, Bone, Mesh, InstancedMesh, BatchedMesh, Line*, Points,
  Group), textures (termasuk VideoFrameTexture, HTMLTexture,
  ExternalTexture), geometries dan materials lewat barrel
  Geometries.js/Materials.js, loaders, lights, cameras, audio,
  animation (tracks, PropertyMixer/Binding, AnimationMixer/Clip/
  Action), core (RenderTarget, Uniform, BufferGeometry, atribut,
  Object3D, Raycaster, Layers, EventDispatcher, Clock, Timer),
  math + interpolants (termasuk BezierInterpolant, FrustumArray),
  helpers, extras curves/core, utils logging, constants, Three.Legacy.
- Di akhir: registrasi devtools (`__THREE_DEVTOOLS__` dengan revision)
  dan peringatan bila window.__THREE__ sudah ada (multiple instances).

### 5. src/constants.js — TERPOTONG di halaman GitHub
- Halaman menampilkan sampai konstanta format tekstur terkompresi ASTC
  (terakhir terbaca utuh RGBA_ASTC_8x6_Format; baris berikutnya
  komentar ASTC 8x8 terpotong). Kelanjutan dengan line_start tidak
  memberi isi lagi (halaman berhenti di render 1788), jadi sisa file
  (format ASTC lanjutan dan konstanta sesudahnya) BELUM terbaca dari
  GitHub. Tidak diklaim tuntas.
- Temuan penting: `REVISION = '188dev'` — branch dev sudah satu
  revisi di depan rilis 0.187.0.
- Isi terbaca: MOUSE/TOUCH, CullFace*, shadow map (Basic/PCF/
  PCFSoft deprecated sejak r186 pakai PCFShadowMap/VSM), Side,
  blending + equation + factor lengkap, depth func, operasi envMap
  (Multiply/Mix/Add), tone mapping (No/Linear/Reinhard/Cineon/ACES/
  Custom/AgX/Neutral), bind mode skinned mesh, mapping tekstur,
  wrapping, filter mipmap (+alias legacy), tipe data tekstur,
  format tekstur, format terkompresi S3TC/PVRTC/ETC/EAC/ASTC.

### 6. src/core/EventDispatcher.js — terbaca penuh (131 baris)
- Akar event seluruh library; contoh di JSDoc memakai class Car.
- addEventListener (anti-duplikat via indexOf), hasEventListener,
  removeEventListener (splice), dispatchEvent (set event.target,
  salin array listener sebelum iterasi agar aman bila listener
  dihapus di tengah dispatch, lalu target di-null-kan).

### 7. src/scenes/Scene.js — terbaca penuh (170 baris)
- Scene extends Object3D; isScene, type 'Scene'.
- background (Color/Texture/cube/equirect skybox), environment IBL
  (tidak menimpa envMap material), fog, backgroundBlurriness,
  backgroundIntensity, backgroundRotation, environmentIntensity,
  environmentRotation, overrideMaterial (material bisa menolak via
  allowOverride=false).
- Registrasi devtools 'observe'; copy() meng-clone background/
  environment/fog/overrideMaterial; toJSON menyimpan fog dan
  properti background/environment.

### 8. src/cameras/Camera.js — terbaca penuh (162 baris)
- Abstract, extends Object3D; isCamera; matrixWorldInverse,
  projectionMatrix, projectionMatrixInverse.
- Baru di dev: coordinateSystem (WebGL/WebGPU) dan reversedDepth
  (getter, default false).
- getWorldDirection dinegasikan karena kamera melihat ke -Z lokal.
- updateMatrixWorld/updateWorldMatrix: skala dikeluarkan dari view
  matrix agar sesuai glTF (decompose lalu compose skala 1,1,1 bila
  skala bukan 1).

### 9. editor/index.html — terbaca penuh (294 baris)
- Editor scene PWA: manifest, importmap three → ../build/
  three.module.js, three/webgpu, three/addons/ → ../examples/jsm/,
  plus CDN three-gpu-pathtracer 0.0.23, three-mesh-bvh 0.7.4, dan
  draco_encoder 1.5.7.
- CodeMirror (mode javascript/glsl, dialog, show-hint, tern),
  esprima, jsonlint, acorn, ternjs, signals.
- Modul editor: Editor, Viewport, Toolbar, Script, Player, Resizer,
  AnimationResizer, Animation, TextGeometry addon. window.editor dan
  window.THREE diekspos ke console/script.
- Autosave state ke storage (debounce 1 detik) dipicu sinyal
  camera/geometry/object/material/scene/script/history; drag-drop
  file/folder ke loader; buka file JSON lewat hash `#file=` dengan
  konfirmasi; panel animasi menggeser viewport/toolbar.

### 10. manual/en/fundamentals.html — 404, diganti manual/index.html
- Path lama tidak ada. Folder manual berisi: 3rdparty, examples,
  pages, resources, index.html, list.json. Halaman manual sekarang
  language-neutral: halaman di manual/pages/<nama>.html, daftarnya
  dari list.json, deep-link lama `#en/...` dialihkan otomatis.
- manual/index.html terbaca penuh (557 baris): panel + iframe viewer,
  fetch list.json, bangun kategori/link, filter pencarian regex,
  routing hash, ASCII art three.js di console.

### 11. docs/index.html — TERPOTONG di halaman GitHub
- File >1000 baris (penomoran halaman berhenti di 1000); render
  terbaca sampai daftar addon Utils (BufferGeometryUtils, CameraUtils,
  ColorUtils, GeometryCompressionUtils, GeometryUtils,
  MeshletGeometryUtils) lalu berhenti. Sisa daftar sesudah itu belum
  terbaca dari GitHub.
- Isi terbaca: indeks dokumentasi API lengkap berkelompok Core
  (Animation, Audio, Cameras, Core, Extras, Geometries, Helpers,
  Lights termasuk IESSpotLight/ProjectorLight, Loaders, Materials
  termasuk varian NodeMaterial, Math, Nodes ratusan, Objects
  termasuk ClippingGroup, Renderers WebGL/WebGPU/WebXR, Scenes,
  Textures) dan Addons (Animation IK, Controls, CSM, Curves,
  Effects, Environments, Exporters, Generators kota/orang/pohon/dll,
  Geometries, GPGPU, Helpers, Inspector, Interaction, Lighting,
  Lights SunLight, Lines, Loaders puluhan format, Materials, Math,
  Misc, Modifiers, Objects Sky/Water/MarchingCubes, Physics
  Ammo/Jolt/Rapier, Pipelines meshlet, Postprocessing, Renderers
  CSS2D/CSS3D/SVG, Shaders, TSL nodes, Textures, Transpiler, Utils).
- window.THREE diekspos sebagai console sandbox.

### 12. llms.txt — halaman hanya menampilkan metadata
- 7 baris (4 loc), 274 byte; isi teksnya tidak ditampilkan halaman
  blob (hanya tautan Raw), jadi isinya BELUM terbaca. Diketahui dari
  package.json bahwa file ini dihasilkan script build-llms
  (utils/llms/build.js) sebagai bagian build-docs.

## Perbandingan GitHub dev vs salinan lokal 0.187.0

Salinan lokal: ~/workspace/motion_video/practice/exporter/node_modules/three/src/

- src/Three.js: sama persis, 10 baris, export identik baris demi baris.
- src/Three.Core.js: sama, 188 baris; export yang dicek
  (VideoFrameTexture, HTMLTexture, ExternalTexture, Timer,
  BezierInterpolant, FrustumArray) ada di kedua versi; lokal punya
  163 baris export.
- Perbedaan dev yang terdeteksi: REVISION '188dev' (lokal '187');
  Scene.js 170 baris (lokal 165); Camera.js 162 baris (lokal 160)
  dengan coordinateSystem + reversedDepth; constants.js lokal 1774
  baris sedangkan halaman GitHub terpotong sebelum akhir sehingga
  perbandingan penuh constants belum bisa dilakukan dari GitHub.
- Kesimpulan: isi inti sama keluarga versi; dev sedikit di depan
  rilis lokal. Klaim "sama persis" hanya berlaku untuk Three.js dan
  Three.Core.js yang benar-benar dicocokkan.
