# Розбір читання. Фаза 3, день 12. Тести компонентів

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні три групи матеріалів. Документація Testing Library: README React Testing Library з першим
прикладом, сторінки `About Queries`, `ByRole` і `user-event: Introduction`, сторінки `React Testing Library: Setup` і
`React Testing Library: API` та README jest-dom. Документація Vitest: `Getting Started` і `Component Testing`.
Довідник React: сторінка `act`.

Читайте в такому порядку: спершу лекцію, потім README React Testing Library з прикладом, потім `About Queries` і
`ByRole`, потім `user-event: Introduction`, README jest-dom і `act`, а сторінки Vitest і сторінки `Setup` та `API`
наостанок. README з прикладом займає 10 хвилин, `About Queries` і `ByRole` 20, `user-event`, jest-dom і `act` 20,
Vitest, `Setup` і `API` 15.

Сервер `testing-library-docs` тримає сайт testing-library.com у кількох знімках, найновіший позначено `current`, а ще
README пакетів: React Testing Library до 16.3.3, jest-dom до 7.0.1. У вашому `spa` стоять саме React Testing Library
16.3.3 і jest-dom 7.0.1, а також DOM Testing Library 10.4.2 і user-event 14.6.8. Сервер `vitest-docs` тримає
документацію Vitest до 5.0.3, у вашому `spa` 5.1.0; сторінки, які ми розбираємо, від цього не змінюються. Сервер
`react-docs` тримає довідник React 19.3. Запускали ми приклади з README React Testing Library і зі сторінки `act`:
їхній вивід стоїть у першому й останньому з цих розділів. Твердження, біля яких стоять слова «наш запуск», перевірено
в React 19.3.1, Vitest 5.1.0 із середовищем jsdom 31.0.0; код, який дав кожен результат, стоїть у лекції або в цьому
розборі. React Testing Library поширюється за ліцензією MIT, а документація React — за ліцензією CC BY 4.0, тому
приклади наведено дослівно.

## React Testing Library: README, `Basic Example`

