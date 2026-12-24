"""Читач довідника API Swift, записаного коментарями `///` у коді: розділ на кожен описаний публічний символ.

`ghcode-history-swift` — файли `.swift` і `.swift.gyb` з багатьох тегів одного репозиторію разом. Поля:
                         `url` — префікс дерев через API (…/repos/ВЛАСНИК/РЕПО/git/trees/), `tags` — об'єкт
                         «тег → версія» від найновішого, `root` — тека, чиє дерево читається (весь репозиторій
                         swiftlang/swift завеликий: GitHub обрізав би його дерево), `include` — вирази шляхів від
                         цієї теки; необов'язкові `exclude`, `name_prefix`, `title_prefix`.

Навіщо. Довідник стандартної бібліотеки Swift лежить на developer.apple.com сторінками, які малює JavaScript, і лише
для поточної версії. Його текст — ті самі коментарі над оголошеннями в коді `stdlib/public`, і в репозиторії вони є
для кожної версії мови.

Що береться з файла. Оголошення з коментарем `///` або `/** … */`, видиме користувачеві: `public` чи `open`, член
публічного протоколу, випадок публічного переліку, член `public extension`. Імена з підкресленням на початку —
внутрішні, хоч і публічні для компілятора, і не беруться. Розділ — повне ім'я символу, як його пише документація
Apple («Array.append(_:)», «Dictionary.init(uniqueKeysWithValues:)»), під ним оголошення без службових атрибутів і
текст коментаря. Заголовки всередині коментаря («Growing the Size of an Array») стають підрозділами.

Шаблони `.gyb`. Числові типи генеруються з одного файла: рядки «%» — команди шаблону, «${Self}» — ім'я типу. Рядки
команд викидаються, а «${Self}» стає іменем найуживанішого з типів (`Int`, `Double`), про що каже вступ документа.

Документ — неповторна пара «шлях, текст довідника»: правка самої реалізації нового документа не дає, і в його
версії лягають усі теги, де описи були саме такими. Адреса в шапці — файл на найновішому з цих тегів.
"""

import hashlib
import json
import re
from urllib.parse import quote, urlsplit

from engine.readers import Item, _markup, register
from engine.readers.ghdocc import docc

_TREES = re.compile(r"^/repos/([^/]+)/([^/]+)/git/trees/$")
_TYPE = re.compile(r"^[ \t]*(?:@[\w.]+(?:\([^)]*\))?\s+)*((?:(?:public|open|package|internal|fileprivate|private|final|"
                   r"indirect|distributed|nonisolated|unsafe|safe)\s+)*)"
                   r"(extension|struct|class|enum|protocol|actor)\s+([\w.`$]+)", re.M)
_MODIFIER = (r"(?:(?:public|open|static|class|final|mutating|nonmutating|override|required|convenience|lazy|weak|"
             r"unowned|dynamic|prefix|postfix|infix|indirect|distributed|consuming|borrowing|isolated|async|unsafe|"
             r"package|internal|fileprivate|private|nonisolated)(?:\([^)]*\))?\s+)*")
_DECL = re.compile(rf"^({_MODIFIER})(func|init|var|let|subscript|typealias|associatedtype|struct|class|enum|"
                   r"protocol|actor|case|macro|precedencegroup)\b(?:(?<=init)[?!])?")
_ATTR = re.compile(r"@[\w.]+")
_KEEP_ATTR = ("@available", "@discardableResult", "@MainActor", "@frozen", "@propertyWrapper", "@resultBuilder",
              "@dynamicMemberLookup", "@dynamicCallable", "@attached", "@freestanding", "@main", "@Sendable",
              "@globalActor", "@warn_unused_result", "@unchecked")
