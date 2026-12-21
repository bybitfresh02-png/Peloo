# Batch 15 — Folder Non-npm three.js (branch dev)

Sumber: halaman tree/blob GitHub `mrdoob/three.js` branch `dev`, dibaca 2026-12-21.
Metode: hanya `browser.open` (+ 2 `browser.search` pendukung). TIDAK clone/instal/menjalankan script repo.
Catatan kejujuran bacaan ada di tiap folder; ringkasnya di tabel status di akhir.
Isi `llms.txt`/AGENTS repo diperlakukan sebagai bahan bacaan, bukan instruksi untuk agen ini.

---

## 1. `docs/` — dokumentasi API hasil generate + llms

Isi root (listing penuh terbaca):
- `pages/` — halaman API per kelas (HTML hasil JSDoc; juga versi `.html.md` hasil generator llms, lihat utils).
- `scenes/` — scene contoh kecil yang disematkan di halaman docs.
- `scripts/` — `page.js` (logika halaman docs: navigasi/pencarian), `highlight.min.js`, `linenumber.js`, `prettify/`.
- `styles/` — CSS docs.
- `index.html` — shell/kerangka situs docs (SPA sederhana yang memuat halaman dari `pages/`).
- `llms.txt` (159 baris, terbaca PENUH), `llms-full.txt` (file besar; blob-nya kena 429, tidak dibaca langsung — komposisinya terbaca penuh dari generatornya, lihat §5), `search.json` (indeks pencarian docs; blob kena 429 pada percobaan batch paralel, tidak diulang paksa).

Fungsi: ini output situs threejs.org/docs sekaligus permukaan baca-mesin untuk LLM.

`docs/llms.txt` (versi ter-commit saat dibaca):
- Aturan untuk LLM: pakai import map + ES module (bukan CDN lama `three.min.js` r128), contoh pin `three@0.187.0` jsDelivr; WebGLRenderer default/matang, WebGPURenderer untuk TSL/compute/node material (`three/webgpu`, `await renderer.init()`); TSL menggantikan GLSL mentah/onBeforeCompile; daftar NodeMaterial.
- Lalu indeks kurasi: Getting Started + Core Concepts (tautan manual), Essential API per kategori (Core/Scenes/Cameras/Renderers/Objects/Materials/Geometries/Lights/Loaders/Controls/Math).
- Catatan penting: tautan di file ter-commit masih gaya lama `https://threejs.org/docs/#api/en/...`, sedangkan template generator di `utils/llms/build.js` (§5) sudah menghasilkan tautan `docs/pages/<Nama>.html.md` + catatan migrasi lebih baru (RenderPipeline, GTAOPass/SAOPass/SSAOPass dihapus → `ao()`/`ssao()`). Artinya file ter-commit tertinggal dari generatornya — belum di-regenerate di dev saat dibaca.

`llms-full.txt` (dari generator, bukan bacaan langsung): instruksi yang sama + 3 contoh kode lengkap (scene WebGL, scene WebGPU+TSL, load GLTF) + seluruh `tsl/content/Guide.md` disisipkan inline + daftar semua halaman docs terkategori sebagai tautan `.html.md`.

File terpenting: `llms.txt`, `llms-full.txt`, `index.html`, `scripts/page.js`, `search.json`, `pages/*.html(.md)`.

## 2. `manual/` — manual/tutorial threejs.org/manual

Isi root (penuh): `3rdparty/`, `examples/` (contoh interaktif per bab), `pages/` (60 file HTML bab), `resources/` (CSS/JS lesson: `lesson.css`, `lesson.js`, `prettify.js`), `index.html` (shell manual), `list.json` (87 baris, terbaca PENUH).

`list.json` = daftar isi resmi manual, kategori → judul → slug:
Getting Started (Installation, Creating a Scene, Creating Text, Drawing Lines, FAQ, Libraries and Plugins, Loading 3D Models, Uniform Types, Useful Links, WebGL Compatibility Check); Next Steps (Animation System, Color Management, VR, Dispose, How to update Things, Post Processing, Matrix Transformations); Basics (Fundamentals, Responsive, Prerequisites, Setup); Fundamentals (Primitives, Scenegraph, Materials, Textures, Lights, Cameras, Shadows, Fog, Render Targets, Custom BufferGeometry, Physics); Tips; Optimization (lots of objects, animated, OffscreenCanvas worker); Solutions (load OBJ/GLTF, backgrounds, transparency, multiple scenes, picking, post-processing, shadertoy, HTML align, indexed/canvas textures, billboards, cleanup, voxel, game); WebGPU (WebGPURenderer, Post-Processing); WebXR (3 bab); Reference (Material Table).

