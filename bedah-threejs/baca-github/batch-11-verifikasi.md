# Batch 11 — Verifikasi ulang file 429/terpotong GitHub mrdoob/three.js dev (2026-12-21)

Metode: `browser.open` halaman blob GitHub branch `dev` saja, satu kali coba
per file (kelanjutan `line_start` untuk file besar). Tanpa clone, tanpa
instal, tanpa menjalankan script repo. Pembanding lokal three 0.187.0 di
`~/workspace/motion_video/practice/exporter/node_modules/three/`.
Antrean persis dari PROGRES-GITHUB.md + RINGKASAN-BATCH-4-10.md +
batch-07-loaders-textures.md: TextureLoader/CubeTextureLoader/
DataTextureLoader sudah penuh di batch 7, jadi tidak diulang (hemat
rate-limit); sisa loaders = 11 file termasuk nodes/.

Hasil ringkas dari 45 file: **35 penuh, 1 hampir penuh (Vector2),
8 terpotong ekstraksi, 1 gagal 429 (AudioLoader)**. Kelanjutan
`line_start` AnimationAction juga kena 429 dan tidak diulang.
Pola 429: muncul sesudah ±5 permintaan beruntun; jeda ±40 detik
memulihkan. File yang kena tidak dicoba lagi pada run ini.

## Keluarga lights shadow — 4/4 PENUH

| File | Baris GitHub | Lokal | Status | Isi penting / beda dev vs lokal |
|---|---:|---:|---|---|
| src/lights/LightShadow.js | 405 | 380 | penuh | Basis abstrak: camera, intensity 1, bias 0, normalBias 0, radius 1, blurSamples 8, mapSize 512×512, map/mapPass, matrix, autoUpdate/needsUpdate, getViewportCount/getCamera/getFrustum/getViewport/getFrameExtents (atlas viewport), updateMatrices + _updateMatrix (WebGPU/reversedDepth: Z identity), dispose/copy/clone/toJSON. **Dev +25: `filterNode` + `shadowNode` baru (WebGPURenderer saja; shadowNode tidak ikut copy/clone), copy() kini menyalin filterNode; biasNode + mapType sudah ada di lokal.** |
| src/lights/DirectionalLightShadow.js | 31 | 31 | penuh | OrthographicCamera(-5,5,5,-5,0.5,500) + flag. Identik lokal. |
| src/lights/PointLightShadow.js | 31 | 31 | penuh | PerspectiveCamera(90,1,0.5,500) + flag saja; logika 6 wajah cube ada di WebGLShadowMap, bukan di sini. Identik lokal. |
| src/lights/SpotLightShadow.js | 98 | 98 | penuh | PerspectiveCamera(50,1,0.5,500), focus 1, aspect 1; updateMatrices menghitung fov=2·angle·focus, aspect dari mapSize, far=light.distance. Identik lokal. |

## AnimationAction — TERPOTONG + 429 di kelanjutan

| File | Baris GitHub | Lokal | Status | Isi penting / beda |
|---|---:|---:|---|---|
| src/animation/AnimationAction.js | 965 | 946 | terpotong (ekstraksi 0–527 dari 1190; kelanjutan line_start 429, tidak diulang) | Terbaca: konstruktor (blendMode dari clip, interpolant per track, ending ZeroCurvature), loop LoopRepeat, time/timeScale/weight/repetitions Infinity, paused/enabled/clampWhenFinished, zeroSlopeAtStart/End true, play/stop/reset/isRunning/isScheduled/startAt/setLoop/setEffectiveWeight/getEffectiveWeight/fadeIn/fadeOut, awal crossFade. Dev +19 baris dari lokal; ekor (crossFade penuh, warp, _update, dll) **belum terverifikasi dev** pada run ini. |

## Sisa loaders — 9 penuh, 1 terpotong, 1 429 (dari 11)

