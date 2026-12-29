# Розбір читання. Фаза 1, день 3. Пропси й умовний рендер

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де в чужих текстах що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Читайте в такому порядку: спершу лекцію, потім `Passing Props to a Component` і `Conditional Rendering`. Далі
подивіться потрібні частини `Queries: About`, бо ваші приклади вживають саме ці запити. Наприкінці прочитайте розділи
книжки: розділ `3.1` ви вже знаєте, а новий для вас `4.5` пояснює, чому гілок і прикладів у компонента стільки,
скільки варіантів у даних. Специфікацій у сьогоднішньому читанні немає.

Приклади в документації React написані на JavaScript у файлах `.js`, а ваш проєкт написано на TypeScript у файлах
`.tsx`. Тому, переносячи приклад зі сторінки у свій проєкт, ми дописуємо типи пропсів, а слова `export default`
прибираємо, бо функція лежить у тому самому файлі, що й тест. Короткі фрагменти коду зі сторінок react.dev наведено з
підписом, звідки вони, за ліцензією CC BY 4.0, а фрагменти зі сторінок Testing Library наведено за ліцензією MIT.

Приклади цього розбору, як і приклади лекції, запущено на React 19.3 у Vitest під jsdom, тобто в імітації браузера
всередині Node, а не в самому браузері. Кожен приклад тут є окремим файлом тестів у теці `spa/src/lab/f1-d03/`, і над
кожним стоїть команда, яка запускає його з теки `spa`: `npx vitest run <файл> --disable-console-intercept`, як і в
розборах до днів 1 і 2 цієї фази. Рядок `// @vitest-environment jsdom` із лекції в цих файлах не потрібен: у вашому
проєкті jsdom для всіх тестів вмикає файл `vite.config.ts` із практики дня 11 фази 0. Більшість прикладів друкує
`container.innerHTML`, тобто розмітку, яку React поставив у документ. Що таке `container`, пояснює вступ до розбору
читання дня 2 цієї фази. Під прикладами показано лише те, що надрукував сам код.

## `Passing Props to a Component`

