# Batch 14 — examples/jsm sisa folder penting (GitHub mrdoob/three.js branch dev)

Tanggal baca: 2026-12-21. Metode: hanya `browser.open` halaman tree/blob GitHub,
satu per satu dengan jeda ±22–28 detik setelah kena rate-limit. Tidak
clone/instal/menjalankan script repo. Pembanding lokal: katalog
`~/workspace/threejs-bedah/katalog.json` (three lokal 0.187.0; angka baris katalog
kadang beda ±1 dari gutter GitHub karena hitungan baris akhir — beda 1 baris tidak
dihitung sebagai beda isi). Batch 10 sebelumnya sudah membaca UnrealBloomPass +
RoomEnvironment penuh, OrbitControls + BufferGeometryUtils terpotong; itu tidak
diulang di sini.

## Kejujuran akses (penting)

- **Tree dev berhasil dibuka (12 folder):** controls, loaders, postprocessing,
  objects, shaders, environments, exporters, curves, webxr, physics, gpgpu, tsl.
- **Tree GAGAL 429 (4 folder):** utils, geometries, lines, modifiers — dibuka
  paralel di awal sesi dan kena rate-limit layanan browser; sesuai aturan
  permintaan itu tidak diulang dalam batch ini. Isi dev keempatnya **belum
  terverifikasi**; bagiannya di bawah murni katalog lokal, ditandai jelas.
- **Blob GAGAL 429 (2 file):** controls/PointerLockControls.js dan
  environments/DebugEnvironment.js. Tidak diulang; ringkasannya dari katalog lokal.
- **Blob terbaca PENUH dari dev (14 file, gutter sampai akhir + export terlihat):**
  postprocessing/ShaderPass (135), GlitchPass (177), BokehPass (218), FilmPass
  (113); objects/Water (393), Sky (717), Reflector (392);
  shaders/CopyShader (52), FXAAShader (297), LuminosityHighPassShader (69);
  loaders/DRACOLoader (776); exporters/OBJExporter (351); webxr/XRButton (261);
  curves/NURBSCurve (169).
- **Blob TERPOTONG ekstraksi (1 file):** controls/TransformControls.js — gutter
  mentok 1000, teks berhenti di tengah `getPointer`; total baris dev tidak
  diketahui (lokal 2004).
- **Blob header-saja (1 file):** loaders/RGBELoader.js — ekstraksi hanya memberi
  "18 lines (9 loc) · 268 Bytes", kode tidak ikut terekstrak. Isinya di bawah dari
  katalog/file lokal, ditandai.
- Artefak ekstraksi umum: baris digabung koma, sebagian baris hilang (terlihat di
  XRButton). Itu artefak ekstraksi, bukan isi file.
- **Koreksi asumsi tugas** (terverifikasi dari tree dev + katalog lokal):
  SSAOPass/GTAOPass **tidak ada lagi** di postprocessing dev;
  ImprovedNoise ada di `examples/jsm/math/`, bukan objects;
  GPUComputationRenderer ada di `examples/jsm/misc/`, bukan gpgpu;
  Flow adalah class di `modifiers/CurveModifier.js`, bukan folder curves.

## Ringkasan beda dev vs lokal (dari tree)

| Folder | Dev (tree) | Lokal (katalog) | Beda terlihat |
|---|---|---|---|
| controls | 9 file | 9 | nama sama persis |
| loaders | 53 file + 4 subfolder (collada, lwo, materialx, usd) | 73 (termasuk isi subfolder) | nama sama |
| postprocessing | 24 | 30 | **hilang: GTAOPass, SAOPass, SSAOPass, SSRPass, SavePass, TAARenderPass** |
| objects | 13 | 15 | **baru: Impostor.js; hilang: ReflectorForSSRPass, Refractor, Water2.js** |
| shaders | 35 | 52 | **hilang 17** (daftar di bawah) |
| utils | 429 | 19 | belum terverifikasi |
| geometries | 429 | 9 | belum terverifikasi |
| lines | 429 | 10 | belum terverifikasi |
| modifiers | 429 | 5 | belum terverifikasi |
| curves | 5 | 5 | sama |
| environments | 3 | 3 | sama |
| exporters | 8 | 8 | sama |
| webxr | 13 | 13 | sama |
| physics | 3 | 3 | sama |
| gpgpu | 3 | 2 | **baru: PrefixSum.js** |
| tsl | 5 subfolder + WebGLNodesHandler.js | 69 file | struktur sama; isi subfolder tidak dibuka |

