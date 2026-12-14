# Лекція. Фаза 4, день 3. Серверні компоненти, межа клієнта, Server Functions

Два попередні дні сервер малював HTML з тих самих компонентів, що й браузер, а потім браузер завантажував код усіх цих
компонентів і гідратував сторінку. Сьогодні з'являється компонент іншого роду: **серверний компонент**. Він
виконується лише на сервері, може бути `async` і читати базу чи файли, а його код у браузер не їде зовсім. Разом з ним
з'являються дві директиви: `'use client'`, що позначає, звідки починається код для браузера, і `'use server'`, що
позначає функції на сервері, які браузер може викликати мережею. План дня каже, що питання «чим серверний компонент
відрізняється від SSR» ставлять постійно і плутають усі. Після лекції ви відповісте на нього прикладом, який запускали
самі. Скільки займає кожна частина, сказано в розділі «Як читати цю лекцію».

Серверні компоненти не працюють самі по собі: їм потрібен збирач або фреймворк, що розділяє код на серверний і
клієнтський. Найпоширеніший такий фреймворк — Next.js, і його вчить окремий план. Тут ми беремо найменший інструмент,
який дає серверні компоненти без фреймворку: плагін Vite `@vitejs/plugin-rsc`. Його документація є в примірнику
`vite`. Поставте його з теки `spa`:

Команди для термінала, з теки `spa`:

```bash
npm install --save-dev @vitejs/plugin-rsc
```

У нашому запуску став `@vitejs/plugin-rsc` 0.5.41. Усередині він має власну копію `react-server-dom-webpack` 19.3.1,
тобто тієї частини React, що серіалізує серверні компоненти. Числа й вивід у лекції отримано на React 19.3.1, Vite
8.3.6 і Node 24.22.0, а сторінки ми відкривали ще й у Chrome 158 без вікна.

Практика дня — сторінка монет на серверних компонентах: ви розставите `'use client'` там, де він потрібен, перевірите
вісім значень плану на межі клієнта і напишете Server Function, яка не довіряє своїм аргументам. Щоб не показувати
розв'язку, лекція бере домашню бібліотеку: полицю книжок з кнопкою «♥».

**Після лекції ви зможете пояснити:**

- що таке серверний компонент і де він виконується;
- чим серверний компонент відрізняється від SSR, на одному прикладі;
- що означає `'use client'` і чому межа проходить по імпортах, а не по дереву рендеру;
- які значення можна передати пропсом через межу клієнта, а які ні;
- що таке Server Function і чому її аргументи — недовірені дані;
- що з вашого коду потрапляє в бандл браузера, а що лишається на сервері;
- кого стосуються вразливості React, оголошені в грудні 2025 року.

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
| 1 | Серверні компоненти й три середовища | що таке серверний компонент; середовища `rsc`, `ssr` і `client`; полиця книжок; потік RSC; скільки разів виконується компонент; що поїхало в браузер | 35 хвилин | запустити серверні компоненти без фреймворку і показати, чий код потрапив у браузер |
| 2 | Межа клієнта і Server Functions | межа по імпортах; які значення проходять межу; Server Functions і недовірені аргументи; вразливості грудня 2025 року; що виконалося де; запитання за всю лекцію | 20 хвилин | розставити `'use client'`, передати через межу лише серіалізовні значення і написати Server Function, що не довіряє аргументам |

**Разом на всю лекцію:** 55 хвилин.

## Частина 1 з 2. Серверні компоненти й три середовища

Ця частина пояснює, що таке серверний компонент і чим він відрізняється від SSR, запускає полицю книжок на плагіні
`@vitejs/plugin-rsc` і перевіряє, чий код поїхав у браузер. З двох попередніх днів знадобляться `renderToString`,
стрімінг, `hydrateRoot` і `bootstrapModules`.

## Що таке серверний компонент

Довідник починає сторінку `Server Components` так: «Server Components are a new type of Component that renders ahead
of time, before bundling, in an environment separate from your client app or SSR server». Серверні компоненти — новий
тип компонентів, що рендеряться заздалегідь, до збирання бандла, в окремому середовищі, відмінному і від клієнтського
застосунку, і від SSR-сервера. Далі: це окреме середовище і є «сервер» у назві. Серверні компоненти можуть виконатися
один раз під час збірки на CI-сервері або на кожен запит на вебсервері.

Звідси головна відмінність від двох попередніх днів. SSR — це спосіб показу: сервер рендерить у HTML **будь-які**
компоненти, а потім їхній код однаково їде в браузер, щоб гідратувати сторінку. Серверний компонент — це тип
компонента: він рендериться лише в окремому середовищі, а в браузер приходить не його код, а результат, уже готове
дерево елементів. Обидва підходи можна поєднати, і плагін, який ми беремо, саме так і робить.

Довідник наголошує ще на одному: директиви для серверних компонентів немає. Компонент без жодної директиви, якого не
імпортує клієнтський модуль, — серверний. `'use server'` позначає не компоненти, а Server Functions.

## Три середовища

`@vitejs/plugin-rsc` ділить застосунок на три середовища. README плагіна описує їх так. Середовище `rsc` завантажує
модулі з умовою `react-server`, тобто з серверною збіркою React, рендерить серверні компоненти в **потік RSC** і
виконує Server Functions. Потік RSC — текстовий формат, у якому React передає дерево елементів з сервера: не HTML, а
опис компонентів і їхніх пропсів. Середовище `ssr` розбирає потік RSC назад у дерево React і робить з нього HTML, як
учора. Середовище `client` — це браузер: він теж розбирає потік RSC і гідратує сторінку.

Файл `spa/src/lab/f4-d03/vite.config.ts`:

```ts
// Окремий застосунок дня: серверні компоненти через @vitejs/plugin-rsc. Запуск з теки spa:
//   npx vite --config src/lab/f4-d03/vite.config.ts
import rsc from "@vitejs/plugin-rsc";
import { defineConfig } from "vite";

export default defineConfig({
  root: import.meta.dirname,
  plugins: [rsc()],
  server: { port: 5184, strictPort: true, host: "127.0.0.1" },
  // Три середовища: rsc рендерить серверні компоненти, ssr робить з них HTML, client гідратує в браузері.
  environments: {
    rsc: { build: { rollupOptions: { input: { index: "./entry.rsc.tsx" } } } },
    ssr: { build: { rollupOptions: { input: { index: "./entry.ssr.tsx" } } } },
    client: { build: { rollupOptions: { input: { index: "./entry.browser.tsx" } } } },
  },
});
```

