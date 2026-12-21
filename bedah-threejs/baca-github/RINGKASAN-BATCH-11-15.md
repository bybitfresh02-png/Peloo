# Ringkasan Batch 11–15 — Baca GitHub mrdoob/three.js (dev)

Dibaca langsung dari halaman GitHub branch dev, tanpa clone/instal/script repo.
429 dicatat, tidak dipaksa berulang. Detail per batch di batch-11-verifikasi.md,
batch-12-extras-helpers-audio.md, batch-13-nodes.md,
batch-14-examples-jsm-sisa.md, batch-15-non-npm.md.
(Catatan: ada batch-11-extras-audio-helpers.md dari pembacaan paralel sebelumnya;
batch 12 menuntaskan extras/helpers/audio yang sama.)

## Batch 11 — Verifikasi 429/terpotong
45 file: 35 penuh, 1 hampir penuh (Vector2), 8 terpotong, 1 kena 429 (AudioLoader).
Penuh: 4 shadow lights, 9 loaders, 17/17 textures, WebGLRenderTarget,
WebGLShadowMap, EffectComposer, SkeletonUtils, Matrix3.
Terpotong di titik tetap ekstraksi blob: AnimationAction, ObjectLoader,
WebGLRenderer, BatchedMesh, Object3D, BufferGeometry, Material, NodeMaterial.
Temuan: shadow/textures/WebGLShadowMap dev praktis identik lokal 0.187.0;
PCFSoft dihapus → fallback PCF; VSM tidak untuk PointLight; mapSize default 512.
API dev baru: LightShadow.filterNode/shadowNode (WebGPU), BufferGeometry._transformed,
BatchedMesh indirect texture di konstruktor. FramebufferTexture = NearestFilter.

## Batch 12 — extras/helpers/audio
Penuh: PMREMGenerator, CurvePath, Path, Shape, ShapePath, Earcut, helpers 13/13,
audio 4/4. Terpotong: core/Curve.js ekor. 429: ShapeUtils, ImageUtils, DataUtils,
file baru dev BackgroundBlurGenerator + CubeMapGenerator (isi belum).
PMREM dev direfaktor 770→589 baris, API/algoritme sama. getPointAt = kecepatan
kamera konstan; ubah titik kontrol wajib updateArcLengths(). Helper cahaya/kamera
wajib update() manual. WebAudio realtime tidak deterministik untuk ekspor frame.

## Batch 13 — src/nodes
Peta dev: 17 subfolder, ≈224 file (183 terverifikasi tree + 41 katalog lokal).
429: tree code/gpgpu/materialx/parsers, blob TSL.js. Node.js/NodeBuilder.js
terpotong ±1000 baris. TSLBase, NodeFrame, ToneMappingNode penuh.
Nodes/TSL = jalur WebGPURenderer, bukan tambalan WebGL klasik; di headless CPU
jangan migrasi, pinjam polanya saja. NodeFrame default jam dinding — delta
eksplisit wajib untuk render offline deterministik.

## Batch 14 — examples/jsm sisa
Tree dev 12 folder; utils/geometries/lines/modifiers 429 (katalog lokal).
14 blob penuh (Water, Sky, Reflector, DRACOLoader, pass-pass, shader kunci).
Dev membuang GTAOPass/SSAO/SAO/SSR/SavePass/TAARenderPass + 17 shader terkait —
penggantinya node TSL/WebGPU. Sky ditulis ulang (awan volumetrik, 717 baris).
RGBELoader deprecated → HDRLoader. Tetap di WebGL 0.187.0 untuk render CPU = waras.

## Batch 15 — folder non-npm
docs (llms.txt penuh 159 baris), manual (list.json + 60 bab), editor (Editor.js
891 penuh, PWA), test (QUnit + e2e screenshot + treeshake), utils (llms/build.js
685 penuh), devtools (Manifest V3, hook __THREE_DEVTOOLS__), files (aset UI),
tsl (Guide.md sumber tunggal), .github (7 workflow, ci.yml penuh).
llms ter-commit tertinggal dari generatornya, belum di-regenerate di dev.
Arah proyek: WebGPU/TSL; WebGLRenderer dipertahankan tanpa fitur besar baru.

## Sisa yang benar-benar belum terbaca tuntas
- Ekor 8 file raksasa batch 11 + Node.js/NodeBuilder.js (batas ekstraksi blob).
- 429: AudioLoader, ShapeUtils, ImageUtils, DataUtils, BackgroundBlurGenerator,
  CubeMapGenerator, PointerLockControls, DebugEnvironment, tree
  utils/geometries/lines/modifiers examples, tree code/gpgpu/materialx/parsers nodes,
  docs/llms-full.txt + search.json.
- Isi subfolder tsl examples, FBXLoader/KTX2Loader/SMAAPass/Lensflare/GLTFExporter
  (katalog saja).
