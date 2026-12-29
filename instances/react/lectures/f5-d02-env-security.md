# Лекція. Фаза 5, день 2. Оточення й безпека фронтенду

Учора застосунок схуд. Сьогоднішнє питання інше: що з усього, що ви відправили в браузер, може прочитати чужа людина,
і що може зробити чужий код, якщо потрапить у вашу сторінку. Відповідь на першу половину коротка: прочитати можна все.
Збірка Vite — це файли, які браузер завантажує до себе, і кожен рядок у них видно у вкладці «Джерела» інструментів
розробника. Тому секретів у фронтенд-збірці не існує. Друга половина довша. Атака, яка запускає чужий код у вашій
сторінці, називається XSS, і проти неї в React є кілька захистів, у кожного з яких є межі. Сьогодні ви їх побачите на
запусках. Читання займе близько 75 хвилин у трьох частинах.

Числа й вивід у лекції отримано на React 19.3.1, React Router 8.5.3, Vite 8.3.6, Vitest 5.1.0, DOMPurify 3.5.1 і Node
24.22.0. Сторінки ми відкривали в Chrome 158 без вікна, тобто в браузері, яким керував скрипт.

Практика дня — застосунок «Монети». У заготовці ключ стороннього API цін вшито в збірку, опис монети з CMS іде в
сторінку без очищення, адресу сайту монети взято з даних як є, а токен лежить у `localStorage`. Ви знайдете ключ у
зібраних файлах, приберете кожну з цих проблем і напишете функцію, що перевіряє адреси. Щоб не показувати розв'язку,
лекція бере домашню бібліотеку з попередніх днів.

**Після лекції ви зможете пояснити:**

- чому значення змінної `VITE_*` видно кожному, хто відкрив сайт;
- як знайти значення змінної в зібраних файлах і чому весь об'єкт `import.meta.env` небезпечніший за одну змінну;
- чому опція `define` і зміна префікса `envPrefix` не ховають ключ;
- що таке XSS і що робить React, щоб текст із даних не став кодом;
- коли `dangerouslySetInnerHTML` безпечний і що прибирає DOMPurify;
- які адреси React 19 блокує сам, а які треба перевіряти вам;
- де тримати access-токен і refresh-токен і що з цього захищає від XSS, а що ні;
- чому захищений маршрут у SPA — зручність, а не захист даних.

## Як читати цю лекцію

Лекція довга, тому її поділено на три частини. Кожна частина розрахована на один підхід і містить досліди, які можна
запустити. Між частинами можна зупинитися на годину чи на день: друга і третя частини починають з кількох речень про
те, що з попередніх для них потрібне. Перша і друга частини закінчуються розділом «Що винести з частини N» з кількома
твердженнями, які варто забрати з собою, і короткою зупинкою із запитаннями лише за цією частиною. Третя частина
закінчується запитаннями за всю лекцію.

Час у таблиці пораховано за обсягом тексту, по тисячі символів за хвилину, з округленням до п'яти хвилин угору. У час
першої частини входить вступ лекції і цей розділ, у час третьої розділи від «Як перевірити самому» до кінця. Запуск
дослідів іде понад цей час.

| Частина | Назва | Про що вона | Час | Що ви вмієте після неї |
|---|---|---|---|---|
| 1 | Що потрапляє в збірку | змінні оточення і префікс `VITE_`; три збірки і пошук значень у них; весь об'єкт `import.meta.env`; `define` і `envPrefix`; файли `.env` і режими; куди класти ключ стороннього API | 25 хвилин | знайти значення змінної в зібраних файлах і пояснити, чому ключ стороннього API не можна класти у фронтенд |
| 2 | XSS: текст, HTML і адреси | що таке XSS; екранування JSX; `dangerouslySetInnerHTML`; DOMPurify; адреси з даних і `safeUrl` | 20 хвилин | очистити HTML з даних і перевірити адресу перед `href` |
| 3 | Токени і перевірка коду | access-токен і refresh-токен; дослід зі скриптом нападника в Chrome; захищений маршрут; перевірка коду пошуком; запитання за всю лекцію | 30 хвилин | вибрати місце для токена, пояснити, від чого воно захищає, і перевірити код пошуком |

**Разом на всю лекцію:** 75 хвилин.

## Частина 1 з 3. Що потрапляє в збірку

## Що бачить відвідувач сайту

Коли людина відкриває вашу SPA, браузер завантажує `index.html`, а за ним файли JavaScript зі збірки. Ці файли лежать
на комп'ютері відвідувача, і він може їх прочитати: у Chrome це вкладка «Джерела» (Sources) інструментів розробника,
де є пошук по всіх завантажених файлах. Мініфікація, тобто стискання коду з короткими іменами змінних, читати
незручно, але рядки в ній лишаються тими самими рядками. Ключ `sk-123` після мініфікації так і лишиться `sk-123`.

Звідси правило, з якого починається план дня: секретів у фронтенд-збірці не існує. Секрет — це значення, яке має знати
лише ваш сервер: пароль до бази, ключ платного API, токен адміністратора. Якщо таке значення потрапило в збірку, воно
вже не секрет, бо його отримав кожен відвідувач.

## Змінні оточення і префікс `VITE_`

Змінна оточення — це пара «ім'я = значення», яку програма отримує від операційної системи під час запуску. У терміналі
її задають перед командою, наприклад `VITE_MAP_KEY=map-111 npx vite build`, або кладуть у файл `.env` поруч із
проєктом. Так одна й та сама збірка може брати різні адреси API для тестового і робочого сервера, не змінюючи код.

Vite читає змінні оточення під час збірки і дає коду доступ до них через об'єкт `import.meta.env`. Але не до всіх.
Довідка Vite, сторінка `Env Variables and Modes`, пише, що в код клієнта потрапляють лише змінні з префіксом `VITE_`.
Змінна `DB_PASSWORD` з того самого файла лишиться `undefined`. Причина саме в безпеці: префікс — це ваша явна позначка
«це значення можна показати світу». Та сама сторінка у врізці «Protecting secrets» прямо каже, що змінні `VITE_*` не
мають містити чутливих даних, бо їхні значення вшиваються у вихідний код під час збірки.

Слово «вшиваються» тут буквальне. Під час збірки Vite знаходить у коді вираз `import.meta.env.VITE_MAP_KEY` і замінює
його рядком зі значенням. У зібраному файлі немає звертання до оточення, там стоїть сам рядок. Довідка називає це
статичною заміною: вона робиться один раз, на збірці, а не тоді, коли код працює в браузері.

## Застосунок дослідів

Щоб побачити це на файлах, у теці `spa/src/lab/f5-d02/` лежать кілька маленьких версій однієї сторінки. Налаштування
збірки одне, а режим, який задає прапорець `--mode`, вибирає теку з версією.

Файл `spa/src/lab/f5-d02/vite.config.ts`, налаштування збірок дослідів:

```ts
// Збірки дослідів дня. Режим вибирає одну з п'яти версій, кожна у своїй теці:
//   one — код читає одну змінну VITE_MAP_KEY;
//   whole — код бере весь об'єкт import.meta.env і з нього одну змінну;
//   define — ключ без префікса VITE_ вшито опцією define;
//   app — сторінка книжки з рецензією для дослідів з XSS і токенами;
//   docs — приклад зі сторінки довідника React `Common components`, розділ про dangerouslySetInnerHTML.
// Запуск з теки spa: npx vite build --config src/lab/f5-d02/vite.config.ts --mode one
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const VERSIONS = ["one", "whole", "define", "app", "docs"];

export default defineConfig(({ mode }) => {
  if (!VERSIONS.includes(mode)) throw new Error(`--mode має бути одним з: ${VERSIONS.join(", ")}`);
  return {
    root: `${import.meta.dirname}/${mode}`,
    plugins: [react()],
    // define підставляє текст замість імені під час збірки. Значення беремо зі змінної PRICES_KEY,
    // яка не має префікса VITE_, і саме тому здається «схованою».
    define: mode === "define" ? { __PRICES_KEY__: JSON.stringify(process.env.PRICES_KEY ?? "") } : {},
    preview: { port: 5188, strictPort: true, host: "127.0.0.1" },
    build: {
      outDir: `${import.meta.dirname}/dist/${mode}`,
      emptyOutDir: true,
    },
  };
});
```

Версія `one` читає одну змінну повним виразом. Це звичайний спосіб, яким користуються змінними оточення.

Файл `spa/src/lab/f5-d02/one/index.html`, сторінка, з якої Vite починає збірку версії `one`; у `whole/` і `define/` лежать такі самі:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <title>Збірка one</title>
  </head>
  <body>
    <p id="out"></p>
    <script type="module" src="./main.ts"></script>
  </body>
