# Batch 10 — examples/jsm penting (GitHub mrdoob/three.js branch dev)

Tanggal baca: 2026-12-21. Metode: hanya `browser.open` ke halaman blob GitHub
(`https://github.com/mrdoob/three.js/blob/dev/examples/jsm/<path>`), dibuka satu per satu
(dengan `line_start` untuk melanjutkan halaman yang sama). Tidak clone/instal/menjalankan
script repo. Pembanding lokal: three **0.187.0** di
`~/workspace/motion_video/practice/exporter/node_modules/three/examples/jsm/`
(baris lokal = `wc -l`, isi lokal dibaca untuk perbandingan).

## Kejujuran akses (penting)

- **4 file terbaca PENUH** dari GitHub (gutter nomor sampai baris terakhir + `export {...}`
  terlihat): RenderPass, UnrealBloomPass (2 potongan `line_start`), OutputPass, RoomEnvironment.
- **4 file TERPOTONG ekstraksi**: GLTFLoader, MarchingCubes, OrbitControls,
  BufferGeometryUtils. Polanya sama: gutter nomor berhenti tepat di **1000** dan teks
  ekstraksi berhenti di tengah fungsi, jadi **total baris dev file-file ini tidak diketahui**
  dari halaman blob. `line_start` hanya melanjutkan di dalam teks yang sudah terekstrak,
  tidak membuka sisa file. Batas persis tiap file dicatat di bawah.
- **2 file GAGAL dibuka (HTTP 429 rate limit layanan browser)**: EffectComposer.js dan
  SkeletonUtils.js. Sesuai aturan rate-limit permintaan itu **tidak diulang** dalam batch ini.
  Isi dev keduanya BELUM terverifikasi; bagiannya di bawah adalah ringkasan lokal 0.187.0,
  ditandai jelas. Perlu batch susulan untuk menutup celah ini.
- Artefak ekstraksi umum: beberapa baris digabung koma dalam satu baris tampilan, dan
  sebagian baris hilang (mis. baris `this.register(...)` di GLTFLoader hanya menyisakan
  baris `return new ...Extension(parser)`). Itu artefak ekstraksi, bukan isi file.

## Ringkasan per file (dev vs lokal 0.187.0)

| File | Baris GitHub dev (gutter) | Baris lokal | Status baca | Beda dev vs lokal (yang terlihat) |
|---|---|---|---|---|
| loaders/GLTFLoader.js | mentok 1000 (total tak diketahui) | 5006 | terpotong ~1/5 awal | tidak ada beda terlihat di bagian terbaca |
| objects/MarchingCubes.js | mentok 1000 | 1261 | terpotong di tengah `_packSlice` | **BESAR: ditulis ulang** (indexed, bit-packed) |
| postprocessing/EffectComposer.js | — | 365 | GAGAL 429 | belum terverifikasi |
| postprocessing/RenderPass.js | 193 | 193 | penuh | tidak ada |
| postprocessing/UnrealBloomPass.js | 542 | 541 | penuh | +1: `materialHighPassFilter.dispose()` |
| postprocessing/OutputPass.js | 148 | 148 | penuh | tidak ada |
| controls/OrbitControls.js | mentok 1000 | 1985 | terpotong di tengah `_pan` | cursorStyle `''` (bukan `'auto'`); listener contextmenu hilang dari connect/disconnect |
| utils/BufferGeometryUtils.js | mentok 1000 | 1523 | terpotong di tengah `computeMorphedAttributes` | mergeVertices ditulis ulang (hash table), mergeAttributes gpuType interleaved, import baru |
| utils/SkeletonUtils.js | — | 496 | GAGAL 429 | belum terverifikasi |
| environments/RoomEnvironment.js | 187 | 185 | penuh | +2: `super.dispose()` di `dispose()` |

