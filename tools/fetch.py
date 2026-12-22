"""Cache public catalog metadata only. Pass a fresh directory for a new snapshot."""
import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "https://ui.com/download"


def product_url(slug):
    return BASE + "/software/" + slug.replace(".", "%2E")


def get(url):
    response = subprocess.check_output([
        "curl", "-sSL", "-w", "%{http_code}", "--compressed", "--max-time", "45", "--retry", "2", url
    ]).decode()
    if response.endswith("404"):
        return None
    if not response.endswith("200"):
        raise ValueError((url, response[-3:]))
    return response[:-3]


def field(html, name):
    payload = html.replace(r'\"', '"').split(f'"{name}":', 1)[1]
    return json.JSONDecoder().raw_decode(payload)[0]


def fetch(cache):
    cache.mkdir(parents=True, exist_ok=True)
    products = cache / "products.json"
    if not products.exists():
        products.write_text(json.dumps(field(get(BASE), "searchProducts")))
    feed = cache / "feed.json"
    if not feed.exists():
        feed.write_text(get("https://fw-update.ui.com/api/firmware?limit=25000"))

    def product(item):
        slug = item["slug"]
        if not re.fullmatch(r"[a-zA-Z0-9_.+-]+", slug):
            raise ValueError(slug)
        path = cache / (slug + ".page")
        if path.exists() and path.read_text() != "null":
            return
        time.sleep(0.25)
        html = get(product_url(slug))
        if html is None:
            print("404", slug, flush=True)
            path.write_text("null")
            return
        data = field(html, "product")
        if data["heading"]["name"] != item["name"]:
            raise ValueError((slug, data["heading"]))
        rows = [row for group in data["groups"] if group["category"] == "firmware"
                for row in group["downloads"] if row["enabled"]]
        path.write_text(json.dumps(rows))

    with ThreadPoolExecutor(4) as pool:
        jobs = [pool.submit(product, item) for item in json.loads(products.read_text())]
        for job in jobs:
            job.result()


if __name__ == "__main__":
    fetch(Path(sys.argv[1]))
