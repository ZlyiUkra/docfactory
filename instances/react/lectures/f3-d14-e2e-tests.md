# Лекція. Фаза 3, день 14. Наскрізні тести

Два попередні дні тести показували один компонент у jsdom, імітації браузера всередині Node, а мережу підробляла
бібліотека MSW. Такі тести швидкі, але вони не бачать того, що бачить людина: справжнього браузера, зібраного
застосунку, справжніх запитів до сервера, переходів між сторінками. Сьогодні з'являється тест, який перевіряє саме це.
Він відкриває справжній Chromium, заходить на зібраний застосунок і проходить сценарій від початку до кінця так, як
пройшла б людина. Такий тест називають **наскрізним**. Скільки займає кожна частина, сказано в розділі «Як читати цю
лекцію».

Числа й вивід у лекції отримано на Playwright 1.66.0 з Chromium 160 у режимі без вікна, React 19.3.1, React Router
8.5.3, Vite 8.3.6 і Node 24.22.0. Trace Viewer, переглядач трасувань Playwright, ми відкривали в Chrome 158 без вікна.

Практика дня — наскрізний тест застосунку нотаток угод: вхід, створення нотатки, нотатка в списку, вихід. Щоб не
показувати розв'язку, лекція бере домашню бібліотеку: каталог книжок і сторінку «Додати книжку».

**Після лекції ви зможете пояснити:**

- чим наскрізний тест відрізняється від тесту компонента і чого він не замінює;
- як поставити Playwright і його браузер і скільки це займає;
- як `webServer` у налаштуваннях збирає застосунок і запускає сервер перед тестами;
- чому в адресі сервера краще писати `127.0.0.1`, а не `localhost`;
- що таке локатор і чому Playwright шукає елементи тими самими ролями й підписами, що й Testing Library;
- як дії й перевірки Playwright чекають самі і чому `waitForTimeout` робить тест і повільним, і нестабільним;
- чому кожен тест починається з чистого браузера;
- як прочитати трасування тесту, що впав, і знайти крок, де зламалося.

## Як читати цю лекцію

Лекція довга, тому її поділено на дві частини. Кожна частина розрахована на один підхід і закінчується дослідом, який
можна запустити. Між частинами можна зупинитися на годину чи на день: друга починає з кількох речень про те, що з
першої для неї потрібне. Перша частина закінчується розділом «Що винести з частини» з кількома твердженнями, які варто
забрати з собою, і короткою зупинкою із запитаннями лише за цією частиною. Друга частина закінчується запитаннями за
всю лекцію.

Час у таблиці пораховано за обсягом тексту, по тисячі символів за хвилину, з округленням до п'яти хвилин угору. У час
першої частини входить вступ лекції і цей розділ, у час другої розділи від «Як перевірити самому» до кінця. Запуск
дослідів іде понад цей час.

| Частина | Назва | Про що вона | Час | Що ви вмієте після неї |
|---|---|---|---|---|
| 1 | Playwright і перший тест | що бачить наскрізний тест; встановлення; застосунок досліду; `webServer` і `127.0.0.1`; перший тест і локатори; Vitest поруч із Playwright | 25 хвилин | поставити Playwright, запустити сервер перед тестами і написати перший сценарій локаторами за роллю |
| 2 | Очікування, ізоляція і трасування | дії й перевірки, що чекають самі; пропущений `await`; пастка `waitForTimeout`; чистий браузер для кожного тесту; зламаний маршрут; режими трасування; Trace Viewer; запитання за всю лекцію | 30 хвилин | писати тест без фіксованих пауз і знайти в трасуванні крок, на якому тест упав |

**Разом на всю лекцію:** 55 хвилин.

## Частина 1 з 2. Playwright і перший тест

Ця частина ставить Playwright, збирає застосунок досліду, налаштовує сервер перед тестами і проходить перший сценарій.
З попередніх днів знадобляться маршрути з лоадером і дією з днів «Маршрути» і «Лоадери й дії маршруту» та запити за
роллю й назвою з дня «Тести компонентів».

## Що бачить наскрізний тест

Тест компонента з дня «Тести компонентів» перевіряв форму в jsdom. Та лекція пояснила межу: jsdom не розкладає
сторінку, не застосовує CSS і не має справжньої мережі. Тест компонента не помітить, що кнопку перекрив інший блок, що
збірка зламалася через помилку в налаштуваннях Vite, що сервер повертає не той формат, або що посилання веде на
адресу, якої немає серед маршрутів.

Наскрізний тест бачить усе це, бо працює з тим самим, з чим працює людина. Він запускає справжній браузер, відкриває
застосунок, зібраний командою `vite build`, і клацає, набирає, переходить сторінками. Запити йдуть справжньою мережею
до сервера, який віддає збірку.

Ціна — швидкість і точність діагнозу. Один наскрізний тест іде секунди, а не мілісекунди, і коли він падає, причина
може бути будь-де в ланцюжку. Тому наскрізних тестів пишуть небагато: на головні сценарії, без яких застосунок не має
сенсу. Перевірку кожного стану кожного компонента лишають тестам компонентів.

## Ставимо Playwright

**Playwright** — бібліотека, яка керує справжніми браузерами Chromium, Firefox і WebKit, і запускач тестів до неї.
Ставлять дві речі: пакет із запускачем тестів і сам браузер.

Команди для термінала, з теки `spa`:

```bash
npm install --save-dev @playwright/test
npx playwright install chromium
```

У нашому запуску перша команда поставила Playwright 1.66.0. Друга завантажила два браузери: Chromium і Chrome Headless
Shell, тобто окрему збірку Chromium лише для роботи без вікна. Вони лягли не в проєкт, а в спільну теку
`~/.cache/ms-playwright` і зайняли разом близько 720 МБ: 424 МБ Chromium і 291 МБ Headless Shell. Сервер документації
`playwright-docs` тримає документацію до версії 1.64, а `npm` уже ставить 1.66; сторінки, які розбирає день, від цього
не змінилися.

## Застосунок досліду

Застосунок бібліотеки має дві сторінки. Каталог показує список книжок, який дає лоадер маршруту. Сторінка «Додати
книжку» має форму, а дія маршруту відправляє книжку на сервер і переводить людину назад до каталогу. Сторінки лежать в
окремому файлі:

Файл `spa/src/lab/f3-d14/pages.tsx`:

```tsx
// Сторінки бібліотеки: оболонка з навігацією, каталог і форма «Додати книжку».
import { Form, Link, Outlet, useLoaderData } from "react-router";

export type Book = { id: number; title: string };

export function Layout() {
  return (
    <main>
      <h1>Домашня бібліотека</h1>
      <nav>
        <Link to="/">Каталог</Link> · <Link to="/books/new">Додати книжку</Link>
      </nav>
      <Outlet />
    </main>
  );
}

export function Catalog() {
  const books = useLoaderData() as Book[];
  return (
    <ul aria-label="Каталог">
      {books.map((book) => (
        <li key={book.id}>{book.title}</li>
      ))}
    </ul>
  );
}

export function NewBook() {
  return (
    <Form method="post">
      <label htmlFor="title">Назва</label>
      <input id="title" name="title" required />
      <button type="submit">Зберегти</button>
    </Form>
  );
}
```

Маршрути з'єднують сторінки з лоадером і дією. Змінна збірки `VITE_BROKEN_ROUTE` знадобиться в розділі «Ламаємо
маршрут»: з нею сторінка додавання опиниться за іншою адресою, а посилання вестиме на стару. Змінну читає вираз
`import.meta.env.VITE_BROKEN_ROUTE`: під час збирання Vite кладе в об'єкт `import.meta.env` змінні середовища, назви
яких починаються з `VITE_`. Якщо змінної немає, значення `undefined`, і умова вибирає `books/new`.

Файл `spa/src/lab/f3-d14/routes.tsx`:

```tsx
// Маршрути бібліотеки в режимі Data Mode: каталог із лоадером і сторінка «Додати книжку» з дією.
// Змінна збірки VITE_BROKEN_ROUTE дає зламаний варіант: сторінка додавання живе за іншою адресою,
// а посилання веде на стару, як буває після необережного перейменування.
import { redirect, type RouteObject } from "react-router";
import { Catalog, Layout, NewBook } from "./pages";

const NEW_PATH = import.meta.env.VITE_BROKEN_ROUTE ? "books/add" : "books/new";

export const routes: RouteObject[] = [
  {
    path: "/",
    Component: Layout,
    children: [
      { index: true, Component: Catalog, loader: () => fetch("/api/books").then((response) => response.json()) },
      {
        path: NEW_PATH,
        Component: NewBook,
        action: async ({ request }) => {
          const title = String((await request.formData()).get("title"));
          await fetch("/api/books", { method: "POST", body: JSON.stringify({ title }) });
          return redirect("/");
        },
      },
    ],
  },
];
```

У дії маршруту `request.formData()` читає поля надісланої форми, а `redirect("/")` переводить людину на каталог, як у
дні «Лоадери й дії маршруту».

Сервер вигаданий: проміжна ланка сервера Vite тримає список книжок у пам'яті й відповідає на `/api/books`. Проміжна
ланка сервера — це функція, яку сервер кличе на кожен запит: вона або відповідає сама, або передає запит далі
викликом `next()`. Нову книжку цей сервер зберігає з затримкою, як повільний справжній сервер. Затримка знадобиться в
розділі «Пастка дня: `waitForTimeout`».

Файл `spa/src/lab/f3-d14/api-plugin.ts`:

```ts
// Вигаданий сервер каталогу для npx vite preview: список книжок у пам'яті процесу. Каталог він
// віддає через 200 мс, а нову книжку зберігає через SAVE_MS мілісекунд, як повільний сервер.
import type { Connect, Plugin } from "vite";

export function libraryApi(saveMs: number): Plugin {
  const books = [{ id: 1, title: "Лісова пісня" }];
  const middleware: Connect.NextHandleFunction = (req, res, next) => {
    if (req.url !== "/api/books") return next();
    const send = (status: number, body: unknown, delay: number) =>
      setTimeout(() => {
        res.statusCode = status;
        res.setHeader("Content-Type", "application/json");
        res.end(JSON.stringify(body));
      }, delay);
    if (req.method === "GET") return send(200, books, 200);
    let text = "";
    req.on("data", (chunk) => (text += chunk));
    req.on("end", () => {
      const book = { id: books.length + 1, title: String(JSON.parse(text).title) };
      books.push(book);
      send(201, book, saveMs);
    });
  };
  return {
    name: "library-api",
    configureServer: (server) => void server.middlewares.use(middleware),
    configurePreviewServer: (server) => void server.middlewares.use(middleware),
  };
}
```

Тип `Connect.NextHandleFunction` описує саме таку функцію з запитом `req`, відповіддю `res` і `next`. Тіло запиту
`POST` приходить шматками, тож код збирає їх подіями `data` і розбирає, коли прийшла подія `end`. `configureServer` і
`configurePreviewServer` ставлять цю ланку і в сервер розробки, і в `vite preview`. Слово `void` перед викликом лише
каже, що повернене значення не потрібне.

Файл `spa/src/lab/f3-d14/vite.library.config.ts`:

```ts
// Налаштування Vite для застосунку бібліотеки: корінь — тека досліду, збірка в spa/dist/lab-f3-d14.
// Скільки мілісекунд сервер зберігає книжку, задає змінна середовища SAVE_MS, за замовчуванням 800.
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { libraryApi } from "./api-plugin.ts";

export default defineConfig({
  root: "src/lab/f3-d14",
  plugins: [react(), libraryApi(Number(process.env.SAVE_MS ?? 800))],
  build: { outDir: "../../../dist/lab-f3-d14", emptyOutDir: true },
});
```

`root` — тека, у якій Vite шукає `index.html`. `build.outDir` каже, куди класти збірку; шлях рахується від `root`.
`emptyOutDir: true` дозволяє Vite очищати теку збірки, хоча вона лежить поза `root`. `Number(process.env.SAVE_MS ??
800)` бере затримку зі змінної середовища `SAVE_MS` або 800, якщо змінної немає.

Файли `main.tsx` і `index.html` звичайні: перший створює маршрутизатор із цих маршрутів, другий підключає перший.

Файл `spa/src/lab/f3-d14/main.tsx`:

```tsx
// Вхід застосунку бібліотеки: маршрутизатор із маршрутами з routes.tsx.
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { createBrowserRouter } from "react-router";
import { RouterProvider } from "react-router/dom";
import { routes } from "./routes";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <RouterProvider router={createBrowserRouter(routes)} />
  </StrictMode>,
);
```

Файл `spa/src/lab/f3-d14/index.html`:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <title>Домашня бібліотека</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="./main.tsx"></script>
  </body>