## Полиця книжок

«База» читає файл `books.json` з диска через `node:fs`, тобто так, як у браузері неможливо. Рядок-позначка `DB_MARKER`
допоможе знайти, куди потрапив код цього модуля. Лічильник `reads` рахує читання, щоб побачити, скільки разів
серверний компонент виконується.

Файл `spa/src/lab/f4-d03/books.json`:

```json
[
  { "id": 1, "title": "Кобзар", "author": "Тарас Шевченко" },
  { "id": 2, "title": "Тіні забутих предків", "author": "Михайло Коцюбинський" },
  { "id": 3, "title": "Лісова пісня", "author": "Леся Українка" }
]
```

Файл `spa/src/lab/f4-d03/db.ts`:

```ts
// «База» бібліотеки: читає файл з диска через node:fs. Цей модуль імпортують лише серверні компоненти.
import { readFile } from "node:fs/promises";

// Рядок-позначка: якщо він опиниться в бандлі браузера, значить код бази поїхав у браузер.
export const DB_MARKER = "db-marker-7f3a";

export type Book = { id: number; title: string; author: string };

let reads = 0;

export async function readBooks(): Promise<Book[]> {
  reads += 1;
  console.log(`[${DB_MARKER}] readBooks: читання ${reads}, процес ${process.pid}`);
  return JSON.parse(await readFile(new URL("./books.json", import.meta.url), "utf-8"));
}
```

`Shelf` — серверний компонент. Він `async` і чекає `readBooks()` прямо в тілі, без ефектів і без стану. Для кожної
книжки він ставить клієнтський компонент `LikeButton`.

Файл `spa/src/lab/f4-d03/Shelf.tsx`:

```tsx
// Серверний компонент: async, читає «базу» з диска, стану й обробників не має.
import { type Book, readBooks } from "./db";
import { LikeButton } from "./LikeButton";

export async function Shelf() {
  const books: Book[] = await readBooks();
  return (
    <ul>
      {books.map((book) => (
        <li key={book.id}>
          {book.title} — {book.author} <LikeButton bookId={book.id} title={book.title} />
        </li>
      ))}
    </ul>
  );
}
```

`LikeButton` починається з `'use client'`: це клієнтський компонент зі станом і обробником. Він викликає `addLike` —
Server Function з модуля, що починається з `'use server'`.

Файл `spa/src/lab/f4-d03/LikeButton.tsx`:

```tsx
"use client";
// Клієнтський компонент: стан і обробник. З цього модуля починається клієнтська частина дерева.
import { useState, useTransition } from "react";
import { addLike } from "./actions";

export function LikeButton({ bookId, title }: { bookId: number; title: string }) {
  const [likes, setLikes] = useState<number | null>(null);
  const [pending, startTransition] = useTransition();
  return (
    <button
      disabled={pending}
      aria-label={`Подобається: ${title}`}
      onClick={() => startTransition(async () => setLikes(await addLike(bookId)))}
    >
      ♥ {likes ?? "—"}
    </button>
  );
}
```

Файл `spa/src/lab/f4-d03/actions.ts`:

```ts
"use server";
// Server Function: виконується на сервері, а браузер кличе її мережею. Аргументи приходять від будь-кого.
const likes = new Map<number, number>();

export async function addLike(bookId: number): Promise<number> {
  console.log(`addLike отримала аргумент ${JSON.stringify(bookId)} типу ${typeof bookId}`);
  const next = (likes.get(bookId) ?? 0) + 1;
  likes.set(bookId, next);
  return next;
}
```

`Page` — корінь, теж серверний компонент. Він рендерить увесь документ, бо цей застосунок, на відміну від двох
попередніх днів, не має шаблону `index.html`.

Файл `spa/src/lab/f4-d03/Page.tsx`:

```tsx
// Корінь серверного дерева: весь документ. Сам Page — серверний компонент.
import { Shelf } from "./Shelf";

export function Page() {
  return (
    <html lang="uk">
      <head>
        <meta charSet="utf-8" />
        <title>Домашня бібліотека, серверні компоненти</title>
      </head>
      <body>
        <main>
          <h1>Домашня бібліотека</h1>
          <Shelf />
        </main>
      </body>
    </html>
  );
}
```

## Обробники трьох середовищ

Плагін вимагає від кожного середовища свого входу. Їх написано за прикладом з розділу `Basic Concepts` README плагіна;
приклад не обробляє Server Functions, тож цю частину ми дописали самі. Як саме браузер кличе Server Function, вирішує
не React, а збирач чи фреймворк: README каже, що `setServerCallback` налаштовує, як викликаються Server Functions. У
нас це запит `POST` з ідентифікатором функції в заголовку `x-rsc-action` і аргументами в тілі.

Файл `spa/src/lab/f4-d03/entry.rsc.tsx`:

```tsx
/// <reference types="@vitejs/plugin-rsc/types" />
// Середовище rsc: рендерить серверні компоненти в потік RSC і виконує Server Functions.
import {
  createTemporaryReferenceSet,
  decodeReply,
  loadServerAction,
  renderToReadableStream,
} from "@vitejs/plugin-rsc/rsc/server";
// @ts-expect-error -- приклад документації написано на JavaScript, файла з типами для нього немає
import { Page as NotePage } from "./docs/async-page/Page.jsx";
import { Page } from "./Page";
import { probe } from "./probe";

export default async function handler(request: Request): Promise<Response> {
  const url = new URL(request.url);
  if (url.pathname === "/values") return new Response(await probe(), { headers: { "Content-Type": "text/plain; charset=utf-8" } });

  // Виклик Server Function: браузер шле POST з ідентифікатором функції в заголовку й аргументами в тілі.
  const actionId = request.headers.get("x-rsc-action");
  if (request.method === "POST" && actionId) {
    const temporaryReferences = createTemporaryReferenceSet();
    const args = await decodeReply(await request.text(), { temporaryReferences });
    const action = await loadServerAction(actionId);
    const returnValue = await action(...args);
    return new Response(renderToReadableStream({ returnValue }, { temporaryReferences }), {
      headers: { "Content-Type": "text/x-component;charset=utf-8" },
    });
  }

  // /note — приклад зі сторінки Server Components, обгорнутий у документ.
  const root =
    url.pathname === "/note" || url.pathname === "/note.rsc" ? (
      <html lang="en">
        <body>
          <NotePage id={1} />
        </body>
      </html>
    ) : (
      <Page />
    );
  const rscStream = renderToReadableStream(root);
  // Адреса з .rsc: віддати сам потік RSC, як він є.
  if (url.pathname.endsWith(".rsc")) {
    return new Response(rscStream, { headers: { "Content-Type": "text/x-component;charset=utf-8" } });
  }
  // Інакше передати потік у середовище ssr, яке зробить з нього HTML.
  const ssr = await import.meta.viteRsc.loadModule<typeof import("./entry.ssr")>("ssr", "index");
  return new Response(await ssr.handleSsr(rscStream), { headers: { "Content-Type": "text/html; charset=utf-8" } });
}

if (import.meta.hot) import.meta.hot.accept();
```

