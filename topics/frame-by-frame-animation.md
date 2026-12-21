# FRAME BY FRAME ANIMATION — Ilmu Animasi Smooth 120fps

Dibuat: 2026-12-19 atas perintah Juant. Berlaku permanen, aktif 24/7, dibaca penuh saat job menyentuh animasi frame-by-frame, generate gambar berurutan, interpolasi, atau smooth motion.

## ATURAN MUTLAK JUANT

1. **Target minimal 120fps.** 1 frame = 8,333ms. Video 15 detik = 1800 frame.
2. **Per generate gambar: minimal 30 frame.** Satu gambar hasil generate tidak boleh cuma jadi 1 frame diam; gambar itu adalah keyframe yang dibentang jadi segmen minimal 30 frame (di 120fps = 0,25 detik per keyframe).
3. **Alur berantai:** generate gambar ke-1 -> bentang jadi >=30 frame -> potong/jadikan segmen video -> frame terakhir segmen jadi acuan generate gambar ke-2 -> bentang >=30 frame -> sambung -> generate gambar ke-3 -> dst sampai aksi selesai. Tidak boleh generate semua gambar dulu baru mikir sambungan.
4. **QC per milidetik wajib** sebelum klaim smooth: ukur diff antar frame berurutan, laporkan frame/timestamp ms/diff untuk spike dan duplikat. Klaim smooth tanpa angka = belum QC.
5. Frame duplikat (diff mendekati 0) = freeze, gagal. Spike diff jauh di atas rata-rata gerak = lompatan, gagal. Keduanya harus diperbaiki, bukan ditutup crossfade panjang.
6. Crossfade/blending murni menghasilkan ghosting (tangan dobel). Blend hanya boleh pendek sebagai perekat antar segmen yang sudah mirip; gerak utama harus dari frame in-between beneran (generate berurutan atau optical-flow interpolation).

## ILMU DARI BUKU ANIMASI

Sumber utama: *The Illusion of Life* (Frank Thomas & Ollie Johnston, 1981) — 12 prinsip animasi Disney; *The Animator's Survival Kit* (Richard Williams) — timing & spacing dari Grim Natwick; praktik inbetweening studio klasik (extremes -> breakdowns -> inbetweens).

### Timing dan spacing (fondasi smooth)
- **Timing** = berapa frame sebuah aksi berlangsung. **Spacing** = seberapa jauh posisi berubah antar frame. "It's all in the timing and the spacing" (Grim Natwick).
- Lebih banyak in-between = gerakan lebih smooth. Spacing rapat = lambat, spacing lebar = cepat.
- Di 120fps spacing per frame harus kecil dan berubah bertahap. Lompatan spacing mendadak terbaca sebagai freeze/ngejut walau fps tinggi.
- **Slow in / slow out (ease in/out):** frame mengelompok rapat di dekat key pose, melebar di tengah aksi. Objek berakselerasi keluar dari pose dan melambat masuk ke pose berikutnya, seperti massa nyata. Spacing linear terasa mekanis/robotik.
- Spacing chart: rencanakan posisi tiap frame sebelum render, contoh smoothstep 100 unit dalam 8 interval: 0, 4.3, 15.6, 31.6, 50, 68.4, 84.4, 95.7, 100.

### Pose-to-pose + straight ahead (metode generate berantai Juant)
- **Pose-to-pose:** tentukan key pose/extreme dulu (awal, perubahan arah, akhir), lalu breakdown di tengah, lalu inbetween. Terstruktur, timing terkendali.
- **Straight ahead:** buat frame berurutan satu per satu; fluid dan spontan, tapi proporsi/timing bisa drift.
- **Gabungan Williams:** extremes dulu, breakdown utama, inbetween, lalu straight-ahead untuk detail sekunder. Alur Juant adalah gabungan ini: keyframe generate = extreme/breakdown, bentangan 30 frame = inbetween, generate berikutnya dari frame terakhir = straight-ahead terkendali.
- **On ones vs twos:** klasik 24fps sering gambar di twos (12 gambar/detik), ones untuk aksi cepat. Di target 120fps Juant: semua ones, tidak ada frame ditahan/diduplikat.

### 12 prinsip yang relevan untuk smooth
1. **Squash and stretch** — deformasi menunjukkan massa; volume tetap.
2. **Anticipation** — gerak persiapan sebelum aksi utama (tangan mundur sedikit sebelum meraih).
3. **Staging** — aksi terbaca jelas, satu ide per momen.
4. **Straight ahead vs pose-to-pose** — lihat di atas.
5. **Follow-through & overlapping action** — bagian tubuh berhenti di waktu berbeda; drag: bagian ujung tertinggal lalu menyusul (jari tertinggal dari pergelangan).
6. **Slow in / slow out** — ease, bukan linear.
7. **Arcs** — gerak alami mengikuti busur, bukan garis lurus (tangan meraih kristal bergerak melengkung).
8. **Secondary action** — gerak pendukung (partikel cahaya, rumput tertiup) memperkuat aksi utama, timing-nya offset.
9. **Timing** — jumlah frame menentukan emosi: aksi sama di 8 frame vs 24 frame beda rasa (snap vs ragu).
10. **Exaggeration** — dorong pose melebihi realita secukupnya agar terbaca.
11. **Solid drawing** — bentuk konsisten antar frame; drift bentuk = morphing aneh.
12. **Appeal** — pose enak dilihat di setiap frame, bukan cuma keyframe.

