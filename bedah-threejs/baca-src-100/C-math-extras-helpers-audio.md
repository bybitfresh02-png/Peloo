# Baca Src 100% — Kelompok C: math + extras + helpers + audio

Sumber: `~/workspace/motion_video/practice/exporter/node_modules/three/src/` (three **0.187.0** dari package.json lokal). Semua `.js` rekursif di `math/`, `extras/` (termasuk `core/`, `curves/`, `lib/`), `helpers/`, `audio/` dibaca sampai ekor; tidak ada instal/clone/menjalankan script repo. Baris = hitungan baris nyata per file (splitlines, sama dengan `wc -l` total).


## math/ (+ interpolants/) — 29 file, 14.003 baris

### `math/Box2.js` — 381 baris
- **Fungsi:** AABB 2D: min/max Vector2, expand/union/intersect/contains/clamp/distance.
- **Kelas/ekspor:** Box2
- **API penting:** `constructor(min = new Vector2( + Infinity, + Infinity ), max = new Vector2( - Infinity, - Infinity )), set(min, max), setFromPoints(points), setFromCenterAndSize(center, size), clone(), copy(box), makeEmpty(), isEmpty(), getCenter(target), getSize(target), expandByPoint(point), expandByVector(vector), expandByScalar(scalar), containsPoint(point), containsBox(box), getParameter(point, target), intersectsBox(box), clampPoint(point, target), distanceToPoint(point), intersect(box), union(box), translate(offset), equals(box)`
- **Jebakan/pelajaran:** Kotak kosong = min +Inf, max -Inf (bukan nol); getCenter/getSize kotak kosong menghasilkan Inf/NaN. getParameter membagi ukuran — nol bila degenerate.

### `math/Box3.js` — 810 baris
- **Fungsi:** AABB 3D + setFromObject/expandByObject (traverse geometri), intersectsSphere/Plane/Triangle (SAT), applyMatrix4, toJSON.
- **Kelas/ekspor:** Box3
- **API penting:** `constructor(min = new Vector3( + Infinity, + Infinity, + Infinity ), max = new Vector3( - Infinity, - Infinity, - Infinity )), set(min, max), setFromArray(array), setFromBufferAttribute(attribute), setFromPoints(points), setFromCenterAndSize(center, size), setFromObject(object, precise = false), clone(), copy(box), makeEmpty(), isEmpty(), getCenter(target), getSize(target), expandByPoint(point), expandByVector(vector), expandByScalar(scalar), expandByObject(object, precise = false), containsPoint(point), containsBox(box), getParameter(point, target), intersectsBox(box), intersectsSphere(sphere), intersectsPlane(plane), intersectsTriangle(triangle), clampPoint(point, target), distanceToPoint(point), getBoundingSphere(target), intersect(box), union(box), applyMatrix4(matrix), translate(offset), equals(box), toJSON(), fromJSON(json), satForAxes(axes, v0, v1, v2, extents)`
- **Jebakan/pelajaran:** precise=true jauh lebih mahal (semua vertex) vs boundingBox geometri. applyMatrix4 mentransform 8 sudut lalu re-fit — kotak membesar saat rotasi, bukan OBB. setFromObject memanggil updateWorldMatrix sendiri.

### `math/Color.js` — 967 baris
- **Fungsi:** Warna RGB float working-space (linear), parse hex/CSS/HSL/nama, konversi color-space, lerp/lerpHSL, keyword table, Symbol.iterator.
- **Kelas/ekspor:** Color
- **API penting:** `hue2rgb(p, q, t), constructor(r, g, b), set(r, g, b), setScalar(scalar), setHex(hex, colorSpace = SRGBColorSpace), setRGB(r, g, b, colorSpace = ColorManagement.workingColorSpace), setHSL(h, s, l, colorSpace = ColorManagement.workingColorSpace), setStyle(style, colorSpace = SRGBColorSpace), setColorName(style, colorSpace = SRGBColorSpace), clone(), copy(color), copySRGBToLinear(color), copyLinearToSRGB(color), convertSRGBToLinear(), convertLinearToSRGB(), getHex(colorSpace = SRGBColorSpace), getHexString(colorSpace = SRGBColorSpace), getHSL(target, colorSpace = ColorManagement.workingColorSpace), getRGB(target, colorSpace = ColorManagement.workingColorSpace), getStyle(colorSpace = SRGBColorSpace), offsetHSL(h, s, l), add(color), addColors(color1, color2), addScalar(s), sub(color), multiply(color), multiplyScalar(s), lerp(color, alpha), lerpColors(color1, color2, alpha), lerpHSL(color, alpha), setFromVector3(v), applyMatrix3(m), equals(c), fromArray(array, offset = 0), toArray(array = [], offset = 0), fromBufferAttribute(attribute, index), toJSON()`
- **Jebakan/pelajaran:** Asimetri default: setHex/setStyle default SRGBColorSpace, setRGB/setHSL default workingColorSpace (linear) — sumber warna 'terlalu terang/gelap' klasik. Alpha CSS diabaikan + warn. Nilai >1 sah (HDR), getHex meng-clamp.

### `math/ColorManagement.js` — 196 baris
- **Fungsi:** Singleton manajemen warna: enabled, workingColorSpace=LinearSRGB, convert in-place antar-space (transfer + matriks XYZ), define() registrasi space, SRGBToLinear/LinearToSRGB.
- **Kelas/ekspor:** -
- **API penting:** `const LINEAR_REC709_TO_XYZ, const XYZ_TO_LINEAR_REC709, createColorManagement(), const ColorManagement`
- **Jebakan/pelajaran:** Di file ini hanya LinearSRGB & SRGB yang didefinisikan; space lain (DisplayP3 dll) didaftarkan modul lain — convert ke space tak terdaftar = crash baca .transfer. enabled=false membuat convert no-op total.

### `math/Cylindrical.js` — 120 baris
- **Fungsi:** Koordinat silinder (radius, theta, y) <-> Vector3.
- **Kelas/ekspor:** Cylindrical
- **API penting:** `constructor(radius = 1, theta = 0, y = 0), set(radius, theta, y), copy(other), setFromVector3(v), setFromCartesianCoords(x, y, z), clone()`
- **Jebakan/pelajaran:** Theta mengelilingi sumbu Y dari sumbu +Z; radius hanya jarak XZ, y terpisah. Pasangan Vector3.setFromCylindrical.

### `math/Euler.js` — 449 baris
- **Fungsi:** Sudut Euler XYZ default + order lain, konversi matrix/quaternion, _onChange callback sinkronisasi Object3D.rotation<->quaternion.
- **Kelas/ekspor:** Euler
- **API penting:** `constructor(x = 0, y = 0, z = 0, order = Euler.DEFAULT_ORDER), get x(), set x(value), get y(), set y(value), get z(), set z(value), get order(), set order(value), set(x, y, z, order = this._order), clone(), copy(euler), setFromRotationMatrix(m, order = this._order, update = true), setFromQuaternion(q, order, update), setFromVector3(v, order = this._order), reorder(newOrder), equals(euler), fromArray(array), toArray(array = [], offset = 0), _onChange(callback)`
- **Jebakan/pelajaran:** Ganti .order langsung tanpa reorder() mengubah makna sudut yang sama; reorder() mengkonversi nilai. Getter/setter memicu _onChange — mutasi _x langsung memutus sinkronisasi. Gimbal lock inheren.

### `math/Frustum.js` — 294 baris
- **Fungsi:** 6 Plane frustum kamera; setFromProjectionMatrix, intersectsObject/Sprite/Sphere/Box, containsPoint.
- **Kelas/ekspor:** Frustum
- **API penting:** `constructor(p0 = new Plane(), p1 = new Plane(), p2 = new Plane(), p3 = new Plane(), p4 = new Plane(), p5 = new Plane()), set(p0, p1, p2, p3, p4, p5), copy(frustum), setFromProjectionMatrix(m, coordinateSystem = WebGLCoordinateSystem, reversedDepth = false), intersectsObject(object), intersectsSprite(sprite), intersectsSphere(sphere), intersectsBox(box), containsPoint(point), clone()`
- **Jebakan/pelajaran:** Parameter baru coordinateSystem (WebGL/WebGPU) + reversedDepth — salah set = culling salah di WebGPU/reversed-Z. intersectsObject memakai geometry.boundingSphere + matrixWorld; boundingSphere basi = objek hilang. Tes konservatif: lolos frustum != pasti terlihat.

