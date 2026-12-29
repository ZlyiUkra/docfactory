# Лекція. Фаза 1, день 16. Синхронізація ефектами

Досі компоненти лише обчислювали розмітку й відповідали на клацання. Ця лекція пояснює, що робити, коли компонент має
працювати з чимось поза React весь час, поки він на екрані: тримати з'єднання з сервером, слухати подію вікна, рухати
таймер або завантажувати дані. Скільки займає кожна частина, сказано в розділі «Як читати цю лекцію».

Приклади запущено на React 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node. Вивід під прикладами
справжній. Типи перевірено компілятором `tsc` версії 6.0, а лінт перевірено ESLint із тим самим набором правил
`react-hooks`, що й у проєкті `spa`. Частину тверджень jsdom перевірити не може, тому ми запустили їх у Chrome 157 без
вікна на сервері розробки Vite й на зібраному застосунку через `vite preview`. Біля кожного такого твердження сказано,
де воно перевірялося. Перевіряючи файли лекції, ми ще раз запустили всі сторінки для браузера в Chrome 158 без вікна,
і рядки консолі та сервера збіглися з наведеними.

Застереження про версію компілятора: у перших лекціях про TypeScript команда `tsc` мала версію 7, а в проєкті `spa`
вона має версію 6.0. Це вимушене обмеження через ESLint. ESLint читає файли TypeScript через пакет
`typescript-eslint`, а цей пакет у версії 8.72 працює лише з TypeScript, нижчим за 6.1. Тому версію TypeScript у `spa`
закріплено на 6.0. Коли `typescript-eslint` запрацює з TypeScript 7, обмеження можна буде зняти.

Приклади цієї лекції можна запустити самому. Кожен приклад є окремим файлом у теці `spa/src/lab/f1-d16/`. Файл, ім'я
якого закінчується на `.test.tsx`, Vitest запускає як тест, а над ним стоїть команда, яка запускає його з теки `spa`.
Прапорець `--disable-console-intercept` у кінці команди просить Vitest друкувати кожен `console.log` одразу, без
службового заголовка над ним. У блоках виводу стоять лише рядки, які надрукував сам код, а підсумок Vitest ми не
показуємо. Кілька файлів теки не є тестами: у них лежать замінник сервера, компоненти й сценарії, які беруть кілька
дослідів рядком `import`. Досліди для браузера лежать у підтеці `browser`, кожен у власній теці зі своїм `index.html`,
тому міняти `src/main.tsx` вашого проєкту не треба. Частина прикладів навмисно порушує правила, і `tsc` та лінтер
знайдуть ці порушення, коли перевірятимуть увесь `spa/src`. Тому теку `spa/src/lab/f1-d16/` треба видалити, але не
одразу. Файлами частини 1 `feed.ts`, `leaky.tsx` і `scoreboard.tsx` користується частина 2, а сервером
`words-server.mjs` із частини 3 користується частина 4. Після частини 1 видаліть лише файл `async-effect.tsx`, бо в
цій теці помилка типів є тільки в ньому. Усю теку видаліть після лекції частини 4. В обох місцях про це нагадає
практика. Вона лежить в іншій теці, `spa/src/lessons/f1-d16/`, і від видалення не постраждає.

Практика дня просить підключитися до кімнати чату й завантажити дані кімнати через вигаданий сервер, який замінює
мережу. Щоб не показувати готового розв'язку, лекція бере інші об'єкти: табло матчу, слайд-шоу, автозбереження чернетки й картку слова зі словника.

**Після лекції ви зможете пояснити:**

- чим ефект відрізняється від коду рендеру й від обробника події;
- у який момент React запускає ефект і що вже є в документі на цей момент;
- чим різняться ефект без списку залежностей, ефект із порожнім списком і ефект зі списком значень;
- коли React викликає функцію прибирання і яке значення вона бачить;
- навіщо `<StrictMode>` у розробці запускає ефект, прибирання й знову ефект, чому вимикати це не треба;
- як прибирання зупиняє таймер, який пережив би компонент;
- чому стара відповідь із мережі може перезаписати нову і як це зупиняє прапорець `ignore`;
- що робить `AbortController` і чому самого його недостатньо;
- чому прапорець не прибирає з екрана старі дані, поки нова відповідь іде;
- що саме побачити в лозі розробки й у лозі збірки.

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
| 1 | Що таке ефект | табло, яке має бути підключене; тіло, обробник і ефект; коли запускається ефект; список залежностей і три його варіанти; ефект, який запускає сам себе; прибирання і його порядок | 30 хвилин | написати ефект зі списком залежностей і прибиранням і пояснити кожен рядок журналу запусків |
| 2 | Перевірка `<StrictMode>`, таймери й підписки | додатковий запуск ефекту в `<StrictMode>` і чому його не вимикають; запобіжник у ref; таймер, який пережив компонент; таймер для кожного рендеру в автозбереженні; підписка на подію; вузол документа й діалог; що не є ефектом | 40 хвилин | прибрати таймер і підписку під час зникнення компонента і відрізнити ефект від дії, яку має робити обробник |
| 3 | Запит у мережу | гонка відповідей у ефекті; прапорець `ignore`; `AbortController` і обробник `AbortError`; чому самого контролера недостатньо; стара відповідь, поки нова в дорозі; чому не можна записати стан прямо в тілі ефекту | 30 хвилин | завантажити дані в ефекті так, щоб застаріла відповідь не потрапила в стан, а чужі дані не з'являлися на екрані |
| 4 | Розробка, збірка й підсумок | як порівняти журнал розробки й збірки; дві пастки `vite preview`; ефекти й рецепт; типові хибні уявлення; запитання за всю лекцію | 20 хвилин | порівняти поведінку ефектів на сервері розробки й у зібраному застосунку |

**Разом на всю лекцію:** 120 хвилин.

## Частина 1 з 4. Що таке ефект

Ця частина пояснює, що таке ефект і навіщо він потрібен. Ви побачите, чому з'єднання табло не можна відкривати в тілі
компонента, коли React запускає ефект, як список залежностей вирішує, чи запускати його знову, і як прибирання
скасовує зроблене.

## Табло, яке має бути підключене

Ви робите табло футбольного матчу. Поки табло на екрані, воно має бути підключене до стрічки подій цього матчу, а коли
табло зникло, стрічку треба закрити. Сервер ми заміняємо маленькою функцією, яка лише записує дії в журнал і рахує
відкриті стрічки. Вона лежить в окремому файлі `feed.ts`, бо нею користуються майже всі досліди лекції. Функція
`resetFeed` наприкінці файла повертає журнал і лічильник до початку:

Файл `spa/src/lab/f1-d16/feed.ts`:

```ts
export const log: string[] = [] // журнал дій
let active = 0 // скільки стрічок зараз відкрито

export function createFeed(matchId: string) {
  return {
    open() { active++; log.push('open ' + matchId) },
    close() { active--; log.push('close ' + matchId) },
  }
}

// Друкує журнал і лічильник, а потім очищує журнал для наступного кроку досліду.
export function report(title: string) {
  console.log(title + ': ' + log.join(', ') + ' | відкритих стрічок: ' + active)
  log.length = 0
}

// Повертає журнал і лічильник до початку, щоб кожен тест починав із порожнього журналу.
export function resetFeed() {
  log.length = 0
  active = 0
}
```

Де викликати `open()`? Перше, що спадає на думку, це тіло компонента:

Частина файла `spa/src/lab/f1-d16/body.test.tsx`, окремо не запускається:

```tsx
function FeedInBody({ matchId }: { matchId: string }) {
  const feed = createFeed(matchId)
  feed.open()
  return <h2>Матч {matchId}</h2>
}
```

Перевіримо цей компонент тестом. Перший рядок файлу вмикає jsdom, а функції `beforeEach` і `afterEach` дають кожному
тесту чистий початок: перша перед тестом очищає журнал, а друга після тесту прибирає компонент з екрана. Тест показує
компонент, викликає його ще двічі з тим самим матчем і прибирає з екрана:

Файл `spa/src/lab/f1-d16/body.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/body.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { cleanup, render } from '@testing-library/react'
import { afterEach, beforeEach, test } from 'vitest'
import { createFeed, report, resetFeed } from './feed.ts'

function FeedInBody({ matchId }: { matchId: string }) {
  const feed = createFeed(matchId)
  feed.open()
  return <h2>Матч {matchId}</h2>
}

beforeEach(resetFeed) // кожен тест починає з порожнього журналу
afterEach(cleanup) // прибирає з екрана все, що лишив попередній тест

test('тіло компонента', () => {
  const { rerender, unmount } = render(<FeedInBody matchId="кубок" />) // перший рендер
  rerender(<FeedInBody matchId="кубок" />) // другий рендер
  rerender(<FeedInBody matchId="кубок" />) // третій рендер
  unmount() // компонент зникає з екрана
  report('у тілі компонента, три рендери й зникнення')
})
```

Ось що надрукував цей тест:

```text
у тілі компонента, три рендери й зникнення: open кубок, open кубок, open кубок | відкритих стрічок: 3
```

Три рендери дали три з'єднання, і жодне не закрилося. Лекція «Чистота й дерево» пояснила причину: тіло компонента має
лише обчислювати розмітку, а React вправі викликати його скільки завгодно разів. Відкрити з'єднання означає змінити
щось поза компонентом, тому тіло для цього не годиться.

Другий кандидат це обробник події. Обробник існує саме для дій, але він запускається лише тоді, коли людина щось
зробила. Табло немає на що чекати: людина могла прийти на сторінку за посиланням, повернутися кнопкою «назад» або
відкрити вкладку. Дія потрібна тому, що компонент показано на екрані, і жодного клацання для цього немає.

Для такого випадку існує третій вид коду, який називають **ефектом**. Ефект є кодом, який React запускає після
рендеру, щоб узгодити компонент із системою поза React. Таке узгодження називають **синхронізацією**, а система поза
React є зовнішньою системою: мережа, таймер браузера, подія вікна, сторонній віджет.

| Вид коду | Що його запускає | Що він має право робити |
|----------|------------------|-------------------------|
| тіло компонента | сам рендер | лише обчислювати розмітку |
| обробник події | конкретна дія людини | дії, спричинені цією подією |
| ефект | сам факт показу на екрані й зміна значень, від яких він залежить | синхронізацію із зовнішньою системою |

Запитання для вибору просте: чому цей код має виконатися? Якщо тому, що людина натиснула кнопку, це обробник. Якщо
тому, що компонент видно на екрані, це ефект. Наступна лекція, «Коли ефект не потрібен», присвячена тому, щоб не
писати ефект там, де зовнішньої системи немає.

## Оголошення: коли запускається ефект

Хук `useEffect` приймає функцію й просить React виконати її пізніше. Лекція «Рендер, коміт і знімок стану» поділила
оновлення на два кроки: **рендер**, коли React викликає компоненти, і **коміт**, коли React вносить зміни в документ.
Ефект запускається наприкінці коміту. Цей компонент порівнює, що бачить тіло й що бачить ефект:

Частина файла `spa/src/lab/f1-d16/when-runs.test.tsx`, окремо не запускається:

```tsx
function WhenRuns() {
  log.push('тіло: заголовок є? ' + (document.querySelector('h2') !== null))
  useEffect(() => {
    log.push('ефект: заголовок є? ' + (document.querySelector('h2') !== null))
  })
  return <h2>Табло</h2>
}
```

Ось увесь файл. Тест показує компонент і друкує журнал:

Файл `spa/src/lab/f1-d16/when-runs.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/when-runs.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useEffect } from 'react'
import { cleanup, render } from '@testing-library/react'
import { afterEach, beforeEach, test } from 'vitest'
import { log, resetFeed } from './feed.ts'

function WhenRuns() {
  log.push('тіло: заголовок є? ' + (document.querySelector('h2') !== null))
  useEffect(() => {
    log.push('ефект: заголовок є? ' + (document.querySelector('h2') !== null))
  })
  return <h2>Табло</h2>
}

beforeEach(resetFeed) // кожен тест починає з порожнього журналу
afterEach(cleanup) // прибирає з екрана все, що лишив попередній тест

test('коли запускається ефект', () => {
  render(<WhenRuns />)
  console.log(log.join('\n'))
})
```

```text
тіло: заголовок є? false
ефект: заголовок є? true
```

Запис у журнал у тілі робить компонент нечистим, і так ми робимо лише заради цього досліду. Тіло виконується, поки
React ще не знає, яку розмітку ви повернете, тому заголовка немає. Ефект виконується вже після коміту, і заголовок у
документі є.

Чи встиг браузер намалювати нову сторінку до запуску ефекту, залежить від причини оновлення. Довідник `useEffect` у
розділі `Caveats` каже, що ефект, не спричинений взаємодією, зазвичай запускається після малювання, а ефект,
спричинений клацанням, може запуститися до нього. Лекція «Спільний стан і скидання стану» заміряла цю різницю в
браузері. Для синхронізації досить знати, що документ уже оновлено.

Функцію ефекту не можна робити `async`. Вона має повертати нічого або функцію прибирання, а `async`-функція повертає
проміс. Лекція «Асинхронність» згадувала цю межу, а компілятор її не пропускає. Ось файл із таким записом:

Файл `spa/src/lab/f1-d16/async-effect.tsx`:

```tsx
import { useEffect, useState } from 'react'

// Ефект оголошено як async-функцію: компілятор такого не пропускає.
export function AsyncEffect({ word }: { word: string }) {
  const [meaning, setMeaning] = useState('')
  useEffect(async () => {
    const response = await fetch('/api/words?word=' + word)
    setMeaning(await response.text())
  }, [word])
  return <p>{meaning}</p>
}
```

Команда `npx tsc --noEmit -p tsconfig.app.json --pretty false`, запущена з теки `spa`, друкує про нього:

```text
src/lab/f1-d16/async-effect.tsx(6,13): error TS2345: Argument of type '() => Promise<void>' is not assignable to parameter of type 'EffectCallback'.
  Type 'Promise<void>' is not assignable to type 'void | Destructor'.
```

