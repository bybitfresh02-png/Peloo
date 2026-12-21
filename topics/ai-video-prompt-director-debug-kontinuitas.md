# AI Video Prompt Director — QA, Debugging, dan Continuity Bible

Detail dari `ai-video-prompt-director.md`: tabel gejala-penyebab-perbaikan, tangga debugging, dan isi continuity bible. Buka saat hasil generate gagal, shot terus gagal, atau menyusun dokumen kontinuitas untuk proyek multi-shot.

## Gejala, penyebab, perbaikan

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

## Continuity bible

Satu dokumen yang dipakai di semua prompt:

| Bagian | Isi |
|---|---|
| Karakter | kunci identitas visual, kostum, aksesori, tell gestur |
| Lokasi | tata letak (denah sederhana), objek tetap, arah cahaya |
| Waktu dan cuaca | jam, kabut, hujan, suhu warna |
| Palet | 3-5 warna jangkar |
| Resep cahaya | sumber, arah, kualitas |
| Gaya lensa | focal length dan film look yang dipakai berulang |
| Audio | bed ambien, motif musik, suara tokoh |
