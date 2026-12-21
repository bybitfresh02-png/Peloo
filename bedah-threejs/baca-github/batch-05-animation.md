# Batch 5 — src/animation (GitHub mrdoob/three.js branch dev)

Dibaca 2026-12-21 langsung dari halaman blob GitHub via `browser.open`
(tanpa clone/instal/menjalankan script repo). Pembanding lokal:
`~/workspace/motion_video/practice/exporter/node_modules/three/src/animation/`
(three 0.187.0). "Baris GitHub" = nomor baris sumber tertinggi di gutter
halaman blob; "baris lokal" = `wc -l`.

## Daftar file dev

Folder `src/animation` di dev berisi persis 8 file + subfolder `tracks/`:
AnimationAction, AnimationClip, AnimationMixer, AnimationObjectGroup,
AnimationUtils, KeyframeTrack, PropertyBinding, PropertyMixer.
Listing `tracks/` yang terekstrak hanya menampilkan
QuaternionKeyframeTrack.js (ekstraksi folder tidak lengkap), tetapi kelima
blob track lain (Boolean/Color/Number/String/Vector) berhasil dibuka
langsung dan ada di dev. Jadi total 14 file, sama persis dengan lokal —
tidak ada file baru/hilang.

## Status baca (jujur)

| File | Baris dev | Baris lokal | Status baca dev |
|---|---:|---:|---|
| AnimationMixer.js | 859 | 860 | PENUH (2 halaman, line_start) |
| AnimationClip.js | 502 | 502 | HAMPIR PENUH — ekor terekstrak L599–663 kena 429, tidak diulang |
| AnimationAction.js | ? | 946 | GAGAL 429 — tidak diulang dalam batch ini |
| AnimationObjectGroup.js | 423 | 423 | PENUH |
| AnimationUtils.js | 526 | 519 | PENUH (2 halaman) |
| KeyframeTrack.js | 692 | 692 | HAMPIR PENUH — ekor terekstrak L543–782 kena 429, tidak diulang |
| PropertyMixer.js | 385 | 385 | PENUH |
| PropertyBinding.js | 812 | 794 | PENUH (2 halaman) |
| tracks/BooleanKeyframeTrack.js | 55 | 55 | PENUH |
| tracks/ColorKeyframeTrack.js | 36 | 36 | PENUH |
| tracks/NumberKeyframeTrack.js | 36 | 36 | PENUH |
| tracks/QuaternionKeyframeTrack.js | 51 | 51 | PENUH |
| tracks/StringKeyframeTrack.js | 55 | 55 | PENUH |
| tracks/VectorKeyframeTrack.js | 36 | 36 | PENUH |

Catatan 429: rate limit layanan browser. Sesuai aturan, request yang gagal
tidak diulang dalam batch ini; file lain yang independen dilanjutkan satu
per satu berjeda ±30 detik dan berhasil. Antrean ulang batch berikutnya:
AnimationAction.js (penuh), ekor AnimationClip.js (parseKeyframeTrack),
ekor KeyframeTrack.js (sisa validate/optimize/clone/prototype).

## Isi penting per file

### AnimationMixer.js (859 dev / 860 lokal) — PENUH
Player animasi per root object (EventDispatcher). `time`, `timeScale`
(0 = pause semua). Memory manager internal: array aktif|inaktif untuk
actions, bindings, control interpolants (swap partition, bukan splice),
cache per clipUuid/rootUuid/trackName, `stats` getter.
`clipAction(clip|nama, optionalRoot, blendMode)` — cache: panggilan sama
mengembalikan action yang sama; blendMode default dari clip.
`existingAction`, `stopAllAction`, `update(deltaTime)` (jalankan semua
action aktif lalu `binding.apply(accuIndex)`; accuIndex flip tiap frame),
`setTime(t)` (nolkan mixer+semua action, `_loopCount=-1`, lalu update),
`getRoot`, `uncacheClip/uncacheRoot/uncacheAction`.
Aktivasi action: `saveOriginalState()` saat binding pertama dipakai;
deaktivasi: `restoreOriginalState()` — pose asli kembali otomatis.
**Beda vs lokal:** hanya -1 baris; yang terlihat: doc `update()` di dev
menyebut delta "from Timer" saja, lokal "from Clock or Timer" (Clock
tampaknya sudah dibuang dari dev). Logika lain identik sejauh terbaca.

### AnimationClip.js (502/502) — hampir penuh
Wadah tracks: `name, tracks, duration (-1 = hitung dari track terpanjang),
blendMode, uuid, userData`. Statik: `parse(json)` (fps→frameTime, scale
track), `toJSON`, `CreateFromMorphTargetSequence` (track
`.morphTargetInfluences[nama]` 0-1-0, duplikat key awal di akhir untuk
loop mulus), `findByName` (array / object.animations /
geometry.animations), `CreateClipsFromMorphTargetSequences` (regex
`^([\w-]*?)([\d]+)$` mengelompokkan Walk_001 dst).
Instance: `resetDuration, trim, validate, optimize, clone, toJSON`.
Helper `getTrackTypeForValueTypeName`: scalar/double/float/number/integer
→Number; vector/vector2/3/4→Vector; color/quaternion/bool/boolean/string.
**Beda vs lokal:** jumlah baris sama, isi terbaca identik. Ekor
`parseKeyframeTrack` belum terverifikasi di dev (429); di lokal ia
memakai flattenJSON untuk format keys lama dan memulihkan
settings in/outTangents Bezier.

