# Ronde 2 — Bedah godotengine/godot

Tanggal bedah: 2026-12-21. Metode: hanya `browser.open`/`browser.search`
(halaman GitHub, Raw, `api.github.com/contents`, dokumentasi resmi yang
muncul di hasil search). **Tidak** instal, tidak clone, tidak menjalankan
script, tidak WASM.

## Identitas repo

- Repo: `godotengine/godot` — "Godot Engine – Multi-platform 2D and 3D game engine"
- Bintang: **122.606** (crawl 2026-12-21 13:10 UTC), fork 28.073,
  watcher 1.576, commit 88.631, rilis 74, branch default `master`,
  commit saat dibaca `1c20993ef3873430525f437aba20de7a7996c312`.
- Lisensi utama: **MIT** (`LICENSE.txt` dibaca penuh, 37 baris).
- README (dibaca penuh dari halaman repo): engine 2D+3D satu interface,
  ekspor satu klik ke desktop/mobile/web/konsol, "completely free and open
  source under the very permissive MIT license. No strings attached, no
  royalties, nothing." Dokumentasi resmi di repo terpisah, demo resmi di
  repo terpisah, ada Asset Store.

## Cakupan jujur

Yang benar-benar dibaca:

- README penuh, `LICENSE.txt` penuh, `COPYRIGHT.txt` baris 0–680 dari 4.654
  (cukup untuk pola lisensi pihak ketiga, bukan seluruh daftar).
- Daftar root repo; daftar `scene/`; daftar **lengkap** `scene/animation/`
  (27 file) dan `scene/2d/`; daftar `scene/3d/` sampai
  `spring_bone_collision_capsule_3d.cpp` (ekor alfabet s–z terpotong di
  halaman tree, jadi file sesudah itu tidak terinventarisir dari tree).
- `api.github.com/contents/scene` dan `.../scene/animation` (JSON satu
  baris raksasa, terpotong — tapi memberi ukuran file: `animation_mixer.cpp`
  ±97 KB, `animation_blend_tree.cpp` ±75 KB,
  `animation_node_state_machine.cpp` ±76 KB; ini bukan file yang bisa
  "dibaca tuntas" lewat halaman web dalam satu ronde).
- Dokumentasi resmi via search: AnimationTree, Tween, Animation (track),
  SkeletonIK3D, MovieWriter/Creating movies, particle 3D, Environment.
  Sebagian detail physics/shader datang dari ringkasan pihak ketiga di
  hasil search — ditandai sebagai klaim versi, bukan diverifikasi dari
  source.
- **Gagal 429**: Raw header `animation_player.h`, `animation_tree.h`,
  `animation_blend_tree.h`, `tween.h`, dan tree `scene/resources/` kena
  rate-limit browser dan tidak diulang. Jadi bedah ini level
  arsitektur/konsep + inventaris file, **bukan** bedah baris-per-baris C++.
  Repo sebesar ini (88 ribu commit) memang tidak tuntas dibaca manusia
  lewat GitHub web; yang diambil adalah peta sistem dan konsepnya.

## Struktur repo (peta)

Root: `core/`, `scene/`, `servers/`, `modules/`, `editor/`, `platform/`,
`drivers/`, `main/`, `doc/`, `tests/`, `thirdparty/`, `misc/`.

Pola arsitekturnya yang penting buat kita, bukan C++-nya:

1. **Node + Scene tree**: semua benda adalah node dalam pohon; scene =
   pohon yang bisa di-instance berulang (prefab). Karakter = satu scene,
   dipakai ulang persis di semua shot.
2. **Resource terpisah dari node**: `Animation`, `AnimationLibrary`,
   material, `Environment`, kurva — data bisa dishare antar scene, diganti
   tanpa menyentuh struktur node.
3. **Server abstraction**: `servers/` (rendering, physics, audio, display)
   di bawah `scene/`; node adalah "remote control" ke server. Di pipeline
   kita analognya: rig/karakter jangan pegang renderer langsung; ada
   lapisan pose/evaluasi di tengah.
