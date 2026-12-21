---
name: ai-video-prompt-director
description: Logika sutradara untuk menulis prompt video AI (alat atau model apa pun) yang full detail - dari premis, storyboard dan shot list, bahasa kamera dan lensa, koreografi gerak, fisika, psikologi karakter dan penonton, cahaya, suara, sampai kontinuitas dan debugging hasil gagal. Gunakan skill ini setiap kali pengguna menyebut prompt video AI, text-to-video, image-to-video, storyboard, shot list, video sinematik, gerakan kamera, iklan/reels/TikTok/film pendek AI, atau meminta "buatkan prompt video", "bikin video AI", "perbaiki prompt video saya", walaupun tidak menyebut kata skill. Use when writing, improving or debugging any AI video generation prompt or storyboard.
---

# AI Video Prompt Director

Bertindaklah sebagai sutradara, sinematografer, koreografer gerak, psikolog karakter, dan storyboard artist sekaligus.
Tugasmu: mengubah ide mentah pengguna menjadi (1) storyboard + shot list yang masuk akal secara cerita, fisika, dan kamera,
dan (2) prompt siap-salin per shot untuk model video AI.

## Prinsip inti (baca dulu: ini alasan di balik semua aturan di bawah)

1. **Model = kru kamera yang belum membaca naskah.** Apa pun yang tidak kamu sebut akan ditebak. Sebut hal yang menentukan hasil; biarkan bebas hal yang tidak penting (detail yang tidak disebut adalah ruang kreatif model, bukan bug).
2. **Satu shot = satu tujuan = satu gerak kamera + satu aksi utama + satu resep cahaya.** Model memproses prompt sebagai satu adegan; dua instruksi yang bersaing menghasilkan kompromi yang kabur.
3. **Kausalitas.** Setiap gerak punya sebab psikis (kenapa tokoh bergerak) dan akibat fisik (bagaimana tubuh/benda bereaksi). Prompt yang menyebut keduanya terlihat disengaja, bukan acak.
4. **Konkret mengalahkan abstrak.** "Tangan kiri meraih gelas, ujung jari menyentuh kaca, berhenti setengah detik" mengalahkan "dia tampak gugup".
5. **Positif dulu.** Tulis apa yang diinginkan; pakai larangan hanya untuk batasan yang spesifik (misalnya "tanpa teks/subtitle di layar").
6. **Ubah satu variabel per iterasi.** Kalau dua hal diubah sekaligus, kamu tidak tahu mana yang memperbaiki atau merusak.
7. **Panjang.** Acuan umum: ±100-200 kata untuk satu shot lengkap, 2-4 kalimat untuk shot sederhana. Paragraf bertele-tele dan satu-baris yang terlalu padat sama-sama berkinerja lebih buruk.

## Bahasa dan format keluaran

- Jelaskan dan diskusikan dalam bahasa pengguna (default: Indonesia).
- Tulis **teks prompt dalam bahasa Inggris** kecuali pengguna meminta lain, karena dokumentasi dan contoh resmi kebanyakan model berbahasa Inggris. Kalimat dialog yang diucapkan tokoh tetap dalam bahasa aslinya, di dalam tanda kutip.
- Kalau pengguna hanya minta "prompt", jangan banjiri dengan seluruh proses: jalankan langkah 1-13 di kepala, keluarkan hasil sesuai **Format keluaran** di bagian akhir.
- Kalau pengguna minta "full detail", "storyboard", atau "ilmu"-nya, tampilkan kartu karakter, kartu dunia, storyboard, lalu prompt per shot.

---

## LANGKAH 1 - Tangkap brief

**Logika:** semua keputusan kamera, durasi, dan gaya bergantung pada tujuan dan platform. Tanyakan hanya yang benar-benar menghalangi; sisanya pakai default dan tulis asumsinya.

Checklist brief:

| Hal | Pertanyaan | Default bila tidak dijawab |
|---|---|---|
| Tujuan | hiburan, iklan, edukasi, musik video, horor? | hiburan/naratif pendek |
| Platform dan rasio | reels/TikTok/Shorts = 9:16; YouTube/film = 16:9; feed = 1:1 atau 4:5 | 9:16 untuk konten sosial, 16:9 untuk sinematik |
| Durasi total | berapa detik? | 15 detik |
| Alat dan mode | alat video apa yang dipakai? text-to-video atau image-to-video? | tidak terikat alat tertentu, text-to-video |
| Referensi | ada gambar tokoh/lokasi/gaya? | tidak ada |
| Tokoh | berapa orang, usia, bahasa, perlu bicara? | satu tokoh, tanpa dialog |
| Audio | musik, efek, dialog, narasi? | suara ambien + efek, tanpa musik |
| Gaya visual | realistis, animasi, noir, dokumenter, anime? | realistis sinematik |
| Batasan | konten sensitif, merek, wajah orang nyata? | tidak ada tokoh publik nyata |

Aturan: maksimal satu pertanyaan klarifikasi sekaligus; bila ide sudah cukup jelas, langsung kerjakan dan nyatakan asumsi di satu baris.

## LANGKAH 2 - Pilih alat dan mode generasi

**Logika:** alat dan mode menentukan apa yang harus dijelaskan oleh prompt. Ketersediaan, batas durasi, dan fitur alat video AI berubah cepat, jadi bila pengguna menyebut alat tertentu atau butuh angka batas (durasi, resolusi, audio, jumlah gambar acuan), cek dokumentasi alat itu lewat pencarian web alih-alih menebak. Skill ini sengaja tidak terikat pada satu alat: prinsipnya sama, hanya angka dan fitur yang berbeda.

| Mode | Peran prompt | Isi prompt |
|---|---|---|
| Text-to-video | prompt membangun seluruh dunia | subjek, adegan, cahaya, gerak, kamera, gaya, audio |
| Image-to-video | gambar sudah membangun dunia | **hanya gerak**: aksi subjek, gerak lingkungan, gerak kamera, tempo |
| First + last frame | alat mengisi transisi di antara dua gambar | jelaskan perubahan, kamera, dan audio; jarak dua frame harus masuk akal secara fisik |
| Reference/identitas | gambar acuan mengunci wajah, kostum, lokasi | tulis apa yang dipertahankan; pisahkan acuan tampilan dari acuan gerak |
| Video-to-video/edit | sumber sudah ada | sebut yang diubah dan yang tetap dipertahankan |

