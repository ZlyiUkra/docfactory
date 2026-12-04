# Лекція. Фаза 1, день 3. Пропси й умовний рендер

Два попередні дні ви писали компоненти, які щоразу показують одне й те саме. Ця лекція пояснює, як той самий компонент
показує різне: що батько передає йому в дужках тега, чому отримане не можна змінювати, що React показує на екрані, а
що пропускає, і як TypeScript не дає прочитати поле, якого в цьому стані даних немає. Читання займе близько 40 хвилин.

Приклади з React запущено на версії 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node. Вивід під
прикладами справжній. Типи перевірено компілятором `tsc` версії 6.0. У справжньому браузері приклади не запускалися,
тому там, де йдеться про браузер, сказано, на чому це твердження тримається.

Застереження про версію компілятора: у перших лекціях про TypeScript команда `tsc` мала версію 7, а в проєкті `spa`
вона має версію 6.0. Це вимушене обмеження через ESLint. ESLint читає файли TypeScript через пакет
`typescript-eslint`, а цей пакет у версії 8.72 працює лише з TypeScript, нижчим за 6.1. Тому версію TypeScript у `spa`
закріплено на 6.0. Коли `typescript-eslint` запрацює з TypeScript 7, обмеження можна буде зняти.

**Після лекції ви зможете пояснити:**

- що саме отримує функція компонента, коли батько пише атрибути в тегу;
- чим `weight="0"` відрізняється від `weight={0}`;
- чому пропси лише для читання і як тоді на екрані взагалі щось змінюється;
- що лежить у `children` і чому вкладений компонент може ні разу не викликатися;
- якими способами JavaScript вибирають, що показати, і коли який зручніший;
- чому `{count && <Badge />}` показує «0» при нулі, а `{count > 0 && <Badge />}` не показує нічого;
- як TypeScript дізнається, які поля є в кожній гілці, і де ця перевірка закінчується.

## Сторінка з трьома посилками

Ви робите сторінку відстеження посилок. Спершу на ній одна картка, і ви пишете її так, як навчилися вчора.

Приклади з React у цій лекції побудовано так само, як у лекціях «Компоненти й модулі» і «JSX». Кожен приклад є
окремим файлом тестів у теці `spa/src/lab/f1-d03/`. У цьому файлі лежать і компонент, і тест, який його показує. Над
кожним прикладом стоїть команда, яка його запускає з теки `spa`. Прапорець `--disable-console-intercept` у кінці
команди просить Vitest друкувати кожен `console.log` одразу, як звичайний `node`. Без прапорця друк теж видно, але
Vitest ставить над ним службовий заголовок `stdout | <файл> > <назва тесту>`. Як влаштовано такий файл тестів,
пояснила лекція «Компоненти й модулі», розділ «Три різні речі: компонент, елемент і вузол DOM». Під прикладами ми
показуємо лише те, що надрукував сам код, без службових рядків Vitest.

Частина прикладів навмисно порушує правила: змінює проп, пише тип `any`, лишає помилку типів. Ці порушення потрібні,
щоб ви побачили, що станеться. Але лінтер і `tsc`, коли перевіряють увесь `spa/src`, знайдуть їх і в цій теці. Тому
коли ви закінчите з лекцією й розбором читання дня, видаліть теку `spa/src/lab/f1-d03/` і ще два файли дослідів
лекції, `spa/src/Attempts.tsx` і `spa/src/Frame.tsx`. Практика дня лежить в іншій теці, `spa/src/lessons/f1-d03/`, і
від цього не постраждає.

Ось перша картка:

Файл `spa/src/lab/f1-d03/parcel-card.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/parcel-card.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

function ParcelCard() {
  return (
    <section>
      <h3>Посилка до міста Одеса</h3>
      <p>Везе кур'єр Ігор</p>
    </section>
  )
}

test('ParcelCard', () => {
  // render показує компонент у документі, а innerHTML дає розмітку, яка вийшла.
  console.log(render(<ParcelCard />).container.innerHTML)
})
```

```text
<section><h3>Посилка до міста Одеса</h3><p>Везе кур'єр Ігор</p></section>
```

Посилок виявляється три, і тут з'являються три різні потреби.

Перша потреба очевидна: міста й імена в кожної посилки свої, а розмітка однакова. Копіювати функцію тричі з іншими
словами не можна, бо посилок може бути тисяча. Компоненту потрібні вхідні дані, як будь-якій функції.

Друга потреба менш очевидна: картка не просто підставляє інші слова. Посилку, яку ще пакують, ніхто не везе, тому
рядка з кур'єром у неї немає. Отриману посилку хтось підписав, тому в неї інший рядок. Компонент мусить вибирати, що
показати.

Третя потреба з'являється, коли даних стає багато. Хтось напише `delivery.courier` для посилки, яку ще пакують, і на
екрані з'явиться рядок «Везе кур'єр » без імені. Помилки не буде, бо читання неіснуючого поля в JavaScript просто дає
`undefined`. Хочеться, щоб такий код узагалі не проходив перевірку.

Першу потребу задовольняють пропси, другу умовний рендер, а третю розрізнюване об'єднання, яке ви вже бачили в лекції
«TypeScript: основи» саме на цих посилках.

## Пропси: усе, що батько передає компоненту

**Пропси** (props, скорочено від properties, тобто властивості) є вхідними даними компонента. **Батьком** тут
називають компонент, у розмітці якого стоїть тег, а **дитиною** називають компонент, який цей тег описує.

### Що саме приходить у функцію

Подивімося на це прямо. Компонент `Label` нічого не показує, а лише друкує свій аргумент:

Файл `spa/src/lab/f1-d03/label.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/label.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Цей коментар просить Vitest створити імітацію браузера, бо без документа компонент показати ніде.
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Label(props: { city: string; weight: number; fragile: boolean; tags: string[] }) {
  console.log(props) // друкує все, що функція отримала
  return null
}

test('Label', () => {
  // render показує компонент, тобто React викликає функцію Label.
  render(<Label city="Львів" weight={2} fragile tags={['скло']} />)
})
```

Ось що надрукував цей тест:

```text
{ city: 'Львів', weight: 2, fragile: true, tags: [ 'скло' ] }
```

Функція отримала **один** аргумент, а саме об'єкт, поля якого повторюють атрибути тега. Лекція «JSX», розділ «Що
відбувається з тегом до запуску», пояснила, звідки він береться: компілятор перетворює тег на виклик
`_jsx(Label, { city: "Львів", ... })`, а React пізніше передає цей об'єкт у вашу функцію.

Зазвичай об'єкт одразу розкладають на змінні просто в параметрах. Запис `function Label({ city, weight })` є
деструктуризацією з лекції «Масиви й об'єкти функційно» й означає те саме, що `const city = props.city` і
`const weight = props.weight` на початку функції. Запис без фігурних дужок, `function Label(city)`, поклав би в змінну
`city` увесь об'єкт. Від цієї помилки застерігає сторінка `Passing Props to a Component`, і розбір читання цього дня
показує її на прикладі.

Пропом може бути будь-яке значення JavaScript: рядок, число, масив, об'єкт, функція або елемент розмітки. Теги HTML
приймають лише наперед відомі пропси, а ваш компонент приймає ті, які ви самі оголосили.

### Значення в лапках і значення в дужках

В HTML кожен атрибут є рядком. У JSX лапки дають рядок, а фігурні дужки дають значення будь-якого типу як є. Різниця
стає важливою, коли значення перевіряють на істинність. Тип `Record<string, unknown>` з лекції «TypeScript: дженерики»,
розділ «Службові типи», описує об'єкт із будь-якими полями, тому компоненту `Show` можна передати будь-який проп:

Файл `spa/src/lab/f1-d03/quotes-or-braces.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/quotes-or-braces.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Show(props: Record<string, unknown>) {
  console.log(typeof props.weight, props.weight ? 'істинне' : 'хибне')
  return null
}

test('лапки й дужки', () => {
  render(<Show weight="0" />)
  render(<Show weight={0} />)
})
```

```text
string істинне
number хибне
```

Рядок `"0"` є непорожнім рядком, тому він істинний. Число `0` хибне. Запис `fragile` без значення означає
`fragile={true}`. Ви вже бачили це в лекції «JSX», розділ «Логічні атрибути»: там компілятор перетворив
`<button disabled>` на поле `disabled: true`.

### Типи пропсів

Друга пара дужок у `{ city }: { city: string }` є типом цього об'єкта. Коли компонент оголошено з типом, `tsc`
перевіряє кожен тег, де компонент ужито. Перевіримо це на трьох неправильних записах. Слово `export` перед кожною
змінною потрібне, щоб `tsc` не скаржився ще й на те, що змінну ніде не вжито:

Файл `spa/src/lab/f1-d03/stamp-types.tsx`, запуск з теки `spa`: `npx tsc --noEmit -p tsconfig.app.json`:

