# Bedah Repo GitHub: ComfyUI (comfyanonymous/ComfyUI → Comfy-Org/ComfyUI)

Tanggal bedah: 2026-12-21 (WIB). Metode: hanya `browser.open` / `browser.search`
halaman GitHub, tautan Raw, dan percobaan `api.github.com/contents`.
**Tidak ada instal, clone, menjalankan script, atau WASM.**

## 1. Identitas repo

| Hal | Nilai terbaca |
|---|---|
| Nama diminta | `comfyanonymous/ComfyUI` |
| Nama kanonis sekarang | `Comfy-Org/ComfyUI` (URL lama redirect ke sini; repo dipindah dari akun pribadi comfyanonymous ke organisasi Comfy-Org, diumumkan akhir Des 2025 / berlaku Jan 2026 menurut hasil pencarian) |
| Deskripsi | "The most powerful and modular diffusion model GUI, api and backend with a graph/nodes interface. The fastest local inference engine in the world." |
| Bintang | **152.287** (halaman repo, crawl 2026-12-21 13:10 UTC); pencarian sesaat sebelumnya 152.277 — naik real-time |
| Fork / watcher | 18.370 fork, 895 watcher |
| Branch default | `master` (bukan `main`) |
| Commit saat dibaca | `1d52500c4fc7e10521c0dca67363dacf8f90a913`, total 6.597 commit |
| Rilis / tag | 170 releases, 245 tags |
| Dibuat | 2023-01-17 |
| Lisensi | **GNU GPL v3.0 (GPL-3.0)** |
| Bahasa/topik | Python, PyTorch; topik ai, comfy, comfyui, python, pytorch, stable-diffusion |
| Frontend | **Bukan di repo ini** — repo terpisah `Comfy-Org/ComfyUI_frontend`, dikirim sebagai paket pip `comfyui-frontend-package` yang disajikan server |

Inti ComfyUI bukan "aplikasi gambar" melainkan **mesin eksekusi graf node**:
server Python (aiohttp) + antrean + executor DAG + registry node + manajemen
memori model. Gambar/video/audio/3D hanyalah jenis node yang kebetulan
dipasang. Inilah yang paling bisa dicuri untuk pipeline kita, bukan model
difusinya (kita CPU-only tanpa GPU, model difusi lokal tidak realistis).

## 2. README (dibaca penuh, 211 baris Raw)

- Klaim utama: node graph visual untuk image/video/audio/3D/text tanpa kode;
  kontrol penuh tiap model/parameter/output.
- Model native yang disebut (representatif, berubah cepat): SD1.5, SDXL,
  SD3.5, Flux.1/2, Qwen Image, Z-Image, dll; video Wan 2.1/2.2, LTX-Video,
  HunyuanVideo, CogVideoX, Mochi; audio ACE-Step, Stable Audio; 3D
  Hunyuan3D, SAM, Depth Anything; teks Gemma/Qwen.
- Efisiensi: antrean asinkron, **partial graph re-execution** (hanya node
  berubah + hilirnya yang jalan lagi), manajemen VRAM/RAM pintar, model
  offloading, model terkuantisasi; klaim jalan di 4GB VRAM + 8GB RAM dengan
  asynchronous weight streaming.
- Subgraph yang bisa dipakai ulang, workflow template, App Mode (graf rumit
  diekspos jadi UI sederhana), API lokal.
- **Workflow disimpan sebagai JSON; file hasil (gambar/video/audio/3D) bisa
  di-drag balik ke canvas untuk memulihkan workflow + seed pembuatnya**
  (metadata tertanam di file output).
- Offline: core tidak mengunduh apa pun kecuali diminta; `--offline`
  mematikan Partner/API nodes berbayar, `--disable-partner-nodes` hanya
  mematikan node API.
- Partner nodes = akses model closed-source berbayar (Nano Banana, Seedance,
  Hunyuan3D, dst) dari dalam graf — ini jalur uang, bukan gratis.
- Instal manual (tidak kita lakukan): Python 3.12–3.14, torch ≥2.7,
  checkpoint di `models/checkpoints`, VAE di `models/vae`.
- Troubleshooting resmi yang jujur: hapus node/model GGUF (format native
  convrot int8/w6a8 >2× lebih cepat), coba `--disable-all-custom-nodes`,
  dan "semua flag performa dari internet justru memperlambat".

