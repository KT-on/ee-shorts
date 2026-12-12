"""Karaoke captions (.ass) from word timings.
Usage: python3 caps.py words.json caps.ass [hide_after_seconds]
words.json = [["word", start, end], ...]  (drop ElevenLabs audio tags like [excited])
"""
import json, sys

W = [w for w in json.load(open(sys.argv[1])) if not w[0].startswith("[")]
hide_after = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9

def ts(t):
    return f"0:{int(t // 60):02d}:{t % 60:05.2f}"

hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: C,Anton,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,8,4,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
groups, cur = [], []
for i, w in enumerate(W):
    if w[1] >= hide_after:
        break
    cur.append(w)
    nxt = W[i + 1][1] if i + 1 < len(W) else 99
    if len(cur) >= 3 or w[0][-1] in ".,?!" or nxt - w[2] > 0.25:
        groups.append(cur); cur = []
if cur:
    groups.append(cur)
out = []
for gi, g in enumerate(groups):
    gend = groups[gi + 1][0][1] if gi + 1 < len(groups) else g[-1][2] + 0.6
    gend = min(gend, g[-1][2] + 0.6)
    for k, w in enumerate(g):
        s = w[1] if k else g[0][1]
        e = g[k + 1][1] if k + 1 < len(g) else gend
        txt = " ".join(("{\\c&H3FD2FF&}" + x[0] + "{\\c&HFFFFFF&}") if j == k else x[0] for j, x in enumerate(g))
        txt = txt.upper().replace(".", "").replace(",", "")
        anim = "{\\pos(540,1590)" + ("\\fscx80\\fscy80\\t(0,80,\\fscx100\\fscy100)" if k == 0 else "") + "}"
        out.append(f"Dialogue: 0,{ts(s)},{ts(e)},C,,0,0,0,,{anim}{txt}")
open(sys.argv[2], "w").write(hdr + "\n".join(out) + "\n")
print(len(groups), "caption groups")
