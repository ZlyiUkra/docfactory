# Лекція. Фаза 3, день 13. Тести з мережею

У днях «Серверний стан: TanStack Query», «Лоадер плюс кеш» і «Мутації й оптимістичні оновлення» ваші екрани навчилися
вантажити дані з сервера, а в дні «Стор поза React і перепідключення» стор цін навчився переживати обрив WebSocket.
Учорашні тести компонентів обходилися без мережі: форма нічого не вантажила. Сьогодні тести дійдуть до екранів, які
чекають відповіді сервера. Такий екран має три стани: поки відповіді немає, коли сервер відповів помилкою і коли
відповів даними. Тест має пройти всі три, не чекаючи справжнього сервера і не залежачи від того, чи він сьогодні
працює. А тест стора має перевірити перепідключення після обриву за долі секунди, хоча стор чекає між спробами цілі
секунди. Скільки займає кожна частина, сказано в розділі «Як читати цю лекцію».

Числа й вивід у лекції отримано на React 19.3.1, TanStack Query 5.108.4, MSW 3.0.10, Vitest 5.1.0 із середовищем jsdom
31.0.0, React Testing Library 16.3.3, user-event 14.6.8 і Node 24.22.0.

Практика дня — тести екрана монет, який вантажить ціни, і тест стора цін із дня «Стор поза React і перепідключення».
Щоб не показувати розв'язку, лекція бере домашню бібліотеку: каталог книжок, який вантажиться з сервера, і лічильник
читачів у залі, який приходить через WebSocket.

**Після лекції ви зможете пояснити:**

- що таке MSW і чим підроблений сервер кращий за підміну функції `fetch`;
- що змінилося в MSW 3 порівняно з MSW 2 і чому приклади на старих сторінках не запускаються як є;
- як увімкнути MSW у тестах трьома кроками і як підмінити відповідь для одного тесту;
- як перевірити стан завантаження, помилку сервера, обрив мережі й успіх;
- чому кожен тест має отримати свій `QueryClient` без повторів запиту;
- що робить MSW із запитом, для якого немає обробника;
- як фальшиві таймери Vitest проходять хвилини очікування за мілісекунди;
- як підмінити `WebSocket` власним класом або обробником `ws` з MSW;
- чому фальшиві таймери й `findBy` разом зависають і як цього уникнути.

## Як читати цю лекцію

Лекція довга, тому її поділено на три частини. Кожна частина розрахована на один підхід і закінчується дослідом, який
можна запустити. Між частинами можна зупинитися на годину чи на день: кожна наступна починає з кількох речень про те,
що з попередніх для неї потрібне. Перші дві частини закінчуються розділом «Що винести з частини» з кількома
твердженнями, які варто забрати з собою, і короткою зупинкою із запитаннями лише за цією частиною. Третя частина
закінчується запитаннями за всю лекцію.

Час у таблиці пораховано за обсягом тексту, по тисячі символів за хвилину, з округленням до п'яти хвилин угору. У час
першої частини входить вступ лекції і цей розділ, у час третьої розділи від «Як перевірити самому» до кінця. Запуск
дослідів іде понад цей час.

| Частина | Назва | Про що вона | Час | Що ви вмієте після неї |
|---|---|---|---|---|
| 1 | Підроблений сервер MSW | чому не справжній сервер; MSW 3 і його імпорти; обробник; сервер і три кроки; чотири стани каталогу | 20 хвилин | провести екран через завантаження, успіх, помилку сервера, обрив мережі й повтор без справжнього сервера |
| 2 | Кеш між тестами і запити без обробника | один `QueryClient` на всі тести; повтори за замовчуванням; `onUnhandledFrame`; `findBy`, `waitFor` і зникнення; `createRoutesStub` | 15 хвилин | дати кожному тесту свій кеш без повторів і помітити забутий обробник |
| 3 | WebSocket і фальшиві таймери | підроблений `WebSocket`; `vi.useFakeTimers`; обрив, пауза, нове з'єднання; MSW `ws`; фальшиві таймери і `findBy`; запитання за всю лекцію | 25 хвилин | перевірити перепідключення стора за мілісекунди і не повісити тест фальшивими таймерами |

**Разом на всю лекцію:** 60 хвилин.

## Частина 1 з 3. Підроблений сервер MSW

Ця частина ставить бібліотеку MSW, пояснює, як вона перехоплює запити, і проводить екран каталогу через усі його
стани: завантаження, успіх, помилку сервера, обрив мережі й повтор після помилки. З попередніх днів знадобляться
`useQuery` з дня «Серверний стан: TanStack Query» і тести за поведінкою з учорашнього дня «Тести компонентів».

## Чому не справжній сервер

Найпростіше, здається, запустити справжній сервер і тестувати екран проти нього. Але тоді тест падає, коли сервер
лежить, коли повільна мережа чи коли хтось змінив дані в базі. Ще гірше з помилками: щоб перевірити, як екран показує
відповідь 500, треба змусити справжній сервер зламатися саме тоді, коли біжить тест.

Друга думка — підмінити функцію `fetch` шпигуном `vi.fn()`, який повертає підготовлену відповідь. Так роблять, і так
працювала практика дня «Стор поза React і перепідключення» з файлом `fake-api.ts`. Але такий тест знає, як саме код
звертається до мережі: що він кличе саме `fetch`, а не іншу бібліотеку, і з якими аргументами. Перепишете запит на
іншу бібліотеку, і тест упаде, хоча екран працює. Це та сама хибна тривога з учорашньої лекції: тест прив'язано до
реалізації.

**MSW**, повна назва Mock Service Worker, розв'язує обидві проблеми. Вона перехоплює запити на рівні мережі: код
застосунку кличе `fetch` як завжди, запит виходить із нього, і вже на виході його перехоплює MSW і віддає відповідь,
яку описав тест. Код застосунку не знає, що його тестують, а тест не знає, як код робить запит. Тест описує лише
мережу: на такий запит відповісти так.

## MSW 3 і що в ньому змінилося

MSW ставлять як залежність розробки:

Команди для термінала, з теки `spa`:

```bash
npm install --save-dev msw
```

Сьогодні ця команда ставить MSW 3; у нашому запуску стала версія 3.0.10. Третя версія вийшла недавно, і багато
сторінок в інтернеті, а також частина сторінок самої документації, досі показують код для MSW 2. Сторінка `2.x → 3.x`
документації MSW перелічує зміни. Три з них ви зустрінете сьогодні.

Перша зміна — імпорти. У MSW 2 усе імпортували з кореня пакета: `import { http, HttpResponse } from 'msw'`. У MSW 3
кожна частина має свій вхід:

| Що | MSW 2 | MSW 3 |
|---|---|---|
| `http`, `HttpResponse` | `msw` | `msw/http` |
| `ws` | `msw` | `msw/ws` |
| `delay` | `msw` | `msw/utils/delay` |
| `setupServer` | `msw/node` | `msw/node`, без змін |

Друга зміна — назва параметра `onUnhandledRequest`, про який піде мова в другій частині: тепер він `onUnhandledFrame`.
Третя — найменша версія Node: MSW 3 потребує Node 22 або новішого, а у вашому проєкті Node 24.

Тож коли ви бачите приклад з `from 'msw'`, це код для MSW 2, і в MSW 3 його імпорти треба переписати за таблицею.

Цікава подробиця: після встановлення команда `npm ls msw` показує MSW двічі, бо він уже був у проєкті як залежність
самого Vitest, пакета `@vitest/mocker`. Сторінка `Vitest` у документації MSW згадує, що Vitest постачається з MSW
усередині. Для ваших тестів це нічого не змінює: імпортуйте `msw` як свою залежність.

