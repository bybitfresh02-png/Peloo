# E — nodes/ (WebGPU/TSL node system) — baca 100%

Sumber lokal: `~/workspace/motion_video/practice/exporter/node_modules/three/src/nodes/` (three 0.187.0 dari package.json). Metode: tiap file .js dibaca penuh sampai baris terakhir (file besar per bagian: NodeBuilder 3918, Node 1520, MaterialXNoise 1461, TSLCore 1390, MathNode 1252, PassNode 1167, TextureNode 1142, PhysicalLightingModel 969, ShadowNode 843, MaterialNode 837, OperatorNode 735, ReflectorNode 658, SubgroupFunctionNode 592); tidak ada instal/clone/script repo dijalankan. Ekor tiap file dicatat di entri sebagai bukti baca-sampai-akhir (disingkat). 1 file non-JS: `materialx/DISCLAIMER.md` (lisensi Apache-2.0 MaterialX/ASWF) juga dibaca.

## Total nyata

- File .js: **220** (+1 DISCLAIMER.md = 221 file)
- Total baris .js (wc -l): **46444**

| Kelompok | File | Baris |
|---|---:|---:|
| (root) | 2 | 351 |
| accessors | 44 | 9510 |
| code | 4 | 628 |
| core | 42 | 11839 |
| display | 18 | 3898 |
| fog | 1 | 97 |
| functions | 6 | 1512 |
| functions/BSDF | 13 | 506 |
| functions/material | 5 | 165 |
| geometry | 1 | 193 |
| gpgpu | 6 | 1865 |
| lighting | 23 | 3871 |
| materialx | 5 | 1810 |
| math | 11 | 3671 |
| parsers | 2 | 193 |
| pmrem | 2 | 581 |
| procedural | 1 | 22 |
| shapes | 1 | 33 |
| tsl | 2 | 1426 |
| utils | 31 | 4273 |
| **TOTAL** | **220** | **46444** |

## Arsitektur & temuan terpenting

1. **Ini compiler, bukan library efek.** Graf node (JS) → NodeBuilder menjalankan `setup→analyze→generate` untuk stage fragment/vertex (+compute) → WGSL (WebGPU) atau GLSL (backend WebGL2 dari WebGPURenderer). WebGLRenderer klasik tidak menjalankan node material; adopsi TSL = migrasi renderer, bukan tempel material.
2. **Untuk render CPU kita (software/headless):** yang mahal bukan sintaks TSL melainkan pass ekstra (PassNode, ShadowNode/VSM, Reflector, RTT, viewport texture), PBR fisik per-pixel, noise MaterialX, dan recompile saat struktur graf/jumlah lampu berubah. Yang aman & berguna: uniform untuk animasi, toVar/once untuk anti-duplikasi, varying untuk pindah hitungan ke vertex, fog/tone-mapping/colorspace yang benar, instancing. GPGPU (compute/storage/atomic/subgroup/barrier, 6 file + storage accessor) WebGPU-only — tidak bisa jadi fondasi di CPU/WebGL.
3. **DSL lewat Proxy (TSLCore):** swizzle, chaining addMethodChaining, ConvertType, Fn ber-layout, Stack/If/Switch dengan currentStack global. Tidak ada operator overloading: `a.add(b)`, bukan `a+b`. select() mengevaluasi kedua cabang.
4. **Cache adalah performa:** hash/cacheKey, once(), singleton accessor, UniformGroup (frame/render/object), LightsNode hash. Ubah nilai lewat uniform/reference; ubah struktur = program baru.
5. **Deprecated r179–r185 tersebar** (12 file: ReferenceNode, Packing, ReflectorNode, ContextNode, IsolateNode, TempNode, UniformNode, ComputeNode, WorkgroupInfoNode, MathNode, FrontFacingNode, PassNode) + 28 TODO — API masih bergerak di 0.187; pin versi & jangan pakai nama deprecated (PI2, faceforward, addNodeElement sudah dihapus).
6. **Lighting model berlapis:** LightingModel (start/direct/directRectArea/indirect/AO/finish) → Basic/Phong/Toon/ShadowMask/Volumetric/Physical. PropertyNode adalah saluran global antar tahap (diffuseColor, roughness, output...).
7. **Dua barrel:** Nodes.js = kelas internal, TSL.js = API publik. Impor spesifik demi tree-shaking (addNodeElement dihapus persis untuk itu).

Format entri: `path — baris` lalu Fungsi / API penting / Jebakan-pelajaran / Relevansi CPU / Ekor.

## (root) (2 file, 351 baris)

### `Nodes.js` — 166 baris
- **Fungsi:** Barrel kelas Node* (139 baris export) untuk renderer/material internal.
- **API penting:** export: ArrayNode, AssignNode, AttributeNode, BypassNode, ConstNode, ContextNode, IndexNode, InputNode, InspectorNode, IsolateNode, LightingModel, MRTNode, Node, NodeAttribute, NodeBuilder, NodeCache, NodeCode, NodeError …(+120 lagi, total 138)
- **Jebakan/pelajaran:** TODO: GLSLNodeParser mau dipindah ke jsm/renderers/webgl — tanda batas WebGL/WebGPU masih bergerak. (TODO: Move to jsm/renderers/webgl.)
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: peta inventaris kelas; aplikasi pakai TSL.js, bukan ini.
- **Ekor:** `export { default as PhongLightingModel } from './functions/PhongLightingModel.js'; ⏎ export { default as PhysicalLightingModel } from './functions/PhysicalLightingModel.js';`
### `TSL.js` — 185 baris
- **Fungsi:** Barrel API publik TSL (148 export): fungsi/konstanta siap pakai untuk NodeMaterial & post-processing.
- **API penting:** export: shadow, BasicShadowFilter, PCFShadowFilter, VSMShadowFilter, BRDF_EON, EON_DirectionalAlbedo, BRDF_GGX, BRDF_Lambert, BRDF_Sheen, D_GGX, D_GGX_Anisotropic, DFGLUT, EnvironmentBRDF, F_Schlick, Schlick_to_F0, V_GGX_SmithCorrelated, V_GGX_SmithCorrelated_Anisotropic, LTC_Evaluate …(+6 lagi, total 24)
- **Jebakan/pelajaran:** Impor * dari three/tsl menarik hampir semua; nama bentrok dengan Math JS (sin,exp,texture...).
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI bila migrasi WebGPURenderer; untuk WebGLRenderer klasik tidak bisa dipakai langsung.
- **Ekor:** `export { default as getRoughness } from './functions/material/getRoughness.js'; ⏎ export { default as getShIrradianceAt } from './functions/material/getShIrradianceAt.js';`

## accessors (44 file, 9510 baris)

