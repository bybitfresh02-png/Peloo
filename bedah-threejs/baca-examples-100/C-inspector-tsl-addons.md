# Kelompok C — inspector + tsl + Addons.js (examples/jsm three.js)

Sumber lokal: `~/workspace/motion_video/practice/exporter/node_modules/three/examples/jsm/` (three **0.187.0**). Hanya dibaca; tidak ada instal/clone/script repo dijalankan.

## Metode (jujur)

- Pindai penuh programatik **semua** file: baris, ekspor, kelas+induk, konstruktor, metode, properti `this.*`, impor nyata (bukan contoh JSDoc), TODO, pola berisiko (`prototype.` patch, `new Function`, iframe/postMessage, localStorage, innerHTML, dispose).
- Baca manual sampai ekor: `Addons.js`, `Inspector/Extension/Storage/Settings` utuh; kepala+ekor+grep kunci file raksasa (ColorGrading 2.614, Profiler 2.273, Style 2.268, Timeline 1.824, SSRNode 1.430, Viewer 1.389, LUT3DStyle 1.201, TemporalReprojectNode 1.024, ClusteredLightsNode 994, OutlineNode 916, TSLGraphEditor 911); Fn kecil utuh (BleachBypass/Sepia/Shape/MotionBlur/lensDirt/SoftParticles/GroundedSkybox/Raymarching/Bayer/Film/Lut3D).
- Jadi tiap file tersentuh sampai ekor programatik + diringkas struktur/JSDoc; file raksasa **tidak** kata-per-kata manual — CSS/DOM berulang diringkas pola/metode/grep. Bukan hafalan.

## Relevansi & batas buat render CPU headless kita

- **Inspector = debug browser WebGPU**, bukan jalur render: DOM+localStorage+rAF+timestamp GPU+`WebGPURenderer`. Di VM CPU headless tak jalan, tak menambah kualitas film. Nilai: konsep stats/overdraw/viewer/timeline; ekstensi Color Grading (LUT) berguna, TSL Graph hindari (iframe pihak ketiga + `new Function`).
- **tsl = node RenderPipeline WebGPU** (sebagian WebGL backend), 3 pola: (1) Fn murni tanpa RT (sepia/bleach/CRT/boxBlur — rumus portabel GLSL/ffmpeg/CPU); (2) Node `setup()` saja (film/lut3D/rgbShift); (3) Node ber-RT `updateBeforeType=FRAME`+`setSize/getTextureNode/dispose` (bloom/GTAO/SSR/TAA — butuh MRT depth/normal/velocity, tak realistis per frame software CPU). Panen rumusnya + urutan pipeline (FXAA pasca-sRGB vs SMAA pra-sRGB; bloom ditambah, AO dikali).
- **WebGLNodesHandler**: TSL→GLSL WebGLRenderer, batas tertulis tanpa MRT/transmission/post-WebGPU/storage/VSM; tetap butuh konteks WebGL.
- **Paling bisa dipakai sekarang:** `LUTMath`+`applyPixel` (bakar LUT CPU→ffmpeg lut3d), Fn warna kecil, Bayer anti-banding, rumus SpecularHelpers/noise.
- **Addons.js tak mengekspor inspector/tsl** — impor path langsung.

## Catatan per file

Format: `path` (baris) — fungsi. **API:** … **Jebakan:** …


### Addons.js — 1 file, 303 baris

- `Addons.js` (303 baris) — Barrel re-export addon klasik WebGL (278 `export`, per folder controls/loaders/postprocessing/shaders/utils/webxr). **API:** `export *` + alias `WebGL/Water2/BokehShader2`, namespace `Curves/NURBSUtils/ColorSpaces/BufferGeometryUtils/...`. **Jebakan:** TIDAK mengekspor `inspector/`,`tsl/`,WebGPU sama sekali — impor `three/addons` tak memberi Inspector/TSL; harus path langsung. Barrel menarik semua addon (bundle bengkak) — impor file spesifik.

### inspector/ inti — 4 file, 1.424 baris

- `inspector/Extension.js` (107 baris) — Basis ekstensi Inspector (Tab+persistensi+listener layout). **API:** `Extension extends Tab`; `init(inspector)`, override `serialize/deserialize`, `save/dispose`, hook `onOrientationChange/onLayoutChange`. **Jebakan:** state dimuat di `init`, deserialize hanya bila non-kosong; override dispose wajib `super.dispose()`; murni DOM, tak jalan headless.
- `inspector/Inspector.js` (644 baris) — Pintu masuk Inspector: Profiler+tab bawaan, jembatan stats renderer→UI. **API:** `new Inspector({nonce}) extends RendererInspector`; tab performance/memory/timeline/console/settings + parameters/viewer hidden; `addTab/removeTab/setActiveTab/createParameters/onExtension/setRenderer/hide/show`, re-export `getItem/setItem`; pasang `renderer.inspector=inspector`. **Jebakan:** ambil alih console three (`setConsoleFunction`), observasi DOM, throttle UI (teks 0,25dtk/grafik 0,02dtk); butuh DOM+localStorage+rAF — tak relevan render CPU headless, hanya debug browser GPU.
- `inspector/RendererInspector.js` (624 baris) — Mesin stats tanpa UI: pohon frame/render/compute, CPU/GPU, FPS, overdraw. **API:** `extends InspectorBase`; `begin/finish/beginRender/finishRender/beginCompute/finishCompute/inspect(node)/getFrame/resolveTimestamp`, `maxFrames=512`, `overdraw`. **Jebakan:** GPU time dari timestamp query — WebGL/CPU sering `gpuNotAvailable` di-nol-kan (bukan 0ms asli); `inspect()` di luar `setAnimationLoop` hilang+warnOnce; overdraw me-render ulang pass aditif (diagnostik saja).
- `inspector/Storage.js` (49 baris) — Persistensi state Inspector localStorage satu kunci `threejs-inspector`. **API:** `getItem(id)/setItem(id,state|null)`, versi=`REVISION`, mode url|origin. **Jebakan:** state dibuang diam-diam bila REVISION/URL berubah; `JSON.parse` tanpa try/catch (korup=throw); aman tanpa localStorage.

