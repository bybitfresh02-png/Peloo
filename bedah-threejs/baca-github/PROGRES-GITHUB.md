# Progres baca file GitHub mrdoob/three.js satu per satu

Metode: buka halaman blob GitHub branch `dev` satu per satu
(`https://github.com/mrdoob/three.js/blob/dev/<path>`).
Tanpa clone, tanpa instal, tanpa menjalankan script repo.
File besar yang halamannya terpotong dicatat apa adanya.

## Batch 1 (2026-12-21) — 12 file dibuka

| File | Status dari GitHub | Baris |
|---|---|---|
| README.md | terbaca penuh | render 79 |
| package.json | terbaca penuh | 118 |
| src/Three.js | terbaca penuh | 10 |
| src/Three.Core.js | terbaca penuh | 188 |
| src/constants.js | TERPOTONG (sampai konstanta ASTC 8x6; REVISION '188dev') | >894 terbaca |
| src/core/EventDispatcher.js | terbaca penuh | 131 |
| src/scenes/Scene.js | terbaca penuh | 170 |
| src/cameras/Camera.js | terbaca penuh | 162 |
| editor/index.html | terbaca penuh | 294 |
| manual/en/fundamentals.html | 404 (path lama tidak ada) | - |
| manual/index.html | terbaca penuh (pengganti) | 557 |
| docs/index.html | TERPOTONG (sampai daftar addon Utils) | >1000 |
| llms.txt | hanya metadata (7 baris, 274 byte), isi belum terbaca | 7 |

Catatan batch: batch-01.md di folder ini.

## Rencana urutan berikutnya

1. src/core (Object3D, BufferGeometry, BufferAttribute, Raycaster,
   Layers, Clock, Timer, RenderTarget, Uniform, Instanced*)
2. src/materials (Material, MeshStandardMaterial,
   MeshPhysicalMaterial, ShaderMaterial, dst)
3. src/lights + bayangan (Light, Directional/Point/Spot/Hemisphere/
   RectArea, LightShadow*)