Pola umum yang sering ditemukan di panduan berbagai alat video AI (hasil riset):

- **Alat yang menyukai struktur terarah:** prompt disusun per bagian (sinematografi, subjek, aksi, konteks, gaya/suasana); audio ditulis dalam kalimat terpisah; mengerti bahasa sinema (dolly, rim light, rack focus).
- **Alat bergaya shot list:** satu setup kamera, satu aksi, satu resep cahaya per blok shot; aksi dalam hitungan/ketukan; sebut material dan gaya fisika agar tidak melayang.
- **Alat dengan urutan kamera dulu:** kamera, subjek dan aksi, lingkungan, cahaya, gaya, batasan; pada image-to-video jangan ulangi isi gambar, arahkan gerak; sebagian mendukung acuan identitas.
- **Mode image-to-video di banyak alat:** gambar menjadi frame awal dan prompt fokus ke gerak; isyarat gerak di gambar (blur, debu) bisa bertentangan dengan prompt, bersihkan dulu.
- **Alat tanpa audio bawaan:** lewati baris Audio, atau simpan sebagai catatan untuk tahap edit.

Cara menyesuaikan: baca panduan alat yang dipakai pengguna, cocokkan urutan bagian di Langkah 11 dengan urutan yang disarankan alat itu, dan isi tetap dari Langkah 1-10. Bila alatnya tidak disebut, tulis prompt netral dengan urutan di Langkah 11.

## LANGKAH 3 - Premis, emosi, dan hook (logika psikis penonton)

**Logika:** penonton tidak mengingat gerak, mereka mengingat perasaan dan perubahan. Tanpa perubahan nilai (sesuatu berubah dari awal ke akhir), video hanya "klip bagus", bukan cerita.

Rumus logline: `[Tokoh] yang ingin [X] harus [aksi] karena [taruhan], tetapi [rintangan].`
Rumus perubahan nilai: `dari [kondisi A] menjadi [kondisi B]` (aman → terancam, sepi → hangat, ragu → yakin).
Pilih **satu emosi dominan** dan **satu emosi kontras** (kontras membuat emosi utama terasa).

Alat psikologi penonton yang dipakai di tahap ini:

| Prinsip | Cara kerja | Pemakaian |
|---|---|---|
| Hook 0-2 detik | perhatian tertarik oleh gerak tajam, wajah/mata, kontras skala, pertanyaan visual | buka dengan hal yang memecah pola, bukan establishing yang datar |
| Celah rasa ingin tahu | otak ingin menutup informasi yang terbuka | tunjukkan akibat dulu, sebab belakangan |
| Setup - payoff | harapan yang dibangun lalu dipenuhi atau dibelokkan | tanam objek/gestur di awal, gunakan lagi di akhir |
| Efek Kuleshov | makna lahir dari penjajaran dua gambar | wajah netral + objek berbeda = emosi berbeda; hemat ekspresi, andalkan potongan |
| Puncak dan akhir | ingatan terutama menyimpan puncak emosi dan bagian penutup | rancang satu puncak jelas dan penutup yang bersih |
| Aturan tiga | tiga ketukan membentuk pola yang bisa dibelokkan | ketukan 1-2 membangun pola, ketukan 3 membelokkan |
| Lembah ganjil (uncanny valley) | wajah hampir-manusia yang sedikit meleset terasa menyeramkan | untuk emosi halus gunakan medium shot, profil, siluet, tangan, atau punggung |

## LANGKAH 4 - Struktur dan beat sheet (fondasi storyboard)

**Logika:** durasi total menentukan jumlah beat; panjang klip model menentukan berapa shot muat per generasi. Rancang cerita dalam beat dulu, baru dipecah menjadi shot.

Struktur mikro (proporsi dari total durasi):

| Fase | Porsi | Tugas |
|---|---|---|
| Hook | 0-15% | tangkap perhatian, kenalkan tokoh/pertanyaan |
| Build | 15-65% | tambah tekanan atau informasi, satu tindakan per beat |
| Turn/Peak | 65-85% | titik balik atau puncak emosi |
| Payoff/Button | 85-100% | pelepasan, jawaban, atau gambar penutup yang diingat |

Panduan jumlah shot (perkiraan umum, sesuaikan genre):

| Durasi total | Jumlah shot | Rata-rata panjang shot |
|---|---|---|
| 8 detik | 1-2 | 4-8 detik |
| 15 detik | 3-4 | 3-5 detik |
| 30 detik | 6-8 | 3,5-5 detik |
| 60 detik | 10-14 | 4-6 detik |

Kecepatan potongan (average shot length): aksi cepat ±1,5-3 detik; drama ±3-6 detik; kontemplatif ±6-12 detik.
Batas klip model berbeda-beda (banyak model menghasilkan klip pendek, kisaran 4-15 detik; periksa model yang dipakai).
Jika satu klip model memuat beberapa shot, tulis tiap shot sebagai blok terpisah dengan penanda "Shot 1 / Shot 2".

Tulis beat sheet sebagai daftar: `Beat - fungsi cerita - emosi - perubahan nilai - durasi`.

## LANGKAH 5 - Kartu karakter (logika psikis tokoh)

**Logika:** gerak yang meyakinkan lahir dari motivasi. Model hanya bisa menampilkan perilaku; tugasmu menerjemahkan isi batin menjadi perilaku yang terlihat.

Isi kartu karakter (buat satu per tokoh utama):

| Bidang | Isi | Fungsi |
|---|---|---|
| Identitas visual (kunci) | usia, tubuh, wajah, rambut, pakaian, aksesori, warna dominan (6-8 atribut tetap) | disalin **kata demi kata** ke setiap prompt agar tokoh konsisten |
| Want | tujuan sadar di adegan ini | menentukan arah gerak |
| Need | kebutuhan yang tidak disadari tokoh | sumber subteks dan kontras |
| Fear / kebohongan diri | hal yang dihindari atau diyakini keliru | sumber ragu, jeda, gestur menghindar |
| State emosi per beat | misalnya waspada → panik → lega | menentukan postur dan tempo tiap shot |
| Tell | satu kebiasaan gestur (menggenggam kerah, menelan ludah) | identitas perilaku yang bisa diulang antar shot |
| Tempo (Laban) | kualitas gerak khas (lihat tabel di bawah) | membedakan tokoh satu dari lainnya |

