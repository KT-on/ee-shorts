# Eli Runs Everything: how to make and post one Short

Channel: **Eli Runs Everything** (`@elirunseverything`, channel id `UCN4Y2WI2J8fJKyDhwOtDrAA`).
Host: **Eli the Electron**, a cocky little electron who thinks he powers the whole world.
Goal: make electrical engineering click for someone who knows **nothing** about it. Start from something
they already know, build up one small step at a time, and stop once it makes sense. Correct, but never deeper
than a beginner needs.

The reference episode is `episodes/ep01/` + `videos/ep01-induction-motor-slip-eli.mp4`.
**Match or beat it on every episode.**

## 0. Setup (fresh machine, about 3 min)
```
apt-get update -q && apt-get install -y -q libpango1.0-dev pkg-config dvisvgm
pip install --break-system-packages -q manim cairocffi soundfile opencv-python-headless
git clone https://github.com/KT-on/ee-shorts && cd ee-shorts
```
Fonts used: Fira Sans (headlines) and Anton (captions). LaTeX is preinstalled (`latex`, `dvisvgm`).

## 1. Topic
Take the first unchecked line in `topics.md`. Never repeat a posted topic.

## 2. Script, written as Eli (55 to 65 s spoken, about 150 to 175 words)
**Eli's personality:** cocky, cheeky, fast, first person ("me", "us electrons"). He's convinced he runs everything
("Totally powered by me. You're welcome."). He lightly roasts the viewer, then the physics humbles him
(he gets swirled, dragged, zapped or left behind), and he shrugs it off with a one-liner ("Rude, but effective.",
"Useless."). He explains through attitude, never by reading like a textbook.
Structure:
- **Hook (first 3 to 6 s):** cocky claim about something in the viewer's life + the surprising question.
- **Familiar starting point:** an everyday thing or a simple demo the viewer can picture.
- **Build up** in 3 or 4 small steps with plain words. Eli is IN the action (he's the electron).
- **Name the concept** only once it's understood ("Engineers call that slip.").
- **Payoff** that loops back to the hook.
- **Outro stinger on the SAME topic:** a punchy line + a self-deprecating tag (ep01: "Always... one step behind. [sighs] Story of my life.").
  NO "next up", NO "follow/subscribe", NO teasers.
- At most ONE small optional formula on screen. Facts and numbers must be correct.
- Use eleven_v3 audio tags sparingly for delivery: `[smug] [excited] [nervous] [laughs] [sighs]`.

## 3. Voice (ElevenLabs connector)
- Before anything else, call `account_get_usage`. One episode costs about 1,000 credits. If
  `character_limit - character_count < 1100`, STOP: post nothing, and message the user that ElevenLabs
  credits ran out until the reset date (`next_character_count_reset_unix`).
- Voice: **Eli the Electron**, voice_id `wtoG0aqSDoZlnRg0bTZU`, model `eleven_v3`, generations_count 1, the whole script
  (stinger included) in ONE call.
- Download: `creative_get_generations` → `preview_url` → curl → `voice_el.mp3`.
- Word timings: `creative_transcribe_audio` (eleven_scribe_v1, connect_from the TTS node; costs 0 credits) →
  `creative_get_flow_run_status` → `transcripts[0].words`. Save `words.json` = `[[word,start,end],...]` without the `[tag]` entries.

## 4. Eli on screen (sprites in `assets/eli/`)
All sprites are 1400×1400 PNGs, aligned so his body circle is always at the same spot (centre 700,780, r=330).
Make 700×700 copies for speed (`cv2.resize(..., INTER_AREA)`) and use ONE `ImageMobject` whose
`pixel_array` gets swapped each frame (never stack several image mobjects: rendering becomes 10× slower).
- Talking: `mouth_closed / mouth_slight / mouth_mid / mouth_open` chosen per frame from the voice loudness
  (RMS per 1/30 s → thresholds 0.15 / 0.45 / 0.85 of the 90th percentile), plus `blink` every ~3.3 s on quiet frames.
- Reactions: `happy, smug, shocked, thinking, confused, excited, proud, scared, dizzy`. Pop in with a small
  springy scale; hold about 1 to 1.5 s on the matching line (e.g. "You're welcome" → smug, "Why?" → confused,
  "Because of me!" → proud, a fail → dizzy or scared).
- Places: `big` (x 2.6, y -2.3, height 3.7) for the hook and outro next to the main object; `host` (x -3.3, y -3.75,
  height 2.5) in the bottom-left corner during the explanation. Slide between them over 0.45 s.
- Drive his state from `self.renderer.time` (NOT a ValueTracker clock, which drifts).
- At least once per episode, show a tiny Eli inside the physics (ep01: the dizzy sprite riding the swirling current loop).
- See `episodes/ep01/short.py` for the whole controller (`TL` timeline, `eli_upd`).

## 5. Animate (Manim, 1080×1920, 30 fps)
Start from `episodes/ep01/short.py` and keep its look: dark navy `#0a0e17` with a soft radial glow; palette copper
`#e08a45`, red `#ff4d5e`, blue `#3d8bff`, yellow `#ffd23f`, cyan `#3fe0ff`, green `#3dff9a`; headline at the top
(y≈6.3, Fira Sans Heavy); pop-in text; real-looking objects; motion that shows the physics; labels exactly on the
spoken word (`self.at(t)` with times from words.json). Keep the bottom-left corner free for host-Eli, and
y < -4.6 free for captions (until the outro stinger). Outro: things speed up, a top word pops, then the punch line
slams in at the bottom with a white flash and a small shake.
Render: `manim -qh --disable_caching short.py Short` (about 1.5 min). Check stills at 10 to 12 moments
(`ffmpeg -ss T -i … -frames:v 1`) and fix overlaps, clutter, or Eli covering something BEFORE mixing.

## 6. Audio + captions + mix
```
ffmpeg -y -i voice_el.mp3 -af "highpass=f=80,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=60,loudnorm=I=-14:TP=-1.5:LRA=7" -ar 48000 voice.wav
python3 template/caps.py words.json caps.ass STINGER_START   # captions stop when the stinger starts
python3 template/audio.py cues.json      # whoosh/pop/thunk/ding/hum + riser_to = the stinger punch word
bash template/mix.sh media/videos/short/1920p30/Short.mp4 voice.wav music.wav sfx.wav caps.ass DURATION final.mp4
```

## 7. Publish
1. Copy to `videos/epNN-slug.mp4` and the source to `episodes/epNN/`; commit and push to `main` of `KT-on/ee-shorts`.
   Wait until `https://raw.githubusercontent.com/KT-on/ee-shorts/main/videos/epNN-slug.mp4` returns 200 (can take ~30 s).
2. Zapier → YouTube `upload_video` (selected_api `YouTubeV4CLIAPI`, tool_name `youtube_upload_video`):
   title (≤ 70 chars, curiosity hook, ends with `#shorts`), description (2 sentences mentioning Eli the Electron
   + `#shorts #electricalengineering #physics #science #howitworks`), tags, video = the raw URL,
   privacy_status `public`, made_for_kids `false`, category_id `27` (Education), default_language `en`,
   default_audio_language `en`. AI disclosure: not needed (animated, not realistic).
   Verify the response's channelTitle is "Eli Runs Everything".
3. Tick the topic in `topics.md` with the date and the YouTube link; commit and push.
