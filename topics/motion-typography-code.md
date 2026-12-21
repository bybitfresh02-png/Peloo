# Motion Typography di Code — Panduan Logika

Disusun 19 Desember 2026 dari riset engine kinetic typography canvas, dokumentasi GSAP SplitText, partikel dari piksel teks, variable font, easing/spring, dan text-on-path. File ini memuat aturan dan rumus yang dipakai tiap sesi; kode per barisnya ada di file detail di bawah. Kalau hanya punya 30 menit: baca Inti konsep, Fondasi, lalu reveal dan hit di detail canvas — itu 80% "rasa" motion typography. Urutan belajar penuh: fondasi → canvas → DOM/CSS/GSAP/font → desain/performa/latihan → timeline/noise/audio/morph → hasil uji.

## Inti konsep: satu rumus untuk semua efek

```
nilai_visual(karakter ke-i, waktu t) = dari + (ke - dari) * easing( progress(t, mulai + i * jeda, durasi) )
```

1. **Waktu global `t`** (detik) — satu jam animasi yang dibaca semua efek.
2. **Stagger** — tiap karakter/kata/baris mulai lebih telat: `mulai_i = t0 + i * jeda`.
3. **Progress** — `seg(t, a, b)` mengubah waktu jadi 0..1 terjepit.
4. **Easing** — membengkokkan 0..1 supaya gerak terasa hidup, bukan robot.
5. **Properti** — hasil easing menggerakkan x/y, skala, rotasi, alpha, blur, bobot font, dll.

Tulis `render(t)` yang **murni** (gambar hanya bergantung pada `t`): animasi jadi deterministik — bisa di-scrub, di-render ulang ke video, dan sinkron audio. Jangan pakai `Math.random()` di dalam render; pakai random ber-seed (`mulberry32`, di detail canvas).

## Fondasi waktu & matematika

Loop: akumulasi `t += dt` dengan `dt = min((now-last)/1000, 1/30)` dari `requestAnimationFrame` — jepit `dt` supaya tab yang lama ditinggal tidak membuat animasi melompat. Pakai `t` akumulasi, bukan `Date.now()` mentah, supaya bisa pause, slow-motion (`t += dt*0.25`), dan loncat waktu. Muat font dulu (`document.fonts.load(...)` lalu `document.fonts.ready`), reset penanda waktu, baru mulai loop; kalau tidak teks "loncat" ganti font.

```js
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp  = (a, b, p) => a + (b - a) * p;
const seg   = (t, t0, t1) => clamp((t - t0) / (t1 - t0)); // terpenting: <t0 → 0, >t1 → 1, tanpa state
const mod   = (n, m) => ((n % m) + m) % m;                // aman untuk negatif (JS % bisa negatif)
```

Easing (implementasi penuh di detail canvas): `linear` p; `outCubic` 1−(1−p)³; `outExpo` 1−2^(−10p); `inOutCubic`; `outBack` overshoot c1=1,70158 (puncak ≈1,10); `outElastic` sinus teredam c4=2π/3. Memilih: masuk layar → `outExpo`/`outCubic`; keluar → easing "in" atau fade; menekankan kata → `outBack`/spring; gerak terus-menerus → `sin()`/`linear`, bukan easing.

Spring: `a = (-k*(x-target) - c*v)/m; v += a*dt; x += v*dt` (semi-implicit Euler, kecepatan dulu). Default k=170, c=14, m=1 berosilasi, puncak ≈1,113, konvergen ke 1. `c` kecil → jelly lama; `c` besar → kaku; redaman kritis ≈ `2*sqrt(k*m)`. `dt` besar membuat pegas meledak (teruji: dt=0,5 tanpa jepit → ≈1e16) — jepit `dt` atau pecah 2–4 substep per frame.

## Layout teks di canvas

Canvas tajam: `dpr = min(devicePixelRatio, 2)`, ukuran piksel `W*dpr × H*dpr`, ukuran tampil tetap `W×H` CSS px, `ctx.setTransform(dpr,0,0,dpr,0,0)` lalu gambar dalam koordinat logis. Hitung ulang saat resize.

