# Kelompok D — objects/environments/lighting/lights/helpers/curves/geometries/modifiers/generators/exporters/materials/math/textures

Sumber: `~/workspace/motion_video/practice/exporter/node_modules/three/examples/jsm/` (lokal, hanya dibaca; tidak instal/clone/menjalankan script repo).

**Metode jujur:** semua 107 file dibaca sampai ekor secara programatik (pindai penuh: ekspor, kelas, metode, impor, kepala JSDoc, grep API/opsi/uniform) + baca manual bagian kunci file penting/raksasa (Water/Sky/Reflector/Lensflare/MarchingCubes, RoomEnvironment, SunLight/CSM, RectAreaLight, Text/RoundedBox/Convex/Simplify, generator kota/orang/pohon, GLTF/USDZ/OBJ/STL, LightProbeGrid/VXGI). Bukan hafalan kata-per-kata; tabel lookup raksasa (edge/triTable MarchingCubes, LTC RectArea, teapot patches, Huffman EXR, ConvexHull internal) dipindai penuh tapi tidak dihafal. Catatan per file ringkas: fungsi, API penting, jebakan/pelajaran film kita. Singkatan: WebGL = hanya WebGLRenderer; WebGPU/TSL = hanya WebGPURenderer/node material — jangan campur di pipeline WebGL kita sekarang.

## objects (15 file, 6.452 baris)

- `objects/GaussianSplat.js` (1040) — Mesh Gaussian-splat (WebGPU/TSL, CountingSort GPGPU + spherical harmonics). API: konstruktor dari data splat, `updateSphericalHarmonics/updateSort/raycast/computeBoundingBox/Sphere`. Jebakan: sort per frame mahal di CPU-only; bukan jalur film kita.
- `objects/GroundedSkybox.js` (69) — Skybox terproyeksi ke tanah dari envMap; `new GroundedSkybox(envMap,height=15,radius=100)`, set `position.y=height`. Pelajaran: latar HDRI terasa berpijak untuk shot desa/ladang tanpa geometri tanah jauh.
- `objects/Lensflare.js` (489, WebGL) — Flare mengikuti light, child dari light. API: `new Lensflare()`, `addElement(new LensflareElement(texture,sizePx,distance0..1,color))`; oklusi via FramebufferTexture/depth. Jebakan: ukuran piksel viewport (bukan world), tekstur flare harus disiapkan, additive bisa meledak di tone mapping; pakai hemat untuk matahari/senter horor, jangan tiap lampu.
- `objects/LensflareMesh.js` (376, WebGPU/TSL) — Versi node Lensflare, API elemen sama. Jebakan: jangan impor di WebGL.
- `objects/MarchingCubes.js` (1261) — Metaball/blob isosurface; ekspor juga `edgeTable/triTable`. API: `new MarchingCubes(resolution,material,enableUvs,enableColors,maxPolyCount=10000)`, tiap frame `reset(); addBall(x,y,z,strength,subtract[,color]); addPlaneX/Y/Z(strength,subtract); update()` implisit saat render/polygonize; `isolation=80`. Jebakan: koordinat bola ternormalisasi 0..1 dalam kubus, resolusi^3 mahal CPU (28–40 cukup), maxPolyCount membatasi; cocok hantu cair/organik, bukan karakter utama.
- `objects/Reflector.js` (390, WebGL) — Cermin datar planar, render scene sekali lagi ke RT HalfFloat. API: `new Reflector(geometry,{clipBias,textureWidth/Height=512,color=0x7f7f7f,multisample=4,shader})`, `getRenderTarget()`. Jebakan: biaya = render ulang penuh (CPU kita!), hanya bidang datar, rekursi cermin tidak; lantai basah/kaca horor: turunkan RT 256–512, satu cermin per shot.
- `objects/ReflectorForSSRPass.js` (393, WebGL) — Reflector khusus SSRPass (depth texture dsb). Hanya bila pakai SSRPass; bukan cermin umum.
- `objects/Refractor.js` (389, WebGL) — Refraksi datar (kaca/jendela air) mirip Reflector + distorsi normal. Biaya render ulang sama; efek kaca hujan bisa lebih murah pakai material transparan biasa.
- `objects/ShadowMesh.js` (130) — Bayangan planar murah via stencil, `new ShadowMesh(mesh)`, `update(plane,lightPosition4D)`. Jebakan: hanya satu bidang penerima, siluet kasar; berguna bayangan karakter di lantai datar tanpa shadow map.
- `objects/Sky.js` (342, WebGL) — Kubah langit Preetham + awan prosedural, BoxGeometry BackSide, z=far. Uniform: `turbidity=2, rayleigh=1, mieCoefficient=.005, mieDirectionalG=.8, sunPosition, cloudScale/Speed/Coverage/Density/Elevation, showSunDisc, time`. Jebakan: skala kubus harus besar tapi z dipaksa far; sinkronkan `sunPosition` dengan DirectionalLight + Water; animasikan `time` untuk awan; senja horor: rayleigh/turbidity naik.
- `objects/SkyMesh.js` (403, WebGPU/TSL) — Sky versi node, uniform setara. Jangan campur WebGL.
- `objects/Water.js` (374, WebGL) — Air datar reflektif klasik (mirror + normal distorsi). Opsi: `textureWidth/Height, clipBias, alpha, time, waterNormals(texture wajib praktis), sunDirection, sunColor, waterColor, distortionScale=20, side, fog`; animasi `material.uniforms.time.value += dt`. Jebakan: render ulang scene seperti Reflector, normal map harus RepeatWrapping, bidang datar saja; danau/sawah banjir: RT kecil, distortion kecil untuk air tenang menyeramkan.
- `objects/Water2.js` (403, WebGL) — Air lanjut: refleksi+refraksi+flow map, ekspor namanya tetap `Water`. Opsi: `color, flowDirection, flowSpeed=.03, reflectivity=.02, scale, flowMap, normalMap0/1` (default load path relatif `textures/water/...` — jebakan 404, selalu suplai sendiri), update internal via Timer/onBeforeRender. Lebih mahal dari Water; sungai mengalir saja.
- `objects/Water2Mesh.js` (199, WebGPU/TSL) — Water2 versi node (`WaterMesh`+`WaterNode.updateFlow`). Bukan WebGL.
- `objects/WaterMesh.js` (194, WebGPU/TSL) — Water klasik versi node. Bukan WebGL.

