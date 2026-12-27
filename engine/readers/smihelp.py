"""Читач довідки програми nvidia-smi, яку друкує сама програма.

`smi-help` — `folder` — абсолютний шлях теки з виводом команд `nvidia-smi --help-query-…`,
             `nvidia-smi -h`, `nvidia-smi dmon -h`; кожен файл — документ. `url` — адреса
             для шапки; `version` — мітка версії; `titles` — об'єкт «ім'я файла без .txt →
             команда, якою його отримано».

Навіщо. Сторінка довідки nvidia-smi на docs.nvidia.com пояснює ключ `--query-gpu`, але його полів
(`temperature.gpu`, `utilization.gpu`, `power.draw`) не перелічує, а відсилає до `--help-query-gpu`.
Повний перелік друкує лише програма. У ньому поле стоїть рядком у лапках, а під ним пояснення; тут
кожне поле стає розділом зі своєю назвою. Тексти без таких рядків лягають одним блоком. До мережі
читач не звертається: білий список тут — сама тека, оголошена у `sources.json`.
"""

import pathlib
import re

from engine.readers import Item, _markup, register

# «"name" or "gpu_name"» — поле і його друга назва.
_KEY = re.compile(r'^("[^"\n]+"(?:\s+or\s+"[^"\n]+")*)\s*$')
_GROUP = re.compile(r"^Section about (.+?) properties\s*$", re.I)


def _body(text: str, switch: str) -> str:
    lines, out, keys = text.replace("\r", "").split("\n"), [], 0
    for line in lines:
        if m := _KEY.match(line):
            keys += 1
            out.append(f"\n## {' or '.join(re.findall(chr(34) + '([^' + chr(34) + ']+)' + chr(34), line))}\n")
            out.append(f"Field of `{switch}`: {m.group(1).replace(chr(34), '`')}.\n")
        elif m := _GROUP.match(line):
            out.append(f"\n## Section about {m.group(1)} properties\n")
        else:
            out.append(line.strip())
    return "\n".join(out).strip() if keys else "```\n" + text.replace("\r", "").strip("\n") + "\n```"


@register("smi-help")
def smi_help(source: dict, ctx) -> list[Item]:
    folder = pathlib.Path(source.get("folder") or "")
    titles = source.get("titles") or {}
    if not source.get("folder") or not folder.is_dir():
        raise SystemExit(f"{source['id']}: читач smi-help потребує поля folder — теки з виводом nvidia-smi.")
    items = []
    for path in sorted(folder.glob("*.txt")):
        command = titles.get(path.stem, path.stem)
        body = _body(path.read_text(encoding="utf-8", errors="replace"),
                     command.replace("nvidia-smi --help-query-", "nvidia-smi --query-"))

        def make(command=command, body=body):
            return _markup.document(f"nvidia-smi: output of `{command}`", source["url"], ctx.stamp, body,
                                    source.get("version", ""))

        name = f"nvidia-smi-{_markup.slug(path.stem)}"
        items.append(Item(id=f"{source['id']}/{name}", file=f"{source['id']}--{name}.txt", make=make))
    return items
