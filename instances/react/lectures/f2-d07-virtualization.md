# Лекція. Фаза 2, день 7. Віртуалізація довгих списків

У днях 5 і 6 цієї фази, тобто в днях 37 і 38 курсу, поле фільтра перестало гальмувати, хоча сам список лишився таким
самим повільним: перехід і відкладене значення лише переставляли його рендер нижче за клавіші. Сьогодні ви зробите
інакше: зменшите саму роботу. Список на десять тисяч рядків покаже в документі лише ті рядки, які людина бачить, і ви
поміряєте два числа до і після: скільки елементів має сторінка і яке INP дає набір у фільтр. Скільки займає кожна
частина, сказано в розділі «Як читати цю лекцію».

Числа в лекції отримано тим самим способом, що в ті два дні: React 19.3.1, Vite 8.3.6, бібліотека `web-vitals` 6.2.3,
браузер `chrome-headless-shell` версії 158.0.8127.88, тобто Chromium без вікна, на одному ноутбуці під WSL. Бібліотеки
віртуалізації взято найновіші стабільні з реєстру npm на день запуску: `@tanstack/react-virtual` 3.14.34, яка тягне
ядро `@tanstack/virtual-core` 3.20.0, і `react-window` 2.5.6. Усі числа INP отримано на продакшн-збірці з
уповільненням процесора в чотири рази. Літери набирали справжні події клавіатури, які скрипт надсилав командою
протоколу інструментів розробника `Input.dispatchKeyEvent`, по одній кожні 150 мс. Якщо біля числа не сказано іншого,
це медіана п'яти прогонів. Вікна Chrome DevTools ми не відкривали, а розширення React Developer Tools не запускали.

Практика дня віртуалізує ваш довідник відділень. Щоб не показувати розв'язку, лекція бере інший об'єкт: журнал подій
складу.

Приклади цієї лекції можна запустити самому. Вони лежать у теці `spa/src/lab/f2-d07/`. Сама тека є сторінкою для
браузера: у ній лежать `index.html` і `main.tsx`, а дані й списки лежать у підтеці `log/`. Параметр адреси `?v=`
обирає варіант списку. Бібліотеки віртуалізації ставить команда `npm install @tanstack/react-virtual react-window` у
теці `spa`: перша потрібна й вашій практиці, друга лише для порівняння в цій лекції. Над кожним прикладом стоїть
команда, яка його запускає, і тека, з якої її виконують.

Файли з закінченням `.mjs` є скриптами, які виконує Node. Скриптам, що працюють із браузером, потрібні три термінали.
У першому працює перегляд збірки, тобто команда `npx vite preview`, показана нижче. У другому працює Chrome, запущений
із відкритим протоколом інструментів розробника, наприклад командою
`google-chrome --headless=new --remote-debugging-port=9222`; навіщо він, пояснила лекція «`useTransition` і перший
замір INP». У третьому ви запускаєте самі скрипти.

Теку `spa/src/lab/f2-d07/` видаляйте аж тоді, коли закінчите третю частину лекції й розбір читання до неї: її файли
потрібні в усіх трьох частинах. Разом із текою зникнуть і теки збірок усередині неї. Тоді ж приберіть бібліотеку для
порівняння командою `npm uninstall react-window`. Практика дня лежить в іншій теці, `spa/src/lessons/f2-d07/`, і від
цього не постраждає.

Усі числа INP отримано на продакшн-збірці лабораторії. Її дають дві команди нижче, з теки `spa`. Виконайте їх тоді,
коли вже поставите обидві бібліотеки і створите всі файли сторінки: `lab.config.ts`, `index.html`, `main.tsx`,
`log/data.ts` і `log/lists.tsx`. Останні три наведено далі в цій частині:

```bash
npx vite build src/lab/f2-d07 --config src/lab/f2-d07/lab.config.ts --outDir dist-prod
npx vite preview src/lab/f2-d07 --config src/lab/f2-d07/lab.config.ts --outDir dist-prod --port 5231
```

Файл `spa/src/lab/f2-d07/lab.config.ts`:

```ts
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

// Налаштування лабораторії: у режимі profile React береться зі збірки для профілювання.
export default defineConfig(({ mode }) => ({
  plugins: [react()],
  resolve: mode === 'profile' ? { alias: { 'react-dom/client': 'react-dom/profiling' } } : {},
  test: {
    environment: 'jsdom',
    setupFiles: './src/setupTests.ts',
  },
}))
```

Файл `spa/src/lab/f2-d07/index.html`:

```html
<!doctype html>
<div id="root"></div>
<script type="module" src="./main.tsx"></script>
```

**Після лекції ви зможете пояснити:**

- чому десять тисяч рядків гальмують поле навіть тоді, коли кожен рядок дешевий, і чому `memo` цього не виправляє;
- як порахувати елементи сторінки й де в одній клавіші ховається робота браузера;
- як віртуалізація вирішує, які рядки показати, і навіщо їй порожній елемент повної висоти;
- що робить кожна опція `useVirtualizer` у TanStack Virtual: `count`, `getScrollElement`, `estimateSize`, `overscan`,
  `getItemKey`, `measureElement`;
- чим `react-window` відрізняється від TanStack Virtual і що в нього спільного;
- що коштує віртуалізація: пошук браузера, доступність, обмеження верстки, React Compiler;
- коли віртуалізувати не варто.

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
| 1 | Чому довгий список гальмує | журнал складу на десять тисяч записів; як порахувати елементи сторінки; INP набору й три частини кожної літери; де саме йде час за трасуванням; чому `memo` не рятує | 45 хвилин | виміряти кількість елементів сторінки й INP набору і показати трасуванням, скільки часу забирає браузер |
| 2 | Віртуалізація з TanStack Virtual | ідея віртуалізації і три її умови; як ядро TanStack Virtual рахує видимі рядки; хук `useVirtualizer` і кожна його опція; ключ запису замість індексу; що відбувається під час прокручування; замір після віртуалізації | 25 хвилин | віртуалізувати список через `useVirtualizer` із правильним ключем і порівняти заміри до й після |
| 3 | Інші випадки й ціна віртуалізації | `react-window`; рядки різної висоти й `measureElement`; React Compiler і `useVirtualizer`; ціна віртуалізації; орієнтир для практики; дві пари чисел у журналі; запитання за всю лекцію | 30 хвилин | вибрати між двома бібліотеками, віртуалізувати рядки різної висоти і вирішити, коли віртуалізація не потрібна |

**Разом на всю лекцію:** 100 хвилин.

## Частина 1 з 3. Чому довгий список гальмує

Ця частина починає з журналу складу на десять тисяч записів і поля пошуку над ним. Ви поміряєте два числа, кількість
елементів сторінки й INP набору, і за трасуванням побачите, що час іде не лише на React, а й на роботу браузера з
великим документом. Наприкінці стане зрозуміло, чому `memo` тут не допомагає.

## Журнал на десять тисяч записів

Склад записує кожну подію: прийом посилки, видачу, помилку сканера. Начальник зміни відкриває сторінку журналу, де
угорі стоїть поле пошуку, а нижче записи за кілька днів. Записів десять тисяч. Кожен запис є рядком із часом, рівнем
важливості й текстом. Ось дані досліду:

Файл `spa/src/lab/f2-d07/log/data.ts`:

```ts
// Журнал подій складу: вигадані записи для дослідів лекції.
export type Level = 'інфо' | 'увага' | 'помилка'
export type LogEntry = { id: number; time: string; level: Level; text: string }

const LEVELS: Level[] = ['інфо', 'інфо', 'інфо', 'увага', 'інфо', 'інфо', 'помилка', 'інфо']

const TEXTS = [
  'Прийнято посилку',
  'Видано посилку',
  'Посилку переміщено на склад',
  'Сканер не прочитав код',
  'Склад заповнено на 90 %',
  'Оновлено адресу',
  "Кур'єр забрав відправлення",
  'Повернення на склад',
]

// Перетворює секунди від півночі на рядок на кшталт 08:00:07.
function clock(seconds: number): string {
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${pad(Math.floor(seconds / 3600) % 24)}:${pad(Math.floor(seconds / 60) % 60)}:${pad(seconds % 60)}`
}

export function makeLog(count: number): LogEntry[] {
  return Array.from({ length: count }, (_, i) => ({
    id: i + 1,
    time: clock(8 * 3600 + i * 7), // перший запис о 08:00:00, далі кожні 7 секунд
    level: LEVELS[i % 8],
    text: `${TEXTS[i % 8]}, запис № ${10001 + i}`,
  }))
}

export function filterLog(log: LogEntry[], query: string): LogEntry[] {
  const needle = query.trim().toLowerCase()
  if (needle === '') return log
  return log.filter((entry) => entry.text.toLowerCase().includes(needle))
}

export const ROW_HEIGHT = 28
export const VIEW_HEIGHT = 420
```

Функція `clock` перетворює секунди на рядок `08:00:07`, а масив `LEVELS` задає рівні важливості по колу. Дві сталі
наприкінці, висота рядка й висота області списку, знадобляться спискам. Вони лежать тут, а не у файлі зі списками, бо
правило лінту `react-refresh/only-export-components` просить, щоб файл із компонентами експортував лише компоненти.
Щоб знати, скільки записів лишає фільтр після кожної літери, ми запустили на `node` такий скрипт:

Файл `spa/src/lab/f2-d07/count.ts`, запуск з теки `spa`: `node src/lab/f2-d07/count.ts`:

```ts
import { filterLog, makeLog } from './log/data.ts'

const log = makeLog(10000)
console.log('перший запис:', JSON.stringify(log[0]))
for (const q of ['', 'с', 'ск', 'скл', 'скла', 'склад']) {
  console.log(JSON.stringify(q).padEnd(8), filterLog(log, q).length)
}
```

```text
перший запис: {"id":1,"time":"08:00:00","level":"інфо","text":"Прийнято посилку, запис № 10001"}
""       10000
"с"      10000
"ск"     5000
"скл"    3750
"скла"   3750
"склад"  3750
```

Слово «склад» ми набиратимемо в кожному досліді. Перша літера «с» лишає всі десять тисяч записів, бо кожен текст має
слово «запис». Друга літера прибирає половину, третя ще чверть, а далі число не змінюється.

Сторінка тримає текст поля в стані й передає відфільтровані записи в список. Усі варіанти списку лежать в одному
файлі. Перший варіант, `PlainLog`, малює кожен запис. Решту варіантів лекція розбирає там, де вперше бере з них число:

Файл `spa/src/lab/f2-d07/log/lists.tsx`:

```tsx
import { useVirtualizer } from '@tanstack/react-virtual'
import { memo, useRef, type CSSProperties } from 'react'
import { List, type RowComponentProps } from 'react-window'
import { ROW_HEIGHT, VIEW_HEIGHT, type LogEntry } from './data'

// Один рядок журналу: три елементи, <li>, <time> і <b>, плюс текст.
export function LogRow({ entry, style }: { entry: LogEntry; style?: CSSProperties }) {
  return (
    <li style={style}>
      <time>{entry.time}</time> <b>{entry.level}</b> {entry.text}
    </li>
  )
}

// Варіант «до»: усі відфільтровані записи стоять у документі.
export function PlainLog({ entries }: { entries: LogEntry[] }) {
  return (
    <div style={{ height: VIEW_HEIGHT, overflow: 'auto' }} data-count={entries.length}>
      <ul>
        {entries.map((entry) => (
          <LogRow key={entry.id} entry={entry} />
        ))}
      </ul>
    </div>
  )
}

const MemoRow = memo(LogRow)

// Той самий список, але кожен рядок загорнуто в memo.
export function MemoLog({ entries }: { entries: LogEntry[] }) {
  return (
    <div style={{ height: VIEW_HEIGHT, overflow: 'auto' }} data-count={entries.length}>
      <ul>
        {entries.map((entry) => (
          <MemoRow key={entry.id} entry={entry} />
        ))}
      </ul>
    </div>
  )
}

