# Kelompok A — Baca 100% src Three.js lokal (root, core, scenes, cameras, lights, materials)

Sumber: `~/workspace/motion_video/practice/exporter/node_modules/three/src/` — three versi **0.187.0** (REVISION '187'), hanya dibaca, tidak diinstal/dijalankan.
Format per file: path relatif dari `src/` — baris `wc -l` — fungsi — API penting — jebakan/pelajaran animasi/film.

## Root (8 file)

### `Three.js` — 10 baris
- Fungsi: entry WebGL; re-export `Three.Core.js` + `WebGLRenderer`, `WebGLCubeRenderTarget`, `ShaderLib/UniformsLib/UniformsUtils/ShaderChunk`, `PMREMGenerator`, `WebGLUtils`.
- Pelajaran: import `three` = jalur WebGL klasik; material node/TSL TIDAK ikut di sini — jangan campur asumsi WebGPU ke film WebGL.

### `Three.Core.js` — 188 baris
- Fungsi: barrel export bersama WebGL+WebGPU: scenes, objects, textures, geometries, materials (klasik), loaders, lights (tanpa IES/Projector), cameras, audio, animation, core, math, helpers, extras, utils, constants, Legacy.
- API/jebakan: di ekor — dispatch `__THREE_DEVTOOLS__`, dan peringatan "Multiple instances of Three.js being imported" bila `window.__THREE__` sudah ada. Untuk ekspor film: dua salinan three dalam satu halaman = `instanceof`/material bisa diam-diam beda kelas; pastikan satu bundle.

### `Three.Legacy.js` — 0 baris
- Fungsi: file kosong (placeholder re-export di Core). Pelajaran: tidak ada API legacy tersisa di r187 — kode lama yang mengandalkan alias lama harus dimigrasi, bukan ditambal.

### `Three.TSL.js` — 3 baris
- Fungsi: import Core (efek samping) lalu `export * from './nodes/TSL.js'`. Pelajaran: TSL bisa dipakai terpisah dari renderer WebGPU penuh.

### `Three.WebGPU.js` — 43 baris
- Fungsi: entry WebGPU penuh: Core + NodeMaterials + `WebGPURenderer` (default export), backend WebGPU/WebGL-fallback, `Renderer/Backend/Lighting/RenderPipeline/PostProcessing`, storage texture/buffer, `IESSpotLight/ProjectorLight`, node loaders, `ClippingGroup`, semua `nodes/Nodes.js`, namespace `TSL`.
- Pelajaran: fitur film baru (IES, projector, post-processing node) hanya ada di jalur ini; fallback WebGL ada tapi bukan WebGLRenderer klasik.

### `Three.WebGPU.Nodes.js` — 33 baris
- Fungsi: varian ramping WebGPU (renderer `.Nodes`), tanpa `Renderer/Backend/RenderPipeline` versi penuh, `CubeRenderTarget`, `Storage3D/ArrayTexture`, `CanvasTarget`, builder GLSL/WGSL. Pelajaran: pilih entry sesuai kebutuhan bundle; jangan mengira semua ekspor WebGPU ada di varian Nodes.

### `constants.js` — 1774 baris
- Fungsi: semua konstanta enum: `REVISION='187'`, MOUSE/TOUCH, cull face, shadow map, side, blending+equation+factor, depth func, env combine, tone mapping, bind mode, mapping/wrapping/filter (alias legacy `*MipMap*` dipertahankan), tipe/format tekstur termasuk kompresi (S3TC/PVRTC/ETC/ASTC/BPTC/RGTC), loop/interpolasi animasi, draw mode, depth packing, normal map type, color space string (`srgb`, `srgb-linear`, transfer, normal packing `rg/ga`), stencil op/func, compare func, buffer usage (Static/Dynamic/Stream × Draw/Read/Copy), GLSL1/GLSL3, coordinate system WebGL/WebGPU, `TimestampQuery`, `InterpolationSamplingType/Mode`, `Compatibility.TEXTURE_COMPARE`, `RenderObjectRefreshType`.
- API penting film: `ACESFilmicToneMapping`, `AgXToneMapping`, `NeutralToneMapping` (Khronos), `LoopOnce/Repeat/PingPong`, `InterpolateBezier` (baru, butuh tangent data di track), `AdditiveAnimationBlendMode`, `DynamicDrawUsage/StreamDrawUsage`.
- Jebakan: **`PCFSoftShadowMap` deprecated sejak r186 — pakai `PCFShadowMap`**; VSM: semua receiver juga cast shadow; `MaterialBlending=6` dan reversed-depth mengubah arti depth func (lihat utils).

### `utils.js` — 493 baris
- Fungsi: util internal: `arrayMin/arrayMax/arrayNeedsUint32` (>=65535 → Uint32, demi PRIMITIVE_RESTART), `getTypedArray/isTypedArray`, `createElementNS/createCanvasElement`, logging `log/warn/error/warnOnce` + `setConsoleFunction/getConsoleFunction` (prefix `THREE.`, pengayaan pesan TSL dengan stack trace), `yieldToMain` (scheduler.yield → rAF), `probeAsync` (polling WebGL sync), `toNormalizedProjectionMatrix` (NDC [-1,1]→[0,1]), `toReversedProjectionMatrix` + `ReversedDepthFuncs` (reversed-Z).
- Pelajaran film: `setConsoleFunction` berguna menangkap warning three ke log render headless; `warnOnce` berarti warning yang sama tidak muncul dua kali — jangan mengira "tidak ada warning lagi = sudah beres"; index >=65535 otomatis Uint32, geometry besar aman tapi lebih berat.


## core/ (18 file)