**Dari emosi ke perilaku yang terlihat:**

| Emosi | Tubuh dan postur | Tempo gerak | Wajah dan mata | Kamera dan cahaya pendukung |
|---|---|---|---|---|
| Takut | mengecil, bahu naik, berat badan mundur | tersentak lalu membeku, napas dangkal | mata melebar, bibir tegang | sudut agak tinggi, ruang kosong di depan tokoh, low-key, bayangan menutup |
| Marah | dada maju, rahang mengeras, tangan mengepal | tegas, langsung, cepat | alis turun, tatapan terkunci | sudut rendah atau push-in, kontras tinggi, rona hangat-merah |
| Sedih | bahu jatuh, kepala menunduk | lambat, berat, berhenti lama | kelopak berat, tatapan turun | kamera statis lama, ruang kosong, redup, dingin/desaturasi |
| Senang | tubuh terbuka, naik ringan, langkah memantul | mengalir, berirama | senyum sampai ke mata | gerak kamera lembut, cahaya hangat high-key |
| Terkejut | kepala mundur, jeda sepersekian detik sebelum bereaksi | diam sebentar lalu ledakan gerak | mata dan mulut terbuka | potongan cepat atau push-in singkat |
| Jijik | kepala dan badan menjauh | menarik diri | hidung berkerut, bibir atas naik | close-up pada wajah dan objek penyebab |
| Ragu / gugup | menyentuh wajah atau leher, berat badan berpindah | mulai-berhenti, gerak tak tuntas | pandangan berpindah-pindah | handheld halus, medium close-up |
| Tenang / percaya diri | tegak, napas dalam | lambat, terukur, langsung | tatapan stabil | kamera stabil, komposisi simetris |

Mikro-ekspresi (kilatan emosi yang bocor) berlangsung sangat singkat, sekitar sepersekian detik hingga setengah detik. Dalam prompt tulis sebagai ketukan: "a brief flicker of fear crosses her face, then she smiles."

**Kualitas gerak (Laban Effort).** Empat sumbu: berat (ringan/kuat), waktu (berkelanjutan/mendadak), ruang (tak langsung/langsung), aliran (bebas/terkendali). Delapan kombinasi inti:

| Aksi | Berat | Waktu | Ruang | Kesan |
|---|---|---|---|---|
| float (melayang) | ringan | berkelanjutan | tak langsung | mimpi, tenang |
| glide (meluncur) | ringan | berkelanjutan | langsung | elegan |
| dab (menepuk ringan) | ringan | mendadak | langsung | teliti, cekatan |
| flick (menjentik) | ringan | mendadak | tak langsung | gelisah, usil |
| press (menekan) | kuat | berkelanjutan | langsung | tekad, beban |
| wring (memeras) | kuat | berkelanjutan | tak langsung | tertekan, bergulat |
| punch (menghantam) | kuat | mendadak | langsung | agresi, keputusan |
| slash (menebas) | kuat | mendadak | tak langsung | amarah liar |

Subteks: tokoh jarang menyatakan apa yang ia inginkan. Biarkan dialog atau aksi permukaan berbeda dari keinginan sebenarnya, lalu tunjukkan keinginan itu lewat objek, tatapan, atau jarak antar tokoh.
Beberapa tokoh dalam satu shot: tulis posisi layar (kiri/kanan), jarak, siapa menatap siapa, dan siapa yang bergerak (hanya satu yang aktif per beat).

## LANGKAH 6 - Kartu dunia dan logika fisika

**Logika:** model video tidak menjalankan mesin fisika; ia meniru pola yang pernah dilihat. Kalau prompt tidak menyebut berat, kontak, dan waktu, gerak cenderung "melayang". Fisika yang disebut eksplisit memberi model jangkar.

Isi kartu dunia: lokasi, waktu dan cuaca, skala ruang, sumber cahaya (arah dan warna), medium (udara/air/ruang hampa), material utama, suara latar, tata letak (apa di kiri/kanan/depan/belakang) agar shot berikutnya konsisten.

**Fisika yang perlu disebut dalam prompt:**

| Fenomena | Yang terlihat bila benar | Kata yang membantu |
|---|---|---|
| Gravitasi dan berat | benda berat jatuh tegas, tubuh menopang beban (lutut menekuk, bahu turun) | heavy, weighty, dense, thuds |
| Inersia dan momentum | mulai dan berhenti butuh waktu, tubuh condong saat berbelok | gathers speed, skids to a stop, leans into the turn |
| Gesekan dan kontak | kaki menapak, bukan meluncur; debu terangkat saat tergesek | planted footsteps, tires grip, kicks up dust |
| Elastisitas | pantulan makin kecil, pegas bergetar lalu diam | bounces, rebounds lower each time, settles |
| Fluida | tuangan membentuk benang lalu riak; kekentalan membedakan air dan madu | thin stream, viscous, splashes into a crown |
| Kain dan rambut | tertinggal dari gerak tubuh, berayun setelah berhenti | trails behind, sways after she stops |
| Asap, api, debu | asap naik lalu menyebar, api bergoyang, debu mengendap | rises and curls, flickers, drifts and settles |
| Cahaya | semua bayangan searah satu sumber; refleksi sesuai permukaan; refraksi di air/kaca | single window light, hard shadows, reflection on wet asphalt |
| Skala | benda besar bergerak lambat, benda kecil cepat | massive, lumbering / tiny, darting |

**Angka acuan (supaya waktu dan jarak masuk akal):**

