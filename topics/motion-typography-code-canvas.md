# Motion Typography — Kode Canvas Per Baris (detail)

Detail dari `motion-typography-code.md`: fondasi waktu/matematika, layout canvas, dan semua teknik canvas dengan komentar per baris. Buka saat menulis/memperbaiki kode canvas-nya, bukan untuk aturan ringkasnya.

## 2. Fondasi waktu & matematika

### 2.1 Loop animasi dengan delta time

```js
let last = performance.now();                       // simpan waktu frame sebelumnya (ms)
let t = 0;                                          // jam animasi dalam detik, mulai dari 0

function frame(now) {                               // requestAnimationFrame memberi timestamp 'now' (ms)
  const dt = Math.min((now - last) / 1000, 1 / 30); // selisih ms → detik; dibatasi 1/30 agar tab yang lama ditinggal tidak membuat animasi melompat
  last = now;                                       // geser penanda waktu ke frame ini
  t += dt;                                          // majukan jam animasi sebesar dt
  render(t, dt);                                    // gambar frame berdasarkan t (dan dt untuk fisika)
  requestAnimationFrame(frame);                     // minta browser memanggil lagi di frame berikutnya
}

document.fonts.load('700 120px "Oswald"')           // paksa font dimuat (font web baru dimuat saat dipakai pertama kali)
  .then(() => document.fonts.ready)                 // tunggu sampai semua font siap, kalau tidak teks "loncat" ganti font
  .then(() => {                                     // setelah font pasti ada:
    last = performance.now();                       // reset penanda waktu agar dt pertama tidak besar
    requestAnimationFrame(frame);                   // mulai loop
  });
```

Logika kunci: **pakai `t` hasil akumulasi `dt`, bukan `Date.now()` mentah** — supaya kamu bisa pause, slow-motion (`t += dt * 0.25`), atau loncat waktu.

### 2.2 Helper dasar

```js
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)); // jepit v ke rentang [a,b] supaya progress tidak bocor <0 atau >1
const lerp  = (a, b, p) => a + (b - a) * p;                      // interpolasi linear: p=0 → a, p=1 → b
const seg   = (t, t0, t1) => clamp((t - t0) / (t1 - t0));        // ubah waktu jadi progress 0..1 di jendela [t0,t1]
const mod   = (n, m) => ((n % m) + m) % m;                       // modulo yang aman untuk angka negatif (JS '%' bisa negatif)
```

`seg` adalah fungsi terpenting: sebelum `t0` hasilnya 0 (belum mulai), sesudah `t1` hasilnya 1 (sudah selesai).
Itu sebabnya satu `render(t)` bisa mengatur puluhan elemen tanpa state.

### 2.3 Easing

```js
const ease = {
  linear:   p => p,                                              // konstan; untuk rotasi tetap atau scrub
  outCubic: p => 1 - Math.pow(1 - p, 3),                         // cepat di awal, melambat halus; default aman untuk UI
  outExpo:  p => (p === 1 ? 1 : 1 - Math.pow(2, -10 * p)),       // sangat cepat lalu "mendarat" lembut; favorit reveal teks
  inOutCubic: p => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2), // lambat-cepat-lambat; untuk perpindahan antar posisi
  outBack:  p => {                                               // melewati target sedikit lalu kembali (overshoot)
    const c1 = 1.70158, c3 = c1 + 1;                             // c1 = kekuatan overshoot; c3 dipakai supaya p=1 tepat bernilai 1
    return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2);// polinomial yang melengkung melewati 1 lalu turun ke 1
  },
  outElastic: p => {                                             // memantul seperti pegas
    if (p === 0 || p === 1) return p;                            // ujung harus persis 0 dan 1
    const c4 = (2 * Math.PI) / 3;                                // frekuensi osilasi
    return Math.pow(2, -10 * p) * Math.sin((p * 10 - 0.75) * c4) + 1; // sinus diredam eksponensial
  },
};
```

Panduan memilih:

- **Masuk layar** → `outExpo` / `outCubic` (cepat lalu mengendap).
- **Keluar layar** → easing "in" (lambat lalu cepat) atau cukup fade.
- **Menekankan kata** → `outBack` atau spring.
- **Gerak terus-menerus (wave, rotasi)** → `sin()` atau `linear`, bukan easing.

### 2.4 Spring (fisika pegas)

