# Розбір читання. Фаза 1, день 7. Події й стан

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де в чужих текстах що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Читайте в такому порядку: спершу лекцію, потім `Responding to Events`, потім `State: A Component's Memory`. Далі
прочитайте в довіднику `<input>` один розділ про кероване поле, бо на ньому стоїть анкета `ContactForm`, практика
частини 2. Сторінку `user-event: Introduction` прочитайте перед тим, як писати приклади. Розділ `3.1` книжки ви вже
знаєте, тому досить таблиці наприкінці. Специфікацій у сьогоднішньому читанні немає.

Приклади в документації React написані на JavaScript у файлах `.js`, а ваш проєкт написано на TypeScript у файлах
`.tsx`. Приклади цього розбору запущено на React 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node, а
не в самому браузері.

Кожен приклад лежить у тій самій теці `spa/src/lab/f1-d07/`, що й приклади лекції, і запускається так само: над ним
стоїть команда, яку виконують із теки `spa`. Приклад зі сторінки документації ми переносимо в файл тесту майже без
змін, а що саме змінили, сказано в коментарі над кодом. Під кожним прикладом стоїть те, що надрукував запуск. Сторінки
React часто викликають `alert`, а jsdom не вміє показувати таке вікно. Тому тести підміняють `alert` записом
`vi.spyOn(window, 'alert')`, і замість вікна в консолі з'являється рядок `alert: …`.

## `Responding to Events`

