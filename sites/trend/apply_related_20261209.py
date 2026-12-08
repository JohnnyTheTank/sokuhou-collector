#!/usr/bin/env python3
"""2026-12-09: related-link words that still show an old heading are replaced with the target's current heading
(only for the four pages renamed this week).  Safe to run twice."""
import glob
import json
import os

CONTENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "content")
SLUGS = ("trend-nengajo-hayawari", "trend-kaldi-fukubukuro-2027", "trend-yodobashi-fukubukuro-chusen-2027",
         "trend-yakult-nesage")


def main():
    heads = {}
    for slug in SLUGS:
        with open(os.path.join(CONTENT, slug + ".json"), encoding="utf-8") as fh:
            heads["/%s/" % slug] = json.load(fh)["h1"]
    for path in glob.glob(os.path.join(CONTENT, "*.json")):
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
        stale = [x for x in d.get("related", []) if x.get("path") in heads and x.get("text") != heads[x["path"]]]
        for x in stale:
            x["text"] = heads[x["path"]]
        if stale:
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
            print("changed", os.path.basename(path))


if __name__ == "__main__":
    main()
