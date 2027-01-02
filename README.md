# 공부 노트

공부한 것을 정리한 글 모음입니다.

**[▶ 블로그로 보기](https://develup4.github.io/articles/)**

| 분류 | 글 수 | 예 |
|---|---|---|
| Algorithm | 9 | BFS, 링크드리스트, 비트 연산, 슬라이딩 윈도우 |
| Architecture | 18 | Android Binder Driver, Architecture Tactics, Bitcoin, Ethereum |
| Backend | 17 | Django 설계 철학, HTTP, Spring Auto Configuration, Bean Validation |
| C++ | 10 | Lambda, Macro Expansion, Singleton, Strong Pointer |
| Frontend | 8 | HTML, CSS, React Hooks, React 공식문서 |
| Java | 14 | Collections, Effective Java, Stream, Optional |
| JavaScript | 10 | 비동기, ES6, Node.js, 객체지향 자바스크립트 |

## 폴더 구조
```
articles/
├── original/        2026-12-29까지 쓴 글 (원본 그대로 보관, 고치지 않음)
├── posts/           앞으로 쓰는 새 글 (posts/<분류>/<제목>.md)
├── blog/            블로그 디자인 (Jekyll, Minimal Mistakes 기반)
├── tools/
│   ├── make_posts.py    original/ 과 posts/ 의 글을 블로그 글로 바꾸는 스크립트
│   └── check_site.py    만든 블로그에 깨진 그림, 링크, 상자가 없는지 확인하는 스크립트
└── .github/workflows/   블로그 배포(pages.yml), 원본 보호(protect-original.yml)
```

블로그 디자인은 예전에 Bear 앱 글을 올리던 블로그([bear_to_github_blog_template](https://github.com/develup4/bear_to_github_blog_template))를 그대로 가져왔습니다. 제목 아래 부제목이 붙는 Minimal Mistakes 테마이고, 분류와 태그 페이지, 글 검색, 목차를 지원합니다. 글 파일에는 날짜나 머리말이 없어서, 블로그로 만들 때 파일 이름을 제목, 폴더를 분류로 쓰고 날짜는 git에 처음 올린 날을 씁니다. 글 안에 `# 제목`(H1)이 있으면 부제목으로 보여줍니다.

Notion에서 내보낸 `<aside>` 상자, 그림, 코드 예시는 `make_posts.py`가 블로그에서 제대로 보이도록 바꿉니다. 원본 글은 바뀌지 않습니다. 검색 데이터는 돋보기를 누를 때만 받습니다.

## 내 컴퓨터에서 보기
Ruby 3.x와 Python 3가 필요합니다.

```bash
python3 tools/make_posts.py
cd blog
bundle install
bundle exec jekyll serve
```

바꾸는 규칙의 테스트는 `python3 -m unittest discover -s tools`로 돌립니다. 배포할 때와 PR을 올릴 때도 자동으로 돕니다.

http://localhost:4000/articles/ 에서 볼 수 있습니다.

## 배포
`main`에 push하면 GitHub Actions가 블로그를 만들어 GitHub Pages에 올립니다. 처음 한 번은 저장소 **Settings > Pages > Build and deployment > Source**를 **GitHub Actions**로 바꿔야 합니다.

## 원본 보관
[`original/`](original)은 2026년 12월 29일까지 쓴 글을 한 글자도 바꾸지 않고 보관한 곳입니다 (원본의 마지막 커밋 `477b23b`). 이 폴더가 조금이라도 바뀌면 `Protect original` 검사가 실패하고, `CODEOWNERS`로 저장소 주인의 리뷰가 필요하게 해 두었습니다. 새 글은 `posts/`에 쓰세요.
