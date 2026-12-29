# Лекція. Фаза 4, день 2. Стрімінг на сервері

Учора сервер малював сторінку функцією `renderToString`: викликав компоненти, отримував рядок HTML і відсилав його
одним шматком. Поки дані беруться миттєво, цього досить. Але справжня сторінка часто має повільну частину: відгуки з
окремої бази, рекомендації від іншого сервісу, історію цін. Сьогодні ви побачите, що з такою частиною робить
`renderToString`, і заміните його на **стрімінг**, тобто відсилання HTML частинами: спершу те, що готове одразу, а
повільну частину пізніше, у тій самій відповіді. Наприкінці ви зламаєте стрімінг двома способами, які трапляються на
практиці. Скільки займає кожна частина, сказано в розділі «Як читати цю лекцію».

Числа й вивід у лекції отримано на React 19.3.1 і react-dom 19.3.1, Vite 8.3.6, Vitest 5.1.0 і Node 24.22.0. Сторінки
ми відкривали ще й у Chrome 158 без вікна.

Практика дня — сторінка монети з повільною історією угод: ви переведете її сервер на стрімінг і розставите межі
`<Suspense>`. Щоб не показувати розв'язку, лекція бере домашню бібліотеку з учорашнього дня: заголовок, список книжок,
кнопку «Прочитано» і повільні відгуки читачів.

**Після лекції ви зможете пояснити:**

- чому `renderToString` не чекає повільних даних і що він віддає замість них;
- що таке оболонка сторінки і як межі `<Suspense>` вирішують, що в неї потрапить;
- як `renderToPipeableStream` віддає HTML частинами і що за прихований `<div>` і скрипт приходять у другій частині;
- чому сторінку зі стрімінгом треба оживляти скриптом з оболонки, а не з кінця шаблону;
- чому одна межа `<Suspense>` над усією сторінкою знищує користь від стрімінгу;
- що відбувається з помилкою всередині межі і навіщо `onAllReady` і `prerender`;
- як проміжний сервер, що збирає відповідь цілком, ламає стрімінг.

## Як читати цю лекцію

Лекція довга, тому її поділено на дві частини. Кожна частина розрахована на один підхід і закінчується дослідом, який
можна запустити. Між частинами можна зупинитися на годину чи на день: друга починає з кількох речень про те, що з
першої для неї потрібне. Перша частина закінчується розділом «Що винести з частини» з кількома твердженнями, які варто
забрати з собою, і короткою зупинкою із запитаннями лише за цією частиною. Друга частина закінчується запитаннями за
всю лекцію.

Час у таблиці пораховано за обсягом тексту, по тисячі символів за хвилину, з округленням до п'яти хвилин угору. У час
першої частини входить вступ лекції і цей розділ, у час другої розділи від «Файли дослідів» до кінця. Запуск дослідів
іде понад цей час.

| Частина | Назва | Про що вона | Час | Що ви вмієте після неї |
|---|---|---|---|---|
| 1 | Від рядка до потоку | повільні дані і `renderToString`; оболонка й межі `<Suspense>`; учорашній сервер на `renderToPipeableStream`; два шматки в терміналі | 30 хвилин | перевести сервер на стрімінг і побачити шматки відповіді |
| 2 | Гідратація, пастки й помилки | коли браузер оживляє сторінку і `bootstrapModules`; одна межа над усією сторінкою; помилка всередині межі; `onAllReady` і `prerender`; проксі, що збирає відповідь; запитання за всю лекцію | 25 хвилин | оживити оболонку раніше за повільні дані і знайти, що ламає стрімінг |

**Разом на всю лекцію:** 55 хвилин.

## Частина 1 з 2. Від рядка до потоку

Ця частина показує, що робить `renderToString` з повільними даними, пояснює оболонку й межі `<Suspense>` і переводить
сервер учорашнього дня на потоковий рендер. З учорашнього дня знадобляться `renderToString`, `hydrateRoot` і сервер на
`node:http` з Vite у режимі middleware.

## Повільні дані і `renderToString`

Почнемо з даних. Відгуки читачів «вантажаться з бази» дві секунди: функція `loadReviews` повертає **проміс**, тобто
об'єкт, який пообіцяв значення пізніше, і виконує його через задану кількість мілісекунд.

Файл `spa/src/lab/f4-d02/reviews.ts`:

```ts
// Відгуки читачів: на сервері вони приходять із затримкою, як із повільної бази.
export type Review = { id: number; book: string; text: string };

export const REVIEWS: Review[] = [
  { id: 1, book: "Кобзар", text: "Перечитую щороку." },
  { id: 2, book: "Лісова пісня", text: "Читав уголос усією родиною." },
];

// Повертає проміс з відгуками через delayMs мілісекунд; fail робить так, ніби база впала.
export function loadReviews(delayMs: number, fail = false): Promise<Review[]> {
  return new Promise((resolve, reject) =>
    setTimeout(() => (fail ? reject(new Error("база відгуків не відповіла")) : resolve(REVIEWS)), delayMs),
  );
}
```

Сторінка показує книжки одразу, а відгуки читає з проміса через `use`. `use` — функція React, що читає значення
проміса. Поки проміс не виконався, `use` зупиняє рендер компонента, і найближча межа `<Suspense>` показує свій
запасний вміст, `fallback`. Параметр `layout` знадобиться в розділі про оболонку: `"parts"` ставить межу лише навколо
відгуків, `"whole"` — над усією сторінкою. Ефект у `ReadCounter` ставить мітку `hydrated` у журнал продуктивності
браузера, щоб ми могли виміряти, коли кнопку оживлено.

Файл `spa/src/lab/f4-d02/Page.tsx`:

```tsx
// Сторінка бібліотеки для стрімінгу: швидкий список книжок і повільні відгуки під межею Suspense.
import { Suspense, use, useEffect, useState } from "react";
import type { Review } from "./reviews";

const BOOKS = ["Кобзар", "Тіні забутих предків", "Лісова пісня"];

function Reviews({ reviews }: { reviews: Promise<Review[]> }) {
  // use зупиняє рендер, доки проміс не виконався; найближча межа Suspense показує запасний вміст.
  const list = use(reviews);
  return (
    <ul className="reviews">
      {list.map((r) => (
        <li key={r.id}>
          «{r.book}»: {r.text}
        </li>
      ))}
    </ul>
  );
}

function ReadCounter() {
  const [read, setRead] = useState(0);
  // Мітка в журналі продуктивності браузера: кнопку гідратовано.
  useEffect(() => {
    performance.mark("hydrated");
  }, []);
  return <button onClick={() => setRead(read + 1)}>Прочитано: {read}</button>;
}

// layout="parts": оболонка — заголовок, книжки й кнопка, а межа лише навколо відгуків.
// layout="whole": одна межа над усією сторінкою, як у пастці дня.
export function Page({ reviews, layout }: { reviews: Promise<Review[]>; layout: "parts" | "whole" }) {
  const content = (
    <main>
      <h1>Домашня бібліотека</h1>
      <ul>
        {BOOKS.map((b) => (
          <li key={b}>{b}</li>
        ))}
      </ul>
      <ReadCounter />
      <h2>Відгуки</h2>
      {layout === "parts" ? (
        <Suspense fallback={<p className="loading">Завантажую відгуки…</p>}>
          <Reviews reviews={reviews} />
        </Suspense>
      ) : (
        <Reviews reviews={reviews} />
      )}
    </main>
  );
  return layout === "parts" ? content : <Suspense fallback={<p className="loading">Завантажую сторінку…</p>}>{content}</Suspense>;
}
```

