# Лекція. Фаза 3, день 7. Стор поза React і перепідключення

Учора компонент сам відкривав з'єднання WebSocket і сам його закривав. Поки ціну показує один компонент, цього
досить. Але ціну BTC показують і перелік, і шапка, і картка пари. Якщо кожен відкриє своє з'єднання, біржа отримає три
з'єднання з однаковими потоками, а на екрані можуть стояти три різні «поточні» ціни, бо повідомлення в кожне з'єднання
приходять у свою мить. А з'єднання, яке обірвалося й не піднялося, мовчки показує старі числа так, ніби вони живі.
Сьогодні ви винесете з'єднання з компонентів в окремий модуль, який тримає одне з'єднання на всіх, і навчите його
підніматися після обриву. Скільки займає кожна частина, сказано в розділі «Як читати цю лекцію».

Числа й вивід у лекції отримано на React 19.3.1, Node 24.22.0 і Vitest 5.1.0 із середовищем jsdom 31.0.0, тобто з
імітацією документа браузера всередині Node, яка не малює і не має мережі. Тому досліди з компонентами підміняють клас
`WebSocket`, як учора. Скрипти із затримками запускає просто `node`: ваш Node 26, як і Node 24, сам прибирає з файлів
`.ts` записи типів і виконує решту як JavaScript.

Практика дня продовжує вчорашній список монет: ціни переїдуть із компонента в стор, а шапка покаже ціну BTC і стан
з'єднання. Щоб не показувати розв'язку, лекція бере домашню бібліотеку з учорашньої лекції: сторінка показує, скільки
вільних місць у читальних залах.

**Після лекції ви зможете пояснити:**

- чому з'єднання в кожному компоненті погано ділиться між компонентами;
- що таке стор і що роблять його функції `subscribe` і `getSnapshot`;
- як хук `useSyncExternalStore` читає стор і коли перемальовує компонент;
- навіщо стор закриває з'єднання не одразу, а через секунду-дві після останнього підписника;
- чому записи стору мають бути незмінними і як це дає перемальовувати лише змінений рядок;
- що буде, якщо `getSnapshot` щоразу повертає новий об'єкт або `subscribe` оголошено всередині компонента;
- як рахувати паузу перед повторним з'єднанням: експоненційно, зі стелею і з повним джитером;
- чому події `online` і `offline` лише підказка.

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
| 1 | Стор: одне з'єднання на всі компоненти | стор як звичайний модуль; `subscribe` і `getSnapshot`; `useSyncExternalStore`; затримка закриття | 25 хвилин | написати стор із підписниками і два хуки, якими компоненти його читають |
| 2 | Знімок і перемальовування | незмінні записи; `Profiler`; дві пастки дня | 15 хвилин | пояснити, чому перемальовується лише змінений рядок, і впізнати обидві пастки за повідомленням React |
| 3 | Перепідключення | чому обрив щоденний; експоненційна пауза, стеля і джитер; індикатор стану; `online` і `offline`; запитання за всю лекцію | 25 хвилин | порахувати паузи перед спробами і пояснити кожен рядок журналу перепідключення |

**Разом на всю лекцію:** 65 хвилин.

## Частина 1 з 3. Стор: одне з'єднання на всі компоненти

Ця частина виносить з'єднання з компонента в окремий модуль і показує, як компоненти React читають цей модуль. Із
учорашнього дня знадобиться одне: з'єднання відкривають і закривають у певну мить, і кожне нове з'єднання знову
проходить рукостискання, яке з біржею забирає одну-дві секунди.

## Чому з'єднання в компоненті погано ділиться

Учорашній компонент тримав з'єднання сам: ефект відкривав його, прибирання закривало. Уявіть, що вільні місця зали 1
показують два компоненти: шапка сторінки й перелік зал. Кожен має свій ефект, тож з'єднань два. Сервер надсилає те
саме двічі, а мережа і процесор роблять подвійну роботу. До того ж повідомлення в два з'єднання приходять у різні
миті, і на короткий час шапка може показати 12 вільних місць, а перелік 11. Людина бачить дві «поточні» цифри й не
знає, якій вірити.

Розв'язок такий. З'єднання тримає не компонент, а звичайний модуль JavaScript, тобто файл, який імпортують компоненти.
Такий модуль називають **стором** (store, «сховище»). Стор зберігає три речі: одне з'єднання, останній запис по кожній
залі і перелік **підписників**, тобто функцій, які треба викликати, коли дані змінилися. Компоненти нічого не
відкривають: вони підписуються на стор і читають із нього.

## Файли дослідів

Кожен приклад коду в цій лекції є цілим файлом. Над кожним блоком коду написано, куди його покласти і як запустити.
Усі файли лежать у теці `spa/src/lab/f3-d07/`, тобто в теці дослідів сьогоднішнього дня у вашому проєкті `spa`.
Команди запускайте з теки `spa`. Теку не видаляйте до кінця дня: її файли потрібні всім трьом частинам лекції й
розбору читання. Практиці вона не заважає: команди `tsc` і `eslint` на цих файлах нічого не друкують.

У jsdom немає сервера, тому досліди з компонентами підміняють клас `WebSocket` власним, як учора. Підмінений клас
друкує, коли з'єднання створено й закрито, а тест сам вирішує, коли «відповів сервер»: викликає `serverOpen`,
`serverSend` або `serverDrop`. Останній імітує обрив без кадру закриття, після якого браузер ставить код 1006. Клас
успадковує вбудований клас `EventTarget`, тому має методи `addEventListener` і `dispatchEvent`, як справжній
`WebSocket`: перший додає слухача події, другий надсилає подію всім слухачам.

Файл `spa/src/lab/f3-d07/fake-socket.ts`:

```ts
// Підмінений WebSocket для дослідів у jsdom: справжньої мережі там немає. Кожен об'єкт друкує, коли його створили й
// закрили, а тест сам вирішує, коли «відповів сервер».
export const sockets: FakeWebSocket[] = []

export class FakeWebSocket extends EventTarget {
  readyState = 0
  readonly url: string
  readonly number: number

  constructor(url: string) {
    super()
    this.url = url
    sockets.push(this)
    this.number = sockets.length
    console.log(`   з'єднання ${this.number}: створено`)
  }

  serverOpen() {
    this.readyState = 1
    this.dispatchEvent(new Event('open'))
  }

  serverSend(data: string) {
    this.dispatchEvent(new MessageEvent('message', { data }))
  }

  // З'єднання обірвалося без кадру закриття.
  serverDrop() {
    this.readyState = 3
    this.dispatchEvent(new CloseEvent('close', { code: 1006, wasClean: false }))
  }

  close(code?: number, reason?: string) {
    console.log(`   з'єднання ${this.number}: close(${code}, «${reason}»)`)
    this.readyState = 3
    this.dispatchEvent(new CloseEvent('close', { code, wasClean: true }))
  }
}
```

## Стор — звичайний модуль

Ось стор вільних місць цілком. Він довший, ніж потрібно для першої частини, бо вже вміє перепідключатися: ту його
частину пояснює третя частина лекції. Зараз дивіться на чотири речі: знімок, підписників, функцію `subscribe` і
функцію `stop`.

Стор робить функція `createSeatsStore`. Вона отримує налаштування і повертає об'єкт із функціями стору. Так досліди
можуть створити кілька сторів з різними налаштуваннями. У застосунку зазвичай створюють один стор на весь модуль.

Перепідключення потребує паузи з випадковою тривалістю. Її рахує функція `nextDelay` з окремого файла. Як вона
рахує, пояснює третя частина, а зараз досить знати, що вона повертає кількість мілісекунд.

Файл `spa/src/lab/f3-d07/backoff.ts`:

```ts
// Затримка перед повторним з'єднанням: експоненційна, зі стелею і повним джитером.
export const BASE_MS = 1000
export const CAP_MS = 30_000

