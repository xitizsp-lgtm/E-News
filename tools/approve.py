#!/usr/bin/env python3
"""Review stories the daily job saved as hidden drafts. Run:  python tools/approve.py
y = publish, n = delete, Enter = leave hidden for later."""
import json, os
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "stories.json")
data = json.load(open(path, encoding="utf-8"))
keep = []
for s in data:
    if s.get("auto") == 1 and s.get("ok") == 0:
        print("\n" + s["date"], s["cc"], s["sec"], "|", s["p"], "|", s["a"])
        print(s["h"]); print(s["b"]); print(s["url"])
        a = input("Publish? (y/n/Enter=later): ").strip().lower()
        if a == "y": s["ok"] = 1
        elif a == "n": continue
    keep.append(s)
json.dump(keep, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Saved.")
