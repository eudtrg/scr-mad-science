# 기괴한 연구소 · Mad Science Facility

StarCraft: Remastered (`1.23.10.13515`) 유즈맵 기법 아카이브입니다.<br>
A bilingual archive of StarCraft: Remastered (`1.23.10.13515`) custom map techniques.

[갤러리 열기 · Open the gallery](https://eudtrg.github.io/mad-science-facility/)

- **377편의 기법** (한국어 · English) — 큰 분류 10개와 작은 분류 48개, 전편 60fps 시연 영상·빌드 맵·원본 맵·epScript 소스 첨부<br>
  **377 techniques** in Korean and English across 10 topics and 48 subtopics. Each includes a 60 fps demo, the built and original maps, and epScript source.
- **한·영 통합 검색** — 제목, 요약, 분류 이름, 키워드, 유닛 별칭을 두 언어로 동시에 검색합니다.<br>
  **Bilingual search** checks titles, summaries, topic names, keywords, and unit aliases in both languages at once.
- **18종의 공통 개념 카드** — 검색창 옆 ‘개념 카드’에서 모두 읽거나, 글을 읽으며 본문에 연결된 카드를 열 수 있습니다.<br>
  **18 concept cards** explain ideas shared across techniques. Select **Concept cards** beside the search box or open a linked card as you read.
- **인라인 사전 보기 & 소스 뷰어** — [SCR UMS Reference](https://eudtrg.github.io/scr-ums-reference) 다운로드 자료와 `tech.eps`·`main.eps`·`stage.eps`·`build.eds` 전문을 페이지 안에서 바로 열람·복사<br>
  **Reference and source viewer** — Look up SCR UMS Reference entries and read or copy `tech.eps`, `main.eps`, `stage.eps`, and `build.eds` without leaving the article.
- **브라우저 ZIP 다운로드** — 별도 서버 없이 브라우저에서 각 기법의 `README.md`, 관련 개념 카드, `reference.md`, 맵(`.scx`), 소스 코드를 묶어 내려받기<br>
  **ZIP downloads** are assembled in your browser. Each archive includes the article (`README.md`), related concept cards, `reference.md`, maps (`.scx`), and source files.

## 로컬에서 열기 · Run Locally

```bash
python -X utf8 tools/build.py
python -X utf8 tools/serve.py
```

`DecompressionStream`을 지원하는 최신 브라우저에서 `http://127.0.0.1:8765/`를 엽니다. `serve.py`는 영상 구간 요청과 텍스트 압축을 지원합니다. 간단히 확인할 때는 `python -m http.server 8765 --directory dist`로도 열 수 있습니다. 글과 사전, 소스, ZIP 다운로드는 HTTP로 열어야 동작합니다.

Open `http://127.0.0.1:8765/` in a browser that supports `DecompressionStream`. The preview server supports video range requests and text compression. For a quick preview, `python -m http.server 8765 --directory dist` also works. Articles, reference entries, source files, and ZIP downloads require HTTP.

저장소에 포함된 미리보기 이미지(`thumb.webp`)는 그대로 재사용합니다. 영상을 추가하거나 바꾼 뒤에는 `ffmpeg`를 사용할 수 있는 환경에서 빌드해 이미지를 갱신합니다. 배포할 때는 `dist/` 전체를 함께 올립니다.

The build reuses the included thumbnails (`thumb.webp`). After adding or replacing a video, rebuild with `ffmpeg` available to refresh its thumbnail. Deploy the entire `dist/` directory.

## 주소로 바로 열기 · Direct Links

URL 해시로 특정 항목이나 오른쪽 창을 바로 열 수 있습니다.<br>
Append a hash to the gallery URL to open an article or its side panel.

| URL 해시 · Hash | 열리는 내용 | Opens |
|---|---|---|
| `#airborne-command-bastion-morph-tree` | 기법 해설 | Article |
| `#airborne-command-bastion-morph-tree/ref:eud-6644f8` | 사전 항목 | Reference entry |
| `#airborne-command-bastion-morph-tree/concept:button-set` | 개념 카드 | Concept card |
| `#airborne-command-bastion-morph-tree/src:tech.eps` | 소스 파일 | Source file |

언어 전환은 상단 `KOR | ENG` 단추 또는 `?lang=en` / `?lang=ko` 쿼리로 바꿀 수 있습니다.<br>
Switch languages with the `KOR | ENG` buttons or use `?lang=en` for English and `?lang=ko` for Korean.

첫 화면에서 전체 377편을 작은 분류별로 볼 수 있습니다. `?hall=looks`는 ‘겉모습과 연출’, `?shelf=colors`는 ‘색과 팀색’을 엽니다. 검색어는 `?q=carrier`처럼 주소에 남고, 분류를 선택하면 해당 범위에서 검색합니다.<br>
The gallery groups all 377 techniques by subtopic. Use `?hall=looks` for **Looks & Spectacle** or `?shelf=colors` for **Colors & Team Colors**. The URL keeps your search term, such as `?q=carrier`. Selecting a topic narrows the search to that topic.

`?sort=new`는 최근에 추가한 기법부터, `?sort=old`는 먼저 추가한 기법부터 보여 줍니다. 선택한 정렬 단추를 다시 누르면 작은 분류별 보기로 돌아갑니다.<br>
Use `?sort=new` for newest additions first or `?sort=old` for oldest first. Click the active sort button again to restore grouping by subtopic.

## 폴더 구조 · Repository Layout

| 경로 · Path | 설명 | Description |
|---|---|---|
| `site.json` | 사이트 제목, 기존 분류, 항목 목록 | Site title, legacy categories, and item list |
| `taxonomy.json` | 분류와 읽는 순서, 검색어, 관련 기법, 한·영 화면 문구의 원본 | Topics, reading order, search terms, related techniques, and bilingual UI text |
| `content/ideas/<slug>.md` · `.en.md` | 기법 해설 글 (한글 · 영문) | Technique articles in Korean and English |
| `content/concepts/<name>.md` · `.en.md` | 공통 개념 카드 18종 (한글 · 영문) | 18 concept cards in Korean and English |
| `items/<slug>/` | 각 기법의 공개 자산 (`src/`, `map/`, `video.mp4`, `thumb.webp`) | Source files, maps, demo video, and thumbnail for each technique |
| `ref-data/` | SCR UMS Reference 배포 자료 (`eud.json`, `dat.json` 등, 영문판 `en/`) | SCR UMS Reference data, including `eud.json` and `dat.json`, with English data in `en/` |
| `tools/` | 정적 사이트 빌드 도구 (`build.py`, `template.html`, `serve.py`, `sync_site_json.py`, `test_zip.mjs`) | Site builder, HTML template, preview server, catalog sync, and ZIP tests |
| `dist/` | `build.py`가 생성하는 배포 결과물 (`index.html`, `data/`, `files/`, `README.md`, `.nojekyll`) | Generated site, including the gallery, data, downloads, and deployment README |
