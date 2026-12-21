# Motion typography — workflow

Workflow produksi motion typography: prinsip, pipeline, timing, dan gerbang QC. Resep teknik, pola kasus, dan spec platform ada di file detail di bawah. File ini memperluas MASTER.md; MASTER.md menang kalau konflik. Untuk implementasi kode (canvas/DOM/GSAP), buka `motion-typography-code.md`.

## Prinsip

- Type adalah objek fisik: punya massa, berat, inersia. Geraknya mengikuti itu, bukan melayang tanpa sebab.
- Fade untuk amatir. Reveal pakai gerak (mask, stagger, blur-in, drop), fade hanya pendukung.
- Rhythm over speed. Satu ide per beat.
- Mata memimpin kata: gerak mengarahkan mata ke kata berikutnya sebelum kata itu muncul.
- Negative space adalah peserta, bukan sisa frame.
- Suara adalah separuh motion. Timing visual tanpa audio belum selesai.
- Transisi itu jahitan, bukan hiasan. Cut yang bener adalah cut yang nggak keliatan.
- Ragu = cut. Build adalah komunikasi. Semua timing diambil dari footage/audio asli, bukan ditebak.

## Pipeline

1. **Brief** — teks, mood, durasi, platform, audio.
2. **Storyboard** — per beat, per kata, per gerak.
3. **Type selection** — font, weight, variable axis.
4. **Timing chart** — per beat, per frame.
5. **Build** — HTML/CSS/JS, After Effects, atau Three.js.
6. **Render** — video atau web.
7. **QC** — frame per frame (checklist di bawah).
8. **Iterate** — feedback, revisi, re-render.
9. **Delivery** — platform, format, metadata.

## Timing

- 1 beat = 1 gerak; 1 bar = 4 beat. Patokan tempo 120 BPM = 0,5 dtk per beat.
- Stagger 0,02–0,05 dtk per huruf. Di bawah 0,01 kerasa acak; di atas 0,1 kerasa lambat. Yang diatur delay antar unit, bukan durasi unitnya.
- Hold 0,5–2 dtk per kata supaya sempat dibaca.
- Ease masuk `power3.out`, keluar `power2.in`. Linear ease hanya untuk loop seperti spinner; marquee pun pakai speed curve. CustomEase untuk personality curve.
- Audio sync: impact frame = audio hit ±1 frame; whoosh peak ±2 frame; silence beat tepat ±0. Audio gate diukur, bukan dikira; target LUFS delivery mengikuti platform (YouTube/TikTok/Reels −14, X −16, broadcast −23; spec lengkap di file detail platform).

## Type selection

- Sans serif modern/bersih; serif klasik/editorial; display ekspresif untuk judul; monospace teknis/kode.
- Variable font: axis weight, width, slant, optical size bisa di-animate (resep di file teknik).
- Pair cukup satu display + satu body.
- Ukuran: body ±12pt, display 24–72pt. Line height body 1,4–1,6, display 0,9–1,1. Letter spacing body 0, display −0,02em.

## Teknik (indeks)

Kinetic type per-huruf/per-kata, mask reveal, variable axis, split-flap, glitch, counter/odometer, blur-in, perspective tilt, letter drop (physics), marquee speed curve, kinetic mask, SVG text path, scroll-driven, cursor-reactive, dan WebGL text. Resep dan batas angkanya di `motion-typography-techniques.md`.

Three.js: `TextGeometry` untuk hero words, `troika-three-text` (SDF) untuk body text, per-glyph transform (position/rotation/scale), `InstancedMesh` untuk banyak glyph, shader material untuk displace glyph by noise, post-processing (bloom/chroma/grain) cukup satu efek. Detail kode dan checklist di `threejs-code.md` bagian 4 dan 5.

Tools utama: web HTML/CSS/JS + GSAP (timeline, ScrollTrigger, SplitText), SplitType, Lenis, Framer Motion; video After Effects, Cavalry, Blender (3D text), Premiere/DaVinci edit + grade; audio Ableton/Logic, Audition, ffmpeg loudnorm. Catatan per software di file teknik.

## Performance

- Satu rAF loop. Animate transform + opacity saja.
- `will-change` hemat; layer GPU-composited seperlunya.
- Hormati `prefers-reduced-motion`: kurangi/matikan animasi, jangan hapus konten; alternatifnya fade cepat.
- Throttle pointer, lazy load, offscreen canvas. Draw call budget <100.

## QC checklist

- [ ] Type terasa objek fisik? Rhythm over speed? Satu ide per beat?
- [ ] Mata memimpin kata? Negative space bekerja?
- [ ] Audio sync dalam toleransi frame? LUFS sesuai platform?
- [ ] Stagger 0,02–0,05? Ease sesuai arah masuk/keluar?
- [ ] Performance aman, nggak ada frame drop, nggak ada flicker?
- [ ] `prefers-reduced-motion` dan mobile responsive beres?

Kesalahan umum yang dicari QC: fade sebagai reveal, linear ease, stagger terlalu cepat, terlalu banyak efek sekaligus, audio nggak sync, performance drop, nggak ada negative space, nggak ada rhythm, font salah, type terlalu kecil.

## Detail Files

- `~/memory/topics/motion-typography-techniques.md` — resep teknik inti dan lanjutan, WebGL/Three.js text, catatan per software dan integrasi; buka dengan `muse.read` saat build teknik spesifik atau memilih software.
- `~/memory/topics/motion-typography-cases.md` — pola kasus dan timingnya (hero title, lower third, counter, UI state, motion system token); buka saat butuh angka durasi/hold pola tertentu.
- `~/memory/topics/motion-typography-platforms-edge.md` — spec platform (rasio, fps, LUFS, hook, safe area), workflow produksi dan audit, edge case font/aksesibilitas/fallback; buka saat delivery per platform atau menangani edge case.
- `~/memory/topics/motion-typography-code.md` — panduan logika implementasi kode motion typography (canvas, DOM/GSAP, variable font); buka saat menulis kodenya, bukan workflow-nya.
- `~/memory/topics/threejs-code.md` — detail kode dan checklist teks Three.js (bagian 4 dan 5); buka saat build teks WebGL.
