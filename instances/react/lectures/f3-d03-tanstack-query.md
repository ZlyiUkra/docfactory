# Лекція. Фаза 3, день 3. Серверний стан: TanStack Query

Учора лоадери маршрутів навчилися вантажити дані сторінки ще до її рендеру. Проте лоадер нічого не пам'ятає: щоразу,
коли людина повертається на сторінку, він знову йде на сервер, а відповідь забуває одразу після рендеру. Сьогодні в
застосунку з'являється **кеш**, тобто збережена на боці браузера копія відповідей сервера, яку можна показати одразу,
без нового очікування. Цей кеш дає бібліотека TanStack Query. Вона ж бере на себе роботу, яку у фазі 1 ви писали
вручну в кожному ефекті: захист від гонок відповідей, скасування запитів, повтори після помилки. Скільки займає кожна
частина, сказано в розділі «Як читати цю лекцію».

Числа й вивід у лекції отримано на React 19.3.1, React Router 8.5.3, TanStack Query 5.108.4 (пакети
`@tanstack/react-query` і `@tanstack/react-query-devtools`), Vite 8.3.6 і TypeScript 6.0.3. Досліди без браузера
запускалися у Vitest 5.1.0 із середовищем jsdom 31.0.0, тобто в імітації документа браузера всередині Node, яка не
малює й не ходить у мережу. Досліди в браузері запускалися в `chrome-headless-shell` версії 158, тобто в Chromium без
вікна, яким скрипт керував через протокол інструментів розробника. Сторінки віддавав той самий невеликий сервер, що й
учора: він віддає продакшн-збірку і відповідає на запити до API із затримкою 500 мс. Біля кожного результату сказано,
де і як його отримано.

Документація TanStack Query у примірнику `tanstack-query` доходить до версії 5.103.3, а ваш проєкт ставить 5.108.4.
Ми порівняли шість сторінок, заданих на сьогодні, у сховищі коду TanStack Query за мітками двох версій. Сторінки
`Queries` і `Query Keys` однакові, а в `Overview`, `Quick Start`, `Important Defaults` і `Devtools` змінилися приклади
й опис кількох параметрів панелі. Що саме змінилося і що з цього важливо, сказано в розборі читання. Сервер
`tanstack-query-docs` питайте з версією `5`.

Практика дня переводить екрани прокату спорядження на TanStack Query. Щоб не показувати розв'язку, лекція бере інший
об'єкт: домашню бібліотеку з двох попередніх лекцій. Сьогодні на її головній сторінці є перелік авторів, який
приходить із сервера, а сторінка автора показує його ім'я й книжки.

Приклади цієї лекції можна запустити самому. Вони лежать у теці `spa/src/lab/f3-d03/`. Сама тека є застосунком
домашньої бібліотеки: у ній лежать `index.html`, `main.tsx`, дерево маршрутів і сторінки. Файли з закінченням
`.test.tsx` запускає Vitest, а файли з закінченням `.mjs` виконує Node. Скриптам із браузером потрібен Chrome,
запущений із відкритим протоколом інструментів розробника, як пояснила лекція «`useTransition` і перший замір INP»,
наприклад `google-chrome --headless=new --remote-debugging-port=9222`. Інший порт передайте змінною `CDP_PORT`. Над
кожним прикладом стоїть команда, яка його запускає, і тека, з якої її виконують.

Файл `types.tsx` у цій теці навмисно містить помилку типів, бо лекція показує на ньому, що каже TypeScript. Поки він
лежить у `spa/src`, команда `npx tsc --noEmit -p tsconfig.app.json` друкуватиме цю помилку, і перевірка практики через
неї не пройде. Тому перед практикою частини 1 видаліть цей один файл командою `rm src/lab/f3-d03/types.tsx` з теки
`spa`. Решту лабораторії лишіть, бо досліди наступних частин беруть файли попередніх, наприклад `api.ts` і
`fake-api.ts`. Усю теку `spa/src/lab/f3-d03/` разом із теками збірок `dist-…` усередині неї ви видалите на початку
практики частини 4. Практика дня лежить в іншій теці, `spa/src/lessons/f3-d03/`, і від цього не постраждає.
Лабораторії потрібні два нові пакети: сама бібліотека TanStack Query і її панель для розробника Devtools. Обидва
ставлять у теці `spa` ще під час частини 1 лекції, у розділі «Клієнт, провайдер і `useQuery`».

Налаштування Vite для лабораторії лежать в окремому файлі. Окрім того, що ви бачили в лекції «Маршрути», тут є
`server.proxy`: сервер розробки передає запити, що починаються з `/api/`, нашому серверу досліду. Коса риска в
кінці важлива. Без неї правило перехопило б і запит самого файла `api.ts` з цієї теки, бо його адреса на сервері
розробки, `/api.ts`, теж починається з `/api`. Ми натрапили на це самі: сторінка лишалася білою, а в консолі не було
жодної помилки. Номер його порту
задає змінна `API_PORT`, а без неї береться 4410.

Файл `spa/src/lab/f3-d03/lab.config.ts`:

```ts
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

// Налаштування лабораторії: та сама конфігурація служить серверу розробки, збірці й тестам.
// У режимі розробки запити /api/... йдуть на сервер досліду lab-server.mjs. Коса риска в кінці '/api/'
// потрібна: без неї правило перехопило б і сам файл /api.ts цієї теки.
export default defineConfig({
  plugins: [react()],
  server: { proxy: { '/api/': `http://localhost:${process.env.API_PORT ?? 4410}` } },
  test: {
    environment: 'jsdom',
    setupFiles: './src/setupTests.ts',
  },
})
```

Файл `spa/src/lab/f3-d03/index.html`:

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

Сервер досліду такий самий, як учора, лише тепер він віддає ще й перелік усіх авторів за адресою `/api/authors`:

Файл `spa/src/lab/f3-d03/lab-server.mjs`:

```js
// Сервер досліду: віддає зібраний застосунок і відповідає на запити /api/... через 500 мс.
// Запуск з теки spa: node src/lab/f3-d03/lab-server.mjs ПОРТ ТЕКА_ЗБІРКИ; тека збірки лежить поруч із цим файлом.
import { readFile } from 'node:fs/promises'
import { createServer } from 'node:http'
import { extname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { gzipSync } from 'node:zlib'

const [port, distName] = process.argv.slice(2)
const dist = fileURLToPath(new URL(`./${distName}/`, import.meta.url))
const DELAY = 500
const AUTHORS = [
  { id: 1, name: 'Леся Українка', years: '1871–1913' },
  { id: 2, name: 'Іван Франко', years: '1856–1916' },
]
const BOOKS = {
  1: [{ id: 11, title: 'Лісова пісня' }, { id: 12, title: 'Камінний господар' }, { id: 13, title: 'Бояриня' }],
  2: [{ id: 21, title: 'Захар Беркут' }, { id: 22, title: 'Украдене щастя' }],
}
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css' }
const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

function api(path) {
  if (path === '/api/authors') return AUTHORS
  let m = path.match(/^\/api\/authors\/(\d+)$/)
  if (m) return AUTHORS.find((a) => String(a.id) === m[1])
  m = path.match(/^\/api\/authors\/(\d+)\/books$/)
  if (m) return BOOKS[m[1]]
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
    if (path === '/') throw new Error('корінь')
    body = await readFile(file)
  } catch {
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

Застосунок ми зібрали у трьох варіантах, бо досліди порівнюють перелік з ефектом і перелік з `useQuery` з різним
`staleTime`. Варіант вибирають змінні `VITE_LIST` і `VITE_AUTHORS_STALE`: Vite передає в код змінні, назва яких
починається з `VITE_`, і код читає їх як `import.meta.env.VITE_LIST`. Зараз команди лише прочитайте. Вони спрацюють,
коли ви поставите обидва пакети, збережете файли частини 1 і файл `routes.ts`, який стоїть у частині 2, у розділі «Кеш
за ключем». Усі команди виконують із теки `spa`: спершу три збірки, а потім кожен сервер у своєму терміналі:

```bash
npx vite build src/lab/f3-d03 --config src/lab/f3-d03/lab.config.ts --outDir dist-query30
VITE_AUTHORS_STALE=0 npx vite build src/lab/f3-d03 --config src/lab/f3-d03/lab.config.ts --outDir dist-query0
VITE_LIST=effect npx vite build src/lab/f3-d03 --config src/lab/f3-d03/lab.config.ts --outDir dist-effect
node src/lab/f3-d03/lab-server.mjs 4411 dist-query30
node src/lab/f3-d03/lab-server.mjs 4412 dist-query0
node src/lab/f3-d03/lab-server.mjs 4413 dist-effect
node src/lab/f3-d03/lab-server.mjs 4410 dist-query30
API_PORT=4410 npx vite src/lab/f3-d03 --config src/lab/f3-d03/lab.config.ts --port 4420
```

Перші три сервери віддають збірки. Четвертий, на порту 4410, потрібен лише як API для сервера розробки з останнього
рядка, який працює на порту 4420.

**Після лекції ви зможете пояснити:**

- чим серверний стан відрізняється від стану, який компонент тримає в `useState`;
- що роблять `QueryClient`, `QueryClientProvider` і `useQuery` і що повертає `useQuery`;
- чим `status` відрізняється від `fetchStatus` і чому дані можуть бути на екрані, поки йде запит;
- як ключ запиту стає адресою запису в кеші і чому в ключі має бути кожна змінна, від якої залежить запит;
- чому кілька компонентів з одним ключем роблять один запит і що відбувається у `<StrictMode>`;
- що означають `staleTime` і `gcTime` і чим вони відрізняються;
- що саме змушує TanStack Query піти на сервер знову: повернення на екран, повернення на вкладку, відновлення мережі;
- як бібліотека повторює невдалий запит і скільки людина чекає на повідомлення про помилку;
- що показує панель Devtools і чому її немає в продакшн-збірці;
- чому копія `data` у `useState` перестає оновлюватися.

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
| 1 | Серверний стан і `useQuery` | перелік, який щоразу вантажиться заново; що ефект не робить сам; серверний стан проти клієнтського; клієнт, провайдер і `useQuery`; що `useQuery` повертає в кожному рендері; `status` і `fetchStatus`; тип `data` | 45 хвилин | перевести перелік з ефекту на `useQuery` і показати завантаження, помилку й фоновий запит за правильними полями |
| 2 | Ключі, гонки й один запит на всіх | кеш за ключем і кожен автор у своєму записі; ключ, у якому бракує змінної; як ключ стає рядком; гонка відповідей і роль `signal`; один запит на кількох читачів; `<StrictMode>` з ефектом і з `useQuery` | 30 хвилин | скласти ключ із кожної змінної запиту і пояснити, чому однакові ключі дають один запит |
| 3 | Свіжість, фокус, кеш і повтори | свіжі й застарілі дані і `staleTime`; повернення на екран як нове монтування; замір у браузері; повернення на вкладку й `refetchOnWindowFocus`; неактивні дані й `gcTime`; повтори після помилки | 30 хвилин | вибрати `staleTime` і `gcTime` для своїх даних і пояснити, що змушує бібліотеку піти на сервер знову |
| 4 | Devtools і пастка з копією | панель Devtools і чому її немає в збірці; пастка з копією `data` у `useState`; як перевірити самому; типові хибні уявлення; запитання за всю лекцію | 25 хвилин | прочитати кеш у Devtools і знайти копію серверних даних у стані компонента |

**Разом на всю лекцію:** 130 хвилин.

## Частина 1 з 4. Серверний стан і `useQuery`

Ця частина починає з переліку авторів, який щоразу вантажиться заново, бо ефект нічого не пам'ятає. Ви розберете, чим
серверний стан відрізняється від клієнтського, підключите TanStack Query і подивитеся, що повертає `useQuery` у
кожному рендері.

## Перелік, який щоразу вантажиться заново

Головна сторінка нашої бібліотеки показує перелік авторів. Перелік лежить на сервері за адресою `/api/authors`.
Спершу напишемо його так, як ви вже вмієте, з ефектом і прапорцем `ignore` з лекції «Синхронізація ефектами», розділ
«Запит у мережу»:

Файл `spa/src/lab/f3-d03/effect-list.tsx`:

```tsx
import { useEffect, useState } from 'react'
import { getJson, type Author } from './api'

// Для порівняння: той самий перелік, завантажений в ефекті, як у фазі 1.
export function AuthorsListEffect() {
  const [authors, setAuthors] = useState<Author[] | null>(null)
  useEffect(() => {
    let ignore = false
    getJson<Author[]>('/api/authors').then((a) => {
      if (!ignore) setAuthors(a)
    })
    return () => {
      ignore = true
    }
  }, [])
  if (!authors) return <p>Завантаження авторів…</p>
  return (
    <>
      <h1>Автори бібліотеки</h1>
      <ul className="authors">
        {authors.map((a) => (
          <li key={a.id}>{a.name}</li>
        ))}
      </ul>
    </>
  )
}
```

Функція `getJson` та сама, що й учора: вона робить `fetch`, кидає помилку, якщо статус відповіді не успішний, і
повертає розібраний JSON. Типи `Author` і `Book` описують автора й книжку:

Файл `spa/src/lab/f3-d03/api.ts`:

```ts
// Типи даних бібліотеки й функція запиту до API.
export type Author = { id: number; name: string; years: string }
export type Book = { id: number; title: string }

// GET-запит до API: повертає розібраний JSON або кидає помилку зі статусом відповіді.
export async function getJson<T>(path: string, signal?: AbortSignal): Promise<T> {
  const res = await fetch(path, { signal })
  if (!res.ok) throw new Error(`${path}: ${res.status}`)
  return (await res.json()) as T
}
```

Людина відкриває головну, переходить на сторінку Лесі Українки й повертається назад. Ми зібрали застосунок у
продакшн-збірку з цим переліком і повторили такий маршрут у Chrome без вікна. Мережу уповільнено набором Slow 4G, а
збережені копії файлів вимкнено, як учора в розділі «Уповільнена мережа». Людина повертається на головну через 10 і
через 35 секунд після першого завантаження переліку. Скрипт `back.mjs` записує кожен запит до API так, як його бачить
вкладка Network, і час від клацання «Головна» до появи переліку на екрані. Скрипт користується тим самим клієнтом
протоколу `cdp.mjs`, що й у лекції «Маршрути»:

Файл `spa/src/lab/f3-d03/cdp.mjs`:

```js
// Мінімальний клієнт протоколу інструментів розробника Chrome для скриптів цієї лабораторії.
// Chrome треба запустити заздалегідь, наприклад: google-chrome --headless=new --remote-debugging-port=9222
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

Файл `spa/src/lab/f3-d03/back.mjs`, запуск з теки `spa`: `node src/lab/f3-d03/back.mjs effect 4413 slow`:

```js
// Повернення на головну через 10 і 35 секунд: скільки запитів /api/authors і коли перелік на екрані.
// Запуск з теки spa: node src/lab/f3-d03/back.mjs ВАРІАНТ ПОРТ slow|none
import { openPage } from './cdp.mjs'

const [variant, port, net] = process.argv.slice(2)
const origin = `http://localhost:${port}`
// Пресет Slow 4G з коду DevTools: затримка 562,5 мс, 1,6 Мбіт/с униз, 0,75 Мбіт/с угору, з коефіцієнтом 0,9.
const SLOW_4G = { offline: false, latency: 562.5, downloadThroughput: (1.6e6 / 8) * 0.9, uploadThroughput: (750e3 / 8) * 0.9 }
const NONE = { offline: false, latency: 0, downloadThroughput: -1, uploadThroughput: -1 }

const page = await openPage()
await page.send('Network.setCacheDisabled', { cacheDisabled: true })
await page.send('Network.emulateNetworkConditions', net === 'slow' ? SLOW_4G : NONE)

// Журнал запитів до API так, як їх бачить вкладка Network: старт, кінець, скасування.
const t0 = Date.now()
const sec = () => ((Date.now() - t0) / 1000).toFixed(2).padStart(6)
const reqs = new Map()
const events = []
page.on((m) => {
  if (m.method === 'Network.requestWillBeSent' && m.params.request.url.includes('/api/')) {
    reqs.set(m.params.requestId, new URL(m.params.request.url).pathname)
    events.push(`${sec()} с  запит   ${reqs.get(m.params.requestId)}`)
  }
  if (m.method === 'Network.loadingFinished' && reqs.has(m.params.requestId))
    events.push(`${sec()} с  відповідь ${reqs.get(m.params.requestId)}`)
  if (m.method === 'Network.loadingFailed' && reqs.has(m.params.requestId))
    events.push(`${sec()} с  скасовано ${reqs.get(m.params.requestId)} (${m.params.errorText})`)
})

const waitFor = (sel) =>
  page.evaluate(`(async () => { const t = performance.now();
    while (!document.querySelector(${JSON.stringify(sel)})) await new Promise((r) => setTimeout(r, 5));
    return Math.round(performance.now() - t) })()`)
const click = (text) =>
  page.evaluate(`(async () => { const t = performance.now();
    [...document.querySelectorAll('a')].find((a) => a.textContent === ${JSON.stringify(text)}).click();
    return t })()`)
const text = () => page.evaluate(`document.querySelector('main').innerText.replace(/\\s+/g, ' ')`)

await page.send('Page.navigate', { url: `${origin}/` })
await waitFor('ul.authors li')
events.push(`${sec()} с  перелік авторів уперше на екрані`)
const loadedAt = Date.now()

for (const after of [10, 35]) {
  // Людина йде на сторінку автора за 3 с до повернення.
  await page.sleep(loadedAt + (after - 3) * 1000 - Date.now())
  await click('Леся Українка')
  await waitFor('ul.books li')
  events.push(`${sec()} с  на сторінці автора`)
  await page.sleep(loadedAt + after * 1000 - Date.now())
  events.push(`${sec()} с  клацання «Головна» (${after} с після першого завантаження)`)
  const start = await page.evaluate(`(async () => { const t = performance.now();
    [...document.querySelectorAll('a')].find((a) => a.textContent === 'Головна').click();
    while (!document.querySelector('ul.authors li')) await new Promise((r) => setTimeout(r, 5));
    return Math.round(performance.now() - t) })()`)
  events.push(`${sec()} с  перелік на екрані через ${start} мс після клацання`)
  await page.sleep(100)
  events.push(`${sec()} с  на екрані: «${await text()}»`)
  await page.sleep(1400)
  events.push(`${sec()} с  на екрані: «${await text()}»`)
}
console.log(`${variant}, ${net === 'slow' ? 'Slow 4G' : 'без уповільнення'}, продакшн-збірка:`)
console.log(events.map((e) => '  ' + e).join('\n'))
await page.close()
```

- Аргументи команди називають варіант для заголовка, порт сервера й мережу: `slow` вмикає набір Slow 4G, як учора в
  розділі «Уповільнена мережа».
- Обробник подій протоколу записує в масив `events` кожен запит до `/api/`, його кінець і скасування.
- Функція `waitFor` кожні 5 мс перевіряє, чи з'явився на сторінці потрібний елемент, і повертає, скільки мілісекунд
  чекала. Функція `click` клацає посилання за текстом, а `text` повертає видимий текст у `<main>`.
- Цикл двічі веде людину на сторінку Лесі Українки за 3 секунди до повернення, а потім клацає «Головна» через 10 і
  через 35 секунд після першого завантаження переліку.
- Після повернення скрипт двічі записує текст на екрані: через 100 мс і ще через 1,4 секунди.

Самі ви зможете повторити цей замір, коли запрацюють команди зі вступу до лекції, тобто коли у вас будуть обидва
пакети й файл `routes.ts` із частини 2. Скрипт надрукував:

```text
$ node src/lab/f3-d03/back.mjs effect 4413 slow
effect, Slow 4G, продакшн-збірка:
    1.80 с  запит   /api/authors
    2.38 с  відповідь /api/authors
    2.38 с  перелік авторів уперше на екрані
    9.40 с  запит   /api/authors/1
    9.40 с  запит   /api/authors/1/books
    9.97 с  відповідь /api/authors/1
    9.98 с  відповідь /api/authors/1/books
    9.98 с  на сторінці автора
   12.38 с  клацання «Головна» (10 с після першого завантаження)
   12.39 с  запит   /api/authors
   12.96 с  відповідь /api/authors
   12.96 с  перелік на екрані через 580 мс після клацання
   13.06 с  на екрані: «Автори бібліотеки Леся Українка Іван Франко»
   14.47 с  на екрані: «Автори бібліотеки Леся Українка Іван Франко»
   34.39 с  запит   /api/authors/1
   34.39 с  запит   /api/authors/1/books
   34.39 с  на сторінці автора
   34.96 с  відповідь /api/authors/1
   34.97 с  відповідь /api/authors/1/books
   37.38 с  клацання «Головна» (35 с після першого завантаження)
   37.39 с  запит   /api/authors
   37.96 с  відповідь /api/authors
   37.96 с  перелік на екрані через 575 мс після клацання
   38.06 с  на екрані: «Автори бібліотеки Леся Українка Іван Франко»
   39.46 с  на екрані: «Автори бібліотеки Леся Українка Іван Франко»
```

Рядки із запитами `/api/authors/1` належать сторінці автора: її запити розбирає частина 2, розділ «Кожен автор у
своєму записі». Кожне повернення на головну коштувало людині повної затримки API, близько 580 мс, хоча перелік за ці
секунди не змінився. Причина в тому, як ефект зберігає дані. Відповідь лежить у стані компонента `AuthorsListEffect`.
Коли людина йде на сторінку автора, React прибирає цей компонент з екрана разом з усім його станом. Коли людина
повертається, React створює новий екземпляр компонента з порожнім станом, і ефект іде на сервер заново.

Ця втрата пам'яті не єдина проблема ефекту. Ось що він не робить або робить лише тому, що ви написали це вручну:

- **Кеш.** Відповідь живе лише поки живе компонент. Інший компонент, якому потрібен той самий перелік, піде на сервер
  удруге.
- **Один запит на всіх.** Два компоненти, які одночасно показують перелік авторів, роблять два однакові запити.
- **Гонки відповідей.** Прапорець `ignore` і `AbortController` ви пишете в кожному ефекті самі, як показала лекція
  «Синхронізація ефектами» в розділах «Прапорець `ignore`» і «`AbortController`».
- **Повтори.** Якщо сервер на мить відповів помилкою, ефект одразу показує помилку.
- **Оновлення.** Якщо людина залишила вкладку на годину й повернулася, вона бачить годинної давнини перелік, поки
  сама не оновить сторінку.

Учорашні лоадери розв'язали проблему водоспаду, тобто черги запитів, які могли б іти разом. Кешу вони не дали: лоадер
так само вантажить усе щоразу, коли людина приходить на сторінку. Перші три пункти TanStack Query виконує сама, а для
двох останніх має налаштування з розумними значеннями за замовчуванням.

## Серверний стан

Перш ніж писати код, варто зрозуміти, чим дані з сервера відрізняються від звичайного стану компонента. Сторінка
`Overview` документації TanStack Query пояснює це в розділі `Motivation`.

Стан, який ви досі тримали в `useState`, належить вашому застосунку. Текст у полі пошуку, відкрите вікно, вибрана
вкладка існують лише в браузері людини. Ніхто інший не може їх змінити, і вони завжди правильні, бо ваш код і є
єдиним джерелом правди про них. Такий стан документація називає **клієнтським станом**.

Перелік авторів поводиться інакше. Справжній перелік лежить на сервері, а браузер має лише копію, отриману в певну
мить. Сторінка `Overview` перелічує, чим такий **серверний стан** відрізняється. Своїми словами:

- він зберігається десь далеко, у місці, яким ви, можливо, не керуєте;
- прочитати чи змінити його можна лише асинхронно, тобто запитом, відповідь на який прийде пізніше;
- ним володієте не лише ви: інші люди можуть змінити його без вашого відома;
- тому копія в браузері може застаріти, якщо за нею не стежити.

Звідси випливають задачі, які та сама сторінка називає складними: кешувати, поєднувати однакові запити в один,
оновлювати застарілі дані у фоні, знати, коли дані застаріли, звільняти пам'ять від даних, які вже ніхто не показує.
TanStack Query є бібліотекою саме для серверного стану. Клієнтський стан лишається в `useState`, `useReducer` і
контексті, як і було.

## Клієнт, провайдер і `useQuery`

Бібліотека ставиться одним пакетом. Виконайте команду в теці `spa`:

```bash
npm install @tanstack/react-query@5.108.4
```

Файли лабораторії беруть ще й пакет панелі Devtools, яка показує записи кешу. Про саму панель розповідає частина 4,
розділ «Devtools: що бачить розробник», але пакет поставте вже тепер, бо без нього застосунок лабораторії не
збереться:

```bash
npm install @tanstack/react-query-devtools@5.108.4
```

Обидва пакети лишаються в проєкті: їх беруть і практика дня, і завтрашній застосунок. Коли практика знову покаже ці
дві команди, вони вже нічого не змінять.

Далі потрібні три речі. Сторінка `Quick Start` показує їх в одному прикладі, а ось як вони виглядають у нашій
бібліотеці.

**Клієнт запитів.** `QueryClient` є об'єктом, у якому живе кеш і налаштування за замовчуванням. Застосунку потрібен
один такий об'єкт, тому його створюють один раз, на верхньому рівні модуля, так само як учорашній маршрутизатор:

Файл `spa/src/lab/f3-d03/main.tsx`:

```tsx
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { ReactQueryDevtools } from '@tanstack/react-query-devtools'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { createBrowserRouter } from 'react-router'
import { RouterProvider } from 'react-router/dom'
import { routes } from './routes'

// Один клієнт на весь застосунок: у ньому живе кеш.
const queryClient = new QueryClient()
const router = createBrowserRouter(routes)

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
      <ReactQueryDevtools initialIsOpen={import.meta.env.VITE_DEVTOOLS_OPEN === '1'} />
    </QueryClientProvider>
  </StrictMode>,
)
```

Файл `main.tsx` імпортує дерево маршрутів із `./routes`. Файл `routes.ts` лекція показує в частині 2, у розділі «Кеш
за ключем». Якщо ви запускаєте приклади самі, збережіть його разом із `main.tsx`: без нього збірка й перевірка типів
зупиняються на цьому імпорті.

**Провайдер.** `QueryClientProvider` передає клієнт усім компонентам усередині себе. Це звичайний контекст React, як у
лекції «Контекст»: провайдер ставлять високо в дереві, а хуки бібліотеки знаходять клієнт найближчого провайдера над
собою. Маршрутизатор стоїть усередині провайдера, тому кожна сторінка бачить той самий кеш. Рядок
`<ReactQueryDevtools … />` додає панель для розробника, про неї розповідає частина 4. Змінна `VITE_DEVTOOLS_OPEN`
потрібна лише нашим дослідам.

**Хук `useQuery`.** Компонент оголошує, які дані йому потрібні, і отримує їх разом зі станом завантаження. Ось перелік
авторів, переписаний з ефекту:

Файл `spa/src/lab/f3-d03/pages.tsx`:

```tsx
import { useQuery } from '@tanstack/react-query'
import { NavLink, Outlet, useParams } from 'react-router'
import { getJson, type Author, type Book } from './api'

// Скільки мілісекунд перелік авторів вважається свіжим. Збірка досліду може змінити це число.
const AUTHORS_STALE_MS = Number(import.meta.env.VITE_AUTHORS_STALE ?? 30_000)

// Каркас: навігація й місце для сторінки.
export function Layout() {
  return (
    <>
      <nav>
        <NavLink to="/" end>Головна</NavLink> <NavLink to="/authors/1">Леся Українка</NavLink>{' '}
        <NavLink to="/authors/2">Іван Франко</NavLink>
      </nav>
      <main>
        <Outlet />
      </main>
    </>
  )
}

// Головна: перелік авторів із сервера.
export function AuthorsList() {
  const { isPending, isError, error, data, isFetching } = useQuery({
    queryKey: ['authors'],
    queryFn: ({ signal }) => getJson<Author[]>('/api/authors', signal),
    staleTime: AUTHORS_STALE_MS,
  })
  if (isPending) return <p>Завантаження авторів…</p>
  if (isError) return <p role="alert">Не вдалося: {error.message}</p>
  return (
    <>
      <h1>Автори бібліотеки {isFetching && <small>оновлюю…</small>}</h1>
      <ul className="authors">
        {data.map((a) => (
          <li key={a.id}>{a.name}</li>
        ))}
      </ul>
    </>
  )
}

// Сторінка автора: два запити з різними ключами.
export function AuthorPage() {
  const { authorId } = useParams()
  const author = useQuery({
    queryKey: ['authors', authorId],
    queryFn: ({ signal }) => getJson<Author>(`/api/authors/${authorId}`, signal),
  })
  const books = useQuery({
    queryKey: ['authors', authorId, 'books'],
    queryFn: ({ signal }) => getJson<Book[]>(`/api/authors/${authorId}/books`, signal),
  })
  return (
    <article>
      <h1>{author.data ? author.data.name : 'Завантаження автора…'}</h1>
      {books.data ? (
        <ul className="books">
          {books.data.map((b) => (
            <li key={b.id}>{b.title}</li>
          ))}
        </ul>
      ) : (
        <p>Завантаження книжок…</p>
      )}
    </article>
  )
}
```

Пройдімо рядками.

- `queryKey: ['authors']` є **ключем запиту**, тобто масивом, який називає дані. За цим ключем бібліотека шукає й
  зберігає запис у кеші. Ключі розбирає частина 2, розділ «Кеш за ключем».
- `queryFn` є **функцією запиту**, тобто функцією, яка йде по дані й повертає проміс. Сторінка `Queries` ставить їй
  одну вимогу: проміс має або дати дані, або кинути помилку. Наш `getJson` кидає помилку, коли статус не успішний.
  Це важливо, бо сам `fetch` на статус 500 помилки не кидає, як пояснювала лекція «Мережа», розділ «Коли проміс від
  `fetch` відхиляється».
- Функція запиту отримує аргумент від бібліотеки, і з нього тут узято `signal`. Це сигнал скасування, такий самий, як
  у лекції «Мережа» і в учорашніх лоадерах. Бібліотека подає його, коли запит більше нікому не потрібен. Що це дає,
  покажуть розділи «Гонка відповідей» і «Один запит на кількох читачів» у частині 2.
- `staleTime` каже, скільки мілісекунд дані вважаються свіжими. Ми ставимо 30 секунд. Це найважливіше налаштування
  дня, і йому присвячено розділ «Свіжі й застарілі дані: `staleTime`» у частині 3.
- `useQuery` повертає об'єкт із кількома полями. `isPending` дорівнює `true`, поки даних ще немає. `isError` дорівнює
  `true`, коли запит закінчився помилкою, а сама помилка лежить в `error`. `data` містить дані. `isFetching` дорівнює
  `true`, поки функція запиту працює, і тут ми показуємо поруч із заголовком напис «оновлюю…».

Каркас `Layout` на початку файла малює навігацію й `<Outlet />`, як у лекції «Маршрути», а сторінку автора
`AuthorPage` наприкінці файла розбирає частина 2. У компоненті `AuthorsList` немає ні `useState`, ні `useEffect`, ні
прапорця `ignore`. Компонент лише каже, які дані йому потрібні, а
коли їх вантажити, вирішує бібліотека.

### Що повертає `useQuery` у кожному рендері

Щоб побачити, як змінюються ці поля, ми написали тест у jsdom. У jsdom мережі немає, тому дослід, як і вчора,
підміняє глобальний `fetch` функцією `installFakeApi`. Підмінена функція відповідає через заданий час і записує в
журнал старт і відповідь кожного запиту:

Файл `spa/src/lab/f3-d03/fake-api.ts`:

```ts
// Підмінений fetch для дослідів у jsdom: справжньої мережі там немає.
// Кожна відповідь приходить через заданий час, а журнал записує старт, відповідь і скасування.
import { vi } from 'vitest'

export const log: string[] = []
let t0 = 0
export const now = () => Math.round((performance.now() - t0) / 10) * 10
export function resetClock() {
  t0 = performance.now()
  log.length = 0
}

// «База» сервера. Тест може змінити її, ніби хтось інший додав запис.
export const server = {
  authors: [] as { id: number; name: string; years: string }[],
  books: {} as Record<string, { id: number; title: string }[]>,
  failing: new Set<string>(), // адреси, які відповідають статусом 500
}
function reset() {
  server.authors = [
    { id: 1, name: 'Леся Українка', years: '1871–1913' },
    { id: 2, name: 'Іван Франко', years: '1856–1916' },
  ]
  server.books = {
    '1': [{ id: 11, title: 'Лісова пісня' }, { id: 12, title: 'Камінний господар' }],
    '2': [{ id: 21, title: 'Захар Беркут' }],
  }
  server.failing.clear()
}

// delay: затримка за замовчуванням; byPath: окремі затримки для певних адрес.
export function installFakeApi(delay = 500, byPath: Record<string, number> = {}) {
  reset()
  vi.stubGlobal('fetch', (path: string, init?: RequestInit) => {
    log.push(`${now()} мс: старт ${path}`)
    const ms = byPath[path] ?? delay
    return new Promise<Response>((resolve, reject) => {
      const timer = setTimeout(() => {
        log.push(`${now()} мс: відповідь ${path}`)
        if (server.failing.has(path)) return resolve(Response.json({ error: 'boom' }, { status: 500 }))
        const parts = path.split('/') // ['', 'api', 'authors', '1', 'books']
        const body =
          parts.length === 3
            ? server.authors
            : parts.length === 4
              ? server.authors.find((a) => String(a.id) === parts[3])
              : server.books[parts[3]]
        resolve(Response.json(structuredClone(body)))
      }, ms)
      init?.signal?.addEventListener('abort', () => {
        clearTimeout(timer)
        log.push(`${now()} мс: скасовано ${path}`)
        reject(init.signal!.reason)
      })
    })
  })
}
```

- `installFakeApi(500)` підміняє `fetch` так, що кожна відповідь приходить через 500 мс. Другий аргумент дає окремі
  затримки для окремих адрес: він знадобиться в частині 2, у розділі «Гонка відповідей».
- Об'єкт `server` є «базою» підміненого сервера. Тест може додати в неї автора, ніби це зробила інша людина, або
  записати адресу в `server.failing`, і тоді сервер відповідатиме на неї статусом 500.
- Функція `now` повертає мілісекунди від початку відліку, округлені до десятків, а `resetClock` починає відлік заново
  й очищає журнал. Таймери в jsdom спрацьовують не точно в задану мить, тому ваші числа можуть відрізнятися від наших
  на 10–20 мс.
- Обробник події `abort` записує скасування запиту: про нього розділ «Гонка відповідей» у частині 2.

Компонент тесту записує в той самий журнал кожен свій рендер:

Файл `spa/src/lab/f3-d03/basic.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d03/basic.test.tsx --config src/lab/f3-d03/lab.config.ts --disable-console-intercept`:

```tsx
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { test } from 'vitest'
import { getJson, type Author } from './api'
import { installFakeApi, log, now, resetClock } from './fake-api'

// Компонент записує в журнал кожен свій рендер: status, fetchStatus і скільки авторів у data.
function Authors() {
  const q = useQuery({
    queryKey: ['authors'],
    queryFn: ({ signal }) => getJson<Author[]>('/api/authors', signal),
  })
  log.push(`${now()} мс: рендер status=${q.status} fetchStatus=${q.fetchStatus} data=${q.data ? q.data.length + ' авторів' : 'undefined'}`)
  if (q.isPending) return <p>Завантаження авторів…</p>
  if (q.isError) return <p>Помилка: {q.error.message}</p>
  return <ul>{q.data.map((a) => <li key={a.id}>{a.name}</li>)}</ul>
}

test('перший запит', async () => {
  installFakeApi(500)
  const client = new QueryClient()
  resetClock()
  render(<QueryClientProvider client={client}><Authors /></QueryClientProvider>)
  await screen.findByText('Іван Франко', {}, { timeout: 2000 })
  console.log(log.join('\n'))
})
```

```text
10 мс: рендер status=pending fetchStatus=fetching data=undefined
20 мс: старт /api/authors
520 мс: відповідь /api/authors
520 мс: рендер status=success fetchStatus=idle data=2 авторів
```

У тесті ми самі створюємо `new QueryClient()`, щоб кожен тест мав порожній кеш. Компонент відрендерився двічі. У
першому рендері даних ще немає, а запит лише збирається піти: він почався на 20-й мілісекунді, після того як React
показав перший рендер. Бібліотека підписує компонент на запис кешу вже після рендеру, так само як ефект запускається
після рендеру, тому запит і стартує трохи пізніше. Коли через 500 мс прийшла відповідь, бібліотека попросила React
відрендерити компонент знову, уже з даними.

### `status` і `fetchStatus`: два різні запитання

У журналі видно два поля стану, і сторінка `Queries` пояснює, навіщо їх два. Поле `status` відповідає на запитання
«чи є дані?». Воно має три значення: `pending`, коли даних ще немає, `error`, коли запит закінчився помилкою, і
`success`, коли дані є. Поля `isPending`, `isError` і `isSuccess` є скороченнями для цих трьох значень.

Поле `fetchStatus` відповідає на інше запитання: «чи працює зараз функція запиту?». Значення `fetching` означає, що
запит іде, `idle` означає, що нічого не відбувається, а `paused` означає, що запит хотів піти, але бібліотека
поставила його на паузу, бо немає мережі. Поле `isFetching` дорівнює `true`, коли `fetchStatus` дорівнює `fetching`.

Ці два поля незалежні, і будь-яке поєднання можливе. Найважливіше для сьогоднішнього дня поєднання таке: `status`
дорівнює `success`, а `fetchStatus` дорівнює `fetching`. Це означає, що дані вже є й показані, а бібліотека тим часом
перевіряє на сервері, чи вони не змінилися. Таке оновлення називають **фоновим запитом**, бо людина бачить дані й не
чекає на нього. Саме тому `AuthorsList` перевіряє `isPending`, а не `isFetching`: напис «Завантаження авторів…»
замість переліку має з'являтися лише тоді, коли показати справді нічого.

| `status` | `fetchStatus` | Що це означає |
|----------|---------------|---------------|
| `pending` | `fetching` | даних немає, перший запит іде; людина бачить «Завантаження…» |
| `success` | `idle` | дані є, запиту немає |
| `success` | `fetching` | дані показано, а у фоні йде перевірка; у нашій бібліотеці поруч напис «оновлюю…» |
| `pending` | `paused` | даних немає, і запит чекає на мережу |
| `error` | `idle` | усі спроби закінчилися помилкою, вона лежить в `error` |

### Що знає TypeScript про `data`

Поки `status` дорівнює `pending`, поля `data` ще немає. TypeScript це знає: тип `data` для нашого запиту дорівнює
`Author[] | undefined`. Тип узято з того, що повертає функція запиту, тобто з `getJson<Author[]>`. Ми навмисно
звернулися до `data.length` без жодної перевірки, а в другому компоненті з перевірками:

Файл `spa/src/lab/f3-d03/types.tsx`, запуск з теки `spa`: `npx tsc --noEmit -p tsconfig.app.json`:

```tsx
// Перевірка типів: що TypeScript знає про data.
import { useQuery } from '@tanstack/react-query'
import { getJson, type Author } from './api'

export function NoCheck() {
  const { data } = useQuery({ queryKey: ['authors'], queryFn: () => getJson<Author[]>('/api/authors') })
  return <p>{data.length}</p>
}

export function WithCheck() {
  const { isPending, isError, error, data } = useQuery({
    queryKey: ['authors'],
    queryFn: () => getJson<Author[]>('/api/authors'),
  })
  if (isPending) return <p>Завантаження…</p>
  if (isError) return <p>{error.message}</p>
  return <p>{data.length}</p>
}
```

Команда перевіряє типи в усій теці `spa/src`. Ми запустили її, коли інших помилок там не було, і вона надрукувала:

```text
src/lab/f3-d03/types.tsx(7,14): error TS18048: 'data' is possibly 'undefined'.
```

Помилка одна, у компоненті `NoCheck`. У `WithCheck` TypeScript після двох `return` знає, що лишився тільки випадок
`success`, і звужує тип `data` до `Author[]`. Так само звужувалися розрізнювані об'єднання в лекції «Стан як набір
станів екрана», розділ «Розрізнюване об'єднання як опис стану»: перевірка одного поля каже компілятору, яка форма в
усього об'єкта. Сторінка `Queries` радить саме такий порядок: спершу `isPending`, потім `isError`, а далі вважати, що
дані є.

## Що винести з частини 1

- Дані в стані компонента зникають разом із компонентом, тому кожне повернення на екран коштує повної затримки API.
- Серверний стан лежить далеко, читається асинхронно, змінюється іншими людьми й тому може застаріти.
- `QueryClient` створюють один раз, `QueryClientProvider` передає його вниз, а `useQuery` отримує ключ і функцію
  запиту.
- Функція запиту має кинути помилку на неуспішний статус, бо `fetch` сам не кидає її на 500.
- `status` відповідає, чи є дані, а `fetchStatus` відповідає, чи йде запит. Поєднання `success` і `fetching` означає
  фоновий запит.
- Напис завантаження показують за `isPending`, а не за `isFetching`. Після перевірок `isPending` і `isError` тип
  `data` звужується.

## Зупинка після частини 1: перевірте себе

**1. Чому з ефектом кожне повернення на головну коштує близько 580 мс?**

<details><summary>Відповідь</summary>

Перелік лежить у стані компонента, а React прибирає компонент разом зі станом, коли людина йде. Новий екземпляр
починає з порожнього стану й іде на сервер заново.

</details>

**2. Перелік показано, а поруч із заголовком напис «оновлюю…». Які значення мають `status` і `fetchStatus`?**

<details><summary>Відповідь</summary>

`success` і `fetching`: дані є й показані, а бібліотека у фоні перевіряє, чи вони не змінилися.

</details>

**3. Чому функція запиту мусить кидати помилку на статус 500?**

<details><summary>Відповідь</summary>

Сам `fetch` на 500 не кидає. Без перевірки `res.ok` бібліотека поклала б тіло помилки в `data` і не повторювала б
запиту.

</details>

## Частина 2 з 4. Ключі, гонки й один запит на всіх

Перша частина показала `useQuery` на одному переліку. Ця частина переходить до сторінки автора, де запити залежать від
номера з адреси. Ви побачите, як ключ стає адресою запису в кеші, чому без прапорця `ignore` немає гонки і чому кілька
компонентів з одним ключем роблять один запит.

## Кеш за ключем

Тепер сторінка автора. Вона показує ім'я автора й перелік його книжок, тобто робить два запити:

Частина файла `spa/src/lab/f3-d03/pages.tsx`, окремо не запускається:

```tsx
// Сторінка автора: два запити з різними ключами.
export function AuthorPage() {
  const { authorId } = useParams()
  const author = useQuery({
    queryKey: ['authors', authorId],
    queryFn: ({ signal }) => getJson<Author>(`/api/authors/${authorId}`, signal),
  })
  const books = useQuery({
    queryKey: ['authors', authorId, 'books'],
    queryFn: ({ signal }) => getJson<Book[]>(`/api/authors/${authorId}/books`, signal),
  })
  return (
    <article>
      <h1>{author.data ? author.data.name : 'Завантаження автора…'}</h1>
      {books.data ? (
        <ul className="books">
          {books.data.map((b) => (
            <li key={b.id}>{b.title}</li>
          ))}
        </ul>
      ) : (
        <p>Завантаження книжок…</p>
      )}
    </article>
  )
}
```

Номер автора `authorId` приходить з адреси через `useParams`, як у лекції «Маршрути». Обидва запити мають його в
ключі. Сторінка `Query Keys` пояснює правило: ключ має однозначно описувати дані, тому кожна змінна, від якої
залежить функція запиту, мусить стояти в ключі. Ключ `['authors', '1']` означає «автор номер 1», а
`['authors', '1', 'books']` означає «книжки автора номер 1». Для бібліотеки це два різні записи кешу.

Дерево маршрутів звичайне, як у лекції «Маршрути», і лоадерів тут немає: сьогодні дані вантажать компоненти, а
поєднувати лоадер із кешем ви вчитиметеся завтра. Змінна `VITE_LIST` дозволяє збірці досліду взяти замість
`AuthorsList` перелік з ефектом із частини 1, розділ «Перелік, який щоразу вантажиться заново»:

Файл `spa/src/lab/f3-d03/routes.ts`:

```ts
import type { RouteObject } from 'react-router'
import { AuthorsListEffect } from './effect-list'
import { AuthorPage, AuthorsList, Layout } from './pages'

// Збірка досліду з VITE_LIST=effect бере перелік з ефектом, щоб порівняти.
const List = import.meta.env.VITE_LIST === 'effect' ? AuthorsListEffect : AuthorsList

export const routes: RouteObject[] = [
  {
    path: '/',
    Component: Layout,
    children: [
      { index: true, Component: List },
      { path: 'authors/:authorId', Component: AuthorPage },
    ],
  },
]
```

### Кожен автор у своєму записі

Тест відкриває сторінку Лесі Українки, чекає на її книжки, а потім клацає «Іван Франко» і знову «Леся Українка». Через
20 мс після кожного клацання й ще через 400 мс він записує, що на екрані, а наприкінці друкує всі записи кешу. Метод
`client.getQueryCache().getAll()` повертає записи, а поле `queryHash` кожного запису є його ключем, перетвореним на
рядок.

Файл `spa/src/lab/f3-d03/keys.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d03/keys.test.tsx --config src/lab/f3-d03/lab.config.ts --disable-console-intercept -t "ключі з номером"`:

```tsx
import { QueryClient, QueryClientProvider, hashKey, useQuery } from '@tanstack/react-query'
import { fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { test } from 'vitest'
import { getJson, type Book } from './api'
import { AuthorPage, Layout } from './pages'
import { installFakeApi, log, now, resetClock } from './fake-api'

const tree = (Page: () => React.ReactNode) => [
  { path: '/', Component: Layout, children: [{ path: 'authors/:authorId', Component: Page }] },
]

// Що на екрані: заголовок і книжки.
const screenText = () => {
  const main = document.querySelector('main')!
  const h1 = main.querySelector('h1')?.textContent
  const items = [...main.querySelectorAll('li')].map((li) => li.textContent).join(', ')
  return `${h1} | ${items || main.querySelector('p')?.textContent}`
}

test('ключі з номером автора', async () => {
  installFakeApi(300)
  const client = new QueryClient()
  const router = createMemoryRouter(tree(AuthorPage), { initialEntries: ['/authors/1'] })
  render(<QueryClientProvider client={client}><RouterProvider router={router} /></QueryClientProvider>)
  await screen.findByText('Камінний господар')
  resetClock()
  for (const name of ['Іван Франко', 'Леся Українка']) {
    fireEvent.click(screen.getByRole('link', { name }))
    await new Promise((r) => setTimeout(r, 20))
    log.push(`${now()} мс: клацнули «${name}», на екрані: ${screenText()}`)
    await new Promise((r) => setTimeout(r, 400))
    log.push(`${now()} мс: на екрані: ${screenText()}`)
  }
  console.log(log.join('\n'))
  console.log('записи кешу:', client.getQueryCache().getAll().map((q) => q.queryHash).join('  '))
})

// Помилка: номер автора є в queryFn, але не в ключі.
function BooksWrongKey() {
  const { authorId } = useParamsSafe()
  const books = useQuery({
    queryKey: ['books'],
    queryFn: ({ signal }) => getJson<Book[]>(`/api/authors/${authorId}/books`, signal),
  })
  return (
    <>
      <h1>Автор {authorId}</h1>
      <ul>{books.data?.map((b) => <li key={b.id}>{b.title}</li>)}</ul>
    </>
  )
}
import { useParams } from 'react-router'
const useParamsSafe = () => useParams()

test('ключ без номера автора', async () => {
  installFakeApi(300)
  const client = new QueryClient()
  const router = createMemoryRouter(tree(BooksWrongKey), { initialEntries: ['/authors/1'] })
  render(<QueryClientProvider client={client}><RouterProvider router={router} /></QueryClientProvider>)
  await screen.findByText('Камінний господар')
  resetClock()
  fireEvent.click(screen.getByRole('link', { name: 'Іван Франко' }))
  await new Promise((r) => setTimeout(r, 1000))
  log.push(`${now()} мс: на екрані: ${screenText()}`)
  console.log(log.join('\n'))
  console.log('записи кешу:', client.getQueryCache().getAll().map((q) => q.queryHash).join('  '))
})

test('хеш ключа', () => {
  console.log(hashKey(['books', { page: 2, sort: 'title' }]))
  console.log(hashKey(['books', { sort: 'title', page: 2 }]))
  console.log(hashKey(['books', 2, 'title']))
  console.log(hashKey(['books', 'title', 2]))
  console.log(hashKey(['authors', '1']), hashKey(['authors', 1]))
})
```

Функція `tree` будує дерево з каркасом і сторінкою, яку їй передали, а `screenText` складає рядок із заголовка й
книжок на екрані. Тест надрукував:

```text
60 мс: старт /api/authors/2
60 мс: старт /api/authors/2/books
80 мс: клацнули «Іван Франко», на екрані: Завантаження автора… | Завантаження книжок…
360 мс: відповідь /api/authors/2
360 мс: відповідь /api/authors/2/books
480 мс: на екрані: Іван Франко | Захар Беркут
480 мс: старт /api/authors/1
480 мс: старт /api/authors/1/books
500 мс: клацнули «Леся Українка», на екрані: Леся Українка | Лісова пісня, Камінний господар
780 мс: відповідь /api/authors/1
780 мс: відповідь /api/authors/1/books
900 мс: на екрані: Леся Українка | Лісова пісня, Камінний господар
записи кешу: ["authors","1"]  ["authors","1","books"]  ["authors","2"]  ["authors","2","books"]
```

Порівняйте два клацання. Франка в кеші ще не було, тому через 20 мс після клацання на екрані «Завантаження автора…», і
людина чекає 300 мс. Леся Українка в кеші вже була, тому її ім'я й книжки з'явилися одразу, ще до відповіді сервера.
При цьому запити `/api/authors/1` і `/api/authors/1/books` однаково пішли: бібліотека показала збережені дані й
паралельно перевірила, чи вони не змінилися. Чому вона перевіряла, пояснює частина 3, розділ «Свіжі й застарілі дані:
`staleTime`».

Наприкінці в кеші чотири записи, по два на кожного автора. Компонент `AuthorPage` при цьому той самий, а запис у кеші
обирає ключ. Числа в журналі показують ще одну річ: між клацанням і стартом запиту минає кілька десятків мілісекунд.
За цей час маршрутизатор змінює адресу, React рендерить нову сторінку, і лише після рендеру бібліотека запускає
запит. Учора лоадери починали запит у саму мить клацання. Об'єднати обидві переваги вчить завтрашній день.

### Ключ, у якому бракує змінної

Що буде, якщо номер автора стоїть у функції запиту, але не в ключі? Ми написали таку сторінку книжок:

Частина файла `spa/src/lab/f3-d03/keys.test.tsx`, окремо не запускається:

```tsx
// Помилка: номер автора є в queryFn, але не в ключі.
function BooksWrongKey() {
  const { authorId } = useParamsSafe()
  const books = useQuery({
    queryKey: ['books'],
    queryFn: ({ signal }) => getJson<Book[]>(`/api/authors/${authorId}/books`, signal),
  })
  return (
    <>
      <h1>Автор {authorId}</h1>
      <ul>{books.data?.map((b) => <li key={b.id}>{b.title}</li>)}</ul>
    </>
  )
}
```

`useParamsSafe` у тесті просто викликає `useParams`. Тест відкриває автора 1, а потім клацає «Іван Франко» і чекає
секунду. Його запускає та сама команда з `-t "ключ без номера"`:

```text
1010 мс: на екрані: Автор 2 | Лісова пісня, Камінний господар
записи кешу: ["books"]
```

За секунду не пішло жодного запиту, і на сторінці автора 2 лишилися книжки Лесі Українки. Для бібліотеки ключ не
змінився, тому й запис кешу той самий, а дані в ньому вже є. Те, що функція запиту тепер звертається за іншою адресою,
бібліотека не бачить, бо порівнює лише ключі. Сторінка `Query Keys` каже про це так: ключ працює як залежності функції
запиту, і коли змінна в ключі змінюється, запит повторюється сам. Це те саме правило, що й зі списком залежностей
ефекту в лекції «Залежності ефекту й власні хуки». Для залежностей ефекту лінт мав правило
`react-hooks/exhaustive-deps`, а для ключів TanStack Query існує окремий додаток до ESLint
`@tanstack/eslint-plugin-query` з правилом під тією самою назвою. Ми його не ставили, бо це нова залежність проєкту.

### Як ключ стає рядком

Бібліотека перетворює ключ на рядок функцією `hashKey` і порівнює вже рядки. Сторінка `Query Keys` каже, що порядок
полів в об'єкті всередині ключа значення не має, а порядок елементів масиву має. Ми перевірили це, викликавши
`hashKey` напряму. Цей тест запускає та сама команда з `-t "хеш ключа"`:

Частина файла `spa/src/lab/f3-d03/keys.test.tsx`, окремо не запускається:

```tsx
test('хеш ключа', () => {
  console.log(hashKey(['books', { page: 2, sort: 'title' }]))
  console.log(hashKey(['books', { sort: 'title', page: 2 }]))
  console.log(hashKey(['books', 2, 'title']))
  console.log(hashKey(['books', 'title', 2]))
  console.log(hashKey(['authors', '1']), hashKey(['authors', 1]))
})
```

```text
["books",{"page":2,"sort":"title"}]
["books",{"page":2,"sort":"title"}]
["books",2,"title"]
["books","title",2]
["authors","1"] ["authors",1]
```

Перші два ключі дали той самий рядок, бо бібліотека впорядковує поля об'єкта перед перетворенням. Наступні два
різні, бо в масиві порядок зберігається. Останній рядок варто запам'ятати. Рядок `"1"` і число `1` дають різні
ключі, а отже, різні записи кешу. `useParams` завжди повертає рядки, тому якщо в одному місці ключ збирається з
`useParams`, а в іншому з числа, вийде два записи на ті самі дані. Завтрашній день саме про таку пастку.

## Гонка відповідей

Лекція «Синхронізація ефектами» розбирала гонку: людина швидко перемикає записи, стара відповідь приходить пізніше за
нову й перезаписує екран. Ефект захищався від цього прапорцем `ignore`. Повторимо той самий сценарій з `useQuery`.
Леся Українка тепер відповідає за 900 мс, а Іван Франко за 200 мс. Тест клацає Лесю, через 100 мс клацає Франка і
записує, що на екрані. Сторінку взято у двох варіантах: справжня `AuthorPage`, яка передає `signal` у запит, і
спрощена сторінка без сигналу:

Файл `spa/src/lab/f3-d03/race.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d03/race.test.tsx --config src/lab/f3-d03/lab.config.ts --disable-console-intercept`:

```tsx
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { test } from 'vitest'
import { useQuery } from '@tanstack/react-query'
import { useParams } from 'react-router'
import { getJson, type Author } from './api'
import { AuthorPage, Layout } from './pages'
import { installFakeApi, log, now, resetClock } from './fake-api'

const shown = () => {
  const main = document.querySelector('main')!
  const items = [...main.querySelectorAll('li')].map((li) => li.textContent).join(', ')
  const rest = items || main.querySelector('p')?.textContent
  return rest ? `${main.querySelector('h1')?.textContent} | ${rest}` : `${main.querySelector('h1')?.textContent}`
}

// Сторінка автора без сигналу скасування.
function AuthorNoSignal() {
  const { authorId } = useParams()
  const author = useQuery({ queryKey: ['authors', authorId], queryFn: () => getJson<Author>(`/api/authors/${authorId}`) })
  return <h1>{author.data ? author.data.name : 'Завантаження автора…'}</h1>
}

for (const [name, Page] of [['із signal', AuthorPage], ['без signal', AuthorNoSignal]] as const)
test(`швидке перемикання авторів, ${name}`, async () => {
  // Леся Українка відповідає повільно, Іван Франко швидко.
  installFakeApi(200, { '/api/authors/1': 900, '/api/authors/1/books': 900 })
  const client = new QueryClient()
  const router = createMemoryRouter(
    [{ path: '/', Component: Layout, children: [{ index: true, Component: () => <p>Головна</p> }, { path: 'authors/:authorId', Component: Page }] }],
    { initialEntries: ['/'] },
  )
  render(<QueryClientProvider client={client}><RouterProvider router={router} /></QueryClientProvider>)
  resetClock()
  fireEvent.click(screen.getByRole('link', { name: 'Леся Українка' }))
  await new Promise((r) => setTimeout(r, 100))
  fireEvent.click(screen.getByRole('link', { name: 'Іван Франко' }))
  for (const t of [250, 450, 1200]) {
    await new Promise((r) => setTimeout(r, Math.max(0, t - now())))
    log.push(`${now()} мс: на екрані: ${shown()}`)
  }
  console.log(name + ':\n' + log.join('\n'))
  console.log('у кеші:', client.getQueryCache().getAll().map((q) => `${q.queryHash} ${q.state.status}`).join(';  '))
})
```

```text
із signal:
60 мс: старт /api/authors/1
60 мс: старт /api/authors/1/books
170 мс: скасовано /api/authors/1
170 мс: старт /api/authors/2
180 мс: скасовано /api/authors/1/books
180 мс: старт /api/authors/2/books
250 мс: на екрані: Завантаження автора… | Завантаження книжок…
380 мс: відповідь /api/authors/2
380 мс: відповідь /api/authors/2/books
450 мс: на екрані: Іван Франко | Захар Беркут
1200 мс: на екрані: Іван Франко | Захар Беркут
у кеші: ["authors","1"] pending;  ["authors","1","books"] pending;  ["authors","2"] success;  ["authors","2","books"] success
без signal:
10 мс: старт /api/authors/1
110 мс: старт /api/authors/2
250 мс: на екрані: Завантаження автора…
320 мс: відповідь /api/authors/2
460 мс: на екрані: Іван Франко
910 мс: відповідь /api/authors/1
1200 мс: на екрані: Іван Франко
у кеші: ["authors","1"] success;  ["authors","2"] success
```

В обох варіантах на екрані жодного разу не з'явилася Леся Українка на сторінці Франка, хоча прапорця `ignore` у коді
немає. Від гонки захищає ключ. Відповідь про Лесю належить запису `['authors', '1']`, а сторінка Франка читає запис
`['authors', '2']`. Хоч би коли прийшла стара відповідь, вона потрапить у свій запис і не торкнеться чужого.

Різниця між варіантами в долі старого запиту. Сторінка `Query Cancellation` документації описує правило: за
замовчуванням бібліотека не скасовує запит, коли компонент пішов, і відповідь лягає в кеш, щоб пригодитися пізніше.
Але якщо функція запиту взяла `signal`, бібліотека вважає, що запит уміє зупинятися, і скасовує його, щойно запис
лишився без жодного компонента, який його читає. У варіанті із сигналом обидва запити Лесі зупинилися на 170-й і
180-й мілісекундах, а записи повернулися до попереднього стану `pending`. У варіанті без сигналу запит Лесі дійшов до кінця
на 910-й мілісекунді, і його відповідь лягла в запис `['authors', '1']` зі станом `success`. Якщо людина зараз
повернеться до Лесі, ім'я з'явиться одразу. Обидві поведінки правильні, і вибір залежить від того, що дорожче:
мережа чи швидке повернення.

## Один запит на кількох читачів

Тепер перевіримо, скільки запитів роблять компоненти, які показують ті самі дані. Ми порівняли п'ять випадків: перелік
з ефектом, перелік з `useQuery` без `<StrictMode>` і з ним, два різні компоненти з ключем `['authors']` і перелік,
функція запиту якого не бере сигналу. Другий компонент, `AuthorsCount`, показує лише кількість авторів:

Файл `spa/src/lab/f3-d03/dedup.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d03/dedup.test.tsx --config src/lab/f3-d03/lab.config.ts --disable-console-intercept`:

```tsx
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { StrictMode, useEffect, useState, type ReactNode } from 'react'
import { test } from 'vitest'
import { getJson, type Author } from './api'
import { installFakeApi, log, resetClock } from './fake-api'

// Перелік авторів, завантажений в ефекті, як у фазі 1.
function AuthorsEffect() {
  const [authors, setAuthors] = useState<Author[] | null>(null)
  useEffect(() => {
    let ignore = false
    getJson<Author[]>('/api/authors').then((a) => {
      if (!ignore) setAuthors(a)
    })
    return () => {
      ignore = true
    }
  }, [])
  return authors ? <ul>{authors.map((a) => <li key={a.id}>{a.name}</li>)}</ul> : <p>Завантаження…</p>
}

// Той самий перелік через useQuery.
function AuthorsQuery() {
  const { data } = useQuery({
    queryKey: ['authors'],
    queryFn: ({ signal }) => getJson<Author[]>('/api/authors', signal),
  })
  return data ? <ul>{data.map((a) => <li key={a.id}>{a.name}</li>)}</ul> : <p>Завантаження…</p>
}

// Той самий перелік, але queryFn не бере сигналу скасування.
function AuthorsQueryNoSignal() {
  const { data } = useQuery({
    queryKey: ['authors'],
    queryFn: () => getJson<Author[]>('/api/authors'),
  })
  return data ? <ul>{data.map((a) => <li key={a.id}>{a.name}</li>)}</ul> : <p>Завантаження…</p>
}

// Лічильник авторів у шапці: інший компонент, той самий ключ.
function AuthorsCount() {
  const { data } = useQuery({
    queryKey: ['authors'],
    queryFn: ({ signal }) => getJson<Author[]>('/api/authors', signal),
  })
  return <p>Авторів: {data?.length ?? '…'}</p>
}

async function count(name: string, ui: ReactNode, strict = false) {
  installFakeApi(100)
  resetClock()
  const app = <QueryClientProvider client={new QueryClient()}>{ui}</QueryClientProvider>
  // StrictMode стоїть у корені, як у main.tsx: лише там React 19.3 повторює ефекти в розробці.
  render(strict ? <StrictMode>{app}</StrictMode> : app)
  await screen.findAllByText('Іван Франко')
  await new Promise((r) => setTimeout(r, 300)) // чекаємо, чи не прийде ще запит
  console.log(`${name}: запитів ${log.filter((l) => l.includes('старт')).length}\n  ${log.join('\n  ')}`)
}

test('ефект, без StrictMode', () => count('ефект, без StrictMode', <AuthorsEffect />))
test('ефект, зі StrictMode', () => count('ефект, зі StrictMode', <AuthorsEffect />, true))
test('useQuery, без StrictMode', () => count('useQuery, без StrictMode', <AuthorsQuery />))
test('useQuery, зі StrictMode', () => count('useQuery, зі StrictMode', <AuthorsQuery />, true))
test('два компоненти', () =>
  count('два компоненти з ключем [authors], зі StrictMode', <><AuthorsCount /><AuthorsQuery /></>, true))
test('useQuery без сигналу, зі StrictMode', () =>
  count('useQuery без signal, зі StrictMode', <AuthorsQueryNoSignal />, true))
test('два компоненти без StrictMode', () =>
  count('два компоненти з ключем [authors], без StrictMode', <><AuthorsCount /><AuthorsQuery /></>))
```

`AuthorsEffect` є переліком з ефектом із частини 1, `AuthorsQuery` є переліком з `useQuery` і сигналом, а
`AuthorsQueryNoSignal` відрізняється від нього лише тим, що його функція запиту записана як
`() => getJson<Author[]>('/api/authors')`. Vitest запускає тести в порядку, у якому вони стоять у файлі. Ось вивід:

```text
ефект, без StrictMode: запитів 1
  10 мс: старт /api/authors
  110 мс: відповідь /api/authors
ефект, зі StrictMode: запитів 2
  0 мс: старт /api/authors
  0 мс: старт /api/authors
  100 мс: відповідь /api/authors
  100 мс: відповідь /api/authors
useQuery, без StrictMode: запитів 1
  0 мс: старт /api/authors
  100 мс: відповідь /api/authors
useQuery, зі StrictMode: запитів 2
  0 мс: старт /api/authors
  0 мс: скасовано /api/authors
  0 мс: старт /api/authors
  100 мс: відповідь /api/authors
два компоненти з ключем [authors], зі StrictMode: запитів 2
  0 мс: старт /api/authors
  0 мс: скасовано /api/authors
  0 мс: старт /api/authors
  100 мс: відповідь /api/authors
useQuery без signal, зі StrictMode: запитів 1
  0 мс: старт /api/authors
  100 мс: відповідь /api/authors
два компоненти з ключем [authors], без StrictMode: запитів 1
  0 мс: старт /api/authors
  100 мс: відповідь /api/authors
```

Пройдімо результати по черзі.

**Два компоненти з одним ключем роблять один запит.** Бібліотека зберігає не лише дані, а й запит, який зараз іде.
Коли другий компонент просить той самий ключ, вона бачить, що запит уже в дорозі, і просто чекає на нього разом з
першим. Сторінка `Overview` називає це поєднанням однакових запитів в один (deduping). З ефектами кожен компонент
зробив би власний запит.

**`<StrictMode>` і ефект: дві відповіді.** Лекція «Синхронізація ефектами», розділ «Навіщо `<StrictMode>` запускає
ефект двічі», пояснила, що в режимі розробки React монтує компонент, одразу прибирає його й монтує знову. Ефект без
скасування зробив два повні запити й отримав дві відповіді. Тест кладе `<StrictMode>` у корінь дерева, як у вашому
`main.tsx`, бо довідник `<StrictMode>` у примітці до розділу «Enabling Strict Mode for a part of the app» каже: якщо
`<StrictMode>` стоїть не в корені, React не повторює ефектів під час першого монтування. Ми спершу поставили його
всередину провайдера й отримали один запит для ефекту, а в корені отримали два.

**`<StrictMode>` і `useQuery` із сигналом: старт, скасування, старт.** Під час першого монтування компонент підписався
на запис, і запит пішов. Потім React прибрав компонент, і запис на мить лишився без жодного читача. Функція запиту
бере `signal`, тому бібліотека, як описано в розділі про гонку, скасувала запит. Друге монтування знайшло запис без
даних і почало запит знову. Відповідь прийшла одна, тому сервер майже не відчув різниці, але у вкладці Network режиму
розробки ви побачите два рядки `authors`, і один із них скасований. Ми перевірили це в Chrome на сервері розробки
Vite, тобто з останньою командою зі вступу до лекції, яка запускає `npx vite` на порту 4420:

Файл `spa/src/lab/f3-d03/dev.mjs`, запуск з теки `spa`: `node src/lab/f3-d03/dev.mjs`:

```js
// Режим розробки: запити першого відкриття зі StrictMode.
// Запуск з теки spa: node src/lab/f3-d03/dev.mjs; сервер розробки має працювати на порту 4420.
import { openPage } from './cdp.mjs'

const page = await openPage()
await page.send('Network.setCacheDisabled', { cacheDisabled: true })
const t0 = Date.now()
const sec = () => ((Date.now() - t0) / 1000).toFixed(2).padStart(6)
const reqs = new Map()
const events = []
page.on((m) => {
  if (m.method === 'Network.requestWillBeSent' && m.params.request.url.includes('/api/')) {
    reqs.set(m.params.requestId, new URL(m.params.request.url).pathname)
    events.push(`${sec()} с  запит   ${reqs.get(m.params.requestId)}`)
  }
  if (m.method === 'Network.loadingFinished' && reqs.has(m.params.requestId))
    events.push(`${sec()} с  відповідь ${reqs.get(m.params.requestId)}`)
  if (m.method === 'Network.loadingFailed' && reqs.has(m.params.requestId))
    events.push(`${sec()} с  скасовано ${reqs.get(m.params.requestId)} (${m.params.errorText})`)
})
await page.send('Page.navigate', { url: 'http://localhost:4420/' })
await page.evaluate(`(async () => { while (!document.querySelector('ul.authors li')) await new Promise((r) => setTimeout(r, 5)) })()`)
events.push(`${sec()} с  перелік на екрані`)
await page.sleep(1500)
console.log('режим розробки, перше відкриття:')
console.log(events.map((e) => '  ' + e).join('\n'))
await page.close()
```

```text
$ node src/lab/f3-d03/dev.mjs
режим розробки, перше відкриття:
    0.19 с  запит   /api/authors
    0.19 с  запит   /api/authors
    0.19 с  скасовано /api/authors (net::ERR_ABORTED)
    0.69 с  відповідь /api/authors
    0.70 с  перелік на екрані
```

У самій вкладці Network такий рядок має статус `(canceled)`. Вкладки ми не бачили, бо браузер працював без вікна, а
вивели це з подій протоколу, які браузер надсилає і їй. У продакшн-збірці `<StrictMode>` нічого не повторює, тому там
запит один: це видно в замірах браузера в частині 3, розділ «Що показав справжній браузер».

**`<StrictMode>` і `useQuery` без сигналу: один запит.** Без сигналу бібліотека не скасовує запиту, коли компонент
пішов. Друге монтування застало запит у дорозі й приєдналося до нього. Отже, рядок `(canceled)` у режимі розробки не
означає помилки: він лише показує, що функція запиту вміє скасовуватися.

## Що винести з частини 2

- Ключ однозначно описує дані: кожна змінна, від якої залежить функція запиту, має стояти в ключі.
- Ключ, у якому бракує змінної, лишає на екрані чужі дані й не робить жодного запиту.
- Порядок полів в об'єкті ключа неважливий, порядок елементів масиву важливий, а рядок `"1"` і число `1` дають різні
  записи.
- Від гонки захищає ключ: стара відповідь лягає у свій запис. Функцію запиту з `signal` бібліотека скасовує, коли
  запис лишився без читачів.
- Компоненти з тим самим ключем чекають на один запит.
- У `<StrictMode>` режиму розробки `useQuery` із сигналом дає скасований і новий запит, а це не помилка.

## Зупинка після частини 2: перевірте себе

**1. Функція запиту бере номер автора з адреси, а ключ дорівнює `['books']`. Що станеться при переході до іншого
автора?**

<details><summary>Відповідь</summary>

Запиту не буде, і на сторінці лишаться книжки попереднього автора, бо ключ не змінився, і бібліотека бере той самий
запис кешу.

</details>

**2. Чому відповідь про Лесю, яка прийшла пізніше, не з'явилася на сторінці Франка?**

<details><summary>Відповідь</summary>

Вона лягла в запис `['authors', '1']`, а сторінка Франка читає `['authors', '2']`, тому чужого запису не торкнулася.

</details>

**3. Два компоненти одночасно просять ключ `['authors']`. Скільки запитів піде?**

<details><summary>Відповідь</summary>

Один. Бібліотека бачить, що запит уже в дорозі, і другий компонент чекає на нього разом із першим.

</details>

## Частина 3 з 4. Свіжість, фокус, кеш і повтори

Друга частина показала, як ключ знаходить запис у кеші. Ця частина відповідає, коли бібліотека йде на сервер знову,
хоча дані в кеші вже є. Знадобиться думка з першої частини: дані можна показувати, поки у фоні йде запит.

## Свіжі й застарілі дані: `staleTime`

У частині 2, у розділі «Кожен автор у своєму записі», повернення до Лесі показало дані одразу, але запит однаково
пішов. Сторінка `Important Defaults` пояснює чому. Її перше правило каже, що за замовчуванням бібліотека вважає
збережені дані **застарілими** (stale) одразу після того, як вони прийшли. Застарілі дані бібліотека показує, але при
нагоді перевіряє на сервері.

Налаштування `staleTime` змінює це правило. Воно задає, скільки мілісекунд після отримання дані вважаються **свіжими**
(fresh). Поки дані свіжі, бібліотека бере їх із кешу й не робить жодного запиту. Коли `staleTime` минув, дані стають
застарілими. За замовчуванням `staleTime` дорівнює 0. Сторінка називає ще два особливі значення: `Infinity` означає
«не перезапитувати, доки запис не позначать застарілим вручну», а `'static'` означає «не перезапитувати ніколи». Як
позначати записи вручну, ви навчитеся завтра й у день 5 цієї фази, у темі про мутації. Таке позначення називають
**інвалідацією**.

Те саме правило перелічує, коли саме бібліотека перезапитує застарілі дані у фоні:

1. коли монтується новий екземпляр запиту, тобто новий компонент з `useQuery` для цього ключа;
2. коли вікно знову отримує фокус, тобто людина повертається на вкладку;
3. коли мережа відновилася після обриву.

Кожну з цих подій можна вимкнути окремим налаштуванням: `refetchOnMount`, `refetchOnWindowFocus` і
`refetchOnReconnect`. Сторінка радить замість цього насамперед збільшувати `staleTime`. Ще одне налаштування,
`refetchInterval`, перезапитує дані за таймером незалежно від свіжості, а сьогодні воно нам не потрібне.

### Повернення на екран є новим монтуванням

Перша подія потребує пояснення. Коли людина переходить із головної на сторінку автора, маршрутизатор перестає
рендерити `AuthorsList`, і React прибирає цей компонент. Разом із ним зникає його **спостерігач**, тобто внутрішній
об'єкт бібліотеки, який `useQuery` створює, щоб стежити за записом кешу й повідомляти компонент про зміни. Запис
`['authors']` при цьому лишається в кеші, але без жодного спостерігача. Коли людина повертається, React створює новий
екземпляр `AuthorsList`, а його `useQuery` створює нового спостерігача. Для бібліотеки це і є «монтується новий
екземпляр запиту». Спостерігач дивиться на запис: дані є, тому `status` одразу дорівнює `success`, а якщо дані
застарілі, він ще й запускає фоновий запит.

Ми перевірили це в jsdom із двома значеннями `staleTime`. Тест відкриває головну, переходить на сторінку «Про
бібліотеку» й повертається. Перше повернення стається через 10 секунд після завантаження переліку, друге через 31
секунду. Щоб тест не чекав пів хвилини, ми пересуваємо годинник функцією Vitest `vi.setSystemTime`. Без фальшивих
таймерів вона підміняє лише `Date`, як каже документація Vitest. Цього досить, бо бібліотека рахує свіжість за
`Date.now()`: вона запам'ятовує момент, коли прийшли дані, і порівнює його з поточним.

Файл `spa/src/lab/f3-d03/return.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d03/return.test.tsx --config src/lab/f3-d03/lab.config.ts --disable-console-intercept`:

```tsx
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query'
import { fireEvent, render, screen } from '@testing-library/react'
import { createMemoryRouter, NavLink, Outlet, RouterProvider } from 'react-router'
import { afterEach, test, vi } from 'vitest'
import { getJson, type Author } from './api'
import { installFakeApi, log, now, resetClock } from './fake-api'

// Перелік авторів із заданим staleTime; кожен рендер іде в журнал.
function makeList(staleTime: number) {
  return function AuthorsList() {
    const q = useQuery({
      queryKey: ['authors'],
      queryFn: ({ signal }) => getJson<Author[]>('/api/authors', signal),
      staleTime,
    })
    log.push(`${now()} мс: рендер переліку, data ${q.data ? 'є' : 'немає'}, isFetching ${q.isFetching}`)
    if (q.isPending) return <p>Завантаження авторів…</p>
    return <ul className="authors">{q.data?.map((a) => <li key={a.id}>{a.name}</li>)}</ul>
  }
}

function Layout() {
  return (
    <>
      <NavLink to="/">Головна</NavLink> <NavLink to="/about">Про бібліотеку</NavLink>
      <main><Outlet /></main>
    </>
  )
}

const T0 = new Date('2026-12-01T10:00:00').getTime()
afterEach(() => {
  vi.useRealTimers()
})

for (const staleTime of [0, 30_000]) {
  test(`staleTime ${staleTime}`, async () => {
    installFakeApi(500)
    vi.setSystemTime(T0) // годинник Date стоїть на 10:00:00
    const router = createMemoryRouter(
      [{ path: '/', Component: Layout, children: [
        { index: true, Component: makeList(staleTime) },
        { path: 'about', Component: () => <p>Про бібліотеку</p> },
      ] }],
      { initialEntries: ['/'] },
    )
    render(<QueryClientProvider client={new QueryClient()}><RouterProvider router={router} /></QueryClientProvider>)
    await screen.findByText('Іван Франко', {}, { timeout: 2000 })
    const out = [`staleTime ${staleTime}:`]
    for (const after of [10, 31]) {
      fireEvent.click(screen.getByRole('link', { name: 'Про бібліотеку' }))
      await screen.findByText('Про бібліотеку', { selector: 'p' })
      vi.setSystemTime(T0 + after * 1000) // пересуваємо годинник Date вперед
      resetClock()
      fireEvent.click(screen.getByRole('link', { name: 'Головна' }))
      await screen.findByText('Іван Франко')
      log.push(`${now()} мс: автори на екрані`)
      await new Promise((r) => setTimeout(r, 700)) // чекаємо, чи піде фоновий запит
      out.push(`  повернення через ${after} с після завантаження:`, ...log.map((l) => '    ' + l))
    }
    console.log(out.join('\n'))
  })
}
```

```text
staleTime 0:
  повернення через 10 с після завантаження:
    10 мс: рендер переліку, data є, isFetching true
    10 мс: старт /api/authors
    10 мс: автори на екрані
    510 мс: відповідь /api/authors
    510 мс: рендер переліку, data є, isFetching false
  повернення через 31 с після завантаження:
    0 мс: рендер переліку, data є, isFetching true
    10 мс: старт /api/authors
    10 мс: автори на екрані
    510 мс: відповідь /api/authors
    510 мс: рендер переліку, data є, isFetching false
staleTime 30000:
  повернення через 10 с після завантаження:
    0 мс: рендер переліку, data є, isFetching false
    10 мс: автори на екрані
  повернення через 31 с після завантаження:
    0 мс: рендер переліку, data є, isFetching true
    0 мс: старт /api/authors
    10 мс: автори на екрані
    510 мс: відповідь /api/authors
    510 мс: рендер переліку, data є, isFetching false
```

В усіх чотирьох поверненнях перший рендер переліку вже мав дані, і автори з'явилися на екрані на 10-й мілісекунді.
Отже, кеш прибрав очікування в будь-якому разі. Різниця лише в запитах:

| `staleTime` | Повернення через 10 с | Повернення через 31 с |
|-------------|-----------------------|-----------------------|
| 0 | дані з кешу одразу й один фоновий запит | дані з кешу одразу й один фоновий запит |
| 30 000 мс | дані з кешу одразу, запитів немає | дані з кешу одразу й один фоновий запит |

Зверніть увагу, від якого моменту рахуються 30 секунд. Не від моменту, коли людина пішла з екрана, і не від останнього
показу, а від моменту, коли прийшли дані. Ці дані прийшли о 10:00:00, тому о 10:00:31 вони вже застарілі, хоча людина
бачила їх 21 секунду тому: вона пішла з екрана о 10:00:10.

### Що показав справжній браузер

Тепер той самий маршрут у Chrome на продакшн-збірці, з уповільненням Slow 4G і вимкненими збереженими копіями файлів,
як у замірі переліку з ефектом у частині 1. Людина відкриває головну, за 3 секунди до повернення переходить на
сторінку Лесі Українки й повертається на головну через 10 і через 35 секунд після першого завантаження переліку. Час
тут справжній, без пересування годинника: скрипт чекає ці секунди. Ось фрагмент скрипта, який клацає «Головна» і чекає
на перелік:

Частина файла `spa/src/lab/f3-d03/back.mjs`, окремо не запускається:

```js
  events.push(`${sec()} с  клацання «Головна» (${after} с після першого завантаження)`)
  const start = await page.evaluate(`(async () => { const t = performance.now();
    [...document.querySelectorAll('a')].find((a) => a.textContent === 'Головна').click();
    while (!document.querySelector('ul.authors li')) await new Promise((r) => setTimeout(r, 5));
    return Math.round(performance.now() - t) })()`)
  events.push(`${sec()} с  перелік на екрані через ${start} мс після клацання`)
  await page.sleep(100)
  events.push(`${sec()} с  на екрані: «${await text()}»`)
```

Скрипт перевіряє наявність переліку кожні 5 мс, тому точність числа приблизно 5 мс. Запити скрипт бере з подій
протоколу `Network.requestWillBeSent` і `Network.loadingFinished`, тобто з тих самих подій, з яких Chrome будує рядки
вкладки Network. Ось повний вивід для `staleTime` 30 секунд:

```text
$ node src/lab/f3-d03/back.mjs query30 4411 slow
query30, Slow 4G, продакшн-збірка:
    1.79 с  запит   /api/authors
    2.37 с  відповідь /api/authors
    2.37 с  перелік авторів уперше на екрані
    9.38 с  запит   /api/authors/1
    9.38 с  запит   /api/authors/1/books
    9.95 с  відповідь /api/authors/1
    9.96 с  відповідь /api/authors/1/books
    9.96 с  на сторінці автора
   12.38 с  клацання «Головна» (10 с після першого завантаження)
   12.38 с  перелік на екрані через 7 мс після клацання
   12.49 с  на екрані: «Автори бібліотеки Леся Українка Іван Франко»
   13.89 с  на екрані: «Автори бібліотеки Леся Українка Іван Франко»
   34.38 с  запит   /api/authors/1
   34.38 с  запит   /api/authors/1/books
   34.38 с  на сторінці автора
   34.95 с  відповідь /api/authors/1
   34.96 с  відповідь /api/authors/1/books
   37.38 с  клацання «Головна» (35 с після першого завантаження)
   37.38 с  запит   /api/authors
   37.38 с  перелік на екрані через 6 мс після клацання
   37.48 с  на екрані: «Автори бібліотеки оновлюю… Леся Українка Іван Франко»
   37.95 с  відповідь /api/authors
   38.88 с  на екрані: «Автори бібліотеки Леся Українка Іван Франко»
```

Повернення через 10 секунд не зробило жодного запиту до `/api/authors`, і перелік з'явився за 7 мс. Повернення через
35 секунд зробило рівно один запит, але перелік однаково з'явився за 6 мс, а поруч із заголовком пів секунди стояв
напис «оновлюю…», поки йшов фоновий запит. Сторінка автора, у якої `staleTime` не задано, поводиться як варіант із
нулем: під час другого візиту на 34,38 секунді вона показала збережені дані одразу й паралельно зробила два фонові
запити.

Ми повторили той самий маршрут ще з двома збірками: з `staleTime: 0` для переліку (`node src/lab/f3-d03/back.mjs
query0 4412 slow`) і з переліком в ефекті. Ось усе разом. Кожне число отримано на продакшн-збірці в `chrome-headless-shell` 158 з уповільненням Slow 4G:

| Перелік авторів | Повернення через 10 с | Повернення через 35 с |
|-----------------|-----------------------|-----------------------|
| в ефекті | 1 запит, перелік через 580 мс | 1 запит, перелік через 575 мс |
| `useQuery`, `staleTime: 0` | 1 фоновий запит, перелік через 7 мс | 1 фоновий запит, перелік через 6 мс |
| `useQuery`, `staleTime: 30_000` | 0 запитів, перелік через 7 мс | 1 фоновий запит, перелік через 6 мс |

Таблиця розділяє дві різні вигоди. Кеш зберігає людині час: перелік з'являється за кілька мілісекунд замість пів
секунди, навіть зі `staleTime` 0. А `staleTime` зберігає запити: свіжі дані не турбують сервер. Скільки секунд дані
можна вважати свіжими, вирішуєте ви, дивлячись на те, як часто вони змінюються. Перелік авторів бібліотеки
змінюється рідко, тому 30 секунд для нього обережне число.

У вкладці Network ви побачите те саме: при поверненні в межах 30 секунд жодного нового рядка `authors`, після 30
секунд один. Самої вкладки ми не бачили, а вивели це з подій протоколу.

## Повернення на вкладку: `refetchOnWindowFocus`

Друга подія з `Important Defaults` стається, коли людина перемикається на іншу вкладку браузера чи на іншу програму, а
потім повертається. Браузер повідомляє сторінку про це подією `visibilitychange` на документі: поле
`document.visibilityState` стає `hidden`, коли сторінку не видно, і `visible`, коли її знову видно. Сторінка
`Window Focus Refetching` документації показує, що бібліотека слухає саме цю подію. Слухає вона її на об'єкті
`window`: подія стається на документі, а потім спливає до вікна. Коли сторінка знову стає видимою, бібліотека
перезапитує всі застарілі запити, у яких є спостерігачі. Свіжих вона не чіпає. Налаштування
`refetchOnWindowFocus: false` вимикає цю поведінку для одного запиту чи для всіх.

Без вікна вкладку не перемкнеш: у Chrome, запущеному без вікна, усі сторінки вважаються видимими, і перемикання між
ними нічого не змінило, ми це перевірили. Тому скрипт `tab.mjs` попросив Chrome через протокол сховати сторінку й
показати знову. Команда `Page.setWebLifecycleState` зі станом `frozen` робить сторінку схованою, а команда
`Emulation.setFocusEmulationEnabled` повертає її у видимий стан. Події `visibilitychange` при цьому подає сам браузер,
а не наш код:

Файл `spa/src/lab/f3-d03/tab.mjs`, запуск з теки `spa`: `node src/lab/f3-d03/tab.mjs query30 4411`:

```js
// Повернення на вкладку: Chrome ховає сторінку й показує знову, а ми рахуємо запити до API.
// Запуск з теки spa: node src/lab/f3-d03/tab.mjs ВАРІАНТ ПОРТ
import { openPage } from './cdp.mjs'

const [variant, port] = process.argv.slice(2)
const page = await openPage()
await page.send('Network.setCacheDisabled', { cacheDisabled: true })
const t0 = Date.now()
const sec = () => ((Date.now() - t0) / 1000).toFixed(2).padStart(6)
const reqs = new Map()
const events = []
page.on((m) => {
  if (m.method === 'Network.requestWillBeSent' && m.params.request.url.includes('/api/')) {
    reqs.set(m.params.requestId, new URL(m.params.request.url).pathname)
    events.push(`${sec()} с  запит   ${reqs.get(m.params.requestId)}`)
  }
  if (m.method === 'Network.loadingFinished' && reqs.has(m.params.requestId))
    events.push(`${sec()} с  відповідь ${reqs.get(m.params.requestId)}`)
})
await page.send('Page.navigate', { url: `http://localhost:${port}/` })
await page.evaluate(`(async () => { while (!document.querySelector('ul.authors li')) await new Promise((r) => setTimeout(r, 5)) })()`)
events.push(`${sec()} с  перелік на екрані`)
await page.evaluate(`document.addEventListener('visibilitychange', () => console.log(document.visibilityState))`)
page.on((m) => {
  if (m.method === 'Runtime.consoleAPICalled') events.push(`${sec()} с  подія visibilitychange: ${m.params.args[0].value}`)
})
const loadedAt = Date.now()
for (const back of [5, 35]) {
  await page.sleep(loadedAt + (back - 2) * 1000 - Date.now())
  // Людина перемкнулася на іншу вкладку: Chrome ховає сторінку.
  await page.send('Emulation.setFocusEmulationEnabled', { enabled: false })
  await page.send('Page.setWebLifecycleState', { state: 'frozen' })
  await page.send('Page.setWebLifecycleState', { state: 'active' })
  await page.sleep(loadedAt + back * 1000 - Date.now())
  // Людина повернулася: Chrome знову показує сторінку.
  events.push(`${sec()} с  повертаємося на вкладку (${back} с після завантаження)`)
  await page.send('Emulation.setFocusEmulationEnabled', { enabled: true })
  await page.sleep(1200)
}
console.log(`${variant}, без уповільнення, продакшн-збірка:`)
console.log(events.map((e) => '  ' + e).join('\n'))
await page.close()
```

Скрипт відкриває головну й просить сторінку саму повідомляти в консоль про кожну подію `visibilitychange`, а
обробник подій протоколу переписує ці повідомлення в журнал. Потім двічі ховає сторінку за 2 секунди до повернення й
показує знову через 5 і через 35 секунд після завантаження переліку.

Ось вивід для двох збірок, без уповільнення мережі. Людина лишається на головній, ховає вкладку за 2 секунди до
повернення й повертається через 5 і через 35 секунд після завантаження переліку:

```text
$ node src/lab/f3-d03/tab.mjs query30 4411
query30, без уповільнення, продакшн-збірка:
    0.09 с  запит   /api/authors
    0.59 с  відповідь /api/authors
    0.59 с  перелік на екрані
    3.60 с  подія visibilitychange: hidden
    5.60 с  повертаємося на вкладку (5 с після завантаження)
    5.60 с  подія visibilitychange: visible
   33.60 с  подія visibilitychange: hidden
   35.59 с  повертаємося на вкладку (35 с після завантаження)
   35.60 с  подія visibilitychange: visible
   35.60 с  запит   /api/authors
   36.10 с  відповідь /api/authors

$ node src/lab/f3-d03/tab.mjs query0 4412
query0, без уповільнення, продакшн-збірка:
    0.08 с  запит   /api/authors
    0.58 с  відповідь /api/authors
    0.58 с  перелік на екрані
    3.59 с  подія visibilitychange: hidden
    5.59 с  повертаємося на вкладку (5 с після завантаження)
    5.59 с  подія visibilitychange: visible
    5.59 с  запит   /api/authors
    6.09 с  відповідь /api/authors
   33.59 с  подія visibilitychange: hidden
   35.59 с  повертаємося на вкладку (35 с після завантаження)
   35.59 с  подія visibilitychange: visible
   35.59 с  запит   /api/authors
   36.09 с  відповідь /api/authors
```

Зі `staleTime: 0` кожне повернення на вкладку дало запит. З 30 секундами повернення через 5 секунд не дало нічого, а
через 35 секунд дало один запит. Правило те саме, що й для повернення на екран: фоновий запит іде лише для застарілих
даних.

Різниця між двома подіями в тому, хто їх викликає. Повернення на екран є новим монтуванням компонента: його викликає
маршрутизатор, коли людина переходить сторінками вашого застосунку. Повернення на вкладку є подією
`visibilitychange`: його викликає браузер, коли людина повертається з іншої вкладки чи програми, а компонент увесь цей
час лишався на екрані.

Сторінка `Window Focus Refetching` має розділ `Troubleshooting` про пастку для розробника. В інструментах розробника
Chrome, на панелі Rendering, є прапорець «Emulate a focused page». Коли він увімкнений, сторінка завжди вважається
видимою, події `visibilitychange` не приходять, і повернення на вкладку нічого не перезапитує. Це та сама функція
протоколу `Emulation.setFocusEmulationEnabled`, якою скрипт повертав сторінку у видимий стан.

У jsdom подію можна подати вручну, і це зручно для тестів. Пастка дня в частині 4 використовує саме такий спосіб.

## Неактивні дані: `gcTime`

Коли в запису кешу не лишилося жодного спостерігача, `Important Defaults` називає його **неактивним** (inactive).
Неактивний запис не зникає одразу: він лежить у кеші на випадок, якщо знадобиться знову. Скільки він лежить, задає
налаштування `gcTime`, за замовчуванням 5 хвилин. Коли час минув, бібліотека видаляє запис і звільняє пам'ять. Ця
дія називається збиранням сміття (garbage collection), звідси й скорочення в назві налаштування.

Тест скорочує `gcTime` до 1 секунди, щоб не чекати 5 хвилин. Він відкриває перелік, прибирає компонент і монтує його
знову: перший раз через пів секунди, другий раз через півтори:

Файл `spa/src/lab/f3-d03/gc.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d03/gc.test.tsx --config src/lab/f3-d03/lab.config.ts --disable-console-intercept`:

```tsx
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { test } from 'vitest'
import { getJson, type Author } from './api'
import { installFakeApi, log, now, resetClock } from './fake-api'

// gcTime скорочено до 1 с, щоб тест не чекав 5 хвилин.
function Authors() {
  const q = useQuery({
    queryKey: ['authors'],
    queryFn: ({ signal }) => getJson<Author[]>('/api/authors', signal),
    gcTime: 1000,
  })
  log.push(`${now()} мс: рендер status=${q.status} isFetching=${q.isFetching}`)
  return <p>{q.data ? q.data.map((a) => a.name).join(', ') : 'Завантаження авторів…'}</p>
}

test('gcTime', async () => {
  installFakeApi(300)
  const client = new QueryClient()
  const ui = <QueryClientProvider client={client}><Authors /></QueryClientProvider>
  let view = render(ui)
  await screen.findByText(/Леся/)
  for (const pause of [500, 1500]) {
    view.unmount() // людина пішла з екрана: спостерігачів немає, запис став неактивним
    await new Promise((r) => setTimeout(r, pause))
    resetClock()
    log.push(`після паузи ${pause} мс записів у кеші: ${client.getQueryCache().getAll().length}`)
    view = render(ui)
    await screen.findByText(/Леся/)
    await new Promise((r) => setTimeout(r, 400))
    console.log(log.join('\n'))
  }
})
```

```text
після паузи 500 мс записів у кеші: 1
0 мс: рендер status=success isFetching=true
0 мс: старт /api/authors
300 мс: відповідь /api/authors
300 мс: рендер status=success isFetching=false
після паузи 1500 мс записів у кеші: 0
0 мс: рендер status=pending isFetching=true
0 мс: старт /api/authors
300 мс: відповідь /api/authors
300 мс: рендер status=success isFetching=false
```

Після пів секунди запис ще був у кеші, тому компонент одразу отримав `success` і дані, а запит пішов фоном. Після
півтори секунди запису вже не було, і компонент почав із `pending`, тобто людина знову дивилася на «Завантаження
авторів…».

`staleTime` і `gcTime` легко сплутати, тому порівняємо їх прямо. `staleTime` каже, чи йти на сервер: свіжі дані не
перезапитуються. `gcTime` каже, чи є що показати: поки запис у кеші, людина бачить дані одразу, навіть застарілі.
Обидва числа працюють незалежно. Зі `staleTime` 30 секунд і `gcTime` 5 хвилин дані протягом перших 30 секунд
показуються без запитів, а потім до 5 хвилин після того, як їх перестали показувати, показуються одразу з фоновим
запитом.

## Повтори після помилки

Ще одне правило `Important Defaults`: запит, який закінчився помилкою, бібліотека мовчки повторює 3 рази із
затримкою, яка щоразу подвоюється, і лише потім показує помилку. Сторінка `Query Retries` уточнює, що затримка
починається з 1000 мс і не перевищує 30 секунд. Тест просить автора 9, а підмінений сервер щоразу відповідає
статусом 500:

Файл `spa/src/lab/f3-d03/retry.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d03/retry.test.tsx --config src/lab/f3-d03/lab.config.ts --disable-console-intercept`:

```tsx
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { test } from 'vitest'
import { getJson, type Author } from './api'
import { installFakeApi, log, now, resetClock, server } from './fake-api'

function Author9() {
  const q = useQuery({
    queryKey: ['authors', '9'],
    queryFn: ({ signal }) => getJson<Author>('/api/authors/9', signal),
  })
  log.push(`${now()} мс: рендер status=${q.status} failureCount=${q.failureCount}`)
  if (q.isPending) return <p>Завантаження…</p>
  if (q.isError) return <p role="alert">Помилка: {q.error.message}</p>
  return <h1>{q.data.name}</h1>
}

test('повтори за замовчуванням', async () => {
  installFakeApi(100)
  server.failing.add('/api/authors/9') // сервер щоразу відповідає 500
  resetClock()
  render(<QueryClientProvider client={new QueryClient()}><Author9 /></QueryClientProvider>)
  await screen.findByRole('alert', {}, { timeout: 12_000 })
  console.log(log.join('\n'))
  console.log('на екрані:', screen.getByRole('alert').textContent)
}, 15_000)
```

```text
10 мс: рендер status=pending failureCount=0
20 мс: старт /api/authors/9
120 мс: відповідь /api/authors/9
130 мс: рендер status=pending failureCount=1
1120 мс: старт /api/authors/9
1220 мс: відповідь /api/authors/9
1230 мс: рендер status=pending failureCount=2
3230 мс: старт /api/authors/9
3330 мс: відповідь /api/authors/9
3330 мс: рендер status=pending failureCount=3
7330 мс: старт /api/authors/9
7430 мс: відповідь /api/authors/9
7430 мс: рендер status=error failureCount=4
на екрані: Помилка: /api/authors/9: 500
```

Чотири спроби: перша й три повтори. Між ними 1, 2 і 4 секунди, тому помилку людина побачила лише на 7,4 секунді. Весь
цей час `status` лишався `pending`, а поле `failureCount` рахувало невдалі спроби. Повтори добре допомагають, коли
сервер на мить перевантажений чи мережа на мить зникла. Але якщо сервер чесно каже, що запису немає, сім секунд
очікування зайві. Налаштування `retry` дозволяє змінити кількість повторів або вирішувати за помилкою, чи
повторювати. Сьогоднішня практика цього не вимагає.

Без того, що `getJson` кидає помилку для статусу 500, повторів не було б зовсім: `fetch` вважав би відповідь 500
успішною, функція запиту повернула б тіло з полем `error`, і бібліотека поклала б його в `data`. Тому функція запиту
завжди мусить перевіряти `res.ok`. Приклад на сторінці `Overview` у документації версії 5.108.4 отримав саме таку
перевірку, а в 5.103.3 її ще не було.

## Що винести з частини 3

- За замовчуванням дані застарівають одразу, а `staleTime` задає, скільки мілісекунд вони свіжі й не перезапитуються.
- Застарілі дані бібліотека перезапитує у фоні при новому монтуванні, поверненні на вкладку й відновленні мережі.
- `staleTime` рахується від моменту, коли прийшли дані, а не від моменту, коли людина пішла з екрана.
- Кеш зберігає людині час, а `staleTime` зберігає запити.
- Неактивний запис лежить у кеші `gcTime`, за замовчуванням 5 хвилин, і поки він є, людина бачить дані одразу.
- Невдалий запит бібліотека повторює тричі з подвоєнням затримки, тому помилку людина бачить через кілька секунд.

## Зупинка після частини 3: перевірте себе

**1. Зі `staleTime: 30_000` людина повернулася на головну через 10 секунд. Чи піде запит?**

<details><summary>Відповідь</summary>

Ні. Дані ще свіжі, тому бібліотека бере їх із кешу без запиту, і перелік з'являється за кілька мілісекунд.

</details>

**2. Чим `staleTime` відрізняється від `gcTime`?**

<details><summary>Відповідь</summary>

`staleTime` вирішує, чи йти на сервер, а `gcTime` вирішує, скільки неактивний запис лежить у кеші, тобто чи є що
показати одразу.

</details>

**3. Сервер щоразу відповідає 500. Коли людина побачить помилку за замовчуванням?**

<details><summary>Відповідь</summary>

Приблизно через сім секунд: перша спроба й три повтори з затримками 1, 2 і 4 секунди.

</details>

## Частина 4 з 4. Devtools і пастка з копією

Три перші частини пояснили кеш, ключі й правила перезапиту. Остання частина показує панель Devtools, у якій видно
кожен запис кешу, і пастку, яку легко зробити вже першого дня: копію `data` у `useState`, що перестає оновлюватися.

## Devtools: що бачить розробник

Кеш живе всередині JavaScript, і його не видно ні на екрані, ні у вкладці Network. Для цього є окремий пакет.
Якщо ви не поставили його в частині 1, виконайте команду в теці `spa`:

```bash
npm install @tanstack/react-query-devtools@5.108.4
```

Компонент `ReactQueryDevtools` ставлять усередину `QueryClientProvider`, як у нашому `main.tsx` із частини 1. Сторінка
`Devtools` радить ставити його якомога ближче до кореня. Властивість `initialIsOpen` каже, чи відкрита панель із
самого початку. Поки панель закрита, у правому нижньому куті сторінки стоїть кнопка з логотипом TanStack, яка її
відкриває. Чи відкрита панель, бібліотека запам'ятовує в `localStorage` браузера, тому після оновлення сторінки панель
лишається такою, як ви її залишили.

**Панель є лише в режимі розробки.** Сторінка `Devtools` каже, що пакет потрапляє в бандл лише тоді, коли
`process.env.NODE_ENV` дорівнює `'development'`. У коді пакета це записано прямо: в інших режимах `ReactQueryDevtools`
є функцією, яка повертає `null`. Vite підставляє `production` у продакшн-збірці, тому ми пошукали в зібраному файлі
слова, характерні для панелі, і не знайшли жодного. Ось одне з них, назва кнопки, яка переносить панель в окреме
вікно:

```text
$ grep -c 'picture-in-picture' src/lab/f3-d03/dist-query30/assets/*.js
0
```

У файлах самого пакета панелі в `node_modules/@tanstack/query-devtools/build` це слово є, а в зібраному застосунку
його немає. У Vitest змінна дорівнює `test`, тому в тестах панель теж нічого
не рендерить. Отже, щоб побачити панель, запускайте `npx vite`, а запити й час рахуйте на продакшн-збірці.

**Що показує панель.** Ми відкрили застосунок на сервері розробки в Chrome без вікна розміром 1100 на 760 точок і
зробили знімки екрана. Ось що на них видно; у вашому вікні розмір і тема можуть бути іншими.

- Угорі панелі стоїть перемикач `Queries` і `Mutations`. Мутації, тобто запити, які змінюють дані, ви вивчите в день 5
  цієї фази.
- Праворуч ряд лічильників із кольоровими крапками: `Fresh`, `Fetching`, `Paused`, `Stale` і `Inactive`. Вони
  рахують записи кешу в кожному стані. На головній одразу після завантаження лічильник `Fresh` показував 1.
- Нижче поле `Filter` для пошуку записів за ключем і список сортування `Sort by status`.
- Далі по рядку на кожен запис кешу. Ліворуч у рядку число спостерігачів, тобто скільки змонтованих компонентів
  зараз читають цей запис, а поруч ключ, наприклад `["authors"]`. Колір поля з числом відповідає стану запису.
- Через 150 мс після клацання на Лесю Українку панель показувала `Fetching 2` і `Inactive 1`. Два записи сторінки
  автора вантажилися й мали по одному спостерігачу, а запис `["authors"]` мав 0 спостерігачів, бо головну прибрано.
- Коли відповіді прийшли, ті самі два записи перейшли в `Stale 2`: їхній `staleTime` дорівнює 0, тому вони застаріли
  одразу. Запис `["authors"]` лишився неактивним.
- Клацання на рядок відкриває праворуч деталі запису. Розділ `Query Details` показує ключ, позначку стану (для
  `["authors"]` це було `inactive`), кількість спостерігачів `Observers` і час `Last Updated`, коли прийшли дані.
  Розділ `Actions` має кнопки `Refetch`, `Invalidate`, `Reset`, `Remove`, `Trigger Loading` і `Trigger Error`: ними
  можна перезапитати запис, позначити його застарілим, видалити чи на час показати екран завантаження або помилки.
  Розділ `Data Explorer` показує збережені дані деревом, а `Query Explorer` показує налаштування запису, серед яких
  `gcTime: 300000`.

Під час досліду ми випадково натиснули кнопку `Open in picture-in-picture mode`, і панель переїхала в окреме вікно.
Бібліотека запам'ятала й це в `localStorage`, тому після оновлення сторінки панель не з'явилася на своєму місці. Якщо
таке станеться у вас, закрийте окреме вікно кнопкою панелі або очистіть `localStorage` для сторінки.

## Пастка: копія `data` у `useState`

Часом хочеться покласти дані запиту в стан, наприклад, щоб потім їх редагувати. Ось два способи це зробити. Перший
кладе `data` у `useState` того самого компонента. Другий передає готові дані дочірньому компоненту, а той кладе їх у
свій стан. Третій компонент показує `data` напряму:

Файл `spa/src/lab/f3-d03/focus.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d03/focus.test.tsx --config src/lab/f3-d03/lab.config.ts --disable-console-intercept`:

```tsx
import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { useState } from 'react'
import { test } from 'vitest'
import { getJson, type Author } from './api'
import { installFakeApi, log, resetClock, server } from './fake-api'

const authorsQuery = (staleTime: number) => ({
  queryKey: ['authors'],
  queryFn: ({ signal }: { signal: AbortSignal }) => getJson<Author[]>('/api/authors', signal),
  staleTime,
})

// Показує data напряму.
function Direct({ staleTime }: { staleTime: number }) {
  const { data } = useQuery(authorsQuery(staleTime))
  return <p>напряму: {data ? data.map((a) => a.name).join(', ') : '…'}</p>
}

// Пастка, перший варіант: data прямо в useState того самого компонента.
function CopyHere({ staleTime }: { staleTime: number }) {
  const { data } = useQuery(authorsQuery(staleTime))
  const [authors] = useState(data)
  return <p>копія тут: {authors ? authors.map((a) => a.name).join(', ') : '…'}</p>
}

// Пастка, другий варіант: дочірній компонент отримує готові дані й кладе їх у свій стан.
function CopyInChild({ staleTime }: { staleTime: number }) {
  const { data } = useQuery(authorsQuery(staleTime))
  if (!data) return <p>копія в дитині: …</p>
  return <EditableList initial={data} />
}
function EditableList({ initial }: { initial: Author[] }) {
  const [authors] = useState(initial)
  return <p>копія в дитині: {authors.map((a) => a.name).join(', ')}</p>
}

// Людина пішла на іншу вкладку й повернулася: браузер подає подію visibilitychange.
function returnToTab() {
  window.dispatchEvent(new Event('visibilitychange'))
}

for (const staleTime of [0, 30_000]) {
  test(`повернення на вкладку, staleTime ${staleTime}`, async () => {
    installFakeApi(300)
    render(
      <QueryClientProvider client={new QueryClient()}>
        <Direct staleTime={staleTime} />
        <CopyHere staleTime={staleTime} />
        <CopyInChild staleTime={staleTime} />
      </QueryClientProvider>,
    )
    await screen.findByText(/напряму: Леся/)
    await new Promise((r) => setTimeout(r, 50))
    const lines = [`staleTime ${staleTime}, visibilityState ${document.visibilityState}`]
    lines.push('  до:    ' + [...document.querySelectorAll('p')].map((p) => p.textContent).join(' | '))
    server.authors.push({ id: 3, name: 'Ольга Кобилянська', years: '1863–1942' }) // хтось додав автора
    resetClock()
    returnToTab()
    await new Promise((r) => setTimeout(r, 500))
    lines.push(...log.map((l) => '  ' + l))
    lines.push('  після: ' + [...document.querySelectorAll('p')].map((p) => p.textContent).join(' | '))
    console.log(lines.join('\n'))
  })
}
```

Функція `authorsQuery` збирає однакові налаштування запиту для всіх трьох компонентів, щоб ключ і функція запиту
напевно збігалися. Тест показує три компоненти, чекає на дані, а потім змінює «базу» підміненого сервера, ніби інша
людина додала авторку. Після цього функція `returnToTab` подає подію `visibilitychange`, тобто імітує повернення на
вкладку. Тест надрукував:

```text
staleTime 0, visibilityState visible
  до:    напряму: Леся Українка, Іван Франко | копія тут: … | копія в дитині: Леся Українка, Іван Франко
  0 мс: старт /api/authors
  300 мс: відповідь /api/authors
  після: напряму: Леся Українка, Іван Франко, Ольга Кобилянська | копія тут: … | копія в дитині: Леся Українка, Іван Франко
staleTime 30000, visibilityState visible
  до:    напряму: Леся Українка, Іван Франко | копія тут: … | копія в дитині: Леся Українка, Іван Франко
  після: напряму: Леся Українка, Іван Франко | копія тут: … | копія в дитині: Леся Українка, Іван Франко
```

Зі `staleTime: 0` повернення на вкладку зробило один запит, і в кеші стало троє авторів. Компонент `Direct` показав
нову авторку. Обидві копії її не показали, і з різних причин.

Копія в тому самому компоненті не показала **нічого**, навіть першого переліку. Під час першого рендеру даних ще не
було, тому `useState(data)` запам'ятав `undefined`. Лекція «Структура стану», розділ «Не класти пропс у стан»,
пояснила, що аргумент `useState` є лише початковим значенням, і React дивиться на нього лише в першому рендері. Коли
дані прийшли, `data` змінилося, а стан ні.

Копія в дитині спершу виглядала правильно, бо `EditableList` з'явився вже з даними. Але після фонового запиту вона
лишилася зі старим переліком: дочірній компонент той самий, його стан той самий, а новий пропс `initial` стан не
змінює. Це та сама помилка, яку вчора розбирала пастка з лоадером, тільки джерело даних тепер кеш.

Зі `staleTime` 30 секунд дані були свіжі, тому повернення на вкладку не зробило запиту, і всі три компоненти
лишилися як були. Пастка з копією від цього не зникає: вона просто проявиться пізніше, коли дані застаріють.

Як уникнути пастки: читайте `data` з `useQuery` там, де показуєте дані, і не кладіть його в `useState`. Якщо дані
потрібні в дочірньому компоненті, передавайте їх пропсом і показуйте пропс напряму. Справжня чернетка для редагування,
яка свідомо не стежить за сервером, буває потрібна у формах. Тоді назвіть пропс `initial…`, як радила лекція
«Структура стану», щоб читач коду бачив, що зміни на сервері до чернетки не доходять. Форми ви вивчатимете в днях 9 і
10 цієї фази.

## Як перевірити самому

Ось що побачите ви, коли повторите сьогоднішні досліди в Chrome з вікном. Самі ми працювали без вікна, тому опис
вкладки Network нижче спирається на документацію Chrome і на події, які той самий браузер надсилав скрипту.

1. **Devtools у режимі розробки.** Запустіть у двох терміналах дві останні команди зі вступу до лекції, відкрийте
   `http://localhost:4420` і клацніть кнопку з логотипом TanStack у куті сторінки. Перейдіть між сторінками й
   подивіться, як записи переходять між `Fresh`, `Fetching`, `Stale` і `Inactive`, а число спостерігачів падає до 0,
   коли ви йдете з екрана.
2. **Мережа на продакшн-збірці.** Зберіть застосунок першою командою зі вступу до лекції, запустіть для збірки сервер
   `node src/lab/f3-d03/lab-server.mjs 4411 dist-query30` і відкрийте `http://localhost:4411`. Режим розробки для
   підрахунку запитів не годиться: `<StrictMode>` там додає скасований рядок для кожного запиту із сигналом.
3. У вкладці Network поставте прапорець `Disable cache`. Набір уповільнення не обов'язковий: кількість запитів від
   нього не залежить, а з набором `Slow 4G` різниця між переліком з кешу й переліком із сервера помітніша.
4. Відкрийте екран із запитом, якому задано `staleTime` 30 секунд: у бібліотеці це перелік авторів на головній.
   Перейдіть на сторінку автора й поверніться раніше ніж через 30 секунд після завантаження переліку. Нових рядків для
   цього запиту не буде. Повторіть після 30 секунд: з'явиться один рядок, а дані на екрані будуть видні ще до його
   кінця.
5. Перевіряючи повернення на вкладку, переконайтеся, що на панелі Rendering вимкнено «Emulate a focused page».

Записуючи результат, пишіть поруч умови: яка збірка, скільки секунд минуло від завантаження і яке значення
`staleTime` має кожен запит на екрані.

## Типові хибні уявлення

**«`staleTime` каже, скільки дані лежать у кеші».** Скільки лежить неактивний запис, каже `gcTime`. `staleTime` каже,
скільки дані вважаються свіжими й не перезапитуються.

**«Застарілі дані не показуються, поки не прийдуть нові».** Застарілі дані показуються одразу, а перевірка йде у фоні.
У браузері перелік зі `staleTime: 0` з'являвся при поверненні за 6–7 мс, а запит закінчувався через пів секунди.

**«30 секунд рахуються від моменту, коли я пішов з екрана».** Вони рахуються від моменту, коли прийшли дані. Дані,
отримані о 10:00:00, о 10:00:31 уже застарілі, навіть якщо ви бачили їх секунду тому.

**«Повернення на екран і повернення на вкладку є тим самим».** Перше є новим монтуванням компонента в межах
застосунку, друге є подією браузера `visibilitychange`. Кожне має власне налаштування: `refetchOnMount` і
`refetchOnWindowFocus`.

**«Ключ є просто назвою запиту».** Ключ є адресою запису в кеші й списком залежностей. Сторінка з ключем `['books']`
без номера автора показала книжки Лесі Українки на сторінці Франка і не зробила жодного запиту.

**«`useQuery` захищає від гонок, бо скасовує старі запити».** Захищає ключ: стара відповідь лягає у свій запис і не
потрапляє на чужу сторінку. Скасування відбувається лише тоді, коли функція запиту взяла `signal`.

**«Рядок `(canceled)` у вкладці Network означає помилку».** У режимі розробки його дає `<StrictMode>`, коли функція
запиту бере `signal`. У продакшн-збірці на кожен запит один рядок.

**«Помилка сервера одразу з'являється на екрані».** За замовчуванням бібліотека робить три повтори через 1, 2 і 4
секунди, тому людина бачить помилку приблизно через 7 секунд.

**«Devtools треба прибирати перед викотом».** Пакет сам повертає порожній компонент поза режимом розробки, і в
продакшн-збірці його коду немає.

**«Копія `data` у стані зручніша, бо її можна змінювати».** Копія перестає оновлюватися разом із кешем, а якщо її
зробити в тому самому компоненті, вона може взагалі лишитися порожньою.

## Як це проявиться далі в React

- **Фаза 3, день 4, лоадер плюс кеш.** Сьогодні запит починався лише після рендеру сторінки, а вчорашній лоадер
  починав його в мить клацання. Завтра лоадер попросить дані в кеша, а компонент читатиме той самий запис через
  `useQuery`. Ключі в лоадері й компоненті мусять збігатися до символу, і сьогоднішній рядок
  `["authors","1"] ["authors",1]` пояснює чому.
- **Фаза 3, день 5, мутації й оптимістичні оновлення.** Кнопки `Invalidate` і вкладка `Mutations` у Devtools
  знадобляться, коли застосунок почне змінювати дані на сервері й позначати записи застарілими.
- **Фаза 3, дні 6–8, живі дані.** Список монет користувача ходитиме через той самий фейковий API і TanStack Query, а
  живі ціни прийдуть окремим каналом.
- **Фаза 3, день 13, тести з мережею.** Сьогоднішній підмінений `fetch` замінить бібліотека MSW, яка перехоплює
  справжні запити.

## Перевірте себе

**1. Перелік має `staleTime: 30_000`. Дані прийшли о 12:00:00. Людина пішла з екрана о 12:00:20 і повернулася о
12:00:40. Що вона побачить і скільки запитів піде?**

<details><summary>Відповідь</summary>

Перелік з'явиться одразу з кешу, бо запис ще не видалено: `gcTime` за замовчуванням 5 хвилин. Дані на 40-й секунді
вже застарілі, бо 30 секунд рахуються від 12:00:00, тому новий спостерігач запустить один фоновий запит. Поки він
іде, `status` дорівнює `success`, а `isFetching` дорівнює `true`.

</details>

**2. Чим відрізняються `status` і `fetchStatus`? Наведіть поєднання, у якому людина бачить дані, а запит іде.**

<details><summary>Відповідь</summary>

`status` каже, чи є дані: `pending`, `error` або `success`. `fetchStatus` каже, чи працює функція запиту: `fetching`,
`idle` або `paused`. Дані на екрані під час запиту означають `status: 'success'` і `fetchStatus: 'fetching'`: це
фоновий запит. У нашому браузерному досліді в цей час поруч із заголовком стояв напис «оновлюю…».

</details>

**3. Сторінка автора має `queryKey: ['books']`, а функція запиту бере номер автора з адреси. Що побачить людина,
перейшовши від автора 1 до автора 2?**

<details><summary>Відповідь</summary>

Книжки автора 1. Ключ не змінився, тому бібліотека бере той самий запис кешу, у якому вже є дані, і запиту не робить.
У нашому тесті за секунду не пішло жодного запиту. Номер автора треба покласти в ключ: `['authors', authorId,
'books']`.

</details>

**4. У режимі розробки вкладка Network показує на першому відкритті два запити `authors`, і один із них скасовано. Це
помилка в коді?**

<details><summary>Відповідь</summary>

Ні. `<StrictMode>` у режимі розробки монтує компонент, прибирає й монтує знову. Коли компонент прибрано, запис лишився
без спостерігачів, а функція запиту бере `signal`, тому бібліотека скасувала запит. Друге монтування почало його
знову. Без сигналу запит був би один, а в продакшн-збірці він один і з сигналом.

</details>

**5. Чим повернення на екран відрізняється від повернення на вкладку з погляду TanStack Query?**

<details><summary>Відповідь</summary>

Повернення на екран є новим монтуванням компонента з `useQuery`, тобто появою нового спостерігача: це перевіряє
`refetchOnMount`. Повернення на вкладку є подією браузера `visibilitychange`, коли компонент увесь час був на екрані:
це перевіряє `refetchOnWindowFocus`. В обох випадках фоновий запит іде лише для застарілих даних.

</details>

**6. Сервер щоразу відповідає статусом 500. Через скільки людина побачить повідомлення про помилку за налаштувань за
замовчуванням і що вона бачитиме до того?**

<details><summary>Відповідь</summary>

Приблизно через 7 секунд плюс час чотирьох відповідей сервера: у нашому тесті на 7,4 секунді. Бібліотека робить
першу спробу й три повтори з паузами 1, 2 і 4 секунди. Весь цей час `status` дорівнює `pending`, тож людина бачить
повідомлення про завантаження.

</details>

**7. Компонент робить `const [authors] = useState(data)` одразу після `useQuery`. Чому на екрані може не з'явитися
навіть перший перелік?**

<details><summary>Відповідь</summary>

Під час першого рендеру даних ще немає, тому `useState` запам'ятовує `undefined`. Аргумент `useState` є лише
початковим значенням, і коли `data` прийде, стан не зміниться. Треба показувати `data` напряму.

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| серверний стан | дані, справжня версія яких лежить на сервері, а браузер має лише копію, що може застаріти |
| клієнтський стан | дані, які існують лише в браузері й належать тільки вашому коду |
| кеш | збережені в браузері відповіді сервера, які можна показати одразу |
| `QueryClient` | об'єкт, у якому живуть кеш і налаштування; створюється один раз на застосунок |
| `QueryClientProvider` | компонент-провайдер, що передає клієнт усім компонентам усередині |
| `useQuery` | хук, що оголошує потрібні дані за ключем і повертає їх разом зі станом |
| ключ запиту (`queryKey`) | масив, що називає дані; бібліотека перетворює його на рядок і шукає за ним запис кешу |
| функція запиту (`queryFn`) | функція, що йде по дані й повертає проміс із даними або кидає помилку |
| `status` | чи є дані: `pending`, `error` або `success` |
| `fetchStatus` | чи працює функція запиту: `fetching`, `idle` або `paused` |
| фоновий запит | перевірка на сервері, поки людина вже бачить дані з кешу |
| спостерігач | внутрішній об'єкт, яким `useQuery` стежить за записом кешу; з'являється під час монтування компонента |
| свіжі дані (fresh) | дані, з моменту отримання яких минуло менше за `staleTime`; не перезапитуються |
| застарілі дані (stale) | дані, для яких `staleTime` минув; показуються, але при нагоді перевіряються |
| `staleTime` | скільки мілісекунд після отримання дані вважаються свіжими; за замовчуванням 0 |
| неактивний запис | запис кешу без жодного спостерігача |
| `gcTime` | скільки неактивний запис лежить у кеші, перш ніж його видалять; за замовчуванням 5 хвилин |
| `refetchOnWindowFocus` | чи перезапитувати застарілі дані, коли сторінка знову стає видимою |
| `visibilitychange` | подія браузера, коли сторінка стає видимою чи схованою |
| поєднання запитів (deduping) | один запит на всі компоненти, які одночасно просять той самий ключ |
| `failureCount` | скільки спроб запиту вже закінчилися помилкою |
| Devtools | панель TanStack Query для розробника, що показує записи кешу; є лише в режимі розробки |

## Що читати далі

- [Розбір читання до цього дня](../reading/f3-d03-reading.md): що саме написано на сторінках `Overview`, `Quick
  Start`, `Queries`, `Query Keys`, `Important Defaults` і `Devtools`.
- `Caching Examples`: посібник TanStack Query, який покроково проходить життя одного запису кешу від першого запиту до
  видалення.
- `Window Focus Refetching`: посібник про повернення на вкладку, власні події фокусу й розділ `Troubleshooting`.
- `Query Retries`: посібник про `retry` і `retryDelay`.
- `Query Cancellation`: посібник про сигнал скасування в функції запиту.
- `Query Functions`: посібник про те, що отримує функція запиту і як вона має повідомляти про помилку.
- `Practical React Query`: стаття одного з тих, хто підтримує бібліотеку, про налаштування за замовчуванням і про те,
  чому `staleTime` важливіший за вимикання перезапитів.

---

Лекцію написано для цього курсу. Вона спирається на документацію TanStack Query версії 5 разом із журналом змін
пакетів `@tanstack/react-query`, `@tanstack/query-core` і `@tanstack/react-query-devtools` до версії 5.108.4, на код
самої бібліотеки, на документацію React Router лінії 8, Vitest і MDN, на опис протоколу інструментів розробника Chrome
і на власні запуски, описані поруч із кожним результатом. Код прикладів TanStack Query наведено за ліцензією MIT,
решту переказано своїми словами, а права на ці тексти належать їхнім авторам.