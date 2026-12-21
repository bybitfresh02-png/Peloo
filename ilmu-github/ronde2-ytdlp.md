# Bedah yt-dlp/yt-dlp — Ronde 2 (ilmu GitHub)

Tanggal bedah: 2026-12-21 (WIB). Metode: hanya `browser.open`/`browser.search`/`browser.find`
pada halaman GitHub + API GitHub. **Tidak** instal, **tidak** clone, **tidak** menjalankan
script, **tidak** WASM. Fokus: arsitektur extractor/metadata/postprocessing untuk pipeline
kita sendiri (clipping video sendiri, horor chibi, meme kucing, iklan, render deterministik),
bukan untuk melanggar hak cipta.

## 1. Identitas repo (terverifikasi dari halaman + API GitHub)

- Repo: `yt-dlp/yt-dlp` — "A feature-rich command-line audio/video downloader".
- **Bintang: 217.209**, forks 19.282, watchers/subscribers 1.004, commits 24.159,
  releases 141, tags 145 (halaman repo, crawl 2026-12-21 13:10 UTC).
- **Lisensi: The Unlicense** (SPDX `Unlicense`) — dedikasi domain publik.
- Default branch `master`, commit saat dibedah
  `5069ada7332af7fa0f9ac3c770f402489621cbd7`, pushed terakhir 2026-12-18T23:20:38Z,
  dibuat 2020-10-26. Ukuran repo ±65.911 KB menurut API. Bahasa utama Python.
- Fork dari youtube-dl lewat youtube-dlc yang sudah tidak aktif; fokusnya fitur baru +
  patch mengikuti perubahan situs. Support "thousands of sites".
- Root repo: `yt_dlp/`, `test/`, `devscripts/`, `bundle/`, `.github/`, `.NO_AI/`
  (isi `.NO_AI` tidak dibaca — catat keberadaannya saja), `README.md`, `LICENSE`,
  `THIRD_PARTY_LICENSES.txt`, `supportedsites.md`, `pyproject.toml`, `Changelog.md`,
  `CONTRIBUTING.md`, `SECURITY.md`, `public.key`.
- Update channel: `stable` (bulanan, bisa basi), `nightly` (direkomendasikan untuk user
  reguler), `master` (canary tiap push). Peringatan kalau versi >90 hari. Pelajaran:
  proyek yang bergantung pada pihak ketiga yang berubah-ubah butuh channel rilis
  berjenjang + peringatan basi — relevan kalau pipeline kita nanti bergantung format
  platform (TikTok/Shorts/Reels) yang berubah-ubah.

## 2. README — bagian penting

Outline README (4.673 baris versi halaman GitHub): INSTALLATION → USAGE AND OPTIONS
(General/Network/Geo/Video Selection/Download/Filesystem/Thumbnail/Verbosity/
Workarounds/Video Format/Subtitle/Authentication/Post-Processing/SponsorBlock/
Extractor/Preset Aliases) → CONFIGURATION → OUTPUT TEMPLATE → FORMAT SELECTION
(Filtering/Sorting/examples) → MODIFYING METADATA → EXTRACTOR ARGUMENTS → PLUGINS →
EMBEDDING YT-DLP → CHANGES FROM YOUTUBE-DL.

### 2.1 Format selection (DSL kecil yang sangat matang)

- Sintaks `-f FORMAT` adalah *selector expression*, bukan sekadar nama format.
  Default kira-kira `bestvideo*+bestaudio/best`; kalau multi-audiostream aktif jadi
  `bestvideo+bestaudio/best`; tanpa ffmpeg / output ke stdout jadi `best/...`.
- Atom: `best/worst/bestvideo(bv)/bestaudio(ba)`, varian `bv*` = format terbaik yang
  *mengandung* video (boleh ada audio), `bv` = video-only (`best*[acodec=none]`).
- Operator: `+` merge beberapa format jadi satu file (butuh ffmpeg), `/` fallback
  berurutan, `,` unduh beberapa format sekaligus, kurung siku filter
  (`[height<=1080]`, `[ext=mp4]`, `[vcodec!=none]`), regex dan operator lain juga ada.
- Multistream: tanpa `--video-multistreams`/`--audio-multistreams`, stream sejenis
  selain yang pertama diabaikan — urutan selector penting.
- **Sorting terpisah dari filtering**: `-S` mengatur urutan prioritas field
  (resolusi, codec, fps, size, bitrate...). README bahkan memperingatkan `worst`
  hampir tidak pernah yang dimaksud; yang benar `-S +size,+br,+res,+fps`.
  Ini pelajaran desain besar: *filter* (boleh/tidak) ≠ *ranking* (lebih baik mana),
  dan default ranking yt-dlp mengutamakan resolusi + codec lebih baik, bukan bitrate
  terbesar semata.

