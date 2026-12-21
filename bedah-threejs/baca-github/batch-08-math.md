# Batch GitHub 8 — src/math + src/math/interpolants (2026-12-21)

Metode: folder `tree/dev/src/math` dibuka dulu, lalu file dibuka satu
per satu dari halaman blob GitHub branch `dev` (`browser.open` saja,
ditambah `browser.find` di halaman yang sama untuk verifikasi nomor
baris terakhir/export/import). Tanpa clone, tanpa instal, tanpa
menjalankan script repo. Pembanding lokal: three 0.187.0 di
`~/workspace/motion_video/practice/exporter/node_modules/three/src/math/`.

## Status jujur: 24 penuh, 3 terpotong ekstraktor, 2 belum terbaca

- Folder dev `src/math` terdaftar PENUH di ekstraksi: 24 file
  (Box2, Box3, Color, ColorManagement, Cylindrical, Euler, Frustum,
  FrustumArray, Interpolant, Line3, MathUtils, Matrix2, Matrix3,
  Matrix4, Plane, Quaternion, Ray, Sphere, Spherical,
  SphericalHarmonics3, Triangle, Vector2, Vector3, Vector4) +
  folder `interpolants/`. Empat file di luar daftar tugas
  (ColorManagement, FrustumArray, Interpolant, Matrix2) ikut dibaca
  supaya folder tuntas.
- Folder `interpolants/` di ekstraksi hanya menampilkan 1 entri
  (QuaternionLinearInterpolant.js). Empat file lain (Linear, Cubic,
  Discrete, Bezier) dibuka langsung dari halaman blob-nya dan
  terbukti ada di dev. Jadi interpolants dev = 5 file, sama dengan
  lokal (BezierInterpolant tidak disebut di tugas tapi ada di
  keduanya).
- TERPOTONG: ekstraktor halaman blob memotong kode tepat di baris
  kode 1000 (daftar nomor baris berhenti di 1000, isi berhenti di
  tengah file, `export` tidak ditemukan). Kena 3 file >1000 baris:
  Vector3, Vector4, Matrix4. Jumlah baris dev totalnya TIDAK bisa
  dipastikan dari blob; ekornya (method sesudah baris 1000) belum
  terverifikasi dari GitHub.
- BELUM TERBACA dari dev pada run ini (2 file):
  - `Vector2.js` — `browser.open` pertama mengembalikan 429
    (rate limit upstream); permintaan yang gagal tidak diulang.
  - `Matrix3.js` — `browser.open` dengan `line_start` di luar
    jangkauan gagal (halaman ekstraksinya 865 baris); permintaan
    yang gagal tidak diulang dengan argumen diubah.
  Ringkasan dua file itu di bawah berasal dari lokal 0.187.0 saja.
  Batch ini perlu dilanjutkan pada run berikutnya untuk Vector2
  dan Matrix3, plus ekor Vector3/Vector4/Matrix4 bila ada cara
  membaca blob >1000 baris.
- Untuk file besar <1000 baris, "penuh" berarti ekstraksi halaman
  memuat seluruh file sampai `export` dan nomor baris terakhir
  terverifikasi; pembacaan dilakukan per file (kepala/ekor +
  `browser.find` untuk import/method kunci), bukan paging ulang
  tiap baris tengah. Klaim beda di bawah dibatasi pada bagian yang
  terbaca + selisih jumlah baris.
- Pola umum: dev hanya sedikit di depan 0.187.0. Selisih baris
  kebanyakan +1..+6 dan dari bagian yang terbaca berupa dokumentasi
  JSDoc. Satu-satunya perubahan kode yang terlihat jelas:
  Box3 mengangkat konstanta `_aabbAxes`. Tidak terlihat perubahan
  API pada file yang terbaca.

## Tabel utama

