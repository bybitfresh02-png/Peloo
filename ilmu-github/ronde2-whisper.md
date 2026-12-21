# Bedah GitHub: openai/whisper (Ronde 2)

Tanggal bedah: 2026-12-21. Metode: hanya `browser.search` + `browser.open` halaman GitHub/Raw terindeks.
**Tidak** instal, tidak clone, tidak menjalankan script, tidak WASM.

## 1. Identitas repo

- Repo: `openai/whisper` — "Robust Speech Recognition via Large-Scale Weak Supervision"
- URL: https://github.com/openai/whisper
- Bintang: **115.251** (halaman repo saat dibuka; hasil search sesaat sebelumnya 115.245 — bergerak)
- Fork: 13.976 · Watchers: 826 · Commits: 171 · Releases/Tags: 13
- Branch default: **main** · Commit saat dibaca: `86098128c0b4f24f0e2aa2994de830614b474227`
- Dibuat: 2022-09-16 · Publik, bukan fork, tidak diarsipkan
- Lisensi: **MIT** (kode **dan** bobot model, ditegaskan di README bagian License)

Struktur root (dari halaman repo): `.github/`, `data/`, `notebooks/`, `tests/`, `whisper/`,
`.flake8`, `.gitattributes`, `.gitignore`, `.pre-commit-config.yaml`, `CHANGELOG.md`,
`LICENSE`, `MANIFEST.in`, `README.md`, `approach.png`, `language-breakdown.svg`,
`model-card.md`, `pyproject.toml`, `requirements.txt`.

Paket `whisper/` itu datar (flat, ±9 modul, ±2.500 baris Python menurut ringkasan
terindeks): `__init__.py` (registry model + `load_model`), `__main__.py` (`python -m whisper`
→ `cli()`), `audio.py`, `model.py`, `decoding.py`, `tokenizer.py`, `timing.py` (DTW),
`transcribe.py` (orkestrasi + CLI), `utils.py` (writer), `normalizers/`, `triton_ops.py`
(kernel CUDA opsional), `assets/` (file `.tiktoken`, filter mel).

## 2. README (dibaca penuh, 317 baris halaman repo)

- Whisper = model pengenalan suara serbaguna: transkripsi multibahasa, terjemahan suara
  (ke Inggris), identifikasi bahasa. Transformer sequence-to-sequence; semua tugas
  (termasuk voice activity detection) diwakili token khusus yang diprediksi decoder —
  satu model menggantikan banyak tahap pipeline ASR tradisional.
- Setup (hanya dicatat, TIDAK dijalankan): Python 3.8–3.11, PyTorch, `tiktoken`,
  wajib `ffmpeg` di sistem; mungkin perlu Rust bila wheel tiktoken tidak tersedia.
- Model: 6 ukuran, 4 punya versi English-only (`.en`):

  | Ukuran | Parameter | VRAM | Kecepatan relatif (A100) |
  |---|---|---|---|
  | tiny | 39 M | ~1 GB | ~10x |
  | base | 74 M | ~1 GB | ~7x |
  | small | 244 M | ~2 GB | ~4x |
  | medium | 769 M | ~5 GB | ~2x |
  | large | 1550 M | ~10 GB | 1x |
  | turbo | 809 M | ~6 GB | ~8x |

- `turbo` = versi optimal `large-v3`, cepat, akurasi hampir sama, **TIDAK dilatih untuk
  terjemahan** — `--task translate` dengan turbo tetap mengembalikan bahasa asal.
  Untuk terjemahan pakai `medium`/`large` multibahasa.
- CLI: `whisper audio.mp3 --model turbo`, `--language Japanese`, `--task translate`,
  `whisper --help` untuk semua opsi.
- Python: `model = whisper.load_model("turbo"); result = model.transcribe("audio.mp3")`;
  internalnya jendela geser 30 detik, prediksi autoregresif per jendela.
  Level rendah: `load_audio` → `pad_or_trim` → `log_mel_spectrogram` →
  `model.detect_language(mel)` → `whisper.decode(model, mel, DecodingOptions())`.