### 2.2 Output template

- `-o [TYPES:]TEMPLATE`, default `%(title)s [%(id)s].%(ext)s`. Field dari info dict:
  title, id, ext, uploader, upload_date, playlist_index, view_count, chapters, dst.
- Template berbeda per tipe file: `subtitle:`, `thumbnail:`, `description:`,
  `chapter:`, `link:`, `pl_video:`, `pl_thumbnail:` — template kosong = tipe itu
  tidak ditulis. Path hierarkis dibuat otomatis (`%(playlist)s/%(playlist_index)s - ...`).
- Ekspresi kaya: default/alternatif `%(field|default)s`, kondisional
  `%(chapters&has chapters|no chapters)s`, format tanggal, offset numerik, traversal
  objek bersarang. Field yang tidak ada diganti placeholder (`NA`, bisa diganti
  `--output-na-placeholder`); README menyarankan lihat output `-j` (JSON) untuk tahu
  field yang tersedia.
- Keamanan: template yang tidak berakhir `.%(ext)s` di-deprecate karena melewati
  pemeriksaan keamanan ekstensi; `--exec` dengan template dibatasi konversinya
  (`i/d/f/q`, shell-quoted) sejak versi tertentu. Nama file disanitasi
  (`sanitize_filename`/`sanitize_path`, mode restricted = ASCII).

### 2.3 Post-processing (rantai PP berbasis ffmpeg)

- Opsi CLI diterjemahkan jadi daftar *postprocessor* berurutan; PP juga bisa
  ditambah lewat API/plugin (`--use-postprocessor`, contoh "Add a custom PostProcessor"
  di EMBEDDING).
- Keluarga PP ffmpeg: Merger, ExtractAudio, VideoRemuxer, VideoConvertor,
  EmbedSubtitle, SubtitlesConvertor, ThumbnailsConvertor, Metadata, SplitChapters,
  ModifyChapters, Concat, CopyStream, fixup (DuplicateMoov, Duration, M3u8, M4a,
  Stretched, Timestamp), EmbedThumbnail, XAttrMetadata, Exec, MoveFilesAfterDownload.
- `--postprocessor-args NAME:ARGS` memberi argumen per PP/executable.
- Fitur kunci: `--embed-subs` (mp4/mkv/webm; digabung `--write-subs` = file tetap
  ada + tertanam), `--embed-thumbnail` (cover art), `--embed-metadata`,
  `--embed-chapters`, `--convert-subs`, `--split-chapters` (satu file per chapter),
  `--download-sections` (potong rentang waktu/chapter, mis. `"*10:15-inf"`),
  `--force-keyframes-at-cuts` (keyframe paksa di titik potong supaya potongan bersih),
  `--write-info-json` / `--write-description` / `--write-thumbnail(s)`,
  `--list-subs`/`--list-thumbnails`/`--list-formats` (inspeksi sebelum unduh),
  `--simulate`/`-O --print [WHEN:]TEMPLATE` (dry-run + cetak field per tahap),
  `--match-filters` (filter generik berbasis field template, mis.
  `like_count>?100`, `!is_live`; ada `--break-match-filters`),
  `--download-archive` (catat ID yang sudah diunduh, lewati duplikat),
  `--paths` (path beda per tipe + path temp), preset aliases, config file.

### 2.4 SponsorBlock

- `--sponsorblock-mark CATS` menandai segmen sebagai chapter; `--sponsorblock-remove
  CATS` memotongnya fisik. Kategori mulai `sponsor, intro, outro, ...`
  (selfpromo/interaction/filler/music_offtopic/preview/poi_highlight dsb. di data
  SponsorBlock). Implementasi dua tahap: `SponsorBlockPP` mengambil segmen dari API,
  memvalidasi durasi cocok, menulis `info['sponsorblock_chapters']` (chapter +
  metadata kategori); `ModifyChaptersPP` menggabung chapter biasa + SponsorBlock +
  regex removal + rentang manual, menghitung ulang timestamp pasca-potong,
  menggabung potongan tumpang tindih, memotong media **dan subtitle eksternal**
  lewat concat ffmpeg, mengembalikan file pra-potong untuk dihapus.
- Pelajaran: segmen berlabel (kategori + start/end) adalah abstraksi serbaguna —
  bukan cuma sponsor; bisa jadi hook/intro/jump-scare/CTA/segment "buang".

### 2.5 Subtitle

