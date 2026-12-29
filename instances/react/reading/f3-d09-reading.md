# Розбір читання. Фаза 3, день 9. Форми в React 19

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні чотири сторінки довідника React. Дві описують вбудовані компоненти браузера, `<form>` і `<input>`:
як форма викликає функцію з даними полів і як поле тримає значення. Дві описують хуки: `useActionState` тримає
результат відправлення, а `useFormStatus` дає кнопці всередині форми знати, що форма надсилається.

Перед розділами кожної частини дня прочитайте її частину лекції. У частині 1 читайте зі сторінки `<form>` розділи
`Props`, `Handling form submission with an action prop` і `My form fields are cleared after submission`, а потім один
розділ сторінки `<input>`. У частині 2 читайте зі сторінки `<form>` розділ `Preserving form values after an Action`, а
потім сторінку `useActionState`. У частині 3 читайте `useFormStatus`. Сторінка `<form>` займає 15 хвилин,
`useActionState` 15, `useFormStatus` 10, розділ сторінки `<input>` 5.

Ці сторінки є й на сервері документації `react-docs`, який знає React до 19.3. Він тримає дві їхні редакції: для React
19.2 і новішу. У новішій перший аргумент `useActionState` названо `reducerAction`, а функцію запуску —
`dispatchAction`; у редакції 19.2 вони звалися `fn` і `formAction`. Суть та сама, а розбір бере новішу редакцію, бо у
вашому `spa` стоїть React 19.3.1. Ми запустили два приклади цих сторінок: `updateName` зі сторінки `useActionState` і
кнопку `Submit` зі сторінки `useFormStatus`. Код і вивід обох стоять у відповідних розділах; вивід отримано в React
19.3.1 і Vitest 5.1.2 із середовищем jsdom, тобто з імітацією браузера всередині Node. Тексти документації React
поширюються за ліцензією CC-BY 4.0, а код прикладів — за ліцензією MIT, тому приклади наведено дослівно.

## React: `<form>`

### `Reference`: `Props`

