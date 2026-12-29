# Розбір читання. Фаза 3, день 7. Стор поза React і перепідключення

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні п'ять груп матеріалів. Сторінка довідника React `useSyncExternalStore` і глава посібника `Reusing
Logic with Custom Hooks` пояснюють, як компоненти читають стор. Дві сторінки MDN, `Navigator: onLine property` і `Page
Visibility API`, кажуть, чому стан мережі лише підказка і що буває з фоновою вкладкою. Код бібліотеки partysocket
показує, як перепідключення написали в готовому інструменті. Сторінка Kraken `Reconnection and resilience` каже, що
радить біржа. Розділ `General WSS information` документації Binance ви читали вчора; сьогодні з нього потрібне лише
правило про 24 години.

Читайте в такому порядку: спершу лекцію, потім сторінку `useSyncExternalStore`, бо на ній стоїть увесь день, потім
главу про власні хуки, потім MDN, а код partysocket і сторінку Kraken наостанок, поклавши поруч скрипт лекції
`delays.ts`. Сторінка React займає 20 хвилин, глава про хуки 20, MDN 10, partysocket і Kraken разом 15.

Сервер `react-docs` знає React до 19.3, сервер `partysocket-docs` тримає код partysocket 1.3.0, а сервери `mdn-docs` і
`kraken-spot-docs` тримають по одній версії текстів, яку зняли під час збирання. Стаття «Exponential Backoff And
Jitter» у блозі AWS Architecture, яку теж задано на сьогодні, в ці сервери не входить: її розбір, він стоїть у
частині 3, переказує лише формулу, якою користується лекція. Приклади коду на сторінках ми не запускали, крім двох
прикладів зі сторінки `useSyncExternalStore`, `todosStore` і `useOnlineStatus`: їхній вивід стоїть у відповідних
розділах. Твердження, біля яких стоять слова «наш запуск», перевірено в React 19.3.1, Vitest 5.1.0 із середовищем
jsdom і в Chrome 158 без вікна; код, який дав кожен результат, стоїть у лекції або в практиці. Тексти документації
React поширюються за ліцензією CC-BY 4.0, а код прикладів — за ліцензією MIT, тому приклади наведено дослівно.

## React: `useSyncExternalStore`

**Де читати:**
[react.dev/reference/react/useSyncExternalStore](https://react.dev/reference/react/useSyncExternalStore).

**Що це за текст.** Довідникова сторінка хука: що він отримує, що повертає, як ним користуватися і які з ним бувають
помилки.

**Якщо часу мало,** прочитайте `Parameters`, `Caveats`, `Subscribing to an external store` і обидва розділи
Troubleshooting. Розділи Troubleshooting розібрано в частині 2 цього дня, тож їх можна лишити на другий вечір.

### `Reference`: `Parameters`, `Returns`, `Caveats`

Розділ `Parameters` описує договір, на якому стоїть стор лекції. Функція `subscribe` отримує один аргумент, функцію
`callback`, підписує її на стор і повертає функцію, яка прибирає підписку. Коли стор змінився, `subscribe` має
викликати `callback`: тоді React знову викличе `getSnapshot` і, якщо треба, перемалює компонент. Функція `getSnapshot`
повертає знімок даних, потрібних компоненту, і, поки стор не змінився, повторні виклики мають повертати те саме
значення; React порівнює значення функцією `Object.is`. Третій аргумент, `getServerSnapshot`, потрібен лише для
рендеру на сервері; до нього курс дійде у фазі «Сервер: SSR, стрімінг,
серверні компоненти».

Розділ `Caveats` має три пункти, важливі сьогодні. Знімок має бути незмінним: якщо дані стору змінюються на місці,
`getSnapshot` має повертати новий незмінний знімок, коли дані змінилися, а інакше той самий, збережений. Якщо під час
рендеру передано іншу функцію `subscribe`, React підпишеться на стор заново; щоб цього не було, `subscribe` оголошують
поза компонентом. Нарешті, якщо стор змінився посеред переходу, тобто оновлення, запущеного через `startTransition`,
React перезапустить це оновлення як звичайне, щоб усі компоненти на екрані показували ту саму версію стору.

### `Subscribing to an external store`

Розділ каже, коли хук потрібен: коли компонент читає дані зі сховища поза React, наприклад зі сторонньої бібліотеки
керування станом або з API браузера, значення якого змінюється й має подію про зміну. Далі стоїть приклад: стор справ
`todosStore` і компонент `TodosApp`, який читає його хуком і має кнопку «Add todo». Наприкінці розділу примітка
радить, коли це можливо, обходитися звичайним станом React, `useState` і `useReducer`, а `useSyncExternalStore` брати
для коду, написаного поза React. Ваш стор цін саме такий: з'єднання WebSocket живе поза React і потрібне кільком
компонентам.

Ми запустили приклад без змін. Обидва файли зі сторінки лежать у теці `docs/todos`, а тест показує компонент, двічі
клацає кнопку і друкує перелік.

Файл `spa/src/lab/f3-d07/docs/todos/todoStore.js`:

```js
// This is an example of a third-party store
// that you might need to integrate with React.

