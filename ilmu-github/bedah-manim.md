# Bedah ManimCommunity/manim — folder `manim/`

Dibedah 2026-12-21 langsung dari halaman GitHub (`browser.open`/`browser.search`
saja). Tanpa instal, tanpa clone, tanpa menjalankan script repo, tanpa WASM.
Catatan kemarin dibaca dulu: `~/workspace/ilmu-github/manim.md` (file inti
kemarin ditutup lewat docs resmi karena 429).

Commit `main` saat dibaca: `8c3e74176c9c974782133c90a1ba874908e4dd9c`
(sama dengan kemarin). Versi paket 0.22.1; docs `latest/preview` sudah
menyebut v0.30.0a1 — refactor besar sedang jalan, path modul bergerak
(mis. kamera pindah ke `renderer/cairo/camera.py`, bukan `camera/`).

## Kejadian 429 (jujur)

- Listing `manim/animation/` kembali terpotong: hanya
  `transform_matching_parts.py` yang muncul (persis seperti kemarin).
- Sesudah itu 4 `browser.open` paralel (listing `_config/`, `renderer/`,
  `mobject/types/`, `mobject/geometry/`) semuanya kena **429**.
- `composition.py` dan `scene/scene.py` dicoba satu-satu sesudahnya: tetap 429.
- Dicoba lagi sekali di akhir (`utils/rate_functions.py`): tetap 429.
- Jadi sesi ini hanya **satu file inti terbaca penuh dari GitHub**:
  `animation/animation.py`. Sisanya ditutup lewat cuplikan
  `browser.search` (docs resmi `docs.manim.community` termasuk halaman
  `_modules` yang memuat sumber, indeks modul v0.22.1, dan cuplikan sumber
  lama) + catatan kemarin. Itu **bukan** baca baris-per-baris, dan tabel di
  bawah membedakannya.

## Peta folder `manim/` (listing GitHub, terbaca penuh)

```
manim/
  _config/  _run/  animation/  cli/  mobject/  opengl/  plugins/
  renderer/  scene/  templates/  utils/
  __init__.py  __main__.py  _version.py  constants.py  data_structures.py
  manager.py  timeline.py  typing.py  py.typed
```

Koreksi atas daftar tugas: **tidak ada** `camera/` dan `config/` di `main`
sekarang. Kamera ada di `renderer/cairo/camera.py` (+ kamera OpenGL di
renderer OpenGL); config ada di `_config/` (`_config/utils.py` berisi
`ManimConfig`, plus `logger_utils`). Folder yang tidak disebut tugas tapi
nyata: `_run/`, `cli/`, `opengl/`, `plugins/`, `templates/`, dan file baru
hasil refactor `manager.py` + `timeline.py`.

### `manim/scene/` (listing penuh, 10 file)

`__init__.py, audio_mixer.py, moving_camera_scene.py, scene.py,
scene_file_writer.py, section.py, three_d_scene.py, vector_space_scene.py,
video_segment_encoder.py, zoomed_scene.py`

### `manim/mobject/` (listing penuh)

Subfolder: `geometry/ graphing/ opengl/ svg/ text/ three_d/ types/`.
File: `__init__.py, frame.py, graph.py, logo.py, matrix.py, mobject.py,
table.py, utils.py, value_tracker.py, vector_field.py`.

Isi subfolder (dari indeks modul docs v0.22.1, bukan listing GitHub —
listing `types/` dan `geometry/` kena 429):
- `geometry/`: `arc, boolean_ops, labeled, line, polygram, shape_matchers, tips`
- `graphing/`: `coordinate_systems, functions, number_line, probability, scale`
- `svg/`: `brace, svg_mobject`
- `text/`: `code_mobject, numbers, tex_mobject, text_mobject, typst_mobject`
- `three_d/`: `polyhedra, three_d_utils, three_dimensions`
- `types/`: `image_mobject, point_cloud_mobject, vectorized_mobject`
- `opengl/`: implementasi OpenGL paralel (`OpenGLMobject` dkk.) — belum dipetakan rinci.

### `manim/utils/` (listing penuh)

Subfolder: `color/ docbuild/ testing/`. File (31 termasuk `__init__.py`):
`bezier, caching, commands, config_ops, debug, deprecation, exceptions,
family, family_ops, file_ops, hashing, images, importing, ipython_magic,
iterables, module_ops, opengl, parameter_parsing, paths, polylabel, qhull,
rate_functions, simple_functions, sounds, space_ops, tex, tex_file_writing,
tex_templates, typst_file_writing, unit` (semua `.py`).
`utils/color/` berisi `core` (`ManimColor`) + palet bernama
(`AS2700, BS381, DVIPSNAMES`, dst. dari indeks modul).

### `manim/animation/` (listing terpotong; modul dari indeks docs v0.22.1)

`animation, changing, composition, creation, fading, growing, indication,
movement, numbers, rotation, specialized, speedmodifier, transform,
transform_matching_parts` + subfolder `updaters/`
(`mobject_update_utils, update`). Dua modul di luar daftar tugas:
`changing` dan `specialized`.

### `renderer/`, `_config/` (listing kena 429; dari kemarin + docs)

`renderer/` berisi `cairo/`, `opengl/`, `protocol.py`, `_execution.py`
(kemarin). Kamera Cairo: `renderer/cairo/camera.py` dengan
`__all__ = [Camera, MovingCamera, MultiCamera, ThreeDCamera]`.
Renderer: `CairoRenderer`, `OpenGLRenderer`. `_config/utils.py`:
`ManimConfig` (MutableMapping, satu sumber kebenaran config global).

## Tabel cakupan jujur

Status: **PENUH** = terbaca penuh dari GitHub sesi ini;
**CUPLIKAN** = kelas/fungsi teridentifikasi dari cuplikan search/docs
`_modules` sesi ini dan/atau kemarin, bukan baca penuh;
**NAMA** = baru terpetakan namanya; **429** = dicoba, terblokir.

