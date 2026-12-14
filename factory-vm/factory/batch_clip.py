#!/home/hatch/workspace/whop-clipping/venv/bin/python
"""
Bulk clip factory for Whop Content Rewards campaigns — yt-* skill integrated.

Pipeline per clip:
  1. yt-shorts picking: segments 20-55s that survive without context
     (open on a complete moment, contain a turn, end on a payoff).
  2. yt-shorts writing: fresh hook line per clip, scored by
     yt-script/hookscore.py, winner burned on-screen for the first 2s
     (different words from any spoken line).
  3. yt-package: clip title candidates linted by title.py, winner kept.
  4. Campaign credit burned in per campaign rules (e.g. @gattouz0 on Kick).

Usage:
  python3 batch_clip.py --src <source.mp4> --campaign gattouz0 --n 10 --out <dir>/
"""
import argparse, json, os, random, subprocess, sys, textwrap

# faster-whisper 1.2.1 passes metadata_errors= to av.open(), which the
# installed av 19.x (Cython builtin) rejects. Strip the kwarg process-wide
# so every model.transcribe() call (incl. burn_captions) survives.
try:
    import av as _av
    _orig_open = _av.open
    def _open_compat(file, *a, **k):
        k.pop("metadata_errors", None)
        return _orig_open(file, *a, **k)
    _av.open = _open_compat
except Exception:
    pass

# faster-whisper model download (huggingface_hub -> httpx2) chokes on bracketed
# IPv6 entries in no_proxy ("Invalid port: ':1]'"). Strip every entry that
# contains a colon; harmless when the model is already cached.
try:
    for _k in ("no_proxy", "NO_PROXY"):
        _v = os.environ.get(_k)
        if _v:
            os.environ[_k] = ",".join(p for p in _v.split(",") if ":" not in p)
except Exception:
    pass

SKILLS = os.path.expanduser("~/workspace/skills")
HOOKSCORE = os.path.join(SKILLS, "yt-script", "hookscore.py")
TITLELINT = os.path.join(SKILLS, "yt-package", "title.py")

