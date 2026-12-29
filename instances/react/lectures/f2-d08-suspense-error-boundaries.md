# Лекція. Фаза 2, день 8. `<Suspense>` і межі помилок

Досі кожен день фази стосувався швидкості: скільки мілісекунд коштує рендер і як не дати повільній частині гальмувати
поле вводу. Сьогодні мова про два інші стани екрана, які людина бачить щодня: частина сторінки ще вантажиться, або
частина сторінки впала з помилкою. Обидва стани React дає описати заздалегідь, а не лишити на волю випадку. Скільки
займає кожна частина, сказано в розділі «Як читати цю лекцію».

Числа й вивід у лекції отримано на React 19.3.1, Vite 8.3.6 і TypeScript 6.0.3. Досліди без браузера запускалися у
Vitest 5.1.0 із середовищем jsdom 31.0.0. **jsdom** є бібліотекою, яка імітує документ браузера всередині Node: вона
вміє будувати DOM і надсилати події, але нічого не малює й не завантажує з мережі. Досліди в браузері запускалися в
`chrome-headless-shell` версії 158.0.8127.88, тобто в Chromium без вікна, яким скрипт керував через протокол
інструментів розробника. Ми відкривали дві версії тієї самої сторінки: сервер розробки `npx vite` і продакшн-збірку,
відкриту через `npx vite preview`. Біля кожного числа сказано, де його отримано. Вікна Chrome DevTools ми не
відкривали, а консоль читали як дані. У вас можуть стояти новіші версії. Тоді розміри файлів трохи відрізнятимуться,
стиснуті імена функцій у збірці будуть іншими, а номери рядків у стеках можуть зсунутися на один. Порядок подій і
висновки від цього не змінюються.

Практика дня робить те саме у вашому застосунку. Щоб не показувати розв'язку, лекція бере інший об'єкт: сторінку
велосипедного маршруту.

Приклади цієї лекції можна запустити самому. Зберігайте їх у теку `spa/src/lab/f2-d08/`: над кожним файлом лекції
стоїть його шлях. Сама тека є сторінкою для браузера: у ній лежать `index.html` і `main.tsx`, а параметр адреси
`?case=` обирає, який випадок покаже сторінка. Підтека `static/` є другою сторінкою, такою самою, але з графіком,
імпортованим звичайним `import`. Файли з закінченням `.test.tsx` і `.test.jsx` запускає Vitest, а файли з закінченням
`.mjs` виконує Node. Скриптам із браузером потрібен Chrome, запущений в окремому терміналі з відкритим протоколом
інструментів розробника: `google-chrome --headless=new --remote-debugging-port=9222`. Цей спосіб пояснила лекція
«`useTransition` і перший замір INP». Над кожним прикладом стоїть команда, яка його запускає, і тека, з якої її
виконують.

Файли з'являються в лекції поступово, і пізніші частини беруть файли з попередніх. Тому лишіть теку на весь день, а не
видаляйте її після частини 1. Практика дня лежить в іншій теці, `spa/src/lessons/f2-d08/`, і лабораторія їй не
заважає. Видаліть теку `spa/src/lab/f2-d08/` разом із теками збірок усередині неї, коли прочитаєте лекцію й розбір
частини 4: про це нагадає перший крок практики тієї частини.

Сторінки для браузера дають такі команди, з теки `spa`. Зараз їх лише прочитайте: файлів цих сторінок ще немає.
Команди знадобляться в розділі «Що показав браузер» частини 1 і в частинах 3 та 4. Перша запускає сервер розробки. Дві
наступні збирають обидві сторінки, а дві останні відкривають ці збірки через `vite preview`. Кожен сервер займає свій
термінал, тому сервер розробки й два сервери `vite preview` запускають у трьох окремих терміналах:

```bash
npx vite src/lab/f2-d08 --config src/lab/f2-d08/lab.config.ts --port 5281
npx vite build src/lab/f2-d08 --config src/lab/f2-d08/lab.config.ts --outDir dist-lazy
npx vite build src/lab/f2-d08/static --config src/lab/f2-d08/lab.config.ts --outDir dist-static
npx vite preview src/lab/f2-d08 --config src/lab/f2-d08/lab.config.ts --outDir dist-lazy --port 5282
npx vite preview src/lab/f2-d08/static --config src/lab/f2-d08/lab.config.ts --outDir dist-static --port 5283
```

Файл `spa/src/lab/f2-d08/lab.config.ts`:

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

Файл `spa/src/lab/f2-d08/index.html`, у підтеці `static/` лежить такий самий:

```html
<!doctype html>
<div id="root"></div>
<script type="module" src="./main.tsx"></script>
```

**Після лекції ви зможете пояснити:**

- навіщо відкладати завантаження коду компонента і що для цього роблять `lazy` та `<Suspense>`;
- що означає слово «чекати» для компонента і що в цей час показує React;
- чому вже показаний вміст іноді ховається за запасним вмістом і як цього уникнути;
- як записати клас у JavaScript настільки, наскільки цього потребує межа помилок;
- що роблять методи `getDerivedStateFromError` і `componentDidCatch` і в якому порядку їх викликає React;
- які помилки межа ловить, які проходять повз неї і чим ловлять решту;
- що React друкує в консоль у режимі розробки й у продакшн-збірці і що змінюють `onCaughtError` та `onUncaughtError`;
- що таке стек компонентів і чому в продакшн-збірці в ньому короткі незрозумілі імена.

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
| 1 | Код, що приходить пізніше | дві неприємності на сторінці маршруту; динамічний імпорт і `lazy`; що означає «чекати» і що робить `<Suspense>`; одне завантаження крок за кроком; замір у браузері й на збірці | 45 хвилин | винести важкий компонент у `lazy` під межу `<Suspense>` і поміряти виграш на збірці |
| 2 | Межі `<Suspense>` на сторінці | що ще змушує межу чекати; де ставити межі; коли вміст уже показано; три застереження | 15 хвилин | розставити межі за порядком появи частин і не сховати вже показаний вміст |
| 3 | Межа помилок | клас у JavaScript у потрібному обсязі; компонент-клас у React; що робить межа помилок і її два методи; одна помилка крок за кроком; що межа ловить, а що ні; `try/catch` у рендері й в обробнику; скільки меж і де | 40 хвилин | написати власну межу помилок класом, поставити її навколо частини сторінки і передбачити, яку помилку вона зловить |
| 4 | Куди React повідомляє про помилки | три параметри `createRoot`; що друкує React без ваших обробників; ваші обробники замість типових; відновлювані помилки; стек компонентів і стек власників; куди підключають збирач помилок; що записати в журнал; запитання за всю лекцію | 30 хвилин | підключити `onCaughtError` і `onUncaughtError` і прочитати стек компонентів у розробці й у збірці |

**Разом на всю лекцію:** 130 хвилин.

## Частина 1 з 4. Код, що приходить пізніше

Ця частина починає зі сторінки велосипедного маршруту, яка має дві неприємності: важкий графік завжди вантажиться
одразу, а одна зупинка без координат прибирає з екрана всю сторінку. Тут ви розв'яжете першу: код графіка приходитиме
лише тоді, коли він потрібен, а людина бачитиме напис про завантаження.

## Дві неприємності на одній сторінці

Уявіть сторінку маршруту велопрогулянки «Київ — Вишгород». Угорі стоїть заголовок. Нижче йде список зупинок, де кожна
показує кілометр і координати. Під списком є кнопка «Показати графік висот». Графік є важким компонентом, бо його
модуль несе профіль висот із шести тисяч точок. Ще нижче стоїть кнопка «Експортувати GPX», яка мала б зберегти маршрут
у файл. GPX є форматом файла для навігаторів.

Дані маршруту приходять із сервера. Ось як вони виглядають у коді досліду:

Файл `spa/src/lab/f2-d08/route.ts`:

```ts
export type Stop = {
  name: string
  km: number
  coords: { lat: number; lon: number } | null
}

export const STOPS: Stop[] = [
  { name: 'Поштова площа', km: 0, coords: { lat: 50.4592, lon: 30.5250 } },
  { name: 'Оболонська набережна', km: 9.4, coords: { lat: 50.5003, lon: 30.5161 } },
  { name: 'Гідропарк Вишгород', km: 17.8, coords: { lat: 50.5748, lon: 30.4887 } },
  { name: 'Межигір’я', km: 24.1, coords: { lat: 50.6198, lon: 30.4620 } },
]

// Ті самі зупинки, але сервер не знайшов координат третьої: поле прийшло як null.
export const BROKEN_STOPS: Stop[] = STOPS.map((s, i) => (i === 2 ? { ...s, coords: null } : s))
```

Список зупинок написав колега, який вважав, що координати є завжди:

Файл `spa/src/lab/f2-d08/StopList.tsx`:

```tsx
import type { Stop } from './route'
import { note } from './log'

function StopRow({ stop }: { stop: Stop }) {
  note(`рендер StopRow ${stop.name}`) // рядок заміру: записує кожен виклик у журнал досліду
  // Якщо coords дорівнює null, рядок нижче кидає TypeError під час рендеру.
  const where = `${stop.coords!.lat.toFixed(3)}, ${stop.coords!.lon.toFixed(3)}`
  return (
    <li>
      {stop.km} км, {stop.name} ({where})
    </li>
  )
}

export function StopList({ stops }: { stops: Stop[] }) {
  return (
    <ol>
      {stops.map((s) => (
        <StopRow key={s.name} stop={s} />
      ))}
    </ol>
  )
}
```

Знак оклику після `stop.coords` є записом TypeScript, який каже компілятору: «повір, тут не `null`». Компілятор
вірить і мовчить, але під час виконання значення лишається `null`. Функція `note` дописує рядок у звичайний масив поза
React, а тест наприкінці друкує цей масив. Як і в попередніх днях, такий рядок заміру порушує чистоту компонента, і
ми робимо це свідомо, щоб бачити кожен виклик. Функція `note` і масив `journal` лежать у файлі `log.ts`. Там же лежить
функція `pause`, яка чекає задану кількість мілісекунд через `setTimeout`:

Файл `spa/src/lab/f2-d08/log.ts`:

```ts
// Журнал досліду: звичайний масив поза React. Тести друкують його наприкінці.
export const journal: string[] = []

export function note(line: string) {
  journal.push(line)
}

// Чекає задану кількість мілісекунд.
export const pause = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms))
```

На цій сторінці є дві неприємності.

**Перша неприємність стосується коду.** Збирач кладе весь код, імпортований звичайним `import`, у той файл, який
браузер завантажує першим. Сторінка зі звичайним імпортом графіка лежить у підтеці `static/`. Її компонент показує
графік після клацання на кнопку:

Файл `spa/src/lab/f2-d08/static/StaticCase.tsx`:

```tsx
import { useState } from 'react'
import ElevationChart from '../ElevationChart' // звичайний імпорт: код графіка йде в головний файл

export function StaticCase() {
  const [shown, setShown] = useState(false)
  return (
    <main>
      <h1>Київ — Вишгород</h1>
      <button id="show" onClick={() => setShown(true)}>
        Показати графік висот
      </button>
      {shown && <ElevationChart />}
    </main>
  )
}
```

Файл `static/main.tsx` лише передає цей компонент функції `startLab`, яка створює корінь React. Повний текст
`startLab` покаже розділ «Що показав браузер»:

Файл `spa/src/lab/f2-d08/static/main.tsx`:

```tsx
import { startLab } from '../start'
import { StaticCase } from './StaticCase'

startLab(<StaticCase />)
```

Ми зібрали цю сторінку командою `vite build`, з теки `spa`. Ви виконаєте її пізніше, у розділі «Що показав браузер»:
сторінці ще потрібні файли `start.tsx`, `cases.tsx`, `ElevationChart.tsx` і `profile.ts`, які з'являться нижче:

```bash
npx vite build src/lab/f2-d08/static --config src/lab/f2-d08/lab.config.ts --outDir dist-static
```

Ось рядки звіту збірки з файлами:

```text
src/lab/f2-d08/static/dist-static/index.html                  0.11 kB │ gzip:  0.12 kB
src/lab/f2-d08/static/dist-static/assets/index-vhbH8-Dv.js  304.03 kB │ gzip: 93.31 kB
```

Головний файл важить 304 кілобайти. З них близько 80 кілобайтів займає модуль графіка, який людина, можливо, ніколи
не відкриє. Як читати такий звіт, пояснила лекція «Збірка, перший викот і журнал вимірів».

**Друга неприємність стосується помилки.** Що стається, коли сервер надсилає зупинку без координат? Ми спершу показали
сторінку з правильними даними, а потім з `BROKEN_STOPS`. Досліди без браузера лежать у файлі `errors.test.tsx`. Зараз
його шматки лише прочитайте. Повний файл, який можна зберегти й запустити, стоїть у частині 3, у розділі «Простежимо
одну помилку», бо він імпортує компоненти, які з'являться аж там. Ось його початок:

Частина файла `spa/src/lab/f2-d08/errors.test.tsx`, окремо не запускається:

```tsx
/// <reference types="node" />
import { act, lazy, Suspense, useEffect, useState, useTransition, type ErrorInfo, type ReactNode } from 'react'
import { createRoot, type RootOptions } from 'react-dom/client'
import { beforeEach, test } from 'vitest'
import { journal, note } from './log'
import { BROKEN_STOPS, STOPS, type Stop } from './route'
import { RouteErrorBoundary } from './RouteErrorBoundary'
import { StopList } from './StopList'
import { TryCatchPage } from './TryCatchPage'

// Прапорець каже React, що тест виконує роботу всередині act; без нього React друкує попередження.
(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true

// Склеює рядки стека компонентів через косу риску, щоб вони вмістилися в один рядок журналу.
const stack = (info: ErrorInfo) =>
  (info.componentStack ?? '')
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)
    .join(' / ')

// Обробники помилок кореня. Що вони роблять, пояснює частина 4 лекції.
const rootOptions: RootOptions = {
  onCaughtError: (error, info) => note(`onCaughtError: ${String(error)} | стек: ${stack(info)}`),
  onUncaughtError: (error, info) => note(`onUncaughtError: ${String(error)} | стек: ${stack(info)}`),
}

// Друкує журнал, замінивши шлях до теки проєкту на «…/spa», щоб рядки не залежали від комп'ютера.
const printJournal = () => console.log(journal.join('\n').replaceAll(process.cwd(), '…/spa'))

beforeEach(() => {
  journal.length = 0
})
```

Перший рядок підключає типи Node, бо файл звертається до `process.cwd()`, тобто до теки, з якої запущено Vitest.
Прапорець `IS_REACT_ACT_ENVIRONMENT` каже React, що тест виконує свою роботу всередині функції `act`, про яку нижче.
Без нього React друкує попередження в кожному тесті. Функція `stack` і об'єкт `rootOptions` знадобляться в частинах 3
і 4. Функція `printJournal` друкує журнал і замінює шлях до теки проєкту на `…/spa`, щоб вивід не залежав від
комп'ютера. Функція `beforeEach` з Vitest очищає журнал перед кожним тестом.

Тест створив корінь React у jsdom і записав, що лишилося в документі:

Частина файла `spa/src/lab/f2-d08/errors.test.tsx`, окремо не запускається:

```tsx
test('помилка без межі', async () => {
  const container = document.createElement('div')
  const root = createRoot(container, rootOptions)
  await act(async () => root.render(<Page stops={STOPS} guarded={false} />))
  journal.length = 0 // журнал першого, справного рендеру нам не потрібен
  try {
    await act(async () => root.render(<Page stops={BROKEN_STOPS} guarded={false} />))
  } catch (e) {
    note(`act кинув: ${String(e)}`)
  }
  note(`документ після: "${container.textContent}", innerHTML="${container.innerHTML}"`)
  printJournal()
})
```

Функція `act` з пакета `react` чекає, поки React виконає всю роботу, заплановану всередині неї. Тести користуються
нею, щоб перевіряти документ уже після рендеру. Компонент `Page` малює заголовок і список зупинок, а пропс `guarded`
поки що дорівнює `false`. Рядок `journal.length = 0` після першого рендеру очищає журнал, бо справний рендер нам не
цікавий. Лише цей тест запускає команда з теки `spa`. Ви зможете виконати її в частині 3:

```bash
npx vitest run src/lab/f2-d08/errors.test.tsx --config src/lab/f2-d08/lab.config.ts --disable-console-intercept -t "помилка без межі"
```

Параметр `-t` обирає тест за назвою, а `--disable-console-intercept` друкує вивід `console.log` без рамок Vitest.
Тест надрукував:

```text
рендер StopRow Поштова площа
рендер StopRow Оболонська набережна
рендер StopRow Гідропарк Вишгород
рендер StopRow Поштова площа
рендер StopRow Оболонська набережна
рендер StopRow Гідропарк Вишгород
act кинув: TypeError: Cannot read properties of null (reading 'lat')
документ після: "", innerHTML=""
```

Документ став порожнім. Зникли не лише зупинки, а й заголовок, хоча заголовок ніяк не залежав від координат. Довідник
React описує це правило на сторінці `Component`: якщо під час рендеру виникла помилка, React за замовчуванням прибирає
з екрана весь свій інтерфейс. Чому React двічі пройшов три рядки, покаже розділ «Простежимо одну помилку» в частині 3.

