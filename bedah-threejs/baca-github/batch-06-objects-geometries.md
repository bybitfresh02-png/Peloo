# Batch 6 — src/objects + src/geometries (mrdoob/three.js branch dev)

Tanggal baca: 2026-12-21 (WIB). Metode: hanya `browser.open` halaman tree/blob GitHub, satu per satu. Tidak clone, tidak instal, tidak menjalankan script repo. Pembanding lokal: three 0.187.0 di `~/workspace/motion_video/practice/exporter/node_modules/three/src/`.

Catatan kejujuran bacaan:
- "Baris GitHub" = nomor terakhir di gutter halaman blob. "Penuh" = sampai `export { ... }` terlihat. Ekstraksi teks menyisipkan baris kosong, jadi nomor baris hasil ekstraksi lebih besar dari baris sumber; yang dipakai di sini baris sumber.
- Daftar file dev sama persis dengan lokal: objects 14 file, geometries 22 file. Tidak ada file baru/hilang di kedua folder.
- Satu-satunya yang TERPOTONG: `BatchedMesh.js` — render blob berhenti di baris sumber 1000 (tengah method `optimize()`), jadi total baris dev dan isi sesudahnya tidak terbaca. Semua file lain terbaca penuh.
- Sempat kena rate-limit 429 dari layanan browser beberapa kali; ditunggu lalu dilanjutkan sampai semua file terbuka.

## src/objects (14 file, dibaca dalam)

### Mesh.js — GitHub 562 baris, PENUH — lokal 516 (+46)
- Inti: `class Mesh extends Object3D`, konstruktor `(geometry = new BufferGeometry(), material = new MeshBasicMaterial())`; `isMesh`, `type='Mesh'`, `geometry`, `material` (boleh array), `morphTargetDictionary/Influences` (undefined sampai morph terdeteksi), `count = 1` (instancing WebGPU saja), lalu `updateMorphTargets()`.
- Method: `copy` (morph di-slice/Object.assign, material array di-slice, geometry & count disalin), `updateMorphTargets`, `getVertexPosition(index, target)`, `getVertexAttribute(name, index, target)`, `intersectsFrustum(frustum)` (delegasi `frustum.intersectsObject`), `raycast` + `_computeIntersections` (indexed/non-indexed × material tunggal/array per group, hormati drawRange), helper `checkIntersection` (hormati `material.side` Front/Back/Double) dan `checkGeometryIntersection` (barycoord, interpolasi uv/uv1/normal, flip normal bila searah ray, `face {a,b,c,normal,materialIndex}`).
- Raycast: uji boundingSphere dunia dulu (dengan recast near/far), lalu boundingBox lokal bila ada, baru per segitiga. Scratch object module-level semua `/*@__PURE__*/`.
- Beda vs lokal 0.187.0: API BARU `getVertexAttribute(name, index, target)` — generalisasi `getVertexPosition` (yang kini delegasi ke `'position'`) untuk atribut apa pun (Vector2/3/4) dengan morph diterapkan; `_morphA`/`_tempA` naik dari Vector3 ke Vector4. Interpolasi uv/uv1/normal di raycast kini lewat `getVertexAttribute` (jadi morph ikut terhitung), lokal masih `Triangle.getInterpolatedAttribute` mentah. Ini perubahan fungsional terbesar di objects selain LOD.

### SkinnedMesh.js — GitHub 384 baris, PENUH — lokal 370 (+14)
- `extends Mesh`, konstruktor `(geometry, material)` tanpa default. Field: `isSkinnedMesh`, `bindMode = AttachedBindMode`, `bindMatrix`, `bindMatrixInverse`, `boundingBox = null`, `boundingSphere = null` (di mesh, bukan geometry, karena berubah saat animasi).
- Method: `computeBoundingBox/Sphere` (loop semua vertex via `getVertexPosition`, harus dipanggil ulang per frame bila dianimasikan; sphere otomatis dihitung engine sekali), `copy`, `raycast` (sphere/box milik mesh + `_computeIntersections` warisan), `getVertexAttribute` (override), `bind(skeleton, bindMatrix?)` (tanpa bindMatrix: updateMatrixWorld + `skeleton.calculateInverses()` + pakai matrixWorld), `pose()`, `normalizeSkinWeights()` (skala 1/manhattanLength, Infinity → (1,0,0,0)), `updateMatrixWorld` (Attached: bindMatrixInverse dari matrixWorld; Detached: dari bindMatrix; lain: warn), `applyBoneTransform(index, target)` (4 bone, bindMatrix → boneInverse → bone.matrixWorld → bindMatrixInverse; w dipertahankan untuk Vector4 arah).
- Beda vs lokal: override lama `getVertexPosition` diganti `getVertexAttribute(name, index, target)` — posisi di-skinning penuh, `normal`/`tangent` di-skinning sebagai arah (w=0 via scratch `_direction` Vector4 baru). Selaras dengan API baru Mesh di atas; raycast normal kini ikut ter-skinning.

