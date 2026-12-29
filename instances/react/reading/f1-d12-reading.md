# Розбір читання. Фаза 1, день 12. Спільний стан і скидання стану

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де в чужих текстах що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Читайте в такому порядку: спершу лекцію, потім `Sharing State Between Components`, далі `Preserving and Resetting
State` і наприкінці один розділ глави `You Might Not Need an Effect`. Специфікацій у сьогоднішньому читанні немає.

Приклади в документації React написані на JavaScript, а ваш проєкт написано на TypeScript. Приклади цього розбору
запущено на React 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node, а не в самому браузері. Кожен
приклад лежить у тій самій теці `spa/src/lab/f1-d12/`, що й приклади лекції. Над файлом стоїть команда, яку виконують
із теки `spa`, а під ним те, що надрукував запуск. Приклади зі сторінок документації лежать у файлах `.test.jsx`,
тобто лишаються на JavaScript, як на сторінці, і `tsc` їх не перевіряє. Код компонента ми переносимо майже без змін, а
що саме змінили, сказано в коментарі над кодом. Під компонентом стоїть тест, який клацає замість людини. Вікна з
кодом на сторінках React працюють просто в браузері, тому там можна клацати й правити код. Малюнки сторінок показують
дерево компонентів зі станом усередині вузлів: так сторінка зображує те, що React зберігає поруч із кожним
екземпляром.

## `Sharing State Between Components`