4. **Modules**: physics bisa diganti (`modules/godot_physics_2d`,
   `godot_physics_3d`, `jolt_physics`), glTF, text server, dsb. Interface
   sama, backend beda — persis pola yang kita butuhkan untuk
   render-video (deterministik) vs game (real-time) dari scene yang sama.

## scene/animation — inti yang paling bisa dicuri

Isi folder: `animation_player`, `animation_mixer`, `animation_tree`,
`animation_blend_tree`, `animation_blend_space_1d/2d`,
`animation_node_state_machine`, `animation_node_extension`, `tween`,
`easing_equations`, `root_motion_view` (+ file `.compat.inc`).

### Tiga lapis: Player → Mixer → Tree

- **AnimationPlayer** menyimpan & memainkan klip dari `AnimationLibrary`.
  Blending-nya terbatas: hanya cross-fade tetap.
- **AnimationTree** tidak punya klip sendiri; ia mengonsumsi klip dari
  AnimationPlayer dan mengevaluasi graf blend/state setiap frame.
  Pelajaran: **data klip ≠ logika pemilihan klip**. Di pipeline kita,
  pisahkan `clips/` (pose/keyframe) dari `director` (state machine yang
  memilih & mencampur).
- **AnimationMixer** adalah mesin pencampur di bawah keduanya.

### Animation sebagai data track

Satu `Animation` = kumpulan track, tiap track terikat ke path node:

- `TYPE_VALUE` (properti apa pun), `TYPE_POSITION_3D/ROTATION_3D/SCALE_3D`
  (jalur cepat transform/bone), blend shape, `TYPE_BEZIER` (kurva float
  dengan handle), `TYPE_METHOD` (panggil fungsi di waktu tertentu),
  `TYPE_AUDIO` (picu stream di player, dengan start/end offset),
  `TYPE_ANIMATION` (klip di dalam klip).
- Loop: none/linear/ping-pong. Interpolasi per track (linear/cubic/diskrit).
- Konvensi klip **`RESET`**: satu keyframe pose default semua properti.
  Ini kunci determinisme blend: sejak Godot 4, hasil blend harus punya
  nilai awal yang spesifik (rest pose bone) supaya reproducible.
- **Root motion**: track akar diekstrak (`get_root_motion_position/
  rotation/scale`) lalu diterapkan ke body, bukan membiarkan mesh jalan
  menjauh dari collider-nya. Obat kaki meluncur (foot sliding) yang
  selama ini bikin jalan karakter terasa kaku/melayang.

### BlendTree & BlendSpace

Node graf: `Blend2/Blend3` (campur 2–3 input dengan nilai blend, bisa
**filter per track** — mis. badan atas saja), `OneShot` (sisipkan klip
sekali jalan di atas loop dasar), `Add2` (aditif), `TimeScale`, `Seek`,
`Transition`, `BlendSpace1D` (campur sepanjang satu sumbu, mis. kecepatan:
idle→walk→run), `BlendSpace2D` (sumbu x/y, mis. arah gerak 8 arah atau
kecepatan × tingkat takut).

### StateMachine

`AnimationNodeStateMachine`: state = node, transisi berarah dengan mode
switch **Immediate** (langsung, blend dari awal state baru), **Sync**
(langsung tapi seek ke posisi playback yang sama — untuk ganti gaya jalan
tanpa patah langkah), **At End** (tunggu klip selesai). Ini pola yang
selama ini hilang dari karakter kita: selama ini pose diganti per shot
secara manual di code, bukan state dengan aturan transisi.

### Tween

- Dibuat via `create_tween()`, diisi `tween_property / tween_interval /
  tween_callback / tween_method`; berurutan secara default,
  `parallel()` untuk bersamaan, `chain()` kembali berurutan.
- `set_loops`, `set_speed_scale`, `set_trans/set_ease` (easing Penner di
  `easing_equations.h`), `kill()` untuk interupsi — simpan referensi,
  bunuh tween lama sebelum bikin baru; dua tween di properti sama =
  yang terakhir menang.
- **Process mode**: `TWEEN_PROCESS_PHYSICS` vs `TWEEN_PROCESS_IDLE`;
  pause mode `BOUND` (ikut node pemilik) / `STOP` / `PROCESS`.