| File | Baris GitHub | Lokal | Status | Isi penting / beda dev vs lokal |
|---|---:|---:|---|---|
| src/loaders/AudioLoader.js | - | 110 | **429, belum terverifikasi** | Satu kali coba, kena rate-limit sesudah AnimationAction; tidak diulang. Ringkasan lokal batch 7 tetap berlaku sebagai lokal saja. |
| src/loaders/AnimationLoader.js | 100 | 100 | penuh | FileLoader JSON → AnimationClip.parse per clip; error → onError/itemError. Identik lokal. |
| src/loaders/BufferGeometryLoader.js | 282 | 249 | penuh | JSON → BufferGeometry/InstancedBufferGeometry: index, atribut (termasuk interleaved + instanced), morphAttributes, morphTargetsRelative, groups (count null=Infinity), boundingSphere, name/userData. **Dev +33: cabang InstancedInterleavedBuffer di getInterleavedBuffer belum ada di lokal + contoh dokumentasi.** |
| src/loaders/CompressedTextureLoader.js | 170 | 169 | penuh | Basis abstrak S3TC/ASTC/ETC: FileLoader arraybuffer → parse() turunan; array 6 URL = cube, DDS cubemap tunggal; mipmapCount 1 → LinearFilter. Praktis identik lokal. |
| src/loaders/ImageBitmapLoader.js | 229 | 227 | penuh | fetch → createImageBitmap, options default premultiplyAlpha 'none', colorSpaceConversion selalu 'none', flipY/premultiplyAlpha tekstur diabaikan (atur via setOptions {imageOrientation:'flipY'}), cache `image-bitmap:` menyimpan promise + _errorMap, abort via AbortSignal.any. Praktis identik lokal. |
| src/loaders/LoaderUtils.js | 59 | 59 | penuh | extractUrlBase, resolveURL (absolut/data:/blob: dibiarkan, host-relative ditangani). Identik lokal. |
| src/loaders/MaterialLoader.js | 211 | 211 | penuh | JSON → material via fromJSON + textures suntikan; createMaterialFromType statis + registerMaterial custom; tipe tak dikenal → Material polos + warnOnce; node material tidak didukung (pakai NodeMaterialLoader). Identik lokal. |
| src/loaders/ObjectLoader.js | >1000 (total tidak terlihat) | 1328 | terpotong di `case 'InstancedMesh'` | Terbaca: load/loadAsync/parse/parseAsync, registerGeometry, parseShapes/Skeletons/Geometries/Materials/Animations/Images/ImagesAsync/Textures (termasuk mipmapsAutoUpdate, normalized, compareFunction), parseObject sampai Scene/kamera/lampu (termasuk LightProbe + SpotLight.map)/SkinnedMesh/Mesh. Isi terbaca sama dengan lokal; ekor parseObject + bindSkeletons/bindLightTargets belum terverifikasi dev. |
| src/loaders/nodes/NodeLoader.js | 196 | 196 | penuh | Node TSL dari JSON: parseNodes dua tahap (buat semua, lalu deserialize dengan meta {nodes,textures}), setTextures/setNodes, tipe tak dikenal → float() + error. Identik lokal. |
| src/loaders/nodes/NodeMaterialLoader.js | 109 | 108 | penuh | MaterialLoader + inputNodes → properti material; setNodes/setNodeMaterials. Praktis identik lokal. |
| src/loaders/nodes/NodeObjectLoader.js | 169 | 169 | penuh | ObjectLoader versi node: parse/parseAsync menyimpan _nodesJSON, parseMaterials via NodeLoader+NodeMaterialLoader. Identik lokal. |

## Textures — 17/17 PENUH

Semua jumlah baris GitHub sama dengan lokal kecuali Texture.js (+12).
Tidak ada perubahan API/perilaku yang terlihat pada file-file ini.

