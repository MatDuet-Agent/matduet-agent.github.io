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
All 54 imported media files preserve the reviewed local version's exact bytes;
no rendering, shader changes, or reencoding are performed for this publication.

To update from the author-reviewed local checkout, run:

```sh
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
3128 × 672 with a 5.4-second duration from the random asset directory. Desktop
and 390-pixel layouts were checked, with no page overflow, JavaScript errors,
or failed asset requests. The original homepage has no baseline section or
preview link. Local reports and screenshots are in the ignored
`output/collaborator-preview/` directory.
