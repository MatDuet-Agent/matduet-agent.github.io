# Website contract

## Purpose and content

An English-language **results showcase** for MatDuet at ICLR 2027. Do not add a
method section, architecture, pipeline diagrams, optimization explanations, or
benchmark claims to the public page. Follow the camera-ready paper for the
title, author order and affiliations. Link each name to the author's homepage.
Below the affiliations, link to the arXiv abstract and OpenReview forum. Link Code to the
MatDuet repository, and diff-bpy to its own GitHub repository.

## Visual presentation

Use a restrained research-catalogue style across the homepage and both standalone
galleries. The palette is near-white (`#fcfcfb`), charcoal text (`#24272b`), muted
text (`#656b73`), and fine neutral rules (`#e0e2e5`). A single muted slate-blue
accent (`#3d5f82`) identifies links, active controls, and keyboard focus. Material
cards stay white; comparison cards use a pale neutral surface.

Use the local system sans-serif stack throughout, including headings, prompts,
and controls. The project name is solid charcoal at weight 600; section headings
use weight 500. Eyebrows use sentence case with restrained letter spacing.
Rectangular panels and controls have small 2–3-pixel corners; circular scene
markers retain their shape. Do not introduce external fonts, decorative imagery,
gradients, or prominent shadows.

This presentation update preserves the existing layout: container widths,
section order, font sizes, spacing, grid columns and breakpoints, card padding,
media aspect ratios, scene coordinates, and preview dimensions remain unchanged.
The section headings are "Materials in context", "Procedural materials", and
"Video-to-material comparisons" without moving their sections or changing anchor
IDs. Retain the complete approved collections and all scene selection, search,
dataset filtering, playback, graph inspection, and download behavior. Keep the
official paper title, author credits, and privacy requirements unchanged.

## Interactive scene

The clean 2000 x 900 scene image is extracted directly from the supplied
`nordic-material-teaser-v26.pptx` media, without its paper annotations. Eighteen
procedural material regions connect the scene to a flat render and shader graph.

The v26 update replaces the scene image and trims the terrazzo hotspot at the
revised left edge of the table. Scene dimensions and slide placement match v24,
and all eight embedded material preview images are byte-identical. The scene and
material data URLs include version queries so returning visitors fetch the update.
The unchanged material previews retain their v24 asset versions.

- `site/materials.js` is the scene data: stable ID, display name, local image
  paths, marker anchor, polygon regions, and stacking layer.
- Coordinates are expressed in the original 2000 x 900 scene coordinate system.
  SVG scaling and percentage-based markers keep hotspots aligned on resize.
- Larger background surfaces use lower layers; foreground objects override them.
- Hovering a region or material label selects it on a mouse or pen device.
- Tapping a region or label selects it on a touch device.
- Native label buttons provide keyboard access; focus selects the material.
- A selected material persists when the pointer leaves the scene, allowing its
  previews to be inspected. Links open full-resolution images in a new tab.
- Preview pairs load together. A selection counter prevents delayed image loads
  from overwriting a newer selection. Image failure leaves the prior pair visible
  and identifies the unavailable selection in the scene caption.
- Without JavaScript, the initial Ivy leaves pair remains visible.

The regions are manually traced approximations, not a pixel-level segmentation.
Unassigned secondary surfaces (plain wall, chair frame, lamp shade, fire, fittings)
do not receive invented material results.

## Asset provenance

The four annotated PPT materials (Ivy leaves, Wool knit, Terrazzo, Metal chainmail)
use their original embedded flat renders and node graph images. The remaining
fourteen use planar previews from the existing teaser material library and SVG
node graphs exported from those exact shader programs with the repository's
`tools/export_shader_graph.py` and `tools/arrange_nodes.py` under Blender 5.2.1.
No graph content is synthesized or approximated from the appearance image.

