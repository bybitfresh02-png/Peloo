# Batch 13 — src/nodes (GitHub mrdoob/three.js, branch dev): garis besar terstruktur

Tanggal baca: 2026-12-21. Metode: hanya `browser.open` halaman tree/blob GitHub.
Tidak ada clone/instal/menjalankan script repo. Pelengkap peta: katalog lokal
`~/workspace/threejs-bedah/katalog.json` (220 file `src/nodes/`), dilabeli jelas
sebagai katalog lokal di mana dipakai — bukan klaim isi dev hari ini.

## Kejujuran cakupan / 429 / terpotong

- **Folder root `src/nodes/` terbaca penuh di GitHub**: 17 subfolder + 2 file root
  (`Nodes.js`, `TSL.js`). Tidak ada folder `materials/` di nodes (yang ada
  `materialx/`); material node tinggal di `src/materials/nodes/` (di luar batch ini,
  terlihat dari import NodeBuilder).
- **Subfolder terbaca penuh di GitHub** (daftar nama file): `accessors`, `core`,
  `display`, `fog`, `geometry`, `lighting`, `math`, `pmrem`, `procedural`,
  `shapes`, `tsl`, `utils`.
- **`functions/` terpotong crawler**: halaman hanya menampilkan
  `VolumetricLightingModel.js`. Isi folder ini di bawah = katalog lokal.
- **429 (rate-limit layanan browser), tidak diulang/dipaksa**: tree `code/`,
  `gpgpu/`, `materialx/`, `parsers/`, dan blob `src/nodes/TSL.js`. Untuk folder itu
  yang ditulis adalah katalog lokal, bukan verifikasi dev.
- **File kunci**:
  | File | Status GitHub | Catatan |
  |---|---|---|
  | `core/Node.js` | **terpotong** | gutter berhenti ±1000 baris sumber, di tengah `setup()`; bagian `build()/generate()/analyze()` sesudahnya tidak terbaca |
  | `core/NodeBuilder.js` | **terpotong** | gutter ±1000; terbaca: helper awal + seluruh konstruktor + metode awal sampai `buildUpdateNodes()` (terpotong di tengahnya); `build()` utama tidak terbaca |
  | `tsl/TSLBase.js` | **penuh** (36 baris) | murni re-export |
  | `core/NodeFrame.js` | **penuh** (333 baris) | |
  | `display/ToneMappingNode.js` | **penuh** (147 baris) | ada di dev, sesuai dugaan tugas |

## Peta folder

Jumlah file: kolom GitHub = terhitung dari halaman tree dev 2026-12-21;
kolom katalog = katalog lokal (220 file). Selisih = dev sudah bergerak dari katalog.

