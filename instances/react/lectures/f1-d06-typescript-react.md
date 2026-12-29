# Лекція. Фаза 1, день 6. TypeScript у React

Основи TypeScript ви вивчили у фазі 0, а компоненти вчитеся писати зараз. Ця лекція з'єднує одне з другим: для кожного
місця компонента вона каже, який тип там потрібен, звідки він береться, коли компілятор виведе його сам і що означає
його повідомлення про помилку. Скільки займає кожна частина, сказано в розділі «Як читати цю лекцію».

Типи перевірено компілятором `tsc` версії 6.0 із пакетом `@types/react` версії 19.3 і тим самим файлом
`tsconfig.app.json`, що й у проєкті. Рядка `strict` у цьому файлі немає, але суворий режим діє, бо TypeScript 6.0
вмикає його сам. Це видно з помилки `TS7006` у частині 2, розділ «Коли тип пишуть, а коли ні». Вивід під прикладами
справжній. Код, який мав працювати, запущено на React 19.3 у Vitest під jsdom, тобто в імітації браузера всередині
Node. У справжньому браузері, Chromium без вікна, перевірено приклади про `target` і `currentTarget` і форму з
покрокового прикладу: справжнє клацання й набір тексту дали там той самий результат.

Застереження про версію компілятора: у перших лекціях про TypeScript команда `tsc` мала версію 7, а в проєкті `spa`
вона має версію 6.0. Це вимушене обмеження через ESLint. ESLint читає файли TypeScript через пакет
`typescript-eslint`, а цей пакет у версії 8.72 працює лише з TypeScript, нижчим за 6.1. Тому версію TypeScript у `spa`
закріплено на 6.0. Коли `typescript-eslint` запрацює з TypeScript 7, обмеження можна буде зняти.

**Після лекції ви зможете пояснити:**

- чому тест проходить, коли проп має неправильний тип, і яка команда це ловить;
- як описати пропси, включно з функцією-пропом і пропсами звичайного тега;
- чим `React.ReactNode` відрізняється від `React.ReactElement`;
- чи однаково компілятор перевіряє винесений обробник і обробник, написаний прямо в атрибуті, і чим `target`
  відрізняється від `currentTarget`;
- який тип отримує стан після `useState(null)` і як читати дивне повідомлення, яке `tsc` про нього друкує;
- як описати посилання на елемент, дії редюсера й контекст без значення за замовчуванням;
- що робить `@ts-expect-error` і чому пошук слова `any` входить у перевірку дня.

Посилання, редюсер і контекст докладно вивчають пізніші дні. Сьогодні потрібно лише те, що стосується їхніх типів, і
лекція скаже кожного разу, де шукати решту. Номери днів у цій лекції рахуються в межах цієї фази, тому «день 7» — це
завтрашній день.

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
| 1 | Пропси й вкладений вміст | книжка на сто сторінок; дві команди перевірки; опис пропсів; проп-функція; пропси звичайного тега; `children` і `ReactNode`; вузький тип `ReactElement`; `React.` без імпорту | 30 хвилин | описати пропси й вкладений вміст і прочитати перший рядок повідомлення `tsc` |
| 2 | Події й стан | коли тип події пишуть, а коли ні; `target` і `currentTarget`; подія відправлення форми; пастка з назвою без `React.`; тип стану; дивне повідомлення `tsc` про стан | 20 хвилин | типізувати обробник і стан і пояснити, звідки взялася кожна помилка |
| 3 | Посилання, редюсер, контекст і перевірка типів | `useRef`; дії редюсера; контекст без значення за замовчуванням; знак оклику; покроковий приклад із формою; рецепт; `@ts-expect-error`; пошук `any`; запитання за всю лекцію | 30 хвилин | описати посилання, редюсер і контекст і написати приклади, які перевіряють самі типи |

**Разом на всю лекцію:** 80 хвилин.

## Частина 1 з 3. Пропси й вкладений вміст

Ця частина починає з картки книжки, у якої тест зелений, а на екрані `NaN`. Ви побачите, чим перевірка типів
відрізняється від запуску, як описати пропси, функцію-проп і вкладений вміст і як читати повідомлення `tsc`.

## Книжка на сто сторінок

Ви робите каталог бібліотеки. Кожен приклад цієї лекції лежить в окремому файлі в теці `spa/src/lab/f1-d06/`. Файл, ім'я
якого закінчується на `.test.tsx`, запускає Vitest, а над ним стоїть команда, яку виконують із теки `spa`. Прапорець
`--disable-console-intercept` у кінці команди просить Vitest друкувати кожен `console.log` одразу, без службового
заголовка над ним. Інші файли лише перевіряє `tsc`, і під ними стоїть вивід цієї перевірки.

Більшість файлів лекції навмисно містить помилки типів, бо саме ці помилки й є темою дня. Тому `tsc`, коли перевіряє
весь `spa/src`, знайде їх і в цій теці. А практика кожної частини обіцяє, що `tsc` наприкінці не надрукує нічого. Тому
в кожній частині, коли ви закінчили з лекцією й розбором читання й переходите до практики, видаліть теку
`spa/src/lab/f1-d06/`. У наступній частині ви створите її знову, бо приклади однієї частини не потребують файлів з
іншої. Практика дня лежить в іншій теці, `spa/src/lessons/f1-d06/`, і від цього не постраждає.

Ось компонент картки книжки й виклик, який написав колега:

Файл `spa/src/lab/f1-d06/book-card.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d06/book-card.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Цей коментар просить Vitest створити імітацію браузера, бо без документа компонент показати ніде.
import { render } from '@testing-library/react'
import { test } from 'vitest'

function BookCard({ title, pages }: { title: string; pages: number }) {
  return <p>{title}, {pages * 2}</p>
}

test('картка книжки', () => {
  // render показує компонент у документі й повертає container, вузол-обгортку навколо нього.
  const { container } = render(<BookCard title="Кобзар" pages="сто" />)
  console.log(container.innerHTML)
})
```

Запуск друкує:

```text
<p>Кобзар, NaN</p>
```

Vitest запускає цей код і не скаржиться, тест зелений, а на екрані стоїть `NaN`. Це значення, назва якого означає «не
число», дав рядок `pages * 2`, бо слово «сто» неможливо помножити на два. Це той самий поділ, який пояснювала
лекція «TypeScript: основи»: перевірка типів і запуск коду є двома окремими діями. Vitest перед запуском просто
викидає типи й виконує JavaScript, тому він не бачить, що рядок прийшов замість числа. `tsc` нічого не запускає, але
цей рядок не пропустить. Команда `npx tsc --noEmit -p tsconfig.app.json` друкує:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/book-card.test.tsx(12,57): error TS2322: Type 'string' is not assignable to type 'number'.
```

Перед словом `error` команда друкує шлях до файла, а в дужках номер рядка й номер символу, де компілятор знайшов
помилку. Тут це рядок 12, де стоїть виклик `render`, і символ 57, де починається `pages="сто"`. Код `TS2322` є номером
повідомлення, за яким його легко знайти в пошуку. Довге повідомлення займає кілька рядків. Тут і далі лекція показує
лише перший рядок кожного повідомлення. Команда перевіряє весь проєкт, тому з її виводу лекція бере лише рядки про
файл прикладу.

Тому в цьому дні команд дві, і жодна не замінює іншу. У практиці цієї частини ви побачите це самі: із заготовкою без
типів усі приклади проходять, бо код працює, а `tsc` при цьому друкує вісім помилок.

Типи в React потрібні в кількох місцях, і в кожному свої правила. Ось усе, про що йтиметься далі.

| Місце в компоненті | Хто пише тип | Головний тип |
|--------------------|--------------|--------------|
| пропси | ви | ваш `type` або `interface` |
| вкладений вміст | ви | `React.ReactNode` |
| обробник події | залежить від того, де написано обробник: про це частина 2 | `React.ChangeEvent<HTMLInputElement>` і подібні |
| стан | залежить від початкового значення: про це теж частина 2 | параметр типу в `useState<...>(...)` |
| посилання на елемент | ви | `useRef<HTMLInputElement>(null)` |
| дії редюсера | ви | розрізнюване об'єднання |
| контекст | ви | `createContext<T \| null>(null)` |

## Пропси

Найпростіший спосіб описати пропси ви вже бачили. Коли полів більше двох, тип зручно винести й дати йому назву:

Файл `spa/src/lab/f1-d06/book-card-calls.tsx`:

```tsx
type BookCardProps = { title: string; pages: number; rare?: boolean }

export function BookCard({ title, pages, rare = false }: BookCardProps) {
  return <p>{title}, {pages} с.{rare && ' Рідкісна'}</p>
}

// Чотири неправильні виклики: tsc має сказати про кожен.
export const extra = <BookCard title="Кобзар" pages={320} author="Шевченко" />
export const typo = <BookCard titel="Кобзар" pages={320} />
export const text = <BookCard title="Кобзар" pages="320" />
export const missing = <BookCard title="Кобзар" />

