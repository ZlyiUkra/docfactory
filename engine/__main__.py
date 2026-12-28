"""CLI ядра фабрики.

Звичайно — через запускач `df` із кореня `docfactory/`: він сам бере спільне середовище (README.ua.md,
розділ «Спільне середовище») і виставляє `DF_INSTANCE_DIR`:

    ./df <назва> sources [--why]
    ./df <назва> list
    ./df <назва> check [--deep] [id...]          # у ядра це --status
    ./df <назва> refresh [--missing] [id...]
    ./df <назва> build [id...]

Без запускача те саме робить інтерпретатор спільного середовища (`.venvs/gpu/bin/python` або
`.venvs/cpu/bin/python`), з прапорами ядра і з `DF_INSTANCE_DIR=instances/<назва>` в оточенні:

    .venvs/gpu/bin/python -m engine --instance <назва> --sources [--why]
    .venvs/gpu/bin/python -m engine --instance <назва> --list
    .venvs/gpu/bin/python -m engine --instance <назва> --status [--deep] [id...]
    .venvs/gpu/bin/python -m engine --instance <назва> --refresh [--missing] [id...]
    .venvs/gpu/bin/python -m engine --instance <назва> --build [id...]

`--sources` друкує оголошення джерел і білий список, що з нього виводиться;
`--list` показує, що завантажилося б, нічого не пишучи; `--status` звіряє корпус із
джерелами (з іменами — лише названі джерела); `--refresh` завантажує корпус у
`instances/<назва>/corpus/`, тягнучи лише дозволене. Без імен `--refresh` оновлює
все, крім заморожених джерел, з іменами — лише названі документи чи джерела;
`--missing` докачує тільки відсутні файли й наявних не перезаписує. `--build` —
те саме, що `--refresh`, але без мережі: тексти збираються зі сховища сирих відповідей
(`raw/` примірника), куди їх поклали попередні `--refresh`, `--status` чи `--list`.

Кличеться з теки `docfactory/` (щоб `engine` був видимий як пакет), інтерпретатором
спільного середовища (щоб залежності читачів були на місці).
"""

import pathlib
import sys

from engine import sources as S

_DOCFACTORY = pathlib.Path(__file__).resolve().parent.parent


def _instance_dir(name: str) -> pathlib.Path:
    d = _DOCFACTORY / "instances" / name
    if not d.is_dir():
        raise SystemExit(f"Немає примірника «{name}»: {d}")
    return d


def _print_sources(data: dict, why: bool) -> None:
    src = data["sources"]
    print(f"── Джерела примірника «{data.get('instance', '?')}»: {len(src)} ──")
    for s in src:
        exp = "  [expand:chapters]" if s.get("expand") == "chapters" else ""
        print(f"  {s['id']:<34} {s['reader']:<7} {s['url']}{exp}")
        if why and s.get("note"):
            print(f"      {s['note']}")
    print(f"── Білий список хостів (звідси й тільки звідси): "
          f"{', '.join(S.hosts(src))} ──")


def main(argv: list[str]) -> int:
    if "--instance" not in argv or argv.index("--instance") + 1 >= len(argv):
        print("Вкажіть примірник:  -m engine --instance <назва> "
              "--sources [--why] | --list | --refresh [id...]")
        return 2
    name_idx = argv.index("--instance") + 1
    name = argv[name_idx]
    instance_dir = _instance_dir(name)
    targets = {a for i, a in enumerate(argv) if not a.startswith("-") and i != name_idx}

    if "--manifest" in argv:
        import time
        from engine import manifest as M
        data = S.load(instance_dir)
        corpus = instance_dir / "corpus"
        # Паспорт складається з того, що лежить у corpus/. Порожня тека дала б
        # паспорт без жодного документа — і затерла б справжній, який доти
        # описував тисячі. Найімовірніша причина порожньої теки не аварія, а
        # архівний режим (див. README примірника), тож тут не мовчазний нуль, а
        # відмова: перезаписувати чужу роботу порожнечею крок не має права.
        if not any(corpus.glob("*.txt")) and M.load(corpus):
            print(f"── Паспорт не чіпаю: у {corpus} немає жодного .txt, "
                  f"а паспорт уже є ──")
            print("   Схоже, корпус винесено в архів. Поверніть тексти й повторіть.")
            return 1
        m = M.build_corpus(corpus, data["sources"], time.strftime("%Y-%m-%d"))
        path = M.save(corpus, m)
        print(f"── Паспорт {path.name}: {len(m['documents'])} документів ──")
        return 0

    if "--status" in argv:
        from engine import status as ST
        return ST.status(instance_dir, deep="--deep" in argv, targets=frozenset(targets))

    if "--build" in argv:
        from engine import refresh as R
        return R.refresh(instance_dir, targets, do_refresh=True, listing=False, offline=True)

    if "--refresh" in argv or "--list" in argv:
        from engine import refresh as R
        return R.refresh(instance_dir, targets, do_refresh="--refresh" in argv,
                         listing="--list" in argv, missing="--missing" in argv)

    data = S.load(instance_dir)
    if "--sources" in argv:
        _print_sources(data, "--why" in argv)
        return 0
    print("Доступно:  --sources [--why] | --list | --refresh [id...]")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