### `core/BufferAttribute.js` — 1093 baris
- Fungsi: penyimpan data per-vertex (position/normal/color/uv/custom) + subclass typed: `Int8/Uint8/Uint8Clamped/Int16/Uint16/Int32/Uint32/Float16/Float32BufferAttribute` (terima Array biasa).
- API: `needsUpdate` (setter menaikkan `version`), `setUsage`, `addUpdateRange/clearUpdateRanges` (upload parsial), `copy/copyAt/copyArray`, `applyMatrix3/4`, `applyNormalMatrix`, `transformDirection`, `get/setComponent/X/Y/Z/W/XY/XYZ/XYZW` (menghormati `normalized` via skala cache), `onUpload`, `clone/toJSON/dispose` (dispose hanya WebGPU), `gpuType` (Float/Int, hanya integer array).
- Jebakan: array biasa ditolak TypeError (pakai subclass Float32); `usage` tak bisa diganti setelah pemakaian pertama — buat attribute baru; ubah array tanpa `needsUpdate=true` = GPU tetap data lama (bug animasi vertex klasik); `Float16` disimpan Uint16 + konversi manual, presisi rendah untuk posisi jauh.

### `core/BufferGeometry.js` — 1472 baris
- Fungsi: geometri mesh/line/points: `index`, `attributes`, `morphAttributes`+`morphTargetsRelative`, `groups`, `boundingBox/Sphere`, `drawRange`, `userData`, `indirect/indirectOffset` (WebGPU indirect draw).
- API: `setIndex` (auto Uint16/32), `set/get/delete/hasAttribute`, `addGroup/clearGroups`, `setDrawRange`, `applyMatrix4/Quaternion`, `rotateX/Y/Z/translate/scale/lookAt/center` (bake ke vertex, sekali pakai), `setFromPoints`, `computeBoundingBox/Sphere` (termasuk morph), `computeTangents` (wajib indexed+position+normal+uv; disarankan MikkTSpace), `computeVertexNormals`, `normalizeNormals`, `toNonIndexed`, `toJSON` (parameters dibuang bila `_transformed`), `clone/copy/dispose`.
- Jebakan film: morph attribute tak bisa diubah setelah render pertama (dispose + geometri baru); bounding sphere tak otomatis recompute saat vertex dianimasikan CPU → objek hilang kena frustum culling (set `frustumCulled=false` atau recompute); groups: tiap vertex/index tepat satu group; `setFromPoints` kelebihan titik hanya warn dan terpotong; NaN di position → error bounding.

### `core/Clock.js` — 135 baris
- Fungsi: jam lama `start/stop/getDelta/getElapsedTime`, autoStart.
- Jebakan: **deprecated sejak r183, constructor selalu warn — pakai `Timer`**; `getDelta` dan `getElapsedTime` saling menggeser state (panggil dua-duanya = delta kacau).

### `core/EventDispatcher.js` — 131 baris
- Fungsi: `add/has/removeEventListener`, `dispatchEvent` (salin array listener, set `event.target` lalu null).
- Pelajaran: fondasi event `dispose/added/removed`; listener duplikat ditolak; menghapus listener saat dispatch aman.

### `core/GLBufferAttribute.js` — 171 baris
- Fungsi: attribute dengan VBO WebGL mentah dari luar (GPGPU), renderer tidak membuat VBO; `setBuffer/setType/setItemSize/setCount`, `needsUpdate`→version.
- Jebakan: hanya WebGLRenderer; bounding box/sphere wajib manual (compute* error + Infinity).

### `core/InstancedBufferAttribute.js` — 68 baris
- Fungsi: BufferAttribute per-instance + `meshPerAttribute` (1 nilai untuk N instance). Pelajaran: untuk kerumunan/pohon/hujan instanced; copy/toJSON ikut membawa meshPerAttribute.

### `core/InstancedBufferGeometry.js` — 60 baris
- Fungsi: BufferGeometry instanced, `instanceCount=Infinity` default. Jebakan: Infinity berarti renderer menebak dari attribute instanced terkecil — set eksplisit untuk kontrol jumlah tampil per shot.

### `core/InstancedInterleavedBuffer.js` — 74 baris
- Fungsi: InterleavedBuffer versi instanced + `meshPerAttribute`, clone/toJSON mempertahankannya.

### `core/InterleavedBuffer.js` — 305 baris
- Fungsi: banyak attribute dipak satu array (stride), `usage`, `updateRanges`, `version/needsUpdate`, `onUpload`, `copy/copyAt/set/clone/toJSON` dengan berbagi ArrayBuffer via kunci uuid+byteOffset+byteLength (penting untuk view glTF).
- Jebakan: usage tak bisa diganti setelah dipakai; clone hanya berbagi bila range view sama persis.

### `core/InterleavedBufferAttribute.js` — 583 baris
- Fungsi: view offset ke InterleavedBuffer; API get/set/applyMatrix4/normal/transformDirection setara BufferAttribute; `count/array` getter dari data; `needsUpdate` diteruskan ke buffer induk.
- Jebakan: `clone()/toJSON()` tanpa argumen data = de-interleave + log; untuk mempertahankan interleaving harus lewat jalur clone geometri.

### `core/Layers.js` — 121 baris
- Fungsi: bitmask 32 layer (0-31), default layer 0; `set/enable/enableAll/toggle/disable/disableAll/test/isEnabled`.
- Pelajaran film: pisahkan layer untuk kamera utama vs helper/debug vs raycast; objek hanya tampil bila berbagi layer dengan kamera — penyebab klasik "objek hilang" dan juga alat menyembunyikan rig dari render akhir tanpa visible=false.

