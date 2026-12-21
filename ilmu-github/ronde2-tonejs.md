# Bedah GitHub: Tonejs/Tone.js (Ronde 2)

Tanggal bedah: 2026-12-21. Metode: hanya `browser.search` + `browser.open`
(halaman org/repo via hasil search, Raw README, `api.github.com/contents`,
Raw file inti, docs tonejs.github.io). **Tidak** instal, tidak clone, tidak
menjalankan script/WASM apa pun.

## Identitas repo

- Repo: `Tonejs/Tone.js` — "A Web Audio framework for making interactive
  music in the browser."
- **Bintang: 15.104** (halaman org Tonejs, crawl ~3 jam sebelum bedah;
  fork 1.121, updated 20 Des 2026). Angka bergerak; sumber lain yang lebih
  lama menyebut 14.947 — pakai 15.104 sebagai yang terbaru terlihat.
- **Lisensi: MIT** (© 2014–2025 Yotam Mann; teks di `LICENSE.md`).
  Dependensi runtime: `standardized-audio-context` (MIT, © Christoph
  Guttandin) + turunannya `automation-events` (MIT), `tslib` (0BSD),
  `@babel/runtime` (MIT). Semua permisif.
- Bahasa: TypeScript. Branch default: `dev` (API contents mengembalikan
  `?ref=dev`). Rilis stabil yang dirujuk docs: 15.1.22; docs "next" dari
  branch dev lebih baru. npm: `tone` / `tone@next`.
- Arsitektur dua lapis (README): (1) fitur DAW tingkat tinggi — Transport
  global untuk sinkronisasi/penjadwalan + synth & efek siap pakai;
  (2) blok bangunan performa tinggi untuk bikin synth/efek/sinyal kontrol
  sendiri. Semua pemrosesan sinyal memakai node Web Audio native
  (GainNode, WaveShaperNode, dll.), bukan WASM — penting untuk aturan
  anti-WASM pengguna: Tone.js murni JS/TS di atas Web Audio.
  Catatan: ada file `*.worklet.ts` (mis. `BitCrusher.worklet.ts`) —
  AudioWorklet itu JS, bukan WASM, tapi tetap kode yang jalan di thread
  audio; kalau suatu hari dipakai, itu keputusan terpisah.
- Test: mocha + chai, klaim coverage nyaris 100%; build dev lulus →
  diterbitkan sebagai `tone@next`.

## Struktur `Tone/` (dari api.github.com/contents)

```
Tone/
  classes.ts, index.ts, fromContext.ts, version.ts
  core/       Global, Tone (base), clock/, context/, type/, util/, worklet/
  component/  (envelope, filter, analysis, channel, dynamics, ...)
  effect/     18+ efek + Effect.ts / FeedbackEffect.ts (base)
  event/      Loop, Part, Pattern, PatternGenerator, Sequence, ToneEvent
  instrument/ 11 instrumen + Instrument/Monophonic/ModulationSynth (base)
  signal/     Signal + operasi sinyal (Add, Multiply, Scale, Pow, Abs,
              Negate, GreaterThan, AudioToGain/GainToAudio, ...)
  source/     Oscillator keluarga, Noise, Player(s), GrainPlayer, LFO,
              UserMedia, ToneBufferSource
```

- `core/clock/`: `Transport.ts` (23 KB), `Clock.ts`, `Ticker.ts`,
  `TickSource.ts`, `TickParam.ts`, `TickSignal.ts`, `TransportEvent.ts`,
  `TransportRepeatEvent.ts` — mesin waktu berbasis *ticks* (PPQ 192).
- `core/context/`: `Context.ts` (17,7 KB), `BaseContext`, `Offline.ts` /
  `OfflineContext`, `Destination`, `Draw` (diakses via `getDraw()`),
  `Listener`, `Gain`, `Delay`, `AbstractParam`, `DummyContext`.
- Setiap file punya pasangan `*.test.ts` di folder yang sama.

## README (dibaca penuh, 482 baris Raw)

Poin yang menentukan cara pakai:

1. **Hello Tone**: `new Tone.Synth().toDestination()` lalu
   `synth.triggerAttackRelease("C4", "8n")`. Synth = 1 osilator + envelope
   ADSR. `triggerAttack`/`triggerRelease` = note on/off;
   `triggerAttackRelease(note, durasi, when?, velocity?)` — note bisa Hz
   (440) atau notasi pitch-oktaf ("D#2"), durasi bisa detik atau relatif
   tempo ("8n"), `when` = waktu AudioContext untuk jadwal masa depan.
