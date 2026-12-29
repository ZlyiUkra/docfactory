# Розбір читання. Фаза 1, день 8. Рендер, коміт і знімок стану

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де в чужих текстах що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Читайте в такому порядку: спершу лекцію, потім три сторінки React саме в такій послідовності: `Render and Commit`,
`State as a Snapshot`, `Queueing a Series of State Updates`. Кожна спирається на попередню. Потім перегляньте розділи
`Troubleshooting` довідника `useState`. Сторінки про таймери читайте тоді, коли дійдете до прикладу з таймером. Розділ
книжки ви вже читали до дня 3 цієї фази, тому досить таблиці наприкінці. Специфікацій у сьогоднішньому читанні немає.

Приклади в документації React написані на JavaScript у файлах `.js`, а ваш проєкт написано на TypeScript у файлах
`.tsx`. Приклади цього розбору запущено на React 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node, а
не в самому браузері.

Кожен приклад лежить у тій самій теці `spa/src/lab/f1-d08/`, що й приклади лекції, і запускається так само: над ним
стоїть команда, яку виконують із теки `spa`. Приклад зі сторінки документації ми переносимо в файл тесту майже без
змін, а що саме змінили, сказано в коментарі над кодом. Під кожним прикладом стоїть те, що надрукував запуск. Сторінки
React часто викликають `alert`, а jsdom не вміє показувати таке вікно. Тому тести підміняють `alert` записом
`vi.spyOn(window, 'alert')`, і замість вікна в консолі з'являється рядок `alert: …`.

## `Render and Commit`