| Folder | GitHub dev | Katalog lokal | Isi / peran (garis besar dari nama file + file yang dibaca) |
|---|---:|---:|---|
| (root) | 2 | 2 | `Nodes.js`, `TSL.js` — entry/barrel (isi tidak terbaca, 429 untuk TSL.js) |
| `accessors/` | 45 | 44 | Sumber data shader: `Position`, `Normal`, `Tangent`, `UV`, `Camera`, `ModelNode`, texture (`TextureNode`, `CubeTextureNode`, `Texture3DNode`), `Instance`, `Skinning`, `Morph`, `Batch`, storage (`StorageBufferNode`, `StorageTextureNode`), referensi (`ReferenceNode`, `MaterialReferenceNode`, `RendererReferenceNode`, `Object3DNode`), `Lights`, `ClippingNode`, `VelocityNode` |
| `code/` | 429 | 4 | Node kode mentah/fungsi: `CodeNode`, `ExpressionNode`, `FunctionNode`, `FunctionCallNode` (katalog) |
| `core/` | 43 | 42 | Mesin node: `Node`, `NodeBuilder`, `NodeFrame`, `NodeCache`, `UniformNode`, `VaryingNode`, `VarNode`, `ConstNode`, `AttributeNode`, `StackNode`, `StructNode/Type`, `ContextNode`, `MRTNode`, `LightingModel`, `constants`, parser (`NodeParser`, `NodeFunction`) |
| `display/` | 19 | 18 | Output layar: `ToneMappingNode/Functions`, `ColorSpaceNode/Functions`, `ColorAdjustment`, `NormalMapNode`, `BumpMapNode`, `PassNode`, `RenderOutputNode`, `ScreenNode`, viewport texture/depth, `BlendModes`, `ToonOutlinePassNode` |
| `fog/` | 1 | 1 | `Fog.js` |
| `functions/` | terpotong | 24 | Model pencahayaan + BSDF: root 6 (`Basic/Phong/Physical/Toon/VolumetricLightingModel`, `ShadowMaskModel`), `BSDF/` 13 (`BRDF_GGX`, `D_GGX`, `F_Schlick`, `LTC`, …), `material/` 5 (roughness, parallax normal, SH irradiance) — rincian katalog lokal |
| `geometry/` | 1 | 1 | `RangeNode.js` |
| `gpgpu/` | 429 | 6 | Compute: `ComputeNode`, `AtomicFunctionNode`, `BarrierNode`, `ComputeBuiltinNode`, `SubgroupFunctionNode`, `WorkgroupInfoNode` (katalog) |
| `lighting/` | 23 | 23 | Node per jenis lampu (`Directional/Point/Spot/RectArea/Hemisphere/Ambient/IESSpot/Projector`), shadow (`ShadowNode`, `ShadowFilterNode`, `PointShadowNode`), environment/IBL (`EnvironmentNode`, `IrradianceNode`, `LightProbeNode`), `AONode`, `LightsNode` (pengumpul) |
| `materialx/` | 429 | 5 | Jembatan MaterialX: `MaterialXCore/Nodes/Color/ColorTransform/Noise` (katalog) |
| `math/` | 11 | 11 | `MathNode` (abs/floor/…), `OperatorNode` (.add/.sub/…), `ConditionalNode`, `Hash`, `TriNoise3D`, bit/pack (`BitcastNode`, `PackFloatNode`, …) |
| `parsers/` | 429 | 2 | `GLSLNodeParser`, `GLSLNodeFunction` (katalog) — parse GLSL jadi node function |
| `pmrem/` | 2 | 2 | `PMREMNode`, `PMREMUtils` |
| `procedural/` | 1 | 1 | `Checker.js` |
| `shapes/` | 1 | 1 | `Shapes.js` |
| `tsl/` | 2 | 2 | `TSLBase.js` (re-export, dibaca penuh), `TSLCore.js` (inti sintaks; tidak dibaca isinya di batch ini) |
| `utils/` | 32 | 31 | Util graph: `LoopNode`, `JoinNode/SplitNode`, `ConvertNode`, `MemberNode`, `Remap`, `Timer`, `Oscillators`, `Packing`, `ReflectorNode`, `RTTNode`, `TriplanarTextures`, `EquirectUV`, `MatcapUV`, `Discard`, `DebugNode`, post-processing utils |

Selisih dev vs katalog yang terlihat langsung dari halaman tree:
`core/` +`DeferredNode.js`; `display/` +`DitherFunctions.js`;
`accessors/` +`LODTransition.js`, +`StorageStructNode.js`, −`ReferenceElementNode.js`;
`utils/` +`BackgroundBlurNode.js`, +`CubeTextureBicubic.js`, −`StorageArrayElementNode.js`.
Folder lain yang terbaca penuh: jumlah sama dengan katalog.
Perkiraan total dev ≈ 224 file (183 terverifikasi dari tree + 41 katalog untuk
folder 429/terpotong) — **perkiraan, bukan angka terverifikasi**.

Daftar lengkap 220 file katalog lokal ada di Lampiran di akhir file ini.

## Cara kerja: Node → NodeBuilder → shader

### Node (`core/Node.js`, terpotong ±1000 baris)

- Kelas dasar semua node, extends `EventDispatcher`. Konstruktor hanya menyimpan
  metadata, bukan nilai shader: `nodeType` (tipe hasil, mis. `float`/`vec3`),
  tiga jenis update (`updateType`, `updateBeforeType`, `updateAfterType`, default
  `NodeUpdateType.NONE`), `version` (naik saat `needsUpdate = true`), `name`,
  `global` (dideklarasikan sekali, contoh `AttributeNode`), `parents`,
  `assignable`, `isNode`, `id` unik, `stackTrace` opsional (debug).
- Anak node ditemukan **reflektif**: `_getChildren()` memindai properti publik
  (bukan `_`-prefixed) yang `isNode`, termasuk di dalam array dan plain object.
  Konsekuensi: cukup simpan node anak sebagai properti publik, graph terbentuk
  sendiri; properti privat tidak ikut graph. `traverse()` anti-siklus via `Set`.