2. **Time**: AudioContext time mulai 0, naik dalam detik, sample-accurate.
   `Tone.now()`. Semua argumen waktu menerima angka **atau string**:
   `"4n"` quarter, `"8t"` triplet, `"1m"` satu birama, `"0:2:0"`
   bars:beats:sixteenths, `"+0.5"` relatif. Ini bahasa waktu musikal yang
   bisa dicuri utuh untuk pipeline kita (lihat bawah).
3. **Starting Audio**: browser tidak bunyi sebelum gestur user;
   `await Tone.start()` di handler klik/keydown. Jadwal sebelum context
   jalan = sunyi/salah jadwal. (Untuk render offline kita ini tidak
   relevan, tapi untuk preview interaktif/game wajib.)
4. **Transport**: `Tone.getTransport()` = timekeeper utama, bisa
   start/stop/loop/diubah sambil jalan, seperti arrangement view DAW.
   Callback JS **tidak** tepat waktu, jadi waktu sample-accurate
   **dilewatkan sebagai argumen `time`** — selalu jadwalkan pakai `time`
   itu, jangan `Tone.now()` di dalam callback. `bpm.rampTo(800, 10)`
   contoh ramp tempo.
5. **Instruments**: semua monofonik kecuali `PolySynth` (pembungkus voice
   allocation, `triggerRelease` butuh daftar note) dan `Sampler`.
6. **Samples**: `Tone.Player(url)`, `Tone.loaded()` promise semua buffer;
   `Sampler` memetakan sampel per note dan pitch-shift mengisi celah
   (contoh piano Salamander tiap 3 note jadi piano penuh).
7. **Effects**: routing fleksibel seri/paralel, banyak sumber boleh berbagi
   satu efek, `Tone.Gain` untuk routing kompleks. Contoh
   `Distortion(0.4)`, `Filter(400,"lowpass")`, `FeedbackDelay(0.125, 0.5)`.
8. **Signals**: kontrol audio-rate atas hampir semua parameter;
   `osc.frequency.rampTo("C2", 2)` — automation curve bawaan.
9. **AudioContext**: dibuat saat load, di-shim `standardized-audio-context`;
   akses `Tone.getContext()`, ganti `Tone.setContext(ctx)`.
10. **MIDI**: file MIDI harus dikonversi dulu ke JSON via proyek terpisah
    `@tonejs/midi` (MIT juga) — bukan bawaan inti.

## File inti yang dibaca

### event/Sequence.ts — dibaca penuh (671 baris tampilan Raw)

- Sequence = notasi alternatif Part: array nilai berjarak `subdivision`
  (default `"8n"`), **sub-array membagi beat itu** sejumlah isinya —
  inspirasi Tidal Cycles: `["C4", ["E4","D4","E4"], "G4", ["A4","G4"]]`.
  `null` = istirahat (callback dilewati). Ini format pattern paling ringkas
  untuk drum/melodi jedag-jedug: satu baris array = satu loop penuh,
  subdivisi bersarang = fill/roll tanpa hitung tick manual.
- Di dalam, Sequence hanya *mengompilasi* array menjadi `Part` internal
  (`_rescheduleSequence` rekursif, subdivision dibagi panjang sub-array).
  Array dibungkus `Proxy` supaya mutasi `seq.events[2] = "G4"` otomatis
  reschedule. `loop` default true, `loopStart/loopEnd` dalam **indeks**,
  `probability`, `humanize`, `playbackRate`, `mute`, `progress` diteruskan
  ke Part.
- Pelajaran desain: DSL pattern di permukaan, satu mesin event (Part) di
  bawah. Kita bisa meniru persis: pattern array → daftar event
  (tick, nilai) deterministik.

### event/Loop.ts — dibaca penuh (425 baris)

- Loop = callback berulang tiap `interval` (default `"4n"`) di timeline
  Transport; di bawahnya satu `ToneEvent` loop. Opsi: `iterations`
  (default Infinity), `probability` (0–1 peluang callback benar-benar
  jalan), `humanize` (acak ±0,01 dtk atau nilai waktu), `playbackRate`,
  `mute`, `progress` 0–1, `start/stop/cancel(time)`.
- `probability` + `humanize` = variasi organik gratis untuk hi-hat/percusi
  dan SFX horor acak — **tapi** untuk render deterministik kita, keduanya
  harus diganti RNG ber-seed (lihat jebakan).