## environments (3 file, 346 baris)

- `environments/ColorEnvironment.js` (59) — Scene warna seragam untuk `PMREMGenerator.fromScene()` → IBL ambient rata; `new ColorEnvironment(color)`, `dispose()`. Murah, tapi flat; untuk malam horor lebih terkendali daripada Room.
- `environments/DebugEnvironment.js` (102) — Ruangan debug PMREM (box + point light + bola standar/lambert), `dispose()`. Untuk cek material, bukan final.
- `environments/RoomEnvironment.js` (185) — Ruangan studio PMREM: box BackSide, PointLight intensitas 900 jarak 28 decay 2, 6 box instanced + panel emissive area-light. Pola: `const pmrem=new PMREMGenerator(renderer); scene.environment=pmrem.fromScene(new RoomEnvironment(),0.04).texture;` lalu dispose env+pmrem. Jebakan: terlalu terang/netral untuk horor malam — turunkan `scene.environmentIntensity`/material `envMapIntensity` 0.15–0.5; sekali bake, jangan per frame.

## lighting (11 file, 5.542 baris) — hampir semua WebGPU/TSL

- `lighting/ClusteredLighting.js` (153) — Forward+ clustered shading, `renderer.lighting=new ClusteredLighting(...)`; banyak point/spot. WebGPU saja.
- `lighting/DynamicLighting.js` (82) — Batch lampu analitik ke uniform array agar ubah jumlah lampu tak recompile; `new DynamicLighting({maxPointLights:64})`. WebGPU; pelajaran konsep: di WebGL kita, jumlah lampu berubah = recompile, kunci jumlah lampu per shot.
- `lighting/LightMapper.js` (295) — Bake irradiance difus ke lightmap dari fungsi TSL (mis. LightProbeGrid/VXGI); `addObjects/update/reset/dispose`, sampling Halton. WebGPU; konsep bake cahaya statis set desa tetap relevan manual.
- `lighting/LightProbeGrid.js` (923, WebGPU) — Grid probe SH L2: `new LightProbeGrid(w,h,d,wP,hP,dP)`, `bake(renderer,scene,{cubemapSize=8 kelipatan4,near,far,bounces,start,count,pass})`, `getProbePosition/updateBoundingBox/dispose`. GI lembut ruangan; bake mahal, statis.
- `lighting/LightProbeGridUtils.js` (107) — `replaceSunLights/restoreSunLights`: tukar SunLight saat bake agar pipeline tak recompile. Internal.
- `lighting/LightProbeGridWebGL.js` (846, WebGL) — Versi WebGL grid probe (CubeCamera + Data3DTexture), API bake mirip. Satu-satunya jalur GI probe yang bisa kita coba; tetap bake sekali, probe sedikit, untuk interior horor statis.
- `lighting/vxgi/VXGIConeTracer.js` (243) — Cone tracing voxel: `intersectVolume/sampleDirectional/createConeTracer/gather`. Internal VXGI.
- `lighting/vxgi/VXGIIrradiance.js` (43) — `vxgiIrradiance(volume,{coneCount=8})` sampler untuk LightMapper; panggil `volume.update` dulu.
- `lighting/vxgi/VXGINode.js` (617) — Node post GI voxel + AO: `vxgi(...)`, `getAONode/getGINode/setSize/dispose`, temporal cycle 64. WebGPU, berat.
- `lighting/vxgi/VXGISceneCollector.js` (793) — Kumpulkan segitiga scene untuk voxelisasi (sampel tekstur/material, solid interior, bounds); ekspor `collectSceneTriangles/computeSceneBounds/computeSolidVoxels/TRIANGLE_STRIDE`.
- `lighting/vxgi/VXGIVolume.js` (1440) — Volume voxel radiance: `new VXGIVolume(resolution=128, jangan >256)`, `update(renderer,scene)`, `dispose`; mip, bounce cone 8. Jebakan memori/compute; bukan CPU-only kita.

