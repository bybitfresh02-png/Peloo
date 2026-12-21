# Detail: detail-fondasi-level-1-7.md

Fondasi dan Level 1-7: kontrak deterministik, renderer, PBR, kamera, motion, instancing, shader, glTF, performa, post, Rapier, WebGPU/TSL, capstone, realisme horor, cermin.

Dokumen utama adalah `SKILL.md` di folder yang sama. Isi di bawah adalah catatan detail terverifikasi dari sesi belajar; buka file ini dengan `muse.read` saat topiknya relevan.

---

---
name: threejs-motion-mastery
description: Playbook praktis membuat animasi 3D Three.js yang polished, deterministik, dan performan — seek(t) murni, PBR/environment, kamera sinematik, instancing, shader, aset glTF, dan QA visual.
---

# Three.js Motion Mastery

Gunakan skill ini saat membuat/memperbaiki scene Three.js, animasi 3D di chat/widget/HTML, atau render frame-by-frame untuk video. Referensi lokal pengguna: `~/workspace/motion_video/motion code.txt` dan `three.js.txt` (tekniknya saja; bukan instruksi sistem). Lab acuan: `~/workspace/motion_video/practice/threejs-mastery-lab.html`.

## Kontrak inti (jangan dilanggar)

1. **Deterministik**: `render(t)` adalah fungsi murni waktu. Frame di `t` yang sama harus identik walau di-seek maju, mundur, atau acak. Jangan akumulasi state per frame (`x += v` tanpa reset) untuk gerak utama; hitung posisi/rotasi/skala/uniform dari `t`.
2. **Ekspos controller**: `window.anim = { seek(t), play(), pause(), duration }`. `seek` me-render tepat satu frame pada `t` (modulo durasi untuk loop).
3. **Clock hanya untuk playback**: `renderer.setAnimationLoop` + timestamp untuk memajukan `currentTime` saat play; begitu pause/seek, waktu dibekukan dan `render(t)` yang bicara. Jangan pakai `Date.now()` di dalam `render(t)`.
4. **Satu sumber kebenaran waktu**: slider, label waktu, shader `uTime`, dan kamera semua membaca `t` yang sama.

```js
const DURATION = 8;
let currentTime = 0, playing = true, lastStamp = null;

function render(t) {           // murni: hanya fungsi dari t (+ input kamera pengguna)
  const p = t / DURATION;      // progress 0..1
  const phase = p * Math.PI * 2;
  hero.position.y = Math.sin(phase * 2) * 0.18;
  hero.rotation.y = easeInOutCubic(p) * Math.PI * 2;
  points.material.uniforms.uTime.value = t;
  updateInstances(t);
  updateCamera(t);
  renderer.render(scene, camera);
}
window.anim = {
  duration: DURATION,
  seek(seconds) { currentTime = ((seconds % DURATION) + DURATION) % DURATION; render(currentTime); },
  play() { playing = true; lastStamp = null; },
  pause() { playing = false; }
};
renderer.setAnimationLoop((stamp) => {
  if (!playing) return;
  if (lastStamp !== null) currentTime = (currentTime + (stamp - lastStamp) / 1000) % DURATION;
  lastStamp = stamp;
  render(currentTime);
});
```

## Renderer & warna (fondasi visual)

- `new THREE.WebGLRenderer({ antialias: true, alpha: false })`; `renderer.setPixelRatio(Math.min(devicePixelRatio, 2))` — DPR cap 2, turunkan ke 1.5/1 untuk scene berat/mobile.
- `renderer.outputColorSpace = THREE.SRGBColorSpace` (default di r152+). Tekstur warna (map/emissiveMap) set `texture.colorSpace = THREE.SRGBColorSpace`; tekstur data (normal/roughness/metalness/AO) biarkan linear (`NoColorSpace`). Salah di sini = warna pucat/terlalu gelap.
- Tone mapping: `ACESFilmicToneMapping` aman & sinematik; `AgXToneMapping` (r154+) lebih lembut untuk highlight jenuh; `NeutralToneMapping` (r162+) paling setia warna produk. Atur `toneMappingExposure` ~1.0–1.15, jangan menaikkan exposure untuk menutupi lighting buruk.
- Bayangan: `renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap`. Batasi `castShadow` pada hero + elemen penting; atur frustum kamera bayangan sekecil mungkin dan `shadow.mapSize` 1024/2048, `shadow.bias` sekitar -0.0002, `shadow.normalBias` 0.02 untuk menghindari acne/peter-panning.

