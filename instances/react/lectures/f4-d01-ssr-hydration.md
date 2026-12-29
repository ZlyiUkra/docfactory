# Лекція. Фаза 4, день 1. SSR і гідратація

Досі весь React виконувався в браузері. Сервер віддавав майже порожню сторінку і файли JavaScript, а все, що людина
бачить, малював код уже на її пристрої. Сьогодні React уперше виконується на сервері. **Серверний рендер**,
англійською server-side rendering, скорочено SSR, — це спосіб показу сторінки, у якому сервер викликає ті самі
компоненти, отримує з них готовий HTML і відсилає його браузеру. Браузер показує цей HTML одразу, ще до того, як
прийде код. Потім код приходить, і React «оживляє» готову розмітку: навішує обробники й бере її під своє керування.
Цей другий крок називається **гідратацією**. Сьогодні ви побачите обидва кроки окремо, напишете найпростіший сервер і
зламаєте гідратацію навмисно, щоб знати, як виглядає її помилка. Скільки займає кожна частина, сказано в розділі «Як
читати цю лекцію».

Числа й вивід у лекції отримано на React 19.3.1 і react-dom 19.3.1, Vite 8.3.6, Vitest 5.1.0 із середовищем jsdom
31.0.0, eslint-plugin-react-hooks 7.1.1 і Node 24.22.0. Сторінки ми відкривали ще й у Chrome 158 без вікна.

Практика дня — сторінка монети із серверним рендером: ви віддасте її з сервера, оживите в браузері і приберете
розбіжність гідратації. Щоб не показувати розв'язку, лекція бере домашню бібліотеку: заголовок, список з трьох книжок
і кнопку-лічильник «Прочитано».

**Після лекції ви зможете пояснити:**

- що бачить браузер, пошуковик і прев'ю посилання, коли приходить звичайний SPA;
- що робить `renderToString` і чого в його HTML немає;
- що відбувається під час гідратації і чим `hydrateRoot` відрізняється від `createRoot`;
- як зібрати сервер на `node:http`, що віддає сторінку з готовим HTML;
- що таке розбіжність гідратації, звідки вона береться і чому з'являється не щоразу;
- як прибрати розбіжність: ефектом, `suppressHydrationWarning` або компонентом лише для браузера;
- чому сторінка із серверним рендером з'являється раніше, але не відповідає на клацання, доки не скінчилася
  гідратація.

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
| 1 | Серверний рендер, гідратація і сервер | що приходить у браузер від SPA; `renderToString`; `hydrateRoot` проти `createRoot`; сервер на `node:http` з Vite у режимі middleware | 25 хвилин | віддати сторінку з готовим HTML і оживити її в браузері |
| 2 | Розбіжність гідратації | годинник у рендері; розбіжність у тексті й в атрибуті; чому вона то є, то немає; лінтер; три способи полагодити; SSR не означає «швидше»; запитання за всю лекцію | 35 хвилин | знайти й прибрати розбіжність гідратації і пояснити, що SSR пришвидшує, а що ні |

**Разом на всю лекцію:** 60 хвилин.

## Частина 1 з 2. Серверний рендер, гідратація і сервер

Ця частина показує, що віддає сервер для SPA, як React малює сторінку в рядок HTML на сервері і як оживляє її в
браузері, а потім збирає найпростіший сервер. З попередніх днів знадобляться компоненти зі станом і ефектами з фази 1
та сервер розробки Vite.

## Що приходить у браузер, коли сторінка — SPA

**SPA**, single-page application, тобто застосунок з однієї сторінки, — це все, що ви писали досі. Сервер віддає один
файл HTML, а екрани малює JavaScript. Подивимося, що саме віддає сервер. У браузері це команда «Переглянути код
сторінки» в контекстному меню; у терміналі те саме показує `curl`, програма, яка робить запит і друкує відповідь як є.
Ми запустили сервер розробки командою `npx vite` у теці `spa` і попросили головну сторінку:

```text
$ curl -s http://127.0.0.1:5173/
<!doctype html>
<html lang="uk">
  <head>
    <script type="module">import { injectIntoGlobalHook } from "/@react-refresh";
injectIntoGlobalHook(window);
window.$RefreshReg$ = () => {};
window.$RefreshSig$ = () => (type) => type;</script>

    <script type="module" src="/@vite/client"></script>

    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Домашня бібліотека</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/library/main.tsx"></script>
  </body>
</html>
```

Усередині `<body>` стоїть порожній `<div id="root"></div>` і тег `<script>`. Заголовка «Домашня бібліотека» у тексті
сторінки немає, як і жодної книжки. Усе це з'явиться лише тоді, коли браузер завантажить `main.tsx`, виконає його, а
React намалює дерево компонентів усередині `root`. Скрипти вгорі додав сервер розробки Vite: вони потрібні для
гарячого оновлення модулів і до нашої теми не стосуються.

План дня називає тих, кому від цього погано. **Пошуковий робот** — програма пошуковика, що обходить сторінки і
запам'ятовує їхній текст; не кожен такий робот виконує JavaScript, і тоді він бачить порожню сторінку. **Прев'ю
посилання** — картка із заголовком і описом, яку месенджер показує під надісланим посиланням; програма, що її готує,
теж читає лише HTML. А **повільний телефон** показує білий екран, доки не завантажить і не виконає весь код.

## Серверний рендер одним викликом

Найпростіший серверний рендер дає функція `renderToString` з пакета `react-dom/server`. Вона бере дерево компонентів і
повертає рядок HTML. Довідник React пояснює, для чого цей пакет: «These APIs are only used on the server at the top
level of your app to generate the initial HTML», тобто ці функції викликають лише на сервері, на верхньому рівні
застосунку, щоб отримати початковий HTML. Звичайні компоненти їх не імпортують.

Компонент бібліотеки і дані, спільні для сервера й браузера:

Файл `spa/src/lab/f4-d01/books.ts`:

```ts
// Три книжки домашньої бібліотеки: однакові дані для сервера й браузера.
export type Book = { id: number; title: string; author: string };

export const BOOKS: Book[] = [
  { id: 1, title: "Кобзар", author: "Тарас Шевченко" },
  { id: 2, title: "Тіні забутих предків", author: "Михайло Коцюбинський" },
  { id: 3, title: "Лісова пісня", author: "Леся Українка" },
];
```

Файл `spa/src/lab/f4-d01/Library.tsx`:

```tsx
// Сторінка домашньої бібліотеки: заголовок, список книжок і кнопка-лічильник зі станом.
import { useEffect, useState } from "react";
import type { Book } from "./books";

function ReadCounter() {
  const [read, setRead] = useState(0);
  // Ефект виконується лише в браузері, після того як React показав або оживив розмітку.
  useEffect(() => {
    console.log("ефект ReadCounter виконався");
  }, []);
  return <button onClick={() => setRead(read + 1)}>Прочитано: {read}</button>;
}

export function Library({ books }: { books: Book[] }) {
  return (
    <main>
      <h1>Домашня бібліотека</h1>
      <ul>
        {books.map((book) => (
          <li key={book.id}>
            {book.title} — {book.author}
          </li>
        ))}
      </ul>
      <ReadCounter />
    </main>
  );
}
```

