#!/usr/bin/env python3
"""Validate selected comparisons, shared assets, anonymity, and the Pages budget."""
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'


def main():
    public = json.loads((SITE / 'comparison-gallery.json').read_text())
    receipt = json.loads((ROOT / 'docs/comparison-gallery-release.json').read_text())
    assert set(public) == {'items'}
    rows = {r['id']: r for r in public['items']}
    receipts = {r['public_id']: r for r in receipt['items']}
    assert rows.keys() == receipts.keys()
    assert len(rows) == len(public['items']) == len(receipts) == len(receipt['items'])
    existing = json.loads((ROOT / 'docs/video-gallery-release.json').read_text())
    existing_assets = {f"assets/video-gallery/{r['public_id']}/{name}": digest
                       for r in existing['items'] for name, digest in r['assets'].items()}
    owned = set()
    for identifier, row in rows.items():
        assert re.fullmatch('[0-9a-f]{16}', identifier)
        assert set(row) == {'id', 'title', 'input', 'video', 'poster', 'graph', 'blend'}
        assert row['input']['kind'] in ('text', 'image')
        assert set(row['input']) == ({'kind', 'prompt'} if row['input']['kind'] == 'text' else {'kind', 'image'})
        paths = [row[k] for k in ('video', 'poster', 'graph', 'blend')]
        if row['input']['kind'] == 'image':
            paths.append(row['input']['image'])
        hashes = receipts[identifier]['assets']
        assert set(paths) == set(hashes)
        for relative in paths:
            if relative == row['video']:
                assert relative == f'assets/comparison-gallery/{identifier}/comparison.mp4'
            path = SITE / relative
            assert path.resolve().is_relative_to(SITE.resolve()) and not path.is_symlink()
            assert path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == hashes[relative]
            if relative in existing_assets:
                assert hashes[relative] == existing_assets[relative]
            else:
                assert path.parent == SITE / 'assets/comparison-gallery' / identifier
                owned.add(path)
        assert Path(row['video']).name == 'comparison.mp4'
        assert (SITE / row['poster']).parent == SITE / 'assets/comparison-gallery' / identifier
        assert not any(x.tag.split('}')[-1] in ('script', 'foreignObject') for x in ET.parse(SITE / row['graph']).iter())
    actual = {p for p in (SITE / 'assets/comparison-gallery').rglob('*') if p.is_file()}
    assert owned == actual, 'Unexpected or missing comparison assets'
    assert not re.search(r'(?i)/Users/|/home/|/mnt/|ncj|czeng|10\.108\.|shader_sha256|review_key|QA persistence|t2v_\d|i2v_adobestock', json.dumps(public))
    html = (SITE / 'index.html').read_text()
    assert html.index('id="video-comparisons"') > html.index('id="gallery"')
    total = sum(p.stat().st_size for p in SITE.rglob('*') if p.is_file())
    assert total < 1_000_000_000
    print(f'Validated {len(rows)} comparisons; complete site: {total} bytes.')


if __name__ == '__main__':
    main()