### `math/FrustumArray.js` — 240 baris
- **Fungsi:** Pool Frustum per sub-kamera ArrayCamera untuk multi-view; tes OR ke semua frustum, copy/clone.
- **Kelas/ekspor:** FrustumArray
- **API penting:** `constructor(), setFromArrayCamera(cameraArray), getFrustum(index), intersectsObject(object), intersectsSprite(sprite), intersectsSphere(sphere), intersectsBox(box), containsPoint(point), copy(source), clone()`
- **Jebakan/pelajaran:** Wajib setFromArrayCamera() tiap render sebelum tes, kalau tidak memakai frustum basi. Pool menyimpan surplus: getFrustum(i) bisa mengembalikan frustum lama di luar _count aktif — jangan percaya tanpa cek jumlah kamera.

### `math/Interpolant.js` — 320 baris
- **Fungsi:** Basis abstrak interpolasi keyframe: evaluate(t) cari interval (cache _cachedIndex + binary search), resultBuffer dipakai ulang, subclass isi interpolate_().
- **Kelas/ekspor:** Interpolant
- **API penting:** `constructor(parameterPositions, sampleValues, sampleSize, resultBuffer), evaluate(t), getSettings_(), copySampleValue_(index), interpolate_(/* i1, t0, t, t1 */), intervalChanged_(/* i1, t0, t1 */)`
- **Jebakan/pelajaran:** Hasil evaluate adalah buffer bersama — simpan salinan bila perlu nilai lama. parameterPositions diasumsikan terurut naik; di luar rentang meng-clamp ke ujung.

### `math/Line3.js` — 335 baris
- **Fungsi:** Segmen 3D start/end: at, closestPointToPoint(+Parameter), distanceSqToLine3 (segmen-segmen), applyMatrix4.
- **Kelas/ekspor:** Line3
- **API penting:** `constructor(start = new Vector3(), end = new Vector3()), set(start, end), copy(line), getCenter(target), delta(target), distanceSq(), distance(), at(t, target), closestPointToPointParameter(point, clampToLine), closestPointToPoint(point, clampToLine, target), distanceSqToLine3(line, c1 = _c1, c2 = _c2), applyMatrix4(matrix), equals(line), clone()`
- **Jebakan/pelajaran:** closestPointToPointParameter(point, clampToLine): tanpa clamp, t bisa di luar [0,1]. distanceSqToLine3 mengembalikan kuadrat — lupa sqrt jebakan klasik.

### `math/MathUtils.js` — 740 baris
- **Fungsi:** Util skalar: clamp/lerp/damp/pingpong/smoothstep(er), rand*, seededRandom (Mulberry32), deg/rad, power-of-two, normalize/denormalize typed-array, generateUUID, setQuaternionFromProperEuler.
- **Kelas/ekspor:** -
- **API penting:** `const DEG2RAD, const RAD2DEG, generateUUID(), clamp(value, min, max), euclideanModulo(n, m), mapLinear(x, a1, a2, b1, b2), inverseLerp(x, y, value), lerp(x, y, t), damp(x, y, lambda, dt), pingpong(x, length = 1), smoothstep(x, min, max), smootherstep(x, min, max), randInt(low, high), randFloat(low, high), randFloatSpread(range), seededRandom(s), degToRad(degrees), radToDeg(radians), isPowerOfTwo(value), ceilPowerOfTwo(value), floorPowerOfTwo(value), setQuaternionFromProperEuler(q, a, b, c, order), getNormalizationScale(array), denormalize(value, array), normalize(value, array), const MathUtils`
- **Jebakan/pelajaran:** smoothstep(x,min,max) urutan argumen beda dari GLSL smoothstep(edge0,edge1,x). seededRandom menyimpan _seed global modul — state bocor antar pemakai. damp frame-rate independent (lambda,dt), bukan lerp faktor tetap.

### `math/Matrix2.js` — 128 baris
- **Fungsi:** Matriks 2x2 minimal: elements column-major, set() row-major, identity, fromArray, flag isMatrix2 via static block.
- **Kelas/ekspor:** Matrix2
- **API penting:** `constructor(n11, n12, n21, n22), identity(), fromArray(array, offset = 0), set(n11, n12, n21, n22)`
- **Jebakan/pelajaran:** Sangat minimal: TIDAK ada clone/copy/multiply/determinant/invert/toArray — jangan asumsikan paritas Matrix3/4. fromArray column-major, set row-major.

### `math/Matrix3.js` — 628 baris
- **Fungsi:** Matriks 3x3: normal matrix, UV transform (setUvTransform), makeTranslation/Rotation/Scale 2D, invert/transpose/determinant.
- **Kelas/ekspor:** Matrix3
- **API penting:** `constructor(n11, n12, n13, n21, n22, n23, n31, n32, n33), set(n11, n12, n13, n21, n22, n23, n31, n32, n33), identity(), copy(m), extractBasis(xAxis, yAxis, zAxis), setFromMatrix4(m), multiply(m), premultiply(m), multiplyMatrices(a, b), multiplyScalar(s), determinant(), invert(), transpose(), getNormalMatrix(matrix4), transposeIntoArray(r), setUvTransform(tx, ty, sx, sy, rotation, cx, cy), scale(sx, sy), rotate(theta), translate(tx, ty), makeTranslation(x, y), makeRotation(theta), makeScale(x, y), equals(matrix), fromArray(array, offset = 0), toArray(array = [], offset = 0), clone()`
- **Jebakan/pelajaran:** scale()/rotate()/translate() DEPRECATED sejak r185 (warnOnce) — pakai makeScale/makeRotation/makeTranslation. getNormalMatrix = inverse-transpose upper 3x3; wajib untuk normal saat scale non-uniform.

### `math/Matrix4.js` — 1332 baris
- **Fungsi:** Matriks 4x4 transformasi: compose/decompose, makeRotation*/Axis, lookAt, makePerspective/Orthographic, invert, determinantAffine.
- **Kelas/ekspor:** Matrix4
- **API penting:** `constructor(n11, n12, n13, n14, n21, n22, n23, n24, n31, n32, n33, n34, n41, n42, n43, n44), set(n11, n12, n13, n14, n21, n22, n23, n24, n31, n32, n33, n34, n41, n42, n43, n44), identity(), clone(), copy(m), copyPosition(m), setFromMatrix3(m), extractBasis(xAxis, yAxis, zAxis), makeBasis(xAxis, yAxis, zAxis), extractRotation(m), makeRotationFromEuler(euler), makeRotationFromQuaternion(q), lookAt(eye, target, up), multiply(m), premultiply(m), multiplyMatrices(a, b), multiplyScalar(s), determinant(), determinantAffine(), transpose(), setPosition(x, y, z), invert(), scale(v), getMaxScaleOnAxis(), makeTranslation(x, y, z), makeRotationX(theta), makeRotationY(theta), makeRotationZ(theta), makeRotationAxis(axis, angle), makeScale(x, y, z), makeShear(xy, xz, yx, yz, zx, zy), compose(position, quaternion, scale), decompose(position, quaternion, scale), makePerspective(left, right, top, bottom, near, far, coordinateSystem = WebGLCoordinateSystem, reversedDepth = false), makeOrthographic(left, right, top, bottom, near, far, coordinateSystem = WebGLCoordinateSystem, reversedDepth = false), equals(matrix), fromArray(array, offset = 0), toArray(array = [], offset = 0)`
- **Jebakan/pelajaran:** set() row-major tapi elements column-major. makePerspective/Orthographic kini menerima coordinateSystem + reversedDepth. decompose dengan determinan negatif menegasikan scale.x. lookAt hanya rotasi (tanpa translasi). invert matriks singular menghasilkan nol, bukan error.