```tsx
function Stamp({ color, text }: { color: string; text: string }) {
  return <i style={{ color }}>{text}</i>
}

export const noText = <Stamp color="red" />
export const extra = <Stamp color="red" text="x" size={3} />
export const wrongType = <Stamp color={5} text="x" />
```

```text
src/lab/f1-d03/stamp-types.tsx(5,24): error TS2741: Property 'text' is missing in type '{ color: string; }' but required in type '{ color: string; text: string; }'.
src/lab/f1-d03/stamp-types.tsx(6,50): error TS2322: Type '{ color: string; text: string; size: number; }' is not assignable to type 'IntrinsicAttributes & { color: string; text: string; }'.
  Property 'size' does not exist on type 'IntrinsicAttributes & { color: string; text: string; }'.
src/lab/f1-d03/stamp-types.tsx(7,33): error TS2322: Type 'number' is not assignable to type 'string'.
```

Числа в дужках означають рядок файла й позицію в рядку. Таблиця коротко збирає ці три помилки:

| Запис для `Stamp({ color, text }: { color: string; text: string })` | Що каже `tsc` |
|---------------------------------------------------------------------|---------------|
| `<Stamp color="red" />` | `TS2741: Property 'text' is missing` |
| `<Stamp color="red" text="x" size={3} />` | `TS2322`, зайвого пропа `size` у типі немає |
| `<Stamp color={5} text="x" />` | `TS2322: Type 'number' is not assignable to type 'string'` |

Без типів кожна з цих помилок дала б `undefined` або неправильне значення під час роботи, і помітити її можна було б
лише на екрані.

Помилки у файлі `stamp-types.tsx` навмисні, а перевірка практики дня, команда `npx tsc --noEmit -p tsconfig.app.json`,
читає всю теку `spa/src` разом із `spa/src/lab` і мусить не надрукувати нічого. Тому після запуску допишіть першим
рядком цього файла коментар `// @ts-nocheck`, як радила лекція «JSX» для своїх файлів із навмисними помилками. Цей
коментар просить `tsc` не перевіряти файл. Так само робіть і з іншими файлами цієї лекції, де `tsc` знаходить
навмисну помилку: біля кожного такого файла про це сказано.

### Значення за замовчуванням

Проп можна зробити необов'язковим і дати йому запасне значення. Це той самий запис, що в деструктуризації звичайного
об'єкта:

Файл `spa/src/lab/f1-d03/default-size.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/default-size.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Box({ size = 100 }: { size?: number | null }) {
  console.log('size =', size)
  return null
}

test('запасне значення', () => {
  render(<Box />)
  render(<Box size={undefined} />)
  render(<Box size={null} />)
  render(<Box size={0} />)
})
```

```text
size = 100
size = 100
size = null
size = 0
```

Запасне значення спрацьовує лише тоді, коли пропа немає або він дорівнює `undefined`. Значення `null` і `0` є
справжніми значеннями, і вони проходять як є.

### Передати все далі: `{...props}`

Іноді компонент лише передає свої пропси дитині. Запис `{...data}` у тегу розгортає всі поля об'єкта в пропси.
Компілятор робить з нього звичайне розгортання об'єкта. Це видно, якщо дати запис функції `transformWithOxc` з Vite,
яка перетворює JSX так само, як перед запуском. Як працює ця функція, пояснила лекція «JSX», розділ «Що відбувається
з тегом до запуску». Скрипт запускайте з теки `spa`, бо пакет `vite` лежить там:

Файл `spa/src/lab/f1-d03/compile-spread.mjs`:

```js
// файл compile-spread.mjs
import { transformWithOxc } from 'vite'
const source = `export const d = <Stamp {...data} color="red" />`
const { code } = await transformWithOxc(source, 'x.jsx', { jsx: { runtime: 'automatic' } })
console.log(code)
```

```text
$ node src/lab/f1-d03/compile-spread.mjs
import { jsx as _jsx } from "react/jsx-runtime";
export const d = /* @__PURE__ */ _jsx(Stamp, {
	...data,
	color: "red"
});
```

Поля об'єкта записуються по черзі, тому пізніше значення замінює раннє. Порядок записів у тегу вирішує результат.
Функція `renderToStaticMarkup` з пакета `react-dom/server` перетворює елемент на рядок HTML і документа не потребує,
тому тут обходимося без `render`:

Файл `spa/src/lab/f1-d03/spread-order.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/spread-order.test.tsx --disable-console-intercept`:

```tsx
import { renderToStaticMarkup } from 'react-dom/server' // перетворює компонент на рядок HTML без документа
import { test } from 'vitest'

function Stamp({ color, text }: { color: string; text: string }) {
  return <i style={{ color }}>{text}</i>
}
const data = { color: 'blue', text: 'Крихке' }

test('порядок записів', () => {
  console.log(renderToStaticMarkup(<Stamp {...data} color="red" />))
  console.log(renderToStaticMarkup(<Stamp color="red" {...data} />))
})
```

```text
<i style="color:red">Крихке</i>
<i style="color:blue">Крихке</i>
```

У другому записі `color="red"` не діє, і `tsc` прямо каже про це:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d03/spread-order.test.tsx(11,43): error TS2783: 'color' is specified more than once, so this usage will be overwritten.
```

Помилка тут навмисна, тому після запусків допишіть першим рядком файла `spread-order.test.tsx` коментар
`// @ts-nocheck`.

Документація React радить уживати цей запис стримано. Якщо він трапляється майже в кожному компоненті, сторінка
`Passing Props to a Component` радить поділити компоненти на менші й передавати розмітку через `children`, про який
ідеться нижче. Лекція «JSX», розділ «Розгортання об'єкта з даних», вже показала ще одну межу: чужий об'єкт із даних
не можна розгортати в тег HTML, бо серед його полів може опинитися `dangerouslySetInnerHTML`.

## Чому пропси лише для читання

Пропси належать батькові. Він їх створив, він може передати той самий об'єкт іншим компонентам, і він очікує, що після
показу дитини дані лишаться такими, як були. Тому дитина їх не змінює. Сторінка `Passing Props to a Component` називає
пропси незмінними (immutable) і каже прямо: «Don't try to "change props".»

### Що станеться, якщо спробувати

У режимі розробки React заморожує об'єкт пропсів функцією `Object.freeze` з лекції «Масиви й об'єкти функційно». Запис
поля в заморожений об'єкт у суворому режимі кидає помилку. Суворий режим діє в усіх модулях, тобто й у ваших файлах.
Обидва ці факти розібрано в тій самій лекції, розділ «`Object.freeze`: як перевірити, що нічого не змінюється».

Цей приклад написано без JSX, щоб його запускав сам Node, без Vite і Vitest. Тег замінюють виклики функції `jsx`,
які компілятор пише замість тегів, як показала лекція «JSX». Запускайте скрипт з теки `spa`, бо пакети `react` і
`react-dom` лежать там:

Файл `spa/src/lab/f1-d03/freeze-props.mjs`:

```js
// файл freeze-props.mjs
import { jsx } from 'react/jsx-runtime'
import { renderToStaticMarkup } from 'react-dom/server'

function Stamp(props) {
  console.log('заморожено?', Object.isFrozen(props))
  try {
    props.text = props.text + '!'
  } catch (error) {
    console.log('помилка:', error.message)
  }
  return jsx('i', { children: props.text })
}
console.log(renderToStaticMarkup(jsx(Stamp, { text: 'Крихке' })))
```

```text
$ node src/lab/f1-d03/freeze-props.mjs
заморожено? true
помилка: Cannot assign to read only property 'text' of object '#<Object>'
<i>Крихке</i>
$ NODE_ENV=production node src/lab/f1-d03/freeze-props.mjs
заморожено? false
<i>Крихке!</i>
```

Другий запуск важливий. Змінна середовища `NODE_ENV=production` вмикає той варіант пакета `react`, який потрапляє в
збірку для користувачів. Як пакет вибирає свій варіант за цією змінною, показала лекція «Проєкт: Vite, лінт,
TypeScript», розділ «Чому браузер не може просто відкрити ваш код». У варіанті для користувачів заморожування немає,
тому той самий код мовчки змінює об'єкт. Отже, помилка в режимі розробки є допомогою, а не захистом. Код, який
змінює пропси, не можна залишати в надії, що React його зупинить.

`tsc` такий запис за замовчуванням пропускає, бо звичайний тип `{ text: string }` нічого не каже про заморожування.
Службовий тип `Readonly` з лекції «TypeScript: дженерики» позначає всі поля об'єкта як доступні лише для читання. Якщо
написати тип пропсів як `Readonly<{ text: string }>`, компілятор відмовить:

Файл `spa/src/lab/f1-d03/readonly-props.tsx`, запуск з теки `spa`: `npx tsc --noEmit -p tsconfig.app.json`:

```tsx
export function Stamp(props: Readonly<{ text: string }>) {
  props.text = props.text + '!'
  return <i>{props.text}</i>
}
```

```text
src/lab/f1-d03/readonly-props.tsx(2,9): error TS2540: Cannot assign to 'text' because it is a read-only property.
```