Posisi tiap karakter diukur lewat **prefix**: `x_i = measureText(text.slice(0,i)).width + tracking*i`. Mengukur huruf sendiri-sendiri lalu menjumlahkan menghilangkan kerning (pasangan "AV", "To" terlihat bolong); prefix mempertahankan kerning karena browser mengukur string utuh. Pecah teks dengan `[...text]` (per code point), bukan `text[i]`; grapheme kompleks pakai `Intl.Segmenter('id', {granularity:'grapheme'})`. **Cache layout di luar render** — hitung ulang hanya saat teks/font/ukuran berubah.

## Teknik canvas (parameter kunci; kode penuh di detail canvas)

- **Reveal per karakter**: `start = t0 + i*per` (per≈0,04), `p = outExpo(seg(t,start,start+dur))` (dur≈0,6), `alpha = p`, y dari `baseline + (1-p)*30`. Variasi satu baris: dari atas, skala/rotasi masuk (translate dulu), urutan acak ber-seed. Lewati spasi dan p≤0; selalu reset `globalAlpha = 1`.
- **Mask reveal**: klip kotak setinggi satu baris (`baseline - lineH*0.85`, tinggi `lineH`), teks naik `(1-p)*lineH` dari balik garis. Bersih dan serius — judul dokumenter/berita. Bungkus `save()/restore()` agar klip tidak bocor.
- **Typewriter**: `n = clamp(floor((t-t0)*cps), 0, len)`, cps≈18; kursor berkedip periode 1 detik dan selalu nyala saat mengetik; posisi kursor = lebar teks tampil. Bunyi klik per karakter baru dengan pitch sedikit berbeda (deteksi perubahan `n`).
- **Hit on the beat**: `d = t - tHit`; skala `1 + 0.5*exp(-9d)*cos(28d)` (mulai 1,5×, meredam ke 1), getar `exp(-14d)*10` dengan sin/cos frekuensi beda (deterministik, tanpa random), kilat `exp(-20d)*0.35` digambar pemanggil sebagai overlay putih. Hanya untuk **kata kunci** — kalau semua kata memukul, tak ada yang penting.
- **Wave**: `y = baseline + sin(t*speed + i*phase)*amp` (amp≈14, speed≈3, phase≈0,5); selisih fase antar huruf membuat gelombang berjalan. Masuk perlahan: kalikan amp dengan `seg`.
- **Tracking animasi**: tracking dari −2 ke 18 px selama 2–4 detik `outCubic`; `x = posisiDasar + tr*i` sehingga tidak perlu ukur ulang tiap frame.
- **Word swap**: jendela klip selebar kata terpanjang; siklus `every`≈1,6 detik, transisi 0,45 detik di awal siklus — kata lama naik keluar sambil memudar, kata baru naik dari bawah; siklus pertama langsung tampil.
- **Text on path**: tiap karakter ditaruh di titik jalur dan diputar sebesar arah singgung. Lingkaran: jatah sudut `dTheta = lebarHuruf/r`, posisi polar, rotasi `mid + π/2`; sudut −π/2 = puncak, bertambah searah jarum jam (y canvas ke bawah). Jalur SVG umum: `getTotalLength()`/`getPointAtLength()`, singgung dari `atan2` dua titik ±0,5 px. Jangkar tengah baseline lebih halus di tikungan tajam daripada ujung kiri.
- **Partikel dari teks**: gambar teks ke canvas tersembunyi (`willReadFrequently`), baca semua piksel sekali, ambil titik tiap `step`≈4 px yang alpha-nya >128 (indeks `(y*W+x)*4+3`). Tiap partikel punya rumah, titik sebar acak ber-seed (jarak 150–600), jeda unik 0–0,5; assemble = lerp sebar→rumah dengan `outCubic`, `reverse` = disintegrasi. Partikel `fillRect` 2×2; ribuan masih lancar di canvas 2D, di atas ±20 ribu pindah WebGL/WebGPU/PixiJS. Versi interaktif: pegas ke rumah (K=60, C=9) + tolak mouse (radius 90, gaya 4000).
- **Blur per huruf**: jangan `ctx.filter='blur()'` per huruf per frame (mahal, ~0,7 ms/panggilan di 1080p menurut catatan sumber). Render sekali ke sprite pada level blur [0; 1,5; 4; 9; 18], cache dengan kunci tampilan `font|huruf|warna|blur` (bukan waktu), padding `blur*2.5+2`, bekukan `transferToImageBitmap()`, lalu `drawImage` level terdekat.