### `math/Plane.js` — 397 baris
- **Fungsi:** Bidang normal+constant: jarak bertanda, projectPoint, intersectLine/Box/Sphere, applyMatrix4 (normal matrix), coplanarPoint.
- **Kelas/ekspor:** Plane
- **API penting:** `constructor(normal = new Vector3( 1, 0, 0 ), constant = 0), set(normal, constant), setComponents(x, y, z, w), setFromNormalAndCoplanarPoint(normal, point), setFromCoplanarPoints(a, b, c), copy(plane), normalize(), negate(), distanceToPoint(point), distanceToSphere(sphere), projectPoint(point, target), intersectLine(line, target, clampToLine = true), intersectsLine(line), intersectsBox(box), intersectsSphere(sphere), coplanarPoint(target), applyMatrix4(matrix, optionalNormalMatrix), translate(offset), equals(plane), clone(), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** Persamaan normal·p + constant = 0; constant bukan jarak kecuali normal ternormalisasi. normalize() menskala constant juga. intersectLine clampToLine default true.

### `math/Quaternion.js` — 908 baris
- **Fungsi:** Rotasi quaternion: setFromEuler/AxisAngle/RotationMatrix/UnitVectors, slerp(+Flat statis), rotateTowards, random, _onChange sinkron Object3D.
- **Kelas/ekspor:** Quaternion
- **API penting:** `constructor(x = 0, y = 0, z = 0, w = 1), static slerpFlat(dst, dstOffset, src0, srcOffset0, src1, srcOffset1, t), static multiplyQuaternionsFlat(dst, dstOffset, src0, srcOffset0, src1, srcOffset1), get x(), set x(value), get y(), set y(value), get z(), set z(value), get w(), set w(value), set(x, y, z, w), clone(), copy(quaternion), setFromEuler(euler, update = true), setFromAxisAngle(axis, angle), setFromRotationMatrix(m), setFromUnitVectors(vFrom, vTo), angleTo(q), rotateTowards(q, step), identity(), invert(), conjugate(), dot(v), lengthSq(), length(), normalize(), multiply(q), premultiply(q), multiplyQuaternions(a, b), slerp(qb, t), slerpQuaternions(qa, qb, t), random(), equals(quaternion), fromArray(array, offset = 0), toArray(array = [], offset = 0), fromBufferAttribute(attribute, index), toJSON(), _onChange(callback)`
- **Jebakan/pelajaran:** q dan -q rotasi sama; slerp memilih jalur terpendek. setFromUnitVectors menangani vektor berlawanan arah khusus. multiply(q) = this = this*q (urutan penting, tidak komutatif). Komponen berubah via setter memicu _onChange.

### `math/Ray.js` — 705 baris
- **Fungsi:** Sinar origin+direction: intersectSphere/Plane/Box/Triangle (Möller–Trumbore), distanceSqToSegment, recast, applyMatrix4.
- **Kelas/ekspor:** Ray
- **API penting:** `constructor(origin = new Vector3(), direction = new Vector3( 0, 0, - 1 )), set(origin, direction), copy(ray), at(t, target), lookAt(v), recast(t), closestPointToPoint(point, target), distanceToPoint(point), distanceSqToPoint(point), distanceSqToSegment(v0, v1, optionalPointOnRay, optionalPointOnSegment), intersectSphere(sphere, target), intersectsSphere(sphere), distanceToPlane(plane), intersectPlane(plane, target), intersectsPlane(plane), intersectBox(box, target), intersectsBox(box), intersectTriangle(a, b, c, backfaceCulling, target), applyMatrix4(matrix4), equals(ray), clone()`
- **Jebakan/pelajaran:** Direction diasumsikan ternormalisasi — jarak t salah skala bila tidak. intersectTriangle(a,b,c,backfaceCulling,target): culling aktif membuang segitiga belakang. applyMatrix4 memakai transformDirection (upper 3x3 + normalisasi) untuk arah.

### `math/Sphere.js` — 420 baris
- **Fungsi:** Bola center+radius: setFromPoints, expandByPoint, union, intersects*, clampPoint, getBoundingBox, applyMatrix4.
- **Kelas/ekspor:** Sphere
- **API penting:** `constructor(center = new Vector3(), radius = - 1), set(center, radius), setFromPoints(points, optionalCenter), copy(sphere), isEmpty(), makeEmpty(), containsPoint(point), distanceToPoint(point), intersectsSphere(sphere), intersectsBox(box), intersectsPlane(plane), clampPoint(point, target), getBoundingBox(target), applyMatrix4(matrix), translate(offset), expandByPoint(point), union(sphere), equals(sphere), clone(), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** Bola kosong radius=-1 (isEmpty radius<0), bukan 0. applyMatrix4 menskala radius dengan getMaxScaleOnAxis — konservatif membesar. setFromPoints tanpa center memakai centroid lalu radius maks.

### `math/Spherical.js` — 147 baris
- **Fungsi:** Koordinat bola (radius, phi polar dari +Y, theta azimuth dari +Z), makeSafe clamp phi, konversi Vector3.
- **Kelas/ekspor:** Spherical
- **API penting:** `constructor(radius = 1, phi = 0, theta = 0), set(radius, phi, theta), copy(other), makeSafe(), setFromVector3(v), setFromCartesianCoords(x, y, z), clone()`
- **Jebakan/pelajaran:** Phi dari sumbu Y (bukan dari bidang XZ seperti latitude) — kebalik umum. makeSafe menjauhkan phi dari kutub agar theta stabil. Basis OrbitControls.

### `math/SphericalHarmonics3.js` — 341 baris
- **Fungsi:** SH orde-3, 9 koefisien Vector3 untuk light probe: getAt, getIrradianceAt, add/scale/lerp, getBasisAt statis.
- **Kelas/ekspor:** SphericalHarmonics3
- **API penting:** `constructor(), set(coefficients), zero(), getAt(normal, target), getIrradianceAt(normal, target), add(sh), addScaledSH(sh, s), scale(s), lerp(sh, alpha), equals(sh), copy(sh), clone(), fromArray(array, offset = 0), toArray(array = [], offset = 0), static getBasisAt(normal, shBasis)`
- **Jebakan/pelajaran:** getAt != getIrradianceAt: yang kedua mengalikan konstanta konvolusi kosinus; tertukar = pencahayaan probe salah skala.

### `math/Triangle.js` — 538 baris
- **Fungsi:** Segitiga a/b/c + statis: getNormal, getBarycoord, containsPoint, getInterpolation, isFrontFacing, closestPointToPoint, intersectsBox.
- **Kelas/ekspor:** Triangle
- **API penting:** `constructor(a = new Vector3(), b = new Vector3(), c = new Vector3()), static getNormal(a, b, c, target), static getBarycoord(point, a, b, c, target), static containsPoint(point, a, b, c), static getInterpolation(point, p1, p2, p3, v1, v2, v3, target), static getInterpolatedAttribute(attr, i1, i2, i3, barycoord, target), static isFrontFacing(a, b, c, direction), set(a, b, c), setFromPointsAndIndices(points, i0, i1, i2), setFromAttributeAndIndices(attribute, i0, i1, i2), clone(), copy(triangle), getArea(), getMidpoint(target), getNormal(target), getPlane(target), getBarycoord(point, target), getInterpolation(point, v1, v2, v3, target), containsPoint(point), isFrontFacing(direction), intersectsBox(box), closestPointToPoint(p, target), equals(triangle)`
- **Jebakan/pelajaran:** Barycoord untuk interpolasi atribut (UV/warna) di titik potong raycast. Segitiga degenerate (area 0) menghasilkan normal nol/barycoord NaN tanpa peringatan.

