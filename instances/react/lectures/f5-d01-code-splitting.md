# Лекція. Фаза 5, день 1. Розділення коду

Фаза «Продакшн» починається з простого питання: скільки коду браузер завантажує, коли людина відкриває головну
сторінку вашого застосунку. Зараз відповідь така: увесь. Код адмінки, яку відкриває один адміністратор раз на тиждень,
і бібліотеки її форми їдуть у браузер кожного відвідувача разом з головною. Сьогодні ви навчитеся ділити код на
частини, які браузер вантажить лише тоді, коли вони потрібні, і міряти, що це дало. План дня каже, що розділення за
маршрутами — найдешевший виграш, і заміри лекції це підтвердять. Читання займе близько 55 хвилин у двох частинах.

Числа й вивід у лекції отримано на React 19.3.1, React Router 8.5.3, Vite 8.3.6, Vitest 5.1.0 і Node 24.22.0. Сторінки
ми відкривали в Chrome 158 без вікна, тобто в браузері, яким керував скрипт.

Практика дня — застосунок «Монети»: ви запишете розмір головного файла коду до розділення, розділите маршрути й
графік, запишете розмір після і напишете функцію, яка читає звіт збирача. Щоб не показувати розв'язку, лекція бере
домашню бібліотеку з попередніх днів.

**Після лекції ви зможете пояснити:**

- що таке бандл, чанк і чому їхній розмір міряють після стиснення gzip;
- як прочитати звіт команди `vite build`;
- що повертає динамічний `import()` і чому збирач кладе такий модуль в окремий файл;
- як працюють `lazy` і `<Suspense>` на рівні компонента;
- як розділити маршрути властивістю `lazy` у режимі даних React Router;
- що таке водоспад «код, потім дані» і як маршрут запускає запит даних паралельно з кодом;
- як один статичний імпорт ламає розділення;
- що робить застосунок, коли файл з кодом не завантажився.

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
| 1 | Бандл, звіт збирача і `lazy` | що вантажить браузер; застосунок дослідів; звіт `vite build`; динамічний `import()`; `lazy` і `<Suspense>` | 25 хвилин | прочитати звіт збирача, записати розмір головного чанка і розділити код на рівні компонента |
| 2 | Маршрути, водоспад і зламане розділення | властивість `lazy` маршруту; заміри в Chrome; водоспад «код, потім дані»; статичний імпорт, що ламає розділення; помилка завантаження чанка; запитання за всю лекцію | 40 хвилин | розділити маршрути так, щоб дані вантажились паралельно з кодом, і перевірити це у вкладці Network |

**Разом на всю лекцію:** 65 хвилин.

## Частина 1 з 2. Бандл, звіт збирача і `lazy`

Перша частина пояснює, з чого складається зібраний застосунок, як прочитати звіт збирача і як React вантажить
компонент пізніше.

## Що браузер вантажить, коли відкриває SPA

Ви пишете застосунок у десятках файлів-модулів, і кожен імпортує інші. Браузеру невигідно вантажити їх по одному:
кожен запит — це окрема поїздка по мережі, а сотні поїздок займають багато часу. Тому перед викотом **збирач** (у нас
Vite) проходить усі імпорти від вхідного файла і склеює модулі в кілька великих файлів JavaScript. Результат зветься
**бандлом**, а кожен його окремий файл — **чанком** (від англійського chunk, шматок). Чанк, з якого починається
завантаження сторінки, — **головний чанк**: його підключає `index.html`.

Коли браузер відкриває сторінку, з головним чанком відбуваються три речі. Спершу він їде мережею: сервер стискає файл
алгоритмом **gzip**, і мережею йдуть стиснені байти. Потім браузер розпаковує файл і розбирає код. Нарешті браузер
виконує код, і лише після цього React малює першу сторінку. На телефоні з повільною мережею й слабким процесором кожен
з трьох кроків помітно довший, ніж на вашому ноутбуці. Тому розмір чанка міряють двома числами: розміром файла, який
браузер розбиратиме, і розміром після gzip, який іде мережею.

Побутовий приклад. Ви замовили в ресторані суп, а офіціант несе на стіл усі страви з меню одразу, бо «а раптом
захочете». Суп ви отримаєте пізніше, ніж могли б, бо офіціант довго носив решту. Розділення коду — це подавати страви,
коли їх замовили.

## Застосунок дослідів

Домашня бібліотека має три сторінки: перелік книжок, сторінку книжки і адмінку з формою нової книжки. Форма адмінки
побудована на react-hook-form і zod з дня 50, і ці дві бібліотеки важать чимало. Звичайний читач в адмінку не
заходить, тож її код йому не потрібен.

Книжки й запит однієї книжки до сервера:

Файл `spa/src/lab/f5-d01/books.ts`:

```ts
// Три книжки домашньої бібліотеки. Їх віддає сервер дослідів за адресою /api/books/1 і так далі.
export type Book = { id: number; title: string; author: string; year: number };

export const BOOKS: Book[] = [
  { id: 1, title: "Кобзар", author: "Тарас Шевченко", year: 1840 },
  { id: 2, title: "Тіні забутих предків", author: "Михайло Коцюбинський", year: 1911 },
  { id: 3, title: "Лісова пісня", author: "Леся Українка", year: 1911 },
];
```

Файл `spa/src/lab/f5-d01/api.ts`:

```ts
// Запит однієї книжки до сервера. У браузері це справжній запит, у тестах fetch підміняють.
import type { Book } from "./books";

export async function fetchBook(id: string): Promise<Book> {
  const res = await fetch(`/api/books/${id}`);
  if (!res.ok) throw new Response("Такої книжки немає", { status: 404 });
  return res.json();
}
```

Схема книжки для zod. Її використовують і сторінка книжки, щоб перевірити відповідь сервера, і адмінка, щоб перевірити
форму:

Файл `spa/src/lab/f5-d01/book-schema.ts`:

```ts
// Схема книжки для бібліотеки zod: сторінка книжки перевіряє нею відповідь сервера, адмінка — форму.
// Код zod великий, тому він показує, куди збирач кладе спільну залежність двох маршрутів.
import { z } from "zod";

export const BookSchema = z.object({
  id: z.number().int().positive(),
  title: z.string().min(1, "Назва не може бути порожньою"),
  author: z.string().min(1, "Автор не може бути порожнім"),
  year: z.coerce.number().int().min(1000, "Рік має бути чотиризначним").max(2100, "Рік з майбутнього"),
});
```

Адмінка:

Файл `spa/src/lab/f5-d01/Admin.tsx`:

```tsx
// Адмінка: форма нової книжки на react-hook-form і zod. Звичайний читач сюди не заходить,
// тому код форми і двох бібліотек не має вантажитися разом з головною сторінкою.
import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import type { z } from "zod";
import { BookSchema } from "./book-schema";

export const ADMIN_TITLE = "Адмінка бібліотеки";

const NewBook = BookSchema.omit({ id: true });
type NewBookInput = z.input<typeof NewBook>;
type NewBookOutput = z.output<typeof NewBook>;

export default function Admin() {
  const [added, setAdded] = useState("");
  const { register, handleSubmit, formState } = useForm<NewBookInput, unknown, NewBookOutput>({
    resolver: zodResolver(NewBook),
  });
  return (
    <form onSubmit={handleSubmit((book) => setAdded(`${book.title} (${book.year})`))}>
      <h1>{ADMIN_TITLE}</h1>
      <input aria-label="Назва" {...register("title")} />
      <input aria-label="Автор" {...register("author")} />
      <input aria-label="Рік" {...register("year")} />
      {formState.errors.year && <p role="alert">{formState.errors.year.message}</p>}
      <button>Додати</button>
      {added && <p>Додано: {added}</p>}
    </form>
  );
}
```

Сторінка книжки, її лоадер, каркас з меню і головна:

Файл `spa/src/lab/f5-d01/BookPage.tsx`:

```tsx
// Сторінка книжки: дані дає лоадер маршруту, а zod перевіряє, що сервер прислав саме книжку.
import { useLoaderData } from "react-router";
import { BookSchema } from "./book-schema";

export default function BookPage() {
  const book = BookSchema.parse(useLoaderData());
  return (
    <article>
      <h1>{book.title}</h1>
      <p>
        {book.author}, {book.year}
      </p>
    </article>
  );
}
```

Файл `spa/src/lab/f5-d01/book-loader.ts`:

```ts
// Лоадер сторінки книжки в окремому маленькому модулі.
// Так маршрут може вантажити лоадер окремо від коду сторінки і запустити запит даних раніше.
import type { LoaderFunctionArgs } from "react-router";
import { fetchBook } from "./api";

export async function loader({ params }: LoaderFunctionArgs) {
  return fetchBook(params.id ?? "");
}
```

Файл `spa/src/lab/f5-d01/Layout.tsx`:

```tsx
// Каркас сторінки: меню і місце для маршруту. Поки маршрут вантажить код чи дані, показує рядок «Завантаження…».
import { Link, Outlet, useNavigation } from "react-router";

export function Layout() {
  const navigation = useNavigation();
  return (
    <>
      <nav>
        <Link to="/">Книжки</Link> · <Link to="/admin">Адмінка</Link>
      </nav>
      {navigation.state === "loading" && <p className="loading">Завантаження…</p>}
      <Outlet />
    </>
  );
}
```

Файл `spa/src/lab/f5-d01/Home.tsx`:

```tsx
// Головна: перелік книжок. Нижче ті самі книжки ще трьома шляхами, щоб порівняти, як вантажаться маршрути.
import { Link } from "react-router";
import { BOOKS } from "./books";

export function Home() {
  return (
    <main>
      <h1>Книжки</h1>
      <ul>
        {BOOKS.map((b) => (
          <li key={b.id}>
            <Link to={`/book/${b.id}`}>{b.title}</Link>
          </li>
        ))}
      </ul>
      <p>
        Інші шляхи до першої книжки: <Link to="/fast/1">fast</Link> · <Link to="/slow/1">slow</Link> ·{" "}
        <Link to="/effect/1">effect</Link>
      </p>
    </main>
  );
}
```

Головна має ще три посилання на першу книжку: `fast`, `slow` і `effect`. Вони знадобляться в розділі про водоспад, а у
версії без розділення цих маршрутів немає.

Маршрути без розділення. Це режим даних React Router з дня 41: маршрути описано масивом об'єктів, а кожен компонент і
лоадер імпортовано звичайним статичним `import` нагорі файла:

Файл `spa/src/lab/f5-d01/routes-static.tsx`:

```tsx
// Маршрути без розділення: кожен модуль імпортовано статично, тож усе потрапляє в один головний чанк.
import type { RouteObject } from "react-router";
import Admin from "./Admin";
import { loader as bookLoader } from "./book-loader";
import BookPage from "./BookPage";
import { Home } from "./Home";
import { Layout } from "./Layout";

export const routes: RouteObject[] = [
  {
    path: "/",
    Component: Layout,
    children: [
      { index: true, Component: Home },
      { path: "book/:id", loader: bookLoader, Component: BookPage },
      { path: "admin", Component: Admin },
    ],
  },
];
```

Файл `spa/src/lab/f5-d01/static/main.tsx`:

```tsx
// Вхід версії без розділення коду.
import { createRoot } from "react-dom/client";
import { createBrowserRouter, RouterProvider } from "react-router";
import { routes } from "../routes-static";

const router = createBrowserRouter(routes);
createRoot(document.getElementById("root")!).render(<RouterProvider router={router} />);
```

Файл `spa/src/lab/f5-d01/static/index.html`, сторінка, з якої Vite починає збірку версії `static`:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <title>Бібліотека</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="./main.tsx"></script>
  </body>
</html>
```

Щоб порівняти кілька версій застосунку, налаштування збірки вибирає версію за **режимом**. Режим — це слово, яке ви
передаєте збирачу параметром `--mode`. Для кожної версії є своя тека з `index.html` і `main.tsx`, а результат збірки
лягає в `dist/<версія>`:

Файл `spa/src/lab/f5-d01/vite.config.ts`, налаштування збірки дослідів:

```ts
// Збірка дослідів дня. Режим вибирає одну з трьох версій застосунку, кожна у своїй теці:
//   static — без розділення, lazy — з розділенням, mixed — розділення, яке ламає один статичний імпорт.
// Запуск з теки spa: npx vite build --config src/lab/f5-d01/vite.config.ts --mode lazy
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

const VERSIONS = ["static", "lazy", "mixed"];

export default defineConfig(({ mode }) => {
  if (!VERSIONS.includes(mode)) throw new Error(`--mode має бути одним з: ${VERSIONS.join(", ")}`);
  return {
    root: `${import.meta.dirname}/${mode}`,
    plugins: [react()],
    build: {
      // Збірка кожної версії лягає в окрему теку, а перед збіркою Vite очищає лише її.
      outDir: `${import.meta.dirname}/dist/${mode}`,
      emptyOutDir: true,
      // Маніфест: який вихідний модуль у якому чанку і хто кого імпортує.
      manifest: true,
    },
  };
});
```

`emptyOutDir: true` дозволяє Vite очистити теку збірки цієї версії перед новою збіркою. Довідка Vite пояснює, чому
параметр потрібен: теку збірки поза коренем застосунку Vite сам не очищає, а лише попереджає, щоб випадково не стерти
важливі файли. Наша тека `dist/<версія>` лежить поза коренем `<версія>/`. `manifest: true` просить записати маніфест —
файл, де сказано, який вихідний модуль у якому чанку опинився і хто кого імпортує. Маніфест знадобиться нижче.

## Як прочитати звіт `vite build`

Зберемо версію без розділення.

Команди для термінала, з теки `spa`:

```bash
npx vite build --config src/lab/f5-d01/vite.config.ts --mode static
```

```text
$ npx vite build --config src/lab/f5-d01/vite.config.ts --mode static
vite v8.3.6 building client environment for static...
transforming...
✓ 198 modules transformed.
rendering chunks...
computing gzip size...
src/lab/f5-d01/dist/static/.vite/manifest.json         0.13 kB │ gzip:   0.11 kB
src/lab/f5-d01/dist/static/index.html                  0.25 kB │ gzip:   0.21 kB
src/lab/f5-d01/dist/static/assets/index-B7GRs3EO.js  441.14 kB │ gzip: 137.40 kB
✓ built in 299ms
```

Звіт має рядок на кожен файл збірки. Перша колонка — шлях до файла. Друга — розмір файла після мініфікації.
**Мініфікація** — це стискання самого коду: збирач викидає пробіли й коментарі і скорочує імена змінних, тож код
лишається робочим, але займає менше. Третя колонка, після слова `gzip`, — розмір того самого файла після стиснення
gzip, тобто приблизно стільки поїде мережею. `kB` у Vite — тисяча байтів.

Увесь код застосунку лежить в одному файлі `assets/index-B7GRs3EO.js`: 441,14 КБ коду, 137,40 КБ після gzip. Набір
літер і цифр після назви — **хеш**, відбиток вмісту файла. Хеш міняється, лише коли змінився вміст, тож браузер може
зберігати файл у кеші як завгодно довго: новий код прийде під новим іменем. Це перше число для журналу дня: **головний
чанк без розділення — 137,40 КБ gzip**.

У довідці Vite є ще один поріг: `build.chunkSizeWarningLimit`, за замовчуванням 500. Якщо чанк більший за 500
кілобайтів, Vite друкує попередження з порадою ділити код. Довідка уточнює, що поріг порівнюють з розміром до
стиснення, бо від нього залежить час виконання коду. Наш чанк менший, тому попередження немає, але це не означає, що
ділити нема чого.

## Динамічний `import()`

Звичайний `import` нагорі файла **статичний**: модуль потрібен до того, як файл почне виконуватися, і збирач кладе
його в той самий чанк. У JavaScript є ще **динамічний** `import()`. Він має вигляд виклику функції, стоїть будь-де в
коді і повертає проміс, тобто обіцянку результату, який буде пізніше. Проміс виконується, коли модуль завантажено й
виконано. Подивімося, що саме він дає. Модуль нижче рахує, скільки разів виконався його код:

Файл `spa/src/lab/f5-d01/counted.ts`:

```ts
// Модуль, що рахує, скільки разів виконався його код.
const scope = globalThis as { evaluations?: number };
scope.evaluations = (scope.evaluations ?? 0) + 1;