**Де читати:**
[react.dev/learn/sharing-state-between-components](https://react.dev/learn/sharing-state-between-components).

**Що це за текст.** Це коротка глава навчального розділу React про те, як двом компонентам мати спільний стан. Вона
веде один приклад від початку до кінця й завершується двома вправами.

**Якщо часу мало,** прочитайте `Lifting state up by example` і згорнутий блок `Controlled and uncontrolled
components`.

### `Lifting state up by example`

Приклад показує акордеон `Accordion` із двома панелями `Panel`. **Акордеон** є елементом інтерфейсу, де заголовки
завжди видно, а текст розгортається під заголовком. У кожної панелі є власний стан `isActive`, тому панелі
відкриваються незалежно. Глава ставить нову вимогу: відкритою має бути лише одна панель. Далі йдуть три кроки, кожен
зі своїм підзаголовком.

Цей приклад дуже близький до вашої практики, тому після читання закрийте сторінку й пишіть код сами, спираючись на
опис даних.

**`Step 1: Remove state from the child components`.** Рядок із `useState` зникає з панелі, а `isActive` стає пропсом.
Глава підкреслює наслідок: панель більше не вирішує, чи вона відкрита, бо це вирішує батько.

**`Step 2: Pass hardcoded data from the common parent`.** Слово **hardcoded** означає значення, записане прямо в коді.
Глава спершу передає обом панелям сталий `isActive={true}`, щоб побачити, що зв'язок працює, а вже потім додає стан.
Тут же з'являється вираз **source of truth**, тобто джерело правди: компонент, у якому лежить справжнє значення. Для
цієї пари панелей ним стає `Accordion`.

**`Step 3: Add state to the common parent`.** Перше речення цього розділу варте уваги: підняття часто змінює те, що
саме ви зберігаєте. Замість двох логічних значень батько тримає номер відкритої панелі. Панель не може змінити стан
батька напряму, тому батько передає їй обробник `onShow`. Наприкінці глава називає три складові результату: стан у
батька, номер замість двох прапорців і обробник, переданий униз. Ось кінцевий приклад у файлі тесту. Тест друкує, яка
панель відкрита, клацає кнопку `Show` у закритій панелі й друкує знову:

Файл `spa/src/lab/f1-d12/docs-accordion.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d12/docs-accordion.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код узято зі сторінки Sharing State Between Components, розділ Step 3: Add state to the common parent. Прибрано лише export default.
function Accordion() {
  const [activeIndex, setActiveIndex] = useState(0);
  return (
    <>
      <h2>Almaty, Kazakhstan</h2>
      <Panel
        title="About"
        isActive={activeIndex === 0}
        onShow={() => setActiveIndex(0)}
      >
        With a population of about 2 million, Almaty is Kazakhstan's largest city. From 1929 to 1997, it was its capital city.
      </Panel>
      <Panel
        title="Etymology"
        isActive={activeIndex === 1}
        onShow={() => setActiveIndex(1)}
      >
        The name comes from <span lang="kk-KZ">алма</span>, the Kazakh word for "apple" and is often translated as "full of apples". In fact, the region surrounding Almaty is thought to be the ancestral home of the apple, and the wild <i lang="la">Malus sieversii</i> is considered a likely candidate for the ancestor of the modern domestic apple.
      </Panel>
    </>
  );
}

function Panel({
  title,
  children,
  isActive,
  onShow
}) {
  return (
    <section className="panel">
      <h3>{title}</h3>
      {isActive ? (
        <p>{children}</p>
      ) : (
        <button onClick={onShow}>
          Show
        </button>
      )}
    </section>
  );
}

test('одна відкрита панель', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Accordion />)
  const open = () => screen.getAllByRole('heading', { level: 3 }).map((h) => h.textContent + (h.nextElementSibling?.tagName === 'P' ? ' відкрита' : ' закрита')).join(' | ')
  console.log('спочатку:          ', open())
  await user.click(screen.getByRole('button', { name: 'Show' }))
  console.log('після «Show»:      ', open())
})
```

```text
спочатку:           About відкрита | Etymology закрита
після «Show»:       About закрита | Etymology відкрита
```

Друга панель відкрилася, а перша закрилася сама, бо обидві читають той самий номер `activeIndex` у батька.

На відміну від вашої практики, у прикладі глави панель не можна закрити повторним клацанням. Вашу вимогу про закриття
описує функція `nextActive` у заготовці, тому не дивуйтеся цій різниці.

### `Controlled and uncontrolled components`

Це згорнутий блок із визначеннями, і лекція їх уже пояснила. Запам'ятайте дві його думки. Перша: некеровані компоненти
простіше вживати, а керовані гнучкіші, зате потребують більше пропсів. Друга: це не точні технічні терміни, бо
зазвичай компонент поєднує пропси й власний стан. Отже, запитання варто ставити про кожне значення окремо: це значення
має задавати батько чи сам компонент?

### `A single source of truth for each state`

Розділ вводить принцип **single source of truth**, тобто єдине джерело правди. Для кожного значення є один компонент,
який ним володіє. Глава спеціально уточнює, що це не означає один стан на весь застосунок. Вона також заспокоює: стан
часто переносять униз і назад, поки працюють над застосунком. Наприкінці стоїть посилання на `Thinking in React`, який
докладніше описує цей спосіб думати й належить до теми «Стан як набір станів екрана».

### `Recap` і `Challenges`

`Recap` містить чотири пункти, і всі вони є в лекції. Вправи такі.

| Вправа | Що вона тренує | Чи робити сьогодні |
|--------|----------------|--------------------|
| `Synced inputs` | підняти один текст у батька для двох полів | так, вона коротка; той самий запис показує в теорії цієї частини блок «Два поля з одним станом у батька» |
| `Filtering a list` | підняти рядок пошуку, бо він потрібен і полю, і списку | так, якщо є час: вона показує поширений випадок із двома різними дітьми |

**Навіщо це вам.** Ця глава є прямою інструкцією до першого пункту дня. Файл `Accordion.tsx` проходить ті самі три
кроки, а тип `ActiveIndex` записує рішення про номер замість прапорців.

## `Preserving and Resetting State`

**Де читати:**
[react.dev/learn/preserving-and-resetting-state](https://react.dev/learn/preserving-and-resetting-state).

**Що це за текст.** Це глава про те, коли React зберігає стан, а коли знищує. Вона довга, бо майже кожне твердження
супроводжує робочий приклад. Читати варто з вікнами коду, клацаючи лічильники.

**Якщо часу мало,** прочитайте `Same component at the same position preserves state` разом із застереженням у ньому,
`Option 2: Resetting state with a key` і `Resetting a form with a key`.

### `State is tied to a position in the render tree`

Глава починає з головної думки: стан лежить усередині React, а React прив'язує його до місця компонента в дереві. Тут
ви зустрінете запис `render tree`, тобто дерево рендеру. Лекція «Чистота й дерево» його пояснила. Приклад показує два
лічильники, намальовані одним і тим самим тегом `<Counter />` у двох місцях, і вони незалежні. Поруч є галочка, яка
прибирає другий лічильник. Після її повернення лічильник починає з нуля. Наприкінці стоїть думка, яку варто
запам'ятати: React зберігає стан, доки компонент показано на його позиції, а якщо компонент прибрали чи поставили
інший, стан зникає.

### `Same component at the same position preserves state`

У прикладі цього розділу галочка `isFancy` змінює лише пропс, і рахунок лишається. Ось варіант із двома `return`. Тест
двічі додає очко, а потім ставить галочку:

Файл `spa/src/lab/f1-d12/docs-fancy.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d12/docs-fancy.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код узято зі сторінки Preserving and Resetting State, розділ Same component at the same position preserves state. Прибрано лише export default.
function App() {
  const [isFancy, setIsFancy] = useState(false);
  if (isFancy) {
    return (
      <div>
        <Counter isFancy={true} />
        <label>
          <input
            type="checkbox"
            checked={isFancy}
            onChange={e => {
              setIsFancy(e.target.checked)
            }}
          />
          Use fancy styling
        </label>
      </div>
    );
  }
  return (
    <div>
      <Counter isFancy={false} />
      <label>
        <input
          type="checkbox"
          checked={isFancy}
          onChange={e => {
            setIsFancy(e.target.checked)
          }}
        />
        Use fancy styling
      </label>
    </div>
  );
}

function Counter({ isFancy }) {
  const [score, setScore] = useState(0);
  const [hover, setHover] = useState(false);

  let className = 'counter';
  if (hover) {
    className += ' hover';
  }
  if (isFancy) {
    className += ' fancy';
  }

  return (
    <div
      className={className}
      onPointerEnter={() => setHover(true)}
      onPointerLeave={() => setHover(false)}
    >
      <h1>{score}</h1>
      <button onClick={() => setScore(score + 1)}>
        Add one
      </button>
    </div>
  );
}

test('той самий компонент на тій самій позиції', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<App />)
  await user.click(screen.getByRole('button', { name: 'Add one' }))
  await user.click(screen.getByRole('button', { name: 'Add one' }))
  console.log('рахунок до галочки:', screen.getByRole('heading').textContent)
  await user.click(screen.getByLabelText('Use fancy styling'))
  console.log('рахунок після галочки:', screen.getByRole('heading').textContent)
})
```

```text
рахунок до галочки: 2
рахунок після галочки: 2
```

Компонент має два `return` із різними тегами `<Counter />`, але `Counter` в обох стоїть першою дитиною `<div>`, тому
React зберіг його стан. На сторінці цей код стоїть у застереженні `Pitfall`, найважливішому в цій главі. Сторінка
каже: для React важить позиція в дереві, а не в розмітці. Тут же з'являється слово **address**, адреса: «перша дитина
першої дитини кореня».

Лекція показує десять схожих записів, щоб ви відчули межу цього правила.

### `Different components at the same position reset state`

Перший приклад міняє `<Counter />` на `<p>`, і стан зникає. Другий приклад цікавіший: лічильник лежить то в
`<section>`, то в `<div>`, тому сам лічильник на вигляд той самий, а стан теж зникає, бо **subtree**, тобто піддерево,
створено заново. Звідси правило сторінки: щоб стан вижив між рендерами, будова дерева має збігатися.

**Застереження про вкладені компоненти.** Наступний `Pitfall` пояснює, чому не можна оголошувати компонент усередині
компонента. Кожен рендер батька створює іншу функцію, а інша функція є іншим типом. Лекція «Компоненти й модулі» вже
показувала це на прикладі з кімнатою й термостатом, а лінт проєкту позначає такий код помилкою.

### `Resetting state at the same position`

Приклад із двома гравцями, Taylor і Sarah, показує випадок, коли збереження стану є проблемою: рахунок одного
переходить до другого. Глава пропонує два способи, і теорія дня проганяє обидва.

**`Option 1: Rendering a component in different positions`.** Два окремі вирази дають дві позиції. Коли один лічильник
показано, інша позиція порожня. Розділ чесно каже, що це зручно лише для кількох компонентів, а також що стан
знищується при кожному зникненні.

**`Option 2: Resetting state with a key`.** Сторінка починає з фрази, що ключі потрібні не лише для списків, і
пояснює: типово React розрізняє компоненти за порядком серед дітей, а ключ називає конкретний екземпляр. Ключове
речення таке: ключ стає частиною позиції замість порядку. Ось приклад цього розділу у файлі тесту. Тест двічі додає
очко гравцеві Taylor, а потім двічі перемикає гравця:

Файл `spa/src/lab/f1-d12/docs-scoreboard.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d12/docs-scoreboard.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код узято зі сторінки Preserving and Resetting State, розділ Option 2: Resetting state with a key. Прибрано лише export default.
function Scoreboard() {
  const [isPlayerA, setIsPlayerA] = useState(true);
  return (
    <div>
      {isPlayerA ? (
        <Counter key="Taylor" person="Taylor" />
      ) : (
        <Counter key="Sarah" person="Sarah" />
      )}
      <button onClick={() => {
        setIsPlayerA(!isPlayerA);
      }}>
        Next player!
      </button>
    </div>
  );
}

function Counter({ person }) {
  const [score, setScore] = useState(0);
  const [hover, setHover] = useState(false);

  let className = 'counter';
  if (hover) {
    className += ' hover';
  }

  return (
    <div
      className={className}
      onPointerEnter={() => setHover(true)}
      onPointerLeave={() => setHover(false)}
    >
      <h1>{person}'s score: {score}</h1>
      <button onClick={() => setScore(score + 1)}>
        Add one
      </button>
    </div>
  );
}

test('ключ скидає рахунок', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Scoreboard />)
  await user.click(screen.getByRole('button', { name: 'Add one' }))
  await user.click(screen.getByRole('button', { name: 'Add one' }))
  console.log(screen.getByRole('heading').textContent)
  await user.click(screen.getByRole('button', { name: 'Next player!' }))
  console.log(screen.getByRole('heading').textContent)
  await user.click(screen.getByRole('button', { name: 'Next player!' }))
  console.log(screen.getByRole('heading').textContent)
})
```

```text
Taylor's score: 2
Sarah's score: 0
Taylor's score: 0
```

Рахунок Taylor не перейшов до Sarah, а після повернення до Taylor почався з нуля, бо разом зі старим ключем зник і
старий стан. Коротка примітка `Note` застерігає, що ключі не є глобальними: вони діють лише серед дітей одного батька.

### `Resetting a form with a key`

Це зразок для другого пункту вашого дня. У прикладі чат має поле вводу зі станом, і текст лишається після вибору
іншого одержувача. Сторінка пояснює, чому це небезпечно: людина може випадково надіслати написане не тому адресату.
Виправлення займає один атрибут `key={to.id}`. Сторінка додає, що React створює заново і компонент, і стан під ним, і
елементи документа.

### `Preserving state for removed components`

Цей згорнутий блок відповідає на зворотне запитання: як зберегти чернетку, якщо хочеться її повернути. Є три способи:
показати всі чати й сховати зайві стилем, підняти чернетки в батька або додатково зберігати їх у `localStorage`.
Сторінка називає другий спосіб найпоширенішим. Лекція показує його запуском. Останнє речення блоку каже, що ключ
доречний за будь-якого вибору, бо чат з однією людиною за змістом відрізняється від чату з іншою.

### `Recap` і `Challenges`

Вправ тут п'ять, і вони добре тренують тему. Усі вони пов'язані не з вашим кодом, а з іншими прикладами, тому їх можна
робити перед практикою.

| Вправа | Що вона тренує | Чи робити сьогодні |
|--------|----------------|--------------------|
| `Fix disappearing input text` | форма стоїть на різних позиціях у двох гілках | так, це типова помилка |
| `Swap two form fields` | ключ зберігає стан під час перестановки | так |
| `Reset a detail form` | ключ на формі редагування | так, бо вона найближча до другого пункту дня |
| `Clear an image while it's loading` | ключ на елементі `<img>`, щоб створити вузол заново | за бажанням |
| `Fix misplaced state in the list` | індекс як ключ чіпляє стан до місця, а не до запису | за бажанням, бо лекція «Списки й ключі» це вже розбирала |

**Навіщо це вам.** З цієї глави береться весь механізм другого пункту. Файл `Messenger.tsx` є випадком `Resetting a
form with a key`.

## `You Might Not Need an Effect`: `Resetting all state when a prop changes`

**Де читати:**
[react.dev/learn/you-might-not-need-an-effect](https://react.dev/learn/you-might-not-need-an-effect#resetting-all-state-when-a-prop-changes).

**Що це за текст.** Це глава про випадки, коли ефект не потрібен. Цілком її читає тема «Коли ефект не потрібен».
Сьогодні потрібен лише один розділ. Він написаний для людини, яка ще не вчила ефекти докладно, тому короткого
пояснення в лекції досить.

**Якщо часу мало,** прочитайте цей розділ повністю: він займає менше сторінки.

### `Resetting all state when a prop changes`

Приклад: сторінка профілю `ProfilePage` має поле коментаря, і коментар лишається під час переходу до іншого профілю.
Перше рішення очищає поле ефектом. Сторінка позначає його як таке, якого слід уникати, і називає дві причини. Перша:
компонент і його діти спершу отримують рендер зі **stale value**, тобто застарілим значенням, а потім ще один рендер.
Друга: скидати доведеться в кожному вкладеному компоненті зі станом.

Друге рішення ділить компонент на два. Зовнішній `ProfilePage` отримує `userId` звичайним пропсом і малює внутрішній
`Profile` із `key={userId}`. Сторінка звертає увагу на зручний наслідок: тим, хто використовує `ProfilePage`, не треба
знати про ключ, бо це внутрішня деталь. У вашому дні цей прийом не потрібен, бо ключ ставить сам `Messenger`, але він
стане в пригоді, коли зовнішній код не повинен про це думати.

### `Adjusting some state when a prop changes`

Цей розділ не задано, але він стоїть одразу після. Він розв'язує випадок, коли скинути треба лише частину стану, і
показує зміну стану просто під час рендеру. Сторінка визнає, що такий запис важко зрозуміти. Сьогодні досить знати, що
він існує.

### Застереження зі сторінки `useEffect`

Картка дня й теорія кажуть про кадр зі старим текстом, а глава каже лише про рендер. Коли саме виконується ефект
відносно малювання, описує інша сторінка: [`useEffect`, розділ
`Caveats`](https://react.dev/reference/react/useEffect#caveats). Якщо ефект викликано не взаємодією людини, React
зазвичай дає браузеру спершу намалювати екран. Якщо ефект викликано взаємодією, React може виконати його до малювання,
але й тоді браузер може встигнути перемалювати екран, перш ніж React обробить оновлення стану з ефекту. Лекція
наводить результат запуску в Chrome.

**Навіщо це вам.** Цей розділ є причиною перевірки в `recipe.test.tsx`: у коді `Chat.tsx` і `Messenger.tsx` не має
бути `useEffect`.

## Що ще трапляється в заготовці, але не задано в читанні

Цих сторінок немає у списку «Читати», бо вам потрібно лише кілька рядків. Вони допоможуть зрозуміти приклади в
`examples.test.tsx` і `snapshot.test.tsx`.

### Атрибути `aria-expanded` і `aria-pressed`

**Де читати:** MDN,
[`aria-expanded`](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Attributes/aria-expanded)
і [`aria-pressed`](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Attributes/aria-pressed).
Сервер цього матеріалу називається `mdn-docs`.

Це атрибути, які повідомляють допоміжним технологіям, наприклад читачу екрана, про стан кнопки. Перший каже, чи
розгорнуто вміст, яким вона керує. Другий каже, чи кнопка натиснута як перемикач. На вигляд сторінки вони самі не
впливають. У ваших тестах вони потрібні ще й для того, щоб знайти кнопку за станом.

### Параметр `expanded` у запитах за роллю

**Де читати:** [Testing Library, `ByRole`](https://testing-library.com/docs/queries/byrole). Сервер цього матеріалу
називається `testing-library-docs`.

Запит за роллю можна звузити за станом елемента. Функція `openTitles` у заготовці робить саме це. Ось різниця між
двома видами запитів:

Файл `spa/src/lab/f1-d12/expanded.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d12/expanded.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render, screen } from '@testing-library/react'
import { test } from 'vitest'

test('expanded у запиті за роллю', () => {
  render(<><button aria-expanded={true}>Жанри</button><button aria-expanded={false}>Автори</button><button>Кошик</button></>)
  console.log('expanded: true →', screen.getAllByRole('button', { expanded: true }).map((b) => b.textContent))
  console.log('expanded: false →', screen.getAllByRole('button', { expanded: false }).map((b) => b.textContent))
})
```

```text
expanded: true → [ 'Жанри' ]
expanded: false → [ 'Автори' ]
```

Кнопка «Кошик» не має атрибута, тому не потрапила в жодний список. Коли відкритих кнопок немає, запит `getAll...`
кидає помилку, а `queryAll...` повертає порожній масив:

Файл `spa/src/lab/f1-d12/expanded-none.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d12/expanded-none.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render, screen } from '@testing-library/react'
import { test } from 'vitest'

test('жодної відкритої кнопки', () => {
  render(<><button aria-expanded={false}>Жанри</button><button aria-expanded={false}>Автори</button></>)
  console.log('queryAll →', screen.queryAllByRole('button', { expanded: true }).length)
  try {
    screen.getAllByRole('button', { expanded: true })
  } catch (error) {
    // Повідомлення помилки довге, тому друкуємо лише назву й перший рядок.
    console.log('getAll →', (error as Error).name, (error as Error).message.split('\n')[0])
  }
})
```

```text
queryAll → 0
getAll → TestingLibraryElementError Unable to find an accessible element with the role "button"
```

Тому приклад «клацання по відкритому закриває все» пишуть через `queryAllByRole`, як радить крок «Приклади» в практиці.

### `rerender` з `render`

**Де читати:** [Testing Library, API](https://testing-library.com/docs/react-testing-library/api/).

Функція `render` повертає `rerender`, яка малює на тому самому місці новий елемент. Лекція «Події й стан» уже нею
користувалася. Для вашого прикладу на керовану панель вона зручна: тест сам виконує роль батька й передає інший пропс.

### Шпигун `vi.fn` і `toHaveBeenCalledExactlyOnceWith`

**Де читати:** [Vitest, `vi`](https://vitest.dev/api/vi) і [Vitest, `expect`](https://vitest.dev/api/expect). Сервер
цього матеріалу називається `vitest-docs`.

Лекція «Події й стан» пояснила шпигуна. Новий тут лише матчер, який разом перевіряє дві речі: виклик був рівно один, і
аргументи такі:

Файл `spa/src/lab/f1-d12/spy.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d12/spy.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test, vi } from 'vitest'

test('шпигун і toHaveBeenCalledExactlyOnceWith', async () => {
  const user = userEvent.setup() // цей об'єкт натискає кнопки замість людини
  const onBuy = vi.fn()
  render(<button onClick={() => onBuy('Кобзар', 2)}>Купити</button>)
  await user.click(screen.getByRole('button'))
  expect(onBuy).toHaveBeenCalledExactlyOnceWith('Кобзар', 2)
  console.log('шпигун отримав:', onBuy.mock.calls)
})
```

```text
шпигун отримав: [ [ 'Кобзар', 2 ] ]
```

### Рядки `void` у заготовці

Запис `void title` обчислює змінну й нічого з нею не робить. Він стоїть у заглушці лише для того, щоб `tsc` не
скаржився на невикористане ім'я, поки ви не написали тіло. Коли пишете тіло, ці рядки видаляйте.

### Позначка `?raw` у `recipe.test.tsx`

Лекція «Пропси й умовний рендер» пояснила цей запис: Vite віддає файл рядком, і тест читає ваш код як текст. Функція
`codeOnly` у цьому файлі спершу прибирає рядки коментарів, тому слово `useEffect` у коментарі перевірка не зачепить.

## Перевірте себе

**1. Які три кроки підняття стану називає глава?**

<details><summary>Відповідь</summary>

Прибрати стан із дітей, передати дані від спільного батька, додати стан у батька разом із передачею обробника вниз.

</details>

**2. Чому глава каже, що «керований» і «некерований» не є точними термінами?**

<details><summary>Відповідь</summary>

Більшість компонентів має і пропси, і власний стан. Тому корисніше запитувати про кожне значення окремо: його задає
батько чи сам компонент.

</details>

**3. Що означає речення про те, що важить позиція в дереві, а не в розмітці?**

<details><summary>Відповідь</summary>

Два теги `<Counter />` у різних гілках `if` можуть дати одну позицію, і тоді це один екземпляр. React не бачить ваших
умов, а бачить лише повернуте дерево.

</details>

**4. Які два способи скинути стан на тій самій позиції пропонує глава і чим вони відрізняються?**

<details><summary>Відповідь</summary>

Перший показує компоненти на різних позиціях і зручний лише для кількох компонентів. Другий дає кожному компоненту
`key`, і він є загальнішим. В обох випадках стан знищується, коли компонент зникає.

</details>

**5. Що саме сторінка каже про область дії ключів?**

<details><summary>Відповідь</summary>

Ключі не є глобальними, бо вони задають позицію лише серед дітей одного батька. Тому той самий ключ можна вжити в
іншому батькові.

</details>

**6. Які дві причини проти ефекту називає розділ `Resetting all state when a prop changes`?**

<details><summary>Відповідь</summary>

Перша: компонент і діти спершу отримують рендер із застарілим значенням, а потім ще один. Друга: скидати довелося б у
кожному вкладеному компоненті зі станом.

</details>

**7. Як зберегти чернетку для кожного одержувача і який спосіб сторінка називає найпоширенішим?**

<details><summary>Відповідь</summary>

Найпоширеніший спосіб полягає в тому, щоб підняти чернетки в батька. Два інші способи: показувати всі чати й ховати
зайві стилем або додатково зберігати текст у `localStorage`.

</details>

**8. Чим `getAllByRole` відрізняється від `queryAllByRole`, коли нічого не знайдено?**

<details><summary>Відповідь</summary>

Перший кидає помилку, а другий повертає порожній масив. Тому для перевірки «немає жодної» беруть другий.

</details>
