# Modul 9–11 — Kamera, audio, cerita

Detail terverifikasi 2026-12-14: angka shot/editing/komposisi, resep audio, beat cerita, dan shot list. Aturan inti ada di `detail-pendalaman-modul-9-16.md`. Audio lab ini diaudit dengan angka dan belum didengar manusia pada 2026-12-14.

## Shot grammar & FOV/dolly-zoom
- Lab `practice/kamera-shot-fov.html`, audit `exporter/audit-shotfov.mjs` 8/8. Rumus terkunci: vfov full-frame = 2·atan(12/f) → 24mm 53,1°, 50mm 27,0°, 85mm 16,1°, 135mm 10,2°. Jarak untuk fraksi frame target: d = tinggiSubjek/(2·frac·tan(atan(12/f))) = tinggi·f/(24·frac). Terukur via proyeksi NDC cocok target ±0,01: wide frac 0,42 (wajah 6%), medium 0,72, close 1,54, ECU 3,07 (wajah 47% frame).
- Dolly-zoom terbukti angka: subjek sama 0,789 vs 0,799, tetapi pintu latar 6 m di belakang membesar 0,161→0,342 lebar frame (2,12×) saat 24mm/2,15 m diganti 85mm/7,62 m. Jadi focal panjang = kompresi latar menekan subjek; focal pendek dekat = ruang menganga, subjek terisolasi. Untuk horor: wide 24mm untuk kesepian/ruang mengancam, ECU 135mm untuk wajah tak wajar, dolly-zoom saat kesadaran tokoh berubah.
- Jebakan: figur tanpa fitur wajah terbaca membelakangi kamera di semua shot — mata/rongga gelap + garis rambut wajib walau lab kamera. Kelemahan: manekin boneka, dinding polos terang.

## Ritme cut, J/L cut, match cut, kontinuitas
- Lab `practice/kamera-editing.html`, audit `exporter/audit-editing.mjs` 9/9. Editing dimodelkan sebagai data: SHOTS[] (t0/t1, focal, kamera, figZ) + AUDIO[] interval sumber; render(t) deterministik memilih shot dari t. Ritme akselerasi horor terbukti angka: durasi 4,0→2,5→2,5→1,5→1,0→0,7→0,5 dtk (ASL 1,81), shot terpendek = klimaks/punch ending, bukan di tengah.
- J-cut: audio shot berikut masuk 0,6 dtk SEBELUM cut gambar (lonceng lift 3,4 vs cut 4,0) = antisipasi; L-cut: audio bertahan 0,8 dtk SESUDAH cut (napas 4,0–7,3 vs cut 6,5) = emosi tertinggal. Rentang kerja 0,4–1,0 dtk; di bawah 0,3 tak terasa, di atas 1,2 membingungkan sumber suara.
- Match cut close 85mm→ECU 135mm: geser NDC kepala melintasi cut hanya 0,081 (<0,15) walau skala berubah — kunci di posisi layar, bukan posisi dunia. Kontinuitas terukur: arah gerak layar konsisten (NDC x −0,232→−0,023), semua kamera x≥0 (aturan 180° satu sisi sumbu), properti tas tetap x lokal +0,38.
- Jebakan: kamera close di belakang figur (z lebih besar dari figur yang menghadap −z) = punggung/kepala belakang memenuhi frame; reaksi wajah butuh kamera di depan figur (antara figur dan lift, z<figZ) tetap x≥0 agar 180° utuh. ECU 135mm jarak <0,6 m = kamera di dalam kepala; jarak kerja close ±1,55 m, ECU ±2,05 m untuk figur di z=−3,4. Kelemahan: manekin mata bola hitam, shot pintu figur di luar frame.

## Komposisi negatif & gerakan kamera
- Lab `practice/kamera-komposisi-gerak.html` (8 mode×3 dtk), audit `exporter/audit-komposisi.mjs` 11/11, grid `komposisi-grid.png` dilihat, 1 putaran kalibrasi.
- **Komposisi terukur NDC kepala**: sepertiga (−0,342; 0,273) ≈ titik (−1/3;+1/3) dengan kamera+look digeser +0,40 m dari subjek (geser +0,62 = −0,53 terlalu tepi); ruang negatif horor kepala x=−0,458, tinggi subjek 0,44 frame, kosong arah tatapan 72,9% lebar frame menuju pintu lift = tempat ancaman; versi salah kepala x=+0,615 menempel tepi arah tatapan. Aturan: ruang kosong selalu di DEPAN tatapan/gerak (look/lead room), subjek kecil+kosong besar = kesepian/ancaman, dan langgar hanya sengaja untuk rasa terjebak.
- **Gerakan**: pan = kamera diam yaw −0,42→+0,30 rad ease smoothstep, latar bergeser 1,28 NDC; tracking menyamping 2,2 m = paralaks foreground 0,747 vs latar 0,392 NDC (1,9×) — hanya tracking/dolly yang memberi paralaks, pan/zoom tidak; handheld = noise hash 1D halus deterministik (interpolasi smoothstep antar titik hash), amplitudo posisi 1,2 cm + look ±0,035, RMS 0,038 NDC (di atas 0,05 terbaca gempa, di bawah 0,002 tak terasa), seek ulang identik; push-in 85mm jarak 3,4→2,05 m/3 dtk wajah membesar 1,65× tanpa cut = ketegangan merayap. Semua gerakan ease smoothstep u²(3−2u), jangan linear (mulai/berhenti menghentak).
- Kelemahan jujur: figur manekin gelap mata bola, tiang bingkai kiri keluar frame (yang terbaca tepi kanan), dinding polos.


