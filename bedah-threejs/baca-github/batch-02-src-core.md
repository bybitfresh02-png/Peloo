# Batch GitHub 2 — src/core (mrdoob/three.js, branch dev)

Tanggal: 2026-12-21. Metode: `browser.open` halaman blob GitHub
`https://github.com/mrdoob/three.js/blob/dev/src/core/<File>.js` satu per satu.
Tanpa clone, tanpa instal, tanpa menjalankan script repo.

## Enumerasi folder

Halaman https://github.com/mrdoob/three.js/tree/dev/src/core dibuka dan
menampilkan 18 file: BufferAttribute.js, BufferGeometry.js, Clock.js,
EventDispatcher.js (sudah batch 1, 131 baris penuh), GLBufferAttribute.js,
InstancedBufferAttribute.js, InstancedBufferGeometry.js,
InstancedInterleavedBuffer.js, InterleavedBuffer.js,
InterleavedBufferAttribute.js, Layers.js, Object3D.js, Raycaster.js,
RenderTarget.js, RenderTarget3D.js, Timer.js, Uniform.js, UniformsGroup.js.
Tidak ada subfolder. Batch ini membuka 17 file sisanya satu per satu.

Perbandingan lokal: salinan 0.187.0 di
`~/workspace/motion_video/practice/exporter/node_modules/three/src/core/`
punya daftar 18 file yang sama persis. Jumlah baris lokal dipakai hanya
sebagai pembanding; isi yang dicatat di bawah berasal dari halaman GitHub.

Catatan status: "penuh" = halaman GitHub menampilkan sampai akhir file
(export/penutup terlihat). "TERPOTONG" = render halaman berhenti sebelum
akhir; sisa belum terbaca dan tidak diklaim tuntas.

## File yang dibuka satu per satu

### 1. Clock.js — terbaca penuh (135 baris; lokal 135)
- **Deprecated sejak r183**: konstruktor memanggil `warn('Clock: This
  module has been deprecated. Please use THREE.Timer instead.')`.
  Ini temuan praktis: kode animasi baru jangan pakai Clock lagi.
- API lama: autoStart, startTime/oldTime/elapsedTime/running,
  start/stop/getElapsedTime/getDelta berbasis performance.now();
  getDelta pertama saat autoStart mengembalikan 0.
- Kepakai: memahami kenapa contoh lama masih jalan tapi memunculkan
  peringatan; migrasi ke Timer (di bawah).

### 2. Layers.js — terbaca penuh (121 baris; lokal 121)
- Bitmask 32 layer (0–31), default mask layer 0 saja.
- set/enable/enableAll/toggle/disable/disableAll/test/isEnabled,
  semua operasi bit (`1 << layer`, mask 0xffffffff untuk semua).
- Kepakai buat animasi/karakter: pisahkan objek yang hanya dilihat
  kamera tertentu / raycaster tertentu (mis. helper tak ikut render
  utama, cahaya khusus karakter, objek jump-scare yang hanya aktif
  di layer tertentu). Objek dan kamera harus berbagi layer agar terlihat.

### 3. Timer.js — terbaca penuh (184 baris; lokal 184)
- Pengganti Clock, desain beda: `update(timestamp?)` dipanggil sekali
  per langkah simulasi, lalu getDelta()/getElapsed() boleh dipanggil
  berkali-kali dengan nilai sama (Clock berubah tiap panggilan).
- `connect(document)` memakai Page Visibility API: saat tab hidden
  delta = 0 dan saat kembali visible `reset()` — mencegah lonjakan
  dt besar. disconnect()/dispose() melepas listener.
- setTimescale/getTimescale: skala delta (slow-motion/fast-forward
  tanpa mengubah rumus gerak). reset() menyelaraskan waktu kini.
- Kepakai: loop render deterministik pengguna — panggil
  `timer.update(t*1000)` atau tanpa argumen sekali per frame, ambil
  dt yang stabil untuk damp/spring; timescale untuk slow-mo jump scare.

### 4. Uniform.js — terbaca penuh (46 baris; lokal 46)
- Pembungkus nilai uniform shader: hanya `value` + clone() yang
  meng-clone value bila punya method clone.
- Hanya untuk ShaderMaterial/WebGLRenderer (bukan WebGPU/TSL).
- Kepakai: `uniforms: { uTime: new Uniform(0) }` setara `{value:0}`;
  clone aman saat material di-clone (Vector/Color tidak berbagi referensi).