// Правильний виклик із ключем: key дозволено кожному компоненту.
export const withKey = <BookCard key="1" title="Кобзар" pages={320} />
```

Замість `type` можна написати `interface BookCardProps { ... }`. Документація React приймає обидва варіанти, і для
пропсів різниці немає. Беріть той, що вже вживається в проєкті.

Тепер компілятор перевіряє кожне місце, де стоїть цей тег. Ось що `tsc` друкує про цей файл:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/book-card-calls.tsx(8,59): error TS2322: Type '{ title: string; pages: number; author: string; }' is not assignable to type 'IntrinsicAttributes & BookCardProps'.
src/lab/f1-d06/book-card-calls.tsx(9,31): error TS2322: Type '{ titel: string; pages: number; }' is not assignable to type 'IntrinsicAttributes & BookCardProps'.
src/lab/f1-d06/book-card-calls.tsx(10,46): error TS2322: Type 'string' is not assignable to type 'number'.
src/lab/f1-d06/book-card-calls.tsx(11,25): error TS2741: Property 'pages' is missing in type '{ title: string; }' but required in type 'BookCardProps'.
```

Компілятор надрукував чотири помилки для рядків 8, 9, 10 і 11, тобто для чотирьох неправильних викликів. Про рядок 14
з ключем він нічого не сказав. Ті самі виклики коротко в таблиці:

| Виклик | Що сказав `tsc` | Що це означає |
|--------|-----------------|---------------|
| `<BookCard title="Кобзар" pages={320} author="Шевченко" />` | `TS2322: Type '{ title: string; pages: number; author: string; }' is not assignable to type 'IntrinsicAttributes & BookCardProps'` | такого пропа в описі немає |
| `<BookCard titel="Кобзар" pages={320} />` | те саме, а в другому рядку повідомлення `Did you mean 'title'?` | компілятор бачить, що це описка |
| `<BookCard title="Кобзар" pages="320" />` | `TS2322: Type 'string' is not assignable to type 'number'` | тип поля не збігається |
| `<BookCard title="Кобзар" />` | `TS2741: Property 'pages' is missing` | обов'язкове поле відсутнє |

**`IntrinsicAttributes`** є службовим типом із пропсами, які дозволені кожному компоненту. Там є `key`, тому запис
`<BookCard key="1" title="Кобзар" pages={320} />` компілюється, хоча в `BookCardProps` поля `key` немає.

Знак `?` у `rare?: boolean` робить проп необов'язковим. Запасне значення `rare = false` ви вже знаєте з лекції «Пропси
й умовний рендер». Без нього `rare` всередині функції мав би тип `boolean | undefined`.

### Проп-функція

Батько часто передає дитині функцію, щоб дитина могла щось йому повідомити. Її тип записують так само, як тип
будь-якої функції:

Файл `spa/src/lab/f1-d06/toggle-calls.tsx`:

```tsx
function Toggle({ onDone }: { onDone: (id: number) => void }) {
  return <button onClick={() => onDone(1)} />
}

export const returnsNumber = <Toggle onDone={(id) => id * 2} />
export const ignoresArgument = <Toggle onDone={() => {}} />
export const wrongType = <Toggle onDone={(id: string) => id} />
```

Запис `(id: number) => void` означає: функція, яка отримує число, а її результат нікого не цікавить. Файл містить три
можливі виклики цього компонента, а `tsc` друкує помилку лише про третій:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/toggle-calls.tsx(7,34): error TS2322: Type '(id: string) => string' is not assignable to type '(id: number) => void'.
```

Ті самі виклики в таблиці:

| Виклик | Результат перевірки | Чому |
|--------|---------------------|------|
| `<Toggle onDone={(id) => id * 2} />` | компілюється | результат ігнорують, тому повернути число не заборонено, а тип `id` виведено з опису |
| `<Toggle onDone={() => {}} />` | компілюється | функція може не використовувати аргумент |
| `<Toggle onDone={(id: string) => id} />` | `TS2322`, а в третьому рядку повідомлення `Type 'number' is not assignable to type 'string'` | функція батька чекає рядок, а `Toggle` передасть їй число |

Другий рядок дивує лише спочатку. Так само `[1, 2].map(() => 0)` працює, хоча `map` передає три аргументи.

### Пропси звичайного тега

Компонент часто є тонкою обгорткою над тегом HTML і має приймати все, що приймає цей тег. Лекція «Пропси й умовний
рендер» показувала, як передати все далі через `{...props}`. Тип для цього теж є: `React.ComponentProps<'button'>`
описує всі пропси тега `<button>`, а знак `&` додає до них ваші.

Файл `spa/src/lab/f1-d06/busy-button.tsx`:

```tsx
function BusyButton(props: React.ComponentProps<'button'> & { busy: boolean }) {
  const { busy, ...rest } = props
  return <button {...rest} disabled={busy || rest.disabled} />
}

export const ok = <BusyButton busy onClick={() => {}} type="submit" />
export const link = <BusyButton busy href="/x" />
export const style = <p style={{ colour: 'red' }} />
```

Ось що `tsc` друкує про цей файл:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/busy-button.tsx(7,38): error TS2322: Type '{ busy: true; href: string; }' is not assignable to type 'IntrinsicAttributes & ClassAttributes<HTMLButtonElement> & ButtonHTMLAttributes<HTMLButtonElement> & { ...; }'.
src/lab/f1-d06/busy-button.tsx(8,34): error TS2561: Object literal may only specify known properties, but 'colour' does not exist in type 'Properties<string | number, string & {}>'. Did you mean to write 'color'?
```

Перший виклик компілюється, бо `onClick` і `type` є пропсами кнопки. Другий дає `TS2322`, бо `href` належить
посиланню, а не кнопці. Так само `React.CSSProperties` описує об'єкт для пропа `style`, і запис `<p style={{ colour:
'red' }} />` дає `TS2561` з підказкою `Did you mean to write 'color'?`. Рядки виводу показують ці дві помилки в рядках 7
і 8 файла, а про рядок 6 компілятор мовчить.

На роботі ви ще побачите запис `const Card: React.FC<CardProps> = ...`. Сторінка `Using TypeScript` його не
використовує, і нічого нового він не дає: це той самий опис пропсів, записаний інакше. У нього теж немає неявного
`children`, і компілятор не пропустить такий виклик:

Файл `spa/src/lab/f1-d06/fc-children.tsx`:

```tsx
const Fc: React.FC<{ title: string }> = ({ title }) => <h2>{title}</h2>

export const withText = <Fc title="x">текст</Fc>
```

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/fc-children.tsx(3,26): error TS2322: Type '{ children: string; title: string; }' is not assignable to type 'IntrinsicAttributes & { title: string; }'.
```

Текст між тегами стає пропом `children`, тому компілятор показує це поле в переданому об'єкті. В описі пропсів такого
поля немає, і в цьому полягає помилка. Отже, якщо компонент приймає вкладений вміст, оголосіть `children` у типі самі.

## Вкладений вміст: `children`

Лекція «Пропси й умовний рендер» обіцяла докладніше розібрати тип `ReactNode`. Ось його визначення з пакета
`@types/react`, скорочене до того, що вам потрібно:

Уривок, окремо не запускається:

```ts
type ReactNode =
  | ReactElement
  | string
  | number
  | bigint
  | Iterable<ReactNode>
  | ReactPortal
  | boolean
  | null
  | undefined
  | Promise<AwaitedReactNode>
```

Отже, **`ReactNode`** є об'єднанням усього, що React уміє показати. **`ReactElement`** тут означає результат одного
тега, а `Iterable<ReactNode>` означає масив чи інший перебирний набір таких самих значень. `ReactPortal` і `Promise`
ви зустрінете пізно, і зараз вони неважливі.

Подивимося на компонент `Shelf`, у якого проп `children` має цей тип:

Файл `spa/src/lab/f1-d06/shelf-calls.tsx`:

```tsx
function Shelf({ children }: { children: React.ReactNode }) {
  return <section>{children}</section>
}

// Ці чотири виклики компілюються.
export const text = <Shelf>текст</Shelf>
export const number = <Shelf>{7}</Shelf>
export const empty = <Shelf>{null}{false}{undefined}</Shelf>
export const list = <Shelf>{['x', 'y']}</Shelf>

// А про ці чотири tsc скаже.
export const none = <Shelf />
export const object = <Shelf>{{ title: 'Кобзар' }}</Shelf>
export const date = <Shelf>{new Date()}</Shelf>
export const func = <Shelf>{() => 'x'}</Shelf>
```

Файл містить вісім викликів цього компонента. Про перші чотири `tsc` мовчить, а про решту друкує:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/shelf-calls.tsx(12,22): error TS2741: Property 'children' is missing in type '{}' but required in type '{ children: ReactNode; }'.
src/lab/f1-d06/shelf-calls.tsx(13,33): error TS2353: Object literal may only specify known properties, and 'title' does not exist in type 'ReactElement<unknown, string | JSXElementConstructor<any>> | Iterable<ReactNode> | ReactPortal | Promise<...>'.
src/lab/f1-d06/shelf-calls.tsx(14,28): error TS2322: Type 'Date' is not assignable to type 'ReactNode'.
src/lab/f1-d06/shelf-calls.tsx(15,29): error TS2322: Type '() => string' is not assignable to type 'ReactNode'.
```

Ті самі виклики в таблиці:

| Виклик | Результат `tsc` |
|--------|-----------------|
| `<Shelf>текст</Shelf>` | компілюється |
| `<Shelf>{7}</Shelf>` | компілюється |
| `<Shelf>{null}{false}{undefined}</Shelf>` | компілюється |
| `<Shelf>{['x', 'y']}</Shelf>` | компілюється |
| `<Shelf />` | `TS2741`, бо поле `children` обов'язкове |
| `<Shelf>{{ title: 'Кобзар' }}</Shelf>` | `TS2353`, бо об'єкт не входить в об'єднання |
| `<Shelf>{new Date()}</Shelf>` | `TS2322: Type 'Date' is not assignable to type 'ReactNode'` |
| `<Shelf>{() => 'x'}</Shelf>` | `TS2322: Type '() => string' is not assignable to type 'ReactNode'` |

Рядок з об'єктом важливий, бо `tsc` тут рятує від справжньої помилки під час роботи. Vitest на типи не дивиться, тому
він цей виклик виконає. Коментар `// @ts-expect-error` над викликом просить `tsc` не друкувати вже відому помилку ще
раз, а як він працює, пояснює розділ «Приклади для компілятора» у частині 3:

Файл `spa/src/lab/f1-d06/shelf-object.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d06/shelf-object.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Shelf({ children }: { children: React.ReactNode }) {
  return <section>{children}</section>
}

test('об\'єкт замість вмісту', () => {
  try {
    // @ts-expect-error tsc цього виклику не пропускає, а Vitest його виконає
    render(<Shelf>{{ title: 'Кобзар' }}</Shelf>)
  } catch (error) {
    // React не вміє показати об'єкт і кидає помилку, а тест друкує її текст.
    console.log(String(error))
  }
})
```

```text
Error: Objects are not valid as a React child (found: object with keys {title}). If you meant to render a collection of children, use an array instead.
```

Слова `keys {title}` називають поля об'єкта, який React отримав замість вмісту. Отже, коли ви побачите таке
повідомлення, шукайте у фігурних дужках JSX цілий об'єкт і показуйте одне його поле.

Значення, які тип дозволяє, не всі щось показують. Лекція «JSX» уже пояснювала, що `null`, `undefined`, `true` і
`false` на екрані не видно, а число нуль видно. Запуск це підтверджує:

Файл `spa/src/lab/f1-d06/shelf-values.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d06/shelf-values.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Shelf({ children }: { children: React.ReactNode }) {
  return <section>{children}</section>
}

test('що з дозволених значень видно', () => {
  const { container } = render(<Shelf>{null}{false}{undefined}{true}{0}{''}</Shelf>)
  console.log(container.innerHTML)
})
```

```text
<section>0</section>
```

Із шести значень у документі лишився тільки нуль, а порожній рядок, як і чотири інші значення, нічого не додав. Отже,
компілятор пропускає всі ці значення, а що з них видно на екрані, треба знати самому.

Якщо `children` не обов'язковий, пишуть `children?: React.ReactNode`, і тоді `<Shelf />` компілюється.

### Вузький тип `ReactElement`

Другий шлях, який описує документація, є `children: React.ReactElement`. Він приймає лише один елемент. Ось компонент
`OneOnly` з таким типом:

Файл `spa/src/lab/f1-d06/one-only.tsx`:

```tsx
function OneOnly({ children }: { children: React.ReactElement }) {
  return <section>{children}</section>
}

export const one = <OneOnly><div /></OneOnly>
export const text = <OneOnly>текст</OneOnly>
export const two = <OneOnly><div /><div /></OneOnly>
export const nothing = <OneOnly>{null}</OneOnly>

// Старий запис без React. перед JSX.
export const node: JSX.Element = <div />
```

Файл містить чотири виклики цього компонента, а в останньому рядку ще й старий запис типу, про який ідеться трохи
нижче. Ось що `tsc` друкує про цей файл:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/one-only.tsx(6,30): error TS2747: 'OneOnly' components don't accept text as child elements. Text in JSX has the type 'string', but the expected type of 'children' is 'ReactElement<unknown, string | JSXElementConstructor<any>>'.
src/lab/f1-d06/one-only.tsx(7,21): error TS2746: This JSX tag's 'children' prop expects a single child of type 'ReactElement<unknown, string | JSXElementConstructor<any>>', but multiple children were provided.
src/lab/f1-d06/one-only.tsx(8,33): error TS2322: Type 'null' is not assignable to type 'ReactElement<unknown, string | JSXElementConstructor<any>>'.
src/lab/f1-d06/one-only.tsx(11,20): error TS2503: Cannot find namespace 'JSX'.
```

Ті самі виклики в таблиці:

| Виклик | Результат `tsc` |
|--------|-----------------|
| `<OneOnly><div /></OneOnly>` | компілюється |
| `<OneOnly>текст</OneOnly>` | `TS2747`: компонент не приймає текст |
| `<OneOnly><div /><div /></OneOnly>` | `TS2746`: очікується одна дитина, а передано кілька |
| `<OneOnly>{null}</OneOnly>` | `TS2322`: `null` не є елементом |

Беріть цей тип лише тоді, коли компонент справді працює з одним елементом. Обгортка, яка просто показує вміст, не
повинна диктувати, що в неї вкладають, тому там потрібен `ReactNode`.

Є межа, про яку документація каже окремо: TypeScript не вміє вимагати елемент певного тега. Написати, що компонент
приймає лише `<li>`, неможливо, бо тип результату будь-якого тега однаковий.

Старий запис `const node: JSX.Element = <div />` тепер дає `TS2503: Cannot find namespace 'JSX'`, бо у `@types/react`
19 глобального простору імен немає. Якщо він потрібен, пишуть `React.JSX.Element`.

### Звідки береться `React.` без імпорту

Ви побачите в заготовці `React.ReactNode` у файлі без рядка `import React`. Пакет оголошує `React` як глобальну назву,
і для **типів** її можна вживати будь-де. Для значень це не працює. Ось файл, який без імпорту викликає
`React.useState(0)`, а під ним вивід `tsc`:

Файл `spa/src/lab/f1-d06/react-global.tsx`:

```tsx
// У цьому файлі немає рядка import React.
export function useCounter() {
  return React.useState(0)
}
```

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/react-global.tsx(3,10): error TS2686: 'React' refers to a UMD global, but the current file is a module. Consider adding an import instead.
```

Другий спосіб теж правильний: `import type { ReactNode } from 'react'`. Лекція «TypeScript: дженерики» імпортувала цей
тип так само, лише в одному рядку з `useState`.

## Що винести з частини 1

- Vitest викидає типи й запускає код, а `tsc` перевіряє типи й нічого не запускає, тому потрібні обидві команди.
- Пропси описують типом. Зайвий проп, описка, неправильний тип і відсутнє поле дають помилку в місці виклику.
- Проп-функцію описують записом `(id: number) => void`. Функція батька може не вживати аргумент і може повертати
  будь-що.
- `React.ComponentProps<'button'>` дає всі пропси тега, а `React.FC` нічого нового не дає й неявного `children` не
  має.
- `React.ReactNode` приймає все, що React уміє показати, а `React.ReactElement` лише один елемент.
- Глобальну назву `React` без імпорту можна вживати лише для типів.

## Зупинка після частини 1: перевірте себе

**1. Що означають числа `(12,57)` у рядку `book-card.test.tsx(12,57): error TS2322: ...`?**

<details><summary>Відповідь</summary>

Це номер рядка й номер символу в цьому рядку, де компілятор знайшов помилку. Рядок 12 містить виклик `render`, а з
символу 57 починається `pages="сто"`.

</details>

**2. Чому `<BookCard key="1" title="Кобзар" pages={320} />` компілюється, хоча в `BookCardProps` поля `key` немає?**

<details><summary>Відповідь</summary>

Компілятор перевіряє тег за типом `IntrinsicAttributes & BookCardProps`. Службовий тип `IntrinsicAttributes` містить
пропси, дозволені кожному компоненту, і `key` серед них.

</details>

**3. Опис каже `onDone: (id: number) => void`. Чому `<Toggle onDone={() => {}} />` компілюється?**

<details><summary>Відповідь</summary>

Функція може не вживати аргумент, який їй передадуть. Так само `[1, 2].map(() => 0)` працює, хоча `map` передає три
аргументи. Помилкою був би лише параметр іншого типу, наприклад `(id: string) => id`.

</details>

## Частина 2 з 3. Події й стан

Перша частина показала, як описати пропси й вкладений вміст і чому потрібні дві команди. Ця частина розбирає типи
подій і стану: де компілятор виводить тип сам, а де ви мусите написати його явно.

## Події

Лекція «DOM і події» пояснювала, що браузер передає обробнику об'єкт події. React загортає цей об'єкт у власний.
Докладно обробники вивчає день 7 цієї фази, а для типів досить знати, що на кожну подію є свій тип у `React`:
`React.ChangeEvent`, `React.MouseEvent`, `React.KeyboardEvent` тощо.

### Коли тип пишуть, а коли ні

Коли стрілка стоїть прямо в атрибуті, компілятор знає, яка подія прийде, бо атрибут `onChange` тега `<input>` має
оголошений тип. Це називають виведенням за контекстом. Компілятор знає й тип `e.target`, тому `e.target.value` є
рядком:

Файл `spa/src/lab/f1-d06/code-input.tsx`:

```tsx
import { useState } from 'react'

export function CodeInput() {
  const [code, setCode] = useState('')
  return <input value={code} onChange={(e) => setCode(e.target.value)} />
}
```

