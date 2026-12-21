# Desain Layout Teks — Logika Susunan Rapih

Skill khusus logika desain supaya susunan teks rapih, tidak berantakan, di semua media: video, motion text, poster, thumbnail, UI, dokumen, caption visual, dan label.
Dibuat 2026-12-19 atas perintah Juant: pelajari ilmu desain dari internet/buku/PDF, serap, simpan ke skill aktif, terapkan permanen di obrolan.
Syarat mutlak berlaku: file ini dibaca ulang penuh setiap mau dipakai, sebelum eksekusi, tanpa kecuali.
Setiap baris adalah aturan keputusan: kalau baris tidak mengubah keputusan desain, baris itu tidak layak ada.

## 1. Prinsip Inti — Kenapa Teks Terasa Berantakan

1. Teks berantakan hampir selalu bukan soal font jelek, tapi soal tidak ada sistem: ukuran acak, jarak acak, alignment acak.
2. Rapih = mata bisa memprediksi: elemen sejajar pada sumbu yang sama, jarak berulang dengan pola yang sama, hierarki terbaca dalam 1 detik.
3. Setiap elemen wajib menjawab tiga pertanyaan sebelum ditaruh: ini level berapa, sejajar dengan apa, jaraknya berapa dari tetangganya.
4. Kalau satu elemen tidak bisa menjawab tiga pertanyaan itu, elemen itu belum boleh masuk layout.
5. Desain adalah pengurangan: hapus elemen sampai tersisa yang perlu, lalu susun sisanya dengan sistem.
6. Satu layout satu fokus utama; dua fokus sama kuat berarti tidak ada fokus.
7. Hierarki adalah urutan baca yang dirancang, bukan harapan: pertama, kedua, ketiga harus ditentukan desainer, bukan ditebak mata.
8. Kontras yang tanggung terlihat seperti kesalahan; kalau dua elemen beda fungsi, bedakan dengan tegas (Williams, CRAP).
9. Repetisi adalah lem: warna, font, jarak, dan bentuk yang berulang membuat elemen terasa satu keluarga.
10. Whitespace bukan ruang kosong sisa, tapi elemen aktif yang memberi napas, grup, dan status premium (Tschichold).
11. Layout murah terasa sesak karena semua elemen berebut; layout mahal terasa lega karena berani kosong.
12. Aturan sepertiga ruang: kira-kira sepertiga komposisi boleh kosong; kalau semua penuh, tidak ada yang menonjol.
13. Mata membaca pola sebelum membaca kata: grup dan sumbu terbaca lebih dulu daripada isi teks.
14. Gestalt proximity: yang dekat dianggap berhubungan, yang jauh dianggap terpisah — jarak adalah tanda baca visual.
15. Gestalt similarity: yang mirip dianggap selevel; jangan buat dua level terlihat mirip.
16. Gestalt common region: kotak/pill di belakang teks menyatukan grup tanpa perlu garis pembatas di mana-mana.
17. Gestalt continuity: mata mengikuti garis dan sumbu; putuskan sumbu hanya dengan sengaja dan satu kali.
18. Figure-ground: teks harus jelas jadi figur, latar harus mundur; kalau latar ikut berteriak, teks kalah.
19. Kedekatan mengalahkan kotak: grup yang benar jaraknya tidak butuh border; border dipakai hanya kalau jarak tidak cukup.
20. Setiap keputusan visual harus bisa dijelaskan dengan logika, bukan "kayaknya bagus"; kalau tidak bisa dijelaskan, itu tebakan.

## 2. Grid — Tulang Punggung Kerapihan

