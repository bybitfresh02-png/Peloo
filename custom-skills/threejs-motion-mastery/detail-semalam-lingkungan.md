# Detail: detail-semalam-lingkungan.md

Lingkungan desa malam — Semalam 23–52.

Tanah, sawah, langit/bukit, kabut, rumah gedek/ijuk, horizon dua arah, tanah foreground. Sesi 2026-12-14/15.

Dokumen induknya `detail-semalam-lanjutan.md` di folder yang sama; buka file ini dengan `muse.read` saat topiknya relevan. Angka di bawah hasil lab terverifikasi pada sesi tersebut, bukan janji untuk scene lain — ukur ulang di scene yang sedang dikerjakan. Bagian berurutan; bila resep kemudian menggantikan yang awal, yang kemudian yang berlaku.

## Semalam 23 — Tanah anti-papan

- Lab `practice/semalam-23-tanah.html` kiri resep lama vs kanan baru, 3 frame dilihat, 1 kalibrasi. Diagnosis tanah film desa terbaca papan: (1) `stains()` gradien vertikal 120–540 px di tekstur — di lantai sumbu itu jadi arah kedalaman sehingga terbaca garis serat memanjang; (2) bidang datar sempurna + repeat seragam tanpa variasi makro; (3) jalur = kotak terangkat tepi lurus sempurna (garis sambungan papan paling kentara di frame).
- **Resep baru**: tekstur isotropik bertingkat (gumpalan 3 skala alpha rendah, kerikil titik terang+bayangan offset, retak random-walk bercabang, serasah arah acak penuh) + bump selaras; variasi makro via vertex: PlaneGeometry 54×100 segmen, tinggi noise kisi hash 2 oktaf (rentang terukur 0,183 m), warna vertex makro + bercak lembap; jalur bukan geometri terpisah melainkan diratakan (×0,08) + digelapkan di vertex dengan lebar bernoise per-z sehingga tepinya tak beraturan; pemecah geometri instanced: 130 batu dodecahedron, 520 rumput kerucut (dilarang di tengah jalur), 26 ranting, 4 genangan ShapeGeometry tepi noise roughness 0,04. Prop ditaruh dengan fungsi `tinggiDi(x,z)` cermin rumus vertex agar tak melayang/terbenam.
- **Jebakan metrik**: rasio gradien anisotropi tekstur nyaris tak membedakan (lag2 1,064 vs 0,965; lag32 1,073 vs 0,993) karena grain isotropik mendominasi statistik; kesan papan lahir dari gabungan arah streak dalam perspektif + kerataan + tepi lurus jalur. Audit tanah wajib frame dilihat + rentang tinggi/simpangan warna makro (0,115), bukan anisotropi saja.
- Kalibrasi visual: rumput kerucut h0,34 hijau jenuh terbaca paku hijau — turunkan ke h0,20 r0,026 warna 0x24381e skala 0,45–1,25; batu 0x6a655c terlalu putih, pakai 0x57504a maks 0,06 m; genangan CircleGeometry elips sempurna terbaca stiker, wajib tepi noise.
- Batas: rumput tetap kerucut stylized, genangan datar tanpa riak/refleksi langit sungguhan, tekstur masih berulang terlihat dari jauh.

## Semalam 24 — Sawah malam terbaca dari airnya

- Lab `practice/semalam-24-sawah.html`, frame t0,5/3/5,6 dilihat, 1 kalibrasi. Diagnosis sawah gelap film desa: bidang datar hijau sangat gelap + kerucut bibit gelap + fog = massa hitam tak terbaca sebagai sawah.
- **Prinsip: sawah malam terbaca dari AIR, bukan padi.** 5 teras menurun (turun 0,24 m/teras), permukaan air biru-abu lebih terang dari tanah (roughness 0,10, bump riak elips bergeser state(t)), pematang kotak bertekstur rumput sebagai garis ritme, 441 rumpun bibit instanced 3 bilah kerucut pipih miring acak dalam baris rapi (ritme baris = tanda sawah), kabut rendah bidang gradien melayang, kunang-kunang, gubuk siluet berjendela lampu (pantulan titik di air), langit gradien + bulan berhalo + bintang.
- **Jebakan**: metalness 0,55 tanpa envMap membuat air HITAM (logam hanya memantulkan envMap) — air malam pakai metalness ≤0,1 + roughness rendah agar specular directional bulan + hemisphere langit bekerja. Gubuk/prop wajib mengikuti tinggi teras di z-nya (melayang 1 m terbaca jelas). Bidang alas besar gelap di bawah mencegah tepi tanah melayang di atas langit.
- Metrik frame: paruh baru mean 22,4 std 19,4 fraksi gelap 0,356 vs lama 9,4/5,6/0,861. Batas: teras jauh terkompresi, kilau bulan belum jalur tegas, bibit tetap kerucut.