- Tween tidak untuk dipakai ulang; **`custom_step(delta)`** = majukan
  manual sebesar delta — ini pintu render deterministik: tween dievaluasi
  dengan dt tetap dari kita, bukan jam dinding.
- Tween cocok saat nilai akhir belum diketahui saat authoring;
  AnimationPlayer cocok untuk timeline tetap. Pembagian kerja yang sama
  berlaku di Three.js kita: klip karakter = track, gerakan kamera/prop
  reaktif = tween.

## IK & SkeletonModifier (scene/3d, master)

Inventaris file menunjukkan keluarga modifier yang jauh lebih kaya dari
docs stable (di mana `SkeletonIK3D` sudah deprecated):

`aim_modifier_3d`, `look_at_modifier_3d`, `ccd_ik_3d`, `fabr_ik_3d`
(FABRIK), `chain_ik_3d`, `iterate_ik_3d`, `jacobian_ik_3d`,
`spline_ik_3d`, `skeleton_ik_3d`, `spring_bone_simulator_3d` +
`spring_bone_collision_3d`, `bone_constraint_3d`,
`bone_twist_disperser_3d`, `copy_transform_modifier_3d`,
`convert_transform_modifier_3d`, `retarget_modifier_3d`,
`bone_attachment_3d`, `modifier_bone_target_3d`.

Konsepnya: modifier berjalan **sesudah** animasi, dengan `influence`
0–1 untuk mencampur hasil IK dengan pose klip. Urutan evaluasi yang bisa
kita tiru persis:

```
klip → blend/state → IK (kaki/tangan/kepala) → spring bone (ekor/rambut/kain)
     → constraint/twist → pose final
```

`SkeletonIK3D` lama: FABRIK internal, `magnet` (arah tekuk lutut/siku),
`max_iterations`, target transform; influence penuh menimpa pose klip.
Untuk karakter stylized kita, CCD/FABRIK 2–3 bone + magnet sudah cukup;
Jacobian/spline untuk rantai panjang (ekor, kain pocong, rambut wewe).

## scene/2d — garis besar

`AnimatedSprite2D`, `Sprite2D`, `Polygon2D`, `Skeleton2D` (bone 2D),
`Light2D` + `LightOccluder2D` (cahaya 2D dengan bayangan occluder),
`CanvasModulate` (tint seluruh canvas — magrib/senja sekali set),
`CanvasGroup`, `BackBufferCopy` (baca frame sebelumnya untuk distorsi/
post), `Parallax2D/Background/Layer`, `Path2D`, `Line2D`, `Camera2D`,
`CPUParticles2D`/`GPUParticles2D`, `MeshInstance2D`, `MultiMeshInstance2D`,
`RemoteTransform2D`, `Marker2D`, audio 2D, `navigation/`, `physics/`.

Yang relevan: horor chibi vertikal sebenarnya lebih dekat ke model 2D ini
daripada 3D penuh — sprite/polygon + skeleton2D + light occluder +
parallax + canvas modulate. Label teks kata-per-kata = node UI di layer
canvas terpisah dari dunia.

## scene/3d — garis besar

`MeshInstance3D`, `MultiMeshInstance3D`, `Camera3D`, `Light3D`,
`Decal`, `FogVolume`, `Label3D`, `OccluderInstance3D`, `ReflectionProbe`,
`LightmapGI/Probe`, `Path3D`, `Marker3D`, `RemoteTransform3D`,
`GPUParticles3D` + `GPUParticlesCollision3D`, `CPUParticles3D`,
`Trail3D`, skeleton/modifier di atas, audio 3D, `physics/`, `navigation/`,
`xr/`. `Marker3D` + `BoneAttachment3D` = pola menempelkan prop/kamera ke
titik rig tanpa hardcode koordinat.

## Particle

Arsitektur: node `GPUParticles2D/3D` = **Process Material**
(`ParticleProcessMaterial`: bentuk emisi point/sphere/box/ring, arah,
spread, kecepatan awal, gravitasi, kurva skala/warna sepanjang umur,
turbulence, attractor, collision, sub-emitter) + **1–4 Draw Pass**
(mesh yang digambar per partikel). `CPUParticles` = versi sederhana;
konversi GPU→CPU kehilangan multi draw pass, turbulence, sub-emitter,
trail, attractor, collision.

