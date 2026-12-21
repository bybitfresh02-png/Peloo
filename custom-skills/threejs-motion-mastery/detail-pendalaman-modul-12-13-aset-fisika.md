# Modul 12–13 — Pipeline aset, fisika, partikel

Detail terverifikasi 2026-12-14: audit aset, lisensi tercatat saat itu, retarget, estimasi KTX2, Rapier, tali, partikel, cairan palsu, dan kehancuran. Aturan inti ada di `detail-pendalaman-modul-9-16.md`; status lisensi dan keadaan encoder wajib dicek ulang sebelum dipakai sekarang.

## Audit pipeline glTF asli vs optimized
- Lab `practice/aset-gltf-audit.py` (tanpa dependensi) → `aset-gltf-laporan.md/.json`, audit 14/14 atas 11 GLB di `practice/assets/`. Parser GLB manual: header 12 byte (magic 0x46546C67, versi 2, panjang total), chunk JSON (0x4E4F534A) di offset 12, chunk BIN (0x004E4942) sesudahnya; validasi bufferView di dalam BIN, batas accessor finite, tanpa URI eksternal = aset mandiri siap kirim.
- **Angka optimasi nyata** (glTF-Transform v4.5.1, Draco + WebP): 5 pasangan 8,84 MB → 2,15 MB (24,3%); per aset CesiumMan 0,23×, Michelle 0,24×, Soldier 0,26×, Xbot 0,21×, RobotExpressive 0,39× (tanpa tekstur, hemat hanya dari Draco). Jumlah mesh & animasi utuh di semua pasangan; skin tak terpakai dibuang (Robot 2→1) — aman.
- **Konsekuensi loader**: optimized mewajibkan (`extensionsRequired`, bukan sekadar used) `KHR_draco_mesh_compression` (+ `EXT_texture_webp` bila bertekstur) — GLTFLoader polos GAGAL memuatnya; wajib `DRACOLoader.setDecoderPath()` terpasang sebelum load, WebP ditangani browser native. Audit ekstensi-wajib-vs-decoder-terpetakan mencegah aset tak termuat lolos ke film. Fox.glb terdeteksi belum dioptimasi.