Файл `spa/src/lab/f4-d03/entry.ssr.tsx`:

```tsx
// Середовище ssr: розбирає потік RSC назад у дерево React і рендерить з нього HTML, як учора.
import { createFromReadableStream, getClientEntryUrl } from "@vitejs/plugin-rsc/ssr";
import type { ReactNode } from "react";
import { renderToReadableStream } from "react-dom/server.edge";

export async function handleSsr(rscStream: ReadableStream<Uint8Array>) {
  const root = await createFromReadableStream<ReactNode>(rscStream);
  return renderToReadableStream(root, { bootstrapModules: [getClientEntryUrl()] });
}

// Для досліду з серіалізацією: розбирає потік RSC і повертає HTML рядком, дочекавшись усіх даних.
export async function htmlOf(rscStream: ReadableStream<Uint8Array>): Promise<string> {
  const root = await createFromReadableStream<ReactNode>(rscStream);
  const stream = await renderToReadableStream(root);
  await stream.allReady;
  return await new Response(stream).text();
}
```

Файл `spa/src/lab/f4-d03/entry.browser.tsx`:

```tsx
// Браузер: просить потік RSC тієї самої сторінки, розбирає його й гідратує документ.
import {
  createFromFetch,
  createFromReadableStream,
  createTemporaryReferenceSet,
  encodeReply,
  setServerCallback,
} from "@vitejs/plugin-rsc/browser";
import type { ReactNode } from "react";
import { hydrateRoot } from "react-dom/client";

// Як браузер кличе Server Function: POST з ідентифікатором у заголовку x-rsc-action і аргументами в тілі.
setServerCallback(async (id, args) => {
  const temporaryReferences = createTemporaryReferenceSet();
  const response = fetch("/", {
    method: "POST",
    headers: { "x-rsc-action": id },
    body: await encodeReply(args, { temporaryReferences }),
  });
  const { returnValue } = await createFromFetch<{ returnValue: unknown }>(response, { temporaryReferences });
  return returnValue;
});

const response = await fetch(location.pathname.replace(/\/$/, "/index") + ".rsc");
const root = await createFromReadableStream<ReactNode>(response.body!);
hydrateRoot(document, root);
```

Кілька незвичних записів у цих файлах. `/// <reference types="@vitejs/plugin-rsc/types" />` каже TypeScript брати типи
плагіна, зокрема для `import.meta.viteRsc`. Рядок `// @ts-expect-error` просить TypeScript не скаржитися на наступний
рядок: приклад документації написано на JavaScript без файла з типами. `import.meta.dirname` у `vite.config.ts` — тека
самого файла налаштувань, тож коренем застосунку стає `src/lab/f4-d03`. Останній рядок `entry.rsc.tsx` з
`import.meta.hot.accept()` дозволяє серверу розробки підміняти цей модуль після правки без перезапуску.
`createTemporaryReferenceSet`, `decodeReply` і `encodeReply` перетворюють аргументи Server Function на текст для
мережі й назад.

Пройдемо запит сторінки. `entry.rsc.tsx` рендерить `<Page />` функцією `renderToReadableStream` з плагіна і отримує
потік RSC. Якщо адреса закінчується на `.rsc`, обробник віддає цей потік як є. Інакше він передає потік у середовище
`ssr` через `import.meta.viteRsc.loadModule`, і `handleSsr` робить з нього HTML. Браузер отримує HTML, а потім
`entry.browser.tsx` окремо просить `/index.rsc`, розбирає потік і гідратує документ. Маршрути `/values` і `/note`
знадобляться в розділах нижче.

Запустіть застосунок з теки `spa`:

Команди для термінала, з теки `spa`:

```bash
npx vite --config src/lab/f4-d03/vite.config.ts
```

## Що надіслав сервер

Спершу HTML сторінки:

```text
$ curl -s http://127.0.0.1:5184/
<!DOCTYPE html><html lang="uk"><head><meta charSet="utf-8"/><link rel="modulepreload" fetchPriority="low" href="/@id/__x00__virtual:vite-rsc/entry-browser"/><title>Домашня бібліотека, серверні компоненти</title></head><body><main><h1>Домашня бібліотека</h1><ul><li>Кобзар<!-- --> — <!-- -->Тарас Шевченко<!-- --> <button aria-label="Подобається: Кобзар">♥ <!-- -->—</button></li><li>Тіні забутих предків<!-- --> — <!-- -->Михайло Коцюбинський<!-- --> <button aria-label="Подобається: Тіні забутих предків">♥ <!-- -->—</button></li><li>Лісова пісня<!-- --> — <!-- -->Леся Українка<!-- --> <button aria-label="Подобається: Лісова пісня">♥ <!-- -->—</button></li></ul></main><script type="module" src="/@id/__x00__virtual:vite-rsc/entry-browser" id="_R_" async=""></script></body></html>
```

Це звичайний HTML, як у дні SSR: заголовок, три книжки й три кнопки «♥ —». Скрипт браузерного входу React поставив з
атрибутом `async`, як учора.

Тепер потік RSC тієї самої сторінки. Під час розробки React додає в нього багато налагоджувальних рядків з шляхами до
файлів і часом; ми їх прибрали і скоротили шляхи, щоб лишилося головне.

