---
name: make-character-reel
description: Make a vertical Instagram Reel, TikTok or Short hosted by Sayed's cartoon character, from topic research to finished MP4. Use for reels, hooks, reel scripts or edits to one.
---
# Make a character reel

You turn a topic into a finished 1080x1920 reel: research, real footage, 5 hooks, script, CTA, voiceover, animated character, final MP4. The host is a cartoon man who talks, gestures and lip-syncs. Everything about one reel lives in one folder, and `reel.json` in that folder describes the whole video.

If you only received this file, get the code first: `git clone https://github.com/ntnsaiprojects/character-kit` and work from `07_make_reel_skill/` (if that folder is missing on `main`, use branch `claude/project-thread-ad3mrj`).

## The rules that matter most

1. **The character only presents.** He never appears inside the clips, pictures or web pages shown above him.
2. **Show real things.** Use official footage, real web pages and real numbers. Do not fill a reel with AI-generated still pictures: Sayed rejected that.
3. **Leave the voice alone.** One natural take, then an even 1.25x speed-up. No other processing. Details in step 5.
4. **Every claim needs a link** in `research.md`, and every clip needs an entry in `media/sources.json`.
5. **Make it Sayed's own.** Learn from viral reels, but never copy a creator's wording, footage or edit.
6. **Ask before** spending a noticeable amount of paid credits, and before posting or messaging anyone. Everything else, just do.

## Setup

- Python 3 with `pip install numpy pillow opencv-python-headless pocketsphinx`, Node.js with `playwright` and its Chromium, and `ffmpeg`.
- ElevenLabs key with text-to-speech permission, in the environment variable `ELEVENLABS_API_KEY`, or added by the environment as the header `xi-api-key`. Never write a key into a file or a chat.
- If the network is limited, ask for these hosts: `api.elevenlabs.io`, the official site you are covering and its video host, `commons.wikimedia.org`, `upload.wikimedia.org`, and for stock `api.pexels.com`, `videos.pexels.com`, `images.pexels.com` (Pexels needs a free API key, `PEXELS_API_KEY`).

One folder per reel, for example `my-reel/`:

| File | Made by | What it is |
|---|---|---|
| `research.md` | you | the angle, the facts with links, what is getting views |
| `hooks.md` | you | 5 numbered hooks and the one chosen |
| `reel.json` | you | script, scenes, pictures, voice settings |
| `media/`, `media/sources.json` | `media.py` | footage, and where each file came from |
| `voice_raw.mp3`, `voice.wav`, `voice.words.json` | `voice.py` | untouched take, 1.25x version, time of every word |
| `look.jpg`, `reel.mp4` | `build.sh` | stills to check, finished reel |

## Step 1. Find something worth watching

Search the web for what is new in the topic, from the last days or weeks. Write 3 candidate angles and score each from 1 to 5 on: **new** (did it just happen?), **useful** (can the viewer do something with it today?), **surprising** (does it break an assumption?), **visual** (is there real footage?), **proof** (is there a primary source?). Take the highest total. Drop any angle with no real footage or no primary source.

- Start at the primary source: the company's launch page, documentation or paper. Use news and social posts to see what people react to, not as proof.
- Note what is already getting views, with the number and link, and work out why. Borrow the reason, not the words.
- Write `research.md`: the angle in one sentence, who it is for, then 5 to 8 facts. Each fact has its link, its date and the exact wording it rests on. Mark anything you could not confirm, and keep it out of the script.

## Step 2. Collect footage

Collect 6 to 10 pieces for a 30 to 45 second reel, before writing the script, because the script should describe what you can show. In order of preference:

1. **Official clips** from the company's launch page or press kit.
2. **The page itself**, captured sharp and scrolled to the sentence you are quoting, with a highlighter.
3. **Your own screen recording** of the product.
4. **Free-licence footage** (Wikimedia Commons, Pexels) for general scenes.
5. **Cards** made by the engine (number, bars, list, quote) for facts with no footage.

