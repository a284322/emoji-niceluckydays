# -*- coding: utf-8 -*-
"""이모지 상자 (emoji.niceluckydays.com) 정적 페이지 생성기.

python3 build.py  ->  index.html, 하위 카테고리 페이지, emoji-data.js, sitemap.xml 생성
"""
import json
import os
import html

from data import GROUPS, CAT_BASE_KW, POPULAR

SITE = "이모지 상자"
HOST = "https://emoji.niceluckydays.com"
PUB = "ca-pub-7905972440351261"
GA_ID = os.environ.get("GA_ID", "")
BUILD_DATE = "2026-12-04"
CSS_VER = "2026-12-07a"
OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 데이터 합치기
items = []
by_char = {}
for cat, lst in GROUPS:
    for ch, name, kw in lst:
        if ch in by_char:
            it = by_char[ch]
            if cat not in it["cats"]:
                it["cats"].append(cat)
            for w in kw.split():
                if w not in it["kw"]:
                    it["kw"].append(w)
            continue
        it = {
            "c": ch,
            "n": name,
            "kw": [w for w in kw.split()] + CAT_BASE_KW[cat].split() + ["특수이모지", "특수문자", "이모지"],
            "cats": [cat],
            "g": cat,
        }
        by_char[ch] = it
        items.append(it)

for i, it in enumerate(items, start=1):
    it["i"] = i
    colorful = any(ch == "\ufe0f" or ord(ch) >= 0x1F000 for ch in it["c"])
    it["t"] = "emoji" if colorful else ("text" if (it["g"] in ("kao", "deco") or all(0x3130 <= ord(c) <= 0x318F for c in it["c"])) else "emoji")
    it["k"] = " ".join(dict.fromkeys(it["kw"]))

# 인기
pop_items = [by_char[c] for c in POPULAR if c in by_char]

# 카테고리별 항목
cat_items = {}
for cat, _ in GROUPS:
    cat_items[cat] = [it for it in items if cat in it["cats"]]


def esc(s):
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- 카드
def card(it, extra_class=""):
    cls = "ec" + (" is-text" if it["t"] == "text" else "") + ((" " + extra_class) if extra_class else "")
    label = esc(it["c"]) + " 복사"
    return (
        '<button type="button" class="%s" data-id="%d" aria-label="%s">'
        '<span class="ec-g" aria-hidden="true">%s</span>'
        '<span class="ec-n">%s</span></button>'
        % (cls, it["i"], label, esc(it["c"]), esc(it["n"]))
    )


def grid(lst, kind="emoji"):
    if kind == "mixed":
        emo = [c for c in lst if c["t"] == "emoji"]
        txt = [c for c in lst if c["t"] == "text"]
        out = ""
        if emo:
            out += '<div class="grid-emoji">%s</div>' % "".join(card(x) for x in emo)
        if txt:
            out += '<div class="grid-text">%s</div>' % "".join(card(x) for x in txt)
        return out
    cls = "grid-text" if kind == "text" else "grid-emoji"
    return '<div class="%s">%s</div>' % (cls, "".join(card(x) for x in lst))


# ---------------------------------------------------------------- 페이지 정의
NAV = [
    ("index.html", "전체", "all"),
    ("heart.html", "하트", "heart"),
    ("face.html", "표정", "face"),
    ("star.html", "별·꽃", "star"),
    ("winter.html", "겨울", "winter"),
    ("sns.html", "인스타", "sns"),
    ("kaomoji.html", "카오모지", "kao"),
    ("deco.html", "구분선", "deco"),
    ("png.html", "PNG", "png"),
]

CHIPS = [
    ("index.html", "인기", "all"),
    ("heart.html", "하트·사랑", "heart"),
    ("face.html", "표정·눈물", "face"),
    ("star.html", "별·꽃·반짝", "star"),
    ("winter.html", "겨울·크리스마스", "winter"),
    ("sns.html", "인스타·카톡", "sns"),
    ("kaomoji.html", "일본 카오모지", "kao"),
    ("deco.html", "구분선·꾸미기", "deco"),
    ("png.html", "PNG 저장", "png"),
]


def chips_html(active):
    out = []
    for href, label, key in CHIPS:
        cls = "chip is-active" if key == active else "chip"
        out.append('<a class="%s" href="%s">%s</a>' % (cls, href, label))
    return '<nav class="chips" aria-label="이모지 분류">%s</nav>' % "".join(out)


def head(title, desc, keywords, path, og_desc, extra_head="", og_image=True, og_type="website"):
    ga = ""
    if GA_ID:
        ga = (
            '<!-- Google tag (gtag.js) -->\n'
            '<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>\n'
            "<script>\n  window.dataLayer = window.dataLayer || [];\n"
            "  function gtag(){dataLayer.push(arguments);}\n"
            "  gtag('js', new Date());\n  gtag('config', '%s');\n</script>\n" % (GA_ID, GA_ID)
        )
    img = (
        '\n<meta property="og:image" content="%s/assets/og-cover.png">'
        '\n<meta property="og:image:width" content="1200">'
        '\n<meta property="og:image:height" content="630">'
        '\n<meta name="twitter:image" content="%s/assets/og-cover.png">' % (HOST, HOST)
    ) if og_image else ""
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
{ga}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="keywords" content="{esc(keywords)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="author" content="{SITE}">
<meta name="theme-color" content="#fbf5ec">
<link rel="canonical" href="{HOST}/{path}">

<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{SITE}">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(og_desc)}">
<meta property="og:url" content="{HOST}/{path}">{img}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(og_desc)}">

<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%23a44e63'/%3E%3Ctext x='32' y='45' font-size='32' text-anchor='middle'%3E%E2%9C%A8%3C/text%3E%3C/svg%3E">
<link rel="stylesheet" href="styles.css?v={CSS_VER}">
<link rel="stylesheet" href="emoji.css?v={CSS_VER}">

<!-- Google AdSense -->
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={PUB}" crossorigin="anonymous"></script>
{extra_head}
</head>"""


FAMILY_BAR = """<nav class="family-bar" aria-label="같은 곳에서 만든 무료 사이트">
  <div class="container family-bar-inner">
    <a href="https://tools.niceluckydays.com/"><span class="fb-ico" aria-hidden="true">🧮</span>계산기</a>
    <a href="https://fortune.niceluckydays.com/"><span class="fb-ico" aria-hidden="true">🔮</span>운세</a>
    <a href="https://game.niceluckydays.com/"><span class="fb-ico" aria-hidden="true">🧠</span>게임</a>
    <a href="https://emoji.niceluckydays.com/" class="is-current" aria-current="page"><span class="fb-ico" aria-hidden="true">✨</span>이모지</a>
    <a href="https://text.niceluckydays.com/"><span class="fb-ico" aria-hidden="true">✍️</span>글자수</a>
    <a href="https://test.niceluckydays.com/"><span class="fb-ico" aria-hidden="true">🧪</span>테스트</a>
  </div>
</nav>"""


def header(active):
    nav = []
    for href, label, key in NAV:
        cls = ' class="is-active" aria-current="page"' if key == active else ""
        nav.append(f'<a href="{href}"{cls}>{label}</a>')
    return f"""<a class="skip-link" href="#main">본문으로 바로가기</a>

<!-- 패밀리 사이트 이동 바 -->
{FAMILY_BAR}

<header class="site-header">
  <div class="container header-inner">
    <a class="brand" href="index.html" aria-label="{SITE} 홈">
      <span class="brand-mark" aria-hidden="true">✨</span>
      <span>{SITE}</span>
    </a>
    <nav class="site-nav" aria-label="이모지 메뉴">
      {''.join(nav)}
    </nav>
    <a class="header-jump" href="https://tools.niceluckydays.com/" aria-label="생활 계산기 사이트로 이동">계산기 <span aria-hidden="true">→</span></a>
  </div>
</header>"""


def ad_slot(slot="6595337008", label="광고"):
    return f"""<div class="container">
    <div class="ad-slot" aria-label="{label}">
      <ins class="adsbygoogle"
           style="display:block"
           data-ad-client="{PUB}"
           data-ad-slot="{slot}"
           data-ad-format="auto"
           data-full-width-responsive="true"></ins>
      <script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script>
    </div>
  </div>"""


def faq_block(faqs):
    rows = []
    for q, a in faqs:
        rows.append(
            '<details class="faq-item"><summary>%s</summary><div class="faq-a">%s</div></details>'
            % (esc(q), a)
        )
    return (
        '<section class="section container" aria-labelledby="faqTitle">'
        '<div class="section-head"><h2 id="faqTitle">자주 묻는 질문</h2></div>'
        '<div class="faq-list">%s</div></section>' % "".join(rows)
    )


def faq_ld(faqs):
    data = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a.replace("<strong>", "").replace("</strong>", "")}}
            for q, a in faqs
        ],
    }
    return '<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False)


def breadcrumb_ld(name, path):
    data = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "홈", "item": HOST + "/"},
            {"@type": "ListItem", "position": 2, "name": name, "item": HOST + "/" + path},
        ],
    }
    return '<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False)


def tray():
    return """<div class="toast" id="toast" role="status" aria-live="polite"></div>

<div class="tray" id="tray" aria-label="내 조합함">
  <div class="container tray-inner">
    <div class="tray-top">
      <p class="tray-title"><strong>내 조합함</strong> <span id="trayCount">0개</span></p>
      <div class="tray-actions">
        <button type="button" class="btn btn-primary btn-sm" id="trayCopy">이어 붙여 복사</button>
        <button type="button" class="btn btn-outline btn-sm" id="trayPng">PNG 저장</button>
        <button type="button" class="tray-clear" id="trayClear">비우기</button>
      </div>
    </div>
    <div class="tray-chips" id="trayChips"></div>
  </div>