### `accessors/AccessorsUtils.js` — 53 baris
- **Fungsi:** TSL object that represents the TBN matrix in view space.
- **API penting:** export: TBNViewMatrix, parallaxDirection, parallaxUV, bentNormalView
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return bentNormal; ⏎ } ).once() )();`
### `accessors/Arrays.js` — 68 baris
- **Fungsi:** TSL function for creating a storage buffer node with a configured `StorageBufferAttribute`.
- **API penting:** export: attributeArray, instancedArray
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return node; ⏎ };`
### `accessors/Batch.js` — 186 baris
- **Fungsi:** BatchedMesh: batchColor/batchIndirectIndex/batch dari tekstur warna & indirect.
- **API penting:** export: batchColor, batchIndirectIndex, batch
- **Jebakan/pelajaran:** Indeks indirect & warna per batch; salah mapping = objek tertukar warna/transform.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH: banyak prop statis satu draw call.
- **Ekor:** `} ); ⏎ }, 'void' );`
### `accessors/Bitangent.js` — 82 baris
- **Fungsi:** Returns the bitangent node and assigns it to a varying if the material is not flat shaded.
- **API penting:** export: bitangentGeometry, bitangentLocal, bitangentView, bitangentWorld
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const bitangentWorld = /*@__PURE__*/ getBitangent( normalWorld.cross( tangentWorld ), 'v_bitangentWorld' ).normalize().toVa`
### `accessors/BufferAttributeNode.js` — 463 baris
- **Fungsi:** Atribut dari array/BufferAttribute, dynamic & instanced variant, stride/offset, toAttribute chaining.
- **API penting:** class BufferAttributeNode extends InputNode; export: bufferAttribute, dynamicBufferAttribute, instancedBufferAttribute, instancedDynamicBufferAttribute, (default); method: getHash, generateNodeType, setup, generate, getInputType, setUsage, setInstanced, getObjectAttribute; stage: setup,generate,getInputType
- **Jebakan/pelajaran:** TODO InstancedInterleaved; usage DynamicDraw harus diset sebelum upload; stride/offset dalam elemen. (TODO: Add a possible: InstancedInterleavedBufferAttribute)
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: data per-vertex kustom (mis. warna/ID karakter).
- **Ekor:** `export const instancedDynamicBufferAttribute = ( array, type = null, stride = 0, offset = 0 ) => createBufferAttribute( array, typ ⏎ addMethodChaining( 'toAttribute', ( bufferNode ) => bufferAttribute( bufferNode.value, bufferNode.bufferType ) );`
### `accessors/BufferNode.js` — 128 baris
- **Fungsi:** A special type of uniform node which represents array-like data as uniform buffers. The access usually happens via `element()` which returns an instance of {@link ArrayElementNode}. For example: ```js const bufferNode = …
- **API penting:** class BufferNode extends UniformNode; export: buffer, (default); method: addUpdateRange, clearUpdateRanges, getElementType, getInputType; stage: getInputType
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const buffer = ( value, type, count ) => new BufferNode( value, type, count );`
### `accessors/BuiltinNode.js` — 69 baris
- **Fungsi:** The node allows to set values for built-in shader variables. That is required for features like hardware-accelerated vertex clipping.
- **API penting:** class BuiltinNode extends Node; export: builtin, (default); method: isCacheable, generate; stage: generate
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const builtin = /*@__PURE__*/ nodeProxy( BuiltinNode ).setParameterLength( 1 );`
### `accessors/Camera.js` — 410 baris
- **Fungsi:** Uniform kamera: near/far, projection/view/world/normal matrix, position, viewport, cameraIndex (ArrayCamera).
- **API penting:** export: cameraIndex, cameraNear, cameraFar, cameraProjectionMatrix, cameraProjectionMatrixInverse, cameraViewMatrix, cameraWorldMatrix, cameraNormalMatrix, cameraPosition, cameraViewport
- **Jebakan/pelajaran:** Semua once() per build; cameraPosition world, bukan view. Viewport dalam piksel fisik (DPR).
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: efek layar & fog & fresnel bergantung ini.
- **Ekor:** `return cameraViewport; ⏎ } ).once() )();`
### `accessors/ClippingNode.js` — 266 baris
- **Fungsi:** Clipping planes: hardware clip distance bila didukung, alpha-to-coverage, default discard.
- **API penting:** class ClippingNode extends Node; export: clipping, clippingAlpha, hardwareClipping, (default); method: isCacheable, setup, setupAlphaToCoverage, setupDefault, setupHardwareClipping; stage: setup
- **Jebakan/pelajaran:** Hardware clipping bergantung kapabilitas; alphaToCoverage butuh MSAA.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH-SEDANG: potong set/iris wipe.
- **Ekor:** `*/ ⏎ export const hardwareClipping = () => new ClippingNode( ClippingNode.HARDWARE );`
### `accessors/CubeTextureNode.js` — 203 baris
- **Fungsi:** This type of uniform node represents a cube texture.
- **API penting:** class CubeTextureNode extends TextureNode; export: cubeTextureBase, cubeTexture, uniformCubeTexture, (default); method: getInputType, getDefaultUV, setUpdateMatrix, setupUV, generateUV; stage: getInputType
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return textureNode; ⏎ };`
### `accessors/Instance.js` — 369 baris
- **Fungsi:** instanceMatrix/color + instancedMesh(): pilih storage/buffer/atribut tergantung batas buffer & kapabilitas; previous matrix untuk velocity.
- **API penting:** class PreviousInstanceMatrixNode extends ReferenceAttributeNode; export: instanceColor, instance, instancedMesh; method: getValueFromReference
- **Jebakan/pelajaran:** Jalur storage hanya WebGPU; fallback buffer/atribut beda batas jumlah instance. instanceColor butuh mesh.instanceColor.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: kerumunan/partikel murah; di CPU instancing tetap kunci.
- **Ekor:** `} ⏎ }, 'void' );`
### `accessors/Lights.js` — 152 baris
- **Fungsi:** TSL function for getting a shadow matrix uniform node for the given light.
- **API penting:** export: lightShadowMatrix, lightProjectionUV, lightPosition, lightTargetPosition, lightViewPosition, lightTargetDirection
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const lightTargetDirection = ( light ) => cameraViewMatrix.transformDirection( lightPosition( light ).sub( lightTargetPosit`
### `accessors/MaterialNode.js` — 837 baris
- **Fungsi:** Jembatan properti material klasik (color/roughness/emissive/transmission/anisotropy/iridescence...) ke node via reference, termasuk tekstur per scope.
- **API penting:** class MaterialNode extends Node; export: materialAlphaTest, materialColor, materialShininess, materialEmissive, materialOpacity, materialSpecular, materialSpecularIntensity, materialSpecularColor, materialSpecularStrength, materialReflectivity, materialRoughness, materialDiffuseRoughness, materialMetalness, materialNormal, materialClearcoat, materialClearcoatRoughness, materialClearcoatNormal, materialRotation …(+23 lagi, total 41); method: isCacheable, getCache, getFloat, getColor, getTexture, setup; stage: setup
- **Jebakan/pelajaran:** 837 baris cabang scope (TODO cleanup); mengubah material.xxx di JS terbaca karena reference — tapi mengganti tekstur bisa memicu recompile. (TODO: cleanup similar branches)
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: cara NodeMaterial meniru MeshStandardMaterial tanpa tulis ulang.
- **Ekor:** `this.value.set( material.anisotropy * Math.cos( material.anisotropyRotation ), material.anisotropy * Math.sin( material.anisotropy ⏎ } );`
### `accessors/MaterialProperties.js` — 57 baris
- **Fungsi:** TSL object that represents the refraction ratio of the material used for rendering the current object.
- **API penting:** export: materialRefractionRatio, materialEnvIntensity, materialEnvRotation
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return _m1; ⏎ } );`
### `accessors/MaterialReferenceNode.js` — 84 baris
- **Fungsi:** This node is a special type of reference node which is intended for linking material properties with node values. ```js const opacityNode = materialReference( 'opacity', 'float', material ); ``` When changing `material.o…
- **API penting:** class MaterialReferenceNode extends ReferenceNode; export: materialReference, (default); method: updateReference
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const materialReference = ( name, type, material = null ) => new MaterialReferenceNode( name, type, material );`
### `accessors/ModelNode.js` — 260 baris
- **Fungsi:** This type of node is a specialized version of `Object3DNode` with larger set of model related metrics. Unlike `Object3DNode`, `ModelNode` extracts the reference to the 3D object from the current node frame state.
- **API penting:** class ModelNode extends Object3DNode; export: modelDirection, modelWorldMatrix, modelPosition, modelScale, modelViewPosition, modelRadius, modelNormalMatrix, modelWorldMatrixInverse, modelViewMatrix, mediumpModelViewMatrix, highpModelViewMatrix, highpModelNormalViewMatrix, (default); method: update; stage: update
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return highpModelNormalViewMatrix; ⏎ } ).once() )().toVar( 'highpModelNormalViewMatrix' );`
### `accessors/ModelViewProjectionNode.js` — 13 baris
- **Fungsi:** TSL object that represents the position in clip space after the model-view-projection transform of the current rendered object.
- **API penting:** export: modelViewProjection
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return builder.context.setupModelViewProjection(); ⏎ }, 'vec4' ).once() )().toVarying( 'v_modelViewProjection' );`
### `accessors/Morph.js` — 356 baris
- **Fungsi:** Morph target position/normal/color dari tekstur, morphReference.
- **API penting:** export: morphColor, morphReference
- **Jebakan/pelajaran:** maxTextureSize hardcode 4096 (TODO capabilities) — morph besar bisa terpotong di device lemah. (TODO: Use 'capabilities.maxTextureSize')
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH-SEDANG: ekspresi wajah morph.
- **Ekor:** `} ); ⏎ }, 'void' );`
### `accessors/Normal.js` — 201 baris
- **Fungsi:** normalGeometry/Local/Flat/View/World, clearcoatNormal, transformNormal(ToView).
- **API penting:** export: normalGeometry, normalLocal, normalFlat, normalViewGeometry, normalWorldGeometry, normalView, normalWorld, clearcoatNormalView, transformNormal, transformNormalToView
- **Jebakan/pelajaran:** Flat shading mengganti sumber normal; normalView untuk lighting, normalWorld untuk env — tertukar = lighting salah tapi tak error.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI.
- **Ekor:** `return transformedNormal.transformNormalByViewMatrix( cameraViewMatrix ); ⏎ } );`
### `accessors/Object3DNode.js` — 274 baris
- **Fungsi:** This node can be used to access transformation related metrics of 3D objects. Depending on the selected scope, a different metric is represented as a uniform in the shader. The following scopes are supported: - `POSITION…
- **API penting:** class Object3DNode extends Node; export: objectDirection, objectWorldMatrix, objectPosition, objectScale, objectViewPosition, objectRadius, (default); method: isCacheable, generateNodeType, update, generate, serialize, deserialize; stage: generate,update,serialize,deserialize
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const objectRadius = /*@__PURE__*/ nodeProxy( Object3DNode, Object3DNode.RADIUS ).setParameterLength( 1 );`
### `accessors/PointUVNode.js` — 61 baris
- **Fungsi:** A node for representing the uv coordinates of points. Can only be used with a WebGL backend. In WebGPU, point primitives always have the size of one pixel and can thus can't be used as sprite-like objects that display te…
- **API penting:** class PointUVNode extends Node; export: pointUV, (default); method: isCacheable, generate; stage: generate
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const pointUV = /*@__PURE__*/ nodeImmutable( PointUVNode );`
### `accessors/Position.js` — 126 baris
- **Fungsi:** positionGeometry/Local/World/View + arah + clipSpace + positionPrevious (temporal).
- **API penting:** export: clipSpace, positionGeometry, positionLocal, positionPrevious, positionWorld, positionWorldDirection, positionView, positionViewDirection
- **Jebakan/pelajaran:** positionLocal sudah termasuk skinning/morph/instance bila konteksnya aktif — bukan atribut mentah; previous butuh data frame lalu.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: vertex displacement karakter/efek.
- **Ekor:** `return output.toVar( 'positionViewDirection' ); ⏎ }, 'vec3' ).once( [ 'POSITION' ] ) )();`
### `accessors/ReferenceAttributeNode.js` — 279 baris
- **Fungsi:** Returns a column of the given buffer attribute, like a column of the matrices of an instanced mesh. The column views the attribute itself, so both share the same GPU buffer.
- **API penting:** class ReferenceBufferAttributeNode extends BufferAttributeNode, ReferenceAttributeNode extends Node; export: referenceAttribute, (default); method: getHash, getObjectAttribute, setup, getValueFromReference, getAttribute, generateNodeType; stage: setup
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame. Bukti file: throw new Error( `THREE.ReferenceAttributeNode: Attribute "${ this.property }" not found.` );.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const referenceAttribute = ( name, type = null, object = null ) => new ReferenceAttributeNode( name, type, object );`
### `accessors/ReferenceBaseNode.js` — 294 baris
- **Fungsi:** Base class for nodes which establishes a reference to a property of another object. In this way, the value of the node is automatically linked to the value of referenced object. Reference nodes internally represent the l…
- **API penting:** class ReferenceBaseNode extends Node; export: reference, referenceBuffer, (default); method: isCacheable, setGroup, element, setNodeType, generateNodeType, getValueFromReference, updateReference, setup, update, updateValue; stage: setup,update
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame. Bukti file: TODO: Avoid duplicated code and use only ReferenceBaseNode or ReferenceNode.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const referenceBuffer = ( name, type, count, object ) => new ReferenceBaseNode( name, type, object, count );`
### `accessors/ReferenceElementNode.js` — 72 baris
- **Fungsi:** This class is only relevant if the referenced property is array-like. In this case, `ReferenceElementNode` allows to refer to a specific element inside the data structure via an index.
- **API penting:** class ReferenceElementNode extends ArrayElementNode; export: (default); method: generateNodeType, generate; stage: generate
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default ReferenceElementNode;`
### `accessors/ReferenceNode.js` — 362 baris
- **Fungsi:** This type of node establishes a reference to a property of another object. In this way, the value of the node is automatically linked to the value of referenced object. Reference nodes internally represent the linked val…
- **API penting:** class ReferenceNode extends Node; export: reference, referenceBuffer, (default); method: isCacheable, element, setGroup, setName, label, setNodeType, generateNodeType, getValueFromReference, updateReference, setup, update, updateValue; stage: setup,update
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame. Bukti file: TODO: Avoid duplicated code and use only ReferenceBaseNode or ReferenceNode; @deprecated.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const referenceBuffer = ( name, type, count, object ) => new ReferenceNode( name, type, object, count );`
### `accessors/ReflectVector.js` — 36 baris
- **Fungsi:** The reflect vector in view space.
- **API penting:** export: reflectView, refractView, reflectVector, refractVector
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const refractVector = /*@__PURE__*/ refractView.transformDirection( cameraWorldMatrix ).toVar( 'refractVector' );`
### `accessors/RendererReferenceNode.js` — 78 baris
- **Fungsi:** This node is a special type of reference node which is intended for linking renderer properties with node values. ```js const exposureNode = rendererReference( 'toneMappingExposure', 'float', renderer ); ``` When changin…
- **API penting:** class RendererReferenceNode extends ReferenceBaseNode; export: rendererReference, (default); method: updateReference
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const rendererReference = ( name, type, renderer = null ) => new RendererReferenceNode( name, type, renderer );`
### `accessors/SceneProperties.js` — 47 baris
- **Fungsi:** TSL object that represents the scene's background blurriness.
- **API penting:** export: backgroundBlurriness, backgroundIntensity, backgroundRotation
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return _m1; ⏎ } );`
### `accessors/Skinning.js` — 380 baris
- **Fungsi:** Skinning dari bone texture: computeSkinning/skinning, bind matrices, normal/tangent ikut ditransform.
- **API penting:** export: skinning, computeSkinning
- **Jebakan/pelajaran:** Butuh skeleton/boneTexture valid; 4 influence; kesalahan bindMatrixInverse = karakter meledak.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: karakter 3D kita; konsep sama dengan skinning klasik.
- **Ekor:** `return skinPosition; ⏎ } );`
### `accessors/StorageBufferNode.js` — 396 baris
- **Fungsi:** Storage buffer compute: element, access read/write, atomic, PBO.
- **API penting:** class StorageBufferNode extends BufferNode; export: storage, (default); method: getHash, getInputType, element, setPBO, getPBO, setAccess, toReadOnly, setAtomic, toAtomic, getAttributeData, generateNodeType, getMemberType, generate; stage: generate,getInputType
- **Jebakan/pelajaran:** WebGPU saja efektif; alignment & atomic membatasi tipe. Di WebGL fallback tidak ada. (TODO: Improve it, possibly adding a new property to the BufferAttribute to identify it as a storage buffer rea)
- **Relevansi WebGPU/TSL untuk render CPU kita:** TIDAK untuk CPU kita saat ini.
- **Ekor:** `*/ ⏎ export const storage = ( value, type = null, count = 0 ) => new StorageBufferNode( value, type, count );`
### `accessors/StorageTexture3DNode.js` — 100 baris
- **Fungsi:** This special version of a texture node can be used to write data into a 3D storage texture with a compute shader.
- **API penting:** class StorageTexture3DNode extends StorageTextureNode; export: storageTexture3D, (default); method: getDefaultUV, setUpdateMatrix, generateUV, generateOffset
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const storageTexture3D = /*@__PURE__*/ nodeProxy( StorageTexture3DNode ).setParameterLength( 1, 3 );`
### `accessors/StorageTextureNode.js` — 331 baris
- **Fungsi:** Storage texture tulis dari compute: textureStore, access, mip level.
- **API penting:** class StorageTextureNode extends TextureNode; export: storageTexture, textureStore, (default); method: getInputType, getTransformedUV, setup, setAccess, setMipLevel, generate, generateSnippet, toReadWrite, toReadOnly, toWriteOnly, store, generateStore, clone; stage: setup,generate,getInputType
- **Jebakan/pelajaran:** Eksplisit WebGPU-only di JSDoc.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TIDAK untuk CPU kita.
- **Ekor:** `return node; ⏎ };`
### `accessors/Tangent.js` — 60 baris
- **Fungsi:** TSL object that represents the tangent attribute of the current rendered object.
- **API penting:** export: tangentGeometry, tangentLocal, tangentView, tangentWorld
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const tangentWorld = /*@__PURE__*/ tangentView.transformDirection( cameraWorldMatrix ).toVarying( 'v_tangentWorld' ).normal`
### `accessors/TangentUtils.js` — 46 baris
- **Fungsi:** Tangent vector in view space, computed dynamically from geometry and UV derivatives. Useful for normal mapping without precomputed tangents. Reference: http://www.thetenthplanet.de/archives/1180
- **API penting:** export: tangentViewFrame, bitangentViewFrame
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const bitangentViewFrame = /*@__PURE__*/ B.mul( scale ).toVar( 'bitangentViewFrame' );`
### `accessors/Texture3DNode.js` — 196 baris
- **Fungsi:** This type of uniform node represents a 3D texture.
- **API penting:** class Texture3DNode extends TextureNode; export: texture3D, texture3DLoad, texture3DLevel, (default); method: getInputType, getDefaultUV, setUpdateMatrix, generateUV, generateOffset, normal; stage: getInputType
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const texture3DLevel = ( value, uvNode, levelNode ) => texture3D( value, uvNode ).level( levelNode );`
### `accessors/TextureBicubic.js` — 95 baris
- **Fungsi:** Applies mipped bicubic texture filtering to the given texture node.
- **API penting:** export: textureBicubicLevel, textureBicubic
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return textureBicubicLevel( textureNode, lod ); ⏎ } );`
### `accessors/TextureNode.js` — 1142 baris
- **Fungsi:** Sampling tekstur lengkap: uv transform, level/bias/grad/gather/compare/depth/offset, sampler vs textureLoad, blur.
- **API penting:** class TextureNode extends UniformNode; export: texture, uniformTexture, textureLoad, textureLevel, sampler, samplerComparison, (default); method: mergeable, value, getUniformHash, customCacheKey, generateNodeType, getInputType, getDefaultUV, updateReference, getTransformedUV, _getTransformedGradient, _getMatrixUniform, setUpdateMatrix, setupUV, setup …(+22); stage: setup,generate,getInputType,serialize,deserialize
- **Jebakan/pelajaran:** texture(bukan Texture) melempar NodeError dengan stackTrace; EmptyTexture default; flipY/matrix uniform; sample di vertex vs fragment beda aturan mip. (throw new NodeError( 'THREE.TSL: `texture( value )` function expects a valid instance of THREE.Texture().', th; TODO: Move to TSL)
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: tekstur prosedural/karakter kita; .level/.bias mengendalikan mip untuk efek murah.
- **Ekor:** `*/ ⏎ export const samplerComparison = ( value ) => ( value.isNode === true ? value : texture( value ) ).convert( 'samplerComparison' );`
### `accessors/TextureSizeNode.js` — 85 baris
- **Fungsi:** A node that represents the dimensions of a texture. The texture size is retrieved in the shader via built-in shader functions like `textureDimensions()` or `textureSize()`.
- **API penting:** class TextureSizeNode extends Node; export: textureSize, (default); method: isCacheable, generate; stage: generate
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const textureSize = /*@__PURE__*/ nodeProxy( TextureSizeNode ).setParameterLength( 1, 2 );`
### `accessors/UV.js` — 11 baris
- **Fungsi:** TSL function for creating an uv attribute node with the given index.
- **API penting:** export: uv
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const uv = ( index = 0 ) => attribute( 'uv' + ( index > 0 ? index : '' ), 'vec2' );`
### `accessors/UniformArrayNode.js` — 368 baris
- **Fungsi:** Represents the element access on uniform array nodes.
- **API penting:** class UniformArrayElementNode extends ArrayElementNode, UniformArrayNode extends BufferNode; export: uniformArray, (default); method: generate, generateNodeType, getElementType, getPaddedType, update, onUpdate, updateBuffer, setup, element; stage: setup,generate,update
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const uniformArray = ( values, nodeType ) => new UniformArrayNode( values, nodeType );`
### `accessors/UserDataNode.js` — 76 baris
- **Fungsi:** A special type of reference node that allows to link values in `userData` fields to node objects. ```js sprite.userData.rotation = 1; // stores individual rotation per sprite const material = new THREE.SpriteNodeMaterial…
- **API penting:** class UserDataNode extends ReferenceNode; export: userData, (default); method: updateReference
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const userData = ( name, inputType, userData ) => new UserDataNode( name, inputType, userData );`
### `accessors/VelocityNode.js` — 229 baris
- **Fungsi:** Velocity/motion vector dari matriks kini vs sebelumnya (motion blur/TRAA).
- **API penting:** class VelocityNode extends Node; export: velocity, (default); method: setProjectionMatrix, update, updateAfter, setup; stage: setup,update,updateAfter
- **Jebakan/pelajaran:** Butuh render sebelumnya & previous matrix per objek; objek teleport = velocity spike.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH: motion blur offline lebih murah di kompositing.
- **Ekor:** `*/ ⏎ export const velocity = /*@__PURE__*/ nodeImmutable( VelocityNode );`
### `accessors/VertexColorNode.js` — 109 baris
- **Fungsi:** An attribute node for representing vertex colors.
- **API penting:** class VertexColorNode extends AttributeNode; export: vertexColor, (default); method: getAttributeName, generate, serialize, deserialize; stage: generate,serialize,deserialize
- **Jebakan/pelajaran:** Accessor adalah singleton/once() yang di-cache per build; salah ruang (view/world/local) atau lupa varying = artefak diam-diam. Nilai hanya hidup di dalam graf node, bukan JS per-frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const vertexColor = ( index = 0 ) => new VertexColorNode( index );`

## code (4 file, 628 baris)

### `code/CodeNode.js` — 187 baris
- **Fungsi:** This class represents native code sections. It is the base class for modules like {@link FunctionNode} which allows to implement functions with native shader languages.
- **API penting:** class CodeNode extends Node; export: code, js, wgsl, glsl, (default); method: isCacheable, setIncludes, getIncludes, generate, serialize, deserialize; stage: generate,serialize,deserialize
- **Jebakan/pelajaran:** Kode native WGSL/GLSL memecah portabilitas dua backend; string tidak divalidasi JS, error baru muncul saat compile shader.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const glsl = ( src, includes ) => code( src, includes, 'glsl' );`
### `code/ExpressionNode.js` — 74 baris
- **Fungsi:** This class can be used to implement basic expressions in shader code. Basic examples for that are `return`, `continue` or `discard` statements.
- **API penting:** class ExpressionNode extends Node; export: expression, (default); method: isCacheable, generate; stage: generate
- **Jebakan/pelajaran:** Kode native WGSL/GLSL memecah portabilitas dua backend; string tidak divalidasi JS, error baru muncul saat compile shader.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const expression = /*@__PURE__*/ nodeProxy( ExpressionNode ).setParameterLength( 1, 2 );`
### `code/FunctionCallNode.js` — 187 baris
- **Fungsi:** This module represents the call of a {@link FunctionNode}. Developers are usually not confronted with this module since they use the predefined TSL syntax `wgslFn` and `glslFn` which encapsulate this logic.
- **API penting:** class FunctionCallNode extends Node; export: call, (default); method: setParameters, getParameters, generateNodeType, getMemberType, generate; stage: generate
- **Jebakan/pelajaran:** Kode native WGSL/GLSL memecah portabilitas dua backend; string tidak divalidasi JS, error baru muncul saat compile shader.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH — lihat catatan kelompok di atas.
- **Ekor:** `}; ⏎ addMethodChaining( 'call', call );`
### `code/FunctionNode.js` — 180 baris
- **Fungsi:** glslFn/wgslFn: fungsi shader native bertipe dari string + includes.
- **API penting:** class FunctionNode extends CodeNode; export: glslFn, wgslFn, (default); method: generateNodeType, getMemberType, getInputs, getNodeFunction, generate; stage: generate
- **Jebakan/pelajaran:** Dua bahasa = dua implementasi; parsing signature GLSL rapuh terhadap format.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH: portabilitas hilang.
- **Ekor:** `export const glslFn = ( code, includes ) => nativeFn( code, includes, 'glsl' ); ⏎ export const wgslFn = ( code, includes ) => nativeFn( code, includes, 'wgsl' );`

## core (42 file, 11839 baris)

### `core/ArrayNode.js` — 174 baris
- **Fungsi:** ArrayNode represents a collection of nodes, typically created using the {@link array} function. ```js const colors = array( [ vec3( 1, 0, 0 ), vec3( 0, 1, 0 ), vec3( 0, 0, 1 ) ] ); const redColor = tintColors.element( 0 …
- **API penting:** class ArrayNode extends Node; export: array, (default); method: getArrayCount, generateNodeType, getElementType, getMemberType, generate; stage: generate
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `}; ⏎ addMethodChaining( 'toArray', ( node, count ) => array( Array( count ).fill( node ) ) );`
### `core/AssignNode.js` — 203 baris
- **Fungsi:** These node represents an assign operation. Meaning a node is assigned to another node.
- **API penting:** class AssignNode extends Node; export: assign, (default); method: isCacheable, generateNodeType, needsSplitAssign, setup, generate; stage: setup,generate
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `export const assign = /*@__PURE__*/ nodeProxy( AssignNode ).setParameterLength( 2 ); ⏎ addMethodChaining( 'assign', assign );`
### `core/AttributeNode.js` — 207 baris
- **Fungsi:** Base class for representing shader attributes as nodes.
- **API penting:** class AttributeNode extends Node; export: attribute, (default); method: isCacheable, getHash, getContextAttribute, getShared, generateNodeType, setAttributeName, getAttributeName, generate, serialize, deserialize; stage: generate,serialize,deserialize
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const attribute = ( name, nodeType = null ) => new AttributeNode( name, nodeType );`
### `core/BypassNode.js` — 99 baris
- **Fungsi:** The class generates the code of a given node but returns another node in the output. This can be used to call a method or node that does not return a value, i.e. type `void` on an input where returning a value is require…
- **API penting:** class BypassNode extends Node; export: bypass, (default); method: isCacheable, generateNodeType, generate; stage: generate
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `export const bypass = /*@__PURE__*/ nodeProxy( BypassNode ).setParameterLength( 2 ); ⏎ addMethodChaining( 'bypass', bypass );`
### `core/ConstNode.js` — 97 baris
- **Fungsi:** Class for representing a constant value in the shader.
- **API penting:** class ConstNode extends InputNode; export: (default); method: generateConst, generate, serialize, deserialize; stage: generate,serialize,deserialize
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default ConstNode;`
### `core/ContextNode.js` — 341 baris
- **Fungsi:** Override konteks build (material, clipping, shadow/AO/GI builtin, uniformFlow, label) untuk sub-graf.
- **API penting:** class ContextNode extends Node; export: context, uniformFlow, setName, builtinShadowContext, builtinAOContext, builtinGIContext, label, (default); method: isCacheable, getScope, generateNodeType, getFlowContextData, getMemberType, analyze, setup, generate; stage: setup,analyze,generate
- **Jebakan/pelajaran:** Sebagian API deprecated r179; konteks bocor ke sub-graf yang tak dimaksud = bug visual sulit dilacak. (@deprecated; @deprecated r179)
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: dipakai internal NodeMaterial; aplikasi jarang menyentuh langsung.
- **Ekor:** `addMethodChaining( 'builtinAOContext', ( node, aoValue ) => builtinAOContext( aoValue, node ) ); ⏎ addMethodChaining( 'builtinGIContext', ( node, aoValue, giValue ) => builtinGIContext( aoValue, giValue, node ) );`
### `core/IndexNode.js` — 236 baris
- **Fungsi:** This class represents shader indices of different types. The following predefined node objects cover frequent use cases: - `vertexIndex`: The index of a vertex within a mesh. - `instanceIndex`: The index of either a mesh…
- **API penting:** class IndexNode extends Node; export: vertexIndex, instanceIndex, subgroupIndex, invocationSubgroupIndex, invocationLocalIndex, drawIndex, (default); method: isCacheable, generate; stage: generate
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU. Bukti file: throw new Error( 'THREE.IndexNode: Unknown scope: ' + scope );.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const drawIndex = /*@__PURE__*/ nodeImmutable( IndexNode, IndexNode.DRAW );`
### `core/InputNode.js` — 142 baris
- **Fungsi:** Base class for representing data input nodes.
- **API penting:** class InputNode extends Node; export: (default); method: isCacheable, generateNodeType, getInputType, setPrecision, serialize, deserialize, generate; stage: generate,getInputType,serialize,deserialize
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default InputNode;`
### `core/InspectorNode.js` — 114 baris
- **Fungsi:** toInspector: inspeksi nilai node saat render (debug).
- **API penting:** class InspectorNode extends Node; export: inspect, (default); method: getName, update, generateNodeType; stage: update
- **Jebakan/pelajaran:** Hanya WebGPU (warnOnce); jangan tinggalkan di produksi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH.
- **Ekor:** `} ⏎ addMethodChaining( 'toInspector', inspect );`
### `core/IsolateNode.js` — 141 baris
- **Fungsi:** This node can be used as a cache management component for another node. Caching is in general used by default in {@link NodeBuilder} but this node allows the usage of a shared parent cache during the build process.
- **API penting:** class IsolateNode extends Node; export: isolate, cache, (default); method: isCacheable, generateNodeType, build, setParent, getParent
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU. Bukti file: @deprecated; @deprecated r181.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `addMethodChaining( 'cache', cache ); ⏎ addMethodChaining( 'isolate', isolate );`
### `core/LightingModel.js` — 77 baris
- **Fungsi:** Abstract class for implementing lighting models. The module defines multiple methods that concrete lighting models can implement. These methods are executed at different points during the light evaluation process.
- **API penting:** class LightingModel; export: (default); method: start, finish, direct, directRectArea, indirect, ambientOcclusion
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default LightingModel;`
### `core/MRTNode.js` — 243 baris
- **Fungsi:** Modul MRTNode (lihat API/ekor).
- **API penting:** class MRTNode extends OutputStructNode; export: getTextureIndex, mrt, (default); method: setBlendMode, getBlendMode, setClearColor, getClearColor, has, get, merge, setup; stage: setup
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const mrt = /*@__PURE__*/ nodeProxy( MRTNode );`
### `core/Node.js` — 1520 baris
- **Fungsi:** Base semua node: build stages, cache key/hash, children/traverse, update types, assignable/variable, serialize/toJSON, stackTrace opsional.
- **API penting:** class Node extends EventDispatcher; export: (default); method: isCacheable, toAssignable, isAssignable, isAssign, _updateAssignable, _declaresAssignable, _declareVariable, _isVariable, _buildVariable, _isFunctionScope, _checkFlowBlock, _setFlowBlock, needsUpdate, uuid …(+36); stage: setup,analyze,generate,getNodeType,update,updateBefore,updateAfter,serialize,deserialize
- **Jebakan/pelajaran:** Node.captureStackTrace=false di ekor file (default mati demi performa); parents/version mengelola invalidasi — mutasi node tanpa version bump bisa tak terdeteksi. (TODO: Copied from Object3D.toJSON)
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: model mental graf; onUpdate/onFrameUpdate/onObjectUpdate adalah jembatan CPU→uniform.
- **Ekor:** `Node.captureStackTrace = false; ⏎ export default Node;`
### `core/NodeAttribute.js` — 53 baris
- **Fungsi:** {@link NodeBuilder} is going to create instances of this class during the build process of nodes. They represent the final shader attributes that are going to be generated by the builder. Arrays of node attributes is mai…
- **API penting:** class NodeAttribute; export: (default)
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default NodeAttribute;`
### `core/NodeBuilder.js` — 3918 baris
- **Fungsi:** Compiler utama (terbesar, 3918): bind group, atribut/varying/uniform, flow/stack, fungsi, sub-build, generate konstanta/tipe, build/buildAsync, format kode WGSL/GLSL via subclass backend.
- **API penting:** class NodeData, NodeBuilder; export: (default); method: isFlatShading, isOpaque, createRenderTarget, createCubeRenderTarget, includes, getOutputType, getOutputStructName, _getBindGroup, getBindGroupArray, getBindings, sortBindingGroups, setHashNode, addNode, addSequentialNode …(+132)
- **Jebakan/pelajaran:** Throw pada chaining invalid, tipe konstanta tak dikenal, uniform tak terimplementasi; 2 TODO 'ignore for now' di akhir build. Cache/hash salah = shader basi. (throw new Error( 'THREE.NodeBuilder: Invalid node chaining!' );; throw new Error( `THREE.NodeBuilder: Type '${type}' not found in generate constant attempt.` );)
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI konsep: biaya compile & recompile di CPU ada di sini; hindari ubah struktur graf per frame, manfaatkan uniform.
- **Ekor:** `} ⏎ export default NodeBuilder;`
### `core/NodeCache.js` — 75 baris
- **Fungsi:** This utility class is used in {@link NodeBuilder} as an internal cache data structure for node data.
- **API penting:** class NodeCache; export: (default); method: getData, setData
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default NodeCache;`
### `core/NodeCode.js` — 46 baris
- **Fungsi:** {@link NodeBuilder} is going to create instances of this class during the build process of nodes. They represent user-defined, native shader code portions that are going to be injected by the builder. A dictionary of nod…
- **API penting:** class NodeCode; export: (default)
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default NodeCode;`
### `core/NodeError.js` — 28 baris
- **Fungsi:** Custom error class for node-related errors, including stack trace information.
- **API penting:** class NodeError extends Error; export: (default)
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default NodeError;`
### `core/NodeFrame.js` — 322 baris
- **Fungsi:** Penjadwal update node: frameId/renderId, delta/elapsed, updateBefore/After per tipe, peta node→data.
- **API penting:** class NodeFrame; export: (default); method: _getMaps, updateBeforeNode, updateAfterNode, updateNode, update; stage: update
- **Jebakan/pelajaran:** Update OBJECT per objek bisa meledak di scene banyak karakter; delta dari clock renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: determinisme render offline: kunci waktu via uniform sendiri, jangan andalkan clock.
- **Ekor:** `} ⏎ export default NodeFrame;`
### `core/NodeFunction.js` — 69 baris
- **Fungsi:** Base class for node functions. A derived module must be implemented for each supported native shader language. Similar to other `Node*` modules, this class is only relevant during the building process and not used in use…
- **API penting:** class NodeFunction; export: (default); method: getCode
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `NodeFunction.isNodeFunction = true; ⏎ export default NodeFunction;`
### `core/NodeFunctionInput.js` — 61 baris
- **Fungsi:** Describes the input of a {@link NodeFunction}.
- **API penting:** class NodeFunctionInput; export: (default)
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `NodeFunctionInput.isNodeFunctionInput = true; ⏎ export default NodeFunctionInput;`
### `core/NodeParser.js` — 23 baris
- **Fungsi:** Base class for node parsers. A derived parser must be implemented for each supported native shader language.
- **API penting:** class NodeParser; export: (default); method: parseFunction
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default NodeParser;`
### `core/NodeUniform.js` — 91 baris
- **Fungsi:** {@link NodeBuilder} is going to create instances of this class during the build process of nodes. They represent the final shader uniforms that are going to be generated by the builder. A dictionary of node uniforms is m…
- **API penting:** class NodeUniform; export: (default); method: value, id, groupNode
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default NodeUniform;`
### `core/NodeUtils.js` — 521 baris
- **Fungsi:** Util tipe/hash/serialisasi: getTypeFromLength, alignment/memori, getValueType, base64 ArrayBuffer, mergeContext.
- **API penting:** export: hashString, hashArray, hash, getTypeFromLength, getTypedArrayFromType, getLengthFromType, getMemoryLengthFromType, getAlignmentFromType, getValueType, getTextureType, getValueFromType, getDataFromObject, arrayBufferToBase64, mergeContext, base64ToArrayBuffer, isArrayAsParameter
- **Jebakan/pelajaran:** Throw 'Unsupported type'; alignment WGSL (vec3=16 byte) beda intuisi JS — sumber bug buffer. (throw new Error( `THREE.NodeUtils: Unsupported type: ${type}` );)
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: penting bila bikin storage/uniform buffer manual.
- **Ekor:** `return ( params[ 0 ] !== undefined && params[ 0 ] !== null ) && ( params[ 0 ].isNode // Object.getPrototypeOf( params[ 0 ] ) !== O ⏎ }`
### `core/NodeVar.js` — 69 baris
- **Fungsi:** {@link NodeBuilder} is going to create instances of this class during the build process of nodes. They represent the final shader variables that are going to be generated by the builder. A dictionary of node variables is…
- **API penting:** class NodeVar; export: (default)
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default NodeVar;`
### `core/NodeVarying.js` — 63 baris
- **Fungsi:** {@link NodeBuilder} is going to create instances of this class during the build process of nodes. They represent the final shader varyings that are going to be generated by the builder. An array of node varyings is maint…
- **API penting:** class NodeVarying extends NodeVar; export: (default)
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default NodeVarying;`
### `core/OutputStructNode.js` — 111 baris
- **Fungsi:** This node can be used to define multiple outputs in a shader programs.
- **API penting:** class OutputStructNode extends Node; export: outputStruct, (default); method: isCacheable, generateNodeType, generate; stage: generate
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const outputStruct = /*@__PURE__*/ nodeProxy( OutputStructNode );`
### `core/OverrideContextNode.js` — 154 baris
- **Fungsi:** A specialized context node designed to override specific target nodes within a node sub-graph or flow. This allows replacing specific inputs (e.g., normal and position vectors) dynamically during compilation for a specif…
- **API penting:** class OverrideContextNode extends ContextNode; export: overrideNode, overrideNodes, (default)
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `return ( builder ) => builder.shaderStage === shaderStage ? callback( builder ) : node; ⏎ }`
### `core/ParameterNode.js` — 94 baris
- **Fungsi:** Special version of {@link PropertyNode} which is used for parameters.
- **API penting:** class ParameterNode extends PropertyNode; export: parameter, (default); method: getMemberType, getHash, generate; stage: generate
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const parameter = ( type, name ) => new ParameterNode( type, name );`
### `core/PropertyNode.js` — 435 baris
- **Fungsi:** Variabel shader bernama global (diffuseColor, roughness, output, ambientOcclusion...) sebagai saluran antar tahap lighting.
- **API penting:** class PropertyNode extends Node; export: property, varyingProperty, diffuseColor, diffuseContribution, diffuseRoughness, emissive, roughness, metalness, clearcoat, clearcoatRoughness, sheen, sheenRoughness, iridescence, iridescenceIOR, iridescenceThickness, alphaT, anisotropy, anisotropyT …(+18 lagi, total 36); method: isCacheable, getNodeType, customCacheKey, getHash, generate; stage: generate,getNodeType
- **Jebakan/pelajaran:** Nama global bentrok = saling timpa; placeholderNode & varying flag menentukan deklarasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: ini 'variabel bersama' pipeline material, bukan variabel lokal (pakai toVar).
- **Ekor:** `*/ ⏎ export const ambientOcclusion = /*@__PURE__*/ nodeImmutable( PropertyNode, 'float', 'AmbientOcclusion', false, 1 );`
### `core/StackNode.js` — 459 baris
- **Fungsi:** Blok imperatif TSL: urutan statement, If/ElseIf/Else, Switch/Case/Default, outputNode, addToStack(Before).
- **API penting:** class StackNode extends Node; export: stack, (default); method: isCacheable, getElementType, generateNodeType, getMemberType, addToStack, addToStackBefore, If, ElseIf, Else, Switch, Case, Default, setup, build; stage: setup
- **Jebakan/pelajaran:** Statement tanpa toStack/assign tidak ter-emit; ekspresi assignable belum di-assign diperlakukan khusus (lihat komentar awal file).
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: tanpa ini Fn tidak punya kontrol alur.
- **Ekor:** `*/ ⏎ export const stack = /*@__PURE__*/ nodeProxy( StackNode ).setParameterLength( 0, 1 );`
### `core/StackTrace.js` — 139 baris
- **Fungsi:** Parses the stack trace and filters out ignored files. Returns an array with function name, file, line, and column.
- **API penting:** class StackTrace; export: (default); method: getLocation, getError
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default StackTrace;`
### `core/StructNode.js` — 139 baris
- **Fungsi:** StructNode allows to create custom structures with multiple members. This can also be used to define structures in attribute and uniform data. ```js // Define a custom struct const BoundingBox = struct( { min: 'vec3', ma…
- **API penting:** class StructNode extends Node; export: struct, (default); method: isCacheable, generateNodeType, getMemberType, _getChildren, generate; stage: generate
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `return nodeProxyConstructor( struct, structType ); ⏎ };`
### `core/StructType.js` — 13 baris
- **Fungsi:** Modul StructType (lihat API/ekor).
- **API penting:** class StructType; export: (default)
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default StructType;`
### `core/StructTypeNode.js` — 154 baris
- **Fungsi:** Generates a layout for struct members. This function takes an object representing struct members and returns an array of member layouts. Each member layout includes the member's name, type, and whether it is atomic.
- **API penting:** class StructTypeNode extends Node; export: (default); method: isCacheable, getLength, getMemberType, generateNodeType, setup, generate; stage: setup,generate
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default StructTypeNode;`
### `core/SubBuildNode.js` — 97 baris
- **Fungsi:** This node is used to build a sub-build in the node system.
- **API penting:** class SubBuildNode extends Node; export: subBuild, (default); method: isCacheable, generateNodeType, build
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const subBuild = ( node, name, type = null ) => new SubBuildNode( nodeObject( node ), name, type );`
### `core/TempNode.js` — 63 baris
- **Fungsi:** This module uses cache management to create temporary variables if the node is used more than once to prevent duplicate calculations. The class acts as a base class for many other nodes types.
- **API penting:** class TempNode extends Node; export: (default); method: isCacheable, hasDependencies
- **Jebakan/pelajaran:** Inti compiler: setup→analyze→generate per stage (fragment/vertex/compute). Cache/hash menentukan reuse; ubah struktur graf = recompile mahal di CPU. Bukti file: @deprecated Extend Node instead..
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default TempNode;`
### `core/UniformGroupNode.js` — 174 baris
- **Fungsi:** Grup uniform buffer: frameGroup/renderGroup/objectGroup/sharedUniformGroup — frekuensi update & binding.
- **API penting:** class UniformGroupNode extends Node; export: uniformGroup, sharedUniformGroup, frameGroup, renderGroup, objectGroup, (default); method: isCacheable, update, serialize, deserialize; stage: update,serialize,deserialize
- **Jebakan/pelajaran:** Salah grup = update terlalu sering (CPU) atau basi (visual).
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: frameGroup untuk waktu/kamera bersama semua objek.
- **Ekor:** `*/ ⏎ export const objectGroup = /*@__PURE__*/ uniformGroup( 'object', 1, NodeUpdateType.OBJECT );`
### `core/UniformNode.js` — 273 baris
- **Fungsi:** Uniform scalar/vec/mat/color + group + onUpdate callback.
- **API penting:** class UniformNode extends InputNode; export: uniform, (default); method: setName, label, setGroup, getGroup, getUniformHash, getSharedNode, onUpdate, getInputType, generate; stage: generate,getInputType
- **Jebakan/pelajaran:** API lama sebagian deprecated r179; uniform tanpa group masuk objectGroup (update per objek). (@deprecated; @deprecated r179)
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: parameter animasi per frame harus uniform, bukan rebuild graf.
- **Ekor:** `return new UniformNode( value, nodeType ); ⏎ };`
### `core/VarNode.js` — 282 baris
- **Fungsi:** toVar/toConst: materialisasi ekspresi jadi variabel lokal agar tak dihitung ulang.
- **API penting:** class VarNode extends Node; export: Var, Const, (default); method: isCacheable, setAssignable, getAssignable, getMemberType, getElementType, generateNodeType, getArrayCount, _declaresAssignable, _isFunctionScope, build, generate; stage: generate
- **Jebakan/pelajaran:** Lupa toVar pada ekspresi mahal yang dipakai berkali-kali = kode terduplikasi per pemakaian (biaya CPU per-pixel naik).
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: optimasi shader nomor satu, juga berlaku konsepnya di GLSL manual.
- **Ekor:** `addMethodChaining( 'toVar', Var ); ⏎ addMethodChaining( 'toConst', Const );`
### `core/VaryingNode.js` — 251 baris
- **Fungsi:** toVarying/vertexStage: pindah hitungan vertex→fragment lewat interpolasi.
- **API penting:** class VaryingNode extends Node; export: varying, vertexStage, (default); method: isCacheable, setInterpolation, getHash, generateNodeType, setupVarying, setup, analyze, generate; stage: setup,analyze,generate
- **Jebakan/pelajaran:** Interpolasi linear: normal/arah harus renormalize di fragment; TODO setup/analyze dobel. Terlalu banyak varying = tekanan register. (TODO: Node.build() could pass through the output node of setup() directly, so overrides of analyze() and gener)
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: trik performa CPU: hitung di vertex bila bisa.
- **Ekor:** `addMethodChaining( 'toVarying', varying ); ⏎ addMethodChaining( 'toVertexStage', vertexStage );`
### `core/constants.js` — 68 baris
- **Fungsi:** Enum stage/update/tipe/akses + defaultBuildStages=[setup,analyze,generate], shaderStages +compute.
- **API penting:** export: NodeShaderStage, NodeUpdateType, NodeType, NodeAccess, defaultShaderStages, defaultBuildStages, shaderStages, vectorComponents
- **Jebakan/pelajaran:** NodeShaderStage hanya vertex/fragment; compute ditambah terpisah — jangan asumsikan enum lengkap.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI konsep: tiga tahap build ini kerangka membaca semua file lain.
- **Ekor:** `export const shaderStages = [ ...defaultShaderStages, 'compute' ]; ⏎ export const vectorComponents = [ 'x', 'y', 'z', 'w' ];`

