"""Читачі документації у форматі Writerside (JetBrains): kotlinlang.org та бібліотеки kotlinx.

`ghdocs-history-writerside` — те саме, що `ghdocs-history` (усі поля ті самі), але кожен файл
                 перед розбором очищається від розмітки сайту. Поле `vars` — шлях файла змінних
                 (`docs/v.list`): `%kotlinVersion%` стає номером із того самого знімка. Поле
                 `version_var` — ім'я змінної, чиє значення — сам тег (`coroutinesVersion`):
                 у репозиторії kotlinx.coroutines файла змінних немає, його додає сайт.
`writerside-llms` — чинний сайт: `url` — llms.txt, посилання в ньому ведуть на текстові двійники
                 сторінок (`…/docs/_llms/properties.txt`). Документом стає двійник, а адресою в
                 шапці — сторінка для людей (`…/docs/properties.html`). `version`, `label` — як в
                 інших читачів.

Навіщо. Сторінка Writerside тримає назву в коментарі `[//]: # (title: Properties)`, а не в
заголовку; виноски, вкладки й приклади несуть атрибути окремим рядком (`{style="tip"}`,
`{kotlin-runnable="true"}`), номери версій стоять змінними. Без очищення назвою документа ставало
ім'я файла, а вкладки «Kotlin» і «Groovy» зливалися у два безіменні блоки коду. До 2021 року той
самий сайт жив на Jekyll/kramdown: там `*val*{: .keyword }` і обгортки `<div class="sample">`.

Чому окремий модуль: `ghdocs-history` спільний для десятків зібраних примірників, а правка
спільного читача — ризик зсуву в готовій роботі. Тут він викликається як є, лише з контекстом, що
віддає йому вже очищений текст.
"""

import re
from html import unescape
from urllib.parse import urlsplit

from engine.readers import Item, _markup, register
from engine.readers.ghhistory import ghdocs_history

_TITLE = re.compile(r"^\[//\]: # \(title: (.*)\)\s*$", re.M)
_REMARK = re.compile(r"^\[//\]: #.*$", re.M)
_ATTR_LINE = re.compile(r"^[ \t>]*\{:?[ \t]*(?:[\w.#-]+[ \t]*(?:=[ \t]*(?:\"[^\"]*\"|'[^']*'|[\w.-]+))?[ \t]*)+\}[ \t]*$")
_KRAMDOWN = re.compile(r"\{:[^}\n]*\}")
_HEAD_ATTR = re.compile(r"^(#{1,6} .*?)[ \t]*\{[\w-]+=[^}\n]*\}[ \t]*$")
_INLINE_ATTR = re.compile(r"(?<=[)`\]])\{[\w-]+=\"[^}\n]*\"\}")
_SAMPLE = re.compile(r"^\s*//\s*sample(?:Start|End)\s*$")
_VAR = re.compile(r"%(\w+)%")
_VAR_DEF = re.compile(r"<var\s+name=\"([^\"]+)\"\s+value=\"([^\"]*)\"")
_OPEN = re.compile(r"^\s*<(tab|def|chapter|procedure|step)\b([^>]*)>\s*$")
_TITLED = re.compile(r"\btitle=\"([^\"]*)\"")
_DROP = re.compile(r"^\s*</?(?:tabs|tab|deflist|def|chapter|procedure|step|snippet|include|list|web-summary|"
                   r"primary-label|secondary-label|show-structure|video|tldr|div|note|tip|warning)\b[^>]*>\s*$")
_BLOCK = re.compile(r"^\s*<code-block\b([^>]*)>(.*)$")
_LANG = re.compile(r"\blang=\"([^\"]*)\"")
_FENCE = re.compile(r"^([ \t>]*)(`{3,}|~{3,})[ \t]*([\w+#-]*)")
_SUMMARY = re.compile(r"<web-summary>.*?</web-summary>|<show-structure[^>]*/>", re.S)
_LLMS = re.compile(r"\((https://[^\s)]+/_llms/([^\s)/]+)\.txt)\)")