## DOM/CSS, GSAP, variable font, SVG (kode di detail DOM)

DOM cocok untuk web biasa: teks tetap bisa diseleksi, dibaca screen reader, responsif. Pecah jadi kata lalu karakter: pembungkus kata `inline-block; white-space:nowrap` mencegah baris patah di tengah kata, spasi asli antar kata, `aria-label` teks utuh di elemen dan `aria-hidden` pada span, indeks karakter disimpan di variabel CSS `--i`. Stagger CSS: `animation-delay: calc(var(--i)*40ms)`, kurva `cubic-bezier(0.16,1,0.3,1)` ≈ outExpo, `forwards`. Animasikan hanya `transform`/`opacity` (GPU); hindari `top/left/width`. Hormati `prefers-reduced-motion`: tampilkan langsung.

GSAP SplitText: pecah `words, chars` (jangan hanya `chars`, pemotongan baris jadi aneh), `gsap.from` dengan `y:100, autoAlpha:0, ease:'expo.out', stagger:0.05`. Reveal per baris: `type:'lines, words', mask:'lines', autoSplit:true` dan `onSplit` **mengembalikan** animasinya agar GSAP menyinkronkan ulang setelah re-split (3.13+). Pecah hanya yang dibutuhkan; `revert()` mengembalikan HTML asli.

Variable font: satu file, sumbu `wght/wdth/slnt/ital/opsz` + kustom. Deklarasikan rentang di `@font-face` (`font-weight: 100 900`), daftarkan `@property --wght` sebagai `<number>` **sebelum** animasi agar interpolasi mulus (animasi string `font-variation-settings` langsung bisa loncat). Tulis **semua** sumbu dalam satu deklarasi `font-variation-settings` — menulis sebagian mereset sumbu lain. Ada sumbu `opsz` → `font-optical-sizing: none` saat menganimasikan bobot. **Canvas `ctx.font` tidak mendukung sumbu variable font**: pakai beberapa bobot tetap, atau render teks DOM di atas canvas. Dari JS: `el.style.setProperty('--wght', lerp(200,900,p))`; bobot bergelombang per huruf `500 + sin(t*2 + i*0.4)*400`.

SVG stroke ("ditulis"): `fill:transparent`, `stroke-dasharray/dashoffset` lebih besar dari panjang kontur, animasikan offset ke 0 lalu isi warna menyusul. Panjang kontur tepat hanya dari teks yang diubah jadi path + `getTotalLength()`; CSS murni tidak bisa menghitungnya.

## Keputusan desain & timing

1. Muat font sebelum frame pertama; maksimal dua keluarga dengan kontras jelas.
2. Hierarki: satu frasa utama per frame, sisanya jelas lebih kecil.
3. Safe zone 5–8% dari tepi; video vertikal beri ruang lebih di bawah (UI platform).
4. Waktu baca: **detik = jumlah kata × 0,3 + 1**. Kurang dari itu penonton tidak sempat membaca.
5. Kontras: jangan di area paling terang/ramai; beri latar gelap tipis/blur di belakang baris.
6. Satu efek, satu tujuan: reveal untuk narasi, hit untuk penekanan, wave untuk suasana.
7. Aksesibilitas: `prefers-reduced-motion` + teks asli untuk screen reader.

**Gerak mengikuti makna kata** yang membedakan profesional dari generik: *jatuh* turun berakselerasi lalu memantul (`v*=-0.4` di lantai); *tumbuh* skala `outBack` pelan dari bawah; *sunyi* muncul 2–3 detik, alpha maks 0,7, tanpa getar; *ledakan* partikel terlempar (`reverse`) + kilat; *berat* `inOutCubic` panjang + hit kecil saat mendarat; *cepat* `outExpo` 0,25 detik + jejak alpha rendah; *mengambang* `sin` lambat amplitudo ±6.