</div>"""


FAMILY = [
    ("https://tools.niceluckydays.com/", "생활·세금 계산기 8종"),
    ("https://tools.niceluckydays.com/car-tax.html", "자동차세 연납"),
    ("https://fortune.niceluckydays.com/", "2027 신년운세·토정비결"),
    ("https://game.niceluckydays.com/", "두뇌 건강 게임 5종"),
    ("https://money.niceluckydays.com/", "머니가이드랩"),
    ("https://issue.niceluckydays.com/", "이슈 브리핑"),
]


def footer():
    fam = "".join('<a href="%s">%s</a>' % (u, esc(t)) for u, t in FAMILY)
    pages = "".join(
        '<a href="%s">%s</a>' % (h, esc(t))
        for h, t in [("index.html", "전체 이모지"), ("heart.html", "하트"), ("face.html", "표정·눈물"),
                     ("star.html", "별·꽃"), ("winter.html", "겨울·크리스마스"), ("sns.html", "인스타·카톡"),
                     ("kaomoji.html", "카오모지"), ("deco.html", "구분선"), ("png.html", "PNG 저장")]
    )
    return f"""<section class="cross-promo" aria-label="함께 쓰는 사이트">
  <div class="container cross-promo-inner">
    <div>
      <p class="cross-promo-title">이모지 붙이고, 남는 건 계산과 머리 식히기</p>
      <p class="cross-promo-desc">연말정산·자동차세·실업급여 계산기, 2027 신년운세, 설치 없이 하는 두뇌 게임까지 — 같은 방식으로 무료입니다.</p>
    </div>
    <a class="cross-promo-btn" href="https://tools.niceluckydays.com/">계산기 사이트 →</a>
  </div>
</section>

<footer class="site-footer">
  <div class="container">
    <div class="footer-top">
      <div>
        <p class="footer-title">{SITE}</p>
        <p class="footer-desc">복사해서 바로 쓰는 특수이모지·특수문자 모음</p>
      </div>
      <a class="footer-tools" href="https://tools.niceluckydays.com/">생활 계산기 보기 →</a>
    </div>
    <nav class="footer-nav" aria-label="이모지 페이지">
      {pages}
      <a href="about.html">사이트 소개</a>
      <a href="privacy.html">개인정보처리방침</a>
    </nav>
    <nav class="footer-nav footer-nav--family" aria-label="함께 쓰는 사이트">
      {fam}
    </nav>
    <p class="copyright">© 2026 {SITE} · 문의 <a href="mailto:a284322@gmail.com">a284322@gmail.com</a></p>
  </div>
</footer>"""


deco_sample = '''  <section class="section container prose" aria-labelledby="sample-deco-title">
    <h2 id="sample-deco-title">소개글과 게시물에 구분선 넣기</h2>
    <p>필요한 예시를 줄바꿈까지 선택해 복사하세요. 휴대폰에서는 문장을 길게 눌러 선택 범위를 조절할 수 있습니다.</p>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:1rem">
      <div class="prose-block" style="margin:0">
        <h3>프로필 · 소개와 연락처 나누기</h3>
        <p style="padding:1em;background:var(--paper);border-radius:var(--radius-sm);user-select:text">주말마다 빵을 굽는 수아<br>── ♡ ──<br>수업 문의는 메시지로 주세요</p>
        <p>한 줄 소개 아래에 짧은 선을 넣어 연락 방법이 바로 보이게 했습니다.</p>
      </div>
      <div class="prose-block" style="margin:0">
        <h3>게시물 · 모임 안내와 준비물 나누기</h3>
        <p style="padding:1em;background:var(--paper);border-radius:var(--radius-sm);user-select:text">토요일 오전 10시 산책 모임<br>도서관 정문에서 만나요<br>─────<br>① 편한 신발<br>② 마실 물</p>
        <p>시간과 장소 다음에 선을 긋고, 챙길 물건은 하나씩 번호를 붙였습니다.</p>
      </div>
    </div>
  </section>

'''

def shell(title, desc, keywords, path, og_desc, body, active, faqs=None, ld_extra="", extra_head=""):
    return (
        head(title, desc, keywords, path, og_desc, extra_head=extra_head, og_type="article" if path in ("about.html", "privacy.html") else "website")
        + "\n<body>\n"
        + header(active)
        + '\n<main id="main">\n'
        + body
        + "\n</main>\n"
        + footer()
        + "\n"
        + tray()
        + "\n<script src=\"nav.js\"></script>\n<script src=\"emoji-data.js?v=20261229a\"></script>\n<script src=\"app.js\"></script>\n"
        + (ld_extra or "")
        + "\n</body>\n</html>\n"
    )


# ---------------------------------------------------------------- 홈
home_faq = [
    ("카톡 프로필에 넣었는데 이모지가 네모로 보여요.",
     "<p>휴대폰이나 PC에 그 글자를 그려 줄 폰트가 없을 때 생깁니다. 최신 iOS·안드로이드에서는 대부분 제대로 보이지만, 윈도우 구버전이나 일부 안드로이드 기본 폰트에서는 새로 나온 이모지가 빈 네모(□)로 나옵니다. 운영체제와 카톡을 최신 버전으로 올려 보세요. 그래도 안 되면 <strong>★ ♡ → ♬</strong> 같은 기호를 붙여 넣어 어떤 문자가 잘 보이는지 확인해 보세요.</p>"),
    ("복사가 안 될 때는 어떻게 하나요.",
     "<p>아이폰 사파리에서는 카드가 눌리지 않을 때 화면을 길게 눌러 '복사'를 고르는 편이 확실합니다. 컴퓨터에서는 카드를 누른 뒤 Ctrl+V(맥은 Cmd+V)로 붙여넣으세요. 브라우저가 클립보드 권한을 막았다면 주소창 옆 자물쇠 아이콘에서 허용해 주면 됩니다.</p>"),
    ("여러 개를 한 번에 복사할 수 있나요.",
     "<p>카드를 누를 때마다 화면 아래 '내 조합함'에 쌓입니다. <strong>이어 붙여 복사</strong>를 누르면 담긴 순서대로 붙여서 복사되니, 카톡 상태메시지나 인스타 바이오처럼 한 줄로 이어 쓰는 곳에 쓰기 좋습니다.</p>"),
    ("PNG로 저장한 그림은 어디에 쓰나요.",
     "<p>유튜브 썸네일, PPT, 블로그에 그림으로 넣을 수 있습니다. <a href=\"png.html\">이모지 투명 PNG 저장</a>에서 128·256·512px 중 원하는 크기를 선택하세요.</p>"),
    ("이모지를 상업적으로 써도 되나요.",
     "<p>PNG는 사용 중인 기기의 글꼴로 그린 그림입니다. 상업적으로 활용하려면 해당 글꼴 제공처의 이용 조건을 먼저 확인하세요.</p>"),
    ("이모지와 특수문자는 어떻게 다른가요.",
     "<p>이모지(❤️ ⭐ 🌸)는 색이 있는 그림 글자이고, 특수문자(♥ ★ ♡ →)는 폰트가 그려 주는 기호입니다. 특수문자는 기기와 상관없이 모양이 거의 같고, 이모지는 기기마다 조금씩 다르게 보입니다. 카톡 이름이나 아이디처럼 글자 수 제한이 빡빡한 곳에는 짧은 특수문자가 낫습니다.</p>"),
]

cat_cards = [
    ("heart.html", "❤️", "하트 이모지 복사", "빨강·분홍·검정 하트와 깨진 하트, ♥ ♡ ღ 문자까지 40가지", "c-heart"),
    ("face.html", "😭", "표정·우는 이모지", "웃음, 눈물, 우는 얼굴, 화난 표정을 한자리에", "c-face"),
    ("star.html", "✨", "별·꽃·반짝", "★ ☆ ✦ ✧ 문자 별과 벚꽃·장미, 반짝이는 장식", "c-star"),
    ("winter.html", "🎄", "겨울·크리스마스", "❄️ 눈송이, 트리, 산타, 선물, 썰매까지", "c-winter"),
    ("sns.html", "📸", "인스타·카톡·디스코드", "프로필과 닉네임에 쓰는 이모지, ㅋㅋㅋ·ㅠㅠ까지", "c-sns"),
    ("kaomoji.html", "(｡♥‿♥｡)", "일본 카오모지", "(｡♥‿♥｡) (≧▽≦) 같은 텍스트 이모티콘 98가지", "c-kao"),
    ("deco.html", "────", "구분선·텍스트 꾸미기", "소개글 나눔선, 화살표, 괄호, 동그라미 숫자", "c-deco"),
    ("png.html", "⬇️", "이모지 PNG 저장", "고른 이모지를 투명 배경 512px PNG로 저장", "c-png"),
]

home_body = f"""
  <section class="hero container">
    <div class="hero-inner">
      <h1>특수이모지·특수문자 모음</h1>
      <p>카드를 누르면 문자가 복사되고 아래 조합함에 담깁니다. 여러 개를 한 줄로 쓸 때는 ‘이어 붙여 복사’를, 마지막으로 담은 한 개를 그림으로 받을 때는 ‘PNG 저장’을 누르세요.</p>
      <div class="hero-tags">
        <span>회원가입 없음</span>
        <span>설치 없음</span>
        <span>모두 무료</span>
        <span>PNG 저장</span>
      </div>
    </div>
  </section>

  <section class="tool container" aria-label="이모지 검색">
    <div class="search-row">
      <label class="sr-only" for="q">이모지 검색</label>
      <input id="q" type="search" class="search-input" placeholder="하트, 눈물, 크리스마스, kaomoji…" autocomplete="off" enterkeyhint="search">
      <button type="button" class="search-clear" id="qClear" aria-label="검색어 지우기" hidden>✕</button>
    </div>
    {chips_html("all")}
  </section>

  <section class="section container" aria-labelledby="popTitle">
    <div class="section-head">
      <h2 id="popTitle">바로 복사할 수 있는 이모지와 특수문자</h2>
      <p>하트, 눈물, 별처럼 자주 쓰는 문자를 골랐습니다. 목록에 없으면 위 검색창에서 이름이나 기호를 입력하세요.</p>
    </div>
    {grid(pop_items, "mixed")}
    <p class="grid-foot">전체 <strong>{len(items)}</strong>가지 · 분류는 아래에서 고를 수 있습니다</p>
  </section>

  {ad_slot()}

  <section class="section container" aria-labelledby="catTitle">
    <div class="section-head">
      <h2 id="catTitle">분류로 찾기</h2>
      <p>필요한 자리가 정해져 있다면 분류 페이지가 빠릅니다. 각 페이지 아래에 쓰는 법과 주의할 점도 적어 두었습니다.</p>
    </div>
    <div class="cat-grid">
      {''.join(f'<a class="cat-card {cls}" href="{href}"><span class="cat-icon" aria-hidden="true">{icon}</span><h3>{esc(title)}</h3><p>{esc(desc)}</p></a>' for href, icon, title, desc, cls in cat_cards)}
    </div>
  </section>

  <section class="section container" aria-labelledby="howTitle">
    <div class="section-head">
      <h2 id="howTitle">찾고, 누르고, 붙여넣기</h2>
    </div>
    <ol class="step-list">
      <li><strong>찾기.</strong> 검색창에 '하트', '눈물', '크리스마스'처럼 치면 바로 걸러집니다. heart, cry처럼 영어로 쳐도 됩니다.</li>
      <li><strong>누르기.</strong> 카드를 누르면 클립보드에 복사되고, 화면 아래 조합함에 담깁니다. 잘못 담았으면 조합함에서 ✕를 누르세요.</li>
      <li><strong>붙여넣기.</strong> 카톡·인스타·디스코드 입력창을 길게 눌러 붙여넣습니다. 조합함의 '이어 붙여 복사'를 쓰면 여러 개가 한 번에 들어갑니다.</li>
    </ol>
    <p class="note">조합함은 이 브라우저에만 저장됩니다. 창을 닫아도 남아 있고, '비우기'를 누르면 지워집니다.</p>
  </section>

  <section class="section container prose" aria-labelledby="guideTitle">
    <h2 id="guideTitle">이모지를 고르기 전에 알아 두면 좋은 것</h2>
    <p>하트를 고를 때 <strong>❤️</strong>와 <strong>♥</strong>를 각각 붙여 넣어 색과 크기를 비교해 보세요. 이모지는 아이폰·안드로이드·윈도우에서 모양이 조금씩 다르고, 새로 나온 이모지는 오래된 기기에서 빈 네모로 보일 수 있습니다. ♥ ★ ♡ → 같은 기호도 글꼴에 따라 선의 굵기와 폭이 달라집니다.</p>
    <p>이름이나 소개글을 꾸밀 때는 이름을 먼저 쓰고 기호를 한 개씩 붙여 보세요. <a href="sns.html">닉네임과 소개글 꾸미기 예시</a>에서 짧은 이름과 두 줄 소개에 어울리는 조합을 비교할 수 있습니다.</p>
    <p><strong>❤️✨</strong>를 순서대로 담았다면 ‘이어 붙여 복사’는 두 문자를 함께 복사합니다. 조합함의 ‘PNG 저장’은 마지막 <strong>✨</strong>만 512×512px로 저장합니다. 크기를 바꾸려면 <a href="png.html#pngStudio">투명 PNG 저장 화면</a>에서 이모지를 다시 고르세요.</p>
  </section>

  {ad_slot("2808135239")}

  {faq_block(home_faq)}
