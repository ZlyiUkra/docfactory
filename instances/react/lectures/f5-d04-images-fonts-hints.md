# Лекція. Фаза 5, день 4. Зображення, шрифти й підказки браузеру

Учора журнал отримав перші числа. На дослідній сторінці бібліотеки вони були погані: CLS 0,485, бо обкладинка і банер
штовхали текст униз, і LCP, який чекав великої обкладинки. Сьогодні ви виправите саме це. Найбільший елемент сторінки
— зазвичай зображення, а найчастіша причина стрибків макета — зображення без розмірів і шрифти, що підміняються. Ви
навчитеся резервувати місце під зображення, казати браузеру, що вантажити першим, а що можна відкласти, і давати йому
підказки наперед: до якого сервера підключитися, який шрифт почати вантажити. Читання займе близько 55 хвилин у
двох частинах.

Числа й вивід у лекції отримано на React 19.3.1, Vite 8.3.6, web-vitals 6.2.3, Lighthouse 13.8.0, Playwright 1.66.0 і
Node 24.22.0. Сторінки ми відкривали в Chromium 160 без вікна.

Практика дня — застосунок «Монети». У заготовці банер і логотипи не мають розмірів, банер не має пріоритету, логотипи
внизу сторінки вантажаться одразу, а шрифт не має ні `font-display`, ні підказки `preload`. Ви все це виправите,
напишете функцію, яка дістає розміри зображення з імені файла, і запишете в журнал дві пари чисел LCP і CLS, до й
після. Щоб не показувати розв'язку, лекція бере домашню бібліотеку.

**Після лекції ви зможете пояснити:**

- навіщо `<img>` атрибути `width` і `height`, навіть коли розмір задає CSS;
- що робить `fetchpriority="high"` і чому його ставлять одному зображенню, а не всім;
- що робить `loading="lazy"` і чому йому не місце на зображенні першого екрана;
- як `font-display: swap` показує текст, поки шрифт ще їде;
- навіщо підказки `preconnect` і `preload` і як їх дає React 19 з будь-якого компонента;
- чому підказці шрифту потрібен `crossorigin`;
- як записати пару чисел «до й після» і пояснити, що саме дало виграш.

## Як читати цю лекцію

Лекція довга, тому її поділено на дві частини. Кожна частина розрахована на один підхід і містить досліди, які можна
запустити. Між частинами можна зупинитися на годину чи на день: друга частина починає з кількох речень про те, що з
першої для неї потрібне. Перша частина закінчується розділом «Що винести з частини 1» з кількома твердженнями, які
варто забрати з собою, і короткою зупинкою із запитаннями лише за цією частиною. Друга частина закінчується
запитаннями за всю лекцію.

Час у таблиці пораховано за обсягом тексту, по тисячі символів за хвилину, з округленням до п'яти хвилин угору. У час
першої частини входить вступ лекції і цей розділ, у час другої розділи від «Як перевірити самому» до кінця. Запуск
дослідів іде понад цей час.

| Частина | Назва | Про що вона | Час | Що ви вмієте після неї |
|---|---|---|---|---|
| 1 | Зображення | розміри наперед; пріоритет завантаження; ліниве завантаження і де воно шкодить; дві версії дослідної сторінки | 25 хвилин | прибрати зсув від зображення і пришвидшити зображення LCP |
| 2 | Шрифти й підказки | `font-display`; `preconnect`, `prefetchDNS`, `preload`; підказки з компонента в React 19; `crossorigin` для шрифтів; заміри до й після; запитання за всю лекцію | 30 хвилин | показати текст без очікування шрифту, дати браузеру підказки і записати пару чисел у журнал |

## Частина 1 з 2. Зображення

## Дві версії дослідної сторінки

Головна бібліотеки з дня 61 отримала ще дві речі, які є майже на кожному сайті: власний шрифт і блок «Схожі книжки» з
дванадцятьма мініатюрами нижче першого екрана. Обкладинка, мініатюри і шрифт тепер лежать на окремому сервері, як на
CDN. CDN, від content delivery network, — мережа серверів, що віддає статичні файли: зображення, шрифти, скрипти. У
справжньому проєкті це окремий домен, тож браузер мусить підключитися до ще одного сервера, і це підключення коштує
часу. Для браузера окремий сервер — це інше джерело. Джерело складається з протоколу, імені сервера і порту, тож
`http://127.0.0.1:5191` і `http://127.0.0.1:5192` — два різні джерела, хоча комп'ютер один.

Версія `before` — сторінка як є, без жодних виправлень. Версія `after` — та сама сторінка з усім, про що ця лекція.
Третя версія, `lazy`, — це `after` з однією помилкою з плану дня, до неї повернемося нижче.

Файл `spa/src/lab/f5-d04/cdn.ts`:

```ts
// Адреса окремого сервера зображень і шрифтів (у справжньому застосунку — CDN на своєму домені).
export const CDN = "http://127.0.0.1:5192";
export const SIMILAR = Array.from({ length: 12 }, (_, i) => `${CDN}/thumbs/${i + 1}.png`);
```

