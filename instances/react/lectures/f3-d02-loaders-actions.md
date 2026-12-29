# Лекція. Фаза 3, день 2. Лоадери й дії маршруту

Учора кожен екран застосунку отримав адресу, а лоадер маршруту з'явився лише один раз: він не пускав на приватну
сторінку без входу. Сьогодні лоадер робить свою головну роботу, тобто завантажує дані сторінки ще до того, як React її
рендерить. Друга половина дня належить **діям**: дія обробляє форму, яку людина надіслала, і після неї маршрутизатор
сам оновлює дані на екрані. Скільки займає кожна частина, сказано в розділі «Як читати цю лекцію».

Числа й вивід у лекції отримано на React 19.3.1, React Router 8.5.3, Vite 8.3.6 і TypeScript 6.0.3. У вашому проєкті
`spa` стоїть новіший Vite, 8.4, тому розмір бандла в кілобайтах і хеші в назвах зібраних файлів у вас будуть трохи
інші. Досліди без браузера запускалися у Vitest 5.1.0 із середовищем jsdom 31.0.0, тобто в імітації документа браузера
всередині Node, яка не малює й не ходить у мережу. Досліди в браузері запускалися в `chrome-headless-shell` версії
158, тобто в Chromium без вікна, яким скрипт керував через протокол інструментів розробника. Сторінки віддавав
невеликий сервер, який ми написали самі: він віддає продакшн-збірку і відповідає на запити до API із затримкою 500 мс.
Біля кожного результату сказано, де і як його отримано.

Документація React Router у примірнику `react-router` доходить до версії 8.4.0, а ваш проєкт ставить 8.5.3. Ми
порівняли три сторінки, задані на сьогодні, у сховищі коду React Router за мітками двох версій: їхній текст
однаковий. Що змінилося у 8.5 біля теми дня, сказано в розборі читання. Сервер `react-router-docs` питайте з версією
`8`, бо точної версії 8.5.3 він не знає.

Практика дня будує вкладені екрани прокату спорядження. Щоб не показувати розв'язку, лекція бере інший об'єкт:
домашню бібліотеку з учорашньої лекції. Сьогодні в ній є сторінка автора, а всередині неї перелік його книжок.

Приклади цієї лекції можна запустити самому. Зберігайте їх у теку `spa/src/lab/f3-d02/`: над кожним файлом лекції
стоїть його шлях. Блок із підписом «Частина файла …, окремо не запускається» показує шматок файла, і зберігати такий
блок окремо не треба: цілий файл лекція показує в іншому місці. Сама тека є застосунком бібліотеки авторів: у ній
лежать `index.html`, `main.tsx`, дерева маршрутів і сторінки. Файли з закінченням `.test.tsx` запускає Vitest, а файли
з закінченням `.mjs` виконує Node. Над кожним прикладом стоїть команда, яка його запускає, і тека, з якої її
виконують.

Скрипт `measure.mjs` міряє час у справжньому браузері, і для нього потрібні три термінали. У першому працює сервер
лабораторії, про який розповість частина 1. У другому працює окремий Chrome із відкритим протоколом інструментів
розробника, як пояснила лекція «`useTransition` і перший замір INP»:
`google-chrome --headless=new --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-lab`. У третьому ви запускаєте
сам скрипт. Інший порт Chrome передайте скрипту змінною `CDP_PORT`. Сервер і Chrome працюють, доки ви не зупините їх
клавішами `Ctrl+C`. Якщо запустити Chrome так не вдається, читайте готові числа з лекції: практиці дня цей скрипт не
потрібен.
Файли з'являються в лекції поступово, і частини 2 та 3 беруть файли з частини 1. Тому лишіть теку до кінця лекції й
розбору читання. Два файли частини 2 навмисно містять помилки. На файлі `types.tsx` лекція показує, що каже
TypeScript, а на файлі `lint-mixed.tsx` показує, що каже лінт. Команда `npx tsc --noEmit -p tsconfig.app.json`
перевіряє весь `spa/src`, тому вона друкувала б помилку з `types.tsx` і під час практики. Ці два файли ви видалите на
початку практики частини 2, а всю теку на початку практики частини 3: команди для цього стоять у самій практиці.
Практика дня лежить в іншій теці, `spa/src/lessons/f3-d02/`, і від цього не постраждає.
Налаштування Vite для лабораторії лежать в окремому файлі, такому самому, як у лекції «Маршрути». Файл підключає
плагін React і каже Vitest запускати тести в jsdom з файлом підготовки `src/setupTests.ts` вашого застосунку.

Файл `spa/src/lab/f3-d02/lab.config.ts`:

```ts
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

// Налаштування лабораторії: та сама конфігурація служить серверу розробки, збірці й тестам.
export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    setupFiles: './src/setupTests.ts',
  },
})
```

Файл `spa/src/lab/f3-d02/index.html`:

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

**Після лекції ви зможете пояснити:**

- чому два вкладені екрани, які вантажать свої дані в ефектах, змушують людину чекати дві затримки замість однієї;
- коли саме маршрутизатор викликає лоадери батька й дитини і коли показує сторінку;
- як компонент отримує дані лоадера через `useLoaderData` і як TypeScript дізнається їхній тип;
- що бачить людина, поки лоадери працюють, і як показати це хуком `useNavigation`;
- як лоадер скасовує запит, коли людина передумала, і як він повідомляє, що запису немає;
- як дія обробляє `<Form>` маршрутизатора і чому після неї лоадери запускаються знову;
- чим `useFetcher` відрізняється від `<Form>`;
- як виміряти водоспад і час до появи вмісту в Chrome з уповільненою мережею;
- чому лоадер разом з ефектом, що вантажить те саме, дає два запити й застарілий екран.

## Як читати цю лекцію

Лекція довга, тому її поділено на три частини. Кожна частина розрахована на один підхід. Між частинами можна
зупинитися на годину чи на день: кожна наступна починає з кількох речень про те, що з попередніх для неї потрібне.
Перші дві частини закінчуються розділом «Що винести з частини» з кількома твердженнями, які варто забрати з собою, і
короткою зупинкою із запитаннями лише за цією частиною. Третя частина закінчується запитаннями за всю лекцію.

Час у таблиці пораховано за обсягом тексту, по тисячі символів за хвилину, з округленням до п'яти хвилин угору. У час
першої частини входить вступ лекції і цей розділ, у час третьої розділи від «Перевірте себе» до кінця. Запуск коду з
лекції іде понад цей час.

| Частина | Назва | Про що вона | Час | Що ви вмієте після неї |
|---|---|---|---|---|
| 1 | Водоспад з ефектів | сторінка автора з двома вкладеними екранами на ефектах; водоспад між компонентами в журналі jsdom; сервер із затримкою API; уповільнена мережа Slow 4G; що вимірює скрипт; перехід і перше відкриття в браузері | 45 хвилин | показати журналом і смужками запитів, чому вкладені ефекти ставлять запити в чергу |
| 2 | Лоадери | лоадер і `useLoaderData`; чому лоадери в окремому файлі; коли працюють лоадери батька й дитини; замір у браузері; водоспад робить умова, а не ефект; що бачить людина, поки лоадери працюють; `useNavigation` і `HydrateFallback`; типи даних лоадера; скасування переходу; помилка з лоадера | 35 хвилин | перенести завантаження даних у лоадери, показати стан переходу й повідомити зі лоадера, що запису немає |
| 3 | Дії, `useFetcher` і пастка | дія і `<Form>` маршрутизатора; оновлення даних після дії; дія без переходу через `useFetcher`; пастка, коли лоадер і ефект вантажать те саме; як виміряти самому; запитання за всю лекцію | 40 хвилин | обробити форму дією маршрутизатора, вибрати між `<Form>` і `useFetcher` і уникнути подвійного запиту |

**Разом на всю лекцію:** 120 хвилин.

## Частина 1 з 3. Водоспад з ефектів

Ця частина починає зі сторінки автора, де батьківський екран показує автора, а дочірній перелік його книжок. Обидва
вантажать свої дані в ефектах, і ви побачите, чому людина чекає дві затримки замість однієї. Спершу це видно в журналі
jsdom, а потім у справжньому Chrome з уповільненою мережею.

## Сторінка автора, яка з'являється частинами

Сторінка автора в нашій бібліотеці має адресу `/authors/1`. Вона складається з двох маршрутів. Батьківський маршрут
`authors/:authorId` показує ім'я автора й роки життя, а дочірній індексний маршрут показує в `<Outlet />` батька
перелік книжок цього автора. Індексний маршрут, нагадаємо з лекції «Маршрути», розділ «Індексний маршрут, маршрут
без шляху й маршрут без компонента», показується за адресою батька. Обидва маршрути беруть дані з API: автор лежить
за адресою `/api/authors/1`, а книжки за адресою `/api/authors/1/books`.

Найпростіший спосіб завантажити дані ви знаєте з фази 1: кожен компонент сам робить запит в ефекті. Лекція
«Синхронізація ефектами», розділ «Запит у мережу», розбирала цей спосіб разом із прапорцем `ignore`, який не дає
старій відповіді потрапити на екран. Ось обидва екрани, написані так:

Частина файла `spa/src/lab/f3-d02/effect-pages.tsx`, окремо не запускається:

```tsx
import { useEffect, useState } from 'react'
import { Outlet, useParams } from 'react-router'
import { getJson, type Author, type Book } from './api'

// Батьківський екран: сам вантажить автора в ефекті
// і показує дочірній екран лише тоді, коли автор уже є.
export function AuthorWithEffect() {
  const { authorId } = useParams()
  const [author, setAuthor] = useState<Author | null>(null)
  useEffect(() => {
    let ignore = false
    getJson<Author>(`/api/authors/${authorId}`).then((a) => {
      if (!ignore) setAuthor(a)
    })
    return () => {
      ignore = true
    }
  }, [authorId])
  if (!author) return <p>Завантаження автора…</p>
  return (
    <article>
      <h1>{author.name}</h1>
      <p>{author.years}</p>
      <Outlet />
    </article>
  )
}

// Дочірній екран: так само сам вантажить книжки в ефекті.
export function BooksWithEffect() {
  const { authorId } = useParams()
  const [books, setBooks] = useState<Book[] | null>(null)
  useEffect(() => {
    let ignore = false
    getJson<Book[]>(`/api/authors/${authorId}/books`).then((b) => {
      if (!ignore) setBooks(b)
    })
    return () => {
      ignore = true
    }
  }, [authorId])
  if (!books) return <p>Завантаження книжок…</p>
  return (
    <ul className="books">
      {books.map((b) => (
        <li key={b.id}>{b.title}</li>
      ))}
    </ul>
  )
}
```

Функція `getJson` лежить в окремому файлі. Вона робить запит через `fetch`, який ви знаєте з лекції «Мережа», і
повертає розібраний JSON:

Частина файла `spa/src/lab/f3-d02/api.ts`, окремо не запускається:

```ts
export type Author = { id: number; name: string; years: string }
export type Book = { id: number; title: string }

// GET-запит до API: повертає розібраний JSON або кидає помилку зі статусом відповіді.
export async function getJson<T>(path: string, signal?: AbortSignal): Promise<T> {
  const res = await fetch(path, { signal })
  if (!res.ok) throw new Error(`${path}: ${res.status}`)
  return (await res.json()) as T
}
```

Код виглядає правильним, і він справді працює. Подивімося, коли саме йдуть запити. У jsdom мережі немає, тому дослід
підміняє глобальну функцію `fetch` власною. Підмінена функція записує в журнал момент старту запиту, а через заданий
час повертає відповідь і записує момент відповіді. Автор у цьому досліді відповідає за 300 мс, а книжки за 500 мс:
різні числа допоможуть у частині 2 побачити, на яку відповідь чекає маршрутизатор.

Файл `spa/src/lab/f3-d02/fake-api.ts`:

```ts
// Підмінений fetch для досліду в jsdom: справжньої мережі там немає.
// Кожна відповідь приходить через заданий час, а журнал записує старт і кінець.
import { vi } from 'vitest'

export const log: string[] = []
let t0 = 0
export const now = () => Math.round((performance.now() - t0) / 10) * 10
export function resetClock() {
  t0 = performance.now()
  log.length = 0
}

const START: Record<string, { id: number; title: string }[]> = {
  '1': [{ id: 11, title: 'Лісова пісня' }, { id: 12, title: 'Камінний господар' }],
  '2': [{ id: 21, title: 'Захар Беркут' }],
}
let books = structuredClone(START)
const authors: Record<string, { id: number; name: string; years: string }> = {
  '1': { id: 1, name: 'Леся Українка', years: '1871–1913' },
  '2': { id: 2, name: 'Іван Франко', years: '1856–1916' },
}

export function installFakeApi(delays: { author: number; books: number }) {
  books = structuredClone(START) // кожен тест починає з тих самих книжок
  vi.stubGlobal('fetch', (path: string, init?: RequestInit) => {
    const method = init?.method ?? 'GET'
    log.push(`${now()} мс: старт ${method} ${path}`)
    const isBooks = path.endsWith('/books')
    const ms = isBooks ? delays.books : delays.author
    return new Promise<Response>((resolve, reject) => {
      const timer = setTimeout(() => {
        const id = path.split('/')[3]
        if (method === 'POST') {
          const { title } = JSON.parse(String(init?.body))
          books[id].push({ id: Date.now(), title })
        }
        log.push(`${now()} мс: відповідь ${method} ${path}`)
        resolve(Response.json(isBooks ? books[id] : authors[id]))
      }, ms)
      init?.signal?.addEventListener('abort', () => {
        clearTimeout(timer)
        log.push(`${now()} мс: скасовано ${method} ${path}`)
        reject(init.signal!.reason)
      })
    })
  })
}
```

`vi.stubGlobal` є функцією Vitest, яка заміняє глобальну змінну, тут `fetch`. Після тесту Vitest сам не повертає
справжнього `fetch`, для цього є функція `vi.unstubAllGlobals`. Нам вона не потрібна: кожен тест починає з виклику
`installFakeApi` і ставить свою підміну. Функція `now` повертає мілісекунди від початку відліку, округлені до
десятків, а `resetClock` починає відлік заново й очищає журнал. `Response.json` створює справжній об'єкт `Response` з
тілом JSON, тому код застосунку не помічає підміни. Для запиту POST підмінений `fetch` дописує книжку до переліку
автора: це знадобиться в частині 3, у розділі «Дія: форма маршрутизатора». Обробник події `abort` розбирає частина 2,
розділ «Людина передумала: скасування переходу». Таймери в jsdom спрацьовують не точно в задану мить, тому ваші числа
можуть відрізнятися від наших на кілька десятків мілісекунд.
Сам тест відкриває головну сторінку, клацає посилання «Леся Українка» і чекає, поки на екрані з'явиться назва книжки.
Невелика обгортка `watchRenders` записує в той самий журнал момент, коли React уперше рендерить компонент автора й
компонент книжок.

Тест бере дерева маршрутів із файла `routes.tsx`, а той імпортує сторінки обох версій, з ефектами й з лоадерами. Тому,
щоб запустити тест, збережіть спершу чотири файли, які лекція показує лише шматками. Вони сховані нижче цілими. Читати
їх зараз не треба: лоадери пояснює частина 2, а форму й дію частина 3. У час читання ці блоки не входять. Ще два
потрібні файли лекція показує цілими в інших місцях: `routes.tsx` стоїть нижче в цій частині, у розділі «Сервер із
затримкою API», а `loaders.ts` на початку частини 2, у розділі «Лоадер: дані до рендеру». Збережіть зараз і їх. Якщо
ви лише читаєте лекцію, пропустіть цей крок.

<details><summary>Повний файл api.ts</summary>

Файл `spa/src/lab/f3-d02/api.ts`:

```ts
// Автори й книжки домашньої бібліотеки. Дані приходять з API за адресами /api/...
export type Author = { id: number; name: string; years: string }
export type Book = { id: number; title: string }

// GET-запит до API: повертає розібраний JSON або кидає помилку зі статусом відповіді.
export async function getJson<T>(path: string, signal?: AbortSignal): Promise<T> {
  const res = await fetch(path, { signal })
  if (!res.ok) throw new Error(`${path}: ${res.status}`)
  return (await res.json()) as T
}

// POST-запит до API з тілом JSON.
export async function postJson<T>(path: string, body: unknown, signal?: AbortSignal): Promise<T> {
  const res = await fetch(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
    signal,
  })
  if (!res.ok) throw new Error(`${path}: ${res.status}`)
  return (await res.json()) as T
}
```

</details>

<details><summary>Повний файл effect-pages.tsx</summary>

Файл `spa/src/lab/f3-d02/effect-pages.tsx`:

```tsx
import { useEffect, useState } from 'react'
import { Outlet, useParams } from 'react-router'
import { getJson, type Author, type Book } from './api'

// Батьківський екран: сам вантажить автора в ефекті
// і показує дочірній екран лише тоді, коли автор уже є.
export function AuthorWithEffect() {
  const { authorId } = useParams()
  const [author, setAuthor] = useState<Author | null>(null)
  useEffect(() => {
    let ignore = false
    getJson<Author>(`/api/authors/${authorId}`).then((a) => {
      if (!ignore) setAuthor(a)
    })
    return () => {
      ignore = true
    }
  }, [authorId])
  if (!author) return <p>Завантаження автора…</p>
  return (
    <article>
      <h1>{author.name}</h1>
      <p>{author.years}</p>
      <Outlet />
    </article>
  )
}

// Дочірній екран: так само сам вантажить книжки в ефекті.
export function BooksWithEffect() {
  const { authorId } = useParams()
  const [books, setBooks] = useState<Book[] | null>(null)
  useEffect(() => {
    let ignore = false
    getJson<Book[]>(`/api/authors/${authorId}/books`).then((b) => {
      if (!ignore) setBooks(b)
    })
    return () => {
      ignore = true
    }
  }, [authorId])
  if (!books) return <p>Завантаження книжок…</p>
  return (
    <ul className="books">
      {books.map((b) => (
        <li key={b.id}>{b.title}</li>
      ))}
    </ul>
  )
}

// Той самий батько, але <Outlet /> стоїть поза умовою:
// дочірній екран з'являється одразу й починає свій запит.
export function AuthorWithEffectOpen() {
  const { authorId } = useParams()
  const [author, setAuthor] = useState<Author | null>(null)
  useEffect(() => {
    let ignore = false
    getJson<Author>(`/api/authors/${authorId}`).then((a) => {
      if (!ignore) setAuthor(a)
    })
    return () => {
      ignore = true
    }
  }, [authorId])
  return (
    <article>
      {author ? (
        <>
          <h1>{author.name}</h1>
          <p>{author.years}</p>
        </>
      ) : (
        <p>Завантаження автора…</p>
      )}
      <Outlet />
    </article>
  )
}
```

</details>

<details><summary>Повний файл layout.tsx</summary>

Файл `spa/src/lab/f3-d02/layout.tsx`:

```tsx
import { NavLink, Outlet, useNavigation } from 'react-router'

// Каркас: шапка з авторами, індикатор переходу й місце для сторінки.
export function Layout() {
  const navigation = useNavigation()
  return (
    <>
      <header>
        <nav>
          <NavLink to="/" end>Головна</NavLink> <NavLink to="/authors/1">Леся Українка</NavLink>{' '}
          <NavLink to="/authors/2">Іван Франко</NavLink>
        </nav>
        {navigation.state !== 'idle' && <p role="status">Завантаження…</p>}
      </header>
      <main>
        <Outlet />
      </main>
    </>
  )
}

export function Home() {
  return <h1>Автори бібліотеки</h1>
}
```

</details>

<details><summary>Повний файл loader-pages.tsx</summary>

Файл `spa/src/lab/f3-d02/loader-pages.tsx`:

```tsx
import { useEffect, useState } from 'react'
import { Form, Outlet, useActionData, useLoaderData, useNavigation, useParams } from 'react-router'
import { getJson, type Book } from './api'
import type { addBookAction, authorLoader, booksLoader } from './loaders'

export function AuthorRoute() {
  const author = useLoaderData<typeof authorLoader>()
  return (
    <article>
      <h1>{author.name}</h1>
      <p>{author.years}</p>
      <Outlet />
    </article>
  )
}

export function BooksRoute() {
  const books = useLoaderData<typeof booksLoader>()
  const result = useActionData<typeof addBookAction>()
  const navigation = useNavigation()
  return (
    <>
      <ul className="books">
        {books.map((b) => (
          <li key={b.id}>{b.title}</li>
        ))}
      </ul>
      <Form method="post">
        <input name="title" aria-label="Назва" />
        <button>{navigation.state === 'submitting' ? 'Додаю…' : 'Додати'}</button>
      </Form>
      {result?.error && <p role="alert">{result.error}</p>}
    </>
  )
}

// Пастка: лоадер уже приніс книжки, а компонент вантажить їх ще раз в ефекті.
export function BooksRouteTwice() {
  const fromLoader = useLoaderData<typeof booksLoader>()
  const { authorId } = useParams()
  const [books, setBooks] = useState<Book[]>(fromLoader)
  useEffect(() => {
    let ignore = false
    getJson<Book[]>(`/api/authors/${authorId}/books`).then((b) => {
      if (!ignore) setBooks(b)
    })
    return () => {
      ignore = true
    }
  }, [authorId])
  return (
    <ul className="books">
      {books.map((b) => (
        <li key={b.id}>{b.title}</li>
      ))}
    </ul>
  )
}
```

</details>

Ось сам тест:

Файл `spa/src/lab/f3-d02/order.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d02/order.test.tsx --config src/lab/f3-d02/lab.config.ts --disable-console-intercept -t "ефекти"`:

```tsx
import { fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider, type RouteObject } from 'react-router'
import { test } from 'vitest'
import { effectRoutes, loaderRoutes } from './routes'
import { installFakeApi, log, now, resetClock } from './fake-api'

// Обгортка записує, коли React уперше рендерить сторінку автора й сторінку книжок.
function watchRenders(routes: RouteObject[]) {
  const author = routes[0].children![1]
  const books = author.children![0]
  for (const r of [author, books]) {
    const Inner = r.Component!
    r.Component = function Watched() {
      log.push(`${now()} мс: перший рендер ${Inner.name}`)
      return <Inner />
    }
  }
  return routes
}

for (const [name, routes] of [['ефекти', effectRoutes], ['лоадери', loaderRoutes]] as const) {
  test(name, async () => {
    installFakeApi({ author: 300, books: 500 })
    const router = createMemoryRouter(watchRenders(structuredClone2(routes)), { initialEntries: ['/'] })
    render(<RouterProvider router={router} />)
    await screen.findByRole('heading', { name: 'Автори бібліотеки' })
    resetClock()
    fireEvent.click(screen.getByRole('link', { name: 'Леся Українка' }))
    await screen.findByText('Камінний господар', {}, { timeout: 2000 })
    log.push(`${now()} мс: книжки на екрані`)
    console.log(`${name}:\n` + log.join('\n'))
  })
}

// Неглибока копія дерева, щоб обгортки не змінювали спільних об'єктів маршрутів.
function structuredClone2(routes: RouteObject[]): RouteObject[] {
  return routes.map((r) => ({ ...r, children: r.children && structuredClone2(r.children) }) as RouteObject)
}
```

У файлі два тести, по одному на кожне дерево маршрутів. Дерево `effectRoutes` бере компоненти з ефектами, а
`loaderRoutes` бере лоадери, про які розповідає частина 2. `createMemoryRouter` є маршрутизатором, який тримає історію
в масиві, як у вчорашніх тестах. Параметр `-t "ефекти"` просить Vitest запустити лише тест із цим словом у назві.
Другий тест, «лоадери», ви запустите в частині 2. Ось журнал, який друкує команда:
```text
ефекти:
20 мс: перший рендер AuthorWithEffect
20 мс: старт GET /api/authors/1
320 мс: відповідь GET /api/authors/1
330 мс: перший рендер BooksWithEffect
330 мс: старт GET /api/authors/1/books
830 мс: відповідь GET /api/authors/1/books
840 мс: книжки на екрані
```

Прочитаймо його по кроках.

| Час | Хто діє | Що відбувається |
|-----|---------|-----------------|
| 0 мс | людина | клацає посилання; маршрутизатор змінює адресу на `/authors/1` |
| 20 мс | React | рендерить `AuthorWithEffect`; автора ще немає, тому компонент повертає «Завантаження автора…» без `<Outlet />` |
| 20 мс | ефект батька | після того як React показав рендер на екрані, запускається ефект і починає запит автора; обидва рядки мають 20 мс, бо журнал округлює час до десятків |
| 320 мс | ефект батька | відповідь прийшла, `setAuthor` просить новий рендер |
| 330 мс | React | рендерить батька з автором; тепер у ньому є `<Outlet />`, і React уперше рендерить `BooksWithEffect` |
| 330 мс | ефект дитини | лише тепер починається запит книжок |
| 830–840 мс | ефект дитини | книжки прийшли, перелік з'являється на екрані |

Запит книжок не залежить від відповіді про автора: для нього потрібен лише номер автора з адреси, а номер відомий ще
до першого рендеру. Проте книжки почали вантажитися на 330-й мілісекунді, тобто тоді, коли закінчився запит автора.
Ця черга виникла тому, що компонент книжок узагалі не існував, поки батько чекав на свої дані. Ефект запускається
лише після того, як компонент з'явився на екрані, тому запит дитини не міг початися раніше.

Ви вже бачили таку чергу в лекції «Асинхронність», розділ «Разом чи по черзі: запит починається в момент виклику».
Там два `await` поспіль змусили другий запит чекати на перший, і лекція назвала такі запити **водоспадом**: незалежні
запити, що даремно чекають один одного. Між компонентами водоспад з'являється сам, без жодного `await` поспіль у
коді. Його причина в тому, що дочірній компонент починає свій запит лише після того, як батько отримав свої дані й
показав дитину. Документація React у главі `Build a React app from Scratch`, розділ `Data Fetching`, пише саме про
це: запити з компонентів призводять до мережевих водоспадів, тому радить завантажувати дані в лоадерах маршрутизатора.

## Що показав справжній браузер

У jsdom затримки задано числами в коді. У браузері до них додаються мережа, розмір бандла й сам рендер, тому ту саму
сторінку ми відкрили в Chrome. Для цього знадобилися дві речі: сервер, який відповідає на запити до API із затримкою,
і скрипт, який керує браузером і записує час.

### Сервер із затримкою API

Сервер віддає файли продакшн-збірки, тобто результату команди `vite build`. Запити до `/api/...` він обробляє сам:

Файл `spa/src/lab/f3-d02/lab-server.mjs`:

```js
// Сервер досліду: віддає зібраний застосунок і відповідає на запити /api/... через 500 мс.
// Запуск з теки spa: node src/lab/f3-d02/lab-server.mjs ПОРТ ТЕКА_ЗБІРКИ; тека збірки лежить поруч із цим файлом.
import { readFile } from 'node:fs/promises'
import { createServer } from 'node:http'
import { extname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { gzipSync } from 'node:zlib'

const [port, distName] = process.argv.slice(2)
const dist = fileURLToPath(new URL(`./${distName}/`, import.meta.url))
const DELAY = 500
const AUTHORS = {
  1: { id: 1, name: 'Леся Українка', years: '1871–1913' },
  2: { id: 2, name: 'Іван Франко', years: '1856–1916' },
}
const BOOKS = {
  1: [{ id: 11, title: 'Лісова пісня' }, { id: 12, title: 'Камінний господар' }, { id: 13, title: 'Бояриня' }],
  2: [{ id: 21, title: 'Захар Беркут' }, { id: 22, title: 'Украдене щастя' }],
}
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css' }
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

function api(path) {
  let m = path.match(/^\/api\/authors\/(\d+)$/)
  if (m && AUTHORS[m[1]]) return AUTHORS[m[1]]
  m = path.match(/^\/api\/authors\/(\d+)\/books$/)
  if (m && BOOKS[m[1]]) return BOOKS[m[1]]
  return undefined
}

createServer(async (req, res) => {
  const path = new URL(req.url, 'http://x').pathname
  if (path.startsWith('/api/')) {
    await sleep(DELAY) // затримка API: так довго «думає» справжній сервер
    const body = api(path)
    res.writeHead(body ? 200 : 404, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' })
    return res.end(JSON.stringify(body ?? { error: 'not found' }))
  }
  // Файл зі збірки або, якщо файла немає, index.html: правило односторінкового застосунку.
  let file = join(dist, path)
  let body
  try {
    body = await readFile(file)
  } catch {
    file = join(dist, 'index.html')
    body = await readFile(file)
  }
  if (path === '/') {
    file = join(dist, 'index.html')
    body = await readFile(file)
  }
  const headers = { 'Content-Type': TYPES[extname(file)] ?? 'application/octet-stream', 'Cache-Control': 'no-store' }
  if (/gzip/.test(req.headers['accept-encoding'] ?? '')) {
    body = gzipSync(body)
    headers['Content-Encoding'] = 'gzip'
  }
  res.writeHead(200, headers)
  res.end(body)
}).listen(Number(port))
```

Функція `api` шукає автора чи книжки за адресою запиту. Заголовок `Cache-Control: no-store` забороняє браузеру
зберігати відповідь, тому кожен перехід робить справжній запит. Що означають заголовки кешу, пояснювала лекція
«Проєкт: Vite, лінт, TypeScript». Решта сервера віддає файли так само, як `vite preview`: на будь-яку адресу без файла
він повертає сторінку застосунку, а скрипти стискає gzip, як це робить хостинг. Теку збірки сервер шукає поруч
із власним файлом: `import.meta.url` є адресою файла `lab-server.mjs`, а `fileURLToPath` перетворює адресу теки
поруч із ним на звичайний шлях.

Варіантів застосунку в досліді п'ять, і кожен ми зібрали в окрему теку. Варіант вибирає змінна оточення
`VITE_VARIANT`. Vite передає в код застосунку змінні, назва яких починається з `VITE_`, і код читає їх як
`import.meta.env.VITE_VARIANT`. Запис `VITE_VARIANT=effects` перед командою задає змінну лише для цієї команди.
Спершу збережіть файли `main.tsx` і `routes.tsx`, які стоять нижче в цьому розділі, а тоді зробіть п'ять збірок:

```bash
cd ~/Projects/goal2learn/spa
VITE_VARIANT=effects npx vite build src/lab/f3-d02 --config src/lab/f3-d02/lab.config.ts --outDir dist-effects
VITE_VARIANT=effects-open npx vite build src/lab/f3-d02 --config src/lab/f3-d02/lab.config.ts --outDir dist-effects-open
VITE_VARIANT=loaders npx vite build src/lab/f3-d02 --config src/lab/f3-d02/lab.config.ts --outDir dist-loaders
VITE_VARIANT=trap npx vite build src/lab/f3-d02 --config src/lab/f3-d02/lab.config.ts --outDir dist-trap
VITE_VARIANT=loaders VITE_FALLBACK=1 npx vite build src/lab/f3-d02 --config src/lab/f3-d02/lab.config.ts --outDir dist-loaders-fb
```

Кожна збірка має власний сервер на власному порту. Команда сервера не закінчується, доки ви не натиснете `Ctrl+C`, і
займає весь термінал. Усі п'ять серверів одразу не потрібні: частині 1 потрібен перший, частині 2 сервери на портах
4302, 4303 і 4305, а частині 3 сервер на порту 4304. Тому запускайте з теки `spa` лише той сервер, порт якого стоїть у
команді скрипта `measure.mjs`:

```bash
# частина 1: версія з ефектами
node src/lab/f3-d02/lab-server.mjs 4301 dist-effects
# частина 2: батько показує <Outlet /> одразу; лоадери; лоадери з HydrateFallback
node src/lab/f3-d02/lab-server.mjs 4302 dist-effects-open
node src/lab/f3-d02/lab-server.mjs 4303 dist-loaders
node src/lab/f3-d02/lab-server.mjs 4305 dist-loaders-fb
# частина 3: пастка
node src/lab/f3-d02/lab-server.mjs 4304 dist-trap
```

Що змінна вибирає, видно у файлі, з якого запускається застосунок:

Файл `spa/src/lab/f3-d02/main.tsx`:

```tsx
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { createBrowserRouter, type RouteObject } from 'react-router'
import { RouterProvider } from 'react-router/dom'
import { effectOpenRoutes, effectRoutes, loaderRoutes, trapRoutes } from './routes'

// Варіант вибирає змінна збірки VITE_VARIANT, щоб кожен жив у власній теці dist.
const variants: Record<string, RouteObject[]> = {
  effects: effectRoutes,
  'effects-open': effectOpenRoutes,
  loaders: loaderRoutes,
  trap: trapRoutes,
}
const routes = variants[import.meta.env.VITE_VARIANT ?? 'loaders']
if (import.meta.env.VITE_FALLBACK === '1') {
  routes[0].HydrateFallback = () => <p>Відкриваю бібліотеку…</p>
}
const router = createBrowserRouter(routes)

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <RouterProvider router={router} />
  </StrictMode>,
)
```

Об'єкт `variants` зіставляє назву варіанта з деревом маршрутів, а без змінної застосунок бере лоадери. Рядки з
`VITE_FALLBACK` розбирає частина 2, розділ «Перше відкриття сторінки». Самі дерева лежать у файлі `routes.tsx`:

Файл `spa/src/lab/f3-d02/routes.tsx`:

```tsx
import type { RouteObject } from 'react-router'
import { AuthorWithEffect, AuthorWithEffectOpen, BooksWithEffect } from './effect-pages'
import { Home, Layout } from './layout'
import { AuthorRoute, BooksRoute, BooksRouteTwice } from './loader-pages'
import { addBookAction, authorLoader, booksLoader } from './loaders'

// Ті самі адреси в чотирьох варіантах. Відрізняється лише маршрут /authors/:authorId.
function tree(author: RouteObject): RouteObject[] {
  return [{ path: '/', Component: Layout, children: [{ index: true, Component: Home }, author] }]
}

// Ефекти: дитина з'являється лише після даних батька.
export const effectRoutes = tree({
  path: 'authors/:authorId',
  Component: AuthorWithEffect,
  children: [{ index: true, Component: BooksWithEffect }],
})

// Ефекти, але батько показує <Outlet /> одразу.
export const effectOpenRoutes = tree({
  path: 'authors/:authorId',
  Component: AuthorWithEffectOpen,
  children: [{ index: true, Component: BooksWithEffect }],
})

// Лоадери.
export const loaderRoutes = tree({
  path: 'authors/:authorId',
  loader: authorLoader,
  Component: AuthorRoute,
  children: [{ index: true, loader: booksLoader, action: addBookAction, Component: BooksRoute }],
})

// Пастка: лоадер плюс ефект з тим самим запитом.
export const trapRoutes = tree({
  path: 'authors/:authorId',
  loader: authorLoader,
  Component: AuthorRoute,
  children: [{ index: true, loader: booksLoader, Component: BooksRouteTwice }],
})
```

Функція `tree` будує те саме дерево для всіх варіантів: каркас `Layout`, головну сторінку `Home` і маршрут автора,
який їй передали. Варіанти відрізняються лише маршрутом `/authors/:authorId`. Сьогодні в цій частині потрібен лише
перший, `effectRoutes`. Лоадери розбирає частина 2, а пастку частина 3.

Важлива деталь: затримка стоїть **на сервері**. Якби код застосунку чекав 500 мс через `setTimeout` перед тим, як
повернути вигадані дані, запиту в мережу не було б зовсім, і вкладка «Мережа» нічого б не показала. Уповільнення
мережі в Chrome теж нічого не змінило б, бо таймер у JavaScript не проходить через мережу.

### Уповільнена мережа

На вашому комп'ютері сервер стоїть поруч із браузером, тому мережа майже не забирає часу. Щоб наблизитися до телефона
на мобільному зв'язку, інструменти розробника Chrome уміють штучно уповільнювати мережу. У вкладці Network є список
Throttling із готовими наборами, і лекція «Мережа» вже згадувала його в розділі «Що ви побачите у вкладці «Мережа»».
Значення наборів ми взяли з коду самих інструментів розробника. Набір Slow 4G задає мінімальну затримку 562,5 мс,
швидкість завантаження 1,6 мегабіта за секунду й швидкість надсилання 0,75 мегабіта за секунду, обидві помножені на
0,9. Скрипт вмикає ті самі значення командою протоколу:

Частина файла `spa/src/lab/f3-d02/measure.mjs`, окремо не запускається:

```js
// Пресет Slow 4G з коду DevTools: затримка 562,5 мс, 1,6 Мбіт/с униз, 0,75 Мбіт/с угору, з коефіцієнтом 0,9.
const SLOW_4G = { offline: false, latency: 562.5, downloadThroughput: (1.6e6 / 8) * 0.9, uploadThroughput: (750e3 / 8) * 0.9 }
const NONE = { offline: false, latency: 0, downloadThroughput: -1, uploadThroughput: -1 }

const page = await openPage()
await page.send('Network.setCacheDisabled', { cacheDisabled: true })
await page.send('Page.addScriptToEvaluateOnNewDocument', { source: OBSERVER })
await page.send('Network.emulateNetworkConditions', net === 'slow' ? SLOW_4G : NONE)
```

Об'єкт `NONE` вимикає уповільнення, і скрипт бере його, коли в команді стоїть `none`. Функція `openPage` з файла
`cdp.mjs` відкриває нову вкладку, а команду `Page.addScriptToEvaluateOnNewDocument` розбирає наступний підрозділ.
Команда `Network.setCacheDisabled` робить те саме, що прапорець `Disable cache` у вкладці Network: браузер не бере
файлів зі збереженої копії. Команда `Network.emulateNetworkConditions` уповільнює мережу. Опис протоколу каже про
параметр `latency` важливу річ: це **мінімальна** затримка від надсилання запиту до отримання заголовків відповіді.
Тобто Chrome не додає 562,5 мс до кожного запиту, а лише не віддає відповідь раніше. Наш сервер і так думає 500 мс,
тому на запит до API уповільнення додає лише кілька десятків мілісекунд. Зате на великому файлі, як-от бандл,
повільний канал помітний дуже: це видно нижче. В описі протоколу цю команду позначено застарілою на користь новішої
пари команд, але вона працює, і для досліду цього досить.

### Що вимірює скрипт

**Часом до появи вмісту** ми називаємо проміжок від клацання на посилання до моменту, коли в документі є й ім'я
автора, і перелік книжок. Це наше власне визначення для сьогоднішнього досліду, а не стандартна метрика на кшталт LCP
з лекції «Збірка, перший викот і журнал вимірів». Щоб записати цей момент, скрипт до завантаження сторінки вставляє в
неї спостерігача за змінами документа:

Частина файла `spa/src/lab/f3-d02/measure.mjs`, окремо не запускається:

```js
// Скрипт у сторінці: записує кожну зміну видимого тексту й момент, коли є і автор, і книжки.
const OBSERVER = `
  window.__tl = []; let last = null;
  new MutationObserver(() => {
    const t = (document.getElementById('root')?.innerText ?? '').replace(/\\s+/g, ' ').trim();
    if (t !== last) { last = t; window.__tl.push([performance.now(), t]) }
    if (window.__ready === undefined && document.querySelector('main h1') && document.querySelector('ul.books li'))
      window.__ready = performance.now();
  }).observe(document, { subtree: true, childList: true, characterData: true });`
```

Команда `Page.addScriptToEvaluateOnNewDocument` з попереднього шматка просить браузер виконувати цей рядок у кожній
новій сторінці раніше за її власні скрипти. `MutationObserver` є API браузера, яке викликає функцію щоразу, коли
змінюється дерево документа. Функція записує в масив `window.__tl` час і весь видимий текст сторінки, тобто те, що
бачила людина, а коли в `<main>` вперше є і заголовок, і пункт переліку, записує цей час у `window.__ready`.
`performance.now()` повертає мілісекунди від початку завантаження сторінки. Спостерігач бачить зміну документа, а не
намальований кадр, тому справжня поява на екрані може відставати ще на один кадр, тобто приблизно на 16 мс.
Для переходу скрипт відкриває головну сторінку, чекає, поки вона завантажиться, і клацає посилання:

Частина файла `spa/src/lab/f3-d02/measure.mjs`, окремо не запускається:

```js
    t0 = await page.evaluate(`(() => { window.__tl.length = 0; window.__ready = undefined;
      performance.clearResourceTimings(); const t = performance.now();
      [...document.querySelectorAll('a')].find((a) => a.textContent === 'Леся Українка').click(); return t })()`)
    await waitReady()
```

Після появи вмісту скрипт читає з браузера `performance.getEntriesByType('resource')`. Це записи Resource Timing,
тобто початок і кінець кожного запиту, які браузер веде сам. Скрипт малює з них смужки так само, як це робить
стовпчик Waterfall у вкладці Network: один знак `█` означає 100 мс. Кожен варіант ми запускали п'ять разів поспіль і
наводимо всі п'ять чисел і медіану, тобто середнє за порядком значення, як у лекції «Збірка, перший викот і журнал
вимірів», розділ «Замір: три прогони й медіана».

Повністю скрипт виглядає так:

Файл `spa/src/lab/f3-d02/measure.mjs`, запуск з теки `spa`: `node src/lab/f3-d02/measure.mjs effects 4301 nav slow 5`:

```js
// Час до появи вмісту й водоспад запитів у Chrome без вікна.
// Запуск з теки spa: node src/lab/f3-d02/measure.mjs ВАРІАНТ ПОРТ cold|nav slow|none [повторів]
import { openPage } from './cdp.mjs'

const [variant, port, kind, net, runsArg] = process.argv.slice(2)
const runs = Number(runsArg ?? 5)
const origin = `http://localhost:${port}`

// Скрипт у сторінці: записує кожну зміну видимого тексту й момент, коли є і автор, і книжки.
const OBSERVER = `
  window.__tl = []; let last = null;
  new MutationObserver(() => {
    const t = (document.getElementById('root')?.innerText ?? '').replace(/\\s+/g, ' ').trim();
    if (t !== last) { last = t; window.__tl.push([performance.now(), t]) }
    if (window.__ready === undefined && document.querySelector('main h1') && document.querySelector('ul.books li'))
      window.__ready = performance.now();
  }).observe(document, { subtree: true, childList: true, characterData: true });`

// Пресет Slow 4G з коду DevTools: затримка 562,5 мс, 1,6 Мбіт/с униз, 0,75 Мбіт/с угору, з коефіцієнтом 0,9.
const SLOW_4G = { offline: false, latency: 562.5, downloadThroughput: (1.6e6 / 8) * 0.9, uploadThroughput: (750e3 / 8) * 0.9 }
const NONE = { offline: false, latency: 0, downloadThroughput: -1, uploadThroughput: -1 }

const page = await openPage()
await page.send('Network.setCacheDisabled', { cacheDisabled: true })
await page.send('Page.addScriptToEvaluateOnNewDocument', { source: OBSERVER })
await page.send('Network.emulateNetworkConditions', net === 'slow' ? SLOW_4G : NONE)

async function waitReady() {
  for (let i = 0; i < 200; i++) {
    const r = await page.evaluate('window.__ready')
    if (typeof r === 'number') return
    await page.sleep(50)
  }
  throw new Error('вміст не з’явився')
}

const results = []
let detail
for (let run = 0; run < runs; run++) {
  let t0 = 0
  if (kind === 'cold') {
    await page.send('Page.navigate', { url: `${origin}/authors/1` })
    await waitReady()
  } else {
    await page.send('Page.navigate', { url: `${origin}/` })
    await page.sleep(net === 'slow' ? 4000 : 800)
    t0 = await page.evaluate(`(() => { window.__tl.length = 0; window.__ready = undefined;
      performance.clearResourceTimings(); const t = performance.now();
      [...document.querySelectorAll('a')].find((a) => a.textContent === 'Леся Українка').click(); return t })()`)
    await waitReady()
  }
  await page.sleep(Number(process.env.AFTER ?? 300)) // пастці треба дочекатися другого запиту
  const info = JSON.parse(await page.evaluate(`JSON.stringify({ ready: window.__ready, tl: window.__tl,
    res: performance.getEntriesByType('resource').map((e) => [new URL(e.name).pathname, e.startTime, e.responseEnd]),
    nav: performance.getEntriesByType('navigation').map((e) => ['документ ' + location.pathname, 0, e.responseEnd]) })`))
  results.push(Math.round(info.ready - t0))
  detail = { ...info, t0 }
}

const sorted = [...results].sort((a, b) => a - b)
console.log(`${variant} ${kind} ${net}: час до вмісту, мс: ${results.join(', ')}; медіана ${sorted[Math.floor(runs / 2)]}`)
// Водоспад останнього повтору: один знак означає 100 мс від початку відліку.
const rows = (kind === 'cold' ? detail.nav : []).concat(detail.res).filter(([p]) => !p.endsWith('.svg'))
for (const [path, start, end] of rows) {
  const s = Math.max(0, start - detail.t0)
  const e = end - detail.t0
  const bar = ' '.repeat(Math.round(s / 100)) + '█'.repeat(Math.max(1, Math.round((e - s) / 100)))
  console.log(`  ${path.padEnd(22)} ${String(Math.round(s)).padStart(5)}–${String(Math.round(e)).padEnd(5)} ${bar}`)
}
console.log('  що бачила людина:')
for (const [t, text] of detail.tl) console.log(`  ${String(Math.round(t - detail.t0)).padStart(5)} мс: ${text || '(порожньо)'}`)
await page.close()
```

- Перші аргументи команди називають варіант, порт сервера, вид заміру (`nav` для переходу, `cold` для першого
  відкриття) і мережу (`slow` для Slow 4G, `none` без уповільнення). Останній аргумент задає кількість повторів.
- Функція `waitReady` кожні 50 мс питає сторінку, чи записано вже `window.__ready`, і здається через 10 секунд.
- Для першого відкриття скрипт одразу відкриває `/authors/1` і рахує час від початку завантаження сторінки, тобто
  `t0` лишається нулем.
- Після кожного повтору скрипт чекає ще 300 мс, а змінна `AFTER` подовжує це очікування. Пастці в частині 3 це
  знадобиться.
- Наприкінці скрипт друкує всі числа й медіану, смужки запитів останнього повтору й те, що бачила людина.

Клієнт протоколу `cdp.mjs` такий самий, як у лекції «Маршрути»: він відкриває вкладку, надсилає команди й підписує
функції на події браузера.

Файл `spa/src/lab/f3-d02/cdp.mjs`:

```js
// Мінімальний клієнт протоколу інструментів розробника Chrome для скриптів цієї лабораторії.
// Chrome треба запустити заздалегідь:
// google-chrome --headless=new --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-lab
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

### Перехід зі сторінки на сторінку

Ось що надрукував скрипт `measure.mjs` для переходу з головної на сторінку автора у версії з ефектами, на
продакшн-збірці, з уповільненням Slow 4G:

```text
$ node src/lab/f3-d02/measure.mjs effects 4301 nav slow 5
effects nav slow: час до вмісту, мс: 1155, 1149, 1146, 1150, 1144; медіана 1149
  /api/authors/1             3–576   ██████
  /api/authors/1/books     577–1142        ██████
  що бачила людина:
      3 мс: Головна Леся Українка Іван Франко Завантаження автора…
    577 мс: Головна Леся Українка Іван Франко Леся Українка 1871–1913 Завантаження книжок…
   1144 мс: Головна Леся Українка Іван Франко Леся Українка 1871–1913 Лісова пісня Камінний господар Бояриня
```

Смужки стоять сходинкою: запит книжок почався на 577-й мілісекунді, через 1 мс після кінця запиту автора. Людина
бачила три стани. Спершу шапку й «Завантаження автора…», потім автора й «Завантаження книжок…», і лише через 1,14
секунди всю сторінку.

Те саме у вкладці Network побачите й ви, коли відкриєте сторінку в Chrome, виберете Slow 4G у списку Throttling і
клацнете посилання. Самої вкладки ми не бачили, бо браузер працював без вікна. Але за документацією Chrome вона малює
в стовпчику Waterfall смужки тих самих запитів, чиї часи браузер віддав скрипту: смужка книжок почнеться там, де
закінчилася смужка автора. Лекція «Інструменти браузера», розділ «Один запит за кроками», пояснює, як читати такі
сходинки.

### Без уповільнення і з першим відкриттям

Ми повторили заміри без уповільнення, а також для першого відкриття сторінки, коли людина вписує адресу
`/authors/1` і браузер вантажить документ, бандл і дані з нуля. Ось усі медіани для версії з ефектами, кожна з п'яти
запусків на продакшн-збірці:

| Що міряли | Без уповільнення | Slow 4G |
|-----------|------------------|---------|
| перехід посиланням | 1013 мс | 1149 мс |
| перше відкриття `/authors/1` | 1040 мс | 2853 мс |

Перше відкриття з уповільненням варто показати цілком:

```text
$ node src/lab/f3-d02/measure.mjs effects 4301 cold slow 5
effects cold slow: час до вмісту, мс: 2876, 2858, 2845, 2853, 2847; медіана 2853
  документ /authors/1        0–571   ██████
  /assets/index-DgQPCMsH.js   576–1696        ███████████
  /api/authors/1          1705–2271                   ██████
  /api/authors/1/books    2273–2846                         ██████
  що бачила людина:
    577 мс: (порожньо)
   1704 мс: Головна Леся Українка Іван Франко Завантаження автора…
   2272 мс: Головна Леся Українка Іван Франко Леся Українка 1871–1913 Завантаження книжок…
   2847 мс: Головна Леся Українка Іван Франко Леся Українка 1871–1913 Лісова пісня Камінний господар Бояриня
```

Тут чотири сходинки, і кожна чекає на попередню. Документ потрібен, щоб дізнатися про скрипт. Скрипт потрібен, щоб
React відрендерив батька. Батько потрібен, щоб з'явилася дитина. Перші дві сходинки неминучі для будь-якого
односторінкового застосунку, а остання є саме тим водоспадом, від якого позбавляють лоадери. Бандл займає 319 КБ, а
після gzip 100 КБ. На каналі 180 КБ за секунду його завантаження разом із мінімальною затримкою зайняло 1,1 секунди.
Тому на першому відкритті повільна мережа важить найбільше.

## Що винести з частини 1

- Дочірній компонент починає запит в ефекті лише після того, як батько отримав дані й показав дитину, тому незалежні
  запити стають у чергу.
- Таку чергу незалежних запитів називають водоспадом, і між компонентами вона з'являється без жодного `await` поспіль.
- Затримку для досліду ставлять на сервері, бо таймер у коді застосунку не проходить через мережу.
- Набір Slow 4G задає мінімальну затримку, а не додає її до кожного запиту, тому найбільше він сповільнює бандл.
- Час до появи вмісту в досліді визначено власним спостерігачем `MutationObserver`.
- На першому відкритті документ, бандл, батько й дитина дають чотири сходинки, і лише остання є водоспадом даних.

## Зупинка після частини 1: перевірте себе

**1. Чому запит книжок почався лише на 330-й мілісекунді, хоча номер автора відомий одразу?**

<details><summary>Відповідь</summary>

Поки автора немає, батько не рендерить `<Outlet />`, тому компонента книжок не існує, і його ефект не може
запуститися.

</details>

**2. Чому затримку API в досліді задано на сервері, а не через `setTimeout` у коді застосунку?**

<details><summary>Відповідь</summary>

Таймер у коді не робить мережевого запиту, тому вкладка «Мережа» нічого не показала б, а уповільнення мережі в Chrome
на нього не діяло б.

</details>

**3. Чому на першому відкритті з уповільненням повільна мережа важить найбільше?**

<details><summary>Відповідь</summary>

Бандл у 100 КБ після стиснення на повільному каналі вантажиться понад секунду, і лише після нього React може почати
рендер.

</details>

## Частина 2 з 3. Лоадери

Перша частина показала водоспад, який дають вкладені ефекти. Ця частина переносить завантаження в лоадери маршрутів і
міряє ту саму сторінку знову. Далі ви побачите, що бачить людина, поки лоадери працюють, як лоадер скасовує запит і як
він повідомляє, що запису немає.

Перш ніж читати далі, відкрийте теорію цієї частини й запишіть свою відповідь на загадку «Що на екрані через 150 і 350
мс». Усе потрібне для неї сказано в її умові, а ця частина лекції відповідь називає.

## Лоадер: дані до рендеру

**Лоадер** є функцією в об'єкті маршруту, яку маршрутизатор викликає, коли людина переходить на адресу цього маршруту,
і робить це до рендеру його компонента. Що лоадер поверне, те компонент отримає хуком `useLoaderData`. Сторінка
`Data Loading` документації React Router каже саме це: коли людина переходить між маршрутами, лоадери викликаються
раніше, ніж рендериться компонент маршруту.

Ось ті самі два екрани з лоадерами. Функції лоадерів лежать в окремому файлі:

Файл `spa/src/lab/f3-d02/loaders.ts`:

```ts
import { data, type ActionFunctionArgs, type LoaderFunctionArgs } from 'react-router'
import { getJson, postJson, type Author, type Book } from './api'

// Лоадер батька: маршрутизатор викликає його до рендеру сторінки автора.
export async function authorLoader({ params, request }: LoaderFunctionArgs) {
  return getJson<Author>(`/api/authors/${params.authorId}`, request.signal)
}

// Лоадер дитини: приносить книжки автора.
export async function booksLoader({ params, request }: LoaderFunctionArgs) {
  return getJson<Book[]>(`/api/authors/${params.authorId}/books`, request.signal)
}

// Дія дитини: обробляє надіслану форму «Додати книжку».
export async function addBookAction({ params, request }: ActionFunctionArgs) {
  const form = await request.formData()
  const title = String(form.get('title') ?? '').trim()
  if (title === '') {
    return data({ error: 'Впишіть назву книжки' }, { status: 400 })
  }
  await postJson(`/api/authors/${params.authorId}/books`, { title }, request.signal)
  return null
}
```

Пройдімо рядками:

- `LoaderFunctionArgs` є типом аргументу лоадера. Маршрутизатор передає лоадеру один об'єкт, і з нього тут узято два
  поля.
- `params` містить параметри шляху, ті самі, що компонент отримав би з `useParams`. Для адреси `/authors/1` поле
  `params.authorId` дорівнює рядку `"1"`.
- `request` є об'єктом `Request` з Fetch API, тобто описом запиту на нову адресу. Учора лоадер-охоронець брав із нього
  `request.url`. Сьогодні знадобилося інше поле, `request.signal`. Це сигнал скасування, такий самий, як у лекції
  «Мережа», розділ «`AbortController` і `AbortSignal`: як зупинити роботу». Маршрутизатор подає цей сигнал, коли
  перехід скасовано, а лоадер передає його у `fetch`. Що це дає, покаже розділ «Людина передумала».
- Лоадер повертає проміс із даними. Маршрутизатор чекає на нього сам, тому `async` і `return` достатньо.
- Функцію `addBookAction` наприкінці файла розбирає частина 3, розділ «Дія: форма маршрутизатора».

Компоненти тепер не мають ні стану, ні ефектів. Ось вони в спрощеному вигляді: у файлі лабораторії
`loader-pages.tsx` компонент `BooksRoute` ще має форму додавання книжки, яку розбирає частина 3, а наприкінці файла
лежить ще один компонент для пастки:

Уривок, окремо не запускається:

```tsx
import { Outlet, useLoaderData } from 'react-router'
import type { authorLoader, booksLoader } from './loaders'

export function AuthorRoute() {
  const author = useLoaderData<typeof authorLoader>()
  return (
    <article>
      <h1>{author.name}</h1>
      <p>{author.years}</p>
      <Outlet />
    </article>
  )
}

export function BooksRoute() {
  const books = useLoaderData<typeof booksLoader>()
  return (
    <ul className="books">
      {books.map((b) => (
        <li key={b.id}>{b.title}</li>
      ))}
    </ul>
  )
}
```

`useLoaderData` повертає дані лоадера **свого** маршруту. `AuthorRoute` отримує автора, а `BooksRoute` отримує книжки,
хоча обидва компоненти рендеряться на одній сторінці. Перевірки `if (!author)` більше немає: коли React рендерить
компонент, дані вже є. Запис `<typeof authorLoader>` розбирає розділ «Типи даних лоадера» нижче.

Лишилося пов'язати лоадери з маршрутами в дереві. У файлі `routes.tsx` з частини 1 це дерево будує функція `tree`, а
тут його розгорнуто й показано без дії, про яку частина 3:

Уривок, окремо не запускається:

```tsx
import type { RouteObject } from 'react-router'
import { Home, Layout } from './layout'
import { AuthorRoute, BooksRoute } from './loader-pages'
import { authorLoader, booksLoader } from './loaders'

export const loaderRoutes: RouteObject[] = [
  {
    path: '/',
    Component: Layout,
    children: [
      { index: true, Component: Home },
      {
        path: 'authors/:authorId',
        loader: authorLoader,
        Component: AuthorRoute,
        children: [{ index: true, loader: booksLoader, Component: BooksRoute }],
      },
    ],
  },
]
```

Поле `loader` ви бачили вчора в таблиці полів об'єкта маршруту. Кожен маршрут отримує власний лоадер, тому кожен
екран і далі відповідає лише за свої дані, як і з ефектами.

### Чому лоадери в окремому файлі

Спершу ми написали лоадери в тому самому файлі, що й компоненти. Лінт проєкту, який ви налаштували у фазі 0, на це
поскаржився. Ми відтворили це в окремому файлі:

Файл `spa/src/lab/f3-d02/lint-mixed.tsx`, запуск з теки `spa`: `npx eslint src/lab/f3-d02/lint-mixed.tsx`:

```tsx
// Перевірка лінту: лоадери лежать у тому самому файлі, що й компонент.
import { Outlet, useLoaderData, type LoaderFunctionArgs } from 'react-router'
import { getJson, type Author, type Book } from './api'

export async function authorLoader({ params, request }: LoaderFunctionArgs) {
  return getJson<Author>(`/api/authors/${params.authorId}`, request.signal)
}

export async function booksLoader({ params, request }: LoaderFunctionArgs) {
  return getJson<Book[]>(`/api/authors/${params.authorId}/books`, request.signal)
}

export function AuthorRoute() {
  const author = useLoaderData<typeof authorLoader>()
  return (
    <article>
      <h1>{author.name}</h1>
      <Outlet />
    </article>
  )
}
```

```text
…/spa/src/lab/f3-d02/lint-mixed.tsx
  5:23  error  Fast refresh only works when a file only exports components. Use a new file to share constants or functions between components  react-refresh/only-export-components
  9:23  error  Fast refresh only works when a file only exports components. Use a new file to share constants or functions between components  react-refresh/only-export-components

✖ 2 problems (2 errors, 0 warnings)
```

ESLint друкує повний шлях до файла, і його початок ми замінили на `…/spa`. Числа `5:23` і `9:23` означають рядок і
символ: там стоять назви двох лоадерів.

Правило `react-refresh/only-export-components` стежить за швидким оновленням у режимі розробки, тобто за тим, як Vite
підміняє змінений компонент без перезавантаження сторінки. Підміна працює лише для файлів, які експортують тільки
компоненти. Тому лоадери й дії кладуть в окремий файл, а компоненти імпортують із нього лише тип. Запис
`import type { authorLoader } from './loaders'` бере тільки тип функції: у зібраному коді цього імпорту не буде.

### Той самий журнал із лоадерами

У файлі `order.test.tsx` із частини 1 є ще один тест, для другого дерева, `loaderRoutes`. Запустіть його з теки `spa`:

```bash
npx vitest run src/lab/f3-d02/order.test.tsx --config src/lab/f3-d02/lab.config.ts --disable-console-intercept -t "лоадери"
```

```text
лоадери:
0 мс: старт GET /api/authors/1
0 мс: старт GET /api/authors/1/books
300 мс: відповідь GET /api/authors/1
500 мс: відповідь GET /api/authors/1/books
510 мс: перший рендер AuthorRoute
510 мс: перший рендер BooksRoute
530 мс: книжки на екрані
```

| Час | Хто діє | Що відбувається |
|-----|---------|-----------------|
| 0 мс | людина | клацає посилання |
| 0 мс | маршрутизатор | зіставляє `/authors/1` з деревом, отримує ланцюжок «каркас, автор, книжки» і викликає обидва лоадери; каркас лоадера не має |
| 300 мс | лоадер автора | дані автора готові, але маршрутизатор ще чекає |
| 500 мс | лоадер книжок | готові всі лоадери ланцюжка |
| 510–530 мс | React | рендерить автора й книжки одним разом, уже з даними |

Обидва запити почалися на нульовій мілісекунді, у момент клацання, і жоден компонент ще не рендерився. Маршрутизатор
дочекався найповільнішого лоадера й лише тоді показав сторінку. Так поводиться `Promise.all` з лекції «Асинхронність»:
він чекає на всі проміси, тож загальний час дорівнює найдовшому з них. Тому сторінка з'явилася на 530-й мілісекунді,
а не на 840-й, і різниця майже дорівнює затримці автора, тобто тим 300 мс, які ефекти ставили в чергу перед
книжками.

Учора ви бачили той самий одночасний запуск із неприємного боку: лоадер нотаток почав роботу раніше, ніж охоронець
вирішив перенаправити людину. Сьогодні та сама поведінка прибирає водоспад.

### Що показав браузер із лоадерами

Той самий скрипт `measure.mjs` для версії з лоадерами, на продакшн-збірці, з уповільненням Slow 4G:

```text
$ node src/lab/f3-d02/measure.mjs loaders 4303 nav slow 5
loaders nav slow: час до вмісту, мс: 591, 581, 581, 581, 580; медіана 581
  /api/authors/1             2–569   ██████
  /api/authors/1/books       2–577   ██████
  що бачила людина:
      5 мс: Головна Леся Українка Іван Франко Завантаження… Автори бібліотеки
    580 мс: Головна Леся Українка Іван Франко Леся Українка 1871–1913 Лісова пісня Камінний господар Бояриня Додати
```

Тепер смужки стоять одна під одною й починаються на другій мілісекунді. У вкладці Network ви побачите те саме: два
запити до API починаються одночасно, а не сходинкою. Цього ми теж не бачили у вікні, а вивели з тих самих часів
запитів. Слово «Додати» в кінці тексту належить формі, яку розбирає частина 3 в розділі «Дія: форма маршрутизатора».
Рядок «Завантаження…» в шапці з'являється завдяки хуку `useNavigation`, про нього йдеться далі в цій частині, у
розділі «Що бачить людина, поки лоадери працюють».

Ось усі медіани разом, кожна з п'яти запусків на продакшн-збірці в `chrome-headless-shell` 158:

| Що міряли | Ефекти | Лоадери |
|-----------|--------|---------|
| перехід посиланням, без уповільнення | 1013 мс | 506 мс |
| перехід посиланням, Slow 4G | 1149 мс | 581 мс |
| перше відкриття `/authors/1`, без уповільнення | 1040 мс | 533 мс |
| перше відкриття `/authors/1`, Slow 4G | 2853 мс | 2286 мс |

У практиці дня числа для Slow 4G будуть іншими: у нашому запуску 1208 мс з ефектами й 609 мс з лоадерами. Там інша
сторінка, з річчю напрокат і відгуками, і час рахує секундомір у самому застосунку. Тому порівнюйте між собою лише
дві версії одного заміру, а не мілісекунди лекції й практики.

У кожному рядку лоадери виграли приблизно одну затримку API, тобто ті 500–570 мс, на які ефекти ставили книжки в
чергу за автором. На першому відкритті з уповільненням виграш той самий у мілісекундах, але менший у частках, бо
більшу частину часу забирають документ і бандл:

```text
$ node src/lab/f3-d02/measure.mjs loaders 4303 cold slow 5
loaders cold slow: час до вмісту, мс: 2302, 2288, 2286, 2280, 2284; медіана 2286
  документ /authors/1        0–573   ██████
  /assets/index-DtRksP3p.js   578–1697        ███████████
  /api/authors/1          1703–2272                   ██████
  /api/authors/1/books    1703–2281                   ██████
  що бачила людина:
    580 мс: (порожньо)
   2284 мс: Головна Леся Українка Іван Франко Леся Українка 1871–1913 Лісова пісня Камінний господар Бояриня Додати
```

Запити до API почалися лише на 1703-й мілісекунді, після бандла. Лоадери живуть у бандлі, тому маршрутизатор не може
викликати їх раніше, ніж браузер завантажив і виконав скрипт. Допис у блозі React про завершення Create React App,
розділ `Data Fetching`, описує кращий випадок, коли дані вантажаться паралельно із завантаженням коду. Для цього код
сторінки виносять в окремий файл, а маршрутизатор отримує його лише під час переходу. Тоді запит даних і
завантаження коду сторінки можуть іти одночасно. React Router дає таку можливість властивістю `lazy` об'єкта маршруту,
а ви познайомитеся з нею у фазі 5, у день про розділення коду. Сьогодні ми цього не перевіряли.

### Водоспад робить умова, а не ефект

Чесно скажемо ще одне. Водоспад у версії з ефектами з'явився через рядок `if (!author) return <p>Завантаження
автора…</p>`: поки автора немає, батько не рендерить `<Outlet />`, і дитина не існує. Ми зібрали третій варіант, де
батько показує `<Outlet />` одразу, а замість імені поки пише «Завантаження автора…». Це компонент
`AuthorWithEffectOpen`, він стоїть у кінці файла `effect-pages.tsx`, який ви зберегли в частині 1. Дитина з'являється
в першому ж рендері й починає свій запит одночасно з батьком:

```text
$ node src/lab/f3-d02/measure.mjs effects-open 4302 nav slow 5
effects-open nav slow: час до вмісту, мс: 590, 580, 583, 586, 579; медіана 583
  /api/authors/1/books       3–569   ██████
  /api/authors/1             3–578   ██████
  що бачила людина:
      2 мс: Головна Леся Українка Іван Франко Завантаження автора… Завантаження книжок…
    570 мс: Головна Леся Українка Іван Франко Завантаження автора… Лісова пісня Камінний господар Бояриня
    579 мс: Головна Леся Українка Іван Франко Леся Українка 1871–1913 Лісова пісня Камінний господар Бояриня
