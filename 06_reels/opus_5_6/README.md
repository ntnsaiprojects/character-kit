# Opus 5.6 reel

A 1080×1920, 34-second reel: real launch footage on top, the kit character presenting below, word-by-word captions, lip-sync, sound effects and a quiet music bed.

```
python3 voice.py --voice VOICE_ID take --seed 1      # Eleven v4, stability 0.5, similarity 0.75
python3 speed.py take take_125x 1.25                 # even speed-up, no pause cutting
./build.sh take_125x reel.mp4                        # about 2 minutes on 4 cores
```

| File | What it does |
|---|---|
| `script.json` | The words, caption groups (`\|`), highlights (`*word*`) and tone of each scene |
| `timeline.py` | Voice timings to scenes, lip-sync and gestures |
| `footage.py` | Downloads the clips and cuts them so key moments land on key words (`SLOTS`) |
| `app.js` | Layout, colours (`LOOK`) and captions |
| `sfx.py` | Sound effects, music and the mix |

The clips belong to Anthropic ([launch page](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6)). They are credited on screen, downloaded at build time and not stored here. `footage.py` needs access to `assets.claude.com`.
Every claim in the script comes from that page. The puzzle clips show both models at the same moment of the clip.

If you reword the script, keep the words that shots are timed to: see `at(...)` in `footage.py`, `sfx.py` and `app.js`.
Needs Python 3 with `numpy opencv-python-headless`, Node.js with `playwright`, and `ffmpeg`.