### `math/Vector2.js` — 870 baris
- **Fungsi:** Vektor 2D lengkap: aritmetika in-place, dot/cross(scalar), angle/angleTo, rotateAround, clampLength, random, alias width/height, iterator.
- **Kelas/ekspor:** Vector2
- **API penting:** `constructor(x = 0, y = 0), get width(), set width(value), get height(), set height(value), set(x, y), setScalar(scalar), setX(x), setY(y), setComponent(index, value), getComponent(index), clone(), copy(v), add(v), addScalar(s), addVectors(a, b), addScaledVector(v, s), sub(v), subScalar(s), subVectors(a, b), multiply(v), multiplyScalar(scalar), divide(v), divideScalar(scalar), applyMatrix3(m), min(v), max(v), clamp(min, max), clampScalar(minVal, maxVal), clampLength(min, max), floor(), ceil(), round(), roundToZero(), negate(), dot(v), cross(v), lengthSq(), length(), manhattanLength(), normalize(), angle(), angleTo(v), distanceTo(v), distanceToSquared(v), manhattanDistanceTo(v), setLength(length), lerp(v, alpha), lerpVectors(v1, v2, alpha), equals(v), fromArray(array, offset = 0), toArray(array = [], offset = 0), fromBufferAttribute(attribute, index), rotateAround(center, angle), random()`
- **Jebakan/pelajaran:** Semua operasi mutasi this dan return this — aliasing bug klasik bila berbagi instance. cross 2D mengembalikan skalar (z). angle() dari sumbu +X berlawanan jarum jam.

### `math/Vector3.js` — 1263 baris
- **Fungsi:** Vektor 3D inti: applyEuler/AxisAngle/Matrix4/Quaternion/NormalMatrix, project/unproject kamera, reflect, projectOnVector/Plane, setFromSpherical/Cylindrical/Matrix*, randomDirection.
- **Kelas/ekspor:** Vector3
- **API penting:** `constructor(x = 0, y = 0, z = 0), set(x, y, z), setScalar(scalar), setX(x), setY(y), setZ(z), setComponent(index, value), getComponent(index), clone(), copy(v), add(v), addScalar(s), addVectors(a, b), addScaledVector(v, s), sub(v), subScalar(s), subVectors(a, b), multiply(v), multiplyScalar(scalar), multiplyVectors(a, b), applyEuler(euler), applyAxisAngle(axis, angle), applyMatrix3(m), applyNormalMatrix(m), applyMatrix4(m), applyQuaternion(q), project(camera), unproject(camera), transformDirection(m), divide(v), divideScalar(scalar), min(v), max(v), clamp(min, max), clampScalar(minVal, maxVal), clampLength(min, max), floor(), ceil(), round(), roundToZero(), negate(), dot(v), lengthSq(), length(), manhattanLength(), normalize(), setLength(length), lerp(v, alpha), lerpVectors(v1, v2, alpha), cross(v), crossVectors(a, b), projectOnVector(v), projectOnPlane(planeNormal), reflect(normal), angleTo(v), distanceTo(v), distanceToSquared(v), manhattanDistanceTo(v), setFromSpherical(s), setFromSphericalCoords(radius, phi, theta), setFromCylindrical(c), setFromCylindricalCoords(radius, theta, y), setFromMatrixPosition(m), setFromMatrixScale(m), setFromMatrixColumn(m, index), setFromMatrix3Column(m, index), setFromEuler(e), setFromColor(c), equals(v), fromArray(array, offset = 0), toArray(array = [], offset = 0), fromBufferAttribute(attribute, index), random(), randomDirection()`
- **Jebakan/pelajaran:** project/unproject butuh matrixWorldInverse+projectionMatrix kamera mutakhir. transformDirection menormalisasi; applyMatrix4 melakukan perspective divide. Mutasi in-place di mana-mana — clone sebelum simpan.

### `math/Vector4.js` — 1063 baris
- **Fungsi:** Vektor 4D (w default 1): applyMatrix4, setAxisAngleFromQuaternion/RotationMatrix, alias width/height, iterator.
- **Kelas/ekspor:** Vector4
- **API penting:** `constructor(x = 0, y = 0, z = 0, w = 1), get width(), set width(value), get height(), set height(value), set(x, y, z, w), setScalar(scalar), setX(x), setY(y), setZ(z), setW(w), setComponent(index, value), getComponent(index), clone(), copy(v), add(v), addScalar(s), addVectors(a, b), addScaledVector(v, s), sub(v), subScalar(s), subVectors(a, b), multiply(v), multiplyScalar(scalar), applyMatrix4(m), divide(v), divideScalar(scalar), setAxisAngleFromQuaternion(q), setAxisAngleFromRotationMatrix(m), setFromMatrixPosition(m), min(v), max(v), clamp(min, max), clampScalar(minVal, maxVal), clampLength(min, max), floor(), ceil(), round(), roundToZero(), negate(), dot(v), lengthSq(), length(), manhattanLength(), normalize(), setLength(length), lerp(v, alpha), lerpVectors(v1, v2, alpha), equals(v), fromArray(array, offset = 0), toArray(array = [], offset = 0), fromBufferAttribute(attribute, index), random()`
- **Jebakan/pelajaran:** w=1 default (titik), bukan 0 (arah) — salah w menggeser hasil transform. Dipakai juga untuk plane/clipping & atribut 4 komponen.

### `math/interpolants/BezierInterpolant.js` — 119 baris
- **Fungsi:** Interpolant Bezier kubik gaya COLLADA/Maya: tangent in/out 2D (waktu,nilai) per keyframe per komponen, Newton-Raphson 8 iterasi cari s dari X(s)=t.
- **Kelas/ekspor:** BezierInterpolant extends Interpolant
- **API penting:** `interpolate_(i1, t0, t, t1), cubicBezier(s, p0, p1, p2, p3), cubicBezierSlope(s, p0, p1, p2, p3), solveBezierParameter(x, x0, x1, x2, x3)`
- **Jebakan/pelajaran:** Tanpa inTangents/outTangents diam-diam fallback linear. Layout tangent N*stride*2 — salah stride = animasi kacau senyap. Tangent waktu non-monoton membuat solver clamp s ke [0,1].

### `math/interpolants/CubicInterpolant.js` — 159 baris
- **Fungsi:** Spline kubik Hermite cepat; intervalChanged_ hitung koefisien; settings ending ZeroCurvature/WrapAround/ZeroSlope.
- **Kelas/ekspor:** CubicInterpolant extends Interpolant
- **API penting:** `constructor(parameterPositions, sampleValues, sampleSize, resultBuffer), intervalChanged_(i1, t0, t1), interpolate_(i1, t0, t, t1)`
- **Jebakan/pelajaran:** Ending menentukan perilaku ujung track; WrapAround untuk loop mulus. Overshoot mungkin (bukan monoton) — nilai bisa melewati keyframe.

### `math/interpolants/DiscreteInterpolant.js` — 34 baris
- **Fungsi:** Interpolasi step: nilai sample sebelumnya sampai keyframe berikut.
- **Kelas/ekspor:** DiscreteInterpolant extends Interpolant
- **API penting:** `constructor(parameterPositions, sampleValues, sampleSize, resultBuffer), interpolate_(i1 /*, t0, t, t1 */)`
- **Jebakan/pelajaran:** Untuk track diskrit (visible, enum); tidak ada blending sama sekali.

### `math/interpolants/LinearInterpolant.js` — 51 baris
- **Fungsi:** Interpolasi linear antar sample, semua komponen stride.
- **Kelas/ekspor:** LinearInterpolant extends Interpolant
- **API penting:** `constructor(parameterPositions, sampleValues, sampleSize, resultBuffer), interpolate_(i1, t0, t, t1)`
- **Jebakan/pelajaran:** Paling murah; kecepatan konstan per segmen (patah di keyframe).

### `math/interpolants/QuaternionLinearInterpolant.js` — 48 baris
- **Fungsi:** SLERP quaternion via Quaternion.slerpFlat langsung di buffer.
- **Kelas/ekspor:** QuaternionLinearInterpolant extends Interpolant
- **API penting:** `constructor(parameterPositions, sampleValues, sampleSize, resultBuffer), interpolate_(i1, t0, t, t1)`
- **Jebakan/pelajaran:** Stride wajib 4; hasil ternormalisasi jalur terpendek. Untuk rotasi jangan pakai LinearInterpolant (menyusut di tengah).


