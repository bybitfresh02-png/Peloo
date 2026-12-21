# threejs-pro.md — Three.js tingkat pro: teori, presisi, dan efek berat (v4.3.0)

<!-- Durable. Dimuat hanya lewat pemicu spesifik (lihat triggers.json), supaya job biasa tidak ikut membaca file ini.
     Dasar: threejs-code.md. GPU dan shader: threejs-advanced.md. Target three r170 (pin di importmap).
     Nama addon di bagian efek berat harus dicek ke versi yang dipin sebelum dipakai. -->

## 0. KAPAN FILE INI DIPAKAI
Untuk raymarching SDF, ambient occlusion, outline, anti-aliasing, color management, depth precision, transparansi, teori matriks, reflection, CSM, dan soft particles. Kalau pertanyaannya tentang dasar renderer atau GPGPU, pakai dua file lainnya.

## 1. TEORI TRANSFORM: URUTAN MATRIKS DAN RUANG KOORDINAT
### 1.1 Konvensi
- Three.js memakai sistem koordinat tangan kanan. +Y ke atas, kamera menghadap -Z.
- Matriks lokal sebuah objek adalah T * R * S. Artinya skala diterapkan di ruang lokal dulu, lalu rotasi, lalu translasi. Contoh: titik (1,0,0) dengan scale (2,1,1) lalu rotasi 45 derajat di sumbu Z berakhir di (1,414; 1,414). Kalau urutannya dibalik (rotasi lalu skala), hasilnya (1,414; 0,707). Urutan ini menentukan hasil, jadi jangan mengandalkan intuisi.
- Matriks dunia = matrixWorld parent * matrix lokal anak.

### 1.2 Yang sering salah
- Membaca position anak sebagai posisi dunia. Pakai getWorldPosition(vec).
- Matrix belum terhitung setelah posisi diubah. Render akan menghitungnya, tetapi akses langsung perlu updateMatrixWorld(true).
- matrixAutoUpdate = false lalu lupa menghitung ulang matriks: objek terlihat diam.
- Scale non-uniform di parent yang punya anak berputar menghasilkan shear. Hindari: gunakan grup tanpa scale non-uniform.

```js
const parent = new THREE.Object3D();
parent.scale.set(2, 1, 1);
parent.rotation.z = Math.PI / 4;
const child = new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshStandardMaterial());
child.position.set(1, 0, 0);
parent.add(child);
parent.updateMatrixWorld(true);
const worldPos = child.getWorldPosition(new THREE.Vector3());
```

### 1.3 Normal dan scale non-uniform
Normal tidak ditransformasi dengan matriks biasa. Normal memakai inverse transpose (normalMatrix di shader). Dengan scale non-uniform, transformasi biasa membuat normal tidak tegak lurus lagi terhadap permukaan. Jika kamu menulis transformasi sendiri di JavaScript, ingat aturan ini.

## 2. COLOR MANAGEMENT DAN LINEAR WORKFLOW
### 2.1 Prinsip
- Tekstur warna (albedo, emissive) berada di sRGB. Saat sampling, GPU mengubahnya ke linear. Shading dihitung di linear. Output ke layar diubah kembali ke sRGB.
- Tekstur data (normal map, roughness, metalness, AO) bukan warna. Jangan beri label sRGB padanya.
- Kalau label salah, shading terlihat gelap, pucat, atau tidak konsisten.

```js
map.colorSpace = THREE.SRGBColorSpace;       // albedo, emissive
normalMap.colorSpace = THREE.NoColorSpace;   // data
roughnessMap.colorSpace = THREE.NoColorSpace;
metalnessMap.colorSpace = THREE.NoColorSpace;
aoMap.colorSpace = THREE.NoColorSpace;
```

### 2.2 Urutan pipeline
Render (linear, bisa HDR) lalu tone mapping lalu konversi ke sRGB. Kalau memakai EffectComposer, OutputPass wajib jadi pass terakhir. Tanpa OutputPass, warna di composer berbeda dari warna tanpa composer.

