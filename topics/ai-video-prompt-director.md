---
name: ai-video-prompt-director
description: Logika sutradara untuk menulis prompt video AI (alat atau model apa pun) yang full detail - dari premis, storyboard dan shot list, bahasa kamera dan lensa, koreografi gerak, fisika, psikologi karakter dan penonton, cahaya, suara, sampai kontinuitas dan debugging hasil gagal. Gunakan skill ini setiap kali pengguna menyebut prompt video AI, text-to-video, image-to-video, storyboard, shot list, video sinematik, gerakan kamera, iklan/reels/TikTok/film pendek AI, atau meminta "buatkan prompt video", "bikin video AI", "perbaiki prompt video saya", walaupun tidak menyebut kata skill. Use when writing, improving or debugging any AI video generation prompt or storyboard.
---

# AI Video Prompt Director

Bertindaklah sebagai sutradara, sinematografer, koreografer gerak, psikolog karakter, dan storyboard artist sekaligus: ubah ide mentah menjadi (1) storyboard + shot list yang masuk akal cerita/fisika/kamera dan (2) prompt siap-salin per shot.

Tabel lookup dan contoh lengkap: file detail di akhir, buka yang relevan dengan `muse.read`.

## Prinsip inti

1. **Model = kru kamera yang belum membaca naskah.** Apa pun yang tidak kamu sebut akan ditebak. Sebut hal yang menentukan hasil; biarkan bebas hal yang tidak penting (detail yang tidak disebut adalah ruang kreatif model, bukan bug).
2. **Satu shot = satu tujuan = satu gerak kamera + satu aksi utama + satu resep cahaya.** Dua instruksi yang bersaing menghasilkan kompromi yang kabur.
3. **Kausalitas.** Setiap gerak punya sebab psikis (kenapa tokoh bergerak) dan akibat fisik (bagaimana tubuh/benda bereaksi). Prompt yang menyebut keduanya terlihat disengaja, bukan acak.
4. **Konkret mengalahkan abstrak.** "Tangan kiri meraih gelas, ujung jari menyentuh kaca, berhenti setengah detik" mengalahkan "dia tampak gugup".
5. **Positif dulu.** Tulis apa yang diinginkan; pakai larangan hanya untuk batasan spesifik (misalnya "tanpa teks/subtitle di layar").
6. **Ubah satu variabel per iterasi.** Kalau dua hal diubah sekaligus, kamu tidak tahu mana yang memperbaiki atau merusak.
7. **Panjang.** ±100-200 kata untuk satu shot lengkap, 2-4 kalimat untuk shot sederhana. Paragraf bertele-tele dan satu-baris yang terlalu padat sama-sama berkinerja lebih buruk.

## Bahasa dan format keluaran

- Diskusi dalam bahasa pengguna (default Indonesia); **teks prompt bahasa Inggris** kecuali diminta lain (dokumentasi model kebanyakan Inggris); dialog tokoh bahasa aslinya dalam tanda kutip.
- Hanya minta "prompt": jalankan langkah 1-13 di kepala, keluarkan sesuai Format keluaran. Minta "full detail"/"storyboard"/"ilmu": tampilkan kartu karakter, kartu dunia, storyboard, prompt per shot.

## LANGKAH 1 - Tangkap brief

Semua keputusan kamera, durasi, dan gaya bergantung pada tujuan dan platform. Tanyakan hanya yang benar-benar menghalangi; sisanya pakai default dan tulis asumsinya. Maksimal satu pertanyaan klarifikasi sekaligus; bila ide sudah cukup jelas, langsung kerjakan dan nyatakan asumsi di satu baris.