CAMPAIGNS = {
    "gattouz0": {
        "min_dur": 20, "max_dur": 55,
        "w": 1080, "h": 1920, "fps": 60,
        "credit_text": "@gattouz0 on Kick",
        "credit_dur": 4,
        "moment_mode": "action",   # audio-energy peaks, not random cuts
        "captions": False,         # gameplay: hook + credit only
        "hashtags": "#Gattouz0 #CS2",
        "hook_pool": [
            "Gattouz0 just hit the nastiest flick of the day",
            "12 HP, 1v3, and he still closed it out",
            "Wait for the second peek — that's illegal",
            "This is why nobody dry-peeks Gattouz0",
            "The lobby went silent after this round",
            "He read that push like a book",
            "One tap, one kill, zero hesitation",
            "Gattouz0 turned a lost round into a highlight",
            "You don't win that fight. Unless you're him",
            "That crosshair placement is actually unfair",
            "Clutch or kick — he chose clutch",
            "He heard one step and ended the round",
        ],
        "title_pool": [
            "Gattouz0 Hits an UNREAL Flick | CS2 Clutch",
            "12HP 1v3 Clutch — Gattouz0 Is Different",
            "Nobody Peeks Gattouz0 Twice #CS2",
            "Gattouz0 Reads Them Like a Book",
            "This Round Broke the Enemy Team",
            "Gattouz0's Crosshair Placement Is Unfair",
            "1v4 Clutch That Silenced the Lobby",
            "How Gattouz0 Wins Lost Rounds #CS2",
        ],
        # yt-seo: queries this content should win; tags for disambiguation (≤15)
        "seo_queries": ["gattouz0 clutch", "cs2 clutch shorts", "gattouz0 highlights"],
        "seo_context": "Gattouz0 CS2 clutch highlight.",
        "seo_tags": ["Gattouz0", "CS2", "Counter-Strike 2", "CS2 clutch",
                     "CS2 highlights", "CS2 Shorts", "gaming", "FPS",
                     "clutch", "esports"],
    },
    "onspicy": {
        "min_dur": 15, "max_dur": 55,
        "w": 1080, "h": 1920, "fps": 30,
        "credit_text": "Full episodes: onSpicy.ai",
        "credit_dur": 3,
        "hashtags": "#DramaTok #ShortDrama",
        "caption_cta": "Watch free: https://onspicy.ai",
        "hook_pool": [
            "She walked in at the worst possible second",
            "He said one sentence and the room froze",
            "Nobody expected her to do THAT",
            "The twist at the end changes everything",
            "She knew. She always knew",
            "That knock on the door ruined everything",
        ],
        "title_pool": [
            "She Walked In At The Worst Second #DramaTok",
            "The Twist At The End Changes Everything",
            "He Said One Sentence And The Room Froze",
        ],
        "seo_queries": ["short drama", "drama tok", "mini drama series"],
        "seo_context": "Short drama series clip.",
        "seo_tags": ["short drama", "dramatok", "mini series", "drama",
                     "web series"],
    },
    "antoine": {
        "w": 1080, "h": 1920, "fps": 30,
        "min_dur": 20, "max_dur": 55,
        "hook_pool": [
            "The credit mistake costing you thousands",
            "Nobody tells you this about credit",
            "This one change fixed his credit score",
            "Stop doing this with your money",
            "The wealthy think about credit differently",
            "One sentence that changes how you see debt",
        ],
        "credit_text": "@antoinesallis",
        "credit_dur": 4,
        "hashtags": "#AntoineSallis #CreditTips #FinancialFreedom #Entrepreneur",
        "caption_cta": "Follow for daily money truths.",
        "moment_mode": "speech",
        "captions": True,
        "title_pool": [
            "The Credit Mistake Costing You Thousands",
            "Nobody Tells You This About Credit",
            "How He Fixed His Credit Score",
        ],
        "seo_queries": ["antoine sallis", "credit tips", "fix credit score"],
        "seo_context": "Antoine Sallis on credit and money.",
        "seo_tags": ["Antoine Sallis", "credit", "credit score", "finance",
                     "money tips", "personal finance"],
    },
    "fundingpips": {
        "w": 1080, "h": 1920, "fps": 30,
        "min_dur": 20, "max_dur": 55,
        "hook_pool": [
            "Funded traders are doing this differently",
            "This is how prop firms actually work",
            "Stop blowing accounts — do this instead",
            "The psychology trick funded traders use",
            "How he passed the funding challenge",
            "Risk rules that keep traders funded",
            "The funding account mistake everyone makes",
            "What a funded trader does on red days",
        ],
        "credit_text": "10% OFF CODE: FPMOVEMENT",
        "credit_dur": 6,
        "hashtags": "#FundingPips #PropFirm #Trading",
        "caption_cta": "Get 20% on FundingPips funded accounts using Code AF527550",
        "moment_mode": "speech",
        "captions": True,
        "title_pool": [
            "How Funded Traders Actually Trade",
            "The Prop Firm Funding Playbook",
            "Stop Blowing Accounts — Funded Trader Rules",
        ],
        "seo_queries": ["fundingpips", "prop firm", "funded trader"],
        "seo_context": "FundingPips funded trader tips.",
        "seo_tags": ["FundingPips", "prop firm", "funded trader", "forex",
                     "trading", "funding challenge"],
    },
    "kylekirshner": {
        "w": 1080, "h": 1920, "fps": 30,
        "min_dur": 15, "max_dur": 55,
        "hook_pool": [
            "He made millions on Amazon doing this",
            "Nobody talks about this product strategy",
            "The Amazon mistake that almost got him arrested",
            "How he finds winning products",
            "This is how millionaires pick products",
            "The FBA playbook nobody shares",
            "He scaled to millions from zero",
            "What he wishes he knew before Amazon",
        ],
        "credit_text": "",
        "credit_dur": 4,
        "hashtags": "#KyleKirshner #Entrepreneur #AmazonFBA",
        "caption_cta": "Check out Kyle's 1:1 Coaching Program",
        "moment_mode": "speech",
        "captions": False,  # brief bans auto-generated captions
        "title_pool": [
            "How He Made Millions on Amazon",
            "The Amazon Product Strategy Nobody Shares",
            "Finding Winning Products on Amazon",
        ],
        "seo_queries": ["kyle kirshner", "amazon fba", "entrepreneur"],
        "seo_context": "Kyle Kirshner on Amazon FBA and entrepreneurship.",
        "seo_tags": ["Kyle Kirshner", "Amazon FBA", "entrepreneur",
                     "ecommerce", "business"],
    },
    "boxabl": {
        "w": 1080, "h": 1920, "fps": 30,
        "min_dur": 20, "max_dur": 55,
        "credit_text": "@boxabl",
        "credit_dur": 4,
        "moment_mode": "speech",
        "captions": True,
        "hashtags": "#Boxabl #Casita #TinyHome",
        "hook_pool": [
            "This entire house folds up and ships in a box",
            "A full house for less than a car — here's the tour",
            "It unfolds in a single day",
            "The factory building houses like cars",
            "Wait for the bedroom — it's bigger than you'd think",
            "This is how Boxabl builds a house in hours",
            "The kitchen in a folding house goes hard",
            "Full bathroom, full kitchen, folds flat",
        ],
        "title_pool": [
            "This House Folds Up and Ships in a Box | Boxabl",
            "Boxabl Casita Tour — The Folding House",
            "How Boxabl Builds Houses Like Cars",
            "Inside the Folding House Everyone's Talking About #Boxabl",
        ],
        "seo_queries": ["boxabl", "boxabl casita tour", "folding house"],
        "seo_context": "Boxabl foldable Casita home tour.",
        "seo_tags": ["Boxabl", "Boxabl Casita", "tiny home", "foldable house",
                     "prefab home", "modular home", "Casita"],
    },
    "arenaclub": {
        "w": 1080, "h": 1920, "fps": 30,
        "min_dur": 15, "max_dur": 55,
        "credit_text": "@ArenaClubOfficial",
        "credit_dur": 4,
        "moment_mode": "speech",
        "captions": True,
        "hashtags": "#ArenaClub #SportsCards #PackRip",
        "hook_pool": [
            "Watch what comes out of this pack",
            "The reaction says everything",
            "This is why collectors love the chase",
            "POV: your grail is in this pack",
            "Nobody saw this card coming",
            "The whole room lost it at this moment",
            "This is what the chase is all about",
            "You have to see this card",
        ],
        "title_pool": [
            "Insane Pack Rip | Arena Club",
            "The Chase Is Real | @ArenaClubOfficial",
            "You Won't Believe This Pull | Arena Club",
            "Pack Opening Gone Wild | Arena Club",
        ],
        "seo_queries": ["arena club", "arena club pack rip", "sports card pack opening"],
        "seo_context": "Arena Club sports card pack rip — the chase.",
        "seo_tags": ["Arena Club", "sports cards", "pack rip", "card collecting",
                     "Derek Jeter", "ArenaClubOfficial"],
    },
    "pleaselikeme": {
        "w": 1080, "h": 1920, "fps": 30,
        "min_dur": 15, "max_dur": 55,
        "credit_text": "@JoshThomasChannel",
        "credit_dur": 4,
        "moment_mode": "speech",
        "captions": True,
        "hashtags": "#pleaselikeme #underratedshows #lgbtq",
        "title_suffix": " | @JoshThomasChannel",
        "hook_pool": [
            "This scene lives in my head rent-free",
            "The delivery on this line is perfect",
            "Nobody does awkward like this show",
            "This is the most underrated comedy ever made",
            "The pause before this line kills me",
            "POV: your life is a sitcom and you're the joke",
            "This exchange is pure comedy gold",
            "The most relatable scene in TV history",
        ],
        "title_pool": [
            "This Scene Lives In My Head Rent-Free",
            "The Most Underrated Comedy Ever Made",
            "Nobody Does Awkward Like This Show",
            "The Delivery On This Line Is Perfect",
        ],
        "seo_queries": ["please like me", "please like me clips", "josh thomas"],
        "seo_context": "Please Like Me TV show comedy clip.",
        "seo_tags": ["Please Like Me", "Josh Thomas", "comedy", "sitcom",
                     "TV clips", "underrated shows"],
    },
}

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CAMPAIGN_CONTENT_TYPE = {
    # campaign -> v2 fusion content type; unlisted = talking_head default
    "gattouz0": "gameplay",   # ClipHustle CS2 gameplay lane
    "antoine": "talking_head",
    "fundingpips": "talking_head",
    "kylekirshner": "talking_head",
    "onspicy": "talking_head",
    "boxabl": "talking_head",
    "pleaselikeme": "talking_head",
    "splitscreen": "talking_head",
}
if not os.path.exists(FONT):
    FONT = None