### 2.3 Formula konversi
sRGB ke linear: c / 12,92 kalau c <= 0,04045, selain itu ((c + 0,055) / 1,055)^2,4. Contoh: 0,5 sRGB menjadi sekitar 0,214 linear. Ini sebabnya mencampur warna di sRGB terasa gelap di tengah.

## 3. PRESISI DEPTH DAN Z-FIGHTING
- Depth buffer tidak linear. Presisi terbanyak ada dekat kamera. Rasio far terhadap near yang besar membuat dua permukaan berdekatan saling berebut (z-fighting).
- Perkiraan kesalahan depth: sebanding dengan d^2 / (near * 2^bit). Artinya menggandakan near membelah kesalahan. Pada depth 24 bit, near 0,1, dan objek di jarak 500, kesalahan sekitar 15 cm. Dengan near 1, kesalahan turun ke sekitar 1,5 cm.
- Aturan praktis: near dibuat sebesar mungkin, far sekecil mungkin.
- logarithmicDepthBuffer: presisi lebih merata di seluruh jarak dengan biaya kecil. Aktifkan lewat WebGLRenderer({ logarithmicDepthBuffer: true }). Hati-hati dengan shader kustom yang menulis gl_FragDepth, karena perlu chunk logdepthbuf.

```js
const renderer = new THREE.WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true });
const camera = new THREE.PerspectiveCamera(45, aspect, 0.5, 500); // near tidak terlalu kecil
```

## 4. TRANSPARANSI: URUTAN DAN BLENDING
- Three.js mengurutkan objek transparan per objek, bukan per segitiga. Objek besar yang menutupi banyak objek kecil bisa salah urutan.
- renderOrder: angka lebih kecil digambar lebih dulu. Dipakai untuk memaksa urutan yang benar.
- alphaTest: untuk bagian yang biner (daun, rambut berlubang). Tidak perlu sorting.
- transparent + sorting: untuk kaca dan partikel halus. Tetap mahal jika banyak lapisan.
- depthWrite = false untuk partikel dan efek aditif, supaya tidak menutupi objek di belakangnya. depthTest tetap aktif.
- Blending premultiplied: nilai warna sudah dikali alpha. Gunakan jika tekstur diekspor dengan premultiplied alpha, supaya tepi tidak gelap.

```js
glassMesh.renderOrder = 10;
glassMesh.material.transparent = true;
particleMat.depthWrite = false;
particleMat.blending = THREE.AdditiveBlending;
```
Order-independent transparency (weighted blended OIT) menghindari sorting dengan menggabungkan hasil lewat bobot. Lebih rumit, dipakai hanya kalau sorting benar-benar gagal.

## 5. ANTI-ALIASING: PILIH SATU DAN SADAR BIAYANYA
- antialias: true pada WebGLRenderer memakai MSAA pada framebuffer default. Ini tidak berlaku pada render target yang dipakai composer.
- MSAA pada render target: WebGLRenderTarget dengan opsi samples. Ini yang benar untuk pipeline composer.
- SMAA: pass post-processing di akhir, tanpa MSAA. Lebih murah daripada MSAA pada GPU lemah, tapi bisa sedikit blur.
- FXAA: paling murah, kualitas paling rendah. Tersedia lewat ShaderPass dengan FXAAShader.

```js
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
const rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, rt);
```
Aturan: pilih MSAA pada render target atau SMAA di akhir. Jangan keduanya tanpa alasan.

## 6. AMBIENT OCCLUSION DAN OUTLINE
### 6.1 SSAO dan GTAO
Ambient occlusion memberi bayangan lembut di sudut dan sambungan. Biaya tinggi. Cara aman: render di setengah resolusi, lalu blur, lalu gabungkan. Addon yang tersedia: SSAOPass dan GTAOPass di addons/postprocessing. Cek ketersediaan dan parameternya di versi yang dipin.

### 6.2 OutlinePass
Outline pada objek terpilih. Taruh setelah RenderPass dan sebelum OutputPass.

```js
import { OutlinePass } from 'three/addons/postprocessing/OutlinePass.js';
const outline = new OutlinePass(new THREE.Vector2(w, h), scene, camera);
outline.selectedObjects = [hero];
outline.edgeStrength = 3;
outline.edgeThickness = 1.5;
outline.visibleEdgeColor.set('#ffcc66');
composer.addPass(outline);
```

