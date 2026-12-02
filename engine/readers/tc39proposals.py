"""Читач `tc39-finished` — таблиця завершених пропозицій TC39 (tc39/proposals,
finished-proposals.md і ecma402/finished-proposals.md).

Пропозиція, що дійшла до stage 4, входить у редакцію року, названого в стовпці
«Expected Publication Year». Таблиця — пряма відповідь на питання «з якої редакції
це є», якої текст самої специфікації не дає: розділ кожної редакції каже, що в ній
є, а не з якого року.

Документ ділиться за роками («## ECMAScript 2016»), а в межах року кожна пропозиція —
окремим заголовком: пошук за назвою пропозиції знаходить саме її рядок. Посилання
таблиці (за посиланням-міткою «[text][ref]») стають адресою репозиторію пропозиції;
стовпець нотаток зустрічей зводиться до дат зустрічей.
"""

import html as html_lib
import re

from engine.readers import Item, register

_REF_DEF = re.compile(r"^\[([^\]]+)\]:\s*(\S+)", re.M)
_REF_LINK = re.compile(r"\[([^\]]*)\]\[([^\]]*)\]")
_INLINE_LINK = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")


def _cells(row: str) -> list[str]:
    return [c.strip() for c in row.strip().strip("|").split("|")]


def _plain(cell: str) -> str:
    """Текст клітинки: посилання — своїм текстом, теги — геть, <br> — кома."""
    cell = re.sub(r"<br\s*/?>", ", ", cell)
    cell = _REF_LINK.sub(r"\1", cell)
    cell = _INLINE_LINK.sub(r"\1", cell)
    cell = re.sub(r"<[^>]+>", " ", cell)
    cell = html_lib.unescape(cell).replace("‑", "-").replace("`", "")
    cell = re.sub(r"\s*,\s*(,\s*)*", ", ", cell)
    return " ".join(cell.split()).strip(" ,-")


def _render(text: str, edition: str) -> str:
    refs = {k.lower(): v for k, v in _REF_DEF.findall(text)}
    rows = [ln for ln in text.splitlines() if ln.startswith("|")]
    if len(rows) < 3:
        raise SystemExit("У finished-proposals.md не знайдено таблиці — розмітка змінилася, "
                         "читача треба поправити.")
    head = [_plain(c).lower() for c in _cells(rows[0])]

    def col(name: str) -> int:
        for i, h in enumerate(head):
            if h.startswith(name):
                return i
        raise SystemExit(f"У таблиці немає стовпця «{name}» — розмітка змінилася.")

    c_name, c_author, c_champ = col("proposal"), col("author"), col("champion")
    c_notes, c_year = col("meeting notes"), col("expected publication year")
    by_year: dict[str, list[str]] = {}
    for row in rows[2:]:
        cells = _cells(row)
        # Рядок щойно перенесеної пропозиції буває без останніх клітинок (рік ще не
        # вписано): пропустити його — значить загубити пропозицію з обох таблиць.
        if len(cells) <= max(c_name, c_author, c_champ) or not _plain(cells[c_name]):
            continue
        cells += [""] * (len(head) - len(cells))
        raw_name = cells[c_name]
        link = _REF_LINK.search(raw_name)
        url = refs.get(link.group(2).lower(), "") if link else ""
        name = _plain(raw_name)
        year = _plain(cells[c_year])
        dates = list(dict.fromkeys(re.findall(r"\d{4}-\d{2}", _plain(cells[c_notes]))))
        lines = [f"### {name}", "",
                 f"{name} is a finished (stage 4) proposal included in {edition} {year}."
                 if year else
                 f"{name} is a finished (stage 4) proposal; the TC39 table does not name "
                 f"its {edition} edition year yet."]
        lines.append(f"Author: {_plain(cells[c_author])}. "
                     f"Champion(s): {_plain(cells[c_champ])}.")
        if url:
            lines.append(f"Proposal repository: {url}")
        if dates:
            lines.append(f"TC39 meetings: {', '.join(dates)}.")
        by_year.setdefault(year, []).append("\n".join(lines))
    out = []
    for year in sorted(by_year, key=lambda y: (y != "", y), reverse=True):
        out.append(f"## {edition} {year}" if year else f"## {edition}, edition year not set yet")
        out.extend(by_year[year])
    return "\n\n".join(out)


