"""Notify IndexNow of canonical HTML changes from the published Pages tree."""
import json
import re
import sys
import urllib.request
from pathlib import Path

HOST = "sparkline.studio"


def urls(paths):
    return sorted({f"https://{HOST}/" + path.removesuffix("index.html")
                   for path in paths if re.fullmatch(r"(?:[a-zA-Z0-9_-]+/)*index\.html", path)})


def submit(paths):
    pages = urls(paths)
    if not pages:
        return
    key, = [p.stem for p in Path.cwd().glob("*.txt") if re.fullmatch("[a-f0-9]{32}", p.stem)]
    payload = json.dumps(dict(host=HOST, key=key, urlList=pages)).encode()
    request = urllib.request.Request("https://api.indexnow.org/indexnow", data=payload,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        print(f"IndexNow HTTP {response.status} for {len(pages)} URLs")
        if response.status not in (200, 202):
            raise RuntimeError("Unexpected IndexNow response")


if __name__ == "__main__":
    submit(sys.stdin.read().splitlines())