### event/Part.ts — dibaca penuh (971 baris)

- Part = koleksi ToneEvent yang start/stop/loop sebagai satu unit.
  Event diterima sebagai pasangan `[time, value]` (`[[0,"C2"],["0:2","C3"]]`)
  atau objek ber-`time` (`{time:"0:2", note:"C4", velocity:0.5}`) — objek
  utuh diteruskan ke callback. `add/at/remove/clear/cancel`, loop bisa
  boolean atau jumlah putaran, `loopStart/loopEnd`, semua atribut
  (probability/humanize/playbackRate) disebar ke semua event anak.
- Ini model "clip" DAW: satu Part = satu track (kick, bass, lead, SFX,
  cue visual). Untuk pipeline film: Part per track + Transport global =
  aransemen yang bisa di-loop per adegan dan di-render offline utuh.

### core Transport + Draw (via docs resmi; Raw Transport.ts kena 429)

- Transport: `schedule(cb, time)`, `scheduleRepeat(cb, interval, start?,
  duration?)`, `scheduleOnce` — semua mengembalikan ID untuk `clear(id)`.
  `bpm` adalah **Signal** (default 120) → kurva tempo halus, semua callback
  menyesuaikan. `position` = "bars:beats:sixteenths" (bisa di-set = lompat),
  `seconds`, `timeSignature`, `swing` 0–1 + `swingSubdivision` (default
  "8n", downbeat tidak pernah di-swing), `loop/loopStart/loopEnd`, PPQ 192,
  event emitter "start/stop/pause/loop". Callback Transport digerakkan
  timer Web Worker + `lookAhead` (default 0,1 dtk): callback jalan
  **sebelum** bunyinya dan tidak sinkron frame animasi.
- **Draw** (`Tone.getDraw().schedule(cb, time)`): jembatan audio→visual.
  Callback Transport/Event jangan dipakai menggambar (worker, lookahead);
  jadwalkan callback visual lewat Draw dengan `time` yang sama, Draw
  memanggilnya di animation frame terdekat (anticipation default 0,008 dtk,
  expiration 0,25 dtk). Ini pola sinkron beat-visual yang benar untuk
  preview realtime; untuk render frame-per-frame kita, padanannya adalah
  menghitung sendiri frame = round(time × fps) dari daftar event yang sama.

### instrument Synth / MembraneSynth (via README + docs; Raw kena 429)

- `Synth`: OmniOscillator + AmplitudeEnvelope ADSR, monofonik.
- `MembraneSynth`: kick/tom — 1 osilator sine lewat envelope amplitudo +
  **envelope frekuensi**: mulai di `note × octaves` (default 10 oktaf!),
  ramp turun ke note selama `pitchDecay` (default 0,05 dtk); envelope
  attack 0,001 / decay 0,4 / sustain 0,01 / release 1,4. Resep kick
  jedag-jedug yang bisa ditiru dengan osilator+gain biasa di Web Audio
  mentah atau bahkan disintesis offline per sampel: pitch drop eksponensial
  + decay amplitudo = jedag. Naikkan `pitchDecay`/turunkan note untuk
  dentuman horor (sub-boom), perkecil decay untuk kick kering iklan.
- Keluarga instrumen (11): Synth, MonoSynth (osilator+filter+2 envelope,
  bass/lead), FMSynth (bell/metalik/glassy), AMSynth, DuoSynth (2 osilator
  detune), MembraneSynth (kick/tom), MetalSynth (hi-hat/bell/click metalik),
  NoiseSynth (snare/hat/noise burst), PluckSynth (Karplus-Strong, petikan
  gamelan-ish), PolySynth (akord), Sampler (sampel per note).
  Semua berbagi API `triggerAttack/Release/AttackRelease(note, dur, time,
  velocity)` + `sync()/unsync()` ke Transport.

### effect/ (daftar dari contents + docs)

18 efek, semua punya `wet` (Signal 0–1 dry/wet); yang ber-feedback punya
`feedback`:
- Ruang: `Reverb` (konvolusi, decay), `Freeverb` (algoritmik Schroeder,
  roomSize+dampening), `JCReverb` (John Chowning).
- Delay: `FeedbackDelay`, `PingPongDelay` (+ `ReverseDelay` di dev).
- Modulasi: `Chorus`, `Phaser`, `Tremolo` (wajib `.start()`), `Vibrato`,
  `AutoFilter`, `AutoPanner`, `AutoWah`.