### AnimationAction.js (lokal 946) — DEV BELUM TERBACA (429)
Ringkasan LOKAL saja, jangan dianggap dev: satu clip yang sedang
dimainkan mixer. Default `loop=LoopRepeat, repetitions=Infinity, time=0,
timeScale=1, weight=1, paused=false, enabled=true,
clampWhenFinished=false, zeroSlopeAtStart/End=true`.
API: play/stop/reset/isRunning/isScheduled/startAt/setLoop,
setEffectiveWeight/getEffectiveWeight, fadeIn/fadeOut/crossFadeFrom/
crossFadeTo/stopFading, setEffectiveTimeScale/getEffectiveTimeScale,
setDuration, syncWith, halt, warp/stopWarping, getMixer/getClip/getRoot.
Event di mixer: `finished` dan `loop` (dengan loopDelta). Ending
interpolant: ZeroSlope/ZeroCurvature/WrapAround.
Ini file paling penting buat crossfade karakter — wajib antre ulang.

### AnimationObjectGroup.js (423/423) — PENUH
Banyak objek berbagi satu state animasi: pass group sebagai root mixer.
`add/remove/uncache` variadic, wilayah cached|active, stats.
Batasan resmi: properti harus kompatibel antar objek; satu properti tidak
boleh dikontrol via group DAN langsung bersamaan. Error bila UUID sama
untuk objek berbeda. **Beda vs lokal:** tidak ada (423=423, import sama
termasuk `error` dari `../utils.js`).

### AnimationUtils.js (526 dev / 519 lokal, +7) — PENUH
Fungsi + wrapper class statik: `convertArray, isTypedArray, hasTangents`
(settings in+outTangents), `getKeyframeOrder, sortedArray, flattenJSON`
(format AOS lama), `subclip(source, name, startFrame, endFrame, fps=30)`
(clone, potong per frame, shift ke t=0, resetDuration),
`makeClipAdditive(target, referenceFrame=0, referenceClip, fps=30)`
(skip bool/string; quaternion dikonjugasi; blendMode→Additive).
**Beda vs lokal (nyata):** di `makeClipAdditive`, dev kini me-loop
`for k += 4` ke SELURUH valueSize track quaternion sehingga tangent
in/out cubic-spline glTF ikut dirotasi oleh konjugat referensi; lokal
0.187.0 hanya memutar nilai quaternion tengahnya (offset targetOffset),
tangent tertinggal. Komentar dev eksplisit soal ini. Artinya additive
clip dari animasi glTF cubic-spline di lokal bisa miring easing-nya.

### KeyframeTrack.js (692/692) — hampir penuh
Basis semua track: constructor menolak nama undefined / times kosong;
times/values dikonversi ke TimeBufferType/ValueBufferType (Float32Array).
`toJSON` statik (termasuk settings tangents bila ada). Factory interpolant:
Discrete/Linear/Smooth(Cubic)/Bezier (Bezier membaca
`settings.inTangents/outTangents` pasangan [time,value] per key per
komponen). `setInterpolation` fallback ke default + warn bila tak didukung
tipe track; `getInterpolation` dari identitas factory. `getValueSize =
values.length/times.length`. `shift/scale` ikut menggeser/menskala waktu
tangent Bezier. `trim` tidak menggeser key (nilai interpolasi tidak
berubah), track kosong dilarang (minimal 1 key dipertahankan).
`validate` cek valueSize bulat, track tak kosong, urutan waktu, NaN.
Ekor (sisa validate, `optimize` buang key berurutan ekuivalen, `clone`
menyalin factory + settings, prototype ValueTypeName='',
DefaultInterpolation=Linear) belum terverifikasi di dev (429) — itu isi
lokal; baris dev=692 sama persis dengan lokal.
**Beda vs lokal:** tidak terlihat pada bagian terbaca.

### PropertyMixer.js (385/385) — PENUH
Buffer akumulasi berbobot per properti: layout
`[incoming|accu0|accu1|orig|addAccu|(work khusus quaternion)]`,
Float64Array (Array untuk string/bool). Mix function per tipe:
quaternion=_slerp/_slerpAdditive (multiply lalu slerp), string/bool=
_select (t>=0.5), lain=_lerp/_lerpAdditive. `accumulate` bobot relatif
`weight/currentWeight`; `apply`: bila total weight<1 dicampur balik ke
nilai original (1-weight), additive ditambah, dan binding hanya ditulis
bila accu berubah dari frame sebelumnya (hemat update scene graph).
`saveOriginalState/restoreOriginalState`, identitas additive (0, atau
quaternion [0,0,0,1], atau salinan original untuk bool/string).
**Beda vs lokal:** tidak ada.

