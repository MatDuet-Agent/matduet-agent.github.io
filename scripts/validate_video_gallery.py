#!/usr/bin/env python3
"""Fail deployment if public gallery assets diverge from the approved release."""
import hashlib
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'


def main():
    manifest = json.loads((SITE / 'video-gallery.json').read_text())
    receipt = json.loads((ROOT / 'docs/video-gallery-release.json').read_text())
    assert set(manifest) == {'groups', 'items', 'collections'}
    assert manifest['groups'] == [
        {'id': 'videoneumat', 'label': 'VideoNeuMat'},
        {'id': 'matsynth-i2v', 'label': 'MatSynth I2V'},
        {'id': 'matsynth-oracle', 'label': 'MatSynth Oracle'},
        {'id': 'blender', 'label': 'Blender'},
        {'id': 'substance', 'label': 'Substance'},
        {'id': 'real', 'label': 'Real'},
    ]
    collection, = manifest['collections']
    assert collection['id'] == 'skin-glass' and collection['heading'] == collection['label'] == 'Skin & Glass'
    selected = json.loads((ROOT / 'docs/skin-glass-gallery-release.json').read_text())['items']
    assert [r['source_id'] for r in selected] == [
        'skin-glass/S01', 'skin-glass/S02', 'skin-glass/S03',
        'skin-glass/G01', 'skin-glass/G02', 'skin-glass/G04',
    ]
    for r in selected:
        assert r['round'] > 0
        identity = r['source_id'] + '@' + r['shader_sha256']
        assert r['public_id'] == hashlib.sha256(identity.encode()).hexdigest()[:16]
    assert [r['id'] for r in collection['items']] == [r['public_id'] for r in selected]
    assert all(r['group'] == collection['id'] and r['input']['kind'] == 'image' for r in collection['items'])
    assert all(r['assets']['sequence.mp4'] == r['source_video_sha256'] for r in selected)
    items = manifest['items'] + collection['items']
    bindings = receipt['items'] + selected
    rows = {row['id']: row for row in items}
    receipts = {row['public_id']: row for row in bindings}
    assert len(rows) == len(items) == len(receipts) == len(bindings)
    assert rows.keys() == receipts.keys()
    allowed = {'id', 'group', 'title', 'input', 'video', 'poster', 'graph', 'blend', 'edit'}
    group_ids = {group['id'] for group in manifest['groups']} | {collection['id']}
    expected = set()
    for identifier, row in rows.items():
        assert set(row) <= allowed and allowed - {'edit'} <= set(row)
        assert re.fullmatch('[0-9a-f]{16}', identifier) and row['group'] in group_ids
        input_ = row['input']
        assert set(input_) == ({'kind', 'image'} if input_['kind'] == 'image' else {'kind', 'prompt'})
        assert input_['kind'] in ('image', 'text')
        links = [row[key] for key in ('video', 'poster', 'graph', 'blend')]
        if input_['kind'] == 'image':
            links.append(input_['image'])
        files = receipts[identifier]['assets']
        assert {Path(link).name for link in links} == set(files)
        for link in links:
            path = SITE / link
            asset_group = 'skin-glass' if row['group'] == collection['id'] else 'video-gallery'
            assert path.parent == SITE / 'assets' / asset_group / identifier
            assert path.is_file() and not path.is_symlink()
            assert hashlib.sha256(path.read_bytes()).hexdigest() == files[path.name], link
            expected.add(path)
        svg = ET.parse(SITE / row['graph'])
        assert not any(element.tag.split('}')[-1] in ('script', 'foreignObject') for element in svg.iter())
    actual = {path for folder in ('video-gallery', 'skin-glass')
              for path in (SITE / 'assets' / folder).rglob('*') if path.is_file()}
    assert actual == expected, 'Unexpected or missing gallery assets'
    serialized = json.dumps(manifest)
    assert not re.search(r'(?i)/Users/|/home/|/mnt/|ncj|czeng|10\.108\.|review_key|shader_sha256|QA persistence', serialized)
    html = (SITE / 'index.html').read_text()
    assert 'assets/materials.jpg' not in html and not (SITE / 'assets/materials.jpg').exists()
    assert 'id="material-count"' not in html
    total = sum(path.stat().st_size for path in SITE.rglob('*') if path.is_file())
    assert total < 1_000_000_000
    print(f'Gallery release validated: {len(rows)} selected materials, {total} public bytes.')


if __name__ == '__main__':
    main()
