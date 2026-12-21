# Batch GitHub 2 — src/core (2026-12-21)

Dibaca langsung dari halaman blob GitHub mrdoob/three.js branch `dev`
satu per satu. Tanpa clone/instal/menjalankan script.
Halaman folder `tree/dev/src/core` dicek dulu: tepat 18 file,
sama dengan daftar tugas, tidak ada file baru/hilang.

| File | Baris GitHub (gutter) | Baris lokal 0.187.0 | Status |
|---|---|---|---|
| BufferAttribute.js | >964 (gutter terpotong) | 1093 | TERPOTONG di applyMatrix4 |
| BufferGeometry.js | >1000 (gutter terpotong) | 1472 | TERPOTONG di getAttribute |
| Clock.js | 135 | 135 | penuh |
| EventDispatcher.js | 131 (batch 1) | 131 | penuh (batch 1) |
| GLBufferAttribute.js | 171 | 171 | penuh |
| InstancedBufferAttribute.js | 68 | 68 | penuh |
| InstancedBufferGeometry.js | 60 | 60 | penuh |
| InstancedInterleavedBuffer.js | 74 | 74 | penuh |
| InterleavedBuffer.js | 307 | 305 | penuh |
| InterleavedBufferAttribute.js | 584 | 583 | TERPOTONG di setXYZW |
| Layers.js | 121 | 121 | penuh |
| Object3D.js | >1000 (gutter terpotong) | 1719 | TERPOTONG, lanjut line_start sampai getObjectsByProperty |
| Raycaster.js | 272 | 268 | penuh |
| RenderTarget.js | 516 | 501 | TERPOTONG di _setTextureOptions |
| RenderTarget3D.js | 52 | 52 | penuh |
| Timer.js | 184 | 184 | penuh |
| Uniform.js | 46 | 46 | penuh |
| UniformsGroup.js | 185 | 184 | penuh |

## Isi penting dan perbedaan dev vs lokal

- Clock deprecated sejak r183, digantikan Timer (update() sekali per
  langkah, Page Visibility API, timescale). Sama di lokal.
- Object3D dev: ada `static` (optimasi WebGPURenderer), `pivot`
  untuk rotasi/skala mengelilingi titik engsel, callback
  onBeforeShadow/onAfterShadow. rotation<->quaternion sinkron dua arah.
  castShadow/receiveShadow default false.
- BufferGeometry dev: `indirect`/`indirectOffset` untuk indirect draw
  WebGPU, `_transformed` agar toJSON membuang parameters yang basi.
- BufferAttribute: extends EventDispatcher, gpuType FloatType/IntType,
  updateRanges, normalisasi integer dengan skala ter-cache.
- RenderTarget dev lebih panjang 15 baris dari lokal: opsi
  resolve/storeMultisampled color/depth/stencil, multiview,
  useArrayDepthTexture, count 0 untuk depth-only WebGPU.
- Raycaster dev +4 baris: typedef Intersection memuat batchId
  (BatchedMesh) selain instanceId.
- InterleavedBuffer: getArrayKey membedakan view beda offset dalam
  ArrayBuffer yang sama (kasus glTF buffer view).
- Layers: bitmask 32 layer; Uniform/UniformsGroup hanya WebGL
  (ShaderMaterial/UBO); GLBufferAttribute VBO eksternal untuk GPGPU.
- Instanced*: meshPerAttribute dan instanceCount=Infinity.

## Kejujuran cakupan

12 file terbaca penuh dari GitHub (termasuk EventDispatcher batch 1).
6 file besar terpotong ekstraksi halaman GitHub dan TIDAK diklaim
tuntas: BufferAttribute, BufferGeometry, InterleavedBufferAttribute,
Object3D, RenderTarget. (RenderTarget3D penuh.)
Kelanjutan line_start membantu Object3D sampai getObjectsByProperty
tetapi ekor file belum terbaca.
