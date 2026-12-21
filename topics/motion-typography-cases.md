# Motion typography — pola kasus & timing

Detail file untuk `motion-typography-workflow.md`. Buka saat butuh timing pola spesifik (hero, lower third, UI state). MASTER.md menang kalau konflik.

## Video / title

- **Hero title** — 3–5 kata, stagger per huruf, `power3.out`, durasi 1.2–1.6 dtk, mask reveal + blur-in, audio hit di akhir.
- **Title sequence** — multiple beat, sequence timeline, music sync, 15–30 dtk, ease power3, build ke climax.
- **Trailer** — 30–60 dtk, beat per section, title per section, music sync, climax. **Teaser** — hook 3 dtk, title, date, audio hit.
- **End card** — logo, text, CTA, hold 3 dtk. **Logo reveal** — mask, blur-in, scale, hold, audio.
- **Lower third** — slide dari samping + mask reveal, hold 2–3 dtk, slide keluar, `power2.out`; nama + jabatan.
- **Counter/statistik** — digit roll ease out 1–2 dtk, audio tick; big number + label kecil + unit + warna kontras.
- **Quote** — per kata muncul dengan stagger, hold, nama penulis. **Subtitle** — per kata/baris, sync audio, kontras tinggi, safe area. **Credit** — scroll vertikal speed curve, hold, audio.
- **Lyric video** — per kata sync audio, stagger, hold; atau per baris dengan highlight kata aktif.
- **Broadcast graphic** — news bumper (logo/headline/date, fast), sports (score/player/stat counter), election (candidate/percentage/bar counter), weather (map/temperature), stock ticker (marquee loop, number roll), clock/timer (split-flap/digit roll, pulse, audio tick).
- **Intro** — YouTube 5 dtk: logo → title → subscribe, hook 3 dtk. Podcast 10 dtk: logo, title, host, episode, audio. YouTube end screen 20 dtk: video, subscribe, link. Documentary title: chapter, title, year, hold.
- **Brand** — logo reveal di atas; brand identity = logo/type/color/pattern/animation; brand guide dan design system = type/color/motion system + token + component + documentation. Icon animation: path draw/stroke/fill. Illustration: layer parallax loop mask. Character: rig/keyframe/idle/action. Environment: parallax layer, particle, lighting.

## Web / UI state

- **Menu** — hover scale/weight/color, active underline/weight, transition 0.2–0.4 dtk `power2.out`.
- **Button** — hover scale 1.05, active 0.95, transition 0.15 dtk `power2.out`, cursor pointer.
- **Loading** — spinner (rotate loop linear) / progress bar (width + percent + color) / dots (3, bounce, stagger, loop) / skeleton (shimmer loop, placeholder); hold sampai selesai.
- **Error** — shake, red, dismiss. **Success** — check, green, fade out. **Toast** — slide dari bawah, hold 3 dtk, slide keluar, stack.
- **Modal** — scale 0.95 → 1, backdrop blur. **Dropdown** — slide down, stagger item. **Tooltip** — scale 0.95 → 1, arrow, delay 0.2 dtk, auto hide. **Accordion** — height animate, chevron rotate. **Tab** — underline slide, content fade.
- **Carousel/gallery** — slide, snap, dots/arrows; grid muncul, hover scale, click expand, filter layout shift (Flip untuk sort).
- **Scroll story / hero scroll** — pin section, scroll progress → timeline, ScrollTrigger scrub, snap; parallax + scale + text sticky.
- **Page transition / route change** — mask/slide/View Transitions API; fade out → load → fade in + progress.
- **Form/search/filter** — label float on focus, validation, result muncul + highlight + keyboard nav, count update.
- **List** — pagination (content fade, scroll top), infinite scroll (skeleton, IntersectionObserver), pull-to-refresh (spinner, snap back), drag (snap, inertia), swipe (snap, dots), pinch (scale/pan/zoom).
- **Interactive poster / type experiment** — hover scale/glow, click animate, cursor-reactive, per huruf physics/shader/instancing, audio, share.
- **Data viz** — chart animate, counter roll, label/legend; timeline line draw + dot; map path draw + zoom; diagram node/line sequence; calendar grid + highlight; countdown digit roll + pulse + tick.
- **State & flow** — empty state: icon, text, CTA, illustration. Onboarding: step, illustration, text, button, progress. Tutorial: step, highlight, arrow, next. Product demo: product, feature, highlight, CTA.

## Motion system token

- Duration: instant 100ms, fast 200ms, normal 300ms, slow 500ms, slower 800ms — konsisten di semua komponen.
- Ease: linear untuk loop, ease-out masuk, ease-in keluar, ease-in-out state change, spring natural, `power3.out` hero.
- Distance: small 8px, medium 16px, large 32px, huge 64px. Scale: 0.98 / 0.95 / 0.9. Opacity: fade 0→1, dim 0.5, ghost 0.2.
- Enter/exit: fade/slide/scale/blur, combine 2 max. Transition: cross-fade/slide/scale/mask/match cut. Emphasis: scale/color/weight/shake/pulse. Feedback: hover/click/focus/drag/success.
- Choreography: stagger 0.02–0.05, sequence per beat, group by function, priority. Hierarchy: primary/secondary/tertiary, satu fokus. Rhythm: beat/tempo/sync/repetition/variation. Story: beat → sequence → choreography → climax → ending.
- Responsive per breakpoint (mobile/tablet/desktop/fold); dark mode dan high contrast lewat token color/contrast/glow/shadow.
