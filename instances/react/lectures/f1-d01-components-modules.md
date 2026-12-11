# Лекція. Фаза 1, день 1. Компоненти й модулі

З цієї лекції починається сам React. Вона пояснює, що таке компонент, коли React його викликає, як розкласти
компоненти по файлах і чому компонент не можна оголошувати всередині іншого компонента. Скільки займає кожна частина,
сказано в розділі «Як читати цю лекцію».

Усі приклади з React запущено на версії 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node. Приклади
без React запущено на Node 24. Вивід під прикладами справжній. Чотири твердження про справжній браузер ми перевірили в
Chrome 158 без вікна: це Chrome, який не показує вікна на екрані, а сторінку й консоль за нього читає програма.
Сторінки віддавав сервер розробки Vite 8.3, той самий, що запускає `npm run dev`. Кожне таке місце позначено поруч.

**Після лекції ви зможете пояснити:**

- чим компонент відрізняється від елемента, а елемент від вузла DOM;
- у якому порядку React викликає компоненти і куди при цьому йдуть дані;
- чому велика літера в назві змінює значення запису;
- що станеться, якщо переплутати типовий та іменований імпорт, і чому різні інструменти кажуть про це по-різному;
- як React вирішує, оновити компонент чи створити його заново;
- чому компонент, оголошений усередині іншого компонента, втрачає стан, і що робити замість цього.

## Як читати цю лекцію

Лекція довга, тому її поділено на чотири частини. Кожна частина розрахована на один підхід. Між частинами можна
зупинитися на годину чи на день: кожна наступна починає з кількох речень про те, що з попередніх для неї потрібне.
Перші три частини закінчуються розділом «Що винести з частини» з кількома твердженнями, які варто забрати з собою, і
короткою зупинкою із запитаннями лише за цією частиною. Четверта частина закінчується запитаннями за всю лекцію.

Час у таблиці пораховано за обсягом тексту, по тисячі символів за хвилину, з округленням до п'яти хвилин угору. У час
першої частини входить вступ лекції і цей розділ, у час четвертої розділи від «Перевірте себе» до кінця. Запуск коду з
лекції іде понад цей час.

| Частина | Назва | Про що вона | Час | Що ви вмієте після неї |
|---|---|---|---|---|
| 1 | Компонент, елемент і рендер | сторінка з копіями; компонент як функція і його пропси; компонент, елемент і вузол DOM; порядок викликів під час рендеру; подвійний виклик у `StrictMode`; велика літера в назві тега | 30 хвилин | написати компонент із пропсами, вжити його як тег і передбачити порядок, у якому React викличе компоненти |
| 2 | Файли, стан і місце в дереві | компоненти в модулях; типовий та іменований експорт; що кажуть `tsc`, Node, Vitest і Chrome про переплутаний імпорт; `import type` і `verbatimModuleSyntax`; стан як пам'ять компонента на місці в дереві; коли React оновлює, а коли створює заново | 25 хвилин | розкласти компоненти по файлах, упізнати помилку імпорту за повідомленням і сказати, чи збереже React стан на місці |
| 3 | Компонент усередині компонента | термостат усередині кімнати втрачає стан; поле пошуку втрачає фокус після першої літери; виправлення через рівень файла й пропси; правило лінтера `static-components`; які функції всередині компонента дозволені | 20 хвилин | знайти компонент, оголошений усередині іншого, і перенести його на рівень файла |
| 4 | Рецепт і підсумок | рецепт проєктування компонента як функції; типові хибні уявлення; як це проявиться далі; запитання за всю лекцію | 20 хвилин | спроєктувати новий компонент за рецептом від даних до прикладів |

**Разом на всю лекцію:** 95 хвилин.

## Частина 1 з 4. Компонент, елемент і рендер

Ця частина знайомить із компонентом. Ви побачите, що компонент є звичайною функцією, чим він відрізняється від
елемента і вузла DOM, у якому порядку React викликає компоненти і чому назва компонента мусить починатися з великої
літери.

## Сторінка, яку важко змінювати

Уявіть сторінку погоди. Для кожного міста на ній стоїть такий самий блок:

Файл `drills/f1-d01/weather-copies.html`, відкрийте його в браузері:

```html
<section>
  <h2>Львів</h2>
  <p>Вітер: 5 м/с</p>
  <p>Вологість: 62 %</p>
</section>
<section>
  <h2>Одеса</h2>
  <p>Вітер: 9 м/с</p>
  <p>Вологість: 71 %</p>
</section>
```

Поки міст два, це терпимо. Коли міст стане тридцять, а замовник попросить виділити назву показника жирним, правити
доведеться шістдесят рядків. Одну з копій ви неодмінно пропустите, і сторінка стане неоднаковою.

У лекції «DOM і події», розділ «Сторінка як дерево об'єктів», ви вже будували вузли зі звичайного JavaScript через
`document.createElement`. Повтор можна винести у функцію, але тоді всі подальші зміни на екрані ви теж описуєте самі:
знайти вузол, змінити текст, додати клас. Хотілося б іншого: один раз описати блок, дати йому назву, вживати його як
тег з різними даними, а про зміни в DOM не думати. Саме це дає React, і цей блок у ньому називається компонентом.

## Компонент: функція, яка описує шматок екрана

**Компонент** — це звичайна функція JavaScript, назва якої починається з великої літери і яка повертає опис того, що
показати. Ось компонент для одного показника погоди:

Частина файла `spa/src/lab/f1-d01/WeatherPage.tsx`, окремо не запускається:

```tsx
type ReadingProps = { label: string; value: string }

function Reading({ label, value }: ReadingProps) {
  return <p>{label}: {value}</p>
}
```

Подивимося на кожен рядок:

- `type ReadingProps` описує дані, які компонент отримує. Це звичайний тип TypeScript із лекції «TypeScript: основи».
- `function Reading(...)` оголошує функцію. Нічого особливого в ній немає, і React не вимагає жодного спеціального
  слова.
- `<p>{label}: {value}</p>` схоже на HTML, але це **JSX**: запис усередині JavaScript, який описує розмітку. Ви вже
  бачили його в лекції «Функції та замикання», розділ «Як це проявиться в React»: фігурні дужки вставляють значення
  виразу. Докладно про JSX розповість наступний день.

Вживають компонент як тег:

Уривок, окремо не запускається:

```tsx
<Reading label="Вітер" value="5 м/с" />
```

Значення, які батьківський компонент передає дитині в такому тегу, — це **пропси** (англійською props, скорочено від
properties). Слово вже траплялося в лекції «Значення й посилання», розділ «Як це проявиться в React». Тепер видно, як
пропси доходять до функції: для цього запису React викличе `Reading` з одним аргументом, об'єктом усіх пропсів
`{ label: 'Вітер', value: '5 м/с' }`. Запис `({ label, value }: ReadingProps)` одразу розкладає цей об'єкт на дві
змінні. Це деструктуризація об'єкта з лекції «Масиви й об'єкти функційно», розділ «Об'єкти без мутацій».

Компоненти вкладаються один в одного так само, як теги. Компонент міста вживає `Reading` двічі, а сторінка вживає
компонент міста стільки разів, скільки їй треба. Ось увесь файл `WeatherPage.tsx`: на його початку стоїть уже знайомий
`Reading`, після нього компонент міста й сама сторінка:

Файл `spa/src/lab/f1-d01/WeatherPage.tsx`:

```tsx
type ReadingProps = { label: string; value: string }

function Reading({ label, value }: ReadingProps) {
  return <p>{label}: {value}</p>
}

type StationProps = { city: string; wind: number; humidity: number }

function Station({ city, wind, humidity }: StationProps) {
  return (
    <section>
      <h2>{city}</h2>
      <Reading label="Вітер" value={`${wind} м/с`} />
      <Reading label="Вологість" value={`${humidity} %`} />
    </section>
  )
}

export function WeatherPage() {
  return (
    <div>
      <Station city="Львів" wind={5} humidity={62} />
      <Station city="Одеса" wind={9} humidity={71} />
    </div>
  )
}
```

Тепер, щоб виділити назву показника жирним, треба змінити один рядок у `Reading`, і зміна потрапить в усі міста.
`WeatherPage` тут **батько** компонентів `Station`, а вони його **діти**. Круглі дужки після `return` потрібні, коли
розмітка займає кілька рядків. Без них JavaScript сам ставить крапку з комою після `return`, якщо далі в тому самому
рядку нічого немає, і функція повертає `undefined`. Докладно це показує розбір читання, розділ «Defining a component».

Сам файл `WeatherPage.tsx` нічого не показує, бо його компоненти ще ніхто не попросив показати на сторінці. Це зробить
файл тестів, який лежить поруч. Він імпортує `WeatherPage` і друкує розмітку, яку React поставив у документ. Саме для
цього імпорту перед `function WeatherPage` у файлі вище стоїть слово `export` (див. лекцію «Модулі й пакети», розділ
«Модуль: файл, який сам вирішує, що показати назовні»). Як побудовано файл тестів і що означає прапорець у кінці
команди, пояснює наступний розділ, а поки просто скопіюйте файл і запустіть його:

Файл `spa/src/lab/f1-d01/weather-page.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d01/weather-page.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'
import { WeatherPage } from './WeatherPage'

test('сторінка погоди', () => {
  const { container } = render(<WeatherPage />)
  console.log(container.innerHTML)
})
```

```text
<div><section><h2>Львів</h2><p>Вітер: 5 м/с</p><p>Вологість: 62 %</p></section><section><h2>Одеса</h2><p>Вітер: 9 м/с</p><p>Вологість: 71 %</p></section></div>
```

Обидва міста стоять у документі однаковими блоками, як у сторінці з копіями на початку лекції, хоча розмітку блоку ми
написали лише один раз.

## Три різні речі: компонент, елемент і вузол DOM

Новачки часто називають усе це одним словом, і через це потім не можуть зрозуміти головну помилку дня. Подивімося, що
лежить у змінних:

Файл `spa/src/three.test.tsx`, запуск з теки `spa`: `npx vitest run src/three.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Цей коментар просить Vitest створити імітацію браузера, бо без документа компонент показати ніде.
import { render } from '@testing-library/react'
import { test } from 'vitest'

type ReadingProps = { label: string; value: string }

let calls = 0

function Reading({ label, value }: ReadingProps) {
  calls = calls + 1
  return <p>{label}: {value}</p>
}

test('три різні речі', () => {
  const element = <Reading label="Вітер" value="5 м/с" />
  console.log('typeof Reading:', typeof Reading)
  console.log('typeof element:', typeof element)
  console.log('element.type === Reading:', element.type === Reading)
  console.log('element.props:', element.props)
  console.log('викликів Reading до render:', calls)

  const { container } = render(element)
  console.log('викликів Reading після render:', calls)
  console.log('вузол:', container.firstChild?.nodeName, '|', container.innerHTML)
})
```

Компонент і тест лежать в одному файлі, ім'я якого закінчується на `.test.tsx`, наприклад `src/three.test.tsx`. Такі
файли ви вже бачили в лекції «Значення й посилання», розділ «Як це проявиться в React», а функції `test` і `render`
пояснено в лекції «Функції та замикання», у тому самому розділі. Запускає цей файл команда
`npx vitest run src/three.test.tsx --disable-console-intercept`. Прапорець у кінці просить Vitest одразу друкувати
кожен `console.log`, як звичайний `node`. Без прапорця друк теж видно, але Vitest ставить над кожним шматком друку
службовий заголовок `stdout | src/three.test.tsx > <назва тесту>`, і читати вивід важче. Решта прикладів із React у
цій лекції запускаються так само.
Кожен файл тестів показано повністю, разом із рядками імпорту на початку. Короткі блоки без `test` вставляйте в тіло
тесту. Під прикладами ми показуємо лише
те, що надрукував сам код, без службових рядків Vitest. Ось вивід цього тесту:

```text
typeof Reading: function
typeof element: object
element.type === Reading: true
element.props: { label: 'Вітер', value: '5 м/с' }
викликів Reading до render: 0
викликів Reading після render: 1
вузол: P | <p>Вітер: 5 м/с</p>
```

Запис із тегом не викликав функцію. Він лише створив простий об'єкт, у полі `type` якого лежить сама функція
`Reading`, а в полі `props` лежать пропси. Такий об'єкт називають **елементом**. Функцію викликав React, коли `render`
із бібліотеки Testing Library попросив його показати елемент у документі. Лише після цього з'явився вузол DOM.

| Що це | Приклад | Хто створює | Навіщо існує |
|-------|---------|-------------|--------------|
| компонент | функція `Reading` | ви, у коді, один раз | описує, що показати для даних пропсів |
| елемент | об'єкт із `type` і `props` | запис `<Reading … />`, щоразу, коли він виконується | каже React, який компонент потрібен і з якими даними |
| вузол DOM | тег `<p>` у документі | React через DOM браузера | те, що бачить користувач |

Звідси випливає правило: компонент уживають як тег і не викликають як функцію. Порівняємо обидва записи:

Частина файла `spa/src/three.test.tsx`, окремо не запускається:

```tsx
const asTag = <Reading label="Вітер" value="5 м/с" />
const asCall = Reading({ label: 'Вітер', value: '5 м/с' })
console.log('як тег, type:', asTag.type.name)
console.log('як виклик, type:', asCall.type)
```

```text
як тег, type: Reading
як виклик, type: p
```

