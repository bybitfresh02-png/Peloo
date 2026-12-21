# Batch GitHub 7 — src/loaders + src/textures (2026-12-21)

Metode: folder `tree/dev/src/loaders` dan `tree/dev/src/textures` dibuka
dulu, lalu file dibuka satu per satu dari halaman blob GitHub branch
`dev` (`browser.open` saja). Tanpa clone, tanpa instal, tanpa menjalankan
script repo. Pembanding lokal: three 0.187.0 di
`~/workspace/motion_video/practice/exporter/node_modules/three/src/`.

## Status jujur: TIDAK TUNTAS — kena rate limit 429

- Halaman folder dev terpotong parah di ekstraksi: loaders hanya
  menampilkan 1 entri (`CompressedTextureLoader.js`), textures hanya
  1 entri (`CompressedArrayTexture.js`). Daftar file dev TIDAK bisa
  dikonfirmasi penuh dari halaman folder pada run ini; daftar di bawah
  memakai daftar lokal 0.187.0 (16 file loaders + `nodes/` 3 file,
  17 file textures) dan blob yang berhasil dibuka membuktikan file itu
  ada di dev.
- 8 file dev terbaca PENUH (ekor `export` terbaca, tanpa perlu
  `line_start`): Loader, LoadingManager, Cache, FileLoader,
  ImageLoader, TextureLoader, CubeTextureLoader, DataTextureLoader.
- Sesudah itu `browser.open` mengembalikan 429 (rate limit upstream)
  pada AnimationLoader, AudioLoader, BufferGeometryLoader,
  CompressedTextureLoader, lalu ImageBitmapLoader. Sesuai aturan 429,
  permintaan yang gagal tidak diulang dan pembacaan dev dihentikan
  pada run ini. File-file itu + sisanya BELUM terbaca dari GitHub;
  ringkasannya di bawah berasal dari lokal 0.187.0 saja dan ditandai
  begitu. Batch ini perlu dilanjutkan pada run berikutnya untuk:
  AnimationLoader, AudioLoader, BufferGeometryLoader,
  CompressedTextureLoader, ImageBitmapLoader, LoaderUtils,
  MaterialLoader, ObjectLoader, loaders/nodes/{NodeLoader,
  NodeMaterialLoader, NodeObjectLoader}, dan semua 17 file textures.

## Terbaca penuh dari dev (8 file loaders)

