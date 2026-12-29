# Лекція. Фаза 3, день 9. Форми в React 19

Досі поля у ваших формах майже завжди тримали своє значення в стані React: `useState` для тексту, `onChange` на кожну
літеру, `onSubmit` з `preventDefault` і ще один `useState` для помилки й для позначки «надсилаю». Виняток був у дні 2
цієї фази, «Лоадери й дії маршруту»: там форма маршрутизатора `<Form>` сама збирала значення полів і віддавала їх дії
маршруту. React 19 дає схожий шлях і без маршрутизатора. Поле може саме пам'ятати, що в нього ввели, форма може
отримати функцію, яку React викличе з усіма значеннями полів, а помилку й позначку відправлення тримають два хуки.
Проста форма тоді обходиться без жодного `useState`. Сьогодні ви розберете, як це працює, коли поле очищується саме, і
як кнопка «Зберегти» в окремому компоненті дізнається, що форма надсилається. Скільки займає кожна частина, сказано в
розділі «Як читати цю лекцію».

Числа й вивід у лекції отримано на React 19.3.1, Node 24.22.0, Vitest 5.1.0 із середовищем jsdom 31.0.0, тобто з
імітацією документа браузера всередині Node, і бібліотеці `@testing-library/user-event` 14.6.8, яка в тестах набирає
текст і клацає так, як це робить людина. 29.12.2026 ми запустили всі ці досліди ще раз, на Node 26.15.1, Vitest 5.1.2
і jsdom 31.3.0, і вивід був той самий. Подвійне клацання ми перевірили ще й у `chrome-headless-shell` 158, тобто в
Chromium, який працює без вікна. Ним керував скрипт через протокол інструментів розробника: цим протоколом інша
програма дає браузеру команди й читає те саме, що показують інструменти розробника.

Практика дня — форма входу до списку монет. Щоб не показувати розв'язку, лекція бере домашню бібліотеку з попередніх
днів: читач продовжує книжку, тобто вводить номер читацького квитка й код книжки, а бібліотека або продовжує її, або
відповідає, що книжку вже продовжено двічі.

**Після лекції ви зможете пояснити:**

- чим кероване поле відрізняється від некерованого і скільки рендерів дає кожне під час набору;
- що отримує функція, передана в `<form action>`, і навіщо полю атрибут `name`;
- чому після успішної відправки некеровані поля очищуються і як зберегти набране;
- що повертає `useActionState` і чому функція дії отримує FormData другим аргументом;
- як повернути помилку, яку покаже форма, і чим це відрізняється від кинутої помилки;
- чому `useFormStatus` працює лише в компоненті всередині форми;
- як кнопка з `useFormStatus` не дає подвійному клацанню надіслати форму двічі.

## Як читати цю лекцію

Лекція довга, тому її поділено на три частини. Кожна частина розрахована на один підхід і закінчується дослідом, який
можна запустити. Між частинами можна зупинитися на годину чи на день: кожна наступна починає з кількох речень про те,
що з попередніх для неї потрібне. Перші дві частини закінчуються розділом «Що винести з частини» з кількома
твердженнями, які варто забрати з собою, і короткою зупинкою із запитаннями лише за цією частиною. Третя частина
закінчується запитаннями за всю лекцію.

Час у таблиці пораховано за обсягом тексту, по тисячі символів за хвилину, з округленням до п'яти хвилин угору. У час
першої частини входить вступ лекції і цей розділ, у час третьої розділи від «Як перевірити самому» до кінця. Запуск
дослідів іде понад цей час.

| Частина | Назва | Про що вона | Час | Що ви вмієте після неї |
|---|---|---|---|---|
| 1 | Поле, що пам'ятає саме, і форма з `action` | кероване й некероване поле; FormData і атрибут `name`; скидання полів після дії | 15 хвилин | вибрати між керованим і некерованим полем і зібрати значення форми без `useState` |
| 2 | Результат відправлення: `useActionState` | стан дії й `isPending`; повернена й кинута помилка; пастка з порядком аргументів; збереження набраного після помилки | 20 хвилин | показати помилку сервера під формою, не стерши набраного |
| 3 | Кнопка, що знає про відправлення: `useFormStatus` | `useFormStatus` і батьківська форма; подвійне клацання в jsdom і в Chrome; форма без `useState`; запитання за всю лекцію | 20 хвилин | винести в окремий компонент кнопку, яка блокується, поки форма надсилається |

**Разом на всю лекцію:** 55 хвилин.

## Частина 1 з 3. Поле, що пам'ятає саме, і форма з `action`

Ця частина порівнює два способи тримати значення поля і показує, як форма віддає всі значення однією функцією. Із
фази 1 знадобляться подія `onChange` і стан `useState`: їх пояснювала лекція «Події й стан». Із фази 2 знадобиться
слово **перехід** (Transition): так називають оновлення, яке React виконує, не блокуючи екрана. Про нього була лекція
«`useTransition` і перший замір INP».

## Файли дослідів

Кожен приклад коду в цій лекції є цілим файлом. Над кожним блоком коду написано, куди його покласти і як запустити.
Усі файли лежать у теці `spa/src/lab/f3-d09/`, тобто в теці дослідів сьогоднішнього дня у вашому проєкті `spa`.
Створіть цю теку самі. Після першої частини її не видаляйте, бо файл `renew-api.ts` беруть досліди другої й третьої
частин; коли її прибрати, скаже практика. Команди запускайте з теки `spa`.

Справжнього сервера бібліотеки немає, тому досліди беруть вигаданий. Він продовжує книжку не раніше ніж через задану
затримку, а третю спробу продовжити ту саму книжку відхиляє. Журнал `calls` записує кожне звернення, і досліди за ним
рахують, скільки разів форма надіслала дані.

Файл `spa/src/lab/f3-d09/renew-api.ts`:

```ts
// Вигаданий сервер бібліотеки для дослідів: продовжує книжку за номером квитка й кодом книжки через delayMs мілісекунд.
// Кожен виклик потрапляє в журнал calls, тож досліди бачать, скільки разів форма звернулася до сервера.
export type RenewResult = { ok: true; until: string } | { ok: false; error: string }

export function createRenewApi(delayMs = 300) {
  const calls: string[] = []
  const renewed = new Map<string, number>()
  async function renew(card: string, book: string): Promise<RenewResult> {
    calls.push(`${card}/${book}`)
    await new Promise((resolve) => setTimeout(resolve, delayMs))
    const times = renewed.get(book) ?? 0
    if (times >= 2) return { ok: false, error: `Книжку ${book} вже продовжено двічі` }
    renewed.set(book, times + 1)
    return { ok: true, until: '25.12.2026' }
  }
  return { renew, calls }
}
```

