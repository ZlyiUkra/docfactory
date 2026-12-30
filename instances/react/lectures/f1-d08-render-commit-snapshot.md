# Лекція. Фаза 1, день 8. Рендер, коміт і знімок стану

Учора ви навчилися викликати функцію `set`. Ця лекція пояснює, що відбувається після цього виклику: у якому порядку
React викликає ваші функції й змінює документ, чому змінна стану не змінюється в коді, який уже виконується, і що
React робить, коли функцію `set` викликали кілька разів поспіль. Це два найчастіші запитання на співбесіді: чим рендер
відрізняється від коміту і чому стан в обробнику старий. Скільки займає кожна частина, сказано в розділі «Як читати цю
лекцію».

Приклади з React запущено на версії 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node. Вивід під
прикладами справжній. Типи перевірено компілятором `tsc` версії 6.0, а правила лінтера запущено через ESLint із
набором `react-hooks`. 30 грудня 2026 року ми запустили ті самі файли ще й у справжньому браузері, у Chrome 159 зі
звичайним вікном. Вивід був той самий, крім двох прикладів: `trigger.test.tsx`, де браузер інакше розставляє роботу в
часі, і прикладу з `alert`. Біля обох сказано, що показав Chrome. Приклад `fake-timers-hang.test.tsx` ми в браузері не
запускали, бо він навмисно зависає.

Застереження про версію компілятора: у перших лекціях про TypeScript команда `tsc` мала версію 7, а в проєкті `spa`
вона має версію 6.0. Це вимушене обмеження через ESLint. ESLint читає файли TypeScript через пакет
`typescript-eslint`, а цей пакет у версії 8.72 працює лише з TypeScript, нижчим за 6.1. Тому версію TypeScript у `spa`
закріплено на 6.0. Коли `typescript-eslint` запрацює з TypeScript 7, обмеження можна буде зняти.

**Після лекції ви зможете пояснити:**

- з яких трьох кроків складається зміна на екрані і що робить кожен із них;
- чому рендер не завжди змінює документ;
- чому `console.log(cups)` одразу після `setCups(cups + 1)` друкує старе число і чому `await` тут не допомагає;
- чому три `setCups(cups + 1)` поспіль додають один, а три `setCups(c => c + 1)` додають три;
- коли React об'єднує кілька викликів `set` в один рендер, а коли ні;
- що побачить таймер, запущений з обробника, і чому;
- як перевірити таймер у тесті, не чекаючи кілька секунд.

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
| 1 | Три кроки й знімок стану | каса, яка рахує не так; запуск, рендер і коміт; рендер раніше за запис у документ; коміт змінює лише різницю; знімок стану; метод підстановки; чому не допомагає `flushSync` і `await` | 25 хвилин | назвати кроки між викликом `set` і новим текстом на екрані і передбачити, яке значення прочитає обробник |
| 2 | Черга оновлень і таймер | пакетування і його межі; значення проти оновлювача в черзі; мішана черга; коли виконується оновлювач; коли стан не змінюється; дві пастки з функціями; таймер зі старим знімком; підроблені таймери в тесті | 30 хвилин | вибрати між значенням і оновлювачем, простежити чергу оновлень і перевірити таймер у тесті без очікування |
| 3 | Одне клацання від початку до кінця | покроковий приклад одного клацання; рецепт із переліком варіантів; хто яку помилку ловить; типові хибні уявлення; запитання за всю лекцію | 20 хвилин | пройти одне клацання крок за кроком і сказати, який інструмент зловить кожну помилку зі станом |

**Разом на всю лекцію:** 75 хвилин.

## Частина 1 з 3. Три кроки й знімок стану

Ця частина починає з каси, яка після одного клацання показує 1 замість 3, друкує 0 і через три секунди знову показує
0. Ви розберете три кроки, які React робить після виклику `set`, і побачите, чому змінна стану не змінюється в коді,
який уже виконується.

## Каса, яка рахує не так

Каса в кав'ярні має кнопку «Три чашки». Ви пишете обробник так, як підказує досвід з JavaScript:

Уривок, окремо не запускається:

```tsx
function addThree() {
  setCups(cups + 1)
  setCups(cups + 1)
  setCups(cups + 1)
  console.log('тепер чашок:', cups)
  setTimeout(() => alert('чашок: ' + cups), 3000)
}
```

Спочатку `cups` дорівнює нулю. Людина клацає один раз, і все виходить не так, як ви чекали. На екрані з'являється 1, а
не 3. У консолі друкується 0. Через три секунди `alert` показує 0, хоча на екрані вже давно 1.

Кожна з цих трьох несподіванок має точну причину, і всі вони випливають з двох фактів. Перший факт: функція `set` не
змінює змінну, а лише просить React викликати компонент ще раз. Другий факт: кожен виклик компонента має власні
змінні, які ніколи не змінюються. Щоб побачити ці факти, треба спершу зрозуміти, що саме робить React після вашого
виклику.

## Три кроки: запуск, рендер, коміт

Сторінка `Render and Commit` ділить будь-яку зміну на екрані на три кроки.

**Запуск** (trigger) є причиною, через яку React починає роботу. Причин дві: перший показ компонента або зміна стану
цього компонента чи одного з його предків.

**Рендер** є викликом функцій ваших компонентів. Сторінка каже це одним реченням: «"Rendering" is React calling your
components». Функція повертає опис розмітки. Якщо в цьому описі є інші компоненти, React викликає і їх, поки не
отримає повний опис.

**Коміт** є записом у документ. React порівнює новий опис із попереднім і змінює в DOM лише те, що відрізняється. При
першому показі він створює всі вузли й додає їх у документ.

Приклади цієї лекції можна запустити самому. Кожен приклад є окремим файлом тестів у теці `spa/src/lab/f1-d08/`. У
файлі лежать і компоненти, і тест, який їх показує й клацає. Над кожним прикладом стоїть команда, яка запускає його з
теки `spa`. Прапорець `--disable-console-intercept` у кінці команди просить Vitest друкувати кожен `console.log`
одразу, без службового заголовка над ним. У блоках виводу стоять лише рядки, які надрукували сам код і React, а
підсумок Vitest ми не показуємо. Частина прикладів навмисно порушує правила, і `tsc` та лінтер знайдуть ці порушення,
коли перевірятимуть увесь `spa/src`. Тому в кожній частині, коли ви закінчили з лекцією й розбором читання та
переходите до практики, видаліть теку `spa/src/lab/f1-d08/`. У наступній частині ви створите її знову, бо її приклади
не потребують файлів із попередньої. Практика дня лежить в іншій теці, `spa/src/lessons/f1-d08/`, і від цього не
постраждає.

Запуск і рендер не відбуваються одночасно. Ось що видно при першому показі, якщо викликати React без допоміжних
функцій Testing Library:

Файл `spa/src/lab/f1-d08/trigger.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/trigger.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { createRoot } from 'react-dom/client'
import { test } from 'vitest'

function Hello() {
  console.log('React викликав Hello')
  return <p>Вітаємо</p>
}

test('запуск і рендер', async () => {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: false })
  const box = document.createElement('div')
  const root = createRoot(box)
  root.render(<Hello />)
  console.log('одразу після root.render:', JSON.stringify(box.innerHTML))
  await new Promise((resolve) => setTimeout(resolve))
  console.log('трохи пізніше:', JSON.stringify(box.innerHTML))
})
```

```text
одразу після root.render: ""
React викликав Hello
трохи пізніше: "<p>Вітаємо</p>"
```

Виклик `root.render` є запуском. Він лише поставив завдання, а саму роботу React виконав пізніше. Перший рядок тесту,
`Object.assign(…)`, вимикає режим тестів React. Цей рядок потрібен, якщо Vitest запущено з параметром `--globals`: тоді
без нього React друкує попередження, що оновлення відбулося поза обгорткою `act`. Так називається функція React для
тестів, яка змушує його виконати відкладені оновлення до перевірок. Без параметра `--globals` Testing Library режим
тестів не вмикає, і попередження не з'являється навіть без рядка `Object.assign(…)`.

У Chrome останній рядок цього прикладу інший: `трохи пізніше: ""`. Документ ще порожній, а «React викликав Hello»
друкується вже після нього. Рядок із `setTimeout` чекає нуль мілісекунд, і браузер устигає виконати цей таймер раніше,
ніж роботу, яку відклав React. Якщо чекати не нуль, а 50 мілісекунд, у Chrome теж з'являється `<p>Вітаємо</p>`. Отже,
обіцянка тут лише одна: одразу після `root.render` документ ще не змінений. Коли саме React виконає роботу, залежить
від середовища, тому не прив'язуйте свій код до `setTimeout` з нулем.