4. src/renderers (WebGLRenderer, webgl/*, shaders/*, webxr/*)
5. src/objects, src/geometries, src/cameras sisa, src/scenes sisa
6. src/animation, src/loaders, src/textures, src/math, src/helpers,
   src/extras, src/audio
7. src/nodes + src/renderers jalur WebGPU/TSL
8. examples/jsm per folder (loaders, controls, postprocessing,
   objects, shaders, environments, exporters, dst)
9. Folder non-npm: editor/js, manual/pages + list.json, docs sisa,
   utils, test, devtools, tsl, files, .github
10. Sisa file root: AGENTS.md, SECURITY.md, LICENSE, eslint.config.js

Setiap batch: catat file yang benar-benar dibuka, status
penuh/terpotong, dan temuan pentingnya. Tidak ada klaim tuntas
untuk file yang halamannya terpotong.

## Batch 2 (2026-12-21) — src/core, 18 file dibuka

Folder tree/dev/src/core dicek: tepat 18 file, tidak ada baru/hilang.
Catatan: batch-02-core.md.

- Penuh: Clock (135), GLBufferAttribute (171),
  InstancedBufferAttribute (68), InstancedBufferGeometry (60),
  InstancedInterleavedBuffer (74), InterleavedBuffer (307),
  Layers (121), Raycaster (272), RenderTarget3D (52),
  Timer (184), Uniform (46), UniformsGroup (185),
  EventDispatcher (131, batch 1)
- TERPOTONG: BufferAttribute, BufferGeometry,
  InterleavedBufferAttribute, Object3D (lanjut line_start sampai
  getObjectsByProperty), RenderTarget
- Dev di depan lokal: RenderTarget +15 baris (resolve/store
  multisampled, multiview), Raycaster +4 (batchId BatchedMesh)

Batch 3 berikutnya: src/materials satu per satu.

## Batch 3 (2026-12-21) — src/materials, 19 file utama + nodes

Folder tree/dev/src/materials dicek: 19 file + nodes/ (19 file +
manager/), sama dengan lokal, tidak ada baru/hilang.
Catatan: batch-03-materials.md.

- Penuh (18): Materials (39), LineBasicMaterial (126),
  LineDashedMaterial (93), RawShaderMaterial (42),
  MeshBasicMaterial (277), MeshDepthMaterial (158),
  MeshDistanceMaterial (129), MeshNormalMaterial (184),
  PointsMaterial (148), ShadowMaterial (91), SpriteMaterial (143),
  MeshMatcapMaterial (270), MeshLambertMaterial (451),
  MeshToonMaterial (357), MeshPhongMaterial (469),
  MeshStandardMaterial (473), ShaderMaterial (501),
  MeshPhysicalMaterial (686)
- TERPOTONG: Material.js (ekstraksi berhenti di fromJSON
  stencilWrite; lokal 1.254 baris)
- nodes/ dibaca langsung: MeshSSSNodeMaterial (166, penuh),
  MeshPhysicalNodeMaterial (574, penuh),
  NodeMaterial (TERPOTONG dekat setupLightMap; lokal 1.400).
  16 file nodes lain baru tercatat dari halaman folder.
- Dev sedikit di depan lokal (+1..+10 baris/file, dokumentasi
  colorSpace + WebGPU); fitur fisik baru sudah ada di lokal.

Batch 4 berikutnya: src/lights + bayangan satu per satu.

## Batch 4–10 (2026-12-21) — beruntun tanpa izin per batch

Dikerjakan paralel per folder, dibaca langsung blob GitHub dev.
Rate-limit 429 beberapa kali; file yang kena dicatat belum
terverifikasi dev, ringkasannya dari lokal berlabel jelas.

- Batch 4 lights (batch-04-lights.md): 8 penuh; 4 file shadow
  gagal 429. LightProbe deprecated/removed r188.
- Batch 5 animation (batch-05-animation.md): 11 penuh, 2 hampir
  penuh, AnimationAction gagal 429. PropertyBinding guard
  prototype; makeClipAdditive tangent glTF.
- Batch 6 objects+geometries (batch-06-objects-geometries.md):
  35/36 penuh, BatchedMesh terpotong baris 1000. LOD crossfade,
  Mesh.getVertexAttribute baru di dev.
- Batch 7 loaders+textures (batch-07-loaders-textures.md):
  8 loaders penuh, sisanya 429/belum dibuka, diringkas lokal.
- Batch 8 math (batch-08-math.md): 24 penuh, 3 terpotong di
  baris 1000, Vector2+Matrix3 belum terbaca.
- Batch 9 renderers (batch-09-renderers.md): ShaderLib,
  UniformsLib, WebGLPrograms penuh; WebGLRenderer,
  WebGLRenderTarget, WebGLShadowMap gagal 429.
- Batch 10 examples/jsm (batch-10-examples-jsm.md): 4 penuh,
  4 terpotong baris 1000, EffectComposer+SkeletonUtils 429.
  MarchingCubes dev ditulis ulang total.

Ringkasan: RINGKASAN-BATCH-4-10.md.
Sisa antrean verifikasi dev: file-file 429 dan ekor terpotong
di atas, plus folder src/nodes, src/extras, examples/jsm lain,
docs/manual/editor/test/utils/devtools/files/tsl mendalam.

## Addendum Batch 2 src/core — pembacaan mandiri satu per satu (2026-12-21)

Catatan lengkap: batch-02-src-core.md (berbeda dari batch-02-core.md
ringkas di atas; keduanya dipertahankan). Enumerasi folder GitHub:
18 file, sama dengan lokal 0.187.0. Dibuka satu per satu dari blob
dev, kelanjutan line_start dipakai untuk file besar.

| File | Status pembacaan ini | Baris GitHub |
|---|---|---|
| Clock.js | penuh | 135 |
| Layers.js | penuh | 121 |
| Timer.js | penuh | 184 |
| Uniform.js | penuh | 46 |
| InstancedBufferAttribute.js | penuh | 68 |
| InstancedBufferGeometry.js | penuh | 60 |
| InstancedInterleavedBuffer.js | penuh | 74 |
| RenderTarget3D.js | penuh | 52 |
| UniformsGroup.js | penuh | 185 |
| GLBufferAttribute.js | GAGAL 429 di pembacaan ini (tidak diulang) | - |
| Raycaster.js | penuh | 272 |
| InterleavedBuffer.js | penuh | 307 |
| InterleavedBufferAttribute.js | penuh via line_start | 584 |
| RenderTarget.js | penuh via line_start | 516 |
| BufferAttribute.js | penuh via line_start | 964 |
| BufferGeometry.js | TERPOTONG di computeTangents | tidak terlihat |
| Object3D.js | TERPOTONG di getObjectsByProperty | tidak terlihat |
| EventDispatcher.js | penuh (batch 1) | 131 |

Perbedaan status antar-pembacaan (GLBufferAttribute, BufferAttribute,
InterleavedBufferAttribute, RenderTarget) berasal dari rate-limit dan
pemakaian line_start; status di tabel ini adalah yang benar-benar
terjadi pada pembacaan mandiri ini. Temuan: Clock deprecated r183
pakai Timer; Float16BufferAttribute dev memakai Float16Array native
(964 vs lokal 1093 baris); RenderTarget dev +15 baris opsi
resolve/store multisampled.

Rencana batch 3 (sesuai urutan awal): src/materials satu per satu —
Material, MeshStandardMaterial, MeshPhysicalMaterial, ShaderMaterial,
MeshBasic/Phong/Lambert/Toon/Matcap/Normal/Depth/Distance,
LineBasic/Dashed, Points, Sprite, Shadow, RawShaderMaterial, lalu
materials/nodes bila ada di listing folder. (Batch materials paralel
sudah tercatat di atas; batch 3 lanjutan tinggal memverifikasi ekor
Material.js yang terpotong dan file nodes yang belum dibuka.)

## Batch 11 (2026-12-21) — extras/audio/helpers/scenes/cameras sisa

Catatan: batch-11-extras-audio-helpers.md. Kena 429 saat membuka
src/audio/Audio.js; permintaan GitHub dihentikan sisa batch.

- src/scenes TUNTAS: Fog (99) + FogExp2 (86) penuh; Scene batch 1.
- src/cameras TUNTAS: Perspective (407), Orthographic (245),
  Array (66), Cube (259), Stereo (149) penuh; Camera batch 1.
  PerspectiveCamera punya getViewBounds/getViewSize; CubeCamera dev
  tangani coordinateSystem WebGL/WebGPU + reversed depth.
- src/audio SEBAGIAN: AudioListener (218) + PositionalAudio (254,
  HRTF + directional cone) penuh; Audio/AudioAnalyser/AudioContext
  antre 429 (ringkasan lokal berlabel di catatan batch).
- src/extras + src/helpers BELUM terbaca deep (stop 429). Listing
  extras sempat terlihat BackgroundBlurGenerator.js — tidak ada di
  lokal 0.187.0, kemungkinan baru di dev, isi belum terbaca.
  Daftar file extras (±25) + helpers (13) di catatan batch dari
  katalog lokal, belum terverifikasi dev.

Sisa antrean: verifikasi dev extras/helpers/audio sisa, lalu
src/nodes (±220 file), renderers sisa, examples/jsm sisa, folder
non-npm (editor/js, manual, docs, utils, test, devtools, tsl,
files, .github), sisa root, ekor terpotong/429 batch 4–10.

## Batch 11–15 (2026-12-21) — rangkaian penutup antrean
Ringkasan: RINGKASAN-BATCH-11-15.md.
- 11 verifikasi: 45 file, 35 penuh, 1 hampir, 8 terpotong, 1x429 (AudioLoader).
- 12 extras/helpers/audio: PMREM+kurva+helpers13+audio4 penuh; 429 Shape/Image/DataUtils + 2 file baru dev.
- 13 nodes: peta ≈224 file; Node/NodeBuilder terpotong; 429 code/gpgpu/materialx/parsers.
- 14 examples/jsm sisa: 14 blob penuh; dev buang AO/SSR/TAA WebGL; Sky ditulis ulang.
- 15 non-npm: docs/manual/editor/test/utils/devtools/files/tsl/.github dipetakan.
Sisa belum tuntas tercatat di akhir RINGKASAN-BATCH-11-15.md.
