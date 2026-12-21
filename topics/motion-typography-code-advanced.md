# Motion Typography — Cues, Timeline, Noise, Audio/Export, Morph (detail)

Detail dari `motion-typography-code.md`: kode per baris untuk data-driven cues, timeline mini, noise/fbm, sinkron audio, deteksi beat, export frame, dan morph teks. Buka saat mengimplementasikan salah satunya. Bergantung pada helper `clamp/lerp/seg/mod`, `ease`, `mulberry32`, `layoutLine`, `revealLine`, dan `hitWord` di `motion-typography-code-canvas.md`.

## 11. Data-driven cues (jadwal teks dari data)

Pisahkan **isi** dan **gerak**: tulis jadwal sebagai data, efek sebagai fungsi.

```js
const cues = [                                              // daftar kejadian teks berdasarkan waktu
  { text: 'SEBELUM GELAP', t0: 1.0, t1: 3.2, fx: 'reveal' },// tampil 1.0–3.2 detik dengan efek reveal
  { text: 'JANGAN MENOLEH', t0: 3.2, t1: 5.6, fx: 'hit' },  // tampil 3.2–5.6 detik dengan efek hit
];

const FX = {                                                // kamus efek: nama → fungsi gambar
  reveal(c, t) { /* panggil revealLine(...) dengan t0 = c.t0 */ },
  hit(c, t)    { /* panggil hitWord(...) dengan tHit = c.t0 */ },
};

function renderCues(t) {
  for (const c of cues) {                                   // periksa tiap cue
    if (t < c.t0 || t > c.t1) continue;                     // di luar jendela waktunya → lewati
    FX[c.fx](c, t);                                         // jalankan efek yang bernama c.fx
  }
}
```

Keuntungan: mengubah timing cukup mengedit angka di array; bisa diisi otomatis dari timestamp audio/subtitle.
Tampilkan frasa 2–5 kata sekali waktu, tekankan kata kunci dengan bobot/ukuran, bukan warna terus-menerus.

## 16. Timeline mini buatan sendiri (tanpa GSAP)

Saat adegan makin banyak, `if (t > 3.2 && t < 5)` di mana-mana jadi berantakan. Timeline merapikannya:
**urutan, tumpang tindih, dan durasi total** diatur di satu tempat.

```js
class Timeline {
  constructor() { this.items = []; this.cursor = 0; }       // items = daftar jadwal; cursor = waktu selesai item terjauh
  at(t0, dur, fn) {                                          // jadwalkan fn pada waktu ABSOLUT t0 selama dur detik
    this.items.push({ t0, dur, fn });                        // simpan jadwalnya
    this.cursor = Math.max(this.cursor, t0 + dur);           // majukan cursor ke akhir terjauh
    return this;                                             // kembalikan this supaya bisa dirantai
  }
  then(dur, fn, gap = 0) {                                   // jadwalkan SETELAH item terakhir; gap negatif = tumpang tindih
    return this.at(this.cursor + gap, dur, fn);              // t0 dihitung dari cursor, lalu dipakai at()
  }
  get duration() { return this.cursor; }                     // durasi total timeline
  render(t, s) {                                             // jalankan semua item untuk waktu t; s = objek state yang ditulis oleh item
    for (const it of this.items) {                           // periksa tiap item
      if (t < it.t0) continue;                               // belum mulai → jangan dipanggil
      it.fn(seg(t, it.t0, it.t0 + it.dur), s, t - it.t0);    // kirim progress 0..1, state, dan waktu lokal; item yang sudah lewat tetap dipanggil dengan p=1 agar hasil akhirnya tetap tampak
    }
  }
}
```

Cara pakai (pisahkan **menghitung state** dan **menggambar**):