## Cues, timeline, noise, audio/export, morph (kode di detail advanced)

Pisahkan isi dan gerak: jadwal sebagai data `cues = [{text, t0, t1, fx}]`, efek sebagai fungsi di kamus `FX`; render hanya cue yang jendelanya aktif. Ubah timing cukup edit angka; bisa diisi dari timestamp audio/subtitle. Tampilkan 2–5 kata sekali waktu, tekankan kata kunci dengan bobot/ukuran, bukan warna terus-menerus.

Timeline mini (tanpa GSAP): `at(t0,dur,fn)` absolut, `then(dur,fn,gap)` sesudah item terakhir (gap negatif = tumpang tindih), item menerima progress `seg` 0..1 + state + waktu lokal, item lewat tetap dipanggil dengan p=1. **State dibuat segar tiap frame** (`const s = {...}`), kalau tidak item yang belum mulai membawa nilai lama dari putaran loop. Pisahkan menghitung state dan menggambar.

Noise untuk gerak organik: nilai acak mulus dan deterministik (kisi 256 nilai ber-seed, interpolasi smootherstep), `fbm` menumpuk oktaf (amp ×0,5, freq ×2) untuk detail. Mengambang per huruf: offset noise berbeda per huruf dan per sumbu; glitch: input `floor(t*12)` agar nilai loncat 12×/detik tapi tetap deterministik. Amplitudo 2–8 px terasa hidup, di atas itu mabuk; teks yang harus dibaca kurangi.

Audio sebagai jam: `render(audio.currentTime)` — visual ikut pause/seek/loop, scrub langsung benar. Deteksi beat sederhana: energi rata-rata kuadrat per jendela 1024 sampel, beat bila energi > rata-rata ~1 detik terakhir × 1,5 dan berjarak ≥0,25 detik, masa pemanasan tanpa riwayat dilewati (suara pertama bukan beat palsu); denyut `exp(-(t-beatTerakhir)*8)`, mis. skala `1 + 0.15*pulse`. Batas jujur: resolusi ±23 ms, hanya lonjakan energi — bagus untuk drum/klik tegas, kurang akurat musik padat; presisi tertinggi tulis array `beats` manual dari editor audio.

Export video: `render(f/fps)` per frame → PNG `frame_%05d.png` → `ffmpeg -framerate 30 -i frame_%05d.png -i lagu.mp3 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest hasil.mp4`. Font harus siap sebelum frame pertama dan fps render = `-framerate`. Browser bisa memblokir ratusan unduhan beruntun; produksi lebih nyaman kirim blob ke server lokal kecil.

Morph teks: pemetaan per indeks — huruf sama meluncur ke posisi baru tetap solid, huruf beda cross-fade vertikal ±12 px, huruf kelebihan memudar/muncul. Tidak pintar mencari huruf sama di posisi lain; untuk itu cocokkan dengan LCS lalu pecah jadi tetap/masuk/keluar.

Contoh lengkap siap jalan (reveal + hit + gelombang subjudul, loop 7 detik) dan latihan Level 1–7 ada di detail contoh. Pelajaran responsifnya: **ukuran font dan jarak harus ikut skala layar** (satuan `U = min(W/600, H/560, 1.2)`, `build()` ulang saat resize, `meta viewport`), bukan hanya posisinya — versi awal di layar 390 px judulnya 118% dan subjudul 129% lebar layar. Ukuran keberhasilan latihan: bisa menjelaskan kenapa tiap angka ada, bukan sekadar menyalin.

## Performa & jebakan umum

Prinsip: **hitung berat sekali, gambar ringan tiap frame** — layout, sprite, titik partikel di luar loop.

