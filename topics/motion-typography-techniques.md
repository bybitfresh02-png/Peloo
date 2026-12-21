# Motion typography — teknik & software

Detail file untuk `motion-typography-workflow.md`. Buka saat build teknik spesifik atau milih software. MASTER.md menang kalau konflik.

## Teknik inti

- **Split-text stagger** — split per huruf/kata/baris, ease `power3.out`; stagger dan batasnya ikut aturan timing di dokumen utama.
- **Mask reveal** — `clip-path: inset(0 100% 0 0)` → `inset(0 0 0 0)`, atau `overflow: hidden` + translate. Mask adalah frame, teks adalah aktor; arah mask ikut arah baca. Reveal hero: mask + stagger.
- **Variable font axis** — `font-variation-settings: "wght" 400 → 900`; axis `wght`, `wdth`, `slnt`, `opsz`; animate via GSAP atau CSS keyframe. Emphasis: weight naik. Mood: width naik. Drama: slant.
- **Scroll-driven** — ScrollTrigger `scrub: 1` tied to scroll; map scroll progress ke progress timeline; pin section untuk durasi; snap ke beat. `scrub: 0` itu fire-on-enter, bukan scrub.
- **Cursor-reactive** — pointer position jadi uniform; type leans toward cursor; lerp `current += (target - current) * 0.1`; throttle pointer. Terlalu responsif kerasa nervous.
- **Split-flap** — per-character flip, 3D `rotateX`, stagger per karakter. Old-school, hits hard, expensive per frame. Hero: 5–7 karakter.
- **Glitch** — slice horizontal, offset per slice, RGB split untuk chroma hit; 2–6 frame, cepat, jangan berkepanjangan. Untuk impact atau horror.
- **Counter / odometer** — digit roll; roll adalah motion, bukan angka; ease out; untuk statistik atau countdown. Terlalu cepat nggak kebaca.
- **Blur-in reveal** — `filter: blur(20px) → blur(0)`, opacity 0 → 1, scale 1.05 → 1; untuk "materializing"; hero 0.6–1.0 dtk.
- **Perspective tilt** — `rotateX`/`rotateY` di container, `perspective: 1000px`; type di 3D space; parallax antar layer. Untuk hero atau card.
- **Letter drop** — physics-driven, bukan eased: spring/bounce, gravity, follow-through. Untuk reveal hero. Jangan linear ease.
- **Marquee** — speed curve, bukan linear: ease entry, hold, ease exit. Untuk ticker/background; hero: slow marquee dengan mask.
- **Kinetic mask** — shape moving reveal; shape adalah reveal-nya. Untuk transisi, impact, foto/video.
- **SVG text path** — `textPath`, animate path offset, motion follows line. Untuk curve/ribbon; hero 1–2 path.

## WebGL / Three.js text

- `TextGeometry` untuk hero words; `troika-three-text` (SDF) untuk body text.
- Per-glyph transform: position, rotation, scale. Banyak glyph: `InstancedMesh`.
- Shader material: displace glyph by noise.
- Post-processing: bloom, chroma, grain — satu efek, bukan semua.
- Scene 3D type: extrude, bevel, material, light, camera; glyph cloud = point cloud dari sample teks lalu reform; scroll 3D = scroll progress ke camera z/rotation/color dengan pin; interactive = pointer + raycast hover/click + orbit.

## Teknik lanjutan (nama + mekanisme)

Split-text 3D (rotateX/Y per huruf, hero); perspective stack (layer Z-depth, parallax pointer/scroll); kinetic grid (text per cell, wave, cursor-reactive); letter physics (mass/force/collision/gravity); letter spring (damping/velocity/rest); orbit/spiral/wave (radius/speed/phase; wave pakai sin amplitude/frequency); flock (boid: alignment/cohesion/separation); fluid (grid advect/diffuse/pressure); cloth (point/spring/constraint); rigid body (mass/force/collision/gravity); raymarch (SDF ray step shade); shader displace; instancing; glyph cloud; explode/implode/morph/shatter (vector/fragment); scan (scanline/flicker); terminal/typewriter (cursor blink, delay per char); decode/scramble (random char reveal); flip (rotateX per char, stagger); bounce/jump/float (noise); camera shake (noise amplitude/frequency/decay), zoom, orbit (theta/radius/lookAt), parallax layer; text rain/matrix; gradient/stroke/glow/shadow/blend/clip/mask/filter sebagai properti yang di-animate dari-ke dengan token.

## Software

