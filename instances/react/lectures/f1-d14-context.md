# Лекція. Фаза 1, день 14. Контекст

Ця лекція пояснює, як компонент отримує значення від далекого батька, коли проміжні компоненти нічого про це значення
не знають. Вона також показує, скільки це коштує: які компоненти React викликає знову, коли значення змінюється, і
чому через один великий контекст «для всього» React робить зайву роботу. Скільки займає кожна частина, сказано в
розділі «Як читати цю лекцію».

Приклади запущено на React 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node. Вивід під прикладами
справжній. Типи перевірено компілятором `tsc` версії 6.0, а лінт перевірено ESLint із набором правил `react-hooks` і
правилом `react-refresh`, які стоять у вашому проєкті `spa`. Розширення React Developer Tools працює лише в браузері,
тому ми його не запускали. У розділі про підсвічування сказано, звідки взято кожне твердження про це розширення.

Застереження про версію компілятора: у перших лекціях про TypeScript команда `tsc` мала версію 7, а в проєкті `spa`
вона має версію 6.0. Це вимушене обмеження через ESLint. ESLint читає файли TypeScript через пакет
`typescript-eslint`, а цей пакет у версії 8.72 працює лише з TypeScript, нижчим за 6.1. Тому версію TypeScript у `spa`
закріплено на 6.0. Коли `typescript-eslint` запрацює з TypeScript 7, обмеження можна буде зняти.

Приклади цієї лекції можна запустити самому. Кожен приклад є окремим файлом у теці `spa/src/lab/f1-d14/`. Файл, ім'я
якого закінчується на `.test.tsx`, Vitest запускає як тест, а над ним стоїть команда, яка запускає його з теки `spa`.
Прапорець `--disable-console-intercept` у кінці команди просить Vitest друкувати кожен `console.log` одразу, без
службового заголовка над ним. У блоках виводу стоять лише рядки, які надрукував сам код, а підсумок Vitest ми не
показуємо. Кілька файлів теки не є тестами: у них лежать тип і функція форматування, об'єкти контексту, лічильник
викликів і компоненти, які беруть кілька дослідів рядком `import`. Приклади частин 2 і 3 беруть і файли з попередніх
частин, наприклад `format.ts` і `count.ts`. Тому теку `spa/src/lab/f1-d14/` не видаляйте до частини 3, а практиці вона не
заважає. У частині 3 один файл, `unit-all.tsx`, навмисно порушує правило лінту, і лінтер знайде його, коли перевірятиме
весь проєкт. Тому теку видаліть тоді, коли закінчите з лекцією й розбором читання частини 3. Практика дня лежить в іншій
теці, `spa/src/lessons/f1-d14/`, і від цього не постраждає.

Практика дня просить зробити тему оформлення. Щоб не показувати готового розв'язку, лекція бере інший об'єкт: прогноз
погоди, у якому користувач вибирає одиницю температури.

**Після лекції ви зможете пояснити:**

- яку проблему розв'язує контекст і чому це не привід відмовитися від пропсів;
- як React знаходить значення для `useContext` і коли спрацьовує значення за замовчуванням;
- чому контекст сам нічого не зберігає і звідки в ньому беруться зміни;
- які дві причини змушують React викликати компонент після перемикання значення;
- чому той самий контекст викликає різну кількість рендерів залежно від того, де стоїть стан;
- чому новий об'єкт у `value` і один великий контекст дають зайві рендери;
- навіщо стан і `dispatch` кладуть у два окремі контексти;
- що саме показує підсвічування в React Developer Tools і чому прямокутник не доводить, що компонент викликано.

## Як читати цю лекцію

Лекція довга, тому її поділено на три частини. Кожна частина розрахована на один підхід. Між частинами можна
зупинитися на годину чи на день: кожна наступна починає з кількох речень про те, що з попередніх для неї потрібне.
Перші дві частини закінчуються розділом «Що винести з частини» з кількома твердженнями, які варто забрати з собою, і
короткою зупинкою із запитаннями лише за цією частиною. Третя частина закінчується запитаннями за всю лекцію.

Час у таблиці пораховано за обсягом тексту, по тисячі символів за хвилину, з округленням до п'яти хвилин угору. У час
першої частини входить вступ лекції і цей розділ, у час третьої розділи від «Перевірте себе» до кінця. Запуск коду з
лекції іде понад цей час.

| Частина | Назва | Про що вона | Час | Що ви вмієте після неї |
|---|---|---|---|---|
| 1 | Як працює контекст | прокидання пропсів у прогнозі погоди; три кроки контексту; як React знаходить найближчий провайдер; коли спрацьовує значення за замовчуванням; читати контекст і давати його далі; контекст доставляє, а стан зберігає | 25 хвилин | створити контекст, дати значення провайдером і прочитати його глибоко в дереві |
| 2 | Хто перемальовується | дві причини повторного виклику компонента; стан у самому застосунку проти стану в обгортці з `children`; `memo` і контекст; новий об'єкт у `value`; один контекст «для всього»; що показує підсвічування в React Developer Tools | 25 хвилин | передбачити, які компоненти React викличе після зміни значення контексту, і прибрати зайві виклики |
| 3 | Редюсер, контекст і пропси | редюсер і контекст разом зі станом і `dispatch` в окремих контекстах; спершу пропси; контекст і рецепт; типові хибні уявлення; запитання за всю лекцію | 25 хвилин | винести стан і `dispatch` у два контексти і вирішити, коли контекст не потрібен |

**Разом на всю лекцію:** 75 хвилин.

## Частина 1 з 3. Як працює контекст

Ця частина починає з прогнозу погоди, у якому одиницю температури передають крізь компоненти, яким вона не потрібна.
Ви побачите три кроки контексту, дізнаєтеся, як React знаходить значення для `useContext`, і зрозумієте, чому сам
контекст нічого не зберігає.

## Прогноз, у якому всі передають одиницю далі

Ви робите сторінку прогнозу погоди. Користувач вибирає градуси Цельсія або Фаренгейта. Вибрану одиницю зберігає
компонент нагорі дерева, а температуру показує компонент `Temperature` на самому дні. Між ними лежать компоненти, яким
одиниця не потрібна, але вони мусять її прийняти й передати:

Уривок, окремо не запускається:

```tsx
function Temperature({ celsius, unit }: { celsius: number; unit: Unit }) {
  return <b>{formatTemperature(celsius, unit)}</b>
}
function DayCard({ day, celsius, unit }: { day: string; celsius: number; unit: Unit }) {
  return <li>{day}: <Temperature celsius={celsius} unit={unit} /></li>
}
function Forecast({ unit }: { unit: Unit }) {
  return <ul><DayCard day="Пн" celsius={20} unit={unit} /><DayCard day="Вт" celsius={10} unit={unit} /></ul>
}
```

Тут `Unit` є типом `'C' | 'F'`, а `formatTemperature` є звичайною функцією, яка перетворює число на рядок. Обидва
лежать в окремому файлі, бо їх беруть майже всі досліди лекції:

Файл `spa/src/lab/f1-d14/format.ts`:

```ts
export type Unit = 'C' | 'F'

export function formatTemperature(celsius: number, unit: Unit): string {
  return unit === 'C' ? `${celsius}°C` : `${Math.round((celsius * 9) / 5 + 32)}°F`
}
```

Компонент `Forecast` читає `unit` лише для того, щоб передати його в `DayCard`. Компонент `DayCard` робить те саме. Такий запис
працює, і він навіть має перевагу: з коду видно, хто які дані отримує. Незручність з'являється тоді, коли таких рівнів
стає багато або коли одне значення потрібне багатьом компонентам у різних гілках. Документація називає цю ситуацію
**prop drilling**, українською «прокидання пропсів»: значення проходить крізь компоненти, які ним не користуються.

Лекція «Пропси й умовний рендер» пояснила, що пропс завжди передається від батька до прямої дитини. Отже, пропсами
неможливо сказати «дай це значення комусь унизу, хто б це не був». Для цього потрібен інший механізм.

## Три кроки контексту

**Контекст** дозволяє компоненту зробити значення доступним усім компонентам усередині себе, хоч би як глибоко вони
лежали. Тема «TypeScript у React» уже коротко показала контекст із боку типів, а сьогодні ви розберете, як він працює.
Робота складається з трьох кроків: створити контекст, прочитати його там, де значення потрібне, і дати значення там,
де воно відоме.

Частина файла `spa/src/lab/f1-d14/forecast-context.test.tsx`, окремо не запускається:

```tsx
const UnitContext = createContext<Unit>('C')

function Temperature({ celsius }: { celsius: number }) {
  const unit = useContext(UnitContext)
  return <b>{formatTemperature(celsius, unit)}</b>
}

function DayCard({ day, celsius }: { day: string; celsius: number }) {
  return <li>{day}: <Temperature celsius={celsius} /></li>
}

function Forecast() {
  return <ul><DayCard day="Пн" celsius={20} /><DayCard day="Вт" celsius={10} /></ul>
}
```

Ось увесь файл досліду. Тип `Unit` і функцію `formatTemperature` він бере з файла `format.ts`, а під компонентами
стоїть тест. Тест показує дерево компонентів і друкує весь текст, який це дерево поставило в документ:

Файл `spa/src/lab/f1-d14/forecast-context.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/forecast-context.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Цей коментар просить Vitest створити імітацію браузера, бо без документа компонент нікуди показати.
import { createContext, useContext } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'
import { formatTemperature, type Unit } from './format.ts'

const UnitContext = createContext<Unit>('C')

function Temperature({ celsius }: { celsius: number }) {
  const unit = useContext(UnitContext)
  return <b>{formatTemperature(celsius, unit)}</b>
}

function DayCard({ day, celsius }: { day: string; celsius: number }) {
  return <li>{day}: <Temperature celsius={celsius} /></li>
}

function Forecast() {
  return <ul><DayCard day="Пн" celsius={20} /><DayCard day="Вт" celsius={10} /></ul>
}

test('прогноз у Фаренгейтах', () => {
  const { container } = render(
    <UnitContext value="F">
      <Forecast />
    </UnitContext>,
  )
  console.log(container.textContent) // container є елементом документа, у який render поставив дерево
})
```

Ось що надрукував цей тест:

```text
Пн: 68°FВт: 50°F
```

Два дні надруковано разом, бо тест читає весь текст контейнера, а елементи `li` не додають проміжків. Перетворення на
Фаренгейти спрацювало на обох.

Прочитаємо це рядок за рядком.

- `createContext<Unit>('C')` створює об'єкт контексту. Аргумент `'C'` є **значенням за замовчуванням**, про яке
  йдеться нижче. Контекст створюють поза компонентами, зазвичай в окремому файлі, щоб той, хто дає значення, і той,
  хто його читає, імпортували один і той самий об'єкт.
- `useContext(UnitContext)` є хуком, тому діють звичайні правила хуків: його викликають на верхньому рівні компонента,
  а не в умові чи циклі. Цей виклик каже React: компонент хоче прочитати `UnitContext`, і його результат залежить від
  цього значення.
- `<UnitContext value="F">` є **провайдером**, тобто компонентом, який дає значення всім усередині себе. У React 19
  провайдером є сам об'єкт контексту. У старому коді ви побачите запис `<UnitContext.Provider>`, і він означає те
  саме.
- `DayCard` і `Forecast` більше не згадують одиницю. Їхні сигнатури стали коротшими, а між провайдером і читачем можна
  вставити скільки завгодно компонентів, і нічого не зламається.

Найважливіше стоїть у довіднику `createContext`: сам об'єкт контексту не містить жодних даних. Він лише позначає, про
який саме контекст ідеться. Значення живе в дереві компонентів, у тому місці, де стоїть провайдер.

Компілятор стежить за обома кінцями. Запис `<UnitContext>` без `value` дає `TS2741: Property 'value' is missing`, а
запис `<UnitContext value="K">` дає `TS2322: Type '"K"' is not assignable to type 'Unit'`.

## Як React знаходить значення

Компонент отримує значення **найближчого провайдера над собою**. Ось цей пошук на чотирьох місцях дерева:

Частина файла `spa/src/lab/f1-d14/nearest.test.tsx`, окремо не запускається:

```tsx
function Label({ name }: { name: string }) {
  const unit = useContext(UnitContext)
  return <p>{name}: {unit}</p>
}
```

Файл `spa/src/lab/f1-d14/nearest.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/nearest.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { createContext, useContext } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'
import type { Unit } from './format.ts'

const UnitContext = createContext<Unit>('C')

function Label({ name }: { name: string }) {
  const unit = useContext(UnitContext)
  return <p>{name}: {unit}</p>
}

test('найближчий провайдер', () => {
  const { container } = render(
    <>
      <Label name="без провайдера" />
      <UnitContext value="F">
        <Label name="у провайдері F" />
        <UnitContext value="C">
          <Label name="у вкладеному C" />
        </UnitContext>
        <Label name="знову в F" />
      </UnitContext>
    </>,
  )
  // Кожен Label поставив один абзац, а цей рядок друкує текст кожного абзацу окремо.
  container.querySelectorAll('p').forEach((p) => console.log(p.textContent))
})
```

```text
без провайдера: C
у провайдері F: F
у вкладеному C: C
знову в F: F
```

Той самий компонент показав різні значення залежно від того, де він стоїть. Тому контекст не є глобальною змінною:
глобальна змінна має одне значення на весь застосунок, а контекст може мати стільки значень, скільки провайдерів.
Сторінка `Passing Data Deeply with Context` порівнює це з успадкуванням у CSS. Як аналогія це добре працює: колір
тексту успадковується вглиб, поки хтось посередині не задасть інший, а різні властивості не заважають одна одній. Так
само різні контексти повністю незалежні.

### Власний провайдер не діє на того, хто його поставив

Пошук іде лише вгору, а компонент стоїть над тим провайдером, якого сам повертає:

Файл `spa/src/lab/f1-d14/station.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/station.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { createContext, useContext } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'
import type { Unit } from './format.ts'

const UnitContext = createContext<Unit>('C')

function Label({ name }: { name: string }) {
  const unit = useContext(UnitContext)
  return <p>{name}: {unit}</p>
}

function Station() {
  const unit = useContext(UnitContext)
  return (
    <UnitContext value="F">
      <p>Station сам прочитав: {unit}</p>
      <Label name="дитина Station" />
    </UnitContext>
  )
}

test('власний провайдер', () => {
  // Над Station немає жодного провайдера, тому сам Station отримує значення за замовчуванням.
  const { container } = render(<Station />)
  container.querySelectorAll('p').forEach((p) => console.log(p.textContent))
})
```

```text
Station сам прочитав: C
дитина Station: F
```

Рядок із написом «сам прочитав» лежить у розмітці всередині провайдера, але змінну `unit` компонент отримав раніше,
від контексту над собою. Це перша причина, яку довідник `useContext` називає, коли компонент не бачить значення.

### Коли спрацьовує значення за замовчуванням

Значення з `createContext` React бере лише тоді, коли над компонентом немає жодного провайдера цього контексту.
Провайдер без значення вже є провайдером. Запуск нижче ставить компонент `Label` у три провайдери без правильного
значення. Рядок `@ts-expect-error` каже компілятору, що помилка в наступному рядку навмисна. Функція `vi.spyOn`
тут перехоплює `console.error`, куди React пише свої попередження:

Файл `spa/src/lab/f1-d14/default-value.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/default-value.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { createContext, useContext } from 'react'
import { render } from '@testing-library/react'
import { test, vi } from 'vitest'
import type { Unit } from './format.ts'

const UnitContext = createContext<Unit>('C')

function Label({ name }: { name: string }) {
  const unit = useContext(UnitContext)
  return <p>{name}: {unit}</p>
}

test('значення за замовчуванням', () => {
  const spy = vi.spyOn(console, 'error').mockImplementation(() => {}) // запам'ятовує кожне попередження

  const { container } = render(
    <>
      {/* @ts-expect-error навмисно передаємо undefined */}
      <UnitContext value={undefined}><Label name="value={undefined}" /></UnitContext>
      {/* @ts-expect-error навмисно не передаємо value */}
      <UnitContext><Label name="без value" /></UnitContext>
      {/* @ts-expect-error навмисно називаємо проп неправильно */}
      <UnitContext theme="F"><Label name="проп названо theme" /></UnitContext>
    </>,
  )
  container.querySelectorAll('p').forEach((p) => console.log(p.textContent?.trim()))
  console.log('попереджень React:', spy.mock.calls.length, spy.mock.calls.map((call) => call[0]))
})
```

```text
value={undefined}:
без value:
проп названо theme:
попереджень React: 1 [
  'The `value` prop is required for the `<Context.Provider>`. Did you misspell it or forget to pass it?'
]
```

Після двокрапки в усіх трьох рядках порожньо: компонент отримав `undefined`, а не `C`, і React такого значення на
екрані не показує. Попередження React надрукував один раз на три випадки, тому покладатися на нього не варто. Компілятор ловить відсутній `value` і ловить неправильну назву пропса.

