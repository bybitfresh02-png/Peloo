# Batch 4 — src/lights (GitHub mrdoob/three.js branch dev)

Tanggal baca: 2026-12-21. Metode: hanya `browser.open` ke halaman blob GitHub
(`https://github.com/mrdoob/three.js/blob/dev/src/lights/<file>`). Tidak clone/instal/menjalankan script repo.
Pembanding lokal: three 0.187.0 di `~/workspace/motion_video/practice/exporter/node_modules/three/src/lights/`.

## Kejujuran akses (penting)

- Halaman folder `https://github.com/mrdoob/three.js/tree/dev/src/lights` TERBUKA tapi ekstraksi teksnya
  terpotong parah: hanya 4 baris, cuma menyebut `DirectionalLightShadow.js` (dicoba ulang dengan
  `line_start=0`, hasil sama). Jadi daftar file dev TIDAK bisa diverifikasi dari halaman folder.
  Daftar 12 file di bawah mengikuti daftar lokal + daftar tugas; tiap file blob-nya dibuka langsung
  satu per satu, dan 8 di antaranya terbukti ada di dev karena halamannya termuat penuh.
- 8 file terbaca PENUH dari GitHub (ekstraksi menampilkan seluruh baris, gutter nomor sampai baris
  terakhir + `export { ... }` di akhir): Light, AmbientLight, DirectionalLight, HemisphereLight,
  PointLight, RectAreaLight, SpotLight, LightProbe.
  Catatan ekstraksi: beberapa baris digabung koma dalam satu baris tampilan (mis. `}, dispose() {...}`)
  dan nama method `static registerNode` di Light.js tidak tampil di ekstraksi GitHub (hanya badan
  `this.prototype._lightNode = lightNodeClass;`) — itu artefak ekstraksi, bukan isi file.
- 4 file shadow GAGAL dibuka: LightShadow.js, DirectionalLightShadow.js, PointLightShadow.js,
  SpotLightShadow.js — keempatnya kena HTTP 429 (rate limit layanan browser) saat dibuka paralel.
  Sesuai aturan rate-limit, permintaan TIDAK diulang dalam batch ini. Isi dev keempat file ini
  BELUM terverifikasi; bagian shadow di bawah hanya ringkasan lokal 0.187.0, ditandai jelas.
  Perlu batch susulan (satu per satu, tidak paralel) untuk menutup celah ini.
- Subfolder `webgpu/` ada di lokal berisi `IESSpotLight.js` dan `ProjectorLight.js`; tidak dibuka
  dalam batch ini (di luar daftar tugas + rate limit). Keberadaannya di dev belum terverifikasi.

## Ringkasan per file (dev vs lokal 0.187.0)

| File | Baris GitHub dev (gutter) | Baris lokal (wc -l) | Status baca | Beda dev vs lokal |
|---|---|---|---|---|
| Light.js | 86 | 86 | penuh | tidak ada beda isi terlihat |
| AmbientLight.js | 42 | 42 | penuh | tidak ada |
| DirectionalLight.js | 113 | 113 | penuh | tidak ada |
| HemisphereLight.js | 76 | 76 | penuh | tidak ada |
| PointLight.js | 132 | 131 | penuh | +1 baris, isi terlihat sama (kemungkinan baris kosong) |
| RectAreaLight.js | 115 | 115 | penuh | dokumentasi: intensity kini disebut "measured in nits (cd/m²)" |
| SpotLight.js | 192 | 194 | penuh | contoh doc dibersihkan: baris nyasar `spotLight.shadow.camera.fov = 30;s` (+1 baris kosong) dihapus |
| LightProbe.js | 75 | 77 | penuh | BESAR: deprecated/removed sejak r188 (lihat bawah) |
| LightShadow.js | — | 380 | GAGAL 429 | belum terverifikasi |
| DirectionalLightShadow.js | — | 31 | GAGAL 429 | belum terverifikasi |
| PointLightShadow.js | — | 31 | GAGAL 429 | belum terverifikasi |
| SpotLightShadow.js | — | 98 | GAGAL 429 | belum terverifikasi |