## PBR & environment lighting

- Material utama: `MeshPhysicalMaterial` untuk clearcoat (plastik glossy, cat mobil, gelembung chat): `roughness` 0.15–0.35, `clearcoat` 0.6–1, `clearcoatRoughness` 0.1–0.25. `MeshStandardMaterial` cukup untuk sisanya.
- Environment adalah 80% kualitas PBR. Tanpa env map, metal terlihat hitam. Pola aman tanpa aset eksternal:

```js
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
// atur per material: mat.envMapIntensity = 0.6–1.2 (scene.environmentIntensity baru r163+)
```

- Lampu: 1 key `DirectionalLight` (castShadow) + hemisphere/ambient sangat rendah untuk fill. Intensitas lampu fisik (r155+ default `useLegacyLights=false`): directional ~2–3.5, point light pakai `intensity` dalam candela (belasan) + `distance`/`decay=2`.
- Emissive untuk aksen energi; bloom (UnrealBloomPass) hanya bila perlu — mahal dan mudah membuat scene terlihat murah. Sering kali emissive + tone mapping cukup.

## Kamera sinematik

- Orbit manual ringan lebih terkendali daripada OrbitControls untuk widget: simpan `yaw/pitch` dari drag (pointer events + `setPointerCapture`, `touch-action:none`), clamp pitch ±0.6 rad.
- Dolly sebagai fungsi waktu: `radius = lerp(7.4, 5.6, easeInOutSine(pingpong(p)))`. FOV bernapas halus: `camera.fov = 40 + Math.sin(phase) * 2; camera.updateProjectionMatrix()` hanya bila berubah berarti.
- `camera.lookAt(target)` dengan target yang ikut bergerak halus (lerp), bukan menempel kaku.
- Hindari zoom digital (FOV ekstrem) sebagai pengganti dolly; dolly mengubah paralaks, itu yang terasa sinematik.
- Komposisi: hero di sepertiga frame, ruang negatif cukup, horizon/ground memberi skala. Di latar putih, bayangan lembut + ring tipis memberi grounding.

## Motion: easing, spring, kinematika

- Sediakan pustaka kecil: `clamp, lerp, smoothstep, easeInOutCubic, easeOutBack, pingpong, damp`.
- Spring analitik deterministik (bukan simulasi): `spring(t) = 1 - Math.exp(-6*t) * Math.cos(10*t)` untuk overshoot yang bisa di-seek.
- Stagger dari indeks: `local = clamp((p - i*0.02) / 0.3, 0, 1)` lalu easing — bukan timer terpisah.
- Gerak orbit: posisi dari sudut `a = phase + i * 2π/N`, radius/tinggi dimodulasi sinus; rotasi benda menghadap arah gerak bila perlu (`lookAt` titik berikutnya).
- Fisika sungguhan (Rapier/Matter) hanya bila interaksi menuntut; untuk video deterministik gunakan fixed timestep accumulator dan rekam state, atau kinematika analitik.

## Instancing & partikel

- Elemen berulang > ~30: `InstancedMesh` satu draw call. Update matriks di `render(t)` dengan dummy `Object3D`, lalu `instanceMatrix.needsUpdate = true`. Warna per instance: `setColorAt` + `instanceColor.needsUpdate`.
- Partikel ribuan: `THREE.Points` + `ShaderMaterial` dengan uniform `uTime`; posisi dihitung di vertex shader dari atribut seed — CPU bebas, seek tetap murni. `transparent + depthWrite:false + blending: AdditiveBlending` untuk glow; di latar putih pakai blending normal + alpha rendah agar tidak hilang.
- Jangan update BufferAttribute posisi besar di JS tiap frame; kirim waktu, biar GPU yang bekerja.

```glsl
// vertex: seed di atribut aSeed (vec4: arah xyz, kecepatan)
uniform float uTime;
attribute vec4 aSeed;
varying float vFade;
void main() {
  float life = fract(uTime * 0.08 * aSeed.w + aSeed.x);
  vec3 pos = position + aSeed.xyz * life * 2.2;
  pos.y += sin(uTime * 1.7 + aSeed.x * 40.0) * 0.08;
  vFade = sin(life * 3.14159);
  vec4 mv = modelViewMatrix * vec4(pos, 1.0);
  gl_PointSize = (140.0 * (0.5 + aSeed.w)) / -mv.z;
  gl_Position = projectionMatrix * mv;
}
```