### `core/Object3D.js` — 1719 baris
- Fungsi: basis scene graph: position/rotation(Euler)↔quaternion tersinkron via onChange, scale, `up`, matrix/matrixWorld, `matrixAutoUpdate/matrixWorldAutoUpdate/matrixWorldNeedsUpdate`, layers, visible, cast/receiveShadow (default false), frustumCulled, renderOrder, animations, customDepth/DistanceMaterial (WebGL), `static` (WebGPU: bypass cek state), `pivot` (titik putar/skala bukan origin), userData; callback onBefore/AfterRender + onBefore/AfterShadow; event added/removed/childadded/childremoved.
- API: `applyMatrix4/Quaternion`, `setRotationFrom*`, `rotateOnAxis/WorldAxis/X/Y/Z`, `translateOnAxis/X/Y/Z`, `localToWorld/worldToLocal`, `lookAt` (kamera/light terbalik arah vs objek biasa; tak dukung parent skala non-uniform), `add/remove/removeFromParent/clear/attach` (attach pertahankan transform dunia), `getObjectById/Name/Property`, `getObjectsByProperty`, `getWorldPosition/Quaternion/Scale/Direction` (memaksa updateWorldMatrix), `raycast` abstrak, `intersectsFrustum` default true, `traverse/traverseVisible/traverseAncestors`, `updateMatrix/updateMatrixWorld/updateWorldMatrix`, `toJSON` (termasuk Instanced/Batched/Skinned/Scene khusus), `clone/copy` (userData via JSON — fungsi hilang), `dispose`; statik `DEFAULT_UP/DEFAULT_MATRIX_AUTO_UPDATE/DEFAULT_MATRIX_WORLD_AUTO_UPDATE`.
- Jebakan film: `pivot` baru — engsel pintu/lengan bisa tanpa Group pembungkus, dan ikut toJSON/copy; renderOrder Group mengikat keturunan jadi satu blok sortir (opaque/transparent tetap terpisah); `rotateOnWorldAxis` mengasumsikan parent tak berotasi; mengubah scene graph di dalam traverse tidak dianjurkan; `static=true` di WebGPU membekukan asumsi geometry/material — jangan untuk aktor bergerak.

### `core/Raycaster.js` — 268 baris
- Fungsi: ray picking: `ray/near/far/camera/layers/params` (threshold Line/Points default 1), `set`, `setFromCamera` (perspektif vs ortografik beda konstruksi), `setFromXRController`, `intersectObject(s)` terurut jarak, delegasi ke `object.raycast`, hasil bisa menghentikan propagasi anak bila raycast return false.
- Jebakan: face belakang tak terdeteksi kecuali material DoubleSide; garis tepi bersama dua face bisa dobel hit; direction harus ternormalisasi agar distance akurat; berguna untuk cek garis pandang kamera/occlusion saat blocking shot.

### `core/RenderTarget.js` — 501 baris
- Fungsi: buffer render offscreen/MRT: `textures[]` (count attachment, 0 = depth-only WebGPU), viewport/scissor(+test), depth/stencilBuffer, `samples` MSAA, `depthTexture` (setter mengelola back-reference), opsi resolve/store multisampled (color/depth/stencil), `multiview`, `useArrayDepthTexture`; default minFilter Linear, generateMipmaps false, flipY false.
- API: `texture` getter/setter attachment 0, `setSize` (dispose internal bila berubah), `clone/copy` struktural tanpa berbagi resource, `dispose`.
- Jebakan film: `storeMultisampled*=false` hemat bandwidth tapi wajib true bila render tanpa clear / ada transmissive / depth MSAA disampling di WebGPU; setSize memicu dispose — jangan resize tiap frame; colorSpace default NoColorSpace, atur eksplisit untuk post chain agar tak dobel gamma.

### `core/RenderTarget3D.js` — 52 baris
- Fungsi: RenderTarget dengan attachment `Data3DTexture` (volume). Pelajaran: untuk volumetrik/kabut 3D; opsi tekstur diterapkan ulang setelah penggantian attachment.

### `core/Timer.js` — 184 baris
- Fungsi: pengganti Clock: `update(timestamp?)` sekali per step, lalu `getDelta/getElapsed` stabil berkali-kali; `connect(document)` Page Visibility anti delta raksasa saat tab sembunyi; `setTimescale/getTimescale`, `reset`, `dispose/disconnect`.
- Pelajaran film: timescale = slow-mo global yang rapi; untuk render frame-by-frame deterministik tetap lebih aman pakai waktu frame eksplisit (t = frame/fps), Timer untuk preview realtime.

### `core/Uniform.js` — 46 baris
- Fungsi: wadah `{value}` untuk ShaderMaterial, `clone` mengklon value bila punya clone. Jebakan: hanya WebGLRenderer.

### `core/UniformsGroup.js` — 184 baris
- Fungsi: grup uniform jadi satu UBO: `add/remove/setName/setUsage/dispose/copy/clone`, usage default Static. Jebakan: hanya ShaderMaterial/WebGL; uniform animasi per-frame butuh usage Dynamic, dan copy mengklon tiap uniform (array uniform didukung).

## scenes/ (3 file)

### `scenes/Scene.js` — 165 baris
- Fungsi: Object3D + `background` (Color/Texture/cube/equirect), `environment` (envMap global material fisik, tak menimpa envMap material), `fog`, `backgroundBlurriness/Intensity/Rotation`, `environmentIntensity/Rotation`, `overrideMaterial` (material bisa menolak via `allowOverride=false`).
- Pelajaran film: background dan environment bisa diputar/diredupkan terpisah — kunci matching cahaya langit vs pantulan; overrideMaterial untuk pass depth/normal/clay render cepat, ingat material yang allowOverride=false lolos dari override; copy mengklon background/environment/fog/override.

### `scenes/Fog.js` — 98 baris
- Fungsi: kabut linear `color, near=1, far=1000`, clone/toJSON. Jebakan: warna fog harus sama dengan background agar horizon menyatu; material bisa opt-out `fog:false`; fog dihitung jarak kamera, bukan ketinggian — kabut tanah butuh shader sendiri.

