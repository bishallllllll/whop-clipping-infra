#!/usr/bin/env python3
"""
Firecrawl-based cross-check for the daily Whop campaign scout.

The Apify scout (scout_whop.py) has a proven gap: it missed campaigns that
were live on contentrewards.com (e.g. FundingPips, Alpha Futures,
Kyle Kirshner on 2026-10-16). This script independently scrapes the
contentrewards.com clipping discovery listing via Firecrawl, diffs the
campaign UUIDs against the known set (scout_seen.json keys + every
/c/campaigns/<uuid> in campaigns.md), fetches the campaign page of each
miss, applies the same worthiness filter as the scout, and appends
qualifying misses to the registry.

Read-only with respect to contentrewards.com: no joining, no submitting,
no login. Auth uses the Muse secure-vault surrogate (no keys in code/files).

Fetch strategy: Firecrawl first; if Firecrawl serves the site's maintenance
page ("We'll be right back") while the live site is up, fall back to a
direct HTTPS fetch with HTML parsing. A maintenance page on BOTH paths
aborts loudly — the run must never silently report 0 cards again.

Usage: ./scout_crosscheck.py [--max-pages N] [--sleep MIN-MAX] [--dry-run]

Evaluated misses (qualified AND rejected) are remembered in
crosscheck_seen.json so daily runs only fetch genuinely new UUIDs;
the file is saved incrementally after each evaluation, so a 429-stop
preserves progress and the next run resumes where it left off.
(Rejections are never added to scout_seen.json, so the Apify scout can
still surface a campaign later if its terms improve.)
"""
import datetime
import json
import os
import random
import re
import sys
import time
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

WORKDIR = os.path.expanduser("~/workspace/whop-clipping")
REGISTRY = os.path.join(WORKDIR, "campaigns.md")
SEEN_FILE = os.path.join(WORKDIR, "scout_seen.json")
XCHECK_SEEN = os.path.join(WORKDIR, "crosscheck_seen.json")

LISTING_URL = "https://contentrewards.com/c/discover/clipping"
CAMPAIGN_URL = "https://contentrewards.com/c/campaigns/{}"
FIRECRAWL = "https://api.firecrawl.dev/v2/scrape"

UUID_RE = re.compile(
    r"contentrewards\.com/c/campaigns/([0-9a-f]{8}-[0-9a-f]{4}-"
    r"[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})",
    re.IGNORECASE,
)
# Relative href variant found in server-rendered listing HTML.
UUID_HREF_RE = re.compile(
    r'href="/c/campaigns/([0-9a-f]{8}-[0-9a-f]{4}-'
    r"[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\"",
    re.IGNORECASE,
)
# Firecrawl sometimes serves a stale/cached maintenance page even though the
# live site is up (seen 2026-10-19: Firecrawl returned "We'll be right back"
# while direct fetch showed 100 live campaigns). Detect it and fall back.
MAINTENANCE_MARKERS = ("we'll be right back", "temporarily unavailable")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
# Card tail: $<spent>K/$<total>K ... <creators>$<rate>/1K ](https://contentrewards.com/c/campaigns/<uuid>)
CARD_RE = re.compile(
    r"\$(?P<spent>[\d.,]+)K/\$(?P<total>[\d.,]+)K"
    r"(?:[^$\n]|\$(?!\d))*\$(?P<rate>[\d.,]+)/1K\]"
    r"\(https://contentrewards\.com/c/campaigns/"
    r"(?P<uuid>[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\)",
    re.IGNORECASE,
)

STOPPED_BY_PROVIDER = False


def firecrawl_scrape(url):
    """Scrape one URL via Firecrawl. Returns markdown text.
    Raises BlockedError on 429/403 so the run stops immediately."""
    global STOPPED_BY_PROVIDER
    body = json.dumps(
        {"url": url, "formats": ["markdown"], "onlyMainContent": True}
    ).encode()
    req = urllib.request.Request(
        FIRECRAWL, data=body,
        headers={"Content-Type": "application/json"}, method="POST",
    )
    add_surrogate_to_request(req, "custom.firecrawl",
                             allowed_hosts=["api.firecrawl.dev"])
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            payload = read_json_response(resp)
    except urllib.error.HTTPError as e:
        if e.code in (429, 403):
            STOPPED_BY_PROVIDER = True
            raise BlockedError(f"Firecrawl returned HTTP {e.code} — stopping.")
        raise
    if not payload.get("success"):
        raise RuntimeError(f"Firecrawl scrape failed for {url}: {payload}")
    return payload.get("data", {}).get("markdown", "")


