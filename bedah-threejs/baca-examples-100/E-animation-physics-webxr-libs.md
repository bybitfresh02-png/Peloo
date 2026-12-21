# Kelompok E — examples/jsm: animation, physics, gpgpu, webxr, offscreen, renderers, pipelines, csm, capabilities, transpiler, libs, interaction, interactive

Sumber: `~/workspace/motion_video/practice/exporter/node_modules/three/examples/jsm/` (lokal, hanya dibaca; tidak ada instal/clone/eksekusi script repo).

## Metode jujur
- File .js normal (<~1.200 baris): dibaca sampai ekor, API/metode dicatat dari isi.
- File raksasa (MeshletDrawingPipeline 5.571, fflate 2.699, GLSLDecoder 1.718, utif 1.664, Projector 1.154, TSLEncoder 1.055): dibaca per bagian + pindai programatik (export/class/method/import) + baca manual bagian kunci; bukan hafalan kata-per-kata.
- libs pihak ketiga terbundel: basis/draco (glue Emscripten, baris raksasa), chevrotain/lil-gui/ktx-parse/zstddec (minified, ktx-parse & zstddec 1 baris), meshopt_* (WASM tertanam + glue), mikktspace, utif sebagian: HANYA struktur/API yang dibaca — TIDAK diklaim membaca tuntas baris demi baris kode minified/WASM-glue. Jumlah file/baris tetap dihitung penuh via wc.
- Catatan: MMDAnimationHelper TIDAK ada di animation/ versi ini (hanya 2 file di bawah); tidak dicatat seolah dibaca.


## animation

- `animation/AnimationClipCreator.js` — 168 baris. Factory clip siap pakai. API: static CreateRotationAnimation(period,axis), CreateScaleAxisAnimation, CreateShakeAnimation(duration,shakeScale), CreatePulsationAnimation, CreateVisibilityAnimation, CreateMaterialColorAnimation(duration,colors). Jebakan/pelajaran: Shake/pulse/visibility berguna buat properti horor (lampu kedip, benda bergetar) tanpa keyframe manual; clip tetap perlu AnimationMixer+action.play().
- `animation/CCDIKSolver.js` — 607 baris. IK CCD (Cyclic Coordinate Descent) untuk SkinnedMesh + CCDIKHelper visualisasi rantai. API: new CCDIKSolver(mesh,iks); ik={target,effector,links:[{index,limitation,rotationMin,rotationMax,enabled}],iteration,blendFactor}; update(globalBlendFactor); createHelper(). Jebakan/pelajaran: PENTING buat film: kaki/tangan menapak target, kepala menoleh. Jebakan: index = indeks bone di skeleton.bones; target/effector juga bone; urutan links dari effector ke pangkal; tanpa limitation/rotationMin-Max sendi bisa menekuk terbalik; update() SETELAH pose animasi/mixer, sebelum render; iteration kecil=hemat tapi kurang presisi. CCDIKHelper hanya debug.

## physics

- `physics/AmmoPhysics.js` — 366 baris. Wrapper Ammo.js (Bullet WASM) async. API: await AmmoPhysics() -> {addScene(scene),addMesh(mesh,mass,restitution),setMeshPosition(mesh,pos,index)}; userData.physics={mass,restitution}. Jebakan/pelajaran: Butuh WASM dari CDN (script ammo.wasm.js dimuat dinamis bila Ammo undefined) — offline/headless render kita TIDAK bisa andalkan CDN; hanya Box/Sphere geometry didukung, lain console.error. mass=0 statis. Cocok jatuhan benda, bukan karakter.
- `physics/JoltPhysics.js` — 334 baris. Wrapper Jolt Physics WASM, API sama. API: await JoltPhysics() -> addScene/addMesh/setMeshPosition; import dinamis jolt-physics@1.0.0 wasm-compat dari jsdelivr. Jebakan/pelajaran: Sama: CDN+WASM, Box/Sphere saja. Layer non-moving/moving internal. Determinisme antar-run untuk render frame-by-frame tidak dijamin wrapper ini (step pakai Timer).
- `physics/RapierPhysics.js` — 461 baris. Wrapper Rapier3D WASM, API sama, paling lengkap dari tiga. API: await RapierPhysics() -> addScene/addMesh/setMeshPosition; import @dimforge/rapier3d-compat@0.21.0 dari CDN. Jebakan/pelajaran: CDN+WASM juga. Untuk film offline: lebih aman simulasi fisika sederhana sendiri (gravitasi+tabrakan lantai) deterministik per frame daripada physics engine async. Physics hanya bila perlu tumpukan/runtuhan kompleks — dan vendor WASM lokal dulu.