## Semalam 33 — Petak sawah berpematang melintang

- Lab `practice/semalam-33-pematang-sawah.html` (dari 31) + `exporter/audit-semalam33.mjs` **26/26**, frame t2,5 dilihat, 1 kalibrasi. Kelemahan 31 (petak biru bertepi lurus) diperbaiki: tiap teras dibagi 3 petak air terpisah dengan batas x ber-offset hash tak sejajar antar-teras (grid sejajar = terbaca papan catur), 8 pematang melintang kotak 0,26×2,55 m miring acak ±0,03 rad + 16 rumpun rumput instanced di atasnya, tint air per-petak 0,82–1,22 (rentang terukur >0,15) + roughness/emissive bervariasi, kilau bulan segmen aditif putus-putus per petak (30% segmen dibuang hash) bukan jalur mulus.
- Kalibrasi dari frame: air 0x334c66+emissive 0,22–0,42 terbaca kolam biru jenuh → basis 0x27384a, emissive 0,14–0,28; bibit kerucut h0,22 hijau terang terbaca pagar paku di atas air → h0,14 r0,016 warna 0x2e4f24.
- Batas: hanya teras depan yang menonjol di frame lebar (teras belakang tenggelam gelap/fog), tepi petak tetap lurus geometris, baris bibit tetap terbaca paku kecil.

## Semalam 36 — Langit berbintang, bukit siluet, pohon anti-lollipop

- Lab `practice/semalam-36-langit-pohon.html` (dari 35) + `exporter/audit-semalam36.mjs` **39/39** + kedip bintang berubah antar-t dan deterministik saat seek ulang, frame t2,5/t10,3 dilihat, 1 kalibrasi. Kelemahan contact 34/35 (langit kosong hitam, pohon bola di batang) diperbaiki berlapis.
- **Resep latar malam**: kubah SphereGeometry r45 BackSide tekstur gradien canvas (zenit `#050a15` → cakrawala `#24364a` → bawah gelap lagi) `fog:false, depthWrite:false, renderOrder=-10`; 1.600 bintang Points di kubah atas (elevasi bias `pow(hash,0,7)`, terang `pow(hash,2,2)`, 18% hangat, `sizeAttenuation:false`) + subset 130 berkedip opacity dari state(t); bulan CircleGeometry + halo sprite radial + 7 kawah transparan searah cahaya bulan; bukit 3 lapis ShapeGeometry punggungan `pow(fbm(x·0,085),1,4)` di z −34/−26/−19, makin jauh makin terang (perspektif udara) + vertex-color gradien vertikal agar tak pita datar; cakram tanah jauh r44 menutup bocor tepi set.
- **Pohon anti-lollipop**: cabang rekursif 3 tingkat (2–3 anak, sebaran arah ±0,675, menirus r×0,62, batang awal r0,20 panjang 1,22) + kanopi 5+ gumpal Icosahedron detail-1 flatShading ber-jitter vertex, pipih y×0,72, warna bervariasi + emissive hijau sangat kecil agar tak hitam pekat; 8 pohon, cabang/kanopi minimum diaudit.
- **Kalibrasi dari frame**: bukit fbm frekuensi 0,045 amp kecil = pita datar terbaca laut/dinding (rentang punggungan <0,8 gagal audit) → frekuensi 0,085 + pangkat 1,4 + amp 2,3–4,4 + gradien vertex; 850 bintang terlalu jarang di irisan frustum (sebar kubah penuh) → 1.600; batang r0,13 panjang 1,55 = lollipop walau bercabang → r0,20, lebih pendek, sebaran cabang diperlebar; tepi tanah bocor biru langit di sisi frame → cakram tanah jauh + gradien kubah bawah digelapkan.
- Batas: kanopi masih siluet menggumpal gelap (detail daun tak terbaca malam), bukit tanpa tekstur/pohon di punggungan, bulan cakram datar.