## 3. Lisensi

`LICENSE` = MIT standar (dibaca; ekstraksi halaman menghilangkan 1–2 baris tengah
termasuk baris copyright, tapi isi izin + penafian "AS IS" terbaca). README menegaskan
kode **dan bobot model** MIT — ini jebakan yang justru menguntungkan: bobot boleh
dipakai komersial, dimodifikasi, didistribusikan, cukup sertakan pemberitahuan lisensi.
Yang TIDAK ikut MIT repo ini: dependensi (PyTorch, tiktoken, ffmpeg — lisensi masing-masing,
ffmpeg bisa LGPL/GPL tergantung build) dan audio hasil transkripsi orang lain
(hak cipta konten sumber tetap milik pemiliknya; transkrip/clip tidak otomatis bebas).

## 4. File inti — isi yang berhasil dibaca

### whisper/tokenizer.py (dibaca langsung 0–588 dari 693 baris; sisa kena 429)
- `LANGUAGES`: 100 kode bahasa, termasuk `"id": "indonesian"`, `"jw": "javanese"`,
  `"su": "sundanese"`, `"ms": "malay"` — relevan buat horor lokal/aksen daerah.
- `TO_LANGUAGE_CODE` + alias (burmese→my, mandarin→zh, dll).
- `Tokenizer` = wrapper tipis tiktoken: token khusus `<|startoftranscript|>`,
  `<|transcribe|>`, `<|translate|>`, `<|nospeech|>`, `<|notimestamps|>`,
  `<|startofprev|>`, `<|startoflm|>`, token bahasa, dan token timestamp mulai
  `<|0.00|>` (tiap langkah timestamp = 0,02 detik).
- `sot_sequence` = [SOT, token bahasa, token tugas] — "prompt" kontrol model.
- `decode()` membuang token timestamp; `decode_with_timestamps()` mempertahankannya
  (format `<|1.08|>`).
- `non_speech_tokens`: daftar token yang disupresi agar model tidak mengarang anotasi
  non-ucapan seperti `♪♪♪`, `(SPEAKING FOREIGN LANGUAGE)`, `[DAVID]` — tanda baca dasar
  dipertahankan, hyphen/kutip di tengah kata diizinkan.
- `split_to_word_tokens` / `split_tokens_on_spaces` / `split_tokens_on_unicode`:
  memecah token BPE jadi kata (bahasa tanpa spasi zh/ja/th/lo/my/yue dipecah per unicode).
  Ini fondasi timestamp per kata.
- `get_encoding()` membaca aset `assets/{name}.tiktoken` lokal (bukan unduhan saat runtime).

### whisper/transcribe.py (lewat cuplikan Raw terindeks; open langsung kena 429)
- `transcribe(model, audio, *, verbose, temperature=(0.0,0.2,0.4,0.6,0.8,1.0),
  compression_ratio_threshold=2.4, logprob_threshold=-1.0, no_speech_threshold=0.6,
  condition_on_previous_text=True, word_timestamps=False, prepend_punctuations,
  append_punctuations, clip_timestamps, hallucination_silence_threshold, **decode_options)`.
- Alur: mel spectrogram dengan padding 30 detik senyap → deteksi bahasa di jendela
  pertama (bila tidak ditentukan) → loop jendela 30 detik (`seek` pointer) →
  `decode_with_fallback`: coba suhu rendah dulu; bila `compression_ratio`/`logprob`
  gagal ambang, naikkan suhu (tangga fallback) — obat anti-loop repetitif.
- Segmen dipotong dari token timestamp; hasil akhir dict `{text, segments, language}`,
  tiap segmen punya start/end/text/tokens (+ `words` bila word_timestamps).
