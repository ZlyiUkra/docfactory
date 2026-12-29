# Розбір читання. Фаза 3, день 4. Лоадер плюс кеш

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні чотири матеріали TanStack Query для фреймворку React: посібники `Prefetching & Router Integration`,
`Query Options` і `Query Invalidation` та приклад застосунку з React Router, який у документації примірника
називається `react/react-router`. Переконайтеся, що в адресі сторінки стоїть `framework/react`, бо та сама бібліотека
має сторінки для Vue, Solid, Svelte, Angular, Preact і Lit, і приклади там інші. Посібники `Query Options` і `Query
Invalidation` короткі, на 5–10 хвилин кожен. `Prefetching & Router Integration` довший, близько 25 хвилин, але
половину його можна відкласти, як пояснено нижче. На приклад закладіть хвилин 20.

Читайте в такому порядку: спершу лекцію, потім `Query Options`, бо на ньому стоїть увесь день, потім `Prefetching &
Router Integration`, потім приклад, а наостанок `Query Invalidation`.

Документація TanStack Query у примірнику `tanstack-query` доходить до версії 5.103.3, а ваш проєкт ставить 5.108.4.
Ми порівняли тексти трьох посібників і файли прикладу в сховищі коду TanStack Query за мітками
`@tanstack/react-query@5.103.3` і `@tanstack/react-query@5.108.4`. Посібники `Query Options` і `Query Invalidation`
однакові. У `Prefetching & Router Integration` змінилися кілька чисел у прикладах, один абзац про нескінченні запити й
назва прикладу, на який посилається розділ `Router Integration`. Приклад же змінився сильно: у 5.108.4 його
перейменовано на `contacts-react-router`, переведено на React Router 8.5 і переписано через новий метод `query`.
Подробиці зібрано в розділі «Що змінилося між 5.103.3 і 5.108.4», який стоїть у частині 3. Коли питаєте сервер
`tanstack-query-docs`, передавайте версію `5` і додавайте до запиту назву розділу. На запити «Prefetching & Router
Integration ensureQueryData loader react», «Query Invalidation guide invalidateQueries marked as stale active
refetched react» і «Example react/react-router loader ensureQueryData contacts» сервер першими знаходить потрібні
уривки.

Приклади на сторінках написано на TypeScript без типів, тобто так, ніби це JavaScript, а ваш проєкт написано на
TypeScript зі строгою перевіркою. Вікна з кодом на сторінках ми не запускали, крім двох. Приклад розділу `Using query
to prefetch` ми запустили окремим файлом, а приклади розділу `Query Matching with invalidateQueries` зібрали в один
дослід. Обидва файли лежать у теці `spa/src/lab/f3-d04/docs/`, а їхній вивід стоїть у відповідних розділах. Твердження, біля яких стоять
слова «наш запуск», перевірено на TanStack Query 5.108.4, React Router 8.5.3 і React 19.3.1 у Vitest 5.1.0 із
середовищем jsdom, тобто без справжнього браузера. Об'єкт наших запусків описано в лекції: домашня бібліотека зі
сторінкою автора. Код, який дав кожен результат, і справжній вивід стоять у лекції поруч із ним. Код документації й
прикладів TanStack Query поширюється за ліцензією MIT, тому приклади наведено дослівно.

## `Query Options`

