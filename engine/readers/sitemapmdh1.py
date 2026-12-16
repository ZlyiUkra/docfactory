"""Читач сайту з markdown-двійниками, де частина сторінок не має заголовка першого рівня.

`sitemap-md-h1` — те саме, що `sitemap-md-suffix` (поля `url`, `within`, `version`, `md_suffix`,
                  `drop`, `heading_floor`), і ще два:
                  `exclude` — перелік виразів над адресою з `<loc>`: такі сторінки не беруться
                  (сторінки-переліки розділу, де самі лише посилання на інші сторінки);
                  `title_strip` — вираз, що зрізається з `<title>` (хвіст « - Qdrant»);
                  назва документа — заголовок «# …» двійника, а коли двійник його не має,
                  заголовок `<h1>` HTML-сторінки за тією самою адресою з `<loc>`, а коли й
                  `<h1>` немає — `<title>` без `title_strip`.

Навіщо. qdrant.tech віддає кожну сторінку markdown-ом за адресою «сторінка + .md», і
документація та блог починаються з «# Назва». А статті розділу /articles/ у двійнику назви
не мають: текст іде одразу з першого абзацу чи з «## What is Triplet Loss?». `sitemap-md-suffix`
бере назвою перший заголовок будь-якого рівня, тож статтю назвало б її першим підрозділом, а
сам підрозділ зник би з тексту; стаття без жодного заголовка не записалася б зовсім. Назва
статті є лише в HTML: `<h1 class=documentation-article__header-title>Relevance Feedback in
Qdrant`. HTML читається лише для сторінок без «# », тож документація й блог платять тим самим
одним зверненням на сторінку. Підручник із п'яти частин «sparse-embeddings-ecommerce» не має
ні «# », ні `<h1>`: назва частини лежить лише в `<title>` («… | Part 1: Why Sparse Embeddings
Beat BM25 - Qdrant»).

Чому окремий модуль, а не поле в `sitemap-md-suffix`: примірники з тим читачем зібрані й
звірені, а правка спільного читача — ризик зсуву в готовій роботі. Чистка (`drop`,
`heading_floor`) і розбір тексту — ті самі, їх і викликано.
"""

import html
import re
from urllib.parse import urlsplit

from engine.readers import Item, _markup, register
from engine.readers.mdsite import _SITEMAP
from engine.readers.sitemap import _LOC, _inside
from engine.readers.sitemapmdsuffix import _floor

_FENCE = re.compile(r"^\s*(```+|~~~+)")
_HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t#]*$")
_H1 = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.S | re.I)
_TAG = re.compile(r"<[^>]+>")
_TITLE = re.compile(r"<title\b[^>]*>(.*?)</title>", re.S | re.I)


def _own_title(text: str) -> tuple[str, str]:
    """(назва з «# » першого рівня, текст без того рядка) або ("", текст без змін).

    Дивиться лише на перший заголовок до першої огорожі коду: якщо він другого рівня й
    глибше, це підрозділ, а не назва сторінки, і в тексті він лишається."""
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if _FENCE.match(line):
            break
        m = _HEADING.match(line)
        if m:
            if len(m.group(1)) == 1:
                return m.group(2).strip(), "\n".join(lines[:i] + lines[i + 1:])
            break
    return "", text


def _html_title(ctx, page: str, strip: str) -> str:
    """Текст першого `<h1>` HTML-сторінки, а без нього — `<title>` без `strip`; без тегів і з
    розкодованими сутностями."""
    text = ctx.text(page)
    m = _H1.search(text)
    if m:
        return " ".join(html.unescape(_TAG.sub(" ", m.group(1))).split())
    m = _TITLE.search(text)
    if not m:
        return ""
    title = " ".join(html.unescape(_TAG.sub(" ", m.group(1))).split())
    return re.sub(strip, "", title).strip() if strip else title


def _page(ctx, source: dict, md_url: str, page: str, drop: list) -> str:
    text = ctx.text(md_url)
    _markup.refuse_html(text, md_url)
    for pattern in drop:
        text = pattern.sub("", text)
    if source.get("heading_floor"):
        text = _floor(text, int(source["heading_floor"]))
    _, rest = _markup.front_matter(text)
    rest = _SITEMAP.sub("\n", rest)
    title, rest = _own_title(rest)
    if not title:
        title = _html_title(ctx, page, source.get("title_strip") or "")
    body = _markup.markdown_body(rest)
    _markup.require(title, body, md_url, min_chars=1)
    return _markup.document(title, page, ctx.stamp, body, source.get("version", ""))


@register("sitemap-md-h1")
def sitemap_md_h1(source: dict, ctx) -> list[Item]:
    within = source.get("within") or []
    if not within:
        raise SystemExit(f"{source['id']}: читач sitemap-md-h1 вимагає поле `within` — "
                         f"інакше сайтмап потягнув би весь сайт.")
    suffix = source.get("md_suffix") or ".md"
    drop = [re.compile(p, re.M) for p in source.get("drop") or []]
    exclude = [re.compile(p) for p in source.get("exclude") or []]
    pages: list[tuple[str, str]] = []
    seen = set()
    for loc in _LOC.findall(ctx.text(source["url"])):
        if any(x.search(loc) for x in exclude):
            continue
        md = loc.rstrip("/") + suffix
        if md not in seen and _inside(md, within) and ctx.allowed(md):
            seen.add(md)
            pages.append((loc, md))
    if not pages:
        raise SystemExit(f"У сайтмапі {source['url']} не знайдено жодної дозволеної "
                         f"сторінки — розмітка змінилася або `within` не той.")
    items = []
    for page, md in pages:
        name = _markup.slug(urlsplit(page).path) or "index"

        def make(page=page, md=md):
            return _page(ctx, source, md, page, drop)

        items.append(Item(id=f"{source['id']}/{name}",
                          file=f"{source['id']}--{name}.txt", make=make))
    return items