## lights (7 file, 1.291 baris)

- `lights/LightProbeGenerator.js` (337) — Buat `LightProbe` SH dari cubemap/equirect: statik `fromCubeRenderTarget/fromCubeTexture/fromEquirectangularTexture` (async sebagian), konversi warna linear. IBL difus murah satu probe untuk ruangan.
- `lights/RectAreaLightTexturesLib.js` (127) — Data LTC BRDF (float/half) untuk RectAreaLight; `init()` dipanggil UniformsLib, jangan langsung.
- `lights/RectAreaLightUniformsLib.js` (40, WebGL) — Wajib `RectAreaLightUniformsLib.init()` sekali sebelum RectAreaLight dipakai di WebGL. Jebakan: hanya MeshStandard/Physical yang menerima, tidak ada bayangan, `lookAt` menentukan arah pancar; cocok jendela/pintu cahaya lembut, neon, layar TV horor.
- `lights/SunLight.js` (100) — Matahari CSM (Cascaded Shadow Maps): `new SunLight(color,intensity)`, arah dari `position` ke origin (tanpa target), `castShadow`, `dispose/copy/toJSON`; WebGPU perlu `SunLight.registerNode(SunLightNode)`. Jebakan resmi: tidak cocok scene kecil/diorama/ruangan — cascade terakhir resolusi terendah; untuk set desa besar saja, shot sempit tetap DirectionalLight+shadow camera ketat.
- `lights/SunLightNode.js` (56, WebGPU) — Node SunLight, `setupShadowNode/setupDirect`.
- `lights/SunLightShadow.js` (319) — Fitting 2 kamera cascade ortografik, `getCamera/getMatrix/getFrustum/updateMatrices`. Internal SunLight; pelajaran: shadow map harus difit ke frustum kamera, bukan seluruh dunia.
- `lights/SunShadowNode.js` (312, WebGPU) — Render cascade CSM (PCF/VSM), `sunShadow`. Internal.