| Masalah | Sebab → solusi |
|---|---|
| Teks loncat ganti font | font belum dimuat → `fonts.load` + `fonts.ready` sebelum frame pertama |
| Animasi melompat setelah pindah tab | `dt` besar → jepit 1/30 |
| Huruf bolong "AV", "To" | ukur per huruf → ukur prefix |
| Spasi/emoji pecah | `text[i]` UTF-16 → `[...text]` / `Intl.Segmenter` |
| Frame drop blur huruf | `ctx.filter` per frame → cache sprite blur |
| Render beda tiap run | `Math.random()` di render → `mulberry32` ber-seed |
| Semua jadi transparan | lupa reset → `globalAlpha = 1` setelah efek |
| Klip/transform bocor | lupa `save/restore` → bungkus tiap efek |
| Buram di retina | bukan HiDPI → setup `devicePixelRatio` |
| Pegas meledak | `dt` besar → jepit/substep |
| DOM lambat ratusan huruf | layout/reflow → hanya `transform`/`opacity`, atau canvas |

## Cheat sheet rumus

```
progress        p = clamp((t - t0) / (t1 - t0))
stagger         start_i = t0 + i * jeda
fade+geser      alpha = p ; y = y0 + (1 - p) * jarak
skala pegas     s = 1 + A * e^(-k*d) * cos(w*d)        (d = waktu sejak hit)
gelombang       y = base + sin(t*kecepatan + i*fase) * amplitudo
lingkaran       x = cx + r*cos(a) ; y = cy + r*sin(a) ; rotasi = a + π/2
busur huruf     dTheta = lebarHuruf / r
singgung jalur  ang = atan2(p1.y - p0.y, p1.x - p0.x)
pegas           a = (-k*(x - target) - c*v) / m ; v += a*dt ; x += v*dt
waktu baca      detik = jumlahKata * 0.3 + 1
indeks piksel   alpha = data[(y*W + x)*4 + 3]
```

## Status uji (ringkas; tabel penuh di detail validasi)

Logika dan matematika kode teruji di Node.js v22 dengan canvas mock (26 blok JS + contoh lengkap), dan contoh lengkap teruji di Chromium 159 via Playwright pada 3 ukuran layar termasuk rotasi 390×844↔844×390; tabel hasil dan perbaikan dari pengujian (beat palsu awal lagu, subjudul tergambar alpha 0 sebelum waktunya, state timeline segar tiap frame, responsivitas skala `U`) ada di detail validasi.

**Belum diuji:** ponsel/GPU sungguhan (FPS headless ±60 tidak mewakili), animasi CSS, GSAP SplitText, variable font, `decodeAudioData`, export `toBlob`, beban ribuan partikel. Impact/Arial Black tidak ada di lingkungan uji sehingga tampil font cadangan sans-serif; tampilan di perangkat bisa sedikit berbeda. Kode disusun ulang untuk belajar — uji di browser sebelum produksi, sesuaikan nama font dan jalur file.

## Detail Files

- `~/memory/topics/motion-typography-code-canvas.md` — kode per baris fondasi waktu/matematika, layout canvas, dan semua teknik canvas (reveal, mask, typewriter, hit, wave, tracking, word swap, text on path, partikel, sprite blur); buka dengan `muse.read` saat menulis/memperbaiki kode canvas.
- `~/memory/topics/motion-typography-code-dom.md` — kode per baris split text DOM/CSS, GSAP SplitText, variable font, SVG stroke; buka saat mengimplementasikan jalur non-canvas.
- `~/memory/topics/motion-typography-code-example.md` — contoh HTML lengkap siap jalan dan latihan bertahap Level 1–7; buka saat butuh contoh utuh atau urutan latihan.
- `~/memory/topics/motion-typography-code-advanced.md` — kode per baris cues, timeline mini, noise/fbm, sinkron audio, deteksi beat, export frame, morph teks; buka saat mengimplementasikan salah satunya.
- `~/memory/topics/motion-typography-code-validation.md` — tabel hasil uji Node/Chromium, perbaikan dari pengujian, yang belum diuji, dan daftar sumber riset lengkap; buka saat memeriksa klaim teruji atau menelusuri sumber.