export const greeting = "привіт з окремого модуля";

export default function shout(text: string) {
  return text.toUpperCase() + "!";
}
```

Файл `spa/src/lab/f5-d01/import-demo.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f5-d01/import-demo.test.ts --reporter=verbose --disable-console-intercept`:

```ts
// Що повертає динамічний import() і скільки разів виконується код модуля.
import { expect, test } from "vitest";

test("import() дає проміс об'єкта модуля", async () => {
  const pending = import("./counted");
  console.log("import() повернув:", Object.prototype.toString.call(pending));
  const mod = await pending;
  console.log("властивості об'єкта модуля:", Object.keys(mod).join(", "));
  console.log("mod.default — це", typeof mod.default, "і дає", mod.default("тиша"));
  const again = await import("./counted");
  console.log("другий import() дав той самий об'єкт:", again === mod);
  console.log("код модуля виконався разів:", (globalThis as { evaluations?: number }).evaluations);
  expect(again).toBe(mod);
});
```

```text
$ npx vitest run src/lab/f5-d01/import-demo.test.ts --reporter=verbose --disable-console-intercept
import() повернув: [object Promise]
властивості об'єкта модуля: greeting, default
mod.default — це function і дає ТИША!
другий import() дав той самий об'єкт: true
код модуля виконався разів: 1
 ✓ src/lab/f5-d01/import-demo.test.ts > import() дає проміс об'єкта модуля
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

`import()` повернув проміс. Проміс дав **об'єкт модуля**: об'єкт, чиї властивості — експорти модуля. Експорт за
замовчуванням лежить у властивості `default`. Другий `import()` того самого модуля дав той самий об'єкт, і код модуля
виконався один раз: модуль завантажується й виконується лише раз, а далі його беруть з пам'яті.

Для збирача `import()` — сигнал: цей модуль можна завантажити пізніше. Vite кладе такий модуль і все, що потрібне лише
йому, в окремий чанк, а на місце `import()` ставить завантаження цього чанка мережею. Довідник React у розділі
`Code-splitting` сторінки `Build a React app from Scratch` називає це розділенням коду: «Code-splitting is the process
of breaking your app into smaller bundles that can be loaded on demand», тобто розбиття застосунку на менші бандли,
які вантажаться за потреби.

## `lazy` і `<Suspense>`: розділення на рівні компонента

Компонент теж можна завантажувати пізніше. Для цього React має функцію `lazy`. Їй передають функцію завантаження, яка
повертає проміс модуля, а вона повертає компонент, який можна рендерити як звичайний. Довідник пояснює в розділі
`Parameters`: React не викличе функцію завантаження, доки компонент не спробують відрендерити вперше. Після першого
виклику React чекає проміс і рендерить властивість `.default` результату як компонент. І проміс, і його результат
React запам'ятовує, тож функцію завантаження він викликає не більше одного разу.

Поки код ще їде, компонент **призупиняється**: React не може його намалювати. Тоді React шукає найближчу межу
`<Suspense>` вище в дереві і показує на її місці заглушку з пропа `fallback`. Межу `<Suspense>` ви бачили в дні 40.

Статистика бібліотеки, яку показують лише на вимогу:

Файл `spa/src/lab/f5-d01/Stats.tsx`:

```tsx
// Статистика бібліотеки. Компонент експортовано за замовчуванням, бо lazy бере саме default.
import { BOOKS } from "./books";

export default function Stats() {
  const oldest = Math.min(...BOOKS.map((b) => b.year));
  return (
    <p>
      Книжок: {BOOKS.length}, найстаріша — {oldest} року.
    </p>
  );
}
```

Файл `spa/src/lab/f5-d01/StatsToggle.tsx`:

```tsx
// Розділення на рівні компонента: код статистики вантажиться, лише коли її вперше показали.
import { lazy, Suspense, useState } from "react";

// lazy викликають на верхньому рівні модуля, а не всередині компонента.
const Stats = lazy(() => import("./Stats"));

export function StatsToggle() {
  const [open, setOpen] = useState(false);
  return (
    <>
      <label>
        <input type="checkbox" checked={open} onChange={(e) => setOpen(e.target.checked)} />
        Показати статистику
      </label>
      {open && (
        <Suspense fallback={<p>Завантаження статистики…</p>}>
          <Stats />
        </Suspense>
      )}
    </>
  );
}
```

Файл `spa/src/lab/f5-d01/lazy-component.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f5-d01/lazy-component.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Лінивий компонент під <Suspense>: заглушка під час першого показу і жодної заглушки потім.
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test } from "vitest";
import { StatsToggle } from "./StatsToggle";

test("перший показ чекає код, другий — ні", async () => {
  const user = userEvent.setup();
  const { container } = render(<StatsToggle />);
  const box = screen.getByRole("checkbox");

  await user.click(box);
  console.log("одразу після першого клацання:", container.textContent);
  await screen.findByText(/Книжок:/);
  console.log("коли код приїхав:", container.textContent);

  await user.click(box);
  await user.click(box);
  console.log("одразу після повторного показу:", container.textContent);
  expect(container.textContent).not.toMatch(/Завантаження/);
});
```

```text
$ npx vitest run src/lab/f5-d01/lazy-component.test.tsx --reporter=verbose --disable-console-intercept
одразу після першого клацання: Показати статистикуЗавантаження статистики…
коли код приїхав: Показати статистикуКнижок: 3, найстаріша — 1840 року.
одразу після повторного показу: Показати статистикуКнижок: 3, найстаріша — 1840 року.
 ✓ src/lab/f5-d01/lazy-component.test.tsx > перший показ чекає код, другий — ні
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Після першого клацання на місці статистики стоїть заглушка. Коли код приїхав, з'явилась статистика. Після того як
статистику сховали й показали знову, заглушки вже немає: код у пам'яті, і React рендерить компонент одразу.

Два правила з довідника. Перше: модуль для `lazy` має експортувати компонент за замовчуванням, бо React бере саме
`.default`. Друге: `lazy` викликають на верхньому рівні модуля, а не всередині компонента. Що буває, якщо порушити
кожне з правил, теорія дня показує окремими дослідами. Друге правило перевіряє й лінтер: правило
`react-hooks/static-components` з набору правил хуків позначає компонент, створений під час рендеру.

## Що винести з частини 1

- Браузер вантажить головний чанк мережею, розпаковує, розбирає й виконує; розмір після gzip — це те, що їде мережею.
- Звіт `vite build` дає два числа для кожного файла: мініфікований код і його розмір після gzip.
- Динамічний `import()` повертає проміс об'єкта модуля, а збирач кладе такий модуль в окремий чанк.
- `lazy` вантажить компонент при першому рендері і бере експорт `default`; поки код їде, `<Suspense>` показує
  заглушку.
- Перше число журналу: головний чанк бібліотеки без розділення — 137,40 КБ gzip.

## Зупинка після частини 1: перевірте себе

**1. Звіт показує `441.14 kB │ gzip: 137.40 kB`. Що з цього поїде мережею?**

<details><summary>Відповідь</summary>

Близько 137,40 КБ: сервер стискає файл gzip, і мережею йдуть стиснені байти. 441,14 КБ — це мініфікований код, який
браузер розбиратиме й виконуватиме після розпакування.

</details>

**2. Модуль імпортують двічі через `import()`. Скільки разів виконається його код?**

<details><summary>Відповідь</summary>

Один раз. Другий `import()` повертає той самий об'єкт модуля з пам'яті, як у досліді з `counted.ts`.

</details>

**3. Компонент статистики показали, сховали й показали знову. Чи буде заглушка вдруге?**

<details><summary>Відповідь</summary>

Ні. React запам'ятав проміс завантаження і його результат, тож другий раз рендерить компонент одразу.

</details>

## Частина 2 з 2. Маршрути, водоспад і зламане розділення

З першої частини тут потрібні три речі. Звіт `vite build` показує розмір кожного чанка, і головний чанк бібліотеки без
розділення важить 137,40 КБ gzip. Динамічний `import()` змушує збирач винести модуль в окремий чанк. `lazy` і
`<Suspense>` вантажать компонент при першому рендері й показують заглушку, поки код їде. Друга частина переносить це
на маршрути і міряє в Chrome, що відчуває користувач.

## Маршрути в режимі даних: властивість `lazy`

Розділяти по компонентах можна, але найбільший і найпростіший виграш дають маршрути: людина на головній не потребує
коду жодної іншої сторінки. У режимі даних React Router маршрут має для цього власну властивість `lazy`. Сторінка
`Route Object` довідника каже: «Most properties can be lazily imported to reduce the initial bundle size», тобто
більшість властивостей маршруту можна імпортувати ліниво, щоб зменшити початковий бандл. Ліниво можна завантажити
лоадер, дію, компонент і межу помилок. Не можна — те, за чим React Router зіставляє адресу з маршрутом: `path`,
`index` і `children`. Це уточнюють сторінка `lazy` довідника React Router 6 і журнал змін версії 6.9, де властивість
з'явилася: роутер мусить знати ці властивості заздалегідь, щоб вирішити, який маршрут вантажити.

`lazy` буває двох форм. **Функційна форма** — одна функція, яка повертає об'єкт з властивостями маршруту, найчастіше
просто результат `import()` модуля, що експортує `loader` і `Component`. **Об'єктна форма** з'явилася в React Router
7.5: `lazy` — об'єкт, де кожна властивість маршруту має свою функцію завантаження, і роутер викликає їх усі одночасно.
Чим ці форми відрізняються на практиці, покаже Chrome у розділі про водоспад.

Ті самі маршрути з розділенням. Сторінку книжки тут описано чотирма способами, щоб порівняти їх на однаковій мережі:

Файл `spa/src/lab/f5-d01/routes-lazy.ts`:

```ts
// Ті самі маршрути з розділенням коду. Сторінку книжки описано чотирма способами, щоб порівняти,
// коли починається запит даних: разом з кодом сторінки чи після нього.
import type { RouteObject } from "react-router";
import { fetchBook } from "./api";
import { EffectShell } from "./EffectShell";
import { Home } from "./Home";
import { Layout } from "./Layout";