## Обробник запиту

Тест описує мережу **обробниками запитів**. Обробник — це пара: який запит перехопити і що на нього відповісти.
Сторінка `Quick start` документації MSW показує перший обробник, і за ним зроблено обробник каталогу бібліотеки:

Файл `spa/src/lab/f3-d13/handlers.ts`:

```ts
// Обробники MSW за замовчуванням: на GET /api/books підроблений сервер віддає дві книжки.
// Окремий тест може на час себе підмінити відповідь через server.use.
import { http, HttpResponse } from "msw/http";
import type { Book } from "./books-api";

export const BOOKS: Book[] = [
  { id: 1, title: "Кобзар" },
  { id: 2, title: "Лісова пісня" },
];

export const handlers = [http.get("/api/books", () => HttpResponse.json(BOOKS))];
```

`http.get("/api/books", ...)` перехоплює запит `GET` на адресу `/api/books`. Функцію другим аргументом MSW викликає на
кожен такий запит, а вона повертає відповідь. `HttpResponse.json(BOOKS)` будує відповідь зі статусом 200, заголовком
`Content-Type: application/json` і тілом-масивом книжок.

Адреса тут відносна, як у коді застосунку. У браузері відносну адресу доповнює адреса сторінки. У jsdom сторінка теж
має адресу, `http://localhost:3000/`, як показує дослід другої частини, і MSW зіставляє запит з обробником так само.

## Сервер і три кроки

Обробники самі нічого не роблять. Їх треба передати функції, яка вмикає перехоплення в процесі. Тести Vitest біжать у
Node, тому функція — `setupServer` з `msw/node`. Сторінка `Node.js` документації пояснює: вона повертає об'єкт
`server`, яким керують перехопленням у поточному процесі Node.

Файл `spa/src/lab/f3-d13/server.ts`:

```ts
// Підроблений сервер для тестів у Node: перехоплює запити цього процесу й відповідає
// обробниками з handlers.ts.
import { setupServer } from "msw/node";
import { handlers } from "./handlers";

export const server = setupServer(...handlers);
```

Та сама сторінка називає три кроки для будь-якого запускача тестів:

1. Увімкнути перехоплення до всіх тестів: `server.listen()`.
2. Скидати підміни між тестами: `server.resetHandlers()`.
3. Повернути справжні засоби мережі після всіх тестів: `server.close()`.

У Vitest ці кроки ставлять у хуки `beforeAll`, `afterEach` і `afterAll`. Документація радить класти їх у файл
налаштувань, який Vitest запускає перед кожним файлом тестів. У досліді вони стоять на початку самого файла тестів,
щоб усе було видно в одному місці.

Навіщо другий крок, видно з того, як тест підміняє відповідь. Розділ `Network behavior overrides` документації пояснює
метод `server.use(...)`: він ставить нові обробники **перед** початковими, і вони мають пріоритет. Тест помилки кличе
`server.use` з обробником, що відповідає 500, і на час цього тесту каталог «ламається». Але підміна лишається, доки її
не прибрати. Без `server.resetHandlers()` наступний тест теж отримав би 500.

## Екран каталогу

Екран, який тестуємо, має три стани одного запиту. Запит — звичайна функція `getBooks`:

Файл `spa/src/lab/f3-d13/books-api.ts`:

```ts
// Запит каталогу домашньої бібліотеки. Функція повертає масив книжок або кидає помилку
// з методом, адресою і статусом відповіді.
export type Book = { id: number; title: string };

export async function getBooks(): Promise<Book[]> {
  const response = await fetch("/api/books");
  if (!response.ok) throw new Error(`GET /api/books: ${response.status}`);
  return (await response.json()) as Book[];
}
```

Екран бере її в `useQuery`, як у дні «Серверний стан: TanStack Query», і показує один із трьох станів:

Файл `spa/src/lab/f3-d13/Catalog.tsx`:

```tsx
// Екран каталогу: три стани одного запиту. Поки відповіді немає — повідомлення про
// завантаження, після помилки — текст помилки й кнопка повтору, після успіху — список.
import { useQuery } from "@tanstack/react-query";
import { getBooks } from "./books-api";

export function Catalog() {
  const { data, error, isPending, refetch } = useQuery({ queryKey: ["books"], queryFn: getBooks });
  if (isPending) return <p role="status">Завантаження каталогу…</p>;
  if (error)
    return (
      <div role="alert">
        <p>Не вдалося завантажити каталог: {error.message}</p>
        <button type="button" onClick={() => refetch()}>
          Спробувати ще
        </button>
      </div>
    );
  return (
    <ul aria-label="Каталог">
      {data.map((book) => (
        <li key={book.id}>{book.title}</li>
      ))}
    </ul>
  );
}
```

Повідомлення про завантаження має роль `status`, тобто область, яку екранний читач оголошує, коли її текст змінюється.
Помилка має роль `alert`, як учора. Кнопка «Спробувати ще» кличе `refetch`, тобто просить TanStack Query запитати
сервер знову.

`useQuery` потребує `QueryClient` над собою. Тест не бере клієнта застосунку, а створює свій для кожного рендеру.
Навіщо саме свій і чому без повторів, покаже друга частина. Учора ви бачили пораду зі сторінки `Setup` React Testing
Library: провайдери, потрібні всім тестам, виносять у свою функцію рендеру. Ось вона:

Файл `spa/src/lab/f3-d13/render-with-client.tsx`:

```tsx
// Показує компонент усередині власного QueryClient: новий клієнт на кожен виклик, без
// повторів запиту, щоб тест помилки не чекав трьох спроб.
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render } from "@testing-library/react";
import type { ReactElement } from "react";

export function renderWithClient(ui: ReactElement) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return { client, ...render(<QueryClientProvider client={client}>{ui}</QueryClientProvider>) };
}
```

## Дослід: чотири стани каталогу

Чотири тести проводять екран через усі стани. Перший перевіряє завантаження й успіх. Другий підміняє відповідь на 500.
Третій імітує обрив мережі. Четвертий отримує одну помилку, а потім натискає «Спробувати ще».

Файл `spa/src/lab/f3-d13/catalog.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d13/catalog.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Три стани екрана каталогу через підроблений сервер MSW: завантаження, успіх, помилка
// сервера, обрив мережі і повтор після помилки.
import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw/http";
import { afterAll, afterEach, beforeAll, expect, test } from "vitest";
import { Catalog } from "./Catalog";
import { renderWithClient } from "./render-with-client";
import { server } from "./server";

// Увімкнути перехоплення до всіх тестів, скинути підміни після кожного, вимкнути після всіх.
beforeAll(() => server.listen({ onUnhandledFrame: "error" }));
afterEach(() => server.resetHandlers());
afterAll(() => server.close());

test("спершу завантаження, потім список", async () => {
  renderWithClient(<Catalog />);
  console.log("одразу після рендеру:", screen.getByRole("status").textContent);
  const list = await screen.findByRole("list", { name: "Каталог" });
  console.log("після відповіді:", within(list).getAllByRole("listitem").map((item) => item.textContent));
  expect(screen.queryByRole("status")).not.toBeInTheDocument();
});

test("сервер відповів 500", async () => {
  server.use(http.get("/api/books", () => new HttpResponse(null, { status: 500 })));
  renderWithClient(<Catalog />);
  const alert = await screen.findByRole("alert");
  console.log("помилка сервера:", alert.querySelector("p")?.textContent);
  expect(alert).toHaveTextContent("GET /api/books: 500");
});

test("мережа обірвалася", async () => {
  server.use(http.get("/api/books", () => HttpResponse.error()));
  renderWithClient(<Catalog />);
  const alert = await screen.findByRole("alert");
  console.log("обрив мережі:", alert.querySelector("p")?.textContent);
});

test("одна помилка, потім «Спробувати ще»", async () => {
  const user = userEvent.setup();
  server.use(http.get("/api/books", () => new HttpResponse(null, { status: 503 }), { once: true }));
  renderWithClient(<Catalog />);
  await user.click(await screen.findByRole("button", { name: "Спробувати ще" }));
  const list = await screen.findByRole("list", { name: "Каталог" });
  console.log("після повтору:", within(list).getAllByRole("listitem").map((item) => item.textContent));
});
```

