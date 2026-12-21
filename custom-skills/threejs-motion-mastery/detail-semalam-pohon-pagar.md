# Detail: detail-semalam-pohon-pagar.md

Pohon, kartu daun, dan pagar bambu — Semalam 51–58.

Garis pohon, cabang, tekstur/kartu daun, pagar bilah belah dan ujungnya. Sesi 2026-12-15.

Dokumen induknya `detail-semalam-lanjutan.md` di folder yang sama; buka file ini dengan `muse.read` saat topiknya relevan. Angka di bawah hasil lab terverifikasi pada sesi tersebut, bukan janji untuk scene lain — ukur ulang di scene yang sedang dikerjakan. Bagian berurutan; bila resep kemudian menggantikan yang awal, yang kemudian yang berlaku.

## Semalam 51 — Garis pohon: batang + variasi kanopi

- Lab `practice/semalam-51-garis-pohon.html` (dari 50) + `exporter/shot-semalam51.mjs`, frame t6,5/t9,5 dilihat, 1 kalibrasi. Kelemahan 50: 64 gumpal kanopi satu warna 0x0d1a12 tanpa batang menyatu jadi bukit hijau mulus.
- **Resep**: 40 pohon, batang silinder instanced tinggi 1,58–2,98 m miring acak kecil, kanopi 2–3 gumpal per pohon (120 instans, gumpal samping 0,72× dan bergeser ±0,75 m) agar siluet tak bulat tunggal, warna per-instans `setColorAt` HSL hue 0,34–0,41 / sat 0,28–0,50 / lightness 0,016–0,050.
- **Jebakan MeshBasicMaterial + instanceColor**: warna tampil penuh tanpa cahaya malam; lightness HSL 0,045–0,12 yang terdengar "gelap" terbaca hijau terang kartun. Untuk siluet malam MeshBasic, lightness wajib ≤0,05 dan variasi cukup dari rentang 0,016–0,050 (3×). Ingat material dasar putih bila memakai instanceColor.
- Hasil: batang terbaca, kanopi bervariasi terang-gelap, garis pohon terpisah dari lapis bukit. Batas: gumpal tetap bulat dari dekat; cabang di Semalam 54, tekstur/kartu daun di Semalam 56–57.

## Semalam 53 — Pagar bambu bilah belah

- Lab `practice/semalam-53-pagar-bambu.html` + `exporter/shot-semalam53.mjs`, frame t6,5 dilihat sebelum/sesudah + 1 kalibrasi. Pagar lama 17 tiang silinder seragam jarak 0,7 m satu warna diganti 47 bilah bambu belah instanced (Box 0,165×h×0,028, jarak 0,24) bertekstur canvas serat vertikal + 3 garis ruas + noda, tinggi 0,55–1,28 (1 patah pendek, 4 miring >0,08 rad, rotasi Y acak ±0,175), 94 ikatan tali gelap di persilangan 2 rel (disembunyikan bila di atas bilah patah), rel 8 segmen bersambung miring/sag acak kecil bukan 2 silinder lurus 11,6 m.
- **Jebakan instanceColor × map**: warna instans lightness HSL 0,30–0,64 yang terasa "cokelat malam" mengalikan map yang sudah cokelat → siluet hitam pekat, tekstur hilang. Obat ganda: lightness instans 0,58–0,92 (variasi tetap 1,6×) + `emissiveMap`=map, emissive 0x7d6238 intensitas 0,42 (pola rumah 40). Aturan: bila map sudah berwarna, instanceColor adalah pengali kecerahan mendekati putih, bukan warna absolut.
- Batas: ikatan tali nyaris tak terbaca di jarak ini, celah antar-bilah masih teratur; ujung miring/serabut di Semalam 55.

## Semalam 54 — Cabang garis pohon + jitter kanopi

