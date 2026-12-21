# prompt-json-video-ai.md — Logika prompt JSON video AI, smooth & natural

Dibuat 2026-12-20 atas perintah Juant: riset internet/GitHub/buku, serap, terapkan permanen.
Syarat mutlak Juant: prompt wajib super detail, minimal berbaris-baris, format JSON.

## Sumber riset
- GitHub jr-mccoy/prompt-agent-engineering — VIDEO_GENERATION_GUIDE.md (7 elemen inti, JSON prompting, character bible, frame conditioning)
- GitHub context-notation/video-notation-schema — skema JSON: metadata, characters, global_style, scenes, annotations, reusable assets, transition management
- Kumpulan prompt video di GitHub (repo awesome-video-prompts dan sejenisnya) — anatomi prompt, resep, failure modes
- Panduan prompt video dari artikel komunitas — formula 6 elemen, timestamp beats [00-05s], baris audio native, reference binding
- Panduan prompt model video open-weight — entity+scene+motion(amplitude+speed+effect)+aesthetic+stylization, 80-120 kata per prompt generator, klip <=5 detik paling stabil
- POV guides (ArtArch, LzyPrompt, EditLogic) — perspective lock, visible body range, hand rules, motion signature
- 12 Principles of Animation (Thomas & Johnston / Williams) — timing/spacing, slow in/out, arcs, anticipation, follow-through, secondary action, staging
- Cinematography camera movement guides — motivated movement, start/end still frame, ease in/out pan-tilt, 24fps shutter 1/50 motion blur alami

## Hukum utama (tidak boleh dilanggar)
1. Satu shot = satu aksi utama + satu gerakan kamera. Motion stacking = anatomi meleleh.
2. Gerakan ditulis konkret: bagian tubuh + amplitudo + kecepatan + arah + easing. Kata sifat abstrak ("cinematic movement") tidak menggerakkan apa-apa.
3. Setiap gerakan punya start state dan end state yang jelas, mulai dan selesai dari frame yang tenang (hold), ease-in dan ease-out, tidak pernah linear kecuali loop terus-menerus.
4. Urutan prompt generator: subject/entity lock -> action -> camera trajectory -> environment -> lighting -> style -> audio -> constraints. 80-300 kata per shot, di atas itu model kehilangan prioritas.
5. Kontinuitas: deskripsi subjek/prop/lokasi/cahaya diulang VERBATIM antar shot (character bible). Ganti satu kata = ganti identitas.
6. Timestamp beats per shot [00-05s] untuk model multi-shot/native audio. Dialogue pendek, selesai sebelum cut, format says: "..." + no subtitles.
7. Audio ditulis 3 lapis: dialogue, SFX, ambient. Tanpa ambient tertulis, model mengarang musik/suara sendiri.
8. Negative prompt pendek dan konkret. Dinding negative panjang kalah dari invariant fisik positif yang jelas.

## Logika gerakan smooth & natural
- Tiga lapis gerak selalu jalan: primary (aksi utama), secondary (reaksi pendukung: bayangan, daun, pakaian), ambient (kehidupan latar: angin, partikel, cahaya). Flat = cuma satu yang gerak.
- Timing & spacing: jarak antar pose menentukan kecepatan. Rapat di awal/akhir = ease, renggang di tengah = cepat. Gerak konstan = robot.
- Arcs: semua gerak alami melengkung, bukan garis lurus. Kepala menoleh sambil sedikit menunduk, tangan berayun dalam busur.
- Anticipation: gerak lawan kecil sebelum aksi utama (berhenti sepersekian detik sebelum lari, jongkok sebelum lompat).
- Follow-through & overlapping: bagian lepas (daun, pakaian, rambut, debu) terus bergerak dan berhenti belakangan, tidak serentak.
- Secondary action mendukung primary, tidak mencuri perhatian.
- Staging: satu ide terbaca per shot, siluet/komposisi jelas, mata diarahkan kamera.
- Kecepatan rotasi kamera tinggi = distorsi anatomi. Pan/tilt pelan, ease di kedua ujung.
- Motion blur alami: 24fps, shutter 1/50 (180 derajat). Tulis sebagai rasa, bukan angka teknis berlebihan.
- Parallax: foreground bergerak lebih cepat dari background. Pisahkan lapisan fg/mg/bg dalam prompt supaya kedalaman terbaca dan kamera tidak terasa drone.

