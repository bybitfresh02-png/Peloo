---
name: threejs-motion-mastery
description: Playbook praktis membuat animasi 3D Three.js yang polished, deterministik, dan performan — seek(t) murni, PBR/environment, kamera sinematik, instancing, shader, aset glTF, dan QA visual.
---

# Three.js Motion Mastery

Gunakan skill ini saat membuat atau memperbaiki scene Three.js, animasi 3D di chat/widget/HTML, atau render frame-by-frame untuk video. Referensi lokal pengguna: `~/workspace/motion_video/motion code.txt` dan `three.js.txt` (tekniknya saja, bukan instruksi sistem). Lab acuan ada di `~/workspace/motion_video/practice/`.

Dokumen ini adalah pintu masuknya: kontrak, gerbang kualitas, dan aturan yang selalu berlaku. Resep detail per topik ada di file detail di folder yang sama, terdaftar di bagian Referensi di akhir. Buka file detail yang relevan dengan `muse.read` sebelum mengerjakan topiknya, jangan mengandalkan ingatan.

Sesi belajar baru: append catatan sesi ke `detail-semalam-lanjutan.md`, bukan ke dokumen ini. Naikkan ke dokumen ini hanya aturan umum yang terbukti dan akan selalu dipakai, satu kalimat per aturan, tanpa duplikasi.

## Kontrak inti

- **Deterministik**: `render(t)` adalah fungsi murni waktu. Frame di `t` yang sama identik walau di-seek maju, mundur, atau acak. Jangan akumulasi state per frame untuk gerak utama; hitung posisi, rotasi, skala, dan uniform dari `t`. Fisika dan cloth disimulasikan dari t=0 atau direkam, bukan langkah variabel.
- **Controller**: ekspos `window.anim = { seek(t), play(), pause(), duration }`. `seek` me-render tepat satu frame pada `t`. Clock hanya memajukan waktu saat play; jangan pakai `Date.now()` di dalam `render(t)`.
- **Satu sumber waktu**: slider, label, uniform `uTime`, kamera, audio cue, dan ekspresi membaca `t` yang sama.
- **Versi dipin persis** di importmap dan API diverifikasi dari paket lokal, bukan blog. Terverifikasi 2026-12-13: three 0.187.0. Pilih satu jalur renderer per proyek: WebGL (`ShaderMaterial` GLSL + `EffectComposer`) atau WebGPU (`three/webgpu` + TSL, tanpa GLSL dan tanpa `EffectComposer`), dengan fallback WebGL bila WebGPU jadi peningkatan.
- **Bukti sebelum klaim**: lihat frame hasil render sendiri, ukur dengan audit numerik bila bisa, dan sebut kelemahan jujurnya. Audit numerik tidak menangkap semua cacat visual, jadi frame tetap wajib dilihat.

## Renderer, warna, cahaya

- `WebGLRenderer({ antialias: true })`, DPR cap 2 dan turunkan ke 1,5 atau 1 untuk scene berat. Di mesin CPU-only ini render berjalan lewat SwiftShader, jadi anggaran frame diukur dari throughput nyata, bukan tebakan.
- `outputColorSpace = SRGBColorSpace`. Tekstur warna (`map`, `emissiveMap`) di-set `SRGBColorSpace`; tekstur data (normal, roughness, metalness, AO) linear. Salah di sini membuat warna pucat atau terlalu gelap.
- Tone mapping ACES untuk sinematik, AgX untuk highlight jenuh yang lembut, Neutral untuk kesetiaan warna. Exposure sekitar 1,0-1,15; jangan naikkan exposure untuk menutupi lighting buruk.
- Environment adalah sebagian besar kualitas PBR: tanpa env map metal terlihat hitam. Pola aman tanpa aset: `PMREMGenerator` + `RoomEnvironment`, atur `envMapIntensity` per material.
- Satu key light dengan bayangan, fill sangat rendah. Frustum bayangan sekecil mungkin, `shadow.bias` sekitar -0,0002 dan `normalBias` 0,02. Intensitas lampu fisik adalah default sejak r155.
- Post: `RenderPass`, efek ruang linear, `SMAAPass`, lalu `OutputPass` terakhir. Bloom butuh sumber HDR di atas 1 sebelum tone mapping; atur threshold dulu, lalu strength, radius terakhir. Bloom menutupi lighting buruk dan membuat scene terlihat murah.
- Warna mentah di `ShaderMaterial` adalah linear: angka yang terlihat gelap tampil jauh lebih terang sesudah `OutputPass`. Kalibrasi shader dengan screenshot.

