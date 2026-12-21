# AI Video Prompt Director — Contoh Kerja Lengkap

Detail dari `ai-video-prompt-director.md`: contoh iklan kopi 15 detik dari brief sampai empat prompt siap salin. Buka saat butuh acuan bentuk keluaran lengkap atau pola prompt per shot yang sudah terisi.

**Brief pengguna:** "Iklan kopi 15 detik, penjual kopi keliling naik sepeda di pagi berkabut, vertikal."

**Asumsi:** 9:16, 15 detik = 4 shot @ ±3,75 detik, realistis sinematik, audio ambien + efek, tanpa dialog, tanpa teks di layar.
**Logline:** Penjual kopi keliling membawa kehangatan ke jalan yang dingin dan sepi. **Perubahan nilai:** dingin dan sunyi → hangat dan ditemani. **Emosi:** hangat; kontras: dingin.
**Kunci identitas:** "a man in his sixties with a weathered kind face, gray stubble, brown wool cap, faded navy jacket, old green bicycle with a wooden crate and a steel thermos on the rear rack".
**Palet:** biru-abu kabut, hijau tua sepeda, amber hangat dari kopi dan lampu. **Resep cahaya:** fajar berkabut yang lembut, satu lampu jalan hangat di kejauhan.

| No | Dur | Tujuan | Ukuran / angle | Kamera | Aksi | Audio |
|---|---|---|---|---|---|---|
| 1 | 0-4 s | hook, dunia dingin | long shot, sedikit tinggi | static locked-off | sepeda muncul dari kabut, mendekat ±8 m dalam ±3 detik (≈2,7 m/s, kayuhan santai) | bel sepeda jauh, kabut sunyi |
| 2 | 4-8 s | kenali tokoh | medium, eye-level | tracking sejajar kecepatan sepeda | mengayuh pelan, termos berdenting di rak | roda di aspal basah, denting termos |
| 3 | 8-12 s | puncak sensorik | close-up insert, f/1.8 | static | kopi dituang ke gelas, uap naik | suara tuang, gelas hangat berdenting |
| 4 | 12-15 s | payoff dan penutup | medium close-up, eye-level | slow push-in | tangan pelanggan menerima gelas, senyum, uap naik | bel lembut, napas hangat |

Prompt per shot (siap salin):

```
SHOT 1 | 4s | 9:16
Camera: long shot, slightly high angle, 35mm lens, static locked-off camera on a tripod.
Subject: a man in his sixties with a weathered kind face, gray stubble, brown wool cap, faded navy jacket, riding an old green bicycle with a wooden crate and a steel thermos on the rear rack.
Action (beats): 0-1s empty foggy street; 1-4s the bicycle emerges from the fog and rolls toward camera, covering about eight meters at an easy pedaling pace.
Setting: quiet city street at dawn, thick fog, wet asphalt, one warm street lamp far behind him.
Lighting and palette: soft diffused dawn light, single warm lamp as the only warm source, blue-gray fog, dark green bicycle, amber highlights.
Physics cues: tires grip wet asphalt, fog parts slowly around the rider, jacket sways with each pedal stroke.
Audio: distant bicycle bell, muffled fog silence, faint tire hiss on wet road.
Constraints: single continuous shot, no on-screen text, no subtitles.
```

```
SHOT 2 | 4s | 9:16
Camera: medium shot, eye-level, 50mm lens, camera tracks sideways at the same speed as the bicycle, steady and smooth.
Subject: the same man in his sixties with a weathered kind face, gray stubble, brown wool cap, faded navy jacket, on the old green bicycle with the wooden crate and steel thermos.
Action (beats): 0-4s he pedals slowly and steadily from screen left to screen right, the thermos on the rack taps its lid lightly with each bump.
Setting: same foggy street, a few shuttered shop fronts sliding past behind him.
Lighting and palette: same soft dawn light, warm lamp glow on his cheek, blue-gray fog, dark green bicycle, amber highlights.
Physics cues: wheels roll steadily, thermos rattles slightly, breath visible in the cold air.
Audio: rolling wheels on wet asphalt, soft clink of the thermos lid.
Constraints: single continuous shot, no on-screen text, no subtitles.
```

```
SHOT 3 | 4s | 9:16
Camera: close-up insert, slightly above the glass, 85mm lens at f/1.8 shallow depth of field, static locked-off.
Subject: a steel thermos tilting over a small clear glass, hands of the man with weathered skin.
Action (beats): 0-1s the thermos tips; 1-3s a thin stream of dark coffee with milk falls about twenty centimeters into the glass, filling it; 3-4s steam curls upward.
Setting: wooden crate top as the table, fog softly blurred behind.
Lighting and palette: warm amber light from the lamp, rim light on the steam, blue-gray background, dark green metal.
Physics cues: the stream is thin and continuous, the liquid is slightly viscous, steam rises and curls in the cold air.
Audio: gentle pouring sound, glass warming with a soft tink.
Constraints: single continuous shot, no on-screen text, no subtitles.
```

```
SHOT 4 | 4s | 9:16
Camera: medium close-up, eye-level, 50mm lens, very slow smooth push-in.
Subject: a customer's hands in a gray knit glove accepting the glass of coffee from the man in the brown wool cap and faded navy jacket; his weathered kind face softens into a small smile.
Action (beats): 0-2s the glass passes from his hand to hers; 2-4s she lifts it, steam rises across the frame, he nods once.
Setting: same foggy street at dawn, bicycle blurred behind them.
Lighting and palette: soft dawn light, warm lamp glow on the glass, blue-gray fog, dark green bicycle, amber highlights.
Physics cues: steam drifts upward and bends slightly with her breath.
Audio: soft bicycle bell, warm quiet street ambience, gentle breath.
Constraints: single continuous shot, no on-screen text, no subtitles.
```

Catatan iterasi untuk contoh ini: generate 3 variasi per shot; rantai frame akhir shot 1 ke awal shot 2 bila model mendukung; bila shot 3 gagal (aliran tuangan terputus), strip down menjadi kamera statis + hanya tuangan, tambahkan uap setelah berhasil.