_DOC_SKIP = re.compile(r"@_documentation\(visibility:\s*(?:private|internal)\)|@_spi\(")
# Що підставити замість змінних шаблону: ім'я файла починається з ключа → {змінна: слово}. Перший збіг виграє.
# Список — шаблон, з якого виходять різні функції: він читається по разу на кожен набір. Логічне значення відповідає
# на умову «% if», а ключ `_owner` лишає з цього прочитання тільки розділи названого типу.
_GYB = [
    ("taskgroup", [
        {"TYPE": kind, "METHOD_NAME": method, "ARROW_RETURN_TYPE": arrow, "PARAMS": (
            f"name: String? = nil, executorPreference taskExecutor: (any TaskExecutor)? = nil, "
            f"priority: TaskPriority? = nil, operation: sending @escaping @isolated(any) () async "
            f"{'throws ' * ('Throwing' in kind)}-> {'Void' if 'Discarding' in kind else 'ChildTaskResult'}"),
         "IS_THROWING": "Throwing" in kind, "IS_DISCARDING": "Discarding" in kind,
         "IS_ADD_UNLESS_CANCELLED": bool(arrow), "IFDEF": False}
        for kind in ("TaskGroup", "ThrowingTaskGroup", "DiscardingTaskGroup", "ThrowingDiscardingTaskGroup")
        for method, arrow in (("addTask", ""), ("addTaskUnlessCancelled", "-> Bool "))]),
    ("task+immediate", [
        *({"METHOD_NAME": name, "FAILURE_TYPE": "Error", "THROWS": "throws ", "IS_DETACHED": name != "immediate",
           "GROUP_TYPE": "_"} for name in ("immediate", "immediateDetached")),
        *({"METHOD_NAME": name, "GROUP_TYPE": kind, "FAILURE_TYPE": "_", "_owner": kind, "ARROW_RETURN_TYPE": arrow,
           "IS_ADD_UNLESS_CANCELLED": bool(arrow), "THROWS": "throws " * ("Throwing" in kind),
           "RESULT_TYPE": "Void" if "Discarding" in kind else "ChildTaskResult"}
          for kind in ("TaskGroup", "ThrowingTaskGroup", "DiscardingTaskGroup", "ThrowingDiscardingTaskGroup")
          for name, arrow in (("addImmediateTask", ""), ("addImmediateTaskUnlessCancelled", "-> Bool ")))]),
    ("task+init", [
        {"METHOD_VARIANT": head, "FAILURE_TYPE": "Error", "ARROW_RETURN_TYPE": arrow, "PARAMS": (
            "name: String? = nil, executorPreference taskExecutor: (any TaskExecutor)? = nil, "
            "priority: TaskPriority? = nil, operation: sending @escaping @isolated(any) () async throws -> Success"),
         "IS_DEPRECATED": False, "IS_INIT": not arrow, "IS_DETACHED": bool(arrow), "IS_TOP_LEVEL_FUNC": False}
        for head, arrow in (("init", ""), ("static func detached", "-> Task<Success, Error> "))]),
    ("arrays", {"Self": "Array"}), ("collectionalgorithms", {"Self": "MutableCollection"}),
    ("existentialcollection", {"Self": "AnyCollection", "Kind": "Collection", "Traversal": ""}),
    ("filter", {"Self": "LazyFilterCollection"}), ("map", {"Self": "LazyMapCollection"}),
    ("lazycollection", {"Self": "LazyCollection", "TraversalCollection": "LazyCollectionProtocol"}),
    ("flatten", {"Collection": "FlattenCollection", "Index": "FlattenCollectionIndex"}),
    ("floatingpoint", {"Self": "Double"}), ("hashedcollections", {"Self": "Dictionary"}),
    ("indices", {"Self": "DefaultIndices"}), ("interval", {"Self": "HalfOpenInterval"}),
    ("range", {"Self": "Range"}), ("slice", {"Self": "Slice"}), ("stride", {"Self": "Strideable"}),
    ("unsaferawbufferpointer", {"Self": "UnsafeRawBufferPointer", "Mutable": ""}),
    ("unsafebufferpointer", {"Self": "UnsafeBufferPointer", "Mutable": ""}),
    ("unsaferawpointer", {"Self": "UnsafeRawPointer", "Mutable": ""}),
    ("unsafepointer", {"Self": "UnsafePointer", "a_Self": "UnsafePointer"}),
    ("atomicinteger", {"Self": "Int", "intType": "Int"}),
    ("simdvector", {"n": "4", "Self": "Int"}), ("simd", {"n": "4", "Self": "SIMD4"}),
    ("", {"Self": "Int", "OtherSelf": "UInt"}),
]
_GYB_OPEN = re.compile(r"^[ \t]*%[ \t]*(if|for|while|def|with|try)\b")
_GYB_NEXT = re.compile(r"^[ \t]*%[ \t]*(elif|else|except)\b")
_GYB_END = re.compile(r"^[ \t]*%[ \t]*end\b")


