# Лекція. Фаза 2, день 4. Мемоізація і React Compiler — один замір

На співбесіді питають: «Коли `useMemo` справді допомагає?». Відповідь «коли обчислення дороге» нічого не каже, поки
немає числа. Хук `useMemo` є одним з інструментів мемоізації. Мемоізацією називають запам'ятовування результату, щоб
не виконувати ту саму роботу вдруге. Сьогодні ви побачите, чому React викликає компоненти, пропси яких не змінилися,
як три інструменти ручної мемоізації це зупиняють, де вони нічого не дають і що робить із тим самим кодом React
Compiler. Кожен крок лекції має замір. Скільки займає кожна частина, сказано в розділі «Як читати цю лекцію».

Числа отримано на React 19.3.1, Vite 8.3.6, `@vitejs/plugin-react` 6.2.1 і TypeScript 6.0.3 у Chrome 158 без вікна.
Клацання були справжніми подіями миші. Їх браузеру надсилав скрипт через протокол інструментів розробника, тобто через
спосіб, яким інша програма керує Chrome. Усі заміри часу зроблено на збірці для профілювання, яку завела лекція
«Профайлер» (`vite build --mode profile`). Уповільнення процесора задавала команда протоколу
`Emulation.setCPUThrottlingRate`. Кожне число часу в таблицях є медіаною 45 клацань: три серії по 15 клацань після
чотирьох прогрівальних. Час першого показу є медіаною дев'яти відкриттів сторінки. Вікна розширення React Developer
Tools ми не відкривали, і біля кожного твердження про нього про це сказано.

Застереження про версію компілятора TypeScript: у перших лекціях про TypeScript команда `tsc` мала версію 7, а в
проєкті `spa` вона має версію 6.0. Це вимушене обмеження через ESLint. ESLint читає файли TypeScript через пакет
`typescript-eslint`, а цей пакет у версії 8.72 працює лише з TypeScript, нижчим за 6.1. Тому версію TypeScript у `spa`
закріплено на 6.0. Коли `typescript-eslint` запрацює з TypeScript 7, обмеження можна буде зняти.

Практика дня просить список на дві тисячі елементів із фільтром і лічильником. Щоб не показувати готового розв'язку,
лекція бере інший об'єкт: схему зали кінотеатру, де можна обирати місця.

Приклади цієї лекції можна запустити самому. Вони лежать у теці `spa/src/lab/f2-d04/`. Сама тека є сторінкою для
браузера: у ній лежать `index.html` і `main.tsx`, а екрани зали лежать у підтеці `hall/`. Сторінку збирає команда
`npx vite build`, а команда `npx vite preview` віддає зібране й друкує адресу. Файли з закінченням `.mjs` є скриптами, які виконує Node. Скриптам заміру потрібен окремий Chrome, запущений із
відкритим протоколом інструментів розробника. Запустіть його у своєму терміналі й залиште працювати:

```bash
google-chrome --headless=new --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-lab
```

Параметр `--headless=new` запускає Chrome без вікна, а `--user-data-dir` дає йому окрему теку профілю, тож це буде
другий, незалежний Chrome, і вашого звичайного вікна він не зачепить. Зупиняє його `Ctrl+C`. Якщо ваш Chrome
запускається іншою командою, підставте її, а інший порт передайте скриптам змінною `CDP_PORT`. Якщо команди
`google-chrome` немає або скрипт до браузера не підключається, читайте готові числа з таблиць: для практики дня
скрипти не потрібні, там ви клацаєте мишею і читаєте числа зі сторінки.

Файл, ім'я якого закінчується на `.test.tsx`, Vitest запускає як тест, а прапорець `--disable-console-intercept`
просить друкувати кожен `console.log` одразу. Над кожним прикладом стоїть команда, яка його запускає, і тека, з якої
її виконують. Досліди другої частини потребують пакетів компілятора, і встановлює їх перша команда частини 2.

Теки `spa/src/lab/f2-d04/` не видаляйте, коли дочитаєте частину: частина 2 бере файли частини 1, а частина 3 бере
файли частини 2. Частина прикладів навмисно порушує правила, тому лишати теку назавжди теж не можна. Коли її видалити,
скаже практика частини 3. Сама практика лежить в іншій теці, `spa/src/lessons/f2-d04/`, і від цього не постраждає.

**Після лекції ви зможете пояснити:**

- чому React викликає дочірні компоненти, хоча їхні пропси не змінилися;
- що запам'ятовує `useMemo` і як поріг в 1 мс перевірити через `console.time`;
- як `memo` порівнює пропси й чому одна нова функція чи об'єкт зводить її нанівець;
- навіщо потрібен `useCallback` і чому він не скасовує створення функції;
- чому перед мемоізацією варто спробувати опустити стан нижче;
- що React Compiler робить із кодом компонента і завдяки чому React пропускає дочірні компоненти без `memo`;
- які пакети вмикають компілятор у шаблоні Vite і за чим видно, що він спрацював;
- де компілятор дав більше за ручну мемоізацію, а де менше;
- що стається з компонентом, який порушує `Rules of React`, і як про це дізнатися.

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
| 1 | Ручна мемоізація | зала на 1200 місць і повільна кнопка «Легенда»; три числа й скрипт заміру; чому React викликає всі клітинки; `useMemo`; `memo` і поверхневе порівняння пропсів; `useCallback`; пастка з об'єктом у пропсі; стан нижче замість мемоізації | 45 хвилин | заміряти рендер трьома числами і вирішити, де `useMemo`, `memo` і `useCallback` справді дадуть виграш |
| 2 | React Compiler | що компілятор робить із компонентом; чому React пропускає дочірні компоненти без `memo`; як увімкнути компілятор у шаблоні Vite і за чим видно, що він спрацював; три гілки й один замір; де компілятор не замінив ручну мемоізацію; коли він пропускає компонент чи зберігає те, що не треба | 35 хвилин | увімкнути компілятор, перевірити, що він обробив компонент, і порівняти його з ручною мемоізацією одним заміром |
| 3 | Лінт і журнал | правила компілятора в лінті шаблону; як записати результат у журнал; типові хибні уявлення; запитання за всю лекцію | 15 хвилин | довести лінт до чистого виводу перед компілятором і записати результат заміру в журнал |

**Разом на всю лекцію:** 95 хвилин.

## Частина 1 з 3. Ручна мемоізація

Ця частина починає зі схеми зали кінотеатру, де кнопка «Легенда» відгукується із затримкою. Ви налаштуєте замір трьома
числами, побачите, чому React викликає всі 1200 клітинок, і перевірите числами кожен із трьох інструментів ручної
мемоізації.

Перш ніж читати далі, відкрийте теорію цієї частини й запишіть свою відповідь на загадку «Три страви й одна кнопка».
Усе потрібне для неї сказано в її умові, а розділи цієї частини про `memo` і `useCallback` відповідь уже видають.

## Скарга: кнопка «Легенда» відгукується із затримкою

Екран показує залу на 30 рядів по 40 місць, разом 1200 кнопок. Клацання по місцю обирає його. Над залою стоять прогноз
виторгу, сума за обрані місця, кнопка зміни тарифу й кнопка «Легенда», яка показує один абзац пояснення. Користувачі
кажуть, що саме ця остання кнопка спрацьовує не одразу. Ось код. Дані зали й обчислення лежать у файлі `seats.ts`.
Клітинка місця й абзац легенди лежать у файлі `parts.tsx`, де є ще клітинка `LookCell`, яка знадобиться пізніше. Сам
екран лежить у файлі `Plain.tsx`. Рядки з `useRenderCount` і `console.time` у ньому є приладами заміру, і їх пояснює
наступний розділ.

Файл `spa/src/lab/f2-d04/hall/seats.ts`:

```ts
export type Seat = { id: number; row: number; place: number; price: number }
export type Tariff = 'day' | 'evening'

// 30 рядів по 40 місць; що далі ряд, то дешевше місце.
export function makeSeats(): Seat[] {
  return Array.from({ length: 1200 }, (_, i) => ({
    id: i,
    row: Math.floor(i / 40) + 1,
    place: (i % 40) + 1,
    price: 250 - Math.floor(i / 40) * 5,
  }))
}

// Повертає новий Set, де id додано, якщо його не було, або прибрано, якщо він був.
export function toggle(prev: ReadonlySet<number>, id: number): ReadonlySet<number> {
  const next = new Set(prev)
  if (next.has(id)) next.delete(id)
  else next.add(id)
  return next
}

// Прогноз виторгу: 400 проходів по 1200 місцях, тобто 480 000 кроків циклу.
export function forecast(seats: Seat[], tariff: Tariff): number {
  const share = tariff === 'day' ? 0.55 : 0.8
  let sum = 0
  for (let round = 0; round < 400; round++) {
    for (const seat of seats) sum += (seat.price * share * ((round % 7) + 1)) % 13.7
  }
  return Math.round(sum / 400)
}

// Сума за обрані місця: один прохід масиву.
export function totalOf(seats: Seat[], picked: ReadonlySet<number>): number {
  let sum = 0
  for (const seat of seats) if (picked.has(seat.id)) sum += seat.price
  return sum
}
```

Файл `spa/src/lab/f2-d04/hall/parts.tsx`:

```tsx
import type { Seat } from './seats'
import { useRenderCount } from './count'

export type SeatCellProps = { seat: Seat; picked: boolean; onPick: (id: number) => void }

export function SeatCell({ seat, picked, onPick }: SeatCellProps) {
  useRenderCount('SeatCell')
  return (
    <button
      type="button"
      className={picked ? 'seat picked' : 'seat'}
      title={`Ряд ${seat.row}, місце ${seat.place}, ${seat.price} грн`}
      onClick={() => onPick(seat.id)}
    >
      {seat.place}
    </button>
  )
}

// Та сама клітинка, але ознака «обрано» приходить в об'єкті look.
export function LookCell({ seat, look, onPick }: { seat: Seat; look: { picked: boolean }; onPick: (id: number) => void }) {
  useRenderCount('SeatCell')
  return (
    <button
      type="button"
      className={look.picked ? 'seat picked' : 'seat'}
      title={`Ряд ${seat.row}, місце ${seat.place}, ${seat.price} грн`}
      onClick={() => onPick(seat.id)}
    >
      {seat.place}
    </button>
  )
}

export function Legend() {
  useRenderCount('Legend')
  return <p className="legend">Сірі місця вільні, зелені обрані. Ціна залежить від ряду.</p>
}
```

Файл `spa/src/lab/f2-d04/hall/Plain.tsx`:

```tsx
import { useState } from 'react'
import { useRenderCount } from './count'
import { Legend, SeatCell } from './parts'
import { forecast, makeSeats, toggle, totalOf, type Tariff } from './seats'

export function HallScreen() {
  useRenderCount('HallScreen')
  const [seats] = useState(makeSeats) // 1200 об'єктів { id, row, place, price }
  const [picked, setPicked] = useState<ReadonlySet<number>>(() => new Set())
  const [tariff, setTariff] = useState<Tariff>('day')
  const [legend, setLegend] = useState(false)

  function pick(id: number) {
    setPicked((prev) => toggle(prev, id)) // toggle повертає новий Set із доданим чи прибраним id
  }

  console.time('forecast')
  const expected = forecast(seats, tariff) // прогноз виторгу: 480 000 кроків циклу
  console.timeEnd('forecast')

  console.time('total')
  const total = totalOf(seats, picked) // сума за обрані місця: один прохід масиву
  console.timeEnd('total')

  return (
    <main>
      <div className="bar">
        <button type="button" id="legend" onClick={() => setLegend((v) => !v)}>Легенда</button>
        <button type="button" id="tariff" onClick={() => setTariff((t) => (t === 'day' ? 'evening' : 'day'))}>
          Тариф: {tariff === 'day' ? 'денний' : 'вечірній'}
        </button>
        <p>Прогноз виторгу за сеанс: {expected} грн. Обрано місць: {picked.size}, сума {total} грн.</p>
      </div>
      {legend && <Legend />}
      <div className="hall">
        {seats.map((seat) => (
          <SeatCell key={seat.id} seat={seat} picked={picked.has(seat.id)} onPick={pick} />
        ))}
      </div>
    </main>
  )
}
```

Кнопка «Легенда» змінює один булевий стан, а на екрані з'являється один абзац. Скільки роботи React виконує після
одного клацання по ній? Щоб відповісти числом, спершу налаштуємо замір.

## Чим міряти: три числа