// TanStack Virtual: у документі стоять лише видимі рядки й запас.
export function VirtualLog({ entries, overscan = 5 }: { entries: LogEntry[]; overscan?: number }) {
  const scrollRef = useRef<HTMLDivElement>(null)
  const virtualizer = useVirtualizer({
    count: entries.length,
    getScrollElement: () => scrollRef.current,
    estimateSize: () => ROW_HEIGHT,
    getItemKey: (index) => entries[index].id,
    overscan,
  })
  return (
    <div ref={scrollRef} style={{ height: VIEW_HEIGHT, overflow: 'auto' }} data-count={entries.length}>
      <ul style={{ height: virtualizer.getTotalSize(), position: 'relative', margin: 0 }}>
        {virtualizer.getVirtualItems().map((item) => (
          <LogRow
            key={item.key}
            entry={entries[item.index]}
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              width: '100%',
              height: item.size,
              transform: `translateY(${item.start}px)`,
            }}
          />
        ))}
      </ul>
    </div>
  )
}

// react-window 2: компонент List сам рахує видимі рядки й сам ставить їм style.
function WindowRow({ index, style, ariaAttributes, entries }: RowComponentProps<{ entries: LogEntry[] }>) {
  const entry = entries[index]
  return (
    <div style={style} {...ariaAttributes}>
      <time>{entry.time}</time> <b>{entry.level}</b> {entry.text}
    </div>
  )
}

export function WindowLog({ entries }: { entries: LogEntry[] }) {
  return (
    <div data-count={entries.length}>
      <List
        rowComponent={WindowRow}
        rowCount={entries.length}
        rowHeight={ROW_HEIGHT}
        rowProps={{ entries }}
        style={{ height: VIEW_HEIGHT }}
      />
    </div>
  )
}

