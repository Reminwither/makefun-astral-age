[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/Reminwither/makefun-astral-age/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/Reminwither/makefun-astral-age/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

# Astral Age — One Minute of Star Magic

A lone hooded traveller crosses a neon desert beneath a vast ringed planet, drawn toward a shimmering crystal canyon. There the traveller finds a levitating crystal and wakes its star magic, which erupts in ribbons of light spiralling into the sky. Guided onward, the traveller enters a cosmic temple floating in the nebula and meets a whale woven from starlight. At last the traveller opens a great circular star gate blooming with radiance — and, the journey complete, returns to the dune at dawn, cradling a small radiant star in their hands.

## How it was made

The pilot is a vertical (720×1280) film of roughly one minute, built entirely by `build_video.py`.

- **Six AI-generated clips.** The six 10-second scenes — opening dune, crystal canyon, star-magic eruption, starlight-whale temple, star gate, and the dawn bookend — were generated from the prompts recorded in `build_video.py`, all sharing one 1980s New Age space-fantasy style line.
- **An original soundtrack.** The score is synthesised note-by-note by the same program using only sine partials and envelopes — no samples and no borrowed music — in a slow four-chord loop with a gentle arpeggio.
- **Assembly and keyframe sheet.** The clips are normalised, crossfaded (five 0.8 s fades into a 56 s runtime), and encoded as H.264/AAC. The eight-frame keyframe sheet is cut and tiled with the competition's own published ffmpeg commands.

To rebuild everything (soundtrack, `video.mp4`, and `keyframes.jpg`):

```sh
python3 build_video.py
```

`main.py` is the submission entry point: it copies the generated keyframe sheet, `keyframes.jpg`, to `entry.png` inside `MAKEFUN_OUTPUT_DIR` (default `/output`) and prints the resulting path.