export const routes: RouteObject[] = [
  {
    path: "/",
    Component: Layout,
    children: [
      { index: true, Component: Home },
      // Об'єктна форма: лоадер і компонент — окремі модулі, маршрут вантажить їх одночасно.
      {
        path: "book/:id",
        lazy: {
          loader: async () => (await import("./book-loader")).loader,
          Component: async () => (await import("./BookPage")).default,
        },
      },
      // Лоадер записано прямо в маршруті: він у головному чанку і стартує одразу, а код сторінки ще їде.
      {
        path: "fast/:id",
        loader: ({ params }) => fetchBook(params.id ?? ""),
        lazy: { Component: async () => (await import("./BookPage")).default },
      },
      // Функційна форма з одним модулем: лоадер стане відомим лише після того, як модуль завантажився.
      { path: "slow/:id", lazy: () => import("./BookRoute") },
      // Компонентний рівень замість маршрутного: код, потім рендер, потім запит даних.
      { path: "effect/:id", Component: EffectShell },
      { path: "admin", lazy: async () => ({ Component: (await import("./Admin")).default }) },
    ],
  },
];
```

`effect/:id` показує розділення на рівні компонента: маршрут звичайний, а лінивий компонент сам вантажить свої дані в
ефекті.

Файл `spa/src/lab/f5-d01/EffectShell.tsx`:

```tsx
// Розділення на рівні компонента: лінивий компонент під <Suspense>, дані він вантажить сам в ефекті.
import { lazy, Suspense } from "react";

const BookEffect = lazy(() => import("./BookEffect"));

export function EffectShell() {
  return (
    <Suspense fallback={<p className="loading">Завантаження коду…</p>}>
      <BookEffect />
    </Suspense>
  );
}
```

Файл `spa/src/lab/f5-d01/BookEffect.tsx`:

```tsx
// Пастка дня: лінивий компонент сам вантажить свої дані в ефекті.
// Запит даних починається лише після того, як завантажився код компонента і компонент намалювався.
import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { fetchBook } from "./api";
import { BookSchema } from "./book-schema";
import type { Book } from "./books";

export default function BookEffect() {
  const { id = "" } = useParams();
  const [book, setBook] = useState<Book | null>(null);
  useEffect(() => {
    let current = true;
    fetchBook(id).then((data) => {
      if (current) setBook(BookSchema.parse(data));
    });
    return () => {
      current = false;
    };
  }, [id]);
  if (!book) return <p className="loading">Завантаження даних…</p>;
  return (
    <article>
      <h1>{book.title}</h1>
      <p>
        {book.author}, {book.year}
      </p>
    </article>
  );
}
```

`slow/:id` бере модуль, який експортує і лоадер, і компонент:

Файл `spa/src/lab/f5-d01/BookRoute.ts`:

```ts
// Модуль маршруту «все разом»: і лоадер, і компонент. Маршрут дізнається про лоадер,
// лише коли цей модуль разом з усім, що він імпортує, завантажився й виконався.
export { loader } from "./book-loader";
export { default as Component } from "./BookPage";
```

Вхід версії `lazy` такий самий, як у версії `static`, лише імпортує інші маршрути. `lazy/index.html` дослівно
збігається зі `static/index.html`.

Файл `spa/src/lab/f5-d01/lazy/main.tsx`:

```tsx
// Вхід версії з розділенням коду за маршрутами.
import { createRoot } from "react-dom/client";
import { createBrowserRouter, RouterProvider } from "react-router";
import { routes } from "../routes-lazy";

