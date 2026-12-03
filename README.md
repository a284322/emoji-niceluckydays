# 이모지 상자 — emoji.niceluckydays.com

특수이모지·특수문자를 눌러 복사하고, 조합해서 한 번에 붙여 넣고, 투명 PNG로 저장하는 무료 페이지.

- 정적 HTML/CSS/JS (GitHub Pages, `main` / 루트)
- 607가지: 이모지 376 · 카오모지·특수문자 231
- 검색(한국어/영문), 내 조합함(localStorage), 512px 투명 PNG 저장
- Google AdSense `ca-pub-7905972440351261`, `ads.txt`
- 문의: a284322@gmail.com

## 다시 만들기

```
python3 build.py      # index.html, 카테고리 페이지, emoji-data.js, sitemap.xml 생성
```

목록은 `data.py`에 있습니다. 항목은 `(문자, 이름, 검색 키워드)` 형태로 추가하면 됩니다.