## display (18 file, 3898 baris)

### `display/BlendModes.js` — 96 baris
- **Fungsi:** Represents a "Color Burn" blend mode. It's designed to darken the base layer's colors based on the color of the blend layer. It significantly increases the contrast of the base layer, making the colors more vibrant and s…
- **API penting:** export: blendBurn, blendDodge, blendScreen, blendOverlay, blendColor
- **Jebakan/pelajaran:** Pass/viewport/depth = render target ekstra per frame; di software rendering CPU ini biaya terbesar. Tone mapping/colorspace jangan dobel dengan renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `return vec4( blend.rgb.mul( blend.a ).add( base.rgb.mul( base.a ).mul( blend.a.oneMinus() ) ).div( outAlpha ), outAlpha ); ⏎ }, { base: 'vec4', blend: 'vec4', return: 'vec4' } );`
### `display/BumpMapNode.js` — 132 baris
- **Fungsi:** This class can be used for applying bump maps to materials. ```js material.normalNode = bumpMap( texture( bumpTex ) ); ```
- **API penting:** class BumpMapNode extends Node; export: bumpMap, (default); method: setup; stage: setup
- **Jebakan/pelajaran:** Pass/viewport/depth = render target ekstra per frame; di software rendering CPU ini biaya terbesar. Tone mapping/colorspace jangan dobel dengan renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const bumpMap = /*@__PURE__*/ nodeProxy( BumpMapNode ).setParameterLength( 1, 3 );`
### `display/ColorAdjustment.js` — 171 baris
- **Fungsi:** TSL object that represents the luminance coefficients of the current working color space. It is evaluated once per build, so it can also be used as the default value of a parameter of a function with layout.
- **API penting:** export: workingLuminanceCoefficients, grayscale, saturation, vibrance, hue, luminance, cdl, posterize
- **Jebakan/pelajaran:** Pass/viewport/depth = render target ekstra per frame; di software rendering CPU ini biaya terbesar. Tone mapping/colorspace jangan dobel dengan renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `return source.mul( steps ).floor().div( steps ); ⏎ } );`
### `display/ColorSpaceFunctions.js` — 42 baris
- **Fungsi:** Converts the given color value from sRGB to linear-sRGB color space.
- **API penting:** export: sRGBTransferEOTF, sRGBTransferOETF
- **Jebakan/pelajaran:** Pass/viewport/depth = render target ekstra per frame; di software rendering CPU ini biaya terbesar. Tone mapping/colorspace jangan dobel dengan renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `return rgbResult; ⏎ }, { color: 'vec3', return: 'vec3' } );`
### `display/ColorSpaceNode.js` — 164 baris
- **Fungsi:** workingToColorSpace/colorSpaceToWorking/convertColorSpace.
- **API penting:** class ColorSpaceNode extends Node; export: workingToColorSpace, colorSpaceToWorking, convertColorSpace, (default); method: resolveColorSpace, setup; stage: setup
- **Jebakan/pelajaran:** Working space default linear-sRGB; tekstur sRGB harus ditandai, bukan dikonversi manual dobel.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: warna karakter/kulit.
- **Ekor:** `addMethodChaining( 'workingToColorSpace', workingToColorSpace ); ⏎ addMethodChaining( 'colorSpaceToWorking', colorSpaceToWorking );`
### `display/FrontFacingNode.js` — 137 baris
- **Fungsi:** This node can be used to evaluate whether a primitive is front or back facing.
- **API penting:** class FrontFacingNode extends Node; export: frontFacing, faceDirection, negateOnBackSide, directionToFaceDirection, (default); method: isCacheable, generate; stage: generate
- **Jebakan/pelajaran:** Pass/viewport/depth = render target ekstra per frame; di software rendering CPU ini biaya terbesar. Tone mapping/colorspace jangan dobel dengan renderer. Bukti file: @deprecated since r185. Use {@link negateOnBackSide} instead.; @deprecated r185.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `return negateOnBackSide( vector ); ⏎ };`
### `display/NormalMapNode.js` — 153 baris
- **Fungsi:** This class can be used for applying normals maps to materials. ```js material.normalNode = normalMap( texture( normalTex ) ); ```
- **API penting:** class NormalMapNode extends Node; export: normalMap, (default); method: setup; stage: setup
- **Jebakan/pelajaran:** Pass/viewport/depth = render target ekstra per frame; di software rendering CPU ini biaya terbesar. Tone mapping/colorspace jangan dobel dengan renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const normalMap = /*@__PURE__*/ nodeProxy( NormalMapNode ).setParameterLength( 1, 2 );`
### `display/PassNode.js` — 1167 baris
- **Fungsi:** Render scene ke target (color/depth/MRT), previous texture, layers, resolutionScale, compileAsync; fondasi post-processing (bloom/DOF/TRAA).
- **API penting:** class PassTextureNode extends TextureNode, PassMultipleTextureNode extends PassTextureNode, PassNode extends Node; export: pass, passTexture, depthPass, (default); method: isCacheable, setup, clone, updateTexture, setResolutionScale, getResolutionScale, setResolution, getResolution, setLayers, getLayers, setMRT, getMRT, getTexture, getPreviousTexture …(+12); stage: setup,updateBefore
- **Jebakan/pelajaran:** Deprecated r181: setResolution/getResolution → setResolutionScale. Tiap pass = render scene ulang; previous texture toggle harus benar untuk efek temporal. (@deprecated since r181. Use {@link PassNode#setResolutionScale `setResolutionScale()`} instead.; @deprecated, r181)
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG tapi mahal: di CPU software, 1 pass ekstra ≈ render ulang penuh; pakai resolutionScale<1.
- **Ekor:** `*/ ⏎ export const depthPass = ( scene, camera, options ) => new PassNode( PassNode.DEPTH, scene, camera, options );`
### `display/PremultiplyAlphaFunctions.js` — 39 baris
- **Fungsi:** Premultiplies the RGB channels of a color by its alpha channel. This function is useful for converting a non-premultiplied alpha color into a premultiplied alpha format, where the RGB values are scaled by the alpha value…
- **API penting:** export: premultiplyAlpha, unpremultiplyAlpha
- **Jebakan/pelajaran:** Pass/viewport/depth = render target ekstra per frame; di software rendering CPU ini biaya terbesar. Tone mapping/colorspace jangan dobel dengan renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `return color.a.equal( 0 ).select( vec4( 0 ), vec4( color.rgb.div( color.a ), color.a ) ); ⏎ }, { color: 'vec4', return: 'vec4' } );`
### `display/RenderOutputNode.js` — 176 baris
- **Fungsi:** Tone mapping + konversi colorspace manual di akhir post chain.
- **API penting:** class RenderOutputNode extends Node; export: renderOutput, (default); method: setToneMapping, getToneMapping, setup; stage: setup
- **Jebakan/pelajaran:** Kalau renderer juga melakukannya = dobel (gambar pucat/gelap). Pasangan wajib PassNode raw.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: jebakan warna klasik pipeline post.
- **Ekor:** `export const renderOutput = ( color, toneMapping = null, outputColorSpace = null ) => new RenderOutputNode( nodeObject( color ), t ⏎ addMethodChaining( 'renderOutput', renderOutput );`
### `display/ScreenNode.js` — 255 baris
- **Fungsi:** This node provides a collection of screen related metrics. Depending on {@link ScreenNode#scope}, the nodes can represent resolution or viewport data as well as fragment or uv coordinates.
- **API penting:** class ScreenNode extends Node; export: screenDPR, screenUV, screenSize, screenCoordinate, viewport, viewportSize, viewportCoordinate, viewportUV, (default); method: isCacheable, generateNodeType, update, setup, generate; stage: setup,generate,update
- **Jebakan/pelajaran:** Pass/viewport/depth = render target ekstra per frame; di software rendering CPU ini biaya terbesar. Tone mapping/colorspace jangan dobel dengan renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const viewportUV = /*@__PURE__*/ viewportCoordinate.div( viewportSize );`
### `display/ToneMappingFunctions.js` — 200 baris
- **Fungsi:** Rumus linear/reinhard/cineon/ACES/AgX/neutral sebagai Fn.
- **API penting:** export: linearToneMapping, reinhardToneMapping, cineonToneMapping, acesFilmicToneMapping, agxToneMapping, neutralToneMapping
- **Jebakan/pelajaran:** Exposure diterapkan di dalam; AgX/neutral mengubah hue — pilih satu & konsisten dengan grading film.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG konsep: bisa ditiru di shader klasik.
- **Ekor:** `return mix( color, vec3( newPeak ), g ); ⏎ }, { color: 'vec3', exposure: 'float', return: 'vec3' } );`
### `display/ToneMappingNode.js` — 147 baris
- **Fungsi:** This node represents a tone mapping operation.
- **API penting:** class ToneMappingNode extends Node; export: toneMapping, toneMappingExposure, (default); method: customCacheKey, setToneMapping, getToneMapping, setup; stage: setup
- **Jebakan/pelajaran:** Pass/viewport/depth = render target ekstra per frame; di software rendering CPU ini biaya terbesar. Tone mapping/colorspace jangan dobel dengan renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `export const toneMappingExposure = /*@__PURE__*/ rendererReference( 'toneMappingExposure', 'float' ); ⏎ addMethodChaining( 'toneMapping', ( color, mapping, exposure ) => toneMapping( mapping, exposure, color ) );`
### `display/ToonOutlinePassNode.js` — 255 baris
- **Fungsi:** Outline toon via pass khusus MeshToon(Node)Material, ketebalan/warna/alpha.
- **API penting:** class ToonOutlinePassNode extends PassNode; export: toonOutlinePass, (default); method: updateBefore, dispose, _createMaterial, _getOutlineMaterial; stage: updateBefore
- **Jebakan/pelajaran:** TODO thickness ratio per-vertex (konstan 1.0); hanya material toon kompatibel. (TODO: support outline thickness ratio for each vertex)
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: gaya chibi/kartun kita — tapi pass ekstra di CPU.
- **Ekor:** `*/ ⏎ export const toonOutlinePass = ( scene, camera, color = new Color( 0, 0, 0 ), thickness = 0.003, alpha = 1 ) => new ToonOutlinePas`
### `display/ViewportDepthNode.js` — 372 baris
- **Fungsi:** Depth↔viewZ konversi perspektif/orto/log/reversed + linearDepth.
- **API penting:** class ViewportDepthNode extends Node; export: viewZToOrthographicDepth, viewZToReversedOrthographicDepth, orthographicDepthToViewZ, viewZToPerspectiveDepth, viewZToReversedPerspectiveDepth, perspectiveDepthToViewZ, viewZToLogarithmicDepth, logarithmicDepthToViewZ, projectionDepth, depth, linearDepth, viewportLinearDepth, (default); method: isCacheable, generate, setup; stage: setup,generate
- **Jebakan/pelajaran:** Reversed depth mengubah semua rumus; near/far salah = linearisasi meleset jauh.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: fog volumetrik/DOF/soft particle.
- **Ekor:** `export const viewportLinearDepth = /*@__PURE__*/ linearDepth( viewportDepthTexture() ); ⏎ depth.assign = ( value ) => depthBase( value );`
### `display/ViewportDepthTextureNode.js` — 63 baris
- **Fungsi:** Represents the depth of the current viewport as a texture. This module can be used in combination with viewport texture to achieve effects that require depth evaluation.
- **API penting:** class ViewportDepthTextureNode extends ViewportTextureNode; export: viewportDepthTexture, (default)
- **Jebakan/pelajaran:** Pass/viewport/depth = render target ekstra per frame; di software rendering CPU ini biaya terbesar. Tone mapping/colorspace jangan dobel dengan renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const viewportDepthTexture = /*@__PURE__*/ nodeProxy( ViewportDepthTextureNode ).setParameterLength( 0, 3 );`
### `display/ViewportSharedTextureNode.js` — 73 baris
- **Fungsi:** `ViewportTextureNode` creates an internal texture for each node instance. This module shares a texture across all instances of `ViewportSharedTextureNode`. It should be the first choice when using data of the default/scr…
- **API penting:** class ViewportSharedTextureNode extends ViewportTextureNode; export: viewportSharedTexture, (default); method: getTextureForReference, updateReference
- **Jebakan/pelajaran:** Pass/viewport/depth = render target ekstra per frame; di software rendering CPU ini biaya terbesar. Tone mapping/colorspace jangan dobel dengan renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const viewportSharedTexture = /*@__PURE__*/ nodeProxy( ViewportSharedTextureNode ).setParameterLength( 0, 2 );`
### `display/ViewportTextureNode.js` — 256 baris
- **Fungsi:** Baca framebuffer kini (opaque/mip variant) untuk transmisi/refraksi/screen-space.
- **API penting:** class ViewportTextureNode extends TextureNode; export: viewportTexture, viewportMipTexture, viewportOpaqueMipTexture, (default); method: getTextureForReference, updateReference, updateBefore, clone; stage: updateBefore
- **Jebakan/pelajaran:** Singleton bersama; membaca yang sedang ditulis = feedback terlarang, karena itu opaque pass terpisah. Mahal di CPU. (TODO: Use once() when sample() supports it)
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH-SEDANG.
- **Ekor:** `*/ ⏎ export const viewportOpaqueMipTexture = ( uv = screenUV, level = null ) => _singletonOpaqueViewportTextureNode.sample( uv, level )`

## fog (1 file, 97 baris)

### `fog/Fog.js` — 97 baris
- **Fungsi:** rangeFogFactor/density/exponentialHeight + fog() komposit output.
- **API penting:** export: rangeFogFactor, densityFogFactor, exponentialHeightFogFactor, fog
- **Jebakan/pelajaran:** Height fog eksponensial sensitif skala dunia; fog diterapkan ke output termasuk emissive bila tak hati-hati.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI: atmosfer horor murah.
- **Ekor:** `return vec4( factor.toFloat().mix( output.rgb, color.toVec3() ), output.a ); ⏎ } );`

## functions (6 file, 1512 baris)

### `functions/BasicLightingModel.js` — 100 baris
- **Fungsi:** Represents the lighting model for unlit materials. The only light contribution is baked indirect lighting modulated with ambient occlusion and the material's diffuse color. Environment mapping is supported. Used in {@lin…
- **API penting:** class BasicLightingModel extends LightingModel; export: (default); method: indirect, finish
- **Jebakan/pelajaran:** Fn TSL murni (layout bertipe): bisa ditiru persis di GLSL klasik. Biaya per-pixel PBR tinggi untuk CPU, pakai selektif.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default BasicLightingModel;`
### `functions/PhongLightingModel.js` — 99 baris
- **Fungsi:** Represents the lighting model for a phong material. Used in {@link MeshPhongNodeMaterial}.
- **API penting:** class PhongLightingModel extends BasicLightingModel; export: (default); method: direct, indirect
- **Jebakan/pelajaran:** Fn TSL murni (layout bertipe): bisa ditiru persis di GLSL klasik. Biaya per-pixel PBR tinggi untuk CPU, pakai selektif.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default PhongLightingModel;`
### `functions/PhysicalLightingModel.js` — 969 baris
- **Fungsi:** PBR penuh: GGX+multiscattering, clearcoat, sheen, iridescence, anisotropy, transmission/volume, dispersion, retroreflection, IBL diffuse/specular, AO.
- **API penting:** class PhysicalLightingModel extends LightingModel; export: (default); method: start, computeMultiscattering, direct, directRectArea, indirect, indirectDiffuse, indirectSpecular, ambientOcclusion, finish
- **Jebakan/pelajaran:** Paling mahal per-pixel; transmission membaca viewport texture (render transparan khusus); TODO dotNV. Di CPU resolusi penuh mudah >detik/frame. (TODO: Create Node for this, same issue in MaterialX; TODO: Move to core dotNV)
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: pakai hanya hero object; karakter latar cukup Basic/Phong/Toon model.
- **Ekor:** `} ⏎ export default PhysicalLightingModel;`
### `functions/ShadowMaskModel.js` — 58 baris
- **Fungsi:** Represents lighting model for a shadow material. Used in {@link ShadowNodeMaterial}.
- **API penting:** class ShadowMaskModel extends LightingModel; export: (default); method: direct, finish
- **Jebakan/pelajaran:** Fn TSL murni (layout bertipe): bisa ditiru persis di GLSL klasik. Biaya per-pixel PBR tinggi untuk CPU, pakai selektif. Bukti file: TODO: Optimize LightsNode to avoid this assignment.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default ShadowMaskModel;`
### `functions/ToonLightingModel.js` — 70 baris
- **Fungsi:** Represents the lighting model for a toon material. Used in {@link MeshToonNodeMaterial}.
- **API penting:** class ToonLightingModel extends LightingModel; export: (default); method: direct, indirect
- **Jebakan/pelajaran:** Fn TSL murni (layout bertipe): bisa ditiru persis di GLSL klasik. Biaya per-pixel PBR tinggi untuk CPU, pakai selektif.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default ToonLightingModel;`
### `functions/VolumetricLightingModel.js` — 216 baris
- **Fungsi:** Scattering/transmittance volumetrik, direct+rectArea, langkah raymarch dalam loop.
- **API penting:** class VolumetricLightingModel extends LightingModel; export: (default); method: start, scatteringLight, direct, directRectArea, finish
- **Jebakan/pelajaran:** TODO toVar otomatis di loop & viewportOpaque; langkah banyak = sangat mahal CPU. (TODO: toVar() should be automatic here ( in loop ); TODO: We need a viewportOpaque*() ( output, depth ) to fit with modern rendering approaches)
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH: kabut horor cukup fog+sprite di CPU.
- **Ekor:** `} ⏎ export default VolumetricLightingModel;`

## functions/BSDF (13 file, 506 baris)

### `functions/BSDF/BRDF_EON.js` — 65 baris
- **Fungsi:** Modul BRDF_EON (lihat API/ekor).
- **API penting:** export: EON_DirectionalAlbedo, (default)
- **Jebakan/pelajaran:** Rumus BRDF bertanda 'validated'; dotNV/dotNL harus di-clamp, alpha=roughness^2. Meniru di ShaderMaterial lebih murah daripada migrasi renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `}, { diffuseColor: 'vec3', roughness: 'float', dotNV: 'float', return: 'vec3' } ); ⏎ export default BRDF_EON;`
### `functions/BSDF/BRDF_GGX.js` — 57 baris
- **Fungsi:** Modul BRDF_GGX (lihat API/ekor).
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Rumus BRDF bertanda 'validated'; dotNV/dotNL harus di-clamp, alpha=roughness^2. Meniru di ShaderMaterial lebih murah daripada migrasi renderer. Bukti file: TODO: Move to core dotNV.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ); // validated ⏎ export default BRDF_GGX;`
### `functions/BSDF/BRDF_Lambert.js` — 9 baris
- **Fungsi:** Modul BRDF_Lambert (lihat API/ekor).
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Rumus BRDF bertanda 'validated'; dotNV/dotNL harus di-clamp, alpha=roughness^2. Meniru di ShaderMaterial lebih murah daripada migrasi renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ); // validated ⏎ export default BRDF_Lambert;`
### `functions/BSDF/BRDF_Sheen.js` — 43 baris
- **Fungsi:** Modul BRDF_Sheen (lihat API/ekor).
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Rumus BRDF bertanda 'validated'; dotNV/dotNL harus di-clamp, alpha=roughness^2. Meniru di ShaderMaterial lebih murah daripada migrasi renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ); ⏎ export default BRDF_Sheen;`
### `functions/BSDF/DFGLUT.js` — 57 baris
- **Fungsi:** Precomputed DFG LUT for physically based specular lighting, used by both image-based lighting and direct-light multi-scattering energy compensation Resolution: 16x16 Samples: 4096 per texel Format: RG16F (2 half floats p…
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Rumus BRDF bertanda 'validated'; dotNV/dotNL harus di-clamp, alpha=roughness^2. Meniru di ShaderMaterial lebih murah daripada migrasi renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ); ⏎ export default DFGLUT;`
### `functions/BSDF/D_GGX.js` — 16 baris
- **Fungsi:** Modul D_GGX (lihat API/ekor).
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Rumus BRDF bertanda 'validated'; dotNV/dotNL harus di-clamp, alpha=roughness^2. Meniru di ShaderMaterial lebih murah daripada migrasi renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `}, { alpha: 'float', dotNH: 'float', return: 'float' } ); // validated ⏎ export default D_GGX;`
### `functions/BSDF/D_GGX_Anisotropic.js` — 25 baris
- **Fungsi:** Modul D_GGX_Anisotropic (lihat API/ekor).
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Rumus BRDF bertanda 'validated'; dotNV/dotNL harus di-clamp, alpha=roughness^2. Meniru di ShaderMaterial lebih murah daripada migrasi renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ); ⏎ export default D_GGX_Anisotropic;`
### `functions/BSDF/EnvironmentBRDF.js` — 13 baris
- **Fungsi:** Modul EnvironmentBRDF (lihat API/ekor).
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Rumus BRDF bertanda 'validated'; dotNV/dotNL harus di-clamp, alpha=roughness^2. Meniru di ShaderMaterial lebih murah daripada migrasi renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ); ⏎ export default EnvironmentBRDF;`
### `functions/BSDF/F_Schlick.js` — 16 baris
- **Fungsi:** Modul F_Schlick (lihat API/ekor).
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Rumus BRDF bertanda 'validated'; dotNV/dotNL harus di-clamp, alpha=roughness^2. Meniru di ShaderMaterial lebih murah daripada migrasi renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ); // validated ⏎ export default F_Schlick;`
### `functions/BSDF/LTC.js` — 148 baris
- **Fungsi:** Modul LTC (lihat API/ekor).
- **API penting:** export: LTC_Evaluate, LTC_Evaluate_Volume, LTC_Uv
- **Jebakan/pelajaran:** Rumus BRDF bertanda 'validated'; dotNV/dotNL harus di-clamp, alpha=roughness^2. Meniru di ShaderMaterial lebih murah daripada migrasi renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ); ⏎ export { LTC_Evaluate, LTC_Evaluate_Volume, LTC_Uv };`
### `functions/BSDF/Schlick_to_F0.js` — 13 baris
- **Fungsi:** Modul Schlick_to_F0 (lihat API/ekor).
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Rumus BRDF bertanda 'validated'; dotNV/dotNL harus di-clamp, alpha=roughness^2. Meniru di ShaderMaterial lebih murah daripada migrasi renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `}, { f: 'vec3', f90: 'float', dotVH: 'float', return: 'vec3' } ); ⏎ export default Schlick_to_F0;`
### `functions/BSDF/V_GGX_SmithCorrelated.js` — 18 baris
- **Fungsi:** Modul V_GGX_SmithCorrelated (lihat API/ekor).
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Rumus BRDF bertanda 'validated'; dotNV/dotNL harus di-clamp, alpha=roughness^2. Meniru di ShaderMaterial lebih murah daripada migrasi renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `}, { alpha: 'float', dotNL: 'float', dotNV: 'float', return: 'float' } ); // validated ⏎ export default V_GGX_SmithCorrelated;`
### `functions/BSDF/V_GGX_SmithCorrelated_Anisotropic.js` — 26 baris
- **Fungsi:** Modul V_GGX_SmithCorrelated_Anisotropic (lihat API/ekor).
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Rumus BRDF bertanda 'validated'; dotNV/dotNL harus di-clamp, alpha=roughness^2. Meniru di ShaderMaterial lebih murah daripada migrasi renderer.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ); ⏎ export default V_GGX_SmithCorrelated_Anisotropic;`

## functions/material (5 file, 165 baris)

### `functions/material/getAlphaHashThreshold.js` — 62 baris
- **Fungsi:** Modul getAlphaHashThreshold (lihat API/ekor).
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Helper material kecil; perhatikan ruang normal & mip/derivative (dFdx) yang butuh fragment stage.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `}, { position: 'vec3', return: 'float' } ); ⏎ export default getAlphaHashThreshold;`
### `functions/material/getGeometryRoughness.js` — 19 baris
- **Fungsi:** Modul getGeometryRoughness (lihat API/ekor).
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Helper material kecil; perhatikan ruang normal & mip/derivative (dFdx) yang butuh fragment stage.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ); ⏎ export default getGeometryRoughness;`
### `functions/material/getParallaxCorrectNormal.js` — 36 baris
- **Fungsi:** This computes a parallax corrected normal which is used for box-projected cube mapping (BPCEM). Reference: {@link https://devlog-martinsh.blogspot.com/2011/09/box-projected-cube-environment-mapping.html} ```js const uvNo…
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Helper material kecil; perhatikan ruang normal & mip/derivative (dFdx) yang butuh fragment stage.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ); ⏎ export default getParallaxCorrectNormal;`
### `functions/material/getRoughness.js` — 20 baris
- **Fungsi:** Modul getRoughness (lihat API/ekor).
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Helper material kecil; perhatikan ruang normal & mip/derivative (dFdx) yang butuh fragment stage.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ); ⏎ export default getRoughness;`
### `functions/material/getShIrradianceAt.js` — 28 baris
- **Fungsi:** Modul getShIrradianceAt (lihat API/ekor).
- **API penting:** export: (default)
- **Jebakan/pelajaran:** Helper material kecil; perhatikan ruang normal & mip/derivative (dFdx) yang butuh fragment stage.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `} ); ⏎ export default getShIrradianceAt;`