## helpers (14 file, 2.708 baris) — debug saja, jangan masuk render final

- `helpers/AnimationPathHelper.js` (302) — Visualisasi jalur posisi dari AnimationClip: `new AnimationPathHelper(model,clip,object)`, `setColor/setMarkerColor/dispose`. Berguna cek blocking kamera/karakter.
- `helpers/LightProbeGridHelper.js` (166, WebGPU) — Bola instanced per probe SH; `update/dispose`.
- `helpers/LightProbeGridHelperWebGL.js` (221) — Versi WebGL helper grid probe.
- `helpers/LightProbeHelper.js` (166, WebGL) — Bola visualisasi satu LightProbe.
- `helpers/LightProbeHelperGPU.js` (102, WebGPU) — Sama, node material; nama ekspor tetap `LightProbeHelper`.
- `helpers/OctreeHelper.js` (109) — Kotak-kotak Octree LineSegments; `update/dispose`.
- `helpers/PositionalAudioHelper.js` (169) — Kerucut arah PositionalAudio, wajib child audio; `update/dispose`. Cek arah suara hantu.
- `helpers/RapierHelper.js` (59) — Outline collider Rapier; `update/dispose`. Kita tak pakai Rapier.
- `helpers/RectAreaLightHelper.js` (118) — Bingkai RectAreaLight, wajib child light; `dispose`. Wajib saat menata jendela cahaya karena arahnya tak intuitif.
- `helpers/TextureHelper.js` (265, WebGL) — Tampilkan tekstur 2D/3D/array/cube sebagai plane/box debug.
- `helpers/TextureHelperGPU.js` (214, WebGPU) — Versi node TextureHelper.
- `helpers/VertexNormalsHelper.js` (155) — Garis normal vertex (butuh atribut normal); `update/dispose`. Cek shading aneh karakter.
- `helpers/VertexTangentsHelper.js` (133) — Garis tangent (butuh atribut tangent); cek normal map.
- `helpers/ViewHelper.js` (529) — Gizmo sumbu sudut viewport + klik snap view: `new ViewHelper(camera,domElement)`, `render(renderer)`, `handleClick(event)`, `update(delta)`. Alat editor, bukan film.

## curves (5 file, 1.575 baris)

- `curves/CurveExtras.js` (694) — 14 kurva parametrik: `GrannyKnot, HeartCurve, VivianiCurve, KnotCurve, HelixCurve, TrefoilKnot, TorusKnot, CinquefoilKnot, TrefoilPolynomialKnot, FigureEightPolynomialKnot, DecoratedTorusKnot4a/4b/5a/5c` (semua `getPoint(t)`). Helix untuk tangga spiral/kabel; knot untuk ornamen abstrak; skala sendiri.
- `curves/NURBSCurve.js` (169) — Kurva NURBS dari degree/knots/controlPoints Vector4 (w=weight); `copy/toJSON/fromJSON`. Jalur kamera mulus berbobot, tapi CatmullRom biasanya cukup.
- `curves/NURBSSurface.js` (98) — Permukaan NURBS `getPoint(u,v,target)`; bahan ParametricGeometry.
- `curves/NURBSUtils.js` (532) — Mesin B-spline: `findSpan, calcBasisFunctions, calcBSplinePoint/Derivatives, calcNURBSDerivatives, calcSurfacePoint, calcVolumePoint` dll. Internal; jangan tulis ulang.
- `curves/NURBSVolume.js` (82) — Volume NURBS `getPoint(u,v,w,target)`; deformasi lattice potensial.

## geometries (9 file, 2.218 baris)