Головне правило фази забороняє оптимізувати без заміру. Нам потрібні три числа, і кожне має свій інструмент.

**Скільки компонентів React викликав.** Лекція «Пакетування оновлень» рахувала виклики рядком `console.log` у тілі
компонента. Для 1200 клітинок це 1200 рядків у консолі на кожне клацання, тому ми рахуємо власним хуком:

Файл `spa/src/lab/f2-d04/hall/count.ts`:

```ts
import { useEffect } from 'react'

export const renders: Record<string, number> = {}

export function useRenderCount(name: string): void {
  // Ефект без списку залежностей виконується після кожного коміту, у якому React викликав компонент.
  useEffect(() => {
    renders[name] = (renders[name] ?? 0) + 1
  })
}
```

Кожен компонент екрана викликає цей хук першим рядком, наприклад `useRenderCount('SeatCell')`. Якщо React пропустив
компонент, його ефект не виконується, і число не росте. Лічильник навмисно стоїть в ефекті, а не в тілі компонента.
Рядок на кшталт `renders.SeatCell += 1` у тілі компонента порушує чистоту, і далі ви побачите, що через такий рядок
компілятор відмовляється обробляти компонент. У збірках, де ми міряли час, цей хук замінено порожньою функцією, щоб
1200 ефектів не потрапили в результат. Заміну робить налаштування лабораторії, показане нижче, а порожня функція лежить
в окремому файлі:

Файл `spa/src/lab/f2-d04/hall/count-off.ts`:

```ts
// Цей файл підставляє налаштування лабораторії замість count.ts у збірках для заміру часу:
// та сама назва функції, але вона нічого не робить, тож 1200 ефектів не потрапляють у час рендеру.
export const renders: Record<string, number> = {}

export function useRenderCount(name: string): void {
  void name
}
```

**Скільки тривав рендер.** Це число `actualDuration`, яке `<Profiler>` передає у функцію `onRender` після кожного
коміту. Лекція «Профайлер» пояснила, що воно рахує лише виклики компонентів, без змін документа й малювання. У файлі
`main.tsx` нашого застосунку ці числа складаються в масив, а параметр адреси `?v=` обирає варіант екрана. Кожен варіант лежить у власному файлі теки `hall/`. У цій частині їх шість: `Plain.tsx`, який ви щойно побачили, і ще
п'ять, які відрізняються від нього кількома рядками. Лекція змінюватиме їх по одному, у розділах нижче. Сторінка ж
збирається лише тоді, коли є всі файли, які вона імпортує, тому спершу зробіть п'ять копій `Plain.tsx`. Цикл `for`
бере кожну назву зі списку й виконує `cp`, тобто копіювання файла:

```bash
cd ~/Projects/goal2learn/spa
for name in UseMemo MemoCell Manual Look Panel; do cp src/lab/f2-d04/hall/Plain.tsx src/lab/f2-d04/hall/$name.tsx; done
```

Тепер збережіть сам `main.tsx`. У частині 2 ви допишете в нього ще три екрани.

Файл `spa/src/lab/f2-d04/main.tsx`:

```tsx
import { Profiler, type ComponentType, type ProfilerOnRenderCallback } from 'react'
import { createRoot } from 'react-dom/client'
import { renders } from './hall/count'
import { HallScreen as Look } from './hall/Look'
import { HallScreen as Manual } from './hall/Manual'
import { HallScreen as MemoCell } from './hall/MemoCell'
import { HallScreen as Panel } from './hall/Panel'
import { HallScreen as Plain } from './hall/Plain'
import { HallScreen as UseMemo } from './hall/UseMemo'
import './hall.css'

const commits: { phase: string; actual: number; base: number; commit: number }[] = []

const onRender: ProfilerOnRenderCallback = (_id, phase, actual, base, _start, commit) => {
  commits.push({ phase, actual, base, commit }) // один запис на кожен коміт
}

const screens: Record<string, ComponentType> = {
  plain: Plain, usememo: UseMemo, memo: MemoCell, manual: Manual, look: Look, panel: Panel,
}
const Screen = screens[new URLSearchParams(location.search).get('v') ?? 'plain'] ?? Plain

Object.assign(window, { lab: { renders, commits } }) // звідси дані читає скрипт заміру

createRoot(document.getElementById('root')!).render(
  <Profiler id="hall" onRender={onRender}>
    <Screen />
  </Profiler>,
)
```

Файл `index.html` лише підключає `main.tsx`, а `hall.css` розкладає 1200 кнопок сіткою по 40 у рядку:

Файл `spa/src/lab/f2-d04/index.html`:

```html
<!doctype html>
<div id="root"></div>
<script type="module" src="./main.tsx"></script>
```

Файл `spa/src/lab/f2-d04/hall.css`:

```css
.hall { display: grid; grid-template-columns: repeat(40, 22px); gap: 2px; }
.seat { width: 22px; height: 22px; padding: 0; font-size: 9px; }
.seat.picked { background: #7c7; }
```

Поруч ми показуємо ще час від клацання до наступного кадру, виміряний так само наближено, як у лекції «Пакетування
оновлень». Код цього заміру стоїть у кінці розділу.

**Скільки коштує одне обчислення.** Для цього консоль браузера має пару функцій. `console.time('назва')` запускає
секундомір, а `console.timeEnd('назва')` зупиняє його й друкує час. Поставимо їх навколо двох обчислень:

Частина файла `spa/src/lab/f2-d04/hall/Plain.tsx`, окремо не запускається:

```tsx
  console.time('forecast')
  const expected = forecast(seats, tariff) // прогноз виторгу: 480 000 кроків циклу
  console.timeEnd('forecast')

  console.time('total')
  const total = totalOf(seats, picked) // сума за обрані місця: один прохід масиву
  console.timeEnd('total')
```

Одне клацання по кнопці «Легенда» на збірці для профілювання з уповільненням у чотири рази надрукувало:

```text
forecast: 13.14111328125 ms
total: 0.01513671875 ms
```

Розділ «How to tell if a calculation is expensive?» довідника `useMemo` дає орієнтир: якщо за одну дію на обчислення
набігає помітний час, наприклад 1 мс чи більше, його, можливо, варто мемоізувати. Той самий розділ радить міряти на
продакшн-збірці й з уповільненням процесора, бо ваш комп'ютер швидший за комп'ютер користувача.

### Скрипт, який клацає й рахує медіани

Одне клацання дає одне число, а сусідні клацання розходяться на кілька мілісекунд. Тому клацав скрипт на Node: він
підключається до запущеного Chrome, відкриває зібрану сторінку й керує нею через протокол інструментів розробника.
Скрипт складається з двох файлів. Файл `cdp.mjs` уміє підключитися до Chrome, відкрити адресу, задати уповільнення й
клацнути. Функція `s` у ньому надсилає браузеру команду протоколу, а `ev` виконує вираз на сторінці й повертає
результат:

Файл `spa/src/lab/f2-d04/cdp.mjs`:

```js
// Мінімальний клієнт протоколу інструментів розробника для скриптів цієї лабораторії.
// Chrome треба запустити заздалегідь, наприклад: google-chrome --headless=new --remote-debugging-port=9222
export async function connect(base) {
  const port = process.env.CDP_PORT ?? '9222'
  const target = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json()
  const ws = new WebSocket(target.webSocketDebuggerUrl)
  await new Promise((r) => ws.addEventListener('open', r, { once: true }))
  let id = 0
  const pending = new Map()
  const listeners = []
  ws.addEventListener('message', (e) => {
    const msg = JSON.parse(e.data)
    if (msg.id) pending.get(msg.id)?.(msg.result)
    else listeners.forEach((f) => f(msg))
  })
  // s надсилає браузеру команду протоколу, а ev виконує вираз на сторінці й повертає результат.
  const s = (method, params = {}) => new Promise((r) => { pending.set(++id, r); ws.send(JSON.stringify({ id, method, params })) })
  const ev = async (expression) => (await s('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result.value
  await s('Runtime.enable')

  // Уповільнення процесора: 1 означає звичайну швидкість, 4 означає «учетверо повільніше».
  const throttle = (rate) => s('Emulation.setCPUThrottlingRate', { rate })

  const open = async (query) => {
    await s('Page.navigate', { url: base + query })
    await ev(`new Promise((r) => { const wait = () => (window.lab ? setTimeout(r, 300) : setTimeout(wait, 50)); wait() })`)
  }

  const click = async (selector) => {
    const box = await ev(`(() => { const r = document.querySelector(${JSON.stringify(selector)}).getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 } })()`)
    // Справжнє натискання й відпускання лівої кнопки миші в цій точці.
    await s('Input.dispatchMouseEvent', { type: 'mousePressed', x: box.x, y: box.y, button: 'left', clickCount: 1 })
    await s('Input.dispatchMouseEvent', { type: 'mouseReleased', x: box.x, y: box.y, button: 'left', clickCount: 1 })
    // Чекаємо наступного кадру й ще 60 мс, щоб коміт і ефекти встигли завершитися.
    await ev(`new Promise(r => requestAnimationFrame(() => setTimeout(r, 60)))`)
  }

  const close = async () => {
    ws.close()
    await fetch(`http://127.0.0.1:${port}/json/close/${target.id}`)
  }
  return { s, ev, throttle, open, click, close, on: (f) => listeners.push(f) }
}
```

Файл `measure.mjs` робить сам замір. Одна серія вмикає уповільнення, відкриває варіант екрана, робить чотири
прогрівальні клацання й п'ятнадцять записаних. Перед кожним клацанням масиви на сторінці очищуються. Час до кадру
міряє слухач на сторінці: він запам'ятовує момент клацання, а повідомлення `MessageChannel` приходить одразу після
найближчого кадру. Наприкінці скрипт друкує один рядок JSON із медіанами:

Файл `spa/src/lab/f2-d04/measure.mjs`:

```js
// Скрипт заміру: клацає справжньою мишею й рахує медіани трьох чисел.
// Виклик: node measure.mjs АДРЕСА ВАРІАНТ СЕЛЕКТОР УПОВІЛЬНЕННЯ [СЕРІЙ]
//   наприклад: node src/lab/f2-d04/measure.mjs http://localhost:4173/ plain '#legend' 4 3
import { connect } from './cdp.mjs'

const [base, variant, selector, rate = '1', seriesCount = '3'] = process.argv.slice(2)
const page = await connect(base)

const times = [] // числа з рядків console.timeEnd, які браузер надсилає подією Runtime.consoleAPICalled
page.on((msg) => {
  if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'timeEnd') {
    const m = msg.params.args.map((a) => a.value).join(' ').match(/^forecast: ([\d.]+) ms/)
    if (m) times.push(Number(m[1]))
  }
})

// Час до кадру: слухач на сторінці запам'ятовує момент клацання, а повідомлення MessageChannel
// приходить одразу після найближчого кадру.
const listenFrames = () => page.ev(`window.__frames = []; document.addEventListener('click', () => {
  const t0 = performance.now()
  requestAnimationFrame(() => {
    const ch = new MessageChannel()
    ch.port1.onmessage = () => window.__frames.push(performance.now() - t0)
    ch.port2.postMessage(0)
  })
}, true)`)

const median = (xs) => { const a = [...xs].sort((x, y) => x - y); const m = a.length >> 1; return a.length % 2 ? a[m] : (a[m - 1] + a[m]) / 2 }

const rows = []
const mounts = []
async function series({ clicks = 15, warm = 4 }) {
  await page.throttle(Number(rate))
  await page.open(`?v=${variant}`)
  await listenFrames()
  // перший коміт із phase 'mount' дає час першого показу
  mounts.push(await page.ev(`window.lab.commits.find((c) => c.phase === 'mount')?.actual ?? null`))
  for (let i = 0; i < warm + clicks; i++) {
    await page.ev(`window.lab.commits.length = 0; for (const k in window.lab.renders) delete window.lab.renders[k]; window.__frames.length = 0`)
    times.length = 0
    await page.click(selector)
    const data = await page.ev(`({ commits: window.lab.commits, renders: { ...window.lab.renders }, frames: window.__frames })`)
    if (i >= warm) rows.push({
      actual: data.commits.reduce((a, c) => a + c.actual, 0), // сума actualDuration за коміти клацання
      seatCell: data.renders.SeatCell ?? 0, hallScreen: data.renders.HallScreen ?? 0, frame: data.frames[0], forecast: times[0],
    })
  }
}

