# Розбір читання. Фаза 1, день 9. Об'єкти й масиви в стані

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де в чужих текстах що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Читайте в такому порядку: спершу лекцію, потім `Updating Objects in State` і `Updating Arrays in State`. Далі
прочитайте короткий розділ довідника `useState` про екран, який не оновлюється. Сторінки MDN про `Object.freeze()`,
`sort()` і `toSorted()` потрібні як довідка, коли ви пишете функції дня. Розділ книжки читайте перед функцією
`deepFreeze`. Специфікацій у сьогоднішньому читанні немає.

Приклади в документації React написані на JavaScript у файлах `.js`, а ваш проєкт написано на TypeScript у файлах
`.tsx`. Приклади цього розбору запущено на React 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node, а
не в самому браузері.

Кожен приклад лежить у тій самій теці `spa/src/lab/f1-d09/`, що й приклади лекції, і запускається так само: над ним
стоїть команда, яку виконують із теки `spa`. Приклади зі сторінок документації лежать у файлах `.test.jsx`, тобто
лишаються на JavaScript, як на сторінці, і `tsc` їх не перевіряє. Код компонента ми переносимо майже без змін, а що
саме змінили, сказано в коментарі над кодом. Під компонентом стоїть тест, який набирає текст чи клацає замість людини,
а під кожним прикладом стоїть те, що надрукував запуск.

## `Updating Objects in State`