Отже, сторінці бракує двох речей. Код графіка має приходити лише тоді, коли графік потрібен, а поки він іде, людина
має бачити напис «Завантажую графік…». Помилка в одному списку має ламати лише цей список, а решта сторінки має жити
далі. Першу річ дає пара `lazy` і `<Suspense>`, другу дає межа помилок.

## Код, що приходить пізніше

### Динамічний імпорт і `lazy`

Лекція «Модулі й пакети» показала **динамічний імпорт**: вираз `import('./файл')` виконується як звичайний виклик і
повертає обіцянку модуля. Лекція «Збірка, перший викот і журнал вимірів» показала, що збирач кладе такий модуль в
окремий файл. Окремий файл збірки часто називають **чанком**, від англійського chunk, тобто «шматок».

Компонент, проте, не можна просто покласти в обіцянку: React має знати, що малювати, ще до того, як модуль прийшов.
Для цього існує функція `lazy`. Вона приймає функцію завантаження й повертає компонент, який можна рендерити як
звичайний. Ось як це виглядає в найпростішому вигляді.

Уривок, окремо не запускається:

```tsx
import { lazy } from 'react'

const ElevationChart = lazy(() => import('./ElevationChart'))
```

Компонент, який повернула `lazy`, називають **ледачим** або **лінивим**. Лекція частіше каже «ледачий», а теорія й
практика дня «лінивий», і це те саме.

Довідник `lazy` у розділі `Reference` описує функцію завантаження, яку він називає `load`, так.

- `load` не приймає аргументів і повертає обіцянку або інший об'єкт з методом `then`. Обіцянка має завершитися
  об'єктом, у якого поле `default` містить компонент. Тому модуль ледачого компонента експортує його як `export
  default`.
- React не викликає `load`, поки ви вперше не спробуєте відрендерити цей компонент.
- Після першого виклику React запам'ятовує і саму обіцянку, і її результат, тому вдруге `load` не викликається.
- Якщо обіцянка відхилена, React кидає причину відхилення найближчій межі помилок.

Чому саме поле `default`? Вираз `import()` дає не сам компонент, а **об'єкт модуля**. У ньому кожен іменований експорт
лежить у полі зі своїм іменем, а експорт за замовчуванням лежить у полі `default`. Функція `lazy` дивиться лише в поле
`default`, тому компонента з іменованим експортом вона не знайде.

Сам модуль графіка є звичайним компонентом з експортом за замовчуванням:

Файл `spa/src/lab/f2-d08/ElevationChart.tsx`:

```tsx
import { PROFILE } from './profile' // 6000 точок профілю висот: саме вони роблять модуль важким
import { note } from './log'

export default function ElevationChart() {
  note('рендер ElevationChart')
  const step = 20 // кожна двадцята точка, щоб лінія мала 300 вершин
  const points = PROFILE.filter((_, i) => i % step === 0)
    .map(([km, ele]) => `${(km * 10).toFixed(1)},${(260 - ele).toFixed(1)}`)
    .join(' ')
  const top = Math.max(...PROFILE.map(([, ele]) => ele))
  return (
    <figure>
      <svg viewBox="0 0 600 140" width="600" height="140">
        <polyline points={points} fill="none" stroke="currentColor" />
      </svg>
      <figcaption>Найвища точка: {top.toFixed(0)} м</figcaption>
    </figure>
  )
}
```

Масив `PROFILE` лежить у файлі `profile.ts`, у якому шість тисяч рядків чисел, тому ми його не друкуємо. Цей файл
створює скрипт:

Файл `spa/src/lab/f2-d08/make-profile.mjs`, запуск з теки `spa`: `node src/lab/f2-d08/make-profile.mjs`:

```js
// Створює файл profile.ts: профіль висот маршруту з 6000 точок [кілометр, висота в метрах].
// Числа вигадані, але однакові при кожному запуску, бо в них немає випадковості.
import { writeFileSync } from 'node:fs'

const points = []
for (let i = 0; i < 6000; i++) {
  const km = i / 100 // від 0 до 59.99 км з кроком 10 метрів
  const ele = 181 + 36 * Math.sin(km / 6) + 19 * Math.sin(km / 1.7)
  points.push(`[${km.toFixed(2)}, ${ele.toFixed(1)}]`)
}
const text = `// Створено скриптом make-profile.mjs. Профіль висот: [кілометр, висота в метрах].
export const PROFILE: [number, number][] = [
${points.join(',\n')},
]
`
writeFileSync(new URL('./profile.ts', import.meta.url), text)
console.log(`profile.ts: ${points.length} точок, ${text.length} символів`)
```

Скрипт надрукував:

```text
profile.ts: 6000 точок, 95130 символів
```

Ці дев'яносто п'ять тисяч символів чисел і роблять модуль графіка важким.

### Що означає «чекати»

Коли React доходить до ледачого компонента, модуль якого ще не прийшов, він не може викликати цей компонент: функції
компонента ще немає. React зупиняє рендер цієї частини дерева. Довідник називає такий стан словом **suspend**, тобто
«призупинитися». Українською ми кажемо, що компонент **чекає**. Ледачий компонент чекає на свій модуль, а пізніше ви
побачите компоненти, які чекають на дані.

Що показати замість частини, яка чекає? Відповідь дає компонент `<Suspense>`. Він має два пропси.

- `children` містить справжній вміст. Якщо щось усередині чекає, `<Suspense>` показує замість нього запасний вміст.
- `fallback` містить **запасний вміст**, тобто те, що людина бачить, поки справжній вміст не готовий. Зазвичай це
  легкий напис, значок завантаження або сірий макет майбутнього вмісту, який називають скелетом.

Межею `<Suspense>` довідник називає саме місце в дереві, де стоїть цей компонент. Коли компонент чекає, React іде від
нього вгору деревом і шукає найближчу межу. Ця межа показує свій запасний вміст замість усього, що стоїть усередині
неї. Коли модуль приходить, React пробує відрендерити вміст межі ще раз і, якщо все готове, показує його.

### Простежимо одне завантаження

Щоб побачити кожен крок, ми поставили між React і модулем «ворота»: функція завантаження чекає, поки тест не відчинить
їх викликом `open()`. Так тест сам вирішує, коли модуль «прийде з мережі».

Файл `spa/src/lab/f2-d08/lazy.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f2-d08/lazy.test.tsx --config src/lab/f2-d08/lab.config.ts --disable-console-intercept`:

```tsx
import { act, lazy, Suspense } from 'react'
import { createRoot } from 'react-dom/client'
import { test } from 'vitest'
import { journal, note, pause } from './log'

// Прапорець каже React, що тест виконує роботу всередині act; без нього React друкує попередження.
(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true

// Ворота: модуль графіка «прийде з мережі» лише тоді, коли тест викличе open().
let open!: () => void
const gate = new Promise<void>((resolve) => (open = resolve))

const ElevationChart = lazy(async () => {
  note('React викликав load')
  await gate
  return import('./ElevationChart')
})

function Loading() {
  note('рендер Loading')
  return <p>Завантажую графік…</p>
}

function RoutePage() {
  note('рендер RoutePage')
  return (
    <main>
      <h1>Київ — Вишгород</h1>
      <Suspense fallback={<Loading />}>
        <ElevationChart />
      </Suspense>
    </main>
  )
}

test('lazy під Suspense', async () => {
  const container = document.createElement('div')
  const root = createRoot(container)
  await act(async () => root.render(<RoutePage />))
  note(`документ: ${container.textContent}`)
  await act(async () => {
    open()
    await pause(300) // чекаємо, поки модуль графіка завантажиться й React повторить рендер
  })
  note(`документ: ${container.textContent}`)
  await act(async () => root.render(<RoutePage />)) // ще один рендер сторінки
  note(`документ: ${container.textContent}`)
  console.log(journal.join('\n'))
})
```

Тест надрукував:

```text
рендер RoutePage
React викликав load
рендер Loading
документ: Київ — ВишгородЗавантажую графік…
рендер ElevationChart
документ: Київ — ВишгородНайвища точка: 235 м
рендер RoutePage
рендер ElevationChart
документ: Київ — ВишгородНайвища точка: 235 м
```

Ось ті самі події таблицею.

| Що сталося | Хто діє | Що в документі |
|------------|---------|----------------|
| перший рендер сторінки | React викликає `RoutePage`, доходить до `ElevationChart` і вперше викликає `load` | ще нічого |
| компонент чекає | React бачить, що модуля немає, і рендерить `fallback` найближчої межі, тобто `Loading` | заголовок і «Завантажую графік…» |
| модуль прийшов | обіцянка `load` завершилася, React повторює рендер вмісту межі й викликає `ElevationChart` | заголовок і графік |
| сторінку рендерять ще раз | React викликає `RoutePage` і `ElevationChart`, але `load` уже не викликає | заголовок і графік |

З виводу видно ще дві речі. Коли модуль прийшов, React не викликав `RoutePage` знову: він повторив рендер лише
вмісту межі. А при новому рендері сторінки рядка «React викликав load» немає, бо React запам'ятав результат першого
завантаження. Цей дослід працював у jsdom, а не в браузері, тому мережі тут не було: модуль імпортував сам Vitest.

### Що показав браузер

Тепер та сама ідея на справжній сторінці. Тут графік з'являється після клацання на кнопку «Показати графік висот»:

Файл `spa/src/lab/f2-d08/LazyCase.tsx`:

```tsx
import { lazy, Suspense, useState } from 'react'

const ElevationChart = lazy(() => import('./ElevationChart'))

export function LazyCase() {
  const [shown, setShown] = useState(false)
  return (
    <main>
      <h1>Київ — Вишгород</h1>
      <button id="show" onClick={() => setShown(true)}>
        Показати графік висот
      </button>
      {shown && (
        <Suspense fallback={<p id="loading">Завантажую графік…</p>}>
          <ElevationChart />
        </Suspense>
      )}
    </main>
  )
}
```

Файл `main.tsx` передає цей компонент функції `startLab`:

Файл `spa/src/lab/f2-d08/main.tsx`:

```tsx
import { LazyCase } from './LazyCase'
import { startLab } from './start'

startLab(<LazyCase />)
```

Функцію `startLab` записано у файлі `start.tsx`. Вона створює корінь React, огортає сторінку в `<StrictMode>` і слухає
подію `error` вікна. Що роблять ця подія і параметр адреси `h=custom`, пояснять частини 3 і 4. Компонент `Page` з
файла `cases.tsx` обирає випадок за параметром `case`, а коли параметр дорівнює `chart` чи його немає, показує
сторінку з графіком:

Файл `spa/src/lab/f2-d08/start.tsx`:

```tsx
import { StrictMode, type ReactNode } from 'react'
import { createRoot, type RootOptions } from 'react-dom/client'
import { Page } from './cases'

// Параметр адреси h=custom вмикає власні обробники помилок кореня.
const params = new URLSearchParams(location.search)

// Подія error вікна: браузер надсилає її, коли помилку ніхто не перехопив.
window.addEventListener('error', (e) => console.log('[window error]', String(e.error)))

export function startLab(chart: ReactNode) {
  const options: RootOptions =
    params.get('h') === 'custom'
      ? {
          onCaughtError: (error, info) => {
            console.log('[onCaughtError]', String(error), '\n[componentStack]', info.componentStack)
          },
          onUncaughtError: (error, info) => {
            console.log('[onUncaughtError]', String(error), '\n[componentStack]', info.componentStack)
          },
        }
      : {}

  createRoot(document.getElementById('root')!, options).render(
    <StrictMode>
      <Page chart={chart} />
    </StrictMode>,
  )
}
```

Повний файл `cases.tsx` стоїть у частині 3, бо його випадки беруть межу помилок, якої ви ще не писали. Щоб запустити
сторінку вже зараз, збережіть короткий тимчасовий варіант:

Файл `spa/src/lab/f2-d08/cases.tsx`, тимчасовий, лише для частини 1:

```tsx
import type { ReactNode } from 'react'

// У частині 1 сторінка досліду має один випадок: графік. Решту випадків додасть повний файл із частини 3.
export function Page({ chart }: { chart: ReactNode }) {
  return chart
}
```

З ним ваші файли будуть на кілька кілобайтів легшими за наші: у нашій перевірці головний файл важив 220.79 kB замість
224.33. Тепер виконайте команди з початку лекції в такому порядку. Спершу зберіть обидві сторінки двома командами
`vite build`. Потім у трьох окремих терміналах запустіть сервер розробки й два сервери `vite preview`, а в четвертому
Chrome. Скрипти `run.mjs` і `fcp.mjs`, які стоять нижче, виконуйте в п'ятому, коли сервери вже надрукували свої
адреси. Кожен сервер і Chrome зупиняють клавішами Ctrl+C.

Збірка цієї сторінки командою з теки `spa`

```bash
npx vite build src/lab/f2-d08 --config src/lab/f2-d08/lab.config.ts --outDir dist-lazy
```

дала вже два JS-файли замість одного:

```text
src/lab/f2-d08/dist-lazy/index.html                           0.11 kB │ gzip:  0.12 kB
src/lab/f2-d08/dist-lazy/assets/ElevationChart-B5Z8sk4V.js   81.60 kB │ gzip: 23.01 kB
src/lab/f2-d08/dist-lazy/assets/index-D_Xjr-p1.js           224.33 kB │ gzip: 70.66 kB
```

Головний файл став легшим на 80 кілобайтів, а модуль графіка разом із профілем висот пішов в окремий чанк.

Скрипт досліду відкривав сторінку в безголовому Chrome, уповільнював мережу командою протоколу
`Network.emulateNetworkConditions` із затримкою 400 мс на кожен запит і пропускною здатністю 200 000 байтів на
секунду, а потім клацав на кнопку. Він записував кожен запит до файла графіка і кожну зміну тексту сторінки. Скрипт
складається з двох файлів. Перший, `cdp.mjs`, є маленьким клієнтом протоколу: він відкриває вкладку, виконує код на
сторінці й клацає мишею:

Файл `spa/src/lab/f2-d08/cdp.mjs`:

```js
// Мінімальний клієнт протоколу інструментів розробника для скриптів цієї лабораторії.
// Chrome треба запустити заздалегідь, наприклад: google-chrome --headless=new --remote-debugging-port=9222
export const port = process.env.CDP_PORT ?? '9222'
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms))

// Відкриває нову порожню вкладку й повертає функції для роботи з нею.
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
  // send надсилає браузеру команду протоколу й чекає відповіді.
  const send = (method, params = {}) => new Promise((r) => { pending.set(++id, r); ws.send(JSON.stringify({ id, method, params })) })
  const close = async () => { ws.close(); await fetch(`http://127.0.0.1:${port}/json/close/${target.id}`) }
  return { send, close, on: (f) => listeners.push(f) }
}

// Виконує рядок коду на сторінці й повертає результат.
export const evaluate = async (page, expression) =>
  (await page.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result.value

// Відкриває адресу й чекає події load сторінки.
export async function navigate(page, url) {
  const loaded = new Promise((r) => page.on((m) => m.method === 'Page.loadEventFired' && r()))
  await page.send('Page.navigate', { url })
  await loaded
}

// Справжнє клацання миші по центру елемента.
export async function click(page, selector) {
  const box = await evaluate(page, `(() => { const r = document.querySelector(${JSON.stringify(selector)}).getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 } })()`)
  await page.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: box.x, y: box.y, button: 'left', clickCount: 1 })
  await page.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: box.x, y: box.y, button: 'left', clickCount: 1 })
}

export const browserName = async () => (await (await fetch(`http://127.0.0.1:${port}/json/version`)).json()).Browser
```

Другий, `run.mjs`, відкриває сторінку з потрібним випадком і друкує все, що побачив:

Файл `spa/src/lab/f2-d08/run.mjs`:

```js
// Відкриває сторінку лабораторії й друкує все, що потрапило в консоль, і текст сторінки наприкінці.
// Виклик: node run.mjs АДРЕСА ВИПАДОК [custom], наприклад: node src/lab/f2-d08/run.mjs http://localhost:5281 click custom
// Випадки: chart, boundary, noboundary, click, timer. Слово custom вмикає власні обробники кореня (h=custom).
import { click, evaluate, navigate, openTab, sleep } from './cdp.mjs'

const [base, kind, handlers] = process.argv.slice(2)
const url = `${base}/?case=${kind}${handlers === 'custom' ? '&h=custom' : ''}`
const page = await openTab()
const out = []
const t0 = Date.now()

// Підставляє аргументи в шаблони %o і %s так, як це робить консоль Chrome.
const text = (a) => (a.type === 'string' ? a.value : (a.description ?? String(a.value)))
// Прибирає зі стека рядки, що ведуть у node_modules, тобто у вихідний код React.
const short = (s) => s.split('\n').filter((l) => !l.includes('node_modules')).join('\n')
function format(args) {
  if (args[0]?.type !== 'string' || !/%[os]/.test(args[0].value)) return args.map((a) => short(text(a))).join(' ')
  let i = 1
  const head = args[0].value.replace(/%[os]/g, () => short(text(args[i++] ?? { type: 'string', value: '' })))
  return [head, ...args.slice(i).map((a) => short(text(a)))].join(' ')
}