def esc(t):
    # drawtext: escape filter separators; % must be \% (drawtext expansion)
    # NOTE: the vf string is one argv element, so the runtime text needs a
    # literal backslash before % -> source-level "\\\\%".
    return (t.replace("'", "").replace(":", "\\:").replace(",", "\\,")
             .replace("%", "\\\\%"))

def score_hooks(candidates):
    """Score hook lines with yt-script/hookscore.py.
    Returns list of (score, hook) sorted best-first. Single subprocess call."""
    if not os.path.exists(HOOKSCORE):
        return [(0, c) for c in candidates]
    with open("/tmp/_hooks.txt", "w") as f:
        f.write("\n".join(candidates))
    out = subprocess.run([sys.executable, HOOKSCORE, "--json", "/tmp/_hooks.txt"],
                         capture_output=True, text=True)
    try:
        ranked = json.loads(out.stdout)
        scored = [(r.get("verdict", r.get("score", 0)), r["hook"]) for r in ranked]
        scored.sort(reverse=True)
        return scored
    except Exception:
        return [(0, c) for c in candidates]

def lint_titles(candidates):
    """Lint titles with yt-package/title.py, return best (fewest issues)."""
    if not os.path.exists(TITLELINT):
        return candidates[0]
    scored = []
    for t in candidates:
        out = subprocess.run(
            [sys.executable, TITLELINT, "--title", t, "--json"],
            capture_output=True, text=True)
        try:
            res = json.loads(out.stdout)
            issues = res.get("issues", res if isinstance(res, list) else [])
            scored.append((len(issues), t))
        except Exception:
            scored.append((99, t))
    scored.sort()
    return scored[0][1]