### inspector/extensions/color-grading/ — 5 file, 5.554 baris

- `inspector/extensions/color-grading/ColorGrading.js` (2.614 baris) — Ekstensi grading penuh: pipeline kartu modul dibakar jadi LUT 3D, diterapkan live ke RenderPipeline, ekspor .cube/PNG/JSON. **API:** `ColorGrading extends Extension`; `lutSize/lutTexture(Data3DTexture Float)/generate3DLUTData/serialize/deserialize/load/dispose`, kartu drag-drop. **Jebakan:** MONKEY-PATCH `RenderPipeline.prototype.render` saat modul dimuat (global); menimpa `renderer.toneMapping/exposure`, sisip `lut3D(renderOutput(pass))` — dispose untuk pulihkan; bakar LUT CPU per ubah (size besar mahal); headless lebih masuk akal LUTMath+ffmpeg lut3d.
- `inspector/extensions/color-grading/ColorWheel.js` (352 baris) — Widget roda warna DaVinci (canvas+slider Y+input RGB). **API:** `new ColorWheel(title,{r,g,b},onChange,onRemove)`, `setValues/draw`. **Jebakan:** r/g/b offset roda bukan warna absolut; DOM saja, tanpa dispose eksplisit.
- `inspector/extensions/color-grading/CurveEditor.js` (599 baris) — Editor kurva spline per kanal di canvas. **API:** `new CurveEditor({curves,onChange})`, `setChannel/setCurves/getCurves/render`. **Jebakan:** titik tak urut/ekstrem → non-monoton; DOM saja.
- `inspector/extensions/color-grading/LUT3DStyle.js` (1.201 baris) — Stylesheet CSS khusus ColorGrading. **API:** ekspor `LUT3DStyle`. **Jebakan:** 1.201 baris hampir semua CSS, bukan logika; selektor bisa bentrok Style.js.
- `inspector/extensions/color-grading/LUTMath.js` (788 baris) — Matematika LUT murni CPU: spline, HSV, sample LUT, transform berurutan, generate/parse/ekspor .cube+PNG, preset. **API:** `evaluateSpline/rgbToHsv/hsvToRgb/sample3DLUT/applyColorTransform/generate3DLUTData(params,size=32)/exportCubeFormat/parseCubeFormat/exportLUTCanvas/createDefaultParams/LUT_PRESETS`. **Jebakan:** bagian paling bisa dipakai ulang di CPU kita (bakar LUT→ffmpeg/shader); urutan pipeline tak komutatif; size64=8× biaya size32; parse .cube percaya input.

### inspector/extensions/color-grading/modules/ — 15 file, 1.676 baris

