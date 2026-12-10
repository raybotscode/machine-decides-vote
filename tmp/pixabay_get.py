#!/usr/bin/env python3
"""Pixabay search + download, token-safe (key extracted from skill doc at runtime)."""
import re, subprocess, json, sys

key = None
for path in ["/home/ray/.hermes/skills/stock-images/SKILL.md",
             "/home/ray/.hermes/skills/business/stock-images/SKILL.md"]:
    try:
        for line in open(path):
            m = re.search(r'Key:\s*`([0-9a-f-]+)`', line)
            if m:
                key = m.group(1)
                break
    except FileNotFoundError:
        pass
    if key:
        break
assert key, "Pixabay key not found"

def search(term, n=4):
    q = term.replace(' ', '+')
    url = "https://pixabay.com/api/?key=" + key + "&q=" + q + "&image_type=photo&per_page=" + str(n) + "&safesearch=true"
    out = subprocess.run(["curl", "-s", "-A", "Mozilla/5.0", url], capture_output=True, text=True).stdout
    return json.loads(out)["hits"]

def download(url, dest):
    r = subprocess.run(["curl", "-sL", "-A", "Mozilla/5.0", "-o", dest, url], capture_output=True)
    with open(dest, "rb") as f:
        magic = f.read(4)
    ok = magic[:2] == b'\xff\xd8' or magic[:4] == b'\x89PNG'
    return ok

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "search":
        for term in sys.argv[2:]:
            hits = search(term)
            print("##", term)
            for h in hits:
                print(h["id"], "|", h["tags"][:40], "|", h["user"], "|", h["webformatURL"])
    elif mode == "get":
        # get <term> <dest> — download best hit
        term, dest = sys.argv[2], sys.argv[3]
        hits = search(term)
        if not hits:
            print("NO HITS"); sys.exit(1)
        h = hits[0]
        ok = download(h["largeImageURL"], dest) or download(h["webformatURL"], dest)
        print(json.dumps({"ok": ok, "id": h["id"], "user": h["user"], "tags": h["tags"], "dest": dest}))