- **GSAP** — `gsap.timeline()` sequence beat; `to`/`from`/`fromTo`; stagger per unit; ease `power3.out`; ScrollTrigger scroll-driven; SplitText split char/word/line; CustomEase personality curve; Flip layout change; Draggable drag type; `quickSetter` per-frame; `matchMedia` per breakpoint.
- **SplitType** — `new SplitType("h1", { types: "chars,words,lines" })`; animate `.chars`/`.words`/`.lines`; stagger via GSAP; destroy setelah selesai.
- **Lenis** — `new Lenis({ lerp: 0.1 })`, rAF loop, integrasi ScrollTrigger.
- **Framer Motion** — `motion.div`, `initial`/`animate`/`exit`, transition duration+ease, variants per state, `layout` untuk layout change.
- **After Effects** — text layer + Animator (position/scale/rotation/opacity), Range Selector per char/word/line, expression (wiggle/loop/time), Easy Ease F9, Graph Editor curve manual, pre-comp grouping, render Media Encoder H.264. Lottie via Bodymovin JSON.
- **Cavalry** — behaviour animate, duplicator per char, connector link, sheet storyboard, render MP4/PNG sequence.
- **Blender** — text object, extrude/bevel, material shader, keyframe, Geometry Nodes per-glyph transform, render Eevee/Cycles.
- **Lainnya** — Premiere/DaVinci/CapCut edit + grade; Ableton/Logic music; Audition edit; ffmpeg loudnorm. Rive (artboard/state machine), Spline (3D scene embed), Figma smart animate untuk prototype. Animasi lain: Anime.js, Motion One, Popmotion (spring), Vivus (SVG draw), Lottie/dotLottie player.
- **Integrasi** — CSS keyframe/transition/custom property; SVG SMIL/CSS/JS path+mask; Canvas 2D/WebGL/WebGPU; WAAPI `animate()`; scroll-driven `ScrollTimeline`/`ViewTimeline`; View Transitions API; Popover/Dialog API; CSS anchor positioning; React Three Fiber + drei + postprocessing `EffectComposer` untuk Three.js di React; GLSL vertex/fragment shader; React/Next (SSR: animasi setelah mount, cek hydration mismatch, dynamic import), Vue/Svelte/Solid/Astro/Remix/Nuxt transition component; AI video (Runway/Pika/Kling/Sora/Veo), AI voice/music untuk audio track.
- **Referensi** — Codrops, Awwwards, Godly, Mobbin, SiteInspire, Land-book, Pinterest, Behance, Dribbble, Vimeo, Are.na untuk reference/moodboard; The Book of Shaders dan Shadertoy untuk shader; cubic-bezier/easing tool untuk curve. Font: Google Fonts, FontSquirrel subset. Gambar: TinyPNG/Squoosh compress.

## Belajar YouTube/web 2026-12-21 — transisi + lyric kinetic typography

Sumber dicek (deskripsi/halaman, bukan nonton penuh frame-per-frame): tutorial YouTube kinetic typography After Effects (cascade/echo/stacked RGB), tutorial YouTube JJ lyrics CapCut, panduan kinetic typography lyric video, panduan transisi Alight Motion.
- **Hierarki ukuran** — kata kunci/hook paling besar, kata penghubung kecil; jangan semua kata sama besar. Satu baris pendek per layar, maks 2 font, putih + 1 aksen.
- **Timing** — kata mendarat tepat/sedikit sebelum beat/vokal; entrance ease-out, exit ease-in dan lebih pendek dari entrance; overshoot untuk pop, elastic/bounce hanya lagu upbeat.
- **Kontras pacing** — jangan semua baris slam; verse tenang, chorus/hook paling besar, ada hold settle supaya kebaca. Gerakan konstan besar = lirik tidak terbaca.
- **Entrance/hold/exit berpasangan** — mask reveal huruf naik stagger, tracking collapse (spasi lebar menyempit), slam, whip stretch, decode, drop-bounce; hold: beat pulse/breathe/drift/wave; exit: whip out, shatter, swell-blur, flicker off.
- **Kamera traveling** — push/pan/zoom-through melewati kata ke baris berikutnya membuat satu shot kontinu, bukan slideshow; beat punch kecil lalu settle.
- **Transisi matched easing** — klip keluar sharp ease-in (akselerasi ke cut), klip masuk sharp ease-out (cepat lalu settle); motion blur menyegel kecepatan. Zoom seamless: keluar scale ke ~2.2x, masuk mulai ~0.45x ke 1x. Spin: keluar 90°, masuk -90° ke 0. Whip pan: posisi keluar-masuk berlawanan + blur streak. RGB glitch: offset spike di cut lalu nol. Flash: exposure spike lalu decay cepat.
- **Anti border hitam** — saat zoom-out/rotate pakai mirror tiles/padding cermin, jangan canvas hitam.
- **JJ CapCut/AM** — tandai beat dulu, split klip di beat, velocity/speed curve (cepat-lambat-cepat), shake pendek 8-15 frame decay, flash, zoom hentakan; teks lirik diduplikasi per kata dan durasinya dikunci ke beat.
- **Dekorasi maks 2** — underline/frame/beat meter pilih sedikit; dekorasi di sekitar teks, bukan menutupi. Lingkaran ring pulse ditolak pengguna (jelek) — jangan pakai.