### 5. InstancedBufferAttribute.js — terbaca penuh (68 baris; lokal 68)
- Extends BufferAttribute; tambahan hanya isInstancedBufferAttribute
  dan meshPerAttribute (default 1; nilai 2 = satu nilai dipakai dua
  instance berurutan), plus copy/toJSON yang ikut menyalinnya.
- Kepakai: atribut per-instance untuk kerumunan/partikel karakter
  (seed, warna, fase gerak) yang digerakkan di shader dari uTime,
  satu draw call — pola di threejs-advanced bagian instancing.

### 6. InstancedBufferGeometry.js — terbaca penuh (60 baris; lokal 60)
- Extends BufferGeometry; isInstancedBufferGeometry, type,
  instanceCount default Infinity (renderer menentukan dari atribut
  instanced terkecil), copy/toJSON.
- Kepakai: geometry mentah instanced tanpa InstancedMesh, mis.
  rumput/pohon desa chibi ribuan dalam satu draw call.

### 7. InstancedInterleavedBuffer.js — terbaca penuh (74 baris; lokal 74)
- Extends InterleavedBuffer; meshPerAttribute + flag, copy/clone/toJSON.
- Kepakai: data per-instance yang di-interleave (posisi+skala+rotasi
  dalam satu buffer) agar cache GPU ramah untuk instance sangat banyak.

### 8. RenderTarget3D.js — terbaca penuh (52 baris; lokal 52)
- Extends RenderTarget; menambah depth, mengganti semua attachment
  textures dengan Data3DTexture (isRenderTargetTexture, renderTarget
  menunjuk balik), lalu _setTextureOptions(options).
- Kepakai: volume rendering / LUT 3D / simulasi volumetrik kabut
  horor — niche, tapi jalurnya resmi ada di core.

### 9. UniformsGroup.js — terbaca penuh (185 baris; lokal 184)
- Extends EventDispatcher; mengelompokkan banyak Uniform menjadi satu
  UBO (uniform buffer object) di WebGLRenderer/ShaderMaterial.
- id unik via counter modul, name harus sama dengan nama uniform block
  di shader, usage default StaticDrawUsage, uniforms array.
- add/remove/setName/setUsage/dispose (dispatch event 'dispose'),
  copy meng-clone tiap uniform (termasuk uniform berupa array), clone.
- Kepakai: shader kustom berat (kabut horor, air) dengan banyak uniform
  yang jarang berubah — satu UBO lebih murah daripada uniform lepas.
- Selisih vs lokal: GitHub 185 baris, lokal 184 (satu baris lebih;
  isi yang terlihat sama keluarga, tidak dicocokkan baris demi baris).

### 10. GLBufferAttribute.js — GAGAL dibuka (429)
- Permintaan halaman blob file ini ditolak upstream dengan status 429
  (rate limit) setelah 3 percobaan tool. Sesuai aturan, permintaan yang
  sama tidak diulang di batch ini. Isinya BELUM terbaca dari GitHub;
  tidak dikarang. Lokal 0.187.0: 171 baris (hanya angka pembanding).
- Antrean ulang: buka lagi di batch berikutnya saat rate limit reda.

### 11. Raycaster.js — terbaca penuh (272 baris; lokal 272)
- ray (Ray), near 0, far Infinity, camera (untuk sprite/billboard),
  layers sendiri, params threshold Line/Points = 1 satuan dunia.
- set(origin, direction ternormalisasi); setFromCamera menangani
  Perspective (unproject z=0.5) dan Orthographic (origin di bidang
  kamera, arah -Z dunia), kamera lain error; setFromXRController
  mengambil origin/arah dari matrixWorld controller.
- intersectObject(s): delegasi ke `object.raycast()` tiap objek,
  hasil diurutkan jarak terdekat; fungsi internal intersect hanya
  memanggil raycast bila layers cocok, dan bila raycast mengembalikan
  `false` propagasi ke anak berhenti (trik memangkas subtree mahal).
- Tipe Intersection: distance, distanceToRay (Points/Line), point,
  face/faceIndex, object, uv, uv1, normal terinterpolasi (ruang lokal,
  dibalik menghadap ray), instanceId (InstancedMesh), batchId (BatchedMesh).
- Catatan JSDoc penting: muka belakang tidak terdeteksi kecuali
  material DoubleSide (dan itu bisa memberi dua hit berimpit).
- Kepakai: picking karakter/prop, cek garis pandang hantu ke pemain,
  raycast ke tanah untuk menaruh kaki karakter; batasi dengan layers
  + near/far agar murah, dan kembalikan false dari raycast kustom
  untuk memangkas anak.