## Semalam 37 — Kabut tanah berlapis + rumah desa berjendela

- Lab `practice/semalam-37-kabut-rumah.html` (dari 36) audit **47/47** + drift/padam runtime, frame dilihat, 1 kalibrasi.
- **Kabut tanah dua sistem**: 3 lembar horizontal alphaMap fbm-blob (y 0,12/0,34/0,62, opacity 0,34→0,16 menurun ke atas, drift texture offset arah campur ±, denyut opacity lambat) + 3 bank vertikal jauh (z −7/−11/−15, opacity naik 0,13→0,21, gradien pudar atas DAN bawah). depthWrite mati, renderOrder di atas set. Hantu meluncur menembus bank = kedalaman terbaca; hem tenggelam kabut menyembunyikan tak-berkaki.
- **Rumah panggung siluet**: 6 rumah badan+atap prisma ExtrudeGeometry segitiga+4 tiang+cerobong+pintu gelap+jendela palang; 62% jendela menyala warna hangat bervariasi offsetHSL. Kehidupan latar terarah: satu jendela berkedip hash 18 Hz (12% gangguan), satu **padam tepat 9,9–10,05 sebelum lesatan** — cue lingkungan yang memperkuat scare tanpa teks.
- **Kalibrasi dari frame**: atap CylinderGeometry 3-segmen terotasi = slab rata (sumbu/rotasi Euler menipu) → prisma ExtrudeGeometry segitiga diputar Y 90° terbaca atap pelana; semua jendela menyala (ambang 0,78 + hash kebetulan) = seragam palsu → 0,62 + variasi warna; tepi bawah bank kabut bergaris → gradien pudar dua ujung.
- Batas: kabut lembar bisa terbaca bidang dari kamera rendah; teras/asap di Semalam 39, tekstur dinding/atap di Semalam 40–41.

## Semalam 39 — Asap cerobong + lampu teras: kehidupan latar yang ikut cue scare

- Lab `practice/semalam-39-asap-teras.html` (dari 38) + `exporter/audit-semalam39.mjs` **51/51** + asap/teras runtime, frame t2,5/t10,3 dilihat, 1 kalibrasi. Tiap rumah kini berteras (lantai, 2 tiang, atap miring) + lampu gantung bohlam+halo sprite (4/6 menyala); 4/6 rumah berasap: 12 sprite/rumah tekstur gumpal blob tak beraturan, umur siklik 7 dtk murni t (`u=((t/7)+fase)%1`): naik 2,1 m, skala 0,30→1,25, tertiup `angin` state(t) kuadratik-u (makin tinggi makin miring), opacity sin(πu) masuk-keluar halus, rotasi sprite pelan beda arah. Deterministik seek ulang terbukti; rentang y partikel terlihat 3,31–4,92.
- **Kehidupan latar terikat cue**: lampu teras pertama ikut kedip tak stabil jendela, lampu teras kedua **padam bersama jendela tepat 9,9–10,05 pra-lesatan** (halo 0,47→0) — lingkungan ikut bereaksi pada hantu, memperkuat scare tanpa teks/dialog. Flicker halus `0,86+0,14·sin(11,3t)·sin(3,7t)` (dua sinus tak seirama = tak terbaca mesin).
- **Kalibrasi dari frame**: asap warna 0xaebdc9 opacity 0,34 skala akhir 1,59 terbaca gumpalan uap putih terang melawan langit gelap (sprite tak kena fog/cahaya) → warna 0x8794a1, opacity maks 0,20, skala 0,30+0,95u. Asap malam harus LEBIH GELAP dari langit di belakangnya atau nyaris sama, bukan lebih terang. Jebakan nama: `haloTex` sudah dipakai bulan — deklarasi ganda mematikan seluruh modul (cek `node --check` pada script terekstrak sebelum audit Chromium yang lambat).
- Batas: asap sprite selalu menghadap kamera (dari samping tetap gumpal), teras nyaris tak terbaca di jarak rumah ±14 m selain halo lampunya, bohlam tanpa cahaya sungguhan ke dinding.