def _ungyb(text: str, words: dict) -> str:
    """Шаблон `.gyb` → звичайний код без виконання: з гілок «% if … % else» лишається перша (або та, на яку вказує
    логічне значення у `words`), тіло «% for» — один раз, рядки команд зникають, а замість змінних стають слова."""
    text = re.sub(r"^%\{.*?^\}%[ \t]*\n", "", text, flags=re.S | re.M)
    out: list[str] = []
    stack: list[list[bool]] = []   # [чи береться поточна гілка, чи вже була взята якась] кожної відкритої команди

    def truth(cond: str) -> bool:
        m = re.fullmatch(r"(not\s+)?(\w+)", cond.split("#")[0].strip().rstrip(":").strip())
        value = words.get(m[2]) if m else None
        return True if not isinstance(value, bool) else value != bool(m[1])

    lines, i = text.split("\n"), -1
    while (i := i + 1) < len(lines):
        line = lines[i]
        if d := re.match(r"^[ \t]*%([ \t]*)def\b", line):
            # Тіло функції Python теж стоїть у рядках «%», глибше за `def`, і власного «% end» не має.
            deeper = re.compile(rf"^[ \t]*%(?:{d[1]}[ \t]+\S|[ \t]*$)")
            while i + 1 < len(lines) and deeper.match(lines[i + 1]):
                i += 1
        elif _GYB_END.match(line):
            if stack:
                stack.pop()
        elif m := _GYB_NEXT.match(line):
            if stack:
                taken = not stack[-1][1] and (m[1] != "elif" or truth(line[m.end():]))
                stack[-1] = [taken, stack[-1][1] or taken]
        elif m := _GYB_OPEN.match(line):
            taken = m[1] != "if" or truth(line[m.end():])
            stack.append([taken, taken])
        elif re.match(r"^[ \t]*(?:%(?!%)|##)", line):
            continue
        elif all(s[0] for s in stack):
            out.append(line)

    def word(m: re.Match) -> str:
        name = m[1].strip()
        if "PARAMS" in name and "PARAMS" in words:
            return words["PARAMS"]
        return str(words.get(name, name if re.fullmatch(r"\w+", name) else ""))

    return re.sub(r"\$\{((?:[^{}\"]|\"[^\"\n]*\")*)\}", word, "\n".join(out))


