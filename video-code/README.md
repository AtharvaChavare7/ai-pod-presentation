# AI Pod session videos: source code

Each video is a Python script that draws every frame in code (Skia) and pipes the frames to ffmpeg to make the MP4. Change the code, run the script again, and you get a new MP4.

| File | Video | Slide |
| --- | --- | --- |
| `v1.py` | Before/after: same prompt, cards A and B | 2 |
| `v2.py` | Markdown in 30 seconds | 4 |
| `v3.py` | How AI picks a skill (the book shelf) | 8 |
| `v4.py` | MCP: one plug for every tool | 10 |
| `v5.py` | The stack: intern becomes teammate | 13 |
| `v6.py` | Sample end-to-end workflow | 14 |
| `art.py` | Still images: cover art, intern figure, three icons | 1, 3, 13 |
| `lib.py` | Shared kit: colours, fonts, springs, icons, cards, renderer | all |
| `fonts/` | Inter and DejaVu Sans Mono (both free to share) | all |

## Setup (once)

1. Install Python 3.10 or newer.
2. Install ffmpeg and make sure `ffmpeg` runs from a terminal. On Windows: `winget install ffmpeg`.
3. Install the two Python libraries:

```
pip install skia-python numpy
```

## Render

From this folder:

```
python v1.py
```

The MP4 and a still frame for the slide thumbnail land in `out/`. Each video takes about a minute.

To check one moment without rendering the whole video, pass times in seconds. You get PNG frames instead:

```
python v1.py 20 30
```

## What to edit

- **Words:** search the script for the text you see on screen, e.g. `"What changed?"` in `v1.py`, and change the string.
- **Timing:** every element has its own start and end times in seconds, e.g. `fade(t, 0.2, 1.0, 3.2, 3.8)` fades in from 0.2s to 1.0s and out from 3.2s to 3.8s. `DUR` at the top of each script is the total length.
- **Colours:** at the top of `lib.py`. `BLUE` is the brief (.md), `AMBER` the playbook (Skill), `MINT` the badge (MCP).
- **Motion feel:** `eo()` in `lib.py` is the default critically damped spring (no bounce), following the apple-design skill; `spring_b()` adds a small bounce for momentum moments, such as the icons dropping in `v5.py`.
- **The fake demo (`v6.py`):** `ASK` is the prompt typed in the chat, and `STEPS` holds the three status rows. Edit these to match your real workflow.

## Putting a new version in the deck

Open the deck, select the video on its slide, and replace it with the new MP4 from `out/`. Or ask Claude to swap it for you.
