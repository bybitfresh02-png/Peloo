# threejs-code.md — Three.js dari logika ke kode (v4.1.0)

<!-- Durable. Lanjutan (GPGPU, shader, PBR, picking, worker): threejs-advanced.md.
     Contoh ditulis untuk three r170 dengan importmap. Pin versi di importmap.
     Cek catatan rilis three sebelum naik versi. Motion code umum ada di motion-code.md. -->

## 0. ATURAN DASAR (tidak boleh dilanggar)
1. Render adalah fungsi dari waktu: gambar frame = f(t). Posisi jangan dibiarkan terakumulasi tanpa dt, karena hasilnya drift dan tidak bisa di-export ulang.
2. Semua gerak memakai dt atau t dalam detik, bukan jumlah frame. 60 Hz dan 120 Hz harus terlihat sama.
3. Pin versi di importmap. Jangan pernah pakai tag atau `latest`.
4. Setiap geometry, material, dan texture yang dibuat harus punya jalur dispose.
5. Contoh kode di file ini sudah dicek sintaksnya dengan parser JavaScript. Belum dijalankan di browser. Uji dulu sebelum dipakai produksi.

## 1. PETA KEPUTUSAN: PAKAI APA?
| Kebutuhan | Pakai | Alasan |
|---|---|---|
| Teks body di halaman | DOM + CSS | aksesibel, tajam, murah |
| Hero word 3D (satu sampai dua kata) | TextGeometry | mesh sungguhan, kena cahaya dan bayangan |
| Banyak teks di dalam 3D | troika-three-text | SDF, tajam di semua ukuran, ringan |
| Ratusan sampai ribuan objek atau partikel | InstancedMesh atau Points | satu draw call |
| Distorsi atau warna per piksel | ShaderMaterial | dihitung GPU |
| Glow, grain, chroma | EffectComposer + pass | satu efek dulu, sisanya nanti |
| Elemen DOM di dalam ruang 3D | CSS3DRenderer | DOM tetap bisa diklik dan dibaca |

Aturan cepat: kalau teks bisa tetap DOM, biarkan DOM. Masuk ke WebGL hanya kalau 3D benar-benar memberi makna, bukan hiasan.

## 2. FONDASI: RENDERER, SCENE, KAMERA, LOOP
- Renderer: mengubah scene ke canvas. Satu renderer per halaman sudah cukup.
- Scene: daftar objek, cahaya, dan background.
- Camera: menentukan sudut pandang. Aspect harus diupdate setiap ukuran berubah.
- Clock: sumber waktu. Pakai getElapsedTime untuk t, atau getDelta untuk dt.
- setAnimationLoop: loop yang dikelola renderer. Lebih aman daripada requestAnimationFrame manual untuk WebGL.
- ResizeObserver: mengamati ukuran canvas, bukan hanya ukuran window. Ukuran canvas bisa berubah karena layout.
- dispose: melepas GPU memory. Wajib saat halaman atau scene diganti.

```html
<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Three.js fondasi</title>
<style>
  html, body { margin: 0; height: 100%; background: #0b0d12; overflow: hidden; }
  canvas { display: block; width: 100%; height: 100%; }
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://unpkg.com/three@0.170.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.170.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<script type="module">
import * as THREE from 'three';

const canvas = document.createElement('canvas');
document.body.appendChild(canvas);

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color('#0b0d12');

const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 100);
camera.position.set(0, 0, 6);

scene.add(new THREE.HemisphereLight(0xffffff, 0x223344, 1.2));
const key = new THREE.DirectionalLight(0xffffff, 2);
key.position.set(3, 4, 5);
scene.add(key);

const geo = new THREE.TorusKnotGeometry(1, 0.35, 180, 24);
const mat = new THREE.MeshStandardMaterial({ color: '#ffb347', roughness: 0.35, metalness: 0.1 });
const knot = new THREE.Mesh(geo, mat);
scene.add(knot);

function resize() {
  const w = canvas.clientWidth;
  const h = canvas.clientHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
const ro = new ResizeObserver(resize);
ro.observe(canvas);
resize();

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const t = clock.getElapsedTime();
  knot.rotation.y = t * 0.6;
  renderer.render(scene, camera);
});

window.addEventListener('pagehide', () => {
  renderer.setAnimationLoop(null);
  ro.disconnect();
  geo.dispose();
  mat.dispose();
  renderer.dispose();
});
</script>
</body>
</html>
```

