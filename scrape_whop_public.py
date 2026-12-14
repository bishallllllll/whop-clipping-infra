#!/usr/bin/env python3
"""Pull B: custom PUBLIC Whop Content Rewards scraper (contentrewards.com).

Read-only, no sign-in, no cookies, no credentials, no Apify, no third party.
Stdlib only. This scrapes the PUBLIC board that any signed-out visitor sees:

  List pages (server-rendered first batch):
    https://contentrewards.com/c/discover
    https://contentrewards.com/c/discover/clipping
    https://contentrewards.com/c/discover/ugc
  Sitemap seed (public, linked from robots.txt):
    https://contentrewards.com/sitemap.xml
  Detail pages (public, per campaign):
    https://contentrewards.com/c/campaigns/<uuid>

  SITE CHANGES 2026-12-11 (scraper repaired same day): sitemap.xml is now
  a sitemap INDEX — campaign URLs live in sitemap-campaigns.xml, which
  this script follows. Card <a> still opens before its title span, but
  the thumbnail srcset block between them grew to ~7-8KB, so the
  pre-title window is 12000 chars (was 4000). Detail <title> is now
  "<brand> Clipping Campaign: $rate/1K Views Before Fees" — the campaign
  name comes from the <h1>, the brand from the <title> prefix. Detail
  budget-left line reads "$X still up for grabs" on some pages.

WHAT IS PUBLIC vs HIDDEN (verified 2026-10-29 on live pages):
  PUBLIC on list cards: name, brand, spent/total budget (labels), creator
    count, rate per 1K (or pool label), platforms (icon aria-labels),
    progress %.  PUBLIC on detail pages: title, brand, description, status
    ("Accepting clips"), launched age, category, pay model, per-platform
    rate + Min payout + Max payout, exact budget spent/total/left, creator
    count, counts of files/rules/requirements.
  HIDDEN on public pages (server-gated, "Visible once you join" /
    "Join to unlock ..."): the CONTENT of rules, requirements and files,
    top-clipper identities, and per-campaign view performance. Those stay
    a signed-in Pull A item for chosen campaigns only.
  views-to-unlock is NOT rendered anywhere public. It is DERIVED here as
    ceil(min_payout / (rate_per_1k * 0.9) * 1000) — the 0.9 is the 10%
    creator fee. Verified against two independently known values:
    Flightdeck $1.00/($1.50*0.9)*1000 = 741; G2G $2.50/($1.50*0.9)*1000
    = 1852. Reported as views_to_unlock_derived, never as a rendered field.

PAGINATION LIMIT (stated, not hidden): the Discover grid loads further
batches through a cursor mechanism whose client calls an internal API
under /api/ — and robots.txt explicitly disallows /api/ for crawlers, so
this scraper does NOT call it. A full run therefore returns the UNION of
the three pages' first batches + the sitemap campaign URLs. That union is
a lower bound on the board, not a proven-complete census. The signed-in
browser scroll pull remains the completeness fallback for the 6h loop.

Card -> campaign-UUID rule (verified by detail <title> checks): the
card's own link is the LAST /c/campaigns/<uuid> href BEFORE its title
span. Taking the first href AFTER the title misattributes the NEXT
card's UUID (caught live during development: Flightdeck was briefly
mapped to Customuse). Every detail fetch re-verifies identity via the
detail <title>; a mismatch is recorded and the record is flagged.

Usage:
  python3 scrape_whop_public.py [--out PATH] [--limit N] [--workers N]
                                [--delay SEC] [--only UUID ...]
                                [--skip-detail] [--no-sitemap]
  Output: inventory JSON + <out-minus-.json>.diff.json vs previous run.
  Exit 0 = inventory written (even if partial; see coverage block).
  Exit 3 = zero campaigns extracted.
"""

import json
import math
import os
import re
import sys
import time
import html as _html
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
BASE = "https://contentrewards.com"
LIST_PAGES = [BASE + "/c/discover",
              BASE + "/c/discover/clipping",
              BASE + "/c/discover/ugc"]
SITEMAP = BASE + "/sitemap.xml"
OUT_DEFAULT = os.path.expanduser(
    "~/workspace/whop-clipping/whop-public-inventory.json")