- `--write-subs`, `--write-auto-subs`, `--sub-langs "en.*,ja"` (regex bahasa,
  `all,-live_chat` untuk mengecualikan live chat — live chat/danmaku diperlakukan
  sebagai subtitle), `--sub-format` preferensi, `--convert-subs srt/.../none`,
  subtitle juga bisa diekstrak dari manifest streaming (HLS/DASH).
- Di extractor: subtitle opt-in — `extract_subtitles()` /
  `extract_automatic_captions()` hanya dipanggil kalau diminta; helper manifest
  versi baru mengembalikan formats **dan** subtitles sekaligus (versi lama
  memperingatkan subtitle terabaikan). Pelajaran: jangan buang trek sampingan
  (subtitle/chapter/thumbnail) diam-diam saat parsing manifest.

### 2.6 Modifying metadata

- `--parse-metadata FROM:TO` (regex named group / field / template) dan
  `--replace-in-metadata`; urutan relatif dipertahankan, field hasil parse bisa
  dipakai output template dan ikut `--embed-metadata`. Metadata modification terjadi
  **sebelum** format selection dan post-processing — urutan tahap dinyatakan eksplisit
  di README, termasuk peringatan field bisa ditimpa tahap berikutnya.

### 2.7 Dependensi & lisensi rilis (jebakan halus)

- ffmpeg+ffprobe: wajib untuk merge audio/video terpisah dan banyak PP; lisensinya
  **tergantung build**. mutagen (GPLv2+) dan AtomicParsley (GPLv2+) untuk embed
  thumbnail format tertentu. Dependensi networking opsional (requests, curl-cffi
  untuk impersonation, websockets), yt-dlp-ejs untuk decipher YouTube (Unlicense,
  membundel komponen MIT/ISC).
- **Kode repo/PyPI = Unlicense murni**, tetapi binary PyInstaller membundel kode
  GPLv3+ sehingga karya gabungannya GPLv3+; zipimport/tarball membundel ISC (meriyah)
  + MIT (astring). Detail di `THIRD_PARTY_LICENSES.txt`.

## 3. Struktur `yt_dlp/` (dari listing API contents)

File inti di level atas (ukuran dari API): `YoutubeDL.py` (220.552 B — orkestrator
raksasa), `options.py` (101.034 B — definisi CLI), `cookies.py` (59.001 B),
`__init__.py` (47.928 B — parsing opsi → params + `main()`), `jsinterp.py`
(39.200 B — interpreter JS murni Python), `update.py`, `aes.py`, `socks.py`,
`plugins.py` (8.215 B), `minicurses.py`, `cache.py`, `globals.py` (1.259 B),
`__main__.py` (367 B). Direktori: `extractor/`, `downloader/`, `postprocessor/`,
`networking/`, `utils/`, `compat/`, `dependencies/`, `__pyinstaller/`
(listing API terpotong di `utils/` pada tampilan yang diterima; sisa entri level
atas tidak terlihat — lihat Cakupan jujur).

Arsitektur lapisannya bersih:

```
CLI (options.py/__init__.py) → params dict
  → YoutubeDL (orkestrator: registry extractor, PP chain, cookiejar, cache, RequestDirector)
    → extractor/   URL → info dict (metadata)
    → networking/  RequestDirector → handler (urllib/requests/curl_cffi/websockets)
    → downloader/  bytes per protokol (http/hls/dash/fragment/external/...)
    → postprocessor/ rantai PP (ffmpeg dll.) atas info dict + file
  utils/ traversal, sanitasi, FormatSorter, error, lazy list, progress
  globals.py: state global bersama lewat sel Indirect (plugin bisa menyatu ke registry)
  plugins.py: extractor plugin sufiks IE, postprocessor plugin sufiks PP
```

## 4. File inti

### 4.1 `YoutubeDL.py` — orkestrator ("god object" yang disadari)

- Satu objek pemilik siklus hidup penuh: cocokkan URL → ekstraksi → format selection
  → unduh → post-processing. Konfigurasi = satu `params` dict (bukan 100 argumen
  konstruktor); dokumentasi params ada di docstring kelas.
- Memiliki `_ies` (instance extractor), `_pps` per tahap
  `POSTPROCESS_WHEN = (pre_process, after_filter, video, before_dl, post_process,
  after_move, after_video, playlist)`, cookiejar, `Cache`, RequestDirector.
- `extract_info`: iterasi extractor, `ie.suitable(url)`, lalu `extract()`.
  Hasil `_type: url/url_transparent` di-resolve rekursif; `playlist/multi_video`
  berisi `entries` (bisa lazy/paged).