```js
const tl = new Timeline()                                    // buat timeline baru
  .then(1.2, (p, s) => { s.title = ease.outExpo(p); })       // 0.0–1.2 s: judul masuk
  .then(0.8, (p, s) => { s.sub = ease.outCubic(p); }, -0.4)  // mulai 0.4 s sebelum judul selesai (tumpang tindih)
  .then(0.6, (p, s) => { s.hit = p; }, 0.5);                 // jeda 0.5 s lalu hit

function render(t) {
  const s = { title: 0, sub: 0, hit: 0 };                    // state SEGAR tiap frame; wajib agar item yang belum mulai tidak membawa nilai lama dari putaran loop sebelumnya
  tl.render(t % (tl.duration + 1), s);                       // item menulis hasilnya ke s; t di-loop dengan jeda 1 detik di akhir
  draw(s);                                                   // fungsi gambar murni yang hanya membaca s
}
```

Intinya: **state dibuat ulang tiap frame** (`const s = {...}`), bukan disimpan di luar. Kalau tidak, item yang belum mulai
akan membawa nilai lama dari putaran loop sebelumnya.

---

## 17. Noise untuk gerak organik

`Math.random()` menghasilkan getar patah-patah dan berbeda tiap run. **Noise** menghasilkan nilai acak yang **mulus** dan
**deterministik** — cocok untuk teks yang bergoyang halus, mengambang, atau "bernapas".

```js
function makeNoise(seed = 1) {
  const rnd = mulberry32(seed);                              // pakai RNG ber-seed agar hasil selalu sama
  const N = 256, grid = new Float32Array(N);                 // kisi 256 nilai acak (array tipe lebih hemat memori)
  for (let i = 0; i < N; i++) grid[i] = rnd() * 2 - 1;       // isi dengan nilai acak -1..1
  const fade = p => p * p * p * (p * (p * 6 - 15) + 10);     // smootherstep: kemiringan 0 di kedua ujung → tak ada patahan antar sel
  return function noise(x) {
    const i = Math.floor(x), f = x - i;                      // i = sel kisi, f = posisi pecahan di dalam sel
    return lerp(grid[mod(i, N)], grid[mod(i + 1, N)], fade(f)); // campur dua titik kisi tetangga dengan kurva halus; mod mengulang kisi dan aman untuk x negatif
  };
}

function fbm(noise, x, oct = 4) {                            // fractal noise: tumpuk beberapa skala untuk detail
  let sum = 0, amp = 0.5, freq = 1, norm = 0;                // amp = bobot oktaf, freq = kerapatan, norm = total bobot
  for (let o = 0; o < oct; o++) {
    sum += noise(x * freq + o * 17.3) * amp;                 // tambahkan lapisan; offset 17.3 agar tiap oktaf tak identik
    norm += amp;                                             // kumpulkan bobot untuk normalisasi
    amp *= 0.5;                                              // oktaf berikutnya separuh kuat
    freq *= 2;                                               // dan dua kali lebih rapat
  }
  return sum / norm;                                         // bagi total bobot agar hasil tetap di -1..1
}
```

Pemakaian:

```js
const noise = makeNoise(11);                                 // satu instance, dibuat sekali di luar render
// mengambang organik per huruf:
const dx = noise(t * 0.8 + i * 10.7) * 6;                    // t*0.8 = kecepatan; i*10.7 = tiap huruf mengambil titik noise berbeda
const dy = noise(t * 0.8 + i * 10.7 + 100) * 6;              // +100 → jalur noise lain untuk sumbu y (supaya x dan y tak kembar)
// glitch patah-patah (nilai loncat 12 kali per detik):
const g = noise(Math.floor(t * 12) * 3 + i);                 // input bulat → nilai kisi mentah, berganti tiap tick, tetap deterministik
```

Aturan rasa: amplitudo kecil (2–8 px) terasa hidup; di atas itu terasa mabuk. Untuk teks yang harus dibaca, kurangi amplitudo.

---

## 18. Sinkron audio dan export video

### 18.1 Audio sebagai jam animasi

