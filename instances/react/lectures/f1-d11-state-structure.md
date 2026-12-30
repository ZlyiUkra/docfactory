# Лекція. Фаза 1, день 11. Структура стану

Попередня лекція прибрала зі стану неможливі поєднання. Ця лекція прибирає інше: значення, які можна обчислити, другий
запис того, що в стані вже є, і зайву вкладеність. Через такий стан у консолі немає жодної помилки, а екран час від
часу показує застарілі дані, тому причину важко знайти. Скільки займає кожна частина, сказано в розділі «Як читати цю
лекцію».

Приклади з React запущено на версії 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node. Вивід під
прикладами справжній. Типи перевірено компілятором `tsc` версії 6.0, а лінт перевірено ESLint із набором правил
`react-hooks`, який використовує ваш проєкт. 30 грудня 2026 року ми запустили ті самі файли ще й у справжньому
браузері, у Chrome 159 зі звичайним вікном, і вивід був той самий, крім часу в мілісекундах.

Застереження про версію компілятора: у перших лекціях про TypeScript команда `tsc` мала версію 7, а в проєкті `spa`
вона має версію 6.0. Це вимушене обмеження через ESLint. ESLint читає файли TypeScript через пакет
`typescript-eslint`, а цей пакет у версії 8.72 працює лише з TypeScript, нижчим за 6.1. Тому версію TypeScript у `spa`
закріплено на 6.0. Коли `typescript-eslint` запрацює з TypeScript 7, обмеження можна буде зняти.

Приклади цієї лекції можна запустити самому. Створіть для них теку `spa/src/lab/f1-d11/`: кожен приклад є окремим
файлом у ній. Файл, ім'я якого закінчується на `.test.tsx` чи `.test.ts`, Vitest запускає як тест, а над ним стоїть
команда, яка запускає його з теки `spa`. Прапорець `--disable-console-intercept` у кінці команди просить Vitest
друкувати кожен `console.log` одразу, без службового заголовка над ним. У блоках виводу стоять лише рядки, які
надрукував сам код, а підсумок Vitest ми не показуємо.

Частина прикладів навмисно містить помилки, і `tsc` та лінтер знайдуть їх, коли перевірятимуть увесь `spa/src`. Тому
перед практикою кожної частини дня видаляйте теку `spa/src/lab/f1-d11/`. У наступній частині створіть її знову:
приклади однієї частини не потребують файлів іншої. Практика дня лежить в іншій теці, `spa/src/lessons/f1-d11/`, і від
цього не постраждає.

**Після лекції ви зможете пояснити:**

- чому екран показує застарілі дані, хоча компонент викликано знову;
- за якими правилами вирішують, що зберігати в стані, а що обчислювати;
- чому повторне обчислення зазвичай дешевше за синхронізацію двох змінних;
- чому пропс не можна покласти в `useState`, щоб стежити за ним, і коли `useState(initialValue)` все ж правильний;
- як зберігати обраний елемент списку, щоб він не відстав від самого списку, і які пастки тут є;
- чому зміна на дні вкладених даних потребує копії кожного рівня, а в плоскій таблиці вистачає двох копій;
- чому мала кількість `useState` ще не означає, що стан побудовано добре.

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
| 1 | Перші правила й обчислене значення | телефонна книга, яка розходиться сама з собою; п'ять правил і одна мета; об'єднувати те, що змінюється разом; уникати суперечностей; не зберігати те, що можна обчислити; скільки коштує обчислення; чому не ефект | 30 хвилин | знайти в стані значення, яке можна обчислити, і перенести його обчислення в тіло компонента |
| 2 | Пропс, `id` і плоска таблиця | чому пропс не кладуть у стан і коли `useState(initialValue)` правильний; `defaultValue` як ще одна копія; як зберігати обраний елемент; п'ять тонкощів такого запису; дерево проти плоскої таблиці; що треба знати про плоску таблицю | 40 хвилин | зберігати обраний елемент так, щоб він не відстав від списку, оновлювати чернетку з пропса через `key` і вибрати між деревом і плоскою таблицею |
| 3 | Рецепт і підсумок | рецепт, у якому опис даних вирішує наперед; як рецепт рахує `useState`; хто яку помилку ловить; типові хибні уявлення; запитання за всю лекцію | 10 хвилин | спроєктувати стан нового екрана за рецептом і перевірити, що кожен факт лежить в одному місці |

**Разом на всю лекцію:** 80 хвилин.

## Частина 1 з 3. Перші правила й обчислене значення

Ця частина починає з телефонної книги: після двох видалень у ній лишилася одна людина, а екран каже, що контактів три.
Ви побачите, що причина в другому записі того самого факту, і пройдете перші три правила структури стану. Два інші
правила чекають у частині 2.

## Телефонна книга, яка розходиться сама з собою

Ви пишете телефонну книгу. У ній є список контактів і лічильник над списком. Ви додаєте окремий стан для кожної речі,
яку показує екран:

Частина файла `spa/src/lab/f1-d11/phonebook.test.tsx`, окремо не запускається:

```tsx
type Contact = { id: number; name: string }
const START: Contact[] = [{ id: 1, name: 'Ірина' }, { id: 2, name: 'Богдан' }, { id: 3, name: 'Марта' }]

function Phonebook() {
  const [contacts, setContacts] = useState(START)
  const [count, setCount] = useState(START.length)

  function remove(id: number) {
    setContacts(contacts.filter((c) => c.id !== id))
  }
  function add() {
    setContacts([...contacts, { id: 4, name: 'Назар' }])
    setCount(count + 1)
  }
  return (
    <>
      <p>Контактів: {count}</p>
      <ul>
        {contacts.map((c) => (
          <li key={c.id}>
            <span>{c.name}</span>
            <button onClick={() => remove(c.id)}>Видалити {c.id}</button>
          </li>
        ))}
      </ul>
      <button onClick={add}>Додати</button>
    </>
  )
}
```

Вимоги лекції «Об'єкти й масиви в стані» тут виконано: жодної мутації, усі масиви нові. Тест видаляє двох людей і після
кожної дії друкує імена зі списку й абзац із кількістю. Компонент `Phonebook` і цей тест лежать в одному файлі. Ось
увесь файл: імпорти вгорі, під ними компонент, функція `report`, яка друкує один рядок про екран, і сам тест:

Файл `spa/src/lab/f1-d11/phonebook.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/phonebook.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Цей коментар просить Vitest створити імітацію браузера, бо без документа компонент показати ніде.
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

type Contact = { id: number; name: string }
const START: Contact[] = [{ id: 1, name: 'Ірина' }, { id: 2, name: 'Богдан' }, { id: 3, name: 'Марта' }]

function Phonebook() {
  const [contacts, setContacts] = useState(START)
  const [count, setCount] = useState(START.length)

  function remove(id: number) {
    setContacts(contacts.filter((c) => c.id !== id))
  }
  function add() {
    setContacts([...contacts, { id: 4, name: 'Назар' }])
    setCount(count + 1)
  }
  return (
    <>
      <p>Контактів: {count}</p>
      <ul>
        {contacts.map((c) => (
          <li key={c.id}>
            <span>{c.name}</span>
            <button onClick={() => remove(c.id)}>Видалити {c.id}</button>
          </li>
        ))}
      </ul>
      <button onClick={add}>Додати</button>
    </>
  )
}

function report(action: string) {
  // Збираємо імена з рядків списку, а потім читаємо абзац із кількістю так, як його бачить людина.
  const names = screen.getAllByRole('listitem').map((li) => li.querySelector('span')!.textContent).join(', ')
  const count = screen.getByText(/^Контактів/).textContent
  console.log(action.padEnd(18), names.padEnd(22), '|', count)
}

test('телефонна книга', async () => {
  const user = userEvent.setup() // цей об'єкт клацає й набирає текст так, як це робить людина
  render(<Phonebook />)
  report('спочатку')
  await user.click(screen.getByText('Видалити 2'))
  report('видалили Богдана')
  await user.click(screen.getByText('Видалити 1'))
  report('видалили Ірину')
})
```

Ось що надрукував цей тест:

```text
спочатку           Ірина, Богдан, Марта   | Контактів: 3
видалили Богдана   Ірина, Марта           | Контактів: 3
видалили Ірину     Марта                  | Контактів: 3
```

В останньому рядку в книзі лишилася одна людина, а екран каже, що контактів три. Помилки в консолі немає, типи
правильні, і компонент викликався після кожної дії.

Причина в тому, що той самий факт записано двічі: кількість людей є і в `contacts`, бо це довжина списку, і в `count`.
React нічого не знає про зв'язок між цими змінними. Для нього це два окремі значення, тому ви мусите оновлювати їх
разом у кожному обробнику. Функцію `add` написано правильно, а у функції `remove` забуто `setCount`.

Можна дописати цей виклик, але це лікує лише сьогоднішню помилку. Кожен новий обробник знову мусить пам'ятати про
обидва записи. Глава `Choosing the State Structure` пропонує інше рішення: взагалі не тримати другого запису.

## П'ять правил і одна мета

Глава формулює мету так: стан має бути легко оновлювати, не роблячи помилок. Для цього вона дає п'ять принципів.

| Правило | Запитання до коду | Що ламається без нього |
|---------|-------------------|------------------------|
| об'єднувати пов'язане | чи ці змінні завжди змінюються разом? | одну оновили, другу забули |
| уникати суперечностей | чи можуть ці змінні сказати різне? | екран показує стан, якого не буває |
| уникати зайвого | чи можна це обчислити під час рендеру? | обчислене значення застаріває |
| уникати дублювання | чи не лежить той самий об'єкт у двох місцях? | про це питає загадка в теорії цієї частини, а відповідь стоїть у частині 2 |
| уникати глибокої вкладеності | чи треба копіювати багато рівнів заради однієї зміни? | код оновлення довгий і легко помилитися |

