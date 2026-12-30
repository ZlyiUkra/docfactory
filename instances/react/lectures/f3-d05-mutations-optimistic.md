# Лекція. Фаза 3, день 5. Мутації й оптимістичні оновлення

Досі застосунок майже завжди лише читав дані з сервера: лоадери й кеш TanStack Query приносили їх, а екран показував.
Змінювали ви їх у дні «Лоадери й дії маршруту», коли дія маршруту надсилала відгук. Сьогодні зміну надсилає сама
бібліотека TanStack Query: людина позначає книжку прочитаною. Така зміна має дві незручності. По-перше, сервер
відповідає не одразу, і якщо екран чекає на відповідь, кнопка здається поламаною. По-друге, після зміни копія даних у
кеші більше не збігається з сервером. Сьогодні ви навчитеся надсилати зміну хуком `useMutation`, показувати її
результат ще до відповіді сервера, повертати все назад, якщо сервер відмовив, і просити в сервера справжні дані після
зміни. Скільки займає кожна частина, сказано в розділі «Як читати цю лекцію».

Числа й вивід у лекції отримано на React 19.3.1, TanStack Query 5.108.4, Vite 8.3.6 і TypeScript 6.0.3. Досліди
запускалися у Vitest 5.1.0 із середовищем jsdom 31.0.0, тобто в імітації документа браузера всередині Node, яка не
малює й не ходить у мережу. Тому мережу замінює підмінена функція `fetch`: вона відповідає через задану кількість
мілісекунд, уміє відповісти помилкою і записує в журнал кожен запит. 30 грудня 2026 року ми запустили ті самі файли ще
й у справжньому браузері, у Chrome 159 зі звичайним вікном: порядок рядків журналу й текст на екрані були ті самі. Дії
зі справжнім сервером ви зробите в Chrome у практиці дня, і там сказано, що показав наш запуск.

Документація TanStack Query на сервері документації `tanstack-query-docs` доходить до версії 5.103.3, а ваш проєкт
ставить 5.108.4. Тому ми прочитали посібники `Mutations` і `Optimistic Updates` у сховищі коду TanStack Query в обох
версіях. Сховище позначає кожен випуск міткою, тобто назвою, прив'язаною до стану коду в мить випуску, і за мітками
обох версій, 5.103.3 і 5.108.4, видно обидва тексти. `Optimistic Updates` однаковий, а в `Mutations` змінилися лише
посилання і приклад про збереження змін між запусками, який сьогодні не потрібен. Сервер `tanstack-query-docs`
питайте з версією `5`, а сторінку `useOptimistic` шукайте на сервері `react-docs`.

Практика дня продовжує прокат спорядження: там ви поставите речі вподобання. Щоб не показувати розв'язку, лекція бере
інший об'єкт: домашню бібліотеку, де біля кожної книжки є кнопка «Прочитано».

Щоб запускати досліди, створіть теку `spa/src/lab/f3-d05/` і зберігайте файли лекції в ній: назва файла стоїть над
кожним кодом. Команди запуску виконують з теки `spa`. Пакет `@tanstack/react-query`, який потрібен дослідам, ви
встановили в день 3 цієї фази. Теку лишіть до третьої частини дня: файли `api.ts`, `fake-api.ts` і `books.ts` потрібні
дослідам усіх трьох частин. Коли її прибрати, скаже практика частини 3.

**Після лекції ви зможете пояснити:**

- що таке мутація і чим `useMutation` відрізняється від `useQuery`;
- що повертає `useMutation` у кожному рендері: `status`, `isPending`, `variables`, `data`, `error`;
- чим `mutate` відрізняється від `mutateAsync`, коли сервер відповідає помилкою;
- навіщо після зміни викликати `invalidateQueries` і чому з `onSettled` повертають проміс;
- як оптимістична зміна через кеш використовує `onMutate`, `onError` і `onSettled`;
- навіщо `onMutate` починають із `cancelQueries`;
- коли простіше показати зміну через `variables`, не чіпаючи кешу;
- що робить хук `useOptimistic` із самого React і чим він відрізняється від оптимістичної зміни кешу;
- що буде, якщо забути відкат і перезапит.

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
| 1 | Мутація | зміна, на яку людина чекає; мутація проти запиту; що повертає `useMutation` у кожному рендері; `mutate` і `mutateAsync` при помилці; `invalidateQueries` після зміни; чотири функції зворотного виклику | 25 хвилин | надіслати зміну хуком `useMutation`, показати її стан і після неї перезапитати дані |
| 2 | Оптимістична зміна через кеш | шість кроків оптимістичної зміни через кеш; `onMutate`, `onError` і `onSettled` на успіху й на помилці; чому повідомлення про помилку з'являється пізніше; навіщо `cancelQueries` | 20 хвилин | показати зміну до відповіді сервера, відкотити її при помилці й пояснити, навіщо `onMutate` починають із `cancelQueries` |
| 3 | Інші способи й пастка | оптимістична зміна через `variables`; хук `useOptimistic` у самому React; пастка зміни без відкату й без перезапиту; як перевірити самому; запитання за всю лекцію | 25 хвилин | вибрати між зміною кешу, `variables` і `useOptimistic` і помітити зміну без відкату |

**Разом на всю лекцію:** 70 хвилин.

## Частина 1 з 3. Мутація

Ця частина починає з кнопки «Прочитано», яка пів секунди нічого не показує. Перш ніж показувати зміну наперед, треба
навчитися надсилати її взагалі. Ви розберете хук `useMutation`, побачите, що він повертає в кожному рендері, і
дізнаєтеся, як після зміни попросити в сервера справжні дані.

## Зміна, на яку людина чекає

Уявіть кнопку «Прочитано» біля книжки. Людина клацає, браузер надсилає на сервер запит «книжка 11 тепер прочитана», а
сервер відповідає через пів секунди. Якщо екран змінюється лише після відповіді, то пів секунди після клацання нічого
не відбувається. Людина не знає, чи клацання спрацювало, і часто клацає ще раз. Картка дня каже про це так: якщо
число змінюється лише після відповіді сервера, кнопка здається поламаною.

Є два способи з цим упоратися. Перший: одразу показати, що запит іде, наприклад написом «Зберігаю…». Другий:
одразу показати результат, ніби сервер уже погодився, а якщо він відмовить, тихо повернути все назад і сказати про
помилку. Другий спосіб називають **оптимістичним оновленням**: інтерфейс «оптимістично» вірить, що зміна вдасться.
Більшість змін справді вдається, тому людина майже завжди бачить миттєвий результат.

Перш ніж показувати зміну наперед, треба навчитися надсилати її взагалі. Для цього в TanStack Query є хук
`useMutation`.

## Мутація: `useMutation`

Посібник `Mutations` пояснює різницю так. Запити, тобто `useQuery`, читають дані. **Мутації** змінюють дані на
сервері: створюють, оновлюють, видаляють записи або запускають на сервері якусь дію. Запит бібліотека може повторити
сама, коли захоче, бо читання нічого не змінює. Мутацію вона запускає лише тоді, коли ви її викличете, і за
замовчуванням не повторює після помилки, бо повтор зміни може зробити зайве.

Спершу два допоміжні файли, якими користуються всі досліди лекції. Перший містить тип книжки і дві функції запиту.
Нова тут лише `patchJson`: вона надсилає запит методом PATCH, тобто просить сервер змінити частину запису, і повертає
оновлений запис. Параметр `signal` функції `getJson` — це сигнал скасування. TanStack Query передає його у функцію
запиту, і коли запит більше не потрібен, `fetch` обривається. Він знадобиться в частині 2.

Файл `spa/src/lab/f3-d05/api.ts`:

```ts
// Типи даних бібліотеки й дві функції запиту до API: прочитати й змінити.
export type Book = { id: number; title: string; read: boolean }

// GET-запит: повертає розібраний JSON або кидає помилку зі статусом відповіді.
export async function getJson<T>(path: string, signal?: AbortSignal): Promise<T> {
  const res = await fetch(path, { signal })
  if (!res.ok) throw new Error(`${path}: ${res.status}`)
  return (await res.json()) as T
}

// PATCH-запит із тілом JSON: просить сервер змінити частину запису й повертає оновлений запис.
export async function patchJson<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(path, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) throw new Error(`${path}: ${res.status}`)
  return (await res.json()) as T
}
```

Другий файл підміняє `fetch` у тестах. Функцію `vi.stubGlobal` дає Vitest: на час тесту вона замінює глобальну
функцію `fetch` поданою. Підмінений сервер тримає дві книжки в пам'яті, відповідає на GET переліком, а на PATCH
змінює книжку. Поле `failNextPatch` дозволяє тесту попросити, щоб наступний PATCH закінчився статусом 500, тобто
помилкою сервера.

Файл `spa/src/lab/f3-d05/fake-api.ts`:

```ts
// Підмінений fetch для дослідів у jsdom, де справжньої мережі немає. «Сервер» тримає книжки автора в пам'яті,
// відповідає через задану кількість мілісекунд і записує в журнал старт і відповідь кожного запиту.
import { vi } from 'vitest'

export const log: string[] = []
let t0 = performance.now()
export const now = () => Math.round((performance.now() - t0) / 10) * 10
export function resetClock() {
  t0 = performance.now()
  log.length = 0
}

// «База» сервера. Тест може змінити її, ніби книжку позначив хтось інший.
export const server = { books: [] as { id: number; title: string; read: boolean }[], failNextPatch: false }

// Адреси: GET /api/books — усі книжки; PATCH /api/books/11 з тілом { "read": true } — змінити книжку 11.
// Якщо server.failNextPatch дорівнює true, наступний PATCH відповідає статусом 500 і нічого не змінює.
// delay — затримка відповіді на GET, patchDelay — на PATCH; за замовчуванням однакові.
export function installFakeApi(delay = 100, patchDelay = delay) {
  server.books = [
    { id: 11, title: 'Лісова пісня', read: false },
    { id: 12, title: 'Камінний господар', read: false },
  ]
  server.failNextPatch = false
  resetClock()
  vi.stubGlobal('fetch', (path: string, init?: RequestInit) => {
    const method = init?.method ?? 'GET'
    log.push(`${now()} мс: старт ${method} ${path}`)
    return new Promise<Response>((resolve, reject) => {
      const timer = setTimeout(() => {
        log.push(`${now()} мс: відповідь ${method} ${path}`)
        if (method === 'GET') return resolve(Response.json(structuredClone(server.books)))
        if (server.failNextPatch) {
          server.failNextPatch = false
          return resolve(Response.json({ error: 'boom' }, { status: 500 }))
        }
        const id = Number(path.split('/').at(-1))
        const book = server.books.find((b) => b.id === id)!
        Object.assign(book, JSON.parse(String(init?.body)))
        resolve(Response.json(structuredClone(book)))
      }, method === 'PATCH' ? patchDelay : delay)
      init?.signal?.addEventListener('abort', () => {
        clearTimeout(timer)
        log.push(`${now()} мс: скасовано ${method} ${path}`)
        reject(init.signal!.reason)
      })
    })
  })
}
```

Тепер найпростіша мутація. Компонент має кнопку «Прочитано», яка позначає книжку 11. Хук `useMutation` отримує
об'єкт опцій із полем `mutationFn`, тобто функцією мутації. Вона отримує один аргумент, тут номер книжки, і повертає
проміс із відповіддю сервера. Хук повертає об'єкт, у якому є функція `mutate`: виклик `mutate(11)` запускає функцію
мутації з аргументом 11. Компонент записує в журнал кожен свій рендер разом із полями результату. Тест клацає двічі:
перший раз сервер погоджується, другий раз відповідає помилкою.

Тест користується бібліотекою Testing Library. Функція `render` малює компонент у документі jsdom,
`screen.getByRole('button')` знаходить на ньому кнопку, а `fireEvent.click` клацає її. `QueryClientProvider` дає
компонентам клієнт запитів, без якого `useMutation` не працює. Функція `act` чекає, поки React виконає оновлення,
заплановані всередині неї. Тут у ній тест просто чекає 200 мс, щоб сервер встиг відповісти, а React встиг перемалювати
компонент.

Файл `spa/src/lab/f3-d05/states.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d05/states.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Що повертає useMutation у кожному рендері: успішна зміна, потім зміна, на яку сервер відповів помилкою.
import { QueryClient, QueryClientProvider, useMutation } from '@tanstack/react-query'
import { act, fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'
import { patchJson, type Book } from './api'
import { installFakeApi, log, now, server } from './fake-api'

function MarkRead() {
  const mutation = useMutation({
    mutationFn: (id: number) => patchJson<Book>(`/api/books/${id}`, { read: true }),
  })
  log.push(
    `${now()} мс: рендер status=${mutation.status} isPending=${mutation.isPending} variables=${mutation.variables} ` +
      `data=${mutation.data ? mutation.data.title : 'undefined'} error=${mutation.error ? mutation.error.message : 'null'}`,
  )
  return <button onClick={() => mutation.mutate(11)}>Прочитано</button>
}

test('стани useMutation', async () => {
  installFakeApi(100)
  render(<QueryClientProvider client={new QueryClient()}><MarkRead /></QueryClientProvider>)
  fireEvent.click(screen.getByRole('button'))
  await act(() => new Promise((r) => setTimeout(r, 200)))
  server.failNextPatch = true // наступна зміна закінчиться статусом 500
  fireEvent.click(screen.getByRole('button'))
  await act(() => new Promise((r) => setTimeout(r, 200)))
  console.log(log.join('\n'))
})
```

```text
$ npx vitest run src/lab/f3-d05/states.test.tsx --reporter=verbose --disable-console-intercept
10 мс: рендер status=idle isPending=false variables=undefined data=undefined error=null
90 мс: старт PATCH /api/books/11
90 мс: рендер status=pending isPending=true variables=11 data=undefined error=null
190 мс: відповідь PATCH /api/books/11
190 мс: рендер status=success isPending=false variables=11 data=Лісова пісня error=null
290 мс: старт PATCH /api/books/11
290 мс: рендер status=pending isPending=true variables=11 data=undefined error=null
390 мс: відповідь PATCH /api/books/11
390 мс: рендер status=error isPending=false variables=11 data=undefined error=/api/books/11: 500
 ✓ src/lab/f3-d05/states.test.tsx > стани useMutation
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

У команді запуску прапорець `--reporter=verbose` просить Vitest надрукувати назву кожного тесту з позначкою «✓», а
`--disable-console-intercept` друкує вивід `console.log` одразу, без рамок Vitest. Пройдемо журнал по рядках.

**Перший рендер.** До клацання `status` дорівнює `idle`, тобто мутацію ще не запускали. `variables`, `data` і `error`
порожні. Перший рядок має 10 мс, а старт запиту 90 мс. Більша частина цього часу пішла не на клацання, а на
пошук кнопки: перший у файлі виклик `screen.getByRole` повільний. Документація Testing Library попереджає, що
обчислення для пошуку за роллю бувають дорогими. У нашому окремому замірі перший такий виклик зайняв близько 100 мс, а
другий 5 мс.

**Клацання і `pending`.** Після `mutate(11)` стартував PATCH, а компонент відрендерився зі `status=pending` і
`isPending=true`: мутація йде. Поле `variables` дорівнює 11, тобто аргументу, з яким викликали `mutate`. Воно
знадобиться в частині 3, щоб показати зміну наперед, не чіпаючи кешу.

**Успіх.** Сервер відповів через 100 мс, і `status` став `success`, а в `data` лежить оновлена книжка «Лісова
пісня», яку повернув сервер.

**Помилка.** Другий PATCH сервер закінчив статусом 500. Функція `patchJson` кинула помилку, і мутація перейшла в
`status=error`, а в `error` лежить повідомлення `/api/books/11: 500`. Поле `variables` знову 11: посібник `Optimistic
Updates` окремо наголошує, що після помилки `variables` не очищуються.

Посібник `Mutations` перелічує чотири стани: `idle`, `pending`, `error` і `success`, кожен із коротким полем
`isIdle`, `isPending`, `isError`, `isSuccess`. Порівняйте з `useQuery`: там є ще поле `fetchStatus`, бо запит може
йти фоном, коли дані вже є. У мутації такого немає: вона або йде, або закінчилася.

### `mutate` і `mutateAsync`

Зверніть увагу: коли сервер відповів помилкою, код компонента нічого не зловив і не впав. Функція `mutate` не кидає
помилку туди, де її викликали: помилка потрапляє лише в поле `error`. Якщо ж потрібен проміс, який можна чекати
словом `await` і ловити в `try`, посібник `Mutations`, розділ `Promises`, радить `mutateAsync`. Перевіримо обидві.
Функція `renderHook` з Testing Library показує хук у маленькому тестовому компоненті й дає доступ до його результату
через `result.current`. Параметр `wrapper` загортає цей тестовий компонент у `QueryClientProvider`, бо без клієнта
запитів хук не працює.

Файл `spa/src/lab/f3-d05/mutate-async.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d05/mutate-async.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// mutate і mutateAsync, коли сервер відповідає помилкою: хто з них кидає помилку в код, що їх викликав.
import { QueryClient, QueryClientProvider, useMutation } from '@tanstack/react-query'
import { act, renderHook } from '@testing-library/react'
import type { ReactNode } from 'react'
import { test } from 'vitest'
import { patchJson, type Book } from './api'
import { installFakeApi, server } from './fake-api'