Тепер дослід рендерить цю сторінку трьома способами в середовищі `node`, як на сервері. Перший — учорашній
`renderToString`. Другий — `prerenderToNodeStream` з пакета `react-dom/static`, функція для генерації сторінок
заздалегідь. Третій — `renderToPipeableStream`, функція для стрімінгу в Node. Для кожного дослід друкує, коли з'явився
HTML і чи є в ньому відгуки. Третій спосіб пише HTML у **потік на запис**, `Writable` з модуля `node:stream`: це
об'єкт, у який хтось пише шматки даних, а наш лише друкує кожен шматок, щойно той прийшов. Другий спосіб віддає HTML
потоком на читання `prelude`, і цикл `for await` збирає з нього шматки один за одним.

Файл `spa/src/lab/f4-d02/three-ways.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f4-d02/three-ways.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment node
// Та сама сторінка трьома способами: renderToString, prerenderToNodeStream і renderToPipeableStream.
// Для кожного видно, коли з'явився перший HTML і чи є в ньому відгуки.
import { Writable } from "node:stream";
import { renderToPipeableStream, renderToString } from "react-dom/server";
import { prerenderToNodeStream } from "react-dom/static";
import { test } from "vitest";
import { Page } from "./Page";
import { loadReviews } from "./reviews";

const has = (html: string) => (html.includes("Перечитую щороку") ? "є" : "немає, лише «Завантажую відгуки…»");

test("renderToString", () => {
  const t0 = Date.now();
  const html = renderToString(<Page reviews={loadReviews(2000)} layout="parts" />);
  console.log(`renderToString: рядок через ${Date.now() - t0} мс, відгуки: ${has(html)}`);
});

test("prerenderToNodeStream", async () => {
  const t0 = Date.now();
  const { prelude } = await prerenderToNodeStream(<Page reviews={loadReviews(2000)} layout="parts" />);
  let html = "";
  for await (const chunk of prelude) html += chunk;
  console.log(`prerenderToNodeStream: HTML через ${Date.now() - t0} мс, відгуки: ${has(html)}`);
});

test("renderToPipeableStream", async () => {
  const t0 = Date.now();
  await new Promise<void>((resolve) => {
    let n = 0;
    const out = new Writable({
      write(chunk, _encoding, done) {
        console.log(`renderToPipeableStream: шматок ${++n} через ${Date.now() - t0} мс, відгуки: ${has(String(chunk))}`);
        done();
      },
      final(done) {
        resolve();
        done();
      },
    });
    const { pipe } = renderToPipeableStream(<Page reviews={loadReviews(2000)} layout="parts" />, {
      onShellReady: () => pipe(out),
    });
  });
});
```

```text
$ npx vitest run src/lab/f4-d02/three-ways.test.tsx --reporter=verbose --disable-console-intercept
renderToString: рядок через 9 мс, відгуки: немає, лише «Завантажую відгуки…»
 ✓ src/lab/f4-d02/three-ways.test.tsx > renderToString
prerenderToNodeStream: HTML через 2004 мс, відгуки: є
renderToPipeableStream: шматок 1 через 2 мс, відгуки: немає, лише «Завантажую відгуки…»
 ✓ src/lab/f4-d02/three-ways.test.tsx > prerenderToNodeStream
renderToPipeableStream: шматок 2 через 2003 мс, відгуки: є
 ✓ src/lab/f4-d02/three-ways.test.tsx > renderToPipeableStream
 Test Files  1 passed (1)
      Tests  3 passed (3)
```

`renderToString` повернув рядок через 9 мс, але відгуків у ньому немає, лише «Завантажую відгуки…». Довідник
попереджає про це прямо: якщо компонент зупиняє рендер, `renderToString` не чекає, а кладе в HTML запасний вміст
найближчої межі. Відгуки з'являться лише тоді, коли в браузері завантажиться код і сам їх отримає.

`prerenderToNodeStream` пішов у протилежний бік: він чекав усі дві секунди і віддав HTML уже з відгуками. Довідник
називає його функцією для генерації статичних сторінок, англійською static site generation, скорочено SSG: вона чекає
всіх даних, перш ніж віддати хоч щось. Для сторінки, яку збирають один раз під час збірки, це саме те, що треба. Для
відповіді на запит людини — ні: людина дві секунди дивиться на білий екран.

`renderToPipeableStream` поєднав обидва: перший шматок прийшов через 2 мс без відгуків, другий через 2003 мс з
відгуками. Мілісекунди від запуску до запуску трохи інші, а порядок і вміст шматків ті самі. Це і є стрімінг. Решта
лекції розбирає, як він працює.

## Оболонка і межі `<Suspense>`

`renderToPipeableStream` ділить сторінку межами `<Suspense>`. Усе, що стоїть поза будь-якою межею, довідник називає
**оболонкою**, англійською shell: «The part of your app outside of any `<Suspense>` boundaries is called *the shell*».
Оболонку React відсилає першою, разом із запасним вмістом кожної межі. Вміст межі, який зупинився на повільних даних,
React дорендерить пізніше і дошле в тій самій відповіді.

У нашій сторінці з `layout="parts"` в оболонці стоять заголовок, список книжок, кнопка «Прочитано», заголовок
«Відгуки» і запасний вміст «Завантажую відгуки…». Поза оболонкою лишаються самі відгуки.

`renderToPipeableStream` повертає об'єкт з функцією `pipe`, яка спрямовує HTML у потік Node, і функцією `abort`, яка
змушує React здатися. Головне — параметри. Довідник описує їх у розділі `Reference`:

- `onShellReady` викликається, щойно оболонку відрендерено. Тут ставлять код відповіді й викликають `pipe`, щоб почати
  стрімінг.
- `onAllReady` викликається, коли відрендерено все, разом з усіма межами. Довідник радить його для пошукових роботів і
  генерації статичних сторінок.
