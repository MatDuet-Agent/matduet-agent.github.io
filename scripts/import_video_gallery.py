#!/usr/bin/env python3
"""Publish only author-kept, version-matched review assets to the anonymous site."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
GROUPS = {
    'videoneumat': ('videoneumat', 'VideoNeuMat'),
    'matsynth-i2v': ('matsynth-i2v', 'MatSynth I2V'),
    'matsynth-oracle': ('matsynth-oracle', 'MatSynth Oracle'),
    'blender44': ('blender', 'Blender'),
    'substance64': ('substance', 'Substance'),
    'real64': ('real', 'Real'),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export_input_webp(source, target):
    with Image.open(source) as image:
        image.convert('RGB').save(target, 'WEBP', quality=90, method=6)


def strip_png_metadata(source, target):
    raw = source.read_bytes()
    assert raw[:8] == b'\x89PNG\r\n\x1a\n'
    parts, offset = [raw[:8]], 8
    while offset < len(raw):
        length = struct.unpack('>I', raw[offset:offset + 4])[0]
        chunk = raw[offset:offset + length + 12]
        if chunk[4:8] not in (b'tEXt', b'zTXt', b'iTXt', b'eXIf', b'tIME'):
            parts.append(chunk)
        offset += length + 12
    target.write_bytes(b''.join(parts))
    with Image.open(source) as before, Image.open(target) as after:
        assert before.tobytes() == after.tobytes()


def sanitize_blend(source, target):
    raw = subprocess.check_output(['zstd', '-q', '-d', '-c', str(source)])
    # Blender stores the last file-browser directory in a fixed-width UI field.
    # Replace only these null-terminated strings without moving any binary data.
    paths = re.findall(rb'/(?:home|Users)/[^\x00\r\n]{1,1024}\x00', raw)
    for path in paths:
        raw = raw.replace(path, b'//' + b'\0' * (len(path) - 2))
    assert not re.search(rb'/(?:home|Users|mnt)/', raw)
    assert not re.search(rb'(?i)ncj|czeng|10\.108\.', raw)
    target.write_bytes(subprocess.check_output(['zstd', '-q', '-c', '-3'], input=raw))
    assert subprocess.check_output(['zstd', '-q', '-d', '-c', str(target)]) == raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--review-dir', type=Path, required=True)
    parser.add_argument('--choices', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    review = json.loads((args.review_dir / 'dataset-videos.json').read_text())
    choices = json.loads(args.choices.read_text())
    assert choices['schema'] == 'matduet_video_gallery_decisions.v1'
    assert choices['manifest_sha256'] == review['manifest_sha256']
    rows = {row['id']: row for row in review['items']}
    decisions = {entry['id']: entry for entry in choices['decisions']}
    assert len(rows) == len(review['items'])
    assert len(decisions) == len(choices['decisions'])
    assert rows.keys() == decisions.keys()
    for identifier, row in rows.items():
        assert decisions[identifier]['shader_sha256'] == row['shader_sha256']
        assert decisions[identifier]['decision'] in ('keep', 'exclude', 'undecided')
    kept = [row for row in rows.values() if decisions[row['id']]['decision'] == 'keep']
    assert kept
    output = ROOT / 'site/assets/video-gallery'
    output.mkdir(parents=True, exist_ok=True)

    def export(row):
        assert row['ready'] and row['graph_ready']
        identity = row['id'] + '@' + row['shader_sha256']
        slug = hashlib.sha256(identity.encode()).hexdigest()[:16]
        folder = output / slug
        folder.mkdir(exist_ok=True)
        for key in ('video', 'poster', 'graph', 'blend'):
            source = args.review_dir / row[key]
            assert source.is_file()
            if key + '_sha256' in row:
                assert sha(source) == row[key + '_sha256'], (row['id'], key)
        public = {'id': slug, 'group': GROUPS[row['group']][0], 'title': row['title']}
        prefix = f'assets/video-gallery/{slug}/'
        source_input = row['input']
        if source_input['kind'] == 'image':
            source = args.review_dir / source_input['image']
            assert sha(source) == source_input['sha256']
            export_input_webp(source, folder / 'input.webp')
            (folder / 'input.png').unlink(missing_ok=True)
            public['input'] = {'kind': 'image', 'image': prefix + 'input.webp'}
        else:
            prompt = source_input['prompt']
            assert hashlib.sha256(prompt.encode()).hexdigest() == source_input['prompt_sha256']
            public['input'] = {'kind': 'text', 'prompt': prompt}
        if row.get('edit_description'):
            public['edit'] = row['edit_description']
        with Image.open(args.review_dir / row['poster']) as poster:
            poster.convert('RGB').resize((512, 512), Image.Resampling.LANCZOS).save(folder / 'poster.webp', 'WEBP', quality=85, method=6)
        graph = (args.review_dir / row['graph']).read_text()
        assert not re.search(r'(?i)/Users/|/home/|/mnt/|ncj|czeng|10\.108\.|<script|<foreignObject|href=["\']https?:', graph)
        shutil.copyfile(args.review_dir / row['graph'], folder / 'graph.svg')
        sanitize_blend(args.review_dir / row['blend'], folder / 'material.blend')
        video = folder / 'sequence.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(args.review_dir / row['video']),
                        '-map_metadata', '-1', '-an', '-vf', 'scale=512:512:flags=lanczos',
                        '-c:v', 'libx264', '-threads', '2', '-fps_mode', 'passthrough',
                        '-preset', 'medium', '-crf', '24', '-pix_fmt', 'yuv420p',
                        '-movflags', '+faststart', str(video)], check=True)
        probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                            '-count_frames', '-show_entries',
                            'stream=width,height,nb_read_frames,r_frame_rate,codec_name,pix_fmt',
                            '-of', 'json', str(video)]))['streams'][0]
        assert (probe['width'], probe['height'], probe['nb_read_frames'], probe['r_frame_rate']) == (512, 512, '81', '30/1')
        assert probe['codec_name'] == 'h264' and probe['pix_fmt'] == 'yuv420p'
        for key, name in [('video', 'sequence.mp4'), ('poster', 'poster.webp'), ('graph', 'graph.svg'), ('blend', 'material.blend')]:
            public[key] = prefix + name
        receipt = {'source_id': row['id'], 'public_id': slug, 'shader_sha256': row['shader_sha256'],
                   'source_video_sha256': row['video_sha256'],
                   'source_blend_sha256': row['blend_sha256'],
                   'assets': {file.name: sha(file) for file in sorted(folder.iterdir())}}
        if source_input['kind'] == 'image':
            receipt['source_input_sha256'] = source_input['sha256']
        print('Prepared ' + row['id'], flush=True)
        return public, receipt

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(export, kept))
    public_ids = {entry[0]['id'] for entry in results}
    for path in output.iterdir():
        if path.is_dir() and path.name not in public_ids:
            shutil.rmtree(path)
    public = {'groups': [{'id': group, 'label': label} for group, label in GROUPS.values()],
              'items': [entry[0] for entry in results]}
    manifest_path = ROOT / 'site/video-gallery.json'
    # Curated collections have their own assets and receipts, outside the dataset import.
    if manifest_path.exists():
        collections = json.loads(manifest_path.read_text()).get('collections', [])
        if collections:
            public['collections'] = collections
    manifest_path.write_text(json.dumps(public, ensure_ascii=False, separators=(',', ':')) + '\n')
    receipt = {'schema': 'matduet_public_gallery_release.v1',
               'source_manifest_sha256': review['manifest_sha256'],
               'selection_sha256': sha(args.choices), 'selection_created': choices['created'],
               'video_encoding': 'H.264 CRF 24, 512 square, 81 frames, 30 fps, faststart',
               'input_encoding': 'WebP quality 90, original 512 square, metadata omitted',
               'poster_encoding': 'WebP quality 85, 512 square, metadata omitted',
               'items': [entry[1] for entry in results]}
    (ROOT / 'docs/video-gallery-release.json').write_text(json.dumps(receipt, indent=2) + '\n')
    total = sum(path.stat().st_size for path in (ROOT / 'site').rglob('*') if path.is_file())
    assert total < 1_000_000_000, f'Published site exceeds the Pages size budget: {total}'
    print(json.dumps({'selected': len(results), 'site_bytes': total}), flush=True)


if __name__ == '__main__':
    main()