## 3. Lisensi + jebakannya

File `LICENSE` dibaca langsung (awal–tengah; teks GPL-3.0 standar 29 Jun 2007):

- **GPL-3.0 copyleft**: boleh pakai, ubah, jual; kalau mendistribusikan
  program (atau versi ubahannya) wajib menyertakan source Corresponding
  Source di bawah GPL yang sama, tandai perubahan, sertakan lisensi.
- Mere interaction lewat jaringan **bukan** conveying (itu AGPL, bukan GPL).
  Jadi menjalankan ComfyUI sebagai backend internal/SaaS tanpa membagikan
  programnya umumnya tidak memicu kewajiban source; membundel/menjual
  produk berisi ComfyUI memicu.
- **Output tidak otomatis kena GPL**: §2 LICENSE sendiri — output hanya
  covered work bila isinya sendiri merupakan covered work. Gambar/video
  hasil generate bukan turunan kode program.
- Jebakan 1 — **tiga rantai lisensi terpisah**: (a) program GPL-3.0,
  (b) **bobot model** lisensinya sendiri-sendiri, (c) custom node lisensi
  penulisnya. Contoh terbaca: Flux.1 schnell Apache-2.0 (bebas komersial),
  Flux.1 dev non-komersial untuk bobotnya, SD3.5 Stability Community
  License gratis hanya di bawah US$1 juta revenue/tahun, SD1.5/SDXL
  OpenRAIL (bebas dengan batasan penggunaan). "Programnya gratis" ≠
  "semua model + outputnya bebas dijual".
- Jebakan 2 — **Partner/API nodes berbayar + cloud**: node di graf yang
  sama bisa diam-diam memanggil API berbayar/berkredit. Untuk kita:
  `--offline` adalah pagar; tanpa itu workflow orang bisa menghabiskan
  kredit.
- Jebakan 3 — **custom node = kode Python arbitrer** di proses yang sama,
  tanpa sandbox/izin/tanda tangan; `prestartup_script.py` jalan sebelum
  node dimuat, `__init__.py` dieksekusi penuh saat import, Manager bisa
  `pip install` requirements. Riwayat insiden terbaca (node pack jahat
  RAT/cryptominer via registry, 2026). Ini persis kekhawatiran pengguna
  soal instal sembarangan: **jangan pernah instal custom node / Manager
  tanpa persetujuan eksplisit per paket**, dan jangan expose server ke
  jaringan (`--listen` 0.0.0.0 tanpa auth = backdoor bila ada node
  terminal/file-manager).
- Jebakan 4 — menyalin kode ComfyUI ke skill/produk kita yang dibagikan
  (mis. repo skill GitHub pengguna) akan menarik GPL ke karya turunan itu.
  **Ambil konsep/API-nya, tulis ulang sendiri** — jangan tempel kode.

## 4. Struktur folder (root terbaca penuh dari halaman repo)

```
.ci/ .github/ alembic_db/ api_server/ app/ blueprints/ comfy/ comfy_api/
comfy_api_nodes/ comfy_config/ comfy_execution/ comfy_extras/ custom_nodes/
docs/ input/ middleware/ models/ output/ script_examples/ tests-unit/ tests/
utils/
AGENTS.md CODEOWNERS CONTRIBUTING.md LICENSE QUANTIZATION.md README.md
SECURITY.md agent_requirements.txt alembic.ini comfyui_version.py
cuda_malloc.py default_workflow.json execution.py extra_model_paths.yaml.example
folder_paths.py hook_breaker_ac10a0.py latent_preview.py main.py
manager_requirements.txt node_helpers.py nodes.py openapi.yaml protocol.py
pyproject.toml pytest.ini requirements.txt server.py
```

Peran garis besar (dari README + hasil pencarian terverifikasi silang):
- `main.py` entrypoint; `server.py` transport HTTP/WS; `execution.py`
  antrean+executor; `nodes.py` registry + node inti; `folder_paths.py`
  peta folder model/input/output/user.
- `comfy/` runtime model (sampler, model_management, model_patcher,
  deteksi arsitektur dari state_dict, ldm, dll).