- Identitas/cache: `getCacheKey()` = hash dari (nama properti anak tanpa sufiks
  4 karakter + cache key anak) digabung `customCacheKey()` (default `id`).
  `getHash()` default `id`; subclass menimpa agar node setara berbagi satu build
  (contoh di komentar: `attribute('uv')` dipakai berkali-kali hanya dibangun sekali;
  juga menangani override context). `ToneMappingNode` menimpa `customCacheKey()`
  dengan hash tipe tone mapping-nya — pola yang sama untuk node berparameter non-node.
- Tipe: `getNodeType(builder, output)` di-cache per builder (`nodeData.type` /
  `typeFromOutput`); `generateNodeType()` default meneruskan tipe `outputNode`
  hasil setup, atau `nodeType` sendiri.
- Assignable/variabel: node yang di-assign (`.assign()`) atau dipaksa deklarasi
  (`forceDeclaration`, mis. nilai tak-cacheable di dalam loop) digenerate sebagai
  variabel bernama di posisi stack-nya (`_buildVariable`/`_declareVariable` lewat
  `builder.generateVarStatement/generateLetStatement`), bukan ekspresi inline.
  `_checkFlowBlock/_setFlowBlock` menjaga nilai hasil generate hanya dipakai ulang
  di blok flow tempat ia terlihat (scope `if`/loop) — ini yang mencegah
  use-before-declare di shader hasil generate.
- Dead code & cache snippet: `isDeadCode()` default false (node bisa punya side
  effect), `isCacheable()` default true; keduanya bisa ditimpa subclass.
- Update runtime: `onUpdate/onFrameUpdate/onRenderUpdate/onObjectUpdate` memasang
  callback + tipe update; `onReference/updateReference(state)` untuk node yang
  menunjuk objek lain (material dsb.) yang referensinya berubah per konteks.
- `setup(builder)` (awal terbaca, ekor terpotong): tahap pertama build; subclass
  menyiapkan dan **mengembalikan output node**; default mendaftarkan anak sebagai
  `node0, node1, …` di node properties builder. Tahap berikutnya
  (`analyze`/`generate`, dan `build()` yang mengorkestrasi) ada di bagian file yang
  terpotong — keberadaannya terkonfirmasi dari `_parentBuildStage`
  (`analyze→setup`, `generate→analyze`) dan tipe `buildStage` di NodeBuilder,
  tapi detail implementasinya **tidak terverifikasi di batch ini**.

### NodeBuilder (`core/NodeBuilder.js`, terpotong ±1000 baris)

- "Base class for builders which generate a shader program based on a 3D object
  and its node material definition." Konstruktor `(object, renderer, parser)`;
  mengambil `material`/`geometry` dari object. Subclass per backend (WebGPU/GLSL)
  ada di `src/renderers/` (di luar batch ini) — builder ini netral backend:
  ia mengumpulkan struktur, subclass yang mencetak sintaks WGSL/GLSL
  (`generateVarStatement` dsb. dipanggil dari Node).
- State yang dikumpulkan selama build, per shader stage
  (`vertex`/`fragment`/`compute`): `flowNodes`/`flowCode`, `uniforms`, `structs`,
  `bindings`/`bindingsIndexes`/`bindGroups` (bind group gaya WebGPU, diurutkan
  `sortBindingGroups()` menurut `groupNode.order`), `attributes`,
  `bufferAttributes`, `varyings`, `codes` (kode native), `vars`/`globalVars`,
  `declarations`, hasil akhir `vertexShader`/`fragmentShader`/`computeShader`.
- Registry node: `nodes` (Set), `sequentialNodes` (urutan updateBefore/After),
  `updateNodes`/`updateBeforeNodes`/`updateAfterNodes` (diisi `buildUpdateNodes()`,
  melewati dead code), `hashNodes` (dedupe via `addNode` + `node.getHash(this)`).
- Konteks build: `context` (awal `{ material }`, diperluas pemanggil — mis.
  `builder.context.color` yang dipakai ToneMappingNode, `overrideNodes`,
  `nodeLoop`, `nodeBlock`), `lightsNode`, `environmentNode`, `fogNode`,
  `clippingContext`, `scene`, `camera`, `compute`.
