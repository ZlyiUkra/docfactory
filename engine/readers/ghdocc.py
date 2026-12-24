"""Читач документації у форматі DocC (документація мови Swift, її пакетів і swift.org) з багатьох тегів.

`ghdocs-history-docc` — те саме, що `ghdocs-history` (усі його поля), плюс перед розбором сторінка `.md` проходить
                        заміни, а сторінка `.rst` — розбір старих видань книги (див. `_tsplrst`):
                        - посилання `<doc:Closures#Trailing-Closures>` стає словами «Trailing Closures»,
                          а «``Trait/tags(_:)``» — звичайним кодом «`Trait.tags(_:)`»;
                        - директиви сторінки (`@Metadata { … }`, `@PageImage`, `@Comment { … }`) зникають,
                          обгортки (`@Row`, `@Column`, `@Tab("macOS") { … }`) — теж, а їхній вміст лишається;
                        - заповнювачі редактора Xcode `<#condition#>` стають словом «condition»;
                        - `[`Sequence`][]` і визначення адрес під текстом — самою назвою.
                        Необов'язкове поле `root` — тека, чиє дерево читається замість дерева всього
                        репозиторію (swiftlang/swift завеликий, GitHub обрізав би перелік); решта полів,
                        як і без нього, пише шляхи від кореня репозиторію.
`ghdocs-history-swiftorg` — те саме для сайту swift.org, який збирає Jekyll: крім замін вище, розкриваються
                        вставки `{% include_relative _x.md %}`, а решта тегів Liquid і kramdown зникає.

Навіщо. Сторінки DocC читає не людина, а компілятор документації: без замін у корпусі лишалися б
«<doc:Statements#Break-Statement>», які розбирач markdown вважає тегом HTML і викидає разом зі словами, і речення
«discussed in and below» нічого не каже.

Чому окремий модуль, а не поле в `ghdocs-history`: примірники з тим читачем зібрані й звірені. Розбір той самий —
його й викликано; заміни робить обгортка контексту, через яку читач бере текст сторінки.
"""

import json
import re
from urllib.parse import quote, unquote

from engine.readers import _tsplrst, register
from engine.readers.ghhistory import ghdocs_history

_RAW = re.compile(r"^https://raw\.githubusercontent\.com/[^/]+/[^/]+/[^/]+/.+\.(md|rst)$")
_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
_DOC_LINK = re.compile(r"<doc:(?:/?[^<>#\s]*/)?([^<>#/\s]*)(?:#([^<>\s]+))?>")
_DOC_MD_LINK = re.compile(r"\[([^\]]+)\]\(doc:[^)]*\)")
_SYMBOL = re.compile(r"(?<!`)``([^`\n]+)``(?!`)")
_REF_LINK = re.compile(r"\[([^\[\]]+)\]\[[^\[\]]*\]")
_REF_DEF = re.compile(r"^\s{0,3}\[[^\[\]^][^\[\]]*\]:\s*\S+.*$")
_PLACEHOLDER = re.compile(r"<#(.*?)#>")
_DIRECTIVE = re.compile(r"^\s*@([A-Z]\w*)\s*(\([^{}]*\))?\s*(\{)?\s*(.*)$")
_DROP = {"Metadata", "Comment", "PageImage", "Image", "Video", "Options", "TitleHeading", "DisplayName",
         "PageColor", "CallToAction", "Available", "SupportedLanguage", "TechnologyRoot", "Redirected",
         "DocumentationExtension", "AutomaticSeeAlso", "AutomaticTitleHeading", "TopicsVisualStyle", "Snippet"}
_UNWRAP = {"Row", "Column", "TabNavigator", "Tab", "Links", "Small", "DeprecationSummary"}
_HASH = re.compile(r"(\))-[0-9a-z]{4,6}$")


def _symbol(m: re.Match) -> str:
    """«``Trait/tags(_:)-505n9``» → «`Trait.tags(_:)`». Оператор «/» імені не ділить."""
    name = _HASH.sub(r"\1", m[1].strip())
    return "`" + re.sub(r"(?<=[\w)>])/(?=[\w`])", ".", name) + "`"


def _doc(m: re.Match) -> str:
    name = unquote(m[2] or m[1])
    return re.sub(r"(?<=\w)-(?=\w)", " ", name) if m[2] else re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", name)