- Lab `practice/semalam-54-cabang-pohon.html` + `exporter/shot-semalam54.mjs`, frame t6,5/t9,5 dilihat, 1 kalibrasi kapasitas. Garis pohon selatan (51) batang lurus tanpa cabang + gumpal bulat mulus diperbaiki: 266 cabang instanced (silinder menirus satuan-Y, quaternion `setFromUnitVectors` ke pusat tiap gumpal + cabang sekunder bercabang dua dari titik tengah + 26 ranting mati menonjol 0,9–1,7 m keluar siluet pada 55% pohon), panjang cabang 0,49–1,95 m. Kanopi: jitter vertex geometri bersama via hash posisi terkuantisasi (vertex berimpit bergerak sama, tak robek) skala 0,82–1,18 — gumpal jadi bersudut tak beraturan, bukan bola.
- **Jebakan kapasitas InstancedMesh**: alokasi N×6=240 padahal terisi 266 (3 gumpal×2 cabang + ranting mati) — `setMatrixAt` di luar kapasitas diam-diam hilang di typed array, lalu `count=266` membaca matriks sampah di luar buffer → bentuk hitam raksasa menutupi frame. Alokasi wajib ≥ kasus terburuk per instans (di sini N×7) dan audit `count ≤ kapasitas`; gejala khas overflow instans adalah geometri raksasa acak, bukan error konsol.
- Hasil frame: garpu cabang terbaca di bawah kanopi, ranting mati memecah siluet. Batas: cabang di dalam kanopi tak terlihat — yang bekerja hanya garpu bawah + ranting keluar; tekstur daun di Semalam 56.

## Semalam 55 — Ujung bilah pagar miring/bergerigi + serabut

- Lab `practice/semalam-55-ujung-bilah.html` + `exporter/shot-semalam55.mjs`, frame t6,5/t9,5 dilihat. Kelemahan 53 (bilah kotak berujung rata = pabrik) diperbaiki tanpa kehilangan instancing: 4 varian geometri Box segmen-x 6, vertex atas digeser profil miring total −0,13..+0,14 (diskala tinggi instans) + takik lokal ±0,02–0,03 + jitter 0,012; bilah patah dipaksa varian miring ekstrem. Distribusi varian 12/12/11/12 dari 47.
- **Serabut**: 3 serpih kerucut tipis per bilah (141) mencuat 0,03–0,095 m dari garis ujung, posisi dihitung dari profil varian yang sama (`lp=(fx·lebar, (0,5+miring·fx)·h)` diputar kuaternion instans) — serabut wajib mengikuti profil ujungnya atau melayang/menusuk. Warna cokelat pucat 0x8a7448 tanpa emissive: terbaca hanya sebagai tekstur tepi, bukan duri.
- Pola umum: variasi bentuk per-instans yang tak bisa dari matriks saja = beberapa varian geometri InstancedMesh terpisah (4 cukup), bukan mesh individual; alokasi tiap varian N penuh (kapasitas aman, pelajaran 54), `count` diisi sesudah loop.
- Batas: takik nyaris tak terbaca di jarak medium (yang bekerja miringnya), serabut sangat halus.

## Semalam 56 — Tekstur daun kanopi garis pohon

- Lab `practice/semalam-56-tekstur-daun.html` + `exporter/shot-semalam56.mjs`, frame t6,5 dibandingkan 55, 1 kalibrasi. Kelemahan 54 (kanopi MeshBasic bidang hijau kertas) diperbaiki: tekstur canvas 256² berisi 1.500 daun elips kecil (r 2–6,5 px, garis tengah) bertumpuk + 46 blob bayangan radial celah antar-rumpun, repeat 4×3 di UV sferis IcosahedronGeometry (UV azimuth/inclinasi bawaan polyhedron cukup untuk tekstur rumpun, jahitan tak terbaca di malam).
- **Kompensasi pengali**: map × instanceColor gelap (L 0,016–0,050) akan menenggelamkan kanopi; map dibuat terang (mean lightness daun 0,487) dan L instans dinaikkan ke 0,026–0,077. Kalibrasi pertama (900 daun besar, saturasi map 22–48%, L daun s.d. 0,98) terbaca brokoli hijau jenuh terang — obat: daun lebih kecil+lebih banyak, saturasi map 10–26%, L daun 0,34–0,76 distribusi pangkat 1,8 (mayoritas gelap, sedikit kilau). Saturasi map dan instanceColor berlipat: jaga salah satu rendah.
- Batas: siluet gumpal tetap mulus (tekstur tak mengubah outline) — kartu tepi di Semalam 57, pohon dekat di Semalam 58.