### loaders/GLTFLoader.js (terpotong; lokal 5006 baris)
Terbaca dari awal sampai awal `GLTFMaterialsDiffuseRoughnessExtension.extendMaterialParams`
(setara kira-kira baris ~1000 lokal): import, doc, class `GLTFLoader`, registry, konstanta
EXTENSIONS, ekstensi lights/unlit/emissive-strength/clearcoat. Sisa ±80% file (ekstensi
material lain, draco/meshopt/gpu-instancing, interpolant kubik, `GLTFParser` raksasa,
`computeBounds`, `addPrimitiveAttributes`, export) **tidak terlihat di dev**.
Isi penting bagian terbaca: loader glTF 2.0 (.gltf/.glb), pakai ImageBitmapLoader bila bisa
(peringatan GC/disposal di doc); ekstensi bawaan: draco, lights_punctual, anisotropy,
clearcoat, diffuse_roughness, dispersion, emissive_strength, ior, specular, transmission,
iridescence, unlit, volume, mesh_quantization, meshopt (KHR+EXT), texture_basisu,
texture_transform, EXT bump/gpu_instancing/texture_avif/texture_webp; plugin eksternal:
gaussian_splatting, materials_variants, MSFT_texture_dds, animation_pointer, progressive.
API: `load(url,onLoad,onProgress,onError)` (resourcePath dari resourcePath/path/url,
`manager.itemStart` ekstra supaya onLoad manager tidak kepagian, FileLoader arraybuffer
meneruskan priority/cache/path/withCredentials), `setDRACOLoader/setKTX2Loader/
setMeshoptDecoder` (chainable), `register/unregister` plugin callback, `parse` (string /
ArrayBuffer magic `glTF` untuk binary / objek; tolak versi <2; buat GLTFParser; ekstensi
unlit/draco/texture-transform/quantization ditangani switch khusus, sisanya plugin;
unknown required extension hanya `console.warn`), `parseAsync`.
Beda vs lokal: import persis sama, daftar ekstensi sama, plugin yang didaftarkan di
constructor sama, load/parse sama. Tidak ada beda terlihat — tapi itu hanya untuk 1/5 awal.

### objects/MarchingCubes.js (terpotong di tengah `_packSlice`; lokal 1261) — BEDA TERBESAR
Metaball/isosurface: field skalar `size³`, `isolation=80` sebagai ambang, permukaan
dipoligonisasi per sel. API publik sama: constructor `(resolution, material,
enableUvs=false, enableColors=false, maxPolyCount=10000)`, `init`, `addBall(x,y,z,
strength,subtract,colors)`, `addPlaneX/Y/Z`, `setCell/getCell`, `blur(intensity=1)`,
`reset`, `update`.
Tapi implementasi dev **ditulis ulang total** dibanding lokal:
- Lokal: fungsi closure di constructor ("prototype functions kill performance"), geometri
  **non-indexed**, `count` vertex, cache normal+palette O(n³), `boundingSphere` radius 1,
  `init()` mengalokasi ulang buffer geometri dan me-reset `isolation=80`, blur 3×3×3
  naif dari salinan field, update memindai semua sel.
- Dev: method prototype + helper modul (`createDynamicAttribute`, `markAttributeUpdated`,
  `resolveBallColor`, `ensureNormal`, `packWord32`); geometri **indexed** (Uint16/Uint32
  tergantung maxPolyCount) dengan vertex bersama antar segitiga; buffer dialokasi sekali di
  constructor; `enableUvs/enableColors` jadi getter/setter lazy (atribut uv/color dan
  palette baru dibuat saat diaktifkan); `boundingSphere` radius √3; `init(resolusi sama)`
  hanya reset; update memakai **bit-packing 32 sel per word** + buffer 2-slice bergulir
  untuk melewati daerah kosong/penuh dan cache tepi/normal per slice (bukan O(n³));
  upload GPU parsial via `clearUpdateRanges/addUpdateRange`; overflow buffer →
  `console.warn` minta maxPolyCount lebih besar; blur separable 3 pass (X→Y→Z) dengan
  buffer dipakai ulang; `addBall` early-out `strength===0||subtract<=0`, warna hanya untuk
  ball positif, palette berbobot quintic dengan `_paletteWeight`; plane memakai nilai
  precompute `_computePlaneValues`.
- Belum terlihat di dev (di balik potongan): `_polygonizeCell`, tabel `edgeTable/triTable`,
  dan baris export — jadi keberadaan export tabel di dev belum terverifikasi dari halaman ini.
Implikasi: perilaku visual harusnya setara, tapi struktur geometri berubah (indexed) —
kode yang membaca `positionArray/count` mentah atau mengasumsikan non-indexed akan beda.