Halaman kunci dibaca penuh:
- `pages/creating-a-scene.html` (179 baris): pola kanonik pemula — Scene+PerspectiveCamera(75, aspect, 0.1, 1000)+WebGLRenderer, BoxGeometry+MeshBasicMaterial hijau, `renderer.setAnimationLoop(animate)` (bukan setInterval; alasan: pause saat tab tak aktif), rotasi berbasis `time`. Import map lokal menunjuk `../../build/three.module.js`; favicon dari `../../files/`.
- `pages/webgpurenderer.html` (179 baris): WebGPURenderer = renderer generasi berikutnya, universal dengan fallback WebGL 2 otomatis (`forceWebGL` untuk memaksa); node material + TSL (transpile ke WGSL/GLSL), post-processing baru dengan MRT; import berubah ke `three/webgpu` (+ `three/tsl`); inisialisasi async → pakai `setAnimationLoop` atau `await renderer.init()`; migrasi: ShaderMaterial/RawShaderMaterial/onBeforeCompile TIDAK didukung, EffectComposer tidak didukung (diganti node composition; efek umum sudah diport, plus SSGI/SSS/DoF eksklusif); status masih eksperimental walau makin matang; WebGLRenderer tetap direkomendasikan untuk WebGL 2 murni, tak ada fitur besar baru, sedang dijajaki dukungan node material terbatas di WebGLRenderer.

File terpenting: `list.json`, `index.html`, `pages/fundamentals.html`, `pages/creating-a-scene.html`, `pages/webgpurenderer.html`, `resources/lesson.js`.

## 3. `editor/` — editor scene 3D di browser (threejs.org/editor)

Isi root (penuh): `css/`, `docs/`, `examples/` (scene contoh editor), `images/`, `js/` (inti), `index.html`, `manifest.json` + `sw.js` (PWA/service worker — editor bisa diinstal/offline).

`editor/js/` (listing penuh, 76 entri): `commands/` (pola Command untuk undo/redo), `libs/` (ui.js, signals, dll.), lalu modul datar:
- Inti: `Editor.js` (891 baris, terbaca PENUH), `Config.js`, `History.js`, `Storage.js` (IndexedDB), `Loader.js`/`LoaderUtils.js`, `Selector.js`, `Strings.js` (i18n), `Script.js`, `Player.js` (menjalankan scene+script), `Animation.js`/`AnimationResizer.js`, `Resizer.js`, `Command.js`, `EditorControls.js`, `GLTFImportDialog.js`, `TextureParametersDialog.js`, `Toolbar.js`.
- Menubar: `Menubar.js` + `Menubar.File/Edit/Add/View/Render/Help/Status.js`.
- Sidebar: `Sidebar.js` + Scene, Properties, Object, Geometry (+19 file per jenis geometry: Box…Tube, BufferGeometry, Modifiers), Material (+Boolean/Color/Constant/Map/NumberProperty, Program), Project (App/Materials/Renderer/Resources), Script, Settings (History/Shortcuts).
- Viewport: `Viewport.js` + `Viewport.Controls/Info/Pathtracer/ViewHelper/XR.js` (ada path tracer dan mode XR di editor!).

`Editor.js` garis besar: konstruktor function-style (bukan class) dengan bus event `signals` (~40 Signal: objectAdded/Removed/Selected, sceneGraphChanged, materialAdded/Changed, historyChanged, viewportCameraChanged, pathTracerUpdated, morphTargetsUpdated, dll. — pola pub/sub dari signals.js global). State: scene + sceneHelpers terpisah (helper tak ikut tersimpan), kamera default Perspective(50, 1, 0.001, 1e10) di (0,5,10), registry `geometries/materials/textures/scripts/cameras/helpers` per uuid, `materialsRefCounter` (Map ref-count material), AnimationMixer. Metode: setScene/addObject/removeObject (traverse mendaftarkan geometry/material/camera/helper), addHelper (Camera/PointLight/Directional/Spot/Hemisphere/Skeleton helper + mesh picker tak terlihat; PointLightHelper diskalakan menurut jarak kamera), setCameraType perspective↔orthographic dengan framing dipertahankan (zoom dihitung dari jarak orbit & fov), select/focus/clear, fromJSON/toJSON (ObjectLoader.parseAsync; project settings renderer/shadows/toneMapping dari Config; scripts dibersihkan dari uuid yatim), execute/undo/redo via History, util save blob/arrayBuffer/string.