- Тип `RenewResult` описує відповідь: або `ok: true` і дата, до якої продовжено, або `ok: false` і текст помилки.
- `renew` спершу записує звернення в журнал, потім чекає `delayMs` мілісекунд, як справжня мережа, і лише тоді
  відповідає.
- `renewed` рахує, скільки разів продовжено кожну книжку.

## Кероване поле: значення в стані React

**Кероване поле** — це поле, значення якого тримає стан React. Ви вже писали такі: `value={card}` каже полю, що
показувати, а `onChange` на кожну літеру кладе нове значення в стан. Поле нічого не пам'ятає саме: що покаже екран,
вирішує React.

**Некероване поле** тримає значення саме, у документі браузера, як звичайне поле HTML. React задає лише початкове
значення пропом `defaultValue` і більше не втручається: людина набирає, браузер зберігає. Прочитати значення можна
тоді, коли воно потрібне, наприклад під час відправлення форми.

Дослід набирає п'ять символів у кожне поле і рахує рендери компонента. Бібліотека `user-event` набирає по одній
літері, з усіма подіями, які дає справжня клавіатура: `userEvent.setup()` готує таку «людину», а `user.type` набирає
текст. Атрибут `aria-label` дає полю назву для програм читання з екрана, і за цією назвою тест знаходить поле функцією
`getByLabelText`. Запис `as const` після масиву пар каже TypeScript, що масив не зміниться, тож у кожній парі перший
елемент лишається рядком, а другий компонентом.

Файл `spa/src/lab/f3-d09/controlled.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d09/controlled.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Кероване й некероване поле. Кероване тримає значення в стані React, тож кожна літера рендерить компонент. Некероване
// тримає значення в DOM, і компонент під час набору не рендериться зовсім. Тест набирає п'ять літер у кожне поле.
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useState } from 'react'
import { expect, test } from 'vitest'

let renders = 0

function ControlledCard() {
  const [card, setCard] = useState('')
  renders++
  return <input aria-label="Квиток" value={card} onChange={(event) => setCard(event.target.value)} />
}

function UncontrolledCard() {
  renders++
  return <input aria-label="Квиток" name="card" defaultValue="" />
}

for (const [label, Card] of [
  ['кероване', ControlledCard],
  ['некероване', UncontrolledCard],
] as const) {
  test(`${label} поле: п'ять літер`, async () => {
    const user = userEvent.setup()
    render(<Card />)
    renders = 0
    await user.type(screen.getByLabelText('Квиток'), 'A1234')
    const value = (screen.getByLabelText('Квиток') as HTMLInputElement).value
    console.log(`${label}: у полі «${value}», рендерів компонента за набір ${renders}`)
    expect(value).toBe('A1234')
  })
}
```

```text
$ npx vitest run src/lab/f3-d09/controlled.test.tsx --reporter=verbose --disable-console-intercept
кероване: у полі «A1234», рендерів компонента за набір 5
некероване: у полі «A1234», рендерів компонента за набір 0
 ✓ src/lab/f3-d09/controlled.test.tsx > кероване поле: п'ять літер
 ✓ src/lab/f3-d09/controlled.test.tsx > некероване поле: п'ять літер
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

Обидва поля показали «A1234». Кероване рендерило компонент п'ять разів, по разу на літеру: кожна літера змінила стан,
а зміна стану — це рендер. Некероване не рендерило його жодного разу. Для одного поля різниця непомітна, але у формі
на десять полів зі складними компонентами поруч кожна літера керованого поля рендерить усю форму. Наступного дня ви
зберете форму з перевіркою під час набору на бібліотеці React Hook Form. Вона тримає поля некерованими саме для того,
щоб цих рендерів не було.

Кероване поле потрібне, коли значення треба знати під час набору: показати кількість символів, змінити регістр,
відфільтрувати список поруч. Якщо значення потрібне лише під час відправлення, вистачить некерованого.

## Форма з `action`: React збирає значення сам

Коли людина натискає кнопку відправлення у звичайній формі HTML, браузер надсилає значення полів на сервер і
перезавантажує сторінку. Раніше в React це скасовували: писали обробник `onSubmit` і викликали в ньому
`event.preventDefault()`. Довідник React, сторінка `<form>`, розділ `Handling form submission with an action prop`,
описує новий шлях: у проп `action` передають функцію. Коли форму надсилають, React викликає цю функцію з одним
аргументом, об'єктом **FormData**.

`FormData` — вбудований клас браузера: набір пар «назва поля → значення». Його ви вже бачили в дні 2 цієї фази, коли
дія маршруту читала з нього поля форми. Назва пари береться з атрибута `name` кожного поля. Поле без `name` у FormData
не потрапляє, і заблоковане поле, тобто поле з атрибутом `disabled`, теж. Значення дістають методом `get`, наприклад
`formData.get('card')`.

Той самий розділ перелічує, що ще робить React, коли `action` — функція. Він запускає її в переході. Він дає дочірнім
компонентам знати, що форма надсилається, через хук `useFormStatus`. Він передає кинуту помилку найближчій межі
помилок. І після успішного завершення він скидає некеровані поля форми.

Дослід заповнює три поля і надсилає форму. Поле «Примітка» навмисно не має `name`. У полі «Книжка» стоїть значення за
замовчуванням «B-7», і тест стирає його та вводить «B-9».

Файл `spa/src/lab/f3-d09/action.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d09/action.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// <form action={функція}>: React викликає функцію з FormData, у якій є лише поля з атрибутом name, а після успішного
// завершення скидає некеровані поля до їхніх значень за замовчуванням.
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test } from 'vitest'

test('action отримує FormData і скидає поля', async () => {
  const user = userEvent.setup()
  const seen: string[] = []
  async function renewAction(formData: FormData) {
    seen.push(JSON.stringify(Object.fromEntries(formData.entries())))
  }
  render(
    <form action={renewAction}>
      <input aria-label="Квиток" name="card" />
      <input aria-label="Книжка" name="book" defaultValue="B-7" />
      <input aria-label="Примітка" />
      <button type="submit">Продовжити</button>
    </form>,
  )
  await user.type(screen.getByLabelText('Квиток'), 'A1234')
  await user.clear(screen.getByLabelText('Книжка'))
  await user.type(screen.getByLabelText('Книжка'), 'B-9')
  await user.type(screen.getByLabelText('Примітка'), 'терміново')
  await user.click(screen.getByRole('button', { name: 'Продовжити' }))
  const value = (label: string) => (screen.getByLabelText(label) as HTMLInputElement).value
  console.log('FormData:', seen[0])
  console.log(`після відправлення: квиток «${value('Квиток')}», книжка «${value('Книжка')}», примітка «${value('Примітка')}»`)
  expect(seen).toHaveLength(1)
})
```