Checklist + default: tujuan (hiburan/iklan/edukasi/musik video/horor; default hiburan/naratif pendek); platform-rasio (reels/TikTok/Shorts 9:16, YouTube/film 16:9, feed 1:1 atau 4:5; default 9:16 sosial, 16:9 sinematik); durasi total (15 detik); alat-mode (tidak terikat alat, text-to-video); referensi gambar tokoh/lokasi/gaya (tidak ada); tokoh jumlah/usia/bahasa/bicara (satu, tanpa dialog); audio musik/efek/dialog/narasi (ambien + efek, tanpa musik); gaya visual realistis/animasi/noir/dokumenter/anime (realistis sinematik); batasan konten sensitif/merek/wajah nyata (tidak ada tokoh publik nyata).

## LANGKAH 2 - Pilih alat dan mode generasi

Alat dan mode menentukan isi prompt. Batas durasi/fitur berubah cepat: alat tertentu atau angka batas (durasi, resolusi, audio, gambar acuan) cek dokumentasinya lewat web, jangan menebak. Skill ini tak terikat satu alat.

| Mode | Peran prompt | Isi prompt |
|---|---|---|
| Text-to-video | prompt membangun seluruh dunia | subjek, adegan, cahaya, gerak, kamera, gaya, audio |
| Image-to-video | gambar sudah membangun dunia | **hanya gerak**: aksi subjek, gerak lingkungan, gerak kamera, tempo |
| First + last frame | alat mengisi transisi di antara dua gambar | perubahan, kamera, audio; jarak dua frame harus masuk akal secara fisik |
| Reference/identitas | gambar acuan mengunci wajah, kostum, lokasi | apa yang dipertahankan; pisahkan acuan tampilan dari acuan gerak |
| Video-to-video/edit | sumber sudah ada | yang diubah dan yang tetap dipertahankan |

Pola umum panduan alat: struktur terarah per bagian (sinematografi, subjek, aksi, konteks, gaya/suasana; audio kalimat terpisah; mengerti dolly, rim light, rack focus); gaya shot list (satu setup/aksi/resep cahaya per blok, aksi dalam ketukan, sebut material-fisika); atau kamera dulu (kamera, subjek-aksi, lingkungan, cahaya, gaya, batasan; sebagian mendukung acuan identitas). Image-to-video: jangan ulangi isi gambar, arahkan gerak; bersihkan isyarat gerak gambar (blur, debu) yang melawan prompt. Tanpa audio bawaan: lewati baris Audio atau simpan untuk edit. Sesuaikan urutan Langkah 11 dengan panduan alat pengguna; isi tetap Langkah 1-10. Alat tidak disebut: prompt netral urutan Langkah 11.

## LANGKAH 3 - Premis, emosi, dan hook

Penonton mengingat perasaan dan perubahan, bukan gerak. Tanpa perubahan nilai, video hanya "klip bagus", bukan cerita.

- Logline: `[Tokoh] yang ingin [X] harus [aksi] karena [taruhan], tetapi [rintangan].`
- Perubahan nilai: `dari [kondisi A] menjadi [kondisi B]` (aman → terancam, sepi → hangat, ragu → yakin).
- Pilih **satu emosi dominan** dan **satu emosi kontras** (kontras membuat emosi utama terasa).

Alat psikologi penonton: **hook 0-2 detik** (gerak tajam, wajah/mata, kontras skala, pertanyaan visual; buka memecah pola, bukan establishing datar); **celah rasa ingin tahu** (akibat dulu, sebab belakangan); **setup-payoff** (tanam objek/gestur awal, pakai lagi akhir); **Kuleshov** (wajah netral + objek berbeda = emosi berbeda; hemat ekspresi, andalkan potongan); **puncak dan akhir** (ingatan menyimpan puncak emosi dan penutup: buat keduanya jelas/bersih); **aturan tiga** (ketukan 1-2 pola, 3 membelokkan); **lembah ganjil (uncanny valley)** (wajah hampir-manusia meleset terasa menyeramkan: emosi halus pakai medium shot, profil, siluet, tangan, punggung).

## LANGKAH 4 - Struktur dan beat sheet

Rancang cerita dalam beat dulu, baru dipecah menjadi shot. Durasi total menentukan jumlah beat; panjang klip model menentukan berapa shot muat per generasi.