Помилка тут навмисна, тому після запуску допишіть першим рядком цього файла коментар `// @ts-nocheck`.

### Вкладені об'єкти не заморожено

`Object.freeze` заморожує лише один рівень, як пояснювала лекція «Масиви й об'єкти функційно». Якщо проп є об'єктом,
поля цього об'єкта можна змінити без жодної помилки. Подивіться, що від цього буває. Компонент `Title` хоче показати
назву міста великими літерами й робить це прямо в об'єкті, а компонент `Address` просто показує місто. Тест показує
обидва компоненти двічі, у різному порядку, і щоразу з новим об'єктом:

Файл `spa/src/lab/f1-d03/nested-mutation.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/nested-mutation.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

type Parcel = { city: string; views: number }

function Title({ parcel }: { parcel: Parcel }) {
  parcel.city = parcel.city.toUpperCase()
  return <h3>{parcel.city}</h3>
}
function Address({ parcel }: { parcel: Parcel }) {
  return <p>{parcel.city}</p>
}

test("вкладений об'єкт", () => {
  const a = { city: 'Львів', views: 0 }
  console.log(render(<><Address parcel={a} /><Title parcel={a} /></>).container.innerHTML)
  const b = { city: 'Львів', views: 0 }
  console.log(render(<><Title parcel={b} /><Address parcel={b} /></>).container.innerHTML)
  console.log('у батька:', b.city)
})
```

```text
<p>Львів</p><h3>ЛЬВІВ</h3>
<h3>ЛЬВІВ</h3><p>ЛЬВІВ</p>
у батька: ЛЬВІВ
```

У першому показі `Address` стоїть першим і встигає показати місто до того, як `Title` його змінить. У другому показі
першим стоїть `Title`, тому `Address` уже бачить змінене місто. Отже, результат показу залежить від того, який із
компонентів стоїть першим, а в батька дані теж змінилися. Правильний спосіб обчислити нове значення й не чіпати
старе: `const title = parcel.city.toUpperCase()`.

Ще гірше виходить, коли компонент змінює число. Коли саме викликати функцію компонента, вирішує React, а кожен такий
виклик називається рендером, як пояснила лекція «Компоненти й модулі», розділ «Рендер: хто кого викликає». Ось
компонент, який на кожному рендері додає одиницю:

Файл `spa/src/lab/f1-d03/views-counter.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/views-counter.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

type Parcel = { city: string; views: number }

function Views({ parcel }: { parcel: Parcel }) {
  parcel.views = parcel.views + 1
  return <p>{parcel.views}</p>
}

test('лічильник у пропі', () => {
  const parcel = { city: 'Львів', views: 0 }
  const { container, rerender } = render(<Views parcel={parcel} />)
  console.log(container.innerHTML)
  rerender(<Views parcel={parcel} />)
  console.log(container.innerHTML)
  rerender(<Views parcel={parcel} />)
  console.log(container.innerHTML)
})
```

```text
<p>1</p>
<p>2</p>
<p>3</p>
```

Функція `rerender` з Testing Library показує той самий компонент ще раз. Дані на вході не змінилися, а число на екрані
росте. Компонент, який для тих самих даних на вході щоразу дає інший результат, називають нечистим. День 5 пояснить,
чому так писати не можна.

### Як тоді щось змінюється на екрані

Якщо пропси не можна змінювати, звідки на екрані беруться нові дані? Відповідь така: батько передає **нові** пропси.
Кожен рендер батька створює новий об'єкт, а дитина отримує його замість старого. Компонент `Weight` нижче складає
кожен отриманий об'єкт пропсів у масив `seen`, щоб потім їх можна було порівняти:

Файл `spa/src/lab/f1-d03/new-props.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/new-props.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

const seen: object[] = []
function Weight(props: { kg: number }) {
  seen.push(props)
  return <p>{props.kg} кг</p>
}

test('нові пропси', () => {
  const { container, rerender } = render(<Weight kg={2} />)
  console.log(container.innerHTML)
  rerender(<Weight kg={3} />)
  console.log(container.innerHTML)
  console.log("той самий об'єкт?", seen[0] === seen[1], '| перший:', seen[0], '| другий:', seen[1])
})
```

```text
<p>2 кг</p>
<p>3 кг</p>
той самий об'єкт? false | перший: { kg: 2 } | другий: { kg: 3 }
```

Перший об'єкт лишився таким, яким був. Отже, пропси описують дані на одну конкретну мить, а наступна мить отримує нові
пропси. Сьогодні нові пропси передає тест функцією `rerender`, а з дня 7 це робитиме стан батька. Якщо дитина хоче
щось змінити, вона просить про це батька функцією, яку той передав їй як проп. Про це теж розповість день 7.

## `children`: вкладене теж є пропом

Теги HTML можна вкладати один в одного, і власні компоненти теж. Усе, що стоїть між відкривним і закривним тегами,
компілятор кладе в проп із назвою `children`. Перший рядок блоку нижче є записом JSX, а під ним стоїть те, що з нього
зробив компілятор. Цей результат дав той самий скрипт `compile-spread.mjs`, якщо в рядок `source` поставити
`` export const x = <Panel title="Посилка"><p>Львів</p></Panel> ``. З виводу ми прибрали рядок `import`, початок
`export const x =` і коментарі `/* @__PURE__ */`, щоб лишився сам виклик:

```text
<Panel title="Посилка"><p>Львів</p></Panel>

_jsx(Panel, {
	title: "Посилка",
	children: _jsx("p", { children: "Львів" })
});
```

Отже, `children` є звичайним пропом, і компонент сам вирішує, де його показати. Завдяки цьому компонент-рамка може не
знати, що в ньому лежатиме. Одна рамка однаково обгортає текст, список або іншу картку.

### Яку форму має `children`

Форма значення залежить від того, що написав батько. Щоб це побачити, зробимо компонент `Panel`, який нічого не
показує, а лише друкує свій проп `children`. Функція `JSON.stringify` перетворює значення на рядок, щоб у виводі був
видний увесь його вміст:

Файл `spa/src/lab/f1-d03/children-shapes.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/children-shapes.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import type { ReactNode } from 'react' // ReactNode означає все, що React уміє показати
import { test } from 'vitest'

function Panel({ children }: { children?: ReactNode }) {
  // Перше слово каже, що це за значення, а далі друкується сам вміст.
  console.log(Array.isArray(children) ? 'масив' : typeof children, JSON.stringify(children))
  return null
}

test('форми children', () => {
  const n = 2
  render(<Panel>Просто текст</Panel>)
  render(<Panel>Посилок: {n}</Panel>)
  render(
    <Panel>
      <p>один</p>
    </Panel>,
  )
  render(<Panel />)
})
```

```text
string "Просто текст"
масив ["Посилок: ",2]
object {"type":"p","key":null,"props":{"children":"один"},"_owner":null,"_store":{}}
undefined undefined
```

Кожен виклик `render` надрукував один рядок, у тому самому порядку. У рядку зі словом `object` лежить елемент, тобто
об'єкт із полем `type`, а поля `_owner` і `_store` є службовими полями React. Таблиця збирає цей вивід:

| Що між тегами | Що лежить у `children` |
|---------------|------------------------|
| лише текст | рядок `"Просто текст"` |
| текст і вираз | масив `["Посилок: ", 2]` |
| один тег, навіть на окремому рядку | один елемент, об'єкт із `type: "p"`, а не масив |
| нічого | `undefined` |

Третій рядок випливає з правила про пробіли з лекції «JSX», розділ «Текст і пробіли»: кінці рядків і відступи навколо
тега компілятор прибирає, тому дитина лишається одна. З цієї таблиці випливає, що писати `children.map(...)`
небезпечно: у трьох випадках із чотирьох `children` не є масивом. Масив дітей, коли він є, у режимі розробки теж
заморожений. Перевіримо це викликом `push`:

Файл `spa/src/lab/f1-d03/children-frozen.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/children-frozen.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import type { ReactNode } from 'react'
import { test } from 'vitest'

function Adds({ children }: { children: ReactNode[] }) {
  try {
    children.push('ще') // спроба дописати значення в отриманий масив
  } catch (error) {
    console.log((error as Error).message)
  }
  return null
}

test('масив дітей заморожено', () => {
  const n = 2
  render(<Adds>Посилок: {n}</Adds>) // між тегами текст і вираз, тому children є масивом
})
```

```text
Cannot add property 2, object is not extensible
```

Масив `["Посилок: ", 2]` уже має елементи з індексами 0 і 1, тому `push` намагається додати елемент з індексом 2, а
заморожений масив цього не дозволяє. Отже, `children` можна лише читати й показувати, як і решту пропсів. Для
перетворення дітей React має окремий набір функцій `Children`, але сторінка `Children` попереджає, що вживають його
нечасто, бо код із ним легко ламається, і радить спершу пошукати інший спосіб.