- `geometries/BoxLineGeometry.js` (92) — Box wireframe untuk LineSegments: `new BoxLineGeometry(width,height,depth)`. Kandang/ruang debug.
- `geometries/ConvexGeometry.js` (72) — Hull cembung dari `points: Vector3[]` via ConvexHull; hanya position+normal, tanpa UV/index. Jebakan: tanpa UV = tekstur tak bisa; cocok batu/kristal/prop low-poly flat, bukan karakter.
- `geometries/DecalGeometry.js` (420) — Proyeksi decal ke mesh: `new DecalGeometry(mesh,position,orientationEuler,size)`, ekspor `DecalVertex`. Noda darah/lumut/poster menempel permukaan; jebakan: geometri statis saat dibuat (mesh bergerak = buat ulang), polygonOffset untuk z-fight.
- `geometries/LoftGeometry.js` (355) — Skinning antar cross-section (tiap section jumlah titik sama): `new LoftGeometry(sections,options)`, `copy`. Badan mobil/anggota tubuh generator orang memakai ini; pelajaran membuat limb/torso mulus tanpa sculpt.
- `geometries/ParametricFunctions.js` (100) — Fungsi `klein, plane, mobius, mobius3d` untuk ParametricGeometry.
- `geometries/ParametricGeometry.js` (172) — `new ParametricGeometry(func(u,v,target),slices,stacks)`; normal dihitung. Tenda/kain/permukaan aneh; resolusi = biaya.
- `geometries/RoundedBoxGeometry.js` (216) — Kotak sudut membulat: `new RoundedBoxGeometry(w=1,h=1,d=1,segments=2,radius=0.1)` radius di-clamp setengah sisi terpendek, UV dihitung arc-length. Pelajaran besar: prop chibi (TV, kulkas, batu nisan, peti) langsung terbaca lembut; segments 2–4 cukup, jangan 10.
- `geometries/TeapotGeometry.js` (689) — Utah teapot tessellated, render DoubleSide. Hanya tes material.
- `geometries/TextGeometry.js` (102) — Teks 3D extrude: `new TextGeometry(text,{font(FontLoader typeface.json),size=100,depth=50,curveSegments=12,bevelEnabled=false,bevelThickness,bevelSize,direction})`; tanpa font = extrude kosong; `toJSON/fromJSON`. Jebakan: font harus dimuat, geometri berat per huruf — judul film saja, center manual via boundingBox; subtitle tetap 2D.

## modifiers (5 file, 1.408 baris)

- `modifiers/CurveModifier.js` (374, WebGL) — `Flow`/`InstancedFlow`: tekuk mesh mengikuti kurva via spline texture 1024×4 + shader patch; `updateCurve/moveAlongCurve`, instanced `setCurve/moveIndividualAlongCurve/writeChanges`. Ular/kereta/tulisan mengalir; jebakan material harus mendukung onBeforeCompile patch, sumbu mesh harus sejajar kurva.
- `modifiers/CurveModifierGPU.js` (256, TSL) — Flow versi node; ekspor hanya `Flow`.
- `modifiers/EdgeSplitModifier.js` (299) — `new EdgeSplitModifier().modify(geometry,cutOffAngle)` pisah vertex tepi tajam agar normal tak melunak. Prop low-poly terlihat tegas; hasil non-indexed lebih besar.
- `modifiers/SimplifyModifier.js` (139) — Simplifikasi meshoptimizer: `await new SimplifyModifier().modify(geometry,count)` count = kira-kira vertex dibuang (bukan target!), normal/UV ikut metrik error (bobot .25/.5), non-indexed di-weld dulu. LOD prop latar/generator kota; jangan karakter dekat kamera; async karena WASM ready.
- `modifiers/TessellateModifier.js` (340) — `new TessellateModifier(maxEdgeLength,maxIterations).modify(geometry)` pecah segitiga panjang. Persiapan displacement/deformasi; ledakan segitiga bila parameter kecil.

## generators (16 file, 5.773 baris) — mayoritas WebGPU/TSL material; geometri/instancing pelajarannya yang bisa dicuri ke WebGL

