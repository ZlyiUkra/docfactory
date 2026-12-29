# Лекція. Фаза 1, день 13. Редюсер

Вчора ви зібрали стан в одному батькові. Коли такого стану стає багато, з'являється нова проблема: правила його зміни
розкидано по обробниках, і легко забути одне поле. Ця лекція пояснює редюсер, тобто функцію, у якій стоять усі такі
правила. Ви побачите, коли саме React її викликає, чому вона мусить бути чистою і як перевірити її без браузера.
Скільки займає кожна частина, сказано в розділі «Як читати цю лекцію».

Приклади з React запущено на версії 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node. Приклади без
React запущено в самому Node 26. Вивід під прикладами справжній. Типи перевірено компілятором `tsc` версії 6.0. У
справжньому браузері перевірено лише `console.assert` і форму з практики: редюсер є звичайною функцією, і його
результат від браузера не залежить.

Застереження про версію компілятора: у перших лекціях про TypeScript команда `tsc` мала версію 7, а в проєкті `spa`
вона має версію 6.0. Це вимушене обмеження через ESLint. ESLint читає файли TypeScript через пакет
`typescript-eslint`, а цей пакет у версії 8.72 працює лише з TypeScript, нижчим за 6.1. Тому версію TypeScript у `spa`
закріплено на 6.0. Коли `typescript-eslint` запрацює з TypeScript 7, обмеження можна буде зняти.

Приклади цієї лекції можна запустити самому. Кожен приклад є окремим файлом у теці `spa/src/lab/f1-d13/`. Файл, ім'я
якого закінчується на `.test.tsx` чи `.test.jsx`, Vitest запускає як тест. Файл без React, ім'я якого закінчується
просто на `.ts`, виконує сам Node командою `node`. Над кожним прикладом стоїть команда, яка його запускає, і тека, з
якої її виконують. Прапорець `--disable-console-intercept` у командах Vitest просить друкувати кожен `console.log`
одразу, без службового заголовка над ним. У блоках виводу стоять лише рядки, які надрукував сам код, а підсумок
Vitest ми не показуємо. Деякі приклади частини 2 навмисно містять помилки, і `tsc` знайде їх, коли перевірятиме увесь
`spa/src`. Тому в частині 2, коли ви закінчите з лекцією й розбором читання та перейдете до практики, видаліть теку
`spa/src/lab/f1-d13/`. Після частини 1 цю теку залиште: її приклади `tsc` приймає, а файл `washer.ts` із неї потрібен
прикладам частини 2. Практика дня лежить в іншій теці, `spa/src/lessons/f1-d13/`, і від видалення не постраждає.

**Після лекції ви зможете пояснити:**

- яку проблему розв'язує редюсер і чому вона видна не одразу;
- що таке дія і чому її називають тим, що сталося;
- у якому порядку працюють обробник, `dispatch`, тіло компонента й редюсер;
- чому редюсер мусить бути чистим і де тоді обчислювати випадкове значення чи час;
- що саме подвоює `<StrictMode>` і що від цього псується;
- як `switch` і об'єднання типів не дають забути дію;
- як перевірити редюсер без React і чим `console.assert` відрізняється від тесту;
- що Node робить із файлом `.ts` і які записи він не приймає;
- коли брати редюсер, а коли досить `useState`.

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
| 1 | Від `useState` до редюсера | пральна машина, яка забуває час; перехід до редюсера за три кроки; коли React викликає редюсер і що отримує кожна дія; та сама функція `dispatch`; той самий стан і мутація в редюсері; чому редюсер мусить бути чистим; звідки назва | 30 хвилин | переписати компонент із кількома `useState` на редюсер і пояснити, коли й скільки разів React його викликає |
| 2 | Типи, перевірка й вибір хука | п'ять помилок редюсера, які знаходить `tsc`; редюсер без типів; `dispatch` під час рендеру; перевірка без React і `console.assert`; як Node виконує TypeScript; рецепт; третій аргумент `useReducer`; `useState` чи `useReducer`; запитання за всю лекцію | 25 хвилин | перевірити редюсер без React, прочитати помилки `tsc` у редюсері й вибрати між `useState` і `useReducer` |

**Разом на всю лекцію:** 55 хвилин.

## Частина 1 з 2. Від `useState` до редюсера

Ця частина починає з пральної машини, яка після кнопки «Стоп» показує 90 хвилин без програми. Ви перепишете її на
редюсер за три кроки, побачите, коли саме React викликає редюсер, і зрозумієте, чому редюсер мусить бути чистим.

## Пральна машина, яка забуває час

Ви робите панель керування пральною машиною. Людина обирає програму, а програма задає температуру й час. Кнопка
«Старт» запускає прання, а якщо програму не обрано, панель показує попередження. Кнопка «Стоп» повертає панель у
початковий стан. Полів стану п'ять, і ви пишете те, що вже вмієте:

Частина файла `spa/src/lab/f1-d13/panel-state.test.tsx`, окремо не запускається:

```tsx
function Panel() {
  const [program, setProgram] = useState('')
  const [degrees, setDegrees] = useState(0)
  const [minutes, setMinutes] = useState(0)
  const [running, setRunning] = useState(false)
  const [warning, setWarning] = useState<string | null>(null)

  function chooseCotton() {
    setProgram('Бавовна')
    setDegrees(60)
    setMinutes(90)
    setWarning(null)
  }
  function start() {
    if (program === '') {
      setWarning('Спершу оберіть програму')
      return
    }
    setRunning(true)
    setWarning(null)
  }
  function stop() {
    setProgram('')
    setDegrees(0)
    setRunning(false)
    setWarning(null)
    // setMinutes(0) тут забуто
  }
  return (
    <>
      <p>{program || 'немає'}, {degrees}°, {minutes} хв, {running ? 'пере' : 'стоїть'}{warning && `, ${warning}`}</p>
      <button onClick={chooseCotton}>Бавовна</button>
      <button onClick={start}>Старт</button>
      <button onClick={stop}>Стоп</button>
    </>
  )
}
```

Тест клацає кнопки в такому порядку й друкує панель після кожного клацання. Компонент `Panel` і цей тест лежать в
одному файлі. Ось увесь файл:

Файл `spa/src/lab/f1-d13/panel-state.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d13/panel-state.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Цей коментар просить Vitest створити імітацію браузера, бо без документа компонент показати ніде.
import { useState } from 'react'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

function Panel() {
  const [program, setProgram] = useState('')
  const [degrees, setDegrees] = useState(0)
  const [minutes, setMinutes] = useState(0)
  const [running, setRunning] = useState(false)
  const [warning, setWarning] = useState<string | null>(null)

  function chooseCotton() {
    setProgram('Бавовна')
    setDegrees(60)
    setMinutes(90)
    setWarning(null)
  }
  function start() {
    if (program === '') {
      setWarning('Спершу оберіть програму')
      return
    }
    setRunning(true)
    setWarning(null)
  }
  function stop() {
    setProgram('')
    setDegrees(0)
    setRunning(false)
    setWarning(null)
    // setMinutes(0) тут забуто
  }
  return (
    <>
      <p>{program || 'немає'}, {degrees}°, {minutes} хв, {running ? 'пере' : 'стоїть'}{warning && `, ${warning}`}</p>
      <button onClick={chooseCotton}>Бавовна</button>
      <button onClick={start}>Старт</button>
      <button onClick={stop}>Стоп</button>
    </>
  )
}

test('панель', () => {
  const { container } = render(<Panel />)
  const panel = () => container.querySelector('p')?.textContent // текст панелі, який зараз стоїть у документі
  console.log('спочатку', panel())
  for (const name of ['Старт', 'Бавовна', 'Старт', 'Стоп']) {
    fireEvent.click(screen.getByText(name)) // клацання по кнопці з таким написом
    console.log(name.padEnd(8), panel())
  }
  cleanup() // прибирає компонент із документа
})
```

