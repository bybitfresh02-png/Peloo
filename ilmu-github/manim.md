# Ilmu GitHub: ManimCommunity/manim (ManimCE)

Dibaca 2026-12-21 langsung dari halaman GitHub + docs resmi Manim Community.
Tanpa clone, tanpa instal, tanpa menjalankan script repo, tanpa WASM.

## Identitas repo

- Repo: `ManimCommunity/manim` — "A community-maintained Python framework for
  creating mathematical animations", mesin animasi video penjelasan matematika
  ala 3Blue1Brown. Fork komunitas dari `3b1b/manim` (Grant Sanderson); README
  menegaskan jangan campur instruksi instalasi kedua versi.
- Bintang: **44.600**, fork 3.689, watcher 72, commit 6.405, rilis/tag 37.
- Branch default: `main`, commit saat dibaca
  `8c3e74176c9c974782133c90a1ba874908e4dd9c`.
- Bahasa: **Python** (>=3.11, classifier 3.11–3.14), versi di `pyproject.toml`
  **0.22.1**, status Beta.
- Lisensi: **MIT, dobel** — copyright 3blue1brown LLC (`LICENSE`) dan Manim
  Community Developers (`LICENSE.community`); `pyproject.toml`:
  `license = "MIT"`, `license-files = ["LICENSE", "LICENSE.community"]`.
- Peringatan README: repo sedang **refactor besar**; kontribusi fitur baru
  sementara tidak diterima. Ini kelihatan di struktur (lihat bawah) — API
  bergerak, jangan anggap `main` stabil.

## Cakupan baca (jujur)

Terbaca penuh lewat `browser.open`:

- Halaman repo + **README penuh** (instalasi, contoh `SquareToCircle`,
  flag CLI `-p -ql -s -n -f`, Docker, lisensi).
- **`pyproject.toml` penuh** (224 baris): dependensi, script `manim`/`manimce`
  = `manim.__main__:main`, build `uv_build`, ruff/pytest.
- Listing folder: root, `manim/`, `manim/mobject/`, `manim/scene/`,
  `manim/renderer/`, `manim/utils/`.

Terpotong/terblokir:

- Listing `manim/animation/` hanya mengembalikan satu file
  (`transform_matching_parts.py`) lalu `browser.open` kena **429 rate-limit**
  berulang; file inti satu-satu (`scene.py`, `rate_functions.py`,
  `animation.py`, `transform.py`, `moving_camera_scene.py`, `mobject.py`)
  tidak berhasil dibuka langsung dari GitHub dalam sesi ini dan tidak diulang
  paksa sesuai aturan 429.
- Kekurangannya ditutup lewat `browser.search` ke **docs resmi
  docs.manim.community** (v0.22.1/stable untuk Scene, Mobject, kamera, config;
  versi lebih lama untuk Animation/rate_functions/creation) plus cuplikan
  sumber yang muncul di hasil pencarian. Jadi API inti di bawah terverifikasi
  dari docs resmi, bukan dari membaca tiap baris file inti di `main`.
- Belum dibaca: isi `tests/`, `example_scenes/`, `docs/` selain cuplikan,
  `timeline.py`/`manager.py` (file baru hasil refactor, baru terlihat namanya).

## Struktur

Root: `.github/ benchmarks/ docker/ docs/ example_scenes/ logo/ manim/
scripts/ tests/` + `README.md pyproject.toml uv.lock LICENSE
LICENSE.community CITATION.cff CONTRIBUTING.md` dll.

`manim/` (paket utama):

```
_config/  _run/  animation/  cli/  mobject/  opengl/  plugins/
renderer/  scene/  templates/  utils/
__init__.py __main__.py _version.py constants.py data_structures.py
manager.py timeline.py typing.py
```

Catatan refactor: tidak ada folder `camera/` di listing `manim/` saat ini,
padahal tanda tangan `Scene` di docs v0.22.1 masih menyebut
`manim.camera.camera.Camera`. Ada file baru `timeline.py` dan `manager.py`
(render lifecycle `Scene.render()` kini didelegasikan ke `Manager` yang
memanggil `setup → construct → tear_down`). `renderer/` berisi `cairo/`,
`opengl/`, `protocol.py`, `_execution.py` — renderer dibuat berprotokol,
bukan satu kelas monolit.

`manim/scene/`: `scene.py moving_camera_scene.py three_d_scene.py
vector_space_scene.py zoomed_scene.py section.py scene_file_writer.py
audio_mixer.py video_segment_encoder.py`.