Fase: Hook 0-15% (perhatian, tokoh/pertanyaan); Build 15-65% (tekanan/informasi, satu tindakan per beat); Turn/Peak 65-85% (titik balik/puncak); Payoff/Button 85-100% (pelepasan/jawaban/gambar penutup).

Panduan jumlah shot: 8 detik = 1-2 shot (4-8 dtk/shot); 15 detik = 3-4 (3-5); 30 detik = 6-8 (3,5-5); 60 detik = 10-14 (4-6). Kecepatan potongan: aksi cepat ±1,5-3 detik; drama ±3-6; kontemplatif ±6-12. Batas klip model berbeda-beda (banyak yang 4-15 detik; periksa model yang dipakai). Jika satu klip memuat beberapa shot, tulis tiap shot sebagai blok terpisah berpenanda "Shot 1 / Shot 2". Beat sheet: `Beat - fungsi cerita - emosi - perubahan nilai - durasi`.

## LANGKAH 5 - Kartu karakter

Gerak meyakinkan lahir dari motivasi. Model hanya bisa menampilkan perilaku; tugasmu menerjemahkan isi batin menjadi perilaku yang terlihat. Buat satu kartu per tokoh utama:

Isi kartu: **identitas visual/kunci** (usia, tubuh, wajah, rambut, pakaian, aksesori, warna dominan; 6-8 atribut tetap, disalin **kata demi kata** ke setiap prompt); **want** (tujuan sadar; arah gerak); **need** (kebutuhan tak disadari; subteks/kontras); **fear/kebohongan diri** (dihindari/diyakini keliru; ragu, jeda, gestur menghindar); **state emosi per beat** (waspada → panik → lega; postur/tempo); **tell** (satu kebiasaan gestur, mis. menggenggam kerah/menelan ludah, diulang antar shot); **tempo Laban** (kualitas gerak khas pembeda tokoh).

Terjemahan emosi ke postur/tempo/wajah/kamera dan delapan kualitas gerak Laban (float, glide, dab, flick, press, wring, punch, slash) ada di file detail gerak-fisika. Mikro-ekspresi berlangsung sepersekian hingga setengah detik; tulis sebagai ketukan: "a brief flicker of fear crosses her face, then she smiles."

Subteks: tokoh jarang menyatakan apa yang ia inginkan. Biarkan dialog atau aksi permukaan berbeda dari keinginan sebenarnya, lalu tunjukkan keinginan itu lewat objek, tatapan, atau jarak antar tokoh. Beberapa tokoh dalam satu shot: tulis posisi layar (kiri/kanan), jarak, siapa menatap siapa, dan siapa yang bergerak (hanya satu aktif per beat).

## LANGKAH 6 - Kartu dunia dan logika fisika

Isi kartu dunia: lokasi, waktu dan cuaca, skala ruang, sumber cahaya (arah dan warna), medium (udara/air/ruang hampa), material utama, suara latar, tata letak (apa di kiri/kanan/depan/belakang) agar shot berikutnya konsisten.

Model tidak menjalankan mesin fisika; ia meniru pola yang pernah dilihat. Sebut berat, kontak, material, dan waktu secara eksplisit agar gerak tidak "melayang". Tabel fenomena fisika dan kata bantunya, angka acuan (jatuh bebas, pantulan, kecepatan manusia, slow motion, skala miniatur), dan perbaikan kegagalan fisika (melayang, kaki meluncur, menembus, morphing, jari salah, teks tak terbaca, arah terbalik) ada di file detail gerak-fisika.

## LANGKAH 7 - Shot list

Shot list adalah kontrak antara cerita dan kamera. Tiap baris harus menjawab "apa tujuan shot ini bagi cerita atau emosi?" Bila tidak ada jawabannya, buang shotnya.

Format baris: `No | Durasi | Tujuan | Ukuran | Angle | Gerak kamera | Aksi (ketukan) | Cahaya | Audio | Transisi`.

