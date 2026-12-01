"""Render one new video and post it to YouTube Shorts + Instagram Reels.
Env: DRY_RUN=1 renders only. Each platform is skipped if its secrets are missing.
"""
import os, subprocess, sys, time, traceback
import meta

seed = int(os.environ.get("SEED") or time.time())
out = f"out/video_{seed}.mp4"
os.makedirs("out", exist_ok=True)
subprocess.run([sys.executable, "freeze.py", str(seed), out], check=True)

import json
countdown = json.load(open(out + ".json"))["countdown"]
m = meta.make(seed, countdown)
print("Rendered", out, "|", m["title"])
if os.environ.get("DRY_RUN"):
    sys.exit(0)

failed = False
ONLY = os.environ.get("ONLY", "").strip()
if os.environ.get("UPLOADPOST_API_KEY"):
    try:
        import upload_uploadpost; upload_uploadpost.upload(out, m)
    except Exception:
        traceback.print_exc(); failed = True
if os.environ.get("YT_REFRESH_TOKEN") and ONLY in ("", "youtube"):
    try:
        import upload_youtube; upload_youtube.upload(out, m)
    except Exception:
        traceback.print_exc(); failed = True
if os.environ.get("IG_ACCESS_TOKEN") and ONLY in ("", "instagram"):
    try:
        import upload_instagram; upload_instagram.upload(out, m)
    except Exception:
        traceback.print_exc(); failed = True
sys.exit(1 if failed else 0)