### `scenes/FogExp2.js` — 86 baris
- Fungsi: kabut eksponensial kuadrat `color, density=0.00025`. Pelajaran: lebih sinematik untuk horor (dekat jernih, jauh cepat pekat); density sangat sensitif skala scene — sesuaikan dengan satuan meter adegan, animasikan density untuk kabut merayap.

## cameras/ (6 file)

### `cameras/Camera.js` — 160 baris
- Fungsi: basis abstrak: `matrixWorldInverse`, `projectionMatrix(+Inverse)`, `coordinateSystem` (default WebGL), `reversedDepth` getter; `getWorldDirection` dinegasi (kamera melihat -Z); updateMatrixWorld/WorldMatrix membuang skala dari view matrix (konform glTF).
- Jebakan: menskala kamera tidak mengubah view — jangan pakai scale kamera untuk zoom; pakai fov/zoom.

### `cameras/PerspectiveCamera.js` — 407 baris
- Fungsi: `fov=50, aspect=1, near=0.1, far=2000, zoom, focus=10, view, filmGauge=35, filmOffset`.
- API: `set/getFocalLength` (bahasa lensa mm full-frame), `getEffectiveFOV`, `getFilmWidth/Height`, `getViewBounds/getViewSize(distance)` (ukuran frame di jarak aktor — untuk blocking/framing presisi), `setViewOffset/clearViewOffset` (sub-frustum: tiling render resolusi tinggi, shift lens), `updateProjectionMatrix` wajib setelah ubah properti.
- Jebakan film: near=0 tidak valid; rasio far/near raksasa = z-fighting (dinding berkedip) — rapatkan near/far per shot; ubah fov tanpa updateProjectionMatrix = tak berubah; filmOffset = lens shift untuk arsitektur/vertikal tanpa distorsi.

### `cameras/OrthographicCamera.js` — 245 baris
- Fungsi: frustum left/right/top/bottom/near/far/zoom/view, setViewOffset, updateProjectionMatrix. near=0 valid di sini.
- Pelajaran: UI/overlay, bayangan peta, gaya chibi datar, render sprite sheet; zoom ortho mengubah ukuran, bukan perspektif.

### `cameras/ArrayCamera.js` — 66 baris
- Fungsi: PerspectiveCamera berisi sub-kamera `cameras[]` masing-masing wajib `viewport`; `perCameraFrustumCulled`, `isMultiViewCamera`. Pelajaran: split-screen/VR/multiview dalam satu render; frustum cull per kamera hanya untung bila frustum nyaris tak tumpang tindih.

### `cameras/CubeCamera.js` — 259 baris
- Fungsi: Object3D berisi 6 PerspectiveCamera fov=-90 (negatif bukan error) berbagi layers induk; `update(renderer, scene)` render 6 wajah ke cube render target, menangani beda orientasi WebGL vs WebGPU, matikan XR sementara, mipmap digenerate di wajah terakhir, set `needsPMREMUpdate`, clearDepth khusus reversed-depth+autoClear false.
- Jebakan film: 6× render scene per update — mahal di CPU render; sembunyikan objek pemilik refleksi saat update, update hanya saat lingkungan berubah/shot statis; `activeMipmapLevel` untuk capture bertingkat.

### `cameras/StereoCamera.js` — 149 baris
- Fungsi: bukan Object3D; `cameraL/cameraR` (layer 1 dan 2, matrixAutoUpdate false), `eyeSep=0.064`, `aspect`; `update(camera)` off-axis projection berbasis focus/fov/near/far/zoom dengan cache.
- Jebakan: objek harus di layer 1+2 agar terlihat kedua mata; focus kamera induk menentukan bidang konvergensi.

## lights/ (14 file, termasuk webgpu/)

### `lights/Light.js` — 86 baris
- Fungsi: basis `color/intensity=1`, `Light.registerNode()` mendaftarkan kelas node WebGPU per tipe lampu. Pelajaran: lampu adalah Object3D — bisa di-parent ke aktor/kamera (senter POV).

### `lights/AmbientLight.js` — 42 baris
- Fungsi: cahaya global rata, tanpa arah/shadow. Jebakan: membunuh kontras/horor; pakai intensitas sangat rendah atau ganti Hemisphere/environment.

### `lights/HemisphereLight.js` — 76 baris
- Fungsi: gradien langit `skyColor` ke tanah `groundColor`, posisi default (0,1,0), tanpa shadow. Pelajaran: fill outdoor murah yang tetap memberi arah atas-bawah; warna tanah = bounce palsu.

### `lights/LightProbe.js` — 77 baris
- Fungsi: cahaya difus dari SphericalHarmonics3 (setara irradiance envMap), biasanya dari LightProbeGenerator/WebXR. Pelajaran: ambient berarah tanpa tekstur; tidak memancarkan, hanya aproksimasi.

### `lights/DirectionalLight.js` — 113 baris
- Fungsi: sinar paralel matahari/bulan; arah = position→target, rotasi tidak berpengaruh; `shadow`, `dispose` ikut shadow.
- Jebakan klasik: target harus ditambah ke scene bila digeser, atau arah tetap ke origin; copy mengklon target+shadow.

### `lights/DirectionalLightShadow.js` — 31 baris
- Fungsi: LightShadow kamera ortho default -5..5, near 0.5 far 500. Jebakan: kotak 10×10 default — bayangan desa hilang/terpotong bila frustum tak diperbesar, tapi memperbesar menurunkan resolusi texel; rapatkan per shot dan ikuti aktor.

### `lights/PointLight.js` — 131 baris
- Fungsi: bohlam segala arah; `distance=0` tak terbatas, `decay=2` inverse-square fisik, `power` lumen = intensity×4π.
- Jebakan: satuan candela fisik — intensity 1 sangat redup di skala meter, perlu puluhan-ratusan; shadow point = 6 wajah kubus, mahal.

### `lights/PointLightShadow.js` — 31 baris
- Fungsi: kamera perspektif 90° near 0.5 far 500 untuk shadow kubus point light.

