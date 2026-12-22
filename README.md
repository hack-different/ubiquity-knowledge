# Ubiquity Knowledge

Hack Different’s collection of Ubiquiti and UniFi research. Each directory keeps the original project layout and license where provided.

## Device and firmware index

[Browse by family and model](index/README.md) or search the page for a SKU. Each linked history lists publication dates, versions, release IDs, notes and filenames. A zero means the product page listed no enabled firmware downloads at collection time. It says nothing about support status or firmware distributed through a controller.

### Research records

| Device | Evidence in this repository | Vendor record |
| --- | --- | --- |
| [U6-Lite](index/history/u6-lite.md) | The boot log reports [U-Boot 2018.03, UniFi v1.1.49.79 and model U6-LITE](ubnt_u_boot_malware/evil_u_boot_ap.txt#L3-L26), then [BZ.mt7621.v5.60.18+13041.211030.0107](ubnt_u_boot_malware/evil_u_boot_ap.txt#L278). | [Listing 2941](https://community.ui.com/releases/426358c5-b937-47c3-9338-958b08af0555) matches the build string. The [UAL6 feed entry](https://fw-update.ui.com/api/firmware/b9cfe3b5-f738-4626-9a9a-0f2ae797fb09) uses a different URL. No byte comparison was performed. |
| [UDM-Pro](index/history/udm-pro.md) | The [parser test](ubiquity_boot/tests/test_ubiquity_tool.py#L13-L28) expects `UDM.alpinev2.v1.10.0.a2edd0c.210709.0332`. The fixture is absent from Git. | [Listing 2841](https://community.ui.com/releases/c4559fe1-52dc-4a6d-8991-d469959d366e) matches the fixture filename and the [udmpro feed URL](https://fw-update.ui.com/api/firmware/6cc49445-340f-4896-959a-b66f6f1b8da3). |
| [Protect cameras](index/README.md#unifi-protect) | The [camera project](ubnt_camera_firmware/) identifies no specific image. | Search the feed for product `uvc` to find additional camera builds by platform. |

[Local SHA-256 manifest](specimens.sha256) covers the nine archived captures, logs and binary files. Run `shasum -a 256 -c specimens.sha256` from the repository root to check them. These hashes identify the imported files only. Treat the files as untrusted.

### Working with the data

- [Devices](index/devices.csv) uses the [Ubiquiti Downloads](https://ui.com/download) search catalog, including accessories. Each row has a unique `slug` and source page.
- [Mappings](index/mappings.csv) joins each device `slug` to every enabled firmware `release_id` on that page. [Firmware](index/firmware.csv) stores each listing once. Shared versions can have multiple images. Use the ID for joins.
- [Update feed](index/feed.csv) retains [vendor API](https://fw-update.ui.com/api/firmware?limit=25000) records for `release`, `release-cn` and `lts`, including applications and platforms without product pages. The timestamps are creation times. The vendor supplies the sizes and checksums. Space-separated `feed_ids` in the firmware CSV require an exact download URL match. Blank fields mean missing metadata or no exact match.
- This snapshot covers public listings visible at collection time. Links can expire. Check the current vendor page and hardware revision before using any file. The collector retrieves metadata only.

### Refresh

[Refresh device and firmware index](https://github.com/hack-different/ubiquity-knowledge/actions/workflows/refresh-index.yml) runs daily at 06:23 UTC. You can also select **Run workflow** on `main`. It validates the rebuilt index and commits only `index/` to `main` when the CSV data changes. The catalog date records the last published refresh. Each model history shows when its contents last changed.

Use Python 3.9+ and curl from the repository root. Keep hand-written notes outside the generated `index/` tree. Use a fresh cache for each snapshot and reuse it to resume an interrupted fetch.

```sh
cache=$(mktemp -d)
python3 tools/fetch.py "$cache" &&
python3 tools/build.py "$cache" "$(date -u +%F)" &&
python3 tools/check.py
```

Review changes in counts, unmapped products and listings before committing. The collector reads the download site's embedded data and one large API response. Changes to either source can require a parser or pagination update.

## Imported projects

| Directory | Contents | Original repository |
| --- | --- | --- |
| [ubiquity_boot](ubiquity_boot/) | UniFi hardware boot process research | [ubiquity_boot](https://github.com/hack-different/ubiquity_boot) |
| [ubnt_camera_firmware](ubnt_camera_firmware/) | Camera firmware project notes | [ubnt_camera_firmware](https://github.com/hack-different/ubnt_camera_firmware) |
| [ubnt_u_boot_malware](ubnt_u_boot_malware/) | Archived firmware research specimens and records. Treat all samples as untrusted. | [ubnt_u_boot_malware](https://github.com/hack-different/ubnt_u_boot_malware) |

The [ubiquity-vulns](https://github.com/hack-different/ubiquity-vulns) repository was empty at import. It had no files or commits to migrate.

## Provenance

The import merges preserve the original main branch commit IDs. Earlier commits use paths relative to each original repository root. Each import's second parent is the corresponding source revision. The original repositories remain available for historical issues and links.

Contribute updates here in the relevant directory. Keep attribution and licensing with the source material. No repository-wide license is implied for third-party firmware.
