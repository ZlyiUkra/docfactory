# Розбір читання. Фаза 1, день 14. Контекст

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де в чужих текстах що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Читайте в такому порядку: спершу лекцію, потім `Passing Data Deeply with Context`, потім `Scaling Up with Reducer and
Context`. Довідник `useContext` потрібен, коли хочете перевірити деталь, а також перед пасткою дня. Сторінка `React
Developer Tools` потрібна, якщо ви ще не поставили розширення. Специфікацій у сьогоднішньому читанні немає.

Приклади в документації React написані на JavaScript у файлах `.js`, а ваш проєкт написано на TypeScript у файлах
`.tsx`. Приклади цього розбору запущено на React 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node, а
не в самому браузері. Сторінки React показують вікна з кодом, які можна правити просто в браузері, і згорнуті блоки з
додатковими думками.

Кожен приклад лежить у тій самій теці `spa/src/lab/f1-d14/`, що й приклади лекції. Над файлом стоїть команда, яку
виконують із теки `spa`, а під ним те, що надрукував запуск. Приклади зі сторінок документації лежать у файлах
`.test.jsx`, тобто лишаються на JavaScript, як на сторінці, і `tsc` їх не перевіряє. Що саме в них змінено, сказано в
коментарі над кодом.

## `Passing Data Deeply with Context`

