"""Розбір старих видань книги The Swift Programming Language: `.rst` з власними директивами → markdown.

До Swift 5.6 книга лежала в репозиторії файлами reStructuredText, які збирала внутрішня система видавця.
Звичайний розбирач Sphinx її директив не знає, а найважливіше в книзі — саме вони:

- `.. testcode::` — приклад коду, записаний протоколом перевірки. Кожен рядок має позначку: «->» — код, який
  бачить читач; «<-» — вивід, у книзі це коментар «// Prints …»; «//» — коментар; «</» — коментар зі значенням;
  «>>», «<<», «!!», «!$», «xx», «/>» — службове для перевірки, читач його не бачив ніколи.
- `.. syntax-outline::` — загальний вигляд конструкції; `.. syntax-grammar::` — правила граматики.
- `.. assertion::` — прихований тест, `.. sourcefile::` — приклад, поділений на файли.

Тут кожне стає тим, що людина бачила на сторінці, а службове зникає. Посилання «:ref:`Closures_TrailingClosures`»
дістає слова назви розділу («Trailing Closures»): мітки книги складено саме з них.
"""

import re

_DIRECTIVE = re.compile(r"^(\s*)\.\.\s+([A-Za-z-]+)::\s*(.*)$")
_COMMENT = re.compile(r"^(\s*)\.\.(\s|$)")
_UNDERLINE = re.compile(r"^([=\-~+_^*#])\1{2,}\s*$")
_LEVEL = {"=": 1, "-": 2, "~": 3, "+": 4, "_": 4, "^": 4}
_CODE_MARK = re.compile(r"^(->|<-|//|</|/>|>>|<<|!!|!\$|!/|xx|\$|---|--)(?: |$)?")
_LITERAL = re.compile(r"``(.+?)``")
_ROLE_REF = re.compile(r":(?:ref|doc):`([^`<]*?)(?:\s*<[^>]*>)?`")
_ROLE = re.compile(r":[A-Za-z]+:`([^`]*)`")
_LINK = re.compile(r"`([^`<>]+?)\s*<([^`<>]*)>`_{1,2}")
_PLACEHOLDER = re.compile(r"<#(.*?)#>")


def _words(label: str) -> str:
    """«Closures_ClosureExpressionSyntax» → «Closure Expression Syntax»."""
    name = label.rsplit("_", 1)[-1]
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", name).strip()


def _inline(line: str) -> str:
    """Розмітка рядка: літерали, ролі, посилання, тире. Вміст літералів не чіпається."""
    kept: list[str] = []

    def keep(text: str) -> str:
        kept.append(text)
        return f"\0{len(kept) - 1}\0"

    line = _LITERAL.sub(lambda m: keep(f"`{m[1]}`"), line)
    line = _ROLE_REF.sub(lambda m: _words(m[1]), line)
    line = _ROLE.sub(lambda m: f"*{m[1]}*", line)
    line = _LINK.sub(lambda m: m[1], line)
    line = line.replace("---", "—").replace("\\ ", "")
    return re.sub(r"\0(\d+)\0", lambda m: kept[int(m[1])], line)


def _dedent(lines: list[str]) -> list[str]:
    pad = min((len(ln) - len(ln.lstrip()) for ln in lines if ln.strip()), default=0)
    out = [ln[pad:].rstrip() for ln in lines]
    while out and not out[0]:
        out.pop(0)
    while out and not out[-1]:
        out.pop()
    return out


def _testcode(lines: list[str]) -> list[str]:
    """Протокол перевірки → код, який бачив читач."""
    out: list[str] = []
    shown = True
    for line in _dedent(lines):
        m = _CODE_MARK.match(line)
        if m:
            mark, rest = m[1], line[m.end():]
            shown = mark in ("->", "<-", "//", "</", "---", "--")
            if mark in ("<-", "</"):
                out.append(f"// {rest}".rstrip() if mark == "</" else f"// Prints \"{rest}\"")
            elif mark == "//":
                out.append(f"// {rest}".rstrip())
            elif mark == "->":
                out.append(rest)
            elif shown:
                out.append("")
        elif not line.strip():
            if shown:
                out.append("")
        elif shown:
            out.append(line[3:] if line.startswith("   ") else line)
    text = _PLACEHOLDER.sub(r"\1", "\n".join(out))
    return re.sub(r"\n{3,}", "\n\n", text).strip("\n").split("\n") if text.strip() else []


def _grammar(lines: list[str]) -> list[str]:
    body = [ln for ln in _dedent(lines)]
    title = body.pop(0).rstrip(":") if body and "-->" not in body[0] else "Grammar"
    rules = [re.sub(r"(?<=\S)-OPT\b", "?", ln.replace("-->", "→").replace("``", "`").replace("\\", ""))
             for ln in body]
    return [f"{title}:", "", "```text", *_dedent([ln for ln in rules]), "```"]


def to_markdown(text: str) -> str:
    """Сторінка книги (`.rst`) → markdown."""
    lines = text.replace("\r\n", "\n").expandtabs(4).split("\n")
    out: list[str] = []
    i = 0

    def block(start: int, pad: int) -> int:
        """Кінець тіла директиви: перший непорожній рядок з відступом не більшим за її власний."""
        j = start
        while j < len(lines) and (not lines[j].strip() or len(lines[j]) - len(lines[j].lstrip()) > pad):
            j += 1
        return j

    while i < len(lines):
        line = lines[i]
        m = _DIRECTIVE.match(line)
        if m:
            pad, name, arg = len(m[1]), m[2].lower(), m[3].strip()
            end = block(i + 1, pad)
            body = lines[i + 1:end]
            while body and re.match(r"\s*:[\w-]+:", body[0]):
                body = body[1:]
            i = end
            if name in ("testcode", "sourcefile"):
                code = _testcode(body)
                if code:
                    out += ["", " " * pad + "```swift", *(" " * pad + c if c else "" for c in code),
                            " " * pad + "```", ""]
            elif name in ("syntax-outline", "code-block"):
                code = [_PLACEHOLDER.sub(r"\1", ln) for ln in _dedent(body)]
                if code:
                    lang = arg if name == "code-block" else "swift"
                    out += ["", f"```{lang}", *code, "```", ""]
            elif name == "syntax-grammar":
                out += ["", *_grammar(body), ""]
            elif name in ("note", "docnote", "important", "admonition", "tip", "warning"):
                title = arg if name == "admonition" and arg else ("Important" if name == "important" else "Note")
                inner = to_markdown("\n".join(_dedent(([] if name == "admonition" else [arg]) + body)))
                out += ["", f"{title}: {inner.strip()}", ""]
            continue
        if _COMMENT.match(line):
            i = block(i + 1, len(line) - len(line.lstrip()))
            continue
        if (i + 1 < len(lines) and line.strip() and _UNDERLINE.match(lines[i + 1])
                and not line.startswith((" ", "|"))):
            level = _LEVEL.get(lines[i + 1].strip()[0], 4)
            out += ["", f"{'#' * level} {_inline(line.strip())}", ""]
            i += 2
            continue
        if line.lstrip().startswith("| "):
            out.append(_inline(line.lstrip()[2:]) + "  ")
            i += 1
            continue
        if line.rstrip().endswith("::"):
            end = block(i + 1, len(line) - len(line.lstrip()))
            code = _dedent(lines[i + 1:end])
            out += [_inline(line.rstrip()[:-1])] + (["", "```", *code, "```", ""] if code else [])
            i = end
            continue
        out.append(_inline(line.rstrip()))
        i += 1
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"