```js
function makeSpring(target = 1, k = 170, c = 14, m = 1) {  // k=kekakuan, c=redaman, m=massa
  return { x: 0, v: 0, target, k, c, m };                  // x=posisi, v=kecepatan, target=tujuan
}

function stepSpring(s, dt) {
  const force = -s.k * (s.x - s.target) - s.c * s.v;       // hukum Hooke (tarik ke target) dikurangi gesekan sebanding kecepatan
  const a = force / s.m;                                   // F = m·a → a = F/m
  s.v += a * dt;                                           // update kecepatan DULU (semi-implicit Euler; lebih stabil daripada kebalikannya)
  s.x += s.v * dt;                                         // baru update posisi memakai kecepatan terbaru
  return s.x;                                              // kembalikan posisi terkini
}
```

Aturan praktis: `c` kecil → bergoyang lama (jelly); `c` besar → kaku/tanpa pantulan.
Redaman kritis ≈ `2 * Math.sqrt(k * m)`; di bawah itu pegas berosilasi. `dt` besar bisa membuat pegas "meledak",
jadi selalu jepit `dt` (lihat 2.1) atau pecah jadi beberapa langkah kecil.

---

## 3. Layout teks di canvas

### 3.0 Setup canvas tajam (HiDPI)

```js
const cv = document.getElementById('c');            // ambil elemen <canvas>
const ctx = cv.getContext('2d');                    // konteks gambar 2D
let W, H;                                           // ukuran logis (CSS px) yang dipakai semua perhitungan

function resize() {
  const dpr = Math.min(window.devicePixelRatio || 1, 2); // rasio piksel layar; dibatasi 2 supaya tidak berat di layar 3x
  W = window.innerWidth;                            // lebar logis = lebar jendela
  H = window.innerHeight;                           // tinggi logis = tinggi jendela
  cv.width = W * dpr;                               // resolusi piksel nyata (lebih besar = lebih tajam)
  cv.height = H * dpr;                              // idem untuk tinggi
  cv.style.width = W + 'px';                        // ukuran tampil tetap W (CSS px)
  cv.style.height = H + 'px';                       // idem untuk tinggi
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);           // skala semua gambar sebesar dpr, jadi kita tetap menggambar dalam koordinat logis
}
window.addEventListener('resize', resize);          // hitung ulang saat jendela berubah
resize();                                           // panggil sekali di awal
```

### 3.1 Mengukur posisi tiap karakter (tanpa merusak kerning)

```js
function layoutLine(ctx, text, font, tracking = 0) {
  ctx.font = font;                                  // set font dulu, karena measureText bergantung font aktif
  const chars = [...text];                          // spread memecah per code point (aman untuk emoji sederhana, beda dengan text[i])
  const out = [];                                   // hasil: daftar {ch, x, w}
  let prefix = '';                                  // teks dari awal sampai karakter sebelum i
  for (let i = 0; i < chars.length; i++) {
    const x = ctx.measureText(prefix).width + tracking * i;  // posisi x karakter i = lebar semua karakter sebelumnya (kerning ikut terhitung) + tracking
    const w = ctx.measureText(chars[i]).width;      // lebar karakter ini saja (untuk pusat rotasi / jatah di jalur)
    out.push({ ch: chars[i], x, w });               // simpan
    prefix += chars[i];                             // tambahkan karakter ke prefix untuk iterasi berikutnya
  }
  const width = ctx.measureText(text).width + tracking * Math.max(0, chars.length - 1); // lebar total baris termasuk tracking
  return { chars: out, width };                     // kembalikan layout
}
```

Kenapa **prefix**? Kalau tiap huruf diukur sendiri lalu dijumlahkan, pasangan seperti "AV" kehilangan kerning dan terlihat bolong.
Mengukur prefix `text.slice(0, i)` mempertahankan kerning karena browser mengukur string utuh.

**Cache layout.** Layout hanya berubah saat teks/font/ukuran berubah. Hitung sekali di luar `render`, jangan tiap frame.

---

## 4. Teknik di canvas

### 4.1 Reveal per karakter (stagger + easing)

