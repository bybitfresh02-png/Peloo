# Ilmu GitHub: greensock/GSAP

Dibaca 2026-12-21 langsung dari halaman GitHub (browser.open), TANPA clone/install/menjalankan script repo. WASM tidak dipakai.

## Identitas repo (terverifikasi dari halaman repo)

- Repo: `greensock/GSAP` — "GSAP (GreenSock Animation Platform): high-performance JavaScript animation for anything JavaScript can touch. 100% free, including every plugin."
- Bintang: **32.646** · Watchers 440 · Forks 2.638 · Tags 118 · Releases 0 · Commits 189 · Dibuat 2012-09-21
- Branch default: `master` · Commit saat dibaca: `5e6c35ff8eedea12d4f229129def635277d8b0f2`
- Versi package.json: **3.15.1**, nama paket `gsap`, maintainer Jack Doyle
- Bahasa: JavaScript (ES module di `esm/`, UMD di `dist/`, tipe di `types/`, sumber di `src/`; ada satu `SplitText.ts`)
- `sideEffects: false`, zero dependencies (klaim README)
- Root: `dist/`, `esm/`, `src/`, `types/`, `.gitignore`, `README.md`, `SECURITY.md`, `package.json` — TIDAK ada file LICENSE di root; lisensi dirujuk ke gsap.com/standard-license.

### Struktur src/ (daftar lengkap terbaca)

`utils/` (PathEditor.js, VelocityTracker.js, matrix.js, paths.js, strings.js), lalu:
CSSPlugin, CSSRulePlugin, CustomBounce, CustomEase, CustomWiggle, Draggable, DrawSVGPlugin, EasePack, EaselPlugin, Flip, GSDevTools, InertiaPlugin, MorphSVGPlugin, MotionPathHelper, MotionPathPlugin, Observer, Physics2DPlugin, PhysicsPropsPlugin, PixiPlugin, ScrambleTextPlugin, ScrollSmoother, ScrollToPlugin, ScrollTrigger, SplitText (.js + .ts), TextPlugin, all.js, **gsap-core.js**, index.js.

`src/all.js` terbaca penuh (33 baris): meng-export gsap+CSSPlugin dan SEMUA plugin termasuk yang dulu Club: CustomEase, Draggable, Flip, MotionPathPlugin, Observer, ScrollTrigger, DrawSVGPlugin, Physics2D/PhysicsProps, ScrambleTextPlugin, CustomBounce, CustomWiggle, GSDevTools, InertiaPlugin, MorphSVGPlugin, MotionPathHelper, ScrollSmoother, **SplitText**. Jadi status Club sekarang: semuanya ada di repo publik dan gratis (lihat lisensi).

## Cakupan baca (jujur)

Terbaca penuh: halaman repo + README penuh, package.json penuh, halaman lisensi standar penuh (gsap.com/standard-license, efektif 30 Apr 2025, diubah 30 Mei 2025), daftar src/ + src/utils/, src/all.js penuh.
Terbaca sebagian besar: `src/gsap-core.js` — hasil crawl halaman GitHub 1.752 baris tampilan (banyak baris sumber digabung per baris tampilan oleh crawler), dibaca dari awal sampai bagian awal EASING (`_easeMap`, `_parseObjectInString`); ekor file (kelas Animation/Tween/Timeline lengkap, definisi ease, objek gsap) TIDAK ikut terkirim crawl, jadi detail API di bawah yang tidak terlihat di potongan itu ditandai sebagai simpulan dari kode yang terbaca + README, bukan kutipan.
Tidak terbaca: isi file plugin satu per satu (CustomEase.js, EasePack.js, SplitText.js, ScrollTrigger.js, Flip.js, Draggable.js, dst.) — permintaan browser kena rate-limit 429 setelah gsap-core, dan sesuai aturan tidak diulang paksa. Yang diketahui tentang plugin = keberadaan file, export di all.js, dan penyebutan di README/lisensi.

## Lisensi — jebakan terpenting (BUKAN MIT/Apache!)

"Standard 'no charge' license" milik Webflow (package.json + README + halaman lisensi):