- `inspector/extensions/color-grading/modules/BrightnessModule.js` (72 baris) — Modul kartu ColorGrading: brightness aditif; params `brightness`. **API:** `extends Module`; `applyPixel(r,g,b,target)/reset/updateUI`. **Jebakan:** logika piksel murni bisa ditiru CPU tapi kelas terikat DOM; rentang slider bukan jaminan aman; urutan kartu mengubah hasil.
- `inspector/extensions/color-grading/modules/ColorWheelModule.js` (112 baris) — Modul kartu ColorGrading: roda lift/gamma/gain/offset; ctor `(mode,title,...)`, params r/g/b+luma. **API:** `extends Module`; `applyPixel(r,g,b,target)/reset/updateUI`. **Jebakan:** logika piksel murni bisa ditiru CPU tapi kelas terikat DOM; rentang slider bukan jaminan aman; urutan kartu mengubah hasil.
- `inspector/extensions/color-grading/modules/ContrastModule.js` (82 baris) — Modul kartu ColorGrading: kontras thd pivot; params `contrast,pivot`. **API:** `extends Module`; `applyPixel(r,g,b,target)/reset/updateUI`. **Jebakan:** logika piksel murni bisa ditiru CPU tapi kelas terikat DOM; rentang slider bukan jaminan aman; urutan kartu mengubah hasil.
- `inspector/extensions/color-grading/modules/CurvesModule.js` (109 baris) — Modul kartu ColorGrading: kurva spline per kanal (CurveEditor); params `curves`. **API:** `extends Module`; `applyPixel(r,g,b,target)/reset/updateUI`. **Jebakan:** logika piksel murni bisa ditiru CPU tapi kelas terikat DOM; rentang slider bukan jaminan aman; urutan kartu mengubah hasil.
- `inspector/extensions/color-grading/modules/ExposureHueModule.js` (110 baris) — Modul kartu ColorGrading: exposure stops+hue shift; params `exposure,hueShift`. **API:** `extends Module`; `applyPixel(r,g,b,target)/reset/updateUI`. **Jebakan:** logika piksel murni bisa ditiru CPU tapi kelas terikat DOM; rentang slider bukan jaminan aman; urutan kartu mengubah hasil.
- `inspector/extensions/color-grading/modules/ExposureModule.js` (73 baris) — Modul kartu ColorGrading: exposure 2^stops; params `exposure`. **API:** `extends Module`; `applyPixel(r,g,b,target)/reset/updateUI`. **Jebakan:** logika piksel murni bisa ditiru CPU tapi kelas terikat DOM; rentang slider bukan jaminan aman; urutan kartu mengubah hasil.
- `inspector/extensions/color-grading/modules/HueModule.js` (78 baris) — Modul kartu ColorGrading: geser hue via HSV; params `hueShift`. **API:** `extends Module`; `applyPixel(r,g,b,target)/reset/updateUI`. **Jebakan:** logika piksel murni bisa ditiru CPU tapi kelas terikat DOM; rentang slider bukan jaminan aman; urutan kartu mengubah hasil.
- `inspector/extensions/color-grading/modules/ImportedCubeModule.js` (89 baris) — Modul kartu ColorGrading: LUT .cube impor blend bobot; ctor `(id,cubeInfo,...)`, params `weight`. **API:** `extends Module`; `applyPixel(r,g,b,target)/reset/updateUI`. **Jebakan:** logika piksel murni bisa ditiru CPU tapi kelas terikat DOM; rentang slider bukan jaminan aman; urutan kartu mengubah hasil.
- `inspector/extensions/color-grading/modules/Module.js` (285 baris) — Basis kartu LUT: loop apply buffer Float32Array + helper UI + serialisasi. **API:** `Module(id,name,params)`, `apply(buffer)` hormati `enabled`, override `applyPixel`, `createCardHeader/createSliderControl/toJSON/fromJSON`. **Jebakan:** in-place + `_tempRgb` bersama (tak re-entrant); buffer RGBA float size³, alpha tak disentuh.
- `inspector/extensions/color-grading/modules/OutputModule.js` (101 baris) — Modul kartu ColorGrading: kartu akhir nama+size LUT, applyPixel identitas, `dragAndDrop=false`. **API:** `extends Module`; `applyPixel(r,g,b,target)/reset/updateUI`. **Jebakan:** logika piksel murni bisa ditiru CPU tapi kelas terikat DOM; rentang slider bukan jaminan aman; urutan kartu mengubah hasil.
- `inspector/extensions/color-grading/modules/RendererModule.js` (225 baris) — Modul kartu ColorGrading: tone mapping+exposure renderer (bukan piksel LUT); `onRendererChange`, `fromJSON` khusus. **API:** `extends Module`; `applyPixel(r,g,b,target)/reset/updateUI`. **Jebakan:** logika piksel murni bisa ditiru CPU tapi kelas terikat DOM; rentang slider bukan jaminan aman; urutan kartu mengubah hasil.
- `inspector/extensions/color-grading/modules/SatVibranceModule.js` (102 baris) — Modul kartu ColorGrading: saturation+vibrance gabungan. **API:** `extends Module`; `applyPixel(r,g,b,target)/reset/updateUI`. **Jebakan:** logika piksel murni bisa ditiru CPU tapi kelas terikat DOM; rentang slider bukan jaminan aman; urutan kartu mengubah hasil.
- `inspector/extensions/color-grading/modules/SaturationModule.js` (76 baris) — Modul kartu ColorGrading: saturasi ke luma/HSV; params `saturation`. **API:** `extends Module`; `applyPixel(r,g,b,target)/reset/updateUI`. **Jebakan:** logika piksel murni bisa ditiru CPU tapi kelas terikat DOM; rentang slider bukan jaminan aman; urutan kartu mengubah hasil.
- `inspector/extensions/color-grading/modules/VibranceModule.js` (76 baris) — Modul kartu ColorGrading: saturasi selektif warna kurang jenuh; params `vibrance`. **API:** `extends Module`; `applyPixel(r,g,b,target)/reset/updateUI`. **Jebakan:** logika piksel murni bisa ditiru CPU tapi kelas terikat DOM; rentang slider bukan jaminan aman; urutan kartu mengubah hasil.
- `inspector/extensions/color-grading/modules/WhiteBalanceModule.js` (86 baris) — Modul kartu ColorGrading: temperature+tint. **API:** `extends Module`; `applyPixel(r,g,b,target)/reset/updateUI`. **Jebakan:** logika piksel murni bisa ditiru CPU tapi kelas terikat DOM; rentang slider bukan jaminan aman; urutan kartu mengubah hasil.

### inspector/extensions/tsl-graph/ — 2 file, 1.193 baris

- `inspector/extensions/tsl-graph/TSLGraphEditor.js` (911 baris) — Editor graf TSL visual: iframe eksternal+picker material+sinkron uniform/kode. **API:** `TSLGraphEditor extends Extension` (default); `setMaterial/loadGraph/getCode/getTSLFunction/apply/restoreMaterial`, postMessage `tsl:command:*`. **Jebakan:** muat `https://www.tsl-graph.xyz/editor/standalone` (targetOrigin `*`, postMessage dibatasi editorOrigin) — butuh internet, pihak ketiga lihat graf; jangan materi privat/offline/headless.
- `inspector/extensions/tsl-graph/TSLGraphLoader.js` (282 baris) — Loader JSON graf TSL→fungsi material per `material.userData.graphId` + localStorage. **API:** `TSLGraphLoader extends FileLoader`; `load/parse/parseMaterial/parseMaterials`, statik `setGraph/getGraph/deleteGraph/setGraphs/clearGraphs`, applier `apply(scene)`. **Jebakan:** BAHAYA kode JSON dieksekusi `new Function(code)` — file tak tepercaya=eksekusi arbitrer; hanya graf sendiri; `clearGraphs` hapus semua kunci `tsl-graph*`.

