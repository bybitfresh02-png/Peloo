# Ronde 2 — Bedah Zulko/moviepy

Dibaca 2026-12-21 hanya lewat halaman GitHub, `api.github.com/contents`, dan
`raw.githubusercontent.com` + `line_start`. **Tidak** instal, clone,
menjalankan script, atau WASM.

## Identitas repo

- Repo: `Zulko/moviepy` — "Video editing with Python", publik, branch `master`.
- Bintang saat halaman dicrawl: **15.375**; forks 2.226; watchers 256;
  commits 1.532; dibuat 2013-08-12.
- Commit yang ditampilkan halaman: `211e4b15f6ce4f34a6a9efbfff40590e43a68f77`.
- Lisensi: **MIT** (`LICENCE.txt`, copyright 2015 Zulko) — pakai/copy/modify/
  jual boleh, syaratnya copyright + permission notice ikut di salinan/substansi.
- `pyproject.toml` master: versi **2.2.0**, Python >=3.9.
- Dependensi: decorator, imageio, imageio_ffmpeg, numpy, proglog,
  python-dotenv, pillow, opencv-python-headless.
- README penuh (161 baris tampilan raw) intinya: library editing Python —
  cuts, concatenations, title insertions, compositing/non-linear editing,
  processing, custom effects; baca/tulis format audio-video umum termasuk GIF;
  Windows/Mac/Linux. Contoh resmi: `VideoFileClip(...).subclipped(10,20)
  .with_volume_scaled(0.8)` + `TextClip(font="Arial.ttf", ...)` +
  `CompositeVideoClip([...]).write_videofile("result.mp4")`.
- Pengakuan README sendiri: fleksibel karena frame jadi numpy array dan tiap
  piksel bisa diakses, **tetapi lebih lambat dari ffmpeg langsung** karena
  import/export data berat. Ini kalimat paling penting buat mesin CPU kita.
- v2.0 = breaking changes besar; v1 tidak dirawat. Hampir semua tutorial lama
  di internet (`.set_duration`, `.fx(...)`, `moviepy.editor`) sudah basi —
  API v2 memakai `with_*`, `subclipped`, `with_effects([vfx....])`.
- Maintainer aktif sedikit dan README terang-terangan bilang bandwidth
  terbatas / cari maintainer. Umur panjang, tapi jangan anggap bug cepat beres.

## Struktur `moviepy/`

```text
moviepy/
  Clip.py            # basis semua clip (25 KB)
  Effect.py          # basis semua efek, kecil
  __init__.py        # ekspor publik: VideoClip, TextClip, Composite*, vfx, afx...
  config.py          # cari binary ffmpeg/ffplay, .env
  decorators.py      # outplace, apply_to_mask/audio, requires_duration/fps...
  tools.py           # convert_to_seconds, extensions_dict, posisi, escape filename
  version.py
  video/
    VideoClip.py     # 77 KB: VideoClip, Data/Updated/Image/Color/Text/BitmapClip
    compositing/CompositeVideoClip.py  # CompositeVideoClip, clips_array, concatenate
    fx/              # 34 efek video, satu file per efek (dataclass)
    io/              # VideoFileClip, ImageSequenceClip, ffmpeg_reader/writer/tools,
                     # gif_writers, ffplay_previewer, display_in_notebook
    tools/           # subtitles.py, cuts.py, drawing.py, credits.py, interpolators.py
  audio/
    AudioClip.py     # AudioClip, AudioArrayClip, CompositeAudioClip, concatenate
    fx/              # 7 efek audio
    io/              # AudioFileClip, ffmpeg_audiowriter, readers, ffplay preview
    tools/
```

Pola arsitekturnya yang patut dicuri: **satu efek = satu file dataclass kecil**
dengan `apply(clip) -> clip`. Menambah efek baru tidak menyentuh inti.

## Konsep inti (yang benar-benar bisa dicuri)

### 1. Clip = fungsi waktu murni `frame_function(t)`

