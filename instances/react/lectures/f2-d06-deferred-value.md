# Лекція. Фаза 2, день 6. `useDeferredValue`

Учора поле перестало гальмувати, коли ви перенесли оновлення списку в перехід. Для цього знадобилася функція `set`
того стану, від якого залежить список. Часто такої функції у вас немає: значення приходить у ваш компонент пропсом від
батька або повертається з чужого хука. Сьогодні ви побачите хук `useDeferredValue`, який дає той самий результат без
доступу до `set`, і поміряєте третє число INP. Скільки займає кожна частина, сказано в розділі «Як читати цю лекцію».

Числа в лекції отримано тим самим способом, що й учора: React 19.3.1, Vite 8.3.6, браузер `chrome-headless-shell`
версії 158, тобто Chromium без вікна, на одному ноутбуці під WSL. Літери набирали
справжні події клавіатури, які скрипт надсилав командою протоколу інструментів розробника `Input.dispatchKeyEvent`, а
процесор уповільнювала команда `Emulation.setCPUThrottlingRate` у чотири рази. Якщо біля числа не сказано іншого, його
отримано на збірці для профілювання (`vite build --mode profile`), і це медіана кількох прогонів, а скільки їх було,
сказано біля кожної таблиці. Вікна Chrome DevTools ми не відкривали. Числа цієї лекції не порівнюйте напряму з
учорашніми, бо об'єкт інший.

Практика дня переробляє ваш учорашній список. Щоб не показувати розв'язку, лекція бере інший об'єкт: аркуш зразків
шрифту.

Приклади цієї лекції можна запустити самому. Вони лежать у теці `spa/src/lab/f2-d06/`. Сама тека є сторінкою для
браузера: у ній лежать `index.html` і `main.tsx`, а дані, аркуш, панелі й редактор лежать у підтеці `specimens/`.
Параметр адреси `?v=` обирає варіант панелі. Скрипти `type.mjs` і `initial.mjs` виконує Node, і їм потрібен Chrome,
запущений із відкритим протоколом інструментів розробника, як пояснила вчорашня лекція. Над кожним прикладом стоїть
команда, яка його запускає, і тека, з якої її виконують. Тека дослідів потрібна в обох частинах лекції, тому після
частини 1 її ще не видаляйте. Практиці частини 1 вона не заважає: практика лежить в іншій теці,
`spa/src/lessons/f2-d06/`, і лінтер перевіряє лише ту теку. Команда `tsc` перевіряє весь `spa/src`, тому файли
дослідів зберігайте цілими. Частина прикладів навмисно порушує правила. Тому перед практикою частини 2, коли лекцію й
розбір читання вже прочитано, видаліть теку командою `rm -r src/lab/f2-d06` з теки `spa`: разом із нею зникнуть і теки
збірок усередині.

Спершу створіть у цій теці всі файли, які показує лекція: `lab.config.ts`, `index.html`, `main.tsx`, п'ять файлів у
`specimens/` і скрипт `type.mjs` стоять у частині 1, а `initial.mjs` у частині 2. Збірку для профілювання й
продакшн-збірку лабораторії дають такі команди, з теки `spa`. Налаштування лабораторії такі самі, як учора:

```bash
npx vite build src/lab/f2-d06 --config src/lab/f2-d06/lab.config.ts --mode profile --outDir dist-p
npx vite preview src/lab/f2-d06 --config src/lab/f2-d06/lab.config.ts --outDir dist-p --port 5221
npx vite build src/lab/f2-d06 --config src/lab/f2-d06/lab.config.ts --outDir dist-prod
npx vite preview src/lab/f2-d06 --config src/lab/f2-d06/lab.config.ts --outDir dist-prod --port 5222
```

Команда `vite preview` не закінчується сама: вона займає термінал, поки ви не натиснете Ctrl+C. Тому потрібні три
термінали: в одному працює Chrome, у другому `vite preview`, а в третьому ви запускаєте скрипти. Дві команди
`vite preview` водночас не запускайте. Нові версії Vite (у нас 8.4.6) бачать, що перегляд цього проєкту вже працює, і
друга команда зупиняється з помилкою `Found another Vite preview process for this project`. Майже всі числа лекції
взято зі збірки для профілювання, тобто з адреси з портом 5221. Коли дійдете до продакшн-збірки, зупиніть перший
перегляд і запустіть другий, з портом 5222.

Файл `spa/src/lab/f2-d06/lab.config.ts`:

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

Файл `spa/src/lab/f2-d06/index.html`:

```html
<!doctype html>
<div id="root"></div>
<script type="module" src="./main.tsx"></script>
```

Файл `main.tsx` огортає редактор у `<Profiler>` і ставить двох спостерігачів, як учора: записи браузера про події
складаються в масив `window.__events`, а зміни атрибута `data-phrase` аркуша в масив `window.__phrases`. Початкову
фразу й варіант панелі редактор отримує з адреси сторінки:

Файл `spa/src/lab/f2-d06/main.tsx`:

```tsx
import { Profiler, type ProfilerOnRenderCallback } from 'react'
import { createRoot } from 'react-dom/client'
import { counters } from './specimens/counters'
import { PhraseEditor, type Variant } from './specimens/Editor'

declare global {
  interface Window {
    __counters: typeof counters
    __events: { name: string; interactionId: number; startTime: number; processingStart: number; processingEnd: number; duration: number }[]
    __phrases: { phrase: string; changed: number; frame: number }[]
    __typingStart: number
  }
}
window.__counters = counters

// Записи браузера про події, як у лекції «useTransition і перший замір INP».
window.__events = []
new PerformanceObserver((list) => {
  for (const e of list.getEntries() as PerformanceEventTiming[]) {
    if (e.interactionId === 0) continue
    const { name, interactionId, startTime, processingStart, processingEnd, duration } = e
    window.__events.push({ name, interactionId, startTime, processingStart, processingEnd, duration })
  }
}).observe({ type: 'event', durationThreshold: 16, buffered: true })

// Коли аркуш у документі справді змінився і коли після цього настав наступний кадр.
window.__phrases = []
new MutationObserver((records) => {
  for (const record of records) {
    const row = { phrase: (record.target as HTMLElement).dataset.phrase ?? '', changed: performance.now(), frame: 0 }
    window.__phrases.push(row)
    requestAnimationFrame(() => {
      const channel = new MessageChannel()
      channel.port1.onmessage = () => {
        row.frame = performance.now()
      }
      channel.port2.postMessage(null)
    })
  }
}).observe(document.getElementById('root')!, { subtree: true, attributes: true, attributeFilter: ['data-phrase'] })

const onRender: ProfilerOnRenderCallback = (_id, phase, actual) => {
  counters.renderMs.push({ phase, actual, at: performance.now() })
}

const params = new URLSearchParams(window.location.search)
const variant = params.get('v') ?? 'urgent'

createRoot(document.getElementById('root')!).render(
  <Profiler id="screen" onRender={onRender}>
    <PhraseEditor variant={variant as Variant} initial={params.get('phrase') ?? ''} />
  </Profiler>,
)
```

**Після лекції ви зможете пояснити:**

- чому перехід неможливий, коли значення приходить пропсом, і що тоді робить `useDeferredValue`;
- з якими значеннями React викликає компонент під час одного оновлення і чому таких викликів два;
- чому фоновий рендер переривається так само, як перехід, і як це побачити лічильником;
- навіщо повільній частині `memo` і що стається без нього;
- як показати напівпрозорістю, що дані застаріли;
- чим відкладене значення відрізняється від debounce і throttle;
- що дає параметр `initialValue` з React 19;
- коли брати перехід, а коли відкладене значення.

## Як читати цю лекцію

Лекція довга, тому її поділено на дві частини. Кожна частина розрахована на один підхід. Між частинами можна
зупинитися на годину чи на день: кожна наступна починає з кількох речень про те, що з попередніх для неї потрібне.
Перша частина закінчується розділом «Що винести з частини» з кількома твердженнями, які варто забрати з собою, і
короткою зупинкою із запитаннями лише за цією частиною. Друга частина закінчується запитаннями за всю лекцію.

Час у таблиці пораховано за обсягом тексту, по тисячі символів за хвилину, з округленням до п'яти хвилин угору. У час
першої частини входить вступ лекції і цей розділ, у час другої розділи від «Перевірте себе» до кінця. Запуск коду з
лекції іде понад цей час.

| Частина | Назва | Про що вона | Час | Що ви вмієте після неї |
|---|---|---|---|---|
| 1 | Відкладене значення і як воно працює | значення, яке приходить пропсом; як ми міряли; що робить `useDeferredValue`; два виклики на одну літеру; що робить React усередині; фоновий рендер переривається; третє число INP | 35 хвилин | відкласти значення з пропса хуком `useDeferredValue` і пояснити лічильниками, чому поле перестало гальмувати |
| 2 | Межі хука й порівняння з іншими способами | чому без `memo` користі немає; напівпрозорість застарілих даних; коли перехід, а коли відкладене значення; відмінності від debounce і throttle; параметр `initialValue`; ще три застереження; третє число в журналі; запитання за всю лекцію | 30 хвилин | вибрати між переходом, відкладеним значенням і debounce та показати застарілі дані напівпрозорістю |