Лекція «TypeScript у React» уже показала прийом для випадку, коли розумного значення за замовчуванням немає: контекст
створюють із `null`, а читають через власний хук, який кидає помилку, якщо провайдера немає. Значення `'C'` у нашому
прикладі розумне, бо прогноз можна показати в градусах Цельсія, навіть якщо ніхто нічого не вибирав. Для поточного
користувача такого значення немає, тому там потрібен `null` і перевірка.

### Той самий контекст можна читати й давати далі

Компонент може прочитати значення згори й дати своїм дітям інше. Так нитка коментарів дізнається про свій рівень
вкладеності без жодного пропса:

Файл `spa/src/lab/f1-d14/depth.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/depth.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { createContext, useContext } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'

type Note = { text: string; replies: Note[] }
const DepthContext = createContext(0)

function Thread({ note }: { note: Note }) {
  const depth = useContext(DepthContext)
  return (
    <>
      <p>рівень {depth}: {note.text}</p>
      <DepthContext value={depth + 1}>
        {note.replies.map((reply) => <Thread key={reply.text} note={reply} />)}
      </DepthContext>
    </>
  )
}

test('рівень вкладеності', () => {
  const question: Note = {
    text: 'Дощ буде?',
    replies: [
      { text: 'Вранці так', replies: [{ text: 'Звідки дані?', replies: [] }] },
      { text: 'Парасолю візьму', replies: [] },
    ],
  }
  const { container } = render(<Thread note={question} />)
  container.querySelectorAll('p').forEach((p) => console.log(p.textContent))
})
```

```text
рівень 0: Дощ буде?
рівень 1: Вранці так
рівень 2: Звідки дані?
рівень 1: Парасолю візьму
```

Перший виклик не має провайдера над собою, тому отримує значення за замовчуванням `0`. Кожен наступний читає значення
батьківського `Thread` і дає своїм дітям на одиницю більше. Сторінка документації робить те саме із заголовками й
секціями.

## Контекст доставляє, а стан зберігає

У прикладах вище значення було написано прямо в розмітці, тому воно ніколи не змінювалося. Сам контекст не вміє ні
зберігати значення, ні змінювати його. Щоб значення змінювалося, його кладуть у звичайний стан, а провайдеру передають
поточне значення цього стану:

Частина файла `spa/src/lab/f1-d14/inline.test.tsx`, окремо не запускається:

```tsx
function AppInline() {
  hit('App')
  const [unit, setUnit] = useState<Unit>('C')
  return (
    <UnitContext value={unit}>
      <button onClick={() => setUnit(unit === 'C' ? 'F' : 'C')}>одиниця</button>
      <Forecast />
      <Footer />
    </UnitContext>
  )
}
```

Уривок узято з досліду частини 2, тому запустите ви його там, а поки що лише прочитайте. Там само стоїть код компонентів
`Forecast` і `Footer` та код лічильника викликів. Виклик `hit` дописує одиницю до цього лічильника. У справжньому
компоненті так не пишуть, бо це порушує чистоту, про яку йшлося в темі «Чистота й дерево», але в частині 2 нам потрібно
порахувати виклики.

Тепер видно, чому контекст не є **менеджером стану**, тобто інструментом, який сам зберігає дані й керує їхніми
змінами. Дані зберігає `useState` у компоненті `AppInline`, а змінює їх функція `setUnit`. Контекст лише робить
поточне значення видимим унизу. Якщо прибрати контекст, стан нікуди не зникне, хоча компонентам унизу доведеться
отримувати його пропсами. Якщо прибрати стан, контекст показуватиме щось незмінне.

## Що винести з частини 1

- Прокидання пропсів означає передавати значення крізь компоненти, які ним не користуються.
- Контекст створюють `createContext`, читають `useContext` і дають провайдером `<Context value={...}>`.
- Компонент отримує значення найближчого провайдера над собою. Власний провайдер на того, хто його поставив, не діє.
- Значення за замовчуванням React бере лише тоді, коли провайдера немає зовсім. Провайдер без `value` дає `undefined`.
- Той самий контекст можна прочитати й дати дітям інше значення.
- Контекст лише доставляє значення, а зберігає й змінює його звичайний стан.

## Зупинка після частини 1: перевірте себе

**1. Компонент сам повертає `<UnitContext value="F">` і всередині себе читає `useContext(UnitContext)`. Що він
отримає?**

<details><summary>Відповідь</summary>

Значення від провайдера над собою або значення за замовчуванням. Пошук іде вгору, а свій провайдер стоїть нижче.

</details>

**2. Компонент стоїть усередині `<UnitContext value={undefined}>`. Чи отримає він значення за замовчуванням `'C'`?**

<details><summary>Відповідь</summary>

Ні. Провайдер є, тому React бере його значення, тобто `undefined`. Значення за замовчуванням діє лише без провайдера.

</details>

**3. Чому контекст не є менеджером стану?**

<details><summary>Відповідь</summary>

Він не зберігає й не змінює даних. Дані тримає `useState`, а контекст лише робить поточне значення видимим унизу.

</details>

## Частина 2 з 3. Хто перемальовується

Перша частина показала, як значення доходить до читача. Ця частина рахує ціну: які компоненти React викликає знову,
коли значення контексту змінилося, і чому від того, де стоїть стан, залежить кількість цих викликів.

## Хто перемальовується, коли значення змінилося

Спершу уточнимо слово. Коли в цьому курсі сказано, що React **перемальовує** компонент, це означає рендер: React
викликає функцію компонента знову. Це не малювання пікселів у браузері, про яке йшлося в лекції «Як браузер малює». Якщо
компонент повернув те саме, документ не зміниться, хоча сам виклик відбувся.

Компонент викликають знову з кількох причин. Сьогодні нас цікавлять дві:

1. **Причина контексту.** Компонент читає контекст, а найближчий провайдер отримав інше значення. Довідник
   `useContext` уточнює, що значення порівнюються функцією `Object.is`. Лекція «Значення й посилання» пояснила, що для
   об'єктів вона перевіряє лише те, чи це той самий об'єкт.
2. **Причина батька.** Лекція «Рендер, коміт і знімок стану» показала, що рендер іде вниз по дереву: коли викликано
   батька, React викликає і його дітей, навіть якщо їхні пропси не змінилися.

Ці причини легко сплутати, тому подивімося на заміри. Ось дерево для першого варіанта, де стан і провайдер стоять у
компоненті `AppInline`. У виводі цей варіант позначено літерою A:

```text
AppInline (стан unit)
└─ UnitContext (провайдер)
   ├─ button
   ├─ Forecast
   │  └─ Day
   │     └─ Temperature (читає контекст)
   └─ Footer
```

Лише `Temperature` читає контекст. Лічильник викликів і допоміжна функція `clickOnce` лежать у файлі
`count.ts`, бо ними користуються й наступні досліди. Функція `clickOnce` показує застосунок, друкує лічильники, очищає
їх, клацає кнопку й друкує лічильники знову:

Файл `spa/src/lab/f1-d14/count.ts`:

```ts
import type { ReactElement } from 'react'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'

export const calls = new Map<string, number>() // ім'я компонента й кількість його викликів

export function hit(name: string) {
  calls.set(name, (calls.get(name) ?? 0) + 1)
}
export function report() {
  return [...calls].map(([name, count]) => `${name} ${count}`).join(' | ')
}

// Показує застосунок, друкує лічильники, клацає кнопку «одиниця» й друкує лічильники знову.
export function clickOnce(label: string, tree: ReactElement) {
  calls.clear()
  render(tree)
  console.log(`${label} до клацання:`, report())
  calls.clear() // далі рахуємо лише виклики, які спричинило клацання
  fireEvent.click(screen.getByText('одиниця'))
  console.log(`${label} після клацання:`, report(), '| на екрані:', screen.getByText(/°/).textContent)
  cleanup() // прибирає застосунок із документа, щоб наступний показ почався з порожньої сторінки
}
```

Компоненти дерева лежать у файлі `forecast.tsx`. Об'єкт контексту вони беруть із файла `unit-context.ts`, щоб усі
наступні досліди користувалися тим самим об'єктом:

Файл `spa/src/lab/f1-d14/unit-context.ts`:

```ts
import { createContext } from 'react'
import type { Unit } from './format.ts'

// Об'єкт контексту лежить в окремому файлі, щоб усі досліди брали той самий об'єкт.
export const UnitContext = createContext<Unit>('C')
```

Файл `spa/src/lab/f1-d14/forecast.tsx`:

```tsx
import { useContext } from 'react'
import { formatTemperature } from './format.ts'
import { UnitContext } from './unit-context.ts'
import { hit } from './count.ts'

export function Temperature() {
  hit('Temperature')
  const unit = useContext(UnitContext)
  return <b>{formatTemperature(20, unit)}</b>
}
export function Day() {
  hit('Day')
  return <li>Пн: <Temperature /></li>
}
export function Forecast() {
  hit('Forecast')
  return <ul><Day /></ul>
}
export function Footer() {
  hit('Footer')
  return <footer>Дані на сьогодні</footer>
}
```

Сам дослід із компонентом `AppInline` лежить в окремому файлі тесту:

Файл `spa/src/lab/f1-d14/inline.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/inline.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { test } from 'vitest'
import type { Unit } from './format.ts'
import { UnitContext } from './unit-context.ts'
import { clickOnce, hit } from './count.ts'
import { Footer, Forecast } from './forecast.tsx'

function AppInline() {
  hit('App')
  const [unit, setUnit] = useState<Unit>('C')
  return (
    <UnitContext value={unit}>
      <button onClick={() => setUnit(unit === 'C' ? 'F' : 'C')}>одиниця</button>
      <Forecast />
      <Footer />
    </UnitContext>
  )
}

test('стан у самому застосунку', () => {
  clickOnce('A', <AppInline />)
})
```

```text
A до клацання: App 1 | Forecast 1 | Day 1 | Temperature 1 | Footer 1
A після клацання: App 1 | Forecast 1 | Day 1 | Temperature 1 | Footer 1 | на екрані: 68°F
```

Клацання викликало всіх, навіть `Footer`, який жодної температури не показує. Контекст тут ні до чого: `setUnit`
змінив стан компонента `AppInline`, тому React викликав його, а далі спрацювала причина батька для всього під ним.

### Той самий контекст, але стан в обгортці

Тепер винесемо стан і провайдер в окремий компонент, який приймає дітей через `children`. Заодно передамо функцію
зміни в окремому контексті, щоб кнопка могла лежати будь-де. У виводі цей варіант позначено літерою Б:

Файл `spa/src/lab/f1-d14/set-unit-context.ts`:

```ts
import { createContext, type Dispatch, type SetStateAction } from 'react'
import type { Unit } from './format.ts'

export const SetUnitContext = createContext<Dispatch<SetStateAction<Unit>>>(() => {})
```

Файл `spa/src/lab/f1-d14/wrapped.tsx`:

```tsx
import { useContext, useState, type ReactNode } from 'react'
import type { Unit } from './format.ts'
import { UnitContext } from './unit-context.ts'
import { SetUnitContext } from './set-unit-context.ts'
import { hit } from './count.ts'
import { Footer, Forecast } from './forecast.tsx'

export function UnitProvider({ children }: { children: ReactNode }) {
  hit('UnitProvider')
  const [unit, setUnit] = useState<Unit>('C')
  return (
    <UnitContext value={unit}>
      <SetUnitContext value={setUnit}>
        {children}
      </SetUnitContext>
    </UnitContext>
  )
}

export function UnitSwitch() {
  hit('UnitSwitch')
  const setUnit = useContext(SetUnitContext)
  return <button onClick={() => setUnit((u) => (u === 'C' ? 'F' : 'C'))}>одиниця</button>
}

export function AppWrapped() {
  hit('App')
  return (
    <UnitProvider>
      <UnitSwitch />
      <Forecast />
      <Footer />
    </UnitProvider>
  )
}
```

Дослід бере `AppWrapped` із цього файла:

Файл `spa/src/lab/f1-d14/wrapped.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/wrapped.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { test } from 'vitest'
import { clickOnce } from './count.ts'
import { AppWrapped } from './wrapped.tsx'

test('стан в обгортці', () => {
  clickOnce('Б', <AppWrapped />)
})
```

```text
Б до клацання: App 1 | UnitProvider 1 | UnitSwitch 1 | Forecast 1 | Day 1 | Temperature 1 | Footer 1
Б після клацання: UnitProvider 1 | Temperature 1 | на екрані: 68°F
```

Екран показує те саме, але викликів стало два замість п'яти. Простежимо, чому.

| Крок | Хто діє | Що відбувається |
|------|---------|-----------------|
| 1 | кнопка | викликає `setUnit`, і стан `UnitProvider` змінюється |
| 2 | React | викликає `UnitProvider`, бо стан належить йому |
| 3 | `UnitProvider` | повертає провайдер із новим `value` і з тим самим `children`, який отримав раніше |
| 4 | React | бачить той самий об'єкт у `children` і не викликає `UnitSwitch`, `Forecast` і `Footer` |
| 5 | React | шукає всередині тих, хто читає `UnitContext`, і викликає `Temperature` |

Крок 3 пояснює лекція «Пропси й умовний рендер»: `children` є звичайним пропсом, у якому лежить уже готовий опис
розмітки. Цей опис створив компонент `AppWrapped`, коли його викликали. Його не викликали знову, тому опис лишився тим
самим об'єктом. Якщо React бачить той самий об'єкт елемента, він не викликає такий компонент, крім випадку, коли той
читає змінений контекст. Про цей пропуск каже довідник `memo`, розділ «Should you add memo everywhere?»: якщо обгортка
отримує розмітку через `children` і змінює власний стан, React знає, що її дітей викликати знову не треба. Докладно
механізм пояснює тема «Узгодження дерева» у фазі 2.

Компонент `Temperature` викликано, хоча і `Forecast`, і `Day` над ним пропущено. Отже, контекст доходить до читача, не
зупиняючись на тих, кого React пропустив. Ось ще один замір, де `Forecast` обгорнуто в `memo`, тобто в функцію React,
яка пропускає виклик компонента, коли пропси не змінилися. Докладно її вивчає тема «Мемоізація і React Compiler»:

Файл `spa/src/lab/f1-d14/memo.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/memo.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { memo, useState } from 'react'
import { test } from 'vitest'
import type { Unit } from './format.ts'
import { UnitContext } from './unit-context.ts'
import { clickOnce, hit } from './count.ts'
import { Forecast } from './forecast.tsx'

const MemoForecast = memo(Forecast) // MemoForecast не має пропсів, тому вони ніколи не змінюються

function AppMemo() {
  hit('App')
  const [unit, setUnit] = useState<Unit>('C')
  return (
    <UnitContext value={unit}>
      <button onClick={() => setUnit(unit === 'C' ? 'F' : 'C')}>одиниця</button>
      <MemoForecast />
    </UnitContext>
  )
}

test('memo і контекст', () => {
  clickOnce('memo', <AppMemo />)
})
```

```text
memo до клацання: App 1 | Forecast 1 | Day 1 | Temperature 1
memo після клацання: App 1 | Temperature 1 | на екрані: 68°F
```

Компонент `Forecast` пропущено, а `Temperature` все одно отримав нове значення. Довідник `useContext` каже про це
прямо: `memo` не заважає дітям отримувати свіжі значення контексту.

Запис із `UnitSwitch` показує ще одну деталь. Кнопка читає лише `SetUnitContext`, а функція `setUnit` завжди та сама,
тому після клацання кнопку не викликали. Поточної одиниці кнопка не читає: вона передає в `setUnit` функцію-оновлювач із
теми «Рендер, коміт і знімок стану», а попередню одиницю цій функції дає сам React.

Під `<StrictMode>`, який стоїть у файлі `spa/src/main.tsx` вашого проєкту, усі числа в режимі розробки подвоюються:

Файл `spa/src/lab/f1-d14/strict.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/strict.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode } from 'react'
import { test } from 'vitest'
import { clickOnce } from './count.ts'
import { AppWrapped } from './wrapped.tsx'

test('обгортка в StrictMode', () => {
  clickOnce('Б у StrictMode,', <StrictMode><AppWrapped /></StrictMode>)
})
```

```text
Б у StrictMode, до клацання: App 2 | UnitProvider 2 | UnitSwitch 2 | Forecast 2 | Day 2 | Temperature 2 | Footer 2
Б у StrictMode, після клацання: UnitProvider 2 | Temperature 2 | на екрані: 68°F
```

Склад компонентів той самий. Тому, коли рахуєте виклики у своїй практиці, дивіться насамперед на те, хто взагалі
з'явився в журналі.

### Новий об'єкт у `value`

Часто в контекст хочеться покласти одразу і значення, і функцію зміни. Тоді з'являється така пастка:

Частина файла `spa/src/lab/f1-d14/value-object.test.tsx`, окремо не запускається:

```tsx
type UnitValue = { unit: Unit; setUnit: (u: Unit) => void }
const UnitValueContext = createContext<UnitValue | null>(null)

function Reader() {
  hit('Reader')
  const value = useContext(UnitValueContext)
  return <b>{value?.unit}</b>
}

function NewObjectProvider({ children }: { children: ReactNode }) {
  const [unit, setUnit] = useState<Unit>('C')
  const [checks, setChecks] = useState(0)
  return (
    <UnitValueContext value={{ unit, setUnit }}>
      <button onClick={() => setChecks(checks + 1)}>перевірок: {checks}</button>
      {children}
    </UnitValueContext>
  )
}
```