"""

home_ld = faq_ld(home_faq) + (
    '<script type="application/ld+json">%s</script>'
    % json.dumps({
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": SITE,
        "url": HOST + "/",
        "applicationCategory": "UtilitiesApplication",
        "operatingSystem": "Web",
        "inLanguage": "ko-KR",
        "description": "특수이모지·특수문자를 눌러 복사하고 조합하며 투명 PNG로 저장하는 무료 웹 도구",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"},
    }, ensure_ascii=False)
)

index_html = shell(
    f"이모지·특수문자 {len(items)}종 복사와 조합 | 이모지 상자",
    f"하트·별·표정 이모지와 카오모지, 구분선 등 {len(items)}종을 검색하고 복사하세요. 여러 문자를 이어 붙여 복사하거나 마지막에 담은 한 개를 투명 PNG로 저장할 수 있습니다.",
    "특수이모지, 특수문자이모지, 특수이모지사이트, 귀여운이모지특수문자, 특수이모지하트, 특수이모지표정, 우는이모지특수문자, 무료이모지, 카오모지, PNG무료이모지, 인스타 이모지, 카톡 특수문자",
    "",
    f"하트·별·표정 이모지와 카오모지, 구분선 등 {len(items)}종을 검색하고 복사하세요. 여러 문자를 이어 붙여 복사하거나 마지막에 담은 한 개를 투명 PNG로 저장할 수 있습니다.",
    home_body,
    "all",
    ld_extra="\n" + home_ld,
)

# ---------------------------------------------------------------- 카테고리 페이지
CAT_PAGES = [
    {
        "path": "heart.html",
        "key": "heart",
        "title": "하트 이모지 복사 40종 · 빨간 하트부터 ♥ ♡까지 | 이모지 상자",
        "h1": "하트 이모지와 특수문자 복사",
        "desc": "빨간 하트 ❤️, 분홍 하트 🩷, 빈 하트 ♡와 검은 하트 ♥를 한곳에서 골라 복사하세요. 하트 여러 개를 이어 붙이는 방법과 프로필에 쓴 예시도 볼 수 있습니다.",
        "keywords": "특수이모지하트, 하트 특수문자, 하트 이모지, 빨간 하트, 분홍 하트, 깨진 하트, 하트 복사, 사랑 이모지, ♥ ♡",
        "lead": "한 개만 필요하면 원하는 하트를 눌러 바로 붙여 넣으세요. ❤️와 🩷를 차례로 누르고 조합함에서 ‘이어 붙여 복사’를 선택하면 ❤️🩷가 한 번에 복사됩니다.",
        "sections": [("heart", "하트 이모지 전체", "같은 하트라도 색과 모양이 다 다릅니다. 누르면 복사되고 조합함에 쌓입니다.")],
        "prose": [
            ("색을 고르는 기준", "<p>빨간 하트(<strong>❤️</strong>)는 가장 무난하고, 분홍(<strong>🩷</strong>)은 부드러운 느낌, 검정(<strong>🖤</strong>)은 차분하거나 시크한 분위기에 씁니다. 파랑·초록·보라 하트는 응원이나 특정 팀·브랜드 색을 맞출 때 자주 보입니다.</p><p>깨진 하트(<strong>💔</strong>)는 이별 이야기나 시무룩한 상태메시지에, 불타는 하트(<strong>❤️‍🔥</strong>)는 강한 애정이나 열정을 강조할 때 씁니다.</p>"),
            ("하트 이모지와 하트 문자", "<p><strong>♥ ♡ ❥ ღ</strong>는 이모지가 아니라 글자입니다. 글꼴이나 앱에 따라 크기와 색이 달라질 수 있습니다. 아이디나 닉네임처럼 이모지 입력이 막히는 칸에는 이 문자들이 안전합니다.</p>"),
            ("카톡·인스타에서 쓰는 법", "<p>카톡 프로필 이름은 짧게 보이기 때문에 하트를 앞이나 뒤에 하나만 붙이는 편이 깔끔합니다. 인스타 바이오는 줄을 나눠 쓸 수 있으니 이름 줄 끝에 하트를 두고, 소개 문장은 다음 줄에 두면 읽기 좋습니다.</p>"),
        ],
        "faq": [
            ("하트가 깨진 네모로 보여요.", "<p>그 하트가 들어간 기기의 폰트에 없을 때 생깁니다. 특히 <strong>🩷 🩵 🩶</strong>처럼 최근에 추가된 하트는 구형 안드로이드에서 빈 네모로 보이기 쉽습니다. <strong>❤️ 💙 💜</strong>처럼 오래된 하트로 바꾸면 대부분 해결됩니다.</p>"),
            ("하트를 여러 개 이어서 넣고 싶어요.", "<p>같은 카드를 여러 번 누르면 조합함에 그만큼 쌓입니다. '이어 붙여 복사'를 누르면 <strong>❤️❤️❤️</strong>처럼 붙어서 복사됩니다.</p>"),
            ("하트에 다른 이모지를 섞어도 되나요.", "<p>됩니다. 조합함에 하트와 반짝이를 함께 담아 복사하면 <strong>❤️✨</strong>처럼 한 번에 들어갑니다. 프로필 상태메시지에 두세 개 정도가 보기 좋습니다.</p>"),
        ],
        "related": [("face.html", "표정·우는 이모지"), ("star.html", "별·꽃·반짝"), ("sns.html", "인스타·카톡 꾸미기")],
    },
    {
        "path": "face.html",
        "key": "face",
        "title": "웃는 얼굴과 우는 표정 이모지 복사 148종 | 이모지 상자",
        "h1": "웃는 얼굴과 우는 표정 이모지 복사",
        "desc": "미소 😊, 웃음 😂, 눈물 😢 등 표정 이모지 148종을 골라 복사하세요. 비슷한 얼굴 사이에서 망설여질 때 쓸 수 있는 짧은 예문도 담았습니다.",
        "keywords": "특수이모지표정, 우는이모지특수문자, 우는 이모지, 웃는 이모지, 눈물 이모지, 표정 특수문자, 얼굴 이모지, 감정 이모지",
        "lead": "“알겠어 🙂”와 “알겠어 😅”를 비교해 보세요. 같은 대답도 뒤에 붙이는 얼굴에 따라 편안한 말투나 조금 난처한 말투로 읽힐 수 있어요.",
        "sections": [("face", "표정 이모지 전체", "누르면 복사되고 조합함에 담깁니다. 이름으로 뜻을 확인할 수 있습니다.")],
        "prose": [
            ("우는 이모지 세 가지 차이", "<p><strong>😢</strong>는 눈물 한 줄, <strong>😭</strong>는 엉엉 우는 얼굴, <strong>🥺</strong>는 눈물이 맺힌 채 애처롭게 보는 얼굴입니다. 상태메시지에서는 😭이 가장 셉니다. 반대로 <strong>🥲</strong>는 웃으면서 눈물이 맺힌 얼굴이라, 힘들지만 괜찮다는 뉘앙스로 쓰입니다.</p>"),
            ("웃음 이모지 고르기", "<p>가볍게 웃을 때는 <strong>🙂 😊</strong>, 크게 웃을 때는 <strong>😄 😆</strong>, 과장해서 웃길 때는 <strong>🤣 😂</strong>가 어울립니다. <strong>😅</strong>는 웃지만 민망한 상황에 쓰고, <strong>😏</strong>은 씨익 웃는 느낌이라 장난칠 때 씁니다.</p>"),
            ("상태메시지에 쓰는 법", "<p>카톡 상태메시지는 한 줄이라 표정 하나에 짧은 말을 붙이는 게 보기 좋습니다. 예를 들어 <strong>😴 오늘은 쉼</strong>, <strong>😤 집중 중</strong>처럼요. 같은 표정이라도 앞뒤 말에 따라 뜻이 확 달라집니다.</p>"),
        ],
        "faq": [
            ("이모지가 글자처럼 보이고 색이 없어요.", "<p>PC 브라우저에서 이모지 폰트가 빠졌거나, 문서 프로그램이 흑백 글꼴로 바꿔 표시한 경우입니다. 브라우저에서는 대개 색으로 보이고, 한글·워드에 붙여 넣으면 검게 보일 수 있습니다.</p>"),
            ("카톡 이모티콘과는 무엇이 다른가요.", "<p>여기 있는 것은 유니코드 이모지라 어디에나 붙여 넣을 수 있고, 카톡 이모티콘은 카톡 안에서만 쓰는 그림입니다. 이모지는 상대방 기기에 따라 모양이 달라지고, 이모티콘은 보낸 그림 그대로 보입니다.</p>"),
            ("같은 표정이 여러 개인 이유가 있나요.", "<p>만든 곳이 다르기 때문입니다. 유니코드에 새 표정이 추가될 때마다 애플·구글·삼성·마이크로소프트가 각자 그려서, 이름은 같아도 얼굴 생김새가 조금씩 다릅니다.</p>"),
        ],
        "related": [("heart.html", "하트 특수이모지"), ("kaomoji.html", "일본 카오모지"), ("sns.html", "인스타·카톡 꾸미기")],
    },
    {
        "path": "star.html",
        "key": "star",
        "title": "별·꽃 특수문자와 반짝이 이모지 복사 – ★ ☆ ✨ | 이모지 상자",
        "h1": "별·꽃·반짝 특수이모지",
        "desc": "별(★☆✦✧), 꽃(🌸🌷✿), 반짝이는 장식(✨⋆) 70종을 닉네임이나 소개글에 복사하세요. 문자 별과 이모지 별을 구분하고, 어울리는 기호를 조합해 한 줄로 붙여 넣을 수 있습니다.",
        "keywords": "별 특수문자, 꽃 특수문자, 반짝이는 이모지, ★ ☆ ✦ ✧, 별 이모지, 꽃 이모지, 귀여운이모지특수문자, 바이오 꾸미기",
        "lead": "닉네임 앞뒤에 붙일 별과 꽃을 고르세요. ★와 ⭐를 번갈아 붙여 보고 글자와 어울리는 쪽을 선택할 수 있습니다.",
        "sections": [("star", "별·꽃·반짝 전체", "이모지와 문자 기호가 섞여 있습니다. 카드 이름으로 구분할 수 있습니다.")],
        "prose": [
            ("★와 ⭐는 무엇이 다른가요", "<p><strong>⭐ 하늘</strong>처럼 색이 있는 별을 앞에 두면 이름이 눈에 띕니다. <strong>★ 하늘 ☆</strong>처럼 문자 기호를 양쪽에 쓰면 글자 색과 맞추기 쉽습니다. 별의 굵기와 폭은 글꼴에 따라 달라질 수 있습니다.</p>"),
            ("반짝이는 장식을 붙이는 요령", "<p>바이오 맨 앞에 <strong>✨⋆｡°✩</strong> 같은 장식을 두면 눈에 띕니다. 다만 너무 많이 붙이면 정작 읽어야 할 문장이 묻히니, 한 줄에 한두 개 정도가 적당합니다.</p>"),
            ("꽃 이모지는 계절에 맞춰", "<p>봄에는 벚꽃과 튤립, 여름에는 해바라기, 가을에는 단풍, 겨울에는 <a href=\"winter.html\">눈송이</a>가 자연스럽습니다. 꽃다발(<strong>💐</strong>)은 축하나 감사 인사에 두루 씁니다.</p>"),
        ],
        "faq": [
            ("별 특수문자가 깨져 보여요.", "<p><strong>✦ ✧ ✺ ✹</strong>처럼 잘 쓰지 않는 기호는 폰트에 없을 수 있습니다. <strong>★ ☆ ✩</strong>는 거의 모든 기기에 있어서 안전합니다.</p>"),
            ("인스타 바이오에 별을 여러 개 넣어도 되나요.", "<p>됩니다. 다만 바이오 글자 수(150자)를 넘기면 잘리니, 별을 길게 늘어놓기보다 문장 사이 구분으로 쓰는 편이 좋습니다.</p>"),
            ("여기 있는 꽃 이름을 다 알고 싶어요.", "<p>카드 아래 이름이 꽃 이름입니다. 같은 꽃이라도 피어 있는 모양, 꽃다발, 시든 모양으로 나뉘어 있으니 이름을 보고 고르세요.</p>"),
        ],
        "related": [("winter.html", "겨울·크리스마스"), ("heart.html", "하트 특수이모지"), ("deco.html", "구분선·텍스트 꾸미기")],
    },
    {
        "path": "winter.html",
        "key": "winter",
        "title": "크리스마스 트리 이모지와 눈송이 특수문자 복사 | 이모지 상자",
        "h1": "트리 이모지와 겨울 특수문자 복사",
        "desc": "크리스마스 트리 🎄, 눈송이 ❄️와 ❅, 눈사람 ⛄ 등 겨울 기호 34종을 골라 복사하세요. 모임 공지와 새해 인사에 어울리는 조합도 고를 수 있습니다.",
        "keywords": "크리스마스 특수이모지, 겨울 특수문자, 눈송이 이모지, 트리 이모지, 산타 이모지, 크리스마스 이모지, 12월 인사",
        "lead": "모임 공지에는 “🎄 금요일 저녁에 만나요”, 새해 인사에는 “❅ 새해에도 자주 만나요 ❅”처럼 써 보세요. 아래 카드를 누르면 기호 하나가 복사됩니다.",
        "sections": [("winter", "겨울·크리스마스 전체", "❄️ 계열 눈송이와 장식, 겨울 사물을 함께 담았습니다.")],
        "prose": [
            ("눈송이 세 가지", "<p><strong>❄️</strong>는 컬러 이모지, <strong>❄ ❅ ❆</strong>는 글자입니다. 글자 눈송이는 색이 없어서 어떤 배경에도 어울리고, 카톡 이름처럼 짧게 넣어야 하는 곳에 좋습니다.</p>"),
            ("12월 인사에 조합하기", "<p>조합함에 <strong>🎄 ❄️ ✨</strong>를 담아 '이어 붙여 복사'하면 <strong>🎄❄️✨</strong>가 됩니다. 여기에 짧은 인사말을 붙이면 카톡 단체방 인사가 됩니다. 너무 길면 알림 미리보기에서 잘리니 세 개 이하가 무난합니다.</p>"),
            ("프로필 꾸미기", "<p>인스타 스토리나 프로필에는 트리 하나에 눈송이 두 개 정도가 보기 좋습니다. 산타(<strong>🎅 🤶 🧑‍🎄</strong>)는 얼굴이 크게 보여서 작은 원형 프로필에서는 잘 안 보일 수 있습니다.</p>"),
        ],
        "faq": [
            ("크리스마스 트리가 색이 안 나와요.", "<p>🎄는 이모지라 기기 폰트에 따라 색이 다릅니다. 흑백으로 보인다면 문서 프로그램이 이모지를 흑백 글꼴로 바꾼 경우이니, 브라우저나 메신저에서 확인해 보세요.</p>"),
            ("눈송이를 배경처럼 길게 늘어놓을 수 있나요.", "<p>조합함에 ❄️를 여러 번 담으면 그만큼 붙습니다. 다만 줄이 길어지면 화면 폭에 따라 다음 줄로 넘어가니, 다섯 개 정도부터 확인하면서 쓰세요.</p>"),
            ("12월이 지나도 쓸 수 있나요.", "<p>눈송이·목도리·썰매는 겨울 내내 쓸 수 있습니다. 트리와 산타는 12월에만 어울리니, 1월에는 눈송이와 새해 인사로 바꾸는 편이 자연스럽습니다.</p>"),
        ],
        "related": [("star.html", "별·꽃·반짝"), ("deco.html", "구분선·텍스트 꾸미기"), ("sns.html", "인스타·카톡 꾸미기")],
    },
    {
        "path": "sns.html",
        "key": "sns",
        "title": "무료 인스타·카톡·디스코드 특수이모지 – 닉네임·바이오 꾸미기 | 이모지 상자",
        "h1": "인스타·카톡·디스코드 꾸미기 이모지",
        "desc": "인스타 바이오, 카톡 상태메시지, 디스코드 닉네임용 이모지와 ㅋㅋㅋ·ㅠㅠ 같은 한글 이모티콘을 복사하세요. 짧은 이름과 두 줄 소개글에 붙이는 예시도 볼 수 있습니다.",
        "keywords": "인스타 이모지, 인스타 바이오 특수문자, 카톡 프로필 이모지, 디스코드 닉네임 특수문자, 카톡 상태메시지, ㅋㅋㅋ ㅠㅠ, 무료이모지",
        "lead": "인스타 소개글과 카톡 상태메시지, 디스코드 닉네임에 붙일 기호를 골라 보세요. 아래에 두 줄 소개글과 짧은 이름을 꾸미는 예시를 담았습니다.",
        "sections": [("sns", "SNS 꾸미기 이모지·문자", "카메라, 말풍선, 게임 기기부터 ㅋㅋㅋ·ㅠㅠ 같은 한글 이모티콘까지.")],
        "prose": [
            ("인스타그램 소개글", "<p><strong>📷 골목을 걷는 주말<br>서울의 작은 가게를 기록해요</strong></p><p>첫 줄은 짧게 쓰고 다음 줄에 주제를 풀어 보세요. 두 항목을 더 나누고 싶다면 <a href=\"deco.html#sample-deco-title\">소개글에 구분선을 넣은 예시</a>를 참고하세요.</p>"),
            ("카카오톡 상태메시지", "<p><strong>🎧 작업 중</strong>처럼 한 가지 기호와 짧은 말로 상태를 알려 보세요. 아이콘이 잘리지 않는지 친구 목록과 프로필에서 각각 확인하면 좋습니다.</p>"),
            ("디스코드 닉네임", "<p><strong>🎮 단비</strong>처럼 이름 앞에 한 개를 붙이거나 <strong>단비 ☆</strong>처럼 이름 뒤에 기호를 두세요. 화면이 좁아 이름이 잘린다면 뒤에 기호를 두는 편이 이름을 읽기 쉽습니다.</p>"),
        ],
        "faq": [
            ("닉네임에 특수문자가 안 들어가요.", "<p>먼저 이름만 입력한 뒤 기호를 한 개씩 붙여 보세요. 입력창의 제한 안내를 확인하고 네모로 보이는 기호는 ★나 ♡처럼 단순한 모양으로 바꿔 보세요.</p>"),
            ("인스타 바이오가 자꾸 잘려요.", "<p>소개 문장을 먼저 넣고 글자 수 표시를 확인한 뒤 장식을 추가하세요. 기호를 하나씩 붙이면서 남은 글자 수가 어떻게 달라지는지 볼 수 있습니다.</p>"),
            ("카톡 프로필에 이모지를 넣었는데 상대에게 안 보여요.", "<p>상대 기기 폰트에 그 이모지가 없으면 네모로 보입니다. 오래된 이모지(<strong>❤️ 😊 👍</strong>)로 바꾸면 대부분 해결됩니다.</p>"),
            ("한글 이모티콘(ㅋㅋㅋ ㅠㅠ)도 복사되나요.", "<p>됩니다. 다만 ㅋㅋㅋ는 글자 세 개로 계산되니, 글자 수 제한이 있는 칸에서는 짧게 쓰세요.</p>"),
        ],
        "related": [("kaomoji.html", "일본 카오모지"), ("face.html", "표정·우는 이모지"), ("png.html", "이모지 PNG 저장")],
    },
    {
        "path": "kaomoji.html",
        "key": "kao",
        "title": "카오모지 복사 98종 · 웃음과 눈물, 귀여운 텍스트 이모티콘 | 이모지 상자",
        "h1": "일본 카오모지 복사",
        "desc": "(◕‿◕) 같은 짧은 미소부터 (ﾉ◕ヮ◕)ﾉ*:･ﾟ✧ 같은 긴 표정까지 텍스트 이모티콘 98종을 복사하세요. 줄이 밀릴 때 고르는 방법도 안내합니다.",
        "keywords": "카오모지, 일본 이모티콘, 텍스트 이모티콘, 귀여운 카오모지, 무료이모지, 일본무료이모지, ᕕ( ᐛ )ᕗ, (｡♥‿♥｡)",
        "lead": "닉네임 옆에는 짧은 (^_^)를, 채팅에서 반가울 때는 ＼(^o^)／를 붙여 보세요. 아래에서 표정을 누르면 괄호와 기호가 한꺼번에 복사됩니다.",
        "sections": [("kao", "카오모지 전체", "웃음·울음·부끄러움·화남 순으로 담았습니다.")],
        "prose": [
            ("이모지와 카오모지의 차이", "<p>이모지(<strong>😊</strong>)는 그림 글자 한 칸, 카오모지(<strong>(｡◕‿◕｡)</strong>)는 여러 글자를 조합한 그림입니다. 한 줄 안에 넣고 싶다면 먼저 짧은 표정을 붙여 보고 글자가 밀리는지 확인하세요.</p>"),
            ("폭이 어긋날 때", "<p>같은 카오모지도 고딕과 명조, PC와 휴대폰에서 폭이 조금씩 다릅니다. 줄이 어긋나 보이면 앞뒤 공백을 지우고, 그래도 안 되면 짧은 카오모지로 바꾸세요.</p>"),
            ("일본어 자판 없이 쓰는 법", "<p>여기 있는 카오모지는 전부 복사해서 쓰는 것입니다. 일본어 입력기 없이도 붙여넣기만 하면 되고, 일부 기호(‿ ᴗ ᐛ)는 폰트에 없으면 네모로 보일 수 있습니다.</p>"),
        ],
        "faq": [
            ("카오모지가 깨져 보여요.", "<p>‿ ᴗ ᐛ ಠ 같은 기호가 쓰는 기기의 폰트에 없을 때 생깁니다. 비슷한 모양의 다른 카오모지로 바꾸거나, 흔한 기호만 쓴 것을 고르세요.</p>"),
            ("카톡에서 카오모지가 줄바꿈돼요.", "<p>카오모지가 길면 말풍선 폭을 넘어 다음 줄로 넘어갑니다. 짧은 것(10자 이내)을 고르거나, PC 카톡에서 보내면 덜 끊깁니다.</p>"),
            ("트위터(엑스)에서도 쓸 수 있나요.", "<p>됩니다. 글자 수에 카오모지 글자 하나하나가 계산되니, 긴 카오모지는 한두 개만 넣는 편이 좋습니다.</p>"),
        ],
        "related": [("face.html", "표정·우는 이모지"), ("deco.html", "구분선·텍스트 꾸미기"), ("sns.html", "인스타·카톡 꾸미기")],
    },
    {
        "path": "deco.html",
        "key": "deco",
        "title": "무료 구분선 특수문자 – 텍스트 꾸미기·화살표·괄호 복사 | 이모지 상자",
        "h1": "구분선·텍스트 꾸미기 특수문자",
        "desc": "회원가입 없이 무료! 프로필 소개글에 쓰는 구분선, 화살표, 괄호, 동그라미 숫자, 빈 칸(ㅤ)까지 텍스트 꾸미기 특수문자 124종을 눌러 복사하고 붙여 넣기만 하면 됩니다. 설치도 로그인도 없습니다.",
        "keywords": "구분선 특수문자, 텍스트 꾸미기, 특수문자 모음, 화살표 특수문자, 괄호 특수문자, 동그라미 숫자, 인스타 바이오 구분선, ⋆｡°✩",
        "lead": "소개글에서 문단을 나누거나 눈에 띄게 만들 때 쓰는 기호를 모았습니다. 같은 구분선이라도 글꼴에 따라 길이가 달라지니, 붙여 넣은 뒤 한 번 확인하세요.",
        "sections": [("deco", "구분선·꾸미기 기호 전체", "구분선, 화살표, 괄호, 숫자, 장식 기호 순입니다.")],
        "prose": [
            ("구분선이 줄바꿈될 때", "<p><strong>────────</strong>는 글자 여덟 개를 이어 붙인 것이라, 화면 폭이 좁으면 다음 줄로 넘어갑니다. 모바일에서도 한 줄로 보이게 하려면 <strong>─────</strong>처럼 다섯 개 정도로 줄이세요.</p>"),
            ("빈 칸(ㅤ) 쓰는 법", "<p><strong>ㅤ</strong>는 눈에 안 보이는 한글 자모입니다. 인스타 바이오에서 줄 간격을 벌리거나, 이름 칸을 비워 두고 싶을 때 씁니다. 일반 공백과 달리 지워지지 않고 그대로 남습니다.</p>"),
            ("어디에 쓰면 좋을까", "<p>인스타 바이오에서는 항목 사이 구분선, 블로그 글에서는 소제목 아래 한 줄, 카톡 프로필에서는 짧은 장식 기호가 어울립니다. 기호를 너무 많이 넣으면 정작 내용이 안 읽히니 두세 개로 끝내는 게 좋습니다.</p>"),
        ],
        "faq": [
            ("구분선이 두 줄로 넘어가요.", "<p>글자 수가 화면 폭보다 많아서입니다. 여섯 개 이하로 줄이거나, 위아래 여백으로 나누는 편이 깔끔합니다.</p>"),
            ("동그라미 숫자는 어디에 쓰나요.", "<p>목록 순서를 표시할 때 씁니다. ①②③은 거의 모든 기기에서 보이고, ❶❷❸는 굵게 보이지만 일부 폰트에서는 크기가 다르게 나옵니다.</p>"),
            ("특수문자가 네모로 보여요.", "<p>폰트에 없는 기호입니다. 화살표는 <strong>→ ← ↑ ↓</strong>, 별은 <strong>★ ☆</strong>처럼 흔한 것으로 바꾸면 해결됩니다.</p>"),
        ],
        "related": [("star.html", "별·꽃·반짝"), ("kaomoji.html", "일본 카오모지"), ("sns.html", "인스타·카톡 꾸미기")],
    },
]

category_html = {}
for p in CAT_PAGES:
    lst = cat_items[p["key"]]
    sec_html = ""
    for key, h2, desc in p["sections"]:
        sec_html += f"""
  <section class="section container" aria-labelledby="gridTitle">
    <div class="section-head">
      <h2 id="gridTitle">{esc(h2)} <span class="count">{len(lst)}가지</span></h2>
      <p>{esc(desc)}</p>
    </div>
    {grid(lst, "mixed")}
  </section>
  {ad_slot("2808135239")}"""
    prose_html = "".join(
        '<div class="prose-block"><h3>%s</h3>%s</div>' % (esc(h), body) for h, body in p["prose"]
    )
    related = "".join('<a href="%s">%s</a>' % (h, esc(t)) for h, t in p["related"])
    body = f"""
  <section class="hero container">
    <div class="hero-inner">
      <h1>{esc(p["h1"])}</h1>
      <p>{esc(p["lead"])}</p>
      <div class="hero-tags"><span>전체 {len(lst)}가지</span><span>누르면 복사</span><span>조합함</span><span>PNG 저장</span></div>
    </div>
  </section>

  <section class="tool container" aria-label="이모지 검색">
    <div class="search-row">
      <label class="sr-only" for="q">이모지 검색</label>
      <input id="q" type="search" class="search-input" placeholder="모든 분류에서 찾기 (예: 하트, 눈물)" autocomplete="off" enterkeyhint="search">
      <button type="button" class="search-clear" id="qClear" aria-label="검색어 지우기" hidden>✕</button>
    </div>
    {chips_html(p["key"])}
  </section>
{sec_html}