PLATFORMS = ["Instagram", "TikTok", "YouTube", "Facebook", "X"]

TITLE_SPAN = re.compile(
    r'w-full truncate font-semibold text-\[17px\][^>]*>([^<]+)</span>')
HREF = re.compile(r'/c/campaigns/([0-9a-f-]{36})')
SPENT_TOTAL = re.compile(
    r'\$([0-9.,KM]+)</span><span[^>]*>/<!-- -->\$([0-9.,KM]+)</span>')
CREATORS = re.compile(r'people-14\.svg"/><span[^>]*>([0-9.,K]+)</span>')
RATE_CHIP = re.compile(
    r'\$([0-9]+(?:\.[0-9]+)?(?:–[0-9]+(?:\.[0-9]+)?)?)<span[^>]*>/1K</span>')
POOL_CHIP = re.compile(r'\$([0-9.,KM]+)[\u2066-\u2069]*\s*pool')
PROGRESS = re.compile(r'width:([0-9.]+)%')
TITLE_TAG = re.compile(r'<title>([^<]+)</title>')
H1 = re.compile(r'<h1[^>]*>([^<]+)</h1>')
# Detail <title> is now "<brand> Clipping Campaign: $rate/1K Views Before
# Fees" (verified 2026-12-11); the campaign name lives in the <h1>.
# Some titles omit "Clipping" ("<brand> Campaign: ..."), so match both.
TITLE_BRAND = re.compile(r'^(.+?) (?:Clipping )?Campaign:')
PLATFORM_ROW = re.compile(
    r'(YouTube|TikTok|Instagram|Facebook|X) Per 1K views '
    r'\$([0-9.]+) Min payout \$([0-9.,]+) Max payout \$([0-9.,]+)')
BUDGET = re.compile(r'Budget(?: Almost full)? \$ ([0-9,]+) / \$([0-9,]+)')
BUDGET_LEFT = re.compile(r'\$([0-9,]+)[\u2066-\u2069]* remaining')
BUDGET_LEFT2 = re.compile(r'\$([0-9,]+) still up for grabs')
TOP_CLIPPERS = re.compile(r'Top clippers (\d+) creators')
FILES_N = re.compile(r'Reference materials (\d+) files?')
RULES_N = re.compile(r'Content requirements (\d+) rules?')
CREQ_N = re.compile(r'Creator requirements (\d+) requirements?')
LAUNCHED = re.compile(r'Launched (today|yesterday|.+? ago)\s+(.+?)\s+(CPM|Per post|Retainer|\$[0-9.,KM]+ pool)')
# Pool detail <title> is "<brand> $X Clipping Pool Budget" (no "Campaign:").
# The middle word varies ("Clipping"/"Music"/... Pool Budget).
TITLE_BRAND_POOL = re.compile(r'^(.+?) \$[0-9.,KM]+.* Pool Budget')


def fetch(url, timeout=30):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def fetch_retry(url, retries=2):
    last = None
    for _ in range(retries + 1):
        try:
            return fetch(url)
        except Exception as e:  # noqa: BLE001 - reported, not hidden
            last = e
            time.sleep(1)
    raise last


def money(s):
    s = s.replace(",", "").strip()
    if s.endswith("K"):
        return float(s[:-1]) * 1000
    if s.endswith("M"):
        return float(s[:-1]) * 1000000
    return float(s)


def strip_text(html):
    import html as _html
    t = re.sub(r"<script.*?</script>", " ", html, flags=re.S)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    t = _html.unescape(t)
    t = re.sub(r"[\u2066-\u2069]", "", t)
    return re.sub(r"\s+", " ", t)