**Разом на всю лекцію:** 65 хвилин.

## Частина 1 з 2. Відкладене значення і як воно працює

Ця частина починає з аркуша зразків шрифту, панель якого отримує фразу пропсом і тому не може скористатися переходом.
Ви побачите, що робить хук `useDeferredValue`, з якими значеннями React викликає панель на кожну літеру і як фоновий
рендер переривається так само, як учорашній перехід.

## Значення, яке ви не змінюєте

Видавництво робить сторінку вибору шрифту. Угорі є поле, куди людина вводить фразу. Нижче стоїть аркуш із трьохсот
зразків: кожен показує назву гарнітури, введену фразу й метрику. **Гарнітурою** називають шрифт разом з усіма його
накресленнями, а метрикою тут буде число, обчислене з фрази та назви гарнітури. Саме метрика робить зразок дорогим.

Аркуш зробила інша команда. Поле й стан фрази живуть у компоненті редактора, а панель зразків отримує фразу пропсом.
Ось дані й аркуш, разом із рядками заміру, які рахують виклики компонентів. Об'єкт `counters` лежить в окремому файлі,
а компонент `LabelSpecimenSheet` знадобиться в розділі про `memo`:

Файл `spa/src/lab/f2-d06/specimens/data.ts`:

```ts
export const FONTS: string[] = Array.from({ length: 300 }, (_, i) => `Гарнітура ${i + 1}`)

// Метрика зразка: число, обчислене з тексту сталою кількістю кроків.
export function metric(text: string): string {
  let h = 7
  for (let step = 0; step < 16000; step++) {
    h = (h * 31 + text.charCodeAt(step % text.length) + step) % 1000003
  }
  return h.toString(16).padStart(5, '0')
}
```

Файл `spa/src/lab/f2-d06/specimens/counters.ts`:

```ts
// Звичайний об'єкт поза React, у який сторінка складає заміри.
export const counters = {
  sheetCalls: 0, // скільки разів React викликав компонент аркуша
  specimenCalls: 0, // скільки разів React викликав компонент зразка
  sheetCommits: [] as { phrase: string; at: number }[], // рендери аркуша, що дійшли до коміту
  panelRenders: [] as string[], // кожен виклик панелі, зокрема покинутий
  panelCommits: [] as string[], // кожен коміт панелі
  renderMs: [] as { phase: string; actual: number; at: number }[], // onRender
}
```

Файл `spa/src/lab/f2-d06/specimens/Sheet.tsx`:

```tsx
import { memo, useEffect } from 'react'
import { counters } from './counters'
import { FONTS, metric } from './data'

function Specimen({ phrase, font }: { phrase: string; font: string }) {
  counters.specimenCalls++ // виконується щоразу, коли React викликає компонент
  return (
    <li className="specimen">
      <span>{font}</span> <q>{phrase}</q> <code>{metric(phrase + font)}</code>
    </li>
  )
}

export function PlainSpecimenSheet({ phrase }: { phrase: string }) {
  counters.sheetCalls++
  useEffect(() => {
    // ефект без масиву залежностей виконується після кожного коміту, у якому React рендерив аркуш
    counters.sheetCommits.push({ phrase, at: performance.now() })
  })
  return (
    <ul id="sheet" data-phrase={phrase}>
      {FONTS.map((font) => (
        <Specimen key={font} phrase={phrase} font={font} />
      ))}
    </ul>
  )
}

export const SpecimenSheet = memo(PlainSpecimenSheet)

// Аркуш, який для порожньої фрази показує короткий напис замість трьохсот зразків.
export function LabelSpecimenSheet({ phrase }: { phrase: string }) {
  counters.sheetCalls++
  useEffect(() => {
    counters.sheetCommits.push({ phrase, at: performance.now() })
  })
  return (
    <ul id="sheet" data-phrase={phrase}>
      {phrase === ''
        ? <li>Введіть фразу, щоб побачити зразки.</li>
        : FONTS.map((font) => <Specimen key={font} phrase={phrase} font={font} />)}
    </ul>
  )
}
```

Тут `counters` є звичайним об'єктом поза React, у який сторінка досліду складає заміри. Рядки, що змінюють його під
час рендеру, порушують чистоту компонента, і лінтер шаблону позначає їх правилом `react-hooks/immutability`, як
показала лекція «`useTransition` і перший замір INP». У досліді ми порушили його свідомо, бо хотіли порахувати саме
виклики. Метрика робить сталу кількість кроків, тому уповільнення процесора розтягує її в чотири рази. Чому
повільність для досліду пишуть саме так, пояснила лекція «Профайлер».

Редактор тримає стан фрази й передає його в панель. Варіант панелі обирає параметр адреси сторінки:

Файл `spa/src/lab/f2-d06/specimens/Editor.tsx`:

```tsx
import { useState } from 'react'
import { DebouncedPanel, DeferredPanel, InitialPanel, LabelPanel, UrgentPanel } from './Panels'

export type Variant = 'urgent' | 'deferred' | 'nomemo' | 'nomemolabel' | 'debounce' | 'initial'

export function PhraseEditor({ variant, initial }: { variant: Variant; initial: string }) {
  const [phrase, setPhrase] = useState(initial)
  return (
    <>
      <label>
        Фраза <input id="phrase" value={phrase} onChange={(e) => setPhrase(e.target.value)} />
      </label>
      {variant === 'urgent' && <UrgentPanel phrase={phrase} />}
      {variant === 'deferred' && <DeferredPanel phrase={phrase} memoized />}
      {variant === 'nomemo' && <DeferredPanel phrase={phrase} memoized={false} />}
      {variant === 'nomemolabel' && <LabelPanel phrase={phrase} />}
      {variant === 'debounce' && <DebouncedPanel phrase={phrase} />}
      {variant === 'initial' && <InitialPanel phrase={phrase} />}
    </>
  )
}
```

Панелі лежать у файлі `Panels.tsx`. Редактор імпортує з нього всі п'ять, тому без будь-якої з них сторінка не
збереться, і файл треба зберегти цілим. Зараз прочитайте лише першу панель, `UrgentPanel`: вона просто передає фразу
аркушу. Панель `DeferredPanel` розбирає розділ «Що робить `useDeferredValue`». Решту три пояснює частина 2 там, де
вперше бере з них число.

Файл `spa/src/lab/f2-d06/specimens/Panels.tsx`:

```tsx
import { useDeferredValue, useEffect, useState } from 'react'
import { counters } from './counters'
import { LabelSpecimenSheet, PlainSpecimenSheet, SpecimenSheet } from './Sheet'

// Перший варіант панелі просто передає фразу аркушу.
export function UrgentPanel({ phrase }: { phrase: string }) {
  return <SpecimenSheet phrase={phrase} />
}

export function DeferredPanel({ phrase, memoized }: { phrase: string; memoized: boolean }) {
  const deferredPhrase = useDeferredValue(phrase)
  const isStale = phrase !== deferredPhrase
  counters.panelRenders.push(`${phrase}/${deferredPhrase}`) // кожен виклик панелі, зокрема покинутий
  useEffect(() => {
    counters.panelCommits.push(`phrase="${phrase}" deferred="${deferredPhrase}" opacity=${isStale ? 0.5 : 1}`)
  })
  return (
    <section style={{ opacity: isStale ? 0.5 : 1 }}>
      {memoized ? <SpecimenSheet phrase={deferredPhrase} /> : <PlainSpecimenSheet phrase={deferredPhrase} />}
    </section>
  )
}

export function LabelPanel({ phrase }: { phrase: string }) {
  const deferredPhrase = useDeferredValue(phrase)
  counters.panelRenders.push(`${phrase}/${deferredPhrase}`)
  return (
    <section style={{ opacity: phrase !== deferredPhrase ? 0.5 : 1 }}>
      <LabelSpecimenSheet phrase={deferredPhrase} />
    </section>
  )
}

export function DebouncedPanel({ phrase }: { phrase: string }) {
  const [shown, setShown] = useState(phrase)
  useEffect(() => {
    const id = setTimeout(() => setShown(phrase), 300) // показати фразу через 300 мс тиші
    return () => clearTimeout(id) // нова літера скасовує попередній таймер
  }, [phrase])
  return (
    <section style={{ opacity: phrase !== shown ? 0.5 : 1 }}>
      <SpecimenSheet phrase={shown} />
    </section>
  )
}

export function InitialPanel({ phrase }: { phrase: string }) {
  const deferredPhrase = useDeferredValue(phrase, '') // перший рендер отримає порожній рядок
  counters.panelRenders.push(`${phrase}/${deferredPhrase}`)
  // Поки відкладена фраза порожня, панель показує лише напис, а не триста зразків.
  if (deferredPhrase === '') return <p>Готую зразки…</p>
  return <SpecimenSheet phrase={deferredPhrase} />
}
```

Тепер уявіть, що ви пишете панель. Учорашнє рішення вам недоступне. Щоб загорнути оновлення в перехід, потрібно
викликати `setPhrase` усередині `startTransition`, а `setPhrase` живе в редакторі. Ваш компонент бачить лише готове
значення `phrase`. Довідник каже про це в застереженнях сторінки `useTransition`: оновлення можна загорнути в перехід,
лише якщо у вас є функція `set` цього стану, а для значення з пропса чи власного хука він радить `useDeferredValue`.

