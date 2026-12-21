# F — libs/ three.js (pihak ketiga terbundel + WASM)

Sumber: `examples/jsm/libs/` three 0.187.0 lokal. Total 26 file, 3,0 MB. Tanpa instal/menjalankan apa pun; hanya dibaca.

## Tabel semua file

| File | Ukuran (byte) | Jenis | Status baca |
|---|---:|---|---|
| basis/README.md | 1.388 | dokumen | penuh |
| basis/basis_transcoder.js | 57.529 | glue Emscripten | struktur/API |
| basis/basis_transcoder.wasm | 527.333 | biner WASM | tidak bisa dibaca sebagai teks |
| chevrotain.module.min.js | 157.440 | minified | struktur/API |
| demuxer_mp4.js | 3.526 | JS biasa | penuh |
| draco/README.md | 1.395 | dokumen | penuh |
| draco/draco_decoder.js | 719.410 | glue Emscripten (+wasm tertanam) | struktur/API |
| draco/draco_decoder.wasm | 285.747 | biner WASM | tidak bisa dibaca sebagai teks |
| draco/draco_wasm_wrapper.js | 58.763 | wrapper Closure | struktur/API |
| draco/gltf/draco_decoder.js | 512.465 | glue Emscripten | struktur/API |
| draco/gltf/draco_decoder.wasm | 192.420 | biner WASM | tidak bisa dibaca sebagai teks |
| draco/gltf/draco_wasm_wrapper.js | 58.456 | wrapper Closure | struktur/API |
| fflate.module.js | 91.108 | JS biasa | struktur/API + ekspor |
| ktx-parse.module.js | 19.932 | minified | struktur/API + ekspor |
| lil-gui.module.min.js | 29.526 | minified | struktur/API |
| meshopt_clusterizer.module.js | 35.425 | WASM tertanam base64-ish | struktur/API |
| meshopt_decoder.module.js | 29.256 | WASM tertanam | struktur/API |
| meshopt_simplifier.module.js | 55.177 | WASM tertanam | struktur/API |
| mikktspace.README.md | 3.046 | dokumen | penuh |
| mikktspace.module.js | 22.513 | port JS | struktur/API + ekspor |
| motion-controllers.module.js | 13.492 | JS biasa | struktur/API + ekspor |
| potpack.module.js | 3.951 | JS biasa | penuh (kepala+ekspor) |
| stats.module.js | 3.514 | JS biasa | struktur/API |
| tween.module.js | 32.316 | JS biasa | struktur/API + ekspor |
| utif.module.js | 100.835 | minified sebagian | struktur/API |
| zstddec.module.js | 39.754 | WASM tertanam base64 | struktur/API + ekspor |

Total WASM biner terpisah: 527.333 + 285.747 + 192.420 = 1.005.500 byte (±1,0 MB). WASM tertanam di dalam .js: meshopt ×3, zstddec, draco_decoder.js.

## Per library

