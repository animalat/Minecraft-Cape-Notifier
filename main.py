from pathlib import Path
import os
import requests
import hashlib
import urllib.request, json

def get_content():
    # cape navbar
    with urllib.request.urlopen("https://minecraft.wiki/api.php?action=query&prop=revisions&titles=Template:Navbox_capes&rvslots=main&rvprop=content&formatversion=2&format=json") as url:
        data = json.loads(url.read().decode())
    content = data["query"]["pages"][0]["revisions"][0]["slots"]["main"]["content"]
    return content

def hash_hex_content(content):
    cape_hash = hashlib.sha256(content.encode())
    cape_hex = cape_hash.hexdigest()
    return cape_hex

def save_hash(path, hash):
    Path(path).write_text(hash)
def load_hash(path):
    p = Path(path)
    if p.exists():
        return p.read_text()
    else:
        return None

def notify(msg, webhook_url):
    requests.post(webhook_url, json={"content": msg})

if __name__ == "__main__":
    SCRIPT_DIR = Path(__file__).resolve().parent
    path = SCRIPT_DIR / "hash.txt"

    WEBHOOK_URL = "replace me"

    prev_hash = load_hash(path)
    cur_hash = hash_hex_content(get_content())
    if not prev_hash or prev_hash != cur_hash:
        notify("New cape found.", WEBHOOK_URL)
        save_hash(path, cur_hash)