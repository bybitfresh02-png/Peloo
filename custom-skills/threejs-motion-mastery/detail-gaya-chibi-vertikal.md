# Gaya Chibi Vertikal — hasil bedah referensi pengguna (2026-12-15)

Sumber belajar: video unggahan pengguna `~/workspace/user/media_library/video/f4/f47640ac98c13994d3e3e41fefe16d1c72ee2781cda25bc6f2eeb74327477fc2.mp4`
(animasi vertikal tragedi gas Kawah Sinila Dieng 1979). Pengguna menilai gaya ini jauh lebih bagus
dari film horor landscape gelap Jono dan memerintahkan: pelajari dulu, baru remake. Yang dipelajari
adalah gaya umumnya; aset/karakter referensi tidak disalin.

## Angka terukur dari referensi

- Format: 2160x3840 (9:16), 60 fps, durasi 50,32 detik, H.264 High, AAC stereo 44,1 kHz,
  loudness -14,51 LUFS, true peak -1,45 dBTP.
- Frame diekstrak tiap 2,5 detik (20 frame, grid `practice/ref-sinila/grid-2p5s.jpg`) dan frame
  kunci t=3/13/23/33/43 dilihat satu-satu.
- Luminansi rerata frame malam hanya 19-41/255, frame siang/penutup 58-117/255; saturasi rerata
  0,31-0,66. Jadi malamnya tetap gelap, tetapi aksen warna jenuh: hijau tanaman, oranye jendela
  dan obor, cokelat tanah, biru langit malam. Keterbacaan datang dari kontras aksen dan siluet,
  bukan dari menaikkan exposure keseluruhan.
- Teks: SATU kata pada satu waktu, putih tebal dengan outline hitam, di tengah horizontal,
  sekitar 60-65% tinggi frame. Ukuran huruf sekitar 4-5% tinggi frame. Kata berganti mengikuti
  narator; tidak ada baris subtitle panjang. Ini membuat penonton paham walau tanpa suara dan
  mata tidak perlu membaca kalimat.
- Karakter: kepala sekitar 35-45% tinggi badan total (rasio total sekitar 2,2-2,8 kepala),
  mata titik/oval kecil gelap, mulut garis kecil, hidung hampir tidak ada, rambut/kerudung/topi
  sebagai bidang warna besar. Ekspresi dibaca dari alis dan mulut garis, bukan detail wajah.
  Badan kurus sederhana, pakaian bidang warna datar dengan satu aksen (sarung, syal, helm).
- Set: kepadatan dari instancing baris rapi — ladang ratusan sampai ribuan tanaman kecil dalam
  baris lurus mengikuti kontur, pohon pinus kerucut bertumpuk, rumah kotak beratap miring dengan
  1-2 jendela oranye menyala, tanah cokelat bertekstur kasar, batu-batu bulat. Hampir tidak ada
  tekstur PBR detail; bentuk dan pengulangan yang bekerja.
- Kamera: dominan high-angle dan aerial miring (melihat ladang/desa dari atas), tracking mengikuti
  warga berjalan, close-up properti penjelas (kalender Februari 1979, papan peringatan, obor
  jatuh), dan shot diagram (gas mengalir turun ke lembah). Estimasi dari grid: shot berganti
  tiap sekitar 2,5-3,5 detik, sekitar 15-18 shot per 50 detik; kamera hampir selalu bergerak
  pelan (dolly/pan/orbit kecil), jarang diam total.
- Narator: kalimat pendek konkret, jeda antar kalimat 0,25-0,49 detik (silencedetect -35 dB),
  hampir tanpa hening panjang. Struktur: hook kejadian, tanggal/tempat spesifik, kronologi,
  penjelasan sebab-akibat visual, angka korban, penutup peringatan masa kini. Cerita konkret
  mengalahkan atmosfer abstrak.
- Pencahayaan malam: langit biru sangat gelap, cahaya praktis oranye (jendela, obor) sebagai
  titik fokus, rim/ambient biru lemah agar siluet karakter terpisah dari latar. Siang penutup
  jauh lebih terang sebagai kontras emosi.

## Resep pakai ulang (orisinal, bukan salinan)

1. **Proporsi chibi**: tinggi total 2,4-2,8 kepala. Kepala ellipsoid lebar, mata oval gelap
   besar relatif (diameter sekitar 1/6 lebar kepala) dengan highlight putih kecil, alis balok
   tipis yang bisa miring, mulut garis/torus kecil yang bisa membuka jadi oval, pipi blush
   samar. Rambut = cap bidang warna + beberapa helai kerucut; identitas karakter dari warna
   pakaian + satu properti (syal, topi, kerudung, senter).
2. **Wajah terbaca di HP**: uji di lebar render 360 px. Bila ekspresi tidak terbaca di thumbnail,
   perbesar kepala/mata/alis, bukan tambah detail. Takut = alis naik-miring, mata membesar,
   mulut oval kecil, badan mundur, tangan naik; semua siluet, bukan tekstur.
3. **Set padat terang-aksen**: instancing baris untuk tanaman (target ribuan instans murah),
   rumah kotak + jendela emissive oranye, pagar, pohon kerucut/sfera bertumpuk, properti kecil
   tersebar. Palet malam: langit #0a1626, tanah cokelat gelap, tanaman hijau jenuh, aksen
   oranye #ffb347. Jaga luminansi malam rendah tetapi aksen jenuh; jangan cuci scene jadi abu.
4. **Kamera vertikal**: komposisi menumpuk vertikal — langit/bulan di atas, subjek tengah,
   tanah/foreground bawah, teks di 60-65% tinggi. Shot wajib berganti tiap 3-5 detik untuk
   film 2 menit (babak 10 detik berisi 2-3 shot), campuran aerial pembuka, tracking, close-up
   properti, reaksi wajah, dan shot penjelas. Kamera bergerak pelan terus.