{deco_sample if p["path"] == "deco.html" else ""}  <section class="section container">
    <div class="section-head"><h2>이렇게 쓰세요</h2></div>
    <div class="prose">{prose_html}</div>
  </section>

  <section class="section container">
    <div class="section-head"><h2>함께 보면 좋은 페이지</h2></div>
    <div class="related-links">{related}</div>
  </section>

  {ad_slot("2808135239")}

  {faq_block(p["faq"])}
"""
    html_out = shell(
        p["title"], p["desc"], p["keywords"], p["path"],
        p["desc"], body, p["key"],
        ld_extra="\n" + faq_ld(p["faq"]) + "\n" + breadcrumb_ld(p["h1"], p["path"]),
    )
    category_html[p["path"]] = html_out

# ---------------------------------------------------------------- PNG 스튜디오
png_items = [it for it in items if it["t"] == "emoji"]
png_pick = [by_char[c] for c in POPULAR if c in by_char and by_char[c]["t"] == "emoji"]

png_faq = [
    ("저장할 PNG 크기는 어떻게 고르나요?", "<p>512×512, 256×256, 128×128 중에서 고를 수 있습니다. 유튜브 썸네일이나 PPT에는 512px, 카톡 프로필이나 작은 아이콘에는 128~256px이면 충분합니다.</p>"),
    ("배경이 정말 투명한가요.", "<p>네. 흰 바탕을 칠하지 않고 그려서 배경이 비어 있습니다. 저장한 파일을 어두운 배경에 올려 보면 투명한지 바로 확인할 수 있습니다.</p>"),
    ("모양이 휴대폰과 다르게 나와요.", "<p>PNG는 지금 쓰고 계신 기기의 폰트로 그립니다. 아이폰에서 저장하면 애플 이모지, 안드로이드나 윈도우에서는 그 기기의 이모지 모양이 됩니다. 다른 모양을 원하면 그 기기에서 저장해야 합니다.</p>"),
    ("상업적으로 써도 되나요.", "<p>이 도구는 기기의 글꼴로 그림을 만듭니다. 사용하려는 글꼴의 이용 조건을 해당 제공처에서 확인하세요.</p>"),
    ("조합함에 담은 이모지를 한 장으로 저장할 수 있나요?", "<p>조합함의 ‘PNG 저장’은 마지막에 담은 한 개만 512px로 저장합니다. 여러 개를 한 줄로 쓰려면 ‘이어 붙여 복사’를 누르고, 그림 파일이 여러 장 필요하면 위에서 하나씩 선택해 저장하세요.</p>"),
]

png_body = f"""
  <section class="hero container">
    <div class="hero-inner">
      <h1>이모지 투명 PNG 저장</h1>
      <p>아래에서 이모지를 누르면 미리보기가 바뀝니다. 128·256·512px 중 하나를 고른 뒤 ‘PNG로 저장’을 누르세요. 그림은 브라우저에서 만듭니다.</p>
      <div class="hero-tags"><span>투명 배경</span><span>128·256·512px</span><span>바로 다운로드</span><span>무료</span></div>
    </div>
  </section>

  <section class="section container" aria-label="PNG로 저장하기">
    <div class="studio" id="pngStudio">
      <div class="studio-preview">
        <div class="studio-canvas-wrap">
          <canvas id="pngCanvas" width="512" height="512" aria-label="선택한 이모지 미리보기"></canvas>
        </div>
        <p class="studio-name" id="pngName">목록에서 이모지를 골라 주세요</p>
        <div class="studio-sizes" role="group" aria-label="PNG 크기">
          <button type="button" class="size-btn" data-size="128">128px</button>
          <button type="button" class="size-btn" data-size="256">256px</button>
          <button type="button" class="size-btn is-active" data-size="512">512px</button>
        </div>
        <button type="button" class="btn btn-primary btn-lg" id="pngSave" disabled>PNG로 저장</button>
        <p class="studio-note">저장한 파일은 브라우저의 다운로드 목록에서 확인할 수 있습니다.</p>
      </div>
      <div class="studio-picker">
        <div class="search-row">
          <label class="sr-only" for="pq">PNG로 만들 이모지 찾기</label>
          <input id="pq" type="search" class="search-input" placeholder="이모지 이름으로 찾기 (예: 하트, 별)" autocomplete="off">
        </div>
        <div class="grid-emoji" id="pngGrid">{''.join(card(it) for it in png_pick)}</div>
        <p class="studio-count" id="pnpCount">카오모지나 구분선도 그림으로 저장하려면 <a href="index.html">전체 검색</a>에서 찾아 조합함의 ‘PNG 저장’을 누르세요. 마지막 한 개가 512px로 저장됩니다.</p>
      </div>
    </div>
  </section>

  {ad_slot("2808135239")}

  <section class="section container prose" aria-labelledby="sample-png-title">
    <h2 id="sample-png-title">😍 글자로 복사할 때와 PNG로 저장할 때</h2>
    <p><strong>글자 예시</strong>　오늘도 고마워요 😍</p>
    <p>글자로 붙이면 문장과 함께 크기가 바뀌고, 상대방 기기에 따라 표정이 조금 달라질 수 있습니다. PNG로 보내면 저장할 때의 그림이 그대로 보입니다.</p>
    <p>아래는 같은 😍를 저장 기능과 같은 방식으로 그린 예시입니다. 각 변을 원본의 ¼ 크기로 표시했습니다. 바둑판은 투명한 부분입니다.</p>
    <div id="sample-png-row" style="display:flex;gap:1rem;flex-wrap:wrap;align-items:flex-end;justify-content:space-evenly;background:var(--paper);border:1px solid var(--line);border-radius:var(--radius-sm);padding:1rem">
      <figure style="margin:0;text-align:center;min-width:0">
        <canvas width="128" height="128" aria-label="하트 눈 표정 128픽셀" style="display:block;margin:0 auto .5em;width:32px;max-width:100%;height:auto;background:repeating-conic-gradient(#f4ece2 0 25%,white 0 50%) 0 0/16px 16px">😍</canvas>
        <figcaption><strong>128×128px</strong><br>작은 아이콘</figcaption>
      </figure><figure style="margin:0;text-align:center;min-width:0">
        <canvas width="256" height="256" aria-label="하트 눈 표정 256픽셀" style="display:block;margin:0 auto .5em;width:64px;max-width:100%;height:auto;background:repeating-conic-gradient(#f4ece2 0 25%,white 0 50%) 0 0/16px 16px">😍</canvas>
        <figcaption><strong>256×256px</strong><br>프로필 사진</figcaption>
      </figure><figure style="margin:0;text-align:center;min-width:0">
        <canvas width="512" height="512" aria-label="하트 눈 표정 512픽셀" style="display:block;margin:0 auto .5em;width:128px;max-width:100%;height:auto;background:repeating-conic-gradient(#f4ece2 0 25%,white 0 50%) 0 0/16px 16px">😍</canvas>
        <figcaption><strong>512×512px</strong><br>발표 자료</figcaption>
      </figure>
    </div>
    <script>
    (function () {{
      var d = {{c:'😍'}};
      var EMOJI_FONT = '"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji","Segoe UI Symbol",sans-serif';
      document.querySelectorAll('#sample-png-row canvas').forEach(function (canvas) {{
        var size = canvas.width;
    var ctx = canvas.getContext('2d');
    canvas.width = size;
    canvas.height = size;
    ctx.clearRect(0, 0, size, size);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';


      ctx.font = Math.round(size * 0.76) + 'px ' + EMOJI_FONT;
      ctx.fillText(d.c, size / 2, size / 2 + size * 0.02);

      }});
    }}());
    </script>
    <p>위에서 😍를 고른 뒤 원하는 크기를 누르고 <strong>PNG로 저장</strong>을 선택하세요. 이 예시는 위에서 고른 이모지와 관계없이 그대로 유지됩니다.</p>
  </section>

  <section class="section container prose">
    <h2>어디에 쓰나요</h2>
    <p>유튜브 썸네일에 큰 이모지 하나 얹을 때, PPT 장표에 표시를 넣을 때, 블로그 글 사이에 구분 아이콘을 넣을 때 씁니다. 배경이 투명해서 어떤 색 위에 올려도 흰 테두리가 생기지 않습니다.</p>
    <p>저장은 브라우저에서 캔버스에 이모지를 그려 PNG로 만드는 방식입니다. 그래서 그림이 서버로 가지 않고, 남는 파일도 없습니다. 인터넷이 잠깐 끊겨도 이미 열어 둔 화면에서는 저장이 됩니다.</p>
    <p>크기는 512px을 권합니다. 카톡 프로필이나 작은 아이콘처럼 작게 쓰는 곳은 128px이면 충분하고, 인쇄물에 넣을 정도의 크기는 아닙니다. 이모지는 원래 글자라서 확대하면 가장자리가 조금 부드러워집니다.</p>
  </section>

  <section class="section container">
    <div class="section-head"><h2>전체 이모지에서 고르기</h2><p>분류 페이지에서도 카드를 누른 뒤 'PNG 저장'을 쓰면 됩니다.</p></div>
    <div class="related-links">
      <a href="heart.html">하트</a><a href="face.html">표정·눈물</a><a href="star.html">별·꽃</a>
      <a href="winter.html">겨울·크리스마스</a><a href="sns.html">인스타·카톡</a>
    </div>
  </section>

  {ad_slot("2808135239")}

  {faq_block(png_faq)}