### inspector/tabs/ — 7 file, 4.819 baris

- `inspector/tabs/Console.js` (420 baris) — Tab konsol log/warn/error three: filter, badge unread, salin. **API:** `Console extends Tab`; `addMessage/applyFilters/copyAll/clearUnread`. **Jebakan:** hanya yang lewat `setConsoleFunction` Inspector; console.log biasa tak otomatis masuk.
- `inspector/tabs/Memory.js` (134 baris) — Tab memori: hitungan geometri/atribut/tekstur/RT/program/buffer+grafik. **API:** `Memory extends Tab`; `updateText/updateGraph(inspector)`. **Jebakan:** hitungan objek backend bukan byte VRAM; WebGL sebagian nol.
- `inspector/tabs/Parameters.js` (444 baris) — Tab parameter gaya lil-gui terikat properti objek. **API:** `Parameters/ParametersGroup`; `add/addNumber/addSlider/addBoolean/addSelect/addColor/addButton/addFolder/createGroup`, rantai `.name().onChange().info()`. **Jebakan:** tulis langsung ke objek; ganti referensi tak diikuti. Dipakai `createParameters`+Settings.
- `inspector/tabs/Performance.js` (298 baris) — Tab performa FPS/CPU/GPU pohon panggilan+grafik. **API:** `Performance extends Tab`; `resolveStats/updateText/updateGraph`. **Jebakan:** GPU bergantung timestamp query; miscellaneous bisa 0 krn desync async.
- `inspector/tabs/Settings.js` (310 baris) — Pengaturan: Force WebGL, capture stack trace, overdraw, storage, muat/unload ekstensi. **API:** `Settings extends Parameters`; `setActiveExtension`, event extensionadded/removed. **Jebakan:** MONKEY-PATCH `WebGPURenderer.prototype.init`, ubah butuh reload; ekstensi dynamic-import, kelas=ekspor pertama modul (rapuh); state dibaca top-level saat muat.
- `inspector/tabs/Timeline.js` (1.824 baris) — Perekam panggilan backend per frame: scrub, detail, ekspor JSON. **API:** `Timeline extends Tab`; `setRenderer/toggleRecording/start/stop/clear/exportData/selectFrame`. **Jebakan:** bungkus metode backend (`originalMethods`) overhead besar/ubah timing — jangan ukur performa sambil rekam; ekspor JSON bisa raksasa.
- `inspector/tabs/Viewer.js` (1.389 baris) — Viewer node/tekstur ter-inspect: thumbnail, fullscreen, split-screen banding dua node. **API:** `Viewer extends Tab`; `addNodeItem/setViewMode/startSplitMode/stopSplitMode/update/dispose`. **Jebakan:** hanya node via `inspect()`; split quad/material sendiri+event forwarding; biaya salin tekstur — jangan di produksi.

### inspector/ui/ — 8 file, 6.139 baris

- `inspector/ui/Graph.js` (232 baris) — Grafik garis canvas multi-seri sadar DPR. **API:** `new Graph(maxPoints=512)`, `addLine/addPoint/update/draw/dispose`. **Jebakan:** data melingkar terbatas; warna dari CSS variable.
- `inspector/ui/Item.js` (249 baris) — Item pohon bisa dilipat di List. **API:** `new Item(...data)`, `add/remove/toggle/setValue/getValue/setCollapsible`. **Jebakan:** DOM manual; format nilai sendiri.
- `inspector/ui/List.js` (81 baris) — Kontainer daftar grid berheader. **API:** `new List(...headers)`, `add/remove/setGridStyle/setViewMode`. **Jebakan:** hanya wadah.
- `inspector/ui/Profiler.js` (2.273 baris) — Kerangka jendela Inspector: panel, toggle FPS, tab detach melayang, drag/resize, layout persist. **API:** `new Profiler(inspector,{nonce})`; `addTab/removeTab/setActiveTab/detachTab/reattachTab/loadLayout/saveLayout/hide/show`, event resize/orientation/layout. **Jebakan:** 2.273 baris DOM; layout warisan bisa aneh antar sesi; z-index 1002 bisa tertutup UI app; nonce→Style CSP.
- `inspector/ui/Style.js` (2.268 baris) — CSS Inspector satu template `@scope (.three-inspector)`. **API:** `Style.init(container,nonce)`. **Jebakan:** butuh CSS @scope browser modern; 2.268 baris CSS — retheme lewat variabel `--profiler-*/--color-*`.
- `inspector/ui/Tab.js` (269 baris) — Basis tab: tombol/konten/builtin mini/detachable. **API:** `new Tab(title,{icon,builtin,allowDetach})`; `init/setActive/show/hide/dispose`. **Jebakan:** builtin tampil di toggle; jangan pakai `this.inspector` di konstruktor.
- `inspector/ui/Values.js` (578 baris) — Kontrol nilai Parameters (number/string/checkbox/slider/select/color/button) debounce+drag. **API:** ekspor `Value,ValueNumber,ValueString,ValueCheckbox,ValueSlider,ValueSelect,ValueColor,ValueButton`; `setValue/getValue/onChange`. **Jebakan:** debounce → baca segera bisa basi; warna hex string.
- `inspector/ui/utils.js` (189 baris) — Util teks/format UI. **API:** `createValueSpan/setText/getText/splitPath/splitCamelCase/formatBytes/info`. **Jebakan:** `info()` suntik HTML — jangan string tak tepercaya.

### tsl/ (handler) — 1 file, 607 baris

