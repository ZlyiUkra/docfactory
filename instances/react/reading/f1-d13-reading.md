# Розбір читання. Фаза 1, день 13. Редюсер

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де в чужих текстах що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Читайте в такому порядку: спершу лекцію, потім `Extracting State Logic into a Reducer`, а довідник `useReducer`
тримайте поруч, коли пишете код. Специфікацій у сьогоднішньому читанні немає.

Приклади в документації React написані на JavaScript, а ваш проєкт написано на TypeScript. Приклади цього розбору
запущено на Node 26 або в Vitest під jsdom на React 19.3, а не в браузері. Кожен приклад лежить у тій самій теці
`spa/src/lab/f1-d13/`, що й приклади лекції. Над файлом стоїть команда, яку виконують із теки `spa`, а під ним те, що
надрукував запуск. Приклади зі сторінок документації лежать у файлах `.test.jsx`, тобто лишаються на JavaScript, як на
сторінці, і `tsc` їх не перевіряє. Що саме в них змінено, сказано в коментарі над кодом.

## `Extracting State Logic into a Reducer`

**Де читати:**
[react.dev/learn/extracting-state-logic-into-a-reducer](https://react.dev/learn/extracting-state-logic-into-a-reducer).

**Що це за текст.** Це глава навчального розділу React про перенесення логіки стану з обробників в одну функцію. Вона
веде один приклад, список задач, через три кроки, а далі порівнює `useState` і `useReducer`. Сторінка довга, бо код
того самого прикладу повторюється кілька разів, і читається швидше, ніж здається.

**Якщо часу мало,** прочитайте три кроки в `Consolidate state logic with a reducer`, а також `Comparing useState and
useReducer` і `Writing reducers well`.

### `Consolidate state logic with a reducer`

Глава починає з компонента `TaskApp`, у якому три обробники додають, змінюють і видаляють задачі. Кожен із них
викликає `setTasks`. Тут проблема в іншому, ніж у лекції про пральну машину: поле одне, але логіка оновлення стоїть у
трьох місцях. Глава каже, що зі зростанням компонента цієї логіки стає дедалі більше.

**`Step 1: Move from setting state to dispatching actions`.** Головна думка кроку: обробник каже не «що робити», а «що
зробила людина». Об'єкт, переданий у `dispatch`, називається **action**, тобто дія. Він є звичайним об'єктом
JavaScript, а сторінка радить класти в нього мінімум інформації про те, що сталося. Примітка `Note` додає домовленість
про рядок `type` і просить обирати назву, яка каже, що сталося.

**`Step 2: Write a reducer function`.** Сигнатура функції проста: `(state, action) => наступний стан`. Сторінка спершу
пише код через `if`, а потім переписує його через `switch`. Примітка біля цього коду пояснює дві речі. Перша: кожен
`case` варто обгорнути фігурними дужками, щоб оголошені змінні не конфліктували. Друга: `case` зазвичай закінчують
`return`, бо інакше виконання **fall through**, тобто проходить далі до наступного `case`. Що кажуть про обидві помилки
`tsc` і Node, показує частина 2 лекції.

**`Why are reducers called this way?`.** Цей згорнутий блок варто прочитати. Він показує, що назву взято від методу
масиву `reduce`, і запускає `reduce` прямо на списку дій, щоб отримати стан. Лекція «Масиви й об'єкти функційно»
пояснила цей метод. Останнє речення блоку зауважує, що React робить схоже.

**`Step 3: Use the reducer from your component`.** Рядок `useState` заміняється рядком `useReducer`. Перший аргумент є
редюсером, а другий є початковим станом. Глава далі переносить редюсер в окремий файл і повторює всі файли прикладу.
Тому той самий код зустрічається тричі, і вдруге читати його не обов'язково. Останнє речення розділу є формулою:
обробники кажуть, що сталося, а редюсер вирішує, як оновити стан.

### `Comparing useState and useReducer`

**Де читати:** [розділ тієї самої
глави](https://react.dev/learn/extracting-state-logic-into-a-reducer#comparing-usestate-and-usereducer), яку ви читали
в частині 1.

Це список із п'яти ознак: `Code size`, `Readability`, `Debugging`, `Testing`, `Personal preference`. Лекція зводить їх
у таблицю. Зверніть увагу на пункт `Testing`: редюсер є чистою функцією, тому його можна експортувати й перевірити
окремо. Цей самий пункт додає застереження, що загалом компоненти краще перевіряти в реалістичнішому середовищі, а для
складної логіки оновлення перевірка редюсера корисна. Саме тому у вашому дні є обидва види перевірок.

Останнє речення пункту `Personal preference` каже, що обидва хуки рівноцінні й між ними можна переходити. Завершальний
абзац дозволяє поєднувати `useState` і `useReducer` в одному компоненті.

### `Writing reducers well`

Дві поради, і кожна стала частиною вашої практики. Перша: **Reducers must be pure**, редюсери мусять бути чистими.
Сторінка пояснює причину: як і функції-оновлювачі, редюсери виконуються під час рендеру, а дії чекають у черзі до
наступного рендеру. Друга: **Each action describes a single user interaction**, кожна дія описує одну взаємодію
людини. Приклад говорить про кнопку скидання на формі з п'ятьма полями. Журнал дій при цьому має бути настільки ясним,
щоб за ним можна було відтворити порядок подій.

### `Writing concise reducers with Immer`

Сторінка показує `useImmerReducer`, де в редюсері можна змінювати чернетку присвоєннями. Лекція «Об'єкти й масиви в
стані» пояснила Immer, а в проєкті цього курсу його не встановлено, тому цей розділ можна пропустити.

### `Recap` і `Challenges`

`Recap` перелічує три кроки й дві поради. Вправи такі.

| Вправа | Що вона тренує | Чи робити сьогодні |
|--------|----------------|--------------------|
| `Dispatch actions from event handlers` | написати `dispatch` в обробниках чату | так, вона коротка |
| `Clear the input on sending a message` | одна дія змінює кілька полів | так, бо це прямий тренажер |
| `Restore input values when switching between tabs` | чернетки для кожного одержувача в стані | за бажанням, бо вона добре поєднує цей день із попереднім |
| `Implement useReducer from scratch` | написати власний `useReducer` через `useState` | за бажанням, бо вона добре показує, що редюсер не є особливою магією |

**Навіщо це вам.** Три кроки цієї глави є прямою інструкцією до першого пункту плану дня, а `Writing reducers well`
пояснює приховані перевірки чистоти у файлі `recipe.test.tsx`, який ви додасте в частині 2.

## Довідник `useReducer`: `Caveats` і `Troubleshooting`

**Де читати:** [react.dev/reference/react/useReducer](https://react.dev/reference/react/useReducer).

**Що це за текст.** Це довідник, тобто точний опис хука, а не навчальний текст. Його не треба читати підряд. Розділ
`Reference` описує аргументи, розділ `Usage` показує приклади, а `Troubleshooting` перелічує типові проблеми.

**Якщо часу мало,** прочитайте два списки `Caveats` і перший та останній розділи `Troubleshooting`.

### `useReducer(reducer, initialArg, init?)`: `Parameters` і `Returns`

Аргументів три. Перший є редюсером, другий є значенням, з якого обчислюється початковий стан, а третій необов'язковий
аргумент `init` є функцією, яка обчислює цей стан. Знак питання в заголовку означає необов'язковий аргумент. Хук
повертає масив із двох значень: поточний стан і `dispatch`. Ось перший приклад довідника у файлі тесту. Тест двічі
клацає кнопку й друкує абзац:

Файл `spa/src/lab/f1-d13/docs-age.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d13/docs-age.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useReducer } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код узято з довідника useReducer, розділ Adding a reducer to a component. Прибрано лише export default.
function reducer(state, action) {
  if (action.type === 'incremented_age') {
    return {
      age: state.age + 1
    };
  }
  throw Error('Unknown action.');
}

function Counter() {
  const [state, dispatch] = useReducer(reducer, { age: 42 });

  return (
    <>
      <button onClick={() => {
        dispatch({ type: 'incremented_age' })
      }}>
        Increment age
      </button>
      <p>Hello! You are {state.age}.</p>
    </>
  );
}

test('Counter із редюсером', async () => {
  const user = userEvent.setup() // цей об'єкт натискає кнопки замість людини
  render(<Counter />)
  await user.click(screen.getByRole('button'))
  await user.click(screen.getByRole('button'))
  console.log(screen.getByRole('paragraph').textContent)
})
```

```text
Hello! You are 44.
```

Початковий вік 42, а кожне клацання надсилає дію `incremented_age`, тому після двох клацань на екрані 44. Наприкінці
редюсера стоїть `throw Error('Unknown action.')`: так довідник радить зустрічати дію, якої редюсер не знає.

### `Caveats` до хука

У цьому списку три пункти. Перший нагадує правило хуків: виклик лише на верхньому рівні компонента. Другий каже, що
`dispatch` має сталу тотожність, тому його часто не вказують у залежностях ефекту. Третій є ключовим для сьогоднішньої
теми: у Strict Mode React викликає редюсер і ініціалізатор двічі, лише під час розробки, а результат одного виклику
ігнорується.

### `Caveats` до функції `dispatch`

Цей список окремий і стоїть нижче. Перший пункт каже, що `dispatch` оновлює змінну лише для наступного рендеру. Другий
пояснює порівняння через `Object.is` і те, що React інколи мусить викликати компонент, перш ніж пропустити результат.
Як це виглядає, показує в теорії цієї частини блок «Те саме посилання — дітей не перемальовано». Третій пункт нагадує
про пакетування: екран оновлюється після завершення обробника, і лекція показує одне клацання з двома діями й одним
рендером.

### `Writing the reducer function`

Цей розділ у `Usage` дублює главу, але містить застереження `Pitfall`, на яке спирається перша пастка наприкінці
практики. Стан лише для читання, тому запис `state.age = state.age + 1` разом із `return state` є помилкою, а
правильно повернути новий об'єкт. Дія, як тут сказано, має містити мінімум інформації, потрібної редюсеру.

### `Avoiding recreating the initial state`

**Де читати:** [розділ довідника
`useReducer`](https://react.dev/reference/react/useReducer#avoiding-recreating-the-initial-state).

Цей розділ пояснює третій аргумент. Запис `useReducer(reducer, createInitialState(username))` викликає функцію на
кожному рендері. Запис `useReducer(reducer, username, createInitialState)` передає саму функцію. Лекція показує
заміром: за три рендери перший запис дав три виклики, а другий один. Якщо функції не потрібен аргумент, сторінка
радить передати другим аргументом `null`.

### `Troubleshooting`

Шість розділів описують шість проблем.

| Розділ | Що сталося | Що сторінка радить |
|--------|------------|--------------------|
| `I've dispatched an action, but logging gives me the old state value` | змінна в обробнику стара | обчислити наступний стан викликом `reducer(state, action)` |
| `I've dispatched an action, but the screen doesn't update` | стан змінено й повернуто той самий об'єкт | повертати новий об'єкт |
| `A part of my reducer state becomes undefined after dispatching` | гілка не скопіювала решту полів | додати `...state` |
| `My entire reducer state becomes undefined after dispatching` | немає `return` або дія не збіглася з жодним `case` | кинути помилку наприкінці функції або взяти TypeScript |
| `I'm getting an error: "Too many re-renders"` | `dispatch` викликано під час рендеру | передати обробник, а не результат його виклику |
| `My reducer or initializer function runs twice` | так працює Strict Mode | зробити функцію чистою |

Останній розділ варто прочитати повністю, але спершу запишіть відповідь на загадку в теорії цієї частини: приклад у
ньому дуже схожий на неї, а нижче сторінка пояснює, що виходить. Там є важливе речення: чистими мають бути лише
компонент, ініціалізатор і редюсер, а обробники подій чистими бути не зобов'язані, тому React ніколи не викликає їх
двічі.

Розділ про старе значення варто побачити в роботі. Ось обробник із цього розділу в тому самому компоненті. Тест
клацає кнопку один раз:

Файл `spa/src/lab/f1-d13/docs-old-state.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d13/docs-old-state.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useReducer } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Редюсер і компонент узято з довідника useReducer, розділ Adding a reducer to a component, а обробник handleClick
// складено з двох фрагментів розділу I've dispatched an action, but logging gives me the old state value. Рядок із
// таймером на п'ять секунд прибрано, а решту рядків і коментарі сторінки залишено.
function reducer(state, action) {
  if (action.type === 'incremented_age') {
    return {
      age: state.age + 1
    };
  }
  throw Error('Unknown action.');
}

function Counter() {
  const [state, dispatch] = useReducer(reducer, { age: 42 });

  function handleClick() {
    console.log(state.age);  // 42

    const action = { type: 'incremented_age' };
    dispatch(action); // Request a re-render with 43
    console.log(state.age);  // Still 42!

    const nextState = reducer(state, action);
    console.log(state);     // { age: 42 }
    console.log(nextState); // { age: 43 }
  }

  return (
    <>
      <button onClick={handleClick}>
        Increment age
      </button>
      <p>Hello! You are {state.age}.</p>
    </>
  );
}

test('стан у працюючому обробнику', async () => {
  const user = userEvent.setup() // цей об'єкт натискає кнопки замість людини
  render(<Counter />)
  await user.click(screen.getByRole('button'))
  console.log('на екрані після клацання:', screen.getByRole('paragraph').textContent)
})
```

```text
42
42
{ age: 42 }
{ age: 43 }
на екрані після клацання: Hello! You are 43.
```

Обидва рядки `state.age` надрукували 42, бо обробник бачить знімок свого рендеру. Виклик `reducer(state, action)` дав
43 заздалегідь, і екран після клацання показує те саме число. Розділ містить ще й таймер `setTimeout`, який теж бачить
старе значення. Лекція «Рендер, коміт і знімок стану» пояснила, чому так: кожен рендер має свій знімок.

**Навіщо це вам.** Пастки практики майже збігаються з цією таблицею. Коли тест падає, спершу подивіться сюди: за
симптомом легко знайти причину.

## Що ще трапляється в заготовці, але не задано в читанні

Цих сторінок немає у списку «Читати», бо вам потрібно лише кілька рядків. Вони допоможуть зрозуміти `checks.ts` і
`checks.test.ts`.

### `Modules: TypeScript` у документації Node

**Де читати:** [nodejs.org/api/typescript.html](https://nodejs.org/api/typescript.html). Сервер цього матеріалу
називається `nodejs-docs`.

Лекція пояснює стирання типів і його межі. На сторінці вас цікавлять два розділи. `Type stripping` пояснює, що Node
виконує файли лише зі стиранним синтаксисом, а також те, що розширення в імпорті обов'язкове. `Importing types without
type keyword` пояснює, чому імпорт типу без слова `type` дає помилку під час виконання. Угорі сторінки стоїть історія
змін: там видно, що стирання типів стало стабільним у Node 24.12. Посилання веде на найновішу версію документації,
тому в переліку версій оберіть гілку 26, яка стоїть у вашому проєкті.

### `console.assert()` на MDN

**Де читати:**
[developer.mozilla.org/.../console/assert_static](https://developer.mozilla.org/en-US/docs/Web/API/console/assert_static).
Сервер цього матеріалу називається `mdn-docs`.

Сторінка коротка. Метод пише повідомлення про помилку в консоль, якщо умова хибна, а якщо умова істинна, нічого не
відбувається. Першим аргументом іде умова, а далі йдуть значення, які треба надрукувати. Лекція показує, що в Node 26
такий рядок іде в потік `stderr`, а програма не зупиняється. У Chromium так само: повідомлення стоїть у консолі, а
програма йде далі.

### Запуск окремого процесу в `checks.test.ts`

**Де читати:** [Node,
`child_process`](https://nodejs.org/api/child_process.html#child_processspawnsynccommand-args-options). Сервер той
самий, `nodejs-docs`.

Цей файл ви не змінюєте, але варто знати, що він робить. Функція `spawnSync` запускає окрему програму й чекає
завершення. Значення `process.execPath` є шляхом до поточного Node. Ось той самий запис на файлі `check.ts` з лекції,
який лежить у тій самій теці:

Файл `spa/src/lab/f1-d13/spawn-check.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d13/spawn-check.test.ts --disable-console-intercept`:

```ts
// @vitest-environment node
/// <reference types="node" />
import { spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { test } from 'vitest'

test('окремий процес', () => {
  const file = fileURLToPath(new URL('./check.ts', import.meta.url))
  const run = spawnSync(process.execPath, [file], { encoding: 'utf-8' })
  console.log({ status: run.status, stdout: run.stdout, stderr: run.stderr })
  console.log('window у цьому файлі:', typeof globalThis.window)
})
```

```text
{
  status: 0,
  stdout: 'кінець файла\n',
  stderr: 'Assertion failed: навмисно хибна перевірка\n'
}
window у цьому файлі: undefined
```

Перший рядок файла просить Vitest запустити цей файл у Node, а не в jsdom, тому `window` тут немає. Це описує сторінка
[Vitest, Test Environment](https://vitest.dev/guide/environment). Сервер цього матеріалу називається `vitest-docs`.
Другий рядок підключає типи Node, щоб `tsc` знав про `node:child_process` і `process`. Ці типи лежать у пакеті
`@types/node`, який поставив шаблон Vite.

У самому `checks.test.ts` стоїть запис `new URL("../checks.ts", import.meta.url)`. Він будує шлях від файла тесту, а
не від теки, з якої запущено команду. Завдяки цьому тест працює незалежно від того, де ви його запускаєте.

### `@ts-expect-error`, `?raw` і `toBeDisabled`

Лекція «TypeScript у React» пояснила `@ts-expect-error`: компілятор вважає помилку в наступному рядку очікуваною, а
якщо помилки немає, скаржиться вже на сам коментар. Тому рядки у функції `TypeExamples` є справжньою перевіркою: якщо
ви випадково зробите тип дії ширшим, `tsc` це покаже. Лекція «Пропси й умовний рендер» пояснила запис `?raw`, яким
`recipe.test.tsx` читає ваш код як текст.

Матчер `toBeDisabled` із пакета [jest-dom](https://github.com/testing-library/jest-dom) перевіряє, що елемент
вимкнений. Роль `alert`, за якою тест знаходить повідомлення про промокод, дає атрибут `role="alert"` у заготовці.
Сервер цього матеріалу називається `testing-library-docs`.

## Перевірте себе

**1. Що сторінка радить класти в дію?**

<details><summary>Відповідь</summary>

Мінімум інформації про те, що сталося. За домовленістю це рядок `type` з назвою події, а додаткові дані лежать в інших
полях.

</details>

**2. Чому сторінка радить фігурні дужки в кожному `case` і що станеться без `return`?**

<details><summary>Відповідь</summary>

Дужки не дають змінним із різних гілок конфліктувати. Без `return` виконання проходить далі до наступного `case`.

</details>

**3. Звідки взялася назва «редюсер»?**

<details><summary>Відповідь</summary>

Від методу масиву `reduce`. Функція, яку йому передають, отримує результат на цей момент і елемент, а повертає
наступний результат. Редюсер так само отримує стан і дію та повертає наступний стан.

</details>

**4. Які дві поради дає розділ `Writing reducers well`?**

<details><summary>Відповідь</summary>

Редюсер мусить бути чистим, бо виконується під час рендеру. Кожна дія описує одну взаємодію людини, навіть якщо вона
змінює багато даних.

</details>

**5. Що в Strict Mode відбувається з результатами двох викликів редюсера?**

<details><summary>Відповідь</summary>

React використовує результат одного виклику й ігнорує результат другого. Це відбувається лише в режимі розробки.

</details>

**6. Стан раптом став `undefined` після дії. Що каже про це довідник?**

<details><summary>Відповідь</summary>

Найімовірніше, в якійсь гілці бракує `return` або тип дії не збігся з жодним `case`. Довідник радить кинути помилку
наприкінці функції або взяти TypeScript.

</details>

**7. Що робить коментар `// @vitest-environment node` у файлі тесту?**

<details><summary>Відповідь</summary>

Він просить Vitest виконати цей файл у Node, а не в jsdom. Тому там доступні `node:child_process` і `process`, а
`window` немає.

</details>

**8. Які записи Node не виконує без сторонніх пакетів, навіть якщо `tsc` їх приймає в іншому налаштуванні?**

<details><summary>Відповідь</summary>

Записи, які потребують заміни коду, наприклад `enum`. Імпорт без розширення теж не працює, а імпорт типу без слова
`type` дає помилку під час виконання.

</details>