- `comfy_execution/` graph/caching/validation/progress terpisah dari
  `execution.py` (refactor baru).
- `comfy_extras/` ±130 file `nodes_*.py` node bawaan tambahan (audio,
  video, 3D, merging, sampler lanjutan); `comfy_api_nodes/` node API
  berbayar; `comfy_api/` API node V3 berversi.
- `custom_nodes/` tempat plugin pihak ketiga; `blueprints/` template
  subgraph; `script_examples/` contoh memanggil API dari script;
  `default_workflow.json` graf bawaan; `openapi.yaml` kontrak API publik;
  `tests-unit/` + `tests/` pytest.

## 5. File inti

### 5.1 `main.py` (Raw dibaca baris 0–553 dari 1365; sisanya terpotong 429)
- Urutan startup sangat disengaja: parse args (`comfy.options` →
  `comfy.cli_args`) **sebelum** import torch; set env telemetry-off
  (`HF_HUB_DISABLE_TELEMETRY=1`, `DO_NOT_TRACK=1`), pilihan device CUDA/
  ROCm/Ascend, `--deterministic` → `CUBLAS_WORKSPACE_CONFIG=:4096:8`.
- `apply_custom_paths()`: `extra_model_paths.yaml`, `--base-directory`,
  `--models-directory`, `--input/output/user-directory`.
- `execute_prestartup_script()`: menjalankan `prestartup_script.py` tiap
  custom node (dengan cek governance/whitelist) **sebelum** server hidup —
  permukaan serangan + alasan urutan import dijaga ketat; ada peringatan
  eksplisit bila torch terlanjur ter-import.
- Lalu import `execution`, `server`, `nodes`, `comfy.model_management`,
  buat `PromptServer` + `PromptQueue`, thread daemon `prompt_worker`
  menguras antrean, hook progress menyiarkan ke klien. GC + `soft_empty_cache`
  berkala (±10 dtk), unload model antar-prompt sesuai flag antrean.

### 5.2 `server.py` (tidak terbaca Raw karena 429; dari docs resmi + pencarian)
- aiohttp `PromptServer`, middleware CORS/origin-only/cache/compress/CSP.
- Rute inti: `POST /prompt` (validasi+antre, balas `prompt_id`, `number`,
  `node_errors`), `GET /prompt`, `GET/POST /queue`, `POST /interrupt`,
  `POST /free` (unload model/bebaskan memori), `GET/POST /history[/{id}]`,
  `GET /object_info[/{node_class}]` (skema semua node terdaftar),
  `POST /upload/image|mask`, `GET /view`, `/view_metadata/{folder}`,
  `/system_stats`, `/models[/{folder}]`, `/embeddings`, `/extensions`,
  `/features`, `/default_workflow`, `/api/jobs...`; semua rute non-statis
  juga diduplikasi di bawah prefix `/api`.
- `GET /ws?clientId=...` WebSocket: frame JSON `{type,data}` (status,
  progress, executing, executed, error) + frame biner preview (4 byte
  pertama = `BinaryEventTypes` di `protocol.py`).
- Data sensitif (`auth_token_comfy_org`, `api_key_comfy_org`) dipisah dari
  item antrean yang terlihat klien, disuntikkan lagi hanya di worker.

### 5.3 `nodes.py` + custom node API
- Registry global `NODE_CLASS_MAPPINGS` (class_type → kelas Python) +
  `NODE_DISPLAY_NAME_MAPPINGS`. Node inti: `CheckpointLoaderSimple`,
  `CLIPTextEncode`, `EmptyLatentImage`, `KSampler`/`KSamplerAdvanced`
  (via `common_ksampler`), `VAEDecode/Encode`, `SaveImage`/`PreviewImage`,
  `LoadImage`, `ImageScale`, `ConditioningCombine/Average/Concat/SetArea`,
  LoRA/ControlNet loader, dll.