```js
const el = document.getElementById('lagu');                  // elemen <audio id="lagu" src="lagu.mp3">
function frame() {
  render(el.currentTime);                                    // t = posisi audio → visual otomatis ikut pause/seek/loop audio
  requestAnimationFrame(frame);                              // frame berikutnya
}
el.addEventListener('play', () => requestAnimationFrame(frame)); // mulai loop saat audio diputar
```

Karena `render(t)` murni, menggeser slider audio langsung menampilkan frame yang benar.

### 18.2 Deteksi beat sederhana (energi lokal)

```js
function detectBeats(samples, sampleRate, win = 1024, sens = 1.5, minGap = 0.25) {
  const nWin = Math.floor(samples.length / win);             // jumlah jendela analisis
  const energy = new Float32Array(nWin);                     // energi tiap jendela
  for (let w = 0; w < nWin; w++) {
    let e = 0; const o = w * win;                            // o = indeks awal jendela
    for (let i = 0; i < win; i++) e += samples[o + i] * samples[o + i]; // jumlah kuadrat = energi
    energy[w] = e / win;                                     // rata-rata supaya skala tak tergantung ukuran jendela
  }
  const hist = Math.max(1, Math.round(sampleRate / win));    // ≈ 1 detik jendela ke belakang sebagai pembanding
  const beats = []; let lastT = -Infinity;                   // hasil + waktu beat terakhir
  for (let w = 0; w < nWin; w++) {
    let sum = 0, cnt = 0;
    for (let j = Math.max(0, w - hist); j < w; j++) { sum += energy[j]; cnt++; } // rata-rata energi 1 detik terakhir
    if (cnt < 8) continue;                                   // masa pemanasan: tanpa riwayat, suara pertama pasti terdeteksi "beat" palsu
    const mean = sum / cnt, tt = (w * win) / sampleRate;     // mean lokal dan waktu jendela dalam detik
    if (energy[w] > mean * sens + 1e-6 && tt - lastT >= minGap) { // melonjak melebihi rata-rata lokal DAN cukup jauh dari beat sebelumnya
      beats.push(tt); lastT = tt;                            // catat beat
    }
  }
  return beats;                                              // daftar waktu beat (detik)
}

function lastBeatBefore(beats, t) {                          // cari beat terakhir yang ≤ t (binary search, murah per frame)
  let lo = 0, hi = beats.length - 1, ans = -1;               // ans = indeks kandidat
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;                              // titik tengah
    if (beats[mid] <= t) { ans = mid; lo = mid + 1; } else hi = mid - 1; // geser batas
  }
  return ans < 0 ? -Infinity : beats[ans];                   // sebelum beat pertama → -Infinity
}

const beatPulse = (t, beats, decay = 8) =>
  Math.exp(-(t - lastBeatBefore(beats, t)) * decay);         // 1 tepat di beat lalu meluruh; sebelum beat pertama menjadi 0
```

Memuat audio dan menghitung beat:

```js
async function loadBeats(url) {
  const buf = await (await fetch(url)).arrayBuffer();        // unduh file audio mentah
  const ac = new (window.AudioContext || window.webkitAudioContext)(); // konteks audio untuk decoding
  const audio = await ac.decodeAudioData(buf);               // decode ke data PCM
  return detectBeats(audio.getChannelData(0), audio.sampleRate); // analisis saluran kiri
}
// di render: const k = 1 + 0.15 * beatPulse(t, beats); ctx.scale(k, k);  // denyut skala di tiap beat
```

Batasan jujur: resolusi ±23 ms (1024 sampel pada 44,1 kHz) dan hanya mengandalkan lonjakan energi — bagus untuk drum/klik tegas,
kurang akurat untuk musik padat. Untuk presisi tertinggi, **tulis array `beats` manual** dari penanda waktu di editor audio.

### 18.3 Export frame-demi-frame ke video