Винесена функція оголошена окремо, і в момент оголошення компілятор ще не знає, куди її передадуть. Тому без типу в
суворому режимі буде помилка `TS7006`. Сам атрибут нічого не підказує, бо він стоїть в іншому місці коду. Ось такий
файл і вивід `tsc` для нього:

Файл `spa/src/lab/f1-d06/handle-code-any.tsx`:

```tsx
import { useState } from 'react'

export function CodeInput() {
  const [code, setCode] = useState('')
  function handleCode(e) {
    setCode(e.target.value)
  }
  return <input value={code} onChange={handleCode} />
}
```

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/handle-code-any.tsx(5,23): error TS7006: Parameter 'e' implicitly has an 'any' type.
```

Повідомлення каже, що параметр `e` отримав тип `any` неявно, тобто без вашого слова. Суворий режим це забороняє. З
типом параметра той самий обробник компілюється. Файл нижче містить ще й тег `<select>`, до якого ми повернемося за
мить:

Файл `spa/src/lab/f1-d06/handle-code.tsx`:

```tsx
import { useState } from 'react'

export function CodeInput() {
  const [code, setCode] = useState('')
  function handleCode(e: React.ChangeEvent<HTMLInputElement>) {
    setCode(e.target.value)
  }
  return (
    <>
      <input value={code} onChange={handleCode} />
      <select onChange={handleCode} />
    </>
  )
}
```

Параметр у кутових дужках називає тег, на якому стоїть обробник. Від нього залежить, які поля доступні: у
`HTMLInputElement` поле `value` є. Цей самий обробник не підійде до тега `<select>`. Для рядка `<select
onChange={handleCode} />` у файлі вище `tsc` друкує:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/handle-code.tsx(11,15): error TS2322: Type '(e: ChangeEvent<HTMLInputElement, Element>) => void' is not assignable to type 'ChangeEventHandler<HTMLSelectElement, HTMLSelectElement>'.
```

Ліва частина повідомлення описує ваш обробник, який чекає подію поля вводу. Права частина описує те, що надішле тег
`<select>`. Отже, на кожен тег потрібен обробник зі своїм параметром у кутових дужках.

Якщо ви не пам'ятаєте назву типу, напишіть обробник стрілкою в атрибуті й наведіть курсор на `e` у редакторі.
Документація радить саме так. Це підказка редактора, і запуском ми її не перевіряли.

Весь обробник теж можна описати одним типом, і тоді тип параметра виводиться сам:

Файл `spa/src/lab/f1-d06/handler-type.tsx`:

```tsx
import { useState } from 'react'

export function CodeInput() {
  const [code, setCode] = useState('')
  const handleCode: React.ChangeEventHandler<HTMLInputElement> = (e) => setCode(e.target.value)
  return <input value={code} onChange={handleCode} />
}
```

### `target` і `currentTarget`

Лекція «DOM і події» показала, що `target` є вузлом, на якому подія виникла, а обробник може стояти вище. Для цього є
друге поле: `currentTarget` є вузлом, на якому стоїть обробник. Подивимося, як це описано в типах. Файл нижче лише
оголошує обробник, і `tsc` перевіряє обидва його рядки:

Файл `spa/src/lab/f1-d06/target-type.tsx`:

```tsx
export function handleClick(e: React.MouseEvent<HTMLButtonElement>) {
  console.log(e.currentTarget.value)
  console.log(e.target.value)
}
```

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/target-type.tsx(3,24): error TS2339: Property 'value' does not exist on type 'EventTarget'.
```

Перший рядок тіла компілюється, а другий ні: помилка стоїть у рядку 3 файла. Тип каже правду: клік міг статися на
будь-якому вузлі всередині кнопки. Запуск це показує. Усередині кнопки стоїть текст у тезі `<b>`, а тест клацає саме
по цьому тексту. Функція `fireEvent.click` з `@testing-library/react` надсилає вузлу одну подію клацання, а
`screen.getByText` знаходить вузол за його текстом. Поле `tagName` містить назву тега вузла великими літерами:

Файл `spa/src/lab/f1-d06/issue-button.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d06/issue-button.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

function IssueButton() {
  function handleClick(e: React.MouseEvent<HTMLButtonElement>) {
    // Запис as Element потрібен, бо тип EventTarget не має поля tagName.
    console.log('target:', (e.target as Element).tagName)
    console.log('currentTarget:', e.currentTarget.tagName)
  }
  return <button onClick={handleClick}><b>Видати</b></button>
}

test('target і currentTarget', () => {
  render(<IssueButton />)
  fireEvent.click(screen.getByText('Видати')) // getByText знаходить вузол із цим текстом, тобто <b>
})
```

```text
target: B
currentTarget: BUTTON
```

Перший рядок виводу каже, що подія виникла на `<b>`. Другий каже, що обробник стоїть на кнопці. Отже, коли обробнику
потрібні дані кнопки, читайте їх через `currentTarget`.

Для `ChangeEvent` є виняток: поле `target` описано так само, як `currentTarget`. Для поля вводу це правда, бо подія
виникає саме на ньому. Але подія зміни спливає, і обробник можна поставити на форму. У цьому досліді обробник стоїть і
на полі, і на формі, а тест змінює значення поля. Виклик `fireEvent.change` записує в поле значення з другого
аргументу й надсилає подію зміни, а `getByRole('textbox')` знаходить поле вводу:

Файл `spa/src/lab/f1-d06/both-handlers.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d06/both-handlers.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

function BothHandlers() {
  return (
    <form
      onChange={(e) => {
        console.log('форма:', e.target.tagName, e.currentTarget.tagName)
        console.log('elements:', e.target.elements)
      }}
    >
      <input onChange={(e) => console.log('поле:', e.target.tagName, e.currentTarget.tagName)} />
    </form>
  )
}

test('обробник на полі й на формі', () => {
  render(<BothHandlers />)
  fireEvent.change(screen.getByRole('textbox'), { target: { value: 'К' } })
})
```

Цей код компілюється, бо тип каже, що `e.target` у формі є формою, а в неї `elements` є. Під час роботи `e.target` є
полем вводу, у якого `elements` немає:

```text
поле: INPUT INPUT
форма: INPUT FORM
elements: undefined
```

Перший рядок надрукував обробник на полі, і там обидва поля показують той самий вузол. Другий і третій рядки надрукував
обробник на формі: `target` є полем, `currentTarget` є формою, а `elements` не існує, хоча тип обіцяв його.

Коментар у самому файлі типів називає це неправильним описом, який лишено для зворотної сумісності до React 20. Тому
на практиці ставте обробник зміни на сам елемент, і тоді опис правильний. Документація в прикладі читає
`event.currentTarget.value`, а приклади цієї лекції читають `e.target.value`. Для поля вводу з обробником на ньому ці
записи однакові.

### Подія відправлення форми

План називає тип `React.FormEvent<HTMLFormElement>`, і такий обробник компілюється. Але в `@types/react` 19.3 цей тип
позначено `@deprecated`, тобто застарілим, бо такої події насправді немає. Редактор закреслить його. Для відправлення
форми є точніший тип `React.SubmitEvent<HTMLFormElement>`, де `target` завжди є формою, а `submitter` є кнопкою, яка
спричинила відправлення, або `null`. Перевірки дня проходять з обома типами, а примітка до практики цієї частини каже,
що змінити в команді `grep`, якщо ви виберете другий.

Метод `preventDefault` ви вже знаєте з лекції «DOM і події». Він скасовує дію браузера, тобто перезавантаження
сторінки після відправлення форми.

### Пастка з назвою без `React.`

Типи `MouseEvent`, `KeyboardEvent` і `SubmitEvent` є ще й у DOM, як глобальні. Якщо забути префікс, то ви опишете іншу
подію. Ось файл із такою помилкою й вивід `tsc`:

Файл `spa/src/lab/f1-d06/dom-mouse-event.tsx`:

```tsx
function handleClick(e: MouseEvent) { console.log(e.clientX) }

export const button = <button onClick={handleClick}>B</button>
```

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/dom-mouse-event.tsx(3,31): error TS2322: Type '(e: MouseEvent) => void' is not assignable to type 'MouseEventHandler<HTMLButtonElement>'.
```

Третій рядок цього повідомлення, який лекція тут пропустила, називає обидва типи:
`Type 'MouseEvent<HTMLButtonElement, MouseEvent>' is missing the following properties from type 'MouseEvent'`. Назви
майже однакові, тому причину легко не помітити. Коли ви бачите поруч `MouseEvent<HTMLButtonElement, MouseEvent>` і
просто `MouseEvent`, перевірте префікс.

## Стан

Лекція «TypeScript: дженерики» пояснила, що `useState` є дженериком, і тип стану виводиться з початкового значення.
Тут важливо зрозуміти, де цього досить, а де ні. Ось усе разом в одному компоненті. Кожен рядок таблиці нижче стоїть у
ньому, а над компонентом стоять оголошення, на які ці рядки спираються. Функції встановлення стану тут викликано
просто в тілі лише заради перевірки типів, тому запускати цей компонент не треба. Лінтер проєкту такі виклики
забороняє правилом `react-hooks/set-state-in-render`, бо зміна стану під час рендеру може викликати рендер без кінця.
Тут правило порушено свідомо:

Файл `spa/src/lab/f1-d06/state-types.tsx`:

```tsx
import { useState } from 'react'

type Book = { title: string; pages: number }
type Status = 'idle' | 'loading' | 'done'

const kobzar: Book = { title: 'Кобзар', pages: 320 }

// Кожен рядок таблиці стоїть у цьому компоненті. Результати повертаються, щоб жодна змінна не лишилася невжитою.
export function States() {
  const [count, setCount] = useState(0)
  setCount('сім')
  const [wide, setWide] = useState('idle')
  setWide('будь-що')
  const [narrow, setNarrow] = useState<Status>('idle')
  setNarrow('будь-що')
  const [book, setBook] = useState(null)
  setBook({ title: 'Кобзар', pages: 320 })
  const [good, setGood] = useState<Book | null>(null)
  const title = good.title
  const [list, setList] = useState([])
  setList([kobzar])
  const [books, setBooks] = useState<Book[]>([])
  const [later] = useState<Book>()
  const pages = later.pages
  return [count, wide, narrow, book, setGood, title, list, books, setBooks, pages]
}
```

Команда `tsc` друкує про цей файл шість помилок:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/state-types.tsx(11,12): error TS2345: Argument of type 'string' is not assignable to parameter of type 'SetStateAction<number>'.
src/lab/f1-d06/state-types.tsx(15,13): error TS2345: Argument of type '"будь-що"' is not assignable to parameter of type 'SetStateAction<Status>'.
src/lab/f1-d06/state-types.tsx(17,13): error TS2353: Object literal may only specify known properties, and 'title' does not exist in type '(prevState: null) => null'.
src/lab/f1-d06/state-types.tsx(19,17): error TS18047: 'good' is possibly 'null'.
src/lab/f1-d06/state-types.tsx(21,12): error TS2322: Type 'Book' is not assignable to type 'never'.
src/lab/f1-d06/state-types.tsx(24,17): error TS18048: 'later' is possibly 'undefined'.
```

Тип `SetStateAction<number>` у першому рядку описує аргумент функції встановлення стану: це або нове значення, або
функція, яка обчислює його зі старого. Розділ «Читаємо дивне повідомлення» нижче повернеться до цього. Ті самі рядки в
таблиці разом із типом стану:

| Код | Тип стану | Що вийшло |
|-----|-----------|-----------|
| `const [count, setCount] = useState(0)`, потім `setCount('сім')` | `number` | `TS2345`: рядок не підходить |
| `const [wide, setWide] = useState('idle')`, потім `setWide('будь-що')` | `string` | компілюється, хоча ви хотіли лише кілька значень |
| `const [narrow, setNarrow] = useState<Status>('idle')`, потім `setNarrow('будь-що')` | `Status` | `TS2345`: цього значення немає в об'єднанні |
| `const [book, setBook] = useState(null)`, потім `setBook({ title: 'Кобзар', pages: 320 })` | `null` | `TS2353`, розбір нижче |
| `const [good, setGood] = useState<Book \| null>(null)`, потім `good.title` | `Book \| null` | `TS18047: 'good' is possibly 'null'` |
| `const [list, setList] = useState([])`, потім `setList([kobzar])` | `never[]` | `TS2322`: `not assignable to type 'never'` |
| `const [books, setBooks] = useState<Book[]>([])` | `Book[]` | компілюється |
| `const [later] = useState<Book>()`, потім `later.pages` | `Book \| undefined` | `TS18048: 'later' is possibly 'undefined'` |

Другий рядок найпідступніший. Помилки немає, але перевірки теж немає, бо компілятор вважає тип стану рядком. Коли
значень лише кілька, напишіть їхнє об'єднання явно. Те саме стосується об'єктів зі спільним полем: розрізнюване
об'єднання з лекції «Пропси й умовний рендер» теж може бути типом стану. Назву такого типу пишуть у кутових дужках
після `useState`.

### Читаємо дивне повідомлення

Рядок таблиці з `useState(null)` і викликом `setBook({ title: 'Кобзар', pages: 320 })` дав третє повідомлення
виводу:

```text
src/lab/f1-d06/state-types.tsx(17,13): error TS2353: Object literal may only specify known properties, and 'title' does not exist in type '(prevState: null) => null'.
```

Де тут взялася функція? Функція встановлення стану приймає або нове значення, або функцію, яка обчислює нове значення
зі старого. Коли тип стану `null`, вона приймає `null` або `(prevState: null) => null`. Ви передали об'єкт. Компілятор
бачить, що `null` не підходить, тож намагається зіставити об'єкт із другим варіантом і пише про нього. Отже,
повідомлення каже не про функцію: воно каже, що тип стану занадто вузький.

Лікування полягає в тому, щоб одразу сказати, які значення можливі: `useState<Book | null>(null)`. Тоді читання
`good.title` вимагає перевірки, і це правильно, бо книжки може ще не бути. Запис `good ? good.title : '...'` є
звичайним звуженням із лекції «TypeScript: основи».

## Що винести з частини 2

- Стрілка в атрибуті отримує тип події з самого атрибута, а винесеному обробнику тип пишуть явно, інакше буде
  `TS7006`.
- Параметр у кутових дужках, як у `React.ChangeEvent<HTMLInputElement>`, називає тег і визначає, які поля доступні.
- `currentTarget` є вузлом, на якому стоїть обробник, а `target` вузлом, де подія виникла. Обробник зміни ставлять на
  сам елемент, бо для форми тип `target` описано неточно.
- Без префікса `React.` назва `MouseEvent` означає подію DOM, і такий обробник не підходить до атрибута.
- Тип стану виводиться з початкового значення. Для `null`, порожнього масиву й кількох допустимих рядків його пишуть
  явно.
- Повідомлення про `(prevState: null) => null` означає, що тип стану занадто вузький.

## Зупинка після частини 2: перевірте себе

**1. Обробник `handleCode(e: React.ChangeEvent<HTMLInputElement>)` поставили на тег `<select>`. Що скаже `tsc` і
чому?**

<details><summary>Відповідь</summary>

`TS2322`: обробник чекає подію поля вводу, а `<select>` надішле подію списку. На кожен тег потрібен обробник зі своїм
параметром у кутових дужках.

</details>

**2. Чому `useState('idle')` небезпечний для стану, який має лише три значення, хоча помилки немає?**

<details><summary>Відповідь</summary>

Компілятор виводить тип `string`, тому `setWide('будь-що')` компілюється. Перевірки немає. Об'єднання значень треба
написати явно: `useState<Status>('idle')`.

</details>

**3. У повідомленні стоять `MouseEvent<HTMLButtonElement, MouseEvent>` і просто `MouseEvent`. Що ви, найімовірніше,
забули?**

<details><summary>Відповідь</summary>

Префікс `React.` у типі параметра обробника. Без нього `MouseEvent` є глобальним типом події DOM, а атрибут `onClick`
чекає обробник події React.

</details>

## Частина 3 з 3. Посилання, редюсер, контекст і перевірка типів

Дві перші частини розібрали пропси, вміст, події й стан. Ця частина коротко показує типи посилань, редюсера й
контексту, потім крок за кроком типізує цілий компонент і закінчується тим, як перевіряти самі типи.

## Посилання: коротко

**Посилання**, або ref, є об'єктом із полем `current`, значення якого React не показує на екрані й не стежить за його
зміною. Найчастіше в ньому зберігають вузол DOM. Докладно посилання вивчає день 15 цієї фази. Компоненти файла нижче
лише перевіряє `tsc`, тому виклик `focus()` просто в тілі тут нікому не шкодить. У справжньому компоненті він стояв би
в обробнику чи ефекті, а не в тілі, і лінтер проєкту про це нагадує: на рядки з `box.current` у файлі нижче він
скаржиться правилом `react-hooks/refs`:

Файл `spa/src/lab/f1-d06/ref-types.tsx`:

```tsx
import { useRef } from 'react'

export function CodeField() {
  const box = useRef<HTMLInputElement>(null)
  box.current?.focus()
  box.current.focus()
  return <input ref={box} />
}

export function WrongTag() {
  const box = useRef<HTMLDivElement>(null)
  return <input ref={box} />
}

export function NoArgument() {
  const box = useRef<HTMLInputElement>()
  return <input ref={box} />
}
```

Ось що `tsc` друкує про цей файл:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/ref-types.tsx(6,3): error TS18047: 'box.current' is possibly 'null'.
src/lab/f1-d06/ref-types.tsx(12,17): error TS2322: Type 'RefObject<HTMLDivElement | null>' is not assignable to type 'Ref<HTMLInputElement> | undefined'.
src/lab/f1-d06/ref-types.tsx(16,15): error TS2554: Expected 1 arguments, but got 0.
```

Запис `useRef<HTMLInputElement>(null)` дає об'єкт із типом поля `HTMLInputElement | null`, бо до показу вузла ще
немає. Тому `box.current.focus()` дає `TS18047: 'box.current' is possibly 'null'`, а запис із `?.` компілюється.

Тип мусить збігатися з тегом. Посилання `useRef<HTMLDivElement>(null)` на тегу `<input>` дає `TS2322`. Аргумент
обов'язковий, бо в React 19 запис `useRef<HTMLInputElement>()` дає `TS2554: Expected 1 arguments, but got 0`.

## Редюсер: коротко

**Редюсер** є чистою функцією, яка отримує поточний стан і дію, а повертає новий стан. Хук `useReducer` викликає її,
коли компонент надсилає дію. Докладно його вивчає день 13 цієї фази. Типи тут дуже корисні, бо дії природно описати
розрізнюваним об'єднанням, яке ви знаєте з лекції «TypeScript: основи».