- Sejak Webflow mengakuisisi GreenSock, GSAP **100% gratis termasuk semua plugin bekas Club** (SplitText, MorphSVG, dll.), **termasuk untuk komersial**. FAQ lisensi menegaskan ini eksplisit.
- Izin: non-eksklusif, sedunia, memakai/mereproduksi/menampilkan/mengimplementasikan GSAP Products hanya untuk "Permitted Uses" = implementasi di website/web app/antarmuka digital apa pun (termasuk perusahaan pesaing Webflow di bidang lain).
- **Prohibited Uses**: memakai GSAP di tool yang membiarkan pengguna membangun animasi visual TANPA kode yang mendorong/membantu membuat solusi pesaing kemampuan visual-animation-builder Webflow. Dilarang juga reverse-engineer untuk membuat Competitive Products, dan menghapus/mengubah pemberitahuan kepemilikan/branding.
- Semua IP tetap milik Webflow; tidak ada transfer kepemilikan. Webflow bisa mengakhiri lisensi bila melanggar (wajib berhenti + musnahkan salinan) dan bisa mengubah syarat dengan posting revisi (versi lama tetap boleh dipakai dengan syarat lama; versi baru = terima syarat baru).
- FAQ: kode GSAP hasil generate AI (ChatGPT/Cursor/dll.) BUKAN prohibited use. Tool visual niche (plugin/theme WordPress) umumnya boleh, disarankan kontak bila ragu.
- Artinya buat Jono: memakai GSAP (atau meniru konsepnya) untuk pipeline video internal/komersial = aman. Yang berbahaya = membungkus GSAP jadi produk "animation builder visual no-code" untuk pengguna lain yang menyaingi Webflow, atau menyalin source-nya ke library sendiri lalu mengklaim milik sendiri. Mencuri KONSEP (position parameter, label, stagger) dan menulis implementasi sendiri dari nol tidak dilarang lisensi ini; menyalin kode persis tetap terikat lisensi di atas (boleh dipakai, bukan dimiliki, jangan hapus notice).

## Arsitektur inti (dari gsap-core.js yang terbaca)

- Di jantungnya GSAP adalah "high-speed property manipulator": tween = daftar PropTween (linked list `pt.r(ratio, pt.d)`) yang menulis nilai properti target pada ratio 0..1. Target boleh objek generik apa pun — inilah yang membuatnya relevan ke Three.js: tween `mesh.position`, `material.opacity`, parameter kamera, dsb. tanpa DOM.
- Timeline = linked list anak yang terurut menurut `_start` (`_addLinkedListItem` dengan sortBy `_start`), anak boleh tween ATAU timeline lain (nested). Durasi total di-cache, ditandai `_dirty` dan di-uncache ke leluhur bila anak berubah (`_uncache`, `_recacheAncestors`) — pelajaran: jangan hitung ulang durasi pohon tiap frame; cache + dirty-flag.
- Setiap Animation punya `_start`, `_end`, `_dur`, `_tDur` (total termasuk repeat), `_ts` (timeScale), `_rDelay`, `_repeat`, `_yoyo`. Repeat tak hingga diwakili durasi total 1e10; siklus dihitung `_animationCycle` dengan perhatian khusus playhead persis di ujung siklus tidak naik ke siklus berikutnya.
- `smoothChildTiming`: mengubah timeScale/posisi anak menggeser `_start`-nya agar playhead tetap selaras (`_alignPlayhead`), bukan melompat.
- Defaults diwariskan dari timeline leluhur (`_inheritDefaults`): `gsap.timeline({defaults:{duration, ease}})` mengalir ke semua anak, kecuali keyframes punya aturan sendiri (di bawah). Default global: duration 0.5, overwrite false, delay 0.
- `from()`/`fromTo()`: diimplementasikan sebagai tween `runBackwards` + tween `startAt` durasi-nol terpisah, dengan `immediateRender` default true untuk from/fromTo. Banyak edge-case di kode (render nol-durasi, playhead sebelum start, reversed) lahir dari keputusan ini — peringatan buat implementasi sendiri: from-tween adalah sumber bug seek paling banyak; fromTo eksplisit jauh lebih deterministik.
- Lazy rendering: tween yang baru init tidak langsung dirender, diantre `_lazyTweens` dan di-flush saat seek/time/progress agar hasil seek langsung benar (`_lazySafeRender` + komentarnya). Buat render headless: seek WAJIB memaksa render sinkron penuh, jangan ada antrean lazy yang tertinggal.
- Callback: onStart/onUpdate/onComplete/onReverseComplete/onRepeat/onInterrupt, dengan `suppressEvents` — komentar kode menegaskan `seek(0)` default menekan event, dan callback di titik persis 0 harus menyala saat playhead MENINGGALKAN titik itu, bukan dua-duanya. Ini detail determinisme yang wajib ditiru kalau callback dipakai memicu suara/jump scare.
- Overwrite: tween baru bisa membunuh tween lama pada properti yang sama (config `overwrite`), ada `_suppressOverwrites` dan `_killPropTweensOf`. Buat pipeline film: overwrite "auto" berguna mencegah dua tween berebut properti yang sama secara diam-diam.
- Plugin harness: plugin mendaftar lewat `registerPlugin`, punya `init/render/add/kill/modifier`, dan `targetTest` untuk harness khusus tipe target (CSSPlugin untuk DOM). `headless` flag di config plugin menunjukkan core bisa jalan tanpa window. Konsep yang bisa dicuri: properti khusus (mis. `lookAt`, `fogDensity`) sebagai plugin dengan init/render sendiri, bukan if-else di tween inti.
- Interpolasi string kompleks: angka di dalam string (termasuk warna hex/rgb/hsl/nama warna, satuan, nilai relatif `+=`/`-=`/`*=`) di-parse regex dan diinterpolasi per slot angka (`_formatColors`, `splitColor`, `_parseRelative`). Relevan untuk motion typography (textShadow, letterSpacing) dan warna label kuning meme kucing.
- Ticker: berbasis `Date.now` + requestAnimationFrame, `lagSmoothing(500, 33)` menggeser startTime bila frame telat >500ms, `fps()` membatasi gap, `autoSleep: 120`. **Ini musuh determinisme** — untuk render frame-by-frame Jono, ticker realtime harus dimatikan total; yang dipakai hanya timeline yang di-pause lalu di-seek manual per frame.