// Для спроби номер attempt (0, 1, 2, …) повертає випадкову кількість мілісекунд від 0 до min(CAP_MS, BASE_MS × 2^attempt).
// random — функція, що повертає число від 0 до 1, як Math.random; тести передають свою, щоб вивід повторювався.
export function nextDelay(attempt: number, random: () => number = Math.random): number {
  const ceiling = Math.min(CAP_MS, BASE_MS * 2 ** attempt)
  return Math.floor(random() * ceiling)
}
```

Файл `spa/src/lab/f3-d07/seats-store.ts`:

```ts
// Стор вільних місць у читальних залах: звичайний модуль поза React. Він тримає одне з'єднання на всі компоненти,
// останній запис по кожній залі, стан з'єднання і перепідключається після обриву з повним джитером.
import { nextDelay } from './backoff'

export type Hall = { hall: number; free: number }
export type Status =
  | { kind: 'idle' }
  | { kind: 'connecting' }
  | { kind: 'open' }
  | { kind: 'reconnecting'; inMs: number }
  | { kind: 'offline' }
export type Snapshot = { status: Status; halls: Record<number, Hall> }

export type StoreOptions = {
  url: string
  graceMs?: number // скільки чекати після відходу останнього підписника, перш ніж закрити з'єднання
  stableMs?: number // скільки з'єднання має прожити, щоб лічильник спроб почався знову з нуля
  random?: () => number
  log?: (line: string) => void
}

export function createSeatsStore({ url, graceMs = 1500, stableMs = 5000, random = Math.random, log = () => {} }: StoreOptions) {
  let snapshot: Snapshot = { status: { kind: 'idle' }, halls: {} }
  const listeners = new Set<() => void>()
  let ws: WebSocket | null = null
  let attempt = 0
  let closeTimer: ReturnType<typeof setTimeout> | undefined
  let retryTimer: ReturnType<typeof setTimeout> | undefined
  let stableTimer: ReturnType<typeof setTimeout> | undefined

  // Новий знімок і сигнал усім підписникам. Старий знімок не змінюється.
  function update(next: Partial<Snapshot>) {
    snapshot = { ...snapshot, ...next }
    listeners.forEach((listener) => listener())
  }

  function connect() {
    retryTimer = undefined
    update({ status: { kind: 'connecting' } })
    const socket = new WebSocket(url)
    ws = socket
    log(`спроба ${attempt}: new WebSocket`)
    socket.addEventListener('open', () => {
      update({ status: { kind: 'open' } })
      stableTimer = setTimeout(() => {
        attempt = 0
        log('з’єднання стабільне, лічильник спроб скинуто')
      }, stableMs)
    })
    socket.addEventListener('message', (event) => {
      const data = JSON.parse(String(event.data)) as Hall
      if (snapshot.halls[data.hall]?.free === data.free) return
      // Новий запис лише для цієї зали; записи інших зал лишаються тими самими об'єктами.
      update({ halls: { ...snapshot.halls, [data.hall]: { hall: data.hall, free: data.free } } })
    })
    socket.addEventListener('close', (event) => {
      // Якщо ws уже не це з'єднання, стор закрив його сам і перепідключатися не треба.
      if (ws === socket) lost(event.code)
    })
  }

  // З'єднання втрачено: пауза, запис у журнал, стан reconnecting і таймер на нову спробу.
  function lost(code: number) {
    ws = null
    clearTimeout(stableTimer)
    clearTimeout(retryTimer)
    const inMs = nextDelay(attempt, random)
    log(`close ${code}; наступна спроба через ${inMs} мс`)
    attempt++
    update({ status: { kind: 'reconnecting', inMs } })
    retryTimer = setTimeout(connect, inMs)
  }

  // Мережа зникла, на думку браузера: це лише підказка, з'єднання стор не чіпає.
  const onOffline = () => update({ status: { kind: 'offline' } })
  // Мережа повернулася: якщо стор чекає наступної спроби, він пробує одразу.
  const onOnline = () => {
    if (retryTimer !== undefined) {
      clearTimeout(retryTimer)
      connect()
    } else if (ws) update({ status: { kind: ws.readyState === 1 ? 'open' : 'connecting' } })
  }

  function stop() {
    clearTimeout(retryTimer)
    retryTimer = undefined
    const socket = ws
    ws = null
    socket?.close(1000, 'no subscribers')
    attempt = 0
    window.removeEventListener('offline', onOffline)
    window.removeEventListener('online', onOnline)
    snapshot = { status: { kind: 'idle' }, halls: snapshot.halls }
    log('підписників немає: з’єднання закрито')
  }

  function subscribe(listener: () => void) {
    listeners.add(listener)
    clearTimeout(closeTimer)
    if (ws === null && retryTimer === undefined) {
      window.addEventListener('offline', onOffline)
      window.addEventListener('online', onOnline)
      connect()
    }
    return () => {
      listeners.delete(listener)
      if (listeners.size > 0) return
      // graceMs 0 закриває одразу, без таймера: так видно, навіщо потрібна затримка.
      if (graceMs === 0) stop()
      else closeTimer = setTimeout(stop, graceMs)
    }
  }

  return {
    subscribe,
    getSnapshot: () => snapshot,
    // Службова функція для перевірки перепідключення: закриває з'єднання кодом 4000 і одразу поводиться як після
    // обриву, не чекаючи, поки сервер відповість на закриття.
    drop: (code = 4000) => {
      const socket = ws
      ws = null
      socket?.close(code, 'test drop')
      lost(code)
    },
    listenerCount: () => listeners.size,
  }
}

export type SeatsStore = ReturnType<typeof createSeatsStore>
```

Розберемо те, що потрібно першій частині.

- **Знімок.** Змінна `snapshot` тримає все, що стор знає: стан з'єднання `status` і записи зал `halls`. Знімок ніколи
  не змінюють на місці. Функція `update` будує новий об'єкт `{ ...snapshot, ...next }`, тобто копію старого з
  заміненими полями, і кладе його в `snapshot`. Старий знімок лишається таким, яким був. Тип `Partial<Snapshot>` у
  параметрі `update` означає «ті самі поля, що в `Snapshot`, але кожне необов'язкове»: функція отримує лише ті поля,
  що змінилися.
- **Підписники.** Множина `listeners` тримає функції підписників. `Set` — вбудований клас JavaScript, у якому кожне
  значення може бути лише один раз. Після кожної зміни `update` викликає всіх підписників.
- **Тип `Status`.** Стан з'єднання описано **об'єднанням** типів: значення має одну з п'яти форм, і поле `kind` каже,
  яку саме. Лише форма `reconnecting` має ще поле `inMs`, через скільки мілісекунд буде наступна спроба. Об'єднання
  типів пояснювала лекція «TypeScript: основи» у фазі 0.
- **`subscribe(listener)`.** Додає підписника. Якщо з'єднання немає і стор не чекає наступної спроби, тобто це перший
  підписник, функція відкриває з'єднання функцією `connect`. Вона повертає функцію відписки. Відписка прибирає
  підписника, а коли підписників не лишилося, запускає таймер: через `graceMs` мілісекунд, за замовчуванням 1500,
  стор викличе `stop`. Якщо до того хтось підпишеться знову, `subscribe` скасує таймер функцією `clearTimeout`.
- **`stop()`.** Закриває з'єднання кодом 1000 і причиною `no subscribers`. Перед закриттям вона кладе в `ws` значення
  `null`. Обробник `close` бачить, що закрили не поточне з'єднання стору, і не перепідключається: це закриття
  навмисне.
- **`getSnapshot()`.** Просто повертає `snapshot`. Доки нічого не змінилося, це той самий об'єкт.
- **Таймери.** Змінні `closeTimer`, `retryTimer` і `stableTimer` тримають номери таймерів, щоб їх можна було скасувати
  функцією `clearTimeout`. Їхній тип `ReturnType<typeof setTimeout>` означає «те, що повертає `setTimeout`»: у браузері
  це число, а в Node об'єкт, і такий запис підходить для обох.
- **`drop()`.** Службова функція для перевірки: закриває поточне з'єднання кодом 4000 і одразу поводиться так, ніби
  з'єднання обірвалося. Як стор поводиться після обриву, пояснює третя частина.

## `useSyncExternalStore`: як компонент читає стор

React має для сторів окремий хук, `useSyncExternalStore`. Довідник React, розділ `Parameters`, описує два його
аргументи. Перший, `subscribe`, отримує функцію `callback`, підписує її на стор і повертає функцію відписки. Коли стор
змінився, він має викликати `callback`; тоді React знову викличе `getSnapshot` і, якщо треба, перемалює компонент.
Другий, `getSnapshot`, повертає знімок даних, потрібних компоненту. Поки стор не змінився, повторні виклики
`getSnapshot` мають повертати те саме значення. Якщо значення інше, а порівнює React функцією `Object.is`, компонент
перемальовується.

Хуки лекції читають не весь знімок, а лише його частину.

Файл `spa/src/lab/f3-d07/seats-hooks.ts`:

```ts
// Хуки, якими компоненти читають стор. Функція subscribe стора одна на весь час роботи, тому React не перепідписується.
import { useSyncExternalStore } from 'react'
import type { Hall, SeatsStore, Status } from './seats-store'

