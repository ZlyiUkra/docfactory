# Лекція. Фаза 3, день 4. Лоадер плюс кеш

За два попередні дні ви навчилися двох способів отримувати дані сторінки. Лоадер маршруту, тобто функція, яку
маршрутизатор React Router викликає перед показом сторінки, запускає всі запити одразу, ще до рендеру. Проте лоадер
нічого не пам'ятає: кожне повернення на сторінку знову чекає на сервер. Кеш TanStack Query, тобто збережені в браузері
відповіді сервера, показує дані одразу при поверненні. Проте сам кеш починає запит лише тоді, коли компонент уже
з'явився на екрані, тому на першому відкритті дочірній екран чекає, поки відрендериться батьківський. Сьогодні ви
поєднаєте обидва способи: лоадер наповнюватиме кеш, а компонент читатиме дані з кешу. Читання займе близько 60 хвилин.

Числа й вивід у лекції отримано на React 19.3.1, React Router 8.5.3, TanStack Query 5.108.4 (пакет
`@tanstack/react-query`), Vite 8.3.6 і TypeScript 6.0.3. Досліди запускалися у Vitest 5.1.0 із середовищем jsdom
31.0.0, тобто в імітації документа браузера всередині Node, яка не малює й не ходить у мережу. Тому мережу в дослідах
замінює підмінена функція `fetch` з учорашньої лекції: вона відповідає через задану кількість мілісекунд і записує в
журнал старт і відповідь кожного запиту. Справжній браузер у лекції не запускався. Ті самі числа в Chrome ви отримаєте
в практиці дня, і там сказано, що показав наш запуск.

Документація TanStack Query у примірнику `tanstack-query` доходить до версії 5.103.3, а ваш проєкт ставить 5.108.4.
Для теми дня важлива одна зміна, яка сталася ще до 5.103.3. У версії 5.102.0 бібліотека додала метод
`queryClient.query` і позначила застарілими старі методи `fetchQuery`, `prefetchQuery` і `ensureQueryData`: вони ще
працюють, але у версії 6 їх приберуть. План дня і приклад `react/react-router` у документації примірника, тобто у версії 5.103.3,
показують `ensureQueryData`. У сховищі коду TanStack Query за міткою версії 5.108.4 цей приклад уже перейменовано на
`contacts-react-router`, переведено на React Router 8.5 і переписано через новий метод. Лекція вчить нового методу, а
що робити зі старою назвою, пояснює окремий розділ. Сервер
`tanstack-query-docs` питайте з версією `5`.

Практика дня продовжує прокат спорядження з двох попередніх днів. Щоб не показувати розв'язку, лекція бере інший
об'єкт: домашню бібліотеку, яку ви вже бачили. Сторінка автора показує його ім'я, а під ним перелік книжок. Ім'я й
книжки лежать на сервері за адресами `/api/authors/1` і `/api/authors/1/books`.

**Після лекції ви зможете пояснити:**

- чого бракує лоадеру без кешу і чого бракує кешу без лоадера;
- навіщо описувати запит один раз функцією з `queryOptions` і що ця функція дає TypeScript;
- як лоадер отримує клієнт запитів, якщо він не компонент і не може викликати хуків;
- що робить `queryClient.query` і чим відрізняється виклик зі `staleTime: 'static'` від виклику без нього;
- чому опис запиту все одно потребує власного `staleTime`, навіть коли лоадер його обходить;
- скільки запитів дає перше відкриття, повернення до `staleTime`, повернення після нього і кнопка оновлення;
- чому два різні ключі для тих самих даних дають два записи кешу й подвійний запит;
- які дані лоадер має чекати, а які може лише запустити;
- що роблять `invalidateQueries` і її поле `refetchType`;
- що стало з методом `ensureQueryData` і як переписати код, який його використовує.

## Два способи, і кожному чогось бракує

Нагадаємо, як поводилися обидва способи в практиці двох попередніх днів. Там сторінка речі прокату мала дві частини:
батьківський екран із назвою речі й дочірній екран із відгуками. Сервер відповідав через 500 мс, а Chrome імітував
повільну мобільну мережу набором Slow 4G.

**Лоадери без кешу.** Лекція «Лоадери й дії маршруту», розділ «Лоадер: дані до рендеру», показала, що маршрутизатор
викликає лоадери всіх маршрутів нової адреси одразу, ще до рендеру. Тому запит відгуків не чекає на запит речі:
обидва йдуть паралельно, і сторінка з'являється за час найповільнішого. У замірі вчорашньої практики перше відкриття
версії з лоадерами тривало 584 мс. Але лоадер повертає дані маршрутизатору, а маршрутизатор тримає їх лише для
поточної сторінки. Коли людина йде на головну й повертається, лоадер викликається знову, і людина знову чекає ті самі
584 мс.

**Кеш без лоадерів.** Лекція «Серверний стан: TanStack Query», розділ «Повернення на екран є новим монтуванням»,
показала, що при поверненні дані беруться з кешу одразу. У замірі вчорашньої практики сторінка з кешем після
повернення з'являлася через 2–7 мс після клацання. Але на першому відкритті хук `useQuery` починає запит лише тоді,
коли його компонент з'явився на екрані. Батьківський екран, поки чекає своїх даних, не показує `<Outlet />`, тому
дочірній компонент з'являється лише після відповіді про річ, і запит відгуків стартує пізніше. Це **водоспад**, тобто
черга з незалежних запитів, які даремно чекають один одного. У замірі перше відкриття версії з кешем тривало 1163 мс,
удвічі довше за версію з лоадерами.

Отже, лоадер добре починає, але нічого не пам'ятає, а кеш добре пам'ятає, але пізно починає. Поєднання цих способів
працює так. Лоадер не йде на сервер сам, а просить кеш: «дай мені ці дані; якщо їх немає, завантаж і поклади в кеш».
Маршрутизатор, як і раніше, викликає лоадери до рендеру, тому всі запити першого відкриття стартують разом. Компонент
читає дані з кешу тим самим `useQuery`, що й учора. Коли людина повертається, лоадер знаходить дані в кеші й нічого не
чекає. Посібник TanStack Query `Prefetching & Router Integration`, розділ `Router Integration`, пояснює цю ідею
так: для кожного маршруту ви заздалегідь кажете, які дані знадобляться його дереву компонентів, і починаєте їх
вантажити на рівні маршрутизатора. Так водоспади всередині дерева компонентів не виникають.

Щоб це запрацювало, лоадер і компонент мають називати ті самі дані тим самим ключем. Звідси перша частина сьогоднішньої
роботи: описати кожен запит один раз.

## Один опис запиту: `queryOptions`

У вчорашній лекції ключ і функцію запиту ви писали просто в компоненті. Тепер їх потребують два місця: лоадер і
компонент. Якщо написати ключ двічі, рано чи пізно ці два записи розійдуться, і далі в лекції видно, до чого це веде.
Тому ключ, функцію запиту і `staleTime` кладуть в одну функцію, яка отримує номер автора й повертає готовий опис
запиту. Таку функцію документація називає просто функцією опцій запиту, бо вона повертає об'єкт опцій для `useQuery`.

```ts
// src/library/queries.ts
// Опис запитів бібліотеки: ключ, функція запиту й staleTime в одному місці.
// Цими функціями користуються і лоадери, і компоненти, тому ключі в них завжди однакові.
import { queryOptions } from '@tanstack/react-query'
import { getJson, type Author, type Book } from './api'

// Скільки мілісекунд дані автора й переліку книжок вважаються свіжими.
export const STALE_MS = 30_000

// Запит одного автора за номером з адреси сторінки.
export function authorQuery(authorId: string) {
  return queryOptions({
    queryKey: ['authors', authorId],
    queryFn: ({ signal }) => getJson<Author>(`/api/authors/${authorId}`, signal),
    staleTime: STALE_MS,
  })
}

// Запит книжок автора. Ключ починається так само, як ключ автора, і має ще одне слово.
export function booksQuery(authorId: string) {
  return queryOptions({
    queryKey: ['authors', authorId, 'books'],
    queryFn: ({ signal }) => getJson<Book[]>(`/api/authors/${authorId}/books`, signal),
    staleTime: STALE_MS,
  })
}
```

Розберемо файл по рядках.

- Функція `getJson` і типи `Author` та `Book` прийшли з учорашнього файла `api.ts` без змін. `getJson` робить
  GET-запит, повертає розібраний JSON і кидає помилку, якщо сервер відповів статусом не з діапазону 200–299.