const router = createBrowserRouter(routes);
createRoot(document.getElementById("root")!).render(<RouterProvider router={router} />);
```

Зберемо:

Команди для термінала, з теки `spa`:

```bash
npx vite build --config src/lab/f5-d01/vite.config.ts --mode lazy
```

```text
$ npx vite build --config src/lab/f5-d01/vite.config.ts --mode lazy
vite v8.3.6 building client environment for lazy...
transforming...
✓ 202 modules transformed.
rendering chunks...
computing gzip size...
src/lab/f5-d01/dist/lazy/index.html                        0.25 kB │ gzip:   0.21 kB
src/lab/f5-d01/dist/lazy/.vite/manifest.json               1.51 kB │ gzip:   0.36 kB
src/lab/f5-d01/dist/lazy/assets/book-loader-DztTdku6.js    0.10 kB │ gzip:   0.12 kB
src/lab/f5-d01/dist/lazy/assets/BookRoute-CDMgSo-M.js      0.12 kB │ gzip:   0.11 kB
src/lab/f5-d01/dist/lazy/assets/BookPage-BhMuP58X.js       0.27 kB │ gzip:   0.21 kB
src/lab/f5-d01/dist/lazy/assets/BookEffect-BJnR_4Fi.js     0.51 kB │ gzip:   0.38 kB
src/lab/f5-d01/dist/lazy/assets/Admin-Cu-0vidR.js         39.72 kB │ gzip:  14.06 kB
src/lab/f5-d01/dist/lazy/assets/book-schema-DIMNpcxv.js   83.91 kB │ gzip:  24.12 kB
src/lab/f5-d01/dist/lazy/assets/index-C4TsKxBO.js        319.58 kB │ gzip: 101.12 kB
✓ built in 273ms
```

| Файл | Що в ньому | КБ gzip |
|---|---|---|
| `index-….js` | React, React DOM, React Router, каркас, головна, запит книжки | 101,12 |
| `book-schema-….js` | zod і схема книжки: спільне для сторінки книжки, `BookEffect` і адмінки | 24,12 |
| `Admin-….js` | форма адмінки і react-hook-form | 14,06 |
| `BookEffect-….js`, `BookPage-….js`, `BookRoute-….js`, `book-loader-….js` | маленькі модулі сторінки книжки | 0,11–0,38 |

Головний чанк схуд з 137,40 до 101,12 КБ gzip, тобто на 36,28 КБ, на чверть. Це друге число для журналу. Зверніть
увагу на `book-schema`: zod потрібен трьом лінивим модулям, і Vite не повторює його в кожному, а виносить у **спільний
чанк**. Головна сторінка його не вантажить.

Маніфест показує, хто кого імпортує:

```text
$ cat src/lab/f5-d01/dist/lazy/.vite/manifest.json
{
  "../Admin.tsx": {
    "file": "assets/Admin-Cu-0vidR.js",
    "name": "Admin",
    "src": "../Admin.tsx",
    "isDynamicEntry": true,
    "imports": [
      "index.html",
      "_book-schema-DIMNpcxv.js"
    ]
  },
  "../BookEffect.tsx": {
    "file": "assets/BookEffect-BJnR_4Fi.js",
    "name": "BookEffect",
    "src": "../BookEffect.tsx",
    "isDynamicEntry": true,
    "imports": [
      "index.html",
      "_book-schema-DIMNpcxv.js"
    ]
  },
  "../BookPage.tsx": {
    "file": "assets/BookPage-BhMuP58X.js",
    "name": "BookPage",
    "src": "../BookPage.tsx",
    "isDynamicEntry": true,
    "imports": [
      "index.html",
      "_book-schema-DIMNpcxv.js"
    ]
  },
  "../BookRoute.ts": {
    "file": "assets/BookRoute-CDMgSo-M.js",
    "name": "BookRoute",
    "src": "../BookRoute.ts",
    "isDynamicEntry": true,
    "imports": [
      "../book-loader.ts",
      "../BookPage.tsx"
    ]
  },
  "../book-loader.ts": {
    "file": "assets/book-loader-DztTdku6.js",
    "name": "book-loader",
    "src": "../book-loader.ts",
    "isDynamicEntry": true,
    "imports": [
      "index.html"
    ]
  },
  "_book-schema-DIMNpcxv.js": {
    "file": "assets/book-schema-DIMNpcxv.js",
    "name": "book-schema"
  },
  "index.html": {
    "file": "assets/index-C4TsKxBO.js",
    "name": "index",
    "src": "index.html",
    "isEntry": true,
    "dynamicImports": [
      "../BookEffect.tsx",
      "../book-loader.ts",
      "../BookPage.tsx",
      "../BookRoute.ts",
      "../Admin.tsx"
    ]
  }
}
```

Головний чанк записано під ключем `index.html` з `isEntry: true`, а в його `dynamicImports` — шість модулів, які він
вантажить динамічно. Кожен з цих модулів має `isDynamicEntry: true`. `Admin.tsx` імпортує `index.html` (з головного
чанка він бере React) і спільний `_book-schema-….js`. Самий `index.html` збірки підключає лише головний чанк.

## Що бачить браузер

Числа зі звіту — це байти. Користувача цікавить час. Щоб його поміряти, потрібен сервер, який віддає зібрані файли
так, як справжній хостинг: стиснені gzip, з адресою книжки, що відповідає не одразу.

Файл `spa/src/lab/f5-d01/server.ts`, запуск з теки `spa` після збірки: `node src/lab/f5-d01/server.ts lazy`:

```ts
/// <reference types="node" />
// Сервер дослідів: віддає зібрану версію застосунку, стиснуту gzip, як справжній хостинг,
// і «API» книжок із затримкою 300 мс.
// Запуск з теки spa після збірки: node src/lab/f5-d01/server.ts lazy   (або static, mixed)
import { existsSync, readFileSync } from "node:fs";
import { createServer } from "node:http";
import { extname, join } from "node:path";
import { gzipSync } from "node:zlib";
import { BOOKS } from "./books.ts";

const version = process.argv[2] ?? "lazy";
const root = join(import.meta.dirname, "dist", version);
const TYPES: Record<string, string> = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css" };

createServer((req, res) => {
  const url = new URL(req.url ?? "/", "http://localhost");
  const api = url.pathname.match(/^\/api\/books\/(\d+)$/);
  if (api) {
    // Сервер «думає» 300 мс, як справжня база даних під навантаженням.
    const book = BOOKS.find((b) => b.id === Number(api[1]));
    setTimeout(() => {
      res.writeHead(book ? 200 : 404, { "Content-Type": "application/json" }).end(JSON.stringify(book ?? null));
    }, 300);
    return;
  }
  // Файл зі збірки, а для будь-якої іншої адреси — index.html: маршрути розбирає вже браузер.
  const file = join(root, url.pathname);
  const path = url.pathname !== "/" && existsSync(file) ? file : join(root, "index.html");
  const gzip = /\bgzip\b/.test(String(req.headers["accept-encoding"] ?? ""));
  res.writeHead(200, {
    "Content-Type": TYPES[extname(path)] ?? "application/octet-stream",
    "Cache-Control": "no-store",
    ...(gzip ? { "Content-Encoding": "gzip" } : {}),
  });
  res.end(gzip ? gzipSync(readFileSync(path)) : readFileSync(path));
}).listen(5186, "127.0.0.1", () => console.log(`версія ${version}: http://127.0.0.1:5186/`));
```

Сервер віддає `index.html` на будь-яку адресу, якої немає серед файлів збірки, бо маршрути SPA розбирає вже браузер.
Запит `/api/books/1` він «обдумує» 300 мс.

Скрипт керував Chrome без вікна через протокол інструментів розробника. Він сповільнив мережу так, як вкладка Network
інструментів розробника вміє зробити вручну: 150 мс затримки на кожен запит і 200 КБ на секунду вниз, як на повільному
мобільному інтернеті. Кеш браузера вимкнено. Скрипт тричі відкрив головну кожної версії і записав, на котрій
мілісекунді від початку завантаження з'явився заголовок «Книжки». Після кожної версії він записав, які файли браузер
завантажив і скільки байтів вони займали з заголовками відповіді.

Протокол інструментів розробника — набір команд, якими програма керує браузером: відкрити адресу, сповільнити мережу,
прочитати журнал завантажень. Команди надсилає маленький клієнт `cdp.mjs`, той самий, що в лекції «Тести
компонентів». Перед запуском мають працювати Chrome з відкритим протоколом, наприклад
`google-chrome --headless=new --remote-debugging-port=9222` (інший порт передайте змінною `CDP_PORT`), і сервер
дослідів з потрібною версією, наприклад `node src/lab/f5-d01/server.ts static`. Скрипт запускають тричі, для версій
`static`, `lazy` і `mixed`, щоразу перезапустивши сервер з іншою версією.

Файл `spa/src/lab/f5-d01/cdp.mjs`:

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

Файл `spa/src/lab/f5-d01/chrome-home.mjs`, запуск з теки `spa`: `node src/lab/f5-d01/chrome-home.mjs http://127.0.0.1:5186 static`:

```js
// Головна сторінка в справжньому Chrome: за скільки мілісекунд після початку завантаження з'являється заголовок і які
// файли браузер завантажив. Мережу сповільнено: затримка 150 мс, 200 КБ на секунду вниз. Три відкриття, щоб побачити
// розкид. Перед запуском мають працювати Chrome з відкритим протоколом інструментів розробника і сервер дослідів
// node src/lab/f5-d01/server.ts з потрібною версією. Виклик: node src/lab/f5-d01/chrome-home.mjs АДРЕСА ВЕРСІЯ
import { openPage } from './cdp.mjs'

const [base, version] = process.argv.slice(2)
const times = []
let files = ''
for (let run = 0; run < 3; run++) {
  const page = await openPage()
  await page.send('Network.setCacheDisabled', { cacheDisabled: true })
  await page.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 200_000, uploadThroughput: 100_000 })
  await page.send('Page.addScriptToEvaluateOnNewDocument', { source: `new MutationObserver(() => { if (!window.__h1 && document.querySelector('h1')) window.__h1 = performance.now() }).observe(document, { childList: true, subtree: true })` })
  await page.goto(base + '/')
  await page.sleep(6000)
  times.push(Math.round(await page.evaluate('window.__h1')))
  files = await page.evaluate(`performance.getEntriesByType('resource').map((e) => e.name.replace(location.origin + '/assets/', '') + ' ' + (e.transferSize / 1000).toFixed(1) + ' КБ').join(', ')`)
  await page.close()
}
console.log(`версія ${version}: заголовок «Книжки» о ${times.join(', ')} мс; файли: ${files}`)
process.exit(0)
```

