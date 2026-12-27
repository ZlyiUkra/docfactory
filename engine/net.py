"""Звернення до мережі крізь білий список примірника.

Ніщо в ядрі не звертається до мережі повз цей модуль, і кожен виклик спершу
питає дозвіл (`allow(url)`): адреса поза оголошенням примірника не завантажується,
хоч би хто її підсунув. Той самий дозвіл питається і на кожному переході
редиректу — інакше оголошений хост відповідав би 302 і приводив тіло будь-якої
відхиленої адреси, зокрема й через зміну https на http. Обмеження ті самі, що
були в завантажувачах: лише https (це вже в `allow`), відповідь не більша за
`MAX_BYTES`, між зверненнями пауза, і є умовний запит «чи змінилося після нашої
дати».
"""

import datetime
import email.utils
import os
import pathlib
import urllib.error
import urllib.parse
import urllib.request
import zlib

# Стеля однієї відповіді. 20 МБ не вміщали опис @clerk/nextjs у реєстрі npm (25,7 МБ, тисячі
# snapshot-версій); підіймається за потребою, а не заздалегідь: розібраний у Python, такий опис
# займає в пам'яті в рази більше. 50 МБ не вміщали архів scipy-html 1.18 (77 МБ; 12 із 32 ліній
# SciPy — понад 50 МБ); архів лежить у пам'яті самими байтами, а сторінки з нього читаються по одній.
MAX_BYTES = 200_000_000  # набір документації CUDA 13.5 одним файлом — 170 МБ
# Стеля розпакованої відповіді — для звернень із `gzip=True`. Частини сайтмапа web.dev
# стиснутими важать по 2 МБ, а розпакованими — 78 і 81 МБ: кожна адреса там повторена
# двадцятьма мовами.
MAX_UNPACKED = 120_000_000
TIMEOUT_SEC = 60
PAUSE_SEC = 1.0
_UA = "agent0826-docfactory/1.0"
# Хост, і тільки він, отримує заголовок авторизації (див. _github_token).
_TOKEN_HOST = "api.github.com"


# Спільний `.env` кореня фабрики (поруч із теками engine/, server/, common/): токен, однаковий для всіх
# примірників, лежить там один раз, а не копією в кожному `instances/<домен>/.env`.
_ROOT_ENV = pathlib.Path(__file__).resolve().parent.parent / ".env"