### Як ми міряли

Скрипт заміру той самий, що вчора, лише без друку поля по кадрах і таблиць. Його пояснила частина 1 вчорашньої лекції:
функцію набору розібрано в розділі «Як ми набирали слово», а спостерігача записів Event Timing і поле `inp` у розділах
«Записи браузера» та «Одне число на сторінку»:

Файл `spa/src/lab/f2-d06/type.mjs`:

```js
// Той самий скрипт набору, що в лекції «useTransition і перший замір INP», для сторінки зразків шрифту.
// Chrome треба запустити заздалегідь, наприклад: google-chrome --headless=new --remote-debugging-port=9222
// Виклик: node type.mjs АДРЕСА ВАРІАНТ УПОВІЛЬНЕННЯ ІНТЕРВАЛ_МС СЛОВО ПРОГОНІВ
//   наприклад: node src/lab/f2-d06/type.mjs http://localhost:5221/ urgent 4 150 атлас 7
const [base, variant, rate, interval, word, runsArg] = process.argv.slice(2)
const port = process.env.CDP_PORT ?? '9222'
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

// Підключення до однієї вкладки; кожен прогін відкриває нову вкладку.
async function openTab() {
  const target = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json()
  const ws = new WebSocket(target.webSocketDebuggerUrl)
  await new Promise((r) => ws.addEventListener('open', r, { once: true }))
  let id = 0
  const pending = new Map()
  ws.addEventListener('message', (e) => {
    const msg = JSON.parse(e.data)
    if (msg.id) pending.get(msg.id)?.(msg.result)
  })
  const send = (method, params = {}) => new Promise((r) => { pending.set(++id, r); ws.send(JSON.stringify({ id, method, params })) })
  const evaluate = async (expression) => (await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result.value
  const close = async () => { ws.close(); await fetch(`http://127.0.0.1:${port}/json/close/${target.id}`) }
  return { send, evaluate, close }
}

const KEYS = { а: ['KeyF', 70], т: ['KeyN', 78], л: ['KeyK', 75], с: ['KeyC', 67] }

async function typeWord(page, word, intervalMs, holdMs = 50) {
  const jobs = []
  ;[...word].forEach((ch, i) => {
    const [code, vk] = KEYS[ch] ?? ['KeyA', ch.toUpperCase().charCodeAt(0)]
    const base = { key: ch, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk }
    // натискання: браузер створює події клавіші й сам вставляє літеру в поле
    jobs.push(
      sleep(i * intervalMs).then(() =>
        page.send('Input.dispatchKeyEvent', { type: 'keyDown', text: ch, unmodifiedText: ch, ...base }),
      ),
    )
    // відпускання тієї самої клавіші через holdMs мілісекунд
    jobs.push(
      sleep(i * intervalMs + holdMs).then(() => page.send('Input.dispatchKeyEvent', { type: 'keyUp', ...base })),
    )
  })
  await Promise.all(jobs)
}

// Зводить сирі записи браузера в одну взаємодію на клавішу.
function interactions(events) {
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
      inputDelay: +(pStart - start).toFixed(1), // затримка вводу
      processing: +(pEnd - pStart).toFixed(1), // робота обробників
      presentation: +(start + dur - pEnd).toFixed(1), // затримка до кадру
      duration: worst.duration,
    })
  }
  return rows.sort((a, b) => a.start - b.start)
}

const median = (xs) => {
  const s = [...xs].sort((a, b) => a - b)
  return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2
}

const rows = []
const details = []
let lastPanel = ''
for (let run = 0; run < Number(runsArg); run++) {
  const page = await openTab()
  await page.send('Emulation.setCPUThrottlingRate', { rate: Number(rate) })
  await page.send('Page.navigate', { url: `${base}?v=${variant}` })
  await page.evaluate(`new Promise((r) => { const wait = () => (document.getElementById('phrase') ? setTimeout(r, 500) : setTimeout(wait, 50)); wait() })`)
  await page.evaluate(`document.getElementById('phrase').focus(); window.__typingStart = performance.now()`)
  await typeWord(page, word, Number(interval))
  // чекаємо, доки аркуш покаже набране слово, і ще секунду
  await page.evaluate(`new Promise((r) => {
    const end = performance.now() + 6000
    const done = () => document.getElementById('sheet')?.dataset.phrase === document.getElementById('phrase').value
    const wait = () => (done() || performance.now() > end ? setTimeout(r, 1000) : setTimeout(wait, 50))
    wait()
  })`)
  const b = await page.evaluate(`({ c: window.__counters, events: window.__events, sheetLog: window.__phrases, typingStart: window.__typingStart })`)
  const ints = interactions(b.events)
  lastPanel = b.c.panelRenders.join(' ') + '  ||  ' + b.c.panelCommits.join(' | ')
  details.push(
    `${run} ` +
      ints.map((x) => `${x.inputDelay}+${x.processing}+${x.presentation}=${x.duration}`).join(' | ') +
      '  || onRender: ' +
      b.c.renderMs.slice(1).map((x) => `${x.actual.toFixed(0)}@${(x.at - b.typingStart).toFixed(0)}`).join(' ') +
      ' || клавіші: ' +
      ints.map((x) => (x.start - b.typingStart).toFixed(0)).join(' '),
  )
  const last = b.sheetLog.at(-1) // остання зміна аркуша, яку бачив спостерігач
  rows.push({
    inp: ints.length ? Math.max(...ints.map((x) => x.duration)) : 0,
    maxDelay: ints.length ? Math.max(...ints.map((x) => x.inputDelay)) : 0, // найдовша затримка вводу
    sheetCalls: b.c.sheetCalls - 1,
    specimenCalls: b.c.specimenCalls - 300,
    sheetCommits: b.c.sheetCommits.length - 1,
    domChanges: b.sheetLog.map((x) => x.phrase).join(','), // які фрази показував аркуш у документі
    toSheet: last ? +(last.frame - b.typingStart).toFixed(0) : 0, // від початку набору до кадру з останньою фразою
    renderMax: +Math.max(0, ...b.c.renderMs.slice(1).map((x) => x.actual)).toFixed(0),
  })
  await page.close()
}
for (const line of details) console.log(line)
const num = (k) => rows.map((r) => r[k])
for (const k of ['inp', 'maxDelay', 'renderMax', 'specimenCalls', 'sheetCalls', 'sheetCommits', 'toSheet']) {
  console.log(k.padEnd(15), 'медіана', median(num(k)), '| від', Math.min(...num(k)), 'до', Math.max(...num(k)))
}
console.log('domChanges:', [...new Set(num('domChanges'))].join(' / '))
console.log('рендери панелі останнього прогону:', lastPanel)
```

Ми набирали слово «атлас» з літерою кожні 150 мс, наприклад командою
`node src/lab/f2-d06/type.mjs http://localhost:5221/ urgent 4 150 атлас 7`. Поле `inp` дорівнює найдовшій взаємодії
прогону, і саме з нього взято кожне число INP у цій лекції. Решту полів скрипт рахує так. Віднімання прибирає те, що
набігло під час першого показу аркуша: один виклик аркуша, триста викликів зразка й один коміт:

Частина файла `spa/src/lab/f2-d06/type.mjs`, окремо не запускається:

```js
  rows.push({
    inp: ints.length ? Math.max(...ints.map((x) => x.duration)) : 0,
    maxDelay: ints.length ? Math.max(...ints.map((x) => x.inputDelay)) : 0, // найдовша затримка вводу
    sheetCalls: b.c.sheetCalls - 1,
    specimenCalls: b.c.specimenCalls - 300,
    sheetCommits: b.c.sheetCommits.length - 1,
    domChanges: b.sheetLog.map((x) => x.phrase).join(','), // які фрази показував аркуш у документі
    toSheet: last ? +(last.frame - b.typingStart).toFixed(0) : 0, // від початку набору до кадру з останньою фразою
    renderMax: +Math.max(0, ...b.c.renderMs.slice(1).map((x) => x.actual)).toFixed(0),
  })
```

Поле `renderMax` бере найдовший `actualDuration` за прогін з функції `onRender` компонента `<Profiler>`, яким огорнуто
весь екран. Поле `domChanges` заповнює спостерігач `MutationObserver`, який записує кожну зміну атрибута
`data-phrase` в аркуші. Медіану й межі кожного поля скрипт друкує тим самим рядком, що вчора.

Сім прогонів панелі без відкладання надрукували серед інших такі рядки:

```text
inp             медіана 848 | від 664 до 1096
maxDelay        медіана 261.9 | від 223 до 498.9
renderMax       медіана 176 | від 162 до 216
specimenCalls   медіана 1500 | від 1500 до 1500
sheetCalls      медіана 5 | від 5 до 5
sheetCommits    медіана 5 | від 5 до 5
```

Отже, число «до» для цієї сторінки: INP 848 мс, оцінка «погано». Рендер аркуша триває близько 176 мс, і кожна
літера чекає не лише власного рендеру, а й рендерів попередніх літер. Чому так стається, пояснив розділ «Три
частини кожної літери» в частині 1 вчорашньої лекції.

## Що робить `useDeferredValue`