## geometry (1 file, 193 baris)

### `geometry/RangeNode.js` — 193 baris
- **Fungsi:** range(min,max) random per instance dari hash.
- **API penting:** class RangeNode extends Node; export: range, (default); method: isCacheable, getVectorLength, generateNodeType, getConstNode, setup; stage: setup
- **Jebakan/pelajaran:** Throw bila tak ada ConstNode di graf; deterministik per instanceIndex. (throw new NodeError( 'THREE.TSL: No "ConstNode" found in node graph.', this.stackTrace );)
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH-SEDANG: variasi kerumunan/daun.
- **Ekor:** `*/ ⏎ export const range = /*@__PURE__*/ nodeProxy( RangeNode ).setParameterLength( 2 );`

## gpgpu (6 file, 1865 baris)

### `gpgpu/AtomicFunctionNode.js` — 330 baris
- **Fungsi:** `AtomicFunctionNode` represents any function that can operate on atomic variable types within a shader. In an atomic function, any modification to an atomic variable will occur as an indivisible step with a defined order…
- **API penting:** class AtomicFunctionNode extends Node; export: atomicFunc, atomicLoad, atomicStore, atomicAdd, atomicSub, atomicMax, atomicMin, atomicAnd, atomicOr, atomicXor, (default); method: isCacheable, getInputType, generateNodeType, generate; stage: generate,getInputType
- **Jebakan/pelajaran:** WebGPU-only (compute/atomics/subgroup/barrier). Di headless CPU tanpa GPU/WebGPU fitur ini tidak jalan; jangan jadikan fondasi pipeline ekspor kita.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TIDAK untuk CPU/WebGL — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const atomicXor = ( pointerNode, valueNode ) => atomicFunc( AtomicFunctionNode.ATOMIC_XOR, pointerNode, valueNode );`
### `gpgpu/BarrierNode.js` — 113 baris
- **Fungsi:** Represents a GPU control barrier that synchronizes compute operations within a given scope. This node can only be used with a WebGPU backend.
- **API penting:** class BarrierNode extends Node; export: workgroupBarrier, storageBarrier, textureBarrier, (default); method: isCacheable, setup, generate; stage: setup,generate
- **Jebakan/pelajaran:** WebGPU-only (compute/atomics/subgroup/barrier). Di headless CPU tanpa GPU/WebGPU fitur ini tidak jalan; jangan jadikan fondasi pipeline ekspor kita.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TIDAK untuk CPU/WebGL — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const textureBarrier = () => barrier( 'texture' ).toStack();`
### `gpgpu/ComputeBuiltinNode.js` — 233 baris
- **Fungsi:** `ComputeBuiltinNode` represents a compute-scope builtin value that expose information about the currently running dispatch and/or the device it is running on. This node can only be used with a WebGPU backend.
- **API penting:** class ComputeBuiltinNode extends Node; export: numWorkgroups, workgroupId, globalId, localId, subgroupSize, (default); method: isCacheable, getHash, generateNodeType, setBuiltinName, getBuiltinName, hasBuiltin, generate, serialize, deserialize; stage: generate,serialize,deserialize
- **Jebakan/pelajaran:** WebGPU-only (compute/atomics/subgroup/barrier). Di headless CPU tanpa GPU/WebGPU fitur ini tidak jalan; jangan jadikan fondasi pipeline ekspor kita.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TIDAK untuk CPU/WebGL — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const subgroupSize = /*@__PURE__*/ computeBuiltin( 'subgroupSize', 'uint' );`
### `gpgpu/ComputeNode.js` — 319 baris
- **Fungsi:** Compute kernel: dispatch, workgroup size, onInit, updateBefore.
- **API penting:** class ComputeNode extends Node; export: computeKernel, compute, (default); method: isCacheable, setName, label, onInit, getUpdateBeforeType, updateBefore, setup, generate; stage: setup,generate,updateBefore
- **Jebakan/pelajaran:** Sebagian deprecated r179; WebGPU-only. dispatch count vs workgroup size sering tertukar. (@deprecated; @deprecated r179)
- **Relevansi WebGPU/TSL untuk render CPU kita:** TIDAK untuk CPU/WebGL kita.
- **Ekor:** `addMethodChaining( 'compute', compute ); ⏎ addMethodChaining( 'computeKernel', computeKernel );`
### `gpgpu/SubgroupFunctionNode.js` — 592 baris
- **Fungsi:** This class represents a set of built in WGSL shader functions that sync synchronously execute an operation across a subgroup, or 'warp', of compute or fragment shader invocations within a workgroup. Typically, these func…
- **API penting:** class SubgroupFunctionNode extends Node; export: subgroupElect, subgroupBallot, subgroupAdd, subgroupInclusiveAdd, subgroupExclusiveAdd, subgroupMul, subgroupInclusiveMul, subgroupExclusiveMul, subgroupAnd, subgroupOr, subgroupXor, subgroupMin, subgroupMax, subgroupAll, subgroupAny, subgroupBroadcastFirst, quadSwapX, quadSwapY …(+8 lagi, total 26); method: getInputType, setup, generateNodeType, generate, serialize, deserialize; stage: setup,generate,getInputType,serialize,deserialize
- **Jebakan/pelajaran:** WebGPU-only (compute/atomics/subgroup/barrier). Di headless CPU tanpa GPU/WebGPU fitur ini tidak jalan; jangan jadikan fondasi pipeline ekspor kita.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TIDAK untuk CPU/WebGL — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const quadBroadcast = /*@__PURE__*/ nodeProxyAssignable( SubgroupFunctionNode, SubgroupFunctionNode.QUAD_BROADCAST ).setPar`
### `gpgpu/WorkgroupInfoNode.js` — 278 baris
- **Fungsi:** Represents an element of a 'workgroup' scoped buffer.
- **API penting:** class WorkgroupInfoElementNode extends ArrayElementNode, WorkgroupInfoNode extends Node; export: workgroupArray, (default); method: generate, isCacheable, setName, label, setScope, setAtomic, toAtomic, getElementType, getInputType, element; stage: generate,getInputType
- **Jebakan/pelajaran:** WebGPU-only (compute/atomics/subgroup/barrier). Di headless CPU tanpa GPU/WebGPU fitur ini tidak jalan; jangan jadikan fondasi pipeline ekspor kita. Bukti file: TODO: Possibly activate clip distance index on index access rather than from clipping context; @deprecated.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TIDAK untuk CPU/WebGL — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const workgroupArray = ( type, count ) => new WorkgroupInfoNode( 'Workgroup', type, count );`

## lighting (23 file, 3871 baris)

### `lighting/AONode.js` — 45 baris
- **Fungsi:** A generic class that can be used by nodes which contribute ambient occlusion to the scene. E.g. an ambient occlusion map node can be used as input for this module. Used in {@link NodeMaterial}.
- **API penting:** class AONode extends LightingNode; export: (default); method: setup; stage: setup
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default AONode;`
### `lighting/AmbientLightNode.js` — 35 baris
- **Fungsi:** Module for representing ambient lights as nodes.
- **API penting:** class AmbientLightNode extends AnalyticLightNode; export: (default); method: setup; stage: setup
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default AmbientLightNode;`
### `lighting/AnalyticLightNode.js` — 302 baris
- **Fungsi:** Base class for analytic light nodes.
- **API penting:** class AnalyticLightNode extends LightingNode; export: (default); method: dispose, disposeShadow, getHash, getLightVector, setupDirect, setupDirectRectArea, setupShadowNode, setupShadow, setup, update; stage: setup,update
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default AnalyticLightNode;`
### `lighting/BasicEnvironmentNode.js` — 53 baris
- **Fungsi:** Represents a basic model for Image-based lighting (IBL). The environment is defined via environment maps in the equirectangular or cube map format. `BasicEnvironmentNode` is intended for non-PBR materials like {@link Mes…
- **API penting:** class BasicEnvironmentNode extends LightingNode; export: (default); method: setup; stage: setup
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default BasicEnvironmentNode;`
### `lighting/BasicLightMapNode.js` — 49 baris
- **Fungsi:** A specific version of {@link IrradianceNode} that is only relevant for {@link MeshBasicNodeMaterial}. Since the material is unlit, it requires a special scaling factor for the light map.
- **API penting:** class BasicLightMapNode extends LightingNode; export: (default); method: setup; stage: setup
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default BasicLightMapNode;`
### `lighting/DirectionalLightNode.js` — 39 baris
- **Fungsi:** Module for representing directional lights as nodes.
- **API penting:** class DirectionalLightNode extends AnalyticLightNode; export: (default); method: setupDirect
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default DirectionalLightNode;`
### `lighting/EnvironmentNode.js` — 264 baris
- **Fungsi:** IBL fisik: PMREM dari equirect/cube, cache PMREM per tekstur, updateBefore.
- **API penting:** class EnvironmentNode extends LightingNode; export: (default); method: setup, updateBefore, _getEnvTexture, _getPMREMNodeCache; stage: setup,updateBefore
- **Jebakan/pelajaran:** Ganti env texture = PMREM ulang (mahal CPU); rotasi/intensitas via scene/material reference.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: env sekali generate & cache.
- **Ekor:** `}; ⏎ };`
### `lighting/HemisphereLightNode.js` — 87 baris
- **Fungsi:** Module for representing hemisphere lights as nodes.
- **API penting:** class HemisphereLightNode extends AnalyticLightNode; export: (default); method: update, setup; stage: setup,update
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default HemisphereLightNode;`
### `lighting/IESSpotLightNode.js` — 102 baris
- **Fungsi:** An IES version of the default spot light node.
- **API penting:** class IESSpotLightNode extends SpotLightNode; export: (default); method: getSpotAttenuation, update; stage: update
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default IESSpotLightNode;`
### `lighting/IrradianceNode.js` — 44 baris
- **Fungsi:** A generic class that can be used by nodes which contribute irradiance to the scene. E.g. a light map node can be used as input for this module. Used in {@link NodeMaterial}.
- **API penting:** class IrradianceNode extends LightingNode; export: (default); method: setup; stage: setup
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default IrradianceNode;`
### `lighting/LightProbeNode.js` — 74 baris
- **Fungsi:** Module for representing light probes as nodes.
- **API penting:** class LightProbeNode extends AnalyticLightNode; export: (default); method: update, setup; stage: setup,update
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default LightProbeNode;`
### `lighting/LightUtils.js` — 25 baris
- **Fungsi:** Calculates, at a given distance from a light, the falloff of the light's brightness.
- **API penting:** export: getDistanceAttenuation
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `); ⏎ }, { lightDistance: 'float', cutoffDistance: 'float', decayExponent: 'float', return: 'float' } ); // validated`
### `lighting/LightingContextNode.js` — 123 baris
- **Fungsi:** `LightingContextNode` represents an extension of the {@link ContextNode} module by adding lighting specific context data. It represents the runtime context of {@link LightsNode}.
- **API penting:** class LightingContextNode extends ContextNode; export: lightingContext, (default); method: getContext, setup; stage: setup
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `export default LightingContextNode; ⏎ export const lightingContext = /*@__PURE__*/ nodeProxy( LightingContextNode );`
### `lighting/LightingNode.js` — 42 baris
- **Fungsi:** Base class for lighting nodes.
- **API penting:** class LightingNode extends Node; export: (default); method: isCacheable
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default LightingNode;`
### `lighting/LightsNode.js` — 495 baris
- **Fungsi:** Agregator semua lampu: setupLights, direct/rectArea, totalDiffuse/totalSpecular, builtin lights, hash dari daftar lampu.
- **API penting:** class LightsNode extends Node; export: lights, (default); method: isCacheable, customCacheKey, getHash, setupLightsNode, setupDirectLight, setupDirectRectAreaLight, setupLights, getLightNodes, setup, setLights, getLights, getBuiltinLights, hasLights; stage: setup
- **Jebakan/pelajaran:** Tambah/hapus lampu mengubah hash → recompile semua material; urutan & tipe lampu bagian dari program.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: kunci jumlah/tipe lampu sejak awal scene film agar tidak recompile di tengah render.
- **Ekor:** `*/ ⏎ export const lights = ( lights = [] ) => new LightsNode().setLights( lights );`
### `lighting/PointLightNode.js` — 102 baris
- **Fungsi:** Module for representing point lights as nodes.
- **API penting:** class PointLightNode extends AnalyticLightNode; export: directPointLight, (default); method: update, setupShadowNode, setupDirect; stage: update
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default PointLightNode;`
### `lighting/PointShadowNode.js` — 374 baris
- **Fungsi:** Returns a function that gives the depth the cube shadow map stores for the point at `direction * distance`, from the largest absolute component of the direction. Each face stores the depth along its own axis, and perspec…
- **API penting:** class PointShadowNode extends ShadowNode; export: BasicPointShadowFilter, PointShadowFilter, pointShadow, (default); method: getShadowFilterFn, setupShadowCoord, setupShadowFilter, setupRenderTarget, renderShadow
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const pointShadow = ( light, shadow ) => new PointShadowNode( light, shadow );`
### `lighting/ProjectorLightNode.js` — 91 baris
- **Fungsi:** An implementation of a projector light node.
- **API penting:** class ProjectorLightNode extends SpotLightNode; export: (default); method: update, getSpotAttenuation; stage: update
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default ProjectorLightNode;`
### `lighting/RectAreaLightNode.js` — 132 baris
- **Fungsi:** Module for representing rect area lights as nodes.
- **API penting:** class RectAreaLightNode extends AnalyticLightNode; export: (default); method: update, setupDirectRectArea, setLTC; stage: update
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default RectAreaLightNode;`
### `lighting/ShadowBaseNode.js` — 230 baris
- **Fungsi:** Retrieves or creates a shadow material for the given light source. This function checks if a shadow material already exists for the provided light. If not, it creates a new `NodeMaterial` configured for shadow rendering …
- **API penting:** class ShadowBaseNode extends Node; export: shadowPositionWorld, (default); method: isCacheable, getShadowMaterial, disposeShadowMaterial, getShadowRenderObjectFunction, setupShadowPosition
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `export const shadowPositionWorld = /*@__PURE__*/ property( 'vec3', 'shadowPositionWorld' ); ⏎ export default ShadowBaseNode;`
### `lighting/ShadowFilterNode.js` — 152 baris
- **Fungsi:** A shadow filtering function performing basic filtering. This is in fact an unfiltered version of the shadow map with a binary `[0,1]` result.
- **API penting:** export: BasicShadowFilter, PCFShadowFilter, VSMShadowFilter
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `return output; ⏎ } );`
### `lighting/ShadowNode.js` — 843 baris
- **Fungsi:** Shadow map dir/spot: render depth, filter Basic/PCF/VSM (2 pass blur), shadow camera, updateBefore.
- **API penting:** class ShadowNode extends ShadowBaseNode; export: shadow, (default); method: setupShadowFilter, setupShadowCoord, getShadowFilterFn, setupRenderTarget, setupShadow, setup, renderShadow, updateShadow, vsmPass, dispose, _reset, updateBefore; stage: setup,updateBefore
- **Jebakan/pelajaran:** PCFSoft dihapus dari daftar filter (null); tipe tak didukung melempar 'Shadow map type not supported yet'; VSM = 2 pass ekstra + bleeding. (TODO: How do we get the cameraNear/cameraFar nodes to use the shadow camera so we don't have to declare local ; throw new Error( 'THREE.WebGPURenderer: Shadow map type not supported yet.' );)
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: shadow adalah biaya CPU besar; ukuran map & radius filter trade-off langsung.
- **Ekor:** `*/ ⏎ export const shadow = ( light, shadow ) => new ShadowNode( light, shadow );`
### `lighting/SpotLightNode.js` — 168 baris
- **Fungsi:** Module for representing spot lights as nodes.
- **API penting:** class SpotLightNode extends AnalyticLightNode; export: (default); method: update, getSpotAttenuation, getLightCoord, setupDirect; stage: update
- **Jebakan/pelajaran:** Tiap lampu/shadow = cabang + render target shadow; di CPU batasi jumlah lampu & ukuran shadow map. LightsNode mengagregasi semua direct/indirect.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG-TINGGI — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default SpotLightNode;`