- Стала `STALE_MS` дорівнює 30 000 мілісекунд, тобто 30 секундам. Знак `_` у числі лише відділяє тисячі для читача.
  Це значення `staleTime`: скільки мілісекунд після приходу дані вважаються свіжими, тобто такими, які бібліотека
  показує з кешу й не перезапитує.
- Функція `authorQuery` отримує номер автора рядком, бо параметр адреси завжди є рядком, як пояснювала лекція
  «Маршрути». Вона повертає об'єкт із трьома полями: ключем, функцією запиту й `staleTime`.
- Ключ `['authors', authorId]` містить номер автора, бо від нього залежить функція запиту. Так вимагає правило з
  учорашньої лекції, розділ «Кеш за ключем»: кожна змінна, від якої залежить запит, стоїть у ключі.
- Функція запиту отримує від бібліотеки об'єкт, у якому є сигнал скасування `signal`, і передає його в `getJson`. Тоді
  бібліотека може зупинити запит, якщо він більше нікому не потрібен.
- Ключ книжок `['authors', authorId, 'books']` починається тими самими двома елементами, що й ключ автора. Наприкінці
  лекції ця подібність знадобиться: одна команда зможе позначити застарілими обидва записи.

Що робить сама функція `queryOptions`? Посібник `Query Options` каже, що під час виконання вона просто повертає те, що
отримала. Вся її користь у типах. Вона перевіряє, що поля об'єкта справді є опціями запиту, і позначає ключ типом
даних, які повертає функція запиту. Довідник функції `queryOptions` показує це так: якщо взяти поле `queryKey` з
результату й передати в `queryClient.getQueryData`, TypeScript знає, якого типу дані лежать у записі.

Перевіримо це на нашому описі. `getQueryData` — метод клієнта запитів, який просто читає запис кешу за ключем і
повертає його дані або `undefined`, якщо запису немає.

```ts
// src/library/tscheck/types4.ts
// Що знає TypeScript про дані в кеші, коли ключ узято з queryOptions.
import { QueryClient } from '@tanstack/react-query'
import { authorQuery } from '../queries'

const queryClient = new QueryClient()

// Ключ із опису запиту несе тип даних: TypeScript знає, що тут Author або undefined.
const author = queryClient.getQueryData(authorQuery('1').queryKey)
console.log(author?.name)

// Помилка навмисна: в об'єкта Author немає поля title, воно є лише в книжки.
console.log(author?.title)
```

```text
$ npx tsc --noEmit --pretty false -p tsconfig.lab4.json
src/library/tscheck/types4.ts(12,21): error TS2339: Property 'title' does not exist on type 'Author'.
```

Звернення до `author?.name` пройшло перевірку, а `author?.title` дало помилку: TypeScript знає, що в записі автора
лежить `Author`, хоча ми ніде не писали цього типу біля `getQueryData`. Без `queryOptions` метод повернув би
`unknown`, тобто тип, з яким TypeScript не дозволяє звертатися до жодних полів, поки ви самі не скажете, що там лежить.
Сьогодні `getQueryData` вам не знадобиться, а в дні 5, про мутації й оптимістичні оновлення, ви будете читати й
змінювати записи кешу саме так.

Головна користь функцій опису для сьогоднішнього дня інша: лоадер і компонент беруть ключ з одного місця, тому ключі
не можуть розійтися.

## Лоадер, який просить кеш

Лоадер має звернутися до кешу, а кеш живе в клієнті запитів `QueryClient`. Учора компонент отримував клієнт через
провайдер `QueryClientProvider` і хук `useQueryClient`. Але лоадер не є компонентом: маршрутизатор викликає його як
звичайну функцію, поза рендером. Лекція «Події й стан» у фазі 1, розділ «`useState`: дві роботи в одному виклику», пояснювала
правило: хук викликають лише на верхньому рівні компонента або власного хука. Тому лоадер отримує клієнт інакше: ззовні, параметром.

Приклад `react/react-router` зі сховища TanStack Query робить це функцією, яка отримує клієнт і повертає лоадер. Так
само зробимо й ми:

```ts
// src/library/loaders.ts
// Лоадер сторінки автора. Він не ходить у мережу сам, а просить кеш.
import type { QueryClient } from '@tanstack/react-query'
import type { LoaderFunctionArgs } from 'react-router'
import { authorQuery, booksQuery } from './queries'

// Лоадер не може викликати хук useQueryClient, бо він не компонент.
// Тому клієнт запитів приходить ззовні, а функція повертає сам лоадер.
export function authorLoader(queryClient: QueryClient) {
  return async ({ params }: LoaderFunctionArgs) => {
    const authorId = params.authorId!
    // staleTime: 'static' означає: якщо запис уже є в кеші, повернути його одразу, хоч би який він старий.
    await Promise.all([
      queryClient.query({ ...authorQuery(authorId), staleTime: 'static' }),
      queryClient.query({ ...booksQuery(authorId), staleTime: 'static' }),
    ])
    return null
  }
}
```

Розберемо, що тут відбувається.

**Функція, що повертає лоадер.** `authorLoader` не є лоадером. Це функція, яка отримує клієнт запитів і повертає
лоадер, тобто стрілкову функцію `async ({ params }) => { … }`. Повернена функція пам'ятає змінну `queryClient` зі
свого оточення: це замикання, яке пояснювала лекція «Функції та замикання» у фазі 0. Маршрутизатор отримає саме повернену функцію
і викликатиме її, як звичайний лоадер, з об'єктом аргументів, у якому є параметри адреси `params`.

**Знак оклику після `params.authorId`.** Параметр `authorId` має тип `string | undefined`, бо TypeScript не знає, що
цей лоадер стоїть на маршруті з `:authorId` у шаблоні. Знак `!` каже TypeScript: «тут точно не `undefined`». Під час
виконання він нічого не перевіряє. Тут це безпечно, бо маршрут без цього параметра не дійде до лоадера.

**`queryClient.query`.** Це метод клієнта, який повертає проміс із даними запису. Довідник методу в типах пакета
описує його поведінку так. Якщо запис уже є в кеші і його дані не застарілі за переданим `staleTime`, метод
повертає дані з кешу без запиту. Інакше він викликає функцію запиту, кладе відповідь у кеш і повертає її. Якщо запит
закінчився помилкою, проміс відхиляється з цією помилкою. На відміну від `useQuery`, цей метод за замовчуванням не
повторює невдалий запит: довідник пояснює, що тут немає компонента, який міг би спробувати ще раз під час наступного
рендеру.

**`staleTime: 'static'`.** Ми передаємо в `query` усі поля опису запиту, а потім перезаписуємо одне з них. Запис
`{ ...authorQuery(authorId), staleTime: 'static' }` створює новий об'єкт: оператор розгортання `...` копіює в нього
всі поля опису, а поле `staleTime`, написане після нього, заміняє скопійоване значення 30 000. Значення `'static'`
каже: дані в кеші ніколи не застарівають для цього виклику. Отже, якщо запис уже є, `query` поверне його одразу, без
запиту, навіть якщо дані прийшли годину тому. Якщо запису немає, `query` завантажить його. Саме цю поведінку раніше
давав метод `ensureQueryData`, і довідник прямо називає заміну: `queryClient.query({ ...options, staleTime: 'static'
})`.

Навіщо лоадеру повертати старі дані без перевірки? Бо перевірку на свіжість зробить компонент. Коли сторінка
з'явиться, `useQuery` в компоненті порівняє вік даних зі своїм `staleTime`, 30 секундами, і, якщо дані застарілі,
запустить фоновий запит, як учора. Лоадер же не затримує переходу: людина одразу бачить сторінку з тим, що є в кеші.
Далі в лекції є дослід, що показує різницю.

**`Promise.all`.** Лоадер запускає обидва запити одразу і чекає, поки виконаються обидва. Лекція «Асинхронність» у
фазі 0 пояснювала, що запит іде в мережу в мить виклику функції, а `Promise.all` лише чекає на вже запущені проміси.
Тут обидва виклики `query` стоять у масиві, тож обидва стартують до того, як `Promise.all` почне чекати.

**`return null`.** Лоадер нічого не повертає маршрутизатору, бо компонент візьме дані не з `useLoaderData`, а з кешу.
Маршрутизатору важливо лише, що лоадер закінчився: тоді можна рендерити сторінку.