def _mask(text: str) -> tuple[str, list[tuple[int, int, str]]]:
    """(текст тієї самої довжини, де коментарі й рядки — пробіли; описи: [початок, кінець, текст])."""
    out = list(text)
    docs: list[tuple[int, int, str]] = []
    i, n = 0, len(text)

    def blank(a: int, b: int) -> None:
        for k in range(a, min(b, n)):
            if out[k] != "\n":
                out[k] = " "

    while i < n:
        c = text[i]
        if c == "/" and text.startswith("//", i):
            end = text.find("\n", i)
            end = n if end < 0 else end
            line = text[i:end]
            if line.startswith("///") and not line.startswith("////"):
                body = line[3:]
                gap = text[docs[-1][1]:i] if docs else "x"
                if docs and docs[-1][2] is not None and not gap.strip() and gap.count("\n") == 1:
                    start, _, old = docs[-1]
                    docs[-1] = (start, end, f"{old}\n{body}")
                else:
                    docs.append((i, end, body))
            blank(i, end)
            i = end
        elif c == "/" and text.startswith("/*", i):
            depth, j = 1, i + 2
            while j < n and depth:
                if text.startswith("/*", j):
                    depth, j = depth + 1, j + 2
                elif text.startswith("*/", j):
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
            if text.startswith("/**", i) and text[i + 3:i + 4] != "/":
                body = re.sub(r"^[ \t]*\*(?: |$)", " ", text[i + 3:j - 2], flags=re.M)
                docs.append((i, j, body))
            blank(i, j)
            i = j
        elif c == '"' or (c == "#" and re.match(r'#+"', text[i:i + 8])):
            hashes = len(re.match(r"#*", text[i:])[0])
            q = '"""' if text.startswith('"""', i + hashes) else '"'
            j = i + hashes + len(q)
            close = q + "#" * hashes
            while j < n and not text.startswith(close, j):
                if q == '"' and text[j] == "\n":
                    break
                if text[j] == "\\" and not hashes:
                    if text.startswith("\\(", j):
                        depth, j = 1, j + 2
                        while j < n and depth and text[j] != "\n":
                            depth += {"(": 1, ")": -1}.get(text[j], 0)
                            j += 1
                        continue
                    j += 1
                j += 1
            j = min(n, j + len(close))
            blank(i, j)
            i = j
        else:
            i += 1
    return "".join(out), docs


def _scopes(code: str) -> list[tuple[int, int, str, str, str]]:
    """Блоки `{…}` файла: (початок, кінець, вид, ім'я типу, модифікатори); не тип — вид порожній."""
    found, stack, last = [], [], 0
    for m in re.finditer(r"[{}]", code):
        pos = m.start()
        if m[0] == "{":
            head = code[last:pos]
            kind = name = mods = ""
            types = list(_TYPE.finditer(head))
            if types:
                t = types[-1]
                tail = head[t.end():]
                if not re.search(r"^[ \t]*(?:@\w+\s+)*" + _MODIFIER + r"(?:func|init|var|let|subscript|case)\b",
                                 tail, re.M):
                    mods, kind, name = t[1], t[2], t[3].strip("`")
            stack.append((pos, kind, name, mods))
        elif stack:
            start, kind, name, mods = stack.pop()
            found.append((start, pos, kind, name, mods))
        last = pos + 1
    return sorted(found)


def _declaration(code: str, text: str, pos: int) -> tuple[str, list[str], str]:
    """(оголошення одним рядком без атрибутів і тіла, атрибути, пропущене) одразу після коментаря."""
    attrs, n, start = [], len(code), pos
    while True:
        m = re.compile(r"(?:\s|#(?:if|else|elseif|endif)\b[^\n]*)*").match(code, pos)
        pos = m.end()
        a = _ATTR.match(code, pos)
        if not a:
            break
        end = a.end()
        if code[end:end + 1] == "(":
            depth = 0
            while end < n:
                depth += {"(": 1, ")": -1}.get(code[end], 0)
                end += 1
                if not depth:
                    break
        attrs.append(" ".join(text[pos:end].split()))
        pos = end
    depth, end = 0, pos
    while end < n:
        c = code[end]
        if c in "([":
            depth += 1
        elif c in ")]":
            depth -= 1
            if depth < 0:
                break
        elif not depth:
            if c in "{}":
                break
            if c == "=" and code[end - 1] in " \n" and code[end + 1:end + 2] in (" ", "\n") and "func" not in code[pos:end]:
                if not re.match(r"\s*(?:public\s+|static\s+)*(?:typealias|associatedtype)\b", code[pos:end]):
                    break
            if c == "\n":
                rest = code[end:].lstrip()
                if (not re.match(r"(?:where\b|->|throws\b|rethrows\b|async\b|[,:&=.])", rest)
                        and code[pos:end].rstrip()[-1:] not in (",", ":", "&", "=", ">" if code[pos:end].rstrip().endswith("->") else ",")
                        and re.search(r"\w", re.sub(rf"^{_MODIFIER}", "", code[pos:end].strip() + " "))):
                    break
        end += 1
    # Коментар «//» посеред оголошення в одному рядку закрив би собою решту параметрів.
    shown = re.sub(r"//[^\n]*", lambda m: "" if code[pos + m.start()] == " " else m[0], text[pos:end])
    return " ".join(shown.split()), attrs, code[start:end]


