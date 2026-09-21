#!/usr/bin/env python3
"""Validate complete-gallery page controls, heading levels, and local links."""
from html.parser import HTMLParser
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
    pages = [Page(path) for path in ('index.html', 'gallery/index.html', 'comparisons/index.html')]
    home, gallery, comparison = pages
    assert home.by_id('video-gallery-rows')['data-heading-level'] == '3'
    assert home.by_id('comparison-rows')['data-heading-level'] == '3'
    assert all(attrs.get('id') != 'video-datasets' for _, attrs in home.elements)
    gallery.by_id('video-datasets')
    for page, root_id, search_id, script in (
        (home, 'video-gallery-rows', 'video-search', 'video-gallery.js'),
        (home, 'comparison-rows', 'comparison-search', 'comparison-gallery.js'),
        (gallery, 'video-gallery-rows', 'video-search', 'video-gallery.js'),
        (comparison, 'comparison-rows', 'comparison-search', 'comparison-gallery.js'),
    ):
        assert 'data-mode' not in page.by_id(root_id)
        page.by_id(search_id)
        assert page.has_script(script)
    navigation = [attrs for tag, attrs in home.elements
                  if tag == 'nav' and attrs.get('aria-label') == 'Browse results']
    assert len(navigation) == 1
    links = {attrs.get('href') for tag, attrs in home.elements if tag == 'a'}
    assert {'#gallery', '#video-comparisons'} <= links
    assert not {'gallery/', 'comparisons/'} & links
    assert all('vg-more' not in attrs.get('class', '').split() for _, attrs in home.elements)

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
    print('Validated complete homepage galleries, standalone pages, and local links.')


if __name__ == '__main__':
    main()