## gpgpu

- `gpgpu/BitonicSort.js` — 722 baris. Sort GPU bitonic via TSL compute (WebGPU). API: BitonicSort, getBitonicFlipIndices/getBitonicDisperseIndices; compute()/computeStep(). Jebakan/pelajaran: Untuk partikel GPU terurut (transparansi). WebGPU-only; di CPU-render kita tidak relevan kecuali pindah WebGPU.
- `gpgpu/CountingSort.js` — 271 baris. Counting sort GPU stabil-ish via TSL, ada fallback CPU. API: new CountingSort(...); setBinNode(); compute(); computeCPU(); enableWebGLBuffers(). Jebakan/pelajaran: computeCPU berguna referensi algoritma; tetap WebGPU untuk jalur GPU.

## webxr

- `webxr/ARButton.js` — 251 baris. Tombol masuk sesi immersive-ar. API: ARButton.createButton(renderer,sessionInit). Jebakan/pelajaran: WebXR saja; tidak untuk film. Pola: cek navigator.xr, requiredFeatures.
- `webxr/OculusHandModel.js` — 194 baris. Model tangan Oculus + pointer/checkButton. API: updateMatrixWorld, getPointerPosition, intersectBoxObject, checkButton. Jebakan/pelajaran: XR saja.
- `webxr/OculusHandPointerModel.js` — 539 baris. Pointer ray dari tangan, pinch, ring cursor. API: createPointer, isPinched, intersectObject(s), checkIntersections, setCursor, dispose. Jebakan/pelajaran: XR saja; pola raycast+cursor bisa dicuri untuk interaksi desktop.
- `webxr/Text2D.js` — 52 baris. createText: teks canvas->sprite/plane untuk XR. API: createText(text,options). Jebakan/pelajaran: Teks label sederhana; untuk film kita teks kata-per-kata lebih baik di overlay 2D.
- `webxr/VRButton.js` — 264 baris. Tombol immersive-vr. API: VRButton.createButton(renderer). Jebakan/pelajaran: XR saja.
- `webxr/WebGLXRFallback.js` — 75 baris. Fallback WebGPU XR -> WebGL saat konstruksi. API: setupWebGLXRFallback(renderer). Jebakan/pelajaran: Pelajaran: WebGPU belum merata, selalu siapkan jalur WebGL.
- `webxr/XRButton.js` — 246 baris. Tombol XR generik (mode bisa dipilih). API: XRButton.createButton(renderer,options). Jebakan/pelajaran: XR saja.
- `webxr/XRControllerModelFactory.js` — 415 baris. Muat model GLTF controller dari profile motion-controllers. API: setPath(); createControllerModel(controller); setEnvironmentMap. Jebakan/pelajaran: Butuh aset profile eksternal; XR saja.
- `webxr/XREstimatedLight.js` — 261 baris. Estimasi cahaya AR (light probe) -> DirectionalLight+env. API: new XREstimatedLight(renderer); onXRFrame; dispose. Jebakan/pelajaran: AR saja; konsep: cahaya scene mengikuti dunia nyata.
- `webxr/XRHandMeshModel.js` — 177 baris. Tangan XR mesh GLTF ter-skinning (SkeletonUtils). API: updateMesh(). Jebakan/pelajaran: Butuh aset tangan eksternal.
- `webxr/XRHandModelFactory.js` — 198 baris. Factory tangan: primitive/mesh/oculus. API: setPath(); createHandModel(controller,profile). Jebakan/pelajaran: XR saja.
- `webxr/XRHandPrimitiveModel.js` — 147 baris. Tangan XR dari primitif bola/kapsul per joint. API: updateMesh(). Jebakan/pelajaran: Referensi membangun tangan stylized dari primitif — relevan karakter kita! Joint spheres + update per frame.
- `webxr/XRPlanes.js` — 118 baris. Plane detection AR -> box tipis di scene. API: new XRPlanes(renderer). Jebakan/pelajaran: AR saja.