class BlockedError(Exception):
    pass


def is_maintenance_page(text):
    low = text.lower()
    return any(m in low for m in MAINTENANCE_MARKERS)


def direct_fetch_html(url):
    """Fetch the raw HTML directly. Raises BlockedError on 429/403."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code in (429, 403):
            raise BlockedError(
                f"Direct fetch of {url} returned HTTP {e.code} — stopping.")
        raise


def html_to_text(html):
    """Convert server-rendered HTML to newline-separated visible text."""
    import html as htmlmod
    html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    html = re.sub(r"(?i)<br\s*/?>", "\n", html)
    html = re.sub(r"(?i)</(p|div|h[1-6]|li|tr|td|section|article|"
                  r"header|footer|button|span)>", "\n", html)
    text = re.sub(r"<[^>]+>", " ", html)
    text = htmlmod.unescape(text)
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def parse_listing_cards_html(html):
    """Card extraction from server-rendered listing HTML.

    Title = first visible text after the campaign anchor; a trailing
    " · 4d" style age marker is stripped. spent/total/rate are not
    reliably in the static HTML, so they are left as None — the
    cross-check only needs uuid + title; the filter runs on the
    campaign page.
    """
    import html as htmlmod
    out, seen = [], set()
    for m in UUID_HREF_RE.finditer(html):
        uuid = m.group(1).lower()
        if uuid in seen:
            continue
        seen.add(uuid)
        seg = html[m.end():m.end() + 3000]
        seg = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", seg)
        text = htmlmod.unescape(re.sub(r"<[^>]+>", "\n", seg))
        title = "Unknown"
        for ln in text.splitlines():
            ln = re.sub(r"\s+", " ", ln).strip()
            if ln and ln != ">":
                title = re.sub(r"\s*[·•]\s*\S+$", "", ln).strip() or "Unknown"
                break
        out.append({"title": title[:140], "uuid": uuid,
                    "spent_k": None, "total_k": None, "headline_rate": None})
    return out


def parse_campaign_page_html(html):
    """Payout/remaining/title extraction from server-rendered campaign HTML.

    Platform blocks look like:
      <img src="/c/discover-modal/icon-tiktok.svg"/> ... >TikTok<
      ... "Per 1K views" / "$2.00" ... "Min payout" / "$2.00" ...
      "Max payout" / "$1,500.00"
    """
    info = {"platforms": {}, "remaining": None, "title": None}
    for m in re.finditer(r"icon-([a-z0-9]+)\.svg", html, re.IGNORECASE):
        slug = m.group(1).lower()
        if slug in info["platforms"]:
            continue
        seg = html[m.end():m.end() + 3000]
        text = re.sub(r"\s+", " ",
                      re.sub(r"<[^>]+>", "|", seg))
        pm = re.search(
            r"\|+\s*([A-Za-z][A-Za-z .]*?)\s*\|+"
            r".*?Per 1K views\s*\|+\s*\$([\d.,]+)\s*\|+"
            r".*?Min payout\s*\|+\s*\$([\d.,]+)\s*\|+"
            r".*?Max payout\s*\|+\s*\$([\d.,]+)",
            text,
        )
        if pm:
            info["platforms"][slug] = {
                "name": pm.group(1).strip(),
                "rate": float(pm.group(2).replace(",", "")),
                "min": float(pm.group(3).replace(",", "")),
                "max": float(pm.group(4).replace(",", "")),
            }
    text_all = html_to_text(html)
    bm = re.search(r"\$([\d,]+)[^\d$]*\$([\d,]+)[^\d$]{0,20}remaining",
                   text_all)
    if bm:
        info["remaining"] = float(bm.group(2).replace(",", ""))
    else:
        bm = re.search(r"\$([\d,]+)\s*/\s*\$([\d,]+)[^\d$]{0,20}left",
                       text_all)
        if bm:
            info["remaining"] = float(bm.group(1).replace(",", ""))
    tm = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.IGNORECASE | re.DOTALL)
    if tm:
        import html as htmlmod
        t = htmlmod.unescape(re.sub(r"<[^>]+>", " ", tm.group(1)))
        info["title"] = re.sub(r"\s+", " ", t).strip()[:140] or None
    if not info["title"]:
        tm = re.search(r"^#{1,3}\s+(.+)$", text_all, re.MULTILINE)
        if tm:
            info["title"] = tm.group(1).strip()[:140]
    if not info["platforms"]:
        info["platforms"] = parse_payout_fallback(text_all)
    return info


def scrape_page(url):
    """Fetch one page. Returns (kind, payload) where kind is
    "markdown" (Firecrawl) or "html" (direct fallback).

    If Firecrawl serves the maintenance page, fall back to a direct
    HTTPS fetch. Raises loudly if both paths fail — never silently
    return an empty page.
    """
    md = firecrawl_scrape(url)
    if not is_maintenance_page(md):
        return "markdown", md
    print(f"Firecrawl served the maintenance page for {url} — "
          f"falling back to direct fetch")
    html = direct_fetch_html(url)
    if is_maintenance_page(html):
        raise RuntimeError(
            f"{url}: maintenance page on BOTH Firecrawl and direct fetch — "
            f"site appears genuinely down; aborting loudly.")
    return "html", html


def polite_sleep(smin=2.0, smax=4.0):
    time.sleep(random.uniform(smin, smax))


def parse_listing_cards(md):
    """Return list of dicts: title, uuid, spent_k, total_k, headline_rate."""
    out = []
    for m in CARD_RE.finditer(md):
        uuid = m.group("uuid")
        if not uuid:
            continue
        # Title: last non-empty text line before the budget chunk, minus
        # markdown image tags (brand logo / verified badge lines).
        head = md[max(0, m.start() - 600): m.start()]
        lines = [
            ln for ln in (
                re.sub(r"!\[[^\]]*\]\([^)]*\)", "", ln).strip()
                for ln in head.splitlines()
            )
            if ln and not set(ln) <= {"\\"}
        ]
        title = lines[-1].rstrip("\\").strip() if lines else "Unknown"
        out.append({
            "title": title[:140],
            "uuid": uuid.lower(),
            "spent_k": m.group("spent"),
            "total_k": m.group("total"),
            "headline_rate": float(m.group("rate").replace(",", "")),
        })
    # Dedupe (same card can appear twice on a page).
    seen, uniq = set(), []
    for c in out:
        if c["uuid"] not in seen:
            seen.add(c["uuid"])
            uniq.append(c)
    return uniq


def parse_campaign_page(md):
    """Extract per-platform payout blocks, budget remaining, platforms."""
    info = {"platforms": {}, "remaining": None, "title": None}
    # Payout block per platform:
    # ![](.../icon-<plat>.svg)<DisplayName>  Per 1K views  $<rate>
    # Min payout  $<min>  Max payout  $<max>
    payout_re = re.compile(
        r"icon-(?P<slug>[a-z0-9]+)\.svg\)\s*(?P<name>[A-Za-z][A-Za-z .]*?)\s*\n+"
        r"\s*Per 1K views\s*\n+\s*\$(?P<rate>[\d.,]+)\s*\n+"
        r"\s*Min payout\s*\n+\s*\$(?P<min>[\d.,]+)\s*\n+"
        r"\s*Max payout\s*\n+\s*\$(?P<max>[\d.,]+)",
        re.DOTALL,
    )
    for m in payout_re.finditer(md):
        slug = m.group("slug")
        info["platforms"][slug] = {
            "name": m.group("name").strip(),
            "rate": float(m.group("rate").replace(",", "")),
            "min": float(m.group("min").replace(",", "")),
            "max": float(m.group("max").replace(",", "")),
        }
    # Budget line: "$14,223⁦$3,277⁩ remaining" — invisible separators
    # between the two amounts; take the second as remaining. Fallback:
    # "$1,631/$11,369 left" (first = remaining in that format).
    bm = re.search(r"\$([\d,]+)[^\d$]*\$([\d,]+)[^\d$]{0,20}remaining", md)
    if bm:
        info["remaining"] = float(bm.group(2).replace(",", ""))
    else:
        bm = re.search(r"\$([\d,]+)\s*/\s*\$([\d,]+)[^\d$]{0,20}left", md)
        if bm:
            info["remaining"] = float(bm.group(1).replace(",", ""))
    # Title: first markdown heading on the page.
    tm = re.search(r"^#{1,3}\s+(.+)$", md, re.MULTILINE)
    if tm:
        info["title"] = tm.group(1).strip()[:140]
    if not info["platforms"]:
        info["platforms"] = parse_payout_fallback(md)
    return info


def parse_payout_fallback(text):
    """Tolerant payout extraction when the icon-anchored regexes miss.

    2026-12-09: all 76 cross-check misses parsed zero payout blocks and
    were recorded as rejected/no-YouTube, poisoning crosscheck_seen.json
    (spot-checks showed YouTube blocks, e.g. Higgsfield 20VC $1.00/1K).
    This fallback ignores markup/separators entirely: it flattens the
    page to words/amounts and looks for
    "<Platform> ... Per 1K views $rate ... Min payout $min ...
    Max payout $max" in order, per platform.
    """
    flat = re.sub(r"[^A-Za-z0-9$.]+", " ", text or "")
    out = {}
    for name, slug in (("YouTube", "youtube"), ("Instagram", "instagram"),
                       ("TikTok", "tiktok"), ("Facebook", "facebook")):
        m = re.search(
            name + r"\b.{0,80}?Per 1K views\s*\$([\d.,]+)"
            r".{0,80}?Min payout\s*\$([\d.,]+)"
            r".{0,80}?Max payout\s*\$([\d.,]+)",
            flat, re.IGNORECASE)
        if m:
            out[slug] = {
                "name": name,
                "rate": float(m.group(1).replace(",", "")),
                "min": float(m.group(2).replace(",", "")),
                "max": float(m.group(3).replace(",", "")),
            }
    return out


def load_known():
    """Known UUIDs from scout_seen.json keys AND campaigns.md registry."""
    known_seen, known_registry = set(), set()
    if os.path.exists(SEEN_FILE):
        known_seen = {k.lower() for k in
                      json.load(open(SEEN_FILE)).keys()}
    if os.path.exists(REGISTRY):
        known_registry = {u.lower() for u in
                          UUID_RE.findall(open(REGISTRY).read())}
    return known_seen, known_registry


def main():
    args = sys.argv[1:]
    max_pages = 10
    if "--max-pages" in args:
        max_pages = int(args[args.index("--max-pages") + 1])
    dry_run = "--dry-run" in args
    smin, smax = 2.0, 4.0
    if "--sleep" in args:
        smin, smax = (float(x) for x in
                      args[args.index("--sleep") + 1].split("-"))
    def sleep():
        polite_sleep(smin, smax)

    t0 = time.time()
    today = datetime.date.today().isoformat()
    # Previously evaluated misses (qualified or rejected) — skip re-fetching.
    xcheck = {}
    if os.path.exists(XCHECK_SEEN):
        xcheck = json.load(open(XCHECK_SEEN))
    listed = []  # all cards across pages, in order
    prev_page_uuids = None
    pages_scraped = 0
    try:
        for page in range(1, max_pages + 1):
            url = LISTING_URL if page == 1 else f"{LISTING_URL}?page={page}"
            kind, payload = scrape_page(url)
            pages_scraped += 1
            cards = (parse_listing_cards(payload) if kind == "markdown"
                     else parse_listing_cards_html(payload))
            page_uuids = {c["uuid"] for c in cards}
            print(f"page {page}: {len(cards)} cards, {len(page_uuids)} unique uuids")
            if not page_uuids or page_uuids == prev_page_uuids:
                print(f"page {page}: no new uuids (or repeats page {page-1}) — pagination done")
                break
            listed.extend(cards)
            prev_page_uuids = page_uuids
            if page < max_pages:
                sleep()
    except BlockedError as e:
        print(f"STOPPED: {e}")

    all_uuids = {c["uuid"] for c in listed}
    known_seen, known_registry = load_known()
    known = known_seen | known_registry
    # misses = listed UUIDs not in the known set and not previously evaluated,
    # first occurrence order
    misses, seen_d = [], set()
    skipped_evaluated = 0
    for c in listed:
        if c["uuid"] in xcheck:
            skipped_evaluated += 1
            continue
        if (c["uuid"] not in known and c["uuid"] not in seen_d):
            seen_d.add(c["uuid"])
            misses.append(c)

    print(f"\nlisted {len(all_uuids)} unique campaigns across {pages_scraped} pages; "
          f"known {len(all_uuids & known)} ({len(all_uuids & known_seen)} via seen.json, "
          f"{len(all_uuids & known_registry)} via registry); "
          f"{len(misses)} misses")

    qualifying = []
    detail_lines = []
    try:
        for c in misses:
            # Campaign pages are the 429-prone leg (Firecrawl per-minute
            # limits); sleep longer here than between listing pages.
            time.sleep(random.uniform(6.0, 10.0))
            kind, payload = scrape_page(CAMPAIGN_URL.format(c["uuid"]))
            info = (parse_campaign_page(payload) if kind == "markdown"
                    else parse_campaign_page_html(payload))
            plats = info["platforms"]
            yt = plats.get("youtube")
            title = info["title"] or c["title"]
            if not plats:
                # A page we cannot parse is NOT evidence of no YouTube
                # payout. Leave it unevaluated so the next run retries
                # it; recording rejected/no-YouTube here poisoned 76
                # entries on 2026-12-09 and hid them from every later run.
                detail_lines.append(
                    f"PARSE_FAIL (not recorded, will retry): {title} — "
                    f"no payout blocks parsed  "
                    f"{CAMPAIGN_URL.format(c['uuid'])}")
                continue
            rates = ", ".join(
                f"{p['name']}: ${p['rate']}/1K" for p in plats.values())
            vtu = (yt["min"] / yt["rate"] * 1000) if (yt and yt["rate"]) else 999999
            ok = (yt is not None and vtu <= 2000
                  and (info["remaining"] or 0) >= 300)
            reason = ""
            if not ok:
                reason = (
                    "no-YouTube" if yt is None
                    else f"{vtu:,.0f} views-to-unlock" if vtu > 2000
                    else f"budget ${info['remaining']}"
                )
                detail_lines.append(
                    f"MISS (filtered): {title} — {rates or 'no payout blocks parsed'} "
                    f"[{reason}]  {CAMPAIGN_URL.format(c['uuid'])}")
            else:
                views_to_unlock = yt["min"] / (yt["rate"] * 0.9) * 1000
                qualifying.append({
                    "title": title, "uuid": c["uuid"], "url": CAMPAIGN_URL.format(c["uuid"]),
                    "rates": rates, "yt_rate": yt["rate"], "min": yt["min"],
                    "max": yt["max"], "remaining": info["remaining"],
                    "views_to_unlock": views_to_unlock,
                })
                detail_lines.append(
                    f"QUALIFIES: {title} — {rates}; min ${yt['min']}, max ${yt['max']}; "
                    f"${info['remaining']:,.0f} left; views-to-unlock {views_to_unlock:,.0f}")
            # Remember the evaluation incrementally: a 429-stop preserves
            # progress and the next run resumes after the last evaluated miss.
            xcheck[c["uuid"]] = {
                "first_seen": today,
                "verdict": "qualified" if ok else "rejected",
                "reason": reason,
                "title": title,
            }
            json.dump(xcheck, open(XCHECK_SEEN, "w"), indent=1)
    except BlockedError as e:
        print(f"STOPPED: {e} — progress saved in {XCHECK_SEEN}; "
              f"next run resumes after the last evaluated miss.")

    for l in detail_lines:
        print(l)

    if qualifying and not dry_run:
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        seen = json.load(open(SEEN_FILE)) if os.path.exists(SEEN_FILE) else {}
        lines = []
        for q in qualifying:
            seen[q["uuid"]] = now
            lines.append(
                f"- {q['title']} — {q['rates']}, min ${q['min']}, max ${q['max']}, "
                f"${q['remaining']:,.0f} left, views-to-unlock {q['views_to_unlock']:,.0f} "
                f"[cross-check find]\n  {q['url']}")
        json.dump(seen, open(SEEN_FILE, "w"), indent=1)
        with open(REGISTRY, "a") as f:
            f.write(f"\n## Cross-check {today} ({len(qualifying)} new)\n")
            f.write("\n".join(lines) + "\n")
        print(f"\nappended {len(qualifying)} to {REGISTRY} + {SEEN_FILE}")

    dt = time.time() - t0
    print(f"\nSUMMARY: listed={len(all_uuids)} known={len(all_uuids & known)} "
          f"previously_evaluated={skipped_evaluated} "
          f"misses={len(misses)} qualifying={len(qualifying)} "
          f"runtime={dt:.0f}s (dry_run={dry_run})")


if __name__ == "__main__":
    main()