### Bone.js — GitHub 41 baris, PENUH — lokal 41 (sama)
- `extends Object3D`, konstruktor tanpa argumen, hanya `isBone = true` + `type = 'Bone'`. Semua perilaku transform warisan Object3D; hierarki bone dibangun dengan `add()` biasa. Tidak ada beda teramati vs lokal.

### Skeleton.js — GitHub 414 baris, PENUH — lokal 409 (+5)
- Kelas polos (bukan Object3D). Konstruktor `(bones = [], boneInverses = [])`: `uuid`, `bones` di-slice, `boneInverses`, `boneMatrices`/`previousBoneMatrices` (Float32Array|null, previous untuk velocity), `boneTexture`/`previousBoneTexture` (DataTexture|null), lalu `init()`.
- Method: `init` (alokasi boneMatrices bones×16; inverses kosong → `calculateInverses()`; jumlah tak cocok → warn + inverses identitas), `calculateInverses` (invert matrixWorld tiap bone), `pose` (pulihkan bind pose: matrixWorld dari inverse, lalu matrix lokal + decompose), `update` (offset = bone.matrixWorld × boneInverse, flatten ke boneMatrices, tandai texture needsUpdate; dipanggil renderer), `clone` (bones & inverses yang sama, bukan salinan dalam), `computeBoneTexture` (layout 1 matriks = 4 piksel RGBA float, ukuran tekstur pangkat-terdekat kelipatan 4), `getBoneByName`, `dispose` (kedua texture), `fromJSON(json, bonesByUuid)` (bone hilang → warn + Bone kosong), `toJSON` (metadata version 4.7).
- Beda vs lokal: set method & field sama (previousBone* sudah ada di lokal); selisih +5 baris kecil, tidak teridentifikasi API baru — kemungkinan dokumentasi/format (mis. tipe parameter `fromJSON` kini `Object<string, Bone>`).

### InstancedMesh.js — GitHub 436 baris, PENUH — lokal 419 (+17)
- `extends Mesh`, konstruktor `(geometry, material, count)`. Field: `isInstancedMesh`, `instanceMatrix` (InstancedBufferAttribute count×16, diisi identitas semua), `instanceColor = null` (lazy), `morphTexture = null`, `previousMorphTexture = null`, `count` (boleh diturunkan runtime, tak boleh melebihi konstruktor), `boundingBox/Sphere = null`.
- Method: `computeBoundingBox/Sphere` (union bound geometry × tiap instance), `copy`, `getColorAt` (null → putih), `getMatrixAt`, `getMorphAt`/`setMorphAt` (DataTexture RedFormat/FloatType, kolom pertama = morphBaseInfluence = 1 bila morphTargetsRelative, else 1 − Σinfluences), `raycast` (sphere keseluruhan, lalu mesh scratch per instance, hasil ditandai `instanceId`), `setColorAt` (lazy alokasi fill 1), `setMatrixAt`, `updateMorphTargets()` sengaja kosong (morph per-instance lewat texture), `dispose` (instanceMatrix/Color, morphTexture, previousMorphTexture; panggil super).
- Beda vs lokal: field BARU `previousMorphTexture` (frame sebelumnya, untuk velocity/motion vector) + dispose-nya. Sisanya sama.