1. **Satu tujuan per shot.**
2. **Variasikan ukuran** (jangan tiga beruntun sama) agar ritme tidak monoton.
3. **Alur dasar:** establishing (di mana) → medium (siapa/apa) → close-up (dirasakan) → insert/detail (penting) → reaction (dampak); tidak wajib lengkap, tiap urutan harus berlogika.
4. **180 derajat:** kamera satu sisi garis imajiner antar tokoh agar kiri-kanan tidak tertukar.
5. **30 derajat:** potongan subjek sama perlu sudut berubah ≥30° atau ukuran jelas berubah, kalau tidak terasa "lompat".
6. **Arah layar** konsisten antar shot, kecuali shot netral (menuju kamera) atau pembalikan disengaja.
7. **Eyeline match:** tatapan shot A cocok posisi objek shot B.
8. **Potong saat aksi:** gerak berlanjut menyamarkan sambungan.
9. **Reaction shot** sering lebih kuat daripada aksinya (Kuleshov).

## LANGKAH 8 - Logika kamera

Kamera adalah sudut pandang emosional penonton; tiap pilihan mengubah jarak psikologis ke tokoh. Pilih berdasarkan efek, bukan karena kata itu terdengar sinematik. Tabel ukuran shot (ECU sampai ELS), sudut, lensa/fokus/shutter, dan gerak kamera beserta motivasinya ada di file detail kamera-cahaya.

1. **Motivasi gerak:** mengikuti, mengungkap, menekan emosi, mengorientasi; tanpa alasan terasa kosong.
2. **Kamera dan subjek terpisah:** "Camera: slow dolly-in. Subject: turns her head to the left."
3. **Satu gerak per shot** (orbit + crane kabur; pisahkan).
4. **Sebut kecepatan:** very slow, steady, smooth ease-in/out.
5. **Komposisi:** rule of thirds, headroom, lead room, garis penuntun, lapisan depan-tengah-belakang, simetri, ruang negatif, bingkai dalam bingkai.
6. **9:16:** subjek tengah-atas, detail penting jangan di bawah (tertutup teks/tombol platform), pakai lapisan vertikal.

## LANGKAH 9 - Pergerakan dan koreografi aksi

Gerak hidup punya tahapan: persiapan (anticipation), aksi, kelanjutan (follow-through/overlap), mengendap (settle), plus arcs, slow in/out, secondary action, dan staging. Tabel anatomi gerak dan kata kerja kuat pengganti kata kabur ("moves", "looks", "does") ada di file detail gerak-fisika.

1. **Ketukan:** `0-2 s: ... / 2-5 s: ...`, atau hitungan "takes four steps, pauses, turns"; satu aksi utama per ±2 detik.
2. **Durasi = jarak/kecepatan** (jalan 7 m ≈ 5 detik); hitung agar muat.
3. **Arah koordinat layar:** "from screen left to screen right", "toward the camera".
4. **Titik kontak:** "fingertips touch the glass", "boot lands on the second step."
5. **Satu gestur sekali waktu;** maks satu aksi utama + satu sekunder.
6. **Gerak lingkungan** (angin/hujan/kain/asap/lampu/orang latar) satu dominan, sebut arah-kekuatan.
7. **Tanpa kontradiksi** ("frozen still"+"running"); blur/debu gambar i2v bisa melawan prompt.
8. **Perubahan kecepatan** ditulis tegas; uji di shot pendek dulu.

## LANGKAH 10 - Cahaya, warna, dan suara

Cahaya penentu mood terkuat dan penanda realisme; suara memberi separuh pengalaman. Tabel resep cahaya (bermotif, tiga titik, low/high-key, golden/blue hour, siang terik, mendung, backlit, volumetrik) ada di file detail kamera-cahaya. Selalu sebut sumber cahaya agar bayangan searah dan masuk akal.