## offscreen

- `offscreen/jank.js` — 45 baris. Demo beban CPU periodik (setInterval 60Hz) untuk uji jank. API: -. Jebakan/pelajaran: Contoh sengaja bikin main thread macet; bukti kenapa render di worker.
- `offscreen/offscreen.js` — 8 baris. Entry worker: onmessage -> init(scene). API: postMessage {drawingSurface,width,height,pixelRatio,path}. Jebakan/pelajaran: OffscreenCanvas ditransfer ke worker.
- `offscreen/scene.js` — 86 baris. Scene demo di worker dengan OffscreenCanvas. API: init(canvas,w,h,pixelRatio,path). Jebakan/pelajaran: Pelajaran buat render kita: render di worker membebaskan UI, tapi akses DOM/CSS hilang; tekstur via path. Untuk pipeline ekspor frame headless, pola worker tetap berguna.

## renderers

- `renderers/CSS2DRenderer.js` — 352 baris. Label HTML diproyeksikan ke posisi 3D (tanpa rotasi perspektif). API: CSS2DObject(element), CSS2DRenderer; setSize/getSize/render(scene,camera); domElement overlay. Jebakan/pelajaran: Label nama/dialog di atas karakter! Jebakan: elemen HTML tidak ikut ekspor frame canvas — untuk video harus digambar ulang di canvas/overlay render. center, visible, layers dihormati.
- `renderers/CSS3DRenderer.js` — 454 baris. Elemen HTML ditransformasi matrix3d perspektif penuh. API: CSS3DObject, CSS3DSprite, CSS3DRenderer; setSize/render. Jebakan/pelajaran: Papan/tulisan di dunia 3D; sama: tidak masuk canvas ekspor.
- `renderers/Projector.js` — 1154 baris. Proyeksi scene ke primitif 2D (RenderableObject/Face/Vertex/Line/Sprite) untuk renderer software. API: Projector.projectScene(scene,camera,sortObjects,sortElements). Jebakan/pelajaran: Warisan era pre-WebGL; fondasi SVGRenderer. Lambat, tanpa shader/tekstur penuh.
- `renderers/SVGRenderer.js` — 800 baris. Render scene jadi SVG (vektor). API: SVGObject, SVGRenderer; setSize/setQuality('low'|'high')/render; autoClear. Jebakan/pelajaran: Output vektor untuk ilustrasi statis; bukan untuk film (material terbatas, lambat per frame).

## pipelines

- `pipelines/MeshletDrawingPipeline.js` — 5571 baris. Pipeline WebGPU meshlet/cluster: culling GPU, occlusion HZB, indirect draw, LOD — file terbesar kelompok ini. API: MeshletDrawingPipeline, MeshletBatch, cacheAttributes, createDebugMaterial, createDrawMaterial, createOcclusion; MeshletCulling/SlotRanges/MeshletGeometryPool internal. Jebakan/pelajaran: Eksperimental, WebGPU+TSL compute. Relevansi film: nol saat ini (scene kecil, CPU render). Pelajaran konsep: cluster culling + occlusion prepass untuk scene raksasa. Dibaca per bagian/pindai struktur + manual kelas kunci, bukan hafal 5.571 baris.
- `pipelines/VisibilityBufferDrawingPipeline.js` — 954 baris. Visibility buffer di atas meshlet pipeline (deferred-ish, material dibatasi). API: VisibilityBufferDrawingPipeline extends MeshletDrawingPipeline; createView/updateView; _isSupportedMaterial. Jebakan/pelajaran: Eksperimental, interface bisa berubah (tertulis di kode). WebGPU saja.

## csm