```text
$ npx vitest run src/lab/f3-d09/action.test.tsx --reporter=verbose --disable-console-intercept
FormData: {"card":"A1234","book":"B-9"}
після відправлення: квиток «», книжка «B-7», примітка «»
 ✓ src/lab/f3-d09/action.test.tsx > action отримує FormData і скидає поля
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

- FormData має лише `card` і `book`. Поле «Примітка» без `name` у неї не потрапило, хоча людина в нього писала. Щоб
  надрукувати FormData, дія перетворює її пари на звичайний об'єкт викликом `Object.fromEntries(formData.entries())`.
- Після відправлення квиток порожній, книжка знову «B-7», а примітка порожня. React скинув кожне некероване поле до
  його `defaultValue`: у квитка його немає, тож поле порожнє, у книжки це «B-7». Довідник `<form>`, розділ
  `Troubleshooting`, `My form fields are cleared after submission`, описує саме це: після успішної дії React скидає
  некеровані поля до значень за замовчуванням.

Скидання зручне, коли форма зробила своє: людина може вводити наступний запит. Але воно ж стирає набране, коли сервер
відповів помилкою. Як цього уникнути, покаже друга частина.

## Що винести з частини 1

- Кероване поле тримає значення в стані React і рендерить компонент на кожну літеру; некероване тримає значення в
  документі і не рендерить нічого.
- `<form action={функція}>` викликає функцію з FormData, у якій є лише поля з атрибутом `name`.
- React запускає таку функцію в переході, а після успішного завершення скидає некеровані поля до `defaultValue`.

## Зупинка після частини 1: перевірте себе

**1. Форма має поле `<input value={name} onChange={...} />`. Скільки разів рендериться компонент, поки людина набирає
слово з шести літер?**

<details><summary>Відповідь</summary>

Шість, по разу на літеру: кожна літера змінює стан. Некероване поле з `defaultValue` не рендерило б компонент зовсім.

</details>

**2. Людина заповнила поле «Телефон», але в FormData його немає. Що перевірити першим?**

<details><summary>Відповідь</summary>

Чи має поле атрибут `name`. FormData збирає лише поля з назвою, а назва стає ключем, за яким значення дістають через
`get`.

</details>

**3. Після успішної відправки поле «Книжка» показує «B-7», хоча людина вводила «B-9». Чому?**

<details><summary>Відповідь</summary>

React після успішної дії скидає некеровані поля до `defaultValue`, а в цього поля воно «B-7».

</details>

## Частина 2 з 3. Результат відправлення: `useActionState`

Перша частина показала форму, яка віддає значення функції `action`. Ця частина відповідає на питання, куди подіти
результат цієї функції: текст помилки чи підтвердження, яке має з'явитися під формою. Із першої частини знадобляться
FormData, атрибут `name` і скидання некерованих полів після успішної дії.

## `useActionState`: стан, який змінює дія

Функція, передана в `action`, нічого не повертає формі. Щоб показати «Продовжено до 25.12» чи «Книжку вже продовжено
двічі», результат треба десь зберегти. Можна завести `useState` і викликати сеттер усередині дії, але React 19 має для
цього окремий хук.

Довідник React, сторінка `useActionState`, описує його так: `const [state, dispatchAction, isPending] =
useActionState(reducerAction, initialState)`. Хук отримує два аргументи.

- `reducerAction` — функція дії. Коли дію запускають, React викликає її з попереднім станом першим аргументом і з тим,
  що передали в `dispatchAction`, другим. Те, що вона поверне, стає новим станом. Якщо вона асинхронна, новим станом
  стає значення, яким завершився її проміс. Назва нагадує про редюсер із `useReducer`: він теж отримує попередній стан
  і повертає новий. Але редюсер має бути чистим, а в `reducerAction` дозволено побічні ефекти, наприклад запит на
  сервер. Тому в `<StrictMode>` React викликає редюсер двічі, а `reducerAction` один раз.
- `initialState` — стан до першого запуску.

Розділ `Returns` перелічує, що хук повертає: поточний стан, функцію `dispatchAction`, яка запускає дію, і позначку
`isPending`, яка дорівнює `true`, поки дія виконується. Розділ `Using with form action props` додає головне для
сьогоднішнього дня: `dispatchAction` можна передати просто в `action` форми. Тоді React сам загорне відправлення в
перехід, а `reducerAction` отримає попередній стан і FormData.

Дослід тричі надсилає форму продовження книжки. Сервер продовжує книжку двічі, а третю спробу відхиляє. Компонент
записує кожен свій рендер і кожен запуск дії в журнал. Повідомлення під формою має атрибут `role="status"`: так
позначають повідомлення про стан, яке програма читання з екрана прочитає, не перериваючи людину, а тест знаходить його
за цією роллю.

Файл `spa/src/lab/f3-d09/action-state.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d09/action-state.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// useActionState: функція дії отримує попередній стан і FormData, а те, що вона повертає, стає новим станом. Компонент
// форми не має жодного useState: помилку й позначку очікування дає useActionState.
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useActionState } from 'react'
import { expect, test } from 'vitest'
import { createRenewApi } from './renew-api'

type State = { message: string | null }
const initial: State = { message: null }