- Mesin flow/stack: `stack`/`stacks`/`activeStacks` (hierarki blok kode,
  `StackNode`), `flow = { code }` (kode yang sedang ditulis), `flowBlock`
  (blok generate saat ini, berantai ke parent), `chaining` (deteksi rekursi graph),
  `subBuildLayers`/`subBuildFn`/`fnCall` (sub-build fungsi TSL `Fn`),
  `cache`/`globalCache` (`NodeCache`), `flowsData` WeakMap.
- Data per node per stage disimpan terpisah dari node-nya (`NodeData` internal:
  `properties`, `type`, `usageCount/read/write`, `stack`, `snippet`,
  `propertyName`, `assign`, `forceDeclaration`, `uniform`, `subBuilds`, …) —
  jadi satu graph node yang sama bisa dibangun ulang untuk material/stage lain
  tanpa mengotori node. Usage count inilah yang menentukan snippet di-cache
  sebagai variabel temp atau di-inline.
- Helper awal file menunjukkan keseriusan soal fungsi TSL ber-layout: cache
  `FunctionNode` per WeakMap, fungsi yang menyentuh uniform tidak boleh berbagi
  kode antar-builder, parameter tekstur layout dibuatkan node tekstur dummy
  (`texture(new Texture(), uv())` dsb.) agar kode fungsi terdefinisi tanpa
  tekstur asli. Juga `objectSpecific`: build yang menanam data object tertentu
  tidak di-cache renderer untuk object lain.
- Yang **tidak** terbaca (terpotong): `build()` utama, `buildFunctionNode`,
  generate deklarasi, `format()` konversi tipe, `getVarFromNode`, dsb.
  Garis besar tahapnya dari field yang terbaca: `buildStage: 'setup'|'analyze'|'generate'`,
  `shaderStage: 'vertex'|'fragment'|'compute'|'any'`, import `defaultBuildStages`
  dan `shaderStages` dari `core/constants.js`.

### NodeFrame (`core/NodeFrame.js`, penuh 333 baris)

- Penjadwal update runtime: `time`, `deltaTime`, `frameId`, `renderId`, plus
  referensi konteks saat ini (`renderer`, `material`, `camera`, `object`, `scene`,
  `compute`) yang dibaca node saat update.
- `updateBeforeNode/updateNode/updateAfterNode` menghormati tipe update node:
  `FRAME` = sekali per frame, `RENDER` = sekali per render call, `OBJECT` =
  setiap object. Dedupe via WeakMap per node-referensi (`updateReference(this)`)
  yang menyimpan `frameId/renderId` terakhir. Detail halus: `updateBefore`
  menandai dulu lalu membatalkan tanda bila callback mengembalikan `false`
  (boleh dicoba lagi), sedangkan `update/updateAfter` menandai hanya bila
  callback tidak mengembalikan `false`.
- `update(deltaTime?)`: `frameId++`, delta dari argumen atau `performance.now()`.
  Untuk render offline deterministik, delta **harus** disuplai eksplisit —
  jalur default-nya jam dinding.

### TSL (`tsl/TSLBase.js` penuh; `TSLCore.js` tidak dibaca)

- TSLBase bukan implementasi, melainkan **barrel re-export dengan side-effect**:
  komentarnya sendiri: "Non-PURE exports list, side-effects are required here."
  Mengimpornya memasang method chaining ke Node (`.add()`, `.assign()`, `.var()`,
  `.context()`, `.call()`, `.remap()`, `.isolate()`, `.bypass()`, `.compute()`,
  `.toAttribute()`, `.toColorSpace()`, `.renderOutput()`, …) dan mengekspor
  fungsi pembuat node (`float/vec2/vec3/vec4/mat3/mat4`, `Fn`, `If`, `uniform`,
  `varying`, `array`, `property`, `expression`, `Discard/Return`, `debug`, …).
- Inti sintaks (`nodeObject`, `nodeProxy`, `Fn`, `If`, `element`, stack saat ini
  `getCurrentStack/setCurrentStack` yang diimpor NodeBuilder) ada di `TSLCore.js`
  — belum dibaca isinya, jadi mekanisme proxy/chaining persisnya belum terverifikasi
  di batch ini. Pola pemakaiannya terlihat di ToneMappingNode:
  `addMethodChaining('toneMapping', (color, mapping, exposure) => …)` dan
  `nodeObject(exposure)` membungkus nilai biasa jadi node.