"""

png_html = shell(
    "이모지 투명 PNG 저장 – 128·256·512px 선택 | 이모지 상자",
    "가입·설치 없이 100% 무료! 원하는 이모지를 골라 투명 배경 PNG(128·256·512px)로 바로 저장하세요. 이미지는 브라우저 안에서만 만들어져 서버로 전송되지 않고, 유튜브 썸네일·PPT에 바로 쓸 수 있습니다.",
    "PNG무료이모지, 이모지 PNG, 투명 배경 이모지, 이모지 다운로드, 무료 이모지 이미지, 하트 PNG, 이모지 저장",
    "png.html",
    "가입·설치 없이 100% 무료! 이모지를 골라 투명 배경 PNG(128·256·512px)로 바로 저장하세요. 이미지는 브라우저 안에서만 만들어집니다.",
    png_body, "png",
    ld_extra="\n" + faq_ld(png_faq) + "\n" + breadcrumb_ld("이모지 투명 PNG 저장", "png.html"),
)

# ---------------------------------------------------------------- 소개 / 개인정보
about_body = f"""
  <main id="main" class="container doc">
  <nav class="breadcrumb" aria-label="이동 경로"><a href="index.html">홈</a> <span aria-hidden="true">›</span> 사이트 소개</nav>
  <h1>사이트 소개</h1>
  <p class="doc-meta">2026년 12월 3일</p>
  <p>이모지 상자는 카톡 프로필, 인스타 바이오, 디스코드 닉네임에 붙여 넣을 이모지와 특수문자를 모아 둔 무료 페이지입니다. 필요한 이모지를 찾아 누르면 바로 복사되고, 여러 개를 조합해 한 번에 복사하거나 투명 PNG로 저장할 수 있습니다.</p>

  <h2>왜 만들었나</h2>
  <p>이모지를 쓰려고 검색하면 광고와 팝업이 먼저 나오거나, 복사가 안 되고 이미지로만 보여 주는 곳이 많았습니다. 여기서는 누르면 복사되고, 붙여 넣을 곳까지 두 번이면 끝나게 만들었습니다.</p>

  <h2>자료에 대해</h2>
  <p>이모지는 유니코드에 등록된 문자를 이름과 함께 정리한 것입니다. 화면에 보이는 모양은 쓰고 계신 기기의 폰트(애플·구글·삼성·마이크로소프트)가 그린 결과이고, 저희가 그림을 따로 만들지는 않습니다. 그래서 같은 이모지도 기기마다 조금씩 다르게 보입니다.</p>
  <p>검색 키워드는 실제로 많이 찾는 말(하트, 눈물, 우는 이모지, 크리스마스, 카오모지 등)을 기준으로 붙였습니다. 찾고 싶은 이모지가 안 보이면 아래 메일로 알려 주세요. 다음 정리 때 넣겠습니다.</p>

  <h2>개인정보</h2>
  <p>검색어와 조합함은 브라우저 안에서만 쓰입니다. 조합함은 이 브라우저의 저장 공간에 남고 서버로 보내지 않습니다. 자세한 내용은 <a href="privacy.html">개인정보처리방침</a>에 적어 두었습니다.</p>

  <h2>문의</h2>
  <p>이메일: <a href="mailto:a284322@gmail.com">a284322@gmail.com</a></p>