| File | Baris dev | Lokal 0.187.0 | Status | Method penting / isi | Beda dev vs lokal |
|---|---:|---:|---|---|---|
| Vector2.js | ? | 870 | BELUM (429) | (lokal) set/setScalar/setX/setY, add/sub/multiply/divide (+Scalar/Vectors/ScaledVector), applyMatrix3, min/max/clamp/clampScalar/clampLength, floor/ceil/round/roundToZero, negate, dot, cross (skalar z), lengthSq/length/manhattanLength, normalize, angle/angleTo, distanceTo/distanceToSquared/manhattanDistanceTo, setLength, lerp/lerpVectors, equals, fromArray/toArray/fromBufferAttribute, rotateAround, random; getter width/height = alias x/y; isVector2. | Belum bisa dibandingkan dari dev. |
| Vector3.js | >1000 | 1263 | TERPOTONG di baris kode 1000 (berhenti di komentar sesudah `setFromSpherical`) | set/setScalar/setX/Y/Z, add/sub/multiply/divide keluarga lengkap, applyEuler/applyAxisAngle/applyMatrix3/applyNormalMatrix/applyMatrix4/applyQuaternion, project/unproject (NDC↔world), transformDirection, clamp keluarga, dot, lengthSq/length/manhattanLength, normalize/setLength, lerp/lerpVectors, cross/crossVectors, projectOnVector/projectOnPlane, reflect, angleTo, distanceTo keluarga, manhattanDistanceTo, setFromSpherical (terbaca). `set(x,y)` mempertahankan z lama (sprite.scale). | Bagian terbaca (s.d. ~baris 1000) sama dengan lokal, import sama (`clamp`, `Quaternion`). Ekor lokal yang BELUM terverifikasi di dev: setFromSphericalCoords, setFromCylindrical(+Coords), setFromMatrixPosition/Scale/Column/Matrix3Column, setFromEuler, setFromColor, equals, fromArray/toArray/fromBufferAttribute, random, randomDirection, export. |
| Vector4.js | >1000 | 1063 | TERPOTONG di baris kode 1000 (berhenti di komentar sesudah `fromArray`) | x/y/z/w (w default 1), width=z/height=w, set keluarga, add/sub/multiply/divide keluarga, applyMatrix4, setAxisAngleFromQuaternion/setAxisAngleFromRotationMatrix, setFromMatrixPosition, clamp keluarga, dot, length keluarga, normalize/setLength, lerp/lerpVectors, equals, fromArray (terbaca). copy menerima Vector3 (w diisi 1 bila undefined). | Bagian terbaca sama dengan lokal, import sama (`clamp`). Ekor lokal belum terverifikasi di dev: toArray, fromBufferAttribute, random, export. Karena lokal hanya 1063, potongan ekornya pendek. |
| Matrix2.js | 128 | 128 | PENUH | Sangat minimal: constructor row-major (identity bila tanpa argumen), identity, fromArray (column-major), set; elements column-major; isMatrix2; `export class` inline. Tidak ada clone/copy/multiply/determinant/invert. | Identik jumlah baris; isi terbaca sama. |
| Matrix3.js | ? | 628 | BELUM (line_start invalid; halaman ekstraksi 865 baris) | (lokal) set/identity/copy, extractBasis, setFromMatrix4, multiply/premultiply/multiplyMatrices/multiplyScalar, determinant, invert, transpose, getNormalMatrix, transposeIntoArray, setUvTransform, scale/rotate/translate, makeTranslation/makeRotation/makeScale, equals, fromArray/toArray, clone; import `warnOnce`. | Belum bisa dibandingkan dari dev. |
| Matrix4.js | >1000 | 1332 | TERPOTONG di baris kode 1000 (berhenti tepat di signature `makeShear`) | set/identity/clone/copy/copyPosition/setFromMatrix3, extractBasis/makeBasis/extractRotation, makeRotationFromEuler/Quaternion, lookAt, multiply/premultiply/multiplyMatrices/multiplyScalar, determinant/determinantAffine, transpose, setPosition, invert, scale, getMaxScaleOnAxis, makeTranslation (terima Vector3), makeRotationX/Y/Z/Axis, makeScale, makeShear (signature terbaca). | Posisi `makeShear` di dev sama dengan lokal (lokal baris 998), jadi s.d. baris 1000 tidak ada geser besar. Ekor lokal belum terverifikasi di dev: isi makeShear, compose, decompose, makePerspective (coordinateSystem + reversedDepth di lokal), makeOrthographic, equals, fromArray/toArray, export. |
| Quaternion.js | 908 | 908 | PENUH | x/y/z/w dengan _onChangeCallback, set/clone/copy, setFromEuler/setFromAxisAngle/setFromRotationMatrix/setFromUnitVectors, angleTo, rotateTowards, identity, invert, conjugate, dot, lengthSq/length, normalize, multiply/premultiply/multiplyQuaternions, slerp/slerpQuaternions, random (Shoemake), equals, fromArray/toArray/fromBufferAttribute, toJSON; statik slerpFlat + multiplyQuaternionsFlat untuk buffer animasi. | Identik jumlah baris; ekor terbaca sama persis dengan lokal. |
| Euler.js | 454 | 449 | PENUH | x/y/z/order dengan _onChangeCallback (sinkron ke Quaternion Object3D), set/clone/copy, setFromRotationMatrix (6 order, clamp asin, warn order tak dikenal), setFromQuaternion, setFromVector3, reorder (buang info revolusi), equals, fromArray/toArray, `Euler.DEFAULT_ORDER='XYZ'`. | +5 baris; import sama, semua method sama, dari bagian terbaca selisihnya dokumentasi (penjelasan order/intrinsic di JSDoc). |
| Color.js | 973 | 967 | PENUH | set (hex/string/Color), setScalar, setHex/setRGB/setHSL/setStyle/setColorName (semua sadar colorSpace), copySRGBToLinear/copyLinearToSRGB + convert*, getHex/getHexString/getHSL/getRGB/getStyle, offsetHSL, add/addColors/addScalar/sub/multiply/multiplyScalar, lerp/lerpColors/lerpHSL (hue abu-abu ikut warna lain), setFromVector3, applyMatrix3, equals, fromArray/toArray/fromBufferAttribute, toJSON=hex, `Color.NAMES` (X11). | +6 baris; import sama (`clamp/euclideanModulo/lerp`, ColorManagement, SRGBColorSpace, warn), method sama, selisih terbaca berupa dokumentasi. |
| ColorManagement.js | 196 | 196 | PENUH | Objek singleton: enabled=true, workingColorSpace=LinearSRGB, convert, fromWorkingColorSpace/toWorkingColorSpace, getPrimaries/getTransfer/getLuminanceCoefficients, _getUnpackColorSpace, definisi spaces (sRGB, Linear-sRGB, dll. dengan matriks XYZ); export fungsi SRGBToLinear/LinearToSRGB. | Identik jumlah baris; ekor terbaca sama. |
| Box2.js | 381 | 381 | PENUH | min/max Vector2, set/setFromPoints/setFromCenterAndSize, clone/copy, makeEmpty/isEmpty (min=+Inf, max=-Inf), getCenter/getSize, expandByPoint/Vector/Scalar, containsPoint/containsBox, getParameter, intersectsBox, clampPoint, distanceToPoint, intersect (kosongkan bila tak overlap), union, translate, equals. | Identik jumlah baris; ekor terbaca sama. |
| Box3.js | 812 | 810 | PENUH | Seperti Box2 versi 3D plus setFromArray/setFromBufferAttribute/setFromObject (precise opsional), expandByObject, intersectsSphere/Plane/Triangle (SAT 13 sumbu via satForAxes), getBoundingSphere, applyMatrix4 (8 sudut), toJSON/fromJSON. | +2 baris dan ADA perubahan kode nyata: konstanta modul `_aabbAxes=[1,0,0,0,1,0,0,0,1]` diangkat keluar; lokal mengalokasikan array sumbu AABB itu di dalam `intersectsTriangle` tiap panggilan. Perilaku sama, alokasi lebih sedikit. |
| Sphere.js | 424 | 420 | PENUH | center/radius (radius negatif = kosong), set/setFromPoints (titik terjauh dari centroid), copy, isEmpty/makeEmpty, containsPoint, distanceToPoint, intersectsSphere/Box/Plane, clampPoint, getBoundingBox, applyMatrix4 (radius × getMaxScaleOnAxis), translate, expandByPoint, union, equals/clone, toJSON/fromJSON. | +4 baris; method dan ekor sama, selisih terbaca dokumentasi. |
| Plane.js | 400 | 397 | PENUH | normal + constant (persamaan n·p+constant=0), set/setComponents, setFromNormalAndCoplanarPoint/setFromCoplanarPoints, copy, normalize, negate, distanceToPoint/distanceToSphere, projectPoint, intersectLine/intersectsLine, intersectsBox/Sphere, coplanarPoint, applyMatrix4 (normal matrix opsional), translate (hanya constant), equals/clone, toJSON/fromJSON. | +3 baris; contoh JSDoc `optionalNormalMatrix` terbaca di dev; method sama. |
| Ray.js | 705 | 705 | PENUH | origin/direction (direction harus ternormalisasi), set/copy, at, lookAt, recast, closestPointToPoint, distanceToPoint/distanceSqToPoint, distanceSqToSegment, intersectSphere/intersectsSphere, distanceToPlane/intersectPlane/intersectsPlane, intersectBox/intersectsBox, intersectTriangle (watertight shear ala Woop dkk.: sumbu dominan, edge function bersama antar segitiga tetangga, backfaceCulling), applyMatrix4, equals/clone. | Identik jumlah baris; algoritma watertight `intersectTriangle` sudah ada di lokal 0.187.0, bukan hal baru dev. |
| Frustum.js | 296 | 294 | PENUH | 6 Plane, set/copy, setFromProjectionMatrix(m, coordinateSystem=WebGL, reversedDepth=false), intersectsObject (boundingSphere object, hormati frustumCulled di renderer), intersectsSprite, intersectsSphere, intersectsBox (sudut terjauh per plane), containsPoint, clone. | +2 baris; signature coordinateSystem/reversedDepth sama dengan lokal; selisih terbaca dokumentasi. |
| FrustumArray.js | 241 | 240 | PENUH | Kumpulan Frustum untuk ArrayCamera/XR: setFromArrayCamera, getFrustum, intersectsObject/Sprite/Sphere/Box dan containsPoint = true bila terlihat di kamera mana pun, copy/clone, coordinateSystem. | +1 baris; method sama. |
| Triangle.js | 540 | 538 | PENUH | a/b/c; statik getNormal/getBarycoord/containsPoint/getInterpolation/getInterpolatedAttribute/isFrontFacing; instans set/setFromPointsAndIndices/setFromAttributeAndIndices, clone/copy, getArea, getMidpoint, getNormal, getPlane, getBarycoord, getInterpolation, containsPoint, isFrontFacing, intersectsBox (delegasi Box3.intersectsTriangle), closestPointToPoint (Voronoi region Ericson, jaga sisi degenerat), equals. | +2 baris; urutan dan isi method terbaca sama. |
| Spherical.js | 148 | 147 | PENUH | radius/phi (dari sumbu +Y)/theta (dari +Z ke +X), set/copy, makeSafe (phi dijepit EPS dari kutub), setFromVector3/setFromCartesianCoords, clone. Pasangan Vector3.setFromSphericalCoords untuk OrbitControls. | +1 baris; dokumentasi theta terbungkus dua baris di dev. |
| Cylindrical.js | 120 | 120 | PENUH | radius (jarak di bidang x-z)/theta (dari +Z)/y, set/copy, setFromVector3/setFromCartesianCoords, clone. Tanpa makeSafe (tak ada kutub). | Identik; terbaca penuh dan sama. |
| MathUtils.js | 742 | 740 | PENUH | DEG2RAD/RAD2DEG, generateUUID, clamp, euclideanModulo, mapLinear, inverseLerp, lerp, damp (frame-rate independent), pingpong, smoothstep, smootherstep, randInt/randFloat/randFloatSpread, seededRandom, degToRad/radToDeg, isPowerOfTwo/ceilPowerOfTwo/floorPowerOfTwo, setQuaternionFromProperEuler (XYX/XZX/YXY/YZY/ZXZ/ZYZ), normalize/denormalize (typed array), getNormalizationScale; objek MathUtils + export bernama. Catatan: getNormalizationScale diexport bernama tapi TIDAK masuk objek MathUtils. | +2 baris; dokumentasi proper Euler (urutan rotasi a→b→c) terbaca di dev; daftar export sama persis. |
| Line3.js | 335 | 335 | PENUH | start/end, set/copy, getCenter, delta, distanceSq/distance, at, closestPointToPointParameter (clamp opsional), closestPointToPoint, distanceSqToLine3 (titik terdekat dua segmen), applyMatrix4, equals/clone. | Identik jumlah baris; ekor terbaca sama. |
| SphericalHarmonics3.js | 341 | 341 | PENUH | 9 koefisien Vector3 (band 0-2), set/zero, getAt (radiance), getIrradianceAt (konvolusi kosinus), add/addScaledSH, scale, lerp, equals/copy/clone, fromArray/toArray, statik getBasisAt (konstanta basis SH). Dipakai LightProbe. | Identik jumlah baris; ekor terbaca sama. |
| Interpolant.js | 321 | 320 | PENUH | Basis semua interpolant animasi: parameterPositions/sampleValues/valueSize/resultBuffer, evaluate (binary search interval + cache _cachedIndex, extrapolasi = copySampleValue_ ujung), getSettings_, copySampleValue_, interpolate_ abstrak, intervalChanged_ hook. | +1 baris; method sama. |