```text
$ node src/lab/f5-d01/chrome-home.mjs http://127.0.0.1:5186 static
$ node src/lab/f5-d01/chrome-home.mjs http://127.0.0.1:5186 lazy
$ node src/lab/f5-d01/chrome-home.mjs http://127.0.0.1:5186 mixed
версія static: заголовок «Книжки» о 1038, 1040, 1039 мс; файли: index-B7GRs3EO.js 136.3 КБ
версія lazy: заголовок «Книжки» о 857, 847, 851 мс; файли: index-C4TsKxBO.js 100.3 КБ
версія mixed: заголовок «Книжки» о 1104, 1063, 1061 мс; файли: index-D-8XBm8o.js 137.4 КБ
```

Повторний запуск 14.12.2026 дав ті самі файли тих самих розмірів і близькі числа: 1032–1045 мс для `static`, 840–851
мс для `lazy`.

На повільній мережі головна версії з розділенням з'являється на 190 мс раніше: близько 850 мс проти 1040. Різниця — це
36 КБ, які не поїхали мережею, і код, який браузер не розбирав. Версію `mixed` пояснює розділ про статичний імпорт
нижче.

Тепер переходи. Скрипт відкривав головну версії `lazy`, чекав, поки вона завантажиться, справжніми подіями миші клацав
посилання і записував кожен файл, завантажений після клацання: коли почався запит і коли прийшов останній байт, у
мілісекундах від клацання. Окремо він записував, коли з'явився заголовок нової сторінки. Сервер дослідів має
працювати з версією `lazy`.

Файл `spa/src/lab/f5-d01/chrome-split.mjs`, запуск з теки `spa`: `node src/lab/f5-d01/chrome-split.mjs http://127.0.0.1:5186 /book/1 /fast/1 /slow/1 /effect/1 /admin`:

```js
// Переходи в справжньому Chrome: які файли вантажить кожен перехід і коли з'являється заголовок нової сторінки. Мережу
// сповільнено, як на повільному мобільному: затримка 150 мс, 200 КБ на секунду вниз. Перед запуском мають працювати
// Chrome з відкритим протоколом інструментів розробника і сервер дослідів з версією lazy.
// Виклик: node src/lab/f5-d01/chrome-split.mjs http://127.0.0.1:5186 /book/1 /fast/1 /slow/1 /effect/1 /admin
import { openPage } from './cdp.mjs'

const [base, ...paths] = process.argv.slice(2)
const short = (u) => u.replace(base, '').replace(/^\/assets\//, '').replace(/-[\w-]{8}\.js$/, '.js')

for (const path of paths) {
  const page = await openPage()
  const errors = []
  page.on((m) => {
    if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description?.split('\n')[0])
  })
  await page.send('Network.setCacheDisabled', { cacheDisabled: true })
  await page.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 200_000, uploadThroughput: 100_000 })
  await page.goto(base + '/')
  await page.sleep(4000)
  const before = JSON.parse(await page.evaluate(`JSON.stringify(performance.getEntriesByType('resource').map((e) => e.name))`))
  // Клацання справжніми подіями миші по посиланню з потрібною адресою.
  const box = await page.evaluate(`(() => { const r = document.querySelector('a[href="${path}"]').getBoundingClientRect(); return [r.x + 3, r.y + 3] })()`)
  await page.evaluate(`window.__click = performance.now(); new MutationObserver(() => { const h = document.querySelector('h1'); if (h && h.textContent !== '${process.env.HOME_H1 ?? 'Книжки'}' && !window.__h1) window.__h1 = [performance.now(), h.textContent] }).observe(document, { childList: true, subtree: true, characterData: true })`)
  for (const type of ['mousePressed', 'mouseReleased']) await page.send('Input.dispatchMouseEvent', { type, x: box[0], y: box[1], button: 'left', clickCount: 1 })
  await page.sleep(5000)
  const r = JSON.parse(await page.evaluate(`JSON.stringify({ click: window.__click, h1: window.__h1, res: performance.getEntriesByType('resource').filter((e) => e.startTime >= window.__click).map((e) => [e.name, e.startTime, e.responseEnd]) })`))
  console.log(`${path}`)
  console.log(`  до клацання завантажено: ${before.map(short).join(', ')}`)
  for (const [name, start, end] of r.res)
    console.log(`  ${short(name).padEnd(18)} від ${String(Math.round(start - r.click)).padStart(4)} до ${String(Math.round(end - r.click)).padStart(4)} мс`)
  console.log(`  заголовок «${r.h1?.[1]}» о ${r.h1 ? Math.round(r.h1[0] - r.click) : '—'} мс після клацання`)
  for (const e of errors) console.log('  помилка: ' + e)
  await page.close()
}
process.exit(0)
```

```text
$ node src/lab/f5-d01/chrome-split.mjs http://127.0.0.1:5186 /book/1 /fast/1 /slow/1 /effect/1 /admin
/book/1
  до клацання завантажено: index.js
  BookPage.js        від    7 до  166 мс
  book-schema.js     від    7 до  301 мс
  book-loader.js     від    9 до  182 мс
  /api/books/1       від  183 до  488 мс
  заголовок «Кобзар» о 494 мс після клацання
/fast/1
  до клацання завантажено: index.js
  BookPage.js        від    7 до  166 мс
  book-schema.js     від    8 до  294 мс
  /api/books/1       від   11 до  316 мс
  заголовок «Кобзар» о 322 мс після клацання
/slow/1
  до клацання завантажено: index.js
  BookRoute.js       від    7 до  165 мс
  book-loader.js     від    7 до  173 мс
  BookPage.js        від    7 до  181 мс
  book-schema.js     від    8 до  308 мс
  /api/books/1       від  315 до  623 мс
  заголовок «Кобзар» о 629 мс після клацання
/effect/1
  до клацання завантажено: index.js
  BookEffect.js      від   24 до  184 мс
  book-schema.js     від   24 до  309 мс
  /api/books/1       від  329 до  640 мс
  заголовок «Кобзар» о 643 мс після клацання
/admin
  до клацання завантажено: index.js
  Admin.js           від    7 до  302 мс
  book-schema.js     від    7 до  362 мс
  заголовок «Адмінка бібліотеки» о 375 мс після клацання
```

Повторний запуск 14.12.2026 дав той самий порядок файлів і запитів, а мілісекунди відрізнялися на кілька одиниць:
наприклад, заголовок «Кобзар» на `/book/1` з'явився о 502 мс замість 494.

Перевірка плану виконана: до клацання браузер завантажив лише головний чанк `index.js`, а `Admin.js` поїхав лише після
клацання «Адмінка». Решту виводу розбирає наступний розділ.

## Водоспад «код, потім дані»

Чотири маршрути показують ту саму книжку, а заголовок з'являється в різний час:

| Маршрут | Як описано | Запит даних почався | Заголовок |
|---|---|---|---|
| `fast/1` | лоадер прямо в маршруті, компонент через `lazy` | 11 мс | 322 мс |
| `book/1` | об'єктна форма: лоадер і компонент окремими модулями | 183 мс | 494 мс |
| `slow/1` | функційна форма: один модуль з лоадером і компонентом | 315 мс | 629 мс |
| `effect/1` | лінивий компонент вантажить дані в ефекті | 329 мс | 643 мс |

Причина різниці — у тому, коли маршрут дізнається про лоадер. У `slow/1` лоадер лежить у тому самому модулі, що й
компонент. Роутер не може викликати функцію, якої ще не має, тож він чекає, поки приїде весь модуль з усіма його
залежностями, і лише потім запускає запит даних. Такий ланцюжок «спершу код, потім дані» називають **водоспадом**:
кожен крок починається, коли закінчився попередній, як вода, що падає з уступу на уступ. Довідник React описує саме
цей випадок у розділі `Code-splitting`: якщо лінивий компонент вантажить свої дані лише після того, як намалювався,
«you are now waiting twice», ви чекаєте двічі. `effect/1` — та сама пастка на рівні компонента, і вона з'являється тим
самим водоспадом: запит даних почався на 329-й мілісекунді, коли код уже приїхав і компонент намалював «Завантаження
даних…».