// Рядки різної висоти: справжню висоту кожного рядка бібліотека міряє після показу.
export function DynamicLog({ entries }: { entries: LogEntry[] }) {
  const scrollRef = useRef<HTMLDivElement>(null)
  const virtualizer = useVirtualizer({
    count: entries.length,
    getScrollElement: () => scrollRef.current,
    estimateSize: () => ROW_HEIGHT,
    getItemKey: (index) => entries[index].id,
    overscan: 5,
  })
  return (
    <div ref={scrollRef} style={{ height: VIEW_HEIGHT, width: 360, overflow: 'auto' }} data-count={entries.length}>
      <ul data-total={virtualizer.getTotalSize()} style={{ height: virtualizer.getTotalSize(), position: 'relative', margin: 0 }}>
        {virtualizer.getVirtualItems().map((item) => (
          <li
            key={item.key}
            data-index={item.index}
            ref={virtualizer.measureElement}
            style={{ position: 'absolute', top: 0, left: 0, width: '100%', transform: `translateY(${item.start}px)` }}
          >
            <time>{entries[item.index].time}</time> {entries[item.index].text.repeat(1 + (item.index % 3))}
          </li>
        ))}
      </ul>
    </div>
  )
}
```

Зовнішній `<div>` має сталу висоту 420 пікселів і `overflow: 'auto'`. Така властивість CSS каже браузеру: якщо вміст
вищий за елемент, не розтягувати елемент, а показати смугу прокручування. Елемент, усередині якого вміст
прокручується, називають **областю прокручування**. Атрибут `data-count` нічого не показує людині: його читає скрипт
заміру, щоб знати, що фільтр уже спрацював. Проп `style` рядка тут не використано, він знадобиться далі.

Рядок дешевий. Він нічого не рахує, на відміну від рядка з днів 5 і 6 цієї фази, і повертає три елементи з текстом.
Повільність сьогодні дасть не обчислення в рендері, а сама кількість рядків.

Ось сторінка, яка обирає варіант списку за параметром адреси `?v=`. Вона ще показує в абзаці над списком останнє
значення INP від бібліотеки `web-vitals`, і це значення читає скрипт заміру:

Файл `spa/src/lab/f2-d07/main.tsx`:

```tsx
import { useMemo, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { onINP } from 'web-vitals'
import { filterLog, makeLog } from './log/data'
import { DynamicLog, MemoLog, PlainLog, VirtualLog, WindowLog } from './log/lists'

const params = new URLSearchParams(location.search)
const variant = params.get('v') ?? 'plain'
const LOG = makeLog(Number(params.get('n') ?? 10000))
const overscan = Number(params.get('overscan') ?? 5)

// Абзац угорі показує останнє значення INP від web-vitals; його читає скрипт заміру.
onINP((metric) => {
  document.getElementById('inp')!.textContent = `${metric.value}`
}, { reportAllChanges: true })

function LogScreen() {
  const [query, setQuery] = useState('')
  const entries = useMemo(() => filterLog(LOG, query), [query])
  return (
    <>
      <label>
        Пошук <input value={query} onChange={(e) => setQuery(e.target.value)} />
      </label>
      {variant === 'plain' && <PlainLog entries={entries} />}
      {variant === 'memo' && <MemoLog entries={entries} />}
      {variant === 'virtual' && <VirtualLog entries={entries} overscan={overscan} />}
      {variant === 'window' && <WindowLog entries={entries} />}
      {variant === 'dynamic' && <DynamicLog entries={entries} />}
    </>
  )
}

const inp = document.body.insertBefore(document.createElement('p'), document.getElementById('root'))
inp.id = 'inp'
createRoot(document.getElementById('root')!).render(<LogScreen />)
```

Параметр `?n=` задає довжину журналу, і він знадобиться наприкінці, коли журнал буде коротким. Параметр `?overscan=`
змінює запас віртуалізованого списку.

## Перше число: скільки елементів має сторінка

Документ, який браузер побудував із HTML і який змінює JavaScript, є деревом об'єктів. Лекція «DOM і події» називала
кожен об'єкт цього дерева вузлом. Вузлом є кожен тег, тобто **елемент**, але також кожен шматок тексту між тегами й
кожен коментар. Стаття web.dev, яку задано на сьогодні, розрізняє ці два слова саме так. Аудит Lighthouse, тобто
автоматична перевірка сторінки в Chrome, рахує вузли, а простий спосіб із тієї самої статті рахує лише елементи:

Цей рядок вводять на вкладці Console інструментів розробника.

Уривок, окремо не запускається:

```js
document.querySelectorAll('*').length
```

Селектор `'*'` відповідає будь-якому елементу, тому метод `querySelectorAll` повертає всі елементи документа, а
`.length` каже, скільки їх. Текстові вузли сюди не потрапляють. Картка дня просить виконати саме цей вираз, тому далі
ми всюди рахуємо елементи. Скрипти заміру друкують це число під короткою назвою `nodes`, тобто «вузли», але й там це
кількість елементів.

Скрипт заміру виконує цей вираз у сторінці через протокол інструментів розробника, коли сторінка вже показала список,
і ще до першої літери. Спільні частини скриптів дня, тобто вкладку Chrome, набір слова й зведення записів браузера в
одну взаємодію на клавішу, зібрано у файлі `page7.mjs`. Функції в ньому ті самі, що в лекції «`useTransition` і перший
замір INP»:

Файл `spa/src/lab/f2-d07/page7.mjs`:

```js
// Спільні частини скриптів цього дня: вкладка Chrome, набір слова й зведення записів браузера.
// Chrome треба запустити заздалегідь, наприклад: google-chrome --headless=new --remote-debugging-port=9222
export const port = process.env.CDP_PORT ?? '9222'
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

export async function openTab() {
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
  const send = (method, params = {}) => new Promise((r) => { pending.set(++id, r); ws.send(JSON.stringify({ id, method, params })) })
  const close = async () => { ws.close(); await fetch(`http://127.0.0.1:${port}/json/close/${target.id}`) }
  return { send, close, on: (f) => listeners.push(f) }
}

// Функція evaluate надсилає рядок коду в сторінку командою Runtime.evaluate і повертає результат.
export const evaluate = async (page, expression) =>
  (await page.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result.value

export const browserName = async () => (await (await fetch(`http://127.0.0.1:${port}/json/version`)).json()).Browser

const KEYS = { с: ['KeyC', 67], к: ['KeyR', 82], л: ['KeyK', 75], а: ['KeyF', 70], д: ['KeyL', 76], в: ['KeyD', 68] }

export async function typeWord(page, word, intervalMs = 150, holdMs = 50) {
  const jobs = []
  ;[...word].forEach((ch, i) => {
    const [code, vk] = KEYS[ch] ?? ['KeyA', 65]
    const base = { key: ch, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk }
    jobs.push(sleep(i * intervalMs).then(() => page.send('Input.dispatchKeyEvent', { type: 'keyDown', text: ch, unmodifiedText: ch, ...base })))
    jobs.push(sleep(i * intervalMs + holdMs).then(() => page.send('Input.dispatchKeyEvent', { type: 'keyUp', ...base })))
  })
  await Promise.all(jobs)
}

// Зводить сирі записи браузера в одну взаємодію на клавішу, як у лекції «useTransition і перший замір INP».
export function interactions(events) {
  const byId = new Map()
  for (const e of events) byId.set(e.interactionId, [...(byId.get(e.interactionId) ?? []), e])
  const rows = []
  for (const [id, list] of byId) {
    const worst = list.reduce((a, b) => (b.duration > a.duration ? b : a))
    const down = list.filter((e) => e.name !== 'keyup')
    const src = down.length ? down : list
    const start = Math.min(...src.map((e) => e.startTime))
    const pStart = Math.min(...src.map((e) => e.processingStart))
    const pEnd = Math.max(...src.map((e) => e.processingEnd))
    const dur = Math.max(...src.map((e) => e.duration))
    rows.push({
      id,
      start: +start.toFixed(1),
      inputDelay: +(pStart - start).toFixed(1),
      processing: +(pEnd - pStart).toFixed(1),
      presentation: +(start + dur - pEnd).toFixed(1),
      duration: worst.duration,
    })
  }
  return rows.sort((a, b) => a.start - b.start)
}

// Відкриває сторінку з уповільненням і чекає, доки список покаже записи.
export async function openPage(url) {
  const page = await openTab()
  await page.send('Emulation.setCPUThrottlingRate', { rate: 4 })
  await page.send('Page.navigate', { url })
  await evaluate(page, `new Promise((r) => { const wait = () => (document.querySelector('#root [data-count]') ? setTimeout(r, 500) : setTimeout(wait, 50)); wait() })`)
  return page
}
```

Сам прогін робить функція `runOnce` у скрипті `measure7.mjs`. Якщо запустити цей файл напряму, він робить один прогін і
друкує результат:

Файл `spa/src/lab/f2-d07/measure7.mjs`:

```js
// Один прогін: елементи сторінки до й після набору, слово з літерою кожні 150 мс, INP і частини кожної літери.
// Виклик: node measure7.mjs АДРЕСА [СЛОВО] [ЗАПИСІВ_ПІСЛЯ] [ПРОБА]
//   наприклад: node src/lab/f2-d07/measure7.mjs "http://localhost:5231/?v=plain"
import { browserName, evaluate, interactions, openPage, typeWord } from './page7.mjs'

export async function runOnce(url, word = 'склад', expect = 3750, probe = 'запис № 19000') {
  const page = await openPage(url)
  await evaluate(page, `window.__events = []; new PerformanceObserver((list) => {
    for (const e of list.getEntries()) if (e.interactionId) window.__events.push({ name: e.name, interactionId: e.interactionId,
      startTime: e.startTime, processingStart: e.processingStart, processingEnd: e.processingEnd, duration: e.duration })
  }).observe({ type: 'event', durationThreshold: 16, buffered: true })`)
  const before = JSON.parse(await evaluate(page, `JSON.stringify({
    all: document.querySelectorAll('*').length,
    rows: document.querySelectorAll('#root li, #root [role=listitem]').length,
    probe: ${JSON.stringify(probe)} ? document.body.textContent.includes(${JSON.stringify(probe)}) : null,
  })`))
  await evaluate(page, `document.querySelector('#root input').focus()`)
  await typeWord(page, word)
  // чекаємо, доки фільтр лишить очікувану кількість записів, і ще півтори секунди
  await evaluate(page, `new Promise((r) => { const end = performance.now() + 8000
    const wait = () => (document.querySelector('#root [data-count]').dataset.count === '${expect}' || performance.now() > end ? setTimeout(r, 1500) : setTimeout(wait, 50)); wait() })`)
  const after = JSON.parse(await evaluate(page, `JSON.stringify({
    field: document.querySelector('#root input').value,
    count: document.querySelector('#root [data-count]').dataset.count,
    all: document.querySelectorAll('*').length,
    rows: document.querySelectorAll('#root li, #root [role=listitem]').length,
    inp: document.getElementById('inp').textContent,
    entries: window.__events,
  })`))
  await page.close()
  return { before, after, ints: interactions(after.entries) }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const [url, word = 'склад', expect = '3750'] = process.argv.slice(2)
  const r = await runOnce(url, word, Number(expect))
  console.log(`${await browserName()} | ${url} | уповільнення 4× | слово «${word}»`)
  console.log(`до набору: елементів ${r.before.all} | рядків у документі ${r.before.rows} | текст-проба є: ${r.before.probe}`)
  console.log(`після набору: поле ${JSON.stringify(r.after.field)} | записів ${r.after.count} | елементів ${r.after.all} | рядків ${r.after.rows}`)
  console.log('onINP:', r.after.inp, 'мс')
  console.table(r.ints.map(({ id, start, inputDelay, processing, presentation, duration }) => ({ id, start, inputDelay, processing, presentation, duration })))
}
```

Ось шматок функції `runOnce`, який рахує елементи:

Частина файла `spa/src/lab/f2-d07/measure7.mjs`, окремо не запускається:

```js
  const before = JSON.parse(await evaluate(page, `JSON.stringify({
    all: document.querySelectorAll('*').length,
    rows: document.querySelectorAll('#root li, #root [role=listitem]').length,
    probe: ${JSON.stringify(probe)} ? document.body.textContent.includes(${JSON.stringify(probe)}) : null,
  })`))
```

Функція `evaluate` надсилає рядок коду в сторінку командою `Runtime.evaluate` і повертає результат. Поле `rows` рахує
рядки списку, а поле `probe` перевіряє, чи є в тексті документа заданий шматок. Друге поле знадобиться в розділі про
пошук браузера. Один прогін сторінки без віртуалізації, команда
`node src/lab/f2-d07/measure7.mjs "http://localhost:5231/?v=plain"`, надрукував:

```text
HeadlessChrome/158.0.8127.88 | http://localhost:5231/?v=plain | уповільнення 4× | слово «склад»
до набору: елементів 30010 | рядків у документі 10000 | текст-проба є: true
після набору: поле "склад" | записів 3750 | елементів 11260 | рядків 3750
```

Десять тисяч рядків по три елементи дають 30 000 елементів. Ще 10 належать решті сторінки: `<html>`, `<head>`,
`<body>`, тег `<script>`, абзац угорі, корінь React, підпис поля, саме поле, область прокручування й сам `<ul>`. Після
слова «склад» лишилося 3750 рядків і 11 260 елементів: 3750 × 3 = 11 250, і ще 10.

Стаття web.dev переказує межі Lighthouse так: попередження з'являється, коли вузлів понад 800, а розмір вважається
надмірним понад 1400. Наша сторінка має в двадцять разів більше, і це ще без текстових вузлів.

## Друге число: INP набору

Показник INP, Interaction to Next Paint, лекція «`useTransition` і перший замір INP» описала докладно: це час від дії
людини до наступного кадру, а для сторінки беруть найгіршу взаємодію. Там само описано, як скрипт набирає слово й
групує записи браузера в три частини кожної літери: затримку вводу, роботу обробників і затримку до кадру. Ми взяли
той самий спосіб без змін. Кінець скрипту `measure7.mjs` друкує число від `onINP`, яке сторінка показала в абзаці
нагорі, і таблицю частин кожної літери, по рядку на взаємодію:

Частина файла `spa/src/lab/f2-d07/measure7.mjs`, окремо не запускається:

```js
  console.log('onINP:', r.after.inp, 'мс')
  console.table(r.ints.map(({ id, start, inputDelay, processing, presentation, duration }) => ({ id, start, inputDelay, processing, presentation, duration })))
```

Ось що він надрукував для того самого прогону:

```text
onINP: 640 мс
┌─────────┬──────┬────────┬────────────┬────────────┬──────────────┬──────────┐
│ (index) │ id   │ start  │ inputDelay │ processing │ presentation │ duration │
├─────────┼──────┼────────┼────────────┼────────────┼──────────────┼──────────┤
│ 0       │ 7493 │ 2878.9 │ 55.4       │ 178.5      │ 374.1        │ 608      │
│ 1       │ 7500 │ 3028.8 │ 84.6       │ 249.9      │ 129.5        │ 464      │
│ 2       │ 7507 │ 3178.9 │ 309.7      │ 130.5      │ 199.8        │ 640      │
│ 3       │ 7514 │ 3329.6 │ 290.1      │ 50.3       │ 147.6        │ 488      │
│ 4       │ 7521 │ 3479.9 │ 190.3      │ 49.3       │ 96.4         │ 336      │
└─────────┴──────┴────────┴────────────┴────────────┴──────────────┴──────────┘
```

Рядки йдуть у порядку літер «с», «к», «л», «а», «д». Колонка `processing` є часом обробників події, і в нашій сторінці
вона майже вся належить React: він рендерить список і вносить зміни в документ. Колонка `presentation` є часом від
кінця обробників до кадру, і там працює вже браузер: компонування, підготовка малювання й саме малювання.

Подивіться на першу літеру. Фільтр після «с» лишив усі десять тисяч записів, ті самі об'єкти в тому самому порядку,
тому React не змінив у списку жодного елемента. Проте обробники все одно працювали близько 179 мс: фільтр перебрав
десять тисяч записів, а React викликав `LogRow` десять тисяч разів, щоб дізнатися, що нічого не змінилося. А затримка
до кадру була 374 мс: браузер готував кадр для сторінки з тридцятьма тисячами елементів, хоча в ній змінився лише
текст поля. Це один прогін, і ділити 374 мс між компонуванням і малюванням за цією таблицею не можна. Розподіл часу
дає трасування нижче.

П'ять прогонів, команда `node src/lab/f2-d07/batch7.mjs "http://localhost:5231/?v=plain" 5`, дали INP з медіаною 688
мс, від 632 до 696. Файл `batch7.mjs` наведено нижче, у розділі «Чому `memo` не рятує». Це оцінка «погано» за порогами
web.dev, які ви вже знаєте: до 200 мс добре, понад 500 мс погано.

### Де саме йде час

Щоб побачити роботу браузера окремо від роботи React, ми записали трасування, тобто журнал усіх задач головного
потоку, який Chrome веде під час запису профілю на вкладці Performance. Скрипт `trace7.mjs` вмикає такий запис
командою `Tracing.start`, набирає слово й складає час подій за назвами:

Файл `spa/src/lab/f2-d07/trace7.mjs`:

```js
// Записує трасування головного потоку під час набору слова й складає час подій за назвами.
// Виклик: node trace7.mjs АДРЕСА [СЛОВО], наприклад: node src/lab/f2-d07/trace7.mjs "http://localhost:5231/?v=plain"
import { browserName, evaluate, openPage, sleep, typeWord } from './page7.mjs'

const [url, word = 'склад'] = process.argv.slice(2)
const page = await openPage(url)
const events = []
let done
const finished = new Promise((r) => (done = r))
page.on((m) => {
  if (m.method === 'Tracing.dataCollected') events.push(...m.params.value)
  if (m.method === 'Tracing.tracingComplete') done()
})
await evaluate(page, `document.querySelector('#root input').focus()`)
await page.send('Tracing.start', { traceConfig: { includedCategories: ['devtools.timeline', 'disabled-by-default-devtools.timeline'] }, transferMode: 'ReportEvents' })
await typeWord(page, word)
await sleep(2500)
await page.send('Tracing.end')
await finished
await page.close()

// Головний потік сторінки: потік із назвою CrRendererMain, у якому були події клавіш.
const mainTids = new Set(events.filter((e) => e.name === 'thread_name' && e.args?.name === 'CrRendererMain').map((e) => `${e.pid}:${e.tid}`))
const withKeys = events.filter((e) => e.name === 'EventDispatch' && /key/.test(e.args?.data?.type ?? '')).map((e) => `${e.pid}:${e.tid}`)
const onMain = events.filter((e) => mainTids.has(`${e.pid}:${e.tid}`) && withKeys.includes(`${e.pid}:${e.tid}`) && e.ph === 'X')

const covered = (names) => {
  const spans = onMain.filter((e) => names.includes(e.name)).map((e) => [e.ts, e.ts + (e.dur ?? 0)]).sort((a, b) => a[0] - b[0])
  let total = 0
  let end = -Infinity
  for (const [a, b] of spans) {
    if (a >= end) { total += b - a; end = b } else if (b > end) { total += b - end; end = b }
  }
  return total / 1000 // трасування рахує в мікросекундах
}
const times = (name) => onMain.filter((e) => e.name === name).length

console.log(`${await browserName()} | ${url} | уповільнення 4× | слово «${word}»`)
console.table({
  'JavaScript: обробники подій і мікрозадачі': { мс: +covered(['EventDispatch', 'RunMicrotasks']).toFixed(1) },
  'перерахунок стилів (UpdateLayoutTree)': { мс: +covered(['UpdateLayoutTree']).toFixed(1), разів: times('UpdateLayoutTree') },
  'компонування (Layout)': { мс: +covered(['Layout']).toFixed(1), разів: times('Layout') },
  'підготовка малювання (PrePaint)': { мс: +covered(['PrePaint']).toFixed(1) },
  'малювання (Paint)': { мс: +covered(['Paint']).toFixed(1) },
})
```

Події можуть бути вкладеними одна в одну, тому функція `covered` спершу складає відрізки часу без перекриттів:

Частина файла `spa/src/lab/f2-d07/trace7.mjs`, окремо не запускається:

```js
const covered = (names) => {
  const spans = onMain.filter((e) => names.includes(e.name)).map((e) => [e.ts, e.ts + (e.dur ?? 0)]).sort((a, b) => a[0] - b[0])
  let total = 0
  let end = -Infinity
  for (const [a, b] of spans) {
    if (a >= end) { total += b - a; end = b } else if (b > end) { total += b - end; end = b }
  }
  return total / 1000 // трасування рахує в мікросекундах
}
```

Масив `onMain` містить лише події головного потоку сторінки, тобто того потоку, де виконувались обробники клавіш. Ось
що надрукувала команда `node src/lab/f2-d07/trace7.mjs "http://localhost:5231/?v=plain"` за все слово «склад», тобто за п'ять літер
разом:

```text
HeadlessChrome/158.0.8127.88 | http://localhost:5231/?v=plain | уповільнення 4× | слово «склад»
┌───────────────────────────────────────────┬───────┬───────┐
│ (index)                                   │ мс    │ разів │
├───────────────────────────────────────────┼───────┼───────┤
│ JavaScript: обробники подій і мікрозадачі │ 816.1 │       │
│ перерахунок стилів (UpdateLayoutTree)     │ 3.8   │ 5     │
│ компонування (Layout)                     │ 114.8 │ 8     │
│ підготовка малювання (PrePaint)           │ 215   │       │
│ малювання (Paint)                         │ 110.7 │       │
└───────────────────────────────────────────┴───────┴───────┘
```

Етапи, які браузер проходить перед кадром, пояснила лекція «Як браузер малює»: стилі, компонування, малювання.
Компонуванням там названо крок, на якому браузер рахує положення й розмір кожного елемента. **Підготовка малювання**,
у трасуванні PrePaint, є кроком між компонуванням і малюванням: браузер обходить дерево елементів, готує дані для
малювання й позначає, що треба перемалювати. Докладніше цей крок лекція не розбирає: нам досить того, що він теж
обходить кожен елемент.

Читаємо таблицю. JavaScript зайняв 816 мс на п'ять літер. Браузер після цього витратив ще 115 + 215 + 111, тобто
близько 441 мс, на компонування, підготовку малювання й малювання. Обидві частини ростуть із кількістю елементів: React
обходить кожен рядок, а браузер обходить кожен елемент документа, хоча на екрані видно лише п'ятнадцять рядків.

Стаття web.dev каже про це прямо: якщо дія змінює документ, браузер робить роботу з компонування, стилів і малювання,
і що більший документ, то дорожча ця робота. Наші числа показують, що це не теорія.

## Чому `memo` не рятує

Перша думка після лекції «Мемоізація і React Compiler — один замір» така: загорнути рядок у `memo`, і React не
викликатиме рядки, чиї пропси не змінилися. Ось цей варіант:

Частина файла `spa/src/lab/f2-d07/log/lists.tsx`, окремо не запускається:

```tsx
const MemoRow = memo(LogRow)

// Той самий список, але кожен рядок загорнуто в memo.
export function MemoLog({ entries }: { entries: LogEntry[] }) {
  return (
    <div style={{ height: VIEW_HEIGHT, overflow: 'auto' }} data-count={entries.length}>
      <ul>
        {entries.map((entry) => (
          <MemoRow key={entry.id} entry={entry} />
        ))}
      </ul>
    </div>
  )
}
```

Об'єкти записів не змінюються між літерами, тому `memo` бачить той самий проп `entry` і пропускає рядок. Підсумок
п'яти прогонів друкує скрипт `batch7.mjs`:

Файл `spa/src/lab/f2-d07/batch7.mjs`:

```js
// Кілька прогонів runOnce і медіани: елементи до набору, INP, частини найдовшої взаємодії, елементи після набору.
// Виклик: node batch7.mjs АДРЕСА [ПРОГОНІВ] [СЛОВО] [ЗАПИСІВ_ПІСЛЯ]
//   наприклад: node src/lab/f2-d07/batch7.mjs "http://localhost:5231/?v=virtual" 5
import { runOnce } from './measure7.mjs'
import { browserName } from './page7.mjs'

const [url, runs = '5', word = 'склад', expect = '3750'] = process.argv.slice(2)
const median = (xs) => { const s = [...xs].sort((a, b) => a - b); const m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2 }
const rows = []
for (let i = 0; i < Number(runs); i++) {
  const r = await runOnce(url, word, Number(expect))
  const worst = r.ints.reduce((a, b) => (b.duration > a.duration ? b : a), { duration: 0, inputDelay: 0, processing: 0, presentation: 0 })
  rows.push({ nodes: r.before.all, inp: worst.duration, delay: worst.inputDelay, proc: worst.processing, pres: worst.presentation, nodesAfter: r.after.all })
}
console.log(`${await browserName()} | ${url} | уповільнення 4× | слово «${word}» | прогонів ${runs}`)
for (const k of ['nodes', 'inp', 'delay', 'proc', 'pres', 'nodesAfter']) {
  const xs = rows.map((r) => r[k])
  console.log(k.padEnd(10), 'медіана', +median(xs).toFixed(1), '| від', Math.min(...xs), 'до', Math.max(...xs))
}
```

Команда `node src/lab/f2-d07/batch7.mjs "http://localhost:5231/?v=memo" 5` надрукувала такий підсумок, з якого тут показано заголовок і
чотири рядки з шести:

```text
HeadlessChrome/158.0.8127.88 | http://localhost:5231/?v=memo | уповільнення 4× | слово «склад» | прогонів 5
nodes      медіана 30010 | від 30010 до 30010
inp        медіана 488 | від 440 до 704
proc       медіана 215 | від 209.6 до 263.3
pres       медіана 202 | від 157.7 до 236.7
```

Скрипт `batch7.mjs` п'ять разів викликає `runOnce`. Поле `inp` є найдовшою взаємодією прогону, а поля `proc` і `pres`
є роботою обробників і затримкою до кадру в цій найдовшій взаємодії. Трасування того самого варіанта надрукувало:

```text
HeadlessChrome/158.0.8127.88 | http://localhost:5231/?v=memo | уповільнення 4× | слово «склад»
┌───────────────────────────────────────────┬───────┬───────┐
│ (index)                                   │ мс    │ разів │
├───────────────────────────────────────────┼───────┼───────┤
│ JavaScript: обробники подій і мікрозадачі │ 444.5 │       │
│ перерахунок стилів (UpdateLayoutTree)     │ 3.2   │ 5     │
│ компонування (Layout)                     │ 102.2 │ 8     │
│ підготовка малювання (PrePaint)           │ 176.2 │       │
│ малювання (Paint)                         │ 117.5 │       │
└───────────────────────────────────────────┴───────┴───────┘
```

Зведемо два варіанти поруч.

| Що міряємо | Без `memo` | Рядки в `memo` |
|------------|------------|----------------|
| елементів сторінки до набору | 30 010 | 30 010 |
| INP, медіана п'яти прогонів | 688 мс | 488 мс |
| JavaScript за слово, трасування | 816 мс | 445 мс |
| компонування, підготовка малювання й малювання за слово | близько 441 мс | близько 396 мс |

`memo` зменшив роботу React: React перестав викликати рядки, які не змінилися. Проте INP лишився з оцінкою «потребує
поліпшення», а робота браузера майже не зменшилася. Причина в тому, що `memo` керує лише викликами компонентів. Коли
після літери «к» зникає п'ять тисяч рядків, React однаково мусить видалити з документа п'ять тисяч елементів `<li>`, а
браузер однаково компонує й малює документ, у якому лишилося понад одинадцять тисяч елементів. Саме це має на увазі
картка дня, коли каже, що `memo` цієї роботи не прибирає, бо пропускає лише виклики компонентів.

Звідси висновок дня: якщо час іде на документ, зменшувати треба документ.

## Що винести з частини 1

- Елементи сторінки рахують виразом `document.querySelectorAll('*').length`, а текстові вузли сюди не входять.
- Десять тисяч дешевих рядків дають 30 тисяч елементів і INP із медіаною 688 мс, тобто «погано».
- Навіть коли фільтр нічого не змінив, React викликає кожен рядок, а браузер довго готує кадр для великого документа.
- Трасування ділить час на JavaScript і на компонування, підготовку малювання й малювання. Обидві частини ростуть із
  кількістю елементів.
- `memo` зменшує роботу React, але не роботу браузера, бо документ лишається тим самим великим.
- Якщо час іде на документ, зменшувати треба документ.

## Зупинка після частини 1: перевірте себе

**1. Після літери «с» фільтр лишив усі записи, і React не змінив жодного рядка. Чому взаємодія все одно тривала понад
пів секунди?**

<details><summary>Відповідь</summary>

Фільтр перебрав десять тисяч записів, React викликав десять тисяч рядків, щоб переконатися, що нічого не
змінилося, а браузер готував кадр для документа з тридцятьма тисячами елементів.

</details>

**2. Рядки загорнули в `memo`. Чому робота браузера не зменшилася?**

<details><summary>Відповідь</summary>

`memo` керує лише викликами компонентів. Документ лишився з тими самими тисячами елементів, і браузер однаково
компонує й малює їх.

</details>

**3. Скільки елементів дає список із 3750 рядків по три елементи, якщо решта сторінки має 10?**

<details><summary>Відповідь</summary>

11 260: 3750 × 3 = 11 250 і ще 10.

</details>

## Частина 2 з 3. Віртуалізація з TanStack Virtual

Перша частина показала, що десять тисяч рядків гальмують через розмір документа. Ця частина зменшує документ: у ньому
лишаються лише видимі рядки й трохи запасу. Ви побачите, як бібліотека рахує, які рядки показати, напишете список на
`useVirtualizer` і повторите той самий замір.

## Ідея віртуалізації

Людина бачить в області прокручування 420 пікселів. Рядок має висоту 28 пікселів, тому одночасно видно 420 / 28 = 15
рядків. Решта 9985 рядків стоїть у документі, але їх не видно, і саме на них іде майже вся робота.

**Віртуалізація** списку означає, що в документі стоять лише видимі рядки й кілька рядків запасу вище й нижче, а
замість решти стоїть порожнє місце потрібної висоти. Стара документація React називає цей прийом windowing, від слова
«вікно»: список показує лише ту частину, що потрапляє у видиму область. Бібліотеки називають його virtualization.

Щоб людина не помітила підміни, мають виконуватися три умови.

1. **Смуга прокручування має правильну довжину.** Браузер малює смугу за висотою вмісту. Якщо в документі лише
   двадцять рядків, смуга буде короткою, а прокрутити вдасться лише на 560 пікселів. Тому всередині області
   прокручування стоїть порожній внутрішній елемент такої висоти, яку мав би весь список: 10 000 × 28 = 280 000
   пікселів.
2. **Видимі рядки стоять там, де стояли б у повному списку.** Рядок із номером `i` у повному списку починався б на
   висоті `i × 28`. Віртуалізований рядок отримує `position: absolute`, тобто стоїть не в потоці документа, а там,
   куди його поставлено, і зсув `transform: translateY(...)` на цю висоту.
3. **Після прокручування видимі рядки змінюються.** Область прокручування повідомляє про кожне прокручування подією
   `scroll`, а її властивість `scrollTop` каже, на скільки пікселів вміст прокручено. За цим числом бібліотека рахує,
   які рядки тепер видно, і React показує їх замість старих.

Схема для прокручування на 2800 пікселів:

```text
область прокручування, висота 420 px, scrollTop = 2800
┌──────────────────────────────────────────┐
│ внутрішній елемент, висота 280 000 px    │
│   0 px ... 2660 px: порожньо             │  рядків 0–94 у документі немає
│   2660 px: рядок 95  ┐ запас зверху      │
│   ...                │                   │
│   2772 px: рядок 99  ┘                   │
│   2800 px: рядок 100 ┐ видно людині      │ <- верх видимої області
│   ...                │                   │
│   3192 px: рядок 114 ┘                   │ <- низ видимої області, 3220 px
│   3220 px: рядок 115 ┐ запас знизу       │
│   ...                │                   │
│   3332 px: рядок 119 ┘                   │
│   3360 px ... 280 000 px: порожньо       │  рядків 120–9999 у документі немає
└──────────────────────────────────────────┘
```

Так кількість елементів у документі залежить від висоти області прокручування й запасу, а не від довжини списку.

### Рахуємо, які рядки показати

Тепер подивімося, як це рахує справжня бібліотека. Ядро TanStack Virtual, пакет `@tanstack/virtual-core`, не залежить
від React і браузера. Йому можна передати власні функції замість спостерігачів за елементом, і тоді воно працює в
`node`. Пакет ядра приходить разом із `@tanstack/react-virtual`, тому окремо його ставити не треба. Ось скрипт:

Файл `spa/src/lab/f2-d07/range.mjs`, запуск з теки `spa`: `node src/lab/f2-d07/range.mjs`:

```js
// range.mjs: ядро TanStack Virtual без браузера, які рядки воно покаже при заданому прокручуванні
import { Virtualizer } from '@tanstack/virtual-core'

let report = () => {}
const box = { ownerDocument: { defaultView: {} } } // замість справжнього елемента з прокручуванням

const v = new Virtualizer({
  count: 10000,
  getScrollElement: () => box,
  estimateSize: () => 28,
  overscan: 5,
  observeElementRect: (_, cb) => cb({ width: 600, height: 420 }), // висота видимої області 420 px
  observeElementOffset: (_, cb) => {
    report = cb // запам'ятали, щоб потім «прокрутити»
    cb(0, false)
  },
  scrollToFn: () => {},
  onChange: () => {},
})
v._willUpdate()

function show(label) {
  const items = v.getVirtualItems()
  const first = items[0]
  const last = items.at(-1)
  console.log(
    `${label}: рядків ${items.length}, індекси ${first.index}–${last.index},`,
    `перший start=${first.start}, останній end=${last.end}, getTotalSize=${v.getTotalSize()}`,
  )
}

show('прокручено на 0 px')
report(2800, false)
show('прокручено на 2800 px')
report(2814, false)
show('прокручено на 2814 px')
report(279580, false)
show('прокручено до кінця')
```

Розберемо його.

- Об'єкт `box` удає елемент прокручування. Ядру від нього потрібне лише поле `ownerDocument.defaultView`, тобто вікно,
  якому належить елемент.
- Функція `observeElementRect` у браузері підписується на зміни розміру області. Тут вона одразу каже: ширина 600,
  висота 420.
- Функція `observeElementOffset` у браузері підписується на подію `scroll` і передає ядру `scrollTop`. Тут вона
  запам'ятовує функцію `cb` у змінну `report`, щоб ми могли «прокрутити» викликом `report(2800, false)`. Другий
  аргумент `false` каже, що прокручування вже закінчилося.
- Метод `_willUpdate` у React викликає адаптер бібліотеки після кожного рендеру, а тут ми викликаємо його самі один
  раз. Підкреслення на початку назви означає внутрішній метод, тому в застосунку його самому не викликають.
- `getVirtualItems()` повертає масив рядків, які треба показати. Кожен елемент масиву має поля `index`, `start`,
  `size`, `end` і `key`.

```text
прокручено на 0 px: рядків 20, індекси 0–19, перший start=0, останній end=560, getTotalSize=280000
прокручено на 2800 px: рядків 25, індекси 95–119, перший start=2660, останній end=3360, getTotalSize=280000
прокручено на 2814 px: рядків 26, індекси 95–120, перший start=2660, останній end=3388, getTotalSize=280000
прокручено до кінця: рядків 20, індекси 9980–9999, перший start=279440, останній end=280000, getTotalSize=280000
```

Порахуймо самі кожен рядок виводу.

| Прокручено | Видима область, px | Видимі рядки | Із запасом 5 | Скільки |
|------------|--------------------|--------------|--------------|---------|
| 0 | 0–420 | 0–14 | 0–19, бо вище нульового рядка нічого немає | 20 |
| 2800 | 2800–3220 | 100–114 | 95–119 | 25 |
| 2814 | 2814–3234 | 100–115, верхній і нижній видно частково | 95–120 | 26 |
| 279 580 | 279 580–280 000 | 9985–9999 | 9980–9999, нижче останнього нічого немає | 20 |

Як ядро знаходить перший видимий рядок? Це видно у файлі ядра
`spa/node_modules/@tanstack/virtual-core/dist/esm/index.js`: функція `calculateRangeImpl` спершу шукає двійковим
пошуком рядок, чий початок найближчий до `scrollTop` знизу. **Двійковий пошук** ділить упорядкований масив навпіл,
дивиться в середину й відкидає половину, де відповіді бути не може. На десять тисяч рядків йому вистачає чотирнадцяти
кроків. Потім функція йде від цього рядка вниз, поки кінець рядка менший за `scrollTop + 420`. Так виходить діапазон
видимих рядків. Функція `defaultRangeExtractor` у тому самому файлі додає до нього запас `overscan` з обох боків і
обрізає його межами списку.

Число 279 580 узялося так: прокрутити далі, ніж 280 000 − 420, неможливо, бо тоді під останнім рядком було б порожньо.

Отже, прокручування на 14 пікселів додало один рядок, бо верхній рядок ще частково видно, а знизу вже частково
з'явився наступний. Загальна висота `getTotalSize()` не змінюється, бо всі рядки мають сталу висоту.

## TanStack Virtual у React

TanStack Virtual сама нічого не малює. Сторінка `Introduction` її документації називає бібліотеку headless, тобто
бібліотекою без власної розмітки й стилів: вона лише рахує, які рядки показати й де, а теги пишете ви. Адаптер для
React дає хук `useVirtualizer`. Ось віртуалізований журнал:

Частина файла `spa/src/lab/f2-d07/log/lists.tsx`, окремо не запускається:

```tsx
// TanStack Virtual: у документі стоять лише видимі рядки й запас.
export function VirtualLog({ entries, overscan = 5 }: { entries: LogEntry[]; overscan?: number }) {
  const scrollRef = useRef<HTMLDivElement>(null)
  const virtualizer = useVirtualizer({
    count: entries.length,
    getScrollElement: () => scrollRef.current,
    estimateSize: () => ROW_HEIGHT,
    getItemKey: (index) => entries[index].id,
    overscan,
  })
  return (
    <div ref={scrollRef} style={{ height: VIEW_HEIGHT, overflow: 'auto' }} data-count={entries.length}>
      <ul style={{ height: virtualizer.getTotalSize(), position: 'relative', margin: 0 }}>
        {virtualizer.getVirtualItems().map((item) => (
          <LogRow
            key={item.key}
            entry={entries[item.index]}
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              width: '100%',
              height: item.size,
              transform: `translateY(${item.start}px)`,
            }}
          />
        ))}
      </ul>
    </div>
  )
}
```

Пакет ставлять командою `npm install @tanstack/react-virtual`. Розберемо код по рядках.

- `const scrollRef = useRef<HTMLDivElement>(null)`. Хук потребує самого елемента області прокручування, бо він
  читатиме його `scrollTop` і підписуватиметься на його події. Лекція «Ref» пояснила, що React кладе елемент у
  `scrollRef.current` лише під час коміту, а під час першого рендеру там `null`.
- `count: entries.length`. Скільки рядків у списку загалом. Сторінка `Virtualizer` документації називає це загальною
  кількістю елементів для віртуалізації. Коли фільтр змінює довжину масиву, змінюється й `count`.
- `getScrollElement: () => scrollRef.current`. Тут передано функцію, а не сам елемент. Причина та сама: під час
  першого рендеру елемента ще немає, і документація прямо дозволяє функції повертати `null`. Хук викликає її пізніше,
  у своєму ефекті після коміту, коли `scrollRef.current` уже заповнено.
- `estimateSize: () => ROW_HEIGHT`. Функція отримує індекс рядка й повертає його висоту в пікселях. Якщо висоти рядків
  відомі наперед, вона повертає справжню висоту. Якщо ні, вона повертає оцінку, а справжню висоту бібліотека поміряє,
  про що буде окремий розділ.
- `getItemKey: (index) => entries[index].id`. Функція повертає ключ рядка. Без неї ключем є індекс, і документація
  радить замінювати його на ідентифікатор, унікальний в усьому наборі. Чому це важливо саме для фільтра, пояснено
  нижче.
- `overscan`. Скільки рядків запасу малювати вище й нижче видимої області. Документація каже, що за замовчуванням це
  1, і що більший запас довше рендериться, але рідше показує порожні смуги під час швидкого прокручування.
- `virtualizer.getTotalSize()`. Висота всього списку в пікселях, тобто сума висот усіх рядків. Її ставимо внутрішньому
  елементу, тут `<ul>`, щоб смуга прокручування мала правильну довжину.
- `position: 'relative'` на `<ul>`. Абсолютно поставлені рядки рахують свій зсув від найближчого предка з `position`,
  відмінною від `static`. Без цього рядки рахувалися б від іншого елемента й опинилися б не там.
- `virtualizer.getVirtualItems()`. Масив рядків для показу. Поле `item.index` каже, який запис узяти з масиву, поле
  `item.start` каже, на якій висоті рядок починається, а поле `item.size` дає його висоту.
- `transform: translateY(${item.start}px)`. Зсуває рядок униз на `start` пікселів від верху `<ul>`. Приклад
  документації робить так само. Зсув через `transform` не змінює компонування сусідів, бо рядок стоїть поза потоком
  документа.

Порівняйте з прикладом `Example: react/fixed` з документації. Ось його функція для рядків; розбір читання запускає
цей приклад цілком:

Уривок, окремо не запускається:

```tsx
// Приклад TanStack Virtual, examples/react/fixed/src/main.tsx, MIT
function RowVirtualizerFixed() {
  const parentRef = React.useRef(null)

  const rowVirtualizer = useVirtualizer({
    count: 10000,
    getScrollElement: () => parentRef.current,
    estimateSize: () => 35,
    overscan: 5,
  })

  return (
    <>
      <div
        ref={parentRef}
        className="List"
        style={{
          height: `200px`,
          width: `400px`,
          overflow: 'auto',
        }}
      >
        <div
          style={{
            height: `${rowVirtualizer.getTotalSize()}px`,
            width: '100%',
            position: 'relative',
          }}
        >
          {rowVirtualizer.getVirtualItems().map((virtualRow) => (
            <div
              key={virtualRow.index}
              className={virtualRow.index % 2 ? 'ListItemOdd' : 'ListItemEven'}
              style={{
                position: 'absolute',
                top: 0,
                left: 0,
                width: '100%',
                height: `${virtualRow.size}px`,
                transform: `translateY(${virtualRow.start}px)`,
              }}
            >
              Row {virtualRow.index}
            </div>
          ))}
        </div>
      </div>
    </>
  )
}
```

Будова та сама: область прокручування з висотою, внутрішній елемент висотою `getTotalSize()`, рядки з
`getVirtualItems()`. Різниця в ключі. Приклад бере ключем `virtualRow.index`, і там це безпечно: список ніколи не
змінюється, тому рядок з індексом 7 завжди показує «Row 7». У журналі з фільтром це не так. Після літери «к» запис з
індексом 0 у масиві `entries` вже інший, ніж до неї. Із ключем-індексом React вирішив би, що це той самий рядок, і
передав би йому нові пропси. Для рядка без стану це лише зайві оновлення документа, а для рядка зі станом, наприклад
розгорнутим описом чи позначкою, стан перейшов би до чужого запису. Лекція «Узгодження дерева» пояснила це правило
докладно. Тому ми передаємо `getItemKey`, і поле `item.key` дорівнює `id` запису.

### Що відбувається під час прокручування

Коли людина прокручує, браузер надсилає області подію `scroll`. Спостерігач бібліотеки читає `scrollTop`, ядро
перераховує діапазон, і якщо діапазон змінився, адаптер просить React відрендерити компонент. У коді адаптера, у файлі
`spa/node_modules/@tanstack/react-virtual/dist/esm/index.js`, для цього є лічильник `useReducer`, а рендер він
викликає через `flushSync`, якщо оновлення прийшло з події прокручування. Що робить `flushSync`, пояснила лекція
«Пакетування оновлень»: React виконує рендер і коміт одразу, ще до повернення з функції. Тут це потрібно, щоб нові
рядки з'явилися в тому самому кадрі, що й прокручування, інакше людина на мить побачила б порожню смугу. Сторінка
`React Virtual` описує це опцією `useFlushSync`, яка за замовчуванням дорівнює `true`.

З версії адаптера 3.14 є ще опція `directDomUpdates`. Коли вона ввімкнена, бібліотека сама записує в документ зсув
рядків і висоту внутрішнього елемента, а React рендерить компонент лише тоді, коли змінюється діапазон рядків. Для неї
внутрішній елемент отримує `ref={virtualizer.containerRef}` і не повинен мати власної висоти в `style`. Приклад
`Example: react/dynamic` її вмикає. Сьогодні вона вам не потрібна, але знайте, звідки в прикладі `containerRef`.

Прокручування ми перевірили в безголовому Chrome, бо в jsdom немає компонування й прокручування. Скрипт `explore7.mjs`
ставить `scrollTop` області, чекає два кадри й рахує рядки:

Файл `spa/src/lab/f2-d07/explore7.mjs`:

```js
// Відкриває варіанти списку, прокручує область і друкує, скільки рядків у документі та чи є в ньому запис № 19000.
// Виклик: node explore7.mjs АДРЕСА ВАРІАНТ [ВАРІАНТ ...], наприклад: node src/lab/f2-d07/explore7.mjs http://localhost:5231/ plain virtual
import { evaluate, openPage } from './page7.mjs'