- `Clip.get_frame(t)` memanggil `frame_function(t)`; video mengembalikan
  array RGB HxWx3, audio mengembalikan float mono/stereo -1..1.
- `start/end/duration` adalah posisi di komposisi, bukan isi clip.
  `with_start(10)` = clip tetap mulai dari frame pertamanya, tapi baru
  tampil di detik 10 komposisi. Pembedaan ini yang sering bikin timeline
  buatan sendiri ruwet — mereka sudah memisahkannya bersih.
- Semua mutasi bersifat **outplace**: `with_duration/with_start/with_end/
  with_fps/with_position/with_opacity/with_audio/with_mask/with_layer_index`
  mengembalikan copy (decorator `@outplace`), dan otomatis merambat ke
  `mask` + `audio` (`@apply_to_mask/@apply_to_audio`). Rantai
  `clip.subclipped(...).with_position(...).with_effects([...])` aman dipakai
  ulang; clip asal tidak rusak.
- `transform(func)` dengan `func(get_frame, t) -> frame` dan
  `time_transform(time_func)` dengan `t -> t_baru` adalah dua primitif yang
  melahirkan hampir semua efek: speed, reverse (`lambda t: 3-t`), freeze,
  scroll, crop bergerak. Efek apa pun yang bisa ditulis sebagai remap waktu
  atau remap piksel tidak butuh mesin baru.
- `with_effects([...])` **menyalin efek sebelum apply** (`Effect.copy()`),
  karena efek boleh mengubah atributnya sendiri saat apply (mis. FadeIn
  mengisi `initial_color` dari clip). Tanpa copy, memakai objek efek yang
  sama dua kali bisa memberi hasil beda — pelajaran idempotensi yang bagus
  untuk preset efek kita.
- `memoize` satu frame terakhir; `iter_frames(fps, with_times, dtype)`;
  `subclipped`, `with_section_cut_out`, `with_speed_scaled`,
  `with_volume_scaled`, `is_playing(t)`, slicing `clip[start:end]`,
  `clip1 + clip2` (concatenate), `clip * n` (loop).
- `VideoClip.__copy__` = shallow copy yang ikut menyalin mask/audio tapi
  **tidak** reader/subprocess (tidak bisa di-pickle). Konsekuensi: copy
  berbagi reader; menutup satu copy bisa mematikan copy lain (diakui di
  docstring VideoFileClip).

### 2. Mask adalah clip, posisi adalah fungsi waktu

- Transparansi bukan channel khusus: `mask` adalah VideoClip grayscale 0..1
  yang menempel di clip. `with_opacity` = kalikan mask. CrossFade =
  FadeIn diterapkan ke mask. Satu mekanisme untuk semua.
- `pos` = fungsi `t -> (x, y)`, menerima tuple, `"center"/"left"/...`,
  relatif 0..1, atau lambda bergerak. `layer_index` menentukan urutan tumpuk.
- `compose_on(background, t, background_mask)` melakukan alpha-over numpy
  murni dengan clipping tepi yang benar (clip boleh keluar frame sebagian),
  dan jalan pintas: mask yang seluruhnya 1 diabaikan, tanpa mask = paste
  langsung, float32 bukan float64. Rumus alpha-over-nya didokumentasikan
  pakai intuisi "passing light": `aB + aA*(1-aB)`.
- `CompositeVideoClip`: urutkan clip per layer, durasi = max(end),
  audio semua clip otomatis jadi `CompositeAudioClip`, fps = max fps anak,
  `use_bgclip` untuk memakai clip pertama sebagai latar (hemat satu layer),
  `bg_color=None` = transparan tapi lebih lambat, mask komposit di-memoize
  per `t` lalu dibuang setelah dipakai.