- Distorsi: `Distortion`, `BitCrusher` (worklet), `Chebyshev`.
- Pitch/spektral: `PitchShift` (semitone), `FrequencyShifter` (geser Hz,
  inharmonik/metalik/barber-pole — bahan suara hantu), `StereoWidener`.
Routing: `.connect()`, `.chain(a,b,c)`, `.fan()`, `.toDestination()`;
komponen pendukung: Filter, Compressor, Limiter, Gate, EQ, Panner/Panner3D
+ Listener (audio 3D), Channel/Solo, Merge/Split, MidSide.

### signal/ + Signal (via docs)

- Signal = nilai audio-rate; akses lewat `.value`. Metode automation:
  `rampTo` (pilih linear/eksponensial otomatis sesuai unit),
  `linearRampTo`, `exponentialRampTo` (sama rata per oktaf — untuk pitch),
  `setValueAtTime`, `linear/exponentialRampToValueAtTime`,
  `setTargetAtTime`/`targetRampTo`, `setValueCurveAtTime(array, t, dur)`
  (bentuk bebas dari array — envelope custom), `cancelScheduledValues`,
  `getValueAtTime`. Set `.value` langsung = lompatan yang bisa klik;
  ramp = halus.
- Sinyal bisa mengendalikan sinyal lain: `lfo.connect(filter.frequency)`.
  Operasi sinyal sebagai node: Add/Multiply/Scale/Pow/Abs/Negate/
  GreaterThan — DSP modular gaya modular synth.
- `Analyser` (fft/waveform, size pangkat-2 16–16384, `getValue()`
  Float32Array), `FFT`, `Meter` (dB atau 0–1), `Follower` — bahan
  audio-reaktif: FFT bass → skala kamera/teks, waveform → garis gelombang.

### Offline (kunci untuk pipeline kita)

- `Tone.Offline(callback, duration, channels=2, sampleRate?)` →
  `Promise<ToneAudioBuffer>`: render semua node yang dibuat di callback
  memakai OfflineAudioContext, **jauh lebih cepat dari realtime**.
  Callback menerima konteks offline (termasuk `transport`-nya) untuk
  menjadwalkan event. `OfflineContext.render(async=true)`.
- Jebakan terdokumentasi komunitas (tone 15.1.22, Chromium): konteks global
  dipulihkan **sebelum** render selesai, jadi node yang **dibuat di dalam**
  callback `transport.schedule(...)` terikat ke konteks live dan bunyinya
  hilang dari buffer (sunyi, tanpa error). Aturan aman: buat **semua** node
  di badan closure `Offline()`, di dalam callback hanya
  `start/triggerAttackRelease(..., time)`. Ini jebakan paling mahal kalau
  tidak tahu: SFX hilang diam-diam.
- Determinisme: render offline dari jadwal yang sama menghasilkan buffer
  yang sama selama tidak ada sumber acak (`humanize`, `probability`,
  noise tanpa seed, `Math.random` di callback). Untuk pipeline kita:
  bekukan semua keputusan acak jadi daftar event ber-seed **sebelum**
  render; Tone hanya mengeksekusi daftar itu.

## Yang bisa dicuri untuk pipeline kita

### 1. Musik sintesis jedag-jedug (tanpa sampel, tanpa lisensi lagu)
- Resep kit: MembraneSynth (kick, note rendah + pitchDecay pendek),
  NoiseSynth + filter highpass (hat), NoiseSynth + bandpass (snare/clap),
  MonoSynth (bassline), PolySynth(Synth segitiga) akord, FMSynth lead/bell.
- Pattern sebagai data: Sequence sub-array untuk kick/hat (fill = sub-array
  bersarang), Part objek `{time, note, velocity}` untuk bass/melodi.
  Satu file JSON pattern = satu lagu; ganti BPM/swing = genre lain.
- `swing` 0,1–0,3 + swingSubdivision "16n" untuk groove; `bpm.rampTo`
  untuk build-up drop iklan; sidechain pura-pura: jadwalkan
  `gain.gain` ducking (setTargetAtTime) di tiap kick — jedag terasa
  "memompa" visual juga.
- Semua disintesis → tidak ada sampel berlisensi, aman monetisasi.

### 2. SFX horor
- Sub-boom/jump scare: MembraneSynth note sangat rendah, decay panjang +
  Distortion ringan + Reverb decay besar.
- Drone: DuoSynth detune + FrequencyShifter geser kecil (inharmonik,
  tidak pernah stabil) + AutoPanner lambat (suara mengelilingi kepala).
