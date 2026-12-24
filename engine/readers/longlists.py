"""Читачі журналів змін і випусків, де один список тягнеться на десятки тисяч символів.

`changelog-heading-lists` — те саме, що `changelog-heading`;
`ghreleases-lists`        — те саме, що `ghreleases` (усі поля обох ті самі),
                            але довгий список поділено порожнім рядком на частини до ~1200 символів.

Навіщо. Журнал Kotlin 2.0.0 має під заголовком «Compiler → Fixes» один список на 105 тисяч
символів без жодного порожнього рядка. Фрагменти ріжуться лише по порожніх рядках, тож увесь
список ставав одним фрагментом, а модель векторів бачить тільки його перші ~2000 символів:
решту виправлень пошук за змістом не знаходив. Пункти при цьому лишаються цілими й у тому ж порядку.

Чому окремий модуль: обидва читачі спільні для багатьох зібраних примірників, і там межі
фрагментів мають лишитися такими, як є.
"""

import re

from engine.readers import Item, register
from engine.readers.changelogheading import changelog_heading
from engine.readers.github import ghreleases

LIMIT = 1200
_ITEM = re.compile(r"[-*+] ")


def break_lists(text: str) -> str:
    out, size, fence = [], 0, False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fence = not fence
        if not line.strip() or line.startswith("#"):
            size = 0
        # Ріжемо лише перед пунктом першого рівня: вкладені пункти лишаються зі своїм батьком.
        elif size > LIMIT and not fence and _ITEM.match(line):
            out.append("")
            size = 0
        out.append(line)
        size += len(line) + 1
    return "\n".join(out)


def _broken(items: list[Item]) -> list[Item]:
    return [Item(id=it.id, file=it.file, make=lambda make=it.make: break_lists(make()))
            for it in items]


@register("changelog-heading-lists")
def changelog_heading_lists(source: dict, ctx) -> list[Item]:
    return _broken(changelog_heading(source, ctx))


@register("ghreleases-lists")
def ghreleases_lists(source: dict, ctx) -> list[Item]:
    return _broken(ghreleases(source, ctx))
