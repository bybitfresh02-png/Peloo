# Motion Typography — DOM/CSS, GSAP, Variable Font, SVG (detail)

Detail dari `motion-typography-code.md`: kode per baris untuk split text DOM/CSS, GSAP SplitText, variable font, dan SVG stroke. Buka saat mengimplementasikan jalur non-canvas.

## 5. Teknik DOM + CSS (tanpa canvas)

Cocok untuk web biasa: teks tetap bisa diseleksi, dibaca screen reader, dan responsif.

### 5.1 Memecah teks jadi kata dan karakter

```js
function splitText(el) {
  const text = el.textContent.trim();               // ambil teks asli dan buang spasi tepi
  el.setAttribute('aria-label', text);              // screen reader membaca teks utuh, bukan huruf satu-satu
  el.textContent = '';                              // kosongkan elemen untuk diisi ulang dengan span
  let idx = 0;                                      // indeks global karakter (untuk stagger)
  const words = text.split(/\s+/);                  // pecah per kata
  words.forEach((word, w) => {
    const wEl = document.createElement('span');     // pembungkus kata
    wEl.className = 'word';                         // kelas untuk CSS (inline-block + nowrap)
    wEl.setAttribute('aria-hidden', 'true');        // sembunyikan dari screen reader (sudah ada aria-label)
    for (const ch of word) {                        // tiap karakter dalam kata
      const c = document.createElement('span');     // span untuk satu karakter
      c.className = 'char';                         // kelas animasi
      c.textContent = ch;                           // isi karakter
      c.style.setProperty('--i', idx++);            // simpan indeks di variabel CSS lalu naikkan
      wEl.appendChild(c);                           // masukkan ke kata
    }
    el.appendChild(wEl);                            // masukkan kata ke elemen
    if (w < words.length - 1) el.appendChild(document.createTextNode(' ')); // spasi biasa antar kata supaya baris bisa patah di antara kata
  });
}
```

Kenapa ada pembungkus kata? Kalau hanya karakter yang di-`inline-block`, browser boleh memutus baris **di tengah kata**.

### 5.2 CSS stagger dengan variabel `--i`

```css
.word { display: inline-block; white-space: nowrap; }        /* kata tidak boleh patah di tengah */
.char {
  display: inline-block;                                     /* transform hanya bekerja pada elemen non-inline */
  opacity: 0;                                                /* keadaan awal: tersembunyi */
  transform: translateY(40px) rotate(6deg);                  /* keadaan awal: turun dan miring sedikit */
  animation: rise 0.7s cubic-bezier(0.16, 1, 0.3, 1) forwards; /* kurva ini setara easeOutExpo; forwards = tahan di keadaan akhir */
  animation-delay: calc(var(--i) * 40ms);                    /* STAGGER: tiap karakter menunggu i*40ms */
}
@keyframes rise {
  to { opacity: 1; transform: none; }                        /* keadaan akhir: terlihat dan netral */
}
@media (prefers-reduced-motion: reduce) {                    /* hormati pengguna yang mematikan animasi di OS */
  .char { animation: none; opacity: 1; transform: none; }    /* tampilkan langsung tanpa gerak */
}
```

Gunakan hanya `transform` dan `opacity` untuk animasi; keduanya bisa dipercepat GPU. Hindari menganimasikan `top/left/width`.

---

## 6. GSAP SplitText (jalan pintas profesional)

```js
gsap.registerPlugin(SplitText);                              // daftarkan plugin sekali sebelum dipakai

const split = SplitText.create('.headline', {                // pecah elemen .headline
  type: 'words, chars',                                      // pecah kata DAN karakter; jangan hanya 'chars' agar pemotongan baris tidak aneh
});

gsap.from(split.chars, {                                     // animasikan DARI keadaan ini MENUJU keadaan CSS normal
  duration: 1,                                               // tiap karakter menempuh 1 detik
  y: 100,                                                    // mulai 100px di bawah
  autoAlpha: 0,                                              // opacity 0 + visibility hidden, lalu otomatis pulih
  ease: 'expo.out',                                          // easing ekspo keluar (setara outExpo kita)
  stagger: 0.05,                                             // jeda 0.05 detik antar karakter
});
```

Reveal per baris dengan mask dan re-split otomatis saat ukuran berubah (GSAP 3.13+):