### Маршрути і клієнт в одному місці

Тепер лоадер потребує клієнта, а маршрутизатор потребує лоадера. Тому клієнт треба створити раніше, ніж дерево
маршрутів, і передати в лоадер. Учора файл маршрутів експортував готовий масив `routes`. Сьогодні він експортує
функцію, яка отримує клієнт і будує масив:

```tsx
// src/library/routes4.tsx
import type { QueryClient } from '@tanstack/react-query'
import type { RouteObject } from 'react-router'
import { authorLoader } from './loaders'
import { AuthorPage4, Layout4 } from './pages4'

// Дерево маршрутів будують для конкретного клієнта запитів, бо лоадер сторінки автора звертається до його кешу.
export function createRoutes(queryClient: QueryClient): RouteObject[] {
  return [
    {
      path: '/',
      Component: Layout4,
      children: [
        { index: true, element: <p>Головна сторінка</p> },
        { path: 'authors/:authorId', loader: authorLoader(queryClient), Component: AuthorPage4 },
      ],
    },
  ]
}
```

```tsx
// src/library/main4.tsx
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { createBrowserRouter } from 'react-router'
import { RouterProvider } from 'react-router/dom'
import { createRoutes } from './routes4'

// Спершу клієнт, потім маршрутизатор: лоадерам потрібен той самий клієнт, що й компонентам.
const queryClient = new QueryClient()
const router = createBrowserRouter(createRoutes(queryClient))

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  </StrictMode>,
)
```

Обидва об'єкти, клієнт і маршрутизатор, створено один раз на верхньому рівні модуля, як учора й позавчора. Важливо,
що лоадер і провайдер отримують **той самий** клієнт. Якби лоадер наповнював кеш одного клієнта, а провайдер давав
компонентам інший, компонент не знайшов би в своєму кеші того, що приніс лоадер, і пішов би на сервер удруге.

## Компонент читає той самий запис

Компонент сторінки автора майже такий самий, як учора. Він бере номер автора з адреси й читає обидва записи хуком
`useQuery`, але опції запиту бере з тих самих функцій опису:

```tsx
// src/library/pages4.tsx
// Сторінка автора, яка читає ті самі записи кешу, що їх наповнив лоадер.
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { NavLink, Outlet, useParams } from 'react-router'
import { authorQuery, booksQuery } from './queries'

export function Layout4() {
  return (
    <>
      <nav>
        <NavLink to="/" end>Головна</NavLink> <NavLink to="/authors/1">Леся Українка</NavLink>
      </nav>
      <main>
        <Outlet />
      </main>
    </>
  )
}

export function AuthorPage4() {
  const { authorId } = useParams()
  const queryClient = useQueryClient()
  const author = useQuery(authorQuery(authorId!))
  const books = useQuery(booksQuery(authorId!))
  if (author.isPending || books.isPending) return <p>Завантаження…</p>
  if (author.isError || books.isError) return <p role="alert">Не вдалося завантажити</p>
  return (
    <article>
      <h1>{author.data.name}</h1>
      <ul className="books">
        {books.data.map((b) => (
          <li key={b.id}>{b.title}</li>
        ))}
      </ul>
      {/* Кнопка позначає обидва записи автора застарілими: ключ ['authors', '1'] є початком обох ключів. */}
      <button onClick={() => queryClient.invalidateQueries({ queryKey: authorQuery(authorId!).queryKey })}>
        Оновити з сервера
      </button>
    </article>
  )
}
```

Що тут нового порівняно з учорашнім днем:

- `useQuery(authorQuery(authorId!))` отримує готовий об'єкт опцій. Ключ, функція запиту й `staleTime` у компонента
  тепер точно такі самі, як у лоадера, бо обидва взяли їх з однієї функції.
- Гілка `isPending` лишилася, хоча на практиці її не видно: маршрутизатор рендерить сторінку лише після лоадера, а
  лоадер дочекався обох записів. Ця гілка потрібна TypeScript. Тип результату `useQuery` каже, що `data` може бути
  `undefined`, поки `isPending` дорівнює `true`, і лише після перевірки дозволяє писати `author.data.name` без знака
  питання.
- Хук `useQueryClient` повертає той самий клієнт, який передав провайдер. Компонентові він потрібен для кнопки «Оновити
  з сервера», про яку розповідає останній великий розділ лекції.

Приклад `react/react-router` зі сховища TanStack Query замість `useQuery` бере хук `useSuspenseQuery`. Його `data`
ніколи не буває `undefined`: якщо даних немає, хук не повертає результату, а змушує React показати найближчу межу
`<Suspense>`, яку пояснювала лекція «`<Suspense>` і межі помилок» у фазі 2. З лоадером дані майже завжди вже є, тому
межа майже ніколи не з'являється, і гілка `isPending` стає непотрібною. У практиці дня лишається `useQuery`, бо він
знайомий і не вимагає межі `<Suspense>` на сторінці.

## Перше відкриття, повернення й оновлення

Тепер перевіримо, скільки запитів дає ця зв'язка. Дослід нижче будує маршрутизатор у пам'яті `createMemoryRouter`, як
у лекції «Маршрути», з тими самими лоадером і сторінкою автора. Підмінений `fetch` відповідає через 500 мс. Тест
чотири рази робить одне й те саме: переходить на головну, пересуває годинник `Date` функцією `vi.setSystemTime`,
клацає посилання на автора, через 50 мс записує, що на екрані, і чекає ще секунду. Годинник пересуваємо тому, що
бібліотека рахує вік даних за `Date.now()`, як пояснювала вчорашня лекція, а чекати 31 секунду в тесті не хочеться.
Наприкінці тест клацає кнопку «Оновити з сервера».

```tsx
// src/library/lab/flow.test.tsx
// @vitest-environment jsdom
// Лоадер плюс кеш: скільки запитів дає перше відкриття, повернення до і після staleTime та кнопка «Оновити з сервера».
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { afterEach, test, vi } from 'vitest'
import { authorLoader } from '../loaders'
import { AuthorPage4, Layout4 } from '../pages4'
import { installFakeApi, log, now, resetClock } from './fake-api'

const wait = (ms: number) => act(() => new Promise((r) => setTimeout(r, ms)))
const T0 = new Date('2026-12-04T10:00:00').getTime()
afterEach(() => vi.useRealTimers())

test('лоадер плюс кеш', async () => {
  installFakeApi(500)
  vi.setSystemTime(T0)
  const queryClient = new QueryClient()
  const router = createMemoryRouter(
    [{ path: '/', Component: Layout4, children: [
      { index: true, element: <p>Головна сторінка</p> },
      { path: 'authors/:authorId', loader: authorLoader(queryClient), Component: AuthorPage4 },
    ] }],
    { initialEntries: ['/'] },
  )
  render(<QueryClientProvider client={queryClient}><RouterProvider router={router} /></QueryClientProvider>)
  const main = () => document.querySelector('main')!.textContent
  const visit = async (label: string, atSec: number) => {
    fireEvent.click(screen.getByRole('link', { name: 'Головна' }))
    await screen.findByText('Головна сторінка')
    vi.setSystemTime(T0 + atSec * 1000)
    resetClock()
    fireEvent.click(screen.getByRole('link', { name: 'Леся Українка' }))
    await wait(50)
    log.push(`${now()} мс: на екрані «${main()}»`)
    await wait(1000)
    console.log(`${label}:\n` + log.map((l) => '  ' + l).join('\n'))
  }
  await visit('перше відкриття о 10:00:00', 0)
  await visit('повернення о 10:00:10', 10)
  await visit('повернення о 10:00:31', 31)
  resetClock()
  fireEvent.click(screen.getByRole('button', { name: 'Оновити з сервера' }))
  await wait(1000)
  console.log('кнопка «Оновити з сервера»:\n' + log.map((l) => '  ' + l).join('\n'))
})
```