- `word_timestamps=True` → `add_word_timestamps` (timing.py): tiap kata dapat
  `{word, start, end, probability}`. Peringatan resmi di kode: timestamp kata pada
  hasil terjemahan tidak andal.
- Heuristik anti-halusinasi senyap: `word_anomaly_score` (probability <0,15, durasi
  <0,133 dtk atau >2,0 dtk kena penalti), `is_segment_anomaly` (8 kata pertama),
  lompat melewati senyap panjang bila segmen anomali (`hallucination_silence_threshold`).
- `cli()` di file yang sama: argparse ±30 flag — `--model` (default turbo),
  `--model_dir`, `--device`, `--output_dir/-o`, `--output_format/-f
  {txt,vtt,srt,tsv,json,all}`, `--task {transcribe,translate}`, `--language`,
  `--temperature`, `--best_of`, `--beam_size`, `--patience`, `--length_penalty`,
  `--suppress_tokens`, `--initial_prompt`, `--carry_initial_prompt`,
  `--condition_on_previous_text`, `--fp16`, `--temperature_increment_on_fallback`,
  `--compression_ratio_threshold`, `--logprob_threshold`, `--no_speech_threshold`,
  `--word_timestamps`, `--prepend/append_punctuations`, `--highlight_words`,
  `--max_line_width`, `--max_line_count`, `--max_words_per_line`, `--threads`,
  `--clip_timestamps`, `--hallucination_silence_threshold`.

### whisper/decoding.py (cuplikan terindeks; ±826 baris, modul terbesar)
- `DecodingOptions` (dataclass frozen): task, language, temperature=0.0, sample_len,
  best_of, beam_size, patience, length_penalty, prompt, prefix,
  suppress_tokens="-1" (= daftar non-speech), suppress_blank=True,
  without_timestamps=False, max_initial_timestamp=1.0, fp16=True.
- `DecodingResult`: text, tokens, language, avg_logprob, no_speech_prob,
  compression_ratio, temperature — metrik kualitas per jendela, bisa jadi gerbang QC.
- Decoder: `GreedyDecoder` (temperature 0 = deterministik) vs `BeamSearchDecoder`
  (beam_size, mis. 5) vs sampling best-of-N; `MaximumLikelihoodRanker` memilih kandidat.
- Logit filter berantai: `SuppressBlank` (token pertama tidak boleh spasi/EOT),
  `SuppressTokens`, `ApplyTimestampRules` (aturan pasangan timestamp, monoton).
- Token awal: `[<|startofprev|>, ...prompt..., SOT, <|lang|>, <|task|>, ...prefix...,
  <|notimestamps|>?]` — di sinilah `initial_prompt` dan konteks sebelumnya masuk.
- KV-cache lewat forward hook (`install_kv_cache_hooks` di model.py);
  `detect_language()` = decode 1 langkah dengan semua token non-bahasa dimask.

### whisper/audio.py (cuplikan terindeks)
- Konstanta keras: `SAMPLE_RATE=16000`, `N_FFT=400`, `HOP_LENGTH=160`,
  `CHUNK_LENGTH=30`, `N_SAMPLES=480000`, `N_FRAMES=3000`, `FRAMES_PER_SECOND=100`.
- `load_audio`: subprocess ffmpeg → mono 16 kHz float32 (format apa pun yang ffmpeg bisa).
- `pad_or_trim`, `mel_filters` (80/128 band, dari librosa, disimpan sebagai aset),
  `log_mel_spectrogram(audio, n_mels=80, padding=0)` → bentuk (80, 3000) per 30 detik,
  jendela Hann, rentang dinamis dibatasi 80 dB, dinormalisasi.

### whisper/model.py (cuplikan terindeks; ±345–352 baris)
- `ModelDimensions`: n_mels, n_audio_ctx (1500), n_audio_state/head/layer,
  n_vocab (51865 multibahasa / 51864 .en), n_text_ctx (448), n_text_state/head/layer.