- `onError` викликається на кожну помилку на сервері, і на ту, з якої React відновиться, і на ту, з якої ні.
- `onShellError` викликається, якщо помилка сталася в самій оболонці. Тоді в потік ще не пішло жодного байта, і можна
  відіслати запасну сторінку.
- `bootstrapModules` — адреси модулів, які React сам вставить у HTML тегом `<script type="module">`. Сюди ставлять
  браузерний вхід, що викликає `hydrateRoot`.

## Учорашній сервер на потоці

План дня просить переписати вчорашній сервер на `renderToPipeableStream`. Серверний вхід тепер не повертає рядок, а
запускає потоковий рендер і передає йому параметри сервера:

Файл `spa/src/lab/f4-d02/entry-server.tsx`:

```tsx
// Серверна частина: запускає потоковий рендер сторінки для однієї адреси.
import { renderToPipeableStream, type RenderToPipeableStreamOptions } from "react-dom/server";
import { Page } from "./Page";
import { loadReviews } from "./reviews";

export function renderStream(url: string, options: RenderToPipeableStreamOptions) {
  const params = new URL(url, "http://localhost").searchParams;
  // Відгуки «вантажаться з бази» 2 с; ?fail робить так, ніби база впала, ?layout=whole ставить одну межу над усім.
  const reviews = loadReviews(2000, params.has("fail"));
  const layout = params.get("layout") === "whole" ? "whole" : "parts";
  return renderToPipeableStream(<Page reviews={reviews} layout={layout} />, options);
}
```

Браузерний вхід майже той самий, що вчора. Відгуки в браузері беруться без затримки: справжні фреймворки передають
браузеру дані, з якими рендерив сервер, а ми для простоти даємо ті самі відгуки одразу. `onRecoverableError` друкує в
консоль помилки, з яких React відновився сам, бо в розділі про помилки вони знадобляться.

Файл `spa/src/lab/f4-d02/entry-client.tsx`:

```tsx
// Браузерна частина: гідратує сторінку. Відгуки в браузері беруться одразу, без затримки.
import { hydrateRoot } from "react-dom/client";
import { Page } from "./Page";
import { loadReviews } from "./reviews";

const layout = new URLSearchParams(location.search).get("layout") === "whole" ? "whole" : "parts";
hydrateRoot(document.getElementById("root")!, <Page reviews={loadReviews(0)} layout={layout} />, {
  onRecoverableError: (error) => console.log("onRecoverableError:", (error as Error).message.split("\n")[0]),
});
```

Файл `spa/src/lab/f4-d02/index.html`, шаблон сторінки, який читає сервер:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <title>Домашня бібліотека, стрімінг</title>
  </head>
  <body>
    <div id="root"><!--ssr-outlet--></div>
    <script type="module" src="/src/lab/f4-d02/entry-client.tsx"></script>
  </body>
</html>
```

Файл `spa/src/lab/f4-d02/server.ts`, запуск з теки `spa`: `node src/lab/f4-d02/server.ts`:

```ts
/// <reference types="node" />
// Учорашній сервер, переписаний на renderToPipeableStream: HTML іде в браузер частинами.
// Запуск з теки spa: node src/lab/f4-d02/server.ts
import { readFileSync } from "node:fs";
import { createServer } from "node:http";
import { Writable } from "node:stream";
import { createServer as createViteServer } from "vite";

const template = readFileSync(new URL("./index.html", import.meta.url), "utf-8");
const server = createServer();
// configFile: false — без vite.config.ts і плагіна React: JSX Vite перетворює сам, а скрипт-преамбула швидкого
// оновлення компонентів, яку плагін вимагає раніше за будь-який модуль, тут не потрібна.
const vite = await createViteServer({
  configFile: false,
  server: { middlewareMode: true, ws: { server } },
  appType: "custom",
});

server.on("request", (req, res) => {
  vite.middlewares(req, res, async () => {
    const url = req.url ?? "/";
    const started = Date.now();
    const params = new URL(url, "http://localhost").searchParams;
    // ?bot імітує пошукового робота: йому віддаємо сторінку цілком, коли готове все.
    const bot = params.has("bot");
    // ?boot=react: тег браузерного входу ставить React у кінці оболонки, а не шаблон у кінці сторінки.
    const bootByReact = params.get("boot") === "react";
    const page = await vite.transformIndexHtml(url, template);
    const [head, rest] = page.split("<!--ssr-outlet-->");
    let tail = rest;
    if (bootByReact) tail = tail.replace(/\s*<script type="module" src="[^"]*entry-client[^"]*"><\/script>/, "");
    const { renderStream } = await vite.ssrLoadModule("/src/lab/f4-d02/entry-server.tsx");

    const start = () => {
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
      res.write(head);
      // React пише в цей потік частини сторінки; коли він закінчить, дописуємо кінець шаблону.
      const body = new Writable({
        write(chunk, _encoding, done) {
          res.write(chunk, done);
        },
        final(done) {
          res.end(tail);
          done();
        },
      });
      pipe(body);
    };
    const { pipe } = renderStream(url, {
      bootstrapModules: bootByReact ? ["/src/lab/f4-d02/entry-client.tsx"] : undefined,
      onShellReady() {
        console.log(`${url}: оболонка готова через ${Date.now() - started} мс`);
        if (!bot) start();
      },
      onAllReady() {
        console.log(`${url}: усе готово через ${Date.now() - started} мс`);
        if (bot) start();
      },
      onShellError() {
        res.writeHead(500, { "Content-Type": "text/html; charset=utf-8" }).end("<h1>Щось пішло не так</h1>");
      },
      onError(error: unknown) {
        console.log(`${url}: помилка рендеру через ${Date.now() - started} мс: ${(error as Error).message}`);
      },
    });
  });
});
server.listen(5182, "127.0.0.1", () => console.log("сервер слухає http://127.0.0.1:5182/"));
```

Тип `RenderToPipeableStreamOptions` у серверному вході — це тип об'єкта параметрів `renderToPipeableStream`, тож
TypeScript перевіряє, що сервер передає лише відомі поля.

Пройдемо обробник сторінки. Шаблон ділиться міткою на дві частини: `head`, усе до кореня й початок `<div id="root">`,
і `tail`, кінець кореня, тег браузерного входу й кінець документа. Коли оболонка готова, `start` відсилає заголовки
відповіді й `head`, а потім викликає `pipe` з потоком `body`. **Потік на запис**, `Writable` з модуля `node:stream`, —
об'єкт, у який хтось пише шматки даних; наш пересилає кожен шматок від React у відповідь `res`. Коли React закінчив,
Node викликає `final`, і він дописує `tail` і закриває відповідь. Без такої обгортки `pipe` закрив би відповідь сам, і
кінця шаблону браузер би не отримав.

Два параметри адреси керують дослідами: `?bot` вмикає режим пошукового робота, а `?boot=react` віддає тег браузерного
входу самому React через `bootstrapModules`. Про обидва — нижче. І ще одна відмінність від учорашнього сервера:
`configFile: false`. Учора Vite брав `vite.config.ts` проєкту з плагіном React, а той вимагає, щоб його
скрипт-преамбула для швидкого оновлення компонентів виконалася раніше за будь-який модуль сторінки. У розділі «Коли
браузер оживляє сторінку» модуль сторінки запускається з атрибутом `async`, раніше за преамбулу, і наш запуск дав
помилку «@vitejs/plugin-react can't detect preamble. Something is wrong». Без конфігурації Vite перетворює JSX сам, і
преамбула не потрібна.

Запустіть сервер з теки `spa`:

Команди для термінала, з теки `spa`:

```bash
node src/lab/f4-d02/server.ts
```

## Два шматки в терміналі

План дня просить подивитися на відповідь командою `curl -N`. Прапорець `-N` вимикає буфер `curl`, і програма друкує
кожен шматок, щойно він прийшов. У терміналі ви побачите, як спершу з'являється сторінка до заголовка «Відгуки» і
заглушка, а через дві секунди дописується решта. Ось уся відповідь після того, як вона прийшла:

```text
$ curl -N http://127.0.0.1:5182/
<!doctype html>
<html lang="uk">
  <head>
    <script type="module" src="/@vite/client"></script>

    <meta charset="UTF-8" />
    <title>Домашня бібліотека, стрімінг</title>
  </head>
  <body>
    <div id="root"><main><h1>Домашня бібліотека</h1><ul><li>Кобзар</li><li>Тіні забутих предків</li><li>Лісова пісня</li></ul><button>Прочитано: <!-- -->0</button><h2>Відгуки</h2><!--$?--><template id="B:0"></template><p class="loading">Завантажую відгуки…</p><!--/$--></main><script>requestAnimationFrame(function(){$RT=performance.now()});</script><div hidden id="S:0"><ul class="reviews"><li>«<!-- -->Кобзар<!-- -->»: <!-- -->Перечитую щороку.</li><li>«<!-- -->Лісова пісня<!-- -->»: <!-- -->Читав уголос усією родиною.</li></ul></div><script>$RB=[];$RV=function(a){$RT=performance.now();for(var b=0;b<a.length;b+=2){var c=a[b],e=a[b+1];null!==e.parentNode&&e.parentNode.removeChild(e);var f=c.parentNode;if(f){var g=c.previousSibling,h=0;do{if(c&&8===c.nodeType){var d=c.data;if("/$"===d||"/&"===d)if(0===h)break;else h--;else"$"!==d&&"$?"!==d&&"$~"!==d&&"$!"!==d&&"&"!==d||h++}d=c.nextSibling;f.removeChild(c);c=d}while(c);for(;e.firstChild;)f.insertBefore(e.firstChild,c);g.data="$";g._reactRetry&&requestAnimationFrame(g._reactRetry)}}a.length=0};