У `book/1` об'єктна форма вантажить модуль лоадера і модуль сторінки одночасно. Модуль лоадера крихітний і приїхав за
одну поїздку мережею, на 182-й мілісекунді, а сторінка з zod їхала до 301-ї. Запит даних почався, поки код сторінки ще
був у дорозі, і заголовок з'явився на 135 мс раніше, ніж у `slow/1`.

У `fast/1` лоадер записано прямо в маршруті, тож його код уже є в головному чанку. Запит даних стартував на 11-й
мілісекунді, паралельно з кодом сторінки, і заголовок з'явився найраніше. Сторінка `lazy` довідника React Router 6
називає це оптимізацією: якщо лоадер визначено в маршруті статично, роутер викликає його паралельно з функцією `lazy`.
У документації ліній 7 і 8 такого розділу немає, а наш запуск на 8.5.3 показав ту саму поведінку. Ціна — код лоадера в
головному чанку, тож так роблять з невеликими лоадерами.

Ще одна деталь у виводі. У `slow/1` браузер почав вантажити `BookRoute.js`, `book-loader.js`, `BookPage.js` і
`book-schema.js` майже одночасно, на 7–8-й мілісекунді, хоча про три останні браузер міг би дізнатися лише з коду
`BookRoute.js`. Так працює оптимізація Vite, описана в розділі `Async Chunk Loading Optimization` довідки: Vite
переписує кожен динамічний `import()` так, щоб разом з чанком одразу вантажились і всі чанки, які він імпортує, «in
parallel». Без неї ланцюжок чанків був би ще одним водоспадом. Карта цих залежностей лежить у головному чанку збірки,
у змінній `__vite__mapDeps`.

Висновок для маршрутів: лоадер не повинен чекати коду сторінки. Дайте його маршруту статично, якщо він маленький, або
окремим модулем в об'єктній формі `lazy`. Функційну форму з одним модулем, де лежать і лоадер, і компонент, залиште
для сторінок без даних, як-от адмінка.

## Як один статичний імпорт ламає розділення

Розділення тримається на тому, що модуль імпортують лише динамічно. Версія `mixed` має ті самі ліниві маршрути, але
вхід захотів показати назву адмінки в заголовку вкладки й імпортував рядок `ADMIN_TITLE` статично:

Файл `spa/src/lab/f5-d01/mixed/main.tsx`:

```tsx
// Вхід версії, де розділення зламано: маршрути ті самі ліниві, але вхід ще й статично імпортує
// рядок з модуля адмінки, щоб показати його в заголовку вкладки.
import { createRoot } from "react-dom/client";
import { createBrowserRouter, RouterProvider } from "react-router";
import { ADMIN_TITLE } from "../Admin";
import { routes } from "../routes-lazy";

document.title = `Бібліотека · є ${ADMIN_TITLE.toLowerCase()}`;
const router = createBrowserRouter(routes);
createRoot(document.getElementById("root")!).render(<RouterProvider router={router} />);
```

Команди для термінала, з теки `spa`:

```bash
npx vite build --config src/lab/f5-d01/vite.config.ts --mode mixed
```

```text
$ npx vite build --config src/lab/f5-d01/vite.config.ts --mode mixed
vite v8.3.6 building client environment for mixed...
transforming...
✓ 202 modules transformed.
rendering chunks...
computing gzip size...
src/lab/f5-d01/dist/mixed/index.html                        0.25 kB │ gzip:   0.21 kB
src/lab/f5-d01/dist/mixed/.vite/manifest.json               1.11 kB │ gzip:   0.30 kB
src/lab/f5-d01/dist/mixed/assets/book-loader-CGkChoce.js    0.10 kB │ gzip:   0.11 kB
src/lab/f5-d01/dist/mixed/assets/BookRoute-jFLUpU46.js      0.12 kB │ gzip:   0.11 kB
src/lab/f5-d01/dist/mixed/assets/BookPage-DHyNVDNR.js       0.24 kB │ gzip:   0.18 kB
src/lab/f5-d01/dist/mixed/assets/BookEffect-DiE7sk7i.js     0.47 kB │ gzip:   0.35 kB
src/lab/f5-d01/dist/mixed/assets/index-D-8XBm8o.js        443.95 kB │ gzip: 138.51 kB
[INEFFECTIVE_DYNAMIC_IMPORT] src/lab/f5-d01/Admin.tsx is dynamically imported by src/lab/f5-d01/routes-lazy.ts but also statically imported by src/lab/f5-d01/mixed/main.tsx, dynamic import will not move module into another chunk.
✓ built in 355ms
```

Чанка `Admin` більше немає, а головний важить 138,51 КБ gzip, навіть більше, ніж без розділення. Модуль не може лежати
в двох місцях одночасно. Якщо хоч один статичний імпорт тягне його в головний чанк, динамічний імпорт уже нічого не
виносить, і Vite про це попереджає: `INEFFECTIVE_DYNAMIC_IMPORT`, «dynamic import will not move module into another
chunk». Разом з адмінкою в головний чанк повернувся zod, бо його статично імпортує `Admin.tsx`. Зайві 1,1 КБ понад
версію `static` дає код для завантаження лінивих чанків: у головному чанку `mixed`, як і в `lazy`, є карта
`__vite__mapDeps`, хоча адмінку вона вже не виносить. У Chrome головна версії `mixed` з'являлася на 1061–1104 мс, як і
без розділення.

Це попередження варто шукати у звіті після кожної зміни імпортів. Найчастіше його викликають дрібниці: константа, тип,
допоміжна функція, імпортовані з лінивого модуля в головний.

## Коли чанк не завантажився

Лінивий чанк вантажиться мережею, а мережа ламається. Найчастіший випадок описує розділ `Load Error Handling` довідки
Vite. Ви викотили нову версію, і хостинг видалив файли старої. Користувач, який відкрив сайт до викоту, клацає
посилання, і його старий головний чанк просить старий чанк маршруту, якого вже немає.

Що тоді робить React, каже довідник `lazy`: якщо проміс завантаження відхилено, React кидає причину до найближчої межі
помилок. Межу помилок ви бачили в дні 40. Важлива деталь: React запам'ятовує і відхилений проміс, тож повторний рендер
того самого лінивого компонента дає ту саму помилку, а функцію завантаження React більше не викликає. Теорія дня
показує це дослідом.

Vite для цього випадку створює подію `vite:preloadError` на `window`. Довідка пропонує слухати її і перезавантажувати
сторінку, щоб користувач отримав новий `index.html` з новими іменами чанків. Тоді `index.html` треба віддавати із
заголовком `Cache-Control: no-cache`, інакше браузер візьме старий з кешу. Код, що створює цю подію, вже є в нашому
головному чанку: у ньому стоїть рядок `` new Event(`vite:preloadError`,{cancelable:!0}) ``. Від вас потрібен лише
обробник. Як налаштувати заголовки хостингу, вчить день про викот статики.

## Карта бандла

План пропонує за бажанням подивитися на **карту бандла**: картинку, де кожен модуль — прямокутник площею за його
розміром. Її малює плагін `rollup-plugin-visualizer`. Його документації немає в примірниках, тож перевірити сумісність
можна лише з даних пакета. Команда `npm view rollup-plugin-visualizer version peerDependencies` у нашому запуску
показала версію 7.3.0, яка працює з `rolldown` версій `1.x`. Vite 8 збирає код саме Rolldown, і в нашому
`node_modules` стоїть `rolldown` 1.2.16, тож за даними пакета вони сумісні. Ми плагін не ставили і не запускали. Без
нього ту саму відповідь на питання «що де лежить» дають звіт `vite build` і маніфест.

## Що виконалося де

