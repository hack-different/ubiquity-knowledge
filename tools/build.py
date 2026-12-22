"""Build a portable, offline index from the fetch.py cache."""
import csv
import json
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from fetch import product_url

ROOT = Path(__file__).resolve().parents[1] / "index"


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)


def link(label, url):
    return f"[{label}](<{url}>)" if url else "—"


def build(cache, snapshot, out=ROOT):
    products = json.loads((cache / "products.json").read_text())
    feed = json.loads((cache / "feed.json").read_text())["_embedded"]["firmware"]
    if not products or not feed or len(feed) >= 24900:
        raise ValueError("Check empty or potentially truncated catalog")
    if len({p["slug"].lower() for p in products}) != len(products):
        raise ValueError("Duplicate device slug")

    entries = []
    urls = defaultdict(list)
    for f in sorted(feed, key=lambda f: (f["product"], f["platform"], f["created"], f["id"])):
        if f["channel"] not in {"release", "lts", "release-cn"}:
            continue
        url = f["_links"].get("data", {}).get("href")
        if url:
            urls[url].append(f["id"])
        entries.append([f["id"], f["product"], f["platform"], f["version"], f["channel"],
                        f["created"], " ".join(f.get("models", [])), f.get("file_size"),
                        f.get("sha256_checksum"), url])

    devices, mappings, releases, histories = [], [], {}, {}
    groups = defaultdict(list)
    for p in sorted(products, key=lambda p: p["name"].casefold()):
        slug, model, title = p["slug"], p["name"], p["title"]
        rows = json.loads((cache / (slug + ".page")).read_text())
        if rows is None:
            raise ValueError(f"Missing product page: {slug}")
        rows.sort(key=lambda r: (date.fromisoformat(r["publishedAt"]), r["id"]), reverse=True)
        if len({r["id"] for r in rows}) != len(rows):
            raise ValueError(f"Duplicate release for {slug}")
        url = product_url(slug)
        latest = rows[0]["version"] if rows else ""
        published = rows[0]["publishedAt"] if rows else ""
        devices.append([slug, model, title, p["familyName"], p["subCategory"], url,
                        len(rows), latest, published])
        target = f"history/{slug}.md" if rows else url
        groups[p["familyName"]].append(
            f"| {link(model, target)} | {title} | {len(rows)} | {latest} | {published} |")
        if not rows:
            continue
        lines = [f"# {model} · {title}", "", f"[All devices](../README.md) · "
                 f"[Vendor page]({url}) · {snapshot}", "",
                 "| Published | Version | Release | Notes | File |",
                 "| --- | --- | --- | --- | --- |"]
        for r in rows:
            key = r["id"]
            mappings.append([slug, key])
            matches = urls.get(r["fileUrl"], [])
            record = [key, r["version"], r["publishedAt"], r["name"], r["filename"],
                      r["releaseNotesUrl"], r["fileUrl"], " ".join(matches)]
            if releases.setdefault(key, record) != record:
                raise ValueError(f"Inconsistent release {key}")
            notes = link("Notes", r["releaseNotesUrl"])
            filename = r["filename"] or "Download"
            file = filename if r["filename"] else "—"
            if urlsplit(r["fileUrl"] or "").hostname in {
                "dl.ui.com", "dl.ubnt.com", "fw-download.ubnt.com", "ui.com"
            }:
                file = link(filename, r["fileUrl"])
            lines.append(f"| {r['publishedAt']} | {r['version']} | {key} | {notes} | {file} |")
        histories[slug] = "\n".join(lines) + "\n"

    lines = ["# Ubiquiti devices and firmware", "",
             f"Snapshot {snapshot} · {len(devices)} products · {len(histories)} with firmware "
             f"· {len(releases):,} distinct listings", "",
             "Select a model for its release history. Models with zero listings link to the "
             "vendor page. Dates reflect publication order. Several images may share a date.", "",
             "[Research records and data guide](../README.md) · [Device CSV](devices.csv) · "
             "[Firmware CSV](firmware.csv) · [Model mappings](mappings.csv) · [Update feed](feed.csv)", ""]
    for family, items in sorted(groups.items()):
        lines += [f"## {family}", "", "| Model | Name | Listings | Most recent | Published |",
                  "| --- | --- | ---: | --- | --- |", *items, ""]
    history = out / "history"
    history.mkdir(parents=True, exist_ok=True)
    for old in history.glob("*.md"):
        if old.stem not in histories:
            old.unlink()
    (out / "README.md").write_text("\n".join(lines))
    for slug, content in histories.items():
        path = history / (slug + ".md")
        if path.exists():
            # Keep the previous date if only the snapshot timestamp changed.
            previous = re.sub(r"(?m)(^\[All devices\].* · )\d{4}-\d{2}-\d{2}$",
                              rf"\g<1>{snapshot}", path.read_text(), count=1)
            if previous == content:
                continue
        path.write_text(content)
    write_csv(out / "devices.csv", "slug model name family category source listings latest published", devices)
    write_csv(out / "mappings.csv", "slug release_id", mappings)
    write_csv(out / "firmware.csv", "release_id version published title filename notes url feed_ids",
              [releases[k] for k in sorted(releases)])
    write_csv(out / "feed.csv", "id product platform version channel created models bytes sha256 url", entries)


if __name__ == "__main__":
    build(Path(sys.argv[1]), date.fromisoformat(sys.argv[2]))