@register("tc39-finished")
def tc39_finished(source: dict, ctx) -> list[Item]:
    """Поля: `url` — сирий finished-proposals.md; `edition` — як таблиця називає
    редакцію («ECMAScript», «ECMAScript Internationalization API»)."""
    url = source["url"]
    title = source.get("title", source["id"])
    edition = source.get("edition") or "ECMAScript"

    def make():
        body = _render(ctx.text(url), edition)
        return f"# {title}\n# джерело: {url}\n# отримано: {ctx.stamp}\n\n{body}\n"

    return [Item(id=source["id"], file=f"{source['id']}.txt", make=make)]


# ── Активні пропозиції ────────────────────────────────────────────────────────────
# Розділ «## Active proposals» у README.md (tc39/proposals і ecma402/README.md): таблиці
# «### Stage 3», «### Stage 2.7», «### Stage 2» (у 402 ще «### Stage 1»). Це знімок на
# день завантаження: пропозиція з цих таблиць ще не в жодній редакції й не в чернетці,
# вона може дійти до stage 4 або бути відкликана. Тому кожен рядок несе дату знімка й
# це застереження — інакше модель подасть намір комітету як чинну частину мови.

_STAGE = re.compile(r"^###\s+Stage\s+([0-9.]+)\s*$")


def _render_active(text: str, edition: str, day: str) -> str:
    refs = {k.lower(): v for k, v in _REF_DEF.findall(text)}
    m = re.search(r"^##\s+Active proposals\s*$", text, re.M)
    if not m:
        raise SystemExit("У README.md не знайдено розділу «Active proposals» — розмітка "
                         "змінилася, читача треба поправити.")
    end = re.search(r"^##\s+(?!#)", text[m.end():], re.M)
    part = text[m.end(): m.end() + end.start()] if end else text[m.end():]
    out, stage, rows = [], None, []

    def flush():
        if stage is None or len(rows) < 3:
            return
        head = [_plain(c).lower() for c in _cells(rows[0])]

        def col(name: str) -> int | None:
            return next((i for i, h in enumerate(head) if h.startswith(name)), None)

        c_name, c_author, c_champ = col("proposal"), col("author"), col("champion")
        c_notes = col("meeting notes")
        if c_name is None:
            raise SystemExit(f"У таблиці Stage {stage} немає стовпця «Proposal».")
        out.append(f"## Stage {stage} ({edition}, status as of {day})")
        for row in rows[2:]:
            cells = _cells(row)
            if len(cells) <= c_name or not _plain(cells[c_name]):
                continue
            raw_name = cells[c_name]
            link = _REF_LINK.search(raw_name)
            url = refs.get(link.group(2).lower(), "") if link else ""
            name = _plain(raw_name)
            lines = [f"### {name}", "",
                     f"{name} is an active stage {stage} {edition} proposal as of {day}. "
                     f"It is not part of any published edition nor of the current draft; "
                     f"it may still reach stage 4 and enter a future edition, change, "
                     f"or be withdrawn."]
            who = []
            if c_author is not None and c_author < len(cells) and _plain(cells[c_author]):
                who.append(f"Author: {_plain(cells[c_author])}.")
            if c_champ is not None and c_champ < len(cells) and _plain(cells[c_champ]):
                who.append(f"Champion(s): {_plain(cells[c_champ])}.")
            if who:
                lines.append(" ".join(who))
            if url:
                lines.append(f"Proposal repository: {url}")
            if c_notes is not None and c_notes < len(cells):
                dates = list(dict.fromkeys(re.findall(r"\d{4}-\d{2}", _plain(cells[c_notes]))))
                if dates:
                    lines.append(f"TC39 meetings: {', '.join(dates)}.")
            out.append("\n".join(lines))

    for ln in part.splitlines():
        s = _STAGE.match(ln)
        if s:
            flush()
            stage, rows = s.group(1), []
        elif ln.startswith("###"):
            flush()
            stage, rows = None, []
        elif stage is not None and ln.startswith("|"):
            rows.append(ln)
    flush()
    if not out:
        raise SystemExit("У розділі «Active proposals» не знайдено таблиць стадій.")
    return "\n\n".join(out)


@register("tc39-active")
def tc39_active(source: dict, ctx) -> list[Item]:
    """Поля: `url` — сирий README.md зі списком активних пропозицій; `edition` — як
    у `tc39-finished`. Документ замінюється цілком за кожного оновлення: пропозиція,
    що дійшла до stage 4, переходить у таблицю завершених, відкликана — зникає."""
    url = source["url"]
    title = source.get("title", source["id"])
    edition = source.get("edition") or "ECMAScript"

    def make():
        body = _render_active(ctx.text(url), edition, ctx.stamp[:10])
        return f"# {title}\n# джерело: {url}\n# отримано: {ctx.stamp}\n\n{body}\n"

    return [Item(id=source["id"], file=f"{source['id']}.txt", make=make)]