- Kontrak node V1 (klasik): kelas Python dengan
  `INPUT_TYPES()` classmethod → dict `required`/`optional`/`hidden`
  (tipe: `MODEL/CLIP/VAE/LATENT/IMAGE/MASK/CONDITIONING/INT/FLOAT/STRING/
  BOOLEAN`/combo list, plus default/min/max/step/tooltip, `lazy`),
  `RETURN_TYPES` (+`RETURN_NAMES`), `FUNCTION` nama method,
  `CATEGORY`, `OUTPUT_NODE=True` untuk node ujung (Save*),
  `IS_CHANGED()` fingerprint cache (balik `float("NaN")` = jangan pernah
  cache), `VALIDATE_INPUTS()`, `check_lazy_status()` untuk input lazy,
  `INPUT_IS_LIST`/`OUTPUT_IS_LIST` untuk pemetaan list.
- Hidden input: `prompt`, `extra_pnginfo`, `unique_id` disuntikkan
  executor — dipakai SaveImage menanam metadata workflow.
- `init_extra_nodes()`: muat `comfy_extras` → `comfy_api_nodes` →
  `custom_nodes` eksternal via `load_custom_node()` (importlib
  `exec_module`); nama yang bentrok node inti diabaikan (`ignore` set),
  jadi plugin tidak bisa menimpa `KSampler` lewat mapping (tapi tetap
  bisa lewat cara lain — bukan batas keamanan).
- V3 (baru, `comfy_api`): node mewarisi `io.ComfyNode`, `define_schema()`
  mengembalikan `Schema` (input/output sebagai objek), method selalu
  classmethod `execute`, registrasi via `comfy_entrypoint()` →
  `ComfyExtension.get_node_list()`, hasil `io.NodeOutput(...)` bisa
  membawa `ui` dan `expand` (subgraf ephemeral). `IS_CHANGED` →
  `fingerprint_inputs`, `VALIDATE_INPUTS` → `validate_inputs`.
  Catatan jujur dari audit terbaca: `comfy_api.latest` masih
  `STABLE=False`; fitur baru hanya masuk V3, tapi V1 tetap yang paling
  kompatibel. Pelajaran: **versi-kan API node kita sejak awal**
  (`latest` vs nomor versi) supaya workflow lama tidak pecah.

### 5.4 `execution.py` + `comfy_execution/`
- `validate_prompt()`: cari node `OUTPUT_NODE` (atau
  `partial_execution_targets`), validasi rekursif semua dependensi hulu
  (tipe link cocok, min/max, anggota combo, `VALIDATE_INPUTS`), deteksi
  siklus. Node yang tidak terhubung ke output = dead code, tidak jalan.
- `PromptQueue`: heap prioritas thread-safe; `PromptExecutor.execute_async`
  membungkus `torch.inference_mode`, membangun `DynamicPrompt`
  (lapisan original+ephemeral+override) dan `ExecutionList` (dissolve
  topologis: node siap bila dependensi link-nya beres; input lazy
  dilewati sampai `check_lazy_status` memintanya → status PENDING).
- **Cache tanda-tangan input** (`CacheKeySetInputSignature`): kunci =
  class_type + nilai `IS_CHANGED`/`fingerprint_inputs` + konstanta stabil
  + tanda-tangan leluhur. Akibatnya graf yang sama dijalankan dua kali =
  nol eksekusi; ubah node terakhir = hanya node itu + hilirnya jalan.
  Mode: `CLASSIC` (default), `LRU` (`--cache-lru N`), `NONE`,
  `RAM_PRESSURE` (`--cache-ram GB` headroom, eviksi sadar ukuran).
  Cache objek terpisah (`CacheKeySetID`) memakai ulang instance node.
- Node boleh async, boleh mengembalikan tuple / dict
  `{result, ui, expand}` / `NodeOutput`; `expand` menyuntikkan subgraf
  ephemeral yang dijadwalkan ulang (graph expansion), `ExecutionBlocker`
  memutus cabang. Progress + preview latent disiarkan via WebSocket;
  interrupt kooperatif lewat flag di model_management.

### 5.5 `comfy/model_management.py` (garis besar)
- `VRAMState`: `DISABLED` (CPU murni) / `NO_VRAM` / `LOW_VRAM` /
  `NORMAL_VRAM` / `HIGH_VRAM` / `SHARED` (unified memory), dipilih dari
  flag (`--cpu`, `--novram`, `--lowvram`, `--normalvram`, `--highvram`,
  `--gpu-only`, `--reserve-vram`) + deteksi hardware.