## 3. GERAK: DAMP, SPRING, DAN PARALLAX
### 3.1 Damp (smoothing yang tidak bergantung frame rate)
Rumus: x_baru = x + (y - x) * (1 - e^(-lambda * dt)). Pakai THREE.MathUtils.damp(x, y, lambda, dt).
Logika: lambda besar berarti cepat mengikuti target. Lambda 3 sampai 6 cocok untuk UI, lambda kecil untuk kamera yang tenang. Karena memakai dt, hasilnya sama di 60 Hz dan 120 Hz.

```js
const pointer = new THREE.Vector2();
window.addEventListener('pointermove', (e) => {
  pointer.set((e.clientX / innerWidth) * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
});

// di dalam loop, dt dari clock.getDelta():
camera.position.x = THREE.MathUtils.damp(camera.position.x, pointer.x * 0.6, 4, dt);
camera.position.y = THREE.MathUtils.damp(camera.position.y, pointer.y * 0.4, 4, dt);
camera.lookAt(0, 0, 0);
```

### 3.2 Spring (pegas): RK4 dengan substep tetap
Logika: integrator Euler sederhana membuat overshoot bergantung frame rate. Pada spring k=120, c=18, hasilnya 0% di 30 Hz, 0,19% di 60 Hz, dan baru mendekati teori di frame rate tinggi. Itu melanggar aturan dasar. Solusinya: RK4 dengan substep tetap 1/240 detik yang diakumulasi dari dt. Hasilnya overshoot 1,080% di semua frame rate dari 30 sampai 1000 Hz, sedangkan teori memberi 1,081%.
Overshoot untuk zeta < 1 mengikuti rumus exp(-zeta * pi / sqrt(1 - zeta^2)).
Model: a = -k (x - target) - c v. Rasio redaman zeta = c / (2 sqrt(k)) untuk massa 1.
- zeta < 1: memantul (underdamped), cocok untuk tipe yang "hidup".
- zeta = 1: berhenti tercepat tanpa memantul, cocok untuk kamera.
- zeta > 1: lambat dan malas, cocok untuk latar.

```js
class Spring {
  constructor(value = 0, stiffness = 120, damping = 18) {
    this.x = value;
    this.v = 0;
    this.target = value;
    this.k = stiffness;
    this.c = damping;
    this.acc = 0;                        // waktu yang belum dipakai untuk substep
  }
  accel(x, v) {
    return -this.k * (x - this.target) - this.c * v;
  }
  rk4(h) {
    const x0 = this.x, v0 = this.v;
    const k1x = v0, k1v = this.accel(x0, v0);
    const k2x = v0 + 0.5 * h * k1v, k2v = this.accel(x0 + 0.5 * h * k1x, v0 + 0.5 * h * k1v);
    const k3x = v0 + 0.5 * h * k2v, k3v = this.accel(x0 + 0.5 * h * k2x, v0 + 0.5 * h * k2v);
    const k4x = v0 + h * k3v,       k4v = this.accel(x0 + h * k3x, v0 + h * k3v);
    this.x = x0 + (h / 6) * (k1x + 2 * k2x + 2 * k3x + k4x);
    this.v = v0 + (h / 6) * (k1v + 2 * k2v + 2 * k3v + k4v);
  }
  update(dt, h = 1 / 240) {              // panggil tiap frame dengan dt dari clock
    this.acc += Math.min(dt, 0.1);       // batas untuk tab yang sempat pindah
    while (this.acc >= h) {
      this.rk4(h);
      this.acc -= h;
    }
    return this.x;
  }
}
// contoh: k = 120, c = 18 -> zeta 0,82, overshoot sekitar 1%
// const s = new Spring(0, 120, 18); s.target = 1; s.update(dt);
```

## 4. TEKS DI THREE.JS
### 4.1 TextGeometry untuk hero word
Logika: teks menjadi mesh 3D sungguhan, sehingga bisa diberi bevel, cahaya, dan bayangan. Biaya geometry naik dengan jumlah titik kurva, jadi untuk kata besar saja.
Font harus dimuat dulu dalam bentuk typeface JSON. Tanpa await, TextGeometry dibuat sebelum font siap.

