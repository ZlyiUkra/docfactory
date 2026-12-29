# Розбір читання. Фаза 1, день 11. Структура стану

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де в чужих текстах що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Читайте в такому порядку: спершу лекцію, потім `Choosing the State Structure`. Далі прочитайте короткий розділ
довідника `useState` про параметри й два розділи `You Might Not Need an Effect`. Розділ книжки невеликий, його варто
прочитати перед функціями дня. Специфікацій у сьогоднішньому читанні немає.

Приклади в документації React написані на JavaScript у файлах `.js`, а ваш проєкт написано на TypeScript у файлах
`.tsx`. Приклади цього розбору запущено на React 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node, а
не в самому браузері.

Кожен приклад лежить у тій самій теці `spa/src/lab/f1-d11/`, що й приклади лекції. Над файлом стоїть команда, яку
виконують із теки `spa`, а під ним те, що надрукував запуск. Приклади зі сторінок документації лежать у файлах
`.test.jsx`, тобто лишаються на JavaScript, як на сторінці, і `tsc` їх не перевіряє. Код компонента ми переносимо
майже без змін, а що саме змінили, сказано в коментарі над кодом. Під компонентом стоїть тест, який набирає текст чи
клацає замість людини.

## `Choosing the State Structure`

**Де читати:** [react.dev/learn/choosing-the-state-structure](https://react.dev/learn/choosing-the-state-structure).

**Що це за текст.** Це глава навчального розділу React про те, як розкласти дані по змінних стану. Кожен розділ
показує компонент із помилкою й потім виправляє його. Глава містить вікна з кодом, які можна правити просто в
браузері, згорнуті блоки з додатковими думками й чотири вправи.

**Якщо часу мало,** прочитайте `Avoid redundant state` разом із блоком `Don't mirror props in state`, а в частині 2 дня
ще й `Avoid duplication in state`. Саме вони потрібні для вашого завдання. До частини 2 цей
розділ не відкривайте: у ньому відповідь на загадку, яка чекає на вас у теорії частини 1.

### `Principles for structuring state`

Розділ перелічує п'ять принципів і називає мету: стан має бути легко оновлювати, не роблячи помилок. Автори порівнюють
ці принципи з нормалізацією бази даних, тобто зі способом проєктувати таблиці так, щоб кожен факт лежав в одному
місці. Наприкінці стоїть перефразований вислів Ейнштейна: стан має бути настільки простим, наскільки можливо, але не
простішим.

**Навіщо це вам.** Цей перелік можна використати як чек-лист, коли ви перевіряєте кожен `useState`.

### `Group related state`

Приклад показує червону точку, яка йде за вказівником миші. Глава порівнює дві змінні `x` і `y` з одним об'єктом
`position` і радить об'єднувати значення, які завжди змінюються разом. Вона також дає другий випадок для об'єднання:
коли кількість значень заздалегідь невідома, наприклад людина сама додає поля у форму.

**Врізка `Pitfall`.** Цей блок попереджає, що одне поле об'єкта окремо оновити не можна. Запис `setPosition({ x: 100
})` губить `y`. Правильний запис копіює решту через розгортання, а можна й лишити окремі змінні. Лекція дня показує,
що TypeScript на такому коді друкує `TS2345`.

### `Avoid contradictions in state`

Форма відгуку має прапорці `isSending` і `isSent`. Обробник мусить змінювати їх разом, і глава показує, що забути
легко. Рішення таке саме, як у вчорашній лекції: один `status`. Цей розділ додає корисну думку: для читабельності
можна оголосити константи `const isSending = status === 'sending'`, бо вони не є станом.

### `Avoid redundant state`

Форма має три стани: `firstName`, `lastName` і `fullName`. Кожен обробник оновлює два стани. Глава прибирає `fullName`
і обчислює його під час рендеру. Вона пояснює механізм: коли обробник викликає `set`, React планує новий рендер, а
наступний рендер знову рахує значення з новими даними. Ось виправлений приклад глави у файлі тесту. Тест набирає ім'я
й прізвище і друкує абзац:

Файл `spa/src/lab/f1-d11/docs-full-name.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/docs-full-name.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки Choosing the State Structure, розділ Avoid redundant state. Прибрано лише export default.
function Form() {
  const [firstName, setFirstName] = useState('');
  const [lastName, setLastName] = useState('');

  const fullName = firstName + ' ' + lastName;

  function handleFirstNameChange(e) {
    setFirstName(e.target.value);
  }

  function handleLastNameChange(e) {
    setLastName(e.target.value);
  }

  return (
    <>
      <h2>Let’s check you in</h2>
      <label>
        First name:{' '}
        <input
          value={firstName}
          onChange={handleFirstNameChange}
        />
      </label>
      <label>
        Last name:{' '}
        <input
          value={lastName}
          onChange={handleLastNameChange}
        />
      </label>
      <p>
        Your ticket will be issued to: <b>{fullName}</b>
      </p>
    </>
  );
}