```text
$ npx vitest run src/lab/f3-d13/catalog.test.tsx --reporter=verbose --disable-console-intercept
одразу після рендеру: Завантаження каталогу…
після відповіді: [ 'Кобзар', 'Лісова пісня' ]
помилка сервера: Не вдалося завантажити каталог: GET /api/books: 500
обрив мережі: Не вдалося завантажити каталог: fetch failed
 ✓ src/lab/f3-d13/catalog.test.tsx > спершу завантаження, потім список
 ✓ src/lab/f3-d13/catalog.test.tsx > сервер відповів 500
після повтору: [ 'Кобзар', 'Лісова пісня' ]
 ✓ src/lab/f3-d13/catalog.test.tsx > мережа обірвалася
 ✓ src/lab/f3-d13/catalog.test.tsx > одна помилка, потім «Спробувати ще»
 Test Files  1 passed (1)
      Tests  4 passed (4)
```

Розберемо кожен тест.

**Завантаження й успіх.** Одразу після `render` на екрані «Завантаження каталогу…»: відповідь ще не прийшла, бо навіть
підроблений сервер відповідає не в ту саму мить. Тому стан завантаження можна перевірити звичайним `getByRole`. Список
з'являється пізніше, і його тест чекає через `findByRole`, як учора. Після появи списку повідомлення про завантаження
зникає, і `queryByRole("status")` повертає `null`.

**Помилка сервера.** `server.use(...)` на час тесту замінив відповідь: `new HttpResponse(null, { status: 500 })`
означає порожнє тіло зі статусом 500. Так документація MSW на сторінці `HTTP: Error responses` радить відповідати
помилкою: це звичайна відповідь з кодом помилки. `getBooks` побачив `response.ok === false` і кинув помилку з текстом
«GET /api/books: 500», а екран показав її в ролі `alert`.

**Обрив мережі.** `HttpResponse.error()` імітує не відповідь з помилкою, а її відсутність: сервер не відповів зовсім.
Сторінка `HTTP: Network errors` називає випадки, які так моделюють: помилка DNS, вичерпаний час з'єднання, людина без
мережі. Та сама сторінка пише, що клієнт отримає `TypeError: Failed to fetch`. Це текст браузера. У Node вбудований
`fetch` називає ту саму помилку інакше, і наш запуск показав «fetch failed». Тому тест обриву мережі перевіряє роль
`alert`, а не точний текст помилки: точний текст залежить від середовища.

**Помилка, потім повтор.** Підміна з параметром `{ once: true }` спрацьовує один раз. Розділ `One-time override`
документації пояснює: використавши підміну, обробник позначає себе вичерпаним, і наступні запити йдуть до початкових
обробників. Тому перший запит отримав 503 і екран показав кнопку, а після клацання «Спробувати ще» другий запит
отримав список.

Зверніть увагу, чого в тестах немає. Жоден тест не знає, що `getBooks` кличе саме `fetch`. Якби ви переписали його на
іншу бібліотеку запитів, тести лишилися б зеленими: вони описують лише мережу й екран.

## Файли дослідів

Кожен приклад коду в цій лекції є цілим файлом. Над кожним блоком коду написано, куди його покласти і як запустити.
Усі файли лежать у теці `spa/src/lab/f3-d13/`, тобто в теці дослідів сьогоднішнього дня у вашому проєкті `spa`.
Команди запускайте з теки `spa`. Досліди потребують пакета `msw`, який ставить команда з розділу «MSW 3 і що в
ньому змінилося». Решта пакетів стоїть у проєкті з попередніх днів.

## Що винести з частини 1

- MSW перехоплює запити на рівні мережі: код застосунку не знає, що його тестують, а тест не знає, як код робить
  запит.
- У MSW 3 `http` і `HttpResponse` імпортують з `msw/http`, а не з `msw`.
- Три кроки: `server.listen()` до всіх тестів, `server.resetHandlers()` після кожного, `server.close()` після всіх.
- `server.use(...)` підміняє відповідь для одного тесту; `{ once: true }` — для одного запиту.
- Помилка сервера — відповідь з кодом 500; обрив мережі — `HttpResponse.error()`.

## Зупинка після частини 1: перевірте себе

**1. Чим тест з MSW кращий за тест, у якому `fetch` підмінено шпигуном?**

<details><summary>Відповідь</summary>

Тест із шпигуном знає, що код кличе саме `fetch` і з якими аргументами, тобто прив'язаний до реалізації. Тест з MSW
описує лише мережу: на такий запит така відповідь. Код можна переписати на іншу бібліотеку запитів, і тест лишиться
зеленим.

</details>

**2. Приклад у статті починається з `import { http, HttpResponse } from 'msw'`. Що з ним у вашому проєкті?**

<details><summary>Відповідь</summary>

Це код для MSW 2. У MSW 3 ці імпорти йдуть з `msw/http`, як пише сторінка `2.x → 3.x`.

</details>

**3. Тест помилки викликав `server.use` з відповіддю 500, а в `afterEach` немає `server.resetHandlers()`. Що побачить
наступний тест?**

<details><summary>Відповідь</summary>

Теж 500: підміна стоїть перед початковими обробниками, доки її не скинуть. Наступний тест успіху впаде, хоча екран
працює.

</details>


## Частина 2 з 3. Кеш між тестами і запити без обробника

Ця частина про дві речі, які роблять тести з мережею повільними й заплутаними. Перша — кеш TanStack Query, якщо він
один на всі тести. Друга — запит, для якого тест забув описати відповідь. Наприкінці частина пояснює, як чекати появи
й зникнення елементів і як тестують маршрути з лоадерами. З першої частини знадобиться екран каталогу і сервер MSW.

## Пастка дня: один `QueryClient` на всі тести

`QueryClient` тримає кеш запитів. У застосунку він один на всю сторінку, і це правильно: усі екрани бачать ті самі
дані. У тестах така сама будова шкодить. Дослід бере ті самі тести, що й у першій частині, але з одним клієнтом на
весь файл і з налаштуваннями за замовчуванням. Слухач `server.events.on("request:start", ...)` рахує запити, які
дійшли до MSW.

Файл `spa/src/lab/f3-d13/shared-client.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d13/shared-client.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Пастка: один QueryClient на всі тести файла, з налаштуваннями за замовчуванням. Ті самі
// два тести, що й у catalog.test.tsx: спершу успіх, потім помилка сервера.
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { http, HttpResponse } from "msw/http";
import { afterAll, afterEach, beforeAll, test } from "vitest";
import { Catalog } from "./Catalog";
import { server } from "./server";

const sharedClient = new QueryClient();
let requests = 0;

beforeAll(() => {
  server.listen({ onUnhandledFrame: "error" });
  server.events.on("request:start", () => requests++);
});
afterEach(() => server.resetHandlers());
afterAll(() => server.close());

test("успіх", async () => {
  render(<QueryClientProvider client={sharedClient}><Catalog /></QueryClientProvider>);
  await screen.findByRole("list", { name: "Каталог" });
  console.log(`успіх: список є, запитів до сервера ${requests}`);
});

test("помилка сервера", async () => {
  requests = 0;
  server.use(http.get("/api/books", () => new HttpResponse(null, { status: 500 })));
  const started = performance.now();
  render(<QueryClientProvider client={sharedClient}><Catalog /></QueryClientProvider>);
  console.log("одразу після рендеру на екрані:", screen.queryByRole("list") ? "список з кешу" : "інше");
  try {
    await screen.findByRole("alert");
    console.log(`помилка з'явилася за ${Math.round(performance.now() - started)} мс`);
  } catch (error) {
    console.log(`findByRole("alert") здався за ${Math.round((performance.now() - started) / 100) * 100} мс:`,
      String((error as Error).message).split("\n")[0]);
  }
  console.log(`запитів до сервера за цей час: ${requests}`);
});