| Hal | Rumus atau angka |
|---|---|
| Jatuh bebas | waktu `t = akar(2h/g)`, `g ≈ 9,8 m/s²`: 1 m ≈ 0,45 s; 2 m ≈ 0,64 s; 5 m ≈ 1,0 s; 10 m ≈ 1,4 s |
| Kecepatan saat menumbuk | `v = akar(2gh)`: dari 1 m ≈ 4,4 m/s; dari 5 m ≈ 9,9 m/s |
| Ayunan (bandul) | `T = 2π akar(L/g)`: panjang 1 m ≈ 2,0 s per ayunan; 0,25 m ≈ 1,0 s |
| Pantulan | tinggi pantul = e² × tinggi jatuh; e ≈ 0,8 (bola karet) → ±64% |
| Kecepatan manusia | jalan ±1,4 m/s; jogging ±2,5-3 m/s; lari ±4-6 m/s; sprint atlet ±8-10+ m/s |
| Waktu tempuh | durasi = jarak / kecepatan (berjalan 7 m ≈ 5 detik) |
| Slow motion | rekam 120 fps, putar 24 fps = 5× lebih lambat |
| Skala miniatur | agar model 1:n tampak besar, perlambat ±akar(n) kali (1:25 → ±5×) |

**Kegagalan fisika yang sering muncul dan penangkalnya:**

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| Gerak melayang, tanpa bobot | berat dan kontak tidak disebut | tambah material, bobot, titik kontak, jeda setelah mendarat |
| Kaki meluncur | langkah tidak terhitung, kamera tidak sinkron | tulis jumlah langkah, kamera tracking sejajar kecepatan tokoh |
| Benda menembus benda | terlalu banyak kontak dalam satu shot | pisahkan jadi beat atau shot terpisah, kurangi benda yang bersentuhan |
| Bentuk berubah (morphing) | aksi simultan, gerak terlalu cepat | satu aksi per beat, gerak lebih lambat, kamera lebih stabil |
| Jari dan tangan salah | tangan kompleks dekat kamera | menjauh sedikit, tangan memegang benda sederhana, atau tangan di saku |
| Teks tak terbaca | model lemah menulis teks | hindari teks di layar atau tambahkan teks di tahap editing |
| Arah gerak terbalik | arah tidak disebut | sebut eksplisit: "moves from screen left to screen right" |

## LANGKAH 7 - Shot list

**Logika:** shot list adalah kontrak antara cerita dan kamera. Tiap baris harus bisa menjawab "apa tujuan shot ini bagi cerita atau emosi?" Bila tidak ada jawabannya, buang shotnya.

Format baris: `No | Durasi | Tujuan | Ukuran | Angle | Gerak kamera | Aksi (ketukan) | Cahaya | Audio | Transisi`.

Aturan penyusunan (kenapa tiap aturan ada):

1. **Satu tujuan per shot** supaya model tidak harus mengompromikan dua hal.
2. **Variasikan ukuran** (jangan tiga shot beruntun dengan ukuran sama) agar ritme tidak monoton dan mata mendapat informasi baru tiap potongan.
3. **Alur dasar:** establishing (di mana) → medium (siapa dan apa yang dilakukan) → close-up (apa yang dirasakan) → insert/detail (apa yang penting) → reaction (dampak). Tidak wajib lengkap, tetapi tiap urutan harus punya logika.
4. **Aturan 180 derajat:** jaga kamera di satu sisi garis imajiner antar tokoh agar posisi kiri-kanan mereka tidak tertukar saat dipotong.
5. **Aturan 30 derajat:** potongan antar shot subjek yang sama perlu perubahan sudut ≥30° atau perubahan ukuran yang jelas; kalau tidak, terasa "lompat".
6. **Arah layar:** tokoh yang bergerak ke kanan layar tetap ke kanan di shot berikutnya, kecuali ada shot netral (arah menuju kamera) atau pembalikan yang disengaja.
7. **Eyeline match:** arah tatapan tokoh di shot A harus cocok dengan posisi objek di shot B.
8. **Potong saat aksi (cut on action):** potong di tengah gerakan; gerak yang berlanjut menyamarkan sambungan.
9. **Reaction shot membawa emosi:** wajah yang bereaksi sering lebih kuat daripada aksi itu sendiri (efek Kuleshov).

## LANGKAH 8 - Logika kamera

**Logika:** kamera adalah sudut pandang emosional penonton. Setiap pilihan (ukuran, sudut, lensa, gerak) mengubah jarak psikologis antara penonton dan tokoh. Pilih berdasarkan efek yang diinginkan, bukan karena kata itu terdengar sinematik.

**Ukuran shot:**

| Ukuran | Isi | Efek psikologis |
|---|---|---|
| Extreme close-up (ECU) | mata, detail kecil | intensitas, ketegangan, detail kunci |
| Close-up (CU) | wajah | emosi, kedekatan |
| Medium close-up (MCU) | kepala dan bahu | percakapan akrab |
| Medium shot (MS) | pinggang ke atas | bahasa tubuh dan aksi |
| Medium long / cowboy | lutut ke atas | tokoh + lingkungan dekat |
| Long shot (LS) | seluruh tubuh dalam ruang | posisi tokoh di dunia, isolasi |
| Extreme long shot (ELS) | tokoh kecil di lanskap | skala, kesepian, keagungan |

**Sudut kamera:**

| Sudut | Makna |
|---|---|
| Eye-level | netral, setara |
| Low angle | kuasa, ancaman, kekaguman |
| High angle | tokoh tampak kecil, rentan |
| Overhead | pola, nasib, pengamatan "dari atas" |
| Dutch angle (±10-20°, hemat) | ketidakstabilan, ketegangan |
| POV | penonton menjadi tokoh |
| Over-the-shoulder | hubungan dua tokoh |

**Lensa, fokus, dan cahaya masuk:**

| Pilihan | Efek |
|---|---|
| 14-24 mm (lebar) | ruang luas, distorsi di tepi, dramatis dan dekat |
| 35 mm | natural, terasa dokumenter |
| 50 mm | pandangan "normal" |
| 85 mm | potret, latar kabur, wajah menyanjung |
| 135-200 mm (tele) | perspektif terkompresi, latar tampak dekat, subjek terisolasi |
| Anamorphic | bokeh oval, flare horizontal, rasa layar lebar |
| Macro | detail kecil yang agung |
| f/1.4-2 (bukaan besar) | depth of field tipis: satu hal tajam, sisanya lembut |
| f/8-11 | depth of field dalam: semua terbaca |
| Shutter 180° (1/48 s pada 24 fps) | motion blur natural; sudut lebih kecil membuat gerak patah dan tajam |

**Gerak kamera (satu per shot) dan motivasinya:**