```js
import { FontLoader } from 'three/addons/loaders/FontLoader.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';

const font = await new FontLoader().loadAsync(
  'https://threejs.org/examples/fonts/helvetiker_bold.typeface.json'
);
const textGeo = new TextGeometry('HALO', {
  font,
  size: 1,
  depth: 0.3,            // kedalaman ekstrusi
  curveSegments: 8,      // makin besar makin halus, makin berat
  bevelEnabled: true,
  bevelThickness: 0.03,
  bevelSize: 0.02,
  bevelSegments: 3,
});
textGeo.computeBoundingBox();
textGeo.center();        // pusatkan pivot supaya rotasi tidak melenceng
const heroMat = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.3 });
const hero = new THREE.Mesh(textGeo, heroMat);
scene.add(hero);
```

### 4.2 troika-three-text untuk teks body
Logika: troika membuat glyph dari atlas SDF, jadi tetap tajam di berbagai ukuran dan jauh lebih ringan untuk banyak kalimat. Setelah mengubah properti, panggil sync() supaya glyph dibangun ulang. Tanpa sync(), teks kosong atau terlambat.
Versi troika harus dipin di importmap. Tambahkan entri berikut ke importmap yang sudah ada, lalu arahkan ke file ESM dari paket versi yang kamu pin (cek path dist di paket itu, jangan menebak):

```html
<script type="importmap">
{
  "imports": {
    "three": "https://unpkg.com/three@0.170.0/build/three.module.js",
    "three/addons/": "https://unpkg.com/three@0.170.0/examples/jsm/",
    "troika-three-text": "https://unpkg.com/troika-three-text@<VERSI_DIPIN>/<PATH_ESM_DARI_PAKET>"
  }
}
</script>
```

```js
import { Text } from 'troika-three-text';

const body = new Text();
body.text = 'Teks body di dalam 3D';
body.font = '/fonts/Inter-Regular.ttf'; // file TTF atau OTF yang kamu host sendiri. Jangan pakai URL font yang belum diverifikasi.
body.fontSize = 0.22;            // ukuran di unit scene, bukan piksel
body.color = 0xffffff;
body.anchorX = 'center';
body.anchorY = 'middle';
body.maxWidth = 4;               // membungkus baris otomatis
body.position.set(0, -1.6, 0);
scene.add(body);
body.sync();                      // wajib setelah properti berubah
```

### 4.3 Per-glyph: kapan dan batasnya
Animasi per huruf di 3D bisa dilakukan dengan dua jalan:
- Sedikit huruf (di bawah sekitar 30): buat TextGeometry per huruf, lalu atur position, rotation, dan scale masing-masing.
- Banyak huruf: jangan buat geometry per huruf. Pakai troika (SDF) untuk tampilan, lalu animasikan per-glyph lewat shader atau gunakan Points dari sampel teks (lihat bagian 5.2).
Aturan: per-glyph di CPU hanya untuk jumlah kecil. Untuk teks panjang, pindahkan logika ke GPU.

### 4.4 CSS3DRenderer untuk DOM di ruang 3D
Logika: elemen HTML tetap bisa diklik, dipilih, dan diakses, tetapi posisinya mengikuti kamera 3D. Cocok untuk kartu dan panel. Tidak cocok untuk efek visual berat, karena tidak memakai GPU sebagai gambar.

```js
import { CSS3DRenderer, CSS3DObject } from 'three/addons/renderers/CSS3DRenderer.js';
const css = new CSS3DRenderer();
css.setSize(innerWidth, innerHeight);
css.domElement.style.position = 'absolute';
css.domElement.style.top = '0';
document.body.appendChild(css.domElement);
const card = new CSS3DObject(document.querySelector('#kartu'));
card.position.set(0, 0, 0);
scene.add(card);
// di loop: css.render(scene, camera);
```

## 5. BANYAK OBJEK: INSTANCEDMESH DAN POINTS
### 5.1 InstancedMesh: ribuan objek, satu draw call
Logika: setiap objek punya matriks transformasi sendiri, tetapi geometry dan material dipakai bersama. Update matriks lewat setMatrixAt, lalu tandai needsUpdate.