- `concatenate_videoclips(method="chain"|"compose", transition, padding)`:
  - `chain` = frame_function memilih clip aktif dari tabel timings, tanpa
    koreksi ukuran — murah, untuk clip seukuran.
  - `compose` = semua clip ditaruh di CompositeVideoClip dengan start
    masing-masing, ukuran = max, yang kecil di tengah.
  - **`padding` negatif = overlap** → inilah cara crossfade/slide antar-shot
    dibuat: clip berikutnya mulai sebelum clip sebelumnya selesai.
  - `transition` = clip sisipan di antara tiap pasangan.
- `clips_array([[a,b],[c,d]])` = grid side-by-side; operator `|` (sebelah)
  dan `/` (tumpuk vertikal) serta `@` (rotate) dan `&` (mask) sebagai gula.
- `with_effects_on_subclip(effects, start, end)` = potong tiga, efek hanya
  di tengah, sambung lagi. Pola "efek hanya di beat ini" yang siap pakai.
- `DataVideoClip(data, data_to_frame, fps)` dan `UpdatedVideoClip(world)`
  (world.update() melangkah sampai `clip_t`) — dua pola untuk animasi
  prosedural/simulasi. `BitmapClip` (frame dari string huruf warna) adalah
  oracle tes yang cerdas: video kecil yang bisa ditulis dan dibandingkan
  sebagai teks.

### 3. ImageClip/TextClip: render sekali, pakai berkali-kali

- `ImageClip` menerima path atau array; alpha PNG otomatis jadi mask.
  `image_transform` pada ImageClip dihitung **sekali di awal**, bukan per
  frame — beda kelas, beda biaya. Ini prinsip caching layer statis.
- `TextClip` (subclass ImageClip, digambar Pillow, bukan ImageMagick lagi):
  - `method="label"`: ukuran gambar menyesuaikan teks.
  - `method="caption"`: lebar tetap, teks di-wrap otomatis, font_size bisa
    dicari otomatis dengan **bisection** (`__find_optimum_font_size`).
  - `stroke_color/stroke_width`, `bg_color`, margin 2/4 sisi,
    text/horizontal/vertical align, interline, font path OpenType atau
    default Pillow.
  - Detail yang mereka perjuangkan: tinggi teks dihitung dari
    ascent+descent+stroke, anchor baseline `"ls"`, karena bbox Pillow tidak
    bisa dipercaya untuk huruf beraksen/descender (p, y, g). Kalau kita
    bikin label kuning meme/subtitle kata-per-kata sendiri, jebakan
    "teks loncat naik-turun antar kata" persis di sini — pakai metrik font
    tetap, bukan bbox per kata.
- Karena TextClip adalah gambar statis, animasi teks (pop, slide, fade)
  dilakukan di level clip (posisi/mask), bukan menggambar ulang teks.

### 4. Subtitle: lazy + cache per cue

- `video/tools/subtitles.py` berlabel **"Experimental module"**.
- `SubtitlesClip` menerima file .srt atau list `[((t1,t2), text)]` dan
  `make_textclip(text) -> clip` kustom. Gambar teks **tidak** dibuat di
  awal; dibuat saat cue pertama kali dibutuhkan lalu di-cache di dict.
  Frame tanpa subtitle = array 1x1 hitam + mask 1x1 nol (murah).
- `in_subclip()` memotong daftar cue mengikuti subclip; `match_expr(regex)`
  menyaring cue; `file_to_subtitles` parser SRT regex sederhana.
- Kelemahan nyata dari kode yang dibaca: parser hanya meng-append cue saat
  ketemu baris kosong, jadi cue terakhir tanpa baris kosong penutup bisa
  hilang; `__str__/write_srt` menulis detik mentah, bukan timestamp SRT
  yang valid; `match_expr` membuat `SubtitlesClip` baru tanpa font/
  make_textclip sehingga rawan error. Ambil polanya (lazy+cache+generator),
  jangan ambil parsernya mentah-mentah.

### 5. Efek video (34) dan audio (7)