## extras/ (+ core/ curves/ lib/) — 25 file, 5.711 baris

### `extras/Controls.js` — 112 baris
- **Fungsi:** Basis abstrak semua controls (EventDispatcher): object, domElement, enabled, state, keys, mouseButtons, touches; connect/disconnect/dispose/update hook.
- **Kelas/ekspor:** Controls extends EventDispatcher
- **API penting:** `constructor(object, domElement = null), connect(element)`
- **Jebakan/pelajaran:** connect() otomatis disconnect elemen lama. disconnect/dispose/update basis kosong — subclass wajib override; lupa dispose = listener DOM bocor.

### `extras/DataUtils.js` — 217 baris
- **Fungsi:** Konversi half-float <-> float via tabel (toHalfFloat/fromHalfFloat), ekspor fungsi + kelas statis.
- **Kelas/ekspor:** DataUtils
- **API penting:** `toHalfFloat(val), fromHalfFloat(val), static toHalfFloat(val), static fromHalfFloat(val)`
- **Jebakan/pelajaran:** |val|>65504 warn dan overflow ke Inf; presisi half cepat hilang untuk nilai kecil/besar. Untuk DataTexture HalfFloatType.

### `extras/Earcut.js` — 28 baris
- **Fungsi:** Wrapper tipis Earcut.triangulate(data, holeIndices, dim=2) ke lib/earcut.
- **Kelas/ekspor:** Earcut
- **API penting:** `static triangulate(data, holeIndices, dim = 2)`
- **Jebakan/pelajaran:** Input flat array + indeks lubang, output indeks segitiga. Kualitas hasil tergantung winding & titik duplikat dari pemanggil (ShapeUtils).

### `extras/ImageUtils.js` — 137 baris
- **Fungsi:** getDataURL(image) via canvas; sRGBToLinear(image) konversi piksel ImageData/canvas.
- **Kelas/ekspor:** ImageUtils
- **API penting:** `static getDataURL(image, type = 'image/png'), static sRGBToLinear(image)`
- **Jebakan/pelajaran:** Bergantung DOM/canvas — tidak jalan di worker tanpa OffscreenCanvas. Tipe image tak didukung: warn dan tanpa konversi (diam-diam salah warna).

### `extras/PMREMGenerator.js` — 770 baris
- **Fungsi:** Prefilter environment map GGX: fromScene(sigma blur, near/far, options size/position), fromEquirectangular, fromCubemap, compile*Shader prewarm, lodToRoughness.
- **Kelas/ekspor:** PMREMGenerator
- **API penting:** `const MIN_SIZE, const LOD_MIN, const BLUR_SAMPLES, const GGX_SAMPLES, const INTEGRATION_SIZE, const INTEGRATION_LEVELS, constructor(renderer), fromScene(scene, sigma = 0, near = 0.1, far = 100, options = {}), fromEquirectangular(equirectangular, renderTarget = null), fromCubemap(cubemap, renderTarget = null), compileCubemapShader(), compileEquirectangularShader(), dispose(), static lodToRoughness(lod, maxLod), _setSize(cubeSize), _fromTexture(texture, renderTarget), _allocateTarget(), _getSourceTarget(depthBuffer = false), _compileMaterial(material), _renderCube(target, lod, material), _textureToCubemap(texture), _applyPMREM(pmremTarget), _blur(pmremTarget, sigma)`
- **Jebakan/pelajaran:** dispose() generator TIDAK membuang render target hasil — milik pemanggil, wajib dispose sendiri. fromScene me-render scene dari posisi kamera kubus internal; sigma>0 blur ekstra mahal. Hasil dipakai scene.environment.

### `extras/ShapeUtils.js` — 114 baris
- **Fungsi:** area bertanda, isClockWise (area<0), triangulateShape(contour,holes) via Earcut, buang titik ujung duplikat.
- **Kelas/ekspor:** ShapeUtils
- **API penting:** `static area(contour), static isClockWise(pts), static triangulateShape(contour, holes), removeDupEndPts(points), addContour(vertices, contour)`
- **Jebakan/pelajaran:** removeDupEndPts memutasi array contour/holes pemanggil (pop). Winding menentukan solid vs lubang di lapisan atas (ShapePath), bukan di sini.

### `extras/TextureUtils.js` — 297 baris
- **Fungsi:** contain/cover/fill ala CSS object-fit (mutasi repeat/offset texture), getByteLength(width,height,format,type) termasuk format kompresi blok.
- **Kelas/ekspor:** TextureUtils
- **API penting:** `contain(texture, aspect), cover(texture, aspect), fill(texture), getByteLength(width, height, format, type), getTextureTypeByteLength(type), static contain(texture, aspect), static cover(texture, aspect), static fill(texture), static getByteLength(width, height, format, type)`
- **Jebakan/pelajaran:** aspect adalah aspek permukaan tujuan, bukan gambar; tanpa image.width fallback aspek 1. Hanya mengubah transform UV — wrap/filter tidak disentuh; repeat>1 butuh RepeatWrapping agar tidak clamp.

### `extras/core/Curve.js` — 521 baris
- **Fungsi:** Basis kurva analitik: getPoint(t) parametrik, getPointAt(u) arc-length, getPoints/getSpacedPoints, getLength(s) cache, getTangent(At), computeFrenetFrames, toJSON/fromJSON.
- **Kelas/ekspor:** Curve
- **API penting:** `constructor(), getPoint(/* t, optionalTarget */), getPointAt(u, optionalTarget), getPoints(divisions = 5), getSpacedPoints(divisions = 5), getLength(), getLengths(divisions = this.arcLengthDivisions), updateArcLengths(), getUtoTmapping(u, distance = null), getTangent(t, optionalTarget), getTangentAt(u, optionalTarget), computeFrenetFrames(segments, closed = false), clone(), copy(source), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** t != jarak: getPointAt memakai tabel arc-length (arcLengthDivisions=200). Ubah titik kontrol wajib set needsUpdate=true / updateArcLengths() atau panjang basi. getTangent aproksimasi beda hingga. Frenet frame bisa flip di titik infleksi; untuk TubeGeometry closed=true penting.

### `extras/core/CurvePath.js` — 309 baris
- **Fungsi:** Rangkaian kurva tersambung berperilaku satu Curve; add, closePath, getCurveLengths, getPoint proporsional panjang, serialisasi via registry Curves.
- **Kelas/ekspor:** CurvePath extends Curve
- **API penting:** `constructor(), add(curve), closePath(), getPoint(t, optionalTarget), getLength(), updateArcLengths(), getCurveLengths(), getSpacedPoints(divisions = 40), getPoints(divisions = 12), copy(source), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** getPoint membagi t menurut panjang tiap kurva, bukan jumlah kurva. Kurva yang tidak tersambung ujungnya menghasilkan lompatan. autoClose menambah garis penutup saat getPoints.

### `extras/core/Interpolations.js` — 111 baris
- **Fungsi:** Fungsi skalar murni CatmullRom, QuadraticBezier(+basis P0-P2), CubicBezier(+P0-P3) dipakai kelas kurva per komponen.
- **Kelas/ekspor:** -
- **API penting:** `CatmullRom(t, p0, p1, p2, p3), QuadraticBezierP0(t, p), QuadraticBezierP1(t, p), QuadraticBezierP2(t, p), QuadraticBezier(t, p0, p1, p2), CubicBezierP0(t, p), CubicBezierP1(t, p), CubicBezierP2(t, p), CubicBezierP3(t, p), CubicBezier(t, p0, p1, p2, p3)`
- **Jebakan/pelajaran:** Skalar per komponen — kurva memanggilnya untuk x/y/z terpisah. Tanpa clamp t; ekstrapolasi di luar [0,1] meledak kubik.