`manim/mobject/`: `mobject.py frame.py value_tracker.py graph.py matrix.py
table.py vector_field.py logo.py utils.py` + subfolder `geometry/ graphing/
opengl/ svg/ text/ three_d/ types/`.

`manim/utils/`: antara lain `rate_functions.py bezier.py space_ops.py
simple_functions.py caching.py hashing.py family.py family_ops.py color/
tex.py sounds.py unit.py`.

Dependensi runtime (dari pyproject, alasan untuk TIDAK instal sembarangan):
`av` (PyAV/ffmpeg), `numpy`, `scipy`, `pycairo`, `manimpango`, `moderngl`,
`moderngl-window`, `skia-pathops`, `mapbox-earcut`, `svgelements`,
`isosurfaces`, `networkx`, `pillow`, `pygments`, `click/cloup`, `rich`,
`tqdm`, `watchdog`, `screeninfo`, `srt`, `beautifulsoup4`, `decorator`.
Plus sistem: ffmpeg, Cairo/Pango, LaTeX untuk Tex. Berat dan banyak biner —
untuk pipeline kita cukup curi konsepnya, tulis ulang di JS.

## Model mental inti (yang paling bisa dicuri)

Tiga blok: **Scene** (orkestrasi waktu) × **Mobject** (objek visual) ×
**Animation** (perubahan berdurasi). Semua kode animasi tinggal di
`construct()`; urutan `self.play(...)` adalah timeline-nya. Ini persis
cocok dengan render deterministik frame-by-frame kita: satu `play` = satu
segmen waktu, durasinya = animasi terpanjang di dalamnya, frame ke-k dihitung
dari alpha, bukan dari jam dinding.

### Scene.play / add / wait / section

- `self.add(m)` tampil instan (urutan add = urutan belakang→depan/z),
  `self.remove(m)`, `add_foreground_mobject`, `bring_to_back/front`, `clear`.
- `self.play(anim1, anim2, run_time=..., rate_func=...)` — beberapa animasi
  dalam satu play jalan **paralel**; play berikutnya **sekuensial**.
  Kwargs di play menimpa kwargs animasi.
- `self.wait(t)` / `pause()` — frame beku; mesin tahu ini frozen frame
  (`is_current_animation_frozen_frame`) sehingga bisa tidak me-render ulang.
- `self.next_section(name)` — memotong scene jadi section; dengan
  `save_sections` tiap section disimpan sebagai video sendiri. Ini pola
  "shot list" bawaan: satu film = daftar section yang bisa di-render/cache
  terpisah.
- `compile_animation_data` / `get_moving_and_static_mobjects` — sebelum
  render satu play, mesin memisahkan mobject bergerak vs statis. Yang statis
  cukup di-render sekali lalu ditempel. **Ini optimasi CPU paling relevan
  buat kita**: latar desa chibi yang diam jangan di-render tiap frame.
- `add_sound(file, time_offset, gain)` — suara ditempel ke timeline pada
  offset waktu scene saat ini; ada `audio_mixer.py`. Pola: cue audio
  dijadwalkan dari posisi timeline, bukan ditebak belakangan.
- `random_seed` di Scene + `config.seed` — determinisme eksplisit.
- CLI: `-ql/-qm/-qh/-qk` preset kualitas, `-s` hanya frame terakhir,
  `-n <n>` lompat ke animasi ke-n (skip render awal saat iterasi),
  `--format=gif`, `--dry_run`. Pola iterasi cepat: render satu frame/segmen
  dulu, bukan seluruh film.

### Animation (kelas dasar)

Parameter universal: `mobject`, `run_time` (detik), `rate_func`,
`lag_ratio`. Siklus hidup: `begin()` → `interpolate(alpha)` tiap frame →
`finish()` → `clean_up_from_scene(scene)`. `alpha` 0..1 = rasio waktu;
`interpolate_mobject(alpha)`/`interpolate_submobject` yang di-override
subkelas.

Jebakan yang didokumentasikan: rate_func diterapkan di dalam
`interpolate_mobject` bawaan saat memanggil `interpolate_submobject`;
subkelas yang meng-override `interpolate_mobject` harus menerapkan
`self.rate_func(alpha)` sendiri — kalau lupa, easing hilang diam-diam.
Di JS kita: satu titik penerapan easing di scheduler, jangan tersebar.

