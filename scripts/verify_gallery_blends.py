"""Open every anonymous download and verify its material, timeline, and portability."""
import json
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]
datasets = json.loads((ROOT / 'docs/video-gallery-release.json').read_text())['items']
skin_glass = json.loads((ROOT / 'docs/skin-glass-gallery-release.json').read_text())['items']
downloads = [(row, 'video-gallery', 30) for row in datasets] + [(row, 'skin-glass', 15) for row in skin_glass]
for row, asset_group, fps in downloads:
    path = ROOT / 'site/assets' / asset_group / row['public_id'] / 'material.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    material = bpy.data.materials['MatDuet Material']
    assert material['source_sha256'] == row['shader_sha256']
    assert material.node_tree and len(material.node_tree.nodes) > 0
    assert (bpy.context.scene.frame_start, bpy.context.scene.frame_end, bpy.context.scene.render.fps) == (1, 81, fps)
    assert bpy.context.scene.render.filepath == '//renders/frame_'
    assert not [image for image in bpy.data.images if image.source == 'FILE' and not image.packed_file]
    assert not list(bpy.data.libraries) and not list(bpy.data.texts)
print(f"Verified {len(downloads)} portable Blender downloads.")
