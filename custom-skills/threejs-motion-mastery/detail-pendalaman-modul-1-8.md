# Detail: Pendalaman Modul 1–4 — wajah, rambut/kulit, tubuh/kain, rig/akting

Catatan terverifikasi pendalaman 2026-12-13 21:40 – 2026-12-14 02:40 WIB. File ini ringkasannya; angka kalibrasi lengkap per langkah ada di empat file detail di bawah. Dokumen utama skill adalah `SKILL.md` di folder yang sama.

Isi file ini hanya Modul 1–4. Modul 5–8 (shader, WebGPU/profiling CPU, cahaya/warna, set dressing) ada di `detail-pendalaman-modul-9-16.md`, bukan di sini.

## Arsitektur bersama

- **Semua kanal analitik deterministik dari `t`**, tanpa state terintegrasi: pose, ekspresi, kedip, saccade, spring follow-through, angin kain, hujan. Seek/render frame-per-frame di CPU identik persis; cloth satu-satunya simulasi, dan itu pun langkah tetap dt=1/120 dengan reset+replay saat mundur/lompat >0,5 dtk.
- **Varian sebagai data, bukan scene terpisah**: pria/wanita/nenek adalah parameter (`VARIANTS`, gain AU, postur, warna) yang membangun ulang geometri dan menggeser node fitur. Preset ekspresi sama untuk semua varian; yang beda gain-nya.
- **Hitung permukaan sebelum menaruh fitur**: fitur wajah yang z-nya di belakang permukaan ellipsoid tengkorak hilang total, bukan sekadar samar. Berlaku untuk mata, alis, bibir, ornamen mata, profil hidung.
- **Audit angka lulus ≠ terlihat meyakinkan.** Setiap modul ditutup audit gabungan + grid frame yang benar-benar dilihat, dari beberapa sudut (depan, ¾, samping, atas-belakang untuk rambut). Shot atas dan shot kedip membuka kegagalan yang tak terlihat dari depan.
- Plafon jujur semua modul: **stylized, bukan fotoreal**. Wajah masih telur/hidung kerucut licin/bibir lebar/mata agak googly-divergen; figur tubuh masih manekin kapsul; rambut masih spiky/papan dari atas. Integrasi wajah Modul 1–2 + tubuh/pakaian Modul 3 + rig Modul 4 dalam satu figur adalah utang capstone, belum terbukti di modul-modul ini.

## Modul 1 — Wajah FACS (audit gabungan 127/127)

Lab gabungan `practice/tes-wajah-ekspresi.html`, audit `exporter/audit-modul1-gabung.mjs`.

