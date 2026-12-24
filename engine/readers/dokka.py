"""Читач довідника API, зібраного Dokka (kotlinlang.org/api/…): сторінка на кожне оголошення.

`dokka-html` — `url` — sitemap.xml довідника; документом стає кожна його адреса всередині `within`.
               `label` — назва бібліотеки в дужках після назви (типово — модуль із ланцюжка
               сторінки, `kotlin-stdlib`); `exclude` — вирази адрес, що не беруться; `version`.

Що в документі. Назва — повне ім'я з ланцюжка сторінки (`kotlin.collections.ArrayDeque.addFirst`),
заголовок розділу — коротке (`ArrayDeque.addFirst`). Далі підписи всіх перевантажень блоком коду,
опис, «Since Kotlin», параметри, винятки й приклади. Сторінка класу дає його опис і перелік
власних членів та розширень самими іменами.

Навіщо. Спільний `sitemap-html` на цих сторінках негодящий: сторінка класу важить до 900 КБ, бо
повторює підпис і опис кожного члена та розширення для кожної платформи, і всі вони є ще й
окремими сторінками. Той самий текст платформ (Common, JVM, JS, Native, Wasm) стоїть до шести разів:
тут однаковий блок лишається раз, а відмінний дістає підпис платформи.
"""

import re
from html.parser import HTMLParser

from engine.readers import Item, _markup, register

_LOC = re.compile(r"<loc>\s*([^<\s]+)\s*</loc>")
_VOID = {"br", "hr", "img", "wbr", "input", "meta", "link", "source", "col"}
_SKIP_CLASS = {"source-link-wrapper", "copy-tooltip", "copy-popup-wrapper", "anchor-wrapper",
               "platform-bookmarks-row", "copy-icon", "filter-section"}
_GAP = re.compile(r"[ \t\r\n]+")


class _Node:
    __slots__ = ("tag", "attrs", "kids")

    def __init__(self, tag, attrs=()):
        self.tag, self.attrs, self.kids = tag, dict(attrs), []

    @property
    def classes(self):
        return (self.attrs.get("class") or "").split()

    def walk(self):
        yield self
        for k in self.kids:
            if isinstance(k, _Node):
                yield from k.walk()

    def text(self) -> str:
        if self.tag in ("script", "style", "button", "svg") or _SKIP_CLASS & set(self.classes):
            return ""
        if self.tag == "br":
            return "\n"
        inner = "".join(k if isinstance(k, str) else k.text() for k in self.kids)
        # Анотація в підписі — окремий div: на сайті це окремий рядок.
        return inner.rstrip() + "\n" if self.tag == "div" and "symbol" not in self.classes \
            and inner.strip().startswith("@") else inner


class _Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = _Node("root")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = _Node(tag, attrs)
        self.stack[-1].kids.append(node)
        if tag not in _VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].kids.append(_Node(tag, attrs))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].kids.append(data)


def _flat(node) -> str:
    return _GAP.sub(" ", node.text() if isinstance(node, _Node) else node).strip()


def _inline(node) -> str:
    """Рядок тексту: код — у зворотних лапках, решта — без розмітки."""
    if isinstance(node, str):
        return _GAP.sub(" ", node)
    if node.tag in ("script", "style", "button", "svg") or _SKIP_CLASS & set(node.classes):
        return ""
    if node.tag == "br":
        return "\n"
    inner = "".join(_inline(k) for k in node.kids)
    return f"`{inner.strip()}`" if node.tag == "code" and inner.strip() else inner


def _rows(node) -> list[str]:
    out = []
    for row in node.walk():
        if "table-row" not in row.classes:
            continue
        cells = [k for k in row.kids if isinstance(k, _Node)]
        while len(cells) == 1 and len([k for k in cells[0].kids if isinstance(k, _Node)]) >= 1 \
                and not {"title"} & set(cells[0].classes):
            cells = [k for k in cells[0].kids if isinstance(k, _Node)]
        texts = [t for t in (_GAP.sub(" ", _inline(c)).strip() for c in cells) if t]
        if texts:
            out.append("- " + ": ".join(texts))
    return out