</html>
```

Файл `spa/src/lab/f5-d02/one/main.ts`:

```ts
// Код читає одну змінну оточення. Vite під час збірки підставляє замість виразу її значення рядком.
const out = document.querySelector("#out")!;
out.textContent = `Ключ карти: ${import.meta.env.VITE_MAP_KEY}`;
```

Версія `whole` показує на екрані те саме, але спершу кладе весь об'єкт `import.meta.env` у змінну `env`, а вже з неї
бере ключ. Такий код часто пишуть, щоб не повторювати довгий вираз.

Файл `spa/src/lab/f5-d02/whole/main.ts`:

```ts
// Той самий результат на екрані, але код спершу кладе весь об'єкт import.meta.env у змінну.
const env = import.meta.env;
const out = document.querySelector("#out")!;
out.textContent = `Ключ карти: ${env.VITE_MAP_KEY}`;
```

Версія `define` ходить до стороннього API цін прямо з браузера і додає до адреси ключ. Ключ підставляє опція `define`
з налаштувань, про яку буде окремий розділ.

Файл `spa/src/lab/f5-d02/define/main.ts`:

```ts
// __PRICES_KEY__ — не змінна, а ім'я, яке Vite замінює текстом з опції define у vite.config.ts.
// Код ходить до стороннього API цін прямо з браузера і додає ключ до адреси.
declare const __PRICES_KEY__: string;
const out = document.querySelector("#out")!;
const res = await fetch(`https://prices.example/v1/btc?key=${__PRICES_KEY__}`);
out.textContent = `Ціна: ${await res.text()}`;
```

Останній файл першої частини шукає рядки в усіх зібраних файлах. Він робить те саме, що пошук у вкладці «Джерела»,
тільки для трьох збірок одразу.

Файл `spa/src/lab/f5-d02/find-in-dist.ts`, запуск з теки `spa` після збірок: `node src/lab/f5-d02/find-in-dist.ts map-111 adm-222 db-333 pk-444`:

```ts
/// <reference types="node" />
// Шукає рядки в усіх файлах зібраних версій, як пошук у вкладці «Джерела» браузера.
// Запуск з теки spa: node src/lab/f5-d02/find-in-dist.ts map-111 adm-222 db-333 pk-444
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join, relative } from "node:path";

const dist = join(import.meta.dirname, "dist");
const needles = process.argv.slice(2);

function* files(dir: string): Generator<string> {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) yield* files(path);
    else yield path;
  }
}

for (const version of ["one", "whole", "define"]) {
  const dir = join(dist, version);
  if (!existsSync(dir)) continue;
  const found = new Map<string, string[]>();
  for (const file of files(dir)) {
    const text = readFileSync(file, "utf8");
    for (const needle of needles) if (text.includes(needle)) found.set(needle, [...(found.get(needle) ?? []), relative(dir, file)]);
  }
  console.log(`збірка ${version}:`);
  for (const needle of needles) console.log(`  ${needle.padEnd(8)} ${found.has(needle) ? "знайдено в " + found.get(needle)!.join(", ") : "немає"}`);
}
```

## Три збірки і пошук

Тепер зберемо всі три версії з чотирма змінними в оточенні. Дві з них мають префікс `VITE_`: публічний ключ карти
`VITE_MAP_KEY` і токен адміністратора `VITE_ADMIN_TOKEN`, який хтось поклав у той самий файл `.env`. Дві не мають:
пароль до бази `DB_PASSWORD` і ключ API цін `PRICES_KEY`. Команда `export` у bash задає змінні для всіх наступних
команд цього термінала.

Команди для термінала, з теки `spa`:

```bash
export VITE_MAP_KEY=map-111 VITE_ADMIN_TOKEN=adm-222 DB_PASSWORD=db-333 PRICES_KEY=pk-444
npx vite build --config src/lab/f5-d02/vite.config.ts --mode one
npx vite build --config src/lab/f5-d02/vite.config.ts --mode whole
npx vite build --config src/lab/f5-d02/vite.config.ts --mode define
node src/lab/f5-d02/find-in-dist.ts map-111 adm-222 db-333 pk-444
```

```text
$ npx vite build --config src/lab/f5-d02/vite.config.ts --mode one
vite v8.3.6 building client environment for one...
transforming...
✓ 4 modules transformed.
rendering chunks...
computing gzip size...
src/lab/f5-d02/dist/one/index.html                0.24 kB │ gzip: 0.19 kB
src/lab/f5-d02/dist/one/assets/index-HxKu9kmq.js  0.75 kB │ gzip: 0.45 kB
✓ built in 54ms
$ npx vite build --config src/lab/f5-d02/vite.config.ts --mode whole
vite v8.3.6 building client environment for whole...
transforming...
✓ 4 modules transformed.
rendering chunks...
computing gzip size...
src/lab/f5-d02/dist/whole/index.html                0.24 kB │ gzip: 0.20 kB
src/lab/f5-d02/dist/whole/assets/index-CD9lV20T.js  0.86 kB │ gzip: 0.54 kB
✓ built in 51ms
$ npx vite build --config src/lab/f5-d02/vite.config.ts --mode define
vite v8.3.6 building client environment for define...
transforming...
✓ 4 modules transformed.
rendering chunks...
computing gzip size...
src/lab/f5-d02/dist/define/index.html                0.24 kB │ gzip: 0.20 kB
src/lab/f5-d02/dist/define/assets/index-CRgccz2K.js  0.80 kB │ gzip: 0.48 kB
✓ built in 49ms
$ node src/lab/f5-d02/find-in-dist.ts map-111 adm-222 db-333 pk-444
збірка one:
  map-111  знайдено в assets/index-HxKu9kmq.js
  adm-222  немає
  db-333   немає
  pk-444   немає
збірка whole:
  map-111  знайдено в assets/index-CD9lV20T.js
  adm-222  знайдено в assets/index-CD9lV20T.js
  db-333   немає
  pk-444   немає
збірка define:
  map-111  немає
  adm-222  немає
  db-333   немає
  pk-444   знайдено в assets/index-CRgccz2K.js