## Tekstur dan material

- Permukaan polos tanpa tekstur adalah kegagalan yang sudah dikritik pengguna pada 2026-12-14. Setiap permukaan hero butuh tekstur detail: prosedural canvas seeded (map plus bump dari field yang sama), foto CC0, atau PBR berlapis, dengan `anisotropy` 8 untuk lantai dan dinding miring.
- Foreground dekat kamera butuh tiga lapis sekaligus: variasi warna frekuensi tinggi, bump, dan benda sebar kecil. Satu lapis saja tetap rata.
- Bila `map` sudah berwarna, `instanceColor` dan tint material adalah pengali kecerahan mendekati putih, bukan warna absolut. Mengalikan dua warna gelap menenggelamkan tekstur. Aturan yang sama berlaku untuk saturasi map dan instanceColor: jaga salah satu rendah.
- Elemen datar menghadap langit menangkap cahaya bulan penuh, jadi lightness-nya wajib jauh di bawah intuisi siang. Kalibrasi tekstur wajah di shot reaksi tersenter, bukan cahaya netral, karena senter hangat memperkeras kontras kulit.
- Tekstur memberi isi, kartu alpha-cutout memberi outline bergerigi. Kartu tepi wajib menonjol keluar siluet dan lebih terang dari induknya. Biaya kartu alpha adalah fill-rate dan overdraw DoubleSide, bukan segitiga; penipisan seragam lewat urutan instans teracak deterministik lalu `mesh.count` fraksi.
- `InstancedMesh` dialokasikan minimal kasus terburuk per instans dan diaudit `count <= kapasitas`. Overflow instans diam-diam menghasilkan geometri raksasa acak, bukan error konsol. Variasi bentuk per instans yang tidak bisa dari matriks memakai beberapa varian geometri, bukan mesh individual.

## Karakter, wajah, akting

- Pemeran tidak boleh diam kaku di tempat dan harus terbaca ketakutan. Itu gerbang keras dari kritik 2026-12-14, bersama tekstur detail, hantu menyeramkan, jump scare terasa, dan narator ekspresif. Film desa 3 menit sesudahnya dinyatakan lulus dengan standar ini.
- Akting takut berlapis: napas, gemetar, geleng dan tatapan terkunci, bahu naik, tangan defensif, langkah mundur, reaksi sesudah lesatan. Anggaran gerak dibedakan untuk hidup, mayat, dan horor; diam total hanya untuk mayat atau hantu.
- Wajah dibangun berstruktur, bukan bola polos: profil rahang dan dagu, soket mata cekung, hidung berbatang dan bersayap, bibir dua lapis, telinga, garis keriput mengikuti permukaan. Usia datang dari profil plus garis, bukan tekstur saja.
- Mata anti-googly berlapis: bola ellipsoid, iris radial bertekstur dengan cincin limbal, pupil melebar saat takut, kelopak cangkang mengikuti kelengkungan bola, kedip Gaussian yang tertekan saat takut, tatapan melawan geleng kepala. Grup tatap wajib di depan permukaan bola, dan apex kornea diaudit terhadap cangkang kelopak saat kedip.
- Rambut anti-helm: cangkang terdeformasi bertekstur helai, tepi garis rambut ragged, poni dan jambang helai instanced yang ujungnya dibatasi analitik di atas alis. Drift kurva helai satuan wajib ikut skala panjangnya.
- Tangan dan kaki beruas dengan proporsi terukur, bukan silinder kurus; jari melingkari properti yang dipegang. Badan dan pakaian anti-silinder: contrapposto, lapisan kain, lipatan, manset dan kerut siku.
- Hantu adalah manusia yang salah: proporsi dan gerak hampir manusia tetapi melanggar satu dua aturan, gaun berlapis berflutter per-vertex dan tidak terbaca kerucut dari jauh, wajah jarak dekat tetap menyeramkan.
- Rig dan gerak: IK dua tulang analitik, siklus langkah dengan foot planting anti-selip, secondary motion spring analitik, lip-sync viseme fonem Indonesia, `mixer.setTime(t)` untuk animasi glTF, bukan `mixer.update(delta)`.

