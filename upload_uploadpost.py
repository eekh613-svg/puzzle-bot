"""Post one video to YouTube Shorts + Instagram Reels through Upload-Post (accounts connected in its dashboard)."""
import os
import requests


def upload(path, meta):
    platforms = os.environ.get("UPLOADPOST_PLATFORMS", "youtube,instagram").split(",")
    data = [("user", os.environ["UPLOADPOST_USER"]), ("title", meta["caption"]),
            ("youtube_title", meta["title"]), ("youtube_description", meta["description"]),
            ("categoryId", "24"), ("privacyStatus", "public"), ("media_type", "REELS")]
    data += [("platform[]", p.strip()) for p in platforms]
    data += [("tags[]", t) for t in meta["tags"]]
    with open(path, "rb") as f:
        r = requests.post("https://api.upload-post.com/api/upload",
                          headers={"Authorization": "Apikey " + os.environ["UPLOADPOST_API_KEY"]},
                          data=data, files={"video": (os.path.basename(path), f, "video/mp4")}, timeout=900)
    print("Upload-Post:", r.status_code, r.text[:800])
    r.raise_for_status()
    return r.json()
