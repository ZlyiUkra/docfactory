# Розбір читання. Фаза 1, день 19. Залежності ефекту й власні хуки

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де в чужих текстах що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Читайте в такому порядку: спершу лекцію, потім `Removing Effect Dependencies`, потім
`Reusing Logic with Custom Hooks`. README плагіна лінту дуже короткий, а потрібен він, щоб зрозуміти, як правило
ставиться до власних хуків. Сторінки MDN про мережу є довідкою до вашого хука. Специфікацій у сьогоднішньому читанні
немає.

Приклади в документації React написані на JavaScript у файлах `.js`, а ваш проєкт написано на TypeScript у файлах
`.tsx`. Глави показують вікна з кодом, які запускаються просто на сторінці, і ми їх не запускали. Приклади цього
розбору запущено на React 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node. Глава про власні хуки на
першому ж прикладі показує хук `useOnlineStatus`, тобто готовий розв'язок частини вашої практики. Її код відкривайте
після власної спроби.

## `Removing Effect Dependencies`

**Де читати:** [react.dev/learn/removing-effect-dependencies](https://react.dev/learn/removing-effect-dependencies).

**Що це за текст.** Це глава-довідник способів прибрати залежність. Вона будує весь текст навколо запитань до вашого
ефекту й наприкінці дає чотири вправи.

**Якщо часу мало,** прочитайте `To change the dependencies, change the code`,
`Why is suppressing the dependency linter so dangerous?` і `Does some reactive value change unintentionally?`.
Останній розділ прямо стосується першого кроку вашої практики.

### `Dependencies should match the code`

Коли ви пишете ефект, лінт сам підкаже список. Розділ каже, що ви не обираєте список, а отримуєте його з коду.

**`To remove a dependency, prove that it's not a dependency`.** Слово **prove** тут означає довести лінту кодом, що
значення не може змінитися під час рендеру. Наприклад, значення, винесене поза компонент, більше не реактивне, і
список стає порожнім законно.

**`To change the dependencies, change the code`.** Цей підрозділ описує коло дій: змінити код, узгодити список, а якщо
список не подобається, знову змінити код. Глава порівнює це з розв'язанням рівняння: ви знаєте бажаний результат і
шукаєте код, який йому відповідає.

**Застереження `Pitfall`.** Тут стоїть коментар `eslint-ignore-next-line`, і так само він написаний у главі
попереднього дня. Це неправильна назва директиви. Ми перевірили запуском: такий коментар нічого не вимикає, і лінт
далі дає попередження, а вимикає його лише `eslint-disable-next-line`. Ось файл для цієї перевірки в теці дослідів
лекції:

Файл `spa/src/lab/f1-d19/lint/Ignored.tsx`:

```tsx
// Коментар нижче має неправильну назву директиви: eslint-ignore замість eslint-disable.
import { useEffect } from 'react'
import { createTracking, SERVER } from '../tracking'

export function Ignored({ orderId }: { orderId: string }) {
  useEffect(() => {
    const tracking = createTracking({ server: SERVER, orderId })
    tracking.open()
    return () => tracking.close()
    // eslint-ignore-next-line react-hooks/exhaustive-deps
  }, [])

  return null
}
```

Команда `npx eslint src/lab/f1-d19/lint/Ignored.tsx`, запущена з теки `spa`, друкує під шляхом до файлу таке попередження:

```text
  11:6  warning  React Hook useEffect has a missing dependency: 'orderId'. Either include it or remove the dependency array  react-hooks/exhaustive-deps
```

**`Why is suppressing the dependency linter so dangerous?`.** Цей згорнутий блок показує лічильник, застряглий на
значенні 1, і пояснює: React назавжди використовує функцію першого рендеру. Ось цей приклад у файлі тесту. Він лежить
у файлі `.test.jsx`, тобто на JavaScript, як на сторінці, а тест перемотує штучний час замість справжнього очікування:

Файл `spa/src/lab/f1-d19/docs-timer.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d19/docs-timer.test.jsx --disable-console-intercept`:

```jsx
// @vitest-environment jsdom
import { useState, useEffect } from 'react';
import { act, fireEvent, render, screen } from '@testing-library/react'
import { test, vi } from 'vitest'

// Код узято зі сторінки Removing Effect Dependencies, згорнутий блок Why is suppressing the dependency linter so
// dangerous?. Прибрано лише export default.
function Timer() {
  const [count, setCount] = useState(0);
  const [increment, setIncrement] = useState(1);

  function onTick() {
	setCount(count + increment);
  }

  useEffect(() => {
    const id = setInterval(onTick, 1000);
    return () => clearInterval(id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <>
      <h1>
        Counter: {count}
        <button onClick={() => setCount(0)}>Reset</button>
      </h1>
      <hr />
      <p>
        Every second, increment by:
        <button disabled={increment === 0} onClick={() => {
          setIncrement(i => i - 1);
        }}>–</button>
        <b>{increment}</b>
        <button onClick={() => {
          setIncrement(i => i + 1);
        }}>+</button>
      </p>
    </>
  );
}

test('лічильник із вимкненим лінтом', () => {
  vi.useFakeTimers() // штучний час: таймери рухаються лише тоді, коли тест їх перемотує
  render(<Timer />)
  // Заголовок містить і напис кнопки Reset, тому його прибираємо з тексту.
  const counter = () => screen.getByRole('heading').textContent.replace('Reset', '').trim()
  act(() => { vi.advanceTimersByTime(3000) })
  console.log('через 3 секунди:', counter())
  fireEvent.click(screen.getByRole('button', { name: '+' }))
  act(() => { vi.advanceTimersByTime(3000) })
  console.log('крок 2, ще через 3 секунди:', counter(), '| крок на екрані:', screen.getByRole('paragraph').querySelector('b').textContent)
  vi.useRealTimers()
})
```

```text
через 3 секунди: Counter: 1
крок 2, ще через 3 секунди: Counter: 1 | крок на екрані: 2
```

Лічильник показав 1 і після зміни кроку на 2, бо інтервал щоразу викликає функцію `onTick` першого рендеру. Лекція показала такий самий запуск
таблицею кроків. Глава радить ставитися до цього попередження так, як до помилки компіляції.

### `Removing unnecessary dependencies`

Це основна частина глави, поділена за запитаннями.

**`Should this code move to an event handler?`.** Форма надсилає запит в ефекті, який реагує на стан `submitted`, а
потім з'являється тема оформлення, і зміна теми показує те саме сповіщення ще раз. Висновок: реакцію на певну дію
користувача пише обробник. Наш запуск із трьома надсиланнями показав те саме.

**`Is your Effect doing several unrelated things?`.** Міста й райони завантажуються в одному ефекті, тому вибір міста
знову завантажує список міст. Розділ ділить їх на два ефекти. Кінцевий код довший, але глава каже, що це правильно, а
повторення прибирає власний хук.

**`Are you reading some state to calculate the next state?`.** Кожне нове повідомлення перепідключає чат, бо ефект
читає `messages`. Рішення: функція-оновлювач `setMessages(msgs => [...msgs, receivedMessage])`. Це той самий запис, що
стоїть на вашій картці дня. React кладе оновлювач у чергу й передає попереднє значення під час наступного рендеру,
тому ефект стан не читає. Цей механізм пояснила лекція «Рендер, коміт і знімок стану».

**`Do you want to read a value without "reacting" to its changes?`.** Звук нових повідомлень залежить від `isMuted`,
але зміна цього значення не має перепідключати чат. Рішення: подія ефекту. Два підрозділи дають окремі випадки.

- `Wrapping an event handler from the props` стосується функції-обробника від батька, яка щоразу нова. Її викликають
  через подію ефекту.
- `Separating reactive and non-reactive code` стосується запису відвідування, де реагують на кімнату, а кількість
  сповіщень лише читають.

**`Does some reactive value change unintentionally?`.** Це розділ для першого кроку вашої практики. Вираз **change
unintentionally** означає, що значення змінилося випадково, а не тому, що щось справді сталося. Кожен рендер створює
новий об'єкт `options`, а `Object.is` вважає його іншим. Проблема стосується лише об'єктів і функцій, бо рядки й числа
порівнюються за значенням. Чотири підрозділи дають способи виправлення:

| Підрозділ | Коли | Що робити |
|-----------|------|-----------|
| `Move static objects and functions outside your component` | об'єкт не залежить від пропсів і стану | винести поза компонент |
| `Move dynamic objects and functions inside your Effect` | об'єкт залежить від пропса | створити в ефекті |
| `Read primitive values from objects` | об'єкт прийшов пропсом | дістати поля до ефекту, у списку лише поля |
| `Calculate primitive values from functions` | функція прийшла пропсом і вона чиста | викликати до ефекту, у списку результат |

Останній спосіб працює лише для чистих функцій, бо їх безпечно викликати під час рендеру. Слово **primitive** означає
прості значення: рядок, число, логічне значення. Лекція показала другий і третій способи запуском.

### `Challenges`

- `Fix a resetting interval` показує інтервал, який перезапускається при кожному спрацюванні. Він стосується
  оновлювача.
- `Fix a retriggering animation` стосується анімації, яку не має перезапускати зміна тривалості. Вона стосується події
  ефекту.
- `Fix a reconnecting chat` показує об'єкт у пропсі. Розв'язок радить передавати прості пропси замість об'єкта.
- `Fix a reconnecting chat, again` поєднує все разом: функцію-обробник і функцію, яка створює підключення.

## `Reusing Logic with Custom Hooks`

**Де читати:**
[react.dev/learn/reusing-logic-with-custom-hooks](https://react.dev/learn/reusing-logic-with-custom-hooks).

**Що це за текст.** Це глава про те, як і навіщо писати власні хуки. Наприкінці є п'ять вправ.

**Якщо часу мало,** прочитайте `Custom Hooks let you share stateful logic, not state itself`,
`Passing event handlers to custom Hooks` і `Keep your custom Hooks focused on concrete high-level use cases`.

### `Custom Hooks: Sharing logic between components`

Глава бере компоненти `StatusBar` і `SaveButton`, яким потрібен стан мережі, і показує дублювання. Це ваш хук із
практики, тому після спроби зверніть увагу на дві речі в коді сторінки: на чому хук підписується й що він повертає.

**`Extracting your own custom Hook from a component`.** Компоненти тепер кажуть, що вони хочуть, а не як це зробити.
Хук ховає подробиці браузерного API.

**`Hook names always start with use`.** Назва компонента починається з великої літери, а назва хука починається з
`use` і великої літери. Завдяки цьому можна подивитися на компонент і знати, де може бути стан. Наш лінт дав помилку
на назви `getWindowWidth` і `usewidth`.

**`Should all functions called during rendering start with the use prefix?`.** Цей згорнутий блок каже: якщо функція
не викликає хуків, префікс не потрібен. Є виняток: функція, яка згодом викликатиме хуки, наприклад заглушка `useAuth`.
Лінт це не перевіряє: `useSorted` без хуків помилки не дала.

**`Custom Hooks let you share stateful logic, not state itself`.** Це головний розділ. Хук без спільного стану
поводиться так само, як код, написаний прямо в компоненті. Два компоненти показують те саме значення лише тому, що
синхронізуються з однією мережею. Вираз **stateful logic** означає логіку, яка має стан. Приклад `useFormInput`
показує це наочніше: один хук викликано двічі, і він дав два незалежні поля. Той самий висновок стоїть у вашій
перевірці дня.

### `Passing reactive values between Hooks`

Код хука виконується під час кожного рендеру, тому хук має бути чистим і завжди отримує найновіші пропси й стан. Глава
показує хук `useChatRoom`, який отримує `roomId` і `serverUrl`, і зауважує, що результат `useState` стає входом іншого
хука. Наш журнал `тіло компонента, тіло хука` показав те саме.

**`Passing event handlers to custom Hooks`.** Хук отримує функцію `onReceiveMessage`, і запис її в список
перепідключає чат на кожному рендері. Рішення: `useEffectEvent(onReceiveMessage)` всередині хука. Лекція показала
такий запис на `useTracking`, і він дав одне підключення за три рендери.

### `When to use custom Hooks`

Не кожне повторення варто виносити. Хук навколо одного `useState` зазвичай зайвий. Натомість кожен ефект варто
розглянути як кандидата, бо він є виходом за межі React. Приклад `useData` прибирає повторення двох запитів і показує,
що з часом більшість ефектів застосунку опиняться в хуках.

**`Keep your custom Hooks focused on concrete high-level use cases`.** Назва має пояснювати, що хук робить, навіть
людині, яка рідко пише код. Глава застерігає від хуків життєвого циклу: `useMount`, `useEffectOnce`,
`useUpdateEffect`. Причина проста: лінт перевіряє лише прямі виклики `useEffect`, тому помилка компонента стає
непомітною. Наш запуск це підтвердив: файл `mountcaller.tsx`, який читає пропс усередині `useMount`, не дав жодного
попередження.

**`Custom Hooks help you migrate to better patterns`.** Глава каже, що хук стану мережі з початкового прикладу можна
покращити, бо він вважає мережу доступною з самого початку. Вона показує версію на `useSyncExternalStore`, який читає
`navigator.onLine`. Компоненти при цьому не змінюються. Цей хук план розбирає у фазі 3, у дні «Стор поза React і
перепідключення», а зараз досить знати, що початкове значення стану треба обрати усвідомлено.

**`Will React provide any built-in solution for data fetching?`.** Цей згорнутий блок розповідає про функцію `use` для
обіцянок. Для сьогоднішнього дня його можна пропустити.

**`There is more than one way to do it`.** Розділ показує анімацію появи на хуку, на двох хуках, на окремому класі й
на чистому CSS. Висновок такий: межі в коді проводите ви, а інколи хук узагалі не потрібен.

### `Challenges`

- `Extract a useCounter Hook` просить винести лічильник у хук.
- `Make the counter delay configurable` просить передати затримку аргументом і записати її в список.
- `Extract useInterval out of useCounter` просить виділити таймер в окремий хук.
- `Fix a resetting interval` показує функцію в списку хука і виправляє її подією ефекту.
- `Implement a staggering movement` просить хук `useDelayedValue`, який повертає значення із затримкою.

Остання вправа схожа на ваш хук `useDebouncedValue`, але вони різні. Розв'язок сторінки прямо каже, що прибирання там
не потрібне, бо мають спрацювати всі таймери. Наш запуск показав різницю: без прибирання екран отримав `к`, `ки`,
`киї` по черзі, а потрібна для пошуку поведінка дала лише `киї`.

## README `eslint-plugin-react-hooks`

**Де читати:** [README пакета на
GitHub](https://github.com/facebook/react/blob/main/packages/eslint-plugin-react-hooks/README.md). У примірнику
`eslint` цей README теж є.

**Що це за текст.** Це короткий README плагіна лінту: встановлення, набори правил і одне додаткове налаштування.
Читайте лише розділ `Advanced Configuration`.

### `Advanced Configuration`

Правило `exhaustive-deps` можна налаштувати параметром `additionalHooks`. Це регулярний вираз, тобто шаблон для
рядків, який описує назви власних хуків зі списком залежностей. Назви хуків записують через риску:
`(useMyCustomHook|useMyOtherCustomHook)`.

Головне речення README каже, що цей параметр варто вживати дуже рідко, якщо взагалі варто. Більшість власних хуків не
мають приймати список залежностей, а мають давати конкретніший спосіб виклику. Наш запуск із
`additionalHooks: '(useDelayedEffect)'` показав попередження `missing dependency: 'orderId'` у компоненті, яке без
налаштування не з'являлося. Без налаштування лінт ще й пише про сам хук:
`React Hook useEffect was passed a dependency list that is not an array literal`, тобто він не може перевірити список,
переданий змінною.

### Сторінка правила `exhaustive-deps`

**Де читати:**
[react.dev/reference/eslint-plugin-react-hooks/lints/exhaustive-deps](https://react.dev/reference/eslint-plugin-react-hooks/lints/exhaustive-deps).

Цю сторінку README сам не називає, проте саме вона докладно описує правило, тому читайте її разом. Розділ
`Rule Details` називає застарілі замикання причиною правила, а `Common Violations` дає приклади. Розділ
`Troubleshooting` розглядає функцію, через яку виникає цикл, і радить або викликати її в обробнику, або перенести
логіку в ефект.

Варіант із запобіжником `sent.current` на цій сторінці є запасним способом запустити дію один раз. Спершу зверніться
до запитань глави `Removing Effect Dependencies`.

Розділ `Options` додає другий запис того самого налаштування: `settings['react-hooks'].additionalEffectHooks`,
доступний із версії плагіна 6.1.1. Параметр правила має перевагу, якщо задано обидва. Ми перевірили обидва записи
окремо на версії 7.1.1, і кожен дав те саме попередження. Набір `recommended` вмикає це правило як попередження, а не
як помилку, тому команда `eslint` завершується кодом 0, про що докладніше сказано в лекції.

## Сторінки MDN про мережу

Це довідкові сторінки для вашого хука про мережу. Браузерної поведінки ми не запускали: jsdom лише імітує браузер,
тому опис нижче спирається на MDN.

### `Navigator: onLine property`

**Де читати:**
[developer.mozilla.org/en-US/docs/Web/API/Navigator/onLine](https://developer.mozilla.org/en-US/docs/Web/API/Navigator/onLine).

Властивість повертає `true`, якщо пристрій має мережу, і `false`, якщо ні. Значення змінюється після того, як браузер
перевірив підключення, а при зміні на `window` спрацьовує подія `online` чи `offline`. Сторінка пояснює, що браузери й
системи визначають це по-різному, що підключення до локальної мережі без інтернету зазвичай рахується як онлайн, і
тому значення ненадійне. Вона радить не вимикати можливості за цим значенням, а лише показувати підказку.

У jsdom значення завжди `true`, і подія, надіслана вручну, його не змінює. Наш запуск показав саме це, тому в тесті
перевіряйте реакцію на подію.

### `Window: online event` і `Window: offline event`

**Де читати:** [online](https://developer.mozilla.org/en-US/docs/Web/API/Window/online_event) і
[offline](https://developer.mozilla.org/en-US/docs/Web/API/Window/offline_event).

Дві короткі сторінки кажуть, коли спрацьовують події: браузер отримав доступ до мережі й `navigator.onLine` став
`true`, або втратив його й значення стало `false`. Застереження на сторінці `online` каже, що цією подією не можна
перевіряти доступність конкретного сайту, бо його може закривати брандмауер. На обидві події підписуються через
`addEventListener` на `window`.

## Запитання для перевірки

**1. Глава просить «довести», що значення не є залежністю. Що це означає на практиці?**

<details><summary>Відповідь</summary>

Це означає змінити код так, щоб значення не могло змінитися під час рендеру: винести його поза компонент, перенести в
ефект чи перестати його читати. Тоді лінт сам не вимагатиме цього значення в списку.

</details>

**2. Який спосіб із `Does some reactive value change unintentionally?` підходить для об'єкта, який залежить від
пропса, а який для об'єкта, який прийшов пропсом?**

<details><summary>Відповідь</summary>

Об'єкт, який залежить від пропса, створюють усередині ефекту. Для об'єкта, який прийшов пропсом, дістають прості поля
до ефекту й пишуть у список їх, а об'єкт для виклику створюють уже в ефекті.

</details>

**3. Чому `Calculate primitive values from functions` не підходить для обробника події?**

<details><summary>Відповідь</summary>

Цей спосіб викликає функцію під час рендеру, що безпечно лише для чистих функцій. Обробник є дією, тому його
загортають у подію ефекту.

</details>

**4. Як глава пояснює, що два компоненти з одним хуком показують те саме значення?**

<details><summary>Відповідь</summary>

Вони мають незалежний стан і незалежні ефекти, а значення збігаються, бо обидва синхронізуються з одним зовнішнім
джерелом. Приклад `useFormInput` показує незалежність наочно: два виклики дали два поля.

</details>

**5. Чому розв'язок вправи `Implement a staggering movement` не підходить для `useDebouncedValue`?**

<details><summary>Відповідь</summary>

Там мають спрацювати всі таймери, тому прибирання немає. Для відкладеного значення потрібен лише таймер останньої
зміни.

</details>

**6. Що радить README про `additionalHooks`?**

<details><summary>Відповідь</summary>

Вживати дуже рідко, якщо взагалі вживати. Більшість власних хуків не мають приймати список залежностей.

</details>

**7. Чому значення `navigator.onLine` не варто використовувати, щоб вимикати можливості?**

<details><summary>Відповідь</summary>

MDN каже, що воно ненадійне: браузери визначають його по-різному, а локальна мережа без інтернету зазвичай рахується
як онлайн. Значення годиться лише для підказки користувачеві.

</details>