$RC=function(a,b){if(b=document.getElementById(b))(a=document.getElementById(a))?(a.previousSibling.data="$~",$RB.push(a,b),2===$RB.length&&("number"!==typeof $RT?requestAnimationFrame($RV.bind(null,$RB)):(a=performance.now(),setTimeout($RV.bind(null,$RB),2300>a&&2E3<a?2300-a:$RT+300-a)))):b.parentNode.removeChild(b)};$RC("B:0","S:0")</script></div>
    <script type="module" src="/src/lab/f4-d02/entry-client.tsx"></script>
  </body>
</html>
```

Розберемо, що надіслав React. У першому шматку оболонка закінчується так: `<!--$?--><template id="B:0"></template><p
class="loading">Завантажую відгуки…</p><!--/$-->`. Коментарі `<!--$?-->` і `<!--/$-->` позначають межу `<Suspense>`,
яка ще чекає, а порожній `<template id="B:0">` — її мітка. У другому шматку прийшов `<div hidden id="S:0">` з готовими
відгуками: атрибут `hidden` ховає його від очей. За ним іде скрипт з функціями `$RC` і `$RV` і виклик
`$RC("B:0","S:0")`. Цей скрипт знаходить межу за міткою `B:0`, прибирає з неї заглушку і переносить туди вміст з
`S:0`. Довідник описує це так: React надсилає решту HTML разом із вбудованим тегом `<script>`, що замінює запасний
вміст цим HTML. Усе це працює без React у браузері: скрипт крихітний, а бандл застосунку ще може вантажитися.

Щоб побачити час, скрипт `chunks.ts` просить сторінку й друкує кожен шматок відповіді: коли він прийшов, скільки
байтів і який у ньому видимий текст без тегів і скриптів. `response.body!.getReader()` дає читача тіла відповіді, і
кожен виклик `reader.read()` повертає наступний шматок, щойно той прийшов мережею. `TextDecoder` перетворює байти на
текст; параметр `{ stream: true }` каже, що буква може розірватися між шматками, і її треба дочекатися.

Файл `spa/src/lab/f4-d02/chunks.ts`, запуск з теки `spa`: `node src/lab/f4-d02/chunks.ts`:

```ts
/// <reference types="node" />
// Просить сторінку й друкує кожен шматок відповіді: коли він прийшов, скільки в ньому байтів і з чого він починається.
// Запуск з теки spa: node src/lab/f4-d02/chunks.ts http://127.0.0.1:5182/
const url = process.argv[2] ?? "http://127.0.0.1:5182/";
const started = Date.now();
const response = await fetch(url);
const reader = response.body!.getReader();
const decoder = new TextDecoder();
for (let n = 1; ; n++) {
  const { done, value } = await reader.read();
  if (done) break;
  const text = decoder.decode(value, { stream: true });
  const visible = text.replace(/<script[\s\S]*?<\/script>/g, "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
  console.log(`шматок ${n}: через ${Date.now() - started} мс, ${value.length} байтів; текст: ${visible.slice(0, 90) || "—"}`);
}
console.log(`кінець відповіді через ${Date.now() - started} мс`);
```

```text
$ node src/lab/f4-d02/chunks.ts "http://127.0.0.1:5182/"
шматок 1: через 168 мс, 657 байтів; текст: Домашня бібліотека, стрімінг Домашня бібліотека Кобзар Тіні забутих предків Лісова пісня П
шматок 2: через 2143 мс, 1109 байтів; текст: « Кобзар »: Перечитую щороку. « Лісова пісня »: Читав уголос усією родиною.
шматок 3: через 2144 мс, 100 байтів; текст: —
кінець відповіді через 2145 мс
$ node src/lab/f4-d02/chunks.ts "http://127.0.0.1:5182/?bot"
шматок 1: через 2075 мс, 711 байтів; текст: Домашня бібліотека, стрімінг Домашня бібліотека Кобзар Тіні забутих предків Лісова пісня П
шматок 2: через 2080 мс, 100 байтів; текст: —
кінець відповіді через 2082 мс
$ node src/lab/f4-d02/chunks.ts "http://127.0.0.1:5182/?layout=whole"
шматок 1: через 68 мс, 239 байтів; текст: Домашня бібліотека, стрімінг
шматок 2: через 2061 мс, 472 байтів; текст: Домашня бібліотека Кобзар Тіні забутих предків Лісова пісня Прочитано: 0 Відгуки « Кобзар 
шматок 3: через 2063 мс, 100 байтів; текст: —
кінець відповіді через 2064 мс
$ node src/lab/f4-d02/chunks.ts "http://127.0.0.1:5182/?boot=react"
шматок 1: через 71 мс, 832 байтів; текст: Домашня бібліотека, стрімінг Домашня бібліотека Кобзар Тіні забутих предків Лісова пісня П
шматок 2: через 2066 мс, 1109 байтів; текст: « Кобзар »: Перечитую щороку. « Лісова пісня »: Читав уголос усією родиною.
шматок 3: через 2067 мс, 25 байтів; текст: —
кінець відповіді через 2068 мс
```

Перший запит, на `/`, дав три шматки. Перший прийшов через 168 мс: це оболонка, разом з назвою вкладки, книжками і
кнопкою. Довше, ніж 2 мс у Vitest, бо Vite під час першого запиту перетворював модулі. Другий шматок прийшов через
2143 мс з відгуками, третій, на 100 байтів, — кінець шаблону. Отже, перевірка плану виконана: два шматки змісту з
інтервалом близько двох секунд. Решту трьох запитів розберемо в розділах нижче. Повторний запуск 14.12.2026 дав ті
самі шматки тих самих розмірів, лише мілісекунди інші: 122 і 2111 мс для першого запиту.

## Що винести з частини 1

- `renderToString` не чекає повільних даних і кладе в HTML запасний вміст межі; `prerenderToNodeStream` чекає всіх
  даних, перш ніж віддати хоч щось.
- `renderToPipeableStream` відсилає оболонку одразу, а вміст межі `<Suspense>` дошле в тій самій відповіді, щойно дані
  будуть готові.
- Оболонка — усе, що поза межами `<Suspense>`, разом із їхнім запасним вмістом.
- У другому шматку приходить прихований `<div>` з готовим HTML і маленький скрипт, що ставить його на місце заглушки.

## Зупинка після частини 1: перевірте себе

**1. Що отримає людина від `renderToString`, якщо відгуки вантажаться дві секунди?**

<details><summary>Відповідь</summary>

Сторінку одразу, але замість відгуків — запасний вміст межі «Завантажую відгуки…». Відгуки з'являться лише тоді, коли
в браузері завантажиться код і сам їх отримає.

</details>

**2. Що потрапляє в оболонку сторінки з `layout="parts"`?**

<details><summary>Відповідь</summary>

Заголовок, список книжок, кнопка «Прочитано», заголовок «Відгуки» і запасний вміст межі навколо відгуків. Самі відгуки
поза оболонкою.

</details>

**3. Що роблять прихований `<div hidden id="S:0">` і виклик `$RC("B:0","S:0")` у другому шматку?**

<details><summary>Відповідь</summary>

`<div>` несе готовий HTML відгуків, схований від очей, а скрипт знаходить межу за міткою `B:0`, прибирає з неї
заглушку і переносить туди вміст з `S:0`. Для цього не потрібен React у браузері.

</details>


## Частина 2 з 2. Гідратація, пастки й помилки

Ця частина вимірює, коли браузер оживляє сторінку зі стрімінгом, а потім ламає стрімінг двома способами: однією межею
над усією сторінкою і проксі, що збирає відповідь цілком. Ще вона показує, що буває з помилкою всередині межі і що
віддати пошуковому роботу. З першої частини знадобляться сервер дня, скрипт `chunks.ts` і його вивід.

## Коли браузер оживляє сторінку

Стрімінг показав книжки рано. А коли запрацює кнопка «Прочитано»? Скрипт для Chrome відкривав сторінку, через секунду
клацав кнопку і записував, коли з'явилися заглушка, книжки й відгуки і коли ефект поставив мітку `hydrated`.
Спостерігача за DOM скрипт ставив до першого байта сторінки, тож час видно з точністю до кадру.

Скрипт `chrome-stream.mjs` говорить із Chrome через протокол інструментів розробника, тобто через набір команд, якими
програма керує браузером, і користується маленьким клієнтом `cdp.mjs`, тим самим, що в лекції «Тести компонентів».
Перед запуском мають працювати три програми: Chrome з відкритим протоколом, наприклад
`google-chrome --headless=new --remote-debugging-port=9222` (інший порт передайте змінною `CDP_PORT`), сервер дня
`node src/lab/f4-d02/server.ts` і проксі `node src/lab/f4-d02/proxy.ts` з розділу «Проміжна ланка, що збирає
відповідь». Адреси сторінок скрипт отримує аргументами.

Файл `spa/src/lab/f4-d02/cdp.mjs`:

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

Файл `spa/src/lab/f4-d02/chrome-stream.mjs`, запуск з теки `spa`: `node src/lab/f4-d02/chrome-stream.mjs http://127.0.0.1:5182/ "http://127.0.0.1:5182/?boot=react" "http://127.0.0.1:5182/?layout=whole&boot=react" "http://127.0.0.1:5182/?fail&boot=react" "http://127.0.0.1:5183/?boot=react"`:

```js
// Сторінка зі стрімінгом у справжньому Chrome: коли на екрані з'являється перший вміст, коли відгуки і коли кнопку
// гідратовано, і що дає клацання «Прочитано» через секунду. Адреси сторінок передають аргументами. Перед запуском мають
// працювати Chrome з відкритим протоколом інструментів розробника, сервер дня на 5182 і, для адреси з 5183, проксі.
import { openPage } from './cdp.mjs'

const page = await openPage()
const logs = []
page.on((m) => {
  if (m.method === 'Runtime.consoleAPICalled') {
    const a = m.params.args.map((x) => x.value ?? x.description ?? '').join(' ')
    if (!/\[vite\]|Vite server|React DevTools/.test(a)) logs.push(`console.${m.params.type}: ${a.split('\n')[0]}`)
  }
  if (m.method === 'Runtime.exceptionThrown') logs.push('помилка: ' + (m.params.exceptionDetails.exception?.description ?? '').split('\n')[0])
})
// Ще до першого байта сторінки ставимо спостерігача: він запише, коли в DOM з'явилися заглушка і відгуки.
await page.send('Page.addScriptToEvaluateOnNewDocument', { source: `
  window.__seen = {};
  new MutationObserver(() => {
    for (const [k, sel] of [['заглушка', '.loading'], ['відгуки', '.reviews'], ['книжки', 'main h1']])
      if (!window.__seen[k] && document.querySelector(sel)) window.__seen[k] = Math.round(performance.now());
  }).observe(document, { childList: true, subtree: true });` })
for (const url of process.argv.slice(2)) {
  logs.length = 0
  await page.goto(url)
  // goto сам чекає 800 мс; клацаємо «Прочитано» через секунду від початку, поки відгуки ще вантажаться.
  await page.sleep(200)
  const box = await page.evaluate(`(() => { const r = document.querySelector('button')?.getBoundingClientRect(); return r ? [r.x + 5, r.y + 5] : null })()`)
  if (box) for (const type of ['mousePressed', 'mouseReleased']) await page.send('Input.dispatchMouseEvent', { type, x: box[0], y: box[1], button: 'left', clickCount: 1 })
  const clickAt = await page.evaluate(`Math.round(performance.now())`)
  await page.sleep(100)
  const afterClick = box ? await page.evaluate(`document.querySelector('button').textContent`) : 'кнопки ще немає на сторінці'
  await page.sleep(3000)
  const r = JSON.parse(await page.evaluate(`JSON.stringify({ fcp: Math.round(performance.getEntriesByName('first-contentful-paint')[0]?.startTime ?? -1),
    seen: window.__seen, hydrated: Math.round(performance.getEntriesByName('hydrated')[0]?.startTime ?? -1) })`))
  const seen = Object.entries(r.seen).map(([k, v]) => `${k} о ${v} мс`).join(', ')
  console.log(`${url.replace('http://127.0.0.1:', ':')}: перший вміст о ${r.fcp} мс; ${seen}; гідратовано о ${r.hydrated} мс`)
  console.log(`  клацання о ${clickAt} мс → «${afterClick}»`)
  for (const l of logs) console.log('  ' + l)
}
await page.close()
process.exit(0)
```

```text
$ node src/lab/f4-d02/chrome-stream.mjs http://127.0.0.1:5182/ "http://127.0.0.1:5182/?boot=react" "http://127.0.0.1:5182/?layout=whole&boot=react" "http://127.0.0.1:5182/?fail&boot=react" "http://127.0.0.1:5183/?boot=react"
:5182/: перший вміст о 28 мс; заглушка о 17 мс, книжки о 17 мс, відгуки о 2006 мс; гідратовано о 2175 мс
  клацання о 1017 мс → «Прочитано: 0»
:5182/?boot=react: перший вміст о 28 мс; заглушка о 19 мс, книжки о 19 мс, відгуки о 2007 мс; гідратовано о 86 мс
  клацання о 1024 мс → «Прочитано: 1»
:5182/?layout=whole&boot=react: перший вміст о 2012 мс; відгуки о 2008 мс, книжки о 2008 мс; гідратовано о 2019 мс
  клацання о 1013 мс → «кнопки ще немає на сторінці»
:5182/?fail&boot=react: перший вміст о 24 мс; заглушка о 15 мс, книжки о 15 мс, відгуки о 2013 мс; гідратовано о 28 мс
  клацання о 1015 мс → «Прочитано: 1»
  console.log: onRecoverableError: Switched to client rendering because the server rendering errored:
:5183/?boot=react: перший вміст о 2024 мс; заглушка о 2016 мс, книжки о 2016 мс, відгуки о 2016 мс; гідратовано о 2211 мс
  клацання о 3021 мс → «Прочитано: 1»
```

Повторний запуск 14.12.2026 дав ті самі висновки з іншими мілісекундами: без `boot=react` кнопку гідратовано о 2113
мс і клацання пропало, з `boot=react` гідратовано о 92 мс.

Перший рядок — наш сервер як є. Перший вміст на екрані через 28 мс, відгуки через 2006 мс, а гідратовано кнопку лише о
2175 мс. Клацання о 1017 мс пропало: кнопка лишилася «Прочитано: 0». Причина в тегу браузерного входу. Він стоїть у
`tail`, а `tail` ми дописуємо, коли React закінчив усе. До того браузер про цей модуль просто не знає.

Але навіть якби тег стояв вище, звичайний `<script type="module">` не допоміг би. Посібник MDN про модулі JavaScript
пише, що модулі, оголошені в документі без `async`, відкладаються автоматично, тобто виконуються після розбору всього
HTML. А документ зі стрімінгом закінчується лише разом з останнім шматком. Атрибут `async`, за тим самим посібником,
змушує модуль виконатися, щойно він завантажився, не чекаючи кінця розбору. Саме такий тег React ставить, коли отримує
`bootstrapModules`. У виводі `curl` вище його немає, бо там тег ставив шаблон. На адресі `?boot=react` оболонка
закінчується так: `<script type="module" src="/src/lab/f4-d02/entry-client.tsx" id="_R_" async="">`.

Другий рядок виводу Chrome — `?boot=react`. Тепер кнопку гідратовано о 86 мс, коли відгуків ще немає, і клацання о
1024 мс дало «Прочитано: 1». React оживив оболонку, не чекаючи, поки межа з відгуками отримає свій вміст. Коли через
дві секунди прийшли відгуки, React гідратував і їх. Довідник наголошує саме на цьому: стрімінгу не треба чекати, поки
React завантажиться в браузері, а HTML розкривається частинами ще до того, як завантажився хоч один тег `<script>`.

## Одна межа над усією сторінкою

Пастка дня в плані — одна межа `<Suspense>` над усією сторінкою. Довідник попереджає, що тоді оболонка міститиме лише
спінер, а великий спінер на весь екран здається повільнішим, ніж трохи довше чекання справжньої розмітки. Тому межі
радять ставити так, щоб оболонка була «minimal but complete», мінімальною, але повною, як скелет сторінки.

Наш запуск показав навіть гірше. Подивіться на третій запит `chunks.ts`, `?layout=whole`: перший шматок через 68 мс
має лише 239 байтів, і видимого тексту в ньому немає, крім назви вкладки. Це наш `head` із шаблону. Від React у
першому шматку не прийшло нічого, навіть заглушки «Завантажую сторінку…». Усе, книжки разом з відгуками, прийшло
другим шматком через 2061 мс. Chrome показав те саме в третьому рядку: перший вміст на екрані лише о 2012 мс, і через
секунду після відкриття кнопки на сторінці ще не було.

Чому React не відіслав навіть заглушку? У документації ми пояснення не знайшли, тож подивилися в код
`react-dom-server` 19.3.1. Перш ніж відіслати оболонку, React перевіряє **преамбулу**, тобто теги документа `<html>`,
`<head>` і `<body>`. React 19 дозволяє рендерити весь документ, і межа `<Suspense>`, що не стоїть усередині жодного
HTML-елемента, з його погляду ще може містити ці теги. Поки така межа не завершилася, React не відсилає оболонку
зовсім. Межа всередині `<main>`, як у `layout="parts"`, такої перевірки не потребує. Теорія дня розбирає це на
окремому досліді. Для вас висновок простий: межа над усією сторінкою не дає ні скелета, ні навіть спінера, і стрімінг
втрачає сенс.

## Помилка всередині межі

Що буде, якщо база відгуків упаде? Параметр `?fail` змушує проміс відхилитися через дві секунди. Ось що надрукував
сервер для `?bot` і для `?fail&boot=react`. Якщо в теці `spa` лежать досліди інших днів, Vite на старті може ще
надрукувати попередження про сканування залежностей; на роботу сервера дня воно не впливає.


```text
$ node src/lab/f4-d02/server.ts
сервер слухає http://127.0.0.1:5182/
/?bot: оболонка готова через 2 мс
/?bot: усе готово через 2004 мс
/?fail&boot=react: оболонка готова через 2 мс
/?fail&boot=react: помилка рендеру через 2002 мс: база відгуків не відповіла
/?fail&boot=react: усе готово через 2002 мс
```

Для `?fail` оболонка, як і раніше, готова через 2 мс. Через 2002 мс `onError` отримав помилку «база відгуків не
відповіла», а `onAllReady` однаково викликався. Сторінка не впала. Четвертий рядок виводу Chrome показує, що сталося в
браузері: відгуки з'явилися о 2013 мс, а консоль отримала `onRecoverableError` з повідомленням «Switched to client
rendering because the server rendering errored», тобто рендер переведено на клієнт, бо на сервері сталася помилка.

Довідник у розділі `Recovering from errors outside the shell` описує ці три кроки. React кладе в HTML запасний вміст
найближчої межі, перестає рендерити її вміст на сервері, а коли в браузері завантажиться код, пробує відрендерити його
там. У нас браузер отримав відгуки без затримки, тож спроба вдалася, і людина не дізналася про помилку. Сервер і
браузер при цьому повідомили про неї через `onError` і `onRecoverableError`. Якби спроба в браузері теж не вдалася,
помилку показала б найближча межа помилок, яку ви писали в день «`<Suspense>` і межі помилок». Помилка в самій
оболонці — інша справа: тоді React не має чого відсилати, і викликається `onShellError`.

## Для пошукового робота: `onAllReady` і `prerender`

Пошуковому роботу поступове розкриття не потрібне: він хоче готову сторінку. Довідник радить для нього викликати
`pipe` не в `onShellReady`, а в `onAllReady`. Наш сервер робить так для `?bot`. Другий запит `chunks.ts` показує
результат: перший шматок лише через 2075 мс, зате з книжками й відгуками разом, а другий — кінець шаблону. Як
відрізнити робота від людини, довідник лишає вам: «depends on your bot detection strategy».

Те саме для сторінок, які генерують заздалегідь, під час збірки, роблять функції `prerender` і
`prerenderToNodeStream`. Дослід на початку лекції показав, що вони чекають усіх даних. Розбір читання запускає приклад
зі сторінки `prerender` дослівно і показує, що саме вони повертають.

## Проміжна ланка, що збирає відповідь

Між сервером і браузером часто стоять інші програми: зворотний проксі на кшталт nginx, балансувальник навантаження,
сервіс стиснення. **Проксі** — сервер, що приймає запит замість вашого, пересилає його вашому серверу і віддає
відповідь браузеру. Деякі такі ланки за замовчуванням **буферизують** відповідь, тобто збирають її цілком і лише потім
передають далі. План попереджає: стрімінг ламає будь-яка проміжна ланка, яка так робить.

Проксі дослідів робить це навмисно: `upstream.text()` чекає, поки прийде вся відповідь нашого сервера.

Файл `spa/src/lab/f4-d02/proxy.ts`, запуск з теки `spa`: `node src/lab/f4-d02/proxy.ts`:

```ts
/// <reference types="node" />
// Проміжний сервер з буферизацією: збирає відповідь цілком і лише тоді віддає її браузеру.
// Запуск з теки spa: node src/lab/f4-d02/proxy.ts  (слухає 5183, ходить на 5182)
import { createServer } from "node:http";

createServer(async (req, res) => {
  const upstream = await fetch(`http://127.0.0.1:5182${req.url}`);
  const body = await upstream.text();
  res.writeHead(upstream.status, { "Content-Type": upstream.headers.get("content-type") ?? "text/html" }).end(body);
}).listen(5183, "127.0.0.1", () => console.log("проксі слухає http://127.0.0.1:5183/"));
```

Команди для термінала, з теки `spa`:

```bash
node src/lab/f4-d02/proxy.ts
node src/lab/f4-d02/chunks.ts http://127.0.0.1:5183/
```

```text
$ node src/lab/f4-d02/chunks.ts http://127.0.0.1:5183/
шматок 1: через 2074 мс, 1866 байтів; текст: Домашня бібліотека, стрімінг Домашня бібліотека Кобзар Тіні забутих предків Лісова пісня П
кінець відповіді через 2085 мс
```

Через проксі відповідь прийшла одним шматком через 2074 мс. Останній рядок виводу Chrome показує те саме в браузері:
перший вміст о 2024 мс замість 28 мс, заглушка, книжки й відгуки з'явилися разом. Сервер стрімив як і раніше, але
браузер цього не побачив. Скрипт Chrome цього разу клацнув кнопку лише о 3021 мс: до приходу сторінки клацати не було
що. У консолі Chrome через проксі з'являлася ще помилка Vite про невдале надсилання: наш проксі не пересилає з'єднання
WebSocket, і Vite не може зв'язатися зі своїм сервером. Зі стрімінгом вона не пов'язана, тож скрипт її не друкує.

Тому, коли стрімінг «не працює» на сервері, але працює локально, спершу перевіряють проміжні ланки. У фазі «Продакшн»
застосунок стоятиме за nginx у кластері, і там це знадобиться.

## Файли дослідів

Усі файли лекції лежать у теці `spa/src/lab/f4-d02/`, тобто в теці дослідів сьогоднішнього дня у вашому проєкті `spa`.
Команди запускайте з теки `spa`. Нових пакетів досліди не потребують: `react-dom/server` і `react-dom/static` входять
у пакет `react-dom`.

## Як перевірити самому

Команди для термінала, з теки `spa`:

```bash
npx vitest run src/lab/f4-d02 --reporter=verbose --disable-console-intercept
npx tsc --noEmit -p tsconfig.app.json
npx eslint src/lab/f4-d02
node src/lab/f4-d02/server.ts
```

Перша команда запускає досліди лекції разом із прикладом зі сторінки `prerender`, який розбирає розбір читання. Друга
перевіряє типи всього `spa/src`: `--noEmit` просить лише перевірити, нічого не записуючи на диск, а `-p
tsconfig.app.json` каже, яким файлом налаштувань користуватися. Третя запускає ESLint, тобто лінтер: програму, що
шукає в коді типові помилки й порушення правил. Четверта запускає сервер. У другому терміналі виконайте `curl -N
http://127.0.0.1:5182/` і подивіться, як відповідь приходить двома частинами, а потім `node src/lab/f4-d02/chunks.ts`
з адресами `/`, `/?bot`, `/?layout=whole` і `/?boot=react`. Відкрийте в Chrome `http://127.0.0.1:5182/?boot=react` і
клацніть «Прочитано», поки відгуки ще вантажаться, а потім те саме на `http://127.0.0.1:5182/`. Для досліду з проксі
запустіть у третьому терміналі `node src/lab/f4-d02/proxy.ts`. Коли працюють сервер, проксі й Chrome з відкритим
протоколом, команда з розділу «Коли браузер оживляє сторінку» повторює вимір `chrome-stream.mjs`.