def _render(node, out: list) -> None:
    """Дерево опису → рядки: ("sym", підпис) збираються в один блок коду."""
    if isinstance(node, str):
        if node.strip():
            out.append(("txt", _GAP.sub(" ", node).strip()))
        return
    cls = set(node.classes)
    if node.tag in ("script", "style", "button", "svg") or cls & _SKIP_CLASS:
        return
    if "symbol" in cls:
        out.append(("sym", re.sub(r"[ \t]+\n", "\n", node.text().replace("\xa0", " ")).strip()))
    elif "kdoc-tag" in cls:
        head = next((_flat(k) for k in node.kids if isinstance(k, _Node) and k.tag == "h4"), "")
        rest = "".join(_inline(k) for k in node.kids
                       if not (isinstance(k, _Node) and k.tag == "h4")).strip()
        rest = _GAP.sub(" ", rest)
        out.append(("txt", f"{head}: {rest}" if head else rest))
    elif node.tag in ("h1", "h2", "h3", "h4", "h5"):
        if _flat(node):
            out.append(("txt", _flat(node).rstrip(":") + ":"))
    elif node.tag == "pre":
        code = [ln.rstrip() for ln in node.text().replace("\xa0", " ").split("\n")
                if not re.match(r"\s*//\s*sample(Start|End)\s*$", ln)]
        out.append(("txt", "```kotlin\n" + "\n".join(code).strip("\n") + "\n```"))
    elif "table" in cls:
        rows = _rows(node)
        if rows:
            out.append(("txt", "\n".join(rows)))
    elif node.tag in ("ul", "ol"):
        rows = ["- " + _GAP.sub(" ", _inline(k)).strip() for k in node.kids
                if isinstance(k, _Node) and k.tag == "li"]
        out.append(("txt", "\n".join(rows)))
    elif node.tag == "p" or "paragraph" in cls:
        text = _inline(node).strip()
        if text:
            out.append(("txt", text))
    elif node.tag == "table":
        rows = [" | ".join(_GAP.sub(" ", _inline(c)).strip() for c in r.kids if isinstance(c, _Node))
                for r in node.walk() if r.tag == "tr"]
        out.append(("txt", "\n".join(rows)))
    else:
        for k in node.kids:
            _render(k, out)


def _join(parts: list) -> str:
    out, syms = [], []
    for kind, text in parts + [("end", "")]:
        if kind == "sym":
            if text and text not in syms:
                syms.append(text)
            continue
        if syms:
            out.append("```kotlin\n" + "\n".join(syms) + "\n```")
            syms = []
        if text:
            out.append(text)
    return "\n\n".join(out)


_PLATFORM = {"common": "Common", "jvm": "JVM", "js": "JS", "native": "Native",
             "wasm-js": "Wasm-JS", "wasm-wasi": "Wasm-WASI"}


def _cover(node) -> str:
    """Опис сторінки: однакові тексти платформ — раз, відмінні — під назвою платформи."""
    blocks = [n for n in node.walk() if "sourceset-dependent-content" in n.classes]
    if not blocks:
        parts: list = []
        _render(node, parts)
        return _join(parts)
    out, bare = [], set()
    for b in blocks:
        parts = []
        _render(b, parts)
        text = _join(parts)
        # `expect`/`actual` — єдина різниця між платформами в більшості оголошень.
        # Так само різняться «Since Kotlin» і переліки спадкоємців: повтору опису вони не варті.
        key = re.sub(r"\b(?:expect|actual) |^Since Kotlin: .*$|^Inheritors:$|^- .*$", "", text, flags=re.M)
        key = re.sub(r"\s+", " ", key)
        if not text or key in bare:
            continue
        bare.add(key)
        name = (b.attrs.get("data-togglable") or "").split("/")[-1]
        out.append(f"{_PLATFORM.get(name, name)}:\n\n{text}" if out and name else text)
    return "\n\n".join(out)