</html>
```

## Налаштування: сервер перед тестами

Playwright читає налаштування з файла `playwright.config.ts`:

Файл `spa/src/lab/f3-d14/playwright.config.ts`:

```ts
// Налаштування Playwright для дослідів лекції. Перед тестами webServer збирає застосунок і
// запускає npx vite preview на порту 4177; тести відкривають його в Chromium без вікна.
// Трасування зберігається лише для тестів, що впали.
import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: ".",
  testMatch: "*.e2e.ts",
  outputDir: "./test-results",
  reporter: "list",
  use: { baseURL: "http://127.0.0.1:4177", trace: "retain-on-failure" },
  webServer: {
    command:
      "npx vite build --config src/lab/f3-d14/vite.library.config.ts && " +
      "npx vite preview --config src/lab/f3-d14/vite.library.config.ts --port 4177 --strictPort",
    cwd: "../../..",
    url: "http://127.0.0.1:4177",
    reuseExistingServer: false,
  },
});
```

`testDir` і `testMatch` кажуть, де шукати тести: у цій теці, у файлах, що закінчуються на `.e2e.ts`. Чому не звичний
`.spec.ts`, пояснює розділ «Vitest і Playwright в одному проєкті».

`webServer` запускає сервер перед тестами. Сторінка `Web server` документації Playwright описує його поля. `command` —
команда, що запускає сервер. Тут вона спершу збирає застосунок, а потім запускає `vite preview`, тож тести завжди
бачать свіжу збірку. `cwd` — тека, з якої запускати команду; за замовчуванням це тека файла налаштувань, а наші
команди мають іти з теки `spa`, на три рівні вище. `url` — адреса, на яку Playwright стукає, доки сервер не
відповість; лише тоді починаються тести. `reuseExistingServer: false` вимагає свого сервера: якщо порт уже зайнято,
запуск зупиниться з помилкою. У самій команді `&&` запускає другу частину лише тоді, коли перша завершилася успішно, а
`--strictPort` каже `vite preview` не шукати іншого порту, якщо 4177 зайнятий, а впасти.

`use.baseURL` — адреса, від якої рахуються відносні адреси в тестах: `page.goto("/")` відкриє
`http://127.0.0.1:4177/`. `use.trace` вирішує, коли записувати трасування; ним займається розділ «Коли записувати
трасування».

Адреса `127.0.0.1` замість `localhost` стоїть тут не випадково. Перша версія налаштувань мала `localhost`, і запуск
одного тесту тривав 24,1 с, з яких сам тест ішов 1,9 с. З `127.0.0.1` той самий запуск зайняв 5,7 с. Сервер Vite у
нашому проєкті слухає лише адресу IPv4, `127.0.0.1`. Схоже, Node спершу пробував `localhost` як адресу IPv6, `::1`, де
ніхто не слухає, і Playwright довго чекав, доки сервер «з'явиться». Перевірити, яку адресу слухає сервер, можна
командою `ss -ltn` під Linux.

## Перший тест

Сценарій: відкрити каталог, перейти на сторінку додавання, зберегти книжку, побачити її в каталозі.

Файл `spa/src/lab/f3-d14/add-book.e2e.ts`, запуск з теки `spa`: `npx playwright test --config src/lab/f3-d14/playwright.config.ts add-book`:

```ts
// Наскрізний сценарій: відкрити каталог, перейти на сторінку додавання, зберегти книжку і
// побачити її в каталозі. Кожна перевірка expect сама чекає до 5 секунд.
import { expect, test } from "@playwright/test";

test("нова книжка з'являється в каталозі", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("list", { name: "Каталог" })).toContainText("Лісова пісня");

  await page.getByRole("link", { name: "Додати книжку" }).click();
  await page.getByLabel("Назва").fill("Кобзар");
  await page.getByRole("button", { name: "Зберегти" }).click();

  await expect(page).toHaveURL("/");
  await expect(page.getByRole("listitem").filter({ hasText: "Кобзар" })).toBeVisible();
});
```

```text
$ npx playwright test --config src/lab/f3-d14/playwright.config.ts add-book
Running 1 test using 1 worker

  ✓  1 src/lab/f3-d14/add-book.e2e.ts:5:1 › нова книжка з'являється в каталозі (2.0s)

  1 passed (6.1s)
```

Розберемо, з чого він складається.

`test` і `expect` імпортують з `@playwright/test`. Функція тесту отримує об'єкт `page`: сторінку браузера, яку
Playwright створив для цього тесту. `page.goto("/")` відкриває адресу й чекає, доки сторінка завантажиться.

`page.getByRole("link", { name: "Додати книжку" })` — це **локатор**, тобто опис того, як знайти елемент. Сам локатор
ще нічого не шукає. Пошук відбувається тоді, коли з локатором щось роблять: клацають, заповнюють, перевіряють. Розділ
`Quick Guide` сторінки `Locators` документації Playwright перелічує рекомендовані локатори: `getByRole`, `getByText`,
`getByLabel`, `getByPlaceholder`, `getByAltText`, `getByTitle` і `getByTestId`. Це ті самі запити, що й у Testing
Library з дня «Тести компонентів», і з тієї самої причини. Розділ `Locate by role` пише, що пошук за роллю відображає,
як сторінку сприймають люди і допоміжні технології, і радить ставити його першим.

`fill` заповнює поле, `click` клацає. `expect(page).toHaveURL("/")` перевіряє адресу сторінки, а
`expect(локатор).toBeVisible()` — що елемент видно. `filter({ hasText: "Кобзар" })` лишає з усіх пунктів списку лише
той, у тексті якого є «Кобзар». Перед кожним `expect` стоїть `await`: як пояснить розділ
«Перевірки, що чекають самі», ці перевірки чекають і повертають обіцянку.

Тест пройшов за 2,0 с, а весь запуск зі збіркою й сервером за 6,1 с. Ці числа від запуску до запуску трохи інші:
повторний запуск дав 1,8 с і 4,6 с. Слово `add-book` наприкінці команди — фільтр: Playwright запускає лише файли, у
назві яких воно є.

## Vitest і Playwright в одному проєкті

Запускач Playwright за замовчуванням шукає тести у файлах `*.spec.ts` і `*.test.ts`. Але Vitest шукає тести у файлах
із тими самими словами, і якщо файл Playwright лежить у `src`, Vitest спробує запустити і його. Ось що буде, якщо
покласти приклад зі сторінки `Writing tests` у файл `example.spec.ts` і запустити Vitest:

Приклад лежить у файлі `docs/example.e2e.ts`, який показує розбір читання. Команда нижче копіює його у файл із
назвою `example.spec.ts`, запускає на копії Vitest і прибирає копію.

Сам приклад показано в розборі читання; запуск з теки `spa`: `cp src/lab/f3-d14/docs/example.e2e.ts
src/lab/f3-d14/docs/example.spec.ts && npx vitest run src/lab/f3-d14/docs/example.spec.ts; rm
src/lab/f3-d14/docs/example.spec.ts`:

```text
$ cp src/lab/f3-d14/docs/example.e2e.ts src/lab/f3-d14/docs/example.spec.ts && npx vitest run src/lab/f3-d14/docs/example.spec.ts; rm src/lab/f3-d14/docs/example.spec.ts
 ❯ src/lab/f3-d14/docs/example.spec.ts (0 test)
⎯⎯⎯⎯⎯⎯ Failed Suites 1 ⎯⎯⎯⎯⎯⎯⎯
 FAIL  src/lab/f3-d14/docs/example.spec.ts [ src/lab/f3-d14/docs/example.spec.ts ]
Error: Playwright Test did not expect test() to be called here.
Most common reasons include:
- You are calling test() in a configuration file.
- You are calling test() in a file that is imported by the configuration file.
- You have two different versions of @playwright/test. This usually happens
  when one of the dependencies in your package.json depends on @playwright/test.
- You are calling test() from an async test.describe() block. Only sync ones are supported.
 ❯ _TestTypeImpl._currentSuite node_modules/playwright/lib/common/index.js:2362:13
 ❯ _TestTypeImpl._createTest node_modules/playwright/lib/common/index.js:2376:24
 ❯ node_modules/playwright/lib/common/index.js:1266:12
 ❯ src/lab/f3-d14/docs/example.spec.ts:3:1
      1| import { test, expect } from '@playwright/test';
      2|
      3| test('has title', async ({ page }) => {
       | ^
      4|   await page.goto('https://playwright.dev/');
      5|
⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯[1/1]⎯
 Test Files  1 failed (1)
      Tests  no tests
```

Функцію `test` з `@playwright/test` можна викликати лише всередині запускача Playwright, і Vitest упав на першому ж
тесті. Розв'язків два: класти наскрізні тести в окрему теку і виключити її з Vitest налаштуванням `test.exclude`, або
давати їм назви, яких Vitest не шукає. У цьому плані наскрізні тести мають закінчення `.e2e.ts`, а налаштування
Playwright шукають саме його через `testMatch`. Тоді `npx vitest run` для всього проєкту лишається зеленим.

## Файли дослідів

Кожен приклад коду в цій лекції є цілим файлом. Над кожним блоком коду написано, куди його покласти. Усі файли лежать
у теці `spa/src/lab/f3-d14/`, тобто в теці дослідів сьогоднішнього дня у вашому проєкті `spa`. Команди запускайте з
теки `spa`. Досліди потребують пакета `@playwright/test` і браузера Chromium, які ставлять команди з розділу «Ставимо
Playwright».

Playwright складає результати тестів, що впали, у теку `test-results` поруч із налаштуваннями. Ця тека не потрібна в
репозиторії: додайте рядок `test-results/` у файл `.gitignore` теки `spa`.

## Що винести з частини 1

- Наскрізний тест відкриває справжній браузер на зібраному застосунку і проходить сценарій так, як людина; таких
  тестів пишуть небагато, лише на головні сценарії.
- `webServer` у налаштуваннях збирає застосунок і запускає сервер до тестів; адреса `127.0.0.1` позбавляє зайвого
  очікування, коли сервер слухає лише IPv4.
- Локатор лише описує, як знайти елемент; шукають за тими самими ролями й підписами, що й у Testing Library.
- Наскрізні тести мають закінчення `.e2e.ts`, щоб Vitest їх не запускав.

## Зупинка після частини 1: перевірте себе

**1. Чому в `use.baseURL` і `webServer.url` стоїть `127.0.0.1`, а не `localhost`?**

<details><summary>Відповідь</summary>

Сервер Vite слухав лише адресу IPv4. З `localhost` запуск чекав сервер зайві секунди, найімовірніше тому, що спершу
пробував адресу IPv6 `::1`, де ніхто не слухає: 24,1 с проти 5,7 с.

</details>

**2. Що робить `webServer` перед тестами і що станеться, якщо порт 4177 уже зайнятий?**

<details><summary>Відповідь</summary>

Збирає застосунок і запускає `vite preview`, а тести починає, щойно адреса з `url` відповіла. З
`reuseExistingServer: false` і `--strictPort` зайнятий порт зупиняє запуск з помилкою.

</details>

**3. Що станеться, якщо назвати наскрізний тест `add-book.spec.ts` і запустити `npx vitest run`?**

<details><summary>Відповідь</summary>

Vitest знайде файл за словом `.spec.` і спробує його запустити, а `test` з `@playwright/test` впаде з «Playwright Test
did not expect test() to be called here».

</details>


## Частина 2 з 2. Очікування, ізоляція і трасування

Ця частина пояснює, як дії й перевірки Playwright чекають самі, чому фіксована пауза — пастка, чому кожен тест
починається з чистого браузера і як знайти причину падіння в трасуванні. З першої частини знадобляться застосунок
бібліотеки з повільним сервером, налаштування `playwright.config.ts` і тест `add-book.e2e.ts`.

## Дії, що чекають самі

Сторінка `Writing tests` документації Playwright починається з того, що тест робить дві речі: діє і перевіряє стан.
Там же сказано, що Playwright перед кожною дією сам чекає, доки виконаються **перевірки придатності**, тож ручні паузи
не потрібні.

Сторінка `Auto-waiting` пояснює, які це перевірки. Для `click` Playwright переконується, що локатор знаходить рівно
один елемент, що елемент видно, що він стоїть на місці і не анімується, що його не перекрито іншим елементом, тобто
клацання дійде саме до нього, і що він увімкнений. Поки хоч одна умова не виконана, Playwright чекає. Якщо умови не
виконалися за відведений час, дія падає з помилкою.

Перша умова, «рівно один елемент», має назву в документації. Розділ `Strictness` сторінки `Locators` пояснює, що
локатори суворі: дія над локатором, який знайшов кілька елементів, кидає помилку. Це схоже на правило `getBy...` з
Testing Library: два елементи там, де очікували один, — помилка, а не вибір першого навмання. Якщо ж елемента ще
немає, дія не падає одразу, а чекає, доки він з'явиться.

