"""jekyll build 로 만든 폴더를 훑어 방문자가 바로 알아챌 만큼 깨진 곳이 있으면 실패한다.

    python3 tools/check_site.py _site

- 블로그 안의 그림과 링크가 모두 있는지
- 콜아웃 상자(<aside>) 안에 풀리지 않은 마크다운이 남지 않았는지
- 글을 읽을 때 큰 검색 데이터를 함께 받지 않는지
"""
import os
import sys
import urllib.parse
from html.parser import HTMLParser

BASE = '/articles'


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls, self.scripts, self.boxes, self.aside, self.code = [], [], [], 0, 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('img', 'script') and a.get('src'):
            self.urls.append(a['src'])
        if tag in ('a', 'link') and a.get('href'):
            self.urls.append(a['href'])
        if tag == 'script':
            self.scripts.append(a.get('src') or '')
        if tag in ('code', 'pre', 'script'):
            self.code += 1
        if tag == 'aside' and 'sidebar__right' not in (a.get('class') or ''):
            self.aside += 1
            self.boxes.append('markdown=' if 'markdown' in a else '')

    def handle_endtag(self, tag):
        if tag in ('code', 'pre', 'script'):
            self.code = max(0, self.code - 1)
        if tag == 'aside':
            self.aside = max(0, self.aside - 1)

    def handle_data(self, data):
        if self.aside and not self.code:
            self.boxes[-1] += data


def main(site):
    bad, pages, boxes = [], 0, 0
    for folder, _, files in os.walk(site):
        for name in files:
            if not name.endswith('.html'):
                continue
            path = os.path.join(folder, name)
            page = Page()
            with open(path, encoding='utf-8') as f:
                page.feed(f.read())
            pages += 1
            boxes += len(page.boxes)
            where = os.path.relpath(path, site)
            for url in page.urls:
                u = urllib.parse.urlsplit(url)
                if u.scheme or u.netloc or not u.path.startswith(BASE + '/'):
                    continue
                target = os.path.join(site, urllib.parse.unquote(u.path)[len(BASE) + 1:])
                if not (os.path.isfile(target) or os.path.isfile(os.path.join(target, 'index.html'))):
                    bad.append(f'{where}: 없는 주소 {url}')
            for text in page.boxes:
                if '**' in text or 'markdown=' in text or any(x.lstrip().startswith('- ') for x in text.split('\n')):
                    bad.append(f'{where}: 풀리지 않은 상자 {text.strip()[:80]!r}')
            if any('lunr' in s for s in page.scripts):
                bad.append(f'{where}: 검색 데이터를 미리 받는다')
    print(f'{pages}쪽, 상자 {boxes}개를 확인했다. 깨진 곳 {len(bad)}개')
    print('\n'.join(bad))
    return 1 if bad or not pages else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
