---
name: vault-recipe
description: >-
  Build a cinematic 3D "vault" film (a round bank-vault door in macro, one continuous 14.9s shot) where a voice
  says the skill is locked inside and tells you to watch the dial; the dial rests three times on digits the voice
  never says, then the camera dives through the last digit into the lock, the fence drops, the door swings open and
  flies into a gold case. The three digits are the comment keyword. Use when the user wants a vault/lock/safe film,
  a "comment the three numbers" reel, a combination-dial animation, or a cinematic 3D reel with a hidden-answer game.
  Companion to the 3d-animator skill (shares kit/, render.mjs, mix.py). Requires Node 20+, ffmpeg, Python 3 +
  numpy, Google Chrome, and a voice take + music bed.
license: MIT
compatibility: Requires Node.js 20+, ffmpeg, Python 3 with numpy, Google Chrome, and (optionally) an ElevenLabs API key. Works on macOS/Windows/Linux. This skill's folder must be copied as-is; run ./setup.sh once.
metadata:
  opencode/autoinvoke: "false"
  version: 1.0.0---

# Vault Recipe

This folder is the real project behind the vault reel: the same code, timeline, camera and sound mix as the posted
film. Nothing here is a simplified demo. The only change is the combination (the sample is not the reel's), so pick
your own three digits. Follow the steps in order and you get the same 14.9-second film, then change the words and the
world to make your own.

## Quick start

1. `./setup.sh` (installs three.js 0.187 + puppeteer-core and copies DIN Condensed / DIN Alternate fonts; on
   non-Mac use any bold condensed font with those file names).
2. On Windows/Linux set `CHROME_PATH` to your Chrome.
3. Set your digits in ONE place: `CODE` near the top of `src/shots/vault.js`.
4. Read `RECIPE.md` fully, then run its steps in order (voice -> word timing -> picture -> render -> sound).

## Prerequisites

- A Mac or PC with Google Chrome, Node 20+, ffmpeg and Python 3 with numpy (`pip install numpy`).
- A voice take (step 2) and a music bed (step 5) — not included; use your own.

## The method (summary)

- **Script (32 words):** "They locked the skill in a vault. Three numbers. Watch the dial... There... There... Got
  it. I'm in. No Blender. Just Claude Code. Comment the three numbers. I'll send you the skill."
- The voice never says the answer; the viewer must look. The call to action IS the game.
- Three rests on the dial (4.73 / 5.60 / 6.40 s), never a fourth. No other numeral anywhere (write THREE as a word).
- Dial rests: 4.73 / 5.60 / 6.40 s, each held 18-19 frames; turns go one way, then the other, then back.
- Inside the lock: three brass wheels with one gate each, a fence, a bolt. Camera dives through the last digit.
- Door 0.4 thick; lock deeper than the door. Room: walls of deposit boxes, pedestal, gold case CLAUDE CODE, three
  plates: COMMENT THE THREE NUMBERS / ? ? ? / I'LL SEND YOU THE SKILL.
- Colours: steel 0x5f6a71, brass 0xb08d4a, ivory #F4EBD6, amber #FFB34D, red #FF4A36, green #7DF0A0.
- Camera: 26 moves (snap/whip 3-7 frames + drifting holds). `rush` (accelerating) is the dive. First move starts
  on frame 0.
- Calm stretch 4.2-7.0 s so digits stay readable.

## Word timing (step 3)

- `whisper sound/voice.mp3 --model small.en --word_timestamps True --output_format json --output_dir out`
  (pip install openai-whisper), then `python3 tools/voice_words.py sound/voice.mp3 out/voice.json`.
- Whisper can be 0.3s off on whispered words; verify against `python3 tools/level_curve.py sound/voice.mp3 4.0 7.0 2`.
- Type starts into `src/shots/tlv.js` (`V = { they: 0.06, locked: 0.30, ... }`). `T0` = voice start (0.10s),
  `END` = short ending length. Keep a real pause before each "There"/"There"/"Got it" (dial needs ~0.2s to turn and
  18 frames to read).

## Render

```
node tools/moves.mjs vaultp                 # lists moves/holds, writes out/vaultp_kf.json
node render.mjs --shots=vaultp --video --n=16 --crf=15 --out=out/silent.mp4   # --n=4 for preview
python3 tools/screenmotion.py film=out/silent.mp4
```

Two endings: `vaultp` (14.9s, posted) and `vault` (13.5s, stops on I'LL SEND YOU THE SKILL). Build `vault` with
`node tools/moves.mjs vault` and `--shots=vault`, mix with `KF=out/vault_kf.json`.

Check: `ffmpeg -i out/silent.mp4 -vf blackdetect=d=0.03 -f null -`.

## Sound (tools/mix_film.py)

```
SFX_DIR=~/Music/SFX BED=sound/bed.mp3 BED_START=30 python3 tools/mix_film.py out/tmp out/silent.mp4 out/vault.mp4
```

- Voice uncut on top (peak -3 dB), bed at -12 dB ducked under voice, master -14 LUFS.
- Effects placed from `out/vaultp_kf.json`: air on every camera move, one clack 0.06s BEFORE each landing word.
- Dial ratchet = one tick per digit passing the window (buzzes at speed, slows tick-by-tick into every stop); slow
  ticks lower and louder; a band of air follows the dial speed. Ratchet sits level with the bed in gaps, drops 5 dB
  under voice.
- Each stop = lock clack + metal + low thud + one note (E, A, E) and its lamp goes green. Riser into first stop cut
  dead by it; ratchet zip carries each fast turn. Three question marks play the three notes again.
- Opening: hit with tail as camera lands, clack on "locked", heavy lamp on "skill", power-down hit on "vault".
- Tones synthesized in A and E (key of bed). If bed is another key, change `A4, E5, ...` at top.
- Knobs (env vars): `WHISPER` (lift of whispered phrase; reel uses 8), `CLG` (-6), `DUCK` (5), `BODY` (-13),
  `ZIP` (-8), `RISE` (-13), `VB` (-14), `QN` (-19).
- SFX_DIR samples it looks for (any similar files work; keep names or edit `SRC`): `LOCK/gun click.wav`,
  `LOCK/dial clicks.mp3` (three clean clicks in 0.2s); `UI KIT/03 CLICK/` switch flip/click/button press;
  `UI KIT/07 CARTOON/` heavy lights on, door slam, metal opening, wind-up ratchet; `REEL KIT/01 WHOOSH/` three short
  whooshes; `REEL KIT/02 IMPACT/` bass hit, soft/metal impact, cinematic impact, power-down hit;
  `REEL KIT/03 RISER/` one riser; `REEL KIT/08 CAMERA/` one gun cock. Missing files are replaced by synthesized
  stand-ins (script prints which), so the mix always finishes; real samples sound better.
- Script prints, word by word, whether the voice is on top. Fix any word where an effect is louder.

## 9:16 reel (step 6)

The film is 16:9. The posted reel shows it playing on a laptop screen held by hand: use `kit/present/laptop_reel.sh`
from the 3d-animator skill with your own laptop photo (see its `references/present.md`). First 2 seconds must say what
made it ("No Blender. Just Claude"). Check on the 1080x1920 file that each digit is sharp and larger than the caption.

## Make it yours (step 7)

Keep the method, change what is seen: hide three things the voice never says and make them the comment. Other worlds
with the same mechanics: a safe, a lock on a suitcase, a slot machine, a lift's floor display, a departure clock.
Change `CODE`, then `V` for your take, then the words and plates in `vault.js`, and render again. If you answer
comments with a bot, accept the digits in order with anything that is not a digit between them. Watch every render on
a phone with sound before posting.

## References

- Full step-by-step instructions: `RECIPE.md` in this folder.
- Engine: `src/film.js` (every frame `renderAt(t)`, pure function of time).
- Scene/camera: `src/shots/vault.js` (and `vaultp.js` for the posted ending).
- Word timings: `src/shots/tlv.js`.
- Render: `render.mjs`, `tools/moves.mjs`, `tools/screenmotion.py`.
- Sound: `tools/mix_film.py`.
- Setup: `setup.sh`, `package.json`.
- Companion skill: `3d-animator` (kit/, render.mjs, present/) — this recipe reuses its kit.

## Mistakes to avoid (from the recipe)

- The dial is already spinning on frame 0 and spins free again after the lock gives; three rests, never a fourth.
- No other numeral anywhere: write THREE as a word.
- Nothing keeps a found digit on screen after its rest.
- The cover frame shows no rest, and no file/folder/caption carries the digits.
- Avoid 6 next to 9 and avoid repeating a digit.
- Each stop = lock clack + metal + low thud + one note (E, A, E), lamp goes green.
- Voice at natural speed; fix timing with pauses/separate takes, never time-stretching or pitch changes.
- If a word sounds croaky, check that word's take first and re-generate before touching the edit.
- Keep each take's natural tail (trimming at -40 dB cut a final "t").
- Sound effects in the 1-8 kHz band; phone speakers play almost nothing below 200 Hz.
- Measure a continuous layer against the MUSIC, not only the voice.
- Watch every render on a phone with sound before posting.