```text
$ curl -s http://127.0.0.1:5184/index.rsc
:W["log","$b","$a","Server","[db-marker-7f3a] readBooks: читання 2, процес 882930"]
0:["$","html",null,{"lang":"uk","children":[["$","head",null,{"children":[["$","meta",null,{"charSet":"utf-8"},"$1","$4",1],["$","title",null,{"children":"Домашня бібліотека, серверні компоненти"},"$1","$5",1]]},"$1","$3",1],["$","body",null,{"children":["$","main",null,{"children":[["$","h1",null,{"children":"Домашня бібліотека"},"$1","$8",1],"$L9"]},"$1","$7",1]},"$1","$6",1]]},"$1","$2",1]
f:"/LikeButton.tsx$$cache=t1emthp0y4j"
10:I["$f",[],"LikeButton",1]
9:["$","ul",null,{"children":[["$","li","1",{"children":["Кобзар"," — ","Тарас Шевченко"," ",["$","$L10",null,{"bookId":1,"title":"Кобзар"},"$a","$e",1]]},"$a","$d",0],["$","li","2",{"children":["Тіні забутих предків"," — ","Михайло Коцюбинський"," ",["$","$L10",null,{"bookId":2,"title":"Тіні забутих предків"},"$a","$12",1]]},"$a","$11",0],["$","li","3",{"children":["Лісова пісня"," — ","Леся Українка"," ",["$","$L10",null,{"bookId":3,"title":"Лісова пісня"},"$a","$14",1]]},"$a","$13",0]]},"$a","$c",1]
```

Рядок `0:` — дерево документа: `["$","html",null,{...}]` означає елемент `html` з пропсами. Серверних компонентів
`Page` і `Shelf` у ньому немає за назвою: на їхньому місці вже стоїть те, що вони повернули. Місце, де мала бути
полиця, позначено `"$L9"`, тобто посиланням на рядок `9`, бо `Shelf` асинхронний і прийшов окремим рядком. Рядок
`10:I[...]` описує клієнтський компонент `LikeButton`: де лежить його модуль і як він називається. У рядку `9:` кожна
кнопка стоїть як `["$","$L10",null,{"bookId":1,"title":"Кобзар"}]`: «тут клієнтський компонент з рядка 10 з такими
пропсами». Отже, серверні компоненти приходять результатом, а клієнтські — посиланням на код і пропсами.

Перший рядок, `:W["log",...]`, — це `console.log` з `readBooks`. Під час розробки React пересилає в браузер те, що
серверні компоненти друкують у консоль, і браузер показує ці рядки у своїй консолі. Так само в браузер приходить усе,
що ви друкуєте на сервері, тож пароль, виведений «для налагодження», там теж опиниться.

## Скільки разів виконується серверний компонент

Термінал з `npx vite` після одного відкриття сторінки в Chrome:

```text
[db-marker-7f3a] readBooks: читання 3, процес 882930
[db-marker-7f3a] readBooks: читання 4, процес 882930
```

Одне відкриття сторінки — два читання бази. Перше для HTML, друге для потоку RSC, який `entry.browser.tsx` просить
окремим запитом. Це ціна найменшого прикладу з README: фреймворки вкладають потік RSC прямо в HTML, щоб серверні
компоненти виконувалися один раз. Головне тут інше: серверний компонент у цьому застосунку виконується на кожен запит,
а не під час збірки.

## Що поїхало в браузер

Скрипт для Chrome відкривав сторінку, збирав усі запити й тексти відповідей, шукав у них позначку бази і назви модулів
застосунку, а потім клацав «♥» біля «Кобзар». Скрипт `chrome-rsc.mjs` говорить із Chrome через протокол інструментів
розробника, тобто через набір команд, якими програма керує браузером, і користується маленьким клієнтом `cdp.mjs`, тим
самим, що в лекції «Тести компонентів». Перед запуском мають працювати Chrome з відкритим протоколом, наприклад
`google-chrome --headless=new --remote-debugging-port=9222` (інший порт передайте змінною `CDP_PORT`), і застосунок
дня `npx vite --config src/lab/f4-d03/vite.config.ts`.

Файл `spa/src/lab/f4-d03/cdp.mjs`:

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

Файл `spa/src/lab/f4-d03/chrome-rsc.mjs`, запуск з теки `spa`: `node src/lab/f4-d03/chrome-rsc.mjs`:

```js
// Застосунок дня в справжньому Chrome: які файли завантажив браузер, чи є в них код бази і як кнопка кличе Server
// Function. Перед запуском мають працювати Chrome з відкритим протоколом інструментів розробника і застосунок дня:
// npx vite --config src/lab/f4-d03/vite.config.ts
import { openPage } from './cdp.mjs'

const page = await openPage()
const requests = []
const logs = []
page.on((m) => {
  if (m.method === 'Network.requestWillBeSent') requests.push({ id: m.params.requestId, url: m.params.request.url, method: m.params.request.method, headers: m.params.request.headers, body: m.params.request.postData })
  if (m.method === 'Runtime.exceptionThrown') logs.push('помилка: ' + (m.params.exceptionDetails.exception?.description ?? '').split('\n')[0])
  if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') logs.push('console.error: ' + m.params.args.map((x) => x.value ?? '').join(' ').split('\n')[0])
})
await page.goto('http://127.0.0.1:5184/')
await page.sleep(3000)
// Тексти всіх відповідей, які браузер отримав: шукаємо в них позначку бази й назви серверних модулів.
let withMarker = 0, js = 0
const shipped = new Set()
for (const r of requests) {
  const res = await page.send('Network.getResponseBody', { requestId: r.id })
  const body = res.result?.body ?? ''
  if (/\.(tsx?|js)(\?|$)|@id\//.test(r.url)) js++
  if (body.includes('db-marker-7f3a')) withMarker++
  for (const name of ['Shelf.tsx', 'db.ts', 'Page.tsx', 'LikeButton.tsx', 'actions.ts']) if (r.url.includes('/' + name)) shipped.add(name)
}
console.log(`запитів: ${requests.length}, з них модулів JavaScript: ${js}`)
console.log(`модулі застосунку, які завантажив браузер: ${[...shipped].join(', ') || 'жодного'}`)
console.log(`відповідей з позначкою бази db-marker-7f3a: ${withMarker}`)
console.log(`запит потоку RSC: ${requests.filter((r) => r.url.endsWith('.rsc')).map((r) => r.url.replace('http://127.0.0.1:5184', '')).join(', ')}`)
// Клацаємо «♥» біля «Кобзар»: це виклик Server Function addLike.
const box = await page.evaluate(`(() => { const r = document.querySelector('button[aria-label="Подобається: Кобзар"]').getBoundingClientRect(); return [r.x + 5, r.y + 5] })()`)
requests.length = 0
for (const type of ['mousePressed', 'mouseReleased']) await page.send('Input.dispatchMouseEvent', { type, x: box[0], y: box[1], button: 'left', clickCount: 1 })
await page.sleep(1500)
const post = requests.find((r) => r.method === 'POST')
console.log(`після клацання кнопка: «${await page.evaluate(`document.querySelector('button[aria-label="Подобається: Кобзар"]').textContent`)}»`)
if (post) console.log(`запит Server Function: POST ${post.url.replace('http://127.0.0.1:5184', '')}, x-rsc-action: ${post.headers['x-rsc-action']}, тіло: ${post.body}`)
for (const l of logs) console.log('  ' + l)
await page.close()
process.exit(0)
```