- `tsl/WebGLNodesHandler.js` (607 baris) — Jembatan TSL node material→WebGLRenderer klasik (compile GLSL, uniform, fog/env/lights per scene). **API:** `WebGLNodesHandler`; internal `WebGLNodeBuilder/SceneContext/RendererProxy`, `build/updateNodes/collectUniformsGroups`. **Jebakan:** batas tertulis: VSM/MRT/transmission/post-WebGPU/storage tak didukung; fog/env tak update otomatis (dispose); geometri instanced tak boleh dibagi; hack `queueMicrotask(geometry.dispose)`, RawShaderMaterial GLSL3. Tetap butuh konteks WebGL, bukan CPU murni.

### tsl/display/ — 49 file, 17.322 baris

- `tsl/display/AfterImageNode.js` (256 baris) — Afterimage temporal riwayat teredam. **API:** `afterImage(node,damp=0.96)`, `getTextureNode/setSize/dispose`, 2 RT ping-pong. **Jebakan:** butuh frame berurutan; seek= ghost salah; damp→1 jejak panjang.
- `tsl/display/AnaglyphPassNode.js` (550 baris) — Stereo anaglyph matriks warna per algoritma/mode. **API:** `anaglyphPass(scene,camera)`, `eyeSep/planeDistance`, enum `AnaglyphAlgorithm/AnaglyphColorMode`. **Jebakan:** render scene 2×; dispose warisan StereoComposite.
- `tsl/display/BilateralBlurNode.js` (377 baris) — Blur bilateral 2 pass jaga tepi. **API:** `bilateralBlur(node,dir,sigma=4,sigmaColor=0.1)`, `resolutionScale/dispose`. **Jebakan:** sigma besar mahal; sigmaColor salah tepi bocor/noise tetap.
- `tsl/display/BleachBypass.js` (33 baris) — Bleach bypass Fn murni. **API:** `bleach(color,opacity=1)`. **Jebakan:** tanpa RT, portabel; konsisten pra/pasca tonemap, jangan dua kali.
- `tsl/display/BloomNode.js` (599 baris) — Bloom mip-chain high-pass+blur 5 mip+komposit tint. **API:** `bloom(node,strength=1,radius=0,threshold=0)`, `smoothWidth/bloomTintColors/setResolutionScale/dispose`. **Jebakan:** hasil DITAMBAH ke scene; threshold ruang HDR pra-tonemap; banyak RT wajib dispose.
- `tsl/display/CRT.js` (150 baris) — Fn CRT: barrel/mask/bleeding/scanlines/vignette. **API:** `barrelUV/barrelMask/colorBleeding/scanlines/vignette`. **Jebakan:** barrelUV untuk sample tekstur; scanlines speed pakai waktu.
- `tsl/display/ChromaticAberrationNode.js` (163 baris) — Aberasi kromatik radial. **API:** `chromaticAberration(node,strength,center,scale)` setup saja. **Jebakan:** tanpa RT; kuat=fringing kasar.
- `tsl/display/DenoiseNode.js` (354 baris) — Denoise depth+normal utk AO/SSGI. **API:** `denoise(node,depth,normal,camera)`, `lumaPhi/depthPhi/normalPhi/radius/dispose`. **Jebakan:** overhead nyata, opsionalkan; butuh MRT benar.
- `tsl/display/DepthOfFieldNode.js` (572 baris) — DOF bokeh CoC viewZ blur near/far. **API:** `dof(node,viewZ,focus=1,focal=1,bokeh=1)`, `setSize/dispose`. **Jebakan:** viewZ bukan depth 0..1; satuan dunia; halo tepi fokus.
- `tsl/display/DotScreenNode.js` (104 baris) — Dot-screen/halftone. **API:** `dotScreen(node,angle=1.57,scale=1)`. **Jebakan:** scale terkait resolusi.
- `tsl/display/FSR1Node.js` (481 baris) — FSR1 EASU upscale+RCAS sharpen. **API:** `fsr1(node,sharpness=0.2,denoise=false)`, `setSize/dispose`. **Jebakan:** input harus < output; sharpen berlebih ringing.
- `tsl/display/FXAANode.js` (357 baris) — FXAA satu pass. **API:** `fxaa(node)`. **Jebakan:** wajib input sRGB (tonemap SEBELUM, kebalikan SMAA); kaburkan teks.
- `tsl/display/FilmNode.js` (101 baris) — Film grain rand(uv+time). **API:** `film(node,intensity,uvNode)` nodeProxy. **Jebakan:** grain per frame; deterministik/seek kendalikan time; intensity null=penuh.
- `tsl/display/GTAONode.js` (727 baris) — Ground Truth AO horizon-march depth+normal, opsi temporal. **API:** `ao(depth,normal,camera)`, `radius/thickness/samples/useTemporalFiltering/resolutionScale/dispose`. **Jebakan:** butuh pre-pass MRT; AO DIKALI scene; berat di software render — bake lebih realistis.
- `tsl/display/GaussianBlurNode.js` (412 baris) — Blur Gaussian separable H/V, opsi premultiplied. **API:** `gaussianBlur(node,dir,sigma=4,options)`, `premultipliedGaussianBlur`, `dispose`. **Jebakan:** dir null=2 pass; premultiplied cegah halo hitam alpha.
- `tsl/display/GodraysNode.js` (604 baris) — Godrays raymarch depth thd cahaya+shadow cam. **API:** `godrays(depth,camera,light)`, `raymarchSteps/density/resolutionScale/dispose`. **Jebakan:** perlu bilateral+depthAwareBlend sesudah; shadow camera valid wajib.
- `tsl/display/ImportanceSampledEnvironment.js` (564 baris) — Importance sampling env HDR CDF+MIS utk SSR. **API:** internal `EnvMapCDFGenerator/ImportanceSampledEnvironment.updateFrom/dispose`, tanpa ekspor publik. **Jebakan:** precompute CPU; ganti env bangun ulang.
- `tsl/display/LensflareNode.js` (282 baris) — Lens flare ghost+halo dari bloom. **API:** `lensflare(bloomNode,params)`, `ghostSamples/ghostSpacing/dispose`. **Jebakan:** input bloom bukan scene; sumber terang gerak=flare lompat.
- `tsl/display/Lut3DNode.js` (109 baris) — Terapkan LUT 3D intensitas blend (pasangan GPU LUTMath). **API:** `lut3D(node,lut,size,intensity)` setup saja, geser setengah piksel. **Jebakan:** Data3DTexture size³; ruang warna input=saat LUT dibuat (biasanya pasca renderOutput); size salah warna geser.
- `tsl/display/MotionBlur.js` (33 baris) — Motion blur velocity buffer Fn. **API:** `motionBlur(input,velocity,numSamples=16)`. **Jebakan:** butuh velocity MRT; 17 tap/piksel; transparan tak blur.
- `tsl/display/OITPassNode.js` (341 baris) — OIT weighted-blended 2 target akumulasi. **API:** `oitPass(scene,camera,options)`, `weightNode/dispose/isOITCapable`. **Jebakan:** ambil alih renderObjectFunction; aproksimasi bukan sortir benar.
- `tsl/display/OutlineNode.js` (916 baris) — Outline objek terpilih mask+depth+tepi+glow. **API:** `outline(scene,camera,params)`, `selectedObjects/edgeThickness/edgeGlow/dispose`. **Jebakan:** render scene berkali-kali mahal; update seleksi/cache.
- `tsl/display/ParallaxBarrierPassNode.js` (90 baris) — Stereo parallax barrier anyam kolom. **API:** `parallaxBarrierPass(scene,camera)`. **Jebakan:** tergantung panel; layar biasa bergaris.
- `tsl/display/PixelationPassNode.js` (227 baris) — Pixel-art resolusi rendah+tepi normal/depth. **API:** `pixelationPass(scene,camera,pixelSize=6,normalEdge=0.3,depthEdge=0.4)`. **Jebakan:** MRT; tanpa dispose eksplisit.
- `tsl/display/RGBShiftNode.js` (96 baris) — Geser RGB glitch. **API:** `rgbShift(node,amount=0.005,angle=0)`. **Jebakan:** amount UV, relatif resolusi.
- `tsl/display/RecurrentDenoiseNode.js` (812 baris) — Denoise temporal rekuren panduan depth/normal/roughness/diffuse. **API:** `recurrentDenoise(input,camera,options)`, `mode/accumulate/maxFrames/*Phi/dispose`. **Jebakan:** reset akumulasi saat cut; kompleks, uji A/B dulu.
- `tsl/display/RetroPassNode.js` (263 baris) — Retro PS1 vertex snap+affine texture. **API:** `retroPass(scene,camera,options)`, `affineDistortion/filterTextures/dispose`. **Jebakan:** timpa material scene (cache); material kustom bisa lolos.
- `tsl/display/SMAANode.js` (729 baris) — SMAA 1x medium tepi/bobot/blend. **API:** `smaa(node)`, `getTextureNode/setSize/dispose`. **Jebakan:** SEBELUM sRGB (kebalikan FXAA); 3 RT, >FXAA mahal.
- `tsl/display/SSAAPassNode.js` (344 baris) — SSAA brute-force render N× jitter akumulasi. **API:** `ssaaPass(scene,camera)`, `sampleLevel/unbiased/dispose`. **Jebakan:** termahal; CPU hanya supersampling offline terbatas.
- `tsl/display/SSAONode.js` (422 baris) — SSAO cepat Vogel+blur depth-aware. **API:** `ssao(depth,normal,camera)`, `radius/intensity/bias/samples/blurEnabled/dispose`. **Jebakan:** bias salah acne/halo; di bawah GTAO kualitas+biaya.
- `tsl/display/SSGINode.js` (698 baris) — Screen-space GI+AO slice/step. **API:** `ssgi(beauty,depth,normal,camera)`, `getAONode/getGINode/sliceCount/stepCount/dispose`. **Jebakan:** hanya yg terlihat layar; butuh denoise/temporal; sangat berat software.
- `tsl/display/SSRNode.js` (1.430 baris) — SSR stokastik+blur+env importance+riwayat; terbesar display. **API:** `ssr(color,depth,normal,options)`, `setHistory/setEnvMap/getTextureNode/dispose`, knob maxDistance/thickness/quality/roughness/metalness. **Jebakan:** butuh G-buffer lengkap+velocity; luar layar jatuh env; adopsi hanya pipeline MRT penuh.
- `tsl/display/SSSNode.js` (479 baris) — Contact shadows raymarch depth. **API:** `sss(depth,camera,mainLight)`, `maxDistance/thickness/shadowIntensity/quality/dispose`. **Jebakan:** pelengkap shadow map bukan pengganti.
- `tsl/display/Sepia.js` (24 baris) — Sepia matriks Fn. **API:** `sepia(color)`. **Jebakan:** tanpa intensitas, blend sendiri.
- `tsl/display/Shape.js` (29 baris) — Mask lingkaran radial. **API:** `circle(scale=1,softness=0.5,coord=uv())`. **Jebakan:** UV persegi; 16:9 jadi elips tanpa koreksi aspect.
- `tsl/display/SharpenNode.js` (284 baris) — Sharpen RCAS adaptif. **API:** `sharpen(node,sharpness=0.2,denoise=false)`, `dispose`. **Jebakan:** pasca upscale/AA; berlebih ringing.
- `tsl/display/SobelOperatorNode.js` (168 baris) — Deteksi tepi Sobel. **API:** `sobel(node)`. **Jebakan:** pasca tonemap+konversi; output tepi bukan gambar akhir.
- `tsl/display/StereoCompositePassNode.js` (190 baris) — Basis abstrak stereo gabung L/R. **API:** `extends PassNode`, `stereo/updateStereoCamera/setSize/dispose`, tanpa ekspor publik. **Jebakan:** jangan instansiasi langsung; subclass sediakan `_material`.
- `tsl/display/StereoPassNode.js` (117 baris) — Stereo side-by-side StereoCamera. **API:** `stereoPass(scene,camera)`. **Jebakan:** render 2×; tanpa dispose eksplisit.
- `tsl/display/TAAUNode.js` (700 baris) — TAA+upscale temporal buffer rendah→penuh. **API:** `taau(beauty,depth,velocity,camera)`, `setViewOffset/dispose`. **Jebakan:** input < drawing buffer; MSAA mati; reset saat cut.
- `tsl/display/TRAANode.js` (609 baris) — Temporal reprojection AA penuh history clipping. **API:** `traa(beauty,depth,velocity,camera)`, knob depthThreshold/maxVelocityLength, `dispose`. **Jebakan:** MSAA wajib mati; ghost disoklusi; kamera jitter Halton.
- `tsl/display/TemporalReprojectNode.js` (1.024 baris) — Reproyeksi temporal umum efek stokastik seed+resolve hit-point. **API:** `temporalReproject(beauty,depth,normal,velocity,camera,options)`, `setHistoryTexture/dispose`. **Jebakan:** infrastruktur bukan efek jadi; riwayat salah=smearing.
- `tsl/display/TransitionNode.js` (141 baris) — Transisi dua tekstur mix+threshold. **API:** `transition(texA,texB,mixTex,mixRatio,threshold,useTexture)`. **Jebakan:** animasikan mixRatio sendiri; CPU kita ffmpeg xfade lebih sederhana.
- `tsl/display/boxBlur.js` (65 baris) — Box blur Fn kernel kecil. **API:** `boxBlur(textureNode,options)`. **Jebakan:** kernel besar artefak kotak.
- `tsl/display/depthAwareBlend.js` (80 baris) — Blend depth-aware Poisson anti bocor siluet. **API:** `depthAwareBlend(base,blend,depth,camera,options)`. **Jebakan:** butuh depth+camera linearisasi.
- `tsl/display/depthAwareBlur.js` (63 baris) — Blur separable 5-tap tolak beda kedalaman. **API:** `depthAwareBlur(input,depth,dir,camera,sharpness=2,radius=1)`. **Jebakan:** panggil H+V; sharpness satuan viewZ.
- `tsl/display/hashBlur.js` (55 baris) — Blur hash sampel acak rata-rata. **API:** `hashBlur(textureNode,bluramount=0.1,options)`. **Jebakan:** grain khas; sampel=biaya.
- `tsl/display/lensDirt.js` (30 baris) — Lens dirt dimunculkan luminance blur. **API:** `lensDirt(blurredLum,dirtTex,intensity=1)`. **Jebakan:** input scene mentah=dirt selalu terlihat.
- `tsl/display/radialBlur.js` (68 baris) — Blur radial pusat light-shaft palsu. **API:** `radialBlur(textureNode,options)`. **Jebakan:** pusat efektif di dalam frame; sampel mahal.