Pola besarnya jelas: jalur WebGL lama (AO/SSR/TAA pass + shader pendukungnya)
dibuang dari dev, penggantinya hidup sebagai node TSL/WebGPU (tsl/display punya
GTAONode, SSAONode, SSRNode, TRAANode/TAAUNode di katalog lokal). Kalau nanti
upgrade dari 0.187.0 dan masih WebGLRenderer, jangan rencanakan SSAO/GTAO/SSR
dari addons — sudah tidak ada.

## Per folder

### controls (tree dev = lokal: 9 file)
ArcballControls (3544), DragControls (453), FirstPersonControls (513),
FlyControls (385), MapControls (117, extends OrbitControls), OrbitControls
(1986; batch 10 terpotong), PointerLockControls (265; **429 di batch ini**),
TrackballControls (1107), TransformControls (2004).
- **TransformControls.js (dev terpotong di gutter 1000):** gizmo
  translate/rotate/scale ala Blender, extends Controls, root+gizmo+plane
  terpisah (`getHelper()`-style root), properti via defineProperty yang
  menembakkan event `change` + `<prop>-changed`: camera, object, enabled, axis,
  mode, translation/rotation/scaleSnap, space world/local, size, dragging,
  showX/Y/Z. Yang terlihat baru/lebih kaya dari ingatan lokal: `viewport`
  (Vector4|null, untuk sub-canvas), showXY/showYZ/showXZ/showXYZE/showE,
  min/maxX/Y (dan presumably Z) untuk membatasi translasi, `setColors()`.
  Ekor file (handler pointer, gizmo geometry) tidak terlihat di dev.
- PointerLockControls (lokal saja): kunci pointer untuk FPS look; 265 baris.

### loaders (tree dev = lokal: 53 file + collada/lwo/materialx/usd)
Katalog lokal per kelompok — model: GLTFLoader (5007, batch 10), FBXLoader
(4661; parser biner+teks, AnimationParser — jalur impor karakter Mixamo),
OBJLoader+MTLLoader, STL/PLY/3MF/AMF/USD/USDZ/Collada/VRML/LDraw/VOX/dll;
tekstur/HDR: HDRLoader (464), EXRLoader (3412), UltraHDRLoader, KTX2Loader
(1322; Basis transcoder untuk tekstur GPU terkompresi, dipasang ke GLTFLoader
via setKTX2Loader), KTXLoader, DDS/PVR/TGA/TIFF/JXL, LUT loader (3dl/cube/image);
lain: FontLoader+Font, SVGLoader (3298), BVHLoader (motion capture), MD2/MDD,
GCode, IES, Gaussian splat (SPLAT/SPZ/KSPLAT/PLY + ekstensi glTF).
- **DRACOLoader.js (dev penuh, 776):** decode geometri Draco (.drc mandiri atau
  di dalam glTF) di Web Worker pool (workerLimit default 4), WASM dengan
  fallback JS. Beda dev yang terlihat: path decoder default kini relatif ke
  modul via `import.meta.url` (`../libs/draco/...`, plus `DRACO_GLTF_CONFIG`
  diekspor untuk varian glTF), `setDecoderPath()` menerima string **atau**
  objek `{js, wasm}`, dan `setDecoderConfig()` **deprecated, dihapus r194**.
  Cache task per buffer (WeakMap): buffer yang sudah di-transfer tidak bisa
  di-decode ulang dengan setting beda. Vertex color .drc diasumsikan sRGB,
  dari glTF linear.
- **RGBELoader.js (dev header-saja, 18 baris):** lokal membuktikan ini alias
  deprecated sejak r180 — `class RGBELoader extends HDRLoader` + console.warn
  "use HDRLoader instead". Pakai HDRLoader untuk .hdr environment.
- FBXLoader/KTX2Loader tidak dibuka blob-nya di batch ini (kuota rate-limit);
  ringkasan di atas dari katalog lokal.