Глава порівнює ці правила з нормалізацією баз даних. Так називають спосіб проєктувати таблиці бази, за якого кожен
факт лежить в одному місці, а все інше посилається на нього за ключем. Ця аналогія лишається корисною до кінця лекції:
стан є маленькою базою даних, а тіло компонента є запитом, який будує з неї екран.

Пройдімо ці правила по черзі: перші три в цій частині, останні два в частині 2.

## Об'єднувати те, що змінюється разом

Товар коштує 4100 гривень, а кнопка перераховує ціну в євро. Поміркуйте про два записи. Суму й валюту можна тримати
окремо або разом:

Частина файла `spa/src/lab/f1-d11/merge-state.test.tsx`, окремо не запускається:

```tsx
function Two() {
  const [amount, setAmount] = useState(4100)
  const [currency, setCurrency] = useState('грн')
  function toEuro() {
    setCurrency('євро')
  }
  return <button onClick={toEuro}>Два стани: {amount} {currency}</button>
}
function One() {
  const [price, setPrice] = useState({ amount: 4100, currency: 'грн' })
  function toEuro() {
    setPrice({ amount: price.amount / 41, currency: 'євро' })
  }
  return <button onClick={toEuro}>Один стан: {price.amount} {price.currency}</button>
}
```

Ось увесь файл. Тест клацає обидві кнопки й друкує написи на них:

Файл `spa/src/lab/f1-d11/merge-state.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/merge-state.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

function Two() {
  const [amount, setAmount] = useState(4100)
  const [currency, setCurrency] = useState('грн')
  function toEuro() {
    setCurrency('євро')
  }
  return <button onClick={toEuro}>Два стани: {amount} {currency}</button>
}
function One() {
  const [price, setPrice] = useState({ amount: 4100, currency: 'грн' })
  function toEuro() {
    setPrice({ amount: price.amount / 41, currency: 'євро' })
  }
  return <button onClick={toEuro}>Один стан: {price.amount} {price.currency}</button>
}

test('один стан проти двох', async () => {
  const user = userEvent.setup()
  render(<><Two /><One /></>)
  await user.click(screen.getByText(/Два стани/))
  await user.click(screen.getByText(/Один стан/))
  console.log(screen.getByText(/Два стани/).textContent, '|', screen.getByText(/Один стан/).textContent)
})
```

```text
Два стани: 4100 євро | Один стан: 100 євро
```

В обробнику `Two` забуто `setAmount`, і вийшло 4100 євро. У `One` таку помилку зробити важче, бо `setPrice` вимагає
весь об'єкт. Сума й валюта мають сенс лише разом, адже число 4100 без валюти нічого не означає.

Є й зворотний бік. Функція `set` замінює значення цілком, про що вже казала лекція «Події й стан». Якщо передати лише
частину об'єкта, друге поле зникне. TypeScript тут допомагає. Запишемо такий файл і запустимо з теки `spa`
компілятор командою `npx tsc --noEmit -p tsconfig.app.json --pretty false`:

Файл `spa/src/lab/f1-d11/partial.tsx`:

```tsx
import { useState } from 'react'
export function Partial() {
  const [price, setPrice] = useState({ amount: 4100, currency: 'грн' })
  return <button onClick={() => setPrice({ amount: 100 })}>{price.amount}</button>
}
```

Компілятор друкує дві помилки. Перша стосується попереднього файла, `merge-state.test.tsx`:
`'setAmount' is declared but its value is never read`. Це справді так, бо `setAmount` ми там забули навмисно. Друга
помилка стосується нового файла. Вона стоїть у рядку 4 на символі 42, тобто в аргументі `setPrice`, і називає поле,
якого бракує:

```text
src/lab/f1-d11/partial.tsx(4,42): error TS2345: Argument of type '{ amount: number; }' is not assignable to parameter of type 'SetStateAction<{ amount: number; currency: string; }>'.
  Property 'currency' is missing in type '{ amount: number; }' but required in type '{ amount: number; currency: string; }'.
```

Щоб змінити одне поле, копіюють решту: `setPrice({ ...price, amount: 100 })`.

**Коли не об'єднувати.** Це правило стосується змінних, які змінюються разом. Ім'я й прізвище у формі людина набирає
окремо, тому лекція «Події й стан» радила для них окремі `useState`. Об'єднання тут дало б лише більше коду в кожному
обробнику. Є ще один випадок, де об'єкт зручний: коли кількість полів заздалегідь невідома, наприклад людина сама
додає поля у форму.

## Уникати суперечностей

Це правило вам знайоме з лекції «Стан як набір станів екрана». Глава показує його на двох прапорцях `isSending` і
`isSent`, які можуть обидва дорівнювати `true`, і замінює їх одним `status`. Глава додає корисне зауваження: якщо вам
зручно мати прапорець для читабельності, напишіть звичайну константу:

Уривок, окремо не запускається:

```tsx
const isSending = status === 'sending'
```

Така константа не є станом, тому розійтися зі `status` вона не може. Це вже підводить до наступного правила.

## Не зберігати те, що можна обчислити

Кошик книгарні показує суму й кількість книжок. Сума залежить від ціни й кількості кожної книжки. Порівняємо три
варіанти. У першому сума лежить в окремому стані, у другому її обчислюють, а третій об'єднує список і суму в один
об'єкт, бо хтось вирішив, що тоді `useState` буде менше:

Частина файла `spa/src/lab/f1-d11/cart.test.tsx`, окремо не запускається:

```tsx
function Stored() {
  const [books, setBooks] = useState(BOOKS)
  const [total, setTotal] = useState(1200)
  function inc(id: number) {
    const next = books.map((b) => (b.id === id ? { ...b, qty: b.qty + 1 } : b))
    setBooks(next)
    setTotal(next.reduce((sum, b) => sum + b.price * b.qty, 0))
  }
  function remove(id: number) {
    setBooks(books.filter((b) => b.id !== id))
  }
  return <Cart name="у стані" books={books} total={total} inc={inc} remove={remove} />
}
function Computed() {
  const [books, setBooks] = useState(BOOKS)
  const total = books.reduce((sum, b) => sum + b.price * b.qty, 0)
  function inc(id: number) {
    setBooks(books.map((b) => (b.id === id ? { ...b, qty: b.qty + 1 } : b)))
  }
  function remove(id: number) {
    setBooks(books.filter((b) => b.id !== id))
  }
  return <Cart name="обчислена" books={books} total={total} inc={inc} remove={remove} />
}
function OneObject() {
  const [cart, setCart] = useState({ books: BOOKS, total: 1200 })
  function inc(id: number) {
    const books = cart.books.map((b) => (b.id === id ? { ...b, qty: b.qty + 1 } : b))
    setCart({ books, total: books.reduce((sum, b) => sum + b.price * b.qty, 0) })
  }
  function remove(id: number) {
    setCart({ ...cart, books: cart.books.filter((b) => b.id !== id) })
  }
  return <Cart name="один об'єкт" books={cart.books} total={cart.total} inc={inc} remove={remove} />
}
```

Компонент `Cart` лише показує суму й дві кнопки. Спочатку в кошику книжка за 300 гривень в одному примірнику й книжка
за 450 гривень у двох примірниках. Ось увесь файл: тип книжки й початковий кошик, компонент `Cart`, три варіанти й
тест. Для кожного варіанта тест додає ще одну першу книжку, а потім прибирає другу:

Файл `spa/src/lab/f1-d11/cart.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/cart.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

type Book = { id: number; price: number; qty: number }
const BOOKS: Book[] = [{ id: 1, price: 300, qty: 1 }, { id: 2, price: 450, qty: 2 }] // разом 1200 гривень

type CartProps = { name: string; books: Book[]; total: number; inc: (id: number) => void; remove: (id: number) => void }
function Cart({ name, books, total, inc, remove }: CartProps) {
  return (
    <>
      <p>{name}: сума {total}, книжок {books.length}</p>
      <button onClick={() => inc(1)}>{name}: додати першу</button>
      <button onClick={() => remove(2)}>{name}: прибрати другу</button>
    </>
  )
}

function Stored() {
  const [books, setBooks] = useState(BOOKS)
  const [total, setTotal] = useState(1200)
  function inc(id: number) {
    const next = books.map((b) => (b.id === id ? { ...b, qty: b.qty + 1 } : b))
    setBooks(next)
    setTotal(next.reduce((sum, b) => sum + b.price * b.qty, 0))
  }
  function remove(id: number) {
    setBooks(books.filter((b) => b.id !== id))
  }
  return <Cart name="у стані" books={books} total={total} inc={inc} remove={remove} />
}
function Computed() {
  const [books, setBooks] = useState(BOOKS)
  const total = books.reduce((sum, b) => sum + b.price * b.qty, 0)
  function inc(id: number) {
    setBooks(books.map((b) => (b.id === id ? { ...b, qty: b.qty + 1 } : b)))
  }
  function remove(id: number) {
    setBooks(books.filter((b) => b.id !== id))
  }
  return <Cart name="обчислена" books={books} total={total} inc={inc} remove={remove} />
}
function OneObject() {
  const [cart, setCart] = useState({ books: BOOKS, total: 1200 })
  function inc(id: number) {
    const books = cart.books.map((b) => (b.id === id ? { ...b, qty: b.qty + 1 } : b))
    setCart({ books, total: books.reduce((sum, b) => sum + b.price * b.qty, 0) })
  }
  function remove(id: number) {
    setCart({ ...cart, books: cart.books.filter((b) => b.id !== id) })
  }
  return <Cart name="один об'єкт" books={cart.books} total={cart.total} inc={inc} remove={remove} />
}

test('сума в стані й обчислена', async () => {
  const user = userEvent.setup()
  render(<><Stored /><Computed /><OneObject /></>)
  for (const name of ['у стані', 'обчислена', "один об'єкт"]) {
    await user.click(screen.getByText(`${name}: додати першу`))
    console.log(screen.getByText(new RegExp(`^${name}: сума`)).textContent)
    await user.click(screen.getByText(`${name}: прибрати другу`))
    console.log(screen.getByText(new RegExp(`^${name}: сума`)).textContent)
  }
})
```