- `AudioEncoder`: 2 Conv1d (kedua stride 2 → 3000 frame jadi 1500), embedding posisi
  sinusoidal, tumpukan `ResidualAttentionBlock`. `TextDecoder`: embedding posisi
  terpelajar, cross-attention, mask kausal, logit terikat ke embedding token.
- Layer kustom `LayerNorm/Linear/Conv1d` yang memaksa fp32/casting dtype — trik
  stabilitas fp16. SDPA dipakai bila tersedia; `disable_sdpa()` untuk mengambil
  bobot attention asli saat alignment kata.
- `Whisper` mengikat fungsi modul sebagai method: `model.transcribe/decode/detect_language`.
- `set_alignment_heads`: mendekode mask head cross-attention (base85+gzip) yang paling
  korelasi dengan timing kata.

### whisper/__init__.py (cuplikan terindeks; ±162 baris)
- API publik: `load_model`, `available_models`, `load_audio`, `log_mel_spectrogram`,
  `pad_or_trim`, `decode`, `detect_language`, `DecodingOptions`, `DecodingResult`,
  `Whisper`, `ModelDimensions`, `transcribe`, `__version__`.
- `_MODELS`: 12+ varian (tiny/base/small/medium + .en, large-v1/v2/v3,
  large-v3-turbo, turbo) → URL unduhan CDN Azure; SHA256 tersembunyi di segmen URL
  kedua-terakhir dan diverifikasi sebelum pakai cache & sesudah unduh.
  Cache: `$XDG_CACHE_HOME/whisper` atau `~/.cache/whisper`.
- `_ALIGNMENT_HEADS` per model resmi; checkpoint lokal/custom → alignment_heads=None
  (timestamp kata memakai head default, kurang akurat).
- `load_model(name, device, download_root, in_memory)`: nama registry atau path file
  `.pt`; `torch.load(weights_only=True)` di torch baru; device default cuda bila ada.

### whisper/utils.py (cuplikan Raw terindeks)
- `format_timestamp(seconds, always_include_hours, decimal_marker)`.
- Writer ber pola factory `get_writer(format, output_dir)`: `WriteTXT`, `WriteVTT`,
  `WriteSRT`, `WriteTSV`, `WriteJSON`, `WriteJSONL`; `all` menulis semuanya.
- `SubtitlesWriter.iterate_result(result, max_line_width, max_line_count,
  highlight_words, max_words_per_line)`: reflow subtitle dari timestamp kata;
  `highlight_words` membungkus kata aktif `<u>...</u>` dan mengeluarkan satu cue per kata
  (karaoke). SRT: jam selalu tampil, pemisah desimal koma; VTT: titik.
- `compression_ratio` (zlib), `exact_div`, `str2bool`, `optional_int/float`.

### whisper/timing.py (dari cuplikan transcribe/factory terindeks)
- `add_word_timestamps` → `find_alignment`: hook di cross-attention semua blok decoder,
  kumpulkan QK di alignment heads, median filter lebar 7, rata-rata antar-head,
  **DTW** pada matriks (token × frame waktu) → batas kata; `merge_punctuations`
  menempelkan tanda baca ke kata sebelum/sesudah; clamp durasi di batas kalimat.

### model-card.md (cuplikan terindeks)
- Dilatih 680.000 jam audio internet: 65% Inggris, 18% non-Inggris→transkrip Inggris,
  17% non-Inggris→transkrip bahasa asal, 98 bahasa. Akurasi bahasa ∝ data latihnya.
- Keterbatasan resmi: **halusinasi** (teks yang tidak diucapkan), performa timpang antar
  bahasa/aksen/demografi, teks repetitif (dimigasi beam search + jadwal suhu, tidak sempurna).

## 5. Yang bisa dicuri untuk pipeline kita

