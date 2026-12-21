# threejs-advanced.md — Three.js tingkat lanjut: GPU, shader, dan pipeline (v4.2.0)

<!-- Durable. Target three r170 (pin di importmap). Dasar ada di threejs-code.md.
     Tingkat pro (raymarch, SSAO, outline, color management, teori matriks): threejs-pro.md.
     Semua API dan GLSL di file ini belum divalidasi di browser. Ukur di perangkat target. -->

## 0. PRINSIP TINGKAT LANJUT
1. GPU-first: data simulasi tinggal di GPU. Jangan bolak-balik CPU ke GPU tiap frame. Setiap readback (readRenderTargetPixels, getImageData, getByteFrequencyData yang dipakai untuk geometry) memotong pipeline dan mahal.
2. Tiga anggaran yang wajib diukur: draw call, jumlah vertex atau segitiga, dan memori tekstur. Ukur di HP menengah, bukan di laptop.
3. Ganti material, shader program, atau render target itu mahal. Mengubah uniform itu murah. Kelompokkan objek berdasarkan material.
4. Deterministik: setiap efek harus bisa dihitung ulang dari t. Simulasi GPU pun memakai dt tetap saat export.
5. Presisi: HalfFloat cukup untuk koordinat kecil. Untuk nilai besar atau akumulasi panjang, pakai FloatType.

## 1. KONTRAK DATA: BUFFERGEOMETRY
- Setiap attribute punya itemSize dan jumlah item yang sama. count menentukan jumlah vertex.
- Update parsial: tandai rentang yang berubah, jangan kirim seluruh buffer.

```js
const attr = geo.attributes.position;
attr.addUpdateRange(startIndex * 3, countItems * 3); // indeks dalam elemen float
attr.needsUpdate = true;
// setelah frame: attr.clearUpdateRanges();
```

- InterleavedBuffer: beberapa attribute berbagi satu buffer dengan stride. Hasilnya cache GPU lebih ramah.

```js
const ib = new THREE.InterleavedBuffer(new Float32Array(vertexCount * 6), 6);
geo.setAttribute('position', new THREE.InterleavedBufferAttribute(ib, 3, 0));
geo.setAttribute('normal', new THREE.InterleavedBufferAttribute(ib, 3, 3));
```

- Bounding sphere: computeBoundingSphere wajib setelah posisi diubah di CPU. Kalau posisi dihitung di shader, bounding sphere dari atribut tidak mencerminkan hasil akhir. Matikan frustumCulled untuk objek seperti itu.

## 2. GPGPU: SIMULASI DI RENDER TARGET (PING-PONG)
Logika: dua render target bergantian. Frame N membaca A dan menulis B. Frame berikutnya membaca B dan menulis A. Dengan begitu tidak pernah membaca dan menulis tekstur yang sama dalam satu pass (feedback loop). Hasil simulasi dibaca langsung oleh vertex shader partikel lewat texture2D, tanpa menyentuh CPU.

Aturan: sebelum memakai SIZE besar, cek renderer.capabilities.maxTextureSize. Untuk HalfFloat dan FloatType sebagai render target, cek ekstensi lewat renderer.extensions.has('EXT_color_buffer_float').