def _params(sig: str) -> str:
    """«(_ x: Int, at i: Int = 0)» → «(_:at:)»."""
    depth = start = 0
    parts, inner = [], ""
    for k, c in enumerate(sig):
        if c in "([<{":
            depth += 1
            if depth == 1:
                start = k + 1
        elif c in ")]}" or (c == ">" and sig[k - 1] != "-"):
            depth -= 1
            if not depth:
                parts.append(sig[start:k])
                break
        elif c == "," and depth == 1:
            parts.append(sig[start:k])
            start = k + 1
    for p in parts:
        p = re.sub(r"^\s*(?:@\w+(?:\([^)]*\))?\s+)*", "", p)
        m = re.match(r"\s*(`?\w+`?)\s*(?:`?\w+`?\s*)?:", p)
        if m:
            inner += m[1].strip("`") + ":"
        elif p.strip():
            inner += "_:"
    return f"({inner})"


def _name(decl: str) -> tuple[str, str, str]:
    """(вид, ім'я з мітками параметрів, модифікатори); порожнє — оголошення не впізнано."""
    m = _DECL.match(decl)
    if not m:
        return "", "", ""
    mods, kind, rest = m[1], m[2], decl[m.end():].lstrip()
    if kind in ("init", "subscript"):
        rest = re.sub(r"^<[^()]*>\s*(?=\()", "", rest)
        labels = _params(rest) if rest.startswith("(") else "()"
        if kind == "subscript":
            # У subscript одне ім'я параметра — внутрішнє: «subscript(index: Int)» зветься «subscript(_:)».
            single = [bool(re.match(r"\s*`?\w+`?\s*:", p)) for p in re.split(r",(?![^(<\[]*[)>\]])", rest[1:])]
            names = labels[1:-1].split(":")[:-1]
            labels = "(" + "".join(f"{'_' if s else a}:" for a, s in zip(names, single + [False] * 9)) + ")"
        return kind, f"{kind}{labels}", mods
    if kind in ("func", "macro"):
        f = re.match(r"(`?[\w$]+`?|[^\s\w(]+)\s*(<.*?>\s*(?=\())?(?=\()", rest)
        if not f:
            return "", "", ""
        name = f[1].strip("`")
        labels = _params(rest[f.end():])
        # Оператори документація пише з «_:» на кожен операнд, хоч параметри й мають імена.
        if not re.match(r"[\w$]", name):
            labels = "(" + "_:" * labels.count(":") + ")"
        return kind, name + labels, mods
    f = re.match(r"`?([\w$]+)`?", rest)
    if not f:
        return "", "", ""
    name = f[1]
    if kind == "case" and rest[f.end():].startswith("("):
        name += _params(rest[f.end():])
    return kind, name, mods


def _fenced(text: str) -> str:
    """Приклади, позначені лише відступом у чотири пробіли, → блоки «```swift»: поза блоком розбирач
    markdown вважає «Array<Float>()» тегом HTML і губить тип. Абзац усередині пункту списку — не код."""
    out: list[str] = []
    lines, i, item, fence = text.split("\n"), 0, False, False
    while i < len(lines):
        line = lines[i]
        if re.match(r"\s*(```|~~~)", line):
            fence = not fence
        elif not fence and line.strip():
            if re.match(r"\s*([-*+]|\d+\.)\s", line):
                item = True
            elif not line.startswith(" "):
                item = False
            if not item and line.startswith("    ") and (not out or not out[-1].strip()):
                j = i
                while j < len(lines) and (not lines[j].strip() or lines[j].startswith("    ")):
                    j += 1
                block = lines[i:j]
                while block and not block[-1].strip():
                    block.pop()
                out += ["```swift", *(ln[4:] for ln in block), "```", ""]
                i = j
                continue
        out.append(line)
        i += 1
    return "\n".join(out)


