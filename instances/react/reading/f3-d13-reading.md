# Розбір читання. Фаза 3, день 13. Тести з мережею

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні чотири групи матеріалів. Документація MSW: `Quick start`, `Node.js`, `HttpResponse`, `HTTP: Error
responses`, `Network behavior overrides` і `ws`, а до них сторінка переходу `2.x → 3.x`. Сторінка `Testing`
документації TanStack Query для React і розділ `Testing` документації React Router для режиму Data Mode. Сторінки
Vitest про імітації і таймери. Сторінки Testing Library `DOM Testing Library: Async Methods` і `Appearance and
Disappearance`.

Читайте в такому порядку: спершу лекцію, потім MSW `Quick start` з цим розбором, потім `2.x → 3.x`, `Node.js`,
`Network behavior overrides` і сторінки про відповіді, потім TanStack Query `Testing`, потім Vitest про таймери і
сторінки Testing Library, а `ws` і React Router наостанок. Сторінки MSW займають 25 хвилин, TanStack Query 10, Vitest
і Testing Library 15, `ws` і React Router 10.

Сервер `msw-docs` тримає документацію MSW 1, 2 і 3, а також випуски й README пакета. План дня каже: без названої
версії відповідь сервера буде для MSW 2. Сьогодні `npm install msw` ставить MSW 3, у нашому запуску 3.0.10, тому
питайте сервер з `version "3"`, а сторінки читайте в розділі документації для версії 3. Сервер `tanstack-query-docs`
тримає сторінку `Testing` до версії 5.103.3, у вашому `spa` 5.108.4; сторінка від цього не змінюється. Сервер
`react-router-docs` тримає документацію до 8.4.0, у вашому `spa` 8.5.3. Сервер `vitest-docs` тримає Vitest до 5.0.3, у
вашому `spa` 5.1.0. Запускали ми приклад зі сторінки MSW `Quick start`: його вивід стоїть у першому розділі.
Твердження, біля яких стоять слова «наш запуск», перевірено в Vitest 5.1.0 із середовищем jsdom 31.0.0 і MSW 3.0.10;
код, який дав кожен результат, стоїть у лекції або в цьому розборі. Документація MSW поширюється за ліцензією MIT,
тому приклад наведено дослівно.

## MSW: `Quick start`