## Bukti muat optimized Draco di browser
- Lab `practice/aset-draco-muat.html` + audit `exporter/audit-draco-muat.mjs` **6/6**: 5 aset optimized (Draco+WebP) termuat GLTFLoader+DRACOLoader tanpa pageerror, tekstur WebP tampil, animasi menggerakkan tulang (delta maks 0,18–1,20 m).
- **Waktu muat+decode lokal di CPU VM ini murah**: 89–192 ms/aset, total 5 aset ±0,7 dtk (CesiumMan 192, Michelle 154, RobotExpressive 106, Soldier 133, Xbot 106 ms) — decode Draco bukan bottleneck; hemat ukuran 76% layak dipakai default. `draco.preload()` sebelum load pertama agar init wasm tak membebani aset pertama.
- **Jebakan pemilihan klip**: klip terpanjang ≠ aksi utama (Soldier terpanjang = Idle 1,97 dtk gerak 0,033 m; Xbot = headShake gerak 0,032 m) — pilih klip bernama walk/run/dance terpanjang, atau ukur delta tulang per klip. TPose/idle harus disaring eksplisit.
- **Normalisasi skala aset**: tinggi asli bervariasi liar dan satuan file tidak bisa dipercaya; skala ke tinggi target dan geser kaki ke tanah. Untuk aset ber-skin jangan pakai `Box3.setFromObject` — pakai rentang posisi dunia tulang (lihat Retarget); angka tinggi berbasis Box3 pada lab ini perlu dicurigai.
- Audit GLB butuh server HTTP lokal (fetch file:// diblokir) + route CDN→node_modules dengan MIME `application/wasm` untuk decoder.
- Kelemahan lab: waktu muat lokal tanpa jaringan.

## Manifest lisensi & provenans aset
- Lab `practice/aset-manifest-lisensi.py` → `aset-manifest.json/.md`, audit **8/8**: 11 GLB, sha256 per file, status tiga tingkat (tertanam/diketahui/belum-terverifikasi), aturan keras: tanpa lisensi tertulis = tidak aman komersial.
- **Copyright tertanam mengalahkan ingatan**: Fox.glb dikira CC0, ternyata `asset.copyright` = "CC-BY 4.0 Model by PixelMannen..." — selalu baca metadata file dulu sebelum percaya tabel/catatan. Hanya 1 dari 11 aset punya copyright tertanam; sisanya bergantung catatan provenans saat unduh.
- Hasil jujur: aman komersial 5/11 (CesiumMan CC-BY wajib atribusi, Fox CC-BY wajib atribusi, RobotExpressive CC0); Michelle/Soldier/Xbot turunan Mixamo = belum-terverifikasi, hanya belajar/preview lokal, ganti prosedural/CC0 sebelum distribusi.
- Varian optimized mewarisi status lisensi aslinya (optimasi tidak mengubah hak). Manifest + hash = bukti aset mana persis yang dipakai film, wajib disimpan bareng proyek.
- Kelemahan catatan 2026-12-14: lisensi "diketahui" berasal dari provenans baku dan belum diverifikasi ulang ke halaman sumber.

## Retarget animasi antar-rig
- Lab `practice/aset-retarget.html` + audit `exporter/audit-retarget.mjs` **8/8**: klip Xbot `walk` (195/201 track cocok) + Soldier `Run` (147/156) dipindah ke Michelle (asli hanya SambaDance). Gerak tulang 0,74/1,01 m, kaki min +0,10/+0,07 m (tak menembus tanah), pinggul 1,03–1,08/0,93–1,03 m; screenshot dilihat, walk terbaca jalan, run lengan terangkat khas Soldier memegang senjata.
- **Jebakan 1 — nama sama ≠ frame sama**: rig mixamorig identik nama tapi konvensi sumbu beda per file (Xbot hips y≈104, Michelle z≈−102, Soldier z≈+106; semua cm di bawah armature scale 0,01). Salin track mentah = figur meledak 56–424 m; delta rest-pose lokal saja = kaki terlipat ke kepala (frame induk beda).
- **Resep retarget ruang-dunia** (tulis sendiri, ±40 baris): per tulang D = qRestDuniaTarget·qRestDuniaSumber⁻¹; qDuniaTarget(t)=D·qDuniaSumber(t); lokal = qIndukDuniaTarget(t)⁻¹·qDuniaTarget, dihitung rekursif urutan hierarki, sampel 30 fps dari interpolant track. Posisi hips: delta dunia sumber × rasio tinggi pinggul (0,987/0,967) ditambah rest dunia target, lalu ke lokal via invers matrixWorld induk.
- **Jebakan 2 — `SkeletonUtils.retargetClip` tak langsung jalan** untuk struktur ini: target/source harus SkinnedMesh (`.skeleton`), track sumber wajib dinamai `.bones[nama].quaternion`, track hasil bernama sama sehingga mixer harus berakar di SkinnedMesh — dan tetap menghasilkan klip konstan karena bone bukan anak mesh (matrixWorld tak ter-refresh). Resep ruang-dunia di atas lebih dapat diprediksi.
- **Jebakan 3 — `Box3.setFromObject` menipu SkinnedMesh** di bawah armature scale 0,01: geometri sudah meter (1,66 m) tapi matrixWorld mengecilkannya → box ±0,002 m, skala normalisasi 439×. Normalisasi tinggi aset ber-skin dari rentang posisi dunia tulang (yMin–yMax), bukan Box3. (Render lab muat Draco tampak wajar karena skinning mengompensasi, tetapi angka tingginya tidak valid.)
- Kelemahan: retarget hanya rig bernama sama; beda proporsi ekstrem belum diuji (kaki bisa melayang/menembus), tanpa IK kaki penempel tanah.

## KTX2 vs WebP: unduhan ≠ VRAM
- Lab `practice/aset-ktx2-estimasi.py` → `aset-ktx2-estimasi.md/.json`, audit 8/8. Pada 2026-12-14 encoder `toktx`/`gltfpack`/`basisu` tidak terpasang di VM, jadi belum ada bukti encode KTX2/meshopt dari lab ini; yang terukur estimasi dari 15 tekstur tertanam 11 GLB nyata.
- Angka: unduh tekstur total 1,81 MB tetapi VRAM RGBA8+mip (×4/3) 48,0 MB; KTX2 UASTC (8 bpp = 1 B/px + mip) 12,0 MB (hemat 4×), ETC1S (~4 bpp) ±6,0 MB. Semua tekstur POT (NPOT 0).
- **Pelajaran kunci terbukti**: pasangan Michelle asli→optimized WebP unduh tekstur 0,69→0,05 MB, tetapi VRAM identik 5,33 MB (dimensi sama, decode ke RGBA). WebP/PNG menghemat bandwidth saja; hanya format GPU-native (KTX2/Basis: UASTC kualitas, ETC1S ukuran) yang menghemat VRAM + waktu upload. Draco/meshopt analog untuk geometri: hemat unduh, decode ke buffer penuh di GPU.
- Resep keputusan: aset web kecil/HP lemah → KTX2 ETC1S + meshopt; kualitas tekstur kritis (wajah) → UASTC; WebP cukup bila VRAM longgar dan pipeline sederhana. Bukti nyata butuh `toktx` (KTX-Software) + `KTX2Loader.setTranscoderPath`.
- Kelemahan lab: estimasi rumus, belum encode/decode nyata, kualitas visual ETC1S belum dinilai.


## KinematicCharacterController Rapier
- Lab `practice/fisika-karakter-kontrol.html`, audit `exporter/audit-karakter-kontrol.mjs` **9/9**: kapsul (halfHeight 0,55, r 0,3) jalan 1,05 m/dtk pra-simulasi 60 Hz 570 langkah direkam → seek deterministik; naik anak tangga 0,3 m (pusat y 0,86→1,16), tanjakan 26,6° (y 1,60 di tengah), platform 1,1 (y 1,96), berhenti di dinding x=4,6 pada x=4,29 (= muka dinding − r − offset), grounded 100%, kaki min +0,007 (offset controller 0,01). Sim kedua: `setApplyImpulsesToDynamicBodies(true)` + `setCharacterMass(70)` mendorong peti 0,6 m density 20 sejauh 1,02 m dalam 3 dtk.
- Resep: `world.createCharacterController(0.01)`, `enableAutostep(0.35,0.2,true)`, `enableSnapToGround(0.3)`, `setMaxSlopeClimbAngle(50°)`, `setMinSlopeSlideAngle(55°)`; tiap langkah `computeColliderMovement(collider, delta)` → `computedMovement()` → `setNextKinematicTranslation` → `world.step()`.
- **Jebakan terbukti (uji node 6 kombinasi)**: vy negatif saat grounded (−1 m/dtk gaya "menempel tanah") MEMBATALKAN autostep — tokoh tersangkut di muka tangga x=−0,32 selamanya, naikkan maxHeight ke 0,5 tidak menolong. vy=0 saat grounded + snapToGround = autostep bekerja. Gravitasi manual tetap diakumulasi saat melayang.
- Kelemahan: tokoh kapsul tanpa animasi kaki, belum uji lompat/langit-langit rendah/turunan curam, dorong peti belum divisualkan.

## Tali: rantai Rapier vs Verlet catenary
- Lab `practice/fisika-tali-rope.html`, audit `exporter/audit-tali-rope.mjs` **8/8**, frame dilihat. Kiri tali Verlet/PBD 25 titik pin dua ujung (panjang 1,28× bentang 2,8 m → sag y 2,41, stretch maks 0,26% dengan 24 iterasi × 2 substep), beban tengah gravitasi ×4,5, angin hembusan deterministik, tabrakan bola proyeksi keluar (jarak min 0,488 ≈ r+0,02 kontak terbukti). Kanan rantai Rapier 12 segmen spherical joint + lampu bandul dilepas 35°: periode terukur 2,92 dtk vs teori 2π√(L/g)=3,09 (L=2,38 m, selisih 5,8% karena massa rantai tersebar), stretch maks 5,5%, amplitudo meluruh 1,37→1,22 m/9 dtk.
- **Jebakan 1 — anchor joint harus berimpit saat lahir**: badan segmen wajib dirotasi sejajar arah tali awal (quaternion Rz sudut lepas) agar anchor lokal ±SEG/2 bertemu; tanpa rotasi anchor meleset 0,11 m dan rantai menyentak.
- **Jebakan 2 — rasio massa beban:segmen meledakkan solver**: beban 1,03 kg vs segmen 0,0014 kg (715×) = rantai meledak amplitudo 19 m. Perbaiki lewat density: segmen density 200 (0,036 kg), beban density 15 (0,26 kg) → stabil. Aturan: massa per segmen jangan <1/10 massa beban ujung; naikkan density segmen, bukan turunkan gravitasi.
- Pilihan: tali dekoratif/catenary/lampu gantung horor cukup Verlet (stretch 0,26%, murah, deterministik); Rapier chain hanya bila tali harus mendorong/menarik benda dinamis lain — dan terima stretch 5%.
- Kelemahan: beban tengah tertutup bola di frame, tali tube radius tetap (belum menipis), belum tali putus/self-collision.

## Partikel debu/abu/hujan analitik
- Lab `practice/fisika-partikel.html`, audit `exporter/audit-partikel.mjs` **9/9**, frame dilihat. Resep inti: posisi partikel = fungsi analitik f(seed,t) tanpa state simulasi (RNG mulberry32 per partikel, wrap modulo kotak) → seek deterministik gratis, tanpa pra-rekam, tanpa akumulasi galat. Simulasi ber-state hanya perlu bila partikel saling berinteraksi/menabrak benda bergerak.
- Tiga rezim dibedakan kecepatan terminal + gerak sekunder, terukur turunan numerik: debu v=0,064 m/dtk (jumlah 2 sinus tak-sepadan = Brown semu, RMS simpangan 0,095 m, hanyut bersih ~0), abu v=0,48 m/dtk + flutter ayun rentang x 0,50 m (seret udara: jatuh lambat WAJIB berayun, kalau lurus terbaca salju/bintik), hujan v=7,58 m/dtk miring angin 12,5°.
- Hujan jangan titik: segmen garis searah vektor kecepatan, panjang streak = |v|×waktu shutter (7,38×1/30=0,25 m). Titik hujan terbaca bintang; streak kepanjangan (>0,4 m) terbaca garis kecepatan kartun. Arah streak harus searah vektor (termasuk angin), bukan vertikal.
- Rendering: tekstur radial canvas 64px (titik tanpa map = kotak), `depthWrite:false`+`frustumCulled:false` (bounding sphere basi saat posisi di-update manual), debu AdditiveBlending di berkas cahaya, abu NormalBlending (aditif membuat abu menyala), `sizeAttenuation:true`.
- Jebakan ukur kecepatan: turunan numerik harus membuang sampel yang melompat wrap (d>0,2 dalam 0,01 dtk) atau rata-rata meledak.
- Kelemahan: abu terlalu kecil/seragam, debu di luar berkas tetap terlihat (seharusnya memudar di luar volume cahaya — perlu faktor jarak-ke-berkas di shader), hujan tanpa cipratan lantai, tepi berkas keras.

## Cairan palsu & kehancuran sederhana
- Lab `practice/fisika-cairan-hancur.html`, audit `exporter/audit-cairan-hancur.mjs` **10/10**, 3 frame dilihat. Kiri cairan palsu tanpa solver: permukaan plane 56×30 vertex = 2 gelombang sinus jalan (amp dasar 0,027 m) + riak tetes gaussian muka meluas 0,85 m/dtk amp 0,06 meluruh exp(-1,8t) (terukur 0,034 > dasar; amp 0,035 awal kalah dari gelombang dasar — riak harus ≥2× amp dasar agar terbaca), cincin riak RingGeometry skala+fade sinkron, tetes jatuh gravitasi nyata (1,7 m → 0,589 dtk, v sentuh 5,77 m/dtk, skala y memanjang 1+0,10v), genangan radius ∝ akar(t) 0,28→0,90 m (volume tetap menipis, bukan linear).
- Kanan kehancuran pra-pecah: dinding 42 bata, impuls radial exp(-1,35·d) dari titik hantam + delay rambat 0,045·d, lintasan pra-rekam 240 Hz → sampel 30 fps (seek deterministik, interpolasi render), pantul lantai restitusi 0,35 + gesek kontak ×0,82 (vx/vz) ×0,6 (rotasi) → runtuhan diam total t=9–12 (gerak 0), geser maks 1,66 m, 25/42 bata bergerak.
- **Jebakan**: tanpa model penopang tumpukan, bata berimpuls kecil pun jatuh ke lantai (roboh total 35/42 terlihat seperti tumpukan rata) — beri ambang mortar: kuat≤0,16 bata tetap berdiri, hasilnya dinding sisa sebagian yang jauh lebih terbaca sebagai kehancuran. Decay impuls exp(-0,85d) terlalu landai; exp(-1,35d) melokalisasi lubang.
- Kelemahan: permukaan air gelap dari sudut kamera (riak sulit terlihat di still), bata tak saling bertumpuk (interpenetrasi puing), tanpa debu hantaman.

## Audit gabungan aset dan fisika

`practice/aset-audit-modul12.py` dan `practice/fisika-audit-modul13.py` menjalankan lab anak berurutan (satu Chromium pada satu waktu), mem-parse baris `AUDIT a/b` terakhir tiap lab, dan gagal keras bila ada lab tanpa baris audit.