### tsl/lighting/ (+data/) — 8 file, 1.974 baris

- `tsl/lighting/ClusteredLightsNode.js` (994 baris) — Forward+ clustered: tile XY×slice Z, daftar point/spot per cluster, culling compute. **API:** `clusteredLights(maxLights=1024,tileSize=32,zSlices=24,maxPerCluster=64)`, `setLights/setupLights/dispose/customCacheKey`. **Jebakan:** WebGPU compute (fallback WebGL terbatas); lampu sedikit=overhead; cluster penuh potong lampu diam-diam.
- `tsl/lighting/DynamicLightsNode.js` (201 baris) — Batch lampu analitik uniform array+loop, ubah jumlah tanpa recompile; tak didukung/shadow/projected spot jalur per-lampu. **API:** `dynamicLights(options)`, batas maxDirectional/Point/Spot/Hemisphere, `setLights/customCacheKey`. **Jebakan:** lewat max tak masuk batch; shadow tak di-batch.
- `tsl/lighting/LightProbeGridNode.js` (183 baris) — Irradiance probe grid SH L2 atlas 3D 7 sub-volume+padding. **API:** `LightProbeGridNode(light)`, `lightProbeGridIrradiance`, `ATLAS_PADDING`, `update/setup`. **Jebakan:** layout atlas harus persis; padding salah bleeding; konsep bake relevan runtime WebGPU.
- `tsl/lighting/data/AmbientLightDataNode.js` (67 baris) — Data batch lampu ambient DynamicLightsNode: kemas warna/arah/posisi/cutoff/decay/cone uniform array. **API:** tanpa ekspor publik; `setLights/update/setup/isCacheable`. **Jebakan:** internal update per-frame; spot terproyeksi dikecualikan.
- `tsl/lighting/data/DirectionalLightDataNode.js` (117 baris) — Data batch lampu directional DynamicLightsNode: kemas warna/arah/posisi/cutoff/decay/cone uniform array. **API:** tanpa ekspor publik; `setLights/update/setup/isCacheable`, `maxCount=8`. **Jebakan:** internal update per-frame; spot terproyeksi dikecualikan.
- `tsl/lighting/data/HemisphereLightDataNode.js` (105 baris) — Data batch lampu hemisphere DynamicLightsNode: kemas warna/arah/posisi/cutoff/decay/cone uniform array. **API:** tanpa ekspor publik; `setLights/update/setup/isCacheable`, `maxCount=4`. **Jebakan:** internal update per-frame; spot terproyeksi dikecualikan.
- `tsl/lighting/data/PointLightDataNode.js` (140 baris) — Data batch lampu point DynamicLightsNode: kemas warna/arah/posisi/cutoff/decay/cone uniform array. **API:** tanpa ekspor publik; `setLights/update/setup/isCacheable`, `maxCount=16`. **Jebakan:** internal update per-frame; spot terproyeksi dikecualikan.
- `tsl/lighting/data/SpotLightDataNode.js` (167 baris) — Data batch lampu spot sederhana DynamicLightsNode: kemas warna/arah/posisi/cutoff/decay/cone uniform array. **API:** tanpa ekspor publik; `setLights/update/setup/isCacheable`, `maxCount=16`. **Jebakan:** internal update per-frame; spot terproyeksi dikecualikan.

