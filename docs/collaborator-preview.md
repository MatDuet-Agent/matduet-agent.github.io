# Unlisted collaborator preview — November 12, 2026

The author authorized publishing the revised baseline comparison page at a long,
random URL for collaborators. The public homepage and all previously deployed
site files retain their original bytes. The homepage has no link to this preview.

`collaborator-preview.json` records the URL, checksums, and source shader bindings.
The page uses a 192-bit random suffix. Its new videos, posters, data, and modified
scripts use the same random directory prefix. Existing gallery media are shared
with the original homepage. The preview requests `noindex, nofollow, noarchive`
and sends no referrer. This is an unlisted public link, not password protection;
anyone who obtains the URL can view or forward it.

The preview contains all 27 paper and supplementary comparison cases. E1 and E2
are excluded. V1–V7 use the original generated videos as leftmost references.
The author subsequently requested the same delivery settings as the existing
gallery: H.264 High / yuv420p, CRF 24, medium preset, faststart, and 30 fps. The
27 videos retain their six-panel 3128 × 672 layout and all 81 frames in order,
with a 2.7-second duration. No frames are interpolated, duplicated, or dropped.
V1–V7 now play their generated references at the original 30 fps.

Delivery videos are encoded from the checksum-bound high-quality comparison
masters. Those masters, source shaders, display gains, and all 27 posters are
preserved. Each receipt distinguishes the source video hash from the delivery
video hash and records full decoding and verification of all 81 timestamps.

To update from the author-reviewed local checkout, run:

```sh
python3 scripts/import_baseline_comparisons.py \
  --manifest /path/to/horizontal-generated-reference/manifest.json \
  --destination-checkout /path/to/local-preview-checkout \
  --ffmpeg /path/to/ffmpeg
python3 scripts/prepare_collaborator_preview.py --source-checkout /path/to/local-preview-checkout
python3 scripts/validate_collaborator_preview.py
python3 scripts/validate_video_gallery.py
python3 scripts/validate_comparison_gallery.py
python3 scripts/validate_gallery_pages.py
```

The preparation script reuses the recorded random URL on subsequent runs. It
only writes the preview page, its preview asset directory, and the private
repository receipt. Deploy only `site/` with the existing GitHub Pages workflow.
The preparation script does not commit, push, or deploy. Further publication
must follow the author's instructions; the current approval is for this preview.

Keep the URL out of public navigation, sitemap files, and `robots.txt`. To remove
the preview, delete its HTML file and matching asset directory and redeploy;
already downloaded copies cannot be revoked.

## Validation

The existing gallery validators and the preview validator pass. Browser checks
confirm all 27 baseline cases, 236 original materials, 95 original video pairs,
and seven generated VideoNeuMat references. The enlarged V1 video plays at
3128 × 672 from the random asset directory. The initial publication used 15 fps
and 5.4 seconds; the current delivery uses 30 fps and 2.7 seconds. Desktop
and 390-pixel layouts were checked, with no page overflow, JavaScript errors,
or failed asset requests. The original homepage has no baseline section or
preview link. Local reports and screenshots are in the ignored
`output/collaborator-preview/` directory.

The 30 fps delivery update fully decodes all 27 outputs and checks 2,187 frame
timestamps. Browser metadata confirms a 2.7-second duration for every video;
both a rendered-reference example and a generated-reference example play at
the default speed of 1. No JavaScript errors, failed media requests, or mobile
page overflow were observed. Video bytes decreased from 323,993,035 to
85,180,344 (73.7%); all posters and method shader/display-gain bindings match
the preceding publication. The report is
`output/collaborator-preview/30fps-local-browser-checks.json`.