**Де читати:** [react.dev/learn/render-and-commit](https://react.dev/learn/render-and-commit).

**Що це за текст.** Це коротка сторінка команди React про те, що відбувається між вашим кодом і екраном. Вона вводить
слова, якими користуються дві наступні сторінки. На початку автори порівнюють компоненти з кухарями, а React з
офіціантом. Це аналогія, де замовлення від гостя є запуском, готування на кухні є рендером, а подача страви на стіл є
комітом. Сторінка не містить вправ.

**Якщо часу мало,** прочитайте `Step 2: React renders your components` і `Step 3: React commits changes to the DOM`.

### `Step 1: Trigger a render`

Є лише дві причини для рендеру: перший показ або оновлення стану компонента чи одного з його предків. Підрозділ
`Initial render` показує виклик `createRoot` і `root.render`, який у вашому проєкті стоїть у файлі `main.tsx`.
Підрозділ `Re-renders when state updates` каже, що оновлення стану автоматично ставить рендер у чергу.

### `Step 2: React renders your components`

Тут стоїть головне речення сторінки: рендер є викликом ваших компонентів. При першому показі React викликає кореневий
компонент, а далі той, чий стан змінився. Процес рекурсивний: якщо компонент повернув інший компонент, React викликає
і його.

Сторінка окремо розрізняє, що робить React на цьому кроці. При першому показі він створює вузли DOM. При наступних він
лише обчислює, що змінилося, але нічого не робить з цією інформацією аж до наступного кроку.

**Застереження `Pitfall`** вимагає, щоб рендер був чистим обчисленням, і нагадує, що `Strict Mode` викликає функцію
двічі. Цю тему розглядав день «Чистота й дерево».

**Блок `Optimizing performance`** каже, що перемальовувати всіх нащадків не завжди оптимально, але просить не
оптимізувати передчасно. Посилання в цьому блоці веде на стару документацію, тому його можна пропустити. Цією темою
займається фаза 2.

### `Step 3: React commits changes to the DOM`

При першому показі React додає створені вузли через `appendChild`. При наступних він робить найменше потрібних дій.
Жирне речення сторінки варто запам'ятати: React змінює вузли DOM, лише якщо між рендерами є різниця.

Приклад показує `Clock`, у якого щосекунди змінюється час, а поруч стоїть `<input>`. Текст у полі не зникає, бо поле
стоїть у JSX на тому самому місці. У файлі `App` є `useEffect`, якого ви ще не вчили, тому не вчитуйтеся в нього.
Лекція відтворює цю ситуацію зі спостерігачем, який рахує зміни в документі, і показує випадок, де рендер був, а змін
нуль.

### `Epilogue: Browser paint`

Після коміту браузер малює екран. Сторінка каже, що цей крок часто теж називають рендерингом, тому в документації
React вживається слово painting. Лекція «Як браузер малює» пояснює цей крок докладно. У jsdom малювання немає, тому
запуском ми його не перевіряли.

**Навіщо це вам.** Перше запитання співбесіди з картки дня має відповідь саме тут. У практиці рядок «Лічильник: …»
змінюється на кроці коміту, а обробник працює раніше і за рендер, і за коміт.

## `State as a Snapshot`

**Де читати:** [react.dev/learn/state-as-a-snapshot](https://react.dev/learn/state-as-a-snapshot).

**Що це за текст.** Сторінка пояснює, чому змінна стану поводиться не так, як звичайна змінна, яку можна прочитати й
записати. Вона побудована на маленьких дослідах: сторінка просить передбачити результат, а потім показує, що вийшло.

**Якщо часу мало,** прочитайте `State over time` повністю.

### `Setting state triggers renders`

Приклад показує форму, де `setIsSent(true)` веде до нового рендеру. Сторінка наголошує: щоб інтерфейс відреагував на
подію, треба оновити стан. У прикладі є `e.preventDefault()`, про який ви читали вчора.

### `Rendering takes a snapshot in time`

Тут сторінка вводить саме слово «знімок». Під час рендеру пропси, обробники й локальні змінні обчислюються зі стану на
цю мить. Далі йде образ, який варто прочитати буквально: стан живе в самому React поза вашою функцією, як на полиці.
Викликаючи компонент, React дає йому значення для цього конкретного рендеру.

Потім іде дослід із кнопкою «+3», яка додає лише один. Ось він у файлі тесту, який клацає кнопку один раз:

Файл `spa/src/lab/f1-d08/docs-plus-three.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/docs-plus-three.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки State as a Snapshot, розділ Rendering takes a snapshot in time. Прибрано лише export default.

function Counter() {
  const [number, setNumber] = useState(0);

  return (
    <>
      <h1>{number}</h1>
      <button onClick={() => {
        setNumber(number + 1);
        setNumber(number + 1);
        setNumber(number + 1);
      }}>+3</button>
    </>
  )
}

test('Counter зі сторінки', async () => {
  const user = userEvent.setup()
  render(<Counter />)
  await user.click(screen.getByRole('button'))
  console.log('після клацання на екрані:', screen.getByRole('heading').textContent)
})
```

```text
після клацання на екрані: 1
```

Сторінка пояснює це **методом підстановки**: подумки підставте значення стану в код обробника, і ви побачите
`setNumber(0 + 1)` три рази. Цей прийом варто взяти собі. Він працює для будь-якого обробника.

### `State over time`

Це найважливіший розділ. Перший дослід викликає `setNumber(number + 5)`, а потім `alert(number)`:

Файл `spa/src/lab/f1-d08/docs-plus-five-alert.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/docs-plus-five-alert.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test, vi } from 'vitest'

// Код компонента узято зі сторінки State as a Snapshot, розділ State over time, перший приклад. Прибрано лише export default.

function Counter() {
  const [number, setNumber] = useState(0);

  return (
    <>
      <h1>{number}</h1>
      <button onClick={() => {
        setNumber(number + 5);
        alert(number);
      }}>+5</button>
    </>
  )
}

test('Counter зі сторінки', async () => {
  const user = userEvent.setup()
  // jsdom не вміє показувати alert, тому тест підміняє його друком у консоль.
  vi.spyOn(window, 'alert').mockImplementation((message) => console.log('alert:', message))
  render(<Counter />)
  await user.click(screen.getByRole('button'))
  console.log('після клацання на екрані:', screen.getByRole('heading').textContent)
})
```

```text
alert: 0
після клацання на екрані: 5
```

Другий дослід запускає `alert` із затримкою три секунди, уже після нового рендеру. Тест не чекає три секунди, а
проматує їх: Vitest замінює `setTimeout` підробкою, і тест сам пересуває її час. Докладно про це розповідає розділ про
`vi.useFakeTimers` у розборі читання частини 2.

Файл `spa/src/lab/f1-d08/docs-plus-five-timeout.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/docs-plus-five-timeout.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react';
import { act, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test, vi } from 'vitest'

// Код компонента узято зі сторінки State as a Snapshot, розділ State over time, другий приклад. Прибрано лише export default.

function Counter() {
  const [number, setNumber] = useState(0);

  return (
    <>
      <h1>{number}</h1>
      <button onClick={() => {
        setNumber(number + 5);
        setTimeout(() => {
          alert(number);
        }, 3000);
      }}>+5</button>
    </>
  )
}

test('Counter зі сторінки', async () => {
  vi.useFakeTimers({ shouldAdvanceTime: true })
  const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime })
  // jsdom не вміє показувати alert, тому тест підміняє його друком у консоль.
  vi.spyOn(window, 'alert').mockImplementation((message) => console.log('alert:', message))
  render(<Counter />)
  await user.click(screen.getByRole('button'))
  console.log('після клацання на екрані:', screen.getByRole('heading').textContent)
  await act(async () => { vi.advanceTimersByTime(3000) }) // проматуємо три секунди
  vi.useRealTimers()
})
```

```text
після клацання на екрані: 5
alert: 0
```

Екран уже показує 5, а `alert` через три секунди все одно показав 0. Жирне речення
каже, що значення змінної стану ніколи не змінюється в межах рендеру, навіть якщо код обробника асинхронний.

Далі сторінка пояснює, чим це корисно, на формі із затримкою п'ять секунд: якщо адресата змінили під час затримки,
повідомлення все одно каже про того, хто був на мить натискання.

Сторінка не пояснює механізм цього словом «замикання», а лише описує результат. Механізм є тим самим, що в лекції
«Функції та замикання». Лекція цього дня показує його, зберігаючи старі обробники в масив.

### `Recap` і `Challenges`

`Recap` дає найточніші формулювання на всю тему. Зверніть увагу на такий пункт: змінні й обробники не переживають
новий рендер, кожен рендер має власні.

| Вправа | Що вона тренує | Чи робити сьогодні |
|--------|----------------|--------------------|
| `Implement a traffic light` | чи залежить `alert` від місця відносно `set` | так; запишіть свою відповідь, перш ніж відкривати розв'язок, бо це головний висновок сторінки |

**Навіщо це вам.** Кнопка «+1 і прочитати» повторює перший дослід із розділу `State over time`, а кнопка «+1 і
повідомити через 3 с» повторює другий.

## `Queueing a Series of State Updates`

**Де читати:**
[react.dev/learn/queueing-a-series-of-state-updates](https://react.dev/learn/queueing-a-series-of-state-updates).

**Що це за текст.** Сторінка пояснює, як React обробляє кілька викликів `set`. Вона дає таблиці, де чергу пройдено
рядок за рядком.

**Якщо часу мало,** прочитайте `Updating the same state multiple times before the next render` і підсумок наприкінці
`What happens if you replace state after updating it`.

### `React batches state updates`

Сторінка повертається до кнопки «+3» з розділу `State as a Snapshot` і називає другу причину її результату: React чекає, поки виконається весь код обробника, і лише тоді
обробляє оновлення. Тут знову є аналогія: офіціант не біжить на кухню після першої страви, а дає гостю закінчити
замовлення. Це і є **пакетування** (batching).

Останній абзац розділу задає межу: React не об'єднує оновлення з різних навмисних подій. Лекція перевіряє це подвійним
клацанням і додає випадки, про які сторінка не каже: `setTimeout` і `await`.

### `Updating the same state multiple times before the next render`

Сторінка вводить **оновлювач** (updater function), тобто функцію `n => n + 1`, передану в `set`. Вона прямо каже, що
це нечастий випадок. Ось приклад сторінки з трьома оновлювачами:

Файл `spa/src/lab/f1-d08/docs-updater-three.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/docs-updater-three.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки Queueing a Series of State Updates, розділ Updating the same state multiple times before the next render. Прибрано лише export default.

function Counter() {
  const [number, setNumber] = useState(0);

  return (
    <>
      <h1>{number}</h1>
      <button onClick={() => {
        setNumber(n => n + 1);
        setNumber(n => n + 1);
        setNumber(n => n + 1);
      }}>+3</button>
    </>
  )
}

test('Counter зі сторінки', async () => {
  const user = userEvent.setup()
  render(<Counter />)
  await user.click(screen.getByRole('button'))
  console.log('після клацання на екрані:', screen.getByRole('heading').textContent)
})
```

```text
після клацання на екрані: 3
```

Далі сторінка пояснює два кроки: React ставить функцію в чергу, а під час наступного рендеру проходить чергу й видає
кінцевий стан. Таблиця показує три рядки зі стовпцями «що в черзі», «`n`» і «що повертає».

Лекція показує одну деталь, якої на сторінці немає: у нашому запуску при першому клацанні перший оновлювач виконався
ще всередині виклику `set`. На результат це не впливає, але покладатися на момент виклику не можна.

### `What happens if you update state after replacing it`

Черга містить заміну на `5` і оновлювач. Заміна дає 5, а оновлювач отримує 5 і повертає 6:

Файл `spa/src/lab/f1-d08/docs-update-after-replace.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/docs-update-after-replace.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки Queueing a Series of State Updates, розділ What happens if you update state after replacing it. Прибрано лише export default.

function Counter() {
  const [number, setNumber] = useState(0);

  return (
    <>
      <h1>{number}</h1>
      <button onClick={() => {
        setNumber(number + 5);
        setNumber(n => n + 1);
      }}>Increase the number</button>
    </>
  )
}

test('Counter зі сторінки', async () => {
  const user = userEvent.setup()
  render(<Counter />)
  await user.click(screen.getByRole('button'))
  console.log('після клацання на екрані:', screen.getByRole('heading').textContent)
})
```

```text
після клацання на екрані: 6
```

Примітка `Note` додає корисну думку: запис `setState(5)` працює так само, як `setState(n => 5)`, де `n` не використовується.

### `What happens if you replace state after updating it`

Сюди додано третій запис, заміну на `42`. Результат 42 не залежить від того, що було раніше:

Файл `spa/src/lab/f1-d08/docs-replace-after-update.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/docs-replace-after-update.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки Queueing a Series of State Updates, розділ What happens if you replace state after updating it. Прибрано лише export default.

function Counter() {
  const [number, setNumber] = useState(0);

  return (
    <>
      <h1>{number}</h1>
      <button onClick={() => {
        setNumber(number + 5);
        setNumber(n => n + 1);
        setNumber(42);
      }}>Increase the number</button>
    </>
  )
}

test('Counter зі сторінки', async () => {
  const user = userEvent.setup()
  render(<Counter />)
  await user.click(screen.getByRole('button'))
  console.log('після клацання на екрані:', screen.getByRole('heading').textContent)
})
```

```text
після клацання на екрані: 42
```

Наприкінці розділу стоїть підсумок, який варто запам'ятати: функція-оновлювач лягає в чергу, а будь-яке інше значення лягає в чергу як заміна.

Абзац нижче каже, що оновлювачі виконуються під час рендеру, тому мають бути чистими й не можуть викликати `set`. У
`Strict Mode` React виконує кожен із них двічі.

### `Naming conventions`

Аргумент оновлювача зазвичай називають першими літерами змінної стану: `setEnabled(e => !e)`. Можна й довше:
`prevEnabled`.

### `Recap` і `Challenges`

| Вправа | Що вона тренує | Чи робити сьогодні |
|--------|----------------|--------------------|
| `Fix a request counter` | лічильник з `await` усередині обробника, де значення застаріває | так, це той самий механізм, що у прикладі лекції з відкладеною кнопкою |
| `Implement the state queue yourself` | написати функцію, яка проходить чергу | лише **після** практики частини 3, бо розв'язок цієї вправи збігається з функцією `applyQueue`, яку ви там напишете |

**Навіщо це вам.** Кнопки «+3 значенням» і «+3 оновлювачем» відтворюють перші два розділи. Функція `applyQueue`,
яку ви напишете в частині 3, є такою самою таблицею, записаною кодом.

## Довідник `useState`: розділи `Troubleshooting`

**Де читати:**
[react.dev/reference/react/useState#troubleshooting](https://react.dev/reference/react/useState#troubleshooting). Це
сторінка довідника, тому її не читають суцільно. Картка просить розділи, де описано типові помилки.

**Якщо часу мало,** прочитайте перші три підрозділи.

### `I've updated the state, but logging gives me the old value`

Цей підрозділ стоїть на сторінці
[react.dev/reference/react/useState#troubleshooting](https://react.dev/reference/react/useState#troubleshooting). Він
показує обробник із трьома `console.log`, і всі вони друкують те саме. Порада така: якщо наступне значення
потрібне зараз, збережіть його в окрему змінну перед викликом `set`.

Файл `spa/src/lab/f1-d08/next-value.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/next-value.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

function Till() {
  const [cups, setCups] = useState(2)
  function add() {
    const next = cups + 1
    setCups(next)
    console.log('cups =', cups, '| next =', next)
  }
  return <button onClick={add}>Чашок: {cups}</button>
}

test('наступне значення в окремій змінній', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Till />)
  await user.click(screen.getByRole('button'))
  console.log(screen.getByRole('button').textContent)
})
```

```text
cups = 2 | next = 3
Чашок: 3
```

### `I've updated the state, but the screen doesn't update`

Цей підрозділ і два наступні стоять на сторінці
[react.dev/reference/react/useState#troubleshooting](https://react.dev/reference/react/useState#troubleshooting). React
пропускає оновлення, якщо нове значення збігається зі старим за порівнянням `Object.is`. Типовий випадок
виникає, коли змінено сам об'єкт і передано той самий об'єкт у `set`:

Файл `spa/src/lab/f1-d08/same-object.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/same-object.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

let renders = 0
function Till() {
  renders = renders + 1
  const [order, setOrder] = useState({ cups: 1 })
  return <button onClick={() => { order.cups = order.cups + 1; setOrder(order) }}>Чашок: {order.cups}</button>
}

test('той самий об\'єкт у set', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Till />)
  await user.click(screen.getByRole('button'))
  await user.click(screen.getByRole('button'))
  console.log(screen.getByRole('button').textContent, '| рендерів:', renders)
})
```

```text
Чашок: 1 | рендерів: 1
```

Об'єкт у пам'яті змінився, а екран ні. Виправлення сторінка показує: передавати новий об'єкт. Докладно про це йдеться
в день «Об'єкти й масиви в стані».

### `I'm getting an error: "Too many re-renders"`

Сторінка наводить повідомлення й найчастішу причину: виклик обробника під час рендеру, запис
`onClick={handleClick()}`. Це пастка вчорашнього дня, побачена з іншого боку. Сьогодні та сама помилка трапляється,
якщо написати `setCount` прямо в тілі компонента.

### `My initializer or updater function runs twice`

У `Strict Mode` React викликає двічі функцію компонента, початкове значення у вигляді функції й оновлювач. Обробники
він двічі не викликає. Ось оновлювач у цьому режимі:

Файл `spa/src/lab/f1-d08/updater-twice.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/updater-twice.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode, useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

function Till() {
  const [cups, setCups] = useState(0)
  return (
    <button onClick={() => setCups((c) => { console.log('оновлювач, c =', c); return c + 1 })}>
      Чашок: {cups}
    </button>
  )
}

test('оновлювач у StrictMode', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<StrictMode><Till /></StrictMode>)
  await user.click(screen.getByRole('button'))
  console.log('--- друге клацання')
  await user.click(screen.getByRole('button'))
  console.log(screen.getByRole('button').textContent)
})
```

```text
оновлювач, c = 0
оновлювач, c = 0
--- друге клацання
оновлювач, c = 1
оновлювач, c = 1
Чашок: 2
```

Перші два рядки дало перше клацання. На ньому діє виняток, описаний у лекції: оновлювач виконався один раз усередині
виклику `set` і ще раз під час рендеру. Друге клацання дало два рядки з `c = 1`, бо `Strict Mode` викликав оновлювач
двічі. Лічильник показує 2, а не 4, бо один із двох результатів React відкидає. Сторінка показує, навіщо це потрібно: якщо
оновлювач змінює масив у стані через `push`, елемент додасться двічі, і ви помітите помилку.

### `I'm trying to set state to a function, but it gets called instead`

Функцію, передану в `useState` чи `set`, React вважає початковим значенням у вигляді функції або оновлювачем. Щоб
зберегти саму функцію, сторінка радить дописати `() =>` перед нею в обох місцях.

### Що ще на цій сторінці

Два інші місця стануть у пригоді сьогодні. Блок **`Is using an updater always preferred?`** у розділі `Updating state
based on the previous state` пояснює, що зазвичай різниці між значенням і оновлювачем немає, бо React оновлює стан до
наступного клацання. Список **`Caveats`** у розділі про функцію `set` містить короткий виклад майже всього, що ви
сьогодні вивчили, зокрема згадку про `flushSync`.

**Навіщо це вам.** Цей розділ є довідкою на той випадок, коли щось пішло не так. Після дня ви можете впізнати кожну з
цих помилок за назвою.

## Vitest: `vi.useFakeTimers` і `vi.advanceTimersByTime`

**Де читати:** [vi.useFakeTimers](https://vitest.dev/api/vi#vi-usefaketimers),
[vi.advanceTimersByTime](https://vitest.dev/api/vi#vi-advancetimersbytime). Сервер цього матеріалу називається
`vitest-docs`.

**Що це за текст.** Це записи в довіднику API об'єкта `vi`, через який Vitest дає допоміжні засоби для тестів. Читати
весь довідник не треба.

### `vi.useFakeTimers`

Функція підміняє таймери до виклику `vi.useRealTimers()`. Сторінка перелічує, що саме підмінено: `setTimeout`,
`setInterval`, їхні пари для скасування, `setImmediate` і `Date`. Сторінка окремо каже, що `queueMicrotask` і
`process.nextTick` типово не підмінено. Підміна живе, поки її не скасують, і тому приклади дня мають `afterEach(() =>
vi.useRealTimers())`, щоб вона не протекла в наступний тест.

### `vi.advanceTimersByTime`

Функція виконує всі таймери, час яких настав у межах заданої кількості мілісекунд. Запис сторінки показує
`setInterval` на 50 мс і проматування на 150 мс, що дає три виклики. Ось те саме з `setTimeout`:

Файл `spa/src/lab/f1-d08/fake-timeout.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/fake-timeout.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { test, vi } from 'vitest'

test('setTimeout і підроблений час', () => {
  const report = vi.fn()
  vi.useFakeTimers()
  setTimeout(report, 3000)
  console.log('до проматування:', report.mock.calls.length)
  vi.advanceTimersByTime(3000)
  console.log('після проматування:', report.mock.calls.length)
})
```

```text
до проматування: 0
після проматування: 1
```

### `shouldAdvanceTime`: окрема сторінка конфігурації

**Де читати:** [fakeTimers.shouldAdvanceTime](https://vitest.dev/config/faketimers#faketimers-shouldadvancetime). Цей
параметр описано не на сторінці `vi`, а в налаштуваннях.

Параметр каже бібліотеці підроблених таймерів пересувати підроблений час разом зі справжнім. Сторінка наводить
приклад: за кожні 20 мс справжнього часу підроблений час теж посувається на 20 мс. Сторінка не каже, навіщо це в
зв'язці з Testing Library. Лекція показує, що без цього параметра тест зависає: `TestTimeoutError: Test timed out in 5000ms.`, бо Testing
Library чекає на справжній `setTimeout(0)`.

**Навіщо це вам.** Приклад на кнопку «+1 і повідомити через 3 с» пишуть саме цими засобами, щоб не чекати три секунди.

## `user-event: Options`, параметр `advanceTimers`

**Де читати:** [testing-library.com/docs/user-event/options](https://testing-library.com/docs/user-event/options).
Сервер цього матеріалу називається `testing-library-docs`.

**Що це за текст.** Перелік параметрів виклику `userEvent.setup()`. Картка просить лише один.

**`advanceTimers`.** Бібліотека робить паузу між деякими діями. Якщо таймери підроблені, цю паузу треба пропускати, і
параметр отримує функцію, яка пересуває час у вашому засобі для тестів. Приклад на сторінці написано для Jest, а для
Vitest замість `jest.advanceTimersByTime` пишуть `vi.advanceTimersByTime`.

**Застереження на сторінці** просить не ставити `delay: null`, хоча таку пораду можна знайти в інтернеті. Сторінка
каже, що такий запис може дати несподівану поведінку.

**`delay`.** Сусідній параметр задає саму паузу. Сторінка каже, що пауза переносить наступну зміну в наступну задачу
циклу подій і так дає виконатися іншому асинхронному коду. Про цикл подій ішлося в лекції «Асинхронність».

**Навіщо це вам.** Виклик `userEvent.setup({ advanceTimers: vi.advanceTimersByTime })` стоїть у прикладі з таймером.

## How to Design Programs, `4.5 Itemizations`

**Де читати:** [розділ у
книжці](https://htdp.org/2023-8-14/Book/part_one.html#%28part._itemization._sec~3aitemization%29). Сервер цього
матеріалу називається `htdp-book`.

**Що це за текст.** Це книжка How to Design Programs, друге видання, авторів Matthias Felleisen, Robert Bruce Findler,
Matthew Flatt і Shriram Krishnamurthi, видавництва MIT Press, 2018 року. Розбір лише коротко переказує цей розділ, а
оригінал читайте за посиланням.

**Якщо часу мало,** цей розділ докладно переказує [розбір читання до дня 3 цієї фази](f1-d03-reading.md). Сьогодні
перегляньте таблицю нижче.

### Що взяти сьогодні

Нагадаємо суть. **Itemization** є описом даних, який перелічує варіанти: значення є або цим, або тим. Варіант може
бути цілим класом даних. Книжка наполягає, що гілок у функції має бути стільки, скільки варіантів в описі, а приклади
пишуть на кожен варіант. Вона також показує, що спершу треба перевіряти вид значення так, щоб перевірка підходила до
кожного варіанта.

| У книжці | У `queue.ts` |
|----------|--------------|
| опис даних у коментарі: значення є числом або функцією | тип `Update = number \| ((prev: number) => number)` |
| перевірка виду значення під час роботи | `typeof update === "function"` |
| `cond` із гілкою на кожен варіант | гілка для функції й гілка для числа |
| приклад на кожен варіант | `THREE_UPDATERS`, `THREE_BY_VALUE` і мішана черга |

**Навіщо це вам.** Сам React робить таку перевірку, коли отримує значення у функції `set`. Отже, сьогодні цей крок
рецепта описує реальну поведінку бібліотеки: у неї теж дві гілки, бо значення має два види.

## Перевірте себе

**1. Що сторінка `Render and Commit` називає рендером і що відбувається під час нього в наступних показах?**

<details><summary>Відповідь</summary>

Рендером вона називає виклик ваших компонентів. Під час наступних показів React лише обчислює, що змінилося, а в
документ записує це вже на кроці коміту.

</details>

**2. Як працює метод підстановки на сторінці `State as a Snapshot`?**

<details><summary>Відповідь</summary>

Значення стану на цей рендер подумки підставляють у код обробника. Якщо `number` дорівнює 0, то `setNumber(number +
1)` є `setNumber(0 + 1)`, а `alert(number)` є `alert(0)`, навіть у таймері.

</details>

**3. Чому `alert` у таймері на сторінці показує 0, хоча компонент уже перемалювався?**

<details><summary>Відповідь</summary>

Стрілку таймера створено в рендері, де `number` дорівнює 0. Новий рендер створив нову змінну, а ця стрілка читає
стару.

</details>

**4. Яке коротке правило наводить сторінка `Queueing a Series of State Updates` про те, що можна передати в `set`?**

<details><summary>Відповідь</summary>

Функція-оновлювач лягає в чергу як функція. Будь-яке інше значення лягає в чергу як заміна, без огляду на те, що там
уже є.

</details>

**5. Чому вправу `Implement the state queue yourself` краще робити після практики?**

<details><summary>Відповідь</summary>

Її розв'язок збігається з функцією `applyQueue` із завдання дня. Спершу варто написати свою.

</details>

**6. Що каже довідник про те, чому екран може не оновитися після `setOrder(order)`?**

<details><summary>Відповідь</summary>

React порівнює нове значення зі старим через `Object.is`. Якщо об'єкт той самий, навіть зі зміненими полями, оновлення
буде пропущено. Треба передавати новий об'єкт.

</details>

**7. Для чого в `userEvent.setup` передають `advanceTimers`, якщо таймери підроблені?**

<details><summary>Відповідь</summary>

Бібліотека робить паузи між діями через `setTimeout`. Підроблений таймер сам не спрацює, тому параметр дає бібліотеці
функцію, яка пересуває час.

</details>