- `addNodeElement()` sudah dihapus demi tree-shaking (sekarang hanya `warn`):
  ekstensi TSL dilakukan lewat import modul node-nya, bukan registrasi global.
- Catatan kecil: komentar TSLBase menyebut `.toToneMapping()`, tetapi
  ToneMappingNode mendaftarkan chaining bernama `'toneMapping'` — komentar barrel
  tidak selalu sinkron dengan implementasi.

### ToneMappingNode (`display/ToneMappingNode.js`, penuh) — contoh node utuh

- `super('vec3')`, simpan `_toneMapping` (privat, tidak ikut graph anak),
  `exposureNode` (default `toneMappingExposure` = `rendererReference('toneMappingExposure','float')`,
  jadi exposure mengikuti renderer), `colorNode` (boleh null).
- `setup(builder)`: warna dari `colorNode || builder.context.color`;
  `NoToneMapping` → kembalikan warna apa adanya (node hilang dari graph);
  selain itu minta fungsi ke `builder.renderer.library.getToneMappingFunction(toneMapping)`
  lalu `vec4(fn(color.rgb, exposure), color.a)`; konfigurasi tak didukung →
  `error(...)` dan warna diteruskan. Jadi node ini tidak menulis GLSL/WGSL sendiri:
  ia **menyusun node lain** di setup, dan kurva tone mapping-nya milik library
  renderer. Ini pola umum nodes/: setup = komposisi graph, generate = cetak kode.

## Relevansi & batas untuk pipeline render headless CPU WebGL kita

Konteks kita: render film Three.js headless di VM CPU-only (software rendering),
WebGLRenderer klasik + material/shader chunk biasa, ekspor frame deterministik.

Relevan / bisa dipinjam idenya:

1. **Nodes/TSL adalah jalur WebGPURenderer, bukan WebGLRenderer klasik.**
   NodeBuilder menghasilkan shader + bind group untuk renderer node
   (`src/renderers/common`, WebGPU, dan fallback WebGL-nya). Mengadopsinya berarti
   mengganti renderer, bukan menambal material yang ada. Di CPU software-rendering,
   WebGPU praktis tidak tersedia; fallback-nya tetap butuh konteks WebGL2 dan
   membawa seluruh mesin builder — biaya compile shader per material naik,
   bukan turun. Untuk pipeline kita sekarang: **jangan migrasi**, cukup pinjam pola.
2. **Pola komposisi di `setup()`** (ToneMappingNode) = cara bersih menulis efek
   custom tanpa string GLSL rapuh: fungsi JS yang menyusun ekspresi, konteks
   (`builder.context.color`) sebagai input implisit. Di dunia ShaderMaterial kita,
   padanannya: generator chunk kecil berparameter + uniform bersama, bukan
   copy-paste string shader per film.
3. **Dedupe & cache key graph** (`getHash`, `customCacheKey`, usage count →
   temp var vs inline) relevan untuk shader custom kita yang berulang
   (fog, grain, vignette, grading): satu definisi, dipakai banyak material,
   parameter non-node masuk cache key agar program tidak tertukar.
4. **Tone mapping + color space sebagai node terpisah** (`display/`) menegaskan
   urutan output yang benar: render linear → tone mapping → color space.
   Di pipeline kita ini setara disiplin `renderer.toneMapping` +
   `outputColorSpace` dan tidak meng-grading dua kali di post; exposure sebagai
   `rendererReference` = satu sumber kebenaran, jangan duplikasi uniform exposure
   per material.
5. **NodeFrame = peringatan determinisme**: update berbasis `performance.now()`
   adalah default; render offline wajib menyuplai delta/waktu eksplisit per frame
   (yang sudah kita lakukan dengan waktu scene manual) — node ber-`onFrameUpdate`
   (mis. `Timer`, `Oscillators` di utils) akan mengacaukan reproduksibilitas
   bila dibiarkan membaca jam dinding.
6. **Katalog efek siap pakai sebagai referensi rumus**, bukan untuk diimpor:
   `functions/BSDF/*` (GGX, sheen, LTC), `display/ColorAdjustment`,
   `math/TriNoise3D`, `utils/TriplanarTextures`, `procedural/Checker`,
   `lighting/*` (shadow filter, AO). Berguna saat menulis GLSL custom setara
   di WebGLRenderer, dengan atribusi lisensi MIT three.js.