Video `vfx`: AccelDecel, BlackAndWhite, Blink, Crop, CrossFadeIn/Out,
EvenSize, FadeIn/Out, Freeze, FreezeRegion, GammaCorrection, HeadBlur,
InvertColors, Loop, LumContrast, MakeLoopable, Margin, MaskColor,
MasksAnd/Or, MirrorX/Y, MultiplyColor, MultiplySpeed, Painting, Resize,
Rotate, Scroll, SlideIn/Out, SuperSample, TimeMirror, TimeSymmetrize.

Yang dibaca isinya:

- `FadeIn`: lerp piksel ke warna awal selama `duration`, linear.
- `CrossFadeIn`: FadeIn pada mask; hanya bekerja di dalam composite.
- `SlideIn`: posisi fungsi t linear dari luar layar; contoh resminya
  memakai `concatenate_videoclips(..., padding=-1)` untuk transisi geser.
  Catatan: geraknya linear, tidak ada easing — untuk rasa "gacor" kita
  harus menambah easing sendiri.
- `AccelDecel`: remap waktu pangkat dua sisi (`abruptness`, `soonness`) —
  speed-ramp simetris untuk GIF/beat, murni `time_transform`.
- `MakeLoopable`: clip + salinan CrossFadeIn yang mulai di
  `duration-overlap`, lalu subclip — loop mulus dari materi tidak loop.

Audio `afx`: AudioDelay, AudioFadeIn/Out, AudioLoop, AudioNormalize,
MultiplyStereoVolume, MultiplyVolume. Audio adalah fungsi t juga:
`CompositeAudioClip` = jumlah semua clip yang sedang main (dengan mask
is_playing), `concatenate_audioclips` = beri start berurutan,
`iter_chunks/to_soundarray` mengkuantisasi float ke int8/16/32 dengan
clamp ±0.99, `max_volume` memindai per chunk (dasar normalize/ducking
manual), `AudioArrayClip` dari array numpy (TTS/SFX hasil generate bisa
masuk sebagai array), contoh sine 440 Hz menunjukkan audio prosedural.

### 6. Tools yang jarang disadari orang

- `cuts.detect_scenes`: luminositas per frame, lompatan > threshold ×
  rata-rata perubahan = batas scene. Sederhana, cukup untuk memecah
  clipping jadi shot.
- `cuts.FramesMatches.from_clip`: cari pasangan frame mirip (jarak piksel
  dengan pruning segitiga) untuk menemukan loop GIF terbaik;
  `select_scenes`, `write_gifs`. `find_video_period`: korelasi frame
  terhadap frame 0 untuk periode loop.
- `interpolators.Interpolator/Trajectory`: keyframe (t, x, y) -> posisi
  via `np.interp`, bisa simpan/muat file TSV. Persis pola keyframe
  kamera/karakter yang kita butuhkan, versi paling polosnya.
- `ffmpeg_tools`: jalan pintas ffmpeg langsung tanpa decode piksel —
  `ffmpeg_extract_subclip` (stream copy `-c copy -copyts`),
  merge video+audio, extract audio, resize, stabilize (`deshake`), copy.
  Pelajarannya: **operasi yang tidak mengubah piksel jangan lewat numpy**.

### 7. ffmpeg reader/writer — dapurnya

Reader (`FFMPEG_VideoReader`):

- Info file didapat dengan **mem-parsing stderr `ffmpeg -i`** (parser blok
  indentasi buatan sendiri: stream, metadata, side data, chapter, rotate/
  displaymatrix, fps vs tbr, koreksi 23.98 -> 24000/1001). Rapuh terhadap
  perubahan format output ffmpeg; ffprobe JSON jauh lebih sehat untuk kita.
- Frame dibaca dari pipe `image2pipe` rawvideo rgb24/rgba, di-scale oleh
  ffmpeg ke `target_resolution` sebelum masuk Python (resize di ffmpeg
  lebih cepat daripada resize numpy — diakui di docstring).