const [base, ...variants] = process.argv.slice(2)

// Прокручує область списку до y пікселів і чекає два кадри, щоб React устиг показати нові рядки.
const scrollTo = (y) => `new Promise((done) => {
  const box = document.querySelector('#root [data-count]')
  ;(box.scrollHeight > box.clientHeight ? box : box.firstElementChild).scrollTop = ${y}
  requestAnimationFrame(() => requestAnimationFrame(done))
})`
const STATE = `JSON.stringify({
  rows: document.querySelectorAll('#root li, #root [role=listitem]').length,
  first: document.querySelector('#root li, #root [role=listitem]').textContent.match(/№ (\\d+)/)[1],
  found: document.body.textContent.includes('запис № 19000'),
  total: document.querySelector('#root ul')?.dataset.total ?? null,
  heights: [...new Set([...document.querySelectorAll('#root li')].map((li) => li.offsetHeight))].sort((a, b) => a - b).join(','),
})`

for (const v of variants) {
  const page = await openPage(`${base}?v=${v}`)
  console.log(v.padEnd(8), 'на початку', await evaluate(page, STATE))
  for (const y of [2800, 251972]) {
    await evaluate(page, scrollTo(y))
    console.log(' '.repeat(8), `scrollTop=${y}`, await evaluate(page, STATE))
  }
  await page.close()
}
```

Команда `node src/lab/f2-d07/explore7.mjs http://localhost:5231/ plain virtual window dynamic` проходить чотири варіанти. Ось дві
сталі скрипту, які прокручують і читають стан:

Частина файла `spa/src/lab/f2-d07/explore7.mjs`, окремо не запускається:

```js
// Прокручує область списку до y пікселів і чекає два кадри, щоб React устиг показати нові рядки.
const scrollTo = (y) => `new Promise((done) => {
  const box = document.querySelector('#root [data-count]')
  ;(box.scrollHeight > box.clientHeight ? box : box.firstElementChild).scrollTop = ${y}
  requestAnimationFrame(() => requestAnimationFrame(done))
})`
const STATE = `JSON.stringify({
  rows: document.querySelectorAll('#root li, #root [role=listitem]').length,
  first: document.querySelector('#root li, #root [role=listitem]').textContent.match(/№ (\\d+)/)[1],
  found: document.body.textContent.includes('запис № 19000'),
  total: document.querySelector('#root ul')?.dataset.total ?? null,
  heights: [...new Set([...document.querySelectorAll('#root li')].map((li) => li.offsetHeight))].sort((a, b) => a - b).join(','),
})`
```

Поле `first` бере номер запису з тексту першого рядка в документі. Запис № 10001 має індекс 0, тому номер мінус 10001
дає індекс. Для варіанта TanStack Virtual скрипт надрукував:

```text
virtual  на початку {"rows":20,"first":"10001","found":false,"total":null,"heights":"28"}
         scrollTop=2800 {"rows":25,"first":"10096","found":false,"total":null,"heights":"28"}
         scrollTop=251972 {"rows":25,"first":"18995","found":true,"total":null,"heights":"28"}
```

