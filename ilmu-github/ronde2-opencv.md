# Ronde 2 — Bedah opencv/opencv

Tanggal bedah: 2026-12-21 (WIB)
Repo: https://github.com/opencv/opencv
Metode: hanya `browser.open` / `browser.search` (halaman GitHub, `api.github.com/contents`, Raw, dan indeks docs.opencv.org 5.x yang muncul dari search). **Tidak clone, tidak instal, tidak menjalankan script, tidak WASM.**

## Identitas repo (dari halaman GitHub saat dibedah)

- Bintang: **92.126**; fork 57.185; watcher 2.595; commit 38.965; release 70; tag 133.
- Default branch: **`5.x`** (bukan master/4.x). Commit teratas saat crawl: `09e7a0e826dcb6d42f0330dda56091a6e3a38195`.
- Lisensi repo: **Apache License 2.0** (file `LICENSE` dibaca penuh via Raw, 371 baris).
- README sangat pendek: hanya Resources (homepage, docs 5.x, forum, issue, opencv_contrib), Contributing (semua kerja ke `5.x`; `4.x` tidak lagi menerima patch baru), Additional Resources. README **bukan** katalog fitur — katalognya ada di header per modul + docs.
- Root: `.github, 3rdparty, apps, cmake, doc, docs_sphinx, hal, include, modules, non_cpu_hal/gpu, platforms, samples` + `AGENTS.md, AI_POLICY.md, CMakeLists.txt, CONTRIBUTING.md, COPYRIGHT, LICENSE, README.md, SECURITY.md, supporters.txt`.
- Topik: c-plus-plus, computer-vision, deep-learning, image-processing, opencv.

## Struktur modules (api.github.com/contents/modules, branch 5.x)

`calib, core, dnn, features, flann, geometry, highgui, imgcodecs, imgproc, java, js, objc, objdetect, photo, ptcloud, python, stereo, stitching, ts, video, videoio, world`

Perubahan penting 5.x yang memengaruhi ingatan lama:

- **`calib3d` sudah tidak ada** sebagai nama modul: dipecah jadi `calib` (kalibrasi kamera), `geometry` (PnP, homography, triangulasi), `stereo`. Nama fungsi Python (`cv2.calibrateCamera`, `cv2.solvePnP`, `cv2.findHomography`) tetap.
- `features2d` → `features`; `gapi` dan `ml` tidak ada di daftar modules main 5.x (ml pindah contrib).
- **Haar cascade keluar dari core**: `CascadeClassifier` + HOG pindah ke `opencv_contrib` (`xobjdetect`), dan file XML haarcascades tidak lagi dibundel di wheel. Tutorial lama `cv2.CascadeClassifier(cv2.data.haarcascades + ...)` akan gagal di 5.x main. Pengganti in-core: `FaceDetectorYN` (YuNet, model ONNX terpisah dari opencv_zoo).
- Tracker klasik menyusut di main: yang bertahan tanpa model eksternal tinggal **TrackerMIL**; DaSiamRPN/Nano/Vit butuh file ONNX; **CSRT/KCF ada di contrib `tracking`**, bukan main. GOTURN hilang (importer Caffe dicabut).
- Ukuran header sebagai skala raksasa: `imgproc.hpp` 259.225 byte, `objdetect.hpp` 33.305 byte, `video.hpp` 2.516 byte (umbrella; isinya di subfolder `video/`).

## Per modul relevan

### core — fondasi yang paling bisa dicuri polanya
- `Mat`: header ringan (dims, type code seperti `CV_8UC3`, step/stride per dimensi, pointer) + buffer reference-counted. Copy = O(1) copy header. Satu wadah untuk gambar BGR, matriks 3×3, histogram, blob DNN 4-D. ROI/submatrix adalah view, bukan copy.
- `UMat`: kembaran yang datanya bisa di device (OpenCL). Untuk kita: **hindari** bila determinisme CPU yang dikejar.
- `InputArray/OutputArray`: proxy argumen; fungsi mengalokasikan output hanya bila shape/type berubah (`create()` reuse buffer). Pola prealokasi buffer per frame.
- `parallel_for_` + `setNumThreads`: paralel per stripe baris; race condition tanggung jawab pemanggil.
- `RNG` (termasuk MT19937), `PCA`, `kmeans`, HAL + universal intrinsics (SIMD dispatch per CPU), `Algorithm` base class dengan parameter terdaftar.
- Pelajaran desain: type runtime (depth+channel dipacking ke int) membuat satu fungsi melayani banyak tipe; harga: error baru ketahuan runtime.