- Seek: mundur atau lompat >100 frame = restart proses ffmpeg dengan
  `-ss` dua tahap (kasar sebelum `-i`, halus sesudahnya) plus epsilon
  0.00001 supaya semantik "frame yang tampil di t" cocok. Maju sedikit =
  skip frame dari pipe. Akses acak berulang = mahal; akses berurutan = murah.
- Frame kurang byte di akhir = warning + pakai frame valid terakhir
  (menyembunyikan korupsi/durasi meleset). Rotasi 90/270 menukar w/h.
  WebM alpha dipaksa decoder libvpx/libvpx-vp9.

Writer (`FFMPEG_VideoWriter` + `VideoClip.write_videofile`):

- Audio ditulis dulu jadi file temp terpisah, lalu di-mux dengan
  `-acodec copy` sambil frame video mentah rgb24/rgba di-pipe ke stdin
  ffmpeg (`-f rawvideo -r fps -i -`). Bandwidth pipe = w*h*3*fps byte/detik
  sebelum kompresi — alasan utama lambat di CPU.
- Default: codec dari ekstensi (mp4 -> libx264), preset `medium`,
  **audio_codec default `libmp3lame` bahkan untuk mp4** (bukan AAC!),
  audio_fps 44100, threads tidak diatur.
- **Jebakan kompatibilitas paling relevan buat kita:** untuk libx264
  berdimensi genap, kode writer memasang `-pix_fmt yuva420p` (dengan alpha),
  padahal docstring-nya sendiri bilang yuv420p. Ditambah `ffmpeg_params`
  disisipkan **sebelum** logika pix_fmt, jadi `-pix_fmt yuv420p` dari user
  bisa ditimpa argumen sesudahnya. Untuk standar pengiriman kita
  (960x540, H.264 Main, yuv420p, tanpa B-frame, faststart) default MoviePy
  tidak cukup — harus dipaksa dan diverifikasi, atau encode akhir tetap
  lewat perintah ffmpeg kita sendiri.
- `config.py`: binary dari env `FFMPEG_BINARY`, default `"ffmpeg-imageio"`
  = binary bawaan imageio-ffmpeg, bukan ffmpeg sistem. Versi/build ffmpeg
  yang dipakai bisa beda dari yang kita kira; `check()` mencetaknya.
  `.env` dimuat otomatis (python-dotenv) — perilaku lingkungan yang harus
  disadari, jangan sampai file .env proyek lain mengubah binary diam-diam.

## Pemetaan ke pipeline kita

- **Editing programatik**: adopsi modelnya, bukan library-nya — Clip
  outplace `with_*`, Effect dataclass `apply`, mask-sebagai-clip,
  pos(t), layer, chain vs compose, padding negatif. Timeline JSON kita
  bisa memetakan 1:1 ke konsep ini.
- **Efek/transisi**: CrossFade = fade mask + overlap; Slide = pos(t) +
  overlap; tambahkan easing (MoviePy linear semua). Freeze/FreezeRegion,
  Blink, InvertColors, BlackAndWhite, Gamma/LumContrast untuk beat horor;
  AccelDecel untuk speed-ramp; TimeMirror/TimeSymmetrize + MakeLoopable
  untuk loop meme/GIF; MaskColor/MasksAnd/Or untuk chroma sederhana;
  HeadBlur untuk sensor wajah; Painting untuk gaya lukisan; SuperSample
  untuk motion blur murah; EvenSize sebelum encode H.264.
- **Subtitle**: pola SubtitlesClip (cue list + make_textclip + cache lazy)
  untuk teks kata-per-kata chibi dan label kuning meme; TextClip caption
  + bisection untuk auto-fit; metrik ascent/descent tetap supaya teks
  tidak loncat. Parser SRT tulis sendiri yang benar.
- **Clipping**: `detect_scenes` luminositas untuk pecah shot,
  `ffmpeg_extract_subclip` stream-copy untuk potong cepat tanpa re-encode,
  target_resolution saat membaca supaya analisis di resolusi kecil,
  FramesMatches/find_video_period untuk memilih loop terbersih.