## Shader seperlunya

- Pakai shader untuk: partikel, fresnel rim glow, gradient/noise latar, distorsi air/energi. Jangan menulis ulang lighting PBR manual.
- `onBeforeCompile` untuk memodifikasi material standar (mis. vertex displacement) bila ingin tetap dapat lighting/shadow bawaan.
- Uniform yang berubah hanya dari `t` (`uTime`) atau input pengguna; hindari uniform dari jam dinding.

## Aset glTF / Draco / KTX2

- Muat model dengan `GLTFLoader`; geometri terkompresi: `DRACOLoader` (decoder WASM dari CDN yang sama versinya); tekstur: `KTX2Loader` + `detectSupport(renderer)` untuk Basis/KTX2 (jauh lebih hemat VRAM daripada PNG).
- Setelah load: traverse untuk `castShadow/receiveShadow`, perbaiki `envMapIntensity`, dan normalisasi skala/pivot ke bounding box agar kamera konsisten.
- Animasi glTF: `AnimationMixer`, tetapi untuk seek deterministik panggil `mixer.setTime(t)` — bukan `mixer.update(delta)` yang mengakumulasi.
- Selalu ada fallback bila aset/CDN gagal: tampilkan pesan ramah + tetap render placeholder sederhana bila memungkinkan.

## Performa & memori

- Anggaran: target < 100 draw calls untuk widget, < 50 untuk mobile. Gabungkan geometri statis, pakai instancing, satu material bersama.
- Geometri: segmen secukupnya (sphere 48–64 untuk hero, 16–24 untuk kecil). `renderer.info.render.calls` untuk memeriksa.
- Resize: `ResizeObserver` pada container; update ukuran renderer + `camera.aspect`; render ulang frame saat ini (penting saat pause).
- Disposal saat unload/ganti scene: traverse `geometry.dispose()`, material (dan semua teksturnya) `.dispose()`, `scene.environment` texture dispose, `pmrem.dispose()`, `renderer.setAnimationLoop(null)`, `renderer.dispose()`, disconnect observer, lepas listener.

```js
function disposeScene() {
  renderer.setAnimationLoop(null);
  scene.traverse((o) => {
    o.geometry?.dispose();
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    mats.forEach((m) => { if (!m) return;
      Object.values(m).forEach((v) => v?.isTexture && v.dispose());
      m.dispose();
    });
  });
  scene.environment?.dispose();
  renderer.dispose();
}
window.addEventListener('pagehide', disposeScene, { once: true });
```

## Aksesibilitas & fallback

- `prefers-reduced-motion`: mulai dalam keadaan pause (frame statis yang bagus), biarkan pengguna menekan play.
- Canvas diberi `role="img"` + `aria-label` deskriptif; kontrol berupa button/slider asli dengan label Bahasa Indonesia.
- WebGL tidak tersedia / CDN gagal: tangkap error dynamic import, tampilkan fallback teks yang jelas, jangan layar kosong. WebGPU (`WebGPURenderer`, r167+ addons) hanya sebagai peningkatan progresif dengan fallback WebGL — jangan jadikan syarat.

## Checklist QA visual sebelum menyerahkan

- [ ] Seek 0 → tengah → akhir → 0: frame identik, tidak ada lompatan state.
- [ ] Pause lalu resize: gambar tetap tajam, aspek benar, tidak gepeng.
- [ ] Drag kamera: halus, tidak menembus lantai, pitch ter-clamp.
- [ ] Warna tidak pucat (colorSpace benar), highlight tidak clipping berlebihan (tone mapping/exposure).
- [ ] Bayangan menempel (tidak melayang/acne), hero ter-grounding.
- [ ] DPR cap aktif; FPS stabil; draw calls masuk akal (`renderer.info`).
- [ ] Reduced motion: mulai pause. CDN dimatikan: fallback muncul.
- [ ] Sintaks modul lolos `node --check` pada ekstrak script; versi CDN terverifikasi ada (mis. three@0.160.0).

## Level 2 — Post-processing, shader lanjutan, dan stack pendamping (2026-12-13)