### imgproc — dapur piksel
- Warna: `cvtColor` (BGR↔GRAY/HSV/LAB/YCrCb...), `inRange` (mask rentang warna), histogram `calcHist/equalizeHist/CLAHE`, LUT.
- Filter: Gaussian/median/bilateral (edge-preserving), Sobel/Laplacian/Canny, morphology `erode/dilate/morphologyEx` (open/close/gradient/top-hat/black-hat) dengan structuring element rect/cross/ellipse.
- Geometri: `warpAffine/warpPerspective/remap/resize`, `getRotationMatrix2D`.
- Bentuk: `findContours`+hierarchy, `approxPolyDP`, `convexHull`, `moments/HuMoments`, `connectedComponentsWithStats` (label+statistik+centroid), `distanceTransform`, `floodFill`, `watershed`, `grabCut`, `matchTemplate`, `goodFeaturesToTrack` (corner Shi-Tomasi), Hough lines/circles, `adaptiveThreshold`/Otsu, `integral image`.

### video — gerak, tracking, background
- Optical flow sparse: `calcOpticalFlowPyrLK` (Lucas-Kanade piramida, status+err per titik), `buildOpticalFlowPyramid`, `SparsePyrLKOpticalFlow`.
- Optical flow dense: `calcOpticalFlowFarneback`, `DISOpticalFlow` (cepat), `VariationalRefinement`.
- Background subtraction: `BackgroundSubtractorMOG2` (Gaussian mixture per piksel, deteksi bayangan), `BackgroundSubtractorKNN`.
- Tracking: base `Tracker` (init bbox → update per frame); main: MIL (klasik, tanpa model), DaSiamRPN/Nano/Vit (DNN, model ONNX terpisah); meanShift/CamShift (histogram warna, jendela adaptif).
- `KalmanFilter`: predict/correct state (posisi+kecepatan) — peredam jitter bbox.
- `findTransformECC`: alignment ECC (translation/euclidean/affine/homography) untuk registrasi presisi subpiksel.

### objdetect — deteksi siap pakai
- `FaceDetectorYN` (YuNet): bbox + **5 landmark** (mata kanan/kiri, hidung, dua sudut mulut) + skor, 15 angka per wajah. Model ONNX kecil terpisah (opencv_zoo), jalan CPU.
- `FaceRecognizerSF` (SFace): embedding wajah — **jangan dipakai untuk identifikasi orang** tanpa kebutuhan & izin jelas; untuk kita cukup deteksi+landmark.
- `QRCodeDetector/ArucoDetector/CharucoBoard`: marker fidusial = jangkar tracking yang sangat stabil dan murah.
- `HOGDescriptor` dan `CascadeClassifier`: sudah pindah contrib di 5.x (lihat di atas).
- `GeneralizedHough`, barcode detector.

### dnn — inferensi saja, bukan training
- `readNet/readNetFromONNX`, `blobFromImage` (resize+scale+mean+swapRB → blob NCHW float32), `net.forward()`, decode output manual, `NMSBoxes` (IoU suppression).
- Wrapper: `DetectionModel`, `ClassificationModel`, `SegmentationModel`, `KeypointsModel`, `TextDetectionModel_DB/EAST` (deteksi teks di frame — berguna clipping/subtitle).
- Backend/target dipilih runtime (`DNN_BACKEND_OPENCV`, `DNN_TARGET_CPU/OpenCL/CUDA/Vulkan...`); ketersediaan tergantung build, fallback bisa diam-diam ke CPU. Engine baru 5.x memperluas cakupan ONNX; ada opsi ONNX Runtime bila build mengaktifkan.
- `dnn::Net` tidak thread-safe untuk forward bersamaan.

### calib + geometry (dulu calib3d) — garis besar
- `calibrateCamera/fisheye::calibrate`, `undistort/initUndistortRectifyMap` (buang distorsi lensa), `solvePnP/solvePnPRansac` (pose 3D dari korespondensi 3D-2D), `findHomography` (RANSAC), `estimateAffine2D/estimateAffinePartial2D` (similarity 4-DOF: translasi+rotasi+skala — kunci stabilisasi), `triangulatePoints`, `Rodrigues`.
- Untuk kita yang render sintetis: nilai utamanya bukan kalibrasi kamera asli, tapi **homography/affine estimation robust (RANSAC/LMEDS) dan PnP untuk menempel objek 2D ke bidang/pose**.

