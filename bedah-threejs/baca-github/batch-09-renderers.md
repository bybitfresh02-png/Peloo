# Batch 9 — src/renderers (GitHub mrdoob/three.js, branch dev)

Tanggal baca: 2026-12-21. Metode: hanya `browser.open` ke halaman tree/blob GitHub.
Tidak ada clone/instal/menjalankan script repo. Pembanding lokal: three 0.187.0 di
`~/workspace/motion_video/practice/exporter/node_modules/three/src/renderers/`
(versi terkonfirmasi dari package.json lokal).

## Kejujuran cakupan / batas crawler

- Halaman blob GitHub yang terbaca menampilkan nomor baris sumber (gutter) lalu isi;
  beberapa baris sumber digabung crawler dalam satu baris tampilan (ditandai `,,`).
- **Batas keras crawler ≈ 1000 baris sumber**: WebGLState.js berhenti di tengah
  `compressedTexImage3D` pada gutter 1000. File di bawah batas terbaca penuh.
- **429 (rate-limit layanan browser)** menimpa 3 permintaan dan permintaan itu tidak
  diulang: `WebGLRenderer.js`, `WebGLRenderTarget.js`, `webgl/WebGLShadowMap.js`,
  plus kelanjutan `ShaderChunk.js` (line_start 282). Untuk file-file itu isi dev
  TIDAK terverifikasi di batch ini; yang ditulis di bawah adalah garis besar dari
  lokal 0.187.0, dilabeli jelas sebagai lokal, bukan klaim dev.
- Folder `src/renderers/` sendiri terpotong crawler (hanya 4 baris tampilan,
  menampilkan `WebGLArrayRenderTarget.js`); daftar isi folder root renderers dari
  GitHub tidak terverifikasi. Folder `shaders/` dan `webgl/` terbaca penuh.

## Daftar folder

### shaders/ (GitHub, penuh) — identik dengan lokal
`ShaderChunk/` (folder), `ShaderLib/` (folder), `DFGLUTData.js`, `ShaderChunk.js`,
`ShaderLib.js`, `UniformsLib.js`, `UniformsUtils.js`.

### webgl/ (GitHub, penuh, 30 file) — identik persis dengan lokal
WebGLAnimation, WebGLAttributes, WebGLBackground, WebGLBindingStates,
WebGLBufferRenderer, WebGLCapabilities, WebGLClipping, WebGLEnvironments,
WebGLExtensions, WebGLGeometries, WebGLIndexedBufferRenderer, WebGLInfo,
WebGLLights, WebGLMaterials, WebGLMorphtargets, WebGLObjects, WebGLOutput,
WebGLProgram, WebGLPrograms, WebGLProperties, WebGLRenderLists, WebGLRenderStates,
WebGLShader, WebGLShaderCache, WebGLShadowMap, WebGLState, WebGLTextures,
WebGLUniforms, WebGLUniformsGroups, WebGLUtils (semua `.js`).
Yang dibaca isinya di batch ini: WebGLPrograms (penuh), WebGLState (terpotong),
WebGLShadowMap (gagal 429). Sisanya hanya tercatat namanya dari halaman folder.

### renderers/ root (lokal saja, GitHub terpotong)
WebGL3DRenderTarget.js, WebGLArrayRenderTarget.js, WebGLCubeRenderTarget.js,
WebGLRenderTarget.js, WebGLRenderer.js + folder common/, shaders/, webgl/,
webgl-fallback/, webgpu/, webxr/.

## Ringkasan per file

| File | Baris GitHub (gutter) | Status | Baris lokal 0.187.0 |
|---|---|---|---|
| WebGLRenderer.js | — (429) | tidak terbaca | 3803 |
| WebGLRenderTarget.js | — (429) | tidak terbaca | 34 |
| shaders/ShaderLib.js | 366 | penuh | 366 |
| shaders/UniformsLib.js | 248 | penuh | 249 (wc -l; selisih newline akhir) |
| shaders/ShaderChunk.js | 270 | hampir penuh (ekor terpotong) | 270 |
| webgl/WebGLPrograms.js | 704 | penuh | 708 |
| webgl/WebGLShadowMap.js | — (429) | tidak terbaca | 613 |
| webgl/WebGLState.js | ≥1000 | terpotong di ±1000 | 1374 |