## Semalam 40 — Dinding anyaman bambu (gedek) + atap ijuk rumah desa

- Lab `practice/semalam-40-anyaman-rumah.html` (dari 39) + `exporter/audit-semalam40.mjs` (53 cek, lulus; runtime asap/teras/kabut/kerut tetap lulus), frame t2,5 + crop rumah dilihat, 2 kalibrasi. Rumah slab polos 0x232b33 diganti: anyaman canvas 8×8 bilah over-under berselang (gradien silinder per bilah arah bergantian + serat searah bilah + noda lembap makro) dengan bumpMap selaras pola yang sama, per-rumah seed beda; atap ijuk 1.500 serat vertikal + 6 baris bayangan menurun.
- **Kalibrasi keterbacaan jarak**: tekstur saja tak cukup — rumah 11–17 m + fog 9–26 + cahaya malam = anyaman hilang total walau map terang. Obat: `emissiveMap` = map yang sama, emissive hangat 0x9a8462 intensitas 0,85 (dinding) / 0,75 (ijuk), repeat diperkecil 3×2→2×1,5 agar bilah ±16 cm (di bawah ~12 cm pola melebur jadi noise di jarak shot). Hasil crop: pola gedek terbaca jelas, rumah tak lagi slab hitam, tetap malam.
- Batas: pola agak terbaca papan catur cokelat dari jauh (kontras over-under kuat), emissive seragam tak peduli arah cahaya bulan; UV atap diperbaiki Semalam 41.

## Semalam 41 — UV atap prisma: panel lereng menggantikan ExtrudeGeometry

- Lab `practice/semalam-41-uv-atap.html` (dari 40) + `exporter/audit-semalam41.mjs` **58/58** + runtime, crop frame t2,5 dibandingkan 40. Kelemahan 40: ijuk nyaris tak terbaca di lereng karena `ExtrudeGeometry` UV default = koordinat dunia (WorldUVGenerator) — repeat tekstur tak bermakna merata, serat melar beda arah antara lereng dan tutup segitiga.
- **Resep atap bertekstur**: jangan extrude; susun dari 2 panel lereng `BoxGeometry(W+0,5, 0,07, lereng)` dirotasi `rotation.x=±atan2(tinggi,alas)` (UV kotak 0..1: u sepanjang bubungan, v menuruni lereng = arah serat ijuk), 2 gable `ShapeGeometry` dengan UV dinormalisasi manual `((x+D/2)/D, y/tinggi)` agar anyaman dinding berlanjut, + gulungan bubungan silinder r0,09 sepanjang x menutup celah pertemuan panel. Repeat ijuk (3,1): ubin ±1 m, 6 baris bayangan per lereng 1,45 m = jarak baris ±0,24 m, panjang serat 0,10–0,35 m — skala fisik masuk akal, bukan asal repeat.
- Hasil crop: baris-baris ijuk horizontal terbaca jelas di lereng rumah kiri (sebelumnya bidang hitam rata), siluet atap sama. Pola umum: bentuk prisma bertekstur apa pun (atap, tenda, lumbung) = panel-panel primitif ber-UV kotak + tutup ber-UV ternormalisasi, bukan extrude.
- Batas: gable anyaman skala beda dari dinding bawahnya, serat individual tak terbaca di 11–17 m (yang terbaca barisnya); tepi eave tak rata di Semalam 47.

## Semalam 47 — Tepi eave ijuk tak rata + rumbai menggantung