Pelajaran pipeline: preset partikel sebagai **data** (JSON), bukan code
per efek. Untuk render video: simulasi CPU dengan seed tetap =
deterministik & bisa di-seek; GPU hanya untuk game real-time.

## Shader & Environment

- Tipe shader: `spatial` (3D), `canvas_item` (2D/UI), `particles`,
  `sky`, `fog` (volumetric). Bahasa mirip GLSL ES 3.0; `Shader` (kode)
  terpisah dari `ShaderMaterial` (nilai uniform per instance).
- Render mode berguna: `unshaded`, `blend_add`, `light_only`,
  `diffuse_toon/specular_toon`, `cull_disabled`, depth draw.
- Post-processing 3D lewat resource `Environment` di `WorldEnvironment`:
  urutan DOF → auto exposure → glow → tonemap (Linear/Reinhardt/Filmic/
  ACES/AgX) → adjustment (brightness/contrast/saturation). Plus fog
  depth/height, volumetric fog + `FogVolume`, SSAO/SSIL/SSR, SDFGI
  (hanya Forward+), glow HDR threshold.
- Post custom: `SubViewport` + shader canvas_item fullscreen, atau
  `CompositorEffect` (pass render custom, lanjutan).
- 2D: shader canvas_item untuk outline, dissolve, palette swap;
  `BackBufferCopy` untuk efek yang membaca layar di belakang sprite.

## Physics — garis besar

- Tipe body (2D & 3D simetris): `StaticBody`, `AnimatableBody` (platform/
  pintu bergerak yang mendorong), `RigidBody` (disimulasi; gerakkan via
  gaya/impuls, jangan set posisi), `CharacterBody` (kinematik
  `move_and_slide`), `Area` (deteksi overlap/trigger, bisa override
  gravitasi), `SoftBody3D`. Semua butuh `CollisionShape` anak.
- **Layer vs mask** (32 layer): layer = "saya ada di mana", mask = "saya
  memindai apa"; interaksi hanya jika layer lawan ada di mask saya.
  Bug nomor satu pemula — dan pola penamaan layer yang wajib ditiru.
- Joint: pin, hinge, slider, cone-twist, generic 6DOF. Raycast node +
  query direct space state untuk line-of-sight.
- Backend: `godot_physics_2d/3d` bawaan; `modules/jolt_physics`
  (integrasi Jolt) — menurut ringkasan pihak ketiga di search, Jolt jadi
  default proyek 3D baru sejak 4.6; API sama tapi perilaku joint/margin/
  raycast beda. Klaim versi ini tidak diverifikasi dari source ronde ini.
- Physics interpolation: tick physics rendah tetap mulus visual.
  Untuk film, yang kita curi bukan solver-nya tapi disiplinnya:
  **fixed timestep + interpolasi**, bukan dt acak per frame.

## Movie Maker — render deterministik resmi

Ini temuan paling langsung berguna untuk pipeline video kita:

- Godot bisa merekam **non-real-time/offline**: `--write-movie <path>`
  (+ `--fixed-fps 30`) memaksa `delta` yang dilaporkan ke `_process`
  **identik tiap frame** berapa pun lama render frame itu. Output selalu
  frame pacing sempurna, tanpa dropped frame, di hardware selemah apa pun
  — persis masalah VM CPU-only kita.
- Writer bawaan: AVI MJPEG + audio uncompressed, PNG sequence + WAV
  (docs lebih baru menyebut juga OGV Theora/Vorbis). Audio dikunci
  lockstep: tepat `mix_rate/fps` sample per frame, jadi narator tidak
  geser.
- Render di fps lebih tinggi dari target lalu downsample = motion blur
  berkualitas + efek temporal (TAA, SDFGI, volumetric fog) konvergen.