### Усі три кроки на одному компоненті

Компонент `Order` показує чек, поле для побажань і нижній рядок, який ні від чого не залежить. Під час рендеру `Order`
читає текст чека прямо з документа, щоб ми побачили, що там лежить у цю мить. Спостерігач `MutationObserver` є засобом
браузера, який записує зміни текстів і вузлів у документі, і jsdom теж його має:

Файл `spa/src/lab/f1-d08/three-steps.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/three-steps.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

function Receipt({ cups }: { cups: number }) {
  console.log('  рендер Receipt, cups =', cups)
  return <p id="receipt">Чашок: {cups}</p>
}
function Footer() {
  console.log('  рендер Footer')
  return <small>Дякуємо!</small>
}
function Order() {
  const [cups, setCups] = useState(1)
  const [, setTick] = useState(0)
  console.log('  рендер Order: cups =', cups, '| у документі зараз:', document.getElementById('receipt')?.textContent)
  return (
    <>
      <Receipt cups={cups} />
      <input aria-label="побажання" />
      <button onClick={() => setCups(cups + 1)}>Ще чашка</button>
      <button onClick={() => setTick((t) => t + 1)}>Рендер без змін</button>
      <Footer />
    </>
  )
}

test('три кроки на одному компоненті', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  console.log('Перший показ')
  const { container } = render(<Order />)
  const input = screen.getByLabelText<HTMLInputElement>('побажання')
  await user.type(input, 'без цукру')
  const changes: MutationRecord[] = []
  const observer = new MutationObserver((list) => changes.push(...list))
  observer.observe(container, { subtree: true, childList: true, characterData: true, characterDataOldValue: true })
  function report() {
    changes.push(...observer.takeRecords())
    console.log('  змін у документі:', changes.length, changes.map((r) => `${r.oldValue} → ${r.target.textContent}`))
    changes.length = 0
  }
  console.log('Клацання «Ще чашка»')
  fireEvent.click(screen.getByRole('button', { name: 'Ще чашка' }))
  report()
  console.log('Клацання «Рендер без змін»')
  fireEvent.click(screen.getByRole('button', { name: 'Рендер без змін' }))
  report()
  console.log('те саме поле?', input === screen.getByLabelText('побажання'), '| у полі:', input.value)
})
```

```text
Перший показ
  рендер Order: cups = 1 | у документі зараз: undefined
  рендер Receipt, cups = 1
  рендер Footer
Клацання «Ще чашка»
  рендер Order: cups = 2 | у документі зараз: Чашок: 1
  рендер Receipt, cups = 2
  рендер Footer
  змін у документі: 1 [ '1 → 2' ]
Клацання «Рендер без змін»
  рендер Order: cups = 2 | у документі зараз: Чашок: 2
  рендер Receipt, cups = 2
  рендер Footer
  змін у документі: 0 []
те саме поле? true | у полі: без цукру
```

Цей вивід варто читати рядок за рядком, бо в ньому є все.

**Рендер відбувається раніше за запис у документ.** Під час другого рендеру `cups` уже дорівнює 2, а в документі ще
лежить «Чашок: 1». Тому під час рендеру не можна покладатися на те, що документ уже новий.

**Рендер іде вниз по дереву.** Батько перемалювався, тому React викликав і `Receipt`, і `Footer`, хоча `Footer` ні від
чого не залежить і пропсів не отримує. Перемальовується той компонент, стан якого змінився, і всі компоненти під ним.
Сторінка каже, що так працює поведінка за замовчуванням, а оптимізацію робити зарано. Цим займається фаза 2.

**Коміт змінює лише різницю.** Після першого клацання в документі змінився один текстовий вузол: `1` став `2`. Весь
абзац React не створював заново.

**Рендер не гарантує зміни в документі.** Друге клацання викликало всі три функції, але опис вийшов таким самим, тому
записано нуль змін.

**Вузли зберігаються.** Поле лишилося тим самим об'єктом, тому набраний текст нікуди не дівся. Сторінка `Render and
Commit` пояснює це так: поле стоїть у тому самому місці JSX, що й минулого разу, тому React його не чіпає. Це поле
некероване, тобто текст тримає сам браузер.

Є одне уточнення, яке помітно лише інструментом. Досі спостерігач стежив за текстами й складом вузлів. Тепер він
стежитиме лише за атрибутами, а компоненти `Receipt`, `Footer` і `Order` файл повторює з попереднього прикладу без
змін:

Файл `spa/src/lab/f1-d08/attributes.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/attributes.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

function Receipt({ cups }: { cups: number }) {
  console.log('  рендер Receipt, cups =', cups)
  return <p id="receipt">Чашок: {cups}</p>
}
function Footer() {
  console.log('  рендер Footer')
  return <small>Дякуємо!</small>
}
function Order() {
  const [cups, setCups] = useState(1)
  const [, setTick] = useState(0)
  console.log('  рендер Order: cups =', cups, '| у документі зараз:', document.getElementById('receipt')?.textContent)
  return (
    <>
      <Receipt cups={cups} />
      <input aria-label="побажання" />
      <button onClick={() => setCups(cups + 1)}>Ще чашка</button>
      <button onClick={() => setTick((t) => t + 1)}>Рендер без змін</button>
      <Footer />
    </>
  )
}

test('атрибути під час рендеру без змін', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  const { container } = render(<Order />)
  const input = screen.getByLabelText<HTMLInputElement>('побажання')
  await user.type(input, 'без цукру')
  const observer = new MutationObserver(() => {})
  observer.observe(container, { subtree: true, attributes: true, attributeOldValue: true })
  fireEvent.click(screen.getByRole('button', { name: 'Рендер без змін' }))
  for (const record of observer.takeRecords()) {
    // oldValue є значенням атрибута перед цією зміною, а null означає, що атрибута не було
    console.log((record.target as Element).tagName, record.attributeName, 'було:', JSON.stringify(record.oldValue))
  }
  console.log('у полі:', input.value, '| код поля:', input.outerHTML)
})
```

```text
  рендер Order: cups = 1 | у документі зараз: undefined
  рендер Receipt, cups = 1
  рендер Footer
  рендер Order: cups = 1 | у документі зараз: Чашок: 1
  рендер Receipt, cups = 1
  рендер Footer
INPUT name було: null
INPUT name було: ""
у полі: без цукру | код поля: <input aria-label="побажання">
```

Перші шість рядків друкує сам компонент під час двох рендерів. Рядок із `null` означає, що атрибута `name` не було, і
React його поставив. Рядок із порожніми лапками означає, що атрибут мав порожнє значення, і React його прибрав. Останній
рядок показує, що набраний текст лишився, а атрибута `name` на полі немає. Отже, під час рендеру без змін React
ненадовго ставить цей атрибут і прибирає його. Ваш код не повинен на це зважати, бо значення поля це не зачіпає.

### Що означає слово «рендер»

Лекція «Як браузер малює» описала кроки браузера: стилі, компонування й малювання. У щоденній мові їх теж називають
рендерингом, тому слова легко сплутати. Документація React навмисно називає крок браузера малюванням (painting).

| Крок | Хто виконує | Що відбувається | Що видно в нашому досліді |
|------|-------------|-----------------|---------------------------|
| запуск | ваш виклик `set` | React отримує прохання | нічого |
| рендер | React викликає ваші функції | обчислюється новий опис | рядки «рендер …» |
| коміт | React | записуються зміни в DOM | рядок «змін у документі» |
| малювання | браузер | на екрані з'являється результат | у jsdom цього кроку немає, бо він нічого не малює |

Останній рядок спирається на лекцію «Як браузер малює» й сторінку `Render and Commit`. Запуском його перевірити не
можна.

Сторінка окремо нагадує, що рендер мусить бути чистим обчисленням. Той самий вхід має давати той самий вихід, і
функція не повинна змінювати те, що існувало до неї. Цю тему розглядав день «Чистота й дерево», а тепер видно одну з
причин: React може викликати функцію частіше, ніж ви думаєте.

## Знімок стану

Тепер головне. Подивіться на рядок `const [cups, setCups] = useState(1)`. Слово `const` тут справжнє: змінна `cups` у
межах одного виклику функції ніколи не змінюється. Кожен рендер є окремим викликом функції, а кожен виклик має власну
змінну `cups`. Її значення React видає на початку виклику, і далі воно лишається таким до кінця.

**Знімком стану** називають значення змінної стану в межах одного рендеру. Сторінка `State as a Snapshot` формулює
правило так: «A state variable's value never changes within a render». Обробник створюється під час рендеру, тому
бачить змінні саме цього рендеру. Це звичайне замикання, про яке йшлося в лекції «Функції та замикання», і нічого
особливого React тут не додає.

Це можна побачити прямо. Збережемо обробник кожного рендеру в масив і викличемо старі обробники пізніше:

Файл `spa/src/lab/f1-d08/snapshot.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/snapshot.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

