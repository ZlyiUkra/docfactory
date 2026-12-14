# Розбір читання. Фаза 3, день 11. Глобальний стан

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні три групи матеріалів. Дві сторінки документації Zustand, `Introduction` і `Comparison`, кажуть, як
зібрати сховище і чим Zustand відрізняється від Redux та інших бібліотек. Стаття документації Redux «Why Redux Toolkit
is How To Use Redux Today» пояснює, чому сьогодні Redux пишуть лише через Redux Toolkit. Сторінка
`useSyncExternalStore` довідника React описує механізм, на якому стоять обидві бібліотеки і ваш стор цін із дня «Стор
поза React і перепідключення».

Читайте в такому порядку: спершу лекцію, потім Zustand `Introduction`, бо на ній стоїть практика, потім
`useSyncExternalStore`, потім Zustand `Comparison`, а статтю про Redux Toolkit наостанок. Сторінки Zustand займають 15
хвилин, `useSyncExternalStore` 15, стаття про Redux Toolkit 15.

Сервер `zustand-docs` тримає документацію Zustand від версії 1.0 до 5.0.15, а у вашому `spa` стоїть 5.1.0, яка вийшла
пізніше. Сторінки, які ми розбираємо, у версії 5.1.0 не змінилися за змістом: README, що лежить у самому пакеті
`node_modules/zustand/README.md`, описує `create`, селектори й `persist` так само. Сервер `redux-docs` тримає
документацію Redux, React Redux і Redux Toolkit; остання версія Redux Toolkit на ньому 2.13.0, у вашому `spa` 2.16.0.
Сервер `react-docs` тримає довідник React 19.3. Запускали ми приклади зі сторінок Zustand `Introduction` і
`Comparison`: їхній вивід стоїть у тих розділах. Твердження, біля яких стоять слова «наш запуск», перевірено в React
19.3.1, Vitest 5.1.0 із середовищем jsdom; код, який дав кожен результат, стоїть у лекції або в цьому розборі.
Документація й код Zustand поширюються за ліцензією MIT, тому приклади наведено дослівно.

## Zustand: `Introduction`