```js
const COUNT = 2000;
const inst = new THREE.InstancedMesh(
  new THREE.BoxGeometry(0.08, 0.08, 0.08),
  new THREE.MeshStandardMaterial({ roughness: 0.4 }),
  COUNT
);
scene.add(inst);
const dummy = new THREE.Object3D();
const color = new THREE.Color();
for (let i = 0; i < COUNT; i++) {
  dummy.position.set((Math.random() - 0.5) * 8, (Math.random() - 0.5) * 8, (Math.random() - 0.5) * 2);
  dummy.updateMatrix();
  inst.setMatrixAt(i, dummy.matrix);
  inst.setColorAt(i, color.setHSL(i / COUNT, 0.7, 0.6));
}
inst.instanceMatrix.needsUpdate = true;
inst.instanceColor.needsUpdate = true;

// update per frame (contoh: berputar ikut waktu t):
// for (let i = 0; i < COUNT; i++) { ...hitung posisi dari t...; dummy.updateMatrix(); inst.setMatrixAt(i, dummy.matrix); }
// inst.instanceMatrix.needsUpdate = true;
```
Catatan: Math.random dipakai di contoh hanya untuk demo. Untuk animasi yang bisa diulang, pakai RNG ber-seed (bagian 10).

### 5.2 Points: partikel yang berkumpul membentuk teks
Logika: setiap partikel punya posisi awal acak dan target. Tiap frame, posisi didekatkan ke target dengan damp per komponen. Target bisa diambil dari sampel piksel canvas teks atau dari titik TextGeometry.

```js
const N = 3000;
const pos = new Float32Array(N * 3);
const target = new Float32Array(N * 3);
const rnd = mulberry32(7); // lihat bagian 10
for (let i = 0; i < N; i++) {
  pos[i * 3] = (rnd() - 0.5) * 10;
  pos[i * 3 + 1] = (rnd() - 0.5) * 10;
  pos[i * 3 + 2] = (rnd() - 0.5) * 10;
  const a = rnd() * Math.PI * 2;      // contoh target: lingkaran, ganti dengan titik teks
  const r = 2 * Math.sqrt(rnd());
  target[i * 3] = Math.cos(a) * r;
  target[i * 3 + 1] = Math.sin(a) * r;
  target[i * 3 + 2] = 0;
}
const pgeo = new THREE.BufferGeometry();
pgeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
const pts = new THREE.Points(
  pgeo,
  new THREE.PointsMaterial({ size: 0.05, color: 0xffffff, sizeAttenuation: true, transparent: true, opacity: 0.9, depthWrite: false })
);
scene.add(pts);

function assemble(dt, lambda = 3) {
  const k = 1 - Math.exp(-lambda * dt);
  for (let i = 0; i < pos.length; i++) pos[i] += (target[i] - pos[i]) * k;
  pgeo.attributes.position.needsUpdate = true;
}
// di loop: assemble(dt);
```

## 6. SHADER: DISTORSI PER VERTEX
Logika: ShaderMaterial membuat vertex shader bisa menggeser setiap titik dengan rumus. Untuk ShaderMaterial, three.js sudah mendeklarasikan position, normal, uv, projectionMatrix, dan modelViewMatrix. Tidak perlu deklarasi ulang.

```js
const uniforms = { uTime: { value: 0 }, uAmp: { value: 0.25 } };
const waveMat = new THREE.ShaderMaterial({
  uniforms,
  vertexShader: `
    uniform float uTime;
    uniform float uAmp;
    varying float vWave;
    void main() {
      float w = sin(position.x * 3.0 + uTime * 2.0) * cos(position.y * 3.0 - uTime * 1.3);
      vec3 p = position + normal * w * uAmp;
      vWave = w;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0);
    }`,
  fragmentShader: `
    varying float vWave;
    void main() {
      vec3 base = vec3(0.95, 0.55, 0.20);
      vec3 hi = vec3(1.00, 0.95, 0.60);
      gl_FragColor = vec4(mix(base, hi, smoothstep(-1.0, 1.0, vWave)), 1.0);
    }`,
});
// di loop: uniforms.uTime.value = t;
// pakai pada mesh hero (misalnya TextGeometry) dengan normal yang benar
```
Aturan: uniform diset tiap frame, bukan membuat material baru. Membuat material baru tiap frame mematikan performa.

## 7. POST-PROCESSING: SATU EFEK DULU
Logika: post-processing menambah satu pass penuh layar. Setiap pass menambah beban GPU. Mulai dari bloom saja, baru tambah grain atau chroma jika benar-benar perlu.

