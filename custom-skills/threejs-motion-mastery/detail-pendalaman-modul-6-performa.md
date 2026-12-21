# Modul 6 — WebGPU dan performa CPU-only

Detail terverifikasi 2026-12-14: angka ukur SwiftShader, jalur lab/audit, dan batas lab performa. Aturan inti ada di `detail-pendalaman-modul-9-16.md`; angka absolut hanya berlaku untuk scene dan mesin yang diukur.

## WebGPU compute hidup di SwiftShader, setara CPU
Lab `practice/webgpu-compute-profil.html`, audit `exporter/audit-webgpu.mjs` LULUS 7/7, frame dilihat.
- **WebGPU tersedia headless** dengan flag `--enable-unsafe-webgpu` (di samping swiftshader): adapter `google swiftshader`, limit maxComputeWorkgroupSizeX 256, maxStorageBufferBindingSize 128 MB. Kernel WGSL mentah (storage buffer partikel vec2 pos+vel, uniform dt/grav/steps, workgroup 64, loop langkah di dalam shader) 65.536 partikel × 120 langkah: GPU 75–96 ms vs CPU JS 87–92 ms, selisih maks vs cermin CPU 7,1e-6 — **setara, bukan lebih cepat**, karena SwiftShader = software di CPU yang sama + overhead readback mapAsync. Nilai WebGPU di mesin ini = jalur kode siap GPU sewaan + determinisme, bukan kecepatan.
- **Pola verifikasi compute**: cermin CPU rumus identik + readback penuh + selisih maks; seed hash sinus deterministik sama di kedua sisi (seed di CPU, diunggah). Loop banyak langkah di dalam satu dispatch menghemat overhead submit; untuk film, dispatch per frame tanpa readback (render langsung dari buffer) adalah pola GPU asli — readback hanya untuk audit.
- Jebakan: klaim "GPU lebih cepat" gagal audit pertama (95,6 vs 92,2 ms) — di CPU-only jangan janjikan speedup WebGPU; ukur dulu.

## Profiling biaya fitur render SwiftShader
Lab `practice/profiling-render.html` (240 mesh individual, 99k tri, 481 draw dgn shadow), audit `exporter/audit-profiling.mjs` 6/6, median 9 frame + readPixels 1px sinkronisasi.
- Angka 960×540: dasar standard+shadow1024 **593 ms**; tanpa shadow 411 (−31%); shadow2048 688 (+16%); 480×270 371 (−37%, bukan −75%: biaya vertex/draw tetap); 1280×720 799 (+35%); +bloom 630 (**+6% saja**, mip-chain resolusi rendah — bloom murah, jangan korbankan); lambert 495 (−16%); basic tanpa shadow 227 (−62%).
- Urutan tuas hemat CPU-only: matikan/kecilkan shadow > turunkan resolusi render (upscale saat encode) > material lebih sederhana > bloom/post hampir gratis. Draw call berlipat dua saat shadow nyala (pass kedalaman) — kurangi castShadow hanya ke aktor penting.
- Metode: pemanasan 3 frame (kompilasi shader/alokasi shadow map) sebelum ukur, median bukan rata-rata, readPixels memaksa sinkron agar SwiftShader tidak mengantre diam-diam.

## Instancing/LOD/culling di SwiftShader
Lab `practice/instancing-lod-culling.html`, audit `exporter/audit-instancing.mjs` 7/7, frame dilihat. 1200 icosahedron (80 tri), 960×540 tanpa shadow.
- **Instancing TIDAK mempercepat render CPU-only**: individual 681 draw/54k tri (culling per mesh) 277 ms vs instanced 2 draw/96k tri 298 ms. Draw call murah di SwiftShader; yang mahal segitiga+piksel. InstancedMesh satu bounding sphere = culling hilang total.
- Chunk instanced 32 sel ruang: 27 draw/77k tri/291 ms — culling sebagian pulih tapi granularitas kasar (sel tepi frustum ikut digambar utuh); tetap kalah tri dari culling per mesh. Chunk lebih halus = lebih banyak draw, tukar-menukar.
- Tanpa culling individual: 1201 draw/96k tri/304 ms — culling bawaan memangkas 43% tri, hanya ~9% ms (objek di luar layar murah di vertex, nol piksel).
- **LOD tuas nyata**: 300 objek hi 24×18 (155k tri) 310 ms → lo 8×6 (24k tri) 78 ms (−75%). Ambang jarak harus di atas jarak objek terjauh di shot dekat (7 m gagal: semua sudah level rendah; 18 m benar). Bandingkan LOD dengan culling dimatikan agar cakupan sama — kamera jauh melihat lebih banyak objek, menutupi hemat level.
- Anggaran CPU-only: prioritaskan potong segitiga terlihat (LOD, geometri ramping, culling) di atas potong draw call; instancing tetap wajib untuk GPU sewaan nanti, tapi jangan harap speedup di mesin ini.