Тип для пропа `children` зазвичай пишуть `ReactNode`, що означає все, що React уміє показати. Докладно цей тип розбере
день 6. Якщо проп оголошено обов'язковим, то запис `<Panel />` не пройде `tsc`: `TS2741: Property 'children' is
missing`.

### Елемент є лише описом

Є наслідок, який легко пропустити. Запис `<Child />` не викликає функцію `Child`. Він створює елемент, тобто об'єкт з
описом, а React викликає функцію лише тоді, коли цей елемент опиняється в результаті показу. Лекція «Компоненти й
модулі», розділ «Три різні речі: компонент, елемент і вузол DOM», уже показала це на одному компоненті. Тепер
подивимося, що буде, коли елемент передають рамці через `children`. Рамка `Careless` приймає `children`, але не
показує їх, а рамка `Careful` показує:

Файл `spa/src/lab/f1-d03/element-is-description.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/element-is-description.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import type { ReactNode } from 'react'
import { test } from 'vitest'

function Child() {
  console.log('Child викликано')
  return <p>дитина</p>
}
function Careless({ title }: { title: string; children?: ReactNode }) {
  return <h3>{title}</h3>
}
function Careful({ title, children }: { title: string; children?: ReactNode }) {
  return <section><h3>{title}</h3>{children}</section>
}

test('елемент є описом', () => {
  const el = <Child />
  console.log('елемент створено, type:', typeof el.type)
  console.log(render(<Careless title="без children">{el}</Careless>).container.innerHTML)
  console.log(render(<Careful title="з children">{el}</Careful>).container.innerHTML)
})
```

```text
елемент створено, type: function
<h3>без children</h3>
Child викликано
<section><h3>з children</h3><p>дитина</p></section>
```

Перший рядок виводу каже, що в полі `type` елемента лежить сама функція `Child`, але рядка «Child викликано» перед
ним немає. `Careless` отримав елемент і не показав його. Функція `Child` не викликалася, вміст зник, і ніхто про це не
повідомив. Рядок «Child викликано» з'явився лише під час показу `Careful`, бо ця рамка поставила `{children}` у свою
розмітку. Так само виглядає типова помилка в рамці, яка забула вивести `{children}`: заголовок рамки є, а вмісту під
ним немає.

## Умовний рендер: окремого запису немає

**Умовним рендером** називають показ різної розмітки залежно від даних. React не додає для цього нічого свого.
Компонент є функцією, тому вибір робить звичайний JavaScript. Подивимося, що залишає від умов компілятор. Записи
нижче ми знову пропустили через скрипт `compile-spread.mjs`, кожен окремо, з початком `export const x =` у рядку
`source`. Під кожним записом JSX стоїть результат:

```text
<p>{count && <b>нових</b>}</p>

_jsx("p", { children: count && _jsx("b", { children: "нових" }) });

<p>{ok ? <b>так</b> : null}</p>

_jsx("p", { children: ok ? _jsx("b", { children: "так" }) : null });
```

Як і в записі з `Panel`, з виводу прибрано рядок `import`, початок `export const x =` і коментарі `/* @__PURE__ */`.
Оператори лишилися такими, як ви їх написали. Отже, щоб зрозуміти результат, треба знати дві речі: що повертає вираз
JavaScript і що React робить із цим значенням.

У вас є чотири способи вибрати, і всі вони є на сторінці `Conditional Rendering`. Два з них показано нижче
уривками: це рядки з тіла функції компонента, тому окремо вони не запускаються.

**Інструкція `if` з раннім `return`.** Зручно, коли гілки сильно різняться або коли в одній із гілок решта коду не має
сенсу. Функція повертає результат і далі не виконується.

Уривок, окремо не запускається:

```tsx
if (parcels.length === 0) {
  return <p>Посилок немає</p>
}
```

**Тернарний оператор `умова ? а : б`.** Цей оператор вибирає одне з двох значень. Він є виразом, тобто дає значення,
тому його можна писати просто в розмітці у фігурних дужках. Зручно, коли відрізняється маленька частина спільної
розмітки: `<p>{paid ? 'Оплачено' : 'Оплата при отриманні'}</p>`.

**Оператор `умова && значення`.** Зручно, коли потрібно показати щось або нічого: `{isFragile && <b>Крихке</b>}`.
Нижче розберемо його єдину пастку.

**Змінна.** Коли умова складна, значення готують перед `return` звичайним `if`, а в розмітку вставляють змінну:

Уривок, окремо не запускається:

```tsx
let note = null
if (weight > 30) {
  note = <b>Потрібен вантажник</b>
}
return <p>{weight} кг {note}</p>
```

Цей запис найдовший, зате не має обмежень. Інструкцію `if` не можна поставити всередину `{}` у розмітці. Там стоїть
значення поля об'єкта, а `if` значення не дає, тому запис `{if (ok) 'так'}` дає `Unexpected token`, як пояснила лекція
«JSX», розділ «Фігурні дужки: вираз замість значення».

Компонент може також повернути `null`, і тоді він не показує нічого. Сторінка `Conditional Rendering` зауважує, що так
роблять нечасто, бо інший розробник, який вставить такий компонент, може здивуватися. Частіше рішення приймає батько,
який просто не вставляє дитину.

Ще одна властивість спільна для `?:` і `&&`: вони обчислюють лише потрібну частину. Щоб це побачити, функція `make`
друкує рядок щоразу, коли її викликають, і повертає своє ім'я:

Файл `spa/src/lab/f1-d03/lazy-operands.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/lazy-operands.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

function make(name: string) { console.log('обчислено', name); return name }
function Tern({ ok }: { ok: boolean }) {
  return <p>{ok ? make('так') : make('ні')}{ok && make('праворуч')}</p>
}

test('обчислюється лише потрібне', () => {
  console.log(render(<Tern ok={false} />).container.innerHTML)
  console.log(render(<Tern ok={true} />).container.innerHTML)
})
```

```text
обчислено ні
<p>ні</p>
обчислено так
обчислено праворуч
<p>такправоруч</p>
```

При `ok={false}` тернарний оператор викликав лише `make('ні')`, а `&&` не викликав `make('праворуч')` взагалі: ліва
частина хибна, тому праву частину обчислювати не потрібно. При `ok={true}` тернарний оператор викликав лише
`make('так')`, а `&&` цього разу дійшов до правої частини й викликав `make('праворуч')`. Тому запис
`{user && <p>{user.name}</p>}` безпечний: при `user === null` запис `user.name` не виконується взагалі, і помилки
читання поля з `null` не буде.

## Чому `&&` показує нуль

Ось типова ситуація. Картка посилки має показувати напис про невдалі спроби доставки, лише коли такі спроби були.
Розмітка картки містить такий рядок:

Уривок, окремо не запускається:

```tsx
<p>{delivery.attempts && <b>Невдалих спроб: {delivery.attempts}</b>}</p>
```

Виглядає правильно: якщо спроб немає, то нуль хибний, і напису не буде. Напису справді не буде, але на екрані
з'явиться цифра `0`. Простежимо, чому так відбувається, крок за кроком.

Спершу JavaScript обчислює ліву частину виразу, тобто читає `delivery.attempts`, і отримує число `0`. Щоб вирішити, чи
йти далі, він перетворює це число на логічне значення, і з нуля виходить `false`. Тепер вирішальний крок: оператор
повертає **саму ліву частину**, тобто число `0`, а не `false`, і праву частину навіть не обчислює. Далі в дію вступає
компілятор JSX: як ми бачили вище, вираз у фігурних дужках він поклав у поле `children` виклику `_jsx`, тому це поле
отримує число `0`. Нарешті React показує абзац. Число він уміє показати як текст, тому в документі всередині `<p>`
з'являється текстовий вузол `0`.

Багато хто читає `a && b` як логічне «і», результатом якого має бути правда чи неправда. У JavaScript цей оператор
повертає один зі своїх **операндів**, тобто одне зі значень ліворуч і праворуч від нього, і нічого в ньому не
перетворює. Стандарт ECMAScript описує його так: якщо ліва частина після перетворення хибна, повернути ліву частину.
В інших випадках результатом стає права частина.

Лекція «JSX», розділ «Що React робить зі значенням у дужках», уже показувала, що React робить з різними значеннями.
Разом із поведінкою `&&` це дає повну таблицю. Щоб її отримати, покажемо запис `<p>{v && <b>так</b>}</p>` із кожним
значенням і надрукуємо абзац, який вийшов. Масив `cases` містить пари, тобто кортежі з лекції «TypeScript:
дженерики»: перший елемент пари є підписом для виводу, а другий є самим значенням. Метод `querySelector('p')` шукає
абзац і для `tsc` може повернути `null`, якщо абзацу немає. Знак `!` після виклику обіцяє компілятору, що абзац
точно знайдено. Докладніше про цей знак ідеться нижче, у розділі «Де ця перевірка закінчується»:

Файл `spa/src/lab/f1-d03/and-values.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/and-values.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

// Тип any стоїть лише для досліду, бо в змінну v потраплять значення різних типів.
function Show({ v }: { v: any }) {
  return <p>{v && <b>так</b>}</p>
}