### `extras/core/Path.js` — 329 baris
- **Fungsi:** Path 2D ala Canvas API di atas CurvePath: moveTo/lineTo/quadraticCurveTo/bezierCurveTo/splineThru/arc/absarc/ellipse/absellipse, currentPoint.
- **Kelas/ekspor:** Path extends CurvePath
- **API penting:** `constructor(points), setFromPoints(points), moveTo(x, y), lineTo(x, y), quadraticCurveTo(aCPx, aCPy, aX, aY), bezierCurveTo(aCP1x, aCP1y, aCP2x, aCP2y, aX, aY), splineThru(pts), arc(aX, aY, aRadius, aStartAngle, aEndAngle, aClockwise), absarc(aX, aY, aRadius, aStartAngle, aEndAngle, aClockwise), ellipse(aX, aY, xRadius, yRadius, aStartAngle, aEndAngle, aClockwise, aRotation), absellipse(aX, aY, xRadius, yRadius, aStartAngle, aEndAngle, aClockwise, aRotation), copy(source), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** arc() relatif terhadap currentPoint, absarc() absolut — tertukar sumber bug bentuk. splineThru menambah SplineCurve dari titik-titik. setFromPoints membuat segmen garis, bukan spline.

### `extras/core/Shape.js` — 165 baris
- **Fungsi:** Path + holes[]; extractPoints(divisions) -> {shape,holes}, getPointsHoles; bahan ShapeGeometry/ExtrudeGeometry.
- **Kelas/ekspor:** Shape extends Path
- **API penting:** `constructor(points), getPointsHoles(divisions), extractPoints(divisions), copy(source), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** divisions menentukan kehalusan kurva saat triangulasi — terlalu kecil = lingkaran bersegi. Lubang harus di dalam kontur; winding diperbaiki lapisan geometry.

### `extras/core/ShapePath.js` — 356 baris
- **Fungsi:** Kumpulan subPath + color untuk font/SVG; toShapes() klasifikasi solid/lubang dari winding & luas, dukung fill-rule.
- **Kelas/ekspor:** ShapePath
- **API penting:** `constructor(), moveTo(x, y), lineTo(x, y), quadraticCurveTo(aCPx, aCPy, aX, aY), bezierCurveTo(aCP1x, aCP1y, aCP2x, aCP2y, aX, aY), splineThru(pts), toShapes()`
- **Jebakan/pelajaran:** fillRule 'evenodd' tidak didukung: warn lalu fallback 'nonzero' — SVG evenodd bisa terisi salah. Klasifikasi bergantung urutan & arah subpath.

### `extras/curves/ArcCurve.js` — 39 baris
- **Fungsi:** Busur lingkaran 2D = EllipseCurve dengan xRadius=yRadius=aRadius.
- **Kelas/ekspor:** ArcCurve extends EllipseCurve
- **API penting:** `constructor(aX, aY, aRadius, aStartAngle, aEndAngle, aClockwise)`
- **Jebakan/pelajaran:** Hanya konstruktor; semua perilaku EllipseCurve termasuk normalisasi sudut.

### `extras/curves/CatmullRomCurve3.js` — 327 baris
- **Fungsi:** Spline 3D lewat semua titik: curveType centripetal(default)/chordal/catmullrom, tension, closed; getPoint CubicPoly per segmen.
- **Kelas/ekspor:** CatmullRomCurve3 extends Curve
- **API penting:** `CubicPoly(), const tmp, const tmp2, const px, const py, const pz, constructor(points = [], closed = false, curveType = 'centripetal', tension = 0.5), getPoint(t, optionalTarget = new Vector3()), copy(source), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** tension hanya berpengaruh pada tipe 'catmullrom'. centripetal menghindari cusp/self-intersect. closed membungkus titik ujung. Buffer tmp level-modul dipakai bersama — tidak reentrant untuk pemanggilan bersarang.

### `extras/curves/CubicBezierCurve.js` — 145 baris
- **Fungsi:** Bezier kubik 2D v0..v3 getPoint via Interpolations.CubicBezier.
- **Kelas/ekspor:** CubicBezierCurve extends Curve
- **API penting:** `constructor(v0 = new Vector2(), v1 = new Vector2(), v2 = new Vector2(), v3 = new Vector2()), getPoint(t, optionalTarget = new Vector2()), copy(source), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** Kurva tidak melewati v1/v2 (titik kontrol). Kecepatan parametrik tidak uniform — pakai getPointAt untuk gerak konstan.

### `extras/curves/CubicBezierCurve3.js` — 129 baris
- **Fungsi:** Bezier kubik 3D v0..v3.
- **Kelas/ekspor:** CubicBezierCurve3 extends Curve
- **API penting:** `constructor(v0 = new Vector3(), v1 = new Vector3(), v2 = new Vector3(), v3 = new Vector3()), getPoint(t, optionalTarget = new Vector3()), copy(source), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** Sama: kontrol bukan titik lewatan; getPointAt untuk arc-length.

### `extras/curves/Curves.js` — 10 baris
- **Fungsi:** Barrel re-export 10 kelas kurva; dipakai CurvePath.fromJSON untuk rekonstruksi tipe.
- **Kelas/ekspor:** -
- **API penting:** `(re-export saja)`
- **Jebakan/pelajaran:** Menambah tipe kurva kustom tidak otomatis terdaftar di sini — fromJSON kurva tak dikenal gagal.

### `extras/curves/EllipseCurve.js` — 258 baris
- **Fungsi:** Elips/busur 2D: pusat, radius x/y, sudut awal/akhir, aClockwise, aRotation.
- **Kelas/ekspor:** EllipseCurve extends Curve
- **API penting:** `constructor(aX = 0, aY = 0, xRadius = 1, yRadius = 1, aStartAngle = 0, aEndAngle = Math.PI * 2, aClockwise = false, aRotation = 0), getPoint(t, optionalTarget = new Vector2()), copy(source), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** Delta sudut dinormalisasi (putaran penuh bila awal==akhir pada kasus tertentu); arah clockwise membalik sapuan. aRotation memutar elips utuh.

### `extras/curves/LineCurve.js` — 128 baris
- **Fungsi:** Segmen garis 2D v1->v2; override getPointAt & getTangentAt eksak.
- **Kelas/ekspor:** LineCurve extends Curve
- **API penting:** `constructor(v1 = new Vector2(), v2 = new Vector2()), getPoint(t, optionalTarget = new Vector2()), getPointAt(u, optionalTarget), getTangent(t, optionalTarget = new Vector2()), getTangentAt(u, optionalTarget), copy(source), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** Karena lurus, t dan u identik; tangent konstan. Override menghindari tabel arc-length.

### `extras/curves/LineCurve3.js` — 128 baris
- **Fungsi:** Segmen garis 3D v1->v2; getPointAt/getTangentAt eksak.
- **Kelas/ekspor:** LineCurve3 extends Curve
- **API penting:** `constructor(v1 = new Vector3(), v2 = new Vector3()), getPoint(t, optionalTarget = new Vector3()), getPointAt(u, optionalTarget), getTangent(t, optionalTarget = new Vector3()), getTangentAt(u, optionalTarget), copy(source), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** Sama seperti versi 2D.

### `extras/curves/QuadraticBezierCurve.js` — 133 baris
- **Fungsi:** Bezier kuadratik 2D v0,v1(kontrol),v2.
- **Kelas/ekspor:** QuadraticBezierCurve extends Curve
- **API penting:** `constructor(v0 = new Vector2(), v1 = new Vector2(), v2 = new Vector2()), getPoint(t, optionalTarget = new Vector2()), copy(source), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** Satu titik kontrol; kurva menyentuh garis v0-v1 dan v1-v2 di ujung.

### `extras/curves/QuadraticBezierCurve3.js` — 118 baris
- **Fungsi:** Bezier kuadratik 3D v0,v1,v2.
- **Kelas/ekspor:** QuadraticBezierCurve3 extends Curve
- **API penting:** `constructor(v0 = new Vector3(), v1 = new Vector3(), v2 = new Vector3()), getPoint(t, optionalTarget = new Vector3()), copy(source), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** Sama versi 3D.

### `extras/curves/SplineCurve.js` — 145 baris
- **Fungsi:** Spline 2D Catmull-Rom lewat titik-titik (dipakai Path.splineThru).
- **Kelas/ekspor:** SplineCurve extends Curve
- **API penting:** `constructor(points = []), getPoint(t, optionalTarget = new Vector2()), copy(source), toJSON(), fromJSON(json)`
- **Jebakan/pelajaran:** Melewati semua titik (beda Bezier); ujung memakai titik duplikat sehingga tangent ujung khas.