```js
function revealLine(ctx, L, font, color, cx, baseline, t, t0, per = 0.04, dur = 0.6) {
  ctx.font = font;                                  // font harus di-set lagi karena state ctx bisa berubah di antara pemanggilan
  ctx.fillStyle = color;                            // warna isi huruf
  ctx.textAlign = 'left';                           // kita hitung x sendiri dari layout, jadi rata-kiri paling sederhana
  ctx.textBaseline = 'alphabetic';                  // baseline huruf = acuan vertikal yang konsisten
  const left = cx - L.width / 2;                    // x awal agar seluruh baris berpusat di cx
  L.chars.forEach((c, i) => {                       // iterasi tiap karakter dengan indeksnya
    if (c.ch === ' ') return;                       // spasi tidak perlu digambar
    const start = t0 + i * per;                     // STAGGER: karakter ke-i mulai i*per detik lebih lambat
    const p = ease.outExpo(seg(t, start, start + dur)); // progress karakter ini setelah easing (0 → 1)
    if (p <= 0) return;                             // belum mulai → lewati agar tidak menggambar apa-apa
    ctx.globalAlpha = p;                            // fade-in mengikuti progress
    ctx.fillText(c.ch, left + c.x, baseline + (1 - p) * 30); // geser dari 30px di bawah menuju baseline saat p=1
  });
  ctx.globalAlpha = 1;                              // WAJIB dikembalikan, kalau tidak semua gambar berikutnya ikut transparan
}
```

Variasi dengan mengganti satu baris:

- Dari atas: `baseline - (1 - p) * 30`
- Skala masuk: bungkus `ctx.save(); ctx.translate(x, y); ctx.scale(p, p); ... ctx.restore();`
- Rotasi masuk: `ctx.rotate((1 - p) * 0.4)` setelah translate.
- Acak urutan: ganti `i` dengan `order[i]` dari array hasil shuffle ber-seed.

### 4.2 Mask reveal (teks naik dari balik garis)

```js
function maskReveal(ctx, text, font, color, x, baseline, lineH, t, t0, dur = 0.7) {
  ctx.font = font;                                  // set font agar measureText akurat
  const w = ctx.measureText(text).width;            // lebar teks untuk menentukan lebar jendela klip
  const p = ease.outExpo(seg(t, t0, t0 + dur));     // progress dengan easing
  ctx.save();                                       // simpan state supaya clip tidak bocor ke gambar lain
  ctx.beginPath();                                  // mulai path baru untuk area klip
  ctx.rect(x - 4, baseline - lineH * 0.85, w + 8, lineH); // kotak "jendela" setinggi satu baris; hanya yang di dalam kotak terlihat
  ctx.clip();                                       // aktifkan klip: gambar di luar kotak dibuang
  ctx.fillStyle = color;                            // warna teks
  ctx.fillText(text, x, baseline + (1 - p) * lineH);// saat p=0 teks sepenuh tinggi baris di bawah jendela (tak terlihat); p=1 pas di baseline
  ctx.restore();                                    // lepas klip
}
```

Hasilnya bersih dan "serius" — cocok untuk judul dokumenter/berita.

### 4.3 Typewriter + kursor berkedip

```js
function typewriter(ctx, text, font, color, x, y, t, t0, cps = 18) {
  const chars = [...text];                          // pecah per karakter agar aman untuk karakter non-ASCII
  const n = clamp(Math.floor((t - t0) * cps), 0, chars.length); // jumlah karakter tampil = waktu * karakter-per-detik, dijepit
  const shown = chars.slice(0, n).join('');         // potong teks sampai karakter ke-n
  ctx.font = font;                                  // set font
  ctx.fillStyle = color;                            // set warna
  ctx.textAlign = 'left';                           // rata kiri supaya kursor mudah dihitung
  ctx.textBaseline = 'alphabetic';                  // acuan vertikal
  ctx.fillText(shown, x, y);                        // gambar teks yang sudah terketik
  const typing = n < chars.length;                  // masih mengetik?
  const blinkOn = ((t - t0) % 1) < 0.5;             // periode kedip 1 detik: setengah detik nyala, setengah mati
  if (typing || blinkOn) {                          // saat mengetik kursor selalu nyala (seperti editor asli)
    const cw = ctx.measureText(shown).width;        // lebar teks yang tampil = posisi kursor
    ctx.fillRect(x + cw + 3, y - 60, 4, 70);        // kursor berupa balok tipis; angka 60/70 disesuaikan dengan ukuran font
  }
}
```

Tips: ketuk bunyi "klik" tiap karakter baru dengan pitch sedikit berbeda agar tidak monoton — deteksi dengan membandingkan `n` frame ini dan frame lalu.

### 4.4 Hit on the beat (skala + getar + kilat)