// Запис однієї зали: той самий об'єкт, доки кількість місць у цій залі не змінилася.
export function useHall(store: SeatsStore, hall: number): Hall | undefined {
  return useSyncExternalStore(store.subscribe, () => store.getSnapshot().halls[hall])
}

// Стан з'єднання, як його бачить стор.
export function useConnectionStatus(store: SeatsStore): Status {
  return useSyncExternalStore(store.subscribe, () => store.getSnapshot().status)
}

// Текст стану для людини.
export function statusText(status: Status): string {
  if (status.kind === 'open') return 'на зв’язку'
  if (status.kind === 'reconnecting') return `перепідключаюсь через ${Math.ceil(status.inMs / 1000)} с`
  if (status.kind === 'offline') return 'немає мережі'
  return 'з’єднуюсь'
}
```

- `useHall(store, hall)` повертає запис однієї зали. Функція знімка тут `() => store.getSnapshot().halls[hall]`.
  Компонент перемалюється, лише коли зміниться саме цей запис.
- `useConnectionStatus(store)` повертає стан з'єднання.
- `statusText` перетворює стан на текст для людини: «з'єднуюсь», «на зв'язку», «перепідключаюсь через N с», «немає
  мережі».
- Імена обох хуків починаються з `use`, бо всередині вони викликають хук React. Посібник `Reusing Logic with Custom
  Hooks` пояснює, що так позначають **власні хуки**, тобто функції, які можна викликати лише там, де можна викликати
  хуки. Довідник `useSyncExternalStore`, розділ `Extracting the logic to a custom Hook`, радить саме це: компоненти
  рідко викликають `useSyncExternalStore` напряму, зазвичай через власний хук.
- Функція `store.subscribe` створюється один раз, разом зі стором, тому між рендерами вона та сама. Чому це важливо,
  показує друга частина.

## Перший підписник відкриває, останній закриває із затримкою

Тепер перевіримо, скільки з'єднань відкриває стор. Дослід показує шапку й перелік зал у `<StrictMode>`, тобто в
режимі, який під час розробки підключає кожну підписку двічі, як пояснювала вчорашня лекція. Потім він імітує перехід
між сторінками: стара сторінка зникає, а нова з'являється через 300 мс, наприклад тому, що лоадер маршруту чекав
даних, як у лекції «Лоадери й дії маршруту». Той самий дослід запускається двічі: із затримкою закриття 1500 мс і з
нулем, коли стор закриває з'єднання в ту саму мить, коли пішов останній підписник. Функція Vitest `vi.useFakeTimers`
підміняє таймери, тож 300 мс «минають» миттєво викликом `vi.advanceTimersByTime(300)`. Функцію `afterEach` Vitest
виконує після кожного тесту: тут вона повертає справжні таймери викликом `vi.useRealTimers` і справжній `WebSocket`
викликом `vi.unstubAllGlobals`.

Файл `spa/src/lab/f3-d07/shared.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d07/shared.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Два компоненти читають ту саму залу зі стору. Скільки з'єднань у <StrictMode> і під час переходу між сторінками,
// коли нова сторінка з'являється через 300 мс після того, як зникла стара: із затримкою закриття 1500 мс і без неї.
import { act, render } from '@testing-library/react'
import { StrictMode } from 'react'
import { afterEach, test, vi } from 'vitest'
import { FakeWebSocket, sockets } from './fake-socket'
import { useHall } from './seats-hooks'
import { createSeatsStore, type SeatsStore } from './seats-store'

afterEach(() => {
  vi.useRealTimers()
  vi.unstubAllGlobals()
})

function Header({ store }: { store: SeatsStore }) {
  const hall = useHall(store, 1)
  return <p>Шапка: зала 1, вільних місць {hall?.free ?? '…'}</p>
}

function HallList({ store }: { store: SeatsStore }) {
  const hall = useHall(store, 1)
  return <p>Перелік: зала 1, вільних місць {hall?.free ?? '…'}</p>
}

for (const graceMs of [1500, 0]) {
  test(`затримка закриття ${graceMs} мс`, () => {
    vi.useFakeTimers()
    vi.stubGlobal('WebSocket', FakeWebSocket)
    sockets.length = 0
    const store = createSeatsStore({ url: 'ws://127.0.0.1:8787/seats', graceMs, log: (line) => console.log(`   стор: ${line}`) })
    console.log(`затримка закриття ${graceMs} мс`)
    console.log('1. шапка й перелік у <StrictMode>')
    const page = render(
      <StrictMode>
        <Header store={store} />
        <HallList store={store} />
      </StrictMode>,
    )
    act(() => sockets.at(-1)!.serverOpen())
    console.log('2. перехід: стара сторінка зникла, нова з’являється через 300 мс')
    page.unmount()
    act(() => vi.advanceTimersByTime(300))
    render(<HallList store={store} />)
    console.log(`усього створено з'єднань: ${sockets.length}, підписників зараз: ${store.listenerCount()}`)
  })
}
```

```text
$ npx vitest run src/lab/f3-d07/shared.test.tsx --reporter=verbose --disable-console-intercept
затримка закриття 1500 мс
1. шапка й перелік у <StrictMode>
   з'єднання 1: створено
   стор: спроба 0: new WebSocket
2. перехід: стара сторінка зникла, нова з’являється через 300 мс
усього створено з'єднань: 1, підписників зараз: 1
затримка закриття 0 мс
1. шапка й перелік у <StrictMode>
   з'єднання 1: створено
   стор: спроба 0: new WebSocket
   з'єднання 1: close(1000, «no subscribers»)
   стор: підписників немає: з’єднання закрито
   з'єднання 2: створено
   стор: спроба 0: new WebSocket
2. перехід: стара сторінка зникла, нова з’являється через 300 мс
   з'єднання 2: close(1000, «no subscribers»)
   стор: підписників немає: з’єднання закрито
   з'єднання 3: створено
   стор: спроба 0: new WebSocket
усього створено з'єднань: 3, підписників зараз: 1
   з'єднання 3: close(1000, «no subscribers»)
   стор: підписників немає: з’єднання закрито
 ✓ src/lab/f3-d07/shared.test.tsx > затримка закриття 1500 мс
 ✓ src/lab/f3-d07/shared.test.tsx > затримка закриття 0 мс
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

Із затримкою 1500 мс за весь дослід створено одне з'єднання. Обидва компоненти підписалися на той самий стор, і перший
підписник відкрив з'єднання. У `<StrictMode>` React відписав і одразу підписав компоненти знову, але таймер закриття
не встиг спрацювати: нова підписка його скасувала. Під час переходу підписників не було 300 мс, менше за 1500, тож
нова сторінка отримала те саме з'єднання.

Без затримки з'єднань три. `<StrictMode>` закрив перше з'єднання і відкрив друге, а перехід закрив друге і відкрив
третє. Із біржею кожне таке перевідкриття коштує одну-дві секунди без цін і ще одне з'єднання в ліміт Binance у
300 нових з'єднань за п'ять хвилин з однієї IP-адреси. Останні два рядки виводу дав кінець тесту: бібліотека Testing
Library сама прибрала компонент, і стор без затримки одразу закрив з'єднання.

Затримку беруть такою, щоб звичайний перехід між сторінками в неї вкладався, але щоб покинута сторінка не тримала
з'єднання довго. Сьогодні ви берете півтори секунди, тобто 1500 мс.

## Що винести з частини 1