| File | Baris GitHub = lokal | Isi penting |
|---|---:|---|
| src/textures/Texture.js | **852 vs 840 penuh via line_start** | Basis: source terpisah, mapping/channel, wrap, filter, anisotropy, format/type/internalFormat, offset/repeat/center/rotation+matrix, generateMipmaps + mipmapsAutoUpdate, premultiplyAlpha/flipY (catatan ImageBitmap WebGL vs WebGPU), unpackAlignment 4, colorSpace NoColorSpace, updateRanges (RGBA saja, per baris, WebGL saja), version/onUpdate/renderTarget/isArrayTexture/pmremVersion/normalized, getter width/height/depth, updateMatrix/addUpdateRange/clone/copy/setValues/toJSON/dispose/transformUv, needsUpdate/needsPMREMUpdate, DEFAULT_IMAGE/MAPPING/ANISOTROPY. +12 baris dokumentasi; getter dimensi sudah ada di lokal. |
| src/textures/TextureSource.js | 261 | data/uuid/version/dataReady, getSize (video/VideoFrame/data), needsUpdate menaikkan version, toJSON + serializeImage; `Source` deprecated r186. |
| src/textures/CanvasTexture.js | 45 | needsUpdate langsung true; gambar ulang canvas → needsUpdate lagi. |
| src/textures/DataTexture.js | 87 | TypedArray mentah; NearestFilter, flipY/generateMipmaps false, unpackAlignment 1. |
| src/textures/DataArrayTexture.js | 150 | Layer array + wrapR + layerUpdates add/clear parsial. |
| src/textures/Data3DTexture.js | 128 | Volume width/height/depth + wrapR. |
| src/textures/CubeTexture.js | 81 | 6 image, flipY false, CubeReflectionMapping, accessor images. |
| src/textures/CubeDepthTexture.js | 76 | Depth cube untuk shadow PointLight, 6 image descriptor sama. |
| src/textures/DepthTexture.js | 104 | DepthFormat/DepthStencilFormat saja (selain itu throw), compareFunction, copy membuat TextureSource baru. |
| src/textures/CompressedTexture.js | 86 | Mipmaps manual, flipY/generateMipmaps false. |
| src/textures/CompressedCubeTexture.js | 48 | Versi cube, isCubeTexture true. |
| src/textures/CompressedArrayTexture.js | 105 | Versi array + wrapR + layerUpdates. |
| src/textures/FramebufferTexture.js | 96 | Hanya dengan copyFramebufferToTexture; mag/min NearestFilter, tanpa mipmap, needsUpdate true. |
| src/textures/ExternalTexture.js | 53 | sourceTexture eksternal konteks sama (kamera/media terlindungi). |
| src/textures/HTMLTexture.js | 74 | Elemen HTML + parent requestPaint/onpaint → needsUpdate; dispose melepas onpaint. |
| src/textures/VideoTexture.js | 127 | LinearFilter, tanpa mipmap, requestVideoFrameCallback atau update() manual; WebGPU wajib SRGBColorSpace; dispose membatalkan callback. |
| src/textures/VideoFrameTexture.js | 72 | setFrame(VideoFrame) manual (WebCodecs), update() kosong. |

## Renderers — 2 penuh, 1 terpotong