### 12. InterleavedBuffer.js — terbaca penuh (307 baris; lokal 305)
- Satu typed array bersama + stride per vertex; count = panjang/stride;
  usage StaticDrawUsage (tidak bisa diganti setelah pemakaian pertama,
  buat instance baru), updateRanges, version, uuid.
- needsUpdate=true menaikkan version; addUpdateRange(start,count) dalam
  elemen (bukan item) untuk upload parsial; clearUpdateRanges.
- copy/copyAt/set/clone/onUpload (callback setelah upload GPU, untuk
  membebaskan data CPU)/toJSON dengan berbagi arrayBuffers.
- Fungsi getArrayKey: view pada rentang buffer yang sama (mis.
  accessor interleaved glTF) berbagi data saat clone/serialisasi,
  view beda offset/panjang dibedakan kuncinya.
- Kepakai: geometry karakter/set padat (position+normal+uv+color satu
  buffer) dan update parsial warna/posisi partikel tanpa kirim ulang
  seluruh buffer.
- Selisih vs lokal: GitHub 307 baris, lokal 305.

### 13. InterleavedBufferAttribute.js — terbaca penuh (584 baris; lokal 583)
- Render halaman awal berhenti di baris render 622 dari 792;
  kelanjutan `line_start=622` memberi sisa sampai export, jadi file
  ini benar-benar penuh, bukan terpotong.
- Bukan subclass BufferAttribute: kelas sendiri dengan data
  (InterleavedBuffer), itemSize, offset, normalized, name, dan cache
  _normalizationScale dari MathUtils.getNormalizationScale.
- count/array getter meneruskan ke data; needsUpdate diteruskan ke buffer.
- applyMatrix4/applyNormalMatrix/transformDirection (itemSize 3),
  get/setComponent, get/set X/Y/Z/W, setXY/XYZ/XYZW — semua
  menghormati normalized lewat _normalize/_denormalize.
- clone()/toJSON() tanpa argumen data akan men-de-interleave menjadi
  BufferAttribute biasa (dengan log peringatan); dengan data,
  struktur interleaved dipertahankan dan buffer di-clone sekali per uuid.
- Kepakai: membaca/menulis atribut geometry glTF interleaved dan
  geometry padat buatan sendiri tanpa memecah buffer; hati-hati
  clone polos mengubah layout data.
- Selisih vs lokal: GitHub 584 baris, lokal 583.

### 14. RenderTarget.js — terbaca penuh (516 baris; lokal 501)
- Kelanjutan line_start memberi sisa sampai export: penuh.
- Extends EventDispatcher. Opsi: generateMipmaps false,
  mipmapsAutoUpdate, filter Linear, format RGBA, type UnsignedByte,
  internalFormat, wrap, anisotropy, colorSpace NoColorSpace,
  depthBuffer true, stencilBuffer false, depthTexture, samples 0
  (MSAA), count 1 (0 = depth-only untuk WebGPU), depth, multiview,
  useArrayDepthTexture.
- Baru/terlihat menonjol di dev: resolveColor/Depth/StencilBuffer dan
  storeMultisampledColor/Depth/StencilBuffer (hemat bandwidth tile GPU;
  harus tetap true bila data multisampled dibutuhkan sesudah pass,
  mis. transmissive atau depth texture WebGPU).
- textures[]: tiap color attachment Texture isRenderTargetTexture
  dengan renderTarget menunjuk balik; getter/setter texture = textures[0];
  depthTexture setter menjaga tautan dua arah.
