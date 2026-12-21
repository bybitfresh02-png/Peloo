# prompt-ideation-logic.md — ilmu ide prompt dan logikanya (v4.0.0)

Dipakai saat user minta ide konten, sudut iklan, hook, brainstorm kreatif, atau prompt yang harus dimulai dari ide.
Untuk detail susunan prompt, pakai `prompt-craft`.

## INTI LOGIKA
Ide yang kuat punya lima bagian yang terisi: audiens, masalah, sudut, bukti, dan aksi.
Ide yang lemah biasanya kosong di salah satu bagian. Kalau ada yang kosong, lengkapi dulu sebelum menulis prompt final.
Aturannya: generate banyak dulu, nilai kemudian. Jangan menilai saat sedang mengumpulkan ide.

## ALUR: LEBAR, KELOMPOK, SEMPIT, TAJAM
1. Lebar (divergen): hasilkan 15 sampai 30 sudut tanpa menyaring.
2. Kelompok: kumpulkan jadi 3 sampai 5 kluster berdasarkan masalah atau audiens.
3. Sempit (konvergen): nilai dengan rubrik, pilih 1 sampai 3 ide.
4. Tajam: ubah tiap ide terpilih jadi brief yang bisa diproduksi (siapa, masalah, janji, bukti, aksi, format).

## MATRIKS SUDUT
Kombinasikan lima sumbu untuk menghasilkan sudut baru yang tidak generik:
- Audiens: pemula, pengguna lama, pengambil keputusan, orang yang skeptis.
- Masalah: frustrasi harian, biaya, waktu, rasa malu, takut ketinggalan.
- Format: video 15 detik, carousel, tutorial, before-after, wawancara, POV.
- Hook: kontradiksi, angka yang mengejutkan, rahasia kecil, pertanyaan, hasil dulu.
- Bukti: demonstrasi, testimoni asli, perbandingan, data milik sendiri.

Contoh kombinasi: pengambil keputusan × biaya × carousel × kontradiksi × perbandingan
menghasilkan "Kenapa tim kecil tetap bayar mahal untuk hal yang bisa dikerjakan sendiri? Bandingkan tiga opsi ini."

## LOGIKA KENAPA IDE MENAHAN PERHATIAN
Ini alasan di balik setiap hook yang kuat, supaya bisa dipakai dengan sadar:
- Celah rasa penasaran: pertanyaan yang jawabannya belum ada di frame atau kalimat pertama.
- Spesifisitas: angka, nama, tempat, dan waktu lebih dipercaya daripada kata sifat.
- Taruhan: penonton merasa ada yang hilang kalau tidak melanjutkan.
- Kontras: sesuatu yang biasanya dianggap benar dibalik atau dipertanyakan.
- Bukti sebelum klaim: tunjukkan dulu, jelaskan sesudahnya.

Batasnya: celah rasa penasaran tidak boleh dipakai untuk menyesatkan. Kalau hook menjanjikan sesuatu, isi harus memenuhinya. Hook yang janjinya tidak terpenuhi menurunkan kepercayaan dan biasanya membuat penonton pergi.

## RUBRIK SELEKSI
Nilai tiap ide 0 sampai 5 untuk enam baris:
1. Relevansi ke tujuan (bisnis atau konten).
2. Kejelasan janji: satu janji, bukan tiga.
3. Bukti bisa dibuat atau diambil dengan sumber yang ada.
4. Kebaruan terhadap kebiasaan kategori.
5. Bisa diproduksi dengan waktu, alat, dan anggaran yang tersedia.
6. Risiko rendah (5 berarti risiko rendah): tidak melanggar kebijakan platform, tidak ada klaim yang tidak bisa dibuktikan.

Total maksimal 30. Ide dengan total 22 ke atas layak diproduksi. Skor adalah alat seleksi, bukan kebenaran. Kalau ide dengan skor tinggi terasa salah, periksa ulang rubriknya dulu sebelum mengabaikan perasaan itu.

## MEMBACA REFERENSI YANG BERHASIL
Saat user memberi contoh konten yang sudah berhasil:
- Catat apa yang terjadi di tiga detik pertama.
- Catat struktur beat: masalah, bukti, aksi, dan di mana jedanya.
- Catat CTA dan di mana ia muncul.
Ambil POLA-nya (struktur, ritme, urutan), jangan salin KONTENNYA (kalimat, visual, adegan yang spesifik milik orang lain).

## PROMPT IDEASI (TEMPLATE)
"Bertindak sebagai [peran]. Tujuan: hasilkan 20 sudut untuk [produk atau topik] bagi [audiens]. Masalah utama audiens: [masalah]. Format: [format]. Untuk tiap ide tulis: hook satu kalimat, janji satu kalimat, bukti yang bisa dibuat, dan risiko klaim. Jangan ada klaim yang tidak bisa dibuktikan. Kelompokkan jadi 4 kluster, lalu beri skor rubrik 0 sampai 5 per baris."

## RANTAI: IDE, BRIEF, PROMPT, TES
1. Ide terpilih (dari rubrik).
2. Brief: siapa, masalah, janji, bukti, aksi, format, durasi.
3. Prompt produksi, disusun dengan `prompt-craft`.
4. Tes penerimaan: cek hasil terhadap janji dan aksi di brief.
Kalau hasil tidak lolos tes, perbaiki brief atau prompt, bukan menambah kata sifat.

## ANTI-POLA IDE
- Ide yang hanya berbunyi "bikin konten bagus tentang X".
- Hook yang tidak nyambung dengan isi (clickbait). Efeknya jangka pendek dan merusak kepercayaan.
- Mengumpulkan terlalu banyak sudut tanpa dikelompokkan, sehingga tidak ada keputusan.
- Memilih berdasarkan selera tanpa rubrik.
- Menyalin konten milik orang lain. Pola boleh, isi tidak.

## BATAS
Tidak untuk: promosi judi online, penipuan, klaim kesehatan atau keuangan yang menyesatkan, produk yang dilarang platform atau hukum, atau konten yang meniru orang nyata tanpa izin.
Kalau brief masuk area itu: tolak bagian yang bermasalah dengan satu kalimat, lalu tawarkan sudut yang sah untuk produk atau tujuan yang sama.
Untuk eksekusi hook video, lihat skill `video_iklan_gacor`.