## Перевірки, що чекають самі

Сторінка `Assertions` ділить перевірки на дві групи. **Перевірки, що повторюються**, пишуть як `await
expect(локатор).щось()`: вони перевіряють знову і знову, доки умова не виконається або не мине час. Сторінка
`Timeouts` каже, що цей час за замовчуванням 5 секунд, окремо від часу всього тесту, який за замовчуванням 30 секунд.
Ось ті, що знадобляться найчастіше:

| Перевірка | Що перевіряє |
|---|---|
| `await expect(locator).toBeVisible()` | елемент видно |
| `await expect(locator).toHaveText(текст)` | текст елемента збігається |
| `await expect(locator).toContainText(текст)` | текст елемента містить рядок |
| `await expect(locator).toHaveValue(значення)` | значення поля |
| `await expect(locator).toHaveCount(n)` | локатор знаходить рівно n елементів |
| `await expect(page).toHaveURL(адреса)` | адреса сторінки |
| `await expect(page).toHaveTitle(назва)` | заголовок сторінки |

**Перевірки, що не повторюються**, — звичайні `expect(значення).toBe(...)`, які перевіряють уже готове значення один
раз. Сторінка `Assertions` попереджає: сторінки здебільшого показують інформацію асинхронно, і такі перевірки роблять
тест нестабільним, тож де можна, беріть перевірки, що повторюються.

Перевірка, що повторюється, повертає обіцянку, і без `await` тест про неї не дізнається. Дослід нижче забуває `await`
перед останньою перевіркою робочого застосунку. Вивід команди довгий, тож `grep` лишає з нього рядок результату й
рядки помилки.

Файл `spa/src/lab/f3-d14/no-await.e2e.ts`, запуск з теки `spa`: `npx playwright test --config src/lab/f3-d14/playwright.config.ts no-await 2>&1 | grep -E '✘|Error:|      - '`:

```ts
// Перевірка без await наприкінці тесту: тест закінчується, поки перевірка ще чекає. Застосунок
// робочий, книжка «Лісова пісня» в каталозі є, але каталог приходить від сервера через 200 мс.
import { expect, test } from "@playwright/test";

test("перевірка без await", async ({ page }) => {
  await page.goto("/");
  expect(page.getByRole("list", { name: "Каталог" })).toContainText("Лісова пісня");
});
```

```text
$ npx playwright test --config src/lab/f3-d14/playwright.config.ts no-await 2>&1 | grep -E '✘|Error:|      - '
  ✘  1 src/lab/f3-d14/no-await.e2e.ts:5:1 › перевірка без await (184ms)
    Error: expect(locator).toContainText(expected) failed
    Error: Test ended.
      - Expect "toContainText" getByRole('list', { name: 'Каталог' }) with timeout 5000ms
      - waiting for getByRole('list', { name: 'Каталог' })
      - Test ended.
```

Тест закінчився, поки перевірка ще чекала каталогу, і Playwright 1.66 позначив його червоним з помилкою «Test ended».
Застосунок при цьому робочий: каталог з'явився б через 200 мс. Тож пропущений `await` не дає тихого зеленого тесту,
але й не перевіряє того, що мав.

## Пастка дня: `waitForTimeout`

Сервер бібліотеки зберігає книжку 800 мс. Дослід додає книжку трьома тестами. Перший після клацання «Зберегти» чекає
500 мс і перевіряє `isVisible()`, тобто запитує видимість один раз. Другий чекає 2000 мс і перевіряє так само. Третій
одразу пише перевірку, що чекає сама.

Файл `spa/src/lab/f3-d14/fixed-wait.e2e.ts`, запуск з теки `spa`: `npx playwright test --config src/lab/f3-d14/playwright.config.ts fixed-wait --workers=1`:

```ts
// Пастка: фіксована пауза замість перевірки, що чекає сама. Сервер зберігає книжку 800 мс.
import { expect, test } from "@playwright/test";

async function addBook(page: import("@playwright/test").Page, title: string) {
  await page.goto("/books/new");
  await page.getByLabel("Назва").fill(title);
  await page.getByRole("button", { name: "Зберегти" }).click();
}

test("пауза 500 мс і перевірка, що не чекає", async ({ page }) => {
  await addBook(page, "Енеїда");
  await page.waitForTimeout(500);
  expect(await page.getByText("Енеїда").isVisible()).toBe(true);
});

test("пауза 2000 мс і перевірка, що не чекає", async ({ page }) => {
  await addBook(page, "Тіні забутих предків");
  await page.waitForTimeout(2000);
  expect(await page.getByText("Тіні забутих предків").isVisible()).toBe(true);
});

test("перевірка, що чекає сама", async ({ page }) => {
  await addBook(page, "Intermezzo");
  await expect(page.getByText("Intermezzo")).toBeVisible();
});
```

```text
$ npx playwright test --config src/lab/f3-d14/playwright.config.ts fixed-wait --workers=1
Running 3 tests using 1 worker

  ✘  1 src/lab/f3-d14/fixed-wait.e2e.ts:10:1 › пауза 500 мс і перевірка, що не чекає (1.1s)
  ✓  2 src/lab/f3-d14/fixed-wait.e2e.ts:16:1 › пауза 2000 мс і перевірка, що не чекає (2.6s)
  ✓  3 src/lab/f3-d14/fixed-wait.e2e.ts:22:1 › перевірка, що чекає сама (1.8s)

  1) src/lab/f3-d14/fixed-wait.e2e.ts:10:1 › пауза 500 мс і перевірка, що не чекає ─────────────────

    Error: expect(received).toBe(expected) // Object.is equality

    Expected: true
    Received: false

      11 |   await addBook(page, "Енеїда");
      12 |   await page.waitForTimeout(500);
    > 13 |   expect(await page.getByText("Енеїда").isVisible()).toBe(true);
         |                                                      ^
      14 | });
      15 |
      16 | test("пауза 2000 мс і перевірка, що не чекає", async ({ page }) => {
        at src/lab/f3-d14/fixed-wait.e2e.ts:13:54

    Error Context: src/lab/f3-d14/test-results/fixed-wait.e2e.ts-пауза-500-мс-і-перевірка-що-не-чекає/error-context.md

    attachment #2: trace (application/zip) ─────────────────────────────────────────────────────────
    src/lab/f3-d14/test-results/fixed-wait.e2e.ts-пауза-500-мс-і-перевірка-що-не-чекає/trace.zip
    Usage:

        npx playwright show-trace src/lab/f3-d14/test-results/fixed-wait.e2e.ts-пауза-500-мс-і-перевірка-що-не-чекає/trace.zip

    ────────────────────────────────────────────────────────────────────────────────────────────────

  1 failed
    src/lab/f3-d14/fixed-wait.e2e.ts:10:1 › пауза 500 мс і перевірка, що не чекає ──────────────────
  2 passed (10.3s)
```