- `ModelPatcher` membungkus model: load_device vs offload_device, patch
  bobot (LoRA) on-the-fly, load parsial per-blok di low-VRAM,
  `load_models_gpu(models, memory_required=...)` mengevakuasi model lain
  bila ruang kurang, `unload_all_models()`, `soft_empty_cache()`,
  async offload multi-stream + pinned memory, DynamicVRAM via paket
  eksternal `comfy_aimdo`.
- Pilihan dtype/attention backend (fp16/bf16/fp8, xformers/Sage/Flash/
  PyTorch SDPA) diputuskan di sini dari flag + kemampuan device.
- Untuk kita yang CPU-only: pola yang dicuri bukan offload GPU-nya,
  melainkan **anggaran memori eksplisit per tahap + eviksi LRU/RAM-pressure
  + unload antar-job** — persis kebutuhan render Three.js CPU 8GB RAM.

### 5.6 Format workflow JSON (dua format, satu graf)
- **UI format** (yang disimpan frontend / template / tertanam di file):
  objek `{version, nodes[], links[], groups[], extra/config/state}`;
  node `{id,type,pos,size,order,mode,inputs,outputs,widgets_values[]}`
  (nilai widget **berdasarkan posisi**); link = baris
  `[link_id, origin_node, origin_slot, target_node, target_slot, type]`
  di tabel `links`, dirujuk id-nya dari kedua node. Skema 0.4 lama,
  1.0 baru (ada daftar `models` berisi nama/URL/hash kebutuhan).
- **API format** (yang dieksekusi server, `POST /prompt`): objek berkunci
  id node → `{class_type, inputs:{nama: nilai | ["id_hulu", slot_output]},
  _meta:{title}}`. Tanpa metadata UI. Konversi UI→API butuh urutan input
  dari `/object_info` (`input_order`) untuk menamai `widgets_values`.
- **Metadata tertanam di output**: Save* menulis `prompt` (API format) +
  `workflow` (UI format) + `extra_pnginfo` ke PNG `tEXt`, WebP EXIF,
  MP4 container tags, safetensors. `--disable-metadata` mematikannya.
  Workflow **tidak** menyertakan file model/custom node yang dibutuhkan —
  hanya merujuk nama file + class_type; portabilitas rapuh di titik itu.

## 6. Yang bisa dicuri untuk pipeline kita

Prinsip umum: bangun **mesin graf node kecil milik kita sendiri** (tulis
ulang, bukan salin kode GPL) untuk produksi video CPU deterministik.
Node = tahap produksi; graf JSON = resep film; cache tanda-tangan =
render ulang hanya yang berubah. Ini menyatukan semua format kita:

1. **Graf resep film (API-format ala ComfyUI)**: satu JSON per film,
   kunci id node → `{class_type, inputs}`. Node kita misalnya:
   `NaskahNarator`, `TTS`, `SubtitleKataPerKata`, `SceneThreeJS`,
   `KarakterChibi`, `KameraShot`, `LabelKuning`, `MusikSintesis`,
   `SFX`, `KompositVertikal`, `EncodeMP4Kompatibel`, `GridFrameQA`.
   Ganti satu dialog → hanya TTS+subtitle+encode yang jalan lagi;
   scene Three.js mahal tidak dirender ulang. Ini obat langsung render
   CPU lambat (2,7 dtk/frame) dan revisi berulang.
2. **Cache tanda-tangan input + IS_CHANGED**: kunci node = hash
   (class_type + parameter + hash file aset + tanda-tangan hulu).
   `IS_CHANGED` untuk node yang membaca file luar (hash isi file, bukan
   mtime); `NaN`/selalu-jalan hanya untuk node yang memang tak
   deterministik. Mode cache RAM-pressure untuk VM 8GB: eviksi frame
   intermediate besar lebih dulu. Partial execution target: render
   hanya sampai node `GridFrameQA` untuk cek visual sebelum encode penuh.
3. **Dua format JSON**: format "resep" (API, untuk mesin) vs format
   "papan" (UI: posisi node, catatan, warna shot) untuk dibaca manusia/
   pengguna. Plus **tanam resep ke MP4** (metadata tags: JSON graf +
   seed + versi skill) — file film bisa di-drag balik jadi resep;
   bukti reproduksibilitas untuk audit, bukan klaim.