### `lights/SpotLight.js` — 194 baris
- Fungsi: kerucut `angle=π/3` (maks π/2), `penumbra`, `distance/decay`, `target`, `power` lumen = intensity×π, `map` tekstur cookie/gobo.
- Jebakan penting: **`map` mati bila `castShadow=false`**; target wajib masuk scene; penumbra 0 = tepi keras.

### `lights/SpotLightShadow.js` — 98 baris
- Fungsi: kamera perspektif 50°; `focus` (% fov spot untuk kamera shadow), `aspect`; updateMatrices menyinkronkan fov/aspect/far dari lampu (far = distance atau camera.far).

### `lights/RectAreaLight.js` — 115 baris
- Fungsi: cahaya bidang persegi `width/height=10`, power = intensity×w×h×π (nits).
- Jebakan: tanpa shadow, hanya material PBR, wajib init `RectAreaLightUniformsLib` (WebGL) / `RectAreaLightTexturesLib`+setLTC (WebGPU) — lupa init = lampu tak bekerja; ideal jendela/strip neon.

### `lights/LightShadow.js` — 380 baris
- Fungsi: konfigurasi shadow: `camera`, `intensity` bayangan 0-1, `bias`, `biasNode` (WebGPU, menimpa bias), `normalBias`, `radius` blur (>1; tak efek di BasicShadowMap), `blurSamples` VSM=8, `mapSize` 512² pangkat dua, `mapType`, `map/mapPass`, `autoUpdate/needsUpdate`, viewport atlas internal; updateMatrices menempatkan kamera shadow di posisi lampu lookAt target; matriks shadow beda untuk WebGPU/reversed-depth (Z identitas).
- Pelajaran film: `shadow.intensity<1` = bayangan tak hitam pekat (fill sinematik); acne diatasi normalBias dulu sebelum bias besar (bias besar = peter-panning, bayangan lepas kaki); `autoUpdate=false`+`needsUpdate` untuk set statis menghemat render CPU besar; mapSize naikkan hanya untuk lampu kunci.

### `lights/webgpu/IESSpotLight.js` — 47 baris
- Fungsi: SpotLight + `iesMap` LUT atenuasi sudut dari profil IES lampu nyata; hanya WebGPURenderer.

### `lights/webgpu/ProjectorLight.js` — 46 baris
- Fungsi: SpotLight proyektor + `aspect` (null = ikut tekstur); hanya WebGPURenderer. Pelajaran: proyeksi gambar/gobo berwarna sesungguhnya di jalur WebGPU, beda dari SpotLight.map WebGL yang terikat castShadow.

## materials/ klasik (19 file)

Catatan pola umum yang berulang di hampir semua file material klasik: konstruktor hanya mendeklarasikan properti + `setValues(parameters)`; `copy()` menyalin properti itu (tekstur dibagi referensi, bukan diklon). Aturan colorSpace berulang: map/emissiveMap/specularMap/sheenColorMap = sRGB; lightMap/envMap/matcap HDR = LinearSRGB; ao/alpha/bump/normal/displacement/roughness/metalness/gradient dan map data lain = NoColorSpace. alphaMap memakai kanal hijau. bumpMap diabaikan bila normalMap ada. displacement butuh pasangan normalMap (normal tak dihitung ulang) dan segmen geometri cukup. emissiveMap tak terlihat bila emissive hitam. `wireframeLinewidth/linewidth/linecap/linejoin` diabaikan WebGL/WebGPU (selalu 1px; hanya SVGRenderer).

### `materials/Material.js` — 1254 baris
- Fungsi: basis semua material: blending (+src/dst/equation/alpha terpisah/blendColor/blendAlpha, custom hanya efek bila `CustomBlending`), side, vertexColors (RGB/RGBA), opacity+transparent, `alphaHash` (transparansi hash tanpa sortir, grain — TAA membantu), depthFunc/Test/Write (depthTest off ⇒ depthWrite ikut off), stencil lengkap, clippingPlanes/clipIntersection/clipShadows (butuh localClippingEnabled), shadowSide (null = lawan side), colorWrite (occluder tak terlihat), precision, polygonOffset(+factor/units, anti z-fight decal), dithering (anti banding gradasi gelap), alphaToCoverage (butuh MSAA), premultipliedAlpha, forceSinglePass (transparent DoubleSide default 2 pass), allowOverride, visible, toneMapped, userData, version; `alphaTest` setter menaikkan version hanya saat menyeberang 0.
- API: `onBeforeRender/onBeforeCompile/customProgramCacheKey` (hanya WebGL; saran resmi: kustomisasi modern lewat Node/TSL WebGPU), `setValues` (warn parameter tak dikenal/undefined; Color di-set, Vector2/3/Euler di-copy), `toJSON/fromJSON` raksasa mencakup semua properti turunan, `clone/copy` (clippingPlanes diklon, userData JSON), `dispose`, `needsUpdate` setter → version++ (recompile).
- Jebakan film: opacity tanpa transparent=true tetap opaque; ganti map dari null ke tekstur / alphaTest 0→>0 / vertexColors butuh needsUpdate (program berubah), ganti nilai uniform tidak; toneMapped=false diabaikan saat render ke render target/post/WebGPU; DoubleSide transparent = dobel draw call kecuali forceSinglePass.

### `materials/Materials.js` — 39 baris
- Fungsi: barrel 18 material klasik. Pelajaran: daftar ini = yang tersedia di entry WebGL; material node tidak di sini.

### `materials/LineBasicMaterial.js` — 126 baris
- Fungsi: garis `color/map/linewidth/linecap/linejoin/fog`. Jebakan: linewidth diabaikan — garis tebal untuk film harus geometri/Line2, bukan ini.

