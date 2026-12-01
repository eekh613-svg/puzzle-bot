"""Publish a Reel via the Instagram Graph API using resumable upload (no public hosting needed)."""
import os, time
import requests

API = "https://graph.facebook.com/" + os.environ.get("IG_API_VERSION", "v21.0")


def upload(path, meta):
    uid, token = os.environ["IG_USER_ID"], os.environ["IG_ACCESS_TOKEN"]
    r = requests.post(f"{API}/{uid}/media", data=dict(
        media_type="REELS", upload_type="resumable", caption=meta["caption"],
        share_to_feed="true", access_token=token), timeout=60)
    r.raise_for_status()
    cid, uri = r.json()["id"], r.json()["uri"]

    size = os.path.getsize(path)
    with open(path, "rb") as f:
        r = requests.post(uri, data=f, timeout=600, headers={
            "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(size)})
    r.raise_for_status()

    for _ in range(60):  # wait for Instagram to process (up to ~10 min)
        st = requests.get(f"{API}/{cid}", params=dict(fields="status_code,status", access_token=token), timeout=30).json()
        if st.get("status_code") == "FINISHED": break
        if st.get("status_code") == "ERROR": raise RuntimeError(f"Instagram processing failed: {st}")
        time.sleep(10)
    else:
        raise TimeoutError("Instagram processing timed out")

    r = requests.post(f"{API}/{uid}/media_publish", data=dict(creation_id=cid, access_token=token), timeout=60)
    r.raise_for_status()
    print("Instagram media id:", r.json()["id"])
    return r.json()["id"]
