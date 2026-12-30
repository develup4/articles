"""original/ 과 posts/ 의 글을 Jekyll 블로그(blog/) 의 _posts 로 바꾼다.

    python3 tools/make_posts.py

- original/<분류>/<제목>.md : 2026-12-29까지 쓴 글 (고치지 않는다)
- posts/<분류>/<제목>.md    : 앞으로 쓰는 새 글
글 옆의 그림 폴더는 blog/assets/posts/<분류>/ 로 복사하고, 글 안의 상대 경로를 그 주소로 바꾼다.
만든 파일(blog/_posts, blog/assets/posts)은 커밋하지 않는다. 배포할 때마다 새로 만든다.
"""
import datetime
import os
import re
import shutil
import subprocess
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCES = ['original', 'posts']
BLOG = os.path.join(ROOT, 'blog')
OUT_POSTS = os.path.join(BLOG, '_posts')
OUT_ASSETS = os.path.join(BLOG, 'assets', 'posts')
BASEURL = '/articles'

CATEGORY_NAMES = {
    'algorithm': 'Algorithm',
    'architecture': 'Architecture',
    'backend': 'Backend',
    'cpp': 'C++',
    'frontend': 'Frontend',
    'java': 'Java',
    'javascript': 'JavaScript',
}

LINK = re.compile(r'(!?\[[^\]]*\]\()([^)\s]+)(\))')
IMG = re.compile(r'(<img[^>]*\ssrc=")([^"]+)(")', re.I)


def added_at(path):
    # original/ 의 글은 보관하기 전 경로(original/ 을 뗀 경로)의 기록에서 처음 올린 날을 찾는다
    rel = os.path.relpath(path, ROOT)
    if rel.startswith('original' + os.sep):
        rel = rel[len('original') + 1:]
    try:
        out = subprocess.run(['git', 'log', '--diff-filter=A', '--format=%aI', '--', rel],
                             cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
        if out:
            return datetime.datetime.fromisoformat(out[-1])
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        pass
    return datetime.datetime.fromtimestamp(os.path.getmtime(path)).astimezone()


def slugify(text):
    text = re.sub(r'[\s_]+', '-', text.strip())
    text = re.sub(r'[^\w\-.가-힣]', '', text)
    return text.strip('-.') or 'post'


def plain(heading):
    return re.sub(r'[*`_]+', '', heading).strip()


def yaml_str(text):
    return '"' + text.replace('\\', '\\\\').replace('"', '\\"') + '"'


def rewrite(body, category):
    def fix(url):
        if re.match(r'^([a-z]+:|#|/)', url, re.I):
            return url
        rel = urllib.parse.unquote(url)
        return f'{BASEURL}/assets/posts/{category}/' + urllib.parse.quote(rel)
    # Notion에서 내보낸 그림의 설명은 모두 'Untitled'라서 화면 읽기 프로그램이 의미 없는 말을 읽는다. 비워 둔다
    body = re.sub(r'!\[Untitled\d*\]\(', '![](', body)
    body = LINK.sub(lambda m: m.group(1) + fix(m.group(2)) + m.group(3), body)
    body = IMG.sub(lambda m: m.group(1) + fix(m.group(2)) + m.group(3), body)
    return body


def main():
    shutil.rmtree(OUT_POSTS, ignore_errors=True)
    shutil.rmtree(OUT_ASSETS, ignore_errors=True)
    os.makedirs(OUT_POSTS)
    posts = []
    for src in SOURCES:
        base = os.path.join(ROOT, src)
        if not os.path.isdir(base):
            continue
        for category in sorted(os.listdir(base)):
            cdir = os.path.join(base, category)
            if not os.path.isdir(cdir):
                continue
            for dirpath, _, files in os.walk(cdir):
                for name in sorted(files):
                    path = os.path.join(dirpath, name)
                    rel = os.path.relpath(path, cdir)
                    if name.endswith('.md') and os.path.dirname(rel) == '':
                        posts.append((category, path))
                    elif not name.endswith('.md') and name not in ('.DS_Store', 'Thumbs.db'):
                        dst = os.path.join(OUT_ASSETS, category, rel)
                        os.makedirs(os.path.dirname(dst), exist_ok=True)
                        shutil.copy2(path, dst)

    used = set()
    # 같은 날 올린 글은 분류, 제목 순서대로 보이도록 1분씩 차이를 둔다
    for i, (category, path) in enumerate(sorted(posts, key=lambda p: (p[0], os.path.basename(p[1])), reverse=True)):
        title = os.path.splitext(os.path.basename(path))[0]
        with open(path, encoding='utf-8') as f:
            body = f.read().replace('\r\n', '\n')
        heading = next((plain(m.group(1)) for m in re.finditer(r'(?m)^#\s+(.+)$', body)), '')  # 맨 위 제목(H1)이 있으면 부제목으로
        generic = {'개요', '소개', '서론', '목차', '들어가며', 'intro', 'introduction', 'overview'}
        subtitle = heading if heading and heading.lower() not in generic and heading.lower() not in title.lower() and len(heading) <= 60 else ''  # 제목에 이미 들어 있는 말은 빼고
        date = added_at(path) + datetime.timedelta(minutes=i)
        para = next((p for p in re.split(r'\n\s*\n', body) if p.strip() and not re.match(r'\s*(#|```|!\[|<|\||-{3})', p)), '')
        excerpt = re.sub(r'\s+', ' ', re.sub(r'!?\[([^\]]*)\]\([^)]*\)|[*`_#]|^\s*>\s?', r'\1', para, flags=re.M)).strip()[:160]
        slug = slugify(title)
        while (category, slug) in used:
            slug += '-1'
        used.add((category, slug))
        front = [
            '---',
            f'title: {yaml_str(title)}',
            f'subtitle: {yaml_str(subtitle)}' if subtitle else None,
            f'excerpt: {yaml_str(excerpt)}',
            f'date: {date.isoformat()}',
            f'categories: [{yaml_str(CATEGORY_NAMES.get(category, category))}]',
            f'tags: [{yaml_str(category)}]',
            f'permalink: /{category}/{slug}/',
            'toc: true',
            'toc_sticky: true',
            '---',
            '',
        ]
        text = '\n'.join(x for x in front if x is not None)
        text += '{% raw %}\n' + rewrite(body, category).replace('{% endraw %}', '') + '\n{% endraw %}\n'
        out = os.path.join(OUT_POSTS, f'{date:%Y-%m-%d}-{category}-{slug}.md')
        with open(out, 'w', encoding='utf-8') as f:
            f.write(text)
    print(f'{len(posts)} posts -> blog/_posts')


if __name__ == '__main__':
    main()