- Lab `practice/semalam-47-eave-ijuk.html` + `exporter/shot-semalam47.mjs`, frame t2,5 + crop dibandingkan 46. Kelemahan 41 (panel Box tepi eave lurus kaku) diperbaiki: panel jadi `PlaneGeometry(W+0,5, lereng, 72, 10)` DoubleSide, vertex digeser sebelum `rotateX(-π/2)`: perpanjangan tepi bawah `rag(x)=0,02+0,13·(0,62·vnoise 2,6/m + 0,38·vnoise 7,5/m)` dikali `sE³` (sE=1 di eave → ragged hanya dekat tepi, bubungan tetap lurus), tepi samping overhang ikut tak rata via bobot `|x|¹⁰`, permukaan berundak 6 baris lapisan (`z=0,014·(band%2)+0,030·sE²`) agar eave terasa tebal berlapis. Terukur 876 vertex eave: rag 0,023–0,134 m, mean 0,085, σ0,023.
- **Rumbai serat**: 90 kerucut instanced per eave (1.080 total/6 rumah), pangkal di garis eave mengikuti `ragDi(fx)`, panjang 0,06–0,27 m (mean 0,14, distribusi pangkat 1,6 agar mayoritas pendek), miring keluar+acak, warna instance HSL cokelat bervariasi. Jebakan urutan transform geometri: `rotateX(π)` DULU baru `translate(0,-0,5,0)` agar pangkal kerucut di origin dan ujung runcing menggantung ke bawah; terbalik = rumbai menusuk ke dalam atap tak terlihat. Kalibrasi: radius 0,013 terlalu tipis di 11–17 m → 0,021 + emissive/terang warna naik; di bawah ~0,02 m detail eave hilang di jarak shot lebar.
- Batas: rumbai agak terbaca es lilin pucat di crop dekat (terlalu terang merata), panel plane tanpa ketebalan dari bawah; eave teras di Semalam 49.

## Semalam 48 — Tanah selatan pucat latar medium

- Lab `practice/semalam-48-tanah-selatan.html` + `exporter/shot-semalam48.mjs`, 3 frame dilihat, 2 kalibrasi. Diagnosis: tanah latar shot medium/reaksi (menghadap +z) terbaca beton abu pucat karena bulan dari (−6,9,4) menyinari sisi selatan penuh + intensitas bulan naik saat senter redup (31) + makro vertex terang s.d. 1,25 + tekstur repeat kasar; RGB crop tanah nyaris netral (57/58/59) walau tekstur cokelat — cahaya biru bulan+hemisphere mendesaturasi.
- **Obat lokal, bukan gelapkan global**: faktor vertex progresif `selatan=ss(−2,3,z)`, k×(1−0,66·selatan) + tint dihangatkan (g −10%, b −24% relatif) agar cokelat bertahan di bawah cahaya biru; repeat tekstur 6×10→9×15; 300 bilah rumput + 140 serasah instanced khusus z 1,2–7,5. Lum crop tanah medium 58,2→50,8, lebar 47,8→42,7.
- **Jebakan ramp zona**: ramp ss(0,5,4,5,z) nyaris tak mengubah frame karena tanah foreground shot medium berada di z≈0–1 (kamera 1,48 m di belakang pemeran) — zona perbaikan wajib dihitung dari frustum shot, bukan dari pagar latar; ramp harus mulai sebelum kaki pemeran. Rumput kerucut h0,30 tersebar merata = paku/pohon mini; wajib bergerombol (pusat per 4 bilah, sebar ±0,11 m), pendek h≤0,11, miring ±0,45 rad, pipih y×0,8.
- Batas: tanah masih abu-biru pucat di horizon (bank kabut + tanah jauh), serasah nyaris tak terbaca, bilah rumput tetap kerucut.

## Semalam 49 — Eave atap teras: resep eave diskalakan turun

- Lab `practice/semalam-49-eave-teras.html` + `exporter/shot-semalam49.mjs`, frame t2,5/6,5/12,8 + crop dilihat. Atap teras Box tepi lurus diganti panel PlaneGeometry 64×8 ragged pola 47 tapi skala lebih kecil: rag 0,01–0,08 (terukur 0,014–0,071, mean 0,043, σ0,013), undak 4 baris (bukan 6), rumbai 60/rumah panjang 0,04–0,158 (mean 0,088) mengikuti garis eave ragged. Prinsip: elemen sekunder (teras, kanopi, awning) memakai resep yang sama dengan elemen utama tetapi amplitudo rag/rumbai diskalakan ~0,55× agar hierarki visual tetap terbaca — atap utama tetap paling kasar.
- Kalibrasi: rumbai teras lightness HSL 0,16–0,30 terbaca titik-titik terang seperti lampu hias di crop; 0,09–0,19 cukup terbaca rumbai ijuk gelap. Rumbai kecil di bawah eave menangkap cahaya lampu teras/jendela, jadi wajib lebih gelap dari rumbai atap utama.
- Batas: panel plane tanpa ketebalan dari bawah, rumbai tetap kerucut.

