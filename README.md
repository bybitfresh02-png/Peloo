# Skill Jono — Paket Skill Muse

Paket semua skill yang dipakai agen **Jono** (Muse), supaya bisa dipasang lagi
di akun Muse lain tanpa menyusun ulang dari nol.

## Isi

- `custom-skills/` — 66 folder skill (skill bawaan yang terpasang sebagai
  custom skill + skill buatan sendiri: `skill-brain`, `threejs-motion-mastery`,
  `threejs_delivery_qa`, `video_iklan_gacor`, `ai-video-prompt-director`,
  `advertising_video_remake`, `muse-skills-upgrade-v4`).
- `topics/` — 35 topic skill (motion code, motion typography, threejs-pro,
  threejs-advanced, threejs-code, frame-by-frame-animation, dan lain-lain).
- `all-skills-active.md` — peta gabungan semua skill aktif.

Paket ini **tidak** berisi data pribadi, memori pengguna, kredensial, token,
atau file `.env`. Isinya murni instruksi skill dan script pendukungnya.

## Cara pasang di akun Muse lain

1. Unduh repo ini sebagai ZIP (tombol **Code → Download ZIP** di GitHub),
   atau unduh `repo-skill-jono.zip` bila tersedia.
2. Buka obrolan dengan agen Muse di akun tujuan, unggah file ZIP-nya.
3. Minta agen memasangnya, contoh:
   > "Pasang semua skill dari zip ini: salin `custom-skills/` ke
   > `~/workspace/custom-skills/` dan `topics/` ke `~/memory/topics/`,
   > lalu aktifkan Otak Skill (skill-brain) supaya tiap job membaca skill
   > yang relevan secara penuh sebelum bekerja."
4. Agen akan meminta konfirmasi sebelum memasang paket dari luar — itu normal
   dan memang harus begitu. Periksa isi paketnya, lalu konfirmasi.
5. Sesudah terpasang, uji dengan satu tugas kecil (misalnya minta motion
   typography) dan pastikan agen menyebut skill yang dibacanya.

## Catatan

- Nama "Jono" dan "Juant" di beberapa skill adalah nama agen dan pemilik
  aslinya; ganti dengan nama agen/pengguna baru bila diinginkan.
- Skill `skill-brain` berisi protokol wajib-baca-ulang: tiap job, agen
  menampilkan semua skill, membaca penuh yang relevan, dan lulus gate sebelum
  bekerja. Script-nya ada di `custom-skills/skill-brain/scripts/brain.py`.
- Sebagian skill adalah salinan skill bawaan Muse; lisensi aslinya mengikuti
  ketentuan masing-masing.