- **Iklan**: clips_array untuk split-screen before/after, SlideIn/FadeIn
  berurutan untuk hook teks, MultiplySpeed/AccelDecel untuk punch-in
  tempo, AudioNormalize + fade untuk VO vs musik, satu template
  parametrik -> banyak varian ukuran (crop/resize/margin) dari satu graph.
- **Meme kucing**: karakter no-background = ImageClip alpha (mask otomatis)
  yang dipindah pos(t) antar lokasi, label = TextClip statis di-cache,
  loop mulus MakeLoopable/TimeSymmetrize, write_gif untuk stiker.
  Kelemahan yang sudah kita kenal tetap berlaku: gambar diam yang
  digeser tetap kaku — MoviePy tidak menyelesaikan akting karakter.
- **Horor chibi**: CompositeVideoClip berlapis (set, karakter, hantu,
  teks kata, vignette), Blink/InvertColors/Gamma untuk jump scare 2-3
  frame, Freeze sebelum scare, AudioDelay untuk gema bisikan,
  MultiplyStereoVolume untuk suara berpindah kiri-kanan, fade audio
  untuk napas/hening. Semua deterministik dari t.
- **Render deterministik CPU**: frame_function(t) murni + fps tetap +
  iter_frames berurutan adalah fondasi yang benar. Syarat tambahan dari
  kita: seed tetap untuk semua randomness, hindari UpdatedVideoClip
  stateful kecuali langkahnya tetap, pin versi ffmpeg, paksa
  yuv420p/profile/preset/threads secara eksplisit di encode akhir,
  dan jangan percaya bit-exact antar versi ffmpeg. Render layer statis
  sekali (prinsip ImageClip), analisis di resolusi kecil, operasi
  tanpa-ubah-piksel lewat ffmpeg copy.

## Ide video baru dari bedah ini

1. **Loop mustahil 15 detik**: satu shot desa chibi yang di-MakeLoopable +
   TimeSymmetrize — pocong melompat makin dekat tiap loop tapi frame
   terakhir menyambung mulus ke awal; penonton tidak sadar sudah loop 3x.
2. **Satu template iklan, 12 varian**: graph yang sama di-render
   9:16/1:1/16:9 dengan caption auto-fit bisection dan hook teks berbeda
   per varian — demo "iklan programatik" untuk klien.
3. **Clipping otomatis jujur**: detect_scenes memecah video panjang,
   tiap scene diberi label nomor + durasi, penonton memilih scene mana
   yang dijadikan clip berikutnya.
4. **Kucing pisang split-screen**: clips_array 2x2, karakter yang sama
   di empat lokasi serentak, label kuning bergantian — komedi dari
   sinkronisasi, bukan gerak baru.
5. **Subtitle yang berakting**: kata per kata dengan posisi/scale dari
   Trajectory keyframe; kata seram membesar + InvertColors 2 frame.
6. **Speed-ramp satu tarikan napas**: AccelDecel pada shot lorong —
   lambat saat hantu muncul, ngebut saat lari, tanpa potongan.
7. **Freeze-region meme**: wajah kucing dibekukan (FreezeRegion)
   sementara badan/latar tetap bergerak, teks "otak loading...".
8. **Audio stereo horor**: bisikan AudioDelay + pindah channel
   MultiplyStereoVolume mengelilingi kepala penonton headphone,
   visual nyaris hitam dengan Blink teks.
9. **Before/after tekstur**: slider MaskColor/Scroll membelah frame
   hasil lama vs baru dalam satu video pembuktian progres.
10. **GIF stiker dari film sendiri**: FramesMatches memilih loop
    terbersih dari film horor/chibi jadi stiker GIF resmi tiap rilis.

## Jebakan lisensi & ffmpeg

- MoviePy sendiri MIT — aman, simpan notice bila menyalin kode substansial.
  Mengambil **konsep/API** tidak butuh apa-apa; menyalin file efek utuh
  tetap sertakan atribusi.