test('mutate і mutateAsync', async () => {
  installFakeApi(50)
  const client = new QueryClient()
  const wrapper = ({ children }: { children: ReactNode }) => <QueryClientProvider client={client}>{children}</QueryClientProvider>
  // renderHook показує хук у маленькому тестовому компоненті й дає доступ до його результату.
  const { result } = renderHook(
    () => useMutation({ mutationFn: (id: number) => patchJson<Book>(`/api/books/${id}`, { read: true }) }),
    { wrapper },
  )
  server.failNextPatch = true
  try {
    const returned = result.current.mutate(11)
    console.log('mutate повернула:', returned)
  } catch {
    console.log('mutate кинула помилку')
  }
  await act(() => new Promise((r) => setTimeout(r, 100)))
  console.log('після mutate: status =', result.current.status, '| error =', result.current.error?.message)

  server.failNextPatch = true
  try {
    await act(() => result.current.mutateAsync(11))
    console.log('mutateAsync виконалася')
  } catch (error) {
    console.log('mutateAsync кинула помилку:', (error as Error).message)
  }
})
```

```text
$ npx vitest run src/lab/f3-d05/mutate-async.test.tsx --reporter=verbose --disable-console-intercept
mutate повернула: undefined
після mutate: status = error | error = /api/books/11: 500
mutateAsync кинула помилку: /api/books/11: 500
 ✓ src/lab/f3-d05/mutate-async.test.tsx > mutate і mutateAsync
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

`mutate` повернула `undefined` і нічого не кинула, а помилка опинилася в полях `status` і `error`. `mutateAsync`
кинула помилку в блок `catch`. Тому в обробнику кнопки зазвичай пишуть `mutate`: помилку покаже компонент за полем
`isError`. `mutateAsync` потрібна, коли після мутації треба ще щось зробити по черзі, наприклад перейти на іншу
сторінку. Тоді помилку треба ловити самому, інакше вийде необроблене відхилення промісу, тобто помилка промісу, яку
ніхто не зловив. Node і браузер повідомляють про таку помилку окремо, як пояснювала лекція «Асинхронність» у фазі 0.

## Після зміни: `invalidateQueries`

Мутація змінила книжку на сервері, а перелік книжок у кеші про це не знає: там досі `read: false`. Учорашня лекція
«Лоадер плюс кеш», розділ «`invalidateQueries`: «ці дані застаріли»», показала, як сказати бібліотеці, що записи
застаріли: вона позначає їх застарілими і перезапитує ті, які зараз показує екран. Посібник `Mutations` називає саме
`invalidateQueries` і `setQueryData` головними помічниками мутації.

Щоб викликати щось після мутації, `useMutation` має чотири функції зворотного виклику, тобто функції, які бібліотека
сама викличе в потрібну мить. Посібник `Mutations`, розділ `Mutation Side Effects`, описує їх так:

- `onMutate(variables, context)` бібліотека викликає перед функцією мутації. Те, що вона поверне, бібліотека передасть
  у три наступні функції. У документації це значення називається `onMutateResult`.
- `onError(error, variables, onMutateResult, context)` викликається, якщо мутація закінчилася помилкою.
- `onSuccess(data, variables, onMutateResult, context)` викликається, якщо мутація вдалася.
- `onSettled(data, error, variables, onMutateResult, context)` викликається після будь-якого кінця, вдалого чи ні.

Останній аргумент `context` у версії 5.108.4 має поле `client`, тобто той самий клієнт запитів. У наших прикладах
клієнт береться хуком `useQueryClient`, тому `context` нам не знадобиться, але в посібниках ви побачите
`context.client.invalidateQueries(...)`.

Ще одне правило з того самого розділу: якщо функція зворотного виклику повертає проміс, бібліотека чекає на нього,
перш ніж іти далі. Тому з `onSettled` повертають проміс `invalidateQueries`: мутація лишається в стані `pending`, доки
перелік не прийде з сервера заново. Посібник `Optimistic Updates` прямо радить так робити. До чого це веде,
видно в частині 2, у досліді розділу «Оптимістична зміна через кеш».

## Що винести з частини 1

- Мутація змінює дані на сервері. Бібліотека запускає її лише за вашим викликом і за замовчуванням не повторює.
- `useMutation` отримує `mutationFn` і повертає `mutate`, а також поля `status`, `isPending`, `variables`, `data` і
  `error`.
- Мутація має чотири стани: `idle`, `pending`, `error` і `success`. Після помилки `variables` не очищуються.
- `mutate` не кидає помилку туди, де її викликали, а `mutateAsync` повертає проміс, який треба ловити самому.
- Після зміни запис кешу застарів, тому його позначають `invalidateQueries`.
- `onMutate`, `onError`, `onSuccess` і `onSettled` бібліотека викликає сама. Проміс, повернений з `onSettled`, тримає
  мутацію в `pending`.

## Зупинка після частини 1: перевірте себе

**1. Чим `useMutation` відрізняється від `useQuery`, коли сервер відповів помилкою?**

<details><summary>Відповідь</summary>

`useQuery` сам повторює запит, бо читання нічого не змінює. Мутацію бібліотека за замовчуванням не повторює, бо повтор
зміни може зробити зайве.

</details>

**2. Обробник кнопки викликає `mutate(11)`, а сервер відповів 500. Чи впаде код обробника?**

<details><summary>Відповідь</summary>

Ні. `mutate` не кидає помилку, вона потрапляє в поле `error`, і компонент показує її за `isError`.

</details>

**3. Чому мутація лишається в `pending`, поки перелік не прийшов заново?**

<details><summary>Відповідь</summary>

`onSettled` повертає проміс `invalidateQueries`, а бібліотека чекає на проміс функції зворотного виклику, перш ніж
закінчити мутацію.

</details>

## Частина 2 з 3. Оптимістична зміна через кеш

Перша частина навчила надсилати зміну і перезапитувати дані після неї. Тепер зміну показують ще до відповіді сервера.
Ця частина робить це через сам запис кешу, тому зміну одразу бачить кожен компонент, що читає цей запис. Знадобляться
функції зворотного виклику з першої частини.

## Оптимістична зміна через кеш

Тепер покажемо зміну наперед. Перший спосіб, який описує посібник `Optimistic Updates`, розділ `Via the cache`, змінює
сам запис кешу. Тоді зміну одразу бачить кожен компонент, що читає цей запис. Порядок такий:

1. У `onMutate` зупинити запити цього запису, які вже йдуть. Чому це потрібно, покаже окремий дослід.
2. Зберегти знімок, тобто те, що лежало в кеші до зміни, методом `getQueryData`.
3. Змінити запис методом `setQueryData`, ніби сервер уже погодився.
4. Повернути знімок з `onMutate`, щоб він дійшов до `onError`.
5. У `onError` покласти знімок назад, тобто відкотити зміну.
6. В `onSettled`, після успіху чи помилки, позначити запис застарілим через `invalidateQueries`, щоб отримати від
   сервера справжні дані.

Ось цей порядок у коді. Хук `useMarkRead` лежить окремо від компонента, бо правило лінту
`react-refresh/only-export-components` не пускає в один файл компоненти й інші функції, як пояснювала лекція
«Лоадери й дії маршруту». Параметр `cancel` потрібен лише для досліду, який вимикає перший крок.

Файл `spa/src/lab/f3-d05/books.ts`:

```ts
// Опис запиту переліку книжок і хук, що позначає книжку прочитаною з оптимістичною зміною кешу.
// Компонент лежить окремо, у BookList.tsx: правило лінту react-refresh/only-export-components не пускає в один файл
// компоненти й інші функції.
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { getJson, patchJson, type Book } from './api'

export const booksKey = ['books']
export const booksQuery = { queryKey: booksKey, queryFn: ({ signal }: { signal: AbortSignal }) => getJson<Book[]>('/api/books', signal), staleTime: 30_000 }

// Оптимістична зміна через кеш: запис ['books'] змінюється одразу, а при помилці повертається до знімка.
// Параметр cancel вимикає крок cancelQueries, щоб показати, навіщо він потрібен.
export function useMarkRead({ cancel = true } = {}) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: number) => patchJson<Book>(`/api/books/${id}`, { read: true }),
    onMutate: async (id) => {
      // Зупинити запити переліку, які вже йдуть, щоб їхня відповідь не перезаписала нашу зміну.
      if (cancel) await queryClient.cancelQueries({ queryKey: booksKey })
      // Знімок: що лежало в кеші до зміни.
      const previous = queryClient.getQueryData<Book[]>(booksKey)
      // Оптимістична зміна: книжка вже прочитана, хоча сервер ще не відповів.
      queryClient.setQueryData<Book[]>(booksKey, (old) => old?.map((b) => (b.id === id ? { ...b, read: true } : b)))
      return { previous }
    },
    // Помилка: повернути знімок.
    onError: (_error, _id, onMutateResult) => {
      queryClient.setQueryData(booksKey, onMutateResult?.previous)
    },
    // Успіх чи помилка: попросити справжній перелік у сервера.
    onSettled: () => queryClient.invalidateQueries({ queryKey: booksKey }),
  })
}
```

Розберемо нове. Метод `cancelQueries` зупиняє запити з таким початком ключа, які зараз ідуть. Він повертає проміс,
тому перед ним стоїть `await`. Метод `setQueryData` отримує ключ і функцію, яка з поточних даних робить нові. Тут
вона проходить перелік методом `map` і для книжки з потрібним номером повертає копію з `read: true`. Решту книжок вона
лишає як є. Копію, а не зміну старого об'єкта, роблять тому, що бібліотека й React помічають зміну, лише коли
отримують новий об'єкт, як пояснювала лекція «Об'єкти й масиви в стані» у фазі 1. Знак `?.` після `old` потрібен,
бо запису може ще не бути. Число `30_000` у `staleTime` означає 30 000 мс, тобто 30 секунд: риска лише розділяє
розряди, щоб число легше читалося. Поки дані молодші за 30 секунд, бібліотека вважає їх свіжими і сама їх не
перезапитує.

Компонент показує перелік і кнопку біля кожної непрочитаної книжки. Під переліком він показує повідомлення, якщо
мутація закінчилася помилкою.

Файл `spa/src/lab/f3-d05/BookList.tsx`:

```tsx
// Перелік книжок із кнопкою «Прочитано» біля кожної непрочитаної; зміну робить хук useMarkRead з books.ts.
import { useQuery } from '@tanstack/react-query'
import { booksQuery, useMarkRead } from './books'

// Перелік: «✓» перед прочитаною книжкою і кнопка біля кожної непрочитаної.
export function BookList({ cancel = true }: { cancel?: boolean }) {
  const { data } = useQuery(booksQuery)
  const markRead = useMarkRead({ cancel })
  if (!data) return <p>Завантаження книжок…</p>
  return (
    <>
      <ul>
        {data.map((b) => (
          <li key={b.id}>
            <span>{(b.read ? '✓ ' : '') + b.title}</span>{' '}
            {!b.read && <button onClick={() => markRead.mutate(b.id)}>Прочитано: {b.title}</button>}
          </li>
        ))}
      </ul>
      {markRead.isError && <p role="alert">Не вдалося зберегти: {markRead.error.message}</p>}
    </>
  )
}
```

Атрибут `role="alert"` позначає повідомлення як важливе: програма читання з екрана прочитає його одразу, а тест
знаходить повідомлення за цією роллю.

Дослід клацає «Прочитано» біля «Лісової пісні» і дивиться на екран через 20, 150 і 300 мс. Сервер відповідає через
100 мс. Цикл `for` запускає той самий тест двічі: спершу сервер погоджується, потім відповідає помилкою. У тесті є
кілька помічників:

- `wait(ms)` чекає задану кількість мілісекунд усередині `act`;
- `shown()` збирає назви книжок з екрана й дописує повідомлення про помилку, якщо воно є;
- `screen.findByRole` чекає, поки кнопка з'явиться, бо перелік приходить через 100 мс, а `getByRole` шукає її одразу;
- `retry: false` вимикає повтор запиту після помилки, щоб тест не чекав повторів;
- `resetClock()` перед клацанням обнуляє годинник журналу, тож час далі рахується від клацання.

Файл `spa/src/lab/f3-d05/via-cache.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d05/via-cache.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Оптимістична зміна через кеш: що на екрані через 20 мс після клацання, після відповіді сервера і після
// повторного запиту переліку. Спершу сервер погоджується, потім відповідає помилкою.
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'
import { BookList } from './BookList'
import { installFakeApi, log, now, resetClock, server } from './fake-api'

const wait = (ms: number) => act(() => new Promise((r) => setTimeout(r, ms)))
// Що на екрані: назви книжок із позначкою «✓» і повідомлення про помилку, якщо воно є.
const shown = () =>
  [...document.querySelectorAll('li span')].map((s) => s.textContent).join(' | ') +
  (screen.queryByRole('alert') ? ` [${screen.getByRole('alert').textContent}]` : '')

for (const fail of [false, true]) {
  test(fail ? 'сервер відповів помилкою' : 'сервер погодився', async () => {
    installFakeApi(100)
    render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}><BookList /></QueryClientProvider>)
    await screen.findByRole('button', { name: 'Прочитано: Лісова пісня' })
    server.failNextPatch = fail
    resetClock()
    fireEvent.click(screen.getByRole('button', { name: 'Прочитано: Лісова пісня' }))
    for (const at of [20, 150, 300]) {
      await wait(at - now())
      log.push(`${now()} мс: на екрані ${shown()}`)
    }
    console.log(`${fail ? 'помилка' : 'успіх'}:\n  ` + log.join('\n  '))
  })
}
```