// If your app is fully built with React,
// we recommend using React state instead.

let nextId = 0;
let todos = [{ id: nextId++, text: 'Todo #1' }];
let listeners = [];

export const todosStore = {
  addTodo() {
    todos = [...todos, { id: nextId++, text: 'Todo #' + nextId }]
    emitChange();
  },
  subscribe(listener) {
    listeners = [...listeners, listener];
    return () => {
      listeners = listeners.filter(l => l !== listener);
    };
  },
  getSnapshot() {
    return todos;
  }
};

function emitChange() {
  for (let listener of listeners) {
    listener();
  }
}
```

Файл `spa/src/lab/f3-d07/docs/todos/App.jsx`:

```jsx
import { useSyncExternalStore } from 'react';
import { todosStore } from './todoStore.js';

export default function TodosApp() {
  const todos = useSyncExternalStore(todosStore.subscribe, todosStore.getSnapshot);
  return (
    <>
      <button onClick={() => todosStore.addTodo()}>Add todo</button>
      <hr />
      <ul>
        {todos.map(todo => (
          <li key={todo.id}>{todo.text}</li>
        ))}
      </ul>
    </>
  );
}
```

Файл `spa/src/lab/f3-d07/docs/todos/todos.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d07/docs/todos/todos.test.jsx --reporter=verbose --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
// Приклад зі сторінки useSyncExternalStore, розділ «Subscribing to an external store»: два клацання «Add todo» і
// перелік після кожного. Ще тест дивиться, чи той самий масив повертає getSnapshot, доки нічого не додали.
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'
import TodosApp from './App.jsx'
import { todosStore } from './todoStore.js'

test('TodosApp', () => {
  render(<TodosApp />)
  const items = () => screen.getAllByRole('listitem').map((li) => li.textContent).join(', ')
  console.log(`спочатку: ${items()}`)
  const before = todosStore.getSnapshot()
  console.log(`getSnapshot двічі поспіль — той самий масив: ${Object.is(before, todosStore.getSnapshot())}`)
  for (const click of [1, 2]) {
    fireEvent.click(screen.getByRole('button', { name: 'Add todo' }))
    console.log(`після клацання ${click}: ${items()}`)
  }
  console.log(`після додавання getSnapshot дає новий масив: ${!Object.is(before, todosStore.getSnapshot())}`)
})
```

```text
$ npx vitest run src/lab/f3-d07/docs/todos/todos.test.jsx --reporter=verbose --disable-console-intercept
спочатку: Todo #1
getSnapshot двічі поспіль — той самий масив: true
після клацання 1: Todo #1, Todo #2
після клацання 2: Todo #1, Todo #2, Todo #3
після додавання getSnapshot дає новий масив: true
 ✓ src/lab/f3-d07/docs/todos/todos.test.jsx > TodosApp
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Подивіться, як стор прикладу дотримує договору. `getSnapshot` повертає змінну `todos`, і, поки нічого не додали, це
той самий масив: перевірка дала `true`. `addTodo` не додає справу в старий масив, а будує новий масив `[...todos,
...]` і викликає підписників, тож після клацання `getSnapshot` дає вже інший масив, і React перемальовує перелік. Так
само будує знімки стор лекції.

