#!/usr/bin/env python3
"""Hook-first clip cutter (2026-10-22 edit standard):
trim -> beat-based punch-in zooms (visual change every ~3-5s, big zooms on
hook + payoff) -> blur-bg vertical 1080x1920 -> burn ASS captions + a
2-second on-screen TEXT HOOK (own style, top-center, boxed).
Usage: cut_v2.py --src SRC --start S --end E --transcript T.json --out OUT.mp4
       --hook-text "Same dress. Two colors." --payoff-at SECONDS_INTO_CLIP
"""
import argparse, json, subprocess, sys, os

ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,64,&H00FFFFFF,&H0000FFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,5,1,2,40,40,240,1
Style: Hook,DejaVu Sans,86,&H0000FFFF,&H0000FFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,3,14,0,8,50,50,150,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def ts(sec):
    h = int(sec // 3600); m = int((sec % 3600) // 60); s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def build_ass(transcript_path, start, end, ass_path, hook_text, hook_until=2.0):
    d = json.load(open(transcript_path))
    words = []
    for seg in d.get("segments", []):
        for w in seg.get("words", []):
            if w["start"] >= start - 0.05 and w["end"] <= end + 0.35:
                words.append(w)
    lines = []
    if words:
        cur = []
        for w in words:
            cur.append(w)
            if len(cur) >= 4 or (len(cur) >= 2 and w["word"].strip().endswith((".", "?", "!", ","))):
                lines.append(cur); cur = []
        if cur: lines.append(cur)
        cap = [(max(c[0]["start"] - start, 0), c[-1]["end"] - start,
                "".join(w["word"] for w in c).strip().replace("\n", " ")) for c in lines]
    else:
        cap = [(max(s["start"], start) - start, min(s["end"], end) - start, s["text"].strip())
               for s in d.get("segments", []) if s["end"] > start and s["start"] < end]
    with open(ass_path, "w") as f:
        f.write(ASS_HEAD)
        if hook_text:
            ht = hook_text.replace("\n", " ")
            f.write(f"Dialogue: 1,{ts(0)},{ts(hook_until)},Hook,,0,0,0,,{ht}\n")
        for a, b, t in cap:
            f.write(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{t}\n")
    return len(cap)

def beat_plan(dur, payoff_at):
    """Return list of (start, end, zoom). Hook chunk first (zoom 1.30),
    ~4s chunks alternating 1.0/1.16, payoff chunk zoom 1.35."""
    pts = [0.0]
    t = 3.0
    while t < dur - 0.6:
        pts.append(round(t, 2)); t += 4.0
    if payoff_at is not None:
        for p in (payoff_at - 0.8, payoff_at + 1.4):
            if 1.0 < p < dur - 0.5:
                pts.append(round(p, 2))
    pts.append(round(dur, 2))
    pts = sorted(set(pts))
    # merge points closer than 1.2s (keep 0 and dur)
    merged = [pts[0]]
    for p in pts[1:-1]:
        if p - merged[-1] >= 1.2 and pts[-1] - p >= 0.8:
            merged.append(p)
    merged.append(pts[-1])
    chunks = []
    alt = [1.0, 1.16]
    for i in range(len(merged) - 1):
        s, e = merged[i], merged[i + 1]
        mid = (s + e) / 2
        if s == 0.0:
            z = 1.30
        elif payoff_at is not None and s - 0.85 <= payoff_at <= e + 0.1:
            z = 1.35
        else:
            z = alt[i % 2]
        chunks.append((s, e, z))
    return chunks

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--start", type=float, required=True)
    ap.add_argument("--end", type=float, required=True)
    ap.add_argument("--transcript", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--hook-text", default="")
    ap.add_argument("--payoff-at", type=float, default=None,
                    help="seconds into the CLIP where the payoff lands")
    a = ap.parse_args()
    dur = a.end - a.start
    ass_path = a.out + ".ass"
    n = build_ass(a.transcript, a.start, a.end, ass_path, a.hook_text)
    if n == 0:
        print("FAIL: no caption lines in range — refusing to render an empty clip"); sys.exit(2)
    chunks = beat_plan(dur, a.payoff_at)
    k = len(chunks)
    parts = [f"[0:v]split={2*k}" + "".join(f"[s{i}]" for i in range(2*k))]
    outs = []
    for i, (s, e, z) in enumerate(chunks):
        w = int(round(1080 * z / 2)) * 2
        parts.append(f"[s{i}]trim=start={s}:end={e},setpts=PTS-STARTPTS,"
                     f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40[bg{i}]")
        parts.append(f"[s{k+i}]trim=start={s}:end={e},setpts=PTS-STARTPTS,"
                     f"scale={w}:-2,crop=w='min(iw,1080)':h=ih:x='(iw-ow)/2':y=0[fg{i}]")
        parts.append(f"[bg{i}][fg{i}]overlay=(W-w)/2:(H-h)/2[c{i}]")
        outs.append(f"[c{i}]")
    parts.append("".join(outs) + f"concat=n={k}:v=1:a=0[vv]")
    parts.append(f"[vv]ass='{ass_path}'[v]")
    fc = ";".join(parts)
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(a.start), "-i", a.src, "-t", str(dur),
           "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "128k",
           "-movflags", "+faststart", a.out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("FFMPEG FAIL:", r.stderr[-1500:]); sys.exit(1)
    print(f"OK {a.out} dur={dur:.1f}s caption_lines={n} chunks={k} "
          f"zooms={[c[2] for c in chunks]} size={os.path.getsize(a.out)//1024}KB")

if __name__ == "__main__":
    main()
