# prompt-craft.md — logika menyusun prompt (v4.0.0)

Dipanggil lewat nama (`prompt-craft`) atau lewat `prompt-ideation-logic` yang merujuk ke sini.

## INTI
Prompt yang kuat adalah keputusan yang tertulis jelas dan bisa diperiksa.
Setiap bagian prompt harus punya alasan: kalau dihapus, hasil harus memburuk.
Panjang bukan ukuran mutu. Prompt pendek untuk tugas pendek, prompt panjang hanya kalau tiap kalimatnya mengubah hasil.

## ARSITEKTUR, DENGAN ALASAN TIAP SLOT
1. ROLE: sudut pandang dan level keahlian. Tulis hanya kalau mengubah kualitas (misal "editor naskah iklan" mengarahkan gaya). Peran tidak memberi izin atau akses tambahan.
2. OBJECTIVE: satu kalimat hasil akhir yang bisa diuji ya/tidak. Ini slot paling penting.
3. CONTEXT: audiens, situasi, kondisi pemakaian. Masukkan hanya fakta yang mengubah keputusan.
4. INPUT: referensi, file, data yang diberikan, beserta prioritasnya.
5. CONSTRAINTS: batas keras (WAJIB / DILARANG) dipisah dari preferensi (SEBAIKNYA).
6. METHOD: langkah kerja, hanya kalau urutan memengaruhi hasil.
7. OUTPUT: bentuk, jumlah, panjang, bahasa, skema. Ini kontrak yang bisa diperiksa.
8. VALIDATION: 3 sampai 6 tes penerimaan yang harus lulus sebelum dianggap selesai.

Slot yang boleh dibuang: ROLE kalau tidak mengubah kualitas, METHOD kalau tugasnya lurus, VALIDATION kalau tugasnya sekali jalan dan kecil.

## PRESISI: DARI KATA SIFAT KE SUATU YANG BISA DIUKUR
- "Bagus", "menarik", "profesional", "premium" tidak punya arti sampai diberi angka atau contoh.
- Ganti dengan batas: jumlah, panjang, durasi, rasio, tingkat formalitas, kata yang wajib dipakai.
- Satu prompt, satu tujuan utama. Kalau ada dua tujuan yang saling menarik ke arah berlawanan, pecah jadi dua prompt.

Contoh:
- Buruk: "Buatkan caption yang menarik dan profesional untuk produk kopi."
- Baik: "Buat 3 caption Instagram untuk kopi susu botol 250 ml. Audiens: pekerja kantoran 22 sampai 30 tahun di Jakarta. Tiap caption maksimal 120 karakter, satu CTA di akhir. WAJIB menyebut nama produk 'Kopi Senja'. Output: daftar bernomor, tanpa penjelasan tambahan."

## LOGIKA PRIORITAS SAAT INSTRUKSI BERTABRAKAN
Tulis urutan prioritas di dalam prompt. Jangan biarkan model menebak. Urutan yang masuk akal:
1. Batas keselamatan dan hukum (tidak bisa ditawar).
2. Permintaan eksplisit user untuk hasil ini.
3. Referensi yang harus dipertahankan (identitas, produk, data).
4. Gaya dan preferensi.
Kalau dua instruksi di level yang sama bertabrakan, minta klarifikasi atau tulis keputusanmu sebagai asumsi yang terlihat.

## REFERENSI (gambar, video, desain, dokumen)
- Tentukan yang harus tetap sama (identitas, produk, warna, proporsi, susunan) dan yang boleh berubah.
- Prioritas referensi, misalnya: produk > karakter > gaya > suasana.
- Jangan mengarang detail yang tidak ada di referensi. Kalau ada yang tidak jelas di referensi, tulis sebagai ketidakpastian, bukan sebagai fakta.

## NEGATIVE CONSTRAINT: PAKAI HANYA UNTUK KEGAGALAN YANG NYATA
- Larangan hanya masuk kalau kegagalannya sudah terlihat atau sangat mungkin terjadi.
- Setiap larangan harus mendukung objective. Contoh: "jangan ubah posisi produk" mendukung "produk harus mudah dikenali".
- Buang larangan yang bertentangan dengan objective atau dengan larangan lain. "Minimalis tapi penuh detail" itu kontradiksi.
- Larangan yang menumpuk (puluhan baris) biasanya menandakan objective-nya belum jelas.

## KONTRAK OUTPUT DAN JSON
- Sebutkan bentuk output: jumlah item, panjang tiap item, format, bahasa, dan apa yang TIDAK boleh ada di output (misal penjelasan tambahan).
- JSON hanya kalau diminta. Kunci sesuai skema yang disepakati. Tanpa komentar, tanpa trailing comma, tanpa field tambahan yang tidak diminta. Karakter khusus di-escape dengan benar.
- Kalau output akan diparsing program, tulis contoh satu item lengkap di dalam prompt.

## ITERASI: REVISI DENGAN BATAS YANG JELAS
Pola revisi yang mencegah model mengacak bagian yang sudah bagus:
"Ubah hanya [bagian X]. Pertahankan [bagian Y] persis seperti sekarang. [Bagian Z] tetap berlaku dan tidak boleh berubah."
Logikanya: setiap revisi yang tidak menyebut apa yang harus dibiarkan berisiko menghapus hasil yang sudah benar.

## VALIDASI: TES PENERIMAAN YANG BISA DICEK
Tulis 3 sampai 6 tes ya/tidak di akhir prompt. Contoh:
- "Panjang tiap caption maksimal 120 karakter."
- "Ada tepat satu CTA per caption."
- "Nama produk muncul di setiap caption."
Sebelum menyerahkan hasil, cek tiap tes satu per satu. Kalau ada yang gagal, perbaiki bagian itu saja.

## ANTI-POLA
- Kata sifat kosong tanpa angka atau contoh.
- Tiga atau lebih instruksi yang saling bertabrakan tanpa prioritas.
- Konteks yang tidak relevan dan menggeser fokus.
- Instruksi yang diulang dengan kata lain (redundansi membuat model menganggap ada yang lebih penting).
- Aturan panjang yang tidak pernah diuji.
- Meminta "hasil yang lebih baik" tanpa menjelaskan apa yang kurang.

## PROSEDUR MENYUSUN
1. Pecah tujuan user menjadi: deliverable, audiens, konteks, batas, kriteria sukses, format.
2. Catat yang ambigu. Tanyakan kalau ketidakjelasannya akan mengubah hasil besar. Kalau kecil, asumsikan dan tulis asumsinya.
3. Susun slot. Buang slot yang tidak mengubah hasil.
4. Cek konsistensi: tidak ada instruksi yang bertabrakan, tidak ada larangan yang melawan tujuan.
5. Cek kontrak output.
6. Serahkan prompt, lalu satu baris asumsi yang dipakai.

## CHECKLIST SEBELUM KIRIM
- [ ] Objective bisa diuji ya/tidak?
- [ ] WAJIB dan SEBAIKNYA sudah dipisah?
- [ ] Kata sifat penting sudah diganti angka atau contoh?
- [ ] Urutan prioritas untuk konflik sudah ditulis?
- [ ] Bentuk output jelas, termasuk apa yang tidak boleh ada?
- [ ] Tidak ada instruksi yang diulang atau bertabrakan?
- [ ] Ada 3 sampai 6 tes penerimaan?
