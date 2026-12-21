# Modul 7–8 — Cahaya, warna, lingkungan

Detail terverifikasi 2026-12-14: ramp tone mapping, rasio cahaya wajah, palet, properti set, kerusakan dinding, dan atmosfer. Aturan inti ada di `detail-pendalaman-modul-9-16.md`.

## Tone mapping ACES/AgX/Neutral & exposure
Lab `practice/warna-tonemapping.html`, audit `exporter/audit-tonemapping.mjs` LULUS 11/11, grid `tonemapping-grid.png` dilihat. Tangga abu linear 2^-5..2^6 + warna jenuh ×0,5/2/8 + bola kulit/baja, piksel tengah patch diukur readPixels per mapping.
- **Ramp terukur (stop −5..+6)**: ACES 32,60,101,152,197,226,242,250,253,255…; AgX 52,79,111,143,174,202,224,239,248,254…; Neutral 18,43,82,126,181,240,250…; Linear klip 255 sudah di nilai 1,0. Abu tengah fotografi 0,18 ≈ stop −2,5, BUKAN 1,0 — nilai 1,0 di ACES sudah 226 (nyaris putih). Kalibrasi exposure: letakkan permukaan kunci (kulit terlit) di ~0,1–0,35 linear, highlight praktis 4–16 untuk rolloff.
- **Karakter**: AgX mengangkat bayangan (abu−5: 52 vs Neutral 18) + desaturasi pastel menyeluruh (kulit pucat, merah bata) — aman untuk highlight liar tapi horor kehilangan hitam pekat; kompensasi exposure −0,5EV + kontras. Neutral (Khronos PBR) jaga hue paling baik (cyan ×8 [182,243,254] vs ACES [240,252,252] nyaris putih; kulit tetap oranye) dan bayangan dalam — cocok warna lampu praktis jenuh. ACES seimbang sinematik tapi highlight jenuh memutih (merah ×8 saturasi 0,29 vs linear 0,57). Reinhard tak pernah klip (253 di +6) tapi datar/kusam.
- **Exposure = pengali linear sebelum kurva** (toneMappingExposure=2^EV): +1EV menggeser ramp persis satu stop (abu0 ACES 226→242 = nilai abu+1). Atur exposure untuk menempatkan midtone, pilih kurva untuk bentuk highlight/bayangan — jangan tukar fungsinya.
- Jebakan: mengganti toneMapping butuh material.needsUpdate semua material (program di-recompile); patch uji pakai MeshBasicMaterial color.setRGB(...,LinearSRGBColorSpace) nilai >1 agar tangga stop jujur.
- Kelemahan: bola baja gelap tanpa envmap, bohlam menimpa tangga abu, belum uji di figur/set film.

## Practical lights & light shaping wajah
Lab `practice/cahaya-praktis-wajah.html`, audit `exporter/audit-praktis.mjs` LULUS 10/10, grid 6 preset dilihat.
- **Practical = fixture terlihat = sumber nyata**: lampu meja (kap+bohlam emissive 9/5,2/2,2 linear + PointLight decay 2 di posisi bohlam), neon langit-langit hijau-pucat, pintu koridor biru belakang, senter bawah. Emissive fixture dan intensitas lampu di-toggle dari preset yang sama agar tak pernah tak sinkron; warna fixture = warna lampu.
- **Rasio shaping terukur piksel pipi (display)**: Rembrandt key 45° 17 + fill 8,5 → 181:61 ≈ 3:1 (fill 2,2 memberi 13:1 = split, bukan Rembrandt — fill adalah pengatur rasio, bukan key); split key 90° tanpa fill → 168:0; butterfly key frontal-atas → pipi 108:119 simetris, dahi 120 > dagu 48; uplight horor → dagu 242, dahi 0, soket 30 vs pipi ~157 (terbalik total, inilah yang membuat wajah "salah"); rim pintu belakang 42 → tepi kanan 159 vs 4 tanpa rim, siluet terpisah dari latar.
- **Inverse-square decay 2 terverifikasi**: kartu abu 1,0 m vs 1,8 m rasio display 118:50 ≈ 2,4 (linear 3,25, terkompresi sRGB) — pindah lampu praktis 2× lebih jauh = ¼ terang; intensitas point light three r187 satuan candela, jarak wajah 1,5–2 m butuh 15–40.
- **Flicker lift deterministik**: hash(floor(t·24)), 7% frame drop ke 0,25–0,39, sisanya 0,86–1,0; seek ulang identik. Jebakan: t=0 hash=0 → drop penuh, frame pertama gelap — audit/ukur wajib pilih t flicker tinggi, dan render film mulai t>0.
- Kelemahan jujur: alis torus terbaca headband, rambut helm, lampu meja terpotong tepi frame, pintu glow putih polos tanpa detail koridor, bust manekin.