21. Grid adalah bantuan, bukan jaminan (Müller-Brockmann): grid memberi ketertiban objektif, desainer tetap yang memutuskan.
22. Tentukan grid sebelum menaruh elemen pertama: margin, kolom, gutter, dan baseline.
23. Margin adalah pagar: tidak ada teks penting yang menempel tepi frame; beri ruang aman minimal 4–5% lebar frame.
24. Safe area video 16:9: margin praktis 40–64px di 1280px; label pojok di dalam pagar ini, bukan di luar.
25. Kolom menentukan lebar teks; teks tidak boleh menentukan kolomnya sendiri-sendiri tiap blok.
26. Gutter konsisten: jarak antar kolom sama di seluruh layout (16 rapat, 24 nyaman, 32 lega).
27. Modular grid: baris dan kolom membentuk modul; elemen menempati modul utuh, bukan setengah-setengah acak.
28. Baseline grid: semua baris teks duduk di kelipatan leading yang sama; ini yang membuat vertikal terasa berirama.
29. Leading adalah satuan dasar ritme vertikal (Bringhurst): margin dan gap adalah kelipatan atau pecahan sederhana dari leading.
30. Spacing system 8pt: semua jarak kelipatan 8 (4 untuk penyesuaian kecil) — 4, 8, 12, 16, 24, 32, 48, 64.
31. Jarak acak seperti 13, 27, 41 adalah sumber utama rasa berantakan; bulatkan ke sistem.
32. Internal ≤ external: padding di dalam elemen tidak boleh lebih besar dari gap di sekitarnya, atau grup terasa lepas.
33. Tiga jenis ruang dibedakan: inset (padding dalam), stack (gap vertikal), inline (gap horizontal); jangan campur nilainya tanpa sadar.
34. Grid boleh dilanggar satu kali untuk aksen; pelanggaran kedua mengubah aksen jadi kekacauan.
35. Elemen yang melanggar grid harus jelas lebih besar/lebih kuat, supaya terbaca sebagai keputusan, bukan kecelakaan.
36. Di video, grid diam tapi konten bergerak: label dan teks overlay tetap di sumbu grid walau footage berubah.
37. Thumbnail dan poster: grid 3x3 rule of thirds untuk posisi fokus, tapi teks tetap tunduk alignment dan margin.
38. Sebelum render, nyalakan garis bantu mental: tepi kiri semua blok membentuk satu garis lurus atau tidak.

## 3. Alignment — Sumbu yang Menyatukan

39. Setiap elemen wajib sejajar dengan minimal satu elemen lain; elemen yang tidak sejajar apa pun adalah noise (Williams).
40. Alignment menciptakan hubungan: elemen yang berbagi sumbu dianggap berhubungan oleh mata.
41. Pilih satu sumbu utama per grup: kiri, tengah, atau kanan; jangan campur dalam satu grup.
42. Rata kiri adalah default teks panjang karena tepi kiri yang lurus memudahkan mata menemukan awal baris berikutnya.
43. Rata tengah hanya untuk teks pendek dan simetris (judul, label, CTA); teks panjang rata tengah melelahkan.
44. Rata kanan untuk label pojok kanan dan angka; sumbunya tepi kanan, bukan tepi kiri.
45. Justify hanya untuk kolom sempit editorial dengan hyphenation benar; justify tanpa kontrol menciptakan sungai putih (rivers).
46. Rag (tepi tidak rata) harus terkendali: baris pendek-panjang bergantian kasar terlihat berantakan; atur line break manual.
47. Hindari satu kata yatim di baris terakhir (widow) dan satu baris yatim di awal blok (orphan); geser line break.
48. Optical alignment mengalahkan matematis: huruf O, C, dan tanda baca perlu digeser sedikit melewati margin agar terlihat sejajar.
49. Baseline alignment untuk teks beda ukuran dalam satu baris: sejajarkan baseline, bukan kotak hurufnya.
50. Ikon dan teks sejajar di tengah optis, bukan tengah matematis; ikon biasanya perlu naik 1–2px.
51. Underline, garis aksen, dan pill mengikuti sumbu teksnya: mulai dan berhenti di titik yang berhubungan dengan teks.
52. Kalau dua blok teks bertumpuk, tepi kirinya satu garis; kalau tidak bisa, beri jarak besar sekalian supaya jelas beda grup.
53. Center vertikal di dalam pill/kotak dihitung dari tinggi huruf (cap height), bukan dari kotak font yang punya ruang tak terlihat.
54. Di motion text, posisi akhir (settle) wajib persis di grid; gerak boleh liar, mendarat harus rapih.

## 4. Hierarki — Urutan Baca yang Dirancang

55. Hierarki 3–4 level cukup: display, heading, body, caption; lebih dari 5 level membingungkan (Lupton, Bringhurst).
56. Level dibedakan dengan kombinasi ukuran + weight + warna + ruang, bukan ukuran saja.
57. Rasio antar level minimal 1,2:1 supaya bedanya terasa; di bawah itu terlihat seperti salah ketik (Lupton).
58. Modular scale: semua ukuran diturunkan dari satu rasio (1,2 minor third, 1,25 major third, 1,333 perfect fourth).
59. Ukuran acak di luar scale (15, 17, 19, 22) membuat hierarki lumpuh; pilih dari scale saja.
60. Weight jump harus melompati minimal dua langkah (400→700), 400→500 tidak terasa beda level.
61. Satu keluarga font cukup untuk hampir semua layout; hierarki dari weight dan ukuran, bukan ganti-ganti font.
62. Maksimal dua typeface per desain, dan keduanya harus beda peran jelas (display vs body), bukan mirip-mirip.
63. Warna hierarki: teks utama paling kontras, pendukung diturunkan opasitas/keabuan, aksen satu warna saja.
64. Posisi adalah hierarki: atas-kiri dibaca duluan di bahasa LTR; yang paling penting jangan ditaruh paling bawah.
65. Isolasi adalah hierarki: elemen yang dikelilingi ruang kosong terasa lebih penting tanpa perlu diperbesar.
66. Heading menempel ke teks yang diperkenalkannya: ruang di atas heading lebih besar dari ruang di bawahnya (aturan asosiasi).
67. Caption menempel ke gambar yang dijelaskan: dekat, kecil, dan beda gaya dari body.
68. Label/nama adalah secondary: tidak boleh merebut fokus dari subjek utama, apalagi dari tipografi hero di akhir video.
69. Kalau semua bold, tidak ada yang bold; penekanan butuh latar yang tenang.
70. Tes hierarki 1 detik: sekilas lihat, mata harus tahu baca apa dulu; kalau ragu, hierarki gagal.
71. Tes squint: kecilkan/blurkan desain; blok yang masih terbaca urutannya berarti hierarki bekerja.
72. Tes grayscale: hierarki harus tetap terbaca tanpa warna; warna memperkuat, bukan menopang sendirian.