- `generators/CityGenerator.js` (679) — Kota prosedural utuh seed-based: defaults `{seed:1,street:22,lot:30,lotsX:3,lotsZ:2,blocksX:2,blocksZ:2,curbHeight:.15,curbRadius:5,sidewalkWidth:5}`; `build()/buildProxy()/buildFurniture()/dispose()`, ekspor `createBuildingMaterial/createRoadMaterial`, `seedNode` uniform. Jebakan: material TSL WebGPU; untuk kita: tiru layout grid+instancing furniture, ganti material standar WebGL.
- `generators/ForestGenerator.js` (347) — Hutan instanced di atas TerrainGenerator: pohon icosphere terdistorsi gradien crown, penempatan altitude/slope/density mask, satu draw call; `build/setCameraPosition/dispose`, `createForestMaterial`. Pelajaran: hutan latar horor satu InstancedMesh, bukan ribuan mesh.
- `generators/TerrainGenerator.js` (516) — Pegunungan noise domain-warp + erosi termal, material TSL rumput/batu/salju per altitude+slope; `build/sampleHeight/sampleSlope/dispose`. `sampleHeight` kunci menanam pohon/rumah mengikuti tanah.
- `generators/TreeGenerator.js` (371) — Pohon rekursif cabang tube, golden angle 137,5° antar sibling, parallel transport; `new TreeGenerator(material?)`, parameter via `parameters` override defaults (seed, trunkLength/Radius, level...), `build()` → Mesh, `createTreeMaterial`. Pohon seram: cabang sedikit, radius kurus, seed tetap agar konsisten antar shot.
- `generators/city/BenchGenerator.js` (127) — Bangku instanced slat kayu + rangka besi, satu material bercabang `partId`.
- `generators/city/CarGenerator.js` (479) — Armada mobil low-poly lofted body + wheel arch; `build(placements)/dispose`, defaults kosong (spesifikasi internal). Mobil parkir latar kota.
- `generators/city/CityGeneratorUtils.js` (31) — `part(geometry,id)` tag zona material per vertex sebelum merge + `bumpNormal` TSL. Teknik inti semua generator: satu geometri, satu material, zona via atribut.
- `generators/city/HydrantGenerator.js` (106) — Hidran instanced.
- `generators/city/InstancedMeshGenerator.js` (86) — Basis lifecycle furniture: `build(placements)/dispose`, `createInstances/updateInstances`. Pola placements `{position,rotationY,scale}` layak ditiru persis.
- `generators/city/PersonGenerator.js` (447) — Kerumunan pejalan low-poly instanced: kepala berambut, jaket, limb lofted, pose `walk/stand` dua geometri, zona material SKIN/HEAD/COAT/LEGS/SHOES/BAG/SLEEVE/HANDLE, palet warna per instance; defaults `{height:1.75}`; `build(placements)/dispose`, cache geometri per parameter. Jebakan: pose statis beku (bukan animasi jalan), material TSL; untuk kita: figur latar jauh, karakter utama tetap rig sendiri.
- `generators/city/SidewalkGenerator.js` (248) — Trotoar slab sudut membulat + kerb granit extrude, material noise detail; `build/dispose`.
- `generators/city/SkyscraperGenerator.js` (1799) — Gedung prosedural paling detail: footprint chamfer, arcade/storefront/piers/windows+AC/finials/cornice/parapet, gaya acak per seed, palet `buildingPalette/pickBuildingColor`, `setParameters/build/rebuild/dispose`, `createSkyscraperMaterial`. Jebakan: geometri besar per gedung; pakai `buildProxy` kota untuk latar, detail hanya dekat kamera.
- `generators/city/StreetTreeGenerator.js` (231) — Pohon jalan: batang flare, grate besi, canopy clump icosahedron jitter, normal diblend.
- `generators/city/StreetlightGenerator.js` (100) — Lampu jalan cobra-head instanced (geometri saja, bukan light sungguhan — pasang PointLight/SpotLight terpisah hemat).
- `generators/city/TrafficlightGenerator.js` (106) — Lampu lalu lintas + box pejalan instanced.
- `generators/city/TrashcanGenerator.js` (100) — Tong sampah wire-mesh NYC instanced.

## exporters (8 file, 8.657 baris)