```text
$ npx vitest run src/lab/f3-d05/via-cache.test.tsx --reporter=verbose --disable-console-intercept
успіх:
  10 мс: старт PATCH /api/books/11
  20 мс: на екрані ✓ Лісова пісня | Камінний господар
  110 мс: відповідь PATCH /api/books/11
  110 мс: старт GET /api/books
  150 мс: на екрані ✓ Лісова пісня | Камінний господар
  210 мс: відповідь GET /api/books
  300 мс: на екрані ✓ Лісова пісня | Камінний господар
 ✓ src/lab/f3-d05/via-cache.test.tsx > сервер погодився
помилка:
  0 мс: старт PATCH /api/books/11
  20 мс: на екрані ✓ Лісова пісня | Камінний господар
  100 мс: відповідь PATCH /api/books/11
  100 мс: старт GET /api/books
  150 мс: на екрані Лісова пісня | Камінний господар
  200 мс: відповідь GET /api/books
  310 мс: на екрані Лісова пісня | Камінний господар [Не вдалося зберегти: /api/books/11: 500]
 ✓ src/lab/f3-d05/via-cache.test.tsx > сервер відповів помилкою
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

**Успіх.** Уже через 20 мс, ще до відповіді сервера, перед «Лісовою піснею» стоїть «✓»: `onMutate` змінив запис
кешу, а компонент, що його читає, відрендерився. На 110-й мілісекунді прийшла відповідь на PATCH, і одразу стартував
GET переліку: це `onSettled` викликав `invalidateQueries`. Після відповіді на GET у кеші лежать справжні дані з
сервера, і в них книжка теж прочитана, тож екран не змінився. Людина побачила результат миттєво і більше нічого не
помітила.

**Помилка.** Через 20 мс так само стоїть «✓». На 100-й мілісекунді сервер відповів статусом 500. Бібліотека
викликала `onError`, і той поклав у кеш знімок, тож «✓» зник: через 150 мс книжка знову непрочитана. Повідомлення ж
з'явилося лише в останньому рядку журналу, після відповіді на GET. Причина в промісі, який повертає `onSettled`: поки
`invalidateQueries` не закінчилася, мутація лишається в стані `pending`, і поле `isError` ще `false`. Якщо
повідомлення має з'явитися разом із відкатом, у `onSettled` можна не повертати проміс, тобто записати виклик у
фігурних дужках без `return`. Тоді мутація закінчиться одразу, а перелік оновиться фоном.

### Навіщо `cancelQueries`

Перший крок `onMutate` легко прийняти за зайвий. Перевіримо, що станеться без нього. У досліді нижче перелік саме
перезапитується в мить клацання, наприклад бо людина повернулася на вкладку або інший компонент викликав
`invalidateQueries`. Тест імітує це викликом `invalidateQueries` перед клацанням. Слово `void` перед цим викликом
каже, що тест свідомо не чекає на його проміс: перезапит іде, а тест одразу клацає. Сервер віддає перелік за 100 мс, а
зміну зберігає за 200 мс. Тест запускається двічі: з `cancelQueries` і без нього.

Файл `spa/src/lab/f3-d05/race.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d05/race.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Людина клацає «Прочитано», поки перелік саме перезапитується. Що на екрані, якщо onMutate не зупиняє цей запит?
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'
import { BookList } from './BookList'
import { booksKey } from './books'
import { installFakeApi, log, now, resetClock } from './fake-api'

const wait = (ms: number) => act(() => new Promise((r) => setTimeout(r, ms)))
const shown = () => [...document.querySelectorAll('li span')].map((s) => s.textContent).join(' | ')

for (const cancel of [false, true]) {
  test(cancel ? 'з cancelQueries' : 'без cancelQueries', async () => {
    // Перелік сервер віддає за 100 мс, а зміну зберігає за 200 мс.
    installFakeApi(100, 200)
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    render(<QueryClientProvider client={client}><BookList cancel={cancel} /></QueryClientProvider>)
    await screen.findByRole('button', { name: 'Прочитано: Лісова пісня' })
    resetClock()
    // Перелік саме перезапитується, наприклад бо людина повернулася на вкладку.
    void client.invalidateQueries({ queryKey: booksKey })
    fireEvent.click(screen.getByRole('button', { name: 'Прочитано: Лісова пісня' }))
    for (const at of [20, 150, 250, 400]) {
      await wait(at - now())
      log.push(`${now()} мс: на екрані ${shown()}`)
    }
    console.log(`${cancel ? 'з cancelQueries' : 'без cancelQueries'}:\n  ` + log.join('\n  '))
  })
}
```

```text
$ npx vitest run src/lab/f3-d05/race.test.tsx --reporter=verbose --disable-console-intercept
без cancelQueries:
  0 мс: старт GET /api/books
  10 мс: старт PATCH /api/books/11
  20 мс: на екрані ✓ Лісова пісня | Камінний господар
  100 мс: відповідь GET /api/books
  150 мс: на екрані Лісова пісня | Камінний господар
  210 мс: відповідь PATCH /api/books/11
  210 мс: старт GET /api/books
  250 мс: на екрані Лісова пісня | Камінний господар
  310 мс: відповідь GET /api/books
  400 мс: на екрані ✓ Лісова пісня | Камінний господар
 ✓ src/lab/f3-d05/race.test.tsx > без cancelQueries
з cancelQueries:
  0 мс: старт GET /api/books
  0 мс: скасовано GET /api/books
  0 мс: старт PATCH /api/books/11
  20 мс: на екрані ✓ Лісова пісня | Камінний господар
  150 мс: на екрані ✓ Лісова пісня | Камінний господар
  200 мс: відповідь PATCH /api/books/11
  200 мс: старт GET /api/books
  250 мс: на екрані ✓ Лісова пісня | Камінний господар
  300 мс: відповідь GET /api/books
  410 мс: на екрані ✓ Лісова пісня | Камінний господар
 ✓ src/lab/f3-d05/race.test.tsx > з cancelQueries
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

**Без `cancelQueries`.** GET переліку стартував на нульовій мілісекунді, а PATCH на 10-й. Через 20 мс «✓» стоїть: це
оптимістична зміна. На 100-й мілісекунді прийшла відповідь на GET, яку сервер склав ще до того, як зберіг зміну, тобто
з `read: false`. Бібліотека поклала її в кеш поверх оптимістичної зміни, і через 150 мс «✓» зник. Людина бачить, що
її клацання скасувалося, хоча помилки не було. Лише після відповіді на PATCH `onSettled` перезапитав перелік, і на
400-й мілісекунді «✓» повернувся. Отже, позначка блимнула: з'явилася, зникла на 200 мс і з'явилася знову.

**З `cancelQueries`.** Відразу після старту GET у журналі стоїть «скасовано GET /api/books»: `onMutate` зупинив
запит, і його відповідь у кеш не потрапила. Скасувати сам мережевий запит вдалося тому, що функція запиту переліку
передає сигнал скасування `signal` у `getJson`, як учила лекція «Серверний стан: TanStack Query». «✓» стоїть увесь
час. Довідник `cancelQueries` пояснює саме це призначення: зупинити запити, які вже йдуть, щоб їхня відповідь не
перезаписала оптимістичну зміну.

## Що винести з частини 2

- Оптимістична зміна через кеш має шість кроків: зупинити запити, зберегти знімок, змінити запис, повернути знімок,
  відкотити при помилці й перезапитати в `onSettled`.
- `setQueryData` отримує функцію, яка робить новий перелік із копією зміненої книжки, бо зміну помічають лише в новому
  об'єкті.
- На успіху людина бачить результат миттєво, а справжні дані тихо приходять після.
- На помилці `onError` повертає знімок, і позначка зникає. Повідомлення з'являється після перезапиту, якщо `onSettled`
  повертає проміс.
- `cancelQueries` зупиняє запит переліку, який уже йде, щоб його стара відповідь не перезаписала оптимістичну зміну.

## Зупинка після частини 2: перевірте себе

**1. Навіщо `onMutate` повертає знімок кешу?**

<details><summary>Відповідь</summary>

Бібліотека передає значення, повернене з `onMutate`, у `onError`, і там знімок кладуть назад, щоб відкотити зміну.

</details>

**2. Без `cancelQueries` позначка «✓» з'явилася, зникла на 200 мс і з'явилася знову. Чому?**

<details><summary>Відповідь</summary>

Запит переліку стартував до зміни, і його відповідь з `read: false` лягла в кеш поверх оптимістичної зміни. Лише
перезапит після мутації повернув позначку.