### `Subscribing to a browser API` і `Extracting the logic to a custom Hook`

Другий приклад читає значення браузера `navigator.onLine`. Функція знімка повертає `navigator.onLine`, а `subscribe`
підписує `callback` на події `online` і `offline` вікна й повертає функцію, яка відписує. Обидві функції оголошено
поза компонентом. Третій розділ виносить цей виклик у власний хук `useOnlineStatus` і показує два компоненти, які ним
користуються. Ваші хуки `usePrice` і `useConnectionStatus` побудовано так само.

Ми запустили і цей приклад. Хук `useOnlineStatus` і компонент `App` взято з розділу `Extracting the logic to a custom
Hook` дослівно. У jsdom мережі немає, а `navigator.onLine` там завжди `true`. Тому тест сам задає значення
`navigator.onLine` функцією `Object.defineProperty` і сам надсилає вікну подію `offline` чи `online`, як це зробив би
браузер.

Файл `spa/src/lab/f3-d07/docs/online/useOnlineStatus.js`:

```js
import { useSyncExternalStore } from 'react';

export function useOnlineStatus() {
  const isOnline = useSyncExternalStore(subscribe, getSnapshot);
  return isOnline;
}

function getSnapshot() {
  return navigator.onLine;
}

function subscribe(callback) {
  window.addEventListener('online', callback);
  window.addEventListener('offline', callback);
  return () => {
    window.removeEventListener('online', callback);
    window.removeEventListener('offline', callback);
  };
}
```

Файл `spa/src/lab/f3-d07/docs/online/App.jsx`:

```jsx
import { useOnlineStatus } from './useOnlineStatus.js';

function StatusBar() {
  const isOnline = useOnlineStatus();
  return <h1>{isOnline ? '✅ Online' : '❌ Disconnected'}</h1>;
}

function SaveButton() {
  const isOnline = useOnlineStatus();

  function handleSaveClick() {
    console.log('✅ Progress saved');
  }

  return (
    <button disabled={!isOnline} onClick={handleSaveClick}>
      {isOnline ? 'Save progress' : 'Reconnecting...'}
    </button>
  );
}

export default function App() {
  return (
    <>
      <SaveButton />
      <StatusBar />
    </>
  );
}
```

Файл `spa/src/lab/f3-d07/docs/online/online.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d07/docs/online/online.test.jsx --reporter=verbose --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
// Приклад зі сторінки useSyncExternalStore, розділ «Extracting the logic to a custom Hook»: два компоненти читають
// navigator.onLine через власний хук useOnlineStatus. У jsdom мережі немає, тому тест сам задає значення
// navigator.onLine і сам надсилає вікну подію offline чи online, як це зробив би браузер.
import { act, fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'
import App from './App.jsx'

let online = true
Object.defineProperty(navigator, 'onLine', { configurable: true, get: () => online })

test('useOnlineStatus', () => {
  render(<App />)
  const shown = () => {
    const button = screen.getByRole('button')
    return `заголовок «${screen.getByRole('heading').textContent}», кнопка «${button.textContent}», disabled ${button.disabled}`
  }
  console.log(`спочатку: ${shown()}`)
  fireEvent.click(screen.getByRole('button'))
  for (const [value, event] of [[false, 'offline'], [true, 'online']]) {
    act(() => {
      online = value
      window.dispatchEvent(new Event(event))
    })
    console.log(`після події ${event}: ${shown()}`)
  }
})
```