## Semalam 50 — Pita horizon selatan: latar dua arah harus sampai horizon

- Lab `practice/semalam-50-horizon-selatan.html` + `exporter/shot-semalam50.mjs`, frame t6,5 (medium) + t9,5 (reaksi) dilihat dan dibandingkan 49. Diagnosis: bukit 3 lapis (36) hanya di utara (−z); tanah bidang 16×30 berakhir z=15 dengan tepi lurus, sehingga latar shot medium/reaksi yang menghadap +z adalah pita pucat datar berbatas garis keras melawan langit — pelajaran latar dua arah (42) belum sampai horizon.
- **Resep**: cerminkan resep bukit ke selatan (z +19/+26/+34, `rotation.y=π`, seed fbm digeser agar punggungan tak identik utara, perspektif udara sama: jauh lebih terang), garis pohon siluet 64 gumpal kanopi pipih instanced (r 0,85–2,0, y tak rata) di z 13,2–15,8 menutup tepi tanah, + 2 bank kabut selatan (z 12,5/16,5, DoubleSide karena dilihat dari −z) menutup sambungan tanah–bukit; bank ikut daftar `kabutBank` sehingga drift state(t) yang sama menggerakkannya. Puncak bukit terukur 2,05/3,05/4,49 m, rentang punggungan 1,32–2,56.
- Prinsip: setiap arah pandang shot list wajib punya tumpukan latar lengkap tanah→garis pohon→kabut→bukit→langit; tepi bidang tanah tidak boleh pernah terlihat sebagai garis lurus. Cek termurah: frame shot yang membelakangi set utama.
- Batas: garis pohon diperbaiki di `detail-semalam-pohon-pagar.md`, tanah foreground di Semalam 52.

## Semalam 52 — Tanah foreground selatan: detail dekat kamera

- Lab `practice/semalam-52-tanah-foreground.html` + `exporter/shot-semalam52.mjs`, frame t6,5 dilihat sebelum/sesudah + 1 kalibrasi. Diagnosis: tanah foreground shot medium rata abu pucat — makro vertex (23/48) frekuensinya terlalu rendah untuk jarak dekat, tekstur canvas tak terbaca, rumput kerucut tunggal terbaca paku, batu putih, genangan biru stiker.
- **Resep**: (1) variasi mikro vertex dua skala khusus selatan `fbm(x*2,3)` amplitudo 0,85 + `fbm(x*6,1)` 0,35 dikali faktor selatan; (2) `bumpMap` = tekstur tanah yang sama, bumpScale 0,6; (3) sebar instanced zona foreground z 0,8–8,5 di luar jalur: 260 daun kering cakram berwarna per-instans, 90 ranting silinder rebah, 120 batu kecil gelap variasi, 537 bilah rumput = rumpun 3 bilah miring keluar 0,35–0,80 rad (bukan kerucut tegak tunggal); (4) batu utama digelapkan 0x57504a→0x38332c, genangan 0x2c3e52→0x18242f roughness 0,12.
- **Kalibrasi**: daun lightness HSL 0,05–0,15 terbaca cakram kuning pucat di bawah bulan; 0,028–0,083 + saturasi ≤0,60 terbaca serasah. Elemen datar menghadap langit menangkap cahaya bulan penuh — lightness-nya wajib jauh di bawah intuisi siang.
- Prinsip: foreground dekat kamera butuh tiga lapis sekaligus — variasi warna frekuensi tinggi, bump, dan benda sebar kecil; satu lapis saja tetap rata. Batas: daun tetap cakram, bilah tetap kerucut pipih, tanah masih abu-biru.