def _members(node) -> list[str]:
    """Перелік членів класу чи пакета самими іменами, за видами."""
    out = []
    for section in node.walk():
        kinds = (section.attrs.get("data-togglable") or "").split(",")
        if section.tag != "div" or not kinds[0].isupper():
            continue
        head = next((_flat(k) for k in section.kids if isinstance(k, _Node) and k.tag == "h2"), "")
        names: list = []
        for row in section.walk():
            if "main-subrow" not in row.classes:
                continue
            link = next((a for a in row.walk() if a.tag == "a" and _flat(a)), None)
            name = _flat(link) if link else ""
            if name and name not in names:
                names.append(name)
        if head and names:
            if kinds[0].startswith("EXTENSION"):
                head = f"Extension {head[0].lower()}{head[1:]}".replace("Extension extension", "Extension")
            out.append(f"{head}: " + ", ".join(f"`{n}`" for n in names))
    return out


def page(html: str, url: str) -> tuple[str, str, str]:
    """(модуль, повне ім'я, тіло) сторінки Dokka."""
    start = html.find('<div class="main-content"')
    if start < 0:
        raise SystemExit(f"{url}: немає блоку main-content — це не сторінка Dokka.")
    stop = html.find('<div class="feedback-wrapper"', start)
    tree = _Tree()
    tree.feed(html[start:stop if stop > 0 else len(html)])
    main = tree.root.kids[0]
    crumbs = next((n for n in main.walk() if "breadcrumbs" in n.classes), None)
    chain = [_flat(k) for k in crumbs.kids if isinstance(k, _Node) and "delimiter" not in k.classes] \
        if crumbs else []
    h1 = next((n for n in main.walk() if n.tag == "h1"), None)
    if not chain:
        chain = [_flat(h1)] if h1 else []
    if not chain or not chain[-1]:
        raise SystemExit(f"{url}: немає назви — документ не записую.")
    module, path = (chain[0], chain[1:]) if len(chain) > 1 else (chain[0], [])
    kind = main.attrs.get("data-page-type", "")
    body = []
    tabs = []
    for k in main.kids:
        if not isinstance(k, _Node):
            continue
        cls = set(k.classes)
        if "breadcrumbs" in cls:
            continue
        if "tabbedcontent" in cls or kind in ("package", "module", "multimodule") and "cover" not in cls \
                and "platform-hinted" not in cls:
            tabs.append(k)
        elif "cover" in cls:
            inner = _Node("div")
            inner.kids = [x for x in k.kids if not (isinstance(x, _Node) and x.tag == "h1")]
            body.append(_cover(inner))
        else:
            body.append(_cover(k))
    for t in tabs:
        body.append("\n\n".join(_members(t)))
    short = ".".join(path[1:]) if len(path) > 1 else ".".join(path) or module
    text = "\n\n".join(b for b in body if b.strip())
    return module, ".".join(path) or module, f"## {short}\n\n{text}" if text else ""


@register("dokka-html")
def dokka_html(source: dict, ctx) -> list[Item]:
    exclude = [re.compile(r) for r in source.get("exclude") or ()]
    base = source["url"].rsplit("/", 1)[0] + "/"
    items, names = [], set()
    for loc in _LOC.findall(ctx.text(source["url"])):
        if not loc.startswith(base) or loc == base or not ctx.allowed(loc) \
                or any(r.search(loc) for r in exclude):
            continue
        # `-list/` і `list.html` — різні оголошення (List і list): велика літера в Dokka —
        # риска перед малою, і в імені файла її треба зберегти.
        tail = re.sub(r"(^|/)-", r"\1cap-", loc[len(base):].removesuffix(".html").removesuffix("index"))
        name = _markup.slug(tail.replace("--", "-cap-"))
        if name in names:
            n = 2
            while f"{name}-{n}" in names:
                n += 1
            name = f"{name}-{n}"
        names.add(name)

        def make(loc=loc):
            module, full, body = page(ctx.text(loc, gzip=True), loc)
            if not body:
                raise SystemExit(f"{loc}: порожнє оголошення — документ не записую.")
            title = f"{full} ({source.get('label') or module})" if full != module else full
            return _markup.document(title, loc, ctx.stamp, _markup.tidy(body, strip=False),
                                    source.get("version", ""))

        items.append(Item(id=f"{source['id']}/{name}", file=f"{source['id']}--{name}.txt", make=make))
    if not items:
        raise SystemExit(f"{source['url']}: жодної сторінки довідника.")
    return items