</main>
"""

about_html = head(
    "사이트 소개 – 이모지 상자",
    "이모지 상자가 무엇을 모아 두었는지, 이모지 모양이 기기마다 다른 이유와 자료 기준을 소개합니다.",
    "이모지 상자, 특수이모지 사이트 소개, 이모지 자료 기준",
    "about.html",
    "복사해서 바로 쓰는 특수이모지·특수문자 모음, 이모지 상자 소개.",
    og_image=False, og_type="article",
) + "\n<body>\n" + header("") + about_body + footer() + "\n<script src=\"nav.js\"></script>\n</body>\n</html>\n"

privacy_body = f"""
  <main id="main" class="container doc">
  <nav class="breadcrumb" aria-label="이동 경로"><a href="index.html">홈</a> <span aria-hidden="true">›</span> 개인정보처리방침</nav>
  <h1>개인정보처리방침</h1>
  <p class="doc-meta">시행일: 2026년 12월 3일 · 최종 개정일: 2026년 12월 3일</p>
  <p>이모지 상자(이하 "사이트")는 이용자의 개인정보를 최소한으로 다루며, 「개인정보 보호법」 등 관계 법령을 지킵니다. 아래에 어떤 정보를 어떤 목적으로 처리하는지 적었습니다.</p>

  <h2>1. 입력값은 서버로 보내지 않습니다</h2>
  <p>검색어, 조합함에 담은 이모지, PNG로 저장한 그림은 모두 <strong>이용자의 브라우저 안에서만</strong> 처리됩니다. 서버로 전송되거나 수집되지 않습니다. 회원가입과 로그인을 요구하지 않습니다.</p>
  <p>조합함은 브라우저의 로컬 저장소에 남습니다. 사이트를 다시 열어도 남아 있고, '비우기'를 누르거나 브라우저 데이터를 지우면 사라집니다. 이 값은 사이트 운영자나 제3자가 볼 수 없습니다.</p>

  <h2>2. 클립보드</h2>
  <p>카드를 누를 때 선택한 이모지를 클립보드에 복사합니다. 복사한 내용은 이용자의 기기 안에만 있고, 사이트가 읽어 가지 않습니다. 브라우저가 클립보드 권한을 요청하면 허용 여부는 이용자가 정합니다.</p>

  <h2>3. 자동으로 수집되는 정보</h2>
  <div class="table-scroll">
  <table class="doc-table">
    <thead><tr><th scope="col">구분</th><th scope="col">항목</th><th scope="col">목적</th><th scope="col">보유 기간</th></tr></thead>
    <tbody>
      <tr><td>접속 기록</td><td>IP 주소, 브라우저·운영체제, 방문 일시, 접속 페이지, 유입 경로</td><td>서비스 안정성, 통계 분석, 부정 접속 방지</td><td>최대 3개월</td></tr>
      <tr><td>쿠키·광고 식별자</td><td>쿠키, 기기·브라우저 식별자, 광고 노출·클릭 기록</td><td>광고 게재와 성과 측정</td><td>쿠키 만료일 또는 이용자 삭제 시까지</td></tr>
      <tr><td>문의</td><td>이메일 주소, 문의 내용</td><td>문의 응대</td><td>응대 완료 후 1년</td></tr>
    </tbody>
  </table>
  </div>

  <h2>4. 쿠키와 제3자 광고(Google AdSense)</h2>
  <p>사이트는 무료로 운영되며, 비용을 충당하기 위해 Google AdSense를 포함한 제3자 광고를 게재합니다.</p>
  <ul>
    <li>Google 등 제3자 판매자는 이용자가 이 사이트나 다른 사이트를 방문한 기록을 바탕으로 광고를 게재하기 위해 쿠키를 사용합니다.</li>
    <li>이용자는 <a href="https://www.google.com/settings/ads" target="_blank" rel="noopener">Google 광고 설정</a>에서 맞춤 광고를 끌 수 있고, <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener">aboutads.info</a>에서 제3자 쿠키 사용을 거부할 수 있습니다.</li>
    <li>맞춤 광고를 꺼도 광고는 표시되지만, 관심사와 무관한 광고가 나옵니다.</li>
    <li>Google의 쿠키 사용 방식은 <a href="https://policies.google.com/technologies/ads?hl=ko" target="_blank" rel="noopener">Google 광고 정책</a>에서 확인할 수 있습니다.</li>
  </ul>
  <p>사이트는 방문 통계를 위해 Google Analytics 4를 사용합니다. 이 과정에서 쿠키가 쓰이며, 수집된 통계는 개인을 식별하지 않는 형태로 보관됩니다.</p>

  <h3>쿠키 설정 바꾸기</h3>
  <ul>
    <li>Chrome: 설정 → 개인정보 및 보안 → 서드 파티 쿠키</li>
    <li>Safari(iPhone): 설정 → Safari → 고급 → 모든 쿠키 차단</li>
    <li>Edge: 설정 → 쿠키 및 사이트 권한</li>
  </ul>

  <h2>5. 제3자 제공</h2>
  <p>사이트는 이용자의 개인정보를 제3자에게 제공하지 않습니다. 법령에 따라 수사기관이 적법한 절차로 요청한 경우만 예외입니다. 광고 과정에서 Google이 쿠키로 수집하는 정보는 Google의 개인정보처리방침에 따라 처리됩니다.</p>

  <h2>6. 처리 위탁</h2>
  <div class="table-scroll">
  <table class="doc-table">
    <thead><tr><th scope="col">수탁자</th><th scope="col">위탁 업무</th></tr></thead>
    <tbody>
      <tr><td>GitHub, Inc.</td><td>웹사이트 호스팅(GitHub Pages)</td></tr>
      <tr><td>Google LLC</td><td>광고 게재와 성과 측정(AdSense), 방문 통계(Analytics)</td></tr>
    </tbody>
  </table>
  </div>

  <h2>7. 이용자의 권리</h2>
  <p>이용자는 언제든지 자신의 개인정보 열람·정정·삭제·처리정지를 요구할 수 있습니다. 사이트는 검색어나 조합함을 수집하지 않으므로 대상이 제한적이며, 문의 메일로 요청하면 지체 없이 처리합니다. 쿠키는 위 4항의 방법으로 직접 끌 수 있습니다.</p>

  <h2>8. 파기</h2>
  <p>처리 목적이 달성된 개인정보는 지체 없이 파기합니다. 전자 파일은 복구할 수 없는 방법으로 삭제하고, 보유 기간이 지난 접속 기록은 기간이 끝나는 즉시 파기합니다.</p>

  <h2>9. 안전성 확보</h2>
  <ul>
    <li>검색어·조합함·PNG 생성을 브라우저 안에서 처리해 유출 위험을 줄임</li>
    <li>HTTPS 암호화 통신</li>
    <li>개인정보 취급 인원 최소화</li>
  </ul>

  <h2>10. 만 14세 미만 아동</h2>
  <p>사이트는 만 14세 미만 아동의 개인정보를 의도적으로 수집하지 않으며, 수집 사실을 확인하면 즉시 파기합니다.</p>

  <h2>11. 문의</h2>
  <p>개인정보 처리에 관한 문의는 아래로 연락해 주세요.</p>
  <ul class="contact-list">
    <li><strong>사이트명</strong> 이모지 상자</li>
    <li><strong>개인정보 보호책임자</strong> 이모지 상자 운영자</li>
    <li><strong>이메일</strong> <a href="mailto:a284322@gmail.com">a284322@gmail.com</a></li>
  </ul>
  <p>개인정보 침해 신고·상담은 개인정보침해신고센터(국번 없이 118, <a href="https://privacy.kisa.or.kr" target="_blank" rel="noopener">privacy.kisa.or.kr</a>)에 문의할 수 있습니다.</p>

  <h2>12. 고지</h2>
  <p>이 방침이 바뀌면 시행 7일 전부터 사이트에 공지합니다. 이용자 권리에 중요한 변경은 30일 전에 알립니다.</p>
