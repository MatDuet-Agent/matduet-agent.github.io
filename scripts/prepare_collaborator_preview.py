#!/usr/bin/env python3
"""Export the approved local preview to an unlisted page without changing the homepage."""
from __future__ import annotations

import argparse
import hashlib
import json
import secrets
import shutil
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SITE = REPO / "site"
RECEIPT = REPO / "docs/collaborator-preview.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replace_once(text, before, after):
    assert text.count(before) == 1, before
    return text.replace(before, after, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-checkout", required=True, type=Path)
    args = parser.parse_args()
    source = args.source_checkout.resolve()
    assert source != REPO, "Use the local preview checkout as the source"
    baseline = json.loads((source / "site/baseline-comparisons.json").read_text())
    bindings = json.loads((source / "docs/baseline-comparisons-receipt.json").read_text())
    assert baseline["video_encoding"] == bindings["video_encoding"]
    assert bindings["video_encoding"]["fps"] == 30 and bindings["video_encoding"]["crf"] == 24
    assert len(baseline["items"]) == len(bindings["items"]) == 27
    assert all(row["section"] in {"main", "appendix"} for row in baseline["items"])
    assert {row["id"] for row in baseline["items"]} == {row["id"] for row in bindings["items"]}
    assert not {"e1", "e2"} & {row["id"] for row in baseline["items"]}
    slug = json.loads(RECEIPT.read_text())["slug"] if RECEIPT.exists() else "preview-" + secrets.token_hex(24)
    target = SITE / slug
    target.mkdir(parents=True, exist_ok=True)
    for row in bindings["items"]:
        for relative, checksum in row["assets"].items():
            original = source / "site" / relative
            assert sha(original) == checksum, relative
            destination = target / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, destination)
    for row in baseline["items"]:
        for field in ("video", "poster"):
            row[field] = slug + "/" + row[field]
    (target / "baseline-comparisons.json").write_text(json.dumps(baseline, indent=2) + "\n")
    for name in ("baseline-comparisons.css", "video-gallery.js", "comparison-gallery.js"):
        shutil.copyfile(source / "site" / name, target / name)
    script = (source / "site/baseline-comparisons.js").read_text()
    script = replace_once(script, "fetch('baseline-comparisons.json?", f"fetch('{slug}/baseline-comparisons.json?")
    (target / "baseline-comparisons.js").write_text(script)
    html = (source / "site/index.html").read_text()
    for name in ("baseline-comparisons.css", "baseline-comparisons.js", "video-gallery.js", "comparison-gallery.js"):
        html = replace_once(html, '"' + name + '?', '"' + slug + '/' + name + '?')
    html = replace_once(html, '<meta name="robots" content="noindex, nofollow">', '<meta name="robots" content="noindex, nofollow, noarchive">\n    <meta name="referrer" content="no-referrer">')
    page = slug + ".html"
    url = "https://matduet-agent.github.io/" + page
    html = replace_once(html, '<meta property="og:url" content="https://matduet-agent.github.io/">', f'<meta property="og:url" content="{url}">')
    (SITE / page).write_text(html)
    assets = {path.relative_to(SITE).as_posix(): sha(path) for path in sorted(target.rglob("*")) if path.is_file()}
    assets[page] = sha(SITE / page)
    receipt = {
        "schema": "matduet_collaborator_preview.v1",
        "slug": slug,
        "page": page,
        "url": url + "#baseline-comparisons",
        "access": "Unlisted public link; no password authentication",
        "homepage_sha256": sha(SITE / "index.html"),
        "source_manifest_sha256": bindings["source_manifest_sha256"],
        "video_encoding": bindings["video_encoding"],
        "excluded_tags": bindings["excluded_tags"],
        "items": bindings["items"],
        "assets": assets,
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"Prepared {len(baseline['items'])} cases at {receipt['url']}")
    print("The existing homepage and shared assets were not modified.")


if __name__ == "__main__":
    main()
