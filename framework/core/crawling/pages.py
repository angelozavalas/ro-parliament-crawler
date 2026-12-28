"""Download cdep.ro pages once and reuse the saved copy."""

import os
import time

import requests

PAUSE_SECONDS = 1 # never lower this: cdep.ro is a public institution's site

def get_page(url, path):
    """Return the page's text, downloading it only if it is not saved yet."""
    if not os.path.exists(path):
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        with open(path, "wb") as f:
            f.write(response.content) # the raw page, exactly as cdep.ro serves it
        time.sleep(PAUSE_SECONDS) # pause only after a real download

    with open(path, encoding="utf-8") as f:
        return f.read()