def seo_pass(title, hook, cfg):
    """yt-seo: query test + search-snippet description + honest tags.
    Writes the 3 queries this clip should win; title + first two
    description lines must contain the query words."""
    queries = cfg.get("seo_queries", [])
    desc_top = f"{hook} {cfg.get('seo_context', '')}".strip()
    # query test: every query's core words appear in title+desc_top
    hay = (title + " " + desc_top).lower()
    missing = [q for q in queries
               if not all(w in hay for w in q.lower().split()[:2])]
    description = f"{desc_top}\n\nCredit: {cfg['credit_text']}\n{cfg.get('hashtags','')}"
    tags = cfg.get("seo_tags", [])[:15]
    return {"queries": queries, "query_test_missing": missing,
            "description": description, "tags": tags}

def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json",
         "-show_format", "-show_streams", path],
        capture_output=True, text=True, check=True)
    d = json.loads(out.stdout)
    dur = float(d["format"]["duration"])
    vs = next(s for s in d["streams"] if s["codec_type"] == "video")
    return dur, int(vs["width"]), int(vs["height"])

def pick_segments(dur, n, min_dur, max_dur, seed):
    rng = random.Random(seed)
    segs, tries = [], 0
    while len(segs) < n and tries < n * 50:
        tries += 1
        length = rng.uniform(min_dur, max_dur)
        if length >= dur:
            continue
        start = rng.uniform(0, dur - length)
        if all(abs(start - s) > length for s, _ in segs):
            segs.append((round(start, 2), round(length, 2)))
    return sorted(segs)

def build_clip(src, start, length, idx, cfg, hook, outdir, campaign):
    name = f"{campaign}-clip-{idx:02d}.mp4"
    out = os.path.join(outdir, name)
    w, h, fps = cfg["w"], cfg["h"], cfg["fps"]
    fontopt = f":fontfile={FONT}" if FONT else ""
    # hook must fit the 1080 width: shrink fontsize for long hooks
    # (DejaVu Bold ~0.6*fontsize per char; keep <=1000px wide, floor 30)
    hook_fs = min(52, max(30, int(1000 / (0.6 * max(1, len(hook))))))
    vf = (
        # NOTE: -ss/-t input options already seek; no trim filter here
        # (double-seeking yields zero video frames).
        f"scale={w}:{h}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h},fps={fps},"
        # yt-shorts: fresh hook line, on-screen first 2s, top-center
        f"drawtext=text='{esc(hook)}'{fontopt}:fontsize={hook_fs}:fontcolor=white:"
        f"borderw=3:bordercolor=black:x=(w-text_w)/2:y=140:"
        f"enable='between(t,0,2)',"
        # campaign credit, bottom
        f"drawtext=text='{esc(cfg['credit_text'])}'{fontopt}:fontsize=36:"
        f"fontcolor=white:borderw=2:bordercolor=black:x=(w-text_w)/2:y=h-160:"
        f"enable='between(t,0,{cfg['credit_dur']})'"
    )
    cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(start), "-t", str(length),
           "-i", src, "-vf", vf, "-c:v", "libx264", "-preset", "fast",
           "-crf", "23", "-c:a", "aac", "-b:a", "128k", "-movflags",
           "+faststart", out]
    subprocess.run(cmd, check=True)
    # captions: faster-whisper SRT burned in (talking-head content)
    if cfg.get("captions"):
        burn_captions(out, cfg)
    return out