4. **Kontrak node bertipe + `/object_info`**: tiap node deklarasikan
   INPUT_TYPES/RETURN_TYPES (tipe kita: `NASKAH, AUDIO, SUBTITLE,
   FRAME_SEQ, SCENE, KARAKTER, LABEL, VIDEO`), validasi graf sebelum
   render (tipe link, rentang, siklus, node output wajib ada) — gagal
   cepat di detik ke-0, bukan setelah render 30 menit. Registry
   `NODE_CLASS_MAPPINGS` + display name terpisah; id node stabil selamanya
   (ganti id = workflow lama pecah).
5. **Subgraph/blueprint + App Mode**: subgraph siap pakai
   `HororChibiVertikal`, `MemeKucingPisang`, `MotionTypography`,
   `IklanHook3Detik`, `ClippingVertikal`, `LabelKuningNamaAksiDialog`,
   `SubtitleKataPerKataBesar`, `MusikHororSintesis`. App Mode = expose
   hanya knob yang pengguna peduli (durasi, hantu, seed, gaya label)
   di atas graf rumit. Blueprint = template episode baru tinggal isi.
6. **Lazy input + expand + blocker**: cabang jump-scare / ending alternatif
   hanya dievaluasi bila dipilih (`check_lazy_status`); node
   `ShotList` meng-`expand` jadi subgraf per shot saat runtime (jumlah
   shot dari naskah, bukan ditulis tangan); `ExecutionBlocker` untuk
   mematikan cabang B-roll tanpa menghapusnya.
7. **Antrean + progress + interrupt + history**: `PromptQueue` prioritas,
   WebSocket progress per node, preview frame biner saat render (grid
   frame sementara yang pengguna sukai saat menunggu), `/interrupt`
   kooperatif, history berisi output+ui per node untuk laporan jujur.
   Sensitive-data slot: kunci API/TTS tidak ikut bocor ke log/antrean.
8. **Deterministik CPU**: seed eksplisit per node (noise digambar di CPU
   ala `prepare_noise` supaya stabil antar-mesin), catat yang tidak ada
   di JSON (hash aset, versi kode/skill, flag) sebagai "receipt" di
   samping MP4. Sadari batasnya: deterministik penuh hanya dalam satu
   stack; di pipeline kita (Three.js software render + TTS) seed +
   versi terkunci cukup untuk reproduksi persis di VM yang sama.
9. **Manajemen memori ala model_management**: anggaran RAM per node,
   eviksi intermediate, unload aset antar-job, `--cpu` sebagai mode
   kelas-satu bukan fallback malu-malu. Tiled decode → tile render
   untuk frame besar.
10. **Keamanan plugin**: custom node kita sendiri pun harus whitelist +
    baca penuh sebelum jalan; tidak ada `prestartup_script` pihak ketiga,
    tidak ada pip-install otomatis, server tidak diekspos. Hook-breaker
    bukan batas keamanan — jangan pura-pura sandbox.

Pemetaan per format:
- **Horor chibi vertikal**: subgraph shot (desa padat, kamera sinematik,
  teks kata-per-kata) + cache scene; ganti narasi tidak render ulang desa.
- **Meme kucing pisang**: node `KarakterSamaPersis` sebagai aset
  ter-hash yang dipakai semua shot (konsistensi karakter = satu node
  hulu, bukan gambar ulang per shot); label kuning = node overlay
  terpisah yang bisa di-cache/dimatikan.
- **Motion typography / iklan**: graf kata→animasi→beat musik; expand
  per kata; partial target untuk preview hook 3 detik saja.
- **Clipping**: node deteksi momen → expand subgraf per klip →
  subtitle+label+encode vertikal; cache transkrip per video sumber.
- **Subtitle kata-per-kata**: node timing dari TTS/alignment, output
  bertipe `SUBTITLE` dipakai chibi + clipping + iklan sekaligus.
- **Musik sintesis**: node komposer seed-able (tempo, tangga nada,
  intensitas horor) — ganti seed = variasi, cache per parameter.

## 7. Ide video baru yang lahir dari repo ini

1. **"Film yang Bisa Di-Drag Balik"** — horor chibi 60 dtk; di akhir,
   MP4-nya di-drag ke canvas dan graf resepnya muncul, satu node
   `Hantu` diganti, render ulang hanya 5 detik terakhir. Meta, membuktikan
   pipeline, sekaligus konten.
