# video-transition.md — Transisi video: prinsip, boundary, gate

Detail file extend MASTER.md; MASTER.md menang kalau konflik. Dokumen ini pegangan intinya: prinsip memilih transisi, kontrak antar-shot, cara menemukan frame impact, dan gate numerik sebelum commit. Katalog jenis, resep per genre/situasi, dan software/platform/workflow ada di detail file di bawah — buka yang relevan sebelum kerja, jangan eksekusi dari ingatan.

## Prinsip

- Transisi itu jahitan, bukan hiasan. Satu ide per transisi. Cut yang bener = cut yang nggak keliatan.
- Ikut beat, bukan durasi. Frame impact dulu, transisi belakangan.
- Kontinuitas arah gerak dan warna antar shot di frame cut (gate angkanya di bawah).
- Audio separuh transisi: impact audio barengan impact visual. HUD cut bareng frame-nya, update di frame impact.
- Semua dari footage asli. Boundary gagal = re-shoot shot A atau B — bukan repair prompt, bukan morph, bukan dissolve buat menyembunyikan mismatch.
- Kalau ragu, cut.

Tempo mengikuti emosi: cut cepat = adrenalin, dissolve = refleksi, fade = akhir bab/ending, smash cut = shock, match cut = elegan/menghubungkan. Pilihan khas per genre, format, dan situasi ada di `video-transition-cases.md`; definisi tiap jenis (cut, dissolve, wipe, match, whip, zoom, glitch, flash, fade, iris, morph, smash, L/J-cut) dan durasi frame-nya ada di `video-transition-techniques.md`.

## Rencana sequence dan kontrak boundary

- Sequence plan dulu sebelum render. Shot list per shot: durasi, beat, boundary contract, budget %, tension curve 1–10 dengan satu apex, pacing, audio arc, budget envelope. Durasi patokan per proyek ada di `video-transition-cases.md`.
- Boundary contract untuk shot N+1 dibuat sebelum shot N render. Change = re-plan downstream. Fail = re-shoot A atau B.
- First frame shot N+1 = last frame shot N: pose akhir N = pose awal N+1, delta ≤2%. Simpan last frame N sebagai anchor dan cek visual pose, warna, ekspresi; mismatch = re-shoot.
- Motion di boundary: velocity delta ≤10%, azimuth delta ≤15°. Gagal = re-shoot, jangan cut paksa.
- Audio contract: bed continuity dan impact barengan visual (gate angkanya di bawah). Fail = re-shoot A atau B, bukan repair prompt.
- State semua entity dilacak termasuk di luar frame; entity keluar frame bukan berarti state berhenti. Unrendered transition = Critical.
- Reference freeze, control signals, negative stack, dan input defense sebelum render: lihat `video-transition-techniques.md`.

## Frame impact checker

- Impact = frame pertama kilatan, bukan puncaknya. Hasil otomatis cuma kandidat — selalu verifikasi visual pakai contact sheet dan pair frame sebelum/sesudah impact sebelum timing dipakai, apalagi buat HUD. Manual frames = ground truth.
- Jangan ambil timing dari rencana adegan. Seek pakai `select=eq(n,N)`, bukan `-ss`. Fps dan jumlah frame dari ffprobe, jangan hardcode fps. Deteksi di scale 320×180, baca semua frame asli tanpa resample fps.
- Fitur: luma, delta_luma, spark, white, purple, red, diff. Score berbobot delta_luma 1.0, spark 1.5, white 1.5, purple 1.0, red 1.0; normalisasi median/MAD, threshold 2.5 sigma, `find_peaks` height=2.5 distance=ceil(0.3×fps).
- Onset dicari dengan backtrack sampai score <0.5 sigma; onset = steepest-rise (turunan score terbesar). Jangan gabung dua impact jadi satu.
- Validasi tercatat: 9/9 hit manual ditemukan, 7 OK (selisih ≤1f), 2 CHECK (selisih 2f), 0 missed, 32 kandidat ekstra dibuang sesudah verifikasi visual.

## Gate numerik

Semua gate diukur, bukan diklaim; tiap gate keluar sebagai value/threshold/margin/confidence.