Хук приймає значення й повертає його відкладену копію:

Частина файла `spa/src/lab/f2-d06/specimens/Panels.tsx`, окремо не запускається:

```ts
  const deferredPhrase = useDeferredValue(phrase)
```

**Відкладене значення** спершу лишається старим, а потім наздоганяє справжнє. Довідник описує це словами «lags
behind», тобто «відстає».

Ці слова вам уже траплялися. У дні «Залежності ефекту й власні хуки» відкладеним значенням ми називали те, що повертає
ваш власний хук `useDebouncedValue`: воно оновлювалося після сталої паузи, яку задавали ви. Сьогодні ці слова
означають інше, а саме копію, яку повертає `useDeferredValue`. Сталої паузи в неї немає: вона наздоганяє справжнє
значення, щойно React закінчить фоновий рендер. Обидва способи поміряно поруч у частині 2, у розділі «Не debounce і не
throttle».

Ось панель, яка користується новим хуком:

Частина файла `spa/src/lab/f2-d06/specimens/Panels.tsx`, окремо не запускається:

```tsx
export function DeferredPanel({ phrase, memoized }: { phrase: string; memoized: boolean }) {
  const deferredPhrase = useDeferredValue(phrase)
  const isStale = phrase !== deferredPhrase
  counters.panelRenders.push(`${phrase}/${deferredPhrase}`) // кожен виклик панелі, зокрема покинутий
  useEffect(() => {
    counters.panelCommits.push(`phrase="${phrase}" deferred="${deferredPhrase}" opacity=${isStale ? 0.5 : 1}`)
  })
  return (
    <section style={{ opacity: isStale ? 0.5 : 1 }}>
      {memoized ? <SpecimenSheet phrase={deferredPhrase} /> : <PlainSpecimenSheet phrase={deferredPhrase} />}
    </section>
  )
}
```

Розберімо рядки, які стосуються хука.

- `useDeferredValue(phrase)` викликано на верхньому рівні компонента, як будь-який хук.
- `isStale` порівнює справжнє значення з відкладеним. Поки вони різні, аркуш показує стару фразу.
- Аркуш отримує `deferredPhrase`, а не `phrase`. Поле редактора про хук нічого не знає й далі отримує `phrase`.
- Пропс `memoized` обирає аркуш у `memo` або без нього. Навіщо це, покаже
  розділ «Без `memo` користі немає» в частині 2.

### Два виклики на одну літеру

Довідник описує механізм двома кроками у врізці `How does deferring a value work under the hood?`. Спершу React
рендерить з новим значенням `phrase`, але зі старим `deferredPhrase`. Потім у фоні React пробує ще один рендер, у
якому новими є обидва значення.

Масив `panelRenders` показує це прямо. Скрипт склеює обидва масиви кожного прогону в один рядок, а після медіан друкує
рядок останнього прогону словами `рендери панелі останнього прогону:`:

Частина файла `spa/src/lab/f2-d06/type.mjs`, окремо не запускається:

```js
  lastPanel = b.c.panelRenders.join(' ') + '  ||  ' + b.c.panelCommits.join(' | ')
```

Ось що він надрукував для останнього з семи прогонів панелі з `memo`. Тут слова на початку рядка прибрано, а кожен
коміт подано з нового рядка:

```text
/ а/ а/а ат/ ат/ат атл/ атл/атл атла/ атла/атла атлас/ атлас/атлас
phrase="" deferred="" opacity=1
phrase="а" deferred="" opacity=0.5
phrase="ат" deferred="" opacity=0.5
phrase="атл" deferred="" opacity=0.5
phrase="атла" deferred="" opacity=0.5
phrase="атлас" deferred="" opacity=0.5
phrase="атлас" deferred="атлас" opacity=1
```

Перший запис `/` належить першому показу сторінки: обидва значення порожні. Далі кожна літера дає два виклики панелі.

1. **Терміновий рендер.** Запис `а/` означає, що React викликав панель із `phrase` рівним «а» і `deferredPhrase`
   рівним порожньому рядку. Хук повернув старе значення. Цей рендер дійшов до коміту, і його рядок у списку комітів,
   `phrase="а" deferred="" opacity=0.5`, каже, що поле вже показує «а», а аркуш напівпрозорий.
2. **Фоновий рендер.** Запис `а/а` означає, що React викликав панель удруге, і тепер хук повернув нове значення.
   Аркуш отримав «а» і почав рендерити триста зразків.

Порівняйте кількість викликів панелі з кількістю комітів. Викликів одинадцять, а комітів сім. Фонові рендери для «а»,
«ат», «атл» і «атла» до коміту не дійшли, бо кожен перервала наступна клавіша. Відкладене значення трималося
порожнім, поки людина друкувала, а наздогнало справжнє один раз, після останньої літери.

### Що робить React усередині

Як хук вирішує, яке значення повернути, видно у вихідному коді пакета `react-dom` 19.3.1. Ми читали його версію для
розробки. Нижче переказано, що робить цей код.

1. Якщо нове значення дорівнює старому за `Object.is`, хук повертає його й нічого не планує.
2. Якщо поточний рендер належить терміновому оновленню, тобто оновленню після клавіші, хук повертає старе значення.
   Водночас він позначає компонент як такий, що має ще одну роботу з окремим пріоритетом. Цей пріоритет React бере з
   групи пріоритетів переходів.
3. Якщо поточний рендер уже нетерміновий, хук повертає нове значення й запам'ятовує його.

Правило для нетермінового рендеру пояснює фоновий рендер: він має пріоритет переходу, тому в ньому хук повертає нове
значення. Правило для термінового рендеру пояснює, чому фоновий рендер поводиться як учорашній перехід. React виконує
його частинами, між частинами віддає потік браузеру, а нова клавіша його перериває. Довідник каже те саме в
застереженнях: фоновий рендер можна перервати, і якщо значення знову змінилося, React починає його спочатку. Правило
для нетермінового рендеру пояснює й інше застереження довідника: якщо оновлення вже є переходом, хук повертає нове
значення одразу й нічого не відкладає.

## Фоновий рендер переривається

Тепер подивімося на ті самі сім прогонів через лічильники. Поля з таблиці взято з рядків медіан, як для `inp`. Для
панелі з відкладеним значенням ці рядки такі:

```text
specimenCalls   медіана 1088 | від 1061 до 1200
sheetCalls      медіана 5 | від 5 до 5
sheetCommits    медіана 1 | від 1 до 1
```

Поле `domChanges` у кожному прогоні без відкладання містило `а,ат,атл,атла,атлас`, а в кожному прогоні з відкладеним
значенням лише `атлас`. Зведімо це в таблицю.

| Що рахуємо за одне слово | Без відкладання | З відкладеним значенням |
|--------------------------|-----------------|-------------------------|
| викликів компонента аркуша | 5 | 5 |
| викликів компонента зразка | 1500 | 1088, у різних прогонах від 1061 до 1200 |
| рендерів аркуша, що дійшли до коміту | 5 | 1 |
| що показував аркуш | «а», «ат», «атл», «атла», «атлас» | лише «атлас» |

Стовпець справа є доказом переривання. React п'ять разів починав рендерити аркуш і лише раз довів його до коміту. З
1088 викликів зразка 300 належать останньому рендеру, а решта належать чотирьом покинутим спробам.

Компонент аркуша викликано п'ять разів, а не десять, хоча панель React викликав одинадцять разів. У терміновому
рендері аркуш отримує стару фразу, і `memo` бачить ті самі пропси, тому React пропускає аркуш. Аркуш викликають лише
фонові рендери.

Ось як це виглядало в часі в одному з прогонів. Цей рядок друкує для кожного прогону той самий код, що й учора, його
показано в частині 2 вчорашньої лекції, у розділі «Простежимо одну літеру»: для кожної взаємодії три частини та їхня
сума, потім усі коміти з `onRender` і моменти клавіш. Запис `4@34` означає, що рендер тривав 4 мс, а коміт стався на
34-й мілісекунді від початку набору. Рядок довгий, тому тут його розірвано на два:

```text
4 12.3+19.8+15.9=48 | 1.1+5.4+9.5=16 | 4.9+4.5+6.6=16 | 6.1+3.7+6.2=16 | 4.2+4.5+7.3=16
  || onRender: 4@34 0@160 0@313 0@462 1@611 190@861 || клавіші: 4 153 304 453 603
```

Усі взаємодії тривали від 16 до 48 мс. Скрипт записує лише ті, що тривали щонайменше 16 мс, тому в інших прогонах їх
буває менше за п'ять. Маленькі коміти одразу за клавішами є терміновими рендерами: вони оновлюють поле й
напівпрозорість. Один великий коміт настав через 258 мс після останньої клавіші: це фоновий рендер для «атлас».

Те саме вчора показав перехід. Різниця не в механізмі, а в тому, де ви про нього просите: перехід позначає оновлення
стану, а відкладене значення позначає місце, де значення читають.

## Третє число INP

Ось усі числа поруч. INP береться з поля `inp`, найдовша затримка вводу з поля `maxDelay`, тривалість рендеру з поля
`renderMax`, а час до аркуша з поля `toSheet`. Кожне число є медіаною семи прогонів. Останню літеру скрипт надсилає на
600-й мілісекунді від початку набору, тому все, що в рядку `toSheet` понад 600 мс, людина чекала вже після набору.

