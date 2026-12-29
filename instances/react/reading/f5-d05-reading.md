# Розбір читання. Фаза 5, день 5. CI

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні дев'ять текстів з трьох джерел. З документації GitHub — `Building and testing Node.js`, `Workflow
syntax for GitHub Actions`, `Dependency caching reference`, README дії `actions/setup-node`, `Keeping your actions up
to date with Dependabot` і `Dependabot options reference`. З документації Vite — `Command Line Interface`. З
документації Playwright — `Setting up CI` і `Continuous Integration`. Читайте в такому порядку: спершу лекцію, потім
`Building and testing Node.js`, потім потрібні розділи `Workflow syntax`, потім кеш, потім Playwright і Vite, а
Dependabot наостанок. Сторінка `Workflow syntax` величезна, і читати її цілою не треба: розбір називає три розділи.
Решта текстів займе по 5–15 хвилин.

Сервер `github-actions-docs` тримає документацію GitHub Actions і Dependabot разом з README і випусками офіційних дій.
Сервер `vite-docs` тримає документацію Vite 8, сервер `playwright-docs` — документацію Playwright до 1.64. У нашому
запуску стояли Playwright 1.66.0, Vite 8.3.6 і Node 24.22.0. Запускали ми приклад з розділу `Workers` сторінки
Playwright `Continuous Integration`, дослівно.

## GitHub: `Building and testing Node.js`

**Де читати:**
[docs.github.com/en/actions/tutorials/build-and-test-code/nodejs](https://docs.github.com/en/actions/tutorials/build-and-test-code/nodejs).

**Що це за текст.** Підручник, як написати робочий процес, що встановлює залежності, збирає і тестує проєкт на
Node.js.

**Якщо часу мало,** прочитайте `Specifying the Node.js version`, `Installing dependencies` і `Building and testing
your code`.

`Specifying the Node.js version` показує дію `actions/setup-node` з полем `node-version`. Там же стоїть матриця,
англійською matrix: список версій, для кожної з яких GitHub запускає окрему копію роботи. Нам матриця не потрібна, бо
проєкт живе на одній версії, Node 26. `Installing dependencies`, приклад `Example using npm`, пояснює `npm ci`: він
ставить версії з `package-lock.json` і не дає оновити файл блокування. Сусідній приклад `Example caching dependencies`
вмикає `cache: 'npm'`, але після нього пише `npm install`, а не `npm ci`. Ми беремо `npm ci`: кеш працює з обома
командами, а файл блокування в CI має лишатися незмінним.

Зверніть увагу на версії дій у прикладах. Сторінка поруч пише `actions/checkout@v6` і `actions/setup-node@v7`, бо
приклади оновлювали в різний час. Останні версії видно у випусках дій на тому самому сервері: `actions/checkout`
v7.0.0 вийшов 18.06.2026, `actions/setup-node` v7.0.0 — 14.07.2026. Тому в нашому файлі обидві дії `@v7`.

## GitHub: `Workflow syntax for GitHub Actions`

**Де читати:**
[docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax).

**Що це за текст.** Довідник усіх ключів файла робочого процесу.

**Якщо часу мало,** прочитайте три розділи: `on.<pull_request|pull_request_target>.<branches|branches-ignore>`,
`jobs.<job_id>.steps` і `jobs.<job_id>.steps[*].shell`.

Розділ про `branches` для `pull_request` пояснює, що назва гілки в `branches` — це гілка, куди ви зливаєте, а не
гілка, з якої. `branches: [main]` означає «запити на злиття в `main`». Розділ `jobs.<job_id>.steps` каже, що кроки
однієї роботи виконуються по черзі на одній машині і що крок буває або `uses`, або `run`. Розділ про `shell` —
найважливіший для сьогоднішньої теми. Його таблиця показує, що без поля `shell` на Linux виконується `bash -e {0}`, а
з `shell: bash` — `bash --noprofile --norc -eo pipefail {0}`. Підрозділ `Exit codes and error action preference`
пояснює те саме словами: `-o pipefail` додається лише тоді, коли `shell: bash` вказано явно. Загадка теорії дня
перевіряє цю таблицю на справжній оболонці.

## GitHub: `Dependency caching reference`

**Де читати:**
[docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching).

**Що це за текст.** Довідник кешу GitHub Actions: як шукається кеш, хто може його відновити і скільки він живе.

**Якщо часу мало,** прочитайте `Cache key matching`, `Restrictions for accessing a cache` і `Usage limits and eviction
policy`.

`Cache key matching` описує пошук: спершу точний збіг ключа, потім збіг за початком ключа і за `restore-keys`, спершу
в поточній гілці, потім у головній. `Restrictions for accessing a cache` каже, хто що бачить. Запуск у гілці бачить
кеш своєї гілки, головної гілки і, для запиту на злиття, гілки, куди зливають. Кеш сусідньої гілки він не бачить.
Звідси практичний наслідок: перший запуск у новій гілці відновить кеш з `main`, якщо `main` уже має зелений запуск з
тим самим файлом блокування. `Usage limits and eviction policy` дає два числа: кеш, до якого не зверталися понад 7 днів,
GitHub видаляє, а всі кеші репозиторію разом обмежено 10 ГБ.

## README `actions/setup-node`: `Caching global packages data`

**Де читати:** [github.com/actions/setup-node](https://github.com/actions/setup-node#caching-global-packages-data).

**Що це за текст.** Опис дії, яка ставить Node і вміє кешувати залежності.

**Якщо часу мало,** прочитайте лише `Caching global packages data` і приклад `Caching npm dependencies in monorepos`.

Розділ каже три речі, які лекція використовує. Дія кешує глобальні дані менеджера пакетів, для npm це тека `~/.npm`, і
окремо застерігає: `node_modules` вона не кешує. Ключ кешу містить хеш файла блокування, і дія шукає цей файл у корені
репозиторію. Якщо файл лежить у підтеці, як наш `spa/package-lock.json`, шлях до нього дають полем
`cache-dependency-path`; саме це показує приклад для монорепозиторіїв, тобто репозиторіїв, де в підтеках лежить
кілька окремих проєктів, кожен зі своїм `package.json`. Ще одна деталь з частини 2 розділу: якщо в
`package.json` є поле `packageManager` зі значенням npm, кешування вмикається само, без `cache: npm`. У нашому
`package.json` такого поля немає, тож `cache: npm` пишемо явно.

## Playwright: `Setting up CI` і `Continuous Integration`

**Де читати:** [playwright.dev/docs/ci-intro](https://playwright.dev/docs/ci-intro) і
[playwright.dev/docs/ci](https://playwright.dev/docs/ci).

**Що це за тексти.** Перший — вступ: як запустити тести на GitHub Actions і де потім дивитися звіт. Другий — довідник
налаштувань для різних систем CI.

**Якщо часу мало,** у першому прочитайте `Setting up GitHub Actions` і `Viewing the HTML report`, у другому —
`Workers` і `CI configurations › GitHub Actions`.

Робочий процес з `Setting up CI` має ті самі кроки, що наш: `npm ci`, `npx playwright install --with-deps`, `npx
playwright test` і завантаження звіту `actions/upload-artifact` з умовою `if: ${{ !cancelled() }}`. Звіт HTML потім
скачують зі сторінки запуску як архів і відкривають командою `npx playwright show-report`. Розділ `Workers` сторінки
`Continuous Integration` радить у CI один процес-виконавець, бо так кожен тест отримує всі ресурси машини, і
результати стабільніші.

Цей приклад ми запустили дослівно. Налаштування з розділу `Workers` не задає ні `testDir`, ні `testMatch`, тож
Playwright шукає тести поруч з налаштуваннями у файлах `*.spec.ts`. У `spa` такий файл підхопив би і Vitest, тому
скрипт `run.sh` копіює приклад у тимчасову теку. Наш тест чекає секунду. Розділ `Parallelism` документації Playwright
каже, що тести одного файла завжди йдуть по черзі в одному процесі, а паралельно запускаються файли. Тому скрипт кладе
тест у чотири файли, `w1.spec.ts` … `w4.spec.ts`.

Файл `spa/src/lab/f5-d05/docs/playwright.config.ts`, приклад зі сторінки `Continuous Integration` з двома нашими коментарями над імпортом:

```ts
// Дослівний приклад зі сторінки Playwright «Continuous Integration», розділ «Workers». Імпорт devices у прикладі
// не використано, і tsc з ESLint у кроках CI позначили б це помилкою. Два коментарі нижче кажуть обом, що так і
// задумано: якщо колись імпорт почне використовуватися, @ts-expect-error сам стане помилкою і нагадає прибрати його.
/* eslint-disable @typescript-eslint/no-unused-vars */
// @ts-expect-error -- devices з прикладу не використано
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  // Opt out of parallel tests on CI.
  workers: process.env.CI ? 1 : undefined,
});
```

Файл `spa/src/lab/f5-d05/docs/workers.e2e.ts`:

```ts
// Один тест, який чекає секунду. Браузер йому не потрібен: досить побачити, скільки процесів-виконавців
// запускають кілька таких файлів і скільки триває весь прогін.
import { test } from "@playwright/test";