### shaders/ShaderLib.js — penuh, dev = lokal (366 = 366)
Katalog shader bawaan: tiap entri = `mergeUniforms([...UniformsLib...])` +
pasangan `ShaderChunk.<nama>_vert/_frag`. Entri: basic, lambert, phong, standard
(memakai meshphysical), toon, matcap, points, dashed, depth, normal, sprite,
background, backgroundCube, cube, equirect, distance, shadow; lalu
`ShaderLib.physical` dibangun di atas `standard.uniforms` + uniform fisik:
clearcoat(+map/normal/roughness), diffuseRoughness, dispersion, retroreflectivity,
iridescence(+IOR/thickness), sheen, transmission(+sampler), thickness,
attenuation, specularColor/Intensity, anisotropy. Semua penanda "baru" itu juga
ada di lokal (diffuseRoughness baris 318, retroreflectivity 322,
transmissionSamplerSize 341) → tidak ada beda isi yang terdeteksi.

### shaders/UniformsLib.js — penuh, dev ≈ lokal (248 vs 249 wc)
Blok uniform siap-rakit: common, specularmap, envmap (termasuk `dfgLUT` untuk PBR
dan `ior`), aomap, lightmap, bumpmap, normalmap, displacementmap, emissivemap,
metalnessmap, roughnessmap, gradientmap, fog, lights, points, sprite.
Blok `lights` besar: ambient, **sunLights + sunLightShadows + sunShadowMatrix +
sunShadowCascade**, directional/spot/point (+shadows, spotLightMap), hemisphere,
rectArea (+ltc_1/ltc_2), dan **light probe grid**: probesSH/Min/Max/Resolution/
Intensity. Semua ada juga di lokal (dfgLUT:37, sunLights:124, probesSH:212).
Catatan: tiap map punya pasangan `*MapTransform` (Matrix3) — UV transform per-map.

### shaders/ShaderChunk.js — 270 baris; terbaca s.d. awal objek ekspor, ekor terpotong
Registri chunk GLSL: 107 import dari `./ShaderChunk/*.glsl.js` (alphahash s.d.
worldpos_vertex; kelompok: alpha/aomap, batching, begin/beginnormal, bsdfs,
clipping, color, common, displacement, emissive, colorspace, envmap, fog,
gradient/lightmap, lights_* (lambert/toon/phong/physical + fragment begin/maps/end),
lightprobes, logdepthbuf, map, metalness/roughness, morph*, normal*, clearcoat/
iridescence, opaque, packing, premultiplied_alpha, project_vertex, dithering,
shadowmap/shadowmask, skinning, specularmap, tonemapping, transmission, uv,
worldpos) + 17 import namespace dari `./ShaderLib/*.glsl.js` (background,
backgroundCube, cube, depth, distance, equirect, linedashed, meshbasic,
meshlambert, meshmatcap, meshnormal, meshphong, meshphysical, meshtoon, points,
shadow, sprite), lalu `export const ShaderChunk = { ... }` memetakan nama →
chunk, dan `<nama>_vert/_frag` → `.vertex/.fragment` dari ShaderLib.
Ekor objek (setelah normal_*) tidak terbaca dari GitHub (429 saat line_start 282);
di lokal ekornya persis pola itu sampai sprite_frag. Lokal: folder ShaderChunk/
berisi 109 file; `default_vertex`/`default_fragment` ada sebagai file tapi tidak
diimpor ShaderChunk.js. Folder ShaderLib/ lokal 18 file (17 diimpor + vsm.glsl.js).
Jumlah baris dev = lokal (270) → tidak ada beda terdeteksi.

### webgl/WebGLPrograms.js — penuh, dev 704 vs lokal 708
Otak pemilihan program shader. `shaderIDs`: material → ShaderLib (MeshStandard &
MeshPhysical sama-sama 'physical', LineBasic → 'basic', dst).
`getParameters(material, lights, shadows, scene, object, lightProbeGrids)`:
- envMap/PMREM hanya untuk Standard/Lambert/Phong (heuristik usePMREM);
- shader kustom (tanpa shaderID) lewat WebGLShaderCache (stage vertex/fragment,
  customVertex/FragmentShaderID);
