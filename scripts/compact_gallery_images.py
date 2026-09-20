#!/usr/bin/env python3
"""Compact gallery inputs and posters while preserving the reviewed material bindings."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
from PIL import Image

from import_video_gallery import ROOT, sha, export_input_webp


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--review-dir', type=Path, required=True)
    parser.add_argument('--paired-review-dir', type=Path, required=True)
    args = parser.parse_args()
    site = ROOT / 'site'
    staging = ROOT / 'output/compact-release-images'
    staging.mkdir(parents=True, exist_ok=True)
    records = []
    for name, review_dir, review_name in [('video', args.review_dir, 'dataset-videos.json'),
                                         ('comparison', args.paired_review_dir, 'manifest.json')]:
        manifest_path = site / f'{name}-gallery.json'
        receipt_path = ROOT / f'docs/{name}-gallery-release.json'
        public, receipt = json.loads(manifest_path.read_text()), json.loads(receipt_path.read_text())
        review_path = review_dir / review_name
        review = json.loads(review_path.read_text())
        assert receipt['source_manifest_sha256'] == (review['manifest_sha256'] if name == 'video' else sha(review_path))
        sources = {r['id']: r for r in review['items']}
        receipts = {r['public_id']: r for r in receipt['items']}
        records.append((name, manifest_path, receipt_path, public, receipt, receipts, sources, review_dir))

    jobs = {}
    for name, _, _, public, _, receipts, sources, review_dir in records:
        for row in public['items']:
            entry = receipts[row['id']]
            source = sources[entry['source_id']]
            assert source['shader_sha256'] == entry['shader_sha256']
            for relative in [row['poster']] + ([row['input']['image']] if row['input']['kind'] == 'image' else []):
                key = Path(relative).name if name == 'video' else relative
                assert sha(site / relative) == entry['assets'][key]
            if row['input']['kind'] == 'image':
                original = review_dir / source['input']['image']
                assert sha(original) == source['input']['sha256']
                entry['source_input_sha256'] = source['input']['sha256']
                relative = row['input']['image']
                target = str(Path(relative).with_suffix('.webp'))
                if target in jobs:
                    assert sha(jobs[target][0]) == sha(original)
                jobs[target] = (original, 'input', relative)
            if name == 'video':
                jobs[row['poster']] = (review_dir / source['poster'], 'poster', row['poster'])

    def encode(job):
        relative, (original, kind, _) = job
        target = staging / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if kind == 'input':
            export_input_webp(original, target)
        else:
            with Image.open(original) as image:
                image.convert('RGB').resize((512, 512), Image.Resampling.LANCZOS).save(target, 'WEBP', quality=85, method=6)
        with Image.open(target) as image:
            assert image.size == (512, 512) and image.format == 'WEBP'
            assert not image.info.get('exif') and not image.info.get('xmp')
        return relative

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(encode, jobs.items()))
    before = sum((site / old).stat().st_size for _, _, old in jobs.values())
    for relative, (_, _, old) in jobs.items():
        shutil.copyfile(staging / relative, site / relative)
        if old != relative:
            (site / old).unlink()
    for name, manifest_path, receipt_path, public, receipt, receipts, _, _ in records:
        for row in public['items']:
            entry = receipts[row['id']]
            if row['input']['kind'] == 'image':
                old = row['input']['image']
                relative = str(Path(old).with_suffix('.webp'))
                entry['assets'].pop(Path(old).name if name == 'video' else old)
                entry['assets'][Path(relative).name if name == 'video' else relative] = sha(site / relative)
                row['input']['image'] = relative
            entry['assets'][Path(row['poster']).name if name == 'video' else row['poster']] = sha(site / row['poster'])
        receipt['input_encoding'] = 'WebP quality 90, original 512 square, metadata omitted'
        receipt['poster_encoding'] = 'WebP quality 85, ' + ('512 square' if name == 'video' else '1024x512') + ', metadata omitted'
        manifest_path.write_text(json.dumps(public, ensure_ascii=False, separators=(',', ':')) + '\n')
        receipt_path.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({'images': len(jobs), 'before_bytes': before,
                      'after_bytes': sum((site / p).stat().st_size for p in jobs),
                      'site_bytes': sum(p.stat().st_size for p in site.rglob('*') if p.is_file())}))


if __name__ == '__main__':
    main()