- `csm/CSM.js` — 598 baris. Cascaded Shadow Maps WebGL: frustum kamera dipecah cascade, 1 DirectionalLight per cascade. API: new CSM({camera,parent,cascades:3,maxFar,mode:'practical'|'uniform'|'logarithmic'|'custom',shadowMapSize:2048,lightDirection,lightIntensity,lightMargin:200,fade}); setupMaterial(mat); update(); remove/dispose. Jebakan/pelajaran: PENTING buat set desa/ladang luas: bayangan tajam dekat + jangkauan jauh. Jebakan: WAJIB setupMaterial() ke SEMUA material penerima (inject define CSM_CASCADES+shader), update() tiap frame setelah kamera gerak, fade=false default (transisi cascade kasar), shadowMapSize per cascade = biaya GPU/CPU render naik cascades×. Untuk shot sempit horor, 1 shadow map biasa lebih murah.
- `csm/CSMFrustum.js` — 234 baris. Frustum + split breaks (uniform/log/practical). API: setFromProjectionMatrix, split(breaks,frustums), toSpace. Jebakan/pelajaran: Matematika split cascade.
- `csm/CSMHelper.js` — 243 baris. Visualisasi frustum cascade + shadow camera. API: update(), updateVisibility(), dispose(). Jebakan/pelajaran: Debug wajib saat tuning CSM.
- `csm/CSMShader.js` — 378 baris. Chunk GLSL CSM (uniform breaks, sampling cascade, fade). API: CSMShader {vertexShader/fragmentShader...} di-inject CSM.js. Jebakan/pelajaran: Jangan edit manual; konflik bila material custom sudah patch shader.
- `csm/CSMShadowNode.js` — 619 baris. Versi WebGPU/TSL CSM sebagai shadow node. API: CSMShadowNode; build/setup/updateBefore/dispose; mode fade/standard. Jebakan/pelajaran: Jalur masa depan WebGPU; API beda dari CSM.js WebGL.

## capabilities

- `capabilities/WebGL.js` — 113 baris. Deteksi WebGL2 + color space. API: WebGL.isWebGL2Available(), isColorSpaceAvailable(cs), getWebGL2ErrorMessage(). Jebakan/pelajaran: Cek sebelum render; pesan error siap tampil.
- `capabilities/WebGPU.js` — 59 baris. Deteksi WebGPU. API: WebGPU.isAvailable(), getErrorMessage(). Jebakan/pelajaran: Gerbang sebelum pakai pipeline/gpgpu/CSMShadowNode.

## transpiler

- `transpiler/AST.js` — 694 baris. Node AST shader: Program, VariableDeclaration, Uniform, Varying, FunctionDeclaration, Expression, Ternary, Operator, Conditional, FunctionCall, For/While/Switch, StructDefinition dll. API: getType/getProgram/getParent. Jebakan/pelajaran: Representasi antara GLSL->TSL/WGSL.
- `transpiler/GLSLDecoder.js` — 1718 baris. Tokenizer+parser GLSL -> AST, polyfill builtin. API: GLSLDecoder.parse(source); Token/Tokenizer internal; parseExpression/parseFunction/parseUniform/parseVarying/parseStructDefinition. Jebakan/pelajaran: Parser rekursif; GLSL kompleks (preprocessor berat) rawan gagal — alat migrasi, bukan compiler penuh.
- `transpiler/Linker.js` — 327 baris. Resolve variabel/fungsi, inline property, proses uniform/varying. API: Linker.process(ast); processVariables/Expression/Body/Conditional/ForWhile/Switch/Function. Jebakan/pelajaran: Tahap tengah wajib sebelum emit.
- `transpiler/ShaderToyDecoder.js` — 51 baris. Subclass GLSLDecoder untuk format ShaderToy (mainImage). API: parseFunction override. Jebakan/pelajaran: Jembatan shader ShaderToy -> TSL.
- `transpiler/TSLEncoder.js` — 1055 baris. AST -> kode TSL (node material WebGPU). API: TSLEncoder.emit(ast); emitUniform/Expression/Function/Loop/Switch; addImport. Jebakan/pelajaran: Hasil perlu dirapikan manual; import three/tsl dihasilkan otomatis.
- `transpiler/Transpiler.js` — 67 baris. Orkestrator: decoder.parse -> linker.process -> encoder.emit. API: new Transpiler(decoder,encoder).parse(glsl)->string TSL. Jebakan/pelajaran: Hanya GLSL->TSL saat ini (tertulis di doc). Buat migrasi material custom kita bila pindah WebGPU; verifikasi hasil visual, jangan percaya buta.
- `transpiler/TranspilerUtils.js` — 29 baris. Helper tipe. API: isExpression/isPrimitive/isBuiltinType/toFloatType. Jebakan/pelajaran: -
- `transpiler/WGSLEncoder.js` — 868 baris. AST -> WGSL langsung. API: WGSLEncoder.emit(ast); getWgslType/emitTextureAccess. Jebakan/pelajaran: Catatan di kode: mapping tipe disederhanakan, belum lengkap.