```text
у стані: сума 1500, книжок 2
у стані: сума 1500, книжок 1
обчислена: сума 1500, книжок 2
обчислена: сума 600, книжок 1
один об'єкт: сума 1500, книжок 2
один об'єкт: сума 1500, книжок 1
```

Правильна сума в кінці дорівнює 600, бо в кошику лишилося дві книжки за 300 гривень. Її показує лише другий варіант.
Число після слова «книжок» є довжиною масиву, тобто рахує назви, а не примірники.

Подивимося, що саме робить другий варіант. Рядок із `reduce` стоїть у тілі компонента. Кожен рендер спершу читає
`books` зі стану, а потім рахує суму з цього масиву. Обробникам про суму знати нічого не треба. Сума не може
застаріти, бо вона існує лише протягом одного рендеру.

Третій варіант дуже показовий. У ньому один `useState`, тобто на вигляд стану менше, але помилка та сама. Правило
стосується не кількості викликів `useState`, а кількості незалежних фактів у стані. Сума лишається другим записом того
самого факту, де б вона не лежала.

### Перевірка трьома запитаннями

Лекція «Стан як набір станів екрана» навела три запитання з глави `Thinking in React`. Застосуйте їх до телефонної
книги:

| Дані на екрані | Незмінні? | Пропс? | Можна обчислити? | Рішення |
|----------------|-----------|--------|------------------|---------|
| список контактів | ні | ні | ні | стан |
| кількість контактів | ні | ні | так, довжина списку | обчислити |

Виходить один стан замість двох. У частині 2 книга вмітиме ще й обирати контакта, і ви поставите ті самі запитання про
нього.

### Чи не дорого обчислювати щоразу

Це перше заперечення, яке виникає: кожен рендер заново обходить список. Виміряємо час `reduce` на масиві різного
розміру. Тест запускає обчислення двадцять разів і друкує медіану, тобто значення посередині впорядкованого ряду:

Файл `spa/src/lab/f1-d11/reduce-time.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/reduce-time.test.ts --disable-console-intercept`:

```ts
import { test } from 'vitest'

test('скільки коштує reduce', () => {
  for (const size of [1000, 10000, 100000]) {
    const books = Array.from({ length: size }, (_, i) => ({ id: i, price: i % 500, qty: 1 + (i % 3) }))
    const times: number[] = []
    for (let run = 0; run < 20; run++) {
      const startedAt = performance.now()
      books.reduce((sum, b) => sum + b.price * b.qty, 0)
      times.push(performance.now() - startedAt)
    }
    times.sort((a, b) => a - b) // після сортування значення посередині стоїть на місці з номером 10
    console.log(`${size} елементів: ${times[10].toFixed(3)} мс`)
  }
})
```

```text
1000 елементів: 0.011 мс
10000 елементів: 0.096 мс
100000 елементів: 1.250 мс
```

Числа отримано на одній машині в Node, і кожен запуск дає трохи інші значення. У Chrome на тій самій машині сто тисяч
елементів зайняли від 1,1 до 1,3 мілісекунди. Порядок величин зрозумілий: тисяча елементів займає близько сотої частки
мілісекунди, а сто тисяч трохи більше за одну мілісекунду. Сторінка `You Might Not Need an Effect` радить виміряти час
і думати про кешування, якщо обчислення займає приблизно одну мілісекунду або більше. Для списку контактів цього
порога не досягти. Кешування робить хук `useMemo`, і про нього розповість тема фази 2 про мемоізацію. Сьогодні правило
просте: обчислюйте в тілі компонента, а кешуйте лише тоді, коли ви виміряли час і вимір показав проблему.

### Чому не ефект

Є спокуса «синхронізувати» значення ефектом. Лекція «Чистота й дерево» коротко пояснила, що **ефект** є функцією, яку
React запускає вже після того, як оновив екран. Докладно ефекти вивчають теми «Синхронізація ефектами» й «Коли ефект
не потрібен», але ця пастка трапляється раніше, тому подивимося на неї зараз. Два компоненти двома способами дістають
назву міста великими літерами. На екран вони її не виводять, щоб приклад був коротшим, а лише записують у масив `log`:

Частина файла `spa/src/lab/f1-d11/effect-copy.test.tsx`, окремо не запускається:

```tsx
import { useEffect, useState } from 'react'
const log: string[] = [] // сюди кожен виклик компонента записує те, що побачив
function WithEffect() {
  const [city, setCity] = useState('')
  const [label, setLabel] = useState('')
  useEffect(() => {
    setLabel(city.toUpperCase())
  }, [city])
  log.push(`з ефектом: city=${city} label=${label}`)
  return <input aria-label="Місто" value={city} onChange={(e) => setCity(e.target.value)} />
}
function Direct() {
  const [city, setCity] = useState('')
  const label = city.toUpperCase()
  log.push(`без ефекту: city=${city} label=${label}`)
  return <input aria-label="Місто" value={city} onChange={(e) => setCity(e.target.value)} />
}
```

Ось увесь файл. Тест показує кожен компонент окремо, набирає одну літеру й друкує записи, які з'явилися після цього:

Файл `spa/src/lab/f1-d11/effect-copy.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/effect-copy.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useEffect, useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

const log: string[] = [] // сюди кожен виклик компонента записує те, що побачив
function WithEffect() {
  const [city, setCity] = useState('')
  const [label, setLabel] = useState('')
  useEffect(() => {
    setLabel(city.toUpperCase())
  }, [city])
  log.push(`з ефектом: city=${city} label=${label}`)
  return <input aria-label="Місто" value={city} onChange={(e) => setCity(e.target.value)} />
}
function Direct() {
  const [city, setCity] = useState('')
  const label = city.toUpperCase()
  log.push(`без ефекту: city=${city} label=${label}`)
  return <input aria-label="Місто" value={city} onChange={(e) => setCity(e.target.value)} />
}

test('ефект проти обчислення', async () => {
  const user = userEvent.setup()
  for (const Shown of [WithEffect, Direct]) {
    const { unmount } = render(<Shown />)
    log.length = 0 // стираємо запис першого показу, бо нас цікавить лише те, що стається після літери
    await user.type(screen.getByLabelText('Місто'), 'Р')
    for (const line of log) console.log(line)
    unmount() // прибираємо компонент, щоб у документі не було двох однакових полів
  }
})
```

```text
з ефектом: city=Р label=
з ефектом: city=Р label=Р
без ефекту: city=Р label=Р
```

З ефектом компонент викликано двічі. Перший виклик бачить нове місто й стару назву, і React записує цей результат у
документ. Якби компонент показував назву, стара назва могла б на мить з'явитися на екрані. Лише потім спрацьовує
ефект, викликає `set`, і настає другий рендер. Без ефекту все робить один виклик, а дані в ньому узгоджені. Сторінка
`You Might Not Need an Effect` каже те саме: обчислення під час рендеру швидше, простіше й не дає змінним розійтися.

Цю помилку помічає лінт вашого проєкту. Ось той самий компонент `WithEffect` в окремому файлі, де перед функцією
стоїть слово `export`:

Файл `spa/src/lab/f1-d11/with-effect.tsx`:

```tsx
import { useEffect, useState } from 'react'
const log: string[] = [] // сюди кожен виклик компонента записує те, що побачив
export function WithEffect() {
  const [city, setCity] = useState('')
  const [label, setLabel] = useState('')
  useEffect(() => {
    setLabel(city.toUpperCase())
  }, [city])
  log.push(`з ефектом: city=${city} label=${label}`)
  return <input aria-label="Місто" value={city} onChange={(e) => setCity(e.target.value)} />
}
```

Команда `npx eslint src/lab/f1-d11/with-effect.tsx`, запущена з теки `spa`, друкує довге повідомлення правила
`react-hooks/set-state-in-effect` з пакета `eslint-plugin-react-hooks`. Ось його перші рядки: спершу шлях до файла, а
під ним запис `7:5`, який означає рядок 7 і символ 5, тобто виклик `setLabel`. ESLint друкує повний шлях, від кореня
диска, а тут його скорочено:

```text
src/lab/f1-d11/with-effect.tsx
  7:5  error  Error: Calling setState synchronously within an effect can trigger cascading renders
```

Якщо ви бачите таке повідомлення на обчисленому значенні, приберіть ефект і другий стан, а значення обчисліть у тілі
компонента.

## Що винести з частини 1

- Той самий факт, записаний у стані двічі, розходиться, бо React не знає про зв'язок між змінними.
- Мета структури стану: стан має бути легко оновлювати, не роблячи помилок. Для цього є п'ять правил.
- Змінні, що завжди змінюються разом, об'єднують в один об'єкт, а `set` для нього отримує весь об'єкт.
- Прапорець для читабельності пишуть константою, обчисленою зі `status`, а не станом.
- Значення, яке можна обчислити з наявного стану чи пропсів, обчислюють у тілі компонента. Тисяча елементів займає
  соту частку мілісекунди.