Тому асинхронну функцію пишуть усередині ефекту й одразу викликають. Так зроблено в частині 3, у розділі «Прапорець
`ignore`».

## Залежності: коли ефект запускається знову

Без другого аргументу ефект запускається після кожного коміту. Для з'єднання це погано: кожна літера в полі нотатки
перепідключала б табло. Другий аргумент називають **списком залежностей**. Це масив значень, які ефект читає. React
порівнює кожне значення зі значенням попереднього рендеру функцією `Object.is` і запускає ефект знову, лише якщо хоч
одне змінилося.

Ось три варіанти одного компонента, який має ще поле нотатки у власному стані. Сценарій однаковий: показати матч
«кубок», ввести дві літери в нотатку, перейти на матч «ліга». Показано варіант зі списком `[matchId]`, а два інші
відрізняються лише останнім рядком ефекту:

Частина файла `spa/src/lab/f1-d16/deps.test.tsx`, окремо не запускається:

```tsx
function WithList({ matchId }: { matchId: string }) {
  const [note, setNote] = useState('')
  useEffect(() => {
    const feed = createFeed(matchId)
    feed.open()
  }, [matchId])
  return <input aria-label="нотатка" value={note} onChange={(e) => setNote(e.target.value)} />
}
```

Компонент `WithoutList` закінчує ефект рядком `})`, а компонент `EmptyList` рядком `}, [])`. Усе інше в них таке саме.
Ось увесь файл із трьома варіантами й тестом, який проводить кожен варіант через один сценарій:

Файл `spa/src/lab/f1-d16/deps.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/deps.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useEffect, useState, type ReactNode } from 'react'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, test } from 'vitest'
import { createFeed, log, resetFeed } from './feed.ts'

function WithList({ matchId }: { matchId: string }) {
  const [note, setNote] = useState('')
  useEffect(() => {
    const feed = createFeed(matchId)
    feed.open()
  }, [matchId])
  return <input aria-label="нотатка" value={note} onChange={(e) => setNote(e.target.value)} />
}

function WithoutList({ matchId }: { matchId: string }) {
  const [note, setNote] = useState('')
  useEffect(() => {
    const feed = createFeed(matchId)
    feed.open()
  })
  return <input aria-label="нотатка" value={note} onChange={(e) => setNote(e.target.value)} />
}

function EmptyList({ matchId }: { matchId: string }) {
  const [note, setNote] = useState('')
  useEffect(() => {
    const feed = createFeed(matchId)
    feed.open()
  }, [])
  return <input aria-label="нотатка" value={note} onChange={(e) => setNote(e.target.value)} />
}

function scenario(title: string, Note: (props: { matchId: string }) => ReactNode) {
  const { rerender } = render(<Note matchId="кубок" />)
  const input = screen.getByLabelText('нотатка')
  fireEvent.change(input, { target: { value: 'г' } }) // перша літера
  fireEvent.change(input, { target: { value: 'го' } }) // друга літера
  rerender(<Note matchId="ліга" />) // перехід на інший матч
  console.log(title + ' | ' + log.join(', '))
}

beforeEach(resetFeed) // кожен тест починає з порожнього журналу
afterEach(cleanup) // прибирає з екрана все, що лишив попередній тест

test('без списку', () => {
  scenario('без списку', WithoutList)
})

test('порожній список', () => {
  scenario('порожній список', EmptyList)
})

test('зі списком', () => {
  scenario('[matchId]', WithList)
})
```

```text
без списку | open кубок, open кубок, open кубок, open ліга
порожній список | open кубок
[matchId] | open кубок, open ліга
```

| Запис | Коли запускається ефект | Що сталося тут |
|-------|-------------------------|----------------|
| `useEffect(fn)` | після кожного коміту | літери в нотатці запустили ефект ще двічі |
| `useEffect(fn, [])` | лише коли компонент з'явився | новий матч не відкрив нової стрічки, тому табло показує «ліга», а підключене до «кубка» |
| `useEffect(fn, [matchId])` | коли компонент з'явився і коли змінився `matchId` | одне відкриття на кожен матч |

Другий рядок таблиці показує найважливіше: порожній список не є способом сказати «запусти один раз». Це твердження, що
ефект не читає нічого, що може змінитися. Тут воно хибне, бо ефект читає `matchId`. Лінт вашого проєкту повідомляє про
це правилом `react-hooks/exhaustive-deps`, яке показувала лекція «Проєкт: Vite, лінт, TypeScript». Список залежностей
ви не обираєте на власний розсуд: його визначає код ефекту. Що робити, коли зайва залежність заважає, пояснює тема
«Залежності ефекту й власні хуки».

Об'єкт ref і функції `set` у список можна не писати. Сторінка `Synchronizing with Effects` пояснює причину: React
гарантує, що вони лишаються тими самими між рендерами, тому ніколи самі не запустять ефект. Лекція «Ref» показала, що
зміна поля `current` теж не запускає ефект, бо React її не помічає.

### Ефект, який запускає сам себе

Ефект запускається після рендеру, а запис у стан просить новий рендер. Якщо ефект без списку записує стан, виходить
цикл:

Частина файла `spa/src/lab/f1-d16/endless.test.tsx`, окремо не запускається:

```tsx
function Endless() {
  const [count, setCount] = useState(0)
  useEffect(() => {
    if (count < 200) setCount(count + 1)
  })
  return <p>{count}</p>
}
```

Тест показує компонент і збирає все, що React друкує через `console.error`:

Файл `spa/src/lab/f1-d16/endless.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/endless.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useEffect, useState } from 'react'
import { render } from '@testing-library/react'
import { test, vi } from 'vitest'

function Endless() {
  const [count, setCount] = useState(0)
  useEffect(() => {
    if (count < 200) setCount(count + 1)
  })
  return <p>{count}</p>
}

test('ефект запускає сам себе', () => {
  // vi.spyOn перехоплює console.error, а mockImplementation записує текст замість друку.
  const messages: string[] = []
  const spy = vi.spyOn(console, 'error').mockImplementation((text) => {
    messages.push(String(text))
  })
  render(<Endless />)
  spy.mockRestore() // повертаємо справжній console.error
  console.log(
    'цикл | екран: ' + document.querySelector('p')?.textContent +
      ' | повідомлень: ' + messages.length + ' | перше: ' + messages[0],
  )
})
```

```text
цикл | екран: 200 | повідомлень: 3 | перше: Maximum update depth exceeded. This can happen when a component calls setState inside useEffect, but useEffect either doesn't have a dependency array, or one of the dependencies changes on every render.
```

Число 200 на екрані означає, що ефект записав стан 200 разів і зупинився лише через свою умову. Повідомлення React є
попередженням, яке цикла не перериває. Умова `count < 200` стоїть лише заради досліду. Перша версія нашого досліду
була без неї, і тест завис, поки ми його не зупинили. Отже, React не обриває такий цикл винятком, а лише друкує
повідомлення в консоль, і компонент продовжує рендеритися. У браузері ми цього не запускали. Лінт заздалегідь
повідомляє про такий запис двома правилами, `exhaustive-deps` і `set-state-in-effect`.

## Прибирання: як скасувати зроблене

Додамо до нашого табло перехід на інший матч і зникнення. Спершу ефект без прибирання:

Файл `spa/src/lab/f1-d16/leaky.tsx`:

```tsx
import { useEffect } from 'react'
import { createFeed } from './feed.ts'

export function Leaky({ matchId }: { matchId: string }) {
  useEffect(() => {
    const feed = createFeed(matchId)
    feed.open()
  }, [matchId])
  return <h2>Матч {matchId}</h2>
}
```

Тест показує матч «кубок», переходить на матч «ліга» і прибирає компонент з екрана:

Файл `spa/src/lab/f1-d16/leaky.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/leaky.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { cleanup, render } from '@testing-library/react'
import { afterEach, beforeEach, test } from 'vitest'
import { report, resetFeed } from './feed.ts'
import { Leaky } from './leaky.tsx'

beforeEach(resetFeed) // кожен тест починає з порожнього журналу
afterEach(cleanup) // прибирає з екрана все, що лишив попередній тест

test('без прибирання', () => {
  const { rerender, unmount } = render(<Leaky matchId="кубок" />)
  rerender(<Leaky matchId="ліга" />)
  unmount()
  report('без прибирання')
})
```

```text
без прибирання: open кубок, open ліга | відкритих стрічок: 2
```

Компонента вже немає, а обидві стрічки досі відкриті. Програма тримає ресурс, який ніхто не використовує, і таку
помилку називають **витоком**. Лекція «Чистота й дерево» коротко показала це на таймері.

Щоб виправити витік, ефект повертає функцію, яку називають **функцією прибирання**. Вона скасовує те, що зробив цей
запуск ефекту:

Файл `spa/src/lab/f1-d16/scoreboard.tsx`:

```tsx
import { useEffect } from 'react'
import { createFeed } from './feed.ts'

export function Scoreboard({ matchId }: { matchId: string }) {
  useEffect(() => {
    const feed = createFeed(matchId)
    feed.open()
    return () => {
      feed.close()
    }
  }, [matchId])
  return <h2>Матч {matchId}</h2>
}
```

Тест проводить компонент через той самий перехід, а перед ним додає ще один рендер із тим самим матчем:

Файл `spa/src/lab/f1-d16/scoreboard.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/scoreboard.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { cleanup, render } from '@testing-library/react'
import { afterEach, beforeEach, test } from 'vitest'
import { report, resetFeed } from './feed.ts'
import { Scoreboard } from './scoreboard.tsx'

beforeEach(resetFeed) // кожен тест починає з порожнього журналу
afterEach(cleanup) // прибирає з екрана все, що лишив попередній тест

test('з прибиранням', () => {
  const { rerender, unmount } = render(<Scoreboard matchId="кубок" />)
  rerender(<Scoreboard matchId="кубок" />) // рендер із тим самим матчем
  rerender(<Scoreboard matchId="ліга" />)
  unmount()
  report('з прибиранням')
})
```

```text
з прибиранням: open кубок, close кубок, open ліга, close ліга | відкритих стрічок: 0
```

Простежимо цей журнал по кроках. Сценарій містить показ, повторний рендер із тим самим матчем, перехід на новий матч і
зникнення.

| Крок | Що зробив React | Що він порівняв | Що опинилося в журналі |
|------|-----------------|-----------------|------------------------|
| показ, матч «кубок» | запустив ефект | порівнювати нема з чим | `open кубок` |
| рендер, той самий матч | не запустив нічого | `кубок` і `кубок` однакові | нічого |
| рендер, матч «ліга» | викликав старе прибирання, потім новий ефект | `ліга` і `кубок` різні | `close кубок`, `open ліга` |
| компонент зник | викликав останнє прибирання | нічого | `close ліга` |

Отже, React викликає прибирання перед кожним наступним запуском ефекту й востаннє тоді, коли компонент зникає. На
третьому кроці зверніть увагу на порядок: спочатку прибирання старого запуску, а потім новий запуск. Тому одночасно
ніколи не живуть дві стрічки.

Зверніть увагу й на назву: прибирання закрило саме «кубок», хоч у пропсі вже лежить «ліга». Чому так, спробуйте
пояснити самі в загадці, з якої починається теорія цієї частини. Пояснення стоїть у частині 2, у розділі «Навіщо
`<StrictMode>` запускає ефект двічі».

Прибирання має дзеркально скасовувати те, що зробив ефект. Довідник `useEffect` у розділі `Troubleshooting` називає
прибирання без відповідного коду запуску поганою ознакою. Якщо вам хочеться написати «при зникненні зроби щось»,
перевірте, яку саме дію ефекту це скасовує.

## Що винести з частини 1

- Тіло компонента лише обчислює розмітку, обробник робить дії, спричинені подією, а ефект синхронізує компонент із
  зовнішньою системою, поки компонент на екрані.
- Ефект запускається наприкінці коміту, коли документ уже оновлено. Функція ефекту не може бути `async`.
- Без списку залежностей ефект запускається після кожного коміту, з порожнім лише після появи, а зі списком ще й тоді,
  коли змінилося одне з його значень.
- Порожній список не означає «один раз»: це твердження, що ефект не читає нічого змінного. Список визначає код ефекту.
- Ефект, що без списку записує стан, запускає сам себе, і React лише друкує попередження.
- Прибирання React викликає перед наступним запуском і під час зникнення. Воно скасовує той запуск ефекту, який його
  повернув.

## Зупинка після частини 1: перевірте себе

**1. Чому з'єднання не можна відкривати в тілі компонента?**

<details><summary>Відповідь</summary>

React вправі викликати тіло скільки завгодно разів, і кожен виклик відкриє ще одне з'єднання. Тіло має лише
обчислювати розмітку.

</details>

**2. Ефект читає `matchId`, а список залежностей порожній. Що станеться, коли матч зміниться?**

<details><summary>Відповідь</summary>

Ефект не запуститься знову, тому табло покаже новий матч, а підключене буде до старого. Лінт повідомить про пропущену
залежність.

</details>

**3. Матч змінився з «кубок» на «ліга». У якому порядку React викличе прибирання й ефект і що закриє прибирання?**

<details><summary>Відповідь</summary>

Спершу прибирання старого запуску, потім новий ефект. Прибирання закриє «кубок», тобто з'єднання, яке відкрив старий
запуск.

</details>

## Частина 2 з 4. Перевірка `<StrictMode>`, таймери й підписки

Перша частина показала ефект із прибиранням. Ця частина пояснює, навіщо `<StrictMode>` у розробці запускає ефект
двічі, а потім застосовує прибирання до таймерів, підписок на події та діалогів. Наприкінці ви побачите дію, яку
прибирання скасувати не може, і зрозумієте, що їй місце в обробнику.

## Навіщо `<StrictMode>` запускає ефект двічі

Лекція «Чистота й дерево» уже сказала, що `<StrictMode>` у розробці викликає тіло компонента двічі. З ефектами він
робить іншу перевірку: одразу після першої появи компонента React один раз виконує прибирання й запускає ефект знову.
Стан і вузли документа при цьому лишаються. Ось наші два варіанти табло в `<StrictMode>`. Файл бере
`Leaky` і `Scoreboard` з їхніх файлів:

Файл `spa/src/lab/f1-d16/strict.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/strict.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode } from 'react'
import { cleanup, render } from '@testing-library/react'
import { afterEach, beforeEach, test } from 'vitest'
import { report, resetFeed } from './feed.ts'
import { Leaky } from './leaky.tsx'
import { Scoreboard } from './scoreboard.tsx'

beforeEach(resetFeed) // кожен тест починає з порожнього журналу
afterEach(cleanup) // прибирає з екрана все, що лишив попередній тест

test('StrictMode без прибирання', () => {
  render(
    <StrictMode>
      <Leaky matchId="кубок" />
    </StrictMode>,
  )
  report('StrictMode, без прибирання, показ')
})

test('StrictMode з прибиранням', () => {
  const app = (matchId: string) => (
    <StrictMode>
      <Scoreboard matchId={matchId} />
    </StrictMode>
  )
  const { rerender, unmount } = render(app('кубок'))
  report('StrictMode, з прибиранням, показ')
  rerender(app('ліга'))
  report('StrictMode, з прибиранням, новий матч')
  unmount()
  report('StrictMode, з прибиранням, зникнення')
})
```

```text
StrictMode, без прибирання, показ: open кубок, open кубок | відкритих стрічок: 2
StrictMode, з прибиранням, показ: open кубок, close кубок, open кубок | відкритих стрічок: 1
StrictMode, з прибиранням, новий матч: close кубок, open ліга | відкритих стрічок: 1
StrictMode, з прибиранням, зникнення: close ліга | відкритих стрічок: 0
```

Навіщо це потрібно? Уявіть, що людина зайшла на табло, пішла в налаштування й повернулася. Компонент зник і з'явився
знову, тому якщо прибирання немає, відкритих стрічок стане дві. Без перевірки таку помилку треба шукати довгими
переходами вручну. `<StrictMode>` імітує цей самий перехід одразу, тому помилка видна в першому рядку журналу.
Перевірка відбувається лише один раз, відразу після появи: при зміні матчу чи зникненні журнал такий самий, як без
обгортки.

Третій рядок виводу показує й те, про що питала загадка частини 1. Прибирання закрило «кубок», хоч у пропсі вже лежить
«ліга». Лекція «Функції та замикання» пояснила, що функція бачить змінні місця, де її створено. Кожен рендер створює
власну функцію ефекту й власну функцію прибирання, і вони замикають, тобто пам'ятають, `feed` та `matchId` свого
рендеру. Сторінка `Synchronizing with Effects` у блоці `Each render has its own Effects` каже про це так: ефект є
частиною результату рендеру.

Правило для правильного прибирання сформульоване на сторінці React так: людина не має відрізнити один запуск ефекту
від послідовності «запуск, прибирання, запуск». Тому в журналі з прибиранням число відкритих стрічок дорівнює одиниці,
і це те саме, що дав би один запуск.

Перевіримо це не в jsdom, а в браузері. У браузері журнал читають у консолі, тому функція `createFeed` тут друкує
кожну дію через `console.log`. Сторінка досліду лежить у теці `browser/strict-board` разом зі своїм `index.html`:

Файл `spa/src/lab/f1-d16/browser/strict-board/main.tsx`:

```tsx
import { StrictMode, useEffect } from 'react'
import { createRoot } from 'react-dom/client'

// У браузері журнал читають у консолі, тому createFeed друкує кожну дію через console.log.
function createFeed(matchId: string) {
  return {
    open() { console.log('open ' + matchId) },
    close() { console.log('close ' + matchId) },
  }
}

function Scoreboard({ matchId }: { matchId: string }) {
  useEffect(() => {
    const feed = createFeed(matchId)
    feed.open()
    return () => {
      feed.close()
    }
  }, [matchId])
  return <h2>Матч {matchId}</h2>
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <Scoreboard matchId="кубок" />
  </StrictMode>,
)
```

Файл `spa/src/lab/f1-d16/browser/strict-board/index.html`:

```html
<!doctype html>
<div id="root"></div>
<script type="module" src="./main.tsx"></script>
```

У Chrome без вікна ми відкрили цю сторінку двічі. Перший раз на сервері розробки, який запускає з теки `spa` команда
`npx vite src/lab/f1-d16/browser/strict-board --config vite.config.ts`. Другий раз у зібраному застосунку: команда
`npx vite build src/lab/f1-d16/browser/strict-board --config vite.config.ts` збирає теку, а команда `npx vite preview
src/lab/f1-d16/browser/strict-board --config vite.config.ts` віддає збірку. Прапорець `--config` потрібен тому, що без
нього Vite шукав би налаштування в самій теці сторінки й не підключив би плагін React. Обидва сервери друкують адресу,
яку треба відкрити в браузері. Крім службових рядків Vite й підказки про React
DevTools, які ми тут і далі не показуємо, у консолі з'явилися такі рядки:

| Де працює застосунок | Рядки журналу | Чому так |
|----------------------|---------------|----------|
| сервер розробки | `open кубок`, `close кубок`, `open кубок` | React із перевірками розробки |
| `vite preview`, тобто зібраний застосунок | `open кубок` | у збірці React не робить цієї перевірки |

Обгортка `<StrictMode>` в обох випадках стояла навколо застосунку. Лекція «Чистота й дерево» також показала межу цієї
перевірки: цикл ефектів з'являється лише тоді, коли обгортка стоїть у корені застосунку. Сторінка React додає ще одне:
у розробці React запускає ефекти знову й тоді, коли ви зберігаєте файл. Цього ми окремо не перевіряли.

### Чому не варто вимикати перевірку

Подивіться, що станеться, якщо забрати обгортку з варіанта без прибирання:

Файл `spa/src/lab/f1-d16/no-strict.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/no-strict.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { cleanup, render } from '@testing-library/react'
import { afterEach, beforeEach, test } from 'vitest'
import { report, resetFeed } from './feed.ts'
import { Leaky } from './leaky.tsx'

beforeEach(resetFeed) // кожен тест починає з порожнього журналу
afterEach(cleanup) // прибирає з екрана все, що лишив попередній тест

test('без StrictMode', () => {
  const { unmount } = render(<Leaky matchId="кубок" />)
  report('без StrictMode, без прибирання, показ')
  unmount()
  report('без StrictMode, без прибирання, зникнення')
})
```

```text
без StrictMode, без прибирання, показ: open кубок | відкритих стрічок: 1
без StrictMode, без прибирання, зникнення:  | відкритих стрічок: 1
```

Перший рядок виглядає правильно: одне відкриття. Другий рядок показує, що помилка нікуди не зникла, бо компонента
немає, а стрічка відкрита. Обгортка лише робила цю помилку видимою одразу. Вимкнути `<StrictMode>` означає прибрати
повідомлення про помилку, а не саму помилку.

Є й друга спокуса: не вимикати перевірку, а обійти її через ref. Сторінка React показує цей запис у розділі `Don't use
refs to prevent Effects from firing`, а ось він на нашому табло:

Частина файла `spa/src/lab/f1-d16/guarded.test.tsx`, окремо не запускається:

```tsx
function Guarded({ matchId }: { matchId: string }) {
  const feedRef = useRef<ReturnType<typeof createFeed> | null>(null)
  useEffect(() => {
    if (feedRef.current === null) {
      feedRef.current = createFeed(matchId)
      feedRef.current.open()
    }
  }, [matchId])
  return <h2>Матч {matchId}</h2>
}
```

Тест ставить компонент у `<StrictMode>`, прибирає його, показує знову й змінює матч:

Файл `spa/src/lab/f1-d16/guarded.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/guarded.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode, useEffect, useRef } from 'react'
import { cleanup, render } from '@testing-library/react'
import { afterEach, beforeEach, test } from 'vitest'
import { createFeed, report, resetFeed } from './feed.ts'

function Guarded({ matchId }: { matchId: string }) {
  const feedRef = useRef<ReturnType<typeof createFeed> | null>(null)
  useEffect(() => {
    if (feedRef.current === null) {
      feedRef.current = createFeed(matchId)
      feedRef.current.open()
    }
  }, [matchId])
  return <h2>Матч {matchId}</h2>
}

beforeEach(resetFeed) // кожен тест починає з порожнього журналу
afterEach(cleanup) // прибирає з екрана все, що лишив попередній тест

test('запобіжник у ref', () => {
  const app = (matchId: string) => (
    <StrictMode>
      <Guarded matchId={matchId} />
    </StrictMode>
  )
  const first = render(app('кубок'))
  report('запобіжник у ref, показ')
  first.unmount()
  report('запобіжник у ref, зникнення')
  const second = render(app('кубок')) // людина повернулася, це новий компонент із новим ref
  report('запобіжник у ref, повернення')
  second.rerender(app('ліга'))
  report('запобіжник у ref, новий матч')
})
```

```text
запобіжник у ref, показ: open кубок | відкритих стрічок: 1
запобіжник у ref, зникнення:  | відкритих стрічок: 1
запобіжник у ref, повернення: open кубок | відкритих стрічок: 2
запобіжник у ref, новий матч:  | відкритих стрічок: 2
```

Перший рядок задовольняє того, хто дивиться лише на подвійний журнал. Під час перевірки `<StrictMode>` ref
зберігається, тому `open` спрацював один раз. Проте компонент зник, не закривши стрічку, а новий показ створив новий
ref і нову стрічку. Останній рядок ще гірший: матч змінився, а ефект нічого не зробив, тому табло лишилося підключеним
до старого матчу.

## Таймер, який пережив компонент

Практика дня «Ref» лишила відкрите запитання: її секундомір не зупиняється, коли компонент зникає. Подивимося, як це
розв'язує прибирання, на іншому об'єкті. Слайд-шоу має кнопки «пуск» і «стоп» та перемикає слайд щосекунди. Перший
варіант тримає ідентифікатор таймера в ref і нічого більше не робить, як навчила та лекція:

Частина файла `spa/src/lab/f1-d16/slides.test.tsx`, окремо не запускається:

```tsx
function SlidesLeaky() {
  const [slide, setSlide] = useState(0)
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null)
  function play() {
    timerRef.current = setInterval(() => {
      ticks++
      setSlide((s) => s + 1)
    }, 1000)
  }
  function pause() {
    if (timerRef.current !== null) clearInterval(timerRef.current)
  }
  return (
    <>
      <p role="status">Слайд {slide}</p>
      <button onClick={play}>пуск</button>
      <button onClick={pause}>стоп</button>
    </>
  )
}
```

Є два способи виправити це прибиранням. Перший спосіб змінює саму думку: таймер працює не тому, що натиснули кнопку, а
тому, що компонент на екрані в стані «грає». Кнопки лише змінюють стан, а таймером керує ефект:

Частина файла `spa/src/lab/f1-d16/slides.test.tsx`, окремо не запускається:

```tsx
function SlidesEffect() {
  const [slide, setSlide] = useState(0)
  const [playing, setPlaying] = useState(false)
  useEffect(() => {
    if (!playing) return
    const timerId = setInterval(() => {
      ticks++
      setSlide((s) => s + 1)
    }, 1000)
    return () => {
      clearInterval(timerId)
    }
  }, [playing])
  return (
    <>
      <p role="status">Слайд {slide}</p>
      <button onClick={() => setPlaying(true)}>пуск</button>
      <button onClick={() => setPlaying(false)}>стоп</button>
    </>
  )
}
```

Ref тут не потрібен, бо ідентифікатор лежить у змінній запуску ефекту, а прибирання її замикає. Рядок `if (!playing)
return` виходить без функції прибирання, бо зупиняти нічого. Клацання «стоп» змінює `playing`, тому React викликає
прибирання, а компонент, що зникає, викликає його теж. Запис `setSlide((s) => s + 1)` бере поточне значення з функції
оновлення, тому `slide` не потрапляє в список залежностей, а зміна слайда не перезапускає таймер.

Другий спосіб лишає обробники й ref, а додає ефект, який лише прибирає:

Частина файла `spa/src/lab/f1-d16/slides.test.tsx`, окремо не запускається:

```tsx
function SlidesRefCleanup() {
  const [slide, setSlide] = useState(0)
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null)
  function play() {
    if (timerRef.current !== null) clearInterval(timerRef.current)
    timerRef.current = setInterval(() => {
      ticks++
      setSlide((s) => s + 1)
    }, 1000)
  }
  function pause() {
    if (timerRef.current !== null) clearInterval(timerRef.current)
  }
  useEffect(() => {
    return () => {
      if (timerRef.current !== null) clearInterval(timerRef.current)
    }
  }, [])
  return (
    <>
      <p role="status">Слайд {slide}</p>
      <button onClick={play}>пуск</button>
      <button onClick={pause}>стоп</button>
    </>
  )
}
```

Перед новим запуском обробник зупиняє попередній таймер: ця пастка показана в лекції «Ref». Тест запускає всі три
варіанти в `<StrictMode>`, клацає «пуск», чекає три секунди, прибирає компонент і чекає ще три секунди. Чекати
по-справжньому не треба: штучні таймери Vitest спрацьовують лише тоді, коли тест сам посуває час. Змінна `ticks` рахує
спрацювання:

Файл `spa/src/lab/f1-d16/slides.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/slides.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode, useEffect, useRef, useState, type ReactNode } from 'react'
import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { test, vi } from 'vitest'

let ticks = 0 // скільки разів спрацював таймер

function SlidesLeaky() {
  const [slide, setSlide] = useState(0)
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null)
  function play() {
    timerRef.current = setInterval(() => {
      ticks++
      setSlide((s) => s + 1)
    }, 1000)
  }
  function pause() {
    if (timerRef.current !== null) clearInterval(timerRef.current)
  }
  return (
    <>
      <p role="status">Слайд {slide}</p>
      <button onClick={play}>пуск</button>
      <button onClick={pause}>стоп</button>
    </>
  )
}

function SlidesEffect() {
  const [slide, setSlide] = useState(0)
  const [playing, setPlaying] = useState(false)
  useEffect(() => {
    if (!playing) return
    const timerId = setInterval(() => {
      ticks++
      setSlide((s) => s + 1)
    }, 1000)
    return () => {
      clearInterval(timerId)
    }
  }, [playing])
  return (
    <>
      <p role="status">Слайд {slide}</p>
      <button onClick={() => setPlaying(true)}>пуск</button>
      <button onClick={() => setPlaying(false)}>стоп</button>
    </>
  )
}

function SlidesRefCleanup() {
  const [slide, setSlide] = useState(0)
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null)
  function play() {
    if (timerRef.current !== null) clearInterval(timerRef.current)
    timerRef.current = setInterval(() => {
      ticks++
      setSlide((s) => s + 1)
    }, 1000)
  }
  function pause() {
    if (timerRef.current !== null) clearInterval(timerRef.current)
  }
  useEffect(() => {
    return () => {
      if (timerRef.current !== null) clearInterval(timerRef.current)
    }
  }, [])
  return (
    <>
      <p role="status">Слайд {slide}</p>
      <button onClick={play}>пуск</button>
      <button onClick={pause}>стоп</button>
    </>
  )
}

// Посуває штучний час і дає React обробити все, що сталося за цей час.
async function wait(ms: number) {
  await act(async () => {
    await vi.advanceTimersByTimeAsync(ms)
  })
}

async function runSlides(title: string, Slides: () => ReactNode) {
  vi.useFakeTimers() // вмикає штучні таймери й забуває таймери попереднього тесту
  ticks = 0
  const warnings = vi.spyOn(console, 'error') // рахує повідомлення React про помилки
  render(
    <StrictMode>
      <Slides />
    </StrictMode>,
  )
  fireEvent.click(screen.getByText('пуск'))
  await wait(3000)
  const shown = ticks + ', ' + screen.getByRole('status').textContent
  cleanup() // компонент зникає
  await wait(3000)
  console.log(
    title + ' | за 3 с: ' + shown + ' | компонент зник, через 3 с усього: ' + ticks +
      ' | попереджень React: ' + warnings.mock.calls.length,
  )
  warnings.mockRestore()
}

test('лише ref', () => runSlides('лише ref', SlidesLeaky))
test('ефект', () => runSlides('ефект і стан playing', SlidesEffect))
test('ref і прибирання', () => runSlides('ref і прибирання', SlidesRefCleanup))
```

```text
лише ref | за 3 с: 3, Слайд 3 | компонент зник, через 3 с усього: 6 | попереджень React: 0
ефект і стан playing | за 3 с: 3, Слайд 3 | компонент зник, через 3 с усього: 3 | попереджень React: 0
ref і прибирання | за 3 с: 3, Слайд 3 | компонент зник, через 3 с усього: 3 | попереджень React: 0
```

Число після слова «усього» рахує спрацювання від початку тесту. У двох нижніх рядках воно лишилося 3, бо прибирання
зупинило таймер разом зі зникненням компонента. Перший рядок є причиною, чому ця помилка так легко лишається. Таймер
спрацював іще тричі для компонента, якого немає, а React не надрукував жодного попередження про виклик `set`. Екран
теж нічого не покаже, бо компонента немає. Помилку видно лише тоді, коли ви рахуєте спрацювання в тесті.

Який спосіб обрати? Перший спосіб кращий, якщо таймер справді описує стан компонента, бо запуск і зупинка лежать поруч
в одному місці й окремий ref не потрібен. Другий спосіб підходить, коли таймером уже керують обробники й ви лише
додаєте зупинку під час зникнення. Вирішуйте самі для свого секундоміра: у ньому є ще й час, який рахують різницею
двох моментів, а цього слайд-шоу не показує.

Якщо ефект запускає таймер сам, без кнопки, `<StrictMode>` викриває відсутнє прибирання одразу, навіть без зникнення
компонента:

Файл `spa/src/lab/f1-d16/slides-auto.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/slides-auto.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode, useEffect, useState, type ReactNode } from 'react'
import { act, render, screen } from '@testing-library/react'
import { test, vi } from 'vitest'

let ticks = 0 // скільки разів спрацював таймер

// Посуває штучний час і дає React обробити все, що сталося за цей час.
async function wait(ms: number) {
  await act(async () => {
    await vi.advanceTimersByTimeAsync(ms)
  })
}

function SlidesAutoLeaky() {
  const [slide, setSlide] = useState(0)
  useEffect(() => {
    // Ідентифікатор таймера нікуди не записано, тому зупинити таймер нічим.
    setInterval(() => {
      ticks++
      setSlide((s) => s + 1)
    }, 1000)
  }, [])
  return <p role="status">Слайд {slide}</p>
}

function SlidesAutoClean() {
  const [slide, setSlide] = useState(0)
  useEffect(() => {
    const timerId = setInterval(() => {
      ticks++
      setSlide((s) => s + 1)
    }, 1000)
    return () => {
      clearInterval(timerId)
    }
  }, [])
  return <p role="status">Слайд {slide}</p>
}

async function runAuto(title: string, Slides: () => ReactNode) {
  vi.useFakeTimers()
  ticks = 0
  render(
    <StrictMode>
      <Slides />
    </StrictMode>,
  )
  await wait(3000)
  const shown = screen.getByRole('status').textContent
  console.log(title + ' | за 3 с спрацювань: ' + ticks + ', ' + shown)
}

test('авто без', () => runAuto('автозапуск, без прибирання, StrictMode', SlidesAutoLeaky))
test('авто з', () => runAuto('автозапуск, з прибиранням, StrictMode', SlidesAutoClean))
```

```text
автозапуск, без прибирання, StrictMode | за 3 с спрацювань: 6, Слайд 6
автозапуск, з прибиранням, StrictMode | за 3 с спрацювань: 3, Слайд 3
```

Два таймери перемикають слайди вдвічі швидше. Цю саму помилку розбирає вправа `Fix an interval that fires twice` на
сторінці React.

### Кожен рендер має власний таймер

Прибирання дає ще одну корисну поведінку. Автозбереження має записати чернетку через три секунди після останньої
літери, а не після кожної:

Частина файла `spa/src/lab/f1-d16/autosave.test.tsx`, окремо не запускається:

```tsx
function AutoSave({ save }: { save: (t: string) => void }) {
  const [text, setText] = useState('')
  useEffect(() => {
    const timerId = setTimeout(() => save(text), 3000)
    return () => {
      clearTimeout(timerId)
    }
  }, [text, save])
  return <textarea aria-label="чернетка" value={text} onChange={(e) => setText(e.target.value)} />
}
```

Варіант без прибирання має той самий ефект без рядка `return` і без змінної `timerId`:

Частина файла `spa/src/lab/f1-d16/autosave.test.tsx`, окремо не запускається:

```tsx
function AutoSaveLeaky({ save }: { save: (t: string) => void }) {
  const [text, setText] = useState('')
  useEffect(() => {
    setTimeout(() => save(text), 3000)
  }, [text, save])
  return <textarea aria-label="чернетка" value={text} onChange={(e) => setText(e.target.value)} />
}
```

У тесті людина вводить чотири літери з проміжком пів секунди, а потім чекає:

Файл `spa/src/lab/f1-d16/autosave.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/autosave.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useEffect, useState, type ReactNode } from 'react'
import { act, fireEvent, render, screen } from '@testing-library/react'
import { test, vi } from 'vitest'

// Посуває штучний час і дає React обробити все, що сталося за цей час.
async function wait(ms: number) {
  await act(async () => {
    await vi.advanceTimersByTimeAsync(ms)
  })
}

function AutoSave({ save }: { save: (t: string) => void }) {
  const [text, setText] = useState('')
  useEffect(() => {
    const timerId = setTimeout(() => save(text), 3000)
    return () => {
      clearTimeout(timerId)
    }
  }, [text, save])
  return <textarea aria-label="чернетка" value={text} onChange={(e) => setText(e.target.value)} />
}

function AutoSaveLeaky({ save }: { save: (t: string) => void }) {
  const [text, setText] = useState('')
  useEffect(() => {
    setTimeout(() => save(text), 3000)
  }, [text, save])
  return <textarea aria-label="чернетка" value={text} onChange={(e) => setText(e.target.value)} />
}

async function typeDraft(title: string, Draft: (props: { save: (t: string) => void }) => ReactNode) {
  vi.useFakeTimers()
  const saved: string[] = []
  // Функція одна на весь тест, тому ефект не перезапускається через зміну save.
  const save = (t: string) => {
    saved.push('"' + t + '"')
  }
  render(<Draft save={save} />)
  const box = screen.getByLabelText('чернетка')
  for (const value of ['к', 'ка', 'кав', 'кава']) {
    fireEvent.change(box, { target: { value } }) // людина вводить наступну літеру
    await wait(500)
  }
  await wait(3000)
  console.log(title + ' | збережено: ' + saved.join(', '))
}

test('чернетка без', () => typeDraft('автозбереження, без прибирання', AutoSaveLeaky))
test('чернетка з', () => typeDraft('автозбереження, з прибиранням', AutoSave))
```

```text
автозбереження, без прибирання | збережено: "", "к", "ка", "кав", "кава"
автозбереження, з прибиранням | збережено: "кава"
```

Кожна літера змінює `text`, а отже React прибирає попередній таймер, поки той не спрацював. У варіанті без прибирання
кожен таймер спрацював і зберіг значення свого рендеру. Рядок показує, що замикання справді тримає значення рендеру,
який створив ефект, а не найновіше значення.

## Інші зовнішні системи

Майже кожен ефект належить до одного з кількох видів. Сторінка `Synchronizing with Effects` розбирає їх у розділі `How
to handle the Effect firing twice in development`.

| Що робить ефект | Що робить прибирання | Приклад |
|-----------------|----------------------|---------|
| підключається | відключається | наше табло |
| підписується на подію | відписується | подія `resize` вікна |
| запускає таймер | зупиняє таймер | слайд-шоу |
| показує діалог браузера | закриває діалог | `<dialog>` |
| запускає анімацію | повертає початкове значення | прозорість елемента |
| передає значення віджету, і повторна передача нічого не змінює | прибирання не потрібне | рівень масштабу на карті |
| завантажує дані | ігнорує або скасовує відповідь | картка слова в частині 3 |

**Підписка.** Функція `removeEventListener` прибирає підписку лише тоді, коли отримала ту саму функцію, яку отримала
`addEventListener`. Ось правильний запис:

Частина файла `spa/src/lab/f1-d16/resize.test.tsx`, окремо не запускається:

```tsx
let calls = 0 // скільки разів спрацювала функція підписки

function WidthGood() {
  const [width, setWidth] = useState(window.innerWidth)
  useEffect(() => {
    function handleResize() {
      calls++
      setWidth(window.innerWidth)
    }
    window.addEventListener('resize', handleResize)
    return () => {
      window.removeEventListener('resize', handleResize)
    }
  }, [])
  return <p role="status">{width}</p>
}
```

Поруч ми запустили варіант, де в обох викликах стоїть стрілка з однаковим текстом. Кожна стрілка створює окрему
функцію, а функція є об'єктом, тому браузер порівнює посилання, як пояснила лекція «Значення й посилання». Посилання
різні, отже, підписка лишається:

Файл `spa/src/lab/f1-d16/resize.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/resize.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode, useEffect, useState, type ReactNode } from 'react'
import { act, render } from '@testing-library/react'
import { test } from 'vitest'

let calls = 0 // скільки разів спрацювала функція підписки

function WidthGood() {
  const [width, setWidth] = useState(window.innerWidth)
  useEffect(() => {
    function handleResize() {
      calls++
      setWidth(window.innerWidth)
    }
    window.addEventListener('resize', handleResize)
    return () => {
      window.removeEventListener('resize', handleResize)
    }
  }, [])
  return <p role="status">{width}</p>
}

function WidthBad() {
  const [width, setWidth] = useState(window.innerWidth)
  useEffect(() => {
    window.addEventListener('resize', () => {
      calls++
      setWidth(window.innerWidth)
    })
    return () => {
      window.removeEventListener('resize', () => {
        calls++
        setWidth(window.innerWidth)
      })
    }
  }, [])
  return <p role="status">{width}</p>
}

function runWidth(title: string, Width: () => ReactNode) {
  calls = 0
  const { unmount } = render(
    <StrictMode>
      <Width />
    </StrictMode>,
  )
  act(() => {
    window.dispatchEvent(new Event('resize')) // одна подія, поки компонент на екрані
  })
  const perEvent = calls
  calls = 0
  unmount()
  window.dispatchEvent(new Event('resize')) // ще одна подія, компонента вже немає
  console.log(title + ' | викликів на одну подію: ' + perEvent + ' | після зникнення: ' + calls)
}

test('одна функція', () => runWidth('підписка, одна функція', WidthGood))
test('дві функції', () => runWidth('підписка, дві однакові на вигляд функції', WidthBad))
```

```text
підписка, одна функція | викликів на одну подію: 1 | після зникнення: 0
підписка, дві однакові на вигляд функції | викликів на одну подію: 2 | після зникнення: 2
```

Дві підписки з'явилися тому, що тест ставить компонент у `<StrictMode>`, а ця обгортка запускає ефект двічі. У першому
варіанті прибирання між двома запусками зняло першу підписку, тому лишилася одна. У другому варіанті прибирання нічого
не зняло. Компонент зник, а обидві підписки лишилися, і компілятор та лінт нічого про це не кажуть.

**Вузол документа.** Лекція «Ref» обіцяла місце, де можна прочитати вузол без події. Це ефект, бо на момент його
запуску React уже поклав вузол у `ref.current`. Ось компонент, який показує діалог браузера:

Уривок, окремо не запускається:

```tsx
function ConfirmDialog({ text }: { text: string }) {
  const dialogRef = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const dialog = dialogRef.current
    dialog?.showModal()
    return () => {
      dialog?.close()
    }
  }, [])
  return <dialog ref={dialogRef}>{text}</dialog>
}
```