Браузер дав ті самі числа, що й ядро в `node`: на початку двадцять рядків, на 2800 пікселях двадцять п'ять, і перший
із них має індекс 10096 − 10001 = 95. Число 251 972 дорівнює 8999 × 28, тобто верх рядка з індексом 8999, і перший
рядок у документі має індекс 8994, на п'ять менше. Поля `found` поки не чіпайте.

## Замір після віртуалізації

Ті самі п'ять прогонів, те саме слово, та сама продакшн-збірка й те саме уповільнення. Змінилася лише адреса сторінки,
тобто варіант списку:

```bash
node src/lab/f2-d07/batch7.mjs "http://localhost:5231/?v=virtual" 5
node src/lab/f2-d07/trace7.mjs "http://localhost:5231/?v=virtual"
```

Перша команда п'ять разів викликає `runOnce` і друкує медіани, друга записує трасування. Слово «склад» і очікувані
3750 записів скрипти беруть за замовчуванням.

```text
HeadlessChrome/158.0.8127.88 | http://localhost:5231/?v=virtual | уповільнення 4× | слово «склад» | прогонів 5
nodes      медіана 70 | від 70 до 70
inp        медіана 32 | від 32 до 40
delay      медіана 1.4 | від 0.7 до 2
proc       медіана 30 | від 28.8 до 32.3
pres       медіана 1.8 | від 0.8 до 7.7
nodesAfter медіана 70 | від 70 до 70
```

Затримка до кадру у вашому запуску може вийти трохи меншою за нуль, і це не помилка скрипту. Браузер округлює
`duration` до 8 мс, як пояснила лекція «`useTransition` і перший замір INP», а `processingStart` і `processingEnd` не
округлює. Коли обробники закінчуються майже перед кадром, їхній точний час буває більшим за округлене число, і різниця
виходить від'ємною.

Двадцять рядків по три елементи й ті самі 10 службових дають 70 елементів. Після набору їх стільки само: у документі
знову двадцять рядків, бо видима область не змінилася. Трасування підтвердило, куди зник час:

```text
HeadlessChrome/158.0.8127.88 | http://localhost:5231/?v=virtual | уповільнення 4× | слово «склад»
┌───────────────────────────────────────────┬───────┬───────┐
│ (index)                                   │ мс    │ разів │
├───────────────────────────────────────────┼───────┼───────┤
│ JavaScript: обробники подій і мікрозадачі │ 129.8 │       │
│ перерахунок стилів (UpdateLayoutTree)     │ 3.5   │ 5     │
│ компонування (Layout)                     │ 7.9   │ 8     │
│ підготовка малювання (PrePaint)           │ 3.2   │       │
│ малювання (Paint)                         │ 4.1   │       │
└───────────────────────────────────────────┴───────┴───────┘
```

| Що міряємо | Повний список | Рядки в `memo` | TanStack Virtual |
|------------|---------------|----------------|------------------|
| елементів сторінки до набору | 30 010 | 30 010 | 70 |
| елементів після слова «склад» | 11 260 | 11 260 | 70 |
| INP, медіана п'яти прогонів | 688 мс, «погано» | 488 мс, «потребує поліпшення» | 32 мс, «добре» |
| JavaScript за слово | 816 мс | 445 мс | 130 мс |
| компонування, підготовка малювання й малювання за слово | близько 441 мс | близько 396 мс | близько 15 мс |

Робота браузера впала майже в тридцять разів, бо в документі тепер у понад чотириста разів менше елементів. JavaScript теж
скоротився, але не до нуля. Фільтр однаково перебирає всі десять тисяч записів на кожну літеру, React однаково
рендерить поле, а віртуалізатор однаково рахує діапазон. Віртуалізація зменшує документ, а не дані.

Зверніть увагу й на те, чого ми тут не робили: тут немає ні переходу, ні відкладеного значення. Вони не потрібні, бо
кожна літера коштує кілька десятків мілісекунд. Якщо рядок дорогий у рендері, як у днях 5 і 6 цієї фази, віртуалізація
й перехід доповнюють одне одного: віртуалізація зменшує кількість рядків, а перехід ставить рендер нижче за клавіші.

## Що винести з частини 2

- Віртуалізація лишає в документі видимі рядки й запас, а решту замінює порожнім внутрішнім елементом повної висоти.
- Рядок ставлять абсолютно й зсувають `translateY` на висоту, де він стояв би в повному списку.
- Ядро знаходить перший видимий рядок двійковим пошуком і додає з обох боків запас `overscan`.
- `useVirtualizer` отримує `count`, функцію `getScrollElement`, `estimateSize`, `overscan` і `getItemKey`, а повертає
  `getVirtualItems()` і `getTotalSize()`.
- Для списку з фільтром ключем має бути `id` запису, а не індекс.
- Після віртуалізації сторінка має 70 елементів, INP падає до 32 мс, а робота браузера майже в тридцять разів. Дані фільтр
  однаково перебирає всі.

## Зупинка після частини 2: перевірте себе

**1. Навіщо внутрішньому елементу висота `getTotalSize()`, якщо в ньому лише двадцять рядків?**

<details><summary>Відповідь</summary>

Браузер малює смугу прокручування за висотою вмісту. Без повної висоти смуга була б короткою, і прокрутити весь список
не вийшло б.

</details>

**2. Чому `getScrollElement` є функцією, а не самим елементом?**

<details><summary>Відповідь</summary>

Під час першого рендеру в `scrollRef.current` ще `null`. Хук викликає функцію пізніше, у своєму ефекті після коміту,
коли елемент уже є.

</details>

**3. Чому в журналі з фільтром не можна брати ключем `item.index`?**

<details><summary>Відповідь</summary>

Після нової літери запис з тим самим індексом уже інший. React вважав би рядок тим самим і передав би йому чужі дані
разом зі станом.

</details>

## Частина 3 з 3. Інші випадки й ціна віртуалізації

Друга частина віртуалізувала список рядків однакової висоти через TanStack Virtual. Остання частина показує ту саму
задачу в `react-window`, рядки різної висоти, зв'язок із React Compiler і ціну віртуалізації: що людина й браузер
втрачають, коли більшої частини списку немає в документі.

## react-window: той самий результат іншим способом

Друга поширена бібліотека, `react-window`, названа на старій сторінці документації React поруч із `react-virtualized`.
Головна відмінність від TanStack Virtual така: `react-window` є готовим компонентом. Ви не пишете область
прокручування й внутрішній елемент, компонент `List` робить їх сам і передає кожному рядку готовий `style`. Ось журнал
на `react-window` 2.5.6 з файла `lists.tsx`:

Частина файла `spa/src/lab/f2-d07/log/lists.tsx`, окремо не запускається:

```tsx
// react-window 2: компонент List сам рахує видимі рядки й сам ставить їм style.
function WindowRow({ index, style, ariaAttributes, entries }: RowComponentProps<{ entries: LogEntry[] }>) {
  const entry = entries[index]
  return (
    <div style={style} {...ariaAttributes}>
      <time>{entry.time}</time> <b>{entry.level}</b> {entry.text}
    </div>
  )
}

export function WindowLog({ entries }: { entries: LogEntry[] }) {
  return (
    <div data-count={entries.length}>
      <List
        rowComponent={WindowRow}
        rowCount={entries.length}
        rowHeight={ROW_HEIGHT}
        rowProps={{ entries }}
        style={{ height: VIEW_HEIGHT }}
      />
    </div>
  )
}
```

- `rowComponent` є компонентом рядка. `List` передає йому `index`, `style` з положенням рядка й `ariaAttributes`, а
  також усе, що лежить у `rowProps`.
- `rowCount` і `rowHeight` відповідають `count` і `estimateSize` у TanStack Virtual. Висота тут може бути числом, бо
  всі рядки однакові.
- `rowProps={{ entries }}` передає рядкам дані. Приклад міграції на версію 2 у журналі змін каже коментарем, що цей
  об'єкт не треба загортати в `useMemo`, бо `List` сам його запам'ятовує. Типи пакета додають, що `List` рендерить
  рядки заново, коли змінюються значення в цьому об'єкті.
- `style={{ height: VIEW_HEIGHT }}` задає висоту списку. Сторінка `Lists: Fixed row heights` попереджає: без явної
  висоти в пікселях список міряє доступне місце батька через `ResizeObserver`, тож батько повинен мати висоту.
- `ariaAttributes` містить `role="listitem"`, `aria-posinset` і `aria-setsize`. Що це дає, пояснено в розділі про ціну
  віртуалізації. Типи пакета радять розгортати ці атрибути на елемент рядка, як зроблено тут.

Ключем рядка `List` бере індекс. Для рядка без стану, як наш, цього досить. Якщо рядки мають стан, версія 2 дає проп
`rowKey`, і типи пакета радять передавати в нього функцію через `useCallback`.

Замір тим самим способом, командою `node src/lab/f2-d07/batch7.mjs "http://localhost:5231/?v=window" 5`. Тут показано заголовок і
два рядки підсумку:

```text
HeadlessChrome/158.0.8127.88 | http://localhost:5231/?v=window | уповільнення 4× | слово «склад» | прогонів 5
nodes      медіана 65 | від 65 до 65
inp        медіана 32 | від 32 до 40
```

У документі вісімнадцять рядків: п'ятнадцять видимих і три запасу, бо `overscanCount` у версії 2 за замовчуванням
дорівнює 3. Скрипт прокручування надрукував для цього варіанта:

```text
window   на початку {"rows":18,"first":"10001","found":false,"total":null,"heights":""}
         scrollTop=2800 {"rows":21,"first":"10098","found":false,"total":null,"heights":""}
         scrollTop=251972 {"rows":21,"first":"18997","found":true,"total":null,"heights":""}
```

На 2800 пікселях перший рядок має індекс 97, тобто 100 − 3. Поле `heights` порожнє, бо рядки тут є елементами `<div>`,
а скрипт міряє лише `<li>`. Обидві бібліотеки дали INP 32 мс з розкидом від 32 до 40 мс, тому сказати, яка
швидша, ці числа не дозволяють.

### Лінія 1.x: `FixedSizeList`

У старих проєктах і статтях ви зустрінете версію 1.x, де той самий список називався `FixedSizeList`. Ось приклад з її
документації:

Уривок, окремо не запускається:

```jsx
// Приклад react-window 1.8.11, website/src/routes/examples/FixedSizeList.js, MIT
import { FixedSizeList as List } from 'react-window';

const Row = ({ index, style }) => (
  <div style={style}>Row {index}</div>
);

const Example = () => (
  <List
    height={150}
    itemCount={1000}
    itemSize={35}
    width={300}
  >
    {Row}
  </List>
);
```

Тут `itemCount` став у версії 2 пропом `rowCount`, `itemSize` став `rowHeight`, компонент рядка передавався як дитина,
а не пропом `rowComponent`, а дані йшли через проп `itemData`, а не `rowProps`. Висота й ширина у версії 1 були
обов'язковими. Ми цей приклад не запускали.