```js
function hitWord(ctx, word, font, color, cx, cy, t, tHit) {
  const d = t - tHit;                               // waktu sejak "pukulan"
  if (d < 0) return 0;                              // belum waktunya → tidak ada kilat
  const scale = 1 + 0.5 * Math.exp(-d * 9) * Math.cos(d * 28); // dimulai 1.5x lalu berosilasi dan meredam ke 1 (pegas teredam bentuk tertutup)
  const shake = Math.exp(-d * 14) * 10;             // amplitudo getar meluruh lebih cepat dari skala
  const ox = Math.sin(d * 130) * shake;             // getar horizontal deterministik (tanpa random)
  const oy = Math.cos(d * 110) * shake;             // getar vertikal dengan frekuensi beda agar tidak simetris
  ctx.save();                                       // isolasi transformasi
  ctx.translate(cx + ox, cy + oy);                  // pindahkan titik asal ke posisi kata + getar
  ctx.scale(scale, scale);                          // skala dari titik tengah karena asal sudah di tengah
  ctx.font = font;                                  // font kata
  ctx.fillStyle = color;                            // warna kata
  ctx.textAlign = 'center';                         // pusat horizontal di titik asal
  ctx.textBaseline = 'middle';                      // pusat vertikal di titik asal
  ctx.fillText(word, 0, 0);                         // gambar di (0,0) karena sudah ditranslate
  ctx.restore();                                    // kembalikan transformasi
  return Math.exp(-d * 20) * 0.35;                  // kembalikan intensitas kilat; pemanggil yang menggambar overlay putih
}

// pemakaian di render():
// const flash = hitWord(ctx, 'BOOM', FONT, '#fff', W/2, H/2, t, 2.0);
// if (flash > 0.01) { ctx.fillStyle = `rgba(255,255,255,${flash})`; ctx.fillRect(0, 0, W, H); }
```

Aturan desain: pakai hanya di **kata kunci**. Kalau semua kata "memukul", tidak ada yang terasa penting.

### 4.5 Wave (gelombang berjalan)

```js
function waveLine(ctx, L, font, color, cx, baseline, t, amp = 14, speed = 3, phase = 0.5) {
  ctx.font = font;                                  // set font
  ctx.fillStyle = color;                            // set warna
  ctx.textAlign = 'left';                           // x dihitung dari layout
  ctx.textBaseline = 'alphabetic';                  // acuan baseline
  const left = cx - L.width / 2;                    // titik mulai agar baris berpusat
  L.chars.forEach((c, i) => {
    const y = baseline + Math.sin(t * speed + i * phase) * amp; // sin(waktu + indeks*fase): selisih fase antar huruf membuat gelombang "berjalan"
    ctx.fillText(c.ch, left + c.x, y);              // gambar huruf di tinggi masing-masing
  });
}
```

`speed` = kecepatan gelombang, `phase` = kerapatan gelombang (besar → lebih rapat), `amp` = tinggi gelombang.
Mau masuk perlahan? Kalikan `amp` dengan `seg(t, t0, t0 + 1)`.

### 4.6 Tracking animasi (huruf merenggang pelan)

```js
function trackingLine(ctx, base, font, color, cx, baseline, t, t0, from = -2, to = 18, dur = 3) {
  // 'base' = layout dengan tracking 0, dihitung sekali di luar
  const p = ease.outCubic(seg(t, t0, t0 + dur));    // progress lambat 2–4 detik terasa sinematik
  const tr = lerp(from, to, p);                     // nilai tracking saat ini (px antar huruf)
  const width = base.width + tr * (base.chars.length - 1); // lebar total baru
  ctx.font = font;                                  // set font
  ctx.fillStyle = color;                            // set warna
  ctx.globalAlpha = seg(t, t0, t0 + 1);             // muncul halus selama 1 detik pertama
  ctx.textAlign = 'left';                           // x manual
  ctx.textBaseline = 'alphabetic';                  // acuan baseline
  base.chars.forEach((c, i) => {
    ctx.fillText(c.ch, cx - width / 2 + c.x + tr * i, baseline); // x = posisi dasar + tr*i, jadi tidak perlu ukur ulang tiap frame
  });
  ctx.globalAlpha = 1;                              // kembalikan alpha
}
```

### 4.7 Word swap (ganti satu kata seperti papan split-flap)

