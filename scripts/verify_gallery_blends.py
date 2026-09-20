"""Open every anonymous download and verify its material, timeline, and portability."""
import json
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]
receipt = json.loads((ROOT / 'docs/video-gallery-release.json').read_text())
for row in receipt['items']:
    path = ROOT / 'site/assets/video-gallery' / row['public_id'] / 'material.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    material = bpy.data.materials['MatDuet Material']
    assert material['source_sha256'] == row['shader_sha256']
    assert material.node_tree and len(material.node_tree.nodes) > 0
    assert (bpy.context.scene.frame_start, bpy.context.scene.frame_end, bpy.context.scene.render.fps) == (1, 81, 30)
    assert bpy.context.scene.render.filepath == '//renders/frame_'
    assert not [image for image in bpy.data.images if image.source == 'FILE' and not image.packed_file]
    assert not list(bpy.data.libraries) and not list(bpy.data.texts)
print(f"Verified {len(receipt['items'])} portable Blender downloads.")