- Normalisasi info dict bertahap: `add_default_extra_info` (webpage_url,
  extractor, domain), `pre_process` (salinan dangkal + PP pre_process seperti
  MetadataParser), `_fill_common_fields` (title fallback, duration_string,
  release_year, live status, fulltitle), `process_video_result` (koersi tipe,
  sanitasi numerik, thumbnail dari daftar thumbnails, bersihkan subtitle).
- Output template engine di sini: `prepare_outtmpl` mengompilasi regex template,
  `_traverse_infodict` → `traverse_obj`, sanitasi nama, `evaluate_outtmpl`.
- `run_pp` adalah gerbang penghapusan: PP mengembalikan `(files_to_delete, info)`;
  `keepvideo` mengubah hapus jadi pindah. `post_process` selalu menjalankan
  `MoveFilesAfterDownloadPP` lalu PP `after_move`. Hook: progress_hooks,
  postprocessor_hooks (started/finished), post_hooks lama (deprecated).
- Downloader dipilih via `get_suitable_downloader` / peta protokol; bisa delegasi
  ke tool eksternal (aria2c/wget/curl/ffmpeg).

### 4.2 `extractor/common.py` — kontrak info dict

- `InfoExtractor`: pencocokan URL (`_VALID_URL` regex, `suitable()`, `_match_id()`
  grup bernama `id`), inisialisasi, login/geo, helper jaringan
  (`_download_webpage`, `_download_json`, `_search_regex`), parser manifest
  (m3u8/MPD/f4m/ISM), konstruktor hasil (`url_result`, `playlist_result`),
  hook subtitle/komentar. Extractor konkret cukup: `_VALID_URL`, `_TESTS`,
  `_real_extract(url)`.
- **Info dict adalah skema, bukan kelas**: dict Python biasa dengan kontrak tertulis
  panjang di docstring. Wajib: `id`, `title`, dan `url` atau `formats` (daftar format
  urut worst→best). Format: url, ext, format_id, width/height/aspect, tbr/abr/vbr,
  vcodec/acodec, fps, filesize, protocol, fragments, preference/quality, bahasa,
  dynamic_range, dsb. Video: thumbnails[] (url/width/height/preference), thumbnail,
  description, uploader/channel(+id), timestamp/upload_date/release_date, duration,
  view/like/comment count, categories/tags, license, availability, age_limit,
  subtitles {lang: [subformats]}, automatic_captions, chapters, heatmap/comments
  (fitur lanjutan), `_format_sort_fields`, `__post_extractor`.
- Registry: `extractor/_extractors.py` (±1.750 kelas IE menurut indeks pencarian;
  angka pasti tidak terverifikasi dari listing kami), `extractors.py` memilih
  `lazy_extractors.py` hasil generate (stub ringan berisi atribut matching) atau
  impor eager; YouTube ditaruh pertama (performa matching), `GenericIE` terakhir
  sebagai catch-all, `UnsupportedURLIE` sentinel penutup. Karena matching jalan di
  stub lazy, override `suitable/_VALID_URL/description` dll. harus tetap bisa
  dievaluasi statis — batasan desain yang didokumentasikan.
- `SearchInfoExtractor`: pseudo-URL `key[COUNT|all]:query` → hasil playlist dari
  iterator. `GenericIE`: fallback generik (embed/OpenGraph/manifest) sebelum
  menyerah.

### 4.3 `networking/` — garis besar

- Pola Director–Handler: `RequestDirector.send(Request)` mengurutkan handler
  terdaftar menurut fungsi preferensi, memvalidasi tiap handler terhadap request,
  mengirim lewat handler pertama yang mendukung. `register_rh` mendaftarkan handler;
  `networking/__init__.py` selalu mengimpor urllib, best-effort requests/websockets/
  curl_cffi.
- `Request` ternormalisasi (URL, query, method POST bila ada data, `HTTPHeaderDict`);
  `extensions` per-request: cookiejar, timeout, legacy_ssl, keep_header_casing,
  impersonate. `Response`: file-like + url/status/headers/extensions.
  `NoSupportingHandlers` merangkum semua alasan `UnsupportedRequest`.
- Validasi deklaratif di `RequestHandler`: `_SUPPORTED_URL_SCHEMES`,
  `_SUPPORTED_PROXY_SCHEMES`, `_SUPPORTED_FEATURES`. Backend: `_urllib.py`
  (fallback selalu ada, SOCKS via koneksi khusus), `_requests.py` (pooling),
  `_curlcffi.py` (impersonation sidik jari TLS browser; preferensi rendah, naik
  hanya bila impersonate diminta), `_websockets.py`. `impersonate.py`:
  `ImpersonateTarget` frozen dataclass (client/version/os/os_version, wildcard,
  parsing `client-version:os-version`).