## Compute particles / fluid palsu
Lab `practice/compute-fluid-palsu.html`, audit `exporter/audit-fluid.mjs` 8/8, frame dilihat. 24.000 partikel, typed arrays datar, dt tetap 1/60, seek deterministik (hash seek(4) identik dua kali).
- Resep fluid palsu tanpa solver: medan analitik curl-ish (sinus silang, divergensi ~0) + vortex sumbu kolom falloff + tarik lembut ke sumbu + apung; kecepatan dikejar eksponensial `v += (f - v*damp)*dt*k`, bukan ditambah mentah — stabil tanpa CFL. Umur partikel + pudar sin(umur/hidup·π) menyembunyikan respawn.
- **Trig adalah biaya utama sim CPU**: 6 sin/cos × 24k = 8,05 ms/langkah; tabel sinus 4096 (`TAB[((x*651.9)|0)&4095]`, cos = geser 1024) + gaussian→rasional `1.15/(1+r²·0.42)` memangkas ke 1,7–3,0 ms (−65%+), visual tak berubah. Di GPU trig murah — tabel hanya untuk jalur CPU/SwiftShader.
- Jebakan visual: plafon clamp keras = tudung datar menumpuk; rem lembut `if(y>2.4) fy-=(y-2.4)*1.6` + umur pendek (2,1–3,6 dtk) + apung 0,62. Additive blending jenuh putih: opacity 0,55, ukuran 0,034, skala warna kecepatan /4,2 bukan /2,6.
- Render partikel nyaris gratis: 2 draw call, 0 segitiga; biaya seluruhnya di sim. Anggaran: 24k partikel ≈ 2–3 ms/langkah CPU, jauh di bawah biaya render frame (~600 ms) — naikkan jumlah partikel sebelum mengorbankan hal lain.

## Anggaran render CPU-only & preset kualitas
Lab `practice/anggaran-render.html`, audit `exporter/audit-anggaran.mjs` 7/7, frame dilihat. Scene wakil ringan (18,6k tri, 25 draw, 5 figur kapsul + 240 kotak instanced + debu Points).
- Preset terukur (median 5 frame): Pratinjau 480×270 tanpa shadow 6k partikel = 102 ms/frame (0,26×); Standar 960×540 shadow1024 24k = 399 ms; Final 960×540 shadow2048 48k + fill = 503 ms (1,26×). Ekstrapolasi 1.800 frame (60 dtk): 3,1 / 12,0 / 15,1 menit untuk scene seringan ini — scene film nyata ±3,1 dtk/frame karena post/material jauh lebih berat, jadi angka absolut hanya berlaku per-scene.
- **Jebakan ukur**: `gl.finish()` TIDAK memblokir di ANGLE/SwiftShader (terukur 1,3–2,8 ms palsu, ~150× terlalu optimistis); wajib `gl.readPixels(0,0,1,1,...)` sesudah render untuk memaksa sinkron, seperti lab profiling di atas.
- Aturan anggaran: sebelum render panjang, bench 5 frame median preset Standar di scene itu sendiri, kalikan jumlah frame, baru putuskan; iterasi visual selalu di Pratinjau (¼ biaya), Final hanya +26% dari Standar sehingga shadow2048+partikel ganda layak untuk render akhir bila Standar sudah terjangkau. Partikel Points 24k→48k nyaris tak terasa dibanding shadow/resolusi.

## Batas bukti performa

Fluid lab bukan SPH (tanpa tabrakan/kepadatan), WebGPU lab belum render langsung dari buffer tanpa readback, dan TSL belum dipakai pada lab ini (WGSL mentah yang terbukti). Audit gabungan: `exporter/audit-modul6-gabung.mjs`; grid `modul6-grid.png`.
