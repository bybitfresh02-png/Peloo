# video-transition-techniques.md — Jenis transisi, katalog shot, sinkron audio

Detail file dari `~/memory/topics/video-transition.md`. Extend MASTER.md; MASTER.md menang kalau konflik. Buka saat milih jenis transisi, nyusun katalog shot, atau sinkron audio/dialog.

## Jenis transisi inti

- **Cut**: hard cut 1f di impact frame; jump cut (adegan sama, lompat waktu); cut on action (di tengah gerakan, gerakan lanjut di shot B); cut on look (subjek noleh, mata memimpin); cut on sound (audio hit).
- **Dissolve**: cross-fade 8–16f, mid-point terang; dip to black/white 24–48f total (12–24f out + 12–24f in); non-additive (shot B muncul dari gelap); additive (A+B dijumlah, terang). Jangan dissolve untuk sembunyiin mismatch warna/pose.
- **Wipe**: linear, clock (radial), iris (lingkaran), barn door (dua sisi), shape (mask custom).
- **Match cut**: shape, color, motion, position, sound — yang sama antar shot jadi jembatan. Color/luminance di frame cut harus match (delta ≤5%).
- **Whip pan/tilt/zoom**: kamera gerak cepat searah gerak subjek, cut di tengah blur; whip zoom = zoom cepat + cut.
- **Zoom**: in/out; crash zoom 2–4f; snap zoom 1f; dolly zoom (kamera maju + lensa mundur).
- **Glitch**: slice horizontal, RGB split, pixel sort, data mosh, VHS tracking/wobble. Maks 6f, potong kalau kepanjangan.
- **Flash**: white/color/lightning/explosion/magic, 2–4f. Flash harus dari dalam shot, bukan ditambah dari edit — kalau dari edit, re-shoot.
- **Fade**: to black/white/color; fade through = out + shot baru + in.
- **Iris**: circle, star, keyhole, eye, camera.
- **Morph**: character/object/environment/shape A jadi B. Bukan alat repair pose mismatch.
- **Smash cut**: tenang↔berisik; komedi (setup serius, punchline absurd); horror (tenang, jumpscare).
- **L-cut**: audio shot A lanjut di visual B, 1–12f; buat dialog. **J-cut**: audio B mulai sebelum visual B, 1–12f; buat foreshadowing suara.

## Struktur antar-shot

- Parallel cut: dua adegan beda waktu/lokasi diselang-seling buat ketegangan, interval 2–8 shot. Cross cut: dua adegan berhubungan, konvergensi, 2–6 shot.
- Montage: shot pendek satu tema, 0.5–2 dtk per shot, music-driven.
- Split screen: 2+ shot satu frame (komparasi, parallel, komedi); masuk/keluar slide, wipe, atau cut.
- Overlay: shot B di atas A (flashback, memory, inner thought), opacity 30–70%, blend screen/overlay/soft light.
- Insert (detail tangan/mata/objek, 1–3 dtk), cutaway (reaksi/konteks/komedi), reaction shot — semua transisi cut.
- Establishing: shot lebar lokasi, fade/dissolve. Re-establishing setelah adegan panjang: cut/dissolve.
- Cold open (sebelum title, hook; cut ke title), tag (setelah ending, punchline/teaser), teaser/post-credit (setelah credit, cliffhanger/twist, title "Next time"), intermission (fade ke/dari hitam, title "Intermission", musik interval), recap/previously on (cut/dissolve, title "Previously on"), title card (cut/dissolve antar title), credit (fade), lower third (slide/cut masuk, fade keluar, music sting), subtitle (cut masuk, fade keluar, sync audio, style font/ukuran), HUD (fade/cut, shift, update di impact), typography (blur-in/cut/slide masuk, fade keluar), motion graphic (cut/wipe/slide masuk, fade keluar), still image (cut/dissolve/fade ke hitam; Ken Burns zoom perlahan + dissolve).

## Katalog shot dan transisi bawaannya