- Bisikan/angin: Noise (pink/brown) + AutoFilter + Tremolo tidak beraturan
  (LFO ke rate tremolo) + PingPongDelay feedback tinggi.
- Lonceng/kentongan metalik: MetalSynth/FMSynth harmonik tidak bulat.
- Suara hantu dari narator: PitchShift −5..−12 semitone + Vibrato dalam +
  Reverb basah; atau FrequencyShifter untuk ring-mod demonik.
- Stinger: cluster PolySynth disonan (semitone bertumpuk) attack tajam,
  release panjang — jadwalkan tepat di frame jump scare dari daftar event
  yang sama dengan visual.

### 3. Sinkron beat-visual
- Satu sumber kebenaran: daftar event (tick → detik → frame). Audio
  dijadwalkan dari daftar itu; visual (scale teks, potong kamera, flash,
  goyangan karakter chibi) diturunkan dari daftar yang sama —
  `frame = round(t × 30)`. Tidak ada drift karena tidak ada dua jam.
- Preview realtime: pola Draw (jangan gambar di callback Transport).
- Audio-reaktif: Analyser FFT band bass → amplitudo jedag visual;
  Meter → ducking subtitle; waveform → visualizer iklan/musik.
  Untuk render deterministik, hitung FFT dari buffer hasil Offline per
  frame, bukan realtime.

### 4. Iklan & motion typography
- Kata per kata jatuh tepat di beat: Part berisi `{time, kata}`; callback
  yang sama memicu bunyi pop (Synth pendek/MetalSynth click) dan — lewat
  daftar event — animasi teks kata itu (scale overshoot mulai frame yang
  sama). BPM dipilih dari tempo bicara narator.
- Logo sting 1–2 detik: FMSynth bell + PluckSynth + reverb pendek,
  di-render sekali jadi aset merek yang konsisten.
- Whoosh transisi: Noise + filter sweep exponentialRamp (naik = masuk,
  turun = keluar), durasi dikunci ke durasi transisi visual.
- `setValueCurveAtTime` untuk envelope bentuk bebas: riser, downlifter,
  pump.

### 5. Render deterministik offline
- `Tone.Offline` = render lagu/SFX utuh lebih cepat dari realtime jadi
  buffer → WAV → mux ke MP4 kompatibel kita (960×540 dst.). Tidak perlu
  merekam realtime, tidak perlu audio sunyi.
- Aturan emas: semua node dibuat di closure; callback hanya trigger;
  acak dibekukan ber-seed sebelum render; `probability/humanize` dimatikan
  atau diganti keputusan ber-seed; catat BPM/pattern/seed di metadata
  proyek supaya render ulang identik.
- Alternatif tanpa dependensi: tiru konsepnya di Web Audio mentah
  (OfflineAudioContext native + scheduler tick sendiri) — Tone
  membuktikan polanya, lisensi MIT mengizinkan meniru/menyalin dengan
  atribusi. Mengingat aturan anti-instal-sembarangan pengguna, jalur
  "curi konsep, tulis sendiri" sama sahnya dan lebih ringan; jalur
  "pakai library" butuh persetujuan eksplisit per paket seperti biasa.

## Ide video baru

1. **"Jedag-Jedug Pocong"** — chibi vertikal 30–45 dtk: pocong lompat
   tepat di kick MembraneSynth 140 BPM, tiap lompatan kamera ikut jedag
   (scale 1,00→1,06 di frame kick), teks kata-per-kata jatuh di snare,
   drop terakhir lompatan berhenti total + sub-boom (jump scare komedi).
   Seluruh musik disintesis, nol sampel.
2. **"Kentongan Terakhir: Versi Beat"** — horor desa: kentongan
   MetalSynth jadi metronom cerita; BPM ramp naik perlahan tiap adegan
   (bpm.rampTo), swing makin hilang (makin kaku/menekan), di klimaks
   Transport berhenti mendadak — sunyi 1 detik — stinger cluster.
3. **Iklan produk fiktif 15 dtk full-sintesis** — sting logo, whoosh,
   pop tiap kata harga, bassline MonoSynth; bukti pipeline iklan tanpa
   stok musik.
4. **Motion typography "MUSIC IS ENERGY" v2** — tiap huruf adalah note
   Sequence; huruf membesar sesuai velocity, FFT bass menggerakkan latar.