```text
$ npx vitest run src/library/lab/flow.test.tsx --reporter=verbose --disable-console-intercept
перше відкриття о 10:00:00:
  10 мс: старт /api/authors/1
  10 мс: старт /api/authors/1/books
  60 мс: на екрані «Головна сторінка»
  510 мс: відповідь /api/authors/1
  510 мс: відповідь /api/authors/1/books
повернення о 10:00:10:
  60 мс: на екрані «Леся УкраїнкаЛісова пісняКамінний господарОновити з сервера»
повернення о 10:00:31:
  60 мс: старт /api/authors/1
  60 мс: старт /api/authors/1/books
  60 мс: на екрані «Леся УкраїнкаЛісова пісняКамінний господарОновити з сервера»
  560 мс: відповідь /api/authors/1
  560 мс: відповідь /api/authors/1/books
кнопка «Оновити з сервера»:
  10 мс: старт /api/authors/1
  10 мс: старт /api/authors/1/books
  510 мс: відповідь /api/authors/1
  510 мс: відповідь /api/authors/1/books
 ✓ src/library/lab/flow.test.tsx > лоадер плюс кеш
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Пройдемо журнал по кроках.

**Перше відкриття о 10:00:00.** Клацання почало перехід, тобто зміну адреси через маршрутизатор. Маршрутизатор
викликав лоадер, а лоадер двічі викликав `query`. Обох записів у кеші ще не було, тому обидва запити стартували
разом, на 10-й мілісекунді. Через 50 мс на екрані досі головна сторінка: маршрутизатор не рендерить нової сторінки,
поки лоадер не закінчився, як пояснювала лекція «Лоадери й дії маршруту», розділ «Що бачить людина, поки лоадери
працюють». На 510-й мілісекунді прийшли обидві відповіді, лоадер закінчився, і сторінка автора з'явилася вже з даними.
Компонент, з'явившись, знайшов у кеші свіжі дані, бо їм лише кілька мілісекунд, а `staleTime` 30 секунд. Тому
компонент нового запиту не зробив. Отже, перше відкриття дало рівно один запит на кожен запис, і обидва запити йшли
паралельно, без водоспаду.

**Повернення о 10:00:10.** Журнал не має жодного запиту. Лоадер викликав `query` зі `staleTime: 'static'`, знайшов
обидва записи в кеші й одразу їх повернув. Маршрутизатор відрендерив сторінку, і вже через 60 мс після клацання на
екрані були ім'я й книжки. Компонент знайшов у кеші дані віком 10 секунд, менше за 30, тобто свіжі, і теж нічого не
запитав.

**Повернення о 10:00:31.** Сторінка знову з'явилася через 60 мс: лоадер, як і раніше, віддав старі дані без
очікування. Але тепер даним 31 секунда, більше за 30, тому вони застарілі. Компонент, з'явившись на екрані, створив
нових спостерігачів записів, тобто нові підписки на них. Спостерігач, як пояснювала вчорашня лекція, перевіряє вік
даних і для застарілих запускає фоновий запит. Тому на 60-й мілісекунді стартували два запити, а на екрані в цей час
уже були дані. Через 500 мс відповіді лягли в кеш, і, якби сервер повернув щось нове, сторінка оновилася б сама.

**Кнопка «Оновити з сервера».** Обидва записи пішли на сервер одразу після клацання, хоча дані були свіжі: їм лише
секунда. Як це працює, пояснює розділ про `invalidateQueries` нижче.

Підсумуємо, що дає зв'язка лоадера й кешу. Перше відкриття: по одному запиту на запис, усі паралельно, сторінка
з'являється з даними. Повернення, поки дані свіжі: жодного запиту, сторінка одразу. Повернення, коли дані застаріли:
сторінка одразу зі старими даними, а запити йдуть фоном. Оновлення кнопкою: по одному запиту на запис.

## Чому лоадеру потрібен `'static'`

Лоадер можна написати й інакше: викликати `query` з описом запиту як є, без заміни `staleTime`. Тоді `query`
порівнюватиме вік даних із 30 секундами з опису. А можна забути `staleTime` в самому описі. Порівняймо всі три
варіанти в одному досліді. Компонент тут простіший: він показує лише ім'я автора. Тест двічі клацає посилання на
автора, о 10:00:00 і о 10:00:31, і щоразу пише, що на екрані через 50 мс після клацання і скільки запитів пішло.

```tsx
// src/library/lab/variants.test.tsx
// @vitest-environment jsdom
// Три способи написати лоадер для того самого компонента: скільки запитів і що на екрані через 50 мс після клацання.
import { QueryClient, QueryClientProvider, queryOptions, useQuery } from '@tanstack/react-query'
import { act, fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, NavLink, Outlet, RouterProvider, useParams, type LoaderFunctionArgs } from 'react-router'
import { afterEach, test, vi } from 'vitest'
import { getJson, type Author } from '../api'
import { installFakeApi, log, resetClock } from './fake-api'

const wait = (ms: number) => act(() => new Promise((r) => setTimeout(r, ms)))
const T0 = new Date('2026-12-04T10:00:00').getTime()
afterEach(() => vi.useRealTimers())

// Опис запиту автора; staleTime можна змінити для досліду.
const authorQuery = (authorId: string, staleTime?: number) =>
  queryOptions({
    queryKey: ['authors', authorId],
    queryFn: ({ signal }) => getJson<Author>(`/api/authors/${authorId}`, signal),
    staleTime,
  })

type Variant = { name: string; staleTime?: number; loader: (qc: QueryClient) => (a: LoaderFunctionArgs) => Promise<null> }
const VARIANTS: Variant[] = [
  {
    name: "query з staleTime: 'static'",
    staleTime: 30_000,
    loader: (qc) => async ({ params }) => {
      await qc.query({ ...authorQuery(params.authorId!, 30_000), staleTime: 'static' })
      return null
    },
  },
  {
    name: 'query без static, staleTime 30 с з опису',
    staleTime: 30_000,
    loader: (qc) => async ({ params }) => {
      await qc.query(authorQuery(params.authorId!, 30_000))
      return null
    },
  },
  {
    name: "query з staleTime: 'static', а в описі staleTime немає",
    staleTime: undefined,
    loader: (qc) => async ({ params }) => {
      await qc.query({ ...authorQuery(params.authorId!), staleTime: 'static' })
      return null
    },
  },
]

function Layout() {
  return (<><NavLink to="/">Головна</NavLink> <NavLink to="/authors/1">Леся Українка</NavLink><main><Outlet /></main></>)
}

for (const v of VARIANTS) {
  test(v.name, async () => {
    installFakeApi(500)
    vi.setSystemTime(T0)
    function AuthorPage() {
      const { authorId } = useParams()
      const { data } = useQuery(authorQuery(authorId!, v.staleTime))
      return <h1>{data ? data.name : 'Завантаження автора…'}</h1>
    }
    const qc = new QueryClient()
    const router = createMemoryRouter(
      [{ path: '/', Component: Layout, children: [
        { index: true, element: <p>Головна сторінка</p> },
        { path: 'authors/:authorId', loader: v.loader(qc), Component: AuthorPage },
      ] }],
      { initialEntries: ['/'] },
    )
    render(<QueryClientProvider client={qc}><RouterProvider router={router} /></QueryClientProvider>)
    const out = [`${v.name}:`]
    for (const atSec of [0, 31]) {
      fireEvent.click(screen.getByRole('link', { name: 'Головна' }))
      await screen.findByText('Головна сторінка')
      vi.setSystemTime(T0 + atSec * 1000)
      resetClock()
      fireEvent.click(screen.getByRole('link', { name: 'Леся Українка' }))
      await wait(50)
      const shown = document.querySelector('main')!.textContent
      await wait(1000)
      out.push(`  клацання о 10:00:${String(atSec).padStart(2, '0')}: через 50 мс «${shown}», запитів ${log.filter((l) => l.includes('старт')).length}`)
    }
    console.log(out.join('\n'))
  })
}
```

```text
$ npx vitest run src/library/lab/variants.test.tsx --reporter=verbose --disable-console-intercept
query з staleTime: 'static':
  клацання о 10:00:00: через 50 мс «Головна сторінка», запитів 1
  клацання о 10:00:31: через 50 мс «Леся Українка», запитів 1
 ✓ src/library/lab/variants.test.tsx > query з staleTime: 'static'
query без static, staleTime 30 с з опису:
  клацання о 10:00:00: через 50 мс «Головна сторінка», запитів 1
  клацання о 10:00:31: через 50 мс «Головна сторінка», запитів 1
 ✓ src/library/lab/variants.test.tsx > query без static, staleTime 30 с з опису
query з staleTime: 'static', а в описі staleTime немає:
  клацання о 10:00:00: через 50 мс «Головна сторінка», запитів 2
  клацання о 10:00:31: через 50 мс «Леся Українка», запитів 1
 ✓ src/library/lab/variants.test.tsx > query з staleTime: 'static', а в описі staleTime немає
 Test Files  1 passed (1)
      Tests  3 passed (3)