## API inti & konsep yang bisa dicuri

### 1. Position parameter timeline (dari `_parsePosition`, terbaca persis)
Argumen posisi saat menambah anak ke timeline menerima:
- angka = waktu absolut; kosong/null = di akhir timeline (clippedDuration)
- `"+=1"` / `"-=0.5"` = relatif terhadap akhir timeline
- label: `"ledakan"` = di label itu (label belum ada → otomatis dibuat di akhir saat itu juga); `"ledakan+=0.2"`, `"ledakan-=0.1"` = offset dari label
- `"<"` = awal anak terakhir yang ditambah, `">"` = akhir anak terakhir; `"<0.2"`, `">-0.1"` offset dari sana; `"<25%"` persen dari durasi anak terakhir / anak yang ditambah
- persen juga untuk offset label/akhir: `"label+=25%"`
- Bila ada anak repeat-tak-hingga, posisi akhir di-clip ke akhir anak terakhir yang ditambah, bukan 1e10.
Ini pola penulisan adegan paling produktif yang bisa dicuri mentah-mentah sebagai desain DSL: `tl.to(kamera, {...}, "jumpScare-=0.3")`, `tl.to(hantu, {...}, "<")` (bareng), `tl.to(teks, {...}, ">-0.1")` (overlap dikit). Label = penanda babak (intro, teror, jumpscare, ending) yang juga bisa di-seek: `tl.seek("jumpscare")`, `nextLabel()/previousLabel()` ada (`_getLabelInDirection`).

### 2. Nested timeline + defaults + timeScale
Adegan = timeline; tiap shot/karakter = sub-timeline dengan defaults sendiri (ease/duration khas shot itu), dimasukkan ke master dengan position parameter. timeScale per timeline = slow-mo satu shot tanpa mengubah tween di dalamnya. Untuk horor chibi 60 detik: master 60s, sub-timeline per beat narator, label per kalimat → sinkronisasi teks kata-per-kata tinggal menempel ke label.

### 3. Seek deterministik
Timeline yang di-pause + `seek(t)` / `progress(p)` / `totalTime(t)` merender keadaan persis di t, maju-mundur, tanpa akumulasi error — persis kebutuhan render headless frame-by-frame. Syarat determinisme yang terlihat dari kode: (a) hindari `random()`/`shuffle`/stagger `from:"random"` atau seed sendiri di luar; (b) nilai awal from() diambil dari keadaan target saat init pertama — render frame acak sebelum init bisa mengunci nilai awal yang salah, jadi fromTo eksplisit atau `immediateRender:false` + invalidate terkontrol; (c) callback ditekan saat seek, jadi efek samping (suara, partikel) jangan digantungkan ke onUpdate bila frame dirender tidak berurutan — turunkan dari t secara murni.

