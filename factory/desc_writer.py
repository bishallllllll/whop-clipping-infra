#!/usr/bin/env python3
"""Per-clip YouTube description writer — campaign-rules-aware.

Takes a clip's transcript + channel + campaign, and writes a customized
YouTube description that (a) is unique to the clip's actual content,
(b) carries the channel's SEO keywords, and (c) enforces the campaign's
description rules verbatim (required CTA, required hashtags, bans).

Usage:
    desc_writer.py --transcript clip.srt --channel ripvault --campaign arena-club \
        --hook "He pulled a $10,000 card" [--out desc.txt]

Output goes to stdout (or --out file). Feed it to yt_upload.py --description
at upload time — descriptions can't be edited after upload (API 403).
"""
import argparse, json, os, re, sys
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
STOPWORDS = set("""a an the and or but if then else when at by for with about into
through during before after above below to from up down in out on off over under
again further once here there all any both each few more most other some such no
nor not only own same so than too very can will just don should now i me my we
our you your he him his she her it its they them their this that these those am
is are was were be been being have has had having do does did doing would could
ought im dont cant wont thats theres youre hes shes its lets thats gonna wanna
gotta yeah uh um hmm like just really very much get got getting make made know
one two three thing things something anything everything nothing well okay ok
right let lets say said says going go goes went come came see saw look looks
looked want wants wanted think thinks thought feel feels felt""".split())


def clean_transcript(text):
    # strip SRT/VTT timestamps and numbering
    text = re.sub(r"\d{2}:\d{2}:\d{2}[,\.]\d{3}.*", " ", text)
    text = re.sub(r"\d{2}:\d{2}.*", " ", text)
    text = re.sub(r"^\d+\s*$", " ", text, flags=re.M)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def key_phrases(text, channel_keywords, n=6):
    words = re.findall(r"[a-zA-Z][a-zA-Z\-']{2,}", text.lower())
    kw = set(k.lower() for k in channel_keywords)
    freq = Counter(w for w in words if w not in STOPWORDS and len(w) > 2)
    # boost words that match the channel's niche keywords
    scored = {w: c * (3 if w in kw else 1) for w, c in freq.items()}
    return [w for w, _ in sorted(scored.items(), key=lambda x: -x[1])[:n]]


def load_channel(slug):
    path = os.path.join(os.path.expanduser(
        "~/workspace/whop-clipping/superclip/description-templates"),
        "clipping-channels.md")
    text = open(path).read()
    m = re.search(rf"## {re.escape(slug)}.*?\n(.*?)(?=\n---|\Z)", text, re.S)
    if not m:
        sys.exit(f"no template for channel {slug}")
    body = m.group(1)
    # split template into SEO paragraph and hashtag block
    tags = re.findall(r"#\w+", body)
    lines = [l for l in body.splitlines()
             if l.strip() and not l.startswith("{") and not l.startswith("#")]
    seo_para = " ".join(lines[:2])
    return seo_para, tags


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--transcript", required=True)
    ap.add_argument("--channel", required=True)
    ap.add_argument("--campaign", required=True)
    ap.add_argument("--hook", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()

    rules = json.load(open(os.path.join(BASE, "campaign-desc-rules.json")))
    if a.campaign not in rules:
        sys.exit(f"no description rules for campaign '{a.campaign}' — "
                 f"add it to campaign-desc-rules.json first")
    cr = rules[a.campaign]

    seo_para, chan_tags = load_channel(a.channel)
    chan_kw = [t.lstrip("#") for t in chan_tags]

    raw = open(a.transcript, encoding="utf-8", errors="replace").read()
    text = clean_transcript(raw)
    phrases = key_phrases(text, chan_kw)
    topic_line = ("In this clip: " + ", ".join(phrases) + "."
                  if phrases else "")

    # enforce bans on our generated copy (CTA is verbatim, never touched)
    banned = [b.lower() for b in cr.get("banned", [])]
    no_emoji = "emoji" in banned
    EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF"
                          "\uFE0F\u200D\u2190-\u21FF\u2300-\u23FF]")
    def ok(s):
        if no_emoji and EMOJI_RE.search(s):
            return False
        return not any(b in s.lower() for b in banned if b != "emoji")

    parts = []
    if a.hook and ok(a.hook):
        parts.append(a.hook)
    if topic_line and ok(topic_line):
        parts.append(topic_line)
    if ok(seo_para):
        parts.append(seo_para)
    parts.append(cr["required_cta"])  # verbatim, always
    tags = cr.get("required_hashtags", []) + chan_tags
    if tags:
        parts.append(" ".join(tags))

    desc = "\n\n".join(parts)
    # final ban check across everything except verbatim CTA
    for p in parts[:-2] if len(parts) > 2 else []:
        for b in banned:
            if b in p.lower():
                sys.exit(f"BLOCKED: banned phrase '{b}' in generated copy")

    if a.out:
        open(a.out, "w").write(desc)
    print(desc)


main()
