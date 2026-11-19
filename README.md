# MatDuet project website

A minimal anonymous research website for **MatDuet: Agentic Procedural Material
Extraction from Generative Video Models**.

Website URL: <https://matduet-agent.github.io/>.

## Local preview

No package installation or build step is required:

```sh
python3 -m http.server 4173 --bind 127.0.0.1 --directory site
```

Open <http://127.0.0.1:4173/>. The site is plain HTML, CSS, and JavaScript with no build dependencies. All assets
are hosted together in the same website deployment under the anonymous project origin. The initial scene preview works without JavaScript; interactive exploration and
the video gallery require JavaScript.

## Editing

- `site/index.html`: project title, interactive scene, and complete result galleries.
- `site/gallery/index.html` and `site/comparisons/index.html`: complete searchable galleries.
- `docs/homepage-highlights-20260920.json`: archived former homepage subset; not used at runtime.
- `site/gallery-dialog.js`: shared shader graph dialog on all three pages.
- `site/styles.css`: desktop and mobile layout, colors, typography.
- `site/materials.js`: eighteen material image pairs and scene hotspot coordinates.
- `site/gallery.js`: hover, touch, keyboard selection, and image loading.
- `site/video-gallery.js` and `site/video-gallery.css`: material cards, search, video playback, graph zoom, and responsive styling.
- `site/video-gallery.json`: selected public material data without review metadata.
- `site/comparison-gallery.js`, `.css`, and `.json`: selected VideoNeuMat generated-video / MatDuet comparisons at the bottom of the page, with a searchable complete page.
- `site/baseline-comparisons.js`, `.css`, and `.json`: the 27 approved paper and supplementary comparisons on the homepage.
- `site/assets/`: anonymous images, videos, shader graphs, Blender downloads, and favicon.
- `scripts/import_video_gallery.py`: import a version-matched author selection.
- `scripts/validate_video_gallery.py`: verify the public release before deployment.
- `scripts/validate_gallery_pages.py`: validate complete-gallery controls and links across all pages.
- `scripts/compact_gallery_images.py`: compact input images and posters while preserving both selections.
- `scripts/reencode_gallery_videos.py`: reencode the existing selection from its checksum-bound originals without changing any other assets.
- `docs/video-gallery-release.json`: private selection and asset checksum receipt.
- `scripts/import_comparison_gallery.py` and `scripts/validate_comparison_gallery.py`: import and validate the independently reviewed paired videos.
- `docs/comparison-gallery-release.json`: private paired-video selection and checksum receipt.
- `docs/website.md`: presentation, layout, content, and anonymity requirements.
- `.github/workflows/pages.yml`: deployment of **only** the `site/` directory.

## Deployment

Following collaborator review and the author's publication approval, the revised
homepage includes all 27 paper and supplementary baseline comparisons. The
previous unlisted review URL remains available. See `docs/collaborator-preview.md`
for the review history; `docs/baseline-comparisons-release.json` binds the public
homepage and its assets to the approved preview. The long review URL is not
password authentication.

The website repository is **private** and publishes a public website at
<https://matduet-agent.github.io/> using the organization's GitHub Team plan.
GitHub Pages uses the GitHub Actions workflow in `.github/workflows/pages.yml`.
The repository variable `PAGES_ENABLED` must be `true`. Changes to `site/` on
`main` deploy automatically; the workflow also supports manual dispatch.

Only `site/` is uploaded as the website artifact. Repository documentation and
source history remain private and are not served by the website. Keep the Pages
build source set to **GitHub Actions**, not the repository root.

## Commit identity

Use this repository-local identity for both author and committer:

```sh
git config user.name "MatDuet Agent"
git config user.email "matduet-agent@users.noreply.github.com"
```

Anonymous commit metadata does not hide the authenticated account that performs
GitHub operations. GitHub activity and deployment records have their own actors.
Strip identifying metadata from new images before committing them. The repository
history used for deployment contains sanitized assets only.

## Current scope

The presentation uses a near-white background, charcoal text, a muted slate-blue
accent, system sans-serif typography, fine rules, and small corners. The project
name is a single color; section headings read "Materials in context", "Procedural
materials", and "Video-to-material comparisons". Style updates preserve the
existing section order, widths, spacing, font sizes, responsive grids, media
geometry, and interactions. They introduce no external fonts or new assets.
The exact palette and preservation requirements are recorded in `docs/website.md`.

The website focuses on results: an anonymous title block, an interactive scene
with eighteen procedural materials, paired flat-render and shader-graph previews,
and a selected video gallery grouped by dataset, followed by synchronized
VideoNeuMat comparisons. The six dataset groups use H.264 CRF 24 and retain the original 81 frames at 30 fps.
Skin & Glass follows Real Dataset on both material galleries. Its six cards use the selected
81-frame, 15 fps Cycles clips, original image inputs, and shader graphs from the corresponding Blender scenes.
Material renders are 512 × 512; comparisons are 1024 × 512, with 512 pixels per square half. Search covers the entire
selection on both the homepage and standalone pages. The homepage shows every
approved example under dataset headings without tabs, in four-column material
and three-column comparison grids on desktop. Each section has search, with
sticky navigation between the two. Responsive layouts reduce to one column on
phones. No Show more or full-gallery click is needed. `/gallery/` and
`/comparisons/` remain valid direct links; the material page retains dataset tabs.
Video sources and posters load only when visible, and offscreen videos pause.
Each material card shows its render above an input/prompt, shader graph, and
Blender download; dataset totals are not shown. Hover, tap, or focus a scene
material to select it. There is no
method or pipeline content. Paper and Code controls are omitted until reviewed
public downloads are available. There are no author
affiliations, personal links, analytics, external fonts, or third-party scripts.

The page asks search engines not to index it during anonymous review. This is a
crawler preference, not access control. See `docs/website.md` before adding assets.
