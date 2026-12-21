# Bedah three.js 0.187.0 (salinan lokal, tanpa instal, tanpa menjalankan script repo)

## Angka terverifikasi (dihitung dari disk)
- Paket lokal: 1.277 file total. Yang dikatalogkan mesin: **1.260 file .js** di `src/` (757) + `examples/jsm/` (503), total **418.624 baris**, **1.419 definisi class**. Verifikasi ulang: file .js di disk 1.260, selisih katalog **0**.
- Distribusi src: renderers 291 file (terbesar), nodes 220, materials 39, math 29, extras 25, geometries 22, loaders 19, core 18, textures 17, animation 14, lights 14, objects 14, helpers 13, cameras 6, audio 5, scenes 3, plus file akar (Three.js, Three.Core.js, Three.WebGPU.js, Three.TSL.js, Three.Legacy.js, constants.js, utils.js).
- File terbesar: examples/jsm/pipelines/MeshletDrawingPipeline.js 5.572 baris; GLTFLoader.js 5.007; FBXLoader.js 4.661; src/renderers/common/Renderer.js 4.241; WebGLRenderer.js 3.804.
- Induk class terbanyak: Node (113 anak, sistem shader node/TSL), Loader (56), Mesh (33), Object3D (33), BufferGeometry (30), ASTNode (28), Pass (26, postprocessing), Curve (25), EventDispatcher (20), Material (16), Texture (14).

## Peta arsitektur
`src/Three.js` hanya 10 baris: re-export `Three.Core.js` (188 baris, daftar API inti) + WebGLRenderer, ShaderLib/UniformsLib/ShaderChunk, PMREMGenerator, WebGLUtils. Artinya API publik = barrel file; implementasi tersebar per folder tanggung jawab. Jalur WebGPU/TSL terpisah (Three.WebGPU.js, Three.TSL.js, folder nodes 220 file + renderers/common) — masa depan library, belum jalur utama film kita yang WebGL.

## Hierarki class inti
EventDispatcher adalah akar: Object3D, BufferGeometry, Material, Texture, AnimationMixer, Loader turun darinya. Object3D (1.719 baris) = simpul scene graph: position/quaternion/scale, matrix & matrixWorld, children, add/remove/attach, traverse, lookAt, raycast, onBeforeRender/onAfterRender. Scene (165 baris) extends Object3D, hanya menambah background, environment, fog, overrideMaterial. Mesh extends Object3D membawa geometry+material. BufferGeometry (1.472 baris) menyimpan attribute (position/normal/uv), index, group (multi-material), boundingBox/Sphere untuk frustum culling, computeVertexNormals/Tangents, dispose untuk membebaskan GPU.

## Alur render Scene sampai piksel (WebGLRenderer.js 3.804 baris)
`renderer.render(scene,camera)`: update matrixWorld scene & kamera → projectObject menelusuri graph, frustum culling per objek, memasukkan yang lolos ke render list (opaque/transmissive/transparent) → sort (opaque depan-ke-belakang, transparan belakang-ke-depan) → shadow map pass bila aktif → background → renderObjects: per objek, program shader dikompilasi/dicache dari material+lights+fog (ShaderLib/ShaderChunk), uniform diisi, buffer attribute diikat, draw call WebGL. Tone mapping (ACES) dan color space output diterapkan di akhir rantai shader. Inilah sebabnya material baru = program baru = biaya kompilasi; dan objek transparan selalu sumber artefak urutan.

## Material, cahaya, bayangan
Material (1.254 baris) = basis: transparent, opacity, side, depthTest/depthWrite, blending, onBeforeCompile untuk menyuntik GLSL. MeshStandardMaterial (466) = PBR metalness/roughness; MeshPhysicalMaterial (685) menambah clearcoat, sheen, transmission, iridescence — yang kemarin dipakai untuk bulu/kostum/mata. Cahaya: ambient/hemisphere/directional (bayangan ortografik)/point/spot/rectarea; bayangan PCFSoft melembutkan tepi tapi tetap shadow map beresolusi terbatas. Environment map (PMREMGenerator dari scene/HDRI) adalah kunci PBR terlihat mahal.

## Animasi
AnimationMixer (860 baris) memutar AnimationClip: track per properti (position/quaternion/scale/morph), interpolant, blending antar action, root motion. Ini mesin untuk model ber-rig hasil loader (glTF) — bukan untuk karakter rakitan primitif; pose prosedural sinus tetap tanggung jawab kode kita, dan di situlah kekakuan kemarin berasal.

## Loader dan addon
Loader (269 baris) = basis load/loadAsync/parse + path/cache/abort; 56 loader turunan. GLTFLoader (5.007 baris, addon) memuat model glTF/GLB termasuk skeleton, morph target, animasi, material PBR — jalur benar untuk karakter bagus: model jadi dari luar. MarchingCubes (1.261 baris) extends Mesh: field metaball di CPU/GPU, resolusi grid menentukan detail vs biaya — terbukti kemarin meleleh untuk wajah. EffectComposer (365 baris) = rantai Pass (render → bloom/SSAO/outline → output) dengan swapBuffers; tiap pass = render target penuh, mahal di CPU rendering.

## Pelajaran praktis untuk animasi karakter/film kita
1. Library ini mesin render, **tidak menyediakan model karakter** — kualitas karakter ditentukan aset (model glTF / gambar AI), bukan library. Ini batas jujur yang terbukti dari bedah: 1.260 file tidak satu pun berisi kucing.
2. Karakter bagus = GLTFLoader + AnimationMixer (rig + clip) atau gambar AI; primitif/SDF hanya untuk gaya stylized sederhana.
3. Hemat program shader: pakai ulang material, hindari transparansi bertumpuk, kunci ukuran/resolusi render untuk CPU SwiftShader.
4. Postprocessing (bloom/SSAO) mahal per pass; di mesin CPU-only pakai seperlunya atau bake ke tekstur.
5. dispose geometry/material/texture yang tidak dipakai; render list & frustum culling otomatis bila bounding sphere benar.
6. Jalur WebGPU/TSL (nodes 220 file) belum relevan untuk pipeline render headless kita sekarang.

## Kejujuran cakupan
Dibaca penuh/dipelajari strukturnya secara langsung: Three.js, Three.Core.js (daftar export), Scene.js, dan method-surface Object3D, BufferGeometry, Material, WebGLRenderer (alur render), AnimationMixer, Loader, EffectComposer, MarchingCubes. Sisanya — 1.260 file — **dikatalogkan mesin** (path, baris, class+extends, export, import) di katalog.json dan katalog-per-folder.md, bukan dibaca baris demi baris. Mengklaim sebaliknya adalah bohong.