```text
$ node src/lab/f4-d03/chrome-rsc.mjs
запитів: 30, з них модулів JavaScript: 23
модулі застосунку, які завантажив браузер: LikeButton.tsx, actions.ts
відповідей з позначкою бази db-marker-7f3a: 1
запит потоку RSC: /index.rsc
після клацання кнопка: «♥ 1»
запит Server Function: POST /, x-rsc-action: /actions.ts#addLike, тіло: [1]
```

Повторний запуск 14.12.2026 дав 20 запитів, з них 16 модулів, і ті самі два модулі застосунку: кількість запитів
залежить від того, чи Vite уже зібрав залежності наперед. Перше відкриття після старту Vite може зібрати залежності й
перезавантажити сторінку, і тоді консоль на мить показує «Invalid hook call»; наступне відкриття чисте. Число біля «♥»
після клацання може бути більшим за 1: сервер рахує всі клацання з моменту свого старту.

З модулів застосунку браузер завантажив лише `LikeButton.tsx` і `actions.ts`. Модулів `Shelf.tsx`, `Page.tsx` і
`db.ts` він не просив: їхній код лишився на сервері. Позначка бази знайшлася в одній відповіді, і це потік
`/index.rsc` з пересланим `console.log`, а не код. А `actions.ts` браузер отримав не таким, як ми його написали. Ось
що віддав йому сервер розробки, без карти джерел у кінці:

```text
$ curl -s http://127.0.0.1:5184/actions.ts
import * as $$ReactClient from "/@fs/…/spa/node_modules/@vitejs/plugin-rsc/dist/react/browser.js?v=5f799525";

// Server Function: виконується на сервері, а браузер кличе її мережею. Аргументи приходять від будь-кого.

export const addLike = /* #__PURE__ */ $$ReactClient.createServerReference("/actions.ts#addLike",$$ReactClient.callServer, undefined, $$ReactClient.findSourceMapURL,"addLike");
```

Тіла функції тут немає, ні `Map`, ні `console.log`. Замість неї стоїть **посилання на Server Function**: виклик
`addLike(1)` у браузері перетворюється на запит до сервера з ідентифікатором `/actions.ts#addLike`. Останні рядки
виводу Chrome показують цей запит: `POST /` із заголовком `x-rsc-action: /actions.ts#addLike` і тілом `[1]`, після
чого кнопка стала «♥ 1».

Режим розробки віддає модулі поштучно, тож остаточну відповідь дає продакшн-збірка. Плагін збирає три середовища в
теки `rsc/`, `ssr/` і `client/` усередині `src/lab/f4-d03/dist`. Ми пошукали в кожній позначку бази, назви функцій і
модулів скриптом `count-markers.mjs`. Спершу збірка:

Команди для термінала, з теки `spa`:

```bash
npx vite build --config src/lab/f4-d03/vite.config.ts
```

Файл `spa/src/lab/f4-d03/count-markers.mjs`, запуск з теки `spa`: `node src/lab/f4-d03/count-markers.mjs`:

```js
// Після npx vite build --config src/lab/f4-d03/vite.config.ts: у скількох файлах збірки кожного середовища є рядок.
// Так видно, куди потрапив код бази, серверних компонентів і Server Function. Запуск з теки spa.
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const DIST = "src/lab/f4-d03/dist";
const WORDS = ["db-marker-7f3a", "readBooks", "node:fs", "Shelf", "likes.set", "LikeButton", "addLike"];
const ENVS = ["rsc", "ssr", "client"];

// Усі файли теки разом із вкладеними, як рядки шляхів.
const files = (dir) => readdirSync(dir, { recursive: true, withFileTypes: true }).filter((e) => e.isFile()).map((e) => join(e.parentPath, e.name));

console.log("# у скількох файлах кожного середовища є рядок:");
console.log("рядок".padEnd(16) + ENVS.map((env) => env.padEnd(7)).join(""));
for (const word of WORDS) {
  const counts = ENVS.map((env) => files(join(DIST, env)).filter((f) => readFileSync(f, "utf-8").includes(word)).length);
  console.log(word.padEnd(16) + counts.map((n) => String(n).padEnd(7)).join(""));
}
```

`readdirSync` з параметром `recursive: true` повертає всі файли теки разом із вкладеними, а `padEnd` доповнює рядок
пробілами до потрібної ширини, щоб числа стали стовпчиками.

```text
$ node src/lab/f4-d03/count-markers.mjs
# у скількох файлах кожного середовища є рядок:
рядок           rsc    ssr    client
db-marker-7f3a  1      0      0
readBooks       1      0      0
node:fs         1      0      0
Shelf           1      0      0
likes.set       1      0      0
LikeButton      1      1      1
addLike         2      1      1
```

У бандлі браузера, `client/`, немає ні позначки бази, ні `readBooks`, ні `node:fs`, ні `Shelf`, ні тіла `addLike`, що
пише в `likes`. Є лише `LikeButton` і посилання на `addLike` з ідентифікатором-хешем. Збірка `ssr/` теж має
`LikeButton`, бо цей компонент рендериться в HTML на сервері. А весь серверний код зібрано лише в `rsc/`. Збірка
надрукувала ще попередження `MODULE_LEVEL_DIRECTIVE`: збирач rolldown каже, що директива `'use client'` може не
зберегтися під час збирання. Плагін обробляє директиви раніше за збирач, і результат вище показує, що межу дотримано.

## Що винести з частини 1

- Серверний компонент виконується лише в окремому серверному середовищі, може бути `async` і читати базу, а в браузер
  приходить не його код, а результат.
