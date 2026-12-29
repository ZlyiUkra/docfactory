# Розбір читання. Фаза 3, день 8. Сотні повідомлень на секунду

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні чотири групи матеріалів. Три сторінки React, `<Profiler>`, `React Performance tracks` і `memo`,
кажуть, як міряти рендери і як їх пропускати. Сторінка MDN про `requestAnimationFrame` і стаття web.dev `Optimize
input delay` пояснюють кадр і затримку введення. Три сторінки TanStack Query, посібники `Updates from Mutation
Responses` і `Important Defaults` і довідник `QueryClient`, кажуть, як класти дані в кеш і коли бібліотека сама
перезапитує їх. Документація Binance описує потік угод, запит свічок і потік свічок.

Читайте в такому порядку: спершу лекцію, потім три сторінки React, потім MDN і web.dev, потім TanStack Query, а
Binance наостанок, поклавши поруч скрипти лекції `rate.mjs` і `klines.mjs`. Сторінки React разом займають 25 хвилин,
MDN і web.dev 15, TanStack Query 20, Binance 10.

Ці тексти є й на серверах документації. Сервер `react-docs` знає React до 19.3, сервер `tanstack-query-docs` тримає
документацію TanStack Query 5, а сервери `mdn-docs`, `webdev-docs` і `binance-spot-docs` тримають по одній версії
текстів: такими вони були, коли сервер збирали. Статті TkDodo «Using WebSockets with React Query», яку теж задано на
сьогодні, на цих серверах немає, тому розбір її не переказує: її читають на сайті блогу. Запускали ми два приклади:
розділу `Immutability` зі сторінки `Updates from Mutation Responses` і розділу `Skipping re-rendering when props are
unchanged` зі сторінки `memo`. Їхній вивід стоїть у відповідних розділах. Запит свічок і обидва потоки Binance
запускає лекція скриптами `klines.mjs` і `rate.mjs`. Твердження, біля яких стоять слова «наш запуск», перевірено в
React 19.3.1, TanStack Query 5.108.4, Vitest 5.1.0 із середовищем jsdom і в Chrome 158 без вікна; код, який дав кожен
результат, стоїть у лекції або в цьому розборі. Тексти документації React і код її прикладів поширюються за ліцензією
CC BY 4.0, тексти MDN за ліцензією CC-BY-SA, а код документації TanStack Query за ліцензією MIT. Ці ліцензії
дозволяють наводити чужий код, тому обидва приклади стоять тут дослівно.

## React: `<Profiler>`