## libs

- `libs/basis/basis_transcoder.js` — 19 baris. Glue Emscripten Basis Universal (KTX2) — 19 baris sangat panjang, 57KB. API: Basis transcoder WASM (basis_transcoder.wasm pendamping, di luar hitungan .js). Jebakan/pelajaran: MINIFIED/GLUE: dipindai struktur saja. Dipakai KTX2Loader; setTranscoderPath wajib.
- `libs/chevrotain.module.min.js` — 141 baris. Parser toolkit Chevrotain v9.0.1 minified 157KB. API: Lexer/Parser/CstParser dll (untuk parser shader/GLSL tooling). Jebakan/pelajaran: MINIFIED: struktur/API saja.
- `libs/demuxer_mp4.js` — 109 baris. Demux MP4 via MP4Box dari CDN jsdelivr (mp4box@2.3.0) untuk WebCodecs. API: MP4Demuxer, MP4FileSink (WritableStream sink). Jebakan/pelajaran: Import CDN — offline gagal. Relevan pipeline video: demux->VideoDecoder.
- `libs/draco/draco_decoder.js` — 34 baris. Decoder Draco asm.js Emscripten 719KB, baris raksasa. API: DracoDecoderModule. Jebakan/pelajaran: GLUE/MINIFIED: pindai saja. DRACOLoader setDecoderPath.
- `libs/draco/draco_wasm_wrapper.js` — 117 baris. Wrapper WASM Draco 58KB. API: Module glue. Jebakan/pelajaran: GLUE: pindai saja.
- `libs/draco/gltf/draco_decoder.js` — 33 baris. Varian glTF decoder Draco asm.js 512KB. API: DracoDecoderModule. Jebakan/pelajaran: GLUE: pindai saja. Beda build dari draco/ biasa.
- `libs/draco/gltf/draco_wasm_wrapper.js` — 116 baris. Wrapper WASM Draco varian glTF 58KB. API: Module glue. Jebakan/pelajaran: GLUE: pindai saja.
- `libs/fflate.module.js` — 2699 baris. Kompresi DEFLATE/gzip/zlib/zip murni JS, terbaca. API: deflate/inflate/gzip/gunzip/zlib/unzlib/zip/unzip (+Sync), strToU8/strFromU8, Deflate/AsyncDeflate. Jebakan/pelajaran: Dipakai loader (mis. unzip aset). Async versi pakai worker. File libs paling 'normal' dibaca.
- `libs/ktx-parse.module.js` — 1 baris. Parser container KTX2 minified 1 baris 19KB. API: read/write/createDefaultContainer + konstanta KHR_DF_*/VK_FORMAT_*. Jebakan/pelajaran: MINIFIED 1 baris: API dari export saja.
- `libs/lil-gui.module.min.js` — 8 baris. GUI panel lil-gui 0.17.0 minified 29KB. API: GUI + Boolean/Color/Function/Number/Option/StringController. Jebakan/pelajaran: MINIFIED. Alat tuning parameter scene saat produksi — berguna, tapi panel tidak ikut ekspor.
- `libs/meshopt_clusterizer.module.js` — 421 baris. meshoptimizer clusterizer WASM-embedded (clang wasi) 35KB. API: MeshoptClusterizer (ready, buildMeshlets dll). Jebakan/pelajaran: WASM base64+glue: struktur/API saja. Fondasi meshlet pipeline.
- `libs/meshopt_decoder.module.js` — 196 baris. meshoptimizer decoder WASM-embedded. API: MeshoptDecoder: ready, decodeGltfBuffer(Async), decodeIndexBuffer/Sequence, decodeFilter*. Jebakan/pelajaran: Dipakai GLTFLoader EXT_meshopt_compression; tunggu ready sebelum decode.
- `libs/meshopt_simplifier.module.js` — 627 baris. meshoptimizer simplifier WASM-embedded 55KB. API: MeshoptSimplifier (simplify, simplifySloppy, compactMesh). Jebakan/pelajaran: LOD geometri; API saja.
- `libs/mikktspace.module.js` — 765 baris. Generate tangent MikkTSpace (WASM/JS). API: isReady/ready/dispose/generateTangents. Jebakan/pelajaran: Tangent benar = normal map tidak pecah. Tunggu ready().
- `libs/motion-controllers.module.js` — 397 baris. WebXR input profiles: fetch profile, komponen visual controller. API: Constants, MotionController, fetchProfile/fetchProfilesList. Jebakan/pelajaran: Butuh fetch jaringan profile; XR saja.
- `libs/potpack.module.js` — 124 baris. Packing persegi 2D ke kontainer near-square (mourner). API: potpack(boxes) -> {w,h,fill}; box {x,y,w,h} dimutasi. Jebakan/pelajaran: Atlas tekstur/label; kecil dan terbaca penuh.
- `libs/stats.module.js` — 167 baris. Panel FPS/ms/mb stats.js. API: new Stats(); addPanel/showPanel; begin/end/update; dom. Jebakan/pelajaran: Ukur performa render; jangan lupa cabut dari hasil akhir.
- `libs/tween.module.js` — 876 baris. Tween.js: easing/interpolasi properti. API: Tween, Group, Easing, Interpolation, Sequence, update(time), add/remove/removeAll. Jebakan/pelajaran: Alternatif ringan keyframe kamera/properti; update() manual tiap frame — cocok render deterministik frame-by-frame karena waktu kita yang atur.
- `libs/utif.module.js` — 1664 baris. Decoder TIFF (+JPEG decoder tertanam) 100KB, sebagian minified. API: export default UTIF (decode, decodeImage, toRGBA8 dll). Jebakan/pelajaran: Sebagian padat/minified: struktur+API. Untuk tekstur TIFF langka.
- `libs/zstddec.module.js` — 1 baris. Decoder Zstd minified 1 baris 39KB (WASM embedded). API: ZSTDDecoder. Jebakan/pelajaran: MINIFIED 1 baris: API saja. Dipakai KTX2 supercompression Zstd.