## Типові хибні уявлення

**«`renderToString` дочекається даних, просто довше».** Він не чекає: на місці компонента, що зупинив рендер, у HTML
стоїть запасний вміст межі.

**«Стрімінг — це про швидкість сервера».** Сервер працює стільки ж. Змінюється порядок: людина бачить оболонку одразу,
а повільну частину пізніше.

**«Межа `<Suspense>` над усією сторінкою — найпростіший спосіб увімкнути стрімінг».** Тоді оболонка порожня. У нашому
запуску React 19.3 не відіслав навіть заглушки, і все чекало найповільнішого.

**«Сторінка зі стрімінгом оживає, щойно прийшла оболонка».** Лише якщо тег браузерного входу стоїть в оболонці з
атрибутом `async`. Звичайний модуль чекає кінця документа: у нас кнопку гідратовано о 2175 мс замість 86 мс.

**«Помилка в одному компоненті валить усю сторінку на сервері».** Помилка всередині межі дає запасний вміст, а браузер
пробує відрендерити цю частину сам. Валить лише помилка в оболонці.

**«Якщо локально стрімінг працює, то й на сервері працюватиме».** Проміжна ланка з буферизацією збирає відповідь
цілком, і браузер отримує все одним шматком.

## Як це проявиться далі

Завтрашній день «Серверні компоненти, межа клієнта, Server Functions» покаже компоненти, які виконуються лише на
сервері й можуть бути `async`. Їхній результат теж приходить у браузер потоком, і межі `<Suspense>` вирішують, що
з'явиться першим. План Next.js покаже, як фреймворк вмикає стрімінг і розставляє межі сам, а фаза «Продакшн» поставить
застосунок за nginx, тобто за тією самою проміжною ланкою, про яку говорив останній розділ.

