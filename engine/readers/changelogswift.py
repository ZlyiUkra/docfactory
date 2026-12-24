"""Читач журналів Swift: заголовок запису — «## Swift 6.4» або «Swift 6.2» з рядком «-----» під ним.

`changelog-swift` — CHANGELOG.md, поділений на версії мови, одна версія — один документ. Поля ті самі, що в
                    `changelog-heading`: `name_prefix` — рядок перед іменем документа, `label` — підпис у
                    назві, `cite` — адреса для людей; ще `version_prefix` — рядок перед версією в документі.
                    Запис «Swift Next» — ще не випущене — не береться.

Навіщо. Журнал мови (swiftlang/swift) і журнал менеджера пакетів (swift-package-manager) пишуть версію двома
числами й зі словом «Swift», а `changelog-heading` чекає на три числа без слів і не бачить жодного запису. Записи
довгі (5.7 — понад 500 рядків), тож довгі списки діляться так само, як у `changelog-heading-lists`.

`ghreleases-swift` — нотатки випусків GitHub: поля й поділ довгих списків ті самі, що в `ghreleases-lists`, і поле
                     `tag_version`, як у `ghreleases-tag-version`. Навіщо: мова, менеджер пакетів і Swift Testing
                     ставлять теги `swift-6.4-RELEASE`, а в такому тезі `ghreleases` версії не бачить. Без цього
                     читача нотатки лишалися б без версії, і пошук з обмеженням версії їх не знаходив би.
"""

import re

from engine.readers import Item, _markup, register
from engine.readers.ghreleasestagversion import ghreleases_tag_version
from engine.readers.ghdocc import docc
from engine.readers.longlists import _broken

_HEAD = re.compile(r"^(?:## +Swift +([\w.]+)[^\n]*|Swift +([\w.]+)[^\n]*\n-{3,}[ \t]*)$", re.M)


@register("changelog-swift")
def changelog_swift(source: dict, ctx) -> list[Item]:
    text = ctx.text(source["url"]).replace("\r\n", "\n")
    _markup.refuse_html(text, source["url"])
    heads = list(_HEAD.finditer(text))
    if not heads:
        raise SystemExit(f"{source['url']}: жодного заголовка «Swift X.Y» — формат змінився, читача треба поправити.")
    cite, label = source.get("cite", source["url"]), source.get("label", "Changelog")
    lead = f"{_markup.slug(source['name_prefix'])}-" if source.get("name_prefix") else ""
    items = []
    for i, head in enumerate(heads):
        number = head[1] or head[2]
        if not re.fullmatch(r"\d+(?:\.\d+)+", number):
            continue
        chunk = text[head.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        anchor = _markup.github_anchor(head[0].split("\n")[0].lstrip("#"))
        version = f"{source.get('version_prefix') or ''}{number}"

        def make(chunk=chunk, number=number, version=version, anchor=anchor):
            body = _markup.markdown_body(docc(chunk))
            _markup.require(number, body, f"{source['url']} {number}", min_chars=1)
            return _markup.document(f"{label}: {number}", f"{cite}#{anchor}", ctx.stamp, body, version)

        name = f"{lead}{number.replace('.', '-')}"
        items.append(Item(id=f"{source['id']}/{name}", file=f"{source['id']}--{name}.txt", make=make))
    return _broken(items)


@register("ghreleases-swift")
def ghreleases_swift(source: dict, ctx) -> list[Item]:
    return _broken(ghreleases_tag_version(source, ctx))
