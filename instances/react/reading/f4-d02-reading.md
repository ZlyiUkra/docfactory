# Розбір читання. Фаза 4, день 2. Стрімінг на сервері

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні три сторінки довідника React: `renderToPipeableStream`, `<Suspense>` і `prerender`. До них додано
один абзац посібника MDN про модулі JavaScript: лекція спирається на нього, коли пояснює, чому браузерний вхід
потрібен з атрибутом `async`. Читайте в такому порядку: спершу лекцію, потім `renderToPipeableStream`, потім
`<Suspense>`, потім `prerender`, а MDN наостанок. `renderToPipeableStream` займає 20 хвилин, `<Suspense>` 10,
`prerender` 10, MDN 5.

Сервер `react-docs` тримає довідник React 19.3, сервер `mdn-docs` — MDN. Запускали ми приклад `Rendering a React tree
to a string of static HTML` зі сторінки `prerender`: його код і вивід стоять у розділі про цю сторінку. Твердження,
біля яких стоять слова «наш запуск», перевірено в React 19.3.1, Vitest 5.1.0, Node 24.22.0 і Chrome 158 без вікна.
Документація React поширюється за ліцензією CC BY 4.0, тому приклад наведено дослівно.

## React: `renderToPipeableStream`

**Де читати:**
[react.dev/reference/react-dom/server/renderToPipeableStream](https://react.dev/reference/react-dom/server/renderToPipeableStream).

**Що це за текст.** Довідкова сторінка функції, що рендерить дерево React у потік Node частинами.

**Якщо часу мало,** прочитайте розділи `Specifying what goes into the shell` і `Streaming more content as it loads`,
які називає план, і `Recovering from errors outside the shell`.

Вступ каже, що функція рендерить дерево в потік Node, який можна спрямувати кудись функцією `pipe`, і що для середовищ
з потоками вебстандарту, як-от Deno, є `renderToReadableStream`. Розділ `Reference` перелічує параметри. Найважливіші
для сьогоднішнього дня: `bootstrapModules` і `bootstrapScripts`, тобто адреси скриптів, які React сам вставить у
сторінку; `onShellReady`, що викликається, коли готова оболонка; `onAllReady`, коли готове все; `onError` на кожну
помилку на сервері і `onShellError` на помилку в оболонці. Решта параметрів, як-от `nonce` для політики безпеки вмісту
чи `onHeaders` для підказок у заголовках відповіді, сьогодні не потрібні. Повертає функція об'єкт з `pipe` і `abort`.

Розділ `Rendering a React tree as HTML to a Node.js Stream` показує виклик в обробнику серверного фреймворку і
наголошує: кореневий компонент має повертати весь документ разом із тегом `<html>`, а в браузері тоді гідратують увесь
`document`. Лекція пішла іншим шляхом, з шаблоном і коренем `<div id="root">`, як учора: так видно, що саме дописує
React. Обидва шляхи працюють.

Розділ `Streaming more content as it loads` бере сторінку профілю з обкладинкою, бічною панеллю і списком дописів і
пояснює, що межа `<Suspense>` навколо повільних дописів дозволяє почати стрімінг до того, як вони завантажилися. React
спершу надсилає HTML запасного вмісту, а коли дописи готові, досилає решту HTML разом із вбудованим скриптом, що
замінює запасний вміст. Межі можна вкладати, щоб розкривати сторінку дрібнішими кроками. Наприкінці розділу дві
важливі думки. Перша: стрімінгу не треба чекати, поки React завантажиться в браузері. Друга, у примітці: зупиняють
рендер лише дані, які читає щось, що вмикає межу, як-от проміс через `use`; дані, які компонент вантажить в ефекті чи
в обробнику події, межа не помічає. Теорія дня перевірила це: компонент з ефектом дав один шматок із «…», а запасний
вміст межі не з'явився зовсім.

Розділ `Specifying what goes into the shell` дає означення: частина застосунку поза будь-якими межами `<Suspense>` —
оболонка. Вона визначає найранніший стан, який побачить людина. Якщо обгорнути межею весь застосунок, оболонка
міститиме лише спінер, а великий спінер здається повільнішим, ніж трохи довше чекання справжньої розмітки. Тому межі
радять ставити так, щоб оболонка була мінімальною, але повною, як скелет сторінки. Наш запуск показав, що в React 19.3
межа над усією сторінкою, яка не стоїть усередині жодного HTML-елемента, не дає навіть спінера: React не відсилає
оболонку, доки межа не завершилася. Лекція пояснює чому, а теорія показує це на загадці.

Розділ `Recovering from errors inside the shell` пояснює `onShellError`: якщо помилка в оболонці, React не має чого
відсилати, і можна віддати запасну сторінку, наприклад таку, що рендериться лише в браузері. Розділ `Recovering from
errors outside the shell` описує помилку всередині межі в три кроки: React кладе в HTML запасний вміст, перестає
рендерити цю частину на сервері і пробує ще раз у браузері. Якщо там вдасться, людина не дізнається про помилку, але
`onError` і `onRecoverableError` повідомлять про неї. Лекція бачила саме це з `?fail`.

Розділ `Waiting for all content to load for crawlers and static generation` показує, як для пошукового робота
викликати `pipe` в `onAllReady`, а розділ `Aborting server rendering` — як примусити React здатися через `abort`: тоді
React відсилає запасний вміст для всього незавершеного і пробує дорендерити решту в браузері. Теорія дня перевірила
`abort` через 300 мс: потік закрився, у HTML лишився запасний вміст, а межу передано браузеру скриптом.

**Навіщо це вам.** Сервер практики дня ви переводите саме на цю функцію, з оболонкою, межами й `bootstrapModules`.

## React: `<Suspense>`

**Де читати:** [react.dev/reference/react/Suspense](https://react.dev/reference/react/Suspense).

**Що це за текст.** Довідкова сторінка компонента, що показує запасний вміст, поки його діти не готові.

**Якщо часу мало,** прочитайте `What activates a Suspense boundary?` і `Providing a fallback for server errors and
client-only content`.

Ви вже читали цю сторінку в день «`<Suspense>` і межі помилок». Сьогодні потрібні два розділи. `What activates a
Suspense boundary?` перелічує, що змушує межу чекати: завантаження коду через `lazy`, читання проміса через `use`,
завантаження таблиці стилів з пропом `precedence`, очікування великого шматка HTML під час стрімінгу, а для меж з
анімацією ще шрифти й зображення. Ефектів у цьому переліку немає.

Розділ `Providing a fallback for server errors and client-only content` пояснює, що з потоковими функціями React
використовує межі ще й для помилок на сервері: замість того щоб зупинити рендер, він кладе запасний вміст найближчої
межі, а в браузері пробує відрендерити цей компонент ще раз. Розділ показує й старий прийом: кинути помилку на
сервері, щоб компонент рендерився лише в браузері. Учорашній день показав новий спосіб для цього, `use(browser())`.

**Навіщо це вам.** Межі практики стоять навколо повільної історії угод, а оболонка — це решта сторінки монети.

## React: `prerender`

**Де читати:**
[react.dev/reference/react-dom/static/prerender](https://react.dev/reference/react-dom/static/prerender).

**Що це за текст.** Довідкова сторінка функції з пакета `react-dom/static`, що рендерить дерево в статичний HTML,
дочекавшись усіх даних.

**Якщо часу мало,** прочитайте вступ, `Rendering a React tree to a string of static HTML` і `My stream doesn't start
until the entire app is rendered`.

Вступ каже, що `prerender` рендерить дерево в статичний HTML через потік вебстандарту, а для Node є
`prerenderToNodeStream`. Повертає вона проміс з об'єктом `{prelude, postponed}`: `prelude` — сам HTML, а `postponed` —
стан для часткового попереднього рендеру, який сьогодні не потрібен. Сторінка `prerenderToNodeStream` у розділі `When
should I use prerenderToNodeStream?` пояснює призначення: генерація статичних сторінок, на відміну від
`renderToString`, що не чекає даних.

Розділ `Rendering a React tree to a string of static HTML` показує функцію, що збирає HTML з потоку в рядок. Ми
запустили її дослівно. Компонент `App` стоїть на тій самій сторінці вище, у розділі `Rendering a React tree to a
stream of static HTML`, і рендерить весь документ з `<Router />`. Компонента `Router` сторінка не показує, тож ми
дописали найпростіший під кодом `App`. Функцію `renderToString` з прикладу файл `render.jsx` експортує, щоб тест міг
її викликати.

Файл `spa/src/lab/f4-d02/docs/prerender/App.jsx`:

```jsx
export default function App() {
  return (
    <html>
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="stylesheet" href="/styles.css"></link>
        <title>My app</title>
      </head>
      <body>
        <Router />
      </body>
    </html>
  );
}

// Цього компонента в прикладі немає: документація лише називає його. Додано, щоб файл запускався.
function Router() {
  return <p>Home page</p>;
}
```

Файл `spa/src/lab/f4-d02/docs/prerender/render.jsx`:

```jsx
import { prerender } from 'react-dom/static';
import App from './App.jsx';

async function renderToString() {
  const {prelude} = await prerender(<App />, {
    bootstrapScripts: ['/main.js']
  });

  const reader = prelude.getReader();
  let content = '';
  while (true) {
    const {done, value} = await reader.read();
    if (done) {
      return content;
    }
    content += Buffer.from(value).toString('utf8');
  }
}

export { renderToString };
```

Файл `spa/src/lab/f4-d02/docs/prerender/prerender.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f4-d02/docs/prerender/prerender.test.jsx --reporter=verbose --disable-console-intercept`:

```jsx
// @vitest-environment node
// Запускає функцію renderToString з прикладу сторінки prerender і друкує HTML, який вона повернула.
import { test } from 'vitest';
import { renderToString } from './render.jsx';

test('prerender: приклад Rendering a React tree to a string of static HTML', async () => {
  const html = await renderToString();
  console.log(html);
  console.log('починається з <!DOCTYPE html>:', html.startsWith('<!DOCTYPE html>'));
  const script = html.match(/<script[^>]*main\.js[^>]*><\/script>/)?.[0];
  console.log('тег скрипта:', script);
  console.log('скрипт стоїть перед </body>:', html.includes(`${script}</body>`));
  console.log('у <head> є підказка preload для /main.js:', html.includes('<link rel="preload" as="script" fetchPriority="low" href="/main.js"/>'));
});
```

```text
$ npx vitest run src/lab/f4-d02/docs/prerender/prerender.test.jsx --reporter=verbose --disable-console-intercept
<!DOCTYPE html><html><head><meta charSet="utf-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/><link rel="preload" as="script" fetchPriority="low" href="/main.js"/><title>My app</title><link rel="stylesheet" href="/styles.css"/></head><body><p>Home page</p><script src="/main.js" id="_R_" async=""></script></body></html>
починається з <!DOCTYPE html>: true
тег скрипта: <script src="/main.js" id="_R_" async=""></script>
скрипт стоїть перед </body>: true
у <head> є підказка preload для /main.js: true
 ✓ src/lab/f4-d02/docs/prerender/prerender.test.jsx > prerender: приклад Rendering a React tree to a string of static HTML
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Сторінка каже, що React вставить у HTML тип документа і теги ваших скриптів, і показує результат так: `<!DOCTYPE
html>`, документ, а після `</html>` тег `<script src="/main.js" async="">`. Наш запуск підтвердив тип документа, але
решта відрізняється від показаного. Тег скрипта стоїть перед `</body>` і має ще атрибут `id="_R_"`. У `<head>` React
додав підказку `<link rel="preload" as="script" fetchPriority="low" href="/main.js"/>`, щоб браузер почав
завантажувати скрипт раніше. А `<title>` опинився перед посиланням на таблицю стилів, хоча в `App` стоїть після нього.
Отже, сторінка показує спрощений результат; на суть це не впливає.

Розділ `My stream doesn't start until the entire app is rendered` пояснює, що відповідь `prerender` чекає, поки
завершиться весь застосунок разом з усіма межами, бо функція створена для генерації заздалегідь і не підтримує
стрімінгу. Для стрімінгу є потокові функції серверного рендеру. Лекція виміряла це: `prerenderToNodeStream` віддав
HTML через 2005 мс, уже з відгуками.

**Навіщо це вам.** У фазі «Продакшн» сторінки, які не залежать від запиту, можна генерувати під час збірки.

## MDN: модулі JavaScript у HTML

**Де читати:** розділ `Applying the module to your HTML` на сторінці
[developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Modules](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Modules).

**Що це за текст.** Посібник MDN про модулі JavaScript; потрібен один перелік відмінностей модулів від звичайних
скриптів.

У переліку дві думки для сьогоднішнього дня. Модулі, оголошені в документі без `async`, відкладаються автоматично,
тобто виконуються після розбору всього HTML. Атрибут `async` змушує модуль виконатися, щойно він завантажився, не
чекаючи кінця розбору і без гарантії порядку відносно інших скриптів. Для документа зі стрімінгом розбір закінчується
лише з останнім шматком, тому браузерний вхід без `async` чекає найповільнішої межі. Лекція виміряла це в Chrome: з
тегом у кінці шаблону кнопку гідратовано о 2175 мс, а з тегом від `bootstrapModules` — о 86 мс.

**Навіщо це вам.** Практика перевіряє, що браузерний вхід ставить React через `bootstrapModules`.

## Запитання для перевірки

**1. Що таке оболонка за сторінкою `renderToPipeableStream` і яку радять робити?**

<details><summary>Відповідь</summary>

Частина застосунку поза будь-якими межами `<Suspense>`. Її радять робити мінімальною, але повною, як скелет сторінки,
а не одним спінером.

</details>

**2. Чим `onShellReady` відрізняється від `onAllReady` і коли брати другий?**

<details><summary>Відповідь</summary>

`onShellReady` викликається, коли готова оболонка, `onAllReady` — коли готове все. Другий беруть для пошукових роботів
і генерації статичних сторінок, де поступове розкриття не потрібне.

</details>

**3. Що станеться, якщо компонент усередині межі кинув помилку на сервері?**

<details><summary>Відповідь</summary>

React покладе в HTML запасний вміст межі, перестане рендерити цю частину на сервері і спробує ще раз у браузері. Якщо
там вдасться, людина не побачить помилки, а `onError` і `onRecoverableError` про неї повідомлять.

</details>

**4. Чому межа `<Suspense>` не чекає даних, які компонент вантажить в ефекті?**

<details><summary>Відповідь</summary>

Межу вмикає лише те, що зупиняє рендер, як-от проміс через `use` чи `lazy`. Ефект виконується вже після рендеру, і на
сервері його немає зовсім.

</details>

**5. Чим `prerender` відрізняється від `renderToPipeableStream`?**

<details><summary>Відповідь</summary>

`prerender` чекає всього застосунку разом з усіма межами і лише потім віддає HTML; він для генерації сторінок
заздалегідь. `renderToPipeableStream` відсилає оболонку одразу, а решту досилає в міру готовності.

</details>

**6. Що за сторінкою MDN робить атрибут `async` у модуля і чому він важливий для стрімінгу?**

<details><summary>Відповідь</summary>

Модуль з `async` виконується, щойно завантажився, не чекаючи кінця розбору HTML. Без нього модуль чекає кінця
документа, а документ зі стрімінгом закінчується лише з останнім шматком.

</details>
