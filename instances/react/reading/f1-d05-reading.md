# Розбір читання. Фаза 1, день 5. Чистота й дерево

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де в чужих текстах що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Читайте в такому порядку: спершу лекцію, потім `Keeping Components Pure`, бо це головний текст дня. Далі прочитайте
`<StrictMode>`, а `useEffect` лише в тій частині, яка сказана нижче. `Understanding Your UI as a Tree` стоїть окремо,
бо це друга половина теми, і її можна прочитати будь-коли. Наприкінці подивіться розділ книжки: ви вже його знаєте, а
нове сьогодні лише те, як рецепт працює для функції, що змінює дані. Специфікацій у сьогоднішньому читанні немає.

Приклади в документації React написані на JavaScript у файлах `.js`, а ваш проєкт написано на TypeScript у файлах
`.tsx`. Приклади цього розбору запущено на React 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node, а
не в самому браузері.

Кожен приклад лежить у тій самій теці `spa/src/lab/f1-d05/`, що й приклади лекції, і запускається так само: над ним
стоїть команда, яку виконують із теки `spa`. Приклад зі сторінки документації ми переносимо в файл тесту майже без
змін, а що саме змінили, сказано в коментарі над кодом. Під кожним прикладом стоїть те, що надрукував запуск.

## `Keeping Components Pure`