## materialx (5 file, 1810 baris)

### `materialx/MaterialXColor.js` — 112 baris
- **Fungsi:** Modul MaterialXColor (lihat API/ekor).
- **API penting:** export: mx_hsvtorgb, mx_rgbtohsv
- **Jebakan/pelajaran:** Port MaterialX (Apache-2.0, lihat DISCLAIMER.md); noise prosedural per-pixel mahal di CPU, cache/bake ke tekstur bila statis. Bukti file: TODO: check what .toVar() is needed in node system cache.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH-SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return vec3( h, s, v ); ⏎ }, { c: 'vec3', return: 'vec3' } );`
### `materialx/MaterialXColorTransform.js` — 14 baris
- **Fungsi:** Modul MaterialXColorTransform (lihat API/ekor).
- **API penting:** export: mx_srgb_texture_to_lin_rec709
- **Jebakan/pelajaran:** Port MaterialX (Apache-2.0, lihat DISCLAIMER.md); noise prosedural per-pixel mahal di CPU, cache/bake ke tekstur bila statis.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH-SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return mix( linSeg, powSeg, isAbove ); ⏎ }, { color: 'vec3', return: 'vec3' } );`
### `materialx/MaterialXCore.js` — 37 baris
- **Fungsi:** Modul MaterialXCore (lihat API/ekor).
- **API penting:** export: mx_rotate2d, mx_rotate3d
- **Jebakan/pelajaran:** Port MaterialX (Apache-2.0, lihat DISCLAIMER.md); noise prosedural per-pixel mahal di CPU, cache/bake ke tekstur bila statis.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH-SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `.add( normalizedAxis.mul( normalizedAxis.dot( input ).mul( oc ) ) ); ⏎ };`
### `materialx/MaterialXNodes.js` — 186 baris
- **Fungsi:** Modul MaterialXNodes (lihat API/ekor).
- **API penting:** export: mx_rotate2d, mx_rotate3d, mx_hsvtorgb, mx_rgbtohsv, mx_srgb_texture_to_lin_rec709, mx_aastep, mx_ramplr, mx_ramptb, mx_ramp4, mx_splitlr, mx_splittb, mx_transform_uv, mx_safepower, mx_contrast, mx_noise_float, mx_noise_vec2, mx_noise_vec3, mx_noise_vec4 …(+32 lagi, total 50)
- **Jebakan/pelajaran:** Port MaterialX (Apache-2.0, lihat DISCLAIMER.md); noise prosedural per-pixel mahal di CPU, cache/bake ke tekstur bila statis.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH-SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return normalize( n ).mul( 0.5 ).add( 0.5 ); ⏎ };`
### `materialx/MaterialXNoise.js` — 1461 baris
- **Fungsi:** Noise MaterialX lengkap: perlin/cell/worley/fractal/unified 2D/3D + hash/gradient/bilerp/trilerp (1461 baris, ~76 export).
- **API penting:** export: mx_select, mx_negate_if, mx_floor, mx_floorfrac, mx_bilerp_0, mx_bilerp_1, mx_bilerp, mx_trilerp_0, mx_trilerp_1, mx_trilerp, mx_gradient_float_0, mx_gradient_float_1, mx_gradient_float, mx_gradient_vec3_0, mx_gradient_vec3_1, mx_gradient_vec3, mx_gradient_scale2d_0, mx_gradient_scale3d_0 …(+56 lagi, total 74)
- **Jebakan/pelajaran:** Overload dibedakan suffix _0/_1/_2; fractal octaves = biaya berlipat per piksel CPU.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH-SEDANG: bake ke tekstur untuk latar statis.
- **Ekor:** `return: 'float' ⏎ } );`

## math (11 file, 3671 baris)

### `math/BitcastNode.js` — 156 baris
- **Fungsi:** This node represents an operation that reinterprets the bit representation of a value in one type as a value in another type.
- **API penting:** class BitcastNode extends Node; export: bitcast, floatBitsToInt, floatBitsToUint, intBitsToFloat, uintBitsToFloat, (default); method: generateNodeType, generate; stage: generate
- **Jebakan/pelajaran:** Operator/MathNode adalah DSL: a.add(b) bukan JS number. Promosi tipe int/float/vec otomatis tapi bisa mengejutkan; div/mod nol & pow negatif = NaN.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const uintBitsToFloat = ( value ) => new BitcastNode( value, 'float', 'uint' );`
### `math/BitcountNode.js` — 425 baris
- **Fungsi:** This node represents an operation that counts the bits of a piece of shader data.
- **API penting:** class BitcountNode extends MathNode; export: countTrailingZeros, countLeadingZeros, countOneBits, (default); method: _resolveElementType, _returnDataNode, _createTrailingZerosBaseLayout, _createLeadingZerosBaseLayout, _createOneBitsBaseLayout, _createMainLayout, setup; stage: setup
- **Jebakan/pelajaran:** Operator/MathNode adalah DSL: a.add(b) bukan JS number. Promosi tipe int/float/vec otomatis tapi bisa mengejutkan; div/mod nol & pow negatif = NaN.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const countOneBits = /*@__PURE__*/ nodeProxyAssignable( BitcountNode, BitcountNode.COUNT_ONE_BITS ).setParameterLength( 1 )`
### `math/ConditionalNode.js` — 315 baris
- **Fungsi:** select(cond,a,b) ternary vektor/skalar.
- **API penting:** class ConditionalNode extends Node; export: select, (default); method: isCacheable, generateNodeType, setup, generate; stage: setup,generate
- **Jebakan/pelajaran:** Kondisi vektor menuntut nilai skalar/vektor cocok, else NodeError; kedua cabang tetap dievaluasi (bukan lazy) — hindari div berbahaya di cabang mati. (throw new NodeError( `TSL: select() with a vector condition ("${ condType }") requires scalar or vector values; TODO: If node property already exists return something else)
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: jebakan NaN klasik.
- **Ekor:** `export const select = /*@__PURE__*/ nodeProxy( ConditionalNode ).setParameterLength( 2, 3 ); ⏎ addMethodChaining( 'select', select );`
### `math/Hash.js` — 21 baris
- **Fungsi:** Generates a hash value in the range `[0, 1]` from the given seed.
- **API penting:** export: hash
- **Jebakan/pelajaran:** Operator/MathNode adalah DSL: a.add(b) bukan JS number. Promosi tipe int/float/vec otomatis tapi bisa mengejutkan; div/mod nol & pow negatif = NaN.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `return result.toFloat().mul( 1 / 2 ** 32 ); // Convert to range [0, 1) ⏎ }, { seed: 'uint', return: 'float' } );`
### `math/MathNode.js` — 1252 baris
- **Fungsi:** Semua fungsi math shader 1/2/3 argumen + konstanta PI/EPSILON/INFINITY(1e6!)/rand Fn.
- **API penting:** class MathNode extends Node; export: EPSILON, INFINITY, PI, PI2, TWO_PI, HALF_PI, all, any, radians, degrees, exp, exp2, log, log2, sqrt, inverseSqrt, floor, ceil …(+58 lagi, total 76); method: getInputType, generateNodeType, setup, generate, serialize, deserialize; stage: setup,generate,getInputType,serialize,deserialize
- **Jebakan/pelajaran:** INFINITY=1e6 bukan Infinity JS; PI2 & faceforward/inversesqrt deprecated r181; dFdx/fwidth hanya fragment; rand berbasis uv hash, bukan acak temporal. (@deprecated; @deprecated r181)
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI konsep: daftar ini = kamus GLSL/WGSL yang bisa ditiru di ShaderMaterial klasik.
- **Ekor:** `addMethodChaining( 'inverse', inverse ); ⏎ addMethodChaining( 'rand', rand );`
### `math/MathUtils.js` — 65 baris
- **Fungsi:** A function that remaps the `[0,1]` interval into the `[0,1]` interval. The corners are mapped to `0` and the center to `1`. Reference: {@link https://iquilezles.org/articles/functions/}.
- **API penting:** export: parabola, gain, pcurve, sinc
- **Jebakan/pelajaran:** Operator/MathNode adalah DSL: a.add(b) bukan JS number. Promosi tipe int/float/vec otomatis tapi bisa mengejutkan; div/mod nol & pow negatif = NaN.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `return sin( arg ).div( arg ); ⏎ };`
### `math/OperatorNode.js` — 735 baris
- **Fungsi:** Operator aritmatika/logika/bit/shift + increment/decrement sebagai node (add/sub/mul/div/mod/equal/and/or/xor...).
- **API penting:** class OperatorNode extends Node; export: add, sub, mul, div, mod, equal, notEqual, lessThan, greaterThan, lessThanEqual, greaterThanEqual, and, or, not, xor, bitAnd, bitNot, bitOr …(+8 lagi, total 26); method: getOperatorMethod, generateNodeType, generate, serialize, deserialize; stage: generate,serialize,deserialize
- **Jebakan/pelajaran:** Tidak ada operator JS overloading: a+b pada node = NaN/string; harus a.add(b). Perbandingan menghasilkan bool node untuk select/If.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: jebakan nomor satu pemula TSL.
- **Ekor:** `addMethodChaining( 'increment', increment ); ⏎ addMethodChaining( 'decrement', decrement );`
### `math/PackFloatNode.js` — 126 baris
- **Fungsi:** This node represents an operation that packs floating-point values of a vector into an unsigned 32-bit integer
- **API penting:** class PackFloatNode extends Node; export: packSnorm2x16, packUnorm2x16, packHalf2x16, packSnorm4x8, packUnorm4x8, (default); method: generateNodeType, generate; stage: generate
- **Jebakan/pelajaran:** Operator/MathNode adalah DSL: a.add(b) bukan JS number. Promosi tipe int/float/vec otomatis tapi bisa mengejutkan; div/mod nol & pow negatif = NaN.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const packUnorm4x8 = /*@__PURE__*/ nodeProxyAssignable( PackFloatNode, 'unorm', null, { layout: '4x8' } ).setParameterLengt`
### `math/Packed4x8IntegerNode.js` — 401 baris
- **Fungsi:** Represents one of the built-in functions of WGSL's `packed_4x8_integer_dot_product` language extension. If the extension is not available, the node falls back to an emulation with plain integer bit operations.
- **API penting:** class Packed4x8IntegerNode extends Node; export: dot4U8Packed, dot4I8Packed, pack4xI8, pack4xU8, pack4xI8Clamp, pack4xU8Clamp, unpack4xI8, unpack4xU8, (default); method: getInputType, generateNodeType, _getEmulatedFn, setup, generate, serialize, deserialize; stage: setup,generate,getInputType,serialize,deserialize
- **Jebakan/pelajaran:** Operator/MathNode adalah DSL: a.add(b) bukan JS number. Promosi tipe int/float/vec otomatis tapi bisa mengejutkan; div/mod nol & pow negatif = NaN.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const unpack4xU8 = /*@__PURE__*/ nodeProxyAssignable( Packed4x8IntegerNode, Packed4x8IntegerNode.UNPACK4X_U8 ).setParameter`
### `math/TriNoise3D.js` — 51 baris
- **Fungsi:** Generates a noise value from the given position, speed and time parameters.
- **API penting:** export: triNoise3D
- **Jebakan/pelajaran:** Operator/MathNode adalah DSL: a.add(b) bukan JS number. Promosi tipe int/float/vec otomatis tapi bisa mengejutkan; div/mod nol & pow negatif = NaN.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `return rz; ⏎ }, { position: 'vec3', speed: 'float', time: 'float', return: 'float' } );`
### `math/UnpackFloatNode.js` — 124 baris
- **Fungsi:** This node represents an operation that unpacks values from a 32-bit unsigned integer, reinterpreting the results as a floating-point vector
- **API penting:** class UnpackFloatNode extends Node; export: unpackSnorm2x16, unpackUnorm2x16, unpackHalf2x16, unpackSnorm4x8, unpackUnorm4x8, (default); method: generateNodeType, generate; stage: generate
- **Jebakan/pelajaran:** Operator/MathNode adalah DSL: a.add(b) bukan JS number. Promosi tipe int/float/vec otomatis tapi bisa mengejutkan; div/mod nol & pow negatif = NaN.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI (konsep) — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const unpackUnorm4x8 = /*@__PURE__*/ nodeProxyAssignable( UnpackFloatNode, 'unorm', null, { layout: '4x8' } ).setParameterL`

## parsers (2 file, 193 baris)

### `parsers/GLSLNodeFunction.js` — 168 baris
- **Fungsi:** Parse signature GLSL (tipe, qualifier, layout) jadi NodeFunction.
- **API penting:** class GLSLNodeFunction extends NodeFunction; export: (default); method: getCode
- **Jebakan/pelajaran:** Throw bila bukan kode GLSL; subset sintaks saja. (throw new Error( 'THREE.FunctionNode: Function is not a GLSL code.' );)
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH.
- **Ekor:** `} ⏎ export default GLSLNodeFunction;`
### `parsers/GLSLNodeParser.js` — 25 baris
- **Fungsi:** A GLSL node parser.
- **API penting:** class GLSLNodeParser extends NodeParser; export: (default); method: parseFunction
- **Jebakan/pelajaran:** Parser GLSL untuk glslFn; hanya jalur WebGL, bukan WGSL.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default GLSLNodeParser;`