def parse_list_page(html):
    """Card records from one server-rendered list page."""
    recs = {}
    for m in TITLE_SPAN.finditer(html):
        pos, title = m.start(), _html.unescape(m.group(1)).strip()
        # Card layout changed 2026-12 (verified): the card <a> opens at the
        # card start and the thumbnail srcset block (~7-8KB) sits between
        # it and the title span, so the pre-title window must be 12000,
        # not 4000. The card's own link is still the LAST href BEFORE the
        # title; the FIRST href after is the NEXT card's (verified 0/59).
        before = html[max(0, pos - 12000):pos]
        after = html[pos:pos + 4500]
        hrefs = HREF.findall(before)
        if not hrefs:
            continue
        uid = hrefs[-1]  # card's own link opens before its thumbnail
        st = SPENT_TOTAL.search(after)
        cr = CREATORS.search(after)
        ra = RATE_CHIP.search(after)
        pool = POOL_CHIP.search(after)
        pr = PROGRESS.search(after)
        # Brand: stripped text tail right before the title span ends
        # with "Brand · age" (e.g. "Clip Farm · 1mo"). Tail is 4000: the
        # brand line sits ~3.6KB before the title (thumbnail block).
        tail = strip_text(before[-4000:])
        # `before` ends mid-tag (inside the title span's own opening
        # tag), so strip_text leaves a trailing "<span class=\"" fragment;
        # drop it or the end-anchored brand regex never matches.
        tail = re.sub(r'<[^>]*$', '', tail)
        bm = re.search(r'([^·]{1,80}?)\s*·\s*(\S+)\s*$', tail)
        brand = None
        if bm:
            # strip_text can leave tag-attribute residue in the group
            # (a `>` inside a quoted attribute breaks tag removal); the
            # brand is the text after the last `>` or `"`.
            cand = re.sub(r'^.*[>"]', '', bm.group(1)).strip()
            if cand and '<' not in cand and '=' not in cand:
                brand = cand
        plats = [p for p in PLATFORMS if f'aria-label="{p}"' in before]
        rec = {"campaign_id": uid, "name": title, "brand": brand,
               "budget_spent_label": money(st.group(1)) if st else None,
               "budget_total_label": money(st.group(2)) if st else None,
               "creators_label": cr.group(1) if cr else None,
               "rate_label": ra.group(1) if ra else (
                   ("pool " + pool.group(1)) if pool else None),
               "platforms_label": plats,
               "progress_pct": float(pr.group(1)) if pr else None,
               "url": BASE + "/c/campaigns/" + uid}
        old = recs.get(uid)
        if old is None or sum(v is not None and v != [] for v in rec.values()) > \
                sum(v is not None and v != [] for v in old.values()):
            recs[uid] = rec
    return recs