Стан `checks` не має жодного стосунку до одиниці. Тест двічі клацає кнопку «перевірок», а потім те саме робить для
варіанта, у якому об'єкт загорнуто в хук `useMemo`:

Файл `spa/src/lab/f1-d14/value-object.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/value-object.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { createContext, useContext, useMemo, useState } from 'react'
import type { ReactElement, ReactNode } from 'react'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'
import type { Unit } from './format.ts'
import { calls, hit } from './count.ts'

type UnitValue = { unit: Unit; setUnit: (u: Unit) => void }
const UnitValueContext = createContext<UnitValue | null>(null)

function Reader() {
  hit('Reader')
  const value = useContext(UnitValueContext)
  return <b>{value?.unit}</b>
}

function NewObjectProvider({ children }: { children: ReactNode }) {
  const [unit, setUnit] = useState<Unit>('C')
  const [checks, setChecks] = useState(0)
  return (
    <UnitValueContext value={{ unit, setUnit }}>
      <button onClick={() => setChecks(checks + 1)}>перевірок: {checks}</button>
      {children}
    </UnitValueContext>
  )
}

function MemoProvider({ children }: { children: ReactNode }) {
  const [unit, setUnit] = useState<Unit>('C')
  const [checks, setChecks] = useState(0)
  const value = useMemo(() => ({ unit, setUnit }), [unit]) // той самий об'єкт, поки unit не змінився
  return (
    <UnitValueContext value={value}>
      <button onClick={() => setChecks(checks + 1)}>перевірок: {checks}</button>
      {children}
    </UnitValueContext>
  )
}

function clickTwice(label: string, tree: ReactElement) {
  calls.clear()
  render(tree)
  const afterShow = calls.get('Reader')
  fireEvent.click(screen.getByText(/перевірок/))
  fireEvent.click(screen.getByText(/перевірок/))
  console.log(`${label} | Reader після показу: ${afterShow} | після двох клацань: ${calls.get('Reader')}`)
  cleanup()
}

test('новий об\'єкт у value', () => {
  clickTwice('новий об’єкт', <NewObjectProvider><Reader /></NewObjectProvider>)
  clickTwice('useMemo', <MemoProvider><Reader /></MemoProvider>)
})
```

```text
новий об’єкт | Reader після показу: 1 | після двох клацань: 3
useMemo | Reader після показу: 1 | після двох клацань: 1
```

Запис `{{ unit, setUnit }}` створює новий об'єкт при кожному виклику провайдера. Вміст той самий, але `Object.is`
дивиться на посилання й відповідає, що значення інше. Тому `Reader` викликано двічі без жодної причини. Хук `useMemo`
повертає той самий об'єкт, поки не змінилося `unit`, і зайві виклики зникають. Цей хук вивчає тема «Мемоізація і React
Compiler», а сьогодні досить знати, навіщо він тут. Документація також зазначає, що в невеликому застосунку такі зайві
виклики не є проблемою. Простіший шлях без `useMemo` ви вже бачили: значення й функція лежать у двох окремих
контекстах, і кожен містить значення, яке не створюється заново при кожному виклику.

### Один контекст «для всього»

Тепер про пастку дня. Покладемо в один контекст одиницю й мову інтерфейсу:

Частина файла `spa/src/lab/f1-d14/settings.test.tsx`, окремо не запускається:

```tsx
type Lang = 'uk' | 'en'
type Settings = { unit: Unit; lang: Lang }
const SettingsContext = createContext<Settings>({ unit: 'C', lang: 'uk' })

function Temperature() {
  hit('Temperature')
  const { unit } = useContext(SettingsContext)
  return <b>{formatTemperature(20, unit)}</b>
}

function Greeting() {
  hit('Greeting')
  const { lang } = useContext(SettingsContext)
  return <p>{lang === 'uk' ? 'Вітаємо' : 'Hello'}</p>
}
```

Компонент `Greeting` бере лише мову, і запис із деструктуризацією виглядає так, ніби він підписаний лише на неї. Але
кнопка міняє одиницю, а не мову, і заміри кажуть інше. Другий рядок виводу отримано з двома окремими контекстами,
`UnitContext` і `LangContext`:

Файл `spa/src/lab/f1-d14/settings.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/settings.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { createContext, useContext, useState } from 'react'
import type { ReactElement, ReactNode } from 'react'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'
import { formatTemperature, type Unit } from './format.ts'
import { UnitContext } from './unit-context.ts'
import { calls, hit, report } from './count.ts'

type Lang = 'uk' | 'en'
type Settings = { unit: Unit; lang: Lang }
const SettingsContext = createContext<Settings>({ unit: 'C', lang: 'uk' })

function Temperature() {
  hit('Temperature')
  const { unit } = useContext(SettingsContext)
  return <b>{formatTemperature(20, unit)}</b>
}

function Greeting() {
  hit('Greeting')
  const { lang } = useContext(SettingsContext)
  return <p>{lang === 'uk' ? 'Вітаємо' : 'Hello'}</p>
}

function SettingsProvider({ children }: { children: ReactNode }) {
  const [unit, setUnit] = useState<Unit>('C')
  return (
    <SettingsContext value={{ unit, lang: 'uk' }}>
      <button onClick={() => setUnit('F')}>одиниця</button>
      {children}
    </SettingsContext>
  )
}

const LangContext = createContext<Lang>('uk')

function SplitTemperature() {
  hit('Temperature')
  const unit = useContext(UnitContext)
  return <b>{formatTemperature(20, unit)}</b>
}
function SplitGreeting() {
  hit('Greeting')
  const lang = useContext(LangContext)
  return <p>{lang === 'uk' ? 'Вітаємо' : 'Hello'}</p>
}
function SplitProvider({ children }: { children: ReactNode }) {
  const [unit, setUnit] = useState<Unit>('C')
  return (
    <UnitContext value={unit}>
      <LangContext value="uk">
        <button onClick={() => setUnit('F')}>одиниця</button>
        {children}
      </LangContext>
    </UnitContext>
  )
}

function changeUnit(label: string, tree: ReactElement) {
  render(tree)
  calls.clear() // рахуємо лише виклики, які спричинила зміна одиниці
  fireEvent.click(screen.getByText('одиниця'))
  console.log(`${label} | після зміни одиниці:`, report(), '| на екрані:', screen.getByText(/°/).textContent)
  cleanup()
}

test('один контекст проти двох', () => {
  changeUnit('один контекст', <SettingsProvider><Temperature /><Greeting /></SettingsProvider>)
  changeUnit('два контексти', <SplitProvider><SplitTemperature /><SplitGreeting /></SplitProvider>)
})
```

```text
один контекст | після зміни одиниці: Temperature 1 | Greeting 1 | на екрані: 68°F
два контексти | після зміни одиниці: Temperature 1 | на екрані: 68°F
```

У контексту немає **вибіркової підписки**, тобто способу сказати «викликай мене лише тоді, коли змінилося це поле».
Компонент читає все значення цілком. Нове значення означає виклик для кожного читача, а що той читач робить із
результатом, для React неважливо. Отже, один контекст добре підходить для значень, які змінюються разом або змінюються
рідко, а значення, які змінюються незалежно, краще класти в окремі контексти.

Розділення не допоможе компоненту, який читає обидва контексти: він реагує на кожен із них. Також воно не прибере
причину батька, якщо стан лежить у компоненті, який сам написав усю розмітку.

## Що показує підсвічування в React Developer Tools

Практика дня просить побачити рендери очима, тому поговоримо про розширення браузера **React Developer Tools**.
Сторінка `React Developer Tools` пояснює, де його взяти. Після встановлення в інструментах розробника з'являються
вкладки Components і Profiler. Перемикач підсвічування лежить у налаштуваннях: значок шестерні на вкладці Components,
розділ General, позначка `Highlight updates when components render`.

Назву позначки й те, що написано нижче, ми прочитали у вихідному коді розширення в репозиторії React. Коли писали цю
лекцію, у браузері його не запускали. Пізніше практику дня запустили в Chrome без вікна, і підсвічування поводилося так,
як описано нижче. Саме вікно розширення там не перевіряли, тому порівняйте його зі своїм екраном.

- Коли компонент викликано, розширення малює рамку навколо **найближчих елементів документа** під цим компонентом. Сам
  компонент не має прямокутника на екрані, тому рамка лягає на те, що він намалював.