## pmrem (2 file, 581 baris)

### `pmrem/PMREMNode.js` — 391 baris
- **Fungsi:** Generate PMREM sebagai node (updateFromTexture, dispose).
- **API penting:** class PMREMNode extends Node; export: pmremTexture, (default); method: value, updateFromTexture, updateBefore, setup, dispose; stage: setup,updateBefore
- **Jebakan/pelajaran:** Render banyak mip+blur GGX; dispose wajib agar target bebas.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH: lakukan sekali di awal, bukan per shot.
- **Ekor:** `*/ ⏎ export const pmremTexture = /*@__PURE__*/ nodeProxy( PMREMNode ).setParameterLength( 1, 3 );`
### `pmrem/PMREMUtils.js` — 190 baris
- **Fungsi:** Returns the mip level of a PMREM that has been prefiltered for the given roughness. Uses the inverse of `PMREMGenerator.lodToRoughness()`.
- **API penting:** export: roughnessToMip, sphericalGaussianBlur, ggxConvolution, ggxIntegration
- **Jebakan/pelajaran:** PMREM = prefilter env sekali, tapi generate-nya render banyak mip; di CPU lakukan sekali & cache, jangan per frame.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH — lihat catatan kelompok di atas.
- **Ekor:** `return vec4( prefilteredColor.div( totalWeight ), 1.0 ); ⏎ } );`

