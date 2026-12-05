#!/usr/bin/env python3
"""Daily news drafter. Uses a search-enabled AI (Gemini or Grok) to find recent news, write SHORT summaries
in its own words, and save them to data/stories.json. Standard library only.

Settings (environment variables):
  NEWS_PROVIDER   grok (default) or gemini
  GEMINI_API_KEY  key from aistudio.google.com        (for gemini)
  XAI_API_KEY     key from console.x.ai               (for grok)
  GEMINI_MODEL / XAI_MODEL   change the model name if the default stops working
  AUTO_PUBLISH    false (default): stories are saved hidden (ok=0) until you run tools/approve.py
                  true: stories go live immediately
  DRY_RUN         true: print what would be saved, change nothing
"""
import json, os, re, sys, datetime, urllib.request, urllib.error
from urllib.parse import urlparse

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
STORIES = os.path.join(ROOT, "data", "stories.json")
PROVIDER = os.environ.get("NEWS_PROVIDER", "grok").lower()
AUTO_PUBLISH = os.environ.get("AUTO_PUBLISH", "false").lower() == "true"
DRY_RUN = os.environ.get("DRY_RUN", "false").lower() == "true"
KEEP_DAYS = 14          # older stories are removed from the file
PER_CALL = 3            # stories asked for in each search call

SECTIONS = {  # section code: what to search for (world news, shown to every country)
    "tech": "technology, AI and cars",
    "sports": "sports (cricket, football, chess, big tournaments) and video games",
    "movies": "movies, box office and film awards",
    "gov": "government policy, infrastructure and international decisions",
    "health": "health, medicine and food safety",
    "fin": "stock markets, oil, gold and the economy",
    "sci": "science, space and new research",
    "wx": "major weather events and storms",
}
COUNTRIES = {  # country code: name. Each gets one extra search (news about that country). Add or remove freely.
    "IN": "India",
    "JP": "Japan",
}

def build_prompt(topic, where, today):
    return (
        f"Today is {today}. Search the web for the most important news from the last 24 hours about {topic}{where}.\n"
        f"Return ONLY a JSON array of up to {PER_CALL} items, no other text. Each item must have these keys:\n"
        '"headline", "summary" (exactly 2 sentences in your own words, no copied sentences, no quotation marks), '
        '"author" (the real byline, or "no byline listed"), "source" (name of the news organisation), '
        '"url" (the https address of the article you actually found), '
        '"ja_headline", "ja_summary" (Japanese), "hi_headline", "hi_summary" (Hindi).\n'
        "Rules: use only facts that appear in the articles you found. Never invent a story, a number or a URL. "
        "If you are not sure about something, leave that story out. Prefer reputable news organisations."
    )

def post_json(url, body, headers):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode())

def ask_gemini(prompt):
    key = os.environ["GEMINI_API_KEY"]
    model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
    d = post_json(url, {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                        "tools": [{"google_search": {}}], "generationConfig": {"temperature": 0.2}}, {})
    cand = d["candidates"][0]
    text = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", []))
    sources = []
    for ch in cand.get("groundingMetadata", {}).get("groundingChunks", []):
        w = ch.get("web", {})
        sources.append({"uri": w.get("uri", ""), "title": w.get("title", "")})
    return text, sources

def ask_grok(prompt):
    key = os.environ["XAI_API_KEY"]
    model = os.environ.get("XAI_MODEL", "grok-4.3")
    d = post_json("https://api.x.ai/v1/responses",
                  {"model": model, "input": [{"role": "user", "content": prompt}], "tools": [{"type": "web_search"}]},
                  {"Authorization": "Bearer " + key})
    text, sources = "", []
    for item in d.get("output", []):
        for c in item.get("content", []) if isinstance(item.get("content"), list) else []:
            if c.get("type") in ("output_text", "text"):
                text += c.get("text", "")
                for a in c.get("annotations", []):
                    if a.get("url"):
                        sources.append({"uri": a["url"], "title": a.get("title", "")})
    for u in d.get("citations", []) or []:
        sources.append({"uri": u if isinstance(u, str) else u.get("url", ""), "title": ""})
    return text, sources