</details>

**3. Як зробити, щоб повідомлення про помилку з'явилося разом із відкатом, а не після перезапиту?**

<details><summary>Відповідь</summary>

Не повертати проміс з `onSettled`, тобто викликати `invalidateQueries` у фігурних дужках без `return`. Тоді мутація
закінчиться одразу.

</details>

## Частина 3 з 3. Інші способи й пастка

Друга частина показала оптимістичну зміну через кеш. Остання частина показує два простіші способи, коли зміну бачить
лише одне місце на екрані: через поле `variables` мутації і через хук `useOptimistic` із самого React. Наприкінці ви
побачите, що буде, якщо забути відкат і перезапит.

## Оптимістична зміна через `variables`

Другий спосіб, який описує посібник `Optimistic Updates`, розділ `Via the UI`, не чіпає кешу. Компонент сам малює
зміну, поки мутація йде, а бере її з поля `variables`. Тут книжка вважається прочитаною, якщо в кеші `read: true` або
якщо зараз іде мутація саме цієї книжки. Після кожної паузи тест ще й читає з кешу поле `read` першої книжки методом
`getQueryData`. Знак `!` після цього виклику каже TypeScript, що запис у кеші точно є.

Файл `spa/src/lab/f3-d05/via-ui.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d05/via-ui.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Оптимістична зміна через variables: кеш не змінюється, а компонент сам малює «✓», поки зміна триває.
import { QueryClient, QueryClientProvider, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { act, fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'
import { patchJson, type Book } from './api'
import { booksKey, booksQuery } from './books'
import { installFakeApi, log, now, resetClock, server } from './fake-api'

function BookListUi() {
  const queryClient = useQueryClient()
  const { data } = useQuery(booksQuery)
  const markRead = useMutation({
    mutationFn: (id: number) => patchJson<Book>(`/api/books/${id}`, { read: true }),
    // Повернутий проміс тримає зміну в стані pending, поки перелік не прийде з сервера заново.
    onSettled: () => queryClient.invalidateQueries({ queryKey: booksKey }),
  })
  if (!data) return <p>Завантаження книжок…</p>
  return (
    <>
      <ul>
        {data.map((b) => {
          // Поки зміна цієї книжки триває, вважаємо її прочитаною, хоча в кеші ще read: false.
          const read = b.read || (markRead.isPending && markRead.variables === b.id)
          return (
            <li key={b.id}>
              <span>{(read ? '✓ ' : '') + b.title}</span>{' '}
              {!read && <button onClick={() => markRead.mutate(b.id)}>Прочитано: {b.title}</button>}
            </li>
          )
        })}
      </ul>
      {markRead.isError && <p role="alert">Не вдалося зберегти: {markRead.error.message}</p>}
    </>
  )
}

const wait = (ms: number) => act(() => new Promise((r) => setTimeout(r, ms)))

for (const fail of [false, true]) {
  test(fail ? 'помилка' : 'успіх', async () => {
    installFakeApi(100)
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    render(<QueryClientProvider client={client}><BookListUi /></QueryClientProvider>)
    await screen.findByRole('button', { name: 'Прочитано: Лісова пісня' })
    server.failNextPatch = fail
    resetClock()
    fireEvent.click(screen.getByRole('button', { name: 'Прочитано: Лісова пісня' }))
    for (const at of [20, 150, 300]) {
      await wait(at - now())
      const inCache = client.getQueryData<Book[]>(booksKey)![0].read
      const alert = screen.queryByRole('alert')?.textContent
      log.push(`${now()} мс: на екрані ${[...document.querySelectorAll('li span')].map((s) => s.textContent).join(' | ')}` +
        `${alert ? ` [${alert}]` : ''}; у кеші read=${inCache}`)
    }
    console.log(`${fail ? 'помилка' : 'успіх'}:\n  ` + log.join('\n  '))
  })
}
```

```text
$ npx vitest run src/lab/f3-d05/via-ui.test.tsx --reporter=verbose --disable-console-intercept
успіх:
  10 мс: старт PATCH /api/books/11
  20 мс: на екрані ✓ Лісова пісня | Камінний господар; у кеші read=false
  110 мс: відповідь PATCH /api/books/11
  110 мс: старт GET /api/books
  150 мс: на екрані ✓ Лісова пісня | Камінний господар; у кеші read=false
  210 мс: відповідь GET /api/books
  300 мс: на екрані ✓ Лісова пісня | Камінний господар; у кеші read=true
 ✓ src/lab/f3-d05/via-ui.test.tsx > успіх
помилка:
  0 мс: старт PATCH /api/books/11
  20 мс: на екрані ✓ Лісова пісня | Камінний господар; у кеші read=false
  100 мс: відповідь PATCH /api/books/11
  100 мс: старт GET /api/books
  150 мс: на екрані ✓ Лісова пісня | Камінний господар; у кеші read=false
  200 мс: відповідь GET /api/books
  310 мс: на екрані Лісова пісня | Камінний господар [Не вдалося зберегти: /api/books/11: 500]; у кеші read=false
 ✓ src/lab/f3-d05/via-ui.test.tsx > помилка
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

Екран поводиться так само, як у способі через кеш: «✓» з'являється за 20 мс і зникає після помилки. Різниця видна в
останньому стовпці: у кеші `read` лишається `false`, поки сервер не віддасть новий перелік. Оптимістичну зміну бачить
лише цей компонент, бо він сам її малює. Відкат тут не потрібен: коли мутація закінчилася помилкою, `isPending` стає
`false`, і умова сама перестає діяти.

Посібник `Optimistic Updates`, розділ `When to use what`, радить так. Якщо зміну треба показати в одному місці,
спосіб через `variables` простіший: коду менше і відкат не потрібен. Якщо ж ті самі дані показують кілька місць
екрана, зміна кешу оновить їх усі одразу. У практиці дня саме так: кількість вподобань речі показують сторінка речі й
сторінка бронювання, тому ви змінюєте кеш і пишете відкат.

## `useOptimistic` у самому React

React 19 має власний хук для того самого, `useOptimistic`. Він не знає нічого про сервер і кеш: він лише показує
тимчасове значення, поки триває **дія** (Action). Лекція «`useTransition` і перший замір INP» у фазі 2, розділ «Що ще
є на сторінках дня», уже згадувала це слово: дією React називає функцію, передану в `startTransition`, і з React 19
вона може бути асинхронною, тобто чекати на сервер.

Довідник `useOptimistic` описує хук так. Виклик `useOptimistic(value)` повертає пару: тимчасове значення й функцію, що
його змінює. Поки дія не закінчилася, хук повертає те, що передали цій функції. Коли дія закінчилася, хук знову
повертає `value`. Отже, відкат тут вбудований: якщо дія впала й справжнє значення не змінилося, тимчасове зникає
саме. Функцію зміни можна викликати лише всередині дії. Розділ `Troubleshooting` попереджає, що поза дією React
покаже попередження, а тимчасове значення лише блимне.

Файл `spa/src/lab/f3-d05/optimistic.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d05/optimistic.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Хук useOptimistic із React: тимчасове значення, поки триває дія, без бібліотеки й без кешу.
import { act, fireEvent, render, screen } from '@testing-library/react'
import { startTransition, useOptimistic, useState } from 'react'
import { test } from 'vitest'

const log: string[] = []
let t0 = 0
const now = () => Math.round((performance.now() - t0) / 10) * 10
// «Сервер» думає 100 мс; якщо fail дорівнює true, він відмовляє.
const save = (fail: boolean) =>
  new Promise<boolean>((resolve, reject) => setTimeout(() => (fail ? reject(new Error('500')) : resolve(true)), 100))