## procedural (1 file, 22 baris)

### `procedural/Checker.js` — 22 baris
- **Fungsi:** Creates a 2x2 checkerboard pattern that can be used as procedural texture data.
- **API penting:** export: checker
- **Jebakan/pelajaran:** Prosedural murah & tanpa tekstur; aliasing tanpa filtering, perlu fwidth/AA manual.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return result.sign(); ⏎ }, { coord: 'vec2', return: 'float' } );`

## shapes (1 file, 33 baris)

### `shapes/Shapes.js` — 33 baris
- **Fungsi:** Generates a circle based on the uv coordinates.
- **API penting:** export: shapeCircle
- **Jebakan/pelajaran:** Shape SDF-ish dari UV; tepi aliasing, butuh smoothstep/fwidth.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return alpha; ⏎ } );`

## tsl (2 file, 1426 baris)

### `tsl/TSLBase.js` — 36 baris
- **Fungsi:** Re-export fondasi TSL (Property/Var/StackNode dll) + addNodeElement yang sudah dihapus.
- **API penting:** export: addNodeElement
- **Jebakan/pelajaran:** addNodeElement hanya warn 'removed in favor of tree-shaking' — kode lama yang memanggilnya diam-diam tak mendaftarkan apa-apa. (TODO: Separate Material Properties in other file; TODO: Maybe rename .toVar() -> .var())
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: pelajaran tree-shaking; impor nama eksplisit.
- **Ekor:** `warn( 'TSL: AddNodeElement has been removed in favor of tree-shaking. Trying add', name ); ⏎ }`
### `tsl/TSLCore.js` — 1390 baris
- **Fungsi:** Mesin DSL: Proxy swizzle xyzw/rgba/stpq, nodeObject/nodeProxy/nodeImmutable, ConvertType (float/vec3/mat4/color...), Fn+layout, If/Switch/Stack, addMethodChaining, cache konstanta.
- **API penting:** class ShaderCallNodeInternal extends Node, ShaderNodeInternal extends Node, FnNode extends Node; export: addMethodChaining, defined, getConstNodeType, ShaderNode, nodeObject, nodeObjectAssignable, nodeObjects, nodeArray, nodeProxy, nodeImmutable, nodeProxyAssignable, nodeProxyConstructor, Fn, setCurrentStack, getCurrentStack, If, Switch, Stack …(+23 lagi, total 41); method: isCacheable, generateNodeType, getElementType, getMemberType, call, setupOutput, getOutputNode, generate, build, setLayout, getLayout, setup, once; stage: setup,generate
- **Jebakan/pelajaran:** currentStack global: If/Fn di luar Stack/Fn melempar 'Stack already defined'/stack kosong; konstanta kecil di-cache bersama (jangan mutasi). (throw new Error( `THREE.TSL: Node element ${ name } is not a function` );; throw new Error( 'Stack already defined.' );)
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI: inilah bahasa TSL; chaining .add/.mul/.toVar/.once menentukan duplikasi vs reuse kode shader.
- **Ekor:** `addMethodChaining( 'element', element ); ⏎ addMethodChaining( 'convert', convert );`