test("свій клієнт, але повтори за замовчуванням", async () => {
  requests = 0;
  server.use(http.get("/api/books", () => new HttpResponse(null, { status: 500 })));
  const started = performance.now();
  render(<QueryClientProvider client={new QueryClient()}><Catalog /></QueryClientProvider>);
  await screen.findByRole("alert", {}, { timeout: 10_000 });
  console.log(`помилка з'явилася приблизно за ${Math.round((performance.now() - started) / 100) * 100} мс, запитів до сервера: ${requests}`);
}, 15_000);
```

```text
$ npx vitest run src/lab/f3-d13/shared-client.test.tsx --reporter=verbose --disable-console-intercept
успіх: список є, запитів до сервера 1
одразу після рендеру на екрані: список з кешу
 ✓ src/lab/f3-d13/shared-client.test.tsx > успіх
findByRole("alert") здався за 1000 мс: Unable to find role="alert"
запитів до сервера за цей час: 1
 ✓ src/lab/f3-d13/shared-client.test.tsx > помилка сервера
помилка з'явилася приблизно за 7000 мс, запитів до сервера: 4
 ✓ src/lab/f3-d13/shared-client.test.tsx > свій клієнт, але повтори за замовчуванням
 Test Files  1 passed (1)
      Tests  3 passed (3)
```

Тест успіху пройшов і поклав список у кеш спільного клієнта. Тест помилки показав одразу після рендеру «список з
кешу»: клієнт пам'ятав книжки з попереднього тесту. TanStack Query показав їх і пішов оновлювати дані у фоні. Сервер
відповів 500, TanStack Query почав повторювати запит, а на екрані тим часом лишався список з кешу. За секунду, яку
чекав `findByRole`, роль `alert` так і не з'явилася, а до сервера дійшов лише один запит. Тест перевіряв помилку, а
побачив дані сусіднього тесту. Це перша половина пастки: кеш протікає з тесту в тест.

Третій тест має свого клієнта, тож кешу з чужих тестів у нього немає. Але налаштування за замовчуванням лишилися, і
помилка з'явилася лише приблизно через 7000 мс, після чотирьох запитів. Розділ `Turn off retries` сторінки `Testing`
документації TanStack Query пояснює: бібліотека за замовчуванням повторює невдалий запит тричі з паузою, яка щоразу
подвоюється, тож тест помилки, найімовірніше, вийде за свій час. Паузи 1000, 2000 і 4000 мс разом і дають ті 7000 мс.
Тест мав свій час 15 секунд лише тому, що ми дали йому стільки навмисно. Звичайний тест Vitest має 5 секунд, а
`findBy` чекає 1 секунду, тож він упав би. Це друга половина пастки.

Ліки описано на тій самій сторінці. Розділ `Our First Test` створює новий `QueryClient` в обгортці кожного тесту і
пояснює, що так тест повністю відокремлено від інших. Там же сказано: обгортку можна створити один раз, але тоді кеш
треба чистити перед кожним тестом, а тести не мають бігти паралельно. Розділ `Turn off retries` додає до клієнта
`defaultOptions: { queries: { retry: false } }`. Наша функція `renderWithClient` з першої частини робить обидві речі,
і тому тести каталогу йшли за десятки мілісекунд.

Одне застереження з того самого розділу: `retry: false` у клієнті діє лише на запити, які не задали повторів самі.
Якщо `useQuery` в коді має `retry: 5`, клієнт тесту його не переважить.

## Запит без обробника

Що буде, якщо екран запитає адресу, для якої тест не описав відповіді? Дослід запускає MSW без жодного обробника і
запитує `/api/authors` двічі: з налаштуванням за замовчуванням і з `onUnhandledFrame: "error"`.

Файл `spa/src/lab/f3-d13/unhandled.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f3-d13/unhandled.test.ts --reporter=verbose --disable-console-intercept`:

```ts
// Запит, для якого немає обробника: що робить MSW 3 за замовчуванням і з onUnhandledFrame: "error".
// Відносна адреса в jsdom веде на адресу сторінки, а там ніхто не слухає, тож справжній запит падає.
import { setupServer } from "msw/node";
import { afterEach, test, vi } from "vitest";

const errors = vi.spyOn(console, "error").mockImplementation(() => {});
const warnings = vi.spyOn(console, "warn").mockImplementation(() => {});
afterEach(() => {
  errors.mockClear();
  warnings.mockClear();
});

async function askAuthors() {
  try {
    const response = await fetch("/api/authors");
    return `відповідь ${response.status}`;
  } catch (error) {
    return `помилка: ${(error as Error).message}`;
  }
}

function firstLines(spy: typeof errors) {
  return spy.mock.calls.map((call) => String(call[0]).split("\n")[0]);
}

test("без налаштування", async () => {
  console.log("адреса сторінки в jsdom:", location.href);
  const server = setupServer();
  server.listen();
  console.log("fetch:", await askAuthors());
  console.log("console.warn:", firstLines(warnings), "| console.error:", firstLines(errors));
  server.close();
});

test('onUnhandledFrame: "error"', async () => {
  const server = setupServer();
  server.listen({ onUnhandledFrame: "error" });
  console.log("fetch:", await askAuthors());
  console.log("console.warn:", firstLines(warnings), "| console.error:", firstLines(errors));
  server.close();
});
```

```text
$ npx vitest run src/lab/f3-d13/unhandled.test.tsx --reporter=verbose --disable-console-intercept
адреса сторінки в jsdom: http://localhost:3000/
fetch: помилка: fetch failed
console.warn: [
  '[MSW] Warning: intercepted a request without a matching request handler:'
] | console.error: []
fetch: помилка: fetch failed
console.warn: [] | console.error: [
  '[MSW] Error: intercepted a request without a matching request handler:'
]
 ✓ src/lab/f3-d13/unhandled.test.ts > без налаштування
 ✓ src/lab/f3-d13/unhandled.test.ts > onUnhandledFrame: "error"
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

Сторінка `setupServer: listen()` документації MSW 3 описує три стратегії для запиту без обробника. `"warn"` стоїть за
замовчуванням: MSW друкує попередження і пропускає запит далі, у справжню мережу. `"error"` друкує помилку і зупиняє
запит. `"bypass"` мовчки пропускає запит далі.

У першому тесті MSW надрукував попередження «intercepted a request without a matching request handler» і пропустив
запит. Відносна адреса в jsdom веде на `http://localhost:3000`, там ніхто не слухає, і `fetch` упав з «fetch failed».
Тест не впав: він лише надрукував попередження, яке легко пропустити серед іншого виводу. Гірше, якщо за адресою щось
відповідає: тоді тест ходить у справжню мережу і залежить від неї.

У другому тесті MSW надрукував помилку і сам зупинив запит. Тому в тестах ставлять `onUnhandledFrame: "error"`, як у
досліді першої частини: забутий обробник одразу видно.