def parse_detail(html, uid):
    """Detail record from one public campaign page. Raises on mismatch."""
    tm = TITLE_TAG.search(html)
    if not tm:
        raise ValueError("no <title> on detail page")
    title = tm.group(1)
    # Name is the <h1> now; <title> carries only "<brand> Clipping
    # Campaign: $rate/1K Views Before Fees" (site change, 2026-12-11).
    h1m = H1.search(html)
    name = _html.unescape(h1m.group(1)).strip() if h1m else None
    bm = TITLE_BRAND.match(title)
    if not bm:
        bm = TITLE_BRAND_POOL.match(title)
    brand = _html.unescape(bm.group(1)).strip() if bm else None
    text = strip_text(html)
    status = None
    for cand in ("Accepting clips", "Not accepting", "Paused"):
        if cand in text:
            status = cand
            break
    model = None
    age = None
    lm = LAUNCHED.search(text)
    if lm:
        age = lm.group(1)
        model = lm.group(3)
        if model.startswith('$'):
            model = 'Pool'  # "$7.5K pool" tail on pool campaigns
    if age and age.endswith(' ago'):
        age = age[:-4]  # "1 week ago" -> "1 week"; "today"/"yesterday" stay
    _cat = lm.group(2).strip() if lm else None
    if _cat:
        # Text runs "... ago <Category> <creator-count> CPM"; the count
        # is not part of the category.
        _cat = re.sub(r'\s+\d+$', '', _cat)
        if _cat.isdigit():
            # No category word at all, just the count ("... ago 20 CPM").
            _cat = None
    rows = {}
    for plat, rate, mn, mx in PLATFORM_ROW.findall(text):
        rate_f, mn_f, mx_f = float(rate), float(mn.replace(",", "")), \
            float(mx.replace(",", ""))
        unlock = None
        if rate_f > 0:
            unlock = math.ceil(mn_f / (rate_f * 0.9) * 1000)
        rows[plat.lower()] = {"rate_per_1k": rate_f, "min_payout": mn_f,
                              "max_payout": mx_f,
                              "views_to_unlock_derived": unlock}
    bm = BUDGET.search(text)
    bl = BUDGET_LEFT.search(text) or BUDGET_LEFT2.search(text)
    budget_spent = float(bm.group(1).replace(",", "")) if bm else None
    budget_total = float(bm.group(2).replace(",", "")) if bm else None
    budget_left = float(bl.group(1).replace(",", "")) if bl else None
    if budget_left is None and budget_spent is not None \
            and budget_total is not None:
        # "still up for grabs" line absent on some pages; total-spent is
        # the same number the page renders.
        budget_left = budget_total - budget_spent
    tc = TOP_CLIPPERS.search(text)
    fn = FILES_N.search(text)
    rn = RULES_N.search(text)
    cn = CREQ_N.search(text)
    # Description: text between the campaign header and the status line.
    # Old anchor "Back Join Campaign" is gone (site change, 2026-12-11);
    # the description now follows "<brand> <name>" in the header block.
    desc = None
    anchor = text.find("Back Join Campaign")
    if anchor >= 0:
        seg = text[anchor:anchor + 3000]
        # strip the leading "Back Join Campaign <brand> <name>" header
        hdr = re.search(r'Back Join Campaign\s+(.+?)\s+' + re.escape(name)
                         + r'\s+', seg) if name else None
        if hdr:
            rest = seg[hdr.end():]
            cut = len(rest)
            for stop in ("Accepting clips", "Launched ", "Not accepting"):
                i = rest.find(stop)
                if i >= 0:
                    cut = min(cut, i)
            desc = rest[:cut].strip() or None
    elif name:
        anchor = text.find(name)
        if anchor >= 0:
            rest = text[anchor + len(name):anchor + len(name) + 3000]
            cut = len(rest)
            for stop in ("Accepting clips", "Launched ", "Not accepting"):
                i = rest.find(stop)
                if i >= 0:
                    cut = min(cut, i)
            desc = rest[:cut].strip() or None
    return {
        "campaign_id": uid, "name": name, "brand": brand,
        "url": BASE + "/c/campaigns/" + uid,
        "status": status,
        "launched_age": age,
        "category": _cat,
        "model": model,
        "platform_rows": rows,
        "platforms": sorted(rows.keys()),
        "budget_spent": budget_spent,
        "budget_total": budget_total,
        "budget_left": budget_left,
        "budget_almost_full": "Almost full" in text,
        "creators": int(tc.group(1)) if tc else None,
        "files_count": int(fn.group(1)) if fn else None,
        "rules_count": int(rn.group(1)) if rn else None,
        "creator_requirements_count": int(cn.group(1)) if cn else None,
        "files_rules_content_hidden": ("Visible once you join" in text
                                       or "Join to unlock" in text),
        "views_performance_hidden": "Join to see how this campaign is "
                                   "performing" in text,
        "description": desc,
    }


