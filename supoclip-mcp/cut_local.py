#!/usr/bin/env python3
"""Local clip cutter: trim -> blur-bg vertical 1080x1920 -> burn ASS captions
generated from a faster-whisper transcript JSON (segments with words).
Usage: cut_local.py --src SRC --start S --end E --transcript T.json --out OUT.mp4
"""
import argparse, json, subprocess, sys, os

ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,DejaVu Sans,64,&H00FFFFFF,&H0000FFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,5,1,2,40,40,240,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def ts(sec):
    h = int(sec // 3600); m = int((sec % 3600) // 60); s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def build_ass(transcript_path, start, end, ass_path):
    d = json.load(open(transcript_path))
    words = []
    for seg in d.get("segments", []):
        for w in seg.get("words", []):
            if w["start"] >= start - 0.05 and w["end"] <= end + 0.35:
                words.append(w)
    if not words:
        # fall back to segment-level lines
        lines = []
        for seg in d.get("segments", []):
            if seg["end"] > start and seg["start"] < end:
                lines.append((max(seg["start"], start) - start, min(seg["end"], end) - start, seg["text"].strip()))
        with open(ass_path, "w") as f:
            f.write(ASS_HEAD)
            for a, b, t in lines:
                f.write(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{t}\n")
        return len(lines)
    lines = []
    cur = []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or (len(cur) >= 2 and w["word"].strip().endswith((".", "?", "!", ","))):
            lines.append(cur); cur = []
    if cur: lines.append(cur)
    with open(ass_path, "w") as f:
        f.write(ASS_HEAD)
        for cur in lines:
            a = cur[0]["start"] - start; b = cur[-1]["end"] - start
            text = "".join(w["word"] for w in cur).strip().replace("\n", " ")
            f.write(f"Dialogue: 0,{ts(max(a,0))},{ts(b)},Cap,,0,0,0,,{text}\n")
    return len(lines)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--start", type=float, required=True)
    ap.add_argument("--end", type=float, required=True)
    ap.add_argument("--transcript", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    dur = a.end - a.start
    ass_path = a.out + ".ass"
    n = build_ass(a.transcript, a.start, a.end, ass_path)
    fc = ("[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40[bg];"
          "[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[vv];"
          f"[vv]ass='{ass_path}'[v]")
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(a.start), "-i", a.src, "-t", str(dur),
           "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "128k",
           "-movflags", "+faststart", a.out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("FFMPEG FAIL:", r.stderr[-1500:]); sys.exit(1)
    print(f"OK {a.out} dur={dur:.1f}s caption_lines={n} size={os.path.getsize(a.out)//1024}KB")

if __name__ == "__main__":
    main()