### BatchedMesh.js — GitHub TERPOTONG di baris sumber 1000 — lokal 1827
- Yang terbaca (baris 1–1000): helper `ascIdSort/sortOpaque/sortTransparent`, kelas internal `MultiDrawRenderList` (pool item {start,count,z,index}), `copyAttributeData` (jalur cepat typed-array vs per-komponen untuk interleaved/beda tipe), `copyArrayContents`.
- `class BatchedMesh extends Mesh`, konstruktor `(maxInstanceCount, maxVertexCount, maxIndexCount = maxVertexCount * 2, material)`. Field publik: `isBatchedMesh`, `perObjectFrustumCulled = true`, `sortObjects = true` (opaque depan→belakang, transparan sebaliknya), `boundingBox/Sphere = null`, `customSort = null`. Internal: `_instanceInfo/_geometryInfo`, id bebas sebagai min-heap (`_availableInstanceIds/_availableGeometryIds` dari utils), `_nextIndexStart/_nextVertexStart/_geometryCount`, flag `_visibilityChanged/_geometryInitialized`, buffer multi-draw + merged-draw (draw berurutan se-range digabung untuk instanced draw), `_matricesTexture/_colorsTexture` (DataTexture), `_indirectTexture`, `_indirectTextures[]`, `_previousMatricesTexture`.
- Getter: `maxInstanceCount`, `instanceCount`, `unusedVertexCount`, `unusedIndexCount`. Method terbaca: `_getIndirectTexture(callDepth)`, `_createIndirectTexture` (RedIntegerFormat/UnsignedIntType), `_initMatricesTexture` (RGBA float, 1 matriks = 4 piksel), `_initColorsTexture` (fill putih, colorSpace working), `_initializeGeometry` (layout dari geometry pertama; index Uint16/32 tergantung maxVertexCount > 65535), `_validateGeometry` (index & atribut harus konsisten, throw bila tidak), `validateInstanceId/validateGeometryId` (throw), `setCustomSort`, `computeBoundingBox/Sphere` (union per instance aktif), `addInstance(geometryId)` (pakai ulang id bebas via min-heap, reset matriks identitas + warna putih), `addGeometry(geometry, reservedVertexCount = -1, reservedIndexCount = -1)`, `setGeometryAt` (salin atribut+index dengan offset vertexStart, sisa reserved di-nol-kan, `addUpdateRange`), `deleteGeometry` (ikut menghapus instance-nya), `deleteInstance`, `optimize()` (repack, TERPOTONG di tengah).
- Beda vs lokal (dari bagian terbaca): indirect texture kini dibuat di konstruktor via `_createIndirectTexture()` dan ada `_indirectTextures[]` + `_getIndirectTexture(callDepth)` untuk nested render WebGPU (draw order render luar baru dieksekusi saat pass submit); lokal `_indirectTexture = null` + `_initIndirectTexture()` dan tidak punya array nested itu. Total baris dev & isi sesudah baris 1000 (sisa optimize, get/setMatrixAt/ColorAt/VisibleAt, raycast, onBeforeRender culling/sort, dispose, copy) TIDAK terbaca — jangan dianggap sama dengan lokal.

### Line.js — GitHub 361 baris, PENUH — lokal 361 (sama)
- `extends Object3D`, konstruktor `(geometry = new BufferGeometry(), material = new LineBasicMaterial())`; `isLine`, geometry/material, morph dictionary/influences seperti Mesh.
- Method: `copy`, `computeLineDistances` (kumulatif per vertex, hanya non-indexed, hasil atribut `lineDistance`; untuk garis putus-putus), `intersectsFrustum`, `raycast` (threshold `raycaster.params.Line.threshold` diskala maxScale, step 2 bila isLineSegments, segmen penutup ekstra bila isLineLoop — jadi logika loop/segments hidup di sini), `updateMorphTargets`, helper `checkIntersection` (distanceSqToSegment). Tidak ada beda teramati vs lokal.

### LineLoop.js — GitHub 37 baris, PENUH — lokal 37 (sama)
- `extends Line`, konstruktor `(geometry, material)` diteruskan; hanya menambah `isLineLoop = true`, `type = 'LineLoop'`. Penutupan loop ditangani raycast Line + mode render. Sama dengan lokal.

### LineSegments.js — GitHub 74 baris, PENUH — lokal 74 (sama)
- `extends Line`, `isLineSegments = true`; override `computeLineDistances` versi pasangan vertex (jarak per segmen, kumulatif antar segmen), hanya non-indexed. Sama dengan lokal.

### Points.js — GitHub 260 baris, PENUH — lokal 260 (sama)
- `extends Object3D`, konstruktor `(geometry = new BufferGeometry(), material = new PointsMaterial())`; `isPoints`, morph dictionary/influences.
- Method: `copy`, `intersectsFrustum`, `raycast` (threshold `raycaster.params.Points.threshold`, sphere diperbesar threshold, uji per titik indexed/non-indexed hormati drawRange, hasil berisi distanceToRay + index), `updateMorphTargets`, helper `testPoint`. Sama dengan lokal.

