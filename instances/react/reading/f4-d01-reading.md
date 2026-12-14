# Розбір читання. Фаза 4, день 1. SSR і гідратація

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні три сторінки довідника React: `hydrateRoot` з пакета `react-dom/client`, `renderToString` і
загальна сторінка `Server React DOM APIs` пакета `react-dom/server`. До них додано одну сторінку документації Vite,
`Server-Side Rendering`: на ній побудовано сервер лекції й практики. Читайте в такому порядку: спершу лекцію, потім
`Server React DOM APIs`, бо вона коротка і показує, де `renderToString` стоїть серед інших функцій, потім
`renderToString`, потім `hydrateRoot`, а сторінку Vite наостанок. `Server React DOM APIs` займає 5 хвилин,
`renderToString` 10, `hydrateRoot` 20, сторінка Vite 10.

Сервер `react-docs` тримає довідник React 19.3, сервер `vite-docs` — документацію Vite 8. Запускали ми приклад
`Hydrating server-rendered HTML` зі сторінки `hydrateRoot` і приклад `Removing renderToString from the client code` зі
сторінки `renderToString`: їхній код і вивід стоять у розділах про ці сторінки.
Твердження, біля яких стоять слова «наш запуск», перевірено в React 19.3.1, Vite 8.3.6, Vitest 5.1.0 і Chrome 158 без
вікна. Документація React поширюється за ліцензією CC BY 4.0, тому приклади наведено дослівно.

## React: `Server React DOM APIs`