**Де читати:** [tanstack.com/query/latest/docs/framework/react/guides/query-options](https://tanstack.com/query/latest/docs/framework/react/guides/query-options).

**Що це за текст.** Короткий посібник про функцію `queryOptions`: як описати запит один раз і брати цей опис у всіх
місцях, де він потрібен. Сторінка займає один екран.

**Якщо часу мало,** прочитайте перший абзац і перший приклад: це і є вся ідея.

### Вступ і перший приклад

Сторінка починає з того, що ключ і функцію запиту часто потребують кілька місць, і найкращий спосіб тримати їх разом
дає допоміжна функція `queryOptions`. Під час виконання ця функція просто повертає те, що отримала. Уся її користь у
TypeScript: можна описати всі опції запиту в одному місці й отримати для них виведення типів і перевірку.

Перший приклад:

Уривок, окремо не запускається:

```ts
import { queryOptions } from '@tanstack/react-query'

function groupOptions(id: number) {
  return queryOptions({
    queryKey: ['groups', id],
    queryFn: () => fetchGroups(id),
    staleTime: 5 * 1000,
  })
}

// usage:

useQuery(groupOptions(1))
useSuspenseQuery(groupOptions(5))
useQueries({
  queries: [groupOptions(1), groupOptions(2)],
})
queryClient.query(groupOptions(23))
queryClient.setQueryData(groupOptions(42).queryKey, newGroups)
```

Тут функція `groupOptions` відповідає нашим `authorQuery` і `booksQuery` з лекції: вона отримує номер групи й
повертає ключ, функцію запиту й `staleTime`. Під коментарем `usage` перелічено, куди такий опис можна передати:

- `useQuery` і `useSuspenseQuery` в компоненті; другий хук пояснює частина 2 лекції, у розділі «Компонент читає той
  самий запис»;
- `useQueries`, тобто хук, що отримує масив описів і веде кілька запитів одразу; у практиці він не потрібен;
- `queryClient.query`, тобто метод, яким сьогодні лоадер просить кеш;
- `queryClient.setQueryData` з полем `queryKey` опису: метод, що записує дані в кеш за ключем. Його ви будете
  використовувати в дні «Мутації й оптимістичні оновлення».

Сервер `tanstack-query-docs` віддає текст цієї сторінки для React лише до версії 5.90.20, і там в останньому рядку
стоїть `queryClient.prefetchQuery(groupOptions(23))`. У сховищі коду за мітками 5.103.3 і 5.108.4 цей рядок уже
записано як `queryClient.query(groupOptions(23))`, бо `prefetchQuery` застарів, як пояснює частина 3 лекції в розділі
«Стара назва: `ensureQueryData`».

**Незнайомі слова.** *Co-located* означає «лежать поруч», тобто в одному місці коду. *Type inference*, виведення
типів, означає, що TypeScript сам обчислює тип із коду, без вашої анотації.

**Навіщо це вам.** Лоадер і компонент мусять називати дані однаковим ключем, інакше виходить пастка дня: два записи
кешу й подвійний запит. Функція опису робить ключ однаковим за побудовою. Окрім того, ключ, отриманий з
`queryOptions`, несе тип даних. Лекція показала, що `getQueryData(authorQuery('1').queryKey)` TypeScript знає як
`Author | undefined`, і звернення до поля, якого в `Author` немає, дало помилку `TS2339`.

### Перевизначення опцій у компоненті

Другий приклад показує, що опис можна доповнити на місці виклику, розгорнувши його в новий об'єкт:

Уривок, окремо не запускається:

```ts
// Type inference still works, so query.data will be the return type of select instead of queryFn

const query = useQuery({
  ...groupOptions(1),
  select: (data) => data.groupName,
})
```

Опція `select` бере дані з кешу й повертає з них те, що потрібно компоненту, тут лише назву групи. TypeScript знає,
що `query.data` тепер має тип результату `select`, а не всієї відповіді. Сам запис кешу при цьому не змінюється.

Сьогодні той самий прийом з розгортанням робить лоадер: `{ ...authorQuery(authorId), staleTime: 'static' }` бере всі
поля опису й заміняє одне. Сама опція `select` у практиці не потрібна.

Наприкінці сторінка згадує `infiniteQueryOptions`: таку саму функцію для нескінченних запитів, які вантажать дані
сторінками. У практиці їх немає.

## `Prefetching & Router Integration`

### Вступ сторінки

**Де читати:** [tanstack.com/query/latest/docs/framework/react/guides/prefetching](https://tanstack.com/query/latest/docs/framework/react/guides/prefetching).

**Що це за текст.** Посібник про **попереднє завантаження** (prefetching), тобто про те, як покласти дані в кеш
раніше, ніж їх попросить компонент. Сторінка описує кілька місць, звідки це можна зробити, і лоадер маршруту є лише
одним із них.

**Якщо часу мало,** прочитайте вступ, розділ `Using query to prefetch` і розділ `Router Integration`. Розділи
`Prefetch in event handlers` і `Prefetch in components`, розбір яких стоїть у частині 2, можна відкласти: вони про
інші способи, яких практика не вимагає.

Вступ каже: якщо ви знаєте або здогадуєтеся, що дані скоро знадобляться, їх можна заздалегідь покласти в кеш, і
людина чекатиме менше. Далі перелічено чотири місця для такого завантаження: в обробниках подій, у компонентах, через
маршрутизатор і під час рендеру на сервері. Четверте сторінка лишає посібникам `Server Rendering & Hydration` і
`Advanced Server Rendering`.

Окремо сказано, що одна з головних цілей попереднього завантаження — прибрати **водоспади запитів** (request
waterfalls), тобто черги з незалежних запитів, які чекають один одного. Посібник `Performance & Request Waterfalls`
пояснює їх докладно. Що таке водоспад і як він виглядав у практиці вчорашнього дня, пояснює лекція в розділі «Два
способи, і кожному чогось бракує».

### `Using query to prefetch`

Розділ відкривається приміткою: ці поради заміняють застарілі методи `prefetchQuery` і `ensureQueryData`, які
приберуть у наступній головній версії. Отже, на сторінці ви бачите новий спосіб, той самий, що в лекції.

Далі розділ перелічує, що робить метод `query` за замовчуванням: викликає функцію запиту, кладе результат у кеш,
повертає його і кидає помилку, якщо щось пішло не так. Для попереднього завантаження ці налаштування часто змінюють.
Розділ дає п'ять порад, і три з них важливі сьогодні:

- **`staleTime` у виклику `query`.** Без нього `query` бере `staleTime` за замовчуванням з налаштувань клієнта,
  тобто 0, і вирішує за ним, чи дані в кеші ще свіжі. Можна передати своє значення, наприклад
  `query({ queryKey: ['todos'], queryFn: fn, staleTime: 5 * 1000 })`. Головне речення поради каже: цей `staleTime`
  діє лише для цього виклику, а для `useQuery` його треба задати окремо. Саме це показує дослід із трьома
  лоадерами в частині 2 лекції: без `staleTime` в описі запиту перше відкриття дало два запити замість одного.
- **Значення `"static"`.** Якщо треба завжди повертати дані з кешу, коли вони там є, хоч би яким був `staleTime`
  клієнта, у `staleTime` передають `"static"`. Це наш лоадер.
- **Некритичні дані.** Якщо попереднє завантаження потрібне не для критичних даних, проміс можна відкинути словом
  `void`, а помилку проковтнути через `.catch(noop)`. Запит однаково зазвичай повториться в `useQuery`, і це м'який
  запасний шлях. Лекція показує це в частині 3, у розділі «Критичні й некритичні дані».

Ще дві поради про інше. Порада про сервер радить там задати клієнтові `staleTime` за замовчуванням більший за 0,
щоб не передавати його в кожен виклик. Порада про `gcTime` нагадує: якщо дані завантажено заздалегідь, а жоден
`useQuery` їх так і не попросив, запис видалять, коли мине `gcTime`, як пояснювала лекція «Серверний стан: TanStack
Query», розділ «Неактивні дані: `gcTime`».

Приклад розділу:

Уривок, окремо не запускається:

```tsx
import { noop } from '@tanstack/react-query'

const prefetchTodos = async () => {
  await queryClient
    .query({
      queryKey: ['todos'],
      queryFn: fetchTodos,
      // Swallow errors here, because usually they will fetch again in `useQuery`
    })
    .catch(noop)
}
```

Функцію `noop` бібліотека експортує сама: це порожня функція, що нічого не робить. Тут вона проковтує помилку, щоб
відхилений проміс не став неперехопленою помилкою.

**Наш запуск.** Функцію `prefetchTodos` ми запустили без змін, додавши клієнт і вигадану функцію `fetchTodos`, яка
спершу кидає помилку, а потім повертає дві справи:

Файл `spa/src/lab/f3-d04/docs/prefetch.test.js`, запуск з теки `spa`: `npx vitest run src/lab/f3-d04/docs/prefetch.test.js --reporter=verbose --disable-console-intercept`:

```js
// Приклад зі сторінки Prefetching & Router Integration, розділ Using query to prefetch: функція prefetchTodos без змін.
// Додано клієнт queryClient і вигадану функцію fetchTodos, яка спершу кидає помилку, а потім повертає дві справи.
import { QueryClient } from '@tanstack/react-query'
import { test } from 'vitest'
import { noop } from '@tanstack/react-query'

const queryClient = new QueryClient()
let failing = true
// Вигаданий запит: поки failing дорівнює true, сервер «недоступний».
async function fetchTodos() {
  if (failing) throw new Error('server is down')
  return ['Buy milk', 'Walk the dog']
}

const prefetchTodos = async () => {
  await queryClient
    .query({
      queryKey: ['todos'],
      queryFn: fetchTodos,
      // Swallow errors here, because usually they will fetch again in `useQuery`
    })
    .catch(noop)
}

test('помилку проковтнуто', async () => {
  const result = await prefetchTodos()
  const state = queryClient.getQueryState(['todos'])
  console.log('сервер недоступний: prefetchTodos повернула', result, '| запис кешу:', state.status, '|', state.error.message)
  failing = false
  await prefetchTodos()
  console.log('сервер відповів: запис кешу:', queryClient.getQueryState(['todos']).status, '|', queryClient.getQueryData(['todos']).join(', '))
})
```

```text
$ npx vitest run src/lab/f3-d04/docs/prefetch.test.js --reporter=verbose --disable-console-intercept
сервер недоступний: prefetchTodos повернула undefined | запис кешу: error | server is down
сервер відповів: запис кешу: success | Buy milk, Walk the dog
 ✓ src/lab/f3-d04/docs/prefetch.test.js > помилку проковтнуто
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Коли сервер був недоступний, `prefetchTodos` не кинула помилки, а повернула `undefined`, і тест пішов далі. Сама
помилка нікуди не зникла: вона лежить у записі кешу, а запис має стан `error`. Тому компонент, який потім попросить
ці дані через `useQuery`, побачить помилку й спробує ще раз. Коли сервер відповів, той самий виклик поклав у кеш дві
справи.

Кінець розділу про нескінченні запити, `infiniteQuery` і опцію `pages`, можна пропустити: у практиці таких запитів
немає.

**Незнайомі слова.** *Swallow errors*, «проковтнути помилки», означає перехопити помилку й нічого з нею не робити.
*Graceful fallback* означає м'який запасний шлях: якщо основний спосіб не спрацював, усе одно працює інший.

### `Prefetch in event handlers`

Найпростіше місце для попереднього завантаження — обробник події. Приклад запускає `queryClient.query` на події
`onMouseEnter`, тобто коли курсор наводять на кнопку, і `onFocus`, коли кнопка отримує фокус. Поки людина тягнеться
клацнути, дані вже йдуть. Коментар у прикладі важливий: попереднє завантаження спрацьовує, лише коли дані старші за
`staleTime`, тому тут `staleTime` варто задати обов'язково, інакше кожне наведення курсора дасть новий запит.

У практиці такого способу немає.

### `Prefetch in components`

Розділ про випадок, коли маршрутизатора немає або він не знає, які дані потрібні. Приклад бере статтю з коментарями.
Компонент статті чекає на статтю й лише потім показує компонент коментарів, тому запит коментарів стартує пізніше.
Сторінка малює цей водоспад так:

```
1. |> getArticleById()
2.   |> getArticleCommentsById()
```

Номер на початку рядка означає момент старту: другий запит стартує лише після першого. Виправлення в тому, щоб
батьківський компонент сам викликав `useQuery` для коментарів і нічого не робив з результатом. Тоді обидва запити
стартують в одному рендері, і в схемі обидва рядки отримують номер 1.

Підрозділ `Dependent Queries & Code Splitting` описує складніший випадок, де дочірній компонент ще й вантажиться
окремим файлом через `React.lazy`, як у лекції «`<Suspense>` і межі помилок» у фазі 2. Цей розділ можна відкласти:
лоадер маршрутизатора розв'язує ту саму задачу простіше, бо знає дані сторінки ще до рендеру.

**Навіщо це вам.** Цей розділ показує, від чого рятує лоадер. Сторінка речі прокату вчорашнього дня мала саме такий
водоспад: батьківський екран чекав на річ, а дочірній починав запит відгуків лише після неї.

### `Router Integration`

Головний розділ дня. Він пояснює, що завантаження даних у самому дереві компонентів легко дає водоспади, а
виправлення накопичуються й ускладнюють код. Тому привабливо робити попереднє завантаження на рівні маршрутизатора:
для кожного маршруту ви заздалегідь кажете, які дані знадобляться його дереву компонентів.

Далі сторінка пояснює вибір, який частина 3 лекції зведе до двох видів даних, критичних і некритичних.
На рівні маршрутизатора можна
**заблокувати** рендер маршруту, поки всі дані не готові, а можна лише **запустити** завантаження й не чекати, щоб
показати маршрут якнайшвидше. Ці підходи можна змішати: чекати критичні дані, а другорядні дати довантажитися вже після
рендеру.

Приклад розділу написано для іншого маршрутизатора, TanStack Router, а не для React Router. Тому назви полів
відрізняються від ваших: `beforeLoad`, `routeContext`, `component`, `errorComponent`. Головне в ньому лоадер:

Уривок, окремо не запускається:

```tsx
  loader: async ({
    context: { queryClient },
    routeContext: { articleQueryOptions, commentsQueryOptions },
  }) => {
    // Fetch comments asap, but don't block or throw errors
    void queryClient.query(commentsQueryOptions).catch(noop)

    // Don't render the route at all until article has been fetched
    // As this is critical data we want the error component to trigger
    // as soon as possible if something goes wrong
    await queryClient.query({
      ...articleQueryOptions,
      // If we have the article loaded already, we don't want to block on
      // an extra prefetch; fallback on the default useQuery behavior to
      // keep the data fresh
      staleTime: 'static'
    })
  },
```

Порівняйте його з лоадером із лекції. Коментарі запускаються одразу, без очікування і без помилок: це некритичні
дані. Стаття критична, тому лоадер її чекає. Останній коментар пояснює `staleTime: 'static'` тими самими словами, що й
лекція: якщо стаття вже завантажена, не треба блокувати перехід зайвим запитом, а свіжість даних підтримає `useQuery`
у компоненті. Компонент маршруту читає обидва записи звичайним `useQuery` з тими самими описами.

Ще одна порада розділу стосується помилок. Для некритичних даних помилку можна проковтнути, бо `useQuery` спробує ще
раз. Критичні дані треба чекати без `noop`, а помилку обробити в блоці `try` або засобами маршрутизатора. У React
Router це межа помилок маршруту, яку пояснювала лекція «Лоадери й дії маршруту», розділ «Коли даних немає: помилка з
лоадера».

Останній рядок розділу відсилає до прикладу з React Router: у версії 5.103.3 він називається `react-router`, а у
5.108.4 `contacts-react-router`. Його розбирає розділ «Приклад `react/react-router`», поділений між трьома частинами
дня.

**Незнайомі слова.** *Block rendering* означає не показувати маршрут, поки не виконалася умова. *Critical data* —
дані, без яких сторінка не має сенсу. *As soon as possible*, скорочено *asap*, означає «якнайшвидше».

**Навіщо це вам.** Цей розділ і є сьогоднішній день у кількох абзацах. Ваш лоадер у практиці робить те саме, що
лоадер статті: просить кеш через `query` зі `'static'`.

### `Manually Priming a Query`

Якщо дані для запису вже є під рукою, їх не треба завантажувати: метод `setQueryData` кладе їх у кеш за ключем.
Приклад має один рядок `queryClient.setQueryData(['todos'], todos)`. Він знадобиться в день «Мутації й
оптимістичні оновлення».

### `Further reading`

Розділ радить статтю `Seeding the Query Cache` одного з тих, хто підтримує бібліотеку, про різні способи покласти
дані в кеш наперед, і посібник `Server Rendering & Hydration` про той самий підхід на сервері. Обидва необов'язкові.

## Приклад `react/react-router`

### Дві версії прикладу

**Де читати:** у версії, яку ставить ваш проєкт, приклад лежить у сховищі коду TanStack Query за адресою
[github.com/TanStack/query/tree/@tanstack/react-query@5.108.4/examples/react/contacts-react-router](https://github.com/TanStack/query/tree/%40tanstack/react-query%405.108.4/examples/react/contacts-react-router).
Сервер `tanstack-query-docs` знає його старішу копію під назвою `Example: react/react-router`.

**Що це за текст.** Маленький застосунок «Контакти»: перелік людей зліва, сторінка контакту, форма редагування й
видалення. Він схожий на застосунок із підручника React Router, але дані тут тримає TanStack Query. Це не
документація, а код без пояснень, тому читайте його з лекцією поруч.

**Якщо часу мало,** прочитайте три файли: `src/index.tsx`, `src/services/contacts/queries.ts` і
`src/routes/contact.tsx`. Перші два файли розібрано нижче, у цій частині дня, третій у частині 2.

Сервер документації віддає версію 5.103.3. Там приклад стоїть на React Router 6: імпорти йдуть з пакета
`react-router-dom`, функції опису запитів лежать у файлах маршрутів, а лоадери викликають
`queryClient.ensureQueryData(...)`. У версії 5.108.4 приклад перенесено на React Router 8.5, як у вашому проєкті:
імпорти йдуть з `react-router`, а `RouterProvider` з `react-router/dom`. Опис запитів зібрано в окремий файл, а
лоадери викликають `queryClient.query({ ..., staleTime: 'static' })`. Далі розбір іде за новою версією, а різниці
показано там, де вони є.

### `src/index.tsx`

Файл створює клієнт запитів і маршрутизатор. Клієнт має налаштування за замовчуванням:

Уривок, окремо не запускається:

```tsx
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 10 * 1000,
    },
  },
})
```

Поле `defaultOptions.queries.staleTime` задає `staleTime` 10 секунд **усім** запитам клієнта, у яких він не заданий.
Тому в описах запитів прикладу `staleTime` немає, а перше відкриття все одно не дає подвійного запиту. Коли ж
`staleTime` не задано ні в описі, ні в клієнті, запитів два: це показує частина 2 лекції в розділі «Чому лоадеру
потрібен `'static'`». Наш проєкт задає `staleTime` у функції опису, а не в клієнті. Обидва способи правильні.
Налаштування клієнта зручне, коли всім запитам підходить одне значення. Функція опису зручна, коли запитам
потрібні різні значення, як учора: відгуки мали `staleTime` 30 секунд, а річ не мала жодного.

Далі файл будує дерево маршрутів, і кожен лоадер і кожна дія отримують клієнт викликом на зразок
`loader: contactLoader(queryClient)` або `action: editAction(queryClient)`. Це той самий прийом, що в лекції: функція
отримує клієнт і повертає лоадер чи дію.

### `src/services/contacts/queries.ts`

Цього файла у версії 5.103.3 немає. У 5.108.4 тут зібрано всі описи запитів:

Уривок, окремо не запускається:

```ts
export const contactsQueries = {
  all: () => ['contacts'] as const,
  lists: () => [...contactsQueries.all(), 'list'] as const,
  list: (q?: string) =>
    queryOptions({
      queryKey: [...contactsQueries.lists(), { q }] as const,
      queryFn: () => contactsAPI.getContacts(q),
    }),
  detail: (id: string) =>
    queryOptions({
      queryKey: [...contactsQueries.all(), 'detail', id] as const,
      queryFn: async () => {
        const contact = await contactsAPI.getContact(id)
        if (!contact) {
          throw new Response('', {
            status: 404,
            statusText: 'Not Found',
          })
        }
        return contact
      },
    }),
}
```

Тут два види функцій. `all` і `lists` повертають лише початки ключів: `['contacts']` і `['contacts', 'list']`. Вони
потрібні для `invalidateQueries`, яка зачіпає всі записи з таким початком ключа. `list` і `detail` повертають повні
описи запитів через `queryOptions`, а їхні ключі побудовано з тих самих початків. Тому ключ переліку завжди
починається з `lists()`, а ключ контакту з `all()`, і помилитися в написанні неможливо.

Запис `as const` каже TypeScript вважати масив незмінним і запам'ятати точні значення його елементів, а не просто
`string[]`. Функція запиту `detail` кидає об'єкт `Response` зі статусом 404, якщо контакту немає. Так React Router
дізнається, що сторінки немає, і показує межу помилок маршруту.

У ваших функціях опису в практиці ключ речі `['items', id]` теж є початком ключа відгуків `['items', id, 'reviews']`.
Окремих функцій для початків ключів у практиці немає, бо кнопка оновлення бере ключ з опису речі.

### `src/routes/contact.tsx`

Лоадер сторінки контакту:

Уривок, окремо не запускається:

```tsx
export const loader =
  (queryClient: QueryClient) =>
  async ({ params }: LoaderFunctionArgs) => {
    if (!params.contactId) {
      throw new Error('No contact ID provided')
    }
    await queryClient.query({
      ...contactsQueries.detail(params.contactId),
      staleTime: 'static',
    })
    return { contactId: params.contactId }
  }