- Стор — звичайний модуль, який тримає одне з'єднання, останні записи й перелік підписників.
- `subscribe` додає підписника і повертає відписку; `getSnapshot` повертає той самий знімок, доки нічого не змінилося.
- Компоненти читають стор хуком `useSyncExternalStore` через власні хуки на зразок `useHall`.
- Перший підписник відкриває з'єднання, а останній, що пішов, закриває його через 1–2 секунди, щоб `<StrictMode>` і
  перехід між сторінками не перевідкривали з'єднання.

## Зупинка після частини 1: перевірте себе

**1. Шапка й перелік читають ціну BTC зі стору. Скільки з'єднань відкрито і хто його відкрив?**

<details><summary>Відповідь</summary>

Одне. Його відкрив перший підписник, тобто перший компонент, чий хук викликав `subscribe`. Другий компонент лише
додався до переліку підписників.

</details>

**2. Що має повертати функція `subscribe` і що з цим робить React?**

<details><summary>Відповідь</summary>

Функцію відписки. React викликає її, коли компонент зникає або коли отримує іншу функцію `subscribe`.

</details>

**3. Навіщо стор закриває з'єднання через 1500 мс після останнього підписника, а не одразу?**

<details><summary>Відповідь</summary>

`<StrictMode>` і перехід між сторінками відписують компоненти й одразу або трохи згодом підписують знову. Без затримки
стор щоразу закривав би з'єднання і відкривав нове з рукостисканням. У досліді без затримки вийшло три з'єднання
замість одного.

</details>

## Частина 2 з 3. Знімок і перемальовування

Перша частина показала стор, хуки й одне з'єднання на всі компоненти. Ця частина відповідає на питання, яке компоненти
React перемальовує після повідомлення, і показує дві пастки дня. Із першої частини знадобиться одне: React порівнює
те, що повертає функція знімка, функцією `Object.is`.

## Незмінні записи: перемальовується лише свій рядок

Подивіться ще раз на обробник `message` у сторі. Коли приходить повідомлення про залу 2, він будує новий об'єкт
`halls`, у якому лише запис зали 2 новий, а записи зал 1 і 3 — ті самі об'єкти, що були. Якщо кількість місць не
змінилася, обробник нічого не робить. Такі записи називають **незмінними** (immutable): запис не правлять на місці, а
замінюють новим, коли дані справді змінилися.

Чому це важливо, показує дослід із трьома рядками зал. Рахувати рендери допомагає вбудований компонент React
`Profiler`. Він обгортає частину дерева і після кожного рендеру цієї частини викликає функцію `onRender` з
ідентифікатором `id`. Те саме показує вкладка Profiler розширення React Developer Tools у браузері.

Файл `spa/src/lab/f3-d07/rows.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d07/rows.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Три рядки зал читають стор, кожен свою залу. Компонент Profiler рахує, скільки разів React малював кожен рядок.
import { act, render } from '@testing-library/react'
import { Profiler } from 'react'
import { test, vi } from 'vitest'
import { FakeWebSocket, sockets } from './fake-socket'
import { useHall } from './seats-hooks'
import { createSeatsStore, type SeatsStore } from './seats-store'

function HallRow({ store, hall }: { store: SeatsStore; hall: number }) {
  const record = useHall(store, hall)
  return <li>Зала {hall}: {record?.free ?? '…'}</li>
}

test('перемальовується лише рядок своєї зали', () => {
  vi.stubGlobal('WebSocket', FakeWebSocket)
  const store = createSeatsStore({ url: 'ws://127.0.0.1:8787/seats' })
  const renders: Record<string, number> = { 'зала 1': 0, 'зала 2': 0, 'зала 3': 0 }
  render(
    <ul>
      {[1, 2, 3].map((hall) => (
        <Profiler key={hall} id={`зала ${hall}`} onRender={(id) => renders[id]++}>
          <HallRow store={store} hall={hall} />
        </Profiler>
      ))}
    </ul>,
  )
  act(() => sockets.at(-1)!.serverOpen())
  for (const hall of [1, 2, 3]) act(() => sockets.at(-1)!.serverSend(`{"hall":${hall},"free":10}`))
  console.log(`після перших трьох повідомлень:        ${JSON.stringify(renders)}`)
  act(() => sockets.at(-1)!.serverSend('{"hall":2,"free":9}'))
  console.log(`після повідомлення про залу 2:          ${JSON.stringify(renders)}`)
  act(() => sockets.at(-1)!.serverSend('{"hall":2,"free":9}'))
  console.log(`після такого самого повідомлення ще раз: ${JSON.stringify(renders)}`)
  vi.unstubAllGlobals()
})
```

```text
$ npx vitest run src/lab/f3-d07/rows.test.tsx --reporter=verbose --disable-console-intercept
   з'єднання 1: створено
після перших трьох повідомлень:        {"зала 1":2,"зала 2":2,"зала 3":2}
після повідомлення про залу 2:          {"зала 1":2,"зала 2":3,"зала 3":2}
після такого самого повідомлення ще раз: {"зала 1":2,"зала 2":3,"зала 3":2}
 ✓ src/lab/f3-d07/rows.test.tsx > перемальовується лише рядок своєї зали
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Кожен рядок спершу намалювався двічі: перший раз без даних, другий раз, коли прийшло повідомлення про його залу.
Повідомлення про залу 2 перемалювало лише рядок 2. Рядки 1 і 3 отримали від `getSnapshot` той самий об'єкт запису,
`Object.is` дав `true`, і React їх не чіпав. Повторне повідомлення з тією самою кількістю не перемалювало нічого,
бо стор не створив нового запису.

На біржі це важить більше, ніж у бібліотеці. Binance надсилає зведення по кожній парі щосекунди, і якщо перелік має
двадцять пар, без незмінних записів кожне повідомлення перемальовувало б усі двадцять рядків.

## Пастка: новий об'єкт у `getSnapshot`

Перша пастка дня — функція знімка, яка щоразу повертає новий об'єкт, наприклад копію всіх записів `{ ...halls }`.
Дослід нижче робить саме це. Щоб зібрати повідомлення React, тест підміняє `console.error` функцією `vi.spyOn(...)`
з `mockImplementation`: замість друку підміна кладе перший рядок кожного повідомлення в масив `errors`. Наприкінці
`vi.restoreAllMocks` повертає справжній `console.error`.

Файл `spa/src/lab/f3-d07/snapshot-pitfall.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d07/snapshot-pitfall.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Пастка дня: функція знімка щоразу повертає новий об'єкт. Що скаже React.
import { render } from '@testing-library/react'
import { useSyncExternalStore } from 'react'
import { test, vi } from 'vitest'
import { FakeWebSocket } from './fake-socket'
import { createSeatsStore, type SeatsStore } from './seats-store'

function AllHalls({ store }: { store: SeatsStore }) {
  // Новий об'єкт на кожен виклик, навіть коли в сторі нічого не змінилося.
  const halls = useSyncExternalStore(store.subscribe, () => ({ ...store.getSnapshot().halls }))
  return <p>Зал у знімку: {Object.keys(halls).length}</p>
}

test('getSnapshot повертає новий об’єкт', () => {
  vi.stubGlobal('WebSocket', FakeWebSocket)
  const errors: string[] = []
  vi.spyOn(console, 'error').mockImplementation((...args) => errors.push(String(args[0]).split('\n')[0]))
  const store = createSeatsStore({ url: 'ws://127.0.0.1:8787/seats' })
  try {
    render(<AllHalls store={store} />)
    console.log('рендер пройшов')
  } catch (error) {
    console.log(`рендер кинув: ${(error as Error).message.split('\n')[0]}`)
  }
  console.log(`console.error викликано ${errors.length} разів, перше повідомлення:`)
  console.log(`  ${errors[0]}`)
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})
```

```text
$ npx vitest run src/lab/f3-d07/snapshot-pitfall.test.tsx --reporter=verbose --disable-console-intercept
   з'єднання 1: створено
рендер кинув: Maximum update depth exceeded. This can happen when a component repeatedly calls setState inside componentWillUpdate or componentDidUpdate. React limits the number of nested updates to prevent infinite loops.
console.error викликано 1 разів, перше повідомлення:
  The result of getSnapshot should be cached to avoid an infinite loop
 ✓ src/lab/f3-d07/snapshot-pitfall.test.tsx > getSnapshot повертає новий об’єкт
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