## interpolants/

| File | Baris dev | Lokal | Status | Isi | Beda |
|---|---:|---:|---|---|---|
| LinearInterpolant.js | 51 | 51 | PENUH | interpolate_ = campuran linear dua sampel per komponen. | Sama. |
| CubicInterpolant.js | 159 | 159 | PENUH | Catmull-Rom kubik; intervalChanged_ menghitung bobot tetangga; settings endingStart/endingEnd: ZeroCurvatureEnding (default), ZeroSlopeEnding, WrapAroundEnding. | Sama jumlah baris; ekor sama. |
| DiscreteInterpolant.js | 34 | 34 | PENUH | interpolate_ = copySampleValue_(i1-1), tahan nilai sebelumnya (keyframe step). | Sama, terbaca penuh. |
| QuaternionLinearInterpolant.js | 48 | 48 | PENUH | SLERP per kuaternion via Quaternion.slerpFlat, alpha=(t-t0)/(t1-t0). | Sama, terbaca penuh. |
| BezierInterpolant.js | 119 | 119 | PENUH | Interpolasi Bezier kubik dengan tangen (untuk glTF KHR_animation_pointer/cubic spline): cubicBezier, cubicBezierSlope, solveBezierParameter (Newton + clamp). | Sama jumlah baris; ekor sama. |