Тип параметра `page` у функції `addBook` записано як `import("@playwright/test").Page`: так TypeScript бере тип `Page`
з пакета без окремого рядка імпорту. Числа в дужках після кожного тесту — його час; від запуску до запуску вони трохи
інші.

Перший тест упав: за 500 мс сервер ще не зберіг книжку, сторінка ще не повернулася до каталогу, і `isVisible()`
повернув `false`. Другий пройшов, бо 2000 мс вистачило з запасом, але тривав 2,6 с. Третій пройшов за 1,8 с: його
перевірка чекала рівно стільки, скільки треба, і закінчилася, щойно книжка з'явилася.

Це і є пастка дня з плану. Фіксована пауза завжди неправильна: або вона коротша, ніж треба, і тест падає, або довша, і
тест марно чекає. Гірше, правильна довжина залежить від машини. Пауза, якої вистачає на вашому комп'ютері, закоротка
на завантаженому сервері CI, і тест падає там час від часу без змін у коді, тобто стає **нестабільним**. Довідка
`page.waitForTimeout` у документації Playwright позначена як небажана: не чекайте часу в справжніх тестах, тести, що
чекають час, нестабільні за своєю природою; беріть дії й перевірки, що чекають самі. Метод лишили лише для
налагодження.

## Кожен тест з чистого браузера

Розділ `Test Isolation` сторінки `Writing tests` пояснює ще одну властивість. Сторінку `page` кожен тест отримує в
окремому **контексті браузера**, тобто в окремому профілі: власні cookie, `localStorage`, `sessionStorage` і історія.
Документація називає контекст рівнозначним новому профілю браузера. Навіть коли кілька тестів біжать в одному
браузері, вони не бачать нічого один від одного.

Звідси правило: кожен тест сам доводить застосунок до потрібного стану. Тест, який розраховує, що попередній тест уже
увійшов у застосунок чи щось створив, отримає чистий браузер і впаде. Тому в практиці вхід винесено у функцію `logIn`,
яку кличе кожен тест, а один із неправильних варіантів практики показує, що буває, якщо поділити сценарій на два
тести, другий з яких чекає входу від першого.

Сервер при цьому спільний для всіх тестів одного запуску: вигаданий сервер бібліотеки тримає книжки в пам'яті, і
книжка, додана одним тестом, лишається для наступного. Тому тести дослідів додають книжки з різними назвами.

## Ламаємо маршрут

План дня просить зламати маршрут сторінки створення. У застосунку бібліотеки це робить змінна збірки
`VITE_BROKEN_ROUTE`: сторінка додавання переїжджає з `books/new` на `books/add`, а посилання «Додати книжку» лишається
на `/books/new`. Так буває, коли хтось перейменував маршрут і забув про посилання. Змінна йде в команду збірки через
середовище, тож тест той самий, змінилася лише збірка.

Той самий файл `spa/src/lab/f3-d14/add-book.e2e.ts`, запуск з теки `spa`: `VITE_BROKEN_ROUTE=1 npx playwright test
--config src/lab/f3-d14/playwright.config.ts add-book`:

```text
$ VITE_BROKEN_ROUTE=1 npx playwright test --config src/lab/f3-d14/playwright.config.ts add-book
Running 1 test using 1 worker

  ✘  1 src/lab/f3-d14/add-book.e2e.ts:5:1 › нова книжка з'являється в каталозі (30.1s)

  1) src/lab/f3-d14/add-book.e2e.ts:5:1 › нова книжка з'являється в каталозі ───────────────────────

    Test timeout of 30000ms exceeded.

    Error: locator.fill: Test timeout of 30000ms exceeded.
    Call log:
      - waiting for getByLabel('Назва')

       8 |
       9 |   await page.getByRole("link", { name: "Додати книжку" }).click();
    > 10 |   await page.getByLabel("Назва").fill("Кобзар");
         |                                  ^
      11 |   await page.getByRole("button", { name: "Зберегти" }).click();
      12 |
      13 |   await expect(page).toHaveURL("/");
        at src/lab/f3-d14/add-book.e2e.ts:10:34

    Error Context: src/lab/f3-d14/test-results/add-book.e2e.ts-нова-книжка-з-являється-в-каталозі/error-context.md

    attachment #2: trace (application/zip) ─────────────────────────────────────────────────────────
    src/lab/f3-d14/test-results/add-book.e2e.ts-нова-книжка-з-являється-в-каталозі/trace.zip
    Usage:

        npx playwright show-trace src/lab/f3-d14/test-results/add-book.e2e.ts-нова-книжка-з-являється-в-каталозі/trace.zip

    ────────────────────────────────────────────────────────────────────────────────────────────────

  1 failed
    src/lab/f3-d14/add-book.e2e.ts:5:1 › нова книжка з'являється в каталозі ────────────────────────
```

Тест упав на кроці `locator.fill` з поясненням «waiting for getByLabel('Назва')». Він клацнув посилання, потрапив на
адресу, якої немає серед маршрутів, і чекав поле «Назва» на сторінці, де його немає. Чекав він 30 секунд, увесь час
тесту за замовчуванням: дія чекає, доки елемент з'явиться, і час дії за замовчуванням не обмежений окремо. Під
помилкою Playwright показав рядок тесту і шлях до трасування `trace.zip`.

Поруч із трасуванням лежить файл `error-context.md`. Playwright записує в нього помилку, код тесту і знімок сторінки в
момент падіння у вигляді дерева доступності, тобто ролей і назв, як у дні «Тести компонентів». Нижче його розділ
`Page snapshot`. Playwright очищає теку `test-results` на початку кожного запуску тестів, тож цей файл живе лише до
наступного запуску:

Частина файла `spa/src/lab/f3-d14/test-results/add-book.e2e.ts-нова-книжка-з-являється-в-каталозі/error-context.md`, окремо не запускається:

```yaml
- generic [ref=e2]:
  - heading "Unexpected Application Error!" [level=2] [ref=e3]
  - heading "404 Not Found" [level=3] [ref=e4]
```