- SSR — спосіб показу будь-яких компонентів у HTML; серверний компонент — тип компонента. Їх можна поєднати.
- Потік RSC несе серверні компоненти готовим деревом, а клієнтські — посиланням на модуль і пропсами.
- У бандл браузера потрапили лише клієнтський компонент і посилання на Server Function; код бази лишився в `rsc/`.

## Зупинка після частини 1: перевірте себе

**1. Чим серверний компонент відрізняється від SSR?**

<details><summary>Відповідь</summary>

SSR малює HTML з будь-яких компонентів, а потім їхній код однаково їде в браузер для гідратації. Серверний компонент
виконується лише на сервері, і в браузер приходить його результат, без коду.

</details>

**2. Як у потоці RSC виглядає клієнтський компонент `LikeButton`?**

<details><summary>Відповідь</summary>

Рядком `I[...]` з адресою модуля й назвою експорту, а там, де компонент стоїть у дереві, — посиланням `$L10` з
пропсами `bookId` і `title`.

</details>

**3. Чому одне відкриття сторінки дало два читання бази?**

<details><summary>Відповідь</summary>

Перше читання робить HTML у середовищі `ssr`, друге — потік RSC, який браузерний вхід просить окремим запитом
`/index.rsc`. Фреймворки вкладають потік RSC прямо в HTML, щоб читання було одне.

</details>


## Частина 2 з 2. Межа клієнта і Server Functions

Ця частина пояснює, де проходить межа між серверним і клієнтським кодом, які значення можна передати через неї
пропсом і чому аргументи Server Function — недовірені дані. З першої частини знадобляться застосунок полиці, потік RSC
і маршрут `/values`.

## Межа проходить по імпортах

Як React вирішує, де закінчується серверна частина? Довідник у розділі `How 'use client' marks client code` пише, що
`'use client'` задає межу між серверним і клієнтським кодом на **дереві залежностей модулів**, а не на дереві рендеру.
Модуль з `'use client'` і всі модулі, які він імпортує, стають клієнтськими. Застереження до `'use client'` уточнюють:
компонент вважається клієнтським, якщо його визначено в модулі з `'use client'` або якщо цей модуль є транзитивною
залежністю такого модуля; інакше він серверний.

Наслідок неочевидний. Серверний компонент, переданий клієнтському дитиною через `children`, лишається серверним: його
рендерить сервер, а клієнтський отримує вже готовий результат. Той самий компонент, імпортований у клієнтський модуль,
стає клієнтським, і його код їде в браузер. Теорія дня розбирає це на загадці з каталогом зали.

## Що можна передати через межу

Пропси клієнтського компонента від серверного проходять мережею: React записує їх у потік RSC, а браузер читає. Тому
довідник у розділі `Serializable types returned by Server Components` сторінки `use client` пише: пропси, які
серверний компонент передає клієнтському, мають бути **серіалізовними**, тобто такими, що їх можна записати в потік і
відновити.

План просить таблицю з восьми значень. Маршрут `/values` нашого застосунку передає кожне пропсом у клієнтський
компонент `Describe`, який описує, яким значення приїхало. Дев'ятим ми додали символ із глобального реєстру
`Symbol.for`.

Файл `spa/src/lab/f4-d03/Describe.tsx`:

```tsx
"use client";
// Клієнтський компонент для досліду: описує, яким значення приїхало через межу 'use client'.
import { isValidElement, use } from "react";

function describe(value: unknown, resolved: unknown): string {
  if (value instanceof Promise) return `Promise, виконався значенням «${String(resolved)}»`;
  if (value instanceof Date) return `Date ${value.toISOString()}`;
  if (value instanceof Map) return `Map з ${value.size} записами: ${JSON.stringify([...value])}`;
  if (isValidElement(value)) return "елемент React";
  if (typeof value === "symbol") return `Symbol ${String(value.description)}`;
  if (typeof value === "string") return `рядок «${value}»`;
  return `${typeof value} ${Object.prototype.toString.call(value)}`;
}

export function Describe({ value }: { value: unknown }) {
  // Проміс читаємо через use у самому компоненті: хуки можна кликати лише з компонентів і власних хуків.
  const resolved = value instanceof Promise ? use(value) : undefined;
  return <output>{describe(value, resolved)}</output>;
}
```

Файл `spa/src/lab/f4-d03/probe.tsx`:

```tsx
/// <reference types="@vitejs/plugin-rsc/types" />
// Дослід: вісім значень плану передаються пропсом із серверного компонента в клієнтський Describe.
import { renderToReadableStream } from "@vitejs/plugin-rsc/rsc/server";
import { Describe } from "./Describe";

class Ticket {
  seat: string;
  constructor(seat: string) {
    this.seat = seat;
  }
}

const VALUES: [string, () => unknown][] = [
  ["рядок", () => "Кобзар"],
  ["Date", () => new Date("2026-12-11T10:00:00Z")],
  ["функція", () => () => "привіт"],
  ["екземпляр класу", () => new Ticket("A-12")],
  ["проміс", () => Promise.resolve("готово")],
  ["Map", () => new Map([["Кобзар", 3]])],
  ["JSX", () => <b>жирний текст</b>],
  ["Symbol", () => Symbol("місцевий")],
  ["Symbol.for", () => Symbol.for("спільний")],
];

export async function probe(): Promise<string> {
  const ssr = await import.meta.viteRsc.loadModule<typeof import("./entry.ssr")>("ssr", "index");
  const lines: string[] = [];
  for (const [label, make] of VALUES) {
    const errors: string[] = [];
    const stream = renderToReadableStream(<Describe value={make()} />, {
      onError: (error: unknown) => void errors.push(String((error as Error).message).split("\n")[0]),
    });
    let got: string;
    try {
      got = (await ssr.htmlOf(stream)).replace(/<[^>]+>/g, "").replaceAll("&quot;", '"');
    } catch (error) {
      got = `браузер не отримав значення (${String((error as Error).message).split("\n")[0].slice(0, 60)})`;
    }
    lines.push(`${label}: ${errors.length ? `помилка на сервері: ${errors[0]}` : got}`);
  }
  return lines.join("\n") + "\n";
}
```

