# Розбір читання. Фаза 1, день 10. Стан як набір станів екрана

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де в чужих текстах що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Читайте в такому порядку: спершу лекцію, потім `Reacting to Input with State`. Далі прочитайте `Thinking in React`, бо
ця глава застосовує ту саму логіку до всього екрана. Розділи про TypeScript потрібні, коли ви пишете тип `Status` і
`switch`, а розділ книжки варто прочитати перед функціями дня. Специфікацій у сьогоднішньому читанні немає.

Приклади в документації React написані на JavaScript у файлах `.js`, а ваш проєкт написано на TypeScript у файлах
`.tsx`. Приклади цього розбору запущено на React 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node, а
типи перевірено компілятором `tsc` версії 6.0.

Кожен приклад лежить у тій самій теці `spa/src/lab/f1-d10/`, що й приклади лекції. Над файлом тесту стоїть команда,
яку виконують із теки `spa`, а під ним те, що надрукував запуск. Приклади зі сторінок документації лежать у файлах
`.test.jsx`, тобто лишаються на JavaScript, як на сторінці, і `tsc` їх не перевіряє. Код компонента ми переносимо
майже без змін, а що саме змінили, сказано в коментарі над кодом. Під компонентом стоїть тест, який набирає текст чи
клацає замість людини.

## `Reacting to Input with State`