```

На першому клацанні всі три варіанти поводяться однаково: запису немає, лоадер чекає на сервер, і через 50 мс на
екрані ще головна. Різниця з'являється далі.

**Перший варіант** ви вже бачили в попередньому досліді. О 10:00:31 лоадер віддав застарілі дані одразу, сторінка
з'явилася за 50 мс, а один запит пішов фоном від компонента.

**Другий варіант** без `'static'`. О 10:00:31 через 50 мс на екрані досі головна сторінка. Метод `query` порівняв вік
даних, 31 секунду, зі `staleTime` 30 секунд з опису, вирішив, що дані застарілі, і пішов на сервер. Лоадер чекав на
відповідь, тож маршрутизатор чекав на лоадер, і людина пів секунди дивилася на стару сторінку, хоча дані для нової
лежали в кеші. Запит той самий один, але тепер він не фоновий, а блокує перехід. Коли відповідь прийшла, компонент
знайшов у кеші щойно отримані дані й не робив другого запиту. Такий варіант має сенс, коли показувати застарілі дані
не можна навіть на мить. Для більшості сторінок краще одразу показати те, що є, і тихо перевірити.

**Третій варіант** зі `'static'` у лоадері, але без `staleTime` в описі запиту. Перше відкриття дало 2 запити
замість одного. Лоадер завантажив дані й закінчився. Компонент з'явився на екрані, і його `useQuery` побачив
`staleTime` 0, тобто значення за замовчуванням: дані застарівають одразу після приходу. Отже, дані, яким кілька
мілісекунд, для компонента вже застарілі, і він одразу запустив фоновий запит. Людина нічого не помітила, але сервер
отримав кожен запит двічі.

### `staleTime` у двох місцях

Третій варіант пояснює правило, яке посібник `Prefetching & Router Integration` записує в розділі `Using query to
prefetch`: `staleTime`, переданий у `query`, діє лише для цього виклику, а для `useQuery` його треба задати окремо.
У нас обидва значення є, і кожне робить свою роботу:

- `staleTime: 'static'` у лоадері каже: «не затримуй переходу, якщо дані вже є»;
- `staleTime: STALE_MS` в описі запиту, який бачить `useQuery`, каже: «не йди на сервер, поки даним менше 30 секунд».

Тому `staleTime` записано в функції опису, а не в компоненті. Тоді його бачить кожен `useQuery`, що бере цей опис, і
забути його в одному з компонентів неможливо.

## Один ключ на обидва місця

Пастка дня виникає тоді, коли лоадер і компонент називають ті самі дані різними ключами. Найчастіше це стається
непомітно. Параметр адреси є рядком `'1'`, а хтось у лоадері перетворює його на число функцією `Number`, бо «номер
має бути числом». Тоді ключ лоадера `['authors', 1]`, а ключ компонента `['authors', '1']`. Для людини це той самий
автор, а для бібліотеки два різні ключі. Учорашня лекція, розділ «Як ключ стає рядком», пояснювала, що бібліотека
перетворює ключ на рядок функцією `hashKey` і порівнює вже рядки. У такому рядку число 1 і рядок "1" записано
по-різному: `["authors",1]` і `["authors","1"]`.

```tsx
// src/library/lab/keys4.test.tsx
// @vitest-environment jsdom
// Лоадер пише номер автора числом, компонент рядком: два ключі, два записи, два запити.
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query'
import { act, render } from '@testing-library/react'
import { createMemoryRouter, RouterProvider, useParams } from 'react-router'
import { test } from 'vitest'
import { getJson, type Author } from '../api'
import { installFakeApi, log, resetClock } from './fake-api'

test('ключ числом і ключ рядком', async () => {
  installFakeApi(500)
  resetClock()
  const qc = new QueryClient()
  function AuthorPage() {
    const { authorId } = useParams()
    const { data } = useQuery({
      queryKey: ['authors', authorId], // тут рядок "1"
      queryFn: ({ signal }) => getJson<Author>(`/api/authors/${authorId}`, signal),
      staleTime: 30_000,
    })
    return <h1>{data ? data.name : 'Завантаження автора…'}</h1>
  }
  const router = createMemoryRouter(
    [{
      path: '/authors/:authorId',
      loader: async ({ params }) => {
        const id = Number(params.authorId) // тут число 1
        await qc.query({
          queryKey: ['authors', id],
          queryFn: ({ signal }) => getJson<Author>(`/api/authors/${id}`, signal),
          staleTime: 'static',
        })
        return null
      },
      Component: AuthorPage,
      HydrateFallback: () => <p>Відкриваю…</p>,
    }],
    { initialEntries: ['/authors/1'] },
  )
  render(<QueryClientProvider client={qc}><RouterProvider router={router} /></QueryClientProvider>)
  await act(() => new Promise((r) => setTimeout(r, 600)))
  console.log('через 600 мс на екрані:', document.body.textContent)
  await act(() => new Promise((r) => setTimeout(r, 600)))
  console.log(log.join('\n'))
  console.log('записи кешу:', qc.getQueryCache().getAll().map((q) => q.queryHash).join('  '))
})
```

```text
$ npx vitest run src/library/lab/keys4.test.tsx --reporter=verbose --disable-console-intercept
через 600 мс на екрані: Завантаження автора…
10 мс: старт /api/authors/1
510 мс: відповідь /api/authors/1
650 мс: старт /api/authors/1
1160 мс: відповідь /api/authors/1
записи кешу: ["authors",1]  ["authors","1"]
 ✓ src/library/lab/keys4.test.tsx > ключ числом і ключ рядком
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Тут сторінку відкрито одразу за адресою автора, тому до кінця лоадера маршрутизатор показує заставку
`HydrateFallback`, яку пояснювала лекція «Лоадери й дії маршруту». Лоадер завантажив автора за 500 мс і поклав його в
запис `["authors",1]`. Маршрутизатор відрендерив сторінку, але компонент шукав запис `["authors","1"]`, якого в кеші
не було. Тому на 600-й мілісекунді людина бачить «Завантаження автора…», хоча дані вже лежать у кеші, а на 650-й
стартує другий запит тієї самої адреси. Сторінка з'являється лише на 1160-й мілісекунді, тобто вдвічі пізніше, ніж
могла б. Кеш тримає два записи з однаковими даними. Лоадер тут нічого не дав: він лише змусив людину чекати довше.

Захист від цієї пастки той самий, що й від розбіжностей узагалі: ключ пишеться в одному місці. Якщо лоадер і
компонент обидва викликають `authorQuery(authorId)`, ключ у них однаковий за побудовою. А якщо номер справді треба
перетворити на число, наприклад для перевірки, як у функції `parseId` з практики дня «Маршрути», робіть це всередині
функції опису, один раз для всіх, хто її викликає.

## Критичні й некритичні дані

Наш лоадер чекає обидва записи, тому сторінка з'являється, лише коли прийшли і автор, і книжки. Якщо книжки
вантажаться довго, людина чекає на них, хоча ім'я автора могла б побачити раніше. Посібник `Prefetching & Router
Integration`, розділ `Router Integration`, розрізняє два види даних. Без **критичних** даних сторінка не має сенсу,
тому лоадер їх чекає. **Некритичні** дані лоадер лише запускає й не чекає: сторінка з'являється раніше, а компонент
показує для цієї частини власне повідомлення про завантаження. Для некритичного запиту посібник радить відкинути
проміс словом `void` і проковтнути помилку через `.catch(...)`: якщо запит не вдасться, `useQuery` у компоненті
спробує ще раз сам.

У досліді нижче автор відповідає за 300 мс, а книжки за 900 мс. Лоадер чекає лише автора.

```tsx
// src/library/lab/secondary.test.tsx
// @vitest-environment jsdom
// Лоадер чекає автора, а книжки лише запускає: сторінка з'являється раніше, книжки доходять пізніше.
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query'
import { act, render } from '@testing-library/react'
import { createMemoryRouter, RouterProvider, useParams } from 'react-router'
import { test } from 'vitest'
import { authorQuery, booksQuery } from '../queries'
import { installFakeApi, log, now, resetClock } from './fake-api'

