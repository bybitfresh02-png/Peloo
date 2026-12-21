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