Після звичайного виклику React отримує лише тег `<p>` і не знає, що тут був компонент `Reading`. Функцію викликали ви,
а не React, тому React не може сам вирішувати, коли її викликати. Він також не може дати цьому компонентові власний
стан, тобто дані, які компонент пам'ятає між викликами: стан React прив'язує до компонента, про який знає, а тут він
його не бачив. Як це влаштовано, пояснює розділ «Стан: пам'ять компонента» нижче. Цю причину описує сторінка [React
calls Components and Hooks](https://react.dev/reference/rules/react-calls-components-and-hooks), розділ «Never call
component functions directly».

## Рендер: хто кого викликає

**Рендером** React називає виклик функції компонента, щоб дізнатися, що показати. Не плутайте це слово з рендерингом у
браузері, про який ішлося в лекції «Як браузер малює»: там браузер перетворює сторінку на пікселі. Додамо в кожен
компонент прикладу про погоду по одному `console.log` і виконаємо `render(<WeatherPage />)`. Компоненти в цьому файлі
ті самі, що у файлі `WeatherPage.tsx`, тільки з друком, тому файл тестів оголошує їх сам і нічого не імпортує з
`WeatherPage.tsx`:

Файл `spa/src/lab/f1-d01/render-order.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d01/render-order.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

type ReadingProps = { label: string; value: string }
type StationProps = { city: string; wind: number; humidity: number }

function Reading({ label, value }: ReadingProps) {
  console.log('    Reading', label) // пробіли на початку рядка показують глибину вкладення
  return <p>{label}: {value}</p>
}

function Station({ city, wind, humidity }: StationProps) {
  console.log('  Station', city)
  return (
    <section>
      <h2>{city}</h2>
      <Reading label="Вітер" value={`${wind} м/с`} />
      <Reading label="Вологість" value={`${humidity} %`} />
    </section>
  )
}

function WeatherPage() {
  console.log('WeatherPage')
  return (
    <div>
      <Station city="Львів" wind={5} humidity={62} />
      <Station city="Одеса" wind={9} humidity={71} />
    </div>
  )
}

test('порядок викликів', () => {
  const element = <WeatherPage /> // цей запис лише створює об'єкт і не викликає жодної функції
  console.log('елемент створено')
  const { container } = render(element) // лише тут React починає викликати компоненти
  console.log(container.innerHTML) // розмітка, яку React поставив у документ
})
```

```text
елемент створено
WeatherPage
  Station Львів
    Reading Вітер
    Reading Вологість
  Station Одеса
    Reading Вітер
    Reading Вологість
<div><section><h2>Львів</h2><p>Вітер: 5 м/с</p><p>Вологість: 62 %</p></section><section><h2>Одеса</h2><p>Вітер: 9 м/с</p><p>Вологість: 71 %</p></section></div>
```

Рядок `елемент створено` стоїть першим, бо запис `<WeatherPage />` ще не викликає функцію. Останній рядок виводу
надрукував останній `console.log` тесту: це розмітка, яку React поставив у документ. Рядки між ними надрукували самі
компоненти, коли React їх викликав. Покроково це відбувається так:

1. React викликає `WeatherPage`. Функція повертає `<div>` із двома елементами `Station`. Це перший виклик.
2. React бере перший з цих елементів і викликає `Station` для Львова. Функція отримала `wind: 5` і повертає
   `<section>` із двома елементами `Reading`. Це другий виклик.
3. React викликає `Reading` для вітру, потім для вологості. Кожен повертає лише тег `<p>`, тобто глибше йти нікуди. Уже
   чотири виклики.
4. Зі Львовом закінчено, і React повертається до другого елемента, який повернула `WeatherPage`: викликає `Station` для
   Одеси. П'ять викликів.
5. React викликає `Reading` ще двічі. Разом сім викликів.
6. Лише тепер, коли викликано всі компоненти, React вносить результат у DOM. Цей крок React називає комітом, і докладно
   його пояснює день 8 цієї фази, «Рендер, коміт і знімок стану».

З цих кроків видно три речі.

**Перша: порядок задано вкладеністю.** Гілкою тут називають компонент разом з усім, що лежить під ним, наприклад
`Station` для Львова з двома `Reading`. React доходить до найглибшого компонента в першій гілці, потім переходить до
наступної. Батько завжди викликається раніше за своїх дітей, бо діти стають відомі лише з того, що батько повернув.

**Друга: виклики незалежні.** Для кожного тега React робить окремий виклик з іншими пропсами. Сім викликів складаються
з однієї сторінки, двох міст і чотирьох показників.

**Третя: дані йдуть згори вниз.** `Reading` не бачить ні `wind`, ні `Station`, ні `WeatherPage`. Він знає лише те, що
батько передав йому в пропсах. Якщо дитині щось потрібно від батька, батько передає це пропсом.

Одне застереження про перегляд у браузері. Шаблон проєкту у файлі `src/main.tsx` загортає застосунок у `<StrictMode>`
(див. лекцію «Проєкт: Vite, лінт, TypeScript», розділ «Чому браузер не може просто відкрити ваш код»). Цей вбудований
компонент React у режимі розробки вмикає додаткові перевірки. Одну з них, подвійний запуск ефекту, показала лекція
«Мережа», розділ «Як це проявиться в React». Друга перевірка стосується нас зараз: `<StrictMode>` навмисно викликає
кожен компонент двічі, щоб виявити певні помилки. Тому під час `npm run dev` ви побачите кожен `console.log` двічі.
Спершу ми перевірили це під jsdom таким тестом. Компонент `Reading` у ньому той самий, що в прикладі про порядок
викликів вище, тобто він друкує свою мітку через `console.log`:

Файл `spa/src/lab/f1-d01/strict-mode.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d01/strict-mode.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { StrictMode } from 'react'
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Reading({ label, value }: { label: string; value: string }) {
  console.log('    Reading', label)
  return <p>{label}: {value}</p>
}

test('один render усередині StrictMode', () => {
  render(<StrictMode><Reading label="Вітер" value="5 м/с" /></StrictMode>)
})
```

```text
    Reading Вітер
    Reading Вітер
```

Тест зробив один `render` і показав один тег `<Reading>`, а рядок надруковано двічі. Отже, `<StrictMode>` викликав
функцію `Reading` двічі.

Потім ми перевірили те саме в Chrome. Сервер розробки Vite віддавав сторінку з порожнім `<div id="root">` і таким
головним файлом, побудованим так само, як `src/main.tsx` шаблону:

Файл `spa/src/strict.tsx`:

```tsx
// файл src/strict.tsx
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'

function Reading({ label, value }: { label: string; value: string }) {
  console.log('    Reading', label)
  return <p>{label}: {value}</p>
}

createRoot(document.getElementById('root')!).render(
  <StrictMode><Reading label="Вітер" value="5 м/с" /></StrictMode>,
)
```

Головний файл шаблону, `src/main.tsx`, завантажує сторінка `index.html` у теці `spa`. Щоб не міняти цю сторінку,
покладіть поруч із нею ще одну, `strict.html`. Вона має той самий порожній `<div id="root">`, а її рядок `<script>`
завантажує не `src/main.tsx`, а `src/strict.tsx`:

Файл `spa/strict.html`, запуск з теки `spa`: `npm run dev`, потім відкрийте в браузері `http://localhost:5173/strict.html`:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <title>StrictMode</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/strict.tsx"></script>
  </body>
</html>
```

Сервер розробки віддає кожну сторінку `.html` з теки `spa` за її ім'ям, тому адреса закінчується на `/strict.html`.
Якщо порт 5173 уже зайнятий, Vite візьме інший і надрукує адресу в рядку `Local:`, і тоді відкривайте ту адресу. На
сторінці з'явиться абзац «Вітер: 5 м/с». Натисніть F12, щоб відкрити інструменти розробника (див. лекцію «Інструменти
браузера»), і перейдіть на вкладку Console. Сервер зупиняє клавіша Ctrl+C у терміналі, де його запущено.

У консолі Chrome з'явилися ті самі два рядки:

```text
    Reading Вітер
    Reading Вітер
```

Крім них, там були лише службові повідомлення: Vite написав, що підключився до сервера розробки, а React порадив
поставити React DevTools, розширення браузера для перегляду компонентів.

Для вашого коду це означає таке: подвоєний рядок у консолі під час розробки ще не є помилкою. Ви можете побачити це
самі, якщо додасте `console.log` у компонент і відкриєте консоль. Докладно про `<StrictMode>` розповідає день 5 цієї
фази.

## Велика літера вирішує, що це

Напишемо той самий тег з малої літери:

Частина файла `spa/src/three.test.tsx`, окремо не запускається:

```tsx
const bad = <reading label="Вітер" value="5 м/с" />
const good = <Reading label="Вітер" value="5 м/с" />
console.log('type з малої:', typeof bad.type, bad.type)
console.log('type з великої:', typeof good.type, good.type.name)
console.log(render(bad).container.innerHTML)
```

```text
type з малої: string reading
type з великої: function Reading
<reading label="Вітер" value="5 м/с"></reading>
```

Браузер не розуміє JSX, тому перед запуском його перетворює на звичайний JavaScript окрема програма, компілятор JSX. У
вашому проєкті це робить Vite (див. лекцію «Проєкт: Vite, лінт, TypeScript», розділ «Чому браузер не може просто
відкрити ваш код»), а у Vitest те саме робить Vitest. Компілятор JSX дивиться на першу літеру назви тега. Запис із
малої літери він вважає тегом HTML і кладе в `type` рядок `'reading'`. Запис із великої літери він вважає змінною з
таким іменем і кладе в `type` те, що в ній лежить. Тому `<section>` у прикладі вище працює як тег, а `<Station>`
працює як компонент. Велика літера тут не питання стилю.

Запис із малої літери не зупиняє програму: React створює в документі невідомий браузеру елемент `<reading>`, а ваш
текст на екрані не з'являється. Попередити про це можуть двоє:

- **React** у режимі розробки пише в консоль:
  `The tag <reading> is unrecognized in this browser. If you meant to render a React component, start its name with an uppercase letter.`
  Цей рядок надрукував під jsdom той самий код вище, а ми винесли його сюди з виводу. У Chrome ми показали той самий
  елемент рядком `createRoot(document.getElementById('root')!).render(<reading label="Вітер" value="5 м/с" />)` на
  сервері розробки Vite. У консолі з'явився цей самий текст, і React надрукував його як помилку, через
  `console.error`. На сторінці стоїть тег `<reading>` без жодного тексту.
- **TypeScript** не пропускає такий запис ще до запуску. Команда `npx tsc --noEmit -p tsconfig.app.json` для цього коду
  друкує:
  `error TS2339: Property 'reading' does not exist on type 'JSX.IntrinsicElements'.`

## Що винести з частини 1

- Компонент є функцією з назвою з великої літери, яка отримує пропси одним об'єктом і повертає опис того, що показати.
- Запис `<Reading … />` не викликає функцію, а створює елемент: об'єкт із полями `type` і `props`. Функцію викликає
  React.
- Компонент уживають як тег і не викликають як функцію, інакше React не знає про нього і не може дати йому стан.
- Рендер іде згори вниз: батько викликається раніше за дітей, а дані йдуть від батька до дитини через пропси.
- `StrictMode` під час розробки викликає кожен компонент двічі, тому подвоєний рядок у консолі ще не є помилкою.
- Тег із малої літери компілятор JSX вважає тегом HTML, тому `<reading>` не викличе компонент.

## Зупинка після частини 1: перевірте себе

**1. Що лежить у змінній після `const el = <Reading label="Вітер" value="5 м/с" />` і чи викликано функцію
`Reading`?**

<details><summary>Відповідь</summary>

Об'єкт-елемент, у полі `type` якого лежить функція `Reading`, а в полі `props` пропси. Функцію ще ніхто не викликав:
її викличе React, коли елемент треба буде показати.

</details>

**2. Сторінка має два міста, і в кожному два показники. Скільки викликів компонентів зробить React і хто з них
перший?**

<details><summary>Відповідь</summary>

Сім: одна сторінка, два міста й чотири показники. Першою викликається сторінка, бо діти стають відомі лише з того, що
повернув батько.

</details>

**3. Чому `<reading label="Вітер" />` не показує тексту на сторінці?**

<details><summary>Відповідь</summary>

З малої літери компілятор JSX вважає запис тегом HTML і кладе в `type` рядок `'reading'`. React створює невідомий
браузеру елемент і пише попередження в консоль, а функцію компонента не викликає.

</details>

## Частина 2 з 4. Файли, стан і місце в дереві

Перша частина показала, що таке компонент і як React його викликає. Ця частина розкладає компоненти по файлах і
показує, що кажуть різні інструменти, коли вид імпорту переплутано. Потім з'являється стан, і ви дізнаєтеся, за якою
ознакою React вирішує, оновити компонент чи створити його заново.

## Файли: компонент у своєму модулі

Коли компонентів стає багато, їх розкладають по файлах. Механізм ви вже знаєте з лекції «Модулі й пакети», розділ
«Модуль: файл, який сам вирішує, що показати назовні»: файл показує назовні лише те, що експортує, а інший файл бере
це через `import`. React нічого до цього не додає. Це звичайні модулі JavaScript, у яких лежать функції. Там само, у
підрозділі «Типовий експорт», пояснено обидва види експорту. Нижче знадобиться одна їхня різниця. Іменований експорт
(`export function Note`) імпортують у фігурних дужках і під тим самим ім'ям: `import { Note } from './parts'`.
Типовий експорт (`export default function Title`) у файлі може бути лише один, його імпортують без дужок, а ім'я
вибирає той, хто імпортує: `import Title from './parts'`.

Сторінка React «Importing and Exporting Components» каже, що зазвичай роблять так: типовий експорт, коли файл віддає
один компонент, а іменовані, коли компонентів чи значень кілька. Компонент без `export` лишається приватною справою
файла, і це корисно, коли дрібний компонент потрібен лише сусідові. Типовий експорт теж варто називати: функція в
записі `export default () => {}` має ім'я `default`, і таке ім'я нічого не скаже вам у повідомленні про помилку.
Застосунок починається з **кореневого компонента**. У шаблоні Vite це `App` у файлі `src/App.tsx`, а файл
`src/main.tsx` просить React показати його на сторінці (див. лекцію «Проєкт: Vite, лінт, TypeScript», розділ «Чому
браузер не може просто відкрити ваш код»).

Найцікавіше в цій темі те, як поводяться інструменти, коли ви переплутали вид імпорту. Візьмемо файл із двома
експортами і файл з одним іменованим:

Файли `spa/src/mix/parts.tsx` і `spa/src/mix/only.tsx` (блок ділиться на файли за рядками `// файл …`):

```tsx
// файл parts.tsx
export default function Title({ text }: { text: string }) {
  return <h2>{text}</h2>
}
export function Note({ text }: { text: string }) {
  return <p>{text}</p>
}

// файл only.tsx
export function Sensor() {
  return <p>датчик</p>
}
```

Покладемо обидва файли в теку `src/mix` і допишемо поруч файл `imports.test.tsx` із трьома помилками імпорту. Кожна
помилка стоїть в окремому рядку `import`:

Файл `spa/src/mix/imports.test.tsx`, запуск з теки `spa`: `npx vitest run src/mix/imports.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'
import { Title } from './parts' // помилка: Title експортовано типово, а тут дужки
import Sensor from './only' // помилка: у only.tsx немає типового експорту, а тут немає дужок
import Note from './parts' // помилка: без дужок сюди потрапить типовий експорт, а не Note

test('іменований імпорт типового експорту', () => {
  console.log('Title:', Title)
  console.log((() => Title).toString()) // показує код, який Vitest виконує замість слова Title
  render(<Title text="Сьогодні дощ" />)
})

test('типовий імпорт із файла без типового експорту', () => {
  console.log('Sensor:', Sensor)
  render(<Sensor />)
})

test('типовий імпорт замість іменованого', () => {
  const { container } = render(<Note text="Сьогодні дощ" />)
  console.log(container.innerHTML)
})
```

Спершу запустимо цей файл у Vitest. Два тести падають, а третій проходить:

```text
Title: undefined
() => __vite_ssr_import_2__.Title
Sensor: undefined
<h2>Сьогодні дощ</h2>
FAIL  src/mix/imports.test.tsx > іменований імпорт типового експорту
FAIL  src/mix/imports.test.tsx > типовий імпорт із файла без типового експорту
Error: Element type is invalid: expected a string (for built-in components) or a class/function (for composite components) but got: undefined. You likely forgot to export your component from the file it's defined in, or you might have mixed up default and named imports.
```

Рядки `Title: undefined` і `Sensor: undefined` надрукували два перші тести: у цих змінних нічого немає. Тому `render`
отримав `undefined` замість компонента, і React кинув помилку `Element type is invalid`. Vitest показує її один раз на
обидва тести, бо текст однаковий. Рядок `<h2>Сьогодні дощ</h2>` надрукував третій тест, який пройшов, хоча показав не той
тег.

Тепер перевіримо ті самі файли командою `npx tsc --noEmit -p tsconfig.app.json`. Команда `tsc` лише перевіряє типи й
нічого не запускає. Довгий шлях до теки проєкту в її виводі ми замінили трьома крапками:

```text
src/mix/imports.test.tsx(4,10): error TS2614: Module '"./parts"' has no exported member 'Title'. Did you mean to use 'import Title from "./parts"' instead?
src/mix/imports.test.tsx(5,8): error TS2613: Module '"…/src/mix/only"' has no default export. Did you mean to use 'import { Sensor } from "…/src/mix/only"' instead?
```

`tsc` знайшов дві перші помилки, а про третю не сказав нічого, бо пропси `Title` і `Note` однакові. Третю помилку він
побачить лише тоді, коли пропси не збігаються. Перевіримо це таким файлом `mismatch.tsx`:

Файл `spa/src/mix/mismatch.tsx`, запуск з теки `spa`: `npx tsc --noEmit -p tsconfig.app.json`:

```tsx
import Note from './parts'

export const wrong = <Note tone="дощ" />
```

```text
src/mix/mismatch.tsx(3,28): error TS2322: Type '{ tone: string; }' is not assignable to type 'IntrinsicAttributes & { text: string; }'.
  Property 'tone' does not exist on type 'IntrinsicAttributes & { text: string; }'.
```

Останній інструмент — Node. Він не розуміє JSX, тому ті самі три помилки ми записали у файлах `.mjs`, де функції просто
повертають текст:

Файли `drills/f1-d01/mixed-imports/parts.mjs`, `drills/f1-d01/mixed-imports/only.mjs`, `drills/f1-d01/mixed-imports/case1.mjs`, `drills/f1-d01/mixed-imports/case2.mjs` і `drills/f1-d01/mixed-imports/case3.mjs` (блок ділиться на файли за рядками `// файл …`), запуск `node drills/f1-d01/mixed-imports/case1.mjs`, `node drills/f1-d01/mixed-imports/case2.mjs` і `node drills/f1-d01/mixed-imports/case3.mjs`:

```js
// файл parts.mjs
export default function Title() {
  return 'це функція Title'
}
export function Note() {
  return 'це функція Note'
}

// файл only.mjs
export function Sensor() {
  return 'це функція Sensor'
}

// файл case1.mjs
import { Title } from './parts.mjs'
console.log(Title())

// файл case2.mjs
import Sensor from './only.mjs'
console.log(Sensor())

// файл case3.mjs
import Note from './parts.mjs'
console.log(Note())
```

Команди `node case1.mjs`, `node case2.mjs` і `node case3.mjs` друкують таке. У виводі двох перших Node показує ще шлях до
файла й стек викликів, а ми залишили рядок із текстом помилки:

```text
SyntaxError: The requested module './parts.mjs' does not provide an export named 'Title'
SyntaxError: The requested module './only.mjs' does not provide an export named 'default'
це функція Title
```

У двох перших випадках модуль не запустився зовсім, тому жоден `console.log` не спрацював. Третій випадок запустився і
без жодної помилки викликав не ту функцію. Зведемо всі результати в одну таблицю:

| Запис | `tsc` | Node | Vitest |
|-------|-------|------|--------|
| `import { Title } from './parts'` | `TS2614: … has no exported member 'Title'` | `SyntaxError: … does not provide an export named …`, модуль не запускається | `Title` дорівнює `undefined`, а React пише `Element type is invalid … but got: undefined` |
| `import Sensor from './only'` | `TS2613: … has no default export` | `SyntaxError: … does not provide an export named 'default'` | так само `undefined` і те саме повідомлення React |
| `import Note from './parts'` | `TS2322` на пропсах, якщо вони не збігаються | помилки немає | помилки немає, а `<Note text="Сьогодні дощ" />` показує `<h2>Сьогодні дощ</h2>` замість абзацу |

Тут є дві важливі думки.

**Запис `import Note from './parts'` небезпечний.** Ім'я при типовому імпорті довільне, тому змінна `Note` насправді
містить типовий експорт, тобто `Title`. Жоден запуск не впаде. Якщо пропси випадково збіглися, як у цьому файлі, то
`tsc` теж мовчить, і знайти помилку допоможе лише приклад, який шукає на сторінці правильний тег.

**Одна помилка виглядає по-різному.** Node зупиняє модуль ще до запуску, бо рушій зв'язує кожен `import` з `export` на
окремому етапі завантаження, коли жоден рядок коду ще не виконано (див. лекцію «Модулі й пакети», розділ «Як
завантажується програма з модулів», етап «Зв'язування»). Браузер завантажує модулі за тією самою специфікацією. Сервер
розробки Vite віддає браузерові кожен ваш файл окремим модулем (див. лекцію «Проєкт: Vite, лінт, TypeScript», розділ
«Робота перша: сервер розробки віддає файли на вимогу»). У кожному файлі він вирізає типи й перетворює JSX, а рядки
`import` лишає, тільки дописує до них повні шляхи. Тому під час `npm run dev` імпорт із експортом зв'язує сам браузер,
і помилку знаходить теж він. Перевіримо це в Chrome. Поруч із `parts.tsx` ми поклали такий файл, а сторінка
завантажувала його так само, як шаблон завантажує `src/main.tsx`:

Файл `spa/src/mix/main.tsx`:

```tsx
// файл src/mix/main.tsx
import { createRoot } from 'react-dom/client'
import { Title } from './parts' // помилка: Title експортовано типово, а тут дужки
console.log('main.tsx виконується')
createRoot(document.getElementById('root')!).render(<Title text="Сьогодні дощ" />)
```

Сторінка для нього влаштована так само, як `strict.html` вище, тільки її рядок `<script>` завантажує
`src/mix/main.tsx`:

Файл `spa/mix.html`, запуск з теки `spa`: `npm run dev`, потім відкрийте в браузері `http://localhost:5173/mix.html`:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <title>Змішані імпорти</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/mix/main.tsx"></script>
  </body>
</html>
```

Консоль Chrome, яку відкриває клавіша F12 на вкладці Console, показала одну помилку, крім службових повідомлень Vite:

```text
Uncaught SyntaxError: The requested module '/src/mix/parts.tsx' does not provide an export named 'Title'
```

Слово `Uncaught`, тобто «не перехоплено», Chrome дописує до помилки, яку не перехопив жоден `try`. Рядка
`main.tsx виконується` у консолі немає, і сторінка лишилася порожньою: як і в Node, модуль не почав виконуватися.
Текст помилки в Chrome, крім слова `Uncaught` і шляху до файла, збігається з текстом Node, бо обидва виконують
JavaScript тим самим рушієм, який називається V8. Інші браузери мають власні рушії, тому текст у них може бути іншим.
Їх ми не перевіряли.

Vitest поводиться інакше, бо запускає код не браузером, а в Node через власний **завантажувач**. Так називають частину
Vitest, яка читає ваш файл, перетворює TSX на JavaScript і сама виконує результат. Перетворюючи файл, завантажувач
замінює кожен імпорт читанням поля з **об'єкта модуля**, тобто об'єкта, у полях якого лежать усі експорти файла. Такий
об'єкт ви бачили в лекції «Модулі й пакети», підрозділ «Типовий експорт»: його дає запис `import * as everything`. Це
видно у виводі Vitest вище. Рядок `console.log((() => Title).toString())` надрукував текст функції після перетворення,
і замість `Title` там стоїть `__vite_ssr_import_2__.Title`. Читання відсутнього поля об'єкта не кидає помилки, а дає
`undefined`. Отже, `undefined` тут дає саме завантажувач Vitest, а сам JavaScript цю помилку не пропускає. Тому в
тестах повідомлення приходить від React, і в ньому є підказка про змішані імпорти. Коли бачите `got: undefined`,
насамперед перевірте рядок `import`.

Є ще один вид імпорту, потрібний для типів. Коли тип пропсів лежить в іншому файлі, його імпортують зі словом `type`:

Уривок, окремо не запускається:

```tsx
import { Reading } from './Reading'
import type { ReadingProps } from './Reading'
```

Причина в тому, як Vite перетворює файли. Лекція «Проєкт: Vite, лінт, TypeScript», розділ «Перетворення лише вирізає
типи й нічого не перевіряє», пояснила, що Vite перетворює кожен файл окремо й не читає файлів, від яких той залежить.
Тому, побачивши `import { ReadingProps } from './Reading'`, Vite не знає, тип це чи функція. Функцію треба залишити, а
тип треба викинути, бо після вирізання типів у `Reading.tsx` експорту з такою назвою не лишиться. Слово `type` знімає
це питання: рядок із ним Vite викидає цілком.

Що Vite робить із рядком без слова `type`, вирішує налаштування `"verbatimModuleSyntax": true` у файлі
`tsconfig.app.json` шаблону. Англійське verbatim означає «дослівно». З цим налаштуванням Vite лишає такі рядки
дослівно, а `tsc` вимагає слова `type` для кожного імпорту типу, щоб дослівний рядок не зламав сторінку. Документація
Vite називає `verbatimModuleSyntax` серед налаштувань `tsconfig`, які змінюють результат перетворення. Перевіримо це на
двох файлах у теці `src/types`. Перший файл експортує компонент `Reading` і тип його пропсів:

Файл `spa/src/types/Reading.tsx`:

```tsx
export type ReadingProps = { label: string; value: string }

export function Reading({ label, value }: ReadingProps) {
  return <p>{label}: {value}</p>
}
```

Другий файл імпортує з першого і компонент, і тип, але без слова `type`. Ось що `tsc` друкує для нього:

Файл `spa/src/types/Wind.tsx`, запуск з теки `spa`: `npx tsc --noEmit -p tsconfig.app.json`:

```tsx
// файл src/types/Wind.tsx
import { Reading, ReadingProps } from './Reading'

const wind: ReadingProps = { label: 'Вітер', value: '5 м/с' }

export function Wind() {
  return <Reading {...wind} />
}
```

```text
src/types/Wind.tsx(2,19): error TS1484: 'ReadingProps' is a type and must be imported using a type-only import when 'verbatimModuleSyntax' is enabled.
```

Числа `(2,19)` означають рядок 2 і символ 19: перший рядок файла займає коментар із назвою файла, а на другому з
дев'ятнадцятого символу починається слово `ReadingProps`.

Запис `{...wind}` у тезі передає всі поля об'єкта `wind` як окремі пропси. Три крапки тут працюють так само, як у
записі об'єкта (див. лекцію «Значення й посилання», розділ «Що роблять три крапки»).

Що буде, якщо не запустити `tsc`, ми перевірили в Chrome на сервері розробки. Головний файл сторінки показує `<Wind />`
так само, як файл `src/strict.tsx` вище показував `Reading`:

Файл `spa/src/types/main.tsx`:

```tsx
// файл src/types/main.tsx
import { createRoot } from 'react-dom/client'
import { Wind } from './Wind'

console.log('main.tsx виконується')
createRoot(document.getElementById('root')!).render(<Wind />)
```

Сторінка для нього влаштована так само, як `strict.html` і `mix.html`, тільки її рядок `<script>` завантажує
`src/types/main.tsx`:

Файл `spa/wind.html`, запуск з теки `spa`: `npm run dev`, потім відкрийте в браузері `http://localhost:5173/wind.html`:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <title>Імпорт типу</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/types/main.tsx"></script>
  </body>
</html>
```

Vite залишив у `Wind.tsx` рядок `import { Reading, ReadingProps } from "/src/types/Reading.tsx"` без змін, тільки
дописав повний шлях. Браузер не знайшов експорту `ReadingProps` і не запустив модуль. Консоль Chrome, крім службових
повідомлень Vite, показала одну помилку, а рядка `main.tsx виконується` в ній немає:

```text
Uncaught SyntaxError: The requested module '/src/types/Reading.tsx' does not provide an export named 'ReadingProps'
```

Це та сама помилка, що й у прикладі з `Title` вище.

## Стан: пам'ять компонента

Щоб зрозуміти головну помилку дня, потрібне ще одне поняття, **стан**. Ви вже зустрічали його у фазі 0: `useState`,
хуки й обробник `onClick` пояснює лекція «Значення й посилання», розділ «Як це проявиться в React», а лекція «Функції
та замикання» в однойменному розділі показує, що кожен рендер отримує власну змінну стану. Докладно стан вивчає день 7
цієї фази. Ось термостат, який пам'ятає температуру:

Уривок, окремо не запускається:

```tsx
function Thermostat() {
  const [degrees, setDegrees] = useState(20)
  return <button onClick={() => setDegrees(degrees + 1)}>Температура: {degrees}</button>
}
```

Кожен виклик функції отримує нові змінні (див. лекцію «Функції та замикання», розділ «Механізм: створення, виклик,
пошук, завершення»). Тому значення звичайної змінної всередині `Thermostat` наступний виклик уже не побачить. Значення,
яке має дожити до наступного виклику, зберігає сам React. Для цієї лекції важливі дві деталі:

- Початкове значення `20` у `useState(20)` React враховує лише під час першого показу компонента. Під час наступних
  викликів він бере з власного сховища те, що там уже лежить.
- `setDegrees(21)` записує нове значення і просить React викликати компонент ще раз. Цей повторний виклик називають
  **перерендером**, або перемальовуванням.

Де саме React зберігає стан? Не у функції. React будує власне дерево компонентів, що зараз на екрані, і прив'язує стан
до місця в цьому дереві. **Місце** означає шлях від кореня: наприклад, «другий дочірній компонент усередині `<div>`,
який повернула `WeatherPage`». Запис про компонент на конкретному місці разом зі станом і вузлами називають
**екземпляром**. На сторінці погоди є два окремі екземпляри `Station`, хоча функція одна: вони стоять на різних місцях.

## Як React вирішує: оновити чи створити заново

Після кожного рендеру React порівнює нове дерево елементів зі старим, місце за місцем. На кожному місці він дивиться
на поле `type` і порівнює старе значення з новим через `===`. Результатів два:

| Порівняння `type` | Що робить React | Що зі станом і вузлами |
|-------------------|-----------------|------------------------|
| рівні | оновлює наявний екземпляр новими пропсами | стан і вузли зберігаються |
| різні | **знімає** старий екземпляр і **монтує** новий | старий стан зникає, старі вузли видаляються, новий стан починається з початкового значення |

Слово **монтувати** означає вперше створити екземпляр і поставити його вузли в документ, а слово **знімати** означає
прибрати їх звідти разом зі станом. Коли знято батька, зникає і все, що під ним.

Для тегів HTML у `type` лежить рядок. Рядки порівнюються за вмістом, тому `'div'` завжди дорівнює `'div'`. Для
компонентів у `type` лежить функція. Функції порівнюються за посиланням, як об'єкти в лекції «Значення й посилання»,
розділ «Що порівнює `===`»: важливо, чи це той самий об'єкт, а не чи однаковий у них текст. Подивімося на функції,
створені в різних викликах:

Файл `drills/f1-d01/function-identity.js`, запуск `node drills/f1-d01/function-identity.js`:

```js
function makeInner() {
  function inner() {
    return 42
  }
  return inner
}

const first = makeInner()
const second = makeInner()
console.log(first === second)
console.log(first.toString() === second.toString())
console.log(first() === second())
```

```text
false
true
true
```

Код однаковий, результат однаковий, а функції різні. Кожен виклик `makeInner` виконує оголошення `function inner` і
створює новий об'єкт функції, як пояснювала лекція «Функції та замикання», розділ «Механізм: створення, виклик, пошук,
завершення».

## Що винести з частини 2

- Іменований експорт імпортують у фігурних дужках під тим самим ім'ям, а типовий імпортують без дужок під будь-яким
  ім'ям.
- Переплутаний імпорт Node і браузер зупиняють ще до запуску, `tsc` показує помилку типів, а Vitest дає `undefined`, і
  React пише `Element type is invalid`.
- `import Note from './parts'` бере типовий експорт під чужим ім'ям і не падає ніде, якщо пропси збіглися.
- Тип з іншого файла імпортують словом `type`, бо Vite перетворює файли окремо й лишає рядки імпорту дослівно.
- Стан React зберігає не у функції, а на місці компонента в дереві.
- На кожному місці React порівнює `type` через `===`: той самий тип оновлює екземпляр, інший тип знімає старий
  екземпляр разом зі станом і монтує новий.

## Зупинка після частини 2: перевірте себе

**1. Файл `parts.tsx` має `export default function Title` і `export function Note`. Що отримає `import { Title } from
'./parts'`**

<details><summary>Відповідь</summary>

у Node і що у Vitest? Node зупинить модуль з `SyntaxError`, бо іменованого експорту `Title` немає. У Vitest змінна
`Title` дорівнюватиме `undefined`, і React кине `Element type is invalid … got: undefined`.

</details>

**2. Чому без слова `type` рядок `import { Reading, ReadingProps } from './Reading'` ламає сторінку в Chrome?**

<details><summary>Відповідь</summary>

Vite лишає рядок імпорту дослівно, а в перетвореному `Reading.tsx` експорту `ReadingProps` немає, бо типи вирізано.
Браузер не знаходить експорту і не запускає модуль.

</details>

**3. Дві функції створено двома викликами `makeInner()` з однаковим кодом. Що дасть їхнє порівняння через `===` і що
це**

<details><summary>Відповідь</summary>

означає для React? `false`, бо кожен виклик створює новий об'єкт функції. Якщо такі функції опиняються в полі `type`
на тому самому місці, React вважає їх різними компонентами і створює екземпляр заново.

</details>

## Частина 3 з 4. Компонент усередині компонента

Друга частина показала, що React порівнює `type` на кожному місці через `===`, а функції порівнюються за посиланням.
Тепер ці дві думки складаються в головну помилку дня: компонент, оголошений усередині іншого компонента, отримує нову
функцію на кожному рендері батька.

## Компонент усередині компонента

Тепер усе складається докупи. Кімната має світло, а термостат оголошено всередині кімнати:

Частина файла `spa/src/room.test.tsx`, окремо не запускається:

```tsx
function Room() {
  const [lights, setLights] = useState(false)

  function Thermostat() {                       // оголошено всередині Room
    const [degrees, setDegrees] = useState(20)
    console.log('Thermostat:', degrees)
    return <button onClick={() => setDegrees(degrees + 1)}>Температура: {degrees}</button>
  }

  return (
    <div>
      <Thermostat />
      <button onClick={() => setLights(!lights)}>Світло: {lights ? 'так' : 'ні'}</button>
    </div>
  )
}
```

Тест натискає кнопку термостата тричі, а потім кнопку світла. Перед кожним кроком він шукає кнопку в документі заново.
Перший знайдений вузол тест зберігає у змінній `before`, щоб наприкінці порівняти його з новим вузлом. Ось увесь файл
`src/room.test.tsx`. Він починається з чотирьох рядків імпорту. Після них іде порожній рядок, компонент `Room` у тому
вигляді, як він записаний вище, і наприкінці сам тест:

Файл `spa/src/room.test.tsx`, запуск з теки `spa`: `npx vitest run src/room.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

function Room() {
  const [lights, setLights] = useState(false)

  function Thermostat() {                       // оголошено всередині Room
    const [degrees, setDegrees] = useState(20)
    console.log('Thermostat:', degrees)
    return <button onClick={() => setDegrees(degrees + 1)}>Температура: {degrees}</button>
  }

  return (
    <div>
      <Thermostat />
      <button onClick={() => setLights(!lights)}>Світло: {lights ? 'так' : 'ні'}</button>
    </div>
  )
}

test('кімната', () => {
  render(<Room />)
  const before = screen.getByText(/Температура/)
  fireEvent.click(before)
  fireEvent.click(screen.getByText(/Температура/))
  fireEvent.click(screen.getByText(/Температура/))
  console.log('після трьох натискань:', screen.getByText(/Температура/).textContent)

  fireEvent.click(screen.getByText(/Світло/))
  const after = screen.getByText(/Температура/)
  console.log('після світла:', after.textContent)
  console.log('той самий вузол:', before === after, '| старий у документі:', document.contains(before))
})
```

Функція `fireEvent.click` імітує натискання на вузол, а `screen.getByText` знаходить вузол за текстом. Запис
`/Температура/` є регулярним виразом (див. лекцію «Функції та замикання», розділ «Як це проявиться в React»): так
`getByText` знаходить вузол, у тексті якого є слово «Температура», хоч би яке число стояло після нього. Метод
`document.contains` відповідає, чи стоїть вузол зараз у документі. Другий варіант відрізняється лише одним: функцію
`Thermostat` перенесено над `Room`, на рівень файла. Покладемо його в окремий файл, щоб запускати обидва варіанти.
Рядки імпорту й тест у ньому ті самі:

Файл `spa/src/room-outside.test.tsx`, запуск з теки `spa`: `npx vitest run src/room-outside.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

function Thermostat() {                         // оголошено над Room, на рівні файла
  const [degrees, setDegrees] = useState(20)
  console.log('Thermostat:', degrees)
  return <button onClick={() => setDegrees(degrees + 1)}>Температура: {degrees}</button>
}

function Room() {
  const [lights, setLights] = useState(false)

  return (
    <div>
      <Thermostat />
      <button onClick={() => setLights(!lights)}>Світло: {lights ? 'так' : 'ні'}</button>
    </div>
  )
}

test('кімната', () => {
  render(<Room />)
  const before = screen.getByText(/Температура/)
  fireEvent.click(before)
  fireEvent.click(screen.getByText(/Температура/))
  fireEvent.click(screen.getByText(/Температура/))
  console.log('після трьох натискань:', screen.getByText(/Температура/).textContent)

  fireEvent.click(screen.getByText(/Світло/))
  const after = screen.getByText(/Температура/)
  console.log('після світла:', after.textContent)
  console.log('той самий вузол:', before === after, '| старий у документі:', document.contains(before))
})
```

Вивід варіанта, де `Thermostat` оголошено всередині `Room`:

```text
Thermostat: 20
Thermostat: 21
Thermostat: 22
Thermostat: 23
після трьох натискань: Температура: 23
Thermostat: 20
після світла: Температура: 20
той самий вузол: false | старий у документі: false
```

Вивід варіанта, де `Thermostat` оголошено над `Room`:

```text
Thermostat: 20
Thermostat: 21
Thermostat: 22
Thermostat: 23
після трьох натискань: Температура: 23
Thermostat: 23
після світла: Температура: 23
той самий вузол: true | старий у документі: true
```

Пройдемо перший вивід кроками. Функцію `Thermostat`, створену першим викликом `Room`, позначимо `T1`, а створену
другим викликом позначимо `T2`.

1. **Перший показ.** React викликає `Room`. Під час цього виклику виконується оголошення `function Thermostat`, і
   з'являється функція `T1`. `Room` повертає елемент `<Thermostat />`, у полі `type` якого лежить `T1`. Раніше на
   цьому місці нічого не було, тому React монтує новий екземпляр і викликає `T1`. Стан `degrees` починається з 20, і
   з'являється рядок `Thermostat: 20`.
2. **Три натискання на термостат.** Кожне натискання змінює стан термостата, тому React повторно викликає лише його,
   тобто ту саму функцію `T1`, яка вже записана в екземплярі. `Room` не викликається, нова функція не з'являється, і
   `type` на місці термостата лишається `T1`. React оновлює наявний екземпляр, і число росте: 21, 22, 23.
3. **Натискання на світло.** Воно змінює стан `Room`, тому React викликає `Room` ще раз. Цей виклик знову виконує
   оголошення `function Thermostat` і створює нову функцію `T2`. Тепер на місці термостата стоїть елемент із `type`,
   рівним `T2`. React порівнює `T1 === T2` і отримує `false`. Отже, тут уже інший компонент: React знімає старий
   екземпляр разом із числом 23 і кнопкою, а потім монтує новий екземпляр `T2`. Його стан починається з 20, тому
   з'являється рядок `Thermostat: 20`, а в документі стоїть нова кнопка. Звідси й останній рядок виводу: старий вузол
   `before` і новий `after` різні, і старого в документі вже немає.

Зверніть увагу на дві речі. Поки ви натискаєте термостат, `Room` не викликається і нової функції не створює, тому
число росте і здається, що все добре. Помилка проявляється лише тоді, коли перемальовується батько. А ще кнопка світла
не змінювала `degrees`: вона замінила цілий компонент, і значення зникло разом із ним. У другому варіанті `Thermostat`
теж викликано ще раз після натискання на світло, бо батько перемальовує дітей. Але `type` лишився тим самим, тому стан
збережено. Перемалювати й створити заново — різні речі.

Документація React прямо каже про цей випадок: «This is why you should not nest component function definitions». Вона
попереджає, що такий код повільний і веде до помилок. Повільний він тому, що при кожному рендері батька React видаляє
й будує заново всі вузли під цією дитиною.

### Навіщо так пишуть і як це виправити

Компонент оголошують усередині іншого найчастіше заради зручності: так дитина бачить змінні батька без пропсів. Ось
такий випадок із найпомітнішим симптомом. Стан запиту лежить у батька, а поле пошуку оголошено всередині:

Частина файла `spa/src/lab/f1-d01/catalog.test.tsx`, окремо не запускається:

```tsx
function Catalog() {
  const [query, setQuery] = useState('')

  function SearchBox() {                        // хочеться читати query без пропсів
    return <input aria-label="Пошук" value={query} onChange={(e) => setQuery(e.target.value)} />
  }

  return <div><SearchBox /><p>Шукаємо: {query}</p></div>
}
```

Атрибут `aria-label` дає елементові назву, якої не видно на екрані. Її вимовляють програми, що читають сторінку вголос
людям, які не бачать екрана. Тест знаходить поле саме за цією назвою.

Тест набирає `кава` через бібліотеку `user-event`. Вона імітує окремі натискання клавіш так, як їх робить людина:
кожну літеру отримує той елемент, у якого зараз фокус. Що таке фокус, пояснює лекція «DOM і події», розділ «Шлях
події»: поле має фокус, коли саме воно отримує натискання клавіш. Після набору тест друкує вміст поля й назву вузла,
який тримає фокус. Функція `screen.getByLabelText` знаходить елемент за назвою з `aria-label`, а властивість
`document.activeElement` дає елемент, який зараз має фокус. Якщо фокусу не має жоден елемент, вона дає `<body>`. Ось
увесь файл. Він починається майже тими самими чотирма рядками, що й дослід із кімнатою: з пакета Testing Library він
бере лише `render` і `screen`, бо `fireEvent` тут не потрібен. Після них стоїть ще один імпорт, потім компонент
`Catalog` у тому вигляді, як він записаний вище, і тест:

Файл `spa/src/lab/f1-d01/catalog.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d01/catalog.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import { test } from 'vitest'
import userEvent from '@testing-library/user-event'

function Catalog() {
  const [query, setQuery] = useState('')

  function SearchBox() {                        // хочеться читати query без пропсів
    return <input aria-label="Пошук" value={query} onChange={(e) => setQuery(e.target.value)} />
  }

  return <div><SearchBox /><p>Шукаємо: {query}</p></div>
}

test('набір у полі пошуку', async () => {
  render(<Catalog />)
  const user = userEvent.setup()
  await user.type(screen.getByLabelText('Пошук'), 'кава')
  const box = screen.getByLabelText<HTMLInputElement>('Пошук') // поле в документі зараз
  console.log(`у полі: "${box.value}"`)
  console.log('фокус на:', document.activeElement?.tagName)
})
```

```text
у полі: "к"
фокус на: BODY
```

Перша літера змінила стан батька. Батько перемалювався і створив нову функцію `SearchBox`. React зняв старе поле й
поставив на його місце нове. Фокус був у старого поля, а нове поле фокусу не отримало, тому фокус перейшов до `<body>`.
Решта літер уже нікуди не потрапила, бо клавіші отримує лише поле з фокусом.

Це результат під jsdom, де набір імітує бібліотека `user-event`. Тому ми повторили дослід у Chrome. Сторінка на
сервері розробки показувала той самий `Catalog` через `createRoot(...).render(<Catalog />)`, як у файлі
`src/strict.tsx` вище. Програма, яка керувала Chrome, поставила фокус у поле й надіслала браузерові чотири літери по
одній, так само як їх надсилає клавіатура. Після цього вона прочитала `value` поля й `document.activeElement.tagName`.
Результат той самий: у полі лише «к», а фокус на `BODY`. У справжньому застосунку поле довелося б клацати знову після
кожної літери. Ви можете перевірити це самі: вставте такий компонент у сторінку під час `npm run dev` і спробуйте
набрати слово.

Виправлення завжди одне: оголосити компонент на рівні файла, а потрібне від батька передати пропсами. Виправлений
варіант покладемо в окремий файл, щоб обидва варіанти можна було запускати й порівнювати. Рядки імпорту й тест у ньому
ті самі, змінилися лише компоненти:

Файл `spa/src/lab/f1-d01/catalog-fixed.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d01/catalog-fixed.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { render, screen } from '@testing-library/react'
import { test } from 'vitest'
import userEvent from '@testing-library/user-event'

type SearchBoxProps = { query: string; onQueryChange: (text: string) => void }

function SearchBox({ query, onQueryChange }: SearchBoxProps) {
  return <input aria-label="Пошук" value={query} onChange={(e) => onQueryChange(e.target.value)} />
}

function Catalog() {
  const [query, setQuery] = useState('')
  return <div><SearchBox query={query} onQueryChange={setQuery} /><p>Шукаємо: {query}</p></div>
}

test('набір у полі пошуку', async () => {
  render(<Catalog />)
  const user = userEvent.setup()
  await user.type(screen.getByLabelText('Пошук'), 'кава')
  const box = screen.getByLabelText<HTMLInputElement>('Пошук') // поле в документі зараз
  console.log(`у полі: "${box.value}"`)
  console.log('фокус на:', document.activeElement?.tagName)
})
```

Той самий тест для цього варіанта друкує:

```text
у полі: "кава"
фокус на: INPUT
```

### Хто ловить цю помилку

React під час роботи не кидає помилки й нічого не пише в консоль, бо для нього `<Thermostat />` лише об'єкт, а де
створено функцію з поля `type`, він не перевіряє. Тому тест без явної перевірки проходить. Ловить цю помилку лінтер,
який ви налаштували в лекції «Проєкт: Vite, лінт, TypeScript», розділ «ESLint: правила, яких не знає компілятор».
Правило `react-hooks/static-components` входить у пресет `recommended`. Ось вивід команди
`npx eslint src/room.test.tsx` для файла досліду з кімнатою. У цьому файлі стоять чотири рядки імпорту, порожній
рядок, компонент `Room` і тест, а номери рядків рахуються від початку файла:

```text
…/spa/src/room.test.tsx
  17:8  error  Error: Cannot create components during render

Components created during render will reset their state each time they are created. Declare components outside of render.

…/spa/src/room.test.tsx:17:8
  15 |   return (
  16 |     <div>
> 17 |       <Thermostat />
     |        ^^^^^^^^^^ This component is created during render
  18 |       <button onClick={() => setLights(!lights)}>Світло: {lights ? 'так' : 'ні'}</button>
  19 |     </div>
  20 |   )

…/spa/src/room.test.tsx:9:3
   7 |   const [lights, setLights] = useState(false)
   8 |
>  9 |   function Thermostat() {                       // оголошено всередині Room
     |   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
> 10 |     const [degrees, setDegrees] = useState(20)
     | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
> 11 |     console.log('Thermostat:', degrees)
     | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
> 12 |     return <button onClick={() => setDegrees(degrees + 1)}>Температура: {degrees}</button>
     | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
> 13 |   }
     | ^^^^ The component is created during render here
  14 |
  15 |   return (
  16 |     <div>  react-hooks/static-components

✖ 1 problem (1 error, 0 warnings)
```

Зверніть увагу, що лінтер вказує насамперед на місце, де компонент **використано**, а оголошення показує лише другим.

### Що всередині компонента оголошувати можна

Заборона стосується тільки функцій, які ви вживаєте як тег. Звичайні функції всередині компонента цілком нормальні.
Команда `npx eslint` для цього файла не друкує нічого, а тест, який натискає термостат і потім світло, показує, що стан
термостата зберігся. Файл починається тими самими чотирма рядками імпорту, що й дослід із кімнатою:

Файл `spa/src/lab/f1-d01/inner-functions.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d01/inner-functions.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useState } from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

function Thermostat() {
  const [degrees, setDegrees] = useState(20)
  function raise() {                            // обробник: нова функція щоразу, і це нормально
    setDegrees(degrees + 1)
  }
  return <button onClick={raise}>Температура: {degrees}</button>
}

function Room() {
  const [lights, setLights] = useState(false)
  function caption() {                          // допоміжна функція: її викликають, а не малюють як тег
    return lights ? 'так' : 'ні'
  }
  return (
    <div>
      <Thermostat />
      <button onClick={() => setLights(!lights)}>Світло: {caption()}</button>
    </div>
  )
}

test('функції всередині компонента', () => {
  render(<Room />)
  fireEvent.click(screen.getByText(/Температура/))
  fireEvent.click(screen.getByText(/Світло/))
  console.log(screen.getByText(/Температура/).textContent)
  console.log(screen.getByText(/Світло/).textContent)
})
```

```text
Температура: 21
Світло: так
```

Функції `raise` і `caption` теж нові при кожному рендері, але вони ніколи не потрапляють у поле `type`, тому React їх
не порівнює.

## Що винести з частини 3

- Компонент, оголошений усередині батька, стає новою функцією на кожному рендері батька, тому React знімає його разом
  зі станом і вузлами.
- Помилка проявляється лише тоді, коли перемальовується батько. Поки змінюється стан самої дитини, усе виглядає добре.
- Поле пошуку, оголошене всередині батька, втрачає фокус після першої літери, бо React ставить на його місце нове
  поле.
- Виправлення одне: оголосити компонент на рівні файла, а потрібне від батька передати пропсами.
- React цієї помилки не помічає, а ловить її правило лінтера `react-hooks/static-components`.
- Звичайні функції всередині компонента дозволені, бо вони не потрапляють у поле `type`.

## Зупинка після частини 3: перевірте себе

**1. Термостат оголошено всередині `Room`. Ви натиснули термостат тричі, і число стало 23. Що буде після натискання
на**

<details><summary>Відповідь</summary>

світло і чому? Число знову стане 20. Натискання на світло перемальовує `Room`, той створює нову функцію `Thermostat`,
і React, побачивши інший `type`, знімає старий екземпляр зі станом і монтує новий.

</details>

**2. Чому в полі пошуку, оголошеному всередині `Catalog`, лишається лише перша літера?**

<details><summary>Відповідь</summary>

Перша літера змінює стан батька, батько створює нову функцію поля, і React ставить нове поле замість старого. Фокус
був у старого поля, тому решта літер нікуди не потрапляє.

</details>

**3. Функції `raise` і `caption` оголошено всередині компонента. Чому вони не скидають стан?**

<details><summary>Відповідь</summary>

Вони теж нові на кожному рендері, але їх не вживають як тег, тому вони не потрапляють у поле `type`, і React їх не
порівнює.

</details>

## Частина 4 з 4. Рецепт і підсумок

Три перші частини пояснили компонент, його місце в дереві і головну помилку дня. Остання частина складає це в рецепт,
за яким компонент проєктують так само, як функцію: від даних, які він отримує, до прикладів, які перевіряють
результат.

## Рецепт: компонент проєктують як функцію

З днів фази 0 ви знаєте рецепт із книжки How to Design Programs: його кроки розбирає розбір читання дня 4, розділ
«3.1 Designing Functions», а лекція «Проєкт: Vite, лінт, TypeScript», розділ «Vitest: приклади стають перевірками»,
перетворює приклади рецепта на тести Vitest. Компонент — це функція, тому рецепт працює без змін. Покажемо його на
компоненті `Reading`. Таблиця нижче лише зводить кроки рецепта до компонента, а сам код іде після неї.

| Крок рецепта | Що він означає для компонента |
|--------------|-------------------------------|
| опис даних | тип пропсів, тут `ReadingProps` |
| сигнатура | параметр із типом у коді: `({ label, value }: ReadingProps)` |
| призначення | одне речення в коментарі над функцією про те, що компонент показує |
| заглушка | `return null`: компонент, який нічого не показує |
| приклади | файл тестів, написаний до тіла компонента |
| перелік вхідних даних | коментар у тілі, що в компонента є |
| тіло | розмітка замість заглушки |
| перевірка | запуск прикладів |

Файл прикладів нижче користується пакетом `@testing-library/jest-dom`, якого в практиці дня 11 фази 0 ви не ставили:
тоді в `spa/` з'явилися лише Vitest, jsdom і Testing Library. Поставте його з теки `spa` як залежність розробки, бо
він потрібен лише тестам і не потрапляє в застосунок:

```bash
npm i -D @testing-library/jest-dom
```

Файли `spa/src/lab/f1-d01/recipe/Reading.tsx` і `spa/src/lab/f1-d01/recipe/examples.test.tsx` (блок ділиться на файли за рядками `// файл …`), запуск з теки `spa`: `npx vitest run src/lab/f1-d01/recipe/examples.test.tsx --disable-console-intercept`:

```tsx
// файл Reading.tsx
type ReadingProps = { label: string; value: string }

// Показує один показник погоди абзацом «назва: значення».
export function Reading({ label, value }: ReadingProps) {
  // Є: label — назва показника, value — готовий текст значення.
  return null
}

// файл examples.test.tsx
// @vitest-environment jsdom
import '@testing-library/jest-dom/vitest' // додає перевірку toBeInTheDocument
import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, expect, test } from 'vitest'
import { Reading } from './Reading'

afterEach(cleanup) // прибирає компонент із документа після кожного прикладу

test('Reading: показує назву й значення', () => {
  render(<Reading label="Вітер" value="5 м/с" />)
  expect(screen.getByText('Вітер: 5 м/с')).toBeInTheDocument()
})

test('Reading: інші пропси дають інший текст', () => {
  render(<Reading label="Вологість" value="62 %" />)
  expect(screen.getByText('Вологість: 62 %')).toBeInTheDocument()
})
```

Приклад для функції порівнював результат зі значенням через `expect(...).toBe(...)`. Приклад для компонента показує
компонент у документі й шукає те, що побачив би користувач. Об'єкт `screen` з бібліотеки Testing Library шукає по всій
сторінці, `getByText` знаходить вузол із таким текстом, а `toBeInTheDocument` перевіряє, що вузол стоїть у документі.
Матчера `toBeInTheDocument` у самому Vitest немає. Його додає окремий пакет `@testing-library/jest-dom`, і перший
рядок `import` після коментаря підключає саме його.

Рядок `afterEach(cleanup)` потрібен ось чому. Функція `render` додає компонент у документ, і без прибирання перший
приклад лишився б на сторінці, коли почнеться другий. Документація Testing Library пояснює, що сама вона прибирає
сторінку лише тоді, коли Vitest запущено з налаштуванням `globals: true`, яке робить `afterEach` доступною без
імпорту. У нашому проєкті цього налаштування немає, тому прибирання ми просимо явно. Поки в компоненті стоїть
заглушка, обидва приклади падають, і сторінка порожня:

```text
TestingLibraryElementError: Unable to find an element with the text: Вітер: 5 м/с. This could be because the text is broken up by multiple elements. In this case, you can provide a function for your text matcher to make your matcher more flexible.

Ignored nodes: comments, script, style
<body>
  <div />
</body>
```

Під текстом помилки Testing Library друкує знімок розмітки: що зараз лежить у `<body>`. Тут там лише порожній `<div>`,
у який `render` поклав компонент, бо `return null` нічого не показує. Цей знімок читайте першим, бо він показує, що
насправді є на сторінці. Коли замість `return null` стоїть розмітка, обидва приклади проходять. Запит `getByRole`,
який шукає за роллю елемента, і функцію `within` докладно пояснює розбір читання, розділ «`Queries: About` у Testing
Library».

## Типові хибні уявлення

**«Батько перемалювався, отже, діти створилися заново».** Діти справді викликаються ще раз, але React створює
екземпляр заново лише тоді, коли змінився `type`. У варіанті з `Thermostat` над `Room` тіло компонента виконалося, а
число 23 лишилося.

**«Стан зникає через те, що `useState` скидається під час рендеру батька».** Хук нічого не скидає. Стан зникає, бо
React зняв екземпляр, якому цей стан належав. Вузол DOM зникає разом із ним, тому навіть текст у полі без жодного
`useState` теж пропаде.

**«Функції всередині компонента оголошувати не можна».** Не можна лише компоненти, тобто функції, які вживають як тег.
Обробники подій і допоміжні функції всередині компонента звичайні й потрібні.

**«Вкладати компоненти не можна».** Вкладати можна й потрібно **вживання**: `<Station>` усередині розмітки
`WeatherPage`. Заборонено вкладати **оголошення**: `function Station` усередині `function WeatherPage`.

**«Той самий код і те саме ім'я означають той самий компонент».** React порівнює не текст функції й не її ім'я, а сам
об'єкт функції.

**«Якщо обгорнути внутрішній компонент у `useCallback`, проблема зникне».** Хук `useCallback` отримує функцію й масив
залежностей. Масив залежностей ви бачили в `useEffect` (лекція «Функції та замикання», розділ «Як це проявиться в
React»): це список значень, за якими React стежить між рендерами. Під час першого рендеру `useCallback` запам'ятовує
передану функцію й повертає її. Під час наступних рендерів він повертає ту саму запам'ятовану функцію, доки жодне
значення з масиву не змінилося, а коли змінилося, запам'ятовує й повертає нову. Докладно цей хук вивчає четвертий день
фази 2. Отже, `useCallback` сховає симптом лише до першої зміни залежності. Перевіримо це на кімнаті. Ось увесь файл.
Він починається тими самими рядками, що й дослід вище, лише в перший рядок імпорту, з пакета `react`, додано
`useCallback`. Пропс
`version` стоїть тут лише для того, щоб тест міг змінити залежність, а функція `rerender` показує той самий компонент
із новими пропсами:

Файл `spa/src/lab/f1-d01/use-callback.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d01/use-callback.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { useCallback, useState } from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import { test } from 'vitest'

function Room({ version }: { version: number }) {
  const [lights, setLights] = useState(false)

  const Thermostat = useCallback(function Thermostat() {
    const [degrees, setDegrees] = useState(20)
    return <button onClick={() => setDegrees(degrees + 1)}>Температура: {degrees}</button>
  }, [version]) // нова функція з'явиться лише тоді, коли зміниться version

  return (
    <div>
      <Thermostat />
      <button onClick={() => setLights(!lights)}>Світло: {lights ? 'так' : 'ні'}</button>
    </div>
  )
}

test('useCallback ховає симптом', () => {
  const { rerender } = render(<Room version={1} />)
  fireEvent.click(screen.getByText(/Температура/))
  fireEvent.click(screen.getByText(/Світло/))
  console.log('після світла:', screen.getByText(/Температура/).textContent)
  rerender(<Room version={2} />)
  console.log('після зміни залежності:', screen.getByText(/Температура/).textContent)
})
```

```text
після світла: Температура: 21
після зміни залежності: Температура: 20
```

Перший рядок показує, що кнопка світла вже не скидає число: `useCallback` повернув ту саму функцію, і `type` не
змінився. Другий рядок показує, що число все одно скинулося, коли змінилася залежність: `useCallback` повернув нову
функцію, і React зняв старий екземпляр. Функція й далі створюється під час рендеру, тому лінтер лишається червоним.
Ось два рядки з переліку помилок, які `npx eslint` друкує для цього файла, без докладних пояснень під ними:

```text
  12:6  error  React Hook useCallback has an unnecessary dependency: 'version'. Either exclude it or remove the dependency array  react-hooks/exhaustive-deps
  16:8  error  Error: Cannot create components during render
```

Другий рядок — та сама помилка, що й у кімнаті без `useCallback`. Перший рядок додало правило `exhaustive-deps` з
лекції «Проєкт: Vite, лінт, TypeScript»: воно помітило, що функція всередині `useCallback` не читає `version`, тобто
залежність зайва. Ми додали її навмисно, щоб тест міг змінити залежність.

Правильне виправлення одне: рівень файла й пропси.

**«Vitest зелений, отже, імпорти правильні».** Vitest не перевіряє типів (див. лекцію «Проєкт: Vite, лінт,
TypeScript», розділ «Vitest: приклади стають перевірками»), а типовий імпорт чужого компонента взагалі не дає помилки.
Запускайте ще й `tsc`, а в прикладах шукайте конкретний вміст сторінки.

## Як це проявиться далі в React

- **День 2, JSX.** Ви дізнаєтеся, у що саме компілюється запис із тегом і звідки беруться елементи.
- **День 3, пропси.** Те, що тут було лише способом передати дані, отримає докладні правила.
- **День 4, списки й ключі.** Ключ `key` доповнює порівняння за місцем і типом, коли елементи стоять у списку.
- **День 5, чистота й дерево.** Ви побачите `<StrictMode>` і дерево рендеру, а також дізнаєтеся, чому рендер не
  повинен нічого змінювати назовні.
- **День 7, події й стан.** Короткий опис `useState` із цієї лекції стане повним.
- **День 8, рендер, коміт і знімок стану.** Крок, на якому React вносить результат у DOM, отримає докладне пояснення.
- **День 12, спільний стан і скидання стану.** Правило про місце й тип стане інструментом: ви навмисно скидатимете
  стан.
- **Фаза 2, день 2, узгодження дерева.** Порівняння `type` розглядається там зсередини, разом із вартістю цієї роботи.

## Перевірте себе

**1. Що лежить у змінній після `const x = <Reading label="Вітер" value="5 м/с" />` і чи викликано вже `Reading`?**

<details><summary>Відповідь</summary>

У змінній лежить елемент, простий об'єкт, у якого `type` дорівнює функції `Reading`, а `props` містить обидва
значення. Функцію ще не викликано. Її викличе React, коли цей елемент треба буде показати.

</details>

**2. На сторінці `Station` ужито три рази, а в кожному `Station` по два `Reading`. Скільки викликів зробить React під
час першого показу разом зі сторінкою?**

<details><summary>Відповідь</summary>

Десять: один виклик сторінки, три виклики `Station` і шість викликів `Reading`. Під `<StrictMode>` у режимі розробки
кожен компонент викликається двічі, тому рядків у консолі буде вдвічі більше. Подвоєння ми бачили і під jsdom, і в
Chrome.

</details>

**3. Чому `<card />` і `<Card />` дають різний результат, хоча функція `Card` є у файлі?**

<details><summary>Відповідь</summary>

Компілятор JSX дивиться на першу літеру назви тега. З малої літери виходить рядок `'card'`, і React створює невідомий
тег, не чіпаючи вашої функції, а в режимі розробки ще й пише попередження в консоль. З великої літери виходить
посилання на змінну `Card`, і React її викликає.

</details>

**4. Файл експортує `export default function Title` і `export function Note`. Що потрапить у змінну після
`import Note from './parts'`?**

<details><summary>Відповідь</summary>

Типовий експорт, тобто `Title`. Ім'я при типовому імпорті довільне, тому помилки під час запуску не буде. Помітити її
можуть `tsc`, якщо пропси не збігаються, або приклад, який шукає на сторінці правильний тег.

</details>

**5. Той самий хибний імпорт `import { Title } from './parts'` у Node дає `SyntaxError`, а у Vitest дає повідомлення
React про `undefined`. Чому?**

<details><summary>Відповідь</summary>

Node зв'язує імпорти з експортами під час завантаження модуля й зупиняється, якщо експорту немає. Завантажувач Vitest
перетворює імпорт на читання поля об'єкта-модуля. Відсутнє поле дає `undefined`, а React отримує `undefined` замість
компонента й повідомляє про це.

</details>

**6. У прикладі з кімнатою натискання на термостат не скидає число, а натискання на світло скидає. Поясніть різницю.**

<details><summary>Відповідь</summary>

Термостат має власний стан, тому після його зміни React викликає лише функцію термостата, і нова функція не
створюється. Кнопка світла змінює стан кімнати, тому React викликає `Room`. Тіло `Room` створює нову функцію
`Thermostat`, і на тому самому місці стоїть інший `type`. React знімає старий екземпляр зі станом і монтує новий.

</details>

**7. Усередині компонента оголошено функцію `formatDate` і її викликають як `{formatDate(day)}`. Це та сама помилка?**

<details><summary>Відповідь</summary>

Ні. Функцію викликано як звичайну, її результат стає частиною розмітки, а в поле `type` вона не потрапляє. React її не
порівнює, і лінтер не скаржиться. Помилкою це стало б у записі `<FormatDate day={day} />` з функцією, оголошеною
всередині компонента.

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| компонент | функція з великою літерою в назві, яка повертає опис того, що показати |
| JSX | запис, схожий на HTML, усередині JavaScript |
| проп (prop) | значення, яке батько передає дитині; усі пропси приходять одним об'єктом |
| елемент | простий об'єкт із полями `type` і `props`, який описує, що показати |
| батько, дитина | компонент, який уживає інший у своїй розмітці, і той, кого він уживає |
| кореневий компонент | компонент, з якого починається застосунок |
| рендер | виклик функції компонента, щоб дізнатися, що показати |
| стан | значення, яке React зберігає для компонента між рендерами |
| хук | функція React із назвою на `use`, наприклад `useState` |
| екземпляр | запис React про компонент на конкретному місці дерева разом зі станом |
| монтувати, знімати | створити екземпляр і поставити його вузли в документ; прибрати їх разом зі станом |

## Що читати далі

- [Розбір читання до цього дня](../reading/f1-d01-reading.md): що саме написано в матеріалах дня й де що шукати.
- Preserving and Resetting State, розділи `Same component at the same position preserves state` і `Different
  components at the same position reset state`. Це джерело правила про місце й тип, а докладно його вивчає день 12.
- `static-components`: сторінка правила лінтера з прикладами й порадою передавати дані пропсами.

---

Лекцію написано для цього плану. Вона спирається на документацію React, Vite і MDN, сторінки Testing Library,
специфікацію ECMA-262 і переказує рецепт із книжки How to Design Programs. Усе переказано своїми словами, а права на
ці тексти належать їхнім авторам.