**Де читати:** [react.dev/reference/react/Profiler](https://react.dev/reference/react/Profiler).

**Що це за текст.** Довідникова сторінка вбудованого компонента, який міряє рендери частини дерева.

**Якщо часу мало,** прочитайте `onRender callback` і `Measuring rendering performance programmatically`.

### `Reference`: `<Profiler>` і `onRender callback`

`<Profiler>` має два обов'язкові пропси: рядок `id` і функцію `onRender`. React викликає `onRender` щоразу, коли
частина дерева всередині `<Profiler>` робить коміт. Розділ `Parameters` перелічує шість параметрів цієї функції.

- `id` — той самий рядок, що в пропсі. Він потрібен, коли на сторінці кілька `<Profiler>`.
- `phase` — `"mount"`, коли дерево з'явилося вперше, `"update"`, коли воно рендерилося знову через зміну пропсів,
  стану чи хуків. Третє значення, `"nested-update"`, сторінка окремо не пояснює.
- `actualDuration` — скільки мілісекунд забрав рендер цієї частини дерева в поточному оновленні. Сторінка пише, що це
  число показує, як добре дерево користується мемоізацією, тобто `memo` і `useMemo`: після першого рендеру воно має
  помітно зменшитися.
- `baseDuration` — оцінка, скільки забрав би рендер усього дерева без жодних оптимізацій. Сторінка радить порівнювати
  з нею `actualDuration`, щоб побачити, чи працює мемоізація.
- `startTime` і `commitTime` — коли React почав рендер і коли зробив коміт. `commitTime` однаковий у всіх `<Profiler>`
  одного коміту, тож за ним їх можна групувати.

Сторінка зал у лекції бере лише `actualDuration` і рахує виклики. Кількість викликів `onRender` — це кількість
комітів, у яких рендерилася таблиця.

### `Measuring rendering performance programmatically` і `Caveats`

Розділ показує, як огорнути частину дерева, наприклад бічну панель, і попереджає: профілювання трохи сповільнює
роботу, тому в продакшн-збірці воно вимкнене. Щоб міряти продакшн-збірку, потрібна окрема збірка React із
профілюванням; як її ввімкнути, пише сторінка `React Performance tracks` нижче. Примітка поруч нагадує про вкладку
Profiler розширення React Developer Tools: вона робить те саме, але інтерактивно.

**Навіщо це вам.** У практиці таблиця цін огорнута в `<Profiler>`: з його викликів `onRender` складається число
комітів у рядку заміру, який ви отримаєте до буфера і після нього. На збірці без профілювання `onRender` мовчав би, і
ваш замір показав би нуль комітів.

## React: `React Performance tracks`

**Де читати:**
[react.dev/reference/dev-tools/react-performance-tracks](https://react.dev/reference/dev-tools/react-performance-tracks).

**Що це за текст.** Сторінка про доріжки React у вкладці Performance інструментів розробника браузера.

**Якщо часу мало,** прочитайте `Usage` з підрозділом `Using profiling builds` і `Scheduler`.

Доріжки — це додаткові смуги на часовій шкалі вкладки Performance, на яких React показує свою роботу поруч із запитами
мережі, виконанням JavaScript і циклом подій.

Розділ `Usage` каже, де вони є. У збірці для розробки доріжки ввімкнені завжди. У збірці для профілювання за
замовчуванням є лише доріжки Scheduler, а доріжка Components показує тільки компоненти всередині `<Profiler>`; якщо
ввімкнене розширення React Developer Tools, вона показує всі компоненти. У звичайній продакшн-збірці доріжок немає.
Підрозділ `Using profiling builds` пояснює, як дістати збірку для профілювання: імпортувати `react-dom/profiling`
замість `react-dom/client`, а найпростіше підмінити один модуль іншим псевдонімом у налаштуваннях збирача. Саме це
робить `resolve.alias` у файлі `vite.halls.config.ts` лекції.

Розділ `Scheduler` описує чотири піддоріжки, по одній на пріоритет роботи. Blocking — синхронні оновлення, які могла
запустити дія людини; сюди потрапляють і оновлення від `useSyncExternalStore`. Transition — фонова робота, зазвичай
запущена через `startTransition`. Suspense — показ запасного вмісту й розкриття вмісту. Idle — найнижчий пріоритет.
Розділ `Components` малює рендери компонентів як **флеймграф**, тобто смуги, вкладені одна в одну: смуга компонента
вміщує смуги всіх його дітей.

**Навіщо це вам.** Запишіть кілька секунд потоку у вкладці Performance на збірці практики. Без буфера піддоріжка
Blocking густо вкрита короткими рендерами, з буфером вони стоять по одному на кадр.

## React: `memo`

**Де читати:** [react.dev/reference/react/memo](https://react.dev/reference/react/memo).

**Що це за текст.** Довідникова сторінка функції, яка дозволяє пропустити рендер компонента.

**Якщо часу мало,** прочитайте `Skipping re-rendering when props are unchanged` і `Should you add memo everywhere?`.

Розділ `Skipping re-rendering when props are unchanged` пояснює правило. Зазвичай React рендерить компонент щоразу,
коли рендериться його батько. Компонент, загорнутий у `memo`, React не рендерить, поки нові пропси ті самі, що старі.
Такий компонент називають **мемоізованим**. Але свій стан і контекст, яким компонент користується, рендерять його й у
`memo`. До цього правила варто додати хуки на зразок `useSyncExternalStore`: вони теж належать самому компоненту, тому
рядок зали в `memo` рендериться, коли змінився запис його зали.

Приклад цього розділу ми запустили дослівно. Компонент `MyApp` має два поля, ім'я й адресу, а `Greeting` у `memo`
отримує лише ім'я і щоразу, коли рендериться, друкує рядок «Greeting was rendered at» із часом. Тест вводить спершу
ім'я, потім адресу. Щоб час у рядку був щоразу однаковий, тест заморожує годинник функціями `vi.useFakeTimers` і
`vi.setSystemTime` на 10:00:00 за UTC. Формат часу залежить від мовних налаштувань системи: у нашому запуску це
`10:00:00 AM`.

Файл `spa/src/lab/f3-d08/docs/memo/App.jsx`:

```jsx
import { memo, useState } from 'react';

export default function MyApp() {
  const [name, setName] = useState('');
  const [address, setAddress] = useState('');
  return (
    <>
      <label>
        Name{': '}
        <input value={name} onChange={e => setName(e.target.value)} />
      </label>
      <label>
        Address{': '}
        <input value={address} onChange={e => setAddress(e.target.value)} />
      </label>
      <Greeting name={name} />
    </>
  );
}

const Greeting = memo(function Greeting({ name }) {
  console.log("Greeting was rendered at", new Date().toLocaleTimeString());
  return <h3>Hello{name && ', '}{name}!</h3>;
});
```

Файл `spa/src/lab/f3-d08/docs/memo/memo.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d08/docs/memo/memo.test.jsx --reporter=verbose --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
// Приклад зі сторінки memo, розділ «Skipping re-rendering when props are unchanged»: Greeting у memo рендериться,
// коли змінилося ім'я, і не рендериться, коли змінилася адреса. Годинник заморожено на 10:00:00 UTC, щоб рядок
// «Greeting was rendered at …» щоразу був однаковий.
import { fireEvent, render, screen } from '@testing-library/react'
import { test, vi } from 'vitest'
import MyApp from './App.jsx'

process.env.TZ = 'UTC'

test('memo і поле адреси', () => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(Date.UTC(2026, 11, 14, 10, 0, 0))
  console.log('1. перший рендер')
  render(<MyApp />)
  console.log('2. ввели ім’я «Taylor»')
  fireEvent.change(screen.getByLabelText('Name:'), { target: { value: 'Taylor' } })
  console.log('3. ввели адресу «Kyiv»')
  fireEvent.change(screen.getByLabelText('Address:'), { target: { value: 'Kyiv' } })
  console.log(`на екрані: ${screen.getByRole('heading').textContent}`)
  vi.useRealTimers()
})
```

```text
$ npx vitest run src/lab/f3-d08/docs/memo/memo.test.jsx --reporter=verbose --disable-console-intercept
1. перший рендер
Greeting was rendered at 10:00:00 AM
2. ввели ім’я «Taylor»
Greeting was rendered at 10:00:00 AM
3. ввели адресу «Kyiv»
на екрані: Hello, Taylor!
 ✓ src/lab/f3-d08/docs/memo/memo.test.jsx > memo і поле адреси
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

`Greeting` рендерився двічі: на першому рендері й після зміни імені. Після зміни адреси `MyApp` рендерився знову, але
проп `name` лишився тим самим, і React пропустив рендер `Greeting`: третього рядка «Greeting was rendered at» немає.

Розділ `Should you add memo everywhere?` каже, коли `memo` має сенс: коли компонент часто рендериться з тими самими
пропсами, а його рендер дорогий. Сторінка попереджає, що `memo` марний, якщо пропси щоразу нові, наприклад об'єкт чи
функція, створені під час рендеру батька. Тому разом із `memo` часто потрібні `useMemo` і `useCallback`. Далі розділ
радить кілька правил, з якими більшість мемоізації стає непотрібною, наприклад тримати стан якомога ближче до місця,
де він потрібен.

**Навіщо це вам.** Рядок ціни в практиці рендериться сотні разів за хвилину, а батько рендериться, коли людина вводить
пару в поле. `memo` для рядка — якраз той випадок, коли сторінка радить мемоізацію.

## MDN: `Window: requestAnimationFrame() method`

**Де читати:**
[developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame).

**Що це за текст.** Довідникова сторінка функції браузера, яка просить кадр.

**Якщо часу мало,** прочитайте вступ і `Return value`.

Вступ каже три речі. Функція `requestAnimationFrame` просить браузер викликати передану функцію перед наступним
малюванням. Частота викликів зазвичай дорівнює частоті оновлення дисплея, найчастіше 60 Гц, хоча бувають 75, 120 і 144
Гц. І в більшості браузерів виклики призупинено, коли вкладка у фоні або сторінка в прихованому `<iframe>`, щоб
берегти продуктивність і батарею. Примітка поруч попереджає, що функція викликається лише один раз: щоб отримати
наступний кадр, її треба попросити знову. Так робить функція `countFrame` на сторінці замірів лекції.

Розділ `Return value` каже, що `requestAnimationFrame` повертає ціле число, номер запиту. Його можна передати в
`cancelAnimationFrame`, щоб скасувати запит. Переданій функції браузер дає один аргумент `timestamp`: мить, коли
закінчилося малювання попереднього кадру, у мілісекундах.

**Навіщо це вам.** Стор практики просить `requestAnimationFrame` перенести буфер у знімок на найближчому кадрі й
завдяки цьому робить не більше одного коміту на кадр. А пауза у фоновій вкладці пояснює, чому буфер має тримати лише
останнє значення кожної пари.

## web.dev: `Optimize input delay`

**Де читати:** [web.dev/articles/optimize-input-delay](https://web.dev/articles/optimize-input-delay).

**Що це за текст.** Стаття сайту web.dev про першу частину часу взаємодії.

**Якщо часу мало,** прочитайте `How to think about input delay` і `Avoid long tasks`.

Стаття продовжує статтю про INP, яку ви читали у фазі 2. Час взаємодії ділиться на три частини: затримка введення,
обробка події і затримка показу кадру. **Затримка введення** починається, коли людина клацнула чи натиснула клавішу, і
закінчується, коли почали виконуватися обробники цієї події. Розділ `How to think about input delay` каже, що прибрати
її зовсім не можна, але її треба тримати якомога коротшою, щоб INP укладався в межу «добре».

Далі стаття називає три джерела затримки. **Таймери, що повторюються**, як `setInterval`: одноразовий `setTimeout`
лише може влучити в мить взаємодії, а повторюваний майже напевно влучить. **Довгі завдання**: якщо головний потік
зайнятий великим шматком роботи, подія чекає, поки він скінчиться, тому довгу роботу ділять на коротші шматки.
**Перекриття взаємодій**: людина зробила другу дію, поки перша ще не дала кадру, і друга чекає першу.

**Навіщо це вам.** Потік угод без буфера поводиться як дуже частий таймер: сотні разів на секунду він запускає рендер,
і натискання клавіші в полі пари майже напевно влучить у цю роботу.

## TanStack Query: `Updates from Mutation Responses`

**Де читати:**
[tanstack.com/query/latest/docs/framework/react/guides/updates-from-mutation-responses](https://tanstack.com/query/latest/docs/framework/react/guides/updates-from-mutation-responses).

**Що це за текст.** Глава посібника про те, як покласти в кеш дані, які вже є, без нового запиту.

**Якщо часу мало,** прочитайте весь посібник: він короткий, а `Immutability` обов'язковий.

Перший приклад показує мутацію, яка змінює справу на сервері. Сервер повертає оновлену справу, і обробник `onSuccess`
кладе її в кеш через `queryClient.setQueryData(['todo', { id: 5 }], data)`. Запит із тим самим ключем отримує нові
дані одразу, без зайвого запиту до сервера. Другий приклад виносить ту саму логіку у власний хук `useMutateTodo`.

Лекція бере той самий `setQueryData`, лише джерело інше: не відповідь мутації, а закрита свічка з потоку.

### `Immutability`

Розділ вимагає оновлювати кеш **незмінно**: не правити на місці дані, отримані з кешу, а повертати нові. Розділ
показує два виклики: неправильний, який змінює поле старого об'єкта й повертає той самий об'єкт, і правильний, який
повертає новий об'єкт із розгорнутими полями старого. Сторінка каже про неправильний лише, що він «може спершу
працювати, але веде до тонких помилок». Ми запустили обидва виклики дослівно, а навколо поставили компонент, який
показує заголовок допису з кешу і рахує свої рендери.

Файл `spa/src/lab/f3-d08/docs/immutability.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d08/docs/immutability.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Приклад розділу Immutability посібника TanStack Query «Updates from Mutation Responses»: два виклики setQueryData
// дослівно, а навколо них компонент, який показує заголовок допису з кешу і рахує свої рендери.
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query'
import { act, render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'

type Post = { id: number; title: string }
const id = 1

function setup() {
  const queryClient = new QueryClient()
  queryClient.setQueryData<Post>(['posts', { id }], { id, title: 'old title' })
  let renders = 0
  function PostTitle() {
    renders++
    // Запит ніколи не завершується: дані в кеш кладе лише setQueryData, і сервер тут не потрібен.
    const { data } = useQuery<Post>({
      queryKey: ['posts', { id }],
      queryFn: () => new Promise<Post>(() => {}),
      staleTime: Infinity,
    })
    return <h1>{data?.title}</h1>
  }
  render(
    <QueryClientProvider client={queryClient}>
      <PostTitle />
    </QueryClientProvider>,
  )
  return { queryClient, renders: () => renders }
}

// TanStack Query сповіщає компоненти про зміну кешу не одразу, а через setTimeout, тому обидва тести після
// setQueryData ще чекають 20 мс усередині act.
const settle = () => new Promise((resolve) => setTimeout(resolve, 20))

// Друкує, що лежить у кеші, що показує компонент і скільки разів він рендерився після setQueryData.
function report(queryClient: QueryClient, newRenders: number) {
  const cached = queryClient.getQueryData<Post>(['posts', { id }])?.title
  const shown = screen.getByRole('heading').textContent
  console.log(`у кеші: «${cached}», на екрані: «${shown}», нових рендерів: ${newRenders}`)
}

test('❌ do not try this', async () => {
  const { queryClient, renders } = setup()
  const before = renders()
  await act(async () => {
    queryClient.setQueryData<Post>(['posts', { id }], (oldData) => {
      if (oldData) {
        // ❌ do not try this
        oldData.title = 'my new post title'
      }
      return oldData
    })
    await settle()
  })
  report(queryClient, renders() - before)
  expect(screen.getByRole('heading').textContent).toBe('old title')
})

test('✅ this is the way', async () => {
  const { queryClient, renders } = setup()
  const before = renders()
  await act(async () => {
    queryClient.setQueryData<Post>(
      ['posts', { id }],
      // ✅ this is the way
      (oldData) =>
        oldData
          ? {
              ...oldData,
              title: 'my new post title',
            }
          : oldData,
    )
    await settle()
  })
  report(queryClient, renders() - before)
  expect(screen.getByRole('heading').textContent).toBe('my new post title')
})
```

```text
$ npx vitest run src/lab/f3-d08/docs/immutability.test.tsx --reporter=verbose --disable-console-intercept
у кеші: «my new post title», на екрані: «old title», нових рендерів: 0
 ✓ src/lab/f3-d08/docs/immutability.test.tsx > ❌ do not try this
у кеші: «my new post title», на екрані: «my new post title», нових рендерів: 1
 ✓ src/lab/f3-d08/docs/immutability.test.tsx > ✅ this is the way
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

Ось і «тонка помилка». Неправильний виклик змінив об'єкт у кеші, тож `getQueryData` уже повертає новий заголовок. Але
бібліотека отримала назад той самий об'єкт, вирішила, що дані не змінилися, і нікого не сповістила: компонент не
рендерився і показує старий заголовок. Правильний виклик повернув новий об'єкт, і компонент один раз рендерився з
новим заголовком. Тест ще чекає 20 мс після виклику, бо TanStack Query сповіщає компоненти не одразу, а через
`setTimeout`.

**Навіщо це вам.** Закриту свічку ви дописуватимете в масив історії. Метод `push` на масиві з кешу дав би саме таку
помилку: свічка в кеші є, а таблиця її не показує. Потрібен новий масив.

## TanStack Query: `QueryClient`, метод `setQueryData`

**Де читати:**
[tanstack.com/query/latest/docs/reference/QueryClient](https://tanstack.com/query/latest/docs/reference/QueryClient),
розділ `queryClient.setQueryData`.

**Що це за текст.** Довідник класу `QueryClient`, розділ про один його метод.

`setQueryData` — **синхронна** функція: вона змінює дані запиту в кеші одразу, а не повертає проміс. Якщо такого
запиту в кеші ще немає, вона його створює. Якщо запит не використовує жоден хук протягом `gcTime`, за замовчуванням
п'ять хвилин, бібліотека його прибере. Другим аргументом можна передати самі дані або функцію, яка отримує старі дані
й повертає нові; для дописування в історію потрібна саме функція. Примітка розділу пояснює різницю з методом `query`:
`setQueryData` для даних, які вже є, а `query` для тих, які ще треба запитати.

**Навіщо це вам.** Кожен виклик `setQueryData` з новими даними сповіщає всіх, хто читає цей ключ. Тому лекція кладе в
кеш лише закриту свічку, раз на хвилину.

## TanStack Query: `Important Defaults`

**Де читати:**
[tanstack.com/query/latest/docs/framework/react/guides/important-defaults](https://tanstack.com/query/latest/docs/framework/react/guides/important-defaults).

**Що це за текст.** Короткий перелік поведінки бібліотеки за замовчуванням, яка дивує новачків.

Перший пункт: дані з кешу за замовчуванням вважаються **застарілими**. Застарілий запит бібліотека сама повторює у
фоні, коли з'являється новий компонент із цим запитом, коли вікно знову отримує фокус і коли відновлюється мережа.
Параметр `staleTime` каже, скільки часу дані вважаються свіжими. `staleTime: Infinity` не дає повторювати запит, доки
його не позначили застарілим вручну. `staleTime: 'static'` не дає повторювати його ніколи, навіть після
`invalidateQueries`. Сторінка радить `'static'` для того, що не змінюється, поки застосунок працює, наприклад
налаштувань, завантажених при старті, а `Infinity` для даних, які ви ще хочете перезапитувати вручну.

**Навіщо це вам.** Історія свічок не застаріває сама, але після перепідключення її треба перезапитати. Тому тут
потрібне `Infinity`. Значення `'static'`, яке брала лекція «Лоадер плюс кеш», такого перезапиту не дало б.

## Binance: `Public Rest API for Binance`, розділ «Kline/Candlestick data»

**Де читати:**
[github.com/binance/binance-spot-api-docs/blob/master/rest-api.md](https://github.com/binance/binance-spot-api-docs/blob/master/rest-api.md),
розділ «Market Data endpoints», підрозділ «Kline/Candlestick data».

**Що це за текст.** Опис запиту `GET /api/v3/klines`, який повертає свічки пари.

Обов'язкові параметри — `symbol`, тобто пара, і `interval`, тобто довжина свічки: `1s`, `1m`, `5m`, `1h`, `1d` та
інші. Параметр `limit` за замовчуванням 500, щонайбільше 1000. Якщо не передати `startTime` і `endTime`, запит
повертає найновіші свічки. Вага запиту, тобто скільки він забирає з ліміту запитів, — 2. Відповідь — масив масивів:
час відкриття, ціна на початку, найвища, найнижча, ціна наприкінці, обсяг, час закриття і ще п'ять полів. Ціни й
обсяги стоять рядками. Свічку однозначно визначає час відкриття.

Документ «Market Data Only URLs» додає, що публічні ринкові дані, зокрема `/api/v3/klines`, можна брати з адреси
`data-api.binance.vision`. Наш запуск показав, що ця адреса відповідає із заголовком `access-control-allow-origin: *`,
тож браузер дозволяє сторінці прочитати відповідь.

**Запасна біржа.** Якщо Binance з вашої мережі не відповідає, прочитайте натомість сторінку Kraken `Spot REST: Get
OHLC Data` на [docs.kraken.com](https://docs.kraken.com). Запит `GET /0/public/OHLC` повертає до 720 останніх свічок
пари, час у них стоїть у секундах, а останній запис завжди про поточну хвилину. Про помилку, наприклад про невідому
пару, каже поле `error` у тілі, а статус відповіді однаково 200.

**Навіщо це вам.** Таблиця свічок у практиці запитує `limit=60`. Час відкриття вона перетворює на число, а ціни лишає
рядками, як їх надіслала біржа, бо лише показує їх і нічого з них не рахує.

## Binance: `WebSocket Streams for Binance`, розділи «Trade Streams» і «Kline/Candlestick Streams for UTC»

**Де читати:**
[github.com/binance/binance-spot-api-docs/blob/master/web-socket-streams.md](https://github.com/binance/binance-spot-api-docs/blob/master/web-socket-streams.md).

**Що це за текст.** Опис двох потоків, які сьогодні потрібні.

Розділ «Trade Streams» описує потік `<symbol>@trade`. Він надсилає кожну угоду окремо, швидкість оновлення
«Real-time». Поля повідомлення: тип події `e`, час події `E`, пара `s`, номер угоди `t`, ціна `p`, кількість `q`, час
угоди `T` і прапорець `m`, чи покупець був маркетмейкером. Наш запуск лекції отримав по п'яти парах понад тисячу угод
за десять секунд, від трьох до кількох сотень на секунду.

Розділ «Kline/Candlestick Streams for UTC» описує потік `<symbol>@kline_<interval>`. Для інтервалу `1s` він
оновлюється щосекунди, для решти кожні 2000 мс. Повідомлення несе поточну свічку в полі `k`: час початку `t` і
закриття `T`, ціни `o`, `h`, `l`, `c`, обсяг `v`, кількість угод `n` і прапорець `x`, чи свічка вже закрита. Наш
запуск лекції бачив повідомлення приблизно раз на дві секунди і `x: true` о 02:49:00 для свічки 02:48.

**Запасна біржа.** У Kraken ці два потоки замінюють канали `ticker` і `ohlc`, сторінки `WebSocket v2: Ticker` і
`WebSocket v2: Candles (OHLC)`. У першій подивіться на параметр `event_trigger`: значення `bbo` просить повідомлення
на кожну зміну найкращої ціни. У другій подивіться на поле `interval_begin`: прапорця закриття там немає, і про нову
хвилину каже лише воно.

**Навіщо це вам.** Потік угод дає ціни для переліку, а потік свічок — поточну свічку для таблиці. Свічку з `x: true`
ви дописуєте в кеш, а решту повідомлень тримаєте в сторі.

## Блог TkDodo: «Using WebSockets with React Query»

**Де читати:** у блозі TkDodo на його сайті. Сторінка `TkDodo's Blog` у документації TanStack Query називає автора
супровідником бібліотеки.

На серверах документації цієї статті немає, тож розбір її не переказує. Читаючи, звірте її поради з
правилом лекції: кеш — для рідкісних подій, стор — для частих. Подивіться, у якому випадку автор кладе дані з сокета
просто в кеш, а в якому лише позначає запит застарілим і дає бібліотеці перезапитати його.

## Запитання для перевірки

**1. Що означає число `actualDuration` у `onRender` і з чим його радить порівнювати сторінка `<Profiler>`?**

<details><summary>Відповідь</summary>

Скільки мілісекунд забрав рендер частини дерева в поточному оновленні. Порівнювати радять із `baseDuration`, оцінкою
рендеру всього дерева без оптимізацій: так видно, чи працює мемоізація.

</details>

**2. Чому `<Profiler>` у звичайній продакшн-збірці нічого не повідомляє і як це виправити у Vite?**

<details><summary>Відповідь</summary>

У продакшн-збірці профілювання вимкнене, бо воно сповільнює роботу. Сторінка `React Performance tracks` радить
підставити `react-dom/profiling` замість `react-dom/client` псевдонімом збирача, у Vite це `resolve.alias`.

</details>

**3. Рядок у `memo`, а батько щоразу передає йому `onClick={() => select(pair)}`. Чи пропустить React рендер рядка?**

<details><summary>Відповідь</summary>

Ні. Стрілкова функція щоразу нова, і сторінка `memo` прямо каже, що з такими пропсами `memo` марний. Потрібен
`useCallback` або проп, який між рендерами той самий.

</details>

**4. Що відбувається з викликами `requestAnimationFrame` у фоновій вкладці?**

<details><summary>Відповідь</summary>

У більшості браузерів вони призупинені, поки вкладка у фоні. Тому функція `flush` зі стору лекції не
виконується, і буфер має тримати лише останнє значення кожного ключа.

</details>

**5. Неправильний виклик `setQueryData` зі сторінки `Immutability` змінив заголовок у кеші. Чому компонент показав
старий?**

<details><summary>Відповідь</summary>

Функція повернула той самий об'єкт, який змінила на місці. Бібліотека побачила, що дані ті самі, і не сповістила
компонент. Правильний виклик повертає новий об'єкт.

</details>

**6. Чим `staleTime: Infinity` відрізняється від `staleTime: 'static'`?**

<details><summary>Відповідь</summary>

Обидва не дають бібліотеці самій повторювати запит, але запит з `Infinity` можна позначити застарілим через
`invalidateQueries`, а з `'static'` не можна.

</details>

**7. Як зрозуміти з повідомлення потоку `@kline_1m`, що свічку пора дописати в історію?**

<details><summary>Відповідь</summary>

Поле `k.x` дорівнює `true`: свічка закрита і більше не зміниться.

</details>