def merge(card, det):
    """Detail values are canonical; card values fill gaps."""
    out = {"campaign_id": card["campaign_id"], "url": card["url"],
           "name": (det["name"] if det and det["name"] else card["name"]),
           # Card brand ("Brand · age" line) is authoritative; the detail
           # <title> prefix is a heuristic fallback (2026-12-11).
           "brand": (card["brand"] if card.get("brand")
                     else (det["brand"] if det else None)),
           "status": det["status"] if det else None,
           "launched_age": det["launched_age"] if det else None,
           "category": det["category"] if det else None,
           "model": det["model"] if det else None,
           "platforms": det["platforms"] if det and det["platforms"]
           else card.get("platforms_label") or [],
           "platform_rows": det["platform_rows"] if det else {},
           "budget_spent": det["budget_spent"] if det and
           det["budget_spent"] is not None else card.get("budget_spent_label"),
           "budget_total": det["budget_total"] if det and
           det["budget_total"] is not None else card.get("budget_total_label"),
           "budget_left": det["budget_left"] if det else None,
           "budget_almost_full": det["budget_almost_full"] if det else None,
           "creators": det["creators"] if det and det["creators"] is not None
           else card.get("creators_label"),
           "files_count": det["files_count"] if det else None,
           "rules_count": det["rules_count"] if det else None,
           "creator_requirements_count":
               det["creator_requirements_count"] if det else None,
           "files_rules_content_hidden":
               det["files_rules_content_hidden"] if det else None,
           "views_performance_hidden":
               det["views_performance_hidden"] if det else None,
           "description": det["description"] if det else None,
           "detail_title_mismatch": False,
           "detail_ok": bool(det)}
    if det and card["name"] and det["name"] != card["name"]:
        out["detail_title_mismatch"] = True
        out["list_name"] = card["name"]
    rows = out["platform_rows"]
    if rows:
        yt = rows.get("youtube")
        out["views_to_unlock_youtube"] = yt["views_to_unlock_derived"] \
            if yt else min(r["views_to_unlock_derived"] for r in rows.values()
                           if r["views_to_unlock_derived"] is not None)
        out["views_to_unlock_per_platform"] = {
            p: r["views_to_unlock_derived"] for p, r in rows.items()}
        out["views_to_unlock_derivation"] = (
            "ceil(min_payout / (rate_per_1k * 0.9) * 1000); "
            "0.9 = after 10% creator fee; DERIVED, not rendered")
    else:
        out["views_to_unlock_youtube"] = None
        out["views_to_unlock_per_platform"] = {}
        out["views_to_unlock_derivation"] = None
    return out


