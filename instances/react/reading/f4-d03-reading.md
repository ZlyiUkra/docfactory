# Розбір читання. Фаза 4, день 3. Серверні компоненти, межа клієнта, Server Functions

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні чотири сторінки розділу `React Server Components` довідника React: `Server Components`, `use
client`, `use server` і `Server Functions`. До них додано README плагіна `@vitejs/plugin-rsc` з примірника `vite`: на
ньому побудовано застосунок лекції. Читайте в такому порядку: спершу лекцію, потім `Server Components`, потім `use
client`, потім `use server` і `Server Functions`, а README наостанок. `Server Components` займає 15 хвилин, `use
client` 15, `use server` і `Server Functions` разом 15, README 10.

Сервер `react-docs` тримає довідник React 19.3 і блог React, сервер `vite-docs` — документацію Vite з README плагіна
`@vitejs/plugin-rsc` 0.5.35; у нашому запуску стояла версія 0.5.41. Запускали ми приклад з розділу `Async components
with Server Components` сторінки `Server Components`: його код і вивід стоять у розділі про цю сторінку. Твердження,
біля яких стоять слова «наш запуск», перевірено в React 19.3.1, `@vitejs/plugin-rsc` 0.5.41, Vite 8.3.6 і Chrome 158
без вікна. Документація React поширюється за ліцензією CC BY 4.0, тому приклад наведено дослівно.

## React: `Server Components`