Назва параметра нова. У MSW 2 він звався `onUnhandledRequest`, а сторінка `2.x → 3.x` пояснює, що тепер він
`onUnhandledFrame` і стосується будь-якого **кадру мережі**, тобто і запитів HTTP, і з'єднань WebSocket. Перша версія
наших дослідів мала стару назву, і її впіймав TypeScript: команда `npx tsc` надрукувала «'onUnhandledRequest' does not
exist in type». Без перевірки типів стара назва мовчки нічого б не робила, і MSW лишався б на стратегії `"warn"`.

## Чекати появи й зникнення

Учора ви бачили `findBy`, який чекає появи елемента. Сторінка `DOM Testing Library: Async Methods` пояснює, що
`findBy` — це `getBy` разом із функцією `waitFor`. Функція `waitFor` викликає передану їй функцію знову і знову, доки
та не перестане кидати помилку або не мине час. Важлива подробиця з тієї самої сторінки: повторює її лише кинута
помилка. Функція, що просто повертає `false`, для `waitFor` означає успіх. За замовчуванням `waitFor` пробує кожні 50
мс протягом 1000 мс, а ще стежить за змінами документа і пробує знову щоразу, коли документ змінився.

Для чого брати `waitFor` замість `findBy`? Для перевірок, які не є пошуком елемента: наприклад, `await waitFor(() =>
expect(onSave).toHaveBeenCalledTimes(1))` чекає, доки шпигун отримає виклик. Для появи елемента документація радить
саме `findBy`, а для зникнення є `waitForElementToBeRemoved`: він чекає, доки елемент піде з документа. Сторінка
`Appearance and Disappearance` збирає ці способи разом. У досліді каталогу зникнення перевірено простіше: коли список
уже з'явився, повідомлення про завантаження мало зникнути в тому самому рендері, тож `queryByRole("status")` перевірив
це одразу.

## Маршрути з лоадерами

Екрани з днів «Лоадер плюс кеш» і «Лоадери й дії маршруту» отримують дані не з `useQuery`, а з лоадера маршруту. Такий
компонент кличе `useLoaderData` і без маршрутизатора не показується. Розділ `Testing` документації React Router для
режиму Data Mode відсилає до функції `createRoutesStub`. Довідка про неї описує її так: вона створює компонент, який
показує передані маршрути в контексті маршрутизатора, придатному для тестів. Маршрути передають масивом об'єктів з
полями `path`, `Component`, `loader` і `action`. Лоадер у тесті може повернути підготовлені дані сам або зробити
справжній `fetch`, і тоді його перехопить MSW. Розбір читання показує приклад зі сторінки і що в ньому варто
виправити.

## Що винести з частини 2

- Кожен тест отримує свій `QueryClient`: інакше кеш одного тесту бачить інший.
- `retry: false` у клієнті тесту: інакше помилка з'являється лише після трьох повторів, приблизно за 7 секунд.
- `onUnhandledFrame: "error"` робить забутий обробник помітним одразу; у MSW 2 цей параметр звався
  `onUnhandledRequest`.
- `findBy` для появи, `waitFor` для інших перевірок, що мають стати правдою згодом, `waitForElementToBeRemoved` для
  зникнення.

## Зупинка після частини 2: перевірте себе

**1. Тест помилки зі спільним клієнтом показав список замість помилки. Звідки список?**

<details><summary>Відповідь</summary>

З кешу: попередній тест поклав туди книжки, а клієнт той самий. TanStack Query показав дані з кешу і пішов оновлювати
їх у фоні, а поки оновлення з повторами триває, на екрані лишаються дані з кешу.

</details>

**2. Скільки запитів зробить TanStack Query за замовчуванням, якщо сервер щоразу відповідає 500, і скільки часу це
займе?**

<details><summary>Відповідь</summary>

Чотири: перший і три повтори з паузами 1000, 2000 і 4000 мс. У досліді помилка з'явилася приблизно через 7000 мс.

</details>

**3. Чому `waitFor(() => screen.queryByText("Готово") !== null)` не чекає появи тексту?**

<details><summary>Відповідь</summary>

`waitFor` повторює функцію, лише коли та кидає помилку. Ця функція повертає `false` і нічого не кидає, тож `waitFor`
одразу вважає її виконаною. Потрібен `findByText("Готово")` або `expect(...)` усередині `waitFor`.

</details>


## Частина 3 з 3. WebSocket і фальшиві таймери

Ця частина тестує стор, який тримає WebSocket-з'єднання і перепідключається після обриву. Ви побачите, як фальшиві
таймери Vitest проходять паузу між спробами за мить, як підмінити `WebSocket` власним класом або обробником `ws` з MSW
і чому фальшиві таймери разом із `findBy` зависають. З попередніх днів знадобиться стор цін із дня «Стор поза React і
перепідключення» з його паузою між спробами.

## Що перевіряти в сторі з перепідключенням

Стор цін з дня «Стор поза React і перепідключення» після обриву з'єднання показує «перепідключаюсь через N с», чекає
випадкову паузу і пробує знову. Пауза росте з кожною спробою і може дійти до 30 секунд. Тест, який чекав би ці паузи
по-справжньому, тривав би хвилини. І справжньої біржі в тесті бути не повинно: тест, що ходить до неї, залежить від
мережі й від того, що біржа надсилає саме зараз. MSW у Node перехоплює і WebSocket, але про це трохи нижче.

Тож тестові потрібні дві підміни. Замість справжнього `WebSocket` — клас, яким тест керує сам: коли «сервер» відкрив
з'єднання, коли надіслав повідомлення, коли обірвав. Замість справжнього часу — фальшивий годинник, який тест
прокручує вперед.

## Лічильник читачів у залі

Щоб не показувати розв'язку практики, дослід бере маленький стор бібліотеки: лічильник читачів у залі приходить через
WebSocket, а після обриву стор чекає і пробує знову. Пауза тут без випадковості: 1000 мс, потім 2000 мс, потім 4000
мс, щоб вивід досліду був передбачуваним. Стор цін робить те саме з випадковою паузою, а тест практики прибирає
випадковість, передаючи йому функцію `random`, що завжди повертає 0.5.

Файл `spa/src/lab/f3-d13/live-readers.ts`:

```ts
// Лічильник читачів у залі наживо: одне WebSocket-з'єднання, стан з'єднання й перепідключення
// після обриву. Пауза перед спробою — 1000 мс × 2 у степені номера спроби, без випадковості,
// щоб дослід був передбачуваним. Стор цін із дня «Стор поза React і перепідключення» робить
// те саме з випадковою паузою.
export type Status = { kind: "connecting" } | { kind: "open" } | { kind: "reconnecting"; inMs: number };

export function createLiveReaders(url: string) {
  let status: Status = { kind: "connecting" };
  let readers = 0;
  let attempt = 0;
  const listeners = new Set<() => void>();
  const emit = () => listeners.forEach((listener) => listener());

  function connect() {
    status = { kind: "connecting" };
    emit();
    const socket = new WebSocket(url);
    socket.addEventListener("open", () => {
      attempt = 0;
      status = { kind: "open" };
      emit();
    });
    socket.addEventListener("message", (event) => {
      readers = Number(event.data);
      emit();
    });
    socket.addEventListener("close", () => {
      const inMs = 1000 * 2 ** attempt;
      attempt++;
      status = { kind: "reconnecting", inMs };
      emit();
      setTimeout(connect, inMs);
    });
  }

  connect();
  return {
    getStatus: () => status,
    getReaders: () => readers,
    subscribe(listener: () => void) {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
  };
}
```

## Підроблений WebSocket