У jsdom немає методу `showModal`, тому ми запустили цей код у Chrome без вікна на сервері розробки з `<StrictMode>`. Щоб
бачити порядок дій, ми додали в ефект два рядки друку. Сторінка досліду лежить у теці `browser/dialog`, а сервер
розробки для неї запускає команда `npx vite src/lab/f1-d16/browser/dialog --config vite.config.ts`:

Файл `spa/src/lab/f1-d16/browser/dialog/main.tsx`:

```tsx
import { StrictMode, useEffect, useRef } from 'react'
import { createRoot } from 'react-dom/client'

function ConfirmDialog({ text }: { text: string }) {
  const dialogRef = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const dialog = dialogRef.current
    dialog?.showModal()
    console.log('showModal, open=' + dialog?.open)
    return () => {
      dialog?.close()
      console.log('close, open=' + dialog?.open)
    }
  }, [])
  return <dialog ref={dialogRef}>{text}</dialog>
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <ConfirmDialog text="Видалити матч?" />
  </StrictMode>,
)
```

Файл `spa/src/lab/f1-d16/browser/dialog/index.html`:

```html
<!doctype html>
<div id="root"></div>
<script type="module" src="./main.tsx"></script>
```

```text
showModal, open=true
close, open=false
showModal, open=true
```

Перший запуск ефекту відкрив діалог, перевірка `<StrictMode>` закрила його й відкрила знову. Після цього діалог лишився
відкритим, тобто людина побачила той самий результат, що й після одного запуску.

Рядок `const dialog = dialogRef.current` стоїть не для краси. Коли компонент зникає, React очищує ref раніше, ніж
викликає прибирання. Це видно на маленькому компоненті, який має абзац із ref:

Файл `spa/src/lab/f1-d16/cleanup-node.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/cleanup-node.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useEffect, useRef } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Box() {
  const boxRef = useRef<HTMLParagraphElement>(null)
  useEffect(() => {
    const node = boxRef.current // запам'ятовуємо вузол, поки ефект запускається
    return () => {
      console.log('прибирання, змінна: ' + node?.tagName + ', ref.current: ' + boxRef.current)
    }
  }, [])
  return <p ref={boxRef}>Абзац</p>
}

test('вузол у прибиранні', () => {
  const { unmount } = render(<Box />)
  unmount()
})
```

```text
прибирання, змінна: P, ref.current: null
```

Змінна `node` досі тримає абзац, а поле `boxRef.current` уже порожнє. Отже, прибирання має користуватися вузлом, який
ефект запам'ятав у своїй змінній, а не читати `ref.current` заново. Лінт нагадує про це правилом
`react-hooks/exhaustive-deps` словами `The ref value 'boxRef.current' will likely have changed by the time this effect
cleanup function runs`. У слайд-шоу вище такої проблеми немає, бо там `timerRef` тримає ваш ідентифікатор, а React
цього поля не чіпає.

Сторінка React пояснює прибирання діалогу тим, що `showModal` кидає виняток, якщо викликати його двічі. Сторінка з
теки `browser/show-modal` перевіряє в Chrome, чи це так. Сервер розробки для неї запускає команда `npx vite
src/lab/f1-d16/browser/show-modal --config vite.config.ts`, а рядки друку видно в консолі браузера:

Файл `spa/src/lab/f1-d16/browser/show-modal/main.js`:

```js
const dialog = document.createElement('dialog')
document.body.append(dialog)
dialog.showModal()
dialog.showModal() // другий виклик на відкритому модальному діалозі
console.log('другий showModal: винятку немає')
dialog.close()
dialog.show() // метод show відкриває діалог не як модальний
try {
  dialog.showModal()
} catch (e) {
  console.log('showModal після show: ' + e.name)
}
```

Файл `spa/src/lab/f1-d16/browser/show-modal/index.html`:

```html
<!doctype html>
<script type="module" src="./main.js"></script>
```

```text
другий showModal: винятку немає
showModal після show: InvalidStateError
```

Отже, у Chrome другий виклик на відкритому модальному діалозі нічого не робить, а виняток приходить лише тоді, коли
діалог перед цим відкрили методом `show()`. Інших браузерів ми не запускали. Прибирання все одно лишайте: запуск і
скасування стають дзеркальними, а якщо ефект залежить від пропса, без прибирання діалог не закриється, коли пропс
зміниться.

### Що не є ефектом

Прибирання допомагає не завжди, і тоді це підказка, що код стоїть не там. Покупка квитка не скасовується прибиранням,
а лист або платіж не можна «відіслати назад». Порівняємо ефект і обробник:

Файл `spa/src/lab/f1-d16/buy.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/buy.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode, useEffect } from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import { test, vi } from 'vitest'

function BuyInEffect({ post }: { post: (u: string) => void }) {
  useEffect(() => {
    post('/api/tickets')
  }, [post])
  return <h2>Квиток</h2>
}

function BuyInHandler({ post }: { post: (u: string) => void }) {
  return <button onClick={() => post('/api/tickets')}>купити</button>
}

test('купівля в ефекті', () => {
  const post = vi.fn() // функція vi.fn запам'ятовує кожен свій виклик у post.mock.calls
  const app = (
    <StrictMode>
      <BuyInEffect post={post} />
    </StrictMode>
  )
  const first = render(app)
  console.log('купівля в ефекті, показ у StrictMode | запитів: ' + post.mock.calls.length)
  first.unmount() // людина пішла зі сторінки
  render(app) // людина повернулася; лічильник post.mock.calls не обнулявся
  console.log('купівля в ефекті, людина повернулася на сторінку | запитів: ' + post.mock.calls.length)
})

test('купівля в обробнику', () => {
  const post = vi.fn()
  render(
    <StrictMode>
      <BuyInHandler post={post} />
    </StrictMode>,
  )
  console.log('купівля в обробнику, показ | запитів: ' + post.mock.calls.length)
  fireEvent.click(screen.getByText('купити'))
  console.log('купівля в обробнику, клацання | запитів: ' + post.mock.calls.length)
})
```

```text
купівля в ефекті, показ у StrictMode | запитів: 2
купівля в ефекті, людина повернулася на сторінку | запитів: 4
купівля в обробнику, показ | запитів: 0
купівля в обробнику, клацання | запитів: 1
```

Подвоєння на першому рядку викриває не недолік React, а помилку задуму. Купує людина кнопкою, а не показом сторінки,
тому людина, яка просто повернулася на сторінку, купила б квиток удруге навіть у збірці. Тому запит треба перенести в
обробник.

Сторінка React називає ще два окремі випадки. Звіт про відвідування сторінки може лишитися в ефекті, бо він
спричинений показом сторінки, а подвійний запис у розробці не шкодить людині. Код, який має виконатися один раз за
запуск застосунку, наприклад перевірка токена, стоїть поза компонентами на верхньому рівні модуля. Докладно про такі
випадки говорить лекція «Коли ефект не потрібен».

## Що винести з частини 2

- Одразу після появи `<StrictMode>` один раз виконує прибирання й запускає ефект знову, щоб відсутнє прибирання було
  видно одразу. У збірці цієї перевірки немає.
- Прибирання бачить значення того рендеру, у якому його створено, навіть коли пропс уже інший.
- Правильне прибирання таке, що людина не відрізнить один запуск від послідовності «запуск, прибирання, запуск».
- Вимкнення перевірки чи запобіжник у ref не прибирають помилку, а лише ховають її.
- Таймер без прибирання працює й після зникнення компонента, і React про це не попереджає.
- `removeEventListener` знімає підписку лише з тією самою функцією. Вузол для прибирання беруть зі змінної ефекту, бо
  React очищує ref раніше.
- Дію, яку не можна скасувати, наприклад купівлю, роблять в обробнику, а не в ефекті.

## Зупинка після частини 2: перевірте себе

**1. У розробці журнал показує `open кубок`, `close кубок`, `open кубок`. Чи є тут помилка?**

<details><summary>Відповідь</summary>

Ні, це перевірка `<StrictMode>`. Прибирання закрило першу стрічку, тому відкрита лише одна. Помилкою був би журнал без
`close`.

</details>

**2. Слайд-шоу тримає таймер у ref і не має прибирання. Що станеться після зникнення компонента?**

<details><summary>Відповідь</summary>

Таймер спрацьовуватиме далі для компонента, якого немає, а React не надрукує жодного попередження.

</details>

**3. Чому купівлю квитка не можна робити в ефекті, навіть із прибиранням?**

<details><summary>Відповідь</summary>

Купівлю не скасуєш прибиранням, а ефект спрацює на кожному показі сторінки. Купує людина кнопкою, тому запит має
стояти в обробнику.

</details>

## Частина 3 з 4. Запит у мережу

Друга частина розібрала ефекти для таймерів, підписок і діалогів. Найскладніший випадок лишився: запит у мережу, де
відповідь приходить пізніше, а людина тим часом могла вибрати інше. Знадобиться думка з першої частини: прибирання
викликається перед кожним новим запуском ефекту.

## Запит у мережу

Лекція «Мережа» пояснила гонку й скасування без React. Тепер поставимо їх в ефект. Картка слова показує значення
слова, яке вибрала людина. Функція `fetchWord` замінює справжній `fetch`: для слова «кіт» відповідь іде 800 мс, для
слова «пес» 100 мс. Другий параметр цієї функції приймає сигнал скасування, про який ідеться нижче. Функція лежить у файлі
`words.ts` разом із функцією `wait` зі слайд-шоу частини 2, бо ними користуються всі досліди цієї частини:

Файл `spa/src/lab/f1-d16/words.ts`:

```ts
import { act } from '@testing-library/react'
import { vi } from 'vitest'

export type Entry = { word: string; meaning: string }

const MEANINGS: Record<string, string> = { кіт: 'тварина, яка нявкає', пес: 'тварина, яка гавкає' }
const DELAYS: Record<string, number> = { кіт: 800, пес: 100 }
export let requests = 0 // скільки запитів пішло

export function fetchWord(word: string, signal?: AbortSignal): Promise<Entry> {
  requests++
  return new Promise((resolve, reject) => {
    const timerId = setTimeout(() => resolve({ word, meaning: MEANINGS[word] }), DELAYS[word])
    signal?.addEventListener('abort', () => {
      clearTimeout(timerId)
      reject(new DOMException('Запит скасовано', 'AbortError'))
    })
  })
}

// Посуває штучний час і дає React обробити все, що сталося за цей час.
export async function wait(ms: number) {
  await act(async () => {
    await vi.advanceTimersByTimeAsync(ms)
  })
}
```

Ось перша версія картки. Компонент `WordIgnore`, який з'явиться нижче, лежить в окремому файлі, бо його беруть кілька
дослідів, а ця картка лежить у файлі свого досліду:

Частина файла `spa/src/lab/f1-d16/no-cleanup.test.tsx`, окремо не запускається:

```tsx
function WordNoCleanup({ word }: { word: string }) {
  const [entry, setEntry] = useState<Entry | null>(null)
  useEffect(() => {
    fetchWord(word).then(setEntry)
  }, [word])
  return <p role="status">{word}: {entry ? entry.meaning : 'завантаження'}</p>
}
```

Ця картка виглядає правильно, бо ефект запускається при кожній зміні слова. Людина вибирає «кіт», а через 50 мс
вибирає «пес». Функція `race` проводить цей сценарій на штучних таймерах і читає екран двічі. Вона лежить у файлі `race.tsx` разом із
двома іншими сценаріями цієї частини, `chainRace` і `switchWord`, про які йдеться нижче:

Файл `spa/src/lab/f1-d16/race.tsx`:

```tsx
import type { ReactNode } from 'react'
import { render, screen } from '@testing-library/react'
import { vi } from 'vitest'
import { wait } from './words.ts'

export async function race(title: string, Card: (props: { word: string }) => ReactNode) {
  vi.useFakeTimers()
  const { rerender } = render(<Card word="кіт" />)
  await wait(50)
  rerender(<Card word="пес" />)
  await wait(100)
  console.log(title + ' | 150 мс: ' + screen.getByRole('status').textContent)
  await wait(1000)
  console.log(title + ' | 1150 мс: ' + screen.getByRole('status').textContent)
}

export async function chainRace(title: string, Card: (props: { word: string }) => ReactNode) {
  vi.useFakeTimers()
  const { rerender } = render(<Card word="кіт" />)
  await wait(850)
  rerender(<Card word="пес" />)
  await wait(250)
  console.log(title + ' | 1100 мс: ' + screen.getByRole('status').textContent)
  await wait(1000)
  console.log(title + ' | 2100 мс: ' + screen.getByRole('status').textContent)
}

export async function switchWord(title: string, Card: (props: { word: string }) => ReactNode) {
  vi.useFakeTimers()
  const text = () => screen.getByRole('status').textContent
  const { rerender } = render(<Card word="пес" />)
  await wait(200) // прийшла відповідь про пса
  const before = text()
  rerender(<Card word="кіт" />)
  await wait(100)
  const during = text()
  await wait(800) // прийшла відповідь про кота
  console.log(
    title + ' | відповідь на екрані: ' + before + ' | через 100 мс після перемикання: ' + during +
      ' | коли прийшла нова: ' + text(),
  )
}
```

Сам дослід лежить в окремому файлі:

Файл `spa/src/lab/f1-d16/no-cleanup.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/no-cleanup.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useEffect, useState } from 'react'
import { test } from 'vitest'
import { fetchWord, type Entry } from './words.ts'
import { race } from './race.tsx'

function WordNoCleanup({ word }: { word: string }) {
  const [entry, setEntry] = useState<Entry | null>(null)
  useEffect(() => {
    fetchWord(word).then(setEntry)
  }, [word])
  return <p role="status">{word}: {entry ? entry.meaning : 'завантаження'}</p>
}

test('без прибирання', () => race('без прибирання', WordNoCleanup))
```

```text
без прибирання | 150 мс: пес: тварина, яка гавкає
без прибирання | 1150 мс: пес: тварина, яка нявкає
```