test('помилка сервера в стані форми', async () => {
  const user = userEvent.setup()
  const api = createRenewApi(300)
  const log: string[] = []
  function RenewForm() {
    const [state, renewAction, isPending] = useActionState(async (previous: State, formData: FormData) => {
      log.push(`дія: попередній стан ${JSON.stringify(previous)}`)
      const result = await api.renew(String(formData.get('card')), String(formData.get('book')))
      return { message: result.ok ? `Продовжено до ${result.until}` : result.error }
    }, initial)
    log.push(`рендер: isPending ${isPending}, message ${JSON.stringify(state.message)}`)
    return (
      <form action={renewAction}>
        <input aria-label="Квиток" name="card" defaultValue="A1234" />
        <input aria-label="Книжка" name="book" defaultValue="B-7" />
        <button type="submit">Продовжити</button>
        {state.message && <p role="status">{state.message}</p>}
      </form>
    )
  }
  render(<RenewForm />)
  for (let i = 1; i <= 3; i++) {
    await user.click(screen.getByRole('button', { name: 'Продовжити' }))
    await screen.findByRole('status')
    await new Promise((resolve) => setTimeout(resolve, 400))
    log.push(`— після відправлення ${i}: «${screen.getByRole('status').textContent}»`)
  }
  console.log(log.join('\n'))
  expect(api.calls).toHaveLength(3)
})
```

```text
$ npx vitest run src/lab/f3-d09/action-state.test.tsx --reporter=verbose --disable-console-intercept
рендер: isPending false, message null
дія: попередній стан {"message":null}
рендер: isPending true, message null
рендер: isPending false, message "Продовжено до 25.12.2026"
— після відправлення 1: «Продовжено до 25.12.2026»
дія: попередній стан {"message":"Продовжено до 25.12.2026"}
рендер: isPending true, message "Продовжено до 25.12.2026"
рендер: isPending false, message "Продовжено до 25.12.2026"
— після відправлення 2: «Продовжено до 25.12.2026»
дія: попередній стан {"message":"Продовжено до 25.12.2026"}
рендер: isPending true, message "Продовжено до 25.12.2026"
рендер: isPending false, message "Книжку B-7 вже продовжено двічі"
— після відправлення 3: «Книжку B-7 вже продовжено двічі»
 ✓ src/lab/f3-d09/action-state.test.tsx > помилка сервера в стані форми
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Прочитайте журнал зверху вниз.

- Перший рендер: `isPending` дорівнює `false`, а `message` — `null`, тобто `initialState`.
- Після клацання React запустив дію, і вона отримала попередній стан `{"message":null}`. Поки сервер відповідав,
  компонент рендерився з `isPending: true`.
- Коли дія повернула об'єкт, компонент рендерився з новим станом і `isPending: false`.
- Друга дія отримала попереднім станом те, що повернула перша. Третя отримала відмову сервера і повернула текст
  помилки, який форма показала.

У компоненті форми немає жодного `useState`. Значення полів тримає документ, результат тримає `useActionState`, а
позначку очікування він дає разом із результатом.

## Помилка, яку повертають, і помилка, яку кидають

Розділ `Handling errors` сторінки `useActionState` розрізняє два види помилок. Очікувані, наприклад «книжку вже
продовжено двічі» чи «невірний пароль», дія **повертає** як частину стану, і форма показує їх людині. Неочікувані,
наприклад `undefined is not a function`, дія **кидає**. Тоді React скасовує всі дії в черзі і передає помилку
найближчій межі помилок, як пояснювала лекція «`<Suspense>` і межі помилок» у фазі 2. Межа помилок покаже свій
запасний вміст замість усієї форми, тож кидати помилку на звичайну відмову сервера не варто.

## Пастка: FormData не першим аргументом

Найчастіша помилка з `useActionState` — написати дію так, ніби вона отримує лише FormData, як функція в `action` без
хука. Розділ `Troubleshooting`, `My action cannot read form data`, пояснює: з `useActionState` перший аргумент дії —
це попередній стан, і FormData стає другим.

Файл `spa/src/lab/f3-d09/prev-state.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d09/prev-state.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Типова помилка: функцію дії для useActionState написали так, ніби вона отримує лише FormData. Насправді першим
// аргументом іде попередній стан, а FormData — другим. Межа помилок ловить те, що кине дія.
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { Component, useActionState, type ReactNode } from 'react'
import { expect, test, vi } from 'vitest'

class Boundary extends Component<{ children: ReactNode }, { error: string | null }> {
  state = { error: null }
  static getDerivedStateFromError(error: Error) {
    return { error: `${error.name}: ${error.message}` }
  }
  render() {
    return this.state.error ? <p role="alert">{this.state.error}</p> : this.props.children
  }
}

function RenewForm() {
  // Помилка навмисна: перший параметр названо formData, але React передає сюди попередній стан.
  const [message, action] = useActionState(async (formData: FormData) => `Квиток ${formData.get('card')}`, '')
  return (
    <form action={action as unknown as (formData: FormData) => void}>
      <input aria-label="Квиток" name="card" defaultValue="A1234" />
      <button type="submit">Продовжити</button>
      <p>{message}</p>
    </form>
  )
}

test('дія без параметра попереднього стану', async () => {
  vi.spyOn(console, 'error').mockImplementation(() => {})
  const user = userEvent.setup()
  render(
    <Boundary>
      <RenewForm />
    </Boundary>,
  )
  await user.click(screen.getByRole('button'))
  const shown = (await screen.findByRole('alert')).textContent
  console.log('межа помилок показала:', shown)
  expect(shown).toContain('formData.get is not a function')
  vi.restoreAllMocks()
})
```

```text
$ npx vitest run src/lab/f3-d09/prev-state.test.tsx --reporter=verbose --disable-console-intercept
межа помилок показала: TypeError: formData.get is not a function
 ✓ src/lab/f3-d09/prev-state.test.tsx > дія без параметра попереднього стану
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

- Компонент `Boundary` — найпростіша межа помилок: метод `getDerivedStateFromError` кладе текст помилки в стан, і
  замість дітей межа показує цей текст. Абзац має роль `alert`: так позначають важливе повідомлення, яке програма
  читання з екрана оголошує одразу, а тест знаходить його за цією роллю.
- Дія назвала перший параметр `formData`, але React передав туди попередній стан, тобто порожній рядок. У рядка немає
  методу `get`, тож дія кинула `TypeError: formData.get is not a function`, і межа помилок показала його.
- Шпигун на `console.error` лише ховає з виводу повідомлення, які React друкує про кинуту помилку.
- Запис `action as unknown as (formData: FormData) => void` змушує TypeScript прийняти функцію з неправильним типом у
  проп `action`. Без нього редактор підкреслив би ще й цей рядок, а нам потрібна одна помилка, про яку нижче.

Цю помилку ловить і TypeScript, ще до запуску. Хук `useActionState` описано двома варіантами сигнатури (англійською
overloads): для дії, яка бере лише попередній стан, і для дії, яка бере ще й передані дані. TypeScript пробує обидва й
пояснює, чому не підійшов кожен. Ось що друкує `npx tsc --noEmit -p tsconfig.app.json` для цього файла, скорочено до
першої спроби:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f3-d09/prev-state.test.tsx(20,44): error TS2769: No overload matches this call.
  Overload 1 of 2, '(action: (state: string) => string | Promise<string>, initialState: string, permalink?: string | undefined): [state: string, dispatch: () => void, isPending: boolean]', gave the following error.
    Argument of type '(formData: FormData) => Promise<string>' is not assignable to parameter of type '(state: string) => string | Promise<string>'.
      Types of parameters 'formData' and 'state' are incompatible.
        Type 'string' is not assignable to type 'FormData'.
```