**Де читати:** [react.dev/learn/passing-props-to-a-component](https://react.dev/learn/passing-props-to-a-component).

**Що це за текст.** Це сторінка команди React про те, як батько передає дані дитині. **Батьком** тут називають
компонент, у розмітці якого стоїть тег, а **дитиною** називають компонент, який цей тег описує. Сторінка містить
вікна з кодом, які можна правити просто в браузері, і три вправи.

**Якщо часу мало,** прочитайте `Step 2: Read props inside the child component` і `How props change over time`, а розділ
`Passing JSX as children` прочитайте в частині 2 дня: там стоїть його розбір.

### `Familiar props`

Сторінка починає зі знайомого: у тегу `<img>` атрибути `className`, `src`, `alt`, `width` і `height` вже є пропсами.
Вона пояснює різницю між двома видами тегів. Теги HTML приймають наперед визначені пропси, а ваш власний компонент
приймає будь-які, які ви йому оголосите. Приклад показує компонент `Avatar`, який поки що нічого не отримує й щоразу
малює ту саму людину:

Файл `spa/src/lab/f1-d03/familiar-avatar.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/familiar-avatar.test.tsx --disable-console-intercept`:

```tsx
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Avatar() {
  return (
    <img
      className="avatar"
      src="https://react.dev/images/docs/scientists/1bX5QH6.jpg"
      alt="Lin Lanying"
      width={100}
      height={100}
    />
  );
}

function Profile() {
  return (
    <Avatar />
  );
}

test('Avatar без пропсів', () => {
  console.log(render(<Profile />).container.innerHTML)
})
```

Компоненти `Avatar` і `Profile` взято зі сторінки react.dev `Passing Props to a Component`, розділ `Familiar props`.
Імпорти й тест дописали ми.

```text
<img class="avatar" alt="Lin Lanying" width="100" height="100" src="https://react.dev/images/docs/scientists/1bX5QH6.jpg">
```

Усі п'ять пропсів тега `<img>` стали атрибутами HTML, а `className` став атрибутом `class`. Числа `{100}` в атрибутах
стали рядками `"100"`, бо в HTML будь-який атрибут є рядком. Те, що `src` стоїть останнім, ви вже бачили в розборі до
дня 2 цієї фази, розділ `Passing strings with quotes`. Тег `<Avatar />` у `Profile` нічого не передає, тому `Avatar`
не має чим відрізнити одну людину від іншої.

### `Passing props to a component`: `Step 1` і `Step 2`

Сторінка ділить передачу на два кроки на тому самому `Avatar`.

**`Step 1: Pass props to the child component`.** Батько `Profile` дописує в тег `person={{ name: 'Lin Lanying',
imageId: '1bX5QH6' }}` і `size={100}`. Перший проп є об'єктом, другий числом. Примітка поруч нагадує те, що ви читали
вчора в розділі `Using "double curlies": CSS and other objects in JSX`: подвійні дужки є лише об'єктом усередині
дужок JSX.

**`Step 2: Read props inside the child component`.** Дитина читає пропси записом `function Avatar({ person, size })`.
Приклад показує `Avatar` з трьома різними науковцями й розмірами. Допоміжна функція `getImageUrl` у прикладі сторінки
лежить в окремому файлі `utils.js` і збирає адресу картинки з поля `imageId`. Для теми вона не важлива, тому ми
поклали її в той самий файл, що й компоненти:

Файл `spa/src/lab/f1-d03/avatar-scientists.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/avatar-scientists.test.tsx --disable-console-intercept`:

```tsx
import { render } from '@testing-library/react'
import { test } from 'vitest'

type Person = { name: string; imageId: string }

function getImageUrl(person: Person, size = 's') {
  return (
    'https://react.dev/images/docs/scientists/' +
    person.imageId +
    size +
    '.jpg'
  );
}

function Avatar({ person, size }: { person: Person; size: number }) {
  return (
    <img
      className="avatar"
      src={getImageUrl(person)}
      alt={person.name}
      width={size}
      height={size}
    />
  );
}

function Profile() {
  return (
    <div>
      <Avatar
        size={100}
        person={{
          name: 'Katsuko Saruhashi',
          imageId: 'YfeOqp2'
        }}
      />
      <Avatar
        size={80}
        person={{
          name: 'Aklilu Lemma',
          imageId: 'OKS67lh'
        }}
      />
      <Avatar
        size={50}
        person={{
          name: 'Lin Lanying',
          imageId: '1bX5QH6'
        }}
      />
    </div>
  );
}

test('три науковці', () => {
  const { container } = render(<Profile />)
  // querySelectorAll знаходить усі теги img, і для кожного друкуємо його розмітку окремим рядком.
  container.querySelectorAll('img').forEach((img) => console.log(img.outerHTML))
})
```

Функції `getImageUrl`, `Avatar` і `Profile` взято зі сторінки react.dev `Passing Props to a Component`, розділ `Step 2:
Read props inside the child component`. Тип `Person`, типи параметрів, імпорти й тест дописали ми.

```text
<img class="avatar" alt="Katsuko Saruhashi" width="100" height="100" src="https://react.dev/images/docs/scientists/YfeOqp2s.jpg">
<img class="avatar" alt="Aklilu Lemma" width="80" height="80" src="https://react.dev/images/docs/scientists/OKS67lhs.jpg">
<img class="avatar" alt="Lin Lanying" width="50" height="50" src="https://react.dev/images/docs/scientists/1bX5QH6s.jpg">
```

Функція `Avatar` одна, а картинки вийшли три різні, бо кожен тег передав їй свої `person` і `size`. Літера `s` перед
`.jpg` в адресі є запасним значенням параметра `size` функції `getImageUrl`. Воно спрацювало, бо `Avatar` викликає
`getImageUrl(person)` без другого аргументу.

Далі йде головне речення сторінки: пропси працюють як аргументи функції, але аргумент один, а саме об'єкт `props`.
Сторінка показує, що записи з `props.person` і з розкладанням у параметрах означають те саме. Ось перевірка на нашому
прикладі. Компонент `A` читає поля з об'єкта `props`, а компонент `B` розкладає той самий об'єкт просто в параметрах:

Файл `spa/src/lab/f1-d03/props-or-destructuring.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/props-or-destructuring.test.tsx --disable-console-intercept`:

```tsx
import { render } from '@testing-library/react'
import { test } from 'vitest'

function A(props: { city: string; size: number }) { return <p>{props.city} {props.size}</p> }
function B({ city, size }: { city: string; size: number }) { return <p>{city} {size}</p> }

test('props чи розкладання', () => {
  console.log(render(<A city="Львів" size={2} />).container.innerHTML, render(<B city="Львів" size={2} />).container.innerHTML)
})
```

```text
<p>Львів 2</p> <p>Львів 2</p>
```

Обидва компоненти показали ту саму розмітку, отже, обидва записи прочитали ті самі значення.

Застереження `Pitfall` просить не забувати фігурні дужки в параметрах. Без них у змінну потрапить не одне поле, а
весь об'єкт пропсів. У вашому TypeScript-проєкті компілятор скаже про це ще до запуску. Ось `Avatar`, у якого дужки
забуто, а тип параметра записано як тип людини:

Файл `spa/src/lab/f1-d03/NoBracesProfile.tsx`, запуск з теки `spa`: `npx tsc --noEmit -p tsconfig.app.json`:

```tsx
type Person = { name: string; imageId: string }

// Фігурних дужок у параметрах немає, тому в змінну person потрапляє весь об'єкт пропсів.
function Avatar(person: Person) {
  return <img alt={person.name} />
}

export function NoBracesProfile() {
  return <Avatar person={{ name: 'Lin Lanying', imageId: '1bX5QH6' }} />
}
```

```text
src/lab/f1-d03/NoBracesProfile.tsx(9,18): error TS2322: Type '{ person: { name: string; imageId: string; }; }' is not assignable to type 'IntrinsicAttributes & Person'.
  Property 'person' does not exist on type 'IntrinsicAttributes & Person'.
```

Компілятор порівняв об'єкт пропсів із тегу, `{ person: {...} }`, з типом єдиного параметра, `Person`. У типі `Person`
поля `person` немає, тому тег не пройшов перевірку. Слово `IntrinsicAttributes` у типах React позначає проп `key`,
який React дозволяє будь-якому компоненту. Про цей проп розповість день 4 цієї фази, а для цієї помилки він не
важливий. Після досліду видаліть цей файл: поки він лежить у проєкті, команда `tsc` із перевірки практики теж
показуватиме цю помилку.

### `Specifying a default value for a prop`

Запис `function Avatar({ person, size = 100 })` дає пропу запасне значення. Сторінка уточнює межу, яку легко
пропустити: значення спрацьовує, коли пропа немає або передано `size={undefined}`, але не спрацьовує для `size={null}`
і `size={0}`. Лекція показує всі чотири випадки запуском у розділі «Значення за замовчуванням».

### `Forwarding props with the JSX spread syntax`

Компонент `Profile` отримує чотири пропи й усі чотири передає в `Avatar`, повторюючи кожну назву. **Spread syntax**,
тобто запис розгортання `{...props}`, робить те саме коротше. У прикладі нижче обидва записи стоять поруч:
`ProfileLong` перелічує пропи по одному, а `ProfileShort` розгортає весь об'єкт. Сторінка не показує, що робить сам
`Avatar` з пропами `isSepia` і `thickBorder`, тому наш `Avatar` нічого не малює, а лише друкує те, що отримав:

Файл `spa/src/lab/f1-d03/forward-spread.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/forward-spread.test.tsx --disable-console-intercept`:

```tsx
import { render } from '@testing-library/react'
import { test } from 'vitest'

type AvatarProps = { person: string; size: number; isSepia: boolean; thickBorder: boolean }

// Наш Avatar нічого не малює, а лише друкує пропси, які отримав.
function Avatar(props: AvatarProps) {
  console.log(props)
  return null
}

function ProfileLong({ person, size, isSepia, thickBorder }: AvatarProps) {
  return (
    <div className="card">
      <Avatar
        person={person}
        size={size}
        isSepia={isSepia}
        thickBorder={thickBorder}
      />
    </div>
  );
}

function ProfileShort(props: AvatarProps) {
  return (
    <div className="card">
      <Avatar {...props} />
    </div>
  );
}

test('усі пропси далі', () => {
  render(<ProfileLong person="Lin Lanying" size={100} isSepia={false} thickBorder />)
  render(<ProfileShort person="Lin Lanying" size={100} isSepia={false} thickBorder />)
})
```

Обидва варіанти `Profile` взято зі сторінки react.dev `Passing Props to a Component`, розділ `Forwarding props with the
JSX spread syntax`. Там вони мають ту саму назву `Profile`, а ми дали їм різні назви, щоб покласти в один файл. Тип
`AvatarProps`, наш `Avatar` і тест дописали ми. На сторінці `person` є об'єктом, а в нас для стислості рядком.

```text
{ person: 'Lin Lanying', size: 100, isSepia: false, thickBorder: true }
{ person: 'Lin Lanying', size: 100, isSepia: false, thickBorder: true }
```

`Avatar` отримав однаковий об'єкт в обох випадках, отже, `{...props}` справді передав усі чотири пропи. Атрибут
`thickBorder` без значення дав `true`, як пояснює лекція в розділі «Значення в лапках і значення в дужках».

Сторінка прямо просить уживати цей запис стримано: якщо він є майже в кожному компоненті, щось не так, і часто варто
поділити компоненти й передавати розмітку через `children`. Про нього йдеться в наступному розділі сторінки, а розбір
цього розділу стоїть у частині 2 дня. Сторінка не каже, що буде, коли той самий проп записано в тегу двічі, наприклад `<Stamp {...data} color="red" />`. Це показує
лекція в розділі «Передати все далі: `{...props}`»: пізніший запис замінює раніший.

### `Passing JSX as children`

Коли в тег власного компонента вкладено розмітку, компонент цього тега отримує її в пропі `children`. Приклад показує
`Card`, яка обгортає `{children}` у `<div className="card">`, і `Profile`, який кладе всередину `Card` компонент
`Avatar`. Сторінка пропонує замінити `Avatar` на текст, щоб побачити, що `Card` не потрібно знати, що саме в ній
лежить. Ми зробили обидва варіанти в одному тесті. Функції `getImageUrl` і `Avatar` ті самі, що в прикладі з трьома
науковцями вище:

Файл `spa/src/lab/f1-d03/card-children.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/card-children.test.tsx --disable-console-intercept`:

```tsx
import { render } from '@testing-library/react'
import type { ReactNode } from 'react'
import { test } from 'vitest'

type Person = { name: string; imageId: string }

function getImageUrl(person: Person, size = 's') {
  return (
    'https://react.dev/images/docs/scientists/' +
    person.imageId +
    size +
    '.jpg'
  );
}

function Avatar({ person, size }: { person: Person; size: number }) {
  return (
    <img
      className="avatar"
      src={getImageUrl(person)}
      alt={person.name}
      width={size}
      height={size}
    />
  );
}

function Card({ children }: { children: ReactNode }) {
  return (
    <div className="card">
      {children}
    </div>
  );
}

function Profile() {
  return (
    <Card>
      <Avatar
        size={100}
        person={{
          name: 'Katsuko Saruhashi',
          imageId: 'YfeOqp2'
        }}
      />
    </Card>
  );
}

test('Card з різним умістом', () => {
  console.log(render(<Profile />).container.innerHTML)
  console.log(render(<Card>Просто текст</Card>).container.innerHTML)
})
```

Функції `Card` і `Profile` взято зі сторінки react.dev `Passing Props to a Component`, розділ `Passing JSX as
children`. Типи, імпорти й тест дописали ми. Тип `ReactNode` означає все, що React уміє показати, і докладно його
пояснить день 6 цієї фази.

```text
<div class="card"><img class="avatar" alt="Katsuko Saruhashi" width="100" height="100" src="https://react.dev/images/docs/scientists/YfeOqp2s.jpg"></div>
<div class="card">Просто текст</div>
```

Перший рядок показує картинку всередині рамки, а другий показує в тій самій рамці текст. Код `Card` між двома
показами не змінився: рамка просто поставила `{children}` туди, де він стоїть у її розмітці. Сторінка описує такий
компонент як компонент із порожнім місцем, яке батько заповнює своєю розміткою.

Сторінка не каже, яку форму має `children`: рядок, один елемент, масив або `undefined`. Це показує лекція в розділі
«Яку форму має `children`».

### `How props change over time`

Приклад `Clock` отримує `color` і `time`, а `App` навколо нього щосекунди передає новий час і міняє колір через список
вибору. У файлі `App` стоять хуки: `useState` з React і `useTime`, який сторінка сама склала з хуків React `useState`
і `useEffect`. Хуками називають функції з назвою на `use`, через які компонент просить React про щось, як пояснював
розбір читання до дня 11 фази 0. Як працюють ці хуки, ви ще не вчили, тому сьогодні не вчитуйтеся в `App`: важливо
лише те, що батько передає нові пропси.

У тесті роль батька може зіграти функція `rerender` з Testing Library, яку лекція показує в розділі «Як тоді щось
змінюється на екрані». Вона показує той самий компонент ще раз із новими пропсами. Ось `Clock` зі сторінки, якому ми
тричі передаємо пропси так, як їх передавав би `App`:

Файл `spa/src/lab/f1-d03/clock-props.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/clock-props.test.tsx --disable-console-intercept`:

```tsx
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Clock({ color, time }: { color: string; time: string }) {
  return (
    <h1 style={{ color: color }}>
      {time}
    </h1>
  );
}

test('нові пропси від батька', () => {
  const { container, rerender } = render(<Clock color="lightcoral" time="12:00:00" />)
  console.log(container.innerHTML)
  rerender(<Clock color="lightcoral" time="12:00:01" />)
  console.log(container.innerHTML)
  rerender(<Clock color="midnightblue" time="12:00:02" />)
  console.log(container.innerHTML)
})
```

Функцію `Clock` взято зі сторінки react.dev `Passing Props to a Component`, розділ `How props change over time`. Тип
пропсів і тест дописали ми. Час ми записали рядками вручну, а `App` на сторінці бере його з годинника комп'ютера.

```text
<h1 style="color: lightcoral;">12:00:00</h1>
<h1 style="color: lightcoral;">12:00:01</h1>
<h1 style="color: midnightblue;">12:00:02</h1>
```

Другий показ змінив лише час, бо так щосекунди робить `App`. Третій змінив і колір, як після вибору в списку. Сам
`Clock` нічого не змінював: кожного разу він отримав новий об'єкт пропсів і показав його.

Сторінка робить тут два твердження, які разом знімають уявну суперечність. По-перше, компонент може отримувати різні
пропси з часом, бо вони відображають дані на певну мить, а не лише початкові. По-друге, пропси незмінні, а слово
immutable там пояснено як «незмінний». Якщо компонент хоче інших пропсів, він має попросити батька передати новий
об'єкт. Сторінка завершує порадою: не намагайтеся змінювати пропси, а для реакції на дії користувача вживайте стан.
Стан ви вивчатимете в день 7 цієї фази.

Сторінка не каже, що React заморожує об'єкт пропсів у режимі розробки й не заморожує в збірці. Це показує запуск у
лекції, розділ «Що станеться, якщо спробувати».

### `Recap` і `Challenges`

`Recap` повторює все сказане й містить формулювання, яке варто запам'ятати: пропси є знімками на певну мить,
доступними лише для читання, і кожен рендер отримує нову версію.

| Вправа | Що вона тренує | Чи робити сьогодні |
|--------|----------------|--------------------|
| `Extract a component` | виділити компонент і продумати його пропси | так, бо рішення показує два варіанти набору пропсів |
| `Adjust the image size based on a prop` | обчислити значення з пропа | за бажанням, бо результат видно лише в браузері |
| `Passing JSX in a children prop` | рамка з `children` і додатковим пропом | так, але в частині 2, коли прочитаєте про `children`; це та сама ідея, що й рамка `Card` у практиці |

Друга вправа просить вибирати розмір файла картинки за пропом `size`, а перевіряють її, відкриваючи картинку в новій
вкладці браузера. Друге рішення цієї вправи бере ще `window.devicePixelRatio`. Це властивість браузера, яка каже,
скільки точок екрана припадає на один піксель сторінки. На екранах із густими точками вона більша за одиницю, і тоді
рішення бере більшу картинку, щоб вона не була розмитою.

**Навіщо це вам.** Рамка `Card` у практиці частини 2 є прямим застосуванням розділу `Passing JSX as children`. А в
частині 4 ви додасте файл `StatusCard.test.tsx`, і одна з його перевірок, назва якої починається словами «не змінює
пропсів», існує через розділ `How props change over time`. Вона передає картці дані, заморожені функцією `Object.freeze`, тому спроба компонента змінити пропси кинула б
помилку, і перевірка не пройшла б.

## `Conditional Rendering`

**Де читати:** [react.dev/learn/conditional-rendering](https://react.dev/learn/conditional-rendering).

**Що це за текст.** Сторінка показує способи вибрати, що показати, на одному прикладі зі списком речей астронавтки
Саллі Райд. Головна думка в тому, що окремого механізму немає: за розгалуження відповідає JavaScript.

**Якщо часу мало,** прочитайте `Logical AND operator (&&)` разом із застереженням `Pitfall` і перегляньте `Recap`.

### `Conditionally returning JSX`

Компонент `Item` отримує `name` і `isPacked`. Інструкція `if` повертає рядок списку з позначкою ✅, а наступний
`return` повертає рядок без неї. Саме такий запис знадобиться вам у практиці частини 3 для станів `loading` і `error`.
Ось приклад сторінки цілком:

Файл `spa/src/lab/f1-d03/packing-if.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/packing-if.test.tsx --disable-console-intercept`:

```tsx
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Item({ name, isPacked }: { name: string; isPacked: boolean }) {
  if (isPacked) {
    return <li className="item">{name} ✅</li>;
  }
  return <li className="item">{name}</li>;
}

function PackingList() {
  return (
    <section>
      <h1>Sally Ride's Packing List</h1>
      <ul>
        <Item
          isPacked={true}
          name="Space suit"
        />
        <Item
          isPacked={true}
          name="Helmet with a golden leaf"
        />
        <Item
          isPacked={false}
          name="Photo of Tam"
        />
      </ul>
    </section>
  );
}

test('if і return', () => {
  const { container } = render(<PackingList />)
  container.querySelectorAll('li').forEach((li) => console.log(li.outerHTML))
})
```

Функції `Item` і `PackingList` взято зі сторінки react.dev `Conditional Rendering`, розділ `Conditionally returning
JSX`. Типи пропсів, імпорти й тест дописали ми.

```text
<li class="item">Space suit ✅</li>
<li class="item">Helmet with a golden leaf ✅</li>
<li class="item">Photo of Tam</li>
```

Дві речі зі списку зібрано, тому для них спрацював `if`, і рядок отримав позначку. Для третьої умова хибна, тому
функція дійшла до другого `return`.

У наступних прикладах сторінка змінює лише `Item`, а `PackingList` лишає тим самим. Тому далі ми не повторюємо
`PackingList`, а ставимо ті самі три теги `Item` просто в тесті, усередині `<ul>`.

### `Conditionally returning nothing with null`

Компонент мусить щось повернути, тому щоб не показати нічого, повертають `null`. Приклад сторінки ховає зібрані речі
повністю:

Файл `spa/src/lab/f1-d03/packing-null.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/packing-null.test.tsx --disable-console-intercept`:

```tsx
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Item({ name, isPacked }: { name: string; isPacked: boolean }) {
  if (isPacked) {
    return null;
  }
  return <li className="item">{name}</li>;
}

test('null замість розмітки', () => {
  const { container } = render(
    <ul>
      <Item isPacked={true} name="Space suit" />
      <Item isPacked={true} name="Helmet with a golden leaf" />
      <Item isPacked={false} name="Photo of Tam" />
    </ul>,
  )
  console.log(container.innerHTML)
})
```

Функцію `Item` взято зі сторінки react.dev `Conditional Rendering`, розділ `Conditionally returning nothing with null`.

```text
<ul><li class="item">Photo of Tam</li></ul>
```

Три теги `Item` дали лише один рядок списку: два компоненти повернули `null`, і React нічого на їхньому місці не
поставив. Сторінка додає, що так роблять нечасто: розробник, який вставить такий компонент, може здивуватися, що той
нічого не показав. Частіше рішення приймає батько, який просто не вставляє тег дитини.

### `Conditionally including JSX`: тернарний оператор

Запис з `if` повторює `<li className="item">` двічі, і зміну класу довелося б робити у двох місцях. Сторінка показує
**тернарний оператор** `умова ? а : б`, який вибирає одне з двох значень прямо в розмітці:

Файл `spa/src/lab/f1-d03/packing-ternary.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/packing-ternary.test.tsx --disable-console-intercept`:

```tsx
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Item({ name, isPacked }: { name: string; isPacked: boolean }) {
  return (
    <li className="item">
      {isPacked ? name + ' ✅' : name}
    </li>
  );
}

test('тернарний оператор', () => {
  const { container } = render(
    <ul>
      <Item isPacked={true} name="Space suit" />
      <Item isPacked={true} name="Helmet with a golden leaf" />
      <Item isPacked={false} name="Photo of Tam" />
    </ul>,
  )
  container.querySelectorAll('li').forEach((li) => console.log(li.outerHTML))
})
```

Функцію `Item` взято зі сторінки react.dev `Conditional Rendering`, розділ `Conditional (ternary) operator (? :)`.

```text
<li class="item">Space suit ✅</li>
<li class="item">Helmet with a golden leaf ✅</li>
<li class="item">Photo of Tam</li>
```

Вивід збігся з виводом прикладу з `if`, а тег `<li>` записано один раз. Сторінка читає цей запис так: якщо `isPacked`
істинне, показати перше значення, інакше друге. Вона також радить не зловживати цим записом: коли розмітка стає
заплутаною, виділіть дочірній компонент або змінну.

### `Are these two examples fully equivalent?`

Це згорнутий блок із додатковою думкою. Запитання таке: чи є різниця між двома `return` із `<li>` і одним `<li>` з
тернарним оператором всередині? Читач із досвідом роботи в об'єктному стилі може подумати, що перший запис створює два
різні екземпляри `<li>`. Сторінка відповідає, що записи рівнозначні, бо елементи не мають власного стану і не є
вузлами документа, а є лише описом. Однаковий вивід двох прикладів вище це підтверджує. Докладніше про це розповідає
`Preserving and Resetting State`, який чекає на вас у день 12 цієї фази.

### `Logical AND operator (&&)`

Запис `{isPacked && '✅'}` сторінка читає так: якщо `isPacked`, показати позначку, інакше нічого:

Файл `spa/src/lab/f1-d03/packing-and.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/packing-and.test.tsx --disable-console-intercept`:

```tsx
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Item({ name, isPacked }: { name: string; isPacked: boolean }) {
  return (
    <li className="item">
      {name} {isPacked && '✅'}
    </li>
  );
}

test('оператор &&', () => {
  const { container } = render(
    <ul>
      <Item isPacked={true} name="Space suit" />
      <Item isPacked={true} name="Helmet with a golden leaf" />
      <Item isPacked={false} name="Photo of Tam" />
    </ul>,
  )
  // JSON.stringify бере текст у лапки, щоб було видно пробіли в кінці.
  container.querySelectorAll('li').forEach((li) => console.log(li.outerHTML, '| текст:', JSON.stringify(li.textContent)))
})
```

Функцію `Item` взято зі сторінки react.dev `Conditional Rendering`, розділ `Logical AND operator (&&)`.

```text
<li class="item">Space suit ✅</li> | текст: "Space suit ✅"
<li class="item">Helmet with a golden leaf ✅</li> | текст: "Helmet with a golden leaf ✅"
<li class="item">Photo of Tam </li> | текст: "Photo of Tam "
```

Для незібраної речі `&&` дав `false`, і React нічого на його місці не показав. Але пробіл між `{name}` і `{isPacked
&& '✅'}` є звичайним текстом розмітки, тому він лишився, і текст третього рядка закінчується пробілом. На екрані його
не видно, а запит Testing Library за текстом прибирає пробіли на краях, як пояснив розбір до дня 1 цієї фази, розділ
`TextMatch`.

Сторінка пояснює механізм спрощено: якщо ліва частина істинна, вираз дає праву, а якщо хибна, весь вираз стає
`false`. Далі сторінка називає `false` «порожнім місцем» (hole). Це означає таке: React вважає `false` місцем у дереві,
на якому нічого не треба показувати, так само як `null` і `undefined`.

Це пояснення неточне для будь-якої лівої частини, яка не є логічним значенням, і застереження нижче його уточнює.

**Застереження `Pitfall`: `Don't put numbers on the left side of &&`.** Це пастка дня. Сторінка каже, що для перевірки
JavaScript перетворює ліву частину на логічне значення, але якщо там стоїть `0`, весь вираз отримує значення `0`, і
React його показує. Приклад на сторінці: `messageCount && <p>New messages</p>`. Виправлення: `messageCount > 0 &&
<p>New messages</p>`. Ось обидва записи в компоненті:

Файл `spa/src/lab/f1-d03/message-count.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/message-count.test.tsx --disable-console-intercept`:

```tsx
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Inbox({ messageCount }: { messageCount: number }) {
  return <div>{messageCount && <p>New messages</p>}</div>
}
function FixedInbox({ messageCount }: { messageCount: number }) {
  return <div>{messageCount > 0 && <p>New messages</p>}</div>
}

test('число ліворуч від &&', () => {
  console.log(render(<Inbox messageCount={0} />).container.innerHTML)
  console.log(render(<FixedInbox messageCount={0} />).container.innerHTML)
  console.log(render(<FixedInbox messageCount={3} />).container.innerHTML)
})
```

Вирази `messageCount && <p>New messages</p>` і `messageCount > 0 && <p>New messages</p>` взято зі сторінки react.dev
`Conditional Rendering`, розділ `Logical AND operator (&&)`. Компоненти `Inbox` і `FixedInbox` навколо них дописали
ми.

```text
<div>0</div>
<div></div>
<div><p>New messages</p></div>
```

У першому рядку `&&` повернув саму ліву частину, число `0`, і React показав його як текст. У другому рядку ліворуч
стоїть порівняння, яке дає `false`, тому блок порожній. Третій рядок показує, що виправлений запис не зламав випадок,
коли повідомлення є. Повну таблицю значень, а не лише нуль, наведено в лекції, розділ «Чому `&&` показує нуль».
Сторінка не згадує `NaN`, для якого відбувається те саме.

### `Conditionally assigning JSX to a variable`

Коли скорочені записи заважають, беруть змінну `let`, у звичайному `if` кладуть у неї текст або розмітку, а в JSX
вставляють цю змінну:

Файл `spa/src/lab/f1-d03/packing-variable.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/packing-variable.test.tsx --disable-console-intercept`:

```tsx
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Item({ name, isPacked }: { name: string; isPacked: boolean }) {
  let itemContent = name;
  if (isPacked) {
    itemContent = name + " ✅";
  }
  return (
    <li className="item">
      {itemContent}
    </li>
  );
}

test('змінна', () => {
  const { container } = render(
    <ul>
      <Item isPacked={true} name="Space suit" />
      <Item isPacked={true} name="Helmet with a golden leaf" />
      <Item isPacked={false} name="Photo of Tam" />
    </ul>,
  )
  container.querySelectorAll('li').forEach((li) => console.log(li.outerHTML))
})
```

Функцію `Item` взято зі сторінки react.dev `Conditional Rendering`, розділ `Conditionally assigning JSX to a variable`.

```text
<li class="item">Space suit ✅</li>
<li class="item">Helmet with a golden leaf ✅</li>
<li class="item">Photo of Tam</li>
```

Вивід знову той самий. Сторінка називає цей спосіб найдовшим і найгнучкішим, бо перед `return` можна написати скільки
завгодно звичайного коду.

Далі сторінка кладе в ту саму змінну не текст, а розмітку `<del>`, яка закреслює текст. Тут TypeScript вимагає
одного уточнення. Запис `let itemContent = name` дає змінній тип `string`, бо компілятор бере тип з першого значення.
Тоді присвоєння розмітки `tsc` не пропускає: `TS2322: Type 'Element' is not assignable to type 'string'`. Тому змінній
треба одразу дати ширший тип `ReactNode`, тобто все, що React уміє показати:

Файл `spa/src/lab/f1-d03/packing-variable-del.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/packing-variable-del.test.tsx --disable-console-intercept`:

```tsx
import { render } from '@testing-library/react'
import type { ReactNode } from 'react'
import { test } from 'vitest'

function Item({ name, isPacked }: { name: string; isPacked: boolean }) {
  let itemContent: ReactNode = name;
  if (isPacked) {
    itemContent = (
      <del>
        {name + " ✅"}
      </del>
    );
  }
  return (
    <li className="item">
      {itemContent}
    </li>
  );
}

test('змінна з розміткою', () => {
  const { container } = render(
    <ul>
      <Item isPacked={true} name="Space suit" />
      <Item isPacked={false} name="Photo of Tam" />
    </ul>,
  )
  container.querySelectorAll('li').forEach((li) => console.log(li.outerHTML))
})
```

Функцію `Item` взято зі сторінки react.dev `Conditional Rendering`, розділ `Conditionally assigning JSX to a variable`.
Тип `ReactNode` біля `itemContent` дописали ми.

```text
<li class="item"><del>Space suit ✅</del></li>
<li class="item">Photo of Tam</li>
```

Наприкінці сторінка заспокоює: якщо способів здається забагато, виберіть один і повертайтеся сюди, коли знадобляться
інші.

### `Recap` і `Challenges`

`Recap` дає дві короткі формули: `{cond ? <A /> : <B />}` означає показати `A` або `B`, а `{cond && <A />}` означає
показати `A` або нічого.

| Вправа | Що вона тренує | Чи робити сьогодні |
|--------|----------------|--------------------|
| `Show an icon for incomplete items with ? :` | тернарний оператор | так, це хвилина роботи |
| `Show the item importance with &&` | пастка з нулем: важливість може дорівнювати `0` | обов'язково |
| `Refactor a series of ? : to if and variables` | заміна кількох тернарних операторів одним `if` | так, друге рішення показує, як умову можна прибрати взагалі, поклавши дані в об'єкт |

**Навіщо це вам.** Компонент `InboxCard`, який ви напишете в практиці частини 3, вживає три записи з цієї сторінки: `if`
із `return`, тернарний оператор і `&&`. Приклад без листів у його тестах існує через застереження `Pitfall`.

## `Queries: About` у Testing Library

**Де читати:** [testing-library.com/docs/queries/about](https://testing-library.com/docs/queries/about). Сервер цього
матеріалу називається `testing-library-docs`.

**Що це за текст.** Загальний огляд сторінки вже є в розборі читання до дня 1 цієї фази, і там же розібрано
`getByRole`, `within` і порівняння тексту. Сьогодні огляд дня просить звернути увагу на `getByRole`, `queryBy` і
`within`. Тому нижче розбір не повторює пояснень, а показує ці запити на розмітці, схожій на сьогоднішню картку, і
додає те, чого там не було: роль `alert` і метод `toHaveTextContent`.

**Якщо часу мало,** прочитайте таблицю в `Types of Queries`; її рядок про `queryBy` розбирає частина 3 дня.

### `Types of Queries`: `queryBy`

Таблицю цього розділу переказує розбір до дня 1 цієї фази, розділ `Types of Queries`. Для сьогоднішнього дня з неї
важливий один рядок. Запит `queryBy…` повертає `null`, коли нічого не знайдено, а `getBy…` у такому разі кидає
помилку. Тому перевірку того, що елемента **немає**, пишуть через `queryBy…`. Обидва запити кидають помилку, коли
знайдено кілька елементів.

Сьогодні ви вживаєте `queryByText("0")` у прикладі на пастку дня: картка без нових листів не повинна показувати
число `0`.

### `getByRole`: окрема сторінка `ByRole`

**Де читати:** [testing-library.com/docs/queries/byrole](https://testing-library.com/docs/queries/byrole).

Що таке роль і доступне ім'я, пояснює розбір до дня 1 цієї фази, розділ `getByRole`, `level` і `name`. Сторінка
`ByRole` каже, що запит враховує ролі, вбудовані в теги, тому `<article>` має роль `article`, а `<h3>` має роль
`heading`, і атрибут `role` для них дописувати не треба. Ось запити з вашої практики на картці з одного заголовка:

Файл `spa/src/lab/f1-d03/role-article.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/role-article.test.tsx --disable-console-intercept`:

```tsx
import { render, screen } from '@testing-library/react'
import { test } from 'vitest'

test('ролі article і heading', () => {
  render(<article><h3>Скринька</h3></article>)
  console.log(
    screen.getByRole('article').nodeName,
    screen.getByRole('heading', { level: 3, name: 'Скринька' }).nodeName,
    screen.queryByRole('heading', { level: 2 }),
  )
})
```

```text
ARTICLE H3 null
```

Перший запит знайшов `<article>`. Другий знайшов заголовок третього рівня з доступним ім'ям «Скринька», тобто з таким
текстом. Третій шукав заголовок другого рівня, не знайшов його й повернув `null`. Налаштування `level` працює лише з
роллю `heading`, а з будь-якою іншою роллю запит кидає помилку, як показав розбір до дня 1 цієї фази.

**`role="alert"`** у практиці частини 3 ви дописуєте самі, бо в тега `<p>` такої ролі немає. За описом MDN, ця роль позначає
важливе повідомлення, яке треба оголосити негайно. Програма читання екрана оголошує його тоді, коли вміст елемента з
цією роллю змінюється. MDN уточнює дві речі. Перша: роль призначена для вмісту, який з'являється після дій
користувача, а не для того, що є на сторінці одразу після завантаження. Друга: найнадійніше, коли сам елемент з роллю
вже стоїть на сторінці, а змінюється лише текст у ньому, бо елемент, який з'явився одразу разом із текстом, часто не
оголошується. У практиці частини 3 компонент `Showcase` показує помилку одразу, бо це лише демонстрація трьох станів, а в
справжньому застосунку картка помилки з'явиться після невдалого запиту. З програмою читання екрана ми цього не
перевіряли, тому спираємося на
[сторінку MDN](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Roles/alert_role).

### `within`: окрема сторінка

**Де читати:**
[testing-library.com/docs/dom-testing-library/api-within](https://testing-library.com/docs/dom-testing-library/api-within).
На сторінці `About` ця функція лише згадана.

Що робить `within`, показав розбір до дня 1 цієї фази на екрані погоди. Сторінка `within` додає одне: `within` є
іншою назвою функції `getQueriesForElement`, тому в чужому коді ви можете зустріти обидві. Ось той самий прийом на
розмітці з двома секціями, де текст `2 кг` стоїть у двох місцях: у секції Львова і в абзаці поза секціями. Секції
мають `aria-label`, бо без підпису `<section>` не отримує ролі `region`, як показав той самий розбір:

Файл `spa/src/lab/f1-d03/within-regions.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/within-regions.test.tsx --disable-console-intercept`:

```tsx
import { render, screen, within } from '@testing-library/react'
import { test } from 'vitest'

function Two() {
  return (
    <>
      <section aria-label="Львів"><p>2 кг</p></section>
      <section aria-label="Одеса"><p>5 кг</p></section>
      <p>2 кг</p>
    </>
  )
}

test('within', () => {
  render(<Two />)
  try { screen.getByText('2 кг') } catch (e) { console.log((e as Error).message.split('\n')[0]) }
  console.log(within(screen.getByRole('region', { name: 'Львів' })).getByText('2 кг').nodeName)
  console.log(within(screen.getByRole('region', { name: 'Одеса' })).queryByText('2 кг'))
})
```

```text
Found multiple elements with the text: 2 кг
P
null
```

Перший запит знайшов два абзаци й тому кинув помилку. Другий запит шукав лише в секції про Львів. Третій запит шукав у
секції про Одесу, де такого тексту немає. Сьогодні ця функція потрібна, щоб довести дві речі: `children` лежать саме
всередині `<article>`, а кожна з трьох карток `Showcase` показує свій стан.

### `TextMatch`: власний текст елемента

Розбір до дня 1 цієї фази, розділ `TextMatch`, уже пояснював дві речі. Перша: рядок у запиті має збігтися повністю.
Друга: запит `getByText` порівнює **власний текст** елемента, тобто текстові вузли, які лежать просто в ньому, без
тексту вкладених елементів, а сусідні текстові вузли склеює в один рядок. Сьогодні те саме трапляється в картці
помилки, де текст складено з рядка й виразу. Тест нижче ще й перевіряє частину тексту методом `toHaveTextContent`,
про який ідеться під виводом:

Файл `spa/src/lab/f1-d03/alert-text.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d03/alert-text.test.tsx --disable-console-intercept`:

```tsx
import { render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'

test('власний текст і toHaveTextContent', () => {
  render(<p role="alert">Помилка: {"Немає зв'язку"}</p>)
  const alert = screen.getByRole('alert')
  console.log(alert.childNodes.length)
  console.log(screen.getByText("Помилка: Немає зв'язку").nodeName)
  console.log(screen.queryByText('Помилка'))
  expect(alert).toHaveTextContent('Немає')
})
```

```text
2
P
null
```

Вираз у дужках дав окремий текстовий вузол, тому вузлів два, але запит склеює їх і знаходить абзац за всім текстом.
Частина тексту `Помилка` не знаходить нічого, бо збіг має бути повним. Чим це небезпечно в прикладі на нуль, покаже
лекція в частині 4, у розділі «Як перевірити, що нуля немає»: цифра `0` поруч з іншим текстом у тому самому елементі запитом
`queryByText("0")` не знаходиться.

Для перевірки частини тексту існує метод `toHaveTextContent`. Він належить не до цієї сторінки, а до бібліотеки
`jest-dom`, яку ви поставили в практиці дня 11 фази 0. Якщо передати йому рядок, він шукає цей рядок як частину всього
тексту елемента, разом із текстом вкладених елементів, і з урахуванням великих і малих літер. Тому останній рядок
тесту, `expect(alert).toHaveTextContent('Немає')`, пройшов: під виводом Vitest надрукував `Tests  1 passed (1)`. Якби
перевірка не пройшла, Vitest позначив би тест як невдалий і надрукував би `Tests  1 failed (1)`. Так буває, наприклад,
з рядком `'немає'` з малої літери, бо великі й малі літери метод розрізняє.

**Навіщо це вам.** У прикладах частин 2 і 3, у файлі `examples.test.tsx`, ви вживаєте саме ці запити: `within`,
`getByRole` з `name`, `queryByText` і `getAllByRole`. Запит `getAllByRole` є тим самим `getByRole`, але повертає масив.

## How to Design Programs, `3.1 Designing Functions`

**Де читати:** [розділ у книжці](https://htdp.org/2023-8-14/Book/part_one.html#%28part._sec~3adesign-func%29). Сервер
цього матеріалу називається `htdp-book`.

**Що це за текст.** Це книжка How to Design Programs, друге видання, авторів Matthias Felleisen, Robert Bruce Findler,
Matthew Flatt і Shriram Krishnamurthi, видавництва MIT Press, 2018 року. Її приклади написано навчальною мовою BSL,
схожою на Lisp. Розбір лише коротко переказує цей розділ, а оригінал читайте за посиланням.

**Якщо часу мало,** цей розділ докладно переказує розбір читання до дня 1 цієї фази. Сьогодні перегляньте лише `The
Design Process` і таблицю нижче.

### `The Design Process`

Книжка пропонує шість кроків у певному порядку. Ось де кожен із них стоїть у заготовках практики. У частині 2 окремого
опису даних ще немає, а в частині 3 є всі шість кроків:

| Крок у книжці | Що він просить | Де це в заготовці дня |
|---------------|----------------|-----------------------|
| подати інформацію даними | записати опис даних | типи `Inbox` і `InboxState`, приклад `OLYA_INBOX` (файл `inbox.ts`, частина 3) |
| сигнатура, призначення, заголовок | сказати, що функція отримує й повертає, одним реченням сказати, що вона показує, написати заглушку | тип пропсів у коді, коментар над компонентом, `return null` |
| приклади | наперед записати очікуваний результат | `examples.test.tsx` |
| перелік вхідних даних | записати те, з чого будується результат | коментар `// Вхідні дані: …` у тілі |
| код | замінити заглушку | ваш код за підказками в коментарях |
| перевірка | запустити приклади | `npx vitest run src/lessons/f1-d03` і `npx tsc --noEmit -p tsconfig.app.json` |

Зразком усіх кроків сьогодні є компонент `Badge`. Компонент `Card` ви доводите самі в частині 2, а `InboxCard` і
`Showcase` в частині 3. Саме цю будову перевіряє файл `recipe.test.tsx`, який ви додасте в частині 4.

## How to Design Programs, `4.5 Itemizations`

**Де читати:** [розділ у
книжці](https://htdp.org/2023-8-14/Book/part_one.html#%28part._itemization._sec~3aitemization%29).

**Що це за текст.** Це розділ четвертої глави книжки, яка вчить програмувати за описом даних із кількома випадками.
Перед ним стоять розділи `4.3 Enumerations`, де значення перелічено поштучно, і `4.4 Intervals`, де значення лежать у
межах числових проміжків. Ці розділи допоможуть, але без них розділ `4.5` теж зрозумілий. Підзаголовків у ньому немає,
тому нижче він поділений за темами.

**Якщо часу мало,** прочитайте початок розділу до першої вправи й те місце, де книжка показує приклади до функції
`show`.

### Що таке itemization

Слово **itemization** означає опис даних, який перелічує варіанти: значення є або цим, або тим. Варіант може бути
одним конкретним значенням або цілим класом даних, і в цьому розділ узагальнює два попередні. Книжка показує це на
функції `string->number`, яка перетворює рядок на число. Якщо рядок не вдалося перетворити, функція повертає `#false`,
тобто логічну неправду. Опис результату каже, що значення є або неправдою, або числом.

Далі книжка пише функцію, яка додає 3 до такого значення, а неправду вважає нулем. Тіло функції складається із
умовного виразу `cond`, у якому гілок рівно стільки, скільки варіантів в описі даних. **`cond`** є записом мови BSL
для вибору однієї з кількох гілок, подібно до ланцюжка `if` у JavaScript.

### Приклад із ракетою

Основна частина розділу є задачею: програма запускає ракету після натискання пробілу. Спершу опис стану має два
варіанти: ракета стоїть на землі, і це подано рядком, або летить, і це подано числом, яке означає висоту. Потім книжка
додає відлік перед запуском, і варіантів стає три: рядок, від'ємне число для відліку й невід'ємне число для польоту.

Звідси випливає порядок роботи, який для вас тут найважливіший. Книжка пише по одному прикладу на кожен варіант даних,
а тоді будує функцію показу, у якій по одній гілці на кожен варіант. Вона прямо зауважує, що приклади вимагають
рішень, яких немає в умові задачі, наприклад, що саме показати під час відліку.

### Вправа про порядок перевірок

Варто подумати над вправою 54. Вона запитує, чому першою умовою функції показу не можна поставити `(string=? "resting"
x)`, тобто порівняння стану з рядком `"resting"`, адже стан може бути й числом. Функція `string=?` приймає лише рядки:
у розділі `6.5` книжка показує, що виклик із числом зупиняє програму повідомленням `string=?: expects a string, given
10`. Отже, перша перевірка має бути такою, яку можна застосувати до будь-якого варіанта. У TypeScript цю задачу
розв'язує спільне поле `status`, яке є в кожному варіанті `InboxState`, тому читати його компілятор дозволяє завжди.

### Як це лягає на ваш код

| У книжці | У TypeScript і React |
|----------|----------------------|
| опис даних у коментарі: значення є одним із варіантів | тип-об'єднання, який перевіряє компілятор |
| перевірка, якого виду значення, під час роботи програми | перевірка поля `status`, яка ще й звужує тип |
| `cond` із гілкою на кожен варіант | `if` із `return` на кожен варіант |
| приклад на кожен варіант | `test(...)` на кожен стан у `examples.test.tsx` |

Є й відмінність. У мові BSL опис даних є лише коментарем, і ніхто не перевіряє, чи код його дотримується. У TypeScript
цей опис перевіряє компілятор, і тому спроба прочитати `data` у гілці помилки не компілюється.

Наступний розділ, [`4.6 Designing with
Itemizations`](https://htdp.org/2023-8-14/Book/part_one.html#%28part._sec~3adesign-itemization%29), у картці дня не
задано, але за бажанням він корисний. Він уточнює кроки рецепта для даних із варіантами й додає правило про межі: якщо
варіант є скінченним проміжком, приклади беруть і на його межах, і всередині. Для кількості непрочитаних листів межею
є нуль, і саме на ньому стоїть пастка дня.

**Навіщо це вам.** Тип `InboxState` є таким описом із трьома варіантами. У частині 4 ви додасте два файли тестів.
Перший тест у `recipe.test.tsx` перевіряє наявність усіх трьох варіантів. Останній тест у `StatusCard.test.tsx`
містить рядки з неможливими станами, наприклад стан
`loading` з полем `error`, і над кожним стоїть коментар `// @ts-expect-error`. Як пояснював розбір читання до дня 10
фази 0, розділ `The Design Process`, такий коментар каже компілятору, що в наступному рядку очікується помилка. Якщо
ваш тип пропустить неможливий стан, помилки не буде, і `tsc` сам повідомить, що коментар зайвий.

## Перевірте себе

**1. Сторінка каже, що компонент отримує один аргумент. Що тоді означає запис `function Avatar({ person, size })`?**

<details><summary>Відповідь</summary>

Він означає, що єдиний аргумент, об'єкт пропсів, одразу розкладено на дві змінні. Це те саме, що написати `function
Avatar(props)` і читати `props.person` та `props.size`.

</details>

**2. Яка межа запасного значення названа в `Specifying a default value for a prop`?**

<details><summary>Відповідь</summary>

Значення спрацьовує, коли пропа немає або передано `undefined`. Для `null` і `0` воно не спрацьовує.

</details>

**3. `How props change over time` каже, що пропси змінюються з часом, і що вони незмінні. Чому це не суперечність?**

<details><summary>Відповідь</summary>

Сам об'єкт пропсів ніхто не змінює. З часом батько передає дитині новий об'єкт, а старий лишається таким, яким був.

</details>

**4. Сторінка `Conditional Rendering` спершу каже, що при хибній лівій частині вираз `&&` стає `false`. Що уточнює
застереження `Pitfall` на тій самій сторінці?**

<details><summary>Відповідь</summary>

Вираз отримує значення самої лівої частини. Якщо там стоїть `0`, результатом буде число `0`, і React його покаже. Тому
ліворуч треба ставити логічне значення: `messageCount > 0`.

</details>

**5. Чим `getByRole` відрізняється від `queryByRole`, коли елемента немає, і для чого беруть кожен із них?**

<details><summary>Відповідь</summary>

`getByRole` кидає помилку, тому його беруть, коли елемент має бути. `queryByRole` повертає `null`, тому його беруть,
коли треба перевірити, що елемента немає.

</details>

**6. Навіщо потрібен `within`, якщо є `screen`?**

<details><summary>Відповідь</summary>

`screen` шукає в усьому документі. `within` обмежує пошук одним вузлом, і це потрібно, коли той самий текст або роль є
в кількох місцях, наприклад у трьох картках поруч.

</details>

**7. Що каже книжка про кількість гілок і прикладів у функції, яка приймає дані з варіантами?**

<details><summary>Відповідь</summary>

Гілок стільки, скільки варіантів в описі даних, і щонайменше один приклад на кожен варіант. Для типу `InboxState` це
три гілки й три стани в прикладах, а для стану успіху ще приклад на межі, коли листів нуль.

</details>