test("чекає секунду", async () => {
  await new Promise((r) => setTimeout(r, 1000));
});
```

Файл `spa/src/lab/f5-d05/docs/run.sh`, запуск з теки `spa`: `bash src/lab/f5-d05/docs/run.sh`:

```bash
#!/usr/bin/env bash
# Запускає дослівний приклад зі сторінки Playwright «Continuous Integration», розділ «Workers», без CI і з CI=true.
# Налаштування з прикладу не задає testMatch, тож Playwright шукає файли *.spec.ts. Такі файли в spa підхопив би
# і Vitest, тому скрипт копіює приклад у тимчасову теку. Тести одного файла Playwright завжди запускає по черзі в
# одному процесі, тож тест покладено в чотири файли: w1.spec.ts … w4.spec.ts. Запуск з теки spa:
#   bash src/lab/f5-d05/docs/run.sh
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
SPA=$(cd "$HERE/../../../.." && pwd)
DIR=$(mktemp -d "${TMPDIR:-/tmp}/pw-docs-XXXXXX")
cp "$HERE/playwright.config.ts" "$DIR/playwright.config.ts"
for n in 1 2 3 4; do cp "$HERE/workers.e2e.ts" "$DIR/w$n.spec.ts"; done
ln -s "$SPA/node_modules" "$DIR/node_modules"
cd "$DIR"
echo "== без CI"
env -u CI npx playwright test --reporter=line | grep -E "Running|passed"
echo "== CI=true"
CI=true npx playwright test --reporter=line | grep -E "Running|passed"
```

Кілька рядків скрипта варто прочитати окремо. `ln -s` створює символьне посилання: тека `node_modules` у тимчасовій
теці лише вказує на справжню теку `spa/node_modules`, тож пакети не копіюються. `env -u CI` запускає команду без
змінної `CI`, навіть якщо вона задана у вашому терміналі. `--reporter=line` просить Playwright друкувати коротко, а
`grep -E "Running|passed"` лишає з виводу два рядки: скільки процесів запущено і скільки тривав прогін.

```text
$ bash src/lab/f5-d05/docs/run.sh
== без CI
Running 4 tests using 4 workers
  4 passed (1.7s)