| Що міряємо | Без відкладання | З відкладеним значенням |
|------------|-----------------|-------------------------|
| INP, слово з літерою кожні 150 мс | 848 мс, розкид 664–1096 | 48 мс, розкид 40–56 |
| найдовша затримка вводу | 261.9 мс | 12.3 мс |
| `actualDuration` найдовшого рендеру | 176 мс | 183 мс |
| від початку набору до кадру з аркушем «атлас» | 1098 мс | 896 мс |

На продакшн-збірці, тобто з адресою `http://localhost:5222/`, п'ять прогонів дали медіану INP 840 мс без відкладання
і 48 мс з відкладеним значенням. Код той самий, змінилася лише адреса збірки.

Читайте таблицю так само, як учорашню.

- **INP впав з оцінки «погано» до оцінки «добре».** Найдовша затримка вводу з відкладеним значенням дорівнює близько
  12 мс: клавіша чекала лише кінця поточної частини фонового рендеру.
- **Рендер аркуша не став швидшим.** Медіани `actualDuration`, 176 і 183 мс, майже однакові, а розкиди прогонів, від
  162 до 216 мс і від 173 до 190 мс, перекриваються. Довідник каже прямо: хук не пришвидшує рендер списку, він лише дозволяє
  поставити цей рендер нижче за клавіші.
- **Слово з'явилося на аркуші раніше.** React не доводив до кінця проміжні аркуші для «а», «ат», «атл» і «атла», яких
  людина й так не встигла б прочитати.

Запам'ятайте й межу інструмента з лекції «Профайлер»: функція `onRender` бачить лише рендери, що дійшли до коміту.
Покинуті фонові рендери в `actualDuration` не потрапляють.

## Що винести з частини 1

- Перехід потребує функції `set`, тому для значення з пропса чи чужого хука беруть `useDeferredValue`.
- На кожну зміну значення React викликає компонент двічі: терміновий рендер отримує старе відкладене значення, а
  фоновий нове.
- Фоновий рендер має пріоритет переходу: React виконує його частинами, а нова клавіша його перериває.
- Покинуті фонові рендери виконують тіла компонентів, але не доходять до коміту, тому лічильник викликів більший за
  кількість рендерів на екрані.
- Хук не пришвидшує рендер повільної частини, він лише ставить цей рендер нижче за клавіші, тому INP падає.

## Зупинка після частини 1: перевірте себе

**1. Чому компонент панелі з чужим значенням `phrase` не може скористатися переходом?**

<details><summary>Відповідь</summary>

Щоб загорнути оновлення в перехід, потрібна функція `set` того стану, а вона живе в редакторі. Панель бачить лише
значення, тому вона відкладає саме його хуком `useDeferredValue`.

</details>

**2. Що означають записи `а/` і `а/а` у масиві рендерів панелі?**

<details><summary>Відповідь</summary>

Перший є терміновим рендером: поле вже має «а», а відкладене значення ще порожнє. Другий є фоновим рендером, у якому
хук повернув нове значення.

</details>

**3. Чому з відкладеним значенням до коміту дійшов лише один рендер аркуша за слово?**

<details><summary>Відповідь</summary>

Кожна нова клавіша переривала фоновий рендер для попередньої фрази, тож довести його до кінця React зміг лише після
останньої літери.

</details>

## Частина 2 з 2. Межі хука й порівняння з іншими способами

Перша частина показала, що відкладене значення знижує INP, якщо повільна частина вміє пропустити рендер. Ця частина
перевіряє цю умову, показує, як позначити застарілі дані, і порівнює хук з переходом, debounce і параметром
`initialValue`.

## Без `memo` користі немає

Тепер та сама панель з аркушем без `memo`: редактор передає `memoized={false}`, і панель малює `PlainSpecimenSheet`.
Це варіант `nomemo`. Сім прогонів надрукували серед інших такі рядки:

```text
inp             медіана 584 | від 552 до 776
specimenCalls   медіана 1800 | від 1800 до 1800
sheetCalls      медіана 6 | від 6 до 6
sheetCommits    медіана 6 | від 6 до 6
```

| Варіант | INP, мс | Викликів аркуша | Викликів зразка | Рендерів аркуша, що дійшли до коміту |
|---------|---------|-----------------|-----------------|--------------------------------------|
| без відкладання, аркуш у `memo` | 848 | 5 | 1500 | 5 |
| відкладене значення, аркуш у `memo` | 48 | 5 | 1088 | 1 |
| відкладене значення, аркуш без `memo` | 584 | 6 | 1800 | 6 |

Без `memo` відкладене значення дало мало: 584 мс проти 848 мс без хука, тобто оцінка лишилася «погано», а з `memo` було
48 мс.
Подивіться, що стається з однією літерою.

1. Клавіша оновлює стан редактора. Терміновий рендер викликає редактор, а за замовчуванням React викликає й усіх його
   дітей, тобто панель.
2. Панель отримує від хука стару фразу й передає її аркушу. Аркуш без `memo` не порівнює пропсів, тому React рендерить
   усі триста зразків зі старою фразою. Цей рендер терміновий і перервати його не можна.
3. Фоновий рендер мав би відрендерити аркуш з новою фразою, але під час швидкого набору він навіть не починався.
   Терміновий рендер тривав близько 180 мс, за цей час надходила наступна клавіша, а термінове оновлення React
   виконує першим.

Рядок рендерів панелі з останнього прогону це показує: `/ а/ ат/ атл/ атла/ атлас/ атлас/атлас`. Записів із новим
відкладеним значенням немає аж до кінця набору. Отже, за слово React п'ять разів відрендерив аркуш з тією самою
порожньою фразою, яку вже показував, і лише раз з новою. Звідси 1800 викликів зразка: 5 разів по 300 у термінових
рендерах і ще 300 у фоновому. Усі шість рендерів аркуша дійшли до коміту, хоча п'ять із них нічого не змінили в
документі.

Довідник пояснює те саме в пересторозі під розділом `Deferring re-rendering for a part of the UI`. Хук не забороняє
React рендерити аркуш. Він лише дає аркушу в терміновому рендері те саме значення, що й минулого разу. Скористатися
цим може тільки компонент, який уміє пропустити рендер з тими самими пропсами, тобто компонент у `memo`.

Картка дня каже, що з React Compiler рівноцінне `memo` додає сама збірка. Довідник `memo` пояснює це так: компілятор
обгортає дитину в розмітці батька перевіркою, і поки її пропси ті самі, React дитину не рендерить. Тому з компілятором
окреме `memo` зазвичай не потрібне. Як це виглядає у зібраному коді, показала лекція «Мемоізація і React Compiler —
один замір». Цього досліду з компілятором ми не запускали, тому, якщо увімкнете його у своєму проєкті, перевіряйте
пропуск лічильником викликів, а не здогадом.

Є ще одна обставина, яку варто знати для практики. Цю помилку видно не завжди. Компонент `LabelSpecimenSheet` з файла
`Sheet.tsx` для порожньої фрази показує короткий напис, а не триста зразків. Тіло його списку таке:

Частина файла `spa/src/lab/f2-d06/specimens/Sheet.tsx`, окремо не запускається:

```tsx
      {phrase === ''
        ? <li>Введіть фразу, щоб побачити зразки.</li>
        : FONTS.map((font) => <Specimen key={font} phrase={phrase} font={font} />)}
```

Варіант `nomemolabel` малює цей аркуш без `memo` у панелі `LabelPanel` з відкладеним значенням:

Частина файла `spa/src/lab/f2-d06/specimens/Panels.tsx`, окремо не запускається:

```tsx
export function LabelPanel({ phrase }: { phrase: string }) {
  const deferredPhrase = useDeferredValue(phrase)
  counters.panelRenders.push(`${phrase}/${deferredPhrase}`)
  return (
    <section style={{ opacity: phrase !== deferredPhrase ? 0.5 : 1 }}>
      <LabelSpecimenSheet phrase={deferredPhrase} />
    </section>
  )
}
```

Сім прогонів цього варіанта дали медіану INP 16 мс, розкид від 16 до 24 мс, а в рядку `specimenCalls` стояло 862. До
цього числа тут треба додати 300. Скрипт завжди віднімає триста викликів зразка з першого показу, а цей аркуш на
першому показі зразків не малював. Отже, за слово викликів було 1162.
Причина в тому, що в терміновому рендері аркуш рендерив стару порожню фразу, а вона нічого не коштувала. Помилка
вилізла, щойно стара фраза стала дорогою. У списку з фільтром порожній фільтр показує весь список, тобто найдорожчий
стан, тому там ви її побачите одразу.

Ми перевірили це ще на одному списку з фільтром, схожому на список із практики: чотириста рядків, у кожному штучна
повільність, слово «кава», по три прогони на продакшн-збірці. Коду цього списку тут немає, бо він майже повторює
розв'язок вашої практики, а міряв його той самий скрипт.

| Варіант списку з фільтром | INP, мс |
|---------------------------|---------|
| без відкладання | 1808 |
| відкладене значення, список у `memo`, напівпрозорість | 48 |
| відкладене значення, список без `memo` | 7888 |