Дослід викликає `renderToString` у середовищі `node`, тобто так, як на справжньому сервері: без `window` і без
`document`. Рядок `// @vitest-environment node` на початку файла каже Vitest не створювати jsdom для цього файла.

Файл `spa/src/lab/f4-d01/render-to-string.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f4-d01/render-to-string.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment node
// renderToString на сервері: який HTML виходить, чи є там обробники і чи виконуються ефекти.
import { renderToString } from "react-dom/server";
import { test } from "vitest";
import { BOOKS } from "./books";
import { Library } from "./Library";

test("renderToString малює сторінку в рядок HTML", () => {
  console.log("typeof window:", typeof window);
  const html = renderToString(<Library books={BOOKS} />);
  console.log(html);
  console.log("довжина:", html.length, "символів; є onClick:", html.includes("onClick") || html.includes("onclick"));
});
```

```text
$ npx vitest run src/lab/f4-d01/render-to-string.test.tsx --reporter=verbose --disable-console-intercept
typeof window: undefined
<main><h1>Домашня бібліотека</h1><ul><li>Кобзар<!-- --> — <!-- -->Тарас Шевченко</li><li>Тіні забутих предків<!-- --> — <!-- -->Михайло Коцюбинський</li><li>Лісова пісня<!-- --> — <!-- -->Леся Українка</li></ul><button>Прочитано: <!-- -->0</button></main>
довжина: 255 символів; є onClick: false
 ✓ src/lab/f4-d01/render-to-string.test.tsx > renderToString малює сторінку в рядок HTML
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Розберемо вивід по рядку. `typeof window` дорівнює `undefined`: на сервері браузерних об'єктів немає, і компонент, що
звертається до `window` під час рендеру, тут упаде. Далі йде сам HTML: заголовок, три пункти списку і кнопка
«Прочитано: 0». Це той самий вміст, який у SPA з'являвся лише після виконання коду, а тут він є в рядку, який сервер
може відіслати.

У HTML немає трьох речей. Немає обробника `onClick`: функції не перетворюються на текст, тож кнопку в цьому HTML
натиснути можна, але нічого не станеться. Немає рядка «ефект ReadCounter виконався»: `renderToString` викликає
компоненти один раз і не запускає ефектів, бо на сервері немає екрана, з яким їх синхронізувати. І немає стану, що
змінювався б: лічильник показує початкове значення `0`.

Дивні вставки `<!-- -->` — порожні коментарі HTML. Компонент `ReadCounter` рендерить два шматки тексту поруч:
«Прочитано: » і число. Якби вони стояли впритул, браузер склеїв би їх в один текстовий вузол, і React у браузері не
знав би, де закінчується перший шматок. Коментар розділяє їх. Блог React пояснив це ще у версії 15: текст рендериться
як звичайні текстові вузли, перемежовані коментарями, «that are used for demarcation», тобто для розмежування.

Довідник наголошує на межі `renderToString`: «`renderToString` does not support streaming or waiting for data».
Функція не вміє віддавати HTML частинами і не чекає даних. Як це обійти, покаже завтрашній день «Стрімінг на сервері».

## Гідратація

HTML з сервера — лише знімок. Щоб кнопка запрацювала, у браузері має виконатися код React і взяти цю розмітку під своє
керування. Для цього є функція `hydrateRoot` з пакета `react-dom/client`. Довідник описує її так: «React will "attach"
your components' logic to the initial generated HTML from the server», тобто React чіпляє логіку ваших компонентів до
HTML, який згенерував сервер. Під час гідратації React рендерить те саме дерево компонентів ще раз, уже в браузері,
проходить наявними вузлами DOM і зіставляє їх зі своїм результатом. Нових вузлів він не створює, а навішує обробники
подій на ті, що вже є. Після гідратації запускаються ефекти, і далі сторінка працює як звичайний застосунок React.

Дослід показує це в jsdom. Функція `serverPage` кладе в документ HTML від `renderToString`, як це зробив би браузер,
отримавши сторінку. Потім дослід клацає кнопку до гідратації, гідратує і клацає ще раз. Другий тест робить те саме,
але замість `hydrateRoot` бере знайомий з першого дня React `createRoot`.

Файл `spa/src/lab/f4-d01/hydrate.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f4-d01/hydrate.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Гідратація в jsdom: сервер дав HTML, браузер оживляє його через hydrateRoot або малює заново через createRoot.
import { act } from "react";
import { createRoot, hydrateRoot } from "react-dom/client";
import { renderToString } from "react-dom/server";
import { test } from "vitest";
import { BOOKS } from "./books";
import { Library } from "./Library";