const reports: (() => void)[] = []

function Order() {
  const [cups, setCups] = useState(1)
  function report() {
    console.log('цей обробник бачить cups =', cups)
  }
  reports.push(report)
  return <button onClick={() => setCups(cups + 1)}>Чашок: {cups}</button>
}

test('знімок стану в обробниках', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Order />)
  await user.click(screen.getByRole('button'))
  await user.click(screen.getByRole('button'))
  console.log('на кнопці:', screen.getByRole('button').textContent, '| рендерів:', reports.length)
  reports[0]()
  reports[1]()
  reports[2]()
})
```

```text
на кнопці: Чашок: 3 | рендерів: 3
цей обробник бачить cups = 1
цей обробник бачить cups = 2
цей обробник бачить cups = 3
```

Три рендери створили три різні функції з трьома різними змінними. Стан у самому React уже дорівнює 3, а стара функція
й далі бачить 1, бо читає власну змінну, а не комірку всередині React.

### Метод підстановки

Сторінка радить простий прийом: подумки підставте значення стану в код обробника. Якщо в цьому рендері `cups` дорівнює
нулю, обробник із першого прикладу означає те саме, що:

```text
setCups(0 + 1)
setCups(0 + 1)
setCups(0 + 1)
console.log('тепер чашок:', 0)
setTimeout(() => alert('чашок: ' + 0), 3000)
```

Так усі три несподіванки стають очевидними. Друк показує нуль, бо там стоїть нуль. Таймер показує нуль, бо там стоїть
нуль. Функцію `set` тричі просять записати одиницю.

### Чому не допомагає очікування

Перша думка часто така: `set` просто ще не встиг, треба трохи почекати. Це хибна думка, і її можна спростувати
найсильнішим способом. React має функцію `flushSync`, яка змушує його виконати рендер і коміт просто зараз, ще до
наступного рядка. Вона потрібна для рідкісних випадків, коли документ має оновитися негайно. Порівняймо:

Файл `spa/src/lab/f1-d08/flush-sync.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/flush-sync.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { flushSync } from 'react-dom'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

function Order() {
  const [cups, setCups] = useState(1)
  const text = () => document.getElementById('receipt')!.textContent
  return (
    <>
      <p id="receipt">Чашок: {cups}</p>
      <button onClick={() => {
        setCups(cups + 1)
        console.log('після set:       cups =', cups, '| у документі:', text())
      }}>звичайно</button>
      <button onClick={() => {
        flushSync(() => setCups(cups + 1))
        console.log('після flushSync: cups =', cups, '| у документі:', text())
      }}>flushSync</button>
    </>
  )
}

test('set і flushSync', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Order />)
  await user.click(screen.getByRole('button', { name: 'звичайно' }))
  await user.click(screen.getByRole('button', { name: 'flushSync' }))
})
```

```text
після set:       cups = 1 | у документі: Чашок: 1
після flushSync: cups = 2 | у документі: Чашок: 3
```

Читайте другий рядок. Рендер і коміт уже завершилися, документ показує 3, а змінна цього обробника так і лишилася 2.
Отже, причина не в часі. Новий рендер створив нову змінну, а стару змінну ніхто не змінював і змінювати не буде. З
тієї самої причини не допомагає і `await`: після нього обробник читає ту саму змінну.

Якщо наступне значення потрібне в тому самому обробнику, обчисліть його самі й покладіть в іншу змінну: `const next =
cups + 1`, потім `setCups(next)`. Довідник `useState` радить саме це в розділі `I've updated the state, but logging
gives me the old value`.

### Навіщо це взагалі так влаштовано

Знімок захищає від помилок із часом. Сторінка `State as a Snapshot` наводить форму, яка надсилає повідомлення із
затримкою п'ять секунд. Людина натискає «Надіслати» адресатові Alice, а поки триває затримка, змінює поле на Bob.
Повідомлення все одно каже про Alice, бо обробник бачить стан на мить натискання. Завдяки цьому вам не треба думати,
чи змінилося щось, поки код чекав.

## Що винести з частини 1

- Зміна на екрані складається із запуску, рендеру і коміту. Запуск лише ставить завдання, рендер викликає функції, а
  коміт записує різницю в документ.
- Під час рендеру документ ще старий, і рендер не завжди змінює документ.
- Рендер батька викликає і всіх дітей, навіть тих, що ні від чого не залежать.
- Змінна стану в межах одного рендеру ніколи не змінюється. Обробник бачить знімок того рендеру, у якому його
  створено.
- Метод підстановки: підставте значення стану в обробник, і результат стане очевидним.
- Ні `flushSync`, ні `await` не змінюють змінну обробника. Наступне значення обчислюють у новій змінній.

## Зупинка після частини 1: перевірте себе

**1. Під час другого рендеру компонент читає текст чека з документа. Що він там побачить?**

<details><summary>Відповідь</summary>

Старий текст. Рендер відбувається раніше за коміт, тому документ змінюється лише після рендеру.

</details>

**2. Чому `console.log(cups)` після `setCups(cups + 1)` друкує старе число навіть після `await`?**

<details><summary>Відповідь</summary>

Обробник читає змінну свого рендеру, а `set` її не змінює, а лише просить новий рендер з новою змінною. Очікування не
допомагає, бо стару змінну ніхто не змінює.

</details>

**3. Друге клацання викликало всі три компоненти, але опис не змінився. Скільки змін потрапить у документ?**

<details><summary>Відповідь</summary>

Жодної. Коміт записує лише різницю між новим і попереднім описом.

</details>

## Частина 2 з 3. Черга оновлень і таймер

Перша частина показала, що обробник бачить знімок стану, а `set` лише просить новий рендер. Ця частина пояснює, що
React робить, коли `set` викликали кілька разів поспіль: як він збирає виклики в чергу, коли об'єднує їх в один рендер
і чому таймер бачить старе значення.

## Черга оновлень

Тепер про саму функцію `set`. Вона не лише просить новий рендер, а ще й записує, що зробити зі станом. React складає
ці записи в **чергу** й обробляє її під час наступного рендеру. Сторінка `Queueing a Series of State Updates` описує
це так: React чекає, поки виконається весь код обробника, і лише тоді береться за оновлення.

### Пакетування

**Пакетуванням** (batching) називають те, що кілька викликів `set` дають один рендер. Без нього кожен виклик `set`
запускав би окремий рендер, і людина могла б побачити наполовину оновлений екран. Ось як далеко це правило сягає:

Файл `spa/src/lab/f1-d08/batch-two.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/batch-two.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

let parents = 0
let children = 0
function Child({ onDone }: { onDone: () => void }) {
  children = children + 1
  const [paid, setPaid] = useState(0)
  return <button onClick={() => { setPaid(paid + 1); onDone() }}>Оплачено: {paid}</button>
}
function Parent() {
  parents = parents + 1
  const [total, setTotal] = useState(0)
  return <><Child onDone={() => setTotal(total + 1)} /><p>Разом: {total}</p></>
}

test('один рендер на два компоненти', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Parent />)
  console.log('перший показ: батько', parents, '| дитина', children)
  await user.click(screen.getByRole('button'))
  console.log('після клацання: батько', parents, '| дитина', children)
})
```

```text
перший показ: батько 1 | дитина 1
після клацання: батько 2 | дитина 2
```

Одне клацання змінило стан у двох різних компонентах, а рендер був один на обох. Наступний дослід показує межі цього
правила. Кожна кнопка компонента `Batch` викликає `set` по-своєму, а функція `count` виконує дію й друкує, скільки разів
React викликав компонент. Числа нижче надруковано в jsdom. Там Testing Library загортає клацання в `act`, і React
завершує роботу відразу після події. У Chrome ті самі кнопки дали ті самі числа (перевірено 29.12.2026):

Файл `spa/src/lab/f1-d08/batch-cases.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/batch-cases.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