| File | Baris GitHub | Lokal | Status | Isi penting / beda |
|---|---:|---:|---|---|
| src/renderers/WebGLRenderTarget.js | 34 | 34 | penuh | Hanya flag isWebGLRenderTarget di atas core RenderTarget. Identik lokal. |
| src/renderers/webgl/WebGLShadowMap.js | 613 | 613 | penuh via line_start | enabled/autoUpdate/needsUpdate/type PCF; **PCFSoftShadowMap dihapus → warn + fallback PCF**; ganti tipe → semua material needsUpdate; atlas viewport per cascade (getFrameExtents/getViewportCount), clamp mapSize ke maxTextureSize, reversedDepth (clear 0 + GreaterEqualCompare), VSM RG HalfFloat + depthTexture Float + blur 2 pass (PointLight VSM ditolak), PointLight cube 6 wajah + CubeDepthTexture, PCF compare Linear vs Basic Nearest, getDepthMaterial (customDepth/Distance, varian unik untuk clipping/displacement/alphaTest/alphaToCoverage, shadowSide dibalik), renderObject rekursif + onBefore/AfterShadow. Identik lokal. |
| src/renderers/WebGLRenderer.js | >1000 (total tidak terlihat) | 3803 | terpotong di dalam clear() | Terbaca: parameter konstruktor (canvas/context/depth/stencil/alpha/antialias/premultipliedAlpha/preserveDrawingBuffer/powerPreference/failIfMajorPerformanceCaveat/reversedDepthBuffer/outputBufferType), WebGL1 ditolak, debug (+diagnostics.keywords TSL), autoClear*, sortObjects, clippingPlanes/localClippingEnabled, tone mapping awal, setSize/getDrawingBufferSize/setDrawingBufferSize, **setEffects (butuh outputBufferType HalfFloat/Float; OutputPass tidak perlu)**, viewport/scissor/sort kustom, clear color/alpha + awal clear integer-format. Semua itu sudah ada di lokal; beda kecil terlihat: `lightProbeGridUniforms` dev punya `intensity: []`, lokal belum. Sisa ±2/3 file belum terverifikasi dev. |

## Examples/jsm — 2/2 PENUH

| File | Baris GitHub | Lokal | Status | Isi penting / beda |
|---|---:|---:|---|---|
| examples/jsm/postprocessing/EffectComposer.js | 368 | 365 | penuh | Rantai pass WebGL saja (modern: WebGPURenderer+RenderPipeline), buffer HalfFloat rt1/rt2, renderToScreen otomatis pass terakhir, Timer untuk deltaTime, MaskPass/ClearMaskPass + copyPass stencil, reset/setSize/setPixelRatio/dispose. +3 dokumentasi; perilaku sama lokal. |
| examples/jsm/utils/SkeletonUtils.js | 496 | 496 | penuh via line_start | retarget (preserveBoneMatrix/Positions, hip/hipInfluence/hipPosition/scale, names/getBoneName, localOffsets), retargetClip (fps dari track terpadat, trim, useFirstFramePosition, hasil track .bones[Nama].position/quaternion), clone SkinnedMesh aman. Identik lokal. |

## Math — 1 penuh, 1 hampir penuh

| File | Baris GitHub | Lokal | Status | Isi penting / beda |
|---|---:|---:|---|---|
| src/math/Vector2.js | 870 | 870 | hampir penuh (kepala + ekor terbaca; tengah ekstraksi 621–1000 tidak ditampilkan) | width/height alias x/y, set/setScalar/setX/setY/setComponent, add/sub/multiply/divide + ScaledVector, applyMatrix3, min/max/clamp awal; ekor: manhattanDistanceTo/setLength/lerp/lerpVectors/equals/fromArray/toArray/fromBufferAttribute/rotateAround/random/iterator. Jumlah baris identik lokal. |
| src/math/Matrix3.js | 628 | 628 | penuh via line_start | Row-major di API, column-major di elements; identity/copy/extractBasis/setFromMatrix4/multiply/premultiply/multiplyMatrices/multiplyScalar/determinant/invert (det 0 → matriks nol)/transpose/getNormalMatrix/transposeIntoArray/setUvTransform, scale/rotate/translate deprecated r185 → makeScale/makeRotation/makeTranslation, equals/fromArray/toArray/clone. Identik lokal. |

## Ekor terpotong lama — 5/5 tetap terpotong di titik yang sama

Ekstraksi halaman berhenti di titik yang sama seperti batch sebelumnya;
`line_start` hanya menampilkan ulang isi ekstraksi yang sama, bukan
melampaui batasnya. Total baris GitHub file >1000 tidak terlihat.