- **Basis Universal** (Apache-2.0): transcoder tekstur supercompressed `.basis`/`.ktx2` ke format GPU (ASTC/ETC/BC/PVRTC). Pasangan: `basis_transcoder.js` (glue Emscripten, global `BASIS`) + `.wasm` 527.333 byte. Dipakai KTX2Loader; wajib `detectSupport(renderer)` sebelum load supaya format tujuan dipilih dari kemampuan GPU.
- **Draco** (Apache-2.0, Google): dekoder kompresi mesh/point cloud. Dua varian: default (master) dan `gltf/` (branch ekstensi KHR_draco_mesh_compression) — untuk GLTFLoader pakai yang `gltf/`. `draco_decoder.js` = build JS/WASM tertanam kompatibel luas; `draco_wasm_wrapper.js` + `draco_decoder.wasm` (285.747 / gltf 192.420 byte) = jalur WASM murni lebih kecil. Dipakai DRACOLoader via `setDecoderPath()`, jalan di worker.
- **chevrotain 9.0.1** (minified, default export): parser toolkit; dipakai loader berbasis grammar (VRML dan sejenisnya). Bukan untuk kode kita langsung.
- **demuxer_mp4.js** (penuh): `MP4Demuxer` membungkus MP4Box dari CDN jsdelivr (mp4box@2.3.0) → `onConfig`/`onChunk` WebCodecs `EncodedVideoChunk`. Pelajaran: satu-satunya file libs yang menarik CDN saat runtime — tidak andal offline/headless kita.
- **fflate 0.8.3** (MIT): DEFLATE/gzip/zip murni JS. Ekspor `deflate/inflate(+Sync)`, `gzip/gunzip`, `zip/unzip`, kelas streaming. Dipakai banyak loader (3MF, AMF, FBX, KMZ, USD, EXR) dan exporter (USDZ). Ini tulang punggung arsip di addons.
- **ktx-parse**: parser/penulis container KTX2; ekspor `read`, `write`, `createDefaultContainer` + konstanta VK_FORMAT_*. Dipakai KTX2Loader/KTX2Exporter.
- **lil-gui 0.17.0** (MIT, minified, default export GUI): panel kontrol parameter contoh resmi. Alat scout/debug, bukan produksi film.
- **meshoptimizer 1.1** (MIT, WASM tertanam hasil clang wasi-sdk): `MeshoptDecoder` (dekode EXT_meshopt_compression di GLTFLoader, wajib `ready` sebelum decode), `MeshoptSimplifier` (SimplifyModifier, LOD), `MeshoptClusterizer` (MeshletGeometryUtils). WASM-nya tertanam sebagai string terenkode di .js, jadi tidak ada file .wasm terpisah.
- **mikktspace** (port JS murni, bukan WASM lagi): `generateTangents(positions, normals, uvs)` → tangent XYZW; `isReady` selalu true. Dipakai `BufferGeometryUtils.computeMikkTSpaceTangents()`. README mencatat port ini memperbaiki cacat edge-pairing upstream C dan WASM lama; hasil tangent bisa beda tipis dari versi WASM.
- **motion-controllers 1.0.0** (@webxr-input-profiles): `MotionController`, `fetchProfile`, `Constants`; dipakai XRControllerModelFactory. Tidak relevan render film.
- **potpack** (ISC, mourner): packing persegi 2D near-square, ekspor `potpack(boxes)` menulis x/y tiap box + ukuran container. Dipakai ProgressiveLightMap/unwrapUVs untuk atlas.
- **stats.js** (REVISION 16): panel FPS/MS/MB klik-ganti; alat ukur saat scout, jangan ikut render final.
- **tween.js**: `Tween`, `Group`, `Easing` (Quadratic/Cubic/…/Bounce), `Interpolation`, `update(time)`. Alternatif ringan untuk animasi properti; untuk film deterministik kita, panggil `update(t)` manual per frame, jangan jam dinding.
- **utif** (default export UTIF, termasuk decoder JPEG tertanam): baca/tulis TIFF; dipakai TIFFLoader.
- **zstddec**: `ZSTDDecoder` dengan WASM base64 tertanam; wajib `await init()` sebelum `decode()`. Dipakai loader SPZ (gaussian splat terkompresi zstd).

## Pelajaran praktis

1. Decoder disiapkan sebelum load: Draco `setDecoderPath` (varian gltf untuk GLTF), KTX2 `detectSupport`, meshopt/zstd `ready`/`init`. Lupa satu = load gagal atau tekstur salah format.
2. WASM di sini semuanya dekoder/kompresor data (mesh, tekstur, splat), bukan mesin render; yang perlu dikuasai API wrapper-nya, bukan binernya.
3. demuxer_mp4 menarik CDN saat runtime dan physics addon serupa — jalur offline kita harus menghindari keduanya.
4. fflate adalah dependensi diam-diam banyak loader; zip/gzip di addons tidak perlu library tambahan.
5. lil-gui/stats hanya alat scout; tween hanya deterministik bila `update(t)` dipanggil manual.

## Batas jujur

File .md dan JS kecil dibaca penuh. File minified/glue Emscripten/WASM-tertanam dibaca struktur, ekspor, dan API publiknya, bukan baris demi baris. Tiga file .wasm biner (total 1.005.500 byte) tidak bisa dibaca sebagai teks; yang dicatat ukuran, fungsi modul, dan wrapper pasangannya. Tidak ada yang dijalankan.