### 4. Stagger / distribute (terbaca persis di `distribute`)
Stagger bukan sekadar `i * 0.1`: objek `{each}` (jarak antar elemen) ATAU `{amount}` (total rentang dibagi ke semua), `{from: "start"|"center"|"edges"|"end"|"random"|indeks|[x,y]}`, `{grid:[rows,cols]|"auto", axis:"x"|"y"}`, dan `{ease}` untuk distribusi non-linear (rapat di tengah, renggang di ujung). Jarak dihitung Euclidean dari titik asal grid. Curian langsung: huruf motion typography meledak dari tengah (`from:"center", amount:0.4, ease:"power2.out"`), kerumunan warga chibi lari bergelombang, label kuning meme kucing muncul berurutan. Catatan: `grid:"auto"` membaca `getBoundingClientRect` (DOM) — versi Three.js harus grid eksplisit dari data sendiri.

### 5. Keyframes
`vars.keyframes` diterima core; `_setKeyframeDefaults` menunjukkan aturan warisannya: defaults timeline mengalir ke tiap keyframe KECUALI `duration` (bila keyframes berupa array) dan `ease` tidak pernah diwariskan paksa. Pelajaran desain: satu tween multi-tahap (jongkok → lompat → mendarat) sebagai satu unit dengan ease per tahap, bukan tiga tween lepas yang gampang geser. (Bentuk persis array vs persen-objek tidak terlihat di potongan crawl; jangan mengklaim lebih dari ini.)

### 6. Modifiers + snap
README: core bisa snapping dan modifiers; di kode ada hook `modifier` plugin (`_addPluginModifier`) dan util `snap()` lengkap (increment, daftar nilai, radius, 2D). Konsep: fungsi post-proses nilai hasil interpolasi tiap render — `modifiers:{x: v => wrap(...)}` untuk loop mulus, snap untuk gerak patah-patah stop-motion chibi (snap rotasi/posisi ke kelipatan), clamp untuk kamera tidak menembus dinding. Ini pola "interpolasi lalu bentuk" yang bersih dan murni fungsi dari nilai → deterministik.

### 7. Easing
Nama ease yang ter-export dari core (all.js): Power0–Power4 (Linear/Quad/Cubic/Quart/Quint/Strong), Sine, Expo, Circ, Back, Elastic, Bounce, SteppedEase. EasePack.js + CustomEase.js + CustomBounce.js + CustomWiggle.js ada di src dan ter-export di all.js (dulu Club, sekarang gratis) — isinya tidak terbaca sesi ini, tapi keberadaannya + `_customEaseExp` di core (ease dari string path SVG seperti "M0,0 C...") menunjukkan CustomEase = kurva bezier bebas sebagai ease. Buat Jono: Back/Elastic/Bounce untuk meme kucing & typography pop; SteppedEase untuk gerak patah horor chibi; CustomEase untuk kurva antisipasi jump scare yang digambar sendiri. Ease adalah fungsi murni p→p: aman deterministik, gampang ditulis sendiri tanpa menyalin kode.

### 8. Util murni (semua terbaca di gsap-core)
`clamp`, `mapRange`, `normalize`, `interpolate` (angka, string kompleks, warna, objek, array multi-titik), `pipe` (komposisi fungsi), `unitize`, `wrap`/`wrapYoyo` (loop nilai & array), `snap`, `random` (range/array/increment — NON-deterministik, hati-hati), `distribute`, `splitColor`, `getUnit`, `toArray`, `selector`, `shuffle`. `interpolate` multi-titik array = gradient/pose blending siap pakai. Semua ini fungsi murni kecil yang layak ditulis ulang versi sendiri di playbook Three.js.

