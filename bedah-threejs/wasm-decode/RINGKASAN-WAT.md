# Ringkasan Decode WASM → WAT (three.js libs)

Decoder ditulis sendiri di `decode_wasm.py` (Python murni, tanpa menginstal
tool apa pun, tanpa menjalankan script repo). Decoder mem-parse header,
semua section, type, import, function, table, memory, global, export,
element, code (disassembly opcode), data (ringkas), dan custom section.
Opcode tak dikenal dicatat dengan offset dan disassembly fungsi berhenti
di titik itu — tidak mengarang.

## Hasil per file

| File WASM | Byte | File WAT | Byte WAT | Baris WAT | Instruksi | Type | Import | Export | Fungsi terdefinisi | Total fungsi |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| draco/gltf/draco_decoder.wasm | 192.420 | draco_gltf_decoder.wat | 2.472.566 | 92.876 | 91.812 | 20 | 4 | 149 | 433 | 437 |
| draco/draco_decoder.wasm | 285.747 | draco_decoder.wat | 3.943.704 | 138.154 | 136.900 | 22 | 7 | 149 | 515 | 522 |
| basis/basis_transcoder.wasm | 527.333 | basis_transcoder.wat | 3.832.862 | 126.180 | 125.346 | 46 | 37 | 8 | 256 | 293 |

Ketiganya: 1 table, 1 memory, 1 global, 1 element segment, tanpa custom
section (tidak ada name section, jadi nama fungsi asli memang tidak ada
di binernya; export-nya pun nama minified satu-dua huruf dari Emscripten).
Data segment: Draco glTF 7, Draco biasa 28, Basis 213 (data Basis
282.908 byte, lebih dari separuh file — tabel transcoding tekstur).

## Export penting

Nama export minified, jadi yang terbaca adalah perannya:

- Draco glTF: `e` = memory, `g` = table, 147 export fungsi (`f`, `h`,
  `i`, … `Sb`). Export fungsi pertama yang dipanggil wrapper sesudah
  instansiasi adalah `f` (func 117), memory diambil dari `e`.
- Draco biasa: `h` = memory, `j` = table, 147 export fungsi.
- Basis: `L` = memory, `P` = table, dan hanya 6 export fungsi:
  `M` (func 105), `N` (198), `O` (213), `Q` (38), `R` (204), `S` (200).
  Wrapper memanggilnya sebagai inisialisasi dan entry transcoder;
  sisanya (37 import dari modul `a`) adalah callback ke JavaScript.

Import ketiganya semua dari modul `a` dengan nama minified (`a.a`,
`a.b`, …): Draco glTF 4 import fungsi, Draco biasa 7, Basis 37.
Itu pola glue Emscripten: WASM memanggil balik fungsi JS untuk
alokasi, logging, dan binding Embind.

## Verifikasi kecocokan dengan wrapper JS

Nama export hasil decode dicocokkan dengan nama yang benar-benar
dipakai wrapper-nya:

- Draco glTF: wrapper (`draco_wasm_wrapper.js`) memakai 148 nama
  `asm.<nama>`; **148/148 ada di daftar export hasil decode**, nol yang
  tidak cocok. Satu export tidak dipakai wrapper: `g` (table).
- Draco biasa: sama, **148/148 cocok**; yang tidak dipakai `j` (table).
- Basis: wrapper (`basis_transcoder.js`) memakai 8 nama
  `wasmExports["<nama>"]`; **8/8 cocok** dengan 8 export hasil decode
  (`L`, `M`, `N`, `O`, `P`, `Q`, `R`, `S`), termasuk memory `L` dan
  table `P` yang diambil wrapper saat instansiasi.

Jadi parse section, export, dan indeks fungsinya terbukti benar,
bukan sekadar terlihat masuk akal.

## Contoh potongan WAT

Fungsi terkecil di Basis (hasil decode apa adanya):

```wat
(func $f115 (type 11) (result i32)
  i32.const 1
  end
)
```

Awal fungsi terdefinisi pertama Draco glTF (`$f4`, sesudah 4 import):

```wat
(func $f4 (type 2) (param i32) (local 7×i32)
  block
    local.get 0
    i32.eqz
    br_if 0
    local.get 0
    i32.const 8
    i32.sub
    local.tee 2
    ...
```

Statistik opcode: yang terbanyak di ketiganya `local.get`
(26.126 / 38.830 / 33.875), lalu `i32.const`, `local.tee`,
`i32.load`, `i32.add`. Jenis opcode berbeda: 137 / 138 / 133.
Tidak ada instruksi SIMD dan tidak ada atomics di ketiga file ini —
dekodernya murni kode integer/float skalar hasil kompilasi C++.

## Batas jujur decoder

- **Tidak ada opcode tak dikenal di ketiga file ini.** Semua fungsi
  terdisassembly sampai `end` terakhirnya; nol fungsi berhenti di
  tengah. Decoder menangani opcode MVP, sign-extension, multi-value
  (blocktype type-index dan `select` bertipe), bulk-memory dan
  table ops (prefix 0xFC), reference-types (`ref.null`, `ref.func`,
  `table.get/set`), SIMD (prefix 0xFD, termasuk lane dan
  load/store-lane; nama sub-opcode SIMD di luar yang dikenal ditulis
  `simd.<n>` tapi operandnya tetap diparse), dan atomics dasar
  (prefix 0xFE).
- Yang **belum** ditangani: prefix GC 0xFB dan exception-handling —
  bila muncul, decoder mencatatnya sebagai opcode tak dikenal dengan
  offset dan berhenti di fungsi itu. Di tiga file ini tidak muncul.
- Tipe GC (struct/array) di type section dicatat apa adanya dan parse
  section itu berhenti; tidak muncul di tiga file ini.
- Data section diringkas (ukuran, offset, awalan 32 byte), tidak
  di-dump seluruhnya, sesuai tugas.
- Hasil WAT ini teks assembly setia biner, bukan kode sumber:
  tidak ada nama variabel/fungsi asli (name section memang tidak ada),
  tidak ada komentar, struktur C++ aslinya tidak pulih. Nilainya
  untuk verifikasi dan memahami permukaan modul, bukan untuk dibaca
  sebagai program.
- WAT belum dirakit ulang jadi WASM untuk uji round-trip, karena itu
  butuh assembler eksternal dan tugasnya melarang instalasi.