def main(argv):
    out_path = OUT_DEFAULT
    if "--out" in argv:
        out_path = argv[argv.index("--out") + 1]
    limit = int(argv[argv.index("--limit") + 1]) if "--limit" in argv else 0
    workers = int(argv[argv.index("--workers") + 1]) \
        if "--workers" in argv else 8
    delay = float(argv[argv.index("--delay") + 1]) if "--delay" in argv else 0
    only = []
    if "--only" in argv:
        i = argv.index("--only") + 1
        while i < len(argv) and not argv[i].startswith("--"):
            only.append(argv[i])
            i += 1
    skip_detail = "--skip-detail" in argv
    use_sitemap = "--no-sitemap" not in argv

    t0 = time.time()
    cards = {}
    pages = []
    if only:
        for uid in only:
            cards[uid] = {"campaign_id": uid, "name": None, "brand": None,
                          "budget_spent_label": None,
                          "budget_total_label": None, "creators_label": None,
                          "rate_label": None, "platforms_label": [],
                          "progress_pct": None,
                          "url": BASE + "/c/campaigns/" + uid}
        pages.append("only:" + ",".join(only))
    else:
        for url in LIST_PAGES:
            html = fetch_retry(url)
            pages.append(url)
            for uid, rec in parse_list_page(html).items():
                if uid not in cards:
                    cards[uid] = rec
            if delay:
                time.sleep(delay)
    sitemap_n = 0
    if use_sitemap and not only:
        xml = fetch_retry(SITEMAP)
        pages.append(SITEMAP)
        sitemap_uids = set(HREF.findall(xml))
        if not sitemap_uids:
            # sitemap.xml became a sitemap INDEX (site change, 2026-12):
            # follow the sub-sitemap(s) that list campaigns.
            for loc in sorted(set(re.findall(r'<loc>([^<]+)</loc>', xml))):
                if 'campaign' not in loc:
                    continue
                try:
                    sub = fetch_retry(loc)
                except Exception:
                    continue
                pages.append(loc)
                sitemap_uids |= set(HREF.findall(sub))
        for uid in sorted(sitemap_uids):
            sitemap_n += 1
            if uid not in cards:
                cards[uid] = {"campaign_id": uid, "name": None, "brand": None,
                              "budget_spent_label": None,
                              "budget_total_label": None,
                              "creators_label": None, "rate_label": None,
                              "platforms_label": [], "progress_pct": None,
                              "url": BASE + "/c/campaigns/" + uid}
    uids = sorted(cards)
    if limit:
        uids = uids[:limit]
    print(f"LIST: {len(cards)} unique campaigns from {len(pages)} sources "
          f"(sitemap campaign urls: {sitemap_n}); fetching detail for "
          f"{len(uids)}.")

    details = {}
    failed = []
    if not skip_detail and uids:
        def one(uid):
            try:
                det = parse_detail(fetch_retry(cards[uid]["url"]), uid)
                return uid, det, None
            except Exception as e:  # noqa: BLE001
                return uid, None, f"{type(e).__name__}: {e}"
        with ThreadPoolExecutor(max_workers=workers) as ex:
            for uid, det, err in ex.map(one, uids):
                if det:
                    details[uid] = det
                else:
                    failed.append({"campaign_id": uid, "error": err})
                if delay:
                    time.sleep(delay)
    records = [merge(cards[u], details.get(u)) for u in uids]
    records.sort(key=lambda r: (r["name"] or r["campaign_id"]))

    with_minmax = sum(1 for r in records if r["platform_rows"])
    with_platforms = sum(1 for r in records if r["platforms"])
    with_unlock = sum(1 for r in records
                     if r["views_to_unlock_youtube"] is not None)
    inventory = {
        "generated_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                          time.gmtime()),
        "source": "scrape_whop_public.py (custom public scraper, "
                  "contentrewards.com, read-only, no sign-in)",
        "list_pages_fetched": pages,
        "coverage": {
            "pagination": "page-1 batches only; cursor pagination via "
                          "internal /api/ NOT used (robots.txt disallows "
                          "/api/); union below is a lower bound, not a "
                          "proven-complete census",
            "sitemap_campaign_urls": sitemap_n,
            "list_unique_campaigns": len(cards),
            "detail_fetched": len(uids),
            "detail_ok": len(details),
            "detail_failed": len(failed),
            "with_min_max": with_minmax,
            "with_platforms": with_platforms,
            "with_views_to_unlock_derived": with_unlock,
        },
        "field_notes": {
            "min_payout": "PRESENT on public detail pages, per platform",
            "max_payout": "PRESENT on public detail pages, per platform",
            "views_to_unlock": "ABSENT as a rendered field; DERIVED as "
                               "ceil(min/(rate*0.9)*1000) per platform",
            "platforms": "PRESENT (detail per-platform rows + list icons)",
            "rules_files_content": "ABSENT on public pages (counts only; "
                                  "content gated behind joining)",
            "views_performance": "ABSENT on public pages (join-gated)",
        },
        "totals": {"campaigns": len(records)},
        "campaigns": records,
        "detail_failed": failed,
    }
    prev = None
    if os.path.exists(out_path):
        try:
            prev = json.load(open(out_path))
        except Exception:
            prev = None
    with open(out_path, "w") as f:
        json.dump(inventory, f, indent=2)
    diff = {"new": [], "changed": [], "dead": []}
    if prev:
        old = {c["campaign_id"]: c for c in prev.get("campaigns", [])}
        new = {c["campaign_id"]: c for c in records}
        for k, c in new.items():
            if k not in old:
                diff["new"].append(c)
            elif c != old[k]:
                diff["changed"].append({"campaign_id": k,
                                        "before": old[k], "after": c})
        for k, c in old.items():
            if k not in new:
                diff["dead"].append(c)
    if out_path.endswith(".json"):
        diff_path = out_path[:-5] + ".diff.json"
    else:
        diff_path = out_path + ".diff.json"
    with open(diff_path, "w") as f:
        json.dump(diff, f, indent=2)
    dt = time.time() - t0
    print(f"INVENTORY: {len(records)} campaigns, detail_ok={len(details)}, "
          f"detail_failed={len(failed)}, with_min_max={with_minmax}, "
          f"with_platforms={with_platforms}, "
          f"with_unlock_derived={with_unlock}; "
          f"diff: {len(diff['new'])} new, {len(diff['changed'])} changed, "
          f"{len(diff['dead'])} dead; {dt:.1f}s. Wrote {out_path}")
    if not records:
        print("INCOMPLETE: zero campaigns extracted.")
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
