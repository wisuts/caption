"""Search + download free product/lifestyle photos from Pexels or Pixabay, and log credits.

Usage:  python fetch_free.py --q "laptop desk top view" --n 3 --out <work>/img [--src pexels|pixabay] [--cutout-hint]
Keys: PEXELS_API_KEY / PIXABAY_API_KEY from ~/Desktop/marketingOS/.env (never printed).
Both licences allow commercial use without attribution, but NOT: showing identifiable people as endorsing the product,
or selling the photo itself. Every download is appended to <out>/credits.json with the page link.
Use only when the brand has no real picture for a beat (real covers/screens first: user rule "show real brand").
"""
import argparse, json, os
import requests

ENV = os.path.expanduser("~/Desktop/marketingOS/.env")


def key(name):
    if os.environ.get(name):
        return os.environ[name]
    for line in open(ENV):
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip().strip('"')
    raise SystemExit(f"{name} missing in {ENV}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--q", required=True)
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--out", required=True)
    ap.add_argument("--src", default="pexels", choices=["pexels", "pixabay"])
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    got = []
    if a.src == "pexels":
        r = requests.get("https://api.pexels.com/v1/search", params={"query": a.q, "per_page": a.n, "orientation": "portrait"},
                         headers={"Authorization": key("PEXELS_API_KEY")}, timeout=30).json()
        for p in r.get("photos", []):
            got.append({"url": p["src"]["large2x"], "page": p["url"], "author": p["photographer"], "id": p["id"],
                        "license": "Pexels License - commercial use OK, no attribution needed"})
    else:
        r = requests.get("https://pixabay.com/api/", params={"key": key("PIXABAY_API_KEY"), "q": a.q, "per_page": max(3, a.n),
                                                             "image_type": "photo", "safesearch": "true"}, timeout=30).json()
        for p in r.get("hits", [])[:a.n]:
            got.append({"url": p["largeImageURL"], "page": p["pageURL"], "author": p["user"], "id": p["id"],
                        "license": "Pixabay Content License - commercial use OK, no attribution needed"})
    cred_p = os.path.join(a.out, "credits.json")
    cred = json.load(open(cred_p)) if os.path.exists(cred_p) else []
    for g in got:
        fn = os.path.join(a.out, f"{a.src}_{g['id']}.jpg")
        open(fn, "wb").write(requests.get(g["url"], timeout=60).content)
        g.update({"file": fn, "source": a.src, "query": a.q})
        cred.append(g)
        print(fn)
    json.dump(cred, open(cred_p, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