### `materials/LineDashedMaterial.js` — 86 baris
- Fungsi: garis putus `scale/dashSize=3/gapSize=1`. Jebakan: butuh `computeLineDistances()` di Line agar dash muncul; dash dalam satuan dunia.

### `materials/MeshBasicMaterial.js` — 274 baris
- Fungsi: tak terpengaruh lampu: color/map/lightMap/aoMap/specularMap/alphaMap/envMap(+rotation/combine/reflectivity/refractionRatio)/wireframe/fog.
- Pelajaran: langit, layar, teks, siluet, mata menyala; aoMap/lightMap butuh UV2; reflectivity hanya berarti pada MixOperation.

### `materials/MeshDepthMaterial.js` — 158 baris
- Fungsi: kedalaman kamera (putih dekat, hitam jauh), `depthPacking` (Basic/RGBA/RGB/RG), map/alpha/displacement/wireframe. Pelajaran: customDepthMaterial agar daun alphaTest/displacement membuang bayangan benar; pass DOF/fog manual.

### `materials/MeshDistanceMaterial.js` — 129 baris
- Fungsi: jarak untuk shadow PointLight; map/alpha/displacement. Pelajaran: pasangan customDistanceMaterial; tanpa ini bagian transparan tetap membuang bayangan penuh.

### `materials/MeshLambertMaterial.js` — 441 baris
- Fungsi: difus per-fragment murah tanpa specular: set map lengkap + emissive + envMap(combine/reflectivity/envMapIntensity/refractionRatio) + flatShading.
- Pelajaran: set/prop jauh & chibi terang hemat CPU; permukaan mengkilap tak bisa.

### `materials/MeshMatcapMaterial.js` — 269 baris
- Fungsi: shading dari tekstur matcap, tak merespons lampu, defines MATCAP; color/matcap/map/bump/normal/displacement/alpha/flatShading/fog.
- Jebakan: bisa cast shadow tapi tidak receive/self-shadow — aktor matcap di adegan berbayang terlihat melayang; bagus untuk prop gaya clay cepat.

### `materials/MeshNormalMaterial.js` — 183 baris
- Fungsi: normal→RGB, bump/normal/displacement/wireframe/flatShading. Pelajaran: debug normal/retopologi dan pass normal untuk post; bukan material akhir.

### `materials/MeshPhongMaterial.js` — 460 baris
- Fungsi: Blinn-Phong `specular=0x111111/shininess=30` + set lengkap Lambert. Pelajaran: kilau plastik/basah murah; specular default nyaris hitam — harus dinaikkan agar terlihat.

### `materials/MeshPhysicalMaterial.js` — 685 baris
- Fungsi: Standard + anisotropy(+rotation/map), clearcoat(+map/roughness/map/normalMap/scale), diffuseRoughness(+map, model EON), ior/reflectivity terhubung rumus, iridescence(+map/IOR/thickness min-max/map), sheen(+color/map/roughness/map), transmission(+map), thickness(+map), attenuationDistance/Color, specularIntensity/Color(+map), dispersion, retroreflectivity.
- API/jebakan: setter anisotropy/clearcoat/diffuseRoughness/iridescence/dispersion/retroreflectivity/sheen/transmission menaikkan version hanya saat menyeberang 0 (recompile mahal — jangan animasikan melewati 0 per frame); transmission>0 ⇒ opacity harus 1; reflectivity tak efek saat metalness 1; `iridescenceThicknessRange` deprecated r187 → Minimum/Maximum; tiap fitur menambah biaya per piksel, semua default mati.

### `materials/MeshStandardMaterial.js` — 466 baris
- Fungsi: PBR metal-roughness: roughness=1/metalness=0, map/light/ao/emissive/bump/normal/displacement/roughnessMap (kanal G)/metalnessMap (kanal B)/alpha/envMap(+rotation/intensity)/flatShading/fog, defines STANDARD.
- Jebakan: nilai roughness/metalness dikalikan map-nya; metalness di tengah umumnya salah (0 atau 1); tanpa environment map hasil kusam — selalu pasang env; aoMap hanya menggelapkan cahaya ambient/env, bukan lampu langsung.

### `materials/MeshToonMaterial.js` — 354 baris
- Fungsi: toon shading defines TOON: color/map/gradientMap/light/ao/emissive/bump/normal/displacement/alpha/wireframe/fog.
- Jebakan: gradientMap wajib NearestFilter min+mag agar tangga warna tegas; cocok gaya chibi/kartun, tapi outline tetap butuh teknik terpisah.

### `materials/PointsMaterial.js` — 146 baris
- Fungsi: titik `color/map/alphaMap/size=1/sizeAttenuation/fog`. Jebakan: size piksel bisa kena cap hardware; tekstur titik kotak bila tanpa map/alphaTest — hujan/bintang/debu butuh sprite map + depthWrite false + additive.

### `materials/RawShaderMaterial.js` — 42 baris
- Fungsi: ShaderMaterial tanpa prepend uniform/attribute bawaan; hanya WebGL. Jebakan: semua deklarasi GLSL tanggung jawab sendiri.

### `materials/ShaderMaterial.js` — 499 baris
- Fungsi: shader GLSL kustom WebGL: defines/uniforms/uniformsGroups/vertex+fragment (default chunk), linewidth/wireframe, fog/lights/clipping opt-in (default false), forceSinglePass=true, extensions clipCullDistance/multiDraw, defaultAttributeValues color/uv/uv1, index0AttributeName, uniformsNeedUpdate, glslVersion; copy mengklon uniforms; toJSON/fromJSON uniform bertipe t/c/v2/v3/v4/m3/m4 (varian array tak didukung); pragma unroll_loop.
- Jebakan film: fog/lights tidak otomatis — merge UniformsLib dan tulis chunk-nya; clone mengklon uniform sehingga mengubah uniform asli tak mengubah klon; ganti defines/struktur shader butuh needsUpdate.