Ось що надрукував цей тест:

```text
спочатку немає, 0°, 0 хв, стоїть
Старт    немає, 0°, 0 хв, стоїть, Спершу оберіть програму
Бавовна  Бавовна, 60°, 90 хв, стоїть
Старт    Бавовна, 60°, 90 хв, пере
Стоп     немає, 0°, 90 хв, стоїть
```

В останньому рядку програми немає, а 90 хвилин є. Компілятор тут мовчить, лінт мовчить, і React не каже нічого, бо
кожен виклик сам по собі правильний. Помилка лежить між викликами: правило «стоп скидає все» не записане ніде цілком.
Воно розсипане на окремі виклики в кількох обробниках, а кожне нове поле доведеться дописувати в усі ці місця.

Подивіться ще раз на код. Щоб зрозуміти, як змінюється стан, треба прочитати всі обробники. Обробник водночас описує
дві речі: що зробила людина і яким має стати стан. Редюсер розділяє ці дві речі.

## Від `useState` до редюсера за три кроки

Сторінка `Extracting State Logic into a Reducer` описує перехід трьома кроками. Пройдемо їх на пральній машині.

### Перший крок: обробник каже, що сталося

Заберемо з обробників усі виклики `set`. Натомість обробник надсилає **дію**, тобто звичайний об'єкт JavaScript, який
описує, що зробила людина. За домовленістю в дії є рядок `type` із назвою події, а в інших полях лежать дані, яких без
події не дізнатися:

Уривок, окремо не запускається:

```tsx
<button onClick={() => dispatch({ type: 'start_pressed' })}>Старт</button>
```

Сторінка підкреслює різницю: ви більше не кажете React, що робити, а кажете, що щойно зробила людина. Назву обирають
відповідно: `start_pressed` означає «натиснули старт», а не `set_running`. Форму дії React не перевіряє, тому вона
може бути будь-якою, а поле `type` є лише домовленістю.

Чому назва важлива? Порівняймо дві можливі дії. Дія «постав `running` у `true`» уже містить рішення і нічого не каже
про те, що робити, коли програму не обрано. Дія «натиснули старт» рішення не містить, тому умову доведеться перевірити
там, де дію обробляють, тобто в одному місці, у редюсері. Ту саму різницю на кількості квитків показує в теорії цієї
частини блок «Дія описує подію, а не нове значення».

### Другий крок: написати редюсер

**Редюсер** є функцією, яка отримує поточний стан і дію, а повертає наступний стан. Ось файл, який ми далі
запускатимемо і в Vitest, і без нього:

Файл `spa/src/lab/f1-d13/washer.ts`:

```ts
export type Washer = {
  program: string
  degrees: number
  minutes: number
  running: boolean
  warning: string | null
}

// Дія каже, що зробила людина, а не яким має стати стан.
export type WasherAction =
  | { type: 'program_chosen'; program: string; degrees: number; minutes: number }
  | { type: 'start_pressed' }
  | { type: 'stop_pressed' }

export const IDLE: Washer = { program: '', degrees: 0, minutes: 0, running: false, warning: null }

export function washerReducer(washer: Washer, action: WasherAction): Washer {
  switch (action.type) {
    case 'program_chosen': {
      return {
        ...washer,
        program: action.program,
        degrees: action.degrees,
        minutes: action.minutes,
        warning: null,
      }
    }
    case 'start_pressed': {
      if (washer.program === '') return { ...washer, warning: 'Спершу оберіть програму' }
      return { ...washer, running: true, warning: null }
    }
    case 'stop_pressed': {
      return IDLE
    }
    default: {
      const rest: never = action
      return rest
    }
  }
}
```

Прочитаємо рядок за рядком те, що тут нове.

- Тип `WasherAction` є розрізнюваним об'єднанням, яке пояснила лекція «TypeScript: основи». Лекція «TypeScript у
  React» уже показала такий тип для дій, а сьогодні ви бачите його в роботі.
- Функцію оголошено поза компонентом, бо все потрібне вона отримує аргументами. Сторінка радить саме так.
- Запис `switch (action.type)` перевіряє спільне поле. Сторінка `Extracting State Logic` називає `switch` звичайним
  способом писати редюсер, хоча `if` дає той самий результат.
- Кожен `case` обгорнуто фігурними дужками, а всередині є `return`. Що станеться без дужок і без `return`, показує
  частина 2 цієї лекції в розділі «Типи: помилки, які знаходить `tsc`».
- Запис `...washer` переносить решту полів, як пояснила лекція «Об'єкти й масиви в стані». Без нього інші поля
  зникнуть.
- Гілка `default` із типом `never` є перевіркою повноти з лекції «TypeScript: основи». Значення туди не потрапляє, а
  забута дія стане помилкою компіляції.
- Дія `stop_pressed` повертає `IDLE`, тому правило «стоп скидає все» записано одним рядком, і забути поле неможливо.

Зверніть увагу, що `program_chosen` за один раз змінює чотири поля. Це не проблема, а мета: **одна дія описує одну
взаємодію людини, навіть якщо змінює багато даних**. Сторінка наводить приклад: кнопка «Скинути» на формі з п'ятьма
полями надсилає одну дію, а не п'ять окремих.

### Третій крок: під'єднати до компонента

Хук `useReducer` отримує редюсер і початковий стан, а повертає поточний стан і функцію `dispatch`:

Файл `spa/src/lab/f1-d13/panel-reducer.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d13/panel-reducer.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Цей коментар просить Vitest створити імітацію браузера, бо без документа компонент показати ніде.
import { useReducer } from 'react'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'
import { IDLE, washerReducer } from './washer.ts'

function Panel() {
  const [washer, dispatch] = useReducer(washerReducer, IDLE)
  return (
    <>
      <p>{washer.program || 'немає'}, {washer.degrees}°, {washer.minutes} хв, {washer.running ? 'пере' : 'стоїть'}{washer.warning && `, ${washer.warning}`}</p>
      <button onClick={() => dispatch({ type: 'program_chosen', program: 'Бавовна', degrees: 60, minutes: 90 })}>Бавовна</button>
      <button onClick={() => dispatch({ type: 'start_pressed' })}>Старт</button>
      <button onClick={() => dispatch({ type: 'stop_pressed' })}>Стоп</button>
    </>
  )
}

test('панель', () => {
  const { container } = render(<Panel />)
  const panel = () => container.querySelector('p')?.textContent // текст панелі, який зараз стоїть у документі
  console.log('спочатку', panel())
  for (const name of ['Старт', 'Бавовна', 'Старт', 'Стоп']) {
    fireEvent.click(screen.getByText(name)) // клацання по кнопці з таким написом
    console.log(name.padEnd(8), panel())
  }
  cleanup() // прибирає компонент із документа
})
```