## Напівпрозорість: дані застаріли

Хук не дає прапорця на зразок `isPending`. Ознакою того, що аркуш старий, є саме різниця двох значень, і довідник
показує це в розділі `Indicating that the content is stale`:

Уривок, окремо не запускається:

```tsx
const isStale = phrase !== deferredPhrase
return <section style={{ opacity: isStale ? 0.5 : 1 }}>{/* аркуш */}</section>
```

Рядок комітів панелі в частині 1, у розділі «Два виклики на одну літеру», показує, як поводиться ця умова. Від першої
літери до кінця фонового рендеру кожен коміт мав `opacity=0.5`, і лише останній мав `opacity=1`. Отже, людина бачить
напівпрозорий старий аркуш, поки друкує, і повний новий аркуш, щойно React його дорендерив.

Довідник додає до прикладу властивість CSS `transition`, яка вмикає затемнення з затримкою 0.2 с. Тоді швидкий
фоновий рендер узагалі не дає помітного мерехтіння, бо закінчується раніше, ніж почнеться затемнення. Цього прикладу
ми не міряли.

Зверніть увагу, що напівпрозорість обгортки не змушує React рендерити аркуш. Стиль стоїть на елементі `section`
панелі, а аркуш у `memo` у терміновому рендері пропущено, тому зміна прозорості коштує один дешевий рендер панелі.

## Коли перехід, а коли відкладене значення

Обидва інструменти роблять те саме: просять React відрендерити повільну частину з нетерміновим пріоритетом, щоб
клавіша не чекала. Різниця в тому, де стоїть ваш код.

| Питання | `useTransition` | `useDeferredValue` |
|---------|-----------------|--------------------|
| Що ви позначаєте | оновлення стану | значення, яке читаєте |
| Що вам потрібно | функція `set` того стану | лише саме значення |
| Звідки зазвичай значення | ваш власний стан | пропс, чужий хук, бібліотека |
| Як дізнатися, що результат ще старий | `isPending` | `value !== deferredValue` |
| Чи треба `memo` на повільній частині | так, якщо терміновий рендер її зачіпає | так, завжди |
| Скільки станів для поля | два: стан поля й стан списку | один, бо відкладається вже прочитане значення |

Останній рядок варто помітити. Учора, щоб не зламати поле, ви тримали два стани. З відкладеним значенням стан один:
поле отримує `phrase`, а аркуш отримує відкладену копію того самого рядка. Тому розділ про типові проблеми сторінки
`useTransition` називає `useDeferredValue` другим виходом із пастки зі станом поля в переході.

Правило з картки дня звучить так: якщо ви володієте сеттером, беріть перехід; якщо значення приходить ззовні, беріть
відкладене значення. Якщо ви володієте сеттером, годиться й відкладене значення, і тоді вибір залежить від того, де
зручніше. Перехід позначає одне конкретне оновлення. Відкладене значення діє на будь-яку зміну цього значення, хоч би
звідки вона прийшла.

## Не debounce і не throttle

Перш ніж React мав такі хуки, повільний список після поля розвантажували двома прийомами. **Debounce** чекає, поки
людина перестане друкувати, і лише тоді оновлює список. Саме так працює ваш хук `useDebouncedValue` із дня «Залежності
ефекту й власні хуки». **Throttle** оновлює список не частіше ніж раз на певний
проміжок. Довідник присвятив порівнянню врізку `How is deferring a value different from debouncing and throttling?` і
називає дві відмінності. Перша: хук не має сталої затримки, тому на швидкому пристрої фоновий рендер стається майже
одразу, а на повільному список відстає пропорційно. Друга: фоновий рендер можна перервати, а рендер після debounce чи
throttle блокує клавішу так само, лише в інший момент.

Обидві відмінності ми перевірили. Для цього зробили панель із debounce на 300 мс:

Частина файла `spa/src/lab/f2-d06/specimens/Panels.tsx`, окремо не запускається:

```tsx
export function DebouncedPanel({ phrase }: { phrase: string }) {
  const [shown, setShown] = useState(phrase)
  useEffect(() => {
    const id = setTimeout(() => setShown(phrase), 300) // показати фразу через 300 мс тиші
    return () => clearTimeout(id) // нова літера скасовує попередній таймер
  }, [phrase])
  return (
    <section style={{ opacity: phrase !== shown ? 0.5 : 1 }}>
      <SpecimenSheet phrase={shown} />
    </section>
  )
}
```

Аркуш тут у `memo`, як і в панелі з відкладеним значенням. Ми запускали обидві панелі в трьох режимах: з уповільненням
і літерою кожні 150 мс, з уповільненням і літерою кожні 400 мс, а також без уповільнення з літерою кожні 150 мс.
Панель без відкладання в тих самих режимах подано для порівняння. Кожне число є медіаною полів `inp`, `maxDelay` і
`toSheet`. Серії першого режиму для панелі без відкладання й панелі з відкладеним значенням є тими самими сімома
прогонами, що й у частині 1, у розділі «Третє число INP». Решта серій мають по п'ять прогонів, а панель без
відкладання з літерою кожні 400 мс і без уповільнення по три. Нижче стоять рядки медіан, які надрукував скрипт. Над
рядками кожної серії ми дописали її назву: номер, варіант панелі, уповільнення та інтервал, якщо він не 150 мс. Серію
з інтервалом 400 мс дає команда на кшталт
`node src/lab/f2-d06/type.mjs http://localhost:5221/ debounce 4 400 атлас 5`:

```text
01-urgent-4x
  inp             медіана 848 | від 664 до 1096
  maxDelay        медіана 261.9 | від 223 до 498.9
  toSheet         медіана 1098 | від 1055 до 1461
02-deferred-4x
  inp             медіана 48 | від 40 до 56
  maxDelay        медіана 12.3 | від 9.5 до 16
  toSheet         медіана 896 | від 878 до 963
03-debounce-4x
  inp             медіана 48 | від 40 до 56
  maxDelay        медіана 11 | від 9 до 13.9
  toSheet         медіана 1149 | від 1143 до 1165
04-urgent-4x-400
  inp             медіана 272 | від 264 до 360
  maxDelay        медіана 9.1 | від 9.1 до 16.6
  toSheet         медіана 1855 | від 1855 до 1873
05-deferred-4x-400
  inp             медіана 48 | від 40 до 56
  maxDelay        медіана 11.4 | від 8.6 до 15.5
  toSheet         медіана 1901 | від 1890 до 1939
06-debounce-4x-400
  inp             медіана 176 | від 168 до 200
  maxDelay        медіана 133.9 | від 128.1 до 158.3
  toSheet         медіана 2159 | від 2150 до 2217
07-urgent-1x
  inp             медіана 64 | від 64 до 72
  maxDelay        медіана 0.6 | від 0.4 до 0.8
  toSheet         медіана 658 | від 658 до 672
08-deferred-1x
  inp             медіана 16 | від 16 до 24
  maxDelay        медіана 4.9 | від 0.9 до 9.6
  toSheet         медіана 664 | від 661 до 667
09-debounce-1x
  inp             медіана 16 | від 0 до 24
  maxDelay        медіана 0.8 | від 0 до 1.2
  toSheet         медіана 962 | від 954 до 980
```

| Режим | Панель | INP, мс | Найдовша затримка вводу, мс | Від початку набору до аркуша, мс |
|-------|--------|---------|-----------------------------|-------------------------------------|
| 4×, літера кожні 150 мс | без відкладання | 848 | 261.9 | 1098 |
| 4×, літера кожні 150 мс | відкладене значення | 48 | 12.3 | 896 |
| 4×, літера кожні 150 мс | debounce 300 мс | 48 | 11 | 1149 |
| 4×, літера кожні 400 мс | без відкладання | 272 | 9.1 | 1855 |
| 4×, літера кожні 400 мс | відкладене значення | 48 | 11.4 | 1901 |
| 4×, літера кожні 400 мс | debounce 300 мс | 176 | 133.9 | 2159 |
| 1×, літера кожні 150 мс | без відкладання | 64 | 0.6 | 658 |
| 1×, літера кожні 150 мс | відкладене значення | 16 | 4.9 | 664 |
| 1×, літера кожні 150 мс | debounce 300 мс | 16 | 0.8 | 962 |

Рядки читаються так.

- **Літера кожні 150 мс, уповільнення 4×.** Debounce теж дав добрий INP, бо таймер жодного разу не встиг спрацювати
  під час набору: між літерами минало 150 мс, а таймер чекав 300. Зате аркуш з'явився пізніше, бо до рендеру додалися
  300 мс очікування.
- **Літера кожні 400 мс, уповільнення 4×.** Тепер таймер спрацьовував між літерами, і рендер аркуша починався
  посеред набору. Рендер після таймера є звичайним терміновим оновленням, тому клавіша, яка приходила під час нього,
  чекала його кінця: найдовша затримка вводу 133.9 мс. З відкладеним значенням фоновий рендер тепер встигав
  закінчитися між літерами: до коміту дійшли всі п'ять рендерів аркуша, а найдовша затримка вводу лишилася 11.4 мс.
  INP тут такий самий, як за швидкого набору, і майже вчетверо кращий, ніж з debounce.