// Службові рядки Vite і пораду встановити React DevTools пропускаємо: вони є на кожній сторінці розробки.
const service = (line) => line.startsWith('console.debug: [vite]') || line.includes('Download the React DevTools')

page.on((m) => {
  if (m.method === 'Runtime.consoleAPICalled') {
    const line = `console.${m.params.type}: ${format(m.params.args)}`
    if (!service(line)) out.push(line)
  }
  if (m.method === 'Runtime.exceptionThrown') {
    const d = m.params.exceptionDetails
    out.push(`exception: ${d.text} ${(d.exception?.description ?? '').split('\n')[0]}`)
  }
  // Кожен запит, у шляху якого є ElevationChart чи profile, потрапляє в журнал з часом від початку скрипта.
  if (m.method === 'Network.requestWillBeSent') {
    const u = new URL(m.params.request.url)
    if (/ElevationChart|profile/.test(u.pathname)) out.push(`мережа +${Date.now() - t0} мс: ${u.pathname}`)
  }
})
await page.send('Runtime.enable')
await page.send('Page.enable')
await page.send('Network.enable')

if (kind === 'chart') {
  // Повільна мережа: 400 мс затримки на кожен запит і 200 000 байтів на секунду.
  await page.send('Network.setCacheDisabled', { cacheDisabled: true })
  await page.send('Network.emulateNetworkConditions', { offline: false, latency: 400, downloadThroughput: 200000, uploadThroughput: 200000 })
}
await navigate(page, url)
await sleep(300)
const root = () => evaluate(page, `document.getElementById('root').textContent`)

if (kind === 'chart') {
  out.push(`до клацання: ${await root()}`)
  // Спостерігач змін DOM записує текст сторінки щоразу, коли він змінився, з часом від клацання.
  await evaluate(page, `window.__seen = []; new MutationObserver(() => {
    const t = document.getElementById('root').textContent
    if (window.__seen.at(-1)?.t !== t) window.__seen.push({ t, at: performance.now() })
  }).observe(document.getElementById('root'), { subtree: true, childList: true, characterData: true })`)
  out.push(`клацання +${Date.now() - t0} мс`)
  const clickedAt = await evaluate(page, 'performance.now()')
  await click(page, '#show')
  await sleep(5000)
  for (const s of await evaluate(page, 'window.__seen')) {
    out.push(`документ через ${Math.round(s.at - clickedAt)} мс після клацання: ${s.t}`)
  }
} else {
  if (kind === 'click') await click(page, '#export')
  await sleep(500)
  out.push(`документ наприкінці: "${await root()}"`)
}
console.log(out.join('\n'))
await page.close()
```

Продакшн-збірка, відкрита через `vite preview`, на команду `node src/lab/f2-d08/run.mjs http://localhost:5282 chart` з теки
`spa` надрукувала:

```text
до клацання: Київ — ВишгородПоказати графік висот
клацання +1520 мс
мережа +1533 мс: /assets/ElevationChart-B5Z8sk4V.js
документ через 11 мс після клацання: Київ — ВишгородПоказати графік висотЗавантажую графік…
документ через 538 мс після клацання: Київ — ВишгородПоказати графік висотНайвища точка: 235 м
```

Сервер розробки з тими самими налаштуваннями мережі на команду `node src/lab/f2-d08/run.mjs http://localhost:5281 chart`
надрукував:

```text
до клацання: Київ — ВишгородПоказати графік висот
клацання +20369 мс
мережа +20388 мс: /ElevationChart.tsx
мережа +20821 мс: /profile.ts
документ через 16 мс після клацання: Київ — ВишгородПоказати графік висотЗавантажую графік…
документ через 2832 мс після клацання: Київ — ВишгородПоказати графік висотНайвища точка: 235 м
```

Сторінка зі звичайним імпортом на команду `node src/lab/f2-d08/run.mjs http://localhost:5283 chart` надрукувала:

```text
до клацання: Київ — ВишгородПоказати графік висот
клацання +1620 мс
документ через 16 мс після клацання: Київ — ВишгородПоказати графік висотНайвища точка: 235 м
```

Розберімо, що це означає.

- **Код графіка не завантажувався, поки людина не клацнула.** Перший запит до файла графіка пішов через 13 мс після
  клацання, а до клацання запитів не було.
- **Запасний вміст з'явився одразу.** Через 11 мс у збірці й через 16 мс на сервері розробки сторінка вже показувала
  «Завантажую графік…».
- **Продакшн-збірка і сервер розробки поводяться по-різному.** Збірка віддала графік одним файлом, і він з'явився
  через 538 мс. Сервер розробки віддає кожен модуль окремим запитом: браузер спершу отримав `ElevationChart.tsx`,
  побачив у ньому імпорт `profile.ts` і лише тоді попросив другий файл. Тому графік з'явився через 2832 мс. Навіть сама
  сторінка розробки відкривалася на такій мережі понад 20 секунд: скрипт клацнув лише на 20 369-й мілісекунді, бо
  сервер розробки віддає нестиснутий React багатьма окремими запитами. Ці часи нічого не кажуть про вашу збірку, і
  поміряти виграш від `lazy` у режимі розробки не можна.
- **Без `lazy` чекати після клацання не треба.** Сторінка зі звичайним імпортом показала графік через 16 мс після
  клацання й без запасного вмісту, бо код графіка прийшов разом із головним файлом.

Головне правило фази каже, що оптимізацію спершу міряють. Ми поміряли **FCP**, тобто момент, коли браузер уперше
намалював текст сторінки, для обох збірок. Скрипт `fcp.mjs` відкривав сторінку п'ять разів, щоразу в новій вкладці з
вимкненим кешем і тим самим уповільненням мережі, а потім читав запис `first-contentful-paint`. Другий аргумент скрипта
задає уповільнення процесора:

Файл `spa/src/lab/f2-d08/fcp.mjs`:

```js
// Міряє FCP сторінки п'ять разів, щоразу в новій вкладці з вимкненим кешем і повільною мережею.
// Виклик: node fcp.mjs АДРЕСА [УПОВІЛЬНЕННЯ_ПРОЦЕСОРА], наприклад:
//   node src/lab/f2-d08/fcp.mjs "http://localhost:5282/?case=chart" 4
import { evaluate, navigate, openTab, sleep } from './cdp.mjs'

const [url, cpu = '1'] = process.argv.slice(2)
const runs = []
for (let i = 0; i < 5; i++) {
  const page = await openTab()
  await page.send('Page.enable')
  await page.send('Network.enable')
  await page.send('Network.setCacheDisabled', { cacheDisabled: true })
  await page.send('Network.emulateNetworkConditions', { offline: false, latency: 400, downloadThroughput: 200000, uploadThroughput: 200000 })
  // Уповільнення процесора: 1 означає звичайну швидкість, 4 означає «учетверо повільніше».
  await page.send('Emulation.setCPUThrottlingRate', { rate: Number(cpu) })
  await navigate(page, url)
  await sleep(500)
  const fcp = await evaluate(page, `performance.getEntriesByName('first-contentful-paint')[0]?.startTime ?? null`)
  runs.push(Math.round(fcp))
  await page.close()
}
const sorted = [...runs].sort((a, b) => a - b)
console.log(`${url} | процесор ×${cpu} | FCP, мс: ${sorted.join(' ')} | медіана ${sorted[2]}`)
```

Чотири команди з теки `spa` поміряли обидві збірки, спершу зі звичайною швидкістю процесора, потім з учетверо
повільнішим:

```bash
node src/lab/f2-d08/fcp.mjs "http://localhost:5283/?case=chart" 1
node src/lab/f2-d08/fcp.mjs "http://localhost:5282/?case=chart" 1
node src/lab/f2-d08/fcp.mjs "http://localhost:5283/?case=chart" 4
node src/lab/f2-d08/fcp.mjs "http://localhost:5282/?case=chart" 4
```

Вони надрукували:

```text
http://localhost:5283/?case=chart | процесор ×1 | FCP, мс: 1300 1304 1304 1304 1308 | медіана 1304
http://localhost:5282/?case=chart | процесор ×1 | FCP, мс: 1180 1180 1180 1192 1196 | медіана 1180
http://localhost:5283/?case=chart | процесор ×4 | FCP, мс: 1348 1348 1348 1356 1376 | медіана 1348
http://localhost:5282/?case=chart | процесор ×4 | FCP, мс: 1232 1232 1236 1240 1244 | медіана 1236
```

Порт 5283 належить сторінці зі звичайним імпортом, порт 5282 сторінці з `lazy`. Отже, на повільній мережі сторінка з
лінивим графіком малюється приблизно на 120 мс раніше: на 124 мс зі звичайним процесором і на 112 мс з повільним.
Платою за це є пів секунди очікування графіка після клацання. Сервер `vite preview` стискає файли JavaScript методом
gzip, перш ніж віддати їх браузеру, тому мережею йшли байти з другої колонки звіту збірки, тієї, що позначена `gzip`.
Ця різниця сходиться з FCP: головний файл з лінивим графіком легший майже на 23 кБ після стиснення, 70.66 проти 93.31,
а за швидкості 200 000 байтів на секунду 23 кБ передаються приблизно за 113 мс.

Такий виграш вартий зусиль, лише якщо важкий модуль потрібен не всім і не одразу. Компонент, який видно на кожному
відкритті сторінки, ледачим робити немає сенсу: людина однаково чекатиме його, тільки тепер ще й через окремий запит.

## Що винести з частини 1

- `lazy` приймає функцію з динамічним імпортом і повертає компонент. React викликає її при першому рендері й
  запам'ятовує результат.
- Компонент, модуль якого ще не прийшов, чекає, а найближча межа `<Suspense>` показує свій `fallback`.
- Коли модуль прийшов, React повторює рендер лише вмісту межі.
- `lazy` зменшує головний файл, але виграш міряють на збірці: сервер розробки віддає модулі окремими запитами.

## Зупинка після частини 1: перевірте себе

**1. Коли React уперше викликає функцію завантаження, передану в `lazy`?**

<details><summary>Відповідь</summary>

Коли вперше рендерить ледачий компонент. Після цього він запам'ятовує обіцянку й результат і вдруге не викликає.

</details>

**2. Людина клацнула на кнопку, яка вперше показує ледачий графік. Що вона бачить, поки модуль графіка йде мережею?**

<details><summary>Відповідь</summary>

Вона бачить запасний вміст найближчої межі `<Suspense>`. У нашому замірі на продакшн-збірці напис «Завантажую графік…»
з'явився через 11 мс після клацання, а графік через 538 мс.

</details>

**3. Чому виграш від `lazy` не міряють на сервері розробки?**

<details><summary>Відповідь</summary>

Сервер розробки віддає кожен модуль окремим нестиснутим запитом. У нашому замірі графік на ньому з'явився через 2832 мс
проти 538 мс у збірці, а сама сторінка відкривалася понад 20 секунд. Ці часи нічого не кажуть про збірку, яку
отримають люди, тому міряють продакшн-збірку.

</details>

## Частина 2 з 4. Межі `<Suspense>` на сторінці

Перша частина показала, як `lazy` і `<Suspense>` відкладають код графіка і що людина бачить, поки він іде мережею. Ця
частина пояснює, що ще змушує межу чекати, де ставити межі і що стається з уже показаним вмістом, коли він знову
починає чекати.

## Як поводиться межа `<Suspense>`

### Що ще змушує межу чекати

Сторінка `<Suspense>` має розділ `What activates a Suspense boundary`, тобто перелік того, що змушує межу чекати.
Сьогодні вам знадобляться перші два пункти.

- **Код ледачого компонента.** Це те, що ви щойно бачили.
- **Обіцянка, яку компонент читає функцією `use`.** Функція `use` з React 19 читає значення обіцянки просто під час
  рендеру. Поки обіцянка не завершилася, компонент чекає. Бібліотеки даних, які довідник називає Suspense-enabled,
  тобто «вміють чекати разом із Suspense», роблять саме це: тримають кеш обіцянок і викликають `use`.

Ось приклад з довідника, де компонент альбомів читає дані через `use`. Він ілюструє, як виглядає таке читання, а не
те, як завантажувати дані у вашому застосунку. Розбір читання запускає цей приклад повністю й показує, що він друкує.

Уривок, окремо не запускається:

```js
// Albums.js, приклад зі сторінки <Suspense>
import { use } from 'react';
import { fetchData } from './data.js';

export default function Albums({ artistId }) {
  const albums = use(fetchData(`/${artistId}/albums`));
  return (
    <ul>
      {albums.map(album => (
        <li key={album.id}>
          {album.title} ({album.year})
        </li>
      ))}
    </ul>
  );
}
```

Функція `fetchData` у прикладі зберігає обіцянку в `Map` за адресою, тому на кожному рендері `use` отримує ту саму
обіцянку. Сторінка `use` попереджає, що обіцянка, створена просто під час рендеру, щоразу нова, і тоді запасний вміст
показується знову й знову.

Решта пунктів переліку стосується таблиць стилів із пропсом `precedence`, серверного рендеру, шрифтів і зображень під
час анімацій. Їх ви зустрінете у фазі 4.

Важливо й те, чого в переліку немає. Перше застереження сторінки каже, що `<Suspense>` не помічає запитів, зроблених в
ефекті чи в обробнику події. На сторінці є приклад, де альбоми завантажуються в `useEffect`. Ось його частина з
ефектом.

Уривок, окремо не запускається:

```js
// EffectAlbums.js, приклад зі сторінки <Suspense>
useEffect(() => {
  let active = true;
  fetchData(`/${artistId}/albums`).then(result => {
    if (active) {
      setAlbums(result);
    }
  });
  return () => {
    active = false;
  };
}, [artistId]);

// Suspense can't see this fetch, so its fallback never
// shows. The list stays empty until the data arrives.
```

Коментар наприкінці каже, що межа не бачить цього запиту, тому запасний вміст не з'являється, а список лишається
порожнім, поки дані не прийдуть. Компонент тут нічого не чекає: він рендериться одразу з порожнім масивом. Розбір
читання запускає й цей приклад: одразу після клацання на сторінці стоїть лише заголовок, без напису «Loading...». Отже,
`<Suspense>` не замінює станів «завантаження» з лекції «Стан як набір станів екрана», якщо дані приходять через ефект.

### Де ставити межі

Межа `<Suspense>` діє на все, що стоїть усередині неї, як на одне ціле. Розділ `Revealing content together at once`
пояснює це так: якщо всередині межі чекає хоч один компонент, запасний вміст заміщує всіх, а коли все готове, усе
з'являється разом. Якщо частина має з'являтися окремо, їй дають власну межу. Розділ `Revealing nested content as it
loads` показує вкладені межі.

Уривок, окремо не запускається:

```js
// приклад зі сторінки <Suspense>
<Suspense fallback={<BigSpinner />}>
  <Biography />
  <Suspense fallback={<AlbumsGlimmer />}>
    <Panel>
      <Albums />
    </Panel>
  </Suspense>
</Suspense>
```

Поки біографія не готова, зовнішній запасний вміст `BigSpinner` закриває все. Коли біографія готова, вона
з'являється, а на місці альбомів стоїть внутрішній запасний вміст `AlbumsGlimmer`, доки не прийдуть альбоми.

Сторінка радить не ставити межу навколо кожного компонента. Межі мають відповідати тому порядку появи частин, який ви
хочете показати людині, а не структурі файлів. Застереження сторінки додають, що React показує готовий вміст не
частіше ніж раз на 300 мс, і відлік іде від попереднього показу. Тому межі, які стали готовими майже одночасно,
з'являються разом. Одна межа теж чекає: у практиці цієї частини файл звіту приходив через 15–28 мс після клацання, а
таблиця з'являлася через 303–305 мс, бо попереднім показом був напис «Завантажую звіт…».

### Коли вміст уже показано

Лекції «Пакетування оновлень» та «`useTransition` і перший замір INP» обіцяли пояснити одне явище, і тепер можна
це зробити. Уявіть вкладки «Карта» та «Фото», кожна в окремому лінивому модулі, під однією межею. Карта вже показана.
Людина перемикається на фото, а модуль фото ще не прийшов. Що має бачити людина: стару карту чи запасний вміст?

Ми зробили кнопку «Карта» і три кнопки, які перемикають вкладку на фото по-різному. Модуль фото знову стоїть за
воротами, а тест натискає кнопки по черзі й друкує кожен абзац документа. Абзац, схований стилем, тест позначає словом
«[сховано]». Функцію `flushSync` дає пакет `react-dom`, як показала лекція «Пакетування оновлень»:

Файл `spa/src/lab/f2-d08/tabs.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f2-d08/tabs.test.tsx --config src/lab/f2-d08/lab.config.ts --disable-console-intercept`:

```tsx
import { act, lazy, startTransition, Suspense, useState } from 'react'
import { flushSync } from 'react-dom'
import { createRoot } from 'react-dom/client'
import { test } from 'vitest'
import { journal, note, pause } from './log'

// Прапорець каже React, що тест виконує роботу всередині act; без нього React друкує попередження.
(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true

type Tab = 'map' | 'photos'

function MapTab() {
  return <p>Вкладка: карта</p>
}

// Ворота: модуль вкладки фото «прийде з мережі» лише тоді, коли тест викличе open().
let open!: () => void
const gate = new Promise<void>((resolve) => (open = resolve))

const PhotosTab = lazy(async () => {
  note('React викликав load вкладки фото')
  await gate
  return { default: () => <p>Вкладка: фото</p> }
})

function Tabs() {
  const [tab, setTab] = useState<Tab>('map')
  return (
    <>
      <button id="map" onClick={() => setTab('map')}>Карта</button>
      <button id="photos-urgent" onClick={() => setTab('photos')}>Фото</button>
      <button id="photos-transition" onClick={() => startTransition(() => setTab('photos'))}>
        Фото в переході
      </button>
      <button id="photos-sync" onClick={() => flushSync(() => setTab('photos'))}>
        Фото через flushSync
      </button>
      <Suspense fallback={<p>Завантажую вкладку…</p>}>{tab === 'map' ? <MapTab /> : <PhotosTab />}</Suspense>
    </>
  )
}

test('показаний вміст і запасний', async () => {
  const container = document.createElement('div')
  const root = createRoot(container)
  // Абзац, схований стилем, позначаємо словом «[сховано]».
  const shown = () =>
    [...container.querySelectorAll('p')]
      .map((p) => (p.style.display ? `[сховано] ${p.textContent}` : p.textContent))
      .join(' + ')
  const click = (id: string) => act(async () => container.querySelector<HTMLButtonElement>(`#${id}`)!.click())

  await act(async () => root.render(<Tabs />))
  note(`перший показ: ${shown()}`)
  await click('photos-transition')
  note(`фото в переході: ${shown()}`)
  await click('map')
  await click('photos-urgent')
  note(`фото терміново: ${shown()}`)
  note(`розмітка: ${container.innerHTML.replace(/<button.*<\/button>/, '')}`)
  await click('map')
  note(`назад до карти: ${shown()}`)
  await click('photos-sync')
  note(`фото через flushSync: ${shown()}`)
  await act(async () => {
    open()
    await pause(50)
  })
  note(`модуль прийшов: ${shown()}`)
  console.log(journal.join('\n'))
})
```

Vitest у jsdom надрукував:

```text
перший показ: Вкладка: карта
React викликав load вкладки фото
фото в переході: Вкладка: карта
фото терміново: [сховано] Вкладка: карта + Завантажую вкладку…
розмітка: <p style="display: none !important;">Вкладка: карта</p><p>Завантажую вкладку…</p>
назад до карти: Вкладка: карта
фото через flushSync: [сховано] Вкладка: карта + Завантажую вкладку…
модуль прийшов: Вкладка: фото
```

Рядки читаються так.

- **У переході карта лишилася на екрані.** Оновлення в `startTransition` нетермінове, тому React може почекати модуля,
  не ховаючи того, що людина вже бачить. Розділ `Preventing already revealed content from hiding` сторінки
  `<Suspense>` описує саме це.
- **Термінове оновлення сховало карту.** Звичайний виклик `setTab` терміновий, а React не відкладає термінового
  рендеру. Тому межа показала запасний вміст. Розмітка показує цікаву річ: React не видалив абзац карти з документа, а
  сховав його стилем `display: none !important`. Коли тест після цього натиснув «Карта», журнал показав рядок `назад
  до карти: Вкладка: карта` без позначки «[сховано]»: React просто зняв стиль, бо абзац увесь час лишався в документі.
- **`flushSync` зробив те саме, що й термінове оновлення.** Лекція «Пакетування оновлень» показала, що `flushSync`
  змушує React виконати оновлення негайно. Негайне оновлення не можна відкласти, тому застереження довідника
  `flushSync` і каже, що ця функція може змусити межу показати запасний вміст.

Довідник додає ще два способи керувати цим. Перший спосіб вам знайомий з лекції «`useDeferredValue`»: якщо межа чекає
через відкладене значення, людина бачить старий вміст, а не запасний. Другий спосіб працює навпаки. Коли людина
переходить до зовсім іншого вмісту, наприклад до профілю іншої людини, старий вміст лишати не треба. Тоді межі дають
інший `key`, і React вважає її новою межею, тож показує запасний вміст. Як `key` скидає стан, пояснила лекція
«Спільний стан і скидання стану».

### Ще три застереження

- **Стан не зберігається до першого показу.** Якщо частина дерева почала чекати ще до того, як її вперше показали,
  React не зберігає для неї жодного стану. Коли все готове, React рендерить її з нуля.
- **`lazy` оголошують на верхньому рівні модуля.** Розділ `Troubleshooting` сторінки `lazy` попереджає: якщо викликати
  `lazy` усередині компонента, кожен рендер створить новий тип компонента. Тоді React вважатиме його іншим компонентом
  і скидатиме весь його стан. На React 19.3.1 дослід із теорії частини 1 показав трохи іншу шкоду: стан лишився, але
  код завантажувався знову, а вже показаний вміст на цей час ховався за запасним.
- **Ефекти `useLayoutEffect` прибираються, поки вміст схований.** Так називають ефекти, які React виконує ще до того,
  як браузер намалює кадр, і ними зазвичай міряють розміри елементів. Коли React ховає вже показаний вміст, він
  виконує функції прибирання цих ефектів, а коли показує вміст знову, запускає ефекти заново. Так код, який міряє
  розміри, не міряє схованого елемента.

## Що винести з частини 2

- Межу активують ледачий код і обіцянка, прочитана функцією `use`. Запит в ефекті межа не помічає.
- Усе всередині однієї межі з'являється разом. Частині, яка має з'являтися окремо, дають власну вкладену межу.
- Термінове оновлення чи `flushSync` ховає вже показаний вміст за запасним, а перехід лишає старий вміст на екрані.

## Зупинка після частини 2: перевірте себе

**1. Біографія й альбоми стоять в одній межі `<Suspense>`. Біографія вже готова, а альбоми ще вантажаться. Що бачить
людина і як показати біографію раніше?**

<details><summary>Відповідь</summary>

Людина бачить запасний вміст межі замість обох частин, бо межа діє на все всередині неї як на одне ціле. Щоб біографія
з'явилася раніше, альбоми ставлять у власну вкладену межу з окремим запасним вмістом.

</details>

**2. Компонент завантажує альбоми в `useEffect` і стоїть усередині `<Suspense>`. Чи покаже межа запасний вміст?**

<details><summary>Відповідь</summary>

Ні. `<Suspense>` не помічає запитів в ефекті, тому компонент одразу рендериться з порожнім списком.

</details>

**3. Карта вже показана, а людина перемикає вкладку на фото, модуль якого ще йде. Як не сховати карту?**

<details><summary>Відповідь</summary>

Перемкнути вкладку в `startTransition`. Перехід нетерміновий, тому React чекає модуля, не ховаючи того, що вже на
екрані.

</details>

## Частина 3 з 4. Межа помилок

Перші дві частини розв'язали неприємність із кодом графіка. Тепер друга: помилка в одному рядку списку прибирає з
екрана всю сторінку. Компонент, який її ловить, React досі дає записати лише класом, тому частина починає з класів
JavaScript у тому обсязі, який для цього потрібен.

Перш ніж читати далі, відкрийте теорію цієї частини й запишіть свою відповідь на загадку «Два клацання в кінозалі».
Усе потрібне для неї сказано в її умові, а розділ «Що межа не ловить» нижче вже називає відповідь.

## Клас, без якого не обійтися

Сторінка `Component` каже прямо: компонент, який ловить помилки рендеру, написати функцією поки що не можна. Класів ви
в React ще не писали, а лекція «Значення й посилання» згадала їх лише побіжно, тому почнемо з самої мови.

### Клас у JavaScript у потрібному обсязі

**Клас** є шаблоном, за яким оператор `new` створює об'єкти з однаковими полями й методами. Ось лічильник кілометрів
велосипеда. Його файл складається з двох шматків: збережіть цей шматок першим, а другий, який стоїть нижче, допишіть
під ним у той самий файл:

Частина файла `spa/src/lab/f2-d08/classes.mjs`, окремо не запускається:

```js
class Odometer {
  km = 0 // поле класу: у кожного об'єкта своє

  constructor(owner) {
    this.owner = owner // this тут означає об'єкт, який створює new
  }

  ride(distance) {
    this.km += distance // метод бачить свій об'єкт через this
    return this.km
  }

  static fromTrip(owner, trips) {
    // статичний метод належить самому класу, а не об'єктам
    const o = new Odometer(owner)
    for (const t of trips) o.ride(t)
    return o
  }
}

const mine = new Odometer('Оля')
mine.ride(12.5)
mine.ride(9.4)
const yours = Odometer.fromTrip('Петро', [24.1])
console.log(mine.owner, mine.km, '|', yours.owner, yours.km)
console.log('ride у прототипі:', typeof Odometer.prototype.ride, '| fromTrip у класі:', typeof Odometer.fromTrip)
console.log('fromTrip в об’єкта:', typeof mine.fromTrip)
```

Весь файл запускає команда `node src/lab/f2-d08/classes.mjs` з теки `spa`. Ця частина надрукувала перші три рядки:

```text
Оля 21.9 | Петро 24.1
ride у прототипі: function | fromTrip у класі: function
fromTrip в об’єкта: undefined
```

Розберімо рядок за рядком.

- `class Odometer { ... }` оголошує клас. Усередині фігурних дужок стоять поля й методи, без ком між ними.
- `km = 0` є **полем класу**. Кожен об'єкт, створений через `new`, отримує власне поле `km` зі значенням 0.
- `constructor(owner)` є функцією, яку `new Odometer('Оля')` викликає першою. Слово **`this`** усередині означає
  об'єкт, що зараз створюється, тому `this.owner = owner` записує в нього поле.
- `ride(distance)` є **методом**. Метод записано без слова `function`. Коли ви викликаєте `mine.ride(12.5)`, `this`
  усередині дорівнює `mine`. Тому `mine.km` після двох поїздок дорівнює 21.9, а `yours.km` має своє окреме значення.
- `static fromTrip(...)` є **статичним методом**. Він належить самому класу: його викликають як `Odometer.fromTrip`, а
  в об'єкта `mine` такого методу немає, і тому `typeof mine.fromTrip` дає `undefined`.

Друга частина того самого файла показує, як один клас продовжує інший. Вона надрукувала останні два рядки виводу:

Частина файла `spa/src/lab/f2-d08/classes.mjs`, окремо не запускається:

```js
// extends: новий клас бере все від старого й додає своє. super(...) викликає конструктор батька.
class EbikeOdometer extends Odometer {
  battery = 100

  constructor(owner, capacityKm) {
    super(owner) // до цього рядка this ще не можна чіпати
    this.capacityKm = capacityKm
  }

  ride(distance) {
    this.battery -= (distance / this.capacityKm) * 100
    return super.ride(distance) // метод батька
  }
}

const e = new EbikeOdometer('Ліна', 80)
e.ride(20)
console.log(e.owner, e.km, Math.round(e.battery) + '%', e instanceof Odometer)

// Метод, відірваний від об'єкта, губить this.
const ride = mine.ride
try {
  ride(1)
} catch (err) {
  console.log('відірваний метод:', err.constructor.name, err.message)
}
```

```text
Ліна 20 75% true
відірваний метод: TypeError Cannot read properties of undefined (reading 'km')
```

- `extends Odometer` означає, що `EbikeOdometer` отримує всі поля й методи `Odometer` і може додати свої. Такий
  зв'язок називають **наслідуванням**, а `Odometer` тут є батьківським класом.
- `super(owner)` викликає конструктор батька. У класі з `extends` цей виклик має стояти перед будь-яким звертанням до
  `this`, інакше JavaScript кине помилку.
- `super.ride(distance)` викликає метод батька, коли власний метод має те саме ім'я.
- Останній приклад показує пастку. Коли метод забрали з об'єкта й викликали окремо, `this` усередині вже не вказує
  на об'єкт і дорівнює `undefined`. Тому в класах React обробники подій пишуть як поле зі стрілковою функцією, яка
  запам'ятовує `this` свого об'єкта. Межі помилок обробники зазвичай не потрібні, але ви побачите такий запис у
  прикладах `setState`.

### Компонент-клас у React

React має вбудований клас `Component`. Ваш клас компонента продовжує його через `extends` і має метод `render`, який
повертає JSX. Сторінка `Component` показує найпростіший приклад.

Уривок, окремо не запускається:

```js
// приклад зі сторінки Component
import { Component } from 'react';

class Greeting extends Component {
  render() {
    return <h1>Hello, {this.props.name}!</h1>;
  }
}
```

У функції-компоненті пропси приходять аргументом, а в класі вони лежать у полі `this.props`. Стан класу лежить у полі
`this.state`, яке має бути об'єктом, а змінюють його методом `this.setState`. Хуки, тобто функції на `use`, у класах
не працюють. Метод `render` має бути чистим, як і функція-компонент: React може викликати його будь-коли й скільки
завгодно разів. Сторінка `Component` радить писати нові компоненти функціями. Межа помилок є винятком, і в курсі це
єдине місце, де вам потрібен клас.

У TypeScript клас `Component` приймає два параметри типу: пропси і стан. Запис `class X extends Component<Props,
State>` каже компілятору, які поля мають `this.props` і `this.state`. Як працюють параметри типу, пояснила лекція
«TypeScript: дженерики».

## Межа помилок

### Що робить межа

**Межа помилок** є компонентом-класом, який ловить помилки, кинуті під час рендеру його нащадків, і показує замість
них запасний екран. Нащадками тут називають усі компоненти всередині межі, хоч би як глибоко вони стояли. Межа
ловить помилки лише нижче себе, а частини сторінки поза нею живуть далі.

Межа має два методи, які відрізняють її від звичайного класу.

- **`static getDerivedStateFromError(error)`.** React викликає цей статичний метод, коли нащадок кинув помилку під час
  рендеру. Метод отримує кинуте значення й повертає новий стан межі, після якого її `render` покаже запасний екран.
  Довідник вимагає, щоб цей метод був чистою функцією: жодних запитів, жодного запису в журнал.
- **`componentDidCatch(error, info)`.** React викликає цей метод після того, як межа вже показала запасний екран.
  Тут дозволено побічні дії, наприклад надіслати звіт збирачу помилок. Об'єкт `info` має поле `componentStack`.

Обидва методи отримують `error`. Довідник нагадує, що JavaScript дозволяє кинути будь-що, навіть рядок чи `null`, тому
`error` не завжди є об'єктом `Error`. Через це в TypeScript його тип `unknown`, і перш ніж читати `error.message`,
його звужують перевіркою `error instanceof Error`.

Ось приклад межі зі сторінки `Component`, розділ `Catching rendering errors with an Error Boundary`. Розбір читання
запускає його й показує, що він друкує.

Уривок, окремо не запускається:

```js
// приклад зі сторінки Component
import * as React from 'react';

class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(error) {
    // Update state so the next render will show the fallback UI.
    return { hasError: true };
  }

  componentDidCatch(error, info) {
    logErrorToMyService(
      error,
      // Example "componentStack":
      //   in ComponentThatThrows (created by App)
      //   in ErrorBoundary (created by App)
      //   in div (created by App)
      //   in App
      info.componentStack,
      // Warning: `captureOwnerStack` is not available in production.
      React.captureOwnerStack(),
    );
  }

  render() {
    if (this.state.hasError) {
      // You can render any custom fallback UI
      return this.props.fallback;
    }

    return this.props.children;
  }
}
```

Розберімо його за частинами.

- Конструктор викликає `super(props)` і задає початковий стан `{ hasError: false }`. Сучасний запис обходиться без
  конструктора: поле класу `state = { hasError: false }` робить те саме, і сторінка `Component` показує такий варіант
  у розділі про `constructor`.
- `getDerivedStateFromError` повертає `{ hasError: true }`. React зливає цей об'єкт зі станом межі, і наступний виклик
  `render` бачить `hasError`.
- `componentDidCatch` передає помилку й стек компонентів у функцію `logErrorToMyService`, якої в прикладі немає: це
  місце для вашого збирача помилок. Виклик `React.captureOwnerStack()` додає ще один вид стека, про який розповідає
  розділ «Стек компонентів і стек власників» частини 4.
- `render` повертає `this.props.fallback`, тобто запасний екран, переданий пропсом, або `this.props.children`, тобто
  звичайний вміст.

Межу ставлять навколо частини дерева так само, як `<Suspense>`.

Уривок, окремо не запускається:

```js
<ErrorBoundary fallback={<p>Something went wrong</p>}>
  <Profile />
</ErrorBoundary>
```

Для досліду ми написали власну межу на TypeScript. Вона робить те саме, але ще записує кожен виклик у журнал досліду:

Файл `spa/src/lab/f2-d08/RouteErrorBoundary.tsx`:

```tsx
import { Component, type ErrorInfo, type ReactNode } from 'react'
import { note } from './log'

type Props = { fallback: ReactNode; children: ReactNode }
type State = { hasError: boolean }