```js
import * as THREE from 'three';

const SIZE = 256;                 // 256 x 256 = 65.536 partikel
const N = SIZE * SIZE;

function makeTarget() {
  return new THREE.WebGLRenderTarget(SIZE, SIZE, {
    minFilter: THREE.NearestFilter,
    magFilter: THREE.NearestFilter,
    type: THREE.HalfFloatType,
    format: THREE.RGBAFormat,
    depthBuffer: false,
    stencilBuffer: false,
  });
}
let rtA = makeTarget();
let rtB = makeTarget();

const initData = new Float32Array(N * 4);
for (let i = 0; i < N; i++) {
  initData[i * 4 + 0] = (Math.random() - 0.5) * 4;
  initData[i * 4 + 1] = (Math.random() - 0.5) * 4;
  initData[i * 4 + 2] = (Math.random() - 0.5) * 4;
  initData[i * 4 + 3] = 1;
}
const initTex = new THREE.DataTexture(initData, SIZE, SIZE, THREE.RGBAFormat, THREE.FloatType);
initTex.needsUpdate = true;

const simMat = new THREE.ShaderMaterial({
  uniforms: {
    tPrev: { value: initTex },
    uDt: { value: 0 },
    uTime: { value: 0 },
  },
  vertexShader: `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = vec4(position.xy, 0.0, 1.0);
    }`,
  fragmentShader: `
    uniform sampler2D tPrev;
    uniform float uDt;
    uniform float uTime;
    varying vec2 vUv;
    void main() {
      vec3 p = texture2D(tPrev, vUv).xyz;
      vec3 v = vec3(
        sin(p.y * 2.0 + uTime),
        cos(p.z * 2.0 - uTime),
        sin(p.x * 2.0 + uTime * 0.7)
      ) * 0.6;
      p += v * uDt;
      p *= (length(p) > 2.5) ? 0.8 : 1.0;
      gl_FragColor = vec4(p, 1.0);
    }`,
});
const simScene = new THREE.Scene();
const simCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
simScene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), simMat));

// inisialisasi: salin initTex ke rtA (dt = 0, hanya menyalin)
simMat.uniforms.tPrev.value = initTex;
simMat.uniforms.uDt.value = 0;
renderer.setRenderTarget(rtA);
renderer.render(simScene, simCam);
renderer.setRenderTarget(null);

function stepSim(dt, t) {
  simMat.uniforms.tPrev.value = rtA.texture;
  simMat.uniforms.uDt.value = dt;
  simMat.uniforms.uTime.value = t;
  renderer.setRenderTarget(rtB);
  renderer.render(simScene, simCam);
  renderer.setRenderTarget(null);
  [rtA, rtB] = [rtB, rtA]; // rtA sekarang berisi hasil terbaru
}

// partikel: posisi diambil dari tekstur, bukan dari attribute position
const uvs = new Float32Array(N * 2);
for (let i = 0; i < N; i++) {
  uvs[i * 2] = ((i % SIZE) + 0.5) / SIZE;
  uvs[i * 2 + 1] = (Math.floor(i / SIZE) + 0.5) / SIZE;
}
const pgeo = new THREE.BufferGeometry();
pgeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3));
pgeo.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));

const pmat = new THREE.ShaderMaterial({
  uniforms: { tPos: { value: null }, uSize: { value: 3.0 } },
  vertexShader: `
    uniform sampler2D tPos;
    uniform float uSize;
    varying float vD;
    void main() {
      vec3 p = texture2D(tPos, uv).xyz;
      vec4 mv = modelViewMatrix * vec4(p, 1.0);
      gl_Position = projectionMatrix * mv;
      gl_PointSize = uSize / max(-mv.z, 0.01);
      vD = length(p);
    }`,
  fragmentShader: `
    varying float vD;
    void main() {
      vec2 c = gl_PointCoord - 0.5;
      if (dot(c, c) > 0.25) discard;
      vec3 col = mix(vec3(1.0, 0.6, 0.2), vec3(0.2, 0.6, 1.0), clamp(vD / 2.5, 0.0, 1.0));
      gl_FragColor = vec4(col, 1.0);
    }`,
});
const points = new THREE.Points(pgeo, pmat);
points.frustumCulled = false; // posisi nol di CPU, jadi culling akan salah
scene.add(points);

function frame(dt, t) {
  stepSim(dt, t);
  pmat.uniforms.tPos.value = rtA.texture;
  renderer.render(scene, camera);
}
```

Catatan: untuk export, panggil frame(1 / FPS, i / FPS) secara berurutan dari i = 0. Jangan pakai dt dari jam dinding, karena simulasi jadi tidak bisa diulang.

## 3. SHADER TINGKAT LANJUT
### 3.1 Anatomi shader di three.js
- ShaderMaterial: three.js otomatis menambahkan deklarasi untuk position, normal, uv, modelMatrix, viewMatrix, modelViewMatrix, projectionMatrix, normalMatrix, dan instanceMatrix (kalau InstancedMesh). Atribut dan uniform buatanmu harus dideklarasikan sendiri.
- RawShaderMaterial: tidak ada prefix. Semua deklarasi ditulis manual. Pakai ini hanya kalau perlu kontrol penuh.
- ShaderMaterial tidak menerapkan konversi color space kecuali kamu sertakan chunk colorspace_fragment. Ini penting untuk pass picking dan data.

### 3.2 Noise: hash, value noise, fbm
Logika: hash mengubah koordinat lattice menjadi angka acak yang tetap. Value noise menginterpolasi delapan sudut sel dengan kurva kubik, sehingga tepi sel tidak kelihatan. fbm menjumlahkan beberapa oktaf dengan amplitudo yang mengecil. Hasil fbm berada di kisaran 0 sampai sekitar 0,97.

