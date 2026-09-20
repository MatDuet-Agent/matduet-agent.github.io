#!/usr/bin/env python3
"""Validate homepage curation and links across the standalone gallery pages."""
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse

SITE = Path(__file__).resolve().parents[1] / 'site'


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.url = 'https://matduet-agent.github.io/' + path
        self.base = self.url
        self.elements = []
        self.feed((SITE / path).read_text())

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'base':
            self.base = urljoin(self.url, attrs['href'])
        self.elements.append((tag, attrs))

    def by_id(self, identifier):
        return next(attrs for _, attrs in self.elements if attrs.get('id') == identifier)

    def has_script(self, name):
        return any(tag == 'script' and attrs.get('src', '').split('?')[0] == name
                   for tag, attrs in self.elements)


def main():
    materials = json.loads((SITE / 'video-gallery.json').read_text())
    comparisons = json.loads((SITE / 'comparison-gallery.json').read_text())
    highlights = json.loads((SITE / 'gallery-highlights.json').read_text())
    assert set(highlights) == {'materials', 'comparisons'}
    assert set(highlights['materials']) == {group['id'] for group in materials['groups']}
    rows = {row['id']: row for row in materials['items']}
    for group, identifiers in highlights['materials'].items():
        assert len(identifiers) == len(set(identifiers)) and 1 <= len(identifiers) <= 2
        assert all(identifier in rows and rows[identifier]['group'] == group for identifier in identifiers)
    assert sum(len(ids) for ids in highlights['materials'].values()) == 10
    assert len(highlights['comparisons']) == len(set(highlights['comparisons'])) == 5
    assert set(highlights['comparisons']) <= {row['id'] for row in comparisons['items']}

    pages = [Page(path) for path in ('index.html', 'gallery/index.html', 'comparisons/index.html')]
    home, gallery, comparison = pages
    assert home.by_id('video-gallery-rows')['data-mode'] == 'featured'
    assert home.by_id('comparison-rows')['data-mode'] == 'featured'
    assert 'data-mode' not in gallery.by_id('video-gallery-rows')
    assert 'data-mode' not in comparison.by_id('comparison-rows')
    assert all(attrs.get('id') != 'video-datasets' for _, attrs in home.elements)
    gallery.by_id('video-datasets')
    gallery.by_id('video-search')
    comparison.by_id('comparison-search')
    assert gallery.has_script('video-gallery.js')
    assert comparison.has_script('comparison-gallery.js')
    links = {attrs.get('href') for tag, attrs in home.elements if tag == 'a'}
    assert {'gallery/', 'comparisons/'} <= links

    for page in pages:
        assert page.has_script('gallery-dialog.js')
        page.by_id('video-graph-dialog')
        identifiers = [attrs['id'] for _, attrs in page.elements if 'id' in attrs]
        assert len(identifiers) == len(set(identifiers)), page.url
        for _, attrs in page.elements:
            for key in ('href', 'src'):
                if not attrs.get(key):
                    continue
                url = urlparse(urljoin(page.base, attrs[key]))
                if url.netloc != 'matduet-agent.github.io':
                    continue
                path = SITE / unquote(url.path).lstrip('/')
                if path.is_dir():
                    path /= 'index.html'
                assert path.is_file(), (page.url, attrs[key])
                if url.fragment and path.suffix == '.html':
                    target = Page(str(path.relative_to(SITE)))
                    target.by_id(url.fragment)
    print('Validated homepage highlights, standalone gallery pages, and local links.')


if __name__ == '__main__':
    main()