- Kamera: tracking/steadicam cut on action; pan/tilt/dolly cut di akhir gerak; crane/aerial dissolve (aerial juga wipe); handheld/POV/OTS/dutch angle cut; zoom lihat di atas.
- Ukuran: close up, extreme close up (mata/mulut), medium (pinggang ke atas), full body, wide, two shot, group shot — cut. Silhouette (backlit) flash/fade; silhouette reveal cut.
- Waktu/gerak: slow motion cut di impact; fast motion, reverse, loop cut; time lapse dissolve/match; freeze frame cut/fade.
- Fokus: split diopter, rack focus, shallow/deep depth — cut.
- Cahaya/suasana: golden hour, blue hour, sepia (flashback), black-and-white (flashback/memory/style) dissolve (B&W juga cut); night fade; rain/water/dust/sparks cut; snow/fog/smoke/shadow dissolve; fire/lightning/explosion/magic flash (magic juga dissolve); portal morph/dissolve; reflection match cut.
- Perubahan antar-shot: color grading, contrast tinggi↔rendah, aspect ratio, frame rate, resolution, letterbox muncul/hilang — cut, kecuali grading dissolve. Split screen muncul/hilang slide/wipe.
- Lapangan: hujan/angin cut on action (hujan juga flash), petir flash, kabut/salju dissolve; indoor/studio cut, outdoor/lokasi asli establishing, green screen match cut; pagi/sore golden hour, siang hard light, malam night, blue hour mood; handheld chaos, steadicam/gimbal smooth, drone establishing, tripod static; lensa wide establishing, normal natural, tele/macro detail, fisheye style.

## Sinkron audio, musik, dialog

- Sound design: whoosh (angin pelan), impact (hit keras di cut), riser (naik sebelum impact), sub drop (bass turun di impact), reverse cymbal (sebelum impact), silence beat (hening sebelum impact).
- Musik: cut on beat, on downbeat (bar 1), on fill, on silence, di drop.
- Dialog: cut on pause, on breath, L-cut, J-cut, overlap dialog (dua suara barengan).
- Cut-on-X lain: movement, color, shape, texture, light, shadow, reflection, symmetry, pattern (semua match cut), rhythm, emotion, thought, memory.

## Prinsip animasi di boundary

Hit-stop 2–4f freeze di impact dengan audio hit di frame sama. Secondary motion delay 3±1f / 2±1f / 2±1f, follow-through, squash-and-stretch 25–40%, arcs (bukan garis lurus), anticipation/wind-up, timing cepat buat aksi lambat buat emosi, spacing ease in/out bukan linear, weight/inersia/gravitasi, drag, overshoot lalu balik, settle dengan bounce kecil, overlapping action, staging, silhouette jelas, exaggeration, solid drawing. Pose-to-pose terstruktur, straight-ahead ekspresif; keyframe, breakdown, in-between, timing chart, exposure sheet. Layer background/midground/foreground dengan parallax beda kecepatan. Camera move harus termotivasi, bukan acak.

## Warna, referensi, sinyal kontrol

- Rec.709 HD, Rec.2020 HDR; HDR10/HLG/Dolby Vision metadata wajib match antar shot, tone mapping konsisten, cek di monitor HDR. Log (S-Log/C-Log/V-Log) convert ke Rec.709 sebelum delivery, jangan campur log dan non-log. LUT sama di semua shot; LUT nggak bisa benerin warna yang salah.
- Stabilisasi di boundary, jangan over-stabilize; gate micro-shake dan drift ada di dokumen utama.
- Reference freeze slot 01–07 sebelum render: identity, wardrobe, prop, environment, first-frame anchor, camera grammar, look bible. Slot kosong = drift. Hash SHA-256.
- Control signals: pose/depth/mask kuat; flow/motion bucket medium. Signal beats text.
- Input defense: strip metadata, scan injection, cross-check reference vs brief vs invariant, tolak burned-in text/watermark/logo, hash SHA-256.
- Negative stack 3–6 paling penting per shot, tiap negatif dipasangkan positif konkret, sisanya biarin natural; over-constraining = output kaku. Di bawah compression fallback: maks 4 baris negatif, drop dari bawah, jangan drop invariant lock, action chain, physics primary, camera chain (kalau static), secondary ke primary three.
