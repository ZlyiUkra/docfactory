# Розбір читання. Фаза 5, день 1. Розділення коду

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні п'ять сторінок з трьох довідників. З довідки Vite — `Building for Production` і розділ `Build
Optimizations` сторінки `Features`. З довідника React Router — `Route Object`, розділ `lazy`. З довідника React —
сторінка `lazy` і розділ `Code-splitting` сторінки `Build a React app from Scratch`. Читайте в такому порядку: спершу
лекцію, потім `lazy` довідника React, потім `Route Object`, потім розділ `Code-splitting`, а `Building for Production`
наостанок. `lazy` займе 15 хвилин, `Route Object` 5, `Code-splitting` 5, `Building for Production` 10.

Сервер `react-docs` тримає довідник React 19.3, сервер `react-router-docs` — документацію React Router до версії
8.4.0, сервер `vite-docs` — документацію Vite 8.3.2. У нашому запуску стояли React 19.3.1, React Router 8.5.3 і Vite
8.3.6. Запускали ми приклад з розділу `lazy` сторінки `Route Object`: його код і вивід стоять у розділі про цю
сторінку. Твердження, біля яких стоять слова «наш запуск», перевірено в цих версіях, у Vitest 5.1.0 і в Chrome 158 без
вікна. Документацію React Router поширюють за ліцензією MIT, тому приклад наведено дослівно.

## React: `lazy`

**Де читати:** [react.dev/reference/react/lazy](https://react.dev/reference/react/lazy).

**Що це за текст.** Довідкова сторінка функції `lazy`: що вона приймає й повертає, як показати заглушку під час
завантаження і чому стан лінивого компонента буває скинуто.

**Якщо часу мало,** прочитайте `Reference`, `Lazy-loading components with Suspense` і `Troubleshooting`.

Розділ `Reference` складається з двох частин. `lazy(load)` описує саму функцію: її викликають поза компонентами, вона
повертає компонент, а поки його код вантажиться, спроба відрендерити його «will suspend», тобто призупиняє рендер.
Друга частина, `load function`, описує функцію завантаження. Вона не має параметрів і мусить повернути проміс або
інший **thenable**. Thenable — будь-який об'єкт з методом `then`, схожий на проміс. Результат має містити властивість
`.default` з компонентом React: функцією, `memo` чи `forwardRef`.

Найважливіший абзац сторінки — опис параметра `load`. React не викликає `load`, доки компонент не спробують
відрендерити вперше. Проміс і його результат React запам'ятовує, тож `load` викликається не більше разу. Якщо проміс
відхилено, React кидає причину до найближчої межі помилок. Теорія дня показує, що з цього випливає після невдалого
завантаження: повтор з тим самим лінивим компонентом дає ту саму помилку.

`Lazy-loading components with Suspense` має приклад редактора Markdown з чекбоксом «Show preview». Перегляд
вантажиться через `lazy` зі штучною затримкою у дві секунди. Приклад потребує пакета `remarkable`, якого в нашому
`spa` немає, тож ми його не запускали. Ту саму поведінку показує дослід лекції зі статистикою: заглушка лише під час
першого показу.

Розділ `Troubleshooting` має один пункт: «My lazy component's state gets reset unexpectedly». Довідник радить
оголошувати `lazy` на верхньому рівні модуля і каже, що `lazy` всередині компонента скине весь стан на кожному
рендері. Наш запуск у загадці теорії показав інше: у React 19.3.1 лічильник лінивої вітрини після нового рендеру
лишився тим самим, а сама вітрина на мить зникла за заглушкою. Причину ми знайшли в коді `react-dom`, вона розібрана в
теорії. Висновок довідника однаково правильний: оголошувати `lazy` всередині компонента не можна.

## React Router: `Route Object`, розділ `lazy`

**Де читати:** [reactrouter.com/start/data/route-object](https://reactrouter.com/start/data/route-object), розділ
`lazy`.

**Що це за текст.** Сторінка розділу Data Mode, що описує властивості об'єкта маршруту: `path`, `loader`, `action`,
`Component`, `ErrorBoundary` та інші. Розділ `lazy` займає кілька рядків.

Розділ каже: «Most properties can be lazily imported to reduce the initial bundle size». Більшість властивостей
маршруту можна імпортувати ліниво, щоб зменшити початковий бандл. Далі стоїть приклад, де функція `lazy` вантажить
компонент і лоадер одночасно через `Promise.all`. Коментар у прикладі каже «load component and loader in parallel
before rendering».

Ми запустили приклад дослівно. Модулів `./app` і `./app-loader` сторінка не показує, тож ми написали найпростіші:
компонент за замовчуванням і функцію `loader`. До самого маршруту додано лише імпорт `createBrowserRouter` і `export
const router =`, щоб тест міг його взяти:

Файл `spa/src/lab/f5-d01/docs/route-object/app.jsx`:

```jsx
// Модуль, якого приклад не показує: компонент сторінки /app, експортований за замовчуванням.
export default function App() {
  return <h1>Застосунок</h1>;
}
```

Файл `spa/src/lab/f5-d01/docs/route-object/app-loader.js`:

```js
// Модуль, якого приклад не показує: лоадер сторінки /app.
export async function loader() {
  return { user: "Оксана" };
}
```

Файл `spa/src/lab/f5-d01/docs/route-object/router.jsx`:

```jsx
// Приклад зі сторінки React Router «Route Object», розділ `lazy`, дослівно.
// Додано лише імпорт і `export const router =`, щоб тест міг його взяти.
import { createBrowserRouter } from "react-router";