- Resolusi output = viewport; bisa di atas resolusi layar.
- Jebakan yang disebut docs/praktik: `Time.get_ticks_msec()` adalah jam
  dinding dan **tidak** ikut film time; semua yang digerakkan `delta`
  (tween, AnimationPlayer, timer) ikut film time. Di pipeline kita:
  larang `performance.now()`/jam dinding di scene; satu-satunya jam =
  indeks frame × dt tetap.

## Konsep yang dicuri untuk pipeline kita

### 1. State machine karakter (obat kaku nomor satu)
Data-driven, bukan if-else berserakan:
`{state, clip, loop, speed}` + transisi
`{from, to, condition, switchMode: immediate|sync|atEnd, crossfade}`.
Contoh horor: `idle_takut → jalan_pelan → jalan_mundur → lari → jatuh`,
`sync` saat ganti gaya jalan supaya langkah tidak patah, `atEnd` untuk
bangun dari jatuh. Contoh meme kucing: `diam → angkat_obeng → bongkar →
kesetrum (OneShot) → diam`, karakter yang sama persis karena rig & klip
satu sumber.

### 2. Blend tree berlapis
- BlendSpace1D dari kecepatan + BlendSpace2D (kecepatan × takut) untuk
  lokomosi; badan atas di-Blend2 dengan filter track (tangan pegang
  senter/obeng tetap, kaki jalan).
- OneShot untuk kedip, kaget, pukul, jump-scare pose — disisipkan di atas
  loop dasar tanpa memutusnya.
- Aditif untuk napas, gemetar, goyang kepala pocong; TimeScale untuk
  slow-motion sebelum scare.
- Wajib pose `RESET`/rest sebagai nilai awal blend (determinisme).

### 3. IK + spring sebagai lapisan akhir
Kaki menapak tanah miring/tangga, tangan meraih prop (baut AC, kentongan,
gagang pintu), kepala `look_at` hantu/kamera, spline-IK ekor kucing &
kain pocong & rambut wewe, spring bone telinga/ekor/antena/kain dengan
collision sederhana, twist disperser supaya lengan memutar tidak
"permen karet". Semua dengan `influence` yang bisa di-tween masuk/keluar.

### 4. Tween director deterministik
DSL timeline: urutan/paralel/interval/callback, easing Penner, kepemilikan
properti (tween baru membunuh tween lama di properti sama), pause ikut
shot, dan evaluasi `custom_step(dtTetap)`. Kamera, label kuning meme,
teks kata-per-kata, dan prop reaktif lewat sini; klip karakter lewat track.

### 5. Track cue untuk narator & SFX
Method/audio track sebagai cue sheet terindeks frame: kata narator,
subtitle, footstep, kentongan, sting jump-scare. Jebakan seek mundur:
event harus dievaluasi dari indeks frame (state diturunkan), bukan
"ditembakkan sekali lalu hilang", supaya render ulang/seek tetap sama.

### 6. Particle preset sebagai data
Satu format preset (emisi, kurva umur, sub-emitter, trail) untuk debu
horor, kabut lantai, kunang-kunang, percik kesetrum, daun jatuh, asap
knalpot meme. Simulasi CPU seeded untuk video; GPU hanya bila game.

### 7. Shader horor & chibi
Fog depth+height, vignette/grain/chromatic-aberration fullscreen,
dissolve hantu, glow mata, `light_only` + occluder untuk senter 2D,
canvas-modulate magrib, outline + toon untuk chibi, decal noda/darah,
stencil x-ray (hantu terlihat samar di balik dinding — fitur master
baru, verifikasi sebelum janji). Satu preset `Environment` per genre:
horor desa / chibi terang / meme, disimpan sebagai resource.

### 8. Komposisi scene/prefab
Rig karakter = prefab; varian = resource (warna, label, prop via
BoneAttachment/Marker). Shot = instance prefab + state awal + tween
kamera. Ini menjawab keluhan meme kucing: karakter sama persis, tempat &
kamera berganti per shot mengikuti cerita.

### 9. Physics seperlunya
Layer/mask bernama (`dunia, karakter, prop, trigger_scare, kamera`),
Area trigger jump-scare, raycast line-of-sight hantu, rigid prop jatuh
(debris, donat, baut). Untuk film jangan simulasi penuh kalau pose
terauthoring lebih terbaca; physics untuk yang memang harus jatuh/
bertumbukan, dengan fixed tick + seed.

