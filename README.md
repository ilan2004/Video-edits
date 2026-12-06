# Hike edit

Short film edit of the hike, cut to the Malayalam voiceover.

- `footage/` – all original clips (deduplicated), named by camera file name
- `audio/voiceover_malayalam.m4a` – voiceover/music track used for the edit
- `reference/` – original reference video the audio came from
- `scripts/` – ffmpeg/Python build scripts, LUTs (`luts/`) and title fonts (`fonts/`, SIL OFL)
- `exports/` – rendered versions
  - `hike_story_v3_raw.mp4` – no colour grade, no text
  - `hike_story_v3_cine_film.mp4` – CINE film grade (LUT + halation + grain) with titles

  - `ray_edit_raw.mp4` / `ray_edit_cine_film.mp4` – 1:56 edit to "Ray" (Sushin Shyam) with sound design

Render: `python3 scripts/build7.py raw|cine` then `python3 scripts/sfx.py` for the sound mix (`audio/ray_edit_final_mix.wav`).
Short edit: `python3 scripts/build6.py raw` or `python3 scripts/build6.py cine`.
iPhone HDR (HLG) clips are tone-mapped to SDR before editing.