Новий компонент лежить у новому файлі разом із тим самим тестом. Замість `useState` файл імпортує `useReducer`, а
редюсер і початковий стан бере з `washer.ts`. Тест надрукував таке:

```text
спочатку немає, 0°, 0 хв, стоїть
Старт    немає, 0°, 0 хв, стоїть, Спершу оберіть програму
Бавовна  Бавовна, 60°, 90 хв, стоїть
Старт    Бавовна, 60°, 90 хв, пере
Стоп     немає, 0°, 0 хв, стоїть
```

Останній рядок тепер правильний. Обробники стали по одному рядку, а всі правила лежать в одному місці.

Звідки беруться температура й час? Їх знає обробник кнопки «Бавовна», тому він кладе їх у дію разом із назвою
програми. А правило «обрати програму значить прибрати попередження» стоїть у редюсері.

## Коли React викликає редюсер

Новачок часто думає, що `dispatch` одразу викликає редюсер. Подивимося на справжній порядок. Компонент нижче записує
кожну подію в масив `steps`, а обробник надсилає дві дії:

Частина файла `spa/src/lab/f1-d13/dispatch-order.test.tsx`, окремо не запускається:

```tsx
const steps: string[] = [] // журнал, у який кожен учасник дописує рядок

function reducer(n: number, action: { type: 'plus'; by: number }): number {
  steps.push(`редюсер: стан ${n}, дія ${action.by}`)
  return n + action.by
}
function Load() {
  steps.push('тіло компонента: початок')
  const [n, dispatch] = useReducer(reducer, 0)
  steps.push(`тіло компонента: useReducer дав ${n}`)
  return (
    <button onClick={() => {
      steps.push('обробник: початок')
      dispatch({ type: 'plus', by: 1 })
      steps.push('обробник: перший dispatch повернувся')
      dispatch({ type: 'plus', by: 10 })
      steps.push(`обробник: кінець, n усе ще ${n}`)
    }}>кілограмів: {n}</button>
  )
}
```

Тест показує компонент, очищує журнал і клацає кнопку один раз:

Файл `spa/src/lab/f1-d13/dispatch-order.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d13/dispatch-order.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useReducer } from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

const steps: string[] = [] // журнал, у який кожен учасник дописує рядок

function reducer(n: number, action: { type: 'plus'; by: number }): number {
  steps.push(`редюсер: стан ${n}, дія ${action.by}`)
  return n + action.by
}
function Load() {
  steps.push('тіло компонента: початок')
  const [n, dispatch] = useReducer(reducer, 0)
  steps.push(`тіло компонента: useReducer дав ${n}`)
  return (
    <button onClick={() => {
      steps.push('обробник: початок')
      dispatch({ type: 'plus', by: 1 })
      steps.push('обробник: перший dispatch повернувся')
      dispatch({ type: 'plus', by: 10 })
      steps.push(`обробник: кінець, n усе ще ${n}`)
    }}>кілограмів: {n}</button>
  )
}

test('порядок dispatch і редюсера', () => {
  render(<Load />)
  steps.length = 0 // перший показ теж дописав рядки, а нас цікавить лише клацання
  fireEvent.click(screen.getByRole('button'))
  console.log(steps.join('\n'))
  console.log(screen.getByRole('button').textContent) // напис на кнопці після клацання
})
```

```text
обробник: початок
обробник: перший dispatch повернувся
обробник: кінець, n усе ще 0
тіло компонента: початок
редюсер: стан 0, дія 1
редюсер: стан 1, дія 10
тіло компонента: useReducer дав 11
кілограмів: 11
```

| Крок | Хто діє | Що відбувається | `n` у цьому рендері |
|------|---------|-----------------|---------------------|
| 1 | обробник | викликає `dispatch`, а React кладе дію в чергу | 0 |
| 2 | обробник | викликає `dispatch` удруге, і черга має дві дії | 0 |
| 3 | обробник | закінчується, а змінна `n` лишилася старою | 0 |
| 4 | React | викликає тіло компонента | ще не отримано |
| 5 | `useReducer` усередині тіла | проходить чергу й викликає редюсер на кожну дію | ще не отримано |
| 6 | `useReducer` | повертає 11 | 11 |
| 7 | React | записує результат у документ | 11 |

З цього порядку випливають чотири наслідки.

**Редюсер є частиною рендеру.** Сторінка каже це прямо: редюсери виконуються під час рендеру, а дії чекають у черзі до
наступного рендеру. Звідси вся вимога чистоти, про яку йдеться далі.

**Дії проходять по черзі.** Друга дія отримала результат першої. Це той самий механізм, який лекція «Рендер, коміт і
знімок стану» пояснила для функцій-оновлювачів: сторінка `Extracting State Logic` порівнює їх безпосередньо. Отже, два
`dispatch` не потребують запису на зразок `setN((old) => ...)`, бо редюсер завжди отримує найсвіжіший стан.

**Після `dispatch` змінна лишається старою.** Рядок «n усе ще 0» є знімком стану, тим самим, що для `useState`. Якщо
наступне значення потрібне просто в обробнику, довідник `useReducer` радить обчислити його самому: викликати
`reducer(state, action)`. Це можливо лише тому, що редюсер є звичайною чистою функцією.

**Функція `dispatch` одна на весь час життя компонента.** Перевіримо це на окремому компоненті. Він складає кожну
отриману функцію в `Set`, тобто в колекцію, яка зберігає лише різні значення. Редюсер тут навмисно найкоротший: він
завжди додає один і дію не читає, тому другого параметра не має, а `dispatch()` викликано без аргументу:

Файл `spa/src/lab/f1-d13/same-dispatch.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d13/same-dispatch.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useReducer } from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

const seen = new Set<unknown>()

function Same() {
  const [n, dispatch] = useReducer((x: number) => x + 1, 0)
  seen.add(dispatch) // кожен рендер додає функцію, яку цього разу повернув useReducer
  return <button onClick={() => dispatch()}>{n}</button>
}

test('одна функція dispatch', () => {
  render(<Same />) // перший рендер
  fireEvent.click(screen.getByRole('button')) // другий рендер
  fireEvent.click(screen.getByRole('button')) // третій рендер
  console.log('різних функцій dispatch за три рендери:', seen.size)
})
```

```text
різних функцій dispatch за три рендери: 1
```

У колекції лежить одна функція, тому всі три рендери отримали те саме посилання. Довідник називає це сталою
тотожністю. Вона знадобиться в темах про ефекти й контекст: таку функцію можна передавати іншим компонентам, і
посилання на неї не зміниться.

Довідник каже, що дію передають у `dispatch` єдиним аргументом, тому всі дані кладуть у саму дію.

### Той самий стан означає немає оновлення