| File | Baris dev | Lokal 0.187.0 | Isi penting |
|---|---:|---:|---|
| Loader.js | 271 | 269 | Basis abstrak semua loader: manager (default DefaultLoadingManager), crossOrigin 'anonymous', withCredentials, path, resourcePath, requestHeader, priority 'auto' (high/low/auto, jadi `fetchPriority` gambar), cache HTTP 'default' (mode fetch, bukan Cache three), load/loadAsync/parse abstrak, setter berantai setCrossOrigin/setWithCredentials/setPath/setResourcePath/setRequestHeader/setPriority/setCache, abort() abstrak, `Loader.DEFAULT_MATERIAL_NAME='__DEFAULT'`. Catatan dev: loader internal mewarisi priority/cache; loader dari aplikasi (decoder/handler) mempertahankan settingnya sendiri. withCredentials diabaikan loader gambar — pakai crossOrigin 'use-credentials'. |
| LoadingManager.js | 341 | 334 | Hitung itemStart/itemEnd/itemError; onStart/onProgress/onLoad/onError; resolveURL menormalisasi URL ke NFC (Unicode glTF ter-encode benar) lalu urlModifier (blob/ZIP/data URI); addHandler/removeHandler/getHandler regex→loader (mis. .tga); abort() lewat AbortController bersama (hanya loader yang mengamati `manager.abortController`, mis. FileLoader/ImageBitmapLoader, dan butuh `AbortSignal.any()`); DefaultLoadingManager global. |
| Cache.js | 119 | 115 | Cache sederhana FileLoader/ImageLoader/ImageBitmapLoader, default MATI (`Cache.enabled=false` harus dinyalakan sekali); kunci = URL ter-resolve berprefiks tipe (`file:`/`image:`/`image-bitmap:`); blob URL tidak pernah di-cache (isBlobURL); add/get/remove/clear. |
| FileLoader.js | 369 | 369 | Loader fetch level rendah di balik kebanyakan loader: responseType arraybuffer/blob/document/json/teks (+sniff charset), mimeType, dedup request URL sama (callback digabung), progress via ReadableStream + header X-File-Size/Content-Length, HttpError membawa response, status 0 (file://, data://) dianggap sukses, cache hanya sesudah sukses HTTP, abort() mengganti AbortController, signal gabungan loader+manager via AbortSignal.any, priority/cache/credentials diteruskan ke Request. |
| ImageLoader.js | 169 | 169 | Muat gambar via HTML Image; return Image langsung (tekstur bisa "pop" saat selesai); tanpa progress sejak r84; cache `image:` + antrean callback WeakMap untuk gambar yang sama sedang dimuat; error menghapus cache; crossOrigin dilewati untuk data:; fetchPriority dari priority. onError menerima Event gambar, bukan Error. |
| TextureLoader.js | 80 | 76 | Bungkus ImageLoader → Texture; return texture langsung, image+needsUpdate diisi saat load; meneruskan priority/cache/crossOrigin/path. PENTING: colorSpace hasil tetap default NoColorSpace — untuk map/emissiveMap wajib set SRGBColorSpace sendiri. Tanpa progress. |
| CubeTextureLoader.js | 105 | 105 | 6 gambar px,nx,py,ny,pz,nz (layout cross/row tidak didukung); needsUpdate+onLoad hanya sesudah keenamnya masuk; colorSpace langsung SRGBColorSpace (beda dari TextureLoader); konvensi cubemap left-handed → px/nx tertukar di three right-handed. |
| DataTextureLoader.js | 207 | 207 | Basis abstrak loader tekstur biner (RGBE/EXR/TGA di addons): FileLoader arraybuffer → parse() turunan → _applyTexData (wrap Clamp, filter Linear, anisotropy 1, colorSpace/flipY/format/type dari hasil parse, mipmaps→LinearMipmapLinear, mipmapCount 1→Linear); createDataTexture(buffer) untuk data yang sudah di memori; error parse diteruskan ke onError. |

### Beda dev vs lokal pada 8 file itu

- FileLoader, ImageLoader, CubeTextureLoader, DataTextureLoader:
  jumlah baris identik; isi yang terbaca sama dengan lokal (priority,
  cache, abort, NFC, blob-cache, createDataTexture semua sudah ada di
  0.187.0).
- Loader +2, LoadingManager +7, Cache +4, TextureLoader +4 baris:
  dari isi yang terbaca, selisihnya dokumentasi (penjelasan
  priority/cache/abort, kunci cache berprefiks + blob tidak di-cache,
  peringatan colorSpace TextureLoader). Tidak terlihat perubahan API
  atau perilaku pada bagian yang terbaca.

## Belum terbaca dari dev — ringkasan LOKAL 0.187.0 saja

### loaders (8 file + nodes/ 3 file)

| File | Lokal | Isi (lokal) |
|---|---:|---|
| AnimationLoader.js | 100 | FileLoader JSON → AnimationClip.parse; load/parse. |
| AudioLoader.js | 110 | FileLoader arraybuffer → AudioContext.decodeAudioData (AudioBuffer). |
| BufferGeometryLoader.js | 249 | JSON → BufferGeometry (atribut, index, morph, boundingSphere/Box, groups). |
| CompressedTextureLoader.js | 169 | Basis abstrak tekstur terkompresi GPU (S3TC/ASTC/ETC; turunan DDS/KTX di addons) via FileLoader. Keberadaannya di dev terkonfirmasi dari halaman folder. |
| ImageBitmapLoader.js | 227 | fetch → createImageBitmap (options via setOptions, mis. colorSpaceConversion/premultiplyAlpha); abort; cache `image-bitmap:`; jalur async hemat memori untuk tekstur. |
| LoaderUtils.js | 59 | extractUrlBase, resolveURL (relatif terhadap base, data:/blob: dibiarkan). |
| MaterialLoader.js | 211 | JSON → material; setTextures, createMaterialFromType, registerMaterial untuk tipe custom. |
| ObjectLoader.js | 1328 | JSON scene/object penuh: parseGeometries/Materials/Animations/Images/Textures/Object, skeleton+bind, registerGeometry; loader terbesar di folder ini. |
| nodes/NodeLoader.js | 196 | Loader node TSL dari JSON; parseNodes/setTextures/setNodes/createNodeFromType. |
| nodes/NodeMaterialLoader.js | 108 | MaterialLoader versi node material. |
| nodes/NodeObjectLoader.js | 169 | ObjectLoader versi node (material node). |

### textures (17 file)

Catatan nama: tidak ada `Source.js` terpisah; kelas `Source` adalah
turunan di dalam `TextureSource.js` (export { Source, TextureSource }).

| File | Lokal | Isi (lokal) |
|---|---:|---|
| Texture.js | 840 | Basis semua tekstur (EventDispatcher): image/source, mapping, channel (UV channel), wrapS/T, mag/minFilter, anisotropy, format/type/internalFormat, offset/repeat/center/rotation+matrix (updateMatrix, transformUv), generateMipmaps, premultiplyAlpha, flipY=true, unpackAlignment=4, colorSpace, updateRanges (add/clear, upload parsial), clone/copy/setValues/toJSON/dispose, needsUpdate (naikkan version source), needsPMREMUpdate/pmremVersion. Sesudah pemakaian pertama, dimensi/format/type tidak boleh diubah. |
| TextureSource.js | 261 | Sumber data terpisah dari tekstur (satu source bisa dibagi banyak Texture): data, uuid, version, dataReady, needsUpdate setter menaikkan version, getSize (termasuk VideoFrame), toJSON; `Source` turunan kompatibilitas. |
| CanvasTexture.js | 45 | Texture dari canvas, needsUpdate langsung true; gambar ulang canvas → set needsUpdate lagi. |
| DataTexture.js | 87 | Tekstur dari TypedArray mentah; flipY=false, generateMipmaps=false, unpackAlignment=1. |
| DataArrayTexture.js | 150 | Array layer tekstur dari data mentah (wrapR, layerUpdates parsial add/clear). |
| Data3DTexture.js | 128 | Tekstur volume 3D (width/height/depth, wrapR). |
| CubeTexture.js | 81 | 6 image, flipY=false, mapping CubeReflection; accessor images. |
| CubeDepthTexture.js | 76 | DepthTexture versi cube, untuk shadow PointLight. |
| DepthTexture.js | 104 | Tekstur depth (compareFunction untuk PCF shadow), flipY/generateMipmaps false. |
| CompressedTexture.js | 86 | Data terkompresi GPU + mipmaps manual; flipY/generateMipmaps false. |
| CompressedCubeTexture.js | 48 | Versi cube-nya. |
| CompressedArrayTexture.js | 105 | Versi array + layerUpdates. Keberadaannya di dev terkonfirmasi dari halaman folder. |
| FramebufferTexture.js | 96 | Hanya bersama copyFramebufferToTexture renderer; filter Linear, tanpa mipmap. |
| ExternalTexture.js | 53 | Tekstur eksternal konteks sama (kamera/media terlindungi/WebXR), sourceTexture. |
| HTMLTexture.js | 74 | Tekstur dari elemen HTML, needsUpdate true, dispose; generateMipmaps false. |
| VideoTexture.js | 127 | Tekstur video: filter Linear, generateMipmaps false, update otomatis via requestVideoFrameCallback bila ada, selain itu update() manual saat readyState cukup; dispose membatalkan callback. |
| VideoFrameTexture.js | 72 | Turunan VideoTexture untuk VideoFrame per frame (setFrame/update/clone), bukan HTMLVideoElement. |

## Pelajaran untuk film/animasi kita

1. Tekstur warna dari TextureLoader WAJIB `colorSpace =
   SRGBColorSpace` manual (default NoColorSpace = warna pucat/salah);
   CubeTextureLoader sudah SRGB sendiri. Normal/roughness/ao tetap
   NoColorSpace.
2. TextureLoader/ImageLoader mengembalikan objek langsung dan mengisi
   belakangan — render sebelum load selesai = tekstur kosong/pop.
   Pakai loadAsync atau LoadingManager.onLoad sebelum render frame
   pertama (penting untuk ekspor frame-per-frame kita).
3. `THREE.Cache.enabled = true` sekali bila aset yang sama dimuat
   berulang; blob URL tidak di-cache, jadi jalur blob tetap fetch
   ulang. Cache HTTP fetch diatur terpisah lewat setCache.
4. priority 'high' untuk tekstur hero, 'low' untuk latar; abort()
   manager untuk membatalkan muatan FileLoader/ImageBitmapLoader.
5. CanvasTexture adalah jalur label/teks dinamis kita: gambar ulang
   canvas lalu `needsUpdate = true` (upload ulang penuh tiap kali —
   jangan per frame bila canvas besar di CPU SwiftShader).
6. VideoTexture tanpa requestVideoFrameCallback butuh update()
   manual; generateMipmaps mati dan filter Linear adalah default
   aman untuk video.
7. DataTexture untuk data prosedural (noise/gradient LUT): ingat
   unpackAlignment=1, flipY=false, dan colorSpace sesuai isi.
8. Satu TextureSource bisa dibagi beberapa Texture dengan
   offset/repeat/filter berbeda tanpa upload ganda — berguna untuk
   atlas sprite/label.

## Sisa pekerjaan batch ini

Lanjutkan pembacaan dev (run baru, sesudah rate limit lewat) untuk
11 file loaders/nodes + 17 file textures di daftar "Belum terbaca"
di atas, lalu perbarui tabel baris dev vs lokal dan beda isinya.
Sampai itu selesai, jangan klaim folder loaders/textures dev sudah
dibedah penuh — yang tuntas baru 8 file loaders inti.