```glsl
float hash31(vec3 p) {
  p = fract(p * 0.3183099 + vec3(0.1));
  p *= 17.0;
  return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float vnoise(vec3 x) {
  vec3 i = floor(x);
  vec3 f = fract(x);
  f = f * f * (3.0 - 2.0 * f);
  float c000 = hash31(i + vec3(0.0, 0.0, 0.0));
  float c100 = hash31(i + vec3(1.0, 0.0, 0.0));
  float c010 = hash31(i + vec3(0.0, 1.0, 0.0));
  float c110 = hash31(i + vec3(1.0, 1.0, 0.0));
  float c001 = hash31(i + vec3(0.0, 0.0, 1.0));
  float c101 = hash31(i + vec3(1.0, 0.0, 1.0));
  float c011 = hash31(i + vec3(0.0, 1.0, 1.0));
  float c111 = hash31(i + vec3(1.0, 1.0, 1.0));
  float z0 = mix(mix(c000, c100, f.x), mix(c010, c110, f.x), f.y);
  float z1 = mix(mix(c001, c101, f.x), mix(c011, c111, f.x), f.y);
  return mix(z0, z1, f.z);
}

float fbm(vec3 p) {
  float sum = 0.0;
  float amp = 0.5;
  for (int i = 0; i < 5; i++) {
    sum += amp * vnoise(p);
    p = p * 2.02 + vec3(1.7, 9.2, 3.1);
    amp *= 0.5;
  }
  return sum;
}
```

Domain warping: noise yang dimasukkan ke noise lain menghasilkan bentuk seperti asap dan marmer.

```glsl
float warped(vec3 p, float t) {
  vec3 q = vec3(fbm(p + t), fbm(p + vec3(5.2, 1.3, 2.8)), fbm(p + vec3(1.7, 9.2, 3.4)));
  return fbm(p + 1.5 * q);
}
```

### 3.3 Fresnel rim (glow tepi)
Logika: sudut pandang yang hampir sejajar dengan permukaan memantulkan lebih banyak cahaya. Dot antara normal dan arah ke kamera mendekati nol di tepi. Dipangkatkan, hasilnya cepat berubah dan terlihat seperti tepi bercahaya.

```glsl
// vertex
varying vec3 vNormalV;
varying vec3 vToCam;
void main() {
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  vNormalV = normalize(normalMatrix * normal);
  vToCam = normalize(-mv.xyz);
  gl_Position = projectionMatrix * mv;
}

// fragment
varying vec3 vNormalV;
varying vec3 vToCam;
uniform vec3 uRim;
void main() {
  float f = pow(1.0 - max(dot(normalize(vNormalV), normalize(vToCam)), 0.0), 3.0);
  gl_FragColor = vec4(uRim * f, f);
}
```
Pakai dengan transparent: true, depthWrite: false, dan blending: THREE.AdditiveBlending.

### 3.4 Derivatif dan normal dari shader
Di WebGL2 (GLSL 3.00), dFdx dan dFdy tersedia tanpa ekstensi. Dengan dua itu kamu bisa membuat normal flat dari posisi dunia. Pakai hanya kalau normal dari geometry tidak cukup.

## 4. PBR TINGKAT LANJUT
### 4.1 MeshPhysicalMaterial
- clearcoat dan clearcoatRoughness: lapisan pernis di atas cat. Cocok untuk mobil, cangkang, dan permukaan basah.
- transmission dan thickness, plus ior: kaca dan cairan. Transmission memakai pass tambahan, jadi mahal. Batasi jumlah objek transmissive dalam satu scene.
- iridescence: efek lapisan tipis seperti minyak di air.
- sheen dan sheenRoughness: kain dan beludru.

```js
const glass = new THREE.MeshPhysicalMaterial({
  color: 0xffffff,
  transmission: 1.0,
  thickness: 0.6,
  roughness: 0.05,
  ior: 1.45,
  iridescence: 0.3,
});
```

### 4.2 Environment map dari RoomEnvironment
Logika: material PBR terlihat hidup hanya kalau ada pantulan lingkungan. PMREMGenerator mengubah scene menjadi peta pantulan yang diblur sesuai roughness.

```js
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
// saat scene dibuang: pmrem.dispose();
```