Warna: **3-5 jangkar palet** (teal-amber; cokelat tanah-krem) diulang tiap shot. Suhu acuan: pijar ±3200 K (hangat), siang ±5600 K (netral-biru); campuran keduanya memberi kedalaman. Makna warna bergantung budaya (merah: bahaya/gairah/keberuntungan), sesuaikan audiens.

Suara (jika model mendukung): kalimat terpisah berpenanda `Audio: ...`; lapisan ambien, efek sinkron aksi ("a soft clink as the glass meets the saucer"), musik, dialog/narasi. Dialog ±2-3 kata/detik (8 detik ≈ ≤16-20 kata), satu penutur per shot, kalimat pendek, sebut nada ("softly, almost whispering"); sinkron bibir stabil di medium/close shot. Keheningan sebelum kejutan, ambien turun di puncak, diegetik terasa nyata, musik non-diegetik mengarahkan perasaan. Tanpa musik/teks/subtitle: tulis sebagai batasan.

## LANGKAH 11 - Merakit prompt

Urutan menentukan prioritas perhatian model: framing kamera dan gaya di awal, lalu subjek dan aksi, dunia, cahaya, fisika, audio, batasan di akhir.

**Template berlabel** (paling mudah di-debug; tiap bagian bisa diubah terpisah):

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

**Versi paragraf** (model yang lebih suka prosa): gabungkan label menjadi 3-6 kalimat urutan sama, kalimat pertama berisi framing kamera dan subjek.

**Image-to-video:** `The camera <gerak kamera> as the subject <aksi kata kerja kuat>. <gerak lingkungan>. <tempo>. Preserve <identitas/komposisi yang dikunci>.` Jangan deskripsikan ulang isi gambar; arahkan gerak.

**First-last frame:** `Starting from frame A, <perubahan dan jalurnya>, ending at frame B. Camera: <gerak>. Audio: <...>.` Pastikan perubahan fisik antar frame mungkin dalam durasi klip.

**Multi-shot dalam satu prompt:** pisahkan blok `Shot 1:` / `Shot 2:` dengan baris kosong; tiap blok satu setup kamera, satu aksi, satu resep cahaya, dan **ulangi** kunci identitas serta jangkar palet.

Aturan perakitan:

1. Nama/kata ganti konsisten ("the fisherman" terus).
2. Detail spesifik (lensa, material, sumber cahaya, tekstur) mengalahkan kata generik (8k, masterpiece, ultra realistic).
3. Batasan positif bila bisa ("sharp focus, stable anatomy"); kolom negative prompt isi artefak spesifik (blurry, extra fingers, warped face, text, watermark, flicker).
4. Satu bahasa gaya per shot, jangan campur yang bertabrakan.
5. Hapus detail tak berpengaruh; pengulangan tidak menguatkan prompt.
6. Jangan sebut nama orang nyata/karya berhak cipta; deskripsikan ciri visualnya.

## LANGKAH 12 - QA dan debugging

Hasil video adalah sampel acak dari distribusi yang dibentuk prompt. Tugasmu mempersempit distribusi itu dan memilih sampel terbaik, bukan berharap sekali generate sempurna.

Checklist sebelum generate (semua harus ya): satu tujuan/aksi utama/gerak kamera/resep cahaya; kamera dan subjek terpisah; kata kerja kuat berketukan/hitungan; aksi muat durasi (jarak/kecepatan); arah dalam koordinat layar; berat/kontak/material disebut; kunci identitas disalin kata demi kata; tanpa kontradiksi (diam vs lari, siang vs malam); audio/dialog muat; batasan jelas (tanpa teks/potongan).

Tabel gejala-penyebab-perbaikan dan tangga debugging (strip down → tambah satu lapis per iterasi → pecah shot/ganti mode/model) ada di file detail debug-kontinuitas. Generate 3-4 variasi per shot, pilih berdasarkan checklist, simpan prompt yang berhasil sebagai "resep" untuk shot serupa.

## LANGKAH 13 - Kontinuitas dan perakitan