**Де читати:** [react.dev/learn/keeping-components-pure](https://react.dev/learn/keeping-components-pure).

**Що це за текст.** Це сторінка команди React про те, що означає чистий компонент і де стоять дії, які щось змінюють.
Вона містить вікна з кодом, які можна правити просто в браузері, і три вправи. Сторінка не вимагає знати ефекти чи
стан: вона згадує їх і посилається далі.

**Якщо часу мало,** прочитайте `Side Effects: (un)intended consequences`, `Local mutation: Your component's little
secret` і `Where you _can_ cause side effects`.

### `Purity: Components as formulas`

Сторінка починає з математики. Функція вважається чистою, якщо виконує дві вимоги. Перша вимога записана виразом
«minds its own business», і означає вона, що функція не змінює об'єктів і змінних, які існували до її виклику. Друга
вимога записана як «same inputs, same output», тобто той самий вхід дає той самий результат.

Приклад із формулою `y = 2x` показує другу вимогу: для `x = 3` результат завжди 6, а в коді це функція `double`. Далі
йде головна думка всієї сторінки: React припускає, що кожен написаний вами компонент є чистою функцією.

Компонент `Recipe` у прикладі отримує проп `drinkers` і показує рецепт чаю, де кількість інгредієнтів обчислюється з
цього числа. Для двох людей він завжди показує одне, а для чотирьох завжди інше. Тест нижче показує приклад сторінки й
друкує перший пункт кожного рецепта:

Файл `spa/src/lab/f1-d05/docs-recipe.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d05/docs-recipe.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

// Код компонентів узято зі сторінки Keeping Components Pure. Прибрано export default, а пропу додано тип.
function Recipe({ drinkers }: { drinkers: number }) {
  return (
    <ol>
      <li>Boil {drinkers} cups of water.</li>
      <li>Add {drinkers} spoons of tea and {0.5 * drinkers} spoons of spice.</li>
      <li>Add {0.5 * drinkers} cups of milk to boil and sugar to taste.</li>
    </ol>
  );
}

function App() {
  return (
    <section>
      <h1>Spiced Chai Recipe</h1>
      <h2>For two</h2>
      <Recipe drinkers={2} />
      <h2>For a gathering</h2>
      <Recipe drinkers={4} />
    </section>
  );
}

test('Recipe зі сторінки', () => {
  const { container } = render(<App />)
  for (const list of container.querySelectorAll('ol')) {
    console.log(list.querySelector('li')?.textContent)
  }
})
```

```text
Boil 2 cups of water.
Boil 4 cups of water.
```

Число в пункті рецепта береться лише з пропа `drinkers`, тому кожен показ із тим самим пропом дасть той самий текст. Сторінка порівнює компонент із
рецептом страви: якщо дотримуватися рецепта й не додавати нових інгредієнтів, вийде та сама страва. Важливо лише те,
що порівняння стосується входу й виходу.

### `Side Effects: (un)intended consequences`

**Side effect** означає побічну дію, тобто будь-яку зміну поза самим обчисленням. Сторінка показує порушення на
компоненті `Cup`, який читає й збільшує зовнішню змінну `guest`. У прикладі три чашки, а номер кожної береться з цієї
змінної. Тест показує приклад сторінки двічі: спершу без `<StrictMode>`, а потім усередині нього, і перед другим
показом повертає лічильник гостей до нуля:

Файл `spa/src/lab/f1-d05/docs-cup.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d05/docs-cup.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'

// Код компонентів узято зі сторінки Keeping Components Pure, прибрано лише export default.
let guest = 0;

function Cup() {
  // Bad: changing a preexisting variable!
  guest = guest + 1;
  return <h2>Tea cup for guest #{guest}</h2>;
}

function TeaSet() {
  return (
    <>
      <Cup />
      <Cup />
      <Cup />
    </>
  );
}

test('Cup із зовнішньою змінною', () => {
  // Друкує заголовки всіх чашок через риску.
  const cups = (container: HTMLElement) => [...container.querySelectorAll('h2')].map((h) => h.textContent).join(' | ')
  const plain = render(<TeaSet />)
  console.log('без StrictMode:', cups(plain.container))
  plain.unmount()
  guest = 0 // починаємо лічбу гостей спочатку
  const strict = render(<StrictMode><TeaSet /></StrictMode>)
  console.log('у StrictMode:  ', cups(strict.container))
})
```

```text
без StrictMode: Tea cup for guest #1 | Tea cup for guest #2 | Tea cup for guest #3
```

Без `<StrictMode>` номери здаються правильними, бо це перший показ. Запуск друкує ще й другий рядок, `у StrictMode:
…`, а ми його тут навмисно не показуємо: спершу запишіть, які номери в ньому будуть. Цю обгортку сторінка пояснює у
згорнутому блоці `Detecting impure calculations with StrictMode`, і читати його ви будете в частині 2.

Ось три наслідки, які сторінка називає. Кілька викликів дають різну розмітку. Інші компоненти, які читають `guest`,
теж показуватимуть різне залежно від того, коли їх викликали. Тому очікувати конкретний результат уже неможливо.

Виправлення таке саме, як у лекції: номер стає пропом `guest`, і батько пише `<Cup guest={1} />`. Той самий
виправлений код сторінки, показаний одразу всередині `<StrictMode>`:

Файл `spa/src/lab/f1-d05/docs-cup-fixed.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d05/docs-cup-fixed.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'

// Виправлений код зі сторінки Keeping Components Pure. Прибрано export default, а пропу додано тип.
function Cup({ guest }: { guest: number }) {
  return <h2>Tea cup for guest #{guest}</h2>;
}

function TeaSet() {
  return (
    <>
      <Cup guest={1} />
      <Cup guest={2} />
      <Cup guest={3} />
    </>
  );
}

test('Cup із пропом guest', () => {
  const { container } = render(<StrictMode><TeaSet /></StrictMode>)
  console.log('у StrictMode:', [...container.querySelectorAll('h2')].map((h) => h.textContent).join(' | '))
})
```

```text
у StrictMode: Tea cup for guest #1 | Tea cup for guest #2 | Tea cup for guest #3
```

Скільки б разів React тепер не викликав `Cup`, номери ті самі, бо кожен виклик лише читає свій проп. Наприкінці
розділу сторінка додає важливе правило: не розраховуйте на певний порядок рендеру компонентів, бо кожен компонент
обчислює свою розмітку самостійно.

### `Detecting impure calculations with StrictMode`

Це згорнутий блок, який у документації називається DeepDive і відкривається клацанням. Прочитайте його обов'язково, бо
він пояснює саме те, що ви робитимете.

Там сказано, що під час рендеру компонент читає три види вхідних даних: пропси, стан і контекст, і всі три слід
вважати лише для читання. Щоб змінити щось у відповідь на дію людини, потрібно встановити стан, а не писати в змінну.

Далі блок пояснює, що Strict Mode у розробці викликає функцію кожного компонента двічі. Тому другий рядок, який друкує
`docs-cup.test.tsx` із частини 1, такий:

```text
у StrictMode:   Tea cup for guest #2 | Tea cup for guest #4 | Tea cup for guest #6
```

Кожна чашка забирає два номери, і на екрані лишаються 2, 4 і 6, а не 1, 2 і 3. Лекція показує той самий результат на
талонах, разом із таблицею всіх кроків. Чистий варіант нічого не помічає, бо два виклики дають те саме, як
`double(2)`, викликаний двічі.

Останній абзац каже, що в збірці для користувачів Strict Mode нічого не робить. Він вмикається обгорткою
`<React.StrictMode>` навколо кореневого компонента, а деякі фреймворки роблять це самі. Ваш шаблон теж це робить.

### `Local mutation: Your component's little secret`

**Mutation** означає зміну наявного значення. Розділ розрізняє дві ситуації, і різниця лише в тому, коли створено
об'єкт. Компонент `TeaGathering` створює порожній масив `cups` і в циклі кладе в нього дванадцять елементів. Це
дозволено, бо масив створено під час цього самого рендеру. Тест показує цей компонент усередині `<StrictMode>` і
показує його ще раз через `rerender`, тобто тіло виконується кілька разів:

Файл `spa/src/lab/f1-d05/docs-tea-gathering.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d05/docs-tea-gathering.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'

// Код компонентів узято зі сторінки Keeping Components Pure. Прибрано export default, а пропу додано тип.
function Cup({ guest }: { guest: number }) {
  return <h2>Tea cup for guest #{guest}</h2>;
}

function TeaGathering() {
  const cups = [];
  for (let i = 1; i <= 12; i++) {
    cups.push(<Cup key={i} guest={i} />);
  }
  return cups;
}

test('TeaGathering у StrictMode', () => {
  const { container, rerender } = render(<StrictMode><TeaGathering /></StrictMode>)
  rerender(<StrictMode><TeaGathering /></StrictMode>)
  const titles = [...container.querySelectorAll('h2')].map((h) => h.textContent)
  console.log('чашок:', titles.length, '| перша:', titles[0], '| остання:', titles[titles.length - 1])
})
```

```text
чашок: 12 | перша: Tea cup for guest #1 | остання: Tea cup for guest #12
```

Чашок рівно дванадцять, хоч тіло виконалося не один раз. Кожен виклик створює власний масив `cups` і кладе в нього
свої дванадцять елементів, тому виклики один одному не заважають.

Сторінка окремо каже, що цей код став би великою проблемою, якби масив чи змінна були створені поза функцією. Саме цю
межу перевіряє ваше сьогоднішнє завдання. Назва **local mutation** означає локальну мутацію, яка нікому не видна.

### `Where you _can_ cause side effects`

Розділ визнає, що зміни врешті потрібні: оновлення екрана, запуск анімації чи зміна даних. Вони відбуваються окремо
від рендеру.

Перше місце для них є обробник події. Він написаний усередині компонента, але під час рендеру не виконується, тому не
зобов'язаний бути чистим. Якщо потрібного обробника знайти не вдалося, то лишається `useEffect`, який запускає код
пізніше, після рендеру. Сторінка каже прямо, що це має бути останнім варіантом. Вона радить спершу спробувати обійтися
лише обчисленням у розмітці.

Завдання дня потрапляє саме в цей другий випадок: рядок журналу має з'явитися, коли картка з'явилася на екрані, а
події клацання в цей момент немає. Тому там доречний ефект.

### `Why does React care about purity?`

Це ще один згорнутий блок. Він називає три можливості, які відкриває чистота: компонент може виконуватися на сервері й
обслуговувати багато запитів, React може пропустити рендер компонента з незмінними вхідними даними, а також кинути
рендер посередині й почати заново, якщо дані змінилися. Посилання на `memo` веде до довідника, а сам `memo` ви
вивчатимете у фазі 2.

### `Recap` і `Challenges`

Підсумок сторінки повторює дві вимоги до компонента, нагадує, що рендер може статися будь-коли, забороняє змінювати
пропси, стан і контекст і ще раз називає порядок: розмітка, потім обробник, потім ефект як останній варіант.

Вправ три, і всі вони показують порушення, яких новачок зазвичай не бачить.

| Вправа | Що порушено | Чого вчить |
|--------|-------------|------------|
| `Fix a broken clock` | компонент під час рендеру змінює клас елемента через `document.getElementById` | змінити те, що повертає компонент, а не сам DOM |
| `Fix a broken profile` | компонент пише в зовнішню змінну, а його діти її читають | компоненти спілкуються через пропси, а не через спільні змінні |
| `Fix a broken story tray` | компонент дописує елемент у масив із пропсів | не чіпати масив батька, а показати елемент окремо або зробити копію |

Вправа про `StoryTray` найближча до завдання дня. Спробуйте її, перш ніж відкривати розв'язок, і зверніть увагу на те,
скільки разів там з'являється зайвий елемент.

## `Understanding Your UI as a Tree`

**Де читати:**
[react.dev/learn/understanding-your-ui-as-a-tree](https://react.dev/learn/understanding-your-ui-as-a-tree).

**Що це за текст.** Це сторінка про те, як подумки представляти застосунок у вигляді двох дерев. У ній є схеми,
застосунок із цитатами й підсумок, а вправ автори поки що не написали.

**Якщо часу мало,** подивіться дві схеми, прочитайте список відмінностей у `The Module Dependency Tree` і `Recap`.

### `Your UI as a tree`

**Дерево** тут означає зв'язки між елементами, де кожен має одного «батька» й кілька «дітей». Сторінка нагадує, що
браузер теж будує дерева: DOM для HTML і CSSOM для стилів. Лекція «Як браузер малює» показала, як браузер перетворює
дерево DOM на пікселі. React будує своє дерево з ваших компонентів і вже з нього оновлює DOM.

### `The Render Tree`

Приклад є застосунком із цитатами, де `App` малює `FancyText` і `InspirationGenerator`, а останній малює ще один
`FancyText` і `Copyright`. Сторінка радить подивитися на схему: стрілка з написом «renders» іде від батька до дитини,
а вгорі стоїть **кореневий компонент** (root component), тобто той, який React показує першим.

### `Where are the HTML tags in the render tree?`

Це згорнутий блок. Він пояснює, чому на схемі немає `<h1>` чи `<p>`: дерево рендеру складається лише з компонентів, бо
React не прив'язаний до браузера. Той самий код може малювати на телефоні чи настільній програмі, де замість HTML є
інші елементи.

### Одне дерево на один рендер

Окремого заголовка цей фрагмент не має, тому шукайте його за словами `single render pass`. Сторінка додає умовний
рендер: `InspirationGenerator` показує або `FancyText`, або новий компонент `Color`, залежно від типу запису. На схемі
такі зв'язки стоять пунктиром із підписом «renders?».

Звідси випливає, що дерево рендеру може відрізнятися від рендеру до рендеру. Лекція показала те саме на компоненті
`Empty`, який з'являється замість талонів.

Далі сторінка вводить два терміни. **Top-level components** є компонентами біля кореня, вони часто містять багато
логіки й впливають на швидкодію всього під собою. **Leaf components** є листками, тобто компонентами без дітей, і вони
зазвичай перемальовуються найчастіше. Запам'ятайте ці слова, бо фаза 2 користується ними під час вимірів.

### `The Module Dependency Tree`

Вузол цього дерева є файлом, а гілка є рядком `import`. Коренем стає **entrypoint**, тобто файл входу, з якого все
починається. У вашому проєкті це `src/main.tsx`.

Сторінка наводить три відмінності цього дерева від дерева рендеру.

| Відмінність | Що сказано | Приклад зі сторінки |
|-------------|------------|---------------------|
| вузли | модулі, а не компоненти | `FancyText.js` замість `FancyText` |
| не лише компоненти | є й файли без компонентів | `inspirations.js` |
| інше місце | компонент може стояти під іншим батьком | `Copyright` у дереві рендеру стоїть під `InspirationGenerator`, а файл `Copyright.js` імпортує `App.js`, бо його передано через `children` |

Третій рядок найважливіший, і лекція показала його на `Footer`.

Наприкінці сторінка пояснює, навіщо все це. **Bundler** є програмою, яка збирає код для користувача, а в вашому
проєкті цю роботу виконує Vite. За деревом модулів вона вирішує, що включити. Великий файл збірки довше завантажується
й довше виконується, і дерево модулів допомагає зрозуміти причину. Лекція «Проєкт: Vite, лінт, TypeScript» показувала,
як це відбувається на вашому проєкті.

### `Recap`

Підсумок повторює все сказане. Вправ на цій сторінці немає: у її тексті стоїть лише позначка, що їх ще потрібно
додати.

## `<StrictMode>`

**Де читати:** [react.dev/reference/react/StrictMode](https://react.dev/reference/react/StrictMode).

**Що це за текст.** Це довідник, а не урок. Тому він складається з короткого опису `Reference` і великого розділу
`Usage` із прикладами, де перевірки вмикаються на тому самому коді.

**Якщо часу мало,** прочитайте `Fixing bugs found by double rendering in development` і `Fixing bugs found by
re-running Effects in development`. Розділи про `ref` і застарілі методи поки можна лише переглянути.

### `Reference`

Цей розділ перелічує чотири додаткові поведінки. Компонент рендериться зайвий раз, ефекти запускаються зайвий раз,
функції, передані в атрибут `ref`, викликаються зайвий раз, а використання застарілих методів перевіряється. Усе це
працює лише в режимі розробки.

Підрозділ `Props` містить одне речення: пропсів компонент не приймає. Підрозділ `Caveats` містить одне важливе
застереження: усередині обгортки вимкнути перевірки неможливо. Якщо дві команди сперечаються про це, то обгортку
доведеться перенести нижче в дереві.

### `Enabling Strict Mode for entire app`

Тут показано той самий код, що у вашому `src/main.tsx`. Документація радить обгортати весь застосунок, особливо новий.
Вона пояснює і чому, хоча перевірки працюють лише в розробці: вони знаходять помилки, які вже є в коді, але які важко
стабільно відтворити в роботі.

### `Enabling Strict Mode for a part of the app`

Обгортка може стояти навколо частини дерева, і тоді перевірки діють на все всередині неї, як би глибоко воно не було.
Прочитайте примітку під прикладом. Вона каже, що в такому випадку React вмикає лише те, що можливо в реальній роботі,
і додатковий запуск ефектів при першому показі тоді не виконується.

Ми перевірили це запуском у лекції дня, розділ «Де діє перевірка», файл `strict-partial.test.tsx`. Для
`<div><Part label="A" /><StrictMode><Part label="B" /></StrictMode></div>` журнал дає `тіло A → тіло B → тіло B → ефект
A → ефект B`. Тіло `B` подвоєно, а циклу ефектів немає.

### `Fixing bugs found by double rendering in development`

Спершу розділ перелічує, що викликається двічі: тіло компонента, причому лише код верхнього рівня, функції, передані в
`useState`, у функції встановлення стану, у `useMemo` і `useReducer`, а також деякі методи класових компонентів. Код в
обробниках подій сюди не входить, бо це інша функція, яка виконується пізніше.

Далі йде розгорнутий приклад. Компонент `StoryTray` дописує «Create Story» в масив із пропсів. Без обгортки на екрані
все здається правильним, аж поки компонент не перемалюється. Тоді сторінка додає зміну кольору при наведенні, і з
кожним наведенням елемент дописується знову. Ось варіант сторінки з наведенням. Наводить і відводить вказівник
бібліотека `user-event` методами `hover` і `unhover`:

Файл `spa/src/lab/f1-d05/docs-story-tray.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d05/docs-story-tray.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

// Файли App.js і StoryTray.js зі сторінки StrictMode, варіант із наведенням, зібрано в один файл.
// Прибрано export default, а даним і пропу додано тип.
type Story = { id: number | string; label: string }

let initialStories: Story[] = [
  {id: 0, label: "Ankit's Story" },
  {id: 1, label: "Taylor's Story" },
];

function App() {
  let [stories, setStories] = useState(initialStories)
  return (
    <div
      style={{
        width: '100%',
        height: '100%',
        textAlign: 'center',
      }}
    >
      <StoryTray stories={stories} />
    </div>
  );
}

function StoryTray({ stories }: { stories: Story[] }) {
  const [isHover, setIsHover] = useState(false);
  const items = stories;
  items.push({ id: 'create', label: 'Create Story' });
  return (
    <ul
      onPointerEnter={() => setIsHover(true)}
      onPointerLeave={() => setIsHover(false)}
      style={{
        backgroundColor: isHover ? '#ddd' : '#fff'
      }}
    >
      {items.map(story => (
        <li key={story.id}>
          {story.label}
        </li>
      ))}
    </ul>
  );
}

test('StoryTray без StrictMode', async () => {
  const user = userEvent.setup()
  render(<App />)
  const labels = () => screen.getAllByRole('listitem').map((li) => li.textContent).join(' | ')
  console.log('показ:          ', labels())
  await user.hover(screen.getByRole('list')) // наведення змінює стан isHover і перемальовує StoryTray
  console.log('після наведення:', labels())
  await user.unhover(screen.getByRole('list'))
  console.log('після відведення:', labels())
})
```

```text
показ:           Ankit's Story | Taylor's Story | Create Story
Encountered two children with the same key, `create`. Keys should be unique so that components maintain their identity across updates. Non-unique keys may cause children to be duplicated and/or omitted — the behavior is unsupported and could change in a future version.
після наведення: Ankit's Story | Taylor's Story | Create Story | Create Story
Encountered two children with the same key, `create`. Keys should be unique so that components maintain their identity across updates. Non-unique keys may cause children to be duplicated and/or omitted — the behavior is unsupported and could change in a future version.
Encountered two children with the same key, `create`. Keys should be unique so that components maintain their identity across updates. Non-unique keys may cause children to be duplicated and/or omitted — the behavior is unsupported and could change in a future version.
після відведення: Ankit's Story | Taylor's Story | Create Story | Create Story | Create Story
```

Перший показ правильний. Кожне наведення й відведення змінює стан `isHover`, React викликає `StoryTray` знову, і тіло
ще раз дописує «Create Story» в той самий масив батька. Тому рядків щоразу більшає, а React попереджає, що ключ
`create` повторюється. Функцію `setStories` код сторінки не використовує, тому на обидва файли з цим прикладом
скаржиться `tsc`: `error TS6133: 'setStories' is declared but its value is never read.` Перед практикою ви видалите їх
разом з усією текою прикладів.

З обгорткою той самий елемент з'являється двічі одразу, без жодного наведення. Ось перший варіант сторінки, без
наведення, усередині `<StrictMode>`:

Файл `spa/src/lab/f1-d05/docs-story-tray-strict.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d05/docs-story-tray-strict.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode, useState } from 'react'
import { render, screen } from '@testing-library/react'
import { test } from 'vitest'

// Файли index.js, App.js і StoryTray.js зі сторінки StrictMode, варіант без наведення, зібрано в один файл.
// Прибрано export default, а даним і пропу додано тип. Обгортку StrictMode ставить тест, як index.js на сторінці.
type Story = { id: number | string; label: string }

let initialStories: Story[] = [
  {id: 0, label: "Ankit's Story" },
  {id: 1, label: "Taylor's Story" },
];

function App() {
  let [stories, setStories] = useState(initialStories)
  return (
    <div
      style={{
        width: '100%',
        height: '100%',
        textAlign: 'center',
      }}
    >
      <StoryTray stories={stories} />
    </div>
  );
}

function StoryTray({ stories }: { stories: Story[] }) {
  const items = stories;
  items.push({ id: 'create', label: 'Create Story' });
  return (
    <ul>
      {items.map(story => (
        <li key={story.id}>
          {story.label}
        </li>
      ))}
    </ul>
  );
}

test('StoryTray у StrictMode', () => {
  render(<StrictMode><App /></StrictMode>)
  console.log('показ:', screen.getAllByRole('listitem').map((li) => li.textContent).join(' | '))
})
```

```text
Encountered two children with the same key, `create`. Keys should be unique so that components maintain their identity across updates. Non-unique keys may cause children to be duplicated and/or omitted — the behavior is unsupported and could change in a future version.
показ: Ankit's Story | Taylor's Story | Create Story | Create Story
```

Головний висновок: `<StrictMode>` показує помилку раніше, ще до того, як ви додасте другу функцію, яка її виявить.

Наприкінці є примітка: React DevTools показує записи консолі з другого виклику блідіше, а в налаштуваннях їх можна
прибрати зовсім. Це ми взяли з документації, бо розширення React DevTools не ставили. Без нього обидва записи в
консолі Chromium виглядають однаково, це ми перевірили.

### `Fixing bugs found by re-running Effects in development`

Сторінка нагадує звичайний порядок: запуск при появі компонента (**mount** означає появу на екрані), прибирання при
зникненні (**unmount**), а між ними прибирання й запуск при зміні залежностей. У режимі перевірки додається один
зайвий цикл «setup + cleanup».

Приклад показує чат, який під'єднується до сервера без прибирання. Функція `createConnection` з файла `chat.js` лише
імітує з'єднання: вона друкує рядок і рахує живі з'єднання. Без обгортки проблему видно лише тоді, коли додано вибір
кімнати й кількість з'єднань починає рости. З обгорткою кількість одразу дорівнює двом. Тест показує перший варіант
чату спершу без обгортки, а потім усередині неї:

Файл `spa/src/lab/f1-d05/docs-chat-strict.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d05/docs-chat-strict.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode, useEffect } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'

// Файли chat.js і App.js зі сторінки StrictMode, перший варіант чату, зібрано в один файл.
// Прибрано export default, а параметрам функції додано типи.
let connections = 0;

function createConnection(serverUrl: string, roomId: string) {
  // A real implementation would actually connect to the server
  return {
    connect() {
      console.log('✅ Connecting to "' + roomId + '" room at ' + serverUrl + '...');
      connections++;
      console.log('Active connections: ' + connections);
    },
    disconnect() {
      console.log('❌ Disconnected from "' + roomId + '" room at ' + serverUrl);
      connections--;
      console.log('Active connections: ' + connections);
    }
  };
}

const serverUrl = 'https://localhost:1234';
const roomId = 'general';

function ChatRoom() {
  useEffect(() => {
    const connection = createConnection(serverUrl, roomId);
    connection.connect();
  }, []);
  return <h1>Welcome to the {roomId} room!</h1>;
}

test('чат без StrictMode і в StrictMode', () => {
  console.log('--- без StrictMode')
  render(<ChatRoom />).unmount()
  connections = 0 // лічимо з'єднання спочатку
  console.log('--- у StrictMode')
  render(<StrictMode><ChatRoom /></StrictMode>)
})
```

```text
--- без StrictMode
✅ Connecting to "general" room at https://localhost:1234...
Active connections: 1
--- у StrictMode
✅ Connecting to "general" room at https://localhost:1234...
Active connections: 1
✅ Connecting to "general" room at https://localhost:1234...
Active connections: 2
```

Усередині `<StrictMode>` React запустив ефект, викликав би прибирання, але ефект його не повертає, і запустив ефект
знову. Тому з'єднань два, а рядка `❌ Disconnected` немає зовсім. Лекція показує те саме на таймерах із числами.

### `Fixing bugs found by re-running ref callbacks in development`

Атрибут `ref` може отримати функцію, і React викличе її, коли елемент з'явиться в DOM. Докладно це вивчає день 15 цієї
фази. Сьогодні досить знати, що для таких функцій діє той самий додатковий цикл запуску й прибирання, і приклад зі
списком тварин показує такий самий витік.

### `Fixing deprecation warnings enabled by Strict Mode`

Це попередження про старі методи класових компонентів на кшталт `UNSAFE_componentWillMount`. Класових компонентів у
вашому проєкті немає, тому цей розділ можна пропустити.

## `useEffect`, розділ `Connecting to an external system`

**Де читати:** [react.dev/reference/react/useEffect](https://react.dev/reference/react/useEffect), потрібний розділ
стоїть одразу на початку `Usage`.

**Що це за текст.** Це довідник хука, дуже довгий. Сьогодні потрібна лише мала частина, бо докладно ефекти вивчає день
16 цієї фази. Прочитайте початок розділу до перших прикладів і згорніть решту.

**Якщо часу мало,** прочитайте два нумеровані списки цього розділу й абзац про зайвий запуск у розробці.

### `Reference`: параметри й застереження

Підрозділ `Parameters` описує два аргументи. **`setup`** є функцією з логікою ефекту, а її результатом може бути
функція прибирання. **`dependencies`** є списком значень, які код використовує, і React порівнює кожне значення з
попереднім через `Object.is`. Лекція «Значення й посилання» пояснювала це порівняння. Підрозділ `Returns` каже, що сам
`useEffect` повертає `undefined`.

У `Caveats` для вас зараз важливі такі думки.

- `useEffect` викликають лише на верхньому рівні компонента, як і будь-який хук.
- Якщо ви не під'єднуєтеся до зовнішньої системи, ефект вам, імовірно, не потрібен. Посилання веде на сторінку, яку
  розбирає день 17 цієї фази.
- Зайвий цикл запуску в режимі розробки названо стрес-тестом, який перевіряє, чи прибирання віддзеркалює запуск.
- Ефект, не спричинений дією людини, зазвичай запускається після того, як браузер намалював сторінку. Ефект,
  спричинений кліком, може запуститися раніше. Це твердження про браузер ми запуском не перевіряли, бо в jsdom немає
  малювання.
- Ефекти виконуються лише в браузері, а під час рендеру на сервері не запускаються. Це ми перевірили файлом нижче.
  Функція `renderToString` з пакета `react-dom/server` перетворює компонент на рядок HTML так, як це робить сервер.

Файл `spa/src/lab/f1-d05/server-render.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d05/server-render.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode, useEffect } from 'react'
import { renderToString } from 'react-dom/server'
import { render } from '@testing-library/react'
import { test } from 'vitest'

let bodies = 0 // скільки разів виконалося тіло
let effects = 0 // скільки разів запустився ефект

function Probe() {
  bodies++
  useEffect(() => { effects++ }, [])
  return <p>Привіт</p>
}

test('renderToString і render', () => {
  console.log('renderToString:', renderToString(<StrictMode><Probe /></StrictMode>), '| тіло:', bodies, '| ефект:', effects)
  bodies = 0
  effects = 0
  render(<StrictMode><Probe /></StrictMode>)
  console.log('render: тіло:', bodies, '| ефект:', effects)
})
```

```text
renderToString: <p>Привіт</p> | тіло: 1 | ефект: 0
render: тіло: 2 | ефект: 2
```

`renderToString` виконав тіло один раз, а ефект не запустив зовсім, хоча компонент стоїть у тій самій обгортці
`<StrictMode>`. Звичайний `render` виконав тіло двічі й запустив ефект двічі, як показувала лекція.

### `Connecting to an external system`

**External system** означає зовнішню систему, тобто будь-який код, яким React не керує. Сторінка наводить приклад
мережі, API браузера й сторонньої бібліотеки. Такі системи треба підтримувати в згоді з тим, що показує компонент.

Приклад із чатом має дві функції. `setup` створює з'єднання й під'єднується, а функція, яку він повертає,
від'єднується. Другий аргумент містить `[serverUrl, roomId]`.

Сторінка описує порядок у трьох пунктах. Ефект запускається, коли компонент з'явився. Після кожного коміту зі
зміненими залежностями спершу виконується прибирання зі старими значеннями, а потім запуск із новими. Прибирання
виконується востаннє, коли компонент зник.

Наступний абзац жирним шрифтом каже: у розробці React виконує запуск і прибирання ще один раз перед справжнім
запуском. Якщо від цього щось видимо зламалося, то у прибирання бракує логіки. Сторінка просить думати про кожен цикл
запуску й прибирання окремо, не намагаючись розрізняти появу, оновлення й зникнення.

Примітка нижче перелічує приклади зовнішніх систем: таймер через `setInterval` і `clearInterval`, підписка на подію
через `addEventListener` і `removeEventListener`, анімація. Перша пара є прикладом із лекції.

Далі йдуть п'ять прикладів, які вмикаються вкладками: чат, глобальна подія миші, анімація, модальне вікно й видимість
елемента. Для сьогоднішнього дня досить першого й другого, а решта знадобляться пізніше.

Завдання дня пише в зовнішній масив, який React не контролює, тому формально цей масив теж є зовнішньою системою. У
справжньому застосунку журнал на масиві трапляється рідко, але механізм запуску й прибирання той самий, а простий
рядок дає змогу побачити його дуже чітко.

### `How to handle the Effect firing twice in development?` на сторінці `Synchronizing with Effects`

**Де читати:** [розділ сторінки Synchronizing with
Effects](https://react.dev/learn/synchronizing-with-effects#how-to-handle-the-effect-firing-twice-in-development). На
картці дня цієї сторінки немає, але на ній докладно описано саме те, про що `useEffect` каже лише кількома реченнями,
і всю сторінку ви читатимете в дні 16 цієї фази.

Прочитайте початок розділу. Він каже, що правильне запитання стосується не одного запуску, а того, як зробити ефект
стійким до повторного показу. Людина не має бачити різниці між одним запуском ефекту й послідовністю запуск,
прибирання, запуск.

Зверніть увагу на блок `Don't use refs to prevent Effects from firing`. Він розбирає спробу уникнути другого запуску
через прапорець у `useRef` і показує, чому це не лікує витік. На сторінці завдання є схожа пастка.

Наприкінці розділу прочитайте приклад `Not an Effect: Buying a product`. Запит на купівлю в ефекті виконався б двічі в
розробці, але справжня проблема полягає не в цьому. Покупку спричиняє клік, тому запит належить обробнику кнопки. Якщо
повторний запуск ламає застосунок, то зазвичай він показав наявну помилку.

## How to Design Programs, `3.1 Designing Functions`

**Де читати:** [розділ у книжці](https://htdp.org/2023-8-14/Book/part_one.html#%28part._sec~3adesign-func%29). Сервер
цього матеріалу називається `htdp-book`.

**Що це за текст.** Це книжка How to Design Programs, друге видання, авторів Matthias Felleisen, Robert Bruce Findler,
Matthew Flatt і Shriram Krishnamurthi, видавництва MIT Press, 2018 року. Її приклади написано навчальною мовою BSL,
схожою на Lisp. Розбір лише коротко переказує цей розділ, а оригінал читайте за посиланням.

**Якщо часу мало,** перегляньте лише `The Design Process` і таблицю нижче. Кроки цього розділу переказує розбір
читання до дня 4 фази 0, а розбір до дня 9 фази 0 показує, чим кожен крок став у TypeScript.

### `The Design Process`

Книжка пропонує кроки в певному порядку. Ось де кожен із них стоїть у сьогоднішній заготовці:

| Крок у книжці | Що він просить | Де це в заготовці дня |
|---------------|----------------|-----------------------|
| подати інформацію даними | записати опис даних | тип `Journal` і масив `shownLines` у файлі `journal.ts` |
| сигнатура, призначення, заголовок | сказати, що функція отримує й повертає, одним реченням сказати, що вона робить, написати заглушку | сигнатура в коді, коментар над функцією, заглушка: `Card` у частині 1 і порожня `removeLine` у частині 2 |
| приклади | наперед записати очікуваний результат | `examples.test.tsx` |
| перелік вхідних даних | записати те, з чого будується результат | коментар `// Вхідні дані: …` у тілі |
| код | замінити заглушку | ваш код за описом у кроках практики |
| перевірка | запустити приклади | `npx vitest run src/lessons/f1-d05` і `npx tsc --noEmit -p tsconfig.app.json` |

Зразком усіх кроків сьогодні є функція `shownLine`. Файл `recipe.test.tsx`, який ви створите в частині 3, перевіряє
саме цю будову.

### Чого в цьому розділі немає

Функції книжки в цій частині лише отримують значення й повертають нове, і мова BSL взагалі не має присвоєння. Тому
рецепт не каже, як бути з функцією, яка змінює дані. Саме такою буде функція `removeLine`, яку ви напишете в частині
2, і для неї кроки рецепта мають трохи іншу форму.

Сигнатура каже `void`, тобто результату немає. Призначення має назвати, що саме функція змінює. Приклади перевіряють
масив після виклику. Лекція покаже це на функції `addGuest` у частині 3, у розділі «Рецепт і чистота».

### `indexOf` і `splice`: окремі сторінки MDN

**Де читати:**
[Array.prototype.indexOf](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/indexOf)
і
[Array.prototype.splice](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/splice).
Цих сторінок на картці немає, але обидва методи знадобляться вам для `removeLine`. Лекція «Масиви й об'єкти функційно»
вже показувала `splice` у таблиці методів, які змінюють масив, а лекція «Значення й посилання» пояснювала, що
`indexOf` порівнює через `===`.

`indexOf(x)` повертає номер першого елемента, рівного `x`, або `-1`, якщо такого елемента немає. `splice(start,
count)` вилучає `count` елементів, починаючи зі `start`, змінює сам масив і повертає масив вилучених елементів.

Ось межа, яку легко пропустити. Сторінка MDN про `splice` каже, що від'ємний `start` рахується від кінця масиву. Тому
`-1` означає останній елемент. Перевіримо:

Файл `spa/src/lab/f1-d05/splice-minus-one.mjs`, запуск з теки `spa`: `node src/lab/f1-d05/splice-minus-one.mjs`:

```js
const a = ['x', 'y', 'z']
console.log(a.indexOf('нема'))
console.log(a.splice(-1, 1), a)
```

```text
-1
[ 'z' ] [ 'x', 'y' ]
```

Отже, якщо передати результат `indexOf` прямо в `splice`, то для відсутнього рядка зникне чужий останній рядок.
Завдання дня окремо просить написати приклад саме на такий випадок. У дослідах на сторінці дня цей запис без перевірки
працює лише тому, що там рядок завжди є.

## Перевірте себе

**1. Де на сторінці `Keeping Components Pure` сказано, що ефект є останнім варіантом, і що там порадять зробити перед
ним?**

<details><summary>Відповідь</summary>

У розділі `Where you _can_ cause side effects`. Сторінка радить спершу спробувати обійтися лише обчисленням у
розмітці, потім шукати потрібний обробник події, і лише тоді брати `useEffect`.

</details>

**2. Чому чашки в прикладі зі `StrictMode` показують номери 2, 4 і 6?**

<details><summary>Відповідь</summary>

Компонент `Cup` збільшує зовнішню змінну `guest`, а Strict Mode викликає його двічі. Кожна чашка витрачає два номери,
а на екрані стоїть результат другого виклику.

</details>

**3. На схемі дерева рендеру зі сторінки `Understanding Your UI as a Tree` компонент `Copyright` стоїть під
`InspirationGenerator`, а на схемі дерева модулів файл `Copyright.js` стоїть під `App.js`. Чому?**

<details><summary>Відповідь</summary>

Елемент `<Copyright />` створює `App`, тому він і імпортує файл. Цей елемент передано в `InspirationGenerator` через
`children`, і саме там він потрапляє в результат показу.

</details>

**4. Що за примітка стоїть під прикладом на сторінці `<StrictMode>` у розділі про частину застосунку, і як це
перевірити?**

<details><summary>Відповідь</summary>

Вона каже, що без обгортки в корені додатковий запуск ефектів при першому показі не виконується. Журнал `тіло A → тіло
B → тіло B → ефект A → ефект B` показує подвоєне тіло й відсутність циклу ефектів.

</details>

**5. Чому документація каже, що запит на купівлю не можна лишити в ефекті, навіть якщо написати прибирання?**

<details><summary>Відповідь</summary>

Вже зроблену покупку неможливо скасувати прибиранням, а причиною покупки є клік, а не показ компонента. Тому запит
належить обробнику кнопки.

</details>

**6. Що станеться, якщо викликати `journal.splice(journal.indexOf(line), 1)` для рядка, якого немає в журналі?**

<details><summary>Відповідь</summary>

`indexOf` поверне `-1`, а `splice(-1, 1)` вилучить останній елемент масиву. Зникне чужий рядок, тому результат
`indexOf` спершу потрібно перевірити.

</details>