**Де читати:**
[react.dev/learn/passing-data-deeply-with-context](https://react.dev/learn/passing-data-deeply-with-context).

**Що це за текст.** Це глава навчального розділу React. Вона бере заголовки різного розміру й крок за кроком прибирає
пропс `level`, а наприкінці пояснює, коли контекст узагалі не потрібен. Наприкінці є одна вправа.

**Якщо часу мало,** прочитайте `Step 3: Provide the context`, `Context passes through intermediate components` і
`Before you use context`. Перші два розділи розібрано в частині 1 дня, а останній у частині 3.

### `The problem with passing props`

Глава нагадує, що пропси добре передають дані напряму. Незручність починається тоді, коли спільний предок лежить
далеко від компонентів, яким потрібні дані. Тут уперше стоїть вираз **prop drilling**, тобто передавання пропса крізь
компоненти, яким він не потрібен. Вираз **lifting state up** означає підняти стан до спільного батька, і докладно його
пояснює тема «Спільний стан і скидання стану». Дві діаграми цього розділу варто роздивитися: на другій видно, скільки
вузлів дерева лише передають значення.

Глава каже слово teleport, тобто «телепортувати» дані. Це образ, і він неточний: дані нікуди не перелітають. Компонент
просто питає React про значення найближчого провайдера над собою.

### `Context: an alternative to passing props`

Приклад складається з компонента `Heading`, який показує заголовок потрібного рівня, і компонента `Section`. Глава
хоче, щоб рівень задавала секція, а не кожен заголовок окремо. Для цього заголовок має запитати в когось угорі, тому
глава дає три кроки.

**`Step 1: Create the context`.** Контекст створюють і експортують з окремого файла. Єдиний аргумент `createContext` є
значенням за замовчуванням. У прикладі це число `1`, але можна передати будь-яке значення, навіть об'єкт. У TypeScript
запис `createContext(1)` виведе тип `number`, а для `null` тип треба вказати самому, як показала лекція «TypeScript у
React».

**`Step 2: Use the context`.** Компонент викликає `useContext(LevelContext)` замість того, щоб читати пропс. Глава
нагадує, що це хук, тому його викликають лише на верхньому рівні компонента. Далі йде приклад, який ще не працює: усі
заголовки однакові, бо контекст читають, а ніхто його не дає. Це не помилка в тексті, а навмисний проміжний стан, і
він показує, як працює значення за замовчуванням.

**`Step 3: Provide the context`.** Секція обгортає дітей записом `<LevelContext value={level}>`. Головне речення
розділу каже, що компонент бере значення найближчого провайдера у дереві над собою.

**Навіщо це вам.** Це ті самі три кроки, які ви робите для теми в практиці дня.

### `createContext`

Глава лише згадує цю функцію, а докладно її описує окрема сторінка довідника:
[react.dev/reference/react/createContext](https://react.dev/reference/react/createContext). Там сказано головне: сам
об'єкт контексту не містить даних, а лише позначає, який контекст читають чи дають. Сторінка також називає два старі
записи. Запис `SomeContext.Provider` давав значення до React 19, а запис `SomeContext.Consumer` читав значення до
появи `useContext`. Ви можете зустріти їх у чужому коді, але самі пишете `<SomeContext value={...}>` і `useContext`.

### `Using and providing context from the same component`

Секція читає рівень згори й дає дітям `level + 1`, тому рівні рахуються самі. Лекція показала той самий прийом на
нитці коментарів, і вивід там починається з `рівень 0` і доходить до `рівень 2`. У цьому прийомі важливо, що секція
читає значення над собою, а провайдер, який вона повертає, діє лише на компоненти всередині нього. Ось кінцевий приклад розділу у файлі тесту.
Тест друкує тег і текст кожного заголовка:

Файл `spa/src/lab/f1-d14/docs-level.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/docs-level.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { createContext, useContext } from 'react';
import { render } from '@testing-library/react'
import { test } from 'vitest'

// Код узято зі сторінки Passing Data Deeply with Context, розділ Using and providing context from the same component.
// Файли LevelContext.js, Section.js, Heading.js і App.js зібрано в один, тому рядки import між ними й export прибрано.
const LevelContext = createContext(0);

function Section({ children }) {
  const level = useContext(LevelContext);
  return (
    <section className="section">
      <LevelContext value={level + 1}>
        {children}
      </LevelContext>
    </section>
  );
}

function Heading({ children }) {
  const level = useContext(LevelContext);
  switch (level) {
    case 0:
      throw Error('Heading must be inside a Section!');
    case 1:
      return <h1>{children}</h1>;
    case 2:
      return <h2>{children}</h2>;
    case 3:
      return <h3>{children}</h3>;
    case 4:
      return <h4>{children}</h4>;
    case 5:
      return <h5>{children}</h5>;
    case 6:
      return <h6>{children}</h6>;
    default:
      throw Error('Unknown level: ' + level);
  }
}

function Page() {
  return (
    <Section>
      <Heading>Title</Heading>
      <Section>
        <Heading>Heading</Heading>
        <Heading>Heading</Heading>
        <Heading>Heading</Heading>
        <Section>
          <Heading>Sub-heading</Heading>
          <Heading>Sub-heading</Heading>
          <Heading>Sub-heading</Heading>
          <Section>
            <Heading>Sub-sub-heading</Heading>
            <Heading>Sub-sub-heading</Heading>
            <Heading>Sub-sub-heading</Heading>
          </Section>
        </Section>
      </Section>
    </Section>
  );
}

test('рівень заголовка з контексту', () => {
  const { container } = render(<Page />)
  // Для кожного заголовка друкуємо тег і текст, щоб побачити, який рівень дав контекст.
  for (const h of container.querySelectorAll('h1, h2, h3, h4')) console.log(h.tagName, h.textContent)
})
```

```text
H1 Title
H2 Heading
H2 Heading
H2 Heading
H3 Sub-heading
H3 Sub-heading
H3 Sub-heading
H4 Sub-sub-heading
H4 Sub-sub-heading
H4 Sub-sub-heading
```

Компонент `Heading` ніде не отримує рівня пропсом, а теги вийшли від `h1` до `h4`, бо кожна `Section` дала своїм дітям
на одиницю більше.

### `Context passes through intermediate components`

Між провайдером і читачем можна вставити будь-які компоненти, і нічого робити для цього не треба. Глава висловлює
важливу думку: контекст дає компонентам змогу пристосовуватися до свого оточення, тобто виглядати по-різному залежно
від місця в дереві. Вона порівнює контекст з успадкуванням у CSS. Колір успадковується вглиб, поки хтось посередині не
задасть інший, а `color` і `background-color` не заважають один одному. Так само незалежні й різні контексти.

**Навіщо це вам.** Це та сама причина, чому контекст є окремим механізмом, а не глобальною змінною.

### `Before you use context`

Найкорисніший розділ глави для початківця. Він радить спершу передавати пропси, бо так видно шлях даних, а потім
спробувати передавати розмітку через `children`. Лише якщо це не допомагає, варто взяти контекст. Розділ дає приклад,
де компонент `Layout` отримує `posts`, якими сам не користується. Краще передати готовий `<Posts posts={posts} />` як
дитину `Layout`.

### `Use cases for context`

Розділ називає чотири випадки: тема оформлення, поточний обліковий запис, маршрутизація й керування станом. У кінці
стоїть речення, яке знімає поширене непорозуміння: контекст не обмежений незмінними значеннями. Якщо наступного
рендеру передати інше значення, React оновить усіх, хто його читає, тому контекст часто поєднують зі станом. Сторінка
не каже про вартість цього оновлення: про неї йшлося в частині 2 лекції й у довіднику `useContext`.

### `Challenges`

Вправа `Replace prop drilling with context` просить прибрати пропс `imageSize`, який проходить через три компоненти, і
передати його контекстом. Вона добре перевіряє, чи ви запам'ятали всі три кроки.

## `Scaling Up with Reducer and Context`

**Де читати:**
[react.dev/learn/scaling-up-with-reducer-and-context](https://react.dev/learn/scaling-up-with-reducer-and-context).

**Що це за текст.** Це продовження глави про редюсер, яку задає тема «Редюсер». Текст бере застосунок списку справ і
поступово переносить стан і `dispatch` у контекст, а потім ховає всі деталі в один файл. Вправ немає.

**Якщо часу мало,** прочитайте вступ розділу `Combining a reducer with context` і `Moving all wiring into a single
file`, але зверніть увагу на примітку про лінт нижче.

### `Combining a reducer with context`

Глава спершу показує проблему: стан `tasks` і функція `dispatch` є лише в компоненті `TaskApp`, тому обробники
проходять через кілька рівнів пропсів. Далі йдуть три кроки.

**`Step 1: Create the context`.** Створюють два контексти: `TasksContext` для списку й `TasksDispatchContext` для
функції. Значення за замовчуванням обох дорівнює `null`, бо справжні значення дасть компонент угорі. У TypeScript типи
треба вказати самому:

Частина файла `spa/src/lab/f1-d14/cart.test.tsx`, окремо не запускається:

```tsx
const CartContext = createContext<Item[] | null>(null)
const CartDispatchContext = createContext<Dispatch<CartAction> | null>(null)
```

Тут показано рядки з файла кошика з лекції, бо це той самий запис. Тип `Dispatch<CartAction>` походить з пакета типів React і описує
функцію, яка приймає дію типу `CartAction`.

**`Step 2: Put state and dispatch into context`.** Компонент викликає `useReducer` і кладе обидва результати у двох
провайдерів. На цьому кроці глава ще лишає пропси, щоб зміну було видно по частинах.

**`Step 3: Use context anywhere in the tree`.** Пропси зникають, а компоненти читають те, що їм потрібно. Глава окремо
наголошує: стан і далі живе у верхньому компоненті, керований `useReducer`. Контекст лише робить його доступним нижче.

Глава не пояснює, навіщо контекстів два, крім того, що це зручно. Причина є в лекції: функція `dispatch` лишається
тією самою, тому компонент, який лише надсилає дії, не викликається при зміні стану. У замірі лекції лічильник кнопки
`AddButton` лишився на одиниці, а лічильник списку `CartList` виріс до трьох.

### `Moving all wiring into a single file`

Слово wiring означає тут службовий код, який поєднує частини між собою. Глава переносить редюсер і контексти в один
файл і оголошує компонент `TasksProvider`, який приймає `children`. Далі вона додає функції `useTasks` і
`useTasksDispatch`.

Примітка наприкінці розділу пояснює, що такі функції називаються **власними хуками**: це функції, назва яких
починається з `use` і які можуть викликати інші хуки.

**Застереження для вашого проєкту.** Якщо один файл `.tsx` експортує і компонент, і контекст чи хук, лінт вашого
проєкту повідомить про помилку правила `react-refresh/only-export-components`. Ось що команда
`npx eslint src/lab/f1-d14/unit-all.tsx` надрукувала про файл `unit-all.tsx` з лекції:

```text
4:14  error  Fast refresh only works when a file only exports components. Move your React context(s) to a separate file
11:17  error  Fast refresh only works when a file only exports components. Use a new file to share constants or functions between components
```

Сторінка React цього не згадує, бо це правило належить шаблону Vite, а не самому React. Покладіть контекст і хук у
файл `.ts`, а компонент-провайдер в окремий файл `.tsx`. Ми перевірили, що тоді лінт не скаржиться.

**Навіщо це вам.** У практиці дня немає редюсера, але цей запис з'явиться, щойно одному стану знадобляться і глибокі
читачі, і дії.

### Функція `dispatch` у довіднику `useReducer`

Глава спирається на те, що функція `dispatch` не змінюється, але не каже цього прямо. Це сказано на сторінці
[react.dev/reference/react/useReducer](https://react.dev/reference/react/useReducer), у застереженнях до функції
`dispatch`: вона має стабільну ідентичність, тобто лишається тим самим об'єктом між рендерами. Саме тому компонент,
який читає лише контекст із `dispatch`, не викликається при зміні стану.

## Довідник `useContext`

**Де читати:** [react.dev/reference/react/useContext](https://react.dev/reference/react/useContext).

**Що це за текст.** Це сторінка довідника, тобто не урок, а опис однієї функції: параметри, результат, застереження,
типові способи вжитку й типові проблеми. Вона каже точніше за навчальні глави, тому до неї повертаються, коли треба
перевірити деталь.

**Якщо часу мало,** прочитайте `Caveats`, `Optimizing re-renders when passing objects and functions` і
`Troubleshooting`. Розділ `Optimizing re-renders…` розібрано в частині 2 дня, а решту в частині 1.

### `Reference`

**`Parameters`.** Єдиний параметр є об'єктом контексту. Тут сказано важливе: контекст сам не містить даних, а лише
позначає вид інформації, яку можна дати чи прочитати.

**`Returns`.** Хук повертає `value` найближчого провайдера над компонентом, а без провайдера повертає значення за
замовчуванням. Також сказано, що значення завжди актуальне: React викликає тих, хто читає контекст, коли значення
змінюється.

**`Caveats`.** Тут стоять три застереження, і на них спирається вся лекція. Перше: провайдер, якого повернув той самий
компонент, на його виклик `useContext` не діє. Друге каже, кого React викликає, коли провайдер отримав інше значення, і
що старе значення з новим він порівнює функцією `Object.is`. Там згадано й `memo`, функцію React, яку покаже частина 2.
Поки що лише прочитайте це застереження: спершу передбачте відповідь самі в загадці теорії. Третє стосується збирання:
якщо збірка містить дві копії модуля, що може статися через символьні посилання, тобто ярлики на файли у файловій
системі, контекст перестає працювати. Причина в тому, що провайдер і читач мусять користуватися одним і тим самим
об'єктом контексту.

### `Usage`

**`Passing data deeply into the tree`.** Приклад із темою оформлення, де кількість компонентів між провайдером і
кнопкою не має значення. Він близький до теми, яку ви зробили в практиці частини 1, тому порівняйте його зі своїм кодом.

**`Updating data passed via context`.** Розділ пояснює, що для змін контекст поєднують зі станом, і дає п'ять
прикладів. Ось перший із них, `Updating a value via context`, у файлі тесту. Тест друкує класи панелі й двох кнопок,
ставить галочку й друкує їх знову:

Файл `spa/src/lab/f1-d14/docs-theme.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/docs-theme.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { createContext, useContext, useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код узято з довідника useContext, розділ Updating a value via context. Прибрано лише export default.
const ThemeContext = createContext(null);

function MyApp() {
  const [theme, setTheme] = useState('light');
  return (
    <ThemeContext value={theme}>
      <Form />
      <label>
        <input
          type="checkbox"
          checked={theme === 'dark'}
          onChange={(e) => {
            setTheme(e.target.checked ? 'dark' : 'light')
          }}
        />
        Use dark mode
      </label>
    </ThemeContext>
  )
}

function Form({ children }) {
  return (
    <Panel title="Welcome">
      <Button>Sign up</Button>
      <Button>Log in</Button>
    </Panel>
  );
}

function Panel({ title, children }) {
  const theme = useContext(ThemeContext);
  const className = 'panel-' + theme;
  return (
    <section className={className}>
      <h1>{title}</h1>
      {children}
    </section>
  )
}

function Button({ children }) {
  const theme = useContext(ThemeContext);
  const className = 'button-' + theme;
  return (
    <button className={className}>
      {children}
    </button>
  );
}

test('тема змінюється через стан', async () => {
  const user = userEvent.setup() // цей об'єкт натискає кнопки замість людини
  render(<MyApp />)
  const classes = () => [screen.getByRole('heading').closest('section').className, ...screen.getAllByRole('button').map((b) => b.className)].join(' ')
  console.log('спочатку:      ', classes())
  await user.click(screen.getByLabelText('Use dark mode'))
  console.log('після галочки: ', classes())
})
```

```text
спочатку:       panel-light button-light button-light
після галочки:  panel-dark button-dark button-dark
```

Галочка змінила стан у `MyApp`, а панель і кнопки отримали нове значення з контексту, хоча `Form` між ними нічого про
тему не знає. Приклад `Updating an object via context` кладе в контекст об'єкт зі значенням і функцією. `Multiple
contexts` показує два незалежні контексти. `Extracting providers to a component` виносить провайдери в окремий
компонент, який приймає `children`, а це той самий варіант Б із лекції. Сторінка подає його як питання охайності коду.
Лекція показала, що він також зменшує кількість рендерів.

**`Specifying a fallback default value`.** Значення за замовчуванням використовується, коли провайдера немає, і воно
ніколи не змінюється. Сторінка радить вибирати значення, яке має сенс, а не `null`, якщо таке значення можливе.

**`Overriding context for a part of the tree`.** Вкладений провайдер змінює значення для своєї частини дерева. Такий
запуск з одиницями `F` і `C` показала частина 1 лекції.

**`Optimizing re-renders when passing objects and functions`.** Сторінка показує об'єкт `{ currentUser, login }` у
`value` і пояснює, що такий запис створює інший об'єкт при кожному рендері батька. Виправлення складається з
`useCallback` для функції й `useMemo` для об'єкта. Ці хуки вивчає тема «Мемоізація і React Compiler». Сторінка каже,
що в малих застосунках це не проблема. У досліді `value-object.test.tsx` з лекції компонент `Reader` викликано тричі без
`useMemo` й один раз із ним.

### `Troubleshooting`

**`My component doesn't see the value from my provider`.** Сторінка називає три причини: провайдер стоїть у тому
самому компоненті чи нижче, провайдера забули або поставили в іншій гілці, а збірка дала дві копії контексту.

**`I am always getting undefined from my context although the default value is different`.** Провайдер без `value` або
з неправильно названим пропсом дає `undefined`. Лекція показала цей запуск. Сторінка каже, що ви побачите попередження
в консолі, але в нашому запуску React надрукував лише одне попередження на три такі провайдери, тому не покладайтеся
на нього. У TypeScript цю помилку ловить компілятор: `TS2741: Property 'value' is missing`.

## `React Developer Tools`

**Де читати:** [react.dev/learn/react-developer-tools](https://react.dev/learn/react-developer-tools).

**Що це за текст.** Це коротка сторінка про встановлення розширення браузера, яке потрібне для кроків дня. Вона займає
кілька хвилин.

### `Browser extension`

Тут стоять посилання на розширення для Chrome, Firefox і Edge. Сторінка каже, що на сайті, зробленому на React, після
встановлення з'являться панелі Components і Profiler. Перевірте цей крок на своєму проєкті `spa` під час роботи
сервера розробки.

### `Safari and other browsers`

Для інших браузерів є окремий пакет `react-devtools`, який запускають із термінала, а в сторінку додають тег
`<script>`. Вам це не потрібно, якщо ви працюєте в Chrome.

### `Mobile (React Native)`

Це стосується React Native, а не браузера. У цьому курсі розділ можна пропустити.

### Чого на сторінці немає

Сторінка не описує підсвічування, яке ви ввімкнете в практиці цієї частини. За вихідним кодом розширення позначка
`Highlight updates when components render` лежить у налаштуваннях, у розділі General. Налаштування відкриває значок
шестерні на вкладці Components. Як читати рамки, пояснює лекція в розділі про підсвічування. Вікна налаштувань ми в
браузері не перевіряли, тому порівняйте зі своїм екраном.

## Запитання для перевірки

**1. Глава радить два кроки перед контекстом. Які саме?**

<details><summary>Відповідь</summary>

Спершу передати пропси, бо так видно шлях даних. Потім винести компоненти й передати розмітку через `children`, щоб
зменшити кількість проміжних рівнів. Лише після цього варто брати контекст.

</details>

**2. Сторінка про редюсер кладе `tasks` і `dispatch` у два контексти. Що саме це дає, і де про це сказано?**

<details><summary>Відповідь</summary>

Компонент, який читає лише `dispatch`, не викликається при зміні списку, бо функція `dispatch` лишається тією самою.
Навчальна глава цього не пояснює. Про незмінність `dispatch` сказано в довіднику `useReducer`, а наслідок показує
замір у лекції.

</details>

**3. Чому запис із розділу `Moving all wiring into a single file` у вашому проєкті потрібно розділити на два файли?**

<details><summary>Відповідь</summary>

Файл `.tsx`, який експортує компонент разом із контекстом чи хуком, не проходить правило
`react-refresh/only-export-components`, бо гаряча заміна працює лише для файлів, що експортують компоненти. Контекст і
хук кладуть у файл `.ts`, а провайдер в окремий файл `.tsx`.

</details>

**4. Де в довіднику сказано, що `memo` не зупинить оновлення контексту?**

<details><summary>Відповідь</summary>

У розділі `Caveats` сторінки `useContext`, у другому застереженні. Там же сказано, що значення порівнюються функцією
`Object.is`.

</details>

**5. Чого немає на сторінці `React Developer Tools`, що потрібне для практики дня?**

<details><summary>Відповідь</summary>

На ній не сказано, де вмикають підсвічування перемальовувань. Сторінка описує лише встановлення й згадує панелі
Components і Profiler.

</details>