const cases: [string, unknown][] = [
  ['0', 0], ['-0', -0], ['0n', 0n], ['NaN', NaN], ["''", ''], ['false', false], ['null', null],
  ['undefined', undefined], ['2', 2], ['-1', -1], ["'0'", '0'], ['[]', []], ['{}', {}],
]

test('що показує &&', () => {
  for (const [label, v] of cases) {
    const p = render(<Show v={v} />).container.querySelector('p')!
    // childNodes містить усе, що лежить в абзаці: елементи й шматки тексту. Кожен з них називають вузлом.
    console.log(label, '|', p.outerHTML, '| вузлів:', p.childNodes.length)
  }
})
```

```text
0 | <p>0</p> | вузлів: 1
-0 | <p>0</p> | вузлів: 1
0n | <p>0</p> | вузлів: 1
Received NaN for the `children` attribute. If this is expected, cast the value to a string.
NaN | <p>NaN</p> | вузлів: 1
'' | <p></p> | вузлів: 0
false | <p></p> | вузлів: 0
null | <p></p> | вузлів: 0
undefined | <p></p> | вузлів: 0
2 | <p><b>так</b></p> | вузлів: 1
-1 | <p><b>так</b></p> | вузлів: 1
'0' | <p><b>так</b></p> | вузлів: 1
[] | <p><b>так</b></p> | вузлів: 1
{} | <p><b>так</b></p> | вузлів: 1
```

Рядок зі словами `Received NaN` є попередженням, яке друкує сам React. Таблиця групує той самий вивід і пояснює кожну
групу:

| Значення `v` | Розмітка | Вузлів у `<p>` | Чому |
|--------------|----------|----------------|------|
| `0`, `-0`, `0n` | `<p>0</p>` | 1 | хибне число повернулося, а число React показує |
| `NaN` | `<p>NaN</p>` | 1 | те саме, і React ще додає попередження |
| `''` | `<p></p>` | 0 | порожній рядок повернувся, показувати нічого |
| `false`, `null`, `undefined` | `<p></p>` | 0 | значення повернулося, React його пропускає |
| `2`, `-1` | `<p><b>так</b></p>` | 1 | істинне, результатом стала права частина |
| `'0'` | `<p><b>так</b></p>` | 1 | непорожній рядок істинний |
| `[]`, `{}` | `<p><b>так</b></p>` | 1 | будь-який об'єкт істинний, навіть порожній |

Запис `0n` у таблиці означає нуль типу BigInt, окремого типу для великих цілих чисел. З таблиці видно, що пастка
стосується саме чисел. Найчастіше вона трапляється у двох формах: `{count && …}` і `{items.length && …}`. Сторінка
`Conditional Rendering` прямо радить не ставити число ліворуч від `&&`.

Рядок про `-1` нагадує про ще одну відмінність. Перевірка `count > 0` і перевірка на істинність поводяться по-різному
для від'ємних чисел, тому варто написати саме те порівняння, яке означає ваша умова.

**Як виправити.** Умова має бути логічним значенням, тобто `true` або `false`:

| Запис | При `attempts = 0` |
|-------|--------------------|
| `{attempts > 0 && <b>…</b>}` | `false`, нічого не показано |
| `{Boolean(attempts) && <b>…</b>}` | `false`, нічого не показано |
| `{attempts ? <b>…</b> : null}` | `null`, нічого не показано |

**Сусідні оператори.** Той самий принцип «повернути операнд» діє в `||` і `??`, і різниця між ними теж полягає в нулі.
Запис `0 || 'немає'` дає `'немає'`, бо нуль хибний. Запис `0 ?? 'немає'` дає `0`, бо оператор `??` замінює лише `null`
і `undefined`.

**Хто це ловить.** Автоматичні перевірки коду цього не ловлять. Запустимо їх на файлі, який містить цю помилку. Запис
`$?` друкує код виходу попередньої команди. Команда `tsc` перевіряє весь проєкт, тому код виходу 0 ви отримаєте лише
тоді, коли вже дописали `// @ts-nocheck` у файли цієї лекції з навмисними помилками:

Файл `spa/src/Attempts.tsx`:

```tsx
// файл src/Attempts.tsx
export function Attempts({ attempts }: { attempts: number }) {
  return <p>{attempts && <b>Невдалих спроб: {attempts}</b>}</p>
}
```

```text
$ npx tsc --noEmit -p tsconfig.app.json; echo "код виходу tsc: $?"
код виходу tsc: 0
$ npx eslint src/Attempts.tsx; echo "код виходу ESLint: $?"
код виходу ESLint: 0
```

Обидві програми не надрукували жодного зауваження, а код виходу 0 означає, що вони не знайшли помилок. `tsc` пропускає
цей запис, бо тип виразу є «число або елемент», а число є дозволеним умістом розмітки. ESLint із наборами
`typescript-eslint` recommended і `react-hooks` recommended теж мовчить. Сторінка не падає, а лише показує зайвий
символ. Тому цю помилку знаходить лише приклад у тесті, де число дорівнює нулю. Як його написати, розказано нижче, у
розділі про рецепт.

## Варіанти стану: проп, який описує одну з кількох форм

Тепер третя потреба. У лекції «TypeScript: основи» ви описали етапи доставки **розрізнюваним об'єднанням**, тобто
типом із кількох варіантів, у кожному з яких спільне поле має свій конкретний рядок. Додамо кур'єрові лічильник спроб.
Тип покладемо в окремий модуль, бо його імпортуватимуть кілька файлів цієї лекції:

Файл `spa/src/lab/f1-d03/delivery.ts`:

```ts
export type Delivery =
  | { stage: 'packing' }
  | { stage: 'onTheWay'; courier: string; attempts: number }
  | { stage: 'delivered'; signedBy: string }
```

Такий тип добре підходить для пропа: компонент мусить розібрати кожен варіант окремо, а батько не зможе передати
безглуздий об'єкт, у якому поля не відповідають етапу. Для значення типу `Delivery` запис
`{ stage: 'packing', courier: 'Ігор' }` дає `TS2353`, бо в посилки, яку пакують, кур'єра немає. Запис
`{ stage: 'onTheWay' }` дає `TS2322`, бо посилці в дорозі бракує полів `courier` і `attempts`.

Ось рамка й сама картка. Рамка отримує місто й вкладений вміст, а картка вибирає вміст за полем `stage`. Картку
позначено словом `export`, бо нижче її покаже окремий файл тестів:

Файл `spa/src/lab/f1-d03/ParcelStatus.tsx`:

```tsx
import type { ReactNode } from 'react'
import type { Delivery } from './delivery'

function Panel({ city, children }: { city: string; children: ReactNode }) {
  return (
    <section className="panel">
      <h3>Посилка до міста {city}</h3>
      {children}
    </section>
  )
}

export function ParcelStatus({ city, delivery }: { city: string; delivery: Delivery }) {
  console.log('виклик для міста', city)
  if (delivery.stage === 'packing') {
    return <Panel city={city}><p>Посилку пакують</p></Panel>
  }
  if (delivery.stage === 'delivered') {
    return <Panel city={city}><p>Отримала: {delivery.signedBy}</p></Panel>
  }
  return (
    <Panel city={city}>
      <p>Везе кур'єр {delivery.courier}</p>
      {delivery.attempts > 0 && <p>Невдалих спроб: {delivery.attempts}</p>}
    </Panel>
  )
}
```

### Що знає компілятор у кожному рядку

Як компілятор після перевірки уточнює тип змінної, тобто що таке **звуження**, розібрала лекція «TypeScript: основи»,
розділ «Звуження: `if` як доказ для компілятора». У картці воно працює так само. На початку функції `delivery` може
бути будь-яким із трьох варіантів, тому читати можна лише `stage`. Усередині першого `if` компілятор знає, що це
варіант `packing`. Після цього `if` стоїть `return`, тому код нижче виконується лише для решти варіантів. Компілятор
це враховує: варіант `packing` викреслено. Після другого `if` лишається один варіант, `onTheWay`, тому в останньому
`return` читати `courier` можна без жодної перевірки.

Перевіримо обидва твердження маленькою функцією з тими самими перевірками. У гілці `packing` вона навмисно читає
`courier`, а в останньому рядку читає `courier` без перевірки:

Файл `spa/src/lab/f1-d03/narrowing.ts`, запуск з теки `spa`: `npx tsc --noEmit -p tsconfig.app.json`:

```ts
import type { Delivery } from './delivery'

export function courierOf(delivery: Delivery) {
  if (delivery.stage === 'packing') {
    return delivery.courier // у варіанті packing кур'єра немає
  }
  if (delivery.stage === 'delivered') {
    return delivery.signedBy
  }
  return delivery.courier // тут лишився лише варіант onTheWay
}
```

```text
src/lab/f1-d03/narrowing.ts(5,21): error TS2339: Property 'courier' does not exist on type '{ stage: "packing"; }'.
```