- Над рамкою стоїть підпис із назвою компонента, якому належить цей елемент, а запис `x2` означає кількість оновлень.
  Колір змінюється від бірюзового до жовтого, коли оновлень стає більше.
- Рамка реагує на виклик компонента, а не на зміну документа. Компонент, який повернув те саме, все одно
  підсвічується.

З першого пункту випливає важлива незручність. Компонент `UnitProvider` не має власного елемента в документі, тому
його виклик намалює рамки на найближчих елементах у кожній гілці під ним. У варіанті Б за цією логікою очікуємо чотири
рамки: навколо кнопки, навколо `ul`, навколо `b` і навколо `footer`. При цьому заміри показують, що викликано лише
`UnitProvider` і `Temperature`. Рамка навколо `footer` із підписом `Footer` виникає через виклик `UnitProvider` і не
доводить, що викликано `Footer`.

Тому читайте рамки так:

| Що ви бачите | Що це означає |
|--------------|---------------|
| рамка на елементі компонента, який читає контекст | цей компонент майже напевно викликано через причину контексту |
| рамка на верхньому елементі компонента, який контекст не читає | або причина батька, або виклик обгортки без власного елемента |
| рамка на елементі глибоко всередині компонента, який контекст не читає | дитину цього компонента викликано з її власної причини |
| немає жодної рамки | компонент, який малює елемент, не викликано |

Щоб відрізнити два випадки в другому рядку, додайте в тіло підозрілого компонента `console.log`. Якщо журнал мовчить,
то компонент не викликано, а рамка належить обгортці. Точніший інструмент, Profiler, чекає вас у фазі 2, у темі
«Профайлер».

## Що винести з частини 2

- Компонент викликають знову або тому, що змінився контекст, який він читає, або тому, що викликано його батька.
- Якщо стан і провайдер стоять у самому застосунку, зміна викликає все дерево під ним.
- Якщо стан лежить в обгортці з `children`, React викликає лише її саму й читачів контексту, бо опис дітей лишився тим
  самим об'єктом.
- Контекст доходить до читача навіть крізь компонент, пропущений `memo`.
- Новий об'єкт у `value` на кожному рендері змушує викликати всіх читачів. Допомагає `useMemo` або окремі контексти.
- Вибіркової підписки немає, тому незалежні значення кладуть в окремі контексти. Рамка підсвічування не доводить, що
  компонент викликано.

## Зупинка після частини 2: перевірте себе

**1. Стан одиниці лежить у `AppInline`, а контекст читає лише `Temperature`. Чому після клацання викликано й
`Footer`?**

<details><summary>Відповідь</summary>

`setUnit` змінив стан `AppInline`, тому React викликав його, а разом із ним і всіх дітей. Це причина батька, а не
контексту.

</details>

**2. Компонент читає лише `lang` з контексту, де лежать і `unit`, і `lang`. Чи викличуть його після зміни одиниці?**

<details><summary>Відповідь</summary>

Так. Нове значення контексту означає виклик кожного читача, бо вибіркової підписки на поле немає.

</details>

**3. Рамка підсвічування з'явилася навколо `footer`, а `console.log` у `Footer` мовчить. Що сталося?**

<details><summary>Відповідь</summary>

Викликано обгортку без власного елемента, наприклад `UnitProvider`, і рамка лягла на найближчі елементи під нею. Сам
`Footer` не викликано.

</details>

## Частина 3 з 3. Редюсер, контекст і пропси

Друга частина показала, як контекст впливає на рендери. Остання частина з'єднує контекст із редюсером, щоб глибокі
компоненти могли і читати стан, і надсилати дії. Потім вона нагадує, чому спершу варто спробувати звичайні пропси.

## Редюсер і контекст разом

Учорашня тема «Редюсер» пояснила **редюсер**: чисту функцію, яка отримує стан і дію, а повертає новий стан. Хук
`useReducer` зберігає стан і повертає функцію `dispatch`, яка надсилає дію. Візьмемо кошик замовлення: його показують і
шапка, і список, а кнопки його змінюють. Стан і `dispatch` потрібні тут багатьом компонентам, тому зручно поєднати обидва
інструменти, редюсер і контекст:

Частина файла `spa/src/lab/f1-d14/cart.test.tsx`, окремо не запускається:

```tsx
type Item = { id: number; title: string; qty: number }
type CartAction =
  | { type: 'added'; id: number; title: string }
  | { type: 'increased'; id: number }

function cartReducer(items: Item[], action: CartAction): Item[] {
  switch (action.type) {
    case 'added':
      return [...items, { id: action.id, title: action.title, qty: 1 }]
    case 'increased':
      return items.map((it) => (it.id === action.id ? { ...it, qty: it.qty + 1 } : it))
  }
}

const CartContext = createContext<Item[] | null>(null)
const CartDispatchContext = createContext<Dispatch<CartAction> | null>(null)

function CartProvider({ children }: { children: ReactNode }) {
  const [items, dispatch] = useReducer(cartReducer, [])
  return (
    <CartContext value={items}>
      <CartDispatchContext value={dispatch}>
        {children}
      </CartDispatchContext>
    </CartContext>
  )
}

function useCart(): Item[] {
  const items = useContext(CartContext)
  if (items === null) throw new Error('useCart: компонент має бути всередині CartProvider')
  return items
}

function useCartDispatch(): Dispatch<CartAction> {
  const dispatch = useContext(CartDispatchContext)
  if (dispatch === null) throw new Error('useCartDispatch: компонент має бути всередині CartProvider')
  return dispatch
}
```

Кожна частина робить одну справу. Функція `cartReducer` вирішує, як змінюється кошик, і її можна перевірити без React.
Компонент `CartProvider` зберігає стан і дає обидва значення вниз. Хуки `useCart` і `useCartDispatch` є власними
хуками, тобто звичайними функціями, назва яких починається з `use` і які всередині викликають інші хуки. Вони
прибирають `null` із типу, як показала лекція «TypeScript у React».

Ось компоненти, які цим користуються. Лише `Header` не читає кошика:

Частина файла `spa/src/lab/f1-d14/cart.test.tsx`, окремо не запускається:

```tsx
function AddButton() {
  hit('AddButton')
  const dispatch = useCartDispatch()
  return <button onClick={() => dispatch({ type: 'added', id: 1, title: 'Кава' })}>додати</button>
}

function CartList() {
  hit('CartList')
  const items = useCart()
  const dispatch = useCartDispatch()
  return (
    <ul>
      {items.map((it) => (
        <li key={it.id}>
          {it.title} × {it.qty}
          <button onClick={() => dispatch({ type: 'increased', id: it.id })}>ще</button>
        </li>
      ))}
    </ul>
  )
}

function Badge() {
  hit('Badge')
  return <p>Позицій: {useCart().length}</p>
}

function Header() {
  hit('Header')
  return <header><Badge /></header>
}
```

Файл `spa/src/lab/f1-d14/cart.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/cart.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { createContext, useContext, useReducer } from 'react'
import type { Dispatch, ReactNode } from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'
import { hit, report } from './count.ts'

type Item = { id: number; title: string; qty: number }
type CartAction =
  | { type: 'added'; id: number; title: string }
  | { type: 'increased'; id: number }

function cartReducer(items: Item[], action: CartAction): Item[] {
  switch (action.type) {
    case 'added':
      return [...items, { id: action.id, title: action.title, qty: 1 }]
    case 'increased':
      return items.map((it) => (it.id === action.id ? { ...it, qty: it.qty + 1 } : it))
  }
}

const CartContext = createContext<Item[] | null>(null)
const CartDispatchContext = createContext<Dispatch<CartAction> | null>(null)

function CartProvider({ children }: { children: ReactNode }) {
  const [items, dispatch] = useReducer(cartReducer, [])
  return (
    <CartContext value={items}>
      <CartDispatchContext value={dispatch}>
        {children}
      </CartDispatchContext>
    </CartContext>
  )
}

function useCart(): Item[] {
  const items = useContext(CartContext)
  if (items === null) throw new Error('useCart: компонент має бути всередині CartProvider')
  return items
}

function useCartDispatch(): Dispatch<CartAction> {
  const dispatch = useContext(CartDispatchContext)
  if (dispatch === null) throw new Error('useCartDispatch: компонент має бути всередині CartProvider')
  return dispatch
}

function AddButton() {
  hit('AddButton')
  const dispatch = useCartDispatch()
  return <button onClick={() => dispatch({ type: 'added', id: 1, title: 'Кава' })}>додати</button>
}

function CartList() {
  hit('CartList')
  const items = useCart()
  const dispatch = useCartDispatch()
  return (
    <ul>
      {items.map((it) => (
        <li key={it.id}>
          {it.title} × {it.qty}
          <button onClick={() => dispatch({ type: 'increased', id: it.id })}>ще</button>
        </li>
      ))}
    </ul>
  )
}

function Badge() {
  hit('Badge')
  return <p>Позицій: {useCart().length}</p>
}

function Header() {
  hit('Header')
  return <header><Badge /></header>
}

test('редюсер і контекст', () => {
  render(
    <CartProvider>
      <Header />
      <AddButton />
      <CartList />
    </CartProvider>,
  )
  console.log('показ:', report())
  fireEvent.click(screen.getByText('додати'))
  console.log('після «додати»:', report(), '|', screen.getByRole('list').textContent)
  fireEvent.click(screen.getByText('ще'))
  const badge = screen.getByText(/Позицій/).textContent
  console.log('після «ще»:', report(), '|', screen.getByRole('list').textContent, '|', badge)
})
```

