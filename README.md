# Hike edit

Short film edit of the hike, cut to the Malayalam voiceover.

- `footage/` – all original clips (deduplicated), named by camera file name
- `audio/voiceover_malayalam.m4a` – voiceover/music track used for the edit
- `reference/` – original reference video the audio came from
- `scripts/` – ffmpeg/Python build scripts, LUTs (`luts/`) and title fonts (`fonts/`, SIL OFL)
- `exports/` – rendered versions
  - `hike_story_v3_raw.mp4` – no colour grade, no text
  - `hike_story_v3_cine_film.mp4` – CINE film grade (LUT + halation + grain) with titles

Render: `python3 scripts/build6.py raw` or `python3 scripts/build6.py cine`.
iPhone HDR (HLG) clips are tone-mapped to SDR before editing.