def clean(text: str, variables: dict) -> str:
    """Сторінка Writerside (чи старого Jekyll) → звичайний markdown."""
    text = text.replace("\r\n", "\n")
    m = _TITLE.search(text)
    if m:
        text = f"# {m.group(1).strip()}\n" + text[:m.start()] + text[m.end():]
    text = _SUMMARY.sub("", _REMARK.sub("", text))
    text = _VAR.sub(lambda v: variables.get(v.group(1), v.group(0)), text)
    out, fence = [], ""
    for ln in text.split("\n"):
        if fence:
            if fence == "</code-block>" and fence in ln:
                before = ln.split(fence, 1)[0]
                if before.strip():
                    out.append(unescape(before))
                out.append("```")
                fence = ""
            elif fence != "</code-block>" and ln.strip(" \t>").startswith(fence):
                out.append("```")
                fence = ""
            elif not _SAMPLE.match(ln):
                out.append(unescape(ln) if fence == "</code-block>" else ln)
            continue
        m = _FENCE.match(ln)
        if m:
            out.append("```" + m.group(3).lower())
            fence = m.group(2)[:3]
            continue
        m = _BLOCK.match(ln)
        if m:
            lang = _LANG.search(m.group(1))
            out += ["", "```" + (lang.group(1).lower() if lang else "")]
            rest = m.group(2)
            fence = "</code-block>"
            if fence in rest:
                out += [unescape(rest.split(fence, 1)[0]), "```"]
                fence = ""
            elif rest.strip():
                out.append(unescape(rest))
            continue
        if _ATTR_LINE.match(ln):
            continue
        m = _OPEN.match(ln)
        if m:
            t = _TITLED.search(m.group(2))
            if t:
                out += ["", f"{unescape(t.group(1))}:", ""]
            continue
        if _DROP.match(ln):
            continue
        ln = _HEAD_ATTR.sub(r"\1", _KRAMDOWN.sub("", ln))
        out.append(_INLINE_ATTR.sub("", ln))
    if fence:
        out.append("```")
    return "\n".join(out)


class _Clean:
    """Контекст, що віддає сторінки вже очищеними, а решту — як є."""

    def __init__(self, ctx, where: str, tag_var: str = ""):
        self._ctx, self._where, self._vars, self._tag_var = ctx, where, {}, tag_var

    def __getattr__(self, name):
        return getattr(self._ctx, name)

    def _variables(self, base: str) -> dict:
        if base not in self._vars:
            self._vars[base] = {}
            url = f"{base}/{self._where}"
            if self._where and self._ctx.allowed(url):
                self._vars[base] = dict(_VAR_DEF.findall(self._ctx.text(url)))
        return self._vars[base]

    def text(self, url: str, *args, **kw) -> str:
        raw = self._ctx.text(url, *args, **kw)
        parts = urlsplit(url)
        if parts.netloc != "raw.githubusercontent.com" or not parts.path.endswith(".md"):
            return raw
        # Змінні шукаються лише там, де вони є: знімки до 2021 року файла v.list не мають.
        values = {}
        if self._where and _VAR.search(raw) and "/docs/topics/" in parts.path:
            values = self._variables(
                f"https://{parts.netloc}" + "/".join(parts.path.split("/")[:4]))
        if self._tag_var:
            values = {**values, self._tag_var: parts.path.split("/")[3].removeprefix("v")}
        return clean(raw, values)


@register("ghdocs-history-writerside")
def ghdocs_history_writerside(source: dict, ctx) -> list[Item]:
    return ghdocs_history(source, _Clean(ctx, str(source.get("vars") or ""),
                                         str(source.get("version_var") or "")))


@register("writerside-llms")
def writerside_llms(source: dict, ctx) -> list[Item]:
    pages: dict = {}
    for url, name in _LLMS.findall(ctx.text(source["url"])):
        if ctx.allowed(url) and any(url.startswith(w) for w in source.get("within") or ()):
            pages.setdefault(name, url)
    if not pages:
        raise SystemExit(f"{source['url']}: жодної дозволеної сторінки _llms — розмітка "
                         f"змінилася або `within` не той.")
    items = []
    for name, url in pages.items():
        def make(url=url, name=name):
            text = ctx.text(url)
            _markup.refuse_html(text, url)
            text = clean(text, {}).lstrip()
            head, _, rest = text.partition("\n")
            if not head.startswith("# "):
                raise SystemExit(f"{url}: немає назви в першому рядку — документ не записую.")
            cite = url.replace("/_llms/", "/")[:-4] + ".html"
            body = _markup.markdown_body(rest)
            _markup.require(head[2:], body, url, 40)
            return _markup.document(head[2:].strip(), cite, ctx.stamp, body,
                                    source.get("version", ""))

        slug = _markup.slug(name)
        items.append(Item(id=f"{source['id']}/{slug}", file=f"{source['id']}--{slug}.txt",
                          make=make))
    return items