## Semalam 57 — Kartu daun tepi siluet kanopi

- Lab `practice/semalam-57-kartu-daun.html` + `exporter/shot-semalam57.mjs`, crop t6,5 dibandingkan 56, 1 kalibrasi. Tekstur daun 56 tak mengubah outline; obatnya kartu alpha-cutout: tekstur canvas 128² transparan berisi 260 daun elips (distribusi radial `pow(hash,0,35)` mendorong daun ke tepi kartu agar potongan alpha bergerigi), `alphaTest 0,35`, DoubleSide, MeshBasic fog mati, 14 kartu per gumpal (1.680 total) di kulit luar `rr=0,95–1,18·r`, arah acak bias atas, menghadap kamera dgn jitter rotY ±0,45 + rotZ acak penuh, ukuran 0,50–0,95 m, instanceColor L 0,036–0,091.
- Kalibrasi: kartu 0,34–0,70 m di rr 0,88–1,05 L≤0,074 nyaris tak terbaca (tenggelam di dalam gumpal/gelap) — kartu tepi wajib menonjol keluar siluet (rr≥0,95) dan lebih terang dari gumpal induknya karena menangkap langit di belakangnya. Pola: tekstur untuk isi, kartu alpha untuk outline; keduanya berbagi bahasa warna daun yang sama.
- Jebakan sisip kode: menambah blok di dalam loop bersarang lewat penggantian teks — kurung tutup loop asal harus dipindah sesudah blok baru, bukan dipertahankan (gejala: `__ready` timeout tanpa error jelas). Shot t9,5 timeout screenshot sekali (CPU jenuh), t6,5 cukup untuk verifikasi langkah ini.
- Batas: kartu datar terbaca bila kamera bergerak menyamping jauh; pohon dekat di Semalam 58.

## Semalam 58 — Tekstur+kartu daun pohon dekat: satu sumber tekstur bersama

- Lab `practice/semalam-58-pohon-dekat.html` + `exporter/shot-semalam58.mjs`, frame t2,5 dilihat 2x (1 kalibrasi). Resep 56/57 diterapkan ke pohon dekat rekursif 36 (12 pohon, kanopiMin 12 gumpal): material kanopi MeshStandard flatShading + `map`+`emissiveMap`=daunTex, tint color dinaikkan 0x1e3524→0x5d7a5c (pengali map, pelajaran 53), emissiveIntensity 0,40; 10 kartu alpha per gumpal (2.240 total) InstancedMesh per pohon dalam ruang lokal grup, orientasi acak penuh (pohon dekat dilihat kamera bergerak — billboard menghadap kamera salah, kartu 3D acak benar), rr 0,92–1,22r, ukuran 0,85–1,55r.
- **Arsitektur**: daunTex/kartuTex diangkat (hoist) ke sebelum `buatPohon` jadi satu sumber bersama pohon dekat + garis pohon selatan; blok definisi lama 56/57 dihapus, pemakai lama tak berubah. Tekstur bersama wajib didefinisikan sebelum pemakai pertama dalam urutan modul, bukan di blok fitur yang menemukannya.
- Kalibrasi: kartu L instans 0,10–0,26 + emissive 0,5 terbaca bercak hijau terang kartun di pohon kanan (kartu MeshStandard menangkap bulan+emissive berlipat) → L 0,055–0,155, emissive kartu 0,35, kanopi 0,40. Kartu dekat lebih gelap dari kartu garis pohon jauh (57: L s.d. 0,091 MeshBasic) karena material Standard+emissiveMap menambah cahaya sendiri.
- Jebakan operasional: screenshot Playwright timeout 30 dtk "waiting for element to be stable" berulang saat CPU jenuh (2.240 kartu alpha + swiftshader); obat `screenshot({timeout:90000})` di exporter, bukan mengulang buta.
- Batas: tekstur daun nyaris tak terbaca di jarak lebar (yang bekerja siluet bergerigi); biaya alpha kartu diukur di Semalam 61.