```js
function wordSwap(ctx, words, font, color, x, baseline, lineH, t, every = 1.6, dur = 0.45) {
  ctx.font = font;                                  // set font dulu agar measureText benar
  const maxW = Math.max(...words.map(w => ctx.measureText(w).width)); // lebar kata terpanjang = lebar jendela klip agar tidak terpotong
  const k = Math.floor(t / every);                  // nomor siklus saat ini
  const local = t - k * every;                      // waktu di dalam siklus (0..every)
  const p = k === 0 ? 1 : ease.outCubic(seg(local, 0, dur)); // transisi hanya di awal siklus; siklus pertama langsung tampil
  const cur = words[k % words.length];              // kata sekarang
  const prev = words[mod(k - 1, words.length)];     // kata sebelumnya (mod aman untuk k=0)
  ctx.save();                                       // isolasi klip
  ctx.beginPath();                                  // mulai path klip
  ctx.rect(x - 4, baseline - lineH * 0.85, maxW + 8, lineH); // jendela satu baris
  ctx.clip();                                       // aktifkan klip
  ctx.fillStyle = color;                            // warna teks
  ctx.globalAlpha = 1 - p;                          // kata lama memudar
  ctx.fillText(prev, x, baseline - p * lineH);      // kata lama naik keluar lewat atas jendela
  ctx.globalAlpha = p;                              // kata baru menguat
  ctx.fillText(cur, x, baseline + (1 - p) * lineH); // kata baru naik dari bawah ke baseline
  ctx.restore();                                    // lepas klip (sekaligus reset alpha karena ikut tersimpan)
}
```

### 4.8 Teks mengikuti jalur (text on path)

Prinsipnya: untuk tiap karakter cari **titik** di jalur dan **arah singgung** di titik itu, lalu putar karakter sebesar arah tersebut.

**Versi analitik — lingkaran (paling aman, tanpa DOM):**

```js
function textOnArc(ctx, text, font, color, cx, cy, r, startAngle) {
  ctx.font = font;                                  // set font untuk pengukuran
  ctx.fillStyle = color;                            // warna huruf
  ctx.textAlign = 'center';                         // pusatkan tiap huruf pada titik jalurnya
  ctx.textBaseline = 'alphabetic';                  // baseline menyentuh jalur
  let a = startAngle;                               // sudut tempat karakter berikutnya mulai
  for (const ch of text) {
    const w = ctx.measureText(ch).width;            // lebar huruf = panjang busur yang dibutuhkan
    const dTheta = w / r;                           // panjang busur = r·θ → θ = panjang / r
    const mid = a + dTheta / 2;                     // letakkan huruf di tengah jatah sudutnya
    ctx.save();                                     // isolasi transformasi per huruf
    ctx.translate(cx + r * Math.cos(mid), cy + r * Math.sin(mid)); // titik pada lingkaran (koordinat polar → kartesian)
    ctx.rotate(mid + Math.PI / 2);                  // singgung lingkaran = arah radial + 90°, supaya alas huruf menghadap pusat
    ctx.fillText(ch, 0, 0);                         // gambar di origin yang sudah dipindah+diputar
    ctx.restore();                                  // kembalikan transformasi
    a += dTheta;                                    // maju sebesar jatah sudut huruf tadi
  }
}
// animasi berputar: textOnArc(ctx, 'LINGKARAN • ', font, '#fff', W/2, H/2, 200, t * 0.5 - Math.PI / 2);
```

Catatan: sudut `-π/2` adalah puncak lingkaran (sumbu y canvas menghadap bawah), dan sudut bertambah searah jarum jam.

**Versi umum — jalur SVG apa saja:**

