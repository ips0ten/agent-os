# Recipe: the Vault film ("The combination is in this video")

This folder is the real project behind the vault reel: the same code, timeline, camera and sound mix. Nothing here is a simplified demo. The only change is the combination: the sample here is not the reel's, so pick your own three digits. Follow the steps in order and you get the same 14.9-second film. Then change the words and the world to make your own.

What the film is: a round bank vault door in macro, one continuous shot. A voice says the skill is locked inside and tells you to watch the dial. The dial rests three times, each time on one digit the voice never says. Then the camera dives through the last digit into the lock, the fence drops, the door swings open and the camera flies in to a gold case. The three digits are the comment keyword, so people have to watch again to play.

## 0. What you need

- A Mac or PC with Google Chrome, Node 20+, ffmpeg and Python 3 with numpy (`pip install numpy`).
- On Windows/Linux set `CHROME_PATH` to your Chrome.
- A voice take (step 2) and a music bed (step 5). These are not included: use your own.

Setup, once: `./setup.sh` (installs three.js 0.187 + puppeteer-core and copies the DIN Condensed / DIN Alternate fonts that every Mac has; elsewhere use any bold condensed font with those file names).

Ask Claude Code: "Read recipes/vault/RECIPE.md, then build my vault film." It will run the steps below for you.

## 1. The script (32 words)

> They locked the skill in a vault. Three numbers. Watch the dial... There... There... Got it. I'm in. No Blender. Just Claude Code. Comment the three numbers. I'll send you the skill.

Rules that made it work:
- The voice gives an instruction ("Watch the dial") and then reacts ("There... There... Got it"), but never says the answer. The viewer has to look.
- The call to action IS the game: the answer is what people comment.
- "I'm in" is a thing the picture does: the camera goes into the lock.

**Rules that keep the game honest** (break one and the answer leaks or has two readings):
- The dial is already spinning on frame 0 and spins free again after the lock gives. Three rests in the whole film, never a fourth.
- No other numeral anywhere: write THREE as a word.
- Nothing keeps a found digit on screen after its rest.
- The cover frame shows no rest, and no file, folder or caption carries the digits.
- Avoid 6 next to 9 and avoid repeating a digit.

Set your digits in ONE place: `CODE` near the top of `src/shots/vault.js`. Every dial angle, and the sound of every tick, is computed from it.

## 2. The voice: one take, never cut

- ElevenLabs, voice "Liam - Energetic, Social Media Creator", model Eleven v4. Paste the whole script in ONE request, with the three dots where they are.
- Save it as `sound/voice.mp3`. Do not chop or speed up the voice: the picture follows the voice, never the other way round.
- The take behind the reel whispers "Watch the dial... There...". That suits the moment but is too quiet under music, so the mix can lift that phrase (step 5, `WHISPER`).

## 3. Time every word (this is what makes the dial stop on the word)

- `whisper sound/voice.mp3 --model small.en --word_timestamps True --output_format json --output_dir out` (pip install openai-whisper), then `python3 tools/voice_words.py sound/voice.mp3 out/voice.json` lists each word with Whisper's time and the nearest rise in level.
- Whisper can be 0.3 s off, and whispered words are the worst. Read the real start of every word that lands something off the loudness curve: `python3 tools/level_curve.py sound/voice.mp3 4.0 7.0 2`, take the first step where the bar jumps, and use Whisper only for the order.
- Type the starts into `src/shots/tlv.js` (`V = { they: 0.06, locked: 0.30, ... }`). `T0` = when the voice starts in the film (0.10 s). `END` = the length of the short ending.

Everything else (dial, lamps, door, camera moves, sound effects) is computed from these times, so a new take only needs a new `V`. Keep a real pause before each of "There", "There" and "Got it": the dial needs about 0.2 s to turn and 18 frames to be read.

## 4. Picture: scene + camera (src/shots/vault.js)

- Engine `src/film.js`: every frame is `renderAt(t)`, a pure function of time. Each frame is drawn 16 times with tiny changes (motion blur, depth of field), then bloom and one grade. Frames where the dial turns get three times as many, or its ten digits strobe.
- **The dial.** One canvas texture with ten digits, 36 degrees apart, upright when they reach the top. A brass reading window under a red pointer shows one digit; a smoked guard dims all the others; a small lamp sits close over the window. Free spin = 1500 degrees a second, fast enough that no digit can be read.
- **The rests.** 4.73 / 5.60 / 6.40 s with this take, each on its word and held 18 to 19 frames. Turns go one way, then the other, then back, like a real combination. A pose tagged `stop` does not ring or drift: the digit sits sharp in one spot for its whole hold.
- **Inside the lock.** Three brass wheels with one gate each, a fence over them, a bolt. One view only: the last wheel turns into line, the fence drops, the bolt slides.
- **The door.** 0.4 thick and no more: a thick swinging door sweeps a volume, and its rim fills the frame. The lock is deeper than the door, so its inside exists only while the camera is in it.
- **The room.** Walls of deposit boxes, a pedestal, a gold case CLAUDE CODE and three plates that light line by line: COMMENT THE THREE NUMBERS / ? ? ? / I'LL SEND YOU THE SKILL. End plates use the `plate` tag (no follow-through drift), or a line of text slides out of frame during its hold.
- Colours: steel 0x5f6a71, brass 0xb08d4a, ivory #F4EBD6, amber #FFB34D, red #FF4A36, green #7DF0A0.
- **Camera: 26 moves**, snap / whip moves of 3 to 7 frames, and holds that drift slightly so the shot never freezes. `rush` (accelerating) is the dive through the digit. The first move starts on frame 0, so the picture is moving before anyone can scroll.
- **The one calm stretch** is 4.2 to 7.0 s, because the digits must be readable. If yours feels slow there, move the camera during the two turns (nothing is readable then) and leave the holds alone.
- Check the last frame of every hold: a word that fits when the camera lands can be cut at the end of its drift.
- Preview any frame: serve the folder (`npx http-server .`) and open `index.html?t=5.0`. Debug views: `?shots=vaultd` the whole door, `vaultw` the reading window, `vaultc` inside the lock, `vaultr` the room.