**Де читати:** [react.dev/reference/rsc/server-components](https://react.dev/reference/rsc/server-components).

**Що це за текст.** Довідкова сторінка про новий тип компонентів: що вони таке, як працюють без сервера і з сервером,
як додати їм інтерактивність і як писати їх асинхронними.

**Якщо часу мало,** прочитайте вступ, `Server Components without a Server`, `Adding interactivity to Server
Components` і `Async components with Server Components`.

Вступ дає означення, яке лекція цитує: серверні компоненти рендеряться заздалегідь, до збирання бандла, в окремому
середовищі, і саме воно є «сервером» у назві; виконатися вони можуть один раз під час збірки або на кожен запит.
Розділ `How do I build support for Server Components?` попереджає: самі серверні компоненти в React 19 стабільні, але
API, на якому збирачі й фреймворки будують їхню підтримку, між мінорними версіями React 19 може змінюватися.

Розділ `Server Components without a Server` показує сторінку, що без серверних компонентів вантажила б статичні дані в
ефекті вже в браузері, з бібліотеками `marked` і `sanitize-html` у бандлі, тобто з додатковими 75 КБ стиснутого коду.
З серверним компонентом ті самі дані читаються на збірці, а бібліотеки в бандл не потрапляють. Розділ `Server
Components with a Server` робить те саме на кожен запит: так працює полиця лекції.

Розділ `Adding interactivity to Server Components` каже дві речі. Серверні компоненти не надсилаються в браузер, тож
не можуть мати інтерактивних API на кшталт `useState`; для інтерактивності їх поєднують з клієнтськими компонентами
через `'use client'`. І підрозділ `There is no directive for Server Components`: поширена помилка — думати, що
серверні компоненти позначають `'use server'`; цією директивою позначають Server Functions.

Розділ `Async components with Server Components` показує, що серверний компонент може бути `async` і чекати даних
через `await`. Він же показує, як створити проміс на сервері і дочекатися його в клієнтському компоненті через `use`.
Ми запустили цей приклад дослівно в застосунку лекції. Довелося дописати три речі, без яких файли не працюють: імпорт
`Suspense` і `Comments` у `Page.jsx`, рядки `export` в обох файлах і саму «базу» `database.js`, якої приклад не
показує. Кожну таку вставку позначено коментарем українською.

Файл `spa/src/lab/f4-d03/docs/async-page/Page.jsx`:

```jsx
// Server Component
import db from './database';
// Цих двох рядків у прикладі немає: без них файл не знає Suspense і Comments.
import { Suspense } from 'react';
import { Comments } from './Comments';

async function Page({id}) {
  // Will suspend the Server Component.
  const note = await db.notes.get(id);

  // NOTE: not awaited, will start here and await on the client.
  const commentsPromise = db.comments.get(note.id);
  return (
    <div>
      <p>{note.content}</p>
      <Suspense fallback={<p>Loading Comments...</p>}>
        <Comments commentsPromise={commentsPromise} />
      </Suspense>
    </div>
  );
}

// Цього рядка в прикладі немає: entry.rsc.tsx імпортує Page.
export { Page };
```

Файл `spa/src/lab/f4-d03/docs/async-page/Comments.jsx`:

```jsx
// Client Component
"use client";
import {use} from 'react';

function Comments({commentsPromise}) {
  // NOTE: this will resume the promise from the server.
  // It will suspend until the data is available.
  const comments = use(commentsPromise);
  return comments.map(comment => <p>{comment}</p>);
}

// Цього рядка в прикладі немає: Page.jsx імпортує Comments.
export { Comments };
```

Файл `spa/src/lab/f4-d03/docs/async-page/database.js`:

```js
// Цього файла приклад не показує: найпростіша «база» з нотаткою одразу й коментарями через 2 с.
const wait = (ms, value) => new Promise((resolve) => setTimeout(() => resolve(value), ms));

export default {
  notes: { get: (id) => wait(100, { id, content: `Нотатка ${id}: перечитати «Кобзар».` }) },
  comments: { get: () => wait(2000, ["Згоден.", "Я теж перечитую щороку."]) },
};
```

Маршрут `/note` застосунку лекції рендерить `<Page id={1} />` усередині документа. Скрипт `chunks.ts` з учорашнього
дня показав, як прийшла відповідь. Застосунок дня має працювати: `npx vite --config src/lab/f4-d03/vite.config.ts`.

Скрипт `spa/src/lab/f4-d02/chunks.ts` з учорашньої лекції, запуск з теки `spa`: `node src/lab/f4-d02/chunks.ts http://127.0.0.1:5184/note`:

```text
$ node src/lab/f4-d02/chunks.ts http://127.0.0.1:5184/note
шматок 1: через 170 мс, 467 байтів; текст: Нотатка 1: перечитати «Кобзар». Loading Comments...
шматок 2: через 2163 мс, 972 байтів; текст: Згоден. Я теж перечитую щороку.
кінець відповіді через 2164 мс
```

Нотатку сервер дочекався через `await` і віддав першим шматком разом із «Loading Comments...». Проміс коментарів він
не чекав: як і обіцяє примітка в прикладі, коментарі прийшли пізніше, через дві секунди, і браузер дочекався їх через
`use`. Повторний запуск 14.12.2026 дав ті самі шматки тих самих розмірів, через 148 і 2145 мс. У Chrome ми побачили те
саме і ще одне. Дивився скрипт `chrome-note.mjs` тим самим клієнтом протоколу `cdp.mjs`, що й скрипт лекції; перед
запуском мають працювати Chrome з відкритим протоколом і застосунок дня.

Файл `spa/src/lab/f4-d03/docs/async-page/chrome-note.mjs`, запуск з теки `spa`: `node src/lab/f4-d03/docs/async-page/chrome-note.mjs`:

```js
// Приклад «Async components with Server Components» у справжньому Chrome: коли на екрані з'явилися нотатка, заглушка
// коментарів і самі коментарі і що написала консоль. Перед запуском мають працювати Chrome з відкритим протоколом
// інструментів розробника і застосунок дня: npx vite --config src/lab/f4-d03/vite.config.ts
import { openPage } from '../../cdp.mjs'

const page = await openPage()
const logs = []
page.on((m) => {
  if (m.method === 'Runtime.consoleAPICalled') {
    const a = m.params.args.map((x) => x.value ?? x.description ?? '').join(' ')
    if (!/\[vite\]|React DevTools/.test(a)) logs.push(`console.${m.params.type}: ${a.replace(/\s+/g, ' ').slice(0, 160)}`)
  }
  if (m.method === 'Runtime.exceptionThrown') logs.push('помилка: ' + (m.params.exceptionDetails.exception?.description ?? '').split('\n')[0])
})
await page.send('Page.addScriptToEvaluateOnNewDocument', { source: `
  window.__seen = {};
  new MutationObserver(() => {
    for (const [k, t] of [['нотатка', 'Нотатка 1'], ['Loading Comments', 'Loading Comments'], ['коментарі', 'Згоден.']])
      if (!window.__seen[k] && document.body && document.body.innerText.includes(t)) window.__seen[k] = Math.round(performance.now());
  }).observe(document, { childList: true, subtree: true, characterData: true });` })
await page.goto('http://127.0.0.1:5184/note')
await page.sleep(6000)
const seen = JSON.parse(await page.evaluate(`JSON.stringify(window.__seen)`))
console.log(Object.entries(seen).map(([k, v]) => `${k} о ${v} мс`).join(', '))
for (const l of logs) console.log(l)
await page.close()
process.exit(0)
```

```text
$ node src/lab/f4-d03/docs/async-page/chrome-note.mjs
нотатка о 124 мс, Loading Comments о 124 мс, коментарі о 2300 мс
console.error: Each child in a list should have a unique "key" prop.%s%s See https://react.dev/link/warning-keys for more information. Check the top-level render call using <C
```

Консоль показала попередження React про відсутній `key`: `Comments` повертає список `<p>` без ключів. Для прикладу це
дрібниця, але у своєму коді список з `map` завжди отримує `key`, як ви знаєте з дня «Списки й ключі».

**Навіщо це вам.** Полиця практики дня — асинхронний серверний компонент, що читає «базу» монет.

## React: `use client`

**Де читати:** [react.dev/reference/rsc/use-client](https://react.dev/reference/rsc/use-client).

**Що це за текст.** Довідкова сторінка директиви, що позначає клієнтський код.

**Якщо часу мало,** прочитайте `Reference` з `Caveats`, `How 'use client' marks client code` і `Serializable types
returned by Server Components`, який називає план.

`Reference` каже: `'use client'` на початку файла позначає модуль і всі його транзитивні залежності як клієнтський
код. Коли такий файл імпортує серверний компонент, сумісні збирачі вважають цей імпорт межею між серверним і
клієнтським кодом. `Caveats` додають: директива має стояти на самому початку файла, вище за імпорти, коментарі над нею
дозволено; вона не діє, якщо модуль імпортує вже клієнтський модуль; і компонент може виконатися в браузері навіть без
директиви, якщо його модуль — залежність клієнтського.

`How 'use client' marks client code` пояснює це на прикладі з генератором цитат і малюнками двох дерев: дерева модулів
і дерева рендеру. Головна думка підрозділу `Why is Copyright a Server Component?`: межа проходить по дереву
залежностей модулів, а не по дереву рендеру, тож компонент, переданий дитиною клієнтському, може лишатися серверним.
Теорія дня перевіряє це на загадці з каталогом зали.

`Serializable types returned by Server Components` перелічує, що можна передати пропсом із серверного компонента в
клієнтський: примітиви, символи лише з `Symbol.for`, ітеровані колекції на кшталт `Array`, `Map` і `Set`, `Date`,
прості об'єкти, Server Functions, елементи JSX і проміси. Окремо названо, що не підтримується: функції, які не є
Server Functions і не експортовані з клієнтських модулів, класи, екземпляри класів, крім вбудованих, об'єкти з
прототипом `null` і незареєстровані символи. Таблиця лекції з восьми значень плану збіглася з цим переліком у кожному
рядку.

**Навіщо це вам.** У практиці ви розставляєте `'use client'` і заповнюєте таблицю восьми значень, яку прихована
перевірка звіряє із запуском.

## React: `use server` і `Server Functions`

**Де читати:** [react.dev/reference/rsc/use-server](https://react.dev/reference/rsc/use-server) і
[react.dev/reference/rsc/server-functions](https://react.dev/reference/rsc/server-functions).

**Що це за текст.** Довідкова сторінка директиви `'use server'` і сторінка про самі Server Functions.

**Якщо часу мало,** прочитайте на сторінці `use server` розділи `Reference`, `Security considerations` і `Serializable
arguments and return values`, а на сторінці `Server Functions` вступ з приміткою про назву.

`Reference` сторінки `use server` каже: директива на початку асинхронної функції позначає її як таку, що її може
викликати клієнт. Виклик у браузері робить мережевий запит із серіалізованою копією аргументів, а результат так само
серіалізується назад. Директиву на початку файла ставлять, щоб усі його експорти стали Server Functions, які можна
імпортувати навіть у клієнтський код. `Caveats` додають, що директива може стояти лише в серверних файлах, що функція
має бути асинхронною, і що імпортувати Server Function у клієнтський код можна, лише коли директива стоїть на рівні
модуля.

`Security considerations` — головний розділ дня: аргументи Server Functions повністю контролює клієнт, тож їх завжди
перевіряють як недовірені дані, а в кожній функції перевіряють, чи має користувач право на дію. Лекція показала це
викликом `addLike` з командного рядка. `Serializable arguments and return values` перелічує, що можна передати як
аргумент: майже те саме, що для пропсів, плюс `FormData`.

Сторінка `Server Functions` у примітці пояснює назву: до вересня 2024 року всі Server Functions називали Server
Actions; тепер Server Action — лише та, що передана в проп `action` або викликана всередині дії. Далі сторінка
показує, як створити Server Function у серверному компоненті і передати її клієнтському, як імпортувати її в
клієнтський компонент і як викликати з форми через `useActionState`. Розділ `How do I build support for Server
Functions?` попереджає те саме, що примітка на сторінці `Server Components`: API для збирачів не дотримується
семантичного версіонування.

**Навіщо це вам.** Server Function практики приймає пару монети й ціну і мусить відкинути все, що не схоже на правду.

## Vite: README `@vitejs/plugin-rsc`

**Де читати:**
[github.com/vitejs/vite-plugin-react/tree/main/packages/plugin-rsc](https://github.com/vitejs/vite-plugin-react/tree/main/packages/plugin-rsc).

**Що це за текст.** README плагіна, що додає Vite підтримку серверних компонентів.

**Якщо часу мало,** прочитайте `Getting Started` і `Basic Concepts`.

`Getting Started` пропонує створити проєкт командою `npm create vite@latest -- --template rsc`. `Basic Concepts`
показує діаграму трьох середовищ: `rsc` перетворює дерево React на потік RSC, `ssr` розбирає його і робить HTML,
`client` розбирає його і гідратує сторінку. Далі йдуть найменші файли для кожного середовища; застосунок лекції
написано за ними. Розділ про API середовища `rsc` перелічує функції для Server Functions — `decodeReply`,
`loadServerAction` і інші, а розділ про браузерне середовище — `encodeReply` і `setServerCallback`, яким застосунок
налаштовує, як браузер кличе Server Functions.

**Навіщо це вам.** Обробники трьох середовищ у практиці готові, і цей розділ пояснює, що вони роблять.

## Запитання для перевірки

**1. Що, за сторінкою `Server Components`, є «сервером» у назві?**

<details><summary>Відповідь</summary>

Окреме середовище, відмінне і від клієнтського застосунку, і від SSR-сервера. Серверні компоненти можуть виконатися в
ньому один раз під час збірки або на кожен запит.

</details>

**2. Якою директивою позначають серверні компоненти?**

<details><summary>Відповідь</summary>

Жодною: для них директиви немає. `'use server'` позначає Server Functions, а компонент без директиви, якого не
імпортує клієнтський модуль, — серверний.

</details>

**3. По якому дереву проходить межа `'use client'`?**

<details><summary>Відповідь</summary>

По дереву залежностей модулів, а не по дереву рендеру. Модуль з `'use client'` і все, що він імпортує, — клієнтський
код.

</details>

**4. Які значення, за сторінкою `use client`, не можна передати пропсом через межу?**

<details><summary>Відповідь</summary>

Функції, що не є Server Functions і не експортовані з клієнтських модулів, класи й екземпляри класів, крім вбудованих,
об'єкти з прототипом `null` і символи без `Symbol.for`.

</details>

**5. Що каже розділ `Security considerations` сторінки `use server`?**

<details><summary>Відповідь</summary>

Аргументи Server Functions повністю контролює клієнт, тож їх завжди перевіряють як недовірені дані і в кожній функції
перевіряють, чи має користувач право на дію.

</details>

**6. Що сталося з назвою Server Actions у вересні 2024 року?**

<details><summary>Відповідь</summary>

Усі такі функції стали називати Server Functions. Server Action тепер — лише та Server Function, яку передали в проп
`action` або викликали всередині дії.

</details>