export const router = createBrowserRouter([
  {
    path: "/app",
    lazy: async () => {
      // load component and loader in parallel before rendering
      const [Component, loader] = await Promise.all([
        import("./app"),
        import("./app-loader"),
      ]);
      return { Component, loader };
    },
  },
]);
```

Поруч лежить версія, де з кожного модуля взято потрібний експорт:

Файл `spa/src/lab/f5-d01/docs/route-object/router-fixed.jsx`:

```jsx
// Той самий маршрут, але з модулів беруть потрібні експорти: default і loader.
import { createBrowserRouter } from "react-router";

export const router = createBrowserRouter([
  {
    path: "/app",
    lazy: async () => {
      const [{ default: Component }, { loader }] = await Promise.all([
        import("./app"),
        import("./app-loader"),
      ]);
      return { Component, loader };
    },
  },
]);
```

Тест відкриває адресу `/app` у jsdom і показує, що опинилося на екрані:

Файл `spa/src/lab/f5-d01/docs/route-object/route-object.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f5-d01/docs/route-object/route-object.test.jsx --reporter=verbose --disable-console-intercept`:

```jsx
// Запускаємо приклад з довідки в jsdom: адреса /app, роутер з прикладу, що з'явиться на екрані.
import { render } from "@testing-library/react";
import { RouterProvider } from "react-router";
import { expect, test, vi } from "vitest";

async function show(file) {
  window.history.pushState({}, "", "/app");
  const errors = [];
  const spy = vi.spyOn(console, "error").mockImplementation((...args) => errors.push(String(args[0]).split("\n")[0]));
  const { router } = file === "router" ? await import("./router") : await import("./router-fixed");
  const { container, unmount } = render(<RouterProvider router={router} />);
  await new Promise((r) => setTimeout(r, 100));
  const text = container.textContent;
  console.log(`${file}: на екрані «${text.slice(0, 120)}»`);
  console.log(`${file}: loader у маршруті після lazy — ${typeof router.routes[0].loader}`);
  for (const e of errors.slice(0, 2)) console.log(`${file}: console.error: ${e.slice(0, 160)}`);
  spy.mockRestore();
  unmount();
  return text;
}

test("приклад з довідки дослівно", async () => {
  expect(await show("router")).not.toContain("Застосунок");
});