### 9. Plugin: relevansi per plugin
- **SplitText** (sekarang gratis): memecah teks jadi char/word/line untuk dianimasikan — konsepnya persis kebutuhan motion typography kata-per-kata & label meme; implementasinya DOM, jadi yang dicuri konsepnya (pecah → stagger), bukan kodenya.
- **Flip**: animasi FLIP (First-Last-Invert-Play) perubahan layout DOM. Konsepnya berguna di Three.js: catat pose awal/akhir objek, invert, mainkan — untuk transisi shot meme kucing antar lokasi.
- **Draggable + InertiaPlugin**: interaksi seret + momentum. Tidak relevan render film; relevan bila bikin tool preview interaktif.
- **ScrollTrigger/ScrollSmoother**: animasi digerakkan scroll (scrub = progress timeline dipetakan dari posisi scroll). Tidak relevan headless, kecuali konsep scrub-nya = seek berbasis parameter eksternal, yang sudah Jono lakukan dengan t.
- **MotionPathPlugin/Helper**: gerak sepanjang path SVG/bezier — konsep relevan untuk kamera/hantu melayang; di Three.js sudah ada Curve, tinggal tween parameter u-nya.
- **MorphSVG/DrawSVG/ScrambleText/TextPlugin**: SVG & teks DOM; ScrambleText konsepnya lucu untuk typography horor (huruf acak mengunci jadi kata), TextPlugin = typewriter.
- **Physics2D/PhysicsProps**: fisika ringan berbasis velocity/gravity/friction per properti — konsepnya bisa untuk jatuhan benda meme tanpa engine fisika (dan tanpa WASM, sesuai larangan pengguna).
- **Observer**: normalisasi event sentuh/pointer/wheel. Tidak relevan.
- **GSDevTools**: panel scrub timeline saat development — konsepnya: preview seeker untuk pipeline Jono sendiri.
- **CSSPlugin/CSSRule/Easel/Pixi**: harness DOM/canvas lain; tidak relevan selain pola harness-nya.

## Yang tidak relevan / jangan dicuri
Ticker realtime + lagSmoothing (anti-deterministik), selector DOM/querySelectorAll, CSSPlugin, ScrollTrigger/Smoother, Draggable/Observer (interaksi), React hook @gsap/react, matchMedia responsif. Juga jangan menyalin source gsap-core apa adanya ke karya sendiri: lisensinya mengizinkan pemakaian, bukan kepemilikan; tulis implementasi sendiri dari konsepnya (yang memang jauh lebih kecil dari kebutuhan GSAP yang melayani 12 juta situs).

## Rekomendasi penerapan ke pipeline Jono (urut dampak)
1. Adopsi position parameter + label sebagai bahasa penyusunan adegan di helper timeline Three.js sendiri — ini penghemat waktu terbesar per film.
2. Nested timeline per shot/beat + defaults per shot; master timeline di-pause, render = seek(frame/fps) murni.
3. Stagger distribute versi sendiri (each/amount/from center-edges/grid eksplisit/ease distribusi) untuk typography, kerumunan chibi, label meme.
4. Modifiers (wrap/snap/clamp/pipe) sebagai post-proses nilai; snap untuk stop-motion, wrap untuk loop latar.
5. Ease set lengkap fungsi murni + CustomEase bezier sendiri; SteppedEase untuk horor patah-patah.
6. Disiplin determinisme: fromTo eksplisit, tanpa random tak ber-seed, callback bukan tempat efek samping, seek memaksa render sinkron.
7. Bila suatu hari memakai GSAP asli: boleh, gratis, komersial boleh, AI-generated code boleh — asal bukan produk visual-builder no-code pesaing Webflow dan notice tidak dihapus. Untuk render headless, matikan ticker (pause + seek manual) dan jangan pakai plugin DOM.

## Peringkat kegunaan: 9/10
Alasan: ini referensi desain timeline/tween paling matang yang ada — position parameter, label, nested timeline, stagger distribute, modifiers, dan seek deterministik semuanya langsung menjawab kebutuhan pipeline Three.js headless, motion typography, horor chibi, dan meme kucing; lisensi sekarang gratis penuh termasuk bekas Club sehingga bahkan pemakaian langsung pun sah untuk kasus Jono. Kurang satu poin karena: lisensi bukan open-source sejati (larangan produk visual-builder, IP tetap Webflow, syarat bisa berubah), separuh repo adalah plugin DOM/scroll/interaksi yang tidak relevan, dan ticker realtime-nya harus dijinakkan dulu sebelum aman untuk render deterministik.