### postprocessing (dev 24, lokal 30 — 6 pass WebGL hilang, lihat tabel)
Sisa dev: Afterimage, Bloom, Bokeh, Clear, CubeTexture, DotScreen,
EffectComposer, FXAA, Film, Glitch, Halftone, LUT, Mask (+ClearMask), Outline,
Output, Pass (+FullScreenQuad), Render, RenderPixelated, RenderTransition,
SMAA, SSAA, Shader, Texture, UnrealBloom. Lokal tambahan yang hilang di dev:
GTAO (736), SAO (408), SSAO (528), SSR (859), Save (133), TAARender (244).
- **ShaderPass.js (dev penuh, 135):** bungkus shader object `{uniforms,
  vertex/fragment}` atau ShaderMaterial jadi pass; uniforms di-clone
  (UniformsUtils.clone) kecuali material diberikan langsung; render mengisi
  uniform textureID (default `tDiffuse`) dari readBuffer lalu FullScreenQuad
  ke writeBuffer/layar. Ini pintu efek custom kita (vignette, grain, grade).
- **GlitchPass.js (dev penuh, 177):** DigitalGlitch shader + heightmap acak
  DataTexture (dt_size 64). Trigger acak tiap 120–240 frame: ledakan glitch
  (amount ~1/30), lalu sisa 1/5 interval glitch kecil (1/90), selebihnya
  bypass. `goWild=true` = glitch terus. Random per frame — untuk film
  deterministik perlu di-seed/diatur manual per shot, jangan andalkan trigger.
- **FilmPass.js (dev penuh, 113):** grain film, `constructor(intensity=0.5,
  grayscale=false)`, time maju dari deltaTime composer. Murah, cocok horor.
- **BokehPass.js (dev penuh, 218):** DOF: render depth scene (override
  MeshDepthMaterial RGBADepthPacking, HalfFloat, Nearest) lalu BokehShader
  dengan focus/aperture/maxblur; near/far disegarkan tiap render, aspect di
  setSize. Catatan: overrideMaterial menimpa material scene sesaat — objek
  transparan/points akan ikut jadi depth padat.
- UnrealBloomPass sudah penuh di batch 10; SMAAPass (231 lokal) tidak dibuka
  blob-nya — katalog saja: AA morfologi 3 pass (edges/weights/blend) memakai
  SMAAShader + tekstur area/search bawaan.

### objects (dev 13, lokal 15)
Dev: GaussianSplat, GroundedSkybox, **Impostor (baru)**, Lensflare,
LensflareMesh, MarchingCubes (batch 10: ditulis ulang), Reflector, ShadowMesh,
Sky, SkyMesh, Water, Water2Mesh, WaterMesh. Hilang dari lokal:
ReflectorForSSRPass, Refractor, Water2.js. ImprovedNoise bukan di sini
(math/ImprovedNoise.js, 89 baris lokal: Perlin noise klasik).
- **Sky.js (dev penuh, 717 vs lokal 343 — ditulis ulang besar):** skydome
  Preetham kini dengan **awan volumetrik slab** (cloudCoverage/Density/
  Elevation/Scale/Speed, noise gradient di-bake sekali ke tekstur tiling
  512² HalfFloat RedFormat + mipmap, integrasi 4 langkah, self-shadow ke
  matahari, fase Henyey-Greenstein dual-lobe), absorpsi ozon
  (absorptionScale/Color), mieColor/mieAlbedo/mieDirectionalGSpread, sunSize +
  limb darkening, showSunDisc, `time` untuk drift awan, dispose() lengkap.
  **`turbidity` deprecated r188** (warnOnce saat di-set; ganti dengan
  mieCoefficient × turbidity/2). WebGL saja; WebGPU pakai SkyMesh.
  Ini kandidat langit desa/senja film kita kalau upgrade — tapi shader-nya
  berat untuk CPU software-render; uji dulu per frame.
- **Water.js (dev penuh, 393 vs lokal 375):** air datar reflektif: render
  scene dari kamera cermin (oblique clip plane) ke render target HalfFloat
  512², fragment mencampur refleksi terdistorsi normal map (4 tap noise
  bergerak oleh uniform time) + specular matahari + Fresnel reflectance
  0.02–1. Opsi: textureWidth/Height, clipBias, alpha, waterNormals,
  sunDirection/Color, waterColor, distortionScale (20), side, fog.
  Beda dev: ada `dispose()` (super + renderTarget + material). Biaya = scene
  dirender dua kali; di mesin CPU kita pakai texture kecil (256) atau hanya
  shot danau/sawah.