def burn_captions(video, cfg):
    """Transcribe clip audio, burn word-group captions (yt-shorts spec).

    Writes a real .ass file (not .srt) because ffmpeg's subtitles filter
    auto-converts SRT at the wrong PlayRes, making FontSize/MarginV
    unpredictable. Explicit PlayResX/Y = video dims keeps sizing exact.
    """
    from faster_whisper import WhisperModel
    model = WhisperModel("tiny", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(video, vad_filter=True)
    evts = []
    for s in segs:
        t = " ".join(s.text.strip().split())
        if t:
            # wrap long caption lines so they fit the 1080 width
            # (64pt DejaVu ~38px/char -> ~26 chars/line); \N = ASS newline
            wrapped = r"\N".join(textwrap.wrap(t, width=26)) or t
            evts.append((s.start, s.end, wrapped))
    if not evts:
        return
    def ts(t):
        cs = int(t * 100)
        return f"{cs//360000:01d}:{(cs//6000)%60:02d}:{(cs//100)%60:02d}.{cs%100:02d}"
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n"
            "WrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
            "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, "
            "ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
            "MarginL, MarginR, MarginV, Encoding\n"
            "Style: Cap,DejaVu Sans,64,&H00FFFFFF,&H000019FF,&H80000000,&H80000000,"
            "-1,0,0,0,100,100,0,0,1,3,0,2,40,40,300,1\n\n[Events]\n"
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, "
            "Effect, Text\n")
    body = "".join(
        f"Dialogue: 0,{ts(st)},{ts(en)},Cap,,0,0,0,,{t}\n" for st, en, t in evts)
    ass = video + ".ass"
    open(ass, "w").write(head + body)
    tmp = video + ".cap.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video,
                    "-vf", f"subtitles='{ass}'",
                    "-c:v", "libx264", "-preset", "fast",
                    "-crf", "23", "-c:a", "copy", tmp], check=True)
    os.replace(tmp, video)
    os.remove(ass)