- `exporters/DRACOExporter.js` (332) — Kompresi Draco geometri: `parseAsync/parse(geometry,options)`, butuh global `DracoEncoderModule` dimuat terpisah. Kecilkan GLB; decoder di sisi penonton.
- `exporters/EXRExporter.js` (1275) — Tulis OpenEXR dari RenderTarget/DataTexture: `parse(renderer,renderTarget,options)`, kompresi NONE/RLE/ZIPS/ZIP/PIZ (ekspor konstanta). Untuk bake HDR/PMREM/lightmap, bukan distribusi film.
- `exporters/GLTFExporter.js` (3856) — Ekspor glTF/GLB terlengkap: `parse(input,onDone,onError,options)`/`parseAsync`, opsi `{binary=false,trs=false,onlyVisible=true,maxTextureSize=Infinity,animations=[],copyright,includeCustomExtensions=false}`, `register(plugin)/unregister/setTextureUtils`; ekstensi lights, unlit, clearcoat, transmission, volume, ior, specular, sheen, anisotropy, iridescence, dispersion, emissiveStrength, bump, GPU instancing; skin/morph/kamera/animasi. Jebakan: `onlyVisible` menyembunyikan prop cadangan, animasi memaksa `trs=true`, tekstur di-re-encode canvas (ukuran!), material ShaderMaterial/custom tidak ikut; jalur utama tukar aset antar alat.
- `exporters/KTX2Exporter.js` (347) — Tulis KTX2 dari DataTexture: `parse(texture)`. Tekstur GPU terkompresi.
- `exporters/OBJExporter.js` (351) — `parse(object)` → string OBJ geometri saja, tanpa MTL/material. Tukar bentuk mentah; UV/normal ikut, warna vertex sebagian.
- `exporters/PLYExporter.js` (786) — `parse(object,{binary,littleEndian,excludeAttributes...})` posisi/normal/warna/UV; cocok point cloud/scan.
- `exporters/STLExporter.js` (221) — `parse(scene,{binary=false})` ASCII/binary, hanya permukaan, tanpa warna/tekstur/skala. Cetak 3D, bukan film.
- `exporters/USDZExporter.js` (1489) — USDZ (zip fflate) untuk AR QuickLook: `parseAsync/parse(scene,{quickLookCompatible=false,maxTextureSize=1024,animations=[],animationFrameRate,onlyVisible,ar anchoring})`, material UsdPreviewSurface, animasi dibake timeSamples xformOp. Jebakan: tekstur di-downscale 1024 default, fitur material terbatas; hanya bila target iPhone AR.

## materials (3 file, 768 baris)

- `materials/LDrawConditionalLineMaterial.js` (183, WebGL) — Garis kondisional LEGO LDraw (ShaderMaterial). Khusus LDrawLoader.
- `materials/LDrawConditionalLineNodeMaterial.js` (154, WebGPU) — Versi node, nama ekspor sama.
- `materials/WoodNodeMaterial.js` (431, TSL) — Kayu prosedural port Blender: `WoodGenuses, Finishes, GetWoodPreset(genus,finish), WoodNodeMaterial extends MeshPhysicalMaterial`. Jebakan: TSL di atas material fisik; konsep preset genus/finish untuk prop kayu bila nanti WebGPU, sekarang tekstur prosedural canvas lebih aman.

## math (10 file, 4.613 baris)

