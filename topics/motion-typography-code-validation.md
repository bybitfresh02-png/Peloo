# Motion Typography — Hasil Uji & Sumber (detail)

Detail dari `motion-typography-code.md`: tabel hasil uji Node/Chromium, perbaikan dari pengujian, batas yang belum diuji, dan daftar sumber riset lengkap. Buka saat memeriksa klaim teruji atau menelusuri sumber.

## 20. Hasil uji kode

Kode panduan ini dijalankan pada Node.js v22 dengan canvas tiruan (mock) untuk memeriksa **logika dan matematikanya**:

| Yang diuji | Hasil |
|---|---|
| Sintaks 26 blok JS + contoh lengkap | lolos semua |
| Easing: ujung 0 dan 1; `outBack` melewati 1 | benar (overshoot maks ≈ 1,10) |
| `seg`, `mod` (angka negatif) | benar |
| Pegas `k=170, c=14` | konvergen ke 1, puncak ≈ 1,113 (berosilasi) |
| Pegas dengan `dt = 0,5` tanpa jepit | **meledak** (≈ 1e16) → jepit `dt` itu wajib |
| `mulberry32` | deterministik untuk seed sama |
| Skala `hit` | mulai 1,5 dan meluruh ke ≈ 1 |
| Contoh lengkap, render 0–7 detik per 1/30 detik | tanpa error; judul tidak tergambar di t=0; posisi akhir tepat |
| `textOnArc` | semua huruf tepat di radius; urutan searah jarum jam |
| `wordSwap`, typewriter, kedip kursor | logika siklus benar |
| `sampleText` | jumlah titik sesuai perkiraan geometri |
| Timeline (urut, tumpang tindih) | benar |
| Noise | rentang −1..1, mulus, deterministik; `fbm` ≤ 1 |
| Deteksi beat (sinyal sintetis klik tiap 0,5 s) | 11 beat benar (beat tepat di detik 0 sengaja dilewati karena masa pemanasan) |
| `morphText` | p=0 teks awal, p=1 teks tujuan (juga untuk panjang berbeda) |
| Contoh lengkap (detail contoh) di Chromium 159 via Playwright, 3 ukuran layar | berjalan tanpa error konsol; reveal, hit + kilat, dan gelombang tampil benar; loop ±60 FPS (headless) |
| Rotasi layar 390×844 → 844×390 saat animasi berjalan | layout dihitung ulang, judul tetap pas (38% lebar layar) |

Perbaikan yang muncul dari pengujian: (1) beat palsu di awal lagu pada detektor, (2) subjudul digambar dengan alpha 0 sebelum waktunya di contoh lengkap, (3) state timeline harus dibuat ulang tiap frame, (4) **contoh awal tidak responsif**: di layar 390 px judul selebar 118% dan subjudul 129% lebar layar (terpotong) karena font berukuran tetap dan tidak ada `meta viewport`. Diperbaiki dengan satuan skala `U`, fungsi `build()` yang dipanggil ulang saat `resize`, dan tag `meta viewport`. Pelajaran umum: **ukuran font dan jarak harus ikut skala layar**, bukan hanya posisinya.

**Belum diuji:** tampilan di ponsel/GPU sungguhan (Chromium headless bukan perangkat nyata, jadi angka FPS-nya tidak mewakili), animasi CSS, GSAP SplitText, variable font, `decodeAudioData`, `toBlob` export, dan beban ribuan partikel. Font Impact dan Arial Black tidak ada di lingkungan uji, sehingga yang tampil adalah font cadangan sans-serif; tampilan di perangkatmu bisa sedikit berbeda.

---

## 21. Sumber riset

- Engine kinetic typography di canvas dengan efek morph, explode, pour, wave, typewriter, vortex — https://github.com/pablostanley/typexperiments
- Catatan teknik kinetic typography untuk render video (font loading, safe zone, waktu baca, sprite blur, text on path) — https://github.com/kiselas/every-frame-is-code (berkas `08-kinetic-typography.md`)
- Seri kinetic typography HTML/CSS/JS — https://dev.to/thormeier/lets-build-some-kinetic-typography-part-1-a-chilly-warm-up-36g8
- Animasi teks SVG (CSS vs JS/GSAP) — https://www.svgator.com/blog/how-to-create-svg-text-animations/
- Dokumentasi GSAP SplitText — https://gsap.com/docs/v3/Plugins/SplitText/
- Partikel dari teks (sampling piksel) — https://ics.media/en/entry/221216/
- Animasi sumbu variable font dengan `@property` — https://dev.to/yananlee/animating-variable-font-axes-in-the-browser-weight-width-and-frame-synced-interpolation-4bcf
- Referensi variable fonts di MDN — https://developer.mozilla.org/docs/Web/CSS/Guides/Fonts/Variable_fonts
- Prinsip teks di atas jalur (translasi, rotasi singgung, titik jangkar) — https://msdn.microsoft.com/magazine/dd264665.aspx

> Kode panduan ini disusun ulang untuk belajar. Uji di browser sebelum dipakai produksi, terutama bagian font (nama font dan jalur file perlu disesuaikan).