```

За часом цей варіант не гірший за лоадери: 583 мс проти 581 мс, а на першому відкритті з уповільненням 2287 мс проти
2286 мс. Чому ж тоді варто обрати лоадери? Подивіться на те, що бачила людина. Протягом 9 мс на екрані були книжки без
автора, а до того два різні повідомлення про завантаження. У вашому запуску обидві відповіді можуть прийти разом, і
тоді рядка з книжками без автора не буде. Чим більше вкладених екранів, тим більше таких проміжних станів, і кожен
компонент сам відповідає за свої гонки й скасування. Крім того, щоб уникнути водоспаду з ефектами,
треба пам'ятати, що жоден батько не може ховати `<Outlet />`, поки чекає. Перша ж така умова, дописана через місяць,
поверне сходинку. Лоадер не залежить від того, що рендерить батько: маршрутизатор знає всі лоадери ланцюжка з дерева
маршрутів і запускає їх у момент переходу. Сторінка з'являється одним разом, коли готові всі дані. А далі в цій лекції
ви побачите, що лоадер ще й сам скасовує застарілі запити й сам оновлює дані після дії.

## Що бачить людина, поки лоадери працюють

З ефектами людина одразу бачить нову сторінку з повідомленням «Завантаження…». З лоадерами маршрутизатор не рендерить
нової сторінки, поки дані не готові. Що тоді на екрані?

Ми перевірили це в jsdom тим самим деревом `loaderRoutes`. Тест клацає посилання й кожні 200 мс друкує стан переходу,
адресу, рядок у шапці, клас посилання й текст у `<main>`:

Файл `spa/src/lab/f3-d02/pending.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d02/pending.test.tsx --config src/lab/f3-d02/lab.config.ts --disable-console-intercept`:

```tsx
import { fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { test } from 'vitest'
import { loaderRoutes } from './routes'
import { installFakeApi, now, resetClock } from './fake-api'

test('що на екрані, поки лоадери працюють', async () => {
  installFakeApi({ author: 300, books: 500 })
  const router = createMemoryRouter(loaderRoutes, { initialEntries: ['/'] })
  render(<RouterProvider router={router} />)
  await screen.findByRole('heading', { name: 'Автори бібліотеки' })
  resetClock()
  fireEvent.click(screen.getByRole('link', { name: 'Леся Українка' }))
  // Кожні 200 мс дивимося на стан переходу, адресу, шапку й вміст <main>.
  for (let i = 0; i < 4; i++) {
    await new Promise((r) => setTimeout(r, i === 0 ? 100 : 200))
    const nav = router.state.navigation
    const link = screen.getByRole('link', { name: 'Леся Українка' })
    console.log(
      `${now()} мс: ${nav.state.padEnd(7)} | navigation.location ${nav.location?.pathname ?? '—'} | адреса ${router.state.location.pathname}`,
      `| шапка: ${screen.queryByRole('status')?.textContent ?? '—'} | клас посилання: "${link.className}"`,
      `| main: ${document.querySelector('main')?.textContent}`,
    )
  }
})
```

```text
120 мс: loading | navigation.location /authors/1 | адреса / | шапка: Завантаження… | клас посилання: "pending" | main: Автори бібліотеки
330 мс: loading | navigation.location /authors/1 | адреса / | шапка: Завантаження… | клас посилання: "pending" | main: Автори бібліотеки
530 мс: idle    | navigation.location — | адреса /authors/1 | шапка: — | клас посилання: "active" | main: Леся Українка1871–1913Лісова пісняКамінний господарДодати
730 мс: idle    | navigation.location — | адреса /authors/1 | шапка: — | клас посилання: "active" | main: Леся Українка1871–1913Лісова пісняКамінний господарДодати
```

Поки лоадери працювали, на екрані лишалася **стара** сторінка «Автори бібліотеки», а поточна адреса маршрутизатора
лишалася `/`. Нова адреса жила окремо, у полі `navigation.location`. Коли всі лоадери закінчили, адреса змінилася,
стара сторінка зникла, а нова з'явилася одразу з даними. Посібник Address Book у документації React Router описує
це так: маршрутизатор лишає стару сторінку, поки вантажаться дані наступної.

Людина при цьому клацнула посилання й пів секунди не бачить жодної зміни. Тому їй треба показати, що перехід триває.
Це роблять двома способами.

**Загальний індикатор через `useNavigation`.** Хук повертає об'єкт поточного переходу. Його поле `state` має одне з
трьох значень: `idle`, коли нічого не відбувається, `loading`, коли маршрутизатор чекає лоадерів, і `submitting`,
коли працює дія. Наш каркас показує рядок у шапці:

Частина файла `spa/src/lab/f3-d02/layout.tsx`, окремо не запускається:

```tsx
import { NavLink, Outlet, useNavigation } from 'react-router'

// Каркас: шапка з авторами, індикатор переходу й місце для сторінки.
export function Layout() {
  const navigation = useNavigation()
  return (
    <>
      <header>
        <nav>
          <NavLink to="/" end>Головна</NavLink> <NavLink to="/authors/1">Леся Українка</NavLink>{' '}
          <NavLink to="/authors/2">Іван Франко</NavLink>
        </nav>
        {navigation.state !== 'idle' && <p role="status">Завантаження…</p>}
      </header>
      <main>
        <Outlet />
      </main>
    </>
  )
}
```

Атрибут `role="status"` каже програмі читання з екрана, що в цьому елементі з'являються повідомлення про стан, і вона
прочитає їх уголос. У виводі тесту рядок «Завантаження…» стоїть у шапці, поки `state` дорівнює `loading`.

**Місцевий індикатор через `NavLink`.** Учора `NavLink` додавав клас `active` посиланню на поточну сторінку. Під час
переходу він додає посиланню, на яке клацнули, клас `pending`. У виводі видно обидва: спершу `pending`, після переходу
`active`. CSS може, наприклад, зробити таке посилання сірим.

### Перше відкриття сторінки

Під час переходу на екрані лишається стара сторінка. А коли людина відкриває `/authors/1` з нуля, старої сторінки
немає. Маршрутизатор однаково чекає лоадерів, а React до того нічого не рендерить. Браузерний замір вище показав це
рядком `580 мс: (порожньо)`: до 2284-ї мілісекунди сторінка була білою, хоча бандл завантажився вже до 1697-ї.
Порожньо було навіть у шапці, бо маршрутизатор чекає всіх лоадерів ланцюжка, а каркас входить у цей ланцюжок.

Учора тест повідомляв `No HydrateFallback element provided to render during initial hydration`. Тепер видно, про що
це попередження. Поле `HydrateFallback` об'єкта маршруту задає компонент, який маршрутизатор показує на першому
відкритті, поки працюють лоадери. Ми додали його кореневому маршруту і зібрали ще один варіант:

Частина файла `spa/src/lab/f3-d02/main.tsx`, окремо не запускається:

```tsx
if (import.meta.env.VITE_FALLBACK === '1') {
  routes[0].HydrateFallback = () => <p>Відкриваю бібліотеку…</p>
}
```

```text
$ node src/lab/f3-d02/measure.mjs loaders-fb 4305 cold slow 5
loaders-fb cold slow: час до вмісту, мс: 2325, 2288, 2278, 2282, 2284; медіана 2284
  документ /authors/1        0–571   ██████
  /assets/index-llxfzVWb.js   577–1696        ███████████
  /api/authors/1          1701–2271                   ██████
  /api/authors/1/books    1702–2280                   ██████
  що бачила людина:
    579 мс: (порожньо)
   1703 мс: Відкриваю бібліотеку…
   2284 мс: Головна Леся Українка Іван Франко Леся Українка 1871–1913 Лісова пісня Камінний господар Бояриня Додати
```

Час до вмісту не змінився, але з 1703-ї мілісекунди людина вже бачила, що сторінка живе. До того сторінка була
порожньою з іншої причини: браузер ще вантажив бандл, і жоден код React не виконувався. Ці перші 1,7 секунди може
скоротити лише менший бандл, а це тема фази 5.

## Типи даних лоадера

Звідки компонент знає, що `author` має поле `name`? Запис `useLoaderData<typeof authorLoader>()` передає хуку тип
функції лоадера. Оператор `typeof` у позиції типу бере тип наявного значення. Ви бачили його в лекції «Ref» фази 1, де
запис `ReturnType<typeof setTimeout>` брав тип результату функції `setTimeout`. Хук сам дістає з типу функції те, що
вона повертає, і знімає з нього проміс. Ми навмисно звернулися до поля, якого немає, двічі: з типом і без нього.

Файл `spa/src/lab/f3-d02/types.tsx`, запуск з теки `spa`: `npx tsc --noEmit -p tsconfig.app.json`:

```tsx
// Перевірка типів: що TypeScript знає про дані лоадера.
import { useLoaderData } from 'react-router'
import type { authorLoader } from './loaders'

export function Typed() {
  const author = useLoaderData<typeof authorLoader>()
  return <p>{author.name}{author.title}</p>
}

export function Untyped() {
  const author = useLoaderData()
  return <p>{author.name}{author.title}</p>
}
```

Команда перевіряє типи в усій теці `spa/src`. Ми запустили її, коли інших помилок там не було, і вона надрукувала:

```text
src/lab/f3-d02/types.tsx(7,34): error TS2339: Property 'title' does not exist on type 'Author'.
```

Помилка одна, у компоненті `Typed`: TypeScript знає, що лоадер повертає `Author`, а в цього типу поля `title` немає.
Компонент `Untyped` пройшов перевірку мовчки, бо без параметра типу `useLoaderData` повертає `any`, тобто тип, з яким
TypeScript дозволяє все. Тому параметр `typeof` варто писати завжди.

Зверніть увагу, що тип узято з `getJson<Author>`. Сервер може прислати що завгодно, а `as T` усередині `getJson` лише
обіцяє TypeScript, що прийшов `Author`. Перевіряти, що дані справді мають потрібну форму, вміє бібліотека zod. З нею
ви познайомитеся в день «React Hook Form і zod» цієї фази.

## Людина передумала: скасування переходу

У лекції «Синхронізація ефектами» ефект захищався від гонки відповідей прапорцем `ignore` і скасовував запит через
`AbortController`. Що робить маршрутизатор, якщо людина клацнула одного автора, а через 100 мс іншого? Підмінений
`fetch` у досліді слухає сигнал і записує, коли запит скасовано:

Частина файла `spa/src/lab/f3-d02/fake-api.ts`, окремо не запускається:

```ts
      init?.signal?.addEventListener('abort', () => {
        clearTimeout(timer)
        log.push(`${now()} мс: скасовано ${method} ${path}`)
        reject(init.signal!.reason)
      })
```

Тест клацає одного автора, через 100 мс іншого, а після появи Франка чекає ще 600 мс:

Файл `spa/src/lab/f3-d02/abort.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d02/abort.test.tsx --config src/lab/f3-d02/lab.config.ts --disable-console-intercept`:

```tsx
import { fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { test } from 'vitest'
import { loaderRoutes } from './routes'
import { installFakeApi, log, now, resetClock } from './fake-api'

test('людина передумала посеред переходу', async () => {
  installFakeApi({ author: 300, books: 500 })
  const router = createMemoryRouter(loaderRoutes, { initialEntries: ['/'] })
  render(<RouterProvider router={router} />)
  await screen.findByRole('heading', { name: 'Автори бібліотеки' })
  resetClock()
  fireEvent.click(screen.getByRole('link', { name: 'Леся Українка' }))
  await new Promise((r) => setTimeout(r, 100))
  fireEvent.click(screen.getByRole('link', { name: 'Іван Франко' }))
  await screen.findByText('Захар Беркут', {}, { timeout: 2000 })
  await new Promise((r) => setTimeout(r, 600))
  log.push(`${now()} мс: на екрані ${screen.getByRole('heading').textContent}, адреса ${router.state.location.pathname}`)
  console.log(log.join('\n'))
})
```

```text
10 мс: старт GET /api/authors/1
10 мс: старт GET /api/authors/1/books
120 мс: скасовано GET /api/authors/1
120 мс: скасовано GET /api/authors/1/books
120 мс: старт GET /api/authors/2
120 мс: старт GET /api/authors/2/books
420 мс: відповідь GET /api/authors/2
620 мс: відповідь GET /api/authors/2/books
1240 мс: на екрані Іван Франко, адреса /authors/2
```

Друге клацання скасувало перший перехід. Маршрутизатор подав сигнал `request.signal` обом старим лоадерам, лоадери
передали цей сигнал у `fetch`, і обидва старі запити зупинилися на 120-й мілісекунді. Після появи Франка тест чекав
ще 600 мс, щоб переконатися, що жодна стара відповідь не з'явилася. Прапорця `ignore` в коді немає: про гонку подбав
маршрутизатор.

А якщо лоадер не передає сигнал у `fetch`? Ми написали такий лоадер у тест-файлі `nosignal.test.tsx`. Тест двічі
викликає `installFakeApi`: перед першим клацанням автор відповідає за 600 мс, а перед другим за 200 мс. Тому стара
відповідь приходить пізніше за нову. Маленький каркас `Shell` малює лише два посилання й `<Outlet />`:

Файл `spa/src/lab/f3-d02/nosignal.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d02/nosignal.test.tsx --config src/lab/f3-d02/lab.config.ts --disable-console-intercept`:

```tsx
import { fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider, useLoaderData, type LoaderFunctionArgs, Link, Outlet } from 'react-router'
import { test } from 'vitest'
import { getJson, type Author } from './api'
import { installFakeApi, log, now, resetClock } from './fake-api'

// Лоадер без request.signal: запит не скасовується.
async function authorLoader({ params }: LoaderFunctionArgs) {
  return getJson<Author>(`/api/authors/${params.authorId}`)
}
function AuthorName() {
  return <h1>{useLoaderData<typeof authorLoader>().name}</h1>
}
function Shell() {
  return (
    <>
      <Link to="/authors/1">Леся Українка</Link> <Link to="/authors/2">Іван Франко</Link>
      <Outlet />
    </>
  )
}

test('без сигналу', async () => {
  // Перший автор відповідає повільніше за другого: 600 мс проти 200 мс.
  installFakeApi({ author: 600, books: 0 })
  const router = createMemoryRouter(
    [{ path: '/', Component: Shell, children: [{ path: 'authors/:authorId', loader: authorLoader, Component: AuthorName }] }],
    { initialEntries: ['/'] },
  )
  render(<RouterProvider router={router} />)
  await screen.findByRole('link', { name: 'Леся Українка' })
  resetClock()
  fireEvent.click(screen.getByRole('link', { name: 'Леся Українка' }))
  await new Promise((r) => setTimeout(r, 100))
  installFakeApi({ author: 200, books: 0 })
  fireEvent.click(screen.getByRole('link', { name: 'Іван Франко' }))
  await screen.findByRole('heading')
  log.push(`${now()} мс: на екрані ${screen.getByRole('heading').textContent}`)
  await new Promise((r) => setTimeout(r, 700))
  log.push(`${now()} мс: на екрані ${screen.getByRole('heading').textContent}`)
  console.log(log.join('\n'))
})
```

```text
10 мс: старт GET /api/authors/1
120 мс: старт GET /api/authors/2
320 мс: відповідь GET /api/authors/2
330 мс: на екрані Іван Франко
610 мс: відповідь GET /api/authors/1
1030 мс: на екрані Іван Франко
```

Запит про першого автора дійшов до кінця, бо його ніхто не скасував, але його відповідь не потрапила на екран.
Маршрутизатор знає, що перехід до `/authors/1` скасовано, і відкидає його результат. Отже, від гонки захищає сам
маршрутизатор, а `request.signal` потрібен, щоб не витрачати мережу й сервер на непотрібну відповідь.

## Коли даних немає: помилка з лоадера

Учора сторінка книжки сама показувала «Книжки немає», а лекція обіцяла інший спосіб. Лоадер може **кинути** відповідь
зі статусом, і тоді маршрутизатор не рендерить компонент, а показує межу помилок маршруту, тобто поле
`ErrorBoundary`, з учорашнього розділу «Сторінка 404». Відповідь зручно створити функцією `data` з React Router:

Файл `spa/src/lab/f3-d02/error.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d02/error.test.tsx --config src/lab/f3-d02/lab.config.ts --disable-console-intercept`:

```tsx
import { render, screen } from '@testing-library/react'
import {
  createMemoryRouter,
  data,
  isRouteErrorResponse,
  RouterProvider,
  useLoaderData,
  useRouteError,
  type LoaderFunctionArgs,
} from 'react-router'
import { test } from 'vitest'

const AUTHORS: Record<string, string> = { '1': 'Леся Українка' }

// Лоадер сам каже маршрутизатору, що автора немає.
function authorLoader({ params }: LoaderFunctionArgs) {
  const name = AUTHORS[params.authorId ?? '']
  if (!name) throw data(`Автора ${params.authorId} немає`, { status: 404 })
  return { name }
}

function Author() {
  const { name } = useLoaderData<typeof authorLoader>()
  return <h1>{name}</h1>
}

function AuthorError() {
  const error = useRouteError()
  if (isRouteErrorResponse(error)) return <h1>{error.status}: {error.data}</h1>
  return <h1>Щось зламалося</h1>
}

test('лоадер кидає 404', async () => {
  for (const url of ['/authors/1', '/authors/9']) {
    const router = createMemoryRouter(
      [{ path: '/authors/:authorId', loader: authorLoader, Component: Author, ErrorBoundary: AuthorError }],
      { initialEntries: [url] },
    )
    const { unmount } = render(<RouterProvider router={router} />)
    console.log(url, '→', (await screen.findByRole('heading')).textContent)
    unmount()
  }
})
```

```text
No `HydrateFallback` element provided to render during initial hydration
/authors/1 → Леся Українка
/authors/9 → 404: Автора 9 немає
```

Перший рядок є вчорашнім попередженням React Router про поле `HydrateFallback`: маршрут із лоадером відкрито з
самого початку, а показувати на час роботи лоадера нічого. Що це поле робить, показав розділ «Перше відкриття
сторінки» вище. Далі воно з'являтиметься в кожному тесті, який відкриває адресу з лоадером одразу.

`data(значення, { status: 404 })` створює об'єкт із даними й статусом. Коли лоадер його кидає, маршрутизатор
записує помилку в стан і рендерить `ErrorBoundary`. Функція `isRouteErrorResponse` перевіряє, що помилка є саме
такою відповіддю зі статусом, і тоді в неї є поля `status` і `data`. Компонент `Author` тепер завжди отримує
справжнього автора: випадок «немає» обробляє окремий компонент. Лоадер тут не асинхронний, бо дані лежать у пам'яті.
Маршрутизатор приймає і звичайне значення, і проміс.

## Що винести з частини 2

- Лоадер маршрутизатор викликає до рендеру компонента, а компонент отримує результат хуком `useLoaderData`.
- Лоадери всього ланцюжка стартують одночасно в момент переходу, а сторінка з'являється, коли готовий найповільніший.
- Лоадери кладуть в окремий файл, щоб працювало швидке оновлення, а компонент імпортує з нього лише тип.
- Поки лоадери працюють, на екрані лишається стара сторінка. Перехід показують `useNavigation` і клас `pending`
  посилання, а перше відкриття полем `HydrateFallback`.
- `useLoaderData<typeof loader>()` дає точний тип даних, а без параметра хук повертає `any`.
- Маршрутизатор сам відкидає застарілий перехід, `request.signal` зупиняє непотрібний запит, а кинутий `data(..., {
  status: 404 })` показує межу помилок маршруту.

## Зупинка після частини 2: перевірте себе

**1. Чому з лоадерами сторінка автора з'явилася на 530-й мілісекунді, а не на 840-й?**

<details><summary>Відповідь</summary>

Лоадери автора й книжок стартували одночасно в момент клацання, і маршрутизатор чекав лише найповільнішого.

</details>

**2. Людина клацнула посилання, а пів секунди нічого не змінюється. Що лежить на екрані і як показати, що перехід
триває?**

<details><summary>Відповідь</summary>

Лежить стара сторінка, бо маршрутизатор не рендерить нової, поки дані не готові. Перехід показують через
`useNavigation().state === 'loading'` або клас `pending` у `NavLink`.

</details>

**3. Лоадер не передає `request.signal` у `fetch`. Чи потрапить стара відповідь на екран, якщо людина передумала?**

<details><summary>Відповідь</summary>

Ні. Маршрутизатор відкидає результат скасованого переходу, але сам запит дійде до кінця й даремно витратить мережу.

</details>

## Частина 3 з 3. Дії, `useFetcher` і пастка

Друга частина показала лоадери, які завантажують дані до рендеру. Ця частина додає дії: форма маршрутизатора надсилає
дані, дія їх обробляє, а маршрутизатор сам повторює лоадери, щоб екран показав нове. Наприкінці ви побачите пастку,
коли той самий запит робить і лоадер, і ефект.

## Дія: форма маршрутизатора

Досі дані тільки читали. Тепер людина хоче додати книжку до переліку автора. Учора сторінка входу обробляла форму
сама: `onSubmit`, `e.preventDefault()` і `useNavigate`. Маршрутизатор пропонує інший шлях.

**Дія** (action) є функцією в об'єкті маршруту, яку маршрутизатор викликає, коли людина надсилає форму на адресу цього
маршруту методом POST. **Форма маршрутизатора** є компонентом `<Form>` з React Router. Вона рендерить звичайний тег
`<form>`, але, коли людина її надсилає, маршрутизатор не дає браузеру завантажити сторінку, а сам збирає поля форми
й викликає дію. Сторінка `Actions` документації називає ще одну властивість, заради якої все це існує: коли дія
закінчилася, маршрутизатор знову завантажує дані всіх лоадерів на сторінці, тому екран сам показує зміни.

Дія для книжок лежить у тому самому файлі, що й лоадери. Імпорти `data`, `ActionFunctionArgs` і `postJson` уже стоять
на початку цього файла, який ви бачили в частині 2:

Частина файла `spa/src/lab/f3-d02/loaders.ts`, окремо не запускається:

```ts
// Дія дитини: обробляє надіслану форму «Додати книжку».
export async function addBookAction({ params, request }: ActionFunctionArgs) {
  const form = await request.formData()
  const title = String(form.get('title') ?? '').trim()
  if (title === '') {
    return data({ error: 'Впишіть назву книжки' }, { status: 400 })
  }
  await postJson(`/api/authors/${params.authorId}/books`, { title }, request.signal)
  return null
}
```

- Дія отримує той самий об'єкт аргументів, що й лоадер. Тепер `request` є запитом із методом POST і тілом, у якому
  лежать поля форми.
- `request.formData()` читає тіло як `FormData`, тобто набір пар «ім'я поля, значення». MDN описує цей об'єкт на
  сторінці `FormData`. `form.get('title')` повертає значення поля з атрибутом `name="title"`.
- Якщо назва порожня, дія повертає `data(...)` зі статусом 400, тобто «запит неправильний». Що з цим робить
  маршрутизатор, видно нижче.
- Інакше дія надсилає книжку на сервер функцією `postJson`, яка робить `fetch` з методом POST і тілом JSON, і
  повертає `null`, бо нічого показувати не треба.

Компонент книжок отримує форму:

Частина файла `spa/src/lab/f3-d02/loader-pages.tsx`, окремо не запускається:

```tsx
export function BooksRoute() {
  const books = useLoaderData<typeof booksLoader>()
  const result = useActionData<typeof addBookAction>()
  const navigation = useNavigation()
  return (
    <>
      <ul className="books">
        {books.map((b) => (
          <li key={b.id}>{b.title}</li>
        ))}
      </ul>
      <Form method="post">
        <input name="title" aria-label="Назва" />
        <button>{navigation.state === 'submitting' ? 'Додаю…' : 'Додати'}</button>
      </Form>
      {result?.error && <p role="alert">{result.error}</p>}
    </>
  )
}
```

А маршрут книжок отримує поле `action`:

Частина файла `spa/src/lab/f3-d02/routes.tsx`, окремо не запускається:

```tsx
children: [{ index: true, loader: booksLoader, action: addBookAction, Component: BooksRoute }],
```

- `<Form method="post">` не має атрибута `action`. Тоді, як каже довідник `Form`, форма надсилається найближчому
  маршруту, тобто маршруту, у якому її відрендерено. Тут це індексний маршрут книжок.
- Поле введення має `name="title"`. Без атрибута `name` поле не потрапить у `FormData`, і дія його не побачить.
- `useActionData` повертає те, що повернула дія, або `undefined`, поки дія не працювала.
- `navigation.state === 'submitting'` означає, що дія ще працює. Кнопка в цей час каже «Додаю…».

### Що відбувається після надсилання

Тест вписує назву, натискає кнопку й записує кожну зміну стану маршрутизатора. Автор і книжки тут відповідають за
100 мс. У файлі два тести, і команда нижче запускає перший:

Файл `spa/src/lab/f3-d02/action.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d02/action.test.tsx --config src/lab/f3-d02/lab.config.ts --disable-console-intercept -t "дія, а потім"`:

```tsx
import { fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { test } from 'vitest'
import { loaderRoutes } from './routes'
import { installFakeApi, log, now, resetClock } from './fake-api'

test('дія, а потім перезапуск лоадерів', async () => {
  installFakeApi({ author: 100, books: 100 })
  const router = createMemoryRouter(loaderRoutes, { initialEntries: ['/authors/1'] })
  render(<RouterProvider router={router} />)
  await screen.findByText('Камінний господар')
  router.subscribe((s) =>
    log.push(`${now()} мс: стан ${s.navigation.state}` +
      (s.navigation.formAction ? `, formAction ${s.navigation.formAction}, formMethod ${s.navigation.formMethod}` : '')),
  )
  resetClock()
  fireEvent.change(screen.getByLabelText('Назва'), { target: { value: 'Бояриня' } })
  fireEvent.click(screen.getByRole('button'))
  await new Promise((r) => setTimeout(r, 30))
  log.push(`${now()} мс: кнопка каже «${screen.getByRole('button').textContent}»`)
  await screen.findByText('Бояриня', {}, { timeout: 2000 })
  log.push(`${now()} мс: «Бояриня» в списку; книжок: ${screen.getAllByRole('listitem').length}; historyAction ${router.state.historyAction}`)
  console.log(log.join('\n'))
})

test('порожня назва: дія повертає помилку зі статусом 400', async () => {
  installFakeApi({ author: 100, books: 100 })
  const router = createMemoryRouter(loaderRoutes, { initialEntries: ['/authors/2'] })
  render(<RouterProvider router={router} />)
  await screen.findByText('Захар Беркут')
  resetClock()
  fireEvent.click(screen.getByRole('button'))
  log.push(`${now()} мс: повідомлення: ${(await screen.findByRole('alert')).textContent}`)
  await new Promise((r) => setTimeout(r, 300))
  const reloads = log.filter((l) => l.includes('старт GET')).length
  log.push(`${now()} мс: стан ${router.state.navigation.state}; GET-запитів після дії: ${reloads}`)
  log.push(`actionData: ${JSON.stringify(router.state.actionData)}`)
  console.log(log.join('\n'))
})
```

```text
No `HydrateFallback` element provided to render during initial hydration
50 мс: стан submitting, formAction /authors/1?index, formMethod POST
60 мс: старт POST /api/authors/1/books
90 мс: кнопка каже «Додаю…»
160 мс: відповідь POST /api/authors/1/books
160 мс: стан loading, formAction /authors/1?index, formMethod POST
160 мс: старт GET /api/authors/1
160 мс: старт GET /api/authors/1/books
260 мс: відповідь GET /api/authors/1
260 мс: відповідь GET /api/authors/1/books
260 мс: стан idle
270 мс: «Бояриня» в списку; книжок: 3; historyAction PUSH
```

| Час | Стан переходу | Що відбувається |
|-----|---------------|-----------------|
| 50 мс | `submitting` | маршрутизатор зібрав форму й викликав дію; кнопка каже «Додаю…» |
| 60–160 мс | `submitting` | дія надсилає книжку на сервер і чекає відповіді |
| 160 мс | `loading` | дія закінчилася успішно, і маршрутизатор знову запускає **обидва** лоадери сторінки |
| 260 мс | `idle` | лоадери повернули свіжі дані, і в переліку вже три книжки |

Ніде в коді немає рядка «після додавання оновити перелік». Маршрутизатор зробив це сам: після успішної дії він
перезапустив лоадери всіх маршрутів, які зараз на екрані. Документація називає це **повторною перевіркою** даних
(revalidation). Вона перезапустила навіть лоадер автора, хоча автор не змінився. Сторінка `Revalidation Optimization`
показує, як вимкнути це для окремого маршруту полем `shouldRevalidate`, але радить спершу лишити типову поведінку.

У виводі є ще три деталі.

**`formAction` закінчується на `?index`.** Батько й індексний маршрут мають ту саму адресу `/authors/1`. Щоб
маршрутизатор знав, кому з них надіслати форму, форма в індексному маршруті сама дописує до адреси параметр
`?index`. Про це є окрема сторінка документації `Index Query Param`.

**`formMethod POST` великими літерами.** Ви писали `method="post"`, а маршрутизатор зберігає метод так, як його
пишуть у протоколі HTTP.

**`historyAction PUSH`.** Надсилання `<Form>` є переходом, і маршрутизатор додав запис в історію вкладки. Сторінка
`Actions` попереджає про це прямо. Наступний підрозділ показує, коли це важить.

### Помилка перевірки: статус 400

Другий тест того самого файла натискає кнопку з порожнім полем. Його запускає та сама команда з `-t "порожня назва"`:

```text
No `HydrateFallback` element provided to render during initial hydration
10 мс: повідомлення: Впишіть назву книжки
320 мс: стан idle; GET-запитів після дії: 0
actionData: {"0-1-0":{"error":"Впишіть назву книжки"}}
```

Повідомлення з'явилося через `useActionData`. Лоадери цього разу не запускалися жодного разу. Сторінка `Revalidation
Optimization` пояснює чому: у режимі даних надсилання, яке закінчилося статусом 4xx чи 5xx, не перезапускає
лоадерів, бо дані на сервері не змінилися. У стані маршрутизатора результат дії лежить під ідентифікатором маршруту
`0-1-0`. Такі ідентифікатори маршрутизатор складає сам із номерів маршрутів у дереві, якщо ви не задали поле `id`.

Тут варто сказати, чого ця дія не робить. Повідомлення з'являється лише після надсилання, поле не перевіряється під
час набору, а введене значення після помилки не підсвічується. Усе це тема днів про форми React 19 і React Hook Form
цієї фази. Сьогодні досить того, що дія повертає помилку, а компонент її показує.

### Вхід через дію

Учора сторінка входу вживала `useNavigate` лише тому, що форми маршрутизатора ви ще не знали. Ось та сама сторінка з
дією. Тест перевіряє дві функції React Router для перенаправлення з дії, `redirect` і `replace`:

Файл `spa/src/lab/f3-d02/login.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d02/login.test.tsx --config src/lab/f3-d02/lab.config.ts --disable-console-intercept`:

```tsx
import { fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, Form, redirect, replace, RouterProvider, type ActionFunctionArgs } from 'react-router'
import { test } from 'vitest'

// Сторінка входу з учорашнього дня, але з формою маршрутизатора замість onSubmit і useNavigate.
const makeLogin = (go: typeof redirect) => async ({ request }: ActionFunctionArgs) => {
  const form = await request.formData()
  sessionStorage.setItem('reader', String(form.get('name')))
  const from = new URL(request.url).searchParams.get('from') ?? '/'
  return go(from)
}

function Login() {
  return (
    <Form method="post">
      <h1>Вхід</h1>
      <input name="name" aria-label="Ім'я" />
      <button>Увійти</button>
    </Form>
  )
}

for (const [name, go] of [['redirect', redirect], ['replace', replace]] as const) test(name, async () => {
  sessionStorage.clear()
  const router = createMemoryRouter(
    [
      { path: '/books', Component: () => <h1>Книжки</h1> },
      { path: '/login', action: makeLogin(go), Component: Login },
      { path: '/shelf', Component: () => <h1>Полиця, {sessionStorage.getItem('reader')}</h1> },
    ],
    { initialEntries: ['/books', '/login?from=%2Fshelf'], initialIndex: 1 },
  )
  render(<RouterProvider router={router} />)
  await screen.findByRole('heading', { name: 'Вхід' })
  if (name === 'redirect') console.log('атрибути форми:', document.querySelector('form')?.getAttribute('method'), document.querySelector('form')?.getAttribute('action'))
  fireEvent.change(screen.getByLabelText("Ім'я"), { target: { value: 'Оксана' } })
  fireEvent.click(screen.getByRole('button'))
  console.log(`${name}: після входу`, (await screen.findByRole('heading', { name: /Полиця/ })).textContent, '| адреса', router.state.location.pathname, '| historyAction', router.state.historyAction)
  await router.navigate(-1)
  console.log(`${name}: «Назад» після входу веде на`, router.state.location.pathname + router.state.location.search)
})
```

```text
атрибути форми: post /login?from=%2Fshelf
redirect: після входу Полиця, Оксана | адреса /shelf | historyAction PUSH
redirect: «Назад» після входу веде на /login?from=%2Fshelf
replace: після входу Полиця, Оксана | адреса /shelf | historyAction REPLACE
replace: «Назад» після входу веде на /books
```

Перший рядок показує, що `<Form>` відрендерив тег `<form>` зі справжньою адресою дії, разом із параметром `from`.
Тому дія прочитала `from` з `request.url`. `redirect` після дії додав новий запис, і кнопка «Назад» повела людину,
яка вже ввійшла, знову на сторінку входу. `replace` створює таке саме перенаправлення, але заміняє поточний запис
історії, як учорашній `navigate(..., { replace: true })`, і «Назад» повів на перелік книжок.

## Дія без переходу: `useFetcher`

Буває, що форма не повинна бути переходом. Людина позначає книжку прочитаною й лишається на тій самій сторінці, а
запис в історії для цього зайвий. Для цього є `useFetcher`. Хук повертає об'єкт **фетчера**, тобто окремого
виконавця запитів із власним станом. Його форма `<fetcher.Form>` викликає ту саму дію маршруту, але не змінює
`navigation` і не додає запису в історію. Сторінка `Actions` описує це одним реченням, і ми перевірили його:

Файл `spa/src/lab/f3-d02/fetcher.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d02/fetcher.test.tsx --config src/lab/f3-d02/lab.config.ts --disable-console-intercept`:

```tsx
import { fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider, useFetcher, useLoaderData } from 'react-router'
import { test } from 'vitest'

// Позначка «прочитано» для однієї книжки. Дані лежать у пам'яті, сервер «думає» 100 мс.
let read = false
const wait = (ms: number) => new Promise((r) => setTimeout(r, ms))
let loaderCalls = 0

function Book() {
  const book = useLoaderData<{ title: string; read: boolean }>()
  const fetcher = useFetcher()
  // Оптимістичний показ: поки дія працює, беремо значення з надісланої форми.
  const shown = fetcher.formData ? fetcher.formData.get('read') === 'yes' : book.read
  return (
    <fetcher.Form method="post">
      <h1>{book.title}</h1>
      <button name="read" value={shown ? 'no' : 'yes'}>{shown ? 'Прочитано' : 'Не прочитано'}</button>
      <span>fetcher.state={fetcher.state}</span>
    </fetcher.Form>
  )
}

test('fetcher: дія без переходу', async () => {
  const router = createMemoryRouter(
    [
      {
        path: '/books/:id',
        loader: async () => {
          loaderCalls++
          await wait(100)
          return { title: 'Лісова пісня', read }
        },
        action: async ({ request }) => {
          const form = await request.formData()
          await wait(100)
          read = form.get('read') === 'yes'
          return null
        },
        Component: Book,
      },
    ],
    { initialEntries: ['/books/11'] },
  )
  render(<RouterProvider router={router} />)
  await screen.findByRole('heading')
  const show = (label: string) =>
    console.log(
      label.padEnd(16),
      `кнопка «${screen.getByRole('button').textContent}» | ${document.querySelector('span')?.textContent}`,
      `| navigation.state=${router.state.navigation.state} | лоадер викликано ${loaderCalls} р. | адреса ${router.state.location.pathname} | historyAction ${router.state.historyAction}`,
    )
  show('до клацання:')
  fireEvent.click(screen.getByRole('button'))
  await wait(10)
  show('через 10 мс:')
  await wait(140)
  show('через 150 мс:')
  await wait(150)
  show('через 300 мс:')
})
```

Компонент `Book` бере книжку з лоадера, а форма фетчера надсилає поле `read` зі значенням `yes` чи `no`. Лоадер маршруту
`/books/:id` повертає книжку через 100 мс і рахує свої виклики, а дія через 100 мс записує позначку. Тест друкує стан
до клацання і в три моменти після нього:

```text
No `HydrateFallback` element provided to render during initial hydration
до клацання:     кнопка «Не прочитано» | fetcher.state=idle | navigation.state=idle | лоадер викликано 1 р. | адреса /books/11 | historyAction POP
через 10 мс:     кнопка «Прочитано» | fetcher.state=submitting | navigation.state=idle | лоадер викликано 1 р. | адреса /books/11 | historyAction POP
через 150 мс:    кнопка «Прочитано» | fetcher.state=loading | navigation.state=idle | лоадер викликано 2 р. | адреса /books/11 | historyAction POP
через 300 мс:    кнопка «Прочитано» | fetcher.state=idle | navigation.state=idle | лоадер викликано 2 р. | адреса /books/11 | historyAction POP
```

Стан змінювався в самого фетчера: `submitting`, потім `loading`, потім `idle`. А `navigation.state` весь час лишався
`idle`, адреса не змінилася, і `historyAction` лишився `POP`, тобто значенням від першого відкриття. Лоадер після дії
все одно перезапустився: фетчер теж запускає повторну перевірку.

Напис на кнопці змінився вже через 10 мс, хоча дія ще працювала. Це **оптимістичний показ**: поки дія не закінчилася,
компонент бере значення з `fetcher.formData`, тобто з форми, яку людина щойно надіслала, і показує результат
заздалегідь. Розділ `Optimistic UI` сторінки `Pending UI` показує той самий прийом.

А якщо сервер відповів помилкою? Ми змінили дію так, щоб вона через 100 мс повертала статус 500, тобто «помилка
сервера», а лоадер завжди казав, що книжку не прочитано:

Файл `spa/src/lab/f3-d02/optimistic-fail.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d02/optimistic-fail.test.tsx --config src/lab/f3-d02/lab.config.ts --disable-console-intercept`:

```tsx
import { fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, data, RouterProvider, useFetcher, useLoaderData } from 'react-router'
import { test } from 'vitest'

const wait = (ms: number) => new Promise((r) => setTimeout(r, ms))
let loaderCalls = 0

function Book() {
  const book = useLoaderData<{ read: boolean }>()
  const fetcher = useFetcher()
  const shown = fetcher.formData ? fetcher.formData.get('read') === 'yes' : book.read
  return (
    <fetcher.Form method="post">
      <button name="read" value={shown ? 'no' : 'yes'}>{shown ? 'Прочитано' : 'Не прочитано'}</button>
    </fetcher.Form>
  )
}

test('сервер відповів помилкою', async () => {
  const router = createMemoryRouter(
    [{
      path: '/books/:id',
      loader: () => { loaderCalls++; return { read: false } },
      action: async () => { await wait(100); return data({ error: 'сервер недоступний' }, { status: 500 }) },
      Component: Book,
    }],
    { initialEntries: ['/books/11'] },
  )
  render(<RouterProvider router={router} />)
  await screen.findByRole('button')
  fireEvent.click(screen.getByRole('button'))
  await wait(10)
  console.log('через 10 мс:', screen.getByRole('button').textContent)
  await wait(200)
  console.log('через 210 мс:', screen.getByRole('button').textContent, '| лоадер викликано', loaderCalls, 'р.')
})
```

```text
No `HydrateFallback` element provided to render during initial hydration
через 10 мс: Прочитано
через 210 мс: Не прочитано | лоадер викликано 1 р.
```

Поки дія працювала, кнопка оптимістично казала «Прочитано». Коли дія закінчилася помилкою, `fetcher.formData` зник, а
лоадер не перезапускався, бо статус 500 не запускає повторної перевірки. Тому кнопка повернулася до значення з
лоадера. Людина побачила, що позначка не вдалася, але не дізналася чому. Як показати причину й поєднати все це з
кешем, розбирає день «Мутації й оптимістичні оновлення» цієї фази.

## Пастка: лоадер і ефект з тим самим запитом

Коли код переписують з ефектів на лоадери, легко лишити старий ефект на місці. Ось компонент книжок після такого
недбалого переписування:

Частина файла `spa/src/lab/f3-d02/loader-pages.tsx`, окремо не запускається:

```tsx
// Пастка: лоадер уже приніс книжки, а компонент вантажить їх ще раз в ефекті.
export function BooksRouteTwice() {
  const fromLoader = useLoaderData<typeof booksLoader>()
  const { authorId } = useParams()
  const [books, setBooks] = useState<Book[]>(fromLoader)
  useEffect(() => {
    let ignore = false
    getJson<Book[]>(`/api/authors/${authorId}/books`).then((b) => {
      if (!ignore) setBooks(b)
    })
    return () => {
      ignore = true
    }
  }, [authorId])
  return (
    <ul className="books">
      {books.map((b) => (
        <li key={b.id}>{b.title}</li>
      ))}
    </ul>
  )
}
```

Екран виглядає правильно, тести на вміст проходять. Порахуймо запити. Тест відкриває `/authors/1` двічі, без
`<StrictMode>` і з ним, і рахує старти запиту книжок:

Файл `spa/src/lab/f3-d02/trap.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d02/trap.test.tsx --config src/lab/f3-d02/lab.config.ts --disable-console-intercept`:

```tsx
import { render, screen } from '@testing-library/react'
import { StrictMode } from 'react'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { test } from 'vitest'
import { trapRoutes } from './routes'
import { installFakeApi, log, resetClock } from './fake-api'

for (const strict of [false, true]) {
  test(strict ? 'зі StrictMode' : 'без StrictMode', async () => {
    installFakeApi({ author: 100, books: 100 })
    resetClock()
    const router = createMemoryRouter(trapRoutes, { initialEntries: ['/authors/1'] })
    const app = <RouterProvider router={router} />
    render(strict ? <StrictMode>{app}</StrictMode> : app)
    await screen.findByText('Камінний господар')
    await new Promise((r) => setTimeout(r, 300))
    const count = log.filter((l) => l.includes('старт GET /api/authors/1/books')).length
    console.log(`${strict ? 'зі StrictMode' : 'без StrictMode'}: запитів книжок ${count}`)
    console.log(log.join('\n'))
  })
}
```

```text
No `HydrateFallback` element provided to render during initial hydration
без StrictMode: запитів книжок 2
10 мс: старт GET /api/authors/1
10 мс: старт GET /api/authors/1/books
110 мс: відповідь GET /api/authors/1
110 мс: відповідь GET /api/authors/1/books
130 мс: старт GET /api/authors/1/books
230 мс: відповідь GET /api/authors/1/books
зі StrictMode: запитів книжок 3
0 мс: старт GET /api/authors/1
0 мс: старт GET /api/authors/1/books
100 мс: відповідь GET /api/authors/1
100 мс: відповідь GET /api/authors/1/books
110 мс: старт GET /api/authors/1/books
110 мс: старт GET /api/authors/1/books
210 мс: відповідь GET /api/authors/1/books
210 мс: відповідь GET /api/authors/1/books
```

Перший запит книжок зробив лоадер до рендеру, другий зробив ефект після рендеру. Зі `<StrictMode>` у режимі розробки
ефект запустився двічі, як пояснює лекція «Синхронізація ефектами», розділ «Навіщо `<StrictMode>` запускає ефект
двічі», і запитів стало три. Лоадер при цьому запустився один раз: `<StrictMode>` подвоює ефекти, а не лоадери.

У браузері на продакшн-збірці з уповільненням Slow 4G той самий компонент дав таку картину:

```text
$ AFTER=1500 node src/lab/f3-d02/measure.mjs trap 4304 nav slow 3
trap nav slow: час до вмісту, мс: 592, 581, 583; медіана 583
  /api/authors/1             1–569   ██████
  /api/authors/1/books       1–577   ██████
  /api/authors/1/books     584–1152        ██████
  що бачила людина:
      2 мс: Головна Леся Українка Іван Франко Завантаження… Автори бібліотеки
    583 мс: Головна Леся Українка Іван Франко Леся Українка 1871–1913 Лісова пісня Камінний господар Бояриня
```

Змінна `AFTER` просить скрипт почекати після появи вмісту 1,5 секунди, бо другий запит закінчується вже після неї.
Час до вмісту такий самий, як із чистими лоадерами, тому за одним цим числом пастки не помітити. Зате у вкладці
Network ви побачите ще один рядок `books`, який починається там, де закінчився перший. Знову скажемо, що вкладки ми
не бачили, а вивели це з часів запитів. Сервер отримує подвійне навантаження на кожен перехід.

Гірше буває після дії. Ми надіслали форму додавання книжки в дереві, де компонент книжок або лише читає лоадер, або
ще й тримає власну копію в стані. Тест викликає `router.navigate` з методом POST, і маршрутизатор поводиться так, ніби
людина надіслала `<Form>` на індексному маршруті:

Файл `spa/src/lab/f3-d02/trap-action.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d02/trap-action.test.tsx --config src/lab/f3-d02/lab.config.ts --disable-console-intercept`:

```tsx
import { render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider, type RouteObject } from 'react-router'
import { test } from 'vitest'
import { AuthorRoute, BooksRoute, BooksRouteTwice } from './loader-pages'
import { addBookAction, authorLoader, booksLoader } from './loaders'
import { installFakeApi } from './fake-api'

// Те саме дерево двічі: дитина читає лише лоадер або ще й копіює книжки у свій стан.
function tree(Books: () => React.ReactNode): RouteObject[] {
  return [
    {
      path: '/authors/:authorId',
      loader: authorLoader,
      Component: AuthorRoute,
      children: [{ index: true, loader: booksLoader, action: addBookAction, Component: Books }],
    },
  ]
}

for (const [name, Books] of [['лише лоадер', BooksRoute], ['лоадер і власний стан', BooksRouteTwice]] as const) {
  test(name, async () => {
    installFakeApi({ author: 50, books: 50 })
    const router = createMemoryRouter(tree(Books), { initialEntries: ['/authors/2'] })
    render(<RouterProvider router={router} />)
    await screen.findByText('Захар Беркут')
    const fd = new FormData()
    fd.set('title', name === 'лише лоадер' ? 'Мойсей' : 'Перехресні стежки')
    // Те саме, що надіслати <Form method="post"> на індексному маршруті.
    await router.navigate('/authors/2?index', { formMethod: 'post', formData: fd })
    await new Promise((r) => setTimeout(r, 300))
    const loaderBooks = (router.state.loaderData['0-0'] as { title: string }[]).map((b) => b.title)
    const onScreen = screen.getAllByRole('listitem').map((li) => li.textContent)
    console.log(`${name}:\n  у даних лоадера: ${loaderBooks.join(', ')}\n  на екрані:       ${onScreen.join(', ')}`)
  })
}
```

```text
No `HydrateFallback` element provided to render during initial hydration
лише лоадер:
  у даних лоадера: Захар Беркут, Мойсей
  на екрані:       Захар Беркут, Мойсей
лоадер і власний стан:
  у даних лоадера: Захар Беркут, Перехресні стежки
  на екрані:       Захар Беркут
```

Лоадер після дії приніс нову книжку в обох випадках. Але компонент із власним станом показав старий перелік.
Значення `fromLoader` потрапило в `useState` лише як початкове, а ефект залежить тільки від `authorId`, який не
змінився. Отже, копія даних лоадера в стані перестала оновлюватися разом із лоадером. Наступного дня ви зустрінете ту
саму помилку з даними TanStack Query.

Як уникнути пастки: після переходу на лоадер приберіть з компонента і ефект, і стан для цих даних. Компонент читає
дані лише через `useLoaderData`. Перевірити легко: у вкладці Network на один перехід має бути рівно один запит на
кожні дані.

## Як виміряти самому

Ось що побачите ви, коли повторите заміри в Chrome з вікном. Самі ми працювали без вікна, тому опис вкладки нижче
спирається на документацію Chrome і на числа, які той самий браузер віддав скрипту.

1. Зберіть продакшн-збірку й відкрийте її. Режим розробки не годиться для замірів, як пояснює лекція «Інструменти
   браузера», розділ «Чому швидкість не міряють у режимі розробки», а `<StrictMode>` там ще й подвоює ефекти.
2. Відкрийте інструменти розробника, вкладку Network, поставте прапорець `Disable cache` і виберіть у списку
   Throttling набір `Slow 4G`.
3. Перейдіть на сторінку з вкладеними екранами. У стовпчику Waterfall запити до API стоятимуть сходинкою, якщо екрани
   вантажать дані в ефектах і батько ховає `<Outlet />`, і одне під одним, якщо дані вантажать лоадери.
4. Рядок унизу вкладки показує, скільки запитів зроблено. На один перехід із лоадерами запитів до API має бути
   стільки, скільки маршрутів з лоадерами в ланцюжку.

Затримка 562,5 мс у наборі Slow 4G є мінімальною, а не доданою, тому на запиті до API, який сервер і так тримає
500 мс, уповільнення майже не видно. На першому відкритті сторінки воно помітне на бандлі. Записуючи числа в журнал
вимірів, пишіть поруч умови: яка збірка, який набір уповільнення, перехід чи перше відкриття. Без цього числа з різних
днів не можна порівнювати, про що вже йшлося в лекції «Збірка, перший викот і журнал вимірів», розділ «Журнал
вимірів».

## Типові хибні уявлення

**«Водоспад з'являється через `useEffect`».** Водоспад з'являється тоді, коли дочірній компонент починає свій запит
лише після даних батька. Варіант, у якому батько показує `<Outlet />` одразу, дав 583 мс, майже так само як лоадери. Але
одна умова `if (!data) return …` у батька повертає сходинку, а лоадер від цього не залежить.

**«Лоадер батька завантажується першим, потім лоадер дитини».** Обидва лоадери почали роботу на нульовій мілісекунді,
і маршрутизатор показав сторінку, коли закінчився найповільніший.

**«Поки лоадери працюють, людина бачить нову сторінку з повідомленням про завантаження».** Під час переходу на екрані
лишається стара сторінка, а нова адреса живе в `navigation.location`. Показати, що перехід триває, мусите ви самі:
`useNavigation` чи клас `pending` у `NavLink`.

**«Після дії перелік треба оновити вручну».** Маршрутизатор сам перезапускає лоадери сторінки після успішної дії.
Після відповіді зі статусом 4xx чи 5xx він їх не запускає.

**«Без `request.signal` у лоадері стара відповідь потрапить на екран».** Не потрапить: маршрутизатор відкидає
результат скасованого переходу. Сигнал потрібен, щоб скасувати сам запит і не навантажувати мережу й сервер.

**«Якщо лишити ефект поруч із лоадером, гірше не буде, просто дані прийдуть двічі».** Окрім другого запиту, копія в
стані перестає оновлюватися: після дії лоадер приніс нову книжку, а екран показав старий перелік.

**«`useLoaderData()` без параметра типу перевіряє поля».** Без параметра хук повертає `any`, і TypeScript мовчки
пропустив звернення до поля, якого немає.

## Як це проявиться далі в React

Номери днів у цьому переліку рахуються від початку кожної фази.

- **Фаза 3, день 3, TanStack Query.** Лоадер вантажить дані щоразу, коли людина приходить на сторінку. Бібліотека
  TanStack Query додасть кеш, тобто збереже відповідь і віддасть її одразу, коли людина повернеться.
- **Фаза 3, день 4, лоадер плюс кеш.** Лоадер не робитиме запиту сам, а попросить дані в кеша, і компонент читатиме ті
  самі дані з того самого кеша. Сьогоднішній урок про одне джерело даних для компонента стане там правилом про
  однакові ключі.
- **Фаза 3, день 5, мутації й оптимістичні оновлення.** Сьогоднішня дія й оптимістичний показ через
  `fetcher.formData` отримають продовження: відкат при помилці й оновлення кешу.
- **Фаза 3, дні про форми.** Форми React 19 і React Hook Form розберуть перевірку полів під час набору й показ помилок
  біля кожного поля.
- **Фаза 3, день 13, тести з мережею.** Сьогоднішній підмінений `fetch` замінить бібліотека MSW, яка перехоплює
  справжні запити.
- **Фаза 5, день 1, розділення коду.** Властивість `lazy` дозволить почати лоадер, поки вантажиться код сторінки, і
  скоротить перше відкриття.

## Перевірте себе

**1. Батько й дитина вантажать дані в ефектах, кожен запит триває 500 мс, а батько, поки чекає, показує
«Завантаження…» без `<Outlet />`. Скільки людина чекає на всю сторінку і чому?**

<details><summary>Відповідь</summary>

Близько 1000 мс. Дитина з'являється лише після даних батька, тому її ефект і запит починаються тоді, коли запит
батька закінчився. Наш замір без уповільнення дав 1013 мс, а з уповільненням Slow 4G 1149 мс.

</details>

**2. Ті самі екрани переписали на лоадери. Лоадер батька триває 300 мс, лоадер дитини 500 мс. Коли React рендерить
батька?**

<details><summary>Відповідь</summary>

Приблизно на 500-й мілісекунді, разом із дитиною. Маршрутизатор запускає обидва лоадери в момент переходу й рендерить
сторінку, коли готові всі лоадери ланцюжка. У нашому досліді обидва компоненти вперше рендерилися на 510-й
мілісекунді.

</details>

**3. Людина клацнула посилання, а лоадери працюють ще секунду. Що вона бачить і як їй показати, що перехід триває?**

<details><summary>Відповідь</summary>

Вона бачить стару сторінку: маршрутизатор не рендерить нової, поки дані не готові. Показати перехід можна хуком
`useNavigation`, коли його `state` не дорівнює `idle`, або класом `pending`, який `NavLink` додає посиланню, на яке
клацнули. На першому відкритті старої сторінки немає, тому там потрібен `HydrateFallback`.

</details>

**4. Після успішної дії «Додати книжку» на екрані старий перелік. Компонент читає `useLoaderData`, кладе результат у
`useState` і ще вантажить книжки в ефекті із залежністю `[authorId]`. Що сталося?**

<details><summary>Відповідь</summary>

Маршрутизатор після дії перезапустив лоадер, і `useLoaderData` повернув новий перелік. Але компонент показує свій
стан, а `useState` бере аргумент лише як початкове значення. Ефект теж не перезапустився, бо `authorId` не змінився.
Треба прибрати стан і ефект і показувати те, що повертає `useLoaderData`.

</details>

**5. Дія повернула `data({ error: '…' }, { status: 400 })`. Чи перезапустяться лоадери сторінки?**

<details><summary>Відповідь</summary>

Ні. У режимі даних надсилання, яке закінчилося статусом 4xx чи 5xx, не перезапускає лоадерів. Наш тест після такої
дії не побачив жодного GET-запиту, а помилку компонент отримав через `useActionData`.

</details>

**6. Після входу через `<Form>` і дію, яка повертає `redirect(from)`, людина натискає «Назад» і знову бачить сторінку
входу. Чому і що змінити?**

<details><summary>Відповідь</summary>

Надсилання `<Form>` є переходом, і `redirect` після дії додав новий запис в історію, тож запис сторінки входу лишився
позаду. Функція `replace` створює таке саме перенаправлення, але заміняє поточний запис. У нашому тесті з `replace`
«Назад» повів на попередню сторінку, а не на вхід.

</details>

**7. Чим `<fetcher.Form>` відрізняється від `<Form>`?**

<details><summary>Відповідь</summary>

Обидві форми викликають дію маршруту, і після обох маршрутизатор перезапускає лоадери. Але `<Form>` є переходом: він
змінює `navigation.state` і додає запис в історію. Фетчер має власний `fetcher.state`, не змінює `navigation` і
адреси та не додає запису в історію. Тому фетчер зручний для дрібних дій на тій самій сторінці, як-от позначка
«прочитано».

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| водоспад | незалежні запити, що даремно чекають один одного; між компонентами виникає, коли дитина починає запит після даних батька |
| лоадер | функція маршруту, яку маршрутизатор викликає в момент переходу, до рендеру компонента, щоб завантажити дані |
| `useLoaderData` | хук, що повертає дані лоадера свого маршруту |
| `LoaderFunctionArgs` | тип аргументу лоадера з полями `params` і `request` |
| `request.signal` | сигнал скасування, який маршрутизатор подає, коли перехід скасовано |
| час до появи вмісту | у цій лекції: від клацання до моменту, коли в документі є всі дані сторінки |
| уповільнення мережі | штучне обмеження швидкості й мінімальна затримка, які задає Chrome, наприклад набір Slow 4G |
| `useNavigation` | хук зі станом переходу: `idle`, `loading` або `submitting`, і новою адресою в `location` |
| `HydrateFallback` | компонент, який маршрутизатор показує на першому відкритті, поки працюють лоадери |
| `data` | функція React Router, що створює дані зі статусом для лоадера чи дії |
| дія (action) | функція маршруту, яку маршрутизатор викликає, коли на адресу маршруту надіслано форму методом POST |
| `<Form>` | форма маршрутизатора: надсилання стає переходом, а поля приходять у дію як `FormData` |
| `useActionData` | хук, що повертає результат останньої дії свого маршруту |
| повторна перевірка (revalidation) | повторний запуск лоадерів сторінки після успішної дії |
| `?index` | параметр, яким форма в індексному маршруті позначає, що дію треба взяти в індексного маршруту, а не в батька |
| `replace` | функція, що перенаправляє з дії чи лоадера й заміняє поточний запис історії |
| фетчер (`useFetcher`) | окремий виконавець запитів до лоадерів і дій, який не змінює адреси й не додає запису в історію |
| оптимістичний показ | показ результату дії ще до відповіді сервера, на основі надісланої форми |

## Що читати далі

- [Розбір читання до цього дня](../reading/f3-d02-reading.md): що саме написано на сторінках `Data Loading`, `Actions`
  і `Pending UI`.
- `Revalidation Optimization`: посібник React Router про те, коли лоадери перезапускаються і як це обмежити полем
  `shouldRevalidate`.
- `Using Fetchers`: посібник React Router про фетчери, їхні стани й дані.
- `Index Query Param`: сторінка React Router про параметр `?index` у формах.
- `useNavigation`, `Form` і `data`: сторінки довідника React Router.
- `Build a React app from Scratch`, розділ `Data Fetching`: глава документації React про водоспади й лоадери.
- `Network features reference`: довідник Chrome про вкладку Network, уповільнення й стовпчик Waterfall.

---

Лекцію написано для цього курсу. Вона спирається на документацію React Router лінії 8 разом із журналом змін пакета
`react-router` до версії 8.5.3, на документацію React і допис у блозі React про завершення Create React App, на опис
протоколу інструментів розробника Chrome і код самих інструментів, де задано набори уповільнення, на документацію MDN
про `FormData` і на власні запуски, описані поруч із кожним результатом. Приклади коду з документації React Router
наведено за ліцензією MIT, решту переказано своїми словами, а права на ці тексти належать їхнім авторам.