def _comment(text: str) -> str:
    lines = text.expandtabs(4).split("\n")
    pad = min((len(ln) - len(ln.lstrip()) for ln in lines if ln.strip()), default=0)
    text = _fenced("\n".join(ln[pad:].rstrip() for ln in lines).strip())
    text = re.sub(r"^(\S[^\n]*)\n(={3,}|-{3,})[ \t]*$", r"### \1", text, flags=re.M)
    out, fence = [], False
    for line in text.split("\n"):
        if re.match(r"\s*(```|~~~)", line):
            fence = not fence
        elif not fence and (h := re.match(r"#{1,6}\s+(.*)", line)):
            line = f"### {h[1]}"
        out.append(line)
    return _markup.markdown_body(docc("\n".join(out))).strip()


def swift_to_markdown(text: str, path: str) -> str:
    """Код Swift → довідник: розділ на кожен описаний публічний символ; порожній рядок, коли їх немає."""
    text = text.replace("\r\n", "\n")
    order: dict[str, list[str]] = {}
    if path.endswith(".gyb"):
        low = path.rsplit("/", 1)[-1].lower()
        words = next(v for k, v in _GYB if low.startswith(k))
        for one in words if isinstance(words, list) else [words]:
            _collect(_ungyb(text, one), order, one.get("_owner", ""))
    else:
        _collect(text, order)
    # Перевантаження з тими самими мітками — один розділ: документація Apple показує їх поруч.
    parts = [f"## {full}\n\n" + "\n\n".join(sections) for full, sections in order.items()]
    return "\n\n".join(parts) + ("\n" if parts else "")


def _collect(text: str, order: dict[str, list[str]], only: str = "") -> None:
    """Дописує в `order` розділи символів одного прочитання файла: «повне ім'я → [розділ, …]»."""
    code, docs = _mask(text)
    scopes = _scopes(code)
    for start, end, comment in docs:
        if not comment.strip():
            continue
        around = [s for s in scopes if s[0] < start < s[1]]
        if any(not s[2] for s in around):
            continue
        decl, attrs, _ = _declaration(code, text, end)
        kind, name, mods = _name(decl)
        if not kind or name.startswith("_") or name.startswith("init(_builtin"):
            continue
        if any(_DOC_SKIP.search(a) or re.match(r"@available\(\*,\s*unavailable", a) for a in attrs):
            continue
        owner = ".".join(s[3] for s in around)
        if re.search(r"(?:^|\.)_", owner) or only and owner != only:
            continue
        if re.search(r"\b(?:private|fileprivate|internal|package)\b(?!\()", mods):
            continue
        inner = around[-1] if around else None
        visible = (re.search(r"\b(?:public|open)\b", mods) or kind == "macro" and "public" in mods
                   or inner and (inner[2] == "protocol" and "public" in inner[4]
                                 or kind == "case" and "public" in inner[4]
                                 or inner[2] == "extension" and "public" in inner[4]))
        if not visible:
            continue
        full = re.sub(r"\bSwift\.(?=\w)", "", f"{owner}.{name}" if owner else name)
        body = _comment(comment)
        if not body:
            continue
        kept = [a for a in attrs if a.startswith(_KEEP_ATTR)]
        shown = "\n".join([*kept, re.sub(r"\s*#externalMacro\(.*", "", decl).rstrip(" =")])
        section = f"```swift\n{shown}\n```\n\n{body}"
        known = order.setdefault(full, [])
        if section not in known:
            known.append(section)


