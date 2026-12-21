# Motion Typography — Contoh Lengkap & Latihan (detail)

Detail dari `motion-typography-code.md`: contoh HTML siap jalan (reveal + hit + gelombang, responsif) dan latihan bertahap Level 1–7. Buka saat butuh contoh utuh atau urutan latihan.

## 14. Contoh lengkap siap jalan (simpan sebagai `.html`)

```html
<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"> <!-- wajib di ponsel: tanpa ini browser memakai lebar virtual ±980px -->
<style>html,body{margin:0;background:#0b0b10}canvas{display:block}</style>
<canvas id="c"></canvas>
<script>
const cv = document.getElementById('c'), ctx = cv.getContext('2d'); // ambil canvas dan konteks
let W, H, U, F1, F2, L1, L2;                                        // ukuran, satuan skala, dua font, dua layout

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));     // jepit nilai
const lerp = (a, b, p) => a + (b - a) * p;                          // interpolasi linear
const seg = (t, a, b) => clamp((t - a) / (b - a));                  // waktu → progress 0..1
const outExpo = p => (p === 1 ? 1 : 1 - Math.pow(2, -10 * p));      // easing keluar eksponensial
const TITLE = 'MOTION', HIT = 'TYPE', SUB = 'bergerak mengikuti makna'; // teks yang dipakai

function layout(text, font, tr = 0){                                // hitung posisi huruf (pakai prefix agar kerning aman)
  ctx.font = font;                                                  // set font untuk pengukuran
  const cs = [...text]; let pre = ''; const out = [];               // pecah huruf, prefix kosong
  cs.forEach((ch, i) => {                                           // tiap huruf
    out.push({ ch, x: ctx.measureText(pre).width + tr * i });       // x = lebar prefix + tracking
    pre += ch;                                                      // tambah ke prefix
  });
  return { chars: out, width: ctx.measureText(text).width + tr * (cs.length - 1) }; // layout + lebar total
}

function build(){                                                   // hitung ulang semua yang bergantung ukuran layar
  U = Math.min(W / 600, H / 560, 1.2);                              // skala dari sisi tersempit; maks 1.2 agar tak raksasa di layar besar
  F1 = `900 ${Math.round(110 * U)}px Impact, "Arial Black", sans-serif`; // font judul ikut skala
  F2 = `700 ${Math.round(38 * U)}px Arial, sans-serif`;             // font subjudul ikut skala
  L1 = layout(TITLE, F1, 4 * U);                                    // layout judul (tracking ikut skala)
  L2 = layout(SUB, F2, 1 * U);                                      // layout subjudul
}

function resize(){                                                  // atur ukuran tajam (HiDPI)
  const dpr = Math.min(devicePixelRatio || 1, 2);                   // rasio piksel maksimal 2
  W = innerWidth; H = innerHeight;                                  // ikuti ukuran jendela
  cv.width = W * dpr; cv.height = H * dpr;                          // resolusi nyata
  cv.style.width = W + 'px'; cv.style.height = H + 'px';            // ukuran tampil
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);                           // skala konteks
  build();                                                          // layout harus dihitung ulang tiap ukuran berubah
}
addEventListener('resize', resize); resize();                       // pasang listener dan jalankan sekali

function render(t){                                                 // gambar satu frame untuk waktu t (murni)
  ctx.fillStyle = '#0b0b10'; ctx.fillRect(0, 0, W, H);              // bersihkan latar
  ctx.textBaseline = 'alphabetic'; ctx.textAlign = 'left';          // acuan teks

  ctx.font = F1; ctx.fillStyle = '#fff';                            // gaya judul
  L1.chars.forEach((c, i) => {                                      // reveal per huruf
    const p = outExpo(seg(t, 0.3 + i * 0.07, 0.3 + i * 0.07 + 0.7));// stagger 0.07 detik
    if (p <= 0) return;                                             // belum mulai
    ctx.globalAlpha = p;                                            // fade-in
    ctx.fillText(c.ch, W / 2 - L1.width / 2 + c.x, H * 0.40 + (1 - p) * 60 * U); // naik dari bawah; jarak ikut skala
  });
  ctx.globalAlpha = 1;                                              // reset alpha

  const d = t - 2.0;                                                // waktu sejak hit di detik 2.0
  if (d >= 0) {                                                     // setelah hit
    const s = 1 + 0.5 * Math.exp(-d * 9) * Math.cos(d * 28);        // skala pegas teredam
    const sh = Math.exp(-d * 14) * 10 * U;                          // getar meluruh (amplitudo ikut skala)
    ctx.save();                                                     // isolasi transformasi
    ctx.translate(W / 2 + Math.sin(d * 130) * sh, H * 0.55 + Math.cos(d * 110) * sh); // posisi + getar
    ctx.scale(s, s);                                                // skala dari tengah
    ctx.font = F1; ctx.fillStyle = '#ffd400'; ctx.textAlign = 'center'; // gaya kata hit
    ctx.fillText(HIT, 0, 38 * U);                                   // gambar kata
    ctx.restore();                                                  // kembalikan transformasi
    const fl = Math.exp(-d * 20) * 0.3;                             // intensitas kilat
    if (fl > 0.01) { ctx.fillStyle = `rgba(255,255,255,${fl})`; ctx.fillRect(0, 0, W, H); } // overlay kilat
  }

  ctx.textAlign = 'left'; ctx.font = F2;                            // gaya subjudul
  const a = seg(t, 3.0, 4.0);                                       // fade-in subjudul detik 3–4
  if (a > 0) L2.chars.forEach((c, i) => {                           // gelombang per huruf; lewati bila belum terlihat (hemat gambar)
    ctx.fillStyle = `rgba(255,255,255,${a})`;                       // alpha mengikuti fade-in
    ctx.fillText(c.ch, W / 2 - L2.width / 2 + c.x, H * 0.78 + Math.sin(t * 3 + i * 0.5) * 8 * U * a); // sin + fase per huruf
  });
}

let last = 0, clock = 0;                                            // penanda waktu dan jam animasi
function frame(now){                                                // loop
  const dt = Math.min((now - last) / 1000, 1 / 30); last = now;     // delta time terjepit
  clock += dt;                                                      // majukan jam
  render(clock % 7);                                                // ulang animasi tiap 7 detik
  requestAnimationFrame(frame);                                     // frame berikutnya
}
document.fonts.ready.then(() => {                                   // tunggu font siap
  build();                                                          // hitung layout setelah font pasti final
  last = performance.now(); requestAnimationFrame(frame);           // mulai loop
});
</script>
```

---

## 15. Latihan bertahap (supaya benar-benar bisa)

1. **Level 1 (30 menit):** ubah `outExpo` jadi `outBack` di reveal; ubah `per` dari 0.04 ke 0.1 dan amati beda ritmenya.
2. **Level 2:** buat reveal dari atas dengan rotasi masuk, lalu tambahkan keluarnya (fade+geser) dengan `seg` kedua.
3. **Level 3:** buat typewriter dengan jeda lebih lama di tanda baca (kalikan waktu per karakter jika `. , !`).
4. **Level 4:** buat teks melingkar yang berputar dan berganti arah dengan `inOutCubic`.
5. **Level 5:** ubah teks menjadi partikel, hancurkan dengan `reverse = true`, lalu susun jadi kata baru.
6. **Level 6:** buat sistem `cues` dari array data dan sinkronkan dengan audio (gunakan `audio.currentTime` sebagai `t`).
7. **Level 7:** render `render(t)` ke video frame-demi-frame dengan `t = frame / fps` (inilah gunanya fungsi murni deterministik).

Ukuran keberhasilan: kamu bisa menjelaskan **kenapa** tiap angka ada (durasi, jeda, amplitudo), bukan sekadar menyalin.