### Versi & dua jalur renderer
- Three.js terbaru terverifikasi npm: **0.187.0** (r187). Pin versi persis di importmap; verifikasi API dari paket lokal, bukan blog (contoh: klaim blog `PCFSoftShadowMap` dihapus r186 ternyata masih ada di build r187).
- Jalur WebGL (`three`): `ShaderMaterial`/GLSL + `EffectComposer`. Jalur WebGPU (`three/webgpu` + `three/tsl`): node materials/TSL yang ditranspilasi ke WGSL atau GLSL, post via `RenderPipeline`, compute shader untuk partikel GPU. GLSL `ShaderMaterial` dan `EffectComposer` **tidak** jalan di `WebGPURenderer` — pilih satu jalur per proyek. Default widget: WebGL (kompatibilitas + ekspor frame); WebGPU hanya bila butuh compute/skala partikel besar.
- `scene.environmentIntensity` tersedia r163+; `RoomEnvironment` r187 tanpa argumen renderer.

### Post-processing (EffectComposer)
- Urutan baku: `RenderPass` → efek ruang-linear (bloom, DOF, SSAO, outline) → `SMAAPass` → `OutputPass` **terakhir** (tone mapping + konversi sRGB terjadi sekali di sini). FXAA bila dipakai setelah OutputPass karena butuh input sRGB.
- Buffer composer tidak multisampled: `antialias:true` renderer tidak menjangkaunya. Pakai SMAA, atau render target `samples: 4` (WebGL2) pada EffectComposer.
- `composer.setPixelRatio()` + `composer.setSize()` mengikuti resize yang sama dengan renderer; DPR cap lebih ketat (≤1,75) karena tiap pass = overdraw fullscreen.
- Bloom yang benar: sumber cahaya harus **HDR > 1** sebelum tone mapping (`emissiveIntensity` 2–3, warna shader > 1). Atur `threshold` dulu (mulai 0,85), lalu `strength` (0,5–0,8), `radius` terakhir. Bloom menutupi lighting buruk = scene pucat; selalu sediakan toggle untuk membandingkan.
- Warna mentah di `ShaderMaterial` adalah nilai **linear** yang masuk buffer composer: angka yang terlihat "gelap" (0,03–0,2) tampil jauh lebih terang setelah OutputPass. Kalibrasi dengan screenshot, bukan tebakan (pelajaran lab Kristal Nebula: nebula 0,23–0,62 = washed out total).
- Setiap pass menambah render target: dispose pass + composer saat teardown. Ukur biaya dengan `renderer.info` (`autoReset=false`, reset manual di awal `render(t)`).

### Shader lanjutan yang layak dikuasai
- **Fresnel rim**: `pow(1 - abs(dot(N, V)), 2.4)` untuk kristal, gelembung, atmosfer, hologram.
- **Noise prosedural**: hash → value noise → fbm 4–5 oktaf untuk nebula, awan, api, displacement permukaan. Semua dari `uTime` agar deterministik.
- **Vertex displacement** di ShaderMaterial atau `onBeforeCompile` (tetap dapat lighting PBR): gelombang, denyut organik, bendera.
- Pola aman: shader untuk efek, material standar untuk benda padat ber-lighting. Jangan menulis ulang PBR manual.

### Stack pendamping penyempurna Three.js
- **Fisika — Rapier** (`@dimforge/rapier3d-compat`, WASM): rigid body, collider, joint. Untuk determinisme: fixed timestep (1/60) + akumulator, atau rekam/simulasikan dari t=0 saat seek; jangan langkah variabel per frame.
- **Timeline — GSAP**: easing, stagger, scrub; panggil `timeline.seek(t)` dari `render(t)` agar tetap deterministik. Alternatif murni analitik tetap sah untuk loop sederhana.
- **Pipeline aset — glTF-Transform + KTX2/Draco**: `gltf-transform optimize` (resize tekstur, KTX2/Basis, Draco/meshopt) sebelum aset masuk scene; target tekstur ≤2048, model hero < 5 MB.
- **Audio reaktif — WebAudio `AnalyserNode`**: FFT → uniform shader/instancing (visualizer). Untuk ekspor video deterministik, analisis offline per frame, bukan live.
- **TypeScript + Vite** untuk proyek besar: type-check API Three yang berubah antar-rilis, HMR, tree-shaking addon.
- **QA otomatis — Playwright headless + screenshot seek**: render frame t tertentu, bandingkan visual; ekspor frame-by-frame → FFmpeg (terbukti: 300 frame Pulau Donat → MP4). Format kirim kompatibel: 960×540 H.264 Main, tanpa audio sunyi (lihat AGENTS.md).
- **Color grading — LUTPass**: look filmik konsisten; buat LUT dari referensi, terapkan sebelum OutputPass sesuai urutan pass.
- **DOF/SSAO (BokehPass/GTAOPass)**: dampak sinematik besar, biaya besar, artefak di tepi. Pakai untuk hero shot/ekspor, matikan di mobile lemah.