### postprocessing/EffectComposer.js — BELUM terbaca di dev (429), ringkasan LOKAL saja
Lokal 365 baris: pengelola rantai pass WebGLRenderer. Constructor `(renderer, renderTarget?)`:
buffer read/write = renderTarget + clone, default `HalfFloatType` sebesar
`renderer.getSize()*pixelRatio` (pixelRatio disalin saat konstruksi — ubah pixelRatio
renderer sesudahnya wajib `composer.setPixelRatio`). `addPass/insertPass` langsung
`pass.setSize` ukuran efektif; `removePass`; `render(deltaTime?)` memakai Timer internal
bila delta tak diberi, pass enabled saja, pass enabled terakhir `renderToScreen`,
swap buffer bila `pass.needsSwap`, MaskPass/ClearMaskPass mengaktifkan stencil + copyPass;
`reset/setSize/setPixelRatio/dispose` (dispose hanya 2 render target + copyPass, pass
milik pemanggil). Catatan: buffer tidak multisampled — `antialias:true` renderer tidak
menolong di composer; perlu renderTarget `samples` sendiri atau pass AA.

### postprocessing/RenderPass.js (193 = lokal, penuh)
Pass pertama rantai: render scene+camera jadi "beauty pass". Constructor
`(scene, camera, overrideMaterial=null, clearColor=null, clearAlpha=null)`;
`clear=true`, `clearDepth=false`, `needsSwap=false` (menulis ke readBuffer),
`isRenderPass=true`. `render()` mematikan autoClear sementara, memasang overrideMaterial/
clearColor/clearAlpha sementara lalu memulihkan semuanya, clear manual sesuai
autoClearColor/Depth/Stencil, render ke `renderToScreen ? null : readBuffer`.
Sama persis dengan lokal.

### postprocessing/UnrealBloomPass.js (542 dev vs 541 lokal, penuh)
Bloom gaya Unreal: `constructor(resolution, strength=1, radius, threshold)`,
`needsSwap=false` (hasil di-blend aditif balik ke readBuffer). Alur render: (1) ekstrak
area terang via LuminosityHighPassShader (smoothWidth 0.01) ke renderTargetBright
setengah resolusi HalfFloat; (2) blur Gaussian separable X/Y berantai 5 mip yang makin
kecil, kernel [6,10,14,18,22] (koefisien digabung jadi pasangan tap bilinear,
`KERNEL_PAIRS`); (3) composite 5 mip dengan bobot [1,.8,.6,.4,.2], `lerpBloomFactor`
mencampur faktor vs cerminnya (1.2−f) oleh `radius`, pengali 3.0 kompatibilitas lama,
alpha = max komponen; (4) blend aditif CopyShader premultiplied ke readBuffer/layar.
`bloomTintColors` per mip bisa diwarnai. Doc menegaskan tone mapping renderer harus aktif
(hasil akhir lewat OutputPass).
Beda dev: `dispose()` kini juga `this.materialHighPassFilter.dispose()` — di lokal
material high-pass itu bocor (tidak pernah di-dispose). Selain itu sama, termasuk
`BlurDirectionX/Y` statis dan export.

### postprocessing/OutputPass.js (148 = lokal, penuh)
Pass penutup rantai: tone mapping + konversi color space dari setting renderer, sekali di
akhir (pass yang butuh input sRGB seperti FXAA harus sesudahnya). RawShaderMaterial dari
OutputShader; `render()` mengisi tDiffuse + toneMappingExposure, dan hanya membangun
ulang `defines` (SRGB_TRANSFER, LINEAR/REINHARD/CINEON/ACES_FILMIC/AGX/NEUTRAL/CUSTOM)
bila `renderer.outputColorSpace` atau `renderer.toneMapping` berubah. `isOutputPass=true`,
`dispose()` material + fsQuad. Sama persis dengan lokal.

