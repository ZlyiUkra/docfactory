"""Читач документації CUDA Toolkit на docs.nvidia.com: повний набір посібників кожної лінії.

`cuda-docs` — `url` — тека архіву документації з `{version}` на місці номера
              (`https://docs.nvidia.com/cuda/archive/{version}/`); `lines` — об'єкт «номер теки →
              спосіб»: `zip` — набір узято одним файлом `CUDA_<номер>_docs.zip`, `html` — файла
              немає, і сторінки знаходить обхід посилань від `index.html` у межах теки версії.
              Необов'язкові: `exclude` — вирази шляхів усередині набору, що не беруться;
              `only` — вирази шляхів, поза якими нічого не береться; `split_chars` — від
              якого розміру тіла сторінка ділиться на глави (типово 60 000); `bases` — об'єкт
              «номер → тека» для версій, що лежать не в архіві (найновіша — у корені
              `https://docs.nvidia.com/cuda/`); `version_prefix` — рядок перед номером у мітці
              версії («nsight-compute-»): Nsight, CUPTI і NVML мають власні номери; `name_prefix` —
              рядок перед іменем документа; `title_prefix` — рядок перед назвою;
              `unversioned` — `true` для сайту, що має лише чинну редакцію без номера: документи
              версії не несуть.

Навіщо. Набір — понад 60 посібників, і їхня розмітка тричі мінялася: до 11.x це DITA (`<article
id="contents">`, функції в `<dl class="description">`), далі посібники по одному переходили на
Sphinx (функції в `<dl class="cpp function">`), а довідник NPP і частина CUPTI — чистий Doxygen.
Спільні читачі не бачать у цих сторінках меж функцій: сторінка Runtime API — сімдесят функцій
одним суцільним текстом, і пошук за назвою функції не має на що стати. Тут кожна функція,
структура, макрос і перелік стає розділом із власною назвою.

Посібники здебільшого — одна сторінка на сотні тисяч символів (cuBLAS, PTX, Programming Guide до
13.0), тож велика сторінка ділиться на глави, і документ — глава. Однакова глава кількох версій —
один документ з усіма ними. Номери розділів («6.3.») з назв знімаються: вставлена глава зсуває їх у
всьому посібнику, і незмінений текст ставав би новою редакцією.
"""

import hashlib
import html as _html
import io
import re
import zipfile
import zlib
from urllib.parse import urldefrag, urljoin

from engine.readers import Item, _markup, register
from engine.readers.sphinxhtml import _ENDS, page_text

_SKIP = [re.compile(r"(^|/)(search|genindex|objects|annotated|classes|functions|globals)\w*\.html$"),
         re.compile(r"(^|/)(_static|_sources|_images|pdf|common|search)/")]
_TITLE = re.compile(r"<title>(.*?)</title>", re.S)
_HEAD = re.compile(r"<h([1-6])\b[^>]*>(.*?)</h\1>", re.S)
_HREF = re.compile(r'href="([^"]+)"')
# «6.3. Назва», «A.1.2. Назва»; рік чи версія на початку («11.2 Update») крапки перед пробілом не має.
_NUM = re.compile(r"^\s*(?:Chapter\s+\d+\.|(?:[A-Z]|\d+)(?:\.\d+)*\.)\s+(?=\S)")
_SPHINX = re.compile(r'class="(?:wy-body|headerlink|pre)|documentation_options|itemprop="articleBody"')
_ARTICLE = re.compile(r'<article\b[^>]*id="contents"[^>]*>', re.S)
_ARTICLE_END = re.compile(r'<hr\b[^>]*id="contents-end"|</article>')
_MEMBERS = re.compile(r'<(h[1-6])\b[^>]*fake_sectiontitle[^>]*>.*?</\1>|<dl class="members">.*?</dl>', re.S)
_DITA_FN = re.compile(r'<dt class="description">(.*?)</dt>', re.S)
_FN_NAME = re.compile(r"([A-Za-z_~][\w:~]*)\s*(?:\(|\[|$)")
_SMALL_HEAD = re.compile(r"<h6\b[^>]*>(.*?)</h6>", re.S)
_CPP_DT = re.compile(r'<dl class="(?:cpp|c|py) (function|struct|class|union|type|enum|macro|var|'
                     r'member|concept|enumerator|method|data|attribute)[^"]*">\s*<dt\b[^>]*>(.*?)</dt>', re.S)