**Де читати:**
[zustand.docs.pmnd.rs/learn/getting-started/introduction](https://zustand.docs.pmnd.rs/learn/getting-started/introduction).

**Що це за текст.** Перша сторінка документації Zustand: що це за бібліотека, як її поставити, як створити сховище і
як читати його з компонентів.

**Якщо часу мало,** прочитайте `First create a store` і `Then bind your components, and that's it!`.

Вступ обіцяє маленьку й швидку бібліотеку з хуками, без зайвого коду, і згадує три відомі проблеми сховищ, які Zustand
розв'язує. Одна з них, «zombie child problem», — це ситуація, коли дочірній компонент читає зі сховища дані, яких уже
немає, бо батько ще не встиг рендеритися після зміни. Друга — рендер React, який перериває сам себе, з лекцій фази 2
про `useTransition`. Ці слова на сторінці стоять посиланнями, і для дня їх досить упізнати.

Розділ `First create a store` каже три речі в трьох рядках: сховище — це хук; покласти в нього можна що завгодно, і
значення, і об'єкти, і функції; функція `set` **зливає** стан, тобто додає передані поля до старих, як показав скрипт
`vanilla.ts` у лекції. Розділ `Then bind your components` додає, що хук працює в будь-якому компоненті без провайдера,
а компонент рендериться, коли змінюється вибране селектором.

Ми запустили обидва блоки коду сторінки разом. Вони стоять у файлі `App.jsx` дослівно, один за одним; сторінка нічого
не експортує, тому в кінець файла дописано один рядок `export`, щоб тест міг їх імпортувати. Код написано на
JavaScript без типів, тому і файл, і тест мають розширення `.jsx`: TypeScript у вашому `spa` таких файлів не
перевіряє, а Vitest запускає.

Файл `spa/src/lab/f3-d11/docs/bears/App.jsx`:

```jsx
import { create } from 'zustand'

const useBear = create((set) => ({
  bears: 0,
  increasePopulation: () => set((state) => ({ bears: state.bears + 1 })),
  removeAllBears: () => set({ bears: 0 }),
  updateBears: (newBears) => set({ bears: newBears }),
}))

function BearCounter() {
  const bears = useBear((state) => state.bears)
  return <h1>{bears} bears around here...</h1>
}

function Controls() {
  const increasePopulation = useBear((state) => state.increasePopulation)
  return <button onClick={increasePopulation}>one up</button>
}

export { useBear, BearCounter, Controls }
```

Файл `spa/src/lab/f3-d11/docs/bears/bears.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d11/docs/bears/bears.test.jsx --reporter=verbose --disable-console-intercept`:

```jsx
// Приклад зі сторінки Introduction документації Zustand: два блоки коду сторінки стоять у App.jsx дослівно, один за
// одним, лише в кінці дописано рядок export, щоб тест міг їх імпортувати. Тест тричі клацає «one up», а потім кличе
// дві інші дії сховища з коду, без компонента.
import { act, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'
import { BearCounter, Controls, useBear } from './App'

test('useBear з прикладу', async () => {
  const user = userEvent.setup()
  render(<><BearCounter /><Controls /></>)
  console.log('на старті:', screen.getByRole('heading').textContent)
  for (let i = 0; i < 3; i++) await user.click(screen.getByRole('button', { name: 'one up' }))
  console.log('після трьох клацань:', screen.getByRole('heading').textContent)
  act(() => useBear.getState().updateBears(10))
  console.log('після updateBears(10):', screen.getByRole('heading').textContent)
  act(() => useBear.getState().removeAllBears())
  console.log('після removeAllBears():', screen.getByRole('heading').textContent)
  console.log('ключі стану:', Object.keys(useBear.getState()).join(', '))
})
```

```text
$ npx vitest run src/lab/f3-d11/docs/bears/bears.test.jsx --reporter=verbose --disable-console-intercept
на старті: 0 bears around here...
після трьох клацань: 3 bears around here...
після updateBears(10): 10 bears around here...
після removeAllBears(): 0 bears around here...
ключі стану: bears, increasePopulation, removeAllBears, updateBears
 ✓ src/lab/f3-d11/docs/bears/bears.test.jsx > useBear з прикладу
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

- Три клацання «one up» дали три ведмеді: `increasePopulation` бере попередній стан функцією в `set`.
- `updateBears(10)` і `removeAllBears()`, викликані з коду без компонента, теж оновили заголовок: сховище живе поза
  React, і `getState()` дає доступ до його дій звідусіль.
- Ключі стану — одне число й три функції. Дії лежать у тому самому об'єкті, що й дані, і компонент `Controls` бере дію
  тим самим селектором, що й значення.

**Навіщо це вам.** Сховище практики збудоване так само: дані й дії в одному виклику `create`, а кожен компонент бере
зі сховища одне значення або одну дію.

## React: `useSyncExternalStore`

**Де читати:**
[react.dev/reference/react/useSyncExternalStore](https://react.dev/reference/react/useSyncExternalStore).

**Що це за текст.** Довідник хука, яким компонент підписується на сховище поза React. Ви вже читали його в дні «Стор
поза React і перепідключення»; сьогодні з нього потрібні два розділи, бо на цьому хуку стоять і Zustand, і React
Redux.

**Якщо часу мало,** прочитайте `Caveats` у розділі `Reference` і обидва пункти `Troubleshooting`.

Розділ `Caveats` першим пунктом каже, що знімок, який повертає `getSnapshot`, має бути незмінним: якщо дані змінилися,
треба повернути новий знімок, а якщо ні, той самий, що минулого разу. Другий пункт каже, що нова функція `subscribe`
на кожному рендері змушує React перепідписуватися, тож її оголошують поза компонентом. Третій пояснює, що буде, якщо
сховище зміниться посеред переходу `useTransition`: React викличе `getSnapshot` ще раз перед зміною документа і, якщо
значення інше, почне оновлення спочатку як невідкладне.

Розділ `Troubleshooting` має два пункти. Перший, «I'm getting an error: "The result of `getSnapshot` should be
cached"», пояснює помилку, яку лекція отримала від селектора з новим об'єктом: якщо функція знімка завжди повертає
інше значення, React рендерить компонент знову й знову. Другий, «My `subscribe` function gets called after every
re-render», показує функцію `subscribe`, оголошену всередині компонента.

**Навіщо це вам.** Для Zustand функція знімка — це ваш селектор. Тому правило з `Caveats` для вас звучить так:
селектор має повертати те саме значення, поки вибране не змінилося. Друге правило Zustand виконує за вас: його
`subscribe` створено один раз разом зі сховищем.

## Zustand: `Comparison`

**Де читати:**
[zustand.docs.pmnd.rs/learn/getting-started/comparison](https://zustand.docs.pmnd.rs/learn/getting-started/comparison).

**Що це за текст.** Порівняння Zustand з чотирма іншими бібліотеками стану: Redux, Valtio, Jotai і Recoil.

**Якщо часу мало,** прочитайте обидва розділи про Redux: `State Model (vs Redux)` і `Render Optimization (vs Redux)`.

Розділ `State Model (vs Redux)` каже, що за задумом Zustand і Redux дуже схожі: обидві будуються на незмінному стані.
Різниця в тому, що Redux вимагає обгорнути застосунок провайдером контексту, а Zustand ні. Сторінка показує той самий
лічильник тричі: на Zustand, на старому пакеті `redux` з `createStore` і `switch` у редюсері, і на Redux Toolkit з
`createSlice`. Розділ `Render Optimization (vs Redux)` каже, що й рендери обидві бібліотеки скорочують однаково:
селекторами, які ви пишете самі.

Ми запустили всі чотири лічильники розділу `State Model (vs Redux)`. Кожен блок коду сторінки стоїть у своєму файлі
дослівно, лише в кінці дописано рядок `export`. Скрипт `run.ts` додає 2 і віднімає 1 у кожному сховищі тим способом,
який задумала сторінка, і друкує стан після кожного кроку. Сервер `zustand-docs` має цю сторінку у версії 5.0.15. Node
24 сам прибирає записи типів, тому скрипт запускає просто `node`, без Vitest.

Файл `spa/src/lab/f3-d11/docs/comparison/zustand-actions.ts`:

```ts
import { create } from 'zustand'

type State = {
  count: number
}

type Actions = {
  increment: (qty: number) => void
  decrement: (qty: number) => void
}

const useCountStore = create<State & Actions>((set) => ({
  count: 0,
  increment: (qty: number) => set((state) => ({ count: state.count + qty })),
  decrement: (qty: number) => set((state) => ({ count: state.count - qty })),
}))

export { useCountStore }
```

Файл `spa/src/lab/f3-d11/docs/comparison/zustand-reducer.ts`:

```ts
import { create } from 'zustand'

type State = {
  count: number
}

type Action = {
  type: 'increment' | 'decrement'
  qty: number
}

type Actions = {
  dispatch: (action: Action) => void
}

const countReducer = (state: State, action: Action) => {
  switch (action.type) {
    case 'increment':
      return { count: state.count + action.qty }
    case 'decrement':
      return { count: state.count - action.qty }
    default:
      return state
  }
}

const useCountStore = create<State & Actions>((set) => ({
  count: 0,
  dispatch: (action: Action) => set((state) => countReducer(state, action)),
}))

export { useCountStore }
```

Файл `spa/src/lab/f3-d11/docs/comparison/redux-core.ts`:

```ts
import { createStore } from 'redux'
import { useSelector, useDispatch } from 'react-redux'

type State = {
  count: number
}

type Action = {
  type: 'increment' | 'decrement'
  qty: number
}

const countReducer = (state: State, action: Action) => {
  switch (action.type) {
    case 'increment':
      return { count: state.count + action.qty }
    case 'decrement':
      return { count: state.count - action.qty }
    default:
      return state
  }
}

const countStore = createStore(countReducer)

export { countStore }
```

Файл `spa/src/lab/f3-d11/docs/comparison/rtk.ts`:

```ts
import { createSlice, configureStore } from '@reduxjs/toolkit'

const countSlice = createSlice({
  name: 'count',
  initialState: { value: 0 },
  reducers: {
    incremented: (state, qty: number) => {
      // Redux Toolkit does not mutate the state, it uses the Immer library
      // behind scenes, allowing us to have something called "draft state".
      state.value += qty
    },
    decremented: (state, qty: number) => {
      state.value -= qty
    },
  },
})

const countStore = configureStore({ reducer: countSlice.reducer })

export { countSlice, countStore }
```

Файл `spa/src/lab/f3-d11/docs/comparison/run.ts`, запуск з теки `spa`: `node src/lab/f3-d11/docs/comparison/run.ts`:

```ts
// Чотири лічильники зі сторінки Comparison документації Zustand, розділ «State Model (vs Redux)». Кожен блок коду
// сторінки стоїть у своєму файлі дослівно, лише в кінці дописано рядок export. Скрипт додає 2 і віднімає 1 у кожному
// сховищі тим способом, який задумано на сторінці, і друкує стан після кожного кроку.
import { useCountStore as zustandActions } from './zustand-actions.ts'
import { useCountStore as zustandReducer } from './zustand-reducer.ts'
import { countStore as reduxCore } from './redux-core.ts'
import { countSlice, countStore as rtk } from './rtk.ts'

const step = (title: string, run: () => unknown) => {
  try {
    console.log(`  ${title}:`, run())
  } catch (error) {
    console.log(`  ${title}: кинуто ${(error as Error).constructor.name}: ${(error as Error).message}`)
  }
}

console.log('1. Zustand, дії в сховищі:')
step('на старті', () => zustandActions.getState().count)
step('increment(2)', () => { zustandActions.getState().increment(2); return zustandActions.getState().count })
step('decrement(1)', () => { zustandActions.getState().decrement(1); return zustandActions.getState().count })

console.log('2. Zustand, редюсер і dispatch:')
step('на старті', () => zustandReducer.getState().count)
step("dispatch increment 2", () => { zustandReducer.getState().dispatch({ type: 'increment', qty: 2 }); return zustandReducer.getState().count })
step("dispatch decrement 1", () => { zustandReducer.getState().dispatch({ type: 'decrement', qty: 1 }); return zustandReducer.getState().count })

console.log('3. Redux, старий createStore:')
step('на старті', () => reduxCore.getState())
step("dispatch increment 2", () => { reduxCore.dispatch({ type: 'increment', qty: 2 }); return reduxCore.getState() })

console.log('4. Redux Toolkit, createSlice:')
step('на старті', () => rtk.getState())
step('дія incremented(2)', () => countSlice.actions.incremented(2))
step('dispatch incremented(2)', () => { rtk.dispatch(countSlice.actions.incremented(2)); return rtk.getState() })
step('dispatch decremented(1)', () => { rtk.dispatch(countSlice.actions.decremented(1)); return rtk.getState() })
```

```text
$ node src/lab/f3-d11/docs/comparison/run.ts
1. Zustand, дії в сховищі:
  на старті: 0
  increment(2): 2
  decrement(1): 1
2. Zustand, редюсер і dispatch:
  на старті: 0
  dispatch increment 2: 2
  dispatch decrement 1: 1
3. Redux, старий createStore:
  на старті: undefined
  dispatch increment 2: кинуто TypeError: Cannot read properties of undefined (reading 'count')
4. Redux Toolkit, createSlice:
  на старті: { value: 0 }
  дія incremented(2): { type: 'count/incremented', payload: 2 }
  dispatch incremented(2): { value: '0[object Object]' }
  dispatch decremented(1): { value: NaN }
```

Перші два лічильники працюють так, як обіцяє сторінка: 0, потім 2, потім 1. Другий показує, що й у Zustand можна
писати в стилі Redux, з редюсером і `dispatch`, якщо команда до нього звикла.

Два лічильники Redux на сторінці зламані, і запуск це показує.

- **Старий `createStore`.** Сховище на старті має стан `undefined`, а перший же `dispatch` кидає `TypeError`. Ось
  чому. Redux, створюючи сховище, одразу кличе редюсер зі своєю службовою дією, щоб отримати початковий стан. Редюсер
  сторінки такої дії не знає, іде в гілку `default` і повертає `state`, який іще `undefined`. Документація Redux
  радить повертати початковий стан, коли першим аргументом прийшов `undefined`, і для цього досить значення за
  замовчуванням: `(state: State = { count: 0 }, action: Action)`.
- **Redux Toolkit.** Другим аргументом редюсер із `createSlice` отримує не число, а всю дію. Рядок `дія
  incremented(2)` показує, що це об'єкт `{ type: 'count/incremented', payload: 2 }`. Сторінка назвала цей аргумент
  `qty: number` і додала його до числа. Коли JavaScript додає об'єкт до числа, він перетворює обидва на рядки й
  склеює їх, тому стан став рядком `'0[object Object]'`. Віднімання об'єкта від такого рядка дало `NaN`, тобто «не
  число». Правильний запис стоїть у файлі `prefs-slice.ts` лекції: `(state, action: PayloadAction<number>) => {
  state.value += action.payload }`.

Обидві помилки бачить перевірка типів. Команда `npx tsc --noEmit -p tsconfig.app.json` з теки `spa` каже про
`redux-core.ts`, що `createStore` не приймає такого редюсера, бо `Type 'undefined' is not assignable to type 'State'`.
Про `rtk.ts` вона каже, що функція з параметром `qty: number` не підходить як редюсер Redux Toolkit. Ще одна її
примітка стосується рядка з `useSelector` і `useDispatch` у `redux-core.ts`: ці імпорти ніде не використано. Отже, код
зі сторінки документації варто запускати, а не лише читати: два з чотирьох прикладів показують ідею, але в тому
вигляді, як вони стоять на сторінці, не працюють.

Решта сторінки коротша. Valtio, на відміну від Zustand, будується на **змінному** стані: його змінюють прямо, а
бібліотека стежить за змінами. Jotai складає стан з дрібних атомів, тобто окремих маленьких значень, а не з одного
сховища, і рендери скорочує залежностями між атомами. Recoil схожий на Jotai, але атоми розрізняє рядковими ключами і
теж потребує провайдера.

**Навіщо це вам.** Сторінка підтверджує висновок лекції: вибір між Zustand і Redux Toolkit — не про швидкість, а про
те, скільки структури потрібно проєкту. Для практики дня досить Zustand.

## Redux: «Why Redux Toolkit is How To Use Redux Today»

**Де читати:**
[redux.js.org/introduction/why-rtk-is-redux-today](https://redux.js.org/introduction/why-rtk-is-redux-today).

**Що це за текст.** Стаття тих, хто підтримує Redux, про те, чому старий спосіб писати Redux застарів і що замість
нього.

**Якщо часу мало,** прочитайте `What is Redux Toolkit?`, `What Does Redux Toolkit Do?` і `Why We Want You To Use Redux
Toolkit`.

Розділ `What is Redux Toolkit?` називає Redux Toolkit офіційним рекомендованим способом писати логіку Redux: пакет
`@reduxjs/toolkit` обгортає старий пакет `redux` і додає те, без чого застосунок не обходиться. Розділ `What Does the
Redux Core Do?` пояснює, що старий пакет дає лише кілька цеглин, зокрема `createStore` і `combineReducers`, а все інше
кожен проєкт писав сам: типи дій, функції, що їх створюють, незмінні оновлення копіюванням об'єктів, підключення
розширення Redux DevTools.

Розділ `What Does Redux Toolkit Do?` перелічує, що робить `configureStore`: сам збирає редюсери шматків, додає
проміжну ланку для асинхронних дій, у режимі розробки ловить випадкову зміну стану на місці і підключає Redux
DevTools. `createSlice` робить дії й редюсер разом і дозволяє писати оновлення «на місці» завдяки бібліотеці Immer, як
у досліді лекції. Розділ `Why We Want You To Use Redux Toolkit` прямо каже, що старий пакет `redux` вони вважають
застарілим, а кожен новий код на Redux радять писати з Redux Toolkit.

**Навіщо це вам.** Якщо на співбесіді чи в чужому проєкті ви побачите `createStore`, `switch (action.type)` і
константи типів дій, це старий стиль. Сучасний Redux — це `configureStore`, `createSlice` і хуки `useSelector` та
`useDispatch`, як у досліді лекції.

## Запитання для перевірки

**1. Що означає фраза «`set` merges state» зі сторінки `Introduction`?**

<details><summary>Відповідь</summary>

`set` бере старий стан і кладе поверх нього передані поля, тож решта полів лишається. Злиття лише на верхньому рівні:
вкладений об'єкт замінюється цілком.

</details>

**2. Чому компонент `Controls` з прикладу не рендериться, коли кількість ведмедів змінюється?**

<details><summary>Відповідь</summary>

Він вибирає лише функцію `increasePopulation`, а вона та сама між змінами стану. Селектор повертає те саме значення, і
React не рендерить компонента.

</details>

**3. Яку вимогу до `getSnapshot` з розділу `Caveats` порушує селектор `(state) => ({ bears: state.bears })`?**

<details><summary>Відповідь</summary>

Знімок має лишатися тим самим, поки дані не змінилися, а такий селектор повертає новий об'єкт на кожен виклик. У
Zustand 5 це дає помилку `Maximum update depth exceeded`.

</details>

**4. Чим, за сторінкою `Comparison`, Zustand відрізняється від Redux у моделі стану?**

<details><summary>Відповідь</summary>

За моделлю майже нічим: обидві бібліотеки будуються на незмінному стані. Різниця в тому, що Redux вимагає провайдера
контексту, а Zustand ні.

</details>

**5. Що робить `configureStore`, чого не робив старий `createStore`?**

<details><summary>Відповідь</summary>

Збирає редюсери шматків, додає проміжну ланку для асинхронних дій, у режимі розробки ловить зміну стану на місці і
підключає розширення Redux DevTools.

</details>

**6. Чому лічильник Redux Toolkit зі сторінки `Comparison` після `incremented(2)` має значення `'0[object Object]'`?**

<details><summary>Відповідь</summary>

Другим аргументом редюсер отримує всю дію, об'єкт `{ type, payload }`, а сторінка додає його до числа як `qty`.
JavaScript склеює число й об'єкт у рядок. Число лежить у `action.payload`.

</details>