def host(u):
    h = urlparse(u).netloc.lower()
    return h[4:] if h.startswith("www.") else h

def host_ok(url, sources):
    """Only keep a story if its link's website was among the pages the search actually found."""
    h = host(url)
    if not h:
        return False
    for s in sources:
        sh, t = host(s["uri"]), s["title"].lower().strip()
        if sh and (h == sh or h.endswith("." + sh) or sh.endswith("." + h)):
            return True
        if t and "." in t and (t == h or t in h or h in t):
            return True
    return False

def parse_items(text):
    text = re.sub(r"```(?:json)?", "", text)
    i, j = text.find("["), text.rfind("]")
    if i < 0 or j < 0:
        return []
    try:
        data = json.loads(text[i:j + 1])
    except ValueError:
        return []
    return data if isinstance(data, list) else []

def clean(s, n):
    return re.sub(r"\s+", " ", str(s or "")).strip()[:n]

def make_story(it, cc, sec, today, sources):
    h, b = clean(it.get("headline"), 160), clean(it.get("summary"), 600)
    url, src = clean(it.get("url"), 500), clean(it.get("source"), 80)
    if not h or len(b) < 40 or not src or not url.startswith("https://") or not host_ok(url, sources):
        return None
    s = {"date": today, "cc": cc, "sec": sec, "lang": "en", "h": h, "b": b,
         "a": clean(it.get("author"), 80) or "no byline listed", "p": src, "url": url,
         "ok": 1 if AUTO_PUBLISH else 0, "auto": 1}
    if it.get("ja_headline") and it.get("ja_summary"):
        s["tr"] = {"ja": {"h": clean(it["ja_headline"], 160), "b": clean(it["ja_summary"], 600)}}
    if it.get("hi_headline") and it.get("hi_summary"):
        s["tr_hi"] = {"h": clean(it["hi_headline"], 160), "b": clean(it["hi_summary"], 600)}
    s["id"] = today + "-" + cc.lower() + "-" + sec + "-" + re.sub(r"[^a-z0-9]+", "-", h.lower())[:36].strip("-")
    return s

def main():
    ask = {"gemini": ask_gemini, "grok": ask_grok}.get(PROVIDER)
    if not ask:
        sys.exit("NEWS_PROVIDER must be gemini or grok")
    today = datetime.date.today().isoformat()
    data = json.load(open(STORIES, encoding="utf-8")) if os.path.exists(STORIES) else []
    seen = {d.get("url") for d in data if d.get("url")}
    jobs = [("ALL", sec, topic, "") for sec, topic in SECTIONS.items()]
    jobs += [(cc, "gov", "government, sports, finance and weather", f" in {name}") for cc, name in COUNTRIES.items()]
    added = []
    for cc, sec, topic, where in jobs:
        try:
            text, sources = ask(build_prompt(topic, where, today))
        except (urllib.error.URLError, KeyError, ValueError, IndexError) as e:
            print(f"[skip] {cc}/{sec}: {type(e).__name__}: {e}")
            continue
        got = 0
        for it in parse_items(text):
            s = make_story(it, cc, sec, today, sources) if isinstance(it, dict) else None
            if s and s["url"] not in seen:
                seen.add(s["url"]); added.append(s); got += 1
        print(f"{cc}/{sec}: {got} stories kept")
    cut = (datetime.date.today() - datetime.timedelta(days=KEEP_DAYS)).isoformat()
    data = [d for d in data if str(d.get("date", "")) >= cut] + added
    print(f"Total new: {len(added)}  (live now: {AUTO_PUBLISH})")
    if DRY_RUN:
        print(json.dumps(added, ensure_ascii=False, indent=1)[:3000]); return
    json.dump(data, open(STORIES, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