### `extras/lib/earcut.js` — 685 baris
- **Fungsi:** Salinan vendored mapbox/earcut v3.0.2 (eslint-disable): triangulasi poligon berlubang, z-order hashing, eliminasi lubang, default export + deviation/flatten.
- **Kelas/ekspor:** -
- **API penting:** `linkedList(data, start, end, dim, clockwise), filterPoints(start, end), earcutLinked(ear, triangles, dim, minX, minY, invSize, pass), isEar(ear), isEarHashed(ear, minX, minY, invSize), cureLocalIntersections(start, triangles), splitEarcut(start, triangles, dim, minX, minY, invSize), eliminateHoles(data, holeIndices, outerNode, dim), compareXYSlope(a, b), eliminateHole(hole, outerNode), findHoleBridge(hole, outerNode), sectorContainsSector(m, p), indexCurve(start, minX, minY, invSize), sortLinked(list), zOrder(x, y, minX, minY, invSize), getLeftmost(start), pointInTriangle(ax, ay, bx, by, cx, cy, px, py), pointInTriangleExceptFirst(ax, ay, bx, by, cx, cy, px, py), isValidDiagonal(a, b), area(p, q, r), equals(p1, p2), intersects(p1, q1, p2, q2), onSegment(p, q, r), sign(num), intersectsPolygon(a, b), locallyInside(a, b), middleInside(a, b), splitPolygon(a, b), insertNode(i, x, y, last), removeNode(p), createNode(i, x, y), signedArea(data, start, end, dim)`
- **Jebakan/pelajaran:** Kode pihak ketiga — jangan edit lokal, perbarui dari upstream. Poligon self-intersecting/duplikat menghasilkan segitiga rusak tanpa error. deviation() mengukur galat triangulasi.


## helpers/ — 13 file, 1.917 baris

### `helpers/ArrowHelper.js` — 173 baris
- **Fungsi:** Panah arah: Line + cone Mesh anak Object3D; setDirection/setLength/setColor, dispose.
- **Kelas/ekspor:** ArrowHelper extends Object3D
- **API penting:** `constructor(dir = new Vector3( 0, 0, 1 ), origin = new Vector3( 0, 0, 0 ), length = 1, color = 0xffff00, headLength = length * 0.2, headWidth = headLength * 0.2), setDirection(dir), setLength(length, headLength = length * 0.2, headWidth = headLength * 0.2), setColor(color), copy(source), dispose()`
- **Jebakan/pelajaran:** setDirection mengasumsikan dir ternormalisasi (acos(dir.y)). Geometri line/cone dibagi level-modul antar instance; dispose satu helper membuang geometri bersama (GPU upload ulang saat render berikut, tapi tetap boros).

### `helpers/AxesHelper.js` — 98 baris
- **Fungsi:** Sumbu XYZ LineSegments vertexColors (X merah Y hijau Z biru), setColors, dispose.
- **Kelas/ekspor:** AxesHelper extends LineSegments
- **API penting:** `constructor(size = 1), setColors(xAxisColor, yAxisColor, zAxisColor), dispose()`
- **Jebakan/pelajaran:** Ukuran tetap dunia; tidak mengikuti skala objek. Material vertexColors — warna per-vertex.

### `helpers/Box3Helper.js` — 85 baris
- **Fungsi:** Visual Box3 kuning; updateMatrixWorld menyinkronkan posisi/skala dari box referensi, dispose.
- **Kelas/ekspor:** Box3Helper extends LineSegments
- **API penting:** `constructor(box, color = 0xffff00), updateMatrixWorld(force), dispose()`
- **Jebakan/pelajaran:** Box disimpan sebagai referensi hidup — mutasi box langsung terlihat. Box kosong (Inf) menghasilkan transform rusak.

### `helpers/BoxHelper.js` — 151 baris
- **Fungsi:** Kotak AABB dunia mengelilingi objek; update() hitung ulang, setFromObject, dispose.
- **Kelas/ekspor:** BoxHelper extends LineSegments
- **API penting:** `constructor(object, color = 0xffff00), update(), setFromObject(object), copy(source, recursive), dispose()`
- **Jebakan/pelajaran:** Tidak otomatis mengikuti objek: wajib update() setelah objek bergerak/berubah. AABB dunia, bukan OBB — membesar saat rotasi.

### `helpers/CameraHelper.js` — 347 baris
- **Fungsi:** Visual frustum kamera (garis near/far/fov/up/target/cross), setColors, update(), dispose; sadar coordinateSystem.
- **Kelas/ekspor:** CameraHelper extends LineSegments
- **API penting:** `constructor(camera), setColors(frustum, cone, up, target, cross), update(), dispose(), setPoint(point, pointMap, geometry, camera, x, y, z)`
- **Jebakan/pelajaran:** Wajib update() setelah ubah fov/near/far/aspect kamera + updateProjectionMatrix. Helper sendiri jangan ikut ter-cull oleh frustum yang divisualkan.

### `helpers/DirectionalLightHelper.js` — 152 baris
- **Fungsi:** Visual cahaya arah: bidang + garis ke target; update(), dispose.
- **Kelas/ekspor:** DirectionalLightHelper extends Object3D
- **API penting:** `constructor(light, size, color), dispose(), update()`
- **Jebakan/pelajaran:** Wajib update() setelah pindah light/target. Target light harus ditambah ke scene agar matrixWorld-nya mutakhir.

### `helpers/GridHelper.js` — 84 baris
- **Fungsi:** Grid XZ LineSegments size/divisions dua warna (tengah vs garis), dispose.
- **Kelas/ekspor:** GridHelper extends LineSegments
- **API penting:** `constructor(size = 10, divisions = 10, color1 = 0x444444, color2 = 0x888888), dispose()`
- **Jebakan/pelajaran:** Statis; warna tengah hanya garis sumbu. Untuk lantai besar divisions kecil = garis kasar.

### `helpers/HemisphereLightHelper.js` — 134 baris
- **Fungsi:** Oktahedron wireframe vertexColors langit/tanah; update(), dispose.
- **Kelas/ekspor:** HemisphereLightHelper extends Object3D
- **API penting:** `constructor(light, size, color), dispose(), update()`
- **Jebakan/pelajaran:** update() menyalin warna light; tanpa update warna basi.

### `helpers/PlaneHelper.js` — 98 baris
- **Fungsi:** Visual Plane: garis persegi + mesh transparan anak; updateMatrixWorld mengorientasi ke normal & posisi coplanar, dispose.
- **Kelas/ekspor:** PlaneHelper extends Line
- **API penting:** `constructor(plane, size = 1, hex = 0xffff00), updateMatrixWorld(force), dispose()`
- **Jebakan/pelajaran:** Ukuran tetap (size) tidak mewakili bidang tak hingga. Normal plane harus ternormalisasi untuk orientasi benar.

### `helpers/PointLightHelper.js` — 115 baris
- **Fungsi:** Bola wireframe kecil di posisi PointLight; update() salin warna/posisi, dispose.
- **Kelas/ekspor:** PointLightHelper extends Mesh
- **API penting:** `constructor(light, sphereSize, color), dispose(), update()`
- **Jebakan/pelajaran:** sphereSize tanpa default efektif di konstruktor (geometri SphereGeometry(sphereSize,4,2)) — lupa argumen = ukuran undefined/NaN meski JSDoc bilang 1.

### `helpers/PolarGridHelper.js` — 128 baris
- **Fungsi:** Grid polar radius/sectors/rings/divisions dua warna, dispose.
- **Kelas/ekspor:** PolarGridHelper extends LineSegments
- **API penting:** `constructor(radius = 10, sectors = 16, rings = 8, divisions = 64, color1 = 0x444444, color2 = 0x888888), dispose()`
- **Jebakan/pelajaran:** divisions = segmen keliling tiap cincin; sectors garis radial.