Клас нижче має ті самі методи, які кличе стор, і три методи для тесту: `serverOpen`, `serverSend` і `serverDrop`.
Кожне створене з'єднання він запам'ятовує в `FakeWebSocket.created`, тож тест бачить, скільки разів стор пробував
з'єднатися. Обрив `serverDrop` надсилає подію `close` з кодом 1006: так браузер позначає з'єднання, яке обірвалося без
кадру закриття, наприклад коли зникла мережа. Практика дня 47 мала такий самий клас у файлі `fake-socket.ts`.

Файл `spa/src/lab/f3-d13/fake-socket.ts`:

```ts
// Підроблений клас WebSocket для тестів: запам'ятовує кожне з'єднання, а тест сам вирішує,
// коли сервер відкрив з'єднання, надіслав повідомлення чи обірвав його.
export class FakeWebSocket extends EventTarget {
  static created: FakeWebSocket[] = [];
  readonly url: string;

  constructor(url: string) {
    super();
    this.url = url;
    FakeWebSocket.created.push(this);
  }

  serverOpen() {
    this.dispatchEvent(new Event("open"));
  }

  serverSend(data: string) {
    this.dispatchEvent(new MessageEvent("message", { data }));
  }

  // Обрив без кадру закриття, як після вимкнення мережі: код 1006.
  serverDrop() {
    this.dispatchEvent(new CloseEvent("close", { code: 1006, wasClean: false }));
  }

  close() {}
}
```

Тест ставить цей клас замість глобального `WebSocket` викликом `vi.stubGlobal("WebSocket", FakeWebSocket)`, а після
тесту повертає справжній викликом `vi.unstubAllGlobals()`.

## Фальшиві таймери

Виклик `vi.useFakeTimers()` підміняє таймери. Довідка `vi.useFakeTimers` документації Vitest пише, що після нього
`setTimeout`, `setInterval`, їхні пари для скасування, `setImmediate` і `Date` працюють від фальшивого годинника. Час
на ньому не йде сам: тест прокручує його викликом `vi.advanceTimersByTime(мс)`, і всі таймери, чий час настав,
спрацьовують одразу, у тому самому рядку тесту. Документація налаштування `fakeTimers.toFake` уточнює для Vitest 5: за
замовчуванням фальшивим стає все, що є глобально, крім `nextTick` і `queueMicrotask`. Тобто й `performance.now()`.
Дослід нижче покаже, що це означає для заміру часу.

Після тесту фальшиві таймери вимикають. Сторінка `Using Fake Timers` документації Testing Library радить два кроки в
`afterEach`. Спершу виконати таймери, що ще чекають, бо інакше заплановане ніколи не виконається. Потім повернути
справжні таймери, щоб сторонній код, який біжить уже після тесту, не залишився на фальшивому годиннику. У Vitest це
`vi.runOnlyPendingTimers()` і `vi.useRealTimers()`.

## Дослід: обрив, пауза, нове з'єднання

Тест створює стор, відкриває з'єднання, надсилає «17 читачів», обриває з'єднання і прокручує фальшивий час: спершу на
999 мс, потім ще на 1 мс. Потім обриває друге з'єднання і прокручує 2000 мс. Справжній час тест міряє функцією
`performance.now`, збереженою до підміни, а фальшивий — тією, яку підмінив Vitest.

Файл `spa/src/lab/f3-d13/reconnect.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f3-d13/reconnect.test.ts --reporter=verbose --disable-console-intercept`:

```ts
// Перепідключення без справжньої мережі й без справжнього очікування: підроблений WebSocket
// і фальшиві таймери Vitest. Пауза 1000 і 2000 мс проходить за мить.
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { FakeWebSocket } from "./fake-socket";
import { createLiveReaders } from "./live-readers";

// Справжній годинник, збережений до підміни: фальшиві таймери Vitest 5 підміняють і performance.
const realNow = performance.now.bind(performance);

beforeEach(() => {
  FakeWebSocket.created = [];
  vi.stubGlobal("WebSocket", FakeWebSocket);
  vi.useFakeTimers();
});
afterEach(() => {
  vi.runOnlyPendingTimers();
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

test("обрив 1006, пауза, нове з'єднання", () => {
  const realStart = realNow();
  const fakeStart = performance.now();
  const live = createLiveReaders("wss://library.example/readers");
  const first = FakeWebSocket.created[0];
  first.serverOpen();
  first.serverSend("17");
  console.log("стан:", live.getStatus().kind, "| читачів:", live.getReaders());

  first.serverDrop();
  console.log("після обриву:", JSON.stringify(live.getStatus()), "| з'єднань:", FakeWebSocket.created.length);

  vi.advanceTimersByTime(999);
  console.log("через 999 мс фальшивого часу з'єднань:", FakeWebSocket.created.length);
  vi.advanceTimersByTime(1);
  console.log("через 1000 мс з'єднань:", FakeWebSocket.created.length, "| стан:", live.getStatus().kind);

  FakeWebSocket.created[1].serverDrop();
  console.log("другий обрив:", JSON.stringify(live.getStatus()));
  vi.advanceTimersByTime(2000);
  FakeWebSocket.created[2].serverOpen();
  console.log("після 2000 мс і відкриття:", live.getStatus().kind, "| з'єднань:", FakeWebSocket.created.length);
  expect(live.getStatus().kind).toBe("open");
  console.log(`performance.now() каже, що минуло ${Math.round(performance.now() - fakeStart)} мс; справжній годинник — ${Math.round(realNow() - realStart)} мс`);
});
```

```text
$ npx vitest run src/lab/f3-d13/reconnect.test.tsx --reporter=verbose --disable-console-intercept
стан: open | читачів: 17
після обриву: {"kind":"reconnecting","inMs":1000} | з'єднань: 1
через 999 мс фальшивого часу з'єднань: 1
через 1000 мс з'єднань: 2 | стан: connecting
другий обрив: {"kind":"reconnecting","inMs":2000}
після 2000 мс і відкриття: open | з'єднань: 3
performance.now() каже, що минуло 3000 мс; справжній годинник — 8 мс
 ✓ src/lab/f3-d13/reconnect.test.ts > обрив 1006, пауза, нове з'єднання
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Після обриву стор показав `reconnecting` з паузою 1000 мс, а нового з'єднання ще не було. Через 999 мс фальшивого часу
з'єднання так само одне: таймер ще не спрацював. Ще 1 мс, і стор створив друге з'єднання та перейшов у `connecting`.
Другий обрив дав паузу 2000 мс, бо номер спроби виріс, а після 2000 мс і відкриття третього з'єднання стор знову
`open`.

Останній рядок показує, навіщо все це. Підмінений `performance.now()` каже, що минуло 3000 мс: Vitest 5 підмінив і
його. Справжній годинник каже, що тест тривав кілька мілісекунд. Пауза в 3 секунди пройшла миттєво, і тест перевірив
точну межу: на 999 мс з'єднання ще немає, на 1000 мс воно є. Справжнім очікуванням такої точності не досягти.

## Те саме через MSW `ws`

План дня згадує другий шлях: обробник `ws` з MSW. Сторінка `WebSocket: Introduction` документації MSW 3 показує його:
`ws.link(адреса)` створює посилання, а слухач події `connection` отримує кожне з'єднання, яке відкриває код
застосунку. Об'єкт `client` у слухачі вміє надіслати повідомлення і закрити з'єднання. Довідка `ws` додає, що
`client.close` приймає навіть коди, яких не дозволяє звичайний `WebSocket.close`, тож обрив з кодом 1006 можна
відтворити. Сторінка `2.x → 3.x` пише, що в MSW 3 `ws` імпортують з `msw/ws`.

Дослід перевіряє, чи дружить це з фальшивими таймерами. Обробник рахує з'єднання, надсилає кількість читачів і перше
з'єднання обриває кодом 1006. Перший тест прокручує час синхронно, другий асинхронно.

Файл `spa/src/lab/f3-d13/reconnect-msw.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f3-d13/reconnect-msw.test.ts --reporter=verbose --disable-console-intercept`:

```ts
// Те саме перепідключення, але WebSocket перехоплює MSW: обробник ws.link відповідає замість
// сервера і обриває перше з'єднання кодом 1006. Фальшиві таймери прокручують паузу.
import { setupServer } from "msw/node";
import { ws } from "msw/ws";
import { afterAll, afterEach, beforeAll, expect, test, vi } from "vitest";
import { createLiveReaders } from "./live-readers";