TypeScript знає, що перший параметр дії — стан того самого типу, що й `initialState`, тобто рядок, і не погоджується
передати рядок туди, де очікують FormData. Тест запускається, бо Vitest не перевіряє типів, а лише прибирає їх.

Файл `prev-state.test.tsx` видаляє перший крок практики цієї частини: інакше `tsc` друкував би цю навмисну помилку
поруч із вашими.

## Помилка перевірки стирає набране

Перевірка полів перед запитом до сервера — теж очікувана помилка, і дія її повертає. Але тут чекає несподіванка.
Розділ `Troubleshooting` сторінки `<form>` попереджає: повернена помилка перевірки, а не кинута, теж вважається
успішним завершенням дії, і React теж скидає поля. Людина ввела номер квитка з помилкою, натиснула кнопку і бачить
текст помилки поруч із порожнім полем.

Сторінка `useActionState`, розділ `Displaying validation errors and preserving form values`, показує вихід: разом із
помилкою дія повертає надіслану FormData, а поле бере `defaultValue` з неї. React скидає поле до значення за
замовчуванням, а воно тепер дорівнює тому, що людина ввела. Коли перевірка пройшла, дія повертає `submitted: null`, і
поле очищується, як і має.

Файл `spa/src/lab/f3-d09/validation.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d09/validation.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Помилка перевірки, яку дія повертає, а не кидає. React однаково скидає некеровані поля після дії, тож без додаткових
// кроків людина втрачає набране. Друга форма повертає з дією ще й надіслану FormData і бере з неї defaultValue.
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useActionState } from 'react'
import { expect, test } from 'vitest'

type State = { error: string | null; submitted: FormData | null }
const initial: State = { error: null, submitted: null }

// Квиток — літера A і чотири цифри.
async function checkCard(_previous: State, formData: FormData): Promise<State> {
  const card = String(formData.get('card') ?? '')
  if (!/^A\d{4}$/.test(card)) return { error: 'Номер квитка: літера A і чотири цифри', submitted: formData }
  return { error: null, submitted: null }
}

function ForgetfulForm() {
  const [state, action] = useActionState(checkCard, initial)
  return (
    <form action={action}>
      <input aria-label="Квиток" name="card" />
      <button type="submit">Продовжити</button>
      {state.error && <p role="alert">{state.error}</p>}
    </form>
  )
}

function KeepingForm() {
  const [state, action] = useActionState(checkCard, initial)
  return (
    <form action={action}>
      <input aria-label="Квиток" name="card" defaultValue={String(state.submitted?.get('card') ?? '')} />
      <button type="submit">Продовжити</button>
      {state.error && <p role="alert">{state.error}</p>}
    </form>
  )
}

for (const [label, Form] of [
  ['без defaultValue', ForgetfulForm],
  ['з defaultValue з надісланих даних', KeepingForm],
] as const) {
  test(label, async () => {
    const user = userEvent.setup()
    render(<Form />)
    await user.type(screen.getByLabelText('Квиток'), 'A12')
    await user.click(screen.getByRole('button'))
    const alert = await screen.findByRole('alert')
    console.log(`${label}: помилка «${alert.textContent}», у полі «${(screen.getByLabelText('Квиток') as HTMLInputElement).value}»`)
    expect(alert).toBeTruthy()
  })
}
```

- `checkCard` — функція дії: перевіряє, що номер квитка — літера A і чотири цифри. Підкреслення на початку назви
  `_previous` каже читачу й TypeScript, що параметр навмисно не використовується.
- `ForgetfulForm` нічого не робить із надісланими даними, а `KeepingForm` бере `defaultValue` з `state.submitted`.
- `String(... ?? '')` перетворює значення з FormData на рядок: `get` повертає рядок, файл або `null`, якщо поля немає.