export class RouteErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false }

  static getDerivedStateFromError(error: unknown): State {
    note(`getDerivedStateFromError: ${String(error)}`) // лише для досліду: справжній метод має бути чистим
    return { hasError: true }
  }

  componentDidCatch(error: unknown, info: ErrorInfo) {
    note(`componentDidCatch: ${String(error)}`)
    note(`componentStack:${info.componentStack}`)
  }

  render() {
    note(`рендер RouteErrorBoundary, hasError=${this.state.hasError}`)
    if (this.state.hasError) return this.props.fallback
    return this.props.children
  }
}
```

Тип `ErrorInfo` з пакета `react` описує другий аргумент `componentDidCatch`. Тип `ReactNode` означає будь-що, що можна
відрендерити: JSX, рядок, число чи `null`. Виклик `note` у `getDerivedStateFromError` порушує вимогу чистоти, і ми
зробили це лише заради журналу. Лінтер шаблону цей файл пропустив без зауважень.

### Простежимо одну помилку

Досліди без браузера, які показує ця частина, а з ними й «помилка без межі» з частини 1 та кілька дослідів частини 4,
лежать в одному файлі `errors.test.tsx`. Далі лекція показує його шматками, а повний файл схований тут. Збережіть його
разом із файлом `TryCatchPage.tsx` з розділу «`try/catch`: де він працює, а де ні», бо тест імпортує і його. Номери
рядків у стеках у вас можуть відрізнятися від наших на один.

<details><summary>Повний файл errors.test.tsx для запуску</summary>

Файл `spa/src/lab/f2-d08/errors.test.tsx`:

```tsx
/// <reference types="node" />
import { act, lazy, Suspense, useEffect, useState, useTransition, type ErrorInfo, type ReactNode } from 'react'
import { createRoot, type RootOptions } from 'react-dom/client'
import { beforeEach, test } from 'vitest'
import { journal, note } from './log'
import { BROKEN_STOPS, STOPS, type Stop } from './route'
import { RouteErrorBoundary } from './RouteErrorBoundary'
import { StopList } from './StopList'
import { TryCatchPage } from './TryCatchPage'

// Прапорець каже React, що тест виконує роботу всередині act; без нього React друкує попередження.
(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true

// Склеює рядки стека компонентів через косу риску, щоб вони вмістилися в один рядок журналу.
const stack = (info: ErrorInfo) =>
  (info.componentStack ?? '')
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)
    .join(' / ')

// Обробники помилок кореня. Що вони роблять, пояснює частина 4 лекції.
const rootOptions: RootOptions = {
  onCaughtError: (error, info) => note(`onCaughtError: ${String(error)} | стек: ${stack(info)}`),
  onUncaughtError: (error, info) => note(`onUncaughtError: ${String(error)} | стек: ${stack(info)}`),
}

// Друкує журнал, замінивши шлях до теки проєкту на «…/spa», щоб рядки не залежали від комп'ютера.
const printJournal = () => console.log(journal.join('\n').replaceAll(process.cwd(), '…/spa'))

beforeEach(() => {
  journal.length = 0
})

function Page({ stops, guarded }: { stops: Stop[]; guarded: boolean }) {
  const list = <StopList stops={stops} />
  return (
    <main>
      <h1>Київ — Вишгород</h1>
      {guarded ? (
        <RouteErrorBoundary fallback={<p>Зупинки не вдалося показати.</p>}>{list}</RouteErrorBoundary>
      ) : (
        list
      )}
    </main>
  )
}

test('помилка без межі', async () => {
  const container = document.createElement('div')
  const root = createRoot(container, rootOptions)
  await act(async () => root.render(<Page stops={STOPS} guarded={false} />))
  journal.length = 0 // журнал першого, справного рендеру нам не потрібен
  try {
    await act(async () => root.render(<Page stops={BROKEN_STOPS} guarded={false} />))
  } catch (e) {
    note(`act кинув: ${String(e)}`)
  }
  note(`документ після: "${container.textContent}", innerHTML="${container.innerHTML}"`)
  printJournal()
})

test('межа ловить помилку рендеру', async () => {
  const container = document.createElement('div')
  const root = createRoot(container, rootOptions)
  await act(async () => root.render(<Page stops={BROKEN_STOPS} guarded={true} />))
  note(`документ: ${container.textContent}`)
  printJournal()
})

function EffectThrows() {
  useEffect(() => {
    note('ефект почався')
    throw new Error('ефект: карта не підключилася')
  }, [])
  return <p>Карта</p>
}

test('помилка в ефекті', async () => {
  const container = document.createElement('div')
  const root = createRoot(container, rootOptions)
  await act(async () =>
    root.render(
      <RouteErrorBoundary fallback={<p>Карта зламалася.</p>}>
        <EffectThrows />
      </RouteErrorBoundary>,
    ),
  )
  note(`документ: ${container.textContent}`)
  printJournal()
})

function SaveButton() {
  const [isPending, startTransition] = useTransition()
  return (
    <button
      disabled={isPending}
      onClick={() =>
        startTransition(() => {
          note('функція переходу почалася')
          throw new Error('перехід: маршрут не збережено')
        })
      }
    >
      Зберегти маршрут
    </button>
  )
}

test('помилка у функції переходу', async () => {
  const container = document.createElement('div')
  const root = createRoot(container, rootOptions)
  await act(async () =>
    root.render(
      <RouteErrorBoundary fallback={<p>Збереження зламалося.</p>}>
        <SaveButton />
      </RouteErrorBoundary>,
    ),
  )
  await act(async () => container.querySelector('button')!.click())
  note(`документ: ${container.textContent}`)
  printJournal()
})

const BrokenChart = lazy(async () => {
  note('React викликав load')
  throw new TypeError('Failed to fetch dynamically imported module: /assets/ElevationChart-old.js')
})

test('відхилене завантаження lazy', async () => {
  const container = document.createElement('div')
  const root = createRoot(container, rootOptions)
  await act(async () =>
    root.render(
      <RouteErrorBoundary fallback={<p>Графік не завантажився.</p>}>
        <Suspense fallback={<p>Завантажую графік…</p>}>
          <BrokenChart />
        </Suspense>
      </RouteErrorBoundary>,
    ),
  )
  note(`документ: ${container.textContent}`)
  printJournal()
})

function Fallback(): ReactNode {
  throw new Error('запасний екран теж зламався')
}

test('запасний екран межі впав', async () => {
  const container = document.createElement('div')
  const root = createRoot(container, rootOptions)
  await act(async () =>
    root.render(
      <RouteErrorBoundary fallback={<p>Зовнішня межа: щось пішло не так.</p>}>
        <section>
          <h2>Зупинки</h2>
          <RouteErrorBoundary fallback={<Fallback />}>
            <StopList stops={BROKEN_STOPS} />
          </RouteErrorBoundary>
        </section>
      </RouteErrorBoundary>,
    ),
  )
  note(`документ: ${container.textContent}`)
  printJournal()
})

test('try/catch навколо JSX', async () => {
  const container = document.createElement('div')
  const root = createRoot(container, rootOptions)
  try {
    await act(async () => root.render(<TryCatchPage stops={BROKEN_STOPS} />))
  } catch (e) {
    note(`act кинув: ${String(e)}`)
  }
  note(`документ: "${container.textContent}"`)
  printJournal()
})

function SafeExport() {
  const [message, setMessage] = useState('')
  return (
    <>
      <button
        onClick={() => {
          try {
            throw new Error('GPX: немає координат')
          } catch (e) {
            note(`catch в обробнику: ${String(e)}`)
            setMessage('Не вдалося експортувати: у маршруті є зупинка без координат.')
          }
        }}
      >
        Експортувати GPX
      </button>
      <p>{message}</p>
    </>
  )
}

test('try/catch в обробнику', async () => {
  const container = document.createElement('div')
  const root = createRoot(container, rootOptions)
  await act(async () => root.render(<SafeExport />))
  await act(async () => container.querySelector('button')!.click())
  note(`документ: ${container.textContent}`)
  printJournal()
})

let flaky = 0
function FlakyBadge() {
  flaky++
  note(`рендер FlakyBadge, спроба ${flaky}`)
  if (flaky === 1) throw new Error('значок: перша спроба впала')
  return <p>Значок маршруту</p>
}

test('помилка, від якої React оговтався', async () => {
  const container = document.createElement('div')
  const root = createRoot(container, {
    ...rootOptions,
    onRecoverableError: (error) =>
      note(`onRecoverableError: ${String(error)} | cause: ${String((error as Error).cause)}`),
  })
  await act(async () =>
    root.render(
      <RouteErrorBoundary fallback={<p>Значок зламався.</p>}>
        <FlakyBadge />
      </RouteErrorBoundary>,
    ),
  )
  note(`документ: ${container.textContent}`)
  printJournal()
})
```

</details>

Компонент `Page` з файла `errors.test.tsx` огортає список зупинок межею, коли отримує `guarded={true}`:

Частина файла `spa/src/lab/f2-d08/errors.test.tsx`, окремо не запускається:

```tsx
function Page({ stops, guarded }: { stops: Stop[]; guarded: boolean }) {
  const list = <StopList stops={stops} />
  return (
    <main>
      <h1>Київ — Вишгород</h1>
      {guarded ? (
        <RouteErrorBoundary fallback={<p>Зупинки не вдалося показати.</p>}>{list}</RouteErrorBoundary>
      ) : (
        list
      )}
    </main>
  )
}
```

Корінь отримує обробники з об'єкта `rootOptions` з початку файла. Про них докладно розповідає розділ «Куди React
повідомляє про помилки» частини 4. Зараз досить знати, що `onCaughtError` записує в журнал кожну помилку, яку зловила
межа, разом зі стеком компонентів:

Частина файла `spa/src/lab/f2-d08/errors.test.tsx`, окремо не запускається:

```tsx
// Обробники помилок кореня. Що вони роблять, пояснює частина 4 лекції.
const rootOptions: RootOptions = {
  onCaughtError: (error, info) => note(`onCaughtError: ${String(error)} | стек: ${stack(info)}`),
  onUncaughtError: (error, info) => note(`onUncaughtError: ${String(error)} | стек: ${stack(info)}`),
}
```

Тест цього разу рендерить зламані зупинки з межею:

Частина файла `spa/src/lab/f2-d08/errors.test.tsx`, окремо не запускається:

```tsx
test('межа ловить помилку рендеру', async () => {
  const container = document.createElement('div')
  const root = createRoot(container, rootOptions)
  await act(async () => root.render(<Page stops={BROKEN_STOPS} guarded={true} />))
  note(`документ: ${container.textContent}`)
  printJournal()
})
```

Функція `stack` склеює рядки стека через косу риску, щоб вони вмістилися в один рядок журналу. Цей тест запускає
команда з теки `spa`:

```bash
npx vitest run src/lab/f2-d08/errors.test.tsx --config src/lab/f2-d08/lab.config.ts --disable-console-intercept -t "межа ловить помилку рендеру"
```

Вона надрукувала таке:

```text
рендер RouteErrorBoundary, hasError=false
рендер StopRow Поштова площа
рендер StopRow Оболонська набережна
рендер StopRow Гідропарк Вишгород
getDerivedStateFromError: TypeError: Cannot read properties of null (reading 'lat')
рендер RouteErrorBoundary, hasError=true
рендер RouteErrorBoundary, hasError=false
рендер StopRow Поштова площа
рендер StopRow Оболонська набережна
рендер StopRow Гідропарк Вишгород
getDerivedStateFromError: TypeError: Cannot read properties of null (reading 'lat')
рендер RouteErrorBoundary, hasError=true
onCaughtError: TypeError: Cannot read properties of null (reading 'lat') | стек: at StopRow (…/spa/src/lab/f2-d08/StopList.tsx:7:20) / at ol (<anonymous>) / at StopList (…/spa/src/lab/f2-d08/StopList.tsx:24:21) / at RouteErrorBoundary (…/spa/src/lab/f2-d08/RouteErrorBoundary.tsx:7:1) / at main (<anonymous>) / at Page (…/spa/src/lab/f2-d08/errors.test.tsx:35:17)
componentDidCatch: TypeError: Cannot read properties of null (reading 'lat')
componentStack:
    at StopRow (…/spa/src/lab/f2-d08/StopList.tsx:7:20)
    at ol (<anonymous>)
    at StopList (…/spa/src/lab/f2-d08/StopList.tsx:24:21)
    at RouteErrorBoundary (…/spa/src/lab/f2-d08/RouteErrorBoundary.tsx:7:1)
    at main (<anonymous>)
    at Page (…/spa/src/lab/f2-d08/errors.test.tsx:35:17)
документ: Київ — ВишгородЗупинки не вдалося показати.
```

Пройдімо журнал по порядку.

1. **Рендер почався звичайно.** React викликав межу з `hasError=false`, і межа повернула свої діти. React викликав
   рядки зупинок. Третій рядок кинув `TypeError`, бо `coords` дорівнює `null`, і четвертого рядка React уже не
   викликав.
2. **React знайшов межу.** React пішов від рядка, що впав, угору деревом і знайшов найближчу межу помилок. Він
   викликав її `getDerivedStateFromError` і відрендерив її знову, тепер з `hasError=true`, тобто з запасним екраном.
3. **React спробував ще раз.** Друга половина журналу повторює першу: межа знову з `hasError=false`, знову три рядки,
   знову помилка. Так React перевіряє, чи помилка не була випадковою. У вихідному коді `react-dom` 19.3.1 видно, що
   після рендеру, який закінчився помилкою, React ще раз рендерить усе синхронно, тобто без перерв. Якщо друга спроба
   пройде, людина побачить справжній вміст, а React повідомить про помилку як про відновлювану. Таку помилку покаже
   розділ «Помилка, від якої React оговтався» частини 4. Тут друга спроба теж упала.
4. **React показав запасний екран.** Після другої невдалої спроби React записав у документ межу з запасним екраном.
   Заголовок сторінки лишився, бо він стоїть поза межею.
5. **React повідомив про помилку.** Спершу він викликав `onCaughtError` кореня, а потім `componentDidCatch` межі.
   Обидва отримали ту саму помилку й той самий стек компонентів.

Дві спроби рендеру пояснюють і подвійний прохід у розділі «Дві неприємності на одній сторінці» частини 1: там межі не
було, але React так само пробував удруге.

**Стек компонентів** є переліком компонентів від того, що впав, до кореня. Кожен рядок починається словом `at` і
називає компонент, а якщо це ваш компонент, то й файл, рядок та стовпчик. Рядки `at ol` і `at main` належать тегам
HTML, тому файла в них немає. Звичайний **стек викликів** помилки, тобто поле `error.stack`, показує інше: функції
JavaScript, які викликали одна одну, зокрема внутрішні функції React. Стек компонентів відповідає на питання, де в
дереві сталася помилка: у рядку зупинки, всередині списку, всередині межі, на сторінці маршруту.

### Що межа не ловить

Сторінка `Component` має примітку з чотирма винятками. Межа помилок не ловить помилок в обробниках подій, під час
рендеру на сервері, у самій межі та в асинхронному коді, як-от у функціях `setTimeout` чи `requestAnimationFrame`.
Для асинхронного коду там же названо виняток: помилку у функції, переданій у `startTransition` з хука `useTransition`,
межа ловить. Ми перевірили кожен пункт, крім серверного рендеру.

**Помилка в обробнику клацання.** Кнопка експорту кидає помилку просто в `onClick`. Цей дослід іде в браузері, тому
кнопка лежить у файлі `cases.tsx`, де зібрано всі випадки сторінки досліду. Компонент `Page` обирає випадок за
параметром адреси `case`. Коли параметр дорівнює `click`, `Page` ставить кнопку всередину межі разом зі справним
списком зупинок. Цей файл замінює короткий тимчасовий варіант із частини 1. Після заміни зберіть сторінку ще раз
командою `npx vite build src/lab/f2-d08 --config src/lab/f2-d08/lab.config.ts --outDir dist-lazy`, бо `vite preview`
лише віддає готову збірку. Сервер розробки, `vite preview` на порту 5282 і Chrome з частини 1 мають працювати, тож
запустіть їх знову, якщо зупиняли:

Файл `spa/src/lab/f2-d08/cases.tsx`:

```tsx
import { useEffect, type ReactNode } from 'react'
import { BROKEN_STOPS, STOPS } from './route'
import { RouteErrorBoundary } from './RouteErrorBoundary'
import { StopList } from './StopList'

// Параметр адреси case обирає випадок, який покаже сторінка.
const params = new URLSearchParams(location.search)

function ExportButton() {
  return (
    <button
      id="export"
      onClick={() => {
        throw new Error('GPX: немає координат')
      }}
    >
      Експортувати GPX
    </button>
  )
}

function Forecast() {
  useEffect(() => {
    const id = setTimeout(() => {
      throw new Error('таймер: прогноз не прийшов')
    }, 100)
    return () => clearTimeout(id)
  }, [])
  return <p>Прогноз погоди</p>
}