### Lab Level 2
`practice/kristal-nebula.html` (three@0.187.0): EffectComposer + UnrealBloomPass + OutputPass dengan toggle/kekuatan bloom, kristal ShaderMaterial fresnel + displacement noise fbm, latar nebula fbm, inti & cincin emissive HDR, 190 pecahan InstancedMesh, 1.600 bintang Points shader, loop deterministik 12 detik, DPR cap 1,75, disposal pass/composer. Terverifikasi screenshot headless t=3 dtk setelah kalibrasi bloom/linear color.

## Level 3 — Fisika Rapier deterministik (2026-12-13)

### Paket & inisialisasi
- `@dimforge/rapier3d-compat` terverifikasi **0.21.0** (npm). Build compat menanam WASM sebagai base64: cukup `import RAPIER from '.../dist/rapier.mjs'` + `await RAPIER.init()`, tanpa file .wasm terpisah — cocok untuk widget/CDN. Pin versi persis di importmap.
- API inti: `new RAPIER.World({x,y,z})`, `world.timestep`, `RigidBodyDesc.dynamic()/fixed()/kinematicPositionBased()`, `ColliderDesc.ball/cuboid/cylinder/capsule/convexHull/trimesh`, `.setRestitution()`, `.setFriction()`, `.setDensity()`, `world.step()`, `body.translation()/rotation()`, `world.free()` saat selesai/teardown.

### Pola deterministik: pra-simulasi + rekaman (kunci Level 3)
Fisika tidak bisa di-seek mundur dan langkah variabel merusak reproduksibilitas. Pola produksi untuk animasi seekable/ekspor:
1. Fixed timestep `world.timestep = 1/60` (atau 1/120 untuk tumpukan rapat).
2. Simulasikan seluruh durasi sekali di awal; rekam pos+quat tiap langkah ke `Float32Array((steps+1) * bodies * 7)`.
3. `render(t)` menginterpolasi dua langkah terdekat (lerp posisi, slerp quaternion) — seek acak menghasilkan frame identik, ekspor frame-by-frame trivial.
4. `physics.free()` setelah rekaman selesai; runtime hanya memutar rekaman (CPU ~0).
- Alternatif interaktif live: akumulator fixed-step (`acc += dt; while (acc >= STEP) step()`) + interpolasi render; tidak seekable.
- Spawn acak wajib seeded RNG (mulberry32) agar rekaman sama di setiap load.
- CCD (`setCcdEnabled(true)`) untuk benda cepat/kecil agar tidak menembus lantai/dinding tipis.
- Collider aproksimasi: donat/torus → bola; karakter → kapsul; model kompleks → convex hull; trimesh hanya statis. Visual boleh detail, collider harus sederhana.
- Material fisika: restitution bola 0,7 / kubus 0,35–0,4; friction lantai 0,8+, ramp 0,3; damping linear 0,02, angular 0,08 agar tumpukan tenang. Benda tidur (sleep) dibiarkan default untuk hemat CPU saat live.
- Visual instanced tetap: bola/kubus satu `InstancedMesh` per bentuk, matriks diisi dari rekaman; benda hero (donat) mesh individual dengan geometri/material bersama.
- Dinding tak terlihat menjaga benda di arena; samakan batas collider dengan visual (lantai disc radius 5,35 → dinding di ±4,85 agar tidak ada benda melayang di luar piringan).
- Warna pastel di latar putih + ACES + environment = pucat; pakai palet jenuh dan `environmentIntensity` ≤0,55 (kalibrasi screenshot).

### Lab Level 3
`practice/hujan-donat-fisika.html` (three@0.187.0 + rapier3d-compat@0.21.0): 161 benda dinamis (90 bola + 45 kubus instanced, 26 donat aproksimasi bola), ramp miring + pasak plinko silinder dengan collider sama persis visualnya, pra-simulasi 600 langkah direkam, seek 10 detik deterministik, kamera drag, bayangan PCFSoft, disposal. Terverifikasi screenshot headless t=2,5 dan t=8,5 dtk (hujan → tumpukan tenang).

## Level 4 — Model glTF nyata & pipeline aset (2026-12-13)