Render:
```
node tools/moves.mjs vaultp                 # lists every move and hold, writes out/vaultp_kf.json (the mix needs it)
node render.mjs --shots=vaultp --video --n=16 --crf=15 --out=out/silent.mp4       # --n=4 for a fast preview
python3 tools/screenmotion.py film=out/silent.mp4                                  # how fast the picture really moves, per frame
```

**Two endings.** `vaultp` is the posted one (14.9 s): after the voice the last bar turns over to a second line, for example where the link is. Edit the string in `src/shots/vaultp.js`. `vault` stops on I'LL SEND YOU THE SKILL (13.5 s); build it with `node tools/moves.mjs vault` and `--shots=vault`, and mix it with `KF=out/vault_kf.json`.

Run nothing else heavy while the final renders, then check the file: `ffmpeg -i out/silent.mp4 -vf blackdetect=d=0.03 -f null -`.

## 5. Sound (tools/mix_film.py)

```
SFX_DIR=~/Music/SFX BED=sound/bed.mp3 BED_START=30 python3 tools/mix_film.py out/tmp out/silent.mp4 out/vault.mp4
```

- The voice uncut on top (peak -3 dB), the music bed at -12 dB and ducked under the voice, master at -14 LUFS.
- Every effect is placed from `out/vaultp_kf.json`, so it lands on the picture: air on every camera move (loudest mid-move), one clack 0.06 s BEFORE each word that lands (never on the word).
- **The dial's ratchet** is one tick per digit passing the window, so it buzzes at speed and slows, tick by tick, into every stop. Slow ticks are lower and louder. Under it, a band of air follows the dial's speed.
- **Measure a continuous layer against the MUSIC, not only against the voice.** In the first version the ratchet sat 17 dB under the bed and nobody could hear it. It now sits level with the bed in the gaps and drops 5 dB under the voice.
- **Each stop** = a lock clack + metal + a low thud + one note (E, A, E), and its lamp goes green. A riser runs into the first stop and is cut dead by it; a ratchet zip carries each fast turn. The three question marks play the three notes again.
- Opening: a hit with a tail as the camera lands, a clack on "locked", a heavy lamp on "skill", a power-down hit on "vault".
- The tones are synthesized in A and E (the key of the bed). If your bed is in another key, change `A4, E5, ...` at the top.
- Knobs for a quick re-mix without rendering (environment variables): `WHISPER` (lift of the whispered phrase, 0; the reel uses 8; its times are in `LEVEL`), `CLG` (ratchet peak, -6), `DUCK` (5), `BODY` (-13), `ZIP` (-8), `RISE` (-13), `VB` (-14), `QN` (-19).
- Sample effects it looks for in `SFX_DIR` (any similar files work; keep the names or edit `SRC`): `LOCK/gun click.wav` and `LOCK/dial clicks.mp3` (three clean clicks in 0.2 s); `UI KIT/03 CLICK/` a switch flip, a click, a button press; `UI KIT/07 CARTOON/` heavy lights on, a door slam, metal opening, a wind-up ratchet; `REEL KIT/01 WHOOSH/` three short whooshes; `REEL KIT/02 IMPACT/` a bass hit, a soft and a metal impact, a cinematic impact, a power-down hit; `REEL KIT/03 RISER/` one riser; `REEL KIT/08 CAMERA/` one gun cock. **A file that is not there is replaced by a synthesized stand-in** and the script prints which, so the mix always finishes; real samples sound better.
- The script prints, word by word, whether the voice is on top. Fix any word where an effect is louder.

## 6. The 9:16 reel

The film is 16:9. The posted reel shows it playing on a laptop screen held by hand: use `kit/present/laptop_reel.sh` in the 3d-animator skill with your own laptop photo (see its `references/present.md`). The first 2 seconds must say what made it ("No Blender. Just Claude"). Check on the 1080x1920 file that each digit is sharp and larger than your caption.

## 7. Make it yours

Keep the method, change what is seen: hide three things the voice never says and make them the comment. Other worlds with the same mechanics: a safe, a lock on a suitcase, a slot machine, a lift's floor display, a departure clock. Change `CODE`, then `V` for your take, then the words and plates in `vault.js`, and render again. If you answer comments with a bot, accept the digits in order with anything that is not a digit between them. Watch every render on a phone with sound before posting.