const readers = ws.link("wss://library.example/readers");
let connections = 0;
const server = setupServer(
  readers.addEventListener("connection", ({ client }) => {
    connections++;
    client.send(String(10 + connections));
    if (connections === 1) client.close(1006, "мережа зникла");
  }),
);

beforeAll(() => server.listen());
afterEach(() => vi.useRealTimers());
afterAll(() => server.close());

test("синхронне vi.advanceTimersByTime", () => {
  connections = 0;
  vi.useFakeTimers();
  const live = createLiveReaders("wss://library.example/readers");
  vi.advanceTimersByTime(0);
  vi.advanceTimersByTime(1000);
  console.log("синхронно, через 1000 мс:", live.getStatus().kind, "| з'єднань, які побачив MSW:", connections);
});

test("асинхронне vi.advanceTimersByTimeAsync", async () => {
  connections = 0;
  vi.useFakeTimers();
  const live = createLiveReaders("wss://library.example/readers");
  const seen: string[] = [];
  live.subscribe(() => seen.push(live.getStatus().kind));

  await vi.advanceTimersByTimeAsync(0);
  console.log("після першого з'єднання:", JSON.stringify(live.getStatus()), "| з'єднань:", connections);
  await vi.advanceTimersByTimeAsync(1000);
  console.log("через 1000 мс:", live.getStatus().kind, "| читачів:", live.getReaders(), "| з'єднань:", connections);
  console.log("сповіщення стору по черзі:", seen.join(" → "));
  expect(live.getStatus().kind).toBe("open");
});
```

```text
$ npx vitest run src/lab/f3-d13/reconnect-msw.test.tsx --reporter=verbose --disable-console-intercept
синхронно, через 1000 мс: connecting | з'єднань, які побачив MSW: 0
після першого з'єднання: {"kind":"reconnecting","inMs":1000} | з'єднань: 1
через 1000 мс: open | читачів: 12 | з'єднань: 2
сповіщення стору по черзі: reconnecting → connecting → open → open
 ✓ src/lab/f3-d13/reconnect-msw.test.ts > синхронне vi.advanceTimersByTime
 ✓ src/lab/f3-d13/reconnect-msw.test.ts > асинхронне vi.advanceTimersByTimeAsync
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

Синхронне `vi.advanceTimersByTime` не дало MSW навіть побачити з'єднання: нуль з'єднань, стор так і лишився в
`connecting`. Як видно з досліду, MSW обробляє з'єднання асинхронно, через обіцянки, а синхронне прокручування виконує
лише таймери і не дає обіцянкам виконатися між ними. Асинхронне `vi.advanceTimersByTimeAsync` після кожного таймера
чекає, доки виконаються обіцянки, і з ним сценарій пройшов: обрив, пауза 1000 мс, друге з'єднання, `open`, 12 читачів.

Тож обидва шляхи працюють. Власний клас простіший і повністю синхронний: тест сам вирішує, коли що сталося. MSW `ws`
ближчий до мережі, бо стор говорить зі справжнім, хоч і перехопленим, `WebSocket`, але вимагає асинхронного
прокручування. Практика бере власний клас з дня 47.

## Пастка: фальшиві таймери і `findBy`

Фальшиві таймери підміняють таймери для всього коду в процесі, і для Testing Library теж. `findBy` чекає появи
елемента на тих самих `setTimeout` і `setInterval`: перевіряє кожні 50 мс і здається через 1000 мс. Під фальшивими
таймерами ці 50 мс і 1000 мс ніколи не настають, якщо їх не прокрутити.

Дослід показує це на нагадуванні про повернення книжки, яке з'являється через 5 секунд. Перший тест кличе `findByRole`
під фальшивими таймерами і, щоб не висіти вічно, сам припиняє чекати через 2 секунди справжнього часу. Другий
прокручує 5000 мс усередині `act` і шукає звичайним `getByRole`.

Файл `spa/src/lab/f3-d13/ReturnReminder.tsx`:

```tsx
// Нагадування про повернення книжки: з'являється через 5 секунд після показу.
import { useEffect, useState } from "react";

export function ReturnReminder() {
  const [visible, setVisible] = useState(false);
  useEffect(() => {
    const timer = setTimeout(() => setVisible(true), 5000);
    return () => clearTimeout(timer);
  }, []);
  return visible ? <p role="alert">Поверніть «Кобзар» до п'ятниці</p> : null;
}
```

Файл `spa/src/lab/f3-d13/timers-and-findby.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d13/timers-and-findby.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Фальшиві таймери разом із findBy: findBy чекає на таймерах, які теж стали фальшивими.
import { act, render, screen } from "@testing-library/react";
import { afterEach, test, vi } from "vitest";
import { ReturnReminder } from "./ReturnReminder";

// Справжній setTimeout, збережений до підміни, щоб дослід міг сам перестати чекати.
const realSetTimeout = globalThis.setTimeout;
afterEach(() => vi.useRealTimers());

test("findByRole під фальшивими таймерами", async () => {
  vi.useFakeTimers();
  render(<ReturnReminder />);
  const result = await Promise.race([
    screen.findByRole("alert").then(
      () => "findByRole знайшов нагадування",
      (error: Error) => "findByRole здався: " + error.message.split("\n")[0],
    ),
    new Promise<string>((resolve) => realSetTimeout(() => resolve("за 2000 мс справжнього часу findByRole не повернувся"), 2000)),
  ]);
  console.log(result);
});

test("прокрутити 5000 мс у act, потім getByRole", () => {
  vi.useFakeTimers();
  render(<ReturnReminder />);
  act(() => vi.advanceTimersByTime(5000));
  console.log("після 5000 мс фальшивого часу:", screen.getByRole("alert").textContent);
});
```