- **Reflector.js (dev penuh, 392 vs lokal 391):** cermin datar murni, shader
  overlay-blend warna. Beda dev yang terlihat: `forceUpdate`,
  opsi `multisample` (default 4, samples di render target HalfFloat),
  `getRenderTarget()`, `getReflectionCamera(camera)` dengan WeakMap clone
  kamera (mendukung kamera ortografik + view offset dicerminkan), dispose().
  Untuk cermin horor: ini + sedikit distorsi custom lebih terkendali daripada
  Water.
- Lensflare (490) / LensflareMesh (377): katalog saja — sprite flare mengikuti
  posisi cahaya, elemen dengan jarak/ukuran; versi Mesh untuk WebGPU/node.

### shaders (dev 35, lokal 52 — 17 hilang)
Hilang di dev: ACESFilmicToneMapping, Basic, Blend, DOFMipMap,
DepthLimitedBlur, Exposure, FreiChen, GTAO, GammaCorrection, NormalMap,
PoissonDenoise, SAO, SSAO, SSR, SubsurfaceScattering, UnpackDepthRGBA,
WaterRefraction. Sisa dev antara lain Afterimage, BleachBypass, Bokeh(+2),
BrightnessContrast, ColorCorrection, Colorify, Convolution, Copy,
DigitalGlitch, DotScreen, FXAA, Film, Focus, Halftone, blur H/V + tilt-shift,
HueSaturation, Kaleido, Luminosity(+HighPass), Mirror, Output, RGBShift,
SMAA, Sepia, Sobel, Technicolor, Toon (4 varian), TriangleBlur, Velocity,
Vignette, Volume. Semua shader object polos `{name, uniforms, vertex,
fragment}` untuk ShaderPass.
- **CopyShader.js (dev penuh, 52):** salin tDiffuse × opacity. Dipakai
  EffectComposer/UnrealBloom untuk blend.
- **LuminosityHighPassShader.js (dev penuh, 69):** loloskan piksel di atas
  luminosityThreshold dengan smoothstep selebar smoothWidth, clamp ke rentang
  HalfFloat (65504) anti-NaN; jantung ekstraksi bright-pass UnrealBloom.
- **FXAAShader.js (dev penuh, 297):** FXAA kualitas konsol (edge search 6
  langkah, subpixel blend); uniform `resolution` = 1/ukuran **wajib di-set
  manual** dan diperbarui saat resize — sumber bug klasik. Jalankan **setelah**
  OutputPass (butuh input sRGB).

### utils (tree 429 — katalog lokal saja, dev belum terverifikasi)
19 file: BufferGeometryUtils (1524; batch 10 terpotong — mergeGeometries,
mergeVertices, computeMikkTSpaceTangents, toCreasedNormals, dll),
SkeletonUtils (497; clone/retarget/retargetClip — wajib untuk duplikasi
karakter skinned, batch 10 kena 429 juga), SceneUtils (364;
createMultiMaterialObject, sortInstancedMesh, reduceVertices),
WorkerPool (168; pool worker generik — pola yang dipakai DRACO/KTX2),
CameraUtils (frameCorners), ColorUtils (setKelvin — suhu warna lampu),
GeometryUtils (hilbert/gosper), GeometryCompressionUtils, MeshletGeometryUtils,
SceneOptimizer (460), SortUtils (radixSort), ShadowMapViewer(+GPU), UVsDebug,
unwrapUVs (866), GaussianSplatUtils, LDrawUtils, WebGL/WebGPUTextureUtils.

### geometries (tree 429 — katalog lokal saja)
9 file: RoundedBoxGeometry (217; kotak sudut membulat — prop/karakter chibi
lebih lembut dari Box), ParametricGeometry (173; permukaan dari fungsi
(u,v)→Vector3) + ParametricFunctions (klein, mobius, plane), DecalGeometry
(421; tempel luka/kotoran/logo ke permukaan), ConvexGeometry, LoftGeometry
(356), TextGeometry (103; butuh Font dari FontLoader), BoxLineGeometry,
TeapotGeometry.

### lines (tree 429 — katalog lokal saja)
10 file: Line2 (57) + LineGeometry (158) + LineMaterial (743) +
LineSegments2/Geometry + Wireframe/WireframeGeometry2, plus varian webgpu/.
Intinya garis tebal dalam piksel layar (linewidth bekerja, beda LineBasicMaterial)
dengan dashed/gap — untuk outline kartun, kabel, petir, jejak. LineMaterial
wajib `resolution` di-set dan diperbarui saat resize.

