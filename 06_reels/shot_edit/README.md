# Shot Edit reel

A 1080×1920 motion-graphics reel with the kit character as the host. 13 scenes, word-by-word captions, lip-sync and sound effects.
The kit character is only the presenter; the clips show other people.
The clips are AI-generated photos of fictional people, moved and edited in code. Layout, character and sounds are original.

| File | What it does |
|---|---|
| `script.json` | The words. `\|` splits caption groups, `*stars*` highlight a word. |
| `voice.py` | Makes the voiceover in your ElevenLabs voice, with timings. |
| `tighten.py` | Shortens long pauses in the voiceover and lifts the pace, keeping timings in step. |
| `align.py` | Matches each word to the audio for tight lip-sync. |
| `timeline.py` | Turns the timings into scene cuts, lip-sync and gestures. |
| `photos.py` | Cuts the generated picture sheets into `photos/` and traces the shapes the reel outlines. |
| `art.js` / `app.js` | Photo framing and camera moves / the layout and animation. |
| `sfx.py` | Sound effects and the final audio mix. |
| `build.sh` | Runs everything: `./build.sh out.mp4 voice` |

```
python3 voice.py --list
python3 voice.py --voice VOICE_ID voice --model eleven_v3 --stability 0 --speed 1.2
python3 tighten.py voice voice_tight --gap 0.14 --floor -34 --target 34.6
python3 align.py voice_tight
./build.sh reel.mp4 voice_tight
```
`tone` in `script.json` directs the emotion of each scene.

Presenter only, with a transparent background: `python3 timeline.py --align voice_tight.json --presenter`, then `node render.js frames`.

To change a clip, replace its picture in `photos/` with one of the same size. If the subject moves, adjust `AT`, `LOGO` (in `art.js`) or the outlines in `photos.py`.

Needs Python 3 with `pillow numpy opencv-python-headless pocketsphinx`, Node.js with `playwright`, and `ffmpeg`.
If you reword the script, keep the words that scenes are timed to (see `at(...)` in `timeline.py` and `wt(...)` in `app.js`).

Fonts: Bricolage Grotesque, Caveat Brush and Inter (SIL Open Font License).