### 10. Checklist render deterministik (ala Movie Maker)
dt tetap dari indeks frame; RNG seeded per sistem; tanpa jam dinding;
pose awal/rest eksplisit; urutan evaluasi tetap
(klip→blend→IK→spring→particle→shader); event dari indeks frame; audio
dihitung per sample frame; hash frame untuk verifikasi render ulang sama.

## Ide video/game baru dari bedah ini

1. **Horor chibi "Jangan Jawab Kentongan"** — state machine pocong
   (diam→lompat pelan→lompat cepat via BlendSpace kecepatan), kepala
   look_at kamera, OneShot scare; teks kata-per-kata dari cue track.
2. **Meme kucing bongkar AC versi benar** — satu rig, IK tangan ke baut,
   spring ekor, OneShot kesetrum + particle percik sub-emitter, label
   kuning dari tween director; shot berganti, karakter tidak.
3. **Game "Kentongan Terakhir" playable** — CharacterBody + Area trigger,
   hantu dengan raycast line-of-sight, senter Light2D/occluder versi 3D.
4. **Game kucing pisang physics puzzle** — rigid prop, joint hinge,
   layer/mask rapi; trailer-nya dirender gaya Movie Maker dari scene sama.
5. **Horor senter 2D** — full canvas_item: Light2D + occluder + dissolve
   hantu + BackBufferCopy distorsi; murah render, seram terbaca.
6. **"Lift Terakhir" director's cut** — environment preset (fog volumetrik
   tipis, glow lampu lift, tonemap AgX), root-motion jalan, IK tangan ke
   tombol lift.
7. **Operasi Donat: physics edition** — donat rigid + joint, particle
   gula sub-emitter, state machine musuh BlendSpace2D.

## Jebakan lisensi

- Kode Godot sendiri MIT: boleh pakai/modifikasi/komersial tanpa royalti,
  **syaratnya** pemberitahuan copyright + teks lisensi ikut di salinan/
  bagian substansial. Meniru **konsep/API** (state machine, blend tree)
  bukan menyalin kode; kalau suatu hari menyalin potongan C++/shader dari
  repo, sertakan atribusi MIT-nya.
- `COPYRIGHT.txt` membuktikan repo **tidak** seragam MIT: logo
  `misc/logo/*` CC-BY-4.0, font OFL-1.1, sertifikat Mozilla MPL-2.0,
  potongan Apache-2.0/BSD-3/Zlib/BSL-1.0/FTL/HarfBuzz/Unicode, easing
  Penner, shader SSAO Intel, FXAA NVIDIA BSD+Expat, dsb. Ambil file dari
  `thirdparty/` = wajib cek barisnya di COPYRIGHT.txt.
- Dokumentasi repo terpisah: CC BY 3.0 kecuali folder `classes/` (MIT).
  Demo & Asset Store punya lisensi masing-masing per aset — bukan ikut MIT
  engine. Jangan pakai logo/nama Godot seolah produk resmi.
- Ekspor konsol di README bukan berarti gratis/terbuka penuh; jalur konsol
  umumnya lewat pihak ketiga/SDK tertutup. Web export = WASM — pengguna
  sudah menolak WASM, jadi jalur itu tertutup untuk karya kita kecuali
  persetujuan eksplisit baru.

## Nilai

**9/10 untuk pipeline kita.** Sistem animasinya (Player/Mixer/Tree/
BlendSpace/StateMachine/Tween/IK modifier) adalah cetak biru paling
lengkap dan paling relevan yang sudah kita bedah untuk menyembuhkan
karakter kaku, dan Movie Maker memvalidasi persis pendekatan render
deterministik dt-tetap yang kita butuhkan di VM CPU-only. Kurang satu poin:
implementasinya C++ raksasa di editor GUI — tidak ada yang bisa di-copy
langsung ke Three.js; semua harus ditulis ulang sebagai konsep, dan
particle GPU-nya tidak deterministik untuk kebutuhan film kita.