## 7. RAYMARCHING SDF (SPHERE TRACING) DI FRAGMENT SHADER
### 7.1 Logika
Scene didefinisikan sebagai fungsi jarak bertanda, map(p). Nilainya positif di luar permukaan, negatif di dalam. Sphere tracing: mulai dari kamera, ambil langkah sebesar map(p). Langkah ini tidak pernah melewati permukaan, sehingga aman. Berhenti kalau jarak di bawah epsilon (hit) atau jarak tempuh di atas batas (miss).
Normal diperoleh dari gradien numerik map (diferensi tengah). Gabungan dua objek dengan smooth min menghasilkan sambungan lembut.

### 7.2 Shader
Dipakai pada fullscreen quad dengan OrthographicCamera, seperti pass GPGPU di threejs-advanced.

```glsl
uniform vec2 uResolution;
uniform float uTime;
uniform vec3 uCamPos;
uniform mat3 uCamBasis;   // kolom: kanan, atas, depan (dihitung di CPU)

float sdSphere(vec3 p, float r) {
  return length(p) - r;
}

float sdBox(vec3 p, vec3 b) {
  vec3 q = abs(p) - b;
  return length(max(q, 0.0)) + min(max(q.x, max(q.y, q.z)), 0.0);
}

float smin(float a, float b, float k) {
  float h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0);
  return mix(b, a, h) - k * h * (1.0 - h);
}

float map(vec3 p) {
  float s = sdSphere(p, 1.0);
  float b = sdBox(p - vec3(1.2 * sin(uTime), 0.0, 0.0), vec3(0.6));
  return smin(s, b, 0.3);
}

vec3 calcNormal(vec3 p) {
  const float e = 0.001;
  return normalize(vec3(
    map(p + vec3(e, 0.0, 0.0)) - map(p - vec3(e, 0.0, 0.0)),
    map(p + vec3(0.0, e, 0.0)) - map(p - vec3(0.0, e, 0.0)),
    map(p + vec3(0.0, 0.0, e)) - map(p - vec3(0.0, 0.0, e))
  ));
}

void main() {
  vec2 uv = (gl_FragCoord.xy * 2.0 - uResolution) / uResolution.y;
  vec3 ro = uCamPos;
  vec3 rd = normalize(uCamBasis * vec3(uv, -1.5));
  float t = 0.0;
  bool hit = false;
  for (int i = 0; i < 128; i++) {
    vec3 p = ro + rd * t;
    float d = map(p);
    if (d < 0.001) { hit = true; break; }
    t += d;
    if (t > 50.0) break;
  }
  vec3 col = vec3(0.05, 0.06, 0.09);
  if (hit) {
    vec3 p = ro + rd * t;
    vec3 n = calcNormal(p);
    float diff = clamp(dot(n, normalize(vec3(0.6, 0.8, 0.5))), 0.0, 1.0);
    col = vec3(0.9, 0.55, 0.25) * diff + 0.05;
  }
  gl_FragColor = vec4(col, 1.0);
}
```

### 7.3 Batasan integrasi
Fullscreen quad menutupi scene three.js, jadi objek 3D biasa akan tertimpa. Dua cara: (a) gunakan scene raymarch sepenuhnya; (b) pakai proxy box di scene, lalu mulai ray dari permukaan box, dan tulis gl_FragDepth agar depth-nya cocok dengan objek lain. Cara (b) lebih rumit dan perlu uji.

## 8. REFLECTION DAN AIR (ADDON)
- Reflector (addons/objects/Reflector.js): cermin planar. Mahal, karena scene dirender ulang dari sisi cermin. Batasi resolusi, misalnya setengah, dan jumlah cermin.
- Water dan Sky (addons/objects/Water.js dan addons/objects/Sky.js): materi air dan langit siap pakai. Cocok untuk prototipe. Untuk produksi, cek biaya per frame dan tekstur normal yang dipakai.
- Cek signature konstruktor dan opsi di versi yang dipin. Jangan menebak parameter.