let renders = 0
function Batch() {
  renders = renders + 1 // кожен виклик компонента додає одиницю
  const [a, setA] = useState(0)
  const [b, setB] = useState(0)
  const tick = () => new Promise((resolve) => setTimeout(resolve))
  return (
    <>
      <button onClick={() => { setA(a + 1); setB(b + 1) }}>обробник</button>
      <button onClick={() => { setTimeout(() => { setA(a + 1); setB(b + 1) }) }}>таймер</button>
      <button onClick={async () => { setA(a + 1); await Promise.resolve(); setB(b + 1) }}>await проміса</button>
      <button onClick={async () => { setA(a + 1); await tick(); setB(b + 1) }}>await таймера</button>
      <button onClick={() => setA((n) => n + 1)}>один set</button>
    </>
  )
}
async function count(name: string, action: () => Promise<void>) {
  const before = renders
  await action()
  await new Promise((resolve) => setTimeout(resolve, 50)) // чекаємо, поки спрацюють таймери кнопок
  console.log(name, '| рендерів:', renders - before)
}
const button = (name: string) => screen.getByRole('button', { name })

test('межі пакетування', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Batch />)
  await count('два set в обробнику', () => user.click(button('обробник')))
  await count('два set у setTimeout', () => user.click(button('таймер')))
  await count('set, await проміса, set', () => user.click(button('await проміса')))
  await count('set, await таймера, set', () => user.click(button('await таймера')))
  await count('подвійне клацання', () => user.dblClick(button('один set')))
})
```

```text
два set в обробнику | рендерів: 1
два set у setTimeout | рендерів: 1
set, await проміса, set | рендерів: 2
set, await таймера, set | рендерів: 2
подвійне клацання | рендерів: 2
```

Таблиця пояснює, звідки взялося кожне число. Обидва варіанти з `await` стоять у ній одним рядком:

| Що зроблено | Рендерів | Чому |
|-------------|----------|------|
| два `set` в обробнику | 1 | обидва виклики стоять в одному обробнику |
| два `set` усередині одного `setTimeout` | 1 | React об'єднує їх і поза обробниками |
| `set`, потім `await`, потім `set` | 2 | код після `await` виконується вже після того, як обробник повернув керування |
| подвійне клацання, по одному `set` на клацання | 2 | кожна подія обробляється окремо |

Останній рядок сторінка пояснює так: React не об'єднує оновлення з різних навмисних подій, наприклад клацань. Якщо
перше клацання вимкнуло кнопку форми, друге вже не надішле її вдруге. Для вашого коду рядок з `await` означає таке:
якщо обробник викликає `set` і до, і після `await`, між цими викликами React покаже проміжний стан.

### Що лежить у черзі

Функція `set` приймає два види значень, і вони діють у черзі по-різному.

- **Будь-яке значення, крім функції,** означає «заміни стан на це». Те, що було в черзі перед ним, не має значення.
- **Функція** означає «обчисли наступне значення з попереднього». Таку функцію називають **оновлювачем**. React
  передає їй те, що вийшло перед нею в черзі, а не змінну рендеру.

Тепер два варіанти кнопки «Три чашки», коли `cups` дорівнює нулю:

| Виклик | Що лягає в чергу | Як React проходить чергу | Результат |
|--------|------------------|--------------------------|-----------|
| `setCups(cups + 1)` тричі | заміни на 1, заміни на 1, заміни на 1 | 1, потім 1, потім 1 | 1 |
| `setCups(c => c + 1)` тричі | три оновлювачі | 0 → 1, 1 → 2, 2 → 3 | 3 |

Перший рядок є наслідком знімка: `cups + 1` обчислив JavaScript ще до виклику `set`, і всі три рази вийшла одиниця.
Другий рядок працює тому, що оновлювач не читає `cups`.

### Простежимо мішану чергу

Візьмемо чергу, де є обидва види. Кнопка «мішана» викликає чотири `set` поспіль, а `cups` спочатку дорівнює 1. Кнопка
«навпаки» викликає два:

Файл `spa/src/lab/f1-d08/queue-mixed.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/queue-mixed.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

function Till() {
  const [cups, setCups] = useState(1)
  function mixed() {
    setCups(cups + 2)
    setCups((c) => c * 2)
    setCups(10)
    setCups((c) => c - 1)
    console.log('наприкінці обробника cups =', cups)
  }
  function swapped() {
    setCups((c) => c * 2)
    setCups(cups + 2)
  }
  return (
    <>
      <p>Чашок: {cups}</p>
      <button onClick={mixed}>мішана</button>
      <button onClick={swapped}>навпаки</button>
    </>
  )
}

test('мішана черга', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Till />)
  await user.click(screen.getByRole('button', { name: 'мішана' }))
  console.log(screen.getByText(/Чашок/).textContent)
  await user.click(screen.getByRole('button', { name: 'навпаки' }))
  console.log(screen.getByText(/Чашок/).textContent)
})
```

```text
наприкінці обробника cups = 1
Чашок: 9
Чашок: 11
```

Таблиця проходить чергу кнопки «мішана» запис за записом:

| Запис у черзі | Що отримує | Що повертає |
|---------------|------------|-------------|
| заміни на `3`, бо `cups + 2` дорівнює `1 + 2` | `1`, не використовується | `3` |
| `c => c * 2` | `3` | `6` |
| заміни на `10` | `6`, не використовується | `10` |
| `c => c - 1` | `10` | `9` |

Кнопка «навпаки» показує, що порядок має значення. Спочатку `cups` дорівнює 9. Оновлювач дає 18, а наступний запис
замінює стан на `9 + 2`, тобто на 11. Якби React просто складав або об'єднував зміни, порядок не мав би значення.

### Коли саме виконується оновлювач

Сторінка каже, що React проходить чергу під час наступного рендеру, коли компонент викликає `useState`. Перевірмо, де
стоять оновлювачі серед інших рядків:

Файл `spa/src/lab/f1-d08/updater-time.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/updater-time.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

function Till() {
  console.log('рендер: початок')
  const [cups, setCups] = useState(0)
  console.log('рендер: cups =', cups)
  function add() {
    console.log('обробник: початок')
    setCups((c) => { console.log('  перший оновлювач, c =', c); return c + 1 })
    setCups((c) => { console.log('  другий оновлювач, c =', c); return c + 1 })
    console.log('обробник: кінець')
  }
  return <button onClick={add}>Чашок: {cups}</button>
}

test('коли виконується оновлювач', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Till />)
  console.log('--- перше клацання')
  await user.click(screen.getByRole('button'))
  console.log('--- друге клацання')
  await user.click(screen.getByRole('button'))
})
```

```text
рендер: початок
рендер: cups = 0
--- перше клацання
обробник: початок
  перший оновлювач, c = 0
обробник: кінець
рендер: початок
  другий оновлювач, c = 1
рендер: cups = 2
--- друге клацання
обробник: початок
обробник: кінець
рендер: початок
  перший оновлювач, c = 2
  другий оновлювач, c = 3
рендер: cups = 4
```

Друге клацання показує те, що описує сторінка: обробник закінчився, рендер почався, усередині `useState` виконалися
обидва оновлювачі, і лише потім компонент отримав число. Перше клацання показує виняток, про який сторінка не згадує:
перший оновлювач виконався ще всередині виклику `set`. Це внутрішня оптимізація React: коли черга порожня, він може
обчислити результат наперед, щоб перевірити, чи стан узагалі зміниться. Ми спостерігали цей виняток у нашому запуску,
і в документації він не описаний, тому покладатися на нього не можна.

Висновок з цього простий: не робіть в оновлювачі нічого, що залежить від моменту виклику. Сторінка вимагає, щоб
оновлювач був чистим і лише повертав результат. У `StrictMode`, тобто в перевірному режимі розробки, React викликає
кожен оновлювач двічі й один результат відкидає. Перевіримо це на тому самому компоненті `Till`, який файл повторює з
попереднього досліду. Змінилося лише те, що компонент тепер показано всередині `StrictMode`, а наприкінці друкується
текст кнопки:

Файл `spa/src/lab/f1-d08/updater-strict.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/updater-strict.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode, useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