| | TanStack Virtual | `react-window` 2 |
|-|------------------|------------------|
| що дає бібліотека | хук, який рахує рядки; розмітку пишете ви | готовий компонент `List` з областю прокручування |
| кількість і висота | `count`, `estimateSize` | `rowCount`, `rowHeight` |
| запас за замовчуванням | `overscan: 1` | `overscanCount: 3` |
| ключ рядка | індекс або `getItemKey` | індекс або `rowKey` |
| рядки різної висоти | `measureElement` | хук `useDynamicRowHeight` |
| прокручування всієї сторінки | `useWindowVirtualizer` | проп `scrollElement="window"` |
| інші фреймворки | Vue, Svelte, Solid, Lit, Angular | лише React |

## Рядки різної висоти

Досі всі рядки мали 28 пікселів. Тепер уявіть, що текст запису довгий і переноситься на кілька рядків тексту. Висоту
такого рядка не знає ніхто, поки браузер його не скомпонує: вона залежить від шрифту, ширини області й самого тексту.

TanStack Virtual розв'язує це так. Функція `estimateSize` дає оцінку для рядків, яких ще ніхто не бачив. Коли рядок
з'являється в документі, бібліотека міряє його справжню висоту, запам'ятовує її й перераховує положення всіх рядків
нижче. Щоб бібліотека могла міряти, рядок отримує два атрибути:

Частина файла `spa/src/lab/f2-d07/log/lists.tsx`, окремо не запускається:

```tsx
// Рядки різної висоти: справжню висоту кожного рядка бібліотека міряє після показу.
export function DynamicLog({ entries }: { entries: LogEntry[] }) {
  const scrollRef = useRef<HTMLDivElement>(null)
  const virtualizer = useVirtualizer({
    count: entries.length,
    getScrollElement: () => scrollRef.current,
    estimateSize: () => ROW_HEIGHT,
    getItemKey: (index) => entries[index].id,
    overscan: 5,
  })
  return (
    <div ref={scrollRef} style={{ height: VIEW_HEIGHT, width: 360, overflow: 'auto' }} data-count={entries.length}>
      <ul data-total={virtualizer.getTotalSize()} style={{ height: virtualizer.getTotalSize(), position: 'relative', margin: 0 }}>
        {virtualizer.getVirtualItems().map((item) => (
          <li
            key={item.key}
            data-index={item.index}
            ref={virtualizer.measureElement}
            style={{ position: 'absolute', top: 0, left: 0, width: '100%', transform: `translateY(${item.start}px)` }}
          >
            <time>{entries[item.index].time}</time> {entries[item.index].text.repeat(1 + (item.index % 3))}
          </li>
        ))}
      </ul>
    </div>
  )
}
```

- `ref={virtualizer.measureElement}`. Тут у `ref` передано функцію, а не об'єкт. Лекція «Ref» пояснила, що React
  викликає таку функцію з елементом після коміту. Метод `measureElement` міряє елемент і, за кодом ядра, стежить за
  ним через `ResizeObserver`, тому зміна висоти пізніше теж буде врахована.
- `data-index={item.index}`. За цим атрибутом бібліотека дізнається, якому рядку належить поміряний елемент. Сторінка
  `Virtualizer` у розділі `measureElement` прямо вимагає його.
- У `style` немає `height`. Висоту тепер визначає вміст, а не бібліотека.
- Атрибут `data-total` потрібен лише скрипту заміру, щоб прочитати `getTotalSize()`.
- Текст повторено один, два або три рази залежно від індексу, а ширину області звужено до 360 пікселів, щоб рядки
  справді мали різну висоту.

Ось що надрукував скрипт прокручування для цього варіанта:

```text
dynamic  на початку {"rows":14,"first":"10001","found":false,"total":"280428","heights":"19,38,57,76"}
         scrollTop=2800 {"rows":19,"first":"10080","found":false,"total":"281049","heights":"19,38,57,76"}
         scrollTop=251972 {"rows":19,"first":"18957","found":false,"total":"281670","heights":"19,38,57,76"}
```

Справжні висоти рядків вийшли 19, 38, 57 і 76 пікселів, тобто від одного до чотирьох рядків тексту, а оцінка була 28.
Тепер прочитайте поле `total`. На початку загальна висота дорівнювала 280 428 пікселям, хоча за оцінкою мала бути
280 000: бібліотека поміряла показані рядки, і вони разом виявилися на 428 пікселів вищими за оцінку. Після кожного
прокручування поміряних рядків ставало більше, і висота росла: 281 049, потім 281 670. Отже, поки людина прокручує,
смуга прокручування трохи змінює довжину, а положення рядків нижче поміряних зсувається. Тому на 251 972 пікселях
перший рядок має індекс 8956, а не 8994, як у списку зі сталою висотою: рядки вище стали вищими.

Звідси дві поради документації. Сторінка `Virtualizer` у розділі `estimateSize` радить, якщо ви міряєте рядки,
оцінювати найбільшу можливу висоту, бо тоді початкові положення будуть точнішими. А сторінка `Lists: Dynamic row
heights` `react-window` попереджає, що поміряні висоти менш ефективні, ніж відомі наперед, і радить задавати висоти
самим, коли їх можна порахувати. Хук `useDynamicRowHeight` у `react-window` робить те саме, що `measureElement`:
передаєте його результат у `rowHeight`, і `List` міряє рядки сам.

## React Compiler і `useVirtualizer`

Лінтер шаблону проєкту має правила `eslint-plugin-react-hooks`, які перевіряють код тими самими правилами, що й React
Compiler. Ми запустили його на файлі з `useVirtualizer`:

```bash
npx eslint src/lab/f2-d07/log/lists.tsx
```

Він надрукував таке:

```text
src/lab/f2-d07/log/lists.tsx
   46:23  warning  Compilation Skipped: Use of incompatible library

This API returns functions which cannot be memoized without leading to stale UI. To prevent this, by default React Compiler will skip memoizing this component/hook. However, you may see issues if values from this API are passed to other components/hooks that are memoized.

src/lab/f2-d07/log/lists.tsx:46:23
  44 | export function VirtualLog({ entries, overscan = 5 }: { entries: LogEntry[]; overscan?: number }) {
  45 |   const scrollRef = useRef<HTMLDivElement>(null)
> 46 |   const virtualizer = useVirtualizer({
     |                       ^^^^^^^^^^^^^^ TanStack Virtual's `useVirtualizer()` API returns functions that cannot be memoized safely
  47 |     count: entries.length,
  48 |     getScrollElement: () => scrollRef.current,
  49 |     estimateSize: () => ROW_HEIGHT,  react-hooks/incompatible-library
```

Тут показано попередження для `VirtualLog`. Таке саме лінтер надрукував для `DynamicLog`. Правило називається
`react-hooks/incompatible-library`. Сторінка цього правила в документації React пояснює: деякі бібліотеки повертають
об'єкт, який змінюється всередині, а не замінюється новим. Об'єкт `virtualizer` якраз такий: між рендерами це той
самий об'єкт, а `getVirtualItems()` повертає щоразу нові рядки. Якби компілятор запам'ятав результат за тим самим
об'єктом, список перестав би оновлюватися під час прокручування. Тому компілятор пропускає компонент, у якому
викликано `useVirtualizer`, і не додає в нього автоматичної мемоізації.

Для вас це означає дві речі. Попередження не є помилкою, і код працює. Але якщо ви покладалися на те, що React
Compiler сам загорне повільні частини цього компонента в мемоізацію, тут він цього не зробить. Тримайте компонент із
віртуалізатором невеликим, а дорогі частини виносьте в окремі компоненти.

## Ціна віртуалізації

### Пошук браузера

Пошук на сторінці, який відкриває `Ctrl+F`, шукає текст у документі. Віртуалізація прибирає з документа рядки, яких не
видно, тому пошук браузера їх не знаходить. Ми не могли перевірити це вікном пошуку, бо в безголовому Chrome його
немає. Перевірити вдалося інше: чи є текст невидимого рядка в документі. Поле `found` у скрипті прокручування шукало
рядок «запис № 19000», тобто запис з індексом 8999. Ось цей рядок зі скрипту `explore7.mjs`, показаного вище:

Частина файла `spa/src/lab/f2-d07/explore7.mjs`, окремо не запускається:

```js
  found: document.body.textContent.includes('запис № 19000'),
```

Властивість `textContent` дає весь текст елемента разом з текстом нащадків, а метод `includes` каже, чи є в ньому
заданий шматок. Скрипт надрукував:

```text
plain    на початку {"rows":10000,"first":"10001","found":true,"total":null,"heights":"19"}
virtual  на початку {"rows":20,"first":"10001","found":false,"total":null,"heights":"28"}
         scrollTop=251972 {"rows":25,"first":"18995","found":true,"total":null,"heights":"28"}
```

Тут показано по рядку з виводу для повного списку й двох станів віртуалізованого. У повному списку текст є завжди. У
віртуалізованому його немає, поки людина не прокрутить до цього місця, і щойно рядок з'явився в документі, текст
знайшовся. Отже, людина, яка натисне `Ctrl+F` і введе «19000», нічого не знайде, хоча запис існує. Те, що вікно пошуку
браузера поводиться саме так, ми виводимо з того, що тексту немає в документі, а не з запуску.

Що з цим робити. У журналі й довіднику вже є власне поле пошуку, і воно шукає в даних, а не в документі. Його й треба
показати людині помітно. Якщо пошук браузера обов'язковий, а рядків кілька сотень, віртуалізація не годиться. Тоді
можна залишити рядки в документі й дати браузерові пропускати роботу з невидимими. Для цього є властивість CSS
`content-visibility: auto`. Сторінка MDN каже, що з таким значенням браузер пропускає вміст, який не стосується
людини, але вміст лишається доступним для пошуку на сторінці й для переходу клавішею Tab. Стаття web.dev теж її
радить. Кількості елементів вона не зменшує, і ми її не міряли. Перш ніж обрати її заради пошуку, згадайте про Safari:
за таблицею сумісності MDN, до версії 26 він підтримував властивість лише частково, і пошук на сторінці пропущеного
вмісту не знаходив.

### Доступність

Програма читання з екрана, якою користуються незрячі люди, оголошує, скільки пунктів у списку. Сторінка MDN про
атрибут `aria-setsize` пояснює, що браузер рахує пункти за тими, що є в документі, тому для віртуалізованого списку з
двадцяти рядків він скаже «двадцять пунктів». Атрибути `aria-setsize` і `aria-posinset` кажуть справжню кількість і
справжній номер пункту. `react-window` 2 дає їх рядку сам у пропі `ariaAttributes`, а з TanStack Virtual їх ставите
ви.

### Обмеження верстки

Віртуалізація вимагає області прокручування з відомою висотою, абсолютно поставлених рядків і внутрішнього елемента з
`position: relative`. Рядки стоять поза потоком документа, тому звичні прийоми верстки, де рядки впливають один на
одного, тут не працюють. З тієї самої причини, з якої їх не бачить пошук, друк сторінки покаже лише рядки, які є в
документі. Друку ми не перевіряли. Для прокручування всієї сторінки, а не окремої області, TanStack Virtual має
окремий хук `useWindowVirtualizer`.

### Короткий список

Картка дня застерігає від віртуалізації короткого списку. Ми поміряли журнал на п'ятдесят записів, адреса `?n=50`.
Слово «склад» лишає з них вісімнадцять, тому останнім аргументом скрипту стоїть очікувана кількість записів 18:

```bash
node src/lab/f2-d07/batch7.mjs "http://localhost:5231/?v=plain&n=50" 5 склад 18
node src/lab/f2-d07/batch7.mjs "http://localhost:5231/?v=virtual&n=50" 5 склад 18
```

```text
HeadlessChrome/158.0.8127.88 | http://localhost:5231/?v=plain&n=50 | уповільнення 4× | слово «склад» | прогонів 5
nodes      медіана 160 | від 160 до 160
inp        медіана 24 | від 24 до 32
HeadlessChrome/158.0.8127.88 | http://localhost:5231/?v=virtual&n=50 | уповільнення 4× | слово «склад» | прогонів 5
nodes      медіана 70 | від 70 до 70
inp        медіана 24 | від 16 до 32
```