## utils (31 file, 4273 baris)

### `utils/ArrayElementNode.js` — 108 baris
- **Fungsi:** Base class for representing element access on an array-like node data structures.
- **API penting:** class ArrayElementNode extends Node; export: (default); method: isCacheable, getScope, generateNodeType, getMemberType, generate; stage: generate
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default ArrayElementNode;`
### `utils/ConvertNode.js` — 100 baris
- **Fungsi:** This module is part of the TSL core and usually not used in app level code. It represents a convert operation during the shader generation process meaning it converts the data type of a node to a target data type.
- **API penting:** class ConvertNode extends Node; export: (default); method: generateNodeType, serialize, deserialize, generate; stage: generate,serialize,deserialize
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default ConvertNode;`
### `utils/CubeMapNode.js` — 237 baris
- **Fungsi:** This node can be used to automatically convert environment maps in the equirectangular format into the cube map format.
- **API penting:** class CubeMapNode extends Node; export: cubeMapNode, (default); method: updateBefore, setup; stage: setup,updateBefore
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const cubeMapNode = /*@__PURE__*/ nodeProxy( CubeMapNode ).setParameterLength( 1 );`
### `utils/DebugNode.js` — 83 baris
- **Fungsi:** debug(node,callback) menyisipkan callback saat analyze/generate.
- **API penting:** class DebugNode extends Node; export: debug, (default); method: generateNodeType, setup, analyze, generate; stage: setup,analyze,generate
- **Jebakan/pelajaran:** Callback jalan saat build, bukan per piksel — sering disalahpahami.
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH-SEDANG: debug graf.
- **Ekor:** `export const debug = ( node, callback = null ) => new DebugNode( nodeObject( node ), callback ).toStack(); ⏎ addMethodChaining( 'debug', debug );`
### `utils/Discard.js` — 24 baris
- **Fungsi:** Represents a `discard` shader operation in TSL.
- **API penting:** export: Discard, Return
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `export const Return = () => expression( 'return' ).toStack(); ⏎ addMethodChaining( 'discard', Discard );`
### `utils/EquirectUV.js` — 52 baris
- **Fungsi:** TSL function for creating an equirect uv node. Can be used to compute texture coordinates for projecting an equirectangular texture onto a mesh for using it as the scene's background. ```js scene.backgroundNode = texture…
- **API penting:** export: equirectUV, equirectDirection
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return vec3( x, y, z ); ⏎ } );`
### `utils/EventNode.js` — 229 baris
- **Fungsi:** Callback CPU pada fase update: OnFrameUpdate/OnObjectUpdate/OnBeforeRenderPipeline dll.
- **API penting:** class EventNode extends Node; export: OnObjectUpdate, OnMaterialUpdate, OnFrameUpdate, OnAfterObjectUpdate, OnBeforeObjectUpdate, OnBeforeMaterialUpdate, OnBeforeFrameUpdate, OnBeforeRenderPipeline, OnAfterRenderPipeline, (default); method: isCacheable, setup, update, updateBefore, updateAfter; stage: setup,update,updateBefore,updateAfter
- **Jebakan/pelajaran:** Callback JS per objek/frame bisa jadi bottleneck & sumber non-determinisme render offline.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: hook animasi prosedural.
- **Ekor:** `*/ ⏎ export const OnAfterRenderPipeline = ( callback ) => createEvent( EventNode.AFTER_RENDER_PIPELINE, callback );`
### `utils/FlipNode.js` — 106 baris
- **Fungsi:** This module is part of the TSL core and usually not used in app level code. It represents a flip operation during the shader generation process meaning it flips normalized values with the following formula: ``` x = 1 - x…
- **API penting:** class FlipNode extends Node; export: (default); method: generateNodeType, generate; stage: generate
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default FlipNode;`
### `utils/FunctionOverloadingNode.js` — 176 baris
- **Fungsi:** This class allows to define multiple overloaded versions of the same function. Depending on the parameters of the function call, the node picks the best-fit overloaded version.
- **API penting:** class FunctionOverloadingNode extends Node; export: overloadingFn, (default); method: isCacheable, generateNodeType, getCandidateFn, setup; stage: setup
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi. Bukti file: throw new Error( 'THREE.FunctionOverloadingNode: FunctionNode must be a layout.' );.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const overloadingFn = ( functionNodes ) => ( ...params ) => overloadingBaseFn( functionNodes, ...params );`
### `utils/JoinNode.js` — 117 baris
- **Fungsi:** This module is part of the TSL core and usually not used in app level code. It represents a join operation during the shader generation process. For example in can compose/join two single floats into a `vec2` type.
- **API penting:** class JoinNode extends Node; export: (default); method: generateNodeType, generate; stage: generate
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default JoinNode;`
### `utils/LoopNode.js` — 395 baris
- **Fungsi:** Loop TSL: Loop(count,({i})=>), rentang, kondisi, Break/Continue.
- **API penting:** class LoopNode extends Node; export: Loop, Continue, Break, (default); method: isCacheable, getVarName, getProperties, _getInternalParams, setup, generate; stage: setup,generate
- **Jebakan/pelajaran:** Batas loop dinamis & break di WGSL/GLSL beda ketat; variabel loop i bertipe int.
- **Relevansi WebGPU/TSL untuk render CPU kita:** TINGGI konsep: raymarch/noise iteratif — biaya linear di CPU.
- **Ekor:** `* @param {Object<string, Node>} inputs - The loop variables of the current `Loop()` call, keyed by their name. ⏎ */`
### `utils/MatcapUV.js` — 22 baris
- **Fungsi:** TSL function for creating a matcap uv node. Can be used to compute texture coordinates for projecting a matcap onto a mesh. Used by {@link MeshMatcapNodeMaterial}.
- **API penting:** export: matcapUV
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return vec2( x.dot( normalView ), y.dot( normalView ) ).mul( 0.495 ).add( 0.5 ); // 0.495 to remove artifacts caused by undersized ⏎ } ).once( [ 'NORMAL', 'VERTEX' ] )().toVar( 'matcapUV' );`
### `utils/MaxMipLevelNode.js` — 103 baris
- **Fungsi:** A special type of uniform node that computes the maximum mipmap level for a given texture node. ```js const level = maxMipLevel( textureNode ); ```
- **API penting:** class MaxMipLevelNode extends UniformNode; export: maxMipLevel, (default); method: textureNode, texture, update; stage: update
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const maxMipLevel = /*@__PURE__*/ nodeProxy( MaxMipLevelNode ).setParameterLength( 1 );`
### `utils/MemberNode.js` — 138 baris
- **Fungsi:** Base class for representing member access on an object-like node data structures.
- **API penting:** class MemberNode extends Node; export: (default); method: isCacheable, getScope, hasMember, generateNodeType, getMemberType, generate; stage: generate
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default MemberNode;`
### `utils/Oscillators.js` — 41 baris
- **Fungsi:** Generates a sine wave oscillation based on a timer.
- **API penting:** export: oscSine, oscSquare, oscTriangle, oscSawtooth
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const oscSawtooth = ( t = time ) => t.fract();`
### `utils/Packing.js` — 64 baris
- **Fungsi:** Packs a normal vector into a color value.
- **API penting:** export: packNormalToRGB, unpackRGBToNormal, unpackNormal, directionToColor, colorToDirection
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi. Bukti file: @deprecated since r185. Use {@link packNormalToRGB} instead.; @deprecated r185.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return unpackRGBToNormal( node ); ⏎ };`
### `utils/PostProcessingUtils.js` — 170 baris
- **Fungsi:** Returns `true` if the given depth value belongs to the background, i.e. the cleared far plane. Takes the renderer's reversed depth buffer into account.
- **API penting:** export: isBackgroundDepth, getViewPosition, getScreenPosition, getScreenPositionFromClip, getNormalFromDepth, interleavedGradientNoise, vogelDiskSample
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return vec2( cos( theta ), sin( theta ) ).mul( r ); ⏎ }, { sampleIndex: 'int', samplesCount: 'int', phi: 'float', return: 'vec2' } );`
### `utils/RTTNode.js` — 372 baris
- **Fungsi:** Render node (QuadMesh) ke tekstur: autoResize, resolutionScale, convertToTexture.
- **API penting:** class RTTNode extends TextureNode; export: rtt, convertToTexture, (default); method: autoResize, setup, setSize, setResolutionScale, getResolutionScale, value, updateBefore, clone, dispose; stage: setup,updateBefore
- **Jebakan/pelajaran:** Quad pass per RTT; ukuran mengikuti viewport bila autoResize.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG: bake prosedural jadi tekstur untuk hemat per-frame.
- **Ekor:** `return rtt( node, ...params ); ⏎ };`
### `utils/ReflectorNode.js` — 658 baris
- **Fungsi:** Cermin planar: virtual camera, render target, bounces, depth opsional, resolutionScale.
- **API penting:** class ReflectorNode extends TextureNode, ReflectorBaseNode extends Node; export: reflector, (default); method: reflector, target, getDepthNode, setup, clone, dispose, isCacheable, _updateResolution, getVirtualCamera, getRenderTarget, updateReference, updateBefore, resolution; stage: setup,updateBefore
- **Jebakan/pelajaran:** Render scene ekstra per reflector per bounce; deprecated r180 sebagian; depth hanya bila {depth:true} else throw. (throw new Error( 'THREE.ReflectorNode: Depth node can only be requested when the reflector is created with { d; @deprecated r180)
- **Relevansi WebGPU/TSL untuk render CPU kita:** RENDAH di CPU: cermin = render ulang; batasi resolusi/target.
- **Ekor:** `export const reflector = ( parameters ) => new ReflectorNode( parameters ); ⏎ export default ReflectorNode;`
### `utils/Remap.js` — 48 baris
- **Fungsi:** This node allows to remap a node value from one range into another. E.g a value of `0.4` in the range `[ 0.3, 0.5 ]` should be remapped into the normalized range `[ 0, 1 ]`. `remap` takes care of that and converts the or…
- **API penting:** export: remap, remapClamp
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `addMethodChaining( 'remap', remap ); ⏎ addMethodChaining( 'remapClamp', remapClamp );`
### `utils/RotateNode.js` — 180 baris
- **Fungsi:** Applies a rotation to the given position node.
- **API penting:** class RotateNode extends Node; export: rotate, (default); method: customCacheKey, setOrder, getOrder, generateNodeType, setup, serialize, deserialize; stage: setup,serialize,deserialize
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const rotate = /*@__PURE__*/ nodeProxy( RotateNode ).setParameterLength( 2, 3 );`
### `utils/SampleNode.js` — 97 baris
- **Fungsi:** Class representing a node that samples a value using a provided callback function.
- **API penting:** class SampleNode extends Node; export: sample, (default); method: isCacheable, setup, sample; stage: setup
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const sample = ( callback, uv = null ) => new SampleNode( callback, nodeObject( uv ) );`
### `utils/SetNode.js` — 108 baris
- **Fungsi:** This module is part of the TSL core and usually not used in app level code. `SetNode` represents a set operation which means it is used to implement any `setXYZW()`, `setRGBA()` and `setSTPQ()` method invocations on node…
- **API penting:** class SetNode extends Node; export: (default); method: generateNodeType, generate; stage: generate
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default SetNode;`
### `utils/SplitNode.js` — 185 baris
- **Fungsi:** This module is part of the TSL core and usually not used in app level code. `SplitNode` represents a property access operation which means it is used to implement any `.xyzw`, `.rgba` and `stpq` usage on node objects. Fo…
- **API penting:** class SplitNode extends Node; export: (default); method: isCacheable, getVectorLength, getComponentType, generateNodeType, getScope, generate, serialize, deserialize; stage: generate,serialize,deserialize
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `} ⏎ export default SplitNode;`
### `utils/SpriteSheetUV.js` — 35 baris
- **Fungsi:** TSL function for computing texture coordinates for animated sprite sheets. ```js const uvNode = spritesheetUV( vec2( 6, 6 ), uv(), time.mul( animationSpeed ) ); material.colorNode = texture( spriteSheet, uvNode ); ```
- **API penting:** export: spritesheetUV
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return uvNode.add( uvFrameOffset ).mul( scale ); ⏎ } );`
### `utils/SpriteUtils.js` — 98 baris
- **Fungsi:** This can be used to achieve a billboarding behavior for flat meshes. That means they are oriented always towards the camera. ```js material.vertexNode = billboarding(); ```
- **API penting:** export: billboarding
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return cameraProjectionMatrix.mul( modelViewMatrix ).mul( positionGeometry ); ⏎ } );`
### `utils/StorageArrayElementNode.js` — 143 baris
- **Fungsi:** This class enables element access on instances of {@link StorageBufferNode}. In most cases, it is indirectly used when accessing elements with the {@link StorageBufferNode#element} method. ```js const position = position…
- **API penting:** class StorageArrayElementNode extends ArrayElementNode; export: storageElement, (default); method: storageBufferNode, getMemberType, setup, generate; stage: setup,generate
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const storageElement = /*@__PURE__*/ nodeProxy( StorageArrayElementNode ).setParameterLength( 2 );`
### `utils/Timer.js` — 26 baris
- **Fungsi:** Represents the elapsed time in seconds.
- **API penting:** export: time, deltaTime, frameId
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const frameId = /*@__PURE__*/ uniform( 0, 'uint' ).setGroup( renderGroup ).onRenderUpdate( ( frame ) => frame.frameId );`
### `utils/TriplanarTextures.js` — 65 baris
- **Fungsi:** TSL function for creating a triplanar textures node. Can be used for triplanar texture mapping. ```js material.colorNode = triplanarTexture( texture( diffuseMap ) ); ```
- **API penting:** export: triplanarTextures, triplanarTexture
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `*/ ⏎ export const triplanarTexture = ( ...params ) => triplanarTextures( ...params );`
### `utils/UVUtils.js` — 67 baris
- **Fungsi:** Replaces the default UV coordinates used in texture lookups. ```js material.contextNode = replaceDefaultUV( ( textureNode ) => { // ... return customUVCoordinates; } ); ```
- **API penting:** export: replaceDefaultUV, rotateUV, spherizeUV
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return uv.add( delta.mul( deltaOffset ) ); ⏎ }, { uv: 'vec2', strength: 'float', center: 'vec2', return: 'vec2' } );`
### `utils/ViewportUtils.js` — 26 baris
- **Fungsi:** A special version of a screen uv function that involves a depth comparison when computing the final uvs. The function mitigates visual errors when using viewport texture nodes for refraction purposes. Without this functi…
- **API penting:** export: viewportSafeUV
- **Jebakan/pelajaran:** Util campuran: RTT/reflector = render ekstra (mahal CPU); loop/convert/split/join adalah plumbing compiler, bukan API aplikasi.
- **Relevansi WebGPU/TSL untuk render CPU kita:** SEDANG — lihat catatan kelompok di atas.
- **Ekor:** `return finalUV; ⏎ } );`

## Verifikasi akhir

Total file .js dibaca: **220**; total baris: **46444** (jumlah wc -l per file di atas). Ditambah `materialx/DISCLAIMER.md` (lisensi Apache-2.0) = 221 file di folder. Tidak ada file .js lain di subfolder mana pun (find rekursif).