### tsl/math/ — 3 file, 303 baris

- `tsl/math/Bayer.js` (84 baris) — Dither Bayer tekstur 16×16 base64 + dither 4×4 pra-kuantisasi. **API:** `bayer16(uv)`, `bayerDither(color,steps=32)`. **Jebakan:** tekstur async ImageBitmap (frame awal kosong); bayerDither aproksimasi bukan Bayer sejati; anti-banding gradien horor.
- `tsl/math/curlNoise.js` (107 baris) — Simplex 3D+curl noise aliran. **API:** `permute/snoise/snoiseVec3/curlNoise(p)`. **Jebakan:** mahal per piksel; vertex/bake asap-api.
- `tsl/math/voronoiNoise.js` (112 baris) — Voronoi 2D/3D hash animasi waktu. **API:** `hash2d/voronoi2d/hash3d/voronoi3d`. **Jebakan:** pola ulang skala besar; retak/sel prosedural.

### tsl/shadows/ — 2 file, 754 baris

- `tsl/shadows/TileShadowNode.js` (542 baris) — Tiled shadow map tile lampu+kamera sendiri scene besar. **API:** `new TileShadowNode()`, `generateTiles/updateLightDirection/updateShadow/setup/dispose`, `config/shadowSize`. **Jebakan:** tanpa VSM; gandakan lampu internal sinkron transform wajib; dispose internal.
- `tsl/shadows/TileShadowNodeHelper.js` (212 baris) — Helper debug tile+CameraHelper. **API:** `new TileShadowNodeHelper(node)`, `init/update/dispose`. **Jebakan:** debug saja tambah draw; update pasca tile berubah.