## Ambience berlapis deterministik
- Lab `practice/suara-ambience-lift.py` (numpy, seed tetap) → `suara-ambience-lift.wav` 12 dtk stereo 48 kHz, audit 9/9. Lima lapisan dinormalisasi RMS per lapisan SEBELUM dicampur: room tone cokelat −38 (seed beda L/R), dengung 50/100/150/200/300 Hz −31 + AM 0,23 Hz, desis ventilasi bandpass kasar −41 (napas 0,11 Hz, R digeser 613 sampel), derit kabel 3 chirp turun 720→390 Hz + FM gesek 23 Hz −32,5, lonceng jauh partial tak harmonis 880/1318/1760/2637/3520 decay tau 0,9–0,13 −38.
- **Level ambience**: skala akhir ke RMS mono −31 dBFS (≈ −29,3 LUFS terukur ffmpeg loudnorm, true peak −14,6) — ambience horor duduk ±13 LU di bawah target narator −16 LUFS, bukan dinormalisasi ke puncak. Putaran 1 menormalisasi puncak −6 dBFS menghasilkan −20,2 LUFS (terlalu keras, peristiwa tenggelam +2,6 dB); peristiwa harus terangkat ≥6 dB dari segmen sepi agar terbaca sebagai kejadian, bukan tekstur.
- Spektrum terverifikasi: energi 40–160 Hz 58% (hum dominan), 2–8 kHz 0,6% (desis hadir tapi tak mendesis), korelasi stereo 0,84 (lebar tapi koheren). Fade 0,4/0,8 dtk anti-klik.
- Kelemahan lab: derit chirp murni bisa terbaca siulan.

## Ducking sidechain + LUFS
- Lab `practice/suara-ducking.py` → `suara-ducking-mix.wav` 12 dtk, audit 10/10. Narator nyata di atas ambience di atas: envelope RMS blok 5 ms (attack 10/release 280 ms), ambang −38 dBFS, duck penuh −9 dB pada −20, lookahead 120 ms, gain dihaluskan attack 120/release 300 ms.
- **Jebakan**: envelope dalam domain dB melompat dari sunyi (−90) puluhan dB per blok → langkah gain 3,9 dB/5 ms (pumping) walau envelope sudah di-attack/release. Haluskan kurva gain itu sendiri; attack gain 120 ms + lookahead 120 ms memberi langkah maks 0,265 dB/5 ms, duck rata-rata saat bicara −8,4 dB, pulih −0,34 dB dalam 0,5 dtk pasca-narator.
- **Master dua tahap**: ukur premaster dengan ffmpeg loudnorm (−19,62 LUFS), gain linear ke −16, lalu limiter lookahead (rolling-max 5 ms + smoothing 2 ms) plafon −1,5 dBFS → akhir −16,04 LUFS, TP −1,46 dBTP, reduksi limiter maks hanya 1,5 dB. Jangan pakai loudnorm dynamic sebagai master (mengubah dinamika); pakai sebagai alat ukur saja.
- SNR narator:ambience-terduck 17,0 dB (tanpa duck ±8,6) — ambience tetap terasa di jeda (intro 0 dB duck), tenggelam sopan saat bicara. LRA 6,8.
- Kelemahan lab: narator contoh bukan horor, duck broadband (belum frequency-selective).