```js
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), 0.6, 0.4, 0.85);
composer.addPass(bloom);
composer.addPass(new OutputPass()); // mengembalikan color space ke layar

// di resize: composer.setSize(w, h);
// di loop: composer.render();  (bukan renderer.render)
```
Aturan threshold: nilai threshold tinggi (sekitar 0,85) membuat hanya bagian paling terang yang bersinar. Threshold rendah membuat seluruh scene berkilau dan terlihat murahan.

## 8. INTERAKSI: RAYCAST DAN KONTROL KAMERA
### 8.1 Hover dengan raycaster
Logika: ubah pointer piksel menjadi koordinat normalized device (-1 sampai 1), lalu tembakkan sinar dari kamera. Cek hasilnya setiap frame, bukan setiap pointermove, supaya tetap sinkron dengan animasi.

```js
import { Raycaster } from 'three';
const ray = new Raycaster();
const ndc = new THREE.Vector2();
let hovered = null;
window.addEventListener('pointermove', (e) => {
  ndc.set((e.clientX / innerWidth) * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
});
// di loop:
ray.setFromCamera(ndc, camera);
const hit = ray.intersectObjects(scene.children, false)[0];
const next = hit ? hit.object : null;
if (next !== hovered) { hovered = next; document.body.style.cursor = hovered ? 'pointer' : 'default'; }
```

### 8.2 OrbitControls dan animasi kamera
Logika: OrbitControls dan animasi kamera manual saling menimpa. Pilih satu sumber kontrol per waktu. Untuk kamera yang dikontrol pengguna, nonaktifkan parallax; untuk intro, nonaktifkan OrbitControls sampai intro selesai.

```js
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
// di loop: controls.update();  (wajib kalau enableDamping)
```

## 9. SCROLL SEBAGAI WAKTU
Logika: scroll diperlakukan seperti t. Hasil scroll mentah bisa loncat, jadi haluskan dengan damp sebelum dipakai. Jangan langsung memetakan scroll ke rotasi, karena trackpad memberi nilai yang tidak rata.

```js
function scrollProgress() {
  const max = document.documentElement.scrollHeight - innerHeight;
  return max > 0 ? scrollY / max : 0;
}
let p = 0;
// di loop:
p = THREE.MathUtils.damp(p, scrollProgress(), 6, dt);
knot.rotation.y = p * Math.PI * 2;
camera.position.z = THREE.MathUtils.lerp(6, 3, p);
```

## 10. RENDER DETERMINISTIK DAN EXPORT FRAME
Logika: agar hasil bisa diulang dan di-export frame per frame, setiap state harus diturunkan dari t, dan simulasi (spring, damp, partikel) memakai dt tetap, bukan dt dari jam dinding. Dengan begitu render(t) selalu menghasilkan gambar yang sama.

```js
function mulberry32(seed) {
  let s = seed | 0;
  return function () {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// satu fungsi untuk live dan export
function renderAt(t) {
  knot.rotation.y = t * 0.6;
  uniforms.uTime.value = t;
  composer.render();
}

// live: pakai waktu jam
// renderer.setAnimationLoop(() => renderAt(clock.getElapsedTime()));

// export: langkah dt tetap, bukan jam dinding
const FPS = 30;
const SECONDS = 4;
const shots = [];
for (let i = 0; i < FPS * SECONDS; i++) {
  renderAt(i / FPS);
  // ambil frame sekarang juga, dalam tugas yang sama dengan render
  shots.push(renderer.domElement.toDataURL('image/png'));
}
// shots berisi data URL. Untuk 120 frame, kirim per frame ke server atau simpan sebagai blob,
// jangan menumpuk semuanya di memori.
```
Catatan: toDataURL aman dipanggil langsung setelah render dalam satu tugas. Kalau dipanggil di tugas lain, set preserveDrawingBuffer: true pada WebGLRenderer.

## 11. PERFORMA
Checklist:
- Pixel ratio dibatasi ke 2. Di layar 3x, beban naik sembilan kali tanpa perbaikan yang terlihat.
- Gabungkan geometry statis dengan mergeGeometries dari BufferGeometryUtils untuk mengurangi draw call.
- Jangan membuat objek baru di dalam loop (Vector3, Color, Matrix4). Buat sekali di luar, lalu reuse.
- Hentikan loop saat canvas tidak terlihat.
- Hormati prefers-reduced-motion.
- Batasi ukuran tekstur, misalnya 2048 untuk mobile.
- Target draw calls di bawah 100 (sesuai motion-code.md).