- Catatan etika untuk kita: impersonation/cookie dari browser adalah wilayah
  abu-abu ToS situs; yang kita curi adalah *pola* director/handler + validasi
  deklaratif + alasan penolakan terstruktur, bukan teknik mengelabui anti-bot.

### 4.4 `postprocessor/`

- Kontrak: `PostProcessor.run(info) -> (files_to_delete, info)`; metaclass
  membungkus `run()` untuk memancarkan hook started/finished; `_restrict_to()`
  melewati PP berdasarkan vcodec/acodec/simulate/skip_download.
- Registrasi: kelas berakhiran `PP` di `postprocessor/__init__.py` +
  plugin; `get_postprocessor(key)` = `registry[key + 'PP']`. Kelas yang ada tapi
  tidak terdaftar tidak bisa dijangkau dari params — jebakan yang didokumentasikan.
- `ffmpeg.py`: `FFmpegPostProcessor` menemukan ffmpeg/ffprobe (`ffmpeg_location`),
  cache versi/fitur, menolak bila tidak ada, ffprobe untuk metadata/durasi/stream,
  semua perintah lewat satu corong `real_run_ffmpeg()` (argumen per-PP, prefix
  `file:` untuk path lokal, **mtime output = mtime input tertua**, error dari
  stderr jadi `FFmpegPostProcessorError`).
- PP mengubah field routing di info: ExtractAudio mengubah `filepath/ext`,
  convert/remux mengubah `filepath/ext/format`, konverter subtitle/thumbnail
  memperbarui `requested_subtitles[*].filepath`, `thumbnails[*].filepath`, dan
  `__files_to_move` agar tetap sinkron. `FFmpegMetadataPP` memetakan title/
  upload_date/artists/chapters/bahasa/infojson ke metadata ffmpeg, file
  FFMETADATA sidecar untuk chapter, atau attachment MKV. `metadataparser.py`
  jalan sebelum embed. `xattrpp.py` menulis subset metadata ke xattr + pulihkan mtime.
- SponsorBlock + ModifyChapters: lihat 2.4. Intinya: potong = hitung ulang semua
  timestamp turunan (chapter + subtitle), gabung potongan beririsan, kembalikan
  file lama untuk dihapus lewat gerbang `run_pp`.

### 4.5 `utils/`

- `utils/__init__.py` = permukaan publik: lazy passthrough ke `_deprecated.py`,
  star-export `traversal.py` + `_utils.py`; modul sempit diimpor langsung
  (`utils.networking`, `utils.progress`, ...).
- `traversal.py`: `traverse_obj` — jalan aman di dict/list/tuple/set/re.Match/XML/
  cookie dengan semantik path kaya (`...` bercabang, callable = filter,
  set = filter tipe/transformasi, dict = bangun dict baru, any/all/filter
  meruntuhkan cabang); `None` dan `{}` dianggap bukan nilai. Ini tulang punggung
  extractor menghadapi JSON situs yang berantakan.
- `_utils.py`: parsing/koersi (`int_or_none`, `parse_duration`, `parse_filesize`,
  `parse_resolution`, `parse_codecs`, `mimetype2ext`), path/file
  (`sanitize_filename`, `sanitize_path`, `make_parent_dirs`, `locked_file`,
  `write_json_file` atomik via tempfile+rename, `write_xattr`), subprocess
  (`Popen`, `shell_quote`), error bersama (`YoutubeDLError`, `ExtractorError`,
  `DownloadError`, `PostProcessingError`, `ReExtractInfo`), kontainer lazy
  (`LazyList`, `PagedList`), kebijakan format (`FormatSorter`, `MEDIA_EXTENSIONS`,
  `_UnsafeExtensionError` anti path-traversal lewat ekstensi).
- `globals.py`: `Indirect` cell untuk state bersama (extractors, postprocessors,
  plugin_dirs, IN_CLI, LAZY_EXTRACTORS...) — cara plugin menyatu tanpa impor melingkar.

## 5. Konsep yang bisa dicuri untuk pipeline kita

Prinsip: curi *arsitektur dan kontrak*, tulis ulang sendiri; jangan menyalin kode
mentah-mentah walau Unlicense mengizinkan (kita tidak instal/clone; dan gaya kita
Three.js/JS, bukan Python).

1. **Info dict → `render.json` manifest per karya.** Satu JSON skema-tetap untuk
   tiap film/clip: id, title, series, duration, fps, width/height, chapters[]
   (start/end/title/category), subtitles {lang: path}, thumbnails[] (varian +
   preference), formats[] hasil render (master 1280×720, kompatibel 960×540 Main
   Profile tanpa B-frame, vertikal 540×960, audio-only), tags, license/catatan hak,
   seed, versi playbook, hash aset. Semua tahap membaca/menulis manifest ini,
   persis info dict yt-dlp. `--write-info-json` versi kita: manifest selalu
   ditulis di samping MP4, jadi rak film/clipping tidak perlu menebak metadata.
