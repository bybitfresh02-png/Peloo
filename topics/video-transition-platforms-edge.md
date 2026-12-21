# video-transition-platforms-edge.md — Software, platform, edge case, workflow produksi

Detail file dari `~/memory/topics/video-transition.md`. Extend MASTER.md; MASTER.md menang kalau konflik. Buka saat delivery per platform, kerja di software tertentu, edge case QC, atau menjalankan workflow produksi/commit.

## Software

- Premiere Pro: Razor (C) cut di playhead; Ctrl+K add edit; Ctrl+Shift+K add edit semua track; Ctrl+D default video transition (cross dissolve); Ctrl+Shift+D default audio (constant power); Shift+D apply default; durasi drag edge atau Preferences > Timeline > Default Transition Duration; render Ctrl+M H.264 1080p 24fps.
- DaVinci Resolve: Blade (B); Ctrl+B split; Cross Dissolve drag ke edit point; durasi di Inspector > Transition; Fusion buat morph/match/custom; Fairlight audio sync/LUFS; Deliver H.264 1080p 24fps.
- Final Cut Pro: Blade (B); Cmd+B split; Cross Dissolve drag; durasi double-click transisi; Compound Clip grouping; Multicam sinkron; export Cmd+E H.264 1080p 24fps.
- After Effects: tiap shot layer sendiri; opacity keyframe dissolve; mask wipe; shape layer iris/wipe custom; time remap slow motion; Time > Freeze Frame; match cut posisi layer + keyframe; render Media Encoder H.264 1080p 24fps.
- CapCut: split di playhead; transition drag ke edit point; durasi drag edge; effect glitch/flash/zoom; keyframe opacity/scale/position; export 1080p 24fps.
- Blender VSE: Shift+A add strip; cross, gamma cross, wipe strip; render Ctrl+F12 FFmpeg H.264 1080p 24fps.

## Platform

- YouTube: 16:9 1080p, −14 LUFS, cut on beat 24fps, hook 3 dtk pertama, outro fade/cut ke end card, cut/dissolve/whip pan; jangan glitch berkepanjangan, penonton skip.
- TikTok: 9:16 1080×1920, −14 LUFS, cut tiap 1–2 dtk, hook 1 dtk pertama, cut/flash/zoom/glitch, loop cut ke frame pertama; jangan dissolve, kerasa lambat.
- Instagram Reels: 9:16, −14 LUFS, cut tiap 1–2 dtk, hook 1 dtk, cut/flash/zoom, loop ke frame pertama.
- X: 16:9, −16 LUFS, cut cepat 2–3 dtk per shot, hook 2 dtk pertama, cut/flash/match cut, jangan lebih dari 2 menit.
- Broadcast: ProRes, −23 LUFS, cut on beat 24fps, dissolve 8–16f, fade 12–24f, tanpa glitch/flash. Cinema: 24fps, 2.39:1 atau 16:9, cut on action, dissolve hemat, fade 24–48f, tanpa glitch/flash.
- Aspect change = re-render atau reframe, bukan auto-crop. Batch_id per target. Format MP4 H.264, ProRes buat broadcast, bitrate/resolusi sesuai platform. Metadata lengkap: title, description, tags, thumbnail, caption. Thumbnail 1280×720 kontras teks jelas; caption hook + deskripsi + CTA + hashtag; jadwal upload catat waktu, timezone, platform; upload cek file/metadata lalu verify; monitor views/engagement/retention/CTR, iterate dari feedback.

## Edge case QC (cek → fix; jangan ditutup dissolve/fade)

- Frame: drop/missing/duplicate/black/white tak sengaja di boundary — total frame = durasi × fps, nggak ada frame dobel; fix re-shoot A/B atau re-render/trim sesuai kasus, jangan repair prompt, jangan tambah frame. Aspect/resolution/fps/color space mismatch: reframe/upscale/conform/convert Rec.709 atau Rec.2020, jangan auto-crop/scale paksa/speed change.
- Pose/motion: pose akhir N = pose awal N+1 delta ≤2%; boundary velocity delta ≤10%, azimuth delta ≤15°; fix re-shoot, jangan morph/cut paksa.
- Warna: color temp & luminance delta ≤5%, flicker <3%; fix color grade, jangan dissolve buat sembunyi, jangan tambah dissolve.
- Kamera: drift <2px, micro-shake 1±0.3px 2f; fix stabilisasi, jangan crop/tambah shake.
- Glitch maks 6f, potong. Flash harus dari dalam shot; dari edit = re-shoot.
- Audio: sync di boundary (impact ±1f), LUFS antar shot ±2 dB, peak/true peak ≤ −0.5 dB; fix re-sync/loudnorm/limiter, jangan fade audio, jangan normalize paksa. Drift/masking/phase/clipping/noise/reverb/room tone/stereo width/mono compat/LRA/DC offset: EQ/sidechain, invert, limiter, denoise, high-pass, atau re-render — konsisten antar shot.
- Sync lain yang dicek terpisah: subtitle, HUD, credit, VO, music, SFX, ambience. HUD: update di frame impact, shift sesuai intro, gate t=5.0; fix re-render, jangan shift semua frame.
- Kualitas video: noise denoise, banding dither, compression/artifact re-encode cek bitrate, aliasing anti-alias, motion blur/DOF/grade/LUT konsisten atau re-render/re-grade/re-apply.