### PropertyBinding.js (812 dev / 794 lokal, +18) — PENUH
Mengikat nama track ke properti scene graph. Regex parse:
`nodeName.property[accessor]`, `node.material.property`,
`uuid.object[index].property[index]`, `parent/node.property`,
`.bones[Armature.DEF_cog].position`, `scene:obj:obj.position`.
Karakter reserved `[] . : /`; `sanitizeNodeName` spasi→underscore +
buang reserved. `findNode`: root bila nama kosong/'.'/sama dengan
root.name/uuid; cari di skeleton bones dulu, lalu subtree (name/uuid).
`bind()` state pattern: objectName khusus materials/bones/map
(map: `target.map` atau `material.map`), morphTargetInfluences
nama→indeks via morphTargetDictionary, binding type
Direct/ArrayElement/EntireArray/HasFromToArray, versioning
None/NeedsUpdate(material)/MatrixWorldNeedsUpdate(Object3D).
Composite untuk AnimationObjectGroup.
**Beda vs lokal (nyata, keamanan):** dev menambah
`_unsafeKeys = ['__proto__','constructor','prototype']` dan `bind()`
menolak (error + return) bila objectName/objectIndex/propertyName/
propertyIndex termasuk unsafe — mencegah track jahat dari file
glTF/JSON tak tepercaya menulis ke prototype chain. Lokal 0.187.0 belum
punya guard ini. (`map` di supportedObjectNames sudah ada di lokal.)

### Keluarga tracks/ — semua PENUH, semua sama dengan lokal
- Boolean (55): ValueTypeName 'bool', buffer Array, selalu
  InterpolateDiscrete, Linear/Smooth factory = undefined.
- Color (36): 'color', sisanya warisan (Float32Array, Linear default).
- Number (36): 'number', warisan.
- Quaternion (51): 'quaternion', Linear factory diganti
  QuaternionLinearInterpolant (slerp), Smooth = undefined (InterpolateSmooth
  tidak didukung quaternion).
- String (55): 'string', buffer Array, selalu Discrete.
- Vector (36): 'vector', warisan.
Pola: track tipis; semua perilaku di KeyframeTrack + interpolant.
InterpolateBezier tersedia untuk Number/Vector/Color lewat basis.

## Beda dev vs lokal 0.187.0 — ringkasan
1. PropertyBinding +18: guard `_unsafeKeys` anti prototype-pollution.
2. AnimationUtils +7: makeClipAdditive memutar tangent quaternion
   cubic-spline juga, bukan cuma nilainya.
3. AnimationMixer -1: doc update() hanya menyebut Timer (Clock hilang).
4. Sisanya yang terbaca penuh: identik (ObjectGroup, PropertyMixer,
   6 track; Clip & KeyframeTrack baris sama, ekor belum terverifikasi).
5. AnimationAction dev belum diketahui (429).

## Temuan terpenting buat animasi karakter kita
1. **Crossfade/additive adalah jalan resmi anti-kaku**: mixer+action
   mendukung banyak clip berbobot bersamaan (fadeIn/Out, crossFade,
   weight<1 otomatis blend balik ke pose original di PropertyMixer).
   Pose diam bisa jadi lapisan additive (napas, gemetar takut) di atas
   clip jalan — persis kebutuhan karakter horor yang "terus bergerak".
   Tapi ingat bug lokal makeClipAdditive untuk tangent cubic-spline.
2. **InterpolateSmooth/Bezier ada di Number/Vector/Color track** —
   keyframe prosedural kita tidak harus Linear; Smooth (CubicInterpolant)
   dan Bezier bertangent memberi easing organik tanpa kurva manual.
   Quaternion hanya Linear(slerp)/Discrete — rotasi tulang tidak bisa
   Smooth, jadi kepadatan key quaternion menentukan kehalusan.
3. **Nama track = kontrak**: `tulang.position`, `.bones[Nama].quaternion`,
   `.morphTargetInfluences[senyum]`, `mesh.material.color`,
   `mesh.map.offset` semua bisa dianimasikan mixer tanpa kode per frame.
   Nama node tidak boleh mengandung `[] . : /` (sanitizeNodeName) —
   penting saat menamai tulang/bagian karakter prosedural kita.
4. **Boolean/String track discrete** cocok untuk saklar ekspresi/visible/
   teks label per keyframe dalam clip yang sama.
5. **setTime + update(delta) deterministik** cocok untuk render offline
   frame-by-frame kita: lompat ke waktu eksak tanpa akumulasi error.
6. **AnimationObjectGroup**: satu clip menggerakkan banyak karakter
   identik (kerumunan) dengan satu mixer; add/remove saat jalan.
7. Guard unsafeKeys dev: kalau nanti memuat clip dari file luar,
   0.187.0 lokal belum terlindungi — saring nama track sendiri.