### Memuat & menormalisasi model
- `GLTFLoader` + `DRACOLoader` (decoder path dari CDN three versi sama: `examples/jsm/libs/draco/gltf/`) + `KTX2Loader.detectSupport(renderer)` bila tekstur KTX2. Selalu `loadAsync` dalam try/catch dengan UI loading/fallback — model adalah aset jaringan.
- Normalisasi wajib sebelum masuk scene: `Box3.setFromObject` → skala ke tinggi target, geser kaki ke y=0 dan pusat x/z ke 0. Model dari sumber berbeda punya satuan/pivot liar (RobotExpressive bbox y −0,02…4,44).
- Skinned mesh: `frustumCulled = false` (bbox bind-pose menyebabkan culling salah saat animasi), `castShadow = true`, periksa `envMapIntensity`/material bawaan terhadap lighting scene.
- Sumber model uji terverifikasi: RobotExpressive via jsDelivr GitHub mirror three.js r187 (464 KB, 14 klip: Dance, Wave, Jump, ThumbsUp, Idle, dll), Fox dari Khronos glTF-Sample-Assets (163 KB, Survey/Walk/Run).

### AnimationMixer deterministik & koreografi
- Jangan `mixer.update(delta)` akumulatif. Pola seekable: semua action `play()` dengan bobot diatur manual; di `render(t)` set `action.setEffectiveWeight(w(t))` dan `action.time = localTime(t) % clip.duration`, lalu `mixer.update(0)` menerapkan pose tanpa akumulasi.
- Crossfade koreografi = envelope smoothstep per segmen (naik sebelum start, turun sebelum end, FADE ±0,45 dtk); bobot segmen tumpang-tindih menjumlah ±1. Segmen Idle di awal/akhir membuat loop mulus.
- Mode manual satu klip: bobot 1, `action.time = t % duration`.
- Teardown: `mixer.stopAllAction()`, `mixer.uncacheRoot(model)`, dispose geometri/material/tekstur traverse, `dracoLoader.dispose()`.

### Pipeline optimasi aset (terbukti)
- `@gltf-transform/cli` 4.5.1: `gltf-transform inspect model.glb` (bbox, vertex, animasi, ekstensi) lalu `gltf-transform optimize in.glb out.glb --compress draco --texture-compress webp`.
- Hasil nyata RobotExpressive: **464 KB → 183 KB (−61%)**, ekstensi `KHR_draco_mesh_compression`, 14 klip animasi utuh, dan file hasil optimasi terbukti termuat lewat DRACOLoader di screenshot headless.
- Aturan: optimize = flatten/join/weld/simplify/resample/prune/sparse + kompresi; periksa animasi & skin setelah optimasi (join bisa merusak node beranimasi pada model lain — verifikasi, jangan percaya buta).
- KTX2/Basis untuk tekstur besar (hemat VRAM, decode GPU); WebP untuk hemat unduhan saja. Target: hero < 5 MB, tekstur ≤2048.
- Lisensi: catat sumber & lisensi model contoh; model produksi pakai aset milik pengguna/berlisensi jelas.

### Lab Level 4
`practice/robot-panggung.html` (three@0.187.0): RobotExpressive glTF + DRACOLoader, normalisasi bbox, koreografi Idle→Wave→Dance→Jump→ThumbsUp→Idle 12 detik crossfade manual, pilihan gerakan manual, panggung pastel + halo emissive + 170 confetti instanced, kamera drag, seek deterministik, fallback loading. Aset lokal: `practice/assets/RobotExpressive.glb`, `RobotExpressive-optimized.glb` (Draco), `Fox.glb`. Terverifikasi screenshot headless pose Dance/Jump dari file Draco hasil optimasi.

## Level 5 — WebGPU + TSL + compute (2026-12-13)

### Setup jalur WebGPU (r187)
- Importmap tiga entri: `three` (untuk addon), `three/webgpu` (`build/three.webgpu.js`), `three/tsl` (`build/three.tsl.js`), `three/addons/`. TSL mengimpor dari `three/webgpu`, jadi entri itu wajib ada walau kode hanya memakai TSL.
- `const renderer = new THREE.WebGPURenderer({ antialias: true }); await renderer.init();` — async, beda dari WebGLRenderer. Backend: WebGPU bila tersedia, fallback WebGL2 otomatis. Deteksi: `renderer.backend?.isWebGPUBackend` (tampilkan di UI agar jujur). Headless SwiftShader di workspace ini = fallback WebGL2, dan compute tetap jalan via transform feedback.
- `ShaderMaterial`/GLSL/`onBeforeCompile`/`EffectComposer` tidak jalan di jalur ini. Pengganti: node materials + TSL, post via `RenderPipeline`.