export function Page({ chart }: { chart: ReactNode }) {
  switch (params.get('case')) {
    case 'boundary': // зламаний список усередині межі
      return (
        <main>
          <h1>Київ — Вишгород</h1>
          <RouteErrorBoundary fallback={<p>Зупинки не вдалося показати.</p>}>
            <StopList stops={BROKEN_STOPS} />
          </RouteErrorBoundary>
        </main>
      )
    case 'noboundary': // зламаний список без межі
      return (
        <main>
          <h1>Київ — Вишгород</h1>
          <StopList stops={BROKEN_STOPS} />
        </main>
      )
    case 'click': // справний список і кнопка, що кидає помилку в onClick
      return (
        <main>
          <h1>Київ — Вишгород</h1>
          <RouteErrorBoundary fallback={<p id="fallback">Експорт зламався.</p>}>
            <StopList stops={STOPS} />
            <ExportButton />
          </RouteErrorBoundary>
        </main>
      )
    case 'timer': // помилка у функції setTimeout
      return (
        <RouteErrorBoundary fallback={<p>Прогноз зламався.</p>}>
          <Forecast />
        </RouteErrorBoundary>
      )
    default: // case=chart: сторінка з графіком висот
      return chart
  }
}
```

Функція `startLab` з файла `start.tsx`, який ви бачили в частині 1, слухає подію `error` вікна. Це подія, яку браузер
надсилає, коли помилку ніхто не перехопив:

Частина файла `spa/src/lab/f2-d08/start.tsx`, окремо не запускається:

```tsx
// Подія error вікна: браузер надсилає її, коли помилку ніхто не перехопив.
window.addEventListener('error', (e) => console.log('[window error]', String(e.error)))
```

Скрипт `run.mjs` клацнув на кнопку справжніми подіями миші, тобто командою протоколу `Input.dispatchMouseEvent`.
Команди з теки `spa` для режиму розробки й для продакшн-збірки

```bash
node src/lab/f2-d08/run.mjs http://localhost:5281 click
node src/lab/f2-d08/run.mjs http://localhost:5282 click
```

надрукували те саме:

```text
console.log: [window error] Error: GPX: немає координат
exception: Uncaught Error: GPX: немає координат
документ наприкінці: "Київ — Вишгород0 км, Поштова площа (50.459, 30.525)9.4 км, Оболонська набережна (50.500, 30.516)17.8 км, Гідропарк Вишгород (50.575, 30.489)24.1 км, Межигір’я (50.620, 30.462)Експортувати GPX"
```

Межа нічого не помітила: запасного екрана немає, сторінка ціла. Помилка дійшла до вікна, і консоль Chrome показала її
як `Uncaught Error`, тобто як помилку, яку ніхто не перехопив. Чому так, видно у вихідному коді `react-dom` 19.3.1.
React викликає ваш обробник у `try/catch`, а в `catch` передає помилку функції браузера `reportError`. Ця функція
повідомляє про помилку так, ніби її ніхто не перехопив, і браузер надсилає подію `error` вікна. Обробник виконується,
коли рендер давно закінчився, тому межі вже нема що показувати: дерево ціле, а зламалася лише дія.

**Помилка в `setTimeout`.** Компонент прогнозу погоди запускає таймер в ефекті, і функція таймера кидає помилку через
100 мс:

Частина файла `spa/src/lab/f2-d08/cases.tsx`, окремо не запускається:

```tsx
function Forecast() {
  useEffect(() => {
    const id = setTimeout(() => {
      throw new Error('таймер: прогноз не прийшов')
    }, 100)
    return () => clearTimeout(id)
  }, [])
  return <p>Прогноз погоди</p>
}
```

Випадок `case=timer` ставить `Forecast` усередину межі із запасним екраном «Прогноз зламався.». Скрипт `run.mjs` зі
словом `timer` в обох збірках надрукував те саме, наприклад `node src/lab/f2-d08/run.mjs http://localhost:5282 timer`:

```text
console.log: [window error] Error: таймер: прогноз не прийшов
exception: Uncaught Error: таймер: прогноз не прийшов
документ наприкінці: "Прогноз погоди"
```

Функцію таймера викликає браузер, а не React, тому React про цю помилку навіть не знає. У Vitest той самий компонент
дав інший результат: таймери там належать Node, і Vitest повідомив про помилку як про `Uncaught Exception` поза
тестом. Тому цей випадок ми показуємо з браузера.

**Помилка в ефекті.** Тепер ефект кидає помилку сам, без таймера:

Частина файла `spa/src/lab/f2-d08/errors.test.tsx`, окремо не запускається:

```tsx
function EffectThrows() {
  useEffect(() => {
    note('ефект почався')
    throw new Error('ефект: карта не підключилася')
  }, [])
  return <p>Карта</p>
}
```

Тест ставить `EffectThrows` усередину межі із запасним екраном «Карта зламалася.». Команда з `-t "помилка в ефекті"`
надрукувала:

```text
рендер RouteErrorBoundary, hasError=false
ефект почався
getDerivedStateFromError: Error: ефект: карта не підключилася
рендер RouteErrorBoundary, hasError=true
onCaughtError: Error: ефект: карта не підключилася | стек: at EffectThrows (…/spa/src/lab/f2-d08/errors.test.tsx:104:37) / at RouteErrorBoundary (…/spa/src/lab/f2-d08/RouteErrorBoundary.tsx:7:1)
componentDidCatch: Error: ефект: карта не підключилася
componentStack:
    at EffectThrows (…/spa/src/lab/f2-d08/errors.test.tsx:104:37)
    at RouteErrorBoundary (…/spa/src/lab/f2-d08/RouteErrorBoundary.tsx:7:1)
документ: Карта зламалася.
```

Цю помилку межа зловила, хоча ефект не є рендером. Ефект виконує React, коли закінчує коміт, і помилку з нього React
передає найближчій межі. Повторної спроби тут немає, бо рендер пройшов успішно. Довідник 19.3 у реченні про межу
говорить лише про рендер, а стара документація React 16–18 перелічувала рендер, методи життєвого циклу класів і
конструктори. Наш запуск у Vitest показав, що й помилка з `useEffect` іде до межі.

**Помилка в функції переходу.** Кнопка збереження викликає `startTransition` з хука `useTransition`, а функція
переходу кидає помилку:

Частина файла `spa/src/lab/f2-d08/errors.test.tsx`, окремо не запускається:

```tsx
function SaveButton() {
  const [isPending, startTransition] = useTransition()
  return (
    <button
      disabled={isPending}
      onClick={() =>
        startTransition(() => {
          note('функція переходу почалася')
          throw new Error('перехід: маршрут не збережено')
        })
      }
    >
      Зберегти маршрут
    </button>
  )
}
```

Тест ставить кнопку всередину межі із запасним екраном «Збереження зламалося.» і клацає на неї. Команда з
`-t "помилка у функції переходу"` надрукувала:

```text
рендер RouteErrorBoundary, hasError=false
функція переходу почалася
getDerivedStateFromError: Error: перехід: маршрут не збережено
рендер RouteErrorBoundary, hasError=true
getDerivedStateFromError: Error: перехід: маршрут не збережено
рендер RouteErrorBoundary, hasError=true
onCaughtError: Error: перехід: маршрут не збережено | стек: at SaveButton (…/spa/src/lab/f2-d08/errors.test.tsx:137:78) / at RouteErrorBoundary (…/spa/src/lab/f2-d08/RouteErrorBoundary.tsx:7:1)
componentDidCatch: Error: перехід: маршрут не збережено
componentStack:
    at SaveButton (…/spa/src/lab/f2-d08/errors.test.tsx:137:78)
    at RouteErrorBoundary (…/spa/src/lab/f2-d08/RouteErrorBoundary.tsx:7:1)
документ: Збереження зламалося.
```

Клацання тут теж іде через обробник, але помилку кидає функція переходу, яку React виконує як частину оновлення
компонента `SaveButton`. Тому React передав цю помилку межі над `SaveButton`, стек компонентів починається саме з
нього, а межа показала запасний екран. Як і з помилкою рендеру, React зробив дві спроби. Розділ `Displaying an error
to users with an error boundary` сторінки `useTransition` описує саме цей спосіб. Та сама сторінка попереджає в
розділі `Troubleshooting`, що окрема функція `startTransition`, імпортована з `react` без хука, не пов'язана з жодним
компонентом, тому її помилок межа не зловить.

**Відхилене завантаження `lazy`.** Модуль може не прийти. Після нового викоту на сервері вже немає старих файлів, а
вкладка, відкрита вчора, просить саме їх. Ми імітували це функцією завантаження, яка кидає помилку:

Частина файла `spa/src/lab/f2-d08/errors.test.tsx`, окремо не запускається:

```tsx
const BrokenChart = lazy(async () => {
  note('React викликав load')
  throw new TypeError('Failed to fetch dynamically imported module: /assets/ElevationChart-old.js')
})
```

Тест ставить ледачий компонент у межу `<Suspense>`, а її саму в межу помилок:

Частина файла `spa/src/lab/f2-d08/errors.test.tsx`, окремо не запускається:

```tsx
test('відхилене завантаження lazy', async () => {
  const container = document.createElement('div')
  const root = createRoot(container, rootOptions)
  await act(async () =>
    root.render(
      <RouteErrorBoundary fallback={<p>Графік не завантажився.</p>}>
        <Suspense fallback={<p>Завантажую графік…</p>}>
          <BrokenChart />
        </Suspense>
      </RouteErrorBoundary>,
    ),
  )
  note(`документ: ${container.textContent}`)
  printJournal()
})
```

Текст помилки ми взяли такий, який зазвичай дає Chrome, коли не може завантажити динамічний модуль. Справжнього
збою мережі в цьому досліді не було. Команда з `-t "відхилене завантаження lazy"` надрукувала:

```text
рендер RouteErrorBoundary, hasError=false
React викликав load
getDerivedStateFromError: TypeError: Failed to fetch dynamically imported module: /assets/ElevationChart-old.js
рендер RouteErrorBoundary, hasError=true
getDerivedStateFromError: TypeError: Failed to fetch dynamically imported module: /assets/ElevationChart-old.js
рендер RouteErrorBoundary, hasError=true
onCaughtError: TypeError: Failed to fetch dynamically imported module: /assets/ElevationChart-old.js | стек: at Lazy (<anonymous>) / at Suspense (<anonymous>) / at RouteErrorBoundary (…/spa/src/lab/f2-d08/RouteErrorBoundary.tsx:7:1)
componentDidCatch: TypeError: Failed to fetch dynamically imported module: /assets/ElevationChart-old.js
componentStack:
    at Lazy (<anonymous>)
    at Suspense (<anonymous>)
    at RouteErrorBoundary (…/spa/src/lab/f2-d08/RouteErrorBoundary.tsx:7:1)
документ: Графік не завантажився.
```

`<Suspense>` не займається помилками, тому помилку завантаження ловить межа помилок над ним. Стек компонентів називає
ледачий компонент словом `Lazy`. Тому `lazy` і межу помилок зазвичай ставлять разом: одна показує очікування, друга
показує збій.

**Помилка в самій межі.** Межа не ловить власних помилок, зокрема помилок свого запасного екрана. Ми поставили одну
межу всередину іншої, а запасний екран внутрішньої межі сам кидає помилку:

Частина файла `spa/src/lab/f2-d08/errors.test.tsx`, окремо не запускається:

```tsx
function Fallback(): ReactNode {
  throw new Error('запасний екран теж зламався')
}
```

Тест ставить одну межу всередину іншої:

Частина файла `spa/src/lab/f2-d08/errors.test.tsx`, окремо не запускається:

```tsx
test('запасний екран межі впав', async () => {
  const container = document.createElement('div')
  const root = createRoot(container, rootOptions)
  await act(async () =>
    root.render(
      <RouteErrorBoundary fallback={<p>Зовнішня межа: щось пішло не так.</p>}>
        <section>
          <h2>Зупинки</h2>
          <RouteErrorBoundary fallback={<Fallback />}>
            <StopList stops={BROKEN_STOPS} />
          </RouteErrorBoundary>
        </section>
      </RouteErrorBoundary>,
    ),
  )
  note(`документ: ${container.textContent}`)
  printJournal()
})
```

Команда з `-t "запасний екран межі впав"` надрукувала:

```text
рендер RouteErrorBoundary, hasError=false
рендер RouteErrorBoundary, hasError=false
рендер StopRow Поштова площа
рендер StopRow Оболонська набережна
рендер StopRow Гідропарк Вишгород
getDerivedStateFromError: TypeError: Cannot read properties of null (reading 'lat')
рендер RouteErrorBoundary, hasError=true
getDerivedStateFromError: Error: запасний екран теж зламався
рендер RouteErrorBoundary, hasError=true
рендер RouteErrorBoundary, hasError=false
рендер RouteErrorBoundary, hasError=false
рендер StopRow Поштова площа
рендер StopRow Оболонська набережна
рендер StopRow Гідропарк Вишгород
getDerivedStateFromError: TypeError: Cannot read properties of null (reading 'lat')
рендер RouteErrorBoundary, hasError=true
getDerivedStateFromError: Error: запасний екран теж зламався
рендер RouteErrorBoundary, hasError=true
onCaughtError: Error: запасний екран теж зламався | стек: at Fallback (…/spa/src/lab/f2-d08/errors.test.tsx:212:8) / at RouteErrorBoundary (…/spa/src/lab/f2-d08/RouteErrorBoundary.tsx:7:1) / at section (<anonymous>) / at RouteErrorBoundary (…/spa/src/lab/f2-d08/RouteErrorBoundary.tsx:7:1)
componentDidCatch: Error: запасний екран теж зламався
componentStack:
    at Fallback (…/spa/src/lab/f2-d08/errors.test.tsx:212:8)
    at RouteErrorBoundary (…/spa/src/lab/f2-d08/RouteErrorBoundary.tsx:7:1)
    at section (<anonymous>)
    at RouteErrorBoundary (…/spa/src/lab/f2-d08/RouteErrorBoundary.tsx:7:1)
документ: Зовнішня межа: щось пішло не так.
```

Внутрішня межа отримала `TypeError` і спробувала показати свій запасний екран. Запасний екран упав, і помилку зловила
зовнішня межа, тож зник увесь розділ із заголовком «Зупинки». Як і раніше, React пройшов цей шлях двічі. Важливіше
інше: у журналі є лише одне повідомлення
`onCaughtError` і один `componentDidCatch`, і обидва про помилку запасного екрана. Про справжню причину, зупинку без
координат, жодного повідомлення немає, бо внутрішня межа так і не показала свого запасного екрана. Висновок для
практики простий: запасний екран має бути найпростішим кодом на сторінці, без звертань до тих самих даних, що
зламалися.

Ось підсумок усіх перевірок.

| Де кинуто помилку | Чи ловить межа | Куди потрапила помилка в нашому запуску |
|-------------------|----------------|-----------------------------------------|
| рендер нащадка | так | запасний екран, `onCaughtError`, `componentDidCatch` (Vitest і браузер) |
| `useEffect` нащадка | так | те саме (Vitest) |
| функція переходу з `useTransition` | так | те саме (Vitest) |
| відхилене завантаження `lazy` | так | те саме, у стеку `Lazy` (Vitest) |
| обробник `onClick` | ні | подія `error` вікна, `Uncaught Error` у консолі (браузер, обидві збірки) |
| функція `setTimeout` | ні | подія `error` вікна, `Uncaught Error` у консолі (браузер, обидві збірки) |
| запасний екран межі | ні, ловить зовнішня межа | зовнішня межа; початкова помилка не потрапила в журнал (Vitest) |
| рендер на сервері | ні, за довідником | не перевіряли |

### `try/catch`: де він працює, а де ні

Перша думка, яка спадає на думку, звучить так: огорнути JSX у `try/catch`. Ми спробували:

Файл `spa/src/lab/f2-d08/TryCatchPage.tsx`:

```tsx
import type { Stop } from './route'
import { StopList } from './StopList'

export function TryCatchPage({ stops }: { stops: Stop[] }) {
  try {
    return <StopList stops={stops} />
  } catch {
    return <p>Зупинки не вдалося показати.</p>
  }
}
```

Тест з назвою «try/catch навколо JSX» відрендерив цей компонент із `BROKEN_STOPS`:

```text
рендер StopRow Поштова площа
рендер StopRow Оболонська набережна
рендер StopRow Гідропарк Вишгород
рендер StopRow Поштова площа
рендер StopRow Оболонська набережна
рендер StopRow Гідропарк Вишгород
act кинув: TypeError: Cannot read properties of null (reading 'lat')
документ: ""
```

`catch` не спрацював, і сторінка знову порожня. Причину пояснила лекція «JSX»: вираз `<StopList stops={stops} />`
лише створює об'єкт-опис елемента. Сам `StopList` React викликає пізніше, коли `TryCatchPage` уже повернув цей опис і
вийшов із `try`. Лінтер шаблону знає цю пастку. Правило `react-hooks/error-boundaries` з пакета
`eslint-plugin-react-hooks` 7.1.1 спрацювало на команду `npx eslint src/lab/f2-d08/TryCatchPage.tsx` з теки `spa`. Шлях до теки
проєкту ми скоротили до `…/spa`:

```text
…/spa/src/lab/f2-d08/TryCatchPage.tsx
  6:12  error  Error: Avoid constructing JSX within try/catch

React does not immediately render components when JSX is rendered, so any errors from this component will not be caught by the try/catch. To catch errors in rendering a given component, wrap that component in an error boundary. (https://react.dev/reference/react/Component#catching-rendering-errors-with-an-error-boundary).

…/spa/src/lab/f2-d08/TryCatchPage.tsx:6:12
  4 | export function TryCatchPage({ stops }: { stops: Stop[] }) {
  5 |   try {
> 6 |     return <StopList stops={stops} />
    |            ^^^^^^^^^^^^^^^^^^^^^^^^^^ Avoid constructing JSX within try/catch
  7 |   } catch {
  8 |     return <p>Зупинки не вдалося показати.</p>
  9 |   }  react-hooks/error-boundaries

✖ 1 problem (1 error, 0 warnings)
```

Зате в обробнику події `try/catch` працює звичайно, бо обробник викликає ваш код одразу й повністю:

Частина файла `spa/src/lab/f2-d08/errors.test.tsx`, окремо не запускається:

```tsx
function SafeExport() {
  const [message, setMessage] = useState('')
  return (
    <>
      <button
        onClick={() => {
          try {
            throw new Error('GPX: немає координат')
          } catch (e) {
            note(`catch в обробнику: ${String(e)}`)
            setMessage('Не вдалося експортувати: у маршруті є зупинка без координат.')
          }
        }}
      >
        Експортувати GPX
      </button>
      <p>{message}</p>
    </>
  )
}
```

Тест з назвою «try/catch в обробнику» клацнув на кнопку й надрукував:

```text
catch в обробнику: Error: GPX: немає координат
документ: Експортувати GPXНе вдалося експортувати: у маршруті є зупинка без координат.
```

Отже, правило таке. Помилки рендеру ловить межа, бо рендер викликає React, і лише React знає, де межа. Помилки
обробників ловить `try/catch` усередині самого обробника, а повідомлення для людини ви кладете в стан. Якщо в
обробнику є `await`, `try/catch` має охоплювати і його, як показала лекція «Асинхронність».

### Скільки меж і де

Розділ про межі на сторінці `Component` закінчується порадою, яку варто запам'ятати. Огортати кожен компонент окремою
межею не потрібно. Межу ставлять там, де людині має сенс побачити повідомлення про помилку. Довідник наводить приклад
програми повідомлень: межу варто поставити навколо списку розмов і навколо кожного повідомлення, але не навколо
кожного аватара. На нашій сторінці маршруту межа потрібна навколо списку зупинок і навколо графіка, а заголовок і
кнопки лишаються поза ними.

Межа, яка вже показала запасний екран, сама з нього не виходить: її стан `hasError` лишається `true`. Щоб спробувати
ще раз, межі дають новий `key`, і React створює її заново. Інший спосіб полягає в тому, щоб запасний екран мав кнопку,
яка скидає стан межі через `this.setState`. Довідник радить не писати власного класу в кожному проєкті, а написати
один і користуватися ним усюди або взяти готовий пакет `react-error-boundary`. Практика дня просить власний клас, щоб
ви побачили, як він влаштований.

## Що винести з частини 3

- Клас є шаблоном для `new`. Поле класу дає кожному об'єкту власне значення, `this` у методі означає об'єкт, а
  статичний метод належить самому класу.
- `extends` продовжує інший клас, а `super(...)` викликає його конструктор.
- Межа помилок є класом із `static getDerivedStateFromError`, який повертає стан із запасним екраном, і
  `componentDidCatch`, де дозволено надіслати звіт.
- Після помилки рендеру React робить другу спробу і лише потім показує запасний екран межі. Частини поза межею живуть
  далі.
- Межа ловить помилки рендеру, ефектів, функції переходу й відхиленого `lazy`, але не ловить помилок в обробниках,
  таймерах і власному запасному екрані.
- `try/catch` навколо JSX не працює, бо компонент викликається пізніше. В обробнику він працює звичайно.

## Зупинка після частини 3: перевірте себе

**1. Чому без межі помилка в одному рядку зупинок прибрала з екрана і заголовок?**

<details><summary>Відповідь</summary>

Якщо під час рендеру виникла помилка, а межі немає, React за замовчуванням прибирає весь свій інтерфейс.

</details>

**2. Кнопка експорту кидає помилку в `onClick` усередині межі. Що станеться?**

<details><summary>Відповідь</summary>

Межа нічого не помітить. Обробник виконується після рендеру, React передає помилку браузеру, і в консолі з'являється
`Uncaught Error`, а сторінка лишається цілою.

</details>

**3. Запасний екран внутрішньої межі сам упав. Що побачить людина і що потрапить у журнал?**

<details><summary>Відповідь</summary>

Помилку зловить зовнішня межа і покаже свій запасний екран. У журналі буде лише помилка запасного екрана, а про
справжню причину повідомлення не буде.

</details>

## Частина 4 з 4. Куди React повідомляє про помилки

Третя частина показала, як межа ловить помилки й показує запасний екран. Остання частина пояснює, куди React
повідомляє про помилки: що він друкує сам у розробці й у збірці, як замінити це власними обробниками кореня і як
прочитати стек компонентів.

## Куди React повідомляє про помилки

### Три параметри `createRoot`

Функція `createRoot` приймає другим аргументом об'єкт параметрів. Три з них стосуються помилок, і всі три отримують
два аргументи: помилку та об'єкт `errorInfo` з полем `componentStack`.

- **`onCaughtError`** React викликає, коли межа помилок зловила помилку.
- **`onUncaughtError`** React викликає, коли помилку не зловила жодна межа. Після цього React прибирає з екрана весь
  інтерфейс кореня.
- **`onRecoverableError`** React викликає, коли він сам оговтався від помилки, і людина нічого не помітила.

Ці параметри з'явилися в React 19. Посібник з переходу на React 19 пояснює причину в розділі `Errors in render are not
re-thrown`: раніше React ловив помилку рендеру й кидав її ще раз, а в режимі розробки ще й друкував у консоль, і одна
помилка давала кілька записів. Тепер помилку, яку ніхто не зловив, React передає функції `window.reportError`, а
помилку, яку зловила межа, друкує через `console.error`. Хто хоче надсилати помилки збирачу, підключається через ці
три параметри.

### Що друкує React без ваших обробників

Ми відкрили в браузері дві сторінки досліду: межа навколо зламаного списку і зламаний список без межі. Кожну відкрили
в режимі розробки і в продакшн-збірці. Як і шаблон проєкту, сторінка досліду огортає застосунок у `<StrictMode>`.
Скрипт `run.mjs` з частини 1 збирав усе, що потрапило в консоль, і підставляв аргументи у шаблони `%o` та `%s` так, як
це робить консоль Chrome. Ось ця частина скрипта:

Частина файла `spa/src/lab/f2-d08/run.mjs`, окремо не запускається:

```js
// Підставляє аргументи в шаблони %o і %s так, як це робить консоль Chrome.
const text = (a) => (a.type === 'string' ? a.value : (a.description ?? String(a.value)))
// Прибирає зі стека рядки, що ведуть у node_modules, тобто у вихідний код React.
const short = (s) => s.split('\n').filter((l) => !l.includes('node_modules')).join('\n')
function format(args) {
  if (args[0]?.type !== 'string' || !/%[os]/.test(args[0].value)) return args.map((a) => short(text(a))).join(' ')
  let i = 1
  const head = args[0].value.replace(/%[os]/g, () => short(text(args[i++] ?? { type: 'string', value: '' })))
  return [head, ...args.slice(i).map((a) => short(text(a)))].join(' ')
}
```

Функція `short` прибирає з кожного стека рядки, що ведуть у `node_modules`, тобто у вихідний код React. Службові рядки
Vite і пораду встановити React DevTools скрипт пропускає. Випадок `boundary` ставить зламаний список у межу, а випадок
`noboundary` лишає його без межі. **Помилка, яку зловила межа, у режимі розробки**, команда
`node src/lab/f2-d08/run.mjs http://localhost:5281 boundary`:

```text
console.error: TypeError: Cannot read properties of null (reading 'lat')
    at StopRow (http://localhost:5281/StopList.tsx:7:31)

The above error occurred in the <StopRow> component.

React will try to recreate this component tree from scratch using the error boundary you provided, RouteErrorBoundary.

документ наприкінці: "Київ — ВишгородЗупинки не вдалося показати."
```

**Та сама помилка в продакшн-збірці**, та сама команда з адресою `http://localhost:5282`:

```text
console.error: TypeError: Cannot read properties of null (reading 'lat')
    at ie (http://localhost:5282/assets/index-D_Xjr-p1.js:9:51455)
    at os (http://localhost:5282/assets/index-D_Xjr-p1.js:8:49198)
    at Xc (http://localhost:5282/assets/index-D_Xjr-p1.js:8:71835)
    at _l (http://localhost:5282/assets/index-D_Xjr-p1.js:8:82728)
    at Zd (http://localhost:5282/assets/index-D_Xjr-p1.js:8:127828)
    at Jd (http://localhost:5282/assets/index-D_Xjr-p1.js:8:126911)
    at qd (http://localhost:5282/assets/index-D_Xjr-p1.js:8:126750)
    at Fd (http://localhost:5282/assets/index-D_Xjr-p1.js:8:123486)
    at jf (http://localhost:5282/assets/index-D_Xjr-p1.js:8:135761)
    at MessagePort.S (http://localhost:5282/assets/index-D_Xjr-p1.js:1:12492)
документ наприкінці: "Київ — ВишгородЗупинки не вдалося показати."
```

**Помилка без межі в режимі розробки**, команда `node src/lab/f2-d08/run.mjs http://localhost:5281 noboundary`:

```text
console.log: [window error] TypeError: Cannot read properties of null (reading 'lat')
exception: Uncaught TypeError: Cannot read properties of null (reading 'lat')
console.warning: An error occurred in the <StopRow> component.

Consider adding an error boundary to your tree to customize error handling behavior.
Visit https://react.dev/link/error-boundaries to learn more about error boundaries.

документ наприкінці: ""
```

**Та сама помилка без межі в продакшн-збірці**, та сама команда з адресою `http://localhost:5282`:

```text
console.log: [window error] TypeError: Cannot read properties of null (reading 'lat')
exception: Uncaught TypeError: Cannot read properties of null (reading 'lat')
документ наприкінці: ""
```

Зведімо це в таблицю.

| | Режим розробки | Продакшн-збірка |
|---|----------------|-----------------|
| помилку зловила межа | один `console.error`: помилка, назва компонента, що впав, і назва межі | один `console.error` лише з помилкою, імена функцій стиснуті до однієї-двох літер |
| помилку не зловила жодна межа | подія `error` вікна, `Uncaught TypeError`, а потім `console.warn` з порадою поставити межу | подія `error` вікна й `Uncaught TypeError`, без поради |
| що в документі без межі | порожньо | порожньо |

Тут є кілька речей, які варто помітити.

- **Режим розробки підказує.** Лише він називає компонент, що впав, `<StopRow>`, і межу, яка його зловила. У
  продакшн-збірці функції перейменовано збирачем, щоб файл був меншим, тому `StopRow` став `ie`.
- **`<StrictMode>` не подвоїв повідомлень.** У режимі розробки кожна помилка дала один запис, хоча `<StrictMode>`
  викликає компоненти двічі.
- **Помилку, яку зловила межа, вікно не бачить.** На сторінці межі рядка `[window error]` немає ні в режимі розробки,
  ні в продакшн-збірці. Застереження про `componentDidCatch` на сторінці `Component` досі каже, що в режимі розробки
  такі помилки доходять до `window`. Наш запуск на React 19.3.1 цього не показав, і це збігається з посібником з
  переходу на React 19, де сказано, що React більше не кидає помилку вдруге. Схоже, що застереження описує поведінку
  старших версій.

### Ваші обробники замість типових

Тепер та сама сторінка, але корінь отримує власні обробники. Функція `startLab` з файла `start.tsx` вмикає їх, коли
адреса має параметр `h=custom`:

Частина файла `spa/src/lab/f2-d08/start.tsx`, окремо не запускається:

```tsx
export function startLab(chart: ReactNode) {
  const options: RootOptions =
    params.get('h') === 'custom'
      ? {
          onCaughtError: (error, info) => {
            console.log('[onCaughtError]', String(error), '\n[componentStack]', info.componentStack)
          },
          onUncaughtError: (error, info) => {
            console.log('[onUncaughtError]', String(error), '\n[componentStack]', info.componentStack)
          },
        }
      : {}

  createRoot(document.getElementById('root')!, options).render(
    <StrictMode>
      <Page chart={chart} />
    </StrictMode>,
  )
}
```

Тип `RootOptions` з `react-dom/client` описує об'єкт параметрів. Скрипт `run.mjs` додає до адреси `h=custom`, коли
третім аргументом стоїть слово `custom`. Ось що надрукувала сторінка з межею **в режимі розробки**, команда
`node src/lab/f2-d08/run.mjs http://localhost:5281 boundary custom`:

```text
console.log: [onCaughtError] TypeError: Cannot read properties of null (reading 'lat') 
[componentStack] 
    at StopRow (http://localhost:5281/StopList.tsx:4:20)
    at ol (<anonymous>)
    at StopList (http://localhost:5281/StopList.tsx:22:28)
    at RouteErrorBoundary (http://localhost:5281/RouteErrorBoundary.tsx:3:8)
    at main (<anonymous>)
    at Page (http://localhost:5281/cases.tsx?t=1797168297003:40:24)
документ наприкінці: "Київ — ВишгородЗупинки не вдалося показати."
```

**У продакшн-збірці**, та сама команда з адресою `http://localhost:5282`:

```text
console.log: [onCaughtError] TypeError: Cannot read properties of null (reading 'lat') 
[componentStack] 
    at ie (http://localhost:5282/assets/index-D_Xjr-p1.js:9:51402)
    at ol (<anonymous>)
    at S (http://localhost:5282/assets/index-D_Xjr-p1.js:9:51585)
    at x (http://localhost:5282/assets/index-D_Xjr-p1.js:9:50992)
    at main (<anonymous>)
    at ce (http://localhost:5282/assets/index-D_Xjr-p1.js:9:52042)
документ наприкінці: "Київ — ВишгородЗупинки не вдалося показати."
```

Сторінка без межі з власним `onUncaughtError` дала такий самий стек, лише без рядка межі, а документ знову став
порожнім. З цих виводів випливають три висновки.

- **Ваш обробник заміняє типовий, а не доповнює його.** Типового `console.error` з назвою компонента більше немає. На
  сторінці без межі зникли і подія `error` вікна, і `Uncaught TypeError`, і порада поставити межу. Отже, бібліотеки,
  які слухають подію `error` вікна, такої помилки вже не побачать, і передати її далі тепер ваша робота. Приклад на
  сторінці `createRoot` має коментар, який радить у режимі розробки лишати типові обробники React або зробити власне
  вікно для помилок.
- **Стек компонентів є і в продакшн-збірці, але імена в ньому стиснуті.** Рядок `at ie` у продакшн-збірці відповідає
  рядку `at StopRow` у режимі розробки, `at S` відповідає `StopList`, `at x` відповідає межі, а `at ce` компоненту
  `Page`. Довідник `componentDidCatch` пояснює, що такий стек
  розшифровують картами коду, тобто файлами, які зберігають відповідність між стиснутим кодом і вихідним. Так само
  розшифровують і звичайні стеки викликів.
- **Теги HTML мають справжні імена в обох збірках.** Рядки `at ol` і `at main` збирач не чіпає, бо це назви тегів, а
  не функцій.

### Помилка в обробнику іде повз корінь

Для сторінки з кнопкою експорту власні обробники нічого не змінили. Скрипт відкривав ту саму сторінку з кнопкою
експорту, що й у розділі «Що межа не ловить» частини 3, тепер із параметром `h=custom`, і клацав на кнопку. Перший
аргумент команди є адресою сервера розробки, а для продакшн-збірки скрипт отримував адресу `vite preview`:

```bash
node src/lab/f2-d08/run.mjs http://localhost:5281 click custom
node src/lab/f2-d08/run.mjs http://localhost:5282 click custom
```

Команди запускають з теки `spa`. В обох збірках скрипт надрукував те саме, що й без обробників:

```text
console.log: [window error] Error: GPX: немає координат
exception: Uncaught Error: GPX: немає координат
документ наприкінці: "Київ — Вишгород0 км, Поштова площа (50.459, 30.525)9.4 км, Оболонська набережна (50.500, 30.516)17.8 км, Гідропарк Вишгород (50.575, 30.489)24.1 км, Межигір’я (50.620, 30.462)Експортувати GPX"
```

Рядка `[onUncaughtError]` тут немає. Помилки обробників подій React передає просто в `reportError`, і параметри кореня
їх не бачать. Це той самий шлях, що й для помилки в `setTimeout`. Є ще один випадок. Якщо обробник оголошено зі словом
`async`, кинута в ньому помилка стає відхиленою обіцянкою, і браузер надсилає іншу подію вікна, `unhandledrejection`,
яку ви бачили в лекції «Синхронізація ефектами». Тому збирачі помилок слухають обидві події вікна, `error` і
`unhandledrejection`, а до них ще й параметри кореня. Документація Sentry пропонує перевірити підключення саме
кнопкою, яка кидає помилку в `onClick`. Як показав наш дослід, таку помилку бачить подія `error` вікна, а не межа і не
параметри кореня.