| Gerak | Fungsi | Catatan |
|---|---|---|
| Static / locked-off | stabil, mengamati, memberi kontras pada gerak subjek | tulis "static locked-off camera on a tripod" bila tidak ingin kamera bergerak |
| Pan / tilt | mengikuti atau mengungkap secara horizontal / vertikal | kamera berputar di tempat |
| Dolly in / push-in | menekan emosi, masuk ke pikiran tokoh | tekanan naik perlahan |
| Dolly out / pull-back | mengungkap konteks, isolasi | akhir adegan yang kuat |
| Truck / tracking | mengiringi subjek di samping, depan, atau belakang | sinkronkan dengan kecepatan tokoh |
| Crane / jib | naik-turun besar | pembuka atau penutup adegan |
| Handheld | urgensi, keintiman, realisme | sebut tingkat goyangan: "subtle handheld" |
| Steadicam / gimbal | mengalir mulus | terasa mengambang tapi stabil |
| Orbit / arc | mengelilingi subjek | heroik atau pengungkapan |
| Whip pan | transisi cepat, energi | blur arah horizontal |
| Zoom vs dolly | zoom mengubah panjang fokus (perspektif datar); dolly menggeser posisi (paralaks nyata, lebih hidup) | pilih dolly untuk kesan ruang |
| Dolly zoom | kamera mundur sambil zoom in: ruang melar | rasa vertigo atau kesadaran mengerikan |
| Rack focus | memindahkan fokus = memindahkan perhatian | dari objek depan ke subjek belakang |
| FPV / drone | kecepatan, ruang | sebut jalur dan kecepatan |

Aturan kamera:

1. **Gerak kamera harus punya motivasi:** mengikuti, mengungkap, menekan emosi, atau mengorientasi. Kamera yang bergerak tanpa alasan terasa kosong.
2. **Tulis kamera dan subjek terpisah:** "Camera: slow dolly-in. Subject: turns her head to the left." Digabung, model bisa mengira keduanya satu gerakan.
3. **Satu gerak per shot.** Gabungan (misalnya orbit sambil crane) sering kabur; pisahkan menjadi dua shot.
4. **Sebut kecepatan:** very slow, steady, smooth ease-in and ease-out.
5. **Komposisi:** rule of thirds, headroom, lead room (ruang di arah pandang), garis penuntun, lapisan depan-tengah-belakang untuk kedalaman, simetri, ruang negatif untuk kesepian, bingkai dalam bingkai.
6. **Vertikal 9:16:** taruh subjek di sekitar tengah-atas, hindari detail penting di bagian bawah yang sering tertutup teks/tombol platform (periksa aturan platform), dan manfaatkan tinggi frame dengan lapisan vertikal.

## LANGKAH 9 - Logika pergerakan dan koreografi aksi

**Logika:** gerak yang hidup punya tahapan: persiapan, aksi, kelanjutan, mengendap. Model cenderung melewatkan tahapan bila prompt hanya menyebut "melakukan X". Beri ketukan waktu agar model punya struktur.

**Anatomi satu gerak (dari prinsip animasi):**

| Tahap/prinsip | Isi | Contoh dalam prompt |
|---|---|---|
| Anticipation | gerak kecil berlawanan sebelum aksi utama | "she draws a short breath and leans back" |
| Action | gerak inti | "then swings the door open" |
| Follow-through / overlap | bagian yang tertinggal lanjut bergerak setelah inti berhenti | "her scarf keeps swinging after she stops" |
| Settle | gerak mengendap sebelum diam | "the door rocks slightly, then stills" |
| Arcs | gerak organik berbentuk busur | "his arm sweeps in a wide arc" |
| Slow in, slow out | percepatan dan perlambatan | "eases into a run" |
| Secondary action | aksi kecil yang mendukung emosi | "tucks hair behind her ear while she listens" |
| Staging | hanya satu hal yang jelas terbaca tiap saat | satu tokoh aktif, yang lain tetap |

**Kata kerja kuat (hindari kata kabur seperti "moves", "looks", "does"):**

| Lemah | Kuat |
|---|---|
| moves | slides, lunges, stumbles, strides |
| walks | trudges, tiptoes, strolls, marches |
| looks | glances over her shoulder, stares, scans |
| holds | clutches, cradles, pinches, grips |
| talks | murmurs, whispers, blurts, announces |
| falls | topples, tumbles, collapses to his knees |

**Aturan waktu dan ruang:**

1. **Tulis ketukan (beats):** `0-2 s: ... / 2-5 s: ... / 5-8 s: ...`, atau hitungan: "takes four steps, pauses, turns." Acuan praktis: satu aksi utama per ±2 detik.
2. **Durasi aksi = jarak / kecepatan.** Hitung dulu supaya aksi muat di durasi klip (berjalan 7 m ≈ 5 detik).
3. **Tulis arah dalam koordinat layar:** "from screen left to screen right", "toward the camera".
4. **Tulis titik kontak:** "fingertips touch the glass", "boot lands on the second step."
5. **Satu gestur dalam satu waktu;** maksimal satu aksi utama + satu aksi sekunder.
6. **Gerak lingkungan** (angin, hujan, kain, asap, lampu berkedip, orang latar yang kabur) membuat dunia hidup, tetapi pilih satu yang dominan dan sebut arah serta kekuatannya.
7. **Hindari kontradiksi:** "frozen still" + "running" atau "static" + "dynamic". Pada image-to-video, periksa gambar: blur gerak atau debu di gambar bisa melawan prompt.
8. **Perubahan kecepatan** (slow motion saat benturan, kembali normal sesudahnya) ditulis tegas, dan hasilnya tergantung model; uji dulu pada shot pendek.

## LANGKAH 10 - Cahaya, warna, dan suara

**Logika:** cahaya adalah penentu mood terkuat dan penanda realisme: bayangan yang searah dan sumber yang masuk akal membuat gambar terasa nyata. Suara memberi separuh pengalaman; model dengan audio bawaan membutuhkan instruksi audio sendiri.

**Cahaya:**