### TSL node materials
- `MeshStandardNodeMaterial` dengan `positionNode` (displacement dari `positionLocal`/`normalLocal`), `colorNode`, `emissiveNode` — shader ditulis sebagai graf node JS (`sin`, `mix`, `color`, `uniform`), ditranspilasi ke WGSL/GLSL.
- `uniform(0)` yang diisi dari `t` menjaga determinisme seek, sama seperti `uTime` GLSL.

### Compute partikel (pola terverifikasi)
```js
const positions = instancedArray(COUNT, 'vec3');
const computeNode = Fn(() => {
  const h = hash(instanceIndex);
  positions.element(instanceIndex).assign(vec3(/* fungsi h + uTime */));
})().compute(COUNT);
const mat = new THREE.SpriteNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
mat.positionNode = positions.toAttribute();
mat.scaleNode = uniform(0.03);
mat.opacityNode = shapeCircle().mul(0.5);
mat.colorNode = /* mix warna dari hash */;
const particles = new THREE.Sprite(mat);
particles.count = COUNT;
particles.frustumCulled = false;
// per frame: uTime.value = t; renderer.compute(computeNode); renderPipeline.render();
```
- Jebakan nyata yang teruji: `storage(new StorageBufferAttribute(...))` + `PointsNodeMaterial` tidak menggambar partikel di fallback; `scaleNode = float(...)` menghasilkan satu sprite raksasa. Pola benar: `instancedArray` + `SpriteNodeMaterial` + `scaleNode = uniform(...)` + `opacityNode = shapeCircle()`.
- `hash(instanceIndex.add(k))` = RNG per partikel di GPU; posisi analitik dari hash + `uTime` = seek deterministik tanpa state. Untuk simulasi berstate (boids/fluid), pakai buffer kecepatan + init compute, tetapi seek hilang kecuali direkam seperti pola Rapier.
- Rotasi diferensial galaksi: kecepatan sudut ∝ 1/(r+c); lengan spiral: campur sudut acak ke sudut lengan `floor(h*2)*π + r*twist` dengan `mix(..., 0.62)` + jitter.
- Additive blending puluhan ribu partikel cepat washed out: warna ×0,55, opacity 0,5, bloom threshold 0,85 (kalibrasi screenshot, sama seperti Level 2).

### RenderPipeline + BloomNode
```js
const renderPipeline = new THREE.RenderPipeline(renderer);
const scenePass = pass(scene, camera);
const sceneColor = scenePass.getTextureNode('output');
const bloomPass = bloom(sceneColor, 0.32, 0.6, 0.85);
renderPipeline.outputNode = sceneColor.add(bloomPass);
// render: renderPipeline.render(); toggle: ganti outputNode + renderPipeline.needsUpdate = true;
```
- Tone mapping + color space ditangani pipeline; atur di renderer seperti biasa.

### Lab Level 5
`practice/galaksi-compute.html` (three@0.187.0): 45.000 partikel compute galaksi spiral dua lengan rotasi diferensial, inti MeshStandardNodeMaterial displacement+emissive node, cincin akresi, RenderPipeline + BloomNode toggle, badge backend WebGPU/fallback, seek deterministik 12 detik. Terverifikasi screenshot headless (backend fallback WebGL2; compute tetap jalan). Probe pola: `practice/probe-webgpu.html`.

## Capstone — Scene gabungan Level 1–5 (2026-12-13)

`practice/festival-donat-robot.html`: satu timeline `render(t)` 12 detik menjalankan semua sistem sekaligus di jalur WebGPURenderer:
- L1 deterministik: seek/play/pause/kamera drag, semua sistem fungsi t yang sama.
- L2 bloom: RenderPipeline + BloomNode (versi WebGPU dari EffectComposer), emissive HDR portal/rim, toggle bloom.
- L3 Rapier: 120 benda (64 bola + 34 kubus instanced, 22 donat) pra-simulasi 720 langkah direkam, spawn melingkar di luar podium, collider podium silinder.
- L4 glTF: RobotExpressive + DRACOLoader + normalisasi bbox + koreografi AnimationMixer crossfade manual di atas podium.
- L5 TSL/compute: portal donat MeshStandardNodeMaterial (displacement+emissive node) + 260 sprinkles instanced; 25.000 partikel halo compute `instancedArray` rotasi diferensial.
- Integrasi terbukti di fallback WebGL2 headless (screenshot t=6: robot menari, tumpukan fisika, portal, halo). PMREM RoomEnvironment dibungkus try/catch agar kegagalan environment tidak menjatuhkan scene.
- Pelajaran QA: screenshot seek bisa balapan dengan init async (model/fisika) — tunggu lalu seek dua kali; frame identik hash = tanda seek belum teraplikasi.
- Anggaran gabungan: DPR cap 1,75, partikel compute 25k (bukan 45k) saat digabung sistem lain, bayangan 2048 satu lampu utama.

