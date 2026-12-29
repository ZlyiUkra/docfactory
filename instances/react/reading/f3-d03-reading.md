# Розбір читання. Фаза 3, день 3. Серверний стан: TanStack Query

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні шість сторінок документації TanStack Query для фреймворку React: `Overview`, `Quick Start`,
`Queries`, `Query Keys`, `Important Defaults` і `Devtools`. Переконайтеся, що в адресі сторінки стоїть
`framework/react`, бо та сама бібліотека має сторінки для Vue, Solid, Svelte, Angular, Preact і Lit, і приклади там
інші. Усі шість сторінок короткі: разом вони займають приблизно пів години читання.

Читайте в такому порядку: спершу лекцію, потім `Overview` і `Quick Start`, щоб побачити бібліотеку цілком, потім
`Queries` і `Query Keys`, бо без них не написати жодного запиту, потім `Important Defaults`, яка пояснює, чому
бібліотека ходить на сервер саме тоді, коли ходить, і наостанок `Devtools`.

Документація TanStack Query у примірнику `tanstack-query` доходить до версії 5.103.3, а ваш проєкт ставить 5.108.4.
Ми порівняли тексти шести сторінок у сховищі коду TanStack Query за мітками `@tanstack/react-query@5.103.3` і
`@tanstack/react-query@5.108.4`. Що змінилося, зібрано в розділі «Що змінилося між 5.103.3 і 5.108.4» наприкінці.
Коли питаєте сервер `tanstack-query-docs`, передавайте версію `5`. Сервер тримає сторінки всіх фреймворків, тому
додавайте до запиту назву розділу чи слова з нього. На запити «Query Basics useQuery unique key», «Query Keys array
keys with variables», «Important Defaults stale queries refetched», «ReactQueryDevtools Floating Mode initialIsOpen» і
«React Quick Start useQuery useMutation QueryClientProvider Todos» сервер першим знаходить саме сторінки для React.

Приклади на сторінках написано на TypeScript без типів, тобто так, ніби це JavaScript, а ваш проєкт написано на
TypeScript зі строгою перевіркою. Чотири приклади зі сторінок ми запустили у Vitest і показуємо поруч із ними, що вони
надрукували. Ці файли лежать у теці лабораторії лекції, `spa/src/lab/f3-d03/`, і їхні назви починаються з `docs-`.
Теку ви видалите на початку практики частини 4, а доти вона потрібна. Типів у прикладах немає, тому файли мають
закінчення `.jsx` чи `.js`, і TypeScript їх не перевіряє. Над кожним файлом стоїть команда, яка його запускає, а в
коментарі на початку файла сказано, що ми змінили порівняно зі сторінкою. Решта прикладів має позначку «Уривок»: вони
спираються на змінні чи функції, яких сторінка не показує. Твердження, біля яких стоять слова «наш запуск», перевірено
на TanStack Query 5.108.4 і React 19.3.1: частину у Vitest 5.1.0 із середовищем jsdom, тобто без справжнього браузера,
частину в `chrome-headless-shell` версії 158. Об'єкт наших запусків описано в лекції: домашня бібліотека з переліком
авторів і сторінкою автора. Код, який дав кожен результат, і справжній вивід стоять у лекції поруч із ним. Код
документації TanStack Query поширюється за ліцензією MIT, тому приклади наведено дослівно.

## `Overview`