`lag_ratio`: jeda mulai antar-submobject relatif terhadap durasi; tidak
mengubah total run_time, durasi tiap sub-animasi yang dipadatkan.
`lag_ratio=0` semua bareng, `=1` satu-satu penuh. Ini mesin stagger
kata-per-kata/huruf-per-huruf.

Komposisi waktu:

- `AnimationGroup(*anims, lag_ratio=...)` — paralel sebagai satu animasi
  (bisa bersarang).
- `Succession(*anims)` — berurutan dalam satu play.
- `LaggedStart(*anims, lag_ratio=0.5 default)` — mulai bergeser.
- `LaggedStartMap(AnimClass, group)` — satu animasi diterapkan ke tiap
  anggota grup dengan lag.

### Rate functions (`manim/utils/rate_functions.py`)

Fungsi murni `t∈[0,1] → progres`. Yang non-standar diekspor langsung;
yang standar (keluarga easings.net: `ease_in/out/in_out` ×
sine/quad/cubic/quart/quint/expo/circ/back/bounce/elastic) diakses via
`rate_functions.ease_in_sine` dll.

Non-standar khas Manim (ini yang tidak ada di easing generik):

- `linear(t)=t`
- `smooth(t, inflection=10)` — sigmoid ternormalisasi, di-clip 0..1;
  default hampir semua animasi. Lembut di kedua ujung.
- `rush_into(t)=2*smooth(t/2)` — berangkat pelan, sampai dengan kecepatan
  penuh (masuk frame tanpa melambat: cocok jump-scare/kamera menerjang).
- `rush_from(t)=2*smooth(t/2+0.5)-1` — berangkat ngebut, mendarat lembut.
- `slow_into(t)` — akar lingkaran, melambat keras di akhir.
- `double_smooth(t)` — smooth dua tahap.
- `there_and_back(t)` — naik ke 1 di tengah lalu kembali ke 0
  (`smooth(2t)` / `smooth(2(1-t))`). Basis denyut/indicate.
- `there_and_back_with_pause(t, pause_ratio=1/3)` — pergi, diam di puncak,
  pulang. Persis pola "hantu muncul–diam–hilang" dan label pop.
- `running_start(t, pull_factor=-0.5)` — mundur dulu baru melesat
  (anticipation).
- `not_quite_there(func=smooth, proportion=0.7)` — hanya sampai 70% tujuan.
- `wiggle(t, wiggles=2)=there_and_back(t)*sin(2πt)` — goyang yang lahir dan
  mati di nol.
- `squish_rate_func(func, a=0.4, b=0.6)` — **kompres** fungsi apa pun ke
  jendela waktu [a,b]: sebelum a diam di awal, sesudah b diam di akhir.
  Ini alat timeline paling fleksibel: satu play panjang, tiap elemen aktif
  hanya di jendelanya.
- `lingering(t)=squish(linear,0,0.8)` — selesai di 80%, sisa waktu diam.
- `exponential_decay(t, half_life=0.1)=1-exp(-t/half_life)` — mendekat
  cepat lalu merayap (kamera settle, gema visual).

Implementasi JS sendiri trivial (sigmoid, sin, exp) — tidak perlu menyalin
kode Python-nya; rumusnya matematika umum.

### Transform dan keluarga morph

- `Transform(a, b, path_arc=0)`: a berubah jadi seperti b; **a yang tetap
  di scene**, b tidak pernah tampil. Referensi sesudahnya harus ke a.
- `ReplacementTransform(a, b)`: sama, tapi b yang menggantikan a di scene —
  biasanya ini yang diinginkan; bare Transform sumber bug referensi basi.
- `TransformFromCopy(a, b)`: salinan a berubah jadi b, a tetap.
- `path_arc`/`path_func`: tiap titik berjalan lurus (arc=0) atau melengkung
  sepanjang busur; di bawahnya data a dan b **diselaraskan** dulu
  (`align_data_and_family`: jumlah submobject/titik disamakan) lalu
  diinterpolasi per submobject.
- `TransformMatchingTex/Shapes`: bagian yang cocok (string TeX sama / bentuk
  glyph sama) terbang ke posisi barunya, sisanya fade. Untuk motion
  typography: kata yang sama antar-kalimat jangan fade-out/in, tapi
  **terbang** ke tempat baru — keterbacaan naik besar.