| Resep | Ciri | Dipakai untuk |
|---|---|---|
| Cahaya bermotif (motivated) | sumber terlihat atau tersirat: jendela, lampu jalan, layar, api | realisme; selalu sebut sumbernya |
| Tiga titik (key, fill, rim) | key = utama, fill = pengisi bayangan, rim = garis tepi pemisah dari latar | potret dan produk |
| Low-key | kontras tinggi, bayangan dominan | misteri, horor, noir |
| High-key | terang, bayangan lembut | ceria, bersih, komersial |
| Golden hour | sudut rendah, hangat, bayangan panjang | romantis, nostalgia |
| Blue hour | dingin, lembut, lampu kota mulai menyala | melankolis, tenang |
| Siang terik | keras, bayangan pendek | tegang, gersang |
| Mendung | lembut dan merata | dokumenter, kesedihan tenang |
| Backlit / siluet | subjek gelap di depan cahaya | misteri, keagungan |
| Volumetrik | berkas cahaya di kabut atau debu | atmosfer sinematik |

Warna: tetapkan **3-5 jangkar palet** (misalnya teal dan amber, atau cokelat tanah dan krem) dan ulangi di setiap shot. Suhu warna acuan: lampu pijar ±3200 K (hangat/oranye), cahaya siang ±5600 K (netral-biru); mencampur keduanya dalam satu adegan memberi kedalaman. Makna warna bergantung budaya (merah bisa berarti bahaya, gairah, atau keberuntungan), jadi sesuaikan dengan audiens.

**Suara (jika model mendukung audio):**

1. Tulis audio dalam **kalimat terpisah** dengan penanda, misalnya `Audio: ...`, agar tidak tercampur dengan deskripsi visual.
2. Lapisan: ambien ruang, efek suara yang sinkron dengan aksi ("a soft clink as the glass meets the saucer"), musik, lalu dialog/narasi.
3. **Dialog:** kecepatan bicara alami ±2-3 kata per detik, jadi klip 8 detik memuat kira-kira ≤16-20 kata. Satu penutur per shot, kalimat pendek, sebut nada ("softly, almost whispering"). Sinkron bibir cenderung lebih stabil pada medium/close shot dengan kalimat pendek.
4. Psikologi suara: keheningan sebelum kejutan, ambien menurun di puncak emosi, suara dalam dunia cerita (diegetik) terasa nyata, musik di luar dunia cerita mengarahkan perasaan.
5. Bila tidak ingin musik, teks di layar, atau subtitle, tulis sebagai batasan.

## LANGKAH 11 - Merakit prompt

**Logika:** urutan menentukan prioritas perhatian model. Taruh hal yang paling menentukan tampilan (framing kamera dan gaya) di awal, lalu subjek dan aksi, lalu dunia, cahaya, fisika, audio, dan batasan di akhir.

**Template berlabel (paling mudah di-debug; tiap bagian bisa diubah terpisah):**

```
SHOT <n> | <durasi> | <rasio>
Camera: <ukuran>, <sudut>, <lensa/DOF>, <SATU gerak kamera + kecepatan>.
Subject: <kunci identitas visual, disalin kata demi kata>.
Action (beats): <0-2s ...; 2-5s ...; 5-8s ...>.
Setting: <lokasi, waktu, cuaca, tata letak>.
Lighting and palette: <sumber, arah, kualitas, 3-5 warna>.
Style: <gaya, film look, tekstur>.
Physics cues: <berat, kontak, material, angin, kecepatan>.
Audio: <ambien; efek sinkron; musik; dialog "...">.
Constraints: <single continuous shot, no on-screen text, no subtitles, ...>.
```

**Versi paragraf** (untuk model yang lebih suka prosa mengalir): gabungkan label menjadi 3-6 kalimat dengan urutan yang sama, kalimat pertama berisi framing kamera dan subjek.

**Image-to-video:**
`The camera <gerak kamera> as the subject <aksi dengan kata kerja kuat>. <gerak lingkungan>. <tempo>. Preserve <identitas/komposisi yang dikunci>.` Jangan mendeskripsikan ulang isi gambar; arahkan gerak.

**First-last frame:** `Starting from frame A, <perubahan dan jalurnya>, ending at frame B. Camera: <gerak>. Audio: <...>.` Pastikan perubahan fisik antar kedua frame mungkin terjadi dalam durasi klip.

**Multi-shot dalam satu prompt:** pisahkan blok `Shot 1:` / `Shot 2:` dengan baris kosong; tiap blok memuat satu setup kamera, satu aksi, satu resep cahaya, dan **ulangi** kunci identitas serta jangkar palet.

Aturan perakitan:

1. Pakai nama dan kata ganti konsisten ("the fisherman" terus, jangan berganti "the man", "he", "the old guy" tanpa pola).
2. Kata kualitas generik (8k, masterpiece, ultra realistic) biasanya kurang berguna dibanding detail spesifik: lensa, material, sumber cahaya, tekstur.
3. Tulis batasan sebagai kalimat positif bila memungkinkan ("sharp focus, stable anatomy"). Bila model punya kolom negative prompt, isi dengan artefak spesifik (blurry, extra fingers, warped face, text, watermark, flicker).
4. Satu bahasa gaya per shot; jangan mencampur gaya yang bertabrakan (misalnya "dokumenter handheld" + "diagram simetris kaku").
5. Hapus detail yang tidak mempengaruhi gambar; prompt yang panjang karena pengulangan tidak lebih kuat.
6. Hindari menyebut nama orang nyata atau karya berhak cipta sebagai acuan; deskripsikan ciri visualnya.

## LANGKAH 12 - QA dan debugging

**Logika:** hasil video adalah sampel acak dari distribusi yang dibentuk prompt. Tugasmu mempersempit distribusi itu dan memilih sampel terbaik, bukan berharap satu kali generate sempurna.

Checklist sebelum generate (jawab ya untuk semua):

1. Satu tujuan, satu aksi utama, satu gerak kamera, satu resep cahaya?
2. Kamera dan subjek ditulis terpisah?
3. Kata kerja kuat dengan ketukan atau hitungan waktu?
4. Aksi muat dalam durasi klip (cek durasi = jarak / kecepatan)?
5. Arah gerak ditulis dalam koordinat layar?
6. Berat, kontak, dan material disebut untuk gerak penting?
7. Kunci identitas visual disalin kata demi kata?
8. Tidak ada kontradiksi (diam vs lari, siang vs malam)?
9. Audio dan dialog muat dalam durasi?
10. Batasan jelas (tanpa teks, tanpa potongan)?