- Ефект, який копіює обчислене значення в стан, дає зайвий рендер із застарілими даними, і лінт його помічає.

## Зупинка після частини 1: перевірте себе

**1. Чому книга показує «Контактів: 3», коли лишилася одна людина?**

<details><summary>Відповідь</summary>

Кількість лежить і в `contacts`, і в окремому `count`, а обробник `remove` оновив лише список. Кількість треба
обчислювати як `contacts.length`.

</details>

**2. Кошик тримає список і суму в одному об'єкті стану. Чи прибрало це помилку з застарілою сумою?**

<details><summary>Відповідь</summary>

Ні. `useState` став один, але сума лишається другим записом того самого факту. Правило стосується кількості незалежних
фактів, а не викликів `useState`.

</details>

**3. Компонент обчислює назву великими літерами в ефекті й кладе її в стан. Що станеться після набору літери?**

<details><summary>Відповідь</summary>

Два рендери. Перший має нове місто зі старою назвою, а ефект потім викличе `set` і дасть другий рендер. Обчислення в
тілі дає один узгоджений рендер.

</details>

## Частина 2 з 3. Пропс, `id` і плоска таблиця

Перша частина показала, що обчислене значення не тримають у стані. Ця частина розглядає ще дві копії, які легко
пропустити: пропс, покладений у стан, і копію обраного об'єкта. Наприкінці з'являється дерево, і ви побачите, коли
його краще зберігати плоскою таблицею.

## Не класти пропс у стан

Компонент показує одиницю виміру, отриману пропсом. Хтось вирішує покласти її в стан «про всяк випадок»:

Частина файла `spa/src/lab/f1-d11/prop-in-state.test.tsx`, окремо не запускається:

```tsx
function Mirror({ unit }: { unit: string }) {
  const [shown] = useState(unit)
  return <p>Дзеркало: {shown}</p>
}
function Direct({ unit }: { unit: string }) {
  return <p>Напряму: {unit}</p>
}
```

Ось увесь файл. Тест показує обидва компоненти з `°C`, а потім передає `°F`. Функція `rerender` викликає ті самі
компоненти з новими пропсами, як це зробив би батьківський компонент:

Файл `spa/src/lab/f1-d11/prop-in-state.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/prop-in-state.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import { test } from 'vitest'

function Mirror({ unit }: { unit: string }) {
  const [shown] = useState(unit)
  return <p>Дзеркало: {shown}</p>
}
function Direct({ unit }: { unit: string }) {
  return <p>Напряму: {unit}</p>
}

test('пропс у стані', () => {
  const { rerender } = render(<><Mirror unit="°C" /><Direct unit="°C" /></>)
  rerender(<><Mirror unit="°F" /><Direct unit="°F" /></>)
  console.log(screen.getByText(/Дзеркало/).textContent, '|', screen.getByText(/Напряму/).textContent)
})
```

```text
Дзеркало: °C | Напряму: °F
```

Аргумент `useState` є лише початковим значенням. Довідник каже прямо: цей аргумент ігнорується після першого рендеру.
Компонент викликано знову з новим пропсом, і вираз `useState(unit)` виконано знову, але React дивиться лише на те, що
вже зберігає. Лекція «Події й стан» пояснила, що стан належить екземпляру й живе між рендерами. Тому новий пропс не
змінює збереженого значення.

Якщо вам потрібна просто коротша назва, напишіть звичайну константу: `const shown = unit`. Вона обчислюється щоразу.

**Коли `useState` з пропса правильний.** Буває, що вам якраз і потрібно лише початкове значення. Форма редагування
бере теперішнє ім'я як початок чернетки, а людина потім змінює чернетку незалежно від пропса. Глава просить показати
цей намір назвою: пропс називають `initialName` або `defaultName`, щоб читач коду знав, що подальші зміни цього пропса
ігноруються.

Частина файла `spa/src/lab/f1-d11/draft-key.test.tsx`, окремо не запускається:

```tsx
function NameDraft({ initialName, onSave }: { initialName: string; onSave: (name: string) => void }) {
  const [draft, setDraft] = useState(initialName)
  return (
    <>
      <input aria-label="Чернетка" value={draft} onChange={(e) => setDraft(e.target.value)} />
      <button onClick={() => onSave(draft)}>Зберегти</button>
    </>
  )
}
```

Але виникає нове питання: що робити, коли людина перейшла до іншого контакта? Перевіримо це файлом, у якому стоїть
сам компонент і тест:

Файл `spa/src/lab/f1-d11/draft-key.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/draft-key.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

function NameDraft({ initialName, onSave }: { initialName: string; onSave: (name: string) => void }) {
  const [draft, setDraft] = useState(initialName)
  return (
    <>
      <input aria-label="Чернетка" value={draft} onChange={(e) => setDraft(e.target.value)} />
      <button onClick={() => onSave(draft)}>Зберегти</button>
    </>
  )
}

test('чернетка й key', async () => {
  const user = userEvent.setup()
  const value = () => screen.getByLabelText<HTMLInputElement>('Чернетка').value // текст у полі просто зараз
  const { rerender } = render(<NameDraft initialName="Ірина" onSave={() => {}} />)
  await user.type(screen.getByLabelText('Чернетка'), ' К')
  console.log('після набору:', value())
  rerender(<NameDraft initialName="Богдан" onSave={() => {}} />)
  console.log('інший контакт без key:', value())
  rerender(<NameDraft key={2} initialName="Богдан" onSave={() => {}} />)
  console.log('інший контакт з key:', value())
})
```

```text
після набору: Ірина К
інший контакт без key: Ірина К
інший контакт з key: Богдан
```

Без `key` у чернетці лишилося ім'я попереднього контакта. Зі зміненим `key` React вважає компонент новим екземпляром і
знову читає початкове значення. Чому так працює, докладно пояснює наступна тема, «Спільний стан і скидання стану».
Сьогодні досить знати, що ефект для цього не потрібен.

**Ще одна копія: `defaultValue`.** Поле вводу теж уміє зберігати копію значення. Лекція «Списки й ключі» пояснила, що
некероване поле тримає текст у вузлі документа. Атрибут `defaultValue` задає лише початковий текст такого поля:

Частина файла `spa/src/lab/f1-d11/default-value.test.tsx`, окремо не запускається:

```tsx
function A({ name }: { name: string }) {
  return <input aria-label="defaultValue" defaultValue={name} />
}
function B({ name }: { name: string }) {
  return <input aria-label="value" value={name} onChange={() => {}} />
}
```

Ось увесь файл. Тест показує обидва поля з ім'ям Ірина, а потім передає Богдана й друкує текст кожного поля:

Файл `spa/src/lab/f1-d11/default-value.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/default-value.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render, screen } from '@testing-library/react'
import { test } from 'vitest'

function A({ name }: { name: string }) {
  return <input aria-label="defaultValue" defaultValue={name} />
}
function B({ name }: { name: string }) {
  return <input aria-label="value" value={name} onChange={() => {}} />
}

test('defaultValue', () => {
  const { rerender } = render(<><A name="Ірина" /><B name="Ірина" /></>)
  rerender(<><A name="Богдан" /><B name="Богдан" /></>)
  for (const label of ['defaultValue', 'value']) {
    console.log(label, screen.getByLabelText<HTMLInputElement>(label).value)
  }
})
```

```text
defaultValue Ірина
value Богдан
```

Це та сама пастка, що й зі `useState`, лише копія лежить у вузлі документа. Керованому полю копія не потрібна.

## Не дублювати: `id` замість копії

Повернемося до телефонної книги з частини 1. Кількість тепер обчислюється зі списку, а книга вміє дві нові речі: ім'я
контакта можна виправити в полі, а кнопка «Обрати» показує контакта на панелі під списком. Перша версія тримає
обраного контакта в окремому стані `selected`, цілим об'єктом. Тест обирає Ірину, дописує до її імені пробіл і літеру К
і видаляє двох людей. Після кожної дії функція `report` друкує імена в полях і обидва абзаци:

Файл `spa/src/lab/f1-d11/phonebook-copy.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/phonebook-copy.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

type Contact = { id: number; name: string }
const START: Contact[] = [{ id: 1, name: 'Ірина' }, { id: 2, name: 'Богдан' }, { id: 3, name: 'Марта' }]

function Phonebook() {
  const [contacts, setContacts] = useState(START)
  const [selected, setSelected] = useState<Contact | null>(null) // обраний контакт: сам об'єкт
  function rename(id: number, name: string) {
    setContacts(contacts.map((c) => (c.id === id ? { ...c, name } : c)))
  }
  function remove(id: number) {
    setContacts(contacts.filter((c) => c.id !== id))
  }
  return (
    <>
      <p>Контактів: {contacts.length}</p>
      <ul>
        {contacts.map((c) => (
          <li key={c.id}>
            <input aria-label={`Ім'я ${c.id}`} value={c.name} onChange={(e) => rename(c.id, e.target.value)} />
            <button onClick={() => setSelected(c)}>Обрати {c.id}</button>
            <button onClick={() => remove(c.id)}>Видалити {c.id}</button>
          </li>
        ))}
      </ul>
      <p>{selected === null ? 'Нікого не обрано' : `Обрано: ${selected.name}`}</p>
    </>
  )
}

function report(action: string) {
  // Збираємо текст із кожного поля вводу, а потім читаємо обидва абзаци так, як їх бачить людина.
  const names = screen.getAllByRole<HTMLInputElement>('textbox').map((input) => input.value).join(', ')
  const count = screen.getByText(/^Контактів/).textContent
  const panel = screen.getByText(/обрано/i).textContent
  console.log(action.padEnd(22), names.padEnd(30), '|', count, '|', panel)
}