### modifiers (tree 429 — katalog lokal saja)
5 file: SimplifyModifier (140; kurangi vertex mesh — LOD prop jauh),
TessellateModifier (341; pecah segitiga besar — persiapan displacement),
EdgeSplitModifier (300; belah edge tajam untuk normal), CurveModifier (375;
**Flow** + InstancedFlow: tekuk mesh mengikuti kurva — ular, selang, teks
melengkung, karakter memanjang) dan CurveModifierGPU (257).

### curves (dev = lokal: 5 file)
CurveExtras (695; Heart, Helix, TrefoilKnot, GrannyKnot, Viviani, knot
dekoratif), NURBSCurve (170), NURBSSurface (99), NURBSUtils (533),
NURBSVolume (83).
- **NURBSCurve.js (dev penuh, 169):** extends Curve, control point Vector4
  (w=bobot), knots + degree + start/endKnot; getPoint memetakan t→u lalu
  calcBSplinePoint dan membagi w; getTangent dari calcNURBSDerivatives;
  copy/toJSON/fromJSON lengkap. Berguna untuk jalur kamera halus berbobot,
  tapi CatmullRomCurve3 core biasanya cukup.

### environments (dev = lokal: 3 file)
RoomEnvironment (186; batch 10 penuh — IBL ruangan via PMREM),
DebugEnvironment (103; **429 di batch ini** — katalog: scene debug untuk
memeriksa env map), ColorEnvironment (60; environment warna solid).

### exporters (dev = lokal: 8 file)
GLTFExporter (3857; ekspor scene/karakter + animasi ke .gltf/.glb — tidak
dibuka blob-nya, katalog saja), OBJExporter (352), STLExporter, PLYExporter,
DRACOExporter, KTX2Exporter, EXRExporter (1276), USDZExporter (1490).
- **OBJExporter.js (dev penuh, 351):** `parse(object)` → string OBJ; traverse
  mesh/line/points, vertex+normal ditransformasi ke world, uv, vertex color
  dikonversi ke sRGB, `usemtl` dari nama material tapi **tanpa file MTL**
  (geometri saja, tanpa skin/animasi). Untuk tukar prop statis saja; karakter
  tetap GLTFExporter.

### webxr (dev = lokal: 13 file)
ARButton, VRButton, XRButton, XRControllerModelFactory (416; model kontroler
dari profil WebXR — katalog saja), XRHandModelFactory + 3 model tangan,
OculusHandModel/Pointer, XREstimatedLight, XRPlanes, Text2D, WebGLXRFallback.
- **XRButton.js (dev penuh, 261 vs lokal 247):** `createButton(renderer,
  sessionInit)` mencoba immersive-ar dulu, jatuh ke immersive-vr;
  optionalFeatures default local-floor/bounded-floor/layers; tombol
  START/STOP XR, pesan XR NOT SUPPORTED/ALLOWED, fallback link HTTPS.
  Renderer boleh WebGL/WebGPU. Tidak relevan film offline kita kecuali
  preview VR set.

### physics (dev = lokal: 3 file, hanya dicatat)
AmmoPhysics (367), JoltPhysics (335), RapierPhysics (462) — pembungkus
`init()` async memuat engine WASM eksternal lalu `addMesh/addScene` +
`setMeshPosition` dsb (dari katalog; blob tidak dibuka). Untuk film kita
fisika deterministik per frame lebih aman disimulasikan sendiri/di-bake
daripada engine realtime, kecuali reruntuhan/benda jatuh massal.

### gpgpu (dev 3, lokal 2)
BitonicSort (723), CountingSort (272), **PrefixSum (baru di dev)** — sort/scan
GPU untuk WebGPU compute (mis. urut splat/partikel). GPUComputationRenderer
**bukan di sini**: ada di misc/GPUComputationRenderer.js (509 lokal; ping-pong
render target untuk simulasi partikel/flocking WebGL).