```js
async function exportFrames(fps, seconds) {
  const total = Math.round(fps * seconds);                   // jumlah frame
  for (let f = 0; f < total; f++) {
    render(f / fps);                                         // waktu tepat frame ke-f; inilah gunanya render murni & deterministik
    const blob = await new Promise(res => cv.toBlob(res, 'image/png')); // ambil isi canvas sebagai PNG
    const a = document.createElement('a');                   // elemen unduh sementara
    a.href = URL.createObjectURL(blob);                      // URL sementara untuk blob
    a.download = `frame_${String(f).padStart(5, '0')}.png`;  // nama urut 00000, 00001, ... agar terbaca berurutan oleh ffmpeg
    a.click();                                               // unduh
    URL.revokeObjectURL(a.href);                             // bebaskan memori
  }
}
```

Gabungkan jadi video + audio (di terminal):

```
ffmpeg -framerate 30 -i frame_%05d.png -i lagu.mp3 -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest hasil.mp4
```

Peringatan: browser dapat memblokir ratusan unduhan beruntun; untuk produksi lebih nyaman mengirim blob ke server lokal kecil yang menyimpan file.
Pastikan font sudah dimuat sebelum frame pertama, dan `fps` pada `render(f / fps)` sama dengan `-framerate` ffmpeg.

---

## 19. Morph teks (satu kata berubah jadi kata lain)

Pemetaan sederhana per indeks: huruf yang sama **meluncur** ke posisi baru, huruf yang berbeda **cross-fade**, huruf kelebihan **memudar/muncul**.

```js
function morphText(ctx, a, b, font, color, cx, baseline, p, tracking = 0) {
  const A = layoutLine(ctx, a, font, tracking);              // layout teks awal (layoutLine di detail canvas)
  const B = layoutLine(ctx, b, font, tracking);              // layout teks tujuan
  const ax = cx - A.width / 2, bx = cx - B.width / 2;        // x awal masing-masing agar keduanya berpusat di cx
  const n = Math.max(A.chars.length, B.chars.length);        // proses sepanjang teks yang terpanjang
  ctx.font = font; ctx.fillStyle = color;                    // gaya teks
  ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';   // x dihitung manual dari layout
  const draw = (ch, x, y, al) => {                           // pembantu gambar satu huruf
    if (ch === ' ' || al <= 0.001) return;                   // spasi/tak terlihat → lewati
    ctx.globalAlpha = al; ctx.fillText(ch, x, y);            // set alpha lalu gambar
  };
  for (let i = 0; i < n; i++) {
    const ca = A.chars[i], cb = B.chars[i];                  // huruf ke-i di awal dan tujuan (bisa undefined)
    if (ca && cb) {                                          // ada di keduanya
      const x = lerp(ax + ca.x, bx + cb.x, p);               // meluncur dari posisi lama ke posisi baru
      if (ca.ch === cb.ch) draw(cb.ch, x, baseline, 1);      // huruf sama → tetap solid, hanya bergeser
      else {                                                 // huruf beda → cross-fade vertikal
        draw(ca.ch, x, baseline - p * 12, 1 - p);            // huruf lama naik sedikit sambil memudar
        draw(cb.ch, x, baseline + (1 - p) * 12, p);          // huruf baru naik dari bawah sambil menguat
      }
    } else if (ca) draw(ca.ch, ax + ca.x, baseline + p * 20, 1 - p); // hanya ada di awal → jatuh dan hilang
    else draw(cb.ch, bx + cb.x, baseline + (1 - p) * 20, p); // hanya ada di tujuan → muncul dari bawah
  }
  ctx.globalAlpha = 1;                                       // kembalikan alpha
}
// pemakaian: morphText(ctx, 'KAMI', 'KITA', FONT, '#fff', W/2, H/2, ease.inOutCubic(seg(t, 2, 3)));
```

Keterbatasan: pemetaan per indeks tidak "pintar" (tidak mencari huruf yang sama di posisi lain). Untuk pemetaan cerdas,
cocokkan huruf dengan algoritma LCS (longest common subsequence) lalu pecah menjadi huruf tetap / masuk / keluar.
