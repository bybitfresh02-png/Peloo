# Detail: detail-semalam-performa.md

Performa kartu alpha dan draw call — Semalam 61, 65–69.

Biaya alpha, gabung mesh statis/sel spasial, bake warna, profil draw call, gabung rig. Sesi 2026-12-15.

Dokumen induknya `detail-semalam-lanjutan.md` di folder yang sama; buka file ini dengan `muse.read` saat topiknya relevan. Angka di bawah hasil lab terverifikasi pada sesi tersebut, bukan janji untuk scene lain — ukur ulang di scene yang sedang dikerjakan. Bagian berurutan; bila resep kemudian menggantikan yang awal, yang kemudian yang berlaku.

## Semalam 61 — Biaya kartu alpha + penipisan seragam

- Lab `practice/semalam-61-performa-kartu.html` + `exporter/shot-semalam61.mjs`, frame t2,5 f0,55 dilihat. 13 mesh kartu alphaTest (12 pohon dekat + 1 garis pohon), 3.920 instans. Bench jujur (render+readPixels drain, median 11): t2,5 lebar f1=2.505 ms → f0,55=2.175 (−13%) → f0,35=1.977 (−21%) → f0=1.686 (−33%); t6,5 medium f1=1.609 → f0,55=1.403 (−13%) → f0=1.200 (−25%). Segitiga hanya turun 178.961→172.841 (−3,4%) saat kartu dimatikan: biaya kartu = fill-rate/overdraw alpha DoubleSide di swiftshader, bukan geometri. Jangan menilai biaya alpha dari hitungan segitiga.
- **Penipisan seragam**: urutan instans kartu diacak deterministik (hash per indeks) sebelum InstancedMesh dibuat, sehingga `mesh.count=floor(n·f)` menipiskan merata di semua pohon/gumpal; tanpa acak, count separuh = separuh pohon kehilangan semua kartu (instans terkelompok per pohon). MAD vs f1: f0,55 = 0,120 (lebar) / 0,412 (medium), piksel beda>8 hanya 0,18%/1,74%; bahkan f0 MAD 0,358/0,791. Default scene kini f0,55 (hemat ±13% frame, siluet tetap bergerigi di frame).
- Catatan: frame-time absolut jauh lebih tinggi dari sesi 08 (CPU bersama jenuh sesi paralel) — yang sahih rasio antar-fraksi dalam satu proses, bukan ms absolut antar-sesi.

## Semalam 65 — Draw call shot lebar: gabung mesh statis per material

- Lab `practice/semalam-65-drawcall.html` (dari 64) + `exporter/probe-semalam65.mjs`, `probe2-semalam65.mjs`, `shot-semalam65.mjs`, frame t2,5 dilihat, MAD vs 64 = 0,003 (identik praktis). Diagnosis terukur: 970 mesh, shot lebar 847 draw call/183.925 tri, medium 267, reaksi 207, hantu 683 — frustum culling bawaan sudah bekerja, masalahnya jumlah mesh set (registry set 739). Penyumbang geometri: Cylinder 316, Icosahedron 225, Plane 105, Box 82. Material unik 548, tapi 360 mesh statis berbagi material (239 cabang pohon satu material kulit kayu).
- Resep `gabungStatis()` jalan sekali saat init: deteksi statis EMPIRIS — snapshot `matrixWorld` di t=0,3,6,5,9,5,12,8,14,5, hanya mesh identik di semua waktu yang digabung (menangkap ayun lampu/hantu/pemeran tanpa tag manual). Lewati InstancedMesh, material transparan, morph. Kunci grup: material uuid + castShadow + receiveShadow + vertexColors + daftar atribut geometri. Geometri di-`toNonIndexed`, `applyMatrix4(matrixWorld)`, atribut digabung manual Float32Array (tak perlu BufferGeometryUtils). Hasil: 827 kandidat, 624 statis, 360 mesh → 20 mesh gabungan, hemat 340 call potensial.
- Hasil nyata per shot: lebar 847→604 call (tri +2,4k), medium 267→225, reaksi 207→164, hantu 683→485. Hemat nyata < potensial karena mesh gabungan bounding sphere-nya se-scene sehingga selalu digambar (frustum culling per-mesh hilang) — di shot medium tri naik 119k→124k dan ms/frame SwiftShader malah 204→222 (noise, tapi arahnya masuk akal); lebar 61→51 ms. Gabung per sel spasial (Semalam 66) mengembalikan culling itu.
- Jebakan: deteksi statis via matrix tidak menangkap animasi vertex (flutter hem) atau material (kedip jendela) — hem selamat karena induknya bergerak, kedip selamat karena materialnya memang sudah dibagi; mesh statis ber-vertex-animasi wajib ditandai manual sebelum pass ini dipakai di scene final.

## Semalam 66 — Gabung statis per sel spasial

- Lab `practice/semalam-66-sel-spasial.html` + `exporter/probe-semalam66.mjs`, frame t2,5/t6,5 dilihat, MAD vs 65 = 0,005. Resep: menggabung se-scene per material membunuh frustum culling karena bounding sphere hasil gabungan sebesar scene. Tambahkan sel XZ ±7 m (dari pusat bbox dunia tiap mesh) ke kunci grup: hasil gabungan lokal (jari median 2,76 m), call naik kecil (+2–17/shot) tapi segitiga shot dekat turun 3–4%. Sel 3,5 m lebih buruk: call naik jauh, segitiga nyaris tak berubah — ukuran sel optimum kasar, bukan sekecil mungkin. Verifikasi MAD frame terhadap versi tanpa sel (≈0) untuk membuktikan tak ada mesh hilang.