### Modul pendukung lain
- `photo`: `seamlessClone` (Poisson blending — tempel objek tanpa halo), `inpaint` (hapus objek/watermark area kecil), `fastNlMeansDenoising`, `edgePreservingFilter/detailEnhance/stylization/pencilSketch` (NPR), HDR tonemap/fusion, `decolor`.
- `features`: ORB/AKAZE/SIFT + `BFMatcher/FLANN` — matching antar frame/shot, deteksi shot duplikat, registrasi.
- `stitching`: panorama; konsep seam/blending bisa dicuri untuk latar lebar.
- `videoio/imgcodecs`: VideoCapture/VideoWriter, imread/imwrite — front door codec pihak ketiga (lihat jebakan lisensi).
- `highgui`: GUI/trackbar — tidak relevan headless.

## Konsep yang bisa dicuri untuk pipeline kita

### Tracking karakter (meme kucing, clipping)
- Pola **detect jarang + track murah + re-detect saat gagal**: deteksi bbox di frame kunci → tracker (MIL/optical-flow titik di dalam bbox) per frame → cek status/err LK dan skor → re-detect bila hilang. Jauh lebih murah CPU daripada deteksi DNN tiap frame.
- **Kalman di atas bbox** (state x,y,w,h,vx,vy): label kuning nama/dialog menempel halus, tidak jitter, tetap jalan 2–5 frame saat oklusi.
- Titik LK di dalam siluet + median displacement = gerak karakter robust terhadap satu titik liar; buang outlier via RANSAC affine.
- Tidak ada detektor kucing in-core: untuk kucing meme, inisialisasi bbox manual/sekali dari frame referensi lalu track; atau model segmentasi/deteksi eksternal (lisensi model terpisah). Jangan pura-pura YuNet bisa kucing — itu wajah manusia.
- ArUco/Charuco sebagai properti fisik di set bila suatu hari syuting beneran: jangkar pose gratis.

### Deteksi wajah/mata
- YuNet: bbox + landmark mata = posisi mata tanpa cascade terpisah. Turunan murah: jarak antar-mata → skala wajah; garis mata → roll kepala; crop mata → skor keterbukaan mata (variansi Laplacian/edge di ROI mata) untuk pilih frame tidak merem (thumbnail/clipping) dan untuk QA horor chibi (mata karakter terbaca?).
- Wajib `setInputSize(w,h)` sebelum detect; model file terpisah, catat versi+lisensinya.
- Privasi: deteksi+landmark untuk framing/QA saja; jangan bangun pengenalan identitas (SFace) untuk orang nyata tanpa persetujuan.

### Optical flow
- Sparse LK: stabilisasi, tracking titik, ukur gerak kamera vs gerak subjek (median flow latar vs flow bbox subjek).
- Dense DIS/Farneback: peta gerak untuk efek (motion blur arah, distorsi hantu mengikuti gerak, slow-mo interpolasi kasar, deteksi area paling bergerak untuk auto-crop clipping).
- Flow magnitude per frame = sinyal audit: shot "karakter terlalu diam/kaku" terukur (median |flow| di bbox), jump scare = lonjakan flow; juga deteksi scene cut (flow/histogram berubah total).

### Stabilisasi
- Resep baku: `goodFeaturesToTrack` (≤200 corner) → LK antar frame → `estimateAffinePartial2D` (dx,dy,angle,scale) → akumulasi trajectory kamera → smoothing moving-average radius ~15–50 frame → koreksi = trajectory mentah − trajectory halus → `warpAffine` + crop/scale buang border.
- Batas jujur: 2D similarity saja; tidak memperbaiki parallax, rolling shutter, whip-pan ekstrem. Fallback: bila fitur kurang (frame gelap/polos horor), jangan mengarang gerak — lewati koreksi.
- Kebalikannya juga berguna: **suntik goyangan kamera terkontrol** (handheld horror) dengan trajectory sintetis yang di-smoothing — goyang terasa kamera, bukan noise per frame.

### Background subtraction
- MOG2/KNN untuk video kamera statis: siluet bergerak tanpa green screen; parameter history/varThreshold/shadow detection. Bayangan terdeteksi sebagai abu-abu — bisa dibuang atau justru dipakai.
- Untuk render sintetis kita: versi deterministiknya adalah render mask dari scene sendiri; MOG2 relevan untuk footage/clipping dan referensi gerak.
- Mask mentah selalu perlu pasca-proses: morphology open (buang noise) → close (tutup lubang) → connectedComponents ambil komponen terbesar → feather alpha.

