#!/usr/bin/env python3
"""Add one story to data/stories.json. Run:  python tools/new_story.py
Write the summary in your own words (do not paste a whole article). Press Enter to skip optional fields."""
import json, os, re, datetime

path = os.path.join(os.path.dirname(__file__), "..", "data", "stories.json")
data = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []

def ask(label, default=""):
    v = input(f"{label}" + (f" [{default}]" if default else "") + ": ").strip()
    return v or default

today = datetime.date.today().isoformat()
sections = "tech sports movies gov health fin sci wx food"
s = {}
s["date"] = ask("Date (YYYY-MM-DD)", today)
s["cc"] = ask("Country code (ALL for everyone, or IN, JP, US, BS ...)", "ALL").upper()
s["sec"] = ask(f"Section ({sections})", "tech")
s["lang"] = "en"
s["h"] = ask("Headline (English)")
s["b"] = ask("Summary in your own words (English)")
s["a"] = ask("Author (or 'no byline listed')")
s["p"] = ask("News company / source name")
s["url"] = ask("Link to the original (https://...)")
ja_h, ja_b = ask("Japanese headline (optional)"), ask("Japanese summary (optional)")
hi_h, hi_b = ask("Hindi headline (optional)"), ask("Hindi summary (optional)")
img = ask("Photo file in the images folder, e.g. images/chess.jpg (optional)")
ic = ask("Photo credit (needed with a photo)")
if ja_h: s["tr"] = {"ja": {"h": ja_h, "b": ja_b}}
if hi_h: s["tr_hi"] = {"h": hi_h, "b": hi_b}
if img: s["img"], s["ic"] = img, ic
s["ok"] = 1
s["id"] = s["date"] + "-" + re.sub(r"[^a-z0-9]+", "-", s["h"].lower())[:40].strip("-")
data.append(s)
json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Saved. Refresh the page to see it.")