## DSP bisik horor
- Lab `practice/suara-bisik.py` → `suara-bisik.wav` 12 dtk, audit 8/8. Resep: noise-vocoder 20 pita log 250–9000 Hz — envelope Hilbert per pita (lowpass 30 Hz) dari suara asli dikalikan noise terfilter pita sama; shelf sibilan +0,7 di atas 4 kHz; napas noise 500–2500 Hz mengikuti envelope global 6 Hz; reverb comb×4/allpass×2 pendek (ruang lift, wet 0,22); pan lambat ±0,25 @0,07 Hz; ambience duck kasar −6 dB.
- **Bukti bisik, bukan sekadar pelan**: periodisitas F0 (autokorelasi lag 70–300 Hz, persentil-90 frame 40 ms) 0,825 → 0,287; centroid spektral 1814 → 3343 Hz; korelasi envelope pita 900–1800 Hz vs asli 0,828 (artikulasi terjaga). RMS bisik −20 dBFS, mix −21,8 LUFS/TP −0,78 — bisik memang duduk ±6 LU di bawah narator normal, jangan dinormalisasi ke −16 atau efek intimnya hilang; naikkan hanya ambience-duck bila tertutup.
- Jebakan ukur: autokorelasi jendela 2 dtk penuh mengencerkan periodisitas (asli terbaca 0,167) karena jeda/konsonan — ukur per frame 40 ms dan ambil persentil tinggi. Loop comb/allpass Python murni lambat (puluhan detik untuk 12 dtk stereo-mono); untuk film 60 dtk vektorkan dengan lfilter atau turunkan ke float32 numba-free chunk.
- Kelemahan lab: intelligibility belum diuji pendengar, vokal bisa terbaca desis seragam.

## Musik generatif horor
- Lab `practice/suara-musik-generatif.py` → `suara-musik-generatif.wav` 16 dtk, audit 9/9, −21,7 LUFS, TP −4,67, LRA 4,7. Resep 4 lapis: drone tritone D2–Ab2 (+D3/A3, saw detune ±6 sen ×3 → lowpass 420 Hz, napas 0,09 Hz); denyut sub 58→44 Hz pitch-drop, interval 0,988→0,660 dtk (60→91 bpm, 19 denyut) gain naik; pluck Karplus-Strong (buffer noise, `0,996·rata-rata 2 sampel`, decay tambahan exp τ1,4) nada D minor + ♭2 Eb sparse makin rapat, pan bergantian; shimmer cluster Eb6/E6/Ab6 tremolo tak sinkron masuk setelah 6 dtk. Eskalasi global 0,7→1,2: RMS 4 dtk awal −27,4 → akhir −23,4 dB.
- **Jebakan true-peak**: saturasi tanh(1,8x) + saw aliasing membuat true-peak +4,5 dB di atas puncak sampel (−3 sampel → TP +1,48!). Targetkan puncak sampel −9 dBFS untuk bed musik, atau lowpass/oversample-limiter sesudah saturasi. Musik bed −21,7 LUFS duduk ±6 LU di bawah narator −16 sebelum ducking — pas; jangan master musik ke −16.
- **Jebakan audit komponen**: mengukur nada pluck/tritone dari mix gagal (drone D3 menutupi pluck D4, puncak FFT terbaca oktaf/harmonik ke-2 590 Hz) — audit komponen murni sebelum mix untuk pitch, mix hanya untuk level/eskalasi/stereo. Karplus-Strong harmonik ke-2 bisa lebih kuat dari fundamental; uji energi pita fundamental vs tetangga, bukan puncak FFT.
- Kelemahan lab: drone saw bisa terbaca synth murah, pluck KS generik.

## Prosodi TTS & sinkron suara-gambar
- Lab `practice/suara-prosodi-sinkron.py` → `suara-prosodi-sinkron.wav` + cue sheet `suara-prosodi-cue.json`, audit 8/8. Narator nyata 9,16 dtk terdeteksi 3 frasa (VAD frame 10 ms, ambang 4× persentil-20 RMS, gabung celah <250 ms, buang segmen <150 ms), jeda asli 0,45/0,33 dtk, F0 median per frasa 112,7/119,7/98,6 Hz (autokorelasi frame 40 ms hop 20 ms, 70–300 Hz, ambang korelasi 0,35) — penurunan F0 frasa akhir (final lowering) terbaca jelas, tanda prosodi kalimat utuh.
- **Resep sinkron**: jangan stretch suara; edit jeda saja. Potong frasa asli (+fade cos 30 ms anti-klik), tempel awal frasa ke beat visual yang dikuantisasi ke grid frame 30 fps (`round(t*30)/30`), jeda antar-frasa minimal 0,45 dtk. Verifikasi dengan deteksi onset ulang dari file keluar: galat maks 20 ms (<1 frame 33 ms). Cue sheet JSON memuat beat/frame/durasi/F0 per frasa untuk dipakai renderer (trigger visual per frame persis).
- Kelemahan lab: VAD bisa salah potong pada narator berdesis/berbisik, F0 median kasar (tanpa koreksi oktaf).