### controls/OrbitControls.js (terpotong di tengah `_pan`; lokal 1985)
Orbit/dolly/pan menjaga `object.up`; extends Controls. Terbaca: seluruh properti
(target, cursor, min/maxDistance, min/maxZoom, min/maxTargetRadius, min/maxPolar/Azimuth,
damping 0.05, zoom/rotate/pan speed, keyRotate/keyPanSpeed, screenSpacePanning,
zoomToCursor, autoRotate 2.0, keys/mouseButtons/touches), connect/disconnect/dispose,
getPolar/AzimuthalAngle, getDistance, listenToKeyEvents/stopListenToKeyEvents,
saveState/reset, API programatik `pan/dollyIn/dollyOut/rotateLeft/rotateUp` (sudah ada
juga di lokal), `update(deltaTime)` penuh (spherical + clamp azimuth/polar, target
di-clamp ke bola cursor, zoomToCursor perspektif/ortho dengan batas tilt 70°,
event change hanya bila gerak > EPS), `_getAutoRotationAngle` (deltaTime = bebas
frame-rate), `_getZoomScale`, `_rotateLeft/Up`, `_panLeft/Up`, awal `_pan`.
Belum terlihat di dev: sisa `_pan`, `_dollyIn/Out`, dan semua handler pointer/mouse/
touch/keyboard/contextmenu di ekor file.
Beda dev yang terlihat: (1) `cursorStyle` default kini `''` dengan tipe `(''|'grab')`,
setter non-grab mengosongkan `style.cursor` (lokal: `'auto'`), dan disconnect hanya
mengosongkan cursor bila sedang grab — jadi cursor CSS dari aplikasi tidak ditimpa.
(2) Listener `contextmenu` hilang dari `connect`/`disconnect` dan binding
`_onContextMenu` tidak ada di constructor dev (lokal memasangnya untuk preventDefault
klik kanan) — apakah pindah ke class dasar Controls atau memang dilepas, belum bisa
dipastikan dari file ini saja; handler ekornya pun terpotong.

### utils/BufferGeometryUtils.js (terpotong di tengah `computeMorphedAttributes`; lokal 1523)
Modul fungsi (import `* as BufferGeometryUtils`). Terbaca penuh: `computeMikkTSpaceTangents`
(tangent konsisten untuk normal map, de-index bila perlu, negateSign untuk glTF, tangent
terkuantisasi mengikuti normal Int8/Int16), `mergeGeometries` (semua harus indexed atau
semua tidak, atribut/morph/morphTargetsRelative harus kompatibel, `useGroups` untuk
multi-material, gagal = `console.error` + return null), `mergeAttributes`,
`deepCloneAttribute`, `interleaveAttributes`, `deinterleaveAttribute/Geometry`,
`estimateBytesUsed`, `mergeVertices`, `toTrianglesDrawMode` (fan/strip → triangles,
in-place, clearGroups), awal `computeMorphedAttributes` (posisi/normal hasil morph+skin
untuk decal/raycast). Belum terlihat di dev: sisa computeMorphedAttributes, `mergeGroups`,
`toCreasedNormals`, `remapAttribute`, daftar export.
Beda dev yang terlihat:
- Import baru: `FloatType`, `Uint16BufferAttribute`, `Uint32BufferAttribute`, `Vector4`.
- `mergeAttributes`: atribut interleaved kini dihitung gpuType-nya `FloatType`
  (lokal membaca `attribute.gpuType` yang untuk interleaved tidak terdefinisi, bisa gagal
  merge campuran) — merge campuran interleaved/non-interleaved lebih benar.
- `deepCloneAttribute`: cek `isInstancedInterleavedBufferAttribute` dihapus, tinggal
  `isInterleavedBufferAttribute`.
- `mergeVertices` **ditulis ulang**: lokal membangun hash string per vertex; dev
  mengkuantisasi semua atribut ke Float64Array lalu deduplikasi hash-table open-addressing
  (FNV-style + avalanche), NaN dipetakan 0.5, hasil index typed Uint16/Uint32 sesuai
  jumlah vertex. Semantik tolerance sama, jauh lebih cepat untuk geometri besar.
- `computeMorphedAttributes` menambah `_direction = new Vector4()` (belum terlihat
  pemakaiannya karena terpotong).

### utils/SkeletonUtils.js — BELUM terbaca di dev (429), ringkasan LOKAL saja
Lokal 496 baris, export hanya `retarget, retargetClip, clone`.
- `clone(source)`: clone hierarki yang benar untuk SkinnedMesh — tulang ikut ter-clone dan
  skeleton hasil clone di-bind ulang ke tulang clone (geometry/material tetap referensi
  bersama). Syarat: tulang harus descendant objek yang di-clone. Ini yang dipakai
  GLTFLoader dan wajib untuk menduplikasi karakter ber-skin (clone biasa merusak ikatan).
- `retarget(target, source, options)`: pindahkan pose skeleton sumber ke target per nama
  tulang (options: names/getBoneName, hip='hip', hipInfluence, scale, preserveBoneMatrix/
  Positions, useTargetMatrix, localOffsets, hipPosition).
