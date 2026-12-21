# Ringkasan Batch 4–10 — Baca GitHub mrdoob/three.js dev

Dibaca langsung dari halaman blob GitHub branch dev, satu persatu,
tanpa clone/instal/menjalankan script repo. Pembanding lokal
0.187.0. File kena rate-limit 429 atau terpotong ekstraksi
halaman dicatat apa adanya di tiap file batch; ringkasannya dari
lokal berlabel jelas, bukan klaim isi dev.

## Cakupan per batch

- Batch 4 lights: 8 penuh (Light, Ambient, Directional,
  Hemisphere, Point, RectArea, Spot, LightProbe); 4 file shadow
  gagal 429.
- Batch 5 animation: 11 penuh (Mixer, ObjectGroup, Utils,
  PropertyMixer, PropertyBinding, 6 tracks); AnimationClip dan
  KeyframeTrack hampir penuh; AnimationAction gagal 429.
- Batch 6 objects+geometries: 35/36 penuh; BatchedMesh
  terpotong baris 1000.
- Batch 7 loaders+textures: 8 loaders penuh; sisanya 429/belum
  dibuka (28 file diringkas lokal).
- Batch 8 math: 24 penuh; Vector3/Vector4/Matrix4 terpotong
  baris 1000; Vector2/Matrix3 belum terbaca.
- Batch 9 renderers: ShaderLib, UniformsLib, WebGLPrograms
  penuh; ShaderChunk/WebGLState terpotong ekor; WebGLRenderer,
  WebGLRenderTarget, WebGLShadowMap gagal 429.
- Batch 10 examples/jsm: RenderPass, OutputPass, UnrealBloomPass,
  RoomEnvironment penuh; GLTFLoader, MarchingCubes, OrbitControls,
  BufferGeometryUtils terpotong baris 1000; EffectComposer dan
  SkeletonUtils gagal 429.

## Temuan terpenting untuk animasi karakter/film

1. Anti-kaku resmi = blending: banyak AnimationAction berbobot,
   crossfade, lapisan additive (napas/gemetar di atas clip jalan).
   Weight <1 blend balik ke pose original. Quaternion track hanya
   slerp linear/discrete, jadi kehalusan rotasi tulang ditentukan
   kepadatan key. mixer.setTime() deterministik untuk render
   offline frame-by-frame.
2. Nama track = kontrak binding: tulang.quaternion,
   .bones[Nama].position, .morphTargetInfluences[...],
   mesh.material.color, mesh.map.offset dianimasikan tanpa kode
   per frame. Nama node jangan mengandung [] . : /
3. LightProbe mati di r188, pakai Scene.environment. SpotLight.map
   gobo bekerja tanpa castShadow (cahaya bulan lewat jendela murah
   untuk horor). Samakan terang antar lampu lewat power lumen.
   RectArea tanpa bayangan, hanya PBR, wajib init uniforms lib.
4. Dev di depan lokal: LOD crossfade transition, Mesh dan
   SkinnedMesh getVertexAttribute (normal/tangent ikut skinning),
   MarchingCubes ditulis ulang total (indexed, bit-packing),
   mergeVertices hash-table baru, PropertyBinding menolak track
   ke prototype chain.
5. TextureLoader colorSpace tetap NoColorSpace, wajib set SRGB
   manual untuk map; CubeTextureLoader langsung SRGB. Cache
   default mati, blob URL tidak pernah di-cache.
6. PCFSoftShadowMap sudah dihapus, fallback PCF. Default shadow
   mapSize 512 kecil, naikkan + normalBias untuk film.
7. Geometries dan math praktis identik dev vs lokal; tuning
   sekarang aman. Tidak ada perubahan API lampu/material yang
   merusak antara 0.187.0 dan dev pada file yang terbaca.

## Sisa antrean verifikasi dev

File 429: 4 shadow lights, AnimationAction, sebagian besar
loaders/textures, WebGLRenderer, WebGLRenderTarget,
WebGLShadowMap, EffectComposer, SkeletonUtils, Vector2.
Ekor terpotong: BatchedMesh, Vector3/4, Matrix4, GLTFLoader
(±80% parser), MarchingCubes, OrbitControls, BufferGeometryUtils,
ShaderChunk, WebGLState, Material.js, NodeMaterial.js,
constants.js, docs/index.html.
Belum dibedah mendalam: src/nodes, src/extras, examples/jsm
lainnya, docs/manual/editor/test/utils/devtools/files/tsl.
