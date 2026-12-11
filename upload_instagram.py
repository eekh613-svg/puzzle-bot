"""Publish a Reel with the Instagram API (Instagram Login token).
The token is refreshed on every run and kept encrypted in state/ (restored via actions/cache),
so it never hits the 60-day expiry as long as the bot keeps running.
"""
import base64, hashlib, os, time
import requests
from cryptography.fernet import Fernet

API = os.environ.get("IG_API_BASE", "https://graph.facebook.com/v21.0")
STATE = "state/ig_token.enc"


def _fernet():
    key = hashlib.sha256(("puzzlebot:" + os.environ["IG_ACCESS_TOKEN"]).encode()).digest()
    return Fernet(base64.urlsafe_b64encode(key))


def _token():
    tok = os.environ["IG_ACCESS_TOKEN"]
    if tok.startswith("EAA"):  # system-user token from the app dashboard: never expires, no refresh needed
        return tok
    if os.path.exists(STATE):
        try:
            tok = _fernet().decrypt(open(STATE, "rb").read()).decode()
        except Exception:
            pass
    r = requests.get("https://graph.instagram.com/refresh_access_token",
                     params=dict(grant_type="ig_refresh_token", access_token=tok), timeout=30)
    if r.ok and r.json().get("access_token"):
        tok = r.json()["access_token"]
        os.makedirs("state", exist_ok=True)
        open(STATE, "wb").write(_fernet().encrypt(tok.encode()))
        print("Instagram token refreshed")
    else:
        print("Instagram token refresh skipped:", r.status_code)
    return tok


def _attempt(path, meta, token, uid):
    r = requests.post(f"{API}/{uid}/media", data=dict(
        media_type="REELS", upload_type="resumable", caption=meta["caption"],
        share_to_feed="true", access_token=token), timeout=60)
    if not r.ok: raise RuntimeError(f"create container {r.status_code}: {r.text[:500]}")
    cid, uri = r.json()["id"], r.json()["uri"]
    data = open(path, "rb").read()
    r = requests.post(uri, data=data, timeout=600, headers={
        "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(data)),
        "Content-Type": "application/octet-stream"})
    if not r.ok: raise RuntimeError(f"upload {r.status_code}: {r.text[:500]}")
    for _ in range(60):
        st = requests.get(f"{API}/{cid}", params=dict(fields="status_code,status", access_token=token), timeout=30).json()
        if st.get("status_code") == "FINISHED": break
        if st.get("status_code") == "ERROR": raise RuntimeError(f"processing failed: {st}")
        time.sleep(10)
    else:
        raise TimeoutError("Instagram processing timed out")
    r = requests.post(f"{API}/{uid}/media_publish", data=dict(creation_id=cid, access_token=token), timeout=60)
    if not r.ok: raise RuntimeError(f"publish {r.status_code}: {r.text[:500]}")
    return r.json()["id"]


def upload(path, meta):
    token = _token()
    uid = os.environ.get("IG_USER_ID")
    if not uid:
        me = requests.get(f"{API}/me", params=dict(fields="user_id", access_token=token), timeout=30)
        me.raise_for_status(); uid = me.json()["user_id"]
    last = None
    for attempt in range(4):
        try:
            mid = _attempt(path, meta, token, uid)
            print("Instagram: published", mid)
            return mid
        except Exception as e:
            last = e
            print(f"Instagram attempt {attempt + 1} failed: {e}")
            time.sleep(20 * (attempt + 1))
    raise last