for (let k = 0; k < Number(seriesCount); k++) await series({})
const pick = (key) => rows.map((r) => r[key]).filter((x) => x != null)
console.log(JSON.stringify({
  variant, selector, rate: Number(rate), clicks: rows.length,
  SeatCell: median(pick('seatCell')),
  HallScreen: median(pick('hallScreen')),
  actual: +median(pick('actual')).toFixed(1),
  frame: +median(pick('frame')).toFixed(1),
  forecast: pick('forecast').length ? +median(pick('forecast')).toFixed(3) : null,
  mount: +median(mounts.filter((x) => x != null)).toFixed(1),
}))
await page.close()
```

Кожну комбінацію варіанта, дії й уповільнення скрипт проганяв трьома серіями й брав медіану всіх 45 клацань.
Лічильник рендерів вмикається під час збірки: у налаштуваннях лабораторії за нього відповідає змінна середовища
`COUNT`. У частині 2 сюди додасться ще перемикач компілятора. Рядок `/// <reference types="node" />` на початку файла
каже TypeScript, що тут доступні `process` і модулі Node:

Файл `spa/src/lab/f2-d04/lab.config.ts`:

```ts
/// <reference types="node" />
import react from '@vitejs/plugin-react'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vitest/config'

const withCount = process.env.COUNT === '1' // лічильник рендерів; без нього хук стає порожнім
const countOff = fileURLToPath(new URL('./hall/count-off.ts', import.meta.url))

export default defineConfig(({ mode }) => ({
  plugins: [react()],
  resolve: {
    alias: [
      ...(mode === 'profile' ? [{ find: 'react-dom/client', replacement: 'react-dom/profiling' }] : []),
      // Без COUNT імпорт './count' веде на файл, де useRenderCount нічого не робить.
      ...(withCount ? [] : [{ find: /^\.\/(hall\/)?count$/, replacement: countOff }]),
    ],
  },
  build: mode === 'profile' ? { rolldownOptions: { output: { keepNames: true } } } : {},
  test: {
    environment: 'jsdom',
    setupFiles: './src/setupTests.ts',
  },
}))
```

Кількість рендерів ми рахували у збірці з `COUNT=1` однією серією, а час у збірці без лічильника трьома серіями. Дві
збірки цієї частини дають такі команди, з теки `spa`. Параметр `--outDir` задає теку збірки відносно теки сторінки,
тому обидві теки опиняються всередині `spa/src/lab/f2-d04/`:

```bash
COUNT=1 npx vite build src/lab/f2-d04 --config src/lab/f2-d04/lab.config.ts --mode profile --outDir dist-p-count
npx vite build src/lab/f2-d04 --config src/lab/f2-d04/lab.config.ts --mode profile --outDir dist-p
```

Кожну збірку віддає своя команда перегляду, наприклад для `dist-p` на порту 5202:

```bash
npx vite preview src/lab/f2-d04 --config src/lab/f2-d04/lab.config.ts --outDir dist-p --port 5202
```

Ця команда не завершується, поки віддає сторінку, тому скрипт запускайте в іншому терміналі, а зупиняє її `Ctrl+C`.
Для другої збірки замініть у ній `dist-p` на `dist-p-count`, а порт на 5201. Vite версії 8.4 не дає запустити два
перегляди з тими самими налаштуваннями: друга команда друкує `Found another Vite preview process for this project` і
завершується. Тоді зупиніть перший перегляд або допишіть до другої команди `--bypass-lock`, як радить саме
повідомлення.

Тоді один рядок таблиці дає така команда, коли Chrome уже запущено:

```bash
node src/lab/f2-d04/measure.mjs http://localhost:5202/ plain '#legend' 4 3
```

Її аргументи такі: адреса збірки, варіант коду, кнопка, уповільнення процесора й кількість серій. Скрипт друкує один
рядок JSON. Поле `actual` в ньому є `actualDuration`, `frame` часом до кадру, `forecast` часом прогнозу з
`console.time`, а `mount` часом першого показу, усе в мілісекундах. Поля `SeatCell` і `HallScreen` кажуть, скільки
разів викликано ці компоненти за одне клацання. У збірці `dist-p` вони дорівнюють нулю, бо хук-лічильник там порожній,
тому кількість викликів беріть зі збірки `dist-p-count`, а час зі збірки `dist-p`. Коли зміните файл варіанта,
повторіть обидві команди збірки, інакше сторінка покаже старий код.

Усі таблиці лекції, де стоять кількість викликів, `actualDuration`, час до кадру чи час першого показу, отримано цим
скриптом. Далі лекція називає лише варіант коду й дію.

### Перший замір

Ось медіани `console.time` для двох обчислень:

| Обчислення | Що воно робить | Без уповільнення, мс | З уповільненням у 4 рази, мс |
|------------|----------------|----------------------|------------------------------|
| `forecast` | 480 000 кроків циклу | 3.1 | 14.2 |
| `totalOf` | один прохід 1200 місць | 0.019 | 0.019 |

Прогноз перевищує поріг у чотирнадцять разів, а сума менша за нього в п'ятдесят разів. Отже, прогноз є кандидатом на
мемоізацію, а сума ні. Зверніть увагу, що коротке обчислення під уповільненням майже не змінилося. Чому так, ми не
з'ясовували, але висновок практичний: уповільнення не перетворює дешеве обчислення на дороге.

Тепер сама скарга. Скрипт клацав по кнопці «Легенда» в коді з початку лекції, на уповільненому в чотири рази
процесорі:

| Що міряли | Значення |
|-----------|----------|
| викликів `SeatCell` | 1200 |
| `actualDuration`, тобто час рендеру цього коміту | 18.6 мс |
| час від клацання до моменту одразу після наступного кадру | 48.8 мс |

Заради одного абзацу React викликав усі 1200 клітинок і ще раз порахував прогноз. Щоб це виправити, треба спершу
зрозуміти, чому він так робить.

## Чому React викликає всі 1200 клітинок

Стан `legend` живе в `HallScreen`, тому після `setLegend` React викликає `HallScreen`. Ця функція виконується вся, від
першого рядка до останнього. Вона знову викликає `forecast`, знову створює функцію `pick` і знову проходить
`seats.map`, який створює 1200 нових елементів `<SeatCell ... />`.

Далі діє правило, яке довідник `useCallback` записує одним реченням: коли компонент рендериться, React за
замовчуванням рендерить рекурсивно всі його дочірні компоненти. React не перевіряє, чи змінилися їхні пропси. Він
отримав нові елементи й викликає функцію кожного з них.

Чому React не бачить, що елементи однакові? Відповідь дає блок «Memoizing individual JSX nodes» довідника `useMemo`.
Елемент `<SeatCell ... />` є звичайним об'єктом, у якому записано компонент і його пропси. Кожен виклик `HallScreen`
створює ці об'єкти заново, і React не знає, чи вміст нового об'єкта той самий, що в минулого.

Причина такого замовчування проста. Перевірка теж коштує роботи, а більшість компонентів рендеряться швидко. Тому
React обирає найпростіший шлях і дає вам інструменти, щоб позначити місця, де перевірка окупиться.

Лекція «Рендер, коміт і знімок стану» пояснила, що рендер не означає зміни документа. Тут це видно добре: React
викликав 1200 функцій, порівняв 1200 результатів із попередніми й не змінив у документі жодної кнопки. Змінився лише
абзац легенди. Отже, 18.6 мс пішли на роботу, результат якої React відкинув.

## `useMemo`: не рахувати вдруге те саме

Лекція «Коли ефект не потрібен» уже показала цей хук. Він приймає функцію обчислення й список залежностей. Під час
першого рендеру React викликає функцію й зберігає результат разом зі списком. Під час наступних рендерів React
порівнює кожну залежність із збереженою через `Object.is`. Якщо всі збіглися, він повертає збережений результат і
функцію не викликає. Варіант екрана з цим хуком лежить у файлі `UseMemo.tsx`. Відкрийте цю копію `Plain.tsx`,
допишіть `useMemo` до імпорту з `react` і замініть рядок `const expected = …` на такий:

Частина файла `spa/src/lab/f2-d04/hall/UseMemo.tsx`, окремо не запускається:

```tsx
  const expected = useMemo(() => forecast(seats, tariff), [seats, tariff])
```

Масив `seats` і рядок `tariff` не змінюються, коли людина натискає «Легенду», тому прогноз береться зі сховища. Те
саме клацання тепер друкує:

```text
forecast: 0.005859375 ms
total: 0.01904296875 ms
```

Секундомір стоїть навколо виклику `useMemo`, тому рядок `forecast` показує ціну самого порівняння залежностей: кілька
мікросекунд замість чотирнадцяти мілісекунд. Час рендеру цього клацання впав із 18.6 мс до 6.3 мс. Клітинок React і далі
викликає 1200, бо `useMemo` стосується лише обчислення.

Три речі хук не робить.

- Він не допомагає, коли залежність змінилася. Клацання по кнопці тарифу чесно перераховує прогноз, і рендер займає
  19.3 мс.
- Він не пришвидшує перший показ, бо тоді обчислення однаково виконується. Без уповільнення перший показ екрана
  зайняв у нас 17.8 мс без мемоізації й 14.4 мс з усією ручною мемоізацією, а окремі відкриття сторінки розходилися
  від 13.1 до 24.9 мс. Отже, різниці, якій можна вірити, немає.
- Він не окупається на дешевому обчисленні. Якби ми загорнули `totalOf`, то заощадили б 0.02 мс і додали б рядок
  коду, список залежностей і ще одне місце для помилки.

## `memo`: пропустити компонент, якщо пропси ті самі

Лишилося 1200 викликів `SeatCell`. Функція `memo` з пакета `react` обгортає компонент і повертає новий компонент, який
поводиться так само, але має перевірку на вході. Варіант `MemoCell.tsx` бере `useMemo` з попереднього кроку й
обгортає клітинку один раз, на рівні модуля. Скопіюйте `UseMemo.tsx` у `MemoCell.tsx`, допишіть `memo` до імпорту з
`react`, поставте показаний тут рядок над функцією `HallScreen`, а в розмітці замініть `<SeatCell` на `<SeatCellMemo`:

Частина файла `spa/src/lab/f2-d04/hall/MemoCell.tsx`, окремо не запускається:

```tsx
// memo повертає новий компонент, який спершу порівнює пропси.
const SeatCellMemo = memo(SeatCell)
```

Коли батько рендериться, React бере старі й нові пропси обгорнутого компонента й порівнює їх. Алгоритм ми прочитали в
пакеті `react-dom` версії 19.3.1, у функції `shallowEqual`. Він перевіряє, що кількість пропсів та сама, а потім
порівнює кожен пропс зі старим значенням через `Object.is`. Довідник `memo` називає таке порівняння поверхневим:
React не заглядає всередину об'єктів. Якщо всі пропси збіглися, а власний стан компонента й контекст, який він читає,
не змінилися, React не викликає його функцію.

Запускаємо замір після обгортання й бачимо, що нічого не змінилося:

| Варіант | Викликів `SeatCell` на клацання «Легенди» | `actualDuration`, мс |
|---------|-------------------------------------------|----------------------|
| `useMemo` на прогнозі, клітинка без `memo` | 1200 | 6.3 |
| `useMemo` на прогнозі, клітинка в `memo` | 1200 | 6.3 |

Різниці немає зовсім. Це пастка з картки дня, показана числами:
обгортка `memo` є, а користі від неї немає.

Причина лежить у пропсі `onPick`. Функція `pick` оголошена в тілі `HallScreen`, тому кожен рендер створює нову
функцію. Лекція «Значення й посилання» пояснила, що дві функції з однаковим текстом є різними значеннями, і
`Object.is(стара, нова)` дає `false`. Пропси `seat` і `picked` ті самі, але одного нового пропса досить, щоб
порівняння щоразу відповідало «змінилося».

Скільки коштує саме марне порівняння? Ми переписали функцію `shallowEqual` з `react-dom` у файл `shallow-bench.mjs`
і запустили її в Node на 1200 парах об'єктів із тими самими трьома пропсами. Порівняння повторено 300 разів, а скрипт
друкує медіану:

Файл `spa/src/lab/f2-d04/shallow-bench.mjs`:

```js
// Функцію shallowEqual переписано з пакета react-dom версії 19.3.1 майже без змін.
function shallowEqual(objA, objB) {
  if (Object.is(objA, objB)) return true
  if (typeof objA !== 'object' || objA === null || typeof objB !== 'object' || objB === null) return false
  const keysA = Object.keys(objA)
  const keysB = Object.keys(objB)
  if (keysA.length !== keysB.length) return false
  for (const key of keysA) {
    if (!Object.prototype.hasOwnProperty.call(objB, key) || !Object.is(objA[key], objB[key])) return false
  }
  return true
}

const median = (xs) => [...xs].sort((a, b) => a - b)[xs.length >> 1]
const times = { equal: [], different: [] }

const seats = Array.from({ length: 1200 }, (_, i) => ({ id: i }))
const onPick = () => {}
const make = (fn) => seats.map((seat) => ({ seat, picked: false, onPick: fn }))
for (let run = 0; run < 300; run++) {
  const prev = make(onPick)
  const same = make(onPick) // нові об'єкти пропсів, але кожен пропс той самий
  const other = make(() => {}) // пропс onPick щоразу нова функція
  let t = performance.now()
  for (let i = 0; i < 1200; i++) shallowEqual(prev[i], same[i])
  times.equal.push(performance.now() - t)
  t = performance.now()
  for (let i = 0; i < 1200; i++) shallowEqual(prev[i], other[i])
  times.different.push(performance.now() - t)
}
console.log('1200 порівнянь, усі пропси ті самі, медіана, мс:', median(times.equal).toFixed(3))
console.log('1200 порівнянь, функція щоразу нова, медіана, мс:', median(times.different).toFixed(3))
```

Запуск, з теки `spa`: `node src/lab/f2-d04/shallow-bench.mjs`.

```text
1200 порівнянь, усі пропси ті самі, медіана, мс: 0.149
1200 порівнянь, функція щоразу нова, медіана, мс: 0.143
```

Обидва випадки коштують однаково, близько 0.15 мс, бо в обох порівняння проходить три пропси. На нашому екрані цю ціну
не видно за розкидом. Отже, чесний висновок такий: `memo` з несталим пропсом
не сповільнила екран помітно, але й не дала нічого, крім хибного відчуття, що оптимізацію зроблено.

## `useCallback`: та сама функція між рендерами

Хук `useCallback` приймає функцію й список залежностей і повертає ту саму функцію, поки залежності не змінилися.
Варіант `Manual.tsx` має всі три інструменти: `useMemo`, `memo` і цей хук. Скопіюйте `MemoCell.tsx` у `Manual.tsx`,
допишіть `useCallback` до імпорту з `react` і замініть функцію `pick` на таку:

Частина файла `spa/src/lab/f2-d04/hall/Manual.tsx`, окремо не запускається:

```tsx
  const pick = useCallback((id: number) => {
    setPicked((prev) => toggle(prev, id))
  }, [])
```

Список залежностей порожній, бо функція не читає нічого з рендеру. Це заслуга оновлювача `(prev) => toggle(prev, id)`:
якби ми написали `setPicked(toggle(picked, id))`, у списку мав би стояти `picked`, і функція змінювалася б після
кожного вибору місця. Функцію `setPicked` у список не вносять, бо React гарантує, що вона та сама в усіх рендерах.

Довідник `useCallback` пояснює хук через уже знайомий: запис `useCallback(fn, deps)` працює як
`useMemo(() => fn, deps)`. Хук `useCallback` запам'ятовує саму функцію, а `useMemo` запам'ятовує результат її виклику.
Довідник також застерігає від хибного очікування: стрілкова функція в коді вище створюється в кожному рендері, а React
просто повертає вам попередню. Отже, сам собою хук нічого не пришвидшує. Довідник називає два випадки, коли він
корисний: функцію передають пропсом компонентові, обгорнутому в `memo`, або вона стоїть у списку залежностей іншого
хука, наприклад `useEffect`. В інших випадках користі від нього немає.

Тепер усі три пропси клітинки сталі, і `memo` починає працювати:

| Дія | Викликів `SeatCell` | `actualDuration`, мс | До кадру, мс |
|-----|---------------------|----------------------|--------------|
| клацання «Легенди» | 0 | 2.3 | 31.0 |
| вибір одного місця | 1 | 2.3 | 22.5 |
| зміна тарифу | 0 | 16.2 | 31.1 |

Вибір місця викликає рівно одну клітинку, у якої пропс `picked` змінився з `false` на `true`. Зміна тарифу коштує
16.2 мс, бо прогноз справді треба перерахувати, і це потрібна робота.

Рядок «Легенди» показує ще одну межу. Клітинок викликано нуль, а рендер займає 2.3 мс. Ця робота належить батькові:
`HallScreen` щоразу створює 1200 елементів, а React для кожного порівнює пропси. `memo` на дитині не робить дешевшим
батька.

### Одного «завжди нового» пропса досить

Картка називає ще одну причину тієї самої пастки, об'єкт. Замінимо булевий пропс `picked` на об'єкт, створений
просто в розмітці. Варіант `Look.tsx` бере клітинку `LookCell` з файла `parts.tsx`, обгорнуту в `memo`. Скопіюйте
`Manual.tsx` у `Look.tsx`, в імпорті з `./parts` замініть `SeatCell` на `LookCell`, рядок із `memo` на
`const LookCellMemo = memo(LookCell)`, а рядок клітинки в `map` на такий:

Частина файла `spa/src/lab/f2-d04/hall/Look.tsx`, окремо не запускається:

```tsx
          <LookCellMemo key={seat.id} seat={seat} look={{ picked: picked.has(seat.id) }} onPick={pick} />
```

Запис `{{ ... }}` створює новий об'єкт для кожної клітинки в кожному рендері. Усе інше лишилося на місці: `memo`,
`useCallback`, `useMemo`. Результат такий:

| Варіант | «Легенда»: клітинок, мс | Вибір місця: клітинок, мс |
|---------|-------------------------|---------------------------|
| булевий пропс `picked` | 0, 2.3 | 1, 2.3 |
| об'єкт у пропсі `look` | 1200, 6.9 | 1200, 7.6 |

Дві пари фігурних дужок повернули всі 1200 викликів. Довідник `memo` радить два виходи: передавати окремі прості
значення, як було спочатку, або зробити об'єкт сталим через `useMemo`. У списку спосіб із `useMemo` не підходить, бо
хук не можна викликати в `map`.

### Що дав кожен крок

| Код | «Легенда»: клітинок, мс | Вибір місця: клітинок, мс | Тариф: клітинок, мс |
|-----|-------------------------|---------------------------|---------------------|
| без мемоізації | 1200, 18.6 | 1200, 20.6 | 1200, 19.4 |
| `useMemo` на прогнозі | 1200, 6.3 | 1200, 5.8 | 1200, 19.3 |
| ще `memo` на клітинці | 1200, 6.3 | 1200, 6.8 | 1200, 22.0 |
| ще `useCallback` на `pick` | 0, 2.3 | 1, 2.3 | 0, 16.2 |

Найбільше дав `useMemo`: 12 мс із 19. Пара `memo` і `useCallback` дала ще близько 4 мс, а кожен із цих двох
інструментів окремо не дав нічого. Як і в лекції «Профайлер», найдорожчим виявилося не те, що впадає в око: 1200
кнопок коштували менше за один цикл.

## Спершу спробуйте обійтися без мемоізації

Довідник `memo` в блоці «Should you add memo everywhere?» радить кілька принципів, які роблять мемоізацію зайвою. Один
із них каже тримати стан якомога нижче в дереві. Стан `legend` потрібен лише кнопці й абзацу, тому перенесемо його до
них:

Частина файла `spa/src/lab/f2-d04/hall/Panel.tsx`, окремо не запускається:

```tsx
function LegendPanel() {
  const [legend, setLegend] = useState(false)
  return (
    <>
      <button type="button" id="legend" onClick={() => setLegend((v) => !v)}>Легенда</button>
      {legend && <Legend />}
    </>
  )
}
```

Цей варіант лежить у файлі `Panel.tsx`, який досі є копією `Plain.tsx`. Поставте в ньому функцію `LegendPanel` над
`HallScreen`. З `HallScreen` приберіть рядок зі станом `legend` і рядок `{legend && <Legend />}`, а замість кнопки
«Легенда» напишіть `<LegendPanel />`. Тепер `HallScreen` про легенду нічого не знає. У цьому варіанті немає ні `memo`,
ні `useMemo`, ні `useCallback`:

| Варіант | Викликів `HallScreen` | Викликів `SeatCell` | `actualDuration`, мс | До кадру, мс |
|---------|-----------------------|---------------------|----------------------|--------------|
| стан у `HallScreen`, без мемоізації | 1 | 1200 | 18.6 | 48.8 |
| стан у `HallScreen`, уся ручна мемоізація | 1 | 0 | 2.3 | 31.0 |
| стан у `LegendPanel`, без мемоізації | 0 | 0 | 0.2 | 32.2 |

За часом рендеру найкращий результат дав варіант без жодного хука мемоізації, бо `HallScreen` узагалі не
рендериться. Час до кадру в ньому майже такий самий, як із ручною мемоізацією, бо решту кадру займає робота браузера. Правило звідси
таке: спершу спитайте, чи стан лежить там, де він потрібен. Мемоізація потрібна тоді, коли стан справді спільний. У
нашій залі таким є вибір місця: його читають і клітинки, і сума.

## Що винести з частини 1

- Оптимізують лише після заміру: скільки компонентів викликано, скільки тривав рендер і скільки коштує одне
  обчислення.
- Коли компонент рендериться, React за замовчуванням викликає всіх його дітей, не перевіряючи пропсів.
- `useMemo` повертає збережений результат, поки залежності ті самі. Він окупається на обчисленні від близько 1 мс і не
  пришвидшує перший показ.
- `memo` порівнює пропси поверхнево через `Object.is`, тому одна нова функція чи новий об'єкт у пропсі скасовують
  пропуск.
- `useCallback` повертає ту саму функцію між рендерами, і лише разом із ним `memo` на клітинці дає пропуск.
- Найкращий результат дав стан, опущений туди, де він потрібен, без жодного хука мемоізації.

## Зупинка після частини 1: перевірте себе

**1. Клітинку загорнули в `memo`, а викликів після «Легенди» досі 1200. Чому?**

<details><summary>Відповідь</summary>

Пропс `onPick` отримує функцію, оголошену в тілі батька, тому кожен рендер дає нову функцію, і поверхневе порівняння
щоразу бачить зміну. Допомагає `useCallback`.

</details>

**2. Обчислення займає 0,02 мс. Чи варто загортати його в `useMemo`?**

<details><summary>Відповідь</summary>

Ні. Це набагато менше за орієнтир близько 1 мс, тому хук лише додасть код і список залежностей.

</details>

**3. Чому варіант зі станом легенди в `LegendPanel` швидший за варіант із усією ручною мемоізацією?**

<details><summary>Відповідь</summary>

`HallScreen` узагалі не рендериться, тому не треба ні створювати 1200 елементів, ні порівнювати їхні пропси.

</details>

## Частина 2 з 3. React Compiler

Перша частина показала, що ручна мемоізація працює, але коштує коду, списків залежностей і уваги до кожної функції. Ця
частина показує React Compiler, який робить мемоізацію під час збірки, і порівнює його з ручною тим самим заміром.

Якщо ви запускаєте приклади, спершу підготуйте лабораторію: на це йде чотири кроки. Перший крок встановлює пакети
компілятора. Навіщо кожен із них, пояснює розділ «Як увімкнути компілятор у шаблоні Vite». Ті самі пакети потрібні
практиці, тому після дня вони лишаються у `spa/package.json`:

```bash
cd ~/Projects/goal2learn/spa
npm install -D babel-plugin-react-compiler @rolldown/plugin-babel
```

Другий крок додає перемикач компілятора у файл `lab.config.ts` з частини 1. Він читає змінну середовища `RC`:

Частини файла `spa/src/lab/f2-d04/lab.config.ts`, окремо не запускаються:

```ts
// замість рядка import react from '@vitejs/plugin-react'
import babel from '@rolldown/plugin-babel'
import react, { reactCompilerPreset } from '@vitejs/plugin-react'

// над рядком const withCount
const withCompiler = process.env.RC === '1' // компілятор

// замість рядка plugins: [react()],
  plugins: [react(), ...(withCompiler ? [babel({ presets: [reactCompilerPreset()] })] : [])],
```

Третій крок додає три нові екрани. Їхній код лекція показує й пояснює далі, а зараз його треба лише зберегти, бо
сторінка збирається тільки з усіма файлами разом. Файл `hall/JsxDemo.tsx` стоїть у розділі «Чому React пропускає
дочірні компоненти без `memo`». Файл `hall/Clock.tsx` стоїть у розділі «Порушення, яке компілятор не пропустив». Файл
`hall/Counted.tsx` є копією `Plain.tsx`, у якій змінено рядки, показані в розділі «Коли компілятор пропускає
компонент». Потім допишіть ці екрани в `main.tsx`:

Частини файла `spa/src/lab/f2-d04/main.tsx`, окремо не запускаються:

```tsx
// до імпортів
import { ClockScreen } from './hall/Clock'
import { HallScreen as Counted } from './hall/Counted'
import { JsxDemo } from './hall/JsxDemo'

// в об'єкт screens, після panel: Panel,
  counted: Counted, jsx: JsxDemo, clock: ClockScreen,
```

Четвертий крок збирає сторінку чотири рази: без компілятора і з ним, з лічильником рендерів і без нього. Дві перші
команди ви вже знаєте з частини 1, і повторити їх треба, бо `main.tsx` змінився:

```bash
COUNT=1 npx vite build src/lab/f2-d04 --config src/lab/f2-d04/lab.config.ts --mode profile --outDir dist-p-count
npx vite build src/lab/f2-d04 --config src/lab/f2-d04/lab.config.ts --mode profile --outDir dist-p
RC=1 COUNT=1 npx vite build src/lab/f2-d04 --config src/lab/f2-d04/lab.config.ts --mode profile --outDir dist-rc-count
RC=1 npx vite build src/lab/f2-d04 --config src/lab/f2-d04/lab.config.ts --mode profile --outDir dist-rc
```

## React Compiler: те саме робить збірка

Ручна мемоізація має три ціни. Код стає довшим, списки залежностей треба підтримувати, а одна забута функція тихо
скасовує всю роботу. React Compiler знімає ці три ціни. Це інструмент, який працює під час збірки: він читає кожен
компонент і хук і переписує його так, щоб значення запам'ятовувалися самі. Документація називає його стабільним і
перевіреним у продакшні.

### Що компілятор робить із компонентом

Візьмемо малий компонент без жодної мемоізації:

Файл `spa/src/lab/f2-d04/compile/Summary.tsx`:

```tsx
import { forecast, type Seat, type Tariff } from '../hall/seats'

type SummaryProps = { seats: Seat[]; tariff: Tariff; note: string }

export function Summary({ seats, tariff, note }: SummaryProps) {
  const expected = forecast(seats, tariff)
  return (
    <p>
      Прогноз виторгу: {expected} грн. {note}
    </p>
  )
}
```

Щоб побачити результат до перетворення JSX, ми запустили плагін компілятора окремо, через `@babel/core`. Файл
`compile.mjs` читає файл компонента й друкує оброблений код. Параметр `logger` компілятора збирає його повідомлення
про кожну функцію, і вони знадобляться в розділі про пропущені компоненти:

Файл `spa/src/lab/f2-d04/compile.mjs`:

```js
import { transformAsync } from '@babel/core'
import { readFileSync } from 'node:fs'

const file = process.argv[2]
const events = []
const out = await transformAsync(readFileSync(file, 'utf8'), {
  filename: file,
  babelrc: false,
  configFile: false,
  parserOpts: { plugins: ['typescript', 'jsx'] }, // JSX лишається JSX, щоб результат легко читався
  plugins: [['babel-plugin-react-compiler', { logger: { logEvent: (_name, e) => events.push(e) } }]],
})
console.log(out.code)
if (process.argv.includes('--events')) {
  for (const e of events) console.log('ПОДІЯ', e.kind, e.fnName ?? '', e.detail?.reason ?? '')
}
```

Команда `node src/lab/f2-d04/compile.mjs src/lab/f2-d04/compile/Summary.tsx` з теки `spa` надрукувала такий код:

```text
import { c as _c } from "react/compiler-runtime";
import { forecast, type Seat, type Tariff } from '../hall/seats';
type SummaryProps = {
  seats: Seat[];
  tariff: Tariff;
  note: string;
};
export function Summary(t0) {
  const $ = _c(6);
  const {
    seats,
    tariff,
    note
  } = t0;
  let t1;
  if ($[0] !== seats || $[1] !== tariff) {
    t1 = forecast(seats, tariff);
    $[0] = seats;
    $[1] = tariff;
    $[2] = t1;
  } else {
    t1 = $[2];
  }
  const expected = t1;
  let t2;
  if ($[3] !== expected || $[4] !== note) {
    t2 = <p>Прогноз виторгу: {expected} грн. {note}</p>;
    $[3] = expected;
    $[4] = note;
    $[5] = t2;
  } else {
    t2 = $[5];
  }
  return t2;
}
```

Прочитаймо цей код частинами.

- `_c(6)` просить у React сховище на шість комірок. Функція `c` лежить у модулі `react/compiler-runtime`, який входить
  у пакет `react` версії 19, і викликає внутрішній хук React. Сховище належить екземпляру компонента, так само як його
  стан, тому два `Summary` на екрані мають два окремі сховища.
- Умова з `seats` і `tariff` охороняє обчислення. Комірки 0 і 1 зберігають значення `seats` і `tariff` з минулого
  разу, а комірка 2 зберігає результат. Якщо обидва значення ті самі, `forecast` не викликається. Це той самий
  `useMemo`, тільки список залежностей компілятор склав сам.
- Умова з `expected` і `note` охороняє елемент. Якщо обидва значення ті самі, функція повертає той самий об'єкт
  елемента, що й минулого разу.
- Порівняння написано оператором `!==`, тобто об'єкти й функції порівнюються за посиланням, як і в `memo`.

### Чому React пропускає дочірні компоненти без `memo`

У цьому коді немає `memo`. Компілятор не обгортає компоненти, а зберігає елементи, і цього досить через правило,
описане в довіднику `useMemo`: якщо батько повертає той самий об'єкт елемента, що й минулого разу, React не рендерить
цей компонент. Довідник пояснює, чому це безпечно: створений елемент уже не змінюється, тому той самий об'єкт завжди
описує те саме. Перевіримо це правило окремим дослідом. Хук `useMemo` зберігає тут не число, а елемент:

Файл `spa/src/lab/f2-d04/hall/JsxDemo.tsx`:

```tsx
import { useMemo, useState } from 'react'
import { useRenderCount } from './count'

function StampKept() {
  useRenderCount('StampKept')
  return <p>Штамп, збережений у useMemo</p>
}

function StampFresh() {
  useRenderCount('StampFresh')
  return <p>Штамп, створений заново</p>
}

export function JsxDemo() {
  useRenderCount('JsxDemo')
  const [n, setN] = useState(0)
  const kept = useMemo(() => <StampKept />, []) // той самий об'єкт елемента в кожному рендері
  return (
    <main>
      <button type="button" id="plus" onClick={() => setN(n + 1)}>Натиснуто {n}</button>
      {kept}
      <StampFresh /> {/* новий об'єкт елемента в кожному рендері */}
    </main>
  )
}
```

Обидва компоненти рахують свої рендери хуком `useRenderCount`. Скрипт `demos.mjs` відкрив цей екран у збірках з
лічильником, без компілятора й із ним, тричі клацнув і надрукував лічильники. Цей скрипт робить ще два досліди, про
які йдеться нижче:

Файл `spa/src/lab/f2-d04/demos.mjs`:

```js
// Три досліди без замірів часу: елемент у useMemo, годинник у рендері й поле memoCache.
// Виклик: node demos.mjs АДРЕСА НАЗВА, наприклад: node src/lab/f2-d04/demos.mjs http://localhost:4173/ 'без компілятора'
import { connect } from './cdp.mjs'

const [base, label] = process.argv.slice(2)
const page = await connect(base)

// Елемент, збережений у useMemo, і елемент, створений заново (збірка з лічильником рендерів).
const show = (r) => `StampKept ${r.StampKept}, StampFresh ${r.StampFresh}, JsxDemo ${r.JsxDemo}`
await page.open('?v=jsx')
const before = JSON.parse(await page.ev(`JSON.stringify(window.lab.renders)`))
await page.click('#plus'); await page.click('#plus'); await page.click('#plus')
const after = JSON.parse(await page.ev(`JSON.stringify(window.lab.renders)`))
console.log(`${label}, після показу: ${show(before)}`)
console.log(`${label}, після трьох клацань: ${show(after)}`)

// Годинник у рендері.
await page.open('?v=clock')
const texts = [await page.ev(`document.querySelector('#clock').textContent`)]
for (let i = 0; i < 3; i++) {
  await page.ev(`new Promise(r => setTimeout(r, 300))`)
  await page.click('#plus')
  texts.push(await page.ev(`document.querySelector('#clock').textContent`))
}
console.log(`${label}: ${texts.join(' | ')}`)

// Чи має запис React про компонент поле memoCache, за яким розширення впізнає оброблений компонент.
for (const variant of ['plain', 'counted']) {
  await page.open(`?v=${variant}`)
  console.log(`${label} ${variant}`, await page.ev(`(() => {
    const fiberOf = (el) => el[Object.keys(el).find((k) => k.startsWith('__reactFiber$'))]
    const owner = (el) => {
      let f = fiberOf(el).return
      while (f && typeof f.type !== 'function' && !(f.type && f.type.$$typeof)) f = f.return // пропустити теги
      return f
    }
    const describe = (f) => ({ name: f.type.name ?? f.type.type.name, memoCache: f.updateQueue?.memoCache != null })
    const seat = describe(owner(document.querySelector('.seat')))
    const screen = describe(owner(document.querySelector('main')))
    return JSON.stringify({ seat, screen })
  })()`))
}
await page.close()
```

Скрипт отримує адресу збірки й підпис. Збірки з лічильником віддають дві команди перегляду, кожна у своєму терміналі.
Прапорець `--bypass-lock` дозволяє їм працювати водночас:

```bash
npx vite preview src/lab/f2-d04 --config src/lab/f2-d04/lab.config.ts --outDir dist-p-count --port 5201
npx vite preview src/lab/f2-d04 --config src/lab/f2-d04/lab.config.ts --outDir dist-rc-count --port 5203 --bypass-lock
```

Ще в одному терміналі скрипт запускають двічі, з теки `spa`:

```bash
node src/lab/f2-d04/demos.mjs http://localhost:5201/ 'без компілятора'
node src/lab/f2-d04/demos.mjs http://localhost:5203/ 'з компілятором'
```

Ось рядки про штампи:


```text
без компілятора, після показу: StampKept 1, StampFresh 1, JsxDemo 1
без компілятора, після трьох клацань: StampKept 1, StampFresh 4, JsxDemo 4
з компілятором, після показу: StampKept 1, StampFresh 1, JsxDemo 1
з компілятором, після трьох клацань: StampKept 1, StampFresh 1, JsxDemo 4
```

Без компілятора React пропустив `StampKept`, бо отримав той самий елемент, і тричі викликав `StampFresh`. З
компілятором він пропустив обидва, бо компілятор зберіг і елемент `<StampFresh />`. Практичний наслідок: компілятор
економить там, де батько може повернути той самий елемент. Де батько мусить створити елемент заново, дитину буде
викликано.

### Як увімкнути компілятор у шаблоні Vite

Плагін `@vitejs/plugin-react` шостої версії більше не має параметра `babel`, яким компілятор вмикали раніше, тому
приклади зі старих статей у вашому шаблоні не працюють. Сторінка «`Installation` (React Compiler)» описує чинний
спосіб. Ми виконали його в копії шаблону.

```bash
npm install -D babel-plugin-react-compiler @rolldown/plugin-babel
```

Цю команду ви вже виконали на початку частини 2, тому повторювати її не треба.

| Пакет | Версія в нашому запуску | Навіщо він |
|-------|-------------------------|------------|
| `babel-plugin-react-compiler` | 1.0.0 | сам компілятор у вигляді плагіна для Babel |
| `@rolldown/plugin-babel` | 0.3.2 | плагін Vite, який пропускає ваші файли через Babel |
| `@babel/core` | 7.29.13 | Babel, тобто програма, яка читає код і переписує його за правилами плагінів |

Пакет `@babel/core` ми не ставили: він уже лежав у `node_modules`, бо його привіз `eslint-plugin-react-hooks`. README
плагіна `@vitejs/plugin-react` радить ставити його явно. Пакет `react-compiler-runtime` потрібен лише для React 17 і
18, а з React 19 збірка працює без нього. Той самий README описує ще дослідний спосіб без Babel, через пакет
`oxc-transform-react`. Його ми не запускали.