- puluhan flag HAS_* (map, clearcoat, diffuseRoughness, dispersion,
  retroreflection, iridescence, sheen, transmission, anisotropy, alphaHash,
  packedNormalMap via isPackedRGFormat untuk normal map RG/RG11_EAC/RGTC2, dll);
- channel UV per-map via getChannel → vertexUv1s/2s/3s;
- toneMapping hanya bila render target null/XR; outputColorSpace mengikuti target;
- hitungan lampu: numSunLights, numDir/Point/Spot/RectArea/Hemi, shadow map
  masing-masing, numSpotLightShadowsWithMaps, numLightProbeGrids (grid bertekstur),
  clipping planes, reversedDepthBuffer (dari state.buffers.depth.getReversed()),
  decodeVideoTexture(+Emissive) untuk VideoTexture sRGB, ekstensi
  clipCullDistance/multiDraw/parallelShaderCompile, customProgramCacheKey.
`getProgramCacheKey`: shaderID/custom IDs + defines + parameter non-boolean +
boolean dikemas sebagai bitmask dua `Layers.mask` (instancing…diffuseRoughness di
bit 25, retroreflection bit 24; fog…hasPositionAttribute di mask kedua).
`getUniforms`: clone uniforms ShaderLib atau material.uniforms apa adanya.
`acquireProgram/releaseProgram`: cache Map cacheKey→WebGLProgram dengan
usedTimes; lepas terakhir = destroy. `releaseShaderCache`, `dispose`, dan
`programs` diekspos untuk renderer.info.
Beda vs lokal: semua penanda di atas ada di lokal (isPackedRGFormat:10,
lightProbeGrids:54, reversedDepthBuffer:121, packedNormalMap:236, pointsUvs:322,
numSunLights:349, decodeVideoTexture:377, bit 24/25:554-556); selisih 4 baris
kemungkinan format/blank line (mis. import multi-baris). Tidak ada beda perilaku
yang terdeteksi dari bacaan ini.

### webgl/WebGLState.js — garis besar; dev terpotong di ±baris 1000, lokal 1374
Cache state GL agar tidak memanggil gl.* redundan. Terbaca dari dev:
- ColorBuffer/DepthBuffer/StencilBuffer dengan mask/clear/lock yang di-cache;
  DepthBuffer mendukung **reversed depth** via EXT_clip_control
  (setReversed/getReversed, setFunc memetakan ReversedDepthFuncs, setClear
  membalik 1-depth, polygonOffset membalik tanda faktor saat reversed).
- State global: enabledCapabilities, framebuffer terikat (READ/DRAW dipisah,
  bindFramebuffer mengembalikan boolean berubah/tidak), drawBuffers per
  renderTarget (MRT COLOR_ATTACHMENT0..n vs BACK), currentProgram (useProgram),
  blending lengkap (Normal/Additive/Subtractive/Multiply × premultiplied, custom
  blending equation/factor/blendColor), setMaterial (cull/flipSided, blending,
  depth func/test/mask, colorWrite, stencil, polygonOffset, alphaToCoverage),
  flipSided/cullFace/lineWidth/scissorTest.
- Tekstur: emptyTextures 1×1 untuk TEXTURE_2D/CUBE_MAP/2D_ARRAY/3D sebagai
  placeholder saat bind null; activeTexture/bindTexture/unbindTexture dengan
  cache per-slot; compressedTexImage2D/3D dibungkus try/catch → error().
  Berhenti di tengah compressedTexImage3D (batas crawler).
- Ekor yang TIDAK terbaca dari dev (dari lokal): texSubImage2D/3D,
  compressedTexSubImage*, texStorage2D/3D, texImage2D/3D, getParameter,
  pixelStorei, scissor, viewport, updateUBOMapping/uniformBlockBinding, reset(),
  objek return. Penanda dev yang terbaca (reversed depth, drawBuffers MRT,
  emptyTextures 3D/array) semuanya ada di lokal → tidak ada beda terdeteksi pada
  bagian yang terbaca.