test('критичні й некритичні дані', async () => {
  // Автор відповідає за 300 мс, книжки за 900 мс.
  installFakeApi(300, { '/api/authors/1/books': 900 })
  resetClock()
  const qc = new QueryClient()
  function AuthorPage() {
    const { authorId } = useParams()
    const author = useQuery(authorQuery(authorId!))
    const books = useQuery(booksQuery(authorId!))
    return (
      <article>
        <h1>{author.data?.name ?? 'Завантаження автора…'}</h1>
        <p>{books.data ? books.data.map((b) => b.title).join(', ') : 'Завантаження книжок…'}</p>
      </article>
    )
  }
  const router = createMemoryRouter(
    [{
      path: '/authors/:authorId',
      loader: async ({ params }) => {
        const id = params.authorId!
        // Книжки: запустити й не чекати; помилку проковтнути, бо useQuery спробує ще раз сам.
        void qc.query({ ...booksQuery(id), staleTime: 'static' }).catch(() => {})
        // Автор: без нього сторінка не має сенсу, тому лоадер чекає.
        await qc.query({ ...authorQuery(id), staleTime: 'static' })
        return null
      },
      Component: AuthorPage,
      HydrateFallback: () => <p>Відкриваю…</p>,
    }],
    { initialEntries: ['/authors/1'] },
  )
  render(<QueryClientProvider client={qc}><RouterProvider router={router} /></QueryClientProvider>)
  for (const at of [100, 400, 1000]) {
    await act(() => new Promise((r) => setTimeout(r, at - now())))
    log.push(`${now()} мс: на екрані «${document.body.textContent}»`)
  }
  console.log(log.join('\n'))
})
```

```text
$ npx vitest run src/library/lab/secondary.test.tsx --reporter=verbose --disable-console-intercept
10 мс: старт /api/authors/1/books
10 мс: старт /api/authors/1
100 мс: на екрані «Відкриваю…»
310 мс: відповідь /api/authors/1
410 мс: на екрані «Леся УкраїнкаЗавантаження книжок…»
910 мс: відповідь /api/authors/1/books
1000 мс: на екрані «Леся УкраїнкаЛісова пісня, Камінний господар»
 ✓ src/library/lab/secondary.test.tsx > критичні й некритичні дані
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Обидва запити стартували разом, на 10-й мілісекунді, бо лоадер запустив запит книжок першим рядком і не чекав на
нього. Сторінка з'явилася одразу після відповіді про автора, а не через 900 мс: на 410-й мілісекунді людина вже бачить
ім'я і рядок «Завантаження книжок…». На 910-й мілісекунді відповідь про книжки лягла в кеш, і компонент показав їх
сам. Зверніть увагу: запит книжок у журналі один. Компонент, з'явившись, побачив, що запит цього ключа вже йде, і
приєднався до нього, а не почав другий. Учорашня лекція, розділ «Один запит на кількох читачів», називала це
поєднанням запитів.

Тут теж немає водоспаду, бо обидва запити стартували в лоадері до рендеру. Різниця з першим лоадером лише в тому, коли
маршрутизатор показує сторінку. Що вважати критичним, вирішуєте ви: зазвичай це те, без чого заголовок сторінки
порожній.

## `invalidateQueries`: «ці дані застаріли»

Залишилась кнопка «Оновити з сервера». Іноді ви точно знаєте, що дані в кеші більше не правдиві, і чекати, поки мине
`staleTime`, не варто. Наприклад, людина щойно додала книжку, або сервер сам повідомив про зміну, або людина просить
оновити сторінку. Для цього клієнт має метод `invalidateQueries`. Посібник `Query Invalidation` каже, що він робить
дві речі з кожним записом, ключ якого збігся. По-перше, позначає запис застарілим, і ця позначка переважує будь-який
`staleTime`. По-друге, якщо запис зараз показує хоча б один компонент, бібліотека перезапитує його у фоні.

Збіг ключа тут означає **збіг початку**. Виклик `invalidateQueries({ queryKey: ['authors', '1'] })` зачіпає кожен
запис, ключ якого починається з `'authors', '1'`: і `['authors', '1']`, і `['authors', '1', 'books']`. Тому наша
кнопка оновлює обидва записи сторінки однією командою. Саме для цього ключ книжок почали тими самими двома
елементами, що й ключ автора.

Перевіримо, як `invalidateQueries` поводиться з різними записами. У досліді нижче немає ні маршрутизатора, ні
компонентів, лише клієнт. Кеш має три записи: автора 1, книжки автора 1 і автора 2. Записи автора 1 хтось читає: на
них підписано по одному спостерігачу `QueryObserver`, тобто тим самим об'єктом, який створює `useQuery` у компоненті.
Записи без спостерігачів бібліотека називає неактивними. Запис автора 2 саме такий: його ніхто не показує. Метод
запису `isActive()` каже, чи є в нього спостерігачі, а `isStale()` каже, чи дані застарілі.

```ts
// src/library/lab/invalidate.test.tsx
// Що робить invalidateQueries з активним записом, з неактивним і з записом, ключ якого починається інакше.
import { QueryClient, QueryObserver } from '@tanstack/react-query'
import { test } from 'vitest'
import { authorQuery, booksQuery } from '../queries'
import { installFakeApi, log, resetClock } from './fake-api'

test('invalidateQueries', async () => {
  installFakeApi(100)
  const qc = new QueryClient()
  // Наповнюємо кеш: автори 1 і 2 та книжки автора 1.
  await Promise.all([qc.query(authorQuery('1')), qc.query(booksQuery('1')), qc.query(authorQuery('2'))])
  // Записи автора 1 хтось читає, як читав би компонент на екрані: це спостерігачі.
  const off1 = new QueryObserver(qc, authorQuery('1')).subscribe(() => {})
  const off2 = new QueryObserver(qc, booksQuery('1')).subscribe(() => {})
  const state = () =>
    qc.getQueryCache().getAll()
      .map((q) => `${q.queryHash} ${q.isActive() ? 'активний' : 'неактивний'}, ${q.isStale() ? 'застарілий' : 'свіжий'}`)
      .join('\n  ')
  const starts = () => log.filter((l) => l.includes('старт')).join(', ') || 'немає'
  console.log('до виклику:\n  ' + state())

  resetClock()
  const first = qc.invalidateQueries({ queryKey: ['authors', '1'] })
  console.log("одразу після invalidateQueries({ queryKey: ['authors', '1'] }):\n  " + state() + '\n  запити: ' + starts())
  await first
  console.log('коли проміс виконався:\n  ' + state() + '\n  журнал: ' + log.join(', '))

  resetClock()
  const middle = qc.invalidateQueries({ queryKey: ['authors'] })
  console.log("одразу після invalidateQueries({ queryKey: ['authors'] }):\n  " + state() + '\n  запити: ' + starts())
  await middle

  resetClock()
  const second = qc.invalidateQueries({ queryKey: ['authors'], refetchType: 'all' })
  console.log("одразу після invalidateQueries({ queryKey: ['authors'], refetchType: 'all' }):\n  " + state() + '\n  запити: ' + starts())
  await second
  off1()
  off2()
})
```