Функції `hit` і `report` дослід бере з файла `count.ts`, який ви створили в частині 2. Лічильники тут ростуть від самого
показу, без скидання, а слово «ще» після кількості є написом кнопки:

```text
показ: Header 1 | Badge 1 | AddButton 1 | CartList 1
після «додати»: Header 1 | Badge 2 | AddButton 1 | CartList 2 | Кава × 1ще
після «ще»: Header 1 | Badge 3 | AddButton 1 | CartList 3 | Кава × 2ще | Позицій: 1
```

З цього виводу випливають три висновки.

- **Навіщо два контексти.** Лічильник `AddButton` лишився на одиниці, бо цей компонент читає лише `dispatch`. Довідник
  `useReducer` каже, що ця функція має стабільну ідентичність, тобто між рендерами лишається тією самою функцією. Тому
  значення `CartDispatchContext` ніколи не змінюється. Якби стан і `dispatch` лежали разом в одному об'єкті, `AddButton`
  викликали б при кожній зміні кошика.
- **Вибіркової підписки справді немає.** Клацання «ще» змінило кількість, а не число позицій. `Badge` усе одно
  викликано, бо він читає весь масив, а масив новий.
- **Компонент `Header` після показу більше не викликали.** Він нічого не читає, а `CartProvider` отримав його через
  `children`.

Перевірка в хуку теж працює. Компонент `Badge`, показаний без провайдера, кидає помилку з готовою підказкою:

Файл `spa/src/lab/f1-d14/cart-no-provider.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/cart-no-provider.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { createContext, useContext } from 'react'
import { render } from '@testing-library/react'
import { test, vi } from 'vitest'
import { hit } from './count.ts'

type Item = { id: number; title: string; qty: number }

const CartContext = createContext<Item[] | null>(null)

function useCart(): Item[] {
  const items = useContext(CartContext)
  if (items === null) throw new Error('useCart: компонент має бути всередині CartProvider')
  return items
}

function Badge() {
  hit('Badge')
  return <p>Позицій: {useCart().length}</p>
}

test('хук без провайдера', () => {
  vi.spyOn(console, 'error').mockImplementation(() => {}) // React теж повідомляє про помилку, тут це зайве
  try {
    render(<Badge />)
  } catch (error) {
    console.log((error as Error).message)
  }
})
```

```text
useCart: компонент має бути всередині CartProvider
```

### В одному файлі чи в кількох

Сторінка `Scaling Up with Reducer and Context` наприкінці збирає контексти, редюсер, провайдер і хуки в один файл. У
вашому проєкті такий файл не пройде лінт, якщо в ньому стоїть компонент. Лекція «Проєкт: Vite, лінт, TypeScript»
пояснила, що файл із компонентами має експортувати лише компоненти, бо лише для таких файлів працює гаряча заміна, тобто
оновлення компонента в браузері без перезавантаження сторінки. Ось файл, який експортує контекст, компонент-провайдер і
хук:

Файл `spa/src/lab/f1-d14/unit-all.tsx`:

```tsx
import { createContext, useContext, useState, type ReactNode } from 'react'

export type Unit = 'C' | 'F'
export const UnitContext = createContext<Unit>('C')

export function UnitProvider({ children }: { children: ReactNode }) {
  const [unit] = useState<Unit>('C')
  return <UnitContext value={unit}>{children}</UnitContext>
}

export function useUnit() {
  return useContext(UnitContext)
}
```

Команда `npx eslint src/lab/f1-d14/unit-all.tsx`, запущена з теки `spa`, друкує для нього дві помилки. На початку кожної стоїть номер рядка й номер
символу, тому перша вказує на `UnitContext`, а друга вказує на `useUnit`. Над цими рядками лінт ще друкує повний шлях
до файлу, тут його не показано:

```text
   4:14  error  Fast refresh only works when a file only exports components. Move your React context(s) to a separate file                      react-refresh/only-export-components
  11:17  error  Fast refresh only works when a file only exports components. Use a new file to share constants or functions between components  react-refresh/only-export-components

✖ 2 problems (2 errors, 0 warnings)
```

Обидві помилки належать правилу `react-refresh/only-export-components`. Лінт перестає скаржитися, коли контекст і хук
лежать у файлі `.ts`, а провайдер лежить в окремому файлі `.tsx`. Обидва файли лежать у підтеці `split`, щоб їхні
назви не перетиналися з файлами інших дослідів:

Файл `spa/src/lab/f1-d14/split/unit.ts`:

```ts
import { createContext, useContext } from 'react'

export type Unit = 'C' | 'F'
export const UnitContext = createContext<Unit>('C')

export function useUnit() {
  return useContext(UnitContext)
}
```

Файл `spa/src/lab/f1-d14/split/UnitProvider.tsx`:

```tsx
import { useState, type ReactNode } from 'react'
import { UnitContext, type Unit } from './unit'

export function UnitProvider({ children }: { children: ReactNode }) {
  const [unit] = useState<Unit>('C')
  return <UnitContext value={unit}>{children}</UnitContext>
}
```

Команда `npx eslint src/lab/f1-d14/split/unit.ts src/lab/f1-d14/split/UnitProvider.tsx` на цих двох файлах не друкує
нічого. На поведінку застосунку це не впливає, а гаряча
заміна працює так, як вона має працювати.

## Спершу пропси

Сторінка `Passing Data Deeply with Context` окремо просить не хапатися за контекст щоразу, коли пропс проходить кілька
рівнів. Вона радить такий порядок.

**Спершу передайте пропси.** З них видно, хто які дані отримує. Десяток пропсів крізь кілька компонентів є нудною, але
зрозумілою роботою, а людина, яка читатиме код, побачить увесь шлях даних.

**Потім спробуйте винести компоненти й передати розмітку через `children`.** Якщо проміжний компонент лише передає
пропс далі, часто він не мусить знати про дитину:

Файл `spa/src/lab/f1-d14/composition.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d14/composition.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import type { ReactNode } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'
import { formatTemperature, type Unit } from './format.ts'

function Page({ children }: { children: ReactNode }) {
  return <main><h1>Погода</h1>{children}</main>
}
function Week({ unit }: { unit: Unit }) {
  return <p>Середня: {formatTemperature(15, unit)}</p>
}
function CompositionApp({ unit }: { unit: Unit }) {
  return (
    <Page>
      <Week unit={unit} />
    </Page>
  )
}

test('композиція замість контексту', () => {
  const { container } = render(<CompositionApp unit="F" />)
  console.log(container.textContent) // заголовок і абзац стоять поруч, тому друкуються разом
})
```

```text
ПогодаСередня: 59°F
```

Компонент `Page` не згадує одиниці, хоча `Week` лежить усередині нього. Значення йде напряму з того компонента, який
знає і про одиницю, і про `Week`.

**Контекст потрібен, коли ні те, ні те не допомагає.** Сторінка називає типові випадки: тема оформлення, поточний
обліковий запис, поточний маршрут і стан, який потрібен далеким компонентам. Спільна ознака така: значення потрібне
компонентам у різних частинах дерева.

## Контекст і рецепт

Практика цього курсу йде за рецептом книжки How to Design Programs: спершу опис даних, потім приклади, потім функція.
Контекст цьому не заважає, бо він лише доставляє значення. Опис даних тут є типом `Unit`. Перетворення числа на рядок
є окремою чистою функцією, яку можна перевірити звичайним викликом без React:

Частина файла `spa/src/lab/f1-d14/format.ts`, окремо не запускається:

```ts
export function formatTemperature(celsius: number, unit: Unit): string {
  return unit === 'C' ? `${celsius}°C` : `${Math.round((celsius * 9) / 5 + 32)}°F`
}
```