```text
$ npx vitest run src/lab/f3-d07/docs/online/online.test.jsx --reporter=verbose --disable-console-intercept
спочатку: заголовок «✅ Online», кнопка «Save progress», disabled false
✅ Progress saved
після події offline: заголовок «❌ Disconnected», кнопка «Reconnecting...», disabled true
після події online: заголовок «✅ Online», кнопка «Save progress», disabled false
 ✓ src/lab/f3-d07/docs/online/online.test.jsx > useOnlineStatus
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Обидва компоненти, і кнопка, і заголовок, змінилися після кожної події: кожен викликав хук, і хук підписав обидва на
ті самі події вікна. Поки мережа «є», клацання кнопки друкує «✅ Progress saved». Після події `offline` кнопка стала
вимкненою з написом «Reconnecting...», а після `online` повернулася.

### Troubleshooting

Розділ `I'm getting an error: "The result of getSnapshot should be cached"` пояснює помилку з пастки дня: функція
знімка повертає новий об'єкт на кожен виклик, React бачить зміну щоразу і входить у нескінченний цикл. Приклад
показує неправильну функцію, яка повертає `{ todos: myStore.todos }`, і правильну, яка повертає `myStore.todos`. Якщо
дані стору змінюються на місці, функція має будувати новий об'єкт лише тоді, коли дані змінилися, і інакше повертати
збережений.

Розділ `My subscribe function gets called after every re-render` показує другу пастку: `subscribe`, оголошена
всередині компонента, на кожен рендер нова, і React підписується заново. Розділ радить винести її за межі компонента
або, якщо підписка залежить від пропса, обгорнути в `useCallback`.

**Незнайомі слова.** *External store* — зовнішній стор, тобто сховище поза React. *Snapshot* — знімок. *Immutable* —
незмінний. *Re-subscribe* — підписатися заново.

**Навіщо це вам.** Ця сторінка — опис договору, якого дотримує ваш стор, і перелік обох пасток дня з рецептами їх
уникнути.

## React: `Reusing Logic with Custom Hooks`