== CI=true
Running 4 tests using 1 worker
  4 passed (4.6s)
```

Без змінної `CI` Playwright запустив чотири файли чотирма процесами-виконавцями, і весь прогін зайняв 1,7 с. З
`CI=true` вираз `process.env.CI ? 1 : undefined` дав один процес, і ті самі чотири тести пройшли один за одним за 4,6
с. Приклад працює так, як описано. Ціна стабільності видна в числах: на машині CI наскрізні тести йдуть довше.

Приклад має ще одну особливість. Він імпортує `devices` і не використовує його. Для Playwright це нічого не змінює, а
от крок `tsc -b` у CI назвав би це помилкою, бо шаблон Vite вмикає `noUnusedLocals`, а ESLint — помилкою правила
`no-unused-vars`. Тому над імпортом у нашому файлі стоять два коментарі, які кажуть обом інструментам, що так
задумано. Сам код прикладу не змінено.

## Vite: `Command Line Interface`

**Де читати:** [vite.dev/guide/cli](https://vite.dev/guide/cli).

**Що це за текст.** Довідник команд Vite і їхніх прапорців.

**Якщо часу мало,** прочитайте `vite build` і `vite preview` у розділі `Others`.

`vite preview` описано одним абзацом: команда локально показує зібрану версію і не призначена бути сервером для
справжніх користувачів. Вона піднімає сервер у теці збірки, за замовчуванням `dist`, тож перед нею треба запустити
`vite build`. Саме тому в `webServer` наших налаштувань Playwright стоїть `vite build && vite preview`. Для теми дня
корисний і розділ `The public Directory` сторінки `Static Asset Handling`: файли з теки `public` сервер розробки
віддає за кореневою адресою, а збірка копіює їх у корінь `dist` як є. Решту файлів збірка бере, лише коли код їх
імпортує.

## GitHub: `Keeping your actions up to date with Dependabot`

**Де читати:**
[docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/auto-update-actions](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/auto-update-actions).

**Що це за текст.** Коротка інструкція: як попросити Dependabot стежити за версіями дій у ваших робочих процесах.

**Якщо часу мало,** прочитайте `Enabling Dependabot version updates for actions`.

Інструкція має п'ять кроків, і три з них — поля файла `.github/dependabot.yml`: `package-ecosystem: "github-actions"`,
`directory: "/"` і `schedule.interval`. Для дій `directory` завжди `/`: бот сам дивиться в `.github/workflows`. Розділ
`Configuring Dependabot version updates for actions` уточнює, що ці три поля обов'язкові для кожного запису.

## GitHub: `Dependabot options reference`

**Де читати:**
[docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference).

**Що це за текст.** Довідник усіх полів `dependabot.yml`.

**Якщо часу мало,** прочитайте `schedule › interval`, `groups` і `open-pull-requests-limit`.

`schedule › interval` перелічує значення: `daily` — щодня з понеділка по п'ятницю, `weekly` — раз на тиждень, за
замовчуванням у понеділок, `monthly` — першого числа. `groups` пояснює, як скласти кілька оновлень в один запит на
злиття. Ім'я групи має починатися й закінчуватися літерою; `patterns` вибирає пакети за назвою, `update-types` — за
рівнем версії: `major`, `minor`, `patch`. Наша група `minor-and-patch` бере всі пакети, `patterns: ["*"]`, але лише
мінорні оновлення й латки, тож мажорні версії приходять окремими запитами і їх видно. `open-pull-requests-limit` каже,
що за замовчуванням бот тримає відкритими не більше п'яти запитів з оновленнями версій; запити з латками безпеки в це
число не входять.

## Запитання для перевірки

**1. Яку команду виконує GitHub для кроку `run`, якщо поле `shell` не вказано, і яку — з `shell: bash`?**

<details><summary>Відповідь</summary>

`bash -e {0}` і `bash --noprofile --norc -eo pipefail {0}`. Таблиця в розділі `jobs.<job_id>.steps[*].shell`.

</details>

**2. Що кешує `actions/setup-node` з `cache: npm` і чому не `node_modules`?**

<details><summary>Відповідь</summary>

Глобальну теку кешу npm, `~/.npm`. `node_modules` однаково видалить `npm ci`, а кеш теки npm можна використати і для
іншої версії Node.

</details>

**3. Запуск у гілці `feature-a` з запитом на злиття в `main`. Чиї кеші він може відновити?**

<details><summary>Відповідь</summary>

Своєї гілки `feature-a` і гілки `main`. Кеш сусідньої гілки, наприклад `feature-c`, йому недоступний.

</details>

**4. Скільки процесів-виконавців запускає приклад з розділу `Workers` з `CI=true` і скільки без?**

<details><summary>Відповідь</summary>

З `CI=true` — один. Без `CI` — стільки, скільки Playwright вибирає сам; у нашому запуску їх було 4.

</details>

**5. Чому для дій GitHub у `dependabot.yml` пишуть `directory: /`, а для npm у нашому репозиторії — `/spa`?**

<details><summary>Відповідь</summary>

Для дій бот сам дивиться в `.github/workflows`, а для npm шукає `package.json` у вказаній теці, і наш лежить у `spa`.

</details>