**Де читати:** [react.dev/reference/react-dom/server](https://react.dev/reference/react-dom/server).

**Що це за текст.** Перелік функцій пакета `react-dom/server`, згрупований за тим, де вони працюють.

**Якщо часу мало,** прочитайте вступ і назви трьох груп.

Вступ каже, що ці функції малюють компоненти React у HTML на сервері, викликають їх лише на верхньому рівні
застосунку, щоб отримати початковий HTML, і що фреймворк може викликати їх за вас. Більшості компонентів імпортувати
їх не треба.

Далі три групи. **Потоки** тут — спосіб віддавати відповідь частинами, у міру готовності, а не одним шматком
наприкінці. Перша група, `Server APIs for Node.js Streams`, працює з потоками Node: `renderToPipeableStream` і
`resumeToPipeableStream`. Друга, `Server APIs for Web Streams`, працює з потоками вебстандарту, які є в браузерах,
Deno і частині сучасних середовищ на кшталт edge: `renderToReadableStream` і `resume`. Примітка під нею каже, що в
Node ці функції теж є, але повільніші, тож у Node беруть першу групу. Третя група, `Legacy Server APIs for
non-streaming environments`, тобто застарілі функції для середовищ без потоків: `renderToString` і
`renderToStaticMarkup`. Сторінка прямо каже, що можливостей у них менше, ніж у потокових.

Отже, `renderToString`, з якого лекція почала, довідник вважає застарілим. Лекція взяла його, бо на ньому найпростіше
побачити серверний рендер одним рядком.

**Навіщо це вам.** Завтра день «Стрімінг на сервері» перейде на `renderToPipeableStream` з першої групи.

## React: `renderToString`

**Де читати:**
[react.dev/reference/react-dom/server/renderToString](https://react.dev/reference/react-dom/server/renderToString).

**Що це за текст.** Довідкова сторінка функції, що перетворює дерево компонентів на рядок HTML.

**Якщо часу мало,** прочитайте попередження вгорі, розділ `Caveats` і `When a component suspends, the HTML always
contains a fallback`.

Сторінка починається з попередження: `renderToString` не підтримує стрімінгу й очікування даних. У розділі `Reference`
описано параметри: сам вузол React, наприклад `<App />`, і необов'язковий об'єкт з одним полем `identifierPrefix`,
префіксом для ідентифікаторів від `useId`, який має збігатися з префіксом, переданим у `hydrateRoot`. Повертає функція
рядок HTML.

Розділ `Caveats`, тобто застереження, має два пункти. Перший: підтримка `<Suspense>` обмежена, і якщо компонент
зупиняє рендер, `renderToString` одразу віддає запасний вміст. Другий: функція працює і в браузері, але так робити не
радять.

Розділ `Usage` показує виклик в обробнику маршруту серверного фреймворку і пояснює, що вийде початковий
неінтерактивний HTML, який у браузері треба гідратувати через `hydrateRoot`. Наш запуск у лекції показав це на
бібліотеці: у HTML є заголовок і книжки, але немає обробника `onClick` і не виконався ефект.

Розділ `Alternatives` пропонує замінники. Для сервера — потокові функції з попереднього розділу. Для браузера, де
`renderToString` іноді беруть, щоб отримати HTML іконки, — `createRoot` разом із `flushSync` і читання `innerHTML`:
так у бандл не потрапляє код `react-dom/server`.

Ми запустили обидва блоки цього підрозділу дослівно, кожен у своєму файлі. Компонента `MyIcon` сторінка не показує,
тож іконка наша, а в обидва файли дописано перший рядок, що її імпортує. Кожен модуль друкує HTML іконки, щойно його
імпортують, тож тест лише імпортує їх по черзі в jsdom, тобто так, як у браузері. `flushSync` з пакета `react-dom`
змушує React виконати рендер одразу, а не трохи пізніше, тож рядком нижче `innerHTML` уже має іконку.

Файл `spa/src/lab/f4-d01/docs/icon/MyIcon.jsx`:

```jsx
// Іконка для прикладу зі сторінки renderToString: на сторінці компонента MyIcon немає, тож він наш.
export function MyIcon() {
  return (
    <svg width="16" height="16" viewBox="0 0 16 16">
      <circle cx="8" cy="8" r="6" />
    </svg>
  );
}
```

Файл `spa/src/lab/f4-d01/docs/icon/on-client-server-api.jsx`:

```jsx
import { MyIcon } from './MyIcon';
// 🚩 Unnecessary: using renderToString on the client
import { renderToString } from 'react-dom/server';

const html = renderToString(<MyIcon />);
console.log(html); // For example, "<svg>...</svg>"
```

Файл `spa/src/lab/f4-d01/docs/icon/on-client-create-root.jsx`:

```jsx
import { MyIcon } from './MyIcon';
import { createRoot } from 'react-dom/client';
import { flushSync } from 'react-dom';

const div = document.createElement('div');
const root = createRoot(div);
flushSync(() => {
  root.render(<MyIcon />);
});
console.log(div.innerHTML); // For example, "<svg>...</svg>"
```

Файл `spa/src/lab/f4-d01/docs/icon/icon.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f4-d01/docs/icon --reporter=verbose --disable-console-intercept`:

```jsx
// Обидва блоки з розділу «Removing renderToString from the client code» сторінки renderToString: кожен модуль
// друкує HTML іконки, коли його імпортують. Тест імпортує їх по черзі в jsdom, тобто так, як у браузері.
import { test } from "vitest";

test("HTML іконки двома способами", async () => {
  console.log("renderToString у браузері:");
  await import("./on-client-server-api.jsx");
  console.log("createRoot і flushSync:");
  await import("./on-client-create-root.jsx");
});
```

```text
$ npx vitest run src/lab/f4-d01/docs/icon --reporter=verbose --disable-console-intercept
renderToString у браузері:
<svg width="16" height="16" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6"></circle></svg>
createRoot і flushSync:
<svg width="16" height="16" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6"></circle></svg>
 ✓ src/lab/f4-d01/docs/icon/icon.test.jsx > HTML іконки двома способами
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Обидва способи дали той самий рядок HTML. Різниця не в результаті, а в тому, що потрапить у бандл браузера: перший
тягне за собою весь код серверного рендеру, другий обходиться тим, що застосунок і так має.

Розділ `Troubleshooting` пояснює, що буде, коли компонент зупиняє рендер, наприклад завантажений через `lazy` або
такий, що чекає даних. `renderToString` не чекає його: він знаходить найближчу межу `<Suspense>` і кладе в HTML її
`fallback`, а справжній вміст з'явиться лише після завантаження коду в браузері. Лекція бачила саме це з
`use(browser())`: у HTML був «Зараз —».

**Навіщо це вам.** Сервер практики дня віддає сторінку монети через `renderToString`, а завтра ви заміните його на
потоковий.

## React: `hydrateRoot`

**Де читати:**
[react.dev/reference/react-dom/client/hydrateRoot](https://react.dev/reference/react-dom/client/hydrateRoot).

**Що це за текст.** Довідкова сторінка функції, що оживляє в браузері HTML, згенерований `react-dom/server`.

**Якщо часу мало,** прочитайте `Hydrating server-rendered HTML` разом із попередженням під ним, `Caveats`, `Handling
different client and server content` і `Suppressing unavoidable hydration mismatch errors`.

Вступ одним реченням: `hydrateRoot` показує компоненти React усередині вузла DOM, чий HTML раніше згенерував
`react-dom/server`. Розділ `Reference` описує параметри: вузол, у якому сервер намалював корінь, вузол React, зазвичай
`<App />`, і необов'язкові параметри. Серед параметрів три обробники помилок: `onCaughtError` для помилок, які
спіймала межа помилок, `onUncaughtError` для неспійманих і `onRecoverableError` для тих, після яких React відновився
сам. Лекція ловила розбіжність гідратації саме третім. Ще є `identifierPrefix`, той самий, що в `renderToString`.

Розділ `Hydrating server-rendered HTML` показує найменший приклад: HTML, який нібито згенерував сервер, браузерний
вхід з `hydrateRoot` і застосунок із заголовком і лічильником. Ми запустили цей приклад дослівно, з однією вимушеною
правкою. У пісочниці документації файли називаються `App.js` та `index.js`, а Vite не розбирає JSX у файлах `.js`: наш
запуск з `App.js` дав помилку «JSX syntax is disabled and should be enabled via the parser options». Тому файли мають
розширення `.jsx`, а рядок імпорту в `index.jsx` веде на `./App.jsx` замість `./App.js`. Файл `styles.css` у пісочниці
є, а вмісту сторінка не показує, тож у нас він порожній.

Файл `spa/src/lab/f4-d01/docs/hydrating/App.jsx`:

```jsx
import { useState } from 'react';

export default function App() {
  return (
    <>
      <h1>Hello, world!</h1>
      <Counter />
    </>
  );
}

function Counter() {
  const [count, setCount] = useState(0);
  return (
    <button onClick={() => setCount(count + 1)}>
      You clicked me {count} times
    </button>
  );
}
```

Файл `spa/src/lab/f4-d01/docs/hydrating/index.jsx`:

```jsx
import './styles.css';
import { hydrateRoot } from 'react-dom/client';
import App from './App.jsx';

hydrateRoot(
  document.getElementById('root'),
  <App />
);
```

HTML прикладу ми поклали в сторінку, яку віддає сервер розробки Vite. Коментар над `<div id="root">` узято з
документації.

Файл `spa/src/lab/f4-d01/docs/hydrating/index.html`, відкрийте його в браузері за адресою `http://localhost:5173/src/lab/f4-d01/docs/hydrating/index.html`:

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <title>hydrateRoot: Hydrating server-rendered HTML</title>
  </head>
  <body>
    <!--
      HTML content inside <div id="root">...</div>
      was generated from App by react-dom/server.
    -->
    <div id="root"><h1>Hello, world!</h1><button>You clicked me <!-- -->0<!-- --> times</button></div>
    <script type="module" src="./index.jsx"></script>
  </body>
</html>
```

Документація стверджує, що розмітку всередині `root` згенерував `react-dom/server` з `App`. Ми перевірили це: тест
викликає `renderToString(<App />)` і порівнює з розміткою з прикладу.

Файл `spa/src/lab/f4-d01/docs/hydrating/same-html.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f4-d01/docs/hydrating/same-html.test.jsx --reporter=verbose --disable-console-intercept`:

```jsx
// @vitest-environment node
// Чи дає renderToString для App із прикладу ту саму розмітку, яку документація поклала в index.html.
import { readFileSync } from 'node:fs';
import { renderToString } from 'react-dom/server';
import { test } from 'vitest';
import App from './App.jsx';

test('renderToString(<App />) і розмітка з прикладу', () => {
  const page = readFileSync('src/lab/f4-d01/docs/hydrating/index.html', 'utf-8');
  // Перший <div id="root"> стоїть у коментарі прикладу, тому беремо рядок, де всередині є <h1>.
  const fromDocs = page.match(/<div id="root">(<h1>.*)<\/div>/)[1];
  const ours = renderToString(<App />);
  console.log('документація:   ', fromDocs);
  console.log('renderToString: ', ours);
  console.log('однакові:', fromDocs === ours);
});
```

```text
$ npx vitest run src/lab/f4-d01/docs/hydrating/same-html.test.jsx --reporter=verbose --disable-console-intercept
документація:    <h1>Hello, world!</h1><button>You clicked me <!-- -->0<!-- --> times</button>
renderToString:  <h1>Hello, world!</h1><button>You clicked me <!-- -->0<!-- --> times</button>
однакові: true
 ✓ src/lab/f4-d01/docs/hydrating/same-html.test.jsx > renderToString(<App />) і розмітка з прикладу
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Рядки збіглися до символу, разом із коментарями `<!-- -->` навколо числа. Потім ми запустили `npx vite` у теці `spa`,
відкрили сторінку `http://127.0.0.1:5173/src/lab/f4-d01/docs/hydrating/index.html` у Chrome і тричі клацнули кнопку.
Клацав скрипт `chrome-docs.mjs`: він говорить із Chrome через протокол інструментів розробника тим самим клієнтом
`cdp.mjs`, що й скрипт лекції, і записує все, що за цей час написала консоль. Перед запуском мають працювати Chrome з
відкритим протоколом і сервер розробки `npx vite`.

Файл `spa/src/lab/f4-d01/docs/hydrating/chrome-docs.mjs`, запуск з теки `spa`: `node src/lab/f4-d01/docs/hydrating/chrome-docs.mjs`:

```js
// Приклад hydrateRoot з документації в справжньому Chrome: три клацання кнопки і все, що за цей час написала консоль.
// Перед запуском мають працювати Chrome з відкритим протоколом інструментів розробника і сервер розробки `npx vite`.
import { openPage } from '../../cdp.mjs'

const page = await openPage()
const logs = []
page.on((m) => {
  if (m.method === 'Runtime.consoleAPICalled') {
    const a = m.params.args.map((x) => x.value ?? x.description ?? '').join(' ')
    if (!/\[vite\]|React DevTools/.test(a)) logs.push(`console.${m.params.type}: ${a.split('\n')[0]}`)
  }
  if (m.method === 'Runtime.exceptionThrown') logs.push('помилка: ' + m.params.exceptionDetails.exception?.description?.split('\n')[0])
})
await page.send('Log.enable')
page.on((m) => {
  if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') logs.push('журнал: ' + m.params.entry.text.split('\n')[0])
})
await page.goto('http://127.0.0.1:5173/src/lab/f4-d01/docs/hydrating/index.html')
await page.sleep(2000)
for (let i = 0; i < 3; i++) {
  const [x, y] = await page.evaluate(`(() => { const r = document.querySelector('button').getBoundingClientRect(); return [r.x + 5, r.y + 5] })()`)
  for (const type of ['mousePressed', 'mouseReleased']) await page.send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 })
  await page.sleep(150)
}
console.log('кнопка після трьох клацань: ' + (await page.evaluate(`document.querySelector('button').textContent`)))
console.log('консоль: ' + (logs.length ? logs.join('; ') : 'без попереджень і помилок'))
await page.close()
process.exit(0)
```

```text
$ node src/lab/f4-d01/docs/hydrating/chrome-docs.mjs
кнопка після трьох клацань: You clicked me 3 times
консоль: без попереджень і помилок
```

Гідратація пройшла без попереджень, і кнопка рахує. Окремим запуском ми додали перенос рядка перед `<h1>` усередині
`root`, і `onRecoverableError` отримав помилку «Hydration failed because the server rendered HTML didn't match the
client». Теорія дня розбирає цей випадок у загадці.

Під прикладом стоїть попередження `Pitfall`: дерево, передане в `hydrateRoot`, має дати той самий результат, що й на
сервері. Сторінка пояснює чому: людина якийсь час дивиться на HTML сервера, доки не прийде код, і раптова зміна вмісту
руйнує враження. Далі перелік найчастіших причин розбіжностей, який лекція розібрала: зайві пробіли навколо розмітки,
перевірки `typeof window` і браузерні функції на кшталт `window.matchMedia` у рендері, різні дані на сервері й у
браузері. Попередження закінчується тим, що React відновлюється з деяких помилок гідратації, але лагодити їх треба як
будь-які інші помилки.

Розділ `Hydrating an entire document` показує застосунок, що рендерить увесь документ разом із тегом `<html>`. Тоді в
`hydrateRoot` передають сам `document`. Розділ `Suppressing unavoidable hydration mismatch errors` описує
`suppressHydrationWarning`: лише для одного елемента, лише на один рівень вглиб, як аварійний вихід, яким не варто
зловживати; текст React при цьому не виправляє. Наш запуск у лекції це підтвердив: на сторінці лишився серверний час.

Розділ `Handling different client and server content` описує рендер у два проходи: стан `isClient`, який ефект ставить
у `true`. Під ним рядок про новий спосіб: якщо компонент має рендеритися лише в браузері, викликайте `use(browser())`
замість очікування ефекту. Друге попередження розділу: два проходи роблять гідратацію повільнішою, а різка зміна
вмісту одразу після неї може здатися людині дивною.

Розділ `Updating a hydrated root component` пояснює, що `root.render` після гідратації зазвичай не потрібен: сторінка
оновлюється станом компонентів. Розділи про помилки показують, як передати їх у власний сервіс звітів через три
обробники. Розділ `Caveats` додає дві речі, яких немає вище: різницю в атрибутах React не гарантує виправити, і
`hydrateRoot` не можна викликати на вузлі, де немає HTML сервера, для цього є `createRoot`.

**Навіщо це вам.** Браузерний вхід практики дня викликає `hydrateRoot`, а прихована перевірка ловить розбіжність через
`onRecoverableError`, як лекція.

## Vite: `Server-Side Rendering`

**Де читати:** [vite.dev/guide/ssr](https://vite.dev/guide/ssr).

**Що це за текст.** Розділ посібника Vite про те, як зібрати власний сервер із серверним рендером. Документація
наголошує, що це низькорівневий API для авторів бібліотек і фреймворків; застосунки зазвичай беруть готовий фреймворк.

**Якщо часу мало,** прочитайте `Setting Up the Dev Server` і `Building for Production`.

Розділ `Setting Up the Dev Server` радить запускати Vite в режимі middleware, щоб головний сервер лишався під вашим
керуванням. Приклад узято з express, але `vite.middlewares` — обробник у стилі connect, і лекція підключила його до
`node:http` без express. Параметр `appType: 'custom'` вимикає власну роздачу HTML у Vite. Далі розділ показує обробник
сторінки в шість кроків, і сервер лекції повторює їх: прочитати `index.html`, пропустити його через
`transformIndexHtml`, завантажити серверний вхід через `ssrLoadModule`, викликати `render`, вставити результат на
місце мітки `<!--ssr-outlet-->` і відіслати. Порада в рамці додає, що зміна модуля, який імпортує лише сервер, сама
сторінку в браузері не перезавантажує.

Розділ `Building for Production` пояснює, що для продакшну потрібні дві збірки: звичайна для браузера і серверна з
прапорцем `--ssr`, яку сервер імпортує напряму, без `ssrLoadModule`. Лекція цієї частини не запускала: сервер дня
працює лише в режимі розробки.

Окремо від цієї сторінки стоїть параметр `server.ws` у довіднику налаштувань: він описує з'єднання WebSocket сервера
розробки. Параметр `server` у ньому дає Vite ваш HTTP-сервер для цього з'єднання. Сервери лекції й практики передають
його, і тому Vite не відкриває окремого порту 24678.

**Навіщо це вам.** Готовий `server.ts` практики побудовано саме так, і в плані Next.js ви побачите, що фреймворк
робить усе це за вас.

## Запитання для перевірки

**1. На які три групи сторінка `Server React DOM APIs` ділить функції і до якої належить `renderToString`?**

<details><summary>Відповідь</summary>

Функції для потоків Node, функції для потоків вебстандарту і застарілі функції для середовищ без потоків.
`renderToString` у третій групі.

</details>

**2. Що, за сторінкою `renderToString`, потрапить у HTML, якщо компонент зупиняє рендер?**

<details><summary>Відповідь</summary>

Запасний вміст `fallback` найближчої межі `<Suspense>`. Справжній вміст з'явиться лише після завантаження коду в
браузері.

</details>

**3. Чому, за сторінкою `renderToString`, його не варто викликати в браузері і що взяти натомість?**

<details><summary>Відповідь</summary>

Імпорт `react-dom/server` у браузері збільшує бандл. Натомість беруть `createRoot`, `flushSync` і читають `innerHTML`.

</details>

**4. Які чотири найчастіші причини розбіжності гідратації називає сторінка `hydrateRoot`?**

<details><summary>Відповідь</summary>

Зайві пробіли чи переноси навколо розмітки в кореневому вузлі, перевірки на кшталт `typeof window !== 'undefined'` у
рендері, браузерні функції на кшталт `window.matchMedia` у рендері і різні дані на сервері й у браузері.

</details>

**5. Чим обмежено `suppressHydrationWarning`, за сторінкою `hydrateRoot`?**

<details><summary>Відповідь</summary>

Він для одного елемента з неминуче різним текстом чи атрибутом, працює лише на один рівень вглиб, і React не виправляє
текст, що не збігся.

</details>

**6. Що довелося змінити, щоб дослівно запустити приклад `Hydrating server-rendered HTML` у Vite, і чому?**

<details><summary>Відповідь</summary>

Розширення файлів з `.js` на `.jsx` і рядок імпорту `./App.js` на `./App.jsx`: Vite не розбирає JSX у файлах `.js`.

</details>

**7. Навіщо, за документацією Vite, запускати його в режимі middleware для серверного рендеру?**

<details><summary>Відповідь</summary>

Щоб головний сервер лишався під вашим керуванням, а Vite лише перетворював модулі. HTML сторінки тоді віддає ваш
обробник.

</details>