### WebGLRenderer.js — TIDAK terbaca dari dev (429); garis besar LOKAL 0.187.0 (3803 baris)
Jangan anggap ini isi dev. Lokal: konstruktor menyiapkan canvas/context,
initGLContext merakit subsistem (programCache=WebGLPrograms, materials,
renderLists, renderStates, clipping, shadowMap=WebGLShadowMap, objects, state,
textures, dll), API publik setSize/setPixelRatio/viewport/scissor/clear/
setClearColor, toneMapping(+Exposure), outputColorSpace default sRGB, dispose,
context lost/restore (menyimpan & memulihkan state shadowMap), compile()/
compileAsync untuk pre-compile material.
Alur render lokal: `render(scene,camera)` → info.render.frame++ → projectObject
(mengisi currentRenderList: opaque/transmissive/transparent, frustum culling,
group/material array) → sort (opaque front-to-back, transparent back-to-front) →
background.addToRenderList → shadowMap.render(shadowsArray, scene, camera) →
background.render + renderScene (opaque → transmissive dengan render target
transmission bila perlu → transparent) → renderObjects → renderObject →
setProgram (getParameters → cacheKey → acquireProgram → upload uniforms/lights/
fog/material) → bindingStates setup VAO → bufferRenderer draw. Ada juga jalur
XR (camera array/viewport per mata) dan nodesHandler (TSL/WebGPU-style) opsional
yang ikut memanggil shadowMap.render.

### WebGLRenderTarget.js — TIDAK terbaca dari dev (429); LOKAL 34 baris
Lokal: kelas sangat tipis `extends RenderTarget` (dari core/RenderTarget.js),
konstruktor (width=1, height=1, options) hanya super() + flag
`isWebGLRenderTarget = true`. Seluruh logika (texture, depthTexture, samples,
setSize, dispose) warisan core. Beda dev tidak terverifikasi.

### webgl/WebGLShadowMap.js — TIDAK terbaca dari dev (429); garis besar LOKAL (613 baris)
Lokal: `WebGLShadowMap(renderer, objects, capabilities)`, enabled=false,
autoUpdate=true, needsUpdate=false, type default PCFShadowMap;
**PCFSoftShadowMap sudah dihapus** — memilihnya memunculkan warn dan jatuh ke
PCFShadowMap. render(lights, scene, camera): lewati bila autoUpdate/needsUpdate
mati; per light yang castShadow: alokasikan/resize shadow.map (WebGLRenderTarget
dengan DepthTexture native UnsignedInt; PointLight → WebGLCubeRenderTarget +
CubeDepthTexture; VSM → target RG/HalfFloat + DepthTexture Float lalu VSMPass
blur horizontal/vertikal, VSM tidak didukung PointLight), frustum culling terhadap
shadow camera, renderObject rekursif dengan material override getDepthMaterial
(directional/spot) atau getDistanceMaterial (point), menghormati layers, morph/
skinning/instancing/batching, clipping, dan shadow.side/material.shadowSide.
Ukuran map dibatasi maxTextureSize (dengan shadowFrameExtents untuk cascade/atlas).

## Alur render (sintesis dari yang terbaca + lokal berlabel)

1. WebGLRenderer.render → projectObject mengisi render list terurut.
2. WebGLShadowMap.render menggambar depth/distance map tiap light castShadow
   (lokal; dev belum terverifikasi).
3. Background, lalu opaque → transmissive → transparent.
4. Per objek: WebGLPrograms.getParameters menurunkan flag shader dari
   material+geometry+lights+scene → cacheKey (bitmask) → acquireProgram
   (WebGLProgram mengompilasi ShaderLib/ShaderChunk + UniformsLib yang di-clone)
   atau pakai cache.
5. WebGLState.setMaterial + bindTexture/bindFramebuffer/drawBuffers menerapkan
   state GL seperlunya saja (cache), lalu draw call.

## Kesimpulan beda dev vs lokal 0.187.0

- Folder shaders/ dan webgl/: daftar file identik.
- ShaderLib (366=366), UniformsLib (248≈249), ShaderChunk (270=270),
  WebGLPrograms (704 vs 708, penanda identik), WebGLState bagian terbaca
  (penanda identik): **tidak ada perbedaan isi/perilaku yang terdeteksi**;
  dev tampak sama dengan 0.187.0 untuk file-file ini.
- Belum terverifikasi karena 429/batas crawler: WebGLRenderer.js,
  WebGLRenderTarget.js, WebGLShadowMap.js, ekor ShaderChunk.js, ekor
  WebGLState.js (>±1000), daftar root renderers/. Perlu batch susulan dengan
  jeda rate-limit untuk menutup celah itu — jangan klaim dev=local untuk
  file-file tersebut.