test('телефонна книга', async () => {
  const user = userEvent.setup()
  render(<Phonebook />)
  await user.click(screen.getByText('Обрати 1'))
  report('обрали Ірину')
  await user.type(screen.getByLabelText("Ім'я 1"), ' К')
  report('дописали « К»')
  await user.click(screen.getByText('Видалити 2'))
  report('видалили Богдана')
  await user.click(screen.getByText('Видалити 1'))
  report('видалили Ірину')
})
```

Ось що надрукував цей тест:

```text
обрали Ірину           Ірина, Богдан, Марта           | Контактів: 3 | Обрано: Ірина
дописали « К»          Ірина К, Богдан, Марта         | Контактів: 3 | Обрано: Ірина
видалили Богдана       Ірина К, Марта                 | Контактів: 2 | Обрано: Ірина
видалили Ірину         Марта                          | Контактів: 1 | Обрано: Ірина
```

Лічильник тепер правильний. А от панель помиляється двічі. У другому рядку контакта в списку вже звуть «Ірина К», а
панель каже «Ірина». В останньому рядку обрано людину, якої в книзі немає.

Причина та сама, що й з лічильником у частині 1: той самий факт записано двічі. Ім'я Ірини лежить і в `contacts`, і в
об'єкті, який тримає `selected`. У мить клацання це ще один і той самий об'єкт. Але `rename` методом `map` створює для
Ірини новий об'єкт і кладе його в новий список, а `selected` і далі тримає старий. Функція `remove` прибирає контакта
зі списку, і `selected` про це теж не дізнається.

Поставимо про обраного контакта ті самі три запитання, що й у частині 1:

| Дані на екрані | Незмінні? | Пропс? | Можна обчислити? | Рішення |
|----------------|-----------|--------|------------------|---------|
| який контакт обрано | ні | ні | ні | стан, але лише `id` |
| дані обраного контакта | ні | ні | так, знайти в списку за `id` | обчислити |

Отже, у стані лишається тільки `id`, а самого контакта компонент знаходить у списку під час рендеру. Ось друга версія.
Файл повторює тест і функцію `report` з першої, змінився лише компонент:

Файл `spa/src/lab/f1-d11/phonebook-id.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/phonebook-id.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Цей коментар просить Vitest створити імітацію браузера, бо без документа компонент показати ніде.
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

type Contact = { id: number; name: string }
const START: Contact[] = [{ id: 1, name: 'Ірина' }, { id: 2, name: 'Богдан' }, { id: 3, name: 'Марта' }]

function Phonebook() {
  const [contacts, setContacts] = useState(START)
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const selected = contacts.find((c) => c.id === selectedId) ?? null
  function rename(id: number, name: string) {
    setContacts(contacts.map((c) => (c.id === id ? { ...c, name } : c)))
  }
  function remove(id: number) {
    setContacts(contacts.filter((c) => c.id !== id))
  }
  return (
    <>
      <p>Контактів: {contacts.length}</p>
      <ul>
        {contacts.map((c) => (
          <li key={c.id}>
            <input aria-label={`Ім'я ${c.id}`} value={c.name} onChange={(e) => rename(c.id, e.target.value)} />
            <button onClick={() => setSelectedId(c.id)}>Обрати {c.id}</button>
            <button onClick={() => remove(c.id)}>Видалити {c.id}</button>
          </li>
        ))}
      </ul>
      <p>{selected === null ? 'Нікого не обрано' : `Обрано: ${selected.name}`}</p>
    </>
  )
}

function report(action: string) {
  // Збираємо текст із кожного поля вводу, а потім читаємо обидва абзаци так, як їх бачить людина.
  const names = screen.getAllByRole<HTMLInputElement>('textbox').map((input) => input.value).join(', ')
  const count = screen.getByText(/^Контактів/).textContent
  const panel = screen.getByText(/обрано/i).textContent
  console.log(action.padEnd(22), names.padEnd(30), '|', count, '|', panel)
}

test('телефонна книга', async () => {
  const user = userEvent.setup() // цей об'єкт клацає й набирає текст так, як це робить людина
  render(<Phonebook />)
  await user.click(screen.getByText('Обрати 1'))
  report('обрали Ірину')
  await user.type(screen.getByLabelText("Ім'я 1"), ' К')
  report('дописали « К»')
  await user.click(screen.getByText('Видалити 2'))
  report('видалили Богдана')
  await user.click(screen.getByText('Видалити 1'))
  report('видалили Ірину')
})
```

Тепер тест друкує:

```text
обрали Ірину           Ірина, Богдан, Марта           | Контактів: 3 | Обрано: Ірина
дописали « К»          Ірина К, Богдан, Марта         | Контактів: 3 | Обрано: Ірина К
видалили Богдана       Ірина К, Марта                 | Контактів: 2 | Обрано: Ірина К
видалили Ірину         Марта                          | Контактів: 1 | Нікого не обрано
```

Усі рядки правильні, а в обробниках не додалося жодного рядка про панель чи лічильник. Функція `rename` лише змінює
список. Наступний рендер знаходить у новому списку новий об'єкт, і панель показує нове ім'я.

Чому це працює? Значення `id` є не копією контакта, а лише його назвою, тобто посиланням за номером. Воно не може
застаріти щодо імені, бо імені в ньому немає.

### Покроковий приклад із посиланнями

Подивимося, які об'єкти існують на кожному кроці. Спеціальний компонент дає кожному новому об'єкту номер і друкує стан
при кожному своєму виклику. Функція `label` запам'ятовує номер об'єкта у `WeakMap`. Це словник, у якому ключем є сам
об'єкт, тому той самий об'єкт завжди отримує той самий номер, а новий об'єкт отримує наступний:

Файл `spa/src/lab/f1-d11/steps.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/steps.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

type Contact = { id: number; name: string }
const START: Contact[] = [{ id: 1, name: 'Ірина' }, { id: 2, name: 'Богдан' }]
const numbers = new WeakMap<Contact, number>()
let nextNumber = 0
function label(c: Contact | null) {
  if (c === null) return 'null'
  if (!numbers.has(c)) numbers.set(c, nextNumber++)
  return `${c.name}(об${numbers.get(c)})`
}

function Steps() {
  const [contacts, setContacts] = useState(START)
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const selected = contacts.find((c) => c.id === selectedId) ?? null
  console.log(`список: ${contacts.map((c) => label(c)).join(', ')} | selectedId: ${selectedId} | обраний: ${label(selected)}`)
  return (
    <>
      <button onClick={() => setSelectedId(1)}>Обрати</button>
      <button onClick={() => setContacts(contacts.map((c) => (c.id === 1 ? { ...c, name: 'Іра' } : c)))}>Перейменувати</button>
      <button onClick={() => setContacts(contacts.filter((c) => c.id !== 1))}>Видалити</button>
    </>
  )
}

test('покроково з посиланнями', async () => {
  const user = userEvent.setup()
  render(<Steps />)
  await user.click(screen.getByText('Обрати'))
  await user.click(screen.getByText('Перейменувати'))
  await user.click(screen.getByText('Видалити'))
})
```

Перший рядок виводу надрукував перший показ, а кожен наступний рядок надрукувало одне клацання:

```text
список: Ірина(об0), Богдан(об1) | selectedId: null | обраний: null
список: Ірина(об0), Богдан(об1) | selectedId: 1 | обраний: Ірина(об0)
список: Іра(об2), Богдан(об1) | selectedId: 1 | обраний: Іра(об2)
список: Богдан(об1) | selectedId: 1 | обраний: null
```

| Дія | Що робить обробник | Що в стані після | Що знаходить `find` |
|-----|--------------------|------------------|---------------------|
| перший показ | нічого | список із двох об'єктів, `selectedId` дорівнює `null` | нічого, бо немає такого `id` |
| «Обрати» | `setSelectedId(1)` | той самий список, `selectedId` дорівнює 1 | `об0` |
| «Перейменувати» | `setContacts(...)` | новий список: новий `об2` замість `об0`, а `об1` той самий | `об2`, тобто вже нове ім'я |
| «Видалити» | `setContacts(...)` | список без `об2`, `selectedId` досі 1 | нічого, тому `null` |

Значення `selectedId` не змінювалося протягом двох останніх дій. Змінювався лише список, а обраний контакт щоразу
обчислювався з нього заново. Об'єкт `об0` зі старим іменем ніхто вже не тримає. У варіанті з копією його тримав би
`selected`, і панель показувала б старе ім'я.

### П'ять тонкощів цього запису

Перевіримо кілька випадків на контактах, де `id` починається з нуля. Перші два випадки перевіряє один файл, решта мають
свої, і кожен файл починається з тих самих трьох контактів:

Файл `spa/src/lab/f1-d11/find-zero.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/find-zero.test.ts --disable-console-intercept`:

```ts
import { test } from 'vitest'

type Contact = { id: number; name: string }