Помилка одна, на п'ятому рядку, тобто в гілці `packing`. Останній рядок функції компілятор прийняв без помилки, бо
там лишився лише варіант `onTheWay`, у якому поле `courier` є. Помилка тут навмисна, тому після запуску допишіть
першим рядком файла `narrowing.ts` коментар `// @ts-nocheck`.

### Де ця перевірка закінчується

**Розкладати об'єкт треба після перевірки.** Функція `early` нижче розкладає об'єкт до перевірки, а функція `late`
робить те саме всередині гілки `onTheWay`:

Файл `spa/src/lab/f1-d03/destructure.ts`, запуск з теки `spa`: `npx tsc --noEmit -p tsconfig.app.json`:

```ts
import type { Delivery } from './delivery'

export function early(delivery: Delivery) {
  const { stage, courier } = delivery // до перевірки
  return stage + courier
}
export function late(delivery: Delivery) {
  if (delivery.stage === 'onTheWay') {
    const { stage, courier } = delivery // після перевірки
    return stage + courier
  }
  return ''
}
```

```text
src/lab/f1-d03/destructure.ts(4,18): error TS2339: Property 'courier' does not exist on type 'Delivery'.
```

Помилку отримала лише функція `early`, бо на початку функції поле `courier` є не в усіх варіантах. У функції `late`
той самий запис стоїть після перевірки, і помилки немає. Помилка тут навмисна, тому після запуску допишіть першим
рядком файла `destructure.ts` коментар `// @ts-nocheck`.

**Новий варіант компілятор помітить не завжди.** Додамо четвертий етап, `{ stage: 'lost'; lastSeen: string }`, і
напишемо дві картки, які про нього не знають. Обидві розбирають `packing` і `onTheWay`, а решту віддають останній
гілці. Остання гілка картки `Reads` читає поле, а остання гілка картки `Silent` жодного поля не читає. Тип із новим
варіантом оголошено просто в цьому файлі, щоб не міняти спільний модуль `delivery.ts`:

Файл `spa/src/lab/f1-d03/new-variant.test.tsx`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

type Delivery =
  | { stage: 'packing' }
  | { stage: 'onTheWay'; courier: string; attempts: number }
  | { stage: 'delivered'; signedBy: string }
  | { stage: 'lost'; lastSeen: string } // новий варіант

function Reads({ delivery }: { delivery: Delivery }) {
  if (delivery.stage === 'packing') return <p>Посилку пакують</p>
  if (delivery.stage === 'onTheWay') return <p>Везе кур'єр {delivery.courier}</p>
  return <p>Отримала: {delivery.signedBy}</p> // тут лишилися delivered і lost
}
function Silent({ delivery }: { delivery: Delivery }) {
  if (delivery.stage === 'packing') return <p>Посилку пакують</p>
  if (delivery.stage === 'onTheWay') return <p>Везе кур'єр {delivery.courier}</p>
  return <p>Отримано</p> // тут теж лишилися delivered і lost
}

test('новий варіант', () => {
  const lost: Delivery = { stage: 'lost', lastSeen: 'Київ' }
  console.log(render(<Reads delivery={lost} />).container.innerHTML)
  console.log(render(<Silent delivery={lost} />).container.innerHTML)
})
```

Спершу перевіримо файл компілятором. Про картку `Reads` він повідомляє проблему, а про картку `Silent` не повідомляє
нічого:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d03/new-variant.test.tsx(14,33): error TS2339: Property 'signedBy' does not exist on type '{ stage: "delivered"; signedBy: string; } | { stage: "lost"; lastSeen: string; }'.
  Property 'signedBy' does not exist on type '{ stage: "lost"; lastSeen: string; }'.
```

Тепер запустимо той самий файл у Vitest. Vitest не зважає на помилку типів, запускає обидві картки для загубленої
посилки й друкує таке:

```text
$ npx vitest run src/lab/f1-d03/new-variant.test.tsx --disable-console-intercept
<p>Отримала: </p>
<p>Отримано</p>
```

Перший рядок надрукувала картка `Reads`. Її помилку можна знайти ще до запуску, бо `tsc` про неї повідомив. Другий
рядок надрукувала картка `Silent`. Отже, якщо остання гілка просто показує напис «Отримано» й жодного поля не читає,
помилки не буде, і загублена посилка на екрані стане отриманою. Для таких випадків у лекції «TypeScript: основи»,
розділ «Розрізнюване об'єднання: варіанти зі спільним полем», є прийом із типом `never`, який змушує компілятор
перевірити, що всі варіанти розібрано. Помилка у файлі `new-variant.test.tsx` навмисна, тому після запусків допишіть
першим рядком цього файла коментар `// @ts-nocheck`.

**Під час роботи типів немає.** Vitest і Vite лише вирізають типи й запускають код, про що розповідала лекція «Проєкт:
Vite, лінт, TypeScript», розділ «Перетворення лише вирізає типи й нічого не перевіряє». Тому Vitest запустить і код
із помилкою типів, а результат залежить від того, що цей код робить із відсутнім полем. Обидві картки нижче читають поле
`courier` у гілці `packing`, де його немає. Картка `Soft` лише вставляє це поле в розмітку, а картка `Hard` ще й
викликає на ньому метод `toUpperCase`:

Файл `spa/src/lab/f1-d03/no-types-at-runtime.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/no-types-at-runtime.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'
import type { Delivery } from './delivery'

function Soft({ delivery }: { delivery: Delivery }) {
  if (delivery.stage === 'packing') return <p>Везе кур'єр {delivery.courier}</p>
  return null
}
function Hard({ delivery }: { delivery: Delivery }) {
  if (delivery.stage === 'packing') return <p>{delivery.courier.toUpperCase()}</p>
  return null
}

test('типів під час роботи немає', () => {
  console.log(render(<Soft delivery={{ stage: 'packing' }} />).container.innerHTML)
  try {
    render(<Hard delivery={{ stage: 'packing' }} />)
  } catch (error) {
    console.log((error as Error).message)
  }
})
```

```text
<p>Везе кур'єр </p>
Cannot read properties of undefined (reading 'toUpperCase')
```

Команда `tsc` скаржиться на обидві картки, а тест проходить:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f1-d03/no-types-at-runtime.test.tsx(7,69): error TS2339: Property 'courier' does not exist on type '{ stage: "packing"; }'.
src/lab/f1-d03/no-types-at-runtime.test.tsx(11,57): error TS2339: Property 'courier' does not exist on type '{ stage: "packing"; }'.
```

Картка `Soft` читає відсутнє поле, отримує `undefined`, а React його пропускає, тому рядок просто лишається без імені.
Картка `Hard` намагається викликати метод на `undefined` і падає. Отже, таку помилку шукають через `tsc` і підкреслення
в редакторі, а не чекають, поки щось упаде в браузері. Помилки у файлі `no-types-at-runtime.test.tsx` навмисні, тому
після запусків допишіть першим рядком цього файла коментар `// @ts-nocheck`.

**Необов'язкові поля цього не дають.** Тип `{ stage: string; courier?: string }` компілюється, але компілятор не
пов'язує `stage` із `courier`. Перевірка `stage` тут нічого не уточнює:

Файл `spa/src/lab/f1-d03/loose-type.ts`, запуск з теки `spa`: `npx tsc --noEmit -p tsconfig.app.json`:

```ts
type LooseDelivery = { stage: string; courier?: string }

export function shout(delivery: LooseDelivery) {
  if (delivery.stage === 'onTheWay') {
    return delivery.courier.toUpperCase()
  }
  return ''
}
```

```text
src/lab/f1-d03/loose-type.ts(5,12): error TS18048: 'delivery.courier' is possibly 'undefined'.
```

Компілятор каже лише, що `courier` може бути `undefined`, а цю скаргу легко заглушити знаком `!`: запис
`delivery.courier!.toUpperCase()` компілюється без помилок. Знак `!` є обіцянкою компілятору, що значення є, і
компілятор вірить їй без перевірки. Якщо обіцянка хибна, під час роботи код упаде так само, як картка `Hard` вище.
Документація TypeScript у розділі `Discriminated unions` радить саме такий висновок: зв'язок між полями треба описати
в типі, а не обіцяти його знаком оклику. Помилка у файлі `loose-type.ts` навмисна, тому після запуску допишіть першим
рядком цього файла коментар `// @ts-nocheck`.

## Покроковий приклад: чотири посилки

Покажемо картку `ParcelStatus` з файла `ParcelStatus.tsx` вище з чотирма різними наборами даних і подивимося, що
вийшло. Файл тестів лежить поруч із нею і тому імпортує її записом `'./ParcelStatus'`:

Файл `spa/src/lab/f1-d03/four-parcels.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/four-parcels.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'
import { ParcelStatus } from './ParcelStatus'

test('чотири посилки', () => {
  const { container } = render(
    <>
      <ParcelStatus city="Львів" delivery={{ stage: 'packing' }} />
      <ParcelStatus city="Одеса" delivery={{ stage: 'onTheWay', courier: 'Ігор', attempts: 0 }} />
      <ParcelStatus city="Київ" delivery={{ stage: 'delivered', signedBy: 'Оксана' }} />
      <ParcelStatus city="Рівне" delivery={{ stage: 'onTheWay', courier: 'Ігор', attempts: 2 }} />
    </>,
  )
  // Для кожної картки друкуємо вміст її тега section, тобто те, що Panel поклала всередину рамки.
  container.querySelectorAll('section').forEach((section) => console.log(section.innerHTML))
})
```

Перші чотири рядки виводу надрукував `console.log` у тілі `ParcelStatus`, а наступні чотири надрукував останній рядок
тесту:

```text
виклик для міста Львів
виклик для міста Одеса
виклик для міста Київ
виклик для міста Рівне
<h3>Посилка до міста Львів</h3><p>Посилку пакують</p>
<h3>Посилка до міста Одеса</h3><p>Везе кур'єр Ігор</p>
<h3>Посилка до міста Київ</h3><p>Отримала: Оксана</p>
<h3>Посилка до міста Рівне</h3><p>Везе кур'єр Ігор</p><p>Невдалих спроб: 2</p>
```

Функція одна, а викликів чотири, і кожен виклик отримав власний об'єкт пропсів. Жодна картка нічого не пам'ятає, тому
те саме `delivery` завжди дає ту саму розмітку. Простежимо картку для Одеси крок за кроком.

Спершу тег у тесті компілятор перетворив на виклик `_jsx(ParcelStatus, { city: 'Одеса', delivery: {…} })`, і цей
виклик створив елемент, тобто лише опис. Коли `render` попросив показати фрагмент, React дійшов до цього елемента,
викликав функцію `ParcelStatus` і передав їй об'єкт пропсів. У функції перший `if` порівнює `'onTheWay' === 'packing'`
і отримує `false`, тому функція йде далі. Другий `if` порівнює `'onTheWay' === 'delivered'`, теж отримує `false`, і
функція доходить до останнього `return`. Там обчислюється вираз `delivery.attempts > 0 && …`. Порівняння `0 > 0` дає
`false`, тому оператор `&&` повертає `false`, а елемент абзацу про спроби навіть не створюється. Функція повертає
елемент `Panel`, у полі `children` якого лежить масив із двох значень: елемента абзацу з кур'єром і `false`. Далі
React викликає функцію `Panel` і отримує від неї `section`. Для абзацу з кур'єром він створює вузол у документі, а для
`false` не створює нічого.

Для Рівного крок із `&&` дає інший результат: `2 > 0` дає `true`, оператор повертає праву частину, і картка отримує
другий абзац. Якби ліворуч від `&&` стояло саме `delivery.attempts`, то для Одеси цей крок повернув би `0`, і в
картці з'явилася б цифра.

У завданні дня подібні картки стоять поруч, в один ряд. Їх ставить у ряд стиль `display: "flex"` на спільному
батьку. Як це виглядає в браузері, ми не перевіряли: тести дивляться на текст, ролі й значення `style`.

## Рецепт: приклад на кожен варіант

Рецепт із книжки How to Design Programs, який лекція «Компоненти й модулі» розібрала в розділі «Рецепт: компонент
проєктують як функцію», не змінюється. Сьогодні уточнюється лише один його крок. У розділах про так звані
**itemizations**, тобто описи даних на зразок «це значення є одним із таких варіантів», книжка наполягає на зв'язку
між даними й кодом. Скільки варіантів в описі даних, стільки гілок у функції й щонайменше стільки прикладів.
Якщо у варіанті є межа, приклад беруть і на межі. Для числа спроб межею є нуль.

| Крок рецепта | Для картки посилки |
|--------------|--------------------|
| опис даних | тип `Delivery`: три варіанти, значення кожного поля пояснено в коментарі |
| призначення й сигнатура | одне речення над функцією й тип пропсів у коді |
| приклади | щонайменше один на варіант, плюс межа: `attempts: 0` і `attempts: 2` |
| перелік вхідних даних | коментар у тілі: що саме доступно в кожній гілці |
| тіло | одна гілка на кожен варіант |
| перевірка | Vitest запускає приклади, а `tsc` перевіряє типи |

### Як перевірити, що нуля немає

Запит `queryByText('0')` повертає `null`, якщо такого елемента немає. Але він шукає елемент, власний текст якого
цілком збігається з рядком, і від цього залежить, чи спіймає приклад пастку. Власним текстом елемента тут називають
лише ті шматки тексту, які лежать у ньому безпосередньо, без тексту вкладених елементів. Обидва компоненти нижче
показують зайвий нуль, але по-різному. Запис `?.tagName` дає назву тега знайденого елемента або `undefined`, якщо
запит повернув `null`, а `?? null` замінює `undefined` на `null`, щоб у виводі було видно, що нічого не знайдено:

Файл `spa/src/lab/f1-d03/query-zero.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/query-zero.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { cleanup, render, screen } from '@testing-library/react'
import { test } from 'vitest'

const attempts = 0
function A() {
  return <article>{attempts && <b>спроб: {attempts}</b>}<p>Посилку пакують</p></article>
}
function B() {
  return <article><p>Спроб: {attempts && <b>{attempts}</b>}</p></article>
}

test('пошук нуля', () => {
  const a = render(<A />)
  console.log('A:', screen.queryByText('0')?.tagName ?? null, '|', a.container.textContent)
  cleanup() // запит шукає в усьому документі, тому перед другим показом прибираємо перший
  const b = render(<B />)
  console.log('B:', screen.queryByText('0')?.tagName ?? null, '|', b.container.textContent)
})
```

```text
A: ARTICLE | 0Посилку пакують
B: null | Спроб: 0
```

Кожен рядок виводу містить результат запиту, а після риски весь текст картки, і в обох картках там є зайвий нуль. У
випадку `A` запит знайшов `<article>`. Нуль лежить прямо в `<article>`, а текст «Посилку пакують» лежить в абзаці й
належить абзацу, тому власний текст `<article>` дорівнює саме `0`. У випадку `B` нуль лежить в абзаці поруч зі словом
«Спроб:», тому власний текст абзацу дорівнює `Спроб: 0`. Запит не знайшов нічого, і приклад, який чекає `null`, був
би зелений, хоча помилка є. Отже, якщо нуль може стояти поруч з іншим текстом у тому самому елементі, порівнюйте весь
текст елемента. Для цього є перевірка `toHaveTextContent` з пакета `@testing-library/jest-dom`, який ви поставили за
лекцією «Компоненти й модулі», розділ «Рецепт: компонент проєктують як функцію».

Такий приклад проходить і на заглушці `return null`, бо на порожній сторінці нуля теж немає. Лекція «JSX», розділ
«Рецепт: приклад на кожну гілку», вже пояснювала, що приклад на відсутність нічого не доводить без пари, де елемент
є. Тому поруч потрібен приклад, де значок справді показано.

### Як заготовка перевіряє, що стану немає

Файл перевірок дня читає текст вашого компонента як рядок, записом `import source from "./StatusCard.tsx?raw"`. Суфікс
`?raw` просить Vite віддати вміст файла рядком, а не виконувати його. Потім перевірка шукає в цьому рядку слова
`useState` і `useReducer`. Так само файл `recipe.test.tsx` читає ваші коментарі над компонентами.

Подивитися на картки можна запуском `npm run dev` за адресою `/f1-d03.html`. Сервер розробки Vite віддає HTML-файл із
кореня проєкту за його іменем. Це можна перевірити програмою `curl`, яка робить запит до сервера й друкує відповідь.
Поки працює `npm run dev`, запустіть в іншому терміналі дві команди. Файл `f1-d03.html` має вже лежати в корені
`spa/`, а програма `grep` залишає з відповіді лише адресу скрипта сторінки:

Команди для термінала, з будь-якої теки:

```bash
curl -s http://localhost:5173/f1-d03.html | grep -o 'src="/src[^"]*"'
curl -s http://localhost:5173/no-such.html | grep -o 'src="/src[^"]*"'
```

```text
src="/src/lessons/f1-d03/preview.tsx"
src="/src/main.tsx"
```

Перший запит повернув саме файл `f1-d03.html`, бо лише він підключає `preview.tsx`. Файла `no-such.html` у проєкті
немає, але сервер не повідомив про помилку, а віддав `index.html`, який підключає `main.tsx`. Отже, якщо за адресою
`/f1-d03.html` ви бачите стартову сторінку проєкту, то файл лежить не в корені `spa/`. Ці дві команди ми запускали
з власним файлом `f1-d03.html`, який підключає `preview.tsx`, а сервер розробки в нас працював на іншому порту, бо
5173 був зайнятий. Від номера порту вивід не залежить. Саму сторінку в браузері ми не відкривали.

## Хто яку помилку ловить

