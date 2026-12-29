#!/usr/bin/env python3
"""Validate the approved preview and its optional public homepage release."""
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote, urljoin, urlparse

from validate_gallery_pages import Page
from import_baseline_comparisons import VIDEO_ENCODING

REPO = Path(__file__).resolve().parents[1]
SITE = REPO / "site"


def gallery_markup(html):
    """Compare the showcase independently of publication details and cache versions."""
    html = re.sub(r'<meta (?:name="(?:robots|author)"|property="og:(?:title|description)") [^>]*>', '', html)
    html = re.sub(r'<title>.*?</title>', '', html)
    html = re.sub(r'((?:styles\.css|video-gallery\.(?:js|css))\?v=)[^"]+', r'\1', html)
    html = re.sub(r'<section class="hero".*?</section>', '', html, flags=re.S)
    return re.sub(r'(<footer .*?)<p>.*?</p>', r'\1', html)


def validate_public_release(preview):
    release = json.loads((REPO / "docs/baseline-comparisons-release.json").read_text())
    assert release["source_preview_receipt_sha256"] == hashlib.sha256(
        (REPO / "docs/collaborator-preview.json").read_bytes()
    ).hexdigest()
    for key in ("source_manifest_sha256", "video_encoding", "excluded_tags", "items"):
        assert release[key] == preview[key], key
    slug = preview["slug"]
    # Reconstruct the original release from the archived preview for its checksum.
    html = (SITE / preview["page"]).read_text()
    for name in ("baseline-comparisons.css", "baseline-comparisons.js", "video-gallery.js", "comparison-gallery.js"):
        html = html.replace(slug + "/" + name, name)
    html = html.replace("https://matduet-agent.github.io/" + preview["page"], "https://matduet-agent.github.io/")
    html = html.replace("video-gallery.js?v=20260926-dataset-headings", "video-gallery.js?v=20261112-baseline-dialog")
    html = html.replace("comparison-gallery.js?v=20260921-grid", "comparison-gallery.js?v=20261112-baseline-dialog")

    public_html = (SITE / "index.html").read_text()
    assert slug not in public_html
    assert gallery_markup(public_html) == gallery_markup(html)
    for relative, checksum in release["assets"].items():
        if relative == "index.html":
            contents = html.encode()
        elif relative == "video-gallery.js":
            contents = (SITE / slug / relative).read_bytes()
        else:
            contents = (SITE / relative).read_bytes()
        assert hashlib.sha256(contents).hexdigest() == checksum, relative

    expected = json.loads((SITE / slug / "baseline-comparisons.json").read_text())
    for row in expected["items"]:
        for key in ("video", "poster"):
            row[key] = row[key].removeprefix(slug + "/")
            relative = row[key].split("?")[0]
            assert release["assets"][relative] == preview["assets"][slug + "/" + relative]
    assert json.loads((SITE / "baseline-comparisons.json").read_text()) == expected
    assert set((SITE / "assets/baseline-comparisons").iterdir()) == {
        SITE / row[key].split("?")[0] for row in expected["items"] for key in ("video", "poster")
    }
    for name in ("baseline-comparisons.css", "comparison-gallery.js"):
        assert (SITE / name).read_bytes() == (SITE / slug / name).read_bytes(), name
    assert (SITE / "baseline-comparisons.js").read_text() == (
        SITE / slug / "baseline-comparisons.js"
    ).read_text().replace(slug + "/", "")

    print("Validated the public homepage against the approved preview, including all 27 videos and posters.")


def main():
    receipt = json.loads((REPO / "docs/collaborator-preview.json").read_text())
    slug = receipt["slug"]
    page = Page(receipt["page"])
    if (REPO / "docs/baseline-comparisons-release.json").exists():
        validate_public_release(receipt)
    else:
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
    assert data["video_encoding"] == receipt["video_encoding"] == VIDEO_ENCODING
    assert len(data["items"]) == 27
    assert {row["id"] for row in data["items"]} == {row["id"] for row in receipt["items"]}
    assert not {"e1", "e2"} & {row["id"] for row in data["items"]}
    expected_media = set()
    bindings = {row["id"]: row for row in receipt["items"]}
    for row in data["items"]:
        assert row["section"] in {"main", "appendix"}
        binding = bindings[row["id"]]
        assert binding["delivery_validation"] == {"decoded_frames": 81, "fps": 30, "duration_seconds": 2.7, "frame_timestamps_checked": 81}
        assert len(binding["source_video_sha256"]) == 64
        if binding["reference"]["kind"] == "generated_video":
            assert binding["reference"]["source_fps"] == binding["reference"]["display_fps"] == 30
        for key in ("video", "poster"):
            relative = row[key].split("?")[0]
            assert relative.startswith(slug + "/assets/baseline-comparisons/")
            original = relative.removeprefix(slug + "/")
            assert receipt["assets"][relative] == bindings[row["id"]]["assets"][original]
            expected_media.add(SITE / relative)
    assert expected_media == set((SITE / slug / "assets/baseline-comparisons").iterdir())
    assert len(expected_media) == 54
    print("Validated the unlisted page, 27 cases at 30 fps / CRF 24, and 54 bound media assets.")


if __name__ == "__main__":
    main()