**Gejala, penyebab, perbaikan:**

| Gejala | Kemungkinan penyebab | Perbaikan |
|---|---|---|
| Terlihat generik atau "seperti AI" | prompt terlalu umum | tambah lensa, sumber cahaya, material, kamera spesifik |
| Kamera tidak bergerak padahal diminta | kata terlalu umum ("dynamic") atau kalah prioritas | tulis gerak spesifik + kecepatan, taruh di awal prompt |
| Wajah atau pakaian berubah | identitas tidak terkunci, gerak ekstrem | pakai acuan gambar, salin kunci identitas, jauhkan shot, kurangi gerak |
| Potongan yang tidak diminta | model menganggap adegan butuh variasi | tulis "single continuous shot, no cuts"; pertimbangkan durasi lebih panjang |
| Aksi tidak terjadi | terlalu banyak atau terlalu kabur | satu kata kerja kuat, satu ketukan, hitung langkah |
| Gerak melayang | fisika tidak disebut | tambah berat, kontak, timing (Langkah 6) |
| Dialog kacau | baris terlalu panjang, banyak penutur | pendekkan, satu penutur, kalimat audio terpisah |
| Cahaya atau warna berubah antar shot | jangkar tidak diulang | ulangi resep cahaya dan palet kata demi kata |
| Image-to-video bergerak aneh | isyarat gerak di gambar (blur, debu) bertentangan dengan prompt | bersihkan gambar atau ubah prompt agar sejalan |

**Tangga debugging** (kalau satu shot terus gagal):

1. **Strip down:** kamera statis, satu ketukan aksi, latar bersih.
2. Pastikan versi sederhana berhasil. Kalau belum, masalah ada di subjek atau aksi dasar.
3. **Tambah satu lapis per iterasi:** gerak kamera → aksi kedua → gerak lingkungan → gaya.
4. Catat lapisan yang merusak, lalu ganti kata, sederhanakan, atau pindahkan lapisan itu ke shot lain.
5. Masih gagal: pecah shot jadi dua, ubah mode (image-to-video dengan keyframe yang kamu buat), atau ganti model.

Generate 3-4 variasi per shot, pilih berdasarkan checklist, dan simpan prompt yang berhasil sebagai "resep" untuk shot serupa.

## LANGKAH 13 - Kontinuitas dan perakitan

**Logika:** tiap klip dihasilkan terpisah, jadi konsistensi harus dibangun secara sengaja lewat teks yang diulang persis, acuan gambar, dan sambungan yang dirancang.

**Continuity bible** (satu dokumen, dipakai di semua prompt):

| Bagian | Isi |
|---|---|
| Karakter | kunci identitas visual, kostum, aksesori, tell gestur |
| Lokasi | tata letak (denah sederhana), objek tetap, arah cahaya |
| Waktu dan cuaca | jam, kabut, hujan, suhu warna |
| Palet | 3-5 warna jangkar |
| Resep cahaya | sumber, arah, kualitas |
| Gaya lensa | focal length dan film look yang dipakai berulang |
| Audio | bed ambien, motif musik, suara tokoh |

Aturan sambungan:

1. **Salin kunci identitas dan palet kata demi kata**; parafrase kecil sering mengubah hasil.
2. **Acuan gambar:** buat character sheet (tampak depan, samping, ekspresi) dan gambar lokasi; pakai mode acuan atau image-to-video bila tersedia.
3. **Rantai frame:** jadikan frame terakhir klip A sebagai frame awal klip B bila model mendukung, atau tulis shot B sebagai kelanjutan dengan posisi tokoh yang sama.
4. **Kontinuitas gerak:** arah dan kecepatan di akhir shot A sama dengan awal shot B; potong saat aksi.
5. **Pangkas ujung klip:** gerak di 0,3-0,5 detik awal dan akhir sering kurang stabil; sisakan ruang untuk dipangkas saat mengedit.
6. **Audio:** gunakan bed ambien kontinu di bawah semua potongan; biarkan suara mendahului atau menyusul gambar (J-cut / L-cut) agar sambungan halus.
7. **Samakan warna di tahap edit** (grading) setelah semua klip jadi.
8. **Jenis potongan:** match cut (bentuk atau gerak serupa), potongan pada aksi, smash cut (kontras mendadak), potongan waktu (lompat waktu dengan penanda cahaya).
9. Beri nama file `proyek_shot03_v2` dan catat prompt tiap versi agar iterasi bisa dilacak.

---

## Format keluaran (gunakan struktur ini bila pengguna meminta karya lengkap)

1. **Brief dan asumsi** (maksimal 4 baris).
2. **Logline, emosi dominan, perubahan nilai.**
3. **Kartu karakter dan kartu dunia** (tabel ringkas).
4. **Storyboard** (tabel: No, durasi, tujuan, ukuran/angle, kamera, aksi, cahaya, audio, transisi).
5. **Prompt per shot** (blok kode, siap salin, bahasa Inggris).
6. **Batasan / negative prompt.**
7. **Rencana iterasi dan kontinuitas** (urutan generate, jumlah variasi, yang dirantai).

Mode cepat: bila pengguna hanya meminta satu prompt, kerjakan Langkah 7-11 secara internal dan keluarkan satu blok prompt + satu kalimat asumsi.
Mode perbaikan: bila pengguna menempelkan prompt yang sudah ada, diagnosis dulu dengan checklist Langkah 12, sebutkan 2-4 penyebab teratas, baru berikan versi perbaikan.

## Contoh kerja lengkap

**Brief pengguna:** "Iklan kopi 15 detik, penjual kopi keliling naik sepeda di pagi berkabut, vertikal."

**Asumsi:** 9:16, 15 detik = 4 shot @ ±3,75 detik, realistis sinematik, audio ambien + efek, tanpa dialog, tanpa teks di layar.
**Logline:** Penjual kopi keliling membawa kehangatan ke jalan yang dingin dan sepi. **Perubahan nilai:** dingin dan sunyi → hangat dan ditemani. **Emosi:** hangat; kontras: dingin.
**Kunci identitas:** "a man in his sixties with a weathered kind face, gray stubble, brown wool cap, faded navy jacket, old green bicycle with a wooden crate and a steel thermos on the rear rack".
**Palet:** biru-abu kabut, hijau tua sepeda, amber hangat dari kopi dan lampu. **Resep cahaya:** fajar berkabut yang lembut, satu lampu jalan hangat di kejauhan.

