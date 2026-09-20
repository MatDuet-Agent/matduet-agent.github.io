#!/usr/bin/env python3
"""Import a checksum-bound author selection as compact anonymous comparisons."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

from PIL import Image
from import_video_gallery import sanitize_blend, sha, export_input_webp

ROOT = Path(__file__).resolve().parents[1]
IMAGE_TITLES = {
    'i2v_adobestock_1228231055': 'Grilled meat',
    'i2v_adobestock_1667862821': 'Coarse brown knit',
    'i2v_adobestock_1676844567': 'Mossy stone wall',
    'i2v_adobestock_1847067713': 'Loop-pile carpet',
    'i2v_adobestock_1862872390': 'Layered sandstone',
    'i2v_adobestock_80744260': 'Green veined marble',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--review-dir', type=Path, required=True)
    parser.add_argument('--choices', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    manifest_path = args.review_dir / 'manifest.json'
    review = json.loads(manifest_path.read_text())
    choices = json.loads(args.choices.read_text())
    assert choices['schema'] == 'matduet_videoneumat_pair_decisions.v1'
    assert choices['manifest_sha256'] == sha(manifest_path)
    rows = {r['id']: r for r in review['items']}
    decisions = {c['id']: c for c in choices['decisions']}
    assert len(rows) == len(review['items']) == len(decisions) == len(choices['decisions']) == 112
    assert rows.keys() == decisions.keys()
    for identifier, row in rows.items():
        decision = decisions[identifier]
        assert decision['decision'] in ('keep', 'exclude', 'undecided')
        assert isinstance(decision['note'], str)
        for key in ('case', 'shader_sha256', 'render_sha256', 'pair_sha256'):
            assert decision[key] == row[key], (identifier, key)
        assert decision['reference_sha256'] == row['reference']['sha256']
    kept = [r for r in rows.values() if decisions[r['id']]['decision'] == 'keep']
    assert kept
    site = ROOT / 'site'
    existing = json.loads((site / 'video-gallery.json').read_text())
    existing_rows = {r['id']: r for r in existing['items']}
    existing_receipts = json.loads((ROOT / 'docs/video-gallery-release.json').read_text())
    reusable = {(r['source_id'], r['shader_sha256']): r for r in existing_receipts['items']}
    output = site / 'assets/comparison-gallery'
    output.mkdir(parents=True, exist_ok=True)

    def export(row):
        identity = row['id'] + '@' + row['shader_sha256'] + '@' + row['pair_sha256'] + '@512-crf24'
        slug = hashlib.sha256(identity.encode()).hexdigest()[:16]
        folder = output / slug
        folder.mkdir(exist_ok=True)
        prefix = f'assets/comparison-gallery/{slug}/'
        for key in ('pair', 'poster', 'graph', 'blend'):
            assert sha(args.review_dir / row[key]) == row[key + '_sha256']
        public = {'id': slug, 'title': IMAGE_TITLES.get(row['case'], row['title'])}
        previous = reusable.get((row['id'], row['shader_sha256']))
        prior = existing_rows[previous['public_id']] if previous else None
        if previous:
            assert previous['source_blend_sha256'] == row['blend_sha256']
            assert previous['assets']['graph.svg'] == row['graph_sha256']
            for key in ('graph', 'blend'):
                public[key] = prior[key]
                assert sha(site / prior[key]) == previous['assets'][Path(prior[key]).name]
        else:
            graph = (args.review_dir / row['graph']).read_text()
            assert not re.search(r'(?i)/Users/|/home/|/mnt/|ncj|czeng|10\.108\.|<script|<foreignObject|href=["\']https?:', graph)
            shutil.copyfile(args.review_dir / row['graph'], folder / 'graph.svg')
            sanitize_blend(args.review_dir / row['blend'], folder / 'material.blend')
            public.update(graph=prefix + 'graph.svg', blend=prefix + 'material.blend')
        input_ = row['input']
        if input_['kind'] == 'image':
            assert sha(args.review_dir / input_['image']) == input_['sha256']
            if prior:
                public['input'] = dict(prior['input'])
                assert sha(site / prior['input']['image']) == previous['assets']['input.webp']
                assert previous['source_input_sha256'] == input_['sha256']
            else:
                export_input_webp(args.review_dir / input_['image'], folder / 'input.webp')
                (folder / 'input.png').unlink(missing_ok=True)
                public['input'] = {'kind': 'image', 'image': prefix + 'input.webp'}
        else:
            assert hashlib.sha256(input_['prompt'].encode()).hexdigest() == input_['prompt_sha256']
            public['input'] = {'kind': 'text', 'prompt': input_['prompt']}
        with Image.open(args.review_dir / row['poster']) as image:
            image.convert('RGB').resize((1024, 512), Image.Resampling.LANCZOS).save(folder / 'poster.webp', 'WEBP', quality=85, method=6)
        target = folder / 'comparison.mp4'
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-threads', '1', '-i', str(args.review_dir / row['pair']),
                        '-map', '0:v:0', '-map_metadata', '-1', '-an', '-vf', 'scale=1024:512:flags=lanczos',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '24', '-threads', '2',
                        '-pix_fmt', 'yuv420p', '-fps_mode', 'passthrough', '-movflags', '+faststart', str(target)], check=True)
        metadata = json.loads(subprocess.check_output([
            'ffprobe', '-v', 'error', '-threads', '1', '-count_frames', '-select_streams', 'v:0',
            '-show_entries', 'stream=width,height,nb_read_frames,avg_frame_rate,codec_name,pix_fmt,duration',
            '-of', 'json', str(target)]))['streams'][0]
        assert (metadata['width'], metadata['height'], metadata['nb_read_frames']) == (1024, 512, '81')
        assert Fraction(metadata['avg_frame_rate']) == 30 and abs(float(metadata['duration']) - 2.7) < .002
        assert metadata['codec_name'] == 'h264' and metadata['pix_fmt'] == 'yuv420p'
        public.update(video=prefix + 'comparison.mp4', poster=prefix + 'poster.webp')
        paths = [public[k] for k in ('poster', 'graph', 'blend')]
        if public['input']['kind'] == 'image':
            paths.append(public['input']['image'])
        receipt = {'source_id': row['id'], 'public_id': slug, 'shader_sha256': row['shader_sha256'],
                   'source_pair_sha256': row['pair_sha256'], 'source_render_sha256': row['render_sha256'],
                   'source_reference_sha256': row['reference']['sha256'], 'reused_material_assets': bool(prior),
                   'assets': {**{p: sha(site / p) for p in paths}, public['video']: sha(target)}}
        if input_['kind'] == 'image':
            receipt['source_input_sha256'] = input_['sha256']
        print('Prepared ' + row['case'], flush=True)
        return public, receipt

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(export, kept))
    receipt = {'schema': 'matduet_public_comparison_release.v1', 'source_manifest_sha256': sha(manifest_path),
               'selection_sha256': sha(args.choices), 'selection_created': choices['created'],
               'source_page': review['source_page'],
               'video_encoding': 'H.264 CRF 24, 512 square per half, 1024x512 total, 81 frames, 30 fps, faststart',
               'input_encoding': 'WebP quality 90, original 512 square, metadata omitted',
               'poster_encoding': 'WebP quality 85, 1024x512, metadata omitted',
               'items': [r[1] for r in results]}
    (site / 'comparison-gallery.json').write_text(json.dumps({'items': [r[0] for r in results]}, ensure_ascii=False, separators=(',', ':')) + '\n')
    (ROOT / 'docs/comparison-gallery-release.json').write_text(json.dumps(receipt, indent=2) + '\n')
    total = sum(p.stat().st_size for p in site.rglob('*') if p.is_file())
    assert total < 1_000_000_000, f'Published site exceeds its Pages size budget: {total}'
    print(json.dumps({'selected': len(results), 'site_bytes': total,
                      'new_media_bytes': sum(p.stat().st_size for p in output.rglob('*') if p.is_file())}), flush=True)


if __name__ == '__main__':
    main()