- Yang bukan MIT: binary ffmpeg dari imageio-ffmpeg dan codec di dalamnya
  (libx264/libmp3lame/libvpx dsb. punya lisensi sendiri, umumnya
  LGPL/GPL tergantung build) — mendistribusikan binary-nya bersama produk
  adalah urusan lisensi ffmpeg, bukan MoviePy. Untuk kita yang hanya
  menghasilkan file video, risikonya kecil; untuk membundel alat, periksa.
- Dependensi lain (numpy, Pillow, OpenCV headless, imageio, proglog)
  masing-masing berlisensi sendiri; OpenCV headless adalah roda biner
  besar — alasan tambahan untuk tidak instal hanya demi konsepnya.
- Font contoh README "Arial.ttf" tidak disertakan dan berlisensi
  proprietary; TextClip butuh path font sendiri — pakai font bebas yang
  jelas lisensinya untuk label/subtitle komersial.
- Musik/gambar contoh di repo (media/) tidak otomatis bebas pakai hanya
  karena kodenya MIT.
- Default encode tidak sama dengan standar aman kita: audio MP3 di MP4,
  yuva420p, preset medium, tanpa faststart/profile/B-frame control.
  Selalu verifikasi hasil dengan ffprobe sebelum kirim.
- Parser `ffmpeg -i`, seek restart, dan fallback frame terakhir membuat
  hasil bisa "kelihatan berhasil" padahal durasi/fps sumber meleset
  (VFR dianggap CFR). Untuk clipping presisi, ukur sendiri.

## Cakupan jujur

Dibaca penuh: halaman repo, README raw, LICENCE.txt, pyproject.toml,
struktur `moviepy/`, `video/`, `audio/`, `video/fx` (daftar), `audio/fx`
(daftar), `video/io`, `audio/io`, `video/tools`, `examples/` (hanya
soundtrack.py), `__init__.py`, `Effect.py`, `config.py`,
`CompositeVideoClip.py` (736 baris tampilan), `VideoClip.py` seluruhnya
termasuk TextClip (4.055 baris tampilan), `AudioClip.py` (786),
`subtitles.py` (354), `cuts.py` (915), `interpolators.py` (407),
`ffmpeg_writer.py` (696), `ffmpeg_reader.py` (1.716), `ffmpeg_tools.py`
(599), `VideoFileClip.py` (319), daftar `vfx`/`afx`, dan isi contoh efek
CrossFadeIn, FadeIn, SlideIn, AccelDecel, MakeLoopable.

Sebagian: `Clip.py` terbaca 0-637 dari 1.279 baris tampilan; sisanya
dipetakan lewat daftar `def` (subclipped, with_section_cut_out,
with_speed/volume_scaled, iter_frames, is_playing, close, getitem,
add/mul) karena request lanjutan kena 429 layanan browser dan tidak
diulang persis. Efek video/audio lain dibaca dari daftar nama + pola
dataclass yang sama, bukan satu-satu. Tidak dibaca: tests/, docs/,
media/, drawing.py, credits.py, decorators.py, tools.py, readers audio,
ImageSequenceClip, previewer/notebook, CHANGELOG. Tidak ada kode yang
dijalankan, jadi klaim perilaku berasal dari membaca sumber, bukan uji.

## Nilai

**8/10 untuk pipeline kita** — konsep arsitekturnya 9/10 (model Clip/
Effect/mask/pos(t) adalah cetak biru editing programatik yang paling
bersih untuk dicuri), adopsi langsungnya 6/10 (lambat di CPU, default
encode tidak kompatibel dengan standar pengiriman kita, parser ffmpeg
rapuh, maintainer tipis). Kesimpulan: curi otaknya, tulis mesinnya
sendiri di atas ffmpeg + numpy/Pillow yang sudah kita punya; instal
MoviePy hanya bila suatu hari butuh prototipe cepat dan siap memaksa
parameter encode-nya.