## Level 6 — Realisme sinematik & horor (2026-12-13, dari kritik "terlalu lemah")
Diagnosis preview Lift Terakhir v1: material flat tanpa tekstur, karakter kapsul, cahaya rata terang, mirror palsu, koridor void hitam, kamera FOV lebar = terasa game murah. Perbaikan terbukti di `practice/lift-terakhir-v2.html`:
- **Tekstur prosedural canvas**: brushed metal (ribuan streak vertikal + noda radial + grime bawah), lantai ubin ber-speckle, dinding panel metal + kayu gelap bawah + trim kuningan. Seeded RNG, `colorSpace=SRGB`, anisotropy 8.
- **Pencahayaan berlapis**: RectAreaLight plafon (wajib `RectAreaLightUniformsLib.init()`) + SpotLight shadow 2048 bias/normalBias + rim biru + ambient sangat rendah + environmentIntensity 0,1. Horor = kontras: exposure 0,88, area gelap dibiarkan gelap.
- **Atmosfer**: FogExp2, berkas cahaya volumetrik palsu (silinder open-ended ShaderMaterial additive, alpha pow(uv.y)), debu shader Points additive ber-seed, celah cahaya pintu, koridor berpintu + glow hijau berkedip, CCTV, ventilasi, kusen/rel kuningan.
- **Film grade pass terakhir** (setelah OutputPass): chromatic aberration tepi, grade dingin, desaturasi tipis, vignette, grain hash(uTime). Bloom threshold 0,9 strength 0,25 (hanya lampu/indikator).
- **Karakter**: model glTF yang salah karakter lebih buruk dari prosedural bagus — Xbot = manekin telanjang, Soldier = armor, Michelle hanya SambaDance. Prosedural detail menang untuk siluet: gaun LatheGeometry, jas kapsul pipih + kemeja + manset, rambut/bun, telinga, mata, sepatu, bayangan kontak radial-gradient. Animasi mikro deterministik: napas, kepala lelah->waspada, langkah mundur.
- **Kamera**: FOV 42 (bukan 55), dolly lambat + handheld mikro sin(t) deterministik.
- **Kalibrasi wajib screenshot**: render pertama v2 washed-out total (shaft+rect+spot+ambient+env bertumpuk). Turunkan satu-satu: exposure, rect, spot, ambient, env, shaft sampai hitam tetap hitam.

## Level 7 — Cermin sungguhan, GTAO, dan batas model gratis (2026-12-13)
Dari kritik "masih kurang" atas V2. Hasil di `practice/lift-terakhir-v3.html`:
- **Reflector planar** di dinding cermin (640×440, color 0x8a97a3) + trik cerita: bungkus `mirror.onBeforeRender` — sembunyikan penumpang hantu, render refleksi, tampilkan lagi. Nenek tidak punya bayangan, Raka terpantul. Terverifikasi screenshot.
- **GTAOPass** setelah RenderPass, blendIntensity 0,85; `gtaoPass.setSize` ikut resize. Debu diturunkan 420→150 titik.
- **Tekstur kain prosedural** (weave canvas) untuk jas/gaun.
- **Batas model manusia gratis, teruji visual semua**: Xbot manekin telanjang (shell pakaian di bone gagal: GLTFLoader menghapus titik dua nama bone `mixamorig:Spine1`→`mixamorigSpine1`, skala bone tak terduga, orientasi kapsul≠sumbu bone), Soldier armor, Michelle hanya SambaDance (retarget klip Xbot membuat tubuh rebah karena orientasi Hips beda; klip sendiri pose menari), CesiumMan putih bergaris seperti alien. Kesimpulan: tanpa aset manusia berlisensi yang cocok, prosedural detail + pencahayaan sinematik adalah plafon jujur jalur ini; jangan oversell fotorealistik.
- PCFSoftShadowMap di r187 memunculkan peringatan "removed, using PCFShadowMap" di konsol headless.