function Till() {
  console.log('рендер: початок')
  const [cups, setCups] = useState(0)
  console.log('рендер: cups =', cups)
  function add() {
    console.log('обробник: початок')
    setCups((c) => { console.log('  перший оновлювач, c =', c); return c + 1 })
    setCups((c) => { console.log('  другий оновлювач, c =', c); return c + 1 })
    console.log('обробник: кінець')
  }
  return <button onClick={add}>Чашок: {cups}</button>
}

test('оновлювачі в StrictMode', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<StrictMode><Till /></StrictMode>)
  console.log('--- перше клацання')
  await user.click(screen.getByRole('button'))
  console.log('--- друге клацання')
  await user.click(screen.getByRole('button'))
  console.log(screen.getByRole('button').textContent)
})
```

```text
рендер: початок
рендер: cups = 0
рендер: початок
рендер: cups = 0
--- перше клацання
обробник: початок
  перший оновлювач, c = 0
обробник: кінець
рендер: початок
  перший оновлювач, c = 0
  другий оновлювач, c = 1
  другий оновлювач, c = 1
рендер: cups = 2
рендер: початок
рендер: cups = 2
--- друге клацання
обробник: початок
обробник: кінець
рендер: початок
  перший оновлювач, c = 2
  перший оновлювач, c = 2
  другий оновлювач, c = 3
  другий оновлювач, c = 3
рендер: cups = 4
рендер: початок
рендер: cups = 4
Чашок: 4
```

Кожен рендер тепер видно двічі, бо в цьому режимі React двічі викликає й сам компонент. Після другого клацання кожен
оновлювач надрукував свій рядок двічі з тим самим `c`. Після першого клацання перший оновлювач теж надрукував двічі:
один раз усередині виклику `set`, як у попередньому досліді, і один раз під час рендеру. Кнопка показує 4, тобто
результат такий самий, як без `StrictMode`. Якщо оновлювач чистий, ви цього не помітите.

### Коли стан не змінюється

Якщо нове значення збігається зі старим, React пропускає оновлення. Він порівнює значення через `Object.is`, тобто
функцію, яка перевіряє, чи це те саме значення:

Файл `spa/src/lab/f1-d08/same-value.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/same-value.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

let renders = 0
function Same() {
  renders = renders + 1
  const [cups, setCups] = useState(1)
  return <><button onClick={() => setCups(1)}>Записати 1</button><button onClick={() => setCups(2)}>Записати 2</button><p>{cups}</p></>
}

test('те саме значення', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  const click = async (name: string) => {
    await user.click(screen.getByRole('button', { name }))
    console.log(name, '| рендерів усього:', renders)
  }

  render(<Same />)
  await click('Записати 1')
  await click('Записати 2')
  await click('Записати 2')
  await click('Записати 2')
})
```

```text
Записати 1 | рендерів усього: 1
Записати 2 | рендерів усього: 2
Записати 2 | рендерів усього: 3
Записати 2 | рендерів усього: 3
```

Запис того самого значення рендеру не дав. Третій рядок показує межу, про яку попереджає довідник `useState`: іноді
React ще раз викликає компонент, а вже потім пропускає його дітей. На екрані нічого не змінюється, і ваш код не
повинен на це зважати.

Через те саме порівняння не працює запис `order.cups = 5; setOrder(order)`, де в стані лежить об'єкт `order`. Об'єкт
той самий, тому React вважає, що змін немає, і рендеру не буде. Це тема дня «Об'єкти й масиви в стані».

### Дві пастки з функціями

Функція `set` вважає будь-яку функцію оновлювачем. Звідси випливають дві помилки, і обидві ми перевірили запуском.

**Оновлювач без `return`.** Запис `setCups((c) => { c + 1 })` має фігурні дужки, тому нічого не повертає:

Файл `spa/src/lab/f1-d08/forgot-return.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/forgot-return.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

function Forgot() {
  const [cups, setCups] = useState(1)
  return <button onClick={() => setCups((c) => { c + 1 })}>Чашок: {cups}</button>
}

test('оновлювач без return', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Forgot />)
  await user.click(screen.getByRole('button'))
  console.log('на кнопці:', JSON.stringify(screen.getByRole('button').textContent))
})
```

```text
на кнопці: "Чашок: "
```

Стан став `undefined`, тому на кнопці лишився текст без числа. Запуск не друкує помилки, тому таку пастку легко
пропустити. `tsc` її ловить: `TS2345`, тип `(c: number) => void` не підходить. Повний вивід компілятора стоїть у частині
3 лекції, у розділі «Хто яку помилку ловить».

**Функція як значення.** Якщо ви хочете зберегти в стані саму функцію, запис `setHandler(other)` не спрацює: React
викличе `other` і запише результат. Так само поводиться `useState(other)` при першому показі. Довідник радить
дописувати стрілку: `setHandler(() => other)`. Ось усі три випадки на одному компоненті:

Файл `spa/src/lab/f1-d08/function-in-state.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/function-in-state.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'

function basic() {
  console.log('React викликав basic')
  return 100
}
function premium() {
  console.log('React викликав premium')
  return 200
}
function Plan() {
  const [rule, setRule] = useState<() => number>(basic)
  console.log('у стані лежить:', typeof rule, rule)
  return (
    <>
      <button onClick={() => setRule(premium)}>без стрілки</button>
      <button onClick={() => setRule(() => premium)}>зі стрілкою</button>
    </>
  )
}

test('функція в стані', async () => {
  const user = userEvent.setup() // цей об'єкт набирає текст і натискає кнопки замість людини
  render(<Plan />)
  await user.click(screen.getByRole('button', { name: 'без стрілки' }))
  await user.click(screen.getByRole('button', { name: 'зі стрілкою' }))
})
```

```text
React викликав basic
у стані лежить: number 100
React викликав premium
у стані лежить: number 200
у стані лежить: function [Function: premium]
```

Перші два рядки стосуються першого показу: `useState(basic)` викликав функцію, і в стані опинилося число 100. Наступні
два рядки дало клацання «без стрілки»: React викликав `premium` і записав число 200. Останній рядок дало клацання «зі
стрілкою»: React викликав стрілку, вона повернула `premium`, і в стані лежить сама функція. Отже, коли стан має
зберігати функцію, завжди дописуйте стрілку.

### Чи завжди потрібен оновлювач

Довідник у блоці `Is using an updater always preferred?` каже, що зазвичай різниці немає. React гарантує, що до
наступного клацання стан уже оновлено, тому обробник клацання не бачить застарілого значення на своєму початку.
Оновлювач потрібен у двох випадках: коли в одному обробнику кілька оновлень того самого стану і коли виклик `set`
відкладено. Наступний розділ розбирає другий випадок.

## Таймер: знімок живе довше за рендер

Стрілка в `setTimeout` є замиканням так само, як обробник. Вона бачить змінні рендеру, у якому її створили, навіть
якщо виконується через хвилину. Це дає два наслідки: таймер читає старе значення, а виклик `set` із таймера теж
обчислює нове значення зі старого. Подивімося на другий наслідок. Компонент `Delayed` має два лічильники, і кнопка
збільшує обидва на один, але через секунду: перший передає в `set` число, а другий оновлювач. Людина клацає тричі, поки
ця секунда не минула. Чекати секунду тест не буде, а пересуне час сам. Як це працює, пояснює підрозділ «Як перевірити
таймер у тесті» нижче.

Файл `spa/src/lab/f1-d08/delayed.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/delayed.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { act, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test, vi } from 'vitest'

function Delayed() {
  const [byValue, setByValue] = useState(0)
  const [byUpdater, setByUpdater] = useState(0)
  function later() {
    setTimeout(() => {
      setByValue(byValue + 1)
      setByUpdater((n) => n + 1)
    }, 1000)
  }
  return <button onClick={later}>Числом: {byValue}, оновлювачем: {byUpdater}</button>
}

