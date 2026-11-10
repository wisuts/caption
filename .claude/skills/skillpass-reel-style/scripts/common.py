"""ตัวช่วยกลางของสคริปต์ skillpass-reel-style"""
import json
import os
import subprocess
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
ASSETS = SKILL_DIR / "assets"
STYLE = json.loads((SKILL_DIR / "style.json").read_text(encoding="utf-8"))
W, H = STYLE["output"]["width"], STYLE["output"]["height"]
FPS = int(os.environ.get("SKILLPASS_FPS", STYLE["output"]["fps"]))

os.environ["PATH"] = "/opt/homebrew/bin:" + os.environ.get("PATH", "")


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def save(p, obj):
    Path(p).write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")


def run(cmd, **kw):
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
                         capture_output=True, text=True, check=True).stdout
    info = json.loads(out)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    num, den = v.get("avg_frame_rate", "30/1").split("/")
    return {"width": int(v["width"]), "height": int(v["height"]), "fps": float(num) / float(den or 1),
            "duration": float(info["format"].get("duration", 0)),
            "has_audio": any(s["codec_type"] == "audio" for s in info["streams"])}