### Light.js (86 baris, penuh)
Basis abstrak semua lampu, extends Object3D. Isi: `static registerNode(lightNodeClass)` yang
mendaftarkan kelas node WebGPURenderer ke `prototype._lightNode`; constructor `(color, intensity=1)`
mengisi `isLight=true`, `type='Light'`, `color=new Color(color)`, `intensity`; `copy()` dan
`toJSON()` (color sebagai hex). Sama dengan lokal.

### AmbientLight.js (42 baris, penuh)
Cahaya global merata, tanpa arah, tidak bisa bayangan. Hanya flag `isAmbientLight` + type di atas
constructor Light. Sama dengan lokal.

### DirectionalLight.js (113 baris, penuh)
Sinar sejajar seperti matahari; arah = dari `position` ke `target.position` (rotasi tidak berpengaruh —
sumber kebingungan klasik, ditegaskan di doc). Posisi awal disalin dari `Object3D.DEFAULT_UP` lalu
`updateMatrix()`. Punya `target` (Object3D, harus masuk scene kalau mau digeser) dan
`shadow = new DirectionalLightShadow()`. Ada `dispose()` yang meneruskan ke `shadow.dispose()`.
`copy()` meng-clone target dan shadow. Sama dengan lokal (termasuk dispose).

### HemisphereLight.js (76 baris, penuh)
Cahaya langit→tanah: `skyColor` jadi `color`, plus `groundColor`; posisi awal DEFAULT_UP.
Tidak bisa bayangan. Sama dengan lokal.

### PointLight.js (132 baris dev vs 131 lokal, penuh)
Bola lampu segala arah. Constructor `(color, intensity, distance=0, decay=2)`; intensity dalam
candela; `distance=0` = tanpa batas, decay 2 = inverse-square fisik. `power` (lumen) =
`intensity * 4π`, setter membaliknya. `shadow = new PointLightShadow()`, `dispose()` meneruskan ke
shadow. Isi terlihat identik dengan lokal; selisih +1 baris tidak terlihat sebagai beda kode
(kemungkinan baris kosong di akhir file).

### RectAreaLight.js (115 baris, penuh)
Panel persegi bercahaya merata (jendela/strip light). Batasan ditegaskan di doc: TIDAK ada shadow,
hanya material PBR (MeshStandard/Physical), wajib init `RectAreaLightUniformsLib` (WebGL) atau
`RectAreaLightTexturesLib` + `RectAreaLightNode.setLTC(...)` (WebGPU). Constructor
`(color, intensity, width=10, height=10)`; `power = intensity * width * height * π`.
Beda dev: doc parameter intensity kini "measured in nits (cd/m²)" (lokal hanya "strength/intensity").
Kode sama.

### SpotLight.js (192 baris dev vs 194 lokal, penuh)
Kerucut cahaya dari satu titik ke `target`. Constructor
`(color, intensity, distance=0, angle=π/3, penumbra=0, decay=2)`; intensity candela;
`power = intensity * π`. Properti penting: `map` (tekstur proyeksi/gobo yang memodulasi warna,
memakai frustum kamera shadow — lihat `SpotLightShadow#focus` — dan bekerja walau `castShadow`
mati), `shadow = new SpotLightShadow()`, `dispose()` meneruskan ke shadow.
Beda dev: contoh di doc dibersihkan dari baris nyasar lokal `spotLight.shadow.camera.fov = 30;s`.
Kode sama.

### LightProbe.js (75 baris dev vs 77 lokal, penuh) — BEDA TERBESAR
Di dev, LightProbe sudah **deprecated sejak r188 dan tidak lagi dievaluasi** WebGLRenderer maupun
WebGPURenderer: menambahkannya ke scene tidak berpengaruh apa-apa. Constructor kini memanggil
`warnOnce('LightProbe: "LightProbe" has been removed. Use "LightProbeGrid" or "Scene.environment" instead.')`
(import baru `warnOnce` dari `../utils.js`). Doc lama soal LightProbeGenerator/WebXR dihapus,
diganti arahan ke `LightProbeGrid` atau `Scene.environment`. Struktur lain tetap: `sh`
(SphericalHarmonics3), `isLightProbe`, copy/toJSON.
Di lokal 0.187.0 LightProbe masih berfungsi normal tanpa peringatan. Artinya: kalau nanti upgrade
ke r188+, pencahayaan berbasis LightProbe mati diam-diam — pakai `Scene.environment` (PMREM) saja.