### Chroma key lebih baik (resep berlapis)
1. Jarak warna di HSV/YCrCb (bukan RGB mentah) ke warna kunci → alpha lunak (soft threshold dua ambang), bukan biner keras.
2. Despill: tekan kanal hijau di piksel tepi sebanding alpha.
3. Morphology open/close kecil + largest connected component + isi lubang kontur.
4. Feather via `distanceTransform`+Gaussian pada alpha; erode 1px bila halo.
5. GrabCut/watershed sebagai refinement bila latar tidak rata; `seamlessClone` (Poisson) untuk menyatukan tempelan ke latar baru.
6. Temporal: warp alpha frame sebelumnya dengan optical flow lalu blend — tepi tidak flicker.
7. Bilateral filter sebelum keying: rata warna, tepi tetap tajam.

### Meme kucing
- Jangkar label/dialog ke bbox hasil tracking+Kalman, bukan koordinat manual per shot; ukuran label ikut skala bbox.
- Siluet dari bg-subtraction/chroma resep di atas; contour `approxPolyDP` untuk outline stiker yang bersih.
- Template matching multi-skala untuk menemukan pose kucing yang sama di shot lain; ORB matching untuk verifikasi karakter sama antar shot.
- Audit konsistensi: histogram warna bbox + ukuran relatif antar shot — tangkap "ukuran karakter loncat-loncat" sebelum kirim.

### Horor chibi
- QA terukur sebelum kirim: YuNet/landmark (wajah terbaca di frame gelap?), flow magnitude bbox karakter (bergerak terus, tidak diam), Laplacian variance (ketajaman/tekstur), histogram luminance (terlalu gelap sampai detail hilang?).
- CLAHE lokal untuk mengangkat detail bayangan tanpa mencuci hitam; denoise NL-means untuk grain terkontrol; `detailEnhance` hati-hati (halo).
- Efek: dense flow → distorsi wajah hantu mengikuti gerak (warp remap), inpaint untuk menghapus properti, stylization/pencilSketch untuk flashback.
- Handheld shake sintetis dari trajectory smoothing (di atas) untuk rasa kamera dikejar.

### Clipping
- Auto-reframe 9:16: track wajah/subjek → trajectory crop di-smoothing (Kalman/moving average) → crop tidak patah-patah.
- Scene-cut detection: beda histogram/flow antar frame; pilih momen: puncak flow + wajah besar + mata terbuka + tajam (Laplacian) = kandidat hook/thumbnail.
- `TextDetectionModel_DB/EAST`: hindari crop yang memotong teks/subtitle sumber; deteksi QR/barcode untuk konteks.
- Stabilisasi resep di atas untuk footage goyang.

### Render deterministik CPU
- Kunci: `setNumThreads` tetap (atau 1 untuk audit), backend DNN CPU eksplisit, hindari UMat/OpenCL, seed RNG tetap (`setRNGSeed`) terutama RANSAC/kmeans, ukuran input model tetap, threshold NMS tetap, pin versi library+model.
- Waspada: SIMD dispatch (AVX2 vs SSE) dan urutan reduksi paralel bisa mengubah bit hasil antar mesin — deterministik per mesin+versi, bukan janji lintas mesin. Catat versi+CPU di log render.
- Pola buffer: prealokasi `Mat` sekali, reuse via `create()` yang tidak realokasi bila shape sama; ROI view tanpa copy; proses per stripe baris.
- Audit frame grid kita bisa ditambah metrik OpenCV-style: flow, ketajaman, luminance, bbox wajah — angka terukur, bukan klaim.

## Ide video baru dari konsep ini

1. **"Kucing Pisang: Kamera CCTV"** — meme kucing gaya rekaman CCTV: bbox tracking + label kuning mengikuti kucing, timestamp, motion-detection box hijau; komedi dari sistem yang "mengunci target".
2. **Horor chibi "Jangan Berkedip"** — jump scare dipicu skor mata: tiap karakter berkedip (landmark mata), hantu mendekat satu langkah; penonton ikut menahan kedip.
3. **Clipping auto-reframe demo** — satu footage landscape jadi vertikal mengikuti wajah, trajectory crop ditampilkan sebagai garis; konten edukasi proses.
4. **"Stabil vs Goyang"** — horor dua versi shot sama: stabil mulus vs handheld sintetis; buktikan rasa takut beda.
5. **Green-screen tanpa green screen** — kucing diangkat dari latar kamar via MOG2+GrabCut lalu ditempel seamlessClone ke dapur/bengkel AC; behind-the-scenes mask ditampilkan.
6. **Optical-flow ghost** — hantu hanya terlihat sebagai distorsi aliran gerak (dense flow warp) di koridor; tidak ada sosok, hanya udara bergerak salah.
7. **ArUco prop hunt** — marker di properti (kotak AC, TV) jadi jangkar animasi label/efek yang menempel presisi saat kamera bergerak.
8. **Thumbnail hunter** — video proses memilih frame terbaik (mata terbuka, tajam, flow puncak) dari burst; format kuis tebak frame.