- Lainnya: `MoveToTarget` (dengan `generate_target()` lalu ubah
  `mob.target`), `Restore` (kembali ke `save_state()`), `Swap`,
  `CyclicReplace`, `FadeTransform`, `ScaleInPlace`, `ShrinkToCenter`,
  `ApplyMethod` (cikal bakal `.animate`), `ApplyPointwiseFunction`,
  `ApplyMatrix`.

Pola target/state yang bisa dicuri mentah-mentah:

- `mob.save_state()` → animasi apa pun → `self.play(Restore(mob))`.
- `mob.generate_target(); mob.target.shift(...); play(MoveToTarget(mob))`
  — nyatakan keadaan akhir, mesin yang menginterpolasi. Di Three.js:
  simpan snapshot transform/material awal & akhir, interpolasi alpha;
  jangan mutasi berantai per frame (sumber drift/kaku).

### `.animate` dan `.always`

- `mob.animate.shift(UP).scale(2).set_color(RED)` — method apa pun yang
  memutasi mobject bisa dianimasikan dengan menyisipkan `.animate`;
  rantai dalam satu `.animate` jalan bersama. Satu `.animate` per mobject
  per play (dua `.animate` untuk objek sama = bug).
- Catatan jujur dari porting Manim: `.animate` menginterpolasi keadaan
  awal→akhir, bukan menjalankan method-nya berangsur; untuk rotasi besar/
  jalur melengkung hasilnya bisa beda dari dugaan.
- `mob.always.next_to(other, UP)` — gula sintaks updater: method dipanggil
  ulang tiap frame. Tiap method rantai = updater sendiri; tidak kompatibel
  dengan `ValueTracker.get_value()` (nilai dibekukan sekali).

### Updater + ValueTracker + always_redraw

Dua mekanisme gerak: play (peristiwa diskret A→B) vs updater (relasi
kontinu yang ditegakkan tiap frame).

- `mob.add_updater(fn)` — fn(mob) tiap frame; `fn(mob, dt)` menerima delta
  waktu untuk gerak berbasis waktu/fisika. `remove_updater`,
  `clear_updaters`, `suspend_updating()/resume_updating()` (bekukan saat
  animasi lain akan bertabrakan).
- `always_redraw(lambda: Line(a.get_center(), b.get_center()))` — bangun
  ulang mobject dari nol tiap frame; jaminan mengikuti dependensi, tapi
  mahal dan objeknya tidak bisa dianimasikan langsung (updater menimpa).
- `ValueTracker(x)` — mobject tak terlihat penyimpan satu float;
  `tracker.animate.set_value(5)` menganimasikan angkanya, semua updater
  yang membaca `get_value()` ikut bergerak. Satu angka menggerakkan banyak
  hal secara sinkron.
- Jebakan klasik: updater lupa dicabut → terus menembak dan melawan animasi
  berikutnya diam-diam. Juga peringatan docs: scene updater yang memutasi
  mobject di renderer Cairo tidak terdeteksi seperti mobject updater
  (optimasi statis bisa salah mengira frame beku).

Terjemahan ke pipeline kita: label kuning meme kucing = updater
`label.always.next_to(kucing, UP)`; garis/koneksi antar-karakter =
always_redraw; satu ValueTracker "ketakutan" 0..1 menggerakkan gemetar
kamera, vignette, dan tempo langkah sekaligus.

### Kamera: frame adalah mobject

Temuan versi baru: di v0.22.1 `MovingCameraScene` **deprecated** — "setiap
scene kameranya bisa bergerak". Di renderer Cairo, `self.camera.frame`
adalah mobject sungguhan:

- `play(camera.frame.animate.move_to(obj))` — pan.
- `play(camera.frame.animate.scale(0.5))` — frame mengecil = zoom-in;
  `scale(2)` zoom-out; `set(width=obj.width*1.2)` membingkai objek.
- `camera.frame.save_state()` … `play(Restore(camera.frame))` — pulang ke
  framing awal dengan animasi.
- Frame bisa diberi updater (kamera mengikuti karakter) dan
  `MoveAlongPath(frame, path)`.
- Dimensi frame (satuan logis) dan resolusi piksel output diatur terpisah.
- Renderer OpenGL: kameranya sendiri mobject (`self.camera.animate...`),
  plus orientasi 3D di `ThreeDScene`. `ZoomedScene`: kamera kedua +
  display picture-in-picture (`activate_zooming`, pop-out animation).

Untuk Three.js kita: perlakukan kamera sebagai aktor timeline biasa dengan
keadaan tersimpan (posisi, target, fov) yang bisa di-save/restore/di-follow
pakai updater — bukan angka lepas di tiap shot.