### `materials/ShadowMaterial.js` — 91 baris
- Fungsi: transparan hanya menerima bayangan, color hitam, transparent+fag default true. Pelajaran: lantai tak terlihat untuk komposit latar/video; opacity mengatur pekat bayangan.

### `materials/SpriteMaterial.js` — 143 baris
- Fungsi: sprite billboard color/map/alphaMap/rotation/sizeAttenuation, transparent+fag default. Pelajaran: glow, asap, label; rotation di material bukan objek; sortir transparan antar sprite tetap rawan.

## materials/nodes/ rekursif (20 file)

Pola umum: tiap material node mewarisi `NodeMaterial`, mengambil default dari instance material klasik pasangannya via `setDefaultValues()`, jadi properti klasik (color/map/roughness/dll) tetap bekerja, ditambah properti `*Node` untuk menimpa dengan graf TSL. Pola penamaan konsisten: `xNode` menimpa total, sedangkan accessor `materialX` memodifikasi nilai bawaan. Hanya untuk WebGPURenderer (dengan fallback WebGL). `lights=true` pada material yang bereaksi cahaya.

### `materials/nodes/NodeMaterial.js` — 1400 baris
- Fungsi: induk semua material node. Properti node: `lightsNode` (pencahayaan selektif per material), `envNode`, `aoNode`, `colorNode`, `normalNode`, `opacityNode`, `backdropNode/backdropAlphaNode` (filter kaca: efek atas apa pun di belakang objek, hanya material lit), `alphaTestNode`, `maskNode/maskShadowNode`, `positionNode`, `geometryNode` (logika compute/partikel GPU), `depthNode`, `receivedShadowPositionNode/castShadowPositionNode`, `receivedShadowNode` (ubah warna/bypass bayangan diterima), `castShadowNode` (bayangan berwarna/discard per fragmen), `outputNode` (ganti hasil akhir, logika bawaan tetap jalan), `mrtNode`, `fragmentNode/vertexNode` (ganti total stage), `contextNode`; fog default true, lights default false.
- Pipeline `setup()`: vertex (setupPosition: morph→skinning→displacement→batch→instancing→positionNode; hardware clipping maks 8 plane) lalu fragment (clipping, depth hanya bila buffer ada, diffuse+AO+variants+lighting+emissive, output di-clamp >=0, MRT merge, observer). `setupDiffuseColor`: mask discard, vertex/instance/batch/morph color berlapis, opacity, alphaTest (alphaToCoverage pakai smoothstep fwidth), alphaHash, alpha dipaksa 1 bila opaque. `setupLighting`: lightsNode selektif, env/lightMap/AO/GI sebagai material lightings, backdrop, emissive ditambah. `setupOutput`: fog lalu premultipliedAlpha. `customProgramCacheKey` dari hash semua properti *Node. `setDefaultValues` menyalin properti + getter/setter prototipe material klasik. `toJSON` menyimpan inputNodes; `copy` generik via deskriptor + properti, melewati is*/_*/id/uuid/version/type/userData/clippingPlanes (dua terakhir ditangani khusus).
- Jebakan/pelajaran film: ini pengganti resmi onBeforeCompile — efek kustom (dissolve, fresnel hantu, vertex goyang) ditulis TSL sekali, jalan WebGPU+fallback; backdropNode = kaca buram/monokrom di dalam scene; castShadowNode = bayangan berwarna untuk kaca patri/hantu; mengganti graf node = program baru (cache key berubah), mengubah uniform node tidak.

### `materials/nodes/NodeMaterialInstance.js` — 193 baris
- Fungsi: banyak instance berbagi satu shader NodeMaterial, nilai per-instance dibaca via `materialReference(name,type)`; properti *Node read-only dari induk (descriptor enumerable agar renderer mendeteksi), userData diklon level-1 (tekstur dibagi), `customProgramCacheKey` = uuid+version induk, `version` mengikuti induk (needsUpdate di instance tak berefek), copy/clone mempertahankan nodeMaterial yang sama.
- Pelajaran: ratusan prop/aktor varian warna tanpa recompile shader per material — konfigurasikan node material sebelum membuat instance.

### `materials/nodes/NodeMaterials.js` — 22 baris
- Fungsi: barrel 19 ekspor node material + observer. Catatan TODO soal penyederhanaan ekspor.

### `materials/nodes/LineBasicNodeMaterial.js` — 46 baris
- Fungsi: versi node LineBasicMaterial, tanpa tambahan. Tetap garis 1px.

### `materials/nodes/LineDashedNodeMaterial.js` — 132 baris
- Fungsi: dash node + `dashOffset`, `offsetNode/dashScaleNode/dashSizeNode/gapSizeNode`; setupVariants discard fragmen di luar dash memakai attribute lineDistance. Pelajaran: animasikan offsetNode untuk garis berjalan (rute/energi).

### `materials/nodes/Line2NodeMaterial.js` — 656 baris
- Fungsi: garis tebal instanced (fat lines) TSL penuh: trim segmen di near plane (rumus beda reversed-depth), mode pixel vs `worldUnits`, endcap bulat, dash, vertex colors instanceColorStart/End, alphaToCoverage (default true, butuh MSAA), transparansi semu via viewportOpaqueMipTexture, blending dipaksa NoBlending.
- API: `dashed/worldUnits/alphaToCoverage` setter → needsUpdate; `dashOffset` + node dash; `lineColorNode` deprecated r185 → colorNode.
- Pelajaran: outline kartun, kabel, petir, coretan energi tebal yang tak bisa LineBasic; transparansi belum didukung penuh.

### `materials/nodes/MeshBasicNodeMaterial.js` — 134 baris
- Fungsi: unlit tapi lights=true internal (BasicLightingModel, outgoing = diffuse), normal geometri dinegasi sisi belakang, env BasicEnvironment, lightMap skala khusus. Pelajaran: colorNode prosedural untuk layar/langit tanpa lampu.