`docs/material-sources.json` records material IDs and program paths relative to
the original kit library. It contains no absolute paths. Additional scene
assignments are based on visual correspondence to the supplied scene; an exact
assembled scene source was not available. In particular, black tufted leather
(#09) matches the ottoman, rosette ceramic (#18) matches the cabinet inset, and
green glazed ornament (#06) matches the lamp base. Black marble (#16) on the dark
fruit tray is the least certain visual match and should be confirmed if the
original scene source becomes available. Do not fall back to the old concept
kit's unmodified scene list, which differs from the final PPT scene.

## Selected video gallery

The video gallery directly follows the interactive scene and replaces the old
Fig. 4 composite. Do not restore `assets/materials.jpg` or the static figure section.
It inherits the site's near-white background, slate-blue controls, system
sans-serif typography, and fine neutral borders.

- Publish only **Keep** entries from the author's exported review decisions. Both
  Exclude and Undecided entries are omitted. The selected shader hash must match
  the review manifest; never substitute a newer best trial during publication.
- `docs/video-gallery-release.json` is the private release receipt. It binds the
  source manifest, selection file, shader hashes, source videos, and all public
  asset checksums. Review notes, case IDs, decisions, source paths, and provenance
  are excluded from the public manifest.
- Dataset controls are All datasets, VideoNeuMat, MatSynth I2V, MatSynth Oracle,
  Blender, Substance, Real, and Skin & Glass. Do not display example totals, dataset sizes,
  numbered suffixes on dataset labels, or remaining-result counts. The scene's
  numeric selection counter is also omitted.
- Dataset section headings on the homepage and standalone gallery append
  "Dataset" to each display name: VideoNeuMat Dataset, MatSynth I2V Dataset,
  MatSynth Oracle Dataset, Blender Dataset, Substance Dataset, and Real Dataset.
  The curated Skin & Glass category follows Real Dataset under its own heading.
  Its three skin cards precede its three glass cards, in two rows when the viewport fits
  three columns. The direct link is `#dataset-skin-glass`.
  The six source rounds, original image and video hashes, and exported assets are recorded
  in `docs/skin-glass-gallery-release.json`. Their videos and animated Blender scenes run at
  the selected 15 fps. Filter controls retain the shorter names listed above.
- The homepage mounts every approved material and comparison immediately, without
  pagination, Show more, or a link required to reveal the remainder. Materials
  appear under the six dataset headings and the additional category without dataset tabs. Each section has
  its own search field, covering its complete selected titles and prompts.
- Desktop materials use four cards per row. Each card places the square render
  first, followed by the title and compact input/prompt and shader graph panels.
  Graphs remain visible and downloadable animated `.blend` scenes stay available.
  Editing examples retain their edit descriptions. Long titles are visually
  limited to three lines with the full title in a tooltip and accessible name;
  complete prompts remain in keyboard-scrollable panels.
- Desktop comparisons use three cards per row, with the synchronized wide video
  above the title and input/prompt. A pale neutral card background and a fine
  section divider distinguish comparisons from white material cards.
- At viewport widths up to 1100 pixels, material cards use three columns and
  comparisons use two. Materials drop to two columns at 850 pixels. Both use a
  single column at 560 pixels and below. Videos retain their square/2:1 aspect
  ratios; input images receive no added vertical padding.
- A sticky results navigation links the two sections. Anchor navigation jumps
  immediately rather than smoothly traversing the long page, so skipped videos
  do not enter the viewport and start unnecessary downloads.
- `/gallery/` and `/comparisons/` remain usable direct links with the same card
  layouts and full collections. The material page includes all eight filter
  controls and defaults to All datasets. Both retain search and project links.
  Nested pages use a site-root base URL; fragment links name their own page.
- The former homepage subset is archived privately in
  `docs/homepage-highlights-20260920.json`; runtime pages use only the complete
  approved manifests. All selections and shader/version bindings remain unchanged.
- Images remain lazy-loaded. Video sources and posters are assigned only when
  the video enters the viewport, so mounting all rows does not download all media.
  Visible videos automatically play inline, muted, and looping, without native
  controls, progress bars, or separate Play/Pause buttons. Multiple visible rows
  may play together. Assign video sources only as they enter the viewport; pause
  offscreen videos, replaced rows, hidden tabs, and videos behind a graph dialog.
  Resume visible videos when returning to the tab or closing the dialog. Clicking
  a video or pressing Space/Enter toggles playback without adding visible controls;
  an intentional pause persists while that row remains mounted. A browser-blocked
  autoplay leaves the poster visible and can be retried by tapping the video.
- Shader graphs open in an accessible native dialog with a zoom slider, an original
  SVG link, a Close button, and Escape support. Downloads and graphs share the
  selected video's shader version.
- Public pages contain no reviewer controls, localStorage choices, import/export
  buttons, review notes, internal source badges, or graph/node counts.

### Importing a reviewed selection

The website itself requires no build. Refresh its checked-in assets with Python,
Pillow, FFmpeg/FFprobe, and Zstandard installed:

```sh
python3 scripts/import_video_gallery.py --review-dir /path/to/review/gallery \
  --choices /path/to/matduet-video-gallery-decisions.json
python3 scripts/validate_video_gallery.py
```

The importer requires a complete, unique-ID decision export with the exact manifest
and shader hashes. It copies only selected assets, checks original hashes, encodes 512-square WebP
inputs at quality 90 and 512-square WebP posters at quality 85 without metadata, and produces
H.264 CRF 24 videos at 512 × 512, retaining the original 81 frames and
30 fps. Lanczos scaling changes only delivery resolution. Faststart, deferred video sources, and `preload="none"` support viewport-triggered
autoplay. This delivery
encoding does not rerender or modify shaders, lighting, or motion.

To compact an existing release without reimporting other assets, run
`python3 scripts/reencode_gallery_videos.py --review-dir /path/to/review/gallery`.
It verifies the existing receipt and every original source video, encodes to a
staging directory, checks all output frames, and updates only the videos and
their delivery hashes once the entire batch passes. The approved selection,
shader bindings, input images, posters, graphs, and Blender files are preserved.
Video links include a delivery-version query so returning visitors fetch the
compact files rather than a cached earlier encode.

Blender downloads retain the executable graph and animated scene. The importer
clears saved local file-browser directory strings in place, preserving binary
field lengths, and recompresses the file. The original exports have no external
image dependencies. Validate sanitized downloads in Blender before release:

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 \
  --python scripts/verify_gallery_blends.py
```

Keep the deployed `site/` below a conservative 1,000,000,000-byte budget, within
[GitHub Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits). The
release validator checks exact asset membership and checksums, public manifest
fields, anonymous dataset names, missing files, and this size budget before Pages
uploads. The favicon remains a website-specific paired-circle SVG.

## Selected VideoNeuMat comparisons

A second gallery sits at the bottom of the main page, after the dataset gallery
and before the footer, at `#video-comparisons`. A navigation link jumps directly
to it. Only Keep items from the author's complete paired-video selection are
published. Both the homepage and `/comparisons/` mount the complete selected
set immediately and search all selected titles and full prompts, without
pagination or Show more. No dataset totals, selection controls, notes, or source case IDs are
displayed. Image-only cases with internal placeholder titles receive descriptive
names based on their actual input photographs.

Each card presents the input image or prompt and one synchronized, two-column
video: generated VideoNeuMat footage on the left and the approved MatDuet render
on the right. The comparison toolbar contains only the search field, without a
separate source-attribution line or external gallery link.
The author requested 512 by 512 pixels per half and H.264 CRF 24. Deliver 1024 by
512 videos with all 81 frames at 30 fps, without temporal shifts or frame
selection. Lanczos scaling is applied to the already synchronized reviewed pair;
no material rendering, exposure adjustment, or shader replacement occurs.
Posters are 1024 by 512 WebP images at quality 85. The full-resolution local review
remains unchanged.

The new videos use the same visible-only, muted, inline, looping autoplay policy
and hidden controls as the material gallery. Clicking or using Space/Enter
toggles playback; Enlarge opens full screen. The input panel has an expandable
shader graph and `.blend` download. Graph inspection reuses the existing zoom
dialog in `site/gallery-dialog.js` and pauses both galleries while open. The
shared dialog works on either standalone page without requiring the other gallery.
Closing it resumes eligible videos.

`docs/comparison-gallery-release.json` binds the selection, reviewed source
manifest, shader and source-video hashes, and every delivered asset. The public
manifest `site/comparison-gallery.json` contains only display data and relative
asset links. Materials already present with identical shader, graph, and Blender
hashes share their existing sanitized graph/download/input assets. Original input
checksums are recorded before WebP conversion and must match when reusing an
input; a delivery encode never changes which reference image is selected. The resized
posters and remaining material assets live under
`site/assets/comparison-gallery/`. This avoids duplicate downloads while keeping
both independently selected galleries intact.

```sh
python3 scripts/import_comparison_gallery.py --review-dir /path/to/paired/review \
  --choices /path/to/matduet-videoneumat-pair-decisions.json
python3 scripts/validate_video_gallery.py
python3 scripts/validate_comparison_gallery.py
blender --background --factory-startup --disable-autoexec --python-exit-code 1 \
  --python scripts/verify_comparison_blends.py
```

The importer validates complete decision membership and all shader/reference/
render/pair bindings before preparing selected assets. Every delivered video is
fully decoded and checked for resolution, frame count, rate, and duration. Both
release validators and `scripts/validate_gallery_pages.py` run in Pages CI. All videos and other public assets are served
from this repository's single `site/` deployment. Comparison videos live alongside
their posters under `site/assets/comparison-gallery/`; no separate media host or
remote inventory is required. Validators verify every delivered file directly
and enforce the one-billion-byte budget across the complete site.

## Privacy and deployment

The November 12, 2026 homepage release promotes the collaborator-approved baseline
section to `#baseline-comparisons`, after the existing galleries. It contains
27 paper and supplementary cases (E1 and E2 excluded), with six panels per row
and the original generated video as the leftmost reference for V1–V7. The
3128 × 672 delivery videos retain all 81 frames at 30 fps, H.264 High / yuv420p,
CRF 24, medium preset, and faststart. Publication copies the approved videos and
posters without re-encoding or changing source shaders, displacement, or display
gains. `docs/baseline-comparisons-release.json` binds the public files to the
approved preview; `validate_collaborator_preview.py` checks both releases.
The previous unlisted preview remains valid. Only the homepage and its gallery
scripts change; existing material and paired-video assets remain bound to their
original receipts. Versioned script URLs refresh the shared dialog pause behavior.

- Keep the website repository private under the organization's GitHub Team plan.
  The GitHub Pages website itself is publicly accessible.
- Use `MatDuet Agent <matduet-agent@users.noreply.github.com>` as the repository-local
  Git author and committer. Do not import the research repository's Git history.
  GitHub operation actors are independent of Git commit metadata.
- Deploy only `site/`. Documentation, research code, PPT source, and local
  validation artifacts are not part of the public website.
- Use GitHub Actions as the Pages build source and enable deployment with the
  repository variable `PAGES_ENABLED=true`. Do not publish the repository root.
- The deployment job needs `contents: read` to check out this private repository,
  in addition to `pages: write` and `id-token: write` for Pages deployment.
- No analytics, third-party fonts or remote scripts.
- Inspect visible text and metadata in new assets for identifying information.
  Remaining PNG assets have text, EXIF, and timestamp chunks removed without
  changing compressed pixel data; gallery WebP inputs and posters omit metadata.
  Keep original embedded metadata out of history.
- The project and both gallery pages allow indexing. Keep the archived
  collaborator preview anonymous and marked `noindex, nofollow`.

## Verification

For presentation changes, compare desktop and narrow screenshots with the prior
layout. Check title wrapping, material-selector row count, small-text contrast,
visible focus and selected states, unchanged media geometry, and matching
typography across the homepage and standalone galleries.

Check every material's asset paths, pointer selection, keyboard access, mobile
selection, narrow layouts, and rapid selection changes. Inspect desktop and mobile
screenshots, including the video gallery after it has lazy-loaded. Exercise dataset filters,
search, full-gallery navigation, video playback, graph zoom, and Blender downloads.
Verify complete selected membership on the homepage and standalone pages, six
homepage dataset headings without tabs, and four/three desktop card columns.
Check responsive column changes, search, immediate section jumps, and that
unvisited videos/posters have no source URL. No page should require Show more. Confirm the
published artifact excludes all files outside `site/`.


### Release verification — 2026-09-20

The author selection is bound by the manifest and export hashes in the private
release receipt. Exact Keep membership and all shader versions were independently
checked against that export. Every material-gallery video decodes to 81 frames at
512 × 512 and 30 fps; all sanitized Blender files reopen with matching source
hashes, intact timelines, and no external dependencies or embedded scripts.

Browser checks cover the default desktop viewport and a narrow mobile viewport,
with no horizontal overflow and aligned square input/render panels. Dataset
filters, prompt search, Show more, native video playback, graph zoom/close, and an
actual `.blend` download were exercised. Public controls omit counts and review
metadata. The old Fig. 4 image is absent from both the DOM and deployed files.


### Compact videos and paired comparison release — 2026-09-20

All 236 existing videos were reencoded directly from the source videos bound by
the original release receipt, with 512 × 512 delivery and H.264 CRF 24. The
source-selection receipt, shader versions, original source hashes, and every
non-video asset were independently compared with the preceding release and are
unchanged. All outputs decode to 81 frames at 30 fps and 2.7 seconds. Video bytes
fell from 723,494,066 to 130,312,952.

The paired selection includes exactly the author's 95 Keep decisions; Exclude
and Undecided entries are omitted. All shader, reference, render, and pair hashes
match the exported choices. The 1024 × 512, CRF 24 videos total 125,057,516 bytes;
the complete single-site deployment is approximately 455 MB. All 95 comparison
Blender downloads reopened with the bound shader hashes and portable timelines.

Comparison browser verification covers six initial rows, Show more appending six,
searching for an initially unmounted example, no-match and cleared searches,
inline autoplay/looping without controls, keyboard pause/resume, full screen,
and graph dialog pause/resume. Desktop and 390-pixel mobile layouts were inspected
without horizontal overflow. Direct comparison anchors wait for both galleries
to mount so the page lands at the requested section. Original-video delivery URLs
are versioned to avoid reusing the former larger encode from a browser cache.


### Compact input images and posters

Input images are delivered as 512 × 512 WebP at quality 90 instead of PNG. The
160 unique public input files shrink from 66,458,767 to 11,620,512 bytes. Original
reference checksums remain in both private receipts. The 236 material-gallery
posters use 512 × 512 WebP at quality 85, matching video resolution, reducing
47,480,784 bytes to 10,630,538 bytes. The complete site is approximately 364 MB. Comparison
posters already use 1024 × 512 WebP at quality 85 and are retained. Posters show
while a deferred video loads or autoplay is unavailable; they are not extra
animation frames. Manifest and poster URLs are versioned to refresh old caches.

Run `scripts/compact_gallery_images.py --review-dir /path/to/review/gallery
--paired-review-dir /path/to/paired/review` to update only these image assets from
the bound originals. The script stages encodes, checks dimensions and metadata,
then updates both manifests and their shared-asset receipts. Videos, shader
versions, graphs, and Blender files are preserved. SVG graphs remain lossless
vectors for zooming and inspection; the deployed server provides gzip transfer
encoding, so their transfer size is substantially lower than raw repository size.

Six input-image samples spanning all dataset groups had SSIM values from 0.9819
to 0.9956 after WebP conversion; browser inspection confirmed loading and layout.
The full-resolution reference files remain in the local review directories.


### Curated homepage and complete gallery pages — 2026-09-20

The homepage directly displays ten existing material results under six dataset
headings, without dataset tabs, and five existing paired comparisons. Selection emphasizes varied surface
structure and appearance among author-kept results. The former public
`gallery-highlights.json` (now archived privately as
`docs/homepage-highlights-20260920.json`) contains only stable public IDs; all original selections and asset hashes remain
unchanged. The full material page opens with every selected material available
and retains dataset filtering and search. The full comparison page likewise shows
all selected pairs. Neither full page requires repeated load-more clicks.

Browser verification checks homepage grouping and preview membership, both full-page links, complete
row membership, dataset filtering, search including later results, empty and
cleared searches, independent graph dialogs, pause/resume, and narrow layouts.
Video/poster sources remain deferred even when all rows are mounted. The page
validator also checks all three documents for duplicate IDs, local asset and
navigation links, fragment targets, and required standalone controls/scripts.


### Complete homepage grids — 2026-09-21

The homepage now includes all 236 approved materials and all 95 approved pairs.
Desktop layouts use four material cards and three comparison cards per row,
with responsive reductions to one column on narrow phones. Both homepage
sections have independent search and share a sticky section navigation. Legacy
standalone pages remain available with the same grids. All assets and selection
receipts are unchanged; the old homepage subset is archived outside `site/`.

Visible-only video/poster loading and offscreen pause remain in effect. Immediate
section jumps prevent a long smooth scroll from loading skipped videos. The page
validator checks required search fields, heading levels, links, and removal of
featured-only modes. Release validators continue verifying exact selected assets.

Browser verification confirms complete 236/95 homepage membership, four/three
columns at the desktop viewport, three/two at 900 pixels, two/two at 800 pixels,
and one/one at 390 pixels without horizontal overflow. Search finds later-dataset
materials and comparison pairs. Both graph dialogs pause playback and preserve
the selected download links. Standalone material tabs and comparison membership
remain intact. A fresh comparison page loads only its first three visible videos;
section jumps no longer load the materials skipped along the way. No browser
console errors were reported.