Файл `spa/src/lab/f1-d06/loan-reducer.ts`:

```ts
export type LoanState = { reader: string | null }
export type LoanAction = { type: 'borrow'; reader: string } | { type: 'return' } | { type: 'lost' }

export function loanReducer(state: LoanState, action: LoanAction): LoanState {
  switch (action.type) {
    case 'borrow':
      return { reader: action.reader }
    case 'return':
      return { reader: null }
    default: {
      const rest: never = action
      return rest
    }
  }
}
```

У гілці `borrow` компілятор знає, що `reader` є. Гілку `lost` навмисно пропущено, а прийом із `never` з лекції
«TypeScript: основи» це ловить:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/loan-reducer.ts(4,29): error TS6133: 'state' is declared but its value is never read.
src/lab/f1-d06/loan-reducer.ts(11,13): error TS2322: Type '{ type: "lost"; }' is not assignable to type 'never'.
```

Другий рядок виводу і є сигналом про пропущену гілку. Перший рядок надруковано тому, що параметр `state` у цій версії
функції ще ніде не вжито, а шаблон проєкту вважає це помилкою.

Виклики теж перевіряються. Файл нижче створює стан через `useReducer` і надсилає три неправильні дії. Функція
`dispatch`, яку повертає `useReducer`, приймає лише справжні дії:

Файл `spa/src/lab/f1-d06/loan-dispatch.tsx`:

```tsx
import { useReducer } from 'react'
import { loanReducer, type LoanState } from './loan-reducer'

export function Loan() {
  const initial: LoanState = { reader: null }
  const [state, dispatch] = useReducer(loanReducer, initial)
  dispatch({ type: 'borrow' })
  dispatch({ type: 'borow', reader: 'Оля' })
  dispatch({ type: 'return', reader: 'Оля' })
  return <p>{state.reader}</p>
}
```

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/loan-dispatch.tsx(7,12): error TS2345: Argument of type '{ type: "borrow"; }' is not assignable to parameter of type 'LoanAction'.
src/lab/f1-d06/loan-dispatch.tsx(8,14): error TS2820: Type '"borow"' is not assignable to type '"borrow" | "return" | "lost"'. Did you mean '"borrow"'?
src/lab/f1-d06/loan-dispatch.tsx(9,30): error TS2353: Object literal may only specify known properties, and 'reader' does not exist in type '{ type: "return"; }'.
```

Ті самі виклики коротко в таблиці. Для першого виклику слова `Property 'reader' is missing` стоять у другому рядку
повідомлення:

| Виклик | Що сказав `tsc` |
|--------|-----------------|
| `dispatch({ type: 'borrow' })` | `TS2345`: `Property 'reader' is missing` |
| `dispatch({ type: 'borow', reader: 'Оля' })` | `TS2820`: `Did you mean '"borrow"'?` |
| `dispatch({ type: 'return', reader: 'Оля' })` | `TS2353`: поля `reader` у цієї дії немає |

Тепер допишемо пропущену гілку `case 'lost': return state` в окремому файлі, і обидві помилки зникнуть: про цей файл
`tsc` не друкує нічого.

Файл `spa/src/lab/f1-d06/loan-reducer-fixed.ts`:

```ts
export type LoanState = { reader: string | null }
export type LoanAction = { type: 'borrow'; reader: string } | { type: 'return' } | { type: 'lost' }

export function loanReducer(state: LoanState, action: LoanAction): LoanState {
  switch (action.type) {
    case 'borrow':
      return { reader: action.reader }
    case 'return':
      return { reader: null }
    case 'lost':
      return state
    default: {
      const rest: never = action
      return rest
    }
  }
}
```

Редюсер є звичайною функцією, тому тест може викликати його напряму, без компонента:

Файл `spa/src/lab/f1-d06/loan-reducer.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d06/loan-reducer.test.ts --disable-console-intercept`:

```ts
import { test } from 'vitest'
import { loanReducer } from './loan-reducer-fixed'

test('loanReducer', () => {
  console.log(loanReducer({ reader: null }, { type: 'borrow', reader: 'Оля' }))
  console.log(loanReducer({ reader: 'Оля' }, { type: 'return' }))
})
```

```text
{ reader: 'Оля' }
{ reader: null }
```

Перший виклик записав у стан читачку з поля дії, а другий прибрав її. Отже, поведінку редюсера можна перевірити одним
викликом функції, а типи тим часом стежать, щоб дія мала всі свої поля.

## Контекст: коротко

**Контекст** передає значення вглиб дерева компонентів без пропсів на кожному рівні. Його створює `createContext`,
значення кладе **провайдер**, тобто компонент, який обгортає частину дерева, а читає хук `useContext`. У React 19
провайдером є сам об'єкт контексту, тому пишуть `<LibraryContext value={...}>`. Докладно контекст вивчає день 14 цієї
фази.

Проблема для типів така. Контекст має значення за замовчуванням, яке React віддає, коли провайдера немає. Для
бібліотеки розумного значення немає: місто й години роботи неможливо вигадати. Тому створюють контекст із `null` і
прямо кажуть про це в типі. Тип, контекст і хук лежать в окремому файлі зі словом `export`, бо наступні приклади
їх імпортують:

Файл `spa/src/lab/f1-d06/library-context.tsx`:

```tsx
import { createContext, useContext } from 'react'

export type LibraryValue = { city: string; openUntil: number }

export const LibraryContext = createContext<LibraryValue | null>(null)

export function useLibrary(): LibraryValue {
  const value = useContext(LibraryContext)
  if (value === null) {
    throw new Error('useLibrary: компонент має бути всередині LibraryContext')
  }
  return value
}
```

Розгляньмо рядки.

- `createContext<LibraryValue | null>(null)` каже, що тут лежить значення або `null`. Без параметра типу
  контекст дозволяє лише `null`: після `const Bare = createContext(null)` запис `<Bare value={{ city: 'Львів' }}>` дає
  `TS2322: ... not assignable to type 'null'`.
- `function useLibrary(): LibraryValue` обіцяє результат без `null`. Це сигнатура в коді, і компілятор перевіряє її
  виконання.
- `useContext(LibraryContext)` повертає `LibraryValue | null`.
- `if (value === null) throw ...` є звичайним звуженням. Після цього рядка лишився лише `LibraryValue`.
- `return value` проходить перевірку лише завдяки попередньому рядку.

Перевірку першого пункту показує окремий файл. Контекст `Bare` створено без параметра типу:

Файл `spa/src/lab/f1-d06/bare-context.tsx`:

```tsx
import { createContext } from 'react'

const Bare = createContext(null)

export const element = <Bare value={{ city: 'Львів' }}><p>Львів</p></Bare>
```

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/bare-context.tsx(5,30): error TS2322: Type '{ city: string; }' is not assignable to type 'null'.
```

Без перевірки компілятор не пропустить і тіло хука. Файл нижче містить хук без перевірки й компонент, який читає
контекст напряму:

Файл `spa/src/lab/f1-d06/use-library-unchecked.tsx`:

```tsx
import { useContext } from 'react'
import { LibraryContext, type LibraryValue } from './library-context'

function useLibrary(): LibraryValue {
  return useContext(LibraryContext)
}

export function City() {
  const value = useContext(LibraryContext)
  return <p>{value.city} {useLibrary().openUntil}</p>
}
```

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/use-library-unchecked.tsx(5,3): error TS2322: Type 'LibraryValue | null' is not assignable to type 'LibraryValue'.
src/lab/f1-d06/use-library-unchecked.tsx(10,14): error TS18047: 'value' is possibly 'null'.
```

У першому рядку виводу ліва частина описує те, що повернув `useContext`, а права описує обіцянку в сигнатурі хука. Вони
різняться на `null`, тому без перевірки цей хук не компілюється.

Компоненти, які читають контекст через хук із перевіркою, отримують значення без `null` і без жодної своєї перевірки.
Компонент `City`, який читає контекст напряму, дістав другий рядок виводу: `TS18047: 'value' is possibly 'null'`.

### Знак оклику

Перевірку можна обійти коротшим записом: `return useContext(LibraryContext)!`. Знак `!` після виразу називають
**оператором ненульовості**. Він нічого не робить під час роботи, а лише каже компілятору: повір, тут не `null`. Це
така сама обіцянка, як `as` із лекції «TypeScript: основи». Компілятор мовчить. Подивимося, що станеться, коли
провайдера немає, для двох варіантів хука. Варіант зі знаком `!` у досліді називається `usePromise`, а варіант із
перевіркою є показаним вище хуком `useLibrary`:

Файл `spa/src/lab/f1-d06/promise-hook.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d06/promise-hook.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useContext } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'
import { LibraryContext, useLibrary, type LibraryValue } from './library-context'

function usePromise(): LibraryValue {
  return useContext(LibraryContext)!
}

function CheckedCity() {
  const { city } = useLibrary()
  return <p>{city}</p>
}

function PromisedCity() {
  const { city } = usePromise()
  return <p>{city}</p>
}

test('хук без провайдера', () => {
  // Обидва компоненти стоять без провайдера. render кидає помилку, а тест друкує її текст.
  for (const element of [<CheckedCity />, <PromisedCity />]) {
    try {
      render(element)
    } catch (error) {
      console.log(String(error))
    }
  }
})
```