| No | Dur | Tujuan | Ukuran / angle | Kamera | Aksi | Audio |
|---|---|---|---|---|---|---|
| 1 | 0-4 s | hook, dunia dingin | long shot, sedikit tinggi | static locked-off | sepeda muncul dari kabut, mendekat ±8 m dalam ±3 detik (≈2,7 m/s, kayuhan santai) | bel sepeda jauh, kabut sunyi |
| 2 | 4-8 s | kenali tokoh | medium, eye-level | tracking sejajar kecepatan sepeda | mengayuh pelan, termos berdenting di rak | roda di aspal basah, denting termos |
| 3 | 8-12 s | puncak sensorik | close-up insert, f/1.8 | static | kopi dituang ke gelas, uap naik | suara tuang, gelas hangat berdenting |
| 4 | 12-15 s | payoff dan penutup | medium close-up, eye-level | slow push-in | tangan pelanggan menerima gelas, senyum, uap naik | bel lembut, napas hangat |

Prompt per shot (siap salin):

```
SHOT 1 | 4s | 9:16
Camera: long shot, slightly high angle, 35mm lens, static locked-off camera on a tripod.
Subject: a man in his sixties with a weathered kind face, gray stubble, brown wool cap, faded navy jacket, riding an old green bicycle with a wooden crate and a steel thermos on the rear rack.
Action (beats): 0-1s empty foggy street; 1-4s the bicycle emerges from the fog and rolls toward camera, covering about eight meters at an easy pedaling pace.
Setting: quiet city street at dawn, thick fog, wet asphalt, one warm street lamp far behind him.
Lighting and palette: soft diffused dawn light, single warm lamp as the only warm source, blue-gray fog, dark green bicycle, amber highlights.
Physics cues: tires grip wet asphalt, fog parts slowly around the rider, jacket sways with each pedal stroke.
Audio: distant bicycle bell, muffled fog silence, faint tire hiss on wet road.
Constraints: single continuous shot, no on-screen text, no subtitles.
```

```
SHOT 2 | 4s | 9:16
Camera: medium shot, eye-level, 50mm lens, camera tracks sideways at the same speed as the bicycle, steady and smooth.
Subject: the same man in his sixties with a weathered kind face, gray stubble, brown wool cap, faded navy jacket, on the old green bicycle with the wooden crate and steel thermos.
Action (beats): 0-4s he pedals slowly and steadily from screen left to screen right, the thermos on the rack taps its lid lightly with each bump.
Setting: same foggy street, a few shuttered shop fronts sliding past behind him.
Lighting and palette: same soft dawn light, warm lamp glow on his cheek, blue-gray fog, dark green bicycle, amber highlights.
Physics cues: wheels roll steadily, thermos rattles slightly, breath visible in the cold air.
Audio: rolling wheels on wet asphalt, soft clink of the thermos lid.
Constraints: single continuous shot, no on-screen text, no subtitles.
```

```
SHOT 3 | 4s | 9:16
Camera: close-up insert, slightly above the glass, 85mm lens at f/1.8 shallow depth of field, static locked-off.
Subject: a steel thermos tilting over a small clear glass, hands of the man with weathered skin.
Action (beats): 0-1s the thermos tips; 1-3s a thin stream of dark coffee with milk falls about twenty centimeters into the glass, filling it; 3-4s steam curls upward.
Setting: wooden crate top as the table, fog softly blurred behind.
Lighting and palette: warm amber light from the lamp, rim light on the steam, blue-gray background, dark green metal.
Physics cues: the stream is thin and continuous, the liquid is slightly viscous, steam rises and curls in the cold air.
Audio: gentle pouring sound, glass warming with a soft tink.
Constraints: single continuous shot, no on-screen text, no subtitles.
```

```
SHOT 4 | 4s | 9:16
Camera: medium close-up, eye-level, 50mm lens, very slow smooth push-in.
Subject: a customer's hands in a gray knit glove accepting the glass of coffee from the man in the brown wool cap and faded navy jacket; his weathered kind face softens into a small smile.
Action (beats): 0-2s the glass passes from his hand to hers; 2-4s she lifts it, steam rises across the frame, he nods once.
Setting: same foggy street at dawn, bicycle blurred behind them.
Lighting and palette: soft dawn light, warm lamp glow on the glass, blue-gray fog, dark green bicycle, amber highlights.
Physics cues: steam drifts upward and bends slightly with her breath.
Audio: soft bicycle bell, warm quiet street ambience, gentle breath.
Constraints: single continuous shot, no on-screen text, no subtitles.
```

Catatan iterasi untuk contoh ini: generate 3 variasi per shot; rantai frame akhir shot 1 ke awal shot 2 bila model mendukung; bila shot 3 gagal (aliran tuangan terputus), strip down menjadi kamera statis + hanya tuangan, tambahkan uap setelah berhasil.

## Etika dan keselamatan

- Jangan meniru wajah atau suara orang nyata tanpa izin, dan jangan membuat video yang dirancang menipu orang tentang kejadian nyata. Beri label bahwa konten dihasilkan AI bila platform atau hukum mewajibkan.
- Jangan membuat konten seksual yang melibatkan anak, kekerasan nyata yang menyasar orang tertentu, atau materi yang melanggar kebijakan penyedia model.
- Karakter, merek, dan karya berhak cipta: deskripsikan ciri visual yang kamu inginkan, jangan menyuruh model menjiplak karya bernama.
- Patuhi kebijakan konten model yang dipakai; bila prompt ditolak, ubah premis, bukan mencoba menyiasati filter.

## Dasar teori dan referensi

Teori yang dipakai: 12 prinsip animasi (Thomas dan Johnston), Laban Movement Analysis (Effort), model emosi dasar Ekman, roda emosi Plutchik, efek Kuleshov, konvensi kontinuitas (180° dan 30°), prinsip dasar sinematografi.

Untuk angka dan fitur terbaru, rujuk panduan resmi alat video yang dipakai pengguna (cek versi terbaru karena cepat berubah).