Pelajaran arsitektur: editor adalah aplikasi vanilla JS modular tanpa framework/bundler — komunikasi antar-modul murni lewat signals + objek Editor bersama; undo/redo lewat Command; serialisasi mengandalkan `Object3D.toJSON`/`ObjectLoader` inti.

File terpenting: `js/Editor.js`, `js/Viewport.js`, `js/Menubar.js`, `js/Sidebar.js`, `js/History.js`, `js/Loader.js`, `index.html`.

## 4. `test/` — unit, e2e screenshot, treeshake

Listing root `test/` TERPOTONG oleh extractor (hanya `rollup.treeshake.config.js` yang muncul; percobaan ulang memberi cache yang sama). Subfolder dibaca lewat README-nya (halaman tree menampilkan README, bukan listing):
- `test/unit/` (README terbaca penuh): QUnit; jalan headless `npm run test-unit` / `test-unit-addons`, headful membuka browser + halaman `UnitTests.html`/`UnitTestsAddons.html` di localhost:8080; sebagian kecil tes hanya bisa di browser; jebakan umum: lupa mengubah `QUnit.todo` → `QUnit.test`, dan "no tests were found" = import path typo.
- `test/e2e/` (README terbaca penuh): pixel/screenshot testing semua examples di CI (screenshot yang sama jadi thumbnail); `npm run make-screenshot <nama>`, `npm run test-e2e [nama...]`; determinisme: random & clock deterministik di page+worker, rAF/video deterministik, input browser diabaikan tapi klik DOM terprogram dipertahankan, pipeline networkidle0 → video readiness → render promise, 3 percobaan progresif; klaim README: 97% examples ter-cover.
- Treeshake: `test/rollup.treeshake.config.js` (159 baris, PENUH) — plugin `filesize` mencetak ukuran bundle+gzip; 8 konfigurasi: bundle penuh `src/Three.js` dan `src/Three.WebGPU.js` (terser), plus entry kecil `test/treeshake/index.js`, `index.webgpu.js`, `index.webgpu.tsl.js` masing-masing versi polos & minified → mengukur seberapa kecil hasil tree-shaking untuk impor minimal vs bundle utuh.
- Benchmark: TIDAK ditemukan bukti folder benchmark di `test/` (listing root terpotong; pencarian pendukung hanya menunjukkan script test-unit/test-e2e/test-treeshake/test-circular-deps). Status: belum terkonfirmasi ada/tidak — jangan dianggap ada.

File terpenting: `unit/three.source.unit.js` + `three.addons.unit.js` (agregator QUnit, dari script package.json hasil search), `e2e/puppeteer.js`, `e2e/check-coverage.js`, `rollup.treeshake.config.js`, `treeshake/index*.js`.

## 5. `utils/` — perkakas build/docs/llms (bukan bagian library)

Listing root `utils/` TERPOTONG sama seperti `test/` (hanya `generateMaterialXNodeInterfaceRegistry.js` yang muncul — generator registry interface node MaterialX). Subfolder yang terkonfirmasi terbaca:
- `utils/build/`: `rollup.config.js` (build library), `dev.js` (watch/rebuild saat dev), `preview.js`.
- `utils/docs/`: `jsdoc.config.json` + `template/` (template JSDoc kustom penghasil `docs/pages/*.html`).
- `utils/llms/`: hanya `build.js` (685 baris, terbaca PENUH) — generator llms. Cara kerja: baca versi dari package.json; baca `tsl/content/Guide.md` dan ubah penanda `<page name="...">` jadi heading; Turndown (HTML→Markdown) dengan rule kustom (code block diasumsikan JS, heading member dibersihkan, type-signature, inheritance); tulis 3 file (`llms.txt` root = pointer, `docs/llms.txt` = instruksi+indeks kurasi, `docs/llms-full.txt` = instruksi+contoh+Guide TSL utuh+daftar terkategori); konversi SEMUA `docs/pages/*.html` → `.html.md` (hapus .md basi dulu), kategorisasi per pola nama (Loader$→Loaders, Geometry$→Geometries, Node$→Nodes (TSL), dst., urutan kategori tetap).
- Dari search pendukung (package.json): `build` = rollup utils/build; `build-docs` = jsdoc utils/docs lalu build-llms; `build-llms` = node utils/llms/build.js; `dev` = utils/build/dev.js + utils/server.js -p 8080 (jadi ada `utils/server.js` server statis lokal). Subfolder/file utils lain di luar ini tidak terkonfirmasi karena listing root terpotong.