// Без глобальних функцій Vitest цей прапорець ніхто не ставить, а act його потребує.
(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

function serverPage() {
  const container = document.createElement("div");
  container.innerHTML = renderToString(<Library books={BOOKS} />);
  document.body.append(container);
  return container;
}

test("hydrateRoot оживляє наявну розмітку", async () => {
  const container = serverPage();
  const h1 = container.querySelector("h1");
  const button = container.querySelector("button")!;
  button.click();
  console.log("клацання до гідратації:", button.textContent);
  await act(async () => {
    hydrateRoot(container, <Library books={BOOKS} />);
  });
  console.log("після hydrateRoot заголовок той самий вузол DOM:", container.querySelector("h1") === h1);
  await act(async () => button.click());
  console.log("клацання після гідратації:", button.textContent);
  container.remove();
});

test("createRoot викидає серверну розмітку й малює заново", async () => {
  const container = serverPage();
  const h1 = container.querySelector("h1");
  await act(async () => {
    createRoot(container).render(<Library books={BOOKS} />);
  });
  console.log("після createRoot заголовок той самий вузол DOM:", container.querySelector("h1") === h1);
  container.remove();
});
```

```text
$ npx vitest run src/lab/f4-d01/hydrate.test.tsx --reporter=verbose --disable-console-intercept
клацання до гідратації: Прочитано: 0
ефект ReadCounter виконався
після hydrateRoot заголовок той самий вузол DOM: true
клацання після гідратації: Прочитано: 1
ефект ReadCounter виконався
 ✓ src/lab/f4-d01/hydrate.test.tsx > hydrateRoot оживляє наявну розмітку
після createRoot заголовок той самий вузол DOM: false
 ✓ src/lab/f4-d01/hydrate.test.tsx > createRoot викидає серверну розмітку й малює заново
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

До гідратації клацання нічого не змінило: кнопка лишилася «Прочитано: 0», бо обробника на ній ще немає. Після
`hydrateRoot` ефект виконався, а заголовок лишився тим самим вузлом DOM: React нічого не перемальовував, лише оживив
наявне. Клацання після гідратації дало «Прочитано: 1».

`createRoot` поводиться інакше: заголовок після нього — уже інший вузол. Довідник у розділі `My server-rendered HTML
gets re-created from scratch` пояснює, що `createRoot` видаляє весь HTML сервера і створює вузли заново. Це
повільніше, скидає фокус і прокрутку і може загубити те, що людина вже ввела. Тому сторінку з серверним HTML оживляють
лише `hydrateRoot`.

## Найпростіший сервер

Тепер зберемо справжній сервер. План дня просить узяти `node:http`, вбудований модуль Node для HTTP-серверів, без
фреймворків. Лишається одна складність: компоненти написано на TSX, а Node не вміє перетворювати JSX на JavaScript. Цю
роботу зробить Vite у **режимі middleware**. Middleware, тобто проміжний обробник, — функція, яка отримує запит і або
відповідає сама, або передає його далі. У цьому режимі Vite не запускає власного сервера, а стає таким обробником
всередині нашого. Розділ `Server-Side Rendering` документації Vite радить саме цей спосіб, щоб сервер лишався під
вашим керуванням.

Сервер має три частини. **Серверний вхід** перетворює застосунок на рядок HTML для однієї адреси. **Браузерний вхід**
виконується в браузері і гідратує цей HTML. **Шаблон** — файл HTML з міткою, на місце якої сервер вставляє розмітку.

Файл `spa/src/lab/f4-d01/App.tsx`:

```tsx
// Застосунок для сервера дня: бібліотека і, за параметром адреси ?time, годинник.
import { useEffect } from "react";
import { BOOKS } from "./books";
import { ClockInEffect, ClockInRender } from "./Clock";
import { Library } from "./Library";

export function App({ search }: { search: string }) {
  const time = new URLSearchParams(search).get("time");
  // Мітка в журналі продуктивності браузера: момент, коли React закінчив гідратацію.
  useEffect(() => {
    performance.mark("hydrated");
  }, []);
  return (
    <>
      <Library books={BOOKS} />
      {time === "render" && <ClockInRender />}
      {time === "effect" && <ClockInEffect />}
    </>
  );
}
```

Файл `spa/src/lab/f4-d01/entry-server.tsx`:

```tsx
// Серверна частина: перетворює застосунок на рядок HTML для однієї адреси.
import { renderToString } from "react-dom/server";
import { App } from "./App";

export function render(url: string) {
  const { search } = new URL(url, "http://localhost");
  return renderToString(<App search={search} />);
}
```

Файл `spa/src/lab/f4-d01/entry-client.tsx`:

```tsx
// Браузерна частина: оживляє HTML, який прийшов із сервера.
import { hydrateRoot } from "react-dom/client";
import { App } from "./App";

// Параметр ?slow=3000 імітує великий бандл на повільній мережі: HTML уже на екрані, а код ще не прийшов.
const slow = Number(new URLSearchParams(location.search).get("slow") ?? 0);
if (slow > 0) await new Promise((resolve) => setTimeout(resolve, slow));

hydrateRoot(document.getElementById("root")!, <App search={location.search} />);
```

Файл `spa/src/lab/f4-d01/index.html`, шаблон сторінки, який читає сервер:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <title>Домашня бібліотека, серверний рендер</title>
  </head>
  <body>
    <div id="root"><!--ssr-outlet--></div>
    <script type="module" src="/src/lab/f4-d01/entry-client.tsx"></script>
  </body>
</html>
```

Файл `spa/src/lab/f4-d01/server.ts`, запуск з теки `spa`: `node src/lab/f4-d01/server.ts`:

```ts
/// <reference types="node" />
// Найпростіший сервер серверного рендеру: node:http плюс Vite у режимі middleware.
// Запуск з теки spa: node src/lab/f4-d01/server.ts
import { readFileSync } from "node:fs";
import { createServer } from "node:http";
import { createServer as createViteServer } from "vite";

const template = readFileSync(new URL("./index.html", import.meta.url), "utf-8");
const server = createServer();
// Vite лише перетворює TSX на JavaScript і віддає браузеру модулі; HTML сторінки віддаємо ми.
// ws.server: з'єднання гарячого оновлення Vite іде через наш сервер, а не через окремий порт 24678.
const vite = await createViteServer({ server: { middlewareMode: true, ws: { server } }, appType: "custom" });

server.on("request", (req, res) => {
  // Спершу запит бачить Vite: модулі, як-от /src/lab/f4-d01/entry-client.tsx, він віддає сам.
  vite.middlewares(req, res, async () => {
    // Сюди доходять запити, яких Vite не обслужив: це сторінки.
    const url = req.url ?? "/";
    try {
      const page = await vite.transformIndexHtml(url, template);
      const { render } = await vite.ssrLoadModule("/src/lab/f4-d01/entry-server.tsx");
      const html = page.replace("<!--ssr-outlet-->", () => render(url));
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" }).end(html);
    } catch (error) {
      vite.ssrFixStacktrace(error as Error);
      res.writeHead(500, { "Content-Type": "text/plain; charset=utf-8" }).end(String(error));
    }
  });
});
server.listen(5180, "127.0.0.1", () => console.log("сервер слухає http://127.0.0.1:5180/"));
```

Пройдемо запит від початку до кінця. Браузер просить `/`. Запит спершу бачить `vite.middlewares`: це не файл модуля,
тож Vite передає його далі, у нашу функцію. Вона бере шаблон, пропускає його через `transformIndexHtml`, щоб Vite
додав свої скрипти, завантажує серверний вхід через `ssrLoadModule` і вставляє результат `render` на місце мітки
`<!--ssr-outlet-->`. Потім браузер просить `/src/lab/f4-d01/entry-client.tsx`, і цей запит Vite обслуговує сам:
перетворює TSX на JavaScript і віддає модуль. `ssrLoadModule` теж перетворює TSX, але для Node.

Ще кілька записів у цих файлах. Перший рядок `server.ts`, `/// <reference types="node" />`, каже TypeScript брати
для цього файла типи Node: решта теки `src` перевіряється лише з типами браузера й Vite. `replace` отримує другим
аргументом функцію, а не рядок: якби в HTML трапився знак `$`, рядок заміни `replace` прочитав би його як спеціальний
запис, а результат функції він вставляє як є. `ssrFixStacktrace` переписує рядки стеку помилки з перетвореного коду на
рядки ваших файлів. У `entry-client.tsx` слово `await` стоїть просто на верхньому рівні модуля: модуль JavaScript може
так зачекати, перш ніж виконати решту. А `performance.mark("hydrated")` в `App.tsx` ставить у журнал продуктивності
браузера мітку з часом, яку потім прочитає скрипт для Chrome.

Ще одна подробиця стосується параметра `ws`. Сервер розробки Vite тримає з браузером з'єднання WebSocket, через яке
каже сторінці оновитися, коли ви змінили файл. У режимі middleware Vite без підказки відкриває для нього окремий порт
24678. Ми бачили це в першому запуску, а другий такий сервер, наприклад сервер практики, уже не зміг би отримати той
самий порт. Параметр `ws: { server }` з розділу `server.ws` документації Vite пускає це з'єднання через наш власний
сервер, і зайвий порт не відкривається.

Зверніть увагу на шаблон: між `<div id="root">` і міткою немає ні пробілу, ні переносу рядка. Довідник першою з
типових причин розбіжності гідратації називає саме зайві пробіли чи переноси навколо HTML, який згенерував React,
усередині кореневого вузла.

Запустіть сервер з теки `spa`:

Команди для термінала, з теки `spa`:

```bash
node src/lab/f4-d01/server.ts
```

Node 26 сам прибирає типи з файлів `.ts`, тому `server.ts` запускається без збірки. А в другому терміналі попросіть
сторінку:

```text
$ curl -s http://127.0.0.1:5180/
<!doctype html>
<html lang="uk">
  <head>
    <script type="module">import { injectIntoGlobalHook } from "/@react-refresh";
injectIntoGlobalHook(window);
window.$RefreshReg$ = () => {};
window.$RefreshSig$ = () => (type) => type;</script>

    <script type="module" src="/@vite/client"></script>

    <meta charset="UTF-8" />
    <title>Домашня бібліотека, серверний рендер</title>
  </head>
  <body>
    <div id="root"><main><h1>Домашня бібліотека</h1><ul><li>Кобзар<!-- --> — <!-- -->Тарас Шевченко</li><li>Тіні забутих предків<!-- --> — <!-- -->Михайло Коцюбинський</li><li>Лісова пісня<!-- --> — <!-- -->Леся Українка</li></ul><button>Прочитано: <!-- -->0</button></main></div>
    <script type="module" src="/src/lab/f4-d01/entry-client.tsx"></script>
  </body>
</html>
```

Тепер усередині `<div id="root">` стоїть уся бібліотека. Пошуковий робот і прев'ю посилання побачать заголовок і
книжки, не виконуючи жодного рядка JavaScript. Відкрийте `http://127.0.0.1:5180/` у браузері: сторінка виглядає так
само, як SPA, а кнопка «Прочитано» рахує клацання, бо браузерний вхід її гідратував.

## Що винести з частини 1

- SPA віддає порожній `<div id="root">`: пошуковий робот і прев'ю посилання тексту не бачать.
- `renderToString` малює дерево компонентів у рядок HTML без обробників, без ефектів і без змін стану.
- `hydrateRoot` оживляє наявну розмітку, не створюючи нових вузлів; `createRoot` викидає її й малює заново.
- Сервер дня складається з серверного входу, браузерного входу і шаблону з міткою, а Vite у режимі middleware
  перетворює TSX і для Node, і для браузера.

## Зупинка після частини 1: перевірте себе

**1. Чого немає в HTML, який повернув `renderToString`?**

<details><summary>Відповідь</summary>

Обробників подій, бо функції не перетворюються на текст, результатів ефектів, бо на сервері ефекти не виконуються, і
змін стану: лічильник показує початкове значення.

</details>

**2. Чому сторінку із серверним HTML оживляють `hydrateRoot`, а не `createRoot`?**

<details><summary>Відповідь</summary>

`hydrateRoot` бере наявні вузли під своє керування, а `createRoot` видаляє серверний HTML і створює вузли заново: це
повільніше, скидає фокус і прокрутку і може загубити введене.

</details>

**3. Навіщо в шаблоні мітка `<!--ssr-outlet-->` стоїть впритул до `<div id="root">`, без пробілу й переносу рядка?**

<details><summary>Відповідь</summary>

Зайві пробіли чи переноси навколо розмітки React у кореневому вузлі — перша з типових причин розбіжності гідратації,
яку називає довідник.

</details>


## Частина 2 з 2. Розбіжність гідратації

Ця частина навмисно ламає гідратацію поточним часом, показує, як React реагує на розбіжність у тексті й в атрибуті,
чому в справжньому браузері вона з'являється не щоразу, і три способи її прибрати. Наприкінці вона вимірює, що
серверний рендер пришвидшує, а що ні. З першої частини знадобляться `renderToString`, `hydrateRoot` і сервер дня.

## Розбіжність гідратації

Гідратація має одну умову. Довідник формулює її у вигляді попередження: дерево, передане в `hydrateRoot`, «needs to
produce **the same output** as it did on the server», тобто має дати той самий результат, що й на сервері. Якщо
результати різні, це **розбіжність гідратації**, англійською hydration mismatch.

Найпростіший спосіб її отримати — показати в рендері поточний час, і саме це ви зробите в практиці дня. Сервер рендерить
в одну мить, браузер гідратує в іншу, і рядок з часом виходить різним. Компоненти годинника для дослідів:

Файл `spa/src/lab/f4-d01/Clock.tsx`:

```tsx
// Способи показати поточний час на сторінці з серверним рендером: два з розбіжністю і три без неї.
import { Suspense, use, useEffect, useState } from "react";
import { browser } from "react-dom";

const time = (ms: number) => new Date(ms).toISOString().slice(11, 19);

// Час обчислюється прямо в рендері: сервер і браузер рендерять у різні моменти.
export function ClockInRender() {
  // eslint-disable-next-line react-hooks/purity -- навмисна помилка: саме її показує дослід
  const now = Date.now();
  return <p className="clock">Зараз {time(now)}</p>;
}

// Час потрапляє лише в атрибут title, текст на сервері й у браузері однаковий.
export function ClockTitle() {
  // eslint-disable-next-line react-hooks/purity -- навмисна помилка: саме її показує дослід
  const now = Date.now();
  return <p title={`оновлено о ${time(now)}`}>Годинник</p>;
}

// Годинник у браузері: перший рендер збігається із серверним, час з'являється в ефекті й іде щосекунди.
export function ClockInEffect() {
  const [now, setNow] = useState<number | null>(null);
  useEffect(() => {
    const tick = () => setNow(Date.now());
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, []);
  return <p className="clock">Зараз {now === null ? "—" : time(now)}</p>;
}

// Розбіжність лише в тексті одного елемента, і React попросили про неї мовчати.
export function ClockSuppressed() {
  // eslint-disable-next-line react-hooks/purity -- навмисно: дослід показує, що робить suppressHydrationWarning
  const now = Date.now();
  return (
    <p className="clock" suppressHydrationWarning>
      Зараз {time(now)}
    </p>
  );
}

function BrowserTime() {
  use(browser("Час читається з годинника браузера."));
  const [now] = useState(() => Date.now());
  return <p className="clock">Зараз {time(now)}</p>;
}

// Компонент лише для браузера: на сервері замість нього йде запасний вміст межі Suspense.
export function ClockBrowserOnly() {
  return (
    <Suspense fallback={<p className="clock">Зараз —</p>}>
      <BrowserTime />
    </Suspense>
  );
}
```

Допоміжна функція `hydrateAt` імітує сервер і браузер у різні моменти. Вона підміняє годинник Vitest, тобто об'єкт
`Date`, рендерить HTML о 10:00:00, а гідратує о 10:00:02. Помилки, які React передає в `onRecoverableError`, і рядки
`console.error` вона збирає й друкує.

Файл `spa/src/lab/f4-d01/hydrate-at.tsx`:

```tsx
// Допоміжна функція дослідів: «сервер» рендерить о першій секунді, «браузер» гідратує о другій.
import { act, type ReactNode } from "react";
import { hydrateRoot } from "react-dom/client";
import { renderToString } from "react-dom/server";
import { vi } from "vitest";

(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

export async function hydrateAt(node: ReactNode) {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(new Date("2026-12-11T10:00:00Z"));
  const container = document.createElement("div");
  container.innerHTML = renderToString(node);
  document.body.append(container);
  // Під час розробки React кладе в HTML стек компонентів зі шляхами файлів; для виводу його скорочено.
  console.log("HTML із сервера:      ", container.innerHTML.replace(/ data-cstck="[^"]*"/, ' data-cstck="…"'));
  const before = container.querySelector("p");

  vi.setSystemTime(new Date("2026-12-11T10:00:02Z"));
  const recoverable: string[] = [];
  const consoleErrors: string[] = [];
  const spy = vi.spyOn(console, "error").mockImplementation((...args: unknown[]) => {
    consoleErrors.push(String(args[0]).split("\n")[0]);
  });
  let root: ReturnType<typeof hydrateRoot> | undefined;
  await act(async () => {
    root = hydrateRoot(container, node, {
      onRecoverableError: (error) => recoverable.push(String((error as Error).message).split("\n")[0]),
    });
  });
  spy.mockRestore();
  vi.useRealTimers();
  console.log("DOM після гідратації: ", container.innerHTML);
  console.log("абзац той самий вузол DOM:", container.querySelector("p") === before);
  console.log("onRecoverableError:", recoverable.length ? recoverable : "не викликано");
  console.log("console.error:", consoleErrors.length ? consoleErrors : "порожньо");
  act(() => root?.unmount());
  container.remove();
}
```

`vi.useFakeTimers({ toFake: ["Date"] })` підміняє лише годинник `Date`, а таймери лишає справжніми, і
`vi.setSystemTime` ставить на ньому потрібний момент. `ReturnType<typeof hydrateRoot>` — тип кореня, який повертає
`hydrateRoot`; корінь потрібен, щоб наприкінці прибрати його викликом `unmount`.

Файл `spa/src/lab/f4-d01/mismatch.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f4-d01/mismatch.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Розбіжність гідратації: сервер і браузер намалювали різний текст або різний атрибут.
import { test } from "vitest";
import { ClockInRender, ClockTitle } from "./Clock";
import { hydrateAt } from "./hydrate-at";

test("час у тексті, обчислений у рендері", async () => {
  await hydrateAt(<ClockInRender />);
});

test("час лише в атрибуті title", async () => {
  await hydrateAt(<ClockTitle />);
});
```

```text
$ npx vitest run src/lab/f4-d01/mismatch.test.tsx --reporter=verbose --disable-console-intercept
HTML із сервера:       <p class="clock">Зараз <!-- -->10:00:00</p>
DOM після гідратації:  <p class="clock">Зараз 10:00:02</p>
абзац той самий вузол DOM: false
onRecoverableError: [
  "Hydration failed because the server rendered text didn't match the client. As a result this tree will be regenerated on the client. This can happen if a SSR-ed Client Component used:"
]
console.error: порожньо
HTML із сервера:       <p title="оновлено о 10:00:00">Годинник</p>
DOM після гідратації:  <p title="оновлено о 10:00:00">Годинник</p>
абзац той самий вузол DOM: true
onRecoverableError: не викликано
console.error: [
  "A tree hydrated but some attributes of the server rendered HTML didn't match the client properties. This won't be patched up. This can happen if a SSR-ed Client Component used:"
]
 ✓ src/lab/f4-d01/mismatch.test.tsx > час у тексті, обчислений у рендері
 ✓ src/lab/f4-d01/mismatch.test.tsx > час лише в атрибуті title
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

Перший тест — розбіжність у тексті. React викликав `onRecoverableError` з повідомленням «Hydration failed because the
server rendered text didn't match the client. As a result this tree will be regenerated on the client»: гідратація не
вдалася, і це дерево буде створено заново на клієнті. Так і сталося: абзац після гідратації — інший вузол DOM, у ньому
вже час браузера 10:00:02, і в ньому немає коментаря `<!-- -->`, бо цю розмітку створив не сервер, а браузер. Слово
«recoverable», відновлювана, означає, що React сам вийшов зі становища. Але довідник наголошує: такі помилки треба
лагодити, як будь-які інші. У кращому разі вони сповільнюють сторінку, а в гіршому обробники подій можуть опинитися не
на тих елементах.

Другий тест — розбіжність лише в атрибуті. Тут React поводиться інакше: `onRecoverableError` не викликано, є лише
рядок у `console.error`: «A tree hydrated but some attributes of the server rendered HTML didn't match the client
properties. This won't be patched up», тобто атрибути не збіглися, і це не буде виправлено. У DOM лишився атрибут
`title` із серверним часом 10:00:00, хоча браузер обчислив 10:00:02. Це прямо написано в застереженнях до
`hydrateRoot`: «There are no guarantees that attribute differences will be patched up in case of mismatches», тобто
різницю в атрибутах React не гарантує виправити. Перевіряти кожен атрибут було б надто дорого, а розбіжності рідкісні.
Отже, розбіжність в атрибуті тихо лишає на сторінці неправильне значення, і помітити її можна лише в консолі.

Довідник перелічує найчастіші причини: зайві пробіли навколо розмітки в кореневому вузлі, перевірки на кшталт `typeof
window !== 'undefined'` у рендері, браузерні функції на кшталт `window.matchMedia` у рендері і різні дані на сервері й
у браузері. Час — окремий випадок останньої причини: дані беруться з годинника, а годинник показує різне.

## Чому розбіжність то є, то немає

У jsdom ми розвели сервер і браузер на дві секунди штучно. На справжньому сервері все залежить від того, скільки мине
між рендером і гідратацією. Скрипт відкрив сторінку `/?time=render` у Chrome десять разів, потім двічі з параметром
`slow=1500`, який змушує браузерний вхід зачекати півтори секунди перед `hydrateRoot`, як на повільній мережі.
Останній рядок про клацання розберемо в розділі «SSR не означає «швидше»».

Скрипт говорить із Chrome через протокол інструментів розробника, тобто через набір команд, якими програма керує
браузером: відкрити адресу, клацнути, прочитати консоль. Команди надсилає маленький клієнт `cdp.mjs`, той самий, що в
лекції «Тести компонентів». Перед запуском мають працювати дві програми. Перша — Chrome з відкритим протоколом,
наприклад `google-chrome --headless=new --remote-debugging-port=9222`; інший порт передайте змінною `CDP_PORT`. Друга
— сервер дня `node src/lab/f4-d01/server.ts` в іншому терміналі.

Файл `spa/src/lab/f4-d01/cdp.mjs`:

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

Файл `spa/src/lab/f4-d01/chrome-ssr.mjs`, запуск з теки `spa`: `node src/lab/f4-d01/chrome-ssr.mjs`:

```js
// Сторінка із серверним рендером у справжньому Chrome: як часто з'являється розбіжність гідратації, що пише консоль і
// що робить клацання до гідратації. Перед запуском мають працювати Chrome з відкритим протоколом інструментів
// розробника і сервер дня: node src/lab/f4-d01/server.ts.
import { openPage } from './cdp.mjs'

const base = 'http://127.0.0.1:5180'
const page = await openPage()
const logs = []
page.on((m) => {
  if (m.method === 'Runtime.consoleAPICalled') {
    const a = m.params.args.map((x) => x.value ?? x.description ?? '').join(' ')
    if (!/\[vite\]|React DevTools/.test(a)) logs.push(`console.${m.params.type}: ${a.split('\n')[0]}`)
  }
  if (m.method === 'Runtime.exceptionThrown') {
    const d = m.params.exceptionDetails
    logs.push(`помилка: ${(d.exception?.description ?? d.text).split('\n')[0]}`)
  }
})
const clock = () => page.evaluate(`document.querySelector('.clock')?.textContent ?? 'немає'`)

// 1. Десять завантажень з часом у рендері: розбіжність буває лише тоді, коли між рендером на сервері й
//    гідратацією змінилася секунда.
let failed = 0
let example = ''
for (let i = 0; i < 10; i++) {
  logs.length = 0
  await page.goto(base + '/?time=render')
  await page.sleep(1500)
  const bad = logs.filter((l) => /Hydration failed|didn't match/.test(l))
  if (bad.length) { failed++; example ||= bad[0] }
}
console.log(`?time=render, 10 завантажень: розбіжність гідратації в ${failed}`)
if (example) console.log('  ' + example)

// 2. Код приходить на 1,5 с пізніше за HTML: секунда змінюється завжди.
for (const q of ['/?time=render&slow=1500', '/?time=effect&slow=1500']) {
  logs.length = 0
  await page.goto(base + q)
  await page.sleep(500)
  const early = await clock()
  await page.sleep(2500)
  console.log(`${q}: до гідратації «${early}», після «${await clock()}»`)
  for (const l of logs) console.log('  ' + l)
  if (!logs.length) console.log('  консоль порожня')
}

// 3. Клацання до гідратації: HTML на екрані, а коду ще немає.
const click = async () => {
  const [x, y] = await page.evaluate(`(() => { const r = document.querySelector('button').getBoundingClientRect(); return [r.x + 5, r.y + 5] })()`)
  for (const type of ['mousePressed', 'mouseReleased']) await page.send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 })
  await page.sleep(100)
}
await page.goto(base + '/?slow=3000')
await page.sleep(400)
const fcp = await page.evaluate(`Math.round(performance.getEntriesByName('first-contentful-paint')[0]?.startTime ?? -1)`)
await click()
const t1 = await page.evaluate(`Math.round(performance.now())`)
console.log(`?slow=3000: перший вміст на екрані о ${fcp} мс; клацання о ${t1} мс → «${await page.evaluate(`document.querySelector('button').textContent`)}»`)
await page.sleep(3500)
const hyd = await page.evaluate(`Math.round(performance.getEntriesByName('hydrated')[0]?.startTime ?? -1)`)
await click()
console.log(`  гідратацію завершено о ${hyd} мс; клацання після неї → «${await page.evaluate(`document.querySelector('button').textContent`)}»`)
await page.close()
process.exit(0)
```

```text
$ node src/lab/f4-d01/chrome-ssr.mjs
?time=render, 10 завантажень: розбіжність гідратації в 1
  помилка: Error: Hydration failed because the server rendered text didn't match the client. As a result this tree will be regenerated on the client. This can happen if a SSR-ed Client Component used:
/?time=render&slow=1500: до гідратації «Зараз 16:01:31», після «Зараз 16:01:32»
  помилка: Error: Hydration failed because the server rendered text didn't match the client. As a result this tree will be regenerated on the client. This can happen if a SSR-ed Client Component used:
  console.log: ефект ReadCounter виконався
/?time=effect&slow=1500: до гідратації «Зараз —», після «Зараз 16:01:38»
  console.log: ефект ReadCounter виконався
?slow=3000: перший вміст на екрані о 16 мс; клацання о 1330 мс → «Прочитано: 0»
  гідратацію завершено о 3022 мс; клацання після неї → «Прочитано: 1»
```

З десяти завантажень на нашому комп'ютері розбіжність з'явилася один раз. У чотирьох попередніх прогонах того самого
скрипта було 0, 1, 0 і 0 з десяти, тож від запуску до запуску це число інше. Сервер і браузер стоять на одній машині,
гідратація встигає за долі секунди, і рядок з часом до секунди найчастіше збігається. Розбіжність з'являється лише
тоді, коли між рендером і гідратацією перемикається секунда. А з затримкою в півтори секунди помилка «Hydration
failed» з'явилася одразу. Довідник каже лише, що без власних обробників React пише всі помилки в консоль; у нашому
запуску Chrome показав цю помилку в консолі як неперехоплену помилку `Error`, а не як рядок `console.error`. На
повільному телефоні вашого користувача так буде майже завжди.

Звідси практичний висновок: перевірка «у мене локально консоль чиста» нічого не доводить. Найкраще ловити таку помилку
ще до запуску, і лінтер проєкту це вміє. Ось той самий годинник без рядка, що вимикає правило:

Файл `spa/src/lab/f4-d01/lint-demo.tsx`:

```tsx
// Той самий годинник, що ClockInRender, але без рядка, який вимикає правило лінтера.
// Команда npx eslint src/lab/f4-d01/lint-demo.tsx на ньому падає навмисно.
const time = (ms: number) => new Date(ms).toISOString().slice(11, 19);