## Перевірте себе

**1. Сторінка має повільний компонент під межею `<Suspense>`. Що буде в HTML від `renderToString`?**

<details><summary>Відповідь</summary>

Запасний вміст межі. `renderToString` не чекає даних: у нашому досліді рядок повернувся через 13 мс без відгуків, з
«Завантажую відгуки…».

</details>

**2. Що таке оболонка сторінки і коли React її відсилає?**

<details><summary>Відповідь</summary>

Усе, що стоїть поза межами `<Suspense>`, разом із запасним вмістом меж. React відсилає її, щойно вона готова: тоді
викликається `onShellReady`, і в ньому викликають `pipe`.

</details>

**3. Що за `<div hidden id="S:0">` і скрипт `$RC` приходять у другому шматку?**

<details><summary>Відповідь</summary>

Прихований `<div>` несе готовий вміст межі, а скрипт знаходить межу за міткою `B:0`, прибирає заглушку і переносить
туди вміст. Це працює ще до того, як у браузері завантажився React.

</details>

**4. Чому з тегом браузерного входу в кінці шаблону кнопка ожила лише через дві секунди?**

<details><summary>Відповідь</summary>

Кінець шаблону дописується, коли React закінчив усе, тож тег приходить разом з останнім шматком. Звичайний модуль ще й
чекає кінця розбору документа. `bootstrapModules` ставить тег в оболонку з `async`, і кнопку гідратовано о 86 мс.