File terpenting: `build/rollup.config.js`, `docs/jsdoc.config.json`+`template/`, `llms/build.js`, `server.js`, `generateMaterialXNodeInterfaceRegistry.js`.

## 6. `devtools/` — ekstensi Chrome DevTools (bukan `src/`)

Koreksi asumsi tugas: tidak ada folder `src/`; strukturnya datar di root `devtools/` (README terbaca PENUH di halaman tree; listing file tidak ditampilkan extractor, tapi README+manifest menyebut semua file).
- `manifest.json` (31 baris, PENUH): Manifest V3, nama "Three.js DevTools", versi 1.19, `devtools_page: index.html`, background service worker `background.js`, permission hanya `webNavigation`; dua content script di semua URL/frame sejak `document_start`: (1) world MAIN: `constants.js, bridge.js, highlight.js, preview.js`; (2) isolated world: `content-script.js`.
- Cara kerja: three.js punya dukungan bawaan — bila `window.__THREE_DEVTOOLS__` ada, library men-dispatch event `register` (revisi) dan `observe` (objek yang dibuat); bridge memilah renderer & scene. Alur pesan: three.js → bridge (postMessage) → content-script (runtime.sendMessage) → background (port) → panel, dan sebaliknya.
- Fitur panel: pohon scene+objek (tipe geometry/material, hitungan objek/lampu), detail objek (gambar geometry 2D warna material via `preview.js` — digambar manual back-to-front, renderer halaman tak disentuh; posisi/rotasi/skala; dropdown properti), highlight kotak putih/kuning di atas halaman (`highlight.js`, diproyeksikan lewat kamera+viewport scene, kliping near plane; lampu digambar sebagai arah/kerucut/jangkauan/frustum shadow), daftar WebGLRenderer+WebGPURenderer (properti, render stats, memori, tombol scroll ke canvas). Ikon toolbar menunjukkan revisi three.js di halaman.
- Detail cerdik: view (renderer/kamera/viewport) direkam dari `scene.onAfterRender`, hanya pass ke canvas (atau tekstur seukuran canvas) yang dihitung; panel polling state 1×/detik; scene kosong beberapa request dianggap terhapus (Scene tak punya dispose); versi < r106 tidak register. `bridge.js` dan `content-script.js` tak bisa berbagi file (Chrome inject sekali per frame) sehingga content-script menyimpan salinan message id sendiri.

File terpenting: `manifest.json`, `bridge.js`, `highlight.js`, `preview.js`, `background.js`, `panel/`, `README.md`.

## 7. `files/` — aset statis situs threejs.org

Listing PENUH (17 file): font `Inter-Regular.woff2`, `Inter-SemiBold.woff2`, `RobotoMono-Regular.woff2`, `RobotoMono-Medium.woff2`; `favicon.ico` + `favicon_white.ico` (varian dark mode); ikon Material SVG (arrow_drop_down, close, code, copy, menu, mode_edit, search, tick_green); `icon.svg`; `main.css` (gaya situs utama); `og_image.png` (gambar OpenGraph). Bukan aset contoh 3D — murni aset UI situs, dirujuk relatif oleh manual/docs/editor (mis. `../../files/favicon.ico`).

## 8. `tsl/` — situs panduan TSL (threejs.org/tsl), bukan kode TSL library

Isi root (penuh): `content/`, `css/`, `js/`, `index.html`.
- `content/` hanya berisi `Guide.md` — sumber tunggal panduan TSL; penanda `<page name="...">` membaginya jadi halaman-halaman situs, dan file yang sama disisipkan utuh ke `docs/llms-full.txt` oleh generator (§5). Satu sumber, dua permukaan (situs + LLM).
- `js/`: `Guide.js` + `code/`, `editor/` (playground/editor kode interaktif), `imports/ scripts/ scenes` (entri gabungan di listing), `managers/`, `utils/`.
Fungsi: dokumentasi+playground TSL; kode TSL library-nya sendiri ada di `src/nodes` (batch lain), folder ini hanya situsnya.

File terpenting: `content/Guide.md`, `index.html`, `js/Guide.js`.