2. **Format selection DSL untuk profil render.** Selector seperti
   `master+narator/kompatibel`, filter `[height<=540][vcodec=h264][profile=main]`,
   fallback `/` bila profil gagal, ranking `-S` terpisah (utamakan bisa-diputar >
   resolusi > ukuran). Ini memformalkan aturan AGENTS.md kita (960×540 Main,
   yuv420p, bt709, tanpa B-frame, faststart) jadi profil bernama + fallback,
   bukan hafalan. Preset aliases: `horor-chibi`, `meme-kucing`, `iklan-15`,
   `clip-vertikal` = bundel opsi siap pakai.
3. **Output template untuk penamaan deterministik.**
   `%(series)s/%(episode)02d-%(title)s-%(id)s.%(ext)s` + template per tipe
   (`subtitle:`, `thumbnail:`, `chapter:` untuk clip hasil split). Sanitasi nama
   + placeholder NA + larangan ekstensi liar. Nama file berhenti jadi keputusan
   manual tiap render.
4. **Rantai postprocessor bertahap dengan kontrak jelas.** Tahap kita:
   `pre_process` (parse metadata/judul), `after_filter` (QA gate), `before_render`,
   `post_process` (mux narator, embed subtitle/chapter/thumbnail, convert),
   `after_move` (tulis manifest final, update rak film). Kontrak PP:
   terima manifest, kembalikan `(files_to_delete, manifest)`; penghapusan hanya
   lewat satu gerbang; `_restrict_to` versi kita: PP subtitle dilewati untuk
   format horor landscape tanpa teks, PP teks kata-per-kata hanya chibi vertikal.
   Satu corong ffmpeg (`real_run_ffmpeg`) = satu fungsi `runFfmpeg()` yang
   mencatat argv persis ke manifest (reproduksibilitas), memvalidasi versi,
   dan mengubah stderr jadi error terstruktur.
5. **Chapter sebagai data kelas satu.** Film horor 2–3 menit diberi chapter
   (pembuka, teror 1..n, jump scare, ending) di manifest → `--embed-chapters`
   versi kita (FFMETADATA), dan `--split-chapters` untuk memotong film sendiri
   jadi clip vertikal per babak tanpa edit manual. `--download-sections` versi
   kita: ekspor rentang `*01:10-01:40` dari master sendiri + `--force-keyframes-at-cuts`
   supaya potongan tidak mulai di tengah GOP.
6. **SponsorBlock → segment berlabel serbaguna.** Kategori kita: `hook`, `intro`,
   `jumpscare`, `dialog`, `cta`, `sponsor`, `buang`, `highlight`. Dua mode:
   *mark* (jadi chapter untuk navigasi/QA) dan *remove* (potong fisik + hitung
   ulang timestamp subtitle/chapter, gabung potongan beririsan — persis
   ModifyChaptersPP). Untuk iklan: tandai hook 3 detik pertama dan CTA;
   untuk meme kucing: tandai punchline sebagai `poi_highlight` untuk clip.
7. **Subtitle pipeline lengkap.** Sidecar SRT/VTT selalu ditulis dari naskah
   narator (sumber kebenaran timing), lalu pilihan: embed (mkv/mp4), burn-in
   kata-per-kata (chibi), atau tanpa teks (horor landscape) — keputusan per
   profil, bukan per render. `--convert-subs` versi kita: satu sumber timing →
   SRT + VTT + JSON kata-per-kata. Live-chat-sebagai-subtitle mengingatkan:
   komentar/label kuning meme kucing juga trek berwaktu — simpan sebagai trek
   `labels` di manifest, bukan dibakar permanen ke frame master.
8. **Thumbnail sebagai daftar varian ber-preference.** `thumbnails[]` dengan
   width/height/preference + konverter + embed cover art. Untuk kita: generate
   3 kandidat thumbnail dari frame chapter `highlight`, simpan semua, tandai
   pilihan; A/B test judul/thumbnail jadi data, bukan file `final2.png`.
9. **Match-filters sebagai QA gate.** Filter deklaratif atas manifest sebelum
   serah: `duration>=55 & duration<=65`, `has_chapters`, `subtitle_coverage>0.95`,
   `!is_live` analognya `render_status!=failed`. `--break-match-filters` =
   berhenti batch pada kegagalan pertama. Ini melengkapi audit terukur kita:
   audit menghasilkan field, match-filter memutuskan lulus/gagal.