```js
function textOnPath(ctx, pathEl, text, font, color, offset = 0) {
  ctx.font = font;                                  // set font
  ctx.fillStyle = color;                            // warna
  ctx.textAlign = 'center';                         // pusat huruf pada titik jalur
  ctx.textBaseline = 'alphabetic';                  // baseline di jalur
  const total = pathEl.getTotalLength();            // panjang jalur dalam px
  let s = offset;                                   // posisi (px sepanjang jalur) untuk huruf berikutnya
  for (const ch of text) {
    const w = ctx.measureText(ch).width;            // jatah panjang huruf
    const mid = s + w / 2;                          // titik tengah jatah
    if (mid > total) break;                         // melewati ujung jalur → berhenti
    if (mid >= 0) {                                 // huruf yang belum masuk jalur (offset negatif) dilewati
      const p0 = pathEl.getPointAtLength(Math.max(0, mid - 0.5)); // titik sedikit sebelum
      const p1 = pathEl.getPointAtLength(Math.min(total, mid + 0.5)); // titik sedikit sesudah
      const ang = Math.atan2(p1.y - p0.y, p1.x - p0.x); // arah garis lurus kecil antara dua titik = arah singgung
      const p = pathEl.getPointAtLength(mid);       // titik tepat untuk menaruh huruf
      ctx.save();                                   // isolasi
      ctx.translate(p.x, p.y);                      // pindah ke titik jalur
      ctx.rotate(ang);                              // putar mengikuti singgung
      ctx.fillText(ch, 0, 0);                       // gambar
      ctx.restore();                                // kembalikan
    }
    s += w;                                         // maju sepanjang lebar huruf
  }
}
// animasi "teks berjalan di jalur": offset = lerp(-lebarTeks, panjangJalur, seg(t, 0, 4))
```

Pilihan penjangkaran yang diangkat dokumentasi rendering teks-di-jalur: titik jangkar bisa ujung kiri baseline atau **tengah baseline**.
Tengah baseline (seperti di atas) lebih halus di tikungan tajam.

### 4.9 Partikel dari teks (assemble / disintegrate)

**Langkah 1 — ambil titik dari piksel teks:**

```js
function sampleText(text, font, W, H, step = 4) {
  const off = document.createElement('canvas');     // kanvas tersembunyi khusus untuk dibaca pikselnya
  off.width = W; off.height = H;                    // ukuran sama dengan area target
  const o = off.getContext('2d', { willReadFrequently: true }); // beri tahu browser bahwa kita akan sering membaca piksel
  o.font = font;                                    // font yang akan di-sampling
  o.textAlign = 'center';                           // pusat horizontal
  o.textBaseline = 'middle';                        // pusat vertikal
  o.fillStyle = '#fff';                             // warna isi apa saja; yang kita baca hanya alpha
  o.fillText(text, W / 2, H / 2);                   // gambar teks di tengah
  const d = o.getImageData(0, 0, W, H).data;        // baca SEMUA piksel sekali (jauh lebih cepat daripada getImageData per piksel)
  const pts = [];                                   // hasil titik
  for (let y = 0; y < H; y += step) {               // loncat tiap 'step' px agar jumlah partikel terkendali
    for (let x = 0; x < W; x += step) {
      if (d[(y * W + x) * 4 + 3] > 128) pts.push({ x, y }); // indeks alpha = (baris*lebar+kolom)*4+3; >128 berarti "di dalam huruf"
    }
  }
  return pts;                                       // daftar posisi rumah partikel
}
```

**Langkah 2 — random ber-seed (supaya deterministik):**

```js
function mulberry32(seed) {                         // generator acak kecil yang hasilnya selalu sama untuk seed sama
  return function () {
    seed |= 0;                                      // paksa ke integer 32-bit
    seed = (seed + 0x6D2B79F5) | 0;                 // geser state dengan konstanta besar
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); // campur bit supaya sebaran merata
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; // pencampuran tahap kedua
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;   // ubah ke pecahan 0..1
  };
}
```

**Langkah 3 — partikel yang berkumpul (dan sebaliknya hancur):**

```js
function makeDots(points, seed = 7) {
  const rnd = mulberry32(seed);                     // acak ber-seed
  return points.map(p => {
    const a = rnd() * Math.PI * 2;                  // arah sebar acak (radian)
    const r = 150 + rnd() * 450;                    // jarak sebar acak
    return { hx: p.x, hy: p.y, sx: p.x + Math.cos(a) * r, sy: p.y + Math.sin(a) * r, d: rnd() * 0.5 }; // rumah, titik awal tersebar, jeda unik 0..0.5
  });
}

function drawAssemble(ctx, dots, t, t0, dur = 1.6, reverse = false) {
  ctx.fillStyle = '#fff';                           // warna partikel
  for (const d of dots) {
    let p = ease.outCubic(seg(t, t0 + d.d, t0 + d.d + dur)); // tiap partikel punya jeda sendiri → tampak organik
    if (reverse) p = 1 - p;                         // reverse = disintegrasi: dari bentuk huruf ke serpihan
    const x = lerp(d.sx, d.hx, p);                  // posisi x antara titik sebar dan rumah
    const y = lerp(d.sy, d.hy, p);                  // posisi y idem
    ctx.globalAlpha = reverse ? p : 0.3 + 0.7 * p;  // memudar saat terbang pergi (disintegrasi)
    ctx.fillRect(x, y, 2, 2);                       // partikel 2x2 px (fillRect jauh lebih murah daripada arc)
  }
  ctx.globalAlpha = 1;                              // kembalikan alpha
}
```

