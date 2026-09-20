#!/usr/bin/env python3
"""Reencode the published selection from bound originals, preserving other assets."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import json
from pathlib import Path
import shutil
import subprocess

from import_video_gallery import ROOT, sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--review-dir', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    receipt_path = ROOT / 'docs/video-gallery-release.json'
    receipt = json.loads(receipt_path.read_text())
    review = json.loads((args.review_dir / 'dataset-videos.json').read_text())
    assert receipt['source_manifest_sha256'] == review['manifest_sha256']
    rows = {r['id']: r for r in review['items']}
    staging = ROOT / 'output/compact-gallery-videos'
    staging.mkdir(parents=True, exist_ok=True)
    before_bytes = 0
    for entry in receipt['items']:
        source = rows[entry['source_id']]
        assert source['shader_sha256'] == entry['shader_sha256']
        assert sha(args.review_dir / source['video']) == entry['source_video_sha256']
        folder = ROOT / 'site/assets/video-gallery' / entry['public_id']
        for name, digest in entry['assets'].items():
            assert sha(folder / name) == digest
        before_bytes += (folder / 'sequence.mp4').stat().st_size

    def encode(entry):
        source = args.review_dir / rows[entry['source_id']]['video']
        target = staging / (entry['public_id'] + '.mp4')
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-threads', '1', '-i', str(source),
                        '-map', '0:v:0', '-map_metadata', '-1', '-an', '-vf', 'scale=512:512:flags=lanczos',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '24', '-threads', '2',
                        '-pix_fmt', 'yuv420p', '-fps_mode', 'passthrough', '-movflags', '+faststart', str(target)], check=True)
        metadata = json.loads(subprocess.check_output([
            'ffprobe', '-v', 'error', '-threads', '1', '-count_frames', '-select_streams', 'v:0',
            '-show_entries', 'stream=width,height,nb_read_frames,avg_frame_rate,codec_name,pix_fmt,duration',
            '-of', 'json', str(target)]))['streams'][0]
        assert (metadata['width'], metadata['height'], metadata['nb_read_frames']) == (512, 512, '81')
        assert Fraction(metadata['avg_frame_rate']) == 30 and abs(float(metadata['duration']) - 2.7) < .002
        assert metadata['codec_name'] == 'h264' and metadata['pix_fmt'] == 'yuv420p'
        print('Encoded ' + entry['public_id'], flush=True)
        return target

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        encoded = list(pool.map(encode, receipt['items']))
    # Publish only after all encodes pass; keep every material/version binding intact.
    for entry, target in zip(receipt['items'], encoded):
        video = ROOT / 'site/assets/video-gallery' / entry['public_id'] / 'sequence.mp4'
        shutil.copyfile(target, video)
        entry['assets']['sequence.mp4'] = sha(video)
    receipt['video_encoding'] = 'H.264 CRF 24, 512 square, 81 frames, 30 fps, faststart'
    receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({'videos': len(encoded), 'before_bytes': before_bytes,
                      'after_bytes': sum(p.stat().st_size for p in encoded)}), flush=True)


if __name__ == '__main__':
    main()