```text
$ npx vitest run src/lab/f3-d09/validation.test.tsx --reporter=verbose --disable-console-intercept
без defaultValue: помилка «Номер квитка: літера A і чотири цифри», у полі «»
з defaultValue з надісланих даних: помилка «Номер квитка: літера A і чотири цифри», у полі «A12»
 ✓ src/lab/f3-d09/validation.test.tsx > без defaultValue
 ✓ src/lab/f3-d09/validation.test.tsx > з defaultValue з надісланих даних
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

Обидві форми показали помилку, але перша стерла «A12», а друга лишила його в полі, і людина може дописати дві цифри.

## Що винести з частини 2

- `useActionState(reducerAction, initialState)` повертає стан, функцію `dispatchAction` і `isPending`;
  `dispatchAction` передають у `action` форми.
- Дія отримує попередній стан першим аргументом і FormData другим.
- Очікувані помилки дія повертає як стан, неочікувані кидає, і тоді їх ловить межа помилок.
- Повернена помилка перевірки теж скидає поля; щоб зберегти набране, дія повертає FormData, а поле бере з неї
  `defaultValue`.

## Зупинка після частини 2: перевірте себе

**1. Дія повернула `{ error: 'Невірний пароль' }`. Де це значення з'явиться і коли?**

<details><summary>Відповідь</summary>

У першому елементі масиву, який повертає `useActionState`, тобто в стані. Компонент рендериться з ним, щойно проміс
дії завершився, і `isPending` у тому самому рендері стає `false`.

</details>

**2. Дія виглядає так: `async (formData) => { const login = formData.get('login') ... }`, а форма падає з `TypeError:
formData.get is not a function`. Що не так?**

<details><summary>Відповідь</summary>

З `useActionState` першим аргументом іде попередній стан. Дію треба записати як `async (previous, formData) => ...`.

</details>

**3. Сервер відповів «Немає такого квитка», дія повернула цей текст, а поле квитка стало порожнім. Як лишити
набране?**

<details><summary>Відповідь</summary>

Повертати разом із помилкою надіслану FormData і задати полю
`defaultValue={String(state.submitted?.get('card') ?? '')}`. React скине поле саме до цього значення.

</details>

## Частина 3 з 3. Кнопка, що знає про відправлення: `useFormStatus`

Перші дві частини зібрали форму без жодного `useState`: значення в полях, результат у `useActionState`. Ця частина
виносить кнопку відправлення в окремий компонент і показує, як вона дізнається, що форма надсилається, і як це захищає
від подвійного клацання. Із попередніх частин знадобляться `<form action>` і позначка `isPending`.

## `useFormStatus`: стан батьківської форми

`isPending` з `useActionState` є лише в компоненті, який викликав хук. Кнопку «Продовжити» часто роблять окремим
компонентом, однаковим для багатьох форм, і передавати їй `isPending` пропом незручно. Для цього є хук `useFormStatus`
з пакета `react-dom`.

Довідник React, сторінка `useFormStatus`, розділ `Returns`, перелічує, що він повертає: об'єкт із полями `pending` —
`true`, поки батьківська форма надсилає дію, — `data` з FormData, яку вона надсилає, `method` і `action`. Розділ
`Caveats` ставить дві умови. Хук треба викликати в компоненті, який рендериться всередині `<form>`. І він дає стан
лише батьківської форми, тобто форми вище за деревом, а не форми, яку малює той самий компонент чи його діти.

Дослід викликає хук двічі: у кнопці всередині форми і в самому компоненті, який малює `<form>`. Дія форми записана
коротко: `async (formData) => void (await api.renew(...))`. Слово `void` перед виразом каже, що функція нічого не
повертає, хоча `renew` повертає результат.

Файл `spa/src/lab/f3-d09/form-status.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d09/form-status.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// useFormStatus у двох місцях: у компоненті, який сам малює <form>, і в кнопці, яку малюють усередині форми. Тест
// натискає кнопку і, поки сервер відповідає, читає, що кожен бачить.
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useFormStatus } from 'react-dom'
import { expect, test } from 'vitest'
import { createRenewApi } from './renew-api'

const api = createRenewApi(300)

function SubmitButton() {
  const { pending } = useFormStatus()
  return (
    <button type="submit" disabled={pending}>
      {pending ? 'Продовжую…' : 'Продовжити'}
    </button>
  )
}

function RenewForm() {
  const { pending } = useFormStatus()
  return (
    <form action={async (formData) => void (await api.renew(String(formData.get('card')), 'B-1'))}>
      <input aria-label="Квиток" name="card" defaultValue="A1234" />
      <SubmitButton />
      <p>Форма бачить pending: {String(pending)}</p>
    </form>
  )
}

test('хто бачить pending', async () => {
  const user = userEvent.setup()
  render(<RenewForm />)
  await user.click(screen.getByRole('button'))
  const button = screen.getByRole('button')
  console.log(`під час відправлення: кнопка «${button.textContent}», disabled ${(button as HTMLButtonElement).disabled}; ${screen.getByText(/Форма бачить/).textContent}`)
  await screen.findByText('Продовжити')
  console.log(`після відповіді: кнопка «${screen.getByRole('button').textContent}»; ${screen.getByText(/Форма бачить/).textContent}`)
  expect(api.calls).toHaveLength(1)
})
```

```text
$ npx vitest run src/lab/f3-d09/form-status.test.tsx --reporter=verbose --disable-console-intercept
під час відправлення: кнопка «Продовжую…», disabled true; Форма бачить pending: false
після відповіді: кнопка «Продовжити»; Форма бачить pending: false
 ✓ src/lab/f3-d09/form-status.test.tsx > хто бачить pending
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Поки сервер відповідав, кнопка показала «Продовжую…» і була заблокована, а компонент форми бачив `pending: false`. Для
нього форма не батьківська: він сам її малює, а хук шукає форму вище за деревом. Розділ `Troubleshooting` сторінки
`useFormStatus`, `status.pending is never true`, пояснює те саме. Це і є пастка дня: у тому самому компоненті
`pending` ніколи не стане `true`.

## Подвійне клацання

Люди часто клацають кнопку двічі: одні звикли так відкривати файли на робочому столі, інші вирішили, що з першого разу
нічого не сталося. Що буде з формою? Дослід клацає двічі по двох кнопках: звичайній і такій, що блокується через
`useFormStatus`. `user.dblClick` дає дві послідовні події `click`, як миша.

Файл `spa/src/lab/f3-d09/double.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d09/double.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Подвійне клацання по кнопці відправлення: з кнопкою, яка блокується через useFormStatus, і з кнопкою, яка не
// блокується. Сервер рахує звернення.
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useFormStatus } from 'react-dom'
import { expect, test } from 'vitest'
import { createRenewApi } from './renew-api'

function LockingButton() {
  const { pending } = useFormStatus()
  return (
    <button type="submit" disabled={pending}>
      Продовжити
    </button>
  )
}

function PlainButton() {
  return <button type="submit">Продовжити</button>
}

for (const [label, Button] of [
  ['кнопка без блокування', PlainButton],
  ['кнопка з useFormStatus', LockingButton],
] as const) {
  test(label, async () => {
    const user = userEvent.setup()
    const api = createRenewApi(300)
    render(
      <form action={async (formData) => void (await api.renew(String(formData.get('card')), 'B-1'))}>
        <input aria-label="Квиток" name="card" defaultValue="A1234" />
        <Button />
      </form>,
    )
    await user.dblClick(screen.getByRole('button'))
    await new Promise((resolve) => setTimeout(resolve, 800))
    console.log(`${label}: звернень до сервера ${api.calls.length}`)
    expect(api.calls.length).toBeGreaterThan(0)
  })
}
```

```text
$ npx vitest run src/lab/f3-d09/double.test.tsx --reporter=verbose --disable-console-intercept
кнопка без блокування: звернень до сервера 2
 ✓ src/lab/f3-d09/double.test.tsx > кнопка без блокування
кнопка з useFormStatus: звернень до сервера 1
 ✓ src/lab/f3-d09/double.test.tsx > кнопка з useFormStatus
 Test Files  1 passed (1)
      Tests  2 passed (2)
```