**Де читати:** [react.dev/learn/responding-to-events](https://react.dev/learn/responding-to-events).

**Що це за текст.** Це сторінка команди React про те, як компонент реагує на дії людини. Вона містить вікна з кодом,
які можна правити просто в браузері, і дві вправи.

**Якщо часу мало,** прочитайте застереження `Pitfall` у розділі `Adding event handlers`, потім `Passing event handlers
as props` і `Preventing default behavior`.

### `Adding event handlers`

Сторінка починає з кнопки, яка нічого не робить, і за три кроки додає обробник: оголосити функцію `handleClick`
усередині компонента, написати її тіло, передати її записом `onClick={handleClick}`. Далі сторінка показує, що той
самий обробник можна записати просто в JSX, звичайною функцією або стрілкою, і всі ці записи рівноцінні.

**Застереження `Pitfall`.** Воно описує пастку дня, тому прочитайте в ньому кожне речення. Сторінка наводить дві
таблиці «правильно і неправильно»: одну для імені функції, другу для коду, написаного просто в дужках. Причина
сформульована так: JavaScript усередині фігурних дужок JSX виконується одразу. Запис `<button onClick={alert('...')}>`
тому покаже повідомлення під час кожного рендеру, а не при клацанні.

Сторінка не каже, що буде, коли результат виклику не є функцією. Про це розповідає лекція, підрозділ «Що React робить із тим, що отримав».

### `Reading props in event handlers`

Обробник оголошено всередині компонента, тому він бачить пропси цього компонента. Приклад показує `AlertButton`, у
якого проп `message` потрапляє в `alert`. Ви вже знаєте цей механізм з лекції «Функції та замикання»: обробник є
замиканням. Тест показує приклад сторінки й клацає обидві кнопки:

Файл `spa/src/lab/f1-d07/docs-alert-button.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d07/docs-alert-button.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import type { ReactNode } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test, vi } from 'vitest'

// Код компонентів узято зі сторінки Responding to Events. Прибрано export default, а пропсам додано типи.
function AlertButton({ message, children }: { message: string; children: ReactNode }) {
  return (
    <button onClick={() => alert(message)}>
      {children}
    </button>
  );
}

function Toolbar() {
  return (
    <div>
      <AlertButton message="Playing!">
        Play Movie
      </AlertButton>
      <AlertButton message="Uploading!">
        Upload Image
      </AlertButton>
    </div>
  );
}

test('AlertButton читає свій проп', async () => {
  const user = userEvent.setup()
  // jsdom не вміє показувати alert, тому тест підміняє його друком у консоль.
  vi.spyOn(window, 'alert').mockImplementation((message) => console.log('alert:', message))
  render(<Toolbar />)
  await user.click(screen.getByRole('button', { name: 'Play Movie' }))
  await user.click(screen.getByRole('button', { name: 'Upload Image' }))
})
```

```text
alert: Playing!
alert: Uploading!
```

Кожна кнопка показала свій текст, бо стрілка кожної кнопки замкнула власний проп `message`.

### `Passing event handlers as props`

На цьому розділі стоїть компонент `CityPicker`, практика частини 1. Батько часто сам вирішує, що має робити кнопка
дитини. Приклад показує `Button`, яка приймає проп `onClick` і передає його далі у вбудований `<button>`. Компоненти
`PlayButton` і `UploadButton` передають у `Button` різні функції, тому той самий вигляд кнопки поводиться по-різному.

У прикладі сторінки функції в дитину передаються без аргументів. У вашому завданні дитина має передати назву міста,
тому між кнопкою й пропом стоїть стрілка.

### `Naming event handler props`

Вбудовані теги розуміють лише назви подій браузера. Для власних компонентів назву вибираєте ви, і сторінка показує це
на кумедному пропі `onSmash`. Домовленість проста: назва починається з `on`, далі йде велика літера.

Наступний приклад важливий для вашого коду. Компонент `Toolbar` отримує `onPlayMovie` й `onUploadImage`, тобто назви
описують подію в застосунку, а не клацання. Батько `App` не знає, що всередині це клацання: `Toolbar` міг би запускати
ті самі функції клавішею. Саме тому в практиці дня проп називається `onSelect`, а не `onCityClick`. Ось цей приклад
сторінки в файлі тесту:

Файл `spa/src/lab/f1-d07/docs-toolbar-events.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d07/docs-toolbar-events.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import type { ReactNode } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test, vi } from 'vitest'

// Код компонентів узято зі сторінки Responding to Events, розділ Naming event handler props.
// Прибрано export default, а пропсам додано типи.
function App() {
  return (
    <Toolbar
      onPlayMovie={() => alert('Playing!')}
      onUploadImage={() => alert('Uploading!')}
    />
  );
}

function Toolbar({ onPlayMovie, onUploadImage }: { onPlayMovie: () => void; onUploadImage: () => void }) {
  return (
    <div>
      <Button onClick={onPlayMovie}>
        Play Movie
      </Button>
      <Button onClick={onUploadImage}>
        Upload Image
      </Button>
    </div>
  );
}

function Button({ onClick, children }: { onClick: () => void; children: ReactNode }) {
  return (
    <button onClick={onClick}>
      {children}
    </button>
  );
}

test('Toolbar з onPlayMovie', async () => {
  const user = userEvent.setup()
  // jsdom не вміє показувати alert, тому тест підміняє його друком у консоль.
  vi.spyOn(window, 'alert').mockImplementation((message) => console.log('alert:', message))
  render(<App />)
  await user.click(screen.getByRole('button', { name: 'Play Movie' }))
  await user.click(screen.getByRole('button', { name: 'Upload Image' }))
})
```

```text
alert: Playing!
alert: Uploading!
```

`Toolbar` нічого не знає про `alert`: він лише передав кнопкам функції, які отримав від `App`.

Примітка `Note` наприкінці просить брати правильний тег: для клацання беруть `<button>`, а не `<div>`, бо справжня
кнопка вже працює з клавіатури.

### `Event propagation`

Сторінка показує `<div>` із двома кнопками, і в кожного є свій `onClick`. Клацання по кнопці викликає спершу обробник
кнопки, потім обробник `<div>`. Лекція «DOM і події» пояснювала цей шлях події докладно. Застереження `Pitfall` додає
виняток: у React спливають усі події, крім `onScroll`.

### `Stopping propagation`

Тут сторінка вперше каже, що обробник отримує об'єкт події, і що його зазвичай називають `e`. Метод
`e.stopPropagation()` не дає події дійти до батьків. Нижче подія проходить картку з двома кнопками: перша кнопка
нічого не зупиняє, а друга викликає `stopPropagation`. Картка має ще й обробник для шляху події вниз, від документа до
кнопки; у лекції «DOM і події» цей шлях названо зануренням, а про сам запис ідеться в наступному підрозділі:

Файл `spa/src/lab/f1-d07/propagation.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d07/propagation.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

test('спливання й stopPropagation', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(
    <div onClickCapture={() => console.log('картка, шлях униз')} onClick={() => console.log('картка, шлях угору')}>
      <button onClick={() => console.log('кнопка')}>Лате</button>
      <button onClick={(e) => { e.stopPropagation(); console.log('кнопка зі stopPropagation') }}>Чай</button>
    </div>,
  )
  await user.click(screen.getByRole('button', { name: 'Лате' }))
  console.log('--')
  await user.click(screen.getByRole('button', { name: 'Чай' }))
})
```

```text
картка, шлях униз
кнопка
картка, шлях угору
--
картка, шлях униз
кнопка зі stopPropagation
```

### `Capture phase events`

Це згорнутий блок із додатковою думкою. Суфікс `Capture` у назві пропа просить React викликати обробник на шляху події
вниз. Такий обробник спрацює, навіть якщо кнопка зупинила подію, і це видно у двох останніх рядках виводу вище:
«картка, шлях униз» надруковано, а рядка «картка, шлях угору» після кнопки зі `stopPropagation` немає. Сторінка каже,
що цей запис корисний для аналітики чи маршрутизаторів, а у звичайному коді застосунку він вам навряд чи знадобиться.
Сьогодні його можна лише переглянути.

### `Passing handlers as alternative to propagation`

Сторінка радить: якщо важко простежити, які обробники спрацьовують через спливання, нехай дитина сама викличе проп
батька. Такий виклик видно в коді, а спливання відбувається неявно. Ваш `CityPicker` працює саме так.

### `Preventing default behavior`

Форма з кнопкою всередині при надсиланні перезавантажує всю сторінку. Метод `e.preventDefault()` це скасовує. Сторінка
показує дві однакові форми, і лише друга викликає `preventDefault`. Ось обидві, кожна в своєму файлі тесту:

Файл `spa/src/lab/f1-d07/docs-signup-reload.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d07/docs-signup-reload.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test, vi } from 'vitest'

// Код компонента узято зі сторінки Responding to Events, перший приклад розділу Preventing default behavior. Прибрано лише export default.
function Signup() {
  return (
    <form onSubmit={() => alert('Submitting!')}>
      <input />
      <button>Send</button>
    </form>
  );
}

test('Signup: reload', async () => {
  const user = userEvent.setup()
  // jsdom не вміє показувати alert, тому тест підміняє його друком у консоль.
  vi.spyOn(window, 'alert').mockImplementation((message) => console.log('alert:', message))
  render(<Signup />)
  await user.click(screen.getByRole('button', { name: 'Send' }))
})
```

```text
alert: Submitting!
Not implemented: HTMLFormElement's requestSubmit() method
```

Файл `spa/src/lab/f1-d07/docs-signup-prevent.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d07/docs-signup-prevent.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test, vi } from 'vitest'

// Код компонента узято зі сторінки Responding to Events, другий приклад розділу Preventing default behavior. Прибрано лише export default.
function Signup() {
  return (
    <form onSubmit={e => {
      e.preventDefault();
      alert('Submitting!');
    }}>
      <input />
      <button>Send</button>
    </form>
  );
}

test('Signup: prevent', async () => {
  const user = userEvent.setup()
  // jsdom не вміє показувати alert, тому тест підміняє його друком у консоль.
  vi.spyOn(window, 'alert').mockImplementation((message) => console.log('alert:', message))
  render(<Signup />)
  await user.click(screen.getByRole('button', { name: 'Send' }))
})
```

```text
alert: Submitting!
```

Обидві форми показали `alert`, бо React викликав `onSubmit`. Після першої jsdom ще й надрукував, що не вміє виконати
надсилання форми: у браузері на цьому місці сторінка перезавантажилася б. Друга форма скасувала дію браузера, і цього
рядка немає. Сторінка окремо просить не плутати два методи: `stopPropagation` зупиняє обробники вище в дереві, а
`preventDefault` скасовує дію браузера, і між собою вони не пов'язані.

Сторінка не каже, що кнопка всередині форми за замовчуванням надсилає форму навіть тоді, коли ви цього не хотіли.
Лекція показує це запуском, а тому кнопки міст у заготовці мають `type="button"`.

### `Can event handlers have side effects?`

**Побічним ефектом** називають будь-яку зміну поза самим обчисленням, наприклад запис у стан чи запит до сервера.
Сторінка каже, що обробник є найкращим місцем для них. На відміну від функції компонента, обробник не мусить бути
чистим. Про чистоту розповідав день 5 цієї фази, «Чистота й дерево». Наприкінці сторінка веде вас до стану, бо щоб
щось змінити, це треба десь зберігати.

### `Recap` і `Challenges`

`Recap` повторює сказане, і перші два його пункти варто запам'ятати дослівно.

| Вправа | Що вона тренує | Чи робити сьогодні |
|--------|----------------|--------------------|
| `Fix an event handler` | помітити дужки в `onClick` | так, це хвилина роботи |
| `Wire up the events` | передати проп у `onClick` і зупинити спливання | так, бо тут обидві теми разом |

**Навіщо це вам.** Застереження `Pitfall` описує пастку дня, а ваш приклад «під час рендеру `onSelect` не
викликається» записує її тестом. На `Passing event handlers as props` стоїть компонент `CityPicker`.

## `State: A Component's Memory`

**Де читати:** [react.dev/learn/state-a-components-memory](https://react.dev/learn/state-a-components-memory).

**Що це за текст.** Сторінка пояснює, що таке стан і навіщо він потрібен, на одному прикладі: галереї скульптур із
кнопкою «Next». Дані лежать у файлі `data.js`, і для теми вони не важливі.

**Якщо часу мало,** прочитайте `When a regular variable isn't enough`, `Anatomy of useState` і `State is isolated and
private`.

### `When a regular variable isn't enough`

Компонент `Gallery` тримає номер скульптури в змінній `let index = 0`, а обробник збільшує її. Натискання нічого не
змінює. Сторінка називає дві причини: локальні змінні не зберігаються між рендерами, а їхня зміна не запускає рендер.
Звідси дві вимоги: зберегти дані й попросити новий рендер. Лекція показує обидві причини окремо запуском, зі змінною
`cups`. Ось сам приклад сторінки. Тест двічі клацає «Next» і друкує лічильник і назву скульптури:

Файл `spa/src/lab/f1-d07/docs-gallery-variable.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d07/docs-gallery-variable.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Дані сторінки довгі, тому ми замінили їх двома власними записами з тими самими полями.
const sculptureList = [{
  name: 'Перша скульптура',
  artist: 'Перший автор',
  description: 'Опис першої скульптури.',
  url: 'https://example.com/1.jpg',
  alt: 'Перша скульптура'
}, {
  name: 'Друга скульптура',
  artist: 'Другий автор',
  description: 'Опис другої скульптури.',
  url: 'https://example.com/2.jpg',
  alt: 'Друга скульптура'
}];

// Компонент узято зі сторінки State: A Component's Memory, розділ When a regular variable isn't enough.
// Прибрано лише export default та імпорт даних.
function Gallery() {
  let index = 0;

  function handleClick() {
    index = index + 1;
  }

  let sculpture = sculptureList[index];
  return (
    <>
      <button onClick={handleClick}>
        Next
      </button>
      <h2>
        <i>{sculpture.name} </i>
        by {sculpture.artist}
      </h2>
      <h3>
        ({index + 1} of {sculptureList.length})
      </h3>
      <img
        src={sculpture.url}
        alt={sculpture.alt}
      />
      <p>
        {sculpture.description}
      </p>
    </>
  );
}

test('Gallery зі звичайною змінною', async () => {
  const user = userEvent.setup()
  render(<Gallery />)
  await user.click(screen.getByRole('button', { name: 'Next' }))
  await user.click(screen.getByRole('button', { name: 'Next' }))
  console.log(screen.getByRole('heading', { level: 3 }).textContent, '|', screen.getByRole('heading', { level: 2 }).textContent)
})
```

```text
(1 of 2) | Перша скульптура by Перший автор
```

Після двох клацань галерея досі показує першу скульптуру, як і пише сторінка.

### `Adding a state variable`

Тут три кроки: імпортувати `useState`, замінити `let index = 0` на `const [index, setIndex] = useState(0)` і в
обробнику викликати `setIndex(index + 1)`. Примітка поруч пояснює квадратні дужки як деструктуризацію масиву. Файл
нижче містить `Gallery` після цих трьох кроків, а також компонент `Page` із розділу `State is isolated and private`;
сам розділ ви прочитаєте в частині 3. Тест спершу клацає «Next» в одній галереї, а потім показує `Page` і клацає
«Next» лише в першій із двох галерей:

Файл `spa/src/lab/f1-d07/docs-gallery-state.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d07/docs-gallery-state.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react';
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Дані сторінки довгі, тому ми замінили їх двома власними записами з тими самими полями.
const sculptureList = [{
  name: 'Перша скульптура',
  artist: 'Перший автор',
  description: 'Опис першої скульптури.',
  url: 'https://example.com/1.jpg',
  alt: 'Перша скульптура'
}, {
  name: 'Друга скульптура',
  artist: 'Другий автор',
  description: 'Опис другої скульптури.',
  url: 'https://example.com/2.jpg',
  alt: 'Друга скульптура'
}];

// Той самий Gallery після трьох кроків розділу Adding a state variable: імпорт useState,
// const [index, setIndex] = useState(0) замість let index = 0 і setIndex(index + 1) в обробнику.
function Gallery() {
  const [index, setIndex] = useState(0);

  function handleClick() {
    setIndex(index + 1);
  }

  let sculpture = sculptureList[index];
  return (
    <>
      <button onClick={handleClick}>
        Next
      </button>
      <h2>
        <i>{sculpture.name} </i>
        by {sculpture.artist}
      </h2>
      <h3>
        ({index + 1} of {sculptureList.length})
      </h3>
      <img
        src={sculpture.url}
        alt={sculpture.alt}
      />
      <p>
        {sculpture.description}
      </p>
    </>
  );
}

// Компонент Page узято з розділу State is isolated and private.
function Page() {
  return (
    <div className="Page">
      <Gallery />
      <Gallery />
    </div>
  );
}

test('Gallery зі станом і дві галереї', async () => {
  const user = userEvent.setup()
  const { unmount } = render(<Gallery />)
  await user.click(screen.getByRole('button', { name: 'Next' }))
  console.log('одна галерея:', screen.getByRole('heading', { level: 3 }).textContent)
  unmount()
  const { container } = render(<Page />)
  await user.click(screen.getAllByRole('button', { name: 'Next' })[0])
  const counters = within(container).getAllByRole('heading', { level: 3 }).map((h) => h.textContent)
  console.log('дві галереї:', counters.join(' і '))
})
```

```text
одна галерея: (2 of 2)
дві галереї: (2 of 2) і (1 of 2)
```

Одна галерея перейшла до другої скульптури. На сторінці з двома галереями змінилася лише перша, бо кожна має власний
стан.

### `Meet your first Hook`

Сторінка дає означення: **хуком** називають функцію, ім'я якої починається з `use`. Такі функції доступні лише під час
рендеру. Застереження `Pitfall` формулює правило: хуки викликають лише на верхньому рівні компонента або власного
хука, а не в умові, циклі чи вкладеній функції. Обробник теж є вкладеною функцією.

### `Anatomy of useState`

Домовленість про імена: `something` і `setSomething`. Єдиний аргумент є початковим значенням. Далі сторінка проходить
чотири кроки: перший рендер повертає `[0, setIndex]`, клацання викликає `setIndex(1)`, другий рендер бачить той самий
запис `useState(0)`, але повертає `[1, setIndex]`. Сторінка каже прямо, що React пам'ятає значення, але не наголошує
на наслідку: аргумент на другому рендері ігнорується. Лекція показує цей наслідок на пропі `start`.

### `Giving a component multiple state variables`

Компонент може мати кілька станів різних типів. Приклад додає `showMore` поруч з `index`. Поруч є порада, яка на
вигляд суперечить вашій практиці: якщо форма має багато полів, зручніше один стан-об'єкт. Сторінка сама відсилає до
`Choosing the State Structure`, яку ви читатимете в день «Структура стану». Сьогодні в практиці стоїть окремий
`useState` на кожне поле, бо поля не пов'язані. До того ж функція `set` замінює весь об'єкт, а не лише одне його поле,
тому решту полів довелося б щоразу копіювати; це показує теорія частини 3.

### `How does React know which state to return?`

Це згорнутий блок. Запитання таке: `useState` не отримує імені, то звідки він знає, який стан повернути? Відповідь:
React покладається на незмінний порядок викликів. Для кожного компонента React тримає масив пар і лічильник, який
перед рендером стає нулем. Сторінка наводить маленьку модель без React, і читати її необов'язково. Лекція «Проєкт:
Vite, лінт, TypeScript» уже показувала цей механізм таблицею з комірками.

### `State is isolated and private`

На цьому розділі стоїть компонент `TwoForms`, практика частини 3. Той самий `Gallery` поставлено двічі, і в кожного
свій стан. Ви вже бачили це в частині 2, у виводі файла `docs-gallery-state.test.tsx`. Сторінка каже, що стан є
локальним для певного місця на екрані. Вона відрізняє його від змінної модуля, яка є однією на всіх. Батько `Page`
нічого не знає про стан своїх `Gallery` й не може його змінити.

Наприкінці сторінка запитує, що робити, якщо дві галереї мають показувати те саме, і відповідає: прибрати стан із
дітей і покласти його в найближчого спільного батька. Це тема дня «Спільний стан і скидання стану».

### `Recap` і `Challenges`

| Вправа | Що вона тренує | Чи робити сьогодні |
|--------|----------------|--------------------|
| `Complete the gallery` | обмежити стан межами масиву, додати другу кнопку | так |
| `Fix stuck form inputs` | замінити змінні в полях на стан | так, але **після** практики, бо рішення майже збігається з анкетою `ContactForm` |
| `Fix a crash` | хук під умовою, повідомлення `Rendered fewer hooks than expected` | так |
| `Remove unnecessary state` | побачити, коли стан не потрібен | так, а причину пояснить наступний день |

**Навіщо це вам.** Анкета `ContactForm` у частині 2 повторює `When a regular variable isn't enough` і
`Adding a state variable`. А те, про що каже `State is isolated and private`, перевіряють приклади й приховані тести
на `TwoForms` у частині 3.

## `<input>`: кероване поле

**Де читати:**
[react.dev/reference/react-dom/components/input](https://react.dev/reference/react-dom/components/input). На цьому
матеріалі стоїть анкета `ContactForm`, практика частини 2. Це сторінка довідника, а не підручника. Такі сторінки
описують кожен проп і не читаються суцільно.

**Якщо часу мало,** прочитайте `Controlling an input with a state variable` до застереження `Pitfall` включно.

### `Providing a label for an input`

Поле зазвичай кладуть усередину `<label>`. Клацання по підпису тоді переводить фокус на поле. Сторінка каже, що це
корисно й для програм читання екрана. Запит `getByRole('textbox', { name: "Ім'я" })` у файлах дня знаходить поле саме
за цим підписом.

### `Providing an initial value for an input`

Проп `defaultValue` задає початкове значення для текстового поля. Цей спосіб вживають, коли стан не потрібен.

### `Controlling an input with a state variable`

Сторінка називає `<input />` некерованим. Щоб зробити поле керованим, йому передають проп `value`, і React змушує поле
завжди мати це значення. Ось перший уривок розділу з коментарями сторінки. Тест набирає в полі слово й читає значення:

Файл `spa/src/lab/f1-d07/docs-input-form.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d07/docs-input-form.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Код компонента узято з довідника <input>, розділ Controlling an input with a state variable, перший уривок.
function Form() {
  const [firstName, setFirstName] = useState(''); // Declare a state variable...
  // ...
  return (
    <input
      value={firstName} // ...force the input's value to match the state variable...
      onChange={e => setFirstName(e.target.value)} // ... and update the state variable on any edits!
    />
  );
}

test('кероване поле з довідника', async () => {
  const user = userEvent.setup()
  render(<Form />)
  await user.type(screen.getByRole('textbox'), 'Ліна')
  console.log('у полі:', screen.getByRole<HTMLInputElement>('textbox').value)
})
```

```text
у полі: Ліна
```

Сторінка показує типовий запис із `value` і `onChange`, а потім пояснює, коли кероване поле потрібне: коли значення
треба використати під час рендеру або коли змінити поле можна кількома способами.

Два застереження поруч є головними. Значення не повинно бути `undefined` чи `null`, а початковим значенням має бути
порожній рядок. Застереження `Pitfall` каже: якщо передати `value` без `onChange`, ввести нічого не вдасться, бо React
після кожного натискання поверне полю передане значення. Обробник має оновлювати стан синхронно, тобто в тому самому
виклику, а не після `await`.

### `Optimizing re-rendering on every keystroke`

Кероване поле просить новий рендер на кожне натискання. Якщо в того самого компонента велике дерево дітей, це може
сповільнювати сторінку. Сторінка радить винести поле й стан в окремий компонент. Сьогодні цей розділ можна пропустити,
бо форма маленька.

### `Troubleshooting`

| Розділ | Що там сказано |
|--------|----------------|
| `My text input doesn't update when I type into it` | наведено повідомлення про `value` без `onChange` і три виправлення: `defaultValue`, `onChange` або `readOnly` |
| `My input caret jumps to the beginning on every keystroke` | у стан треба писати саме `e.target.value` і робити це синхронно |
| `I'm getting an error: "A component is changing an uncontrolled input to be controlled"` | початкове значення має бути рядком; для даних із сервера пишуть `value={x ?? ''}` |

Першу й третю помилки лекція показує запуском. Другу в jsdom не побачити, бо там немає курсора, який бачить людина.

**Навіщо це вам.** `<input value={name} onChange={…} />` у заготовці `ContactForm` є прямим застосуванням цього
розділу. Рядок-підсумок під полями показує вміст стану, тому помилку видно відразу.

## `user-event: Introduction`

**Де читати:** [testing-library.com/docs/user-event/intro](https://testing-library.com/docs/user-event/intro). Сервер
цього матеріалу називається `testing-library-docs`.

**Що це за текст.** Це вступ до бібліотеки, яка імітує дії людини в тестах. Сторінка коротка, і її можна прочитати
повністю.

### `Differences from fireEvent`

Testing Library має власну функцію `fireEvent`, яка надсилає одну подію. Сторінка каже, що людина робить більше: щоб
надрукувати текст, вона переводить фокус на поле, натискає клавіші, а браузер змінює вміст поля. Бібліотека
`user-event` описує саме дію людини, тому надсилає всі події, які надіслав би браузер. Ось різниця на одному клацанні:

Файл `spa/src/lab/f1-d07/fire-event-click.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d07/fire-event-click.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { fireEvent, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

test('fireEvent.click і user.click', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  const seen: string[] = []
  const log = (e: { type: string }) => { seen.push(e.type) }
  render(
    <button onPointerDown={log} onMouseDown={log} onFocus={log} onPointerUp={log} onMouseUp={log} onClick={log}>
      Лате
    </button>,
  )
  fireEvent.click(screen.getByRole('button'))
  console.log('fireEvent.click:', seen.join(' '))
  seen.length = 0
  await user.click(screen.getByRole('button'))
  console.log('user.click:', seen.join(' '))
})
```

```text
fireEvent.click: click
user.click: pointerdown mousedown focus pointerup mouseup click
```

Сторінка додає, що `user-event` реалізує не все. Для тих дій, яких у бібліотеці немає, лишається `fireEvent`.

### `Writing tests with userEvent`

Сторінка радить викликати `userEvent.setup()` перед показом компонента, а потім працювати з об'єктом, який цей виклик
повернув. У прикладі цей об'єкт називається `user`. Сторінка радить не робити цього в `before` чи `after`, а лише в
самому тесті або в допоміжній функції.

Наприкінці сказано, що прямі виклики на кшталт `userEvent.click()` усе ще працюють і самі викликають `setup`. Це існує
для переходу зі старої версії та для простих тестів. Приховані перевірки дня, які ви додасте в частині 3, вживають
саме такий запис, а ваші приклади за порадою сторінки вживають `setup()`.

**Навіщо це вам.** Ваші приклади в `examples.test.tsx` вживають `user.click` для кнопок, а з частини 2 ще й
`user.type` для полів. Обидві дії є асинхронними, тому перед ними стоїть `await`.

## How to Design Programs, `3.1 Designing Functions`

**Де читати:** [розділ у книжці](https://htdp.org/2023-8-14/Book/part_one.html#%28part._sec~3adesign-func%29). Сервер
цього матеріалу називається `htdp-book`.

**Що це за текст.** Це книжка How to Design Programs, друге видання, авторів Matthias Felleisen, Robert Bruce Findler,
Matthew Flatt і Shriram Krishnamurthi, видавництва MIT Press, 2018 року. Розбір лише коротко переказує цей розділ, а
оригінал читайте за посиланням.

**Якщо часу мало,** перегляньте лише таблицю нижче. Самі кроки переказує
[розбір читання дня 4 фази 0](f0-d04-reading.md) у розділі «3.1 Designing Functions», а
[розбір дня 9 фази 0](f0-d09-reading.md) показує, чим кожен крок став у TypeScript.

### `The Design Process`

Книжка пропонує шість кроків у певному порядку. Сьогодні вперше з'являється компонент зі станом, і відповідний рядок
заготовки змінюється. Таблиця показує, де кожен крок стоїть у готовому дні, тобто після частини 3:

| Крок у книжці | Що він просить | Де це в заготовці дня |
|---------------|----------------|-----------------------|
| подати інформацію даними | записати опис даних | `CITIES`, `ContactFormProps` і коментар, що порожній рядок означає «ще не введено», `CityPickerProps` |
| сигнатура, призначення, заголовок | сказати, що функція отримує й повертає, одним реченням сказати, що вона робить, написати заглушку | сигнатури в коді, коментар над функцією |
| приклади | наперед записати очікуваний результат | `examples.test.tsx` |
| перелік вхідних даних | записати те, з чого будується результат | коментар у тілі: пропси, стани, їхні функції `set`, імпортовані функції |
| код | замінити заглушку | ваш код за підказками в коментарях |
| перевірка | запустити приклади | `npx vitest run src/lessons/f1-d07` і `npx tsc --noEmit -p tsconfig.app.json` |

Книжка говорить про функції, які отримують дані й повертають результат. Компонент зі станом має ще одне джерело даних,
яке не видно в сигнатурі. Тому перелік вхідних даних сьогодні особливо корисний: у ньому стан записано так само, як і
пропси. Зразком усіх кроків є готова функція `summaryLine`, яка з'явиться в частині 2. Решту ви доводите самі:
`CityPicker` у частині 1, `ContactForm` у частині 2, `cityLine` і `TwoForms` у частині 3. Файл `recipe.test.tsx`, який
ви додасте в частині 3, перевіряє саме цю будову.

## Перевірте себе

**1. Що означає речення сторінки: «Functions passed to event handlers must be passed, not called»?**

<details><summary>Відповідь</summary>

У проп обробника треба покласти саму функцію, щоб React викликав її при клацанні. Дужки після імені виконують функцію
під час рендеру, а в проп потрапляє її результат.

</details>

**2. Чому сторінка `Responding to Events` радить назвати проп `onPlayMovie`, а не `onClick`, якщо всередині це
клацання?**

<details><summary>Відповідь</summary>

Батьку важлива подія застосунку, а не спосіб, яким її запущено. Дитина зможе потім запускати ту саму функцію клавішею,
і батька це не торкнеться.

</details>

**3. Яких двох речей не вистачає звичайній змінній за сторінкою `State: A Component's Memory`?**

<details><summary>Відповідь</summary>

Вона не зберігається між рендерами, і її зміна не запускає новий рендер. `useState` дає обидві можливості.

</details>

**4. Сторінка радить для форми з багатьма полями один стан-об'єкт, а практика дня бере окремий `useState` на кожне
поле. Це суперечність?**

<details><summary>Відповідь</summary>

Ні. Сторінка каже про поля, які зазвичай змінюють разом, і відсилає до окремого розділу про структуру стану. У
практиці поля не пов'язані, а окремі стани позбавляють від пастки, адже функція `set` не зливає об'єкти.

</details>

**5. Що станеться, якщо передати `value` без `onChange`, і які є три способи це виправити за довідником?**

<details><summary>Відповідь</summary>

Поле не дасть нічого ввести, а React надрукує повідомлення. Якщо значення лише початкове, беруть `defaultValue`. Якщо
поле має змінюватися, додають `onChange`. Якщо воно навмисно лише для читання, додають `readOnly`.

</details>

**6. Чим `user.click` відрізняється від `fireEvent.click`?**

<details><summary>Відповідь</summary>

`fireEvent.click` надсилає одну подію `click`. `user.click` імітує всю дію людини: натискання вказівника й кнопки
миші, перехід фокуса, відпускання й лише тоді `click`.

</details>

**7. Чому вправу `Fix stuck form inputs` краще робити після практики?**

<details><summary>Відповідь</summary>

Її рішення майже збігається з анкетою `ContactForm` із практики частини 2: замінити звичайні змінні на стан і в
`onChange` викликати функцію `set`. Спершу варто спробувати самостійно.

</details>