**Де читати:** [react.dev/reference/react-dom/components/form](https://react.dev/reference/react-dom/components/form).

**Що це за текст.** Довідникова сторінка вбудованого компонента `<form>`: його пропси і способи обробити відправлення.

**Якщо часу мало,** прочитайте `Props`, `Handling form submission with an action prop` і `My form fields are cleared
after submission`. Розділ `Preserving form values after an Action` знадобиться в частині 2.

Розділ `Props` описує три пропси. `action` приймає або адресу, тоді форма поводиться як звичайна форма HTML, або
функцію. Якщо це функція, React запускає її в переході, і вона може бути асинхронною; React викликає її з одним
аргументом, даними надісланої форми. Проп `formAction` на кнопці відправлення перекриває `action` форми, тож у однієї
форми можуть бути дві кнопки з різними діями. `method` потрібен лише тоді, коли `action` — адреса. `onSubmit` —
звичайний обробник події.

### `Handling form submission with an action prop`

Головний розділ дня. React викликає функцію з `action` з об'єктом FormData, у якому значення кожного поля з атрибутом
`name`. Поля можуть бути некерованими, і не потрібні ні пари `value` та `onChange`, ні `onSubmit`, ні
`e.preventDefault()`. Далі розділ перелічує чотири речі, які React робить сам: запускає функцію в переході, дає
дочірнім компонентам стан відправлення через `useFormStatus`, передає кинуті помилки найближчій межі помилок і після
успішного завершення скидає некеровані поля.

### `Preserving form values after an Action` і `Other ways to control form resets`

Цей розділ стоїть на тій самій сторінці, яку ви читали в частині 1:
[react.dev/reference/react-dom/components/form](https://react.dev/reference/react-dom/components/form). Він пояснює,
як зберегти значення після скидання: тримати збережене в стані й передавати його полю як `defaultValue`. React
застосовує нові значення за замовчуванням раніше, ніж скидає форму, тож поле лишається заповненим. У прикладі зі
сторінки дія спершу чекає на сервер через `await`, а потім викликає сеттер `setTitle`, і цей виклик загорнуто ще в
один `startTransition`. Без цього оновлення стану після `await` уже не було б частиною переходу.

Підрозділ `Other ways to control form resets` перелічує чотири способи керувати скиданням.

- Можна зберігати значення лише тоді, коли перевірка не пройшла. Як це зробити, показує сторінка `useActionState`, і
  практика цієї частини бере саме цей спосіб.
- Можна обійти скидання. Тоді відправлення обробляє `onSubmit`: він викликає `e.preventDefault()` і сам запускає дію в
  `startTransition`.
- Можна скинути форму самому в потрібну мить: методом `reset()` елемента форми або функцією `requestFormReset` з
  `react-dom`.
- Можна скинути разом форму і стан компонента, змінивши його `key`.

### `Troubleshooting`: `My form fields are cleared after submission`

Коротка відповідь на найчастіше здивування: після успішної дії React скидає некеровані поля до `defaultValue`, і
повернена помилка перевірки, на відміну від кинутої, теж вважається успішним завершенням.

**Навіщо це вам.** Форма входу в практиці надсилає логін і пароль через `action`. Після невдалої спроби логін має
лишитися в полі, а пароль — очиститися. Цей розділ пояснює, чому без додаткових кроків очищуються обидва.

## React: `useActionState`

**Де читати:** [react.dev/reference/react/useActionState](https://react.dev/reference/react/useActionState).

**Що це за текст.** Довідникова сторінка хука, який тримає результат дії.

**Якщо часу мало,** прочитайте `Parameters`, `Returns`, `Caveats`, `Using with form action props`, `Handling errors` і
`My action cannot read form data`.

### `Reference`: `Parameters`, `Returns`, `Caveats`

`useActionState(reducerAction, initialState, permalink?)` отримує функцію дії, початковий стан і необов'язкову адресу
сторінки, потрібну лише для серверних компонентів. Функція дії отримує попередній стан першим аргументом і те, що
передали в `dispatchAction`, другим. `initialState` React бере лише до першого запуску дії. Хук повертає масив із
трьох значень: поточний стан, функцію `dispatchAction` і позначку `isPending`.

З розділу `Caveats` сьогодні важливі чотири пункти. React ставить виклики `dispatchAction` у чергу і виконує їх по
одному: кожна наступна дія отримує результат попередньої. Функція `dispatchAction` між рендерами та сама. Якщо дія
кидає помилку, React скасовує всі дії в черзі і показує найближчу межу помилок. У режимі `<StrictMode>` React не
викликає `reducerAction` двічі, як робить із редюсером, бо їй дозволено мати побічні ефекти, наприклад запит на
сервер. Примітка наприкінці розділу каже, що `dispatchAction` треба викликати з дії: передати в проп `action` або
загорнути в `startTransition`.

### `Using with form action props`

Розділ показує те, що робить лекція: `dispatchAction` передають у `action` форми, React сам загортає відправлення в
перехід, а функція дії отримує попередній стан і FormData. Підрозділ `Displaying validation errors and preserving form
values` повертає з дії разом із помилкою надіслану FormData, а поле бере з неї `defaultValue`. Ми запустили цей
приклад без змін: файли `UpdateName.jsx` і `api.js` скопійовано зі сторінки, а тест вводить коротке ім'я, потім довге.

Файл `spa/src/lab/f3-d09/docs/update-name/UpdateName.jsx`:

```jsx
import { useActionState } from 'react';
import { updateName } from './api.js';

const initialState = {
  error: null,
  submitted: null,
};

export default function UpdateName() {
  const [state, submitAction, isPending] = useActionState(
    updateName,
    initialState
  );

  return (
    <form action={submitAction}>
      <label>
        Name:{' '}
        <input
          name="name"
          defaultValue={state.submitted?.get('name') ?? ''}
          disabled={isPending}
        />
      </label>
      <button type="submit" disabled={isPending}>Save</button>
      {state.error && <p>{state.error}</p>}
    </form>
  );
}
```

Файл `spa/src/lab/f3-d09/docs/update-name/api.js`:

```js
export async function updateName(previousState, formData) {
  await new Promise(resolve => setTimeout(resolve, 1000));
  const name = formData.get('name');
  if (typeof name !== 'string' || name.trim().length < 3) {
    return {
      error: 'Name must be at least three characters long',
      submitted: formData,
    };
  }
  return {
    error: null,
    submitted: null,
  };
}
```

Файл `spa/src/lab/f3-d09/docs/update-name/update-name.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d09/docs/update-name/update-name.test.jsx --reporter=verbose --disable-console-intercept`:

```jsx
// Приклад зі сторінки useActionState, розділ «Displaying validation errors and preserving form values», без змін у
// UpdateName.jsx і api.js. Тест вводить коротке ім'я, потім довге, і друкує, що показує форма під час і після
// відправлення.
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test } from 'vitest'
import UpdateName from './UpdateName.jsx'

test('коротке ім\'я, потім довге', async () => {
  const user = userEvent.setup()
  render(<UpdateName />)
  const input = () => screen.getByRole('textbox')
  const show = (when) =>
    console.log(`${when}: у полі «${input().value}», поле disabled ${input().disabled}, кнопка disabled ${screen.getByRole('button').disabled}, повідомлення «${screen.queryByRole('paragraph')?.textContent ?? ''}»`)
  await user.type(input(), 'Al')
  await user.click(screen.getByRole('button', { name: 'Save' }))
  show('одразу після Save')
  await screen.findByText('Name must be at least three characters long', {}, { timeout: 2000 })
  show('після відповіді на «Al»')
  await user.type(input(), 'ice')
  await user.click(screen.getByRole('button', { name: 'Save' }))
  await new Promise((resolve) => setTimeout(resolve, 1300))
  show('після відповіді на «Alice»')
  expect(input().value).toBe('')
})
```

```text
$ npx vitest run src/lab/f3-d09/docs/update-name/update-name.test.jsx --reporter=verbose --disable-console-intercept
одразу після Save: у полі «Al», поле disabled true, кнопка disabled true, повідомлення «»
після відповіді на «Al»: у полі «Al», поле disabled false, кнопка disabled false, повідомлення «Name must be at least three characters long»
після відповіді на «Alice»: у полі «», поле disabled false, кнопка disabled false, повідомлення «»
 ✓ src/lab/f3-d09/docs/update-name/update-name.test.jsx > коротке ім'я, потім довге
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

- Одразу після клацання поле й кнопка заблоковані: приклад передає їм `disabled={isPending}`, тож під час відправлення
  нічого не можна ні змінити, ні надіслати ще раз.
- Після відповіді на «Al» з'явилася помилка, а «Al» лишилося в полі: дія повернула `submitted: formData`, і поле взяло
  `defaultValue` з неї.
- Після відповіді на «Alice» поле порожнє: дія повернула `submitted: null`, і React скинув поле до порожнього
  `defaultValue`.

### `Handling errors` і `My action cannot read form data`

`Handling errors` розрізняє очікувані помилки, які дія повертає як частину стану, і неочікувані, які вона кидає; тоді
React показує межу помилок. `My action cannot read form data` пояснює пастку з лекції: з `useActionState` FormData
стає другим аргументом дії, бо першим іде попередній стан.

**Навіщо це вам.** Функція дії форми входу в практиці повертає помилку «невірний логін або пароль» як стан і читає
поля з другого аргументу.

## React: `useFormStatus`

**Де читати:**
[react.dev/reference/react-dom/hooks/useFormStatus](https://react.dev/reference/react-dom/hooks/useFormStatus).

**Що це за текст.** Довідникова сторінка хука, який дає компоненту всередині форми стан цієї форми.

**Якщо часу мало,** прочитайте `Returns`, `Caveats` і `status.pending is never true`.

Хук не має параметрів і повертає об'єкт із чотирма полями. `pending` дорівнює `true`, поки батьківська форма надсилає
дію або виконує перехід, запущений з `onSubmit`. `data` — FormData, яку форма надсилає, або `null`, якщо відправлення
немає. `method` — `'get'` або `'post'`. `action` — функція з пропа `action` батьківської форми або `null`, якщо там
адреса чи пропа немає.

Перший приклад сторінки, розділ `Display a pending state with an action prop`, ми запустили без змін: кнопка `Submit`
окремим компонентом усередині форми, а дія `submitForm` чекає секунду. Тест клацає кнопку і друкує її текст і стан до
клацання, одразу після нього і після відповіді.

Файл `spa/src/lab/f3-d09/docs/form-status/App.jsx`:

```jsx
import { useFormStatus } from "react-dom";
import { submitForm } from "./actions.js";

function Submit() {
  const { pending } = useFormStatus();
  return (
    <button type="submit" disabled={pending}>
      {pending ? "Submitting..." : "Submit"}
    </button>
  );
}

function Form({ action }) {
  return (
    <form action={action}>
      <Submit />
    </form>
  );
}

export default function App() {
  return <Form action={submitForm} />;
}
```

Файл `spa/src/lab/f3-d09/docs/form-status/actions.js`:

```js
export async function submitForm(query) {
    await new Promise((res) => setTimeout(res, 1000));
}
```

Файл `spa/src/lab/f3-d09/docs/form-status/form-status.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d09/docs/form-status/form-status.test.jsx --reporter=verbose --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
// Приклад зі сторінки useFormStatus, розділ «Display a pending state with an action prop», без змін в App.jsx і
// actions.js. Тест клацає кнопку і друкує її текст і стан одразу після клацання і після відповіді «сервера».
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'
import App from './App.jsx'

test('Submit і pending', async () => {
  const user = userEvent.setup()
  render(<App />)
  const show = (when) =>
    console.log(`${when}: кнопка «${screen.getByRole('button').textContent}», disabled ${screen.getByRole('button').disabled}`)
  show('до клацання')
  await user.click(screen.getByRole('button'))
  show('одразу після клацання')
  await screen.findByText('Submit', {}, { timeout: 2000 })
  show('після відповіді')
})
```

```text
$ npx vitest run src/lab/f3-d09/docs/form-status/form-status.test.jsx --reporter=verbose --disable-console-intercept
до клацання: кнопка «Submit», disabled false
одразу після клацання: кнопка «Submitting...», disabled true
після відповіді: кнопка «Submit», disabled false
 ✓ src/lab/f3-d09/docs/form-status/form-status.test.jsx > Submit і pending
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Одразу після клацання кнопка показала «Submitting...» і стала заблокованою, а через секунду, коли дія завершилася,
повернулася до «Submit». Параметр `query` у `submitForm` дія не використовує: так стоїть на сторінці.

Розділ `Caveats` ставить дві умови: хук викликають у компоненті, що рендериться всередині `<form>`, і він дає стан
лише батьківської форми, а не форми, яку малює той самий компонент чи його діти. Розділ `Troubleshooting`,
`status.pending is never true`, повторює це як найчастішу причину, чому `pending` не стає `true`.

Розділ `Display a pending state with an onSubmit handler` показує, що хук працює й без `action`: якщо обробник
`onSubmit` викликає `e.preventDefault()` і запускає дію в `startTransition`, кнопка всередині форми теж бачить
`pending`. Але така форма сама не скидається. Розділ `Read the form data being submitted` показує поле `data`: форма
запиту імені пише «Requesting ...» з ім'ям, яке зараз надсилається.

**Навіщо це вам.** Кнопка «Увійти» в практиці — окремий компонент. Вона блокується через `useFormStatus`, і подвійне
клацання надсилає форму один раз, як показала лекція і в jsdom, і в Chrome.

## React: `<input>`

**Де читати:**
[react.dev/reference/react-dom/components/input](https://react.dev/reference/react-dom/components/input), розділ
`Reading the input values when submitting a form`.

**Що це за текст.** Довідникова сторінка вбудованого поля введення, з якої сьогодні потрібен один розділ.

Розділ читає значення полів старим способом, без `action`. Форма має обробник `onSubmit`: він скасовує звичайне
відправлення викликом `e.preventDefault()` і сам збирає значення полів виразом `new FormData(e.target)`, де `e.target`
— це форма, яку надсилають. Звідти два правила, які діють і для `action`. Перше правило про поля: кожне має отримати
`name`, бо саме він стає ключем у FormData. Друге правило про кнопки, і воно стоїть у рамці `Pitfall` цього розділу:
атрибут `type` кнопки `<button>` вирішує, чи надішле вона форму. Саме про це сьогоднішня загадка теорії, тому спершу
запишіть свою відповідь на неї, а рамку прочитайте після розбору загадки.

**Навіщо це вам.** Якби у формі входу поле пароля не мало `name`, пароля у FormData не було б зовсім, і перевірка
щоразу відповідала б «Пароль: щонайменше 8 символів», хоч би що людина ввела.

## Запитання для перевірки

**1. Що робить React після того, як функція з пропа `action` завершилася без кинутої помилки?**

<details><summary>Відповідь</summary>

Скидає некеровані поля форми до їхніх `defaultValue`. Повернена помилка перевірки теж вважається таким завершенням.

</details>

**2. Як у новішій редакції довідника називаються перший аргумент `useActionState` і друга річ, яку він повертає?**

<details><summary>Відповідь</summary>

`reducerAction` і `dispatchAction`. У редакції для React 19.2 вони звалися `fn` і `formAction`.

</details>

**3. Чому в прикладі `updateName` поле лишилося заповненим після помилки і порожнім після успіху?**

<details><summary>Відповідь</summary>

Після помилки дія повернула надіслану FormData, і поле взяло з неї `defaultValue`. Після успіху вона повернула
`submitted: null`, і `defaultValue` став порожнім рядком.

</details>

**4. Людина двічі клацнула кнопку форми з `useActionState`, і кнопка не блокується. У якому порядку виконаються дві
дії?**

<details><summary>Відповідь</summary>

По черзі: розділ `Caveats` каже, що React ставить виклики `dispatchAction` у чергу, і друга дія отримає результат
першої. Але до сервера дійдуть обидва запити.

</details>

**5. Компонент `LoginForm` малює `<form>` і сам викликає `useFormStatus`. Чому `pending` завжди `false`?**

<details><summary>Відповідь</summary>

Хук дає стан лише батьківської форми, тобто форми вище за деревом. Форма, яку малює сам компонент, для нього не
батьківська. Кнопку виносять в окремий компонент усередині форми.

</details>

**6. Навіщо кнопці «Показати пароль» усередині форми атрибут `type="button"`?**

<details><summary>Відповідь</summary>

Кнопка без `type` усередині форми надсилає форму. `type="button"` робить її звичайною кнопкою, яка лише викликає свій
обробник.

</details>