| Що | Коли й де | Що бачить користувач |
|---|---|---|
| розділення на чанки | на збірці, у `vite build` | менший головний чанк, головна з'являється раніше |
| завантаження лінивого чанка | у браузері, коли роутер чи React уперше потребує модуль | рядок «Завантаження…» або заглушку `<Suspense>` |
| попереднє завантаження спільних чанків | у браузері, разом з лінивим чанком | менше поїздок мережею |
| лоадер маршруту | у браузері, паралельно з кодом сторінки чи після нього | різний час до появи даних |

## Файли дослідів

Усі файли лекції лежать у теці `spa/src/lab/f5-d01/`. Три версії застосунку мають свої теки `static/`, `lazy/` і
`mixed/`, а збірки лягають у `spa/src/lab/f5-d01/dist/<версія>`. Сервер `server.ts` віддає одну зібрану версію, назву
якої отримує параметром.

## Як перевірити самому

Команди для термінала, з теки `spa`:

```bash
npx vite build --config src/lab/f5-d01/vite.config.ts --mode static
npx vite build --config src/lab/f5-d01/vite.config.ts --mode lazy
npx vite build --config src/lab/f5-d01/vite.config.ts --mode mixed
node src/lab/f5-d01/server.ts lazy
npx vitest run src/lab/f5-d01 --reporter=verbose --disable-console-intercept
npx tsc --noEmit -p tsconfig.app.json
npx eslint src/lab/f5-d01
```

Сервер працює на `http://127.0.0.1:5186/`. Відкрийте його в Chrome, на вкладці Network інструментів розробника
увімкніть «Disable cache» і сповільнення мережі, наприклад готовий профіль повільної мобільної мережі. Перезавантажте
головну й подивіться, що завантажилось, потім клацніть «Адмінка» і кожне з посилань на першу книжку. Колонка Waterfall
покаже водоспад: у `slow` і `effect` рядок `/api/books/1` починається після рядків чанків, у `fast` — разом з ними.
Щоб віддати іншу версію, зупиніть сервер клавішами Ctrl+C і запустіть його з назвою `static` чи `mixed`. Ті самі
заміри без рук дають скрипти `chrome-home.mjs` і `chrome-split.mjs` з розділу «Що бачить браузер», поки працюють
сервер і Chrome з відкритим протоколом.

Команда `tsc` перевіряє типи всього `spa/src`, тож помилки з файлів інших днів у її виводі теж будуть: `--noEmit`
просить лише перевірити, нічого не записуючи на диск, а `-p tsconfig.app.json` каже, яким файлом налаштувань
користуватися. Команда `eslint` запускає лінтер, тобто програму, що шукає в коді типові помилки й порушення правил.

## Типові хибні уявлення

**«Розділив код — і сторінка стала швидшою».** Лише якщо з головного чанка справді щось пішло. Один статичний імпорт
повертає модуль назад, і звіт попереджає про це `INEFFECTIVE_DYNAMIC_IMPORT`.

**«Лінивий маршрут вантажить код і дані паралельно сам по собі».** Функційна форма з одним модулем дає водоспад:
лоадер стає відомим лише після коду. Паралельність дають статичний лоадер або об'єктна форма `lazy`.

**«Раз код у пам'яті, лінивий компонент з'являється миттєво».** Лише для того самого лінивого компонента. Новий,
створений `lazy` ще раз, вантажиться заново й призупиняється, як показує загадка теорії.

**«Ділити треба все, кожен компонент».** Кожен чанк — ще одна поїздка мережею. Найбільший виграш дають маршрути й
великі рідкісні частини, як адмінка чи редактор.

**«Розмір у звіті — це те, що поїде мережею».** Мережею їде розмір з колонки `gzip`, а перша колонка — це код, який
браузер розбиратиме й виконуватиме.

## Як це проявиться далі

День 3 цієї фази міряє LCP, тобто час, коли намальовано найбільший елемент сторінки, і там ви побачите, як менший
головний чанк зсуває цю мітку. День 5 запускає перевірки на кожен запит на злиття, і звіт `vite build` стане частиною
цих перевірок. У дні про викот статики знадобляться заголовки кешу: довгий кеш для чанків з хешем у назві і `no-cache`
для `index.html`.

## Перевірте себе

**1. Що повертає `import("./counted")`?**

<details><summary>Відповідь</summary>

Проміс об'єкта модуля. Властивості об'єкта — експорти модуля, експорт за замовчуванням лежить у `default`. Код модуля
виконується один раз, а другий `import()` дає той самий об'єкт.

</details>

**2. Чому `lazy` потребує експорту за замовчуванням?**

<details><summary>Відповідь</summary>

React рендерить властивість `.default` того, чим виконався проміс. Якщо модуль має лише іменований експорт, `default`
немає. Іменований експорт перетворюють так: `import("./X").then((m) => ({ default: m.X }))`.

</details>

**3. У звіті головний чанк `319.58 kB │ gzip: 101.12 kB`. Яке число записати в журнал як «КБ gzip» і що означає
інше?**

<details><summary>Відповідь</summary>

101,12 — стільки байтів поїде мережею після стиснення. 319,58 — розмір мініфікованого коду, який браузер розбиратиме й
виконуватиме.

</details>

**4. Маршрут описано як `lazy: () => import("./BookRoute")`, де модуль експортує `loader` і `Component`. Коли
почнеться запит даних?**

<details><summary>Відповідь</summary>

Після того як завантажився весь модуль з його залежностями: у нашому запуску на 315-й мілісекунді проти 11-ї для
статичного лоадера. Це водоспад «код, потім дані».

</details>

**5. Після вашої зміни у звіті з'явилося `INEFFECTIVE_DYNAMIC_IMPORT` для `Admin.tsx`. Що сталося і як шукати
причину?**

<details><summary>Відповідь</summary>

Хтось імпортує `Admin.tsx` статично, тож модуль лишився в головному чанку. Попередження називає файл зі статичним
імпортом. Те, що там потрібно, наприклад константу, виносять в окремий маленький модуль.

</details>

**6. Користувач клацнув посилання через годину після викоту нової версії, і сторінка показала помилку завантаження
модуля. Чому і що допоможе?**

<details><summary>Відповідь</summary>

Його старий головний чанк просить старий лінивий чанк, якого на хостингу вже немає. Допомагає обробник події
`vite:preloadError`, що перезавантажує сторінку, разом із заголовком `Cache-Control: no-cache` для `index.html`.

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| збирач | програма, що склеює модулі застосунку у файли для браузера; у нас Vite |
| бандл | усі файли, які дав збирач |
| чанк | один файл JavaScript бандла |
| головний чанк | чанк, який підключає `index.html`; браузер вантажить його першим |
| спільний чанк | чанк з кодом, потрібним кільком лінивим чанкам |
| мініфікація | стискання коду: без пробілів і коментарів, з короткими іменами |
| gzip | алгоритм стиснення, яким сервер стискає файли перед відправкою |
| хеш у назві файла | відбиток вмісту; міняється, лише коли змінився вміст |
| динамічний `import()` | вираз, що вантажить модуль під час виконання і повертає проміс об'єкта модуля |
| об'єкт модуля | об'єкт, властивості якого — експорти модуля |
| `lazy` | функція React, що робить з функції завантаження компонент, який вантажиться при першому рендері |
| `lazy` маршруту | властивість маршруту React Router, що вантажить його лоадер, компонент та інше пізніше |
| водоспад | ланцюжок завантажень, де кожне починається після попереднього |
| маніфест | файл збірки, де записано, який модуль у якому чанку і хто кого імпортує |

## Що читати далі

- [Розбір читання до цього дня](../reading/f5-d01-reading.md): що саме написано на сторінках `Building for Production`
  довідки Vite, `Route Object` і `lazy` довідника React Router, `lazy` і `Build a React app from Scratch` довідника
  React, з дослівним запуском прикладу з розділу `lazy` сторінки `Route Object`.

---

Лекцію написано для цього плану. Вона спирається на документацію React 19, React Router і Vite та на власні запуски,
описані поруч із кожним результатом. Тексти переказано своїми словами, а права на них належать їхнім авторам.