## 9. CSM: CASCADED SHADOW MAPS UNTUK SCENE LUAS
Satu frustum bayangan tidak cukup untuk area luas. Resolusi bayangan jadi buruk di jarak jauh. CSM membagi frustum kamera ke beberapa kaskade, masing-masing dengan frustum bayangan sendiri. Bayangan dekat tajam, bayangan jauh lebih kasar. Addon: addons/csm. Cek API di versi yang dipin.

## 10. DEPTH TEXTURE DAN MULTI-PASS
DepthTexture menyimpan depth dari render target sebagai tekstur yang bisa dibaca shader. Pemakaian umum: kabut berdasarkan jarak, soft particles, SSAO.

```js
const rt = new THREE.WebGLRenderTarget(w, h);
rt.depthTexture = new THREE.DepthTexture(w, h);
// rt.depthTexture dapat dikirim sebagai uniform sampler2D ke shader pass berikutnya
```

Soft particles: alpha partikel dikurangi saat jarak depth scene dan depth partikel hampir sama. Hasilnya tepi partikel tidak tajam saat menembus permukaan. Rumus dasar: alpha *= clamp((sceneDepth - fragDepth) / fade, 0, 1), dengan depth dalam ruang linear.

## 11. ANGGARAN LANJUTAN DAN PROFILING
- Overdraw: banyak lapisan transparan di piksel yang sama memakan fill rate. Kurangi lapisan, atau pakai alphaTest.
- Jumlah pass fullscreen: setiap pass membaca dan menulis seluruh layar. Gabungkan efek kecil ke satu shader bila memungkinkan.
- Uniform yang sering diubah murah, tetapi tekstur baru per frame mahal.
- Perkiraan kerja: sekitar 8 pass fullscreen per frame di mobile. Angka ini harus diukur di perangkat target.
- Profiling GPU: pakai ekstensi timer query bila tersedia (EXT_disjoint_timer_query_webgl2), atau ukur frame time dengan menonaktifkan satu pass per percobaan.

## 12. JEBAKAN PRO
- matrixAutoUpdate = false lalu lupa update: objek diam tanpa error.
- Scale non-uniform di parent dengan anak berputar: shear dan normal salah.
- Lupa OutputPass di composer: warna berbeda dari pipeline tanpa composer.
- Tekstur data diberi colorSpace sRGB: shading tampak salah tanpa error.
- transparent: true dengan depthWrite: true pada kaca: objek di belakang hilang.
- near terlalu kecil: z-fighting pada jarak jauh.
- Raymarch pada fullscreen quad tanpa depth: objek 3D biasa tertimpa.
- Reflector tanpa batas resolusi: frame rate turun drastis.
- Mengganti composer atau render target di tengah frame: alokasi memori dan kehilangan state.

## 13. LATIHAN PRO DAN CHECKLIST
Latihan:
11. Buat scene dengan dua objek berdekatan, lalu bandingkan z-fighting pada near 0,1 dan near 1.
12. Pasang OutlinePass pada satu objek, lalu pastikan OutputPass tetap jadi pass terakhir.
13. Buat raymarch sederhana dengan satu sphere, lalu tambahkan sdBox dengan smin dan bandingkan sambungannya dengan k berbeda.
14. Ukur jumlah pass dan frame time di perangkat target sebelum dan sesudah menambah SSAO.

Checklist:
- [ ] Tekstur warna sRGB, tekstur data NoColorSpace.
- [ ] OutputPass jadi pass terakhir jika memakai composer.
- [ ] near dan far sudah diatur untuk presisi depth.
- [ ] Objek transparan punya renderOrder dan depthWrite yang sesuai.
- [ ] Anti-aliasing dipilih satu cara.
- [ ] Efek mahal (SSAO, Reflector) punya batas resolusi.
- [ ] Jumlah pass fullscreen sudah diukur.

## 14. CATATAN VERIFIKASI
- Helper matematika di file ini diuji di node: urutan T*R*S, inverse transpose untuk normal, konversi sRGB, smooth min, dan sphere tracing (dengan port JavaScript dari GLSL).
- GLSL pada bagian 7 belum dikompilasi. Cek di browser.
- Nama addon di bagian 6, 8, dan 9 belum diverifikasi dengan versi yang dipin. Cek dulu sebelum dipakai.
