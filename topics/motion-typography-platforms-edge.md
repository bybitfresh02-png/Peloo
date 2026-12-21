# Motion typography — platform, workflow, edge case

Detail file untuk `motion-typography-workflow.md`. Buka saat delivery per platform, audit, atau edge case. MASTER.md menang kalau konflik.

## Platform

- **Web** — responsive mobile/tablet/desktop, 60fps; aksesibilitas dan reduced-motion ikut aturan di dokumen utama dan edge case di bawah.
- **YouTube** — 16:9 1080p 24fps, audio -14 LUFS, hook 3 detik, text besar kontras, safe area margin 5%.
- **TikTok** — 9:16 1080x1920 24fps, -14 LUFS, hook 1 detik, text besar di tengah, safe area 10% atas-bawah.
- **Instagram Reels** — 9:16 24fps, -14 LUFS, hook 1 detik, text tengah, loop.
- **X** — 16:9 24fps, -16 LUFS, text besar kontras, durasi 30–120 dtk.
- **Broadcast** — ProRes 24fps, -23 LUFS, text aman margin 10%, nggak ada flash, nggak ada glitch.

## Workflow produksi

Brief (goal/audience/constraint/timeline/budget) → research (reference/competitor/trend/tech) → concept (ide/mood/sketch/pitch) → script (narasi/beat/timing/audio/visual) → storyboard (frame/text/motion/audio/timing per beat) → moodboard + styleframe (satu frame: warna/type/lighting/mood) → animatic (rough timing + audio) → previs 3D (camera/timing/blocking) → prototype HTML → production build → QA frame per frame (kontinuitas/audio/performance/accessibility) → sign-off → delivery (MP4/GIF/Lottie/code/spec) → archive (file/metadata/hash/backup/version) → post-mortem (what worked/failed/root cause/pattern).

- Scope/contract: deliverable, format, revision, timeline, budget, sign-off. Change request: request → impact → estimate → approve → implement. Prioritization: impact/effort/urgency/dependency.
- Version control v1/v2/v3 + changelog + rollback. Documentation: component/props/usage/example/changelog. Handoff: file + documentation + asset + spec + review.
- Asset pipeline: font subset WOFF2 + preload + fallback + license check; image WebP/AVIF lazy responsive CDN; video H.264/H.265 bitrate; audio MP3/OGG/AAC; SVG icon sprite.
- Team: director (vision/sign-off), designer (type/color/layout/motion system), animator (timing/ease/choreography), developer (build/performance/accessibility), producer (timeline/budget). Feedback harus specific, actionable, prioritized.
- Audit: accessibility WCAG (contrast/keyboard/screen reader/focus; axe, WAVE, contrast checker), performance Lighthouse (FCP/LCP/CLS/TBT) dan Chrome DevTools, SEO (meta/heading/alt/speed), cross-browser Chrome/Firefox/Safari/Edge, cross-device desktop/tablet/mobile/fold/watch. Monitoring FPS/load time/error; analytics event/funnel; A/B test variant/sample/metric.

## Edge case

- **Font load** — FOIT/FOUT; `font-display: swap`, preload, fallback system, subset. Cek license web/desktop/app/embed. Rendering: hinting/anti-alias/subpixel beda per browser — test.
- **Variable font fallback** — cek dukungan + axis; fallback static font.
- **Preference query lain** — `prefers-color-scheme` (dark/light) dan `prefers-contrast` (high contrast: border, text) lewat token, sama seperti reduced-motion di dokumen utama.
- **Motion sensitivity** — vestibular: kurangi motion, kasih alternatif. Photosensitivity/seizure: batasi flash dan frequency di bawah threshold, kasih warning. Cognitive: clarity dan timing.
- **Aksesibilitas** — contrast WCAG 4.5:1 teks, 3:1 teks besar; color blindness: palette + pattern/icon bukan warna saja; keyboard nav (tab/arrow/enter/escape), focus visible + order + trap di modal; aria label/role/live/state; semantic heading/landmark/list.
- **Teks** — line/word break, hyphen, overflow ellipsis, scaling pakai clamp + viewport, long/short text, emoji/symbol/diacritic, multilingual length berubah, RTL direction mirror, vertical writing-mode.
- **Performance** — FPS drop: kurangi efek, fallback static, lazy load, offscreen canvas, code split dynamic import, caching/CDN invalidate. Mobile: touch, viewport, battery, gesture.
- **Fallback media** — image placeholder, video poster, audio mute (autoplay policy), canvas/WebGL tidak didukung → 2D → static. Network offline/slow: retry + fallback. SSR: animasi setelah mount, cek hydration mismatch.
- **i18n** — text length, direction, font, locale, culture; localization translation + length; dark mode/high contrast/theme lewat token.