### Katalog animasi siap pakai (nama = resep)

- Pembuatan: `Create` (gambar outline progresif), `Uncreate`,
  `DrawBorderThenFill` (outline dulu baru isi), `Write` (tulis glyph per
  glyph, untuk Text/Tex), `Unwrite`, `AddTextLetterByLetter`,
  `AddTextWordByWord`, `TypeWithCursor`, `ShowIncreasingSubsets`,
  `ShowSubmobjectsOneByOne`, `SpiralIn`, `GrowFromCenter/Point/Edge`,
  `SpinInFromNothing`, `FadeIn/FadeOut` (dengan `shift`/`scale`).
- Penekanan tanpa mengubah permanen: `Indicate` (denyut skala+warna),
  `Circumscribe` (kotak/lingkaran menggambar mengelilingi), `Flash`
  (garis menyebar dari titik), `FocusOn` (cincin menyusut ke titik),
  `Wiggle`, `ApplyWave`, `Blink`, `ShowPassingFlash` (sorotan berjalan
  menyusuri path), `Broadcast`.
- Gerak: `MoveAlongPath(mob, path)` (posisi dari `point_from_proportion`),
  `Rotate`, `Rotating`.

Untuk horor chibi: `FocusOn`/`Flash` sebelum jump-scare, `Wiggle` untuk
gemetar, `Circumscribe` untuk menyorot benda terkutuk, `Write`/
`AddTextWordByWord` + `lag_ratio` untuk teks kata-per-kata besar.
Untuk meme kucing: `Indicate`+`Circumscribe` pada label kuning,
`ShowSubmobjectsOneByOne` untuk ganti label aksi.

### Mobject: hal lain yang berguna

- `become(other)` — Transform instan (salin titik/warna/submobject).
- `copy()`, `arrange()`, `next_to()`, `to_corner()/to_edge(buff)`,
  `match_height/width`, `set_x/y`, `z_index`, `add_to_back`.
- `add_animation_override` — kelas mobject bisa mendefinisikan perilaku
  animasinya sendiri.
- Konstanta arah `UP/DOWN/LEFT/RIGHT/OUT/IN`, `ORIGIN`, `TAU/PI` dan
  aritmetika vektor (`2*RIGHT + UP`) — kosakata posisi yang ringkas.
- `Text` (Pango), `Tex/MathTex` (LaTeX), `Code`, `Table`, `Matrix`,
  `Axes/NumberPlane/plot` — sebagian besar tidak relevan buat kita,
  kecuali ide `Text` sebagai grup glyph yang bisa di-stagger per huruf/kata.

### Renderer, config, cache

- Dua renderer: **Cairo** (2D vektor presisi, CPU) dan **OpenGL**
  (moderngl). Config global satu sumber kebenaran: `pixel_width/height`,
  `frame_rate`, `frame_width/height` (satuan logis), `quality` preset
  (low 854×480@15, medium 1280×720@30, high 1920×1080@60, dst.),
  `renderer`, `format` (mp4/gif/png/webm/mov), `seed`, `video_codec`.
- **Cache per animasi**: tiap `play` di-hash (mobject+animasi) jadi
  partial movie file; render ulang hanya mengerjakan play yang berubah,
  lalu segmen digabung (`video_segment_encoder.py`, `utils/caching.py`,
  `hashing.py`, `max_files_cached`, `flush_cache`, `disable_caching`).
  Ini pola paling menghemat CPU untuk iterasi film panjang kita: ubah shot
  7, shot 1–6 diambil dari cache. Syaratnya: hash harus jujur mencakup
  semua input shot (kode, aset, seed, resolusi).
- Encoder bisa overlap dengan render (`max_inflight_encoders`,
  `encoder_queue_size`) — di mesin CPU kita hati-hati, bisa rebutan core.

## Yang tidak relevan / jangan ditiru

- Matematika: `Axes`, `NumberPlane`, `MathTex`, `Matrix`, `VectorField`,
  `graphing/`, `three_d/` ala Manim (bukan pengganti Three.js kita).
- LaTeX/Typst, Jupyter magic `%%manim`, GUI dearpygui, plugin system,
  Docker image, crowdin/i18n docs.
- OpenGL renderer + moderngl: kita sudah punya Three.js headless; dan
  aturan pengguna soal biner tak terbaca/WASM membuat jalur biner berat
  tidak menarik. Cairo juga tidak perlu diimpor — konsep vektornya cukup.