### Помилка, від якої React оговтався

Повторна спроба рендеру, яку ви бачили в розділі «Простежимо одну помилку» частини 3, іноді вдається. Ми зробили
значок, який падає лише на першому виклику:

Частина файла `spa/src/lab/f2-d08/errors.test.tsx`, окремо не запускається:

```tsx
let flaky = 0
function FlakyBadge() {
  flaky++
  note(`рендер FlakyBadge, спроба ${flaky}`)
  if (flaky === 1) throw new Error('значок: перша спроба впала')
  return <p>Значок маршруту</p>
}
```

Корінь цього досліду має ще обробник `onRecoverableError`, який друкує помилку і її поле `cause`:

Частина файла `spa/src/lab/f2-d08/errors.test.tsx`, окремо не запускається:

```tsx
test('помилка, від якої React оговтався', async () => {
  const container = document.createElement('div')
  const root = createRoot(container, {
    ...rootOptions,
    onRecoverableError: (error) =>
      note(`onRecoverableError: ${String(error)} | cause: ${String((error as Error).cause)}`),
  })
  await act(async () =>
    root.render(
      <RouteErrorBoundary fallback={<p>Значок зламався.</p>}>
        <FlakyBadge />
      </RouteErrorBoundary>,
    ),
  )
  note(`документ: ${container.textContent}`)
  printJournal()
})
```

Команда з `-t "помилка, від якої React оговтався"` надрукувала:

```text
рендер RouteErrorBoundary, hasError=false
рендер FlakyBadge, спроба 1
рендер FlakyBadge, спроба 2
getDerivedStateFromError: Error: значок: перша спроба впала
рендер RouteErrorBoundary, hasError=true
рендер RouteErrorBoundary, hasError=false
рендер FlakyBadge, спроба 3
onRecoverableError: Error: There was an error during concurrent rendering but React was able to recover by instead synchronously rendering the entire root. | cause: Error: значок: перша спроба впала
документ: Значок маршруту
```

Людина побачила справжній значок, а не запасний екран. Межа на мить отримала `hasError=true`, але цей рендер не дійшов
до документа, бо повторна синхронна спроба від кореня вдалася. Обробник `onCaughtError` не спрацював. Натомість React
викликав `onRecoverableError` з власною помилкою, яка пояснює, що сталося, а початкову помилку поклав у поле
`cause`. Довідник `createRoot` згадує це поле: деякі відновлювані помилки несуть початкову причину в `error.cause`.
Компонент, який то падає, то ні, найчастіше залежить від чогось змінного поза пропсами й станом, тобто порушує
чистоту. Тому `onRecoverableError` теж варто надсилати збирачу.

### Чому в тестах `onUncaughtError` мовчить

У розділі «Дві неприємності на одній сторінці» частини 1 корінь мав обробник `onUncaughtError`, але журнал не містить
жодного рядка від нього. Натомість `act` кинув помилку. Причина є у вихідному коді `react-dom` 19.3.1: функція, яка
повідомляє про помилку без межі, перевіряє, чи код виконується всередині `act`. Якщо так, React складає помилку в
окремий список, а `act` кидає її наприкінці, щоб тест упав. Обробник кореня в цьому разі не викликається. Отже,
перевіряти `onUncaughtError` треба в браузері, а в тесті під `act` ви побачите лише кинуту помилку. Розбір читання
показує ще один шлях: приклад зі сторінки `createRoot`, запущений у тесті без `act`, викликав `onUncaughtError`
звичайно.

### Стек компонентів і стек власників

Приклад межі на сторінці `Component` викликає ще `React.captureOwnerStack()`. **Стек власників** показує не те, де
компонент стоїть у дереві, а те, хто його створив, тобто в якому компоненті написано JSX, що його рендерить. Сторінка
`captureOwnerStack` каже, що ця функція існує лише в режимі розробки, а в продакшн-збірці її немає. У пакеті `react`
19.3.1 її справді немає в продакшн-збірці. Це перевіряє маленький скрипт:

Файл `spa/src/lab/f2-d08/owner-stack.mjs`:

```js
// Перевіряє, чи є функція captureOwnerStack у тій збірці React, яку обирає змінна NODE_ENV.
// Виклик з теки spa: NODE_ENV=production node src/lab/f2-d08/owner-stack.mjs
import * as React from 'react'

console.log(`NODE_ENV=${process.env.NODE_ENV}: typeof captureOwnerStack = ${typeof React.captureOwnerStack}`)
```

Пакет `react` обирає збірку за змінною середовища `NODE_ENV`. Дві команди з теки `spa` запускають скрипт з кожною:

```bash
NODE_ENV=production node src/lab/f2-d08/owner-stack.mjs
NODE_ENV=development node src/lab/f2-d08/owner-stack.mjs
```

Вони надрукували:

```text
NODE_ENV=production: typeof captureOwnerStack = undefined
NODE_ENV=development: typeof captureOwnerStack = function
```

Тому код, який іде в обидві збірки, має викликати її лише за умови
режиму розробки, як показує розділ `Troubleshooting` тієї сторінки. Якщо скопіювати приклад межі як є, виклик
`React.captureOwnerStack()` у продакшн-збірці кине `TypeError`, бо `undefined` не можна викликати.

### Куди підключають збирач помилок

**Збирач помилок** є сервісом, який отримує звіти про помилки з браузерів користувачів, групує їх і показує, що впало,
у кого й скільки разів. Сьогодні ви його не підключаєте: це тема курсу Next.js, фази 7, дня 9. Але читання дня
показує, як його підключають до тих самих параметрів кореня. Документація Sentry для React 19 радить передати в усі
три параметри `createRoot` функцію `Sentry.reactErrorHandler()`. Межі помилок вона лишає завдання показати запасний
екран для своєї частини сторінки. Розбір читання показує ці приклади докладно. Вам зараз досить помітити, що ваш
обробник `onCaughtError` з практики стоїть саме там, куди пізніше стане обробник збирача.

## Що записати в журнал

Сьогоднішній день не просить нового числа INP. Проте `lazy` є оптимізацією, і головне правило фази каже міряти її до й
після. Найпростіше число для цього — розмір головного JS-файла після gzip зі звіту збірки, як у лекції «Збірка, перший
викот і журнал вимірів». Та лекція дала журналу шість колонок: дата, що змінили, LCP, INP, CLS і розмір головного
JS-файла в КБ після gzip. Для нашої сторінки маршруту рядок міг би бути таким:

```text
| дата | Графік висот через lazy під <Suspense>; vite build, головний JS-файл, до зміни 93.31, окремий файл 23.01 | — | — | — | 70.66 |
```

Три риски означають, що LCP, INP і CLS для цього рядка не міряли. Головне, щоб у рядку стояли обидва числа й те, як їх
отримано.

## Типові хибні уявлення

**«Межа помилок ловить усі помилки всередині себе».** Помилку в `onClick` межа не зловила ні в режимі розробки, ні в
продакшн-збірці: вона дійшла до події `error` вікна, а сторінка лишилася цілою. Помилку в `setTimeout` межа теж не
зловила.

**«Досить огорнути JSX у `try/catch`».** Компонент усередині JSX React викликає пізніше, коли функція вже вийшла з
`try`. У нашому досліді `catch` не спрацював, документ став порожнім, а лінтер позначив цей код правилом
`react-hooks/error-boundaries`.

**«Межа ловить лише помилки рендеру, тому помилка в ефекті вб'є сторінку».** Помилку з `useEffect` межа в нашому
досліді зловила й показала запасний екран. Не ловить вона помилок у коді, який викликає не React, а браузер:
обробники, таймери, функції після `await`.

**«`<Suspense>` показує запасний вміст, поки ефект завантажує дані».** Межа не бачить запитів з ефектів. Вона реагує
лише на ледачий код і на обіцянки, які читає `use`.

**«Ледачий компонент завжди пришвидшує сторінку».** Виграш є лише тоді, коли важкий модуль потрібен не одразу. У
нашому замірі перше малювання настало приблизно на 120 мс раніше, але графік після клацання чекав ще 538 мс. Для
компонента, який видно на кожному відкритті, це лише зайвий запит.

**«Якщо я передав `onCaughtError`, React далі друкує свою помилку».** Ваш обробник заміняє типовий. З власним
`onUncaughtError` зникли і запис у консолі, і подія `error` вікна.

**«Стек компонентів у продакшн-збірці марний».** Він є, тільки імена стиснуті: `ie` замість `StopRow`, `x` замість
межі. Карти коду повертають справжні імена.

**«Запасний екран можна зробити будь-яким».** Якщо він сам упаде, помилку зловить зовнішня межа, а початкова причина
не потрапить у жоден обробник. Запасний екран має бути найпростішим кодом на сторінці.

## Як це проявиться далі в React

- **Фаза 3, день «Маршрути».** Довідник очікує від маршрутизаторів із підтримкою Suspense, що вони загортають
  навігацію в перехід. Тоді стара сторінка лишається на екрані, поки нова завантажується, як вкладка карти в
  сьогоднішньому досліді.
- **Фаза 4, день «Стрімінг на сервері».** Сервер надсилає HTML частинами, і межі `<Suspense>` визначають ці частини:
  спершу йде все, що стоїть над межами, разом із запасним вмістом, а потім вміст кожної межі. Пастка того дня, одна
  межа над усією сторінкою, є продовженням сьогоднішньої поради про те, де ставити межі.
- **Фаза 5, день «Розділення коду».** Там ви розділятимете код за маршрутами, і `lazy` під `<Suspense>` буде одним із
  двох способів.
- **Фаза 5, день «Викот статики як слід».** Стара вкладка після викоту просить чанк, якого вже немає на сервері. Це
  відхилене завантаження `lazy`, яке ловить межа помилок і пропонує оновити сторінку.
- **Курс Next.js, фаза 7, день 9.** Там до параметрів `createRoot`, які ви сьогодні заповнили власним кодом,
  підключають збирач помилок і карти коду.

## Перевірте себе

**1. Компонент `Report` огорнуто в `lazy`, а вище в дереві немає жодної межі `<Suspense>`. Ви ставите межу навколо
`<App />` у `main.tsx`. Що побачить людина, поки модуль звіту вантажиться, і чому ця межа погана?**

<details><summary>Відповідь</summary>

Найближчою межею буде межа навколо всього застосунку, тому її запасний вміст закриє всю сторінку, хоча чекає лише
звіт. Межу варто поставити безпосередньо навколо `Report` чи навколо тієї частини, яка має з'являтися разом із ним.

</details>

**2. Ви клацаєте на кнопку, яка вперше показує ледачий компонент. Через скільки після клацання браузер просить файл
компонента і що людина бачить до його приходу?**

<details><summary>Відповідь</summary>

Браузер просить файл, щойно React уперше рендерить ледачий компонент, тобто одразу після клацання: у нашому замірі
через 13 мс. Поки файл іде, найближча межа `<Suspense>` показує свій `fallback`. Наступні рендери файла вже не просять,
бо React запам'ятовує результат `load`.

</details>

**3. Вкладка вже показана, а людина перемикається на іншу, ледачу. Як зробити, щоб стара вкладка лишалася на екрані,
поки нова вантажиться, і що станеться, якщо перемикання загорнути у `flushSync`?**

<details><summary>Відповідь</summary>

Перемикання загортають у `startTransition`. Нетермінове оновлення дозволяє React почекати модуля, не ховаючи
показаного вмісту. `flushSync` робить оновлення негайним, а негайне оновлення відкласти не можна, тому межа сховає
стару вкладку стилем `display: none` і покаже запасний вміст.

</details>

**4. Навіщо межі два методи? Чому не можна записати звіт збирачу в `getDerivedStateFromError`?**

<details><summary>Відповідь</summary>

`getDerivedStateFromError` React викликає під час рендеру, щоб отримати новий стан межі. Він має бути чистим, бо
рендер може повторюватися, як у нашому досліді, де React двічі пробував відрендерити зламаний список.
`componentDidCatch` React викликає один раз, коли запасний екран уже в документі, і тут дозволено побічні дії, зокрема
звіт збирачу.

</details>

**5. Кнопка «Зберегти» кидає помилку в `onClick`. Межа навколо кнопки нічого не показала. Чому, і як показати людині
повідомлення?**

<details><summary>Відповідь</summary>

Обробник виконується після рендеру, і React передає його помилку функції `reportError`, тобто вікну, а не межі. Межі
нема чого замінювати, бо дерево ціле. Повідомлення показують так: огортають код обробника в `try/catch`, а в `catch`
кладуть текст повідомлення в стан.

</details>

**6. Ви передали в `createRoot` власний `onUncaughtError`, який лише пише в консоль. Що зникло порівняно з типовою
поведінкою?**

<details><summary>Відповідь</summary>

Зникла передача помилки в `reportError`, тому подія `error` вікна вже не настає і консоль не показує `Uncaught
TypeError`. Зникла й порада React поставити межу. Ваш обробник заміняє типовий повністю, тож тепер ви самі вирішуєте,
куди передати помилку.

</details>

**7. У продакшн-збірці стек компонентів починається рядками `at ie`, `at ol`, `at S`. Чому імена такі і як дізнатися
справжні?**

<details><summary>Відповідь</summary>

Збирач стиснув імена функцій, щоб файл був меншим, тому `StopRow` став `ie`. Рядок `at ol` має справжнє ім'я, бо це тег
HTML, а не функція. Справжні імена компонентів повертають карти коду, які зберігають відповідність між стиснутим кодом
і вихідним.

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| динамічний імпорт | вираз `import('./файл')`, який завантажує модуль, коли до нього дійшов код, і повертає обіцянку |
| чанк | окремий файл збірки, у який збирач кладе динамічно імпортований модуль |
| `lazy` | функція React, яка робить із функції завантаження компонент; модуль вантажиться при першому рендері |
| чекати (suspend) | стан компонента, який не може завершити рендер, бо його код чи дані ще не готові |
| межа `<Suspense>` | місце в дереві, яке показує запасний вміст, поки щось усередині чекає |
| запасний вміст (`fallback`) | те, що межа показує замість справжнього вмісту |
| клас | шаблон, за яким `new` створює об'єкти з однаковими полями й методами |
| поле класу | змінна, яку отримує кожен об'єкт класу, наприклад `state = { hasError: false }` |
| `this` | об'єкт, якому належить метод, що зараз виконується |
| статичний метод | метод, що належить самому класу, а не його об'єктам; позначається словом `static` |
| `extends`, `super` | наслідування від батьківського класу і виклик його конструктора чи методу |
| межа помилок | компонент-клас, який ловить помилки рендеру нащадків і показує запасний екран |
| `getDerivedStateFromError` | статичний метод межі: повертає стан, з яким межа покаже запасний екран; має бути чистим |
| `componentDidCatch` | метод межі для побічних дій, наприклад звіту; отримує `componentStack` |
| стек компонентів | перелік компонентів від того, що впав, до кореня |
| стек власників | перелік компонентів, які створили той, що впав; доступний лише в режимі розробки |
| `onCaughtError`, `onUncaughtError`, `onRecoverableError` | параметри `createRoot` для помилок, які зловила межа, які не зловила жодна, і від яких React оговтався |
| `reportError` | функція браузера, яка повідомляє про помилку як про неперехоплену й надсилає подію `error` вікна |
| карта коду | файл, що зберігає відповідність між стиснутим кодом збірки і вихідним кодом |
| збирач помилок | сервіс, який отримує звіти про помилки з браузерів користувачів і групує їх |
| FCP | First Contentful Paint, момент, коли браузер уперше намалював текст чи зображення сторінки |

## Що читати далі

- [Розбір читання до цього дня](../reading/f2-d08-reading.md): що саме написано на сторінках `<Suspense>`, `lazy`,
  `Component`, `createRoot` і двох сторінках Sentry, і де що шукати.
- `<Suspense>`: сторінка довідника React; розділи про вкладені межі, про перехід і про скидання межі ключем.
- `lazy`: сторінка довідника React; коротка, з розділом `Troubleshooting`.
- `Component`: сторінка довідника React; розділ про межі помилок і довідка про `getDerivedStateFromError` та
  `componentDidCatch`.
- `createRoot`: сторінка довідника React; розділ `Error logging in production`.
- React 19 Upgrade Guide: посібник з переходу на React 19; розділ про те, що помилки рендеру більше не кидаються
  вдруге.
- `useTransition`: сторінка довідника React; розділ про показ помилки межею.

---

Лекцію написано для цього курсу. Вона спирається на документацію React, посібник з переходу на React 19, документацію
Sentry для React і на власне читання вихідного коду пакета `react-dom` 19.3.1, яке може не збігтися з іншими версіями.
Приклади коду з документації React наведено за ліцензією CC BY 4.0, решту переказано своїми словами, а права на ці
тексти належать їхнім авторам.