**Де читати:** [mswjs.io/docs/quick-start](https://mswjs.io/docs/quick-start).

**Що це за текст.** Найкоротший шлях від встановлення до першого перехопленого запиту в тестах Vitest.

**Якщо часу мало,** прочитайте всі чотири кроки: вони короткі.

Сторінка починається з того, що вона про тести в Node з Vitest. Крок `1. Installation` ставить пакет `msw` як
залежність розробки. Крок `2. Request handlers` імпортує `http` і `HttpResponse` з `msw/http`, тобто вже в записі MSW
3, і описує обробник запиту `GET https://api.example.com/user`, що відповідає об'єктом користувача. Примітка нижче
нагадує, що MSW перехоплює HTTP, GraphQL, SSE і WebSocket. Крок `3. Process-level integration` передає обробники в
`setupServer` з `msw/node` у файлі `node.ts` і зауважує, що в ньому немає нічого від Vitest: так MSW вмикають у
будь-якому процесі Node. Крок `4. Tool-level integration` кличе `server.listen()`, `server.resetHandlers()` і
`server.close()` у хуках файла налаштувань тестів і показує конфіг Vitest, що цей файл підключає.

Ми запустили всі чотири файли сторінки дослівно, у теці `src/lab/f3-d13/docs/quick-start/` з тією самою будовою, що й
на сторінці: обробники й сервер у `src/mocks/`, файл налаштувань і конфіг поруч. Тесту сторінка не дає, тож ми
дописали свій `user.test.ts`, який запитує ту саму адресу.

Файл `spa/src/lab/f3-d13/docs/quick-start/src/mocks/handlers.ts`:

```ts
import { http, HttpResponse } from 'msw/http'

export const handlers = [
  http.get('https://api.example.com/user', () => {
    return HttpResponse.json({
      id: 'abc-123',
      firstName: 'John',
      lastName: 'Maverick',
    })
  }),
]
```

Файл `spa/src/lab/f3-d13/docs/quick-start/src/mocks/node.ts`:

```ts
import { setupServer } from 'msw/node'
import { handlers } from './handlers.js'

export const server = setupServer(...handlers)
```

Файл `spa/src/lab/f3-d13/docs/quick-start/vitest.setup.ts`:

```ts
import { beforeAll, afterEach, afterAll } from 'vitest'
import { server } from './src/mocks/node.js'

beforeAll(() => server.listen())
afterEach(() => server.resetHandlers())
afterAll(() => server.close())
```

Файл `spa/src/lab/f3-d13/docs/quick-start/vitest.config.ts`:

```ts
import { defineConfig } from 'vitest/config'

export default defineConfig({
  setupFiles: ['./vitest.setup.ts']
})
```

Файл `spa/src/lab/f3-d13/docs/quick-start/user.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f3-d13/docs/quick-start/user.test.ts --reporter=verbose --disable-console-intercept`:

```ts
// Наш тест до прикладу зі сторінки MSW Quick start: запит, який має перехопити обробник.
import { expect, test } from "vitest";

test("GET https://api.example.com/user", async () => {
  const response = await fetch("https://api.example.com/user");
  const user = await response.json();
  console.log(response.status, JSON.stringify(user));
  expect(user.firstName).toBe("John");
});
```

Запуск із теки прикладу з конфігом сторінки:

```text
$ cd src/lab/f3-d13/docs/quick-start
$ npx vitest run --reporter=verbose --disable-console-intercept
 × user.test.ts > GET https://api.example.com/user
   → Test timed out in 5000ms.
If this is a long-running test, pass a timeout value as the last argument or configure it globally with "testTimeout".
⎯⎯⎯⎯⎯⎯⎯ Failed Tests 1 ⎯⎯⎯⎯⎯⎯⎯
 FAIL  user.test.ts > GET https://api.example.com/user
Error: Test timed out in 5000ms.
If this is a long-running test, pass a timeout value as the last argument or configure it globally with "testTimeout".
 ❯ user.test.ts:4:1
      2| import { expect, test } from "vitest";
      3|
      4| test("GET https://api.example.com/user", async () => {
       | ^
      5|   const response = await fetch("https://api.example.com/user");
      6|   const user = await response.json();
⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯[1/1]⎯
 Test Files  1 failed (1)
      Tests  1 failed (1)
```

Тест не отримав відповіді за 5 секунд. Причина в конфігу. Під прикладом сторінка пише: переконайтеся, що
`vitest.setup.ts` стоїть у масиві `test.setupFiles`. А в самому прикладі `setupFiles` стоїть на верхньому рівні, поза
`test`. Там Vitest його не шукає, тож файл налаштувань не виконався, `server.listen()` ніхто не викликав, і запит
пішов у справжню мережу на `api.example.com`.

TypeScript помічає це сам. Команда `npx tsc --noEmit -p tsconfig.app.json` з теки `spa` друкує для цього файла:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f3-d13/docs/quick-start/vitest.config.ts(4,3): error TS2769: No overload matches this call.
  The last overload gave the following error.
    Object literal may only specify known properties, and 'setupFiles' does not exist in type 'ViteUserConfigExport'.
```

Ми поставили `setupFiles` усередину `test`, як каже примітка, і більше нічого не міняли:

Файл `spa/src/lab/f3-d13/docs/quick-start/vitest.config.fixed.ts`:

```ts
// Той самий конфіг зі сторінки MSW Quick start, але setupFiles стоїть усередині test, як
// пише примітка під прикладом: «listed in the test.setupFiles array».
import { defineConfig } from 'vitest/config'

export default defineConfig({
  test: {
    setupFiles: ['./vitest.setup.ts'],
  },
})
```

```text
$ cd src/lab/f3-d13/docs/quick-start
$ npx vitest run --config vitest.config.fixed.ts --reporter=verbose --disable-console-intercept
200 {"id":"abc-123","firstName":"John","lastName":"Maverick"}
 ✓ user.test.ts > GET https://api.example.com/user
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Тепер обробник відповів статусом 200 і користувачем John Maverick.

**Навіщо це вам.** Обробники, сервер і три хуки практики будуються так само. Окрім того, приклад показує, чому варто
запускати навіть офіційні приклади: одна дрібниця в конфігу, і MSW мовчки не вмикається.

## MSW: `2.x → 3.x`

**Де читати:** [mswjs.io/docs/migrations/2.x-to-3.x](https://mswjs.io/docs/migrations/2.x-to-3.x).

**Що це за текст.** Перелік того, що змінилося в MSW 3, і як переписати код для MSW 2.

**Якщо часу мало,** прочитайте `Breaking changes › Imports`, `onUnhandledRequest` і `Node.js version`.

Розділ `Imports` — головний для вас: обробники й допоміжні функції тепер імпортують з окремих входів пакета, і таблиця
в розділі показує новий вхід для кожного. `setupServer` і `setupWorker` лишилися в `msw/node` і `msw/browser`. Розділ
`onUnhandledRequest` пояснює перейменування на `onUnhandledFrame`, бо параметр тепер стосується будь-якого кадру
мережі, і запитів HTTP, і з'єднань WebSocket. Розділ `Node.js version` піднімає найменшу версію Node до 22. Розділ
`Life-cycle events` перейменовує подію `connection` на `websocket:connection`. Розділ `New API › Vite plugin` описує
плагін `msw/vite`, який сам віддає браузеру файл Service Worker і дає готовий об'єкт `network` для вмикання імітації
під час розробки.

**Навіщо це вам.** Коли приклад у статті чи на старій сторінці документації не запускається, спершу перевірте, чи це
не код для MSW 2.

## MSW: `Node.js`

**Де читати:** [mswjs.io/docs/integrations/node](https://mswjs.io/docs/integrations/node).

**Що це за текст.** Як увімкнути MSW у процесі Node: у тестах, у скриптах, у сервері.

**Якщо часу мало,** прочитайте `Setup` і `Enable mocking › Test runner`.

Розділ `Setup` створює `server` викликом `setupServer(...handlers)`. Розділ `Test runner` формулює три кроки для
будь-якого запускача тестів: увімкнути перехоплення до всіх тестів, скидати обробники між тестами і повернути справжні
засоби мережі після всіх. Лекція повторює їх у розділі «Сервер і три кроки». Сторінка Vitest `Mocking Requests` додає,
як це працює всередині: у Node MSW перехоплює запити бібліотекою `@mswjs/interceptors`, а в браузері через Service
Worker. Та сама сторінка Vitest прямо радить MSW для імітації мережі.

**Навіщо це вам.** У практиці три кроки стоять на початку файла `coin-screen.test.tsx`.

## MSW: `HttpResponse`, `HTTP: Error responses` і `HTTP: Network errors`

**Де читати:** [mswjs.io/docs/api/http-response](https://mswjs.io/docs/api/http-response),
[mswjs.io/docs/http/mocking-responses/error-responses](https://mswjs.io/docs/http/mocking-responses/error-responses) і
[mswjs.io/docs/http/mocking-responses/network-errors](https://mswjs.io/docs/http/mocking-responses/network-errors).

**Що це за текст.** Як будувати відповіді: з даними, з кодом помилки і як обрив мережі.

**Якщо часу мало,** прочитайте на `HttpResponse` розділи `HttpResponse.json()` і `HttpResponse.error()`, а дві інші
сторінки цілком: вони короткі.

`HttpResponse` — це звичайний клас `Response` з кількома зручними статичними методами. `HttpResponse.json(дані)` будує
відповідь з тілом JSON і правильним заголовком. Сторінка `HTTP: Error responses` радить відповідати помилкою звичайною
відповіддю з кодом помилки, `new HttpResponse(null, { status: 404 })`, і показує обробник, що віддає 404 лише для
одного ідентифікатора книжки. Сторінка `HTTP: Network errors` описує `HttpResponse.error()` як обрив мережі: помилку
DNS, вичерпаний час з'єднання, клієнта без мережі. Сторінка пише, що клієнт отримає `TypeError: Failed to fetch`. У
нашому запуску в Node повідомлення було інше, «fetch failed»: це вбудований `fetch` Node, а не браузер.

**Навіщо це вам.** Тест помилки в практиці відповідає 500 звичайною відповіддю; обрив мережі лекція показала окремим
тестом.

## MSW: `Network behavior overrides`

**Де читати:**
[mswjs.io/docs/best-practices/network-behavior-overrides](https://mswjs.io/docs/best-practices/network-behavior-overrides).

**Що це за текст.** Як змінити поведінку мережі для окремого тесту.

**Якщо часу мало,** прочитайте вступ і `One-time override`.

Вступ пояснює метод `.use()`: він ставить нові обробники **перед** тими, що передали в `setupServer`, і вони мають
пріоритет. Його можна викликати вже після `listen()`, тобто в окремому тесті. `Permanent override` — підміна, що діє,
доки її не скинуть `resetHandlers()`. `One-time override` з параметром `{ once: true }` спрацьовує на перший
відповідний запит, позначає себе вичерпаним, і наступні запити йдуть до початкових обробників. Лекція скористалася цим
для сценарію «помилка, потім повтор».

**Навіщо це вам.** Тест помилки в практиці підміняє відповідь через `server.use`, а `resetHandlers` в `afterEach` не
дає підміні дістатися наступного тесту.

## TanStack Query: `Testing`

**Де читати:**
[tanstack.com/query/latest/docs/framework/react/guides/testing](https://tanstack.com/query/latest/docs/framework/react/guides/testing).

**Що це за текст.** Як тестувати хуки й компоненти, що користуються TanStack Query.

**Якщо часу мало,** прочитайте `Our First Test` і `Turn off retries`.

Вступ каже, що з React 18 `renderHook` є прямо в `@testing-library/react`, тож окрема бібліотека для хуків не
потрібна. Розділ `Our First Test` тестує свій хук через `renderHook` з обгорткою, яка створює `QueryClient` і
`QueryClientProvider`, і пояснює: так тест повністю відокремлено від інших. Далі сказано, що обгортку можна написати
один раз, але тоді `QueryClient` треба чистити перед кожним тестом, а тести не мають іти паралельно, інакше один
вплине на інший. Розділ `Turn off retries` пояснює, що бібліотека за замовчуванням повторює запит тричі з паузою, яка
росте, і тест помилки вийде за свій час; ліки — `retry: false` у `defaultOptions` клієнта тесту. Там же застереження:
це не діє на запити, які самі задали повтори. Розділ `Set gcTime to Infinity with Jest` стосується Jest, а не Vitest.
Розділ `Testing Network Calls` показує тест запиту через бібліотеку `nock`, а `Further reading` радить статтю TkDodo,
де те саме зроблено з MSW.

Приклади на сторінці чекають результату через `waitFor(() => expect(result.current.isSuccess).toBe(true))`: функція
кидає помилку, поки запит не завершився, і `waitFor` повторює її, як пояснює розділ лекції «Чекати появи й зникнення».

**Навіщо це вам.** Функція `renderWithClient` у практиці робить рівно те, що радить сторінка: новий клієнт без
повторів на кожен виклик.

## React Router: `Testing`

**Де читати:** [reactrouter.com/start/data/testing](https://reactrouter.com/start/data/testing) і посібник
[reactrouter.com/start/framework/testing](https://reactrouter.com/start/framework/testing), на який він посилається.

**Що це за текст.** Як показати в тесті компонент, якому потрібен маршрутизатор.

**Якщо часу мало,** прочитайте посібник цілком: він короткий.

Сторінка для Data Mode має одне речення: `createRoutesStub` працює в режимах Data і Framework, деталі в посібнику.
Посібник пояснює, що компонентам з `useLoaderData`, `<Link>` і подібним потрібен контекст маршрутизатора, а
`createRoutesStub` його створює з масиву об'єктів, схожих на модулі маршрутів: з полями `path`, `Component`, `loader`
і `action`. Приклад тестує форму входу, що показує помилки з `useActionData`: дія маршруту в тесті просто повертає
об'єкт помилок.

Читаючи приклад, зверніть увагу на три речі, які ви вже вмієте помітити. У коді компонента `Form` використано без
імпорту з `react-router`. Клацання `userEvent.click(...)` стоїть без `await` і без `setup()`, а вчорашня лекція
показала, що дії user-event треба чекати. І `findByText` загорнуто ще в `waitFor`, хоча `findBy` сам уже є `getBy`
разом із `waitFor`. Тож приклад показує ідею `createRoutesStub`, а писати тест варто так, як у практиці: `await
user.click` і просто `await screen.findByText`.

**Навіщо це вам.** Екрани з лоадерами з днів «Лоадер плюс кеш» і «Лоадери й дії маршруту» тестують саме так, а лоадер,
що робить справжній `fetch`, перехопить MSW.

## Vitest: `Mocking` і `Timers`

**Де читати:** [vitest.dev/guide/mocking](https://vitest.dev/guide/mocking),
[vitest.dev/guide/mocking/timers](https://vitest.dev/guide/mocking/timers) і довідка
[vitest.dev/api/vi](https://vitest.dev/api/vi), розділ `Fake Timers`.

**Що це за текст.** Огляд імітацій у Vitest і посібник із фальшивих таймерів.

**Якщо часу мало,** прочитайте попередження на сторінці `Mocking`, приклад на сторінці `Timers` і довідку
`vi.useFakeTimers`.

Сторінка `Mocking` пояснює слово: імітація — це підроблена версія внутрішньої чи зовнішньої служби. Попередження там
важливе: після кожного тесту очищайте чи відновлюйте імітації, інакше їхній стан переходить у наступний тест. Сторінка
перелічує посібники: класи, дати, файлова система, функції, глобальні значення, модулі, запити й таймери. Посібник
`Mocking Requests` радить MSW.

Сторінка `Timers` показує приклад: функцію, що виконується через дві години, тест перевіряє викликом
`vi.runAllTimers()`, а `vi.advanceTimersByTime(2)` показує, що за 2 мс вона ще не виконалася. Довідка
`vi.useFakeTimers` перелічує, що стає фальшивим, і пише, що `nextTick` і `queueMicrotask` за замовчуванням лишаються
справжніми. Налаштування `fakeTimers.toFake` уточнює для Vitest 5: фальшивим стає все глобальне, крім цих двох, тобто
й `performance`. Дослід лекції це підтвердив. Посібник `Waiting for Async Conditions` додає, що `vi.waitFor` під
фальшивими таймерами сам прокручує час між спробами; `waitFor` з Testing Library цього не робить, і тому `findBy` під
фальшивими таймерами зависає.

**Навіщо це вам.** Тест стора в практиці проходить паузу перепідключення викликом `vi.advanceTimersByTime`.

## Testing Library: `Async Methods` і `Appearance and Disappearance`

**Де читати:**
[testing-library.com/docs/dom-testing-library/api-async](https://testing-library.com/docs/dom-testing-library/api-async)
і [testing-library.com/docs/guide-disappearance](https://testing-library.com/docs/guide-disappearance).

**Що це за текст.** Як чекати, доки щось стане правдою: елемент з'явився, зник, шпигуна викликали.

**Якщо часу мало,** прочитайте розділи `findBy Queries` і `waitFor` першої сторінки і всю другу.

Розділ `findBy Queries` пояснює, що `findBy` — це `getBy` разом із `waitFor`, і приймає параметри `waitFor` останнім
аргументом. Розділ `waitFor` має головну подробицю: повторює функцію лише кинута помилка, а повернене `false` для
нього успіх. Далі значення за замовчуванням: пробувати кожні 50 мс, здатися через 1000 мс, а ще пробувати знову
щоразу, коли документ змінився. Розділ `waitForElementToBeRemoved` описує очікування зникнення.

Друга сторінка зводить ці способи разом. Для появи вона радить `findBy`. Для зникнення є два шляхи:
`waitForElementToBeRemoved`, який сторінка називає ефективнішим, бо він реагує на зміни документа, і `waitFor` з
`queryBy` та `not.toBeInTheDocument()` усередині. Сторінка нагадує, що всі ці методи повертають обіцянку, і їх треба
чекати через `await`.

Сторінка `Using Fake Timers` того самого сайту додає два кроки після тесту з фальшивими таймерами: виконати таймери,
що чекають, і повернути справжні. Лекція скористалася цим у тесті стора.

**Навіщо це вам.** Тести практики чекають таблиці й помилки через `findByRole`, а тест завантаження перевіряє
зникнення повідомлення одразу після появи таблиці.

## MSW: `ws`

**Де читати:** [mswjs.io/docs/websocket](https://mswjs.io/docs/websocket) і довідка
[mswjs.io/docs/api/ws](https://mswjs.io/docs/api/ws).

**Що це за текст.** Як перехоплювати з'єднання WebSocket.

**Якщо часу мало,** прочитайте `Intercepting connections` і в довідці `.close(code, reason)`.

Вступ імпортує `ws` з `msw/ws`. Розділ `Intercepting connections` створює посилання `ws.link(адреса)` і слухає на
ньому подію `connection`: вона приходить на кожне з'єднання, яке відкриває код застосунку. MSW стоїть між клієнтом і
справжнім сервером і може відповідати сам або передавати повідомлення далі. Довідка `.close(code, reason)` пише, що на
відміну від звичайного `WebSocket.close` метод `client.close` приймає і ті коди, яких не можна задати вручну, щоб
імітувати закриття з боку сервера. Тому обрив з кодом 1006 у досліді лекції відтворено саме так.

**Навіщо це вам.** Практика тестує стор цін власним класом з дня 47, а лекція показала, що з MSW `ws` той самий
сценарій працює, якщо прокручувати час асинхронно.

## Запитання для перевірки

**1. Чому дослівний приклад зі сторінки MSW `Quick start` не перехопив запит?**

<details><summary>Відповідь</summary>

У конфігу `setupFiles` стоїть на верхньому рівні, а Vitest шукає його в `test.setupFiles`, як і пише примітка під
прикладом. Файл налаштувань не виконався, `server.listen()` ніхто не викликав. TypeScript це помічає: «'setupFiles'
does not exist in type».

</details>

**2. Як у MSW 3 імпортують `http` і `HttpResponse` і як звався в MSW 2 параметр `onUnhandledFrame`?**

<details><summary>Відповідь</summary>

З `msw/http`. Параметр звався `onUnhandledRequest`.

</details>

**3. Що робить підміна з `{ once: true }` після першого запиту?**

<details><summary>Відповідь</summary>

Позначає себе вичерпаною, і наступні запити отримують відповідь початкових обробників із `setupServer`.

</details>

**4. Які дві поради сторінки TanStack Query `Testing` прибирають пастку дня?**

<details><summary>Відповідь</summary>

Новий `QueryClient` в обгортці кожного тесту, щоб тест був відокремлений від інших, і `retry: false` у налаштуваннях
клієнта тесту, щоб тест помилки не виходив за свій час.

</details>

**5. Що в прикладі зі сторінки React Router `Testing` варто писати інакше?**

<details><summary>Відповідь</summary>

Імпортувати `Form` з `react-router`, створити `user` через `userEvent.setup()` і чекати клацання через `await`, а
замість `waitFor(() => screen.findByText(...))` писати просто `await screen.findByText(...)`.

</details>

**6. Чому `waitFor` під фальшивими таймерами Vitest зависає, а `vi.waitFor` ні?**

<details><summary>Відповідь</summary>

`waitFor` з Testing Library чекає на `setTimeout` і `setInterval`, а вони фальшиві й не рухаються самі. `vi.waitFor`,
за сторінкою Vitest `Waiting for Async Conditions`, під фальшивими таймерами сам прокручує час між спробами.

</details>
