# 링크 홍보관

스포츠·슬롯·카지노 테마를 소개하는 한국어 정적 전시 사이트입니다. 페이지 본문과 링크는 빌드 시 HTML에 포함됩니다.

## 로컬 실행

Python 3.8 이상에서 아래 명령을 실행한 뒤 http://localhost:8080/ 을 엽니다.

~~~powershell
python tools/build.py
python -m http.server 8080 --bind 127.0.0.1
~~~

종목별 가이드의 제목과 요약은 `content/exhibits.json`, 홍보관 안내 4개 페이지는 `content/information.json`에서 관리합니다. 본문과 레이아웃은 `templates/`, 하위 페이지 스타일은 `assets/site.css`에서 편집하고 다시 빌드합니다. 안내를 검토할 때만 `templates/home.html`과 `templates/information.html`의 검토일을 변경하고, 주요 변경을 `templates/notice.html`에 기록합니다.

홈에 새 스타일이나 Tailwind 클래스를 추가하면 저장소 루트에서 아래 명령으로 CSS를 다시 생성해 함께 커밋합니다. 일반 빌드와 배포에는 Node.js가 필요하지 않습니다.

~~~sh
npx --yes tailwindcss@3.4.17 -c tools/tailwind.config.cjs -i tools/home.css -o assets/home.css --minify
~~~

한글은 시스템 글꼴을 사용합니다. 홈의 Cinzel과 Red Hat Mono 라틴 글꼴은 Fontsource에서, 아이콘은 Lucide에서 가져왔습니다. 해당 라이선스는 `assets/*-LICENSE.txt`에 있습니다. 홈 배경을 교체할 때는 원본에서 두 크기를 만듭니다.

~~~sh
cwebp -q 78 -m 6 assets/home-hero.jpg -o assets/home-hero.webp
cwebp -resize 720 0 -q 76 -m 6 assets/home-hero.jpg -o assets/home-hero-mobile.webp
~~~

## GitHub Pages 배포와 검색 테스트

1. 저장소의 **Settings → Pages → Source**에서 **GitHub Actions**를 선택합니다.
2. 프로젝트를 `main`에 푸시하거나 Actions에서 **Publish exhibition**을 실행합니다. 워크플로가 실제 Pages 주소로 canonical, og:url, sitemap.xml과 robots.txt를 생성합니다.
3. 배포 후 홈과 가이드 3개, 홍보관 안내 4개를 열고 `배포주소/sitemap.xml`의 8개 주소가 실제 페이지와 일치하는지 확인합니다.
4. Search Console에 배포 주소를 URL 접두어 속성으로 등록하고 소유권을 확인합니다. HTML 메타 태그 인증을 사용한다면 제공된 태그를 `templates/home.html`의 head에 넣고 재배포합니다. 사이트맵 메뉴에서 sitemap.xml을 제출한 뒤 URL 검사로 색인 상태를 확인합니다.
5. 실적 보고서에서 ‘링크벳’, ‘축구 경기 기록 읽기’ 등의 검색어와 해당 상세 페이지를 필터링합니다. 노출이 쌓이면 동일 기간 단위로 노출수, 클릭수, 평균 게재순위를 비교합니다.

프로젝트 Pages의 `/저장소명/robots.txt`는 호스트 전체에 적용되지 않습니다. 루트 robots.txt를 관리할 수 있는 경우 해당 파일에 사이트맵 URL을 추가합니다. 프로젝트 하위 경로의 사이트맵은 Search Console에 직접 제출할 수 있습니다.

## 검색어 관리

핵심 검색어는 링크벳입니다. Search Console의 실적 → 검색어에서 ‘포함’에 링크벳을 입력하면 브랜드가 포함된 검색의 노출수와 클릭수를 확인할 수 있습니다. 영문명도 함께 보려면 맞춤 정규식으로 `링크벳|linkbet`을 사용합니다.

전체 관리 목록은 `content/search-terms.txt`에 한 줄에 한 단어씩 둡니다. 빌드 시 홈의 keywords 메타 태그에 반영합니다. Google은 이 태그를 순위 산정에 사용하지 않습니다.