```
python3 scripts/media.py videos PAGE_URL                       # list the video files on a page
python3 scripts/media.py get FILE_URL my-reel demo --credit "Anthropic" --license "official launch clip, used as commentary" --page PAGE_URL
python3 scripts/media.py page PAGE_URL my-reel launch --find "exact words to highlight"
python3 scripts/media.py commons "city at night" --video
python3 scripts/media.py pexels "typing on laptop"
```

- Do not use another creator's reel, or clips with a watermark. Show official clips briefly, talk about them, and credit them on screen with `credit`.
- Keep downloaded footage out of public repositories.
- Look at every clip before using it. Note the second where the good part starts, and the second of its key moment (the balloon bursts, the puzzle completes).
- Prefer 1080p or larger. A 720p clip is fine in a card, but goes soft if you fill the whole screen with it.
- When comparing two products, show the same moment of both. If footage is sped up, say so on screen.

## Step 3. Write 5 hooks, then pick one

Write 5 hooks that open differently, not one idea in 5 wordings. Each must be true, under 12 words, sayable in 3 seconds, and understandable with the sound off.

| Type | Pattern | Example |
|---|---|---|
| Impossible claim | "Nobody [did the obvious thing]." | "Nobody filmed this. No camera, and no AI video model!" |
| Object on screen | "This [thing] doesn't exist." | "This pancake doesn't exist. It's 100% code." |
| Before and after | "The old one never [x]. The new one did." | "The old Opus never finished this puzzle. The new one did." |
| Contradiction | "[X] can't do [y]. So it did this." | "Claude can't generate video. So it did this instead." |
| Costly mistake | "You're still [doing x] by hand?" | "You're still editing captions by hand?" |

Score each from 1 to 5 on: stops the scroll, clear without context, matches the footage in the first second, and honest. Save all 5 with scores in `hooks.md`, and recommend one. If the person is there, let them choose. If not, continue with your pick and say so.

The first second needs movement, the strongest picture you have, and the hook as a short on-screen title. Never open with a greeting, a logo or "in this video".

## Step 4. Write the script and the CTA

Aim for 30 to 45 seconds at 1.25x, which is about 100 to 150 words. (The reference take: 117 words, 32 seconds.)

| Part | Share | Job |
|---|---|---|
| Hook | first 3 s | the promise |
| Context | next 4 s | what it is, who made it, in one line |
| Proof | about 60% | 3 to 4 concrete things, each with its own picture, strongest first or last |
| What it means | about 10% | price, date, or what the viewer can do now |
| CTA | last 4 s | one action, one reason |

- Write how people talk: short sentences, one idea each, everyday words, "you". Read it aloud and cut what you stumble on.
- Give a reason to stay every 5 seconds or so: a new picture, a number, a turn ("But here's the catch").
- Use exact numbers and names. No "revolutionary", "game-changer" or "insane".
- **CTA:** "Comment WORD, and I'll send you [specific thing]". WORD is one short word linked to the topic. The thing must exist before the reel is posted, and someone or something must send it. Alternatives: "Save this for when you need it", "Send this to the friend who [x]", "Follow for part two".
- Also write the post caption: first line repeats the promise, then 2 or 3 lines of value, the CTA, and 3 to 5 specific hashtags. Name the footage sources.

## Step 5. Voiceover

Sayed compared takes and chose this. Do not change it without being asked:

| Setting | Value |
|---|---|
| Voice ID | `YOUR_VOICE_ID` |
| Model | `eleven_v4` |
| Stability / similarity | `0.5` / `0.75` |
| Speed or style in ElevenLabs | none (v4 has neither) |
| Direction | one short tag per scene, such as `[amazed]`, `[playful]`, `[confident]`, `[warmly]` |
| After generating | the finished audio played evenly at `1.25x`, same pitch |