```text
Error: useLibrary: компонент має бути всередині LibraryContext
TypeError: Cannot destructure property 'city' of 'usePromise(...)' as it is null.
```

Перший рядок одразу каже, що зробити. Другий повідомляє про наслідок у чужому рядку коду. Тому в хуку контексту пишіть
перевірку, а не знак `!`.

Значення за замовчуванням замість `null` теж прибрало б `null` із типу. Але тоді забутий провайдер перестає бути
помилкою, і компонент мовчки покаже вигадане місто.

Документація пише перевірку як `if (!object)`. Для об'єктів це однаково, але не для кожного значення. У цьому досліді
контекст має тип `number | null`, а провайдер стоїть і кладе в нього число нуль:

Файл `spa/src/lab/f1-d06/count-context.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d06/count-context.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { createContext, useContext } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'

const CountContext = createContext<number | null>(null)

function useCount(): number {
  const value = useContext(CountContext)
  if (!value) {
    throw new Error('немає провайдера')
  }
  return value
}

function Count() {
  return <p>{useCount()}</p>
}

test('провайдер із нулем', () => {
  try {
    render(<CountContext value={0}><Count /></CountContext>)
  } catch (error) {
    console.log('нуль:', String(error))
  }
})
```

```text
нуль: Error: немає провайдера
```

Провайдер у дереві є, але вираз `!value` для числа нуль дає `true`, тому хук кинув помилку зі словами про провайдера.
Тому порівнюйте з `null` прямо. Причину пояснює таблиця хибних значень із лекції «Пропси й умовний рендер».

Перевірка працює лише під час запуску. Типи не можуть знати, чи стоїть провайдер вище в дереві, бо дерево рендеру
складається під час роботи. Тому в прикладах дня є тест, який запускає хук без провайдера.

## Покроковий приклад: типізуємо форму повернення книжки

Ось компонент, написаний без типів. Він працює: працівник вводить код книжки, форма шукає її й повідомляє батька.

Файл `spa/src/lab/f1-d06/return-form-0.tsx`:

```tsx
import { useState } from 'react'

export function ReturnForm({ books, onReturn }) {
  const [code, setCode] = useState('')
  const [last, setLast] = useState(null)

  function handleCode(e) {
    setCode(e.target.value)
  }

  function handleSubmit(e) {
    e.preventDefault()
    const book = books.find((b) => b.code === code)
    setLast(book)
    onReturn(book.code)
  }

  return (
    <form onSubmit={handleSubmit}>
      <input value={code} onChange={handleCode} />
      <button>Повернути</button>
      {last && <p>Повернуто: {last.title}</p>}
    </form>
  )
}
```

Додаємо типи по одному. Кожен крок змінює лише такі рядки, а решта компонента лишається тією самою:

Уривок, окремо не запускається:

```tsx
// Опис пропсів: над компонентом стоять типи, а параметр функції отримує опис.
type Book = { code: string; title: string }
type ReturnFormProps = { books: Book[]; onReturn: (code: string) => void }
export function ReturnForm({ books, onReturn }: ReturnFormProps) {

// Типи подій: змінюються оголошення двох обробників.
function handleCode(e: React.ChangeEvent<HTMLInputElement>) {
function handleSubmit(e: React.SubmitEvent<HTMLFormElement>) {

// Тип стану: змінюється один рядок.
const [last, setLast] = useState<Book | null>(null)

// Перевірка: новий рядок одразу після виклику find.
if (book === undefined) return
```

Щоб порахувати помилки після кожного кроку, ми зберегли кожен крок в окремому файлі поруч. Файл `return-form-0.tsx` є
початковим варіантом вище, `return-form-1.tsx` має опис пропсів, `return-form-2.tsx` ще й типи подій,
`return-form-3.tsx` ще й тип стану, а `return-form-4.tsx` усі чотири кроки. Якщо хочете отримати ті самі числа у себе,
зробіть з `return-form-0.tsx` три копії з цими назвами й у кожній виконайте кроки до потрібного. Ось останній файл
повністю:

Файл `spa/src/lab/f1-d06/return-form-4.tsx`:

```tsx
import { useState } from 'react'

type Book = { code: string; title: string }
type ReturnFormProps = { books: Book[]; onReturn: (code: string) => void }

export function ReturnForm({ books, onReturn }: ReturnFormProps) {
  const [code, setCode] = useState('')
  const [last, setLast] = useState<Book | null>(null)

  function handleCode(e: React.ChangeEvent<HTMLInputElement>) {
    setCode(e.target.value)
  }

  function handleSubmit(e: React.SubmitEvent<HTMLFormElement>) {
    e.preventDefault()
    const book = books.find((b) => b.code === code)
    if (book === undefined) return
    setLast(book)
    onReturn(book.code)
  }

  return (
    <form onSubmit={handleSubmit}>
      <input value={code} onChange={handleCode} />
      <button>Повернути</button>
      {last && <p>Повернуто: {last.title}</p>}
    </form>
  )
}
```

Команда нижче, запущена з теки `spa`, перевіряє проєкт і рахує, скільки помилок `tsc` надрукував про кожен із цих
файлів. Команда `grep -o` лишає з кожного рядка виводу лише назву файла, `sort` упорядковує ці назви, а `uniq -c`
рахує однакові рядки й ставить число перед кожною назвою:

```text
$ npx tsc --noEmit -p tsconfig.app.json | grep -o 'return-form-[0-9]' | sort | uniq -c
      6 return-form-0
      5 return-form-1
      3 return-form-2
      2 return-form-3
```

Файла `return-form-4` у виводі немає, бо помилок у ньому нуль. Ті самі числа в таблиці разом із тим, які помилки
лишилися після кожного кроку:

| Крок | Що ми дописали | Помилок `tsc` | Що лишилося |
|------|----------------|---------------|-------------|
| початок | нічого | 6 | `TS7031` для `books` і `onReturn`, `TS7006` для двох `e` і для `b`, `TS2339` про `never` для `last.title` |
| опис пропсів | `type Book = { code: string; title: string }`, `ReturnFormProps` | 5 | `b` тепер виведено з масиву, зате з'явилися дві нові помилки про `book` |
| типи подій | `React.ChangeEvent<HTMLInputElement>`, `React.SubmitEvent<HTMLFormElement>` | 3 | дві помилки про `book` і одна про `last.title` |
| тип стану | `useState<Book \| null>(null)` | 2 | `TS2345` для `setLast(book)`, `TS18048: 'book' is possibly 'undefined'` |
| перевірка | `if (book === undefined) return` | 0 | нічого |

Зверніть увагу на другий крок: коли типів стало більше, компілятор побачив те, що раніше ховав `any`. Метод `find`
повертає `Book | undefined`, бо книжки з таким кодом може не бути. Без типів `book.code` впав би під час роботи для
неправильного коду, а тепер цей випадок треба обробити ще до запуску. Компілятор знайшов не описку, а справжню помилку
в логіці.

Цей приклад також пояснює порядок роботи: спершу опис даних, потім сигнатура, і лише тоді решта. Кожен наступний тип
компілятор виводить із попереднього.

## Рецепт: типи є описом даних

Практика дня йде за рецептом книжки How to Design Programs, і типи відповідають двом його крокам.

Крок «опис даних» просить записати, які дані є в програмі. У книжці це коментар, а у вас це `type`. Крок «сигнатура»
просить сказати, що функція отримує й повертає. Книжка пише сигнатуру коментарем, і перевірити її можна лише приклади.
У вас тип пропсів стоїть у самому коді, тому `tsc` перевіряє кожен виклик. Рядок `function useLibrary(): LibraryValue`
є сигнатурою, яка не пропускає неправильне тіло.

Розрізнюване об'єднання є тим самим переліком варіантів, який книжка називає itemization. Умовою рецепта є те, що
гілок у компоненті стільки ж, скільки варіантів у даних. Прийом із `never` перевіряє цю умову автоматично.

### Приклади для компілятора

Рецепт просить писати приклади до коду. Звичайні приклади в тестах перевіряють поведінку. Для типів потрібні свої
приклади, бо типи теж можна зіпсувати: якщо зробити всі поля необов'язковими, код стане працювати, а перевірка зникне.

Коментар `// @ts-expect-error` просить компілятор вважати помилку в наступному рядку очікуваною. Якщо помилки там
немає, компілятор скаржиться:

Файл `spa/src/lab/f1-d06/expect-error.ts`:

```ts
// @ts-expect-error зайвий рядок
export const fine = 5
// @ts-expect-error справжня помилка
export const notFine: number = 'п'
```

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d06/expect-error.ts(1,1): error TS2578: Unused '@ts-expect-error' directive.
```

Помилку видав перший коментар, бо під ним помилки немає. Другий коментар спрацював: рядок під ним справді містить
помилку, якої коментар і чекав, тому `tsc` про нього мовчить. Тому такий запис є прикладом для компілятора: він падає,
коли типи стають занадто вільними.

Vitest на типи не дивиться й виконав би навмисно неправильний рядок як звичайний код. Тому такі рядки кладуть у
функцію, яку ніхто не викликає: `tsc` її перевіряє, а Vitest не запускає.

### Чому шукаємо слово `any`

**`any`** вимикає перевірку для значення й для всього, що з нього взято. Ось три рядки, і `tsc` не сказав про них
нічого:

Файл `spa/src/lab/f1-d06/any-spread.ts`:

```ts
const data: any = { a: 1 }
export const z = data.foo.bar.baz()
export const q: number = data
```

Другий рядок під час роботи впаде. Третій кладе об'єкт у змінну типу `number`, і помилка відкладається до місця, де це
число буде використано. Лекція «TypeScript: основи» пояснювала, чому для даних ззовні правильний тип `unknown`.

Отже, у дня три перевірки, і кожна бачить своє.

| Команда | Що вона бачить | Чого не бачить |
|---------|----------------|----------------|
| `npx vitest run src/lessons/f1-d06` | чи працює код на прикладах | будь-які типи |
| `npx tsc --noEmit -p tsconfig.app.json` | усі типи в проєкті | поведінку під час роботи, забутий провайдер |
| `grep -rnw any src/lessons/f1-d06` | слово `any` в тексті | неявний `any` (його ловить `tsc`) і рядки з `as` чи `!` |

Лінт шаблону ще додає правило `@typescript-eslint/no-explicit-any`. Ось файл, де тип `any` написано явно:

Файл `spa/src/lab/f1-d06/explicit-any.tsx`:

```tsx
export function X(p: any) {
  return <p>{p}</p>
}
```

Команда `npx eslint src/lab/f1-d06/explicit-any.tsx`, запущена з теки `spa`, спершу друкує повний шлях до файла на
вашому комп'ютері, а під ним такі рядки:

```text
  1:22  error  Unexpected any. Specify a different type  @typescript-eslint/no-explicit-any

✖ 1 problem (1 error, 0 warnings)
```

Числа `1:22` означають рядок 1 і символ 22, де стоїть слово `any`.

## Типові хибні уявлення

**«Тести зелені, отже типи правильні».** Vitest викидає типи перед запуском. Приклад із `pages="сто"` проходить і
показує `NaN`.

**«`useState(null)` означає, що тип ще невідомий, і компілятор візьме його з наступного `setState`».** Тип стану
береться лише з першого аргументу, і зараз це `null`. Він не змінюється від того, що ви покладете пізніше.

**«`?.` усуває помилку читання для `useState(null)`».** Запис `?.` прибирає `null`, а від типу `null` більше нічого не
лишається, крім `never`. Запис `last && ...` у покроковому прикладі робить те саме, і там видно `TS2339` про `never`.

**«Щоб помилка зникла, зроблю всі поля необов'язковими».** Помилка зникає разом із перевіркою. Тепер компілятор
дозволяє картку без заголовка, а всередині компонента вимагає перевірок, яких раніше не було. Поле, яке потрібне
завжди, має бути обов'язковим, а стани, що виключають один одного, описує розрізнюване об'єднання.

**«`React.ChangeEvent` без параметра теж точний тип».** Без параметра `e.target` є загальним `Element`, у якого немає
`value`. Параметр обов'язковий, і саме він дає поле.

**«Для винесеного обробника тип виведеться з атрибута, де я його вживаю».** Виведення за контекстом працює лише для
стрілки, яка стоїть безпосередньо в атрибуті.

**«Значення за замовчуванням у контексті безпечніше за `null`».** Воно прибирає `null` з типу, але ховає забутий
провайдер, і помилку знайдуть значно пізніше. Перевірка в хуку повідомляє про цю помилку на першому ж показі.

**«`any` у проміжній змінній нічого не псує».** `any` поширюється на все, що з нього отримано, тому без помилок
компілюється навіть `data.foo.bar.baz()`.

## Як це проявиться далі в React

Номери днів у цьому переліку рахуються від початку фази 1.

- **День 7, події й стан.** Сьогоднішні типи подій і стану ви вживатимете щодня, і `useState` отримає докладний опис.
- **День 10, стан як набір станів екрана.** Розрізнюване об'єднання стане основним способом описати екран.
- **День 13, редюсер.** Прийом із `never` ви застосуєте для повного `switch`.
- **День 14, контекст.** Провайдер, значення за замовчуванням і причини перемальовування стануть окремою темою.
  Сьогоднішній хук із перевіркою лишиться тим самим.
- **День 15, ref.** Ви побачите, чому `current` може бути `null` і коли React його заповнює.
- **День 19, власні хуки.** Сигнатура власного хука, як у `useLibrary`, стане звичним записом.
- **Фаза 3, форми й дані.** Бібліотеки React Hook Form і TanStack Query виводять типи зі схем і запитів, а їхні
  помилки ви читатимете так само, як сьогоднішні.

## Перевірте себе

**1. Чому `<BookCard title="Кобзар" pages="сто" />` проходить у Vitest і яка команда це знайде?**

<details><summary>Відповідь</summary>

Vitest викидає типи й виконує JavaScript, тому під час роботи він бачить лише рядок і показує `NaN`. Знайде це `npx
tsc --noEmit -p tsconfig.app.json`, і вона надрукує `TS2322: Type 'string' is not assignable to type 'number'`.

</details>

**2. Чим `React.ReactNode` відрізняється від `React.ReactElement`, і який із них брати для обгортки?**

<details><summary>Відповідь</summary>

`ReactNode` є об'єднанням усього, що React уміє показати: рядки, числа, елементи, масиви, `null`, `undefined`, булеві
значення. `ReactElement` є лише результатом одного тега. Обгортка не повинна обмежувати вміст, тому для неї беруть
`ReactNode`.

</details>

**3. Чому `function handle(e) {...}` дає `TS7006`, якщо стоїть окремо, а `onChange={(e) => ...}` помилки не дає?**

<details><summary>Відповідь</summary>

Стрілка в атрибуті отримує тип з оголошеного типу цього атрибута. Винесена функція оголошена окремо, тому в рядку
оголошення компілятор нічого не знає про її використання. Параметр без типу в суворому режимі є помилкою.

</details>

**4. У вас `<button onClick={handle}><b>Видати</b></button>` і обробник `handle(e:
React.MouseEvent<HTMLButtonElement>)`. Чому `e.target.value` не компілюється, а `e.currentTarget.value`
компілюється?**

<details><summary>Відповідь</summary>

`currentTarget` є вузлом, на якому стоїть обробник, і тут це кнопка. `target` є вузлом, де виникла подія, і клік по
тексту дає `<b>`. Тому компілятор описує його лише як загальний `EventTarget`.

</details>

**5. Що означає повідомлення `'title' does not exist in type '(prevState: null) => null'` і як його лікувати?**

<details><summary>Відповідь</summary>

Стан створено через `useState(null)`, тому його тип `null`, а функція встановлення приймає `null` або функцію, яка
повертає `null`. Переданий об'єкт компілятор зіставляє з другим варіантом і пише про нього. Лікування полягає в типі
зі всіма можливими значеннями: `useState<Book | null>(null)`.

</details>

**6. Навіщо хук `useLibrary` кидає помилку, і чому знак `!` тут гірший?**

<details><summary>Відповідь</summary>

Перевірка на `null` дає два результати: зрозуміле повідомлення про забутий провайдер і тип без `null` для всіх, хто
цей хук викликає. Знак `!` дає лише другий результат, бо нічого не перевіряє під час роботи. Без провайдера код упаде
далі, з повідомленням, яке не каже про причину.

</details>

**7. Над рядком стоїть `// @ts-expect-error`, а `tsc` друкує `Unused '@ts-expect-error' directive`. Що це каже про
ваші типи?**

<details><summary>Відповідь</summary>

Рядок, який мав не компілюватися, тепер компілюється. Отже, типи стали занадто вільними: можливо, поле стало
необов'язковим, або в опис потрапив широкий тип на зразок `string` замість об'єднання.

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| `type`, `interface` | два способи дати назву опису об'єкта, для пропсів рівнозначні |
| `IntrinsicAttributes` | службовий тип пропсів, дозволених кожному компоненту, зокрема `key` |
| `React.ReactNode` | усе, що React уміє показати |
| `React.ReactElement` | результат одного тега |
| `React.ComponentProps` | тип усіх пропсів вказаного тега |
| виведення за контекстом | компілятор бере тип параметра з місця, де стоїть функція |
| `target` | вузол, на якому виникла подія |
| `currentTarget` | вузол, на якому стоїть обробник |
| посилання, ref | об'єкт із полем `current`, зміна якого не перемальовує компонент |
| редюсер | чиста функція, яка зі стану й дії обчислює новий стан |
| контекст | спосіб передати значення вглиб дерева без пропсів |
| провайдер | компонент, який кладе значення в контекст для всього під собою |
| оператор ненульовості | знак `!` після виразу, обіцянка компілятору без перевірки |
| `@ts-expect-error` | коментар, який вимагає помилки компіляції в наступному рядку |

## Що читати далі

- [Розбір читання до цього дня](../reading/f1-d06-reading.md): що саме написано в матеріалах дня й де що шукати.
- Using TypeScript: сторінка React про типи в компонентах, хуках і подіях.
- Narrowing: розділ документації TypeScript про звуження, включно з перевіркою на повноту через `never`.
- useRef і createContext: довідники, до яких ви повернетеся в днях 15 і 14.

---

Лекцію написано для цього плану. Вона спирається на документацію React і TypeScript, сторінки MDN, файл типів
`@types/react` і переказує рецепт із книжки How to Design Programs. Усе переказано своїми словами, а права на ці
тексти належать їхнім авторам.
