# Verifikasi Pembacaan 100% src three.js

Tanggal: 2026-12-21. Sumber: salinan lokal three 0.187.0
`~/workspace/motion_video/practice/exporter/node_modules/three/src`
(halaman GitHub memotong ekor file raksasa; beda branch dev GitHub
sudah tercatat di `~/workspace/threejs-bedah/baca-github/`).
Tanpa instal, tanpa clone, tanpa menjalankan script repo.

| Kelompok | Cakupan | File | Baris | Catatan |
|---|---|---:|---:|---|
| A | root, core, scenes, cameras, lights, materials (+nodes) | 88 | 24.288 | A-root-core-scenes-cameras-lights-materials.md |
| B | animation, objects, geometries, loaders, textures | 86 | 21.908 | B-animation-objects-geometries-loaders-textures.md |
| C | math, extras, helpers, audio | 72 | 23.017 | C-math-extras-helpers-audio.md |
| D | renderers (semua subfolder) | 291 | 71.804 | D-renderers.md |
| E | nodes (semua subfolder) | 220 | 46.444 | E-nodes.md |
| **Total tercatat** | | **757** | **187.461** | |
| **Total di disk (find/wc)** | | **757** | **187.461** | |
| **Selisih** | | **0** | **0** | |

## Pernyataan jujur metode

Setiap file dibuka dan dibaca sampai ekor oleh agent pembaca
kelompoknya (file besar per bagian), lalu dicatat ringkas per file:
path, baris, fungsi, API penting, jebakan/pelajaran. Kelompok D
memindai tiap file penuh secara programatik (export/class/method/
uniform/flag) ditambah pembacaan manual file kunci alur render.
Ini pembacaan dan pencatatan menyeluruh, bukan hafalan kata per kata,
dan bukan klaim bahwa setiap baris diingat permanen di konteks.
Ilmu yang bisa dipakai ulang disimpan di catatan per kelompok dan
di playbook `threejs-motion-mastery/ilmu-threejs-github.md`.