## Struktur horor 60 detik & naskah narator
- Lab `practice/cerita-struktur.py` → `cerita-ketukan-ketiga.md` + `.json` (8 beat sebagai data, audit struktur 12/12). Cerita baru satu lokasi/satu tokoh+satu sosok untuk bahan capstone, bukan mengubah Lift Terakhir.
- **Resep beat 60 dtk terverifikasi angka**: hook 0–5 (intensitas 6, aturan misteri langsung), setup 5–13 (3), aturan 13–21 (4), eskalasi-1 21–30 (6), tenang palsu 30–38 (3, dip ≥3), eskalasi-2 38–47 (8), klimaks 47–54 (10), twist 54–60 (9). Klimaks bukan di detik terakhir — twist sesudahnya yang diingat penonton; tenang palsu wajib sebelum klimaks agar lonjakan terasa.
- **Twist = aturan awal berubah**: hook menanam "selalu tiga ketukan", ending "sejak itu selalu empat" — twist mengubah aturan yang diajarkan ke penonton, bukan sekadar jumpscare. Bookend shot akhir = shot hook (wide sama) membuat perubahan terbaca.
- **Anggaran narator**: 106 kata/60 dtk = 1,77 kata/dtk termasuk jeda horor; rentang kerja 105–140 kata, tiap beat ≤2,6 kata/dtk agar tidak menabrak visual. Dialog hemat: nol dialog tokoh, semua narator + suara diegetik (ketukan) yang berpindah tempat = eskalasi tanpa CGI.
- Kelemahan lab: intensitas skor subjektif penulis; motif "sosok menghadap dinding" mirip Lift Terakhir dan perlu dibedakan bila dipakai lagi.

## Kompresi 30 detik & dialog hemat
- Lab `practice/cerita-30detik.py` → `cerita-ketukan-ketiga-30s.md/.json`, audit 13/13. Kompresi 60→30 dtk BUKAN potong rata: 8 beat → 6 lewat dua penggabungan (setup+aturan, eskalasi-2+klimaks), hook dipercepat 5→3 dtk intensitas 6→7, tenang-palsu dipersingkat 8→4 dtk tapi dip ≥3 dipertahankan, twist+bookend utuh. Yang dibuang dicatat eksplisit (latar pindah, kalimat puitis, detail selimut) — info latar selalu kalah dari aturan+twist.
- **Anggaran kata 30 dtk**: narator 45 kata (1,50/dtk termasuk jeda; rentang 45–70), laju per beat ≤2,6 kata/dtk mengikat paling keras di hook pendek (9 kata/3 dtk = 3,0 gagal audit; hook 3 dtk muat maks 7 kata). Tulis hook dulu dengan hitungan kata, bukan rasa.
- **Dialog hemat**: tepat 1 kalimat tokoh 3 kata ("Cuma pipa air.") dan hanya di tenang-palsu — satu-satunya dialog adalah momen tokoh meremehkan ancaman, sehingga dialog berfungsi sebagai bendera "ia salah" sebelum klimaks. Dialog di tempat lain akan mencuri kerja narator/suara diegetik.
- Kelemahan lab: laju kata masih asumsi sebelum dibacakan TTS; penggabungan eskalasi-2+klimaks berisiko sosok tak sempat terbaca.

## Storyboard panel & shot list terukur
- Lab `practice/cerita-shotlist.py` → `cerita-shotlist.md/.json`, audit 14/14. Beat 60 dtk dipecah 18 shot (ASL 3,33 dtk, tiap shot ≥2 dtk agar terbaca di render stylized CPU), tiap shot data: panel visual, lensa, fraksi frame subjek, gerak, NDC kepala, sisi kamera, arah tatapan, audio cue.
- **Shot list = kontrak terukur, bukan daftar keinginan**: bookend panel 1=18 identik lensa/fraksi/NDC/gerak (24mm/0,42), match cut ECU wajah→lemari geser NDC 0,094 (<0,15), semua kamera x≥0 + tatapan selalu ke kanan (aturan 180°+eyeline konsisten), lensa rata-rata menyempit 40mm (hook+setup) → 88mm (eskalasi-2+klimaks) dengan bookend wide dikecualikan dari rata-rata, fraksi frame klimaks >3× hook, J/L cut tercatat ≥3, durasi shot per beat = durasi beat persis.
- Info latar dipindah ke visual (foto keluarga/kalender panel 4) agar narator hemat; insert benda (gagang, celah pintu, jam 03:13) membawa aturan/eskalasi tanpa wajah — murah dirender dan lebih horor daripada sosok.
- Kelemahan lab: panel masih teks (belum gambar storyboard), NDC rencana belum dibuktikan render, dan naskah belum dibacakan TTS pada 2026-12-14.

## Audit gabungan kamera, audio, cerita

`exporter/audit-modul9.mjs`, `practice/suara-audit-modul10.py`, dan `practice/cerita-audit-modul11.py` menjalankan audit/lab anak berurutan (satu Chromium pada satu waktu), mem-parse baris `AUDIT a/b` terakhir tiap anak, dan gagal bila ada anak gagal atau tanpa hasil.
