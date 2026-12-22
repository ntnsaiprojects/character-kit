# Shot Edit reel

A 1080×1920 motion-graphics reel with the kit character as the host. 13 scenes, word-by-word captions, lip-sync and sound effects.
The kit character is only the presenter; the clips show other people.
All artwork and sounds are original and drawn in code.

| File | What it does |
|---|---|
| `script.json` | The words. `\|` splits caption groups, `*stars*` highlight a word. |
| `voice.py` | Makes the voiceover in your ElevenLabs voice, with timings. |
| `tighten.py` | Shortens long pauses in the voiceover and lifts the pace, keeping timings in step. |
| `timeline.py` | Turns the timings into scene cuts, lip-sync and gestures. |
| `art.js` / `app.js` | The illustrations / the layout and animation. |
| `sfx.py` | Sound effects and the final audio mix. |
| `build.sh` | Runs everything: `./build.sh out.mp4 voice` |

```
python3 voice.py --list
python3 voice.py --voice VOICE_ID voice
python3 tighten.py voice voice_tight
./build.sh reel.mp4 voice_tight
```
Needs Python 3 with `pillow numpy opencv-python-headless`, Node.js with `playwright`, and `ffmpeg`.
If you reword the script, keep the words that scenes are timed to (see `at(...)` in `timeline.py` and `wt(...)` in `app.js`).

Fonts: Bricolage Grotesque, Caveat Brush and Inter (SIL Open Font License).