### File shadow — BELUM terbaca di dev (429), ringkasan LOKAL 0.187.0 saja
- `LightShadow.js` (380 baris lokal): basis abstrak; default `intensity=1`, `bias=0`,
  `normalBias=0`, `radius=1`, `blurSamples=8`, `mapSize=512×512`, `autoUpdate=true`,
  `needsUpdate=false`, `biasNode=null` (jalur WebGPU/TSL); `updateMatrices(light)`,
  `getFrustum()`, `getViewportCount()`, copy/clone/toJSON.
- `DirectionalLightShadow.js` (31): LightShadow dengan kamera ortografik.
- `PointLightShadow.js` (31): LightShadow dengan kamera perspektif cube (6 viewport).
- `SpotLightShadow.js` (98): tambahan `focus=1`; `updateMatrices` menghitung
  `fov = RAD2DEG * 2 * light.angle * focus` dan aspect dari mapSize — jadi mengubah `angle`
  otomatis mengubah frustum shadow/proyeksi `map`.

## Temuan terpenting buat pencahayaan/bayangan film kita

1. **LightProbe mati di r188+** — jangan bangun pipeline cahaya film di atasnya; `Scene.environment`
   adalah jalur yang dipertahankan. Di 0.187.0 lokal masih jalan, tapi itu jalan buntu.
2. **Tidak ada perubahan perilaku** pada Light/Ambient/Directional/Hemisphere/Point/RectArea/Spot
   antara 0.187.0 dan dev — beda hanya dokumentasi (nits di RectArea, contoh Spot dibersihkan).
   Tuning cahaya film yang sekarang tidak akan berubah makna saat upgrade, kecuali LightProbe.
3. **SpotLight.map = gobo gratis**: tekstur proyeksi (mis. pola jendela/daun/kisi) memodulasi warna
   spot dan bekerja tanpa `castShadow` — murah untuk suasana horor (cahaya bulan lewat jendela)
   tanpa biaya shadow map. Frustumnya mengikuti `shadow.focus`.
4. **Satuan fisik konsisten**: Point/Spot intensity = candela dengan decay 2 inverse-square,
   RectArea = nits, `power` = lumen dengan faktor beda per jenis (4π point, π spot,
   width·height·π rect). Kalau mau menyamakan terang antar jenis lampu, samakan lewat `power`,
   bukan intensity mentah.
5. **Target harus masuk scene**: Directional/Spot mengarah ke `target.position`; menggeser target
   tanpa `scene.add(light.target)` tidak berpengaruh, dan rotasi lampu tidak mengarahkan apa pun.
6. **RectArea tanpa bayangan + wajib init lib** — bagus untuk fill lembut jendela, tapi jangan
   jadikan sumber bayangan utama; dan lupa `RectAreaLightUniformsLib.init()` = cahaya tidak benar.
7. **Default shadow lokal kecil**: mapSize 512, radius 1, blurSamples 8, bias/normalBias 0 —
   untuk film, naikkan mapSize dan set normalBias kecil untuk menghindari acne/peter-panning;
   `shadow.intensity` (lokal) bisa melembutkan bayangan tanpa mematikan lampu.
   (Poin ini dari lokal; dev belum terverifikasi karena 429.)
8. **dispose() berantai**: Directional/Point/Spot meneruskan dispose ke shadow-nya — panggil
   `light.dispose()` saat membuang lampu ber-shadow di scene yang berganti-ganti.

## Celah yang harus ditutup batch susulan
- LightShadow.js, DirectionalLightShadow.js, PointLightShadow.js, SpotLightShadow.js di dev
  (kena 429, tidak diulang sesuai aturan). Buka satu per satu, jangan paralel.
- Daftar file dev dari halaman folder tidak terverifikasi (ekstraksi terpotong 4 baris);
  subfolder `webgpu/` (lokal: IESSpotLight.js, ProjectorLight.js) belum dibuka.
