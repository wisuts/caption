"""Turn one still 3D picture into a short moving clip with Kling 3.0 on kie.ai — COSTS kie.ai credits. Ask the user first.

Usage:
    python kie_video.py --image-url <public https url of the start frame> --prompt "what moves" --out work/vid/gift.mp4
                        [--end-url <url of last frame>] [--duration 5] [--mode pro|std] [--credits work/vid/credits.json]
Price (kie.ai pricing page, 2026-11-30): std 720p ≈ $0.38 / 5 s, pro 1080p ≈ $0.51 / 5 s, no sound.
The start-frame URL can be the tempfile URL kie_image.py stores in its credits file ("page"), while it is still alive.
API (docs.kie.ai/market/kling/kling-3-0): POST /api/v1/jobs/createTask {"model":"kling-3.0/video","input":{prompt, image_urls,
sound, duration, mode, multi_shots}}; poll GET /api/v1/jobs/recordInfo?taskId= → data.state, data.resultJson (string) → resultUrls[0].
"""
import argparse, json, os, time
import requests

ENV = os.path.expanduser("~/Desktop/marketingOS/.env")
API = "https://api.kie.ai/api/v1/jobs"


def key():
    for line in open(ENV):
        if line.startswith("KIE_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    raise SystemExit("KIE_API_KEY missing")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image-url", required=True)
    ap.add_argument("--end-url")
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--duration", default="5")
    ap.add_argument("--mode", default="pro")
    ap.add_argument("--credits")
    a = ap.parse_args()
    h = {"Authorization": f"Bearer {key()}", "Content-Type": "application/json"}
    urls = [a.image_url] + ([a.end_url] if a.end_url else [])
    body = {"model": "kling-3.0/video", "input": {"prompt": a.prompt, "image_urls": urls, "sound": False,
                                                 "duration": str(a.duration), "mode": a.mode, "multi_shots": False}}
    r = requests.post(f"{API}/createTask", headers=h, json=body, timeout=60).json()
    task = (r.get("data") or {}).get("taskId")
    if not task:
        raise SystemExit(f"createTask failed: {json.dumps(r)[:400]}")
    print("task", task, flush=True)
    for i in range(300):  # up to ~15 min
        time.sleep(3)
        d = requests.get(f"{API}/recordInfo", headers=h, params={"taskId": task}, timeout=60).json().get("data") or {}
        st = d.get("state")
        if st == "success":
            url = json.loads(d["resultJson"])["resultUrls"][0]
            os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
            open(a.out, "wb").write(requests.get(url, timeout=300).content)
            if a.credits:
                c = json.load(open(a.credits)) if os.path.exists(a.credits) else {}
                c[os.path.basename(a.out)] = {"source": "kie.ai kling-3.0/video", "mode": a.mode, "duration": a.duration,
                                              "start": a.image_url, "prompt": a.prompt, "url": url,
                                              "license": "AI output (check kie.ai / Kling terms)", "commercial_ok": "yes (verify)"}
                json.dump(c, open(a.credits, "w"), ensure_ascii=False, indent=1)
            print("saved", a.out)
            return
        if st == "fail":
            raise SystemExit(f"failed: {d.get('failMsg') or json.dumps(d)[:400]}")
        if i % 10 == 0:
            print("state", st, flush=True)
    raise SystemExit("timed out")


if __name__ == "__main__":
    main()