| Path | Baris terbaca | Status | Fungsi / konsep | Pelajaran buat pipeline kita |
|---|---|---|---|---|
| `animation/animation.py` | 768/768 baris sumber (1017 baris tampilan browser) | PENUH | `Animation, Wait, Add, override_animation`; parameter `lag_ratio/run_time/rate_func/reverse_rate_function/remover/introducer/suspend_mobject_updating`; siklus `begin→interpolate(alpha)→finish→clean_up_from_scene`; `get_sub_alpha` = rumus stagger; `prepare_animation` mengubah `.animate` builder jadi Animation; `Wait(frozen_frame, stop_condition)`; `Add` = tampil instan sebagai animasi yang bisa digrup; `set_default` per kelas | Ini kontrak timeline kita: satu animasi = fungsi alpha murni + durasi + easing + flag masuk/keluar. `introducer/remover` menyelesaikan "kapan aktor masuk/keluar scene" secara deklaratif. `Wait` beku = frame tidak perlu di-render ulang. Easing diterapkan di `get_sub_alpha` (titik tunggal), bukan tersebar |
| `animation/composition.py` | cuplikan | CUPLIKAN (429 saat dibuka) | `AnimationGroup, Succession, LaggedStart, LaggedStartMap`; `DEFAULT_LAGGED_START_LAG_RATIO=0.05`; `build_animations_with_timings`: start anak = cumsum(run_time × lag_ratio), run_time grup = max end; rate_func grup default `linear` | Komposisi waktu cukup satu mekanisme: daftar anak + lag_ratio. 0=paralel, 1=sekuensial, di antaranya overlap. Jangan bikin tiga sistem (paralel/seri/stagger) terpisah |
| `animation/creation.py` | cuplikan | CUPLIKAN | `ShowPartial, Create/Uncreate, DrawBorderThenFill, Write/Unwrite, ShowIncreasingSubsets, ShowSubmobjectsOneByOne, AddTextLetterByLetter, AddTextWordByWord, TypeWithCursor, SpiralIn` | `ShowPartial(a,b)` = jendela progres gambar outline — primitif untuk garis/label yang "digambar". Teks kata-per-kata adalah animasi kelas satu, bukan trik subtitle |
| `animation/fading.py` | cuplikan | CUPLIKAN | `FadeIn/FadeOut` dengan `shift=` dan `scale=` | Fade yang baik selalu berarah/berskala sedikit; fade polos terasa mati. Default kita: fade+geser kecil |
| `animation/growing.py` | cuplikan | CUPLIKAN | `GrowFromCenter, GrowFromPoint, GrowFromEdge, GrowArrow, SpinInFromNothing` | Titik asal tumbuh adalah parameter eksplisit — pop-in label dari mulut/posisi karakter, bukan dari tengah layar |
| `animation/indication.py` | cuplikan | CUPLIKAN | `FocusOn, Indicate, Flash, Circumscribe, Wiggle, ApplyWave, Blink, ShowPassingFlash(+WithThinningStrokeWidth)`; `Indicate`/`FocusOn` adalah subclass `Transform` dengan rate there-and-back | Penekanan = transform sementara yang kembali ke asal; tidak mengubah keadaan permanen. Resep sorot benda terkutuk / label kuning tanpa merusak state shot berikutnya |
| `animation/movement.py` | cuplikan | CUPLIKAN | `Homotopy, SmoothedVectorizedHomotopy, ComplexHomotopy, PhaseFlow, MoveAlongPath`; `MoveAlongPath.interpolate_mobject`: `point = path.point_from_proportion(rate_func(alpha)); mobject.move_to(point)` | Gerak sepanjang jalur = sampel kurva pada proporsi alpha. Homotopy = fungsi titik (x,y,z,t)→(x',y',z') — deformasi umum (gelombang air, distorsi hantu) dalam satu primitif |
| `animation/numbers.py` | cuplikan | CUPLIKAN | `ChangingDecimal, ChangeDecimalToValue` | Angka yang berubah dianimasikan sebagai objek, bukan teks diganti per frame — untuk skor/counter/angka lompatan pocong |
| `animation/rotation.py` | cuplikan | CUPLIKAN | `Rotate` (sekali, sudut+sumbu+titik), `Rotating` (kontinu, rate linear) | Bedakan rotasi peristiwa vs rotasi keadaan (updater). `.animate.rotate` besar melengkung aneh; pakai Rotate eksplisit |
| `animation/speedmodifier.py` | cuplikan | CUPLIKAN | `ChangeSpeed` membungkus animasi lain, mengubah kecepatan di tengah jalan | Speed-ramp adalah pembungkus (wrapper), bukan parameter tiap animasi — slow-mo jump-scare tanpa menghitung ulang run_time |
| `animation/transform.py` | cuplikan | CUPLIKAN | `Transform, ReplacementTransform, TransformFromCopy, Clockwise/CounterclockwiseTransform, MoveToTarget, Restore, Swap, CyclicReplace, FadeTransform, ApplyMethod, ApplyPointwiseFunction, ApplyMatrix, ScaleInPlace, ShrinkToCenter`; `path_arc/path_func`; penyelarasan data sebelum interpolasi | Morph jangan blink; beda Transform vs ReplacementTransform adalah soal identitas sesudahnya — sumber bug referensi basi. `generate_target→MoveToTarget` dan `save_state→Restore` = nyatakan keadaan akhir, mesin interpolasi |
| `animation/transform_matching_parts.py` | nama dari listing + cuplikan | CUPLIKAN | `TransformMatchingTex, TransformMatchingShapes`: bagian yang cocok terbang ke posisi baru, sisanya fade | Kata/elemen yang sama antar-shot terbang, bukan fade-out/in. Keterbacaan motion typography naik besar |
| `animation/changing.py` | cuplikan | CUPLIKAN | `AnimatedBoundary, TracedPath` | Jejak gerak (trail) dan outline berdenyut adalah animasi bawaan — efek ekor hantu/garis energi |
| `animation/specialized.py` | cuplikan | CUPLIKAN | `Broadcast` (cincin mengembang dari titik, lag_ratio antar cincin) | Gelombang kejut/sinyal dari satu titik dengan stagger — primitif jumpscare/sonar |
| `animation/updaters/mobject_update_utils.py` | cuplikan sumber docs | CUPLIKAN | `always, f_always, always_redraw, always_shift, always_rotate, cycle_animation, turn_animation_into_updater`; `always_redraw`: `mob.add_updater(lambda _: mob.become(func()))` | Relasi kontinu dideklarasikan sekali. `turn_animation_into_updater` = animasi diskret bisa dijadikan perilaku abadi (denyut lampu). `become()` adalah kunci redraw tanpa ganti identitas |
| `animation/updaters/update.py` | nama + kemarin | CUPLIKAN tipis | `UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo` | Label mengikuti karakter = MaintainPositionRelativeTo; jangan hitung manual tiap shot |
| `scene/scene.py` | cuplikan | CUPLIKAN (429 saat dibuka) | `Scene` kanvas: `add/remove/play/wait/next_section/add_sound`; render didelegasikan ke `Manager` (setup→construct→tear_down); `random_seed`, `skip_animations`, pemisahan mobject bergerak vs statis, deteksi frozen frame | Urutan `play` = timeline. Statis vs bergerak + frame beku = optimasi CPU terbesar kita. Section = shot list resmi yang bisa di-cache per bagian |
| `scene/moving_camera_scene.py` | cuplikan | CUPLIKAN | Deprecated: sekarang semua scene kameranya bisa bergerak | Jangan bikin kelas scene khusus kamera; kamera bergerak adalah kemampuan dasar |
| `scene/three_d_scene.py` | cuplikan | CUPLIKAN | `ThreeDScene, SpecialThreeDScene`; `move_camera(phi,theta,gamma,zoom,focal_distance,frame_center)`, `set_camera_orientation`, `begin_ambient_camera_rotation`, `add_fixed_in_frame_mobjects` | Kamera 3D dinyatakan dalam koordinat bola + frame_center, dianimasikan sebagai satu paket; elemen HUD/label bisa dikunci ke frame saat kamera bergerak |
| `scene/zoomed_scene.py` | cuplikan | CUPLIKAN | `ZoomedScene`: kamera kedua + display picture-in-picture | Inset zoom untuk detail (wajah hantu) tanpa memotong shot |
| `scene/vector_space_scene.py` | nama + indeks | NAMA/CUPLIKAN tipis | `VectorScene, LinearTransformationScene` | Matematika, tidak relevan kecuali ide transformasi ruang sebagai animasi |
| `scene/section.py` | cuplikan | CUPLIKAN | `Section, DefaultSectionType`: blok bangunan API video tersegmen | Shot punya nama/tipe dan bisa disimpan/dinilai terpisah |
| `scene/scene_file_writer.py` | cuplikan | CUPLIKAN | Antarmuka scene↔ffmpeg; kini "koordinasi output & perakitan artefak media"; `convert_audio` | Pisahkan penulisan media dari logika scene; segmen digabung di akhir |
| `scene/audio_mixer.py` | nama (kemarin) | NAMA | Pencampuran audio timeline, gain ducking musik di bawah suara | Cue audio ditempel offset timeline + ducking dinyatakan, bukan ditebak |
| `scene/video_segment_encoder.py` | nama (kemarin) | NAMA | Encode segmen video per play/section, bisa overlap render | Cache per shot: ubah shot 7, shot 1–6 dari cache |
| `mobject/mobject.py` | cuplikan sumber | CUPLIKAN | `Mobject, Group, _AnimationBuilder (.animate), _Updater`; keluarga submobject, `become/copy/arrange/next_to/to_edge/save_state/generate_target`, updater suspend/resume, `animation_override_for` | Satu kelas dasar untuk semua aktor: identitas + keluarga + keadaan tersimpan + updater. `.animate` menginterpolasi keadaan awal→akhir, bukan menjalankan method berangsur |
| `mobject/frame.py` | cuplikan | CUPLIKAN | `ScreenRectangle, FullScreenRectangle` — frame kamera adalah mobject sungguhan | Kamera sebagai aktor timeline: save/restore framing, zoom = ubah lebar frame, follow = updater |
| `mobject/value_tracker.py` | cuplikan | CUPLIKAN | `ValueTracker, ComplexValueTracker`: mobject tak terlihat penyimpan float, dianimasikan lewat `.animate.set_value` | Satu angka ("ketakutan" 0..1) menggerakkan gemetar kamera+vignette+tempo sekaligus, sinkron |
| `mobject/graph.py` | cuplikan | CUPLIKAN | `Graph, DiGraph, GenericGraph` (teori graf, layout function) | Kecil relevansinya; ide layout deklaratif saja |
| `mobject/types/vectorized_mobject.py` | cuplikan | CUPLIKAN | `VMobject, VGroup`: titik Bézier kubik, fill/stroke, `align_points` menyamakan jumlah kurva sebelum morph | Morph yang mulus butuh penyelarasan titik dulu; tanpa itu bentuk meledak di tengah |
| `mobject/types/image_mobject.py` | cuplikan | CUPLIKAN | `ImageMobject, ImageMobjectFromCamera` (raster di quad) | Gambar raster diperlakukan setara vektor dalam timeline; kamera bisa jadi tekstur (PiP/cermin) |
| `mobject/types/point_cloud_mobject.py` | cuplikan | CUPLIKAN | `PMobject` dan turunannya (titik+warna) | Partikel/debu/kabut sebagai keluarga titik murah |
| `mobject/geometry/*` (7 file) | indeks modul | CUPLIKAN tipis | `arc` (Circle/Dot/Arc), `line`, `polygram` (Polygon/Rectangle), `boolean_ops` (Union/Difference/Intersection), `shape_matchers` (SurroundingRectangle), `tips`, `labeled` | Boolean ops 2D untuk siluet/mask; SurroundingRectangle = kotak sorot yang mengikuti objek |
| `mobject/svg/svg_mobject.py` | cuplikan sumber docs | CUPLIKAN | `SVGMobject(VMobject)`: impor SVG jadi keluarga VMobject, cache hash SVG, gaya per path | Aset vektor masuk sebagai aktor yang bisa di-morph per bagian, dengan cache |
| `mobject/svg/brace.py` | cuplikan | CUPLIKAN tipis | `Brace, BraceLabel, ArcBrace` | Anotasi yang menyesuaikan lebar objek — pola label adaptif |
| `mobject/text/*` (5 file) | indeks modul | CUPLIKAN tipis | `text_mobject` (Pango, grup glyph), `tex_mobject`, `code_mobject`, `numbers` (DecimalNumber), `typst_mobject` | Teks sebagai grup glyph yang bisa di-stagger per huruf/kata; LaTeX/Typst tidak kita impor |
| `mobject/three_d/*` (3 file) | indeks modul | CUPLIKAN tipis | `three_dimensions` (Sphere/Cube/dll.), `polyhedra`, `three_d_utils` (normal, sudut) | Bukan pengganti Three.js kita; hanya ide shading/normal |
| `mobject/graphing/*`, `matrix.py`, `table.py`, `vector_field.py`, `logo.py`, `utils.py` | indeks/listing | NAMA–CUPLIKAN tipis | Axes/plot, matriks, tabel, medan vektor | Matematika, lewati; `vector_field`+`PhaseFlow` saja yang mungkin untuk aliran kabut |
| `renderer/cairo/camera.py` | cuplikan sumber docs | CUPLIKAN | `Camera, MovingCamera, MultiCamera, ThreeDCamera`; frame mobject, `frame_width` dari config, tinggi dari aspect ratio viewport; dimensi frame (satuan logis) ≠ resolusi piksel | Pisahkan satuan dunia dari piksel output. MultiCamera = PiP resmi. `get_mobjects_indicating_movement` = deteksi siapa yang memaksa redraw |
| `renderer/*` sisanya | kemarin | CUPLIKAN tipis | `CairoRenderer, OpenGLRenderer, protocol.py, _execution.py`; OpenGL: kamera sendiri mobject | Renderer berprotokol, bukan monolit; tapi Cairo/OpenGL Manim tidak kita impor |
| `_config/utils.py` | cuplikan | CUPLIKAN | `ManimConfig`: dict-like, property per opsi, digest dari file/CLI/tempconfig; `config` global satu sumber kebenaran | Satu objek config untuk resolusi/fps/seed/format; preset kualitas bernama; tempconfig untuk override per render |
| `constants.py` | cuplikan | CUPLIKAN | `ORIGIN/UP/DOWN/LEFT/RIGHT/IN/OUT/UL/UR/DL/DR`, `PI/TAU/DEGREES`, `QUALITIES` (flag+piksel+fps), `RendererType(CAIRO/OPENGL)`, `LineJointType` | Kosakata arah vektor ringkas (`2*RIGHT+UP`); preset kualitas sebagai data, bukan angka lepas |
| `manager.py` | cuplikan sumber docs | CUPLIKAN | `Manager`: orkestrasi lifecycle satu scene, delegasi play ke renderer, section/subcaption/audio ke file writer; preview v0.30: `evaluate()` tanpa render, `RenderedFrame`, timeline capture | Pisahkan "menjalankan scene" dari scene itu sendiri; evaluasi tanpa render untuk QA timeline murah |
| `timeline.py` | cuplikan | CUPLIKAN | Eksperimental: rekam play/wait/section/caption/sound + waktu + baris kode sumber, ekspor JSON deterministik (`manim.timeline` v1) | Timeline sebagai data yang bisa diekspor/diperiksa/diff — persis yang kita butuhkan untuk audit shot sebelum render mahal |
| `data_structures.py`, `typing.py`, `__init__.py`, `__main__.py`, `_version.py` | nama | NAMA | Struktur data internal, alias tipe, ekspor publik, entry CLI | Belum dibedah; `__init__` menentukan permukaan API publik |
| `utils/rate_functions.py` | cuplikan | CUPLIKAN (429 di percobaan akhir) | Non-standar: `linear, smooth, rush_into, rush_from, slow_into, double_smooth, there_and_back(+with_pause), running_start, not_quite_there, wiggle, squish_rate_func, lingering, exponential_decay`; standar easings.net tidak diekspor langsung | Perpustakaan easing kita sendiri di JS; `squish(func,a,b)` = jendela aktif per elemen dalam shot panjang; `there_and_back_with_pause` = pola muncul–diam–hilang |
| `utils/bezier.py` | cuplikan | CUPLIKAN | `bezier(points)→callable`, `partial_bezier_points`, `bezier_remap`, aproksimasi kuadratik dari kubik, handle points mulus, `interpolate/inverse_interpolate/integer_interpolate` | Kurva sebagai fungsi yang bisa disampel sebagian (gambar progresif) dan di-remap jumlah segmennya untuk morph |
| `utils/simple_functions.py` | cuplikan | CUPLIKAN | `sigmoid, clip, binary_search, choose` | Kecil dan murni; sigmoid adalah jantung `smooth` |
| `utils/space_ops.py` | cuplikan | CUPLIKAN | `normalize(fall_back), get_norm, cross, angle_between_vectors, rotate_vector, rotation_matrix(+quaternion), regular_vertices, shoelace, find_intersection, earclip_triangulation` | Normalize wajib punya fallback nol; triangulasi earclip untuk fill poligon — di JS pakai yang sudah ada, jangan tulis ulang |
| `utils/color/` (`core` + palet) | cuplikan | CUPLIKAN | `ManimColor` internal RGBA float 0..1, `parse`, `interpolate`, `color_gradient`, palet bernama | Warna sebagai nilai yang bisa diinterpolasi dengan alpha, bukan string hex lepas |
| `utils/*` sisanya (25 file) | listing + kemarin | NAMA–CUPLIKAN tipis | `caching/hashing` (cache per animasi), `paths` (straight_path/path_func), `family/family_ops`, `iterables`, `sounds`, `tex*`, `ipython_magic`, dll. | `paths` + `hashing/caching` paling relevan; sisanya infrastruktur Python |

## Hitungan tercakup vs total terpetakan

Total terpetakan (file modul teridentifikasi, tanpa `__init__.py` dan palet
warna): animation 16, scene 9, mobject ±35, utils 30, renderer ±6,
`_config` 2, akar `manim/` 5 (`constants, data_structures, manager,
timeline, typing`) = **±103 file**.

- Terbaca **penuh baris-per-baris dari GitHub**: **1/103**
  (`animation/animation.py`, 768 baris) + listing penuh 4 folder
  (`manim/`, `scene/`, `mobject/`, `utils/`) + kemarin README &
  `pyproject.toml` penuh.
- Tercakup **konsep/kelas/fungsi** lewat cuplikan search/docs + kemarin:
  **±65/103** (semua file prioritas tugas masuk kategori ini atau penuh).
- Baru **nama saja**: ±38/103, terutama `utils/*` infrastruktur,
  `mobject/graphing/*`, `opengl/`, `cli/`, `plugins/`, `templates/`, `_run/`.
- **429**: listing `_config/`, `renderer/`, `mobject/types/`,
  `mobject/geometry/`; file `composition.py`, `scene/scene.py`,
  `utils/rate_functions.py` (percobaan akhir). Listing `animation/`
  terpotong 1 file, sama seperti kemarin.

## Temuan terpenting (di luar catatan kemarin)

1. **Kamera sudah pindah rumah**: tidak ada `camera/`; kamera Cairo di
   `renderer/cairo/camera.py`, `MovingCameraScene` deprecated, semua scene
   kameranya bergerak. Frame tetap mobject. MultiCamera resmi untuk PiP.
2. **`Manager` + `Timeline` adalah arah refactor**: lifecycle keluar dari
   `Scene`, timeline play/wait/section/caption/sound bisa diekspor JSON
   deterministik dengan baris kode sumber, dan `evaluate()` menjalankan
   scene tanpa render. Ini pola audit-sebelum-render yang harus kita tiru.
3. **`Animation` punya flag `introducer/remover` + `Add` sebagai animasi**:
   masuk/keluar aktor adalah bagian timeline yang bisa digrup dan
   di-stagger, bukan efek samping `scene.add`.
4. **Satu mekanisme komposisi**: `AnimationGroup` dengan `lag_ratio`
   mencakup paralel (0), sekuensial (1), dan overlap di antaranya;
   `Succession`/`LaggedStart` hanya preset. Default lag LaggedStart 0.05,
   bukan 0.5 seperti yang tertulis di catatan kemarin untuk LaggedStartMap.
5. **Easing diterapkan di satu titik** (`get_sub_alpha`), dan file itu
   sendiri mengakui jebakannya: subclass yang override `interpolate_mobject`
   harus menerapkan rate_func manual. Di pipeline kita: scheduler yang
   menerapkan easing, animasi menerima progres jadi.

## Sisa antrean

1. Baca penuh dari GitHub (menunggu 429 reda, satu-satu jangan paralel):
   `composition.py`, `transform.py`, `creation.py`, `scene/scene.py`,
   `mobject/mobject.py`, `utils/rate_functions.py`, `utils/bezier.py`,
   `manager.py`, `timeline.py`, `renderer/cairo/camera.py`.
2. Listing yang kena 429: `_config/`, `renderer/`, `mobject/types/`,
   `mobject/geometry/`, dan listing `animation/` yang terpotong.
3. Belum dipetakan rinci: `opengl/`, `cli/`, `plugins/`, `templates/`,
   `_run/`, `mobject/opengl/`, `utils/color/` palet, `data_structures.py`.
4. Di luar folder `manim/`: `tests/`, `example_scenes/` — belum disentuh.

Lisensi tetap seperti kemarin: MIT dobel (3blue1brown LLC + Manim Community
Developers); curi konsep, tulis ulang di JS, jangan salin kode tanpa
menyertakan lisensi.


---

## Pembaruan antrean — sesi lanjutan 2026-12-21 (12:15 WIB)

Metode sama: hanya `browser.open`/`browser.search`, satu-satu dengan jeda
±18–25 detik antar-`open` (tanpa jeda langsung 429 lagi). Tanpa
instal/clone/script/WASM. Commit `main` masih
`8c3e74176c9c974782133c90a1ba874908e4dd9c`.

### Kejadian 429 & batas ekstraksi (jujur)

- Awal sesi: kelanjutan `creation.py` dan percobaan `rate_functions.py`
  kena **429**; keduanya **tidak diulang** sesudahnya (aturan anti-retry
  browser), ditutup lewat cuplikan `browser.search` saja.
- Sesudah jeda 75 detik + jeda antar-open, tidak ada 429 lagi.
- Batas baru yang ketahuan: ekstraksi halaman GitHub **terpotong di
  ±1.000 baris sumber pertama** untuk file besar. Jadi `bezier.py`,
  `scene/scene.py`, `mobject/mobject.py` terbaca ±1.000 baris pertama
  dari GitHub, ekornya hanya cuplikan search/docs — **bukan penuh**.
- Listing `animation/` masih terpotong (cache lama, cuma
  `transform_matching_parts.py`) dan listing `renderer/opengl/` juga
  terpotong (cuma `vectorized_mobject_rendering.py` tampil, padahal
  `manager.py` mengimpor `renderer/opengl/camera.py` + `renderer.py`).

### File prioritas: status kini

| Path | Hasil sesi ini | Status |
|---|---|---|
| `animation/composition.py` | 421/421 baris | **PENUH** |
| `animation/transform.py` | 958/958 baris | **PENUH** |
| `manager.py` | 985/985 baris | **PENUH** |
| `timeline.py` | 147/147 baris | **PENUH** |
| `renderer/cairo/camera.py` | 838/838 baris | **PENUH** |
| `animation/creation.py` | ±separuh pertama (sampai awal `Unwrite`, dari 848 baris) + cuplikan ekor | SEBAGIAN |
| `utils/bezier.py` | ±1.000 baris pertama (sampai tengah `bezier_remap`) + cuplikan ekor | SEBAGIAN |
| `scene/scene.py` | ±1.000 baris pertama (sampai awal `get_moving_mobjects`) + cuplikan ekor | SEBAGIAN |
| `mobject/mobject.py` | ±1.000 baris pertama (sampai awal `get_array_attrs`) + cuplikan metode | SEBAGIAN |
| `utils/rate_functions.py` | 429, tidak diulang; rumus dari cuplikan search | CUPLIKAN |

**Cakupan jujur kini: 6 file terbaca PENUH baris-per-baris dari GitHub**
(`animation/animation.py` sesi lalu + 5 di atas), dari ±130 file yang kini
terpetakan namanya (denominator naik karena `_config/`, `_run/`, `cli/`,
`mobject/opengl/`, `utils/color/` kini terlisting). Dari antrean prioritas
10 file: 5 penuh, 4 sebagian ±1.000 baris/cuplikan, 1 cuplikan
(`rate_functions.py`).

### Temuan baru per file

**composition.py (penuh).** Koreksi catatan lalu: `Succession` bukan
sekadar preset `lag_ratio=1` — ia override `begin/interpolate` dan hanya
menjalankan **satu anak aktif**; anak berikutnya baru `begin()` saat
gilirannya (lazy), beda dari `AnimationGroup` yang `begin()` semua anak di
depan lalu menginterpolasi yang sedang jalan saja. `AnimationGroup`
menangani waktu mundur (`time_goes_back`, sub-alpha diklem ke 0/1),
`run_time=0` anak tidak membagi nol, `remover` grup diteruskan ke anak
saat cleanup, mobject introducer dikeluarkan dari grup. `run_time` grup
eksplisit = penskalaan ulang seluruh jadwal anak lewat `max_end_time`.
`LaggedStartMap` membuang `lag_ratio` dari kwargs anak dan default
`run_time=2`. Pelajaran: jadwal anak adalah data (start/end), dan
sekuensial yang benar butuh lifecycle lazy, bukan cuma offset waktu —
penting untuk shot yang aktornya baru lahir di tengah.

**transform.py (penuh).** Target morph dihitung **lazy saat `begin()`**
lewat hook `create_target()` (ApplyMethod menyalin mobject lalu
menjalankan method di salinan), jadi keadaan awal selalu segar saat play,
bukan saat animasi dibuat. `align_data` memutasi kedua sisi; target asli
diselamatkan lewat `target_copy`. `_MethodAnimation.finish()` menjalankan
ulang method ke mobject asli — efek non-interpolasi tetap diterapkan di
akhir. `TransformFromCopy` = tukar peran + interpolasi `1-alpha`.
`FadeTransform` memakai pasangan "ghost": grup (sumber, salinan target),
keadaan awal/akhir adalah ghost opacity-0 yang geometrinya diganti lawan,
cleanup me-restore sumber dan menambahkan target asli ke scene.
`CyclicReplace` default `path_arc=90°`; `TransformAnimations` me-rewire
starting/target dua animasi. `ApplyComplexFunction._init_path_func`
tampak sisa lama (path_arc dari `log(f(1)).imag`).

**creation.py (sebagian).** `ShowPartial` sekarang duck-typing
`pointwise_become_partial` (bukan isinstance VMobject saja).
`Create` default `lag_ratio=1` (submobject digambar berurutan penuh) +
`introducer=True`; `Uncreate` = reverse rate + remover.
`DrawBorderThenFill` dua fase lewat `integer_interpolate(0,2,alpha)`:
fase 0 gambar outline (`pointwise_become_partial` + `match_style`), fase 1
interpolasi outline→asli (fill masuk); outline dibangun ulang di
`begin()`. `Write` default-nya dari jumlah glyph: `run_time` 1 dtk
(<15 glyph) / 2 dtk, `lag_ratio=min(4/length, 0.2)`, rate linear;
`reverse` membalik urutan submobject di begin dan mengembalikan di finish.
Ekor (cuplikan): `ShowIncreasingSubsets`/`ShowSubmobjectsOneByOne`
mengatur subset submobject yang tampil per index;
`AddTextLetterByLetter` di atasnya dengan `time_per_char`;
`TypeWithCursor`/`UntypeWithCursor`, `AddTextWordByWord`, `SpiralIn`
belum terbaca baris-per-baris.

**bezier.py (sebagian).** `bezier()` dispesialisasi per derajat 0–3,
derajat n lewat de Casteljau ter-vektorisasi, bisa evaluasi banyak kurva
sekaligus. `partial_bezier_points`/`split_bezier`/`subdivide_bezier`
untuk derajat ≤3 adalah **matriks eksplisit** (portion/split/subdivision
matrix) yang di-memoize (`SUBDIVISION_MATRICES`), bukan rekursi — pola
"operasi kurva = matriks atas titik kontrol" yang murah di JS.
`bezier_remap` membagi kurva agar jumlahnya sama untuk morph
(`repeat_indices`/`split_factors`). Ekor (cuplikan): `interpolate`,
`integer_interpolate` (index + residu), `inverse_interpolate`,
`match_interpolate` (remap rentang), `get_smooth_cubic_bezier_handle_points`
(solve sistem banded untuk handle mulus, varian kurva tertutup),
`is_closed`, `proportions_along_bezier_curve_for_point`,
`point_lies_on_bezier`. Catatan: `__all__` kini tidak lagi memuat
`get_smooth_handle_points`/`diag_to_matrix`/aproksimasi kuadratik versi
lama.

**scene/scene.py (sebagian).** Konstruktor kini membekukan
`session_spec` + `output_plan` + `file_writer_settings` dari config saat
scene dibuat (frame_rate berubah sesudahnya = error di Manager).
`render/get_image/next_section` semua delegasi ke `Manager` yang dibuat
lazy. `add()` Cairo: foreground selalu di-append ulang di belakang
(urutan gambar terjaga), dan mobject yang sedang bergerak ikut
direstruktur. `remove` submobject membubarkan grupnya
(`restructure_mobjects`: sisa anggota naik ke daftar scene).
`replace()` BFS mencari di daftar lalu submobject, menjaga posisi/urutan
gambar, error kalau tidak ketemu. `should_update_mobjects` menentukan
Wait statis dari always_update/updater scene/stop_condition/updater
time-based mobject — keputusan frozen-frame di-cache di animasi Wait.
Peringatan resmi: updater scene tidak terdeteksi sebagai "moving",
pakai updater mobject. Ekor (cuplikan): `compile_animations` (builder →
`_MethodAnimation`, kwargs play diteruskan), `compile_animation_data`,
`get_moving_and_static_mobjects`, `is_current_animation_frozen_frame`,
`play/pause/wait/wait_until`, `add_sound/add_subcaption`, interact
(dearpygui + watchdog rerun, queue `SceneInteractContinue/Rerun`).

**mobject/mobject.py (sebagian).** `__init_subclass__` memasang
`animation_overrides` per kelas + menyimpan `_original__init__` untuk
`set_default` (partialmethod; panggil tanpa kwargs = reset).
`.animate` dan `.always` adalah builder; peringatan resmi: dua animasi
untuk mobject yang sama (atau grup + anggotanya) dalam satu `play`
tidak didukung — rantai method dalam satu builder. `add/insert/add_to_back`
satu implementasi `_insert_submobjects`: dedup (kemunculan terakhir
menang), yang sudah ada **dipindah** bukan diduplikasi, validasi tipe +
anti-self. `set()` + lapisan kompatibilitas `get_*/set_*` via
`__getattr__` (deprecated). `width/height/depth` property yang setter-nya
scale-to-fit. Ekor (cuplikan metode): `become/copy`, `align_data/
align_points/align_submobjects`, `interpolate`, `arrange/arrange_in_grid`,
`next_to/move_to/align_to/to_edge/to_corner` (dengan `coor_mask`,
`aligned_edge`), `save_state/restore`, `generate_target`,
`point_from_proportion`, `add_updater/remove_updater/clear_updaters`
(updater 1-arg vs 2-arg dt), `get_family/family_members_with_points`.

**rate_functions.py (cuplikan, 429).** Rumus terkonfirmasi dari cuplikan:
`smooth` = sigmoid ternormalisasi (inflection 10), `rush_into/from` =
separuh kurva smooth diskalakan, `double_smooth` dua smooth berurutan,
`there_and_back` smooth segitiga, `there_and_back_with_pause`
(pause_ratio 1/3), `running_start` bezier derajat-6 dengan pull_factor
-0.5 (antisipasi mundur), `not_quite_there` (berhenti di 70%),
`wiggle = there_and_back × sin`, `squish_rate_func(func,a,b)` jendela
aktif, `lingering = squish(linear,0,0.8)`, `exponential_decay`
(half_life 0.1). Easing standar easings.net ada tapi tidak diekspor.

**manager.py (penuh).** Arsitektur refactor terpetakan: `Manager`
state machine sekali-pakai (`OPEN→RENDERED/EVALUATED→CLOSING→CLOSED`,
`CLOSE_FAILED` bisa retry close), delegasi ke paket `_run/`
(`loop._RunLoop`, `listeners` Encoder/Preview/Progress/FrameRequests/
MeshGuard, `cache._SegmentCache`, `selection._OutputSelection`,
`mode`, `record`, `frames`). Play yang di-skip/dari cache **tetap
melangkah semua frame** agar keadaan scene identik dengan render penuh —
kunci determinisme cache. `evaluate(frame_times, on_frame)` jam &
sampling sama persis, hanya frame diminta yang digambar, section/caption/
sound no-op tapi `add_sound` tetap memvalidasi file. Play gagal =
rollback bookkeeping output (encode job, partial files, hash, jam,
num_plays) tapi perubahan mobject **dipertahankan**. Marker
section/caption/sound sebelum run disimpan (`_early_markers`) lalu
diserahkan ke loop. Caption play ditempel dengan offset negatif relatif
akhir play. Video kosong tanpa play: error, atau fallback PNG + warning.
Cleanup mencoba semua langkah meski gagal, error asli tidak tertimpa.

**timeline.py (penuh).** `Timeline` immutable: isinya dokumen JSON
kanonik (`schema=manim.timeline`, `version=1`, `allow_nan=False`) berisi
mode/scene/backend/frame_rate/duration/ended_early/source/entries;
`to_dict` salinan yang boleh diedit. `write()` atomik: file sementara di
folder sama + fsync + chmod umask + replace. Isi entries dibuat
`_run/record.py`, bukan file ini.

**renderer/cairo/camera.py (penuh).** Semua kamera kini bergerak
(`MovingCamera` deprecated). `auto_zoom(mobjects, margin, animate)`:
fit bounding box menjaga aspect, bisa sebagai animasi `.animate` frame.
`_drawing()` context: view 3D dihitung sekali per frame, bukan per
proyeksi. Titik non-finite → titik nol (guard NaN). `MultiCamera`
mengumpulkan indikator gerak rekursif dengan visited-set anti-siklus.
`ThreeDCamera`: orientasi di ValueTracker (phi/theta/gamma/zoom/focal),
shading hanya 2 RGBA (gradien sudut awal→akhir), urutan gambar z-sort
dengan non-3D = inf (digambar terakhir), proyeksi perspektif
`focal/(focal-z)` dengan clamp 1e6 di belakang kamera, opsi proyeksi
eksponensial hibrida, fixed-orientation = translasi delta pusat
terproyeksi saja (billboard murah), fixed-in-frame = tanpa proyeksi.

### Listing yang kini penuh

- `_config/`: `__init__, cli_colors, default.cfg, logger_utils, output,
  output_plan, render_session, utils, video_encoder` — config pecah jadi
  output/session/encoder spec, bukan cuma `utils.py`.
- `renderer/`: `cairo/ opengl/ __init__ _execution protocol`;
  `renderer/cairo/`: `__init__ camera renderer rendering target`.
  `renderer/opengl/` terpotong (lihat di atas).
- `mobject/types/`: `image_mobject, point_cloud_mobject,
  vectorized_mobject` (+`__init__`) — persis indeks docs.
- `mobject/geometry/`: `arc, boolean_ops, labeled, line, polygram,
  shape_matchers, tips` (+`__init__`) — persis indeks docs.
- `opengl/`: hanya `__init__.py` (namespace ekspor).
- `cli/`: subfolder `cache cfg checkhealth init plugins render` +
  `__init__, default_group` (isi subfolder belum dilisting).
- `plugins/`: `__init__, plugins_flags`.
- `templates/`: `Axes.mtp, Default.mtp, MovingCamera.mtp, template.cfg`.
- `_run/`: `__init__, cache, frames, listeners, loop, mode, record,
  selection` — jantung refactor Manager.
- `mobject/opengl/`: `dot_cloud, opengl_compatibility, opengl_geometry,
  opengl_image_mobject, opengl_mobject, opengl_point_cloud_mobject,
  opengl_surface, opengl_three_dimensions, opengl_vectorized_mobject`.
- `utils/color/`: `core, manim_colors` + palet `AS2700, BS381,
  DVIPSNAMES, SVGNAMES, X11, XKCD`.
- `animation/`: masih terpotong dari cache; isi modul tetap dari indeks
  docs sesi lalu.

### Sisa antrean persis (sesudah sesi ini)

1. Ekor file >1.000 baris yang belum baris-per-baris: `creation.py`
   (dari `Unwrite` ke akhir), `utils/bezier.py` (dari tengah
   `bezier_remap`), `scene/scene.py` (dari `get_moving_mobjects`),
   `mobject/mobject.py` (dari `get_array_attrs`) — butuh cara selain
   ekstraksi GitHub biasa (mis. halaman `_modules` docs per fungsi)
   karena ekstraksi terpotong ±1.000 baris.
2. `utils/rate_functions.py` penuh dari GitHub (dua kali 429; coba lagi
   sesi berikutnya dengan jeda).
3. Listing terpotong: `animation/`, `renderer/opengl/`; isi subfolder
   `cli/*`.
4. Belum dibaca isinya (baru nama): `_run/*` (loop/listeners/cache/
   record/selection/mode/frames — prioritas berikutnya, ini mesin
   Manager), `_config/output*.py`, `render_session.py`,
   `video_encoder.py`, `renderer/cairo/renderer.py|rendering.py|target.py`,
   `renderer/protocol.py|_execution.py`, `mobject/opengl/*`,
   `data_structures.py`.
5. Di luar folder `manim/`: `tests/`, `example_scenes/` — belum disentuh.

---

## Ronde 2 — 2026-12-21 (selesai ±12:57 WIB)

Metode kunci terbukti: Raw GitHub
`https://raw.githubusercontent.com/ManimCommunity/manim/main/manim/<path>`
ter-render penuh (tiap baris sumber jadi 2 baris tampilan) dan
`browser.open` dengan `line_start` melewati potongan blob ±1.000 baris.
Satu-satu berjeda ±18 detik; jeda 8–12 detik berulang memicu 429 kumulatif.
Tanpa instal/clone/script/WASM. Catatan rinci per file:
`bedah-manim-ronde2-catatan.md`.

### Cakupan jujur ronde 2

**37 file baru terbaca PENUH** ronde ini, total **43 file penuh**
baris-per-baris dari ±130 file terpetakan (denominator perkiraan dari
listing; `__init__.py` kosong tidak dihitung).

- Prioritas lama: `utils/rate_functions.py`, `animation/creation.py`,
  `data_structures.py` — PENUH.
- `_run/*` semua 7 PENUH: `mode, selection, record, frames, cache,
  listeners, loop`.
- `_config/` antrean 4 PENUH: `output, output_plan, render_session,
  video_encoder`.
- Renderer antrean 5 PENUH: `renderer/protocol, renderer/_execution,
  renderer/cairo/target, renderer/cairo/rendering,
  renderer/cairo/renderer`.
- `mobject/opengl/*` 7 PENUH: `opengl_compatibility, dot_cloud,
  opengl_geometry, opengl_image_mobject, opengl_point_cloud_mobject,
  opengl_surface, opengl_three_dimensions`.
- `cli/*` 11 PENUH: `cache/commands, cfg/group,
  checkhealth/commands, checkhealth/checks, init/commands,
  plugins/commands, render/commands, render/ease_of_access_options,
  render/global_options, render/output_options, render/render_options`.
  Listing subfolder cli penuh kecuali `cli/render` (terpotong, hanya
  `ease_of_access_options.py` tampil; 5 file render terbukti dari impor
  `render/commands.py`; `render/__init__.py` kosong body 200).

SEBAGIAN (jujur, bukan penuh):

- `utils/bezier.py`: s.d. display 3.736/3.818; sisa ±41 baris sumber ekor
  (`proportions_along_bezier_curve_for_point` + `point_lies_on_bezier`)
  kena 429, request tidak diulang (aturan anti-retry).
- `scene/scene.py`: percobaan Raw 429 tidak diulang; ekor dari
  `get_moving_mobjects` tetap belum baris-per-baris.
- `mobject/mobject.py`: total 6.738 tampilan/±3.369 sumber; terbaca
  0–657 + 1.950–5.064 (+ ±1.000 sumber sesi lalu); potongan
  `line_start=5064` 429 tidak diulang; sisa sesudah itu belum terbaca.
- `mobject/opengl/opengl_mobject.py`: kepala 0–665 + ekor 5.400–5.977
  dari 6.023 tampilan (duplikat API Mobject besar, dipindai).
- `mobject/opengl/opengl_vectorized_mobject.py`: 0–655 + 2.900–3.514
  dari 3.566 tampilan.
- Listing `animation/` dan `renderer/opengl/` masih terpotong cache
  GitHub (masing-masing 1 file tampil); `animation/__init__.py` kosong.
  `renderer/opengl/` diketahui minimal `camera.py`, `renderer.py`,
  `vectorized_mobject_rendering.py`; isi file-file itu belum dibaca.

### Temuan terpenting ronde 2

1. **Koreksi klaim manager sesi lalu**: play tak teramati (cache/skip,
   tanpa updater/stop-condition/mesh/always-update) **dilompatkan ke
   frame terakhir dalam satu langkah**, bukan selalu melangkah semua
   frame (`_run/loop.py` `_unobserved`). Keadaan akhir sama, frame
   tengah dilewati. Ini kunci hemat CPU yang aman ditiru: langkah
   per-frame hanya bila ada yang mengamati.
2. **`_run/` adalah mesinnya**: mode render/evaluate sebagai strategy
   object; selection output (skip/still/section/from_animation_number);
   record timeline JSON + hash sumber + lokasi baris pemanggil;
   `frame_count = max(0, ceil(duration*fps - 1e-9))`; cache key memuat
   versi jam `sample-v3`, waktu scene, fps, fingerprint encoder,
   backend/drawing state; listener encoder/preview/mesh-guard/
   frame-requests/progress; frame lazy digambar sekali dibagi semua
   listener; `_Play.drawn` diputuskan sebelum listener jalan.
3. **Spec immutable tervalidasi di `_config/`**: `OutputSpec`,
   `OutputPlan`, `RenderSessionSpec`, `VideoEncoderSpec` frozen;
   ekstensi segmen ≠ artefak (GIF segmen mp4/mov); path absolut leksikal
   (bukan resolve symlink); slug section Unicode NFKC; fingerprint
   encoder SHA-256 JSON kanonik; PyAV; deteksi frame rate NTSC
   1000/1001; default libx264/VP9/qtrle. Pelajaran: bekukan keputusan
   output jadi data tervalidasi sebelum render, jangan baca config
   global di tengah jalan.
4. **Renderer berprotokol**: state machine + capabilities + protokol
   gambar internal; jam eksekusi = frame integer + offset (anti drift);
   target Cairo cache background/konteks/gambar + scratch target;
   rendering batch per tipe, urutan background-stroke→fill→stroke,
   homografi gambar terklip frame; `CairoRenderer` static image,
   MultiCamera sub-target + deteksi siklus kamera, final state lazy,
   close bisa retry.
5. **Duplikasi OpenGL mahal**: `mobject/opengl/*` menduplikasi API
   Mobject/VMobject/geometri versi kuadratik Bézier; metaclass
   `ConvertToOpenGL` menukar base class berdasarkan nama saat kelas
   didefinisikan (sensitif urutan impor). Ada bug nyata yang diakui/
   terlihat: `set_color_by_xyz_func` memanggil `get_colormap_list`
   yang tidak ada, `OpenGLElbow.__init__` memanggil
   `super().__init__(self, ...)`, cache `color_by_val` tak pernah
   diinvalidasi. Pelajaran: satu API aktor, backend di bawahnya —
   jangan duplikasi permukaan.
6. **Detail yang gampang salah**: `get_center` = pusat bbox, bukan
   centroid; updater `dt` dideteksi dari nama parameter;
   `ShowIncreasingSubsets` menghancurkan opacity asli (set 0/1);
   `SpiralIn` memutasi objek di `__init__`; `AddTextWordByWord`
   ditandai TODO broken; `exponential_decay` tidak ternormalisasi
   penuh di t=1; `squish_rate_func` a==b mengembalikan a.
7. **CLI**: opsi render pecah per grup (global/output/render/ease),
   semua default `None` agar tak menimpa config; validator encoder
   `KEY=VALUE` ketat anti-duplikat; `--timeline-output` menolak
   jupyter/timpa input/multi-scene; loop rerun per scene dalam
   `tempconfig({})`; `cfg export` tampak bug (`.absolute` tanpa `()`,
   tidak pernah menyalin file); healthcheck registry decorator dengan
   `skip_on_failed` berantai.

### Sisa antrean persis sesudah ronde 2

1. Ekor `utils/bezier.py` ±41 baris sumber; ekor `scene/scene.py` dari
   `get_moving_mobjects`; ekor `mobject/mobject.py` sesudah display
   5.064; tengah `opengl_mobject.py` dan
   `opengl_vectorized_mobject.py`.
2. Listing lengkap `animation/` dan `renderer/opengl/`; isi
   `renderer/opengl/*` (camera/renderer/vectorized_mobject_rendering
   dan file lain bila ada).
3. File terpetakan lain di luar antrean ronde ini (mayoritas
   `mobject/geometry|graphing|svg|text|three_d|types`, `scene/*` selain
   scene.py, `utils/*` selain bezier/rate_functions, `_config/utils.py`
   dkk.) masih CUPLIKAN/NAMA dari sesi lalu.
4. Di luar folder `manim/`: `tests/`, `example_scenes/` belum disentuh.

---

## Ronde 3 — 2026-12-21

Metode sama: Raw GitHub + `line_start`, satu-satu berjeda ±18 detik,
hanya `browser.open`/`browser.search`, tanpa instal/clone/script/WASM.
Catatan rinci per file: `bedah-manim-ronde3-catatan.md`.

### Cakupan jujur ronde 3

**48 file baru terbaca PENUH** ronde ini, total **91 file penuh**
baris-per-baris (90 modul + `renderer/opengl/__init__.py` yang berisi
logika lazy-import) dari **±135 file Python terpetakan**. Denominator
naik dari ±130 ronde 2 karena `renderer/opengl/` terbukti berisi 8 file
Python (bukan minimal 3 yang diketahui ronde 2); denominator tetap
perkiraan dari listing/indeks docs, bukan listing rekursif tuntas.
Tidak dihitung: `__init__.py` kosong, palet warna `utils/color/*`,
GLSL `renderer/opengl/shaders/`, template `.mtp/.cfg`.

- Ekor/tengah antrean ronde 2 tuntas 4/5: `utils/bezier.py`,
  `mobject/mobject.py`, `mobject/opengl/opengl_mobject.py`,
  `mobject/opengl/opengl_vectorized_mobject.py` — PENUH.
  `scene/scene.py` tetap SEBAGIAN: Raw `line_start=1600` kena 429,
  request tidak diulang (aturan anti-retry); ekor dari
  `get_moving_mobjects` belum baris-per-baris.
- `renderer/opengl/*` 8/8 Python PENUH: `__init__` (lazy),
  `camera, renderer, shader, shader_wrapper,
  vectorized_mobject_rendering, window, window_settings`.
  Listing folder tetap terpotong cache (1 file tampil); isi dibuktikan
  dari impor `renderer.py` + hasil search rilis. GLSL `shaders/`
  belum dibaca.
- `animation/` tuntas **16/16 modul PENUH** (12 baru: `fading, growing,
  numbers, rotation, specialized, speedmodifier, changing, movement,
  indication, transform_matching_parts, updaters/update,
  updaters/mobject_update_utils`), walau listing folder tetap
  terpotong cache.
- `mobject/types/` 3/3, `mobject/geometry/` 7/7,
  `mobject/graphing/` 5/5 — PENUH semua.
- `utils/` prioritas 9 PENUH: `paths, space_ops, simple_functions,
  iterables, family, family_ops, color/core, hashing, caching`
  (di luar `bezier` di atas).

### Temuan terpenting ronde 3

1. **Snapshot saat `__init__` adalah pola berulang yang rawan basi**:
   GrowFromCenter/Edge/Arrow, ChangeDecimalToValue, Rotate
   about_point, MaintainPositionRelativeTo, SurroundingRectangle,
   LabeledLine/Arrow, Angle — titik/keadaan awal ditangkap saat
   konstruksi, bukan `begin()`. Pindah objek sebelum `play` =
   animasi memakai posisi lama. Di pipeline kita: tangkap keadaan
   awal di `begin()`.
2. **Duplikasi OpenGL terbukti divergen dan berbBug nyata**, bukan
   sekadar mahal: `arrange_in_grid` OpenGL error bila semua argumen
   grid `None` (cabang sqrt tak terjangkau), `set_color` rekursi
   kehilangan opacity, `fade` absolut menimpa fade relatif,
   `become` memutasi sumber, `change_anchor_mode("approx_smooth")`
   memanggil fungsi yang tidak terdefinisi, `append_vectorized_mobject`
   memakai `len(self.points - 1)`, `match_style` mengambil opacity
   dari self. Pelajaran ronde 2 makin keras: satu API aktor, backend
   di bawahnya.
3. **Renderer OpenGL menggambar ulang semuanya tiap frame**: VBO/VAO
   dibuat dan dilepas per frame, grup per model matrix hierarkis,
   triangulasi earclip + texture-mode konkav/konveks/inner
   (gaya Loop-Blinn), busy-wait wall-clock untuk frame beku/present,
   `cached_property` view matrix kamera tanpa invalidasi. Kontras
   dengan Cairo yang punya deteksi statis/bergerak — jalur OpenGL
   Manim bukan contoh efisiensi.
4. **VMobject = kurva kubik 4 titik + style array**: fill/stroke/
   background rgbas per titik (gradient/sheen), subpath dibelah saat
   anchor tak berimpit, `align_points` menyamakan subpath via
   `bezier_remap` + null path, `point_from_proportion` berbasis
   panjang busur aproksimasi (residu di dalam kurva linear),
   `apply_function` menarik handle ke anchor sebelum fungsi nonlinear.
   Ini inti morph/draw-on yang layak ditiru konsepnya di JS.
5. **Cache key play sangat ketat**: SHA256 length-prefixed atas
   backend + fingerprint encoder + kamera + animasi (source fungsi +
   closure) + mobject (`__dict__` minus `cached_property`) +
   renderer state; ndarray di-hash SHA256 dtype kanonis. Segment
   cache di-prune LRU atime. Kunci cache yang benar harus memuat
   semua yang memengaruhi piksel — dan itu mahal dihitung.
6. **Bug kecil tersebar di file matang**: `VDict.__delitem__` hanya
   menghapus dict (submobject tetap tampil), `ManimColor` dari nama
   memutasi alpha warna global, operator `__rsub__` terbalik, HSV
   `__alpha` tak diset, `extract_mobject_family_members` duplikat
   beda perilaku di `family.py` vs `family_ops.py`, `remove_nones`
   membuang semua falsy, `LogBase.inverse` kondisi array salah,
   `BarChart.change_bar_values` menghabiskan generator. Baca kode
   orang = verifikasi, bukan percaya nama fungsi.

### Sisa antrean persis sesudah ronde 3

1. `scene/scene.py` ekor dari `get_moving_mobjects` (429 ronde ini,
   jangan ulang request yang sama; coba sesi lain/jeda lebih lama).
2. Listing `animation/` dan `renderer/opengl/` (terpotong cache);
   GLSL `renderer/opengl/shaders/`.
3. Belum PENUH (±44 file terpetakan): `scene/*` 8 selain `scene.py`;
   `mobject/svg/*` 2, `text/*` 5, `three_d/*` 3, dan
   `frame/graph/logo/matrix/table/utils/value_tracker/vector_field`;
   `utils/*` sisa (`commands, config_ops, debug, deprecation,
   exceptions, file_ops, images, importing, ipython_magic,
   module_ops, opengl, parameter_parsing, polylabel, qhull, sounds,
   tex, tex_file_writing, tex_templates, typst_file_writing, unit`,
   `color/manim_colors` + palet, `docbuild/`, `testing/`);
   `_config/utils, logger_utils, cli_colors`; akar `constants,
   typing, __init__, __main__`; sisa `cli/` dan `plugins/`.
4. Di luar folder `manim/`: `tests/`, `example_scenes/` — belum
   disentuh.

## Ronde penutup (ronde 4) — 2026-12-21

Metode sama: Raw GitHub + `line_start`, listing `api.github.com`
contents dan git-trees rekursif (`truncated=false`), jeda antar-open,
tanpa instal/clone/script/WASM. Tidak ada 429 ronde ini. Catatan rinci:
`bedah-manim-ronde4-catatan.md`.

### Yang ditutup ronde ini (84 file Python baru PENUH)

- `scene/` tuntas 9/9 termasuk ekor `scene.py`: moving = suffix urutan
  gambar, kwargs `play` di-`setattr` ke animasi (jangan reuse objek),
  Wait statis 1 frame diulang, ducking audio urutan-add penting,
  encoder thread bounded-queue backpressure + segmen sunyi packet-copy
  + chapters dari section, `SpecialThreeDScene` akses renderer sebelum
  `super().__init__`, VectorScene `self.plane` tak pernah diset.
- Mobject akar 8 + `svg/` 2 + `text/` 5 + `three_d/` 3 PENUH.
- `utils/` sisa 20 + `color/manim_colors` + `color/__init__` +
  `color/DVIPSNAMES` (wakil palet) + `docbuild/` 5 + `testing/` 5 py
  dan 2 cfg PENUH.
- `_config/utils, logger_utils, cli_colors, __init__, default.cfg`;
  akar `constants, typing, __init__, __main__, _version`;
  `cli/__init__, default_group, cache/__init__`; `plugins/` 2;
  `opengl/__init__`, `_run/__init__`, `animation/updaters/__init__`,
  `renderer/cairo/__init__`, enam `__init__` mobject; `templates/` 4.
- GLSL `renderer/opengl/shaders/**` 41/41 file PENUH (40 shader +
  `include/NOTE.md`), listing pohon rekursif terverifikasi.
- Listing `animation/` (18 py, 1 kosong) dan `renderer/opengl/`
  (8 py) kini terverifikasi pohon rekursif, bukan cuplikan cache.
- `tests/` dan `example_scenes/` garis besar struktur (di bawah),
  `tests/conftest.py` PENUH; isi test/contoh lain tidak baris-per-baris.

### Tabel cakupan akhir (denominator terverifikasi pohon rekursif)

Paket `manim/` = **191 file Python**: **175 PENUH** baris-per-baris +
5 palet warna tabel data tidak dibaca baris-per-baris
(`utils/color/AS2700, BS381, SVGNAMES, X11, XKCD`) + 11 `__init__.py`
kosong (0 byte). Denominator lama ±135 superseded: docbuild/testing/
palet/akar/init dulu di luar hitungan. Non-Python paket: GLSL 40 +
NOTE.md, cfg 3, mtp 3 — semua PENUH. `py.typed` kosong.

| Area | Py | PENUH | Sisa |
|---|---|---|---|
| akar (`__init__/__main__/_version/constants/data_structures/manager/timeline/typing`) | 8 | 8 | — |
| `_config/` | 8 | 8 | — (default.cfg PENUH) |
| `_run/` | 8 | 8 | — |
| `animation/` | 18 | 17 | 1 kosong |
| `cli/` | 19 | 14 | 5 kosong |
| `mobject/` | 51 | 49 | 2 kosong |
| `opengl/` + `plugins/` | 3 | 3 | — |
| `renderer/` | 16 | 15 | 1 kosong; GLSL 41/41 |
| `scene/` | 10 | 9 | 1 kosong |
| `utils/` | 50 | 44 | 5 palet data + 1 kosong |

### Temuan terpenting ronde 4

1. **Kunci cache aset berulang kali tak lengkap**: hash SVG tanpa
   isi/mtime file, Text tanpa t2g/ukuran piksel/versi font, TeX tanpa
   compiler/format/versi paket, Typst tanpa font_paths/versi, docs
   directive tanpa perubahan source dalam versi sama, DecimalNumber
   per string saja. Kontras cache segmen play ronde 3 yang sangat
   ketat. Pelajaran: kunci = hash isi + semua parameter yang mengubah
   piksel + versi alat; metadata turunan (baseline/stroke Typst) harus
   ikut tersimpan di cache, bukan hanya hasil akhir.
2. **Nondeterminisme diam-diam**: layout Graph networkx spring tanpa
   seed, StreamLines `shuffle`/random tanpa seed, muka ConvexHull3D
   dibangun dari `set` titik (urutan polygon acak, bisa bow-tie),
   urutan set kata t2x Text. Pipeline deterministik kita: seed eksplisit
   di semua acak, urutan selalu dari list terurut.
3. **Mutasi tersembunyi**: Brace memutar mobject target lalu
   mengembalikan, `compile_animations` setattr kwargs ke animasi,
   `edge_config.pop` menghabiskan dict pemanggil, renderer config
   me-rebase `__bases__` semua kelas global, `get_plugins` me-load
   semua entry point hanya untuk cek missing, konstanta arah array
   mutable bersama. Satu API aktor kita harus bebas mutasi global.
4. **Objek per sel mahal**: Surface 32×32 = 1024 VMobject dan updater
   Polyhedron membangun ulang semua muka tiap frame; mesh satu
   BufferGeometry + normal per vertex jauh lebih murah di CPU.
5. **Pola bagus yang layak ditiru konsepnya**: encoder bounded queue
   backpressure + pool inflight + repeat-count di encoder + PTS integer
   Fraction; segmen sunyi packet-copy; probe-diff Typst untuk memetakan
   subekspresi; tulis cache atomik `replace`; golden-frame test npz
   toleransi piksel + diff visual (`utils/testing`); SDF bezier kuadratik
   eksak di GLSL (cubic solve) untuk stroke/fill AA, Loop-Blinn
   implisit untuk fill vektor.
6. **Bug GLSL nyata**: alpha texture diganti bukan dikali (image +
   textured_surface), `smoothstep` edge terbalik tak terdefinisi spec,
   sqrt negatif di rim true_dot, normalize vektor nol di normal/bezier,
   koefisien jarak bezier memakai global `uv_b2` bukan parameter,
   duplikasi `finalize_color`/`add_light` divergen titik sisip,
   `linear_adj` sudut bertanda selalu benar untuk negatif.
7. **Dugaan bug config**: `default.cfg` tidak memuat `seed`, padahal
   `digest_parser` membaca `getint("seed")` tanpa fallback.

### tests/ dan example_scenes/ (garis besar)

- `tests/`: `conftest.py` (flag `--skip_slow/--show_diff/--set_test`,
  fixture media dir sementara, config paksa Cairo, revert OpenGL
  manual), akar `assert_utils, test_camera, test_config,
  test_ipython_magic, test_linear_transformation_scene,
  test_release_script, standard_config.cfg,
  template_generate_graphical_units_data.py`; subfolder `control_data,
  helpers, interface, miscellaneous, module, opengl, test_cli,
  test_graphical_units, test_logging, test_plugins`.
  `test_graphical_units/control_data/<modul>/*.npz` = golden frame per
  test untuk pola `frames_comparison`.
- `example_scenes/`: `basic.py, opengl.py, customtex.py,
  custom_template.tex, advanced_tex_fonts.py,
  manim_jupyter_example.ipynb, manim.cfg, assets/`.

### Sisa antrean persis (jujur)

1. Lima palet warna data (`AS2700, BS381, SVGNAMES, X11, XKCD`) —
   tabel `ManimColor`, sengaja tidak dibaca baris-per-baris.
2. Isi file `tests/` selain `conftest.py` dan isi `example_scenes/`
   — hanya garis besar struktur, sesuai tugas.
3. Di luar paket `manim/`: `docs/`, packaging/CI repo — tidak disentuh.