Розділ про Vite на сторінці React називає лише `@rolldown/plugin-babel`, а компілятор ставить окремий розділ вище.
Якщо його пропустити, збірка зупиняється. Ми поставили спершу лише `@rolldown/plugin-babel`, дописали налаштування,
показані нижче, і зібрали проєкт:

```bash
npm install -D @rolldown/plugin-babel   # пакета babel-plugin-react-compiler ще немає
npx vite build
```

Шлях до проєкту в цьому виводі замінено трьома крапками:

```text
RolldownError: [BabelError] [BABEL] …/src/main.tsx: Cannot find package 'babel-plugin-react-compiler' imported from …/node_modules/@vitejs/plugin-react/dist/index.js (While processing: "base$0")
```

У файлі налаштувань додаються два імпорти й один запис у списку плагінів. Уривок показує, як це роблять у звичайному
проєкті. Свого `spa/vite.config.ts` сьогодні не змінюйте: компілятор у спільному файлі змінив би кількість викликів у
вправах інших днів. Ви вмикаєте його лише в налаштуваннях лабораторії, а в практиці в окремому файлі заміру:

Уривок, окремо не запускається:

```ts
// spa/vite.config.ts
import babel from '@rolldown/plugin-babel'
import react, { reactCompilerPreset } from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

export default defineConfig(({ mode }) => ({
  plugins: [react(), babel({ presets: [reactCompilerPreset()] })],
  // resolve, build і test лишаються такими, якими ви зробили їх у темі «Профайлер»
}))
```

Функція `reactCompilerPreset` повертає готовий набір налаштувань Babel із плагіном компілятора, а `babel(...)`
застосовує цей набір до ваших файлів. З таким файлом у нас пройшли `tsc -b`, `npm run build` і збірка для
профілювання. Налаштування лабораторії вище вмикає компілятор так само, лише за змінною `RC`. Компілятор діє всюди, де працює Vite: у `npm run dev`, у збірці й у тестах Vitest. Перевіримо це
тестом у jsdom, який показує екран і один раз клацає по «Легенді»:

Файл `spa/src/lab/f2-d04/hall.test.tsx`:

```tsx
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'
import { renders } from './hall/count'
import { HallScreen } from './hall/Plain'

test('клацання по кнопці «Легенда»', () => {
  render(<HallScreen />)
  const afterMount = renders.SeatCell // скільки разів викликано клітинки під час показу
  fireEvent.click(screen.getByText('Легенда'))
  console.log('SeatCell після показу:', afterMount, '| після клацання:', renders.SeatCell)
})
```

Тест бере налаштування лабораторії, тому `COUNT=1` вмикає лічильник, а `RC=1` компілятор. Ми запустили його двічі, з
теки `spa`:

```bash
COUNT=1 npx vitest run src/lab/f2-d04/hall.test.tsx --config src/lab/f2-d04/lab.config.ts --disable-console-intercept
RC=1 COUNT=1 npx vitest run src/lab/f2-d04/hall.test.tsx --config src/lab/f2-d04/lab.config.ts --disable-console-intercept
```

```text
forecast: 7.239ms
total: 0.126ms
forecast: 3.522ms
total: 0.073ms
SeatCell після показу: 1200 | після клацання: 2400
forecast: 11.686ms
total: 0.15ms
forecast: 0.006ms
total: 0.006ms
SeatCell після показу: 1200 | після клацання: 1200
```

Рядки `forecast` і `total` друкує `console.time` з екрана: перша пара в кожному запуску належить першому показу, друга
клацанню. З компілятором прогноз під час клацання не рахувався.

Без компілятора клацання додало ще 1200 викликів, а з компілятором жодного. Отже, тести бачать той самий оброблений
код, що й браузер.

**За чим видно, що компілятор спрацював.** Ми перевірили три ознаки, і жодна не потребує розширення браузера.

1. У режимі розробки відкрийте в браузері адресу файла компонента, наприклад `http://localhost:5173/src/App.tsx`. Ми
   запустили сервер розробки лабораторії з компілятором командою
   `RC=1 npx vite src/lab/f2-d04 --config src/lab/f2-d04/lab.config.ts --port 5199`, отримали файл екрана тією самою
   адресою й пошукали в ньому сліди компілятора:

   ```bash
   curl -s http://localhost:5199/hall/Plain.tsx | grep -n -o '_c([0-9]*)\|react_compiler-runtime\.js'
   ```

   ```text
   1:react_compiler-runtime.js
   11:_c(32)
   ```

   Імпорт сховища стоїть у першому рядку, а `HallScreen` просить сховище на 32 комірки. Той самий запит до файла
   `parts.tsx` знайшов `_c(9)`, `_c(9)` і `_c(2)`: по одному сховищу на `SeatCell`, `LookCell` і `Legend`. Та сама
   команда до сервера без компілятора не знайшла нічого.
2. У зібраному файлі порахуйте рядок `react.memo_cache_sentinel`. Сам React містить його один раз, а оброблений код
   додає його щоразу, коли зберігає значення без залежностей:

   ```bash
   grep -o 'react.memo_cache_sentinel' src/lab/f2-d04/dist-prod/assets/index-*.js | wc -l
   ```

   У нас ця команда надрукувала `1` для збірки без компілятора й `26` для збірки з ним. Самі збірки `dist-prod` і
   `dist-prod-rc` описує наступний пункт.
3. Продакшн-файл став більшим. Команди
   `npx vite build src/lab/f2-d04 --config src/lab/f2-d04/lab.config.ts --outDir dist-prod` і
   `RC=1 npx vite build src/lab/f2-d04 --config src/lab/f2-d04/lab.config.ts --outDir dist-prod-rc` надрукували для
   нашого застосунку з усіма варіантами екрана такі рядки:

   ```text
   src/lab/f2-d04/dist-prod/assets/index-fytJ79AY.js   228.24 kB │ gzip: 70.14 kB
   ✓ built in 188ms
   src/lab/f2-d04/dist-prod-rc/assets/index-C4P7XfA1.js   235.03 kB │ gzip: 71.68 kB
   ✓ built in 933ms
   ```

   З компілятором файл більший на 6.8 кБ, а після gzip на 1.5 кБ, і збірка триває вп'ятеро довше.

Ще одну ознаку називає документація: компоненти, які обробив компілятор, мають у вікні розширення React Developer
Tools позначку «Memo ✨», і дивитися її радять у режимі розробки. Вікна розширення ми не відкривали, тому цієї
позначки не бачили. Натомість ми прочитали вихідний код пакета `react-devtools-core` версії 8.0.0, окремого варіанта
тих самих інструментів. Він вважає компонент обробленим, якщо внутрішній запис React про цей компонент має поле
`updateQueue.memoCache`. Це поле прочитав скрипт `demos.mjs` на зібраній сторінці. Внутрішній запис React про елемент документа
лежить у властивості з назвою на `__reactFiber$`, а від нього скрипт іде вгору до найближчого компонента:

Частина файла `spa/src/lab/f2-d04/demos.mjs`, окремо не запускається:

```js
    const fiberOf = (el) => el[Object.keys(el).find((k) => k.startsWith('__reactFiber$'))]
    const owner = (el) => {
      let f = fiberOf(el).return
      while (f && typeof f.type !== 'function' && !(f.type && f.type.$$typeof)) f = f.return // пропустити теги
      return f
    }
    const describe = (f) => ({ name: f.type.name ?? f.type.type.name, memoCache: f.updateQueue?.memoCache != null })
    const seat = describe(owner(document.querySelector('.seat')))
    const screen = describe(owner(document.querySelector('main')))
    return JSON.stringify({ seat, screen })
```

Тут потрібні збірки без лічильника, `dist-p` і `dist-rc`, бо в збірці з лічильником хук `useRenderCount` теж
оброблено компілятором, і він сам дає компоненту поле `memoCache`. Їх віддають ті самі команди перегляду з теками
`dist-p` і `dist-rc` на портах 5202 і 5204, а скрипт ми запускали з підписами `dist-p` і `dist-rc`:

```text
dist-p plain {"seat":{"name":"SeatCell","memoCache":false},"screen":{"name":"HallScreen","memoCache":false}}
dist-p counted {"seat":{"name":"SeatCell","memoCache":false},"screen":{"name":"HallScreen","memoCache":false}}
dist-rc plain {"seat":{"name":"SeatCell","memoCache":true},"screen":{"name":"HallScreen","memoCache":true}}
dist-rc counted {"seat":{"name":"SeatCell","memoCache":true},"screen":{"name":"HallScreen","memoCache":false}}
```

У збірці з компілятором поле мали обидва компоненти екрана `plain`, а у збірці без компілятора жоден. Рядки `counted`
знадобляться в розділі «Коли компілятор пропускає компонент». Чи показує розширення у
вашому браузері позначку за тим самим полем, ми не перевіряли.

## Три гілки, один замір

Тепер головна таблиця дня. Гілка без мемоізації має код із початку частини 1. Гілка з ручною мемоізацією має `memo`,
`useMemo` і `useCallback`. Гілка з компілятором має той самий код, що й гілка без мемоізації, але зібраний із
компілятором. Усі числа дав скрипт із розділу «Скрипт, який клацає й рахує медіани» частини 1: збірка для
профілювання, уповільнення в чотири рази, медіана 45 клацань для часу.

| Гілка | Дія | Викликів `SeatCell` | `actualDuration`, мс | `console.time` прогнозу, мс | До кадру, мс |
|-------|-----|---------------------|----------------------|-----------------------------|--------------|
| без мемоізації | «Легенда» | 1200 | 18.6 | 12.9 | 48.8 |
| | вибір місця | 1200 | 20.6 | 14.0 | 47.1 |
| | тариф | 1200 | 19.4 | 13.3 | 38.9 |
| ручна мемоізація | «Легенда» | 0 | 2.3 | 0.002 | 31.0 |
| | вибір місця | 1 | 2.3 | 0.002 | 22.5 |
| | тариф | 0 | 16.2 | 13.6 | 31.1 |
| компілятор, без ручної | «Легенда» | 0 | 1.2 | 0.001 | 34.1 |
| | вибір місця | 1200 | 7.0 | 0.001 | 29.8 |
| | тариф | 0 | 15.5 | 14.3 | 29.4 |

Прочитаймо таблицю за діями.

- **«Легенда».** Компілятор обійшов ручну мемоізацію за часом рендеру: 1.2 мс проти 2.3 мс. Він зберіг увесь масив із 1200 елементів,
  тому `HallScreen` навіть не створює їх заново, а React не порівнює пропси 1200 разів.
- **Тариф.** Обидва варіанти чесно перераховують прогноз, і різниця між ними мала.
- **Вибір місця.** Тут компілятор програв: 1200 викликів і 7.0 мс проти одного виклику й 2.3 мс. Це найцікавіший рядок
  таблиці, і наступний розділ пояснює його.

Перший показ мемоізація не пришвидшила в жодній гілці. З уповільненням у чотири рази він зайняв 56.3 мс без
мемоізації, 53.8 мс із ручною й 53.9 мс із компілятором. Окремі відкриття розходилися від 43.5 до 93.5 мс, тому
різниці між цими числами вірити не варто. У шести варіантах коду компілятор то додавав до першого показу до 7.5 мс,
то забирав до 2.4 мс, тобто й тут чіткої різниці немає.

## Де компілятор не замінив ручну мемоізацію

Ось як компілятор переписав місце, де `HallScreen` створює клітинки. Це уривок виводу команди
`node src/lab/f2-d04/compile.mjs src/lab/f2-d04/hall/Plain.tsx`:

Уривок, окремо не запускається:

```js
let t10;
if ($[20] !== picked || $[21] !== seats) {
  let t11;
  if ($[23] !== picked) {
    t11 = seat => <SeatCell key={seat.id} seat={seat} picked={picked.has(seat.id)} onPick={pick} />;
    $[23] = picked;
    $[24] = t11;
  } else {
    t11 = $[24];
  }
  t10 = seats.map(t11);
  $[20] = picked;
  $[21] = seats;
  $[22] = t10;
} else {
  t10 = $[22];
}
```

Компілятор зберіг результат `seats.map` як одне ціле, із залежностями `picked` і `seats`. Клацання по «Легенді» не
змінює жодної з них, тому React отримує той самий масив елементів і не викликає жодної клітинки. Вибір місця змінює
`picked`. Тоді `map` виконується знову й створює 1200 нових елементів, а нові елементи React рендерить. Окремого
сховища на кожен прохід `map` компілятор не робить.

