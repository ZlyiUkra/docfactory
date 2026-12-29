# Розбір читання. Фаза 1, день 6. TypeScript у React

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де в чужих текстах що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Читайте в такому порядку: спершу лекцію, потім `Using TypeScript`, насамперед `Example Hooks` і `Useful Types`. Коли
дійдете до `useRef` і контексту, подивіться короткі підрозділи нижче, бо докладно їх описано на інших сторінках.
Наприкінці перегляньте розділ книжки: ви вже його знаєте, а сьогодні він цікавий кроком «сигнатура». Специфікацій у
сьогоднішньому читанні немає.

Типи в цьому розборі перевірено компілятором `tsc` версії 6.0 із пакетом `@types/react` версії 19.3, а код запущено на
React 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node.

Кожен приклад лежить у тій самій теці `spa/src/lab/f1-d06/`, що й приклади лекції. Файл тесту запускає команда над
ним, яку виконують із теки `spa`, а під іншими файлами стоїть вивід `tsc` про них. Приклад зі сторінки документації ми
переносимо в файл майже без змін, а що саме змінили, сказано в коментарі над кодом.

## `Using TypeScript`

**Де читати:** [react.dev/learn/typescript](https://react.dev/learn/typescript).

**Що це за текст.** Це сторінка команди React про те, як типізувати компоненти й хуки. Вона коротка, бо не вчить самої
мови: для цього вона посилається на документацію TypeScript. Вправ на ній немає.

**Важливе застереження зі сторінки.** Вікна з кодом на цій сторінці приймають TypeScript, але не запускають перевірку
типів. Тому помилки типу там не з'являться, скільки б ви не правили код. Щоб побачити помилку, перенесіть приклад у
свій проєкт і запустіть `tsc`.

**Якщо часу мало,** прочитайте `useState`, `useContext`, `DOM Events` і `Children`.

### `Installation` і `Adding TypeScript to an existing React project`

Цей розділ можна лише переглянути, бо ваш шаблон уже все це зробив. Сторінка називає два пакети з описами типів,
`@types/react` і `@types/react-dom`. Вони потрібні тому, що сам React написано не на TypeScript і власних описів не
постачає.

Далі сторінка називає дві настройки компілятора. Настройка `lib` має містити `dom`, щоб компілятор знав типи браузера
на зразок `HTMLInputElement`. У файлі `tsconfig.app.json` вашого шаблону стоїть `"lib": ["ES2023", "DOM"]`. Настройка
`jsx` має мати дійсне значення. Сторінка каже, що зазвичай досить `preserve`, а ваш шаблон пише `react-jsx`, і цю
настройку змінювати не потрібно.

### `TypeScript with React Components`

Спершу примітка: кожен файл із JSX повинен мати розширення `.tsx`, бо за ним компілятор дізнається, що у файлі є JSX.

Сторінка бере кнопку `MyButton` і показує два способи. Перший спосіб пише тип прямо в параметрі: `{ title }: { title:
string }`. Другий виносить тип в `interface MyButtonProps`. Сторінка пояснює, коли брати другий: коли полів кілька й
запис у рядку стає незручним.

Над полями в цьому `interface` стоять коментарі у форматі `/** ... */`. Редактор показує такі коментарі як підказку
там, де ви пишете цей проп. Тому сторінка називає типи ще й вбудованою документацією. У завданні дня ви теж пишете
коментар над типом, хоча там це звичайний рядковий коментар. Ось другий приклад сторінки в файлі тесту, який показує
`MyApp` і друкує розмітку:

Файл `spa/src/lab/f1-d06/docs-my-button.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d06/docs-my-button.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

// Код компонентів узято зі сторінки Using TypeScript, другий приклад. Прибрано лише export default.
interface MyButtonProps {
  /** The text to display inside the button */
  title: string;
  /** Whether the button can be interacted with */
  disabled: boolean;
}

function MyButton({ title, disabled }: MyButtonProps) {
  return (
    <button disabled={disabled}>{title}</button>
  );
}

function MyApp() {
  return (
    <div>
      <h1>Welcome to my app</h1>
      <MyButton title="I'm a disabled button" disabled={true}/>
    </div>
  );
}

test('MyApp зі сторінки', () => {
  console.log(render(<MyApp />).container.innerHTML)
})
```

```text
<div><h1>Welcome to my app</h1><button disabled="">I'm a disabled button</button></div>
```

Проп `disabled={true}` став атрибутом `disabled` кнопки, а заголовок і напис узято з пропсів без змін.

Наприкінці розділу сторінка каже, що тип пропсів має бути об'єктним типом, записаним через `type` або `interface`, і
дає посилання на три розділи документації TypeScript. Об'єктні типи ви вже знаєте, а об'єднання вивчали в лекції
«TypeScript: основи».

### `Example Hooks`: вступ

Сторінка каже, що описи хуків побудовані так, щоб типи виводилися з вашого коду, і в більшості випадків писати їх не
треба. Нижче йдуть випадки, коли їх усе ж пишуть.

### `Example Hooks`: `useState`

Приклад `useState(false)` дає тип `boolean`. Сторінка пояснює, що `setEnabled` тоді приймає або `boolean`, або
функцію, яка повертає `boolean`. Це саме той другий варіант, який лекція показала в дивному повідомленні `(prevState:
null) => null`.

Далі два випадки, де явний тип справді потрібен.

Перший випадок є об'єднанням рядків, як `type Status = "idle" | "loading" | "success" | "error"`. Чому це важливо,
показав файл `state-types.tsx` у лекції цієї частини: без явного типу `useState('idle')` дає `string` і дозволяє
`setWide('будь-що')`, а з типом той самий виклик дає `TS2345`.

Другий випадок є станом із кількох форм, `RequestState`. Це те саме розрізнюване об'єднання, що в лекції «Пропси й
умовний рендер». Зверніть увагу на те, що в прикладі сторінки написано `data: any`. Сторінка спростила цей рядок
заради короткого прикладу. У вашому завданні слово `any` заборонено перевіркою, тому там має стояти опис справжніх
даних.

Ось усі чотири уривки розділу в одному файлі. Рядок із `setStatus('будь-що')` дописали ми, щоб перевірити тип
`Status`:

Файл `spa/src/lab/f1-d06/docs-use-state.tsx`:

```tsx
import { useState } from 'react'

// Чотири уривки зі сторінки Using TypeScript, розділ useState. Кожен стоїть у власній функції, бо в двох перших
// однакові назви змінних. Функції повертають усі змінні, щоб tsc не скаржився на невжиті.
export function Inferred() {
  // Infer the type as "boolean"
  const [enabled, setEnabled] = useState(false);
  return [enabled, setEnabled]
}

export function Explicit() {
  // Explicitly set the type to "boolean"
  const [enabled, setEnabled] = useState<boolean>(false);
  return [enabled, setEnabled]
}

type Status = "idle" | "loading" | "success" | "error";

export function WithStatus() {
  const [status, setStatus] = useState<Status>("idle");
  setStatus('будь-що') // цей рядок дописали ми: значення немає в об'єднанні Status
  return status
}

type RequestState =
  | { status: 'idle' }
  | { status: 'loading' }
  | { status: 'success', data: any }
  | { status: 'error', error: Error };

export function WithRequest() {
  const [requestState, setRequestState] = useState<RequestState>({ status: 'idle' });
  return [requestState, setRequestState]
}
```

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/docs-use-state.tsx(21,13): error TS2345: Argument of type '"будь-що"' is not assignable to parameter of type 'SetStateAction<Status>'.
```

Компілятор скаржиться лише на дописаний рядок, а чотири уривки сторінки компілюються. Тип `any` у полі `data` `tsc`
пропускає мовчки, а лінтер проєкту на нього скаржиться; це покаже лекція в частині 3, розділ «Чому шукаємо слово
`any`». На дописаний рядок лінтер скаржиться теж, але з іншої причини: змінювати стан просто в тілі компонента
забороняє правило `react-hooks/set-state-in-render`. Тут цей рядок потрібен лише для перевірки типу.

Випадку `useState(null)` сторінка окремо не розбирає, але лекція «TypeScript: дженерики» й сьогоднішня лекція це
роблять.

### `Example Hooks`: `useReducer`

Редюсер докладно вивчає день 13 цієї фази, а зараз важливо лише прочитати типи. **Редюсер** є функцією, яка зі стану й
дії обчислює новий стан. Приклад показує лічильник, і сторінка перелічує чотири місця з типами:

| Запис | Що він описує |
|-------|---------------|
| `interface State` | форму стану |
| `type CounterAction` | усі можливі дії як розрізнюване об'єднання |
| `const initialState: State` | початковий стан, з якого `useReducer` бере тип |
| `stateReducer(state: State, action: CounterAction): State` | сигнатуру редюсера |

Запис `value: State["count"]` бере тип поля `count` із типу `State`. Лекція «TypeScript: дженерики» розбирала такий
доступ у вигляді `T[K]`.

Ось приклад сторінки в файлі тесту. Тест двічі натискає «Add 5», а потім «Reset»:

Файл `spa/src/lab/f1-d06/docs-reducer.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d06/docs-reducer.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import {useReducer} from 'react';
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

// Код узято зі сторінки Using TypeScript, розділ useReducer. Прибрано лише export default.
interface State {
   count: number
};

type CounterAction =
  | { type: "reset" }
  | { type: "setCount"; value: State["count"] }

const initialState: State = { count: 0 };

function stateReducer(state: State, action: CounterAction): State {
  switch (action.type) {
    case "reset":
      return initialState;
    case "setCount":
      return { ...state, count: action.value };
    default:
      throw new Error("Unknown action");
  }
}

function App() {
  const [state, dispatch] = useReducer(stateReducer, initialState);

  const addFive = () => dispatch({ type: "setCount", value: state.count + 5 });
  const reset = () => dispatch({ type: "reset" });

  return (
    <div>
      <h1>Welcome to my counter</h1>

      <p>Count: {state.count}</p>
      <button onClick={addFive}>Add 5</button>
      <button onClick={reset}>Reset</button>
    </div>
  );
}

test('лічильник із редюсером', () => {
  render(<App />)
  fireEvent.click(screen.getByText('Add 5'))
  fireEvent.click(screen.getByText('Add 5'))
  console.log('після двох Add 5:', screen.getByText(/Count/).textContent)
  fireEvent.click(screen.getByText('Reset'))
  console.log('після Reset:', screen.getByText(/Count/).textContent)
})
```

```text
після двох Add 5: Count: 10
після Reset: Count: 0
```

Кожне натискання надсилає дію, редюсер обчислює новий стан, і React показує нове число.

У гілці `default` приклад кидає помилку під час роботи. Це працює, але про пропущену дію ви дізнаєтеся лише після її
надсилання. Прийом із `never`, показаний у лекції, ловить те саме ще під час компіляції.

**Застереження.** Наприкінці розділу сторінка показує «більш явний» варіант `useReducer<State>(stateReducer,
initialState)`. У `@types/react` 19.3 цей рядок не компілюється. Ось уривок сторінки, доповнений типом стану й
редюсером із першого прикладу:

Файл `spa/src/lab/f1-d06/docs-reducer-generic.tsx`:

```tsx
import { useReducer } from 'react'

// Тип стану й редюсер узято з першого прикладу розділу useReducer, а нижче стоїть «явний» варіант зі сторінки.
// Замість імпорту з './your-reducer-implementation' редюсер оголошено тут же.
interface State {
   count: number
};

type CounterAction =
  | { type: "reset" }
  | { type: "setCount"; value: State["count"] }

function stateReducer(state: State, action: CounterAction): State {
  switch (action.type) {
    case "reset":
      return { count: 0 };
    case "setCount":
      return { ...state, count: action.value };
  }
}

const initialState = { count: 0 };

export default function App() {
  const [state, dispatch] = useReducer<State>(stateReducer, initialState);
}
```

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/docs-reducer-generic.tsx(25,10): error TS6133: 'state' is declared but its value is never read.
src/lab/f1-d06/docs-reducer-generic.tsx(25,17): error TS6133: 'dispatch' is declared but its value is never read.
src/lab/f1-d06/docs-reducer-generic.tsx(25,40): error TS2558: Expected 2 type arguments, but got 1.
```

Головний тут третій рядок виводу, `TS2558`. Два перші рядки з'явилися тому, що уривок сторінки оголошує `state` і
`dispatch`, але ніде їх не вживає, а шаблон проєкту вважає це помилкою.

Хук тепер має два параметри типу, стан і аргументи дії. Тому пишіть так, як у першому прикладі сторінки: нехай типи
приходять із сигнатури редюсера й початкового стану.

### `Example Hooks`: `useContext`

Спершу сторінка показує простий випадок: тема з розумним значенням за замовчуванням, `createContext<Theme>("system")`.
Тип значення описано параметром. Хук `useGetTheme` лише обгортає `useContext`. Тест показує приклад сторінки спершу з
провайдером, а потім сам компонент `MyComponent` без провайдера:

Файл `spa/src/lab/f1-d06/docs-context-theme.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d06/docs-context-theme.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { createContext, useContext, useState } from 'react';
import { render } from '@testing-library/react'
import { test } from 'vitest'

// Код узято зі сторінки Using TypeScript, розділ useContext, перший приклад. Прибрано лише export default.
type Theme = "light" | "dark" | "system";
const ThemeContext = createContext<Theme>("system");

const useGetTheme = () => useContext(ThemeContext);

function MyApp() {
  const [theme, setTheme] = useState<Theme>('light');

  return (
    <ThemeContext value={theme}>
      <MyComponent />
    </ThemeContext>
  )
}

function MyComponent() {
  const theme = useGetTheme();

  return (
    <div>
      <p>Current theme: {theme}</p>
    </div>
  )
}

test('тема з провайдером і без нього', () => {
  console.log('з провайдером:', render(<MyApp />).container.textContent)
  console.log('без провайдера:', render(<MyComponent />).container.textContent)
})
```

```text
з провайдером: Current theme: light
без провайдера: Current theme: system
```

Без провайдера компонент отримав значення за замовчуванням `system`. Для теми це розумно, а для бібліотеки з лекції
такого значення немає.

Далі йде випадок, важливий для вашого завдання. Якщо розумного значення немає, сторінка радить писати `ContextShape |
null` у типі. Це створює незручність: кожен, хто читає контекст, має прибирати `null`. Рекомендація така: хук сам
перевіряє значення під час роботи й кидає помилку, якщо його немає. Лекція показала це на хуку `useLibrary`.

У прикладі є рядок, якого ви ще не знаєте. Запис `useMemo(() => ({ kind: "complex" }), [])` зберігає той самий об'єкт
між рендерами, щоб компоненти, які читають контекст, не перемальовувалися даремно. Це тема дня 14 цієї фази і фази 2.

Перевірка там записана як `if (!object)`. Лекція пояснює, чому для контексту з числом чи рядком краще порівнювати саме
з `null`: значення `0` пройшло б як відсутнє. Ось цей приклад сторінки з провайдером і без нього:

Файл `spa/src/lab/f1-d06/docs-context-complex.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d06/docs-context-complex.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { createContext, useContext, useState, useMemo } from 'react';
import { render } from '@testing-library/react'
import { test } from 'vitest'

// Код узято зі сторінки Using TypeScript, розділ useContext, другий приклад. Прибрано лише export default.
// This is a simpler example, but you can imagine a more complex object here
type ComplexObject = {
  kind: string
};

// The context is created with `| null` in the type, to accurately reflect the default value.
const Context = createContext<ComplexObject | null>(null);

// The `| null` will be removed via the check in the Hook.
const useGetComplexObject = () => {
  const object = useContext(Context);
  if (!object) { throw new Error("useGetComplexObject must be used within a Provider") }
  return object;
}

function MyApp() {
  const object = useMemo(() => ({ kind: "complex" }), []);

  return (
    <Context value={object}>
      <MyComponent />
    </Context>
  )
}

function MyComponent() {
  const object = useGetComplexObject();

  return (
    <div>
      <p>Current object: {object.kind}</p>
    </div>
  )
}

test('складний контекст з провайдером і без нього', () => {
  console.log('з провайдером:', render(<MyApp />).container.textContent)
  try {
    render(<MyComponent />)
  } catch (error) {
    console.log('без провайдера:', String(error))
  }
})
```

```text
з провайдером: Current object: complex
без провайдера: Error: useGetComplexObject must be used within a Provider
```

Без провайдера хук кинув помилку зі зрозумілим текстом, як і `useLibrary` у лекції.

### `createContext`: окрема сторінка

**Де читати:** [react.dev/reference/react/createContext](https://react.dev/reference/react/createContext). Сторінка
`Using TypeScript` цього докладно не описує, а заготовка дня вживає.

Прочитайте лише `Reference`. Найважливіше там таке: сам об'єкт контексту не містить даних, а лише позначає, який саме
контекст читають або надають. Значення надає компонент вище за допомогою `<SomeContext value={...}>`, а читає
компонент нижче за допомогою `useContext(SomeContext)`.

Там само сказано, що `SomeContext.Provider` є старим способом надавати значення, до React 19. Ви зустрінете його в
чужому коді, і означає він те саме. Заготовка дня пише новий варіант.

### `Example Hooks`: `useMemo` і `useCallback`

Обидва розділи починаються приміткою, що React Compiler запам'ятовує значення сам, тому вручну ці хуки часто не
потрібні. Це тема фази 2. Для типів досить знати, що результат `useMemo` виводиться з функції, а явний параметр можна
додати.

Для `useCallback` є практична порада. Параметри функції в суворому режимі потрібно описати, бо їх немає звідки
вивести. Сторінка показує зручний запис із типом обробника:

Файл `spa/src/lab/f1-d06/docs-use-callback.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d06/docs-use-callback.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState, useCallback } from 'react';
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

// Код узято зі сторінки Using TypeScript, розділ useCallback. Прибрано лише export default.
function Form() {
  const [value, setValue] = useState("Change me");

  const handleChange = useCallback<React.ChangeEventHandler<HTMLInputElement>>((event) => {
    setValue(event.currentTarget.value);
  }, [setValue])

  return (
    <>
      <input value={value} onChange={handleChange} />
      <p>Value: {value}</p>
    </>
  );
}

test('Form із useCallback', () => {
  render(<Form />)
  fireEvent.change(screen.getByRole('textbox'), { target: { value: 'Кобзар' } })
  console.log(screen.getByText(/Value/).textContent)
})
```

```text
Value: Кобзар
```

Тест змінює значення поля через `fireEvent.change`, і абзац під полем показує нове значення. Той самий тип можна
писати і без `useCallback`, як показала лекція в частині 2 у файлі `handler-type.tsx`. Приклад читає
`event.currentTarget.value`.

### `useRef`: окрема сторінка

**Де читати:** [react.dev/reference/react/useRef](https://react.dev/reference/react/useRef). Плану дня цей хук
потрібен, а на сторінці `Using TypeScript` його немає.

Прочитайте `Reference` і `Manipulating the DOM with a ref`. Докладно цей хук вивчає день 15 цієї фази, тому сьогодні
запам'ятайте лише таке. `useRef` повертає об'єкт з одним полем `current`, і цей об'єкт лишається тим самим між
рендерами. Якщо передати його в атрибут `ref` тега, React сам заповнить `current` вузлом DOM. Розділ `Caveats`
забороняє читати й писати `ref.current` під час рендеру, бо це робить компонент нечистим, як пояснювала лекція
попереднього дня.

Типів ця сторінка майже не описує. Те, що потрібно вам, перевірено запуском `tsc`: `useRef<HTMLInputElement>(null)`
дає поле типу `HTMLInputElement | null`, `box.current.focus()` дає `TS18047`, а `box.current?.focus()` компілюється.

### `Useful Types`: `DOM Events`

Сторінка каже те саме, що лекція: тип події зазвичай виводиться з обробника в атрибуті, а для винесеної функції його
треба написати самим. Ось приклад сторінки з таким обробником:

Файл `spa/src/lab/f1-d06/docs-dom-events.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d06/docs-dom-events.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react';
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

// Код узято зі сторінки Using TypeScript, розділ DOM Events. Прибрано лише export default.
function Form() {
  const [value, setValue] = useState("Change me");

  function handleChange(event: React.ChangeEvent<HTMLInputElement>) {
    setValue(event.currentTarget.value);
  }

  return (
    <>
      <input value={value} onChange={handleChange} />
      <p>Value: {value}</p>
    </>
  );
}

test('Form з винесеним обробником', () => {
  render(<Form />)
  fireEvent.change(screen.getByRole('textbox'), { target: { value: 'Кобзар' } })
  console.log(screen.getByText(/Value/).textContent)
})
```

```text
Value: Кобзар
```

Перелік усіх типів подій сторінка дає посиланням на файл `index.d.ts`. Спосіб знайти потрібний тип такий: подивіться
підказку редактора над обробником. Це редакторна можливість, і запуском ми її не перевіряли. Якщо подію в переліку не
знайдено, є базовий тип `React.SyntheticEvent`. Але поглиблення до практики цієї частини показує, що у нього
`e.target` є просто `EventTarget`, без поля `value`, тому точний тип кращий.

### `FormEvent` і `SubmitEvent`: файл типів

**Де читати:** файл `spa/node_modules/@types/react/index.d.ts`, пошук за назвою типу. Сторінка `Using TypeScript` про
ці типи не каже, а план дня називає перший із них.

Над `FormEvent` у файлі стоїть позначка `@deprecated` із текстом, що такої події насправді не існує, і перелік замін:
`ChangeEvent`, `InputEvent`, `SubmitEvent` або `SyntheticEvent`. Сам атрибут `onSubmit` описано через
`SubmitEventHandler`. Тому `React.SubmitEvent<HTMLFormElement>` є точнішим типом, і в ньому є поле `submitter`.

Над `ChangeEvent` є інший коментар, який варто прочитати: поле `target` там описано так само, як `currentTarget`, хоча
для обробника на батькові це неправильно, і лишено так до React 20 заради сумісності. Лекція показала наслідок
запуском на обробнику зміни, поставленому на форму.

### `Useful Types`: `Children`

Сторінка описує два шляхи. `React.ReactNode` є дуже широким об'єднанням усього, що можна передати в JSX.
`React.ReactElement` є лише елементами JSX, без рядків чи чисел. Сторінка показує обидва шляхи лише описом пропсів. Ми
поклали обидва описи в один файл, дописали до кожного компонент і передали кожному звичайний текст:

Файл `spa/src/lab/f1-d06/docs-modal-props.tsx`:

```tsx
// Два варіанти опису зі сторінки Using TypeScript, розділ Children, і компонент, який ми дописали для перевірки.
interface ModalRendererProps {
  title: string;
  children: React.ReactNode;
}

interface StrictModalRendererProps {
  title: string;
  children: React.ReactElement;
}

function ModalRenderer({ title, children }: ModalRendererProps) {
  return <section><h2>{title}</h2>{children}</section>
}

function StrictModalRenderer({ title, children }: StrictModalRendererProps) {
  return <section><h2>{title}</h2>{children}</section>
}

export const wide = <ModalRenderer title="Книжка">просто текст</ModalRenderer>
export const narrow = <StrictModalRenderer title="Книжка">просто текст</StrictModalRenderer>
```

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/docs-modal-props.tsx(21,59): error TS2747: 'StrictModalRenderer' components don't accept text as child elements. Text in JSX has the type 'string', but the expected type of 'children' is 'ReactElement<unknown, string | JSXElementConstructor<any>>'.
```

Текст підійшов до `ReactNode`, а до `ReactElement` ні.

Є важливе зауваження: типами неможливо сказати, що компонент приймає лише певні елементи, наприклад лише `<li>`.
Лекція показує цю межу, а заодно й помилки `TS2747` і `TS2746`. Посилання на Playground показує обидва варіанти з
перевіркою типів, якщо ви хочете подивитися без свого проєкту.

### `Useful Types`: `Style Props`

`React.CSSProperties` описує об'єкт для пропа `style`. Сторінка радить цей тип заради підказок редактора й перевірки
назв властивостей. Запис `{ colour: 'red' }` дає `TS2561` із підказкою `color`, як показує файл `busy-button.tsx` у
лекції дня, розділ «Пропси звичайного тега».

### `Further learning`

Сторінка називає чотири джерела: посібник TypeScript, нотатки про нові версії, спільнотну шпаргалку React TypeScript
Cheatsheet і спільноту Discord. Шпаргалка корисна, коли потрібно знайти рідкісний випадок, але це не офіційний текст,
тому звіряйте її з версією `@types/react` у своєму проєкті.

## How to Design Programs, `3.1 Designing Functions`

**Де читати:** [розділ у книжці](https://htdp.org/2023-8-14/Book/part_one.html#%28part._sec~3adesign-func%29). Сервер
цього матеріалу називається `htdp-book`.

**Що це за текст.** Це книжка How to Design Programs, друге видання, авторів Matthias Felleisen, Robert Bruce Findler,
Matthew Flatt і Shriram Krishnamurthi, видавництва MIT Press, 2018 року. Її приклади написано навчальною мовою BSL,
схожою на Lisp. Розбір лише коротко переказує цей розділ, а оригінал читайте за посиланням.

**Якщо часу мало,** цей розділ докладно переказує розбір читання до першого дня фази. Сьогодні знайдіть у `The Design
Process` другий крок, де йдеться про сигнатуру, і подивіться таблицю нижче.

### Крок «сигнатура»

Книжка описує сигнатуру як коментар, який каже читачеві, скільки вхідних значень отримує функція, з яких наборів даних
вони беруться і що вона повертає. Запис виглядає як рядок на зразок `; String -> Number`.

Головна різниця між книжкою й вашим проєктом така: у мові BSL сигнатура є лише коментарем, який ніхто автоматично не
звіряє. Порушення видно лише тоді, коли приклад упаде. У TypeScript сигнатура стоїть у самому коді, і `tsc` перевіряє
її для кожного виклику й для тіла функції. Саме тому заготовка дня вимагає сигнатуру в коді, а перевірка дня в частині
3 дивиться, чи вона там є.

### `The Design Process` у сьогоднішній заготовці

| Крок у книжці | Що він просить | Де це в заготовці дня |
|---------------|----------------|-----------------------|
| подати інформацію даними | записати опис даних | типи `Task`, `CardProps`, `StatusCardProps`, `TaskListProps`, `NameFormProps`, `User`, `CurrentUserValue` |
| сигнатура, призначення, заголовок | сказати, що функція отримує й повертає, одним реченням сказати, що вона показує, написати заглушку | тип пропсів у коді, `useCurrentUser(): CurrentUserValue`, коментар над функцією |
| приклади | наперед записати очікуваний результат | `examples.test.tsx`, а для типів рядки під `// @ts-expect-error` |
| перелік вхідних даних | записати те, з чого будується результат | коментар `// Вхідні дані: …` у тілі |
| код | замінити заглушку | ваш код за підказками в коментарях |
| перевірка | запустити приклади | `npx vitest run src/lessons/f1-d06` і `npx tsc --noEmit -p tsconfig.app.json` |

Файли з цієї таблиці ви створюєте в різних частинах дня: `Components.tsx` і `examples.test.tsx` у частині 1,
`NameForm.tsx` у частині 2, а `CurrentUser.tsx` і `CurrentUserProvider.tsx` у частині 3. Зразком усіх кроків сьогодні
є компонент `Card`. Прикладів для компілятора в книжці немає, бо в BSL немає компілятора типів. Це ваше доповнення до
рецепта, і лекція пояснює в частині 3, розділ «Приклади для компілятора», чому воно потрібне.

## Перевірте себе

**1. Що станеться, якщо зробити описку в типі у вікні з кодом на сторінці `Using TypeScript`?**

<details><summary>Відповідь</summary>

Нічого: ці вікна запускають код, але не перевіряють типів. Щоб побачити помилку, треба перенести приклад у проєкт і
запустити `tsc` або відкрити TypeScript Playground.

</details>

**2. Сторінка радить `useReducer<State>(stateReducer, initialState)` як явний варіант. Що скаже `tsc` у вашому проєкті
і що робити?**

<details><summary>Відповідь</summary>

`TS2558: Expected 2 type arguments, but got 1`, бо в `@types/react` 19.3 у хука два параметри типу. Потрібно залишити
типи в сигнатурі редюсера й на початковому стані, а параметр хука не писати.

</details>

**3. У прикладі сторінки стоїть `data: any` у типі `RequestState`. Чому не можна просто скопіювати цей рядок у
завдання дня?**

<details><summary>Відповідь</summary>

Слово `any` вимикає перевірку для поля, тому помилку знайдуть лише під час роботи. У завданні дня його ловлять і пошук
`grep -rnw any`, і рядок рецепта. Потрібен справжній опис даних.

</details>

**4. Чому `createContext<ComplexObject | null>(null)` створює незручність, і як сторінка її прибирає?**

<details><summary>Відповідь</summary>

Кожен, хто читає такий контекст, змушений обробляти `null`. Сторінка радить один хук, який перевіряє значення під час
роботи й кидає помилку. Після цієї перевірки тип результату не містить `null`, тому всім споживачам перевірка вже не
потрібна.

</details>

**5. Чому `React.FormEvent` не є помилкою компіляції, але редактор його закреслює?**

<details><summary>Відповідь</summary>

Тип досі існує й сумісний з атрибутом `onSubmit`, але у файлі типів він має позначку `@deprecated`, бо такої події
насправді немає. Для відправлення форми точніший тип `React.SubmitEvent<HTMLFormElement>`.

</details>

**6. Чим сигнатура в книжці відрізняється від сигнатури у вашому файлі?**

<details><summary>Відповідь</summary>

У книжці вона є коментарем, і порушення видно лише через приклади. У TypeScript вона є частиною коду, тому `tsc`
перевіряє її для тіла функції й кожного виклику без запуску програми.

</details>