export function ClockInRender() {
  return <p className="clock">Зараз {time(Date.now())}</p>;
}
```

Той самий файл `spa/src/lab/f4-d01/lint-demo.tsx`, запуск з теки `spa`: `npx eslint src/lab/f4-d01/lint-demo.tsx | sed "s|$PWD/||"`:

```text
$ npx eslint src/lab/f4-d01/lint-demo.tsx | sed "s|$PWD/||"

src/lab/f4-d01/lint-demo.tsx
  6:43  error  Error: Cannot call impure function during render

`Date.now` is an impure function. Calling an impure function can produce unstable results that update unpredictably when the component happens to re-render. (https://react.dev/reference/rules/components-and-hooks-must-be-pure#components-and-hooks-must-be-idempotent).

src/lab/f4-d01/lint-demo.tsx:6:43
  4 |
  5 | export function ClockInRender() {
> 6 |   return <p className="clock">Зараз {time(Date.now())}</p>;
    |                                           ^^^^^^^^^^ Cannot call impure function
  7 | }
  8 |  react-hooks/purity

✖ 1 problem (1 error, 0 warnings)
```

Правило `react-hooks/purity` з плагіна `eslint-plugin-react-hooks` 7 називає `Date.now` нечистою функцією: її
результат змінюється від виклику до виклику, а компонент, як ви знаєте з дня «Чистота й дерево», має давати однаковий
результат за однакових вхідних даних. Серверний рендер робить цю вимогу жорсткішою: тепер рендер виконується двічі, на
різних машинах, і результати мають збігтися. Тому в `Clock.tsx` навмисні помилки дослідів позначено рядком
`eslint-disable-next-line` з поясненням.

## Три способи полагодити

Перший спосіб план дня називає прямо: перенести час в ефект. Ефекти не виконуються на сервері, тож перший рендер у
браузері дасть те саме, що сервер, а справжній час з'явиться одразу після гідратації. Довідник у розділі `Handling
different client and server content` називає це рендером у два проходи. Другий спосіб — атрибут
`suppressHydrationWarning`. Третій новий у React 19.3: `use(browser())` позначає компонент, який рендериться лише в
браузері.

Файл `spa/src/lab/f4-d01/fixes.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f4-d01/fixes.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Три способи прибрати розбіжність: час в ефекті, suppressHydrationWarning і компонент лише для браузера.
import { test } from "vitest";
import { ClockBrowserOnly, ClockInEffect, ClockSuppressed } from "./Clock";
import { hydrateAt } from "./hydrate-at";

test("час в ефекті", async () => {
  await hydrateAt(<ClockInEffect />);
});

test("suppressHydrationWarning", async () => {
  await hydrateAt(<ClockSuppressed />);
});

test("use(browser()) під межею Suspense", async () => {
  await hydrateAt(<ClockBrowserOnly />);
});
```

```text
$ npx vitest run src/lab/f4-d01/fixes.test.tsx --reporter=verbose --disable-console-intercept
HTML із сервера:       <p class="clock">Зараз <!-- -->—</p>
DOM після гідратації:  <p class="clock">Зараз <!-- -->10:00:02</p>
абзац той самий вузол DOM: true
onRecoverableError: не викликано
console.error: порожньо
HTML із сервера:       <p class="clock">Зараз <!-- -->10:00:00</p>
DOM після гідратації:  <p class="clock">Зараз <!-- -->10:00:00</p>
абзац той самий вузол DOM: true
onRecoverableError: не викликано
console.error: порожньо
HTML із сервера:       <!--$!--><template data-dgst="" data-msg="Switched to client rendering because a component requested it." data-cstck="…"></template><p class="clock">Зараз —</p><!--/$-->
DOM після гідратації:  <p class="clock">Зараз 10:00:02</p>
абзац той самий вузол DOM: false
onRecoverableError: не викликано
console.error: порожньо
 ✓ src/lab/f4-d01/fixes.test.tsx > час в ефекті
 ✓ src/lab/f4-d01/fixes.test.tsx > suppressHydrationWarning
 ✓ src/lab/f4-d01/fixes.test.tsx > use(browser()) під межею Suspense
 Test Files  1 passed (1)
      Tests  3 passed (3)
```

**Час в ефекті.** Сервер віддав «Зараз —», перший рендер браузера дав те саме, тож гідратація пройшла без помилок і
без нових вузлів. Потім ефект поставив стан, і в абзаці з'явився час браузера 10:00:02. Ціна — додатковий рендер
одразу після гідратації і мить, коли людина бачить прочерк. Довідник попереджає про це: такий підхід робить гідратацію
повільнішою, і різка зміна вмісту відразу після неї може здатися людині дивною. У `ClockInEffect` ефект ще й запускає
таймер, тож годинник далі йде щосекунди.

**`suppressHydrationWarning`.** Помилки немає, але в абзаці лишився серверний час 10:00:00. Атрибут не лагодить
розбіжність, а лише просить React мовчати про неї, і текст сервера лишається на сторінці до наступного рендеру.
Довідник дозволяє його лише для одного елемента, чий текст чи атрибут неминуче різний, наприклад часова мітка, і лише
на один рівень вглиб. Для годинника, що має показувати правильний час, це не рішення.

**`use(browser())`.** `use` — функція React, що читає значення ресурсу, наприклад проміса, і разом з `<Suspense>` вміє
зупинити рендер компонента, доки значення немає. Функція `browser` з `react-dom` повертає значення, яке передають саме
в `use`. На сервері такий компонент зупиняє рендер, і React кладе в HTML запасний вміст найближчої межі `<Suspense>`:
у виводі це «Зараз —» між мітками `<!--$!-->` і `<!--/$-->`. Перед ним стоїть порожній `<template>` з поясненням
«Switched to client rendering because a component requested it», тобто рендер переведено на клієнт на прохання
компонента. У браузері `use(browser())` повертає `undefined`, і React малює компонент звичайним рендером, з часом
браузера. Довідник називає дві умови: такий виклик має стояти всередині межі `<Suspense>`, інакше серверний рендер не
вдасться, і його не кидають через `throw`, а передають у `use`. Цей спосіб підходить, коли компонентові потрібні
браузерні дані, як-от `localStorage`, і показувати його на сервері немає сенсу.

Атрибут `data-cstck` у виводі ми скоротили: під час розробки React кладе туди стек компонентів зі шляхами до ваших
файлів. Це зручно для пошуку помилки, але такий HTML не варто віддавати назовні. Продакшн-збірка React цих подробиць
не додає.

## SSR не означає «швидше»

Пастка дня в плані — вважати серверний рендер швидшим. Довідник у попередженні до `hydrateRoot` пише чесно: «Server
rendering creates an illusion that the app loads faster by showing the HTML snapshot of its output», тобто серверний
рендер створює ілюзію швидшого завантаження, показуючи знімок HTML. Останній рядок виводу Chrome вище це вимірює.
Сторінку відкрито з `slow=3000`: код приходить на три секунди пізніше за HTML.

Перший вміст з'явився на екрані через 16 мс від початку завантаження: це HTML з сервера. Через 1330 мс скрипт клацнув
кнопку «Прочитано», і нічого не сталося, кнопка лишилася «Прочитано: 0». Гідратація завершилася лише о 3022 мс; мітку
`hydrated` у журнал продуктивності браузера ставить ефект у `App.tsx`. Клацання після цього дало «Прочитано: 1». Отже,
майже три секунди людина бачила справжню на вигляд кнопку, яка не працювала. Клацання за цей час пропало безслідно:
коли код React ще не завантажився, ніхто не слухає подій, і повторити їх потім нікому.

Серверний рендер виграє час до першого вмісту на екрані і дає текст пошуковикам. Але час до відповіді на дії він не
скорочує, бо код однаково має завантажитися й виконатися, а гідратація ще й рендерить усе дерево. Щоб сторінка
відповідала раніше, потрібен менший бандл. Про це день «Розділення коду» у фазі «Продакшн».

## Файли дослідів

Усі файли лекції лежать у теці `spa/src/lab/f4-d01/`, тобто в теці дослідів сьогоднішнього дня у вашому проєкті `spa`.
Команди запускайте з теки `spa`. Нових пакетів досліди не потребують: `react-dom/server` входить у пакет `react-dom`,
а Vite, Vitest і ESLint стоять у проєкті з фази 1.

## Як перевірити самому

Команди для термінала, з теки `spa`:

```bash
npx vitest run src/lab/f4-d01 --reporter=verbose --disable-console-intercept
npx tsc --noEmit -p tsconfig.app.json
npx eslint src/lab/f4-d01
node src/lab/f4-d01/server.ts
node src/lab/f4-d01/chrome-ssr.mjs
```

Перша команда запускає всі досліди лекції разом із прикладами зі сторінок `hydrateRoot` і `renderToString`, які
розбирає розбір читання. Друга перевіряє типи всього `spa/src`: `--noEmit` просить лише перевірити, нічого не
записуючи на диск, а `-p tsconfig.app.json` каже, яким файлом налаштувань користуватися. Третя запускає ESLint, тобто
лінтер, і навмисно падає на `lint-demo.tsx`. Четверта запускає сервер, а п'ята, поки працюють сервер і Chrome з
відкритим протоколом, повторює вимір розбіжності й клацання до гідратації. Відкрийте
в Chrome `http://127.0.0.1:5180/` і команду «Переглянути код сторінки»: усередині `root` стоїть бібліотека. Потім
відкрийте `http://127.0.0.1:5180/?time=render&slow=1500` з відкритою вкладкою Console інструментів розробника: там
з'явиться «Hydration failed». На `http://127.0.0.1:5180/?slow=3000` спробуйте клацнути «Прочитано», поки код не
прийшов.

## Типові хибні уявлення

**«SSR робить сторінку швидшою».** Він показує вміст раніше, але сторінка не реагує, доки не скінчилася гідратація. У
нашому вимірі вміст з'явився через 16 мс, а клацання запрацювало після 3022 мс.

**«Сервер віддає готовий застосунок».** Сервер віддає HTML без обробників і без ефектів. Застосунком він стає лише
після `hydrateRoot` у браузері, тож код компонентів однаково їде в браузер.

**«`createRoot` і `hydrateRoot` роблять те саме».** `createRoot` викидає серверний HTML і малює заново, втрачаючи
фокус, прокрутку і введене.

**«Розбіжності немає, бо в мене локально консоль чиста».** Локально гідратація встигає за долі секунди. У нашому
вимірі час у рендері дав помилку 2 рази з 50 завантажень без затримки і щоразу із затримкою 1,5 с.

**«React виправить розбіжність сам».** Текст він переробляє, викидаючи серверну розмітку, а атрибут лишає серверним і
пише лише в консоль.

**«`suppressHydrationWarning` полагодить годинник».** Він лише вимикає повідомлення. На сторінці лишається серверний
час.

## Як це проявиться далі

Завтрашній день «Стрімінг на сервері» замінить `renderToString` на `renderToPipeableStream`, що віддає HTML частинами
і не чекає найповільніших даних; межі `<Suspense>`, які сьогодні дали запасний вміст для `use(browser())`, там
вирішуватимуть, що прийде першим. Післязавтра день «Серверні компоненти» покаже компоненти, код яких у браузер не їде
зовсім, і тоді стане видно, чим вони відрізняються від сьогоднішнього SSR. План Next.js починає саме з цих трьох днів:
Next.js робить серверний рендер і гідратацію за вас, а помилка «Hydration failed» там та сама.

## Перевірте себе

**1. Що бачить пошуковий робот, який не виконує JavaScript, на сторінці SPA і на сторінці із серверним рендером?**

<details><summary>Відповідь</summary>

На SPA — порожній `<div id="root"></div>` і тег `<script>`, жодного тексту. На сторінці із серверним рендером — увесь
вміст: заголовок, список книжок, кнопку.

</details>

**2. Чого немає в HTML, який повертає `renderToString`?**

<details><summary>Відповідь</summary>

Обробників подій, результатів ефектів і змін стану: функції не перетворюються на текст, ефекти на сервері не
виконуються, а стан має початкове значення.

</details>

**3. Що робить React під час гідратації?**

<details><summary>Відповідь</summary>

Рендерить те саме дерево в браузері, зіставляє результат з наявними вузлами DOM, навішує на них обробники, не
створюючи нових, а потім запускає ефекти.

</details>

**4. Чому сторінку з серверним HTML не оживляють через `createRoot`?**

<details><summary>Відповідь</summary>

`createRoot` видаляє серверний HTML і створює вузли заново: це повільніше, скидає фокус і прокрутку і може загубити
введене. У досліді заголовок після `createRoot` став іншим вузлом.

</details>

**5. Чим розбіжність у тексті відрізняється від розбіжності в атрибуті?**

<details><summary>Відповідь</summary>

На текст React викликає `onRecoverableError` і створює дерево заново в браузері, тож на сторінці опиняється значення
браузера. На атрибут він лише пише в `console.error` і лишає серверне значення.

</details>

**6. Чому годинник у рендері на локальному сервері майже не дає помилки, а на повільній мережі дає щоразу?**

<details><summary>Відповідь</summary>

Помилка з'являється, лише коли між рендером на сервері й гідратацією змінилася секунда. Локально гідратація встигає за
долі секунди, а з затримкою 1,5 с секунда змінюється завжди.

</details>

**7. Людина клацнула кнопку, поки код ще не завантажився. Що станеться?**

<details><summary>Відповідь</summary>

Нічого: обробників ще немає, і клацання пропадає. У нашому вимірі клацання о 1330 мс лишило «Прочитано: 0», а після
гідратації о 3022 мс клацання спрацювало.

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| SPA | застосунок з однієї сторінки: сервер віддає майже порожній HTML, а екрани малює JavaScript у браузері |
| серверний рендер, SSR | виклик компонентів на сервері, щоб відіслати браузеру готовий HTML |
| `renderToString` | функція `react-dom/server`, що перетворює дерево компонентів на рядок HTML |
| гідратація | крок у браузері, на якому React бере серверний HTML під керування й навішує обробники |
| `hydrateRoot` | функція `react-dom/client`, що гідратує серверний HTML у вказаному вузлі |
| розбіжність гідратації | різниця між HTML сервера і першим рендером у браузері |
| `onRecoverableError` | параметр кореня, функція, яку React викликає на помилки, після яких він відновився сам |
| `suppressHydrationWarning` | атрибут, що вимикає повідомлення про розбіжність для одного елемента |
| `use(browser())` | виклик, що позначає компонент лише для браузера; на сервері замість нього йде запасний вміст `<Suspense>` |
| режим middleware | режим Vite, у якому він не запускає свого сервера, а стає обробником запитів у вашому |
| пошуковий робот | програма пошуковика, що обходить сторінки й запам'ятовує їхній текст |

## Що читати далі

- [Розбір читання до цього дня](../reading/f4-d01-reading.md): що саме написано на сторінках `hydrateRoot`,
  `renderToString` і `Server React DOM APIs` довідника React, з дослівним запуском прикладу `Hydrating server-rendered
  HTML` зі сторінки `hydrateRoot`.

---

Лекцію написано для цього плану. Вона спирається на документацію React 19 і Vite 8 та на власні запуски, описані поруч
із кожним результатом. Тексти переказано своїми словами, а права на них належать їхнім авторам.