## Kesimpulan batch

- src/math dev praktis sama dengan 0.187.0 untuk pemakaian Jono:
  tidak ada API baru/hilang yang terlihat; perubahan kode nyata
  hanya hoisting `_aabbAxes` di Box3.intersectsTriangle; sisanya
  selisih +1..+6 baris dokumentasi (Euler, Color, Sphere, Plane,
  Frustum, Triangle, MathUtils, Spherical, FrustumArray,
  Interpolant).
- Yang patut diingat dari isi: Matrix2 sangat minimal (tanpa
  clone/multiply/invert — jangan harap API Matrix3); MathUtils
  getNormalizationScale hanya export bernama; Ray.intersectTriangle
  lokal sudah watertight; Frustum/Matrix4.makePerspective lokal
  sudah mendukung coordinateSystem WebGPU + reversedDepth;
  Quaternion/Euler sinkron lewat _onChangeCallback; Color.setStyle
  sadar colorSpace sehingga hex/CSS dianggap sRGB.
- Sisa pekerjaan jujur: Vector2 dan Matrix3 belum terbaca dari dev
  (429 dan line_start invalid pada run ini, tidak diulang sesuai
  aturan), dan ekor Vector3/Vector4/Matrix4 di atas baris kode
  1000 terpotong ekstraktor blob sehingga belum terverifikasi dari
  GitHub. PROGRES-GITHUB.md tidak disentuh.
