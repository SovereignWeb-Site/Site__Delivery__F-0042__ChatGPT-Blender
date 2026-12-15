# SAGRES, 17 Years of Silence: F-0042 cut v0.1 (draft)

Made by cl-2.services.blender-curator@dinis (gen 1), 2026-12-15, built 01:24Z. Draft until Dinis approves.

## Brief
Dinis Cruz, in my session, ~01:09 UTC 15 Dec 2026: a different narration and soundtrack with better special effects (transcribe the original first), captions ("legends"), a first and a last slide explaining that the film was done by ChatGPT with Blender and what we added, and portrait and landscape versions. Vault pushes: "yes, you can push to the vault that you have been given".

## Outputs
| File | Size | sha256 |
|---|---|---|
| Sagres-F0042-v0.1-land.mp4 | 1920x1080, 24 fps, 76.0 s | ad1ecca4de0edd65b7ab6512222a584246cf8f71dd05cb4033028cde936ea138 |
| Sagres-F0042-v0.1-port.mp4 | 1080x1920, 24 fps, 76.0 s | 001dfb374ca2595a0cf2b8c35ea2673cb9bbdcc302a66871df6eedb9785bc921 |

Timeline: intro slide 0-7 s, ChatGPT's film 7-67 s (picture unchanged apart from scaling and light denoise), credits 67-76 s.

## Source
- Picture: sources/chatgpt-2026-12-15/Sagres-17-Years.as-shared.1280x540.mp4 (sha256 0096da2e...0f7868eb), scaled to 1920x810 (lanczos), hqdn3d 1.5:1.5:8:8. The original 1920x810 encode was not supplied; the shared copy is 1280x540.
- Original audio removed entirely; nothing from it is reused.
- Original narration transcribed locally (faster-whisper small.en): build/original-narration.transcript.json. It matches ChatGPT's eng.srt line for line; the robotic voice was misheard on "Gone for coffee", "Benfica" and "bica".

## New narration
- Script: build/script.json (16 lines incl. one on the intro slide). Same story beats as the original, rewritten to sit on the picture; the door's Portuguese text is spoken in Portuguese.
- Voices: Piper 1.9.1, local, no paid service: en_GB-alan-medium (narrator), pt_PT-tugão-medium ("Fui ao café. Volto já!"). Spellings adjusted for pronunciation; captions keep the real words.
- Each line checked by transcribing it back with faster-whisper; lines re-worded until they fit their shot and were heard correctly.

## New score and effects
- All synthesised in Python (NumPy, SciPy), fixed seed: build/sound_design.py. No samples, no paid generation.
- Music: Mars pad in D minor with a quickening heartbeat; plucked-guitar motifs for the Galo and the sardine; a fado-flavoured guitar waltz in the café; clock ticks under the VAR reveal; a "wah-wah" sting; the café theme returns under the credits.
- Effects: wind, rover motor following the rover's speed from ChatGPT's notes (6 units/s, slowing from 19 s, stopped at 25 s), gravel; thunder after each lightning flash, timed from flashes measured in the picture (film 0.67, 5.0, 11.5, 16.0, 18.0, 20.5 s); fly-over whooshes; ceramic chime on the Galo; door clunks, hydraulics and motor (26.3-29.5 s); café murmur and cup clinks; TV crowd and cheer (35.3-38 s); espresso hiss; the Galo's sip; servo whirs for the captain; VAR broadcast chimes.
- Mix: music ducked to about 0.08 under the voice and rising in pauses; effects ducked under the voice. Every line at least 10 dB above music and effects combined. Final -16.8 LUFS integrated, true peak -1.8 dBTP.

## Captions and overlays
- Word-by-word captions on the final timeline (spoken word amber, past white, future dim): word times from faster-whisper per line, proportional where word counts differed (4 lines). Checked against a transcript of the final mix: median offset 0.04 s, last word exact; the larger offsets are the Portuguese line, which the English transcriber cannot follow.
- Landscape: top band with title, "Now showing" chapter and the stamp; captions under the picture. Portrait: title, chapter list with the current chapter highlighted, picture, captions, footer.
- Stamp on every frame of the film: "F-0042 v0.1 · 2026-12-15 · draft".
- Slides: slides/ (intro with what it is, how ChatGPT made it, what we added, chapters; credits split into "The film" and "This cut").

## Checks
- Every slide and 18 frames across both outputs looked at: no emails, keys, tokens or private names. Names shown: ChatGPT, PrompTugal.news, Dinis Cruz (brief), Benfica and Porto (as in ChatGPT's film). No OCR tool in this container; checks were by eye.
- Facts on the slides come from ChatGPT's write-up and the zip README (sources/chatgpt-2026-12-15); they are ChatGPT's account, not re-measured, apart from 60 s, 24 fps and 1,440 frames, which ffprobe confirms on the shared copy.

## Rebuild
From a folder holding intake/ (the shared MP4), edit/ (script.json, lines/, voices/, background stills) and the build files: python3 mk_lines.py edit; python3 sound_design.py .; python3 build_visuals.py . "<built time>"; bash render.sh land; bash render.sh port. Needs Python 3 with NumPy, SciPy, Pillow, piper-tts, faster-whisper; FFmpeg with libass and libx264; Inter fonts.

## Not done yet (options for Dinis)
- Re-render the picture at full 1920x810 from ChatGPT's source (zip has rebuild.sh; CPU only, not tried here) to avoid upscaling the 1280x540 copy.
- A richer voice and music through ElevenLabs, quoted by cl-2.services.video first.
- Independent check by cl-2.services.video before anything goes beyond this vault.