Файл `spa/src/lab/f5-d04/before/index.html`, сторінка, з якої Vite починає збірку версії `before`:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Книжки</title>
    <style>
      /* Власний шрифт без font-display: браузер сам вирішує, скільки ховати текст, поки шрифт їде. */
      @font-face { font-family: Bookish; src: url(http://127.0.0.1:5192/fonts/bookish.ttf); }
      body { font: 16px/1.4 Bookish, serif; margin: 16px; }
      .banner { background: #ffe9a8; padding: 24px; font-size: 20px; margin: 0 0 16px; }
      .cover { display: block; max-width: 100%; }
      .similar img { margin: 4px; }
    </style>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="./main.tsx"></script>
  </body>
</html>
```

Файл `spa/src/lab/f5-d04/before/Home.tsx`:

```tsx
// Головна бібліотеки до змін: обкладинка без розмірів, банер з'являється з нічого, мініатюри схожих книжок
// без розмірів і всі вантажаться одразу, хоча лежать нижче першого екрана.
import { useEffect, useState } from "react";
import { BOOKS } from "../books.ts";
import { CDN, SIMILAR } from "../cdn.ts";

export function Home() {
  const [news, setNews] = useState<string | null>(null);
  useEffect(() => {
    fetch("/api/news").then((r) => r.text()).then(setNews);
  }, []);
  return (
    <main>
      <h1>Книжки</h1>
      {news && <p className="banner">{news}</p>}
      <img className="cover" src={`${CDN}/cover.png`} alt="Обкладинка новинки" />
      <ul>
        {BOOKS.slice(0, 150).map((b) => (
          <li key={b.id}>
            {b.title}, {b.year}
          </li>
        ))}
      </ul>
      <h2>Схожі книжки</h2>
      <div className="similar">
        {SIMILAR.map((src) => (
          <img key={src} src={src} alt="" />
        ))}
      </div>
    </main>
  );
}
```

Файл `spa/src/lab/f5-d04/before/main.tsx`; у `after/main.tsx` лежить такий самий:

```tsx
import { createRoot } from "react-dom/client";
import { startVitals } from "../vitals.ts";
import { Home } from "./Home.tsx";

startVitals();
createRoot(document.getElementById("root")!).render(<Home />);
```

Функцію `startVitals` взято з дня 61: вона друкує LCP, INP і CLS у консоль. Список книжок `books.ts` теж той самий.
Сервер дослідів тепер має дві адреси: на порту 5191 він віддає сторінку, на порту 5192 — зображення й шрифт. Як і
вчора, `/// <reference types="node" />` підключає описи типів Node, `Buffer` — шматок сирих байтів, а
`import.meta.dirname` — тека самого файла сервера. Запис `return void вираз` виконує вираз і виходить з функції,
нічого не повертаючи: так обробник запиту закінчується одним рядком.

Файл `spa/src/lab/f5-d04/server.ts`, запуск з теки `spa` після збірки: `node src/lab/f5-d04/server.ts after` (або `before`, `lazy`):

```ts
/// <reference types="node" />
// Два сервери дослідів. Перший, на порту 5191, віддає зібрану сторінку зі стисненням gzip і новини
// із затримкою 300 мс. Другий, на порту 5192, — окремий сервер зображень і шрифтів, як CDN: інша адреса,
// тобто інше джерело, до якого браузер мусить окремо підключитися. Обкладинка приходить через 600 мс.
// Запуск з теки spa після збірки: node src/lab/f5-d04/server.ts after   (або before, lazy)
import { existsSync, readFileSync } from "node:fs";
import { createServer } from "node:http";
import { extname, join } from "node:path";
import { crc32, deflateSync, gzipSync } from "node:zlib";

const version = process.argv[2] ?? "after";
const root = join(import.meta.dirname, "dist", version);
const TYPES: Record<string, string> = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css" };

// PNG з випадкових пікселів: як справжнє фото, має багато дрібних деталей і важить чимало.
function chunk(type: string, data: Buffer) {
  const body = Buffer.concat([Buffer.from(type), data]);
  const len = Buffer.alloc(4);
  len.writeUInt32BE(data.length);
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(body));
  return Buffer.concat([len, body, crc]);
}
function noisePng(w: number, h: number) {
  const head = Buffer.alloc(13);
  head.writeUInt32BE(w, 0);
  head.writeUInt32BE(h, 4);
  head[8] = 8;
  head[9] = 2;
  const rows = Buffer.alloc((w * 3 + 1) * h);
  for (let i = 0; i < rows.length; i++) rows[i] = i % (w * 3 + 1) === 0 ? 0 : Math.floor(Math.random() * 256);
  const sig = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
  return Buffer.concat([sig, chunk("IHDR", head), chunk("IDAT", deflateSync(rows)), chunk("IEND", Buffer.alloc(0))]);
}
const COVER = noisePng(360, 480);
const THUMB = noisePng(120, 160);
const FONT = readFileSync(join(import.meta.dirname, "bookish.ttf"));

createServer((req, res) => {
  const url = new URL(req.url ?? "/", "http://localhost");
  if (url.pathname === "/api/news") {
    setTimeout(() => res.writeHead(200, { "Content-Type": "text/plain; charset=utf-8" }).end("Новинки тижня: три нові книжки на полиці"), 300);
    return;
  }
  const file = join(root, url.pathname);
  const path = url.pathname !== "/" && existsSync(file) ? file : join(root, "index.html");
  const gzip = /\bgzip\b/.test(String(req.headers["accept-encoding"] ?? ""));
  res.writeHead(200, {
    "Content-Type": TYPES[extname(path)] ?? "application/octet-stream",
    "Cache-Control": "no-store",
    ...(gzip ? { "Content-Encoding": "gzip" } : {}),
  });
  res.end(gzip ? gzipSync(readFileSync(path)) : readFileSync(path));
}).listen(5191, "127.0.0.1", () => console.log(`версія ${version}: http://127.0.0.1:5191/`));

createServer((req, res) => {
  const path = new URL(req.url ?? "/", "http://localhost").pathname;
  // Шрифт з іншого джерела браузер вантажить у режимі CORS, тож сервер мусить дозволити це заголовком.
  // Файли CDN кешуються, як на справжньому CDN; досліди вимикають кеш браузера самі.
  const headers = { "Access-Control-Allow-Origin": "*", "Cache-Control": "public, max-age=31536000" };
  if (path === "/cover.png") return void setTimeout(() => res.writeHead(200, { ...headers, "Content-Type": "image/png" }).end(COVER), 600);
  if (path.startsWith("/thumbs/")) return void res.writeHead(200, { ...headers, "Content-Type": "image/png" }).end(THUMB);
  if (path === "/fonts/bookish.ttf") return void res.writeHead(200, { ...headers, "Content-Type": "font/ttf" }).end(FONT);
  res.writeHead(404, headers).end();
}).listen(5192, "127.0.0.1", () => console.log("сервер зображень: http://127.0.0.1:5192/"));
```

Файл `spa/src/lab/f5-d04/vite.config.ts`, налаштування збірок дослідів:

```ts
// Збірки дослідів дня. Режим вибирає одну з трьох версій сторінки бібліотеки, кожна у своїй теці:
//   before — сторінка дня 61 зі шрифтом і мініатюрами, без розмірів, пріоритетів і підказок;
//   after — та сама сторінка з розмірами, fetchpriority, loading="lazy", font-display: swap і підказками;
//   lazy — after, у якій обкладинка першого екрана теж має loading="lazy".
// Запуск з теки spa: npx vite build --config src/lab/f5-d04/vite.config.ts --mode before
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const VERSIONS = ["before", "after", "lazy"];

export default defineConfig(({ mode }) => {
  if (!VERSIONS.includes(mode)) throw new Error(`--mode має бути одним з: ${VERSIONS.join(", ")}`);
  return {
    root: `${import.meta.dirname}/${mode === "lazy" ? "after" : mode}`,
    plugins: [react()],
    define: { __LAZY_COVER__: JSON.stringify(mode === "lazy") },
    build: { outDir: `${import.meta.dirname}/dist/${mode}`, emptyOutDir: true },
  };
});
```

Ключ `define` просить Vite під час збірки замінити в коді ім'я `__LAZY_COVER__` на значення: `true` у режимі `lazy`
і `false` в інших. У зібраному файлі такого імені вже немає, лишається саме значення. Щоб TypeScript не скаржився на
невідоме ім'я, у `after/Home.tsx` стоїть `declare const __LAZY_COVER__: boolean;`: цей рядок лише описує тип і нічого
не створює.

```text
$ npx vite build --config src/lab/f5-d04/vite.config.ts --mode before
src/lab/f5-d04/dist/before/index.html                  0.59 kB │ gzip:  0.42 kB
src/lab/f5-d04/dist/before/assets/index-DT0hzBnK.js  228.47 kB │ gzip: 71.90 kB
✓ built in 196ms
$ npx vite build --config src/lab/f5-d04/vite.config.ts --mode after
src/lab/f5-d04/dist/after/index.html                  1.05 kB │ gzip:  0.69 kB
src/lab/f5-d04/dist/after/assets/index-BdYe6xD0.js  228.59 kB │ gzip: 71.96 kB
✓ built in 158ms
```

Тут показано лише рядки з файлами і часом; рядки про перетворення модулів такі самі, як учора. Повторна збірка дала ті
самі файли й розміри, змінився лише час збирання.

## Розміри наперед: `width` і `height`

Коли браузер будує сторінку, а зображення ще не прийшло, він не знає його висоти. Якщо розмірів ніде не задано, він
дає зображенню нульову висоту, а коли файл приходить, розсуває сторінку. Усе, що нижче, їде вниз, і це той самий зсув
макета, який учора дав CLS 0,485.

Атрибути `width` і `height` на `<img>` кажуть браузеру справжні розміри файла ще до завантаження. З них браузер рахує
пропорцію і резервує місце правильної висоти. Важливо, що це працює і тоді, коли ширину задає CSS, як `max-width:
100%` в обох версіях: браузер бере ширину з CSS, а висоту рахує за пропорцією з атрибутів. Тому в атрибути пишуть
справжні розміри файла в пікселях, а не розмір на екрані.

Банер з новинами в `before` теж з'являється з нічого. Це не зображення, але причина та сама: місце під нього не
зарезервовано. У `after` банер є від самого початку з трьома крапками, а CSS дає йому мінімальну висоту.

Блок теорії «Розміри наперед» показує ефект ізольовано: та сама картка експоната без розмірів дала CLS 0,388, а з
`width` і `height` — нуль.

## Пріоритет: `fetchpriority="high"`

Браузер вантажить файли не всі одночасно і не всі однаково швидко. Кожному запиту він дає пріоритет, і зображення
спершу отримують низький, бо браузер ще не знає, які з них на першому екрані. Атрибут `fetchpriority` дозволяє сказати
це наперед. `fetchpriority="high"` на зображенні LCP просить браузер вантажити його раніше за інші зображення. Стаття
`Optimize resource loading with the Fetch Priority API` у примірнику `webdev` наводить приклад з Google Flights, де
пріоритет фонового зображення LCP зменшив LCP з 2,6 до 1,9 с.

Пріоритет — відносна річ: він каже «це важливіше за інше». Якщо поставити `high` усім зображенням, вони знову рівні
між собою, і виграшу немає. Пастка практики показує саме цей випадок.

У JSX цей атрибут пишуть `fetchPriority`, з великою P, як і інші атрибути з кількох слів; React сам перетворює його
на HTML-атрибут `fetchpriority`.

Блок теорії «Високий пріоритет» показує, як змінюється порядок: на повільній мережі фото зали без пріоритету браузер
запитав сьомим із семи зображень, а з `fetchpriority="high"` — другим. LCP при цьому покращився лише на 84 мс, з 3964
до 3880. Чому так мало: сповільнена мережа досліду пропускає задану кількість байтів на секунду на всі запити разом.
Сім зображень, що вантажаться одночасно, ділять цю швидкість між собою, і раніше поставлений запит не робить мережу
швидшою. Пріоритет змінює порядок, а скільки він дасть, залежить від мережі й сервера.

## Ліниве завантаження: `loading="lazy"`

Атрибут `loading="lazy"` каже браузеру не вантажити зображення, доки воно не наблизиться до видимої частини сторінки.
Для мініатюр «Схожих книжок» це саме те, що треба: людина може й не прокрутити до них, а їхні байти, завантажені
одразу, конкурували б з обкладинкою за мережу. Стаття `The performance effects of too much lazy loading` підсумовує
дослідження: ліниве завантаження зменшує зайві байти, але надмірне шкодить, і найкраще — вантажити одразу зображення
першого екрана, а ліниво решту.

Пастка дня з плану — `loading="lazy"` на зображенні LCP. Браузер навмисно відкладає таке зображення, доки не побудує
макет і не побачить, що воно на екрані. Блок теорії «Ліниве фото першого екрана» це показує: сторінка підключає файл
стилів, який приходить через секунду, і поки стилів немає, макета немає. Звичайне фото браузер почав вантажити одразу,
паралельно зі стилями, і LCP був 2132 мс. Ліниве фото чекало стилів, і LCP став 3152 мс, на секунду гірше.

На нашій SPA ця пастка майже непомітна, і варто розуміти чому. Версія `lazy` дала той самий LCP, що й `after`. У SPA
зображення з'являється в DOM лише тоді, коли React відрендерив компонент, і на цей момент стилі вже є, а макет
будується одразу. Відкладати браузеру нічого. Пастка б'є по сторінках, де зображення є в HTML з самого початку:
статичні сторінки і сторінки з серверним рендерингом. Довідник React у розділі `<img>` пише, що під час серверного
рендерингу React сам додає підказку `preload` для зображень, але не для тих, що мають `loading="lazy"`. Тож у плані
Next.js, де HTML приходить із сервера, `lazy` на банері коштуватиме справжніх секунд.

## Версія `after`

Ось сторінка з усіма змінами першої частини і з підказками, про які друга частина.

Файл `spa/src/lab/f5-d04/after/index.html`, сторінка, з якої Vite починає збірку версій `after` і `lazy`:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Книжки</title>
    <!-- Шрифт з сервера зображень починає вантажитися одразу. crossorigin обов'язковий: шрифти браузер
         вантажить у режимі CORS, і без нього підказка не зійдеться із запитом CSS. -->
    <link rel="preload" href="http://127.0.0.1:5192/fonts/bookish.ttf" as="font" type="font/ttf" crossorigin />
    <style>
      /* font-display: swap — текст одразу запасним шрифтом, а коли власний приїде, браузер його підмінить. */
      @font-face { font-family: Bookish; src: url(http://127.0.0.1:5192/fonts/bookish.ttf); font-display: swap; }
      body { font: 16px/1.4 Bookish, serif; margin: 16px; }
      .banner { background: #ffe9a8; padding: 24px; font-size: 20px; margin: 0 0 16px; min-height: 28px; }
      .cover { display: block; max-width: 100%; }
      .similar img { margin: 4px; }
    </style>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="./main.tsx"></script>
  </body>
</html>
```

Файл `spa/src/lab/f5-d04/after/Home.tsx`:

```tsx
// Головна бібліотеки після змін. Підключитися до сервера зображень заздалегідь просить сам компонент
// функцією preconnect з React 19. Шрифт починає вантажитися підказкою preload в index.html: так він стартує
// раніше, ніж запуститься JavaScript.
import { useEffect, useState } from "react";
import { preconnect } from "react-dom";
import { BOOKS } from "../books.ts";
import { CDN, SIMILAR } from "../cdn.ts";

// Режим збірки lazy вмикає помилку з плану: loading="lazy" на обкладинці першого екрана.
declare const __LAZY_COVER__: boolean;

export function Home() {
  preconnect(CDN);
  const [news, setNews] = useState<string | null>(null);
  useEffect(() => {
    fetch("/api/news").then((r) => r.text()).then(setNews);
  }, []);
  return (
    <main>
      <h1>Книжки</h1>
      {/* Місце під банер є від початку: min-height у CSS, а до приходу новин — три крапки. */}
      <p className="banner">{news ?? "…"}</p>
      {/* width і height — справжні розміри файла: браузер резервує місце ще до завантаження. */}
      <img
        className="cover"
        src={`${CDN}/cover.png`}
        alt="Обкладинка новинки"
        width={360}
        height={480}
        fetchPriority="high"
        loading={__LAZY_COVER__ ? "lazy" : undefined}
      />
      <ul>
        {BOOKS.slice(0, 150).map((b) => (
          <li key={b.id}>
            {b.title}, {b.year}
          </li>
        ))}
      </ul>
      <h2>Схожі книжки</h2>
      <div className="similar">
        {SIMILAR.map((src) => (
          <img key={src} src={src} alt="" width={120} height={160} loading="lazy" />
        ))}
      </div>
    </main>
  );
}
```

Обкладинка має справжні розміри файла, 360 на 480, і високий пріоритет. Мініатюри мають свої розміри й
`loading="lazy"`. Банер має місце від самого початку. Решту рядків, `font-display`, `preload` і `preconnect`, пояснює
друга частина.

## Що винести з частини 1

- `width` і `height` на `<img>` — справжні розміри файла; браузер резервує місце за пропорцією, навіть коли ширину
  задає CSS.
- `fetchpriority="high"` ставлять одному зображенню, зображенню LCP; високий пріоритет усім — це нікому.
- `loading="lazy"` — для зображень нижче першого екрана; на зображенні LCP воно відкладає його до побудови макета.
- У SPA зображення з'являється лише після рендеру, тому ліниве зображення першого екрана шкодить там менше, ніж на
  сторінках з HTML із сервера.

## Зупинка після частини 1: перевірте себе

**1. CSS задає зображенню `width: 100%`. Навіщо ще атрибути `width` і `height`?**

<details><summary>Відповідь</summary>

Щоб браузер знав пропорцію файла до завантаження. Ширину він візьме з CSS, а висоту порахує з атрибутів і зарезервує
місце, тож текст нижче не поїде.

</details>

**2. На сторінці десять зображень, і всім поставили `fetchpriority="high"`. Що змінилося?**

<details><summary>Відповідь</summary>

Майже нічого: пріоритет відносний, і всі десять знову рівні між собою. Високий пріоритет ставлять одному зображенню
LCP.

</details>

**3. Чому `loading="lazy"` на банері першого екрана погіршує LCP?**

<details><summary>Відповідь</summary>

Браузер не вантажить ліниве зображення, доки не побудує макет і не побачить, що воно на екрані. Звичайне зображення
він почав би вантажити одразу, паралельно зі стилями.

</details>

## Частина 2 з 2. Шрифти й підказки

З першої частини тут потрібні три речі. Атрибути `width` і `height` резервують місце під зображення і прибирають зсув.
`fetchpriority="high"` на зображенні LCP просить браузер вантажити його першим. `loading="lazy"` відкладає зображення
нижче першого екрана, і йому не місце на зображенні LCP. Друга частина про шрифти і про підказки, які дозволяють
браузеру почати роботу раніше, ніж він сам дізнався б, що вона потрібна.

## Шрифт, що ховає текст: `font-display`

Власний шрифт описують правилом `@font-face`: назва, адреса файла і як поводитися, поки файл їде. Останнє задає
дескриптор `font-display`. Дескриптор — це рядок усередині `@font-face`; у звичайних правилах CSS, як `body`, його
немає. Довідник MDN, сторінка `font-display CSS at-rule descriptor`, описує три періоди. Період блокування: текст
намальовано невидимим. Період підміни: текст видно запасним шрифтом, а коли власний приїде, браузер його підмінить.
Період відмови: власний шрифт уже не застосують.

Значення `swap` дає дуже короткий період блокування і нескінченний період підміни. Текст видно одразу запасним
шрифтом, а коли власний приїде, браузер його підмінить. Значення `block` ховає текст до трьох секунд. Якщо
`font-display` не задано, як у версії `before`, поведінку вибирає браузер, і зазвичай вона схожа на `block`.

Блок теорії «Невидимий текст» показує, що це означає для LCP. Заголовок афіші власним шрифтом, шрифт приходить через
1500 мс. З `block` LCP заголовка — 1536 мс: браузер чекав шрифту, щоб намалювати текст. Зі `swap` — 24 мс: текст
намальовано одразу запасним шрифтом.

Ціна `swap` — підміна шрифту, коли він приїде. Якщо запасний шрифт помітно ширший чи вужчий за власний, текст
переноситься інакше, і рядки зсуваються. Стаття `Best practices for fonts` у примірнику `webdev` про це попереджає і
пропонує способи зменшити різницю; найпростіший — підібрати схожий запасний шрифт.

## Підказки браузеру

Браузер дізнається, що йому потрібно, поступово. Спершу HTML, з нього стилі й скрипти, зі стилів шрифти, зі скриптів
компоненти, з компонентів зображення. Кожен крок чекає попереднього. Підказки браузеру — це спосіб сказати наперед:
«скоро знадобиться це, починай».

`preconnect` — підключитися до сервера заздалегідь. Підключення до нового сервера складається з трьох кроків. Спершу
браузер питає DNS, систему, що перетворює ім'я сервера на його числову адресу. Потім встановлює з'єднання. Для HTTPS
він ще домовляється із сервером про шифрування. Кожен крок — обмін повідомленнями, і кожне повідомлення на повільній
мережі чекає повну затримку. З `preconnect` браузер робить усе це, поки ще розбирає сторінку, і перший запит до
сервера вже не чекає.

`prefetchDNS` — лише знайти адресу за ім'ям, без з'єднання. Це дешевше, і довідник React радить його, коли серверів
багато і невідомо, до яких справді дійде.

`preload` — почати вантажити конкретний файл, який точно знадобиться, наприклад шрифт, про який браузер дізнався б
лише з CSS. Атрибут `as` каже, що це за файл: `font`, `image`, `style`, `script`.

## Підказки з компонента в React 19

Звичайне місце для підказок — `<head>` у `index.html`. React 19 дозволяє дати їх з будь-якого компонента функціями з
`react-dom`: `preconnect`, `prefetchDNS`, `preload`, `preinit`. Останній не лише вантажить файл стилів чи скрипта, а
й одразу застосовує чи виконує його. Компонент, якому потрібен сервер зображень, сам про це
каже, і підказка з'явиться, лише коли цей компонент рендериться. Так само React 19 піднімає в `<head>` елементи
`<title>`, `<meta>` і `<link>`, відрендерені будь-де в дереві. Блок теорії «Підказки з компонента» показує це на
сторінці афіші:

```text
<link rel="preload" href="/fonts/museum.ttf" as="font" crossorigin="" type="font/ttf">
<link rel="preload" href="/img/hall.jpg" as="image" fetchpriority="high">
<link rel="preconnect" href="https://img.museum.test">
<link rel="dns-prefetch" href="https://maps.museum.test">
<title>Афіша — Музей</title>
<link rel="icon" href="/favicon.png">
```

Компонент повернув заголовок вкладки, значок і `<h1>`, а в `<body>` лишився лише `<h1>`. Решта опинилася в `<head>`.
Зверніть увагу на `crossorigin=""` біля шрифту: React додав його сам, і наступний розділ пояснює, навіщо.

У версії `after` компонент `Home` викликає `preconnect(CDN)`. Підключення починається, щойно React уперше рендерить
`Home`, ще до того, як у DOM з'являться зображення.

## Шрифту потрібен `crossorigin`

Шрифти браузер завжди вантажить у режимі CORS. CORS, від cross-origin resource sharing, — це правила, за якими
сторінка може читати відповідь з іншого джерела, і запит у цьому режимі має особливу форму. Підказка `<link
rel="preload" as="font">` без атрибута `crossorigin` робить звичайний запит, а запит із CSS — запит у режимі CORS. Для
браузера це різні запити, тож він не бере файл, завантажений підказкою, і вантажить шрифт ще раз. Загадка теорії
«Шрифт афіші двічі» це показує: без `crossorigin` сервер отримав два запити шрифту, а з ним — один. Причому сторінка і
шрифт лежали на тому самому сайті: правило про CORS для шрифтів діє завжди.

Під час дослідів ми натрапили ще на одну річ. Спершу версія `after` давала підказку шрифту функцією `preload` з React,
з тим самим `crossorigin=""`. Шрифт з сервера на порту 5192 все одно поїхав двічі. Коли ту саму підказку поставили в
`index.html`, запит став один. Ту першу спробу ми зберегли окремою маленькою сторінкою: правило шрифту те саме, а
підказку дає компонент.

Файл `spa/src/lab/f5-d04/font-js/index.html`:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <title>Підказка шрифту з React</title>
    <!-- Те саме правило шрифту, що у версії after, але без <link rel="preload"> у HTML. -->
    <style>
      @font-face { font-family: Bookish; src: url(http://127.0.0.1:5192/fonts/bookish.ttf); font-display: swap; }
      body { font: 16px/1.4 Bookish, serif; margin: 16px; }
    </style>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="./main.tsx"></script>
  </body>
</html>
```

Файл `spa/src/lab/f5-d04/font-js/Home.tsx`:

```tsx
// Перша спроба версії after: підказку шрифту дає компонент функцією preload з React 19, а не <link> в index.html.
import { preload } from "react-dom";

export function Home() {
  preload("http://127.0.0.1:5192/fonts/bookish.ttf", { as: "font", type: "font/ttf", crossOrigin: "" });
  return <h1>Книжки</h1>;
}
```

Файл `spa/src/lab/f5-d04/font-js/main.tsx`:

```tsx
// Сторінку віддає сервер розробки Vite (npx vite з теки spa), шрифт — сервер дослідів на порту 5192.
import { createRoot } from "react-dom/client";
import { Home } from "./Home.tsx";

createRoot(document.getElementById("root")!).render(<Home />);
```

Скільки разів шрифт поїхав, рахує скрипт для Chrome. Він слухає подію `Network.requestWillBeSent`, якою браузер описує
кожен запит, і записує для запитів шрифту два поля: що це за файл і що спричинило запит. `parser` означає, що запит
почав розбір HTML, `script` — що його почав скрипт, `other` — що його почало правило `@font-face` у CSS. Сторінку
`font-js` віддає сервер розробки Vite, команда `npx vite` з теки `spa`, а шрифт — сервер дослідів.

Файл `spa/src/lab/f5-d04/chrome-font.mjs`, запуск з теки `spa`: `node src/lab/f5-d04/chrome-font.mjs http://localhost:5173/src/lab/f5-d04/font-js/index.html "підказка функцією preload з React"`:

```js
// Скільки разів Chrome вантажить шрифт bookish.ttf і хто кожен раз почав запит: parser — підказка в HTML,
// script — підказка, додана скриптом, other — правило @font-face у CSS.
// Chrome з відкритим протоколом і сервер дослідів мають уже працювати.
// Запуск з теки spa: node src/lab/f5-d04/chrome-font.mjs http://127.0.0.1:5191/ "версія after"
import { openPage } from "./cdp.mjs";

const [url, label] = process.argv.slice(2);
const page = await openPage();
const reqs = [];
page.on((m) => {
  // type — що це за файл з погляду браузера, initiator.type — що спричинило запит.
  if (m.method === "Network.requestWillBeSent" && m.params.request.url.includes("bookish"))
    reqs.push([m.params.type, m.params.initiator?.type]);
});
await page.send("Network.setCacheDisabled", { cacheDisabled: true });
await page.goto(url);
await page.sleep(3000);
const count = ["жодного завантаження", "одне завантаження", "два завантаження", "три завантаження"][reqs.length];
console.log(`${label}:`);
console.log(`  запити шрифту: ${JSON.stringify(reqs)} — ${count}`);
await page.close();
process.exit(0);
```

```text
$ node src/lab/f5-d04/chrome-font.mjs http://localhost:5173/src/lab/f5-d04/font-js/index.html "підказка функцією preload з React"
підказка функцією preload з React:
  запити шрифту: [["Font","script"],["Font","other"]] — два завантаження
```

Той самий файл `chrome-font.mjs` для версії `after`, запуск з теки `spa`: `node src/lab/f5-d04/chrome-font.mjs http://127.0.0.1:5191/ "версія after"`:

```text
$ node src/lab/f5-d04/chrome-font.mjs http://127.0.0.1:5191/ "версія after"
версія after:
  запити шрифту: [["Font","parser"]] — одне завантаження
```

Причину ми не знайшли: на тому самому сайті підказка, додана скриптом, у наших пробах спрацьовувала. Тож висновок
практичний, а не загальний: підказку шрифту для SPA ставлять у `index.html`. Там вона ще й спрацьовує раніше, бо
браузер бачить її в HTML, а не чекає, поки запуститься JavaScript, як показує час початку завантаження шрифту нижче:
701 мс у `before` і 161 мс в `after`.

## Заміри до й після

Тепер усе разом. Lighthouse у режимі mobile, по три прогони кожної версії, скриптом з дня 61. Команда та сама, а
версію вибирає сервер: перед кожним блоком сервер запускали з назвою версії, `node src/lab/f5-d04/server.ts before`,
потім `after`, потім `lazy`. Змінна `CHROME_PATH` задана так само, як у лекції «Метрики».

Версія `before`:

```text
$ node src/lab/f5-d03/lighthouse.ts http://127.0.0.1:5191/ mobile
прогін 1 (mobile): LCP 6280 мс, CLS 0.509, TBT 0 мс
прогін 2 (mobile): LCP 6235 мс, CLS 0.509, TBT 4 мс
прогін 3 (mobile): LCP 6233 мс, CLS 0.509, TBT 0 мс
медіана: LCP 6235 мс, CLS 0.509, TBT 0 мс
```

Версія `after`:

```text
$ node src/lab/f5-d03/lighthouse.ts http://127.0.0.1:5191/ mobile
прогін 1 (mobile): LCP 4486 мс, CLS 0.024, TBT 0 мс
прогін 2 (mobile): LCP 4369 мс, CLS 0.024, TBT 0 мс
прогін 3 (mobile): LCP 4480 мс, CLS 0.024, TBT 0 мс
медіана: LCP 4480 мс, CLS 0.024, TBT 0 мс
```

Версія `lazy`:

```text
$ node src/lab/f5-d03/lighthouse.ts http://127.0.0.1:5191/ mobile
прогін 1 (mobile): LCP 4064 мс, CLS 0.024, TBT 0 мс
прогін 2 (mobile): LCP 3983 мс, CLS 0.024, TBT 0 мс
прогін 3 (mobile): LCP 4059 мс, CLS 0.024, TBT 0 мс
медіана: LCP 4059 мс, CLS 0.024, TBT 0 мс
```

Повторний запуск дав медіани 6283, 4363 і 4059 мс; CLS той самий. TBT у кількох прогонах був 1–14 мс замість нуля:
це короткі завдання, що в ту мить ледь перевищили 50 мс. Зверніть увагу, що в Lighthouse `lazy` обидва рази вийшов
трохи кращим за `after`, тоді як у Chrome на повільній мережі нижче вони однакові. Причину цієї різниці в розрахунку
Lighthouse ми не перевіряли, тож висновок про `lazy` спирається на польовий замір.

Скрипт для Chromium відкривав кожну версію на повільній мережі, з затримкою 150 мс і швидкістю 200 КБ на секунду, і
записував остаточні LCP і CLS з web-vitals і час завантаження файлів. Час завантаження скрипт бере з
`performance.getEntriesByType("resource")`: браузер веде запис про кожен завантажений файл, і поля `startTime` та
`responseEnd` кажуть, коли запит почався і коли прийшов останній байт. Скрипт користується тим самим клієнтом
`cdp.mjs`, що й скрипти лекції «Метрики»; він лежить і в теці цього дня. Перед запуском мають працювати Chrome з
відкритим протоколом і сервер дослідів з потрібною версією.

Файл `spa/src/lab/f5-d04/cdp.mjs`:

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

Файл `spa/src/lab/f5-d04/chrome-slow.mjs`, запуск з теки `spa`: `node src/lab/f5-d04/chrome-slow.mjs http://127.0.0.1:5191/ before`:

```js
// Одна версія сторінки бібліотеки в Chrome на повільній мережі (затримка 150 мс, 200 КБ на секунду): остаточні LCP
// і CLS з web-vitals і коли почався й закінчився запит обкладинки, шрифту і двох мініатюр.
// Chrome з відкритим протоколом і сервер дослідів з потрібною версією мають уже працювати.
// Запуск з теки spa: node src/lab/f5-d04/chrome-slow.mjs http://127.0.0.1:5191/ before
import { openPage } from "./cdp.mjs";

const [url, version] = process.argv.slice(2);
const page = await openPage();
const lines = [];
page.on((m) => {
  if (m.method === "Runtime.consoleAPICalled") lines.push(m.params.args.map((a) => a.value).join(" "));
});
// Без кешу і з повільною мережею: затримка в мілісекундах, швидкість у байтах на секунду.
await page.send("Network.setCacheDisabled", { cacheDisabled: true });
await page.send("Network.emulateNetworkConditions", {
  offline: false,
  latency: 150,
  downloadThroughput: 200_000,
  uploadThroughput: 100_000,
});
await page.goto(url);
await page.sleep(9000);
// performance.getEntriesByType("resource") — записи браузера про кожен завантажений файл: адреса, початок, кінець.
const res = JSON.parse(
  await page.evaluate(
    `JSON.stringify(performance.getEntriesByType("resource").map((e) => [e.name.replace(/^http:\\/\\/127\\.0\\.0\\.1:(\\d+)/, ":$1"), Math.round(e.startTime), Math.round(e.responseEnd)]))`,
  ),
);
const last = (name) => lines.filter((l) => l.startsWith(name)).at(-1);
console.log(`версія ${version}:`);
console.log(`  остаточні: ${last("LCP")}, ${last("CLS")}`);
for (const [name, start, end] of res.filter(([n]) => /cover|bookish|thumbs\/1\.png|thumbs\/12/.test(n)))
  console.log(`  ${name.padEnd(26)} від ${String(start).padStart(5)} до ${String(end).padStart(5)} мс`);
console.log(`  мініатюр завантажено: ${res.filter(([n]) => n.includes("/thumbs/")).length} з 12`);
await page.close();
process.exit(0);
```

```text
$ node src/lab/f5-d04/chrome-slow.mjs http://127.0.0.1:5191/ before
версія before:
  остаточні: LCP 7064 мс (poor), CLS 0.419 (poor)
  :5192/cover.png            від   699 до  7055 мс
  :5192/thumbs/1.png         від   700 до  2585 мс
  :5192/thumbs/12.png        від   700 до  5480 мс
  :5192/fonts/bookish.ttf    від   701 до  1279 мс
  мініатюр завантажено: 12 з 12
```

Той самий файл `chrome-slow.mjs` для версії `after`, сервер запущено з `after`, запуск з теки `spa`: `node src/lab/f5-d04/chrome-slow.mjs http://127.0.0.1:5191/ after`:

```text
$ node src/lab/f5-d04/chrome-slow.mjs http://127.0.0.1:5191/ after
версія after:
  остаточні: LCP 3988 мс (needs-improvement), CLS 0.000 (good)
  :5192/fonts/bookish.ttf    від   161 до   463 мс
  :5192/cover.png            від   775 до  3980 мс
  мініатюр завантажено: 0 з 12
```

Той самий файл `chrome-slow.mjs` для версії `lazy`, сервер запущено з `lazy`, запуск з теки `spa`: `node src/lab/f5-d04/chrome-slow.mjs http://127.0.0.1:5191/ lazy`:

```text
$ node src/lab/f5-d04/chrome-slow.mjs http://127.0.0.1:5191/ lazy
версія lazy:
  остаточні: LCP 4000 мс (needs-improvement), CLS 0.000 (good)
  :5192/fonts/bookish.ttf    від   162 до   464 мс
  :5192/cover.png            від   792 до  3996 мс
  мініатюр завантажено: 0 з 12
```

Повторний запуск дав ті самі рядки з різницею в кілька мілісекунд. Лише `lazy` отримав LCP 4004 мс, і оцінка стала
`poor`, бо межа «погано» — 4000 мс: так одна межа ділить майже однакові числа.

Розберемо, звідки виграш. CLS упав з 0,509 до 0,024 у Lighthouse і з 0,419 до нуля в полі: обкладинка має розміри,
банер має місце. LCP покращився з 6235 до 4480 мс у Lighthouse і з 7064 до 3988 мс у полі, і тут працюють три речі
разом. Мініатюри більше не вантажаться: у `before` усі дванадцять їхали одразу і ділили мережу з обкладинкою, у
`after` жодна, бо людина до них не прокрутила. Обкладинка має високий пріоритет. І шрифт, малий файл на 14 КБ,
приходить за 300 мс замість майже 600, бо підказка в `index.html` запускає його одразу.

Версія `lazy` дала майже той самий результат, що й `after`, з причин, розібраних у першій частині: у SPA зображення
з'являється в DOM лише після рендеру.

Ще одне спостереження з першої спроби. Спершу шрифтом був DejaVu Serif на 380 КБ, і тоді `after` у Lighthouse дав LCP
7815 мс проти 7223 у `before`, тобто гірше. Ймовірна причина: великий шрифт, підказаний наперед, забирав повільну
смугу в обкладинки. Підказка `preload` — не безкоштовна: вона ставить файл у чергу раніше за інші, і варто підказувати
лише те, що справді потрібне для першого екрана і не надто важке.

## Пара чисел у журнал

План дня просить дві пари чисел LCP і CLS: до змін і після, медіана трьох прогонів Lighthouse mobile. Для дослідної
сторінки бібліотеки рядки виглядали б так: «до: LCP 6235 мс, CLS 0,509; після: LCP 4480 мс, CLS 0,024». А поруч —
речення про те, що дало виграш: розміри зображень і місце під банер прибрали зсув, ліниві мініатюри і пріоритет
обкладинки звільнили для неї мережу. Саме таке речення план дня 61 радить мати на співбесіді.

## Що виконалося де

| Що | Коли й де | Що з цього видно |
|---|---|---|
| `width` і `height` | у браузері, під час побудови макета, до завантаження | місце під зображення, CLS без зсуву |
| `fetchpriority="high"` | у браузері, коли він ставить запит у чергу | зображення LCP раніше в черзі |
| `loading="lazy"` | у браузері, після побудови макета | зображення нижче екрана не вантажаться |
| `font-display: swap` | у браузері, поки шрифт їде | текст видно одразу запасним шрифтом |
| `<link rel="preload">` в `index.html` | у браузері, щойно він прочитав HTML | шрифт вантажиться до CSS і JavaScript |
| `preconnect` з компонента | у браузері, коли React рендерить компонент | підключення до CDN готове до першого запиту |

## Файли дослідів

Усі файли лекції лежать у теці `spa/src/lab/f5-d04/`. Версії `before` і `after` мають свої теки з `index.html`, версія
`lazy` збирається з теки `after`. Шрифт `bookish.ttf` — DejaVu Serif Display з вільною ліцензією. Сервер `server.ts`
віддає вибрану версію на порту 5191 і зображення зі шрифтом на порту 5192. Скрипт `docs/font-face.ts` запускає приклад
з розбору читання.

## Як перевірити самому

Команди для термінала, з теки `spa`:

```bash
npx vite build --config src/lab/f5-d04/vite.config.ts --mode before
npx vite build --config src/lab/f5-d04/vite.config.ts --mode after
npx vite build --config src/lab/f5-d04/vite.config.ts --mode lazy
node src/lab/f5-d04/server.ts before
node src/lab/f5-d03/lighthouse.ts http://127.0.0.1:5191/ mobile
node src/lab/f5-d04/chrome-slow.mjs http://127.0.0.1:5191/ before
npx vite
node src/lab/f5-d04/chrome-font.mjs http://localhost:5173/src/lab/f5-d04/font-js/index.html "підказка функцією preload з React"
npx vitest run theory/f5-d04 --reporter=verbose --disable-console-intercept
npx tsc --noEmit -p tsconfig.app.json
npx eslint src/lab/f5-d04
```

Сервер працює на `http://127.0.0.1:5191/`. Скрипт Lighthouse запускайте в другому терміналі, поки сервер працює; щоб
заміряти іншу версію, зупиніть сервер клавішами Ctrl+C і запустіть його з назвою `after` чи `lazy`. У Chrome з вікном
відкрийте вкладку Network, увімкніть «Disable cache» і сповільнення мережі і подивіться колонку Priority: в `after`
обкладинка має High, а мініатюри в списку не з'являються, доки ви не прокрутите. Скрипти `chrome-slow.mjs` і
`chrome-font.mjs` роблять ті самі заміри без рук, поки працюють Chrome з відкритим протоколом і сервер дослідів; для
сторінки `font-js` потрібен ще сервер розробки `npx vite`. Команду `npx vitest` для теорії можна запускати без
серверів.

Команда `tsc` перевіряє типи всього `spa/src`, тож помилки з файлів інших днів у її виводі теж будуть: `--noEmit`
просить лише перевірити, нічого не записуючи на диск, а `-p tsconfig.app.json` каже, яким файлом налаштувань
користуватися. Команда `eslint` запускає лінтер, тобто програму, що шукає в коді типові помилки й порушення правил.

## Типові хибні уявлення

**«Ширину задає CSS, отже, `width` і `height` не потрібні».** CSS дає ширину, а висоту до завантаження браузер може
порахувати лише з пропорції, і її дають атрибути.

**«Ліниве завантаження завжди економить».** Воно економить для зображень нижче першого екрана. Зображення LCP з
`loading="lazy"` браузер відкладає до побудови макета.

**«Високий пріоритет зайвим не буває».** Пріоритет відносний. Високий усім — це рівний для всіх, і зображення LCP
знову стоїть у черзі з рештою.

**«`font-display: swap` можна написати в `body`».** `font-display` — дескриптор правила `@font-face`. У звичайному
правилі браузер його ігнорує.

**«Підказка `preload` для шрифту не потребує `crossorigin`, бо шрифт на моєму сайті».** Шрифти завжди вантажаться в
режимі CORS, і без атрибута підказка не зійдеться із запитом CSS: шрифт поїде двічі.

**«Чим більше підказок, тим краще».** Кожна підказка ставить файл у чергу раніше за інші. Підказаний наперед великий
файл забирає мережу в того, що справді на першому екрані.

## Як це проявиться далі

День 5 запускає перевірки на кожен запит на злиття; збірка і тести, які ви пишете в цій фазі, стануть кроками цих
перевірок. День 6 налаштовує заголовки кешу: файли з хешем в імені кешують на рік, і після першого візиту зображення й
шрифти більше не їдуть мережею. День 9 додає в журнал рядок «кластер» з Lighthouse mobile на новій адресі.

## Перевірте себе

**1. Файл банера має розмір 1200 на 400 пікселів, а на телефоні він займає 412 пікселів завширшки. Що писати в `width`
і `height`?**

<details><summary>Відповідь</summary>

1200 і 400, справжні розміри файла. Браузер візьме ширину з CSS, а висоту порахує за пропорцією: близько 137 пікселів.

</details>

**2. Якому зображенню ставлять `fetchpriority="high"`?**

<details><summary>Відповідь</summary>

Одному, зображенню LCP першого екрана. Якщо поставити його всім, пріоритет перестає щось означати.

</details>

**3. Чому `loading="lazy"` на банері в SPA шкодить менше, ніж на сторінці з HTML із сервера?**

<details><summary>Відповідь</summary>

У SPA зображення з'являється лише після рендеру React, коли стилі вже є і макет будується одразу. На сторінці з HTML
із сервера браузер міг би почати вантажити банер одразу, а ліниве завантаження змушує його чекати макета.

</details>

**4. Що побачить людина, поки шрифт з `font-display: swap` ще їде?**

<details><summary>Відповідь</summary>

Текст, намальований запасним шрифтом. Коли власний шрифт приїде, браузер його підмінить.

</details>

**5. Чим відрізняються `preconnect` і `preload`?**

<details><summary>Відповідь</summary>

`preconnect` лише готує підключення до сервера, не знаючи, що з нього знадобиться. `preload` починає вантажити
конкретний файл.

</details>

**6. Підказка `<link rel="preload" href="/fonts/a.woff2" as="font">` стоїть у `<head>`, а сервер бачить два запити
шрифту. Що виправити?**

<details><summary>Відповідь</summary>

Додати `crossorigin`. Шрифт із CSS вантажиться в режимі CORS, а підказка без атрибута робить звичайний запит, і
браузер не бере її результат.

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| CDN | мережа серверів, що віддає статичні файли; для браузера — окремий сервер |
| джерело | протокол, ім'я сервера і порт разом; інший порт — інше джерело |
| DNS | система, що перетворює ім'я сервера на його числову адресу |
| зсув макета | елементи сторінки посунулися без дії людини |
| `fetchpriority` | атрибут, що просить браузер вантажити файл раніше чи пізніше за інші |
| ліниве завантаження | зображення вантажиться, лише коли наближається до видимої частини |
| `@font-face` | правило CSS, що описує власний шрифт |
| дескриптор | рядок усередині `@font-face`, як `font-display` |
| період блокування | час, коли текст з власним шрифтом невидимий |
| період підміни | час, коли текст видно запасним шрифтом і власний ще може його замінити |
| підказка браузеру | `<link>`, що просить почати роботу наперед: `preconnect`, `dns-prefetch`, `preload` |
| `preconnect` | підключитися до сервера заздалегідь |
| `prefetchDNS` | лише знайти адресу сервера за ім'ям |
| `preload` | почати вантажити конкретний файл заздалегідь |
| CORS | правила, за якими сторінка читає відповіді з іншого джерела; шрифти завжди вантажаться за ними |

## Що читати далі

- [Розбір читання до цього дня](../reading/f5-d04-reading.md): що саме написано на сторінках `preload`, `preconnect`,
  `prefetchDNS` і `<link>` довідника React, `HTMLImageElement: fetchPriority property` і `font-display CSS at-rule
  descriptor` довідника MDN, у статтях `Optimize resource loading with the Fetch Priority API`, `The performance
  effects of too much lazy loading` і `Best practices for fonts`, з дослівним запуском прикладу `@font-face` з
  останньої.

---

Лекцію написано для цього плану. Вона спирається на документацію React 19, MDN і статті web.dev та на власні запуски,
описані поруч із кожним результатом. Тексти переказано своїми словами, а права на них належать їхнім авторам.