test('find і нуль', () => {
  const contacts: Contact[] = [{ id: 0, name: 'Ірина' }, { id: 1, name: 'Богдан' }, { id: 2, name: 'Марта' }]
  console.log('find без збігу:', contacts.find((c) => c.id === 9))
  const selectedId = 0
  const bad = selectedId ? contacts.find((c) => c.id === selectedId) : null
  const good = selectedId !== null ? contacts.find((c) => c.id === selectedId) : null
  console.log('перевірка істинності при id 0:', bad, '| перевірка на null:', good?.name)
})
```

```text
find без збігу: undefined
перевірка істинності при id 0: null | перевірка на null: Ірина
```

**Метод `find` повертає `undefined`, коли збігу немає.** Це написано в описі на MDN. Запис `?? null` перетворює його
на `null`. Оператор `??` повертає праве значення лише тоді, коли ліве дорівнює `null` або `undefined`. Така заміна
потрібна, якщо пропс панелі оголошено як `Contact | null`: TypeScript не дасть передати туди `undefined`.

**Нуль хибний.** Умова `if (selectedId)` вважає `id` зі значенням 0 відсутнім, і контакт із цим `id` неможливо обрати.
Лекція «Пропси й умовний рендер» вже показувала, чому нуль в умові дає несподіваний результат. Порівнюйте явно:
`selectedId !== null`.

**Позиція не є назвою.** Підсумок глави каже, що для вибору можна зберігати `id` або індекс, тобто позицію в масиві.
Індекс працює лише тоді, коли позиції не змінюються. Подивімося, що стається після видалення:

Файл `spa/src/lab/f1-d11/by-index.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/by-index.test.ts --disable-console-intercept`:

```ts
import { test } from 'vitest'

type Contact = { id: number; name: string }

const contacts: Contact[] = [{ id: 0, name: 'Ірина' }, { id: 1, name: 'Богдан' }, { id: 2, name: 'Марта' }]

test('позиція проти id', () => {
  const index = 1
  const withoutFirst = contacts.filter((c) => c.id !== 0)
  console.log('за позицією до видалення:', contacts[index].name, '| після:', withoutFirst[index].name)
  const byId = 1
  console.log('за id до видалення:', contacts.find((c) => c.id === byId)?.name, '| після:', withoutFirst.find((c) => c.id === byId)?.name)
})
```

```text
за позицією до видалення: Богдан | після: Марта
за id до видалення: Богдан | після: Богдан
```

Обрано було Богдана, а після видалення першого контакта обрана вже Марта. Лекція «Списки й ключі» пояснювала ту саму
причину, коли йшлося про ключі.

**Порівнюйте `id`, а не об'єкти.** Так само ламається підсвічування, якщо порівнювати об'єкт із запам'ятованим
об'єктом. Перейменування створює новий об'єкт, тому рівність зникає:

Файл `spa/src/lab/f1-d11/by-object.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/by-object.test.ts --disable-console-intercept`:

```ts
import { test } from 'vitest'

type Contact = { id: number; name: string }

const contacts: Contact[] = [{ id: 0, name: 'Ірина' }, { id: 1, name: 'Богдан' }, { id: 2, name: 'Марта' }]

test('порівняння об\'єктів', () => {
  const obj = contacts[1]
  const renamed = contacts.map((c) => (c.id === 1 ? { ...c, name: 'Богдан К' } : c))
  console.log('підсвітка за об\'єктом:', renamed.map((c) => c === obj), '| за id:', renamed.map((c) => c.id === 1))
})
```

```text
підсвітка за об'єктом: [ false, false, false ] | за id: [ false, true, false ]
```

Перший масив каже, що жоден рядок більше не підсвічено. Саме цей випадок розбирає одна з вправ глави, `Fix the
disappearing selection`.

**Застарілий `id` безпечний, поки його не використано вдруге.** Після видалення контакта `selectedId` лишається 1, і
це нормально: `find` нічого не знаходить, панель правдива. Але якщо згодом з'явиться новий контакт із тим самим `id`,
обраність раптом з'явиться на ньому:

Файл `spa/src/lab/f1-d11/reused-id.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/reused-id.test.ts --disable-console-intercept`:

```ts
import { test } from 'vitest'

type Contact = { id: number; name: string }

const contacts: Contact[] = [{ id: 0, name: 'Ірина' }, { id: 1, name: 'Богдан' }, { id: 2, name: 'Марта' }]

test('повторний id', () => {
  let list = contacts
  const stale = 2
  list = list.filter((c) => c.id !== 2)
  console.log('після видалення:', list.find((c) => c.id === stale)?.name)
  list = [...list, { id: 2, name: 'Назар' }]
  console.log('новий контакт із тим самим id:', list.find((c) => c.id === stale)?.name)
})
```

```text
після видалення: undefined
новий контакт із тим самим id: Назар
```

Тому розумно при видаленні обраного скидати `selectedId` у `null`. Це невелика правка, але вона закриває випадок, коли
`id` використовують повторно. Сервер зазвичай видає унікальні `id`, але в прототипі з лічильником таке трапляється
легко.

Глава також показує запис для кількох обраних елементів: `selectedIds` як масив або `Set`. Принцип той самий: у стані
лежать лише номери.

## Не вкладати глибоко

Останнє правило стосується дерев. Структура університету має чотири рівні: університет, факультет, кафедра, група. Її
можна записати двома способами:

Частина файла `spa/src/lab/f1-d11/tree-vs-table.test.ts`, окремо не запускається:

```ts
type Tree = { title: string; children: Tree[] }
type Unit = { id: number; title: string; childIds: number[] }

const tree: Tree = {
  title: 'Університет',
  children: [{
    title: 'Факультет',
    children: [{
      title: 'Кафедра',
      children: [{ title: 'Група А', children: [] }, { title: 'Група Б', children: [] }],
    }],
  }],
}
const table: Record<number, Unit> = {
  0: { id: 0, title: 'Університет', childIds: [1] },
  1: { id: 1, title: 'Факультет', childIds: [2] },
  2: { id: 2, title: 'Кафедра', childIds: [3, 4] },
  3: { id: 3, title: 'Група А', childIds: [] },
  4: { id: 4, title: 'Група Б', childIds: [] },
}
```

Перший запис називають **деревом**, бо дочірні об'єкти лежать усередині батьківських. Другий запис називають
**плоским** або **нормалізованим**: усі об'єкти лежать в одній таблиці, а зв'язки записано лише номерами. Тип
`Record<number, Unit>` описує об'єкт, у якому за числовим ключем лежить значення типу `Unit`.

Приберемо групу А. Лекція «Об'єкти й масиви в стані» пояснила, що заради зміни на глибині треба скопіювати кожен
об'єкт на шляху до неї:

Частина файла `spa/src/lab/f1-d11/tree-vs-table.test.ts`, окремо не запускається:

```ts
const faculty = tree.children[0]
const department = faculty.children[0]
const nextTree: Tree = {
  ...tree,
  children: [{
    ...faculty,
    children: [{
      ...department,
      children: department.children.filter((g) => g.title !== 'Група А'),
    }],
  }],
}

const parent = table[2]
const nextParent = { ...parent, childIds: parent.childIds.filter((id) => id !== 3) }
const nextTable = { ...table, [parent.id]: nextParent }
```

Запис `[parent.id]: nextParent` підставляє значення змінної як назву поля. Такий запис називається обчислюваним ім'ям
поля, і розбір читання до лекції «Об'єкти й масиви в стані» вже показував його. Подивимося, які об'єкти лишилися
спільними зі старими даними. Оператор `===` дає `true`, лише коли зліва й справа стоїть той самий об'єкт:

Файл `spa/src/lab/f1-d11/tree-vs-table.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/tree-vs-table.test.ts --disable-console-intercept`:

```ts
import { test } from 'vitest'

type Tree = { title: string; children: Tree[] }
type Unit = { id: number; title: string; childIds: number[] }

const tree: Tree = {
  title: 'Університет',
  children: [{
    title: 'Факультет',
    children: [{
      title: 'Кафедра',
      children: [{ title: 'Група А', children: [] }, { title: 'Група Б', children: [] }],
    }],
  }],
}
const table: Record<number, Unit> = {
  0: { id: 0, title: 'Університет', childIds: [1] },
  1: { id: 1, title: 'Факультет', childIds: [2] },
  2: { id: 2, title: 'Кафедра', childIds: [3, 4] },
  3: { id: 3, title: 'Група А', childIds: [] },
  4: { id: 4, title: 'Група Б', childIds: [] },
}

test('дерево проти таблиці', () => {
  const faculty = tree.children[0]
  const department = faculty.children[0]
  const nextTree: Tree = {
    ...tree,
    children: [{
      ...faculty,
      children: [{
        ...department,
        children: department.children.filter((g) => g.title !== 'Група А'),
      }],
    }],
  }

  const parent = table[2]
  const nextParent = { ...parent, childIds: parent.childIds.filter((id) => id !== 3) }
  const nextTable = { ...table, [parent.id]: nextParent }

  const nextDepartment = nextTree.children[0].children[0]
  console.log('дерево:', nextDepartment.children.map((g) => g.title))
  console.log(
    'спільні зі старим: Група Б', nextDepartment.children[0] === department.children[1],
    '| кафедра', nextDepartment === department,
    '| факультет', nextTree.children[0] === faculty,
    '| корінь', nextTree === tree,
  )
  console.log('таблиця:', nextParent.childIds.map((id) => nextTable[id].title))
  console.log(
    'спільні зі старим: корінь', nextTable[0] === table[0],
    '| факультет', nextTable[1] === table[1],
    '| кафедра', nextTable[2] === table[2],
    '| сама таблиця', nextTable === table,
  )
})
```

```text
дерево: [ 'Група Б' ]
спільні зі старим: Група Б true | кафедра false | факультет false | корінь false
таблиця: [ 'Група Б' ]
спільні зі старим: корінь true | факультет true | кафедра false | сама таблиця false
```

У дереві довелося створити новий об'єкт для кожного предка видаленого запису. У таблиці нові лише два об'єкти: кафедра
й сама таблиця. Це різниця не лише в кількості коду. Чим глибше дерево, тим вона більша. Наступний код будує дерево,
де в кожного вузла одна дитина, а на дні лежить листок, тобто запис без дітей. Глибина тут означає кількість предків
листка. Потім код прибирає листок, порівнює нове дерево й нову таблицю зі старими та рахує об'єкти, які стали новими:

Файл `spa/src/lab/f1-d11/depth.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/depth.test.ts --disable-console-intercept`:

```ts
import { test } from 'vitest'