Кожен із 1200 викликів дешевий, бо `SeatCell` теж оброблено: 1199 клітинок повертають збережену кнопку. Проте 1200
дешевих викликів коштували 7.0 мс, а один виклик у гілці з `memo` коштував 2.3 мс.

Тепер зберемо з компілятором код, у якому ручна мемоізація лишилася повністю чи частково:

| Код, зібраний із компілятором | Вибір місця: викликів `SeatCell` | `actualDuration`, мс |
|-------------------------------|----------------------------------|----------------------|
| без ручної мемоізації, `Plain.tsx` | 1200 | 7.0 |
| лише `useMemo` на прогнозі, `UseMemo.tsx` | 1200 | 7.5 |
| `useMemo` і `memo`, а `pick` звичайна функція, `MemoCell.tsx` | 1 | 3.0 |
| уся ручна мемоізація, `Manual.tsx` | 1 | 2.8 |
| уся ручна мемоізація, але об'єкт у пропсі `look`, `Look.tsx` | 1200 | 9.4 |

Таблиця показує три речі.

1. `memo` на елементі списку лишається корисною і з компілятором. Саме вона пропускає 1199 клітинок із 1200.
2. Пастку з новою функцією компілятор виправив. У рядку, де `pick` є звичайною функцією, він сам зробив її сталою, і
   `memo` запрацювала. Без компілятора цей самий код викликав 1200 клітинок.
3. Пастку з новим об'єктом він не виправив. Об'єкт `look` створюється всередині функції, яку викликає `map`, окремо
   для кожного місця, і компілятор не має для нього сховища.

Тепер зрозуміло, що стоїть за порадою сторінки «`Introduction` (React Compiler)». У новому коді вона радить
покладатися на компілятор, а `useMemo` і `useCallback` лишати там, де потрібен точний контроль. Для наявного коду вона
радить або залишити мемоізацію, або ретельно перевірити застосунок, перш ніж її прибирати, бо без неї компілятор може
видати інший код. Довідник `memo` каже сміливіше, що з компілятором `memo` можна безпечно прибрати. На нашому списку
це прибирання збільшило кількість викликів з одного до 1200. Звідси застереження картки про масове видалення: не
видаляйте ручну мемоізацію всю одразу. Прибирайте по одному місцю й після кожного кроку повторюйте замір.

## Коли компілятор пропускає компонент

Компілятор вирішує за вас, які рядки компонента виконати, а які пропустити, і це безпечно лише для чистого коду.
Сторінка `Rules of React` збирає ці вимоги в один перелік: компонент дає той самий результат для тих самих пропсів,
стану й контексту, не змінює нічого зовнішнього під час рендеру, не змінює пропсів і стану, а хуки викликає лише на
верхньому рівні. Лекція «Чистота й дерево» пояснила ці правила на прикладах.

Якщо компілятор бачить порушення, він лишає компонент таким, як ви його написали, і обробляє решту файла. Збірка при
цьому не зупиняється й нічого не друкує, бо параметр компілятора `panicThreshold` за замовчуванням має значення
`'none'`: пропустити компонент і збирати далі. Візьмемо порушення, яке сьогодні легко зробити самому: лічильник рендерів у
тілі компонента. Варіант `Counted.tsx` відрізняється від `Plain.tsx` лише цими рядками:

Частина файла `spa/src/lab/f2-d04/hall/Counted.tsx`, окремо не запускається:

```tsx
const calls = { screen: 0 }

export function HallScreen() {
  calls.screen += 1 // зміна зовнішнього об'єкта під час рендеру
  useRenderCount('HallScreen')
```

Зберемо цей файл із компілятором і заміряємо клацання по «Легенді»:

| Код, зібраний із компілятором | Викликів `SeatCell` | `actualDuration`, мс | `console.time` прогнозу, мс |
|-------------------------------|---------------------|----------------------|-----------------------------|
| `HallScreen` без лічильника | 0 | 1.2 | 0.001 |
| `HallScreen` з лічильником у тілі | 1200 | 22.8 | 14.0 |

Один рядок повернув екран до стану з початку частини 1. Прилад, яким ви хотіли міряти, змінив те, що ви міряли. Саме тому
наш лічильник стоїть в ефекті.

Дізнатися про пропущений компонент можна трьома способами.

**Лінт.** Лінт проєкту показав це місце без жодних додаткових налаштувань:

```bash
npx eslint src/lab/f2-d04/hall/Counted.tsx
```

Вивід скорочено, пропущені рядки позначено трьома крапками:

```text

src/lab/f2-d04/hall/Counted.tsx


…
   8 | export function HallScreen() {
>  9 |   calls.screen += 1 // зміна зовнішнього об'єкта під час рендеру
…  react-hooks/immutability
```

Повідомлення каже, що значення, оголошене поза компонентом, змінювати не можна, і радить ефект. Наприкінці стоїть
назва правила, `react-hooks/immutability`. Лічильник у змінній `let` (його файл `compile/LetCounter.tsx` покаже частина 3) дав у нас інше
правило, `react-hooks/globals`, а читання `ref.current` під час рендеру дало `react-hooks/refs`.

**Оброблений код.** Ось початок функції `HallScreen` у файлах `Plain.tsx` і `Counted.tsx`, які віддав сервер
розробки з компілятором з попереднього розділу:

```bash
curl -s http://localhost:5199/hall/Plain.tsx | grep -n -A2 '^export function HallScreen'
curl -s http://localhost:5199/hall/Counted.tsx | grep -n -A2 '^export function HallScreen'
```

```text
9:export function HallScreen() {
10-	_s();
11-	const $ = _c(32);
9:export function HallScreen() {
10-	_s();
11-	calls.screen += 1;
```

Рядок `_s()` додає Fast Refresh, тобто оновлення модуля без перезавантаження сторінки в режимі розробки. У файлі
`Plain.tsx` функція одразу просить сховище, а в `Counted.tsx` переходить до вашого коду: компілятор її не обробив.

**Позначка в інструментах.** За документацією, пропущений компонент не матиме позначки «Memo ✨». Вікна розширення ми
не відкривали. Внутрішнє поле, яке ми читали замість нього, у `HallScreen` з лічильником було відсутнє, а в `SeatCell`
було: це показав рядок `dist-rc counted` вище.

Є ще одна причина пропуску, яку легко принести з фази 1. Якщо в компоненті стоїть коментар, що вимикає правило лінту
React, наприклад `eslint-disable-next-line react-hooks/exhaustive-deps`, компілятор пропускає весь компонент. Про це
сказав сам компілятор через параметр `logger`. Ми передали скрипту `compile.mjs` з розділу «Що компілятор робить із
компонентом» такий файл:

Файл `spa/src/lab/f2-d04/compile/BadDeps.tsx`:

```tsx
import { useMemo } from 'react'
import { forecast, type Seat, type Tariff } from '../hall/seats'

export function Forecast({ seats, tariff }: { seats: Seat[]; tariff: Tariff }) {
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const value = useMemo(() => forecast(seats, tariff), [seats]) // tariff навмисно пропущено
  return <p>{value}</p>
}
```

Команда `node src/lab/f2-d04/compile.mjs src/lab/f2-d04/compile/BadDeps.tsx --events` надрукувала код без змін, а
останнім рядком таку подію:

```text
ПОДІЯ CompileError  React Compiler has skipped optimizing this component because one or more React ESLint rules were disabled
```

### Порушення, яке компілятор не пропустив

Документація каже, що компонент із порушенням компілятор обходить. Наш запуск знайшов виняток, і він небезпечніший за
пропуск. Сторінка «Debugging and Troubleshooting» такий випадок передбачає: код порушує правила так, що компілятор
цього не виявляє й обробляє компонент, який мав би пропустити. Цей компонент читає годинник під час рендеру:

Файл `spa/src/lab/f2-d04/hall/Clock.tsx`:

```tsx
import { useState } from 'react'

// Помилка навмисна: Date.now() у рендері дає щоразу інший результат.
function Clock({ tick }: { tick: number }) {
  const now = Date.now() // нечистий виклик: результат щоразу інший
  return (
    <p id="clock">
      Оновлення {tick}, час {now}
    </p>
  )
}

export function ClockScreen() {
  const [tick, setTick] = useState(0)
  return (
    <main>
      <button type="button" id="plus" onClick={() => setTick(tick + 1)}>Оновити</button>
      <Clock tick={tick} />
    </main>
  )
}
```

Батько `ClockScreen` має кнопку, яка збільшує `tick`. Скрипт `demos.mjs` тричі натиснув її з паузою 300 мс і щоразу
читав текст абзацу:

Частина файла `spa/src/lab/f2-d04/demos.mjs`, окремо не запускається:

```js
await page.open('?v=clock')
const texts = [await page.ev(`document.querySelector('#clock').textContent`)]
for (let i = 0; i < 3; i++) {
  await page.ev(`new Promise(r => setTimeout(r, 300))`)
  await page.click('#plus')
  texts.push(await page.ev(`document.querySelector('#clock').textContent`))
}
console.log(`${label}: ${texts.join(' | ')}`)
```


```text
без компілятора: Оновлення 0, час 1797164967076 | Оновлення 1, час 1797164967733 | Оновлення 2, час 1797164968119 | Оновлення 3, час 1797164968501
з компілятором: Оновлення 0, час 1797164970076 | Оновлення 1, час 1797164970076 | Оновлення 2, час 1797164970076 | Оновлення 3, час 1797164970076
```

Без компілятора час росте. З компілятором лічильник оновлень росте, а час застиг. Компілятор вважав `Date.now()`
звичайним обчисленням без залежностей і зберіг його результат назавжди. Лінт при цьому попереджав: правило
`react-hooks/purity` позначило цей рядок словами `Cannot call impure function during render`.

Звідси правило для практики. Помилку правила компілятора в лінті треба виправити, а не сподіватися, що компілятор
обійде це місце. Перш ніж вмикати компілятор, доведіть `npm run lint` до чистого виводу. Ця команда перевіряє весь
проєкт, тому, поки існує тека `spa/src/lab/f2-d04/`, вона друкує навмисні помилки її файлів: `Counted.tsx`,
`Clock.tsx`, а в частині 3 ще й `LetCounter.tsx`. Вони зникнуть, коли практика частини 3 попросить видалити теку.

Для випадку, коли причину ще не знайдено, є тимчасовий вимикач: рядок `"use no memo"` на початку тіла компонента.
Компілятор такий компонент не чіпає. Рядок має стояти найпершим у тілі функції, раніше за будь-який інший код, і в
звичайних лапках, одинарних чи подвійних: у зворотних лапках він не діє:

Файл `spa/src/lab/f2-d04/compile/NoMemo.tsx`:

```tsx
import { forecast, type Seat, type Tariff } from '../hall/seats'

export function Forecast({ seats, tariff }: { seats: Seat[]; tariff: Tariff }) {
  'use no memo'
  const value = forecast(seats, tariff)
  return <p>{value}</p>
}
```

Команда `node src/lab/f2-d04/compile.mjs src/lab/f2-d04/compile/NoMemo.tsx --events` надрукувала код без змін, а
останнім рядком подію від параметра `logger`:

```text
ПОДІЯ CompileSkip
```

## Що винести з частини 2

- Компілятор переписує компонент так, що значення й елементи зберігаються в сховищі екземпляра, а залежності він
  складає сам.
- Той самий об'єкт елемента React не рендерить, тому компілятор пропускає дітей і без `memo`.
- У шаблоні Vite компілятор вмикають пакети `babel-plugin-react-compiler` і `@rolldown/plugin-babel`. Його видно за
  викликами `_c(...)` у коді з сервера розробки й за `react.memo_cache_sentinel` у збірці.
- На «Легенді» компілятор обійшов ручну мемоізацію, а на виборі місця програв, бо зберігає `map` цілим.
- `memo` на елементі списку корисна й з компілятором. Пастку з новою функцією він виправляє, а з новим об'єктом ні.
- Компонент із порушенням правил компілятор пропускає мовчки, а виклик `Date.now()` у рендері може зберегти назавжди.

## Зупинка після частини 2: перевірте себе

**1. Чому з компілятором клацання по «Легенді» не викликає жодної клітинки, хоча `memo` немає?**

<details><summary>Відповідь</summary>

Компілятор зберіг масив елементів, і батько повертає той самий об'єкт. React не рендерить компонент, якщо отримав той
самий елемент.

</details>

**2. Чому з компілятором вибір місця викликає 1200 клітинок?**

<details><summary>Відповідь</summary>