React спершу пише в консоль `The result of getSnapshot should be cached to avoid an infinite loop`, тобто «результат
getSnapshot треба зберігати, щоб уникнути нескінченного циклу», а потім кидає помилку `Maximum update depth exceeded`:
перевищено найбільшу глибину оновлень. Довідник React, розділ Troubleshooting `I'm getting an error: "The result of
getSnapshot should be cached"`, пояснює ланцюжок. React перемальовує компонент, якщо `getSnapshot` повернула не те, що
минулого разу. Нова копія щоразу інша, тож після кожного рендеру React бачить «зміну» і малює знову, без кінця.

Виправлення: функція знімка повертає те, що вже лежить у сторі, а нові об'єкти стор створює лише тоді, коли дані
справді змінилися. Саме так працює `update` у нашому сторі.

## Друга пастка: `subscribe` усередині компонента

Друга пастка — функція `subscribe`, оголошена всередині компонента. На кожен рендер це нова функція. Довідник React,
розділ `Caveats`, пише: якщо під час рендеру передано іншу функцію `subscribe`, React підпишеться на стор заново цією
новою функцією. Дослід порівнює чотири рендери з такою функцією і з функцією, оголошеною поза компонентом. Запис
`as const` після масиву пар каже TypeScript, що масив не зміниться, тож у кожній парі перший елемент лишається рядком,
а другий компонентом.

Файл `spa/src/lab/f3-d07/subscribe-inside.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d07/subscribe-inside.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Друга пастка: subscribe оголошено всередині компонента. Скільки разів React підписується за чотири рендери.
import { render } from '@testing-library/react'
import { useSyncExternalStore } from 'react'
import { test } from 'vitest'

const value = 0
const listeners = new Set<() => void>()
let subscribeCalls = 0
const getSnapshot = () => value

function subscribeOutside(listener: () => void) {
  subscribeCalls++
  listeners.add(listener)
  return () => listeners.delete(listener)
}

function Inside({ label }: { label: string }) {
  // Нова функція на кожен рендер.
  function subscribe(listener: () => void) {
    subscribeCalls++
    listeners.add(listener)
    return () => listeners.delete(listener)
  }
  return <p>{label}: {useSyncExternalStore(subscribe, getSnapshot)}</p>
}

function Outside({ label }: { label: string }) {
  return <p>{label}: {useSyncExternalStore(subscribeOutside, getSnapshot)}</p>
}

for (const [title, View] of [['subscribe всередині компонента', Inside], ['subscribe поза компонентом', Outside]] as const) {
  test(title, () => {
    subscribeCalls = 0
    const view = render(<View label="рендер 1" />)
    for (const n of [2, 3, 4]) view.rerender(<View label={`рендер ${n}`} />)
    console.log(`${title}: за 4 рендери викликів subscribe ${subscribeCalls}`)
  })
}
```

```text
$ npx vitest run src/lab/f3-d07/subscribe-inside.test.tsx --reporter=verbose --disable-console-intercept
subscribe всередині компонента: за 4 рендери викликів subscribe 4
subscribe поза компонентом: за 4 рендери викликів subscribe 1
 ✓ src/lab/f3-d07/subscribe-inside.test.tsx > subscribe всередині компонента
 ✓ src/lab/f3-d07/subscribe-inside.test.tsx > subscribe поза компонентом
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

Чотири рендери дали чотири підписки, а з функцією поза компонентом підписка одна. Для стору з біржею це означало б
відписку й нову підписку після кожного повідомлення, бо кожне повідомлення дає рендер. Розділ Troubleshooting `My
subscribe function gets called after every re-render` радить винести `subscribe` за межі компонента або обгорнути її в
`useCallback`, тобто в хук, який між рендерами повертає ту саму функцію, доки не змінилися його залежності. У нашому
сторі `subscribe` створюється разом зі стором, тому проблеми немає.

## Що винести з частини 2

- Записи стору незмінні: новий об'єкт з'являється лише для запису, який змінився.
- `useSyncExternalStore` з функцією знімка, що повертає один запис, перемальовує лише компонент, чий запис змінився.
- `getSnapshot`, що щоразу повертає новий об'єкт, дає `The result of getSnapshot should be cached` і нескінченні
  рендери.
- `subscribe`, оголошена всередині компонента, перепідписує стор на кожному рендері; її оголошують поза компонентом.

## Зупинка після частини 2: перевірте себе

**1. Прийшло повідомлення про ETH. Чому рядок BTC не перемальовується?**

<details><summary>Відповідь</summary>

Стор створив новий запис лише для ETH, а запис BTC лишився тим самим об'єктом. Функція знімка рядка BTC повернула той
самий об'єкт, `Object.is` дав `true`, і React рядок не чіпав.

</details>

**2. Функція знімка `() => ({ ...store.getSnapshot().halls })`. Що скаже React?**

<details><summary>Відповідь</summary>

Спершу `The result of getSnapshot should be cached to avoid an infinite loop`, а потім помилку `Maximum update depth
exceeded`: кожен виклик повертає новий об'єкт, і React без кінця бачить зміну.

</details>

**3. Чому `function subscribe(...)` усередині компонента погана навіть тоді, коли все працює?**

<details><summary>Відповідь</summary>

На кожен рендер це нова функція, і React відписується та підписується заново. У досліді чотири рендери дали чотири
підписки замість однієї.

</details>

## Частина 3 з 3. Перепідключення

Дві перші частини навчили стор тримати одне з'єднання і віддавати компонентам незмінні записи. Але з'єднання може
обірватися, і тоді стор має відкрити його знову. Із попередніх частин знадобляться дві речі: обробник `close` у сторі
відрізняє навмисне закриття від обриву, а стан з'єднання лежить у знімку разом із записами.

## Чому перепідключення — щоденна подія

Учорашня лекція показала, як з'єднання закінчується без вашої волі. Зникла мережа, і браузер ставить код 1006. Сервер
не отримав відповіді на ping, і Binance закриває з'єднання кодом 1008. Документація Binance, розділ
`General WSS information`, додає ще дві причини: з'єднання з `stream.binance.com` живе не довше 24 годин, а перед
вимкненням сервера біржа надсилає подію `serverShutdown` і просить відкрити з'єднання наново. Отже, сторінка, відкрита
на день, точно переживе хоча б один обрив, і перепідключення треба писати як звичайну роботу, а не як рідкісну аварію.

## Експоненційна затримка, стеля і джитер

Перепідключатися одразу після обриву погано. Якщо біржа лежить, сторінка за хвилину надішле сотні спроб, і кожна
марна. Тому перед кожною спробою чекають, і пауза росте. **Експоненційна затримка** (exponential backoff) подвоює
паузу з кожною невдалою спробою: 1 с, 2 с, 4 с, 8 с. **Стеля** (cap) не дає паузі рости вічно: без неї спроба номер
10, якщо рахувати з нуля, чекала б 1024 с, тобто 17 хвилин. Сьогодні стеля 30 с.

Третя складова — **джитер** (jitter), тобто випадковий розкид паузи. Ви берете **повний джитер**: перед спробою номер
`n` стор чекає випадковий час від нуля до `min(30 с, 1 с × 2^n)`. Нумерація спроб починається з нуля. Саме це рахує
функція `nextDelay` з файла `backoff.ts`, показаного в першій частині. Метод `Math.random()` повертає випадкове число
від 0 до 1; функція множить його на межу і відкидає дробову частину методом `Math.floor`.

Щоб вивід дослідів повторювався, вони беруть не `Math.random`, а генератор з **зерном** (seed): однакове зерно дає
однакову послідовність «випадкових» чисел.

Файл `spa/src/lab/f3-d07/seeded.ts`:

```ts
// Передбачуваний генератор випадкових чисел для дослідів: однакове зерно дає однакову послідовність.
// Алгоритм mulberry32: кілька множень і зсувів над 32-бітним числом.
export function seeded(seed: number): () => number {
  let state = seed >>> 0
  return () => {
    state = (state + 0x6d2b79f5) >>> 0
    let t = state
    t = Math.imul(t ^ (t >>> 15), t | 1)
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61)
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}
```

Розбирати бітові операції в цьому файлі не обов'язково. Досить знати, що кожен виклик повернутої функції дає наступне
«випадкове» число від 0 до 1, а однакове зерно дає ту саму послідовність.

Перший скрипт друкує паузи перед вісьмома спробами за чотирма правилами: без джитера, межу повного джитера і саму
паузу з повним джитером, а для порівняння ще правило бібліотеки partysocket версії 1.3.0, тобто обгортки над
`WebSocket`, яка сама перепідключається, і правило з прикладу біржі Kraken.

Файл `spa/src/lab/f3-d07/delays.ts`, запуск з теки `spa`: `node src/lab/f3-d07/delays.ts`:

```ts
// Затримки перед кожною з восьми спроб за чотирма правилами: без джитера, з повним джитером, як у partysocket 1.3.0
// і як у прикладі Kraken. Запуск з теки spa: node src/lab/f3-d07/delays.ts
import { BASE_MS, CAP_MS, nextDelay } from './backoff.ts'
import { seeded } from './seeded.ts'