type Tree = { title: string; children: Tree[] }
type Unit = { id: number; title: string; childIds: number[] }

test('глибина', () => {
  function chain(depth: number): Tree {
    return depth === 0 ? { title: 'листок', children: [] } : { title: `вузол ${depth}`, children: [chain(depth - 1)] }
  }
  // Копіює кожен вузол на шляху вниз, а в останнього предка забирає листок.
  function removeLeaf(node: Tree): Tree {
    const child = node.children[0]
    return { ...node, children: child.children.length === 0 ? [] : [removeLeaf(child)] }
  }
  // Спускається двома деревами одночасно й рахує вузли, які не є тими самими об'єктами.
  function countNew(before: Tree, after: Tree | undefined): number {
    if (after === undefined) return 0
    return (before === after ? 0 : 1) + countNew(before.children[0], after.children[0])
  }

  for (const depth of [2, 4, 8, 16]) {
    const oldTree = chain(depth)
    const newTree = removeLeaf(oldTree)

    const oldTable: Record<number, Unit> = {}
    for (let id = 0; id <= depth; id++) {
      oldTable[id] = { id, title: `запис ${id}`, childIds: id < depth ? [id + 1] : [] }
    }
    const last = oldTable[depth - 1] // предок листка; листок має номер depth
    const newTable = { ...oldTable, [last.id]: { ...last, childIds: [] } }
    const changedRows = Object.keys(oldTable).filter((id) => newTable[Number(id)] !== oldTable[Number(id)])

    // У таблиці до змінених записів додаємо сам новий об'єкт таблиці.
    console.log(`глибина ${depth}: копій у дереві ${countNew(oldTree, newTree)}, у таблиці ${changedRows.length + 1}`)
  }
})
```

```text
глибина 2: копій у дереві 2, у таблиці 2
глибина 4: копій у дереві 4, у таблиці 2
глибина 8: копій у дереві 8, у таблиці 2
глибина 16: копій у дереві 16, у таблиці 2
```

У дереві число копій дорівнює глибині, а в таблиці завжди дорівнює двом: новий батько й нова таблиця. Тому дерево,
у якому часто змінюють нижні записи, зручніше зберігати плоскою таблицею.

### Що треба знати про плоску таблицю

**Видалений запис лишається в таблиці.** Код із `nextTable` вище забрав номер із `childIds`, але сам запис лишився.
Прочитаємо нову таблицю за номером 3, де лежала група А, і порахуємо її записи. Файл повторює таблицю й видалення з
попереднього досліду:

Файл `spa/src/lab/f1-d11/table-leftover.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/table-leftover.test.ts --disable-console-intercept`:

```ts
import { test } from 'vitest'

type Unit = { id: number; title: string; childIds: number[] }

const table: Record<number, Unit> = {
  0: { id: 0, title: 'Університет', childIds: [1] },
  1: { id: 1, title: 'Факультет', childIds: [2] },
  2: { id: 2, title: 'Кафедра', childIds: [3, 4] },
  3: { id: 3, title: 'Група А', childIds: [] },
  4: { id: 4, title: 'Група Б', childIds: [] },
}

test('запис лишився в таблиці', () => {
  const parent = table[2]
  const nextParent = { ...parent, childIds: parent.childIds.filter((id) => id !== 3) }
  const nextTable = { ...table, [parent.id]: nextParent }
  console.log('запис Групи А досі в таблиці:', nextTable[3].title, '| усього записів:', Object.keys(nextTable).length)
})
```

```text
запис Групи А досі в таблиці: Група А | усього записів: 5
```

На екрані його не видно, бо ніхто на нього не посилається, але він займає пам'ять. Якщо прибрати цілу кафедру, у
таблиці лишаться й усі її групи. Вилучити їх можна рекурсивною функцією, яка спускається за `childIds`. Глава показує
це у згорнутому блоці `Improving memory usage` за допомогою бібліотеки Immer, а тут показано той самий обхід без
бібліотеки. Цей код читає початкову таблицю `table` і лежить в окремому файлі, бо назва `parent` позначає в ньому
інший запис, ніж у коді вище:

Файл `spa/src/lab/f1-d11/remove-subtree.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/remove-subtree.test.ts --disable-console-intercept`:

```ts
import { test } from 'vitest'

type Unit = { id: number; title: string; childIds: number[] }

const table: Record<number, Unit> = {
  0: { id: 0, title: 'Університет', childIds: [1] },
  1: { id: 1, title: 'Факультет', childIds: [2] },
  2: { id: 2, title: 'Кафедра', childIds: [3, 4] },
  3: { id: 3, title: 'Група А', childIds: [] },
  4: { id: 4, title: 'Група Б', childIds: [] },
}

test('прибрати нащадків', () => {
  const removeSubtree = (t: Record<number, Unit>, id: number): Record<number, Unit> => {
    const { [id]: gone, ...rest } = t
    return gone.childIds.reduce(removeSubtree, rest)
  }
  const parent = table[1]
  const cut = { ...table, 1: { ...parent, childIds: parent.childIds.filter((id) => id !== 2) } }
  console.log('записів, якщо лише забрати id у батька:', Object.keys(cut).length)
  console.log('записів, якщо прибрати й нащадків:', Object.keys(removeSubtree(cut, 2)).length)
  console.log('записів у початковій таблиці:', Object.keys(table).length)
})
```

```text
записів, якщо лише забрати id у батька: 5
записів, якщо прибрати й нащадків: 2
записів у початковій таблиці: 5
```

Запис `const { [id]: gone, ...rest } = t` кладе запис із цим ключем у `gone`, а решту полів копіює в новий об'єкт
`rest`. Виклик `reduce(removeSubtree, rest)` починає з таблиці `rest` і проходить номери дітей по черзі. Для кожної
дитини він викликає `removeSubtree` з таблицею, яка лишилася після попередньої, і та забирає гілку цієї дитини.
Початкову таблицю не змінено.

**Запис за номером може бути порожнім, а TypeScript про це не скаже.** Цей код компілюється без помилок, хоча запису з
номером 99 немає. Тест падає, і Vitest друкує назву тесту й саму помилку:

Файл `spa/src/lab/f1-d11/missing-row.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/missing-row.test.ts --disable-console-intercept`:

```ts
import { test } from 'vitest'

test('запис за номером', () => {
  const table: Record<number, { title: string }> = { 0: { title: 'Корінь' } }
  console.log(table[99].title)
})
```

```text
 FAIL  src/lab/f1-d11/missing-row.test.ts > запис за номером