function ReadToggle({ fail }: { fail: boolean }) {
  const [read, setRead] = useState(false) // справжнє значення
  const [optimisticRead, setOptimisticRead] = useOptimistic(read) // тимчасове, поки триває дія
  const [error, setError] = useState('')
  function handleClick() {
    startTransition(async () => {
      setOptimisticRead(true)
      try {
        const saved = await save(fail)
        startTransition(() => setRead(saved))
      } catch (e) {
        setError(`Не вдалося зберегти: ${(e as Error).message}`)
      }
    })
  }
  return (
    <>
      <button onClick={handleClick}>{optimisticRead ? '✓ Прочитано' : 'Позначити прочитаною'}</button>
      <p>справжнє значення read={String(read)}</p>
      {error && <p role="alert">{error}</p>}
    </>
  )
}

for (const fail of [false, true]) {
  test(fail ? 'помилка' : 'успіх', async () => {
    render(<ReadToggle fail={fail} />)
    await act(() => new Promise((r) => setTimeout(r, 50))) // даємо jsdom розігрітися
    log.length = 0
    t0 = performance.now()
    fireEvent.click(screen.getByRole('button'))
    for (const at of [20, 300]) {
      await act(() => new Promise((r) => setTimeout(r, Math.max(0, at - now()))))
      const alert = screen.queryByRole('alert')?.textContent
      log.push(`${now()} мс: кнопка «${screen.getByRole('button').textContent}», ${document.querySelector('p')!.textContent}${alert ? ` [${alert}]` : ''}`)
    }
    console.log(`${fail ? 'помилка' : 'успіх'}:\n  ` + log.join('\n  '))
  })
}
```

```text
$ npx vitest run src/lab/f3-d05/optimistic.test.tsx --reporter=verbose --disable-console-intercept
успіх:
  60 мс: кнопка «✓ Прочитано», справжнє значення read=false
  300 мс: кнопка «✓ Прочитано», справжнє значення read=true
 ✓ src/lab/f3-d05/optimistic.test.tsx > успіх
помилка:
  20 мс: кнопка «✓ Прочитано», справжнє значення read=false
  310 мс: кнопка «Позначити прочитаною», справжнє значення read=false [Не вдалося зберегти: 500]
 ✓ src/lab/f3-d05/optimistic.test.tsx > помилка
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

У першому запуску через 60 мс, а в другому через 20 мс кнопка вже каже «✓ Прочитано», хоча справжнє значення `read`
ще `false`. Перший запуск повільніший з тієї ж причини, що й у частині 1: перший у файлі виклик `screen.getByRole`
триває довше за наступні. Після успіху справжнє
значення стало `true`, і кнопка лишилася такою. Після помилки дія закінчилася, справжнє значення лишилося `false`, і
хук повернув його: кнопка знову «Позначити прочитаною», а під нею повідомлення.

Зверніть увагу на рядок `startTransition(() => setRead(saved))` після `await`. Довідник `useTransition` пояснює, що
React не пам'ятає, що оновлення після `await` належить до тієї самої дії, тому його треба ще раз загорнути в
`startTransition`. Інакше справжнє значення може з'явитися окремим рендером раніше, ніж закінчиться дія.

Коли брати `useOptimistic`, а коли TanStack Query? Якщо дані живуть у кеші TanStack Query і їх показує кілька
компонентів, оптимістична зміна кешу оновить їх усі, а `invalidateQueries` після мутації принесе справжні дані.
`useOptimistic` зручний, коли справжнє значення живе в стані компонента або приходить пропсом, а тимчасове значення
потрібне лише тут. У дні «Форми в React 19» ви докладніше розберете самі дії, тобто Action, у формах.

## Пастка: зміна без відкату й без перезапиту

Картка дня називає пастку так: оптимістична зміна без відкату і без перезапиту в `onSettled`. Перевіримо, що буде,
якщо `onMutate` змінює кеш, а `onError` і `onSettled` забули.

Файл `spa/src/lab/f3-d05/no-rollback.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d05/no-rollback.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Пастка: оптимістична зміна без відкату в onError і без перезапиту в onSettled. Сервер відмовив, а екран ні.
import { QueryClient, QueryClientProvider, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { act, fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'
import { patchJson, type Book } from './api'
import { booksKey, booksQuery } from './books'
import { installFakeApi, log, now, resetClock, server } from './fake-api'

function BookListNoRollback() {
  const queryClient = useQueryClient()
  const { data } = useQuery(booksQuery)
  const markRead = useMutation({
    mutationFn: (id: number) => patchJson<Book>(`/api/books/${id}`, { read: true }),
    onMutate: async (id) => {
      await queryClient.cancelQueries({ queryKey: booksKey })
      queryClient.setQueryData<Book[]>(booksKey, (old) => old?.map((b) => (b.id === id ? { ...b, read: true } : b)))
    },
    // onError і onSettled забули.
  })
  if (!data) return <p>Завантаження книжок…</p>
  return (
    <ul>
      {data.map((b) => (
        <li key={b.id}>
          <span>{(b.read ? '✓ ' : '') + b.title}</span>{' '}
          {!b.read && <button onClick={() => markRead.mutate(b.id)}>Прочитано: {b.title}</button>}
        </li>
      ))}
    </ul>
  )
}

test('без відкату й без перезапиту', async () => {
  installFakeApi(100)
  render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}><BookListNoRollback /></QueryClientProvider>)
  await screen.findByRole('button', { name: 'Прочитано: Лісова пісня' })
  server.failNextPatch = true
  resetClock()
  fireEvent.click(screen.getByRole('button', { name: 'Прочитано: Лісова пісня' }))
  await act(() => new Promise((r) => setTimeout(r, 300)))
  log.push(`${now()} мс: на екрані ${[...document.querySelectorAll('li span')].map((s) => s.textContent).join(' | ')}`)
  log.push(`на сервері: ${server.books.map((b) => `${b.title} read=${b.read}`).join(' | ')}`)
  console.log(log.join('\n'))
})
```