```text
$ npx vitest run src/library/lab/invalidate.test.tsx --reporter=verbose --disable-console-intercept
до виклику:
  ["authors","1"] активний, свіжий
  ["authors","1","books"] активний, свіжий
  ["authors","2"] неактивний, свіжий
одразу після invalidateQueries({ queryKey: ['authors', '1'] }):
  ["authors","1"] активний, застарілий
  ["authors","1","books"] активний, застарілий
  ["authors","2"] неактивний, свіжий
  запити: 0 мс: старт /api/authors/1, 0 мс: старт /api/authors/1/books
коли проміс виконався:
  ["authors","1"] активний, свіжий
  ["authors","1","books"] активний, свіжий
  ["authors","2"] неактивний, свіжий
  журнал: 0 мс: старт /api/authors/1, 0 мс: старт /api/authors/1/books, 100 мс: відповідь /api/authors/1, 100 мс: відповідь /api/authors/1/books
одразу після invalidateQueries({ queryKey: ['authors'] }):
  ["authors","1"] активний, застарілий
  ["authors","1","books"] активний, застарілий
  ["authors","2"] неактивний, застарілий
  запити: 0 мс: старт /api/authors/1, 0 мс: старт /api/authors/1/books
одразу після invalidateQueries({ queryKey: ['authors'], refetchType: 'all' }):
  ["authors","1"] активний, застарілий
  ["authors","1","books"] активний, застарілий
  ["authors","2"] неактивний, застарілий
  запити: 0 мс: старт /api/authors/1, 0 мс: старт /api/authors/1/books, 0 мс: старт /api/authors/2
 ✓ src/library/lab/invalidate.test.tsx > invalidateQueries
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Розберемо чотири знімки кешу.

**Ключ `['authors', '1']`.** Обидва записи автора 1 одразу стали застарілими, і для обох стартував запит. Запис
автора 2 лишився свіжим: його ключ починається з `'authors', '2'`, а не з `'authors', '1'`, тому виклик його не
зачепив.

**Коли проміс виконався.** `invalidateQueries` повертає проміс, який виконується, коли закінчилися всі запущені ним
запити. Після 100 мс обидві відповіді прийшли, і записи знову свіжі. Отже, якщо після оновлення треба щось зробити з
новими даними, можна написати `await queryClient.invalidateQueries(...)`.

**Ключ `['authors']`.** Цей ключ є початком усіх трьох ключів, тому застарілими стали всі три записи. Але запити
пішли лише для двох активних. Запис автора 2 лише позначено застарілим: ніхто його зараз не показує, тож і поспішати
нікуди. Коли людина відкриє сторінку автора 2, лоадер зі `'static'` віддасть ці дані одразу, а `useQuery` побачить,
що вони застарілі, і перезапитає їх фоном.

**Поле `refetchType: 'all'`.** Тепер запит пішов і для неактивного автора 2. Довідник методу називає чотири значення
цього поля. Значення `'active'` стоїть за замовчуванням і перезапитує лише записи, які хтось показує. Значення
`'inactive'` перезапитує лише ті, яких ніхто не показує. Значення `'all'` перезапитує всі записи, які збіглися.
Значення `'none'` лише позначає їх застарілими й нічого не запитує. Зазвичай досить значення за замовчуванням, бо
неактивні записи однаково перевіряться, коли знадобляться.

Якщо треба зачепити рівно один запис, а не всі, що починаються з ключа, довідник `invalidateQueries` описує поле
`exact: true`: тоді ключ має збігтися повністю. У нашій кнопці воно не потрібне, бо ми саме хочемо оновити і автора,
і його книжки.

Повернімося до досліду з першим відкриттям. Кнопка «Оновити з сервера» викликала `invalidateQueries` з ключем автора
1. На екрані в цей час були обидва записи, тобто вони були активні, тому стартувало два запити. Отже, оновлення дало
по одному запиту на кожен запис сторінки.

Чим `invalidateQueries` відрізняється від повторного виклику лоадера? Кнопка нікуди не переходить, лоадер не
викликається, маршрутизатор нічого не знає. Усе відбувається між кешем і компонентами: запис оновився, і кожен
компонент, що його читає, відрендерився з новими даними.

## Стара назва: `ensureQueryData`

План дня, приклад `react/react-router` у версії 5.103.3 і багато статей в інтернеті пишуть у лоадері
`queryClient.ensureQueryData(...)`. Цей метод робить те саме, що й `queryClient.query` зі `staleTime: 'static'`:
повертає запис із кешу, якщо він є, і завантажує, якщо немає. Журнал змін пакета `@tanstack/query-core` для версії
5.102.0 каже, що бібліотека додала методи `query` і `infiniteQuery` і позначила застарілими старі методи. Довідник
класу `QueryClient` для `ensureQueryData` пише, що замість нього слід викликати `queryClient.query({ ...options,
staleTime: 'static' })`, а сам метод приберуть у наступній головній версії, тобто у версії 6.

Посібник `Migrating to TanStack Query v5`, розділ `Imperative QueryClient methods`, дає повну таблицю замін. Ось
рядки, які стосуються сьогоднішньої теми, у тому вигляді, як їх записано там для коду з єдиним об'єктом опцій:

| Старий виклик | Новий виклик |
|---|---|
| `queryClient.fetchQuery(options)` | `queryClient.query(options)` |
| `queryClient.prefetchQuery(options)` | `queryClient.query(options).catch(noop)` |
| `queryClient.ensureQueryData(options)` | `queryClient.query({ ...options, staleTime: 'static' })` |

Тут `noop` означає порожню функцію, яка нічого не робить. Вона проковтує помилку, як `.catch(() => {})` у розділі про
некритичні дані.

Застарілий метод ще працює, і компілятор TypeScript не друкує про нього помилки. Але в типах пакета біля нього стоїть
позначка `@deprecated` з тим самим текстом, що й у довіднику. Редактори коду показують такий виклик закресленим і
підказують текст позначки, коли навести на нього курсор. Цього ми не перевіряли, бо редактор не запускали: перевірено
лише, що позначка є у файлі типів `@tanstack/query-core` версії 5.108.4. Якщо ви зустрінете `ensureQueryData` у
прикладі, перепишіть виклик за таблицею вище, і поведінка не зміниться. Так зробили й автори бібліотеки: у прикладі
`contacts-react-router` версії 5.108.4 лоадер сторінки контакту пише `await queryClient.query({
...contactsQueries.detail(params.contactId), staleTime: 'static' })`.

## А що з діями маршруту

У лекції «Лоадери й дії маршруту» дія, тобто функція маршруту, яку маршрутизатор викликає, коли людина надсилає форму,
мала ще одну властивість. Після успішної дії маршрутизатор сам знову викликає лоадери сторінки, щоб показати свіжі
дані. Що буде, якщо лоадер просить кеш зі `staleTime: 'static'`? Він знайде в кеші старий запис і поверне його без
запиту, а нового відгуку чи книжки людина не побачить, поки дані не застаріють. Отже, коли дія змінює дані на
сервері, вона має ще й позначити відповідні записи застарілими через `invalidateQueries`. Як це правильно зробити, як
показати зміну ще до відповіді сервера і що робити, коли сервер відмовив, вчить наступний день, «Мутації й
оптимістичні оновлення». Сьогодні практика не має форм, які змінюють дані.

## Як перевірити самому

Усі досліди лекції запускаються з теки `spa/` однією командою на файл, наприклад:

```bash
npx vitest run src/library/lab/flow.test.tsx --reporter=verbose --disable-console-intercept
```

Прапорець `--disable-console-intercept` просить Vitest друкувати `console.log` тестів просто в термінал, як пояснювала
лекція «Компоненти й модулі» у фазі 1. Числа мілісекунд у вашому запуску можуть відрізнятися на 10–20 мс, бо таймери
jsdom не точні до мілісекунди. Кількість запитів і порядок рядків журналу мають збігтися.

У браузері ту саму перевірку робить вкладка «Мережа» (Network) інструментів розробника Chrome. Відкрийте застосунок із
лоадером і кешем, поставте прапорець `Disable cache`, щоб браузер не брав відповіді з власного кешу HTTP, і рахуйте
рядки запитів до `/api/...` після кожного клацання. Практика дня робить саме це для прокату спорядження і каже, що
показав наш запуск.

## Типові хибні уявлення

**«Лоадер і так вантажить дані, тому кеш зайвий».** Лоадер без кешу нічого не пам'ятає: кожне повернення на сторінку
знову чекає на сервер. Кеш дає повернення без очікування, а лоадер дає старт усіх запитів до рендеру. Потрібні обидва.

**«Якщо лоадер наповнив кеш, `staleTime` в описі запиту не потрібен».** Без нього `useQuery` вважає дані
застарілими одразу після приходу і, з'явившись на екрані, запускає фоновий запит. Дослід із трьома варіантами лоадера
показав 2 запити на першому відкритті замість одного.

**«`staleTime: 'static'` робить дані вічними».** `'static'` діє лише на той виклик `query`, де його передано, тобто
на лоадер. Компонент перевіряє вік даних за власним `staleTime` з опису запиту і перезапитує застарілі дані фоном.

**«Лоадер без `'static'` теж гарний: він завжди дає свіжі дані».** Він дає свіжі дані ціною очікування: коли дані
застаріли, перехід чекає на сервер, хоча кеш міг показати сторінку одразу. У досліді через 50 мс після клацання на
екрані лишалася стара сторінка.

**«Числа й рядки в ключі однакові, бо `1 == '1'`».** Бібліотека порівнює не значення через `==`, а рядки, отримані з
ключа. `["authors",1]` і `["authors","1"]` є різними рядками, тому дають два записи.

**«`invalidateQueries` оновлює всі записи, що збіглися».** За замовчуванням вона всі їх позначає застарілими, а
перезапитує лише ті, які зараз показує хоча б один компонент. Неактивні записи перевіряться, коли знадобляться.

**«`ensureQueryData` прибрали, тому код із ним не працює».** Метод лише позначено застарілим у версії 5.102.0, і він
працює в усій лінії 5. Прибрати його обіцяють у версії 6. Новий код пишіть через `query` зі `staleTime: 'static'`.

## Як це проявиться далі в React

Наступний день, «Мутації й оптимістичні оновлення», змінюватиме дані на сервері. Після зміни дані в кеші перестають
бути правдивими, і день почне саме з `invalidateQueries`, яку ви сьогодні викликали кнопкою. Там же з'явиться
`getQueryData` і його пара `setQueryData`: ви читатимете й змінюватимете запис кешу за ключем, і тип, який дає
`queryOptions`, захистить від помилки в полях.

Функції опису запиту з `queryOptions` лишаться з вами до кінця фази. Їх беруть лоадери, компоненти й тести. У дні
«Тести з мережею» ви підміните сервер бібліотекою MSW, а функції опису не зміняться, бо вони нічого не знають про те,
хто відповідає на запит.

У плані Next.js та сама ідея з'явиться на сервері. Там дані для першого рендеру вантажить сервер, кладе їх у кеш
TanStack Query і передає кеш у браузер. Посібник `Prefetching & Router Integration` згадує цей випадок як четвертий
спосіб попереднього завантаження і відсилає до посібника `Server Rendering & Hydration`.

## Перевірте себе

**1. Лоадер викликає `queryClient.query({ ...authorQuery(id), staleTime: 'static' })`, а опис запиту має
`staleTime: 30_000`. Дані прийшли о 12:00:00. Людина повертається на сторінку о 12:00:45. Що вона побачить через 50 мс
після клацання і скільки запитів піде?**

<details><summary>Відповідь</summary>

Вона одразу побачить сторінку з даними з кешу, бо лоадер зі `'static'` повертає запис без перевірки віку. Компонент,
з'явившись, побачить, що даним 45 секунд, більше за 30, і запустить один фоновий запит на цей запис. Поки запит іде,
на екрані старі дані, а коли прийде відповідь, сторінка оновиться сама.

</details>

**2. Той самий випадок, але лоадер викликає `queryClient.query(authorQuery(id))`, без `'static'`. Що зміниться?**

<details><summary>Відповідь</summary>

Метод `query` порівняє вік даних зі `staleTime` 30 секунд з опису, вирішить, що дані застарілі, і піде на сервер.
Лоадер чекатиме на відповідь, тому маршрутизатор не рендеритиме нової сторінки, і через 50 мс людина ще бачитиме
попередню. Запит так само один, але він блокує перехід. Компонент після відповіді знайде свіжі дані й другого запиту
не зробить.

</details>

**3. В описі запиту забули `staleTime`, а лоадер викликає `query` зі `'static'`. Скільки запитів дасть перше
відкриття сторінки і чому?**

<details><summary>Відповідь</summary>

Два на кожен запис. Перший робить лоадер, бо запису ще немає. Другий робить `useQuery` у компоненті: без `staleTime`
він бере 0, тобто вважає дані застарілими одразу після приходу, і, з'явившись на екрані, запускає фоновий запит.

</details>

**4. Лоадер кладе автора за ключем `['authors', Number(id)]`, а компонент читає `['authors', id]`. Що побачить людина
і що лежатиме в кеші?**

<details><summary>Відповідь</summary>

Після лоадера сторінка з'явиться з повідомленням про завантаження, бо компонент шукає інший запис, і піде другий
запит тієї самої адреси. Сторінка з даними з'явиться приблизно вдвічі пізніше, ніж могла б. У кеші будуть два записи з
однаковими даними: `["authors",1]` і `["authors","1"]`. Захист: брати ключ з однієї функції опису в обох місцях.

</details>

**5. На екрані сторінка автора 1. У кеші ще лежить неактивний запис автора 2. Що зробить кожен із викликів:
`invalidateQueries({ queryKey: ['authors', '1'] })`, `invalidateQueries({ queryKey: ['authors'] })` і
`invalidateQueries({ queryKey: ['authors'], refetchType: 'all' })`?**

<details><summary>Відповідь</summary>

Перший позначить застарілими й перезапитає обидва записи автора 1: автора і його книжки, бо обидва ключі
починаються з `'authors', '1'`. Автора 2 він не зачепить. Другий позначить застарілими всі три записи, а перезапитає
лише два активні записи автора 1. Третій позначить і перезапитає всі три.

</details>

**6. Чому лоадер отримує клієнт запитів через функцію `authorLoader(queryClient)`, а не викликає `useQueryClient()`?**

<details><summary>Відповідь</summary>

Лоадер не є компонентом: маршрутизатор викликає його як звичайну функцію поза рендером, а хук можна викликати лише на
верхньому рівні компонента або власного хука. Тому клієнт створюють на верхньому рівні модуля, передають у функцію,
яка повертає лоадер, і той самий клієнт дають провайдеру `QueryClientProvider`. Повернений лоадер пам'ятає клієнт через
замикання.

</details>

**7. Ви знайшли в прикладі `await queryClient.ensureQueryData(contactQuery(id))`. Як переписати цей рядок на версії
5.108.4 і чи зміниться поведінка?**

<details><summary>Відповідь</summary>

`await queryClient.query({ ...contactQuery(id), staleTime: 'static' })`. Поведінка та сама: запис із кешу, якщо він
є, інакше завантаження. Так каже довідник `QueryClient` у позначці `@deprecated` для `ensureQueryData`, а посібник
`Migrating to TanStack Query v5` наводить цю заміну в таблиці.

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| лоадер | функція маршруту, яку маршрутизатор викликає перед показом сторінки |
| кеш | збережені в клієнті запитів відповіді сервера, які можна показати одразу |
| функція опису запиту | функція, що повертає ключ, функцію запиту й `staleTime` одного запиту для всіх місць, де він потрібен |
| `queryOptions` | функція TanStack Query, що повертає отриманий об'єкт без змін і позначає ключ типом даних |
| `queryClient.query` | метод клієнта, що повертає дані з кешу, якщо вони не застарілі, а інакше завантажує їх |
| `staleTime: 'static'` | значення, з яким дані в кеші ніколи не вважаються застарілими для цього виклику |
| `ensureQueryData` | стара назва для `query` зі `staleTime: 'static'`; застаріла з версії 5.102.0 |
| критичні дані | дані, без яких сторінка не має сенсу; лоадер їх чекає |
| некритичні дані | дані, які лоадер лише запускає й не чекає; компонент показує для них своє повідомлення |
| `invalidateQueries` | метод клієнта, що позначає записи застарілими й перезапитує активні |
| збіг початку ключа | правило, за яким `invalidateQueries` зачіпає кожен запис, ключ якого починається з переданого |
| `refetchType` | поле `invalidateQueries`: які записи перезапитати; `'active'`, `'inactive'`, `'all'` або `'none'` |
| активний запис | запис кешу, який зараз читає хоча б один компонент |
| `getQueryData` | метод клієнта, що читає дані запису за ключем без запиту |
| `useSuspenseQuery` | хук, як `useQuery`, але без `undefined` у даних: поки даних немає, React показує межу `<Suspense>` |

## Що читати далі

- [Розбір читання до цього дня](../reading/f3-d04-reading.md): що саме написано на сторінках `Prefetching & Router
  Integration`, `Query Options` і `Query Invalidation` та в прикладі `react/react-router`.
- `Migrating to TanStack Query v5`, розділ `Imperative QueryClient methods`: повна таблиця замін старих методів клієнта
  на `query` та `infiniteQuery`.
- `Invalidations from Mutations`: посібник TanStack Query про те, як позначати записи застарілими після зміни даних;
  він знадобиться завтра.
- `Server Rendering & Hydration`: посібник про той самий підхід на сервері; знадобиться в плані Next.js.

---

Лекцію написано для цього плану. Вона спирається на документацію TanStack Query версії 5 разом із журналом змін пакета
`@tanstack/query-core` і файлами типів версії 5.108.4, на приклад `react/react-router` зі сховища TanStack Query, на
документацію React Router лінії 8 і на власні запуски у Vitest, описані поруч із кожним результатом. Код прикладів
TanStack Query наведено за ліцензією MIT, решту переказано своїми словами, а права на ці тексти належать їхнім авторам.
