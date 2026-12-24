"""Читач сторінок HTML, де кожну формулу KaTeX записано тричі.

`html-pages-katex` — те саме, що `html-pages` (усі поля ті самі), але з формули лишається одне
                     подання — те, що видно на екрані.

Навіщо. Специфікацію Kotlin збирає Pandoc із KaTeX: поруч із видимою формулою
(`<span class="katex-html">`) стоїть прихована копія MathML для читачів екрана, а в ній ще й
вихідний TeX. Спільний читач бере всі три, і «P1 <: P2» ставало «P1<:P2 P_1 <: P_2 P1<:P2».

Чому окремий модуль: `html-pages` спільний для багатьох зібраних примірників; тут він викликається
як є, лише з контекстом, що віддає сторінку вже без прихованих копій.
"""

import re

from engine.readers import Item, register
from engine.readers.htmlpages import html_pages

_HIDDEN = re.compile(r'<span class="katex-mathml">.*?</math></span>', re.S)


class _Visible:
    def __init__(self, ctx):
        self._ctx = ctx

    def __getattr__(self, name):
        return getattr(self._ctx, name)

    def text(self, url: str, *args, **kw) -> str:
        return _HIDDEN.sub("", self._ctx.text(url, *args, **kw))


@register("html-pages-katex")
def html_pages_katex(source: dict, ctx) -> list[Item]:
    return html_pages(source, _Visible(ctx))