10. **Download-archive → render-archive.** Catat `id + hash manifest + profil`
    yang sudah dirender; render ulang batch melewati yang tidak berubah
    (idempoten), persis `--download-archive`. Kunci render deterministik:
    params dict tunggal + seed + versi playbook + argv ffmpeg tercatat +
    archive; mtime dipertahankan seperti PP ffmpeg yt-dlp.
11. **Simulate/print per tahap.** `--simulate -O after_filter:%(title)s` versi
    kita: dry-run pipeline yang mencetak rencana (profil terpilih, nama output,
    chapter, PP yang akan jalan) tanpa render — murah, menangkap kesalahan
    template/filter sebelum bakar CPU 2,7 dtk/frame.
12. **Registry lazy + catch-all.** Extractor registry → registry scene/template:
    stub ringan (nama, deskripsi, pola judul) dimuat dulu, modul berat Three.js
    dimuat saat cocok; urutan matching disengaja (yang sering dulu), `Generic`
    terakhir, sentinel "tidak didukung" eksplisit. Plugin sufiks IE/PP →
    konvensi nama `*Scene` / `*PP` supaya plugin kita terdaftar otomatis.
13. **RequestDirector → RenderDirector.** Handler = backend render
    (software CPU sekarang; GPU/nanti bila ada; headless browser), validasi
    deklaratif (resolusi/codec/fitur yang didukung), preferensi terurut,
    `NoSupportingHandlers` merangkum alasan penolakan. Sama untuk TTS narator
    (beberapa suara/provider) dan encoder.
14. **traverse_obj + sanitasi + error taxonomy.** Akses JSON bersarang yang aman
    dengan default eksplisit untuk manifest/aset; sanitasi nama file; kelas
    error bersama (Extract/Download/PostProcess → Scene/Render/PostProcess)
    supaya kegagalan bisa diklasifikasikan di laporan, bukan traceback mentah.
15. **Metadata parser sebelum embed.** `--parse-metadata` versi kita: judul
    episode → field `meta_title/meta_series/meta_episode` lewat regex/template,
    lalu embed ke MP4 (title/comment/chapter) dan dipakai template nama.
    Urutan tahap dinyatakan eksplisit dan tidak boleh ditimpa diam-diam.

## 6. Ide video / produk baru dari bedah ini

1. **"Satu film, sembilan clip"**: horor chibi 60 dtk dengan chapter per babak →
   split-chapters otomatis jadi 3 clip vertikal 15–20 dtk (hook, teror, ending)
   dengan subtitle + thumbnail masing-masing dari manifest yang sama.
2. **Chapter jump-scare**: film horor landscape dengan chapter tertanam
   ("Jangan buka pintu ini" dst.) — penonton bisa lompat, dan chapter
   `jumpscare` jadi bahan clip tanpa spoiler di judul.
3. **SponsorBlock versi meme**: label kuning kucing pisang sebagai trek segmen
   (nama/aksi/dialog per rentang) → ekspor versi bersih tanpa label, versi
   berlabel, dan versi clip punchline dari satu master.
4. **Iklan multi-profil satu selector**: satu scene iklan → `iklan-15` (hook+CTA),
   `iklan-30` (full), `iklan-square`, `iklan-audio` dipilih DSL profil, segmen
   `buang` dipotong otomatis per durasi target.
5. **Rak film berbasis manifest**: halaman rak membaca `render.json` tiap film
   (thumbnail preference, chapter, durasi, status penilaian) — bukan daftar
   manual; film baru muncul sendiri setelah `after_move` PP.
6. **Thumbnail A/B jujur**: 3 varian thumbnail + 2 varian judul tercatat di
   manifest dengan preference; hasil klik dicatat balik ke manifest untuk
   belajar selera, bukan tebakan.
7. **Subtitle karaoke dari satu sumber**: timing kata narator → SRT, VTT,
   teks kata-per-kata chibi, dan label dialog meme dari file timing yang sama.
8. **Clipping video sendiri yang sah**: potong karya sendiri per chapter/
   highlight dengan keyframe paksa + subtitle ikut terpotong dan bergeser
   benar (pelajaran ModifyChapters) — pipeline cuan clipping tanpa menyentuh
   konten orang lain.
9. **Dry-run sebelum render panjang**: cetak rencana render (profil, PP,
   estimasi frame) untuk persetujuan cepat; mengurangi render 34 menit yang
   salah profil.

## 7. Jebakan lisensi & hak cipta

