# Character Kit

Everything made for the cartoon avatar: expressions, body poses, animation videos and the scripts that build them.

## Folders

| Folder | What's inside |
|---|---|
| `01_expressions/` | 34 expressions, full 2000×2000 PNG, original green-circle background. `_contact_sheet.png` shows them all. |
| `02_expressions_transparent_heads/` | The same 34 expressions as head-only cut-outs (transparent PNG, 890×1090). Use for swapping faces in an editor. |
| `03_body_poses_transparent/` | 10 upper-body poses with hands (transparent PNG, 2400×2200): idle, open palm, point up, thumbs up, point left, point right, shrug, wave, both hands open, fist. |
| `04_videos/` | `preview_explainer_1080p.mp4` (demo over a placeholder slide), `character_transparent.webm` (transparent background, for CapCut / web / most editors), `face_only_talking_demo.mp4`. |
| `05_source/` | Scripts to change expressions and make new animations. |
| `06_reels/` | The first reel made with the character. |
| `07_make_reel_skill/` | The full reel workflow for an agent: research, hooks, script, voice, footage and video. Start with its `SKILL.md`. `package.sh` packs it for sharing. |

## Expression names

- **Mouth shapes (lip-sync):** base, mouth_rest, mouth_mbp, mouth_mid, mouth_open, mouth_wide, mouth_o, mouth_u, mouth_ee, mouth_fv, mouth_l, mouth_smile_closed
- **Eyes:** blink, eyes_half, eyes_happy, eyes_wide, eyes_left, eyes_right, eyes_up, eyes_down, eyes_wink
- **Emotions:** brows_raised, surprised, laughing, thinking, skeptical, concerned, determined, confident, explaining, excited, sad, shocked, curious

Common lip-sync mapping: M/B/P → mbp · A/I → open · E → ee · O → o · U/W → u · F/V → fv · L/Th → l · silence → rest.

## Not included (to keep the repo small)

- **ProRes MOV with transparency** (200 MB, over GitHub's file limit). Rebuild it from the frames with the `ffmpeg` command below.
- **Head image cache** (`05_source/animation/heads/`). `animate.py` re-creates it automatically the first time it runs (about 2 minutes).

## Making a new animation

Needs: Python 3 with `pillow numpy opencv-python-headless`, Node.js with `playwright` (Chromium), and `ffmpeg`.

1. Open `05_source/animation/animate.py` and edit `SCRIPT` — each line is
   `(start_sec, end_sec, dict(pose=..., face=..., talk=True/False, mouth=..., tilt=...))`.
   - poses: idle, open_palm, point_up, thumbs_up, point_left, point_right, shrug, wave, both_open, fist_pump
   - faces: n (neutral), r (brows up), h (happy eyes), l (look left), rt (look right), k (thinking), w (wink)
2. Render frames:
   ```
   python3 05_source/animation/animate.py out_folder
   python3 05_source/animation/animate.py out_folder --audio voiceover.wav   # mouth follows your voice
   ```
3. Encode (transparent video):
   ```
   ffmpeg -framerate 30 -i out_folder/frames/f%05d.png -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le character.mov
   ```
   Then add your voiceover track in your video editor.

Make the script's total length match your voiceover. The mouth follows loudness, not exact words.

## Changing the face

`05_source/expressions.py` holds every mouth / eye / brow setting as numbers. Edit or add an entry, then run:
```
python3 05_source/build.py output_folder
```

## Limits

- Head tilts but doesn't turn sideways; no walking or full-body shots.
- Hands are flat cartoon shapes — new hand poses are added in `05_source/animation/body2.py`.