### 4.3 Tone mapping
- ACESFilmicToneMapping: warna lebih hangat, highlight cenderung jenuh.
- AgXToneMapping: lebih netral, highlight lebih halus.
Pilih satu dan uji pada warna brand. Tone mapping mengubah hasil visual secara keseluruhan, jadi jangan ganti di tengah proyek tanpa uji ulang.

```js
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.0;
```

## 5. BAYANGAN YANG BERSIH
Logika: bayangan dari DirectionalLight dibentuk oleh kamera ortografis di dalam light. Frustum yang terlalu besar membuat resolusi bayangan jelek. Frustum yang terlalu kecil memotong objek. Acne (garis-garis di permukaan yang seharusnya terang) diperbaiki dengan bias dan normalBias.

```js
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap; // nama tipe bisa berubah antar versi, cek catatan rilis

key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
const sc = key.shadow.camera;
sc.left = -6; sc.right = 6; sc.top = 6; sc.bottom = -6;
sc.near = 0.5; sc.far = 20;
sc.updateProjectionMatrix();
key.shadow.bias = -0.0005;
key.shadow.normalBias = 0.02;

hero.castShadow = true;
floor.receiveShadow = true;
```
Aturan: frustum bayangan harus membungkus area yang benar-benar terlihat. Cek dengan memberi warna pada kamera bayangan saat debugging.

## 6. ANIMASI: GLTF, MIXER, MORPH
Logika: model dari DCC (Blender, dll) biasanya membawa clip animasi dan morph target. AnimationMixer memutar clip. Untuk export deterministik, pakai setTime(t) dan bukan update(dt).

```js
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';

const draco = new DRACOLoader().setDecoderPath('https://unpkg.com/three@0.170.0/examples/jsm/libs/draco/');
const loader = new GLTFLoader().setDRACOLoader(draco);
const gltf = await loader.loadAsync('model.glb');
scene.add(gltf.scene);

const mixer = new THREE.AnimationMixer(gltf.scene);
const actions = Object.fromEntries(gltf.animations.map((c) => [c.name, mixer.clipAction(c)]));

// crossfade dari Idle ke Walk
const from = actions.Idle;
const to = actions.Walk;
to.reset().play();
from.crossFadeTo(to, 0.4, true);

// live: mixer.update(dt);
// export: mixer.setTime(t);
```

Morph target: nilai pengaruh tiap target ada di mesh.morphTargetInfluences, dan nama targetnya ada di mesh.morphTargetDictionary.

```js
const head = gltf.scene.getObjectByName('Head');
const smile = head.morphTargetDictionary['smile'];
head.morphTargetInfluences[smile] = 0.7;
```

Kompresi: KTX2Loader untuk tekstur, DRACOLoader untuk mesh. Keduanya butuh path decoder. Importmap tidak berlaku di worker (lihat bagian 13).

## 7. KURVA, JALUR, DAN KAMERA SINEMATIK
### 7.1 CatmullRomCurve3
Logika: kurva melewati titik kontrol. Parameter u dari 0 sampai 1 diperlakukan sebagai panjang busur (getPointAt), sehingga kecepatan kamera rata. Parameter 'centripetal' mencegah loop kecil di antara titik yang berdekatan.

```js
const path = new THREE.CatmullRomCurve3(
  [
    new THREE.Vector3(-3, 0, 0),
    new THREE.Vector3(0, 1, -2),
    new THREE.Vector3(3, 0, 0),
    new THREE.Vector3(0, -1, 2),
  ],
  true,
  'centripetal'
);
const tube = new THREE.Mesh(
  new THREE.TubeGeometry(path, 300, 0.05, 12, true),
  new THREE.MeshStandardMaterial({ color: 0x88aaff })
);
scene.add(tube);
```

### 7.2 Rig kamera dengan smoothing
Logika: kamera tidak langsung menempel ke titik kurva. Posisi dan titik tatap dihaluskan dengan lerp berbasis dt. Titik tatap diambil sedikit di depan, supaya kamera melihat ke arah gerak.

```js
const lookAtNow = new THREE.Vector3();
function cameraRig(p, dt) {
  const alpha = 1 - Math.exp(-6 * dt);
  const pos = path.getPointAt(p);
  const ahead = path.getPointAt((p + 0.02) % 1);
  camera.position.lerp(pos, alpha);
  lookAtNow.lerp(ahead, alpha);
  camera.lookAt(lookAtNow);
}
```