- Frame: total frame = durasi × fps; nggak ada frame dobel, hilang, hitam, atau putih tak sengaja di boundary.
- Warna: luminance dan color temp delta ≤5%, luminance flicker <3%. Fix color grade, jangan tambah dissolve.
- Kamera: drift <2px, micro-shake 1±0.3px selama 2f. Fix stabilisasi, jangan crop atau tambah shake.
- Kemiripan: SSIM ≥0.85 frame-to-frame, ≥0.90 terhadap committed shot; first-frame PSNR ≥28 dB; flow ±30% tanpa spike >2× median, flow dot ≥0.7; landmark <2% tinggi badan, contact tepat 1 frame, overlap ≤1px.
- Audio: impact audio dalam ±1 frame dari impact visual, LUFS antar shot ±2 dB, peak/true peak ≤−0.5 dB, master −3 s/d −12 LUFS (target per platform di `video-transition-platforms-edge.md`). Reproducibility: LUFS ±1 dB, waveform cross-correlation ≥0.85.
- Glitch maks 6f, potong kalau kepanjangan. Flash harus berasal dari dalam shot; flash dari edit = re-shoot.
- Pitfall yang dicek eksplisit: cut di tengah gerakan yang nggak lanjut di shot B, dissolve di impact, match cut meleset, audio telat, HUD off-by-one. Testing bertahap: 1 shot → 1 sequence → full → platform.
- QC sign-off sebelum COMMIT dan sebelum delivery: frame per frame, kontinuitas, audio, HUD, impact.

Edge case lain (pose/motion/color mismatch, aspect/resolution/fps/color space, sync subtitle/credit/VO/music/SFX/ambience, masking/phase/noise/reverb, banding/artifact/aliasing) beserta fix-nya ada di `video-transition-platforms-edge.md`.

## Budget, escalation, keputusan commit

- Unit budget: repair = 1, engine switch = 2, re-roll = 1 + downstream re-shoot. 80% budget = L2 escalation, 100% = L3 stop. Cheaper path menang kalau gain <5%; bandingkan cost per second, jangan optimasi berlebihan.
- Escalation: L0 agent alone, L1 commit + report sesudahnya, L2 butuh keputusan sebelum lanjut, L3 stop menunggu. Escalation bukan failure.
- Confidence: <0.7 = escalate, bukan dipaksa; 0.7–0.85 = L1; ≥0.85 = L0.
- COMMIT: zero Critical, ≤2 Major, semua numeric gate lolos, confidence ≥0.7, state matched, boundary passed, audio passed.
- REPAIR: any Critical, ≥3 Major, atau any gate gagal. Maks 3 iterasi per engine; tiap repair mulai dari last COMMIT snapshot, 1 rollback per repair, crash mid-repair = rollback, never partial commit.
- RE-ROLL: masalah struktural. 2 engine switch gagal = L3. Re-verify semua gate sesudah engine switch.
- Jangan average physics + identity + motion + audio jadi satu skor. Dua opsi Pareto-optimal = L2 escalate dengan dua opsi + trade-off satu baris; pilihan user masuk pattern library.

Workflow produksi lengkap (urutan eksekusi, pilot SHOT-01 sebelum batch, verifiers A/B/C/D, determinism/commit record, trace, post-mortem, pattern library, package delivery) ada di `video-transition-platforms-edge.md`.

## Detail Files

- `~/memory/topics/video-transition-techniques.md` — katalog jenis transisi inti dan durasi frame-nya, struktur antar-shot (parallel/cross cut, montage, split, overlay, insert/cutaway/reaction, establishing, cold open/tag/teaser/intermission/recap/title/credit/lower third/subtitle/HUD/typography), katalog shot dan transisi bawaannya, sinkron audio/musik/dialog, prinsip animasi di boundary, warna/HDR/log/LUT, reference freeze, control signals, negative stack. Buka saat milih jenis transisi, nyusun shot, atau sinkron audio.
- `~/memory/topics/video-transition-cases.md` — resep transisi per genre, format, dan situasi, plus durasi shot per proyek dan audio arc. Buka saat genre/format/situasi spesifik menentukan pilihan transisi.
- `~/memory/topics/video-transition-platforms-edge.md` — shortcut software (Premiere, DaVinci, Final Cut, After Effects, CapCut, Blender), spec platform (YouTube, TikTok, Reels, X, broadcast, cinema), edge case QC dan fix-nya, workflow produksi/commit/delivery. Buka saat delivery per platform, kerja di software tertentu, edge case QC, atau menjalankan workflow produksi.