Повний список на п'ятдесят записів має 160 елементів, віртуалізований 70. Медіани INP однакові, 24 мс, а розкиди, від
24 до 32 мс і від 16 до 32 мс, перекриваються, тож обидва числа мають оцінку «добре». Виграшу людина не відчує, а
ціну, описану вище, ви платите повністю: пошук браузера, доступність, обмеження верстки й компонент, який React
Compiler пропускає. Тому віртуалізують лише після заміру, коли список має сотні чи тисячі рядків і час справді йде на
документ.

## Орієнтир для практики

Практику ми теж прогнали, щоб перевірити картку. Довідник мав 10 000 відділень, рядок був одним елементом `<li>` без
функції `slowScore`, а набирали ми слово «львів», як у днях 5 і 6 цієї фази. Продакшн-збірка, Chrome без вікна,
уповільнення в чотири рази, п'ять прогонів. До віртуалізації сторінка мала 10 013 елементів, а INP мав медіану 368 мс.
Після віртуалізації сторінка мала 39 елементів, а INP 24 мс. Сторінка цього запуску мала на кілька службових елементів
менше, ніж сторінка заміру з вашої практики, де ми налічили 10 020 елементів до віртуалізації й 45 після неї.
Мілісекунди у вас теж будуть іншими, бо інший комп'ютер. Порядок має бути той самий: кількість елементів падає з
десяти тисяч до кількох десятків, а INP переходить в оцінку «добре».

Чому рядок без `slowScore`. Якби кожен рядок, як у днях 5 і 6 цієї фази, коштував одну мілісекунду з уповільненням,
повний список на десять тисяч рядків рендерився б близько десяти секунд на кожну літеру. Такий замір показав би ціну
обчислень у рендері, яку ті дні вже міряли, а не ціну документа.

## Дві пари чисел у журналі

Журнал вимірів, який ви завели в темі «Збірка, перший викот і журнал вимірів», отримує сьогодні два рядки. Колонки
журналу ті самі, а кількість елементів стоїть у колонці «Що змінили», бо окремої колонки для неї немає. У практиці
рядки складає ваша функція `journalRow`, а друкує команда `print-rows`, тому їхній текст трохи інший. Ось рядки для
нашого журналу складу, які ми записали самі:

```text
| дата | Журнал складу, 10 000 записів, «склад», літера кожні 150 мс; 30 010 елементів; продакшн, 4×, onINP | — | 688 мс | — | — |
| дата | Те саме, useVirtualizer, overscan 5; 70 елементів | — | 32 мс | — | — |
```

Заміри для цих рядків ви вже зробили в практиці частин 1 і 2. Порядок дій у них той самий, що в днях 5 і 6 цієї фази:
зібрати сторінку, відкрити її через `vite preview`, увімкнути уповільнення в чотири рази, порахувати елементи в
консолі, набрати те саме слово в тому самому темпі кілька разів і взяти медіану. Окремо перевірте очима те, чого числа
не бачать: під час прокручування рядки з'являються без порожніх смуг, а смуга прокручування має таку саму довжину, як
у повного списку.

## Типові хибні уявлення

**«Якщо рядок дешевий, довгий список не гальмує».** Рядок нашого журналу нічого не рахував, а INP повного списку був
688 мс. Час ішов на виклик десяти тисяч компонентів і на компонування й малювання тридцяти тисяч елементів.

**«`memo` на рядку розв'язує проблему довгого списку».** `memo` зменшив JavaScript із 816 до 445 мс за слово, але INP
лишився 488 мс, а робота браузера майже не змінилася. `memo` пропускає виклики компонентів, але не прибирає елементів із
документа.

**«Віртуалізація прискорює фільтр».** Фільтр однаково перебирає всі записи. Віртуалізація зменшує лише кількість
рядків у документі: зі слова «склад» лишилося 3750 записів, а в документі двадцять рядків.

**«Ключем можна взяти `item.index`, як у прикладі документації».** У списку, який змінюється фільтром, індекс 0 після
кожної літери означає інший запис. Ключем має бути ідентифікатор запису через `getItemKey`.

**«Більший `overscan` завжди краще».** Запас зменшує порожні смуги під час швидкого прокручування, але кожен рядок
запасу є ще трьома елементами в документі й ще одним викликом компонента. На 2800 пікселях запас 5 дав двадцять п'ять
рядків замість п'ятнадцяти видимих.

**«`estimateSize` має бути точним, інакше нічого не працює».** Для рядків різної висоти це оцінка: бібліотека міряє
справжню висоту й виправляє положення. Ціна неточності в тому, що загальна висота росте під час прокручування, як
показали числа 280 428, 281 049 і 281 670.

**«Віртуалізація нічого не забирає в людини».** Вона забирає пошук браузера `Ctrl+F` по невидимих рядках, правильну
кількість пунктів для програм читання з екрана без додаткових атрибутів і друк усього списку.

## Як це проявиться далі в React

- **День «`<Suspense>` і межі помилок».** Віртуалізований список часто вантажить дані частинами, коли людина доходить
  до кінця. Поки частина вантажиться, показують запасний вміст, і саме цим займається `<Suspense>`.
- **Фаза 3, день «Маршрути».** Довгий список зазвичай живе на окремій сторінці застосунку. Коли людина повертається на
  нього, вона чекає побачити те саме місце, тому положення прокручування доведеться зберігати й відновлювати, а
  віртуалізатор має для цього метод `scrollToIndex` і опцію `initialOffset`.
- **Таблиці.** Сторінка `Introduction` TanStack Virtual каже, що два віртуалізатори, по рядках і по стовпцях, дають
  сітку. Так будують таблиці з тисячами рядків і стовпців.

## Перевірте себе

**1. Сторінка має список на п'ять тисяч рядків, кожен рядок дешевий. Колега каже, що проблеми немає, бо рядок нічого
не рахує. Які два числа ви поміряєте і де шукатимете час?**

<details><summary>Відповідь</summary>

Кількість елементів через `document.querySelectorAll('*').length` і INP набору чи клацання на продакшн-збірці з
уповільненням процесора. Час шукатиму у двох місцях: у роботі обробників, де React викликає тисячі компонентів, і в
затримці до кадру, де браузер компонує й малює весь документ. У нашому журналі на десять тисяч записів затримка до
кадру першої літери була 374 мс, хоча список не змінився.

</details>

**2. Чому `memo` на рядку зменшив INP з 688 до 488 мс, але не до 32 мс, як віртуалізація?**

<details><summary>Відповідь</summary>

`memo` дозволив React не викликати рядки, чиї пропси не змінилися, тому JavaScript за слово впав із 816 до 445 мс. Але
коли фільтр прибирає тисячі записів, React однаково видаляє тисячі елементів із документа, а браузер однаково компонує
й малює документ з одинадцятьма тисячами елементів. Цю роботу прибирає лише менший документ.

</details>

**3. Область прокручування має висоту 600 пікселів, рядок 30 пікселів, список 2000 рядків, `overscan` дорівнює 3.
Скільки рядків стоїть у документі, коли людина прокрутила на 3000 пікселів, і яку висоту має внутрішній елемент?**

<details><summary>Відповідь</summary>

Видимі рядки займають 3000–3600 пікселів, тобто рядки з індексами від 100 до 119, двадцять рядків. Запас додає по три
з кожного боку: індекси від 97 до 122, двадцять шість рядків. Внутрішній елемент має висоту 2000 × 30 = 60 000
пікселів.

</details>

**4. Навіщо `getScrollElement` є функцією, а не самим елементом?**

<details><summary>Відповідь</summary>

Під час першого рендеру React ще не створив елемент області прокручування, і `scrollRef.current` дорівнює `null`. Хук
викликає функцію пізніше, у своєму ефекті після коміту, коли елемент уже лежить у ref. Документація дозволяє функції
повертати `null`, поки елемента немає.

</details>

**5. У прикладі `react/fixed` ключем рядка є `virtualRow.index`. Чому у списку з фільтром так робити не варто?**

<details><summary>Відповідь</summary>

У фільтрованому списку той самий індекс після кожної літери означає інший запис. Із ключем-індексом React вважатиме
рядок тим самим і передасть йому інші пропси, а стан рядка, якщо він є, перейде до чужого запису. Ключ має бути
ідентифікатором запису, і для цього `useVirtualizer` має опцію `getItemKey`.

</details>

**6. Рядки журналу мають різну висоту. Що треба додати до рядка, щоб TanStack Virtual поміряла його, і що станеться з
загальною висотою під час прокручування?**

<details><summary>Відповідь</summary>

Рядку треба передати `ref={virtualizer.measureElement}` і `data-index={item.index}`, а з `style` прибрати сталу
висоту. Бібліотека міряє кожен показаний рядок, запам'ятовує висоту й перераховує положення рядків нижче. Тому
загальна висота `getTotalSize()` змінюється, поки людина прокручує. Під час прокручування журналу складу вона росла
так: 280 428 пікселів, потім 281 049, потім 281 670.

</details>

**7. Список має п'ятдесят рядків, і колега хоче його віртуалізувати «про запас». Що ви відповісте з числами?**

<details><summary>Відповідь</summary>

На п'ятдесяти записах повний список мав 160 елементів, віртуалізований 70, а медіана INP в обох була 24 мс з
оцінкою «добре». А ціна
лишається: пошук браузера `Ctrl+F` не знаходить невидимих рядків, програмі читання з екрана потрібні `aria-setsize` і
`aria-posinset`, верстка обмежена, а React Compiler пропускає компонент із `useVirtualizer`. Віртуалізувати варто
після заміру, який показує, що час іде на документ.

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| віртуалізація, windowing | спосіб показувати в документі лише видимі рядки списку й невеликий запас |
| область прокручування | елемент зі сталою висотою й `overflow: auto`, усередині якого прокручується вміст |
| внутрішній елемент | порожній елемент висотою всього списку, який дає смузі прокручування правильну довжину |
| `scrollTop` | на скільки пікселів прокручено вміст області |
| запас, overscan | рядки вище й нижче видимої області, які малюють наперед |
| `estimateSize` | функція, яка повертає висоту рядка або її оцінку |
| `getTotalSize()` | висота всього списку в пікселях |
| `getVirtualItems()` | масив рядків для показу з полями `index`, `start`, `size`, `end`, `key` |
| `measureElement` | метод, який міряє справжню висоту показаного рядка |
| headless | бібліотека, яка рахує, але не дає власної розмітки й стилів |
| елемент і вузол | елемент є тегом у документі; вузол є будь-яким об'єктом дерева, зокрема текстом і коментарем |
| підготовка малювання, PrePaint | крок браузера між компонуванням і малюванням, на якому він обходить дерево елементів |
| трасування | журнал усіх задач головного потоку, який Chrome записує для вкладки Performance |
| `content-visibility: auto` | властивість CSS, з якою браузер пропускає роботу з невидимим вмістом, не видаляючи його |
| `aria-setsize`, `aria-posinset` | атрибути, які кажуть програмі читання з екрана справжню кількість пунктів і номер пункту |

## Що читати далі

- [Розбір читання до цього дня](../reading/f2-d07-reading.md): що саме написано на сторінках TanStack Virtual,
  `react-window`, старої документації React і web.dev і де що шукати.
- Optimizing Performance, розділ «Virtualize Long Lists»: стара документація React 16–18, коротка порада
  віртуалізувати довгі списки.
- TanStack Virtual, сторінки Introduction, React Virtual і Virtualizer: будова бібліотеки й усі опції.
- react-window, сторінки Lists: Fixed row heights і Lists: Dynamic row heights: компонент `List` версії 2.
- How large DOM sizes affect interactivity, and what you can do about it: стаття web.dev про те, як розмір документа
  впливає на INP.
- content-visibility: сторінка MDN про властивість, яка лишає вміст у документі, але пропускає роботу з ним.

---

Лекцію написано для цього плану. Вона спирається на документацію TanStack Virtual і `react-window` разом із кодом
їхніх прикладів під ліцензією MIT, на стару документацію React, на документацію React про правила лінтера, на статтю
web.dev про розмір документа, на сторінки MDN про `content-visibility` і `aria-setsize`, а також на власне читання
вихідного коду пакетів `@tanstack/virtual-core` 3.20.0 і `@tanstack/react-virtual` 3.14.34, яке може не збігтися з
іншими версіями. Прозу документації переказано своїми словами, а права на ці тексти належать їхнім авторам.