### 7.3 Orientasi dengan quaternion
Logika: Euler angles mengalami gimbal lock dan urutan rotasi membuat hasilnya salah. Untuk rotasi objek yang halus, pakai quaternion dan slerp.

```js
const targetQ = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI / 2, 0));
obj.quaternion.slerp(targetQ, 1 - Math.exp(-8 * dt));
```

Untuk memindahkan objek ke parent lain tanpa lompatan posisi, pakai attach (bukan add). attach mempertahankan transform dunia.

```js
newParent.attach(obj);
```

## 8. LOD DAN CULLING
Logika: objek yang jauh tidak perlu geometry detail. LOD memilih level berdasarkan jarak kamera. Renderer memanggil update LOD secara otomatis saat render.

```js
const lod = new THREE.LOD();
lod.addLevel(highMesh, 0);
lod.addLevel(midMesh, 15);
lod.addLevel(lowMesh, 40);
scene.add(lod);
```

Culling manual untuk objek yang dibuat di shader atau yang tidak diatur frustumCulled:

```js
const frustum = new THREE.Frustum();
const pv = new THREE.Matrix4();
pv.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
frustum.setFromProjectionMatrix(pv);
const visible = frustum.intersectsObject(mesh);
mesh.visible = visible;
```

## 9. INSTANCING TINGKAT LANJUT
Logika: update matriks per instance lewat CPU itu mahal kalau jumlahnya besar. Pindahkan gerak ke shader dengan atribut per instance. Setiap instance membawa seed dan shader menghitung posisi dari seed dan t.

```js
const COUNT = 5000;
const seeds = new Float32Array(COUNT);
for (let i = 0; i < COUNT; i++) seeds[i] = Math.random();

const igeo = new THREE.BoxGeometry(0.08, 0.08, 0.08);
igeo.setAttribute('aSeed', new THREE.InstancedBufferAttribute(seeds, 1));

const imat = new THREE.ShaderMaterial({
  uniforms: { uTime: { value: 0 } },
  vertexShader: `
    attribute float aSeed;
    uniform float uTime;
    varying float vS;
    void main() {
      vec3 p = position;
      p.y += sin(uTime * 2.0 + aSeed * 6.2831) * 0.2;
      vec4 wp = modelMatrix * instanceMatrix * vec4(p, 1.0);
      gl_Position = projectionMatrix * viewMatrix * wp;
      vS = aSeed;
    }`,
  fragmentShader: `
    varying float vS;
    void main() {
      gl_FragColor = vec4(vec3(vS), 1.0);
    }`,
});
const inst = new THREE.InstancedMesh(igeo, imat, COUNT);
// isi instanceMatrix sekali di awal, lalu gerak di shader
scene.add(inst);
```

Catatan: satu InstancedMesh per material. Kalau butuh dua material, buat dua InstancedMesh.

## 10. POST-PROCESSING KUSTOM
Logika: pass kustom adalah shader yang membaca hasil pass sebelumnya lewat tDiffuse. Chromatic aberration memisahkan kanal R, G, dan B dengan offset dari pusat layar. Grain menambahkan noise per frame.

```js
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';

const GrainAberr = {
  uniforms: {
    tDiffuse: { value: null },
    uTime: { value: 0 },
    uAber: { value: 0.003 },
    uGrain: { value: 0.06 },
  },
  vertexShader: `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: `
    uniform sampler2D tDiffuse;
    uniform float uTime;
    uniform float uAber;
    uniform float uGrain;
    varying vec2 vUv;
    float rnd(vec2 p) {
      return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
    }
    void main() {
      vec2 d = vUv - 0.5;
      float r = texture2D(tDiffuse, vUv + d * uAber).r;
      float g = texture2D(tDiffuse, vUv).g;
      float b = texture2D(tDiffuse, vUv - d * uAber).b;
      vec3 c = vec3(r, g, b);
      c += (rnd(vUv * 1000.0 + uTime) - 0.5) * uGrain;
      gl_FragColor = vec4(c, 1.0);
    }`,
};
const grainPass = new ShaderPass(GrainAberr);
composer.addPass(grainPass);
// loop: grainPass.uniforms.uTime.value = t;
```

Catatan: hash sin-based (rnd) bisa tidak stabil di GPU mobile dengan presisi rendah. Kalau ada artefak, ganti dengan hash integer atau pakai tekstur noise. Pass ini menaruh OutputPass di belakang agar color space tetap benar.

Aturan urutan: RenderPass, lalu efek kustom, lalu OutputPass. Pass mahal seperti bloom sebaiknya berjalan di setengah resolusi.

## 11. GPU PICKING (HOVER DI INSTANCE)
Logika: setiap instance diberi ID unik. Scene pick dirender ke render target 1x1 dengan camera.setViewOffset, sehingga hanya piksel di bawah pointer yang diproses. ID dienkode ke RGB, lalu dibaca dengan readRenderTargetPixels. Pass ini memakai ShaderMaterial dengan output mentah supaya tidak kena konversi color space.

```js
const ids = new Float32Array(COUNT);
for (let i = 0; i < COUNT; i++) ids[i] = i + 1; // 0 berarti tidak ada objek
const pgeo2 = igeo.clone();
pgeo2.setAttribute('aId', new THREE.InstancedBufferAttribute(ids, 1));

