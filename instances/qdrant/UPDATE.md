# Оновлення корпусу qdrant

Правило: **нічого не видаляється.** Ані `refresh`, ані `vectors`, ані `manifest` нічого не стирають самі.

**Спершу — повернути тексти** з архіву ([README, розділ «Корпус лише локально»](README.md#корпус-лише-локально)).

## Що змінюється нагорі само, а що лише через `sources.json`

Сайт qdrant.tech, реєстри PyPI і npm, Docker Hub і переліки випусків на GitHub читаються такими, якими вони є в день
оновлення. Тому новий випуск чи нова сторінка потрапляють у корпус самі після `refresh`.

Версії OpenAPI й файлів налаштувань сервера, а також тег FastEmbed закріплені в `sources.json`. Нова мінорна лінія
сервера потрапляє в корпус лише після правки:

1. Останній тег лінії: `gh api 'repos/qdrant/qdrant/tags?per_page=100' --jq '.[].name'`.
2. У джерелі `server-config` дописати тег першим у полі `tags` («"v1.21.3": "1.21.3"»).
3. Додати джерело `openapi-1.21` за зразком `openapi-1.20` (тека `docs/redoc/v1.21.x`) і його id — у родину `openapi`
   поля `families` у `config.json`.
4. Новий тег FastEmbed: у джерелах `fastembed-docs` і `fastembed-code` замінити `v0.10.0` у полі `tags`.

Нові номери версій записати в `prompts/search.txt`, `prompts/loaded.txt`, `prompts/agent.txt` і таблицю README.

## Кроки

```
./df qdrant list
./df qdrant refresh
./df qdrant manifest
./df qdrant vectors
./df qdrant smoke
./df qdrant quality
# Ctrl+C у терміналі з serve, і знову: ./df qdrant serve
```

Сайт великий: `refresh` можна вести блоками, кожен у своєму терміналі (`./df qdrant refresh site-docs`,
`./df qdrant refresh site-blog site-course`, решта джерел — третім блоком). Перерваний блок продовжує
`./df qdrant refresh <джерело> --missing`.

Якщо `smoke` скаржиться на число фрагментів, корпус підріс. Нове число записують у `checks.json` у полі
`expected_passages`, а в `expected_note` — коли й чому його знято.

## Уточнення відповідей після оновлення

Після кожного оновлення корпусу — цикл із [кроку 7 загального
довідника](../../UPDATE.md#крок-7--відновити-уточнення-відповідей): «як модель» має лишатися 10 із 10; ціль у
`checks.json` доповнюють лише справжньою відповіддю.

Наприкінці тексти знову виносять в архів (README, той самий розділ).