## Semalam 67 — Bake warna material ke vertex color

- Lab `practice/semalam-67-bake-warna.html` (dari 66) + `exporter/probe-semalam67.mjs`, frame t2,5/t6,5 dilihat, MAD vs 66 = 0,003/0,015 (identik praktis). Resep: kunci grup gabung statis bukan lagi `material.uuid` melainkan tanda tangan material TANPA `color` (tipe, semua map uuid, roughness, metalness, emissive+intensity, flatShading, side, bumpScale, shininess/specular, fog, toneMapped) + sel XZ 7 m + atribut geometri selain `color`. Warna tiap mesh dibakar ke atribut `color` vertex, dikalikan vertex color lama bila ada; material gabungan = klon dengan `color` putih + `vertexColors=true`. Aman ruang warna: `material.color` dan vertex color sama-sama linear di shader, hasil kali identik.
- Hasil: 592 mesh statis (260 material unik) → 49 mesh gabungan (66: 352→34). Draw call lebar 621→478, medium 227→187, reaksi 167→122, hantu 499→391; segitiga shot dekat naik tipis (+1–2,7k) karena culling per-sel lebih kasar, lebar tetap. Jari bounding sphere median 2,66 m.
- Batas: emissive tidak bisa dibakar ke vertex color dengan material standar (tetap masuk kunci); roughness/metalness beda tetap memisah grup — kuantisasi roughness ke bucket kasar hanya bila call masih dominan (profil Semalam 68 menunjukkan bukan prioritas), wajib MAD untuk membuktikan tak mengubah rupa.

## Semalam 68 — profil atribusi draw call tersisa

- Metode: matikan kategori satu-satu (visible=false) lalu render ulang; selisih `renderer.info.render.calls` = biaya kategori termasuk pass bayangan. Jumlah atribusi = total persis (478) karena caster terhitung di kategorinya; pass bayangan diukur terpisah dgn `shadowMap.enabled=false` + `material.needsUpdate` semua (mahal: recompile, probe 4 shot 164 dtk — jangan di loop render).
- Shot lebar 478 call: dinamis 240 (50%, 235 mesh hero+hantu+singleton statis), transparan 82 (81 mesh, dikecualikan dari gabung 65-67), instans 60 (62 mesh), titik/garis 55 (48 asap sprite + bintang dll), gabungan statis cuma 41. Pass bayangan hanya 8-10 call (10 caster) — bukan masalah.
- Shot dekat sudah ramping krn frustum culling: medium 187, reaksi 122 (dinamis 68), hantu 391. Titik/garis 55→2 di shot dekat (culling Points bekerja; aproksimasi boundingSphere manual salah utk Points — percaya atribusi toggle, bukan hitung frustum sendiri).
- Target tersisa sesudah gabung rig (Semalam 69): transparan statis (bank kabut, halo) digabung per material dengan hati-hati urutan sortir, dan asap 48 sprite → satu Points berukuran per-partikel. Kuantisasi roughness bukan prioritas: gabungan statis hanya 41 call.

## Semalam 69 — Gabung mesh dinamis statis-terhadap-induk rig

- Lab `practice/semalam-69-gabung-rig.html` + `exporter/probe-semalam69.mjs`, frame t2,5/t6,5 dilihat, MAD vs 68 t2,5 = 0,003. Target dari profil 68: dinamis 240/478 call lebar. Resep `gabungRig()` sesudah `gabungStatis()`: kandidat mesh non-instans non-transparan berinduk bukan scene, tanpa anak (menghapus mesh beranak ikut membuang anaknya), tanpa morph/skin. Deteksi empiris 20 sampel waktu (0–14,25 langkah 0,75): matriks LOKAL + `visible` + warna/emissive/opacity material + checksum posisi vertex identik semua — checksum vertex wajib karena animasi vertex (flutter hem) tak terlihat di matriks, pelajaran 65. Kunci grup: induk uuid + tanda material tanpa warna (67) + cast/receive + atribut; geometri `applyMatrix4(m.matrix)` ke ruang induk, warna dibakar vertex, hasil ditambah ke induk yang sama sehingga rig tetap menganimasikannya.
- Hasil: 213 kandidat, 199 tetap, 124 mesh dari 57 induk → 23 mesh gabungan (hemat 101). Draw call: lebar 478→377, medium 187→157, reaksi 122→109, hantu 391→320; segitiga praktis sama. Sisa dinamis = mesh yang memang beranimasi lokal (kelopak, pupil, mulut, ruas yang berputar sendiri) + singleton per induk/material.
- Batas: sampel 0,75 dtk bisa melewatkan toggle visible/material sangat singkat di antara sampel; untuk scene final naikkan kepadatan sampel di sekitar cue scare, atau tandai mesh ber-toggle manual. Mesh beranak dikecualikan — bila detail rig beranak banyak, gabung rekursif daun-ke-akar adalah langkah lanjutan.