def docc(text: str) -> str:
    """Сторінка DocC → звичайний markdown."""
    out: list[str] = []
    fence = ""
    skip = 0          # глибина дужок у директиві, що викидається з вмістом
    wraps: list[int] = []   # відступи розкритих обгорток: їхні «}» теж службові
    for line in text.replace("\r\n", "\n").split("\n"):
        f = _FENCE.match(line)
        if fence:
            if f and f[1].startswith(fence):
                fence = ""
            out.append(_PLACEHOLDER.sub(r"\1", line))
            continue
        if skip:
            skip += line.count("{") - line.count("}")
            continue
        if f:
            fence = f[1]
            out.append(line)
            continue
        d = _DIRECTIVE.match(line)
        if d and (d[1] in _DROP or d[1] in _UNWRAP):
            if d[1] in _DROP:
                skip = max(0, line.count("{") - line.count("}")) if d[3] else 0
                continue
            label = re.search(r'"([^"]*)"', d[2] or "") if d[1] == "Tab" else None
            if label:
                out += ["", f"{label[1]}:", ""]
            rest = d[4]
            if d[1] == "DeprecationSummary":
                rest = f"Deprecated. {rest}"
            if d[3] and rest.rstrip().endswith("}"):
                rest = rest.rstrip()[:-1]
            elif d[3]:
                wraps.append(len(line) - len(line.lstrip()))
            if rest.strip():
                out.append(rest.strip())
            continue
        if wraps and line.strip() == "}":
            wraps.pop()
            continue
        if wraps:
            # Вміст обгортки стоїть з відступом: чотири пробіли markdown читав би як код.
            line = re.sub(rf"^ {{0,{2 * len(wraps)}}}", "", line)
        if _REF_DEF.match(line):
            continue
        line = _PLACEHOLDER.sub(r"\1", line)
        line = _DOC_LINK.sub(_doc, _DOC_MD_LINK.sub(r"\1", line))
        out.append(_REF_LINK.sub(r"\1", _SYMBOL.sub(_symbol, line)))
    # «> *a* → *b* \» — розрив рядка правил граматики: сам рядок уже окремий
    return re.sub(r"[ \t]*\\$", "", "\n".join(out), flags=re.M) if "\\\n" in text and "→" in text else "\n".join(out)


_LIQUID_COMMENT = re.compile(r"(?:<!--\s*)?\{%-?\s*comment\s*-?%\}.*?\{%-?\s*endcomment\s*-?%\}(?:\s*-->)?", re.S)
_CAPTURE = re.compile(r"\{%-?\s*capture\b.*?\{%-?\s*endcapture\s*-?%\}", re.S)
_INCLUDE = re.compile(r"\{%-?\s*include_relative\s+([\w./-]+)[^%]*%\}")
_POST = re.compile(r"\{%-?\s*post_url\s+(?:\d+-\d+-\d+-)?([\w.-]+)\s*-?%\}")
_LIQUID = re.compile(r"\{%.*?%\}|\{\{.*?\}\}", re.S)
_KRAMDOWN = re.compile(r"[ \t]*\{::?[^{}\n]*\}")
_STYLE = re.compile(r"<(style|script)\b.*?</\1>", re.S | re.I)


class _DocC:
    """Обгортка контексту: сторінки `.md` і `.rst` віддає вже зведеними до markdown, решту — як є."""

    def __init__(self, ctx, jekyll: bool = False, root: str = ""):
        self._ctx, self._jekyll, self._root = ctx, jekyll, root.strip("/")

    def __getattr__(self, name):
        return getattr(self._ctx, name)

    def _site(self, text: str, url: str, depth: int = 0) -> str:
        def include(m):
            target = f"{url.rsplit('/', 1)[0]}/{quote(m[1])}"
            code, data = self._ctx.fetch(target) if depth < 3 and self._ctx.allowed(target) else ("", b"")
            if code != "200":
                return ""
            inner = re.sub(r"\A---\n.*?\n---\n", "", data.decode("utf-8", errors="replace"), flags=re.S)
            return self._site(inner, target, depth + 1)

        text = _STYLE.sub("", _CAPTURE.sub("", _LIQUID_COMMENT.sub("", text.replace("\r\n", "\n"))))
        return _KRAMDOWN.sub("", _LIQUID.sub("", _POST.sub(r"/blog/\1/", _INCLUDE.sub(include, text))))

    def text(self, url: str, gzip: bool = False, accept: str = "") -> str:
        if self._root and url.startswith("https://api.github.com/") and "/git/trees/" in url:
            head, _, query = url.partition("?")
            tree = json.loads(self._ctx.text(f"{head}:{quote(self._root)}?{query}", gzip, accept))
            for entry in tree.get("tree") or ():
                entry["path"] = f"{self._root}/{entry['path']}"
            return json.dumps(tree)
        text = self._ctx.text(url, gzip, accept)
        m = _RAW.match(url)
        if not m:
            return text
        if m[1] == "rst":
            return _tsplrst.to_markdown(text)
        return docc(self._site(text, url) if self._jekyll else text)


@register("ghdocs-history-docc")
def ghdocs_history_docc(source: dict, ctx) -> list:
    return ghdocs_history(source, _DocC(ctx, root=source.get("root") or ""))


@register("ghdocs-history-swiftorg")
def ghdocs_history_swiftorg(source: dict, ctx) -> list:
    return ghdocs_history(source, _DocC(ctx, jekyll=True))
