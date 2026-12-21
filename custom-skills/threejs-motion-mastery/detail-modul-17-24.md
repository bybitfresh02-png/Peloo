# Detail: Modul 17–24 — narator Piper, karakter hero, refleksi/material, post, TypeScript, compute, audio, capstone

Dokumen utama adalah `SKILL.md` di folder yang sama. File ini sintesis resep terverifikasi pendalaman 2026-12-14; angka lab dan jebakan per langkah ada di file detail per modul di bagian akhir.

Status: Modul 17–23 tuntas, audit gabungan segar (17: 41/41, 18: 78/78, 19: 41/41, 20: 67/67, 21: 50/50, 22: 87/87, 23: 44/44). Modul 24 capstone "Pantulan Terakhir" **belum selesai**: berhenti sesudah langkah 4 timeline 60 detik (lab 2026-12-14 16:00 WIB; pengguna memerintahkan berhenti 16:28 WIB, jadwal dimatikan). Post, narator, render final belum dikerjakan — jangan lanjutkan tanpa perintah baru.

## Narator Piper Bahasa Indonesia (Modul 17)

- Satu-satunya suara Indonesia di piper-voices: `id_ID-news_tts-medium` (perempuan, suara berita, F0 median ±253 Hz) di `motion_video/tools/piper-voices/`, venv `motion_video/tools/tts-venv`. Tidak ada pilihan penutur lain; kualitas dengar manusia belum pernah dinilai.
- Resep terkunci: sintesis **per cue terpisah**, `--length-scale 1.25` (±117 kata/menit; 1.45 hanya frasa pendek klimaks, di bawah 100 kpm kalimat penuh terasa diseret), `--sentence-silence 0.6`, `--volume 0.75` (peak −2,5 dBFS; Piper mentah menormalisasi ke 0,0 dBFS, jangan mux mentah), `--noise-scale 0 --noise-w-scale 0` (byte-identik untuk audit/resume; simpan wav hasil sebagai aset terkunci, jangan sintesis ulang saat resume). Resample 22050→48000 saat mix. Sintesis cepat (RTF 0,23), bukan bottleneck.
- Elipsis+koma menambah jeda nyata (+0,52 dtk); tanda seru lebih energik, hindari di narasi horor tenang. Length-scale ikut memanjangkan jeda antar-kalimat — kalibrasi tempo dan jeda berpasangan.
- **Sinkron cue**: tiap cue diawali ±130 ms derau napas; fonem nyata mulai 120–160 ms sesudah awal file. Sejajarkan **onset envelope −30 dB** ke beat grid 30 fps, bukan awal file dan bukan ambang rendah (terpicu derau napas, fonem telat ±115 ms).
- **Normalisasi antar-cue**: RMS mentah menyebar 3,91 dB dan cue pendek paling liar. Target RMS aman = min(−18, plafon peak −1,5 − crest terbesar); menyamakan semua ke −18 mendorong peak cue ber-crest tinggi ke −0,17 dBFS.
- **Bisik berkata**: noise-vocoder 20 pita log 350–9000 Hz, envelope lowpass **15 Hz** (30 Hz menyisakan modulasi seirama pitch), reverb konvolusi wet 0,25, RMS ±4,4 dB di bawah narator. Onset bisik lunak: sejajarkan onset segmen terdeteksi, bukan awal file (telat 180 ms bila tidak) — beda dari narator yang memakai ambang −30 dB di atas.
- **Ducking ambience**: sidechain envelope narator, attack 50 ms, release 350 ms, lookahead 80 ms, kedalaman 9 dB (terukur −8,2..−8,6 dB di tengah cue, tanpa pumping kasar).

## Karakter hero (Modul 18)

Struktur terverifikasi, visual tetap stylized — jangan klaim fotorealistik (rambut mop abu-abu, kaki kapsul, jas mantel panjang, telapak slab di close-up).