5. **"Satu Pattern, Lima Genre"** — pattern Sequence yang sama di-render
   5× (BPM/swing/instrumen beda: dangdut-jedag, horor drone, iklan ceria,
   lo-fi BitCrusher, gamelan PluckSynth) dengan visual chibi sama —
   konten edukasi + pamer pipeline.
6. **ASMR horor binaural** — AutoPanner/Panner3D: bisikan NoiseSynth +
   langkah MembraneSynth mengelilingi pendengar, visual gelap minimal,
   teks petunjuk "pakai headset".

## Jebakan lisensi & jebakan teknis

- Lisensi inti MIT: boleh pakai komersial, wajib sertakan pemberitahuan
  copyright + teks lisensi bila menyalin/mendistribusikan kode. Dependensi
  (`standardized-audio-context`, `automation-events` MIT; `tslib` 0BSD;
  `@babel/runtime` MIT) sama permisifnya — tetap catat di credits.
- **Sampel contoh bukan bagian lisensi kode**: audio di
  tonejs.github.io/audio (gong Berklee, piano Salamander, loop drum)
  punya haknya sendiri; jangan pakai untuk video monetisasi tanpa cek
  lisensi per sampel. Sintesis sendiri = aman.
- UI examples Tonejs (`Tonejs/ui`) berlisensi **GPL-3.0** — jangan salin
  kode UI contohnya; inti Tone.js tetap MIT.
- Versi: docs/API berubah antar mayor (Transport vs getTransport(),
  toMaster vs toDestination). Kunci versi (mis. 15.1.22) di catatan
  proyek; contoh blog lama sering basi.
- Autoplay policy: preview interaktif wajib `Tone.start()` dari gestur.
- Offline jebakan konteks (di atas): node dibuat di callback schedule =
  sunyi diam-diam. Uji render dengan cek RMS per jendela waktu.
- `humanize/probability`/noise = tidak deterministik; bekukan ber-seed.
- Node tidak ter-`dispose()` tetap hidup di graph/Transport — di render
  panjang dengan banyak SFX sekali pakai, buat node per hit di closure
  dan dispose setelah render, atau pakai pool.
- `lookAhead` 0,1 dtk: callback visual langsung di Transport akan
  mendahului bunyi; pakai Draw / hitung frame dari daftar event.
- Reverb konvolusi butuh generate impulse (async) — di Offline pastikan
  `await reverb.ready`/loaded sebelum render, kalau tidak ekor reverb
  hilang.

## Cakupan jujur

- Dibaca penuh: README Raw (482 baris), `event/Sequence.ts` (671),
  `event/Loop.ts` (425), `event/Part.ts` (971) sampai ekor via line_start.
- Struktur: listing `api.github.com/contents` untuk `Tone/`, `core/`,
  `core/clock/`, `core/context/`, `instrument/`, `effect/`, `event/`,
  `signal/` (JSON satu baris; tampilan sebagian terpotong di folder besar
  — nama file awal terbaca, ekor daftar effect/instrument/signal tidak
  semua terlihat, dilengkapi daftar kelas dari docs resmi).
- Kena **429** saat membuka Raw `Transport.ts`, `MembraneSynth.ts`,
  `Synth.ts` bersamaan; ketiganya **tidak diulang** (aturan rate-limit)
  dan diganti docs resmi tonejs.github.io (Transport, Draw, MembraneSynth
  default, Signal, Offline, Analyser) + wiki GitHub lewat search. Jadi
  detail internal Transport/Draw/Synth/MembraneSynth bersumber docs,
  bukan bedah baris-per-baris file-nya.
- Tidak dibaca: isi file component/source/signal satu per satu, test
  suite, examples, wiki selain yang muncul di search. Bintang/lisensi
  dari halaman org + hasil search, bukan halaman repo langsung.
- Tidak ada instal/clone/eksekusi; semua klaim API dari teks yang terbaca.

## Nilai

**9/10 untuk pipeline kita.** Ini kepingan yang selama ini kurang: musik
dan SFX sintesis tanpa sampel berlisensi, bahasa waktu musikal, satu
daftar event untuk audio+visual, dan render offline deterministik yang
cocok dengan render frame-per-frame CPU kita. Kurang satu poin karena:
jebakan Offline yang sunyi, API berubah antar versi, dan keputusan
memakai library-nya tetap butuh persetujuan instal per paket dari
pengguna — walau konsepnya bisa ditiru sendiri di Web Audio mentah
dengan lisensi MIT sebagai payung.