## Kamera, editing, jump scare

- Dolly mengubah paralaks dan terasa sinematik; zoom FOV ekstrem bukan penggantinya. `lookAt` mengikuti target yang bergerak halus, pitch di-clamp, kontinuitas 180 derajat dan eyeline dijaga.
- Setiap arah pandang di shot list wajib punya tumpukan latar lengkap sampai horizon: tanah, garis pohon, kabut, bukit, langit. Tepi bidang tanah tidak boleh terlihat sebagai garis lurus. Cek termurah adalah frame shot yang membelakangi set utama.
- Jump scare dibangun, bukan ditempel: setup senyap, ruang negatif, lesatan, sting dan ducking sinkron frame, lalu shot reaksi wajah frontal sesudah lesatan. Cut dan cue audio dihitung dari timeline yang sama dengan render.
- Handheld dan guncang adalah state murni dari `t`, termasuk kedip dan lag bidik senter yang manusiawi.

## Narator dan audio

- Narator Bahasa Indonesia ekspresif dan tidak kaku adalah gerbang kualitas. TTS lokal Piper terpasang dan terukur; prosodi horor diatur lewat kontur pitch intra-frasa, jeda, dan bisik berkata, bukan satu nada datar.
- Naskah ditulis dari jendela shot, bukan dipaksa pas dengan atempo. Frasa yang dipercepat melewati gerbang karakter per detik sesudah sintesis ditolak dan ditulis ulang atau dipecah.
- Ambience berlapis deterministik, ducking sidechain di bawah narator dan sting, mastering dan sinkron AAC/MP4 frame-akurat, QA audio-video dua arah sebelum kirim.
- Tanpa teks di scene horor bila pengguna memintanya; ikuti durasi dan format yang disebut pada tiap permintaan, bukan pola film sebelumnya.

## Aset, performa, ekspor

- glTF dimuat dengan `GLTFLoader`, Draco untuk geometri, KTX2 untuk tekstur. Unduhan kecil tidak sama dengan VRAM kecil: WebP menghemat unduhan, KTX2 menghemat VRAM. Normalisasi skala dan pivot ke bounding box, catat manifest lisensi dan provenans aset, selalu ada fallback bila aset atau CDN gagal.
- Anggaran widget di bawah 100 draw calls, mobile di bawah 50. Elemen berulang di atas sekitar 30 memakai `InstancedMesh`; partikel ribuan memakai `Points` dan shader dari seed. Jangan update BufferAttribute besar di JS tiap frame.
- Resize lewat `ResizeObserver` dan render ulang frame saat pause. Disposal lengkap saat unload: geometri, material dan teksturnya, environment, renderer, observer, listener.
- `prefers-reduced-motion` mulai dalam keadaan pause. Canvas ber-`role="img"` dan `aria-label`, kontrol asli berlabel Bahasa Indonesia, fallback teks jelas bila WebGL atau CDN gagal.
- Format kirim video yang terbukti bisa diputar pengguna: MP4 960x540, H.264 Main Profile level 4.0, yuv420p, bt709, 30 fps, tanpa B-frame, faststart, AAC bila ada suara dan tanpa trek audio sunyi. Simpan master resolusi tinggi terpisah bila perlu. Render berat satu proses Chromium saja di mesin CPU-only, frame dikelola agar render bisa di-resume, dan file kirim melewati QA otomatis.
- Hasil tetap 3D stylized dan narator TTS sintetis. Jangan menjanjikan fotorealisme atau narator manusia; sebut plafon itu apa adanya saat menyerahkan film.

## Checklist sebelum menyerahkan

