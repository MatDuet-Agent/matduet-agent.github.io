"""Reopen comparison downloads and check the approved shaders and portability."""
import json
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]
rows = {r['id']: r for r in json.loads((ROOT / 'site/comparison-gallery.json').read_text())['items']}
receipt = json.loads((ROOT / 'docs/comparison-gallery-release.json').read_text())
for entry in receipt['items']:
    path = ROOT / 'site' / rows[entry['public_id']]['blend']
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    material = bpy.data.materials['MatDuet Material']
    assert material['source_sha256'] == entry['shader_sha256']
    assert material.node_tree and material.node_tree.nodes
    assert (bpy.context.scene.frame_start, bpy.context.scene.frame_end, bpy.context.scene.render.fps) == (1, 81, 30)
    assert bpy.context.scene.render.filepath == '//renders/frame_'
    assert not [i for i in bpy.data.images if i.source == 'FILE' and not i.packed_file]
    assert not list(bpy.data.libraries) and not list(bpy.data.texts)
print(f'Verified {len(receipt["items"])} comparison Blender downloads.')