```text
$ curl -s http://127.0.0.1:5184/values
рядок: рядок «Кобзар»
Date: Date 2026-12-11T10:00:00.000Z
функція: помилка на сервері: Functions cannot be passed directly to Client Components unless you explicitly expose it by marking it with "use server". Or maybe you meant to call this function rather than return it.
екземпляр класу: помилка на сервері: Only plain objects, and a few built-ins, can be passed to Client Components from Server Components. Classes or null prototypes are not supported.
проміс: Promise, виконався значенням «готово»
Map: Map з 1 записами: [["Кобзар",3]]
JSX: елемент React
Symbol: помилка на сервері: Only global symbols received from Symbol.for(...) can be passed to Client Components. The symbol Symbol.for(місцевий) cannot be found among global symbols.
Symbol.for: Symbol спільний
```

| Значення | Наш запуск | Довідник `use client` |
|---|---|---|
| рядок | приїхав рядком | підтримується: примітиви |
| `Date` | приїхав справжнім `Date` | підтримується |
| функція | помилка на сервері | ні, крім Server Functions і функцій з клієнтських модулів |
| екземпляр класу | помилка на сервері | ні: класи й екземпляри класів, крім вбудованих |
| проміс | приїхав промісом, `use` дав «готово» | підтримується |
| `Map` | приїхав справжнім `Map` | підтримується |
| JSX | приїхав елементом React | підтримується: елементи серверних і клієнтських компонентів |
| `Symbol` | помилка на сервері | лише символи з `Symbol.for` |

Таблиця збіглася з довідкою в усіх восьми рядках, а `Symbol.for("спільний")` приїхав, як і обіцяє довідник. Зверніть
увагу на `Date` і `Map`: вони приїхали справжніми, а не рядком і порожнім об'єктом, як після `JSON.stringify`. Формат
RSC багатший за JSON. Теорія показує ще одну тонкість: екземпляр класу з методом `toJSON` проходить межу як простий
об'єкт, хоча React під час розробки пише в консоль сервера, що такі об'єкти не підтримуються.

Помилки на сервері повідомляють, що робити. Для функції: «Functions cannot be passed directly to Client Components
unless you explicitly expose it by marking it with "use server"», тобто функцію не можна передати, якщо вона не
позначена `'use server'`. Для класу: передавати можна лише прості об'єкти й кілька вбудованих типів.

## Server Functions

Довідник у розділі `use server` пояснює: позначте асинхронну функцію `'use server'`, і клієнт зможе її викликати;
виклик у браузері робить мережевий запит із серіалізованою копією аргументів, а результат повертається так само.
Сторінка `Server Functions` додає історичну примітку: до вересня 2024 року всі Server Functions називали Server
Actions. Тепер Server Action — це лише та Server Function, яку передали в проп `action` або викликали всередині дії.

Ось що з цього випливає. Server Function — це адреса на вашому сервері, і її може викликати будь-хто, не лише ваша
кнопка. Ми викликали `addLike` командою `curl`, з ідентифікатором, який браузер бачить у кожному запиті:

```text
$ curl -s -X POST http://127.0.0.1:5184/ -H 'x-rsc-action: /actions.ts#addLike' --data '["DROP TABLE books"]'
:N1796995359288.3672
0:{"returnValue":1}

$ curl -s -X POST http://127.0.0.1:5184/ -H 'x-rsc-action: /actions.ts#addLike' --data '[{"bookId":1}]'
:N1796995359303.0261
0:{"returnValue":1}
```

А ось що надрукувала функція на сервері:

```text
addLike отримала аргумент 1 типу number
addLike отримала аргумент "DROP TABLE books" типу string
addLike отримала аргумент {"bookId":1} типу object
```

Функція оголошена як `addLike(bookId: number)`, але отримала рядок «DROP TABLE books» і об'єкт. Типи TypeScript
існують лише під час перевірки коду, а мережею приходить те, що надіслав клієнт. Довідник у розділі `Security
considerations` пише: «Arguments to Server Functions are fully client-controlled», тобто аргументи Server Functions
повністю контролює клієнт, тож їх завжди перевіряють як недовірені дані, а в кожній функції перевіряють, чи має
користувач право на цю дію. План цитує те саме з розділу `Caveats`: «Always treat arguments to Server Functions as
untrusted input and authorize any mutations».

## Вразливості грудня 2025 року

Блог React у корпусі має два записи про вразливості серверних компонентів: «Critical Security Vulnerability in React
Server Components» від 3 грудня 2025 року і «Denial of Service and Source Code Exposure in React Server Components»
від 11 грудня 2025 року. Перший описує віддалене виконання коду без входу в систему: вада була в тому, як React
розбирає дані, надіслані на адресу Server Function, тобто в тому місці, яке в нашому `entry.rsc.tsx` робить
`decodeReply`. Другий описує, зокрема, як зловмисний запит до Server Function міг повернути вихідний код будь-якої
Server Function. Запис від 3 грудня каже, кого це не стосується: «If your app does not use a framework, bundler, or
bundler plugin that supports React Server Components, your app is not affected by this vulnerability», тобто якщо
застосунок не використовує фреймворк, збирач чи плагін збирача з підтримкою серверних компонентів, вразливість його не
зачіпає. Ваш SPA на Vite з фаз 1–3 до таких не належить. А сьогоднішній застосунок з `@vitejs/plugin-rsc` — належить,
і для нього треба стежити за оновленнями React і плагіна.

## Що виконалося де

Критерій завершення фази просить пояснити на одному прикладі, що виконалося на збірці, що — на сервері під час запиту,
а що — в браузері, і що з цього потрапило в бандл. Ось відповідь для нашої полиці.

| Код | Коли й де виконався | У бандлі браузера |
|---|---|---|
| `vite build`: розділення на `rsc/`, `ssr/`, `client/` | на збірці | так, лише клієнтська частина |
| `Page`, `Shelf`, `readBooks` | на сервері, на кожен запит, у середовищі `rsc`; у нас двічі на відкриття | ні |
| `LikeButton` | на сервері в середовищі `ssr`, коли робиться HTML, і в браузері під час гідратації | так |
| `addLike` | на сервері, коли браузер чи будь-хто інший надіслав запит | ні, лише посилання з ідентифікатором |

Серверні компоненти можна виконати й на збірці, як каже довідник, — тоді вебсервер не потрібен зовсім. Наш застосунок
цього не робить, але розбір читання показує розділ `Server Components without a Server`, де саме так.

## Файли дослідів

Усі файли лекції лежать у теці `spa/src/lab/f4-d03/`. Це окремий застосунок зі своїм `vite.config.ts`, тож команди
запускайте з теки `spa` з параметром `--config`. Продакшн-збірка лягає в `spa/src/lab/f4-d03/dist`.