- `math/Capsule.js` (159) — Kapsul start/end/radius: `set/copy/clone/getCenter/translate/intersectsBox`. Collider karakter FPS/hantu melayang.
- `math/ColorConverter.js` (62) — Statik konversi HSV↔Color (`setHSV/getHSV` keluarga). UI warna.
- `math/ColorSpaces.js` (147) — Definisi DisplayP3/LinearDisplayP3/LinearRec2020/ExtendedSRGB untuk ColorManagement. Jarang perlu; jangan ubah working space sembarangan.
- `math/ConvexHull.js` (1695) — Hull 3D half-edge: `setFromPoints/setFromObject/containsPoint/intersectRay`, ekspor `Face/HalfEdge/VertexNode/VertexList`. Mesin ConvexGeometry; titik koplanar/degenerate rawan.
- `math/ImprovedNoise.js` (88) — Perlin noise `noise(x,y,z)` tabel permutasi tetap (deterministik). Terrain/awan tekstur; seed tidak bisa diganti, offset koordinat untuk variasi.
- `math/Lut.js` (317) — Lookup colormap: `new Lut('rainbow',512)`, `setMin/setMax/getColor/addColorMap/createCanvas`. Visualisasi data/heatmap, bukan grading film.
- `math/MeshSurfaceSampler.js` (315) — Sampel titik berbobot luas di permukaan mesh: `setWeightAttribute/build/setRandomGenerator/sample(pos,normal,color,uv)`. Tabur rumput/debu/bintang di permukaan prop; build O(n) sekali.
- `math/OBB.js` (535) — Oriented bounding box: `set/copy/clone/containsPoint/intersectsOBB/Box3/Sphere/Plane/intersectRay/fromBox3/applyMatrix4`. Tabrakan prop miring lebih ketat dari AABB.
- `math/Octree.js` (825) — Octree segitiga: `fromGraphNode/addTriangle/build`, query `rayIntersect/sphereIntersect/capsuleIntersect/boxIntersect`. Dunia tabrakan statis set desa; bangun sekali.
- `math/SimplexNoise.js` (470) — Simplex `noise/noise3d/noise4d`, konstruktor bisa terima random generator (seedable via PRNG sendiri). Gerak organik hantu/awan lebih halus dari Perlin.

## textures (1 file, 54 baris)

- `textures/FlakesTexture.js` (54) — Canvas tekstur flakes untuk normal map cat mobil metalik: `new FlakesTexture(width,height)` hasil canvas → `new THREE.CanvasTexture(...)`. Prop kendaraan berkilau.

## Temuan terpenting buat film kita

1. Pasangan WebGL/WebGPU di mana-mana (Water/WaterMesh, Sky/SkyMesh, Lensflare/Mesh, Reflector/Node, helper GPU): pipeline kita WebGL — impor nama tanpa `Mesh/Node/GPU`, kecuali LightProbeGridWebGL. Generator kota/orang/pohon materialnya TSL WebGPU: curi geometri+instancing+`partId`, tulis material WebGL sendiri.
2. Efek air/cermin = render scene ulang: satu per shot, RT 256–512, di CPU-only ini biaya terbesar setelah shadow.
3. RoomEnvironment+PMREM sekali bake lalu `environmentIntensity` rendah = material standar langsung hidup; RectAreaLight wajib `init()` + tanpa shadow untuk jendela/TV.
4. SunLight CSM bukan untuk set kecil kita; DirectionalLight shadow ketat tetap pilihan.
5. RoundedBox + Loft + Decal + MeshSurfaceSampler + SimplifyModifier(count=yang dibuang) = perangkat prop chibi terbaca & LOD latar paling praktis.
6. GLTFExporter jalur tukar aset utama (binary, animations, onlyVisible jebakan); OBJ/STL hanya geometri; USDZ hanya AR.

## Verifikasi

Perintah: `find` per direktori (objects environments lighting lights helpers curves geometries modifiers generators exporters materials math textures) + `wc -l`.

| kelompok | file | baris |
|---|---:|---:|
| objects | 15 | 6.452 |
| environments | 3 | 346 |
| lighting | 11 | 5.542 |
| lights | 7 | 1.291 |
| helpers | 14 | 2.708 |
| curves | 5 | 1.575 |
| geometries | 9 | 2.218 |
| modifiers | 5 | 1.408 |
| generators | 16 | 5.773 |
| exporters | 8 | 8.657 |
| materials | 3 | 768 |
| math | 10 | 4.613 |
| textures | 1 | 54 |
| **total** | **107** | **41.405** |

Target tugas: 107 file, 41.405 baris. Hasil find/wc: 107 file, 41.405 baris. **Selisih: 0 file, 0 baris.**