**Де читати:**
[react.dev/learn/reusing-logic-with-custom-hooks](https://react.dev/learn/reusing-logic-with-custom-hooks).

**Що це за текст.** Глава посібника про власні хуки: як винести логіку з компонентів у функцію, ім'я якої починається
з `use`.

**Якщо часу мало,** прочитайте вступ, `Hook names always start with use` і `Custom Hooks let you share stateful logic,
not state itself`.

Вступ каже, що React має вбудовані хуки, а для потреб застосунку, наприклад щоб стежити, чи людина в мережі, або щоб
підключитися до кімнати чату, можна написати власні. Розділ про імена пояснює правило: ім'я хука починається з `use` і
великої літери, щоб і людина, і лінтер бачили, що всередині можуть бути хуки.

Найважливіше для дня речення стоїть у розділі `Custom Hooks let you share stateful logic, not state itself`: власні
хуки ділять між компонентами логіку зі станом, але не сам стан, і кожен виклик хука повністю незалежний від інших
викликів того самого хука. Звідси випливає, чому сьогоднішній день потрібен. Якби хук `usePrice` сам відкривав
з'єднання в ефекті, кожен компонент, що його викликає, мав би своє з'єднання, як у лекції в розділі «Чому з'єднання в
компоненті погано ділиться». Глава радить для спільного стану підняти його вгору. Стор робить те саме інакше: спільне
з'єднання й ціни живуть у модулі поза React, а хук лише читає їх.

**Незнайомі слова.** *Stateful logic* — логіка зі станом, тобто код, що тримає й змінює стан. *Extract* — винести.

**Навіщо це вам.** Ваші хуки `usePrice` і `useConnectionStatus` — власні хуки над стором. Ця глава пояснює, чому стан
тримає стор, а не хук.

## MDN: `Navigator: onLine property`

**Де читати:**
[developer.mozilla.org/en-US/docs/Web/API/Navigator/onLine](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/onLine).

**Що це за текст.** Коротка довідникова сторінка властивості `navigator.onLine`.

Сторінка каже, що властивість дорівнює `true`, коли пристрій у мережі, і `false`, коли ні, а значення змінюється, коли
браузер перевіряє з'єднання, зазвичай коли людина переходить за посиланням або скрипт робить запит. Коли значення
змінилося, на `window` приходить подія `online` або `offline`. Другий абзац — головне: браузери й операційні системи
вирішують, чи пристрій у мережі, по-різному. З'єднання з локальною мережею зазвичай вважають мережею, навіть якщо
доступу до інтернету немає; віртуальні мережеві адаптери, наприклад від програм віртуалізації, бувають «підключені»
завжди; на Windows стан залежить від того, чи досяжний сервер Microsoft, а його можуть закривати брандмауери й VPN.
Тому сторінка називає властивість ненадійною і радить не вимикати можливостей через неї, а лише показувати підказку.

У нашому запуску практики режим `Offline` інструментів розробника дав `navigator.onLine` рівний `false` і «немає
мережі» в індикаторі, а з'єднання з Binance тим часом лишилося живим.

**Навіщо це вам.** Стан `offline` у вашому сторі лише змінює текст індикатора і з'єднання не закриває.

## MDN: `Page Visibility API`

**Де читати:**
[developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API](https://developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API).

**Що це за текст.** Опис інтерфейсу, який каже сторінці, чи вона зараз видима, і подію про зміну цього стану.

**Якщо часу мало,** прочитайте вступ і розділ `Policies in place to aid background page performance`.

Вступ пояснює, навіщо інтерфейс: сторінка може не робити зайвої роботи, поки її не видно. Подія `visibilitychange` на
документі приходить, коли вкладку сховали або показали, а властивості `document.visibilityState` і `document.hidden`
кажуть, що зараз. Розділ про політики браузерів перелічує, що буває з фоновими вкладками незалежно від цього
інтерфейсу: більшість браузерів перестає викликати `requestAnimationFrame`, таймери на зразок `setTimeout`
пригальмовують. Далі стоїть виняток, важливий для вас: вкладки з живими з'єднаннями WebSocket і WebRTC не гальмують,
щоб ці з'єднання не обривалися через затримки.

**Навіщо це вам.** Стор у фоновій вкладці далі отримує ціни. А от таймер перепідключення у фоновій вкладці без живого
з'єднання може спрацювати пізніше, ніж задано. У завданні дня цього немає, але знати варто.

## Блог AWS: «Exponential Backoff And Jitter»

**Де читати:** блог AWS Architecture, стаття «Exponential Backoff And Jitter». Її немає в документації, яку тримають
сервери курсу, тому відкривайте на сайті блогу.

**Що з неї взято сьогодні.** Звідти взято «повний джитер» (full jitter): пауза перед спробою — випадкове число від
нуля до межі `min(стеля, база × 2^спроба)`. Лекція в розділах «Експоненційна затримка, стеля і джитер» і «Навіщо
випадковість: тисяча клієнтів» показала, що дає ця формула. Інших тверджень статті розбір не переказує, бо не звіряв
їх із текстом.

## partysocket: `packages/partysocket/src/ws.ts`

**Де читати:** сервер `partysocket-docs`, документ `partykit: packages/partysocket/src/ws.ts`, або той самий файл у
сховищі коду partykit на GitHub.

**Що це за текст.** Код класу `ReconnectingWebSocket` бібліотеки partysocket: обгортки над `WebSocket`, яка сама
перепідключається. Це не документація, а код, тому читайте лише названі місця.

**Якщо часу мало,** прочитайте `const DEFAULT` і `ReconnectingWebSocket._getNextDelay()`.

Тип `Options` перелічує налаштування, серед них `minReconnectionDelay`, `maxReconnectionDelay`,
`reconnectionDelayGrowFactor`, `minUptime`, `connectionTimeout` і `maxRetries`. Константа `DEFAULT` дає їхні значення
у версії 1.3.0: найменша пауза 3000 мс, найбільша 10 000 мс, множник 1,3, `minUptime` 5000 мс, тобто скільки
з'єднання має прожити, щоб вважатися стабільним, і `connectionTimeout` 4000 мс. README бібліотеки й документація
PartyKit називають інше значення найменшої паузи, `1000 + Math.random() * 4000`: вірте коду тієї версії, яку
встановлюєте.

Метод `_getNextDelay` рахує паузу так: якщо лічильник спроб більший за нуль, пауза дорівнює найменшій паузі,
помноженій на множник у степені «лічильник мінус один», і обрізається найбільшою. Випадковості в ньому немає. Метод
`_connect` збільшує лічильник перед кожною спробою, а лічильник на початку дорівнює −1, тож перше з'єднання йде без
паузи, а перша повторна спроба чекає 3000 мс. Метод `_acceptOpen`, який спрацьовує через `minUptime` після відкриття,
скидає лічильник до нуля. Скрипт лекції `delays.ts` у стовпчику «partysocket» рахує саме за цим правилом.

**Навіщо це вам.** Порівняйте з вашим `nextDelay`. У partysocket пауза росте повільніше і має меншу стелю, зате без
джитера всі клієнти повертаються разом. Скидання лічильника після стабільного з'єднання в partysocket таке саме, як у
вашому сторі.

## Kraken: `Reconnection and resilience`

**Де читати:** сайт документації Kraken, [docs.kraken.com](https://docs.kraken.com), посібник `Reconnection and
resilience` у розділі про WebSocket.

**Що це за текст.** Короткий посібник біржі про те, як переживати обриви.

Розділ `Reconnection with backoff` радить експоненційну затримку з джитером, щоб уникнути штормів повторних з'єднань,
і дає приклад на Python: пауза починається з 1 с, подвоюється до 60 с, до неї додається випадкова надбавка до 10 %
паузи, а після успішного з'єднання пауза знову 1 с. Сторінка Kraken `Spot WebSocket Introduction` уточнює: після
звичайного обриву можна кілька разів перепідключитися одразу, а після технічних робіт біржі не частіше, ніж раз на 5
секунд. Розділ `Re-subscribing after reconnect` нагадує, що після
перепідключення до Kraken треба знову надіслати всі повідомлення підписки: біржа не відновлює їх сама. Приклад
тримає перелік підписок і надсилає його після кожного з'єднання.

**Навіщо це вам.** У Binance пари стоять в адресі, тож нове з'єднання підписане одразу. Для Kraken стор після кожного
`open` має знову надіслати підписку з усіма парами. Готовий стор для Kraken стоїть у практиці частин 1 і 3, а дослід
лекції `kraken-resubscribe.mjs` показує, що з'єднання без підписки мовчить.

## Запитання для перевірки

**1. Що за договором `useSyncExternalStore` має робити функція `subscribe`?**

<details><summary>Відповідь</summary>

Отримати функцію `callback`, підписати її на стор, викликати її, коли стор змінився, і повернути функцію, яка прибирає
підписку.

</details>

**2. У прикладі `todosStore` функція `addTodo` будує новий масив замість того, щоб додати справу в старий. Що
зламалося б, якби вона викликала `todos.push(...)`?**

<details><summary>Відповідь</summary>

`getSnapshot` повертала б той самий масив, `Object.is` давав би `true`, і React не перемалював би перелік, хоча справа
додалася. Знімок має бути незмінним: змінилися дані — новий об'єкт.

</details>

**3. Чому хук `usePrice`, який сам відкриває з'єднання в ефекті, не розв'язує задачі дня?**

<details><summary>Відповідь</summary>

Глава `Reusing Logic with Custom Hooks` каже, що власні хуки ділять логіку, а не стан: кожен виклик хука незалежний.
Кожен компонент мав би своє з'єднання і свою ціну. Спільний стан тримає стор.

</details>

**4. Чому MDN радить не вимикати можливостей за значенням `navigator.onLine`?**

<details><summary>Відповідь</summary>

Значення ненадійне: браузери й системи визначають мережу по-різному, локальна мережа без інтернету вважається мережею,
а на Windows стан залежить від досяжності сервера Microsoft. Значення годиться лише для підказки.

</details>

**5. Скільки чекає partysocket 1.3.0 перед першою і другою повторною спробою і чи є там випадковість?**

<details><summary>Відповідь</summary>

3000 мс і 3900 мс, тобто 3000 × 1,3. Випадковості немає, а стеля — 10 000 мс.

</details>

**6. Що треба зробити після перепідключення до Kraken, чого не треба для Binance?**

<details><summary>Відповідь</summary>

Знову надіслати всі повідомлення підписки: Kraken не відновлює їх сам. У Binance пари стоять в адресі з'єднання.

</details>
