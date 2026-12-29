# Лекція. Фаза 2, день 5. `useTransition` і перший замір INP

Людина друкує в полі, а літери з'являються із запізненням і пачками. Такий екран називають повільним, навіть якщо
решта застосунку працює добре. Сьогодні ви вперше виміряєте цю затримку числом, яке називається INP, а потім приберете
її хуком `useTransition`, не пришвидшивши при цьому жодного компонента. Лекція довга, бо поруч із кожним числом стоїть
код, який його дав. Скільки займає кожна частина, сказано в розділі «Як читати цю лекцію».

Числа в лекції отримано на React 19.3.1, Vite 8.3.6 і бібліотеці `web-vitals` 6.2.3 у браузері `chrome-headless-shell`
версії 158, тобто в Chromium без вікна, на одному ноутбуці під WSL. Літери набирали справжні події клавіатури, які
браузеру надсилав протокол інструментів розробника командою `Input.dispatchKeyEvent`. Процесор уповільнювала команда
того самого протоколу `Emulation.setCPUThrottlingRate`. Якщо біля числа не сказано іншого, його отримано на збірці для
профілювання (`vite build --mode profile`) з уповільненням у чотири рази, і це медіана семи прогонів. Де прогонів було
менше, про це сказано поруч. У вашому браузері й на вашому комп'ютері числа будуть іншими, тому порівнюйте
співвідношення, а не самі мілісекунди. Вікно Chrome DevTools ми не відкривали. Усе, що сказано про вкладку Performance
та її живі метрики, взято з документації, і біля кожного такого місця про це нагадано.

Практика дня просить зробити повільний список із фільтром. Щоб не показувати готового розв'язку, лекція бере інший
об'єкт: аркуш бейджів для конференції.

Приклади цієї лекції можна запустити самому. Вони лежать у теці `spa/src/lab/f2-d05/`, і цю теку ви створюєте самі.
Кожен блок коду з підписом «Файл …» збережіть за адресою з підпису. Блок із підписом «Частина файла …, окремо не
запускається» повторює шматок уже збереженого файла, тому зберігати його не треба. Сама тека є сторінкою для браузера:
у ній лежать `index.html` і `main.tsx`, а компоненти аркуша й редактори лежать у підтеці `badges/`. Параметр адреси
`?v=` обирає варіант редактора. Файл `tabs.test.tsx` запускає Vitest. Над кожним прикладом стоїть команда, яка його
запускає, і тека, з якої її виконують.

Перед першою збіркою поставте бібліотеку `web-vitals`. Файл `main.tsx` її імпортує, тому без неї збірка зупиниться. Що
це за бібліотека, пояснює частина 2.

```bash
cd ~/Projects/goal2learn/spa
npm install web-vitals
```

Файли з закінченням `.mjs` є скриптами, які виконує Node. Вони керують браузером Chrome, тому Chrome треба запустити
заздалегідь, в окремому терміналі, і не закривати, доки працюють скрипти:

```bash
"$CHROME_PATH" --headless --remote-debugging-port=9222 --user-data-dir="$(mktemp -d)" about:blank
```

Змінна `CHROME_PATH` містить шлях до Chrome. Як її задати, пояснила лекція «Інструменти браузера» фази 0, у розділі «Як
ми перевіряли браузер». Прапорець `--headless` запускає Chrome без вікна, а `--remote-debugging-port` відкриває порт,
через який скрипт надсилає команди. Прапорець `--user-data-dir` дає новий порожній профіль, щоб скрипт працював не у
вашому звичайному Chrome. Рядки `ERROR` і `WARNING`, які Chrome без вікна друкує під час запуску, нам не заважали. Коли
зайнято порт 9222, візьміть інший і передайте його скриптам змінною `CDP_PORT`, наприклад `CDP_PORT=9333 node …`.

Не видаляйте теку `spa/src/lab/f2-d05/` після першої частини: вона потрібна всім чотирьом, а практиці частин 1–3 не
заважає, бо практика лежить в іншій теці, `spa/src/lessons/f2-d05/`. Видаліть теку разом зі збірками всередині неї, коли
закінчите з лекцією частини 4 (команду дає перший крок практики тієї частини). Частина прикладів навмисно порушує
правила, і лінтер усього проєкту показував би ці помилки щоразу.

Сторінку збирає команда `npx vite build`, а команда `npx vite preview` віддає зібране й друкує адресу. Налаштування
лабораторії такі самі, як у лекції «Профайлер»: режим `profile` підставляє React для профілювання. Майже всі числа
лекції отримано на збірці для профілювання. Коли збережете файли частини 1, зберіть сторінку й запустіть сервер:

```bash
cd ~/Projects/goal2learn/spa
npx vite build src/lab/f2-d05 --config src/lab/f2-d05/lab.config.ts --mode profile --outDir dist-p
npx vite preview src/lab/f2-d05 --config src/lab/f2-d05/lab.config.ts --outDir dist-p --port 5211
```

Команда `vite preview` сама не закінчується: вона займає термінал, доки ви не натиснете Ctrl+C. Отже, вам потрібні три
термінали: у першому працює сервер, у другому Chrome, а в третьому ви запускаєте скрипти. Якщо скрипт одразу друкує
`TypeError: fetch failed` і `ECONNREFUSED 127.0.0.1:9222`, не запущено Chrome. Якщо скрипт довго мовчить, найімовірніше,
не запущено сервер: скрипт чекає на поле, якого на порожній сторінці немає. Тоді зупиніть його Ctrl+C.

Продакшн-збірка й сервер розробки потрібні лише для двох рядків таблиці в частині 2, розділ «Від чого залежить число».
Спершу зупиніть попередній `vite preview` клавішами Ctrl+C. Vite 8.4.6 не запускає другого `vite preview` того самого
проєкту, доки працює перший: він друкує `Found another Vite preview process for this project` і зупиняється, хоч порти й
різні. Цю перевірку вимикає прапорець `--bypass-lock`, але дві збірки водночас нам не потрібні.

```bash
# продакшн-збірка і її сервер
npx vite build src/lab/f2-d05 --config src/lab/f2-d05/lab.config.ts --outDir dist-prod
npx vite preview src/lab/f2-d05 --config src/lab/f2-d05/lab.config.ts --outDir dist-prod --port 5212
```

```bash
# сервер розробки; він може працювати поруч із vite preview
npx vite src/lab/f2-d05 --config src/lab/f2-d05/lab.config.ts --port 5213
```

Файл `spa/src/lab/f2-d05/lab.config.ts`:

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

Файл `spa/src/lab/f2-d05/index.html`:

```html
<!doctype html>
<div id="root"></div>
<script type="module" src="./main.tsx"></script>
```

Файл `main.tsx` обирає варіант, огортає його в `<Profiler>` і ставить спостерігачів, які складають заміри в масиви на
`window`. Кожну його частину лекція пояснює там, де вперше бере з неї число:

Файл `spa/src/lab/f2-d05/main.tsx`:

```tsx
import { Profiler, type ComponentType, type ProfilerOnRenderCallback } from 'react'
import { createRoot } from 'react-dom/client'
import { onINP, type INPMetric } from 'web-vitals'
import { counters } from './badges/counters'
import {
  MonolithEditor, NoMemoEditor, StandaloneEditor, TransitionEditor, TrapEditor, TrapLightEditor, UrgentEditor,
} from './badges/editors'

declare global {
  interface Window {
    lab: { counters: typeof counters }
    __rows: Row[]
    __events: { name: string; interactionId: number; startTime: number; processingStart: number; processingEnd: number; duration: number }[]
    __sheet: { event: string; changed: number; frame: number }[]
    __inp: { value: number; rating: string }[]
    __typingStart: number
  }
}

const params = new URLSearchParams(location.search)
const screens: Record<string, ComponentType> = {
  urgent: UrgentEditor, transition: TransitionEditor, nomemo: NoMemoEditor, monolith: MonolithEditor,
  trap: TrapEditor, traplight: TrapLightEditor, standalone: StandaloneEditor,
}
const Screen = screens[params.get('v') ?? 'urgent'] ?? UrgentEditor
window.lab = { counters }

// Записи браузера про події: округлені частини для таблиці й сирі числа для скрипту.
type Row = { name: string; id: number; delay: number; work: number; total: number }
const rows: Row[] = []
window.__rows = rows
const observer = new PerformanceObserver((list) => {
  for (const entry of list.getEntries() as PerformanceEventTiming[]) {
    if (entry.interactionId === 0) continue // подія не належить до жодної взаємодії
    rows.push({
      name: entry.name,
      id: entry.interactionId,
      delay: Math.round(entry.processingStart - entry.startTime),
      work: Math.round(entry.processingEnd - entry.processingStart),
      total: entry.duration,
    })
  }
})
observer.observe({ type: 'event', durationThreshold: 16, buffered: true })

window.__events = []
new PerformanceObserver((list) => {
  for (const e of list.getEntries() as PerformanceEventTiming[]) {
    if (e.interactionId === 0) continue
    const { name, interactionId, startTime, processingStart, processingEnd, duration } = e
    window.__events.push({ name, interactionId, startTime, processingStart, processingEnd, duration })
  }
}).observe({ type: 'event', durationThreshold: 16, buffered: true })

// коли аркуш у документі справді змінився і коли після цього настав наступний кадр
window.__sheet = []
const sheetWatcher = new MutationObserver((records) => {
  for (const record of records) {
    const el = record.target as HTMLElement
    const row = { event: el.dataset.event ?? '', changed: performance.now(), frame: 0 }
    window.__sheet.push(row)
    requestAnimationFrame(() => {
      const channel = new MessageChannel()
      channel.port1.onmessage = () => {
        row.frame = performance.now()
      }
      channel.port2.postMessage(null)
    })
  }
})
sheetWatcher.observe(document.getElementById('root')!, {
  subtree: true,
  attributes: true,
  attributeFilter: ['data-event'],
})

// INP від бібліотеки web-vitals; адреса з ?all=1 вмикає reportAllChanges.
window.__inp = []
onINP(
  (metric: INPMetric) => {
    window.__inp.push({ value: metric.value, rating: metric.rating })
    console.log('INP', metric.value, metric.rating)
  },
  { reportAllChanges: params.get('all') === '1' },
)
document.addEventListener('visibilitychange', () => console.log('visibilitychange:', document.visibilityState))
window.addEventListener('pagehide', () => console.log('pagehide'))

const onRender: ProfilerOnRenderCallback = (_id, phase, actual) => {
  counters.renderMs.push({ phase, actual, at: performance.now() })
}

createRoot(document.getElementById('root')!).render(
  <Profiler id="screen" onRender={onRender}>
    <Screen />
  </Profiler>,
)
```

**Після лекції ви зможете пояснити:**

- чому поле «замерзає», хоч обробник у ньому складається з одного рядка;
- що саме міряє INP, з яких трьох частин складається час однієї взаємодії і звідки взялися пороги 200 і 500 мс;
- як отримати це число трьома способами і коли функція `onINP` викликає ваш колбек;
- чим термінове оновлення відрізняється від нетермінового і що робить `startTransition`;
- як React перериває рендер переходу і що каже `isPending`;
- чому перехід не робить рендер швидшим, а лише не дає йому блокувати введення;
- за яких двох умов перехід нічого не дає;
- що бачить користувач, коли в перехід загорнуто стан самого поля;
- як записати два числа в журнал вимірів.

## Як читати цю лекцію

Лекція довга, тому її поділено на чотири частини. Кожна частина розрахована на один підхід. Між частинами можна
зупинитися на годину чи на день: кожна наступна починає з кількох речень про те, що з попередніх для неї потрібне.
Перші три частини закінчуються розділом «Що винести з частини» з кількома твердженнями, які варто забрати з собою, і
короткою зупинкою із запитаннями лише за цією частиною. Четверта частина закінчується запитаннями за всю лекцію.

Час у таблиці пораховано за обсягом тексту, по тисячі символів за хвилину, з округленням до п'яти хвилин угору. У час
першої частини входить вступ лекції і цей розділ, у час четвертої розділи від «Перевірте себе» до кінця. Запуск коду з
лекції іде понад цей час.

| Частина | Назва | Про що вона | Час | Що ви вмієте після неї |
|---|---|---|---|---|
| 1 | Поле, що замерзає, і що міряє INP | аркуш бейджів і поле, яке замерзає; як скрипт набирав слово й бачив поле по кадрах; що міряє INP; записи браузера й три частини кожної літери; одне число на сторінку; пороги 200 і 500 мс | 50 хвилин | розкласти час однієї взаємодії на три частини й прочитати INP сторінки із записів браузера |
| 2 | Як отримати число і що таке перехід | функція `onINP` і коли вона викликає колбек; живі метрики Chrome; від чого залежить число; штучна повільність і уповільнення процесора; термінові й нетермінові оновлення; що робить `startTransition`; одна літера крок за кроком | 30 хвилин | отримати INP функцією `onINP`, поставити замір в однакові умови і розділити стан на терміновий і перехідний |
| 3 | Межі переходу | як React перериває рендер переходу; що каже `isPending`; перерваний рендер і чистота; перехід не робить рендер швидшим; дві умови, без яких перехід не працює; пастка зі станом поля в переході | 25 хвилин | пояснити, чому перехід знижує INP, але не прискорює рендер, і перевірити, чи виконано обидві умови його роботи |
| 4 | Журнал і підсумок | що ще є на сторінках дня; два числа в журналі; типові хибні уявлення; запитання за всю лекцію | 15 хвилин | записати в журнал INP до й після переходу разом з умовами заміру |

**Разом на всю лекцію:** 115 хвилин.

## Частина 1 з 4. Поле, що замерзає, і що міряє INP

Ця частина починає з аркуша бейджів, у полі якого літери з'являються із запізненням і пачками. Ви побачите, що
насправді відбувається з кожною клавішею, і навчитеся міряти цю затримку числом INP, розкладаючи його на три частини.

## Поле, яке замерзає

Організатори конференції друкують бейджі. У полі вгорі вони набирають назву події, а нижче одразу бачать аркуш із
трьомастами бейджів. На кожному бейджі стоять назва події, ім'я гостя і візерунок. Візерунок є числом, яке
обчислюється з назви та імені, і саме він робить бейдж дорогим. Аркуш лежить у файлі `sheet.tsx`, а редактор у файлі
`editors.tsx`, де є й інші варіанти, про які йдеться далі. Об'єкт `counters` з окремого файла збирає заміри.

Файл `spa/src/lab/f2-d05/badges/counters.ts`:

```ts
export type CommitRecord = { event: string; at: number }

// Звичайний об'єкт поза React, у який досліди складають заміри.
export const counters = {
  sheetCalls: 0, // скільки разів React викликав компонент аркуша
  badgeCalls: 0, // скільки разів React викликав компонент бейджа
  sheetCommits: [] as CommitRecord[], // рендери аркуша, що дійшли до коміту
  pendingLog: [] as string[], // значення isPending у кожному коміті редактора
  renderMs: [] as { phase: string; actual: number; at: number }[], // onRender
}
```

Файл `spa/src/lab/f2-d05/badges/sheet.tsx`:

```tsx
import { memo, useEffect } from 'react'
import { counters } from './counters'

const GUESTS: string[] = Array.from({ length: 300 }, (_, i) => `Гість ${i + 1}`)

// Адреса з ?clock=1 вмикає повільність за годинником замість циклу на кроки.
const BY_CLOCK = new URLSearchParams(location.search).get('clock') === '1'

// Візерунок бейджа: число, обчислене з тексту сталою кількістю кроків.
function pattern(text: string): string {
  if (BY_CLOCK) {
    const end = performance.now() + 1
    while (performance.now() < end) {
      // чекаємо за годинником, як у прикладах документації
    }
    return 'clock'
  }
  let h = 7
  for (let step = 0; step < 36000; step++) {
    h = (h * 31 + text.charCodeAt(step % text.length) + step) % 1000003
  }
  return h.toString(16).padStart(5, '0')
}

function Badge({ event, guest }: { event: string; guest: string }) {
  counters.badgeCalls++ // виконується щоразу, коли React викликає компонент
  return (
    <li className="badge">
      <b>{event === '' ? 'без назви' : event}</b> <span>{guest}</span>{' '}
      <code>{pattern(event + guest)}</code>
    </li>
  )
}

export function PlainSheet({ event }: { event: string }) {
  counters.sheetCalls++
  useEffect(() => {
    // ефект без масиву залежностей виконується після кожного коміту, у якому React рендерив аркуш
    counters.sheetCommits.push({ event, at: performance.now() })
  })
  return (
    <ul id="sheet" data-event={event}>
      {GUESTS.map((guest) => (
        <Badge key={guest} event={event} guest={guest} />
      ))}
    </ul>
  )
}

export const BadgeSheet = memo(PlainSheet)

function MonolithSheetImpl({ event }: { event: string }) {
  counters.sheetCalls++
  useEffect(() => {
    counters.sheetCommits.push({ event, at: performance.now() })
  })
  const rows = GUESTS.map((guest) => {
    counters.badgeCalls++
    return (
      <li className="badge" key={guest}>
        <b>{event === '' ? 'без назви' : event}</b> <span>{guest}</span>{' '}
        <code>{pattern(event + guest)}</code>
      </li>
    )
  })
  return (
    <ul id="sheet" data-event={event}>
      {rows}
    </ul>
  )
}

export const MonolithSheet = memo(MonolithSheetImpl)
```

Частина файла `spa/src/lab/f2-d05/badges/editors.tsx`, окремо не запускається:

```tsx
export function UrgentEditor() {
  const [event, setEvent] = useState('')
  return (
    <>
      <label>
        Назва події <input id="event" value={event} onChange={(e) => setEvent(e.target.value)} />
      </label>
      <BadgeSheet event={event} />
    </>
  )
}
```

Файл `editors.tsx` містить ще шість редакторів, і `main.tsx` імпортує всі сім, тому збережіть файл повністю. Читати
його зараз не треба: решту редакторів покажуть і пояснять частини 2, 3 і 4. У час читання цей блок не входить.

<details><summary>Увесь файл `editors.tsx`</summary>

Файл `spa/src/lab/f2-d05/badges/editors.tsx`:

```tsx
import { startTransition as startAnyTransition, useEffect, useState, useTransition, type ChangeEvent } from 'react'
import { counters } from './counters'
import { BadgeSheet, MonolithSheet, PlainSheet } from './sheet'

export function UrgentEditor() {
  const [event, setEvent] = useState('')
  return (
    <>
      <label>
        Назва події <input id="event" value={event} onChange={(e) => setEvent(e.target.value)} />
      </label>
      <BadgeSheet event={event} />
    </>
  )
}

export function TransitionEditor() {
  const [draft, setDraft] = useState('')
  const [event, setEvent] = useState('')
  const [isPending, startTransition] = useTransition()

  useEffect(() => {
    counters.pendingLog.push(`${isPending ? 'pending' : 'ready'} поле="${draft}" аркуш="${event}"`)
  })

  function handleChange(e: ChangeEvent<HTMLInputElement>) {
    const next = e.target.value
    setDraft(next)
    startTransition(() => {
      setEvent(next)
    })
  }

  return (
    <>
      <label>
        Назва події <input id="event" value={draft} onChange={handleChange} />
      </label>
      <p id="status">{isPending ? 'Оновлюю аркуш…' : 'Аркуш відповідає полю'}</p>
      <BadgeSheet event={event} />
    </>
  )
}

// Той самий редактор із переходом, але аркуш без memo.
export function NoMemoEditor() {
  const [draft, setDraft] = useState('')
  const [event, setEvent] = useState('')
  const [isPending, startTransition] = useTransition()

  function handleChange(e: ChangeEvent<HTMLInputElement>) {
    const next = e.target.value
    setDraft(next)
    startTransition(() => {
      setEvent(next)
    })
  }

  return (
    <>
      <label>
        Назва події <input id="event" value={draft} onChange={handleChange} />
      </label>
      <p id="status">{isPending ? 'Оновлюю аркуш…' : 'Аркуш відповідає полю'}</p>
      <PlainSheet event={event} />
    </>
  )
}

// Той самий редактор із переходом, але весь аркуш є одним компонентом.
export function MonolithEditor() {
  const [draft, setDraft] = useState('')
  const [event, setEvent] = useState('')
  const [isPending, startTransition] = useTransition()

  function handleChange(e: ChangeEvent<HTMLInputElement>) {
    const next = e.target.value
    setDraft(next)
    startTransition(() => {
      setEvent(next)
    })
  }

  return (
    <>
      <label>
        Назва події <input id="event" value={draft} onChange={handleChange} />
      </label>
      <p id="status">{isPending ? 'Оновлюю аркуш…' : 'Аркуш відповідає полю'}</p>
      <MonolithSheet event={event} />
    </>
  )
}

// Помилка навмисна: стан самого поля оновлюється в переході.
export function TrapEditor() {
  const [event, setEvent] = useState('')
  const [, startTransition] = useTransition()

  function handleChange(e: ChangeEvent<HTMLInputElement>) {
    const next = e.target.value
    startTransition(() => {
      setEvent(next)
    })
  }

  return (
    <>
      <label>
        Назва події <input id="event" value={event} onChange={handleChange} />
      </label>
      <BadgeSheet event={event} />
    </>
  )
}

// Та сама помилка на легкому екрані: замість аркуша абзац.
export function TrapLightEditor() {
  const [event, setEvent] = useState('')
  const [, startTransition] = useTransition()

  function handleChange(e: ChangeEvent<HTMLInputElement>) {
    const next = e.target.value
    startTransition(() => {
      setEvent(next)
    })
  }

  return (
    <>
      <label>
        Назва події <input id="event" value={event} onChange={handleChange} />
      </label>
      <p>{event}</p>
    </>
  )
}

export function StandaloneEditor() {
  const [draft, setDraft] = useState('')
  const [event, setEvent] = useState('')

  function handleChange(e: ChangeEvent<HTMLInputElement>) {
    const next = e.target.value
    setDraft(next)
    startAnyTransition(() => {
      setEvent(next)
    })
  }

  return (
    <>
      <label>
        Назва події <input id="event" value={draft} onChange={handleChange} />
      </label>
      <BadgeSheet event={event} />
    </>
  )
}
```

</details>

У цьому коді варто помітити три речі.

- Функція `pattern` робить сталу кількість кроків. Якщо адреса сторінки має `?clock=1`, вона натомість чекає одну
  мілісекунду за годинником: ці два способи лекція порівняє в другій частині. Лекція «Профайлер» показала, чому
  повільність для досліду пишуть саме так: цикл, який чекає за годинником, під уповільненням процесора не
  розтягується. Скільки коштує один бейдж, ми поміряємо в частині 2.
- Аркуш загорнуто в `memo`, який ви вивчали вчора. Зараз він нічого не дає, бо проп `event` змінюється з кожною
  літерою. Він знадобиться далі.
- Поле кероване, як у лекції «Події й стан»: один стан `event` іде і в `value` поля, і в аркуш.

Рядки з `counters` і атрибут `data-event` у списку потрібні для заміру. Лекція пояснює кожен такий рядок там, де
вперше бере з нього число. Компонент `MonolithSheet` знадобиться в третій частині.

### Як ми набирали слово

Наберімо слово «форум» так, як друкує вправна людина: одна літера кожні 150 мс. У наших прогонах клавіші натискав
скрипт `type.mjs` на Node, який керує браузером через протокол інструментів розробника. Кожен прогін він відкриває в
новій вкладці. Ось увесь скрипт; далі лекція розбирає його частини там, де бере з них числа:

Файл `spa/src/lab/f2-d05/type.mjs`:

```js
// Набирає слово справжніми подіями клавіатури й друкує заміри кожного прогону та їхні медіани.
// Chrome треба запустити заздалегідь командою зі вступу лекції; порт 9222 або той, що в змінній CDP_PORT
// Виклик: node type.mjs АДРЕСА ВАРІАНТ УПОВІЛЬНЕННЯ ІНТЕРВАЛ_МС СЛОВО ПРОГОНІВ [--show] [--table] [--all] [--clock] [--pairs]
//   наприклад: node src/lab/f2-d05/type.mjs http://localhost:5211/ urgent 4 150 форум 7
const [base, variant, rate, interval, word, runsArg] = process.argv.slice(2)
const flags = new Set(process.argv.slice(8))
const port = process.env.CDP_PORT ?? '9222'
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

// Підключення до однієї вкладки; кожен прогін відкриває нову вкладку.
async function openTab() {
  const target = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json()
  const ws = new WebSocket(target.webSocketDebuggerUrl)
  await new Promise((r) => ws.addEventListener('open', r, { once: true }))
  let id = 0
  const pending = new Map()
  const consoleLines = []
  ws.addEventListener('message', (e) => {
    const msg = JSON.parse(e.data)
    if (msg.id) pending.get(msg.id)?.(msg.result)
    if (msg.method === 'Runtime.consoleAPICalled') consoleLines.push(msg.params.args.map((a) => a.value).join(' '))
  })
  const send = (method, params = {}) => new Promise((r) => { pending.set(++id, r); ws.send(JSON.stringify({ id, method, params })) })
  const evaluate = async (expression) => (await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result.value
  await send('Runtime.enable')
  const close = async () => { ws.close(); await fetch(`http://127.0.0.1:${port}/json/close/${target.id}`) }
  return { send, evaluate, close, consoleLines, targetId: target.id }
}

const KEYS = { ф: ['KeyA', 65], о: ['KeyJ', 74], р: ['KeyH', 72], у: ['KeyE', 69], м: ['KeyV', 86] }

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

// Що бачить людина: курсор у полі, моменти клавіш і вміст поля в кожному кадрі.
const WATCH = `
const input = document.getElementById('event')
input.focus() // ставимо курсор у поле без клацання
window.__field = [] // що показувало поле і з якого моменту
window.__keys = [] // коли сторінка отримала кожну клавішу
input.addEventListener('keydown', (e) => window.__keys.push({ key: e.key, at: performance.now() }), true)
let last = null
const tick = () => {
  // раз на кадр порівнюємо вміст поля з попереднім і записуємо лише зміни
  if (input.value !== last) {
    last = input.value
    window.__field.push({ value: last, at: performance.now() })
  }
  requestAnimationFrame(tick)
}
requestAnimationFrame(tick)
`