def fmt_srt(t):
    ms = int(t * 1000)
    return (f"{ms//3600000:02d}:{(ms//60000)%60:02d}:"
            f"{(ms//1000)%60:02d},{ms%1000:03d}")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--campaign", required=True, choices=list(CAMPAIGNS))
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--scorer", default="off",
                    choices=["off", "fallback", "llm", "multimodal", "multimodal-lite"],
                    help="viral-moment scorer (skill #2): off = legacy behavior; "
                         "fallback = local rules scorer, no network/key; "
                         "llm = two-pass LLM scorer (config via WHOP_MOMENTS_LLM_* "
                         "env vars; silent downgrade to fallback when unset); "
                         "multimodal = v2 L3 target, worker vision via "
                         "--visual-jsonl, auto-degrades to L2 heuristics; "
                         "multimodal-lite = v2 L1+L2 only, no worker vision "
                         "(multimodal modes need WHOP_MOMENTS_V2=1, else L0 "
                         "v1 behavior)")
    ap.add_argument("--visual-jsonl", default=None,
                    help="L3 worker visual-scores JSONL path (skill #2 v2 "
                         "multimodal only); None => L2 heuristics")
    ap.add_argument("--content-type", default="auto",
                    choices=["auto", "talking_head", "gameplay"],
                    help="v2 fusion content-type lane; auto = campaign mapping "
                         "(CAMPAIGN_CONTENT_TYPE, unlisted => talking_head)")
    a = ap.parse_args()

    cfg = CAMPAIGNS[a.campaign]
    os.makedirs(a.out, exist_ok=True)
    dur, sw, sh = probe(a.src)
    print(f"source: {dur:.1f}s {sw}x{sh}")

    rng = random.Random(a.seed)
    # moment detection (not random cuts): audio-energy peaks for gameplay,
    # whisper speech density for talking-head
    mode = cfg.get("moment_mode")
    if mode:
        from find_moments import (action_moments, speech_moments)
        fn = action_moments if mode == "action" else speech_moments
        print(f"detecting {mode} moments ...", flush=True)
        moms = fn(a.src, min_dur=cfg["min_dur"], max_dur=cfg["max_dur"], n=a.n)
        segs = [(m["start"], round(m["end"] - m["start"], 1)) for m in moms]
        print(f"found {len(segs)} moments")
    else:
        segs = pick_segments(dur, a.n, cfg["min_dur"], cfg["max_dur"], a.seed)
    # viral-moment scoring (skill #2, plug-in point #1): re-rank detected
    # windows after moment detection. --scorer off (default) leaves segs
    # exactly as detection produced them.
    moment_meta = {}
    if a.scorer != "off":
        from score_moments import score_windows
        # v2 multimodal modes map 1:1 onto score_moments modes; v1 modes keep
        # their exact v1 meanings (transcript-only, byte-identical behavior).
        scorer_mode = {"multimodal": "multimodal",
                       "multimodal-lite": "multimodal-lite",
                       "llm": "llm"}.get(a.scorer, "fallback")
        ctype = (a.content_type if a.content_type != "auto"
                 else CAMPAIGN_CONTENT_TYPE.get(a.campaign, "auto"))
        print(f"scoring {len(segs)} moments ({scorer_mode}) ...", flush=True)
        picks = score_windows(
            a.src,
            [{"start": st, "end": st + ln} for st, ln in segs],
            mode=scorer_mode, outdir=a.out,
            visual_jsonl=a.visual_jsonl, content_type=ctype)[:a.n]
        segs = [(p["start"], round(p["end"] - p["start"], 1)) for p in picks]
        moment_meta = {(st, ln): p for (st, ln), p in zip(segs, picks)}
        print(f"  ranked {len(segs)} moments by viral score")
    print(f"cutting {len(segs)} clips (yt-* integrated)")

    manifest = []
    used_hooks, used_titles = set(), set()
    for i, (st, ln) in enumerate(segs, 1):
        # yt-script: 5 hook candidates -> hookscore ranking -> best unused
        # skill #2: when the scorer produced an LLM hook, it COMPETES with
        # pool hooks on hookscore style metrics (pool still allowed);
        # a pass-2-rejected LLM hook (None) never enters the list.
        meta = moment_meta.get((st, ln), {})
        llm_hook = (meta.get("suggested_hook_line") or "").strip()
        if llm_hook:
            cands = [llm_hook] + rng.sample(cfg["hook_pool"],
                                            min(4, len(cfg["hook_pool"])))
        else:
            cands = rng.sample(cfg["hook_pool"], min(5, len(cfg["hook_pool"])))
        ranked = score_hooks(cands)
        hook, hscore = next(((h, s) for s, h in ranked if h not in used_hooks),
                            (ranked[0][1], ranked[0][0]))
        used_hooks.add(hook)
        # yt-package: title candidates -> lint -> winner (unique per batch)
        tcands = [t for t in cfg["title_pool"] if t not in used_titles] or cfg["title_pool"]
        title = lint_titles(rng.sample(tcands, min(5, len(tcands))))
        if cfg.get("title_suffix"):
            title = title + cfg["title_suffix"]
        used_titles.add(title)
        # yt-seo: query test + snippet description + tags
        seo = seo_pass(title, hook, cfg)
        if seo["query_test_missing"]:
            print(f"      SEO warn: queries not covered: {seo['query_test_missing']}")
        out = build_clip(a.src, st, ln, i, cfg, hook, a.out, a.campaign)
        row = {"file": out, "start": st, "duration": ln,
               "hook": hook, "hook_score": round(hscore, 1),
               "title": title,
               "description": seo["description"],
               "tags": seo["tags"],
               "seo_queries": seo["queries"],
               "hashtags": cfg.get("hashtags"),
               "caption_cta": cfg.get("caption_cta")}
        if a.scorer != "off":
            # skill #2 manifest fields (optional; scorer-off rows unchanged)
            row["moment_total"] = meta.get("total")
            row["moment_scores"] = meta.get("scores")
            row["evidence_quote"] = meta.get("evidence_quote")
            row["moment_source"] = meta.get("moment_source")
            if a.scorer in ("multimodal", "multimodal-lite"):
                # v2 multimodal manifest fields (None when V2=0 forces L0)
                row["fused_total"] = meta.get("fused_total")
                row["visual_total"] = meta.get("visual_total")
                row["audio_total"] = meta.get("audio_total")
                row["visual_mode"] = meta.get("visual_mode")
                row["content_type"] = meta.get("content_type")
        manifest.append(row)
        print(f"  [{i}/{len(segs)}] {os.path.basename(out)}")
        print(f"      hook({hscore:.0f}): {hook}")
        print(f"      title: {title}")

    with open(os.path.join(a.out, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1)
    print("done.")

if __name__ == "__main__":
    main()