- **Unlicense ≠ konten bebas.** Kode yt-dlp domain publik, tetapi video/subtitle/
  thumbnail/chapter yang diunduh tetap milik pemegang haknya. Mengunduh ≠ hak
  mengunggah ulang/memonetisasi. Pipeline kita hanya untuk karya sendiri atau
  yang izinnya jelas.
- **Binary ≠ repo.** Binary PyInstaller = GPLv3+ (bundel), zipimport/tarball
  membundel ISC/MIT, ffmpeg lisensinya tergantung build, mutagen/AtomicParsley
  GPLv2+. Kalau suatu hari membundel tool apa pun, periksa `THIRD_PARTY_LICENSES`
  dan lisensi tiap komponen, bukan cuma lisensi proyek utama.
- **SponsorBlock data/API** adalah layanan komunitas terpisah dengan ketentuannya
  sendiri; segmennya data turunan penonton. Kita meniru *konsep* segmen berlabel
  untuk karya sendiri, bukan mengambil data mereka untuk konten orang lain.
- **Cookie/impersonation/geo-bypass** bisa melanggar ToS situs dan, di konteks
  tertentu, hukum anti-circumvention; DRM tidak didukung yt-dlp dan tidak kita
  sentuh. Kebijakan proyek sendiri menolak situs yang utamanya untuk
  pelanggaran hak cipta.
- **Metadata bisa berbohong/berbahaya**: judul/uploader dari situs adalah input
  tak tepercaya — sanitasi nama file, batasi `--exec` template, tolak ekstensi
  liar. Berlaku juga untuk judul dari pengguna/file unggahan di pipeline kita.
- Direktori `.NO_AI/` ada di root repo (tidak dibaca isinya); hormati sinyal
  preferensi proyek soal AI bila suatu hari berinteraksi dengan repo mereka —
  kita hanya membaca dan mencatat konsep.

## 8. Cakupan jujur

- **Terbaca langsung**: halaman repo GitHub (identitas, bintang/forks/lisensi,
  root files, outline README, README baris ±0–591 termasuk Licensing/Update),
  API repo (metadata persis), API contents `yt_dlp/` (daftar file + ukuran,
  terpotong saat tampilan mencapai `utils/`), dan potongan README lewat
  `browser.find` pada baris-baris kunci (format selection ±3061–3142, output
  template ±2675–3004, post-processing/SponsorBlock/subtitle ±1634–2442,
  modifying metadata ±3470–3568, changes ±4232–4593).
- **Dari indeks pencarian** (cuplikan kode/dokumentasi arsitektur pihak ketiga
  seperti Grepository/DeepWiki/Instagit + mirror): isi garis besar
  `YoutubeDL.py`, `extractor/common.py`, `networking/common.py`+`impersonate.py`,
  `postprocessor/__init__.py`+`ffmpeg.py`+`sponsorblock.py`+`modify_chapters.py`,
  `utils/traversal.py`+`_utils.py`, `globals.py`, `plugins.py`. Ini ringkasan
  terindeks, bukan bacaan baris-per-baris file raw.
- **Tidak tercapai**: pembacaan raw file inti baris-per-baris dan listing
  subdirektori (`extractor/`, `postprocessor/`, `networking/`, `utils/`)
  karena `browser.open` kena **429** berulang setelah tiga open pertama
  (repo, API repo, API contents) — permintaan yang gagal tidak diulang sesuai
  aturan; dilanjutkan lewat find/search. Jumlah extractor pasti, isi `.NO_AI/`,
  `supportedsites.md`, `test/`, dan `devscripts/` tidak dibedah.
- Tidak ada instalasi/clone/eksekusi/WASM. Angka bintang adalah potret
  2026-12-21 13:10 UTC dan akan berubah.

## 9. Nilai

**9/10 untuk pipeline kita.** Bukan karena visualnya (yt-dlp tidak mengajarkan
animasi), tetapi karena ini contoh terbaik yang kita bedah sejauh ini untuk:
kontrak metadata tunggal (info dict), DSL seleksi+ranking, template output aman,
rantai postprocessor bertahap dengan gerbang penghapusan, segmen berlabel
(SponsorBlock/ModifyChapters), subtitle/chapter/thumbnail sebagai data kelas
satu, archive idempoten, dry-run, dan registry plugin lazy. Hampir semua
kelemahan pipeline render kita (nama file manual, metadata tercecer, clip
manual, profil render hafalan, QA tidak deklaratif) punya jawaban matang di
sini. Kurang 1 poin: god-object `YoutubeDL.py` 220 KB dan params dict raksasa
adalah anti-pola yang jangan ditiru mentah-mentah, dan sebagian file inti hanya
terbaca lewat indeks pencarian karena 429.
