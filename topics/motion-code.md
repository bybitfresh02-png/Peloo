# motion-code.md

## PRINCIPLES
Type is a physical object / rhythm over speed / one idea per beat / eye leads / negative space participates / sound is half the motion.

## TECHNIQUES
Kinetic type / mask reveal / variable font axis / split-text stagger / scroll-scrubbed / SVG text path / WebGL text / cursor-reactive / split-flap / glitch-slice / kinetic mask / marquee speed curve / counter-odometer / blur-in / perspective tilt / letter-by-letter drop.

## THREE.JS (ringkas)
Fondasi: Renderer, Scene, Camera, setAnimationLoop, ResizeObserver, Clock, dispose.
Teks: TextGeometry untuk hero word, troika-three-text untuk body, CSS3DRenderer untuk DOM di dalam 3D.
Pola: damp dan spring untuk gerak, parallax pointer, scroll sebagai waktu, InstancedMesh dan Points untuk banyak objek, ShaderMaterial untuk distorsi, bloom sebagai satu efek saja.
Aturan keras: render = f(t), versi dipin, dispose wajib.
Detail, contoh kode, dan checklist: ~/memory/topics/threejs-code.md. Tingkat lanjut (GPGPU, shader, PBR, picking, worker): ~/memory/topics/threejs-advanced.md. Baca penuh sebelum pakai.

## GSAP
Timeline / ScrollTrigger / SplitText / CustomEase / Flip / Draggable+Inertia / quickSetter / matchMedia.

## PERFORMANCE
One rAF / transform+opacity / will-change sparingly / GPU layers / prefers-reduced-motion / throttle pointer / lazy load / offscreen canvas / draw calls under 100.

## UPGRADE 2026-12-20
Detail kode canvas/DOM/GSAP: ~/memory/topics/motion-typography-code.md — rumus render(t) deterministik, canvas/DOM/GSAP/variable font, partikel ber-seed, timeline, noise/fbm, beat-sync, export frame, morph. Baca penuh sebelum pakai. File ini bukan sumber three.js.

## UPGRADE 2026-12-21
Three.js dipisah menjadi topic sendiri (threejs-code.md). Pointer three.js lama yang mengarah ke motion-typography-code.md dihapus, karena file itu berisi canvas/DOM/GSAP, bukan three.js.