- **FACS**: peta AU→node terkalibrasi dalam meter (AU1 pangkal alis +0,014, AU4 −0,0085+rapat, AU5 kelopak −0,34 rad, AU12 sudut +0,0095, AU15 −0,0085, AU20 regang ×1,34, AU26 rahang −0,016). Preset baku: takut AU1+2+4+5+7+20+26, sedih AU1+4+15+17, marah AU4+5+7+23, jijik AU9+15, senang AU6+12. Transisi smootherstep 0,64 dtk lalu tahan. Rotasi alis = side·(liftOuter−liftInner)·13 + side·au4·0,10; faktor lebih besar membuat sedih tak terbaca.
- **Kelopak adalah cangkang sphere**: tepi pada sudut α+θ dari +y. Atas θ=0,30π, α=0,34; bawah wajib kutub ke bawah-depan α=2,64, θ=0,20π — α=π/2 menutupi bola mata jadi bola kulit.
- **Mata dalam**: sclera dilubangi depan (`thetaStart=0,50`, kutub ke +z), iris bertekstur canvas (720 serat radial, collarette, pupil, limbal gelap) mengisi lubang mundur 1,7 mm dari kutub; kornea kubah R=7,8 mm transparan menonjol 1,1 mm melewati kutub. Soket bukan geometri: cakram gradien radial di permukaan wajah. Ornamen mata (karunkula, garis bulu mata, lipatan) wajib z rel +8,4–9,2 mm atau terkubur.
- **Mulut dalam**: bibir tabung radius bervariasi (atas 0,0050/bawah 0,0060, menipis ke sudut, cupid's bow dua gaussian) dengan morf CPU per AU — menggantikan kapsul sosis. Gigi satu-satu di busur lengkung R=0,027 (lebar nyata dijumlahkan sebagai panjang busur; x lurus membuat gigi samping melayang). Rongga mulut cakram gelap tipis dengan urutan z kulit < rongga < lidah/gigi < bibir. Rahang engsel TMJ pivot z rel −0,095, bukan geser turun.
- **Proporsi**: landmark kanonik mahkota +0,124, alis +0,032, mata +0,014, dasar hidung −0,038, mulut −0,058, dagu −0,100 m; lebar/tinggi kepala 0,77. Wajah telur lama sumbernya tengkorak 200 mm dan alis 34 mm di atas mata, bukan tekstur. Jebakan: `scale` node berkoordinat absolut ikut mengali koordinatnya — offset varian dihitung sesudah skala.
- **Hidung loft satu permukaan** (profil 10 titik disapu CatmullRom, tepi tenggelam ke wajah), cuping massa pipih bukan tabung kurva, nostril cakram elips menghadap bawah.
- **Asimetri terukur 1–2,4 mm** antar sisi (alis, mata, sudut bibir, hidung) dikali `asymAmt`; wajah cermin sempurna terbaca manekin. AU unilateral (au12L, au1L, dst.) wajib masuk juga ke morf bibir per sisi, bukan hanya node sudut.
- **Struktur tengkorak sebagai gauss** di deformasi unit sphere: pelipis cekung, eminensia frontal, glabella cekung, sudut mandibula/masseter, jowl nenek, dagu mental lebar-datar. Audit geometri harus relatif sphere polos pada pita/titik yang sama.
- **Keterbacaan ekspresi = jarak antar kategori**: audit pembeda antar-ekspresi (urutan alis takut>sedih>marah) lebih penting daripada cek per ekspresi. Kerut dahi = AU1×AU2, bukan AU1 saja. Sedih paling lemah; diperkuat kelopak layu `lidPivot += au15×0,16` + alis dalam miring.
- **Telinga 12 bagian** (pinna, helix/antihelix tabung busur, konka gradien, lobulus per varian); skala grup = earScale×0,86, ukur bbox sesudah rotasi.
- **Gain AU per varian** di `auVec` (nenek otot lemah tapi au15/au17 menonjol), dan `wrinkleGain` terpisah (nenek 1,35): gerakan otot dan jejak kulit adalah dua gain berbeda.

## Modul 2 — Rambut & kulit (audit gabungan 59/59)

Lab `practice/modul2-penutup.html`, audit `exporter/audit-modul2-gabung.mjs`.

- **Strand cards/clumps** menggantikan cangkang helm: 560–950 kartu satu mesh gabungan, tekstur canvas untaian alpha (`alphaTest 0,30`, DoubleSide, vertexColors akar gelap), kulit kepala gelap tipis di bawahnya agar celah tak tembus kulit. Aliran = medan flow (depan disapu belakang, samping/belakang jatuh) + gravitasi per segmen + titik dijaga di luar ellipsoid. Kartu ±10,5 mm; lebih lebar terbaca faset kotak.
- **Kajiya-Kay dua lobus** via `onBeforeCompile` (atribut `aTangent`, `customProgramCacheKey` wajib). Titik kerja final sesudah shot atas: primer shin 72×0,62, sekunder shin 24×0,85, tint ×1,5 (uban ×0,55). Angka literatur shin 110 tak terlihat di kartu gelap.
- **Belahan dan whorl adalah medan aliran**, bukan geometri: belahan = flow menjauhi garis belah + penolakan akar 48% di pita 0,022 + kulit kepala cokelat gelap (bukan hitam); whorl = tangen melingkar + radial keluar berbobot gaussian, terbaca hanya dari shot atas-belakang. Garis rambut `hairLineY(x,z)` dengan recession pelipis per varian + widow's peak; baby hairs di tepi (panjang/lebar ×0,5).
- **Detail kulit di ruang-kepala** via uniform `uHeadInv`: konsisten antar-mesh beda skala lokal dan tidak berenang saat kepala berotasi. Pori sel hash ±1,5 mm + butir noise, keriput per zona dengan masker (crow's feet wajib masker baji, garis dahi wajib wobble+break), bintik usia muncul bertahap menurut ambang, kemerahan gaussian.
- **SSS palsu tiga suku**: wrap diffuse pelembut terminator + translusensi lampu belakang + rim depan, dikali `uSSS` varian × `uThin` material (telinga 1,0, bibir 0,90, kulit 0,55).
- **Makeup mayat empat lapis**: desaturasi ke abu kehijauan, bayangan cekungan (soket/pipi/pelipis), urat ridged-noise, fisiologi ditekan (kemerahan dan SSS turun, roughness naik). Wajib menyentuh **semua** material wajah — kulit, bibir (`lipMat2` terpisah), mata (sclera kuning-abu, kornea keruh, catchlight mati) — satu tertinggal merusak ilusi.
- **Kulit basah**: tetes sel menggerakkan penggelapan, penurunan roughness besar hanya di tetes (rata = blob plastik), kilau specular sempit di masker tetes.
- Bukti efek halus: diff piksel screenshot pose identik hidup/mati, bukan hanya mata.

## Modul 3 — Tubuh & pakaian (audit gabungan 64/64)

Audit `exporter/audit-modul3-gabung.mjs` menjalankan enam audit langkah berurutan (satu Chromium pada satu waktu, CPU-only).

- **Proporsi**: fraksi segmen dari tinggi H (betis/paha 0,245, dada 0,135, leher berakhir di dagu 0,867H); pria 1,756 m = 7,54 kepala. Postur usia = sudut tulang belakang kumulatif (nenek total leher 50° vs pria 8°, kepala maju 0,36 m), bukan sekadar skala.
- **Drape medan lipatan**, bukan simulasi: amplitudo tumbuh v^1,6 dari pinggang ke hem, harmonik ke-2 mengasah puncak, AO lembah verteks, hem catenary menggantung 2,8 cm di lembah. Karakter kain = lima angka (lipatan/amplitudo/flare/roughness/sheen) + clump per lipatan; angin deterministik dari t.
- **Cloth Verlet/PBD**: constraint struktural + geser diagonal + tekuk lompat-2, pin berbobot 0. Stretch titik kerja grid 21×21: sutra iter 6/stiff 0,85 → 6,8%; wol iter 9/stiff 0,96 → 4,8%; basah gravitasi 1,9× → 10,1%. Belum self-collision dan tabrakan kapsul tubuh.
- **Pakaian berlapis**: cangkang terbuka parametrik dengan celah depan bervariasi; lapisan terbaca karena selisih radius konsisten. Tension folds = medan sumber titik (nol di sumber, puncak ~8 cm, decay 0,17) hanya panel depan; ukur komponen per sumber, jangan longgarkan ambang audit.
- **Tangan/kaki**: tangan pria 0,191 m, fraksi ruas 0,47/0,31/0,22, kopling genggam DIP=0,66×PIP, kaskade istirahat memudar saat mengepal, ibu jari oposisi. Kaki profil extrude arch terangkat, maleolus medial 2 cm lebih tinggi. Jebakan: sendi ruas pertama wajib `parent.add` eksplisit — tanpa itu jari tak ter-render tapi audit metrik tetap "lulus"; hitung mesh dari traverse.
- **Kain basah di badan = enam efek**: menempel (celah 27,4 → 4–10 mm), bercak menyebar dari bahu, menggelap, tembus cahaya, hem memanjang sag, roughness jatuh + clearcoat 0,32. Tetesan dari hem dan genangan menjual basahnya.

## Modul 4 — Rig & akting (audit gabungan 98/98)

Audit `exporter/audit-modul4-gabung.mjs`.

- **IK dua tulang analitik**: clamp jarak target dengan margin 4 mm anti sendi terkunci; pole vector menentukan akting (siku belakang-luar-bawah, lutut depan-luar) dan wajib ikut yaw badan. Pose = target tangan/kaki + pelvis + lean/yaw/look, bukan sudut; lean spine terbagi bertahap, bahu counter-rotation 0,45×yaw pelvis.
- **COM berbobot segmen**, bukan pelvis: margin tumpuan bertanda jarak ke tepi poligon kaki menapak; titik tangkap ξ=COM+kecepatan/√(g/h) untuk keseimbangan dinamis. Audit pelvis-saja memberi gagal palsu saat jongkok.
- **Rig wajah berlapis**: kanal dasar keyframe smootherstep + kedip aditif + saccade/kepala + spring follow-through, semua dari t. Kedip horor: ditekan total selama takut ditahan, kedip ganda saat lepas. Eye-leads-head: mata tau 30 ms tanpa delay, kepala delay 180 ms + tau 280 ms. Spacing smootherstep tengah:ujung 20×; antisipasi easing windup mundur lalu overshoot; follow-through `amp·exp(−3,1dt)·sin(11dt)` beda amplitudo per elemen sekunder. Diam bukan patung: napas + tremor tetap jalan.
- **Antisipasi badan = pose persiapan terpisah sebelum aksi**, bukan easing: COM bergeser ke kaki tumpu 0,5 dtk sebelum kaki terangkat (margin tumpuan tunggal +1,6 cm dengan antisipasi vs −3,3 cm tanpa). Windup berlawanan arah, persiapan lambat aksi cepat (5,6×), overshoot lalu settle. Engsel pinggul butuh distribusi lean front-loaded (`dist` per pose) atau tangan tak mencapai lantai dan IK ter-clamp diam-diam.
- **Lip-sync fonem Indonesia**: viseme enam kanal [rahang, bulat, lebar, tutup, gigi, lidah]; koartikulasi dominansi gaussian dengan sigma mengikuti durasi segmen (sigma tetap membuat pop rahang). Tutup bilabial = max, bukan rata-rata; bulat antisipatif sigma kiri ×1,55 dinormalisasi bobot bulatnya sendiri. Belum sinkron ke audio TTS nyata; jadwal fonem manual.
- **Akting diam horor = kanal hidup dengan parameter salah, bukan nol**: napas periode 11 dtk amplitudo 0,35, tanpa kedip 12,4 dtk lalu satu kedip lambat 600 ms, tatapan terkunci, goyangan 8% hidup, kepala miring merayap 0→7° dalam 9 dtk, satu kedutan jari. Anggaran gerak horor 17% hidup, mayat 0. Kanal halus butuh shot dekat; di figur penuh tak terbaca.

## Jebakan audit yang berulang

- Pipe output audit ke `head` membunuh node via SIGPIPE di tengah screenshot; frame lama terlihat seperti cache. Redirect ke file.
- Setter varian/kamera wajib memanggil `render(tCur)` sendiri; loop yang hanya render saat playing membuat screenshot memotret varian lama diam-diam.
- Sisipkan audit sebelum `</script>` terakhir (rindex), bukan pertama (importmap).
- `__auState`/pengukuran posisi wajib `updateMatrixWorld(true)` dulu; matriks basi memberi bacaan identik.
- Audit kontrol (efek mati) harus tetap mengukur komponennya; pengukuran hanya di cabang efek hidup terbaca 0 dan terlihat meyakinkan padahal tak mengukur apa-apa.
- Penutup modul multi-halaman: spawn audit langkah berurutan + parse ringkasan + cek errors kosong; grid dari frame segar audit yang sama, bukan frame lama.

## Detail Files

- `detail-pendalaman-modul-1-wajah.md` — Modul 1 langkah 1–10 lengkap: peta AU, geometri kelopak/mata/mulut, landmark, hidung loft, asimetri, telinga, gain per varian. Buka dengan `muse.read` saat membangun atau mengkalibrasi wajah prosedural.
- `detail-pendalaman-modul-2-rambut-kulit.md` — Modul 2 langkah 1–6 lengkap: strand cards, Kajiya-Kay, belahan/whorl, SSS/pori/keriput, makeup mayat, kulit basah. Buka dengan `muse.read` saat mengerjakan rambut, kulit, atau makeup mayat.
- `detail-pendalaman-modul-3-tubuh-kain.md` — Modul 3 langkah 1–7 lengkap: proporsi/postur, drape, cloth PBD, jas berlapis, tangan/kaki, kain basah. Buka dengan `muse.read` saat mengerjakan tubuh, kain, atau pakaian.
- `detail-pendalaman-modul-4-rig-akting.md` — Modul 4 langkah 1–6 lengkap: IK, rig wajah/timing, bobot/antisipasi, lip-sync fonem, diam horor. Buka dengan `muse.read` saat menganimasikan karakter atau menyinkronkan bibir.
- `detail-pendalaman-modul-9-16.md` — Modul 5–16: shader, WebGPU/profiling, cahaya/warna, set dressing, kamera, audio, cerita, pipeline aset, dan seterusnya. Buka dengan `muse.read` untuk topik di luar Modul 1–4.