test('таймер і знімок', async () => {
  vi.useFakeTimers({ shouldAdvanceTime: true })
  const timedUser = userEvent.setup({ advanceTimers: vi.advanceTimersByTime })
  render(<Delayed />)
  await timedUser.click(screen.getByRole('button'))
  await timedUser.click(screen.getByRole('button'))
  await timedUser.click(screen.getByRole('button'))
  await act(async () => { vi.advanceTimersByTime(1000) })
  console.log(screen.getByRole('button').textContent)
})
```

```text
Числом: 1, оновлювачем: 3
```

Три клацання не змінювали стану, тому всі три стрілки створено в одному рендері, де `byValue` дорівнює нулю. Усі вони
записали `0 + 1`. Перший запис змінив стан на 1, а наступні два не змінили нічого. Оновлювач не читає змінну рендеру,
тому порахував правильно. Той самий механізм стоїть за вправою `Fix a request counter` на сторінці черги.

### Як перевірити таймер у тесті

Чекати три секунди в кожному тесті незручно. Vitest уміє підміняти таймери: виклик `vi.useFakeTimers()` замінює
`setTimeout` підробкою, яка нічого не виконує сама, а `vi.advanceTimersByTime(3000)` виконує все, що мало спрацювати
за цей час. Такий запис має дві особливості у зв'язці з Testing Library.

**Перша.** Бібліотека `user-event` між діями робить коротку затримку через `setTimeout`, а підроблений таймер сам не
спрацює. Тому `userEvent.setup` отримує параметр `advanceTimers: vi.advanceTimersByTime`, щоб бібліотека сама
пересувала час. Це описано на сторінці `user-event: Options`.

**Друга.** Testing Library після кожної дії чекає на справжній `setTimeout(0)`. Якщо таймери повністю зупинені, цього
не станеться, і тест зависне. Перевірмо запис `vi.useFakeTimers()` без параметрів:

Файл `spa/src/lab/f1-d08/fake-timers-hang.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/fake-timers-hang.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test, vi } from 'vitest'

test('таймери повністю зупинені', async () => {
  vi.useFakeTimers() // без параметрів таймери повністю зупинені
  const timedUser = userEvent.setup({ advanceTimers: vi.advanceTimersByTime })
  render(<button>Чашка</button>)
  console.log('клацаємо')
  await timedUser.click(screen.getByRole('button'))
  console.log('клацання завершилося')
})
```

Із довгого звіту Vitest тут лишено рядок друку й рядок помилки:

```text
клацаємо
TestTimeoutError: Test timed out in 5000ms.
```

Рядка «клацання завершилося» немає, бо клацання так і не закінчилося. Якщо ваш тест із таймерами падає з такою помилкою,
спершу перевірте параметри `vi.useFakeTimers`.

Параметр `shouldAdvanceTime: true` змушує підроблений час іти разом зі справжнім, і тест проходить. Звідси побічний
наслідок: підроблений час рухається й сам. Ось таймер на 1000 мс, який ми проматуємо лише на 999 мс:

Файл `spa/src/lab/f1-d08/advance-time.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/advance-time.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test, vi } from 'vitest'

test('час іде разом зі справжнім', async () => {
  vi.useFakeTimers({ shouldAdvanceTime: true })
  const timedUser = userEvent.setup({ advanceTimers: vi.advanceTimersByTime })
  const spy = vi.fn() // шпигун запам'ятовує кожен свій виклик
  render(<button onClick={() => setTimeout(spy, 1000)}>Запустити</button>)
  await timedUser.click(screen.getByRole('button'))
  console.log('викликів до проматування:', spy.mock.calls.length)
  vi.advanceTimersByTime(999)
  console.log('викликів після 999 мс:', spy.mock.calls.length)
})
```

```text
викликів до проматування: 0
викликів після 999 мс: 1
```

Таймер спрацював після проматування на 999 мс, бо підроблений час під час клацання вже встиг посунутися разом зі
справжнім. Тому не пишіть перевірок «через 999 мс ще не спрацювало». Перевіряйте лише те, що до проматування виклику не
було, а після проматування він є.

Є ще третя особливість, яка стосується лише таймера, що змінює стан. Тоді проматування треба обгорнути в `await
act(async () => { ... })`, як у прикладі вище, інакше React не встигне оновити екран до наступного рядка. Перевірмо це
на тому самому компоненті `Delayed`, який файл повторює з досліду вище. Проматування тепер стоїть без `act`, а
порожній виклик `act` стоїть після друку:

Файл `spa/src/lab/f1-d08/delayed-no-act.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/delayed-no-act.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { act, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test, vi } from 'vitest'

function Delayed() {
  const [byValue, setByValue] = useState(0)
  const [byUpdater, setByUpdater] = useState(0)
  function later() {
    setTimeout(() => {
      setByValue(byValue + 1)
      setByUpdater((n) => n + 1)
    }, 1000)
  }
  return <button onClick={later}>Числом: {byValue}, оновлювачем: {byUpdater}</button>
}

test('проматування без act', async () => {
  vi.useFakeTimers({ shouldAdvanceTime: true })
  const timedUser = userEvent.setup({ advanceTimers: vi.advanceTimersByTime })
  render(<Delayed />)
  await timedUser.click(screen.getByRole('button'))
  await timedUser.click(screen.getByRole('button'))
  await timedUser.click(screen.getByRole('button'))
  vi.advanceTimersByTime(1000)
  console.log('без act:', screen.getByRole('button').textContent)
  await act(async () => {}) // дає React завершити відкладену роботу
  console.log('після act:', screen.getByRole('button').textContent)
})
```

```text
без act: Числом: 0, оновлювачем: 0
після act: Числом: 1, оновлювачем: 3
```

Таймери вже спрацювали, але кнопка ще показує старі числа, бо React не оновив документ. Перевірка, поставлена відразу
після такого проматування, побачила б старий текст. У завданні дня таймер лише викликає функцію `onReport`, тому там
`act` не потрібен.

Чому в завданні дня взагалі стоїть `onReport`, а не `alert`? Подивімося, що робить `alert` у jsdom:

Файл `spa/src/lab/f1-d08/alert-jsdom.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/alert-jsdom.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { test } from 'vitest'

test('alert у jsdom', () => {
  const answer = window.alert('чашок: 0')
  console.log('alert повернув:', answer)
})
```

```text
Not implemented: Window's alert() method
alert повернув: undefined
```

Перший рядок друкує сам jsdom, бо вікна він показати не може. Другий рядок показує, що виклик нічого не повернув. Отже,
сам `alert` прикладові нічого не скаже, і його довелося б підміняти, як робить розбір читання. Функцію-проп підмінити
простіше: приклад передає замість неї шпигуна `vi.fn()`, який запам'ятовує, з чим його викликали.

На сторінці `f1-d08.html` проп викликає справжній `alert`. За описом MDN браузер показує вікно й чекає, поки людина
його закриє. Ми перевірили це в Chrome: щойно вікно закрили, наступний рядок обробника прочитав на кнопці ще 0, а
після обробника там стояло 1. У практиці частини 1 ви це бачили: поки вікно відкрите, на сторінці ще стоїть 0, а 1
з'являється, коли ви його закриєте. Обробник чекає на вікно, а React оновлює екран лише після обробника.

## Що винести з частини 2

- Кілька викликів `set` в одному обробнику чи в одному таймері дають один рендер. Після `await` і на окремих клацаннях
  рендерів більше.
- Значення в `set` означає «заміни», а функція-оновлювач означає «обчисли з попереднього в черзі».
- Три `setCups(cups + 1)` дають 1, а три `setCups(c => c + 1)` дають 3.
- Оновлювач має бути чистим, бо `StrictMode` викликає його двічі. Той самий стан за `Object.is` рендеру не дає.
- Оновлювач без `return` записує `undefined`, а функцію в стан кладуть через стрілку `() => other`.
- Таймер бачить знімок рендеру, у якому його створили, тому відкладений `set` пишуть оновлювачем. У тесті таймер
  проматують підробленим часом.

## Зупинка після частини 2: перевірте себе

**1. Кнопка викликає `setCups(cups + 2)`, `setCups(c => c * 2)`, `setCups(10)`, `setCups(c => c - 1)` при `cups = 1`.
Що буде після рендеру?**

<details><summary>Відповідь</summary>

Буде 9. Черга дає 3, потім 6, потім заміну на 10, потім 9.

</details>

**2. Людина тричі клацнула кнопку, яка через секунду викликає `setByValue(byValue + 1)`. Скільки стане?**

<details><summary>Відповідь</summary>

Стане 1. Усі три стрілки створено в рендері, де `byValue` дорівнює нулю, тому всі записали 1. Оновлювач порахував би 3.

</details>

**3. Тест із `vi.useFakeTimers()` без параметрів завис на клацанні. Чому?**

<details><summary>Відповідь</summary>

Testing Library після дії чекає справжній `setTimeout(0)`, а таймери повністю зупинені. Допомагає параметр
`shouldAdvanceTime: true` і `advanceTimers` для `user-event`.

</details>

## Частина 3 з 3. Одне клацання від початку до кінця

Дві перші частини розібрали знімок стану і чергу оновлень. Остання частина складає їх в одне клацання, пройдене від
початку до кінця, і показує, як перелік варіантів у тестах і інструменти перевірки ловлять помилки зі станом.

## Покроковий приклад: одне клацання від початку до кінця

Зберемо все разом. Компонент `Till` має стан `cups`, початкове значення 1. Обробник робить чотири речі:

Файл `spa/src/lab/f1-d08/one-click.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/one-click.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test, vi } from 'vitest'