7. **Compute/GPGPU (`gpgpu/`, storage buffer/texture di accessors)** tidak punya
   padanan murah di WebGL1/2 headless CPU: simulasi partikel/fluid tetap di CPU
   JS kita; jangan merancang efek yang mengandaikan compute shader.

Batas / risiko:

- API nodes bergerak cepat (dev vs katalog lokal saja sudah beda ≥6 file dalam
  folder yang terbaca; `addNodeElement` dihapus, nama chaining berubah).
  Kode film yang mengimpor `three/tsl` akan sering patah antar versi — kunci
  versi three bila suatu hari dipakai, dan jangan campur dengan material klasik
  dalam satu renderer.
- Builder-nya besar (NodeBuilder saja >1000 baris sebelum metode utamanya) dan
  debug shader hasil generate lebih sulit daripada ShaderChunk yang kita kenal;
  di CPU, waktu compile program WebGL fallback bisa mendominasi frame pertama
  tiap material baru.
- Yang belum terverifikasi batch ini dan jangan diklaim: isi `TSLCore.js`
  (proxy/Fn/If), `build()` NodeBuilder, ekor `Node.js`, isi `code/ gpgpu/
  materialx/ parsers/ functions/` di dev (429/terpotong), dan entry
  `Nodes.js/TSL.js`.

## Lampiran — peta 220 file dari katalog lokal (bukan verifikasi dev)

Sumber: `~/workspace/threejs-bedah/katalog.json`, entri `src/nodes/**` = 220 file.
Nama file saja (path relatif terhadap foldernya; `functions/` mempertahankan
subfolder `BSDF/` dan `material/`).

**(root)/ (2)** — `Nodes.js`, `TSL.js`

**accessors/ (44)** — `AccessorsUtils.js`, `Arrays.js`, `Batch.js`, `Bitangent.js`, `BufferAttributeNode.js`, `BufferNode.js`, `BuiltinNode.js`, `Camera.js`, `ClippingNode.js`, `CubeTextureNode.js`, `Instance.js`, `Lights.js`, `MaterialNode.js`, `MaterialProperties.js`, `MaterialReferenceNode.js`, `ModelNode.js`, `ModelViewProjectionNode.js`, `Morph.js`, `Normal.js`, `Object3DNode.js`, `PointUVNode.js`, `Position.js`, `ReferenceAttributeNode.js`, `ReferenceBaseNode.js`, `ReferenceElementNode.js`, `ReferenceNode.js`, `ReflectVector.js`, `RendererReferenceNode.js`, `SceneProperties.js`, `Skinning.js`, `StorageBufferNode.js`, `StorageTexture3DNode.js`, `StorageTextureNode.js`, `Tangent.js`, `TangentUtils.js`, `Texture3DNode.js`, `TextureBicubic.js`, `TextureNode.js`, `TextureSizeNode.js`, `UV.js`, `UniformArrayNode.js`, `UserDataNode.js`, `VelocityNode.js`, `VertexColorNode.js`

**code/ (4)** — `CodeNode.js`, `ExpressionNode.js`, `FunctionCallNode.js`, `FunctionNode.js`

**core/ (42)** — `ArrayNode.js`, `AssignNode.js`, `AttributeNode.js`, `BypassNode.js`, `ConstNode.js`, `ContextNode.js`, `IndexNode.js`, `InputNode.js`, `InspectorNode.js`, `IsolateNode.js`, `LightingModel.js`, `MRTNode.js`, `Node.js`, `NodeAttribute.js`, `NodeBuilder.js`, `NodeCache.js`, `NodeCode.js`, `NodeError.js`, `NodeFrame.js`, `NodeFunction.js`, `NodeFunctionInput.js`, `NodeParser.js`, `NodeUniform.js`, `NodeUtils.js`, `NodeVar.js`, `NodeVarying.js`, `OutputStructNode.js`, `OverrideContextNode.js`, `ParameterNode.js`, `PropertyNode.js`, `StackNode.js`, `StackTrace.js`, `StructNode.js`, `StructType.js`, `StructTypeNode.js`, `SubBuildNode.js`, `TempNode.js`, `UniformGroupNode.js`, `UniformNode.js`, `VarNode.js`, `VaryingNode.js`, `constants.js`

