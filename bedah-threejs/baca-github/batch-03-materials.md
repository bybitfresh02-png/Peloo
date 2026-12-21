# Batch GitHub 3 — src/materials (2026-12-21)

Metode: folder `tree/dev/src/materials` dicek dulu, lalu tiap file dibuka
satu per satu dari halaman blob GitHub branch `dev`. Tanpa clone, tanpa
instal, tanpa menjalankan script repo. File besar dilanjutkan dengan
`line_start` sampai ekornya terbaca bila ekstraksi mengizinkan.

Folder dev: 19 file utama + subfolder `nodes/` (19 file NodeMaterial +
`manager/`). Sama dengan daftar lokal 0.187.0, tidak ada file baru/hilang
di level atas. Catatan: `manager/` berada di dalam `nodes/`, bukan
sejajar materials.

## Status baca 19 file utama

Terbaca penuh (18, termasuk yang dilanjutkan line_start):

| File | Baris dev | Lokal 0.187.0 | Isi penting |
|---|---:|---:|---|
| Materials.js | 39 | 39 | Barrel export 18 material |
| LineBasicMaterial.js | 126 | 126 | color/map/fog; linewidth hanya SVGRenderer, WebGL/WebGPU selalu 1px |
| LineDashedMaterial.js | 93 | 86 | scale/dashSize/gapSize; wajib computeLineDistances |
| RawShaderMaterial.js | 42 | 42 | ShaderMaterial tanpa prepend uniform/attribute; hanya WebGLRenderer |
| MeshBasicMaterial.js | 277 | 274 | Tidak kena lampu; map/lightMap/aoMap/envMap/combine/reflectivity |
| MeshDepthMaterial.js | 158 | 158 | Depth near-far, depthPacking, displacement |
| MeshDistanceMaterial.js | 129 | 129 | Shadow point light; customDistanceMaterial agar bagian transparan tidak cast shadow |
| MeshNormalMaterial.js | 184 | 183 | Normal view-space ke RGB; bump/normal/displacement/flatShading |
| PointsMaterial.js | 148 | 146 | size px + sizeAttenuation; ukuran bisa kena cap hardware |
| ShadowMaterial.js | 91 | 91 | Transparan, hanya menerima bayangan; opacity mengatur gelapnya |
| SpriteMaterial.js | 143 | 143 | map/rotation/sizeAttenuation, transparent default |
| MeshMatcapMaterial.js | 270 | 269 | Lighting baked di tekstur matcap; tidak kena lampu, tidak self-shadow/receive shadow, tapi bisa cast |
| MeshLambertMaterial.js | 451 | 441 | Diffuse non-fisik per-fragment, tanpa specular; emissive/envMapIntensity |
| MeshToonMaterial.js | 357 | 354 | Toon shading; gradientMap wajib NearestFilter |
| MeshPhongMaterial.js | 469 | 460 | Blinn-Phong, specular 0x111111, shininess 30 |
| MeshStandardMaterial.js | 473 | 466 | PBR metallic-roughness; roughness 1, metalness 0; envMap PMREM kunci hasil |
| ShaderMaterial.js | 501 | 499 | GLSL custom hanya WebGL; uniforms/uniformsGroups, fog/lights/clipping opt-in, forceSinglePass default true, extensions clipCullDistance/multiDraw |
| MeshPhysicalMaterial.js | 686 | 685 | Puncak PBR: clearcoat, sheen, iridescence, anisotropy, transmission, dispersion, retroreflectivity, diffuseRoughness (EON); setter fitur menaikkan version saat melewati 0 (recompile program) |

TERPOTONG (1): `Material.js` — header halaman menunjukkan 1000 baris
(lokal 1.254), ekstraksi berhenti di tengah `fromJSON`
(`stencilWrite`), ekor file (dispose/needsUpdate/dll) tidak terbaca dari
GitHub pada batch ini. Yang terbaca: seluruh constructor properti dasar
(blending, side, vertexColors, opacity/transparent, alphaHash,
blendSrc/Dst/Equation + alpha terpisah, blendColor/blendAlpha, depth,
stencil, clippingPlanes hanya WebGLRenderer, shadowSide, colorWrite,
precision, polygonOffset, dithering, alphaToCoverage, premultipliedAlpha,
forceSinglePass, allowOverride, visible, toneMapped, userData, version,
alphaTest getter/setter), onBeforeRender/onBeforeCompile/
customProgramCacheKey, setValues, dan toJSON/fromJSON hampir penuh.

## Subfolder nodes/ (cakupan jujur)

Folder dibuka: 19 file sama seperti lokal. Dibaca langsung 3 file:

- `MeshSSSNodeMaterial.js` 166 baris dev (lokal 162), terbaca penuh.
  Eksperimental: SSS term ala GDC 2011 Colin Barré-Brisebois,
  thicknessColorNode mengaktifkan SSS, parameter distortion 0.1,
  ambient 0, attenuation 0.1, power 2, scale 10.
- `MeshPhysicalNodeMaterial.js` 574 baris dev (lokal 563), terbaca
  penuh via line_start. Tiap properti fisik punya pasangan `*Node`
  untuk menimpa nilai, atau accessor `material*` untuk memodifikasi;
  getter useClearcoat/useSheen/dll menentukan lighting model;
  setupSpecular/setupVariants/setupClearcoatNormal.
- `NodeMaterial.js` header 1000 baris (lokal 1.400), TERPOTONG di
  dekat akhir (setupLightMap). Yang terbaca: basis semua node material,
  properti node (lightsNode, envNode, aoNode, colorNode, normalNode,
  opacityNode, backdropNode, maskNode, positionNode, geometryNode,
  depthNode, received/castShadowNode, outputNode, fragmentNode,
  vertexNode, mrtNode), setup vertex/fragment, clipping hardware
  maks 8 plane, setupPosition (morph/skinning/displacement/batch/
  instancing), setupDiffuseColor (vertex/instance/batch/morph color,
  alphaTest, alphaHash).

16 file nodes lain hanya tercatat dari halaman folder, belum dibaca
isinya pada batch ini.

## Beda dev vs lokal 0.187.0

- Hampir semua file dev sedikit lebih panjang (+1 s.d. +10 baris),
  pola konsisten dengan penambahan dokumentasi colorSpace per map
  (map SRGB, lightMap/envMap LinearSRGB float, ao/bump/normal/
  displacement/alpha NoColorSpace) dan catatan WebGPU.
- LineDashedMaterial +7, MeshLambertMaterial +10, MeshPhongMaterial
  +9, MeshStandardMaterial +7: terutama dokumentasi envMapRotation/
  envMapIntensity vs Scene.environmentIntensity/Rotation.
- MeshPhysicalMaterial hanya +1 baris; fitur retroreflectivity,
  diffuseRoughness, dispersion sudah ada di lokal 0.187.0 juga.
  `iridescenceThicknessRange` deprecated sejak r187, diganti
  Minimum/Maximum.
- Material.js: alphaHash dan allowOverride sudah ada di lokal;
  perbedaan pasti ekor file tidak bisa dipastikan karena terpotong.

## Pelajaran untuk material karakter/film kita

1. Hierarki biaya: Basic/Matcap (tanpa lampu) < Lambert < Phong <
   Standard < Physical. Di CPU SwiftShader, Physical per piksel paling
   mahal; efeknya mati secara default dan menambah biaya saat
   dinyalakan. Karakter stylized cukup Standard, atau Matcap untuk
   tampilan mahal tanpa lampu sama sekali.
2. Sheen butuh sheenColor non-hitam; sheen saja tidak terlihat.
   Clearcoat untuk permukaan basah/plastik pisang, sheen untuk kain/
   bulu, transmission hanya bila perlu (mahal, opacity harus 1).
3. Setter clearcoat/sheen/transmission/dll menaikkan `version` saat
   melewati 0, artinya program shader dikompilasi ulang. Jangan
   menganimasikan nilai itu bolak-balik melewati nol per frame.
4. colorSpace tekstur menentukan benar/tidaknya warna: map dan
   emissiveMap SRGB; normal/roughness/metalness/ao/bump/alpha
   NoColorSpace; envMap/lightMap LinearSRGB float. Salah colorSpace =
   tekstur terlihat pucat/gelap, keluhan lama pengguna soal tekstur.
5. MeshToonMaterial + gradientMap NearestFilter adalah jalur gaya
   kartun/chibi yang terbaca jelas, cocok untuk gaya referensi
   pengguna; ShadowMaterial untuk bayangan di atas background foto.
6. alphaHash alternatif transparansi tanpa masalah sorting, dengan
   noise yang diredam TAA; berguna untuk daun/rambut/bulu alpha.
7. ShaderMaterial/RawShaderMaterial hanya WebGLRenderer; jalur
   WebGPU memakai NodeMaterial/TSL, termasuk SSS eksperimental yang
   relevan untuk kulit/telinga karakter bila nanti pindah WebGPU.
8. LineBasicMaterial linewidth diabaikan WebGL: garis tebal harus
   geometri (Line2 addon), bukan material garis biasa.