- **Без уповільнення.** Рендер аркуша коротший, і відкладене значення наздоганяло поле майже одразу: аркуш з'явився
  на 664-й мілісекунді, а без хука на 658-й. Debounce і тут чекав свої 300 мс, і аркуш з'явився на
  962-й мілісекунді, бо затримку задано числом, а не швидкістю пристрою.

Врізка довідника закінчується тим, коли debounce і throttle лишаються корисними: коли робота відбувається не під час
рендеру. Приклад довідника стосується мережі. Відкладене значення не зменшує кількості запитів, і застереження
сторінки кажуть про це окремо. Якщо на кожну літеру йде запит до сервера, debounce зменшить кількість запитів, а
відкладене значення ні. Обидва прийоми можна поєднувати.

## `initialValue`: перший показ без очікування

Досі хук відкладав лише оновлення. На першому рендері він нічого не відкладає, бо попередньої версії значення ще
немає. Тому сторінка, яка відкривається одразу з фразою, наприклад з адреси, чекає повного аркуша, перш ніж щось
показати.

React 19 додав хуку другий параметр, `initialValue`. Довідник описує його так: це значення для першого рендеру
компонента. Якщо його передати, перший рендер отримає `initialValue`, а рендер зі справжнім значенням React запланує
у фоні.

Частина файла `spa/src/lab/f2-d06/specimens/Panels.tsx`, окремо не запускається:

```tsx
export function InitialPanel({ phrase }: { phrase: string }) {
  const deferredPhrase = useDeferredValue(phrase, '') // перший рендер отримає порожній рядок
  counters.panelRenders.push(`${phrase}/${deferredPhrase}`)
  // Поки відкладена фраза порожня, панель показує лише напис, а не триста зразків.
  if (deferredPhrase === '') return <p>Готую зразки…</p>
  return <SpecimenSheet phrase={deferredPhrase} />
}
```

Сторінку з цією панеллю ми відкривали з фразою «атлас» в адресі. Початкове значення стану редактор отримує з
параметра адреси `phrase`. Ось кінець файла `main.tsx`, показаного на початку лекції:

Частина файла `spa/src/lab/f2-d06/main.tsx`, окремо не запускається:

```tsx
const params = new URLSearchParams(window.location.search)
const variant = params.get('v') ?? 'urgent'

createRoot(document.getElementById('root')!).render(
  <Profiler id="screen" onRender={onRender}>
    <PhraseEditor variant={variant as Variant} initial={params.get('phrase') ?? ''} />
  </Profiler>,
)
```

Скрипт `initial.mjs` відкриває сторінку з уповільненням у чотири рази, чекає чотири секунди, а потім читає зі
сторінки момент першого малювання й лічильники та друкує один рядок на прогін:

Файл `spa/src/lab/f2-d06/initial.mjs`:

```js
// Відкриває сторінку з фразою в адресі й друкує момент першого малювання та лічильники.
// Виклик: node initial.mjs АДРЕСА ВАРІАНТ ПРОГОНІВ, наприклад: node src/lab/f2-d06/initial.mjs http://localhost:5221/ initial 5
const [base, variant, runs] = process.argv.slice(2)
const port = process.env.CDP_PORT ?? '9222'
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

for (let run = 0; run < Number(runs); run++) {
  const target = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json()
  const ws = new WebSocket(target.webSocketDebuggerUrl)
  await new Promise((r) => ws.addEventListener('open', r, { once: true }))
  let id = 0
  const pending = new Map()
  ws.addEventListener('message', (e) => { const m = JSON.parse(e.data); if (m.id) pending.get(m.id)?.(m.result) })
  const page = { send: (method, params = {}) => new Promise((r) => { pending.set(++id, r); ws.send(JSON.stringify({ id, method, params })) }) }
  const evaluate = async (p, expression) => (await p.send('Runtime.evaluate', { expression, returnByValue: true })).result.value
  await page.send('Emulation.setCPUThrottlingRate', { rate: 4 })
  await page.send('Page.navigate', { url: `${base}?v=${variant}&phrase=${encodeURIComponent('атлас')}` })
  await sleep(4000)
  const r = await evaluate(
    page,
    `JSON.stringify({
      fcp: performance.getEntriesByName('first-contentful-paint')[0]?.startTime ?? null,
      renders: __counters.panelRenders,
      commits: __counters.sheetCommits.map((c) => c.phrase + '@' + c.at.toFixed(0)),
      specimens: __counters.specimenCalls,
    })`,
  )
  const o = JSON.parse(r)
  console.log(
    `${variant} | FCP ${o.fcp?.toFixed(0)} мс | рендери панелі: ${o.renders.join(' ')} | ` +
      `коміти аркуша: ${o.commits.join(' ')} | викликів зразка: ${o.specimens}`,
  )
  ws.close()
  await fetch(`http://127.0.0.1:${port}/json/close/${target.id}`)
}
```

Команди, з теки `spa`:

```bash
node src/lab/f2-d06/initial.mjs http://localhost:5221/ initial 5
node src/lab/f2-d06/initial.mjs http://localhost:5221/ deferred 5
```

**FCP** (First Contentful Paint, перше змістовне малювання) є моментом, коли браузер уперше намалював текст чи
зображення сторінки. Запис `first-contentful-paint` браузер створює сам. Те саме ми зробили з панеллю
`DeferredPanel`, яка викликає хук без другого параметра. Усі числа в рядках є мілісекундами від початку
завантаження сторінки. По п'ять прогонів надрукували:

```text
initial | FCP 108 мс | рендери панелі: атлас/ атлас/атлас | коміти аркуша: атлас@443 | викликів зразка: 300
initial | FCP 112 мс | рендери панелі: атлас/ атлас/атлас | коміти аркуша: атлас@429 | викликів зразка: 300
initial | FCP 108 мс | рендери панелі: атлас/ атлас/атлас | коміти аркуша: атлас@291 | викликів зразка: 300
initial | FCP 108 мс | рендери панелі: атлас/ атлас/атлас | коміти аркуша: атлас@427 | викликів зразка: 300
initial | FCP 196 мс | рендери панелі: атлас/ атлас/атлас | коміти аркуша: атлас@680 | викликів зразка: 300
deferred | FCP 512 мс | рендери панелі: атлас/атлас | коміти аркуша: атлас@521 | викликів зразка: 300
deferred | FCP 468 мс | рендери панелі: атлас/атлас | коміти аркуша: атлас@471 | викликів зразка: 300
deferred | FCP 412 мс | рендери панелі: атлас/атлас | коміти аркуша: атлас@414 | викликів зразка: 300
deferred | FCP 392 мс | рендери панелі: атлас/атлас | коміти аркуша: атлас@395 | викликів зразка: 300
deferred | FCP 408 мс | рендери панелі: атлас/атлас | коміти аркуша: атлас@411 | викликів зразка: 300
```

| Панель | FCP, медіана, мс | Рендери панелі | Коли аркуш «атлас» дійшов до коміту, медіана, мс |
|--------|------------------|----------------|--------------------------------------------------|
| з `initialValue` `''` | 108 | `атлас/` і `атлас/атлас` | 429 |
| без `initialValue` | 412 | лише `атлас/атлас` | 414 |

З `initialValue` перший рендер повернув порожній рядок, панель показала напис, і браузер намалював сторінку з полем
майже вчетверо раніше. Аркуш з'явився приблизно тоді ж, коли й без параметра, але тепер він рендерився після
першого кадру, у фоні, і поле вже можна було бачити. Без параметра перший рендер одразу рахував триста зразків, і до
його кінця сторінка була порожньою.

Цей параметр корисний, коли початкове значення дороге для рендеру, а дешеву заглушку можна показати одразу. Якщо ж
`initialValue` рендериться так само дорого, як справжнє значення, виграшу немає.

## Ще три застереження

Довідник має ще кілька застережень. Перше стосується й сьогоднішньої практики: помилку, про яку воно попереджає,
ловлять приховані перевірки дня. Два інші зустрінуться вам пізніше.

- **Передавайте примітиви.** Примітивом називають рядок, число, логічне значення та інші значення, які не є
  об'єктами. Якщо створити об'єкт просто в тілі компонента й передати його в хук, він буде новим на кожному рендері, і
  `Object.is` ніколи не вважатиме його рівним старому. Тоді кожен рендер компонента планує зайвий фоновий рендер.
- **Ефекти фонового рендеру виконуються лише після його коміту.** Покинутий фоновий рендер ефектів не запускає. Наш
  ефект аркуша спрацював за слово один раз: поле `sheetCommits` дорівнювало 1.
- **`<Suspense>`.** Якщо фоновий рендер чекає даних, React не показує запасного вмісту межі, а лишає на екрані старе
  відкладене значення, поки дані не прийдуть. Межі `<Suspense>` ви вивчатимете в дні «`<Suspense>` і межі помилок».

## Третє число в журналі

Журнал вимірів, який ви завели в темі «Збірка, перший викот і журнал вимірів», після вчорашнього дня має два числа
INP. Сьогодні з'являється третє. Умови запишіть так само повно, як учора, щоб рядки можна було порівняти. Ось рядки
для нашої сторінки зразків з числами продакшн-збірки з розділу «Третє число INP» частини 1. Наш скрипт брав INP із
записів Event Timing, а ви запишіть той спосіб, яким міряли самі:

```text
| дата | «атлас», літера кожні 150 мс, аркуш оновлюється терміново; продакшн, 4×, Event Timing | — | 840 мс | — | — |
| дата | Те саме, useDeferredValue у панелі, аркуш у memo, напівпрозорість | — | 48 мс | — | — |
```

Порядок дій той самий, що вчора. Запишіть передбачення. Зберіть сторінку заміру й відкрийте її. Увімкніть уповільнення
в чотири рази й перезавантажте сторінку. Наберіть те саме слово в тому самому темпі кілька разів і візьміть медіану.
Перед кожним повтором перезавантажуйте сторінку: INP тримає найдовшу взаємодію, відколи сторінку відкрито, тому без
перезавантаження швидший повтор числа не зменшить. Окремо
перевірте очима дві речі, яких число не бачить: поле показує кожну літеру, а список стає напівпрозорим під час набору
й повертається до повної яскравості після нього. Де в інструментах розробника вмикається уповільнення, описала лекція
«Профайлер», а ми того вікна не відкривали.

## Типові хибні уявлення

**«`useDeferredValue` відкладає значення на якийсь час, як `setTimeout`».** Сталої затримки немає. Фоновий рендер
починається одразу після термінового, і без уповільнення аркуш з'являвся на 664-й мілісекунді від початку набору,
майже тоді ж, що й без хука, а з debounce на 300 мс на 962-й.

**«Досить відкласти значення, і список перестане гальмувати».** Без `memo` на аркуші INP був 584 мс, а викликів
зразка 1800 проти 1500 без хука. Терміновий рендер має пропускати повільний компонент.

**«Хук пришвидшує рендер».** Кожен рендер аркуша, що дійшов до коміту, так само викликав триста зразків, а медіани
`actualDuration`, 176 мс без хука і 183 мс з ним, лежать у розкидах одна одної. Змінилося лише те, коли рендер
відбувається і чи можна його перервати.

**«React рендерить компонент один раз на літеру».** Компонент з хуком React викликав двічі на кожну літеру: спершу зі
старим відкладеним значенням, потім з новим. Під час набору п'яти літер панель викликано одинадцять разів. Якщо ви
рахуєте виклики в режимі розробки всередині `<StrictMode>`, записів буде ще вдвічі більше: там React навмисно викликає
кожен компонент зайвий раз, щоб виявити нечисті рендери. У зібраній сторінці цього немає.

**«Debounce робить те саме, тільки простіше».** З літерою кожні 400 мс debounce дав INP 176 мс проти
48 мс, бо рендер після таймера не можна перервати.

**«Щоб показати, що список старий, треба окремий стан `isLoading`».** Досить порівняти `phrase !== deferredPhrase`.
Окремий стан тільки додасть ще один рендер.

**«`useDeferredValue` зменшує кількість запитів до сервера».** Не зменшує, і довідник каже про це окремим
застереженням. Для запитів потрібен debounce або кеш.

**«`initialValue` пришвидшує весь перший показ».** Він пришвидшує перше малювання лише тоді, коли `initialValue`
рендериться дешевше за справжнє значення. Аркуш з фразою все одно рендериться, тільки вже після першого кадру.

## Як це проявиться далі в React

- **День «Віртуалізація довгих списків».** Там ви зменшите саму роботу: малюватимете лише видимі рядки. INP набору у
  фільтр міряєте так само, як сьогодні, і отримаєте ще одне число в журнал.
- **День «`<Suspense>` і межі помилок».** Ви повернетеся до першого способу вжитку на сторінці `useDeferredValue`,
  підрозділу `Showing stale content while fresh content is loading`: відкладене значення лишає на екрані старі
  результати замість запасного вмісту, поки нові завантажуються.
- **Фаза 3, день «Маршрути».** Параметри адреси сторінки приходять із хука маршрутизатора, тобто ззовні. Якщо від
  такого параметра залежить повільний список, відкладене значення стане природним вибором.

## Перевірте себе

**1. Ви пишете компонент графіка, який отримує проп `range` від батька. Графік рендериться 300 мс. Чому ви не можете
скористатися `startTransition`, і що робите замість цього?**

<details><summary>Відповідь</summary>

Щоб загорнути оновлення в перехід, потрібна функція `set` стану `range`, а вона живе в батьківському компоненті. Ваш
компонент бачить лише значення. Тому ви викликаєте `useDeferredValue(range)` і передаєте відкладене значення в
повільну частину, загорнуту в `memo`.

</details>

**2. Під час набору слова з п'яти літер панель записала одинадцять викликів і сім комітів. Звідки два виклики на
літеру і чому комітів менше?**

<details><summary>Відповідь</summary>

На кожну літеру React спершу виконує терміновий рендер, у якому хук повертає старе значення, а потім фоновий, у якому
хук повертає нове. Термінові рендери дійшли до коміту всі п'ять. Фонові рендери для перших чотирьох літер перервала
наступна клавіша, тому до коміту дійшов лише останній. Ще один виклик і один коміт належать першому показу сторінки.

</details>

**3. Колега відклав значення, але поле гальмує так само. Лічильник показує 1800 викликів зразка за слово, а не
1500, як без хука. Що сталося?**

<details><summary>Відповідь</summary>

Повільний компонент не загорнуто в `memo`. У терміновому рендері кожної літери він отримує старе значення, але все
одно рендериться, і цей рендер перервати не можна. Фоновий рендер з новим значенням за швидкого набору встиг лише
раз, після останньої літери. Звідси п'ять рендерів по 300 викликів зі старим значенням і ще 300 з новим.

</details>

**4. Чим відкладене значення відрізняється від debounce на 300 мс? Назвіть дві відмінності й число, яке показує
кожну.**

<details><summary>Відповідь</summary>

Перша відмінність: немає сталої затримки. Без уповільнення аркуш з'являвся на 664-й мілісекунді від початку
набору з відкладеним значенням і на 962-й з debounce. Друга відмінність: фоновий рендер можна перервати. З літерою
кожні 400 мс debounce дав INP 176 мс, бо клавіша чекала кінця рендеру, а відкладене значення 48 мс.

</details>

**5. Як показати, що список застарів, якщо хук не дає `isPending`?**

<details><summary>Відповідь</summary>

Порівняти справжнє значення з відкладеним: `phrase !== deferredPhrase`. Поки вони різні, список показує старі дані, і
обгортку роблять напівпрозорою. Щойно фоновий рендер дійшов до коміту, значення збігаються, і прозорість
повертається до 1.

</details>

**6. Сторінка відкривається з фразою в адресі, і порожній екран висить півсекунди. Як допоможе `initialValue` і коли
він не допоможе?**

<details><summary>Відповідь</summary>

З `initialValue` перший рендер отримує задане значення, наприклад порожній рядок, і може показати дешеву заглушку.
Рендер зі справжнім значенням React планує у фоні, після першого кадру. У нашому замірі перше малювання настало на 108
мс замість 412 мс. Він не допоможе, якщо компонент рендерить `initialValue` так само дорого, як справжнє значення.

</details>

**7. Ви володієте сеттером стану фільтра. Що краще: перехід чи відкладене значення?**

<details><summary>Відповідь</summary>

Годиться будь-який з двох, і обидва потребують `memo` на повільному списку. Перехід позначає конкретне оновлення й дає
`isPending`, але вимагає двох станів, щоб не зламати поле. Відкладене значення обходиться одним станом і реагує на
будь-яку зміну значення. Якщо сеттера у вас немає, вибору немає: лише відкладене значення.

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| `useDeferredValue` | хук, який повертає відкладену копію значення |
| відкладене значення | значення, яке в терміновому рендері лишається старим, а у фоновому стає новим |
| терміновий рендер | рендер після дії людини; його не можна перервати |
| фоновий рендер | рендер із новим відкладеним значенням; має пріоритет переходу, тому його можна перервати |
| `initialValue` | другий параметр хука: значення для першого рендеру компонента, з React 19 |
| `isStale` | змінна з прикладу довідника: справжнє значення не дорівнює відкладеному |
| debounce | прийом, який оновлює результат лише після паузи в діях людини |
| throttle | прийом, який оновлює результат не частіше ніж раз на заданий проміжок |
| примітив | рядок, число, логічне значення чи інше значення, яке не є об'єктом |
| FCP | First Contentful Paint, момент, коли браузер уперше намалював текст чи зображення сторінки |

## Що читати далі

- [Розбір читання до цього дня](../reading/f2-d06-reading.md): що саме написано на сторінці `useDeferredValue` і де
  що шукати.
- useDeferredValue: сторінка довідника React з застереженнями, трьома способами вжитку й врізкою про debounce.
- useTransition: учорашня сторінка; її застереження пояснює, коли переходу недостатньо.
- memo: сторінка довідника; розділ про React Compiler пояснює, коли `memo` не потрібен.
- React 19: стаття блогу про випуск; розділ про `initialValue`.

---

Лекцію написано для цього плану. Вона спирається на документацію React, статтю блогу React про випуск React 19 і на
власне читання вихідного коду пакета `react-dom` 19.3.1, яке може не збігтися з іншими версіями. Усе переказано своїми
словами, а права на ці тексти належать їхнім авторам.