Якщо редюсер повернув той самий об'єкт, React порівнює його через `Object.is` і пропускає оновлення, як пояснила
лекція «Об'єкти й масиви в стані». Тому, коли дія нічого не змінює, варто повернути отриманий стан без змін. Скільки
разів React при цьому викликає компонент, лічить у теорії цієї частини блок «Те саме посилання — дітей не
перемальовано».

Але те саме правило робить мутацію небезпечною. Редюсер нижче змінює наявний об'єкт і повертає його, а інша дія
повертає копію. Компонент показує хвилини, яких спочатку 30, а тест клацає дві кнопки й після кожної друкує екран:

Файл `spa/src/lab/f1-d13/mutating-reducer.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d13/mutating-reducer.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useReducer } from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

type W = { minutes: number; running: boolean }
type A = { type: 'more' } | { type: 'noop' }

function mutating(w: W, a: A): W {
  if (a.type === 'more') { w.minutes += 10; return w }
  return { ...w }
}

function Timer() {
  const [w, dispatch] = useReducer(mutating, { minutes: 30, running: false })
  return (
    <>
      <p>{w.minutes} хв</p>
      <button onClick={() => dispatch({ type: 'more' })}>ще</button>
      <button onClick={() => dispatch({ type: 'noop' })}>інше</button>
    </>
  )
}

test('мутація в редюсері', () => {
  render(<Timer />)
  const shown = () => screen.getByText(/хв/).textContent // що стоїть у документі
  fireEvent.click(screen.getByText('ще'))
  console.log('після «ще»:', shown())
  fireEvent.click(screen.getByText('інше'))
  console.log('після «інше»:', shown())
})
```

```text
після «ще»: 30 хв
після «інше»: 40 хв
```

Перший рядок показує 30, хоча в об'єкті вже лежить 40: клацання «ще» не оновило екран, бо посилання те саме. Другий
рядок показує 40, бо дія `noop` створила копію. Це той самий ефект, що й у лекції «Об'єкти й масиви в стані», лише
тепер помилка сидить у редюсері. Тому, коли дані змінилися, редюсер завжди має повертати новий об'єкт.

## Чому редюсер мусить бути чистим

Лекція «Чистота й дерево» пояснила, що **чиста функція** від тих самих вхідних даних завжди дає той самий результат і
нічого не змінює ззовні. Редюсер мусить бути таким, бо він виконується під час рендеру, а рендер React може запускати
двічі чи повторювати.

Сторінка називає конкретні заборони: без запитів, без таймерів, без дій, що впливають на щось поза компонентом, а
об'єкти й масиви оновлюються без мутації. Подивімося, що ламається.

### Лічильник усередині редюсера

Припустимо, запису прання треба дати номер, і ви берете звичайну змінну-лічильник. У коді нижче є два варіанти. У
першому лічильник стоїть у редюсері, а в другому він стоїть в обробнику, і номер приїжджає в дії. Кожне клацання додає
один запис, а кнопка показує номери всіх записів. Тест клацає тричі кожен варіант без `<StrictMode>` і з ним:

Файл `spa/src/lab/f1-d13/impure-counter.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d13/impure-counter.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode, useReducer, type ReactNode } from 'react'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

type Item = { id: number; name: string }
type S = { items: Item[] }
type A = { type: 'added'; name: string }

let nextId = 1

function impure(s: S, a: A): S {
  return { items: [...s.items, { id: nextId++, name: a.name }] } // редюсер змінює змінну поза собою
}

function pure(s: S, a: A & { id: number }): S {
  return { items: [...s.items, { id: a.id, name: a.name }] } // редюсер лише записує номер із дії
}

const numbers = (s: S) => s.items.map((item) => item.id).join()

function InReducer() {
  const [s, dispatch] = useReducer(impure, { items: [] })
  return <button onClick={() => dispatch({ type: 'added', name: 'x' })}>{numbers(s)}</button>
}

function InHandler() {
  const [s, dispatch] = useReducer(pure, { items: [] })
  return <button onClick={() => dispatch({ type: 'added', id: nextId++, name: 'x' })}>{numbers(s)}</button>
}

function run(label: string, tree: ReactNode) {
  nextId = 1 // кожен варіант починає лічити з одиниці
  render(tree)
  for (let i = 0; i < 3; i++) fireEvent.click(screen.getByRole('button'))
  console.log(label, screen.getByRole('button').textContent)
  cleanup()
}

test('лічильник у редюсері й в обробнику', () => {
  run('лічильник у редюсері, без StrictMode:', <InReducer />)
  run('лічильник у редюсері, StrictMode:   ', <StrictMode><InReducer /></StrictMode>)
  run('лічильник в обробнику, без StrictMode:', <InHandler />)
  run('лічильник в обробнику, StrictMode:   ', <StrictMode><InHandler /></StrictMode>)
})
```

```text
лічильник у редюсері, без StrictMode: 1,2,3
лічильник у редюсері, StrictMode:    2,4,6
лічильник в обробнику, без StrictMode: 1,2,3
лічильник в обробнику, StrictMode:    1,2,3
```

Усередині `<StrictMode>` React викликає редюсер двічі на кожну дію, як показала лекція «Чистота й дерево». Записів усе
одно три, бо React бере результат одного виклику, а другий відкидає. Але зміну змінної поза функцією відкинути нікому,
тому лічильник зростає подвійно. Обробник React двічі не викликає, бо обробник чистим бути не зобов'язаний, тому в
другому варіанті номери правильні.

Так само роблять з кожним значенням, яке береться не зі стану й не з дії: його обчислюють поза редюсером. Таблиця
показує, де саме.

| Що потрібно | Де обчислити | Що потрапляє в дію |
|-------------|--------------|--------------------|
| новий ідентифікатор | в обробнику | `id` |
| поточний час `Date.now()` | в обробнику | `at` |
| випадкове число `Math.random()` | в обробнику | `value` |
| запит у мережу | в обробнику чи ефекті | лише його відповідь, коли вона прийшла |
| запис у `localStorage` | в ефекті чи обробнику | нічого, бо запис не є частиною стану |

Те, що час не можна читати в редюсері, легко перевірити. Функція `reduce` проганяє той самий журнал дій двічі. Цей
приклад не потребує React, тому його виконує сам Node, а команда стоїть над файлом. Як Node читає файл `.ts`, пояснює
частина 2 цієї лекції в розділі «Як Node виконує TypeScript»:

Файл `spa/src/lab/f1-d13/clock.ts`, запуск з теки `spa`: `node src/lab/f1-d13/clock.ts`:

```ts
type T = { at: number }
const r = (_state: T, _action: { type: 'pressed' }): T => ({ at: Date.now() })
const log = [{ type: 'pressed' as const }]
const first = log.reduce(r, { at: 0 })
await new Promise((done) => setTimeout(done, 5)) // чекаємо п'ять мілісекунд
const second = log.reduce(r, { at: 0 })
console.log('Date.now у редюсері, той самий журнал дав той самий стан?', first.at === second.at)
```

```text
Date.now у редюсері, той самий журнал дав той самий стан? false
```