### tsl/utils/ — 6 file, 722 baris

- `tsl/utils/GroundedSkybox.js` (62 baris) — Normal proyeksi ground skybox/env TSL. **API:** `getGroundProjectedNormal(radius,height)`. **Jebakan:** radius memuat kamera; height tinggi kamera foto env.
- `tsl/utils/RNoise.js` (51 baris) — Noise R² analitik tanpa tekstur jitter stokastik. **API:** `bindAnalyticNoise(resolution,seed=0)`. **Jebakan:** indeks>0 geser tile periode 64; seed/resolusi konsisten antar pass.
- `tsl/utils/Raymarching.js` (70 baris) — Raymarch box satuan slab+Loop callback. **API:** `RaymarchingBox(steps,callback({positionRay,stepSize}))`. **Jebakan:** discard tak kena box; steps=biaya; ruang objek −0.5..0.5.
- `tsl/utils/SoftParticles.js` (53 baris) — Opacity soft particle fade thd kedalaman scene. **API:** `softParticles({opacity,distance=1,contrast=2,viewportDepth})`→`opacityNode`. **Jebakan:** butuh viewport depth opaque; distance satuan dunia; asap/kabut horor.
- `tsl/utils/SpecularHelpers.js` (302 baris) — BRDF mikrofaset murni: GTR/Smith/Fresnel/VNDF GGX/equirect PDF/MIS. **API:** `D_GTR/SmithG/GeometryTerm/F_Schlick/ggxReflectionSample/equirectUvToDir/equirectDirPdf/misPowerHeuristic`, `ENV_RAY_LENGTH`. **Jebakan:** konvensi roughness/alpha harus persis atau energi salah.
- `tsl/utils/TAAUtils.js` (184 baris) — Util temporal clip AABB/flicker/depth kini-lalu/Halton. **API:** `clipAABB/flickerReduction/sampleCurrentDepth/samplePreviousDepth/computeHaltonOffsets`. **Jebakan:** near/far benar wajib; Halton deterministik bagus offline.

## Verifikasi akhir

- inspector: 41 file, 20.805 baris
- tsl: 69 file, 21.682 baris
- Addons.js: 1 file, 303 baris
- **Total: 111 file, 42.790 baris** — target 111 file / 42.790 baris, **selisih 0 file / 0 baris**.
- Verifikasi find/wc: `find inspector tsl -type f | wc -l` = 110; `wc -l` gabungannya 42.487; + `wc -l Addons.js` 303 = 42.790. Entri catatan = 111 (assert kunci catatan == daftar file).