**Де читати:** [tanstack.com/query/latest/docs/framework/react/overview](https://tanstack.com/query/latest/docs/framework/react/overview).

**Що це за текст.** Перша сторінка документації: що таке TanStack Query, яку задачу вона розв'язує і як виглядає
найпростіший приклад. Сторінку написано рекламним тоном, тому кілька речень про те, яка бібліотека чудова, можна
пропустити.

**Якщо часу мало,** прочитайте розділ `Motivation`: він пояснює слово «серверний стан», на якому стоїть увесь день.

### Вступ сторінки

Перший абзац каже, що бібліотеку раніше називали React Query, і що вона робить чотири речі з **серверним станом**:
отримує, кешує, синхронізує й оновлює. Слово **синхронізувати** тут означає підтримувати копію в браузері
відповідною тому, що лежить на сервері. Стару назву React Query ви ще зустрінете в статтях і в назві пакета для
Devtools.

### `Motivation`

Розділ починається з того, що більшість фреймворків не має готового способу отримувати й змінювати дані. Тому
розробники або будують власні обгортки, або поєднують стан компонентів з ефектами, тобто роблять те саме, що ви
робили у фазі 1, або кладуть дані з сервера в загальні бібліотеки стану.

Далі головна думка: загальні бібліотеки стану добре працюють із **клієнтським станом**, а з серверним погано, бо
серверний стан зовсім інший. Розділ перелічує чотири відмінності. Своїми словами: серверний стан лежить там, де ви не
керуєте; читається й змінюється лише асинхронно; ним володієте не лише ви, тому інші можуть змінити його без вашого
відома; і тому копія в застосунку може застаріти. Слова «out of date» на сторінці означають саме «застаріла копія».

Другий перелік називає задачі, що з'являються слідом:

| Що написано | Що це означає |
|-------------|---------------|
| Caching | зберігати відповіді, щоб показувати їх без нового запиту; автор жартома називає це найважчою задачею програмування |
| Deduping multiple requests for the same data into a single request | якщо кілька компонентів одночасно просять ті самі дані, піти на сервер один раз; лекція показує це в частині 2, розділ «Один запит на кількох читачів» |
| Updating "out of date" data in the background | оновлювати застарілі дані, поки людина бачить старі; лекція називає це фоновим запитом |
| Knowing when data is "out of date" | знати, коли дані застаріли; це робить `staleTime` |
| Reflecting updates to data as quickly as possible | швидко показувати зміни; про це дні 4 і 5 цієї фази |
| Performance optimizations like pagination and lazy loading data | сторінки й дозавантаження; сьогодні ви до них не доходите |
| Managing memory and garbage collection of server state | звільняти пам'ять від даних, які вже ніхто не показує; це робить `gcTime` |
| Memoizing query results with structural sharing | не створювати нових об'єктів, якщо дані не змінилися; про це розділ `Important Defaults` у частині 3 |

Наприкінці розділу обіцянки: менше коду, легше підтримувати, швидший для людини застосунок і менше трафіку. Наш
браузерний запуск дав цим обіцянкам числа: перелік авторів з ефектом з'являвся при поверненні через 575–580 мс, а з
`useQuery` через 6–7 мс.

### `Enough talk, show me some code already!`

Приклад отримує з API GitHub відомості про сховище коду TanStack Query і показує назву, опис і кількість зірок. Ми
запустили його без змін. У jsdom мережі немає, тому тест підміняє `fetch`, і на адресу API GitHub приходить вигаданий
опис сховища:

Файл `spa/src/lab/f3-d03/docs-overview.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d03/docs-overview.test.jsx --config src/lab/f3-d03/lab.config.ts --disable-console-intercept`:

```jsx
// Приклад зі сторінки Overview, розділ «Enough talk, show me some code already!», версія 5.108.4, без змін.
// У jsdom мережі немає, тому тест підміняє fetch: на адресу API GitHub приходить вигаданий опис сховища.
// Компонент App рендерить сам тест і друкує текст сторінки до відповіді й після неї.
import { render, screen } from '@testing-library/react';
import { test, vi } from 'vitest';
import {
  QueryClient,
  QueryClientProvider,
  useQuery,
} from '@tanstack/react-query'

globalThis.IS_REACT_ACT_ENVIRONMENT = true;

const queryClient = new QueryClient()

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Example />
    </QueryClientProvider>
  )
}

function Example() {
  const { isPending, error, data } = useQuery({
    queryKey: ['repoData'],
    queryFn: async () => {
      const response = await fetch(
        'https://api.github.com/repos/TanStack/query',
      )
      if (!response.ok) throw new Error('Failed to fetch repo data')
      return response.json()
    },
  })

  if (isPending) return 'Loading...'

  if (error) return 'An error has occurred: ' + error.message

  return (
    <div>
      <h1>{data.name}</h1>
      <p>{data.description}</p>
      <strong>👀 {data.subscribers_count}</strong>{' '}
      <strong>✨ {data.stargazers_count}</strong>{' '}
      <strong>🍴 {data.forks_count}</strong>
    </div>
  )
}

test('приклад зі сторінки Overview', async () => {
  // Вигадана відповідь API: справжні числа сховища тут не потрібні.
  vi.stubGlobal('fetch', async (url) => {
    console.log('запит:', url);
    return Response.json({ name: 'query', description: 'Опис сховища', subscribers_count: 1, stargazers_count: 2, forks_count: 3 });
  });
  const { container } = render(<App />);
  console.log('одразу:', container.textContent);
  await screen.findByRole('heading');
  console.log('після відповіді:', container.textContent);
});
```

```text
запит: https://api.github.com/repos/TanStack/query
одразу: Loading...
після відповіді: queryОпис сховища👀 1 ✨ 2 🍴 3
```

Поки відповіді немає, компонент показує `Loading...`. Коли функція запиту повернула JSON, на екрані з'явилися назва,
опис і три числа.

| Що в коді | Що це означає для вас |
|-----------|------------------------|
| `const queryClient = new QueryClient()` поза компонентом | клієнт із кешем створюють один раз, на рівні модуля; лекція робить так само в `main.tsx` |
| `<QueryClientProvider client={queryClient}>` | провайдер контексту, як у лекції «Контекст»; усі хуки всередині бачать цей клієнт |
| `queryKey: ['repoData']` | ключ запису кешу; тут сталий, бо запит ні від чого не залежить |
| `if (!response.ok) throw …` | функція запиту кидає помилку на неуспішний статус; без цього рядка відповідь 404 потрапила б у `data` |
| `return response.json()` | повертає проміс із розібраним JSON; `useQuery` дочекається його сам |
| `if (isPending) …`, `if (error) …` | спершу випадок «даних ще немає», потім «помилка», а далі дані точно є |

Рядок з `response.ok` з'явився в документації версії 5.108.4, а в 5.103.3, яку тримає сервер, його ще немає. Лекція
пояснює в частині 3, у розділі «Повтори після помилки», чому він важливий: без нього бібліотека не дізнається про
помилку й не повторить запит.

Без типів `data` у прикладі має тип `any`, тому звернення `data.name` проходить перевірку. У вашому проєкті функція
запиту має повертати тип, наприклад через `getJson<Author[]>` з лекції. Тоді TypeScript, як показав наш запуск
`tsc`, не дає звернутися до `data`, поки ви не перевірили `isPending` і `isError`.

### `You talked me into it, so what now?`

Розділ посилань: платний курс від авторів, покроковий посібник, довідник API і стаття «Why You Want React Query». Для
сьогоднішнього дня ці посилання не обов'язкові.

**Навіщо це у вашому проєкті.** Практика переводить екрани прокату з ефектів на `useQuery`. Розділ `Motivation`
пояснює, що саме ви отримуєте взамін стану й ефекту, а приклад показує мінімальну обв'язку: клієнт, провайдер і
перший запит.

## `Quick Start`

**Де читати:** [tanstack.com/query/latest/docs/framework/react/quick-start](https://tanstack.com/query/latest/docs/framework/react/quick-start).

**Що це за текст.** Один приклад, який показує три головні поняття бібліотеки: запити, мутації й інвалідацію. Сторінка
займає один екран і не має розділів.

**Якщо часу мало,** прочитайте приклад і зупиніться на рядку `useQuery`: мутації й інвалідація прийдуть у днях 4 і 5
цієї фази.

Ось приклад. Ми запустили його, змінивши лише шлях імпорту: модуля `../my-api` сторінка не показує, тому його
замінив вигаданий модуль `docs-my-api.js`, у якому справи лежать у пам'яті:

Файл `spa/src/lab/f3-d03/docs-my-api.js`:

```js
// Вигаданий модуль '../my-api' для прикладу зі сторінки Quick Start: справи лежать у пам'яті,
// а кожна функція відповідає через 50 мс і пише в консоль, що її викликали.
const todos = [{ id: 1, title: 'Buy milk' }];
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

export async function getTodos() {
  console.log('getTodos');
  await wait(50);
  return [...todos];
}

export async function postTodo(todo) {
  console.log('postTodo', todo.title);
  await wait(50);
  todos.push(todo);
  return todo;
}
```

Файл `spa/src/lab/f3-d03/docs-quick-start.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d03/docs-quick-start.test.jsx --config src/lab/f3-d03/lab.config.ts --disable-console-intercept`:

```jsx
// Приклад зі сторінки Quick Start, версія 5.108.4. Змінено лише шлях імпорту: замість '../my-api'
// стоїть вигаданий модуль './docs-my-api.js'. Перед прикладом додано рядок, який створює елемент #root
// у документі jsdom, а після нього тест, який натискає кнопку й друкує список справ.
import { act, fireEvent, screen } from '@testing-library/react'
import { test } from 'vitest'
import {
  useQuery,
  useMutation,
  useQueryClient,
  QueryClient,
  QueryClientProvider,
} from '@tanstack/react-query'
import { createRoot } from 'react-dom/client'
import { getTodos, postTodo } from './docs-my-api.js'

document.body.innerHTML = '<div id="root"></div>'

// Create a client
const queryClient = new QueryClient()

function App() {
  return (
    // Provide the client to your App
    <QueryClientProvider client={queryClient}>
      <Todos />
    </QueryClientProvider>
  )
}

function Todos() {
  // Access the client
  const queryClient = useQueryClient()

  // Queries
  const query = useQuery({ queryKey: ['todos'], queryFn: getTodos })

  // Mutations
  const mutation = useMutation({
    mutationFn: postTodo,
    onSuccess: () => {
      // Invalidate and refetch
      queryClient.invalidateQueries({ queryKey: ['todos'] })
    },
  })

  return (
    <div>
      <ul>
        {query.data?.map((todo) => (
          <li key={todo.id}>{todo.title}</li>
        ))}
      </ul>

      <button
        onClick={() => {
          mutation.mutate({
            id: Date.now(),
            title: 'Do Laundry',
          })
        }}
      >
        Add Todo
      </button>
    </div>
  )
}

createRoot(document.getElementById('root')).render(<App />)

const list = () => [...document.querySelectorAll('li')].map((li) => li.textContent).join(', ') || '(порожньо)'

test('приклад зі сторінки Quick Start', async () => {
  await act(() => new Promise((r) => setTimeout(r, 100)))
  console.log('список:', list())
  fireEvent.click(screen.getByRole('button', { name: 'Add Todo' }))
  await act(() => new Promise((r) => setTimeout(r, 200)))
  console.log('після Add Todo:', list())
})
```

```text
getTodos
список: Buy milk
postTodo Do Laundry
getTodos
після Add Todo: Buy milk, Do Laundry
```

Перший рядок показує, що `useQuery` викликав `getTodos`. Після натискання «Add Todo» мутація викликала `postTodo`, а
`invalidateQueries` в `onSuccess` змусила бібліотеку викликати `getTodos` ще раз, тому в списку з'явилася нова справа.

| Що в коді | Що це означає для вас |
|-----------|------------------------|
| коментар `Create a client` | «створіть клієнт» |
| коментар `Provide the client to your App` | «надайте клієнт застосунку», тобто покладіть його в провайдер |
| `useQueryClient()` | хук, що повертає клієнт із найближчого провайдера; потрібен, щоб викликати методи клієнта з компонента |
| `useQuery({ queryKey: ['todos'], queryFn: getTodos })` | запит переліку справ; `getTodos` є функцією, яка повертає проміс |
| `query.data?.map(…)` | оператор `?.` потрібен, бо поки даних немає, `data` дорівнює `undefined`; приклад не показує «Завантаження…», а просто малює порожній список |
| `useMutation`, `mutation.mutate(…)` | мутація, тобто запит, що змінює дані на сервері; це тема дня 5 цієї фази, сьогодні її не пишіть |
| `invalidateQueries({ queryKey: ['todos'] })` | позначити запис застарілим і перезапитати його; це тема днів 4 і 5 цієї фази |
| `createRoot(…).render(<App />)` | звичайний вхід застосунку React 19 |

Останній рядок у версії 5.108.4 оновили: у 5.103.3 там стояв старий виклик `render(<App />, …)` з React 17, який у
React 19 уже не існує. Якщо сервер покаже вам старий рядок, пишіть `createRoot`, як у вашому `main.tsx`.

Після прикладу сторінка каже, що ці три поняття становлять більшу частину бібліотеки, і наступні сторінки розбирають
кожне докладно.

**Навіщо це у вашому проєкті.** Приклад дає порядок обв'язки: клієнт на рівні модуля, провайдер навколо застосунку,
`useQuery` у компоненті. У практиці дня провайдер обгортає маршрутизатор, як у лекції, щоб усі сторінки бачили один
кеш.

## `Queries`

**Де читати:** [tanstack.com/query/latest/docs/framework/react/guides/queries](https://tanstack.com/query/latest/docs/framework/react/guides/queries).

**Що це за текст.** Перший посібник розділу Guides & Concepts. Він пояснює, що таке запит, що передати в `useQuery`
і як читати стан, який хук повертає. Тексти цієї сторінки у версіях 5.103.3 і 5.108.4 однакові.

**Якщо часу мало,** прочитайте `Query Basics` до кінця третього прикладу і розділ `Why two different states?`.

### `Query Basics`

Перше речення дає визначення: **запит** (query) є декларативною залежністю від асинхронного джерела даних,
прив'язаною до унікального ключа. Слово **декларативна** означає, що компонент описує, які дані йому потрібні, а коли
й як їх отримати, вирішує бібліотека. Так само JSX описує, що має бути на екрані, а React вирішує, як це намалювати.

Далі уточнення: запит можна робити будь-яким методом, що повертає проміс, навіть POST. Але якщо метод змінює дані на
сервері, сторінка радить мутації, тобто тему дня 5 цієї фази.

Щоб підписати компонент на запит, `useQuery` отримує щонайменше дві речі: **унікальний ключ** і функцію, яка повертає
проміс, що або дає дані, або кидає помилку. Ключ, каже сторінка, бібліотека використовує, щоб перезапитувати,
кешувати й ділити запит між частинами застосунку.

Потім сторінка перелічує три основні стани запиту:

| Що написано | Що це означає |
|-------------|---------------|
| `isPending` або `status === 'pending'` | даних ще немає |
| `isError` або `status === 'error'` | запит закінчився помилкою |
| `isSuccess` або `status === 'success'` | запит успішний, дані є |

І три додаткові поля: `error` з помилкою, `data` з даними й `isFetching`, яке дорівнює `true` щоразу, коли запит іде,
зокрема у фоні.

Третій приклад показує рекомендований порядок перевірок. Ми запустили компонент `Todos` без змін двічі: коли
вигаданий сервер відповідає переліком і коли він відповідає помилкою:

Файл `spa/src/lab/f3-d03/docs-queries.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d03/docs-queries.test.jsx --config src/lab/f3-d03/lab.config.ts --disable-console-intercept`:

```jsx
// Приклад зі сторінки Queries, третій розділ Query Basics: компонент Todos без змін.
// Додано вигадану функцію fetchTodoList, клієнт із провайдером і тест для двох випадків:
// сервер відповів переліком справ і сервер відповів помилкою.
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import { test } from 'vitest';

globalThis.IS_REACT_ACT_ENVIRONMENT = true;

let fail = false;
// Вигаданий запит: через 50 мс повертає дві справи або кидає помилку.
async function fetchTodoList() {
  await new Promise((r) => setTimeout(r, 50));
  if (fail) throw new Error('server is down');
  return [{ id: 1, title: 'Buy milk' }, { id: 2, title: 'Walk the dog' }];
}

function Todos() {
  const { isPending, isError, data, error } = useQuery({
    queryKey: ['todos'],
    queryFn: fetchTodoList,
  })

  if (isPending) {
    return <span>Loading...</span>
  }

  if (isError) {
    return <span>Error: {error.message}</span>
  }

  // We can assume by this point that `isSuccess === true`
  return (
    <ul>
      {data.map((todo) => (
        <li key={todo.id}>{todo.title}</li>
      ))}
    </ul>
  )
}

for (const failing of [false, true]) {
  test(failing ? 'сервер відповів помилкою' : 'сервер відповів переліком', async () => {
    fail = failing;
    // retry: false вимикає повтори, щоб помилка з'явилася одразу, а не через сім секунд.
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    const { container } = render(<QueryClientProvider client={client}><Todos /></QueryClientProvider>);
    console.log(`${failing ? 'помилка' : 'перелік'}, одразу:`, container.innerHTML);
    await screen.findByText(failing ? /Error/ : 'Walk the dog');
    console.log(`${failing ? 'помилка' : 'перелік'}, потім:`, container.innerHTML);
  });
}
```

```text
перелік, одразу: <span>Loading...</span>
перелік, потім: <ul><li>Buy milk</li><li>Walk the dog</li></ul>
помилка, одразу: <span>Loading...</span>
помилка, потім: <span>Error: server is down</span>
```

В обох випадках спершу стояв `Loading...`, бо даних ще не було. Потім компонент показав або перелік, або текст
помилки. Налаштування `retry: false` у тесті вимикає повтори, про які розповідає сторінка `Important Defaults` у
частині 3, інакше помилка з'явилася б лише через кілька секунд.

Коментар в останньому блоці каже: «тут уже можна вважати, що `isSuccess === true`». Речення під четвертим прикладом
додає, що TypeScript теж звужує тип `data`, якщо ви перевірили `pending` і `error`. Наш запуск `tsc` це підтвердив:
без перевірок звернення `data.length` дало помилку `'data' is possibly 'undefined'`, а з ними пройшло.

Четвертий приклад робить те саме через `status === 'pending'` і `status === 'error'`. Це справа смаку.

### `FetchStatus`

Розділ вводить друге поле стану, `fetchStatus`, з трьома значеннями:

| Що написано | Що це означає |
|-------------|---------------|
| `fetchStatus === 'fetching'` | функція запиту зараз працює |
| `fetchStatus === 'paused'` | запит хотів піти, але стоїть на паузі; посилання веде на посібник `Network Mode`, де пояснено, що бібліотека чекає на мережу |
| `fetchStatus === 'idle'` | запит нічого не робить |

### `Why two different states?`

Розділ пояснює, навіщо два поля. Фонові перезапити й логіка **stale-while-revalidate** роблять можливими будь-які
поєднання. Stale-while-revalidate є назвою підходу «показуй застаріле, поки перевіряєш», тобто віддавай збережені дані
одразу й водночас питай сервер про нові. Сторінка дає два приклади. Запит у стані `success` зазвичай `idle`, але
буває `fetching`, коли йде фоновий запит. Запит без даних зазвичай `pending` і `fetching`, але буває `paused`, коли
немає мережі.

Наприкінці правило, яке варто запам'ятати дослівно за змістом: `status` розповідає про `data`, тобто чи є дані, а
`fetchStatus` розповідає про `queryFn`, тобто чи працює функція. Наш браузерний запуск, вивід якого стоїть у частині 3
лекції, показав поєднання `success` і `fetching`: при поверненні на головну зі `staleTime` 0 перелік був на екрані за
7 мс, а поруч пів секунди стояв напис «оновлюю…», який показує `isFetching`.

### `Further Reading`

Посилання на статтю про інший спосіб перевіряти стани. Сьогодні не обов'язково.

**Навіщо це у вашому проєкті.** У практиці ви прибираєте з екранів прокату стан і ефект і пишете `useQuery`. Порядок
перевірок `isPending`, `isError`, а потім дані, дає екрану ті самі три стани, які у фазі 1 ви описували вручну, і
TypeScript перевіряє, що ви не забули жодного.

## `Query Keys`

**Де читати:** [tanstack.com/query/latest/docs/framework/react/guides/query-keys](https://tanstack.com/query/latest/docs/framework/react/guides/query-keys).

**Що це за текст.** Посібник про ключі запиту: якими вони бувають і як бібліотека їх порівнює. Тексти у версіях
5.103.3 і 5.108.4 однакові.

**Якщо часу мало,** прочитайте вступ і розділ `If your query function depends on a variable, include it in your query
key`.

### Вступ сторінки

Вступ каже головне: бібліотека кешує запити за ключами. Ключ мусить бути масивом на верхньому рівні. Він може бути
простим, як масив з одним рядком, або складним, з кількома рядками й вкладеними об'єктами. Дві вимоги: ключ можна
перетворити на рядок функцією `JSON.stringify`, і ключ **унікальний для даних запиту**, тобто різні дані мають різні
ключі.

### `Simple Query Keys`

Найпростіший ключ складається зі сталих значень. Сторінка радить його для загальних переліків і для даних без
ієрархії:

Уривок, окремо не запускається:

```tsx
// приклад зі сторінки Query Keys
// A list of todos
useQuery({ queryKey: ['todos'], ... })

// Something else, whatever!
useQuery({ queryKey: ['something', 'special'], ... })
```

Три крапки в прикладі заміняють решту налаштувань. Наш перелік авторів має такий ключ: `['authors']`.

### `Array Keys with variables`

Коли для опису даних потрібно більше, у масив додають змінні. Сторінка називає два випадки: ієрархічні чи вкладені
ресурси, де зазвичай додають номер запису, і запити з додатковими параметрами, де зазвичай додають об'єкт:

Уривок, окремо не запускається:

```tsx
// приклад зі сторінки Query Keys
// An individual todo
useQuery({ queryKey: ['todo', 5], ... })

// An individual todo in a "preview" format
useQuery({ queryKey: ['todo', 5, { preview: true }], ...})

// A list of todos that are "done"
useQuery({ queryKey: ['todos', { type: 'done' }], ... })
```

Слово **ресурс** тут означає річ, яку повертає API за своєю адресою: справу, автора, книжку. У лекції ключ
`['authors', authorId, 'books']` описує вкладений ресурс, тобто книжки конкретного автора.

### `Query Keys are hashed deterministically!`

**Хешувати** тут означає перетворювати ключ на рядок, за яким бібліотека шукає запис. **Детерміновано** означає, що
той самий ключ завжди дає той самий рядок. Сторінка показує, що порядок полів в об'єкті значення не має, і всі три
такі запити однакові:

Уривок, окремо не запускається:

```tsx
// приклад зі сторінки Query Keys
useQuery({ queryKey: ['todos', { status, page }], ... })
useQuery({ queryKey: ['todos', { page, status }], ...})
useQuery({ queryKey: ['todos', { page, status, other: undefined }], ... })
```

А порядок елементів масиву має значення, тому ці три запити різні:

Уривок, окремо не запускається:

```tsx
// приклад зі сторінки Query Keys
useQuery({ queryKey: ['todos', status, page], ... })
useQuery({ queryKey: ['todos', page, status], ...})
useQuery({ queryKey: ['todos', undefined, page, status], ...})
```

Ми передали всі шість ключів функції `hashKey`, якою бібліотека перетворює ключ на рядок:

Файл `spa/src/lab/f3-d03/docs-query-keys.test.js`, запуск з теки `spa`: `npx vitest run src/lab/f3-d03/docs-query-keys.test.js --config src/lab/f3-d03/lab.config.ts --disable-console-intercept`:

```js
// Ключі з розділу Query Keys are hashed deterministically! сторінки Query Keys.
// Замість useQuery тест передає ті самі ключі функції hashKey, якою бібліотека перетворює ключ на рядок.
// Значення status і page вигадані.
import { hashKey } from '@tanstack/react-query';
import { test } from 'vitest';

const status = 'done';
const page = 2;

test('однакові й різні ключі', () => {
  console.log('порядок полів в об\'єкті:');
  console.log(' ', hashKey(['todos', { status, page }]));
  console.log(' ', hashKey(['todos', { page, status }]));
  console.log(' ', hashKey(['todos', { page, status, other: undefined }]));
  console.log('порядок елементів масиву:');
  console.log(' ', hashKey(['todos', status, page]));
  console.log(' ', hashKey(['todos', page, status]));
  console.log(' ', hashKey(['todos', undefined, page, status]));
});
```

```text
порядок полів в об'єкті:
  ["todos",{"page":2,"status":"done"}]
  ["todos",{"page":2,"status":"done"}]
  ["todos",{"page":2,"status":"done"}]
порядок елементів масиву:
  ["todos","done",2]
  ["todos",2,"done"]
  ["todos",null,2,"done"]
```

Перші три ключі дали той самий рядок. Поле `other: undefined` зникло, а поля об'єкта стали за абеткою. Останні три
ключі дали різні рядки, а `undefined` усередині масиву перетворився на `null`, тому третій ключ відрізняється від
другого.

Наш запуск перевірив це функцією `hashKey`, якою бібліотека перетворює ключі. Ключі `['books', { page: 2, sort:
'title' }]` і `['books', { sort: 'title', page: 2 }]` дали однаковий рядок, а `['books', 2, 'title']` і
`['books', 'title', 2]` різні. Сторінка не каже ще одного, що ми побачили там само: рядок `'1'` і число `1` дають
різні ключі, `["authors","1"]` і `["authors",1]`. Хук `useParams` завжди повертає рядки, тому стежте, щоб в усіх
місцях ключ збирався однаково.

### `If your query function depends on a variable, include it in your query key`

Заголовок і є правилом: якщо функція запиту залежить від змінної, покладіть цю змінну в ключ. Ключ однозначно описує
дані, тому в ньому мусить бути кожна змінна, яка змінюється:

Уривок, окремо не запускається:

```tsx
// приклад зі сторінки Query Keys
function Todos({ todoId }) {
  const result = useQuery({
    queryKey: ['todos', todoId],
    queryFn: () => fetchTodoById(todoId),
  })
}
```

Після прикладу сторінка порівнює ключ із залежностями: ключ працює як залежності функції запиту. Коли змінна в ключі
змінюється, запит виконується знову сам, а кожне значення змінної отримує власний запис кешу. Слова «depending on
your `staleTime` settings» означають, що для значення, яке вже є в кеші й ще свіже, нового запиту не буде. Посилання
`exhaustive-deps` веде на правило додатка до ESLint `@tanstack/eslint-plugin-query`, яке перевіряє це автоматично,
так само як `react-hooks/exhaustive-deps` перевіряє залежності ефекту. У вашому проєкті цього додатка немає.

Наш запуск показав, що буває без цього правила. Сторінка з ключем `['books']`, функція запиту якої бере номер автора
з адреси, після переходу від автора 1 до автора 2 за секунду не зробила жодного запиту й показала книжки Лесі
Українки під заголовком «Автор 2».

### `Further reading`

Посилання на статтю «Effective React Query Keys» і пакет Query Key Factory для впорядкування ключів у великих
застосунках. Сьогодні не обов'язково, але стаття знадобиться завтра, коли ключ треба буде однаково зібрати в лоадері
й у компоненті.

**Навіщо це у вашому проєкті.** Сторінка речі прокату показує одну річ і її відгуки. Номер речі приходить з адреси,
тому він має стояти в ключах обох запитів, і ці ключі мають відрізнятися між собою.

## `Important Defaults`

**Де читати:** [tanstack.com/query/latest/docs/framework/react/guides/important-defaults](https://tanstack.com/query/latest/docs/framework/react/guides/important-defaults).

**Що це за текст.** Перелік налаштувань за замовчуванням, які, як попереджає вступ, часто дивують новачків. Сторінка
не має розділів, лише список пунктів із примітками. Це найважливіша сторінка дня: практика й перевірка будуються на
трьох її пунктах.

**Якщо часу мало,** прочитайте перші чотири пункти: про застарілі дані, про `staleTime`, про події, після яких
застарілі дані перезапитуються, і про неактивні запити.

Вступ називає налаштування **агресивними, але розумними** (aggressive but sane). Агресивні вони тому, що бібліотека
часто ходить на сервер. Розумні тому, що людина завжди бачить якомога свіжіші дані. Розберемо пункти по черзі.

### Дані застарілі одразу

Перший пункт: екземпляри запиту через `useQuery` за замовчуванням вважають збережені дані **застарілими** (stale).
Примітка під ним каже, що змінити це можна налаштуванням `staleTime` для всіх запитів або для одного, і що більший
`staleTime` означає рідші перезапити.

Налаштування для всіх запитів задають у клієнті, у полі `defaultOptions.queries`. Сторінка `Window Focus Refetching`
показує, як це записати: `new QueryClient({ defaultOptions: { queries: { … } } })`. Для одного запиту налаштування
пишуть прямо в `useQuery`, як у лекції.

### `staleTime` і свіжі дані

Другий пункт: запит зі `staleTime` вважається **свіжим** (fresh), поки `staleTime` не минув. Під ним три варіанти:

| Що написано | Що це означає |
|-------------|---------------|
| `staleTime` дорівнює, наприклад, `2 * 60 * 1000` | 2 хвилини дані беруться з кешу без жодних перезапитів, або доки запис не інвалідують вручну |
| `staleTime: Infinity` | не перезапитувати ніколи, доки запис не інвалідують вручну |
| `staleTime: 'static'` | не перезапитувати ніколи, навіть після ручної інвалідації |

**Інвалідувати** запис означає позначити його застарілим методом `invalidateQueries`, щоб бібліотека перезапитала
його. Це тема днів 4 і 5 цієї фази. Примітка під списком пояснює різницю між `Infinity` і `'static'`: `'static'`
суворіше, його не пробиває ні інвалідація, ні значення `"always"` у налаштуваннях перезапитів. `'static'` сторінка
радить для даних, які не змінюються, поки застосунок працює, а `Infinity` для даних, які ви хочете оновлювати вручну.

Час `staleTime` рахується від моменту, коли прийшли дані. Сторінка цього не пише прямо, а наш запуск показав: дані,
отримані о 10:00:00, при `staleTime` 30 секунд о 10:00:31 вже перезапитувалися, хоча людина пішла з екрана лише 21
секунду тому.

### Коли застарілі дані перезапитуються

Третій пункт перелічує три події, після яких застарілі запити перезапитуються у фоні:

| Що написано | Що це означає | Як вимкнути |
|-------------|---------------|-------------|
| New instances of the query mount | змонтувався новий компонент з `useQuery` для цього ключа, наприклад людина повернулася на екран | `refetchOnMount: false` |
| The window is refocused | сторінка знову стала видимою, наприклад людина повернулася на вкладку | `refetchOnWindowFocus: false` |
| The network is reconnected | мережа відновилася після обриву | `refetchOnReconnect: false` |

Примітка під пунктом радить спершу збільшувати `staleTime`, а не вимикати події. Наш браузерний запуск показав обидві
перші події. Зі `staleTime` 30 секунд повернення на екран через 10 секунд не дало запиту, а через 35 секунд дало
один. Повернення на вкладку через 5 секунд не дало запиту, а через 35 секунд дало один. Зі `staleTime` 0 кожне
повернення давало запит. Третю подію, відновлення мережі, ми не перевіряли.

Що саме означає «window is refocused», уточнює сусідня сторінка `Window Focus Refetching`: бібліотека слухає подію
`visibilitychange`, яку браузер подає, коли сторінка стає видимою чи схованою. У розділі `Troubleshooting` там є
попередження: прапорець «Emulate a focused page» на панелі Rendering інструментів розробника Chrome тримає сторінку
завжди видимою, і тоді повернення на вкладку нічого не перезапитує.

### `refetchInterval`

Четвертий пункт: запит можна перезапитувати за таймером налаштуванням `refetchInterval`, незалежно від `staleTime`.
Посилання веде на посібник `Polling`. Сьогодні не потрібно: живі дані ви отримуватимете в днях 6–8 цієї фази через
WebSocket.

### Неактивні запити й `gcTime`

П'ятий і шостий пункти разом. Запит, у якого не лишилося жодного активного `useQuery` чи іншого спостерігача, стає
**неактивним** (inactive) і лишається в кеші на випадок, якщо знадобиться знову. Неактивні запити видаляються через
**5 хвилин**. Примітка радить змінити це налаштуванням `gcTime`, значення за замовчуванням записано як
`5 * 60 * 1000` мілісекунд. **Збирання сміття** (garbage collection) означає саме це видалення даних, які вже ніхто
не використовує.

Наш запуск зі скороченим до 1 секунди `gcTime` показав обидва випадки: після пів секунди без спостерігачів компонент
одразу отримав дані з кешу, а після півтори секунди запису вже не було, і компонент почав зі стану `pending`. На
знімку панелі Devtools ми бачили в налаштуваннях запису `gcTime: 300000`, тобто ті самі 5 хвилин.

### Повтори після помилки

Сьомий пункт: невдалий запит бібліотека **мовчки повторює 3 рази** із затримкою, що експоненційно зростає, і лише
потім показує помилку. **Експоненційно** тут означає, що кожна наступна пауза вдвічі довша за попередню. Змінити
кількість і паузи можна налаштуваннями `retry` і `retryDelay`.

Наш запуск з API, що щоразу відповідає статусом 500, дав чотири спроби: на 20-й, 1120-й, 3230-й і 7330-й мілісекунді.
Паузи між ними 1, 2 і 4 секунди, а помилка з'явилася на екрані на 7,4 секунді. Поле `failureCount` за цей час зросло
від 0 до 4.

### Структурне спільне використання

Восьмий пункт найтехнічніший. Результати запиту за замовчуванням **структурно спільні** (structurally shared). Це
означає, що бібліотека порівнює нові дані зі старими, і якщо якась частина не змінилася, лишає старий об'єкт для цієї
частини. Тоді посилання на незмінені дані лишається тим самим, і `useMemo`, `useCallback` чи `memo` з лекції фази 2
«Мемоізація і React Compiler» не перераховують зайвого. Сторінка жартує, що в 99,9 % випадків про це можна не
думати.

Наш запуск перевірив це методами клієнта `fetchQuery`, який виконує запит і кладе результат у кеш, і
`getQueryData`, який читає дані з кешу так, як їх отримує компонент:

Файл `spa/src/lab/f3-d03/sharing.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d03/sharing.test.tsx --config src/lab/f3-d03/lab.config.ts --disable-console-intercept`:

```tsx
import { QueryClient } from '@tanstack/react-query'
import { test } from 'vitest'
import { getJson, type Author } from './api'
import { installFakeApi, server } from './fake-api'

test('структурне спільне використання', async () => {
  installFakeApi(10)
  const client = new QueryClient()
  const options = { queryKey: ['authors'], queryFn: () => getJson<Author[]>('/api/authors') }
  // Дані беремо з кешу: саме їх отримує компонент як data.
  const read = () => client.getQueryData<Author[]>(['authors'])!
  await client.fetchQuery(options)
  const first = read()
  await client.fetchQuery({ ...options, staleTime: 0 })
  const same = read()
  console.log('ті самі дані з сервера: той самий масив?', same === first)
  server.authors[1] = { ...server.authors[1], years: '1856–1916 (уточнено)' }
  await client.fetchQuery({ ...options, staleTime: 0 })
  const changed = read()
  console.log('змінено Франка: той самий масив?', changed === first,
    '| той самий об’єкт Лесі?', changed[0] === first[0], '| той самий об’єкт Франка?', changed[1] === first[1])
})
```

```text
ті самі дані з сервера: той самий масив? true
змінено Франка: той самий масив? false | той самий об’єкт Лесі? true | той самий об’єкт Франка? false
```

Сервер щоразу надсилав новий JSON, тобто нові об'єкти. Проте коли відповідь не змінилася, кеш лишив старий масив. А
коли змінився лише Франко, кеш створив новий масив і новий об'єкт Франка, але об'єкт Лесі лишив старим. Примітка під
пунктом каже, що це працює лише для значень, сумісних із JSON, і що для дуже великих відповідей функцію можна вимкнути
налаштуванням `structuralSharing`.

### `Further Reading`

Три статті одного з тих, хто підтримує бібліотеку: «Practical React Query», «React Query as a State Manager» і
«Thinking in React Query». Перша найкорисніша для сьогоднішнього дня.

**Навіщо це у вашому проєкті.** Крок практики «поставити `staleTime` 30 с для списку» і перевірка «повернення в межах
30 с дає нуль запитів, після 30 с один» спираються на перші три пункти сторінки. Пастка з копією `data` у `useState`,
яку показує частина 4, теж звідси: перезапит після повернення приносить нові дані в кеш, а копія їх не бачить.

## `Devtools`

**Де читати:** [tanstack.com/query/latest/docs/framework/react/devtools](https://tanstack.com/query/latest/docs/framework/react/devtools).

**Що це за текст.** Сторінка про панель для розробника: як її поставити, у яких двох режимах вона буває, що вміє і як
показати її в продакшні. Ця сторінка змінилася найбільше між 5.103.3 і 5.108.4: розбір іде за версією 5.108.4.

**Якщо часу мало,** прочитайте `Install and Import the Devtools` і `Floating Mode` без переліку параметрів.

### Вступ сторінки

Вступ радить тримати панель під рукою з першого дня роботи з бібліотекою. Далі три примітки. Перша каже, що для
Chrome, Firefox і Edge є окремі розширення браузера, які роблять те саме всередині інструментів розробника. Друга
каже, що для React Native є окрема програма для macOS. Третя примітка нагадує, що з версії 5 панель показує й
мутації.

### `Install and Import the Devtools`

Панель є окремим пакетом, і сторінка показує команди для npm, pnpm, yarn і bun. У вашому проєкті це
`npm install @tanstack/react-query-devtools@5.108.4`. Речення про Next.js 13 вас не стосується.

Головне речення розділу: за замовчуванням панель потрапляє в бандл лише тоді, коли `process.env.NODE_ENV` дорівнює
`'development'`, тому окремо прибирати її з продакшн-збірки не треба. Ми подивилися в код пакета: поза режимом
розробки `ReactQueryDevtools` є функцією, яка повертає `null`. У зібраному продакшн-файлі нашої бібліотеки слів,
характерних для панелі, не знайшлося. У Vitest змінна дорівнює `test`, тому в тестах панель теж нічого не рендерить.

### `Floating Mode`

**Плаваючий режим** означає, що панель живе поверх застосунку й відкривається кнопкою в куті екрана. Чи відкрита
панель, бібліотека запам'ятовує в `localStorage`. Сторінка радить ставити компонент якомога ближче до кореня:

Уривок, окремо не запускається:

```tsx
// приклад зі сторінки Devtools
import { ReactQueryDevtools } from '@tanstack/react-query-devtools'

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      {/* The rest of your application */}
      <ReactQueryDevtools initialIsOpen={false} />
    </QueryClientProvider>
  )
}
```

Коментар `The rest of your application` означає «решта вашого застосунку»: у вас на цьому місці стоїть
`<RouterProvider>`. Головне, щоб панель була всередині провайдера, бо вона бере клієнт із контексту.

### `Options` плаваючого режиму

| Параметр | Що робить |
|----------|-----------|
| `initialIsOpen` | `true`, якщо панель має бути відкрита з самого початку |
| `buttonPosition` | де стоїть кнопка з логотипом; за замовчуванням `bottom-right`, тобто правий нижній кут |
| `position` | з якого боку з'являється панель; за замовчуванням `bottom`, тобто знизу |
| `client` | інший клієнт замість того, що в контексті |
| `errorTypes` | заготовлені помилки, які можна ввімкнути для запиту з панелі |
| `styleNonce` | у 5.108.4 застарів і нічого не робить |
| `shadowDOMTarget` | тіньовий корінь, куди додати стилі панелі; потрібен лише в рідкісних випадках |
| `trustedTypesPolicy` | новий у 5.108.4; потрібен сторінкам із суворою політикою безпеки Trusted Types |
| `hideDisabledQueries` | ховати з панелі вимкнені запити |
| `theme` | світла, темна чи системна тема; у 5.108.4 за замовчуванням береться тема з меню налаштувань панелі |

Більшість цих параметрів вам сьогодні не знадобиться, крім `initialIsOpen`.

### `Embedded Mode`

**Вбудований режим** показує ту саму панель як звичайний компонент `ReactQueryDevtoolsPanel`, який ви ставите туди, де
хочете, і відкриваєте власною кнопкою. Приклад зберігає відкритість панелі в `useState`. Сьогодні вистачить
плаваючого режиму.

### `Filter queries and mutations`

Новий розділ у 5.108.4. Поле `Filter` над списком записів за замовчуванням шукає за ключем. Кнопка всередині поля
перемикає область пошуку: `Key` шукає за ключем, `Data` за даними запису, `All` за обома. На нашому знімку в полі
фільтра справді стояла позначка `Key`.

### `Search query and mutation data`

Теж новий розділ. Коли ви вибрали запис, у його `Data Explorer` є поле `Search data` для пошуку всередині даних:
назви полів і значення, без урахування регістру. Знайдене підсвічується, а гілки з ним розгортаються.

### `Devtools in production`

Розділ показує, як за бажанням вантажити панель і в продакшні: окремим імпортом `…/production` через `React.lazy`, а
відкривати функцією `window.toggleDevtools()` з консолі. Підрозділ `Modern bundlers` дає коротший шлях імпорту для
збирачів, які розуміють поле `exports` у `package.json`. Vite його розуміє. Сьогодні цього не потрібно.

### Що ви побачите в панелі

Сторінка не описує вигляду самої панелі, тому ось що ми побачили на знімках екрана застосунку в режимі розробки,
зроблених у Chrome без вікна. У вашому вікні розмір і тема можуть відрізнятися.

- Угорі назва, перемикач `Queries` і `Mutations` і лічильники станів `Fresh`, `Fetching`, `Paused`, `Stale` і
  `Inactive`.
- Під ними поле `Filter`, список `Sort by status` і кнопки, серед яких очищення кешу, імітація роботи без мережі,
  окреме вікно «картинка в картинці» і меню налаштувань. Підписи кнопок ми взяли з атрибутів `aria-label`.
- Далі рядок на кожен запис кешу: ліворуч число спостерігачів, поруч ключ.
- Клацання на рядок відкриває праворуч `Query Details` з ключем, станом, `Observers` і `Last Updated`, `Actions` з
  кнопками `Refetch`, `Invalidate`, `Reset`, `Remove`, `Trigger Loading`, `Trigger Error`, а також `Data Explorer` і
  `Query Explorer`.

Не натискайте кнопку окремого вікна, якщо не хочете: панель переїде туди й після оновлення сторінки там і лишиться,
бо бібліотека запам'ятовує й це.

**Навіщо це у вашому проєкті.** Крок практики «підключити Devtools» просить поставити `ReactQueryDevtools` у
провайдер. Панель покаже вам, як записи сторінки речі переходять між станами й скільки компонентів читають кожен.
Запускайте застосунок у режимі розробки, щоб її бачити, а запити рахуйте на продакшн-збірці.

## Що змінилося між 5.103.3 і 5.108.4

Сервер `tanstack-query-docs` знає документацію до 5.103.3, а ваш проєкт ставить 5.108.4. Ми порівняли шість сторінок
дня у сховищі коду за мітками двох версій і прочитали журнали змін пакетів `@tanstack/query-core`,
`@tanstack/react-query` і `@tanstack/react-query-devtools` за цей проміжок.

**Сторінки дня.**

- `Queries` і `Query Keys` не змінилися.
- `Overview`: приклад отримав перевірку `if (!response.ok) throw new Error(…)` у функції запиту.
- `Quick Start`: останній рядок прикладу тепер `createRoot(…).render(<App />)` замість старого `render(<App />, …)`.
- `Important Defaults`: змінився лише запис числа, `5 * 60 * 1000` замість `1000 * 60 * 5`.
- `Devtools`: `styleNonce` застарів і нічого не робить; `shadowDOMTarget` описано інакше; з'явилися параметри
  `trustedTypesPolicy` і `hideDisabledQueries`; тема за замовчуванням береться з меню налаштувань панелі; вбудована
  панель тепер заповнює висоту контейнера; додано розділи `Filter queries and mutations` і `Search query and mutation
  data`.

**Пакети.** За журналами змін нові версії не змінили поведінки, на якій стоїть сьогоднішній день: значення за
замовчуванням для `staleTime`, `gcTime`, `retry` і подій перезапиту ті самі. Більшість змін виправляє рідкісні випадки
з нескінченними запитами, мутаціями, `useQueries` і `select`, яких сьогодні немає. Біля теми дня стоять такі:

- 5.104.0: пакети збираються Vite 8, тим самим, що й ваш проєкт.
- 5.104.4: панель Devtools створюється один раз, а не на кожен рендер.
- 5.105.2: перед підпискою спостерігач спершу оновлює налаштування, тому дерево всередині `<Activity>`, ключ якого
  змінився, поки дерево було сховане, більше не вантажить старий ключ.
- 5.105.3: статичний запит без даних тепер може перезапитатися після скидання чи інвалідації.
- 5.106.0 і 5.107.0: у Devtools з'явилися пошук у даних, перемикач області фільтра, а великі списки записів
  відображаються швидше.
- 5.108.2: Devtools більше не додають елемент `<style>` у `<head>`, а стилі підключаються інакше; тому `styleNonce`
  застарів.
- 5.108.4: таймери збирання сміття очищаються, коли запис видалено з кешу.

## Запитання для перевірки

**1. Сторінка `Overview` перелічує, чим серверний стан відрізняється від клієнтського. Назвіть дві відмінності, через
які копія в браузері може застаріти.**

<details><summary>Відповідь</summary>

Серверний стан лежить там, де ви не керуєте, і ним володієте не лише ви: інші люди можуть змінити його без вашого
відома. Тому копія, отримана хвилину тому, вже може не відповідати серверу.

</details>

**2. За сторінкою `Queries`, що каже поле `status`, а що поле `fetchStatus`?**

<details><summary>Відповідь</summary>

`status` розповідає про `data`: чи є дані. `fetchStatus` розповідає про `queryFn`: чи працює функція запиту. Тому
можливе поєднання `success` і `fetching`, коли дані показано, а у фоні йде перевірка.

</details>

**3. Ключі `['todos', { page, status }]` і `['todos', { status, page }]` дають один запис кешу чи два? А
`['todos', page, status]` і `['todos', status, page]`?**

<details><summary>Відповідь</summary>

Перші два дають один запис, бо бібліотека впорядковує поля об'єкта перед перетворенням ключа на рядок. Другі два дають
два записи, бо в масиві порядок елементів зберігається.

</details>

**4. За сторінкою `Important Defaults`, після яких трьох подій застарілий запит перезапитується у фоні? Яка з них
спрацьовує, коли людина повертається на екран вашого застосунку?**

<details><summary>Відповідь</summary>

Коли монтується новий екземпляр запиту, коли вікно знову отримує фокус і коли відновлюється мережа. Повернення на
екран є першою подією: маршрутизатор знову рендерить компонент, і його `useQuery` створює нового спостерігача.

</details>

**5. Чим `staleTime: Infinity` відрізняється від `staleTime: 'static'`?**

<details><summary>Відповідь</summary>

Обидва не дають перезапитувати дані через застарілість. Але запис з `Infinity` можна інвалідувати вручну, і тоді він
перезапитається, а запис зі `'static'` не перезапитується навіть після інвалідації.

</details>

**6. Ви поставили `ReactQueryDevtools` у провайдер, зібрали застосунок і відкрили `vite preview`. Панелі немає.
Чому?**

<details><summary>Відповідь</summary>

Сторінка `Devtools` каже, що панель потрапляє в бандл лише в режимі розробки, коли `process.env.NODE_ENV` дорівнює
`'development'`. У продакшн-збірці компонент повертає `null`. Щоб побачити панель, запустіть `npx vite`.

</details>

**7. Сервер `tanstack-query-docs` показує приклад `Quick Start` з рядком
`render(<App />, document.getElementById('root'))`. Чи писати так у вашому проєкті?**

<details><summary>Відповідь</summary>

Ні. Сервер тримає документацію версії 5.103.3, де стояв старий виклик з React 17. У версії 5.108.4 приклад уже
використовує `createRoot(…).render(<App />)`, як ваш `main.tsx`, а в React 19 старого `render` немає.

</details>