Журнал той самий, а час у стані різний, тому такий редюсер не є чистим. Отже, час читайте в обробнику й передавайте
його в дії. Риска на початку імен `_state` і `_action` каже читачеві, що ці параметри навмисно не вжито; лінтер
проєкту на них усе одно скаржиться, але це лише дослід. Чому тут стоїть саме `reduce`, пояснює наступний розділ.

### Звідки назва

Лекція «Масиви й об'єкти функційно» пояснила, що метод `reduce` згортає масив в одне значення. Функція, яку йому
передають, отримує результат на цей момент і поточний елемент, а повертає наступний результат. Сторінка каже, що
редюсер отримав назву саме звідси: він отримує стан на цей момент і дію, а повертає наступний стан. Отже, редюсер не
«зменшує» код, хоча слово схоже. Він згортає історію дій у стан.

Звідси ще одна вигода: журнал дій і чистий редюсер повністю визначають стан. У теорії цієї частини блок «Дії — дані:
журнал і відтворення» відтворює екран форми одним рядком `log.reduce(reducer, INITIAL)`. З нечистим редюсером
відтворення не збіглося б.

## Що винести з частини 1

- Редюсер є функцією, яка отримує поточний стан і дію, а повертає наступний стан. Усі правила зміни стану лежать у
  ній.
- Дія описує, що зробила людина, а не яким має стати стан. Одна взаємодія людини дає одну дію, навіть якщо вона змінює
  багато полів.
- Виклик `dispatch` лише ставить дію в чергу. Редюсер виконується під час наступного рендеру, і кожна дія отримує
  результат попередньої.
- Після `dispatch` змінна стану в обробнику лишається старою, а функція `dispatch` та сама в усіх рендерах.
- Якщо редюсер повертає той самий об'єкт, React пропускає оновлення, тому мутація в редюсері ховає зміну.
- Редюсер мусить бути чистим, тому лічильник, час і випадкові числа обчислюють в обробнику й передають у дії.

## Зупинка після частини 1: перевірте себе

**1. Обробник надсилає дві дії підряд. Що отримує редюсер на другій дії?**

<details><summary>Відповідь</summary>

Результат першої дії. React проходить чергу під час наступного рендеру й передає кожній дії стан, який повернула
попередня.

</details>

**2. Редюсер на дію «ще» робить `w.minutes += 10` і повертає `w`. Чому екран не оновився?**

<details><summary>Відповідь</summary>

Редюсер повернув той самий об'єкт. React порівнює новий стан зі старим через `Object.is`, бачить те саме посилання й
пропускає оновлення.

</details>

**3. Чому під `<StrictMode>` лічильник `nextId++` у редюсері дає номери 2, 4, 6?**

<details><summary>Відповідь</summary>

У режимі `<StrictMode>` React викликає редюсер двічі на кожну дію й один результат відкидає. Зміну змінної поза
редюсером відкинути нікому, тому лічильник зростає вдвічі швидше.

</details>

## Частина 2 з 2. Типи, перевірка й вибір хука

Перша частина переписала пральну машину на редюсер і пояснила, чому він мусить бути чистим. Ця частина показує, які
помилки редюсера знаходить компілятор `tsc`, як перевірити редюсер без React і що Node робить із файлом `.ts`, а
наприкінці допомагає вибрати між `useState` і `useReducer`.

## Типи: помилки, які знаходить `tsc`

П'ять типових помилок редюсера зручно показати разом. Ми спершу запустили їх, а потім передали компілятору з
налаштуваннями шаблону Vite. Він, зокрема, вмикає `noFallthroughCasesInSwitch`, тобто заборону переходу між гілками
`switch` без `return`.

Перші чотири помилки лежать в одному файлі. Node виконує його, не дивлячись на типи, тому ми бачимо, що
редюсер робить під час роботи:

Файл `spa/src/lab/f1-d13/mistakes.ts`, запуск з теки `spa`: `node src/lab/f1-d13/mistakes.ts`:

```ts
type W = { minutes: number; running: boolean }
type A = { type: 'more' } | { type: 'start_pressed' }

const START: W = { minutes: 30, running: false }
const MORE: A = { type: 'more' }
const PRESSED: A = { type: 'start_pressed' }

// У return забуто ...w, тому поле running зникає.
function noSpread(w: W, _a: A): W {
  return { minutes: w.minutes + 10 }
}

// Гілка 'more' не має return, тому виконання переходить у наступну гілку.
function noReturn(w: W, a: A): W {
  switch (a.type) {
    case 'more':
      w = { ...w, minutes: w.minutes + 10 }
    case 'start_pressed':
      return { ...w, running: true }
  }
}

// Немає default і немає гілки для дії 'start_pressed'.
function noBranch(w: W, a: A): W {
  switch (a.type) {
    case 'more':
      return { ...w, minutes: w.minutes + 10 }
  }
}

// У назві дії пропущено літеру s.
function typo(w: W, a: A): W {
  switch (a.type) {
    case 'start_presed':
      return { ...w, running: true }
    default:
      return w
  }
}

console.log('забуто ...w:', noSpread(START, MORE))
console.log('case без return:', noReturn(START, MORE))
console.log('немає гілки:', noBranch(START, PRESSED))
console.log('помилка в назві:', typo(START, PRESSED))
```

```text
забуто ...w: { minutes: 40 }
case без return: { minutes: 40, running: true }
немає гілки: undefined
помилка в назві: { minutes: 30, running: false }
```

П'ята помилка не дає файлу навіть запуститися, тому вона лежить в окремому файлі:

Файл `spa/src/lab/f1-d13/redeclare.ts`, запуск з теки `spa`: `node src/lab/f1-d13/redeclare.ts`:

```ts
function twice(n: number, a: { type: 'one' | 'two' }): number {
  switch (a.type) {
    case 'one':
      const next = n + 1
      return next
    case 'two':
      const next = n + 2
      return next
  }
}

console.log(twice(1, { type: 'one' }))
```

Node показує місце помилки, а під ним друкує такий рядок:

```text
SyntaxError: Identifier 'next' has already been declared
```

Тепер передамо обидва файли компілятору. Вони лежать у теці `src`, тому команда `npx tsc --noEmit -p
tsconfig.app.json --pretty false`, запущена з теки `spa`, їх перевіряє. Ось її рядки про ці два файли:

```text
src/lab/f1-d13/mistakes.ts(10,3): error TS2741: Property 'running' is missing in type '{ minutes: number; }' but required in type 'W'.
src/lab/f1-d13/mistakes.ts(16,5): error TS7029: Fallthrough case in switch.
src/lab/f1-d13/mistakes.ts(24,32): error TS2366: Function lacks ending return statement and return type does not include 'undefined'.
src/lab/f1-d13/mistakes.ts(34,10): error TS2678: Type '"start_presed"' is not comparable to type '"start_pressed" | "more"'.
src/lab/f1-d13/redeclare.ts(4,13): error TS2451: Cannot redeclare block-scoped variable 'next'.
src/lab/f1-d13/redeclare.ts(7,13): error TS2451: Cannot redeclare block-scoped variable 'next'.
src/lab/f1-d13/redeclare.ts(8,14): error TS2454: Variable 'next' is used before being assigned.
```