</main>
"""

privacy_html = head(
    "개인정보처리방침 – 이모지 상자",
    "이모지 상자의 개인정보처리방침입니다. 검색어·조합함·PNG 처리 방식과 쿠키, 구글 애드센스 광고 안내를 정리했습니다.",
    "이모지 상자 개인정보처리방침, 쿠키, 애드센스",
    "privacy.html",
    "검색어와 조합함은 브라우저에서만 처리됩니다. 쿠키와 광고 안내.",
    og_image=False, og_type="article",
) + "\n<body>\n" + header("") + privacy_body + footer() + "\n<script src=\"nav.js\"></script>\n</body>\n</html>\n"


# ---------------------------------------------------------------- 파일 쓰기
def write(name, text):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        if name == 'png.html':
            text = text.replace('</head>', '  <link rel="stylesheet" href="reading-guide.css?v=20261214">\n</head>')
            text = text.replace('</body>', '<script src="reading-guide.js?v=20261214"></script>\n</body>')
            text = text.replace('src="app.js"', 'src="app.js?v=20261214"')
        # 12월 쿠팡 파트너스 시범 운영. 지정한 페이지에만 한 곳씩 표시한다.
        partner_before = {'index.html': '<section class="section container prose" aria-labelledby="guideTitle">', 'png.html': '<section class="section container">\n    <div class="section-head"><h2>전체 이모지에서 고르기'}.get(name)
        if partner_before:
            if text.count(partner_before) != 1:
                raise ValueError("광고 위치 확인 필요 " + name)
            text = text.replace('</head>', '<link rel="stylesheet" href="partner-feature.css?v=261214b">\n' + '</head>')
            text = text.replace(partner_before, '<aside id="nld-partner" aria-label="쿠팡 파트너스 광고" hidden></aside>\n<script defer src="partner-feature.js?v=261214"></script>\n' + partner_before)
        if name.endswith('.html'):
            text = text.replace('href="index.html"', 'href="/"')
        f.write(text)
    print("wrote", name, len(text))


# 분류 페이지도 공통 출력 함수를 거쳐 홈 링크가 항상 /를 가리키게 한다.
for path, markup in category_html.items():
    write(path, markup)
write("index.html", index_html)
write("png.html", png_html)
write("about.html", about_html)
write("privacy.html", privacy_html)

data_js = "window.EMOJI_DATA=" + json.dumps(
    [{"i": it["i"], "c": it["c"], "n": it["n"], "k": it["k"], "t": it["t"], "g": it["g"]} for it in items],
    ensure_ascii=False, separators=(",", ":"),
) + ";\n"
write("emoji-data.js", data_js)

pages = ["", "heart.html", "face.html", "star.html", "winter.html", "sns.html",
         "kaomoji.html", "deco.html", "png.html", "about.html", "privacy.html"]
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
# 본문·표제 등 주요 변경이 확인된 페이지만 실제 공개일을 기록한다.
LASTMOD = {}
for pg in pages:
    path = "/" + pg
    mod = "\n    <lastmod>%s</lastmod>" % LASTMOD[path] if path in LASTMOD else ""
    pri = "1.0" if pg == "" else ("0.8" if pg in ("about.html", "privacy.html") else "0.9")
    sm.append("  <url>\n    <loc>%s/%s</loc>%s\n    <changefreq>weekly</changefreq>\n    <priority>%s</priority>\n  </url>" % (HOST, pg, mod, pri))
sm.append("</urlset>")
write("sitemap.xml", "\n".join(sm) + "\n")

write("robots.txt", """User-agent: *
Allow: /

# 광고 크롤러(구글 애드센스) 허용
User-agent: Mediapartners-Google
Allow: /

User-agent: Yeti
Allow: /

Sitemap: %s/sitemap.xml
""" % HOST)

write("CNAME", "emoji.niceluckydays.com\n")
write("ads.txt", "google.com, pub-7905972440351261, DIRECT, f08c47fec0942fa0\n")

print("total items:", len(items), "| emoji:", sum(1 for i in items if i["t"] == "emoji"),
      "| text:", sum(1 for i in items if i["t"] == "text"), "| pop:", len(pop_items))