```

Те саме можна знайти без нашого скрипта, звичайним `grep`. Прапорець `-r` шукає в усіх файлах теки, `-l` друкує лише
назви файлів, у яких знайдено рядок.

```text
$ grep -rl map-111 dist
dist/whole/assets/index-CD9lV20T.js
dist/one/assets/index-HxKu9kmq.js
```

Розберемо, що показав пошук. У версії `one` знайдено лише ключ карти: його код і читає. Пароль до бази `db-333` не
потрапив нікуди, бо в імені немає префікса `VITE_`. Це добра новина: Vite справді не віддає в браузер змінні без
префікса, поки ви йому цього не дозволили. Інші два рядки пошуку потребують окремих розділів.

## Весь об'єкт `import.meta.env`

У версії `whole` знайдено не лише ключ карти, а й токен адміністратора `adm-222`, хоча код його не читає. Подивимось,
що стоїть у зібраному файлі навколо цього значення:

```text
$ grep -o '.\{60\}adm-222.\{40\}' src/lab/f5-d02/dist/whole/assets/*.js
RL:`/`,DEV:!1,MODE:`whole`,PROD:!0,SSR:!1,VITE_ADMIN_TOKEN:`adm-222`,VITE_MAP_KEY:`map-111`},t=document.que
```

Коли код звертається до одної змінної повним виразом, Vite підставляє лише її значення. Коли ж код бере весь об'єкт
`import.meta.env`, Vite мусить підставити весь об'єкт, бо не знає, які властивості з нього прочитають далі. І він
підставляє об'єкт з усіма змінними `VITE_`, які знайшов в оточенні збірки, а також службовими `MODE`, `DEV`, `PROD`,
`SSR` і `BASE_URL`. Довідка Vite про таку поведінку прямо не пише; ми побачили її на запуску.

Висновок для роботи: змінна з префіксом `VITE_` потрапить у збірку, навіть якщо ваш код її не читає, достатньо одного
місця, де хтось узяв весь об'єкт. Тому в файлах `.env` фронтенд-проєкту з префіксом `VITE_` лежить лише те, що не
шкода показати.

## `define` і `envPrefix`: ті самі двері

Ключ `pk-444` знайдено у версії `define`, хоча в його імені немає префікса `VITE_`. Подивіться на налаштування: опція
`define` у `vite.config.ts` каже Vite замінити ім'я `__PRICES_KEY__` у коді текстом, який вийшов з
`JSON.stringify(process.env.PRICES_KEY)`. Налаштування виконуються в Node, тож бачать усі змінні процесу, і префікс
тут нічого не вирішує. `define` — звичайна текстова заміна на збірці, тому в зібраному файлі стоїть сам ключ.

Друга така двері — опція `envPrefix`. Вона змінює префікс, за яким Vite вибирає змінні для `import.meta.env`. Якщо
написати `envPrefix: ["VITE_", "PRICES_"]`, змінна `PRICES_KEY` стане доступною в коді і так само вшиється в збірку.
Довідка Vite у розділі `envPrefix` попереджає, що порожній префікс відкрив би всі змінні, і на такий рядок Vite кидає
помилку. Шпаргалка OWASP про безпеку React у розділі про змінні оточення радить переглядати саме ці дві опції, бо вони
змінюють, які значення доходять до збірки. Пастка практики показує цей випадок на «Монетах».

Під час першої спроби версії `define` ми натрапили ще на одну дрібницю. Код друкував лише довжину ключа,
`__PRICES_KEY__.length`, і збирач обчислив її заздалегідь: у файлі стояло число 6, а самого ключа не було. Пошук
нічого не знайшов, але це не означає, що ключ можна класти туди, де його використовують по-справжньому. Щойно код
відправить ключ у запит, рядок з'явиться у збірці, як і показав остаточний запуск.

## Файли `.env` і режими

Набирати змінні в терміналі перед кожною збіркою незручно, тому Vite читає їх і з файлів. Довідка перелічує чотири
імена, які Vite шукає в теці проєкту:

```text
.env                # завжди
.env.local          # завжди, у git не потрапляє
.env.[mode]         # лише в режимі [mode], наприклад .env.production
.env.[mode].local   # лише в режимі [mode], у git не потрапляє
```

Режим — це назва, яку збірка отримує прапорцем `--mode`. Без прапорця `vite build` працює в режимі `production`, а
сервер розробки в режимі `development`. Якщо змінна є в кількох файлах, перемагає файл для режиму, а серед двох
однакових — той, що з `.local`. Змінна, задана в терміналі перед командою, сильніша за всі файли. Блок теорії «Які
файли `.env` читає Vite» показує цей порядок на запуску функції `loadEnv`.

Слово `.local` у назві означає «лише на цьому комп'ютері». Довідка радить додати `*.local` у `.gitignore`, щоб такі
файли не потрапили в репозиторій. Для бекенду це справжнє місце для секретів на вашій машині. Для фронтенду ні: якщо
змінна в `.env.local` має префікс `VITE_`, вона все одно вшиється в збірку. Файл не потрапить у git, а значення
потрапить до кожного відвідувача.

## Куди тоді класти ключ стороннього API

Візьмемо типовий випадок. Сторінка показує ціни монет, а ціни дає сторонній сервіс за платним ключем. Якщо браузер
ходить до сервісу сам, ключ має бути в браузері, і будь-хто скопіює його та витратить ваш ліміт. Тому запит із ключем
іде через ваш бекенд:

```text
браузер ──GET /api/prices/btc──▶ ваш бекенд ──GET …?key=sk-…──▶ сторонній API
        ◀────── {"price": …} ───            ◀────── ціна ──────
```

Браузер питає свій сервер за адресою без ключа. Сервер бере ключ зі своєї змінної оточення, яку бачить лише він, іде
до стороннього API і повертає браузеру саму ціну. Довідка Vite у тій самій врізці «Protecting secrets» пропонує саме
це: бекенд-сервер або безсерверні функції. У практиці дня роль бекенду грає маленький плагін у `vite.config.ts` уроку,
який відповідає на `/api/prices/<id>`.

Бувають і ключі, які сервіс сам називає публічними, наприклад ключ вбудованої карти. Їх кладуть у `VITE_*` свідомо,
знаючи, що їх побачать усі. Відрізнити такий ключ від секретного допомагає документація сервісу; якщо в ній про
публічність нічого не сказано, ключ вважають секретним.

## Що винести з частини 1

- Усе, що потрапило в збірку, читає кожен відвідувач; секретів у фронтенд-збірці не існує.
- Vite вшиває значення змінних `VITE_*` у код під час збірки; змінні без префікса в код не потрапляють, поки ви не
  відкрили їм двері.
- Весь об'єкт `import.meta.env` у коді вшиває всі змінні `VITE_`, а не лише ту, яку читають.
- `define` і `envPrefix` відкривають двері для будь-якої змінної, тож ключ «без префікса» так само опиняється в
  збірці.
- Ключ платного API живе на бекенді, а браузер питає бекенд.

## Зупинка після частини 1: перевірте себе

**1. У `.env.local` лежить `VITE_STRIPE_SECRET=sk_live_…`, і файл не потрапляє в git. Чи безпечно це?**

<details><summary>Відповідь</summary>

Ні. Файл справді лишиться на вашому комп'ютері, але префікс `VITE_` означає, що значення вшиється в збірку, якщо код
його прочитає або візьме весь `import.meta.env`. Після викоту ключ побачить кожен відвідувач.

</details>

**2. Код читає лише `import.meta.env.VITE_API_URL`. Чи потрапить у збірку `VITE_DEBUG_TOKEN` з того самого файла?**

<details><summary>Відповідь</summary>

Поки код звертається до змінних повним виразом, не потрапить, як у збірці `one`. Але досить одного місця, де хтось
візьме весь об'єкт `import.meta.env`, і потрапить, як у збірці `whole`.

</details>

**3. Чому `define: { __KEY__: JSON.stringify(process.env.KEY) }` не ховає ключ?**

<details><summary>Відповідь</summary>

`define` замінює ім'я `__KEY__` у коді текстом значення під час збірки. Префікс тут не перевіряється, тож у зібраному
файлі стоїть сам ключ, як у збірці `define`.

</details>

## Частина 2 з 3. XSS: текст, HTML і адреси

З першої частини тут потрібна одна думка: усе, що лежить у збірці, бачить кожен відвідувач, тому секрети живуть на
сервері. Друга частина про іншу загрозу. Вона не читає ваші файли, а запускає чужий код усередині вашої сторінки. Тоді
чужий код бачить те саме, що бачить ваш: дані на екрані, сховища браузера, токени, які застосунок тримає в доступних
місцях.

## Що таке XSS

XSS, від англійського cross-site scripting, — це атака, у якій нападник змушує сторінку виконати його код. Найчастіше
це відбувається так. Застосунок показує дані, які ввела інша людина: відгук, коментар, опис товару, ім'я профілю.
Нападник вписує в такі дані не текст, а розмітку з кодом. Якщо застосунок вставляє ці дані в сторінку як HTML, браузер
розбирає розмітку і виконує код. Код працює з правами вашої сторінки: читає те, що вона може читати, і робить запити
від імені користувача.

Шпаргалка OWASP про запобігання XSS у розділі `Framework Security` каже, що сучасні фреймворки зменшують кількість
таких помилок, бо самі екранують дані. Але вона ж перелічує місця, де захист фреймворку закінчується, і серед перших
там стоять `dangerouslySetInnerHTML` без очищення HTML і неперевірені адреси. Саме ці два місця розберемо далі.

## JSX екранує текст

Почнемо з того, що React робить сам. Рядок у фігурних дужках JSX, як `<p>{review}</p>`, React кладе в сторінку як
текст. Якщо в рядку є символи `<` і `>`, вони стають видимими символами, а не початком тегу. Це називається
екрануванням: спеціальні символи HTML записуються так, щоб браузер показав їх, а не розібрав. Дослід порівнює цей
спосіб із `dangerouslySetInnerHTML` на одному й тому самому рядку з атакою.

Файл `spa/src/lab/f5-d02/escape.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f5-d02/escape.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
import { render } from "@testing-library/react";
import { expect, test } from "vitest";

// Той самий рядок рецензії двома способами: як текст у JSX і як HTML через dangerouslySetInnerHTML.
const review = `<img src="x" onerror="alert('попався')">`;

test("JSX показує рядок як текст", () => {
  const { container } = render(<p>{review}</p>);
  console.log("HTML сторінки:", container.innerHTML);
  console.log("елементів img:", container.querySelectorAll("img").length);
  expect(container.querySelector("img")).toBeNull();
});

test("dangerouslySetInnerHTML розбирає рядок як розмітку", () => {
  const { container } = render(<p dangerouslySetInnerHTML={{ __html: review }} />);
  console.log("HTML сторінки:", container.innerHTML);
  console.log("атрибут onerror:", container.querySelector("img")?.getAttribute("onerror"));
  expect(container.querySelector("img")).not.toBeNull();
});
```

```text
$ npx vitest run src/lab/f5-d02/escape.test.tsx --reporter=verbose --disable-console-intercept
HTML сторінки: <p>&lt;img src="x" onerror="alert('попався')"&gt;</p>
елементів img: 0
HTML сторінки: <p><img src="x" onerror="alert('попався')"></p>
атрибут onerror: alert('попався')
 ✓ src/lab/f5-d02/escape.test.tsx > JSX показує рядок як текст
 ✓ src/lab/f5-d02/escape.test.tsx > dangerouslySetInnerHTML розбирає рядок як розмітку
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

У першому тесті `innerHTML` абзацу містить `&lt;img`: це запис символу `<` як тексту, і елемента `img` у сторінці
немає. Відвідувач побачить на екрані рядок з кутовими дужками, і нічого не виконається. У другому тесті браузер
розібрав той самий рядок як розмітку: з'явився елемент `img` з атрибутом `onerror`. Атрибут `onerror` містить код,
який браузер виконує, коли зображення не завантажилось. Адреса `x` не існує, тож у справжньому браузері код виконався
б одразу. jsdom, імітація браузера всередині Node, зображень не вантажить, тому тут виконання немає, а в Chrome воно
буде, і далі ви його побачите.

Звідси перше правило з плану: дані з будь-якого джерела показують як текст у JSX. Це захист, який нічого не коштує і
нічого не вимагає.

## `dangerouslySetInnerHTML`

Іноді текст не підходить. Рецензія з редактора з форматуванням має жирний шрифт і абзаци, опис товару з CMS має списки
й посилання. CMS, від content management system, — це програма, у якій редактори пишуть тексти сайту без програміста.
Такі дані приходять як HTML, і показати їх як текст означає показати теги. Для цього в React є проп
`dangerouslySetInnerHTML`.

Довідник React, сторінка `Common components (e.g. <div>)`, розділ про цей проп, пояснює три речі. Перша: значення — не
рядок, а об'єкт з ключем `__html`. Це навмисно, щоб випадково передати сюди рядок було неможливо. Друга: об'єкт
`{__html}` радять створювати якомога ближче до місця, де HTML отримано й очищено, а не прямо в розмітці. Тоді в коді
одразу видно, яка змінна містить HTML і звідки він узявся. Третя: HTML із ненадійного джерела треба очищати. На тій
самій сторінці є приклад, де вміст «з бази» — це саме зображення з `onerror`, і розбір читання дня запускає його в
Chrome.

## DOMPurify: очищення HTML

Очищення HTML — це розбір розмітки і викидання з неї всього, що може виконати код: тегів `script`,
атрибутів-обробників на кшталт `onerror` і `onclick`, адрес зі схемою `javascript:`. Робити це регулярними виразами не
можна. Перелік OWASP Proactive Controls, розділ C3 про перевірку вхідних даних, пояснює чому: регулярні вирази
недостатньо виразні, щоб розібрати HTML5 так, як його розбирає браузер. Шпаргалка про запобігання XSS у розділі `HTML
Sanitization` радить бібліотеку DOMPurify.

DOMPurify — бібліотека для браузера, яка розбирає HTML засобами самого браузера і лишає лише дозволені теги й
атрибути. Її ставлять командою `npm install dompurify` з теки `spa`. Виконайте її перед дослідами цієї частини; у
практиці стоїть та сама команда, і вдруге її запускати не треба. Головна функція одна: `DOMPurify.sanitize(брудний)`
повертає очищений рядок HTML. Дослід проганяє через неї вісім фрагментів, щоб побачити, що вона прибирає, а що лишає.

Файл `spa/src/lab/f5-d02/purify.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f5-d02/purify.test.ts --reporter=verbose --disable-console-intercept`:

```ts
import DOMPurify from "dompurify";
import { test } from "vitest";

// Що DOMPurify 3.5.1 з налаштуваннями за замовчуванням лишає, а що прибирає.
const samples = [
  `<img src="x" onerror="alert(1)">`,
  `<script>alert(1)</script><b>жирний</b>`,
  `<a href="javascript:alert(1)">посилання</a>`,
  `<a href="data:text/html,привіт">посилання</a>`,
  `<a href="https://books.example" target="_blank">посилання</a>`,
  `<p style="color: red" onclick="steal()">текст</p>`,
  `<svg><g onload="alert(1)"></g></svg>`,
  `<form action="https://evil.example"><input name="q"></form>`,
];

test("DOMPurify.sanitize", () => {
  for (const dirty of samples) console.log(`${dirty}\n  → ${DOMPurify.sanitize(dirty)}`);
});
```

```text
$ npx vitest run src/lab/f5-d02/purify.test.ts --reporter=verbose --disable-console-intercept
<img src="x" onerror="alert(1)">
  → <img src="x">
<script>alert(1)</script><b>жирний</b>
  → <b>жирний</b>
<a href="javascript:alert(1)">посилання</a>
  → <a>посилання</a>
<a href="data:text/html,привіт">посилання</a>
  → <a>посилання</a>
<a href="https://books.example" target="_blank">посилання</a>
  → <a href="https://books.example">посилання</a>
<p style="color: red" onclick="steal()">текст</p>
  → <p style="color: red">текст</p>
<svg><g onload="alert(1)"></g></svg>
  → <svg><g></g></svg>
<form action="https://evil.example"><input name="q"></form>
  → <form action="https://evil.example"><input name="q"></form>
 ✓ src/lab/f5-d02/purify.test.ts > DOMPurify.sanitize
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Перші чотири рядки показують те, заради чого DOMPurify ставлять. Атрибут `onerror` зник, а саме зображення лишилося.
Тег `script` зник разом із вмістом, а жирний текст лишився. Посилання зі схемами `javascript:` і `data:` втратили
атрибут `href` і стали просто текстом. Обробник `onload` усередині SVG теж зник.

Решта рядків показує, де DOMPurify поводиться не так, як можна чекати. Атрибут `target="_blank"` зник з цілком
безпечного посилання: якщо ваші описи мають відкривати посилання в новій вкладці, DOMPurify за замовчуванням цього не
дозволить, і налаштування доведеться змінити. Атрибут `style` лишився. Форма з адресою чужого сервера лишилася
повністю: DOMPurify прибирає код, а не будь-яку розмітку, тож форма, яка відправить введене на інший сервер, для неї
не є кодом. Якщо в описах не потрібні форми, їх забороняють налаштуванням. Шпаргалка OWASP про безпеку React додає ще
одну опцію, `SANITIZE_NAMED_PROPS: true`, яка захищає від підміни змінних сторінки через атрибути `id` і `name`.

У шпаргалці OWASP про очищення є ще два застереження, і обидва стосуються вашого коду, а не бібліотеки. Якщо змінити
рядок після очищення, наприклад підставити в нього щось, очищення втрачає сенс: підставлене вже ніхто не перевірив. І
саму DOMPurify треба оновлювати, бо браузери змінюються, і способи обійти очищення знаходять регулярно. Перше
застереження в практиці дня стало пасткою з підстановкою пари монети.

## Адреси з даних

Друге місце, де закінчується захист фреймворку, — адреси. Посилання `<a href={author.site}>` виглядає невинно, але
адреса може мати схему `javascript:`. Тоді клацання по посиланню виконає код, записаний після двокрапки. Шпаргалка
OWASP про безпеку React пише, що React 19 блокує адреси `javascript:` у кількох атрибутах і замінює їх адресою, яка
кидає помилку при переході. Вона ж пише, що інші схеми React не перевіряє. Дослід проганяє дев'ять адрес через React і
через нашу функцію перевірки.

Файл `spa/src/lab/f5-d02/safe-url.ts`:

```ts
// Перевірка адреси з даних перед тим, як покласти її в href: пропускаємо лише http: і https:.
// Повертаємо нормалізовану адресу (url.href), щоб у сторінку потрапило саме те, що ми перевірили.
const ALLOWED = ["http:", "https:"];

export function safeUrl(raw: string, base = "https://books.example/"): string | null {
  try {
    const url = new URL(raw, base);
    return ALLOWED.includes(url.protocol) ? url.href : null;
  } catch {
    // new URL кидає помилку, коли з рядка не виходить адреса, наприклад "http://".
    return null;
  }
}
```

`new URL(raw, base)` розбирає рядок як адресу так само, як це зробив би браузер. Другий аргумент потрібен для
відносних адрес на кшталт `/authors/7`: від нього рахують повну адресу. Якщо з рядка не виходить адреса, `new URL`
кидає помилку, і функція повертає `null`. Далі перевіряється властивість `protocol`, тобто схема разом з двокрапкою.
Функція повертає не вхідний рядок, а `url.href`, нормалізований запис адреси: шпаргалка OWASP радить класти в сторінку
саме те значення, яке перевірили.

Файл `spa/src/lab/f5-d02/urls.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f5-d02/urls.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
import { render } from "@testing-library/react";
import { test } from "vitest";
import { safeUrl } from "./safe-url.ts";

// Адреси, які могли прийти з даних: від відвідувача, з бази, з чужого API.
const urls = [
  "https://books.example/authors/7",
  "/authors/7",
  "javascript:alert(1)",
  "JaVaScRiPt:alert(1)",
  " \tjavascript:alert(1)",
  "data:text/html,<script>alert(1)</script>",
  "vbscript:msgbox(1)",
  "//evil.example/login",
  "http://",
];

test("що React 19 кладе в href сам", () => {
  for (const url of urls) {
    const { container, unmount } = render(<a href={url}>сайт</a>);
    console.log(`${JSON.stringify(url)}\n  → ${JSON.stringify(container.querySelector("a")!.getAttribute("href"))}`);
    unmount();
  }
});

test("що повертає safeUrl", () => {
  for (const url of urls) console.log(`${JSON.stringify(url)}\n  → ${JSON.stringify(safeUrl(url))}`);
});
```

```text
$ npx vitest run src/lab/f5-d02/urls.test.tsx --reporter=verbose --disable-console-intercept
"https://books.example/authors/7"
  → "https://books.example/authors/7"
"/authors/7"
  → "/authors/7"
"javascript:alert(1)"
  → "javascript:throw new Error('React has blocked a javascript: URL as a security precaution.')"
"JaVaScRiPt:alert(1)"
  → "javascript:throw new Error('React has blocked a javascript: URL as a security precaution.')"
" \tjavascript:alert(1)"
  → "javascript:throw new Error('React has blocked a javascript: URL as a security precaution.')"
"data:text/html,<script>alert(1)</script>"
  → "data:text/html,<script>alert(1)</script>"
"vbscript:msgbox(1)"
  → "vbscript:msgbox(1)"
"//evil.example/login"
  → "//evil.example/login"
"http://"
  → "http://"
"https://books.example/authors/7"
  → "https://books.example/authors/7"
"/authors/7"
  → "https://books.example/authors/7"
"javascript:alert(1)"
  → null
"JaVaScRiPt:alert(1)"
  → null
" \tjavascript:alert(1)"
  → null
"data:text/html,<script>alert(1)</script>"
  → null
"vbscript:msgbox(1)"
  → null
"//evil.example/login"
  → "https://evil.example/login"
"http://"
  → null
 ✓ src/lab/f5-d02/urls.test.tsx > що React 19 кладе в href сам
 ✓ src/lab/f5-d02/urls.test.tsx > що повертає safeUrl
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

Перший тест показує, що React 19.3.1 справді ловить `javascript:` у будь-якому написанні: великими й малими літерами,
з пробілом і табуляцією на початку. На місці такої адреси стоїть `javascript:throw new Error('React has blocked a
javascript: URL as a security precaution.')`, тож клацання кине помилку, а не виконає код нападника. Але адреса
`data:text/html,…` пройшла як є. Така адреса містить цілий документ HTML. Chrome 158 у нашому запуску клацання по
такому посиланню заблокував і написав у консоль `Not allowed to navigate top frame to data URL`, але це поведінка
одного браузера, а не вашого коду, і покладатися на неї для адреси з даних не варто. `vbscript:` і адреса без схеми
`//evil.example/login` теж пройшли.

Другий тест показує `safeUrl`. Усе, що не `http:` чи `https:`, стало `null`, а відносна адреса стала повною. Зверніть
увагу на `//evil.example/login`: функція її пропустила і дописала `https:`. Схема тут справді дозволена, просто сервер
чужий. Шпаргалка OWASP прямо каже, що перевірка схеми не встановлює, що сайт надійний. Якщо посилання мають вести лише
на ваші сайти, до перевірки схеми додають перелік дозволених доменів.

Перевірка «дозволити лише відоме» називається білим списком, а «заборонити відоме погане» — чорним. План дня просить
саме білий список, і пастка практики показує, що буває з чорним.

## Що винести з частини 2

- XSS — це чужий код, який виконується у вашій сторінці з її правами.
- Текст у JSX React екранує сам; `dangerouslySetInnerHTML` кладе в сторінку HTML як є, разом з обробниками на кшталт
  `onerror`.
- HTML з даних спершу очищає DOMPurify, а після очищення рядок уже не змінюють.
- React 19 блокує лише `javascript:` в адресах; `data:`, `vbscript:` і чужі домени лишаються на вас.
- Адресу з даних пропускають через білий список схем і кладуть у сторінку нормалізований запис.

## Зупинка після частини 2: перевірте себе

**1. Відгук відвідувача показано як `<p>{review}</p>`. Чи може в ньому спрацювати `onerror`?**

<details><summary>Відповідь</summary>

Ні. React кладе рядок як текст, і `<img …>` у ньому стає видимими символами, а не елементом, як у першому тесті
досліду з екрануванням.

</details>

**2. Що DOMPurify зробить з `<a href="javascript:alert(1)">посилання</a>`?**

<details><summary>Відповідь</summary>

Прибере атрибут `href` і лишить `<a>посилання</a>`: текст без переходу.

</details>

**3. Чому `safeUrl` пропустила `//evil.example/login`?**

<details><summary>Відповідь</summary>

Бо після розбору це адреса зі схемою `https:`, а функція перевіряє лише схему. Що сервер чужий, вона не знає; для
цього до перевірки схеми додають перелік дозволених доменів.

</details>

## Частина 3 з 3. Токени і перевірка коду

З перших двох частин тут потрібні дві думки. Усе, що лежить у збірці, бачить кожен відвідувач, тому секрети живуть на
сервері. А XSS — це чужий код у вашій сторінці, і головний захист від нього — не дати йому виконатися: текст у JSX,
HTML через DOMPurify, адреси через білий список. Третя частина про те, що чужий код шукає, якщо все ж виконався, і як
місце для токена зменшує шкоду.

## Токени: де їх тримати

Тепер про те, що XSS шукає в першу чергу. Коли користувач увійшов, сервер дає застосунку токен — рядок, який доводить
серверу, що запит іде від цього користувача. Курс бере модель, спільну для планів React, NestJS і Next.js; сервер до
неї будує план NestJS у фазі про авторизацію. Токенів два.

Короткий access-токен живе кілька хвилин. Сервер віддає його в тілі відповіді, застосунок тримає його в пам'яті, тобто
у змінній JavaScript, і додає до кожного запиту заголовком `Authorization: Bearer …`. Довгий refresh-токен живе дні чи
тижні. Сервер кладе його в куку з прапорцем `HttpOnly`. Кука — це запис, який браузер зберігає для сайту і сам додає
до кожного запиту на цей сайт. Прапорець `HttpOnly` означає, що JavaScript сторінки цієї куки не бачить: її немає в
`document.cookie`. Коли access-токен закінчився, застосунок просить новий у сервера, і браузер сам додає до цього
запиту куку з refresh-токеном.

Шпаргалка OWASP з керування сесіями пише без застережень: не зберігайте токени автентифікації, ідентифікатори сесій,
JWT, refresh-токени чи будь-які облікові дані в `localStorage` або `sessionStorage`. Причина та сама, з якої почалась
частина: ці сховища доступні будь-якому JavaScript сторінки, тож одна вразливість XSS віддає всі токени.

Сервер дослідів реалізує цю модель у найпростішому вигляді. Він видає токени з лічильником, щоб у виводі було видно,
який з них який.

Файл `spa/src/lab/f5-d02/server.ts`, запуск з теки `spa` після збірки версії `app`: `node src/lab/f5-d02/server.ts`:

```ts
/// <reference types="node" />
// Сервер дослідів з XSS і токенами: віддає зібрану версію app, «API» книжок і скрипт нападника.
// Запуск з теки spa після збірки: node src/lab/f5-d02/server.ts
import { existsSync, readFileSync } from "node:fs";
import { createServer } from "node:http";
import { extname, join } from "node:path";
import { BOOKS } from "./books.ts";

const root = join(import.meta.dirname, "dist", "app");
const TYPES: Record<string, string> = { ".html": "text/html; charset=utf-8", ".js": "text/javascript" };
let issued = 0;

createServer((req, res) => {
  const url = new URL(req.url ?? "/", "http://localhost");
  const json = (status: number, body: unknown, headers: Record<string, string | string[]> = {}) =>
    res.writeHead(status, { "Content-Type": "application/json", ...headers }).end(JSON.stringify(body));

  if (req.method === "POST" && url.pathname === "/api/login") {
    // refresh-токен — у куці HttpOnly: JavaScript сторінки її не бачить, але браузер сам шле її на сервер.
    // Кука theme — звичайна, для порівняння.
    issued += 1;
    return json(200, { accessToken: `acc-${issued}` }, {
      "Set-Cookie": [`refresh=r-${issued}; HttpOnly; SameSite=Strict; Path=/`, "theme=dark; Path=/"],
    });
  }
  if (req.method === "POST" && url.pathname === "/api/refresh") {
    // Обмін refresh-токена з куки на новий access-токен у тілі відповіді.
    if (!/\brefresh=r-\d+/.test(req.headers.cookie ?? "")) return json(401, { error: "немає refresh-токена" });
    issued += 1;
    return json(200, { accessToken: `acc-${issued}` });
  }
  const book = url.pathname.match(/^\/api\/books\/(\d+)$/);
  if (book) {
    // Дані закриває сервер: без заголовка Authorization з access-токеном відповідь 401.
    if (!/^Bearer acc-\d+$/.test(req.headers.authorization ?? "")) return json(401, { error: "потрібен вхід" });
    return json(200, BOOKS.find((b) => b.id === Number(book[1])) ?? null);
  }
  const path =
    url.pathname === "/evil/steal.js"
      ? join(import.meta.dirname, "attacker", "steal.js")
      : url.pathname !== "/" && existsSync(join(root, url.pathname))
        ? join(root, url.pathname)
        : join(root, "index.html");
  res.writeHead(200, { "Content-Type": TYPES[extname(path)] ?? "application/octet-stream", "Cache-Control": "no-store" });
  res.end(readFileSync(path));
}).listen(5187, "127.0.0.1", () => console.log("сервер дослідів: http://127.0.0.1:5187/"));
```

Перевірте сервер без браузера. Перша команда просить книжку без токена, друга входить. Прапорець `-i` у `curl` друкує
заголовки відповіді, `-X POST` задає метод запиту.

```text
$ curl -i http://127.0.0.1:5187/api/books/1
HTTP/1.1 401 Unauthorized
Content-Type: application/json

{"error":"потрібен вхід"}

$ curl -i -X POST http://127.0.0.1:5187/api/login
HTTP/1.1 200 OK
Content-Type: application/json
Set-Cookie: refresh=r-1; HttpOnly; SameSite=Strict; Path=/
Set-Cookie: theme=dark; Path=/

{"accessToken":"acc-1"}
```

Без заголовка `Authorization` сервер відповів `401 Unauthorized`. Вхід повернув access-токен у тілі і дві куки в
заголовках `Set-Cookie`: `refresh` з прапорцем `HttpOnly` і звичайну `theme`.

## Що бачить скрипт нападника: дослід у Chrome

Тепер зберемо все разом у справжньому браузері. Сторінка книжки показує рецензію, яку написав відвідувач у редакторі з
форматуванням. Останній тег рецензії — атака: зображення з неіснуючою адресою, чий `onerror` вантажить скрипт
нападника.

Файл `spa/src/lab/f5-d02/books.ts`:

```ts
// Дані «з бази». Рецензію написав відвідувач у редакторі з форматуванням, тож вона приходить як HTML.
// Останній тег рецензії — атака: зображення з неіснуючою адресою, чий обробник onerror вантажить скрипт нападника.
export type Book = { id: number; title: string; reviewHtml: string; authorSite: string };

export const BOOKS: Book[] = [
  {
    id: 1,
    title: "Кобзар",
    reviewHtml:
      "<p>Перечитую <b>щороку</b>.</p>" + `<img src="x" onerror="import('/evil/steal.js')">`,
    authorSite: "javascript:alert('сайт автора')",
  },
];
```

Сторінка вміє працювати в двох режимах для рецензії і двох для токена, щоб порівняти їх на одному коді. Режим задають
параметри адреси: `?html=raw` вставляє рецензію без очищення, `?store=local` кладе токен у `localStorage`.

Файл `spa/src/lab/f5-d02/app/auth.ts`:

```ts
// Де застосунок тримає короткий access-токен. Режим задає адреса сторінки, щоб порівняти два способи:
//   ?store=local — у localStorage, звідки його прочитає будь-який скрипт сторінки;
//   без параметра — у змінній модуля, тобто лише в пам'яті цієї вкладки.
const useLocal = new URLSearchParams(location.search).get("store") === "local";
let accessToken: string | null = null;

export function setAccessToken(token: string) {
  if (useLocal) localStorage.setItem("token", token);
  else accessToken = token;
}

export function getAccessToken() {
  return useLocal ? localStorage.getItem("token") : accessToken;
}

// Вхід: сервер кладе refresh-токен у куку HttpOnly, а короткий access-токен віддає в тілі відповіді.
export async function login() {
  const res = await fetch("/api/login", { method: "POST" });
  const { accessToken } = (await res.json()) as { accessToken: string };
  setAccessToken(accessToken);
}
```

Файл `spa/src/lab/f5-d02/app/review.ts`:

```ts
import DOMPurify from "dompurify";

// Об'єкт {__html} створюємо поруч із місцем, де HTML стає безпечним, як радить довідник React.
// ?html=raw — рецензія йде в сторінку як є; без параметра — спершу через DOMPurify.
export function reviewMarkup(raw: string) {
  const clean = new URLSearchParams(location.search).get("html") !== "raw";
  return { __html: clean ? DOMPurify.sanitize(raw) : raw };
}
```

Файл `spa/src/lab/f5-d02/app/BookPage.tsx`:

```tsx
import { useEffect, useState } from "react";
import type { Book } from "../books.ts";
import { safeUrl } from "../safe-url.ts";
import { getAccessToken, login } from "./auth.ts";
import { reviewMarkup } from "./review.ts";

export function BookPage() {
  const [book, setBook] = useState<Book | null>(null);
  useEffect(() => {
    (async () => {
      await login();
      const res = await fetch("/api/books/1", { headers: { Authorization: `Bearer ${getAccessToken()}` } });
      setBook((await res.json()) as Book);
    })();
  }, []);
  if (!book) return <p>Завантаження…</p>;
  // Адресу з даних пропускаємо через safeUrl: javascript: і data: стануть null, і посилання не буде.
  const site = safeUrl(book.authorSite);
  return (
    <article>
      <h1>{book.title}</h1>
      <div className="review" dangerouslySetInnerHTML={reviewMarkup(book.reviewHtml)} />
      {site ? <a href={site}>Сайт автора</a> : <span>Сайт автора недоступний</span>}
    </article>
  );
}
```

Файл `spa/src/lab/f5-d02/app/main.tsx`:

```tsx
import { createRoot } from "react-dom/client";
import { BookPage } from "./BookPage.tsx";

createRoot(document.getElementById("root")!).render(<BookPage />);
```

Файл `spa/src/lab/f5-d02/app/index.html`, сторінка, з якої Vite починає збірку версії `app`:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <title>Книжка</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="./main.tsx"></script>
  </body>
</html>
```

Скрипт нападника робить три речі, які робив би справжній: читає `localStorage`, читає куки і просить у сервера новий
access-токен. У справжній атаці він друкував би не в консоль, а відправляв би знайдене на свій сервер.

Файл `spa/src/lab/f5-d02/attacker/steal.js`, його віддає сервер дослідів за адресою `/evil/steal.js`:

```js
// «Скрипт нападника». У справжній атаці він лежить на чужому сервері, а тут його віддає сервер дослідів.
// Він виконується в сторінці книжки з усіма її правами: бачить те саме, що бачить код застосунку.
console.log("нападник: localStorage.token =", localStorage.getItem("token"));
console.log("нападник: document.cookie =", JSON.stringify(document.cookie));
const res = await fetch("/api/refresh", { method: "POST" });
console.log("нападник: /api/refresh відповів", res.status, await res.text());
```

Команди для термінала, з теки `spa`:

```bash
npx vite build --config src/lab/f5-d02/vite.config.ts --mode app
node src/lab/f5-d02/server.ts
```

Скрипт для Chrome відкривав три адреси по черзі, кожну з чистими куками і порожнім `localStorage`, і записував усе, що
з'являлось у консолі. Перша адреса: рецензія без очищення, токен у `localStorage`. Друга: рецензія без очищення, токен
у пам'яті. Третя: рецензія через DOMPurify, токен у пам'яті.

Скрипт `chrome-xss.mjs` говорить із Chrome через протокол інструментів розробника, тобто через набір команд, якими
програма керує браузером: очистити куки, відкрити адресу, прочитати консоль. Команди надсилає маленький клієнт
`cdp.mjs`, той самий, що в лекції «Тести компонентів». Перед запуском мають працювати Chrome з відкритим протоколом,
наприклад `google-chrome --headless=new --remote-debugging-port=9222` (інший порт передайте змінною `CDP_PORT`), і
сервер дослідів `node src/lab/f5-d02/server.ts`.

Файл `spa/src/lab/f5-d02/cdp.mjs`:

```js
// Мінімальний клієнт протоколу інструментів розробника Chrome для скриптів цієї лабораторії.
// Chrome треба запустити заздалегідь, наприклад: google-chrome --headless=new --remote-debugging-port=9222
const port = process.env.CDP_PORT ?? '9222'

// Відкриває нову порожню вкладку й повертає функції для роботи з нею.
export async function openPage() {
  const res = await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })
  const target = await res.json()
  const ws = new WebSocket(target.webSocketDebuggerUrl)
  await new Promise((r) => ws.addEventListener('open', r, { once: true }))
  let id = 0
  const pending = new Map()
  const listeners = []
  // Відповідь на нашу команду має номер id, а подія браузера має назву method.
  ws.addEventListener('message', (e) => {
    const msg = JSON.parse(e.data)
    if (msg.id && pending.has(msg.id)) {
      pending.get(msg.id)(msg)
      pending.delete(msg.id)
    } else if (msg.method) listeners.forEach((f) => f(msg))
  })
  // send надсилає браузеру команду протоколу й чекає відповіді.
  const send = (method, params = {}) =>
    new Promise((resolve) => {
      const n = ++id
      pending.set(n, resolve)
      ws.send(JSON.stringify({ id: n, method, params }))
    })
  // evaluate виконує рядок коду на сторінці й повертає результат.
  const evaluate = async (expression) => {
    const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })
    return r.result?.result?.value ?? r.result?.exceptionDetails?.exception?.description
  }
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
  // goto відкриває адресу й дає сторінці 800 мс, щоб завантажитися й відрендеритися.
  const goto = async (url) => {
    await send('Page.navigate', { url })
    await sleep(800)
  }
  const close = async () => {
    ws.close()
    await fetch(`http://127.0.0.1:${port}/json/close/${target.id}`)
  }
  await send('Page.enable')
  await send('Runtime.enable')
  await send('Network.enable')
  return { send, evaluate, goto, sleep, close, on: (f) => listeners.push(f) }
}
```

Файл `spa/src/lab/f5-d02/chrome-xss.mjs`, запуск з теки `spa`: `node src/lab/f5-d02/chrome-xss.mjs http://127.0.0.1:5187 "/?html=raw&store=local" "/?html=raw" "/"`:

```js
// Сторінка книжки в справжньому Chrome: що бачить скрипт нападника, коли рецензія йде в сторінку без очищення або
// через DOMPurify, і коли access-токен лежить у localStorage або лише в пам'яті. Перед запуском мають працювати Chrome з
// відкритим протоколом інструментів розробника і сервер дослідів node src/lab/f5-d02/server.ts.
// Виклик: node src/lab/f5-d02/chrome-xss.mjs http://127.0.0.1:5187 "/?html=raw&store=local" "/?html=raw" "/"
import { openPage } from './cdp.mjs'

const [base, ...paths] = process.argv.slice(2)
for (const path of paths) {
  const page = await openPage()
  const lines = []
  page.on((m) => {
    if (m.method === 'Runtime.consoleAPICalled') lines.push(m.params.args.map((a) => (a.subtype === 'null' ? 'null' : a.value ?? a.description)).join(' '))
    if (m.method === 'Runtime.exceptionThrown') lines.push('помилка: ' + m.params.exceptionDetails.exception?.description?.split('\n')[0])
  })
  // Кожен випадок з чистого аркуша: без кук і без localStorage попередньої сторінки.
  await page.send('Network.clearBrowserCookies')
  await page.send('Storage.clearDataForOrigin', { origin: base, storageTypes: 'local_storage' })
  await page.goto(base + path)
  await page.sleep(1500)
  const dom = await page.evaluate(`JSON.stringify({ review: document.querySelector('.review')?.innerHTML, link: document.querySelector('article > a, article > span')?.outerHTML })`)
  console.log(path)
  const d = JSON.parse(dom)
  console.log('  рецензія в DOM: ' + d.review)
  console.log('  посилання: ' + d.link)
  for (const l of lines) console.log('  консоль: ' + l)
  if (!lines.length) console.log('  консоль: порожня')
  await page.close()
}
process.exit(0)
```

```text
$ node src/lab/f5-d02/chrome-xss.mjs http://127.0.0.1:5187 "/?html=raw&store=local" "/?html=raw" "/"
/?html=raw&store=local
  рецензія в DOM: <p>Перечитую <b>щороку</b>.</p><img src="x" onerror="import('/evil/steal.js')">
  посилання: <span>Сайт автора недоступний</span>
  консоль: нападник: localStorage.token = acc-2
  консоль: нападник: document.cookie = "theme=dark"
  консоль: нападник: /api/refresh відповів 200 {"accessToken":"acc-3"}
/?html=raw
  рецензія в DOM: <p>Перечитую <b>щороку</b>.</p><img src="x" onerror="import('/evil/steal.js')">
  посилання: <span>Сайт автора недоступний</span>
  консоль: нападник: localStorage.token = null
  консоль: нападник: document.cookie = "theme=dark"
  консоль: нападник: /api/refresh відповів 200 {"accessToken":"acc-5"}
/
  рецензія в DOM: <p>Перечитую <b>щороку</b>.</p><img src="x">
  посилання: <span>Сайт автора недоступний</span>
  консоль: порожня
```

Номери токенів залежать від того, скільки токенів сервер уже видав з моменту свого старту: повторний запуск на щойно
запущеному сервері дав `acc-1`, `acc-2` і `acc-4`, а все інше збіглося рядок у рядок.

Перший випадок — найгірший. Скрипт нападника виконався, прочитав access-токен `acc-2` з `localStorage` і отримав ще
один, `acc-3`, через `/api/refresh`. Куку `refresh` він не побачив, бо вона `HttpOnly`; бачив лише `theme`.

Другий випадок показує, від чого захищає пам'ять, а від чого ні. Токена в `localStorage` немає, тож прочитати його
звідти нападник не зміг. Але `/api/refresh` відповів йому новим токеном `acc-5`. Браузер сам додав куку з
refresh-токеном до запиту, бо запит пішов зі сторінки вашого сайту, а відповідь сервер віддав у тілі, яке скрипт
прочитав. Шпаргалка OWASP про безпеку React пише саме це: `HttpOnly` не дає скриптам прочитати куку, але не заважає
впровадженому скрипту робити запити від імені користувача.

Що ж тоді дала пам'ять? Токен не лежить на диску і не переживає закриття вкладки, тож його не можна вкрасти потім,
коли атаки вже немає. Refresh-токен нападник не отримав зовсім: поки сторінка відкрита, він може ним користуватися,
але забрати його собі й користуватися завтра не може. Це звужує шкоду, а не скасовує її. Блок теорії «Токен у сховищі
й у пам'яті» показує ще один спосіб: скрипт нападника може підмінити `window.fetch` і побачити заголовок
`Authorization` на наступному запиті застосунку.

Третій випадок — єдиний, де нападник не отримав нічого. DOMPurify прибрала `onerror`, і скрипт нападника не
запустився. Звідси порядок захистів: спершу не дати чужому коду виконатися, а місце для токена — друга лінія, яка
зменшує шкоду, якщо перша підвела.

## Захищений маршрут — зручність, а не захист

У SPA часто є маршрут, який показують лише користувачу, що увійшов: адмінка, кабінет. Такий маршрут перевіряє токен у
браузері і, якщо входу немає, переводить на сторінку входу. Це зручно для людини, але не закриває даних. Код SPA
лежить у браузері відвідувача, і будь-хто може відкрити адресу API напряму, як ми зробили `curl`-ом вище. Дані
закриває лише сервер: на запит без дійсного токена він відповідає `401`, хоч би що показувала SPA. План дня формулює
це так: захищений маршрут — зручність, дані закриває бекенд.

## Перевірка коду пошуком

План дня просить знайти в коді кожне `dangerouslySetInnerHTML` і `localStorage` і кожне обґрунтувати або прибрати.
Пошук робить `grep`. Прапорець `-r` шукає в усіх файлах теки, `-n` друкує номер рядка, а `-E` дозволяє розділити
кілька слів знаком `|`:

Команди для термінала, з теки `spa`:

```bash
grep -rnE "dangerouslySetInnerHTML|localStorage|sessionStorage" src/lab/f5-d02 --include=*.ts --include=*.tsx
```

```text
$ grep -rnE "dangerouslySetInnerHTML|localStorage|sessionStorage" src/lab/f5-d02 --include=*.ts --include=*.tsx
src/lab/f5-d02/vite.config.ts:6://   docs — приклад зі сторінки довідника React `Common components`, розділ про dangerouslySetInnerHTML.
src/lab/f5-d02/escape.test.tsx:4:// Той самий рядок рецензії двома способами: як текст у JSX і як HTML через dangerouslySetInnerHTML.
src/lab/f5-d02/escape.test.tsx:14:test("dangerouslySetInnerHTML розбирає рядок як розмітку", () => {
src/lab/f5-d02/escape.test.tsx:15:  const { container } = render(<p dangerouslySetInnerHTML={{ __html: review }} />);
src/lab/f5-d02/app/BookPage.tsx:22:      <div className="review" dangerouslySetInnerHTML={reviewMarkup(book.reviewHtml)} />
src/lab/f5-d02/app/auth.ts:2://   ?store=local — у localStorage, звідки його прочитає будь-який скрипт сторінки;
src/lab/f5-d02/app/auth.ts:8:  if (useLocal) localStorage.setItem("token", token);
src/lab/f5-d02/app/auth.ts:13:  return useLocal ? localStorage.getItem("token") : accessToken;
```

Кожен рядок виводу — місце, яке треба пояснити. Після шляху файла й номера рядка стоїть сам рядок коду; якщо він
починається з `//`, це коментар, і його пропускають. Для `dangerouslySetInnerHTML` пояснення звучить так: звідки HTML
і де його очищено. У `BookPage.tsx` HTML іде через `reviewMarkup`, тобто через DOMPurify, якщо режим не `raw`. У
`escape.test.tsx` це навмисна демонстрація в тесті. Для `localStorage` у `auth.ts` пояснення немає, крім досліду: у
справжньому застосунку цих рядків не було б. Так само шукають `VITE_` і `define`: кожна змінна, яка йде в збірку, має
бути такою, яку не шкода показати.

## Що виконалося де

| Що | Коли й де | Що з цього видно відвідувачу |
|---|---|---|
| заміна `import.meta.env.VITE_*` і `define` | на збірці, у `vite build` | значення стоїть у зібраному файлі |
| екранування тексту JSX | у браузері, коли React кладе текст у сторінку | рядок з кутовими дужками як текст |
| `dangerouslySetInnerHTML` | у браузері; браузер розбирає HTML і виконує обробники | усе, що є в HTML, включно з атакою |
| DOMPurify | у браузері, перед `dangerouslySetInnerHTML` | лише дозволена розмітка |
| перевірка адреси | у браузері, перед `href` | посилання або текст без посилання |
| refresh-токен у куці `HttpOnly` | ставить сервер, шле браузер | нічого: JavaScript куки не бачить |
| перевірка токена | на сервері, на кожен запит до даних | `401`, якщо токена немає |

## Файли дослідів

Усі файли лекції лежать у теці `spa/src/lab/f5-d02/`. Збірки `one`, `whole`, `define`, `app` і `docs` мають свої теки
з `index.html`, а результати лягають у `spa/src/lab/f5-d02/dist/<версія>`. Версію `docs` використовує розбір читання
дня. Сервер `server.ts` віддає версію `app` на порту 5187.

## Як перевірити самому

Команди для термінала, з теки `spa`:

```bash
export VITE_MAP_KEY=map-111 VITE_ADMIN_TOKEN=adm-222 DB_PASSWORD=db-333 PRICES_KEY=pk-444
npx vite build --config src/lab/f5-d02/vite.config.ts --mode one
npx vite build --config src/lab/f5-d02/vite.config.ts --mode whole
npx vite build --config src/lab/f5-d02/vite.config.ts --mode define
node src/lab/f5-d02/find-in-dist.ts map-111 adm-222 db-333 pk-444
npx vite build --config src/lab/f5-d02/vite.config.ts --mode app
node src/lab/f5-d02/server.ts
npx vitest run src/lab/f5-d02 --reporter=verbose --disable-console-intercept
npx tsc --noEmit -p tsconfig.app.json
npx eslint src/lab/f5-d02
```

Сервер працює на `http://127.0.0.1:5187/`. Відкрийте в Chrome адресу `http://127.0.0.1:5187/?html=raw&store=local` з
відкритою консоллю: рядки «нападник: …» з'являться одразу після завантаження рецензії. Потім вкладка Application,
розділ Local storage, покаже токен, а розділ Cookies покаже куку `refresh` з позначкою в колонці HttpOnly. Відкрийте
`http://127.0.0.1:5187/` і переконайтесь, що консоль порожня. Щоб почати з чистого аркуша, у тій самій вкладці
Application є кнопка «Clear site data». Ті самі три випадки без рук повторює скрипт `chrome-xss.mjs` з розділу «Що
бачить скрипт нападника», поки працюють сервер і Chrome з відкритим протоколом.

Команда `tsc` перевіряє типи всього `spa/src`, тож помилки з файлів інших днів у її виводі теж будуть: `--noEmit`
просить лише перевірити, нічого не записуючи на диск, а `-p tsconfig.app.json` каже, яким файлом налаштувань
користуватися. Команда `eslint` запускає лінтер, тобто програму, що шукає в коді типові помилки й порушення правил.

## Типові хибні уявлення

**«Змінна в `.env.local` не потрапить у git, отже, це безпечно».** Git і збірка — різні речі. Значення з префіксом
`VITE_` вшивається в збірку, і його отримує кожен відвідувач.

**«Код читає лише одну змінну, значить, у збірці лише вона».** Поки хтось не візьме весь `import.meta.env`. Тоді у
збірці всі змінні `VITE_`, як показала збірка `whole`.

**«React захищає від XSS сам».** Він екранує текст у JSX і блокує `javascript:` в адресах. `dangerouslySetInnerHTML` і
інші схеми адрес лишаються на вас.

**«Наша CMS пише лише наша редакція, очищати не треба».** Обліковий запис редактора можуть зламати, а дані з CMS часто
змішують з даними з інших джерел. Очищення коштує один рядок.

**«`sessionStorage` безпечніший за `localStorage`».** Він живе до закриття вкладки, але читається тим самим
JavaScript. Для XSS різниці немає.

**«Токен у пам'яті — повний захист від XSS».** Він не дає вкрасти токен на потім, але скрипт нападника, поки працює,
робить запити від імені користувача, як показав дослід з `/api/refresh`.

## Як це проявиться далі

День 6 цієї фази говорить про заголовки, які віддає сервер разом зі статикою. Серед них політика безпеки вмісту, CSP,
яка забороняє сторінці виконувати скрипти з чужих адрес і вбудовані обробники на кшталт `onerror`. Це ще одна лінія
захисту від XSS, а які саме заголовки ставити, розбирає план NestJS у фазі 4. Модель з access-токеном у пам'яті і
refresh-токеном у куці план NestJS будує на сервері у фазі про авторизацію. День 7 кладе SPA в образ з nginx, і там
заголовки вже віддає ваш конфіг.

## Перевірте себе

**1. Що станеться з рядком `<b>привіт</b>` у `<p>{text}</p>`?**

<details><summary>Відповідь</summary>

Відвідувач побачить на екрані `<b>привіт</b>` з кутовими дужками. React кладе рядок як текст і екранує `<` і `>`, тож
жирного шрифту не буде і жоден код не виконається.

</details>

**2. Чому значення `dangerouslySetInnerHTML` — об'єкт `{__html}`, а не рядок?**

<details><summary>Відповідь</summary>

Щоб рядок з HTML неможливо було передати випадково. Об'єкт радять створювати поруч з місцем, де HTML отримано й
очищено, тоді в коді видно, що це за HTML і хто його перевірив.

</details>

**3. DOMPurify прибрала `target="_blank"` з посилання в описі. Це помилка бібліотеки?**

<details><summary>Відповідь</summary>

Ні, це налаштування за замовчуванням: атрибута `target` немає серед дозволених. Якщо він потрібен, його дозволяють
явним налаштуванням бібліотеки.

</details>

**4. React 19 блокує `javascript:` у `href`. Навіщо тоді `safeUrl`?**

<details><summary>Відповідь</summary>

React блокує лише `javascript:`. Адреси `data:` і `vbscript:` він пропускає як є, як показав дослід. `safeUrl`
дозволяє лише `http:` і `https:` і повертає нормалізовану адресу.

</details>

**5. Access-токен лежить у пам'яті, refresh-токен у куці `HttpOnly`. Що може скрипт нападника, який виконався в
сторінці?**

<details><summary>Відповідь</summary>

Прочитати ні той, ні інший токен напряму не може. Але він може попросити у сервера новий access-токен, бо браузер сам
додасть куку до запиту, і може підмінити `fetch`, щоб побачити заголовок наступного запиту. Тому головний захист — не
дати скрипту виконатися.

</details>

**6. У SPA маршрут `/admin` перевіряє токен і переводить на вхід. Чи захищено цим дані адмінки?**

<details><summary>Відповідь</summary>

Ні. Дані віддає API, і запит до нього можна зробити без SPA, наприклад `curl`. Захищає лише перевірка на сервері, яка
відповідає `401` на запит без дійсного токена.

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| змінна оточення | пара «ім'я = значення», яку програма отримує від системи під час запуску |
| `import.meta.env` | об'єкт, через який код у Vite бачить змінні оточення |
| префікс `VITE_` | початок імені, який дозволяє Vite віддати змінну в код клієнта |
| статична заміна | Vite замінює вираз зі змінною її значенням під час збірки |
| `define` | опція Vite, що замінює ім'я в коді заданим текстом під час збірки |
| `envPrefix` | опція Vite, що задає, з якими префіксами змінні йдуть у код клієнта |
| режим збірки | назва з прапорця `--mode`; від неї залежить, який файл `.env.[mode]` читається |
| XSS | атака, у якій сторінка виконує код нападника з правами вашого сайту |
| екранування | запис спеціальних символів так, щоб браузер показав їх як текст |
| очищення HTML | розбір розмітки і викидання всього, що може виконати код |
| DOMPurify | бібліотека очищення HTML, яку радить OWASP |
| білий список | перелік дозволеного; усе інше заборонено |
| чорний список | перелік забороненого; усе інше дозволено |
| access-токен | короткий токен, який застосунок додає до запитів заголовком `Authorization` |
| refresh-токен | довгий токен, яким отримують новий access-токен |
| кука `HttpOnly` | кука, яку браузер шле серверу, але не показує JavaScript сторінки |
| CMS | програма, у якій редактори пишуть тексти сайту |

## Що читати далі

- [Розбір читання до цього дня](../reading/f5-d02-reading.md): що саме написано на сторінці `Env Variables and Modes`
  довідки Vite, у розділі про `dangerouslySetInnerHTML` сторінки `Common components (e.g. <div>)` довідника React, у
  шпаргалках OWASP `Cross Site Scripting Prevention Cheat Sheet` і `React Security Cheat Sheet`, з дослівним запуском
  прикладу довідника React у Chrome.

---

Лекцію написано для цього плану. Вона спирається на документацію React 19, Vite і на шпаргалки OWASP та на власні
запуски, описані поруч із кожним результатом. Тексти переказано своїми словами, а права на них належать їхнім авторам.