const random = seeded(46)
const krakenRandom = seeded(7)
let kraken = 1000
console.log('спроба | без джитера | межа джитера | повний джитер | partysocket | Kraken')
for (let attempt = 0; attempt < 8; attempt++) {
  const plain = Math.min(CAP_MS, BASE_MS * 2 ** attempt)
  // partysocket 1.3.0: перша повторна спроба через 3000 мс, кожна наступна в 1,3 раза довша, не більше 10 000 мс,
  // без випадковості.
  const party = Math.min(10_000, Math.round(3000 * 1.3 ** attempt))
  // Kraken: пауза подвоюється від 1 с до 60 с, і до неї додається випадкова надбавка до 10 %.
  const krakenDelay = Math.round(kraken + krakenRandom() * kraken * 0.1)
  kraken = Math.min(kraken * 2, 60_000)
  const row = [attempt + 1, plain, `0–${plain}`, nextDelay(attempt, random), party, krakenDelay]
  console.log(row.map((cell) => String(cell).padStart(6)).join(' | '))
}
```

```text
$ node src/lab/f3-d07/delays.ts
спроба | без джитера | межа джитера | повний джитер | partysocket | Kraken
     1 |   1000 | 0–1000 |     60 |   3000 |   1001
     2 |   2000 | 0–2000 |   1830 |   3900 |   2012
     3 |   4000 | 0–4000 |   1768 |   5070 |   4391
     4 |   8000 | 0–8000 |   6354 |   6591 |   8559
     5 |  16000 | 0–16000 |   3601 |   8568 |  16834
     6 |  30000 | 0–30000 |   8200 |  10000 |  33298
     7 |  30000 | 0–30000 |  18448 |  10000 |  62797
     8 |  30000 | 0–30000 |    156 |  10000 |  61440
```

Розберемо стовпчики.

- **Без джитера.** Пауза подвоюється до стелі 30 000 мс на шостій спробі й далі не росте.
- **Повний джитер.** Пауза випадкова, але не більша за межу з сусіднього стовпчика. Загалом вона росте разом із межею,
  та не завжди: третя пауза, 1768 мс, коротша за другу, а восьма тривала лише 156 мс. Так і задумано: кожна спроба
  бере своє випадкове місце в межах дедалі ширшого проміжку.
- **partysocket.** Бібліотека, з кодом якої ви порівнюєте свій. У її файлі `ws.ts`, константа `DEFAULT`, стоять
  `minReconnectionDelay: 3000`, `reconnectionDelayGrowFactor: 1.3` і `maxReconnectionDelay: 10000`, а метод
  `_getNextDelay` множить 3000 мс на 1,3 у степені номера спроби і обрізає стелею 10 000 мс. Випадковості там немає.
  Лічильник спроб `partysocket` скидає, коли з'єднання прожило `minUptime`, за замовчуванням 5000 мс.
- **Kraken.** Сторінка `Reconnection and resilience`, розділ `Reconnection with backoff`, показує приклад на Python:
  пауза подвоюється від 1 с до 60 с, і до неї додається випадкова надбавка до 10 % паузи. Лічильник скидається після
  кожного успішного з'єднання.

## Навіщо випадковість: тисяча клієнтів

Якщо біржа перезапустилася, з'єднання обірвалися в тисячі сторінок одночасно. Без джитера всі вони однаково рахують
паузу і повертаються в ту саму мить. Сервер, який щойно піднявся, отримує тисячу рукостискань за мить і може знову
впасти. Це явище називають **стадом, що ломиться** (thundering herd). Сторінка Kraken прямо каже, що джитер потрібен,
щоб уникнути таких штормів повторних з'єднань. Другий скрипт рахує, скільки з тисячі клієнтів повернеться в кожну
секунду третьої спроби, коли межа дорівнює 4 с.

Файл `spa/src/lab/f3-d07/herd.ts`, запуск з теки `spa`: `node src/lab/f3-d07/herd.ts`:

```ts
// Тисяча клієнтів втратила з'єднання в одну мить, коли біржа перезапустилася. Скільки з них повернеться в кожну
// секунду третьої спроби, якщо пауза однакова для всіх, і якщо кожен бере випадкову паузу. Запуск з теки spa:
// node src/lab/f3-d07/herd.ts
import { nextDelay } from './backoff.ts'
import { seeded } from './seeded.ts'

const CLIENTS = 1000
const ATTEMPT = 2 // третя спроба: межа 4 секунди
const random = seeded(2026)
const plain = new Array(5).fill(0)
const jitter = new Array(5).fill(0)
for (let client = 0; client < CLIENTS; client++) {
  plain[Math.floor(Math.min(30_000, 1000 * 2 ** ATTEMPT) / 1000)]++
  jitter[Math.floor(nextDelay(ATTEMPT, random) / 1000)]++
}
console.log('секунда | без джитера | повний джитер')
for (let second = 0; second < 5; second++) {
  console.log(`${second}–${second + 1} с  | ${String(plain[second]).padStart(11)} | ${String(jitter[second]).padStart(13)}`)
}
```

```text
$ node src/lab/f3-d07/herd.ts
секунда | без джитера | повний джитер
0–1 с  |           0 |           249
1–2 с  |           0 |           252
2–3 с  |           0 |           250
3–4 с  |           0 |           249
4–5 с  |        1000 |             0
```

Без джитера всі 1000 клієнтів повертаються в ту саму секунду. З повним джитером приблизно по 250 клієнтів на кожну
з чотирьох секунд. Сервер отримує ту саму тисячу з'єднань, але розтягнуту в часі.

## Стор перепідключається сам

Тепер подивимося на третю частину стору: обробник `close`, функцію `lost` і таймери. Коли з'єднання стору закрилося не
навмисно, тобто `ws` усе ще вказує на нього, обробник викликає `lost`. Вона рахує паузу функцією `nextDelay(attempt,
random)`, пише її в журнал, збільшує лічильник спроб `attempt`, кладе в знімок стан `reconnecting` з паузою і ставить
таймер на `connect`. Коли нове з'єднання відкрилося, стор кладе стан `open` і ставить ще один таймер: якщо з'єднання
проживе `stableMs`, за замовчуванням 5000 мс, лічильник спроб скидається до нуля. Так одне випадкове відкриття між
обривами не обнуляє паузу, а довге стабільне з'єднання обнуляє.

Дослід п'ять разів поспіль обриває з'єднання службовою функцією `drop`, щойно стор перепідключився, і щоразу друкує
текст індикатора стану. Потім з'єднання живе 5 секунд, і дослід обриває його ще раз. Індикатор має атрибут
`role="status"`: так позначають повідомлення про стан, яке програма читання з екрана прочитає, не перериваючи людину,
а тест знаходить індикатор за цією роллю.

Файл `spa/src/lab/f3-d07/reconnect.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d07/reconnect.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// П'ять обривів поспіль: щойно стор перепідключився, з'єднання знову закривають кодом 4000. Потім з'єднання живе
// 5 секунд, лічильник спроб скидається, і ще один обрив.
import { act, render, screen } from '@testing-library/react'
import { test, vi } from 'vitest'
import { FakeWebSocket, sockets } from './fake-socket'
import { statusText, useConnectionStatus } from './seats-hooks'
import { seeded } from './seeded'
import { createSeatsStore, type SeatsStore } from './seats-store'

function StatusBadge({ store }: { store: SeatsStore }) {
  return <p role="status">{statusText(useConnectionStatus(store))}</p>
}