## Як перевірити самому

Команди для термінала, з теки `spa`:

```bash
npm install --save-dev @vitejs/plugin-rsc
npx vite --config src/lab/f4-d03/vite.config.ts
npx vite build --config src/lab/f4-d03/vite.config.ts
npx tsc --noEmit -p tsconfig.app.json
npx eslint src/lab/f4-d03
```

Друга команда запускає застосунок на `http://127.0.0.1:5184/`. Відкрийте його в Chrome, на вкладці Network
інструментів розробника подивіться, які модулі завантажив браузер, і клацніть «♥». У другому терміналі виконайте
`curl -s http://127.0.0.1:5184/index.rsc`, `curl -s http://127.0.0.1:5184/values` і виклик `addLike` командою `curl`
з розділу про Server Functions, а за відкритого Chrome з протоколом — `node src/lab/f4-d03/chrome-rsc.mjs`. Третя
команда збирає продакшн-версію, після неї `node src/lab/f4-d03/count-markers.mjs` друкує таблицю з розділу «Що
поїхало в браузер». Четверта перевіряє типи всього `spa/src`: `--noEmit` просить лише перевірити, нічого не записуючи
на диск, а `-p tsconfig.app.json` каже, яким файлом налаштувань користуватися. П'ята запускає ESLint, тобто лінтер:
програму, що шукає в коді типові помилки й порушення правил.

## Типові хибні уявлення

**«Серверний компонент = SSR».** SSR малює HTML з будь-яких компонентів і потім шле їхній код у браузер. Серверний
компонент свого коду в браузер не шле зовсім: приходить лише результат.

**«Серверні компоненти позначають `'use server'`».** Директиви для них немає. `'use server'` позначає Server
Functions.

**«Компонент усередині клієнтського — клієнтський».** Межа йде по імпортах: серверний компонент, переданий дитиною,
лишається серверним, а імпортований у клієнтський модуль — стає клієнтським.

**«Через межу можна передати будь-що, як у пропсах звичайного компонента».** Лише серіалізовні значення: функції,
екземпляри класів і місцеві символи дають помилку на сервері.

**«Server Function — внутрішня функція, її викликає лише моя кнопка».** Це публічна адреса: `curl` викликав `addLike`
з рядком і об'єктом замість числа.

**«Тип параметра захищає Server Function»**. Типи зникають після перевірки коду, а мережею приходить що завгодно.

## Як це проявиться далі

Цим днем закінчується фаза «Сервер». План Next.js починає саме з цих трьох днів: Next.js — фреймворк із підтримкою
серверних компонентів, і там ці механізми налаштовано за вас, а `'use client'` і `'use server'` означають те саме.
Фаза «Продакшн» цього плану повертається до SPA і викочує його в кластер.

## Перевірте себе

**1. Чим серверний компонент відрізняється від SSR?**

<details><summary>Відповідь</summary>

SSR малює HTML з будь-яких компонентів, а потім їхній код однаково їде в браузер для гідратації. Серверний компонент
виконується лише на сервері чи на збірці, і в браузер приходить його результат, а не код.

</details>

**2. Що в потоці RSC означає рядок `I[...]` і що — `"$L10"`?**

<details><summary>Відповідь</summary>

`I[...]` описує клієнтський компонент: де його модуль і як він називається. `"$L10"` — посилання на такий опис з рядка
`10`: у цьому місці дерева стоїть клієнтський компонент з указаними пропсами.

</details>

**3. Серверний компонент передано клієнтському через `children`. Чий він?**

<details><summary>Відповідь</summary>

Серверний: межа `'use client'` проходить по дереву модулів, а не по дереву рендеру. Клієнтський компонент отримує вже
готовий результат.

</details>

**4. Які з восьми значень плану не проходять межу `'use client'`?**

<details><summary>Відповідь</summary>

Функція, якщо вона не Server Function, екземпляр класу і символ, створений `Symbol(...)` без глобального реєстру.
Рядок, `Date`, проміс, `Map` і JSX проходять.

</details>

**5. Що браузер отримує замість модуля з `'use server'`?**

<details><summary>Відповідь</summary>

Посилання на Server Function з ідентифікатором. Виклик у браузері стає мережевим запитом, тіло функції лишається на
сервері.

</details>

**6. Server Function оголошено як `addLike(bookId: number)`. Що вона може отримати?**

<details><summary>Відповідь</summary>

Будь-що, що надіслав клієнт: у нашому досліді рядок «DROP TABLE books» і об'єкт. Аргументи перевіряють як недовірені
дані, а дію — на право користувача.

</details>

**7. Чи стосуються ваш SPA на Vite вразливості серверних компонентів з грудня 2025 року?**

<details><summary>Відповідь</summary>

Ні: блог React каже, що вони не зачіпають застосунки без фреймворку, збирача чи плагіна з підтримкою серверних
компонентів. Застосунок з `@vitejs/plugin-rsc` вони стосуються.

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| серверний компонент | компонент, що виконується лише на сервері чи на збірці; у браузер приходить його результат |
| клієнтський компонент | компонент з модуля з `'use client'` або з його залежностей; його код їде в браузер |
| `'use client'` | директива на початку модуля, що позначає межу між серверним і клієнтським кодом |
| `'use server'` | директива, що позначає Server Functions |
| Server Function | функція на сервері, яку клієнт викликає мережею; до вересня 2024 — Server Action |
| потік RSC | текстовий формат, у якому сервер передає дерево елементів і посилання на клієнтські компоненти |
| серіалізовне значення | значення, яке можна записати в потік і відновити на іншому боці |
| посилання на Server Function | те, що отримує браузер замість функції: ідентифікатор для мережевого виклику |
| `@vitejs/plugin-rsc` | плагін Vite, що дає серверні компоненти без фреймворку |

## Що читати далі

- [Розбір читання до цього дня](../reading/f4-d03-reading.md): що саме написано на сторінках `Server Components`, `use
  client`, `use server` і `Server Functions` довідника React, з дослівним запуском прикладу з розділу `Async
  components with Server Components`.

---

Лекцію написано для цього плану. Вона спирається на документацію React 19, блог React і README `@vitejs/plugin-rsc` та
на власні запуски, описані поруч із кожним результатом. Тексти переказано своїми словами, а права на них належать
їхнім авторам.