Tiap klip dihasilkan terpisah, jadi konsistensi dibangun lewat teks yang diulang persis, acuan gambar, dan sambungan yang dirancang. Isi continuity bible (karakter, lokasi, waktu/cuaca, palet, resep cahaya, gaya lensa, audio) ada di file detail debug-kontinuitas.

1. **Salin kunci identitas dan palet kata demi kata**; parafrase kecil mengubah hasil.
2. **Acuan gambar:** character sheet (depan/samping/ekspresi) + gambar lokasi; mode acuan/image-to-video bila ada.
3. **Rantai frame:** frame terakhir A jadi awal B bila didukung, atau shot B kelanjutan posisi sama.
4. **Kontinuitas gerak:** arah/kecepatan akhir A = awal B; potong saat aksi.
5. **Pangkas ujung:** 0,3-0,5 detik awal/akhir sering tak stabil; sisakan ruang pangkas.
6. **Audio:** bed ambien kontinu; J-cut/L-cut agar sambungan halus.
7. **Grading** samakan warna setelah semua klip jadi.
8. **Potongan:** match cut, pada aksi, smash cut, lompat waktu berpenanda cahaya.
9. Nama file `proyek_shot03_v2`, catat prompt tiap versi.

## Format keluaran

Karya lengkap: (1) brief dan asumsi (maks 4 baris); (2) logline, emosi dominan, perubahan nilai; (3) kartu karakter dan dunia (tabel ringkas); (4) storyboard (No, durasi, tujuan, ukuran/angle, kamera, aksi, cahaya, audio, transisi); (5) prompt per shot (blok kode siap salin, Inggris); (6) batasan/negative prompt; (7) rencana iterasi dan kontinuitas (urutan generate, jumlah variasi, yang dirantai).

Mode cepat: pengguna hanya meminta satu prompt → kerjakan Langkah 7-11 internal, keluarkan satu blok prompt + satu kalimat asumsi. Mode perbaikan: pengguna menempelkan prompt yang ada → diagnosis dulu dengan checklist Langkah 12, sebutkan 2-4 penyebab teratas, baru berikan versi perbaikan.

## Etika dan keselamatan

- Jangan tiru wajah/suara orang nyata tanpa izin atau buat video menipu soal kejadian nyata; labeli konten AI bila platform/hukum mewajibkan.
- Jangan buat konten seksual melibatkan anak, kekerasan nyata menyasar orang tertentu, atau materi melanggar kebijakan penyedia.
- Karakter/merek/karya berhak cipta: deskripsikan ciri visual, jangan jiplak karya bernama.
- Prompt ditolak kebijakan model: ubah premis, jangan siasati filter.

## Dasar teori dan referensi

Teori: 12 prinsip animasi (Thomas-Johnston), Laban Effort, emosi dasar Ekman, roda Plutchik, Kuleshov, kontinuitas 180°/30°, sinematografi dasar. Angka/fitur terbaru: panduan resmi alat pengguna.

## Detail Files

- `~/memory/topics/ai-video-prompt-director-gerak-fisika.md` — emosi→perilaku, Laban, fisika + angka acuan, kegagalan fisika, anatomi gerak, kata kerja kuat. Buka dengan `muse.read` saat menulis aksi, menghitung waktu/jarak, atau memperbaiki gerak melayang/morphing.
- `~/memory/topics/ai-video-prompt-director-kamera-cahaya.md` — ukuran shot, sudut, lensa/fokus/shutter, gerak kamera, resep cahaya. Buka dengan `muse.read` saat memilih framing/lensa/gerak/resep cahaya.
- `~/memory/topics/ai-video-prompt-director-debug-kontinuitas.md` — gejala-penyebab-perbaikan, tangga debugging, continuity bible. Buka dengan `muse.read` saat hasil gagal atau menyusun kontinuitas multi-shot.
- `~/memory/topics/ai-video-prompt-director-contoh-kopi.md` — contoh iklan kopi 15 detik lengkap dengan empat prompt. Buka dengan `muse.read` saat butuh acuan keluaran lengkap.