2. **Satu Graf, Tiga Ending** — pocong chibi dengan lazy branch: penonton
   pilih ending di komentar, episode berikutnya hanya render cabang itu;
   label kuning menampilkan node mana yang sedang jalan.
3. **Kucing Pisang: Bongkar AC Versi Node** — tiap shot label kuning
   berbentuk kotak node ("LoadKarakter → KameraDapur → LabelKuning");
   komedi visual dari graf yang makin kusut saat AC meledak.
4. **Motion Typography "WORKFLOW"** — kata-kata menyambung jadi kabel
   node yang menyala mengikuti beat; tiap kata adalah node yang
   ter-cache, refrain kedua muncul instan (joke visual soal cache).
5. **Iklan 15 dtk "Render Ulang Cuma yang Berubah"** — before/after
   revisi dialog: jam render 30 menit vs 40 detik, untuk jasa editing/
   clipping.
6. **Clipping dari Satu Video Jadi 5 Klip** — expand subgraf per momen
   lucu, subtitle kata-per-kata + label kuning otomatis; seri cuan
   clipping yang produksinya terlihat sistematis.
7. **Seed Hunting Horor** — scene desa sama, 8 seed berbeda jadi 8
   varian hantu dalam satu video vertikal; penonton vote seed
   terseram untuk film penuh.

## 8. Cakupan jujur (penuh / terpotong / 429)

- **Penuh terbaca**: halaman repo (bintang/lisensi/branch/root files/
  README tampil), `README.md` Raw 211/211 baris, `LICENSE` baris
  0–467 dari 1227 (preamble + §0–§6 awal; sisanya teks GPL-3.0 standar,
  tidak dibaca sampai ekor), `main.py` baris 0–553 dari 1365.
- **403**: `api.github.com/repos/Comfy-Org/ComfyUI/contents/comfy`
  ditolak 403 pada percobaan pertama; tidak diulang. Listing folder
  dalam (`comfy/`, `comfy_extras/`, dll) karena itu **tidak** terverifikasi
  file-per-file; peran folder disimpulkan dari root listing + README +
  pencarian.
- **429**: setelah tiga Raw pertama, `browser.open` kena rate-limit 429
  berulang (termasuk `line_start` lanjutan `main.py`, tree `comfy/`,
  `execution.py`, `default_workflow.json`). File `server.py`, `nodes.py`,
  `execution.py`, `comfy/model_management.py`, `default_workflow.json`
  **tidak terbaca langsung baris-per-baris** dalam sesi ini; isinya
  direkonstruksi dari hasil `browser.search` (docs resmi docs.comfy.org,
  cuplikan Raw terindeks, dan beberapa bedah pihak ketiga yang saling
  menguatkan). Angka ±130 file `comfy_extras`, detail rute server, dan
  mode cache berasal dari sumber sekunder itu, bukan pembacaan langsung.
- Bukan bedah seluruh repo: ribuan file model di `comfy/ldm` dll tidak
  dibuka; fokus sesuai tugas (main/server/nodes/execution/model
  management garis besar/workflow JSON/custom node API).
- Tidak ada instal/clone/script/WASM yang dijalankan.

## 9. Nilai kegunaan untuk kita: 8/10

Bukan untuk menjalankan ComfyUI-nya (CPU-only, GPL, custom node berbahaya,
model berbayar/non-komersial — nilai pakai langsung ≈2/10), melainkan
untuk **arsitektur produksinya**: graf JSON dua format, cache
tanda-tangan + partial re-execution, kontrak node bertipe + validasi,
subgraph/blueprint/App Mode, lazy/expand, antrean+progress+interrupt,
metadata resep tertanam di output, dan anggaran memori eksplisit.
Itu persis tulang punggung yang pipeline horor chibi / kucing pisang /
typography / iklan / clipping kita butuhkan untuk render CPU yang
cepat direvisi dan bisa diaudit. Kurang 2 poin: sebagian file inti hanya
terbaca lewat sumber sekunder akibat 403/429, dan konsepnya harus
ditulis ulang bersih (GPL) — bukan diangkat kodenya.