| Помилка | Компілятор JSX | `tsc` | React під час роботи |
|---------|----------------|-------|----------------------|
| `{count && <Badge />}` при нулі | пропускає | мовчить | показує `0` |
| читання `courier` у гілці `packing` | пропускає | `TS2339` | порожнє місце або `TypeError` |
| `props.title = 'x'` | пропускає | мовчить | у розробці `TypeError`, у збірці тихо змінює |
| `props.parcel.city = 'x'`, вкладений об'єкт | пропускає | мовчить | мовчить, дані батька зіпсовано |
| обов'язкового пропа немає | пропускає | `TS2741` | у пропі `undefined` |
| зайвий проп | пропускає | `TS2322` | компонент його не прочитає |
| рамка не виводить `{children}` | пропускає | `TS6133`, якщо проп розкладено в параметрах | мовчить, вміст зникає |
| `{if (ok) 'так'}` | `Unexpected token` | `TS1109` | до запуску не дійде |

Рядок про рамку досі не мав прикладу. Рамка `Frame` розкладає `children` у параметрах, але не виводить його:

Файл `spa/src/Frame.tsx`:

```tsx
// файл src/Frame.tsx
import type { ReactNode } from 'react'

export function Frame({ title, children }: { title: string; children: ReactNode }) {
  return <h3>{title}</h3>
}
```

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/Frame.tsx(4,32): error TS6133: 'children' is declared but its value is never read.
```

Запис `(4,32)` вказує на четвертий рядок файла, де в параметрах стоїть `children`. Ця перевірка вмикається
налаштуванням `noUnusedParameters`, яке шаблон Vite записав у `tsconfig.app.json`. Отже, забуте `{children}`
компілятор знайде лише тоді, коли проп названо в параметрах. Рамка `Careless` вище не називає `children` у параметрах,
тому `tsc` на неї не скаржиться, і таку помилку може виявити лише приклад у тесті. Помилка у файлі `Frame.tsx`
навмисна, тому після запуску допишіть першим рядком цього файла коментар `// @ts-nocheck`.

Перші чотири рядки таблиці показують, що жоден інструмент окремо не ловить усіх помилок. Читання `courier` у гілці
`packing` ловить `tsc`, а решту трьох помилок видно лише з того, що програма робить, тобто з прикладів.

## Типові хибні уявлення

**«Пропси приходять рядками, як атрибути HTML».** Рядком є лише значення в лапках. Значення у фігурних дужках
приходить таким, яким воно є: числом, масивом, об'єктом або функцією.

**«`&&` повертає `true` або `false`».** Він повертає один зі своїх операндів. При хибній лівій частині він повертає
саме її.

**«React показує все, що йому віддали».** Числа й рядки він показує. Значення `false`, `true`, `null` і `undefined`
він пропускає. Слова `false` на екрані не буде ніколи, якщо не написати його рядком.

**«Заморожені пропси захищені».** Заморожено один рівень і лише в режимі розробки. Вкладені об'єкти змінюються без
помилки, а у збірці для користувачів заморожування немає взагалі.

**«`<Child />` викликає функцію `Child`».** Цей запис створює лише опис. Функцію викликає React, і лише тоді, коли
опис потрапив у результат показу.

**«`children` завжди масив».** Масив буває лише при кількох дітях. Один елемент приходить сам по собі, а без дітей там
`undefined`.

**«Якщо типи правильні, то показ правильний».** Тип `Delivery` не помітить нуля на екрані й не помітить новий варіант,
коли остання гілка не читає полів. Це завдання прикладів.

## Як це проявиться далі в React

- **День 4, списки й ключі.** Запис `{items.length && <ul>…</ul>}` є тією самою пасткою з нулем, а елементи масиву в
  `children` отримають ключі.
- **День 5, чистота й дерево.** Компонент `Views` із цієї лекції буде прикладом нечистого компонента, а `<StrictMode>`
  покаже таку помилку раніше, бо викличе функцію двічі.
- **День 6, TypeScript у React.** Ви побачите тип `ReactNode` докладно й типи пропсів тегів HTML.
- **День 7, події й стан.** Функція стане пропом, і саме через неї дитина проситиме батька змінити дані. Нові пропси
  приходитимуть не від `rerender`, а зі стану батька.
- **День 10, стан як набір станів екрана.** Те саме розрізнюване об'єднання стане описом стану, а не лише пропа.
- **День 12, спільний стан і скидання стану.** React пов'язує стан компонента з його позицією в дереві, а `false` чи
  `null` теж займають позицію серед дітей. Той день покаже, що від цього залежить, чи збережеться стан.
- **Фаза 3, серверний стан.** Результат `useQuery` у TanStack Query теж є розрізнюваним об'єднанням, тому в гілці
  успіху компілятор знає, що `data` є.

## Перевірте себе

**1. Що отримає функція `Label` для запису `<Label city="Львів" weight={2} fragile />`?**

<details><summary>Відповідь</summary>

Один об'єкт `{ city: 'Львів', weight: 2, fragile: true }`. Значення в лапках прийшло рядком, значення в дужках прийшло
числом, а атрибут без значення дав `true`.

</details>

**2. Компонент оголошено як `function Box({ size = 100 })`. Яким буде `size` для `<Box size={null} />` і чому?**

<details><summary>Відповідь</summary>

`null`. Запасне значення спрацьовує лише тоді, коли пропа немає або він дорівнює `undefined`. Значення `null` є
справжнім значенням.

</details>

**3. Чому компонент не повинен писати `parcel.city = parcel.city.toUpperCase()`, адже помилки не буде?**

<details><summary>Відповідь</summary>

`Object.freeze` заморожує лише сам об'єкт пропсів, а `parcel` лежить уже рівнем нижче, тому запис проходить. Але цей
об'єкт належить батькові, тому зміну побачать сам батько й інші компоненти, а результат показу почне залежати від
порядку компонентів. Нове значення обчислюють у нову змінну.

</details>

**4. Рамка `Careless` не виводить `children`. Чи викликається функція вкладеного компонента?**

<details><summary>Відповідь</summary>

Ні. Запис `<Child />` створив лише елемент. React викликає функцію `Child` тоді, коли елемент потрапляє в результат
показу, а тут він туди не потрапив. Вміст зникає без жодного повідомлення.

</details>

**5. Що покаже `<p>{items.length && <b>є</b>}</p>` для порожнього масиву і для масиву з двох рядків? Як виправити?**

<details><summary>Відповідь</summary>

Для порожнього масиву покаже `0`, бо `&&` повернув ліву частину, а числа React показує. Для двох рядків покаже
`<b>є</b>`. Виправлення: `items.length > 0 && <b>є</b>`, тоді ліворуч стоїть логічне значення, а `false` React
пропускає.

</details>

**6. Чому `const { stage, courier } = delivery` не компілюється на початку функції, а всередині гілки компілюється?**

<details><summary>Відповідь</summary>

На початку `delivery` може бути будь-яким варіантом, а поле `courier` є не в усіх. Після перевірки `stage` компілятор
звужує тип до одного варіанта, у якому `courier` є.

</details>

**7. Приклад перевіряє `queryByText('0')` на `null` і зелений. Чи означає це, що нуля на екрані немає?**

<details><summary>Відповідь</summary>

Ні. Запит шукає елемент, власний текст якого цілком дорівнює `0`. Якщо нуль стоїть поруч із текстом у тому самому
елементі, запит його не знайде. Крім того, такий приклад проходить на заглушці, тому він потребує пари, де значення
справді показано.

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| пропси | вхідні дані компонента, один об'єкт-аргумент його функції |
| батько, дитина | компонент, у розмітці якого стоїть тег, і компонент, який цей тег описує |
| деструктуризація | запис, який розкладає поля об'єкта на окремі змінні |
| запасне значення | значення пропа, яке діє, коли проп відсутній або дорівнює `undefined` |
| `children` | проп, у якому лежить те, що вкладено між тегами |
| рендер | виклик функції компонента, який дає опис розмітки |
| умовний рендер | показ різної розмітки залежно від даних засобами JavaScript |
| операнд | значення, до якого застосовано оператор |
| розрізнюване об'єднання | тип із кількох варіантів зі спільним полем, яке в кожному варіанті має свій літерал |
| звуження | уточнення типу змінної компілятором після перевірки |
| itemization | у книжці How to Design Programs опис даних на зразок «одне з таких варіантів» |

## Що читати далі

- [Розбір читання до цього дня](../reading/f1-d03-reading.md): що саме написано в матеріалах дня й де що шукати.
- Logical AND (&&): сторінка MDN про те, що саме повертає оператор.
- Binary Logical Operators: розділ стандарту ECMAScript, де записано цей самий алгоритм, а поруч ToBoolean, тобто
  перелік хибних значень.
- Discriminated unions: розділ документації TypeScript про звуження за спільним полем.
- Keeping Components Pure: сторінка React, яку ви читатимете в день 5.

---

Лекцію написано для цього плану. Вона спирається на документацію React, Testing Library, TypeScript і Vite, сторінки
MDN, стандарт ECMAScript і переказує рецепт із книжки How to Design Programs. Усе переказано своїми словами, а права
на ці тексти належать їхнім авторам.