const pickMat = new THREE.ShaderMaterial({
  vertexShader: `
    attribute float aId;
    varying float vId;
    void main() {
      vId = aId;
      gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: `
    varying float vId;
    void main() {
      vec3 enc = vec3(floor(vId / 65536.0), mod(floor(vId / 256.0), 256.0), mod(vId, 256.0)) / 255.0;
      gl_FragColor = vec4(enc, 1.0);
    }`,
});
const pickScene = new THREE.Scene();
const pickInst = new THREE.InstancedMesh(pgeo2, pickMat, COUNT);
pickInst.instanceMatrix = inst.instanceMatrix; // berbagi attribute: matriks pick selalu sama dengan mesh yang terlihat
pickScene.add(pickInst);

const pickRT = new THREE.WebGLRenderTarget(1, 1);
const pickBuf = new Uint8Array(4);

function pickAt(px, py) {
  // px, py dalam piksel drawing buffer, origin kiri atas
  camera.setViewOffset(renderer.domElement.width, renderer.domElement.height, px, py, 1, 1);
  renderer.setRenderTarget(pickRT);
  renderer.render(pickScene, camera);
  renderer.setRenderTarget(null);
  camera.clearViewOffset();
  renderer.readRenderTargetPixels(pickRT, 0, 0, 1, 1, pickBuf);
  return pickBuf[0] * 65536 + pickBuf[1] * 256 + pickBuf[2]; // 0 berarti tidak kena
}
```

Catatan:
- Panggil pickAt dengan throttle, misalnya saat pointer bergerak dan tidak lebih sering dari 30 kali per detik. Setiap panggilan menggambar ulang scene pick.
- Pastikan matriks instance pick sama dengan mesh yang terlihat. Kalau instance bergerak di shader, pick juga harus memakai shader gerak yang sama, bukan hanya instanceMatrix.
- Kalau dipakai, kamera harus sudah diupdate (updateMatrixWorld) sebelum pick.

## 12. AUDIO-REAKTIF DAN EXPORT DETERMINISTIK
Logika: AnalyserNode memberi spektrum realtime. Itu cocok untuk pratinjau, tetapi tidak bisa diulang saat export. Untuk export, dekode audio sekali, hitung energi per frame di luar loop, lalu simpan sebagai array.

```js
// realtime (pratinjau, butuh gestur pengguna untuk AudioContext)
const actx = new AudioContext();
const analyser = actx.createAnalyser();
analyser.fftSize = 512;
const bins = new Uint8Array(analyser.frequencyBinCount);
function liveLevel() {
  analyser.getByteFrequencyData(bins);
  return bins[2] / 255;
}

// export deterministik: energi RMS per frame
async function levelsPerFrame(url, fps) {
  const ctx = new OfflineAudioContext(1, 1, 44100);
  const buf = await ctx.decodeAudioData(await (await fetch(url)).arrayBuffer());
  const data = buf.getChannelData(0);
  const step = Math.floor(buf.sampleRate / fps);
  const out = new Float32Array(Math.floor(data.length / step));
  for (let f = 0; f < out.length; f++) {
    let s = 0;
    for (let i = f * step; i < (f + 1) * step; i++) s += data[i] * data[i];
    out[f] = Math.sqrt(s / step);
  }
  return out;
}
// export: const levels = await levelsPerFrame(url, 30); lalu pakai levels[i] di frame i
```

## 13. WORKER DAN OFFSCREENCANVAS
Logika: render berat dipindah ke worker supaya UI utama tetap responsif. Canvas dipindahkan lewat transferControlToOffscreen. Worker tidak punya DOM, jadi ukuran dan input dikirim lewat pesan.

Gotcha penting: importmap tidak berlaku di worker. Worker harus memakai URL absolut untuk three.js.

main.js:
```js
const canvas = document.querySelector('canvas');
const off = canvas.transferControlToOffscreen();
const worker = new Worker('render-worker.js', { type: 'module' });
worker.postMessage(
  { type: 'init', canvas: off, w: innerWidth, h: innerHeight, dpr: devicePixelRatio },
  [off]
);
addEventListener('resize', () =>
  worker.postMessage({ type: 'resize', w: innerWidth, h: innerHeight, dpr: devicePixelRatio })
);
addEventListener('pointermove', (e) =>
  worker.postMessage({ type: 'pointer', x: e.clientX, y: e.clientY })
);
// main yang memegang jam: frame dikirim sebagai tick
function loop(now) {
  worker.postMessage({ type: 'tick', t: now / 1000 });
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
```

render-worker.js:
```js
import * as THREE from 'https://unpkg.com/three@0.170.0/build/three.module.js';

let renderer, scene, camera, cube;
self.onmessage = (e) => {
  const d = e.data;
  if (d.type === 'init') {
    renderer = new THREE.WebGLRenderer({ canvas: d.canvas, antialias: true });
    renderer.setPixelRatio(d.dpr);
    renderer.setSize(d.w, d.h, false); // tidak ada style di worker
    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(45, d.w / d.h, 0.1, 100);
    camera.position.z = 5;
    cube = new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshNormalMaterial());
    scene.add(cube);
  } else if (d.type === 'resize') {
    renderer.setPixelRatio(d.dpr);
    renderer.setSize(d.w, d.h, false);
    camera.aspect = d.w / d.h;
    camera.updateProjectionMatrix();
  } else if (d.type === 'tick') {
    cube.rotation.y = d.t;
    renderer.render(scene, camera);
  }
};
```

Catatan: input dari DOM harus diteruskan lewat pesan. Event seperti pointer tidak bisa didengar di worker. Pesan tick dari main juga menjaga render tetap deterministik, karena t selalu berasal dari satu sumber.

## 14. TEKS TINGKAT LANJUT
- Label dengan CanvasTexture dan sprite: gambar teks ke canvas, pakai sebagai tekstur, lalu tempel di Sprite. Sprite selalu menghadap kamera. Untuk banyak label, gabungkan ke satu atlas supaya draw call turun.
- Kualitas: atur ukuran canvas sesuai pixel ratio, dan pastikan ukuran font cukup besar. Teks kecil di atlas terlihat pecah.
- MSDF: multi-channel signed distance field. Lebih tajam dari SDF biasa pada sudut. Dibuat dengan generator eksternal, lalu dipakai di shader. Troika sudah SDF, jadi pakai MSDF hanya kalau troika tidak cukup.

```js
function labelSprite(text, { size = 128, color = '#ffffff' } = {}) {
  const c = document.createElement('canvas');
  c.width = c.height = size * 2;
  const g = c.getContext('2d');
  g.font = `bold ${size}px sans-serif`;
  g.fillStyle = color;
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillText(text, size, size);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false }));
  sp.scale.set(1, 1, 1);
  return sp;
}
```

## 15. ANGGARAN, DEBUGGING, DAN CONTEXT LOSS
### 15.1 Anggaran (perkiraan kerja, ukur di perangkat target)
- Draw call: target di bawah 100 di mobile. Desktop bisa lebih, tetapi tetap ukur.
- Vertex atau segitiga: jaga jumlahnya di bawah sekitar seratus ribu per frame di mobile sebagai titik awal.
- Tekstur: maksimal 2048 di mobile. Pakai mipmap dan kompresi KTX2 untuk aset besar.
- Pixel ratio: batasi ke 2. Untuk scene berat, 1,5 bisa menghemat banyak.
- Render target untuk bloom dan efek mahal: setengah resolusi.

### 15.2 Ukur per frame
```js
renderer.info.autoReset = false;
// di awal frame:
renderer.info.reset();
// setelah render:
console.log('calls', renderer.info.render.calls,
            'tris', renderer.info.render.triangles,
            'geo', renderer.info.memory.geometries,
            'tex', renderer.info.memory.textures);
```

Stats untuk pratinjau: three/addons/libs/stats.module.js. Untuk debugging GPU lebih dalam, pakai ekstensi inspector WebGL di browser.

### 15.3 Context loss
Browser bisa menghilangkan konteks WebGL (misalnya saat memori GPU penuh). Tanpa penanganan, layar jadi hitam dan tidak pulih.

```js
renderer.domElement.addEventListener('webglcontextlost', (e) => {
  e.preventDefault();          // izinkan pemulihan
  renderer.setAnimationLoop(null);
});
renderer.domElement.addEventListener('webglcontextrestored', () => {
  // buat ulang geometry, material, texture, dan render target di sini
  renderer.setAnimationLoop(loop);
});
```

### 15.4 Membaca error shader
Kesalahan shader muncul di console dengan nomor baris. Nomor baris dihitung setelah prefix three.js, jadi selisihnya beberapa baris. Cara cepat: pindahkan shader ke RawShaderMaterial sementara untuk melihat baris mana yang gagal tanpa prefix.

## 16. RESEP SIAP PAKAI
R1. Text dissolve dengan noise threshold dan tepi bercahaya. Pakai fbm dari bagian 3.2 di fragment shader TextGeometry. Piksel di bawah threshold di-discard. Tepi di atas threshold diwarnai dengan smoothstep.

```glsl
float n = fbm(vWorldPos * 2.0 + uTime * 0.2);
if (n < uThreshold) discard;
float edge = smoothstep(uThreshold, uThreshold + 0.05, n);
gl_FragColor = vec4(mix(uEdgeColor, uBase, edge), 1.0);
```

R2. Flow field partikel: bagian 2 dengan fungsi kecepatan dari gradien noise, bukan sinus sederhana.

R3. Kamera di spline dengan scroll: bagian 7 dengan p dari scroll yang dihaluskan (lihat threejs-code.md bagian 9).

R4. Riak gelombang dari pointer di grid instance: raycast pointer ke bidang, kirim titik hit sebagai uniform uMouse, lalu di shader hitung jarak dan gelombang dengan sin(d * k - t * w) * exp(-d * decay).

R5. Kaca di atas latar: MeshPhysicalMaterial dengan transmission, environment map dari bagian 4.2, dan satu objek latar yang berwarna kontras.

R6. Hover highlight: GPU picking dari bagian 11, lalu uniform uHover di material instance diset ke id yang dipilih.

## 17. LATIHAN TINGKAT LANJUT
6. GPGPU: jalankan bagian 2 dengan 256 x 256 partikel, pastikan FPS stabil di laptop.
7. GPU picking: 5000 instance, hover harus terasa langsung dan tidak menurunkan FPS di bawah 50 di laptop.
8. Shader fbm: buat fungsi fbm dan warped. Periksa bahwa output tidak keluar dari rentang yang diharapkan dan tidak ada garis di sambungan sel.
9. Export deterministik: render frame dengan t yang sama dua kali, lalu bandingkan piksel. Hasilnya harus identik.
10. Worker: pindahkan render ke worker. Pastikan UI tetap merespons saat render berat berjalan.

## 18. CHECKLIST RILIS TINGKAT LANJUT
- [ ] Versi three dan loader dipin di importmap (dan URL worker).
- [ ] Simulasi GPU memakai dt tetap saat export.
- [ ] Objek yang posisinya dihitung di shader punya frustumCulled = false atau culling manual.
- [ ] Pick memakai matriks yang sama dengan mesh yang terlihat.
- [ ] Efek mahal berjalan di setengah resolusi bila perlu.
- [ ] renderer.info sudah diukur di perangkat target.
- [ ] Context loss ditangani.
- [ ] Semua resource dibuang saat scene diganti (lihat threejs-code.md bagian 12).
- [ ] Reduced motion dihormati di semua efek amplitudo tinggi.

## 19. CATATAN VERIFIKASI
- Setiap blok JavaScript sudah diperiksa sintaksnya dengan node --check.
- Logika helper (spring, RNG ber-seed, damp, dan noise hash/fbm yang diporting ke JavaScript) sudah diuji di node.
- GLSL belum divalidasi compiler. Lingkungan kerja tidak punya browser atau GL. Cek di browser lewat console.
- Nama API three.js belum dijalankan (library three tidak tersedia secara offline). Cocokkan dengan dokumentasi versi yang dipin sebelum produksi.
- Angka anggaran pada bagian 15.1 adalah titik awal untuk diukur, bukan hasil pengukuran.