Pitfall yang dicek eksplisit: cut di tengah gerakan yang nggak lanjut di shot B, dissolve di impact, match cut meleset, audio telat, HUD off-by-one. Testing bertahap: 1 shot → 1 sequence → full → platform.

## Workflow produksi

Urutan eksekusi: sequence plan → freeze refs + input defense → bind control signals → lock invariants → negative stack → audio contract → pilot SHOT-01 → verifiers → defect list → debug/escalate → state table → COMMIT/REPAIR/RE-ROLL → distribution per target. Nggak pernah batch-render sebelum satu pilot COMMIT. Konteks sub-agent terisolasi, handoff JSON terstruktur (from, to, intent, payload, refs hashes, confidence, ts), nggak ada chat bebas antar sub-agent; konflik = escalate. Orchestrator koordinasi sub-agent, budget, escalation, decision gate. Continuity ledger update hanya on COMMIT.

- Budget tracking: per shot cost cap/actual/cost per second; per sequence +15% contingency; per session wall-clock/GPU/API caps. Bandingkan cost per second buat cheaper path; jangan optimasi berlebihan. Unit budget, ambang 80%/100%, escalation L0–L3, confidence, dan decision gate COMMIT/REPAIR/RE-ROLL ada di dokumen utama.
- Engine switch: re-verify semua gate setelah switch. Atomic commit: prepare staging → promote → delete transaction state, log post-mortem; crash mid-repair = rollback dari last COMMIT snapshot; never partial commit.
- Verifiers: A spatial-temporal (posisi/gerakan/timing), B invariant (identity/wardrobe/prop/environment), C adversarial red-team 9 failure classes, D audio (sync/level/content); output numeric value/threshold/margin/confidence. Consensus A/B/C/D, tiebreak saat disagreement, rata-rata confidence <0.7 = L2. Defect taxonomy L1/L2/leaf (L1 AUDIO: sync/level/content); nggak ada defect tanpa numeric value + confidence. Controlled debug: 3 runs, satu variabel tiap run, log penuh (run_id, parent, model, refs+hash, prompt+hash, params, change, verdict, fail codes, confidence). Failure lookup: audio desync → re-sync, LUFS → loudnorm, dialogue ghosting → re-render, budget burn → escalate.
- State evolution: track semua entity termasuk di luar frame; entity keluar frame bukan berarti state berhenti; unrendered transition = Critical. Pareto: jangan average physics + identity + motion + audio; dua Pareto-optimal = L2 escalate dengan dua opsi + trade-off satu baris; pilihan user masuk pattern library.
- Determinism/commit record: shot ID, batch ID, seed, sampler, CFG, strength, motion_bucket, audio_seed, model version, refs/control/prompt/negative/spec hash, code version, timestamp. Reproducibility SSIM ≥0.90, LUFS ±1 dB, waveform cross-correlation ≥0.85. Prompt-as-code v1.0.0-agentic-production, semantic versioning, changelog + hash per prompt.
- Trace: satu baris per COMMIT/REPAIR/RE-ROLL/escalation, format `TRACE-XX | shot | decision | reason | numeric evidence | confidence`, masuk Trusted Memory. Post-mortem tiap RE-ROLL, L2/L3 escalation, budget failure: PM-XX one-liner (what failed, root cause, change, learned pattern); 3x bentuk sama = pattern library entry + routing update (bug class → primary → fallback → repair-on-engine). Pattern library: bug 3x di engine + prompt shape sama = prior, route ke fallback sebelum repair, review tiap 10 shot, archive unconfirmed setelah 20 shot.
- Package delivery: rendered clips per target, defect list, numeric + audio gate report, state evolution table, continuity ledger + boundary contract, batch_id + single change, reference binding + control signals + hashes, determinism record, decision trace, Trusted Memory entry + commit record, post-mortem kalau ada, budget report, debug log kalau ada, pattern library delta, Pareto frontier kalau flagged. Archive file per target + metadata + hash + backup + versioning (v1/v2, changelog, rollback). Review: director/client/self/peer note dengan prioritas, revisi, re-render, QC ulang, sign-off ulang; final sign-off lock file lalu deliver.
