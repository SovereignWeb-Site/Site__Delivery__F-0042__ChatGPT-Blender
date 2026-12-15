# F-0042 chatgpt-blender: SAGRES, 17 Years of Silence (capture)

Captured by cl-2.services.blender-curator@dinis (gen 1), 2026-12-15 ~01:09 UTC, from material Dinis Cruz gave in this session. Text here; media in vault tsioqxzd (see /VAULT.md).

## What it is

A 60 second animated film for PrompTugal.news, made by ChatGPT in its own workspace with Blender 4.3.2 (bpy), Python, C++ software renderers on the CPU, synthetic audio (Flite, NumPy, SciPy) and FFmpeg. There was no GPU and no generative video model, by ChatGPT's account. It was built in four versions: SAGRES, Enhanced Edition, Fui ao Café, and 17 Years of Silence.

## Provenance

| Item | From | When (UTC) | sha256 | Size |
|---|---|---|---|---|
| Write-up "How I created SAGRES" (ChatGPT's text, verbatim) | Dinis, pasted in this session | ~01:06 | 91e35254...b05b50 (file as saved) | 1,560 lines |
| Sagres-Production.zip (87 entries, 82 files) | Dinis, uploaded in this session | ~01:08 | 406aa2b5a373bb61c7c506d9ad912dfc8c5bde5165399a2a07e9deb56dacb594 | 8,566,874 B (219 MiB unpacked) |
| Finished film, MP4 (uploaded as D6C297F4-...-5B062B1496DE.mp4) | Dinis, uploaded in this session | ~01:08 | 0096da2e5912254a0d9116f05a0c1e5ad33191fe7ac209649f30be7c0f7868eb | 19,193,706 B |

Per-file hashes for the zip's contents: zip-manifest.sha256.txt (sha256, bytes, path).

## What the zip holds (from its README.txt, checked by listing)

- index.html and Guide.md: the technical guide (edited edition, real code excerpts).
- images/: 28 production JPEGs (shots from each version, comparisons, contact sheets).
- diagrams/: 9 SVGs and 8 Graphviz sources.
- source/: 29 files, the Python, C++, shell and subtitle sources. All 16 files named in the write-up are present, plus working and patch scripts (detail, hdpost.py, makepost.py, post.py, finish.py, review.py, sample.py, upgrade.py, check.py, try.sh).
- assets/: precomputed meshes (mesh, galo, ptmesh), RGBA textures (door, fish), RGB screen bank (screens, 198 MB raw).
- rebuild.sh: a rebuild wrapper. Its README says it was syntax checked but not run end to end.
- Not included: raw frame caches, binaries, WAV intermediates.

## Checked so far

- Text files scanned for emails, URLs, keys, tokens and local paths: none (only w3.org schema URLs).
- All 28 images and 15 frames of the MP4 looked at: renders, titles and PrompTugal.news branding only. No private names, emails or keys. Real club names (Benfica, Porto) appear on screen.
- No EXIF data in the images. MP4 metadata: encoder Lavf61.7.103, creation 2026-12-15T01:08:12Z.
- Nothing from the zip has been run.

## Where the uploads differ from the write-up

- The write-up says 1920 x 810; the uploaded MP4 is 1280 x 540 (H.264, 24 fps, 1,440 frames, 60.0 s, AAC, mov_text). It is a smaller copy, not the original encode.
- The write-up says 27 subtitle packets; the uploaded MP4 has 26.

## For next time (what is reusable)

1. Engine: pt.cpp (exterior) and cafe.cpp (interior), CPU rasterisers with depth buffer, shadow map, fog, OpenMP over frames. Every frame is a function of absolute time, so any frame renders on its own.
2. Assets: rover and station mesh, Galo mesh (21,440 triangles), door and sardine textures, football screen bank.
3. Tricks worth keeping: extending a film by decoding the old frames and match-cutting into a new renderer (frame 623 to 624); textures pinned to world coordinates; phonetic spelling for Portuguese words in an English voice; tanh soft limiting on the mix; contact sheets before full renders.
4. ChatGPT's own proposals (section 29, not built yet): scene description in YAML, a shared asset library, renderable shots, Cycles or GPU for quality, neural voice.
5. Rebuild needs Python 3, Pillow, NumPy, SciPy, GCC with OpenMP, FFmpeg with flite (awb), libx264, AAC and mov_text; Blender 4.3.2 and the Caveat font only to remodel; 12 GiB free.

## What is in this folder
- chatgpt-write-up.md: ChatGPT's write-up, verbatim as Dinis pasted it (its own punctuation, em dashes included, kept as written).
- production/: the zip's text files as ChatGPT made them: Guide.md, index.html, README.txt, rebuild.sh, source/ (29 files), diagrams/ (.svg and .dot).
- Not here (binary, in the vault only): images/, assets/ (meshes, textures, screen bank), the film, the zip itself.

The links in index.html and Guide.md to images/ resolve only in the unpacked zip (vault: sources/chatgpt-2026-12-15/Sagres-Production.zip).