Знімок одразу показує причину: на екрані сторінка помилки React Router з «404 Not Found», тобто адреса не знайдена
серед маршрутів.

## Коли записувати трасування

Налаштування `use.trace` вирішує, для яких запусків писати трасування і які зберігати. Розділ `Trace modes` сторінки
`Configuration (use)` документації Playwright має таблицю всіх режимів. Найпотрібніші:

| Режим | Записує | Зберігає |
|---|---|---|
| `'off'` | ніколи | — |
| `'on'` | кожен запуск | завжди |
| `'retain-on-failure'` | кожен запуск | лише запуск, що впав |
| `'on-first-retry'` | лише перший повтор | завжди |

Режим `'retain-on-failure'` у наших налаштуваннях записує кожен запуск, але зберігає лише ті, що впали: зеленим тестам
трасування не потрібне. Режим `'on-first-retry'` популярний на CI разом із повторами: перший запуск іде без запису, а
якщо тест упав і Playwright повторює його, повтор пишеться.

## Trace Viewer

Трасування відкривають переглядачем **Trace Viewer**. Розділ командного рядка в документації Playwright показує
команду:

Команди для термінала, з теки `spa`:

```bash
npx playwright show-trace src/lab/f3-d14/test-results/add-book.e2e.ts-нова-книжка-з-являється-в-каталозі/trace.zip
```

Команда запускає маленький сервер і відкриває переглядач у браузері. Сторінка `Trace viewer` додає, що файл можна
відкрити і без встановленого Playwright, на сайті `trace.playwright.dev`. Зліва переглядач показує список кроків тесту
з часом кожного, у центрі знімок сторінки на вибраному кроці, внизу вкладки з подробицями.

Ми відкрили трасування зламаного тесту в Chrome без вікна і прочитали список кроків і вкладку помилок скриптом
`trace-steps.mjs`. Скрипт говорить із Chrome через протокол інструментів розробника, тобто через набір команд, якими
програма керує браузером, і користується тим самим маленьким клієнтом `cdp.mjs`, що й лекція «Тести компонентів».
Перед запуском мають працювати дві програми. Перша — Chrome з відкритим протоколом, наприклад `google-chrome
--headless=new --remote-debugging-port=9222`; інший порт передайте змінною `CDP_PORT`. Друга — сам переглядач, у
іншому терміналі: `npx playwright show-trace --port 9400` зі шляхом до `trace.zip`, як у команді вище. Прапорець
`--port 9400` просить переглядач слухати цей порт, щоб до нього міг підключитися скрипт; у середовищі без вікон
вкладку браузера він сам не відкриває.

Файл `spa/src/lab/f3-d14/cdp.mjs`:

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

Файл `spa/src/lab/f3-d14/trace-steps.mjs`, запуск з теки `spa`: `node src/lab/f3-d14/trace-steps.mjs`:

```js
// Trace Viewer у Chrome без вікна: список кроків трасування тесту, що впав, з часом кожного, і
// текст вкладки Errors. Trace Viewer запущено командою npx playwright show-trace --port 9400.
import { openPage } from './cdp.mjs'

const page = await openPage()
await page.goto('http://127.0.0.1:9400/')
await page.sleep(4000)
const steps = JSON.parse(await page.evaluate(`JSON.stringify([...document.querySelectorAll('[data-testid="actions-tree"] [role="treeitem"]')].map((item) => {
  const q = (sel) => item.querySelector(sel)?.textContent.trim() ?? ''
  const error = item.querySelector('.codicon-error') ? '  ← помилка' : ''
  return [q('.action-title-method'), q('.action-title-subtitle'), q('.action-duration')].filter(Boolean).join(' · ') + error
}))`))
console.log('кроки в Trace Viewer:')
for (const line of steps) console.log('  ' + line)
// Вкладка Errors: клацаємо її і читаємо перший рядок помилки.
await page.evaluate(`[...document.querySelectorAll('[role="tab"]')].find((tab) => tab.textContent.trim().startsWith('Errors')).click()`)
await page.sleep(500)
console.log('вкладка Errors:', await page.evaluate(`(document.querySelector('.error-message, .errors-tab-content, [class*="error-message"]')?.textContent ?? '').trim().split('\\n')[0].slice(0, 160)`))
await page.close()
```

```text
$ node src/lab/f3-d14/trace-steps.mjs
кроки в Trace Viewer:
  Before Hooks · 115ms
  Navigate · / · 81ms
  Expect "toContainText" · getByRole('list', { name: 'Каталог' }) · 220ms
  Click · getByRole('link', { name: 'Додати книжку' }) · 55ms
  Fill "Кобзар" · getByLabel('Назва') · 29.6s
  After Hooks · 56ms
  Attach "error-context" · 0ms
  Worker Cleanup · 25ms
вкладка Errors: Test timeout of 30000ms exceeded.
```

Список кроків читається як протокол. Відкриття каталогу 100 мс, перевірка списку 263 мс, клацання посилання 41 мс, а
заповнення поля «Назва» 29,6 с: на ньому тест і застряг. Наступних кроків, «Зберегти» і перевірки каталогу, у списку
немає, бо до них тест не дійшов. У вікні браузера, клацнувши крок `Fill "Кобзар"`, ви побачите знімок сторінки з «404
Not Found», а на вкладці `Network` запити, які встигла зробити сторінка. Переглядач має ще вкладки `Console`,
`Source`, `Log`, `Errors`, `Metadata` і `Attachments`. Саме цим трасування цінне на CI: усе, що ви подивилися б на
екрані, записано у файл.

## Як перевірити самому

Усі досліди запускаються з теки `spa`.

Команди для термінала, з теки `spa`:

```bash
npm install --save-dev @playwright/test
npx playwright install chromium
npx playwright test --config src/lab/f3-d14/playwright.config.ts add-book
npx playwright test --config src/lab/f3-d14/playwright.config.ts fixed-wait --workers=1
VITE_BROKEN_ROUTE=1 npx playwright test --config src/lab/f3-d14/playwright.config.ts add-book
npx playwright show-trace src/lab/f3-d14/test-results/add-book.e2e.ts-нова-книжка-з-являється-в-каталозі/trace.zip
npx playwright test --config src/lab/f3-d14/playwright.config.ts no-await
npx tsc --noEmit -p tsconfig.app.json
npx eslint src/lab/f3-d14
```