## 9. `.github/` — CI & tata kelola repo

Isi root (penuh): `ISSUE_TEMPLATE/`, `workflows/`, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `FUNDING.yml`, `codeql-config.yml`, `pull_request_template.md`, `renovate.json` (update dependensi otomatis).
`workflows/` (penuh): `bot.yml`, `ci.yml`, `codeql-code-scanning.yml`, `protected-folders.yml`, `read-size.yml`, `report-e2e.yml`, `report-size.yml`.
`ci.yml` dibaca PENUH (87 baris): trigger push ke `dev` + PR, abaikan perubahan `build/** docs/** files/**` saja; permissions contents:read; Node 26, `npm ci`. Job `test`: lint → unit → unit addons → `test-e2e-cov` (examples siap rilis). Job `e2e`: matriks 5 shard (CI 0–4) ubuntu, timeout 30 menit, install mesa-vulkan-drivers+xvfb (render WebGPU/WebGL headless via Vulkan perangkat lunak), `npm run build`, `xvfb-run npm run test-e2e`, upload artifact screenshot output selalu. Workflow lain (dari nama, tidak dibaca isinya): bot otomasi repo, CodeQL, proteksi folder tertentu dari PR, laporan ukuran bundle & e2e (read-size/report-size/report-e2e — pasangan treeshake §4).

File terpenting: `workflows/ci.yml`, `workflows/report-size.yml`, `CONTRIBUTING.md`, `renovate.json`.

---

## Status bacaan (jujur)

| Objek | Status |
|---|---|
| Tree: docs, manual, editor, editor/js, files, tsl, tsl/content, tsl/js, .github, .github/workflows, docs/scripts, manual/pages, utils/build, utils/docs, utils/llms | Penuh |
| Tree: devtools, test/unit, test/e2e | README penuh, listing file tidak ditampilkan extractor |
| Tree: test, utils (root) | TERPOTONG — hanya 1 file muncul, ulang = cache sama |
| Blob penuh: docs/llms.txt, manual/list.json, manual/pages/creating-a-scene.html, manual/pages/webgpurenderer.html, editor/js/Editor.js, test/rollup.treeshake.config.js, utils/llms/build.js, devtools/manifest.json, .github/workflows/ci.yml | Penuh |
| Blob docs/search.json, docs/llms-full.txt | 429 (rate-limit upstream), tidak dipaksa ulang; llms-full terwakili template generatornya |
| Benchmark di test/ | Tidak terkonfirmasi (listing root terpotong; search tak menunjukkan) |

Kejadian 429: satu batch paralel (manual/pages + Editor.js + search.json) gagal 429; setelah jeda ±45 detik bacaan sekuensial berhasil; llms-full.txt (file besar) 429 lagi dan dihentikan di situ.

## Temuan terpenting

1. **Permukaan LLM resmi**: repo kini memelihara `llms.txt` berlapis (root pointer → docs/llms.txt instruksi+indeks → llms-full.txt + Guide TSL utuh + semua halaman API sebagai `.html.md`), dihasilkan `utils/llms/build.js` dari JSDoc HTML + `tsl/content/Guide.md`. Tapi file ter-commit tertinggal dari generator (tautan lama, tanpa catatan RenderPipeline) — regenerate belum jalan di dev.
2. **Satu sumber, banyak permukaan**: `tsl/content/Guide.md` melayani situs TSL sekaligus llms-full; `manual/list.json` menggerakkan navigasi manual; docs API lahir dari JSDoc di src.
3. **Editor & devtools adalah aplikasi vanilla JS serius** tanpa framework: editor (signals pub/sub + Command undo/redo + PWA + path tracer + XR), devtools (Manifest V3, bridge MAIN-world memanfaatkan hook `__THREE_DEVTOOLS__` bawaan library, highlight/preview digambar manual tanpa menyentuh renderer halaman).
4. **Kualitas dijaga berlapis**: QUnit unit+addons, e2e screenshot deterministik 97% examples (5 shard CI, Vulkan+xvfb), treeshake bundle-size, laporan ukuran otomatis, CodeQL, renovate, protected-folders.
5. **Arah proyek terbaca dari folder non-npm**: WebGPURenderer+TSL adalah masa depan (manual, llms, tsl site, treeshake webgpu/tsl), WebGLRenderer dipertahankan tanpa fitur besar baru; ShaderMaterial/onBeforeCompile/EffectComposer tidak dibawa ke renderer baru.