Звичайна кнопка надіслала форму двічі. Кнопка з `useFormStatus` — один раз: після першого клацання React позначив
форму як таку, що надсилається, кнопка стала `disabled`, а сторінка MDN про атрибут `disabled` пише, що такий елемент
не отримує подій миші, зокрема клацань.

jsdom лише імітує браузер, тому ми повторили дослід у Chrome без вікна. Сторінка нижче має форму продовження з
`useActionState` і одну з двох кнопок, залежно від адреси.

Файл `spa/src/lab/f3-d09/RenewPage.tsx`:

```tsx
// Сторінка продовження книжки для Chrome. Форма з action і помилкою з useActionState; кнопка або блокується через
// useFormStatus, або ні. Вигаданий сервер передає main.tsx.
import { useActionState } from 'react'
import { useFormStatus } from 'react-dom'
import type { createRenewApi } from './renew-api'

function LockingButton() {
  const { pending } = useFormStatus()
  return (
    <button type="submit" disabled={pending}>
      {pending ? 'Продовжую…' : 'Продовжити'}
    </button>
  )
}

function PlainButton() {
  return <button type="submit">Продовжити</button>
}

export function RenewPage({ locking, api }: { locking: boolean; api: ReturnType<typeof createRenewApi> }) {
  const [message, renewAction] = useActionState(async (_previous: string, formData: FormData) => {
    const result = await api.renew(String(formData.get('card')), String(formData.get('book')))
    return result.ok ? `Продовжено до ${result.until}` : result.error
  }, '')
  return (
    <form action={renewAction}>
      <input aria-label="Квиток" name="card" defaultValue="A1234" />
      <input aria-label="Книжка" name="book" defaultValue="B-7" />
      {locking ? <LockingButton /> : <PlainButton />}
      <p role="status">{message}</p>
    </form>
  )
}
```

Тип пропса `api` записано як `ReturnType<typeof createRenewApi>`, тобто «те, що повертає функція
`createRenewApi`»: так не треба описувати тип вигаданого сервера вдруге.

Файл `spa/src/lab/f3-d09/main.tsx`:

```tsx
// Вхід сторінки продовження книжки. Адреса ?button=locking показує кнопку з useFormStatus, без параметра — звичайну.
// У консолі window.calls — журнал звернень до вигаданого сервера.
import { createRoot } from 'react-dom/client'
import { createRenewApi } from './renew-api'
import { RenewPage } from './RenewPage'

// Вигаданий сервер відповідає через 800 мс.
const api = createRenewApi(800)

Object.assign(window, { calls: api.calls })
const locking = new URLSearchParams(location.search).get('button') === 'locking'
createRoot(document.getElementById('root')!).render(<RenewPage locking={locking} api={api} />)
```

`Object.assign(window, { calls: api.calls })` кладе журнал звернень у глобальний об'єкт `window`, тож його можна
прочитати з консолі. Клас `URLSearchParams` розбирає частину адреси після знака `?`.

Файл `spa/src/lab/f3-d09/index.html`, його відкриває `npx vite preview --config src/lab/f3-d09/vite.renew.config.ts` після збирання, як описано нижче:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <title>Продовження книжки</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="./main.tsx"></script>
  </body>
