"""Check the committed catalog offline, including the two imported build references."""
import csv
import re
from collections import defaultdict

from build import ROOT


def read(name):
    with (ROOT / (name + ".csv")).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def keyed(name, field):
    rows = read(name)
    result = {r[field]: r for r in rows}
    assert rows and len(rows) == len(result) and "" not in result, name
    return result


devices = keyed("devices", "slug")
firmware = keyed("firmware", "release_id")
feed = keyed("feed", "id")
urls = defaultdict(set)
for key, row in feed.items():
    assert not row["sha256"] or re.fullmatch("[a-fA-F0-9]{64}", row["sha256"]), key
    if row["url"]:
        urls[row["url"]].add(key)
for key, row in firmware.items():
    assert urls[row["url"]] == set(row["feed_ids"].split()), key

mapped = defaultdict(list)
for row in read("mappings"):
    assert row["slug"] in devices
    mapped[row["slug"]].append(row["release_id"])
assert set(firmware) == {key for keys in mapped.values() for key in keys}
assert set(mapped) == {p.stem for p in (ROOT / "history").glob("*.md")}
catalog = (ROOT / "README.md").read_text()
for slug, device in devices.items():
    keys = mapped[slug]
    assert len(keys) == len(set(keys)) == int(device["listings"]), slug
    if keys:
        assert f"(<history/{slug}.md>)" in catalog, slug
        page = (ROOT / "history" / (slug + ".md")).read_text()
        assert re.findall(r"^\| [\d-]+ \| .*? \| (\d+) \|", page, re.M) == keys, slug
        assert device["published"] == max(firmware[k]["published"] for k in keys), slug
        assert device["latest"] == firmware[keys[0]]["version"], slug
assert "2941" in mapped["u6-lite"] and "13041" in firmware["2941"]["filename"]
assert "2841" in mapped["udm-pro"] and firmware["2841"]["version"] == "1.10.0"
print(f"Verified {len(devices)} products, {len(firmware)} listings and {len(feed)} feed records")