**Де читати:** [react.dev/learn/updating-objects-in-state](https://react.dev/learn/updating-objects-in-state).

**Що це за текст.** Це глава навчального розділу React про те, чому об'єкт у стані замінюють, а не змінюють, і як це
робити на будь-якій глибині. Глава містить вікна з кодом, які можна правити просто в браузері, згорнуті блоки з
додатковими думками й три вправи.

**Якщо часу мало,** прочитайте `What's a mutation?`, `Treat state as read-only`, `Updating a nested object` і
згорнутий блок `Why is mutating state not recommended in React?`.

### `What's a mutation?`

Глава спершу нагадує, що числа, рядки й логічні значення незмінні: коли стан переходить від `0` до `5`, саме число `0`
не змінюється. Об'єкт змінити технічно можна, і запис `position.x = 5` є мутацією. Головна думка розділу така:
технічно це можливо, але ставитися до об'єкта в стані треба так, ніби він незмінний, як число.

### `Treat state as read-only`

Приклад показує червону точку, яка має йти за вказівником миші, але стоїть на місці. Обробник `onPointerMove` пише
`position.x = e.clientX` і не викликає `set`. Глава пояснює, що код змінює об'єкт із попереднього рендеру, а React про
це не знає. Виправлений запис передає в `setPosition` новий об'єкт, і глава каже, що цей виклик означає дві речі:
замінити стан цим об'єктом і показати компонент знову.

**`Local mutation is fine`.** Згорнутий блок розрізняє дві ситуації, які виглядають однаково. Мутація наявного об'єкта
зі стану є проблемою. Мутація об'єкта, який ви щойно створили в цьому ж обробнику, цілком нормальна, бо на нього ще
ніхто не посилається. Глава називає це локальною мутацією.

**Навіщо це вам.** Цей блок пояснює, чому в тому самому дні `sort` заборонений для стану й дозволений для копії.

### `Copying objects with the spread syntax`

Приклад показує форму з трьома полями: ім'я, прізвище й пошта. Кожен обробник мутує об'єкт, тому поля не працюють.
Тест набирає літеру `X` у поле `First name`:

Файл `spa/src/lab/f1-d09/docs-form-mutate.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d09/docs-form-mutate.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки Updating Objects in State, розділ Copying objects with the spread syntax. Прибрано лише export default.
function Form() {
  const [person, setPerson] = useState({
    firstName: 'Barbara',
    lastName: 'Hepworth',
    email: 'bhepworth@sculpture.com'
  });

  function handleFirstNameChange(e) {
    person.firstName = e.target.value;
  }

  function handleLastNameChange(e) {
    person.lastName = e.target.value;
  }

  function handleEmailChange(e) {
    person.email = e.target.value;
  }

  return (
    <>
      <label>
        First name:
        <input
          value={person.firstName}
          onChange={handleFirstNameChange}
        />
      </label>
      <label>
        Last name:
        <input
          value={person.lastName}
          onChange={handleLastNameChange}
        />
      </label>
      <label>
        Email:
        <input
          value={person.email}
          onChange={handleEmailChange}
        />
      </label>
      <p>
        {person.firstName}{' '}
        {person.lastName}{' '}
        ({person.email})
      </p>
    </>
  );
}

test('Form з мутацією', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Form />)
  const first = screen.getByLabelText('First name:')
  await user.type(first, 'X')
  console.log('у полі:', first.value)
  console.log('в абзаці:', screen.getByRole('paragraph').textContent)
})
```

```text
у полі: Barbara
в абзаці: Barbara Hepworth (bhepworth@sculpture.com)
```

Ні поле, ні абзац літери не показали. Обробник змінив `person.firstName`, але не викликав `set`, тому React не показав
компонент знову. Значення поля задає стан, тому React повернув у поле те, що лежить у стані з останнього рендеру.

Глава спершу переписує всі поля вручну, а потім показує скорочення `{ ...person, firstName: e.target.value }`. Ось той
самий тест на виправленому прикладі:

Файл `spa/src/lab/f1-d09/docs-form-spread.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d09/docs-form-spread.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки Updating Objects in State, розділ Copying objects with the spread syntax. Прибрано лише export default.
function Form() {
  const [person, setPerson] = useState({
    firstName: 'Barbara',
    lastName: 'Hepworth',
    email: 'bhepworth@sculpture.com'
  });

  function handleFirstNameChange(e) {
    setPerson({
      ...person,
      firstName: e.target.value
    });
  }

  function handleLastNameChange(e) {
    setPerson({
      ...person,
      lastName: e.target.value
    });
  }

  function handleEmailChange(e) {
    setPerson({
      ...person,
      email: e.target.value
    });
  }

  return (
    <>
      <label>
        First name:
        <input
          value={person.firstName}
          onChange={handleFirstNameChange}
        />
      </label>
      <label>
        Last name:
        <input
          value={person.lastName}
          onChange={handleLastNameChange}
        />
      </label>
      <label>
        Email:
        <input
          value={person.email}
          onChange={handleEmailChange}
        />
      </label>
      <p>
        {person.firstName}{' '}
        {person.lastName}{' '}
        ({person.email})
      </p>
    </>
  );
}

test('Form із розгортанням', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Form />)
  const first = screen.getByLabelText('First name:')
  await user.type(first, 'X')
  console.log('у полі:', first.value)
  console.log('в абзаці:', screen.getByRole('paragraph').textContent)
})
```

```text
у полі: BarbaraX
в абзаці: BarbaraX Hepworth (bhepworth@sculpture.com)
```

Тепер літера з'явилася і в полі, і в абзаці, а прізвище й пошта лишилися на місці.

Наприкінці цього розділу на сторінці React є речення, на якому тримається наступний розділ: розгортання копіює лише один рівень, а тому швидке,
але для вкладеного поля його доведеться вжити кілька разів.

**`Using a single event handler for multiple fields`.** Згорнутий блок показує **обчислюване ім'я поля**, тобто запис
`[вираз]: значення` в об'єкті, де назву поля дає вираз. Один обробник обслуговує всі поля, якщо кожне поле має атрибут
`name`. Тип `ChangeEvent<HTMLInputElement>` у прикладі нижче описує подію зміни поля `<input>`, і його імпортують із
`react`:

Файл `spa/src/lab/f1-d09/form-name.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d09/form-name.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState, type ChangeEvent } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

function Form() {
  const [person, setPerson] = useState({ first: 'Оля', last: 'Коваль' })
  function handleChange(e: ChangeEvent<HTMLInputElement>) {
    setPerson({ ...person, [e.target.name]: e.target.value })
  }
  return (
    <>
      <label>Ім'я<input name="first" value={person.first} onChange={handleChange} /></label>
      <label>Прізвище<input name="last" value={person.last} onChange={handleChange} /></label>
      <p>{person.first} {person.last}</p>
    </>
  )
}

test('один обробник для двох полів', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Form />)
  await user.clear(screen.getByLabelText('Прізвище'))
  await user.type(screen.getByLabelText('Прізвище'), 'Бондар')
  console.log(screen.getByRole('paragraph').textContent)
})
```

```text
Оля Бондар
```

Тест очистив поле «Прізвище» і набрав «Бондар». Ім'я в абзаці збереглося, отже, обробник змінив лише те поле, чий
атрибут `name` прийшов разом із подією. Сьогодні цей запис не потрібен, бо поле у вашому редакторі одне.

### `Updating a nested object`

Приклад бере людину з вкладеним об'єктом `artwork`, у якого є назва, місто й картинка. Глава показує два записи однієї
зміни. Перший будує зміну в два кроки через проміжні змінні `nextArtwork` і `nextPerson`. Другий записує все одним
виразом. Обидва правильні, і глава визнає, що це довго, але працює. Ось кінцевий приклад розділу. Тест стирає місто й
набирає `Paris`:

Файл `spa/src/lab/f1-d09/docs-nested.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d09/docs-nested.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки Updating Objects in State, розділ Updating a nested object. Прибрано лише export default.
function Form() {
  const [person, setPerson] = useState({
    name: 'Niki de Saint Phalle',
    artwork: {
      title: 'Blue Nana',
      city: 'Hamburg',
      image: 'https://react.dev/images/docs/scientists/Sd1AgUOm.jpg',
    }
  });

  function handleNameChange(e) {
    setPerson({
      ...person,
      name: e.target.value
    });
  }

  function handleTitleChange(e) {
    setPerson({
      ...person,
      artwork: {
        ...person.artwork,
        title: e.target.value
      }
    });
  }

  function handleCityChange(e) {
    setPerson({
      ...person,
      artwork: {
        ...person.artwork,
        city: e.target.value
      }
    });
  }

  function handleImageChange(e) {
    setPerson({
      ...person,
      artwork: {
        ...person.artwork,
        image: e.target.value
      }
    });
  }

  return (
    <>
      <label>
        Name:
        <input
          value={person.name}
          onChange={handleNameChange}
        />
      </label>
      <label>
        Title:
        <input
          value={person.artwork.title}
          onChange={handleTitleChange}
        />
      </label>
      <label>
        City:
        <input
          value={person.artwork.city}
          onChange={handleCityChange}
        />
      </label>
      <label>
        Image:
        <input
          value={person.artwork.image}
          onChange={handleImageChange}
        />
      </label>
      <p>
        <i>{person.artwork.title}</i>
        {' by '}
        {person.name}
        <br />
        (located in {person.artwork.city})
      </p>
      <img
        src={person.artwork.image}
        alt={person.artwork.title}
      />
    </>
  );
}

test('Form із вкладеним об\'єктом', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Form />)
  const city = screen.getByLabelText('City:')
  await user.clear(city)
  await user.type(city, 'Paris')
  console.log('в абзаці:', screen.getByRole('paragraph').textContent)
})
```

```text
в абзаці: Blue Nana by Niki de Saint Phalle(located in Paris)
```

Місто змінилося, а назва й ім'я лишилися. Між іменем і дужкою немає пробілу, бо там стоїть елемент `<br />`, тобто
перенесення рядка, а властивість `textContent` збирає лише текст.

**`Objects are not really nested`.** Варто прочитати цей блок повністю, бо він прибирає основне непорозуміння. Глава
каже, що вкладеність існує лише в записі коду. Під час роботи програми це два окремі об'єкти, і один посилається на
другий. Тому третій об'єкт може посилатися на той самий `artwork`, і зміна через нього буде видна через усі посилання.

**Навіщо це вам.** Це той самий запис, який потрібен у функції про місто користувача, адже місто лежить у вкладеній
адресі.

### `Write concise update logic with Immer`

**Immer** є бібліотекою, яка дає писати присвоєння, а копії робить сама. Глава спершу радить подумати про плоский
стан, а Immer пропонує для випадку, коли структуру стану міняти не хочете. Вона пояснює, що об'єкт `draft` є
**проксі** (Proxy), тобто об'єктом, який перехоплює звернення до себе й записує, що з ним зробили. За цим записом
Immer будує новий об'єкт. Для компонентів глава пропонує пакет `use-immer` і хук `useImmer`. У файлі `package.json`
прикладу вказано старі версії цих пакетів, тому для власного проєкту версії беріть із реєстру npm, а не з прикладу.

Сьогодні ми цей пакет не ставимо, і маршрут його не вимагає.

### `Why is mutating state not recommended in React?`

Згорнутий блок наводить п'ять причин, і лекція пояснює кожну в таблиці. Дві з них варто прочитати в оригіналі уважно.
`Optimizations` каже, що якщо стан ніколи не мутують, то перевірка `prevObj === obj` доводить, що всередині нічого не
змінилося. `Requirement Changes` каже, що кнопка скасування й історія змін прості лише за відсутності мутацій, і що
додати їх пізніше до коду, який мутує стан, важко. Останній абзац зауважує, що на практиці мутація часто «минає без
наслідків», але команда React просить так не робити.

### `Recap` і `Challenges`

`Recap` варто перечитати наприкінці. Важливі два рядки: мутація не запускає рендер і змінює стан у знімках попередніх
рендерів, а для вкладеного об'єкта треба робити копії від місця зміни вгору.

| Вправа | Що вона тренує | Чи робити сьогодні |
|--------|----------------|--------------------|
| `Fix incorrect state updates` | рахунок не зростає, а після редагування імені раптом стає правильним | так, це той самий ефект, що й на початку лекції |
| `Find and fix the mutation` | фон стрибає, бо мутація зіпсувала константу `initialPosition` | так, це дуже типовий випадок |
| `Update an object with Immer` | те саме через Immer | ні, Immer сьогодні не ставимо |

## `Updating Arrays in State`

**Де читати:** [react.dev/learn/updating-arrays-in-state](https://react.dev/learn/updating-arrays-in-state).

**Що це за текст.** Це наступна глава тієї самої частини документації. Вона застосовує те саме правило до масивів і
дає окремий приклад на кожну дію.

**Якщо часу мало,** прочитайте таблицю в `Updating arrays without mutation`, застереження про `slice` і `splice`, а
також `Updating objects inside arrays`.

### `Updating arrays without mutation`

Розділ каже, що масив є різновидом об'єкта, тому він теж лише для читання: не можна писати `arr[0] = 'bird'` і не
можна викликати методи, які змінюють сам масив. Далі йде таблиця, заради якої варто відкрити цю сторінку. Ліва колонка перелічує те,
чого слід уникати, а права те, що вживати.

| Дія | Уникати | Вживати |
|-----|---------|---------|
| додавання | `push`, `unshift` | `concat`, розгортання `[...arr]` |
| видалення | `pop`, `shift`, `splice` | `filter`, `slice` |
| заміна | `splice`, присвоєння `arr[i] = ...` | `map` |
| сортування | `reverse`, `sort` | спершу скопіювати масив |

Застереження `Pitfall` просить не плутати `slice` і `splice`: перший копіює частину масиву, другий змінює сам масив.
Сторінка не згадує `toSorted`, `toReversed`, `toSpliced` і `with`, хоча вони підходять до правої колонки. Про них
розповідала лекція «Масиви й об'єкти функційно».

### `Adding to an array`

Приклад зі списком скульпторів спершу показує неправильний `push`. Тест набирає ім'я й клацає `Add`:

Файл `spa/src/lab/f1-d09/docs-push.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d09/docs-push.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки Updating Arrays in State, розділ Adding to an array. Прибрано лише export default.
let nextId = 0;

function List() {
  const [name, setName] = useState('');
  const [artists, setArtists] = useState([]);

  return (
    <>
      <h1>Inspiring sculptors:</h1>
      <input
        value={name}
        onChange={e => setName(e.target.value)}
      />
      <button onClick={() => {
        artists.push({
          id: nextId++,
          name: name,
        });
      }}>Add</button>
      <ul>
        {artists.map(artist => (
          <li key={artist.id}>{artist.name}</li>
        ))}
      </ul>
    </>
  );
}

test('List із push', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<List />)
  await user.type(screen.getByRole('textbox'), 'Ada')
  await user.click(screen.getByRole('button', { name: 'Add' }))
  console.log('рядків у списку:', screen.queryAllByRole('listitem').length)
})
```

```text
рядків у списку: 0
```

Список лишився порожнім. Метод `push` дописав скульптора в масив, але `set` ніхто не викликав, тому компонент не
показано знову. Потім сторінка показує запис із розгортанням, і той самий тест дає один рядок:

Файл `spa/src/lab/f1-d09/docs-spread.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d09/docs-spread.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки Updating Arrays in State, розділ Adding to an array. Прибрано лише export default.
let nextId = 0;

function List() {
  const [name, setName] = useState('');
  const [artists, setArtists] = useState([]);

  return (
    <>
      <h1>Inspiring sculptors:</h1>
      <input
        value={name}
        onChange={e => setName(e.target.value)}
      />
      <button onClick={() => {
        setArtists([
          ...artists,
          { id: nextId++, name: name }
        ]);
      }}>Add</button>
      <ul>
        {artists.map(artist => (
          <li key={artist.id}>{artist.name}</li>
        ))}
      </ul>
    </>
  );
}

test('List із розгортанням', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<List />)
  await user.type(screen.getByRole('textbox'), 'Ada')
  await user.click(screen.getByRole('button', { name: 'Add' }))
  console.log('рядків у списку:', screen.queryAllByRole('listitem').length)
  console.log(screen.getAllByRole('listitem').map((li) => li.textContent))
})
```

```text
рядків у списку: 1
[ 'Ada' ]
```

Той самий запис додає і на початок списку, якщо поставити новий елемент перед `...artists`.

Зверніть увагу на дрібницю в прикладі: сторінка створює `id` змінною `nextId++` поза компонентом. У практиці дня
функція `nextTask` рахує `id` інакше, як найбільший у списку плюс один. Обидва способи дають `id`, якого немає серед
наявних задач.

### `Removing from an array`

Видалити означає створити масив без цього елемента. Сторінка читає запис `artists.filter(a => a.id !== artist.id)`
так: створити масив із тих елементів, чий `id` відрізняється. Тут вона також прямо каже, що `filter` не змінює
початковий масив.

### `Transforming an array`

Метод `map` створює новий масив, а передана функція вирішує, що робити з кожним елементом. Приклад рухає вниз лише
кола, а квадрат лишає на місці, повертаючи для кіл новий об'єкт, а для квадрата той самий.

### `Replacing items in an array`

Заміна є окремим випадком `map`. Функція отримує другим аргументом індекс і за ним вирішує, чи повертати старий
елемент, чи новий. У вашій практиці зручніше порівнювати `id`.

### `Inserting into an array`

Вставка в довільне місце складається з трьох частин у новому масиві: зріз до позиції, новий елемент і зріз від
позиції. Приклад завжди вставляє на позицію `1`. Тест набирає ім'я й клацає `Insert`:

Файл `spa/src/lab/f1-d09/docs-insert.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d09/docs-insert.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки Updating Arrays in State, розділ Inserting into an array. Прибрано лише export default.
let nextId = 3;
const initialArtists = [
  { id: 0, name: 'Marta Colvin Andrade' },
  { id: 1, name: 'Lamidi Olonade Fakeye'},
  { id: 2, name: 'Louise Nevelson'},
];

function List() {
  const [name, setName] = useState('');
  const [artists, setArtists] = useState(
    initialArtists
  );

  function handleClick() {
    const insertAt = 1; // Could be any index
    const nextArtists = [
      // Items before the insertion point:
      ...artists.slice(0, insertAt),
      // New item:
      { id: nextId++, name: name },
      // Items after the insertion point:
      ...artists.slice(insertAt)
    ];
    setArtists(nextArtists);
    setName('');
  }

  return (
    <>
      <h1>Inspiring sculptors:</h1>
      <input
        value={name}
        onChange={e => setName(e.target.value)}
      />
      <button onClick={handleClick}>
        Insert
      </button>
      <ul>
        {artists.map(artist => (
          <li key={artist.id}>{artist.name}</li>
        ))}
      </ul>
    </>
  );
}

test('List із вставкою', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<List />)
  await user.type(screen.getByRole('textbox'), 'Ada')
  await user.click(screen.getByRole('button', { name: 'Insert' }))
  console.log(screen.getAllByRole('listitem').map((li) => li.textContent))
  console.log('поле після вставки:', JSON.stringify(screen.getByRole('textbox').value))
})
```

```text
[
  'Marta Colvin Andrade',
  'Ada',
  'Lamidi Olonade Fakeye',
  'Louise Nevelson'
]
поле після вставки: ""
```

Новий рядок став другим, а поле спорожніло, бо обробник після вставки викликає `setName('')`. Сторінка не каже, що
буде з позицією поза межами. Лекція показує запуском, що занадто велика позиція дає вставку в кінець, а від'ємна
рахується від кінця.

### `Making other changes to an array`

Є дії, які розгортання, `map` і `filter` самі не вміють, наприклад оборот і сортування. Тому сторінка радить спершу
скопіювати масив, а вже копію змінювати. Це той самий випадок локальної мутації.

Далі йде найважливіше застереження сторінки: навіть зі скопійованого масиву не можна змінювати елементи, бо копія
містить ті самі об'єкти. Приклад із `nextList[0].seen = true` показує цю помилку й пояснює: `nextList` і `list` є
різними масивами, а `nextList[0]` і `list[0]` є тим самим об'єктом.

### `Updating objects inside arrays`

Сторінка повторює думку про вкладеність: об'єкт не лежить усередині масиву, а масив лише посилається на нього. Приклад
має два списки творів мистецтва з однаковим початковим станом, і позначка «бачив» в одному списку з'являється в
другому. Тест клацає поле `Big Bellies` лише в першому списку, а потім друкує по рядку на кожен список. Знак `✓`
означає позначене поле, а крапка непозначене:

Файл `spa/src/lab/f1-d09/docs-bucket-mutate.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d09/docs-bucket-mutate.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки Updating Arrays in State, розділ Updating objects inside arrays. Прибрано лише export default.
let nextId = 3;
const initialList = [
  { id: 0, title: 'Big Bellies', seen: false },
  { id: 1, title: 'Lunar Landscape', seen: false },
  { id: 2, title: 'Terracotta Army', seen: true },
];

function BucketList() {
  const [myList, setMyList] = useState(initialList);
  const [yourList, setYourList] = useState(
    initialList
  );

  function handleToggleMyList(artworkId, nextSeen) {
    const myNextList = [...myList];
    const artwork = myNextList.find(
      a => a.id === artworkId
    );
    artwork.seen = nextSeen;
    setMyList(myNextList);
  }

  function handleToggleYourList(artworkId, nextSeen) {
    const yourNextList = [...yourList];
    const artwork = yourNextList.find(
      a => a.id === artworkId
    );
    artwork.seen = nextSeen;
    setYourList(yourNextList);
  }

  return (
    <>
      <h1>Art Bucket List</h1>
      <h2>My list of art to see:</h2>
      <ItemList
        artworks={myList}
        onToggle={handleToggleMyList} />
      <h2>Your list of art to see:</h2>
      <ItemList
        artworks={yourList}
        onToggle={handleToggleYourList} />
    </>
  );
}

function ItemList({ artworks, onToggle }) {
  return (
    <ul>
      {artworks.map(artwork => (
        <li key={artwork.id}>
          <label>
            <input
              type="checkbox"
              checked={artwork.seen}
              onChange={e => {
                onToggle(
                  artwork.id,
                  e.target.checked
                );
              }}
            />
            {artwork.title}
          </label>
        </li>
      ))}
    </ul>
  );
}

test('BucketList з мутацією', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<BucketList />)
  const [mine] = screen.getAllByRole('list') // перший список на сторінці мій
  await user.click(within(mine).getByLabelText('Big Bellies'))
  for (const list of screen.getAllByRole('list')) {
    console.log(within(list).getAllByRole('checkbox').map((box) => (box.checked ? '✓' : '·')).join(' '))
  }
})
```

```text
✓ · ✓
✓ · ✓
```

Обидва рядки однакові: позначка з'явилася і в другому списку, хоча його обробник ніхто не викликав. Потім сторінка
замінює `find` і присвоєння на `map` з новим об'єктом, і той самий тест показує, що другий список лишився без змін:

Файл `spa/src/lab/f1-d09/docs-bucket-map.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d09/docs-bucket-map.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято зі сторінки Updating Arrays in State, розділ Updating objects inside arrays. Прибрано лише export default.
let nextId = 3;
const initialList = [
  { id: 0, title: 'Big Bellies', seen: false },
  { id: 1, title: 'Lunar Landscape', seen: false },
  { id: 2, title: 'Terracotta Army', seen: true },
];

function BucketList() {
  const [myList, setMyList] = useState(initialList);
  const [yourList, setYourList] = useState(
    initialList
  );

  function handleToggleMyList(artworkId, nextSeen) {
    setMyList(myList.map(artwork => {
      if (artwork.id === artworkId) {
        // Create a *new* object with changes
        return { ...artwork, seen: nextSeen };
      } else {
        // No changes
        return artwork;
      }
    }));
  }

  function handleToggleYourList(artworkId, nextSeen) {
    setYourList(yourList.map(artwork => {
      if (artwork.id === artworkId) {
        // Create a *new* object with changes
        return { ...artwork, seen: nextSeen };
      } else {
        // No changes
        return artwork;
      }
    }));
  }

  return (
    <>
      <h1>Art Bucket List</h1>
      <h2>My list of art to see:</h2>
      <ItemList
        artworks={myList}
        onToggle={handleToggleMyList} />
      <h2>Your list of art to see:</h2>
      <ItemList
        artworks={yourList}
        onToggle={handleToggleYourList} />
    </>
  );
}

function ItemList({ artworks, onToggle }) {
  return (
    <ul>
      {artworks.map(artwork => (
        <li key={artwork.id}>
          <label>
            <input
              type="checkbox"
              checked={artwork.seen}
              onChange={e => {
                onToggle(
                  artwork.id,
                  e.target.checked
                );
              }}
            />
            {artwork.title}
          </label>
        </li>
      ))}
    </ul>
  );
}

test('BucketList із map', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<BucketList />)
  const [mine] = screen.getAllByRole('list') // перший список на сторінці мій
  await user.click(within(mine).getByLabelText('Big Bellies'))
  for (const list of screen.getAllByRole('list')) {
    console.log(within(list).getAllByRole('checkbox').map((box) => (box.checked ? '✓' : '·')).join(' '))
  }
})
```

```text
✓ · ✓
· · ✓
```

Лекція показує той самий ефект на плейлистах. Правило сформульовано одним реченням, і його варто запам'ятати:
копіювати треба від місця зміни й аж до верхнього рівня.

Наприкінці розділу сказано ще одну коротку формулу: змінювати слід лише об'єкти, які ви щойно створили.

### `Write concise update logic with Immer` і `Recap`

Цей розділ спершу радить не оновлювати стан глибше кількох рівнів, а потім показує той самий приклад через `useImmer`.
У Immer методи `push` і `pop` дозволені, бо вони застосовуються до чернетки, а не до справжнього стану.

### `Challenges`

| Вправа | Що вона тренує | Чи робити сьогодні |
|--------|----------------|--------------------|
| `Update an item in the shopping cart` | заміна елемента через `map` із новим об'єктом | так, це прямий тренажер |
| `Remove an item from the shopping cart` | заміна й видалення разом | так |
| `Fix the mutations using non-mutative methods` | усі дії зі списком справ без мутацій | так, це те саме, що у вашій дошці задач |
| `Fix the mutations using Immer` | те саме через Immer | ні |

**Навіщо це вам.** Функції, які ви напишете у файлі `tasks.ts`, повторюють рядки таблиці. Розділ
`Updating objects inside arrays` пояснює, навіщо в практиці потрібні приклади про те, що вхідний масив і задачі в
ньому лишилися такими, як були.

## Довідник `useState`: `I've updated the state, but the screen doesn't update`

**Де читати:**
[react.dev/reference/react/useState](https://react.dev/reference/react/useState#ive-updated-the-state-but-the-screen-doesnt-update).

**Що це за текст.** Це не навчальна глава, а довідник: точний опис функції, її застереження й розділ `Troubleshooting`
із типовими проблемами. Проблему з екраном, який не оновлюється, описано там коротко, тому прочитайте її повністю.

**Якщо часу мало,** досить розділу `I've updated the state, but the screen doesn't update` і пункту про `Object.is` у
застереженнях до функції `set`.

### `I've updated the state, but the screen doesn't update`

Розділ містить один абзац і два фрагменти коду. Він каже, що React ігнорує оновлення, якщо наступний стан дорівнює
попередньому за `Object.is`, і що зазвичай це трапляється, коли об'єкт або масив у стані змінили напряму. Неправильний
запис має дві позначки: `obj.x = 10` і `setObj(obj)`, причому про другий рядок сказано, що він не робить нічого.
Виправлення передає новий об'єкт із розгортанням.

### `Caveats` до функції `set`

Це окремий список. Зі сторінки вам сьогодні потрібні такі пункти.

- **Порівняння через `Object.is`.** Якщо нове значення збігається з поточним, React пропускає рендер компонента й
  дітей. Той самий пункт додає, що інколи React мусить викликати компонент, перш ніж пропустити дітей, але на ваш код
  це не має вплинути. У частині 1 лекція показує запуском, що саме тоді
  відбувається.
- **Оновлення для наступного рендеру.** Функція `set` не змінює змінну в поточному виклику. Про це йдеться в темі
  «Рендер, коміт і знімок стану».
- **`<StrictMode>`.** У режимі розробки React під `<StrictMode>` викликає оновлювач двічі, щоб виявити нечисті
  функції. Тому мутація в оновлювачі подвоюється; частина 2 лекції показала це запуском.

### `Updating objects and arrays in state`

Цей розділ довідника є коротким нагадуванням: у стані можна тримати об'єкти й масиви, але замінювати їх, а не
мутувати. Далі він містить чотири більші приклади: форму, вкладений об'єкт, список і Immer. Вони повторюють те, що ви
прочитали в главах.

### `Avoiding recreating the initial state`

Цей розділ пояснює запис, який ви побачите в заготовках цієї частини. React використовує початковий стан лише на
першому рендері, а вираз `useState(createInitialTodos())` усе одно обчислюється щоразу. Якщо передати саму функцію, а
не її результат, React викличе її один раз. Таку функцію сторінка називає **ініціалізатором**. Є застереження:
`useState(createInitialTodos)` передає функцію, а `useState(createInitialTodos())` передає результат її виклику.

У заготовці стоїть `useState(() => freezeInDev(initialUser))`. Це той самий ініціалізатор, лише обгорнутий стрілковою
функцією, бо йому треба передати аргумент. Лекція в частині 2 показує замір: за три рендери вираз без обгортки
обчислився тричі, а ініціалізатор один раз.

Сторінка додає, що в режимі розробки React може викликати ініціалізатор двічі, щоб перевірити його чистоту. Для
заморожування це небезпеки не становить, бо заморожений об'єкт можна заморозити ще раз, і нічого не зміниться.

## MDN: `Object.freeze()`

**Де читати:**
[developer.mozilla.org/.../Object/freeze](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Object/freeze).
Сервер цього матеріалу називається `mdn-docs`.

**Що це за текст.** Це довідкова сторінка MDN про функцію, яку ви вже зустрічали в лекції «Масиви й об'єкти
функційно».

**Якщо часу мало,** прочитайте другий абзац опису в `Description` і весь розділ `Deep freezing`.

### `Description`

Перший абзац пояснює заморожування через **дескриптори властивостей**, тобто службові прапорці кожного поля, які
кажуть, чи можна його змінювати й видаляти. Заморожування робить поля недоступними для запису й забороняє додавати
нові. Спроба це зробити закінчується або нічим, або `TypeError`, і другий варіант найчастіше трапляється в суворому
режимі. Запам'ятайте ще одне речення цього розділу: `freeze()` повертає той самий об'єкт, а не заморожену копію.

Абзаци про `TypedArray` і приватні елементи стосуються спеціальних випадків, і сьогодні їх можна пропустити.

### `Freezing arrays`

Приклад показує два випадки. Присвоєння `a[0] = 1` поза суворим режимом не дає помилки, а в суворому режимі кидає
`TypeError`. Виклик `a.push(2)` кидає `TypeError` завжди. Лекція «Масиви й об'єкти функційно» має таблицю всіх таких
випадків.

### Абзац `freeze is shallow`

Картка дня називає цей приклад окремо, але окремого заголовка в нього немає. Він стоїть наприкінці розділу `Freezing
arrays`, одразу після прикладу з масивом. Слово **shallow** означає «неглибокий», тобто заморожування стосується лише
одного рівня. Приклад заморожує `obj1`, а потім успішно записує в `obj1.internal.a`. Сторінка робить тут тонке
розрізнення: заморожений об'єкт незмінний сам, але необов'язково сталий, бо об'єкти, на які він посилається, можуть
змінюватися.

### `Deep freezing`

Розділ показує `employee`, у якого заморожено верхній рівень, але місто в адресі все одно можна змінити. Потім він дає
функцію глибокого заморожування, тобто заморожування кожного об'єкта на всіх рівнях, і застерігає: якщо об'єкт
посилається сам на себе, рекурсія ніколи не закінчиться. Для стану, побудованого з даних, це зазвичай не загроза, але
про неї варто пам'ятати.

Функція на сторінці MDN відрізняється від тієї, яку ви напишете в практиці цієї частини.

| | MDN | Практика дня |
|-|-----|--------------|
| як бере поля | `Reflect.ownKeys`, усі власні ключі, зокрема символи й неперелічувані | `Object.values`, лише значення звичайних перелічуваних полів |
| що робить із функціями | заморожує й заходить усередину | повертає як є |

Для стану з чисел, рядків, масивів і простих об'єктів різниці немає. Слід звернути увагу ще на порядок: MDN заморожує
вкладені значення раніше за сам об'єкт, і так само робитиме ваша функція.

**Навіщо це вам.** Розділ `Deep freezing` пояснює, навіщо в практиці потрібна окрема функція у файлі `freeze.ts`: сам
`Object.freeze` не доходить до вкладених даних. Розділ `Freezing arrays` показує, якою помилкою стане мутація масиву,
що раніше минала мовчки.

## MDN: `Array.prototype.sort()`

**Де читати:**
[developer.mozilla.org/.../Array/sort](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/sort).

**Що це за текст.** Це довідкова сторінка про метод, який лекція «Масиви й об'єкти функційно» вже докладно розбирала
разом із функцією порівняння. Сьогодні вам потрібні з неї лише дві речі.

**Якщо часу мало,** прочитайте `sort() returns the reference to the same array`.

### Перше речення сторінки

Сторінка каже, що метод сортує елементи масиву **in place**, тобто переставляє їх у самому цьому масиві, і повертає
посилання на нього ж. Тут же вона радить `toSorted()`, якщо початковий масив змінювати не можна.

### `sort() returns the reference to the same array`

Цей розділ описує пастку дня. Приклад присвоює результат `sort` новій змінній, змінює її й показує, що змінився початковий
масив, бо це той самий об'єкт. Далі сторінка пропонує два виправлення: `toSorted()` або копію через розгортання перед
викликом.

Файл `spa/src/lab/f1-d09/sort-same.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d09/sort-same.test.ts --disable-console-intercept`:

```ts
import { test } from 'vitest'

test('sort повертає той самий масив', () => {
  const months = ['бер', 'січ']
  const same = months.sort()
  console.log(same === months)
})
```

```text
true
```

Саме тому `setItems(items.sort())` не дає рендеру: у `set` приходить те саме посилання.

### `Sorting non-ASCII characters`

Цей розділ пояснює, навіщо функції `sortTasks` у практиці потрібна функція порівняння. Без неї `sort` порівнює рядки
за кодами символів, а не за абеткою. Для рядків не англійською сторінка радить `localeCompare`. Запуск на українських
словах показує різницю:

Файл `spa/src/lab/f1-d09/sort-uk.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d09/sort-uk.test.ts --disable-console-intercept`:

```ts
import { test } from 'vitest'

test('українська абетка', () => {
  const words = ['яблуко', 'ґанок', 'єнот', 'абетка', 'ірис', 'Білка']
  console.log('без функції:', [...words].sort().join(' '))
  console.log('localeCompare uk:', [...words].sort((a, b) => a.localeCompare(b, 'uk')).join(' '))
})
```

```text
без функції: Білка абетка яблуко єнот ірис ґанок
localeCompare uk: абетка Білка ґанок єнот ірис яблуко
```

Другий аргумент `'uk'` вибирає правила української абетки. Запуск виконано в Node 26. Результат залежить від даних про
мови в середовищі, але сучасні браузери теж мають такі дані: у Chrome 159 порядок слів вийшов той самий.

### `Sort stability`

**Стабільне** сортування лишає елементи з однаковим ключем у тому самому порядку, в якому вони були. Сторінка каже, що
стандарт вимагає цього з ECMAScript 2019. Для вас це означає, що дві задачі з однаковою назвою не поміняються місцями.

## MDN: `Array.prototype.toSorted()`

**Де читати:**
[developer.mozilla.org/.../Array/toSorted](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/toSorted).

**Що це за текст.** Коротка сторінка про копіювальну версію `sort`. Сторінка називає такий метод **copying method**,
тобто методом, що повертає новий масив і не змінює початковий.

**Якщо часу мало,** прочитайте вступ і приклад `Sorting an array`.

### `Sorting an array`

Приклад показує, що `months.toSorted()` повертає відсортований масив, а `months` лишається в старому порядку. Параметр
`compareFn` такий самий, як у `sort`, і докладно описаний на сторінці `sort()`.

### `Using toSorted() on sparse arrays` і `Calling toSorted() on non-array objects`

Обидва розділи описують рідкісні випадки: масиви з порожніми місцями й об'єкти, схожі на масив. Сьогодні їх можна
пропустити.

### Що сторінка не каже прямо

Метод з'явився в стандарті ES2023, тому TypeScript знає про нього лише тоді, коли в `tsconfig` увімкнено бібліотеку
ES2023. Шаблон проєкту `spa` її вмикає, а з бібліотекою ES2022 компілятор каже:

Файл `spa/src/lab/f1-d09/to-sorted.ts`:

```ts
const numbers = [3, 1, 2]
console.log(numbers.toSorted())
```

Команда нижче перевіряє лише цей файл і вмикає бібліотеку ES2022 разом із бібліотекою `dom`, у якій описано `console`.
Прапорець `--ignoreConfig` потрібен тому, що TypeScript 6.0 відмовляється перевіряти окремі файли, коли поруч лежить
`tsconfig.json`, і просить сказати явно, що налаштування з нього брати не треба. Запускають команду з теки `spa`:

```bash
npx tsc --noEmit --ignoreConfig --lib es2022,dom --pretty false src/lab/f1-d09/to-sorted.ts
```

```text
src/lab/f1-d09/to-sorted.ts(2,21): error TS2550: Property 'toSorted' does not exist on type 'number[]'. Do you need to change your target library? Try changing the 'lib' compiler option to 'es2023' or later.
```

Якщо замінити `es2022,dom` на `es2023,dom`, та сама команда помилок не знаходить.

Таблицю сумісності з браузерами дивіться внизу сторінки MDN. У Chrome 159 виклик `[3, 1, 2].toSorted()` повернув числа
за зростанням.

**Навіщо це вам.** Для функції `sortTasks` підходять обидва способи: зробити копію й сортувати її або викликати
`toSorted`. Практика описує перший, бо він прямо відповідає рядку таблиці React.

## How to Design Programs, `9 Designing with Self-Referential Data Definitions`

**Де читати:** [глава в книжці](https://htdp.org/2023-8-14/Book/part_two.html#%28part._ch~3adesign-lists%29). Сервер
цього матеріалу називається `htdp-book`.

**Що це за текст.** Це книжка How to Design Programs, друге видання, авторів Matthias Felleisen, Robert Bruce Findler,
Matthew Flatt і Shriram Krishnamurthi, видавництва MIT Press, 2018 року. Її приклади написано навчальною мовою BSL,
схожою на Lisp. Ця глава належить до другої частини книжки, де йдеться про дані довільного розміру. Розбір лише
коротко переказує її, а оригінал читайте за посиланням.

**Якщо часу мало,** прочитайте початок глави до першого прикладу, таблицю на рисунку 52 і зведену таблицю на рисунку
56.

### Що глава додає до знайомого рецепта

Книжка каже, що шість кроків рецепта не змінюються, а уточнюються. Нове стосується трьох місць: як зрозуміти, що
потрібен опис, який посилається сам на себе, як отримати з нього шаблон і як написати тіло. Підзаголовків усередині
основної частини немає, тому нижче вона поділена за кроками.

### Аналіз задачі

Якщо задача говорить про дані довільного розміру, потрібен **самопосилальний опис даних**, тобто такий, де один із
варіантів знову посилається на сам опис. Книжка ставить дві умови: варіантів має бути щонайменше два, і хоча б один
варіант не посилається на опис. Перевірити опис просто: створіть кілька прикладів даних, спершу з варіанта без
самопосилання, а потім більші, використовуючи попередній приклад. Якщо приклади створити не виходить, опис
неправильний.

Опис значення у файлі `freeze.ts` проходить цю перевірку. Варіант без самопосилання є примітивом, наприклад `5`, далі
можна взяти `[5]`, а потім `{ a: [5] }`.

### Заголовок і приклади

Сигнатура й заглушка не змінюються. Книжка наголошує: у призначенні пишіть, що функція обчислює, а не як вона
проходить дані. У файлі `freeze.ts` це рядок, який ви допишете над `deepFreeze` замість `TODO`, а тест
`recipe.test.tsx` із практики перевірить, що він там є.

Приклади мають кілька разів проходити через самопосилання. Книжка показує це на функції `how-many`, яка рахує рядки в
списку: порожній список дає 0, список з одним рядком дає 1, а список із двох рядків дає 2.

### Шаблон

Рисунок 52 подає гру в запитання й відповіді. Запитання таке: чи розрізняє опис кілька варіантів? Тоді шаблон містить
стільки гілок, скільки варіантів. Є ще запитання: чи є в описі самопосилання? Тоді шаблон містить **природну
рекурсію** (natural recursion), тобто виклик самої функції на вкладеній частині даних. Книжка малює це стрілкою:
стрілка в описі даних відповідає стрілці в шаблоні, і кількість стрілок має збігатися. Зведена таблиця каже це
коротко: один рекурсивний виклик на кожне самопосилання.

### Тіло функції

Рисунок 53 подає наступні запитання. Яка відповідь у гілці без рекурсії? Це підкажуть приклади. Що обчислює
рекурсивний виклик? Тут книжка дає пораду, яка варта запам'ятовування: припустіть, що функція вже працює так, як
написано в призначенні, і думайте лише про те, як поєднати її результат із рештою. Книжка сама називає таке припущення
кроком на довірі й каже, що він завжди спрацьовує.

Рисунки 54 і 55 дають запасний спосіб, якщо ви застрягли: розкладіть приклади в таблицю, де є вхід, значення кожного
виразу шаблону й потрібний результат, і шукайте закономірність.

### Як це лягає на ваш код

| У книжці | У `freeze.ts` |
|----------|---------------|
| список: порожній або пара з першого елемента й решти | значення: примітив або масив чи об'єкт із вкладеними значеннями |
| перевірка `empty?` | перевірка `typeof value !== "object" \|\| value === null` |
| `(first alos)` і `(rest alos)` | `Object.values(value)` |
| один рекурсивний виклик для `rest` | один виклик на кожне вкладене значення |

Є й відмінність. Приклади цієї глави стосуються списків, де самопосилання в кожному варіанті одне. Значення з багатьма
полями схоже радше на дерево, і книжка докладно доходить до таких даних у [главі 19 `The Poetry of
S-expressions`](https://htdp.org/2023-8-14/Book/part_four.html#%28part._ch~3apoetry-sexp%29). Правило лишається тим
самим: один виклик на кожне самопосилання. Читати главу 19 сьогодні необов'язково.

**Навіщо це вам.** Опис даних у `freeze.ts` готовий, і він підказує тіло `deepFreeze`. Коли не знаєте, що писати,
поверніться до опису й запитайте, який варіант зараз обробляєте. Лекція показує це на іншій функції над тими самими
даними.

## Що ще трапляється в заготовці, але не задано в читанні

Цих сторінок немає у списку «Читати», бо вам потрібно лише кілька рядків. Вони допоможуть зрозуміти приклади в
`examples.test.tsx`.

### `user.clear` і `user.type` у Testing Library

**Де читати:** [testing-library.com/docs/user-event/utility](https://testing-library.com/docs/user-event/utility).
Сервер цього матеріалу називається `testing-library-docs`.

Функція `clear` наводить фокус на поле, виділяє вміст і видаляє його. Функція `type` клацає по полю й набирає текст.
Набір відбувається по одному символу, тому обробник `onChange` спрацьовує на кожну літеру:

Файл `spa/src/lab/f1-d09/type-letters.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d09/type-letters.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

const changes: string[] = [] // значення поля на кожному виклику onChange

function City() {
  const [city, setCity] = useState('Київ')
  return <label>Місто<input value={city} onChange={(e) => { changes.push(e.target.value); setCity(e.target.value) }} /></label>
}

test('clear і type', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<City />)
  const field = screen.getByLabelText('Місто')
  await user.clear(field)
  await user.type(field, 'Рів')
  console.log(changes)
})
```

```text
[ '', 'Р', 'Рі', 'Рів' ]
```

Отже, кожна літера створює новий стан, і функція, яка будує новий об'єкт, спрацює кілька разів. Запит `getByLabelText`
знаходить поле за підписом, зокрема коли `<input>` лежить усередині `<label>`, як у прикладі вище.

### `import.meta.env.DEV` у Vite

**Де читати:** [vite.dev/guide/env-and-mode](https://vite.dev/guide/env-and-mode). Сервер цього матеріалу називається
`vite-docs`.

Сторінка каже, що поле `DEV` завжди протилежне полю `PROD`, а `PROD` істинне, коли застосунок працює з
`NODE_ENV='production'`. Лекція в частині 2 перевірила три випадки: у Vitest поле істинне, сервер розробки дописує
його в модуль, а зі збірки виклик заморожування зникає повністю.

### `toBe` і `toEqual` у Vitest

**Де читати:** [vitest.dev/api/expect](https://vitest.dev/api/expect). Сервер цього матеріалу називається
`vitest-docs`. Лекція «Проєкт: Vite, лінт, TypeScript» уже пояснила різницю: `toBe` порівнює так, як `Object.is`, а
`toEqual` порівнює вміст.

## Перевірте себе

**1. У чому різниця між мутацією, яку забороняє глава, і локальною мутацією, яку вона дозволяє?**

<details><summary>Відповідь</summary>

Заборонена мутація змінює об'єкт, який уже лежить у стані. Локальна змінює об'єкт, щойно створений у цьому ж
обробнику, на який іще ніхто не посилається.

</details>

**2. Що означає речення `Objects are not really nested` і який наслідок це має для зміни поля?**

<details><summary>Відповідь</summary>

Під час роботи програми вкладений об'єкт є окремим об'єктом, на який посилається поле. Тому те саме посилання може
мати й інший об'єкт, і зміна поля буде видна через усі посилання.

</details>

**3. Що сторінка `Updating Arrays in State` радить замість `sort`?**

<details><summary>Відповідь</summary>

Спершу скопіювати масив і вже копію сортувати. Те саме стосується `reverse`.

</details>

**4. Чому `nextList[0].seen = true` після `const nextList = [...list]` залишається мутацією стану?**

<details><summary>Відповідь</summary>

Масиви різні, а елементи в них ті самі, бо копіювання неглибоке. Запис змінює об'єкт, який лежить і в `list`.

</details>

**5. За яким правилом, згідно з довідником `useState`, React ігнорує оновлення?**

<details><summary>Відповідь</summary>

Якщо наступний стан дорівнює попередньому за `Object.is`. Для об'єктів це означає, що це той самий об'єкт.

</details>

**6. Чим `useState(makeList())` відрізняється від `useState(makeList)`?**

<details><summary>Відповідь</summary>

Перший запис викликає функцію на кожному рендері, а результат використовує лише на першому. Другий передає функцію як
ініціалізатор, і React викликає її один раз.

</details>

**7. Що означає `freeze is shallow` і яке рішення пропонує MDN?**

<details><summary>Відповідь</summary>

Заморожування діє лише на один рівень, тому вкладені об'єкти можна змінювати. Рішенням є глибоке заморожування:
рекурсивно заморозити кожне вкладене значення, якщо в об'єкті немає посилань на самого себе.

</details>

**8. Що каже книжка про кількість рекурсивних викликів у шаблоні?**

<details><summary>Відповідь</summary>

Один рекурсивний виклик на кожне самопосилання в описі даних. Для значення зі стану це означає один виклик на кожне
вкладене значення.

</details>