**Де читати:**
[github.com/testing-library/react-testing-library](https://github.com/testing-library/react-testing-library), розділ
`Examples`, підрозділ `Basic Example`. Той самий README лежить у вашому проєкті:
`node_modules/@testing-library/react/README.md`.

**Що це за текст.** Головна сторінка бібліотеки: яку проблему вона розв'язує, як її поставити і найменший приклад
тесту.

**Якщо часу мало,** прочитайте `The problem`, `The solution` і `Basic Example`.

Розділ `The problem` формулює задачу так: ви хочете тести, які не містять деталей реалізації компонентів і дають ту
впевненість, заради якої їх пишуть. Рефакторинг, тобто зміна реалізації без зміни того, що компонент робить, не має
ламати тести. Розділ `The solution` відповідає: бібліотека дає легкі допоміжні функції поверх `react-dom`, які
підштовхують до кращих тестів, а її головний принцип — та сама фраза «The more your tests resemble the way your
software is used, the more confidence they can give you», з якої лекція починає розділ «Поведінка і реалізація».

Приклад складається з двох файлів. Компонент `HiddenMessage` має прапорець з підписом «Show Message» і показує
дочірній текст, лише коли прапорець позначено. Тест показує компонент, перевіряє, що тексту немає, клацає підпис і
перевіряє, що текст з'явився.

Ми запустили обидва файли дослівно. Компонент лежить у `src/lab/f3-d12/docs/hidden-message.jsx`. Тест у README названо
`__tests__/hidden-message.js`, а ми поклали його в `src/lab/f3-d12/docs/__tests__/hidden-message.test.jsx`: Vitest
шукає тести за словом `.test.` у назві файла, а розширення `.jsx` потрібне, бо в коді є JSX. Шлях імпорту
`'../hidden-message'` від цього не змінився.

Файл `spa/src/lab/f3-d12/docs/hidden-message.jsx`:

```jsx
// hidden-message.js
import * as React from 'react'

// NOTE: React Testing Library works well with React Hooks and classes.
// Your tests will be the same regardless of how you write your components.
function HiddenMessage({children}) {
  const [showMessage, setShowMessage] = React.useState(false)
  return (
    <div>
      <label htmlFor="toggle">Show Message</label>
      <input
        id="toggle"
        type="checkbox"
        onChange={e => setShowMessage(e.target.checked)}
        checked={showMessage}
      />
      {showMessage ? children : null}
    </div>
  )
}

export default HiddenMessage
```

Файл `spa/src/lab/f3-d12/docs/__tests__/hidden-message.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d12/docs/__tests__/hidden-message.test.jsx --reporter=verbose --disable-console-intercept`:

```jsx
// __tests__/hidden-message.js
// these imports are something you'd normally configure Jest to import for you
// automatically. Learn more in the setup docs: https://testing-library.com/docs/react-testing-library/setup#cleanup
import '@testing-library/jest-dom'
// NOTE: jest-dom adds handy assertions to Jest and is recommended, but not required

import * as React from 'react'
import {render, fireEvent, screen} from '@testing-library/react'
import HiddenMessage from '../hidden-message'

test('shows the children when the checkbox is checked', () => {
  const testMessage = 'Test Message'
  render(<HiddenMessage>{testMessage}</HiddenMessage>)

  // query* functions will return the element or null if it cannot be found
  // get* functions will return the element or throw an error if it cannot be found
  expect(screen.queryByText(testMessage)).toBeNull()

  // the queries can accept a regex to make your selectors more resilient to content tweaks and changes.
  fireEvent.click(screen.getByLabelText(/show/i))

  // .toBeInTheDocument() is an assertion that comes from jest-dom
  // otherwise you could use .toBeDefined()
  expect(screen.getByText(testMessage)).toBeInTheDocument()
})
```

Спершу ми запустили тест так само, як решту дослідів, і він не дійшов до жодної перевірки:

```text
$ npx vitest run src/lab/f3-d12/docs/__tests__/hidden-message.test.jsx --reporter=verbose --disable-console-intercept
⎯⎯⎯⎯⎯⎯ Failed Suites 1 ⎯⎯⎯⎯⎯⎯⎯
 FAIL  src/lab/f3-d12/docs/__tests__/hidden-message.test.jsx [ src/lab/f3-d12/docs/__tests__/hidden-message.test.jsx ]
ReferenceError: expect is not defined
 ❯ node_modules/@testing-library/jest-dom/dist/index.mjs:10:1
 ❯ src/lab/f3-d12/docs/__tests__/hidden-message.test.jsx:4:1
      2| // these imports are something you'd normally configure Jest to import…
      3| // automatically. Learn more in the setup docs: https://testing-librar…
      4| import '@testing-library/jest-dom'
       | ^
      5| // NOTE: jest-dom adds handy assertions to Jest and is recommended, bu…
      6|
⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯[1/1]⎯
 Test Files  1 failed (1)
      Tests  no tests
```

Рядок `import '@testing-library/jest-dom'` розширює глобальний `expect`, як у Jest, а в нашому Vitest `expect`
глобальним не є. Коментар над цим рядком у README сам каже, що такі імпорти зазвичай налаштовують один раз для всіх
тестів, і посилається на сторінку `Setup`. Тест також кличе `test` і `expect` без імпорту. Тому ми запустили його з
прапорцем `--globals`, який робить функції Vitest глобальними лише для цього запуску:

```text
$ npx vitest run src/lab/f3-d12/docs/__tests__/hidden-message.test.jsx --globals --reporter=verbose --disable-console-intercept
 ✓ src/lab/f3-d12/docs/__tests__/hidden-message.test.jsx > shows the children when the checkbox is checked
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Наш запуск дав зелений тест. Що показує приклад:

- Перший рядок перевірки, `expect(screen.queryByText(testMessage)).toBeNull()`, перевіряє, що тексту немає, саме через
  `queryBy`. Коментар поруч пояснює різницю: `query*` повертає `null`, а `get*` кидає помилку, як у таблиці другої
  частини лекції.
- Прапорець тест знаходить через `getByLabelText(/show/i)`, тобто за підписом. Регулярний вираз з `i` знаходить «Show
  Message» незалежно від регістру. Коментар каже, що так тест переживе дрібні правки тексту.
- Клацає тест через `fireEvent.click`, а не через user-event. README лишає найменший приклад без другої бібліотеки.
  Розділ `user-event: Introduction`, який розбирається нижче, радить для дій людини саме user-event.
- `toBeInTheDocument()` приходить з jest-dom. Коментар каже, що без jest-dom можна було б перевірити `toBeDefined()`.

**Навіщо це вам.** Це найменший тест за поведінкою: показати, перевірити початковий стан, зробити дію людини,
перевірити, що змінилося на екрані. Тести практики будуються так само.

## Testing Library: `About Queries`

**Де читати:** [testing-library.com/docs/queries/about](https://testing-library.com/docs/queries/about).

**Що це за текст.** Головна сторінка про запити: які вони бувають, у якому порядку їх брати, як вони порівнюють текст.

**Якщо часу мало,** прочитайте `Types of Queries` і `Priority`.

Розділ `Types of Queries` ділить запити на ті, що шукають один елемент, і ті, що шукають кілька. Для одного елемента є
`getBy...`, `queryBy...` і `findBy...`, для кількох `getAllBy...`, `queryAllBy...` і `findAllBy...`. Таблиця `Summary
Table` у кінці розділу показує для кожного виду, що буває при нулі, одному і кількох збігах і чи чекає запит. Таблиця
в лекції у розділі «`getBy`, `queryBy` і `findBy`» переказує саме її. `findBy...` чекає за замовчуванням 1000 мс; у
старих знімках документації стоїть 4500 мс, тож читайте знімок `current`.

Розділ `Priority` починається з посилання на `Guiding Principles`: тест має бути схожим на те, як людина користується
компонентом. Далі він ділить запити на три групи: доступні всім, семантичні й ідентифікатори для тестів. Лекція
переказує цей порядок у розділі «У якому порядку шукати». Варто прочитати своїми очима два речення. Про `getByRole`:
мало що не можна знайти за роллю, а якщо не можна, можливо, інтерфейс недоступний. Про `getByTestId`: людина цих
атрибутів не бачить і не чує, тож запит лише для випадків, коли за роллю чи текстом знайти неможливо.

Розділ `Using Queries` пояснює, що базові запити DOM Testing Library приймають першим аргументом блок, у якому шукати,
а React Testing Library дає їх уже прив'язаними, і радить об'єкт `screen`, який шукає по всьому `document.body`.
Розділ `TextMatch` пояснює, що текст можна задати рядком, регулярним виразом або функцією, а його підрозділ
`Precision` каже, що рядок за замовчуванням порівнюється цілим і з урахуванням регістру. Наш запуск у лекції це
підтвердив: `getByRole("button", { name: "Видати" })` не знайшов кнопки з назвою «Видати книжку читачеві».

**Навіщо це вам.** Порядок із `Priority` — це перевірка вашого тесту на кожному рядку: якщо ви тягнетеся до
`getByTestId`, спершу подивіться, чи є в елемента роль і назва.

## Testing Library: `ByRole`

**Де читати:** [testing-library.com/docs/queries/byrole](https://testing-library.com/docs/queries/byrole).

**Що це за текст.** Довідка про головний запит: параметри, як рахується назва, як прискорити.

**Якщо часу мало,** прочитайте `API` і опції `name`, `hidden` та `description`.

Розділ `API` починається з повного переліку параметрів: `name`, `description`, `hidden`, а ще стани на кшталт
`checked`, `pressed`, `expanded` і `level` для заголовків. Ролі за замовчуванням враховуються: `<button>` має роль
`button` без атрибута `role`. Далі сторінка застерігає не ставити `role` чи `aria-*`, які повторюють те, що елемент і
так має, і не ставити таких, що суперечать елементу: кнопка не може мати роль заголовка.

Другий абзац `API` важливий для лекції. Ролі порівнюються буквально: запит `checkbox` не знайде перемикача з роллю
`switch`, хоча той у специфікації походить від прапорця. Доступна назва в простих випадках дорівнює підпису поля,
тексту кнопки або значенню `aria-label`. Сторінка радить замість `getByText('The name')` писати `getByRole(роль, {
name: 'The name' })`, бо так перевіряється ще й роль.

Опція `hidden` пояснює, чому `getByRole` не знаходить схованих елементів: за замовчуванням він пропускає те, що
виключено з дерева доступності, наприклад вміст блоку з `aria-hidden="true"`. Приклад на сторінці показує діалог
поверх сторінки: кнопку під діалогом запит не бачить, як не бачить її екранний читач. Опція `description` шукає за
описом, тобто за текстом, прив'язаним через `aria-describedby`.

Розділ `Performance` чесно каже, що `getByRole` найповільніший запит, бо рахує видимість і назви. На великих сторінках
радять `hidden: true` або простіші запити, свідомо віддаючи частину впевненості.

**Навіщо це вам.** Тести практики шукають поле й кнопку саме так, і помилку теж: `getByRole("alert")`.

## Testing Library: `user-event: Introduction`

**Де читати:** [testing-library.com/docs/user-event/intro](https://testing-library.com/docs/user-event/intro).

**Що це за текст.** Перша сторінка бібліотеки user-event: чим вона відрізняється від `fireEvent` і як нею
користуватися.

**Якщо часу мало,** прочитайте `Differences from fireEvent` і `Writing tests with userEvent`.

Вступ каже, що user-event імітує дії людини, надсилаючи ті події, які надіслав би браузер, і що ця документація для
версії 14. У вашому `spa` стоїть 14.6.8.

Розділ `Differences from fireEvent` — головний на сторінці. `fireEvent` надсилає події, а user-event імітує цілі дії,
які можуть дати кілька подій і по дорозі перевірити, чи дія можлива. Приклад із розділу: коли людина набирає текст,
поле отримує фокус, потім ідуть події клавіатури й введення, і значення змінюється по символу. user-event ще
перевіряє, чи елемент видимий і чи з ним можна взаємодіяти: людина не клацне схованого елемента і не набере текст у
вимкненому полі. Дослід лекції з полем «Код читацького квитка» показав це на `maxLength`: `fireEvent.change` поставив
вісім цифр без жодного натискання клавіші, `user.type` набрав шість і натиснув вісім клавіш. Розділ закінчується
порадою брати `fireEvent` лише для тих дій, яких user-event ще не вміє.

Розділ `Writing tests with userEvent` радить викликати `userEvent.setup()` до рендеру, у самому тесті або у своїй
допоміжній функції, і не в `before`/`after` хуках. Приклад із допоміжною функцією `setup(jsx)`, що повертає `user`
разом із результатом `render`, — це те, що у практиці робить ваша `renderWatchForm`. Друга частина розділу каже, що
прямі виклики на кшталт `userEvent.click()` лишилися для переходу з версії 13 і простих тестів.

**Навіщо це вам.** Кожна дія в тестах практики йде через `user` з `userEvent.setup()`, і кожна з `await`.

## jest-dom: README

**Де читати:** [github.com/testing-library/jest-dom](https://github.com/testing-library/jest-dom). Той самий README
лежить у `node_modules/@testing-library/jest-dom/README.md`.

**Що це за текст.** Опис бібліотеки додаткових перевірок для `expect`, які розуміють елементи документа.

**Якщо часу мало,** прочитайте `Usage › With Vitest` і пройдіть очима список `Custom matchers`.

Розділ `With Vitest` каже, що у Vitest треба імпортувати `@testing-library/jest-dom/vitest` у файлі, який Vitest
запускає перед тестами, і вказати цей файл у налаштуванні `setupFiles`. У вашому `spa` це вже зроблено з фази 0: рядок
стоїть у `src/setupTests.ts`, а `vite.config.ts` вказує на цей файл. Тому приклад з README React Testing Library, який
імпортує просто `@testing-library/jest-dom`, у нас без `--globals` не запустився.

Список `Custom matchers` варто пройти цілим, щоб знати, що є. Для сьогоднішнього дня найважливіші `toBeInTheDocument`,
`toHaveTextContent`, `toHaveValue`, `toBeInvalid`, `toHaveAccessibleDescription` і `toHaveAccessibleName`. Розділ
`toBeInvalid` пояснює, що елемент недійсний, якщо має `aria-invalid` без значення чи зі значенням `"true"` або якщо
його `checkValidity()` повертає `false`. Розділ `toHaveTextContent` пояснює, що рядок порівнюється частково і з
урахуванням регістру, а для точного збігу потрібен регулярний вираз. Розділ `toHaveAccessibleErrorMessage` описує
новіший спосіб прив'язати помилку до поля через `aria-errormessage`; у формі практики помилка прив'язана через
`aria-describedby`, тому тест перевіряє її як опис.

**Навіщо це вам.** Перевірки jest-dom дають зрозумілі повідомлення: замість «expected false to be true» ви побачите,
який текст був в елементі.

## React: `act`

**Де читати:** [react.dev/reference/react/act](https://react.dev/reference/react/act).

**Що це за текст.** Довідкова сторінка про допоміжну функцію React для тестів.

**Якщо часу мало,** прочитайте вступ, `Usage` і `Troubleshooting`.

Вступ каже, що `act` застосовує відкладені оновлення React перед перевірками, і одразу радить React Testing Library,
бо в неї допоміжні функції вже загорнуто в `act`. Розділ `Reference` пояснює назву: вона походить від схеми
Arrange-Act-Assert. Там же сказано, що `act` радять викликати з `await` і асинхронною функцією, а синхронний варіант
колись приберуть.

Розділ `Usage` показує два приклади без Testing Library: рендер лічильника всередині `act` і клацання кнопки, теж
усередині `act`. Порівняйте їх із тестом форми з лекції: той самий сценарій займає кілька рядків, бо `render` і `user`
роблять `act` самі. Застереження в кінці розділу нагадує, що події працюють лише для елементів, доданих у документ.

Ми запустили обидва приклади дослівно. Компонент `Counter` стоїть на сторінці на початку розділу `Usage` без рядків
імпорту й експорту, тож у файл дописано перший рядок `import` і останній рядок `export default`. Обидва тести кличуть
`it` і `expect` без імпорту, як у Jest, тому ми, як і з прикладом README, запускали їх із прапорцем `--globals`,
кожен окремо. Функція `it` — інша назва тієї самої `test`.

Файл `spa/src/lab/f3-d12/docs/act/Counter.jsx`:

```jsx
import { useEffect, useState } from 'react'

function Counter() {
  const [count, setCount] = useState(0);
  const handleClick = () => {
    setCount(prev => prev + 1);
  }

  useEffect(() => {
    document.title = `You clicked ${count} times`;
  }, [count]);

  return (
    <div>
      <p>You clicked {count} times</p>
      <button onClick={handleClick}>
        Click me
      </button>
    </div>
  )
}

export default Counter
```

Файл `spa/src/lab/f3-d12/docs/act/render.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d12/docs/act/render.test.jsx --globals --reporter=verbose --disable-console-intercept`:

```jsx
import {act} from 'react';
import ReactDOMClient from 'react-dom/client';
import Counter from './Counter';

it('can render and update a counter', async () => {
  container = document.createElement('div');
  document.body.appendChild(container);

  // ✅ Render the component inside act().
  await act(() => {
    ReactDOMClient.createRoot(container).render(<Counter />);
  });

  const button = container.querySelector('button');
  const label = container.querySelector('p');
  expect(label.textContent).toBe('You clicked 0 times');
  expect(document.title).toBe('You clicked 0 times');
});
```

```text
$ npx vitest run src/lab/f3-d12/docs/act/render.test.jsx --globals --reporter=verbose --disable-console-intercept
 × src/lab/f3-d12/docs/act/render.test.jsx > can render and update a counter
   → container is not defined
⎯⎯⎯⎯⎯⎯⎯ Failed Tests 1 ⎯⎯⎯⎯⎯⎯⎯
 FAIL  src/lab/f3-d12/docs/act/render.test.jsx > can render and update a counter
ReferenceError: container is not defined
 ❯ src/lab/f3-d12/docs/act/render.test.jsx:6:3
      4|
      5| it('can render and update a counter', async () => {
      6|   container = document.createElement('div');
       |   ^
      7|   document.body.appendChild(container);
      8|
⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯[1/1]⎯
 Test Files  1 failed (1)
      Tests  1 failed (1)
```

Файл `spa/src/lab/f3-d12/docs/act/events.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d12/docs/act/events.test.jsx --globals --reporter=verbose --disable-console-intercept`:

```jsx
import {act} from 'react';
import ReactDOMClient from 'react-dom/client';
import Counter from './Counter';

it('can render and update a counter', async () => {
  const container = document.createElement('div');
  document.body.appendChild(container);

  await act(async () => {
    ReactDOMClient.createRoot(container).render(<Counter />);
  });

  const button = container.querySelector('button');
  const label = container.querySelector('p');

  // ✅ Dispatch the event inside act().
  await act(async () => {
    button.dispatchEvent(new MouseEvent('click', { bubbles: true }));
  });

  expect(label.textContent).toBe('You clicked 1 times');
  expect(document.title).toBe('You clicked 1 times');
});
```

```text
$ npx vitest run src/lab/f3-d12/docs/act/events.test.jsx --globals --reporter=verbose --disable-console-intercept
 ✓ src/lab/f3-d12/docs/act/events.test.jsx > can render and update a counter
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Перший приклад упав ще до `act` з помилкою `ReferenceError: container is not defined`. Рядок `container =
document.createElement('div')` присвоює значення змінній, яку ніде не оголошено словами `const` чи `let`. Файли
модулів JavaScript завжди працюють у суворому режимі, а в ньому присвоєння неоголошеній змінній кидає саме таку
помилку. У другому прикладі той самий рядок починається з `const`, і він працює, тож у першому, найпевніше, це слово
просто загубилося.

Другий приклад зелений. Після клацання всередині `act` і текст абзацу, і заголовок документа вже «You clicked 1
times». Заголовок змінює ефект `useEffect`, тож `act` дочекався і рендеру, і ефекту. Клацання тут не через
user-event: тест сам створює подію `new MouseEvent('click', { bubbles: true })` і надсилає її кнопці методом
`dispatchEvent`, а `bubbles: true` пускає подію вгору по предках, де React її й ловить. Попередження «The current
testing environment is not configured to support act(...)» з розділу `Troubleshooting` не з'явилося. Причина та, яку
пояснює лекція в розділі «Що робить `act`»: з прапорцем `--globals` у Vitest з'являється глобальний `beforeAll`, і
React Testing Library, яку імпортує наш `src/setupTests.ts`, через нього ставить `IS_REACT_ACT_ENVIRONMENT`.

Розділ `Troubleshooting` описує помилку «The current testing environment is not configured to support act(...)» і
лікує її рядком `global.IS_REACT_ACT_ENVIRONMENT=true` у файлі налаштувань тестів. Примітка внизу каже, що у
фреймворках на кшталт React Testing Library змінну вже поставлено. Лекція в розділі «Що робить `act`» показала, що в
нашому `spa` це не так: React Testing Library ставить змінну лише через глобальний `beforeAll`, а без `globals: true`
у Vitest його немає. Тому практика вмикає змінну сама, файлом `act-environment.ts`.

**Навіщо це вам.** Попередження про оновлення поза `act` ловить тести, які перевіряють екран раніше, ніж компонент
закінчив оновлюватися.

## Vitest: `Getting Started` і `Component Testing`

**Де читати:** [vitest.dev/guide/](https://vitest.dev/guide/) і
[vitest.dev/guide/browser/component-testing](https://vitest.dev/guide/browser/component-testing).

**Що це за текст.** Перша сторінка Vitest і посібник про тести компонентів.

**Якщо часу мало,** прочитайте `Writing Tests` на першій сторінці і `Why Component Testing?` та `Best Practices` на
другій.

Розділ `Writing Tests` сторінки `Getting Started` нагадує те, що ви робите з фази 0: функцію `test` і `expect`
імпортують з `vitest`, а файл тесту має в назві `.test.` або `.spec.`. Команда `vitest run` запускає тести один раз
без стеження за змінами файлів.

Сторінка `Component Testing` ставить тести компонентів між тестами функцій і наскрізними тестами і перелічує їхні
переваги, які лекція переказує в розділі «Три рівні тестів». Далі сторінка майже вся про Browser Mode, тобто про
запуск тестів у справжньому браузері замість jsdom. Розділ `Best Practices` радить саме його для надійних результатів,
а другим пунктом радить діяти як людина: шукати за роллю й підписом і не чіпати стан компонента напряму. Перший пункт
наш план свідомо не виконує: тести компонентів ідуть у jsdom, а справжній браузер прийде в дні «Наскрізні тести».
Другий пункт — рівно те, чого вчить день.

**Навіщо це вам.** Ви знаєте, де межа jsdom і чому для вигляду сторінки потрібен справжній браузер.

## React Testing Library: `Setup` і `API`

**Де читати:**
[testing-library.com/docs/react-testing-library/setup](https://testing-library.com/docs/react-testing-library/setup) і
[testing-library.com/docs/react-testing-library/api](https://testing-library.com/docs/react-testing-library/api).

**Що це за текст.** Як налаштувати бібліотеку в проєкті і повний перелік її функцій.

**Якщо часу мало,** прочитайте на `Setup` розділи `Custom Render` і `Auto Cleanup in Vitest`, а на `API` розділ
`render`.

Розділ `Custom Render` радить свою функцію `render`, яка обгортає компонент усіма провайдерами застосунку через
параметр `wrapper`, і файл `test-utils`, що реекспортує все з бібліотеки разом із цією функцією. Коли в застосунку є
кеш запитів, маршрутизатор і тема, така функція звільняє кожен тест від трьох обгорток. У практиці дня цю роль грає
`renderWatchForm`, а справжні провайдери з'являться в дні «Тести з мережею».

Розділ `Auto Cleanup in Vitest` пояснює рядок, який стоїть у вашому `src/setupTests.ts` з фази 0: бібліотека прибирає
сторінку після кожного тесту сама лише тоді, коли `afterEach` глобальний. Без `globals: true` треба викликати
`cleanup` у своєму `afterEach`, і саме це робить ваш файл.

Сторінка `API` перелічує, що повертає `render`: `container`, `baseElement`, `rerender`, `unmount`, `debug` і запити,
прив'язані до цього рендеру. Розділ `rerender` радить змінювати пропси так, як їх змінює людина, тобто через
батьківський компонент, і лише в крайньому разі через `rerender`. Це ще одна форма тієї самої поради: тестуйте
поведінку.

**Навіщо це вам.** Коли тест повторює ті самі обгортки, винесіть їх у свою функцію рендеру.

## Запитання для перевірки

**1. Чому приклад із README React Testing Library не запустився в нашому `spa` без `--globals`?**

<details><summary>Відповідь</summary>

Він імпортує `@testing-library/jest-dom`, який розширює глобальний `expect`, і кличе `test` та `expect` без імпорту. У
нашому Vitest ці функції не глобальні, тож упала вже перша інструкція файла: «expect is not defined».

</details>

**2. Що повертають `getByText`, `queryByText` і `findByText`, коли елемента немає, за таблицею `Types of Queries`?**

<details><summary>Відповідь</summary>

`getByText` кидає помилку, `queryByText` повертає `null`, `findByText` чекає до 1000 мс, а потім його обіцянка
відхиляється з помилкою.

</details>

**3. Чому, за сторінкою `ByRole`, запит `getByRole('checkbox')` не знайде елемента з `role="switch"`?**

<details><summary>Відповідь</summary>

Ролі порівнюються буквально, без урахування того, що в специфікації роль `switch` походить від `checkbox`.

</details>

**4. Що, за розділом `Differences from fireEvent`, user-event робить такого, чого не робить `fireEvent`?**

<details><summary>Відповідь</summary>

Імітує цілу дію людини з усіма подіями, які дав би браузер, і по дорозі перевіряє, чи дія можлива: чи елемент видимий
і чи з ним можна взаємодіяти.

</details>

**5. Коли елемент вважається недійсним для `toBeInvalid`?**

<details><summary>Відповідь</summary>

Коли має `aria-invalid` без значення чи зі значенням `"true"`, або коли його `checkValidity()` повертає `false`.

</details>

**6. Яку змінну, за розділом `Troubleshooting` сторінки `act`, треба поставити в середовищі тестів і чому в нашому
`spa` її не поставила Testing Library?**

<details><summary>Відповідь</summary>

`IS_REACT_ACT_ENVIRONMENT=true`. React Testing Library ставить її в глобальному `beforeAll`, а без `globals: true` у
Vitest такого глобального хука немає.

</details>

**7. Чому перший приклад зі сторінки `act` упав з `ReferenceError`, а другий пройшов?**

<details><summary>Відповідь</summary>

У першому змінну `container` не оголошено словом `const`, а модулі JavaScript працюють у суворому режимі, де
присвоєння неоголошеній змінній кидає помилку. У другому стоїть `const container = ...`.

</details>