```

Порівняйте з лоадером лекції. Тут теж функція отримує клієнт і повертає лоадер, теж стоїть `query` зі `'static'`.
Різниця в тому, що лоадер прикладу повертає маршрутизатору номер контакту, а компонент бере його з
`useLoaderData`. Лекція брала номер з адреси через `useParams`. Обидва способи дають той самий рядок. У версії 5.103.3
на місці `query` стоїть `await queryClient.ensureQueryData(contactDetailQuery(params.contactId))`, а перевірка
`if (!params.contactId)` уже є. Вона робить те саме, що знак оклику в лекції, але ще й чесно кидає помилку, якщо
параметра немає.

Компонент сторінки:

Уривок, окремо не запускається:

```tsx
export default function Contact() {
  const { contactId } = useLoaderData<ReturnType<typeof loader>>()
  const { data: contact } = useSuspenseQuery(contactsQueries.detail(contactId))
```

Тут стоїть `useSuspenseQuery`, тому `contact` ніколи не буває `undefined`, і гілки «завантаження» в компоненті
немає. Лекція пояснила цей хук у розділі «Компонент читає той самий запис». Межа `<Suspense>` прикладу майже ніколи
не з'являється, бо лоадер уже поклав дані в кеш.

Дія сторінки, тобто функція, яку маршрутизатор викликає, коли людина надсилає форму «улюблений контакт»:

Уривок, окремо не запускається:

```tsx
export const action =
  (queryClient: QueryClient) =>
  async ({ request, params }: ActionFunctionArgs) => {
    const formData = await request.formData()
    if (!params.contactId) {
      throw new Error('No contact ID provided')
    }
    await contactsAPI.updateContact(params.contactId, {
      favorite: formData.get('favorite') === 'true',
    })
    await queryClient.invalidateQueries({ queryKey: contactsQueries.all() })
    return null
  }
```

Після зміни на сервері дія викликає `invalidateQueries` з початком ключа `['contacts']`. Отже, застарілими стають усі
записи контактів: і перелік, і сторінки окремих людей. Активні записи, тобто ті, що зараз на екрані, бібліотека
перезапитує одразу, а дія чекає на ці запити словом `await`. Після дії маршрутизатор знову викликає лоадери, як
пояснювала лекція «Лоадери й дії маршруту», але лоадер зі `'static'` бере вже оновлений запис. Як це пов'язати
правильно, вчить наступний день.

### `src/routes/edit.tsx` і `src/routes/destroy.tsx`

Ці дві дії теж викликають `invalidateQueries({ queryKey: contactsQueries.all() })`, але **без** `await`, а потім
повертають `redirect`, тобто відповідь, яка велить маршрутизатору перейти на іншу адресу. Різниця з дією сторінки
контакту варта уваги: тут маршрутизатор не чекає, поки запити дійдуть до кінця, і переходить одразу. Чому автори
вибрали тут інший спосіб, приклад не пояснює. Обидва варіанти працюють, бо записи вже позначено застарілими і
`useQuery` на новій сторінці побачить їх застарілими. Сьогодні ці файли можна лише переглянути, а питання «чекати чи
не чекати оновлення після зміни» розбирає день про мутації.

### `src/routes/root.tsx`

Лоадер переліку бере рядок пошуку `q` з адреси і кладе перелік у кеш так само, через `query` зі `'static'`. Компонент
читає перелік `useSuspenseQuery`, а ще викликає хук `useIsFetching` з початком ключа переліків. Цей хук повертає,
скільки записів із таким початком ключа зараз завантажуються, і приклад показує поруч із полем пошуку значок
завантаження, поки число більше за нуль. Для поля пошуку приклад бере ще одну бібліотеку, `@tanstack/react-pacer`,
яка відкладає надсилання форми, поки людина друкує. У практиці вона не потрібна.

**Навіщо це вам.** Приклад показує всю зв'язку в робочому застосунку: функції опису, клієнт, переданий у лоадери й
дії, `query` зі `'static'` у лоадерах, `invalidateQueries` у діях. Ваша практика має ті самі частини, крім дій.

## `Query Invalidation`

**Де читати:** [tanstack.com/query/latest/docs/framework/react/guides/query-invalidation](https://tanstack.com/query/latest/docs/framework/react/guides/query-invalidation).

**Що це за текст.** Короткий посібник про те, як сказати бібліотеці «ці дані застаріли».

**Якщо часу мало,** прочитайте вступ: дві речі, які стаються з записом після `invalidateQueries`.

### Вступ сторінки

Сторінка пояснює, навіщо потрібна **інвалідація**, тобто позначення даних застарілими вручну. Чекати, поки дані
застаріють самі, не завжди годиться, особливо коли ви точно знаєте, що вони застаріли через дію людини. Для цього
клієнт має метод `invalidateQueries`. Приклад показує два виклики: без аргументів він позначає застарілими всі записи
кешу, а з ключем `['todos']` лише записи, ключ яких починається з `todos`.

Далі стоїть примітка про інші бібліотеки. Деякі з них тримають **нормалізований кеш**, тобто розкладають дані на
окремі сутності й самі оновлюють кожну копію сутності, коли вона змінилася. TanStack Query так не робить. Натомість
вона радить точно позначати застарілими потрібні записи й перезапитувати їх фоном. Для вас це означає просте правило:
після зміни даних на сервері кажіть бібліотеці, які записи застаріли, а не правте їх вручну по всьому кешу.

Найважливіше речення сторінки описує дві речі, які стаються з записом після `invalidateQueries`. По-перше, запис
позначається застарілим, і ця позначка переважує будь-який `staleTime` в `useQuery`. По-друге, якщо запис зараз
показує `useQuery` чи схожий хук, бібліотека перезапитує його фоном. Дослід лекції в розділі «`invalidateQueries`:
«ці дані застаріли»» показав обидві речі: свіжі записи автора стали застарілими, активні пішли на сервер, а
неактивний запис іншого автора лише став застарілим.

**Незнайомі слова.** *Invalidate* дослівно «визнати недійсним»; тут це означає «позначити застарілим». *Targeted*
означає «прицільний», тобто лише ті записи, які справді змінилися.

### `Query Matching with invalidateQueries`

Розділ пояснює, як вибрати записи. За замовчуванням ключ у `invalidateQueries` порівнюється з **початком** ключів
записів. Приклад показує, що `invalidateQueries({ queryKey: ['todos'] })` зачіпає і `['todos']`, і
`['todos', { page: 1 }]`.

Другий приклад передає довший ключ `['todos', { type: 'done' }]`. Він зачіпає запис саме з таким ключем, а запис
`['todos']` не зачіпає, бо ключ `['todos']` коротший і не починається з усього переданого ключа.

Третій приклад додає `exact: true`. Тоді ключ має збігтися повністю: `['todos']` зачеплено, а
`['todos', { type: 'done' }]` ні.

Останній приклад передає замість ключа функцію `predicate`, яка отримує кожен запис кешу й повертає `true` або
`false`. Так можна вибрати записи за будь-якою умовою, наприклад за версією в ключі. У практиці це не потрібно.

**Наш запуск.** Приклади розділу показують виклик `invalidateQueries` поруч із компонентами, які читають записи
через `useQuery`, тому окремо вони не запускаються. Ми зібрали чотири виклики розділу в один дослід. Замість
компонентів дослід кладе в кеш записи з тими самими ключами методом `setQueryData`, який записує дані в кеш за ключем.
Для кожного виклику дослід створює новий клієнт із шістьма свіжими записами, викликає `invalidateQueries` так, як
написано на сторінці, і друкує стан кожного запису. Поле `state.isInvalidated` запису є позначкою «застарілий вручну»:
її ставить саме `invalidateQueries`. Файл написано на JavaScript, а не на TypeScript, бо умову
`query.queryKey[1]?.version` з останнього прикладу TypeScript не пропускає: він не знає, що другий елемент ключа є
об'єктом із полем `version`, і повідомляє помилку `TS2339`.

Файл `spa/src/lab/f3-d04/docs/invalidation.test.js`, запуск з теки `spa`: `npx vitest run src/lab/f3-d04/docs/invalidation.test.js --reporter=verbose --disable-console-intercept`:

```js
// Чотири виклики invalidateQueries зі сторінки Query Invalidation, розділ Query Matching with invalidateQueries.
// Замість компонентів з useQuery кладемо в кеш записи з тими самими ключами
// й дивимося, які з них позначено застарілими.
import { QueryClient } from '@tanstack/react-query'
import { test } from 'vitest'

const KEYS = [
  ['todos'],
  ['todos', { page: 1 }],
  ['todos', { type: 'done' }],
  ['todos', { version: 20 }],
  ['todos', { version: 10 }],
  ['todos', { version: 5 }],
]

// Новий клієнт із шістьма свіжими записами, один виклик invalidateQueries і стан кожного запису після нього.
function check(title, invalidate) {
  const queryClient = new QueryClient()
  for (const key of KEYS) queryClient.setQueryData(key, 'дані')
  invalidate(queryClient)
  console.log(title)
  for (const query of queryClient.getQueryCache().getAll()) {
    const mark = query.state.isInvalidated ? 'застарілий' : 'не зачеплено'
    console.log(`  ${JSON.stringify(query.queryKey)}: ${mark}`)
  }
}

test('Query Matching with invalidateQueries', () => {
  check("queryKey: ['todos']", (queryClient) => {
    queryClient.invalidateQueries({ queryKey: ['todos'] })
  })
  check("queryKey: ['todos', { type: 'done' }]", (queryClient) => {
    queryClient.invalidateQueries({
      queryKey: ['todos', { type: 'done' }],
    })
  })
  check("queryKey: ['todos'], exact: true", (queryClient) => {
    queryClient.invalidateQueries({
      queryKey: ['todos'],
      exact: true,
    })
  })
  check('predicate: version >= 10', (queryClient) => {
    queryClient.invalidateQueries({
      predicate: (query) =>
        query.queryKey[0] === 'todos' && query.queryKey[1]?.version >= 10,
    })
  })
})
```

```text
$ npx vitest run src/lab/f3-d04/docs/invalidation.test.js --reporter=verbose --disable-console-intercept
queryKey: ['todos']
  ["todos"]: застарілий
  ["todos",{"page":1}]: застарілий
  ["todos",{"type":"done"}]: застарілий
  ["todos",{"version":20}]: застарілий
  ["todos",{"version":10}]: застарілий
  ["todos",{"version":5}]: застарілий
queryKey: ['todos', { type: 'done' }]
  ["todos"]: не зачеплено
  ["todos",{"page":1}]: не зачеплено
  ["todos",{"type":"done"}]: застарілий
  ["todos",{"version":20}]: не зачеплено
  ["todos",{"version":10}]: не зачеплено
  ["todos",{"version":5}]: не зачеплено
queryKey: ['todos'], exact: true
  ["todos"]: застарілий
  ["todos",{"page":1}]: не зачеплено
  ["todos",{"type":"done"}]: не зачеплено
  ["todos",{"version":20}]: не зачеплено
  ["todos",{"version":10}]: не зачеплено
  ["todos",{"version":5}]: не зачеплено
predicate: version >= 10
  ["todos"]: не зачеплено
  ["todos",{"page":1}]: не зачеплено
  ["todos",{"type":"done"}]: не зачеплено
  ["todos",{"version":20}]: застарілий
  ["todos",{"version":10}]: застарілий
  ["todos",{"version":5}]: не зачеплено
 ✓ src/lab/f3-d04/docs/invalidation.test.js > Query Matching with invalidateQueries
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Вивід збігається з тим, що обіцяє сторінка. Ключ `['todos']` зачепив усі шість записів, бо кожен ключ починається з
`'todos'`. Довший ключ `['todos', { type: 'done' }]` зачепив лише один запис: об'єкт у ключі порівнюється за полями, і
в записах `{ page: 1 }` чи `{ version: 20 }` поля `type` немає. З `exact: true` зачеплено лише запис, ключ якого
збігся повністю. Функція `predicate` вибрала записи з версією 20 і 10 і пропустила версію 5, а записи без версії
теж пропустила, бо в них умова `version >= 10` не виконується.

Посилання `Query Filters` наприкінці веде на сторінку з усіма полями, якими можна вибирати записи. Поле
`refetchType`, яке лекція пояснює окремо, описано в довіднику методу `invalidateQueries` класу `QueryClient`: воно
має значення `'active'`, `'inactive'`, `'all'` і `'none'`, а за замовчуванням дорівнює `'active'`.

**Навіщо це вам.** Кнопка «Оновити з сервера» в практиці викликає `invalidateQueries` з ключем речі. Ключ відгуків
починається з ключа речі, тому одна команда оновлює обидва записи сторінки, і це прямо випливає з правила збігу
початку.

## Що змінилося між 5.103.3 і 5.108.4

| Матеріал | Що змінилося |
|---|---|
| `Query Options` | нічого; текст однаковий за обома мітками |
| `Query Invalidation` | нічого; текст однаковий за обома мітками |
| `Prefetching & Router Integration` | числа `5000` і `60000` у прикладах записано як `5 * 1000` і `60 * 1000`; переписано абзац про нескінченні запити; посилання на приклад веде на `contacts-react-router` замість `react-router` |
| приклад | перейменовано на `contacts-react-router`; React Router 6 замінено на 8.5; описи запитів зібрано у `services/contacts/queries.ts`; `ensureQueryData` замінено на `query` зі `staleTime: 'static'`; бібліотеку `rooks` замінено на `@tanstack/react-pacer` |

Сама поведінка методів для теми дня між цими версіями не змінилася: метод `query` і позначку застарілості старих
методів додано ще у версії 5.102.0, тобто раніше за обидві мітки.

## Запитання для перевірки

**1. Що повертає функція `queryOptions` під час виконання і навіщо вона тоді потрібна?**

<details><summary>Відповідь</summary>

Вона повертає той самий об'єкт, який отримала. Користь у типах: TypeScript перевіряє, що поля є опціями запиту, і
позначає ключ типом даних. Тоді `getQueryData` з цим ключем знає тип даних у записі. А для дня головне інше: лоадер і
компонент беруть ключ з однієї функції, тому ключі не розходяться.

</details>

**2. Посібник `Prefetching & Router Integration` каже, що `staleTime`, переданий у `query`, діє лише для цього
виклику. Що з цього випливає для лоадера зі `staleTime: 'static'`?**

<details><summary>Відповідь</summary>

`'static'` у лоадері не робить дані свіжими для компонента. `useQuery` порівнює вік даних зі своїм `staleTime`, і,
якщо його не задано ні в описі, ні в налаштуваннях клієнта, вважає дані застарілими одразу. Тоді компонент після
лоадера робить другий запит. Тому `staleTime` задають в описі запиту або в `defaultOptions` клієнта, як у прикладі.

</details>

**3. У прикладі `Router Integration` коментарі завантажуються через `void queryClient.query(...).catch(noop)`, а
стаття через `await`. Чому?**

<details><summary>Відповідь</summary>

Стаття критична: без неї сторінка не має сенсу, тому лоадер її чекає, а помилку має побачити маршрутизатор. Коментарі
некритичні: лоадер лише запускає запит, не затримує рендеру й ковтає помилку, бо `useQuery` у компоненті спробує ще
раз сам.

</details>

**4. Приклад з контактами не задає `staleTime` у жодному описі запиту, але перше відкриття сторінки не дає подвійного
запиту. Чому?**

<details><summary>Відповідь</summary>

Клієнт прикладу створено з `defaultOptions: { queries: { staleTime: 10 * 1000 } }`. Це значення діє для всіх запитів
без власного `staleTime`, тому після лоадера дані 10 секунд свіжі, і `useQuery` не йде на сервер удруге.

</details>

**5. Які записи зачепить `invalidateQueries({ queryKey: ['todos'] })`, а які `invalidateQueries({ queryKey:
['todos'], exact: true })`, якщо в кеші є `['todos']` і `['todos', { page: 1 }]`?**

<details><summary>Відповідь</summary>

Перший виклик зачепить обидва записи, бо обидва ключі починаються з `'todos'`. Другий зачепить лише `['todos']`, бо
з `exact: true` ключ має збігтися повністю.

</details>

**6. Що стається з записом після `invalidateQueries`, якщо його зараз ніхто не показує?**

<details><summary>Відповідь</summary>

Його позначають застарілим, але не перезапитують, бо за замовчуванням `refetchType` дорівнює `'active'`. Коли на
екрані з'явиться компонент із `useQuery`, який читає цей запис, бібліотека побачить, що він застарілий, і перезапитає
його фоном. Лоадер зі `staleTime: 'static'` і такий запис віддасть одразу, без запиту.

</details>

**7. У прикладі з версії 5.103.3 ви бачите `queryClient.ensureQueryData(contactDetailQuery(id))`. Як цей рядок
записано у версії 5.108.4?**

<details><summary>Відповідь</summary>

`queryClient.query({ ...contactsQueries.detail(params.contactId), staleTime: 'static' })`. Опис запиту переїхав у
`services/contacts/queries.ts`, а застарілий метод замінено на `query` зі `'static'`, як радить довідник.

</details>