### Subtitle kata-per-kata sinkron narator (inti paling berharga)
- Pola resmi: `word_timestamps=True` → `segments[].words[] = {word,start,end,probability}`.
  Untuk chibi vertikal: `--max_words_per_line 1` + `--highlight_words True` = persis
  teks satu-kata-besar mengikuti narator; atau ambil JSON-nya dan render sendiri di
  Three.js (kontrol font/animasi penuh) — JSON lebih baik daripada SRT untuk kita.
- `probability` per kata = sinyal QC: kata probabilitas rendah (<0,15) ditandai untuk
  dicek/diperbaiki manual, atau di video dijadikan efek (kata bergetar/merah).
- `prepend_punctuations`/`append_punctuations`: tanda baca menempel benar, tidak jadi
  "kata" sendiri yang muncul sekilas di layar.
- Karena narator kita TTS dan teksnya SUDAH diketahui, Whisper di sini berfungsi
  sebagai **aligner** (teks diketahui → timing), bukan penebak teks: bandingkan hasil
  transkripsi vs naskah; selisih = detektor TTS salah ucap. `initial_prompt` diisi
  naskah/nama khas (Wewe Gombel, pocong, kentongan) + `carry_initial_prompt=True`
  agar ejaan nama konsisten di semua jendela.
- Presisi timestamp token 0,02 dtk; frame mel 0,01 dtk — cukup halus untuk 30 fps
  (0,033 dtk/frame), kata tidak akan telat satu frame pun secara sistematis.

### Horor chibi
- `language="id"` eksplisit (jangan deteksi otomatis di audio berdesis/berbisik —
  salah deteksi bahasa = transkrip sampah). Ada juga `jw`/`su` untuk dialog daerah.
- Bisikan/teriakan/efek suara = zona halusinasi: pakai `no_speech_threshold`,
  `hallucination_silence_threshold`, dan cek `avg_logprob`/`compression_ratio`
  per segmen sebelum teksnya dipercaya jadi subtitle.
- `suppress_tokens="-1"` membuang anotasi `♪♪♪`/`[suara langkah]` karangan model —
  subtitle horor bersih; sebaliknya, matikan supresi bila memang mau label suara.
- Terjemahan ke Inggris (`task=translate`, model medium/large, BUKAN turbo) untuk
  versi subtitle Inggris; tapi timestamp kata hasil terjemahan tidak andal — timing
  ambil dari transkripsi id, teks Inggris dipetakan per segmen.

### Meme kucing
- Dialog/label kuning nama-aksi bisa disinkronkan dari timestamp kata hasil TTS dialog
  kucing; `max_line_width`/`max_line_count` menjaga label tidak menutupi karakter.
- Suara kucing asli (meong) akan dihalusinasikan jadi kata — jangan transkripsi meong
  mentah; pakai hanya untuk dialog TTS manusia/kucing yang memang berucap.

### Motion typography
- `highlight_words` = karaoke bawaan; versi kita: tiap kata JSON jadi keyframe —
  kata aktif membesar/berwarna tepat di `start`, redup di `end`. Durasi kata
  (end-start) mengatur kecepatan animasi masuk; kata panjang = animasi lebih lambat.
- `split_tokens_on_spaces` menunjukkan cara memecah subword BPE jadi kata utuh —
  jangan animasikan token mentah.

### Iklan
- Hook 3 detik pertama bisa diverifikasi: kata pertama harus mulai <0,5 dtk
  (cek `words[0].start`); `clip_timestamps` memotong bagian audio yang ditranskripsi.
- `initial_prompt` berisi nama brand/produk agar tidak salah eja di subtitle iklan.

### Clipping
- Ini mesin clipping: transkripsi video panjang → cari kata kunci/frasa di segmen →
  `clip_timestamps` + timestamp kata = potongan presisi kata, bukan kira-kira.
  `condition_on_previous_text=False` mengurangi loop saat audio ramai/tumpang tindih.
- Output TSV/JSONL enak diproses skrip pemilih momen (skor dari probability +
  kepadatan kata). Ingat: hak cipta sumber clip tetap urusan terpisah dari lisensi Whisper.

