# ep03: How a touchscreen knows where your finger is (3D)
First 3D episode: three.js scene (`short.html`) rendered frame by frame in headless Chrome (`render.js out.mp4 t0 t1`), Eli + captions + LaTeX drawn on a 2D canvas on top.
Setup: `npm i three@0.170` in this folder, copy `assets/eli/*.png` downscaled to 560 px into `eli/`, serve the folder on :8765, then render.
Audio: `python3 template/audio.py cues.json` + zap/tick extras, mixed like `template/mix.sh` (captions are burned in by the page, so no .ass).