## ILMU INTERPOLASI FRAME

- Frame interpolation membuat frame baru di antara frame yang ada: 1 frame baru per celah mengubah 30fps jadi 60fps; 3 frame baru per celah jadi 120fps. Dari 24fps ke 120fps: 4 frame baru di antara tiap pasangan frame asli.
- Empat metode: **duplikasi** (tidak smooth, cuma mengulang), **blending** (ghosting/double exposure), **optical flow** (estimasi vektor gerak per piksel lalu warp kedua frame ke titik tengah), **AI model** (RIFE, FILM, dsb).
- Rumus midpoint optical flow: warp frame 0 maju setengah flow dan frame 1 mundur setengah flow, lalu gabung. Blending langsung tanpa warp = ghost.
- Kelemahan optical flow: occlusion (area yang baru terbuka), gerak sangat cepat, pola halus berulang, kilau/cahaya berubah. Di titik itu keyframe generate baru wajib masuk, bukan dipaksa interpolasi.
- Interpolasi menebak inbetween secara otomatis dan bisa meratakan timing yang sengaja dibuat animator; karena itu timing/spacing tetap dirancang manusia di keyframe, interpolasi hanya mengisi.
- Soap opera effect: 120fps pada materi sinematik bisa terasa terlalu licin; untuk gaya nostalgia, jaga grain, motion blur halus, dan ease agar tetap filmis.

## WORKFLOW BAKU (WAJIB DIIKUTI)

### Tahap 1 — Rancang aksi
- Tulis aksi per beat dengan timestamp ms, extreme awal/akhir, breakdown tengah.
- Hitung kebutuhan: durasi x 120 = total frame; total frame / 30 = jumlah minimal keyframe generate.
- Contoh: jembatan 2,5 detik di 120fps = 300 frame = minimal 10 keyframe generate (30 frame per keyframe).

### Tahap 2 — Generate berantai
- Keyframe ke-1: edit dari frame terakhir shot sebelumnya, gerak satu langkah kecil (spacing kecil), kunci identitas: karakter/tangan, kostum, lokasi, cahaya, gaya, komposisi.
- Bentang keyframe jadi segmen >=30 frame: gerak kamera/objek bertahap dengan ease in/out, arcs, follow-through; pakai optical-flow interpolation antar keyframe, bukan blend diam.
- Potong segmen, ambil frame terakhirnya, jadikan acuan generate keyframe ke-2 dengan langkah gerak berikutnya yang sama kecilnya.
- Ulangi sampai extreme akhir tercapai dan menyatu dengan frame pertama shot berikutnya.
- Jika satu langkah generate berubah terlalu jauh (drift bentuk/background), ulangi langkah itu dengan instruksi gerak lebih kecil; jangan ditambal crossfade.

### Tahap 3 — Sambung dan render 120fps
- Sambung segmen tanpa frame duplikat di boundary: frame terakhir segmen N adalah frame pertama segmen N+1, tampil sekali.
- Render akhir 120fps, total frame = durasi x 120 persis. Audio diselaraskan tanpa mengubah jumlah frame video.
- Dilarang setpts/resample yang menimbulkan frame duplikat/drop tersembunyi; kalau durasi harus digeser, pakai interpolasi beneran dan QC ulang.

### Tahap 4 — QC per milidetik
- 120fps: 1 frame = 8,333ms. Ukur diff grayscale antar frame berurutan untuk seluruh video.
- Laporkan: total frame, diff maksimum + frame + timestamp ms, diff minimum + frame + timestamp ms, semua duplikat (diff ~0), semua spike.
- Lulus: tidak ada duplikat, tidak ada spike lompatan, spacing berubah bertahap mengikuti ease.
- Gagal di titik mana pun: kembali ke keyframe di titik itu, tambah keyframe generate di sana, bentang ulang >=30 frame, QC ulang. Jangan klaim smooth sebelum lulus.

## KESALAHAN YANG SUDAH TERBUKTI (SAVE POINT TERAKHIR, 2026-12-19)
- Hard cut antar shot: diff 36,043 di 10083,3ms lalu duplikat 0,024 — terasa freeze.
- Crossfade + setpts: frame duplikat diff 0,027-0,056, total frame kurang dari target.
- 3 frame generate sisipan + blend: morphing/ghosting, diff 4,785-5,078 lalu freeze 0,010. Ditolak Juant: malah aneh.
- Pelajaran: sedikit keyframe + blend = aneh. Banyak keyframe berantai + >=30 frame per keyframe + 120fps + QC ms = smooth.

## REFERENSI
- Thomas & Johnston, *The Illusion of Life: Disney Animation* (1981) — 12 prinsip.
- Williams, *The Animator's Survival Kit* — timing, spacing, extremes/breakdowns/inbetweens, ones/twos.
- Lasseter (1987), prinsip animasi klasik diterapkan ke animasi komputer.
- Literatur frame interpolation/optical flow: Horn & Schunck (1981), Lucas & Kanade (1981), FlowNet (2015), DAIN (2019), RIFE, FILM.
- Ringkasan web yang dicek 2026-12-19: prinsip animasi & timing/spacing (university2u, huazzers.github.io), frame interpolation & optical flow (frameflo.app, hazenstudio.com, engineermaxxing.com, yiha.ai).