### Musik sintesis
- `log_mel_spectrogram` (80 band, hop 10 ms) adalah representasi visual audio yang
  bisa dirender jadi latar/equalizer Three.js yang sinkron persis dengan suara.
- Token `♪` yang disupresi + `no_speech_prob` per jendela = detektor kasar
  "ini musik/senyap vs ucapan" untuk memisahkan bagian lagu dari dialog.
- Whisper BUKAN generator musik dan tidak memberi nada/tempo; jangan dipaksakan.

### Render deterministik CPU
- Determinisme: `temperature=0.0` (greedy) atau beam search suhu 0; hindari tangga
  fallback suhu >0 bila hasil harus reprodusibel bit-per-bit — kunci
  `temperature=(0.0,)` dan terima segmen gagal apa adanya, atau catat suhu terpilih.
- CPU: `fp16` dipaksa False di CPU (peringatan di kode); pakai `--threads`.
  Mesin kita CPU-only tanpa GPU: tiny/base/small realistis; medium/large/turbo akan
  lambat dan rakus RAM (angka VRAM README ≈ kebutuhan memori model).
  Untuk bahasa Indonesia, small adalah titik manis awal; tiny/base WER Indonesia
  buruk (lihat jebakan). Transkripsi sekali, simpan JSON, render berkali-kali dari JSON
  — jangan transkripsi ulang tiap render.
- Pola arsitektur yang dicuri: dataclass opsi frozen, writer factory `get_writer`,
  logit-filter berantai, SHA256-di-URL untuk verifikasi aset, cache model terpusat.

## 6. Ide video baru yang lahir dari repo ini

1. **"Bisikan yang Tidak Diucapkan"** (horor chibi 60 dtk): narator berhenti, senyap
   panjang, subtitle kata-per-kata tetap muncul sendiri — halusinasi Whisper dijadikan
   hantu yang "berbicara" lewat subtitle. Penonton sadar teksnya tidak ada suaranya.
2. **Karaoke pocong**: teks satu kata membesar mengikuti lompatan; kata aktif
   ter-highlight persis saat pocong mendarat (timestamp kata → trigger animasi).
3. **Kucing diterjemahkan**: kucing mengeong, Whisper (sengaja) menghalusinasikan
   transkrip + terjemahan Inggrisnya jadi label kuning — komedi dari salah dengar,
   dengan disclaimer ini karangan mesin.
4. **Detektif subtitle**: penonton menebak kata berikutnya sebelum highlight bergerak;
   kata probability rendah jadi "kata misteri" berwarna merah.
5. **Satu cerita, 99 bahasa**: narasi Indonesia yang sama, subtitle berganti bahasa
   tiap kalimat (transcribe id + translate en + label bahasa terdeteksi) — motion
   typography multibahasa.
6. **Clipping berburu kata**: dari video panjang, setiap kemunculan kata "jangan"
   dipotong jadi montage 30 detik, kata pemicu membesar di layar.
7. **Spektrogram jadi set**: log-mel narator dirender sebagai dinding gua/relief yang
   berdenyut mengikuti suara horor — visual lahir dari pipeline ASR itu sendiri.
8. **Iklan yang mengoreksi dirinya**: subtitle awal salah eja nama produk, lalu
   `initial_prompt` "diaktifkan" di tengah iklan dan ejaan membetulkan diri per kata.

## 7. Jebakan lisensi & model

- MIT mencakup kode + bobot, tapi dependensi tidak: ffmpeg (LGPL/GPL per build),
  PyTorch, tiktoken — periksa bila membundel aplikasi, bukan sekadar memakai output.
- Model diunduh saat runtime dari CDN Azure (bukan di repo): butuh internet sekali,
  ukuran besar (large ±3 GB), cache `~/.cache/whisper`; verifikasi SHA256 ada.