- viewport/scissor Vector4 + scissorTest; setSize mengubah ukuran
  semua texture (termasuk depth-only), menandai isArrayTexture bila
  depth>1 (kecuali Data3DTexture, fix #31693), lalu dispose() agar
  renderer mengalokasi ulang; copy() struktural tanpa berbagi resource
  (clone texture + TextureSource baru, depthTexture di-clone bila milik
  sumber); dispose dispatch event dan ikut membebaskan texture-nya.
- Kepakai: post-processing horor (bloom/grain), GPGPU ping-pong,
  render tekstur cermin/portal, MSAA di composer lewat samples.
- Selisih vs lokal: GitHub 516 baris, lokal 501 (+15, opsi
  resolve/store multisampled dan multiview/array-depth).

### 15. BufferAttribute.js — terbaca penuh (964 baris; lokal 1093)
- Tiga potongan render (0–505, 505–1230, 1230–1390) sampai export:
  penuh. Extends EventDispatcher; array wajib TypedArray (Array biasa
  melempar TypeError), id unik, name, itemSize, count, normalized,
  usage StaticDrawUsage, updateRanges, gpuType FloatType (hanya
  berpengaruh untuk array integer), version, cache _normalizationScale.
- needsUpdate menaikkan version; setUsage; addUpdateRange dalam elemen;
  copy/copyAt/copyArray; applyMatrix3 (itemSize 2/3), applyMatrix4,
  applyNormalMatrix, transformDirection; set/getComponent, get/set
  X/Y/Z/W, setXY/XYZ/XYZW (semua menghormati normalized);
  onUpload; clone; toJSON (termasuk name/usage/gpuType);
  dispose() dispatch event (catatan: hanya WebGPURenderer).
- Subkelas kenyamanan: Int8/Uint8/Uint8Clamped/Int16/Uint16/Int32/
  Uint32/Float16/Float32BufferAttribute, menerima Array biasa.
- **Perbedaan besar vs lokal 0.187.0**: dev 964 baris vs lokal 1093.
  Float16BufferAttribute di dev memakai Float16Array native bila ada,
  fallback Float32Array + warnOnce, flag isFloat16BufferAttribute;
  lokal masih menyimpan data FP16 di Uint16Array dengan override
  get/set X/Y/Z/W memakai toHalfFloat/fromHalfFloat (~130 baris).
  Artinya perilaku/presisi Float16 berubah di dev — jangan asal
  mengandalkan konversi half-float lama.
- Kepakai: fondasi semua geometry karakter; DynamicDrawUsage +
  addUpdateRange untuk posisi partikel/vertex yang berubah per frame
  tanpa upload ulang penuh; normalized Uint8 untuk warna/uv hemat memori.

### 16. BufferGeometry.js — TERPOTONG (lokal 1472 baris)
- Render halaman berhenti di baris render 1420, di tengah
  computeTangents (akhir fungsi handleVertex). Kelanjutan line_start
  sudah dipakai tiga kali (519, 1159) dan tidak ada isi lagi sesudah
  1420. Sisa file sesudah titik itu BELUM terbaca dari GitHub dan
  tidak diklaim tuntas. Nomor baris file GitHub tidak terlihat penuh
  (daftar nomor berhenti di 1000), jadi jumlah baris dev tidak dicatat.
- Terbaca: konstruktor (index, indirect + indirectOffset untuk
  WebGPU indirect draw, attributes, morphAttributes,
  morphTargetsRelative, groups, boundingBox/Sphere null, drawRange,
  userData, flag privat _transformed), get/setIndex (Array otomatis
  Uint16/Uint32 via arrayNeedsUint32), set/getIndirect,
  get/set/delete/hasAttribute, addGroup/clearGroups (group = draw
  call terpisah per material; group tumpang tindih digambar/di-raycast
  berulang, vertex di luar group tidak digambar), setDrawRange.
- applyMatrix4 mentransformasi position+normal (normal matrix)+tangent,
  menandai needsUpdate, menghitung ulang bounding yang sudah ada, dan
  menyet _transformed=true (toJSON kemudian menghilangkan parameters
  generator). applyQuaternion/rotateX/Y/Z/translate/scale/lookAt/center
  semua lewat applyMatrix4 — operasi sekali, bukan per frame.
- setFromPoints: buat position baru atau timpa yang ada (peringatan
  bila buffer terlalu kecil). computeBoundingBox/Sphere: memproses
  morph position (relatif/absolut), GLBufferAttribute menuntut
  bounding manual (diisi tak-hingga + error), NaN dilaporkan error.
  Bounding sphere: pusat dari box, radius jarak terjauh.
- computeTangents (terbaca sebagian): butuh index+position+normal+uv,
  anjuran MikkTSpace untuk normal map tangent-space; segitiga UV
  degenerat diabaikan diam-diam; Gram-Schmidt + handedness w.
- Kepakai: groups untuk karakter multi-material satu mesh; drawRange
  untuk reveal progresif; center() untuk pivot karakter; bounding
  sphere wajib dihitung ulang setelah vertex diubah di CPU agar
  frustum culling/raycast tidak salah; morph bounding sudah termasuk.

### 17. Object3D.js — TERPOTONG (lokal 1719 baris)
- Render halaman berhenti di baris render 1534, di awal
  getObjectsByProperty. Kelanjutan line_start sudah dipakai
  (565, 1221) dan tidak ada isi lagi sesudah 1534. Sisa file
  (traverse, getWorld*, updateMatrix*, copy/clone/toJSON, DEFAULT_*
  dan sejenisnya) BELUM terbaca dari GitHub di batch ini — nama-nama
  itu disebut hanya sebagai wilayah yang belum terbaca, bukan klaim isi.
- Terbaca: event added/removed/childadded/childremoved (menambah/
  menghapus objek di dalam listener-nya tidak didukung), default
  matrixAutoUpdate/matrixWorldAutoUpdate modul.
- Konstruktor: id/uuid/name/type, parent/children, up dari
  DEFAULT_UP, position/rotation/quaternion/scale yang saling sinkron
  lewat _onChange (rotation<->quaternion), modelViewMatrix,
  normalMatrix, matrix/matrixWorld, matrixAutoUpdate,
  matrixWorldAutoUpdate, matrixWorldNeedsUpdate, layers, visible,
  castShadow/receiveShadow, frustumCulled, renderOrder (Group:
  keturunan diurutkan bersama), animations, customDepthMaterial,
  customDistanceMaterial, static (WebGPU, tidak menular ke anak),
  userData, pivot (titik putar/skala selain origin).
- Callback kosong: onBeforeShadow/onAfterShadow/onBeforeRender/
  onAfterRender. applyMatrix4 menghormati pivot; applyQuaternion,
  setRotationFromAxisAngle/Euler/Matrix/Quaternion,
  rotateOnAxis (lokal, multiply) vs rotateOnWorldAxis (premultiply,
  asumsi parent tidak berputar), rotateX/Y/Z, translateOnAxis/X/Y/Z.
- localToWorld/worldToLocal memanggil updateWorldMatrix(true,false)
  dulu. lookAt: kamera/light menghadap -Z, objek lain +Z; tidak
  mendukung parent berskala non-uniform; mengoreksi rotasi parent.
- add/remove/removeFromParent/clear/attach dengan event; add menolak
  diri sendiri dan bukan Object3D; attach mempertahankan transform
  dunia (tidak untuk skala non-uniform). getObjectById/Name/Property
  rekursif dari diri sendiri.
- Kepakai buat karakter: pivot untuk engsel pintu/lengan tanpa grup
  tambahan; attach untuk memindahkan prop ke tangan karakter tanpa
  lompat; renderOrder Group untuk label/efek; customDepthMaterial
  wajib bila vertex digeser di shader dan castShadow; static untuk
  set desa yang tidak berubah (WebGPU).
- Perbandingan lokal: pivot dan static sudah ada di lokal 0.187.0
  (dicek grep), jadi bukan fitur baru dev.

## Ringkasan batch 2

| File | Status GitHub | Baris GitHub | Lokal 0.187.0 |
|---|---|---|---|
| Clock.js | penuh | 135 | 135 |
| Layers.js | penuh | 121 | 121 |
| Timer.js | penuh | 184 | 184 |
| Uniform.js | penuh | 46 | 46 |
| InstancedBufferAttribute.js | penuh | 68 | 68 |
| InstancedBufferGeometry.js | penuh | 60 | 60 |
| InstancedInterleavedBuffer.js | penuh | 74 | 74 |
| RenderTarget3D.js | penuh | 52 | 52 |
| UniformsGroup.js | penuh | 185 | 184 |
| GLBufferAttribute.js | GAGAL 429 | - | 171 |
| Raycaster.js | penuh | 272 | 272 |
| InterleavedBuffer.js | penuh | 307 | 305 |
| InterleavedBufferAttribute.js | penuh (line_start) | 584 | 583 |
| RenderTarget.js | penuh (line_start) | 516 | 501 |
| BufferAttribute.js | penuh (line_start) | 964 | 1093 |
| BufferGeometry.js | TERPOTONG di computeTangents | tidak terlihat | 1472 |
| Object3D.js | TERPOTONG di getObjectsByProperty | tidak terlihat | 1719 |

EventDispatcher.js sudah penuh di batch 1. Jadi dari 18 file src/core:
15 penuh (termasuk EventDispatcher), 2 terpotong, 1 gagal 429.

Temuan terpenting:
1. Clock deprecated sejak r183 — pakai Timer (update sekali, delta
   stabil, Page Visibility, timescale).
2. Float16BufferAttribute dev memakai Float16Array native/fallback
   Float32; konversi half-float Uint16 lama di lokal dibuang.
3. RenderTarget dev menambah opsi resolve/store multisampled,
   multiview, useArrayDepthTexture (+15 baris).
4. Raycaster: raycast() mengembalikan false memangkas propagasi anak;
   layers + near/far untuk picking murah.
5. Object3D pivot + attach + renderOrder Group kepakai langsung
   untuk rig karakter/prop pengguna.
6. Halaman GitHub terpotong untuk file >~1000 baris render besar:
   BufferGeometry dan Object3D belum tuntas dari GitHub; GLBufferAttribute
   antre ulang sesudah 429 reda. Tidak ada klaim tuntas untuk ketiganya.