</details>

**5. Чому одна межа над усією сторінкою — пастка?**

<details><summary>Відповідь</summary>

Оболонка лишається порожньою, і все чекає найповільнішого. У нашому запуску React 19.3 не відіслав навіть заглушки:
перший вміст з'явився о 2012 мс.

</details>

**6. Компонент у межі кинув помилку на сервері. Що побачить людина?**

<details><summary>Відповідь</summary>

Спершу запасний вміст межі. Потім браузер спробує відрендерити цей компонент сам; якщо вийде, людина побачить вміст і
не дізнається про помилку, а `onError` і `onRecoverableError` про неї повідомлять.

</details>

**7. Локально стрімінг працює, а на сервері сторінка приходить цілком через дві секунди. Що перевірити першим?**

<details><summary>Відповідь</summary>

Проміжні ланки між сервером і браузером: проксі, балансувальник, стиснення. Якщо якась із них буферизує відповідь,
браузер отримує все одним шматком, як через проксі наших дослідів.

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| стрімінг | відсилання HTML частинами в одній відповіді, у міру готовності |
| `renderToPipeableStream` | функція `react-dom/server`, що рендерить дерево в потік Node частинами |
| оболонка, shell | частина сторінки поза межами `<Suspense>` разом із запасним вмістом меж; приходить першою |
| `onShellReady` | параметр, що викликається, коли оболонка готова; тут починають стрімінг |
| `onAllReady` | параметр, що викликається, коли готово все; для роботів і статичних сторінок |
| `bootstrapModules` | адреси модулів, які React сам вставляє в оболонку тегом з `async` |
| `prerender` | функції `react-dom/static`, що чекають усіх даних; для генерації сторінок заздалегідь |
| SSG | генерація статичних сторінок заздалегідь, під час збірки |
| преамбула | теги документа `<html>`, `<head>` і `<body>`, які React має знати до відсилання оболонки |
| проксі | сервер, що приймає запит замість вашого і пересилає відповідь далі |
| буферизація | збирання відповіді цілком перед передаванням далі |

## Що читати далі

- [Розбір читання до цього дня](../reading/f4-d02-reading.md): що саме написано на сторінках `renderToPipeableStream`,
  `<Suspense>` і `prerender` довідника React, з дослівним запуском прикладу `Rendering a React tree to a string of
  static HTML` зі сторінки `prerender`.

---

Лекцію написано для цього плану. Вона спирається на документацію React 19, Vite 8 і MDN, на код `react-dom-server`
19.3.1 і на власні запуски, описані поруч із кожним результатом. Тексти переказано своїми словами, а права на них
належать їхнім авторам.
