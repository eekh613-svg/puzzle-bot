"""Render the next psychology short and post it to YouTube Shorts + Instagram Reels.
Never posts during Shabbat (Friday afternoon through Saturday, New York time).
Env: DRY_RUN=1 renders only; ONLY=youtube|instagram posts to one platform; SCRIPT=<id> forces a topic.
"""
import json, os, subprocess, sys, time, traceback, datetime
from zoneinfo import ZoneInfo

NY = datetime.datetime.now(ZoneInfo("America/New_York"))
if (NY.weekday() == 4 and NY.hour >= 12) or NY.weekday() == 5:
    if not os.environ.get("IGNORE_SHABBAT"):
        print("Shabbat - not posting.", NY); sys.exit(0)

seed = int(os.environ.get("SEED") or time.time())
used_f = "used_scripts.txt"
used = open(used_f).read().split() if os.path.exists(used_f) else []
bank = sorted(f[:-5] for f in os.listdir("scripts") if f.endswith(".json"))
fresh = [b for b in bank if b not in used]
if not fresh:                       # whole bank used: start a new round (new music sections each time)
    used, fresh = [], bank
sid = os.environ.get("SCRIPT") or fresh[seed % len(fresh)]
script_path = f"scripts/{sid}.json"
script = json.load(open(script_path))

os.makedirs("out", exist_ok=True)
out = f"out/{sid}_{seed}.mp4"
subprocess.run([sys.executable, "psych.py", script_path, out], check=True, env={**os.environ, "SEED": str(seed)})

music_meta = "assets/music/heroes_infraction.json"
credit = json.load(open(music_meta)).get("credit", "") if os.path.exists(music_meta) else ""
tags = ["psychology", "psychology facts", "mindset", "self improvement", "motivation", "brain", "shorts"]
hashtags = "#psychology #psychologyfacts #mindset #selfimprovement #motivation #shorts"
title = script["title"][:95]
desc = f"{title}\n\nFollow for daily psychology that explains your life.\n\n🎵 Music:\n{credit}\n\n{hashtags}"
meta = dict(title=title, description=desc, tags=tags,
            caption=f"{title}\n\nFollow for daily psychology 🧠\n\n🎵 {credit.splitlines()[0] if credit else ''}\n\n{hashtags} #reels")
print("Rendered", out, "|", title)
if os.environ.get("DRY_RUN"):
    sys.exit(0)

failed = False; posted = 0
ONLY = os.environ.get("ONLY", "").strip()
if os.environ.get("YT_REFRESH_TOKEN") and ONLY in ("", "youtube"):
    try:
        import upload_youtube; upload_youtube.upload(out, meta); posted += 1
    except Exception:
        traceback.print_exc(); failed = True
if os.environ.get("IG_ACCESS_TOKEN") and ONLY in ("", "instagram"):
    try:
        import upload_instagram; upload_instagram.upload(out, meta); posted += 1
    except Exception:
        traceback.print_exc(); failed = True

if posted and not os.environ.get("SCRIPT"):
    open(used_f, "w").write("\n".join(used + [sid]) + "\n")
sys.exit(1 if failed else 0)