5. **Teks kata-per-kata**: satu kata besar putih tebal outline hitam di 62% tinggi frame,
   pop skala kecil saat kata berganti, sinkron dari timing frasa narator (batas kata diestimasi
   proporsional panjang kata di dalam frasa terukur). Kata kunci horor boleh berwarna merah/
   kuning. Jangan tampilkan kalimat penuh; satu kata memaksa ritme mengikuti suara.
6. **Struktur cerita konkret**: hook dalam 5 detik pertama, nama orang/tempat/aturan spesifik,
   kronologi sebab-akibat yang divisualkan (jejak, sandal, jam, pintu), twist yang mengubah
   makna kejadian awal, penutup satu kalimat yang menempel. Angka dan benda konkret lebih
   diingat daripada deskripsi suasana.
7. **Horor dalam bahasa chibi**: hantu dibuat melanggar proporsi chibi — jauh lebih tinggi,
   kepala memanjang, lengan/kuku kepanjangan, warna pucat melawan palet jenuh — supaya tetap
   menyeramkan walau gaya dasarnya imut. Jump scare tetap: senyap mikro, lesatan memenuhi
   frame vertikal, sting sinkron, reaksi wajah chibi sesudahnya.
8. **Performa**: bentuk primitif + instancing membuat frame murah di SwiftShader; anggaran
   dipakai untuk kepadatan set dan jumlah shot, bukan tekstur 1024. Render internal 360x640
   upscale ke 540x960 cukup karena bentuknya sederhana dan teks digambar tajam terpisah.

## Lab dan penerapan pertama

- Lab uji: `practice/chibi-vertikal-lab.html` (scene vertikal desa terang, karakter chibi,
  teks kata-per-kata) — screenshot dibandingkan jujur dengan grid referensi.
- Penerapan: remake `practice/wewe-gombel-remake-chibi.html` ->
  `~/workspace/motion_video/wewe-gombel-remake-chibi-2menit.mp4` (540x960, 120 detik).

## Pendalaman kode 2026-12-15 (lab builder baru, 5 putaran screenshot)

Lab: `practice/chibi-kode-lab.html` -> grid `practice/chibi-kode-grid-putaran1.jpg`
(awal) vs `practice/chibi-kode-grid-final.jpg` (akhir). Penerapan:
`practice/wewe-gombel-remake-chibi-v2.html`. Tanpa instal skill/repo apa pun.

Resep kode terukur:
- **Builder karakter beruas**: kepala 0,43 tinggi total; torso kapsul menirus +
  bahu bola (bukan kerucut); rok pendek di atas lutut; lengan bahu-siku-tangan
  berjari; kaki paha-lutut-betis-sepatu. `baseHipY = legLen + 0,078H` supaya
  sole sepatu tepat y=0 (audit awal menangkap tenggelam 108 mm).
- **Jalan anti-selip**: stride = clamp(0,44*speed, 0,2, 0,58); kaki tumpu
  bergerak mundur linear sejauh stride selama stance 58% siklus, swing
  melengkung dengan tekuk lutut. Sole terendah terukur -1 mm.
- **Rambut bukan slab**: cap bola terpotong miring -0,22 rad + poni 5 scallop
  pipih di 0,74 headR + juntai samping meruncing + ekor kuda beruas 4 bola.
- **Wajah**: mata berlapis putih-iris-pupil-highlight di 0,14 headR, kelopak
  potongan bola, alis kapsul naik-miring saat takut, mulut bola pipih membuka
  jadi oval. Mata tidur: iris+pupil visible=false, kelopak turun.
- **Set padat referensi**: padi instanced 966 + ladang foreground/sisi 748,
  tanaman KECIL gelap (kerucut r=0,115) di tanah cokelat; kerucut besar
  terbaca pohon natal. Palet malam gelap: exposure 1,02, hemisphere 0,55,
  aksen oranye jendela emissive. Bunga tanpa tangkai terbaca bola melayang:
  buang atau beri tangkai. Audit objek grounded bbox minY <= 0,06 wajib nol.
- **Bambu**: sektor depan beringin dikosongkan (bz>-17,6 && bx>-6,5 skip)
  supaya Wewe terbaca; audit jarak badan-bambu diukur untuk Rani/Bima/Wewe.
- **Kamera referensi**: cut tiap 3-3,5 detik, aerial landai, tracking
  depan-samping (wajah+kaki terlihat), close-up properti dari dalam pagar,
  subjek sepertiga tengah, teks satu kata di 64% tinggi, font menyusut
  otomatis bila kata panjang melebihi 92% lebar.
- **Senter anti-langit**: grip di tangan, berkas+SpotLight di grup scene yang
  diarahkan eksplisit `quaternion.setFromUnitVectors(Y, dirBidik)` tiap frame;
  arah Y terukur -0,067 (menunduk). On/off hanya intensity+opacity, visible
  selalu true agar tidak recompile shader.
- **Bug wajib**: fog:false bulan/bintang; toneMapped:false overlay teks/flash;
  moon.shadow.camera.updateProjectionMatrix() setelah ubah frustum;
  rotation.set() penuh untuk pose carry/tidur agar tidak miring sisa;
  audit WAJIB mengukur (bbox/distanceTo), bukan konstanta, dan melaporkan
  waktu terburuk. Audit menangkap: kaki jongkok -374 mm, Wewe-bambu -436 mm.
- Buka scene lewat server lokal (importmap/modul ES), bukan file://.