TypeError: Cannot read properties of undefined (reading 'title')
```

Тип `Record` обіцяє запис за будь-яким номером. Параметр компілятора `noUncheckedIndexedAccess` змушує TypeScript
додавати `undefined` до типу такого читання. Без нього будьте уважні: посилання на номер, якого вже немає, виявиться
лише під час роботи.

**Не все треба розкладати.** Глава прямо каже, що вкладеність дозволена, а плоска таблиця потрібна тоді, коли
оновлення стає складним. Об'єкт користувача з адресою всередині не варто розкладати на таблицю, бо там два рівні й
немає спільного використання. Ще один прийом: якщо стан стосується лише вигляду одного елемента, наприклад чи наведено
на нього вказівник, цей стан можна тримати в дочірньому компоненті.

## Що винести з частини 2

- Аргумент `useState` діє лише на першому рендері, тому пропс у стані перестає стежити за пропсом.
- `useState` з пропса правильний для чернетки. Пропс тоді називають `initialName`, а для нового контакта змінюють
  `key`.
- `defaultValue` теж зберігає лише початкову копію в некерованому полі.
- Обраний елемент зберігають як `id`, а сам об'єкт знаходять у списку під час рендеру.
- Нуль хибний, позиція змінюється після видалення, а новий об'єкт не дорівнює старому, тому порівнюють `id` явно.
- У дереві видалення листка копіює кожного предка, а в плоскій таблиці нові лише батько й таблиця. Видалені записи з
  таблиці прибирають окремо.

## Зупинка після частини 2: перевірте себе

**1. Компонент робить `useState(unit)`, а батько передав нову одиницю. Що покаже компонент?**

<details><summary>Відповідь</summary>

Стару одиницю. Аргумент `useState` ігнорується після першого рендеру. Значення треба читати прямо з пропса.

</details>

**2. Обраний контакт зберігають як об'єкт `selected`. Що побачить панель після перейменування контакта?**

<details><summary>Відповідь</summary>

Старе ім'я, бо `selected` тримає старий об'єкт. Якщо зберігати лише `id`, панель знайде в новому списку новий об'єкт і
покаже нове ім'я.

</details>

**3. Скільки нових об'єктів створює видалення листка на глибині 10 у дереві і скільки в плоскій таблиці?**

<details><summary>Відповідь</summary>

У дереві 10, по одному на кожного предка. У таблиці 2: нового батька й нову таблицю.

</details>

## Частина 3 з 3. Рецепт і підсумок

Дві перші частини пройшли всі п'ять правил структури стану. Остання частина складає з них рецепт, у якому опис даних
наперед вирішує, що лежатиме в стані, і показує, чому мала кількість `useState` ще не означає доброї структури.

## Рецепт: опис даних вирішує наперед

Практика дня йде за рецептом книжки How to Design Programs. Найважливіше рішення дня приймається вже на першому кроці
рецепта, тобто в описі даних. Коли ви записали тип `{ contacts: Contact[]; selectedId: number | null }`, вирішено
майже все: окремого поля для обраного контакта немає, тому писати функції для його оновлення теж не потрібно.

Розділ книжки `5.8 Designing with Structures` описує шаблон функції над структурою: у шаблоні перелічено всі поля цієї
структури, навіть якщо частина з них не знадобиться. Ваші `TODO` з переліком вхідних даних відповідають цьому кроку.
Переклад такий:

| Що каже рецепт | Як це виглядає у вас |
|----------------|----------------------|
| дані, які описують одну річ, збирають у структуру | об'єкт з двома полями: список і `id` обраного |
| у шаблоні функції перелічено поля структури | коментар із переліком полів перед тілом функції |
| функція повертає нове значення структури | нова структура, де змінилося лише потрібне поле |
| похідне значення є окремою функцією | функція, що знаходить обраний контакт у списку |

Останній рядок прямо пов'язаний із сьогоднішньою темою. Обчислене значення стає звичайною функцією від стану, яку
легко перевірити прикладами без React.

## Як рецепт рахує `useState`

Завдання дня перевіряє кількість `useState` у кожному компоненті. Рецепт бере код без коментарів і шукає `useState(`
або `useState<`. Це корисна перевірка, але сама вона нічого не доводить. Варіант `OneObject` із частини 1, де кошик
тримав список і суму в одному об'єкті, показав, що можна зменшити кількість викликів і не прибрати проблему. Такий
тест на варіанті з одним об'єктом не впав би, а сума все одно застаріла б. Правильне запитання звучить так: чи лежить
кожен факт в одному місці?

Навпаки теж буває. Форма з десятьма незалежними полями може мати десять станів, і нічого поганого в цьому немає.

## Хто яку помилку ловить

| Помилка | `tsc` | Приклади Vitest | ESLint `react-hooks` |
|---------|-------|-----------------|----------------------|
| обчислюване значення лежить у стані й застаріло | ні | так, якщо є приклад із такою дією | ні |
| копія об'єкта в стані розійшлася зі списком | ні | так, якщо є приклад із перейменуванням | ні |
| пропс у стані | ні | так, якщо є приклад із `rerender` | ні |
| похідне значення записують ефектом | ні | часто ні, бо екран у кінці правильний | так, `set-state-in-effect` |
| передано лише частину об'єкта стану | так | інколи | ні |
| читання запису за номером, якого немає | лише з `noUncheckedIndexedAccess` | так, якщо є такий приклад | ні |

Команда `npx eslint` не друкує нічого ні на збереженій копії, ні на компоненті з `useState(unit)`, бо не знає, що два
значення мають бути пов'язаними. Тому в цій темі найцінніші приклади, які роблять дію, а потім перевіряють усе, що
показує екран.

## Типові хибні уявлення

**«React перемальовує компонент, тому екран завжди свіжий».** Рендер показує стан таким, яким він є. Якщо копія в
стані застаріла, свіжий рендер покаже застарілу копію.

**«Панель покаже нову назву, бо об'єкт той самий».** Правильне оновлення створює новий об'єкт, тому в списку лежить
новий, а в копії старий. Той самий об'єкт був би лише при мутації, яку забороняє лекція «Об'єкти й масиви в стані».

**«Треба дописати `setSelected` у `rename`».** Це працює до наступного обробника, у якому хтось забуде зробити те
саме. Прибрати копію надійніше, ніж синхронізувати її.

**«Менше `useState` завжди краще».** Об'єднання кількох станів в один об'єкт не прибирає зайвий факт. Правило
стосується кількості незалежних фактів.

**«Більше `useState` завжди гірше».** Незалежні поля форми можуть жити в окремих станах.

**«Зберігати результат швидше, ніж рахувати щоразу».** Для звичайних списків обчислення займає соті частки
мілісекунди, а зайвий ефект додає цілий рендер. Кешування варто робити лише після виміру.

**«`useState(props.value)` оновиться, коли зміниться пропс».** Початкове значення читається лише на першому рендері.
Компонент викликається знову, але React не дивиться на цей аргумент.

**«`id` у стані може вказувати на неіснуючий об'єкт, отже, він небезпечний».** Навпаки: `find` не знаходить такого
об'єкта, і панель каже правду. Копія в такому разі показувала б контакт, якого немає. Небезпека виникає лише при
повторному використанні `id`.

**«Плоска таблиця завжди краща за вкладеність».** Вона корисна там, де оновлення глибоких частин стає складним. Для
двох рівнів без спільних об'єктів вона лише додає роботи.

## Як це проявиться далі в React

- **Тема «Спільний стан і скидання стану».** Стан, потрібний кільком компонентам, підіймають до спільного батька, а
  чернетку скидають через `key`. Сьогодні ви вже бачили `key` у цій ролі.
- **Тема «Редюсер».** Плоский стан і функції над ним природно перетворюються на редюсер, який зібрано в одному місці.
- **Тема «Контекст».** Якщо стан передають глибоко, важливо, щоб він залишався мінімальним, бо кожна його зміна
  зачіпає всіх, хто його читає.
- **Тема «Коли ефект не потрібен».** Сьогоднішнє правило про обчислення під час рендеру стане першим прикладом цілої
  теми.
- **Фаза 2, мемоізація.** `useMemo` кешує похідне значення, і ви вирішуватимете це за виміром, а не наперед.
- **Фаза 3, серверний стан.** Дані з сервера лежать у кеші бібліотеки, а компонент тримає лише `id` обраного.
  Копіювання цих даних у `useState` є тією самою пасткою, що й сьогодні.
- **Фаза 3, глобальний стан.** Сховища часто тримають дані в плоских таблицях із `id`, бо причини ті самі.

## Перевірте себе

**1. Чому панель показує старе ім'я, хоча компонент щойно викликано?**

<details><summary>Відповідь</summary>

Панель читає `selected`, тобто окремий стан. Перейменування створило новий об'єкт у списку, а `selected` тримає
старий. Рендер не оновлює стан, він його показує.

</details>

**2. Застосуйте три запитання до лічильника кількості елементів кошика. Чи є він станом?**

<details><summary>Відповідь</summary>

Ні. Він змінюється і не є пропсом, але його можна обчислити як довжину списку. Третя відповідь «так» означає, що це не
стан.

</details>

**3. Кошик тримає один `useState` з об'єктом `{ books, total }`. Що не так?**

<details><summary>Відповідь</summary>

Сума лишається другим записом того самого факту. Обробник, який змінює `books` і забуває про `total`, дає застарілу
суму. Викликів `useState` менше, але незалежних фактів не менше. Суму треба обчислювати.

</details>

**4. Чому `const [shown] = useState(unit)` не стежить за пропсом і як це виправити?**

<details><summary>Відповідь</summary>

Аргумент `useState` React використовує лише на першому рендері, а далі показує збережене значення. Пропс треба читати
напряму, а якщо потрібна інша назва, написати `const shown = unit`.

</details>

**5. Коли `useState(initialName)` правильний і що станеться під час переходу до іншого контакта?**

<details><summary>Відповідь</summary>

Коли ви навмисно робите чернетку, яка після першого показу живе незалежно від пропса. Під час переходу до іншого
контакта чернетка лишається старою, бо компонент той самий. Зміна `key` створює новий екземпляр, і початкове значення
читається знову.

</details>

**6. Чому `selectedId` кращий за позицію в масиві й що ламається при `if (selectedId)`?**

<details><summary>Відповідь</summary>

Позиція змінюється після видалення чи сортування, і обраним стає сусід, а `id` лишається тим самим. Умова `if
(selectedId)` вважає нуль відсутнім значенням, тому контакт із `id` 0 неможливо обрати. Порівнювати треба з `null`.

</details>

**7. Скільки об'єктів створює видалення листка на глибині 8 у дереві й у плоскій таблиці?**

<details><summary>Відповідь</summary>

У дереві 8 копій, по одній на кожного предка. У таблиці 2: новий батько і нова таблиця. Запис самого листка лишається
в таблиці, якщо його не вилучити окремо.

</details>

## Словничок лекції

| Термін | Що це |
|--------|-------|
| зайвий стан | значення в стані, яке можна обчислити з іншого стану чи пропсів |
| похідне значення | значення, обчислене під час рендеру зі стану чи пропсів |
| дублювання стану | один і той самий об'єкт лежить у стані у двох місцях |
| нормалізація | запис даних, за якого кожен факт лежить в одному місці, а інші місця посилаються на нього за ключем |
| плоска таблиця | об'єкт, де всі записи лежать за номером, а зв'язки записано номерами |
| дзеркалення пропса | копіювання пропса в стан, після якого стан не стежить за пропсом |
| початкове значення | аргумент `useState`, який React читає лише на першому рендері |
| ефект | функція, яку React запускає після оновлення екрана |
| обчислюване ім'я поля | запис `[вираз]: значення`, де назва поля береться зі значення виразу |

## Що читати далі

- [Розбір читання до цього дня](../reading/f1-d11-reading.md): що саме написано в матеріалах дня й де що шукати.
- Choosing the State Structure: глава React про п'ять принципів.
- Параметри `useState`: що сказано про початкове значення.
- You Might Not Need an Effect: розділи `Updating state based on props or state` і `Adjusting some state when a prop
  changes`.
- Array.prototype.find(): сторінка MDN про результат пошуку.
- noUncheckedIndexedAccess: параметр компілятора TypeScript для читання за індексом.
- Designing with Structures: розділ книжки How to Design Programs про шаблон функції над структурою.

---

Лекцію написано для цього плану. Вона спирається на документацію React і TypeScript, сторінки MDN, правила ESLint і
переказує рецепт із книжки How to Design Programs. Усе переказано своїми словами, а права на ці тексти належать їхнім
авторам.