// Зводить сирі записи браузера в одну взаємодію на клавішу.
function interactions(events) {
  const byId = new Map()
  for (const e of events) byId.set(e.interactionId, [...(byId.get(e.interactionId) ?? []), e])
  const rows = []
  for (const [id, list] of byId) {
    // найдовша подія взаємодії: її duration і є часом усієї взаємодії
    const worst = list.reduce((a, b) => (b.duration > a.duration ? b : a))
    // частини рахуємо за подіями натискання, без keyup
    const down = list.filter((e) => e.name !== 'keyup')
    const src = down.length ? down : list
    const start = Math.min(...src.map((e) => e.startTime))
    const pStart = Math.min(...src.map((e) => e.processingStart))
    const pEnd = Math.max(...src.map((e) => e.processingEnd))
    const dur = Math.max(...src.map((e) => e.duration))
    rows.push({
      id,
      names: list.map((e) => e.name).join('+'),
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

const version = (await (await fetch(`http://127.0.0.1:${port}/json/version`)).json()).Browser
const query = `?v=${variant}${flags.has('--all') ? '&all=1' : ''}${flags.has('--clock') ? '&clock=1' : ''}`
const rows = []
const details = []
for (let run = 0; run < Number(runsArg); run++) {
  const page = await openTab()
  await page.send('Page.enable')
  await page.send('Emulation.setCPUThrottlingRate', { rate: Number(rate) })
  await page.send('Page.navigate', { url: base + query })
  await page.evaluate(`new Promise((r) => { const wait = () => (document.getElementById('event') ? setTimeout(r, 500) : setTimeout(wait, 50)); wait() })`)
  await page.evaluate(WATCH + '; window.__typingStart = performance.now()')
  await typeWord(page, word, Number(interval))
  // чекаємо, доки аркуш дорендериться: стан 'Оновлюю аркуш…' зник, і минула ще секунда
  await page.evaluate(`new Promise((r) => { const wait = () => (document.getElementById('status')?.textContent === 'Оновлюю аркуш…' ? setTimeout(wait, 50) : setTimeout(r, 1500)); wait() })`)
  const out = await page.evaluate(`({ keys: window.__keys, field: window.__field, final: document.getElementById('event').value })`)
  const b = await page.evaluate(`({ c: window.lab.counters, events: window.__events, raw: window.__rows, sheetLog: window.__sheet, inp: window.__inp, typingStart: window.__typingStart })`)
  const ints = interactions(b.events)
  if (flags.has('--show')) {
    const t0 = out.keys[0].at
    console.log(`${version} | ${variant} | уповільнення ${rate}× | інтервал ${interval} мс`)
    console.log('клавіші:', out.keys.map((k) => `${k.key}@${(k.at - t0).toFixed(0)}`).join(' '))
    console.log(
      'поле по кадрах:',
      out.field.map((f) => `${JSON.stringify(f.value)}@${(f.at - t0).toFixed(0)}`).join(' '),
    )
    console.log('наприкінці в полі:', JSON.stringify(out.final))
  }
  if (flags.has('--table')) {
    console.table(b.raw)
    console.table(ints)
    console.log('консоль:', page.consoleLines.filter((l) => l.startsWith('INP')).join(' | '))
    console.log('isPending:', b.c.pendingLog.join(' | '))
  }
  details.push(
    `${run} ` +
      ints.map((x) => `${x.inputDelay}+${x.processing}+${x.presentation}=${x.duration}`).join(' | ') +
      '  || onRender: ' +
      b.c.renderMs.slice(1).map((x) => `${x.actual.toFixed(0)}@${(x.at - b.typingStart).toFixed(0)}`).join(' ') +
      ' || клавіші: ' +
      ints.map((x) => (x.start - b.typingStart).toFixed(0)).join(' '),
  )
  const last = b.sheetLog.at(-1) // остання зміна аркуша, яку бачив sheetWatcher
  const lastKey = ints.at(-1) // остання клавіша
  rows.push({
    inp: ints.length ? Math.max(...ints.map((x) => x.duration)) : 0,
    vitals: b.inp.length ? b.inp.at(-1).value : 0,
    renderMax: +Math.max(0, ...b.c.renderMs.slice(1).map((x) => x.actual)).toFixed(0),
    toSheet: last ? +(last.frame - b.typingStart).toFixed(0) : 0, // від початку набору
    lastKeyToSheet: last && lastKey ? +(last.frame - lastKey.start).toFixed(0) : 0, // від останньої клавіші
    maxDelay: ints.length ? Math.max(...ints.map((x) => x.inputDelay)) : 0,
    sheetCalls: b.c.sheetCalls - 1,
    badgeCalls: b.c.badgeCalls - 300, // 300 викликів належать першому показу
    sheetCommits: b.c.sheetCommits.length - 1,
    domChanges: b.sheetLog.map((x) => x.event).join(','), // значення data-event, які бачив sheetWatcher
  })
  await page.close()
}
for (const line of details) console.log(line)
if (flags.has('--pairs')) rows.forEach((r, i) => console.log(`прогін ${i}: inp ${r.inp} | vitals ${r.vitals}`))
const num = (k) => rows.map((r) => r[k])
for (const k of ['inp', 'vitals', 'renderMax', 'toSheet', 'lastKeyToSheet', 'maxDelay', 'sheetCalls', 'badgeCalls', 'sheetCommits']) {
  console.log(k.padEnd(15), 'медіана', median(num(k)), '| від', Math.min(...num(k)), 'до', Math.max(...num(k)))
}
console.log('domChanges:', [...new Set(num('domChanges'))].join(' / '))
```

Скрипт отримує адресу збірки, варіант, уповільнення, інтервал між літерами, слово й кількість прогонів. Прапорці в
кінці вмикають додатковий друк: `--show` показує поле по кадрах, `--table` друкує таблиці записів браузера, `--all`
вмикає `reportAllChanges`, а `--clock` повільність за годинником. Наприклад, сім прогонів варіанта з терміновим
оновленням дає така команда, з теки `spa`:

```bash
node src/lab/f2-d05/type.mjs http://localhost:5211/ urgent 4 150 форум 7
```

Ось його функція набору. Виклик `page.send` надсилає браузеру одну команду протоколу:

Частина файла `spa/src/lab/f2-d05/type.mjs`, окремо не запускається:

```js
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
```

Головне тут у розкладі. Кожна команда чекає свого моменту `i * intervalMs` і не чекає, поки сторінка впорається з
попередньою літерою. Людина теж не чекає, а друкує далі. Перед набором скрипт уповільнює процесор таким рядком, де
`rate` дорівнює 4:

Частина файла `spa/src/lab/f2-d05/type.mjs`, окремо не запускається:

```js
  await page.send('Emulation.setCPUThrottlingRate', { rate: Number(rate) })
```

### Що бачить людина

Щоб побачити те саме, що бачить людина, скрипт перед набором виконує на сторінці такий код:

Частина файла `spa/src/lab/f2-d05/type.mjs`, окремо не запускається:

```js
const input = document.getElementById('event')
input.focus() // ставимо курсор у поле без клацання
window.__field = [] // що показувало поле і з якого моменту
window.__keys = [] // коли сторінка отримала кожну клавішу
input.addEventListener('keydown', (e) => window.__keys.push({ key: e.key, at: performance.now() }), true)
let last = null
const tick = () => {
  // раз на кадр порівнюємо вміст поля з попереднім і записуємо лише зміни
  if (input.value !== last) {
    last = input.value
    window.__field.push({ value: last, at: performance.now() })
  }
  requestAnimationFrame(tick)
}
requestAnimationFrame(tick)
```

Функцію `requestAnimationFrame` ви знаєте з лекції «Як браузер малює»: браузер викликає передану функцію перед кожним
кадром. Тому масив `__field` містить те, що могло потрапити на екран. Після набору скрипт читає обидва масиви зі
сторінки в змінну `out` і з прапорцем `--show` друкує їх. Час він рахує від моменту, коли сторінка отримала першу
клавішу:

Частина файла `spa/src/lab/f2-d05/type.mjs`, окремо не запускається:

```js
    const t0 = out.keys[0].at
    console.log(`${version} | ${variant} | уповільнення ${rate}× | інтервал ${interval} мс`)
    console.log('клавіші:', out.keys.map((k) => `${k.key}@${(k.at - t0).toFixed(0)}`).join(' '))
    console.log(
      'поле по кадрах:',
      out.field.map((f) => `${JSON.stringify(f.value)}@${(f.at - t0).toFixed(0)}`).join(' '),
    )
    console.log('наприкінці в полі:', JSON.stringify(out.final))
```

Ось вивід одного прогону, який дала команда
`node src/lab/f2-d05/type.mjs http://localhost:5211/ urgent 4 150 форум 1 --show --table --all`. Слово `urgent` у
першому рядку є назвою варіанта, у якому оновлення аркуша термінове:

```text
HeadlessChrome/158.0.8127.88 | urgent | уповільнення 4× | інтервал 150 мс
клавіші: ф@0 о@312 р@561 у@820 м@1096
поле по кадрах: ""@-10 "фор"@805 "форум"@1373
наприкінці в полі: "форум"
```

Запис `"фор"@805` означає, що з 805-ї мілісекунди поле показувало «фор». Від'ємне число в першому записі означає момент
до першої клавіші: спостереження почалося за 10 мс до набору.

Рядок `клавіші` показує першу половину проблеми. Скрипт надіслав клавіші на 0, 150, 300, 450 і 600 мс, а сторінка
отримала їх на 0, 312, 561, 820 і 1096 мс. Рядок `поле по кадрах` показує другу половину. Понад три чверті секунди поле
було порожнім. Потім у ньому з'явилися одразу три літери, а ще через пів секунди решта дві. Людина закінчила друкувати
на 600-й мілісекунді, а слово побачила на 1373-й. Обробник `onChange` при цьому складається з одного виклику
`setEvent`. Що ж триває так довго?

Відповідь дає лекція «Пакетування оновлень». Після натискання клавіші React рендерить у мікрозадачі, тобто одразу
після обробника й до того, як браузер отримає керування. Рендер трьохсот бейджів на цій машині триває близько чверті
секунди, а точне число дасть частина 2. Увесь цей час головний потік зайнятий: він не може ні намалювати кадр, ні взятися
за наступну клавішу. Лекція «Як браузер малює» пояснила, що довга задача блокує і JavaScript, і малювання разом.

Тепер цю затримку треба виміряти, бо правило фази забороняє оптимізувати без числа.

## Що міряє INP

Лекція «Як браузер малює» вже дала означення. **INP** (Interaction to Next Paint, від взаємодії до наступного
малювання) є часом від дії людини до наступного кадру, який браузер покаже після цієї дії. Там частини цього часу були
показані на вигаданих числах, а сьогодні ви побачите їх на справжніх.

**Взаємодією** стаття web.dev називає групу подій, які браузер надсилає під час одного жесту людини. Для клавіші це
події `keydown`, `keypress` і `keyup`. Рахуються лише клацання, дотики й натискання клавіш, а прокручування й
наведення вказівника не рахуються. Час однієї взаємодії складається з трьох частин.

| Частина | Що це | Хто в ній винен |
|---------|-------|-----------------|
| затримка вводу, input delay | час від дії до початку першого обробника | головний потік зайнятий чимось іншим |
| робота обробників, processing duration | час, поки виконуються всі обробники цієї взаємодії | ваш код і рендер React, запущений із обробника |
| затримка до кадру, presentation delay | час від кінця обробників до показу кадру | стилі, компонування, малювання та все, що встигло вклинитися |

### Записи браузера

Ці три частини можна побачити без жодної бібліотеки. Браузер сам записує час кожної події, яку викликала дія людини.
Цей механізм називається Event Timing API. Записи отримують через `PerformanceObserver`, тобто спостерігача, якому
браузер передає нові записи певного типу:

Частина файла `spa/src/lab/f2-d05/main.tsx`, окремо не запускається:

```ts
type Row = { name: string; id: number; delay: number; work: number; total: number }
const rows: Row[] = []
window.__rows = rows
const observer = new PerformanceObserver((list) => {
  for (const entry of list.getEntries() as PerformanceEventTiming[]) {
    if (entry.interactionId === 0) continue // подія не належить до жодної взаємодії
    rows.push({
      name: entry.name,
      id: entry.interactionId,
      delay: Math.round(entry.processingStart - entry.startTime),
      work: Math.round(entry.processingEnd - entry.processingStart),
      total: entry.duration,
    })
  }
})
observer.observe({ type: 'event', durationThreshold: 16, buffered: true })
```

Розберімо цей код рядками.

- `type: 'event'` просить записи про події. Кожен запис є об'єктом `PerformanceEventTiming`.
- `durationThreshold: 16` знижує поріг. Сторінка MDN каже, що без цього параметра надходять лише записи від 104 мс, а
  менше за 16 мс поставити не можна.
- `buffered: true` просить віддати й ті записи, які браузер зібрав до створення спостерігача. MDN уточнює: наперед
  браузер зберігає лише записи від 104 мс, і параметр `durationThreshold` цього не змінює. Тому спостерігача створюють
  якомога раніше, до першої дії людини.
- `startTime` є моментом створення події, тобто приблизно моментом дії людини. `processingStart` і `processingEnd`
  позначають початок і кінець роботи обробників. Тому перша різниця дає затримку вводу, а друга дає роботу обробників.
- `duration` є часом від `startTime` до наступного малювання. Браузер округлює його до 8 мс, тому всі значення в
  колонці `total` кратні восьми.
- `interactionId` однаковий в усіх подій однієї взаємодії. Для подій поза взаємодією він дорівнює нулю.

Цей код працював на сторінці під час того самого прогону, що й у виводі вище. Масив ще записано у `window.__rows`,
щоб скрипт міг прочитати його зі сторінки. Після набору скрипт із прапорцем `--table` надрукував цей масив викликом
`console.table`. Ось усі п'ятнадцять рядків, по три на кожну літеру:

```text
┌─────────┬────────────┬──────┬───────┬──────┬───────┐
│ (index) │ name       │ id   │ delay │ work │ total │
├─────────┼────────────┼──────┼───────┼──────┼───────┤
│ 0       │ 'keydown'  │ 7412 │ 7     │ 2    │ 824   │
│ 1       │ 'keypress' │ 7412 │ 8     │ 309  │ 824   │
│ 2       │ 'keyup'    │ 7412 │ 269   │ 0    │ 776   │
│ 3       │ 'keydown'  │ 7419 │ 169   │ 1    │ 680   │
│ 4       │ 'keypress' │ 7419 │ 170   │ 249  │ 680   │
│ 5       │ 'keyup'    │ 7419 │ 369   │ 0    │ 624   │
│ 6       │ 'keydown'  │ 7426 │ 269   │ 0    │ 528   │
│ 7       │ 'keypress' │ 7426 │ 269   │ 234  │ 528   │
│ 8       │ 'keyup'    │ 7426 │ 477   │ 0    │ 1040  │
│ 9       │ 'keydown'  │ 7433 │ 377   │ 0    │ 944   │
│ 10      │ 'keypress' │ 7433 │ 378   │ 275  │ 944   │
│ 11      │ 'keyup'    │ 7433 │ 603   │ 0    │ 896   │
│ 12      │ 'keydown'  │ 7440 │ 504   │ 0    │ 792   │
│ 13      │ 'keypress' │ 7440 │ 504   │ 267  │ 792   │
│ 14      │ 'keyup'    │ 7440 │ 722   │ 0    │ 744   │
└─────────┴────────────┴──────┴───────┴──────┴───────┘
```

Цей вивід показує, як читати записи.

- Три події з однаковим `id` складають одну взаємодію. Її час дорівнює найбільшому `total` серед них. Для літери «ф»
  це 824 мс, а для літери «р» 1040 мс, і тут найдовшою подією виявився `keyup`.
- Уся робота лежить у події `keypress`. У нашому запуску саме під час неї браузер вставляв літеру в поле й повідомляв
  про зміну, а на цю зміну реагує ваш `onChange`. Самі ви подію `keypress` не слухайте: MDN називає її застарілою. Тут
  вона є лише тому, що браузер досі її надсилає.
- Подія `keyup` сама нічого не робить, але теж довго чекає: клавішу відпустили через 50 мс після натискання, коли
  потік ще рендерив.

### Три частини кожної літери

Щоб звести три події клавіші в один рядок, у досліді працював другий такий самий спостерігач. Він складав у масив
`window.__events` числа кожного запису без округлення: `startTime`, `processingStart`, `processingEnd` і `duration`.
Скрипт групує ці записи за `interactionId` у функції `interactions` і для кожної групи рахує частини. Масив `rows` тут
належить цій функції: це не той масив, у який писав спостерігач.

Частина файла `spa/src/lab/f2-d05/type.mjs`, окремо не запускається:

```js
function interactions(events) {
  const byId = new Map()
  for (const e of events) byId.set(e.interactionId, [...(byId.get(e.interactionId) ?? []), e])
  const rows = []
  for (const [id, list] of byId) {
    // найдовша подія взаємодії: її duration і є часом усієї взаємодії
    const worst = list.reduce((a, b) => (b.duration > a.duration ? b : a))
    // частини рахуємо за подіями натискання, без keyup
    const down = list.filter((e) => e.name !== 'keyup')
    const src = down.length ? down : list
    const start = Math.min(...src.map((e) => e.startTime))
    const pStart = Math.min(...src.map((e) => e.processingStart))
    const pEnd = Math.max(...src.map((e) => e.processingEnd))
    const dur = Math.max(...src.map((e) => e.duration))
    rows.push({
      id,
      names: list.map((e) => e.name).join('+'),
      start: +start.toFixed(1),
      inputDelay: +(pStart - start).toFixed(1), // затримка вводу
      processing: +(pEnd - pStart).toFixed(1), // робота обробників
      presentation: +(start + dur - pEnd).toFixed(1), // затримка до кадру
      duration: worst.duration,
    })
  }
  return rows.sort((a, b) => a.start - b.start)
}
```

Для того самого прогону `console.table(ints)` надрукував п'ять рядків, по одному на літеру:

```text
┌─────────┬──────┬──────────────────────────┬────────┬────────────┬────────────┬──────────────┬──────────┐
│ (index) │ id   │ names                    │ start  │ inputDelay │ processing │ presentation │ duration │
├─────────┼──────┼──────────────────────────┼────────┼────────────┼────────────┼──────────────┼──────────┤
│ 0       │ 7412 │ 'keydown+keypress+keyup' │ 1002.2 │ 6.7        │ 310.4      │ 506.9        │ 824      │
│ 1       │ 7419 │ 'keydown+keypress+keyup' │ 1151.1 │ 169.2      │ 249.2      │ 261.6        │ 680      │
│ 2       │ 7426 │ 'keydown+keypress+keyup' │ 1301.2 │ 269.2      │ 233.9      │ 24.9         │ 1040     │
│ 3       │ 7433 │ 'keydown+keypress+keyup' │ 1451.8 │ 377.4      │ 275.4      │ 291.2        │ 944      │
│ 4       │ 7440 │ 'keydown+keypress+keyup' │ 1601.6 │ 504.1      │ 267.2      │ 20.7         │ 792      │
└─────────┴──────┴──────────────────────────┴────────┴────────────┴────────────┴──────────────┴──────────┘
```

Рядки йдуть у порядку літер: «ф», «о», «р», «у», «м». Усі числа подано в мілісекундах. Колонка `start` рахує час від
відкриття сторінки. Якщо відняти від неї 1002.2, натискання припадуть на 0, 149, 299, 450 і 599 мс. Колонки
`inputDelay`, `processing` і `presentation` є трьома частинами, а `duration` є часом усієї взаємодії. Зазвичай він
дорівнює сумі трьох частин. У рядку літери «р» сума дає 528 мс, а `duration` дорівнює 1040 мс: частини функція рахує
за подіями натискання, без `keyup`, а час взаємодії бере з найдовшої події, і нею тут виявився `keyup`, який чекав
пізнішого кадру.

Прочитаймо цю таблицю як розклад головного потоку. Початок обробників дорівнює часу натискання плюс `inputDelay`, а
кінець дорівнює початку плюс `processing`. Наприклад, для літери «о» це 148.9 + 169.2 = 318.1 і 318.1 + 249.2 = 567.3.

| Час, мс | Що робить головний потік |
|---------|--------------------------|
| 7–317 | обробники літери «ф»: React рендерить аркуш зі словом «ф» |
| 318–567 | обробники літери «о», яка чекала з моменту 149 |
| 568–802 | обробники літери «р», яка чекала з моменту 299 |
| 802–827 | браузер готує кадр, і в полі з'являється «фор» |
| 827–1102 | обробники літери «у», яка чекала з моменту 450 |
| 1104–1371 | обробники літери «м», яка чекала з моменту 599 |
| після 1371 | браузер готує кадр, і в полі з'являється «форум» |

Тепер кожна колонка має пояснення.

- **Робота обробників**, колонка `processing`, майже однакова в усіх літер, від 234 до 310 мс. Це рендер аркуша.
- **Затримка вводу**, колонка `inputDelay`, росте з кожною літерою: 7, 169, 269, 377, 504 мс. Людина натискає клавішу
  кожні 150 мс, а обробники однієї літери займають потік на 234–310 мс, тому черга довшає.
- **Затримка до кадру**, колонка `presentation`, велика там, де браузер після обробників не намалював кадр, а взявся
  за наступну клавішу з черги. Літера «ф» чекала кадру 507 мс, бо перед малюванням браузер опрацював ще й «о» та «р».
  Чому браузер намалював кадр саме після «р» і після «м», а не після кожної літери, ми не з'ясовували. В інших
  прогонах перший кадр показував дві літери, як-от `"фо"`, або три.

Найдовшою вийшла взаємодія літери «р»: від натискання до кадру, у якому браузер закінчив і її `keyup`, минуло 1040 мс.

### Одне число на сторінку

INP сторінки є найгіршою взаємодією за весь візит. Стаття web.dev уточнює: на кожні 50 взаємодій одну найгіршу
відкидають, щоб випадковий збій не псував оцінку. У цьому сеансі взаємодій п'ять, тому INP дорівнює найбільшому
значенню в колонці `duration`, тобто 1040 мс.

Один прогін може бути випадковим. Тому той самий набір ми повторили сім разів, щоразу в новій вкладці. Скрипт бере INP
кожного прогону й друкує медіану та межі. Тут `ints` є результатом функції, показаної вище, а `rows` цього разу є
масивом прогонів. Решту полів об'єкта показано далі, там, де лекція бере з них числа:

Частина файла `spa/src/lab/f2-d05/type.mjs`, окремо не запускається:

```js
const median = (xs) => {
  const s = [...xs].sort((a, b) => a - b)
  return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2
}
```

Частина файла `spa/src/lab/f2-d05/type.mjs`, окремо не запускається:

```js
    inp: ints.length ? Math.max(...ints.map((x) => x.duration)) : 0,
```

Частина файла `spa/src/lab/f2-d05/type.mjs`, окремо не запускається:

```js
const num = (k) => rows.map((r) => r[k])
for (const k of ['inp', 'vitals', 'renderMax', 'toSheet', 'lastKeyToSheet', 'maxDelay', 'sheetCalls', 'badgeCalls', 'sheetCommits']) {
  console.log(k.padEnd(15), 'медіана', median(num(k)), '| від', Math.min(...num(k)), 'до', Math.max(...num(k)))
}
```

Команда `node src/lab/f2-d05/type.mjs http://localhost:5211/ urgent 4 150 форум 7` надрукувала серед інших рядок:

```text
inp             медіана 1120 | від 1064 до 1448
```

Отже, число «до» для цього екрана таке: медіана 1120 мс, а в окремих прогонах від 1064 до 1448 мс. Прогін із таблиці
вище до цих семи не входить.

Зверніть увагу, чого INP не міряє. Він не знає, коли оновився аркуш. Його цікавить лише наступний кадр після дії, хоч
би що цей кадр показав. Стаття web.dev каже про це прямо: показник задумано не для всіх наслідків взаємодії, а для
часу, протягом якого було заблоковане наступне малювання. Запам'ятайте це, бо саме на цьому тримається сьогоднішнє
рішення.

### Пороги

| Значення INP | Оцінка web.dev |
|--------------|----------------|
| до 200 мс включно | добре |
| понад 200 мс і до 500 мс включно | потребує поліпшення |
| понад 500 мс | погано |

Стаття `How the Core Web Vitals metrics thresholds were defined` пояснює, звідки ці числа. Дослідження сприйняття
сходяться на тому, що відповідь у межах приблизно 100 мс людина відчуває як наслідок власної дії. Проте поріг має бути
ще й досяжним. За даними, які Chrome зібрав у користувачів у травні 2022 року, в 100 мс вкладалося лише 12 % сайтів на
телефонах, а у 200 мс 56 %. Тому «добре» поставили на 200 мс. Поріг «погано» теж послабили, з 300 до 500 мс, бо за 300
мс поганими виявилися б 55 % із десяти тисяч найпопулярніших сайтів на телефонах.

Із цього випливають два застереження. Значення 200 мс не означає «миттєво», тому число 190 мс ще не привід зупинятися.
А самі пороги web.dev прикладає до 75-го перцентиля візитів справжніх користувачів, як пояснила лекція «Інструменти
браузера». Ваше число походить з одного сеансу на одному комп'ютері, тому для нього пороги є орієнтиром, а не вироком.

## Що винести з частини 1

- Обробник з одним `setEvent` повільний, бо після нього React у мікрозадачі рендерить увесь аркуш, і головний потік не
  може ні намалювати кадр, ні взятися за наступну клавішу.
- INP є часом від дії людини до наступного кадру. Рахуються клацання, дотики й клавіші.
- Час взаємодії складається із затримки вводу, роботи обробників і затримки до кадру.
- Браузер записує ці частини через Event Timing API, а `PerformanceObserver` з `durationThreshold: 16` їх отримує.
- Коли людина друкує швидше, ніж потік звільняється, затримка вводу росте з кожною літерою.
- INP сторінки є найгіршою взаємодією візиту. Добре до 200 мс, погано понад 500 мс, а пороги прикладають до 75-го
  перцентиля справжніх візитів.

## Зупинка після частини 1: перевірте себе

**1. Скрипт надіслав клавіші кожні 150 мс, а сторінка отримала їх на 0, 312, 561, 820 і 1096 мс. Чому?**

<details><summary>Відповідь</summary>

Кожна клавіша запускала рендер аркуша приблизно на 250–300 мс. Поки потік зайнятий, наступна клавіша чекає, тому черга
довшає.

</details>

**2. У якій частині часу взаємодії лежить рендер аркуша?**

<details><summary>Відповідь</summary>

У роботі обробників, бо React рендерить у мікрозадачі одразу після `onChange`, і браузер рахує цей час до кінця
обробників.

</details>

**3. Чи знає INP, коли оновився сам аркуш?**

<details><summary>Відповідь</summary>

Ні. INP міряє лише час до наступного кадру після дії, хоч би що цей кадр показав.

</details>

## Частина 2 з 4. Як отримати число і що таке перехід

Перша частина показала, що міряє INP, і дала число «до»: 1120 мс. Ця частина показує ще два способи отримати число,
умови, від яких воно залежить, і хук `useTransition`, який розділяє одне натискання на термінове й нетермінове
оновлення.

## Як отримати число

Картка дня називає два способи: живі метрики й функцію `onINP`. Третій спосіб ви бачили в частині 1: це записи
браузера. Він не потребує бібліотеки й показує всі три частини, тому таблиці цієї лекції зроблено ним. Тепер два
способи з картки.

### Функція `onINP` з бібліотеки `web-vitals`

Бібліотеку `web-vitals` пише команда Chrome. Вона читає ті самі записи й рахує показник так, як його рахує сам Chrome.
Її ставить команда `npm install web-vitals` зі вступу лекції. Ми працювали з версією 6.2.3.

Частина файла `spa/src/lab/f2-d05/main.tsx`, окремо не запускається:

```ts
// INP від бібліотеки web-vitals; адреса з ?all=1 вмикає reportAllChanges.
window.__inp = []
onINP(
  (metric: INPMetric) => {
    window.__inp.push({ value: metric.value, rating: metric.rating })
    console.log('INP', metric.value, metric.rating)
  },
  { reportAllChanges: params.get('all') === '1' },
)
document.addEventListener('visibilitychange', () => console.log('visibilitychange:', document.visibilityState))
window.addEventListener('pagehide', () => console.log('pagehide'))
```

Функція `onINP` приймає колбек, тобто функцію, яку бібліотека викличе сама, коли матиме значення. Колбек друкує число
й складає його в масив `window.__inp`, щоб скрипт міг порахувати виклики. Параметр `reportAllChanges` вмикає адреса з
`?all=1`, тобто прапорець `--all` скрипту. Два останні рядки друкують кожну зміну видимості сторінки й момент, коли
сторінку залишають. У прогоні, який ми розбирали в частині 1, консоль показала:

```text
INP 824 poor
INP 1040 poor
```

Колбек викликано двічі: спершу з часом літери «ф», а потім з часом літери «р», який виявився більшим. Літери «о», «у»
та «м» мали менший час, тому про них бібліотека не повідомила. Поле `rating` бібліотека рахує за порогами 200 і 500
мс.

Тепер найважливіше про цю функцію. README каже, що вона викликає колбек, коли значення готове до звіту, і новачок
очікує побачити число одразу. Ми перевірили запуском, коли це стається. Скрипт `visibility.mjs` набирає дві літери,
чекає три секунди, читає довжину масиву `window.__inp`, а потім ховає сторінку одним із трьох способів. Функція
`evaluate` виконує вираз на сторінці й повертає його значення, а `browser.send` надсилає команду всьому браузеру, а не
одній вкладці:

Файл `spa/src/lab/f2-d05/visibility.mjs`:

```js
// Перевіряє, коли onINP без reportAllChanges викликає колбек: набирає дві літери, чекає три секунди,
// потім ховає сторінку одним із трьох способів. Виклик: node visibility.mjs АДРЕСА activate|minimize|close [--all]
const [base, how] = process.argv.slice(2)
const all = process.argv.includes('--all')
const port = process.env.CDP_PORT ?? '9222'
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

const version = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json()
const bws = new WebSocket(version.webSocketDebuggerUrl)
await new Promise((r) => bws.addEventListener('open', r, { once: true }))
let bid = 0
const bpending = new Map()
bws.addEventListener('message', (e) => { const m = JSON.parse(e.data); if (m.id) bpending.get(m.id)?.(m) })
const browser = { send: (method, params = {}) => new Promise((r) => { bpending.set(++bid, r); bws.send(JSON.stringify({ id: bid, method, params })) }) }

const { result: { targetId } } = await browser.send('Target.createTarget', { url: 'about:blank', newWindow: true })
const target = (await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()).find((t) => t.id === targetId)
const ws = new WebSocket(target.webSocketDebuggerUrl)
await new Promise((r) => ws.addEventListener('open', r, { once: true }))
let id = 0
const pending = new Map()
const consoleLines = []
ws.addEventListener('message', (e) => {
  const msg = JSON.parse(e.data)
  if (msg.id) pending.get(msg.id)?.(msg.result)
  if (msg.method === 'Runtime.consoleAPICalled') consoleLines.push(msg.params.args.map((a) => a.value).join(' '))
})
const page = { targetId, send: (method, params = {}) => new Promise((r) => { pending.set(++id, r); ws.send(JSON.stringify({ id, method, params })) }) }
const evaluate = async (p, expression) => (await p.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }))?.result?.value
await page.send('Runtime.enable')
await page.send('Emulation.setCPUThrottlingRate', { rate: 4 })
await page.send('Page.navigate', { url: base + '?v=urgent' + (all ? '&all=1' : '') })
await sleep(1500)
await evaluate(page, `document.getElementById('event').focus()`)
for (const [ch, code, vk] of [['ф', 'KeyA', 65], ['о', 'KeyJ', 74]]) {
  const key = { key: ch, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk }
  await page.send('Input.dispatchKeyEvent', { type: 'keyDown', text: ch, unmodifiedText: ch, ...key })
  await page.send('Input.dispatchKeyEvent', { type: 'keyUp', ...key })
  await sleep(150)
}
await sleep(3000)
consoleLines.length = 0

// у скрипті: скільки разів колбек викликано до приховування
console.log(
  'перед приховуванням: колбек викликано разів:',
  await evaluate(page, 'window.__inp.length'),
  '| видимість',
  await evaluate(page, 'document.visibilityState'),
)
let error = 'немає'
try {
  if (how === 'activate') {
    const other = await browser.send('Target.createTarget', { url: 'about:blank' })
    await browser.send('Target.activateTarget', { targetId: other.result.targetId })
  } else if (how === 'minimize') {
    // згортаємо вікно браузера командою протоколу
    const { result: { windowId } } = await browser.send('Browser.getWindowForTarget', { targetId: page.targetId })
    const r = await browser.send('Browser.setWindowBounds', { windowId, bounds: { windowState: 'minimized' } })
    if (r.error) error = r.error.message
  } else {
    await browser.send('Target.closeTarget', { targetId: page.targetId })
  }
} catch (e) {
  error = e.message
}
// через півтори секунди читаємо масив знову й друкуємо консоль сторінки
await sleep(1500)
const after = how === 'close'
  ? 'сторінки вже немає'
  : JSON.stringify(await evaluate(page, `({ n: window.__inp.length, v: document.visibilityState, inp: window.__inp })`))
console.log(`${how} | помилка: ${error} | після: ${after}`)
console.log('консоль:', consoleLines.join(' | '))
if (how !== 'close') await browser.send('Target.closeTarget', { targetId: page.targetId })
ws.close()
bws.close()
```

Ось його середина для випадку, коли вікно згортається:

Частина файла `spa/src/lab/f2-d05/visibility.mjs`, окремо не запускається:

```js
// у скрипті: скільки разів колбек викликано до приховування
console.log(
  'перед приховуванням: колбек викликано разів:',
  await evaluate(page, 'window.__inp.length'),
  '| видимість',
  await evaluate(page, 'document.visibilityState'),
)
let error = 'немає'
try {
  if (how === 'activate') {
    const other = await browser.send('Target.createTarget', { url: 'about:blank' })
    await browser.send('Target.activateTarget', { targetId: other.result.targetId })
  } else if (how === 'minimize') {
    // згортаємо вікно браузера командою протоколу
    const { result: { windowId } } = await browser.send('Browser.getWindowForTarget', { targetId: page.targetId })
    const r = await browser.send('Browser.setWindowBounds', { windowId, bounds: { windowState: 'minimized' } })
```

Три запуски без прапорця `--all` надрукували таке. Сторінка в них передає `reportAllChanges: false`, а це значення за
замовчуванням, тобто виклик працює так само, як `onINP(fn)` без другого аргументу. У першому замість згортання скрипт
відкривав і активував другу вкладку командами `Target.createTarget` і `Target.activateTarget`. У третьому він закривав
сторінку командою `Target.closeTarget`. Команди, з теки `spa`:

```bash
node src/lab/f2-d05/visibility.mjs http://localhost:5211/ activate
node src/lab/f2-d05/visibility.mjs http://localhost:5211/ minimize
node src/lab/f2-d05/visibility.mjs http://localhost:5211/ close
```

```text
перед приховуванням: колбек викликано разів: 0 | видимість visible
activate | помилка: немає | після: {"n":0,"v":"visible","inp":[]}
консоль: 

перед приховуванням: колбек викликано разів: 0 | видимість visible
minimize | помилка: немає | після: {"n":1,"v":"hidden","inp":[{"value":336,"rating":"needs-improvement"}]}
консоль: INP 336 needs-improvement | visibilitychange: hidden

перед приховуванням: колбек викликано разів: 0 | видимість visible
close | помилка: немає | після: сторінки вже немає
консоль: pagehide | INP 336 needs-improvement | visibilitychange: hidden
```

Четвертий запуск, `node src/lab/f2-d05/visibility.mjs http://localhost:5211/ minimize --all`, мав
`reportAllChanges: true`, і його перший рядок був таким:

```text
перед приховуванням: колбек викликано разів: 1 | видимість visible
```

Зведімо все в таблицю.

| Як викликано | Що ми зробили | Скільки разів викликано колбек |
|--------------|---------------|-------------------------------|
| `onINP(fn)` | набрали дві літери й чекали три секунди | 0 |
| `onINP(fn)` | після цього згорнули вікно браузера | 1 |
| `onINP(fn)` | після набору закрили сторінку | 1 |
| `onINP(fn, { reportAllChanges: true })` | набрали дві літери | 1, невдовзі після набору |
| `onINP(fn, { reportAllChanges: true })` | набрали слово «форум» | 1 або 2; у прогоні вище 2: спершу 824, потім 1040 |

Без другого аргументу бібліотека мовчить, поки сторінку видно. Вона повідомляє INP, коли стан видимості сторінки стає
`hidden`: людина перейшла на іншу вкладку, згорнула вікно чи закрила сторінку. Причина в означенні показника: INP
належить усьому візиту, тому остаточне число відоме лише наприкінці. Параметр `reportAllChanges: true` просить
повідомляти й проміжні значення. README попереджає, що й тоді колбек викликається не після кожної взаємодії, а лише
коли значення змінилося.

Вивід показує й особливість браузера без вікна. Функція `onINP` у ньому спрацьовує, проте сховати сторінку вдалося не
кожним способом. Після активації другої вкладки властивість `document.visibilityState` лишилася `visible`, і колбек не
викликався. Згортання вікна дало `hidden` і один виклик. У звичайному Chrome ми цього не перевіряли: README радить
перейти на іншу вкладку й повернутися.

Є ще одна деталь, яка впливає на число «після». Бібліотека просить у браузера лише записи від 40 мс. Окремо вона
завжди отримує запис про першу взаємодію на сторінці. Тому на швидкій сторінці `onINP` повідомляє час першої
взаємодії, навіть якщо пізніша була трохи довшою. Ми бачили це у варіанті з переходом без уповільнення. Скрипт із
прапорцем `--pairs` друкує для кожного прогону два числа поруч: `inp` з нашого спостерігача з порогом 16 мс і
`vitals`, тобто останнє значення з масиву `window.__inp`. Команда
`node src/lab/f2-d05/type.mjs http://localhost:5211/ transition 1 150 форум 5 --all --pairs` надрукувала серед інших
такі рядки:

```text
прогін 0: inp 16 | vitals 16
прогін 1: inp 16 | vitals 8
прогін 2: inp 16 | vitals 16
прогін 3: inp 16 | vitals 8
прогін 4: inp 16 | vitals 16
```

У двох прогонах там стоїть 16 і 8: наш спостерігач зафіксував пізнішу літеру з часом 16 мс, а бібліотека повідомила
8 мс, тобто час першої.

### Живі метрики на вкладці Performance

Останній спосіб не потребує коду. За настановою web.dev `Manually diagnose slow interactions in the lab`, вкладка
Performance в інструментах розробника Chrome після відкриття показує екран живих метрик. Під час ваших дій у журналі
`Interactions` з'являються взаємодії, ту з них, яка визначає INP, виділено, а запис можна розгорнути й побачити три
частини. Уповільнення процесора на цій вкладці описала лекція «Профайлер». Цього екрана ми не відкривали, бо браузер
без вікна його не має, тому порівняйте назви зі своїм екраном.

### Від чого залежить число

Перш ніж записати число, подивіться, як воно змінюється від умов. Кожен рядок таблиці отримано з такого самого рядка
`inp`, як у частині 1, у розділі «Одне число на сторінку», тільки для іншої серії прогонів. Код той самий, оновлення
аркуша термінове. Змінювалися лише адреса збірки, уповільнення, інтервал і слово, які скрипт отримує з командного
рядка. Наприклад, рядок з однією літерою дала команда
`node src/lab/f2-d05/type.mjs http://localhost:5211/ urgent 4 150 ф 7`, а рядок режиму розробки адреса сервера
розробки `http://localhost:5213/`.

| Умови заміру | INP, мс | Розкид | Оцінка |
|--------------|---------|--------|--------|
| збірка для профілювання, уповільнення 4×, літера кожні 150 мс | 1120 | 1064–1448 | погано |
| продакшн-збірка, 4×, 150 мс | 1088 | 1056–1144 | погано |
| збірка для профілювання, 4×, літера кожні 1000 мс | 328 | 328–336 | потребує поліпшення |
| збірка для профілювання, 4×, одна літера | 328 | 320–352 | потребує поліпшення |
| збірка для профілювання, без уповільнення, 150 мс | 80 | 80–96 | добре |
| режим розробки, 4×, 150 мс | 1776 | 1744–2136 | погано |

Рядки зі швидким набором на двох збірках і рядок з однією літерою мають по сім прогонів, рядок без уповільнення п'ять,
а рядки з повільним набором і з режимом розробки по три. Із таблиці випливають чотири правила заміру.

1. **Уповільнення вирішує, чи ви взагалі побачите проблему.** Без нього той самий екран дав 80 мс, тобто «добре». Ваш
   ноутбук швидший за телефон користувача, тому без уповільнення ви міряєте не той пристрій.
2. **Темп набору змінює число втричі.** За повільного набору кожна літера застає вільний потік, і INP дорівнює одному
   рендеру. За швидкого набору літери стають у чергу, і до рендеру додається очікування. Тому «до» і «після» набирайте
   однаково: те саме слово в тому самому темпі.
3. **Режим розробки дав число, у півтора раза більше за збірку.** Лекція «Профайлер» пояснила чому. Таке число не йде
   в журнал.
4. **Продакшн-збірка й збірка для профілювання дали близькі числа.** INP не потребує `<Profiler>`, тому для журналу
   можна брати звичайну продакшн-збірку, яку отримують користувачі.

Є ще одне правило, якого в таблиці не видно: число залежить від того, чим зайнятий комп'ютер. У нашій серії з семи
прогонів один прогін дав 1448 мс, тоді як решта шість лягли між 1064 і 1168 мс. Причин ми не шукали. Тому заміри
«до» й «після» робіть поспіль і по кілька разів.

Ще одна порада стосується самого жесту. Клацання в полі, щоб поставити курсор, теж є взаємодією й теж потрапить в INP.
У наших прогонах курсор ставив метод `focus()`, тому рахувалися лише клавіші.

### Штучна повільність і уповільнення процесора

Картка просить, щоб кожен рядок рахував щось одну мілісекунду. Документація React у прикладі з повільною вкладкою
робить це циклом, який чекає одну мілісекунду за годинником. Ми додали такий цикл на початок функції `pattern` і
вмикали його параметром адреси сторінки `?clock=1`, тобто прапорцем `--clock` скрипту:

Частина файла `spa/src/lab/f2-d05/badges/sheet.tsx`, окремо не запускається:

```tsx
  if (BY_CLOCK) {
    const end = performance.now() + 1
    while (performance.now() < end) {
      // чекаємо за годинником, як у прикладах документації
    }
    return 'clock'
  }
```

Скільки триває рендер аркуша, каже функція `onRender` компонента `<Profiler>` з лекції «Профайлер». У файлі досліду
нею огорнуто весь екран, а кожне значення `actualDuration` вона складає в масив:

Частина файла `spa/src/lab/f2-d05/main.tsx`, окремо не запускається:

```tsx
const onRender: ProfilerOnRenderCallback = (_id, phase, actual) => {
  counters.renderMs.push({ phase, actual, at: performance.now() })
}

createRoot(document.getElementById('root')!).render(
  <Profiler id="screen" onRender={onRender}>
    <Screen />
  </Profiler>,
)
```

Тут `counters` є звичайним об'єктом поза React з файла `counters.ts`. Після набору скрипт читає його зі сторінки у
змінну `b.c`, бере найбільше значення за прогін і друкує медіану так само, як для `inp`. Виклик `slice(1)` відкидає
перший рендер під час відкриття сторінки:

Частина файла `spa/src/lab/f2-d05/type.mjs`, окремо не запускається:

```js
    renderMax: +Math.max(0, ...b.c.renderMs.slice(1).map((x) => x.actual)).toFixed(0),
```

Чотири серії термінового варіанта дали такі команди, з теки `spa`: цикл на кроки без уповільнення, він же з
уповільненням у чотири рази, цикл за годинником без уповільнення і він же з уповільненням:

```bash
node src/lab/f2-d05/type.mjs http://localhost:5211/ urgent 1 150 форум 5
node src/lab/f2-d05/type.mjs http://localhost:5211/ urgent 4 150 форум 7
node src/lab/f2-d05/type.mjs http://localhost:5211/ urgent 1 150 форум 3 --clock
node src/lab/f2-d05/type.mjs http://localhost:5211/ urgent 4 150 форум 3 --clock
```

Кожна надрукувала серед інших один рядок `renderMax`. Ось ці чотири рядки в тому самому порядку:

```text
renderMax       медіана 63 | від 61 до 78
renderMax       медіана 262 | від 239 до 378
renderMax       медіана 303 | від 303 до 308
renderMax       медіана 363 | від 362 до 367
```

Зведімо медіани в таблицю:

| Як бейдж витрачає час | Рендер аркуша без уповільнення, мс | З уповільненням 4×, мс | У скільки разів виріс |
|-----------------------|------------------------------------|------------------------|-----------------------|
| цикл на 36 000 кроків | 63 | 262 | 4.2 |
| очікування 1 мс за годинником | 303 | 363 | 1.2 |

Рядок зі сталою кількістю кроків має п'ять прогонів без уповільнення і сім з уповільненням, а рядок з годинником по
три. Із рядка про кроки видно й ціну одного бейджа: 63 мс на триста бейджів дають приблизно 0.2 мс, а 262 мс дають
приблизно 0.87 мс.

Обидва способи годяться для порівняння «до» й «після». Проте з циклом за годинником уповільнення майже не діє, і
список буде повільним навіть без нього. Запишіть у журнал, яким способом зроблено повільність.

## Термінові й нетермінові оновлення

Число «до» є: 1120 мс. Тепер подивімося на причину інакше. Одне натискання клавіші просить екран про дві різні речі.

- Показати літеру в полі. Це **термінове** оновлення: людина дивиться на поле й чекає відповіді саме тут.
- Перемалювати триста бейджів. Це **нетермінове** оновлення: якщо аркуш оновиться на пів секунди пізніше, людина цього
  не помітить, бо ще друкує.

У компоненті `UrgentEditor` обидві речі висять на одному стані `event`. React не має як зробити одну з них раніше за
іншу. Тому спершу стан треба розділити на два, а потім сказати React, який із двох може зачекати. Для другого кроку
існує хук `useTransition`:

Частина файла `spa/src/lab/f2-d05/badges/editors.tsx`, окремо не запускається:

```tsx
export function TransitionEditor() {
  const [draft, setDraft] = useState('')
  const [event, setEvent] = useState('')
  const [isPending, startTransition] = useTransition()

  useEffect(() => {
    counters.pendingLog.push(`${isPending ? 'pending' : 'ready'} поле="${draft}" аркуш="${event}"`)
  })

  function handleChange(e: ChangeEvent<HTMLInputElement>) {
    const next = e.target.value
    setDraft(next)
    startTransition(() => {
      setEvent(next)
    })
  }

  return (
    <>
      <label>
        Назва події <input id="event" value={draft} onChange={handleChange} />
      </label>
      <p id="status">{isPending ? 'Оновлюю аркуш…' : 'Аркуш відповідає полю'}</p>
      <BadgeSheet event={event} />
    </>
  )
}
```

- Стан `draft` зберігає те, що стоїть у полі. Стан `event` зберігає те, що показує аркуш. Більшість часу вони
  однакові, а під час набору `event` відстає.
- `useTransition()` не має аргументів і повертає пару. Перший елемент `isPending` каже, чи є незавершений перехід.
  Другий елемент `startTransition` є функцією, якою ви позначаєте оновлення.
- `setDraft(next)` викликано звичайним способом, тому це оновлення термінове.
- `setEvent(next)` викликано всередині функції, переданої в `startTransition`. Таке оновлення React називає
  **переходом** (Transition) і вважає нетерміновим.
- Значення `next` прочитано з події заздалегідь, у звичайну змінну. Обидва виклики `set` отримують одне й те саме
  значення.
- Ефект із `counters.pendingLog` є приладом заміру, і його пояснює третя частина.

### Що робить `startTransition`

Назва підказує, ніби функція щось відкладає, як `setTimeout`. Це не так. Ми перевірили порядок тестом у jsdom, тобто в
імітації браузера всередині Node. Компонент із двома вкладками складає рядки в масив `lines`: один рядок у тілі
компонента й три в обробнику клацання.

Файл `spa/src/lab/f2-d05/tabs.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f2-d05/tabs.test.tsx --disable-console-intercept`:

```tsx
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState, useTransition } from 'react'
import { test } from 'vitest'

const lines: string[] = []
function Tabs() {
  const [tab, setTab] = useState('склад')
  const [isPending, startTabChange] = useTransition()
  lines.push(`рендер: tab=${tab} isPending=${isPending}`) // кожен виклик компонента
  return (
    <button
      onClick={() => {
        lines.push('1: перед startTransition')
        startTabChange(() => {
          lines.push('2: усередині функції')
          setTab('звіти')
        })
        lines.push('3: після startTransition')
      }}
    >
      {tab}
    </button>
  )
}

test('коли startTransition викликає функцію', async () => {
  render(<Tabs />)
  lines.length = 0 // рядок першого рендеру нам не потрібен
  await userEvent.click(screen.getByRole('button'))
  console.log(lines.join('\n'))
})
```

Перш ніж дивитися на вивід, запишіть своє передбачення: у якому порядку стоятимуть рядки 1, 2 і 3, скільки буде рядків
`рендер:` і яке значення `isPending` у кожному.

```text
1: перед startTransition
2: усередині функції
3: після startTransition
рендер: tab=склад isPending=true
рендер: tab=звіти isPending=false
```

React викликає вашу функцію одразу. Відкладається не вона, а рендер тих оновлень, які вона запланувала. Довідник
пояснює це спрощеною моделлю: `startTransition` ставить прапорець, викликає функцію і знімає прапорець, а `set`
дивиться на прапорець і вирішує, яким зробити оновлення. Ми прочитали файл `react-dom-client.production.js` версії
19.3.1 і побачили схожу будову: на час виклику React зберігає об'єкт поточного переходу, а функція, яка обирає
пріоритет оновлення, перевіряє, чи цей об'єкт є. Це внутрішня будова React, і в наступних версіях деталі можуть
змінитися.

Рядки виводу, що починаються словом `рендер`, показують другу роботу `startTransition`. Перед викликом вашої функції
React терміново записує `isPending = true`. Тому компонент рендериться двічі: спершу зі старою вкладкою й позначкою
очікування, а потім із новою вкладкою.

Лекція «Пакетування оновлень» дала таблицю пріоритетів. Сьогодні до неї додається рядок.

| Де викликано `set` | Пріоритет | Як React рендерить |
|--------------------|-----------|--------------------|
| в обробнику `click`, `keydown`, `input` | найвищий | одразу в мікрозадачі, без перерв |
| у функції, переданій у `startTransition` | перехід | пізніше, окремими задачами планувальника і з перервами |

### Простежимо одну літеру

Людина натискає «ф» у порожньому полі. Щоб розкласти цю літеру по кроках, потрібні три джерела. Тривалість рендерів
дає `onRender`, код якого показано вище, у розділі «Штучна повільність і уповільнення процесора». Час до кадру з
літерою дають записи браузера. Момент, коли на екрані з'явився новий аркуш, записує ще один спостерігач у файлі
досліду:

Частина файла `spa/src/lab/f2-d05/main.tsx`, окремо не запускається:

```ts
// коли аркуш у документі справді змінився і коли після цього настав наступний кадр
window.__sheet = []
const sheetWatcher = new MutationObserver((records) => {
  for (const record of records) {
    const el = record.target as HTMLElement
    const row = { event: el.dataset.event ?? '', changed: performance.now(), frame: 0 }
    window.__sheet.push(row)
    requestAnimationFrame(() => {
      const channel = new MessageChannel()
      channel.port1.onmessage = () => {
        row.frame = performance.now()
      }
      channel.port2.postMessage(null)
    })
  }
})
sheetWatcher.observe(document.getElementById('root')!, {
  subtree: true,
  attributes: true,
  attributeFilter: ['data-event'],
})
```

`MutationObserver` викликає передану функцію, коли в документі щось змінилося. Тут він стежить за одним атрибутом.
Список аркуша має вигляд `<ul id="sheet" data-event={event}>`, тому атрибут змінюється саме тоді, коли React записав у
документ новий аркуш. Пара `requestAnimationFrame` і `MessageChannel` дає момент одразу після
наступного кадру: такий самий прийом міряв час до кадру в лекції «Пакетування оновлень».

Скрипт друкує для кожного прогону один рядок. Спершу в ньому стоять взаємодії: затримка вводу, робота обробників,
затримка до кадру та їхня сума. Далі йдуть тривалість і момент кожного коміту, а наприкінці моменти натискань. Час
комітів і натискань відлічено від початку набору: скрипт записує його на сторінці рядком
`window.__typingStart = performance.now()` перед першою клавішею й читає це значення в `b.typingStart`. Масив
`window.__sheet` скрипт читає в `b.sheetLog` і окремо рахує час до кадру з новим аркушем:

Частина файла `spa/src/lab/f2-d05/type.mjs`, окремо не запускається:

```js
  details.push(
    `${run} ` +
      ints.map((x) => `${x.inputDelay}+${x.processing}+${x.presentation}=${x.duration}`).join(' | ') +
      '  || onRender: ' +
      b.c.renderMs.slice(1).map((x) => `${x.actual.toFixed(0)}@${(x.at - b.typingStart).toFixed(0)}`).join(' ') +
      ' || клавіші: ' +
      ints.map((x) => (x.start - b.typingStart).toFixed(0)).join(' '),
  )
  const last = b.sheetLog.at(-1) // остання зміна аркуша, яку бачив sheetWatcher
  const lastKey = ints.at(-1) // остання клавіша
  rows.push({
    inp: ints.length ? Math.max(...ints.map((x) => x.duration)) : 0,
    vitals: b.inp.length ? b.inp.at(-1).value : 0,
    renderMax: +Math.max(0, ...b.c.renderMs.slice(1).map((x) => x.actual)).toFixed(0),
    toSheet: last ? +(last.frame - b.typingStart).toFixed(0) : 0, // від початку набору
    lastKeyToSheet: last && lastKey ? +(last.frame - lastKey.start).toFixed(0) : 0, // від останньої клавіші
```

Команда `node src/lab/f2-d05/type.mjs http://localhost:5211/ transition 4 150 ф 7` набирала лише літеру «ф». Перший
прогін дав такий рядок, а поле `lastKeyToSheet` за сім прогонів мало медіану 396:

```text
0 10.2+16.2+5.6=32  || onRender: 3@27 256@371 || клавіші: 3
```

Нуль на початку є номером прогону. Взаємодія одна: 10.2 мс затримки вводу, 16.2 мс роботи обробників, 5.6 мс до
кадру, разом 32 мс. Запис `3@27` означає, що рендер тривав 3 мс, а його коміт стався на 27-й мілісекунді. Другий рендер
тривав 256 мс. Тепер простежимо, що стоїть за цими числами.

| Крок | Хто діє | Що змінюється |
|------|---------|---------------|
| 1 | браузер вставляє літеру, а React викликає `handleChange` | `next` дорівнює `ф` |
| 2 | `setDraft('ф')` | термінове оновлення в черзі |
| 3 | `startTransition` | термінове оновлення `isPending = true` в черзі, далі викликано вашу функцію |
| 4 | `setEvent('ф')` усередині функції | оновлення з пріоритетом переходу в черзі |
| 5 | мікрозадача React, терміновий рендер | `draft` дорівнює `ф`, `isPending` дорівнює `true`, `event` ще порожній |
| 6 | `memo` порівнює пропи аркуша | `event` той самий, аркуш пропущено, рендер зайняв 3 мс |
| 7 | браузер малює кадр через 32 мс після натискання | у полі «ф», під ним «Оновлюю аркуш…» |
| 8 | планувальник, рендер переходу | `event` дорівнює `ф`, React викликає бейджі один за одним, 256 мс |
| 9 | коміт і кадр приблизно через 396 мс після натискання | аркуш показує «ф», напис «Аркуш відповідає полю» |

Кадр із літерою настав через 32 мс після натискання, і саме цей час міряє INP: 32 мс замість 328 мс. Крок, на якому
`memo` порівнює пропи аркуша, ще знадобиться в частині 3: без нього перехід не працює.

## Що винести з частини 2

- `onINP` без другого аргументу повідомляє INP, лише коли сторінка стає прихованою. `reportAllChanges: true`
  повідомляє проміжні значення.
- Без уповільнення процесора проблему можна не побачити, темп набору змінює число втричі, а режим розробки дає
  завищене число. Заміри «до» й «після» роблять поспіль і в однакових умовах.
- Уповільнення розтягує цикл на сталу кількість кроків, а цикл за годинником майже ні.
- Літера в полі є терміновим оновленням, а перемальований аркуш нетерміновим. Для цього стан ділять на два.
- `startTransition` викликає вашу функцію одразу, а позначає оновлення всередині неї переходом.
- Перед переходом React терміново ставить `isPending = true`, тому кадр із літерою настає за кілька мілісекунд.

## Зупинка після частини 2: перевірте себе

**1. Ви набрали дві літери й чекаєте, а колбек `onINP(fn)` так і не викликався. Чи зламався замір?**

<details><summary>Відповідь</summary>

Ні. Без `reportAllChanges` бібліотека повідомляє INP лише тоді, коли сторінка стає прихованою, бо число належить
усьому візиту.

</details>

**2. Без уповільнення екран дав INP 80 мс. Чи можна записати «проблеми немає»?**

<details><summary>Відповідь</summary>

Ні. Ваш ноутбук швидший за телефон користувача, а з уповільненням 4× той самий екран дав понад 1000 мс.

</details>

**3. Чи відкладає `startTransition` виклик функції, яку ви йому передали?**

<details><summary>Відповідь</summary>

Ні. Функція виконується одразу, а відкладається рендер тих оновлень, які вона запланувала.

</details>

## Частина 3 з 4. Межі переходу

Друга частина показала, що перехід дає кадр із літерою за кілька мілісекунд. Ця частина пояснює механізм: як React
перериває рендер переходу, чого перехід не робить і за яких умов він узагалі не допомагає.

## Як React перериває рендер

Одна літера ще не показує головного. Наберімо все слово з інтервалом 150 мс. Рендер аркуша триває близько 260 мс,
отже, наступна клавіша застає React посеред роботи.

Щоб побачити, що тоді стається, компоненти аркуша рахують власні виклики в об'єкті `counters` з файла `counters.ts`,
показаного в частині 1. Ось ті самі `Badge` і `PlainSheet` із рядками заміру:

Частина файла `spa/src/lab/f2-d05/badges/sheet.tsx`, окремо не запускається:

```tsx
function Badge({ event, guest }: { event: string; guest: string }) {
  counters.badgeCalls++ // виконується щоразу, коли React викликає компонент
  return (
    <li className="badge">
      <b>{event === '' ? 'без назви' : event}</b> <span>{guest}</span>{' '}
      <code>{pattern(event + guest)}</code>
    </li>
  )
}

export function PlainSheet({ event }: { event: string }) {
  counters.sheetCalls++
  useEffect(() => {
    // ефект без масиву залежностей виконується після кожного коміту, у якому React рендерив аркуш
    counters.sheetCommits.push({ event, at: performance.now() })
  })
  return (
    <ul id="sheet" data-event={event}>
      {GUESTS.map((guest) => (
        <Badge key={guest} event={event} guest={guest} />
      ))}
    </ul>
  )
}

export const BadgeSheet = memo(PlainSheet)
```

Після набору скрипт читає об'єкт `counters` зі сторінки. Він віднімає те, що набігло під час першого показу аркуша:
один виклик аркуша, триста викликів бейджа й один коміт:

Частина файла `spa/src/lab/f2-d05/type.mjs`, окремо не запускається:

```js
    sheetCalls: b.c.sheetCalls - 1,
    badgeCalls: b.c.badgeCalls - 300, // 300 викликів належать першому показу
    sheetCommits: b.c.sheetCommits.length - 1,
    domChanges: b.sheetLog.map((x) => x.event).join(','), // значення data-event, які бачив sheetWatcher
```

Сім прогонів варіанта з терміновим оновленням дали такі рядки:

```text
badgeCalls      медіана 1500 | від 1500 до 1500
sheetCalls      медіана 5 | від 5 до 5
sheetCommits    медіана 5 | від 5 до 5
```

Сім прогонів варіанта з переходом дали такі:

```text
badgeCalls      медіана 823 | від 810 до 858
sheetCalls      медіана 5 | від 5 до 5
sheetCommits    медіана 1 | від 1 до 1
```

Поле `domChanges` у кожному прогоні першого варіанта містило `ф,фо,фор,фору,форум`, а в кожному прогоні другого лише
`форум`. Зведімо це в одну таблицю.

| Що рахуємо за одне слово | Термінове оновлення | Оновлення в переході |
|--------------------------|---------------------|----------------------|
| викликів компонента аркуша | 5 | 5 |
| викликів компонента бейджа | 1500 | 823, у різних прогонах від 810 до 858 |
| рендерів аркуша, що дійшли до коміту | 5 | 1 |
| що показував аркуш | «ф», «фо», «фор», «фору», «форум» | лише «форум» |

Стовпець «Оновлення в переході» є доказом. React п'ять разів починав рендерити аркуш і лише раз довів справу до кінця.
З 823 викликів бейджа 300 належать останньому рендеру, а решта 523 належать чотирьом покинутим спробам, приблизно по
130 на кожну.

Ось як це виглядало в часі в окремому прогоні, який дала команда
`node src/lab/f2-d05/type.mjs http://localhost:5211/ transition 4 150 форум 1 --show --table`. Це такий самий рядок
прогону, як для однієї літери в частині 2, і друкує його той самий код. Рядок довгий, тому тут його розірвано на два:

```text
0 8.4+20.9+10.7=40 | 1.4+4.7+9.9=16 | 6+5.2+12.8=24 | 4.7+4.3+7=16 | 2.4+4.3+9.3=16
  || onRender: 3@31 1@159 1@313 0@461 0@609 283@967 || клавіші: 4 153 303 452 602
```

Перша половина показує п'ять взаємодій, і найдовша з них тривала 40 мс. У другій половині всі числа подано в
мілісекундах, а час відлічено від початку набору. Запис `3@31` означає: рендер тривав 3 мс, а коміт стався на 31-й
мілісекунді. П'ять крихітних комітів ідуть одразу за клавішами, і кожен із них оновлює поле. Один великий коміт на 283
мс настав через 365 мс після останньої клавіші. Поле `badgeCalls` у цьому прогоні дорівнювало 769.

Ще одне поле скрипту каже, скільки найдовше клавіша чекала початку обробників. Ось його рядок і те, що він надрукував
для семи прогонів переходу:

Частина файла `spa/src/lab/f2-d05/type.mjs`, окремо не запускається:

```js
    maxDelay: ints.length ? Math.max(...ints.map((x) => x.inputDelay)) : 0,
```

```text
maxDelay        медіана 7.7 | від 7 до 20.4
```

Механізм має чотири кроки.

1. **React рендерить перехід частинами.** Цикл рендеру переходу після кожного компонента й кожного елемента питає
   планувальника, чи не час зупинитися. У пакеті `scheduler` версії 0.28.0, який React 19.3.1 ставить разом із собою,
   межа дорівнює 5 мс. Коли час вийшов, React повертає керування браузеру, а решту роботи ставить наступною задачею.
2. **Між частинами браузер робить свою роботу.** Він може намалювати кадр і може передати подію клавіатури. Найдовша
   затримка вводу за прогін мала в цьому варіанті медіану 7.7 мс. Тобто клавіша чекала лише до кінця поточної частини.
3. **Клавіша дає термінове оновлення, і React виконує його першим.** Терміновий рендер редактора тривав від 0 до 3 мс,
   бо аркуш у ньому пропущено.
4. **Розпочатий рендер переходу React покидає й починає заново.** Нове оновлення `setEvent` замінило значення, тому
   доробляти аркуш для слова «ф» немає сенсу. Довідник каже про це в застереженнях: оновлення, позначене як перехід,
   переривають інші оновлення стану.

Значення `isPending` редактор записував сам. Цей ефект стоїть у компоненті `TransitionEditor` і виконується після
кожного його коміту:

Частина файла `spa/src/lab/f2-d05/badges/editors.tsx`, окремо не запускається:

```tsx
  useEffect(() => {
    counters.pendingLog.push(`${isPending ? 'pending' : 'ready'} поле="${draft}" аркуш="${event}"`)
  })
```

Скрипт із прапорцем `--table` друкує масив одним рядком: `console.log('isPending:', b.c.pendingLog.join(' | '))`. Для
прогону вище слово `isPending:` і роздільники тут прибрано, а кожен запис подано з нового рядка:

```text
ready поле="" аркуш=""
pending поле="ф" аркуш=""
pending поле="фо" аркуш=""
pending поле="фор" аркуш=""
pending поле="фору" аркуш=""
pending поле="форум" аркуш=""
ready поле="форум" аркуш="форум"
```

Отже, `isPending` не означає «React зараз рендерить». Він означає «перехід почато, а його результату на екрані ще
немає». Ним показують, що аркуш застарів: написом, як у нас, або напівпрозорістю.

### Перерваний рендер і чистота

Лекція «Чистота й дерево» обіцяла, що в цей день ви побачите, як React кидає рендер посередині. Тепер це видно в
числах: за медіаною 523 виклики бейджа не закінчилися нічим. Якби `Badge` під час рендеру щось надсилав на сервер чи
змінював спільний об'єкт, це сталося б 823 рази заради 300 бейджів на екрані.

Наші лічильники самі є таким порушенням, і лінтер шаблону це бачить. Команда
`npx eslint src/lab/f2-d05/badges/sheet.tsx` надрукувала чотири такі помилки, по одній на кожен рядок із лічильником.
Ось помилка для рядка `counters.sheetCalls++` у компоненті `PlainSheet`. Шлях до файла й фрагмент коду з вказівником,
які ESLint друкує поруч, тут пропущено:

```text
  36:3  error  Error: This value cannot be modified

Modifying a variable defined outside a component or hook is not allowed. Consider using an effect.
```

Правило, яке це перевіряє, називається `react-hooks/immutability`. У досліді ми порушили його свідомо, бо хотіли
порахувати саме виклики. У коді застосунку такого рядка бути не повинно.

Звідси й межа інструмента з дня «Профайлер». Функція `onRender` бачить лише ті рендери, які дійшли до коміту. У
прогоні вище вона показала 283 мс на останній рендер, а 469 викликів бейджа з 769, тобто більше половини, не
потрапили в жоден `actualDuration`.

## Перехід не робить рендер швидшим

Тепер число «після» і три числа поруч із ним. Усі чотири рядки таблиці є медіанами полів, код яких показали частини 1
і 2. INP береться з поля `inp`, тривалість рендеру з поля `renderMax`, час після однієї літери з поля
`lastKeyToSheet`, а час для цілого слова з поля `toSheet`.

| Що міряємо | Термінове оновлення | Оновлення в переході |
|------------|---------------------|----------------------|
| INP, слово з інтервалом 150 мс | 1120 мс | 32 мс, розкид 32–56 |
| `actualDuration` одного рендеру аркуша | 262 мс | 264 мс |
| одна літера: від натискання до кадру з новим аркушем | 331 мс | 396 мс |
| слово: від першого натискання до кадру з аркушем «форум» | 1427 мс | 994 мс |

INP зменшився в 35 разів і з оцінки «погано» перейшов в оцінку «добре». Продакшн-збірка дала 1088 мс до і 32 мс після.

Рядки про `actualDuration` і про одну літеру показують, чого перехід не зробив. Рендер аркуша коштує стільки само, 262
і 264 мс. Після однієї літери аркуш з'явився навіть пізніше, через 396 мс замість 331: робота та сама, а до неї
додалися перерви. Перехід змінив не тривалість роботи,
а її місце. Раніше рендер стояв між клавішею і кадром. Тепер він стоїть після кадру й поступається кожній новій
клавіші.

Рядок про ціле слово показує, де перехід таки заощадив час. Слово з'явилося на аркуші приблизно на 430 мс раніше, бо React не
довів до кінця чотири проміжні аркуші, яких людина й так не встигла б прочитати.

Це заощадження залежить від темпу. Коли ми набирали літеру раз на секунду, кожен рендер встигав завершитися до
наступної клавіші. Тоді в трьох прогонах обидва варіанти довели до коміту всі п'ять рендерів аркуша й дали по 1500
викликів бейджа, а INP був 328 мс проти 32 мс. Те саме сталося без уповільнення: рендер займав 63 мс, наступна клавіша
приходила через 150 мс, і переривати було нічого, тому до коміту знову дійшли всі п'ять рендерів аркуша. Тобто користь
для INP є завжди, а пропуск проміжних рендерів з'являється лише тоді, коли рендер довший за паузу між діями.

Якщо аркуш потрібен швидше, перехід не допоможе. Тоді треба зменшувати саму роботу: рахувати менше, мемоізувати
обчислення або малювати лише видимі рядки, чим займеться день «Віртуалізація довгих списків».

## Дві умови, без яких перехід не працює

Обидві умови ми знайшли запуском, і перша з них стосується вашої практики.

### Важкий компонент має вміти пропустити рендер

Приберімо `memo`: редактор той самий, але малює `<PlainSheet event={event} />`. Це варіант `nomemo`, компонент
`NoMemoEditor` у файлі `editors.tsx`. Числа в таблиці є медіанами тих самих полів скрипту: `inp`, `badgeCalls` і
`sheetCommits`.

| Варіант | INP, мс | Викликів бейджа | Рендерів аркуша, що дійшли до коміту |
|---------|---------|-----------------|--------------------------------------|
| оновлення термінове, аркуш у `memo` | 1120 | 1500 | 5 |
| перехід, аркуш у `memo` | 32 | 823 | 1 |
| перехід, аркуш без `memo` | 944 | 1800 | 6 |

Без `memo` перехід майже нічого не дав. Причина лежить у шостому кроці таблиці з розділу «Простежимо одну літеру»
частини 2, де `memo` порівнює пропи аркуша. Терміновий рендер викликає компонент редактора, а React за замовчуванням
викликає й усіх його дітей. Аркуш отримує старе значення `event`, але без `memo` React цього не перевіряє й рендерить
усі триста бейджів заново. Потім рендер переходу робить те саме з новим значенням. До коміту дійшли шість рендерів
аркуша, і п'ять із них нічого не змінили в документі.

На списку з фільтром ця помилка б'є ще сильніше. Ми перевірили кроки картки на списку з чотирьохсот рядків, по три
прогони на продакшн-збірці: без переходу INP був 984 мс, з переходом і `memo` 24 мс, а з переходом без `memo` 4688 мс.
Без переходу список скорочувався після першої літери. З переходом без `memo` кожна клавіша рендерила весь
невідфільтрований список, бо стан фільтра ще не встиг змінитися. Коду цього списку тут немає, бо він є вашою
практикою, а міряв його той самий скрипт.

Отже, перехід потребує, щоб терміновий рендер був дешевим. Цього досягають двома способами: загортають важкий
компонент у `memo` або будують дерево так, щоб стан поля жив у компоненті, який не має важких дітей. Якщо в
збірці ввімкнено React Compiler, пропуск може з'явитися сам, але сьогодні ми цього варіанта не запускали. Учора ви
вмикали компілятор лише в окремому налаштуванні збірки теки `f2-d04`, тому сьогоднішній код він не обробляє. Перевіряйте
лічильником, а не здогадом.

### React перериває лише між компонентами

Тепер зробімо аркуш одним компонентом, який сам у циклі рахує всі триста візерунків і не має компонента `Badge`. Ось
цей компонент із файла `sheet.tsx` разом із лічильниками. Редактор `MonolithEditor`, варіант `monolith`, показує його
замість `BadgeSheet`:

Частина файла `spa/src/lab/f2-d05/badges/sheet.tsx`, окремо не запускається:

```tsx
function MonolithSheetImpl({ event }: { event: string }) {
  counters.sheetCalls++
  useEffect(() => {
    counters.sheetCommits.push({ event, at: performance.now() })
  })
  const rows = GUESTS.map((guest) => {
    counters.badgeCalls++
    return (
      <li className="badge" key={guest}>
        <b>{event === '' ? 'без назви' : event}</b> <span>{guest}</span>{' '}
        <code>{pattern(event + guest)}</code>
      </li>
    )
  })
  return (
    <ul id="sheet" data-event={event}>
      {rows}
    </ul>
  )
}

export const MonolithSheet = memo(MonolithSheetImpl)
```

Роботи стільки само, `memo` на місці, оновлення в переході. Сім прогонів цього варіанта надрукували для поля
`maxDelay` рядок `maxDelay        медіана 219.8 | від 203.2 до 268.9`. Таблиця порівнює медіани полів `inp`,
`maxDelay` і `sheetCalls` у семи прогонах кожного варіанта.

| Варіант | INP, мс | Найдовша затримка вводу, мс | Викликів компонента аркуша |
|---------|---------|-----------------------------|----------------------------|
| триста компонентів `Badge` | 32 | 7.7 | 5 |
| один компонент на весь аркуш | 240 | 220 | 4 |

Медіана INP виросла до 240 мс і вийшла за поріг «добре», а в найгіршому прогоні було 288 мс. React питає планувальника
про час після кожного компонента, а всередині компонента зупинитися не може, бо це звичайний виклик вашої функції.
Один компонент на 270 мс означає 270 мс без жодної перерви. Клавіша, натиснута в цей час, чекає кінця функції.

Тому в практиці повільний саме кожен рядок, а не список загалом. І тому перехід не рятує компонент, який сам виконує
довге обчислення: таке обчислення треба ділити на компоненти, зменшувати чи виносити з рендеру.

## Пастка: стан поля в переході

Два стани здаються зайвими. Хочеться лишити один і просто загорнути його оновлення в перехід. Це варіант `trap`:

Частина файла `spa/src/lab/f2-d05/badges/editors.tsx`, окремо не запускається:

```tsx
export function TrapEditor() {
  const [event, setEvent] = useState('')
  const [, startTransition] = useTransition()

  function handleChange(e: ChangeEvent<HTMLInputElement>) {
    const next = e.target.value
    startTransition(() => {
      setEvent(next)
    })
  }

  return (
    <>
      <label>
        Назва події <input id="event" value={event} onChange={handleChange} />
      </label>
      <BadgeSheet event={event} />
    </>
  )
}
```

Довідник у розділі про типові проблеми каже, що так робити не можна, але не каже, що саме побачить людина. Ми набрали
те саме слово, а скрипт щокадру читав вміст поля тим самим кодом, що й у частині 1. Варіант у ньому називається
`trap`. Два прогони на екрані з повільним аркушем, з інтервалом 150 і 1000 мс, надрукували таке. Їх дали команди
`node src/lab/f2-d05/type.mjs http://localhost:5211/ trap 4 150 форум 2 --show --all` і
`node src/lab/f2-d05/type.mjs http://localhost:5211/ trap 4 1000 форум 1 --show`; тут показано перший прогін першої
команди:

```text
HeadlessChrome/158.0.8127.88 | trap | уповільнення 4× | інтервал 150 мс
клавіші: ф@0 о@136 р@291 у@437 м@593
поле по кадрах: ""@-14 "м"@1039
наприкінці в полі: "м"
HeadlessChrome/158.0.8127.88 | trap | уповільнення 4× | інтервал 1000 мс
клавіші: ф@0 о@989 р@1989 у@2988 м@3991
поле по кадрах: ""@-14 "ф"@378 "фо"@1348 "фор"@2349 "фору"@3368 "форум"@4395
наприкінці в полі: "форум"
```

У першому прогоні сторінка отримувала клавіші вчасно, але поле лишалося порожнім 1039 мс, а потім показало одну
літеру. Другий прогін тієї самої команди дав `"м"@916`. У прогоні з інтервалом 1000 мс усі літери є, проте кожна
запізнюється. Запізнення дорівнює різниці між записом у рядку `поле по кадрах` і записом у рядку `клавіші`:
378 − 0 = 378, 1348 − 989 = 359, 2349 − 1989 = 360, 3368 − 2988 = 380 і 4395 − 3991 = 404 мс.

Так само ми прогнали ще два варіанти, по одному прогону з прапорцем `--show`. У першому, `traplight`, аркуша немає:
замість `<BadgeSheet event={event} />` стоїть абзац із тим самим текстом. Другий, `transition`, є правильним
редактором із двома станами. Зведімо все в таблицю.

| Умови | Що показувало поле | Що в полі наприкінці |
|-------|--------------------|----------------------|
| повільний аркуш, літера кожні 150 мс | порожньо, а через 0.9–1 с після першого натискання одна літера | `м` |
| повільний аркуш, літера кожні 1000 мс | кожна літера з'являлася через 359–404 мс після натискання | `форум` |
| екран без аркуша, літера кожні 150 мс | кожна літера через 18–35 мс | `форум` |
| правильний варіант із двома станами, 150 мс | кожна літера через 6–23 мс | `форум` |

За швидкого набору з п'яти літер лишилася одна. Це гірше за повільність: поле губить те, що людина надрукувала. При
цьому INP у двох таких прогонах був 32 і 40 мс, бо кадр після кожної клавіші наставав швидко: функція `onINP`
повідомила ті самі 32 і 40 мс з оцінкою `good`. Показник лишився добрим, а поле перестало працювати. INP міряє час до кадру і нічого не знає про те, чи
правильний цей кадр.

Причину видно в таблиці «Від клавіші до літери» з лекції «Події й стан». Браузер вставляє літеру, React викликає
`onChange`, а потім приводить поле до значення зі стану. У звичайному полі стан на цей момент уже новий. Тут стан
зміниться лише після рендеру переходу, тому React повертає полю старе значення, тобто порожній рядок. Наступна клавіша
вставляє літеру вже в порожнє поле, обробник читає з нього одну літеру, і нове оновлення замінює попереднє. Так до
кінця доживає лише остання літера.

Довідник про `<input>` формулює це як загальне правило керованого поля: під час `onChange` його стан оновлюють синхронно
значенням `e.target.value`. Оновити його пізніше, наприклад у таймері чи в переході, не можна.

Рядок про екран без аркуша пояснює, чому цю помилку пропускають. На легкому екрані рендер переходу закінчується за
кілька мілісекунд, і поле виглядає справним. Помилка проявиться того дня, коли екран стане важким.

Довідник дає два виходи. Перший ви вже бачили: два стани, з яких стан поля оновлюється звичайним `set`. Другий вихід є
хуком `useDeferredValue`, який ви вивчатимете завтра. Він дає той самий результат, коли функції `set` у вас немає, бо
значення прийшло пропом: ви лишаєте один стан, а хук сам повертає його копію, що відстає.

## Що винести з частини 3

- React рендерить перехід частинами по 5 мс і між ними віддає керування браузеру. Нова клавіша перериває рендер, і
  React починає його заново.
- `isPending` означає, що перехід почато, а результату ще немає на екрані.
- Покинуті рендери виконують тіла компонентів, тому компоненти мусять бути чистими, а `onRender` бачить лише рендери з
  комітом.
- Перехід не робить рендер швидшим: він переносить роботу після кадру. Ціле слово з'являється раніше лише тоді, коли
  рендер довший за паузу між діями.
- Без `memo` на важкому компоненті терміновий рендер стає дорогим, а один компонент на весь аркуш не можна перервати
  посередині.
- Стан самого поля в переході губить літери, хоча INP лишається добрим.

## Зупинка після частини 3: перевірте себе

**1. За слово з переходом бейдж викликано 823 рази, хоча на аркуші 300 бейджів. Звідки решта?**

<details><summary>Відповідь</summary>

Це чотири покинуті рендери: кожна нова клавіша переривала рендер переходу, і React починав його заново.

</details>

**2. Перехід є, але аркуш не загорнуто в `memo`, і INP 944 мс. Чому?**

<details><summary>Відповідь</summary>

Терміновий рендер редактора викликає і всіх дітей, тому аркуш рендериться зі старим значенням ще до переходу. Без
`memo` React не пропускає його.

</details>

**3. Поле `value={event}`, а `setEvent` стоїть у `startTransition`. Що побачить людина за швидкого набору?**

<details><summary>Відповідь</summary>

Поле губитиме літери. React повертає полю старе значення стану, поки перехід не завершився, і зрештою лишається лише
остання літера.

</details>

## Частина 4 з 4. Журнал і підсумок

Три перші частини пояснили INP, перехід і його межі. Остання частина коротко згадує решту сторінок дня і показує, як
записати в журнал два числа, «до» й «після», разом з умовами, без яких їх не можна порівняти.

## Що ще є на сторінках дня

Читання дня згадує дві речі, які лекція не розкривала.

**Окрема функція `startTransition`.** Її імпортують просто з пакета `react`, без хука. Вона так само позначає
оновлення переходом, але не дає `isPending`. Довідник призначає її для місць, де хук викликати не можна, наприклад для
коду поза компонентами. Ми замінили нею функцію з хука в редакторі бейджів, варіант `standalone`. У файлі `editors.tsx`
вона імпортована під іншим ім'ям, щоб не плутати її з функцією з хука:

Частина файла `spa/src/lab/f2-d05/badges/editors.tsx`, окремо не запускається:

```tsx
import { startTransition as startAnyTransition, useEffect, useState, useTransition, type ChangeEvent } from 'react'
```

Частина файла `spa/src/lab/f2-d05/badges/editors.tsx`, окремо не запускається:

```tsx
export function StandaloneEditor() {
  const [draft, setDraft] = useState('')
  const [event, setEvent] = useState('')

  function handleChange(e: ChangeEvent<HTMLInputElement>) {
    const next = e.target.value
    setDraft(next)
    startAnyTransition(() => {
      setEvent(next)
    })
  }

  return (
    <>
      <label>
        Назва події <input id="event" value={draft} onChange={handleChange} />
      </label>
      <BadgeSheet event={event} />
    </>
  )
}
```

П'ять прогонів цього варіанта, команда `node src/lab/f2-d05/type.mjs http://localhost:5211/ standalone 4 150 форум 5`,
надрукували серед інших такі рядки:

```text
inp             медіана 32 | від 32 до 40
sheetCommits    медіана 1 | від 1 до 1
```

Отже, INP був 32 мс, а до коміту дійшов один рендер аркуша, як і з хуком. Показати напис «Оновлюю аркуш…» у цьому
варіанті нічим.

**Слово Action.** Починаючи з React 19 сторінка `useTransition` називає функцію, передану в `startTransition`, словом
Action і дозволяє їй бути асинхронною, тобто чекати відповіді сервера. Тоді `isPending` лишається `true`, доки запит
не завершиться. Із цим пов'язане застереження: `set` після `await` треба ще раз загорнути в `startTransition`. Цю
частину вивчає фаза 3 у дні «Форми в React 19», і сьогодні ми її не запускали. Для сьогоднішньої задачі досить
синхронної функції з одним `set`.

## Два числа в журналі

Журнал вимірів, який ви завели в темі «Збірка, перший викот і журнал вимірів», має колонку INP, і досі в ній стояв
прочерк. Сьогодні в ній з'являються перші два числа. Щоб рядки можна було порівняти, запишіть у колонці «Що змінили»
всі умови: яку дію ви виконували, у якому темпі, на якій збірці, з яким уповільненням і яким способом отримали число.
Ось рядки для нашого редактора бейджів:

```text
| дата | «форум», літера кожні 150 мс, аркуш оновлюється терміново; продакшн, 4×, onINP | — | 1088 мс | — | — |
| дата | Те саме, оновлення аркуша в переході, аркуш у memo | — | 32 мс | — | — |
```

Колонки LCP і CLS лишаються з прочерками, бо Lighthouse ви сьогодні не запускали. Колонку розміру заповніть, якщо
міряли на продакшн-збірці й лишаєте бібліотеку в коді. Скільки вона додає, ми поміряли так: зібрали два входи, які
відрізняються лише викликом `onINP`.

Файл `spa/src/lab/f2-d05/sizecheck/with.tsx`:

```tsx
// with.tsx; у файлі without.tsx немає імпорту web-vitals і виклику onINP
import { createRoot } from 'react-dom/client'
import { onINP } from 'web-vitals'
import { UrgentEditor } from '../badges/editors'

onINP((metric) => console.log('INP', metric.value, metric.rating), { reportAllChanges: true })
createRoot(document.getElementById('root')!).render(<UrgentEditor />)
```

Файл `spa/src/lab/f2-d05/sizecheck/without.tsx`:

```tsx
import { createRoot } from 'react-dom/client'
import { UrgentEditor } from '../badges/editors'

createRoot(document.getElementById('root')!).render(<UrgentEditor />)
```

Кожен вхід має свій HTML-файл поруч: `with.html` і `without.html`. Обидва створіть самі. Вони такі самі, як `index.html`
лабораторії, лише останній рядок `with.html` має `src="./with.tsx"`, а останній рядок `without.html` має
`src="./without.tsx"`. Збирає обидва входи разом окреме налаштування:

Файл `spa/src/lab/f2-d05/sizecheck/size.config.ts`:

```ts
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// Збирає два входи разом, тому спільний код React і редактора лягає в окремий файл,
// а кожен вхід містить лише те, чим він відрізняється.
export default defineConfig({
  plugins: [react()],
  build: { rolldownOptions: { input: { with: 'with.html', without: 'without.html' } } },
})
```

Команда `npx vite build src/lab/f2-d05/sizecheck --config src/lab/f2-d05/sizecheck/size.config.ts --outDir ../dist-sizecheck`
з теки `spa` надрукувала такі рядки. Спільний код React і редактора ліг в окремий файл `editors-….js`:

```text
dist-sizecheck/assets/without-B6qzVbyl.js    0.14 kB │ gzip:  0.14 kB
dist-sizecheck/assets/with-BZHoloVY.js       4.74 kB │ gzip:  2.13 kB
dist-sizecheck/assets/editors-BZQb7fLS.js  220.94 kB │ gzip: 69.15 kB
```

Різниця після gzip дорівнює 2.13 − 0.14, тобто близько 2 кБ.

Порядок дій той самий, якого вимагає правило фази.

1. Зберіть застосунок і відкрийте зібрану сторінку, а не `npm run dev`.
2. Увімкніть уповільнення процесора в чотири рази. Де воно лежить у вікні інструментів, описала лекція «Профайлер», а
   ми цього вікна не відкривали.
3. Запишіть передбачення: яке число ви очікуєте до і після.
4. Наберіть слово й запишіть INP. Повторіть кілька разів і візьміть медіану, як у темі про журнал.
5. Змініть код і повторіть замір тим самим словом у тому самому темпі.
6. Перевірте очима, що поле показує кожну літеру. Число цього не перевіряє.

Вручну ви не втримаєте інтервал 150 мс так рівно, як скрипт. Тому ваші прогони розійдуться сильніше за наші, і одного
заміру замало.

## Типові хибні уявлення

**«Перехід пришвидшує рендер».** Рендер аркуша тривав 262 мс терміново і 264 мс у переході. Перехід лише переносить цю
роботу за кадр і дозволяє її перервати.

**«`startTransition` відкладає мою функцію, як `setTimeout`».** Функція виконується одразу: рядки надрукувалися в
порядку 1, 2, 3. Відкладається рендер оновлень, які вона запланувала.

**«Досить загорнути `set` у `startTransition`, і поле оживе».** Без `memo` на аркуші INP був 944 мс, а на списку з
фільтром 4688 мс проти 984 мс без переходу. Терміновий рендер має оминати важкий компонент.

**«Перехід допоможе з будь-яким повільним компонентом».** React перериває рендер лише між компонентами. Один компонент
на 270 мс дав затримку вводу 220 мс і INP 240 мс.

**«INP показує, як швидко оновився список».** INP міряє час до наступного кадру. У пастці з одним станом він був 32 і
40 мс, а поле загубило чотири літери з п'яти.

**«`onINP(console.log)` нічого не друкує, отже, бібліотека не працює».** Без `reportAllChanges` вона повідомляє
значення, коли сторінку приховано. За три секунди на видимій сторінці колбек не викликався жодного разу.

**«На моєму ноутбуці INP 80 мс, тож проблеми немає».** Це число без уповільнення. З уповільненням у чотири рази той
самий код дав 1120 мс.

**«Стан поля теж можна оновлювати в переході, React розбереться».** Кероване поле після кожної клавіші повертається до
значення зі стану. За швидкого набору в полі лишилася одна літера, а за повільного кожна літера чекала близько 380 мс.

**«`isPending` означає, що React зараз рендерить».** Він означає, що перехід почато, а його результат ще не показано.
Під час набору слова він був `true` в п'яти комітах поспіль.

**«Якщо `onRender` показав 283 мс, React стільки й працював».** `onRender` бачить лише рендери, що дійшли до коміту.
Покинуті спроби в нього не потрапляють.

**«200 мс означає миттєво».** Миттєвим дослідження вважають приблизно 100 мс. Поріг 200 мс обрано, бо суворішого
більшість сайтів на телефонах не досягає.

## Як це проявиться далі в React

- **День «`useDeferredValue`».** Той самий список ви зробите іншим хуком і отримаєте третє число INP. Умова про `memo`
  там стоїть прямо в картці дня.
- **День «Віртуалізація довгих списків».** Там ви зменшите саму роботу, а INP набору у фільтр міряєте так, як
  сьогодні.
- **День «`<Suspense>` і межі помилок».** Перехід не дає React сховати вже показаний вміст за запасним, поки нова
  частина завантажується. Про це розділ `Preventing unwanted loading indicators` сторінки `useTransition`.
- **Фаза 3, день «Маршрути».** Довідник радить позначати навігацію між сторінками переходом і каже, що від
  маршрутизаторів із підтримкою Suspense цього очікують.
- **Фаза 3, день «Форми в React 19».** Там функція в переході стане асинхронною, а `isPending` показуватиме, що форма
  ще надсилається.
- **Фаза 5, день «Метрики».** Функцію `onINP` ви поставите на викочену версію й порівняєте сьогоднішнє лабораторне
  число з числами справжніх відвідувачів.

## Перевірте себе

**1. Обробник `onChange` містить один виклик `set`. Чому тоді літера з'являється в полі через пів секунди?**

<details><summary>Відповідь</summary>

Після натискання клавіші React рендерить у мікрозадачі, одразу після обробника. Рендер трьохсот бейджів займає близько
чверті секунди, і весь цей час головний потік не може намалювати кадр. Якщо в черзі вже стоїть наступна клавіша,
браузер може опрацювати й її до малювання. У нашому прогоні перша літера чекала кадру 824 мс.

</details>

**2. Четверта літера має затримку вводу 377 мс, роботу обробників 275 мс і затримку до кадру 291 мс. Що означає кожне
число і яка частина зникне першою, якщо людина друкуватиме повільно?**

<details><summary>Відповідь</summary>

377 мс літера чекала, поки потік дорендерить аркуші для попередніх літер. 275 мс тривав її власний рендер. 291 мс
минуло до кадру, бо браузер перед малюванням опрацював ще одну клавішу з черги. За повільного набору зникнуть перша й
третя частини, а залишиться рендер: у нашому замірі з літерою раз на секунду INP був 328 мс.

</details>

**3. Ви викликали `onINP(console.log)`, набрали слово, а консоль порожня. Назвіть два способи побачити число.**

<details><summary>Відповідь</summary>

Перший спосіб: сховати сторінку, наприклад перейти на іншу вкладку, бо без параметрів бібліотека повідомляє INP, коли
стан видимості стає `hidden`. Другий спосіб: передати другим аргументом `{ reportAllChanges: true }`, і тоді колбек
викликатиметься щоразу, коли значення зростає.

</details>

**4. За одне слово лічильники показали п'ять викликів компонента аркуша, 823 виклики бейджа й один рендер аркуша, що
дійшов до коміту. Що з цього випливає?**

<details><summary>Відповідь</summary>

React п'ять разів починав рендер аркуша й чотири рази покинув його, коли надходила нова клавіша. Останній рендер дав
300 викликів бейджа, а 523 виклики припали на покинуті спроби. У документ потрапив лише результат останнього рендеру.

</details>

**5. Після переходу INP зменшився з 1120 до 32 мс. Чи став рендер аркуша швидшим? Яким числом це перевірити?**

<details><summary>Відповідь</summary>

Ні. `actualDuration` рендеру аркуша був 262 мс до і 264 мс після, а після однієї літери аркуш з'явився через 396 мс
замість 331. Перехід переніс рендер за кадр і дозволив його переривати, тому зменшився час до кадру, а не час роботи.

</details>

**6. Колега загорнув `setQuery` у `startTransition`, а поле не стало чуйнішим. Що перевірити насамперед?**

<details><summary>Відповідь</summary>

Чи вміє важкий компонент пропускати рендер. Термінове оновлення поля рендерить батьківський компонент і всіх його
дітей. Якщо список не загорнуто в `memo`, він рендериться зі старим значенням на кожну клавішу. У нашому замірі аркуш
без `memo` дав INP 944 мс замість 32.

</details>

**7. Чому перехід не допоміг компоненту, який сам у циклі рахує триста візерунків?**

<details><summary>Відповідь</summary>

React може зупинитися лише між компонентами, а всередині одного виклику функції перерв немає. Такий компонент займає
потік на весь час обчислення, і клавіша чекає його кінця. У нашому замірі найдовша затримка вводу була 220 мс, а INP
240 мс.

</details>

**8. У полі з `value={text}` обробник викликає `startTransition(() => setText(e.target.value))`. Що побачить людина на
важкому екрані за швидкого й за повільного набору?**

<details><summary>Відповідь</summary>

За швидкого набору літери губляться: у нашому прогоні з п'яти лишилася остання. За повільного набору всі літери є, але
кожна з'являється лише після рендеру переходу, у нас через 359–404 мс. Причина в тому, що кероване поле після
кожної клавіші повертається до значення зі стану, а стан ще старий.

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| INP | час від дії людини до наступного кадру; для сторінки беруть найгіршу взаємодію |
| взаємодія | група подій одного жесту, наприклад `keydown`, `keypress` і `keyup` однієї клавіші |
| затримка вводу | час від дії до початку першого обробника |
| робота обробників | час виконання всіх обробників взаємодії разом із рендером, який вони запустили |
| затримка до кадру | час від кінця обробників до показу кадру |
| Event Timing API | механізм браузера, який записує час подій; записи мають тип `PerformanceEventTiming` |
| `interactionId` | ідентифікатор, спільний для всіх подій однієї взаємодії |
| `onINP` | функція бібліотеки `web-vitals`, яка рахує INP і передає його у ваш колбек |
| `reportAllChanges` | параметр `onINP`: повідомляти значення щоразу, коли воно змінилося |
| термінове оновлення | оновлення стану, яке React рендерить одразу й без перерв |
| перехід, Transition | оновлення стану, позначене як нетермінове; його рендер можна перервати |
| `startTransition` | функція, яка одразу викликає вашу функцію й позначає її оновлення переходами |
| `isPending` | значення з `useTransition`: перехід почато, а його результат ще не показано |
| планувальник | пакет `scheduler`, який виконує роботу React окремими задачами |

## Що читати далі

- [Розбір читання до цього дня](../reading/f2-d05-reading.md): що саме написано в матеріалах дня й де що шукати.
- useTransition: сторінка довідника з застереженнями й розділом про типові проблеми.
- startTransition: коротка сторінка про функцію без хука.
- Interaction to Next Paint (INP): стаття web.dev з означенням показника й порогами.
- How the Core Web Vitals metrics thresholds were defined: стаття web.dev про те, як вивели пороги.
- README бібліотеки web-vitals: опис функції `onINP` і параметра `reportAllChanges`.
- PerformanceEventTiming: сторінка MDN про записи, з яких рахують INP.

---

Лекцію написано для цього плану. Вона спирається на документацію React, статті web.dev, README бібліотеки
`web-vitals`, сторінки MDN і на власне читання вихідного коду пакетів `react-dom` 19.3.1, `scheduler` 0.28.0 і
`web-vitals` 6.2.3, яке може не збігтися з іншими версіями. Усе переказано своїми словами, а права на ці тексти
належать їхнім авторам.