| Час | Що сталося | Що на екрані |
|-----|------------|--------------|
| 0 мс | вибрано «кіт», пішов запит про кота | `кіт: завантаження` |
| 50 мс | вибрано «пес», пішов запит про пса | `пес: завантаження` |
| 150 мс | прийшла відповідь про пса | `пес: тварина, яка гавкає` |
| 800 мс | прийшла відповідь про кота, і `setEntry` її записав | `пес: тварина, яка нявкає` |

Останній рядок є гонкою: на екрані залишаються дані не того слова, і нічого вже не виправить їх, поки людина не вибере
щось інше.

Ми запустили таку саму гонку у справжньому браузері зі справжнім `fetch`. Для цього потрібен сервер, який відповідає з
такими самими затримками. Файл `words-server.mjs` запускає команда, яка стоїть над ним:

Файл `spa/src/lab/f1-d16/words-server.mjs`, запуск з теки `spa`: `node src/lab/f1-d16/words-server.mjs`:

```js
import { createServer } from 'node:http'

const MEANINGS = { кіт: 'тварина, яка нявкає', пес: 'тварина, яка гавкає' }
const DELAYS = { кіт: 800, пес: 100 }

createServer((req, res) => {
  const word = new URL(req.url, 'http://localhost').searchParams.get('word')
  console.log('сервер отримав: ' + word)
  setTimeout(() => {
    res.setHeader('Access-Control-Allow-Origin', '*') // сторінка живе на іншому порту
    res.setHeader('Content-Type', 'application/json')
    res.end(JSON.stringify({ word, meaning: MEANINGS[word] }))
  }, DELAYS[word])
}).listen(4000)
```

У браузері функція `fetchWord` звертається до цього сервера. Сторінка досліду лежить у теці `browser/race` і показує
картку без `<StrictMode>`. Сервер розробки для неї запускає команда `npx vite src/lab/f1-d16/browser/race --config
vite.config.ts`, а сервер слів має в цей час працювати в іншому терміналі:

Файл `spa/src/lab/f1-d16/browser/race/main.tsx`:

```tsx
import { useEffect, useState, type ReactNode } from 'react'
import { createRoot } from 'react-dom/client'

type Entry = { word: string; meaning: string }

// Ця функція звертається до сервера words-server.mjs, тобто до справжньої мережі.
async function fetchWord(word: string, signal?: AbortSignal): Promise<Entry> {
  const url = 'http://localhost:4000/?word=' + encodeURIComponent(word)
  const response = await fetch(url, { signal })
  const entry: Entry = await response.json()
  console.log('відповідь: ' + entry.word)
  return entry
}

function WordNoCleanup({ word }: { word: string }) {
  const [entry, setEntry] = useState<Entry | null>(null)
  useEffect(() => {
    fetchWord(word).then(setEntry)
  }, [word])
  return <p role="status">{word}: {entry ? entry.meaning : 'завантаження'}</p>
}

// Показує слово «кіт», а через 50 мс вибирає слово «пес».
function Race({ Card }: { Card: (props: { word: string }) => ReactNode }) {
  const [word, setWord] = useState('кіт')
  useEffect(() => {
    const timerId = setTimeout(() => setWord('пес'), 50)
    return () => {
      clearTimeout(timerId)
    }
  }, [])
  return <Card word={word} />
}

createRoot(document.getElementById('root')!).render(<Race Card={WordNoCleanup} />)
```

Файл `spa/src/lab/f1-d16/browser/race/index.html`:

```html
<!doctype html>
<div id="root"></div>
<script type="module" src="./main.tsx"></script>
```

Консоль Chrome без вікна показала:

```text
відповідь: пес
відповідь: кіт
```

Після відповіді про пса прийшла відповідь про кота, і картка записала її в стан так само, як у тесті.

### Прапорець `ignore`

Функція прибирання не може забрати відповідь назад, але може сказати цьому запуску ефекту, що його результат більше не
потрібен:

Файл `spa/src/lab/f1-d16/word-ignore.tsx`:

```tsx
import { useEffect, useState } from 'react'
import { fetchWord, type Entry } from './words.ts'

export function WordIgnore({ word }: { word: string }) {
  const [entry, setEntry] = useState<Entry | null>(null)
  useEffect(() => {
    let ignore = false
    async function load() {
      const found = await fetchWord(word)
      if (!ignore) {
        setEntry(found)
      }
    }
    load()
    return () => {
      ignore = true
    }
  }, [word])
  return <p role="status">{word}: {entry ? entry.meaning : 'завантаження'}</p>
}
```

Розгляньмо рядки по черзі.

- `let ignore = false` створює змінну цього запуску ефекту. Кожен запуск має власну копію, бо ефект є окремим викликом
  функції.
- `async function load()` оголошує асинхронну функцію всередині ефекту, бо сам ефект асинхронним бути не може.
- `if (!ignore)` виконується після `await`, тобто вже тоді, коли прийшла відповідь. На цей момент змінна могла
  змінитися.
- `ignore = true` виконує прибирання. Воно змінює ту змінну, яку замкнула саме ця функція `load`, а інших запусків не
  чіпає.

Тест проводить цю картку через той самий сценарій:

Файл `spa/src/lab/f1-d16/ignore.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/ignore.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { test } from 'vitest'
import { WordIgnore } from './word-ignore.tsx'
import { race } from './race.tsx'

test('прапорець', () => race('прапорець ignore', WordIgnore))
```

```text
прапорець ignore | 150 мс: пес: тварина, яка гавкає
прапорець ignore | 1150 мс: пес: тварина, яка гавкає
```

Відповідь про кота так само прийшла на 800 мс, але її запуск ефекту вже мав `ignore === true`, тому `setEntry` не
виконався. Сторінка React робить ще одне зауваження: у розробці ви побачите два запити у вкладці Network, і це
нормально, бо це наслідок тієї самої перевірки `<StrictMode>`. Лічильник `requests` у функції `fetchWord` це показує:

Файл `spa/src/lab/f1-d16/ignore-strict.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/ignore-strict.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode } from 'react'
import { render, screen } from '@testing-library/react'
import { test, vi } from 'vitest'
import { requests, wait } from './words.ts'
import { WordIgnore } from './word-ignore.tsx'

test('два запити в StrictMode', async () => {
  vi.useFakeTimers()
  render(
    <StrictMode>
      <WordIgnore word="пес" />
    </StrictMode>,
  )
  await wait(200)
  console.log(
    'StrictMode, ignore | запитів: ' + requests +
      ' | на екрані: ' + screen.getByRole('status').textContent,
  )
})
```

```text
StrictMode, ignore | запитів: 2 | на екрані: пес: тварина, яка гавкає
```

Сторінка рекомендує не боротися з подвоєнням, а за потреби користуватися рішенням із кешем. Про кеш запитів ідеться у
фазі 3.

### `AbortController`

Прапорець не скасовує самого запиту: браузер далі чекає на відповідь, яка нікому не потрібна. Лекція «Мережа» пояснила
об'єкт `AbortController`: метод `abort()` повідомляє сигнал `signal`, а `fetch`, який отримав цей сигнал, обриває
очікування й відхиляє проміс із помилкою на ім'я `AbortError`. Прибирання є природним місцем для цього виклику:

Частина файла `spa/src/lab/f1-d16/abort.test.tsx`, окремо не запускається:

```tsx
function WordAbort({ word }: { word: string }) {
  const [entry, setEntry] = useState<Entry | null>(null)
  useEffect(() => {
    const controller = new AbortController()
    fetchWord(word, controller.signal)
      .then(setEntry)
      .catch((e) => {
        if (e.name === 'AbortError') {
          log.push('скасовано: ' + word)
        } else {
          throw e
        }
      })
    return () => {
      controller.abort()
    }
  }, [word])
  return <p role="status">{word}: {entry ? entry.meaning : 'завантаження'}</p>
}
```

Тест проводить цю картку через той самий сценарій і друкує журнал:

Файл `spa/src/lab/f1-d16/abort.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/abort.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useEffect, useState } from 'react'
import { test } from 'vitest'
import { fetchWord, type Entry } from './words.ts'
import { race } from './race.tsx'

const log: string[] = [] // журнал скасувань

function WordAbort({ word }: { word: string }) {
  const [entry, setEntry] = useState<Entry | null>(null)
  useEffect(() => {
    const controller = new AbortController()
    fetchWord(word, controller.signal)
      .then(setEntry)
      .catch((e) => {
        if (e.name === 'AbortError') {
          log.push('скасовано: ' + word)
        } else {
          throw e
        }
      })
    return () => {
      controller.abort()
    }
  }, [word])
  return <p role="status">{word}: {entry ? entry.meaning : 'завантаження'}</p>
}

test('контролер', async () => {
  await race('AbortController', WordAbort)
  console.log('AbortController | журнал: ' + log.join(', '))
})
```

```text
AbortController | 150 мс: пес: тварина, яка гавкає
AbortController | 1150 мс: пес: тварина, яка гавкає
AbortController | журнал: скасовано: кіт
```

Обробник `.catch` тут обов'язковий. Скасування для промісу є звичайним відхиленням, тому без обробника браузер
повідомляє про невідхоплену помилку. Це ми перевірили в Chrome на сервері розробки зі справжнім `fetch` і сервером
`words-server.mjs`. Сторінка досліду лежить у теці `browser/abort-no-catch` і показує компонент, у якого немає
`.catch`. Сервер слів працює в одному терміналі, а в іншому сторінку запускає з теки `spa` команда `npx vite
src/lab/f1-d16/browser/abort-no-catch --config vite.config.ts`:

Файл `spa/src/lab/f1-d16/browser/abort-no-catch/main.tsx`:

```tsx
import { StrictMode, useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'

type Entry = { word: string; meaning: string }

// Ця функція звертається до сервера words-server.mjs, тобто до справжньої мережі.
async function fetchWord(word: string, signal?: AbortSignal): Promise<Entry> {
  const url = 'http://localhost:4000/?word=' + encodeURIComponent(word)
  const response = await fetch(url, { signal })
  const entry: Entry = await response.json()
  console.log('відповідь: ' + entry.word)
  return entry
}

function WordAbortNoCatch({ word }: { word: string }) {
  const [entry, setEntry] = useState<Entry | null>(null)
  useEffect(() => {
    const controller = new AbortController()
    fetchWord(word, controller.signal).then(setEntry) // відхилення промісу ніхто не обробляє
    return () => {
      controller.abort()
    }
  }, [word])
  return <p role="status">{word}: {entry ? entry.meaning : 'завантаження'}</p>
}

// Браузер викликає цю функцію, коли проміс відхилено, а обробника немає.
window.addEventListener('unhandledrejection', (event) => {
  console.log('unhandledrejection: ' + event.reason.name)
})

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <WordAbortNoCatch word="пес" />
  </StrictMode>,
)
```

Файл `spa/src/lab/f1-d16/browser/abort-no-catch/index.html`:

```html
<!doctype html>
<div id="root"></div>
<script type="module" src="./main.tsx"></script>
```

```text
unhandledrejection: AbortError
відповідь: пес
```

Перший рядок з'явився тому, що перевірка `<StrictMode>` одразу скасувала перший запит. Другий рядок дала відповідь на
другий запуск ефекту. Крім цих рядків, консоль показала саму помилку словами
`AbortError: signal is aborted without reason`. Справжню помилку мережі, навпаки, ховати не можна, тому обробник
відрізняє скасування від неї за назвою.

Лекція «Мережа» попереджала, що скасування не відкочує зробленого на сервері. Перевіримо це на сторінці з теки
`browser/abort-race`. Вона показує `<Race Card={WordAbort} />`, як сторінка `browser/race` на початку цієї частини, а
`log.push` у картці замінено на `console.log`. Сервер слів і тут має працювати в іншому терміналі, а сторінку запускає
команда `npx vite src/lab/f1-d16/browser/abort-race --config vite.config.ts`:

Файл `spa/src/lab/f1-d16/browser/abort-race/main.tsx`:

```tsx
import { useEffect, useState, type ReactNode } from 'react'
import { createRoot } from 'react-dom/client'

type Entry = { word: string; meaning: string }

// Ця функція звертається до сервера words-server.mjs, тобто до справжньої мережі.
async function fetchWord(word: string, signal?: AbortSignal): Promise<Entry> {
  const url = 'http://localhost:4000/?word=' + encodeURIComponent(word)
  const response = await fetch(url, { signal })
  const entry: Entry = await response.json()
  console.log('відповідь: ' + entry.word)
  return entry
}

function WordAbort({ word }: { word: string }) {
  const [entry, setEntry] = useState<Entry | null>(null)
  useEffect(() => {
    const controller = new AbortController()
    fetchWord(word, controller.signal)
      .then(setEntry)
      .catch((e) => {
        if (e.name === 'AbortError') {
          console.log('скасовано: ' + word)
        } else {
          throw e
        }
      })
    return () => {
      controller.abort()
    }
  }, [word])
  return <p role="status">{word}: {entry ? entry.meaning : 'завантаження'}</p>
}

// Показує слово «кіт», а через 50 мс вибирає слово «пес».
function Race({ Card }: { Card: (props: { word: string }) => ReactNode }) {
  const [word, setWord] = useState('кіт')
  useEffect(() => {
    const timerId = setTimeout(() => setWord('пес'), 50)
    return () => {
      clearTimeout(timerId)
    }
  }, [])
  return <Card word={word} />
}

createRoot(document.getElementById('root')!).render(<Race Card={WordAbort} />)
```

Файл `spa/src/lab/f1-d16/browser/abort-race/index.html`:

```html
<!doctype html>
<div id="root"></div>
<script type="module" src="./main.tsx"></script>
```

Консоль браузера й термінал сервера надрукували:

```text
скасовано: кіт
відповідь: пес
```

```text
сервер отримав: кіт
сервер отримав: пес
```

Клієнт скасував запит про кота через 50 мс, а сервер усе одно його отримав. Для читання це не страшно, а для запиту,
що змінює дані, ця обставина вирішальна.

### Чому самого контролера недостатньо

Сторінка React у розв'язку вправи `Fix fetching inside an Effect` каже, що `AbortController` сам не захищає від гонки,
бо після запиту можуть іти інші асинхронні кроки. Перевірмо це. Картка тепер після відповіді сервера ще додає приклади
вживання функцією `addExamples`, а ця функція сигналу не отримує:

Частина файла `spa/src/lab/f1-d16/chain.test.tsx`, окремо не запускається:

```tsx
function WordAbortChain({ word }: { word: string }) {
  const [entry, setEntry] = useState<Entry | null>(null)
  useEffect(() => {
    const controller = new AbortController()
    fetchWord(word, controller.signal)
      .then(addExamples)
      .then(setEntry)
      .catch((e) => {
        if (e.name !== 'AbortError') throw e
      })
    return () => {
      controller.abort()
    }
  }, [word])
  return <p role="status">{word}: {entry ? entry.meaning : 'завантаження'}</p>
}
```

Людина вибирає «кіт», чекає 850 мс, поки сервер уже відповів, і вибирає «пес», поки для кота ще підбираються приклади.
Поруч стоїть такий самий ланцюжок із прапорцем замість контролера:

Файл `spa/src/lab/f1-d16/chain.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/chain.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useEffect, useState } from 'react'
import { test } from 'vitest'
import { fetchWord, type Entry } from './words.ts'
import { chainRace } from './race.tsx'

function WordAbortChain({ word }: { word: string }) {
  const [entry, setEntry] = useState<Entry | null>(null)
  useEffect(() => {
    const controller = new AbortController()
    fetchWord(word, controller.signal)
      .then(addExamples)
      .then(setEntry)
      .catch((e) => {
        if (e.name !== 'AbortError') throw e
      })
    return () => {
      controller.abort()
    }
  }, [word])
  return <p role="status">{word}: {entry ? entry.meaning : 'завантаження'}</p>
}

// Другий крок не отримує сигналу. Для кота він триває 1000 мс, для пса 100 мс.
function addExamples(entry: Entry): Promise<Entry> {
  const withExamples = { ...entry, meaning: entry.meaning + ' (з прикладами)' }
  return new Promise((resolve) => {
    setTimeout(() => resolve(withExamples), entry.word === 'кіт' ? 1000 : 100)
  })
}

function WordIgnoreChain({ word }: { word: string }) {
  const [entry, setEntry] = useState<Entry | null>(null)
  useEffect(() => {
    let ignore = false
    fetchWord(word)
      .then(addExamples)
      .then((found) => {
        if (!ignore) setEntry(found)
      })
    return () => {
      ignore = true
    }
  }, [word])
  return <p role="status">{word}: {entry ? entry.meaning : 'завантаження'}</p>
}

test('ланцюжок, контролер', () => chainRace('другий крок, лише AbortController', WordAbortChain))
test('ланцюжок, прапорець', () => chainRace('другий крок, прапорець ignore', WordIgnoreChain))
```

```text
другий крок, лише AbortController | 1100 мс: пес: тварина, яка гавкає (з прикладами)
другий крок, лише AbortController | 2100 мс: пес: тварина, яка нявкає (з прикладами)
другий крок, прапорець ignore | 1100 мс: пес: тварина, яка гавкає (з прикладами)
другий крок, прапорець ignore | 2100 мс: пес: тварина, яка гавкає (з прикладами)
```

Виклик `abort()` прийшов, коли `fetchWord` уже завершився, тому сигнал нікому було слухати, а `addExamples` дійшла до
кінця й передала результат далі. Прапорець перевіряється в останню мить перед записом, тому йому байдуже, скільки
кроків було до цього.

| Що порівнюємо | Прапорець `ignore` | `AbortController` |
|---------------|--------------------|-------------------|
| чи зупиняє запис застарілої відповіді в стан | так, завжди | лише поки сигнал слухає той крок, який зараз виконується |
| чи економить трафік і роботу браузера | ні, відповідь усе одно приходить | так, очікування обривається |
| чи скасовує дію на сервері | ні | ні |
| що ще потрібно | нічого | обробник `.catch` для `AbortError` |

Ці два засоби відповідають на різні запитання, тому практика дня просить обидва: прапорець гарантує, що застаріле не
потрапить у стан, а контролер прибирає непотрібний запит. Як поєднати їх в одному ефекті, вирішіть самі, а цю таблицю
використайте для перевірки.

### Стара відповідь, поки нова в дорозі

Є ще одна пастка, яку прапорець не розв'язує. Прапорець не дає пізній відповіді перезаписати нову, але в стані й далі
лежить попередня відповідь. Вона лежить там увесь час, поки нова ще йде. Ось сценарій: людина дивиться на картку пса,
вибирає кота, а його відповідь іде 800 мс. Сценарій `switchWord` із файла `race.tsx` записує, що було на екрані через 100 мс після перемикання:

Файл `spa/src/lab/f1-d16/switch-ignore.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/switch-ignore.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { test } from 'vitest'
import { WordIgnore } from './word-ignore.tsx'
import { switchWord } from './race.tsx'

test('лише прапорець', () => switchWord('лише ignore', WordIgnore))
```

```text
лише ignore | відповідь на екрані: пес: тварина, яка гавкає | через 100 мс після перемикання: кіт: тварина, яка гавкає | коли прийшла нова: кіт: тварина, яка нявкає
```

Цей рядок показує кота, який гавкає. Жодна гонка тут не сталася, і запис `ignore` стоїть правильно, проте екран
показує чужі дані протягом 800 мс. Перевірка вашого дня саме про це: під час швидкого перемикання на екрані не мають
з'являтися дані іншої кімнати. Є два способи це виправити, і обидва вже відомі.

Перший спосіб зберігає відповідь разом зі словом, якому вона належить, а під час рендеру порівнює слово. Лекція
«Структура стану» вчила не зберігати те, що можна обчислити, тому окремого стану «завантаження» тут немає:

Частина файла `spa/src/lab/f1-d16/compared.test.tsx`, окремо не запускається:

```tsx
const shown = entry !== null && entry.word === word ? entry : null
return <p role="status">{word}: {shown ? shown.meaning : 'завантаження'}</p>
```

Компонент `WordCompared` є копією `WordIgnore`, у якій змінено лише ці два останні рядки. Ось увесь файл:

Файл `spa/src/lab/f1-d16/compared.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/compared.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useEffect, useState } from 'react'
import { test } from 'vitest'
import { fetchWord, type Entry } from './words.ts'
import { switchWord } from './race.tsx'

// Копія WordIgnore, у якій змінено лише два останні рядки.
function WordCompared({ word }: { word: string }) {
  const [entry, setEntry] = useState<Entry | null>(null)
  useEffect(() => {
    let ignore = false
    async function load() {
      const found = await fetchWord(word)
      if (!ignore) {
        setEntry(found)
      }
    }
    load()
    return () => {
      ignore = true
    }
  }, [word])
  const shown = entry !== null && entry.word === word ? entry : null
  return <p role="status">{word}: {shown ? shown.meaning : 'завантаження'}</p>
}

test('порівняння', () => switchWord('порівняння зі словом', WordCompared))
```

```text
порівняння зі словом | відповідь на екрані: пес: тварина, яка гавкає | через 100 мс після перемикання: кіт: завантаження | коли прийшла нова: кіт: тварина, яка нявкає
```

Попередня відповідь лежить у стані й далі, але її поле `word` містить «пес», тому рендер її не показує.

Другий спосіб передає слово як ключ, щоб кожне слово мало окремий компонент із порожнім станом. Це той самий прийом,
що в лекції «Спільний стан і скидання стану»:

Файл `spa/src/lab/f1-d16/key.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d16/key.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { test } from 'vitest'
import { WordIgnore } from './word-ignore.tsx'
import { switchWord } from './race.tsx'

function WordPage({ word }: { word: string }) {
  return <WordIgnore key={word} word={word} />
}

test('ключ', () => switchWord('key', WordPage))
```

```text
key | відповідь на екрані: пес: тварина, яка гавкає | через 100 мс після перемикання: кіт: завантаження | коли прийшла нова: кіт: тварина, яка нявкає
```

Під час зміни ключа старий компонент зникає, тому React викликає його прибирання, і прапорець у ньому стає `true`.

Запис стану прямо в тілі ефекту для цього не підходить. Спокуса велика: написати `setLoading(true)` на початку ефекту.
Лінт вашого проєкту таке не пропускає, а сторінка правила `set-state-in-effect` прямо називає цей запис помилкою. Ось
такий файл:

Файл `spa/src/lab/f1-d16/WordLoading.tsx`:

```tsx
import { useEffect, useState } from 'react'

export function WordLoading({ word }: { word: string }) {
  const [loading, setLoading] = useState(false)
  useEffect(() => {
    setLoading(true) // запис стану прямо в тілі ефекту
  }, [word])
  return <p role="status">{word}: {loading ? 'завантаження' : ''}</p>
}
```

Команда `npx eslint src/lab/f1-d16/WordLoading.tsx`, запущена з теки `spa`, друкує серед іншого такий рядок. Числа на його початку є номером рядка й
номером стовпчика файлу:

```text
6:5  error  Error: Calling setState synchronously within an effect can trigger cascading renders
```

Запис стану пізніше, у `.then` чи після `await`, правило дозволяє: він спричинений відповіддю зовнішньої системи. У
всіх варіантах вище `setEntry` стоїть саме так, і лінт мовчить.

Лекція «Стан як набір станів екрана» показала запізнілу відповідь як межу свого опису й пообіцяла повернутися до неї.
Тепер ви знаєте механізм: прибирання відсікає таку відповідь. Описи станів екрана з тієї лекції лишаються чинними,
тому помилка мережі й порожня відповідь потребують власних станів.

Сторінка React у блоці `What are good alternatives to data fetching in Effects?` перелічує межі такого завантаження:
ефекти не працюють на сервері, вкладені компоненти чекають один одного, а кешу немає. Для проєктів вона радить готове
рішення. У цьому курсі про них ідеться у фазі 3.

## Що винести з частини 3

- Без прибирання пізня відповідь про попереднє слово перезаписує нову, і на екрані лишаються чужі дані.
- Прапорець `ignore` у змінній запуску ефекту, який прибирання робить `true`, не дає застарілій відповіді потрапити в
  стан.
- `AbortController` обриває очікування в браузері, але скасування треба відрізнити від справжньої помилки в `.catch`.
- Сам контролер не захищає, коли після запиту є ще кроки без сигналу, тому прапорець і контролер потрібні разом.
- Поки нова відповідь іде, у стані лежить попередня. Її ховають порівнянням слова під час рендеру або ключем.
- Стан не записують прямо в тілі ефекту, а лише після відповіді зовнішньої системи.

## Зупинка після частини 3: перевірте себе

**1. Людина вибрала «кіт», а через 50 мс «пес». Відповідь про кота йде 800 мс. Що покаже картка без прибирання?**

<details><summary>Відповідь</summary>

Спершу пса, а на 800-й мілісекунді значення кота під словом «пес», бо пізня відповідь перезаписала стан.

</details>

**2. Чому `AbortController` сам не врятував картку, яка після відповіді ще додає приклади?**

<details><summary>Відповідь</summary>

`abort()` прийшов, коли запит уже завершився, а крок із прикладами сигналу не слухав. Прапорець перевіряється в
останню мить перед записом, тому спрацьовує завжди.

</details>

**3. Прапорець стоїть правильно, але після перемикання на кота 800 мс видно «кіт: тварина, яка гавкає». Як це
виправити?**

<details><summary>Відповідь</summary>

Зберігати відповідь разом зі словом і показувати її лише тоді, коли слово збігається, або передати слово ключем, щоб
кожне слово мало компонент із порожнім станом.

</details>

## Частина 4 з 4. Розробка, збірка й підсумок

Три перші частини пояснили ефекти, прибирання й завантаження даних. Остання частина показує, як порівняти поведінку
ефектів у розробці й у зібраному застосунку і які дві пастки чекають у `vite preview`.

## Як побачити різницю між розробкою і збіркою

Лекція «Інструменти браузера» пояснила, чому збірка працює на версії React без перевірок: команда `vite build`
підставляє рядок `"production"` замість `process.env.NODE_ENV`, а мінімізатор викидає гілку розробки. Команда `vite
preview` запускає локальний сервер, який віддає те, що лежить у теці `dist`. Документація Vite застерігає, що це не
сервер для справжньої роботи.

Отже, порівняння складається з двох запусків: `npm run dev` і відкрита сторінка, а потім `npm run build`, `npm run
preview` і та сама сторінка. Звідси випливають дві пастки.

**Збірка не оновлюється сама.** Команда `vite preview` віддає останню збірку. Якщо ви змінили код і не запустили `npm
run build`, то побачите старий журнал і вирішите, що зміна не спрацювала.

**Окрема сторінка уроку не потрапляє в збірку.** За замовчуванням `vite build` збирає лише `index.html`. Практики
цього курсу мають окремі сторінки на зразок `/f1-d15.html`, і сервер розробки їх віддає, а збірка ні. Ми це перевірили
на маленькому окремому застосунку в теці `browser/multi`. У ній лежать дві сторінки: `index.html` із заголовком `spa`
і `second.html` із заголовком `Друга сторінка`. Теку зібрали без жодних налаштувань і відкрили другу сторінку через
`vite preview`:

Файл `spa/src/lab/f1-d16/browser/multi/index.html`:

```html
<!doctype html>
<html>
  <head>
    <title>spa</title>
  </head>
  <body></body>
</html>
```

Файл `spa/src/lab/f1-d16/browser/multi/second.html`:

```html
<!doctype html>
<html>
  <head>
    <title>Друга сторінка</title>
  </head>
  <body></body>
</html>
```

Команди запускають з теки `spa`. Команда з `&` наприкінці працює у фоні, тому, коли закінчите, зупиніть її командою
`kill %1`. Рядки, які друкує сам Vite, у виводі під командами не показано:

```bash
npx vite build src/lab/f1-d16/browser/multi
find src/lab/f1-d16/browser/multi/dist -name '*.html' # які файли сторінок лежать у збірці
npx vite preview src/lab/f1-d16/browser/multi &
sleep 2 # чекаємо, поки сервер запуститься, інакше curl не отримає відповіді
curl -s http://localhost:4173/second.html | grep '<title>' # що віддає сервер за цією адресою
```