**Versi interaktif (pegas + tolak mouse):**

```js
function updateDots(dots, dt, mouse) {
  const K = 60, C = 9, R = 90, F = 4000;            // kekakuan, redaman, radius pengaruh mouse, kekuatan dorong
  for (const d of dots) {
    d.x ??= d.sx; d.y ??= d.sy; d.vx ??= 0; d.vy ??= 0; // inisialisasi state saat pertama kali
    let ax = (d.hx - d.x) * K - d.vx * C;           // percepatan x: tarik ke rumah dikurangi redaman
    let ay = (d.hy - d.y) * K - d.vy * C;           // percepatan y: sama
    const dx = d.x - mouse.x, dy = d.y - mouse.y;   // vektor dari mouse ke partikel
    const dist = Math.hypot(dx, dy) + 0.001;        // jarak; +0.001 mencegah bagi nol
    if (dist < R) {                                 // hanya partikel dalam radius yang terdorong
      const f = (1 - dist / R) * F;                 // makin dekat makin kuat
      ax += (dx / dist) * f;                        // arah dorong = vektor satuan menjauhi mouse
      ay += (dy / dist) * f;                        // idem sumbu y
    }
    d.vx += ax * dt; d.vy += ay * dt;               // integrasi kecepatan
    d.x += d.vx * dt; d.y += d.vy * dt;             // integrasi posisi
  }
}
```

Catatan performa: ribuan partikel + `fillRect` masih lancar di 2D canvas; di atas ±20 ribu pindah ke WebGL/WebGPU/PixiJS.

### 4.10 Blur per huruf (jebakan performa)

Jangan set `ctx.filter = 'blur()'` per huruf per frame — itu mahal (urutan ~0,7 ms per panggilan di 1080p menurut catatan sumber).
Solusi: **render sekali ke sprite**, simpan beberapa tingkat blur, lalu `drawImage` tingkat terdekat.

```js
const BLUR_LEVELS = [0, 1.5, 4, 9, 18];             // hanya beberapa level; mata tidak bisa membedakan lebih rapat dari ini
const nearestBlur = b => BLUR_LEVELS.reduce((best, v) => Math.abs(v - b) < Math.abs(best - b) ? v : best, 0); // pilih level terdekat
const cache = new Map();                            // kunci = tampilan (font|huruf|warna|blur), BUKAN waktu

function glyphSprite(font, ch, color, blur) {
  const key = `${font}|${ch}|${color}|${blur}`;     // kunci cache hanya bergantung pada tampilan
  if (!cache.has(key)) {                            // belum pernah dibuat → buat sekali
    const m = new OffscreenCanvas(1, 1).getContext('2d'); // kanvas kecil hanya untuk mengukur
    m.font = font;                                  // set font pengukur
    const mt = m.measureText(ch);                   // ukur huruf
    const asc = Math.ceil(mt.fontBoundingBoxAscent);   // tinggi di atas baseline
    const desc = Math.ceil(mt.fontBoundingBoxDescent); // tinggi di bawah baseline
    const pad = Math.ceil(blur * 2.5) + 2;          // ruang ekstra agar blur tidak terpotong tepi sprite
    const c = new OffscreenCanvas(Math.ceil(mt.width) + pad * 2, asc + desc + pad * 2); // kanvas sprite
    const x = c.getContext('2d');                   // konteks sprite
    x.font = font; x.fillStyle = color;             // samakan font & warna
    if (blur) x.filter = `blur(${blur}px)`;         // blur hanya sekali, saat membuat sprite
    x.fillText(ch, pad, pad + asc);                 // gambar huruf di dalam padding
    cache.set(key, { img: c.transferToImageBitmap(), dx: pad, dy: pad + asc }); // bekukan jadi bitmap agar tidak ada artefak raster setengah jadi
  }
  return cache.get(key);                            // kembalikan sprite + offset jangkar
}
// pemakaian: const g = glyphSprite(font, ch, color, nearestBlur((1 - p) * 12));
//            ctx.drawImage(g.img, x - g.dx, baseline - g.dy);
```