def _token_from(path: pathlib.Path) -> str:
    """Значення GITHUB_TOKEN із одного файла `.env`, або порожньо (немає файла, немає рядка, рядок порожній)."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return ""
    for line in text.splitlines():
        key, sep, value = line.partition("=")
        if sep and key.strip() == "GITHUB_TOKEN":
            return value.strip().strip('"').strip("'")
    return ""


def _github_token() -> str:
    """Токен GitHub із `.env` того примірника, з яким іде цей запуск, або порожньо.

    Навіщо. Анонімний GitHub API дає 60 звернень на годину, а домен, що збирає
    документацію з вісімдесяти знімків репозиторію, витрачає одне звернення на
    кожен знімок і ще десятки на гортання релізів монорепозиторію. З токеном
    ліміт 5000, і збирання йде одним прогоном замість розкладу по годинних вікнах.

    Чому саме так, а не зі змінної оточення. Токен читається лише з файлів, які
    фабрика сама знає, і ніколи не береться навмання:

    - спершу `.env` теки примірника, яку назвав `df` через DF_INSTANCE_DIR: власний
      токен примірника, якщо він є, має перевагу над усім. Потім спільний `.env`
      кореня фабрики — для токена, однакового в усіх примірників. Порожній рядок
      `GITHUB_TOKEN=` значить «не задано», і шукається далі;
    - оточення процесу не дивиться взагалі, тож глобальний GITHUB_TOKEN, якщо він
      колись зʼявиться в системі, нікуди не потрапить;
    - заголовок додається лише зверненням до api.github.com; на
      raw.githubusercontent.com, astro.build чи будь-який інший хост він не йде;
    - немає теки примірника, немає файлів, немає рядка — немає й заголовка, і
      поведінка та сама до байта, що й до появи цієї функції. Примірники з власним
      токеном у `.env` працюють рівно як раніше, спільний файл їх не торкається.

    Значення нікуди не друкується: ні в журнал, ні у звіт, ні в повідомлення збою.
    """
    root = os.environ.get("DF_INSTANCE_DIR", "")
    if not root:
        return ""
    return _token_from(pathlib.Path(root) / ".env") or _token_from(_ROOT_ENV)


class Refused(Exception):
    """Адреса не проходить білий список примірника."""


class _GuardedRedirects(urllib.request.HTTPRedirectHandler):
    """Редиректи крізь той самий білий список, що й перша адреса.

    Типовий обробник urllib мовчки йде по 301/302/303/307, тож дозвіл, спитаний
    до запиту, покривав лише перший перехід. Тут кожна нова адреса питає той
    самий `allow`; відмова — Refused, і тіло відхиленої адреси не читається.
    Схему переходу окремо перевіряти не треба: `allow` приймає лише https."""

    def __init__(self, allow):
        self._allow = allow

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not self._allow(newurl):
            raise Refused(
                f"редирект на адресу поза оголошенням примірника: {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def since_header(day: str) -> str:
    """Дата з шапки документа у вигляді, який розуміє If-Modified-Since."""
    when = datetime.datetime.strptime(day, "%Y-%m-%d").replace(
        tzinfo=datetime.timezone.utc)
    return email.utils.format_datetime(when, usegmt=True)


def _gunzip(data: bytes) -> bytes | None:
    """Розпаковане тіло, або None, коли воно більше за MAX_UNPACKED."""
    unpack = zlib.decompressobj(wbits=31)
    out = unpack.decompress(data, MAX_UNPACKED + 1)
    return None if len(out) > MAX_UNPACKED or unpack.unconsumed_tail else out


def fetch(url: str, allow, *, since: str = "", gzip: bool = False,
          accept: str = "") -> tuple[str, bytes]:
    """(код, байти). Код: «200», «304» або рядок «збій: …».

    `allow` — функція примірника: недозволена адреса не завантажується взагалі,
    підіймається Refused. `since` вмикає умовний запит: сервер відповість «304»,
    якщо документ не змінювався з тієї дати, і тіла не надішле. `gzip` просить
    стиснуту відповідь і розпаковує її: сайтмап web.dev без цього відповідає 500.
    `accept` — заголовок Accept: motion.dev віддає markdown прикладів і журналу
    змін лише на «Accept: text/markdown», двійника з «.md» у них немає.
    Без полів запит той самий, що й до їхньої появи.
    """
    code, data, _ = fetch_full(url, allow, since=since, gzip=gzip, accept=accept)
    return code, data


def fetch_full(url: str, allow, *, since: str = "", gzip: bool = False, accept: str = "",
               etag: str = "", modified: str = "") -> tuple[str, bytes, dict]:
    """Те саме, що fetch, плюс валідатори відповіді: {"etag": …, "modified": …} із
    заголовків ETag і Last-Modified. Ними живе сховище сирого (rawstore): `etag` і
    `modified` — ті самі значення з попередньої відповіді, і запит стає умовним
    (If-None-Match, If-Modified-Since дослівно як дав сервер). Незмінна сторінка
    відповідає «304» без тіла. Дата з `since` і `modified` разом не ставляться:
    `modified` точніший, бо це час самого сервера, а не день нашого запису."""
    if not allow(url):
        raise Refused(f"адреса поза оголошенням примірника: {url}")
    headers = {"User-Agent": _UA}
    token = _github_token()
    if token and urllib.parse.urlsplit(url).hostname == _TOKEN_HOST:
        headers["Authorization"] = f"Bearer {token}"
    if etag:
        headers["If-None-Match"] = etag
    if modified:
        headers["If-Modified-Since"] = modified
    elif since:
        try:
            headers["If-Modified-Since"] = since_header(since)
        except ValueError:
            pass
    if gzip:
        headers["Accept-Encoding"] = "gzip"
    if accept:
        headers["Accept"] = accept
    req = urllib.request.Request(url, headers=headers)
    opener = urllib.request.build_opener(_GuardedRedirects(allow))
    try:
        with opener.open(req, timeout=TIMEOUT_SEC) as resp:
            data = resp.read(MAX_BYTES + 1)
            coded = resp.headers.get("Content-Encoding", "").lower() == "gzip"
            # tradingview.com стискає відповідь, хоч її й не просили, і без розпаковки сайтмап —
            # двійкове сміття. Файл .gz чи .tgz не чіпаємо: його розпаковує сам читач.
            unasked = (coded and data[:2] == b"\x1f\x8b"
                       and not urllib.parse.urlsplit(url).path.endswith((".gz", ".tgz")))
            packed = (gzip and coded) or unasked
            got = {"etag": resp.headers.get("ETag", ""),
                   "modified": resp.headers.get("Last-Modified", "")}
        if len(data) > MAX_BYTES:
            return (f"збій: більше за {MAX_BYTES} байтів", b"", {})
        if packed:
            try:
                data = _gunzip(data)
            except zlib.error as exc:
                return (f"збій: стиснута відповідь не розпаковується ({exc})", b"", {})
            if data is None:
                return (f"збій: розпакована відповідь більша за {MAX_UNPACKED} байтів", b"", {})
        return ("200", data, got)
    except urllib.error.HTTPError as e:
        return ("304", b"", {}) if e.code == 304 else (f"збій: HTTP {e.code}", b"", {})
    except urllib.error.URLError as e:
        return (f"збій: {e.reason}", b"", {})
    except (TimeoutError, ConnectionError) as e:
        # Тайм-аут посеред читання тіла — не URLError: без цього один повільний файл обривав
        # увесь прогін (electron, 2528 із 2788), а так це збій одного документа для `--missing`.
        return (f"збій: {e or type(e).__name__}", b"", {})