- `from manim import *` dan gaya Python-nya: jangan bawa ke JS; bawa
  model waktunya saja.
- Menginstal Manim untuk "coba-coba": dilarang aturan pengguna (paket orang
  lain + banyak biner) dan tidak perlu — semua yang berharga adalah konsep.

## Jebakan lisensi & atribusi

- MIT dobel: menyalin **kode** Manim (bukan sekadar ide/rumus easing umum)
  wajib menyertakan pemberitahuan copyright + teks lisensi kedua pemilik
  (3blue1brown LLC dan Manim Community Developers) di salinan/substansial.
  Menulis ulang konsep dengan kata/kode sendiri tidak memicu itu, tapi
  atribusi sukarela tetap sopan dan aman.
- Lisensi dependensi terpisah dan tidak ikut MIT Manim: Cairo (LGPL/MPL),
  Pango, ffmpeg/PyAV, skia-pathops, font, LaTeX — kalau suatu hari benar
  memakai Manim untuk video komersial, periksa rantai ini, jangan hanya
  lisensi repo.
- Nama/logo Manim dan 3Blue1Brown bukan bagian lisensi MIT (merek dagang
  tidak diberikan); jangan pakai logo/nama untuk branding karya.
- Bedakan ManimCE vs ManimGL (`3b1b/manim`): API mirip tapi tidak sama;
  contoh dari internet sering campur aduk.

## Resep curian untuk pipeline Three.js kita (ringkas)

1. **Timeline = daftar play.** Tiap shot: `{durasi, animasi:[...]}`; frame
   dihitung `alpha = (frame - mulai) / (fps * run_time)`, lalu
   `progres = rateFunc(alpha)`. Deterministik, bisa lompat ke shot mana pun
   (`-n` ala Manim) dan render satu frame untuk QA (`-s`).
2. **Rate function library sendiri** di JS: smooth (sigmoid), rush_into,
   rush_from, there_and_back(+pause), wiggle, running_start, lingering,
   exponential_decay, squish(func,a,b). Squish = jendela aktif per elemen
   dalam satu shot panjang.
3. **Stagger = lag_ratio**, bukan delay manual per elemen: teks
   kata-per-kata, label, kerumunan chibi masuk bergelombang.
4. **Keadaan awal/akhir + interpolasi** (save_state/Restore,
   generate_target/MoveToTarget) untuk semua gerak aktor & kamera;
   hindari mutasi inkremental per frame.
5. **Updater registry**: relasi kontinu (label mengikuti kucing, kamera
   mengikuti pocong, garis penghubung) dideklarasikan sekali, dijalankan
   sesudah animasi play tiap frame, wajib bisa dicabut/suspend. Satu
   ValueTracker menggerakkan banyak hal sinkron.
6. **Kamera sebagai aktor**: save/restore framing, zoom = ubah lebar frame,
   follow = updater, path = MoveAlongPath.
7. **Statis vs bergerak + cache per shot**: latar diam di-render sekali;
   tiap play/section di-hash dan di-cache sebagai segmen; ubah satu shot
   tidak me-render ulang film. Frame beku (wait) tidak di-render ulang.
8. **Morph, jangan blink**: objek/kata yang berlanjut antar-shot di-
   Transform (bagian cocok terbang), bukan fade-out + fade-in.
9. **Section = shot list resmi** dengan nama, bisa disimpan/dinilai
   terpisah; cue audio ditempel pada offset timeline section.
10. **Satu titik penerapan easing** di scheduler; animasi kustom menerima
    progres yang sudah di-ease, supaya tidak ada easing hilang/dobel.

## Peringkat kegunaan: 9/10

Alasan: model Scene.play + Animation(alpha, run_time, rate_func, lag_ratio)
+ updater/ValueTracker + kamera-frame + cache per segmen adalah persis
tulang punggung yang dibutuhkan pipeline deterministik kita, dan rate
functions non-standarnya (squish, there_and_back_with_pause, rush_into,
lingering) langsung kepakai untuk motion typography, horor chibi, dan label
meme. Kurang satu poin karena: implementasinya Python vektor 2D berat
(Cairo/OpenGL/LaTeX) yang tidak bisa dan tidak boleh kita impor, sebagian
besar katalog mobject-nya matematika yang tidak relevan, dan `main` sedang
refactor sehingga detail API bergerak. Yang dicuri adalah **ilmu waktunya**,
bukan kodenya.