### tsl (tree dev: display/, lighting/, math/, shadows/, utils/ +
WebGLNodesHandler.js; isi subfolder tidak dibuka)
Katalog lokal 69 file. Yang paling relevan: display/ berisi pengganti
postprocessing WebGL yang hilang — GTAONode (`ao`), SSAONode, SSRNode, SSGINode,
BloomNode, DepthOfFieldNode, FilmNode, FXAANode, SMAANode, OutlineNode,
GodraysNode, LensflareNode, Lut3DNode, TRAANode/TAAUNode, AfterImageNode,
ChromaticAberrationNode, CRT, PixelationPassNode, RGBShiftNode, Sepia,
BleachBypass, SharpenNode, SobelOperatorNode, TransitionNode, blur
(gaussian/bilateral/box/radial/hash/depthAware), Denoise/RecurrentDenoise,
FSR1Node, OITPassNode, SSSNode, Stereo/Anaglyph/ParallaxBarrier;
lighting/ ClusteredLightsNode, DynamicLightsNode, LightProbeGridNode + data
node per tipe lampu; math/ curlNoise, voronoiNoise, Bayer dither;
utils/ SoftParticles, curl/RNoise, RaymarchingBox, SpecularHelpers;
shadows/ TileShadowNode(+Helper). Semua ini jalur WebGPU/TSL — di mesin
CPU software-render kita belum praktis, tapi inilah arah resmi three.js:
efek baru lahir di TSL, versi WebGL-nya menyusut.

## Paling berguna buat film/karakter kita

1. **Sky dev berawan + Water/Reflector** — langit senja berawan bergerak,
   danau/sawah reflektif, cermin horor. Semua render scene ekstra; di CPU
   kita pakai resolusi target kecil dan hanya shot yang perlu. Ingat
   `turbidity` deprecated, atur `time` Sky/Water dari clock film (deterministik).
2. **Rantai horor murah:** RenderPass → UnrealBloomPass → FilmPass (grain) →
   GlitchPass (hanya shot jumpscare, goWild sesaat — trigger acaknya jangan
   diandalkan) → OutputPass → ShaderPass(FXAAShader) bila perlu AA.
   BokehPass untuk close-up wajah dengan latar blur, hati-hati override depth.
3. **ShaderPass + shader object** adalah cara resmi efek custom (vignette,
   grade, RGBShift, Sepia, BleachBypass untuk flashback) tanpa menulis Pass.
4. **Jalur karakter eksternal:** FBXLoader (Mixamo) / GLTFLoader +
   DRACOLoader (decoder kini default relatif modul, setDecoderConfig
   deprecated) + KTX2Loader untuk tekstur; SkeletonUtils.clone/retargetClip
   (lokal) untuk duplikasi & pindah animasi; GLTFExporter untuk menyimpan
   karakter hasil rakitan kita. RGBELoader jangan dipakai lagi → HDRLoader.
5. **Staging & prop (katalog lokal, dev belum terverifikasi untuk 4 folder):**
   TransformControls (viewport + batas min/max baru) untuk editor set,
   RoundedBoxGeometry + DecalGeometry untuk prop chibi, Line2/LineMaterial
   untuk outline/kabel, Simplify/Tessellate/EdgeSplit untuk LOD & displacement,
   Flow (CurveModifier) untuk tekuk mesh mengikuti kurva.
6. **Peringatan upgrade:** SSAO/GTAO/SAO/SSR/TAA WebGL dan 17 shader pendukung
   sudah hilang di dev; Water2/Refractor/ReflectorForSSRPass hilang, Impostor
   dan PrefixSum baru. Kalau suatu saat pindah WebGPU, padanannya ada di
   tsl/display — tapi untuk render film CPU kita, tetap di WebGL 0.187.0
   adalah pilihan waras saat ini.

## Celah yang harus ditutup batch susulan

- Tree + blob dev untuk utils, geometries, lines, modifiers (429 di batch ini):
  SceneUtils, WorkerPool, RoundedBoxGeometry, ParametricGeometry, Line2,
  LineMaterial, SimplifyModifier, TessellateModifier, CurveModifier (Flow).
- Blob yang kena 429: PointerLockControls, DebugEnvironment.
- Blob yang belum dibuka karena kuota: FBXLoader, KTX2Loader, SMAAPass,
  Lensflare, GLTFExporter, XRControllerModelFactory, isi subfolder tsl,
  dan kode RGBELoader (ekstraksi header-saja).
- Ekor TransformControls di balik gutter 1000 tidak terbaca lewat metode ini.
