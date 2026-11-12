#!/usr/bin/env python3
"""Validate the unlisted preview, its bound assets, and its isolated entry point."""
import hashlib
import json
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

from validate_gallery_pages import Page

REPO = Path(__file__).resolve().parents[1]
SITE = REPO / "site"


def main():
    receipt = json.loads((REPO / "docs/collaborator-preview.json").read_text())
    slug = receipt["slug"]
    page = Page(receipt["page"])
    assert hashlib.sha256((SITE / "index.html").read_bytes()).hexdigest() == receipt["homepage_sha256"]
    assert slug not in (SITE / "index.html").read_text()
    assert 'id="baseline-comparisons"' not in (SITE / "index.html").read_text()
    for relative, checksum in receipt["assets"].items():
        assert relative == receipt["page"] or relative.startswith(slug + "/"), relative
        assert hashlib.sha256((SITE / relative).read_bytes()).hexdigest() == checksum, relative
    for _, attrs in page.elements:
        for key in ("href", "src"):
            if not attrs.get(key):
                continue
            url = urlparse(urljoin(page.base, attrs[key]))
            if url.netloc == "matduet-agent.github.io":
                assert (SITE / unquote(url.path).lstrip("/")).is_file(), attrs[key]
    assert any(tag == "meta" and attrs.get("name") == "robots" and "noindex" in attrs["content"] for tag, attrs in page.elements)
    assert any(tag == "meta" and attrs.get("name") == "referrer" and attrs.get("content") == "no-referrer" for tag, attrs in page.elements)
    data = json.loads((SITE / slug / "baseline-comparisons.json").read_text())
    assert len(data["items"]) == 27
    assert {row["id"] for row in data["items"]} == {row["id"] for row in receipt["items"]}
    assert not {"e1", "e2"} & {row["id"] for row in data["items"]}
    expected_media = set()
    bindings = {row["id"]: row for row in receipt["items"]}
    for row in data["items"]:
        assert row["section"] in {"main", "appendix"}
        for key in ("video", "poster"):
            relative = row[key].split("?")[0]
            assert relative.startswith(slug + "/assets/baseline-comparisons/")
            original = relative.removeprefix(slug + "/")
            assert receipt["assets"][relative] == bindings[row["id"]]["assets"][original]
            expected_media.add(SITE / relative)
    assert expected_media == set((SITE / slug / "assets/baseline-comparisons").iterdir())
    assert len(expected_media) == 54
    print("Validated the unlisted page, 27 cases, 54 unchanged media assets, and preserved homepage.")


if __name__ == "__main__":
    main()