- `turbo` tidak bisa terjemahan; `.en` tidak bisa bahasa Indonesia sama sekali.
- Akurasi Indonesia timpang per ukuran: cuplikan evaluasi terindeks menyebut WER
  FLEURS Indonesia tiny 51,7 / base 33,1 / small 16,3 / medium 10,2 / large-v2 7,1,
  dan jauh lebih buruk di ucapan spontan/informal + campur Inggris (code-switching) —
  dialog meme santai adalah kasus terburuknya. Angka ini dari sumber sekunder
  terindeks, bukan dibaca dari paper langsung.
- Halusinasi di senyap/musik/bisikan; loop repetitif; mitigasi (beam, tangga suhu,
  ambang) mengurangi, tidak menghilangkan. Selalu QC manusia untuk subtitle tayang.
- Timestamp kata = hasil DTW attention, perkiraan — bukan forced alignment fonetik;
  bisa meleset puluhan–ratusan ms, terutama kata sangat pendek.
- Tidak ada diarization (siapa bicara) bawaan; tidak ada streaming real-time resmi
  (jendela 30 detik); konteks teks decoder hanya 448 token per jendela.
- Python yang dinyatakan kompatibel 3.8–3.11; tiktoken mungkin butuh Rust.
- Checkpoint custom kehilangan alignment heads resmi → timestamp kata menurun.
- Jangan menjalankan ini tanpa persetujuan instalasi: pip install + unduh bobot +
  ffmpeg adalah instalasi paket — di luar izin bedah baca ini.

## 8. Cakupan jujur (penuh / terpotong / 429)

| Bagian | Cakupan |
|---|---|
| Halaman repo (bintang, lisensi, branch, struktur root) | **Penuh** via browser.open |
| README | **Penuh** (317 baris di halaman repo) |
| LICENSE | Penuh secara isi; ekstraksi menghilangkan 1–2 baris tengah |
| whisper/tokenizer.py | Langsung 0–588/693 baris; sisa (get_encoding/get_tokenizer) **429** saat line_start |
| whisper/transcribe.py | **Terpotong**: cuplikan Raw terindeks + ringkasan; open langsung 429 |
| whisper/decoding.py | Terpotong: cuplikan terindeks (opsi, filter, decoder) |
| whisper/audio.py | Terpotong: konstanta + signature dari cuplikan GitHub terindeks; open 429 |
| whisper/model.py | Terpotong: cuplikan terindeks (dims, encoder/decoder) |
| whisper/__init__.py | Terpotong: cuplikan terindeks (registry, load_model, cache, SHA) |
| whisper/utils.py | Terpotong: cuplikan Raw terindeks (writer, highlight, reflow) |
| whisper/timing.py | Tidak dibuka langsung; dari cuplikan transcribe + ringkasan DTW terindeks |
| CLI | Daftar flag dari cuplikan help terindeks, cocok dengan transcribe.py |
| model-card.md | Terpotong: bagian data + keterbatasan dari cuplikan GitHub terindeks |
| Listing folder via api.github.com/contents | **429** (browser_open upstream, 3 percobaan) — struktur diambil dari halaman repo + cuplikan |
| tests/, notebooks/, data/, normalizers/, triton_ops.py, pyproject/requirements | Hanya nama/keberadaan; isi tidak dibaca |

Sumber sekunder terindeks (factory.com wiki, codevetter, instagit, readoss) dipakai
hanya untuk mengisi file yang kena 429 dan ditandai sebagai cuplikan, bukan bacaan
baris-per-baris. Tidak ada instal/clone/script/WASM yang dijalankan.

## 9. Nilai kegunaan: 9/10

Satu-satunya yang menahan dari 10: berat di CPU tanpa GPU dan akurasi Indonesia
model kecil. Selebihnya ini persis mesin yang kurang di pipeline kita — timestamp
kata + probability + highlight/reflow subtitle + initial_prompt nama lokal +
clip_timestamps untuk clipping — dengan lisensi MIT untuk kode dan bobot.
