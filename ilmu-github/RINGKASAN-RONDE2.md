# Ringkasan Bedah GitHub Ronde 2 — 7 Repo Ide & Produksi Video

Dibedah 2026-12-21, hanya dibaca dari halaman GitHub (Raw + line_start,
api.github.com/contents, docs resmi), tanpa instal/clone/script/WASM.
Cakupan jujur per repo ada di dokumen masing-masing; rate-limit 429 membatasi
beberapa file inti sehingga sebagian direkonstruksi dari docs resmi dan
cuplikan terindeks, ditandai apa adanya.

## Peringkat kegunaan untuk kita

| Repo | Bintang | Lisensi | Nilai | Inti yang dicuri |
|---|---|---|---|---|
| yt-dlp/yt-dlp | 217.209 | Unlicense (binary GPLv3+) | 9/10 | Info dict manifest, DSL format, postprocessor chain, segmen SponsorBlock, chapter |
| comfyanonymous/ComfyUI | 152.287 | GPL-3.0 | 8/10 | Graf node, cache tanda-tangan input, partial re-execution, resep JSON |
| godotengine/godot | 122.606 | MIT (aset campuran) | 9/10 | AnimationPlayer→Mixer→Tree, blend/state/IK/spring, Movie Maker fixed-fps |
| openai/whisper | 115.251 | MIT (kode + bobot) | 9/10 | Word timestamps DTW, aligner narator, anti-halusinasi, clip presisi kata |
| opencv/opencv | 92.126 | Apache-2.0 | 9/10 | Tracking, optical flow, chroma key berlapis, stabilisasi, QA terukur |
| Zulko/moviepy | 15.375 | MIT | 8/10 | Clip = frame_function(t), Effect dataclass, TextClip auto-fit, detect_scenes |
| Tonejs/Tone.js | 15.104 | MIT | 9/10 | Transport, bahasa waktu musikal, sintesis nol sampel, Offline render |

## Pelajaran yang langsung diterapkan

1. **Manifest render.json per karya** (yt-dlp): satu dict kontrak berisi
   judul, format, chapter/shot, subtitle, thumbnail, seed, profil encode.
   Rak film dan clipping membaca manifest, bukan menebak nama file.
2. **DSL profil render** (yt-dlp): aturan 960×540/540×960 H.264 Main,
   tanpa B-frame, faststart, AAC ditulis sebagai selector + fallback,
   bukan hafalan. Dry-run sebelum bakar CPU.
3. **Segmen berlabel** (yt-dlp SponsorBlock): hook/jumpscare/cta/highlight/
   buang, mode mark/remove; potong media + subtitle sekaligus, timestamp
   dihitung ulang. Satu film → clip vertikal otomatis per chapter.
4. **Graf resep + cache per node** (ComfyUI): naskah→TTS→subtitle→scene→
   label→musik→encode sebagai node ter-hash; ubah satu node, hanya hilirnya
   yang render ulang. Resep + seed tertanam di MP4.
5. **Tiga lapis animasi** (Godot): klip data ≠ mixer ≠ graf blend/state.
   Urutan: klip→blend→IK→spring→constraint. Root motion anti kaki meluncur,
   klip RESET/rest pose, OneShot untuk kesetrum/jump scare, look-at kamera.
6. **Fixed-fps lockstep** (Godot Movie Maker): delta identik tiap frame +
   audio per sample = validasi resmi render deterministik kita.
7. **Word timestamps sebagai aligner** (Whisper): teks narator sudah
   diketahui, Whisper memberi start/end/probability per kata untuk teks
   kata-per-kata chibi; probability rendah = penanda QC salah ucap.
   initial_prompt mengunci ejaan nama lokal. Simpan JSON sekali.
8. **Chroma key berlapis + QA visi** (OpenCV): soft-alpha HSV/YCrCb →
   despill → morphology → feather → temporal anti-flicker; flow magnitude
   bbox mengukur "terlalu diam", landmark mata, Laplacian variance.
9. **Clip murni + Effect idempoten** (MoviePy): frame_function(t),
   with_* outplace, mask adalah clip, TextClip auto-fit bisection +
   ascent/descent anti-loncat untuk label kuning. Default encode MoviePy
   TIDAK dipakai (audio MP3, yuva420p, tanpa faststart).
10. **Satu daftar event beat** (Tone.js): Transport + bahasa waktu
    musikal; audio dijadwalkan dan frame visual = round(t×30) dari daftar
    yang sama, nol drift. Offline render ke WAV lalu mux. Acak dibekukan
    ber-seed; node dibuat di closure, callback hanya trigger.

## Daftar ide video dari ronde 2

- **Bisikan yang Tidak Diucapkan** (Whisper): halusinasi subtitle jadi hantu.
- **Jangan Berkedip** (OpenCV): pocong maju tiap kedip terdeteksi landmark mata.
- **Jedag-Jedug Pocong** (Tone.js): lompat tepat di kick, teks jatuh di snare.
- **Film yang Bisa Di-Drag Balik** (ComfyUI): meta horor, resep tertanam di MP4.
- **Satu Graf Tiga Ending** (ComfyUI lazy branch).
- **Satu film → 3 clip** (yt-dlp split-chapters + segmen jumpscare).
- **CCTV Kucing Pisang** (OpenCV tracking + label kuning).
- **Optical-flow ghost** (OpenCV): hantu tanpa sosok, hanya aliran gerak.
- **Kucing pisang bongkar AC satu rig** (Godot IK tangan ke baut + OneShot kesetrum).
- **Game Kentongan playable** (Godot raycast line-of-sight hantu).
- **Loop mustahil pocong** (MoviePy MakeLoopable + TimeSymmetrize, makin dekat).
- **Satu template iklan 12 varian** (MoviePy auto-fit + yt-dlp profil selector).
- **Kentongan BPM ramp** (Tone.js Transport naik lalu berhenti mendadak).
- **Karaoke pocong** (Whisper word timestamps sinkron lompatan).
- **Auto-reframe clipping 9:16** mengikuti wajah (OpenCV + yt-dlp chapter).

## Jebakan lisensi gabungan

- ComfyUI GPL-3.0: ambil konsep, tulis ulang bersih; bobot model lisensi
  sendiri (Flux dev non-komersial); custom node = Python arbitrer berisiko.
- yt-dlp Unlicense ≠ konten bebas; binary GPLv3+; cookie/geo-bypass wilayah ToS.
- Godot MIT tapi logo CC-BY, font OFL, thirdparty campuran; demo per aset.
- Whisper MIT termasuk bobot; model kecil akurasi Indonesia buruk.
- OpenCV Apache-2.0; FFmpeg/Qt LGPL di wheel; model per lisensi sendiri;
  jangan nyalakan OPENCV_ENABLE_NONFREE.
- MoviePy MIT; binary ffmpeg + codec lisensi build-nya sendiri.
- Tone.js MIT; sampel contoh bukan bagian lisensi kode; examples UI GPL-3.0.

Dokumen per repo: ronde2-comfyui.md, ronde2-whisper.md, ronde2-ytdlp.md,
ronde2-opencv.md, ronde2-godot.md, ronde2-moviepy.md, ronde2-tonejs.md.