```js
SplitText.create('.headline', {
  type: 'lines, words',                                      // pecah jadi baris dan kata
  mask: 'lines',                                             // bungkus tiap baris dengan elemen overflow-clip → efek "naik dari balik garis"
  autoSplit: true,                                           // pecah ulang otomatis saat lebar berubah (baris berubah)
  onSplit(self) {                                            // dipanggil setiap selesai memecah
    return gsap.from(self.words, {                           // KEMBALIKAN animasinya agar GSAP menyinkronkan ulang waktu setelah re-split
      duration: 1, y: 100, autoAlpha: 0, stagger: 0.05,
    });
  },
});
```

Catatan dari dokumentasi: pecah hanya yang kamu butuhkan (performa), dan panggil `revert()` bila ingin mengembalikan HTML asli.

---

## 7. Variable font

Variable font menyimpan banyak gaya (bobot, lebar, miring) dalam satu file, dikendalikan sumbu (axis): `wght`, `wdth`, `slnt`, `ital`, `opsz`, plus sumbu kustom.

```css
@font-face {
  font-family: 'InterVar';                                   /* nama yang dipakai di CSS */
  src: url('/fonts/InterVariable.woff2') format('woff2');    /* satu file berisi seluruh rentang gaya */
  font-weight: 100 900;                                      /* deklarasikan RENTANG bobot, bukan satu nilai, agar browser tidak membulatkan */
}

@property --wght { syntax: '<number>'; inherits: true; initial-value: 400; } /* daftarkan variabel sebagai angka agar bisa di-interpolasi mulus */
@property --wdth { syntax: '<number>'; inherits: true; initial-value: 100; } /* idem untuk lebar */

.title {
  font-family: 'InterVar', sans-serif;                       /* font + cadangan */
  font-variation-settings: 'wght' var(--wght), 'wdth' var(--wdth); /* WAJIB tulis semua sumbu dalam satu deklarasi; menulis sebagian akan mereset sumbu lain ke default */
  animation: breathe 3s ease-in-out infinite;                /* napas pelan tanpa henti */
}
@keyframes breathe {
  0%, 100% { --wght: 200; --wdth: 80; }                      /* ujung: tipis dan sempit */
  50%      { --wght: 900; --wdth: 120; }                     /* tengah: tebal dan lebar */
}
```

Poin penting:

- `font-variation-settings` adalah string; animasi langsung bisa "loncat" di sebagian browser/kasus, maka cara `@property` di atas lebih andal.
- `@property` harus terdaftar **sebelum** animasi berjalan.
- Jika font punya sumbu `opsz`, nyalakan `font-optical-sizing: none` ketika menganimasikan bobot agar tampilan tidak "berubah sendiri" di ujung zoom.
- **Canvas `ctx.font` tidak mendukung sumbu variable font.** Opsi: muat beberapa bobot tetap lalu ganti-ganti, atau render teks di DOM dengan `font-variation-settings` dan letakkan di atas canvas.
- Menggerakkan dari JS: `el.style.setProperty('--wght', lerp(200, 900, p))` di dalam loop `render`.

Per huruf bergelombang bobotnya (efek "napas bergiliran"):

```js
chars.forEach((c, i) => {
  const w = 500 + Math.sin(t * 2 + i * 0.4) * 400;           // bobot berosilasi 100..900 dengan fase berbeda tiap huruf
  c.style.setProperty('--wght', w.toFixed(1));               // tulis ke variabel; font-variation-settings membacanya
});
```

---

## 8. SVG stroke (efek "ditulis")

```css
.draw text {
  fill: transparent;                                         /* isi dikosongkan supaya hanya garis tepi terlihat */
  stroke: #fff;                                              /* garis tepi putih */
  stroke-width: 2;                                           /* ketebalan garis */
  stroke-dasharray: 1200;                                    /* panjang "garis putus"; dibuat lebih besar dari total panjang kontur */
  stroke-dashoffset: 1200;                                   /* geser seluruh garis keluar → tidak terlihat */
  animation: draw 3s ease forwards, fill 1s 2.6s forwards;   /* gambar garis 3 detik, lalu isi warna setelah 2.6 detik */
}
@keyframes draw { to { stroke-dashoffset: 0; } }             /* geser balik ke 0 → garis "tergambar" */
@keyframes fill { to { fill: #fff; } }                       /* isi huruf menyusul */
```

Untuk panjang kontur yang tepat, ubah teks menjadi path (outline) lalu pakai `getTotalLength()` per path — CSS murni tidak bisa menghitungnya.