- Proporsi diaudit dari Box3 dunia, bukan konstanta niat: tinggi ±1,74–1,78 m, kepala 0,244 m = 7,15 kepala, bahu 0,433 m. Menjumlah hips+torso+leher apa adanya menghasilkan 1,85 m walau tiap lab sendiri benar — torso skala-y 0,90 dan leher jadi anak hips, bukan torso.
- **Sepertiga wajah** (kepala 235 mm): garis rambut +85, alis +20, dasar hidung −45, dagu −110 mm (3×65), mata −2, mulut −74. Fitur terlalu tinggi = wajah anak/rahang raksasa. Hitung z permukaan elipsoid tengkorak sebelum menaruh mata/alis/lapel — fitur di belakang permukaan hilang total; iris harus di depan ujung bola mata atau terbaca bola putih kosong. Grup mata z 0,094 agar iris utuh (lebih kecil terpotong tengkorak, mata juling sebelah).
- Ekspresi sebagai parameter terukur: takut = alis naik 7,5 mm + menyatu + kelopak membuka + rongga mulut 0,51 + tatapan melirik; sedih = alis ujung-dalam naik + kelopak sayu + sudut mulut turun 4,5 mm. Bibir tube dibangun ulang hanya bila kunci parameter berubah.
- Rambut: cap mengikuti `thetaMaxHair(a)` (depan 1,06 / sisi 1,72 / belakang 1,97 rad + widow's peak + gerigi) — tepi lurus adalah tanda boneka paling kentara. 1.443–1.843 ribbon strand dari guide clump, aliran sisir tangen elipsoid, tabrakan elipsoid agar strand tak masuk tengkorak, sway ujung di vertex shader dari uniform t. Warna dinilai di shot close-up dengan key light produksi: akar 0,035→ujung 0,12, sheen 0,35 (lebih tinggi = mop putih keperakan).
- Tangan: rig 14 sendi/tangan, total 18,7 cm, jari tengah 8,2 cm = 0,78× telapak. Pose = data curl [MCP,PIP,DIP] per jari dengan variasi gain antar-jari (genggaman seragam = boneka). Ketuk = pulsa Gaussian σ0,13 dtk; gemetar 9,5–11,3 Hz amplitudo rotasi total 0,034 rad — kecil tapi terbaca.
- Pakaian 4 lapis satu profil torso bersama: kulit 0 / kaos +6 / kemeja +13 / jas +22 mm (di bawah 4 mm z-fight saat napas, di atas 12 mm baju balon). Celah depan bertingkat (kemeja phi-gap 0,19, jas 0,42 rad); phi=0 pada LatheGeometry adalah +z (depan). `bumpScale` kain yang benar 0,012–0,02 (0,5 = rajutan kasar). Kerutan kemeja 3,3 mm > jas 2,6 mm. Napas mengembang seluruh grup torso agar lapisan bergerak bersama.
- Akting satu `stateAt(t)` deterministik: napas 3,6 dtk, kedip terjadwal, toleh, takut, tangan terangkat + gemetar, langkah mundur.

## Refleksi dan material (Modul 19)

- **Resep cahaya terkunci semua shot**: ACES tone mapping, exposure 1,15, `RoomEnvironment` PMREM `environmentIntensity 0,35`, output sRGB. `envMapIntensity` per material (logam poles 1,1 / karat 0,9 / kulit kering 0,35). Tanpa env IBL logam = hitam (luminansi 120,3→11,5).
- Reflektor planar selektif: hanya permukaan yang dibaca kamera sebagai cermin yang membayar pass kedua; tekstur pantulan mengikuti aspek bidang (cermin 1,25×1,65 m = 384×512), `clipBias 0.003`. Tint Reflector adalah blendOverlay linear: cermin tua 0xd8e2de, penuaan lewat overlay grime alpha prosedural. Cermin memantulkan apa yang ada di depan bidangnya — tanpa dinding belakang kamera pantulan hanya hitam.
- **Geometri pantulan**: objek hanya terpantul bila garis kamera→objek virtual (cerminan terhadap bidang) memotong persegi cermin/lantai. Hitung titik potong sebelum menyalahkan shader — ini penyebab berulang "pantulan hilang" (bola, pintu, hero terklip tepi apertur). Pantulan lantai yang terbaca butuh objek rendah/dekat lantai atau kamera lebih tinggi.
- Lantai basah: shader Reflector kustom, mask genangan fbm, smear vertikal 5-tap (lembap blur besar, genangan tajam), distorsi riak tetes, ubin basah digelapkan ×(1−0,45·wet). Lantai basah **tidak** lebih terang rata-rata; yang terang hanya streak pantulan. Shader lantai tak menerima shadow map — tambah blob shadow. Akhiri fragment dengan include tonemapping + colorspace.
- Karat = satu pola blob yang sama di tiga peta sejalan (map cokelat kusam, roughnessMap putih, metalnessMap hitam); hanya map warna = karat mengkilap. Kulit basah = clearcoat 1/0,16 di atas diffuse yang digelapkan, bukan roughness rendah saja; kulit kering sheen 0,4. Transmisi kaca nyata tapi mahal di harness dan gelap di latar gelap — hanya properti hero dengan sumber terang di belakangnya.
- Audit material/refleksi tulis sebagai **selisih A/B** (sembunyi objek, wet/env on/off), bukan luminansi absolut.

## Post sinematik terpadu (Modul 20)

Urutan final terkunci, target composer HalfFloat 960×540:

**Gerak → DOF → Bloom → Flare → Grade → Output → Denoise → Film**

- Ruang warna menentukan urutan: bloom (ambang 0,85 linear), flare (ambang 1,15), dan grade split-tone bekerja di linear HDR **sebelum** OutputPass (ACES + sRGB); denoise sesudah OutputPass sebelum grain film (terbalik menghapus grain); grain/vignette/CA paling akhir sebagai artefak display. Grain seed `floor(t*30)` agar seek deterministik.
- DOF BokehPass sebelum bloom (highlight ter-defocus dulu, baru glow). Aperture BokehPass linear meter, bukan CoC fisik: koridor 3–13 m = **aperture 0,006, maxblur 0,014**; skala f-number lama menjenuhkan blur pada Δd>0,19 m. Rumus: aperture = blurUVtarget/Δd subjek.
- Motion blur = pass akumulasi K=8 subframe shutter 180° menggantikan RenderPass; `applyState(t)` murni dipanggil per subwaktu lalu dipulihkan ke t tengah. Toggle jangan `pass.enabled=false` (scene hilang) — pakai flag mode akumulasi.
- Flare anamorfik: streak horizontal 25 tap + ghost cermin pusat optik yang **diblur** (ghost mentah terbaca bola lampu di lantai). Posisi lampu di layar dihitung proyeksi, bukan ditebak.
- Denoise bilateral 5×5 strength 0,45; sigma rentang penyebut 0,011 (0,006 memperlakukan noise sebagai tepi). Belum diuji pada noise stokastik nyata, hanya injeksi sintetis. Motion+DOF bertumpuk melarutkan figur lesatan — pisahkan beatnya.
- Metrik: grain diukur energi frekuensi tinggi (|beda piksel tetangga|), bukan std daerah bertekstur; DOF diukur gradien maksimum tepi subjek, bukan hf rata-rata daerah luas.
- Biaya penuh ±4–12 ms/frame SwiftShader 960×540, dominan akumulasi gerak 8×; aktifkan motion hanya pada shot bergerak cepat bila anggaran ketat.

## TypeScript modular (Modul 21)

Proyek `practice/proyek-ts/`: inti murni tanpa three/DOM (easing, rng mulberry32+FNV-1a, timeline Track/Cue/Shot, state karakter/kamera/lampu fungsi murni t) + adapter bertipe pembaca state. Scene adalah adapter, bukan pemilik logika.

- tsconfig strict penuh + `noUncheckedIndexedAccess` + `exactOptionalPropertyTypes`; `alat/uji-negatif.ts` memakai `@ts-expect-error` sebagai bukti hidup strict masih menolak. Lint kustom melarang any/Math.random/Date.now dan menegakkan pemisahan inti (dilarang impor three/DOM di `src/inti/`) karena lib DOM terpaksa masuk lewat `@types/three`.
- Adapter menulis semua transform **absolut** dari state, tidak pernah `+=` — idempoten dan seek acak deterministik. Konvensi: karakter menghadap +z, mundur = z berkurang.
- Tanda abduksi lengan cermin: kiri (x<0) menjauh badan = rotasi z makin negatif, kanan makin positif. Tulis rumus per sisi dari geometri, bukan simetri tanda.
- Kamera: posisi → `lookAt` → `rotateZ(roll)` lokal; guncang handheld deterministik dari seed dengan envelope nol persis di ujung shot agar potongan tak melompat. Kedip praktis = tangga 24 Hz dari hash; kunci ikut goyang tapi tak pernah padam total, isi stabil sebagai jangkar.
- Ambang audit rotasi kamera 1e-6 (derau float lookAt 4,2e-8 rad); bandingkan warna per kanal toleransi 1e-6, bukan `Color.equals`.
- `node --test` wajib glob terquote `'dist/test/*.test.js'`; impor ESM NodeNext wajib ekstensi `.js`.
- Batas jujur: inti/adapter terbukti di rig kapsul lab, **belum** menyentuh hero/post/reflektor nyata; lint kustom bukan ESLint. Migrasi lab nyata adalah pekerjaan produksi, bukan klaim modul ini.

## Compute: WebGPU/TSL, fallback, WASM (Modul 22)

Mesin ini CPU-only (SwiftShader): urutan kecepatan terukur **WASM-SIMD > WASM > JS >> GPU emulasi**. Simulasi partikel/boids offline pakai WASM; WebGPU TSL untuk jalur GPU nyata. Jangan klaim GPU cepat tanpa GPU nyata.

- WebGPU di mesin ini: halaman wajib origin aman (localhost) + flag Chromium `--enable-unsafe-webgpu --use-angle=swiftshader --enable-unsafe-swiftshader`. **Render ke canvas menghancurkan device** SwiftShader headless, bahkan scene kosong — presentasi wajib render ke RenderTarget lalu `readRenderTargetPixelsAsync` → canvas 2D (jalur ini sekaligus jalur ekspor offline). Di GPU nyata uji `device.lost` dulu, jangan asumsikan.
- Seek deterministik simulasi stateful = re-init buffer dari hash indeks + tepat `round(t/dt)` langkah dalam satu dispatch (Loop di dalam kernel, uniform awal/jumlah) — menghindari jebakan mengubah uniform di antara dispatch yang belum dieksekusi.
- Hash init wajib integer PCG (hash sin float32 bias nyata); hasil XOR JS wajib `>>>0`. Readback storage vec3: stride WebGPU 4 float (padding WGSL) vs WebGL 3 — hitung `stride = raw.length/COUNT`, jangan hardcode.
- Fallback `forceWebGL:true` pada WebGPURenderer yang sama terbukti bit-identik untuk beban partikel ini; frame WebGL terbalik vertikal (readPixels bottom-up) — balik baris manual hanya di jalur WebGL, dan cek orientasi pakai centroid-y piksel terang (statistik global tak menangkap flip).
- Interaksi tetangga anti-race: dua kernel + buffer kecepatan ganda (kernel kecepatan hanya membaca pos/vel semua dan menulis velNext sendiri). Alignment harus dominan dan lantai kecepatan cukup tinggi agar kawanan mengalir, bukan runtuh ke jepit. Audit gerak/interaksi wajib RMS jarak per partikel (mean/checksum tak sensitif untuk kawanan berjangkar tengah). O(n²) mentok ±768 partikel tanpa grid hashing.
- WASM freestanding clang `--target=wasm32 -O3 -nostdlib` tanpa emscripten; JS membaca posisi zero-copy dari `memory.buffer`. Divergensi antar-implementasi simulasi berambang meledak karena tetangga melintasi ambang radius secara diskret — audit lintas-implementasi pakai statistik makro + RMS jendela pendek; determinisme bit hanya sah dalam satu implementasi.

## Audio: sintesis, mastering, sinkron, QA (Modul 23)

Rantai terkunci: sintesis ambience + IR prosedural → HPF/kompresor/limiter plafon headroom → loudnorm 2-pass −16 LUFS TP −1,5 → MP4 Main+AAC → QA otomatis dua arah sebelum kirim.

- IR reverb prosedural stereo: noise seed beda per kanal, one-pole penggelap yang menguat seiring waktu, early tap diskret, normalisasi energi IR = 1, pre-delay 45 ms agar narator tetap jelas. Ukur RT60 dari IR jadi (Schroeder) — konstanta decay teoretis meleset karena penggelap ikut memakan energi ekor (faktor koreksi 1,11).
- **Jebakan urutan mastering**: limiter plafon −1,5 sebelum loudnorm membuat loudnorm linear mustahil pada mix horor jarang (TP tak punya headroom untuk gain loudness). Plafon limiter pra-loudnorm = TP target − gain loudness yang dibutuhkan, atau loudnorm dulu dan limiter plafon final terakhir.
- Sinkron frame-akurat sesudah codec terbukti: onset AAC galat −2 ms dari awal frame cue, priming ditangani ffmpeg — jangan tambah kompensasi delay AAC manual di jalur ini; ukur dulu. Detektor onset QA pakai kenaikan envelope terbesar (turunan 3 ms) dalam ±120 ms dari target; ambang absolut/relatif terpicu bed keras sebelum cue.
- QA otomatis wajib diuji **dua arah**: file sehat lulus dan varian rusak sengaja (hitam statis + mute + gain berlebih) ditolak dengan alasan tepat. Ambang sadar-konten horor: hitam = rerata kecerahan <6 (scene gelap sah 16–21), senyap digital = envelope <−70 dB >1 dtk (ambience lirih −50..−70 dB bukan senyap), freeze gagal >6 dtk (latar statis antar-cue sah sampai 3,87 dtk). Ambang generik = alarm palsu di film gelap/lirih. Audit gabungan menetapkan cwd eksplisit, jangan warisi cwd pemanggil.

## Capstone "Pantulan Terakhir" (Modul 24, belum selesai)

Blueprint 60 detik, 6 shot × 10 dtk: hero di lorong basah → cermin lobby → pantulan telat 0,4 dtk → bisik "jangan menoleh" (pantulan tetap menatap kamera) → lampu mati pantulan mendekat → tukar tempat (hero terkurung di cermin). Anggaran narator dari angka terukur: 6 cue, 59 kata, bicara 31,9 dtk dari 60 (53%) — audit struktur memeriksa kepadatan bicara dan cue muat di shotnya sebelum render. Beat kunci di grid 30 fps: stinger cermin t=10, pantulan telat 24,4, bisik 32, lampu mati 40, hening 48, tukar tempat t=50, fade 58.

- **Dua Reflector satu scene**: tidak rekursi tak hingga (tiap Reflector menyembunyikan dirinya saat me-render pantulannya). Resep hibrida terpilih: hanya lantai yang menyembunyikan cermin saat me-render pantulannya; cermin tetap melihat lantai basah (4 render scene/frame, cermin identik dengan mode naif). Mode jaga dua arah membuat cermin lubang hitam di area lantai. Bukti struktural = hitungan render, bukan bench SwiftShader yang bervariansi besar.
- **Cermin hibrida untuk pantulan mustahil** (telat/menatap/mendekat sendiri): Reflector shader kustom uniform `campur`, alpha=1−campur, dinding 4 segmen mengelilingi apertur, ruang kembaran gelap di baliknya, kembaran = figur kedua di z negatif. campur=0 kembaran bocor 0,000; transisi smoothstep 2 dtk terbaca pantulan "berubah sifat".
- Kembaran telat = pose `heroPose(t−0,4)` persis, lalu blend tatap mematikan tilt sementara hero tetap miring; sesudah t30 beku+stare. Builder hero diekstrak jadi `makeHero()` dipakai 2× (hero + kembaran); `applyHero(h,t,tilt,stare)` dengan stare 0..1.
- Timeline `stateAt(t)` murni 0–60: kamera keyframe per shot interpolasi smoothstep, akting hero 12 dtk dipetakan keyframe ke 60 dtk, tukar tempat sebagai cabang state di t50 (tanda z + rotasi berbalik), jalan kaki aditif sesudah applyHero, lampu sebagai fungsi t (stinger dip, kedip hash 24 Hz, hening pra-klimaks, fade akhir), fokus rack dicatat di state untuk DOF.
- Anggaran ekspor offline adalah total render, bukan 30 fps realtime: hero×2 + dua reflektor 47,0 ms/frame hibrida (matikan castShadow mesh kecil r<0,035) vs 871 ms naif. Screenshot mode naif dibuang — cukup dibuktikan penghitung render.
- Kelemahan visual saat berhenti: punggung hero mendominasi shot 3–5, rambut belakang jerami terang, ruang kembaran terlalu terang berubin teal, refleksi shot 2 kecil, bola uji merah masih di scene.

## Aturan audit lintas modul

- **Definisi audit adalah sumber gagal terbanyak**, bukan geometri/kode: ukur di jendela waktu efeknya sendiri (bukan tengah transisi, bukan satu t untuk semua efek), di ruang yang benar (lokal pergelangan, bukan dunia), dengan daerah ukur hasil proyeksi (bukan tebakan), dan syarat anti-lulus-hampa (efek harus benar-benar aktif di jendela ukur). Cek frame sebelum "memperbaiki" geometri yang dituduh audit.
- Audit gabungan: lab segar berurutan satu Chromium pada satu waktu, halaman baru per lab, `anim.pause()` sebelum audit, pageerror dihitung cek gagal, urutan murah-dulu (typecheck/unit sebelum Chromium), ringkasan hanya dari angka yang diparse keluaran anak — gagal parse dihitung gagal. Audit dan screenshot dipisah (readback SwiftShader mahal; ekspor frame via canvas `toDataURL` lebih murah daripada screenshot kompositor). Harness CDN macet: pakai three lokal di `practice/exporter/node_modules/three` 0.187.0.
- Bench render wajib `gl.finish()` per iterasi (tanpa itu yang diukur hanya antrean submit perintah GL) dan pakai anggaran absolut longgar — angka ms antar-run di host bersama bervariasi 2–3×, rasio menyesatkan.
- Bukti perubahan pakai hash byte / selisih A/B, bukan statistik yang kebetulan mirip antar-run. Angka audit membuktikan struktur/proporsi/akting, bukan fotorealisme atau kualitas dengar.

## Detail Files

Semua di `~/workspace/custom-skills/threejs-motion-mastery/`; buka dengan `muse.read`.

- `detail-modul-17-tts-piper.md` — angka lab Piper per langkah: prosodi, bisik vocoder, ducking, konsistensi antar-cue. Buka saat membuat/menyinkronkan narator atau bisik.
- `detail-modul-18-karakter-hero.md` — builder hero per langkah: proporsi, landmark wajah, strand rambut, tangan 14 sendi, pakaian berlapis, integrasi. Buka saat membangun/memperbaiki karakter hero.
- `detail-modul-19-refleksi-material.md` — reflektor planar, shader lantai basah, PBR kaca/logam karat/kulit basah, konsistensi cahaya. Buka saat memasang cermin, lantai basah, atau material hero.
- `detail-modul-20-post-terpadu.md` — rantai post per langkah: urutan ruang warna, aperture DOF, motion blur shutter, flare, denoise, metrik dan anggaran. Buka saat menyusun/menala EffectComposer.
- `detail-modul-21-typescript-modular.md` — inti TS murni, adapter karakter/kamera/lampu, lint pemisahan inti, audit satu perintah. Buka saat mengerjakan `practice/proyek-ts/` atau migrasi lab ke TS.
- `detail-modul-22-webgpu-wasm.md` — TSL compute partikel, presentasi offscreen, fallback forceWebGL, boids anti-race, pola WASM dan profilnya. Buka saat memilih jalur compute di mesin CPU-only.
- `detail-modul-23-audio-mastering-qa.md` — sintesis ambience, IR prosedural RT60, urutan mastering, sinkron AAC frame-akurat, QA dua arah dan ambangnya. Buka saat mastering atau QA sebelum kirim.
- `detail-modul-24-capstone-pantulan.md` — blueprint, dua reflektor hibrida, cermin kembaran, hero×2, timeline 6 shot capstone yang belum selesai. Buka hanya bila pengguna memerintahkan melanjutkan capstone ini.