```text
$ npx vitest run src/lab/f3-d05/no-rollback.test.tsx --reporter=verbose --disable-console-intercept
10 мс: старт PATCH /api/books/11
110 мс: відповідь PATCH /api/books/11
310 мс: на екрані ✓ Лісова пісня | Камінний господар
на сервері: Лісова пісня read=false | Камінний господар read=false
 ✓ src/lab/f3-d05/no-rollback.test.tsx > без відкату й без перезапиту
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Сервер відповів статусом 500 і нічого не змінив: в останньому рядку «Лісова пісня» на сервері досі `read=false`. А
екран показує «✓ Лісова пісня», бо оптимістичну зміну ніхто не відкотив і ніхто не попросив справжніх даних. До того
ж повідомлення про помилку немає, тож людина певна, що книжку позначено. Екран розійшовся з сервером і
залишатиметься таким, поки дані не застаріють і бібліотека не перезапитає їх сама.

Захист має два шари, і обидва потрібні. Відкат в `onError` прибирає помилкову зміну одразу. Перезапит в `onSettled`
повертає екранові справжні дані з сервера, навіть якщо відкат не врахував чогось, що тим часом змінилося на сервері.

## Як перевірити самому

Усі досліди лекції запускаються з теки `spa`, кожен своєю командою, наприклад:

Команди для термінала, з теки `spa`:

```bash
npx vitest run src/lab/f3-d05/via-cache.test.tsx --reporter=verbose --disable-console-intercept
npx vitest run src/lab/f3-d05 --reporter=verbose --disable-console-intercept
```

Перша команда запускає один дослід, друга всі досліди теки. Якщо ви вже зберегли дослід `docs/via-cache.test.jsx` з
розбору читання, друга команда закінчиться рядком `Errors  1 error`: цей дослід навмисне показує необроблену помилку.
Прапорець `--disable-console-intercept` просить Vitest
друкувати `console.log` тестів просто в термінал, як пояснювала лекція «Компоненти й модулі» у фазі 1. Мілісекунди у
вашому запуску можуть відрізнятися на 10–20 мс, бо таймери jsdom не точні до мілісекунди. Порядок рядків журналу і
те, що на екрані в кожну мить, мають збігтися.

У браузері ту саму перевірку робить вкладка «Мережа» інструментів розробника Chrome: там видно PATCH, а одразу після
нього GET переліку від `invalidateQueries`. Застосунок лекції ми теж відкрили в Chrome зі справжнім сервером. Коли
сервер погодився, позначка ✓ лишилася. Коли він відповів кодом 500, після PATCH теж прийшов GET, позначка ✓ зникла, а
на екрані з'явився текст «Не вдалося зберегти: /api/books/11: 500». Практика дня робить таку перевірку для вподобань у
прокаті.

## Типові хибні уявлення

**«`mutate` кидає помилку, тому її треба загортати в `try`».** Не кидає: помилка потрапляє в поля `error` і
`isError`. Помилку в коді, що викликав мутацію, кидає лише `mutateAsync`.

**«Мутація сама оновлює дані в кеші».** Ні. Мутація лише надсилає зміну. Щоб перелік на екрані став справжнім, після
мутації викликають `invalidateQueries` або кладуть нові дані в кеш через `setQueryData`.

**«`cancelQueries` можна пропустити, бо запит переліку все одно поверне правильні дані».** Запит, що стартував до
зміни, може повернути дані, складені ще до неї. Дослід без `cancelQueries` показав, як ця відповідь стерла
оптимістичну позначку на 200 мс.

**«Якщо є відкат в `onError`, перезапит в `onSettled` зайвий».** Відкат повертає знімок, тобто те, що лежало в кеші
до клацання. Якщо за цей час на сервері щось змінилося, знімок уже не правдивий. Перезапит приносить справжні дані.

**«Оптимістичну зміну завжди роблять через кеш».** Якщо зміну показує одне місце, простіше взяти `variables`:
відкат тоді не потрібен.

**«`useOptimistic` замінює TanStack Query».** Хук лише показує тимчасове значення, поки триває дія. Він не надсилає
запитів, не кешує й не перезапитує.

## Як це проявиться далі в React

Наступні три дні, блок «Живі дані», приносять дані, які сервер надсилає сам, без запиту: ціни з біржі через
WebSocket. Першого з цих днів ви ще напишете мутацію, яка перейменовує монету у списку, з `invalidateQueries` в
`onSettled`. Правило лишиться тим самим: екран має збігатися з тим, що каже сервер.

У дні «Форми в React 19» ви надсилатимете форми діями, а стан відправлення даватиме хук `useActionState`. У дні «Тести
з мережею» сервер у тестах підмінить бібліотека MSW, і там помилку сервера можна буде вмикати так само, як
`failNextPatch` сьогодні.

## Перевірте себе

**1. Чим мутація відрізняється від запиту з погляду TanStack Query?**

<details><summary>Відповідь</summary>

Запит читає дані, тому бібліотека може запустити його сама: коли компонент з'явився, коли людина повернулася на
вкладку, після `invalidateQueries`. Мутація змінює дані на сервері, тому запускається лише тоді, коли ви викликали
`mutate`, і за замовчуванням не повторюється після помилки.

</details>

**2. Сервер відповів на мутацію статусом 500. Що повернула `mutate` і де тепер помилка?**

<details><summary>Відповідь</summary>

`mutate` повертає `undefined` і помилки не кидає. Помилка лежить у полі `error`, а `status` дорівнює `error`, тож
компонент показує повідомлення за полем `isError`. Якщо потрібна помилка в `catch`, викликають `mutateAsync`.

</details>

**3. Назвіть по порядку, що робить `onMutate` в оптимістичній зміні кешу, і навіщо кожен крок.**

<details><summary>Відповідь</summary>

Спершу `cancelQueries`, щоб відповідь запиту, який уже йде, не перезаписала зміну. Потім знімок через
`getQueryData`, щоб було що повернути при помилці. Потім `setQueryData` з новими даними, щоб екран змінився одразу. І
наостанок `return` знімка, щоб він дійшов до `onError`.

</details>

**4. У досліді з помилкою «✓» зник через 150 мс, а повідомлення з'явилося лише після нового запиту переліку. Чому?**

<details><summary>Відповідь</summary>

`onError` відкотив кеш одразу після відповіді сервера. Але `onSettled` повертає проміс `invalidateQueries`, і поки
перелік не прийшов заново, мутація лишається в стані `pending`, тож `isError` ще `false`. Повідомлення з'явилося,
коли перезапит закінчився.

</details>

**5. Оптимістична зміна «✓» з'явилася, зникла, а потім з'явилася знову, хоча сервер помилки не повертав. Що
пропущено?**

<details><summary>Відповідь</summary>

`cancelQueries` на початку `onMutate`. Запит переліку, що йшов у мить клацання, повернув дані, складені до зміни, і
поклав їх у кеш поверх оптимістичної зміни. Після мутації `onSettled` перезапитав перелік, і «✓» повернувся.

</details>

**6. Коли оптимістичну зміну простіше показати через `variables`, а коли через кеш?**

<details><summary>Відповідь</summary>

Через `variables`, коли зміну показує одне місце екрана: компонент сам малює її, поки `isPending`, і відкат не
потрібен. Через кеш, коли ті самі дані показують кілька компонентів: зміна запису оновить їх усі одразу.

</details>

**7. Що поверне `useOptimistic`, коли дія закінчилася помилкою, а справжнє значення не змінилося?**

<details><summary>Відповідь</summary>

Справжнє значення. Тимчасове значення живе лише, поки триває дія, тому відкат вбудований: у досліді після помилки
кнопка знову сказала «Позначити прочитаною».

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| мутація | зміна даних на сервері: створення, оновлення, видалення запису або дія на сервері |
| `useMutation` | хук TanStack Query, що запускає мутацію за викликом `mutate` і дає її стан |
| функція мутації (`mutationFn`) | функція, що надсилає зміну на сервер і повертає проміс із відповіддю |
| `variables` | аргумент, з яким викликали `mutate`; лишається й після помилки |
| `mutateAsync` | варіант `mutate`, що повертає проміс і кидає помилку в код, який його викликав |
| функція зворотного виклику | функція, яку бібліотека сама викликає в потрібну мить: `onMutate`, `onError`, `onSuccess`, `onSettled` |
| `onMutateResult` | те, що повернула `onMutate`; бібліотека передає його в `onError`, `onSuccess` і `onSettled` |
| оптимістичне оновлення | показ результату зміни ще до відповіді сервера, з відкатом, якщо сервер відмовив |
| знімок | копія даних кешу до оптимістичної зміни, щоб їх можна було повернути |
| відкат | повернення знімка в кеш після помилки |
| `setQueryData` | метод клієнта, що кладе нові дані в запис кешу за ключем |
| `cancelQueries` | метод клієнта, що зупиняє запити, які вже йдуть, щоб їхня відповідь не перезаписала зміну |
| дія (Action) | функція, передана в `startTransition`; з React 19 може бути асинхронною |
| `useOptimistic` | хук React, що повертає тимчасове значення, поки триває дія, а потім справжнє |

## Що читати далі

- [Розбір читання до цього дня](../reading/f3-d05-reading.md): що саме написано в посібниках `Mutations` і
  `Optimistic Updates` та на сторінці `useOptimistic`.
- `Invalidations from Mutations`: короткий посібник TanStack Query про перезапит після мутації.
- `Updates from Mutation Responses`: посібник про те, як покласти відповідь мутації в кеш через `setQueryData` без
  нового запиту.
- `Concurrent Optimistic Updates in React Query`: стаття одного з тих, хто підтримує бібліотеку, про кілька
  оптимістичних змін підряд; на неї посилається посібник `Optimistic Updates`.

---

Лекцію написано для цього курсу. Вона спирається на документацію TanStack Query версії 5 разом із посібниками
`Mutations` і `Optimistic Updates` за мітками 5.103.3 і 5.108.4, на документацію React 19.3 і на власні запуски у
Vitest, описані поруч із кожним результатом. Код прикладів TanStack Query наведено за ліцензією MIT, решту переказано
своїми словами, а права на ці тексти належать їхнім авторам.