function Till() {
  const [cups, setCups] = useState(1)
  console.log('рендер: cups =', cups)
  function handleClick() {
    setCups(cups + 2)
    setCups((c) => c * 2)
    console.log('обробник: cups =', cups)
    setTimeout(() => console.log('таймер: cups =', cups), 1000)
  }
  return <button onClick={handleClick}>Чашок: {cups}</button>
}

test('одне клацання від початку до кінця', async () => {
  vi.useFakeTimers({ shouldAdvanceTime: true })
  const timedUser = userEvent.setup({ advanceTimers: vi.advanceTimersByTime })
  render(<Till />)
  await timedUser.click(screen.getByRole('button'))
  console.log('на кнопці:', screen.getByRole('button').textContent)
  vi.advanceTimersByTime(1000)
})
```

```text
рендер: cups = 1
обробник: cups = 1
рендер: cups = 6
на кнопці: Чашок: 6
таймер: cups = 1
```

| Крок | Хто діє | Що відбувається |
|------|---------|-----------------|
| 1 | React | перший рендер, `useState(1)` дає `cups = 1`, коміт створює кнопку з текстом «Чашок: 1» |
| 2 | людина | клацає, React викликає `handleClick` першого рендеру |
| 3 | JavaScript | обчислює `1 + 2` і викликає `setCups(3)`, у черзі запис «заміни на 3» |
| 4 | JavaScript | викликає `setCups` з функцією, функція лягає в чергу |
| 5 | `console.log` | друкує 1, бо змінна цього рендеру не змінювалася |
| 6 | `setTimeout` | запам'ятовує стрілку, яка замкнула ту саму змінну |
| 7 | React | обробник закінчився, тому починається другий рендер |
| 8 | `useState(1)` | проходить чергу: 3, потім `3 * 2`, повертає 6, аргумент 1 ігнорує |
| 9 | React | коміт змінює лише текст кнопки |
| 10 | таймер | через секунду стрілка друкує 1, хоча екран давно показує 6 |

## Рецепт: перелік варіантів

Сьогодні рецепт із книжки How to Design Programs застосовується до нового виду даних. Функція `set` приймає число або
функцію, тобто оновлення є **itemization**: значення є одним із кількох видів. Розбір читання до дня 3 цієї фази
пояснював, що книжка вимагає тоді по одній гілці й щонайменше по одному прикладу на кожен варіант.

У практиці ви запишете цей опис даних типом у файлі `queue.ts`. Ось той самий шаблон на іншому прикладі: знижка задана або готовою
ціною, або функцією від старої ціни.

Файл `spa/src/lab/f1-d08/discount.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/discount.test.ts --disable-console-intercept`:

```ts
import { test } from 'vitest'

type Discount = number | ((price: number) => number)

function applyDiscount(price: number, discount: Discount): number {
  if (typeof discount === 'function') {
    return discount(price)
  }
  return discount
}

test('applyDiscount', () => {
  console.log(applyDiscount(100, 80))
  console.log(applyDiscount(100, (p) => p / 2))
})
```

```text
80
50
```

Перевірка `typeof discount === 'function'` є тим самим звуженням, яке пояснювала лекція «TypeScript: основи»:
усередині гілки компілятор знає, що це функція, а після неї знає, що це число. Що буде, якщо оновлень багато,
вирішуєте вже ви у своєму завданні. Вправа `Implement the state queue yourself` на сторінці черги містить готовий
розв'язок такої задачі, тому відкрийте її лише після своєї функції.

Друга особливість сьогоднішнього рецепта стосується кроку «приклади». Зазвичай приклад записує очікування, яке ви
знаєте. Сьогодні практика просить записати очікування, у якому ви, можливо, помиляєтеся. Запишіть його до запуску. Якщо
приклад упаде, це покаже місце, де ваша модель React не збігається з реальною.

## Хто яку помилку ловить

| Помилка | `tsc` | ESLint | Під час роботи |
|---------|-------|--------|----------------|
| читання `cups` після `setCups` | мовчить | мовчить | старе число |
| три `setCups(cups + 1)` | мовчить | мовчить | плюс один замість плюс три |
| `await` після `set`, щоб дочекатися | мовчить | мовчить | те саме старе число |
| `setTimeout` читає `cups` | мовчить | мовчить | число на мить клацання |
| `cups++` | `TS2588`, змінна є константою | мовчить | `TypeError` |
| оновлювач без `return` | `TS2345` | `@typescript-eslint/no-unused-expressions` | стан стає `undefined` |
| `setCups` у тілі компонента | мовчить | `react-hooks/set-state-in-render` | `Too many re-renders` |
| `order.cups = 5; setOrder(order)` | мовчить | `react-hooks/immutability` | екран не змінюється |

Останні чотири рядки таблиці можна перевірити таким файлом:

Файл `spa/src/lab/f1-d08/mistakes.tsx`:

```tsx
import { useState } from 'react'

// Кожен компонент цього файлу містить одну помилку з таблиці.
export function Increment() {
  const [cups] = useState(1)
  return <button onClick={() => { cups++ }}>Чашок: {cups}</button>
}
export function NoReturn() {
  const [cups, setCups] = useState(1)
  return <button onClick={() => setCups((c) => { c + 1 })}>Чашок: {cups}</button>
}
export function InBody() {
  const [cups, setCups] = useState(1)
  setCups(cups + 1) // виклик стоїть у тілі компонента, а не в обробнику
  return <p>Чашок: {cups}</p>
}
export function SameObject() {
  const [order, setOrder] = useState({ cups: 1 })
  function change() {
    order.cups = 5 // змінює старий об'єкт
    setOrder(order) // передає той самий об'єкт
  }
  return <button onClick={change}>Чашок: {order.cups}</button>
}
```

Команда `tsc` знаходить у ньому дві помилки:

```text
$ npx tsc --noEmit -p tsconfig.app.json --pretty false
src/lab/f1-d08/mistakes.tsx(6,35): error TS2588: Cannot assign to 'cups' because it is a constant.
src/lab/f1-d08/mistakes.tsx(10,41): error TS2345: Argument of type '(c: number) => void' is not assignable to parameter of type 'SetStateAction<number>'.
  Type '(c: number) => void' is not assignable to type '(prevState: number) => number'.
    Type 'void' is not assignable to type 'number'.
```

Команда `npx eslint src/lab/f1-d08/mistakes.tsx` знаходить три помилки. До кожної вона друкує довге пояснення зі
шматком коду. Тому ми просимо ESLint видати результат у форматі JSON, а короткий скрипт Node друкує з нього лише номер
рядка й назву правила. Команду запускають з теки `spa`:

```bash
npx eslint src/lab/f1-d08/mistakes.tsx -f json | node -e "
  const [file] = JSON.parse(require('fs').readFileSync(0))
  for (const m of file.messages) console.log('рядок ' + m.line + ':', m.ruleId)"
```

```text
рядок 10: @typescript-eslint/no-unused-expressions
рядок 14: react-hooks/set-state-in-render
рядок 20: react-hooks/immutability
```

Рядок 6 у цьому виводі відсутній, тому ESLint про `cups++` мовчить. Тепер запустимо ці компоненти у файлі тестів
поруч, щоб побачити стовпець «Під час роботи». Файл імпортує чотири компоненти з `mistakes.tsx`:

Файл `spa/src/lab/f1-d08/mistakes.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d08/mistakes.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'
import { Increment, InBody, NoReturn, SameObject } from './mistakes'