_DESCNAME = re.compile(r'<span class="sig-name descname">(.*?)</span>\s*(?=<span class="(?:sig-paren|p|w)|<a|<br|$)', re.S)
_FIELD = re.compile(r'<dt class="field-(?:odd|even)">(.*?)</dt>', re.S)
_PARAM = re.compile(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", re.S)
_TAG = re.compile(r"<[^>]+>")
_DEEP = {"enumerator", "member", "var", "attribute"}


def _plain(text: str) -> str:
    return " ".join(_html.unescape(_TAG.sub("", text)).replace("\uf0c1", "").replace("¶", "").split())


def _renumber(page: str) -> str:
    """Заголовки без номерів розділів; рівень той самий."""
    return _HEAD.sub(lambda m: f"<h{m.group(1)}>{_html.escape(_NUM.sub('', _plain(m.group(2))))}</h{m.group(1)}>",
                     page)


def _entry(name: str, signature: str, level: int) -> str:
    return (f"<h{level}>{_html.escape(name)}</h{level}><pre class=\"language-cpp\">"
            f"{_html.escape(signature)}</pre>")


def _levels(page: str, rx: re.Pattern, make) -> str:
    """Підставляє замість кожного збігу `make(збіг, рівень)`, де рівень — на один глибший за
    останній справжній заголовок перед ним."""
    out, pos, level = [], 0, 2
    for m in rx.finditer(page):
        for h in _HEAD.finditer(page, pos, m.start()):
            level = int(h.group(1))
        out.append(page[pos:m.start()])
        out.append(make(m, min(level + 1, 6)))
        pos = m.end()
    out.append(page[pos:])
    return "".join(out)


def _dita(page: str) -> tuple[str, str]:
    start = _ARTICLE.search(page)
    if not start:
        return "", ""
    stop = _ARTICLE_END.search(page, start.end())
    part = page[start.end():stop.start() if stop else len(page)]
    part = _MEMBERS.sub("", part)
    part = _SMALL_HEAD.sub(lambda m: f"<p>{_plain(m.group(1)).rstrip(':')}:</p>", part)
    part = _renumber(part)

    def function(m, level):
        sig = _plain(m.group(1))
        name = _FN_NAME.search(sig.split("(")[0].split()[-1]) if sig.split("(")[0].split() else None
        return _entry(name.group(1) if name else sig[:80], sig, level)

    part = re.sub(r"<h[1-6]>(?:Functions|Defines|Typedefs|Enumerations|Variables)</h[1-6]>", "", part)
    part = _levels(part, _DITA_FN, function)
    part = re.sub(r'(<dl class="table-display-params">)(.*?)(</dl>)',
                  lambda m: "<ul>" + _PARAM.sub(lambda p: f"<li><code>{_plain(p.group(1))}</code> {p.group(2)}</li>",
                                                m.group(2)) + "</ul>", part, flags=re.S)
    return part, "dita"


def _sphinx(page: str) -> str:
    page = _renumber_sphinx(page)

    def declared(m, level):
        kind, sig = m.group(1), _plain(re.sub(r'<a class="headerlink".*?</a>', "", m.group(2)))
        names = [_plain(n) for n in _DESCNAME.findall(m.group(2))]
        if kind in _DEEP or not names or not names[0]:
            return f"<dl><dt><code>{_html.escape(sig)}</code></dt>"
        return "<dl>" + _entry(names[0], sig, level)

    page = _levels(page, _CPP_DT, declared)
    return _FIELD.sub(lambda m: f"<p>{_plain(m.group(1)).rstrip(':')}:</p>", page)


def _renumber_sphinx(page: str) -> str:
    return re.sub(r'(<h[1-6]\b[^>]*>)\s*(?:<span class="section-number">[^<]*</span>|(?:[A-Z]|\d+)(?:\.\d+)*\.\s)\s*',
                  r"\1", page)


def _guide(page: str) -> str:
    """Назва посібника з `<title>`: «NVRTC :: CUDA Toolkit Documentation», «1. Overview — cuBLAS 13.5
    documentation». Номер версії знімається, інакше кожна версія давала б іншу назву документа."""
    m = _TITLE.search(page)
    if not m:
        return ""
    parts = [p.strip() for p in re.split(r"\s+(?:::|—|\|)\s+", _plain(m.group(1))) if p.strip()]
    parts = [p for p in parts if not re.match(r"CUDA Toolkit (?:v?[\d.]+ )?Documentation", p)]
    name = re.sub(r"\s+v?\d[\w.]*(?:\s+documentation)?$|\s+documentation$", "", parts[-1]) if parts else ""
    return _NUM.sub("", name)


_MEMDECLS = re.compile(r'<table class="memberdecls">.*?</table>', re.S)
_MEMPROTO = re.compile(r'(?:<h2 class="memtitle">.*?</h2>\s*)?<div class="memitem">\s*<div class="memproto">(.*?)</div>', re.S)
_DOXY_DL = re.compile(r'<dl class="(params|section [\w-]+|\w+)"[^>]*>\s*<dt>(.*?)</dt>\s*<dd>', re.S)
_DOXY_PARAMS = re.compile(r'<table class="(?:params|fieldtable)">(.*?)</table>', re.S)
_ROW = re.compile(r"<tr\b[^>]*>(.*?)</tr>", re.S)
_CELL = re.compile(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", re.S)


def _doxygen(page: str) -> str:
    """Сторінка Doxygen: функції з блоків `memitem`, таблиця-перелік на початку викидається — вона
    повторює ті самі назви, і кожна функція стояла б у тексті двічі."""
    m = re.search(r'<div class="contents">(.*?)(?:<!-- contents -->|<hr\b[^>]*footer|</body>)', page, re.S)
    if not m:
        return ""
    part = _renumber(_MEMDECLS.sub("", m.group(1)))

    def member(m, level):
        sig = _plain(re.sub(r'<span class="mlabels?">.*?</span>', "", m.group(1), flags=re.S))
        name = _FN_NAME.search(sig.split("(")[0].split()[-1]) if sig.split("(")[0].split() else None
        return _entry(name.group(1) if name else sig[:80], sig, 3) + "<div>"

    def rows(m):
        cells = [[_plain(c) for c in _CELL.findall(row)] for row in _ROW.findall(m.group(1))]
        items = [f"<li><code>{_html.escape(c[-2])}</code> {_html.escape(c[-1])}</li>"
                 for c in cells if len(c) >= 2]
        return "<ul>" + "".join(items) + "</ul>"

    part = _DOXY_PARAMS.sub(rows, _levels(part, _MEMPROTO, member))
    return _DOXY_DL.sub(lambda d: f"<p>{_plain(d.group(2)).rstrip(':')}:</p><dl><dd>", part)


def _neat(body: str) -> str:
    """Пункти списку й рядки таблиці впритул один до одного, маркер — у рядку свого тексту."""
    body = re.sub(r"(?m)^(\|[^\n]*)\n\n(?=\|)", r"\1\n", body)
    body = re.sub(r"(?m)^- *\n\n(?=[^\s\-#`])", "- ", body)
    return re.sub(r"(?m)(^- [^\n]*)\n\n(?=- )", r"\1\n", body)


def _chapters(body: str, limit: int) -> list[tuple[str, str]]:
    """(назва глави або "", текст). Ділить по найвищому рівню, на якому заголовків хоча б два;
    глава, більша за межу, ділиться далі. Заголовки всередині блоків коду не рахуються."""
    if len(body) <= limit:
        return [("", body)]
    lines, fence, heads = body.split("\n"), False, []
    for n, line in enumerate(lines):
        if line.startswith("```"):
            fence = not fence
        elif not fence and (m := re.match(r"(#{2,6}) (.+)", line)):
            heads.append((n, len(m.group(1)), m.group(2).strip()))
    for level in range(2, 6):
        cut = [h for h in heads if h[1] == level]
        if len(cut) >= 2:
            break
    else:
        return [("", body)]
    out = []
    if (lead := "\n".join(lines[:cut[0][0]]).strip()):
        out.append(("", lead))
    for (n, _, name), nxt in zip(cut, cut[1:] + [(len(lines), 0, "")]):
        text = "\n".join(lines[n + 1:nxt[0]]).strip()
        for sub, piece in _chapters(text, limit):
            out.append((f"{name}: {sub}" if sub else name, piece))
    return out


def parse(page: str, url: str, limit: int) -> list[tuple[str, str, str]]:
    """Документи сторінки: (назва, глава або "", тіло)."""
    guide = _guide(page)
    if _ARTICLE.search(page):
        part, _ = _dita(page)
        first = _HEAD.search(part)
        title = _html.unescape(first.group(2)) if first else guide
        if first and url.rsplit("/", 1)[-1] != "index.html":
            part = part[first.end():]
        else:
            title = guide or title
        body = _markup.html_body(part)
    elif _SPHINX.search(page):
        try:
            title, body = page_text(_sphinx(page), url, [re.compile(r) for r in _ENDS])
        except SystemExit:
            return []
        # Посібник-сторінка має кілька <h1>, і перший — «Introduction»: він не назва всіх глав.
        title = guide if guide and url.endswith("/index.html") else _NUM.sub("", title)
    else:
        title = guide
        part = _doxygen(page)
        if not part and page.count("<h1") > 3:
            # Довідка `man`, переведена в HTML (nvidia-smi): заголовок розділу — кожен <h1>.
            part = page[max(page.find("<body"), 0):]
            part = _HEAD.sub(lambda m: f"<h{min(int(m.group(1)) + 1, 6)}>{m.group(2)}"
                                       f"</h{min(int(m.group(1)) + 1, 6)}>", part)
        body = _markup.html_body(part)
    if guide and guide.lower() not in title.lower() and title.lower() not in guide.lower():
        title = f"{guide}: {title}"
    if not body.strip():
        return []
    # Ділиться лише посібник-сторінка: сторінка групи функцій — один документ, функції в ній розділи.
    whole = not url.endswith("/index.html")
    return [(f"{title}: {name}" if name else title, name, text)
            for name, text in ([("", _neat(body))] if whole else _chapters(_neat(body), limit)) if text]


def _zip_pages(ctx, base: str, version: str, wanted):
    url = f"{base}CUDA_{version}_docs.zip"
    with zipfile.ZipFile(io.BytesIO(ctx.bytes(url))) as z:
        for path in z.namelist():
            if path.endswith(".html") and wanted(path):
                yield path, z.read(path).decode("utf-8", "replace")


def _site_pages(ctx, base: str, wanted):
    queue, seen = ["index.html"], {"index.html"}
    while queue:
        path = queue.pop(0)
        try:
            page = ctx.text(base + path)
        except (SystemExit, ValueError, OSError) as e:  # 404 чи редирект за межі білого списку
            if path == "index.html":
                raise
            print(f"  {base}{path}: {e} — сторінку пропускаю", flush=True)
            continue
        for href in _HREF.findall(page):
            link = urldefrag(urljoin(base + path, _html.unescape(href.strip())))[0].split("?", 1)[0]
            rel = link[len(base):] if link.startswith(base) else ""
            if rel.endswith(".html") and rel not in seen and wanted(rel) and ctx.allowed(link):
                seen.add(rel)
                queue.append(rel)
        yield path, page


@register("cuda-docs")
def cuda_docs(source: dict, ctx) -> list[Item]:
    template, lines = source.get("url", ""), source.get("lines") or {}
    if "{version}" not in template or not lines or set(lines.values()) - {"zip", "html"}:
        raise SystemExit(f"{source['id']}: читач cuda-docs потребує `url` з {{version}} і `lines` "
                         f"зі значеннями zip чи html.")
    exclude = _SKIP + [re.compile(r) for r in source.get("exclude") or ()]
    only = [re.compile(r) for r in source.get("only") or ()]
    limit = int(source.get("split_chars", 60000))
    bases = source.get("bases") or {}
    lead = f"{_markup.slug(source['name_prefix'])}-" if source.get("name_prefix") else ""
    tlead = source.get("title_prefix", "")

    def wanted(path: str) -> bool:
        return (not any(r.search(path) for r in exclude)
                and (path == "index.html" or not only or any(r.search(path) for r in only)))

    # Ключ документа → {хеш → [назва, стиснене тіло, адреса найновішої версії, версії]}.
    pages: dict[str, dict] = {}
    # Повний хеш → запис: одна сторінка буває на сайті за двома адресами (Runtime API лежить і в
    # `cuda-runtime-api/`, і в `cuda-runtime-api/cuda_runtime_api/`), і документ тоді один.
    known: dict[str, list] = {}
    for version, way in lines.items():
        base = bases.get(version) or template.replace("{version}", version)
        if not ctx.allowed(base):
            raise SystemExit(f"{source['id']}: адреса {base} поза білим списком.")
        label = source.get("version_prefix", "") + re.sub(r"_GA$", "", version)
        found = _zip_pages(ctx, base, version, wanted) if way == "zip" else _site_pages(ctx, base, wanted)
        count = 0
        for path, page in found:
            docs = parse(page, base + path, limit)
            # Коренева сторінка — перелік посібників; документ вона лише тоді, коли сама є посібником
            # (Nsight Systems 2020.1, довідка nvidia-smi).
            if path == "index.html" and sum(len(body) for *_, body in docs) < 5000:
                continue
            count += 1
            stem = _markup.slug(re.sub(r"/index$", "", path.rsplit(".", 1)[0]))[:90]
            for title, chapter, body in docs:
                # Глава — у ключі: інакше всі глави посібника ділили б один ключ розділу.
                key = f"{stem}-{_markup.slug(chapter)[:60]}" if chapter else stem
                title = title.removeprefix(": ")
                if tlead and not title.lower().startswith(tlead.lower()):
                    title = f"{tlead}: {title}" if title else tlead
                full = hashlib.sha1(f"{title}\n{body}".encode()).hexdigest()
                entry = known.get(full)
                if entry is None:
                    entry = known[full] = pages.setdefault(key, {}).setdefault(
                        full[:8], [title, zlib.compress(body.encode()), base + path, []])
                if not source.get("unversioned") and label not in entry[3]:
                    entry[3].append(label)
        print(f"  {version}: сторінок {count}, документів усього "
              f"{sum(len(r) for r in pages.values())}", flush=True)

    items = []
    for key, revisions in pages.items():
        for digest, (title, packed, url, vers) in revisions.items():
            def make(title=title, packed=packed, url=url, vers=vers):
                return _markup.document(title, url, ctx.stamp, zlib.decompress(packed).decode(),
                                        ", ".join(vers))

            name = f"{lead}{key}-{digest}"
            items.append(Item(id=f"{source['id']}/{name}",
                              file=f"{source['id']}--{name}.txt", make=make))
    return items