- `retargetClip(target, source, clip, options)`: bake animasi sumber jadi AnimationClip
  baru untuk target dengan sampling per frame (fps ditebak dari track terpanjang bila tak
  diberi, trim, useFirstFramePosition); hanya tulang hip yang dapat track posisi, sisanya
  quaternion `.bones[nama]`.

### environments/RoomEnvironment.js (187 dev vs 185 lokal, penuh)
Scene ruangan siap PMREM untuk IBL: `pmremGenerator.fromScene(new RoomEnvironment())`
lalu `scene.environment = texture`. Isi: kotak BackSide besar, 6 box InstancedMesh,
PointLight utama intensity 900 (distance 28, decay 2), 6 "area light" berupa box emissive
MeshLambertMaterial hitam dengan emissiveIntensity 17–100 (trik emissive-only, lihat
#31348), posisi scene y=−3.5. `dispose()` men-traverse dan men-dispose geometry/material
unik (Set).
Beda dev: `dispose()` kini memanggil `super.dispose()` dulu (+2 baris) — konsisten dengan
Object3D.dispose() baru di core. Selebihnya identik, termasuk semua angka posisi/skala.

## Temuan terpenting buat film kita

1. **MarchingCubes dev ditulis ulang** — indexed + bit-packed + upload parsial. Kalau
   nanti upgrade dan memakai metaball (lendir/blob horor), jangan pegang asumsi
   non-indexed/`count`; API publiknya tetap sama dan harusnya lebih cepat di CPU.
2. **mergeVertices dev jauh lebih efisien** (hash table, bukan string) dan mergeAttributes
   lebih benar untuk interleaved — relevan untuk menggabung set desa/prop jadi sedikit
   draw call. Di lokal 0.187.0 mergeVertices geometri besar bisa lambat; pertimbangkan
   tolerance dan ukuran saat memakainya sekarang.
3. **Rantai postprocessing baku**: RenderPass → UnrealBloomPass → OutputPass.
   RenderPass needsSwap=false, bloom blend balik ke readBuffer, OutputPass menerapkan
   tone mapping+sRGB sekali di akhir. Bloom threshold bekerja di ruang linear HDR
   (HalfFloat) — lampu/emissive >1 yang menyala, bukan warna LDR. Di lokal,
   `bloomPass.dispose()` membocorkan material high-pass (diperbaiki di dev).
4. **EffectComposer (lokal)**: pixelRatio disalin saat konstruksi dan buffer tidak
   multisampled — dua sumber bug klasik (gambar buram/aliasing) saat resize atau ganti
   pixelRatio. Dev-nya belum terverifikasi (429).
5. **RoomEnvironment + PMREM** adalah jalur IBL yang dipertahankan (sejalan temuan
   LightProbe mati di batch 4); dev menambah `super.dispose()`, panggil dispose setelah
   PMREM dibuat.
6. **OrbitControls dev tidak lagi menimpa cursor CSS** dan listener contextmenu-nya
   hilang dari file ini — kalau upgrade, uji klik kanan (pan) tidak memunculkan menu
   konteks di aplikasi kita.
7. **GLTFLoader bagian terbaca tidak berubah**; tapi 80% file (parser) belum terverifikasi
   di dev, jadi jangan klaim loader identik secara keseluruhan.
8. **SkeletonUtils.clone wajib** untuk duplikasi karakter glTF ber-skin; retargetClip
   untuk memindahkan animasi antar rig. Dev-nya belum terverifikasi (429).

## Celah yang harus ditutup batch susulan
- EffectComposer.js dan SkeletonUtils.js di dev (kena 429, tidak diulang sesuai aturan).
  Buka satu per satu, jangan paralel, beri jeda.
- Ekor file >1000 baris tidak bisa dibaca lewat ekstraksi blob ini (gutter mentok 1000,
  teks berhenti di tengah fungsi): GLTFLoader (±80% sisa), MarchingCubes
  (`_polygonizeCell`, edge/triTable, export), OrbitControls (sisa `_pan`, dolly, handler
  input), BufferGeometryUtils (sisa computeMorphedAttributes, mergeGroups,
  toCreasedNormals, remapAttribute, export). Total baris dev keempatnya tidak diketahui
  dari metode ini.