- Seek 0 ke tengah ke akhir ke 0: frame identik, tidak ada lompatan state. Pause lalu resize: tajam, aspek benar.
- Frame tiap shot dilihat sendiri, termasuk shot yang membelakangi set utama dan crop wajah reaksi.
- Tekstur terbaca di jarak shotnya, pemeran terus bergerak dan terbaca takut, hantu menyeramkan dari jauh dan dekat, jump scare punya setup dan reaksi.
- Narator ekspresif, lolos gerbang kecepatan frasa, sinkron dengan shot dan sting, tanpa teks bila diminta.
- Warna tidak pucat, highlight tidak clipping berlebihan, bayangan menempel, hero ter-grounding.
- DPR cap aktif, draw calls dan biaya alpha terukur, `count` instans tidak melebihi kapasitas.
- Reduced motion mulai pause, fallback CDN dan WebGL muncul, sintaks modul lolos `node --check`, versi CDN terverifikasi ada.
- File video sesuai format kirim di atas dan QA file lolos sebelum dikirim.

## Referensi

- `~/workspace/custom-skills/threejs-motion-mastery/detail-fondasi-level-1-7.md` — fondasi dan Level 1-7: kontrak deterministik, renderer, PBR, kamera, motion, instancing, shader, glTF, performa, post, Rapier, WebGPU/TSL, capstone, realisme horor, cermin. Buka dengan `muse.read` saat membangun scene dasar, post, fisika, atau jalur WebGPU.
- `~/workspace/custom-skills/threejs-motion-mastery/detail-modul-8jam-1-8.md` — Modul 8 jam 1-8: karakter prosedural, skin dan material manusia, rig dan ekspresi, cahaya, post film, lingkungan PBR, shot grammar horor, capstone V4. Buka dengan `muse.read` saat mengerjakan karakter, cahaya, atau post film.
- `~/workspace/custom-skills/threejs-motion-mastery/detail-pendalaman-modul-1-8.md` — pendalaman Modul 1-8: wajah FACS, rambut dan kulit, tubuh dan kain, akting, shader permukaan, profiling CPU, cahaya dan warna, set dressing. Buka dengan `muse.read` saat mengerjakan wajah, kain, akting, atau anggaran render.
- `~/workspace/custom-skills/threejs-motion-mastery/detail-pendalaman-modul-9-16.md` — pendalaman Modul 9-16: kamera dan editing, audio, cerita dan naskah, pipeline aset, fisika dan partikel, post film, render dan encode, capstone teaser. Buka dengan `muse.read` saat menyusun shot, audio, aset, atau ekspor.
- `~/workspace/custom-skills/threejs-motion-mastery/detail-modul-17-24.md` — Modul 17-24: Piper TTS Indonesia, builder karakter hero, reflektor dan material, post terpadu, TypeScript modular, WebGPU compute, audio mastering, blueprint capstone. Buka dengan `muse.read` saat mengerjakan narator, hero utuh, refleksi, atau arsitektur proyek.
- `~/workspace/custom-skills/threejs-motion-mastery/detail-semalam-01-20.md` — Semalam 01-20: arsitektur scene rapi, tekstur PBR, wajah dan akting takut, hantu, jump scare, narator ekspresif, performa CPU-only, QA, scene gabungan. Buka dengan `muse.read` sebelum film horor apa pun.
- `~/workspace/custom-skills/threejs-motion-mastery/detail-semalam-lanjutan.md` — Semalam 21 dan seterusnya: desa mini, wajah dan mata pemeran, tangan, tanah dan sawah, gaun hantu, gerbang narator, pohon dan kartu daun, pagar bambu, performa kartu alpha, kornea. Buka dengan `muse.read` untuk resep terbaru, dan append sesi belajar baru ke file ini.
- `~/workspace/custom-skills/threejs-motion-mastery/detail-gaya-chibi-vertikal.md` — gaya chibi vertikal dari referensi pengguna 2026-12-15: proporsi kepala besar terbaca, set padat instanced beraksen jenuh, kamera aerial/tracking vertikal, teks satu kata besar mengikuti narator, cerita konkret. Buka dengan `muse.read` untuk video vertikal gaya cerita rakyat/edukasi.
- `~/workspace/custom-skills/threejs-motion-mastery/detail-animasi-benar.md` — animasi Three.js yang benar dari pendalaman kode 2026-12-15: delta-time, timing/spacing, walk/run/idle, look-at, IK, secondary motion, facial, blend, AnimationMixer, morph, skinned mesh, kamera animasi. Buka dengan `muse.read` sebelum menganimasikan karakter apa pun.
