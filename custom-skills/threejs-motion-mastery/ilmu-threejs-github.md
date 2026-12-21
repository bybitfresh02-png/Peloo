# Ilmu three.js dari repo GitHub mrdoob/three.js

Dicek 2026-12-21 lewat halaman web GitHub saja: tanpa clone, tanpa instal, tanpa menjalankan script repo.

## Identitas repo
- Repo: mrdoob/three.js, branch default `dev`, commit 050286de156c9fefaa89d3cc578ec6f81af8d22c
- 48.972 commit, 121.838 stars, 179 releases, lisensi MIT, author mrdoob (Ricardo Cabello)
- package.json: nama `three`, versi **0.187.0** — sama dengan salinan lokal yang sudah dibedah, jadi katalog lokal 1.260 file .js relevan untuk repo ini
- Entry paket: `build/three.module.js` (import), `build/three.cjs` (require), `./webgpu` → build/three.webgpu.js, `./tsl` → build/three.tsl.js, `./addons/*` → examples/jsm/*
- Paket npm hanya menerbitkan: build, examples/jsm, LICENSE, package.json, README.md, src. Sisanya hanya ada di GitHub.

## Peta folder root
| Folder | Isi teratas (dicek di GitHub) | Fungsi |
|---|---|---|
| `.github` | ISSUE_TEMPLATE, workflows, CODE_OF_CONDUCT.md, CONTRIBUTING.md, FUNDING.yml, codeql-config.yml, pull_request_template.md, renovate.json | Tata kelola proyek: template issue/PR, CI workflows, keamanan CodeQL, update dependensi Renovate |
| `build` | three.cjs, three.core.js, three.module.js, three.nodes.js, three.tsl.js, three.webgpu.js | Hasil build siap pakai 6 file |
| `devtools` | Ekstensi Chrome DevTools (manifest, bridge.js, highlight.js, preview.js, panel/) | Inspeksi scene graph, objek, lampu, renderer dari DevTools; three.js mendukungnya lewat `window.__THREE_DEVTOOLS__` |
| `docs` | pages, scenes, scripts, styles, index.html, llms.txt, llms-full.txt, search.json | Dokumentasi API resmi + indeks pencarian + versi llms.txt untuk dibaca AI |
| `editor` | css, docs, examples, images, js, index.html, manifest.json, sw.js | Editor scene 3D berbasis web (PWA) |
| `examples` | jsm (addon), models, textures, fonts, sounds, shaders, screenshots, ratusan file .html contoh (webgl_*, physics_*, css3d_*, webaudio_*) | Contoh resmi + aset contoh; hanya jsm yang ikut paket npm |
| `files` | font Inter/RobotoMono woff2, favicon, ikon svg, main.css, og_image.png | Aset situs threejs.org |
| `manual` | 3rdparty, examples, pages, resources, index.html, list.json | Manual/tutorial resmi |
| `src` | animation, audio, cameras, core, extras, geometries, helpers, lights, loaders, materials, math, nodes, objects, renderers, scenes, textures + Three.js/Three.Core.js/Three.WebGPU.js/Three.TSL.js/Three.Legacy.js/constants.js/utils.js | Inti library |
| `test` | unit/e2e/benchmarks (dari scripts package.json: puppeteer unit, e2e, treeshake, coverage) | Pengujian |
| `tsl` | content, css, js, index.html | Situs/dokumentasi TSL (Three Shading Language) |
| `utils` | build (rollup config, dev server), docs (jsdoc), llms (build.js), server.js, generateMaterialXNodeInterfaceRegistry.js | Perkakas build/dokumentasi maintainer |

File root penting: README.md, package.json, AGENTS.md dan llms.txt (panduan untuk AI, diperlakukan sebagai bahan bacaan), LICENSE.

## Temuan folder non-npm
1. **docs + manual** adalah sumber belajar resmi terstruktur; docs punya llms.txt/llms-full.txt khusus pembaca AI dan search.json.
2. **editor** adalah editor scene lengkap di browser — bisa untuk menyusun set/pose secara visual.
3. **devtools** bisa menginspeksi scene, objek, lampu (termasuk frustum bayangan), statistik renderer dan memori — alat debug yang selama ini tidak kita pakai.
4. **examples** di GitHub jauh lebih kaya dari paket npm: ada models, textures, sounds, fonts, shaders, screenshots dan ratusan halaman contoh termasuk physics (ammo/jolt/rapier), skinning/IK/morph, exporter (gltf/obj/stl/usdz/draco).
5. **test/utils** menunjukkan disiplin proyek: unit test puppeteer, e2e screenshot, treeshake test, lint per folder, build rollup.
6. **tsl + src/nodes (220 file)** adalah jalur masa depan WebGPU/shader node; belum relevan untuk render headless CPU kita.

## Arsitektur inti (ringkas dari bedah lokal 0.187.0)
Detail penuh di BEDAH-THREEJS.md dan katalog.json (1.260 file .js, 418.624 baris, 1.419 class, selisih verifikasi 0).
- `src/Three.js` 10 baris barrel re-export dari Three.Core.js + WebGLRenderer + ShaderLib/UniformsLib/ShaderChunk + PMREMGenerator.
- EventDispatcher akar Object3D/BufferGeometry/Material/Texture/AnimationMixer/Loader.
- Alur render: update matrixWorld → frustum culling → render list opaque/transmissive/transparent → sort → shadow pass → background → kompilasi/cache program shader per material+cahaya+fog → draw call → tone mapping ACES + color space.
- MeshPhysicalMaterial = puncak PBR (clearcoat/sheen/transmission); environment PMREM kunci tampilan mahal.
- AnimationMixer memutar clip untuk model ber-rig; GLTFLoader (5.007 baris) memuat rig+morph+animasi.

## Addon penting (examples/jsm, 503 file terkatalog)
loaders (GLTF/FBX/DRACO/KTX2 dll), controls, postprocessing (EffectComposer + Pass), objects (MarchingCubes, Water, Sky), shaders, environments, exporters, physics, webxr, gpgpu, tsl.

## Pelajaran praktis untuk animasi karakter/film kita
1. Three.js mesin render, tidak menyediakan model karakter — dari 1.260 file tidak satu pun berisi karakter. Kualitas karakter dari aset: model glTF + AnimationMixer, atau gambar AI.
2. Belajar dari examples GitHub (skinning, IK, morph, physics) dan manual, bukan menebak API.
3. Pakai devtools/editor untuk debug scene dan menyusun set.
4. Hemat program shader, hindari transparansi bertumpuk, postprocessing seperlunya di CPU.
5. Jalur WebGPU/TSL belum untuk pipeline kita sekarang.

## Batas jujur cakupan
Halaman semua folder root GitHub dibaca langsung 2026-12-21. File individual src/examples/jsm dikatalogkan mesin dari salinan lokal versi 0.187.0 yang sama dengan versi repo saat dicek, dan file kunci arsitektur dipelajari langsung strukturnya. Bukan semua file GitHub dibaca baris demi baris; folder test/utils hanya terlihat sebagian dari halaman folder dan scripts package.json.

## Pelajaran Batch 4–10 (baca GitHub dev, 2026-12-21)

Detail: ~/workspace/threejs-bedah/baca-github/RINGKASAN-BATCH-4-10.md
dan batch-04 s.d. batch-10 di folder yang sama.

- Anti-kaku: blending AnimationAction berbobot + crossfade +
  additive layer; quaternion track hanya slerp linear, kepadatan
  key menentukan kehalusan; mixer.setTime() untuk render offline.
- Nama track kontrak binding (tulang.quaternion,
  .morphTargetInfluences[...], mesh.material.color); nama node
  tanpa [] . : /
- LightProbe deprecated r188, pakai Scene.environment.
  SpotLight.map gobo tanpa castShadow untuk cahaya jendela horor.
  Samakan terang lampu lewat power lumen. RectArea: PBR saja,
  tanpa bayangan, wajib RectAreaLightUniformsLib.init().
- TextureLoader wajib set colorSpace SRGB manual untuk map.
- PCFSoftShadowMap dihapus, fallback PCF; shadow mapSize default
  512 terlalu kecil untuk film.
- Dev vs lokal 0.187.0: LOD crossfade, getVertexAttribute,
  MarchingCubes ditulis ulang, mergeVertices baru. Tuning
  material/lampu/geometri sekarang aman.

## Pelajaran batch 11–15 (2026-12-21)
- Shadow/textures/WebGLShadowMap/EffectComposer/SkeletonUtils dev = lokal 0.187.0, aman. PCFSoft dihapus (fallback PCF), shadow mapSize default 512 terlalu kecil buat film, VSM tidak untuk PointLight.
- Kamera jalur: Curve.getPointAt(u) kecepatan konstan; ubah titik kontrol wajib updateArcLengths() atau kamera melompat.
- PMREM: generate sekali, pakai ulang target, dispose target sendiri. Helper cahaya/kamera wajib update() manual; SkeletonHelper depthTest false buat cek rig.
- WebAudio realtime tidak deterministik untuk ekspor frame-by-frame: bake/mix terpisah. NodeFrame (TSL) juga wajib delta eksplisit.
- Dev membuang GTAO/SSAO/SAO/SSR/TAA WebGL; pengganti node WebGPU. Untuk render CPU headless tetap WebGL 0.187.0, jangan rencanakan SSAO/GTAO addons versi baru. Rantai horor murah: RenderPass→Bloom→FilmPass→Glitch sesaat→OutputPass→FXAA.
- RGBELoader deprecated, pakai HDRLoader. Sky dev berawan volumetrik + Water/Reflector buat shot tertentu saja di CPU, uniform time dari clock film.
- Nodes/TSL bukan tambalan WebGLRenderer; jangan migrasi di pipeline kita, pinjam pola komposisi/cache-key/urutan tone mapping saja.

## Pelajaran pembacaan 100% src (2026-12-21, 757 file / 187.461 baris)

Catatan per file: `~/workspace/threejs-bedah/baca-src-100/` (A–E + VERIFIKASI-100.md, selisih 0 lawan disk).

- Deprecated mengintai: Clock (r183, pakai Timer), PCFSoftShadowMap (r186, pakai PCFShadowMap), iridescenceThicknessRange (r187), Matrix3.scale/rotate/translate (r185).
- Setter fitur MeshPhysicalMaterial menaikkan version hanya saat menyeberang 0; animasi melewati 0 = recompile shader. Di node material, memasang *Node saja sudah mengaktifkan fitur.
- SpotLight.map gobo mati bila castShadow=false; frustum shadow directional default 10x10; shadow.autoUpdate=false hemat set statis; RectAreaLight tanpa shadow, hanya PBR.
- Animasi: nama track reserved `[].:/`, nama node tak disanitasi = binding no-op diam; bobot total <1 dicampur pose asli; stop() memulihkan pose.
- InstancedMesh setMatrixAt/setColorAt tidak menyetel needsUpdate; bounding instanced/skinned/batched tidak update otomatis, culling/raycast basi.
- Loader: THREE.Cache mati default; FileLoader dedup URL mengabaikan header berikutnya; TextureLoader tidak menyet colorSpace, map warna SRGB manual.
- Texture clone berbagi source; dimensi/format terkunci setelah upload pertama; flipY tak berlaku ImageBitmap.
- Math mutasi in-place + temp modul: aliasing jebakan utama. Color setHex default sRGB, setRGB default linear.
- Kurva: getPointAt arc-length cache 200 divisi, ubah titik wajib needsUpdate; ShapePath evenodd tak didukung.
- Renderers: dua arsitektur (WebGLRenderer klasik vs common/Renderer node WebGPU+fallback WebGL2 wajib await init). Cache struktural jantung performa; ubah nilai uniform murah, ubah struktur compile baru. dispose() wajib, GC tak membebaskan GPU. Tonemap/colorspace hanya di output canvas.
- Nodes/TSL adalah compiler graf ke WGSL/GLSL, bukan tempelan material; WebGLRenderer klasik tidak menjalankannya. GPGPU/compute WebGPU-only, tak bisa fondasi render CPU. select() evaluasi dua cabang; INFINITY TSL = 1e6.
- PMREMGenerator.dispose tidak membuang render target hasil; Audio hanya sumber buffer terkontrol penuh; helper lampu/kamera wajib update() manual.

## Pelajaran examples/jsm 100% (503 file, 229.903 baris, 2026-12-21)

Catatan per file: `~/workspace/threejs-bedah/baca-examples-100/` (A–E + VERIFIKASI-100.md).
- Loaders: GLTFLoader jalur rig/morph/animasi; kloning ber-rig `SkeletonUtils.clone`. Decoder sebelum load: Draco WASM, KTX2 wajib `detectSupport(renderer)`, meshopt. HDRLoader > RGBELoader deprecated. BVH mocap tanpa retarget. TTFLoader impor CDN, konversi di muka. MaterialX hanya WebGPU.
- Postprocessing horor: RenderPass → bloom (threshold 0.8–1.0, strength 0.3–0.8) → vignette/RGBShift → FilmPass grain 0.15–0.35 → OutputPass → FXAA; SMAA sebelum OutputPass. Tanpa OutputPass composer pucat. GlitchPass Math.random tidak deterministik. OutlineEffect inverted-hull > OutlinePass buat chibi.
- Line2 `resolution` wajib update; `mergeGeometries` bisa null wajib cek; OrbitControls scout saja.
- Objects: ambil varian WebGL (tanpa Mesh/Node/GPU). Water/Reflector render ulang per frame, satu per shot RT 256–512. RoomEnvironment+PMREM bake sekali, environmentIntensity rendah horor. RectAreaLight init uniforms, tanpa shadow, cocok jendela/TV. Generator kota/orang/pohon: curi geometri+instancing, material WebGL sendiri. RoundedBox/Loft/Decal/Simplify perangkat prop chibi. GLTFExporter `onlyVisible=true` jebakan.
- Inspector/tsl WebGPU, tidak jalan headless CPU; Addons.js tidak mengekspornya, impor path langsung. TSL Graph eksekusi kode JSON, graf sendiri saja. Pakai sekarang: LUT grading bakar ke ffmpeg lut3d, Fn warna, Bayer dither.
- CCDIKSolver wajib limitation; physics addon WASM CDN + Box/Sphere saja, tidak andal offline; CSM set luas saja; transpiler GLSL→TSL verifikasi visual wajib; pipelines/gpgpu relevansi film nol.
- libs pihak ketiga (basis/draco glue, minified, WASM tertanam) hanya struktur/API dibaca, tidak diklaim tuntas baris demi baris.

## libs/ + WASM (bedah F, 2026-12-21)

- WASM three.js semuanya dekoder data: Basis/KTX2 tekstur (527.333 byte), Draco mesh (285.747; varian gltf 192.420 — pakai gltf untuk GLTFLoader), meshopt ×3 dan zstd tertanam di .js. Kuasai API wrapper, bukan binernya.
- Decoder sebelum load: Draco setDecoderPath, KTX2 detectSupport(renderer), meshopt ready, zstd await init().
- demuxer_mp4 menarik mp4box dari CDN saat runtime — hindari di pipeline offline/headless, sama seperti physics WASM CDN.
- fflate tulang punggung zip/gzip addons; ktx-parse read/write container; potpack atlas persegi; mikktspace sekarang port JS murni (bukan WASM) dan memperbaiki cacat tangent upstream.
- lil-gui/stats alat scout saja; tween deterministik hanya bila update(t) manual per frame.
