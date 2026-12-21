# AI Video Prompt Director — Gerak, Emosi, dan Fisika

Detail dari `ai-video-prompt-director.md`: tabel lookup untuk menerjemahkan emosi menjadi perilaku terlihat, kualitas gerak Laban, fisika yang disebut eksplisit, angka acuan, kegagalan fisika, anatomi gerak, dan kata kerja kuat. Buka saat menulis aksi tokoh, menghitung waktu/jarak, atau memperbaiki gerak melayang/morphing.

## Emosi menjadi perilaku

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

## Fisika yang perlu disebut dalam prompt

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

## Koreografi aksi

Gerak yang hidup punya tahapan: persiapan, aksi, kelanjutan, mengendap. Model cenderung melewatkan tahapan bila prompt hanya menyebut "melakukan X".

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