test('п’ять обривів поспіль', () => {
  vi.useFakeTimers()
  vi.stubGlobal('WebSocket', FakeWebSocket)
  const store = createSeatsStore({ url: 'ws://127.0.0.1:8787/seats', random: seeded(46), log: (line) => console.log(`стор: ${line}`) })
  render(<StatusBadge store={store} />)
  act(() => sockets.at(-1)!.serverOpen())
  console.log(`індикатор: ${screen.getByRole('status').textContent}`)
  for (let drop = 1; drop <= 5; drop++) {
    act(() => store.drop())
    console.log(`індикатор: ${screen.getByRole('status').textContent}`)
    act(() => vi.runOnlyPendingTimers())
    act(() => sockets.at(-1)!.serverOpen())
  }
  console.log(`індикатор: ${screen.getByRole('status').textContent}`)
  act(() => vi.advanceTimersByTime(5000))
  act(() => store.drop())
  vi.useRealTimers()
  vi.unstubAllGlobals()
})
```

```text
$ npx vitest run src/lab/f3-d07/reconnect.test.tsx --reporter=verbose --disable-console-intercept
   з'єднання 1: створено
стор: спроба 0: new WebSocket
індикатор: на зв’язку
   з'єднання 1: close(4000, «test drop»)
стор: close 4000; наступна спроба через 60 мс
індикатор: перепідключаюсь через 1 с
   з'єднання 2: створено
стор: спроба 1: new WebSocket
   з'єднання 2: close(4000, «test drop»)
стор: close 4000; наступна спроба через 1830 мс
індикатор: перепідключаюсь через 2 с
   з'єднання 3: створено
стор: спроба 2: new WebSocket
   з'єднання 3: close(4000, «test drop»)
стор: close 4000; наступна спроба через 1768 мс
індикатор: перепідключаюсь через 2 с
   з'єднання 4: створено
стор: спроба 3: new WebSocket
   з'єднання 4: close(4000, «test drop»)
стор: close 4000; наступна спроба через 6354 мс
індикатор: перепідключаюсь через 7 с
   з'єднання 5: створено
стор: спроба 4: new WebSocket
   з'єднання 5: close(4000, «test drop»)
стор: close 4000; наступна спроба через 3601 мс
індикатор: перепідключаюсь через 4 с
   з'єднання 6: створено
стор: спроба 5: new WebSocket
індикатор: на зв’язку
стор: з’єднання стабільне, лічильник спроб скинуто
   з'єднання 6: close(4000, «test drop»)
стор: close 4000; наступна спроба через 273 мс
 ✓ src/lab/f3-d07/reconnect.test.tsx > п’ять обривів поспіль
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Паузи 60, 1830, 1768, 6354 і 3601 мс — ті самі, що в стовпчику «повний джитер» скрипта `delays.ts`, бо зерно те саме.
Індикатор після кожного обриву показує «перепідключаюсь через N с», де N — пауза, округлена вгору до секунд, а після
відкриття «на зв'язку». Після 5 секунд стабільного з'єднання стор скинув лічильник, і наступний обрив знову взяв паузу
з першої межі, 0–1000 мс: 273 мс.

Чому `drop` не чекає події `close`, а одразу викликає `lost`? У справжньому браузері подія `close` після виклику
`close()` приходить лише тоді, коли сервер відповів своїм кадром закриття, а учорашня лекція показала, що Binance
відповідає за кілька секунд. У нашому запуску практики в Chrome, поки ще не було такого рядка в сторі, перший виклик
службової функції дав рядок журналу лише через 2,3 секунди, а повторні виклики `close()` на з'єднанні, що вже
закривається, нічого не робили. Тому `drop` кладе в `ws` значення `null`, щоб обробник `close` потім проігнорував це
з'єднання, і одразу рахує обрив.

Функція `vi.runOnlyPendingTimers()` виконує таймери, які вже стоять у черзі, тобто таймер наступної спроби, не чекаючи
справжнього часу. У браузері ви побачите ті самі рядки, але з паузами, які справді тривають.

## Kraken: підписку надсилають після кожного `open`

Якщо Binance з вашої мережі відповідає, дослід цього розділу можна не запускати. Прочитайте розділ однаково: він
показує, що ще, крім самого з'єднання, стор має відновити після обриву.

У Binance пари стоять в адресі, тому нове з'єднання одразу дає ціни. У Kraken адреса одна для всіх, а пари сторінка
називає повідомленням підписки, як показала лекція дня 46. Посібник Kraken `Reconnection and resilience`, розділ
`Re-subscribing after reconnect`, попереджає: після перепідключення біржа сама підписок не відновлює, і всі їх треба
надіслати знову. Дослід показує, що буде, якщо про це забути.

Файл `spa/src/lab/f3-d07/kraken-resubscribe.mjs`, запуск з теки `spa`: `node src/lab/f3-d07/kraken-resubscribe.mjs`:

```js
// Чи пам'ятає Kraken підписку після перепідключення. Перше з'єднання підписуємо на BTC/USD і закриваємо. Друге п'ять
// секунд лишаємо без підписки, а тоді підписуємо. Щоразу рахуємо, які повідомлення прийшли за п'ять секунд.
const subscription = JSON.stringify({ method: 'subscribe', params: { channel: 'ticker', symbol: ['BTC/USD'] } })
let count = {}

// Відкриває з'єднання з Kraken. Повідомлення рахує за назвою каналу, а відповідь на підписку за полем method.
async function connect() {
  const ws = new WebSocket('wss://ws.kraken.com/v2')
  ws.onmessage = (event) => {
    const { channel, method } = JSON.parse(event.data)
    const kind = channel ?? method
    count[kind] = (count[kind] ?? 0) + 1
  }
  await new Promise((resolve) => (ws.onopen = resolve))
  return ws
}

// Чекає п'ять секунд, друкує, що за цей час прийшло, і починає рахувати знову.
async function report(title) {
  await new Promise((resolve) => setTimeout(resolve, 5000))
  console.log(`${title}:`, JSON.stringify(count))
  count = {}
}

const first = await connect()
first.send(subscription)
await report("перше з'єднання, підписку надіслано")
first.close(1000)

const second = await connect()
await report("друге з'єднання, підписки немає")
second.send(subscription)
await report("друге з'єднання, підписку надіслано")
second.close(1000)
```

```text
$ node src/lab/f3-d07/kraken-resubscribe.mjs
перше з'єднання, підписку надіслано: {"status":1,"subscribe":1,"ticker":2,"heartbeat":5}
друге з'єднання, підписки немає: {"status":1}
друге з'єднання, підписку надіслано: {"subscribe":1,"ticker":2,"heartbeat":5}
```

Кількість цін у вашому запуску буде інша, бо Kraken надсилає ціну після кожної угоди. Розберемо, що видно.

- **Перше з'єднання підписане.** За п'ять секунд прийшло два повідомлення каналу `ticker`, тобто дві ціни. Решта
  службові: стан біржі `status`, відповідь на підписку `subscribe` і п'ять повідомлень `heartbeat`.
- **Друге з'єднання відкрите, але мовчить.** Прийшов лише `status`. Помилки немає, і події `close` теж немає, тож код
  не має з чого здогадатися, що цін не буде. Індикатор показував би «на зв'язку», а таблиця старі ціни.
- **Після підписки ціни пішли.** З'єднання те саме, друге: йому бракувало лише повідомлення.

Отже, у сторі для Kraken підписку надсилає обробник `open`, і робить це щоразу, а не лише вперше. Решта стору від
біржі не залежить: пауза, стеля, джитер, стани з'єднання й затримка закриття ті самі. Готовий стор для Kraken стоїть у
практиці частин 1 і 3.

## «Немає мережі»: підказка, а не гарантія

Браузер повідомляє про мережу двома подіями на `window`: `offline`, коли він вважає, що мережі немає, і `online`, коли
вона повернулася. Властивість `navigator.onLine` каже те саме прямо зараз. Сторінка MDN `Navigator: onLine property`
попереджає, що ця властивість ненадійна: браузери й операційні системи визначають «на зв'язку» по-різному, з'єднання з
локальною мережею вважають мережею навіть без доступу до інтернету, а на Windows стан залежить від того, чи досяжний
сервер Microsoft. Тому сторінка радить не вимикати можливостей за цим значенням, а лише показувати підказку.