## Palet horor & konsistensi antar-shot
Lab `practice/palet-horor-shot.html`, audit `exporter/audit-palet.mjs` LULUS 9/9, grid 4 frame dilihat.
- **Palet satu sumber kebenaran**: konstanta PALET (bayangan teal 0x0d2b2e, dinding 0x39514f, practical hijau sakit 0x9fe8b0, aksen amber 0xffa845, merah 0xc22e22, kabut 0x0a1e20, ACES exposure 1,1 tetap) dipakai semua shot; shot hanya mengubah kamera. Konsistensi antar-shot = jangan ubah cahaya/grade per shot, ubah framing saja.
- **Konsistensi terukur histogram**: hue bayangan (piksel val 0,07–0,38, sat>0,1) wide 135°/close 124°/low 139° — sebaran 15° saja walau framing sangat beda; saturasi mean 0,65 di ketiga shot; teal (hue 140–215) 35–62% piksel; aksen hangat hanya 3,7% (wide) — aksen bekerja karena kecil; piksel gelap 63% wide.
- **Jebakan albedo**: mematikan palet cahaya (lampu putih) tidak menghilangkan teal — fraksi teal malah naik 35%→75% dan hue bayangan geser 135°→180°, saturasi jatuh 0,66→0,26. Palet hidup di albedo × cahaya; audit "tanpa grade" harus mengukur geseran hue/saturasi, bukan mengira warna hilang. Untuk film: kunci warna material set DAN warna lampu bersamaan.
- Kelemahan jujur: figur manekin rambut helm, dinding polos tanpa tekstur, hijau agak jenuh seperti emerald (kurangi saturasi dinding/hijau untuk film), tube plafon terpotong frame.


## Set dressing: properti prosedural & storytelling ruang
Lab `practice/set-dressing-properti.html`, audit `exporter/audit-setdressing.mjs` LULUS 13/13, 3 frame dilihat (rapi/terbengkalai/detail), 2 putaran kalibrasi.
- **Pola dua keadaan satu set**: tiap properti grup bernama terdaftar dengan transform `rapi` dan `terbengkalai`; mode hanya menukar transform/keadaan (foto miring 7,4°, kursi terbalik menyamping, kursi diputar 149° menghadap dinding, buku tamu jatuh di karpet, koper terseret, lampu kanan mati, tanaman layu cokelat, genangan muncul, jam berhenti). Kamera & palet identik → diff piksel 36% murni dari cerita benda. Ini cara termurah "sebelum/sesudah" untuk film: bangun set sekali, animasikan keadaan.
- **Jam berhenti sebagai penanda waktu cerita**: jarum jam/menit/detik grup pivot di pusat, `setJarum(h,m,s)` rotasi −fraksi·2π; mode rapi detik berjalan dari 03:13:47, terbengkalai membeku persis di situ (audit: rotasi identik t=2,5 vs 9,5). Angka 03:13 terbaca tanpa teks.
- **Properti prosedural murah tapi terbaca**: kursi = dudukan box + sandaran segmen silinder terbuka DoubleSide + 4 kaki miring; foto = pigura + siluet kepala-bahu dua lingkaran sepia (tanpa wajah); tanaman 26 daun kerucut (layu = tekukan +0,55 rad, skala y 0,65, warna hijau→cokelat kering); koper box+sabuk+pegangan torus setengah+roda; payung kerucut tertutup di ember + genangan cakram roughness 0,08. Semua <15 mesh/properti.
- **Lampu gantung berayun** = grup pivot di plafon (kabel+kap+bohlam+PointLight anak grup), rotasi sin(t·0,9)·0,045 hanya di mode terbengkalai — cahaya ikut bergerak gratis. Flicker hash floor(t·24) drop 7% ke 7/20.
- Jebakan: debu Points opacity 0,5/size 0,012 terbaca bintang/garis putih di dinding gelap → 0,28/0,009. Karpet merah jenuh mendominasi foreground → desaturasi 0x3a2220. Ambient teal 1,6 terlalu gelap (mean 18) → 2,6 + spill hijau 11 (mean terbengkalai 19,3 vs rapi 30,1, tetap lebih gelap). Uji ayunan deterministik pilih t di puncak sinus (1,75), bukan t sembarang yang amplitudonya di bawah ambang.
- Kelemahan jujur: dinding lab set dressing polos tanpa tekstur/kerusakan, foto siluet ikonik, kursi sandaran cangkang tipis, belum kedalaman set (satu dinding datar).