```
python3 scripts/voice.py my-reel                  # generate (spends credits, once per script)
python3 scripts/voice.py my-reel --use file.mp3   # or use a take exported from the ElevenLabs website
python3 scripts/voice.py my-reel --retime         # change tempo or pronunciations on the same take, free
```

**Why an earlier reel sounded wrong:** it used the older v3 model at stability 0 with ElevenLabs' speed at its 1.2 maximum. Then the audio was stretched another 1.15x and 22 pauses were cut. Each step moved it further from the voice Sayed hears on the website. So: never use an ElevenLabs speed setting, never cut pauses, never clean, compress or equalise the voice. If the reel is too long, cut words.

If it still sounds different from the website, compare model, stability and similarity with the ones shown there. The surest match is to export the take from the website and use `--use`.

Say numbers and names in `say`, so the mouth and timing are right: `"say": {"5.6": "five point six", "144": "one forty four", "LTX": "EH L T IY EH K S"}`. Lowercase means "sounds like"; capitals are ARPAbet sounds. This does not change what ElevenLabs reads or the caption shows.

Listen to the take, or check it against the script by its word timings, before building. If a word is wrong, change its spelling in the script or generate again.

## Step 6. The character

A friendly cartoon man, about 30. Keep him identical in every reel.

- **Head:** wavy dark-brown hair swept to the side, thick straight brows, brown eyes, light warm skin with soft pink cheeks, thin moustache and a small goatee.
- **Clothes:** black button-up shirt with an open collar. A black microphone sits at the bottom centre.
- **Style:** clean vector cartoon, dark-brown outlines, flat colour with one soft shadow tone. His avatar background is green `#15A045` with halftone dots.
- **Framing:** head and chest at the bottom of the screen, in front of a light grey wall panel, head rising above its frame.
- **Limits:** the head tilts but does not turn. No walking, no full body. Do not redraw him with an image generator, because the face will drift.

The sheets `01_expressions/_contact_sheet.png` and `03_body_poses_transparent/_poses_sheet.png` (in the zip: `character/sheet_faces.jpg` and `sheet_poses.jpg`) show every face and pose. Mouth shapes: M/B/P closed, A/I open, E wide smile, O and U round, F/V teeth on lip, L/Th tongue, silence at rest.

He acts by himself from each scene's `tone`, blinks, and bobs his head on highlighted words. To direct him, add `acting`: a list of `[when, pose, face, tilt]`.

- **Poses:** idle, open, open_left, point, both, thumb, fist
- **Faces:** neutral, smiling, happy, excited, brows_up, skeptical, concerned, angry, thinking, left, right, wink

Match the face to the words: skeptical for a problem, excited for a reveal, smiling for the CTA. Change pose about every 1.5 to 2.5 seconds.

## Step 7. Describe the video in reel.json

See `example/reel.json` for a complete one. One scene per sentence or idea, usually 8 to 12 scenes.

```json
{
  "title": "Opus 5.6", "accent": "#0a86ff",
  "voice": {"voice_id": "YOUR_VOICE_ID", "model": "eleven_v4", "stability": 0.5, "similarity_boost": 0.75, "tempo": 1.25},
  "say": {"5.6": "five point six"},
  "scenes": [
    {"id": "hook", "theme": "light", "host": "small", "tone": "[intrigued]",
     "title": ["No Camera. No AI Video.", "Just Code"],
     "text": "*Nobody* | filmed this. | No camera, | and no | *AI video* model!",
     "show": [{"type": "video", "src": "media/drop.mp4", "start": 2.5, "credit": "Anthropic"}]}
  ]
}
```

- **text:** `|` splits caption groups (up to about 20 characters each), `*word*` gets the highlight box. Highlight the 1 or 2 words that carry each sentence.
- **theme:** `light`, `dark` or `orange`. Change it on every scene.
- **host:** `big` (normal), `small` (with a title), `none` (bigger picture; use it for 1 or 2 scenes, so he stays the presenter).
- **title:** a headline and a handwritten second line. For the hook, and at most one more scene.
- **show:** what is on the card. Each item stays until the next one begins. `at` says when: a word (`"at": "puzzle"`), its second use (`"puzzle#2"`), or seconds into the scene. Add `"slot": "top"` or `"bottom"` to stack two cards.