Стор так і робить. Подія `offline` лише кладе в знімок стан `offline`, і індикатор показує «немає мережі», а з'єднання
стор не чіпає: якщо воно живе, повідомлення далі приходять. Подія `online` нічого не обіцяє, але дає шанс: якщо стор
чекає наступної спроби, він пробує одразу, не дочекавшись паузи. Учорашня практика показала, чому покладатися лише на
ці події не можна: у режимі `Offline` інструментів розробника з'єднання не обірвалося, а Binance закрив його кодом
1008 лише після повернення мережі.

Ще одна підказка стосується прихованих вкладок. Сторінка MDN `Page Visibility API`, розділ `Policies in place to aid
background page performance`, пише, що браузери пригальмовують таймери у фонових вкладках, але вкладки з живими
з'єднаннями WebSocket не гальмують, щоб ці з'єднання не обривалися через затримки. Отже, стор у фоновій вкладці далі
отримує ціни. Коли ж з'єднання обірвалося, живого вже немає, тож таймер повторної спроби у фоновій вкладці може
спрацювати пізніше, ніж задано.

## Як перевірити самому

Усі досліди запускаються з теки `spa`.

Команди для термінала, з теки `spa`:

```bash
node src/lab/f3-d07/delays.ts
node src/lab/f3-d07/herd.ts
npx vitest run src/lab/f3-d07 --reporter=verbose --disable-console-intercept
```

Перші дві команди друкують паузи й розподіл тисячі клієнтів. Остання запускає всі досліди з компонентами. Прапорець
`--disable-console-intercept` просить Vitest друкувати `console.log` тестів просто в термінал, як пояснювала лекція
«Компоненти й модулі» у фазі 1. Числа в паузах збігатимуться з лекцією, бо генератор має зерно.

Дослід із Kraken стоїть окремо, бо ходить на біржу й потребує інтернету: `node src/lab/f3-d07/kraken-resubscribe.mjs`.

## Типові хибні уявлення

**«Кожен компонент може тримати своє з'єднання, так простіше».** Тоді з'єднань стільки, скільки компонентів, і кожне
показує свою «поточну» ціну. Стор тримає одне з'єднання і один запис на пару для всіх.

**«`getSnapshot` може будувати зручний об'єкт для компонента».** Якщо вона щоразу будує новий об'єкт, React без кінця
бачить зміну і падає з `Maximum update depth exceeded`. Функція знімка повертає те, що вже лежить у сторі.

**«Останній підписник пішов — з'єднання треба закрити одразу».** Тоді `<StrictMode>` і кожен перехід між сторінками
перевідкривають з'єднання. Закривають через 1–2 секунди, якщо ніхто не підписався знову.

**«Чим довше чекаєш, тим краще, тож пауза може рости без меж».** Без стелі спроба номер 10 чекала б 17 хвилин. Стеля в
30 с не дає людині сидіти з мертвими цінами.

**«Джитер робить паузи хаотичними, без нього надійніше».** Без джитера тисячі клієнтів після збою повертаються в одну
мить і можуть знову покласти сервер. Повний джитер розносить їх у часі, а межа все одно росте.

**«`navigator.onLine` каже, чи є інтернет».** Він каже, що думає браузер, і MDN називає це значення ненадійним. Це
підказка для індикатора, а не причина закривати чи відкривати з'єднання.

## Як це проявиться далі

Наступний день, «Сотні повідомлень на секунду», візьме потік, де повідомлень значно більше, ніж кадрів на екрані, і
покаже, як стор збирає їх і віддає React не частіше, ніж браузер малює. Незмінні записи і функція знімка на один
запис знадобляться там одразу. У курсі NestJS, фаза 7, з'єднання з біржею переїде на ваш сервер, а стор у браузері
підключатиметься вже до нього; правила перепідключення лишаться тими самими.

## Перевірте себе

**1. Шапка, перелік і картка пари показують ціну BTC. Скільки з'єднань із біржею відкриває застосунок зі стором?**

<details><summary>Відповідь</summary>

Одне. Його відкрив перший підписник, а решта компонентів лише додалися до переліку підписників стору.

</details>

**2. Що мають повертати `subscribe` і `getSnapshot`?**

<details><summary>Відповідь</summary>

`subscribe` повертає функцію відписки. `getSnapshot` повертає знімок і той самий об'єкт, доки в сторі нічого не
змінилося.

</details>

**3. Чому стор із нульовою затримкою закриття відкрив у досліді три з'єднання?**

<details><summary>Відповідь</summary>

`<StrictMode>` відписав і підписав компоненти, а без затримки стор закрив з'єднання між цими двома діями і відкрив
нове. Перехід між сторінками з паузою 300 мс зробив те саме ще раз.

</details>

**4. Повідомлення змінило лише ціну ETH. Які рядки переліку перемалюються?**

<details><summary>Відповідь</summary>

Лише рядок ETH, якщо стор створює новий запис тільки для ETH, а функція знімка рядка повертає запис своєї пари. Решта
рядків отримують ті самі об'єкти, і `Object.is` дає `true`.

</details>

**5. Чому повний джитер іноді дає паузу коротшу, ніж попередня?**

<details><summary>Відповідь</summary>

Кожна пауза — випадкове число від нуля до межі, а межа подвоюється. Друге число може випасти меншим за перше: у
досліді третя пауза, 1768 мс, вийшла коротшою за другу, 1830 мс. Загалом паузи ростуть разом із межею.

</details>

**6. Пауза перед п'ятою спробою, тобто спробою номер 4, якщо рахувати з нуля: у яких межах вона лежить за правилом
повного джитера зі стелею 30 с?**

<details><summary>Відповідь</summary>

Від 0 до `min(30 000, 1000 × 2^4)`, тобто від 0 до 16 000 мс.

</details>

**7. Подія `offline` прийшла, а з'єднання ще живе. Що робить стор?**

<details><summary>Відповідь</summary>

Показує в індикаторі «немає мережі» і з'єднання не чіпає. Подія лише підказка: якщо повідомлення далі приходять,
з'єднання працює.

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| стор | звичайний модуль поза React, який тримає дані й з'єднання для багатьох компонентів |
| підписник | функція, яку стор викликає, коли його дані змінилися |
| `subscribe` | функція стору, що додає підписника і повертає функцію відписки |
| `getSnapshot` | функція, що повертає поточний знімок стору; той самий об'єкт, доки нічого не змінилося |
| знімок | незмінний об'єкт із даними стору в певну мить |
| `useSyncExternalStore` | хук React, що читає зовнішній стор і перемальовує компонент, коли знімок змінився |
| незмінний запис | запис, який не правлять на місці, а замінюють новим об'єктом, коли дані змінилися |
| `Profiler` | вбудований компонент React, що повідомляє про кожен рендер своєї частини дерева |
| затримка закриття | пауза між відходом останнього підписника і закриттям з'єднання |
| експоненційна затримка | пауза перед повторною спробою, що подвоюється з кожною невдачею |
| стеля | найбільша пауза, далі якої затримка не росте |
| повідомлення підписки | рядок, у якому сторінка називає серверу канал і пари; для Kraken його надсилають після кожного `open` |
| повний джитер | пауза, вибрана випадково від нуля до поточної межі |
| стадо, що ломиться | тисячі клієнтів, які після збою повертаються в одну мить |
| зерно | число, з якого генератор будує ту саму послідовність «випадкових» чисел |

## Що читати далі

- [Розбір читання до цього дня](../reading/f3-d07-reading.md): що саме написано на сторінці `useSyncExternalStore`, у
  посібнику про власні хуки, на сторінках MDN, у коді partysocket і в порадах Kraken.
- Стаття «Exponential Backoff And Jitter» у блозі AWS Architecture: звідки взялися повний джитер і стеля. Її немає в
  документації, яку тримають сервери курсу, тож читайте на сайті блогу.

---

Лекцію написано для цього курсу. Вона спирається на документацію React 19.3, сторінки MDN `Navigator: onLine property`
і `Page Visibility API`, код бібліотеки partysocket 1.3.0, документацію Binance Spot API і Kraken та на власні
запуски, описані поруч із кожним результатом. Тексти переказано своїми словами, а права на них належать їхнім авторам.