| File | Lokal | Titik berhenti ekstraksi | Temuan baru dari bagian terbaca |
|---|---:|---|---|
| src/objects/BatchedMesh.js | 1827 | di dalam optimize() | _indirectTexture dibuat di konstruktor + _indirectTextures untuk nested render WebGPU (lokal: _indirectTexture mulai null); merged draws + min-heap id sudah ada di lokal. |
| src/core/Object3D.js | 1719 | getObjectsByProperty | Event added/removed/childadded/childremoved, DEFAULT matrixAutoUpdate/matrixWorldAutoUpdate statis, position/rotation/quaternion/scale terkunci defineProperties. Sama lokal pada bagian terbaca. |
| src/core/BufferGeometry.js | 1472 | di dalam computeTangents | **`_transformed` baru di dev** (toJSON menghilangkan parameters sesudah applyMatrix4 dsb) — belum ada di lokal; indirect/indirectOffset WebGPU sudah ada di lokal. |
| src/materials/Material.js | 1254 | fromJSON di stencilWrite | blendColor/blendAlpha, diffuseRoughness, retroreflectivity, iridescenceThickness min/max semua sudah ada di lokal. |
| src/materials/nodes/NodeMaterial.js | 1400 | setupLightMap | maskShadowNode, backdropNode/Alpha, lightsNode/envNode/aoNode/lightMapNode/colorNode/normalNode/opacityNode/alphaTestNode/maskNode; setupDiffuseColor lengkap terbaca. Sama lokal pada bagian terbaca. |

## Temuan terpenting batch ini

1. **Shadow tuntas terverifikasi dev**: 4 file penuh. Satu-satunya API
   baru = LightShadow.filterNode/shadowNode (WebGPU saja). Untuk film
   WebGL kita tidak ada perubahan: mapSize 512 default, normalBias,
   radius, autoUpdate/needsUpdate untuk shadow statis tetap sama.
   WebGLShadowMap dev = lokal persis (613 baris), termasuk PCFSoft
   dihapus → PCF dan VSM tidak untuk PointLight.
2. **Textures tuntas 17/17 penuh, praktis identik lokal.** Pelajaran
   batch 7 tetap berlaku (colorSpace manual, CanvasTexture needsUpdate,
   VideoTexture update manual). FramebufferTexture filter-nya
   NearestFilter (bukan Linear seperti ringkasan lokal batch 7).
3. **Loaders sisa hampir tuntas**: 9 penuh identik/praktis identik,
   ObjectLoader terpotong ekor, AudioLoader masih 429 belum
   terverifikasi. Beda nyata: BufferGeometryLoader dev mendukung
   InstancedInterleavedBuffer.
4. **Dev di depan lokal yang terkonfirmasi run ini**: LightShadow
   filterNode/shadowNode, BufferGeometry._transformed,
   BatchedMesh indirect texture di konstruktor, WebGLRenderer
   lightProbeGridUniforms.intensity, AnimationAction +19 baris
   (isi ekornya belum terbaca). Semuanya di luar jalur film WebGL
   kita atau tidak mengubah API yang kita pakai.
5. **EffectComposer + SkeletonUtils penuh dan sama lokal** — rantai
   postprocessing HalfFloat + OutputPass dan retarget/clone skeleton
   aman dipakai dari lokal 0.187.0.
6. File raksasa (WebGLRenderer, ObjectLoader, BatchedMesh, Object3D,
   BufferGeometry, Material, NodeMaterial, AnimationAction) tidak bisa
   tuntas lewat ekstraksi blob: berhenti di titik tetap. Verifikasi
   ekornya butuh metode lain yang diizinkan koordinator, bukan
   pengulangan browser.open yang sama.

## Sisa antrean sesudah batch 11

- 429 belum terverifikasi: src/loaders/AudioLoader.js (satu-satunya).
- Ekor terpotong: AnimationAction, ObjectLoader, WebGLRenderer,
  BatchedMesh, Object3D, BufferGeometry, Material, NodeMaterial
  (+ tengah Vector2 yang tidak ditampilkan).
- Di luar cakupan batch ini (dari progres): src/nodes, src/extras,
  examples/jsm lain, docs/manual/editor/test/utils/devtools/files/tsl.