**display/ (18)** — `BlendModes.js`, `BumpMapNode.js`, `ColorAdjustment.js`, `ColorSpaceFunctions.js`, `ColorSpaceNode.js`, `FrontFacingNode.js`, `NormalMapNode.js`, `PassNode.js`, `PremultiplyAlphaFunctions.js`, `RenderOutputNode.js`, `ScreenNode.js`, `ToneMappingFunctions.js`, `ToneMappingNode.js`, `ToonOutlinePassNode.js`, `ViewportDepthNode.js`, `ViewportDepthTextureNode.js`, `ViewportSharedTextureNode.js`, `ViewportTextureNode.js`

**fog/ (1)** — `Fog.js`

**functions/ (24)** — `BSDF/BRDF_EON.js`, `BSDF/BRDF_GGX.js`, `BSDF/BRDF_Lambert.js`, `BSDF/BRDF_Sheen.js`, `BSDF/DFGLUT.js`, `BSDF/D_GGX.js`, `BSDF/D_GGX_Anisotropic.js`, `BSDF/EnvironmentBRDF.js`, `BSDF/F_Schlick.js`, `BSDF/LTC.js`, `BSDF/Schlick_to_F0.js`, `BSDF/V_GGX_SmithCorrelated.js`, `BSDF/V_GGX_SmithCorrelated_Anisotropic.js`, `BasicLightingModel.js`, `PhongLightingModel.js`, `PhysicalLightingModel.js`, `ShadowMaskModel.js`, `ToonLightingModel.js`, `VolumetricLightingModel.js`, `material/getAlphaHashThreshold.js`, `material/getGeometryRoughness.js`, `material/getParallaxCorrectNormal.js`, `material/getRoughness.js`, `material/getShIrradianceAt.js`

**geometry/ (1)** — `RangeNode.js`

**gpgpu/ (6)** — `AtomicFunctionNode.js`, `BarrierNode.js`, `ComputeBuiltinNode.js`, `ComputeNode.js`, `SubgroupFunctionNode.js`, `WorkgroupInfoNode.js`

**lighting/ (23)** — `AONode.js`, `AmbientLightNode.js`, `AnalyticLightNode.js`, `BasicEnvironmentNode.js`, `BasicLightMapNode.js`, `DirectionalLightNode.js`, `EnvironmentNode.js`, `HemisphereLightNode.js`, `IESSpotLightNode.js`, `IrradianceNode.js`, `LightProbeNode.js`, `LightUtils.js`, `LightingContextNode.js`, `LightingNode.js`, `LightsNode.js`, `PointLightNode.js`, `PointShadowNode.js`, `ProjectorLightNode.js`, `RectAreaLightNode.js`, `ShadowBaseNode.js`, `ShadowFilterNode.js`, `ShadowNode.js`, `SpotLightNode.js`

**materialx/ (5)** — `MaterialXColor.js`, `MaterialXColorTransform.js`, `MaterialXCore.js`, `MaterialXNodes.js`, `MaterialXNoise.js`

**math/ (11)** — `BitcastNode.js`, `BitcountNode.js`, `ConditionalNode.js`, `Hash.js`, `MathNode.js`, `MathUtils.js`, `OperatorNode.js`, `PackFloatNode.js`, `Packed4x8IntegerNode.js`, `TriNoise3D.js`, `UnpackFloatNode.js`

**parsers/ (2)** — `GLSLNodeFunction.js`, `GLSLNodeParser.js`

**pmrem/ (2)** — `PMREMNode.js`, `PMREMUtils.js`

**procedural/ (1)** — `Checker.js`

**shapes/ (1)** — `Shapes.js`

**tsl/ (2)** — `TSLBase.js`, `TSLCore.js`

**utils/ (31)** — `ArrayElementNode.js`, `ConvertNode.js`, `CubeMapNode.js`, `DebugNode.js`, `Discard.js`, `EquirectUV.js`, `EventNode.js`, `FlipNode.js`, `FunctionOverloadingNode.js`, `JoinNode.js`, `LoopNode.js`, `MatcapUV.js`, `MaxMipLevelNode.js`, `MemberNode.js`, `Oscillators.js`, `Packing.js`, `PostProcessingUtils.js`, `RTTNode.js`, `ReflectorNode.js`, `Remap.js`, `RotateNode.js`, `SampleNode.js`, `SetNode.js`, `SplitNode.js`, `SpriteSheetUV.js`, `SpriteUtils.js`, `StorageArrayElementNode.js`, `Timer.js`, `TriplanarTextures.js`, `UVUtils.js`, `ViewportUtils.js`