Компілятор зберігає результат `seats.map` як ціле із залежністю `picked`. Вибір місця змінює `picked`, тому `map`
створює 1200 нових елементів. Пропустити 1199 з них може лише `memo` на клітинці.

</details>

**3. Лічильник `calls.screen += 1` стоїть у тілі `HallScreen`. Що зробить компілятор?**

<details><summary>Відповідь</summary>

Пропустить цей компонент, бо тіло змінює зовнішнє значення. Збірка нічого не скаже, а екран повернеться до 1200
викликів. Місце покаже лінт правилом `react-hooks/immutability`.

</details>

## Частина 3 з 3. Лінт і журнал

Дві перші частини порівняли ручну мемоізацію і компілятор. Остання частина показує, що правила компілятора вже стоять
у лінті вашого шаблону, і як записати результат заміру в журнал вимірів.

## Лінт: правила компілятора вже у вашому шаблоні

Усі повідомлення лінту в частині 2 дав пакет `eslint-plugin-react-hooks` версії 7.1.1 із набором `recommended`, який шаблон Vite
підключає сам. Ми перевірили це в копії шаблону, де компілятор у збірці не ввімкнено. Ось файл із лічильником у
змінній `let`:

Файл `spa/src/lab/f2-d04/compile/LetCounter.tsx`:

```tsx
let calls = 0

export function GlobalCounter() {
  // Помилка навмисна: зміна змінної, оголошеної поза компонентом.
  calls = calls + 1
  return <p>Викликів: {calls}</p>
}
```

```bash
npx eslint src/lab/f2-d04/compile/LetCounter.tsx
```

```text

src/lab/f2-d04/compile/LetCounter.tsx
  5:3  error  Error: Cannot reassign variables declared outside of the component/hook
```

Отже, лінт перевіряє правила компілятора незалежно від того, чи ввімкнено компілятор у збірці.

Скільки правил у наборі, показує сам пакет:

```bash
node -e "
const p = require('eslint-plugin-react-hooks')
const rules = Object.keys(p.configs.flat.recommended.rules)
const latest = Object.keys(p.configs.flat['recommended-latest'].rules)
const extra = latest.filter((r) => !rules.includes(r))
console.log('recommended:', rules.length, '| лише в recommended-latest:', extra.join(', '))
"
```

```text
recommended: 16 | лише в recommended-latest: react-hooks/void-use-memo
```

Ці 16 правил складаються з двох давніх, `rules-of-hooks` і `exhaustive-deps`, і чотирнадцяти правил компілятора.
Журнал змін плагіна каже, що в цьому наборі вони з версії 7.0.0. У шостій лінії, за дописом React про версію 19.2, їх
треба було вмикати окремо. Набір `recommended-latest` додає в нашій версії одне дослідне правило, `void-use-memo`, як
і показав вивід вище. Сторінка встановлення компілятора досі радить саме `recommended-latest`, але для сьогоднішніх
правил він не потрібен.

## Як записати результат у журнал

Картка просить три рядки, по одному на гілку. Колонки журналу з лекції «Збірка, перший викот і журнал вимірів» сюди не
підходять, тому в той самий розділ README піде окрема таблиця. Руками її не складайте: у практиці цієї частини її
надрукує скрипт `print-table.ts` з ваших чисел, а ви вставите надруковане. Ось її зразок:

| Варіант | Передбачення | Елементів списку на клацання лічильника | `actualDuration`, мс | `console.time` фільтра, мс | Збірка й уповільнення |
|-------|--------------|-----------------------------------------|----------------------|----------------------------|-----------------------|
| без мемоізації | | | | | |
| ручна мемоізація | | | | | |
| компілятор | | | | | |

Колонку передбачення заповніть до запуску, як просить рецепт книжки How to Design Programs. Якщо передбачення не
збіглося, поверніться в частину 1, до розділу «Чому React викликає всі 1200 клітинок», і знайдіть, який пропс чи
елемент ви вважали сталим. Назвіть у рядку збірку й уповільнення, бо без них числа не можна порівняти. Число `console.time`
запишіть і тоді, коли воно менше за 1 мс: воно і є відповіддю на запитання, чи варто було мемоізувати фільтр.

Картка також просить назвати місце, де мемоізація нічого не дала. У нашій залі таких місць три: `memo` на клітинці до
появи `useCallback`, `memo` з об'єктом у пропсі й можливий `useMemo` навколо суми, яка коштує 0.02 мс.

## Типові хибні уявлення

**«`memo` робить компонент швидшим».** Вона не пришвидшує рендер, а пропускає його, коли пропси ті самі. Перший показ
без уповільнення зайняв у нас 17.8 мс без мемоізації й 14.4 мс із нею, а окремі відкриття розходилися на 12 мс.

**«Я обгорнув компонент у `memo`, отже, зайвих рендерів немає».** З новою функцією в пропсі клітинка в `memo`
викликалася 1200 разів, як і без `memo`. Перевіряйте лічильником.

**«`useCallback` не дає створювати функцію в кожному рендері».** Функція створюється щоразу. Хук лише повертає вам
попередню, якщо залежності ті самі.

**«`useMemo` варто ставити на кожне обчислення».** Сума за обрані місця коштувала 0.02 мс. Тут нічого економити, а
список залежностей додає місце для помилки.

**«Якщо компонент викликано, документ змінився».** Після клацання по «Легенді» React викликав 1200 клітинок і не
змінив жодної кнопки.

**«Компілятор обгортає кожен компонент у `memo`».** Він зберігає значення й елементи всередині компонентів. Клітинки,
створені в `map`, після вибору місця викликалися всі 1200.

**«З компілятором ручну мемоізацію треба видалити».** Документація радить залишити її або прибирати після перевірки. З
компілятором вибір місця коштував у нас 2.8 мс із ручною мемоізацією й 7.0 мс без неї.

**«Лічильник у тілі компонента нічого не змінює».** Через рядок `calls.screen += 1` компілятор не обробив
`HallScreen`, і рендер зайняв 22.8 мс замість 1.2 мс.

**«Якщо код порушує правила, компілятор його просто обійде».** Компонент із `Date.now()` він обробив, і час на екрані
перестав оновлюватися.

## Як це проявиться далі в React

- **Дні «`useTransition` і перший замір INP» і «`useDeferredValue`».** Мемоізація зменшує обсяг роботи, а ці два хуки,
  які ще попереду, керують тим, коли React її виконує.
- **День «Віртуалізація довгих списків».** Мемоізація не пришвидшила перший показ 1200 клітинок. Там ви побачите
  спосіб не створювати більшість клітинок узагалі.
- **Фаза 3, день «Сотні повідомлень на секунду».** Коли дані приходять десятки разів на секунду, кожен зайвий виклик
  рядка множиться на частоту. Там рядок списку отримає `memo` і сталі пропси, щоб React викликав лише змінені рядки.
- **Фаза 3, день «Глобальний стан».** Сховище із селекторами розв'язує сьогоднішню задачу з іншого боку: компонент
  рендериться лише тоді, коли змінилося значення, яке він сам вибрав.

## Перевірте себе

**1. Клацання змінює стан у батька, а пропси дочірнього компонента ті самі. Чому React усе одно викликає дочірній
компонент?**

<details><summary>Відповідь</summary>

Коли компонент рендериться, React за замовчуванням рендерить усі його дочірні компоненти й не перевіряє, чи змінилися
їхні пропси. Батько повертає нові об'єкти елементів, і React викликає функцію кожного з них.

</details>

**2. `console.time` навколо обчислення показує 0.02 мс з уповільненням у чотири рази. Чи варто загортати обчислення в
`useMemo`?**

<details><summary>Відповідь</summary>

Ні. Довідник `useMemo` називає орієнтиром близько 1 мс за одну дію, а це обчислення в п'ятдесят разів дешевше. Хук
додав би код і список залежностей, а заощадив би частку, якої не видно в замірі.

</details>

**3. Ви обгорнули рядок списку в `memo`, а лічильник далі показує, що React викликає всі рядки. Де шукати причину?**

<details><summary>Відповідь</summary>

Серед пропсів рядка є значення, яке батько створює заново в кожному рендері: функція, оголошена в тілі батька, або
об'єкт чи масив, записаний просто в розмітці. `Object.is` для нього щоразу дає `false`, і порівняння пропсів не
проходить.

</details>

**4. Чому список залежностей у `useCallback` для функції `pick` порожній?**

<details><summary>Відповідь</summary>

Функція не читає жодного значення з рендеру. Наступний стан вона обчислює оновлювачем `(prev) => toggle(prev, id)`, а
функція `setPicked` та сама в усіх рендерах. Якби функція читала `picked` напряму, він мав би стояти в списку.

</details>

**5. У коді, який видав компілятор, немає `memo`. Завдяки чому React пропускає дочірні компоненти?**

<details><summary>Відповідь</summary>

Компілятор зберігає створені елементи у сховищі компонента й повертає той самий об'єкт елемента, поки його вхідні
значення ті самі. React, отримавши той самий об'єкт елемента, не рендерить цей компонент.

</details>

**6. З компілятором і без `memo` вибір одного місця викликав 1200 клітинок, а клацання по «Легенді» жодної. Чому?**

<details><summary>Відповідь</summary>

Компілятор зберіг результат `seats.map` як одне ціле із залежностями `picked` і `seats`. «Легенда» їх не змінює, тому
масив елементів той самий. Вибір місця змінює `picked`, `map` виконується знову й створює 1200 нових елементів, а
нові елементи React рендерить.

</details>

**7. Ви додали в тіло компонента рядок `renders.list += 1`, щоб порахувати рендери в гілці з компілятором. Що
станеться і як про це дізнатися?**

<details><summary>Відповідь</summary>

Компілятор побачить зміну зовнішнього значення під час рендеру й лишить цей компонент необробленим, тому число буде як
у гілці без мемоізації. Лінт покаже помилку правила `react-hooks/immutability`, а в обробленому коді цього компонента
не буде рядка з `_c(`. Лічильник слід перенести в ефект.

</details>

**8. Лінт показав `react-hooks/purity` на рядку з `Date.now()`. Чому цю помилку не можна лишити, розраховуючи, що
компілятор обійде компонент?**

<details><summary>Відповідь</summary>

У нашому запуску компілятор такий компонент обробив і зберіг результат `Date.now()` як значення без залежностей. Час
на екрані перестав оновлюватися, хоча інші частини компонента оновлювалися.

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| мемоізація | запам'ятовування результату, щоб не виконувати ту саму роботу вдруге |
| `memo` | функція, яка обгортає компонент; React пропускає його виклик, якщо кожен пропс дорівнює попередньому |
| поверхневе порівняння | порівняння кожного пропса через `Object.is`, без погляду всередину об'єктів |
| `useMemo` | хук, який зберігає результат обчислення, поки залежності ті самі |
| `useCallback` | хук, який зберігає саму функцію, поки залежності ті самі |
| `console.time`, `console.timeEnd` | пара функцій консолі, яка друкує час між двома викликами з однаковою назвою |
| React Compiler | інструмент збірки, який переписує компоненти й хуки так, щоб значення запам'ятовувалися самі |
| Babel | програма, яка читає код JavaScript і переписує його за правилами плагінів |
| `react/compiler-runtime` | модуль пакета `react`, з якого оброблений код бере сховище |
| `Rules of React` | правила чистоти компонентів і правила хуків, на які розраховує компілятор |
| `"use no memo"` | рядок на початку компонента, який просить компілятор його не обробляти |

## Що читати далі

- [Розбір читання до цього дня](../reading/f2-d04-reading.md): що саме написано в матеріалах дня й де що шукати.
- memo, useMemo, useCallback: три сторінки довідника React зі спільним блоком про те, коли мемоізація потрібна.
- Introduction і Installation у розділі React Compiler: що робить компілятор і як його ввімкнути.
- Rules of React: перелік правил, на які розраховує компілятор.
- eslint-plugin-react-hooks: довідник плагіна лінту з окремою сторінкою на кожне правило.

---

Лекцію написано для цього плану. Вона спирається на документацію React і React Compiler, README пакета
`@vitejs/plugin-react`, журнал змін пакета `eslint-plugin-react-hooks`, а також на власне читання вихідного коду
пакетів `react-dom` 19.3.1 і `react-devtools-core` 8.0.0, яке може не збігтися з іншими версіями. Рецепт із книжки How
to Design Programs згадано коротко. Усе переказано своїми словами, а права на ці тексти належать їхнім авторам.