test('fullName обчислюється', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Form />)
  await user.type(screen.getByLabelText(/First name/), 'Taylor')
  await user.type(screen.getByLabelText(/Last name/), 'Swift')
  console.log(screen.getByRole('paragraph').textContent)
})
```

```text
Your ticket will be issued to: Taylor Swift
```

Обробники не знають про `fullName`, а абзац усе одно показує обидва слова, бо кожен рендер складає їх заново.

**Незнайомі слова.** Слово `redundant` означає надлишковий.

**Навіщо це вам.** Така сама форма, `NameBadge`, чекає на вас у практиці частини 1.

**`Don't mirror props in state`.** Згорнутий блок показує `useState(messageColor)` і попереджає, що стан запам'ятає
лише перше значення. Слово `mirror` означає «віддзеркалювати». Глава пропонує використовувати пропс напряму або
оголосити константу з короткою назвою. Дзеркалення має сенс лише тоді, коли ви навмисно хочете ігнорувати зміни, і в
такому разі пропс починається зі слова `initial` або `default`. Це і є пастка дня, її докладно розбирає частина 2.

### `Avoid duplication in state`

Цей розділ стоїть на сторінці
[react.dev/learn/choosing-the-state-structure](https://react.dev/learn/choosing-the-state-structure).

Меню перекусів для подорожі тримає `items` і `selectedItem`. Обробник редагує назву в списку, а напис «You picked...»
лишається старим. Ось цей приклад у файлі тесту. Тест дописує слово до назви першого перекусу, який обрано від
початку:

Файл `spa/src/lab/f1-d11/docs-menu-copy.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/docs-menu-copy.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки Choosing the State Structure, розділ Avoid duplication in state. Прибрано лише export default.
const initialItems = [
  { title: 'pretzels', id: 0 },
  { title: 'crispy seaweed', id: 1 },
  { title: 'granola bar', id: 2 },
];

function Menu() {
  const [items, setItems] = useState(initialItems);
  const [selectedItem, setSelectedItem] = useState(
    items[0]
  );

  function handleItemChange(id, e) {
    setItems(items.map(item => {
      if (item.id === id) {
        return {
          ...item,
          title: e.target.value,
        };
      } else {
        return item;
      }
    }));
  }

  return (
    <>
      <h2>What's your travel snack?</h2>
      <ul>
        {items.map((item, index) => (
          <li key={item.id}>
            <input
              value={item.title}
              onChange={e => {
                handleItemChange(item.id, e)
              }}
            />
            {' '}
            <button onClick={() => {
              setSelectedItem(item);
            }}>Choose</button>
          </li>
        ))}
      </ul>
      <p>You picked {selectedItem.title}.</p>
    </>
  );
}

test('копія обраного', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Menu />)
  console.log('спочатку:', screen.getByRole('paragraph').textContent)
  await user.type(screen.getAllByRole('textbox')[0], ' sticks')
  console.log('після правки назви:', screen.getByRole('paragraph').textContent)
})
```

```text
спочатку: You picked pretzels.
після правки назви: You picked pretzels.
```

Поле вже показує нову назву, а абзац стару, бо `selectedItem` тримає старий об'єкт. Глава прибирає цей другий запис,
тримає `selectedId` і знаходить об'єкт через `items.find(...)` під час рендеру. Цікавий момент: автори показують обидва
стани поруч, щоб було видно, що саме змінилося. Раніше стан містив два записи про той самий перекус, а тепер містить
об'єкт у списку й номер. Той самий тест на виправленому прикладі:

Файл `spa/src/lab/f1-d11/docs-menu-id.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/docs-menu-id.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки Choosing the State Structure, розділ Avoid duplication in state. Прибрано лише export default.
const initialItems = [
  { title: 'pretzels', id: 0 },
  { title: 'crispy seaweed', id: 1 },
  { title: 'granola bar', id: 2 },
];

function Menu() {
  const [items, setItems] = useState(initialItems);
  const [selectedId, setSelectedId] = useState(0);

  const selectedItem = items.find(item =>
    item.id === selectedId
  );

  function handleItemChange(id, e) {
    setItems(items.map(item => {
      if (item.id === id) {
        return {
          ...item,
          title: e.target.value,
        };
      } else {
        return item;
      }
    }));
  }

  return (
    <>
      <h2>What's your travel snack?</h2>
      <ul>
        {items.map((item, index) => (
          <li key={item.id}>
            <input
              value={item.title}
              onChange={e => {
                handleItemChange(item.id, e)
              }}
            />
            {' '}
            <button onClick={() => {
              setSelectedId(item.id);
            }}>Choose</button>
          </li>
        ))}
      </ul>
      <p>You picked {selectedItem.title}.</p>
    </>
  );
}

test('номер обраного', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Menu />)
  console.log('спочатку:', screen.getByRole('paragraph').textContent)
  await user.type(screen.getAllByRole('textbox')[0], ' sticks')
  console.log('після правки назви:', screen.getByRole('paragraph').textContent)
})
```

```text
спочатку: You picked pretzels.
після правки назви: You picked pretzels sticks.
```

Тепер абзац показує нову назву, хоча обробник правки назви не змінився.

**Навіщо це вам.** Так само влаштовано дошку `MenuBoard` і функції над `Menu` у практиці цієї частини. Перевірте, що
розумієте, чому редагування оновлює напис без жодного додаткового рядка.

### `Avoid deeply nested state`

Це найдовший розділ. План подорожі складається з планет, континентів і країн, записаних вкладеними масивами
`childPlaces`. Щоб видалити місце, треба скопіювати кожного предка, і глава показує, наскільки це громіздко. Потім
вона переписує дані плоско: кожне місце лежить у таблиці за номером і зберігає лише `childIds`. Функція
`handleComplete` оновлює рівно два об'єкти: батька й саму таблицю.

**Незнайомі слова.** Слово `normalized` означає нормалізований, тобто той самий плоский запис. Слово `ephemeral`
означає недовговічний. Глава вживає його в реченні про те, що недовговічний стан інтерфейсу, наприклад чи наведено
вказівник, можна покласти в дочірній компонент.

**Навіщо це вам.** У вашому завданні дерева немає: список покупок є плоским від початку. Цей розділ потрібен, щоб
розуміти дослід із теорії дня й майбутні сховища стану.

**`Improving memory usage`.** Згорнутий блок помічає, що видалений запис лишився в таблиці, і прибирає його разом із
нащадками рекурсією. Для цього використано бібліотеку Immer через хук `useImmer`. Лекція «Об'єкти й масиви в стані»
вже пояснила, що таке Immer. Лекція цього дня показує той самий обхід без бібліотеки.

### `Recap`

Цей розділ і вправи після нього стоять на сторінці
[react.dev/learn/choosing-the-state-structure](https://react.dev/learn/choosing-the-state-structure).

Підсумок повторює правила й додає одне нове речення: для вибору зберігайте `id` або індекс, а не сам об'єкт. Лекція
цього дня показує, чому індекс працює лише в незмінному порядку.

### `Challenges`

У кожному описі нижче названо й думку розв'язку. Якщо хочете розв'язати вправу самі, спершу відкрийте її на сторінці, а
опис прочитайте після спроби.

- **`Fix a component that's not updating`.** Компонент `Clock` копіює пропс `color` у стан, тому вибір у батька не
  діє. Це повторення блоку про дзеркалення. Спробуйте виправити самі, адже ця вправа найближча до пастки дня.
- **`Fix a broken packing list`.** Лічильники `packed` і `total` лежать окремо від списку й розходяться. Розв'язок
  обчислює їх із `items` у тілі компонента.
- **`Fix the disappearing selection`.** Стан `highlightedLetter` тримає об'єкт листа. Після позначення зірочкою лист
  стає новим об'єктом, порівняння `===` дає `false`, і підсвітка зникає. Розв'язок тримає `highlightedId`.
- **`Implement multiple selection`.** Один `selectedId` стає масивом `selectedIds`. Розв'язок показує й варіант
  із `Set`, де перевірка наявності не залежить від довжини, а масив чи `Set` копіюють перед зміною.

## Довідник `useState`, `Parameters`

**Де читати:** [react.dev/reference/react/useState#parameters](https://react.dev/reference/react/useState#parameters).

**Що це за текст.** Це сторінка довідника, а не глава для навчання. Вона описує параметри, результат і застереження,
тому її читають фрагментами.

**Якщо часу мало,** прочитайте лише абзац про `initialState`.

### `initialState`

Параметр є значенням, яке стан матиме спочатку. Воно може бути будь-якого типу, але для функції є особливе правило.
Ключове речення звучить так: «This argument is ignored after the initial render», тобто цей аргумент ігнорується після
першого рендеру. Це і є причина пастки дня.

Якщо передати функцію, React вважає її **ініціалізатором**: викликає її один раз без аргументів і зберігає результат.
Ця функція має бути чистою. Перевіримо різницю між викликом функції й передачею самої функції:

Файл `spa/src/lab/f1-d11/init-call.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/init-call.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'

let calls = 0
const make = () => { calls++; return 'x' }
function A() { const [v] = useState(make()); return <p>{v}</p> }
function B() { const [v] = useState(make); return <p>{v}</p> }

test('виклик проти передачі функції', () => {
  const a = render(<A />); a.rerender(<A />); a.rerender(<A />)
  console.log('useState(make()):', calls); calls = 0
  const b = render(<B />); b.rerender(<B />); b.rerender(<B />)
  console.log('useState(make):', calls)
})
```

```text
useState(make()): 3
useState(make): 1
```

У першому записі функція працює при кожному рендері, хоча результат використано лише один раз. Розбір читання до дня
«Об'єкти й масиви в стані» розглядав цей самий розділ `Avoiding recreating the initial state`.

### `Returns` і `Caveats`

Результатом є масив із двох значень: поточний стан і функція `set`. На першому рендері стан дорівнює `initialState`.
Застереження додають дві речі. Хук можна викликати лише на верхньому рівні компонента, про що казала лекція «Події й
стан». У суворому режимі React викликає ініціалізатор двічі, щоб виявити нечисті функції. Це легко побачити у файлі
`init-call.test.tsx`: обгорніть у ньому `<B />` у `<StrictMode>` (компонент імпортують із `react`) у всіх трьох місцях.
Тоді другий рядок виводу стане `useState(make): 2`. Обидва виклики припадають на перший показ, а наступні рендери нових
не додають.

## `You Might Not Need an Effect`

**Де читати:** [react.dev/learn/you-might-not-need-an-effect](https://react.dev/learn/you-might-not-need-an-effect).

**Що це за текст.** Це глава про випадки, де ефект лише заважає. Ефекти докладно вивчатимуть пізніші теми:
«Синхронізація ефектами» й «Коли ефект не потрібен». Сьогодні потрібні лише два розділи, і в них важлива думка про
обчислення під час рендеру, а не сам механізм ефектів. Лекція «Чистота й дерево» коротко пояснила, що ефект є
функцією, яку React запускає після оновлення екрана, і цього тут досить.

**Якщо часу мало,** прочитайте лише `Updating state based on props or state`.

### `Updating state based on props or state`

Форма має `firstName` і `lastName`, а `fullName` лежить у стані й оновлюється ефектом. Глава каже, що це неефективно:
рендер спершу виконується зі старим значенням, потім запускається ефект, і другий рендер показує нове. Рішення таке
саме, як у попередній главі: обчислити під час рендеру. Сторінка дає три причини: швидше, бо немає каскаду оновлень,
простіше, бо менше коду, і надійніше, бо змінні не можуть розійтися.

Слово `cascading` означає, що одне оновлення тягне за собою інше. Такий самий термін є в повідомленні правила лінту
`react-hooks/set-state-in-effect`, яке лекція цього дня показує запуском.

**Навіщо це вам.** Один із неправильних варіантів у практиці частини 1 записує повне ім'я через ефект. Екран тоді
правильний, але виконується зайвий рендер. Рецепт ловить цей варіант, рахуючи `useState`.

### `Caching expensive calculations`

Цей розділ не задано, але він відповідає на природне запитання: а якщо обчислення дороге? Хук `useMemo` запам'ятовує
результат і перераховує його лише тоді, коли змінилися вхідні дані. Врізка `How to tell if a calculation is
expensive?` радить заміряти час і каже: якщо набігає приблизно одна мілісекунда або більше, запам'ятовувати може мати
сенс. Цю тему вивчає фаза 2.

### `Adjusting some state when a prop changes`

Цей розділ стоїть на сторінці
[react.dev/learn/you-might-not-need-an-effect](https://react.dev/learn/you-might-not-need-an-effect).

Компонент `List` отримує пропс `items` і тримає `selection`. Коли список змінюється, вибір треба скинути. Глава
послідовно показує три варіанти. Спершу іде ефект, який дає зайвий рендер зі старим значенням. Далі іде зміна стану
під час рендеру зі збереженням попереднього пропса: цей варіант працює, але глава прямо каже, що він складний для
розуміння. Нарешті глава показує кращий варіант, і він нам знайомий: зберігати `selectedId`, а `selection` обчислювати
через `find`.

Така заміна змінює поведінку, і глава про це каже. Раніше вибір скидався при будь-якій зміні списку. Тепер обраний
елемент лишається обраним, поки він є у списку, а зникає, коли його видалено. Автори вважають цю поведінку кращою.

**Навіщо це вам.** Цей розділ пояснює, чому панель у вашому завданні правдива після видалення. Він також показує, що
`selectedId` прибирає цілий клас проблем, про які ви ще не думали.

## How to Design Programs, `5.8 Designing with Structures`

**Де читати:**
[htdp.org/2023-8-14/Book/part_one.html](https://htdp.org/2023-8-14/Book/part_one.html#%28part._sec~3adesignstructs%29),
частина перша, глава 5, розділ 8.

**Що це за текст.** Це невеликий розділ підручника про те, як рецепт працює зі структурами, тобто з об'єктами, де дані
зібрано в поля. Він написаний навчальною мовою BSL. Текст книжки тут не цитується, лише коротко переказується. У
картці дня книжка стоїть тому, що ваш тип `Menu` є такою структурою й рецепт дня спирається на цей шаблон.

**Якщо часу мало,** прочитайте опис першого й четвертого кроків.

### Перший крок: опис даних

Книжка каже, що структура потрібна, коли кілька шматків інформації разом описують одну річ. Кожній властивості
відповідає поле, а до опису варто додати приклади значень. Якщо приклад створити не вдається, то щось не так з описом.
Для вас це `Item` і `Menu` з готовими зразками `MENU` і `NOTHING`.

### Заголовок і приклади

Другий і третій кроки не змінилися: сигнатура, призначення й приклади. Якщо поле має обмежений перелік значень або
межі, книжка радить брати приклади на межах. Для `selectedId` це означає окремий приклад для `null`.

### Шаблон

Четвертий крок є головним. Функція над структурою зазвичай читає її поля, тому в шаблон додають вираз для кожного
поля, щоб не забути про нього. Частина виразів може не знадобитися в готовій функції. Для вас цей крок записано
коментарем із переліком вхідних даних: `menu.items`, `menu.selectedId`.

### Як це лягає на ваш код

Книжка не говорить про React, але її думка збігається з темою дня: те, що не описано в даних, не потрібно оновлювати.
Похідне значення в такому описі стає окремою функцією, яку ви перевіряєте прикладами без екрана. Вправи цього розділу
в книжці можна пропустити.

## Що ще трапляється в заготовці, але не задано в читанні

### `Array.prototype.find()`

**Де читати:** [MDN](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/find).

Метод викликає функцію для кожного елемента по порядку, повертає перший елемент, для якого функція повернула істинне
значення, і зупиняється. Якщо такого немає, метод повертає `undefined`. Тому в заготовці сказано повернути `null`,
коли нічого не знайдено. Лекція цього дня показує запис `?? null`.

### `rerender` у Testing Library

Лекція «Пропси й умовний рендер» вже використовувала цю функцію. `rerender` показує той самий компонент ще раз із
новими пропсами й не створює нового екземпляра. Тому стан компонента зберігається, і саме так видно пастку дня: пропс
новий, а стан старий.

### `aria-pressed`

**Де читати:**
[MDN](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Attributes/aria-pressed).

Цей атрибут каже технологіям допомоги, що кнопка працює як перемикач, і чи натиснута вона зараз. У заготовці
`MenuBoard` так позначено кнопку обраного пункту. Значення обчислюється зі стану, тож окремо його не зберігають. Тест
знаходить таку кнопку за роллю:

Файл `spa/src/lab/f1-d11/aria-pressed.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d11/aria-pressed.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

function C() {
  const [id, setId] = useState(1)
  return <>{[1, 2].map((n) => <button key={n} aria-pressed={n === id} onClick={() => setId(n)}>Обрати {n}</button>)}</>
}

test('aria-pressed', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<C />)
  console.log(screen.getByRole('button', { pressed: true }).textContent, screen.getByRole('button', { name: 'Обрати 1' }).outerHTML)
  await user.click(screen.getByRole('button', { name: 'Обрати 2' }))
  console.log(screen.getByRole('button', { pressed: true }).textContent, screen.getByRole('button', { name: 'Обрати 1' }).getAttribute('aria-pressed'))
})
```

```text
Обрати 1 <button aria-pressed="true">Обрати 1</button>
Обрати 2 false
```

Це вивід із jsdom. Як саме програма читання з екрана озвучує такий стан, тут не перевірялося, це описано на сторінці
MDN.

### Як рецепт рахує `useState`

Файл `recipe.test.tsx` читає текст ваших компонентів, прибирає коментарі й шукає `useState(` та `useState<`. Такий
підрахунок є простою текстовою перевіркою, а не аналізом коду. Лекція цього дня пояснює, чому мала кількість викликів
сама по собі не доводить, що стан правильний.

## Перевірте себе

**1. Які п'ять принципів перелічує глава й яка в них спільна мета?**

<details><summary>Відповідь</summary>

Об'єднувати пов'язане, уникати суперечностей, уникати надлишкового, уникати дублювання, уникати глибокої вкладеності.
Спільна мета полягає в тому, щоб стан було легко оновлювати, не роблячи помилок.

</details>

**2. Що відбувається, коли форма змінює `firstName`, а `fullName` обчислюється під час рендеру?**

<details><summary>Відповідь</summary>

Виклик `setFirstName` планує новий рендер. Під час нього `fullName` рахується заново вже з новим значенням, і окремо
оновлювати його не потрібно.

</details>

**3. Коли глава дозволяє покласти пропс у стан?**

<details><summary>Відповідь</summary>

Лише коли ви навмисно хочете ігнорувати подальші зміни цього пропса. Тоді пропс називають `initialColor` або
`defaultColor`, щоб цей намір було видно.

</details>

**4. Чому в плоскій таблиці видалення зачіпає лише два об'єкти і що стається із самим записом?**

<details><summary>Відповідь</summary>

Змінюється батько, у якого з `childIds` забрали номер, і таблиця, де лежить новий батько. Запис видаленого місця
лишається в таблиці й займає пам'ять, поки його не вилучити окремо.

</details>

**5. Чому в довіднику сказано, що аргумент `useState` ігнорується після першого рендеру, і що це означає для пропса?**

<details><summary>Відповідь</summary>

Аргумент задає лише початкове значення, а далі React показує те, що зберігає. Тому новий пропс не потрапить у стан,
поки ви самі не викличете `set`.

</details>

**6. Які три варіанти скидання вибору порівнює розділ `Adjusting some state when a prop changes`?**

<details><summary>Відповідь</summary>

Ефект, що дає зайвий рендер зі старим значенням. Зміну стану під час рендеру зі збереженням попереднього пропса, яка
працює, але важка для розуміння. І найкращий варіант: зберігати `selectedId` і обчислювати вибраний елемент через
`find`.

</details>

**7. Що додає в шаблон функції розділ `5.8` книжки?**

<details><summary>Відповідь</summary>

Вираз для кожного поля структури, щоб не забути про нього під час написання тіла. Частина виразів може не знадобитися.

</details>