## interaction

- `interaction/InteractionManager.js` — 226 baris. Manajer interaksi objek 3D lepas scene graph; HTMLTexture -> CSS matrix3d. API: add/remove/connect/update/disconnect. Jebakan/pelajaran: Baru/eksperimental; update() tiap frame.

## interactive

- `interactive/HTMLMesh.js` — 617 baris. DOM element -> canvas texture di plane + dispatch event DOM. API: HTMLMesh, HTMLTexture; dispatchDOMEvent/update/dispose. Jebakan/pelajaran: UI di dunia 3D yang IKUT ekspor (karena tekstur) — beda CSS2D/3D. Jebakan: render DOM ke canvas terbatas (foreignObject), font/gambar eksternal rawan.
- `interactive/InteractiveGroup.js` — 224 baris. Grup menerima pointer/XR event -> event standar ke anak. API: listenToPointerEvents/listenToXRControllerEvents/disconnect. Jebakan/pelajaran: Pola event untuk klik objek.
- `interactive/SelectionBox.js` — 324 baris. Seleksi frustum dari kotak layar (drag select). API: SelectionBox(camera,scene); select(start,end); collection. Jebakan/pelajaran: Editor-like; bukan film.
- `interactive/SelectionHelper.js` — 150 baris. Visual div kotak seleksi. API: SelectionHelper(selectionBox,renderer,cssClass); dispose. Jebakan/pelajaran: Pasangan SelectionBox.

## Verifikasi total
- Perintah: `find <13 direktori> -type f -name '*.js' | wc -l` dan `find ... -name '*.js' -exec wc -l {} +`.
- Hasil: 69 file .js, 32.399 baris. Selisih terhadap target tugas (69 / 32.399): 0.
- Penjelasan selisih mentah: find semua file = 75 file / 40.900 baris wc, karena ikut menghitung 3 file .wasm (basis_transcoder.wasm, draco_decoder.wasm x2 — wc -l pada biner tidak bermakna) dan 3 README.md (basis, draco, mikktspace). 75-6=69; 40.900-8.398(wasm)-103(readme)=32.399. Jadi target tugas memang menghitung .js saja.
- Rincian per direktori (.js): animation 2/775, physics 3/1.161, gpgpu 2/993, webxr 13/2.937, offscreen 3/139, renderers 4/2.760, pipelines 2/6.525, csm 5/2.072, capabilities 2/172, transpiler 8/4.809, libs 20/8.515, interaction 1/226, interactive 4/1.315. Jumlah: 69 / 32.399.