test("приклад з виправленими імпортами", async () => {
  expect(await show("router-fixed")).toContain("Застосунок");
});
```

```text
$ npx vitest run src/lab/f5-d01/docs/route-object/route-object.test.jsx --reporter=verbose --disable-console-intercept
No `HydrateFallback` element provided to render during initial hydration
router: на екрані «Unexpected Application Error!You cannot call the handler for a route which defines a boolean "loader" [routeId: 0]Error:»
router: loader у маршруті після lazy — object
router: console.error: Error handled by React Router default ErrorBoundary:
 ✓ src/lab/f5-d01/docs/route-object/route-object.test.jsx > приклад з довідки дослівно
router-fixed: на екрані «Застосунок»
router-fixed: loader у маршруті після lazy — function
 ✓ src/lab/f5-d01/docs/route-object/route-object.test.jsx > приклад з виправленими імпортами
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

Приклад дослівно не працює. `import()` дає об'єкт модуля, а не компонент і не функцію, як показав дослід лекції з
`counted.ts`. Тож у прикладі `Component` і `loader` — це об'єкти модулів. React Router отримав замість лоадера об'єкт
і зупинився з помилкою «You cannot call the handler for a route which defines a boolean "loader"», а сторінку замінила
стандартна межа помилок роутера. Виправлена версія бере `default` з першого модуля і `loader` з другого, і сторінка
показує «Застосунок». Рядок «No `HydrateFallback` element provided to render during initial hydration» — попередження
роутера: під час першого завантаження маршрут з `lazy` ще не мав чого показати, а заглушки `HydrateFallback` ми не
дали.

Ідея прикладу при цьому правильна і збігається з лекцією: лоадер і компонент окремими модулями, завантажені одночасно,
не створюють водоспаду. Об'єктна форма `lazy` з React Router 7.5, яку бере лекція, робить те саме без `Promise.all`:
роутер сам викликає функції завантаження кожної властивості одночасно. Її описує журнал змін версії 7.5.0, розділ
`route.lazy Object API`.

## React: `Build a React app from Scratch`, розділ `Code-splitting`