@register("ghcode-history-swift")
def ghcode_history_swift(source: dict, ctx) -> list[Item]:
    m = _TREES.match(urlsplit(source["url"]).path)
    if not m:
        raise SystemExit(f"{source['url']}: очікував префікс дерев /repos/ВЛАСНИК/РЕПО/git/trees/.")
    owner, repo = m.groups()
    tags = source.get("tags")
    if not isinstance(tags, dict) or not tags:
        raise SystemExit(f"{source['id']}: поле `tags` — об'єкт «тег → версія».")
    root = str(source.get("root") or "").strip("/")
    include = [re.compile(x) for x in source.get("include") or [r"\.swift(\.gyb)?$"]]
    exclude = [re.compile(x) for x in source.get("exclude") or ()]
    lead = f"{_markup.slug(source['name_prefix'])}-" if source.get("name_prefix") else ""
    label = source.get("title_prefix") or repo

    # blob → [шлях, [теги]]: той самий вміст файла на багатьох тегах читається раз
    blobs: dict = {}
    for tag in tags:
        url = f"{source['url']}{quote(tag, safe='@')}{':' + quote(root) if root else ''}?recursive=1"
        try:
            tree = json.loads(ctx.text(url))
        except ValueError as exc:
            raise SystemExit(f"{url}: відповідь не JSON ({exc}) — перелік не складено.")
        if not isinstance(tree, dict) or not isinstance(tree.get("tree"), list):
            raise SystemExit(f"{url}: у відповіді немає дерева файлів.")
        if tree.get("truncated"):
            raise SystemExit(f"{url}: GitHub обрізав дерево — перелік був би неповним.")
        for entry in tree["tree"]:
            path = entry.get("path", "")
            if (entry.get("type") == "blob" and entry.get("size", 1) > 0 and any(r.search(path) for r in include)
                    and not any(r.search(path) for r in exclude)):
                blobs.setdefault((path, entry["sha"]), []).append(tag)

    def where(path: str, tag: str) -> str:
        return f"{owner}/{repo}/{quote(tag, safe='@')}/{quote(f'{root}/{path}' if root else path)}"

    # ім'я документа → [шлях, [теги]]: файли з тим самим текстом довідника — один документ
    order = {t: i for i, t in enumerate(tags)}
    seen: dict = {}
    for n, ((path, _sha), found) in enumerate(blobs.items(), 1):
        raw = f"https://raw.githubusercontent.com/{where(path, found[0])}"
        if not ctx.allowed(raw):
            continue
        body = swift_to_markdown(ctx.text(raw), path)
        if n % 500 == 0:
            print(f"  {source['id']}: прочитано {n} із {len(blobs)} файлів, з описами — {len(seen)}", flush=True)
        if not body:
            continue
        digest = hashlib.sha1(body.encode("utf-8")).hexdigest()[:8]
        stem = _markup.slug(re.sub(r"\.swift(\.gyb)?$", "", path))
        seen.setdefault(f"{lead}{stem}-{digest}", [path, []])[1].extend(found)

    items = []
    for name, (path, found) in seen.items():
        found = sorted(set(found), key=order.get)
        raw = f"https://raw.githubusercontent.com/{where(path, found[0])}"
        blob = f"https://github.com/{owner}/{repo}/blob/{where(path, found[0]).split('/', 2)[2]}"
        version = ", ".join(dict.fromkeys(tags[t] for t in found))

        def make(path=path, raw=raw, blob=blob, version=version):
            body = swift_to_markdown(ctx.text(raw), path)
            title = f"{label}: {re.sub(r'[.]swift([.]gyb)?$', '', path)}"
            if path.endswith(".gyb"):
                body = ("This source file is a template: the compiler build generates the same declarations for every "
                        "type of the family (all integer types, all floating-point types or all SIMD types).\n\n" + body)
            _markup.require(title, body, raw, min_chars=1)
            return _markup.document(title, blob, ctx.stamp, body, version)

        items.append(Item(id=f"{source['id']}/{name}", file=f"{source['id']}--{name}.txt", make=make))
    if not items:
        raise SystemExit(f"{source['id']}: жодного файла з описами на жодному з {len(tags)} тегів.")
    return items