test('помилки під час роботи', () => {
  window.addEventListener('error', (event) => {
    event.preventDefault() // не даємо jsdom друкувати весь стек, беремо лише текст помилки
    console.log('помилка в обробнику:', String(event.error))
  })
  const first = render(<Increment />)
  fireEvent.click(screen.getByRole('button'))
  first.unmount()
  const second = render(<NoReturn />)
  fireEvent.click(screen.getByRole('button'))
  console.log('на кнопці:', JSON.stringify(screen.getByRole('button').textContent))
  second.unmount()
  try {
    render(<InBody />)
  } catch (error) {
    console.log('помилка під час рендеру:', (error as Error).message)
  }
  render(<SameObject />)
  fireEvent.click(screen.getByRole('button'))
  console.log('на кнопці:', screen.getByRole('button').textContent)
})
```

```text
помилка в обробнику: TypeError: Assignment to constant variable.
на кнопці: "Чашок: "
помилка під час рендеру: Too many re-renders. React limits the number of renders to prevent an infinite loop.
на кнопці: Чашок: 1
```

Рядки виводу йдуть у тому самому порядку, що й компоненти у файлі. Останній рядок показує, що кнопка лишилася зі старим
числом, хоча `order.cups` уже дорівнює 5.

Перші чотири рядки таблиці перевіряє ось такий файл. Обробник `addThree` узято з початку лекції:

Файл `spa/src/lab/f1-d08/silent.tsx`:

```tsx
import { useState } from 'react'

export function Silent() {
  const [cups, setCups] = useState(0)
  function addThree() {
    setCups(cups + 1)
    setCups(cups + 1)
    setCups(cups + 1)
    console.log('тепер чашок:', cups)
    setTimeout(() => alert('чашок: ' + cups), 3000)
  }
  async function addAndWait() {
    setCups(cups + 1)
    await Promise.resolve() // спроба дочекатися нового значення
    console.log('після await:', cups)
  }
  return (
    <>
      <button onClick={addThree}>Три чашки</button>
      <button onClick={addAndWait}>Чашка й очікування</button>
    </>
  )
}
```

Про цей файл `tsc` і ESLint не друкують нічого.

Перші чотири рядки є саме темою дня. Ні компілятор, ні лінтер про них нічого не скажуть, бо для типів і правил код
правильний. Такі помилки ловлять лише приклади, тому день і просить їх писати.

## Типові хибні уявлення

**«`set` асинхронний, треба просто почекати».** Чекати немає чого. Навіть `flushSync`, який завершує рендер і коміт
негайно, не змінює змінну в обробнику, бо нове значення лежить у новій змінній нового виклику.

**«Рендер змінює документ».** Рендер лише викликає функції й отримує опис. Документ змінює коміт, і лише там, де є
різниця.

**«Якщо компонент перемалювався, він щось змінив на екрані».** Друге клацання в нашому досліді викликало три функції й
записало нуль змін.

**«Перемальовується лише компонент, стан якого змінився».** Перемальовуються також усі компоненти під ним, навіть якщо
їхні пропси ті самі.

**«React складає всі `set` з одного обробника».** React нічого не складає. Він проходить чергу по порядку: заміна
стирає те, що було, а оновлювач рахує від попереднього. Тому порядок записів має значення.

**«Оновлювач завжди кращий за значення».** Для одного виклику в обробнику клацання різниці немає. Оновлювач потрібен,
коли оновлень кілька або коли виклик відкладено.

**«Таймер покаже поточний стан».** Таймер бачить змінну рендеру, у якому його створили. Щоб прочитати найсвіжіше
значення поза рендером, існує `ref`, про який ітиметься в день «Ref».

## Як це проявиться далі в React

Номери днів у цьому переліку рахуються від початку фази 1.

- **День 9, об'єкти й масиви в стані.** Порівняння через `Object.is` пояснить, чому зміна об'єкта не дає рендеру, а
  заміна дає.
- **День 13, редюсер.** Редюсер теж описує зміну стану функцією від попереднього значення, так само як оновлювач.
- **День 15, ref.** Значення в `ref` не є знімком: таймер прочитає найсвіжіше значення, а зміна не викличе рендеру.
- **Дні 16–19, ефекти.** Ефект теж є замиканням одного рендеру, тому застаріле значення в таймері стане головною темою
  залежностей.
- **Фаза 2.** Профайлер покаже, скільки часу займає рендер кожного компонента, а день «Узгодження дерева» пояснить, як
  саме React знаходить різницю.
- **Співбесіда.** Два запитання з вступу тепер мають точні відповіді: рендер є викликом функції, коміт є записом у
  DOM, а стан в обробнику старий, бо це змінна того рендеру, у якому створено обробник.

## Перевірте себе

**1. Компонент перемалювався, але в документі нічого не змінилося. Чи можливо це, і що відбулося?**

<details><summary>Відповідь</summary>

Можливо. Рендер є лише викликом функції компонента. Новий опис збігся з попереднім, тому на кроці коміту React не
записав нічого.

</details>

**2. `cups` дорівнює 4. Що надрукує `console.log(cups)` одразу після `setCups(cups + 1)` і чому не допоможе `await`
між ними?**

<details><summary>Відповідь</summary>

`4`. Функція `set` не змінює цю змінну, вона лише просить новий рендер. Новий рендер створить нову змінну, а цей
обробник читає стару, тому `await` нічого не змінить. Навіть після `flushSync` тут буде 4.

</details>

**3. Яким стане `cups` після `setCups(cups + 1); setCups(cups + 1); setCups(c => c + 1)`, якщо спочатку було 0?**

<details><summary>Відповідь</summary>

`2`. Перші два записи означають «заміни на 1», а оновлювач отримує 1 і повертає 2.

</details>

**4. Яким стане `cups` після `setCups(c => c + 1); setCups(5)`, якщо спочатку було 0?**

<details><summary>Відповідь</summary>

`5`. Оновлювач дав 1, а наступний запис замінив стан на 5. Заміна не дивиться на те, що було перед нею.

</details>

**5. Обробник викликає `setA(1)`, потім `await fetch(...)`, потім `setB(2)`. Скільки рендерів запустить це клацання і
чому не один?**

<details><summary>Відповідь</summary>

Два. Код після `await` виконується вже після того, як обробник повернув керування, тому React встигає обробити першу
чергу окремо. Ми перевірили це на `await` із промісом і таймером у jsdom. Запитів до мережі в досліді не було.

</details>

**6. Кнопка запускає `setTimeout(() => setCups(cups + 1), 1000)`. Людина клацає двічі за секунду. Що покаже екран і як
отримати плюс два?**

<details><summary>Відповідь</summary>

Плюс один. Між клацаннями рендеру не було, тому обидві стрілки бачать те саме `cups`. Плюс два дасть оновлювач:
`setTimeout(() => setCups(c => c + 1), 1000)`.

</details>

**7. Чому в тесті дня стоїть `vi.useFakeTimers({ shouldAdvanceTime: true })`, а не просто `vi.useFakeTimers()`?**

<details><summary>Відповідь</summary>

Testing Library після кожної дії чекає на справжній `setTimeout(0)`. Повністю зупинені таймери цього не дадуть, і тест
зависне. Параметр змушує підроблений час іти разом зі справжнім.

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| запуск | причина, з якої React починає роботу: перший показ або зміна стану |
| рендер | виклик функцій компонентів, який дає опис розмітки |
| коміт | запис різниці в документ |
| малювання | крок браузера, який показує результат на екрані; у документації React це painting |
| знімок стану | значення змінної стану, незмінне в межах одного рендеру |
| пакетування | об'єднання кількох викликів `set` в один рендер; англійською batching |
| черга оновлень | список записів, які React проходить під час наступного рендеру |
| оновлювач | функція, передана в `set`, яка обчислює наступне значення з попереднього |
| `flushSync` | функція React, яка змушує виконати рендер і коміт негайно |
| `Object.is` | функція, якою React перевіряє, чи значення те саме |
| підроблені таймери | заміна `setTimeout` у тесті, де час пересуває сам тест |

## Що читати далі

- [Розбір читання до цього дня](../reading/f1-d08-reading.md): що саме написано в матеріалах дня й де що шукати.
- `flushSync`: сторінка довідника з попередженням, коли не варто цього робити.
- `Object.is`: сторінка MDN про порівняння, яким користується React.
- `MutationObserver`: сторінка MDN про спостерігач зі сьогоднішнього досліду.
- Fake timers у Vitest: посібник про підроблені таймери.
- Updating Objects in State: сторінка, яку ви читатимете в день 9 цієї фази.

---

Лекцію написано для цього плану. Вона спирається на документацію React, Testing Library, Vitest, сторінки MDN і
переказує рецепт із книжки How to Design Programs. Усе переказано своїми словами, а права на ці тексти належать їхнім
авторам.
