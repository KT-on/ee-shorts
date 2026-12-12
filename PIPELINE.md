# EE Shorts: how to make and post one episode

The channel explains electrical engineering so that someone who knows **nothing** about it gets it.
Every Short starts from something people already know (a fan, a phone charger, a fridge magnet),
builds up one step at a time, and stops once it all makes sense. It goes deep enough to be correct,
but never into details a beginner doesn't need. The reference episode is `episodes/ep01/`
(induction motor slip), and `videos/ep01-induction-motor-slip.mp4` is the bar to meet or beat.

## 0. Setup (fresh machine, about 3 min)
```
apt-get update -q && apt-get install -y -q libpango1.0-dev pkg-config dvisvgm
pip install --break-system-packages -q manim cairocffi soundfile
```
LaTeX (`latex`, `dvisvgm`) is needed for MathTex. Fonts used: Fira Sans (headlines) and Anton (captions).

## 1. Pick the topic
Take the first unchecked line in `topics.md`. Never repeat a posted topic.

## 2. Write the script (45 to 55 s spoken, about 130 to 150 words)
- **Hook (first 3 s):** a surprising claim about something in the viewer's own life.
- **Familiar starting point:** an everyday experience or a simple demo they could picture.
- **Build up** in 3 or 4 small steps. Each step adds one idea, uses plain words, and has no jargon until it's earned.
- **Name the concept** only once the viewer already understands it ("Engineers call that gap slip.").
- **Payoff line** that loops back to the hook.
- **Outro stinger:** a short, punchy line on the SAME topic (ep01: "Always... one step behind."). No "next up", no "follow/subscribe", no teasers.
- At most ONE formula, shown as a small optional extra for curious viewers, never needed to follow along.
- Facts must be correct. Check numbers before using them.

## 3. Voice (ElevenLabs connector)
- Voice: **Luke - Upbeat Gaming Commentator**, voice_id `XwoZPZxbynR76suxXMHd`, model `eleven_v3`, generations_count 1.
- Make two calls on one flow: (a) the main script with light tags like `[excited]` / `[curious]`; (b) the outro stinger line.
- Before generating, call `account_get_usage`. One episode costs about 950 credits. If the remaining credits (character_limit - character_count) are under 1,000, STOP: don't post, and send the user a message saying credits ran out and when they reset.
- Download each take: `creative_get_generations` → `preview_url` → curl.
- Word timings: `creative_transcribe_audio` (eleven_scribe_v1, connect_from the TTS node, costs 0 credits) → `creative_get_flow_run_status` → `transcripts[0].words`. Save them as `words.json` = `[[word,start,end],...]`.

## 4. Animate (Manim, 1080x1920, 30 fps)
Copy `episodes/ep01/short.py` as the starting point and keep its look:
- dark navy background `#0a0e17` with soft radial glow; palette copper `#e08a45`, red `#ff4d5e`, blue `#3d8bff`, yellow `#ffd23f`, cyan `#3fe0ff`, green `#3dff9a`
- a headline at the top (y≈6.3, Fira Sans Heavy) that changes with each beat; pop-in animations (`ease_out_back`)
- objects people recognise, drawn properly (a real-looking fan, pipe, magnet with N/S…), with motion that shows the physics
- labels appear exactly on the spoken word (use `self.at(t)` with times from words.json)
- keep y < -4.6 clear for captions (they sit at pixel y 1590); the outro text may use it after the captions end
- outro: things speed up, line 1 pops at the top, then the punch line slams in at the bottom with a white flash and a small shake
Render: `manim -qh --disable_caching short.py Short`. Then check stills at 8 to 12 moments with
`ffmpeg -ss T -i … -frames:v 1` and fix any overlap or clutter BEFORE the final mix.

## 5. Audio + captions + mix
```
# voice: main take + stinger placed at its start time (ms)
ffmpeg -y -i main.mp3 -i tag.mp3 -filter_complex "[1:a]adelay=STING_MS|STING_MS[t];[0:a][t]amix=inputs=2:duration=longest:normalize=0,highpass=f=80,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=60,loudnorm=I=-14:TP=-1.5:LRA=7" -ar 48000 voice.wav
python3 template/caps.py words.json caps.ass END_OF_MAIN_SCRIPT   # captions stop before the stinger
python3 template/audio.py cues.json      # whoosh/pop/thunk/ding/hum times + riser_to = stinger punch time
bash template/mix.sh media/videos/short/1920p30/Short.mp4 voice.wav music.wav sfx.wav caps.ass DURATION final.mp4
```

## 6. Publish
1. Copy to `videos/epNN-slug.mp4` and the source to `episodes/epNN/`, commit, and push to `main` of `KT-on/ee-shorts`.
2. Public URL: `https://raw.githubusercontent.com/KT-on/ee-shorts/main/videos/epNN-slug.mp4`
3. Zapier → YouTube `upload_video` (selected_api `YouTubeV4CLIAPI`): title (≤ 70 chars, curiosity hook, ends with `#shorts`),
   description (2 to 3 plain sentences + 3 to 5 hashtags), tags, video = the raw URL, privacy_status `public`,
   made_for_kids `false`, category Education, default_language `en`. AI disclosure: not needed (animated, not realistic).
4. Tick the topic in `topics.md` with the date and the YouTube link, then commit and push.
