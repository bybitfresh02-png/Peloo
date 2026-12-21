# Progres Baca Baris Demi Baris three.js 0.187.0

Target: 1.260 file .js (src + examples/jsm), 418.624 baris.
Sumber: salinan lokal ~/workspace/motion_video/practice/exporter/node_modules/three (versi sama dengan repo GitHub mrdoob/three.js yang dicek 2026-12-21).

## Kumulatif
- Batch selesai: 1
- File terbaca penuh: 10 / 1.260
- Baris terbaca penuh: 7.119 / 418.624 = 1,70%

## Batch selesai
1. Inti (10 file, 7.119 baris): Three.js, Three.Core.js, constants.js, core/EventDispatcher.js, core/Object3D.js, core/BufferGeometry.js, core/BufferAttribute.js, scenes/Scene.js, cameras/Camera.js, cameras/PerspectiveCamera.js → batch-01-inti.md

## Rencana batch berikutnya
2. Materials: Material, MeshBasic/Lambert/Phong/Standard/Physical, ShaderMaterial, Points/Line/Sprite materials, Materials.js
3. Lights + shadows: Light, Ambient/Directional/Hemisphere/Point/Spot/RectArea, LightShadow dan turunannya
4. Renderers WebGL: WebGLRenderer + renderers/webgl/*, shaders ShaderLib/ShaderChunk/UniformsLib
5. Animation: AnimationMixer/Action/Clip, KeyframeTrack + tracks, PropertyBinding/Mixer, interpolants
6. Objects + geometries: Mesh, SkinnedMesh, Skeleton/Bone, InstancedMesh, geometries/*
7. Loaders inti + GLTFLoader dan loader penting examples
8. Math: Vector/Matrix/Quaternion/Euler/Color/Box/Sphere/Frustum/Ray/MathUtils
9. Textures + extras: Texture dan turunannya, curves, Shape/Path, PMREMGenerator
10. Examples/jsm penting: controls, postprocessing, objects (MarchingCubes dll), utils BufferGeometryUtils
11. Sisa src: audio, helpers, renderers WebGPU/nodes (220 file nodes), tsl
12. Sisa examples/jsm: sisanya sampai 1.260 file tuntas

Catatan kejujuran: progres hanya menghitung file yang benar-benar dibaca penuh per bagian. Katalog mesin sebelumnya (katalog.json) tidak dihitung sebagai bacaan baris demi baris.