## 5. Tipografi — Ukuran, Jarak, dan Keterbacaan

73. Legibility = huruf bisa dibedakan; readability = teks nyaman dibaca lama; keduanya wajib, bukan pilihan.
74. Measure (panjang baris) body 45–75 karakter, ideal ±66 (Bringhurst); terlalu panjang mata kehilangan awal baris berikut.
75. Line-height body 1,4–1,6x ukuran font; heading 1,1–1,3x; display besar 1,0–1,1x.
76. Leading membesar mengikuti measure: baris makin panjang, leading makin perlu besar.
77. Letter-spacing body 0 sampai +0,02em; jangan letterspace huruf kecil berjalan, bentuk kata rusak.
78. All-caps wajib tracking +0,05 sampai +0,12em; kapital tanpa tracking terasa sesak.
79. Display besar ditighten -0,01 sampai -0,03em; huruf besar dengan spacing default terasa renggang.
80. Kerning adalah urusan pasangan huruf spesifik (AV, To, Yo); tracking adalah urusan seragam satu kata/baris.
81. X-height besar membuat font terasa lebih besar dan lebih legibel di ukuran kecil; pilih font sadar x-height.
82. Body layar minimal 16px untuk baca lama; caption boleh 12px, di bawah itu hanya untuk label sangat pendek.
83. Teks video overlay minimal terbaca di downscale 854x480 dan di layar HP; uji di ukuran terkecil, bukan terbesar.
84. Kontras WCAG: teks normal 4,5:1, teks besar 3:1 terhadap latar langsung di belakangnya, bukan latar rata-rata.
85. Teks di atas gambar bergerak butuh penopang: pill gelap, shadow, atau gradient scrim; jangan andalkan frame kebetulan gelap.
86. Light-on-dark terasa lebih tipis: kompensasi leading +0,05, tracking +0,01em, weight naik satu tingkat.
87. Gradient teks dijaga kontrasnya di ujung paling terang; ujung peach di langit peach wajib ditopang pill gelap.
88. Stroke/outline teks hanya penyelamat darurat; outline tebal membuat huruf gemuk dan kotor.
89. Shadow teks halus dan satu arah; shadow besar menyebar membuat teks terlihat kotor, bukan menonjol.
90. Glow adalah satu-satunya efek post yang dipilih; jangan tumpuk glow + grain + chroma + stroke sekaligus.
91. Hierarki tidak boleh hanya warna: bedakan juga ukuran/weight, untuk buta warna dan layar jelek.
92. Angka tabular untuk angka yang berubah/berderet supaya lebar tidak melompat-lompat.
93. Tanda baca menggantung (hanging punctuation) di tepi blok besar supaya tepi optis tetap lurus.
94. Line break adalah keputusan desain: putus di frasa alami, bukan di tempat kotak kebetulan habis.

## 6. Komposisi — Susunan di Dalam Frame