### Sprite.js — GitHub 270 baris, PENUH — lokal 267 (+3)
- `extends Object3D`, konstruktor `(material = new SpriteMaterial())`. Geometry quad bersama module-level (interleaved position+uv, index 0,1,2,0,2,3) dibuat sekali; `center = Vector2(0.5, 0.5)`, `count = 1` (WebGPU). Sprite tidak cast shadow.
- Method: `intersectsFrustum` (`frustum.intersectsSprite`), `raycast` (wajib `raycaster.camera`, error bila null; hormati sizeAttenuation + rotasi material + center, uji dua segitiga di ruang kamera lalu ke dunia, hasil berisi uv), `copy`, `toJSON`, helper `transformVertex`.
- Beda vs lokal: `count` kini ikut disalin di `copy` dan ditulis di `toJSON` (lokal punya field-nya tapi tidak menyalin/men-serialize).

### LOD.js — GitHub 387 baris, PENUH — lokal 329 (+58)
- `extends Object3D`, konstruktor tanpa argumen: `isLOD`, `_currentLevel = 0`, `_transitionProgress = 0`, `levels` (array {object, distance, hysteresis} via defineProperties, enumerable), `autoUpdate = true`, `transition = false`.
- Method: `copy` (clone tiap level), `addLevel(object, distance = 0, hysteresis = 0)` (sisip terurut jarak, distance di-abs), `removeLevel(distance)`, `getCurrentLevel()`, `getTransitionProgress()`, `getObjectForDistance(distance)`, `raycast` (delegasi ke level aktif menurut jarak ray), `update(camera)` (jarak/zoom; hysteresis menggeser ambang level yang sedang visible), `toJSON` (autoUpdate, transition, levels uuid+jarak+hysteresis).
- Beda vs lokal: fitur BARU crossfade `transition` — hysteresis level berikutnya menjadi pita sebelum jaraknya tempat level itu fade-in sementara level sebelumnya fade-out (keduanya visible, material mem-blend via `lodTransition`/`lodDither` di sisi shader), `_transitionProgress` 0..1 + `getTransitionProgress()`, dan hysteresis lama hanya berlaku bila `transition === false`. Lokal hanya switching keras. Ini perubahan perilaku terbesar di batch ini.

### Group.js — GitHub 41 baris, PENUH — lokal 41 (sama)
- `extends Object3D`, hanya `isGroup = true` + `type = 'Group'`; murni penanda semantik scene graph. Sama dengan lokal.

### ClippingGroup.js — GitHub 68 baris, PENUH — lokal 68 (sama)
- `extends Group`, khusus WebGPURenderer: `isClippingGroup`, `clippingPlanes = []`, `enabled = true`, `clipIntersection = false`, `clipShadows = false`. Clipping di-encode ke scene graph (semua descendant kena), menggantikan clipping global renderer/material. Sama dengan lokal.

## src/geometries (22 file, ringkas — semua PENUH)

Pola umum (kecuali disebut lain): `extends BufferGeometry`, simpan `this.parameters`, atribut position/normal/uv (+index), `copy(source)` menyalin parameters, `static fromJSON(data)` merekonstruksi dari parameters.