```text
src/lab/f1-d16/browser/multi/dist/index.html
    <title>spa</title>
```

Перший рядок каже, що в теці `dist` лежить лише один файл сторінки. Другий рядок належить `index.html`: сервер не
повідомив про помилку, а віддав цей файл замість сторінки уроку. Журнал тоді належав би зовсім іншому коду.
Документація Vite у розділі `Multi-Page App` описує налаштування `build.rolldownOptions.input`, яке перелічує всі
сторінки для збірки. Ми перевірили його на версії Vite 8. Налаштування лежить в окремому файлі поруч зі сторінками, щоб не чіпати
`vite.config.ts` вашого проєкту:

Файл `spa/src/lab/f1-d16/browser/multi/multi.config.ts`:

```ts
import { resolve } from 'node:path'
import { defineConfig } from 'vite'

// Перелічує обидві сторінки теки multi, щоб збірка взяла не лише index.html.
export default defineConfig({
  build: { rolldownOptions: { input: [resolve(import.meta.dirname, 'index.html'), resolve(import.meta.dirname, 'second.html')] } },
})
```

Ті самі команди з прапорцем `--config src/lab/f1-d16/browser/multi/multi.config.ts` після назви теки дали:

```text
src/lab/f1-d16/browser/multi/dist/index.html
src/lab/f1-d16/browser/multi/dist/second.html
    <title>Друга сторінка</title>
```

Інший шлях є простішим: на час порівняння показати компонент дня зі звичайної точки входу `src/main.tsx`. У будь-якому
разі перевірте, що на екрані справді ваш компонент.

Журнал дивіться в консолі браузера, а запити у вкладці Network, яку показала лекція «Інструменти браузера». Ми
показали в Chrome дві картки зі справжнім `fetch` і сервером `words-server.mjs`. Сторінка лежить у теці
`browser/two-cards`. Щоб повторити це, запустіть з теки `spa` в одному терміналі сервер слів командою `node
src/lab/f1-d16/words-server.mjs`, а в іншому сторінку командою `npx vite src/lab/f1-d16/browser/two-cards --config
vite.config.ts`. Для зібраного застосунку замість другої команди виконайте дві: `npx vite build
src/lab/f1-d16/browser/two-cards --config vite.config.ts` і `npx vite preview src/lab/f1-d16/browser/two-cards
--config vite.config.ts`:

Файл `spa/src/lab/f1-d16/browser/two-cards/main.tsx`:

```tsx
import { StrictMode, useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'

type Entry = { word: string; meaning: string }

// Ця функція звертається до сервера words-server.mjs, тобто до справжньої мережі.
async function fetchWord(word: string, signal?: AbortSignal): Promise<Entry> {
  const url = 'http://localhost:4000/?word=' + encodeURIComponent(word)
  const response = await fetch(url, { signal })
  const entry: Entry = await response.json()
  console.log('відповідь: ' + entry.word)
  return entry
}

function WordIgnore({ word }: { word: string }) {
  const [entry, setEntry] = useState<Entry | null>(null)
  useEffect(() => {
    let ignore = false
    async function load() {
      const found = await fetchWord(word)
      if (!ignore) {
        setEntry(found)
      }
    }
    load()
    return () => {
      ignore = true
    }
  }, [word])
  return <p role="status">{word}: {entry ? entry.meaning : 'завантаження'}</p>
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <WordIgnore word="кіт" />
    <WordIgnore word="пес" />
  </StrictMode>,
)
```

Файл `spa/src/lab/f1-d16/browser/two-cards/index.html`:

```html
<!doctype html>
<div id="root"></div>
<script type="module" src="./main.tsx"></script>
```

Термінал сервера надрукував таке на сервері розробки:

```text
сервер отримав: кіт
сервер отримав: пес
сервер отримав: пес
сервер отримав: кіт
```

Для зібраного застосунку термінал сервера надрукував:

```text
сервер отримав: кіт
сервер отримав: пес
```

На сервері розробки запитів чотири, а в збірці два. Різницю дала перевірка `<StrictMode>`, яка в розробці запустила
кожен ефект ще раз. Отже, зайві запити в розробці не означають, що їх побачать люди після збірки.

## Ефекти й рецепт

Практика цього курсу йде за рецептом книжки How to Design Programs. Рецепт вимагає прикладів із відомим результатом, а
вони можливі для функцій, які обчислюють значення. Ефект є дією, а не обчисленням, тому його результат не запишеш
рівністю. Лекція «Ref» уже дала правило, яке діє й тут: те, що можна обчислити, виносьте в чисту функцію з прикладами,
а дію перевіряйте тестом компонента.

Для ефекту такий тест перевіряє журнал дій. Функція `render` бібліотеки Testing Library дочікується ефектів, тому
після неї журнал уже заповнений, а виклик `unmount` запускає прибирання. Зовнішню систему ви заміняєте маленьким
об'єктом, як `createFeed` у цій лекції, а час заміняєте штучними таймерами Vitest. Найкорисніший приклад ставить
компонент у `<StrictMode>`, бо там видно відсутнє прибирання. Vitest запускає React у режимі розробки, тому
один-єдиний запуск ефекту в режимі збірки тест у Vitest не покаже, і саме для цього існує ручне порівняння через `vite
preview`.

## Типові хибні уявлення

**«Ефект є кодом, який виконується один раз, коли компонент з'являється».** Ефект описує синхронізацію зі значеннями,
які він читає. Поки компонент на екрані, він може запускатися багато разів, і докладніше про це йдеться в темі
«Життєвий цикл ефекту й події поза ним».

**«Порожній список означає "запустити один раз"».** Це твердження, що ефект нічого реактивного не читає. Якщо читає,
то після зміни значення він лишиться підключеним до старого. У досліді табло показувало один матч, а стрічка була
відкрита до іншого.

**«Подвійний запуск у розробці є помилкою React, тому `<StrictMode>` треба вимкнути».** Перевірка лише показує, де
бракує прибирання. Без неї витік нікуди не дінеться: наш варіант без обгортки показав один `open` і лишив стрічку
відкритою після зникнення.

**«Запобіжник у ref усуває подвійний запуск, отже, проблему розв'язано».** Він прибирає лише рядок у журналі.
Компонент після повернення відкрив другу стрічку, а зміна матчу взагалі не спрацювала.

**«Прибирання виконується, лише коли компонент зникає».** Воно виконується і перед кожним наступним запуском ефекту,
зі значеннями старого рендеру.

**«`AbortController` повністю розв'язує гонку».** Він спрацьовує лише на тому кроці, який слухає сигнал. У нашому
запуску другий крок довів застарілу відповідь до екрана.

**«Прапорець `ignore` гарантує, що екран показує правильні дані».** Прапорець відсікає лише пізні відповіді. Попередня
відповідь лежить у стані, поки не прийде нова, тому без порівняння зі словом чи без `key` екран показує чужі дані.

**«Клієнт скасував запит, отже, сервер нічого не отримав».** Запит про кота в Chrome дійшов до сервера, хоч клієнт
його скасував. Скасування обриває очікування, а не дію на сервері.

**«React попередить мене про таймер, що працює після зникнення компонента».** У нашому запуску таймер спрацював іще
тричі, а React не надрукував жодного попередження.

## Як це проявиться далі в React

- **Тема «Коли ефект не потрібен».** Ви навчилися писати ефект, а наступний день учить його не писати. Перевірка там
  та сама: чи є зовнішня система?
- **Тема «Життєвий цикл ефекту й події поза ним».** Там ви побачите, чому ефект перезапускається лише через значення,
  які читає, і що робити, коли значення треба прочитати, але перезапуск через нього не потрібен.
- **Тема «Залежності ефекту й власні хуки».** Там з'ясується, чому об'єкт, створений у тілі компонента, перезапускає
  ефект на кожному рендері, і як винести повторювану логіку ефекту у власний хук.
- **Фаза 2, заміри.** Вона міряє швидкість лише на збірці, бо розробка повільніша й подвоює роботу через
  `<StrictMode>`. Сьогоднішнє порівняння журналів є першим досвідом такої різниці.
- **Фаза 3, дані.** Там бібліотека бере на себе гонки, кеш і повторні спроби. Ви зможете читати її помилки, бо
  знатимете, яку саме задачу вона розв'язує.

## Перевірте себе

**1. Чому не можна відкривати з'єднання в тілі компонента або в обробнику клацання, якщо воно потрібне весь час, поки
компонент на екрані?**

<details><summary>Відповідь</summary>

Тіло має лише обчислювати розмітку, а React вправі викликати його будь-скільки: у нашому запуску три рендери відкрили
три стрічки. Обробник запускається лише від конкретної дії людини, а компонент може з'явитися без жодного клацання,
наприклад за посиланням. Причиною дії є показ компонента, тому це ефект.

</details>

**2. Ефект читає `matchId`, а список залежностей порожній. Що станеться, коли матч зміниться, і хто про це
попередить?**

<details><summary>Відповідь</summary>

Ефект не запуститься знову, тому компонент лишиться підключеним до старого матчу, а заголовок на екрані вже покаже
новий. Під час виконання помилки не буде. Лінт повідомить про це правилом `react-hooks/exhaustive-deps`.

</details>

**3. Журнал без `<StrictMode>` показав `open кубок`, потім матч змінився на «ліга». Який порядок записів дає ефект із
прибиранням? Чому прибирання закриває саме «кубок»?**

<details><summary>Відповідь</summary>

Порядок такий: `open кубок`, `close кубок`, `open ліга`. React спочатку викликає прибирання старого запуску, а потім
новий ефект. Прибирання замикає змінну `feed` того рендеру, у якому його створено, тому закриває стрічку «кубок», хоч
у новому рендері пропс уже інший.

</details>

**4. Колега каже: «Я прибрав `<StrictMode>`, і подвійний лог зник, тож тепер усе добре». Що ви йому відповісте?**

<details><summary>Відповідь</summary>

Подвійний лог лише показував проблему. Якщо прибирання немає, то після переходу на інший екран і назад з'єднань стане
два, але тепер це видно лише під час ручної перевірки. Потрібно додати прибирання й лишити обгортку. Правильний журнал
у розробці має вигляд «запуск, прибирання, запуск», а в збірці лишається один запуск.

</details>

**5. Слайд-шоу запускається клацанням, ідентифікатор таймера лежить у ref, а компонент зникає. Що станеться і як це
виправити двома способами?**

<details><summary>Відповідь</summary>

Таймер працюватиме далі, бо ним керує браузер, а React не надрукує попередження. Перший спосіб: зберігати в стані, чи
грає показ, і запускати таймер в ефекті зі списком `[playing]`, а прибирання зупинятиме його. Другий спосіб: лишити
обробники й додати ефект із порожнім списком, чиє прибирання зупиняє таймер із ref.

</details>

**6. Навіщо потрібен прапорець `ignore`, якщо є `AbortController`?**

<details><summary>Відповідь</summary>

Контролер скасовує лише той крок, який слухає його сигнал. Якщо після запиту йде ще один асинхронний крок без сигналу,
застарілий результат дійде до запису в стан. Прапорець перевіряють безпосередньо перед записом, тому він спрацьовує
незалежно від кількості кроків. Контролер водночас потрібен, щоб не чекати непотрібної відповіді.

</details>

**7. Ефект має прапорець `ignore`, гонки немає, але після вибору іншого слова екран якийсь час показує нове слово зі
значенням старого. Чому і що з цим робити?**

<details><summary>Відповідь</summary>

Прапорець не очищує стан, тому попередня відповідь лежить там, поки не прийде нова. Можна зберігати відповідь разом зі
словом і під час рендеру порівнювати їх, або передати слово як `key`, щоб кожне слово мало окремий компонент із
порожнім станом. Виклик `setEntry(null)` прямо в тілі ефекту лінт не пропустить.

</details>

**8. Ви запустили `vite preview` і бачите журнал без змін, хоч змінили код. Назвіть дві ймовірні причини.**

<details><summary>Відповідь</summary>

Перша причина: ви не запустили `npm run build`, а `vite preview` віддає останню збірку. Друга причина: ваш компонент
лежить на окремій сторінці, якої немає в збірці, бо за замовчуванням збирається лише `index.html`, і сервер віддає її
замість сторінки уроку.

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| ефект | код, який React запускає наприкінці коміту, щоб узгодити компонент із системою поза React |
| зовнішня система | усе, чим React не керує: мережа, таймер, подія вікна, сторонній віджет |
| синхронізація | узгодження зовнішньої системи з поточними пропсами й станом компонента |
| список залежностей | другий аргумент `useEffect`, значення, зміна яких вимагає запустити ефект знову |
| функція прибирання | функція, яку повертає ефект; вона скасовує зроблене цим запуском ефекту |
| витік | ресурс, який програма тримає, хоч його вже ніхто не використовує |
| гонка | ситуація, у якій результат залежить від порядку прибуття відповідей |
| прапорець `ignore` | змінна запуску ефекту, яку прибирання ставить у `true`, щоб результат цього запуску не потрапив у стан |
| `AbortController` | об'єкт браузера, який скасовує очікування на запит через свій сигнал |
| `vite preview` | локальний сервер, який віддає останню збірку з теки `dist` |

## Що читати далі

- [Розбір читання до цього дня](../reading/f1-d16-reading.md): що саме написано в матеріалах дня й де що шукати.
- Synchronizing with Effects: глава React, яку ви читаєте сьогодні.
- useEffect: довідник із застереженнями й розділом про типові проблеми.
- AbortController: сторінка MDN про об'єкт скасування.
- vite preview і Multi-Page App: сторінки документації Vite про перегляд збірки й про кілька сторінок.
- Лекція «Коли ефект не потрібен»: наступний день.

---

Лекцію написано для цього курсу. Вона спирається на документацію React, документацію Vite, сторінки MDN і коротко
згадує рецепт із книжки How to Design Programs. Усе переказано своїми словами, а права на ці тексти належать їхнім
авторам.