95. Tentukan titik fokus dulu, baru susun teks mengelilinginya; teks tidak menutupi wajah/subjek utama.
96. Negative space adalah peserta komposisi: ruang kosong mengarahkan mata sama kuatnya dengan elemen.
97. Keseimbangan asimetris: massa visual besar di satu sisi diimbangi ruang/elemen kecil di sisi lain.
98. Berat visual naik karena ukuran, kontras, warna jenuh, dan isolasi; hitung berat, bukan cuma luas.
99. Label pojok kanan atas: margin kanan dan atas konsisten, tidak menempel tepi, tidak melayang terlalu masuk.
100. Dua elemen teks di frame yang sama (label + tipografi bawah) harus beda level jelas dan tidak berebut sumbu.
101. Arah baca Z untuk poster/thumbnail: kiri atas → kanan atas → kiri bawah → kanan bawah; taruh hook di awal Z.
102. F-pattern muncul kalau tidak ada hierarki; tugas desain adalah mengganti F-pattern dengan urutan yang dirancang.
103. Elemen yang sama peran, sama gaya, sama jarak: repetisi membuat sistem terbaca sebagai sistem.
104. Variasi hanya pada satu variabel sekali waktu; ubah ukuran, atau warna, atau posisi — bukan semuanya.
105. Komposisi rapih bisa digambar ulang dari ingatan: kalau susunannya tidak bisa dijelaskan sederhana, susunannya belum rapih.
106. Cek tepi frame: tidak ada elemen yang "hampir menyentuh" tepi; sentuh dengan sengaja atau jauh sekalian.
107. Cek sudut: empat sudut frame adalah titik berat; elemen di sudut harus terasa ditanam, bukan tersangkut.
108. Di video, komposisi teks diuji di frame paling terang dan paling gelap, bukan frame rata-rata.

## 7. Motion Text — Rapih Saat Bergerak

109. Gerak tidak membebaskan dari grid: posisi awal dan akhir di grid, lintasan boleh ekspresif.
110. Satu ide gerak per beat; label yang menari terus-terusan mencuri fokus dari konten.
111. Entrance adalah hierarki yang muncul berurutan: frame/pill dulu, teks menyusul, aksen terakhir.
112. Stagger per huruf 0,02–0,05 detik; di bawah itu acak, di atas itu lambat (skill motion-typography).
113. Idle motion amplitude kecil (1–3px) untuk label secondary; besar hanya untuk hero.
114. Settle wajib diam di posisi final yang rapih; overshoot boleh, berhenti miring tidak boleh.
115. Glitch/aksen pendek 2–6 frame dan hanya di area elemen; flash full-frame melanggar photosensitivity.
116. Sinkron aksen ke audio/footage ±1 frame; aksen yang telat terasa seperti kesalahan, bukan gaya.
117. Hierarki saat tipografi lain muncul: label meredup (alpha/glow turun) supaya satu fokus.
118. QC frame kunci: entrance, settle, idle, aksen, akhir; label terbaca penuh dari settle sampai frame terakhir.
119. Tidak ada frame duplikat membeku di zona teks selama entrance; gerak harus hidup tiap frame.
120. Reduced motion diterjemahkan jadi idle sangat halus, bukan menghapus label.

## 8. Workflow dan QC — Cara Memastikan Rapih

121. Urutan kerja: tentukan fokus → grid/margin → hierarki level → scale ukuran → spacing system → alignment → warna → efek terakhir.
122. Efek adalah langkah terakhir; layout yang butuh efek supaya terlihat bagus berarti susunannya belum beres.
123. Buat versi abu-abu dulu: kalau susunan rapih tanpa warna, warna tinggal memperkuat.
124. Ukur, jangan kira-kira: margin, gap, dan ukuran dicatat angkanya dan dipakai berulang persis.
125. Token desain: nama peran (display/body/caption/label), bukan nama nilai; satu token satu peran.
126. Checklist tepi: semua tepi kiri lurus? semua gap dari sistem 8pt? semua ukuran dari scale?
127. Checklist grup: yang berhubungan dekat, yang tidak berhubungan jauh, tanpa border berlebihan?
128. Checklist hierarki: tes 1 detik, tes squint, tes grayscale, tes downscale HP.
129. Checklist kontras: 4,5:1 teks, 3:1 teks besar, di frame terang dan gelap.
130. Checklist akhir: hapus satu elemen; kalau desain tidak rusak, elemen itu memang tidak perlu ada.
131. Kalau ragu antara dua posisi, pilih yang sejajar dengan elemen lain; alignment hampir selalu menang.
132. Kalau ragu antara dua ukuran, pilih yang lebih beda dari tetangganya; kontras tanggung adalah musuh kerapihan.

## Sumber Ilmu

- Robert Bringhurst, The Elements of Typographic Style — measure 45–75, leading, scale klasik, ritme vertikal.
- Josef Müller-Brockmann, Grid Systems in Graphic Design — grid objektif, modul, gutter, baseline.
- Ellen Lupton, Thinking with Type — hierarki, rasio minimum 1,2, grid modern.
- Robin Williams, The Non-Designer's Design Book — CRAP: Contrast, Repetition, Alignment, Proximity.
- Jan Tschichold — whitespace sebagai elemen aktif.
- Gestalt (Wagemans et al. 2012) — proximity, similarity, common region, continuity, figure-ground.
- Material Design 8pt grid; WCAG kontras 4,5:1 dan 3:1; NN/g reading patterns.
- Skill motion-typography Juant — stagger, settle di grid, satu ide per beat, QC frame.