Перші дві команди ставлять Playwright і браузер. Третя запускає перший тест. Четверта запускає дослід із паузами,
`--workers=1` запускає тести по черзі, щоб час кожного не залежав від сусідів. П'ята збирає застосунок зі зламаним
маршрутом і падає через 30 секунд; запис `VITE_BROKEN_ROUTE=1` перед командою ставить змінну середовища лише для цієї
команди. Шоста відкриває трасування зламаного тесту у вікні браузера; скрипт `trace-steps.mjs` читає той самий
переглядач, запущений з `--port 9400`. Сьома показує тест без `await`.

Восьма команда перевіряє типи всього `spa/src`: `--noEmit` просить лише перевірити, нічого не записуючи на диск, а `-p
tsconfig.app.json` каже, яким файлом налаштувань користуватися. Дев'ята запускає ESLint, тобто лінтер: програму, що
шукає в коді типові помилки й порушення правил.

## Типові хибні уявлення

**«Наскрізні тести замінюють тести компонентів».** Вони повільніші і гірше показують причину. Наскрізними тестами
покривають головні сценарії, а стани окремих компонентів лишають тестам компонентів.

**«Пауза в 2 секунди — це запас надійності».** Це 2 секунди на кожен прогін і падіння на машині, де сервер
повільніший. Надійність дають перевірки, що чекають самі.

**«Перевірку можна не чекати, вона ж стоїть останньою».** Без `await` тест закінчується, поки перевірка ще чекає.
Дослід `no-await.e2e.ts` показав, що Playwright 1.66 позначає такий тест червоним з помилкою «Test ended», навіть на
робочому застосунку: тест не перевірив того, що мав.

**«`localhost` і `127.0.0.1` — те саме».** Не завжди: якщо сервер слухає лише IPv4, `localhost` може спершу піти на
IPv6, і Playwright чекатиме сервер зайві секунди.

**«Другий тест продовжить там, де закінчився перший».** Кожен тест отримує новий контекст браузера без cookie і сховищ
попереднього.

**«Тест упав на CI, без екрана причину не знайти».** Трасування записує кроки, знімки сторінки, мережу й консоль, і
Trace Viewer відкриває їх на будь-якій машині.

## Як це проявиться далі

Наступний день, «Доступність», пройде застосунок клавіатурою й перевірить ролі й назви, на які спираються і тести
Testing Library, і локатори Playwright: що краще сторінка доступна, то простіше її тестувати. День «CI» у фазі
«Продакшн» запустить ці самі наскрізні тести на кожну зміну в репозиторії, і тоді знадобляться трасування з падінь на
чужій машині та режим `'on-first-retry'`.

## Перевірте себе

**1. Що робить `webServer` у налаштуваннях Playwright і навіщо поле `url`?**

<details><summary>Відповідь</summary>

Запускає команду, яка піднімає сервер застосунку, перед тестами, а після тестів зупиняє його. `url` — адреса, на яку
Playwright стукає, доки сервер не відповість; тести починаються лише тоді.

</details>

**2. Які перевірки придатності робить Playwright перед `click`?**

<details><summary>Відповідь</summary>

Локатор знаходить рівно один елемент, елемент видно, він нерухомий, його не перекрито іншим елементом і він
увімкнений. Поки хоч одна умова не виконана, Playwright чекає.

</details>

**3. Скільки за замовчуванням чекає `await expect(локатор).toBeVisible()` і скільки триває тест?**

<details><summary>Відповідь</summary>

Перевірка чекає до 5 секунд, тест має 30 секунд. Ці два часи незалежні.

</details>

**4. Чому тест із `waitForTimeout(500)` упав, а з `waitForTimeout(2000)` пройшов, і чому обидва погані?**

<details><summary>Відповідь</summary>

Сервер зберігав книжку 800 мс: 500 мс замало, 2000 мс досить. Перший падає, другий марно чекає 1,2 секунди зайвих, і
обидва залежать від швидкості машини.

</details>

**5. Тест зі зламаним маршрутом упав через 30 секунд на `locator.fill`. Що підказує, де шукати причину?**

<details><summary>Відповідь</summary>

Рядок «waiting for getByLabel('Назва')» каже, що поля немає на сторінці; знімок у `error-context.md` і в Trace Viewer
показує «404 Not Found», тобто адреси немає серед маршрутів.

</details>

**6. Чим відрізняються режими трасування `'retain-on-failure'` і `'on-first-retry'`?**

<details><summary>Відповідь</summary>

Перший записує кожен запуск, а зберігає лише ті, що впали. Другий записує лише перший повтор тесту, тобто працює разом
із повторами.

</details>

**7. Чому наскрізні тести в цьому плані закінчуються на `.e2e.ts`?**

<details><summary>Відповідь</summary>

Файли `*.spec.ts` і `*.test.ts` шукає і Vitest, а функцію `test` з `@playwright/test` можна кликати лише в запускачі
Playwright. Інша назва не дає Vitest їх підхопити.

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| наскрізний тест | тест, що проходить сценарій у справжньому браузері на зібраному застосунку |
| Playwright | бібліотека, що керує браузерами, і запускач тестів до неї |
| `webServer` | налаштування, що запускає сервер застосунку перед тестами |
| `baseURL` | адреса, від якої рахуються відносні адреси в тестах |
| локатор | опис того, як знайти елемент; пошук іде, коли з ним щось роблять |
| перевірки придатності | умови, яких Playwright чекає перед дією: один, видимий, нерухомий, не перекритий, увімкнений |
| перевірка, що повторюється | `await expect(локатор)...`, яка перевіряє знову, доки умова не виконається, до 5 секунд |
| контекст браузера | окремий профіль браузера для кожного тесту |
| нестабільний тест | тест, що іноді проходить, а іноді падає без змін у коді |
| трасування | запис кожного кроку тесту зі знімками сторінки, мережею й консоллю |
| Trace Viewer | переглядач трасувань: `npx playwright show-trace` або `trace.playwright.dev` |
| `error-context.md` | файл поруч із трасуванням: помилка, код тесту і знімок сторінки ролями й назвами |

## Що читати далі

- [Розбір читання до цього дня](../reading/f3-d14-reading.md): що саме написано на сторінках Playwright `Writing
  tests`, `Locators`, `Assertions`, `Web server` і `Trace viewer`, з дослівним запуском першого прикладу зі сторінки
  `Writing tests`.

---

Лекцію написано для цього плану. Вона спирається на документацію Playwright 1.64 і власні запуски на Playwright 1.66,
описані поруч із кожним результатом. Тексти переказано своїми словами, а права на них належать їхнім авторам.