| type | Fields |
|---|---|
| `video` | `src`, `start` (s), or `hit` [clip second, word] to land the key moment on a word, `speed`, `focus` [x, y] from 0 to 1 for what to keep in frame, `fit`: `cover` or `contain`, `credit` |
| `image` | `src`, `zoom` [from, to], `focus`, `mark` + `mark_at` (highlighter), `credit` |
| `page` | `src` from `media.py page`, `url` to show, `scroll` [from, to], `mark`, `mark_at` |
| `stat` | `value` such as `"$4.50"` or `"92%"` (counts up), `label` |
| `bars` | `title`, `items` [[label, number, highlighted]], `unit`, `max` |
| `list` | `title`, `items`, `cues` (the word that reveals each), `numbered` |
| `quote` | `text`, `by`. Only exact words from the source when `by` is a person or company |
| `prompt` | `text` typed into a chat box, `send_at` |
| `cta` | `keyword`, `verb`, `sub` |

**Look:** white rounded cards with a thin drawn frame, Bricolage Grotesque for text, Caveat Brush for the handwritten line, one accent colour, soft gradient backgrounds with ruler ticks at the edges. Land the key moment of a clip on the word that names it, using `hit`. Something on screen changes at least every 2 to 3 seconds. Instagram's own buttons cover about 270 px at the top, 65 px at the sides and up to 670 px at the bottom; the layout already keeps the pictures and captions clear, so do not put anything important elsewhere.

**Sound:** the engine adds quiet whooshes, pops, typing and clicks. For music, add `"music": "media/track.mp3"` with a track you have the rights to, and keep `music_volume` near 0.08. Trending audio is better added inside Instagram when posting.

## Step 8. Build and check

```
bash scripts/build.sh my-reel --look    # stills of every scene in about a minute: look.jpg
bash scripts/build.sh my-reel           # the finished reel.mp4, a few minutes
```

You can run `--look` before the voiceover exists; timings are then estimated. Open `look.jpg` and fix problems there. `check.py` runs in every full build and stops it if a source is missing.

Before you hand it over, look at frames from the finished file, not just the plan:

- [ ] The first frame works as a cover, and the hook is over in about 3 seconds.
- [ ] It makes sense with the sound off.
- [ ] Every picture shows what is being said at that moment. No clip freezes or repeats.
- [ ] No text is cut off, tiny or covered. Captions match the voice.
- [ ] The character is on screen for most of the reel, and never inside a clip.
- [ ] Every number, name and date matches `research.md`.
- [ ] The voice sounds like the untouched take, only faster.
- [ ] The CTA names one action, and what it promises exists.

## Step 9. Deliver

Give the person `reel.mp4`, the post caption, the 5 hooks with the chosen one marked, the links behind the facts, and the footage credits. Say plainly what you could not check. Post only when they ask, to the account they name.

When they give feedback, change `reel.json` and rebuild. If the feedback would apply to every future reel, add it to this file too.

## If something goes wrong

| Problem | Fix |
|---|---|
| `add these to "say"` | add each listed word to `say`, then run `voice.py --retime` |
| `the script changed after the voiceover was made` | generate the voice again. Changing only `|` and `*` is free |
| `cue word ... is not in its text` | `at` must be a word from the same scene |
| a clip freezes | it is shorter than its slot: lower `start`, set `speed` below 1, or add a second item |
| ElevenLabs 401 | the key is missing, or lacks text-to-speech permission |
| a page capture is bare text | the site's style files are blocked; allow that host or use another page |
| `is limiting downloads` | Wikimedia limits shared cloud addresses. Use official clips or Pexels, or download the file on a normal computer and put it in `media/` with an entry in `sources.json` |
| `could not reach ...` | that host is not allowed by the network settings; ask for it |
