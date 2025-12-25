from pathlib import Path
import os
import logging
import requests
import difflib
import hashlib
import urllib.request, json

def get_content():
    CAPE_NAVBAR_URL = "https://minecraft.wiki/api.php?action=query&prop=revisions&titles=Template:Navbox_capes&rvslots=main&rvprop=content&formatversion=2&format=json"
    try:
        with urllib.request.urlopen(CAPE_NAVBAR_URL, timeout=5) as url:
            data = json.loads(url.read().decode())
        content = data["query"]["pages"][0]["revisions"][0]["slots"]["main"]["content"]
        return content
    except Exception as e:
        print(f'[ERROR] Failed to fetch content: {e}')
        return None

def hash_hex_content(content):
    cape_hash = hashlib.sha256(content.encode())
    cape_hex = cape_hash.hexdigest()
    return cape_hex

def save_to_file(path, hash):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    try:
        p.write_text(str(hash))
    except Exception as e:
        print(f'[ERROR] Failed to save hash: {e}')

def load_data(path):
    p = Path(path)
    try:
        if p.exists():
            return p.read_text()
    except Exception as e:
        print(f'[ERROR] Failed to load hash: {e}')
    return None

def notify(msg, webhook_url):
    try:
        resp = requests.post(webhook_url, json={"content": msg}, timeout=5)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f'[ERROR] Failed to notify: {e}')

if __name__ == "__main__":
    SCRIPT_DIR = Path(__file__).resolve().parent
    path = SCRIPT_DIR / "hash.txt"

    # recommended to use an environment variable if you are able to
    # WEBHOOK_URL = os.getenv("WEBHOOK_URL")
    WEBHOOK_URL = ""

    prev_cape_data = load_data(path)
    prev_cape_split = prev_cape_data.splitlines() if prev_cape_data else []
    content = get_content()
    if content:
        cur_cape_data = content.splitlines()
    if not prev_cape_split or prev_cape_split != cur_cape_data:
        logging.info("Hash changed, sending notification...")
        diff = difflib.ndiff(prev_cape_split, cur_cape_data)
        notify(f'@everyone\n{'\n'.join(map(lambda line: '\\' + line, filter(lambda line: not line.startswith(' '), diff)))[0:1500]}', WEBHOOK_URL)
        save_to_file(path, content)