## Kerusakan/penuaan dinding prosedural
- **Satu canvas 1024 seed tetap = map + bumpMap sekaligus** (`practice/kerusakan-dinding.html`, audit 6/6): empat lapisan kerusakan — noda air (4 cincin tak beraturan sin3/sin7 + drip gradien), cat mengelupas (blob 34 titik w=0,8–1,14 dihaluskan quadraticCurveTo antar-titik-tengah, bayangan offset +3/+5, plester #877a64 bernoise, bibir cat terang), retak random-walk bercabang (694 segmen, menipis, garis terang sejajar +1,4px = tepi menangkap cahaya), kotoran gradien bawah + jamur berklaster (46 klaster×26 bintik kecil, bukan polka seragam).
- Jebakan: blob w=0,55–1,25 terbaca bintang/daun → rentang sempit + smoothing kurva. Cincin noda >4 terbaca peta topografi → 4 cincin, alpha dalam 0,14 tepi 0,30. Hash piksel canvas tak identik antar-generate (beda rata 0,0002) → uji deterministik pakai beda-rata <0,05, bukan hash sama. Metrik noda coklat di atas teal: pakai r>b+18 (teal dasar r<b), bukan r>g.
- Kelemahan jujur: noda masih agak cincin topografi, kelupas masih blob datar tanpa ketebalan 3D.

## Atmosfer berlapis & kedalaman set lorong
- Kedalaman = 4 lapisan bersama, bukan satu fog: (1) geometri berulang (7 pintu bergantian sisi tiap 3,2 m + lampu tiap 4 m menyusut perspektif), (2) FogExp2 0,055 (faktor sisa 5 m=0,93, 12 m=0,65, 24 m=0,18; tebal 0,105), (3) 7 bidang kabut lantai horizontal gradient radial canvas di y=0,10–0,61 geser sinus f(t), (4) debu Points 3 lapisan (900/320/70, ukuran 0,014/0,026/0,045, jatuh pelan wrap deterministik) + berkas cone additive.
- Berkas cahaya: alpha awal 0,16 tanpa fade = segitiga keras. Perbaikan shader: alpha=pow(uv.y,1,8)*pow(|dot(N,V)|,1,6)*0,10 (fresnel terbalik: tengah hadap kamera kuat, siluet tepi memudar). Kabut lantai: warna terang 190,220,210 opacity 0,30×7 bidang menumpuk = karpet salju; turun ke 138,168,162 opacity 0,16 (tebal 0,30). Debu kasar 0,06/0,55 terbaca salju → 0,045/0,42.
- Jebakan metrik: fog TIDAK menggelapkan ujung — ia mengangkat hitam menuju warna fog (rata ujung 28→45), jadi uji "makin gelap" selalu gagal. Ukur simpangan baku wilayah ujung (detail/kontras): datar 32,3 → atmosfer 19,8 → tebal 16,0, sementara dinding dekat tetap 51→47. Itu bukti aerial perspective yang benar.
- Kelemahan jujur: dinding masih polos (tekstur kerusakan di atas belum dipasang di lorong lab ini), kabut lantai agak karpet abu rata dari atas, debu merata bukan terkonsentrasi di berkas.

## Audit gabungan cahaya dan lingkungan

`exporter/audit-modul7-gabung.mjs` (tone mapping/praktis/palet) dan `audit-modul8-gabung.mjs` (set dressing/kerusakan/atmosfer) menjalankan audit anak berurutan dan mem-parse baris AUDIT terakhir. Jebakan nama: `audit-modul7.mjs` lama adalah modul kamera pendalaman 8 jam, bukan modul cahaya ini — audit gabungan kurikulum 16 modul bernama `audit-modulN-gabung.mjs`.
