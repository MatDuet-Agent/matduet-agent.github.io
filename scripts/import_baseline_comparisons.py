#!/usr/bin/env python3
"""Prepare paper comparison strips with the website's 30 fps / CRF 24 encoding."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DATASETS = {"MatSynth": "MatSynth", "Blender44": "Blender", "Substance64": "Substance", "Real64": "Real", "VideoNeuMat": "VideoNeuMat"}
TITLES = {
    "B1": "Colorful dot pattern", "B2": "Galvanized zinc", "B3": "Avocado skin",
    "B4": "Cheese", "B5": "Fine wood grain",
    "S1": "Blue tiles", "S2": "Staggered bricks", "S3": "Rusty tread plate",
    "S4": "Checkerboard carpet", "S5": "Concrete layers",
    "M1": "Painted metal with rust", "M2": "Dark stone tiles", "M3": "Wood grain",
    "M4": "Parquet flooring", "M5": "Glossy red tiles",
    "R1": "Polished wood", "R3": "Green ceramic tiles", "R4": "Weathered wood knot",
    "R5": "Vertical wood grain", "R6": "Scratched wood",
    "V1": "Carved ornamental relief", "V2": "Orange peel", "V3": "Faceted crystal",
    "V4": "Moss", "V5": "Blue mosaic tiles", "V6": "Iridescent wing", "V7": "Brown leather",
    "E1": "Brown surface with seam", "E2": "Dark textured surface",
}
# These earlier previews were removed from the website at the author's request.
EXCLUDED_TAGS = {"E1", "E2"}
VIDEO_ENCODING = {
    "codec": "h264", "encoder": "libx264", "profile": "High", "pix_fmt": "yuv420p",
    "preset": "medium", "crf": 24, "fps": 30, "frames": 81,
    "dimensions": [3128, 672], "duration_seconds": 2.7, "faststart": True,
    "frame_policy": "All 81 source frames retained in order; no interpolation, duplication, or dropping.",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_video(ffmpeg, path):
    result = subprocess.run([
        ffmpeg, "-nostdin", "-hide_banner", "-threads", "1", "-i", str(path),
        "-map", "0:v:0", "-vf", "showinfo", "-threads", "1", "-f", "null", "-",
        "-progress", "pipe:1", "-nostats",
    ], capture_output=True, text=True, check=True)
    stream = next(line for line in result.stderr.splitlines() if "Stream #0:0" in line and "Video:" in line)
    assert "h264 (High)" in stream and "yuv420p" in stream and "3128x672" in stream, stream
    assert ", 30 fps," in stream and "Duration: 00:00:02.70" in result.stderr
    frames = re.findall(r"\bn:\s*(\d+)\s+pts:\s*-?\d+\s+pts_time:([\d.e+-]+)", result.stderr)
    assert [int(index) for index, _ in frames] == list(range(81)), path
    assert all(abs(float(timestamp) - int(index) / 30) < 1e-5 for index, timestamp in frames)
    assert int(re.findall(r"^frame=(\d+)$", result.stdout, re.M)[-1]) == 81
    data = path.read_bytes()
    assert float(re.search(rb"crf=([\d.]+)", data).group(1)) == 24
    assert data.index(b"moov") < data.index(b"mdat"), "Faststart metadata must precede media"
    return {"decoded_frames": 81, "fps": 30, "duration_seconds": 2.7, "frame_timestamps_checked": 81}


def encode_video(clip, ffmpeg, staging):
    original = Path(clip["video"])
    original_hash = sha(original)
    assert original_hash == clip["video_sha256"]
    tag = clip["identity"]["case"]["tag"]
    target = staging / (tag.lower() + "-" + original_hash[:12] + ".mp4")
    record = target.with_suffix(".json")
    if target.exists() and record.exists():
        previous = json.loads(record.read_text())
        assert previous["source_video_sha256"] == original_hash and previous["encoding"] == VIDEO_ENCODING
        assert sha(target) == previous["video_sha256"]
        return target, previous["validation"]
    temporary = target.with_suffix(".pending.mp4")
    # Replace input timestamps while retaining every decoded frame in order.
    subprocess.run([
        ffmpeg, "-nostdin", "-v", "error", "-y", "-threads", "1", "-r", "30", "-i", str(original),
        "-map", "0:v:0", "-map_metadata", "-1", "-an",
        "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-threads", "2",
        "-pix_fmt", "yuv420p", "-fps_mode", "passthrough", "-movflags", "+faststart", str(temporary),
    ], check=True)
    validation = validate_video(ffmpeg, temporary)
    temporary.replace(target)
    record.write_text(json.dumps({"source_video_sha256": original_hash, "video_sha256": sha(target),
                                 "encoding": VIDEO_ENCODING, "validation": validation}, indent=2) + "\n")
    print(f"Encoded and decoded {tag}: 81 frames, 30 fps, CRF 24", flush=True)
    return target, validation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sources = parser.add_mutually_exclusive_group(required=True)
    sources.add_argument("--run-dir", type=Path)
    sources.add_argument("--manifest", type=Path, help="Combined manifest for a validated reference revision")
    parser.add_argument("--destination-checkout", type=Path, default=REPO)
    parser.add_argument("--ffmpeg", default=shutil.which("ffmpeg"))
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    assert args.ffmpeg, "Provide --ffmpeg when ffmpeg is not on PATH"
    repo = args.destination_checkout.resolve()
    site = repo / "site"
    source = args.manifest if args.manifest else args.run_dir / "horizontal/manifest.json"
    manifest = json.loads(source.read_text())
    assert not manifest["pending"], "Only import a completed comparison run"
    clips = manifest["clips"]
    assert {clip["identity"]["case"]["tag"] for clip in clips} == set(TITLES)
    assert len(clips) == len(TITLES) == 29
    clips = [clip for clip in clips if clip["identity"]["case"]["tag"] not in EXCLUDED_TAGS]
    assert len(clips) == 27
    assert all(clip["identity"]["case"]["section"] in {"main", "appendix"} for clip in clips)
    staging = repo / "output/baseline-web-30fps-crf24"
    staging.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        encoded = list(pool.map(lambda clip: encode_video(clip, args.ffmpeg, staging), clips))
    public = {"schema": "matduet_baseline_comparisons.v1", "video_encoding": VIDEO_ENCODING, "items": []}
    receipt = {"schema": "matduet_baseline_comparison_receipt.v1", "source_manifest_sha256": sha(source), "publication": "local preview source for unlisted collaborator page", "video_encoding": VIDEO_ENCODING, "excluded_tags": sorted(EXCLUDED_TAGS), "items": []}
    for clip, (video, validation) in zip(clips, encoded):
        identity = clip["identity"]
        case = identity["case"]
        tag = case["tag"]
        assert identity["dimensions"] == [3128, 672]
        assert identity["frames"] == clip["decoded_frames"] == 81
        assert identity["fps"] == 15
        assert [method["method"] for method in identity["methods"]] == ["material-apprentice", "vlmaterial", "blenderalchemy", "viga", "matduet"]
        original_video = Path(clip["video"])
        poster = original_video.with_name(original_video.stem + "-frame-00.jpg")
        paths = {}
        hashes = {}
        for kind, original, suffix in [("video", video, ".mp4"), ("poster", poster, ".jpg")]:
            relative = Path("assets/baseline-comparisons") / (tag.lower() + suffix)
            target = site / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            original_hash = sha(original)
            if not target.exists() or sha(target) != original_hash:
                temporary = target.with_suffix(target.suffix + ".pending")
                shutil.copyfile(original, temporary)
                assert sha(temporary) == original_hash
                temporary.replace(target)
            paths[kind] = relative.as_posix() + "?v=" + original_hash[:12]
            hashes[relative.as_posix()] = original_hash
        public["items"].append({"id": tag.lower(), "tag": tag, "title": TITLES[tag], "dataset": DATASETS[case["dataset"]], "section": case["section"], "reference_kind": identity["reference"]["kind"], "reference_label": identity["reference"]["label"], **paths})
        reference = {k: v for k, v in identity["reference"].items() if k != "path"}
        if reference["kind"] == "generated_video":
            reference["display_fps"] = 30
            reference["frame_policy"] = "Source frame i maps to comparison frame i, for i=0..80. All original frames retained at the original 30 fps; no interpolation or temporal shift."
        receipt["items"].append({"id": tag.lower(), "case": case, "source_video_sha256": clip["video_sha256"], "video_sha256": sha(video), "delivery_validation": validation, "methods": [{k: m[k] for k in ("method", "program_sha256", "display_gain")} for m in identity["methods"]], "reference": reference, "assets": hashes})
    for target, content in [(site / "baseline-comparisons.json", public), (repo / "docs/baseline-comparisons-receipt.json", receipt)]:
        temporary = target.with_suffix(".json.pending")
        temporary.write_text(json.dumps(content, indent=2) + "\n")
        temporary.replace(target)
    for tag in EXCLUDED_TAGS:
        for suffix in (".mp4", ".jpg"):
            (site / "assets/baseline-comparisons" / (tag.lower() + suffix)).unlink(missing_ok=True)
    print(f"Prepared {len(clips)} videos at 30 fps / CRF 24, preserving source bindings and posters. No deployment performed.")


if __name__ == "__main__":
    main()