```text
$ npx vitest run src/lab/f3-d13/timers-and-findby.test.tsx --reporter=verbose --disable-console-intercept
за 2000 мс справжнього часу findByRole не повернувся
після 5000 мс фальшивого часу: Поверніть «Кобзар» до п'ятниці
 ✓ src/lab/f3-d13/timers-and-findby.test.tsx > findByRole під фальшивими таймерами
 ✓ src/lab/f3-d13/timers-and-findby.test.tsx > прокрутити 5000 мс у act, потім getByRole
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

`findByRole` не повернувся за дві секунди справжнього часу і не повернувся б ніколи: таймер нагадування не спрацює,
поки ніхто не прокрутить фальшивий час, а `findByRole` нічого не прокручує. Без нашого обмеження тест упав би лише
тоді, коли Vitest зупинив би його за своїм обмеженням часу, і повідомлення не підказало б причини.

Другий тест прокрутив 5000 мс і одразу знайшов нагадування. Прокручування загорнуто в `act`: таймер змінює стан
компонента, а цю зміну, як пояснила вчорашня лекція, React має застосувати до перевірки.

Звідси правило. Тести з мережею й `findBy` пишуть на справжніх таймерах, як тести каталогу. Фальшиві таймери вмикають
там, де треба пройти довгі паузи, як у тесті стора, і там прокручують час самі. Якщо в такому тесті є ще й дії
user-event, сторінка `user-event: Options` описує параметр `advanceTimers`: функцію, якою user-event прокручує
фальшивий час, коли сам робить паузи між діями.

## Як перевірити самому

Усі досліди запускаються з теки `spa`.

Команди для термінала, з теки `spa`:

```bash
npm install --save-dev msw
npx vitest run src/lab/f3-d13 --reporter=verbose --disable-console-intercept
npx tsc --noEmit -p tsconfig.app.json
npx eslint src/lab/f3-d13
```

Перша команда ставить MSW. Друга запускає всі досліди лекції; тест із трьома повторами йде близько 7 секунд, а тест із
`findBy` під фальшивими таймерами 2 секунди, і це очікувано. Третя перевіряє типи всього `spa/src`. Вона надрукує
помилку у файлі `src/lab/f3-d13/docs/quick-start/vitest.config.ts`: це дослівний приклад зі сторінки MSW `Quick
start`, і розбір читання пояснює, що з ним не так. Четверта запускає лінтер для теки дослідів.

## Типові хибні уявлення

**«Простіше підмінити `fetch` шпигуном».** Простіше лише до першого переписування запиту. Тест із шпигуном знає, як
код ходить у мережу, і падає, коли це змінилося, хоча екран працює.

**«Один `QueryClient` на файл тестів економить час».** Він передає кеш з тесту в тест і тримає повтори за
замовчуванням. Дослід показав і чужі дані в тесті помилки, і помилку, яка з'являється лише через 7 секунд.

**«MSW сам скаже, якщо обробника немає».** За замовчуванням лише попередить і пропустить запит у справжню мережу. Щоб
тест падав, потрібен `onUnhandledFrame: "error"`.

**«Код з `import { http } from 'msw'` просто застарів, але працює».** У MSW 3 його треба переписати на `msw/http`.

**«Фальшиві таймери пришвидшують усі тести».** Вони зупиняють час для всього коду, і `findBy` чекатиме вічно. Їх
вмикають лише там, де час прокручують самі.

**«Під фальшивими таймерами `performance.now()` показує справжній час».** У Vitest 5 він теж фальшивий; справжній час
дає функція, збережена до підміни.

## Як це проявиться далі

Наступний день, «Наскрізні тести», відкриє справжній браузер через Playwright на зібраному застосунку. Там мережа вже
справжня: запити йдуть до сервера, що віддає збірку. День «Доступність» повернеться до ролей `status` і `alert`, які
сьогодні були опорою тестів: він пояснить, як екранний читач оголошує їхні зміни. А MSW знадобиться і поза тестами:
сторінка `2.x → 3.x` описує плагін для Vite, який вмикає ті самі обробники в браузері під час розробки, коли справжній
сервер ще не готовий.

## Перевірте себе

**1. Що робить `server.use(...)` і чому після кожного тесту потрібен `server.resetHandlers()`?**

<details><summary>Відповідь</summary>

`server.use` ставить нові обробники перед початковими, і вони мають пріоритет. Підміна лишається, доки її не скинуть,
тож без `resetHandlers` відповідь з одного тесту отримав би наступний.

</details>

**2. Чим відповідь `new HttpResponse(null, { status: 500 })` відрізняється від `HttpResponse.error()`?**

<details><summary>Відповідь</summary>

Перша — справжня відповідь сервера з кодом 500: `fetch` повертає її, і код сам перевіряє `response.ok`. Друга — обрив
мережі: відповіді немає, `fetch` кидає помилку, у Node з текстом «fetch failed», у браузері «Failed to fetch».

</details>

**3. Навіщо в клієнті тесту `retry: false`?**

<details><summary>Відповідь</summary>

TanStack Query за замовчуванням повторює невдалий запит тричі з паузами 1000, 2000 і 4000 мс. Без `retry: false`
помилка з'являється приблизно через 7 секунд, і `findBy` за 1 секунду її не дочекається.

</details>

**4. Чому тест стора з фальшивими таймерами може перевірити, що на 999 мс з'єднання ще немає, а на 1000 мс уже є?**

<details><summary>Відповідь</summary>

Час на фальшивому годиннику рухається лише тоді, коли тест його прокручує, і таймери спрацьовують точно у свій момент.
Справжній час між двома рядками тесту не передбачити з точністю до мілісекунди.

</details>

**5. Обробник MSW `ws` обриває з'єднання, а стор лишається в `connecting`. Тест прокручує час
`vi.advanceTimersByTime`. Що змінити?**

<details><summary>Відповідь</summary>

Прокручувати асинхронно, `await vi.advanceTimersByTimeAsync(...)`. MSW обробляє з'єднання через обіцянки, а синхронне
прокручування не дає їм виконатися.

</details>

**6. Тест увімкнув `vi.useFakeTimers()` і чекає `await screen.findByText(...)`. Що станеться?**

<details><summary>Відповідь</summary>

Тест зависне: `findBy` перевіряє сторінку на тих самих таймерах, а вони фальшиві й не рухаються самі. Треба або
прокрутити час у `act` і шукати `getBy`, або писати такий тест на справжніх таймерах.

</details>

**7. Як називається в MSW 3 параметр, що вирішує, що робити із запитом без обробника, і яке значення ставлять у
тестах?**

<details><summary>Відповідь</summary>

`onUnhandledFrame`, у MSW 2 він звався `onUnhandledRequest`. У тестах ставлять `"error"`, щоб забутий обробник одразу
був помітний.

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| MSW | бібліотека, що перехоплює запити на рівні мережі й відповідає замість сервера |
| обробник запиту | пара: який запит перехопити і що на нього відповісти, наприклад `http.get(...)` |
| `setupServer` | функція з `msw/node`, що вмикає перехоплення в процесі Node |
| `server.use` | підміна відповіді на час тесту: нові обробники стають перед початковими |
| `HttpResponse.error()` | імітація обриву мережі: відповіді немає, `fetch` кидає помилку |
| `onUnhandledFrame` | що робити із запитом без обробника: попередити, зупинити або пропустити |
| кадр мережі | у MSW 3 спільна назва запиту HTTP і з'єднання WebSocket |
| `QueryClient` | об'єкт TanStack Query, що тримає кеш запитів |
| фальшиві таймери | заміна `setTimeout`, `Date` та інших на годинник, який тест прокручує сам |
| `vi.advanceTimersByTime` | прокручує фальшивий час і виконує таймери, чий час настав |
| `vi.advanceTimersByTimeAsync` | те саме, але між таймерами дає виконатися обіцянкам |
| `vi.stubGlobal` | підміняє глобальне значення, наприклад клас `WebSocket`, на час тесту |
| код 1006 | позначка з'єднання WebSocket, що обірвалося без кадру закриття |
| `createRoutesStub` | функція React Router, що показує маршрути з лоадерами в тесті |

## Що читати далі

- [Розбір читання до цього дня](../reading/f3-d13-reading.md): що саме написано на сторінках MSW `Quick start`,
  `Node.js`, `HttpResponse`, `HTTP: Error responses`, `Network behavior overrides` і `ws`, на сторінці `Testing`
  TanStack Query, у розділі `Testing` React Router, на сторінках Vitest про імітації й таймери та на сторінках Testing
  Library про асинхронні методи, з дослівним запуском прикладу зі сторінки MSW `Quick start`.

---

Лекцію написано для цього плану. Вона спирається на документацію MSW 3, TanStack Query 5, React Router 8, Vitest 5,
Testing Library і React 19 та на власні запуски, описані поруч із кожним результатом. Тексти переказано своїми
словами, а права на них належать їхнім авторам.