Рядок `TS2451` стоїть двічі, по разу на кожне з двох оголошень, а рядок `TS2454` є наслідком тієї самої помилки.
Зведемо обидва запуски в таблицю:

| Помилка в коді | Що під час роботи | Що каже `tsc` |
|----------------|-------------------|----------------|
| у `return` забуто `...w` | поле зникло: `{ minutes: 40 }` | `TS2741: Property 'running' is missing` |
| `case` без `return` | виконується код наступної гілки | `TS7029: Fallthrough case in switch` |
| немає `default` і не всі дії мають гілку | редюсер повертає `undefined` | `TS2366: Function lacks ending return statement` |
| помилка в назві `'start_presed'` | гілка ніколи не спрацює | `TS2678`: тип не можна порівняти |
| дві `const next` у `case` без дужок | `SyntaxError`, файл не виконується | `TS2451: Cannot redeclare block-scoped variable` |

Перші чотири помилки під час роботи не кажуть нічого, а лише дають хибний стан, тому `tsc` треба запускати, а не
чекати на повідомлення в консолі. Останній рядок пояснює фігурні дужки в кожному `case`. Без дужок усі гілки `switch`
ділять один блок, тому однакове ім'я конфліктує. Сторінка радить ставити дужки в кожному `case`.

Коли редюсер без типів отримує дію, якої не знає, він повертає `undefined`, і стан зникає цілком. Цей приклад навмисно
написано на JavaScript у файлі `.test.jsx`, бо TypeScript такий редюсер не пропустив би. Компонент читає поле зі
стану:

Файл `spa/src/lab/f1-d13/untyped.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d13/untyped.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useReducer } from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

function untyped(w, a) {
  switch (a.type) {
    case 'more':
      return { minutes: w.minutes + 10 }
  } // для будь-якої іншої дії функція нічого не повертає, тобто повертає undefined
}

function Odd() {
  const [w, dispatch] = useReducer(untyped, { minutes: 30 })
  return <button onClick={() => dispatch({ type: 'less' })}>{w.minutes} хв</button>
}

test('редюсер без типів', () => {
  render(<Odd />)
  try {
    fireEvent.click(screen.getByRole('button'))
  } catch (error) {
    console.log('невідомий type:', error.message) // у тесті помилка рендеру долітає сюди
  }
})
```

```text
невідомий type: Cannot read properties of undefined (reading 'minutes')
```

Рендер після дії отримав стан `undefined`, а вираз `w.minutes` спробував прочитати з нього поле. Повідомлення називає
поле, хоча справжня причина лежить у редюсері. Довідник `useReducer` для такого випадку радить кидати помилку
наприкінці функції: тоді повідомлення назве дію, а не поле, яке випадково виявилось першим. У TypeScript цю роботу
виконує перевірка повноти, а для даних, які типи не контролюють, наприклад дії з мережі, кинути помилку все одно
корисно.

Помилки з діями `tsc` знаходить і з другого боку, в обробнику, де дію надсилають. Лекція «TypeScript у React»
показала, що він каже про виклик `dispatch` із неіснуючою дією чи без потрібного поля. У практиці цієї частини такі
дії стоять під коментарем `@ts-expect-error`. Його пояснила та сама лекція: коментар просить компілятор вважати
помилку в наступному рядку очікуваною, а якщо помилки немає, скаржиться.

### Виклик під час рендеру

Лекція «Рендер, коміт і знімок стану» показала, що виклик `set` просто в тілі компонента просить новий рендер під час
рендеру, і так по колу, доки React не зупинить петлю помилкою. З `dispatch` виходить те саме:

Файл `spa/src/lab/f1-d13/loop.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d13/loop.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useReducer } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Loop() {
  const [n, dispatch] = useReducer((x: number) => x + 1, 0)
  return <button onClick={dispatch()}>{n}</button>
}

test('dispatch під час рендеру', () => {
  try {
    render(<Loop />)
  } catch (error) {
    console.log((error as Error).message) // React зупиняє петлю й кидає помилку
  }
})
```

```text
Too many re-renders. React limits the number of renders to prevent an infinite loop.
```

Запис `onClick={dispatch()}` викликає функцію під час рендеру, а не після клацання. Виклик просить новий рендер, а той
знову викликає функцію. Правильно передати стрілку, яка викличе її пізніше: `onClick={() => dispatch()}`. Цю помилку
знаходить і `tsc`: він каже, що `void`, тобто результат `dispatch()`, не підходить для `onClick`.

## Перевірка без React

Редюсер не залежить ні від React, ні від браузера, тому перевірити його можна в звичайному файлі:

Файл `spa/src/lab/f1-d13/check.ts`:

```ts
import { IDLE, washerReducer } from './washer.ts'

const chosen = washerReducer(IDLE, { type: 'program_chosen', program: 'Бавовна', degrees: 60, minutes: 90 })
console.assert(chosen.minutes === 90, 'програма задала хвилини')

const refused = washerReducer(IDLE, { type: 'start_pressed' })
console.assert(refused.running === false, 'без програми машина не стартує')
console.assert(refused.running === true, 'навмисно хибна перевірка')

console.log('кінець файла')
```

Команда `node check.ts` виконує цей файл. Ми запустили її окремим процесом, як це робить тест `checks.test.ts` у
практиці, і надрукували те, що повернув запуск. Файл `run-check.ts` лежить поруч із `check.ts`. Запускати його треба з
цієї самої теки, бо він шукає `check.ts` у теці, з якої його запущено:

Файл `spa/src/lab/f1-d13/run-check.ts`, запуск з теки `spa/src/lab/f1-d13`: `node run-check.ts`:

```ts
import { spawnSync } from 'node:child_process'

const { status, stdout, stderr } = spawnSync('node', ['check.ts'], { encoding: 'utf8' })
console.log({ status, stdout, stderr })
```

**Потоком** називають канал, куди програма пише текст: `stdout` для звичайного виводу, `stderr` для помилок. У
терміналі вони виглядають як один текст, але програма може читати їх окремо. Поле `status` є **кодом завершення**,
тобто числом, яке програма повертає системі. Функція `spawnSync` читає ці потоки окремо, тому вивід такий:

```text
{
  status: 0,
  stdout: 'кінець файла\n',
  stderr: 'Assertion failed: навмисно хибна перевірка\n'
}
```

### Що робить `console.assert`

Функція отримує умову й повідомлення. Якщо умова істинна, вона мовчить. Якщо умова хибна, вона пише повідомлення.
Вивід вище показує три особливості, які треба знати.

**Програма не зупиняється.** Рядок «кінець файла» надруковано після хибної перевірки. Кожна наступна перевірка теж
виконається.

**Код завершення лишається 0.** Для командного рядка програма пройшла успішно. Саме тому прихований тест у вашому
`checks.test.ts` дивиться не лише на код завершення, а й на порожній `stderr`. Без такого тесту можна не помітити
рядка з повідомленням.