### `helpers/SkeletonHelper.js` — 196 baris
- **Fungsi:** Garis tulang Skeleton: daftar bone saat konstruksi, updateMatrixWorld hitung matriks bone, setColors gradasi root->ujung, dispose.
- **Kelas/ekspor:** SkeletonHelper extends LineSegments
- **API penting:** `constructor(object), updateMatrixWorld(force), setColors(color1, color2), dispose(), getBoneList(object)`
- **Jebakan/pelajaran:** Material depthTest/depthWrite false + transparent — selalu terlihat menembus mesh (disengaja untuk debug). Bone ditambah setelah konstruksi tidak muncul; buat helper baru.

### `helpers/SpotLightHelper.js` — 156 baris
- **Fungsi:** Kerucut SpotLight dari angle/distance + garis target; update(), dispose.
- **Kelas/ekspor:** SpotLightHelper extends Object3D
- **API penting:** `constructor(light, color), dispose(), update()`
- **Jebakan/pelajaran:** Wajib update() setelah ubah angle/distance/posisi/target.


## audio/ — 5 file, 1.386 baris

### `audio/Audio.js` — 778 baris
- **Fungsi:** Audio non-posisional WebAudio: sumber buffer/mediaElement/mediaStream/node, play/pause/stop, filter chain, detune, playbackRate, loop(+start/end), volume, onEnded.
- **Kelas/ekspor:** Audio extends Object3D
- **API penting:** `constructor(listener), getOutput(), setNodeSource(audioNode), setMediaElementSource(mediaElement), setMediaStreamSource(mediaStream), setBuffer(audioBuffer), play(delay = 0), pause(), stop(delay = 0), connect(), disconnect(), getFilters(), setFilters(value), setDetune(value), getDetune(), getFilter(), setFilter(filter), setPlaybackRate(value), getPlaybackRate(), onEnded(), getLoop(), setLoop(value), setLoopStart(value), setLoopEnd(value), getVolume(), setVolume(value), copy(source, recursive), clone(recursive)`
- **Jebakan/pelajaran:** Hanya sumber buffer yang hasPlaybackControl; media/stream/node: play/pause/stop warn dan no-op. BufferSource sekali pakai — dibuat ulang tiap play, offset disimpan saat pause. copy() tidak menyalin sumber (warn). Context bisa suspended oleh autoplay policy sampai gestur user.

### `audio/AudioAnalyser.js` — 97 baris
- **Fungsi:** AnalyserNode FFT: getFrequencyData (Uint8Array dipakai ulang), getAverageFrequency.
- **Kelas/ekspor:** AudioAnalyser
- **API penting:** `constructor(audio, fftSize = 2048), getFrequencyData(), getAverageFrequency()`
- **Jebakan/pelajaran:** fftSize harus pangkat dua; data buffer yang sama dikembalikan — salin bila disimpan. Rata-rata frekuensi kasar untuk visualisasi beat.

### `audio/AudioContext.js` — 40 baris
- **Fungsi:** Singleton konteks audio global: getContext() lazy-create (window.AudioContext||webkitAudioContext), setContext() injeksi.
- **Kelas/ekspor:** AudioContext
- **API penting:** `static getContext(), static setContext(value)`
- **Jebakan/pelajaran:** Satu konteks bersama semua Audio; membuat konteks sendiri per suara = batas browser & tidak sinkron. setContext untuk testing/kustom.

### `audio/AudioListener.js` — 218 baris
- **Fungsi:** Listener Object3D (tempel ke kamera): gain input, filter master, masterVolume, updateMatrixWorld set posisi/orientasi listener + Timer timeDelta.
- **Kelas/ekspor:** AudioListener extends Object3D
- **API penting:** `constructor(), getInput(), removeFilter(), getFilter(), setFilter(value), getMasterVolume(), setMasterVolume(value), updateMatrixWorld(force)`
- **Jebakan/pelajaran:** Harus ditambah ke scene graph (biasanya kamera) agar updateMatrixWorld jalan; tanpa itu suara posisional tidak mengikuti kamera. timeDelta dipakai PositionalAudio/Audio untuk sinkronisasi.

### `audio/PositionalAudio.js` — 253 baris
- **Fungsi:** Audio 3D PannerNode: refDistance, rolloffFactor, distanceModel, maxDistance, directional cone, updateMatrixWorld posisi+orientasi.
- **Kelas/ekspor:** PositionalAudio extends Audio
- **API penting:** `constructor(listener), connect(), disconnect(), getOutput(), getRefDistance(), setRefDistance(value), getRolloffFactor(), setRolloffFactor(value), getDistanceModel(), setDistanceModel(value), getMaxDistance(), setMaxDistance(value), setDirectionalCone(coneInnerAngle, coneOuterAngle, coneOuterGain), updateMatrixWorld(force)`
- **Jebakan/pelajaran:** Parameter jarak menentukan redaman — refDistance terlalu kecil = suara cepat hilang. Orientasi mengikuti quaternion dunia objek. connect/disconnect meng-override rantai ke panner.


## Total kelompok C

- **72 file, 23.017 baris nyata** (math 29/14.003, extras 25/5.711, helpers 13/1.917, audio 5/1.386).
- File terbesar: Matrix4 1.332, Vector3 1.263, Vector4 1.063, Color 967, Quaternion 908 baris.


## Temuan terpenting lintas file

1. **Mutasi in-place + buffer temp level-modul adalah pola inti math.** Hampir semua operasi Vector/Matrix/Quaternion/Color mengubah `this` dan mengembalikan `this`; file memakai `_vector/_matrix/_quaternion` bersama untuk menghindari alokasi. Pelajaran: clone sebelum menyimpan, waspadai aliasing, dan jangan panggil bersarang yang memakai temp sama (mis. CatmullRomCurve3).
2. **Color-space adalah jebakan terbesar yang senyap.** Working space linear; `setHex/setStyle` default sRGB sedangkan `setRGB/setHSL` default working (linear). ColorManagement hanya mendefinisikan LinearSRGB+SRGB di file ini; space lain didaftarkan modul lain, dan `enabled=false` mematikan semua konversi.
3. **r185+ bergerak ke WebGPU/reversed-depth:** Frustum, FrustumArray, Matrix4.makePerspective/Orthographic menerima `coordinateSystem` + `reversedDepth`. FrustumArray (pool frustum ArrayCamera) dan Matrix2 (sangat minimal, tanpa clone/multiply) serta BezierInterpolant (tangent COLLADA/Maya, fallback linear senyap) adalah permukaan baru yang mudah diasumsikan salah.
4. **Deprecation aktif:** Matrix3.scale/rotate/translate deprecated r185 (warnOnce) -> makeScale/makeRotation/makeTranslation.
5. **Kurva: `t` parametrik != jarak.** getPointAt/getSpacedPoints memakai tabel arc-length (200 divisi, cache); ubah titik kontrol wajib `needsUpdate=true`. Path.arc relatif vs absarc absolut; ShapePath fill-rule evenodd tidak didukung (fallback nonzero + warn); earcut adalah vendored mapbox 3.0.2 — jangan edit.
6. **Helper terbagi dua kubu:** yang sinkron otomatis lewat updateMatrixWorld (Box3Helper, PlaneHelper, SkeletonHelper) vs yang wajib `update()` manual (BoxHelper, CameraHelper, semua light helper). Semua punya dispose(); ArrowHelper membuang geometri yang dibagi antar-instance. PointLightHelper sphereSize tanpa default nyata.
7. **Audio: hanya sumber buffer yang bisa dikontrol.** Media/stream/node membuat hasPlaybackControl=false (play/pause/stop warn+no-op), BufferSource sekali pakai dibuat ulang tiap play, copy tidak menyalin sumber, dan AudioListener harus menempel di scene graph/kamera. Satu AudioContext singleton bersama.
8. **PMREMGenerator.dispose tidak membuang hasil** — render target keluaran milik pemanggil. TextureUtils.contain/cover hanya memutasi repeat/offset (butuh RepeatWrapping bila repeat>1). Controls basis kosong: subclass yang lupa dispose membocorkan listener DOM.