**Де читати:**
[react.dev/learn/build-a-react-app-from-scratch](https://react.dev/learn/build-a-react-app-from-scratch), розділ
`Code-splitting` у кроці `Step 2: Build Common Application Patterns`.

**Що це за текст.** Сторінка для тих, хто будує застосунок React без фреймворку, як ми з Vite. Розділ про розділення
коду займає чотири абзаци.

Перший абзац дає означення, яке цитує лекція: розділення коду розбиває застосунок на менші бандли, що вантажаться за
потреби. Там же сказано, що кеш, менше залежностей і перенесення коду на сервер допомагають лише частково.

Другий абзац — головний для дня. Він описує водоспад на прикладі графіка: якщо лінивий графік вантажить свої дані лише
після того, як намалювався, ви чекаєте двічі, спершу код, потім дані. Це пастка дня з плану. Наш запуск у Chrome
показав її в числах: у маршруті `effect` запит даних почався на 329-й мілісекунді після клацання, а не на 11-й.

Третій абзац каже, що розділення за маршрутами, поєднане зі збиранням і завантаженням даних, зменшує час до появи
найбільшого видимого елемента сторінки, Largest Contentful Paint. Цю метрику міряє день 61. Останній абзац
відсилає до довідки збирача. Для Vite це розділ `Build Optimizations` сторінки `Features`, про який нижче.

## Vite: `Building for Production`

**Де читати:** [vite.dev/guide/build](https://vite.dev/guide/build) і розділ `Build Optimizations` сторінки
[vite.dev/guide/features](https://vite.dev/guide/features#build-optimizations).

**Що це за текст.** Посібник про команду `vite build`: що вона збирає, для яких браузерів, як налаштувати шлях на
сервері, чанки й поведінку під час помилки завантаження.

**Якщо часу мало,** прочитайте вступ, `Chunking Strategy` і `Load Error Handling`, а на сторінці `Features` — `Build
Optimizations`.

Вступ каже, що `vite build` бере `<root>/index.html` за вхідну точку і дає бандл, який можна викласти на статичний
хостинг. Тому в лекції кожна версія застосунку має свій `index.html`.

`Chunking Strategy` займає одне речення: як ділити на чанки, налаштовують параметром
`build.rolldownOptions.output.codeSplitting`. Розділ відсилає до документації Rolldown, якої в примірнику `vite`
немає. Vite 8 збирає код Rolldown, а не Rollup, як Vite 7. Посібник `Migration from v7` пояснює, що об'єктну форму
старого параметра `manualChunks` прибрано, а функційну позначено застарілою. Для цього дня налаштовувати нічого не
треба: Vite сам ділить код за динамічними `import()`.

`Load Error Handling` описує подію `vite:preloadError`, яку лекція розбирає в розділі «Коли чанк не завантажився».
Головне з розділу: після нового викоту хостинг може видалити файли старої версії, і користувач зі старою сторінкою
отримає помилку імпорту. Обробник події може перезавантажити сторінку, а `index.html` треба віддавати із заголовком
`Cache-Control: no-cache`.

На сторінці `Features` розділ `Build Optimizations` має три пункти. `CSS Code Splitting`: CSS лінивого чанка Vite
виносить в окремий файл і підключає разом з чанком. `Preload Directives Generation`: для головного чанка і його прямих
імпортів Vite додає в `index.html` теги `<link rel="modulepreload">`. У нашій збірці `lazy` головний чанк нічого
статично не імпортує, тож таких тегів у `index.html` немає. `Async Chunk Loading Optimization`: коли лінивий чанк
імпортує спільний чанк, Vite вантажить обидва одночасно, а не по черзі. Наш запуск у Chrome показав це в маршруті
`slow`: чотири файли почали вантажитися на 7–8-й мілісекунді після клацання.

Ще два параметри зі сторінки `Build Options` згадує лекція. `build.chunkSizeWarningLimit` — поріг попередження про
великий чанк, за замовчуванням 500 кілобайтів, порівнюється з розміром до стиснення. `build.manifest` записує маніфест
збірки в `.vite/manifest.json`.

## Запитання для перевірки

**1. Коли React викликає функцію `load`, передану в `lazy`, і скільки разів?**

<details><summary>Відповідь</summary>

Коли компонент уперше пробують відрендерити, і не більше одного разу: проміс і його результат React запам'ятовує.

</details>

**2. Чому приклад `lazy` зі сторінки `Route Object` дослівно не працює?**

<details><summary>Відповідь</summary>

`Promise.all` повертає об'єкти модулів, а приклад кладе їх у маршрут як компонент і лоадер. Треба взяти експорти:
`default` з модуля компонента і `loader` з модуля лоадера.

</details>

**3. Що таке thenable?**

<details><summary>Відповідь</summary>

Будь-який об'єкт з методом `then`, схожий на проміс. Функція `load` для `lazy` може повернути проміс або такий об'єкт.

</details>

**4. Який водоспад описує розділ `Code-splitting` довідника React?**

<details><summary>Відповідь</summary>

Лінивий компонент, що вантажить свої дані лише після того, як намалювався: спершу чекають його код, потім дані.

</details>

**5. Навіщо Vite подія `vite:preloadError` і що ще потрібно, щоб обробник допоміг?**

<details><summary>Відповідь</summary>

Подія сповіщає, що динамічний імпорт не вдався, наприклад після викоту, коли старого чанка вже немає. Обробник може
перезавантажити сторінку, але `index.html` має йти із заголовком `Cache-Control: no-cache`, інакше браузер візьме
старий.

</details>

**6. Чому в `index.html` нашої збірки `lazy` немає тегів `<link rel="modulepreload">`?**

<details><summary>Відповідь</summary>

Vite додає їх для прямих статичних імпортів головного чанка, а наш головний чанк нічого статично не імпортує: усе
спільне вже лежить у ньому самому, а решта вантажиться динамічно.

</details>