| File | Baris GitHub | Lokal | Konstruktor (default) | Catatan / beda vs lokal |
|---|---|---|---|---|
| BoxGeometry.js | 219 | 219 | width=1, height=1, depth=1, widthSegments=1, heightSegments=1, depthSegments=1 | 6 sisi via buildPlane, 6 group materialIndex 0–5. Sama. |
| CapsuleGeometry.js | 218 | 218 | radius=1, height=1, capSegments=4, radialSegments=8, heightSegments=1 | Profil bottom cap/tengah/top cap satu lathe; v dari panjang busur; uOffset di kutub. Sama. |
| CircleGeometry.js | 142 | 142 | radius=1, segments=32, thetaStart=0, thetaLength=2π | Kipas segitiga dari titik pusat, normal +Z. Sama. |
| ConeGeometry.js | 70 | 70 | radius=1, height=1, radialSegments=32, heightSegments=1, openEnded=false, thetaStart=0, thetaLength=2π | `extends CylinderGeometry`, super(0, radius, ...). Sama. |
| CylinderGeometry.js | 333 | 333 | radiusTop=1, radiusBottom=1, height=1, radialSegments=32, heightSegments=1, openEnded=false, thetaStart=0, thetaLength=2π | generateTorso (group 0) + generateCap atas/bawah (group 1/2); segitiga degenerat di ujung radius 0 dilewati. Sama. |
| DodecahedronGeometry.js | 99 | 99 | radius=1, detail=0 | `extends PolyhedronGeometry`, 20 vertex φ, 36 index. Sama. |
| EdgesGeometry.js | 182 | 182 | geometry=null, thresholdAngle=1 | Hash vertex presisi 4 desimal, edge disimpan bila sudut normal > threshold; tanpa fromJSON (tidak bisa serialize). Sama. |
| ExtrudeGeometry.js | 911 | 910 | shapes=Shape kotak 1×1, options={} | Options: curveSegments=12, steps=1, depth=1, bevelEnabled=true, bevelThickness=0.2, bevelSize=bevelThickness−0.1, bevelOffset=0, bevelSegments=3, extrudePath, UVGenerator. Triangulasi ShapeUtils, lid group 0 / side group 1, mergeOverlappingPoints, toJSON/fromJSON khusus (extrudePath via Curves). +1 baris, tidak ada API baru teramati. |
| Geometries.js | 21 | 21 | — | Barrel `export *` 21 file geometry. Sama. |
| IcosahedronGeometry.js | 75 | 75 | radius=1, detail=0 | Polyhedron, 12 vertex, 20 muka. Sama. |
| LatheGeometry.js | 232 | 232 | points=[(0,−0.5),(0.5,0),(0,0.5)], segments=12, phiStart=0, phiLength=2π | Putar profil Vector2 keliling Y; normal meridian dihitung awal; phiLength di-clamp 0..2π. Sama. |
| OctahedronGeometry.js | 70 | 70 | radius=1, detail=0 | Polyhedron, 6 vertex, 8 muka. Sama. |
| PlaneGeometry.js | 133 | 133 | width=1, height=1, widthSegments=1, heightSegments=1 | Grid XY normal +Z. Sama. |
| PolyhedronGeometry.js | 348 | 348 | vertices=[], indices=[], radius=1, detail=0 | Subdivide muka, proyeksi ke sphere radius, UV azimuth/inclination + koreksi seam; non-indexed; detail 0 flat normals, >0 smooth. Sama. |
| RingGeometry.js | 165 | 165 | innerRadius=0.5, outerRadius=1, thetaSegments=32, phiSegments=1, thetaStart=0, thetaLength=2π | Cincin 2D normal +Z, uv dari posisi/outerRadius. Sama. |
| ShapeGeometry.js | 235 | 233 | shapes=Shape segitiga, curveSegments=12 | Triangulasi shape+holes, group per shape (multi-material), uv = koordinat dunia, toJSON/fromJSON khusus. +2 baris dokumentasi curveSegments. |
| SphereGeometry.js | 180 | 180 | radius=1, widthSegments=32, heightSegments=16, phiStart=0, phiLength=2π, thetaStart=0, thetaLength=π | Grid lat-long, uOffset kutub, segitiga kutub dilewati. Sama. |
| TetrahedronGeometry.js | 67 | 67 | radius=1, detail=0 | Polyhedron, 4 vertex, 4 muka. Sama. |
| TorusGeometry.js | 162 | 161 | radius=1, tube=0.4, radialSegments=12, tubularSegments=48, arc=2π, thetaStart=0, thetaLength=2π | thetaStart/Length = sapuan penampang tabung (sudah ada di lokal). +1 baris (trailing comma parameters). |
| TorusKnotGeometry.js | 206 | 206 | radius=1, tube=0.4, tubularSegments=64, radialSegments=8, p=2, q=3 | Kurva knot + basis ortonormal per segmen. Sama. |
| TubeGeometry.js | 282 | 253 | path=QuadraticBezierCurve3, tubularSegments=64, radius=1, radialSegments=8, closed=false | Frenet frames; `tangents/normals/binormals` publik readonly; toJSON/fromJSON path via Curves (hanya kurva bawaan). +29 baris, hampir semua JSDoc ketiga field frame itu. |
| WireframeGeometry.js | 179 | 179 | geometry=null | Semua edge unik (Set hash dua arah), hormati groups; tanpa fromJSON. Sama. |

## Kesimpulan beda dev vs lokal 0.187.0

1. LOD crossfade (`transition`, `getTransitionProgress`) — fitur baru, +58 baris.
2. `Mesh.getVertexAttribute` + override SkinnedMesh (normal/tangent ikut morph+skinning, raycast lebih akurat) — +46/+14 baris.
3. BatchedMesh: indirect texture per call-depth untuk nested render WebGPU (bagian sesudah baris 1000 belum terbaca).
4. InstancedMesh `previousMorphTexture` dan Sprite `count` di copy/toJSON — dukungan velocity/serialisasi.
5. Geometries praktis identik; selisih hanya dokumentasi (Tube +29, Shape +2, Extrude/Torus +1).