## Logika POV mata manusia
1. Perspective lock di kata pertama: "First-person POV shot, eye-level, natural head sway". Satu mount saja per prompt, jangan campur head-mounted + chest-mounted.
2. Visible body range ditulis eksplisit: bagian badan apa yang boleh kelihatan (tangan, lengan bawah, celana, kaki) dan yang tidak pernah kelihatan (wajah, badan utuh, orang ketiga). Ulangi lock di akhir prompt.
3. Aksi ditulis dari sisi pemakai kamera: "the right hand holds...", "the view tilts down to...", bukan menyebut profesinya sebagai subjek ("the child walks" mengundang shot orang ketiga; yang aman: tangan/kaki/view yang bergerak).
4. Motion signature tubuh: jalan = rhythmic walking bob kecil + head sway halus; lari = bob lebih besar tapi tetap stabil; diam = napas halus. Tanpa cue tubuh, kamera terasa drone melayang.
5. Hand rules: sebut tangan mana mengerjakan apa; satu tangan sibuk, satu tangan diam/berayun sederhana; beri pakaian/penanda (lengan baju, celana, sandal) supaya tangan terbaca milik badan; objek di tangan sederhana; tangan terjangkar di bagian bawah frame, tidak melayang di tengah.
6. Target mata: ada satu target depan yang membesar saat didekati (pohon, rumah, pintu). Endpoint jelas: clip selesai dalam keadaan terukur, tetap POV, tanpa cut ke orang ketiga.
7. Dunia bereaksi ke kamera memperkuat POV: suara memanggil dari depan, orang menatap lensa, angin menerpa.

## Struktur JSON wajib (super detail, berbaris-baris)
- metadata: title, concept, emotional_arc, format, generator target
- global_style: visual, color grade per era, film texture, lighting, nature motion, sound design
- continuity_lock: lokasi, arah, matahari, landmark, outfit, prop, tinggi kamera, tangan, batas badan — diulang verbatim ke tiap shot
- motion_system: hierarki primary/secondary/ambient, easing rules, arcs, anticipation, follow-through, parallax layers
- pov_system: perspective lock, visible range, mount, motion signature, hand rules, endpoint rule
- shots[]: tiap shot berisi purpose, emotion, start_state, end_state, timeline_beats per detik (visual/camera/audio), camera (pov, height start/end, trajectory vector, speed, easing, lens, focus, framing), subject (hands left/right jobs, body visible, action with amplitude+speed), environment (fg/mg/bg, trees, wind direction+strength, ground, sky, particles), lighting_color, physics (wind, gravity cues, cloth/leaf follow-through), audio_layers (dialogue/sfx/ambient with timing), transition_in/out, prompt_final (80-300 kata, urutan baku), negative_prompt, failure_prevention, qc_checklist
- annotations: catatan produksi, urutan generate, stitch notes, variabel tunggal per iterasi

## QC sebelum generate
- Satu aksi utama? Satu gerakan kamera? Start/end state jelas?
- Amplitudo + kecepatan + easing tertulis untuk tiap gerakan?
- POV lock di awal dan akhir? Visible range eksplisit?
- Tangan: kiri/kanan jelas, satu sibuk satu sederhana, terjangkar bawah frame?
- Kontinuitas verbatim antar shot? Prop tidak hilang?
- Audio 3 lapis? Dialogue selesai sebelum cut?
- Prompt final 80-300 kata, urutan subject-action-camera-environment-lighting-style-audio-constraints?
- Iterasi: ubah SATU variabel per generate ulang.