**Де читати:** [react.dev/learn/reacting-to-input-with-state](https://react.dev/learn/reacting-to-input-with-state).

**Що це за текст.** Це глава навчального розділу React про те, як описувати компонент станами, а не командами. Вся
глава побудована на одному прикладі: форма-вікторина, де людина вводить відповідь, надсилає її й отримує результат. У
вашій практиці теж є вікторина, тож ви легко впізнаєте кроки. Глава містить вікна з кодом, які можна правити просто в
браузері, згорнуті блоки з додатковими думками й три вправи.

**Якщо часу мало,** прочитайте `Step 1`, `Step 4` і згорнутий блок `Displaying many visual states at once`.

### `How declarative UI compares to imperative`

Розділ починає з того, що форма має робити: кнопка вмикається, коли є текст, під час надсилання все вимикається й
показується індикатор, після успіху форма зникає, а після помилки знову вмикається. Далі глава показує ту саму
вікторину на чистому DOM, із функціями `hide`, `show`, `enable` і `disable`.

**Незнайомі слова.** Слово `imperative` означає «наказовий»: код наказує кожному елементу, що робити. Слово
`declarative` означає, що код описує результат. Глава пояснює різницю поїздкою. В імперативному варіанті ви диктуєте
водієві кожен поворот, у декларативному називаєте адресу таксисту. Адреса тут відповідає опису екрана, а повороти
відповідають діям над DOM.

**Навіщо це вам.** Цей код на DOM зручно прочитати, щоб побачити, скільки команд потрібно навіть для маленької форми.
Автори прямо кажуть, що такий код стає крихким, коли форма росте: кожен новий елемент може зламати логіку, яку вже
написано.

### `Thinking about UI declaratively`

Короткий розділ перелічує п'ять кроків, які йдуть далі. Запам'ятайте порядок: стани, потім причини змін, потім змінні,
потім чистка, а обробники в самому кінці. Звичка починати з обробників і є тим, від чого глава відучує.

### `Step 1: Identify your component's different visual states`

Глава згадує скінченні автомати, тобто модель зі станів і переходів, а поруч згадує дизайнерів, які малюють макет для
кожного стану. Для вікторини виходить п'ять станів: `Empty`, `Typing`, `Submitting`, `Success`, `Error`. Потім глава
пише компонент із пропсом `status`, який просто показує потрібний вигляд, і просить змінити значення пропса руками,
щоб побачити всі варіанти.

**Навіщо це вам.** Це перший пункт вашого завдання. П'ять станів вашої вікторини збігаються з цим переліком, а зразок
кожного стану в практиці лежить у масиві `ALL_STATUSES`.

**`Displaying many visual states at once`.** Цей згорнутий блок показує масив `statuses`, по якому `map` малює всі
форми поруч. Глава називає такі сторінки `living styleguides` або `storybooks`. Слово `styleguide` означає довідник
стилів, а `living` тут означає, що сторінка складається зі справжніх компонентів. За цим зразком ви в практиці зробите
компонент `StatusGallery`. Ось цей приклад у файлі тесту. Тест для кожної секції друкує заголовок, стан поля й кнопки та текст помилки:

Файл `spa/src/lab/f1-d10/docs-status-gallery.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d10/docs-status-gallery.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { render, screen } from '@testing-library/react'
import { test } from 'vitest'

// Код узято зі сторінки Reacting to Input with State, згорнутий блок Displaying many visual states at once. Файли
// Form.js і App.js зібрано в один, тому рядок import Form прибрано, а також прибрано export default.
function Form({ status }) {
  if (status === 'success') {
    return <h1>That's right!</h1>
  }
  return (
    <form>
      <textarea disabled={
        status === 'submitting'
      } />
      <br />
      <button disabled={
        status === 'empty' ||
        status === 'submitting'
      }>
        Submit
      </button>
      {status === 'error' &&
        <p className="Error">
          Good guess but a wrong answer. Try again!
        </p>
      }
    </form>
  );
}

let statuses = [
  'empty',
  'typing',
  'submitting',
  'success',
  'error',
];

function App() {
  return (
    <>
      {statuses.map(status => (
        <section key={status}>
          <h4>Form ({status}):</h4>
          <Form status={status} />
        </section>
      ))}
    </>
  );
}

test('усі стани форми поруч', () => {
  render(<App />)
  for (const section of document.querySelectorAll('section')) {
    const title = section.querySelector('h4').textContent
    const field = section.querySelector('textarea')
    const button = section.querySelector('button')
    const fieldText = field ? (field.disabled ? 'поле вимкнене' : 'поле увімкнене') : 'поля немає'
    const buttonText = button ? (button.disabled ? 'кнопка вимкнена' : 'кнопка увімкнена') : 'кнопки немає'
    const error = section.querySelector('.Error')?.textContent.trim() ?? '—'
    console.log(title.padEnd(19), fieldText.padEnd(15), '|', buttonText.padEnd(16), '|', error)
  }
})
```

```text
Form (empty):       поле увімкнене  | кнопка вимкнена  | —
Form (typing):      поле увімкнене  | кнопка увімкнена | —
Form (submitting):  поле вимкнене   | кнопка вимкнена  | —
Form (success):     поля немає      | кнопки немає     | —
Form (error):       поле увімкнене  | кнопка увімкнена | Good guess but a wrong answer. Try again!
```

Рядок `success` не має ні поля, ні кнопки, бо в цьому стані форма повертає лише заголовок `<h1>`.

### `Step 2: Determine what triggers those state changes`

Розділ ділить причини на `Human inputs` і `Computer inputs`. До першої групи належать клацання, набір тексту й перехід
за посиланням. До другої належать відповідь мережі, спрацювання таймера й завантаження картинки. В обох випадках треба
записати новий стан, щоб екран оновився.

Для форми глава дає чотири переходи й радить намалювати їх як кружечки зі стрілками. Це той самий перелік, який у вас
стане функцією `transition`.

### `Step 3: Represent the state in memory with useState`

Глава просить мати якомога менше рухомих частин і починає з двох обов'язкових змінних, `answer` і `error`. Вислів
`moving pieces` означає окремі змінні стану, які можуть змінюватися незалежно.

Далі глава навмисно пише поганий варіант із п'ятьма прапорцями й каже прямо, що перша ідея рідко буває найкращою. Цей
розділ не радить так писати, а дає відправну точку для наступного.

### `Step 4: Remove any non-essential state variables`

Це найважливіший розділ глави. Мета кроку полягає в тому, щоб стан не міг описувати екран, якого не повинно бути. Для
цього є три запитання.

| Запитання в главі | Що воно означає | Приклад у главі |
|-------------------|-----------------|-----------------|
| `Does this state cause a paradox?` | чи можливе поєднання, якого не можна показати | `isTyping` і `isSubmitting` разом: чотири поєднання, з них три осмислені |
| `Is the same information available in another state variable already?` | чи дублює змінна іншу | `isEmpty` і `isTyping` протилежні, а порожнечу дає `answer.length === 0` |
| `Can you get the same information from the inverse of another state variable?` | чи є змінна запереченням іншої | `isError` замінює перевірка `error !== null` |

Слово `inverse` означає «обернене». Після чистки глава лишає три змінні з семи: `answer`, `error` і `status`, причому
`status` набуває трьох значень. Стани `Empty` і `Error` окремих значень не отримали, бо їх можна обчислити.

Зверніть увагу на різницю з вашою практикою. У главі порожній стан обчислюється з `answer`, а помилка лежить у
`error`. У вас усе зібрано в одному полі `status`, а `empty` і `error` є окремими видами. Це не суперечність: глава
зупиняється на простому JavaScript, а TypeScript дає змогу описати точніше. Наступний згорнутий блок саме про це.

**`Eliminating "impossible" states with a reducer`.** Глава зізнається, що навіть три змінні лишають поєднання без
сенсу: наприклад, `error` не `null`, а `status` дорівнює `success`. Вона обіцяє виправити це об'єднанням стану в
редюсер, тобто функцію, яка рахує наступний стан. Цей прийом докладно вивчає тема «Редюсер», а ваша функція
`transition` уже має таку форму.

### `Step 5: Connect the event handlers to set state`

Глава пише повний компонент з обробниками `handleSubmit` і `handleTextareaChange`. Функція `submitForm` тут імітує
мережу таймером. Автори чесно кажуть, що код довший за імперативний варіант, але значно менш крихкий, бо новий стан не
ламає наявних. Ось цей компонент у файлі тесту. Тест спершу надсилає неправильну відповідь, а потім правильну. Функція
`submitForm` чекає півтори секунди справжнього часу, тому запуск займає кілька секунд:

Файл `spa/src/lab/f1-d10/docs-quiz.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d10/docs-quiz.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код узято зі сторінки Reacting to Input with State, розділ Step 5: Connect the event handlers to set state. Прибрано
// лише export default.
function Form() {
  const [answer, setAnswer] = useState('');
  const [error, setError] = useState(null);
  const [status, setStatus] = useState('typing');

  if (status === 'success') {
    return <h1>That's right!</h1>
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setStatus('submitting');
    try {
      await submitForm(answer);
      setStatus('success');
    } catch (err) {
      setStatus('typing');
      setError(err);
    }
  }

  function handleTextareaChange(e) {
    setAnswer(e.target.value);
  }

  return (
    <>
      <h2>City quiz</h2>
      <p>
        In which city is there a billboard that turns air into drinkable water?
      </p>
      <form onSubmit={handleSubmit}>
        <textarea
          value={answer}
          onChange={handleTextareaChange}
          disabled={status === 'submitting'}
        />
        <br />
        <button disabled={
          answer.length === 0 ||
          status === 'submitting'
        }>
          Submit
        </button>
        {error !== null &&
          <p className="Error">
            {error.message}
          </p>
        }
      </form>
    </>
  );
}

function submitForm(answer) {
  // Pretend it's hitting the network.
  return new Promise((resolve, reject) => {
    setTimeout(() => {
      let shouldError = answer.toLowerCase() !== 'lima'
      if (shouldError) {
        reject(new Error('Good guess but a wrong answer. Try again!'));
      } else {
        resolve();
      }
    }, 1500);
  });
}

// Функція submitForm чекає півтори секунди справжнього часу, тому тест чекає довше за звичайні п'ять секунд.
test('вікторина', { timeout: 10000 }, async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Form />)
  const field = screen.getByRole('textbox')
  await user.type(field, 'Kyiv')
  await user.click(screen.getByRole('button', { name: 'Submit' }))
  console.log('під час надсилання поле вимкнене:', field.disabled)
  const error = await screen.findByText(/wrong answer/, {}, { timeout: 3000 })
  console.log('після відповіді:', error.textContent.trim(), '| поле вимкнене:', field.disabled)
  await user.clear(field)
  await user.type(field, 'Lima')
  await user.click(screen.getByRole('button', { name: 'Submit' }))
  const heading = await screen.findByRole('heading', { level: 1 }, { timeout: 3000 })
  console.log('після правильної відповіді:', heading.textContent)
})
```

```text
під час надсилання поле вимкнене: true
після відповіді: Good guess but a wrong answer. Try again! | поле вимкнене: false
після правильної відповіді: That's right!
```

Під час надсилання поле вимкнене, бо `status` дорівнює `'submitting'`. Після відмови поле знову увімкнене, а під ним
стоїть текст з об'єкта помилки, який `submitForm` передала в `reject`.

Зверніть увагу на дві речі. Перше: у блоці `catch` обробник викликає і `setStatus('typing')`, і `setError(err)`, бо це
дві окремі змінні, а забути одну з них легко. Друге: приклад пише `setStatus('submitting')` без оновлювача, і це
працює, бо наступне значення не залежить від попереднього. У вас після `await` наступний стан залежить від поточного,
тому потрібен оновлювач. Причину пояснює лекція цього дня й лекція «Рендер, коміт і знімок стану».

### `Recap` і `Challenges`

Підсумок повторює п'ять кроків. Вправ три.

- **`Add and remove a CSS class`.** Клацання по картинці й по тлу мають перемикати класи. Один стан `isActive` керує
  двома назвами класів, а обробник на картинці викликає `e.stopPropagation()`, щоб клацання не дійшло до тла. Цей
  метод пояснено в лекції «DOM і події». Вправа має другий розв'язок із двома окремими деревами JSX і попередження:
  якщо вкладеність відрізняється, стан усередині скидається. Запуском це покаже частина 3 лекції, у розділі «Коли стан
  змінює форму розмітки».
- **`Profile editor`.** Форма перемикається між читанням і редагуванням. Повного імені в стані немає, бо його можна
  обчислити. Це зв'язок із наступним днем, «Структура стану».
- **`Refactor the imperative solution without React`.** Вправа просить переписати редактор без React, але зі станом у
  змінних. Її варто спробувати: ви самі напишете функцію `updateDOM`, яка робить із DOM те, що React робить за вас.

## `Thinking in React`

**Де читати:** [react.dev/learn/thinking-in-react](https://react.dev/learn/thinking-in-react).

**Що це за текст.** Це глава-огляд про те, як думати над цілим екраном: від макета до робочого компонента. Прикладом
служить таблиця товарів із пошуком і галочкою. На відміну від попередньої глави, тут немає форми з надсиланням і немає
станів очікування. Питання тут інше: які дані взагалі мають бути станом і де вони лежать.

**Якщо часу мало,** прочитайте `Step 3` і `Step 4`.

### `Start with the mockup`

Глава дає дані з API, тобто шість товарів двох категорій у форматі JSON, і макет дизайнера. Слово `mockup` означає
малюнок майбутнього екрана. Сказано також, що кроків буде п'ять.

### `Step 1: Break the UI into a component hierarchy`

Глава радить обводити кожен компонент на макеті й давати йому назву. Вона пропонує три погляди на цей поділ: як на
програмування, де компонент робить одну річ, як на CSS, де думають про селектори класів, і як на дизайн, де думають
про шари. У прикладі виходить п'ять компонентів і дерево вкладеності.

**Навіщо це вам.** Лекція «Компоненти й модулі» вже пояснила, що таке компонент. Цей розділ додає практичну пораду:
якщо дані й макет добре збігаються, компоненти часто відповідають шматкам моделі даних.

### `Step 2: Build a static version in React`

Статична версія використовує лише пропси. Глава прямо просить не використовувати стан, бо стан потрібен лише для
взаємодії. Вона називає це одним реченням: статична версія вимагає багато друку й жодних роздумів, а взаємодія
навпаки. Тут також уперше з'являється вираз `one-way data flow`, тобто дані йдуть зверху вниз. Будувати можна згори
вниз або знизу вгору, і для великих проєктів глава радить другий варіант.

### `Step 3: Find the minimal but complete representation of UI state`

Розділ формулює головний принцип `DRY`, скорочення від `Don't Repeat Yourself`, тобто «не повторюйте себе». Глава
просить знайти абсолютний мінімум і все інше обчислювати за потреби. Приклад такий: кількість елементів не кладуть у
стан, а беруть довжину масиву.

Далі глава розглядає чотири шматки даних і застосовує три запитання: `Does it remain unchanged over time?`, `Is it
passed in from a parent via props?`, `Can you compute it based on existing state or props?`. Якщо відповідь «так» хоча
б на одне, це не стан. У прикладі лишається два стани: текст пошуку й галочка.

**Навіщо це вам.** Ці три запитання застосовуйте до кожного `useState`, який збираєтеся написати. Наступного дня вони
стануть вашим головним інструментом.

**`Props vs State`.** Згорнутий блок порівнює пропси з аргументами функції, а стан із пам'яттю компонента. Вони часто
працюють разом: батько тримає значення в стані й передає його дитині пропсом. Те, що для батька є станом, для дитини є
пропсом.

### `Step 4: Identify where your state should live`

Розділ дає порядок дій для кожного шматка стану: знайти всі компоненти, що малюють щось на його основі, знайти їхнього
найближчого спільного батька й покласти стан туди або вище. Якщо підходящого компонента немає, створіть новий, який
лише тримає стан.

Глава також показує пропс `value` без обробника й повідомлення React про поле лише для читання. Лекція «Події й стан»
вже пояснила, що таке кероване поле, тому це повідомлення не повинно вас здивувати.

### `Step 5: Add inverse data flow`

Слова `inverse data flow` означають зворотний рух: людина змінює щось у дитині, а стан лежить у батька. Батько передає
дитині функції `onFilterTextChange` і `onInStockOnlyChange`, а дитина викликає їх у `onChange`. У вас це `onAnswer` і
`onSubmit` у `QuizForm`.

Ось кінцевий приклад глави у файлі тесту. Тест набирає «fruit» і ставить галочку, а після кожної дії друкує рядки
таблиці без рядка заголовків:

Файл `spa/src/lab/f1-d10/docs-product-table.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d10/docs-product-table.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код узято зі сторінки Thinking in React, розділ Step 5: Add inverse data flow. Прибрано лише export default.
function FilterableProductTable({ products }) {
  const [filterText, setFilterText] = useState('');
  const [inStockOnly, setInStockOnly] = useState(false);

  return (
    <div>
      <SearchBar
        filterText={filterText}
        inStockOnly={inStockOnly}
        onFilterTextChange={setFilterText}
        onInStockOnlyChange={setInStockOnly} />
      <ProductTable
        products={products}
        filterText={filterText}
        inStockOnly={inStockOnly} />
    </div>
  );
}

function ProductCategoryRow({ category }) {
  return (
    <tr>
      <th colSpan="2">
        {category}
      </th>
    </tr>
  );
}

function ProductRow({ product }) {
  const name = product.stocked ? product.name :
    <span style={{ color: 'red' }}>
      {product.name}
    </span>;

  return (
    <tr>
      <td>{name}</td>
      <td>{product.price}</td>
    </tr>
  );
}

function ProductTable({ products, filterText, inStockOnly }) {
  const rows = [];
  let lastCategory = null;

  products.forEach((product) => {
    if (
      product.name.toLowerCase().indexOf(
        filterText.toLowerCase()
      ) === -1
    ) {
      return;
    }
    if (inStockOnly && !product.stocked) {
      return;
    }
    if (product.category !== lastCategory) {
      rows.push(
        <ProductCategoryRow
          category={product.category}
          key={product.category} />
      );
    }
    rows.push(
      <ProductRow
        product={product}
        key={product.name} />
    );
    lastCategory = product.category;
  });

  return (
    <table>
      <thead>
        <tr>
          <th>Name</th>
          <th>Price</th>
        </tr>
      </thead>
      <tbody>{rows}</tbody>
    </table>
  );
}

function SearchBar({
  filterText,
  inStockOnly,
  onFilterTextChange,
  onInStockOnlyChange
}) {
  return (
    <form>
      <input
        type="text"
        value={filterText} placeholder="Search..."
        onChange={(e) => onFilterTextChange(e.target.value)} />
      <label>
        <input
          type="checkbox"
          checked={inStockOnly}
          onChange={(e) => onInStockOnlyChange(e.target.checked)} />
        {' '}
        Only show products in stock
      </label>
    </form>
  );
}

const PRODUCTS = [
  {category: "Fruits", price: "$1", stocked: true, name: "Apple"},
  {category: "Fruits", price: "$1", stocked: true, name: "Dragonfruit"},
  {category: "Fruits", price: "$2", stocked: false, name: "Passionfruit"},
  {category: "Vegetables", price: "$2", stocked: true, name: "Spinach"},
  {category: "Vegetables", price: "$4", stocked: false, name: "Pumpkin"},
  {category: "Vegetables", price: "$1", stocked: true, name: "Peas"}
];

function App() {
  return <FilterableProductTable products={PRODUCTS} />;
}

test('пошук і галочка', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<App />)
  const rows = () => screen.getAllByRole('row').slice(1).map((row) => row.textContent).join(' | ')
  console.log('спочатку:          ', rows())
  await user.type(screen.getByPlaceholderText('Search...'), 'fruit')
  console.log('набрали «fruit»:   ', rows())
  await user.click(screen.getByLabelText('Only show products in stock'))
  console.log('поставили галочку: ', rows())
})
```

```text
спочатку:           Fruits | Apple$1 | Dragonfruit$1 | Passionfruit$2 | Vegetables | Spinach$2 | Pumpkin$4 | Peas$1
набрали «fruit»:    Fruits | Dragonfruit$1 | Passionfruit$2
поставили галочку:  Fruits | Dragonfruit$1
```

Рядки категорій `Fruits` і `Vegetables` теж є рядками таблиці, тому вони потрапили в перелік. Пошук знайшов
`Dragonfruit` і `Passionfruit`, бо в їхніх назвах є «fruit». Компонент переводить і назву, і текст пошуку в малі
літери, тому великі й малі літери для пошуку однакові. Галочка прибрала `Passionfruit`, бо цього товару немає на складі.

### `Where to go from here`

Розділ посилає далі за документацією й не містить нового.

## TypeScript, `Narrowing`

**Де читати:**
[typescriptlang.org/docs/handbook/2/narrowing.html](https://www.typescriptlang.org/docs/handbook/2/narrowing.html).

**Що це за текст.** Це глава офіційного посібника TypeScript про те, як компілятор уточнює тип змінної після
перевірок. Слово `narrowing` означає звуження: тип стає вужчим. Лекція «TypeScript: основи» вже пояснила тему на
етапах посилки, а тепер глава потрібна як довідка. Прикладом у ній служать геометричні фігури.

**Якщо часу мало,** прочитайте `Discriminated unions` і `Exhaustiveness checking`.

### `The in operator narrowing`

Розділ каже, що перевірка `"поле" in x` звужує об'єднання за наявністю поля. Гілка «так» лишає типи, де поле
обов'язкове або необов'язкове, а гілка «ні» лишає типи, де поле необов'язкове або його немає. Отже, тип із
необов'язковим полем потрапляє в обидві гілки. Це легко забути, тому перевіримо на власному прикладі:

Файл `spa/src/lab/f1-d10/in.ts`:

```ts
type Car = { doors: number }
type Boat = { sails: number }
type Toy = { doors?: number; sails?: number }

export function inspect(thing: Car | Boat | Toy) {
  if ('doors' in thing) {
    const a: Car = thing
    return a
  }
  const b: Boat = thing
  return b
}
```

Команда `npx tsc --noEmit -p tsconfig.app.json --pretty false`, запущена з теки `spa`, друкує про цей файл:

```text
src/lab/f1-d10/in.ts(7,11): error TS2322: Type 'Car | Toy' is not assignable to type 'Car'.
  Type 'Toy' is not assignable to type 'Car'.
    Types of property 'doors' are incompatible.
      Type 'number | undefined' is not assignable to type 'number'.
        Type 'undefined' is not assignable to type 'number'.
src/lab/f1-d10/in.ts(10,9): error TS2322: Type 'Boat | Toy' is not assignable to type 'Boat'.
  Type 'Toy' is not assignable to type 'Boat'.
    Types of property 'sails' are incompatible.
      Type 'number | undefined' is not assignable to type 'number'.
        Type 'undefined' is not assignable to type 'number'.
```

Помилок дві, а рядки з відступом пояснюють причину кожної. У них видно, що `Toy` залишився в обох гілках. У практиці
цієї частини ви напишете функцію `answerOf`, яка теж перевіряє поле через `in`. Там поле `answer` є обов'язковим у
кожному виді, що його має, тому такої проблеми не буде.

### `Discriminated unions`

Розділ починає з поганого варіанта: один тип із полем `kind` і двома необов'язковими полями. Покажемо те саме на
квитках, де місце є лише в сидячому квитку:

Файл `spa/src/lab/f1-d10/ticket-loose.ts`:

```ts
type Ticket = { kind: 'seated' | 'standing'; seat?: number; zone?: string }

export function loose(ticket: Ticket) {
  if (ticket.kind === 'seated') return ticket.seat.toFixed(0)
  return ticket.zone
}
```

Команда `npx tsc --noEmit -p tsconfig.app.json --pretty false`, запущена з теки `spa`, друкує про цей файл:

```text
src/lab/f1-d10/ticket-loose.ts(4,40): error TS18048: 'ticket.seat' is possibly 'undefined'.
```

Компілятор не знає, що `seat` пов'язаний із `kind`, адже ми ніде цього не сказали. Документація показує спокусу
дописати знак оклику `shape.radius!`, тобто наказати компілятору не перевіряти, і попереджає, що це лише приховує
проблему. Правильний запис розділяє тип на варіанти, і той самий код компілюється без помилок:

Файл `spa/src/lab/f1-d10/ticket-strict.ts`:

```ts
type Ticket = { kind: 'seated'; seat: number } | { kind: 'standing'; zone: string }

export function strict(ticket: Ticket) {
  if (ticket.kind === 'seated') return ticket.seat.toFixed(0)
  return ticket.zone
}
```

Поле `kind` документація називає `discriminant property`, тобто властивістю-розрізнювачем. Умова така: усі варіанти
мають спільну властивість із літеральним типом. Слово `literal` означає конкретне значення, наприклад рядок
`'seated'`, а не будь-який рядок.

**Навіщо це вам.** Ваш тип `Status` записано саме так. Документація показує й `if`, і `switch`, а ви
використовуватимете обидва способи.

### `The never type`

Короткий розділ: коли звуження прибирає всі варіанти, лишається тип `never`. Значення цього типу можна присвоїти
будь-якому типу, але самому `never` не можна присвоїти нічого, крім `never`. Це легко перевірити. Запис `declare const`
лише каже компілятору, що така змінна є, а самої змінної не створює:

Файл `spa/src/lab/f1-d10/never.ts`:

```ts
declare const nothing: never
export const anyText: string = nothing
export const anyNumber: number = nothing
export const fromText: never = 'a'
```

Команда `npx tsc --noEmit -p tsconfig.app.json --pretty false`, запущена з теки `spa`, друкує про цей файл:

```text
src/lab/f1-d10/never.ts(4,14): error TS2322: Type '"a"' is not assignable to type 'never'.
```

Два перші присвоєння компілюються, а третє ні. На цій асиметрії тримається наступний розділ.

### `Exhaustiveness checking`

Розділ показує гілку `default` із присвоєнням у змінну типу `never`. Слово `exhaustive` означає «вичерпний». Поки всі
варіанти розібрано, присвоєння проходить. Якщо додати новий варіант, компілятор каже, що цей тип не можна присвоїти
`never`, і так вказує на забуту гілку. Назва змінної `_exhaustiveCheck` не має значення, у теорії цього дня вона
називається `exhaustive`.

Одна відмінність: документація пише `const` прямо в гілці `default`, а теорія дня загортає гілку у фігурні дужки.
Змінна, оголошена в `case` без дужок, належить до всього `switch`, тому дужки обмежують її однією гілкою. На роботу
перевірки це не впливає.

**Що взяти собі.** Перевірка повноти працює лише тоді, коли гілка `default` справді містить присвоєння в `never`.
Звичайний `default` із рядком забуті види приймає мовчки.

## How to Design Programs, `6 Itemizations and Structures`

**Де читати:**
[htdp.org/2023-8-14/Book/part_one.html](https://htdp.org/2023-8-14/Book/part_one.html#%28part._ch~3amix%29), частина
перша, глава 6.

**Що це за текст.** Це глава підручника про рецепт проєктування програм. Лекції «Події й стан» та «Об'єкти й масиви в
стані» вже пояснили загальний рецепт, а розбір дня «Рендер, коміт і знімок стану» розглядав розділ `4.5 Itemizations`.
Глава пише на навчальній мові BSL, із дужками, але її думка переноситься на TypeScript без втрат. Текст книжки тут не
цитується, лише коротко переказується.

**Якщо часу мало,** прочитайте вступ до глави й розділ `6.1 Designing with Itemizations, Again`.

### Вступ до глави

Книжка нагадує про два способи описати дані: перелік варіантів і структура з полями. Далі вона каже, що ці способи
часто потрібні разом, і дає приклад із гри про тарілку прибульців. Поки гравець не вистрілив, у грі два рухомі
об'єкти. Після пострілу їх три. Стан гри є одним із двох видів, і кожен вид є структурою.

**Навіщо це вам.** Це той самий випадок, що й ваш `Status`: у різних станах існують різні дані.

### `6.1 Designing with Itemizations, Again`

Перша частина, `Defining Itemizations`, записує опис даних для гри з двома видами стану. Цікаве зауваження: можна було
б обійтися однією структурою з трьох полів, де ракета дорівнює `#false`, поки її немає. Книжка обирає два окремі види.
Тип, зроблений першим способом, ви побачите в частині 2 лекції: він зветься `Loose`, і непотрібні поля в ньому
дорівнюють `null`.

Друга частина, `The Design Recipe`, змінює рецепт. Вона каже, коли потрібен такий опис: задача розрізняє види
інформації, і деякі з них складаються з кількох частин. Найважливіша зміна стосується шаблону, тобто кістяка функції,
який пишуть до логіки. Шаблон тепер має два виміри.

| Вимір у книжці | Що робити | Ваш код |
|----------------|-----------|---------|
| перелік | стільки гілок, скільки пунктів, і в кожній умова, що впізнає пункт | `switch (status.kind)` і `case` на кожен вид |
| структура | у гілці перелічити поля цього пункту | у гілці `error` доступні `status.answer` і `status.message` |

Книжка також радить мати щонайменше по одному прикладу на пункт. А якщо застрягли, спершу заповніть прості гілки, а в
решті лишіть значення за замовчуванням: частина прикладів падатиме, зате прогрес видно. На цьому побудовано заглушки у
вашій заготовці.

Далі глава проходить рецепт на функції малювання стану гри, а потім на функції руху. Розгляньте шаблон для малювання:
він має дві гілки, у першій два поля, а в другій три. Після цього книжка радить писати допоміжні функції, замість того
щоб усе кодувати в одній гілці.

### `6.2 Mixing Up Worlds`

Цей розділ складається здебільшого із вправ над іграми-світами. Для вашого завдання він не потрібен.

### `6.3 Input Errors`

Розділ пояснює, як захистити функцію від даних неправильного виду: перевірити вид на вході й кинути помилку. У BSL
типів немає, тому цю перевірку робить програма під час роботи. TypeScript робить більшу частину такої роботи під час
компіляції, тому сьогодні цей розділ можна пропустити.

### `6.4 Checking the World`

Розділ каже, що стан із помилкою інколи виявляється не тоді, коли його створено, а через кілька подій. Для цього світ
може перевіряти кожен новий стан. Думка варта уваги: об'єднання у вас робить таку перевірку на рівні типів.

### `6.5 Equality Predicates`

Розділ пояснює функції, що порівнюють два значення одного виду. Для сьогоднішнього дня не потрібен.

## Що ще трапляється в заготовці, але не задано в читанні

У файлах прикладів є кілька назв, які день використовує, хоча окремо читати їх не задано. Тут сказано, що це таке й де
прочитати більше.

### `findBy` у Testing Library

**Де читати:** [About Queries](https://testing-library.com/docs/queries/about/).

Сторінка дає таблицю запитів. `getBy...` шукає зараз і кидає помилку, якщо елемента немає. `queryBy...` шукає зараз і
повертає `null`, тому годиться для перевірки відсутності. `findBy...` повертає проміс і шукає повторно, поки елемент
не з'явиться. Якщо мине одна секунда, яка є типовим часом очікування, проміс завершується помилкою. Версії зі словом
`All` повертають масив. Вашим прикладам `findBy` потрібен після відповіді сервера, бо відповідь приходить не одразу.
Цю різницю запуском покаже частина 3 лекції, у розділі «Як перевіряти стани в прикладах».

### `vi.fn().mockResolvedValue` у Vitest

**Де читати:** [Mocks](https://vitest.dev/api/mock#mockresolvedvalue).

Лекція «Події й стан» вже показала `vi.fn()` як функцію, що запам'ятовує свої виклики. Метод `mockResolvedValue` додає
до неї поведінку: кожен виклик повертає проміс, виконаний цим значенням. Запис `vi.fn().mockResolvedValue(true)`
створює перевірку, яка завжди відповідає «так» і запам'ятовує, з чим її викликали. Функція `deferred` із заготовки
робить те, чого такий шпигун не може: дає змогу відповісти пізніше.

### `toBeDisabled` і `toBeEnabled`

**Де читати:** [jest-dom](https://github.com/testing-library/jest-dom).

Ці перевірки належать до бібліотеки `jest-dom`, яку ви вже використовували в попередніх днях. Вони дивляться на
елемент очима людини, а не лише на атрибут. Елемент усередині вимкненого `fieldset` вважається вимкненим, а
`aria-disabled` не вважається. Тест перевіряє чотири кнопки:

Файл `spa/src/lab/f1-d10/disabled.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d10/disabled.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'

test('toBeDisabled', () => {
  render(<>
    <button>Звичайна</button>
    <button disabled>Вимкнена</button>
    <button aria-disabled="true">Лише aria</button>
    <fieldset disabled><button>Усередині</button></fieldset>
  </>)
  for (const button of screen.getAllByRole('button')) {
    // Перевірка toBeDisabled кидає помилку, якщо кнопка не вимкнена, тому її результат ловимо через try.
    let disabled = true
    try { expect(button).toBeDisabled() } catch { disabled = false }
    console.log(button.textContent, '| toBeDisabled:', disabled)
  }
})
```

```text
Звичайна | toBeDisabled: false
Вимкнена | toBeDisabled: true
Лише aria | toBeDisabled: false
Усередині | toBeDisabled: true
```

### `getAllByRole("heading", { level: 2 })` і `closest`

У частині 3 прихований приклад знаходить кожну секцію службового екрана через її заголовок. Параметр `level` лишає лише заголовки
цього рівня, тобто `h2`, а метод DOM [`closest`](https://developer.mozilla.org/en-US/docs/Web/API/Element/closest)
піднімається від вузла вгору й повертає найближчого предка, що підходить під селектор. Перевірте це на маленькій
розмітці з одним `h1` і двома `h2`:

Файл `spa/src/lab/f1-d10/closest.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d10/closest.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render, screen } from '@testing-library/react'
import { test } from 'vitest'

test('level і closest', () => {
  render(<section><h1>Огляд</h1><section><h2>Перший</h2></section><section><h2>Другий</h2></section></section>)
  console.log(screen.getAllByRole('heading').length, screen.getAllByRole('heading', { level: 2 }).map((h) => h.textContent))
  console.log(screen.getByRole('heading', { name: 'Другий' }).closest('section')!.textContent)
})
```

```text
3 [ 'Перший', 'Другий' ]
Другий
```

### `@ts-expect-error`

Цей рядок просить компілятор переконатися, що наступний рядок містить помилку типу. Якщо помилки немає, `tsc`
скаржиться вже на цей рядок. Лекція «TypeScript у React» уже використовувала такий запис. Сьогодні він стає прикладом:
рядок доводить, що тип справді забороняє неможливий стан. Vitest такі рядки не перевіряє, бо лише вирізає типи перед
запуском. Тому в картці дня окремо вказано команду `tsc`.

## Перевірте себе

**1. Які три запитання ставить крок `Remove any non-essential state variables`?**

<details><summary>Відповідь</summary>

Чи створює змінна парадокс, чи є та сама інформація в іншій змінній і чи можна отримати її запереченням іншої змінної.
Мета запитань полягає в тому, щоб лишити лише ті поєднання, для яких є правильний вигляд екрана.

</details>

**2. Чим стан із глави React відрізняється від вашого `Status` і чому обидва варіанти правильні?**

<details><summary>Відповідь</summary>

Глава лишає три окремі змінні, а порожню форму обчислює з тексту. У вашому типі все лежить в одному полі, а кожен вид
несе лише свої дані. Глава написана на JavaScript і сама згадує, що лишаються поєднання без сенсу. TypeScript дає
змогу прибрати і їх.

</details>

**3. Які три запитання ставить `Thinking in React` про кожен шматок даних?**

<details><summary>Відповідь</summary>

Чи лишається він незмінним, чи приходить пропсом від батька і чи можна обчислити його з наявного стану чи пропсів.
Якщо хоч одна відповідь «так», це не стан.

</details>

**4. Куди глава радить класти стан, якщо двом компонентам потрібне те саме значення?**

<details><summary>Відповідь</summary>

У їхнього найближчого спільного батька або вище. Якщо підходящого компонента немає, можна створити новий лише для
того, щоб він тримав стан.

</details>

**5. Чому тип із двома необов'язковими полями гірший за об'єднання двох варіантів?**

<details><summary>Відповідь</summary>

Компілятор не знає зв'язку між `kind` і необов'язковим полем, тому навіть після перевірки каже, що поле може бути
`undefined`. Знак оклику приховує цю скаргу, але не прибирає проблему. В об'єднанні після перевірки `kind` поле точно
є.

</details>

**6. Навіщо гілці `default` присвоєння в змінну типу `never`?**

<details><summary>Відповідь</summary>

Якщо всі варіанти розібрано, тип там `never`, і присвоєння проходить. Якщо якийсь варіант забуто, його не можна
присвоїти `never`, і компілятор показує помилку з назвою цього варіанта.

</details>

**7. Що рецепт книжки каже про шаблон функції для переліку зі структур?**

<details><summary>Відповідь</summary>

Шаблон має стільки гілок, скільки пунктів у переліку, у кожній гілці є умова, яка впізнає пункт, а якщо пункт є
структурою, то в гілці перелічено її поля.

</details>
