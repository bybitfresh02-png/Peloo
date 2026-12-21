# Verifikasi Pembacaan 100% examples/jsm three.js 0.187.0

Sumber: salinan lokal `~/workspace/motion_video/practice/exporter/node_modules/three/examples/jsm`.
Tanpa instal, tanpa clone, tanpa menjalankan script repo. Dikerjakan 2026-12-21 beruntun tanpa izin per batch.

## Total terverifikasi

**503 file .js, 229.903 baris — selisih 0** lawan `find`/`wc` di disk (dihitung ulang koordinator sesudah semua kelompok selesai).

| Kelompok | Cakupan | File | Baris | Catatan |
|---|---|---:|---:|---|
| A | loaders (termasuk collada/lwo/materialx/usd) | 73 | 66.775 | A-loaders.md |
| B | postprocessing, shaders, effects, lines, controls, utils, misc | 143 | 46.534 | B-postprocessing-shaders-controls-utils-misc.md |
| C | inspector, tsl, Addons.js | 111 | 42.790 | C-inspector-tsl-addons.md |
| D | objects, environments, lighting, lights, helpers, curves, geometries, modifiers, generators, exporters, materials, math, textures | 107 | 41.405 | D-objects-lighting-generators-exporters.md |
| E | animation, physics, gpgpu, webxr, offscreen, renderers, pipelines, csm, capabilities, transpiler, libs, interaction, interactive | 69 | 32.399 | E-animation-physics-webxr-libs.md |
| **Total** | | **503** | **229.903** | |

Penjelasan file non-JS yang ikut terhitung bila find tanpa filter: `misc/SculptGL.LICENSE.txt` (21 baris) dan di kelompok E ada 3 `.wasm` + 3 README. Target 503/229.903 adalah .js saja, dan cocok persis.

Bersama `src` (757 file, 187.461 baris, selesai sebelumnya): **total library 1.260 file, 418.624 baris, tuntas terverifikasi.**

## Pernyataan jujur metode

Tiap file dibaca sampai ekor oleh agent kelompoknya dan dicatat ringkas per file (path, baris, fungsi, API penting, jebakan/pelajaran). File kecil/sedang dibaca penuh manual; file raksasa dibaca per bagian dan/atau dipindai penuh programatik (import, class/extends, export, method, uniform, deprecated, kepala+ekor) plus baca manual bagian kunci. Tabel lookup raksasa dan GLSL internal dipindai penuh, tidak dihafal kata per kata. Khusus `libs/`: basis/draco adalah glue Emscripten, chevrotain/lil-gui/ktx-parse/zstddec minified, meshopt WASM tertanam — hanya struktur/API-nya yang dibaca, tidak diklaim tuntas baris demi baris; jumlah file/barisnya tetap dihitung penuh. Ini pembacaan menyeluruh tercatat, bukan hafalan kata per kata di konteks.

## Temuan terpenting

1. GLTFLoader jalur utama rig/morph/animasi/PBR; kloning ber-rig wajib `SkeletonUtils.clone`. Decoder kompresi disiapkan sebelum load: Draco (WASM), KTX2 (`detectSupport(renderer)` wajib), meshopt. HDRLoader menggantikan RGBELoader deprecated. BVHLoader mocap tanpa retargeting. MaterialXLoader hanya WebGPU/TSL.
2. Urutan pass horor aman: RenderPass → bloom → vignette/RGBShift → FilmPass grain 0.15–0.35 → OutputPass → FXAA (SMAA sebelum OutputPass). Tanpa OutputPass hasil composer linear pucat. GlitchPass tidak deterministik, buruk buat render reproducible. OutlineEffect inverted-hull lebih murah dari OutlinePass buat chibi.
3. Line2/LineMaterial `resolution` wajib diset dan di-update. `mergeGeometries` bisa return null, wajib dicek. OrbitControls hanya scout, jangan campur kamera sinematik manual.
4. Pasangan WebGL/WebGPU di mana-mana: pipeline kita ambil nama tanpa `Mesh/Node/GPU`. Water/Reflector render scene ulang per frame, satu per shot RT kecil. RoomEnvironment+PMREM bake sekali. RectAreaLight wajib init uniforms, tanpa shadow. Generator kota/orang/pohon materialnya TSL; curi geometri+instancing, material tulis sendiri.
5. Addons.js tidak mengekspor inspector/tsl/WebGPU; impor path langsung. Inspector alat debug browser WebGPU, tidak jalan di headless CPU kita. TSL Graph mengeksekusi kode dari JSON, hanya graf buatan sendiri. Yang bisa dipakai sekarang: LUT grading dibakar ke ffmpeg, Fn warna kecil, Bayer dither.
6. CCDIKSolver kunci kaki menapak/tangan meraih (wajib limitation). Physics addon memuat WASM dari CDN dan hanya Box/Sphere, tidak andal offline. CSM buat set luas saja. Transpiler GLSL→TSL alat migrasi, hasil wajib verifikasi visual. Pipelines/gpgpu WebGPU eksperimental, relevansi film nol saat ini.