Приклади проходять обидва варіанти типу й межу, де дві шкали збігаються: `(20, 'C')` дає `20°C`, `(20, 'F')` дає
`68°F`, `(0, 'F')` дає `32°F`, а `(-40, 'F')` дає `-40°F`. Те саме стосується редюсера. Компоненти стають тонкими:
вони лише беруть значення з контексту й викликають чисту функцію.

## Типові хибні уявлення

**«Контекст є менеджером стану».** Він нічого не зберігає й не змінює. Дані лежать у `useState` чи `useReducer`, а
контекст лише робить їх видимими внизу.

**«Коли контекст змінюється, перемальовуються всі, хто всередині провайдера».** Через контекст React викликає лише тих,
хто його читає. Якщо викликано всіх, причина майже завжди в батьку: стан лежить у компоненті, який написав усю розмітку.
Варіанти A і Б із частини 2 показують різницю на одному дереві.

**«Я взяв лише одне поле через деструктуризацію, тому зміна іншого поля мене не торкнеться».** Деструктуризація є
звичайним читанням змінної вже після того, як `useContext` повернув увесь об'єкт. React нічого про неї не знає.

**«`memo` захистить від зайвих рендерів контексту».** `memo` пропускає виклик через незмінні пропси, але компонент,
який читає контекст, усе одно отримує нове значення. Заміри й довідник кажуть про це однаково.

**«Значення за замовчуванням врятує, якщо `value` виявився `undefined`».** Воно працює, лише коли над компонентом
немає жодного провайдера. Провайдер із `undefined` дає `undefined`.

**«`useContext` бачить провайдер, який компонент сам повертає».** Пошук іде лише вгору, а власний провайдер стоїть
нижче.

**«Контекст є глобальною змінною зручнішого вигляду».** Значення залежить від місця в дереві. Два провайдери дають
двом гілкам різні значення, і саме цим користується нитка коментарів із рівнями в частині 1.

**«Рамка підсвічування доводить, що цей компонент викликано й документ змінився».** Рамка стоїть на елементі й може
належати виклику батька чи обгортки, а зміна документа тут взагалі ні до чого.

## Як це проявиться далі в React

Номери днів у цьому переліку рахуються від початку фази 1, а де названо іншу фазу, то від початку тієї фази.

- **День 15, ref.** Контекст не підходить для значення, зміна якого не повинна запускати рендер. Для такого значення
  існує ref, який ви вивчите наступного дня.
- **Дні 16–19, ефекти.** React порівнює залежності ефекту через `Object.is`, тому об'єкт із контексту, створений
  заново, запускатиме ефект щоразу. Стабільна функція `dispatch` такої проблеми не створює.
- **Фаза 2, день 1, профайлер.** Він покаже кожен коміт і компоненти, які під час нього рендерились, тому там ви
  перевірите висновки сьогоднішнього дня точно, а не за рамками.
- **Фаза 2, день 4, мемоізація.** `memo` і `useMemo` стануть там окремою темою, а новий об'єкт у `value` буде одним із
  випадків, на яких варто робити замір.
- **Фаза 3, дні 1–3, маршрути й серверний стан.** Сторінка документації каже, що більшість маршрутизаторів зберігає
  поточний маршрут у контексті. Провайдери бібліотек, які ви поставите, працюють за тим самим механізмом, який ви
  знаєте сьогодні.
- **Фаза 3, день 7, стор поза React, і день 11, глобальний стан.** Там ви отримаєте те, чого бракує контексту:
  компонент викликається лише тоді, коли змінилася потрібна йому частина даних.

## Перевірте себе

**1. Компонент `DayCard` приймає пропс `unit` лише для того, щоб передати його глибше. Який запис спершу варто
спробувати, перш ніж брати контекст?**

<details><summary>Відповідь</summary>

Спершу варто спробувати передавання розмітки через `children`: компонент, який знає про дані, сам вставляє потрібну
дитину, а проміжний компонент про дані не знає. Контекст потрібен, якщо значення потрібне багатьом компонентам у
різних гілках і цей запис не допомагає.

</details>

**2. Контекст створено так: `createContext<Unit>('C')`. Що поверне `useContext` у трьох випадках: провайдера немає,
над компонентом стоїть `<UnitContext value="F">`, над компонентом стоїть провайдер зі значенням `undefined`?**

<details><summary>Відповідь</summary>

Відповідно `'C'`, `'F'` і `undefined`. Значення за замовчуванням працює лише тоді, коли провайдера немає зовсім.

</details>

**3. Компонент повертає `<UnitContext value="F"><p>{unit}</p></UnitContext>`, а змінну `unit` він прочитав через
`useContext` вище в тому самому тілі. Що покаже абзац, якщо над компонентом провайдера немає?**

<details><summary>Відповідь</summary>

Значення за замовчуванням, тобто `C`. Компонент читає контекст над собою, а провайдер, який він сам повертає, стоїть
нижче. Значення `F` отримають лише компоненти, які стоять усередині цього провайдера й самі викликають `useContext`.

</details>

**4. Стан одиниці лежить у `App`, а `App` прямо в своїй розмітці пише `<Forecast />`, який контексту не читає. Чи
викличе React компонент `Forecast` після зміни одиниці? А якщо стан перенести в `UnitProvider`, який приймає
`children`?**

<details><summary>Відповідь</summary>

У першому випадку так: викликано `App`, а рендер іде вниз по дереву. У другому випадку ні: викликано `UnitProvider`, а
`children` є тим самим описом розмітки, бо `App` не викликали. React викличе лише тих, хто читає змінений контекст.

</details>

**5. Провайдер пише `<UnitValueContext value={{ unit, setUnit }}>`. Батько провайдера перемалювався з іншої причини, а
`unit` той самий. Чи викличе React тих, хто читає цей контекст, і чому?**

<details><summary>Відповідь</summary>

Так. Запис створює новий об'єкт при кожному виклику, а `Object.is` порівнює посилання, а не вміст. Допомагає `useMemo`
або розділення на два контексти зі значеннями, які не створюються заново.

</details>

**6. Навіщо `dispatch` лежить в окремому контексті, якщо можна покласти `{ items, dispatch }` в один?**

<details><summary>Відповідь</summary>

Функція `dispatch` завжди та сама, тому компонент, який лише надсилає дії, не викликається при зміні стану. У замірі
лічильник `AddButton` лишився на одиниці. З одним контекстом цей компонент читав би весь об'єкт і викликався б при
кожній зміні кошика.

</details>

**7. У варіанті з обгорткою ви бачите рамку навколо `footer`, хоча `Footer` контексту не читає. Чи доводить вона, що
`Footer` викликано? Як це перевірити?**

<details><summary>Відповідь</summary>

Ні. За кодом розширення рамка стоїть на найближчих елементах під компонентом, якого викликано, а обгортка не має
власного елемента. Перевірити можна викликом `console.log` у тілі `Footer`: якщо журнал мовчить, компонент не
викликано. Точно те саме покаже Profiler.

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| контекст | спосіб зробити значення доступним усім компонентам усередині, без пропсів на кожному рівні |
| провайдер | компонент `<MyContext value={...}>`, який дає значення всім усередині себе |
| значення за замовчуванням | аргумент `createContext`; працює, лише коли над компонентом немає провайдера |
| прокидання пропсів, prop drilling | передавання пропса крізь компоненти, які ним не користуються |
| менеджер стану | інструмент, який сам зберігає дані й керує їхніми змінами; контекст ним не є |
| перемалювати компонент | викликати функцію компонента знову, тобто зробити рендер |
| вибіркова підписка | можливість реагувати лише на зміну одного поля; у контексті її немає |
| власний хук | функція, назва якої починається з `use` і яка всередині викликає інші хуки |
| редюсер | чиста функція, яка отримує стан і дію, а повертає новий стан |
| `dispatch` | функція, яка надсилає дію в редюсер; лишається тією самою між рендерами |

## Що читати далі

- [Розбір читання до цього дня](../reading/f1-d14-reading.md): що саме написано в матеріалах дня й де що шукати.
- Passing Data Deeply with Context і Scaling Up with Reducer and Context: дві глави React, які ви читаєте сьогодні.
- useContext: довідник із застереженнями про `Object.is`, `memo` і власний провайдер, а також із розділом про об'єкти
  в значенні.
- createContext: довідник про сам об'єкт контексту.
- React Developer Tools: де взяти розширення.
- Код підсвічування в репозиторії React: якщо хочете самі перевірити, як розширення малює рамки.

---

Лекцію написано для цього курсу. Вона спирається на документацію React і вихідний код React Developer Tools, а також
коротко згадує рецепт із книжки How to Design Programs. Усе переказано своїми словами, а права на ці тексти належать
їхнім авторам.