**Текст іде в `stderr`.** Сторінка MDN про цю функцію каже, що вона пише повідомлення про помилку в консоль. Ми
перевірили це в Chromium: у консолі з'являється наше повідомлення, а наступний рядок програми виконується, як і в
Node.

Отже, `console.assert` є найпростішою перевіркою, але не повноцінним тестом. Тест Vitest падає й друкує, що очікував і
що отримав. Сьогодні ви робите обидва види: перевірки в `checks.ts` доводять незалежність від React, а
`examples.test.tsx` є звичайними прикладами рецепта.

### Як Node виконує TypeScript

Лекція «Проєкт: Vite, лінт, TypeScript» пояснила, що перетворення коду лише вирізає типи й нічого не перевіряє. Node
26 уміє те саме без сторонніх пакетів. Сторінка [Modules: TypeScript](https://nodejs.org/api/typescript.html) називає
це **стиранням типів** (type stripping): Node замінює анотації типів порожнечею й виконує решту як JavaScript. Цю
можливість увімкнено без прапорців, а з Node 24.12 документація називає її стабільною. Звідси випливають чотири межі,
і кожну ми перевірили.

Файл `spa/src/lab/f1-d13/not-number.ts`, запуск з теки `spa`: `node src/lab/f1-d13/not-number.ts`:

```ts
const n: number = 'не число'
console.log(n, typeof n)
```

```text
не число string
```

**Node не перевіряє типи.** Він їх лише стирає, тому цей файл працює. Перевіряє типи тільки `tsc`, і про цей файл він
каже: `Type 'string' is not assignable to type 'number'`.

| Запис | Що каже Node | Як правильно |
|-------|--------------|--------------|
| `import { IDLE } from './washer'` | `ERR_MODULE_NOT_FOUND` | `from './washer.ts'` |
| `import { Washer, IDLE } from './washer.ts'` | `does not provide an export named 'Washer'` | `import { type Washer, IDLE }` |
| `enum Mode { Cotton, Quick }` | `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX` | об'єднання рядків |

**Розширення обов'язкове.** Node не вгадує файл, а сторінка каже це прямо. Щоб `tsc` не скаржився на таке розширення,
шаблон Vite вмикає налаштування `allowImportingTsExtensions`.

**Імпорт типу пишуть зі словом `type`.** Без нього Node вважає тип справжнім значенням і не знаходить його, бо у
файлі-джерелі типи вже стерто. Налаштування шаблону `verbatimModuleSyntax` змушує компілятор вимагати це слово
заздалегідь.

**`enum` не підходить.** Йому потрібна заміна запису кодом, а не лише стирання. Налаштування шаблону
`erasableSyntaxOnly` забороняє такі записи вже в `tsc`. Саме тому ваш `checks.ts` може імпортувати `order.ts` напряму:
заготовка не містить нічого, що Node не вміє стерти.

## Рецепт: шаблон випливає з опису дій

Практика дня йде за рецептом книжки How to Design Programs. Лекція «Пропси й умовний рендер» пояснила, що скільки
варіантів в описі даних, стільки гілок у функції. Тип `Action` у вашому `order.ts` є таким описом: кожен варіант є
об'єктом зі своїми полями. У книжці такі дані описує глава `Itemizations and Structures`, а вся її думка лягає на
`switch` одним реченням: у кожній гілці доступні поля лише цього варіанта.

Функцію `orderReducer` ви вже написали в практиці частини 1. Таблиця показує, що кожен крок рецепта дав саме для неї.
Звірте її зі своїм кодом:

| Крок рецепта | Що він дає |
|--------------|------------|
| опис даних | готовий: `Order` описує стан, а `Action` перелічує шість дій |
| призначення й сигнатура | одне речення про наступний стан і сигнатура із заготовки |
| приклади | щонайменше один на кожну дію, а для межі окремий приклад, що повернуто те саме посилання |
| перелік вхідних даних | коментар у тілі: у кожній гілці є `order`, а поля дії залежать від варіанта |
| шаблон | `switch (action.type)` з гілкою на кожний варіант і `default` із `never` |
| перевірка | Vitest запускає приклади, `tsc` перевіряє `@ts-expect-error`, а Node виконує `checks.ts` |

## Початкове значення третім аргументом

Хук приймає ще один необов'язковий аргумент. Припустимо, початковий стан треба обчислити функцією `make`. Порівняймо
два записи на компоненті, який показали й двічі клацнули:

Файл `spa/src/lab/f1-d13/third-arg.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d13/third-arg.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode, useReducer, type ReactNode } from 'react'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

let renders = 0
let calls = 0
const start = 5

function make(n: number) {
  calls++ // рахуємо, скільки разів React виконав обчислення
  return n * 2
}
const r = (n: number) => n + 1

function Second() {
  renders++
  const [n, dispatch] = useReducer(r, make(start)) // другий аргумент є результатом виклику
  return <button onClick={() => dispatch()}>{n}</button>
}

function Third() {
  renders++
  const [n, dispatch] = useReducer(r, start, make) // третій аргумент є самою функцією
  return <button onClick={() => dispatch()}>{n}</button>
}

function run(label: string, tree: ReactNode) {
  renders = 0
  calls = 0
  render(tree)
  fireEvent.click(screen.getByRole('button'))
  fireEvent.click(screen.getByRole('button'))
  console.log(`${label}: рендерів ${renders}, викликів ${calls} | на кнопці ${screen.getByRole('button').textContent}`)
  cleanup()
}

test('третій аргумент useReducer', () => {
  run('make(start) другим аргументом', <Second />)
  run('make третім аргументом', <Third />)
  run('make третім аргументом у StrictMode', <StrictMode><Third /></StrictMode>)
})
```

```text
make(start) другим аргументом: рендерів 3, викликів 3 | на кнопці 12
make третім аргументом: рендерів 3, викликів 1 | на кнопці 12
make третім аргументом у StrictMode: рендерів 6, викликів 2 | на кнопці 12
```

У першому записі `make` виконується на кожному рендері, а результат React відкидає. Це те саме, що лекція «Об'єкти й
масиви в стані» показувала для ініціалізатора `useState`. Різниця лише в тому, що `useReducer` отримує функцію і її
аргумент окремо, а `make(start)` викликає сам React. Під `<StrictMode>` така функція виконується двічі, а тіло
компонента теж виконується двічі, звідси шість рендерів. Тому функція `make` теж мусить бути чистою.

У вашій практиці `INITIAL` є готовою константою, тому третій аргумент не потрібен.

## `useState` чи `useReducer`

Сторінка порівнює їх за кількома ознаками й прямо каже, що вони рівноцінні: один завжди можна переписати на інший.

| Ознака | `useState` | `useReducer` |
|--------|------------|--------------|
| обсяг коду спочатку | менше | більше: редюсер і дії |
| обсяг, коли багато схожих обробників | росте | менше, бо правила спільні |
| читання при простих оновленнях | дуже легко | потрібно перейти до редюсера |
| читання при складних оновленнях | компонент роздувається | що сталося, видно в обробниках, а як змінити стан, видно в редюсері |
| пошук помилки | важко сказати, де і чому стан став неправильним | можна надрукувати кожну дію й кожен стан |
| перевірка без компонента | логіка лежить у компоненті | редюсер є окремою функцією |

Практичні ознаки на користь редюсера такі: кілька полів змінюються разом, один і той самий запис про поля повторюється
в кількох обробниках, наступний стан залежить від кількох полів, а ще помилки виникають саме через неправильні
оновлення. Сторінка радить брати редюсер, коли ви часто бачите такі помилки, і додає, що не все треба переписувати.

Для одного прапорця чи одного поля `useState` коротший, і це нормально. В одному компоненті можна мати обидва хуки.
Сторінка це дозволяє. Але поля, які скидаються разом, мають лежати в одному місці, бо інакше дія скидання не знає про
частину з них.

## Типові хибні уявлення

**«`dispatch` викликає редюсер».** Він кладе дію в чергу. Редюсер викликається під час наступного рендеру, усередині
`useReducer`. Це показав журнал `steps` у частині 1.

**«Після `dispatch` стан уже новий».** Змінна в обробнику лишається знімком цього рендеру. Наступне значення можна
обчислити викликом редюсера.

**«Під `<StrictMode>` дія надсилається двічі».** Обробник виконується один раз, а двічі виконується редюсер. Тому
лічильник у редюсері стрибає через одиницю, а лічильник в обробнику ні.

**«Це ламає лише `<StrictMode>`, тому його треба вимкнути».** Він нічого не ламає, а показує помилку, яка вже є.
Лекція «Чистота й дерево» пояснює, чому вимикати його не варто.

**«Дія каже, яким має бути стан».** Дія каже, що сталося. Якщо дія `set_running` несе готове значення, правила
лишаються в обробниках, і редюсер нічого не дає.

**«`console.assert` зупинить програму, якщо щось не так».** Програма йде далі, а код завершення лишається 0.

**«Node перевірив типи, бо запустив `.ts`».** Він їх лише стер. Файл із рядком у числовій змінній виконався без
жодного слова.

**«Редюсер зобов'язаний змінювати стан».** Він може повернути отриманий стан без змін, і тоді React пропустить
оновлення.

**«Редюсер кращий за `useState`».** Він кращий для складних оновлень. Для простих він лише додає код.

## Як це проявиться далі в React

Номери днів у цьому переліку рахуються від початку фази: у перших двох пунктах від початку фази 1, а далі від початку
фази 3.

- **День 14, контекст.** Глибоким компонентам можна передати стан і `dispatch` контекстом, не передаючи пропси через
  кожен рівень. Сталість `dispatch` тут дуже доречна.
- **Дні 16–19, ефекти.** Запит у мережу, заборонений у редюсері, живе в обробнику або в ефекті, а його відповідь
  потрапляє в стан як дія. Довідник також каже, що `dispatch` можна не вказувати в залежностях ефекту.
- **Фаза 3, день 7, стор поза React.** Стор повертає новий знімок даних за тим самим правилом: той самий об'єкт
  означає, що нічого не змінилося.
- **Фаза 3, день 11, глобальний стан.** Бібліотека Redux теж будує стан редюсерами й діями, тому сьогоднішня думка
  перейде туди майже без змін.

## Перевірте себе

**1. Обробник надсилає дві дії підряд. Скільки разів викликається редюсер, скільки рендерів і що отримує друга дія?**

<details><summary>Відповідь</summary>

Редюсер викликається двічі, а рендер один. Обидві дії чекають у черзі, і під час рендеру React проходить її. Друга дія
отримує результат першої.

</details>

**2. Обробник після `dispatch` друкує стан. Що він побачить і як дізнатися наступний стан?**

<details><summary>Відповідь</summary>

Старе значення, бо змінна є знімком цього рендеру. Наступний стан можна обчислити самому: `reducer(state, action)`.

</details>

**3. Лічильник `nextId++` стоїть у редюсері, і під `<StrictMode>` номери стрибають через одиницю, а записів правильна
кількість. Чому записів не подвоїлось?**

<details><summary>Відповідь</summary>

React бере результат одного з двох викликів, а другий відкидає, тому до стану потрапляє один запис. Зміна змінної поза
функцією не є результатом, тому її ніхто не відкидає.

</details>

**4. Куди перенести `Date.now()`, якщо час потрібен у стані?**

<details><summary>Відповідь</summary>

В обробник. Він обчислює час і передає в дії: `dispatch({ type: 'started', at: Date.now() })`. Редюсер лише записує
значення з дії, тому лишається чистим.

</details>

**5. Чому після `w.minutes += 10; return w` екран не оновився, а потім «наздогнав»?**

<details><summary>Відповідь</summary>

Посилання те саме, тому `Object.is` дав `true`, і React пропустив оновлення. Дані вже змінилися, тому наступний
справжній рендер їх показав.

</details>

**6. Що робить гілка `default` із `const rest: never = action`?**

<details><summary>Відповідь</summary>

Вона не дає забути дію. Поки всі варіанти розібрано, значення туди не потрапляє, і тип `never` підходить. Якщо гілки
бракує, компілятор повідомить назву забутого варіанта.

</details>

**7. `checks.ts` надрукував `Assertion failed`, але команда завершилася кодом 0. Чому, і як це помічає тест дня?**

<details><summary>Відповідь</summary>

Функція `console.assert` лише пише в `stderr` і не зупиняє програму. Тому `checks.test.ts` запускає файл окремим
процесом і вимагає порожній `stderr`, а не лише нульовий код завершення.

</details>

**8. Чому файл `.ts` із явною помилкою типів виконується в Node?**

<details><summary>Відповідь</summary>

Node стирає анотації типів і виконує решту, а типів не перевіряє. Перевірка належить `tsc`, тому в дні є окрема
команда для нього.

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| редюсер | чиста функція, яка отримує стан і дію та повертає наступний стан |
| дія | звичайний об'єкт, який описує, що сталося; за домовленістю має поле `type` |
| `dispatch` | функція, яка кладе дію в чергу й просить новий рендер |
| чиста функція | функція, яка від тих самих даних дає той самий результат і нічого не змінює ззовні |
| перевірка повноти | прийом із типом `never`, який перетворює забутий варіант на помилку компіляції |
| потік `stdout` і `stderr` | канали, куди програма пише звичайний вивід і помилки |
| код завершення | число, яке програма повертає системі; нуль означає успіх |
| стирання типів | спосіб Node виконувати TypeScript: анотації прибираються, решта виконується |

## Що читати далі

- [Розбір читання до цього дня](../reading/f1-d13-reading.md): що саме написано в матеріалах дня й де що шукати.
- Extracting State Logic into a Reducer: глава React, яку ви читаєте сьогодні.
- useReducer: довідник із застереженнями й типовими проблемами.
- Modules: TypeScript: сторінка Node про стирання типів і його межі.
- console.assert(): сторінка MDN про перевірку в консолі.
- Itemizations and Structures: глава книжки про дані з варіантів, що мають поля.

---

Лекцію написано для цього плану. Вона спирається на документацію React і Node, сторінки MDN та переказує рецепт із
книжки How to Design Programs. Усе переказано своїми словами, а права на ці тексти належать їхнім авторам.