## Jebakan lisensi

- Inti repo **Apache-2.0**: boleh komersial, wajib sertakan lisensi+atribusi/NOTICE bila redistribusi, paten grant ada, **trademark tidak ikut** (jangan branding "OpenCV" seolah produk mereka). `COPYRIGHT` multi-pihak (Intel, Willow Garage, NVIDIA, AMD, Itseez, OpenCV Foundation, dll).
- **3rdparty bukan Apache semua**: folder `3rdparty` dan dependensi build (FFmpeg via videoio/wheel = LGPL-2.1+, Qt di wheel non-headless = LGPLv3, protobuf, TBB, IPPICV, codec gambar) masing-masing lisensinya sendiri. Wheel `opencv-python` ≠ lisensi repo saja; ada `LICENSE-3RD-PARTY.txt`. Headless vs non-headless beda beban.
- **Model terpisah dari library**: YuNet/SFace/Nano/Vit/DaSiamRPN dan model zoo lain punya lisensi per model; model deteksi populer di luar (mis. keluarga YOLO tertentu) bisa copyleft/AGPL. Cek file lisensi modelnya, bukan asumsi Apache.
- **opencv_contrib repo terpisah**: modulnya (tracking CSRT/KCF, xobjdetect Haar/HOG, xfeatures2d) tidak otomatis sama statusnya; `OPENCV_ENABLE_NONFREE` (SURF dll) default mati — menyalakannya = risiko paten/lisensi tanggung sendiri. SIFT sudah di main; SURF tetap nonfree.
- Data cascade XML lama tidak dibundel lagi di 5.x — jangan ambil XML dari sumber acak tanpa cek lisensi.
- Sampel/tutorial di repo ikut lisensi repo, tapi gambar/model contoh bisa beda. Wajah orang untuk demo: izin tetap urusan kita.
- Kesimpulan aman: pakai konsep/algoritma klasik dan (bila nanti diinstal atas persetujuan) library Apache-2.0 + model berlisensi jelas; hindari nonfree; catat atribusi.

## Cakupan jujur

- Dibaca langsung: halaman repo GitHub (metadata, root, README penuh), `LICENSE` penuh via Raw, daftar `modules` via api.github.com, listing header `video/objdetect/imgproc` (nama+ukuran file).
- Setelah ±6 fetch, `browser.open` kena **429 beruntun** (upstream rate limit) — raw header besar (`imgproc.hpp` 259 KB, `mat.hpp`, `video.hpp`) tidak berhasil dibuka langsung di ronde ini. Isi modul dilengkapi dari `browser.search` atas docs.opencv.org 5.x/5.1.0 (class list, tracking.hpp, dnn, photo.hpp), dokumentasi Java 5.1/5.2, dan sumber sekunder yang konsisten (perubahan 5.x: Haar/CSRT/KCF pindah, calib3d pecah).
- **Tidak dibaca**: source `.cpp` implementasi, test, samples, cmake/hal/platforms, contrib (hanya disebut statusnya), opencv_zoo (hanya status lisensi model). Ini bedah peta+konsep repo raksasa, bukan bedah baris-per-baris; klaim fungsi berdasarkan header/docs, bukan menjalankan kode.
- Angka bintang/fork adalah potret saat crawl 2026-12-21; branch 5.x bergerak cepat, nama modul bisa berubah lagi.

## Nilai

**9/10** untuk pipeline kita. Ini kotak perkakas visi CPU paling lengkap yang lisensinya bersih (Apache-2.0): tracking, flow, stabilisasi, bg-subtraction, chroma/mask, wajah+landmark mata, dan metrik QA terukur — persis kekurangan meme kucing, horor chibi, dan clipping kita. Dikurangi 1 karena: raksasa (kurva belajar + ukuran), model DNN terpisah lisensinya, dan perubahan 5.x mematahkan banyak tutorial lama (Haar/CSRT/calib3d) sehingga harus pin versi dan verifikasi API sebelum pakai.