</html>
```

Файл `spa/src/lab/f3-d09/vite.renew.config.ts`:

```ts
// Налаштування Vite лише для сторінки продовження книжки. Коренем є тека досліду, збірка лягає в spa/dist/f3-d09-renew.
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  root: 'src/lab/f3-d09',
  plugins: [react()],
  build: { outDir: '../../../dist/f3-d09-renew', emptyOutDir: true },
})
```

Команди для термінала, з теки `spa`:

```bash
npx vite build --config src/lab/f3-d09/vite.renew.config.ts
npx vite preview --config src/lab/f3-d09/vite.renew.config.ts
```

Друга команда друкує адресу сторінки й працює, доки ви її не зупините клавішами Ctrl+C. Подвійне клацання в нас робив
скрипт, але те саме можна зробити руками: як саме, сказано нижче в розділі «Як перевірити самому».

Скрипт відкривав адресу без параметра і з `?button=locking`, знаходив кнопку і надсилав командою протоколу
`Input.dispatchMouseEvent` натискання й відпускання миші двічі поспіль: перше з `clickCount: 1`, друге з `clickCount:
2`, як справжня миша під час подвійного клацання. Потім чекав відповіді вигаданого сервера і читав `window.calls`.

```text
звичайна кнопка: одразу після клацань кнопка «Продовжити, disabled false»; звернень до сервера 2; стан «Продовжено до 25.12.2026»
?button=locking: одразу після клацань кнопка «Продовжую…, disabled true»; звернень до сервера 1; стан «Продовжено до 25.12.2026»
```

Chrome повторив jsdom: звичайна кнопка — два звернення, кнопка з `useFormStatus` — одне, і одразу після клацань вона
вже показувала «Продовжую…» і була заблокована.

Форму надсилає і клавіша Enter у полі вводу. Стандарт HTML описує це як клацання по першій кнопці відправлення цієї
форми, а якщо ця кнопка заблокована, Enter нічого не надсилає. Тому `disabled` захищає і від подвійного Enter. Ми
перевірили це на тій самій сторінці в Chromium 160: два натискання Enter у полі квитка дали два звернення зі звичайною
кнопкою і одне з `?button=locking`.

Чому два відправлення звичайної кнопки не перемішалися? Розділ `Caveats` сторінки `useActionState` каже, що React
ставить виклики `dispatchAction` у чергу і виконує їх по одному: кожен наступний `reducerAction` отримує результат
попереднього. Тож друге відправлення почекало перше. Але сервер однаково отримав два запити: для «продовжити книжку»
це друге продовження, для «оплатити» — друга оплата. Блокування кнопки — найпростіший захист на боці сторінки.

## Форма без жодного `useState`

Зберемо все разом. У формі продовження немає жодного `useState`:

- значення полів тримає документ браузера: поля некеровані, з `name` і, за потреби, `defaultValue`;
- значення збирає FormData, яку React передає дії;
- результат відправлення, тобто помилку чи підтвердження, тримає `useActionState`;
- позначку «надсилаю» кнопка бере з `useFormStatus`, а компонент форми — з `isPending`.

Кероване поле й `useState` лишаються потрібними, коли значення треба знати під час набору. Але проста форма входу чи
продовження без них коротша і не рендериться на кожну літеру.

## Як перевірити самому

Усі досліди запускаються з теки `spa`.

Команди для термінала, з теки `spa`:

```bash
npx vitest run src/lab/f3-d09 --reporter=verbose --disable-console-intercept
npx tsc --noEmit -p tsconfig.app.json
npx vite build --config src/lab/f3-d09/vite.renew.config.ts
npx vite preview --config src/lab/f3-d09/vite.renew.config.ts
```

Перша команда запускає всі досліди з jsdom. Прапорець `--disable-console-intercept` просить Vitest друкувати
`console.log` тестів просто в термінал. Друга команда перевіряє типи. Якщо дослідний файл `prev-state.test.tsx` ще
лежить у теці, вона покаже його помилку з другої частини, а якщо ви його вже видалили, не покаже нічого; помилки з
файлів інших днів теж видно. Останні дві відкривають сторінку продовження. Клацніть двічі по кнопці на адресі без
параметра, потім на адресі з `?button=locking`, і щоразу подивіться в консолі на `window.calls`. Коли закінчите,
зупиніть перегляд клавішами Ctrl+C. Теку дослідів видаляє перший крок практики частини 3.

## Типові хибні уявлення

**«Форма в React без `useState` не обійдеться».** Проста форма обходиться: поля некеровані, значення приходять у
FormData, результат тримає `useActionState`, а позначку відправлення дає `useFormStatus`.

**«Поле без `name` теж потрапить у дані форми».** FormData збирає лише поля з `name`, і саме `name` стає ключем.

**«Повернути помилку — отже, поля лишаться заповненими».** React скидає поля після будь-якого завершення дії без
кинутої помилки. Щоб зберегти набране, дія повертає FormData, а поле бере з неї `defaultValue`.

**«Дія отримує FormData першим аргументом».** Так буває лише без `useActionState`. З ним першим іде попередній стан.

**«`useFormStatus` можна викликати в компоненті, який малює форму».** Тоді `pending` завжди `false`. Хук бачить лише
батьківську форму, тож кнопку виносять в окремий компонент.

**«React сам не дасть надіслати форму двічі».** Без блокування кнопки подвійне клацання надсилає форму двічі; React
лише виконує дві дії по черзі.

## Як це проявиться далі

Наступний день, «React Hook Form і zod», візьме форму на десять полів із перевіркою під час набору. Бібліотека React
Hook Form теж тримає поля некерованими, щоб набір не рендерив усю форму, а правила перевірки опише схема zod, спільна
з бекендом. У курсі NestJS ця сама форма надсилатиме дані вже на ваш сервер, а в курсі Next.js функція в `action` може
стати серверною функцією, яка працює ще до того, як завантажився JavaScript сторінки.

## Перевірте себе

**1. Скільки рендерів дає кероване поле, поки людина набирає «A1234», і скільки некероване?**

<details><summary>Відповідь</summary>

Кероване — п'ять, по разу на літеру; некероване — жодного. Це показав дослід частини 1 в розділі «Кероване поле:
значення в стані React».

</details>

**2. Що отримує функція, передана в `<form action>` без `useActionState`, і що робить React після її успішного
завершення?**

<details><summary>Відповідь</summary>

Один аргумент, FormData з полями, що мають `name`. Після успішного завершення React скидає некеровані поля до
`defaultValue`.

</details>

**3. Чим `isPending` з `useActionState` відрізняється від `pending` з `useFormStatus`?**

<details><summary>Відповідь</summary>

`isPending` доступний лише в компоненті, який викликав `useActionState`. `pending` дає будь-якому компоненту всередині
форми, наприклад кнопці в окремому файлі, стан батьківської форми.

</details>

**4. Сервер відповів «Невірний пароль». Дія має повернути цей текст чи кинути помилку?**

<details><summary>Відповідь</summary>

Повернути: це очікувана помилка, і форма покаже її людині. Кинута помилка дісталася б межі помилок, і замість форми
з'явився б запасний вміст.

</details>

**5. Чому після поверненої помилки перевірки поле очистилося і як це виправити?**

<details><summary>Відповідь</summary>

React вважає повернення помилки успішним завершенням дії і скидає поля. Дія повертає ще й надіслану FormData, а поле
бере `defaultValue` з неї.

</details>

**6. Кнопка «Увійти» викликає `useFormStatus` у тому самому компоненті, що малює `<form>`. Що побачить людина під час
відправлення?**

<details><summary>Відповідь</summary>

Нічого: `pending` лишиться `false`, кнопка не заблокується і не змінить текст. Кнопку треба винести в окремий
компонент усередині форми.

</details>

**7. Людина двічі клацнула «Оплатити». Скільки запитів отримає сервер із кнопкою без блокування і з кнопкою, яка
блокується через `useFormStatus`?**

<details><summary>Відповідь</summary>

Два і один. React виконує дві дії по черзі, але обидві доходять до сервера. Заблокована кнопка не приймає другого
клацання.

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| кероване поле | поле, значення якого тримає стан React і показує через `value` |
| некероване поле | поле, яке тримає значення саме, у документі; React задає лише `defaultValue` |
| `defaultValue` | початкове значення некерованого поля; до нього React скидає поле після успішної дії |
| FormData | вбудований клас браузера: пари «назва поля → значення» для полів з атрибутом `name` |
| `<form action>` | проп форми, у який передають функцію; React викликає її з FormData |
| перехід | оновлення, яке React виконує, не блокуючи екрана |
| `useActionState` | хук, що тримає результат дії, дає функцію запуску дії й позначку `isPending` |
| функція дії | функція, що отримує попередній стан і FormData і повертає новий стан |
| межа помилок | компонент, що ловить кинуту дітьми помилку і показує запасний вміст |
| `useFormStatus` | хук із `react-dom`, що дає компоненту всередині форми стан батьківської форми |
| подвійне клацання | два клацання поспіль, які без блокування кнопки надсилають форму двічі |

## Що читати далі

- [Розбір читання до цього дня](../reading/f3-d09-reading.md): що саме написано на сторінках `<form>`, `<input>`,
  `useActionState` і `useFormStatus`.

---

Лекцію написано для цього курсу. Вона спирається на документацію React 19.3 і на власні запуски, описані поруч із
кожним результатом. Тексти переказано своїми словами, а права на них належать їхнім авторам.