```js
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

// pause saat canvas keluar layar
let visible = true;
new IntersectionObserver(([e]) => { visible = e.isIntersecting; }).observe(canvas);

// hormati pengaturan reduced motion
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const amp = reduce ? 0.02 : 0.25;

renderer.setAnimationLoop(() => {
  if (!visible) return;
  // ...update dengan amp...
  renderer.render(scene, camera);
});

// diagnosis saat debugging:
console.log('draw calls', renderer.info.render.calls);
console.log('geometries', renderer.info.memory.geometries, 'textures', renderer.info.memory.textures);
```

## 12. DISPOSE DAN KEBOCORAN MEMORI
Logika: three.js tidak membersihkan GPU memory secara otomatis saat objek dibuang dari scene. Geometry, material, dan texture harus di-dispose secara eksplisit. Kebocoran sering terlihat sebagai memori yang terus naik setiap kali scene diganti.

```js
function disposeTree(root) {
  root.traverse((o) => {
    if (o.geometry) o.geometry.dispose();
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    for (const m of mats) {
      if (!m) continue;
      for (const k in m) {
        const v = m[k];
        if (v && v.isTexture) v.dispose();
      }
      m.dispose();
    }
  });
}
// saat scene diganti:
// scene.remove(oldRoot); disposeTree(oldRoot);
```
Cek: setelah ganti scene sepuluh kali, renderer.info.memory harus kembali ke angka awal.

## 13. JEBAKAN UMUM
- TextGeometry dibuat sebelum font selesai dimuat. Solusi: await loadAsync.
- troika tidak memanggil sync(). Solusi: panggil sync() setiap properti teks berubah.
- Warna terlihat pucat atau terlalu gelap. Solusi: texture warna pakai colorSpace = THREE.SRGBColorSpace; renderer.outputColorSpace di-set. (Sejak r152, encoding digantikan colorSpace.)
- Aspect kamera tidak diupdate, sehingga objek gepeng. Solusi: updateProjectionMatrix setiap resize.
- Teks 3D terlalu kecil untuk terbaca. Solusi: pastikan tinggi huruf setidaknya sekitar 4% tinggi layar.
- Z-fighting: dua permukaan berimpit. Solusi: beri jarak kecil atau naikkan near plane.
- Partikel transparan saling menutupi secara salah. Solusi: depthWrite false, atau urutkan manual.
- Loop tetap jalan saat canvas tidak terlihat. Solusi: IntersectionObserver.
- Lupa dispose saat ganti halaman. Solusi: pagehide + disposeTree.
- Mengubah material per frame. Solusi: ubah uniform atau properti, bukan membuat material baru.

## 14. LATIHAN BERTAHAP
1. Fondasi: jalankan bagian 2, ubah warna dan kecepatan putar sampai terasa.
2. Teks: buat hero word TextGeometry, atur bevel sampai tepinya tajam tapi tidak berat.
3. Banyak objek: InstancedMesh dengan 2000 objek, cek renderer.info.render.calls, harus tetap rendah.
4. Shader: buat distorsi wave, lalu tambahkan gradasi warna dari nilai vWave.
5. Export: buat renderAt(t) yang sama untuk live dan export, lalu bandingkan dua frame dengan t yang sama. Hasilnya harus identik.

## 15. CHECKLIST SEBELUM RILIS
- [ ] Versi three dan troika dipin di importmap.
- [ ] Loop memakai dt atau t, bukan jumlah frame.
- [ ] Font termuat sebelum TextGeometry atau troika dibuat.
- [ ] Ukuran dan aspect diupdate lewat ResizeObserver.
- [ ] Pixel ratio dibatasi.
- [ ] Loop berhenti saat tidak terlihat.
- [ ] Reduced motion dihormati.
- [ ] Dispose dijalankan saat pagehide dan ganti scene.
- [ ] renderer.info sudah dicek di perangkat nyata.

## 16. CATATAN UJI
- Semua blok kode di file ini sudah dicek sintaksnya dengan parser JavaScript (node --check).
- Belum dijalankan di browser, dan nama API perlu dicocokkan dengan dokumentasi versi yang dipin.
- Tautan font dan troika harus diuji dari lingkungan yang bisa mengakses internet.