### `materials/nodes/MeshLambertNodeMaterial.js` — 95 baris
- Fungsi: PhongLightingModel dengan specular dimatikan + emissiveNode + env dasar.

### `materials/nodes/MeshMatcapNodeMaterial.js` — 77 baris
- Fungsi: matcap via matcapUV; tanpa tekstur matcap jatuh ke gradien abu 0.2–0.8. Pelajaran: tak akan hitam total walau lupa matcap, tapi tetap bukan pengganti.

### `materials/nodes/MeshNormalNodeMaterial.js` — 67 baris
- Fungsi: diffuse = normal view dipak RGB, dikonversi sRGB→working; opacityNode dihormati.

### `materials/nodes/MeshPhongNodeMaterial.js` — 145 baris
- Fungsi: Phong + emissiveNode/shininessNode/specularNode; shininess di-clamp min 1e-4 anti pow(0,0).

### `materials/nodes/MeshPhysicalNodeMaterial.js` — 563 baris
- Fungsi: Standard node + node untuk clearcoat(+roughness/normal), diffuseRoughness, sheen(+roughness), iridescence(+IOR/thickness), specularIntensity/Color, ior, transmission, thickness, attenuation, dispersion, retroreflectivity, anisotropy; getter useX = nilai>0 atau node terpasang menentukan fitur lighting model; setupSpecular dari ior; anisotropy dihitung vektor T/B + alphaT; dispersion hanya di dalam blok transmission; clearcoat normal via subBuild context.
- Jebakan: memasang node fitur = mengaktifkan fitur (biaya shader) walau nilai 0; dispersion tanpa transmission tak berefek.

### `materials/nodes/MeshSSSNodeMaterial.js` — 162 baris
- Fungsi: eksperimental; Physical + term translucency murah (Barre-Brisebois): thicknessColorNode (null = SSS mati), distortion 0.1, ambient 0, attenuation 0.1, power 2, scale 10.
- Pelajaran: kulit/telinga/lilin tembus cahaya belakang tanpa volume; aktif hanya bila thicknessColorNode diisi.

### `materials/nodes/MeshStandardNodeMaterial.js` — 176 baris
- Fungsi: PBR node: emissive/metalness/roughness node, env PMREM menghormati Scene.environment, specular F0 0.04 dicampur diffuse oleh metalness, diffuseContribution dikali (1-metalness), roughness lewat getRoughness.

### `materials/nodes/MeshToonNodeMaterial.js` — 79 baris
- Fungsi: ToonLightingModel + emissiveNode.

### `materials/nodes/PointsNodeMaterial.js` — 212 baris
- Fungsi: turunan SpriteNodeMaterial; dua mode: Points (WebGPU hanya 1px, size diabaikan) atau Sprite instanced (sizeNode vec2 dihormati, dikali DPR, sizeAttenuation skala setengah tinggi canvas); alphaToCoverage setter needsUpdate; uniform scale diperbarui per render.
- Jebakan: partikel besar di WebGPU wajib jalur Sprite+instancing/compute, bukan Points.

### `materials/nodes/ShadowNodeMaterial.js` — 76 baris
- Fungsi: ShadowMaskModel, lights+transparent true. Pasangan node ShadowMaterial untuk lantai bayangan.

### `materials/nodes/SpriteNodeMaterial.js` — 176 baris
- Fungsi: billboard node: positionNode (instancing/compute), rotationNode, scaleNode; setupPositionView menghitung skala dari matrix dunia, center sprite, rotasi; sizeAttenuation setter needsUpdate.
- Pelajaran: sistem partikel GPU (posisi dari compute) memakai material ini.

### `materials/nodes/VolumeNodeMaterial.js` — 81 baris
- Fungsi: volumetrik raymarching: steps=25, offsetNode (dither anti banding), scatteringNode; default transparent, BackSide, depthTest/Write false, lights true. Tanpa padanan klasik.
- Pelajaran: kabut/asap volume sungguhan di WebGPU; steps = tuas kualitas vs biaya langsung.

### `materials/nodes/manager/NodeMaterialObserver.js` — 1138 baris
- Fungsi: manajer WebGPURenderer penentu refresh render object (NONE/SHARED/FULL): memantau daftar 73 refreshUniforms material, geometri (attribute id/version, index, drawRange, dispose), tekstur (+transform UV), morph influences, instancing/batching version, lampu (spot map, ukuran shadow map), environment scene, output target resize, bundle, center sprite; cache WeakMap per material/geometri/tekstur/lights/target.
- Aturan needsRefresh: FULL bila ada node, skinned, instancing dinamis, inisialisasi pertama, atau MRT velocity; SHARED minimal sekali per render agar UBO bersama terupdate; ganti output target/dispose attribute = FULL; objek `static` atau bundle statis yang versinya sama = early-out tanpa cek equals.
- Pelajaran film: inilah alasan `Object3D.static=true` menghemat di WebGPU dan kenapa mengubah properti material klasik terdeteksi otomatis tanpa needsUpdate — tapi properti di luar daftar refreshUniforms tidak terpantau; DynamicDrawUsage pada instanceMatrix memaksa refresh penuh tiap render.

## Total kelompok A (hasil hitung nyata `wc -l`)

| Bagian | File | Baris |
|---|---:|---:|
| root | 8 | 2544 |
| core/ | 18 | 7167 |
| scenes/ | 3 | 349 |
| cameras/ | 6 | 1286 |
| lights/ (termasuk lights/webgpu/) | 14 | 1467 |
| materials/ klasik | 19 | 5845 |
| materials/nodes/ (termasuk manager/) | 20 | 5630 |
| **Total** | **88** | **24288** |

Semua 88 file .js di atas dibaca sampai ekor (file besar per bagian offset); tidak ada file kelompok ini yang dilewati.
