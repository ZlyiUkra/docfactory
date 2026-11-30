# Лекція. Фаза 1, день 2. JSX

Учора ви писали компоненти, а запис усередині `return` приймали на віру. Ця лекція пояснює, що це за запис, у що він
перетворюється до запуску, звідки беруться його правила і чому він сам захищає сторінку від чужого коду в даних
користувача. Читання займе близько 40 хвилин.

Приклади з React запущено на версії 19.3 у Vitest під jsdom, тобто в імітації браузера всередині Node. Перетворення
коду запущено на Node 24 і Vite 8.3. Вивід під прикладами справжній. Три твердження про справжній браузер ми
перевірили в Chrome 158 без вікна, як у лекції «Компоненти й модулі»: як браузер поводиться з `<script>` і `onerror`,
вставленими через `innerHTML`, що відбувається після клацання на адресу, яку підмінив React, і як браузер розбирає
хитро записану адресу. Кожне таке місце позначено поруч.

**Після лекції ви зможете пояснити:**

- у що перетворюється тег JSX і хто це робить;
- чому кожне правило JSX є наслідком того, що тег стає викликом функції;
- що можна написати у фігурних дужках, а що не можна, і чому;
- що React показує для рядка, числа, `false`, `null` і об'єкта у фігурних дужках;
- чому рядок із тегами, вставлений через `{}`, не стає розміткою;
- якими трьома способами цей захист можна обійти;
- яку помилку ловить компілятор, яку `tsc`, а яку лише React під час роботи.

## Розмітка, яку не вдалося просто вставити

Ви робите меню кав'ярні, і дизайнер надсилає вам шматок HTML для одного напою:

Файл `drills/f1-d02/designer-drink.html`, відкрийте його в браузері:

```html
<dt class="drink" style="color: gray">Лате</dt>
<dd>
  <label for="qty">Кількість</label>
  <input id="qty" readonly value="1">
</dd>
```

Для браузера це правильний HTML. Ви вставляєте його в `return` компонента, і компілятор відмовляє. Ви виправляєте
першу помилку, і він відмовляє знову. Коли код нарешті запускається, React пише в консоль про `class` і `for`, а
сторінка падає через `style`. Якщо дивитися на ці розбіжності як на список, вони здаються примхами. Насправді в них
одна причина, і нижче ми її знайдемо.

Спершу подивимося, навіщо цей запис узагалі потрібен. З лекції «DOM і події», розділ «Сторінка як дерево об'єктів»,
ви знаєте два способи збудувати вузли зі звичайного JavaScript:

Уривок, окремо не запускається:

```js
// Перший спосіб: рядок із HTML. Коротко, але рядок drink.name браузер теж прочитає як HTML.
list.innerHTML = `<dt class="drink">${drink.name}</dt>`

// Другий спосіб: окремі виклики. Вміст тут завжди лишається текстом, але коду багато.
const dt = document.createElement('dt')
dt.className = 'drink'
dt.textContent = drink.name
list.append(dt)
```

Перший спосіб зручний і небезпечний, а другий безпечний і довгий. JSX пишеться майже так само коротко, як перший, а
працює так само безпечно, як другий.

## Що відбувається з тегом до запуску

Лекція «Компоненти й модулі», розділ «Велика літера вирішує, що це», уже сказала, що браузер не розуміє JSX і тому
перед запуском його перетворює компілятор JSX, тобто програма, яка перетворює один текст програми на інший. У вашому
проєкті це робить Vite. Тепер подивимося, що саме виходить. Vite дає таке перетворення як окрему функцію
`transformWithOxc`, і ми можемо викликати її самі. Параметр `runtime: 'automatic'` просить той самий режим, який Vite
вмикає для React: про його головну особливість ідеться нижче, у пункті «Функції імпортує сам компілятор». Дамо функції
кілька записів і подивимося на результат. Цей скрипт, як і решту скриптів `.mjs` цієї лекції, запускайте з теки `spa`.
Рядок `$ node …` на початку виводу показує команду саме звідти:

Файл `spa/src/lab/f1-d02/compile.mjs`, запуск з теки `spa`: `node src/lab/f1-d02/compile.mjs`:

```js
// файл compile.mjs
import { transformWithOxc } from 'vite'
const source = `
export const row = <li className="drink">{name}: {price} грн</li>
export const pair = <><dt>Кава</dt><dd>25 грн</dd></>
export const badge = <Badge text="Немає" />
export const off = <button disabled>Купити</button>
`
const { code } = await transformWithOxc(source, 'menu.jsx', { jsx: { runtime: 'automatic' } })
console.log(code)
```

```text
$ node src/lab/f1-d02/compile.mjs
import { jsxs as _jsxs, jsx as _jsx, Fragment as _Fragment } from "react/jsx-runtime";
export const row = /* @__PURE__ */ _jsxs("li", {
	className: "drink",
	children: [
		name,
		": ",
		price,
		" грн"
	]
});
export const pair = /* @__PURE__ */ _jsxs(_Fragment, { children: [/* @__PURE__ */ _jsx("dt", { children: "Кава" }), /* @__PURE__ */ _jsx("dd", { children: "25 грн" })] });
export const badge = /* @__PURE__ */ _jsx(Badge, { text: "Немає" });
export const off = /* @__PURE__ */ _jsx("button", {
	disabled: true,
	children: "Купити"
});
```

Жодного тега не лишилося. Кожен тег став викликом функції, і ось що в цих викликах стоїть.

**Перший аргумент — що показати.** Для тега з малої літери це рядок `"li"`, для тега з великої літери це змінна
`Badge`, а для порожніх дужок `<>…</>` це спеціальне значення `_Fragment`. Про різницю між малою й великою літерою
розповідала лекція «Компоненти й модулі».

**Другий аргумент — об'єкт пропсів.** Атрибути стали полями цього об'єкта. Запис `disabled` без значення став
`disabled: true`.

**Вкладене лежить у полі `children`.** Текст і вирази між тегами стають значенням цього поля, а якщо дітей кілька, то
масивом. Запис `{name}` перенесено як є: у масиві стоїть змінна `name`, а її значення компілятор не знає й не
дізнається, бо значення з'явиться лише під час роботи програми.

**Функції імпортує сам компілятор.** Перший рядок виводу додав він, тому у своїх файлах ви не пишете імпорт для JSX.
Функція `jsx` створює елемент з однією дитиною або без дітей, а `jsxs` створює елемент із кількома дітьми.
Підкреслення в `_jsx` означає лише те, що функцію імпортовано під іншим іменем. Саме цей імпорт і є головною
особливістю режиму `automatic`, і React 19 вимагає саме цього режиму. Стаття «Introducing the New JSX Transform»
зі списку «Що читати далі» розповідає, як було раніше, коли кожен файл із JSX мусив сам імпортувати React.

**Коментар `/* @__PURE__ */` адресовано не React, а збірці.** Лекція «Проєкт: Vite, лінт, TypeScript», розділ «Робота
друга: збірка для користувачів», показала, що `vite build` викидає те, що ніхто не використовує. Виклик функції Vite
викинути не наважиться, бо функція може щось змінювати навколо себе: писати в документ, міняти змінну. Коментар
`/* @__PURE__ */` обіцяє, що цей виклик нічого такого не робить, а лише повертає значення. Тому, якщо значення ніде не
вжито, виклик можна викинути. Ось файл, у якому один елемент не потрібен нікому, і результат його збірки:

Файл `spa/src/lab/f1-d02/pure/entry.jsx`:

```js
// файл entry.jsx
const unused = <p>нікому не потрібен</p>
export const used = <b>потрібен</b>
```

Цей файл збирає функція `build` з пакета `vite`, тобто та сама робота, яку виконує команда `vite build`. Тільки
команда збирає всю сторінку з `index.html` і записує результат на диск, а нам потрібен один файл і результат у
консолі. Тому функцію викликає окремий скрипт, а коментарі в ньому пояснюють кожне налаштування:

Файл `spa/src/lab/f1-d02/build-pure.mjs`, запуск з теки `spa`: `node src/lab/f1-d02/build-pure.mjs`:

```js
// файл build-pure.mjs: збирає pure/entry.jsx так само, як vite build, і друкує результат
import { build } from 'vite'

const result = await build({
  // Корінь збірки є текою цього скрипту, тому шлях pure/entry.jsx нижче рахується від неї.
  root: import.meta.dirname,
  // Не друкувати службових повідомлень Vite, щоб у виводі був лише зібраний код.
  logLevel: 'silent',
  build: {
    // Не записувати файли на диск, а повернути результат у змінну result.
    write: false,
    // Не стискати код, щоб його можна було прочитати.
    minify: false,
    // Зібрати один модуль JavaScript із цього файла, а не сторінку з index.html.
    lib: { entry: 'pure/entry.jsx', formats: ['es'] },
    // Імпорт із react/jsx-runtime лишити імпортом, а не вставляти код React у результат.
    rolldownOptions: { external: ['react/jsx-runtime'] },
  },
})
// Функція build повертає масив, по одному елементу на кожен формат зі списку formats.
console.log(result[0].output[0].code)
```

```text
$ node src/lab/f1-d02/build-pure.mjs
import { jsx } from "react/jsx-runtime";
// src/lab/f1-d02/pure/entry.jsx
var used = /* @__PURE__ */ jsx("b", { children: "потрібен" });
export { used };
```

Коментар зі шляхом до файла збірка дописала сама. Шлях у ньому рахується від теки, з якої запущено скрипт, тому з
іншої теки він буде іншим. Виклику для `<p>` у результаті немає: збірка повірила обіцянці й викинула його.

Кожен такий виклик повертає **елемент**, тобто простий об'єкт із полями `type` і `props`. Його ви вже бачили в лекції
«Компоненти й модулі», розділ «Три різні речі: компонент, елемент і вузол DOM». Отже, JSX є виразом JavaScript, як
`2 + 2` чи `f(x)`. Його можна покласти в змінну, передати у функцію або повернути з функції.

### Режим розробки

Сервер розробки просить компілятор про докладніший варіант. Ось той самий тег із параметром `development: true`:

Файл `spa/src/lab/f1-d02/compile-dev.mjs`, запуск з теки `spa`: `node src/lab/f1-d02/compile-dev.mjs`:

```js
// файл compile-dev.mjs
import { transformWithOxc } from 'vite'
const source = 'export const off = <button disabled>Купити</button>'
// Параметр development: true просить той докладніший варіант, який бере сервер розробки.
const { code } = await transformWithOxc(source, 'menu.jsx', { jsx: { runtime: 'automatic', development: true } })
console.log(code)
```

```text
$ node src/lab/f1-d02/compile-dev.mjs
var _jsxFileName = "menu.jsx";
import { jsxDEV as _jsxDEV } from "react/jsx-dev-runtime";
export const off = /* @__PURE__ */ _jsxDEV("button", {
	disabled: true,
	children: "Купити"
}, void 0, false, {
	fileName: _jsxFileName,
	lineNumber: 1,
	columnNumber: 20
}, this);
```

Тепер викликається `jsxDEV`, а після пропсів ідуть службові аргументи. Запис `void 0` дає `undefined`, тобто ключа
немає, а про ключі розповість день 4. Значення `false` каже, що дітей не кілька. Об'єкт із `fileName` і `lineNumber`
описує, де в коді стояв тег. Останній аргумент `this` теж службовий, і для нас він неважливий.

Компілятор передає два останні аргументи, але React 19.3 їх уже не читає. Функція `jsxDEV` з пакета `react`
оголошує лише чотири параметри, і це видно з її властивості `length`, яка дає кількість оголошених параметрів:

Файл `spa/src/lab/f1-d02/jsx-length.mjs`, запуск з теки `spa`: `node src/lab/f1-d02/jsx-length.mjs`:

```js
// файл jsx-length.mjs
import { jsxDEV } from 'react/jsx-dev-runtime'
console.log(jsxDEV.length)
console.log(jsxDEV.toString().split('\n')[0])
```

```text
$ node src/lab/f1-d02/jsx-length.mjs
4
function (type, config, maybeKey, isStaticChildren) {
```

Отже, п'ятий і шостий аргументи виклику просто пропадають. Щоб повідомлення React показували ваш рядок, `jsxDEV` у
тілі сама створює об'єкт помилки `Error`. Такий об'єкт у мить створення запам'ятовує **стек викликів**, тобто список
функцій, які виконуються зараз, разом із файлами й рядками, де кожна з них стоїть. Помилку при цьому ніхто не кидає:
об'єкт лише зберігає цей список, а React пізніше бере з нього місце вашого тега. Із таких списків React у режимі
розробки складає те, що документація називає Owner Stack: перелік компонентів, які відповідають за показ елемента. Ще
раз Owner Stack з'явиться в лекції фази 2, день 8, «`<Suspense>` і межі помилок».

Сьогоднішня практика просить знайти такі виклики у вкладці «Мережа». У браузері ми цього не робили. Ми запустили
сервер розробки командою `npm run dev`, а в другому терміналі запитали в нього модуль стартового файлу `src/App.tsx`
тією самою адресою командою `curl`:

```text
$ curl -s http://localhost:5173/src/App.tsx > compiled.js
$ grep -c '_jsxDEV(' compiled.js
42
$ grep -n '_jsxDEV(' compiled.js | head -2
12:	return /* @__PURE__ */ _jsxDEV(_Fragment, { children: [
13:		/* @__PURE__ */ _jsxDEV("section", {
$ grep -n -o 'createHotContext("[^"]*")\|\$RefreshReg\$(_c, "App")' compiled.js
1:createHotContext("/src/App.tsx")
348:$RefreshReg$(_c, "App")
```

Програму `curl` і прапорець `grep -c` пояснила лекція «Проєкт: Vite, лінт, TypeScript». Прапорець `-c` рахує рядки, у
яких трапився шуканий запис, тому число 42 доводить, що відповідь сервера справді містить виклики `_jsxDEV(`. Ваше
число залежатиме від вашого файлу. Прапорець `-n` друкує перед кожним знайденим місцем номер рядка, а `-o` друкує лише
знайдений шматок. На початку відповіді стоїть рядок із `createHotContext`, а наприкінці стоїть `$RefreshReg$`. Ці
рядки потрібні не для JSX, а для гарячої заміни (див. ту саму лекцію, розділ «Гаряча заміна: як змінити код, не
втративши стан»). План дня пише `jsxDEV`, а у файлі ви побачите `_jsxDEV`: це та сама функція під іменем, яке дав їй
рядок імпорту.

## Правила випливають із цього

Тепер повернемося до розмітки дизайнера й розберемо кожну розбіжність.

### Один кореневий елемент

Два сусідні теги після `return` стали б двома викликами функцій поруч. Запис `return f() g()` не має сенсу, бо функція
повертає одне значення. Перевіримо це файлом, схожим на `compile.mjs`. Цей файл ловить помилку компілятора й друкує її
повідомлення:

Файл `spa/src/lab/f1-d02/compile-error.mjs`, запуск з теки `spa`: `node src/lab/f1-d02/compile-error.mjs`:

```js
// файл compile-error.mjs
import { transformWithOxc } from 'vite'
const source = 'function Pair() { return <dt>Кава</dt><dd>25 грн</dd> }'
try {
  await transformWithOxc(source, 'menu.jsx', { jsx: { runtime: 'automatic' } })
} catch (error) {
  console.log(error.message)
}
```

```text
$ node src/lab/f1-d02/compile-error.mjs
Transform failed with 1 error:

[PARSE_ERROR] Adjacent JSX elements must be wrapped in an enclosing tag.
   ╭─[ menu.jsx:1:39 ]
   │
 1 │ function Pair() { return <dt>Кава</dt><dd>25 грн</dd> }
   │                                       ┬  
   │                                       ╰── 
   │ 
   │ Help: Did you want a JSX fragment `<>...</>`?
───╯
```

Компілятор відмовляє: `Adjacent JSX elements must be wrapped in an enclosing tag`. Запис `menu.jsx:1:39` називає файл,
перший рядок і 39-й знак, тобто місце, де починається другий тег. Рядок `Help` підказує фрагмент, про який ми зараз
поговоримо. Решту помилок компілятора в цій лекції ми отримали цим самим файлом: у рядку `source` стояв запис, про
який іде мова. Отже, побачивши таке повідомлення у своєму коді, шукайте два теги поруч після `return`.

Їх можна загорнути в `<div>`, але тоді в документі з'явиться зайвий вузол, а HTML дозволяє не всяку вкладеність. Ось
компонент, який повертає комірку таблиці, загорнуту в `<div>`, усередині рядка `<tr>`. Компонент і тест лежать в
одному файлі, ім'я якого закінчується на `.test.tsx`. Як побудовано такий файл і чому його запускають командою
`npx vitest run файл.test.tsx --disable-console-intercept`, пояснила лекція «Компоненти й модулі», розділ «Три різні
речі: компонент, елемент і вузол DOM». Без прапорця в кінці Vitest не покаже друку тестів, які пройшли.

Файл `spa/src/lab/f1-d02/cell-in-div.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d02/cell-in-div.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

// Компонент хоче повернути один кореневий елемент і тому загортає комірку в <div>.
function Cell() {
  return <div><td>Кава</td></div>
}

test('комірка в div', () => {
  // Функція render показує елемент у документі jsdom. Попередження React друкує сам.
  render(<table><tbody><tr><Cell /></tr></tbody></table>)
})
```

Решта прикладів із React у цій лекції побудовані так само: кожен є окремим файлом тестів у теці `spa/src/lab/f1-d02/`
з тими самими рядками на початку, і над кожним стоїть команда, яка його запускає. Під прикладами ми показуємо лише те,
що надрукував сам код, без службових рядків Vitest. Цей тест друкує кілька попереджень React, і серед них такі два
рядки:

```text
In HTML, <td> cannot be a child of <div>.
In HTML, <div> cannot be a child of <tr>.
```

Перший рядок стосується `<td>` усередині нашого `<div>`, а другий стосується самого `<div>` усередині `<tr>`. Отже,
обгортка `<div>` може зламати розмітку таблиці чи списку. Це попередження React ми отримали під jsdom. Для таких
випадків існує **фрагмент** `<>…</>`. Він об'єднує елементи в один виклик, а в документі не лишає нічого:

Файл `spa/src/lab/f1-d02/fragment.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d02/fragment.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

test('фрагмент', () => {
  const { container } = render(<><dt>Кава</dt><dd>25 грн</dd></>)
  console.log(container.innerHTML, container.children.length)
})
```

```text
<dt>Кава</dt><dd>25 грн</dd> 2
```

Функція могла б повернути й масив, але елементи масиву потребують ключів, про які розповість день 4.

### Кожен тег закритий

HTML-парсер браузера знає, що `<img>` завжди порожній, а наступний `<li>` закриває попередній. Компілятор JSX не знає
про теги нічого: для нього це просто імена. Він мусить бачити межі кожного тега, щоб скласти виклик, тому запис
`<ul><li>Кава<li>Чай</ul>` дає помилку `Expected corresponding JSX closing tag for 'li'`.

Закрити себе в JSX може будь-який тег. Запис `<div className="fill" />` означає порожній `<div>`. В HTML такий запис
означав би незакритий `<div>`, тому розмітку не можна переносити назад так само механічно. У зворотному напрямку теж є
межа: `<img>` не може мати дітей, і запис `<img>текст</img>` дає помилку React під час показу: ``img is a void element
tag and must neither have `children` nor use `dangerouslySetInnerHTML`.``

### Назви атрибутів

Атрибути стають полями об'єкта, а компонент зазвичай читає ці поля в змінні. Назва змінної не може містити дефіс або
бути службовим словом мови. Подивіться, де саме проходить межа:

Файл `drills/f1-d02/reserved-names.js`, запуск `node drills/f1-d02/reserved-names.js`:

```js
const props = { class: 'drink', for: 'qty' }
console.log(props.class, props.for)
try { new Function("const { class } = {}") } catch (e) { console.log(e.name + ':', e.message) }
```

```text
drink qty
SyntaxError: Unexpected token 'class'
```

Третій рядок коду потребує пояснення. Якби запис `const { class } = {}` стояв у файлі просто так, рушій відмовився б
запускати весь файл, і жоден рядок не надрукувався б. Конструктор `new Function` отримує текст програми рядком і
перетворює його на функцію лише тоді, коли до нього дійде виконання. Тому помилку в цьому тексті можна спіймати
звичайним `try`, як помилку під час роботи.

Як поле об'єкта слово `class` дозволене, а як змінна заборонене. Компілятор робить з атрибута поле об'єкта, тому запис
`<p class="a" />` він пропускає, і помилку ловлять уже інші інструменти. Назви в JSX повторюють властивості
DOM-елементів. Лекція «DOM і події», розділ «Атрибут і властивість», показала пару `class` і `className` і пояснила,
чому властивість назвали інакше. З тієї ж причини властивість для `for` називається `element.htmlFor`: слово `for`
теж службове. Решта властивостей записана так, як прийнято називати змінні в JavaScript: кілька слів пишуть разом, а
кожне слово, крім першого, починають з великої літери. Такий запис називають **camelCase**, бо великі літери
посередині стирчать, як горби верблюда. Тому атрибут `readonly` став властивістю `element.readOnly`, а `tabindex`
став `element.tabIndex`.

Запустимо записи як в HTML. Vitest типів не перевіряє, тому виконує й ті записи, які `tsc` не пропустив би. Кожне
попередження React сам друкує в консоль, і ці попередження стоять у третьому стовпці таблиці.

Перший рядок файла, коментар `// @ts-nocheck`, просить `tsc` не перевіряти цей файл, а Vitest запускає його як завжди.
Він потрібен тому, що записи у файлі навмисно неправильні, а перевірка практики дня, команда
`npx tsc --noEmit -p tsconfig.app.json`, читає всю теку `spa/src` разом із `spa/src/lab` і мусить не надрукувати
нічого. Такий самий рядок стоїть і в інших файлах цієї лекції, де записи навмисно неправильні:

Файл `spa/src/lab/f1-d02/attribute-names.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d02/attribute-names.test.tsx --disable-console-intercept`:

```tsx
// @ts-nocheck
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

test('назви атрибутів як в HTML', () => {
  render(<p class="a" />)
  render(<p class="b" />) // запис із class удруге: нового попередження не буде
  render(<label for="qty" />)
  render(<input readonly />)
  render(<p tabindex="0" />)
  render(<button onclick={() => {}} />)
  render(<p aria-label="Ціна" data-id={7} />) // цей рядок не дає жодного попередження
})
```

| В HTML | У JSX | Що каже React на запис як в HTML |
|--------|-------|----------------------------------|
| `class` | `className` | ``Invalid DOM property `class`. Did you mean `className`?`` |
| `for` | `htmlFor` | ``Invalid DOM property `for`. Did you mean `htmlFor`?`` |
| `readonly` | `readOnly` | ``Invalid DOM property `readonly`. Did you mean `readOnly`?`` |
| `tabindex` | `tabIndex` | ``Invalid DOM property `tabindex`. Did you mean `tabIndex`?`` |
| `onclick` | `onClick` | ``Invalid event handler property `onclick`. Did you mean `onClick`?`` |
| `aria-label`, `data-id` | так само, з дефісом | нічого не каже |

Атрибут `aria-label` ви бачили в лекції «Компоненти й модулі», розділ «Навіщо так пишуть і як це виправити», а
атрибути `data-*` — у лекції «DOM і події», розділ «Атрибут і властивість». Записи `aria-*` і `data-*` лишилися з
дефісом, і документація React пояснює це лише історичними причинами. Компілятор робить з `<p data-id={7} />` поле в
лапках, `"data-id": 7`, бо назва з дефісом може бути полем об'єкта лише в лапках. Попередження React легко пропустити,
бо сторінка з `class` виглядає правильно, а саме попередження React показує лише раз за запуск. Тому тут важливий
`tsc`, який такий запис не пропускає.

### `style` приймає об'єкт

В HTML значення `style` є рядком CSS, а в JSX воно є об'єктом, ключі якого написано в camelCase. Подвійні дужки не є
особливим записом: зовнішні відкривають вираз JavaScript, а внутрішні починають об'єкт. Ось що React робить зі
значеннями:

Файл `spa/src/lab/f1-d02/style-object.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d02/style-object.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Функція renderToStaticMarkup будує рядок HTML без документа, тому результат легко надрукувати.
import { renderToStaticMarkup } from 'react-dom/server'
import { test } from 'vitest'

test('style із числами й рядками', () => {
  console.log(renderToStaticMarkup(<p style={{ width: 75, marginTop: 0, opacity: 0.5, lineHeight: 1.5, fontSize: '1.2rem', backgroundColor: 'teal' }} />))
})
```

```text
<p style="width:75px;margin-top:0;opacity:0.5;line-height:1.5;font-size:1.2rem;background-color:teal"></p>
```

Число `75` отримало одиницю `px`, бо ширина без одиниці не має сенсу. Число `0` лишилося без неї, бо нуль однаковий у
будь-яких одиницях, і CSS дозволяє писати його без одиниці. Числа `0.5` і `1.5` теж лишилися без неї, бо `opacity` і
`line-height` вимірюються без одиниць. Рядок `'1.2rem'` пройшов як є, а `backgroundColor` став `background-color`.

Рядок у `style` не просто ігнорується, а зупиняє показ компонента. Запис `<p style="color: red" />` дає помилку ``The
`style` prop expects a mapping from style properties to values, not a string``. Компілятор тут не допоможе, бо для
нього рядок є звичайним значенням поля. Документація радить уживати `style` лише для значень, що залежать від даних, а
решту оформлювати класами через `className`.

### Логічні атрибути

Деякі атрибути HTML мають значення лише тим, що вони є, наприклад `disabled`. Лекція «DOM і події», розділ «Атрибут і
властивість», показала, що текст у такому атрибуті не важливий: навіть `disabled="false"` вимикає кнопку. Тому React
не може просто записати `false` в атрибут. Він приймає для таких атрибутів `true` чи `false` і сам вирішує, ставити
атрибут чи прибрати його. Для `aria-*` і `data-*` він цього не робить, а записує значення рядком, бо там рядок
`"false"` є звичайним значенням. Ось код, який друкує другий стовпець таблиці:

Файл `spa/src/lab/f1-d02/boolean-attributes.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d02/boolean-attributes.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { renderToStaticMarkup } from 'react-dom/server'
import { test } from 'vitest'

test('логічні атрибути', () => {
  const records = [
    <button disabled>Купити</button>,
    <button disabled={false}>Купити</button>,
    <div aria-hidden={false} data-count={0} />,
    <div title={undefined} />,
  ]
  for (const record of records) console.log(renderToStaticMarkup(record))
})
```

| Запис | Результат |
|-------|-----------|
| `<button disabled>Купити</button>` | `<button disabled="">Купити</button>` |
| `<button disabled={false}>Купити</button>` | `<button>Купити</button>` |
| `<div aria-hidden={false} data-count={0} />` | `<div aria-hidden="false" data-count="0"></div>` |
| `<div title={undefined} />` | `<div></div>` |

До цієї ж теми належить поле вводу зі значенням. Запис `<input value="Кава" />` дає попередження ``You provided a
`value` prop to a form field without an `onChange` handler``, бо таке поле неможливо змінити. Слово `readOnly` каже
React, що так задумано. Обробники змін ви вивчатимете з дня 7.

### Текст і пробіли

Текст між тегами теж розбирає компілятор, тому знаки синтаксису в ньому не можуть стояти просто так. Запис
`<p>1 < 2</p>` дає `Unexpected token`, бо знак `<` компілятор читає як початок нового тега. Запис `<p>2 > 1</p>` дає
``Unexpected token. Did you mean `{'>'}` or `&gt;`?``. Підказка називає два виходи.

Перший вихід — **сутність HTML** (англійською entity). Так називають запис, який починається знаком `&`, закінчується
знаком `;` і позначає один знак. Сутність `&lt;` означає `<`, а `&gt;` означає `>`. Вона існує саме для того, щоб
написати в тексті знак, який інакше прочитали б як частину розмітки. Компілятор JSX розуміє сутності й ще до запуску
замінює їх знаками. Другий вихід — узяти знак у фігурні дужки як рядок JavaScript: `{'<'}`.

Сутність працює лише в тексті JSX. У рядку JavaScript вона лишається набором звичайних знаків, бо рядок компілятор
переносить як є. Властивість `textContent` у цьому коді дає текст так, як його прочитає людина:

Файл `spa/src/lab/f1-d02/entities.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d02/entities.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

test('сутності в тексті й у рядку', () => {
  for (const record of [<p>1 &lt; 2</p>, <p>{'1 < 2'}</p>, <p>{'1 &lt; 2'}</p>]) {
    console.log(render(record).container.textContent)
  }
})
```

| Запис | Що побачить людина |
|-------|--------------------|
| `<p>1 &lt; 2</p>` | `1 < 2` |
| `<p>{'1 < 2'}</p>` | `1 < 2` |
| `<p>{'1 &lt; 2'}</p>` | `1 &lt; 2` |

Запис `&lt;` у рядку трапляється, коли сервер присилає текст, у якому знаки `<` уже замінено сутностями. React покаже
такий рядок як є, знак у знак.

Пробіли компілятор теж обробляє по-своєму, бо інакше відступи, якими ви вирівнюєте код, потрапляли б на екран.
Подивимося, що він робить, файлом, схожим на `compile.mjs` вище, тільки з іншим рядком `source`:

Файл `spa/src/lab/f1-d02/whitespace.mjs`, запуск з теки `spa`: `node src/lab/f1-d02/whitespace.mjs`:

```js
// файл whitespace.mjs
import { transformWithOxc } from 'vite'
const source = `
export const two = <p>
    {a}
    {b}
  </p>
export const text = <p>
    Кава
    з молоком
  </p>
export const ent = <p>1 &lt; 2</p>
`
const { code } = await transformWithOxc(source, 'menu.jsx', { jsx: { runtime: 'automatic' } })
console.log(code)
```

```text
$ node src/lab/f1-d02/whitespace.mjs
import { jsxs as _jsxs, jsx as _jsx } from "react/jsx-runtime";
export const two = /* @__PURE__ */ _jsxs("p", { children: [a, b] });
export const text = /* @__PURE__ */ _jsx("p", { children: "Кава з молоком" });
export const ent = /* @__PURE__ */ _jsx("p", { children: "1 < 2" });
```

Компілятор бере кожен шматок тексту між тегами й фігурними дужками і розбиває його на рядки коду. З кожного рядка він
прибирає відступ на початку й пробіли в кінці, а рядки, де нічого не лишилося, викидає зовсім. Рядки, у яких лишився
текст, він з'єднує одним пробілом. Тому в `two` між `a` і `b` немає нічого: між ними стояли лише кінець рядка й
відступ, тобто порожній текст, і компілятор його викинув. У `text` обидва рядки містять слова, тому вони з'єдналися
через пробіл. Пробіл усередині одного рядка, як у записі `{a} {b}`, компілятор не чіпає. Останній рядок виводу
показує, що сутність `&lt;` справді стала знаком `<` ще до запуску.

Ось що з цього виходить на сторінці для змінних зі значеннями `'Чорна'` і `'кава'`:

Файл `spa/src/lab/f1-d02/whitespace-render.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d02/whitespace-render.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { renderToStaticMarkup } from 'react-dom/server'
import { test } from 'vitest'

test('пробіли на сторінці', () => {
  const a = 'Чорна'
  const b = 'кава'
  const records = [
    <p>
      {a}
      {b}
    </p>,
    <p>{a} {b}</p>,
    <p>{a}{' '}{b}</p>,
    <p>
      Кава
      з молоком
    </p>,
  ]
  for (const record of records) console.log(renderToStaticMarkup(record))
})
```

| Запис | Результат |
|-------|-----------|
| `{a}` і `{b}` на двох різних рядках коду | `<p>Чорнакава</p>` |
| `{a} {b}` на одному рядку | `<p>Чорна кава</p>` |
| `{a}{' '}{b}` | `<p>Чорна кава</p>` |
| `Кава` і `з молоком` на двох рядках тексту | `<p>Кава з молоком</p>` |

Випадок із двома виразами на сусідніх рядках коду часто стає несподіванкою, бо вони склеюються без пробілу. Запис
`{' '}` є виразом, значення якого є рядок із пробілом. Компілятор не чіпає рядків JavaScript, тому цей пробіл
лишається. Такий запис часто ставить програма форматування, коли розмітка не вміщається в рядок.

## Фігурні дужки: вираз замість значення

Фігурні дужки просять компілятор узяти значення з JavaScript. Між ними стоїть **вираз**, тобто запис, який дає
значення: `name`, `price * 2`, `f(x)`, `` `${a}%` ``, `ok ? 'так' : 'ні'`. Запис, який лише щось робить і значення не
дає, називається **інструкцією**: `if`, `for`, `const`.

Компілятор кладе вираз у поле об'єкта або в масив `children`. Поле об'єкта може містити лише значення, тому запис `{if
(ok) 'так'}` дає `Unexpected token`, і запис `{for (const a of list) { a }}` дає ту саму помилку. Для умови в розмітці
є оператори, які дають значення. Умовний оператор `умова ? а : б` ви знаєте з лекції «Значення й посилання», розділ
«`structuredClone`: копія всіх рівнів». Його ще називають тернарним, тобто потрійним, бо він складається з трьох
частин. Оператор `ліве && праве` дає ліве значення, якщо воно хибне, і праве в іншому
разі. Які значення хибні, пояснює лекція «Масиви й об'єкти функційно», розділ «Методи з функцією: `filter`, `find`,
`some`, `map`»: серед них `false`, `0`, порожній рядок, `null` і `undefined`. Складнішу умову пишуть інструкцією `if`
перед `return` і кладуть результат у змінну.

Дужки працюють лише в двох місцях: як текст між тегами й одразу після знака `=` в атрибуті. Третій випадок, запис
`{...data}` усередині тега, розглянуто нижче, у розділі «Розгортання об'єкта з даних». Запис `<{tag}>` дає
`Unexpected token`. Запис `alt="{name}"` помилки не дає, але лапки означають рядок, і компілятор робить з нього поле
`alt: "{name}"`, тому на сторінку потрапляють самі знаки `{name}`.

### Приклад із числами

Ось компонент, який показує один напій у меню. Функція `finalPrice` рахує ціну зі знижкою. Компонент лежить у власному
модулі, а слово `export` дає змогу взяти його в тест нижче:

Файл `spa/src/lab/f1-d02/DrinkRow.tsx`:

```tsx
type Drink = { name: string; price: number; discount: number; left: number }

function finalPrice(drink: Drink): number {
  return (drink.price * (100 - drink.discount)) / 100
}

export function DrinkRow({ drink }: { drink: Drink }) {
  return (
    <>
      <dt style={{ color: drink.left > 0 ? 'black' : 'gray', fontSize: 18 }}>
        {drink.name}
      </dt>
      <dd title={`Залишилось: ${drink.left}`}>
        {finalPrice(drink)} грн
        {drink.discount > 0 && <b> −{drink.discount}%</b>}
      </dd>
    </>
  )
}
```

Простежимо вирази для напою `{ name: 'Лате', price: 80, discount: 25, left: 3 }`:

| Вираз | Як він обчислюється | Що потрапляє в елемент |
|-------|---------------------|------------------------|
| `drink.left > 0 ? 'black' : 'gray'` | `3 > 0` дає `true`, вибрано перше значення | `color: 'black'` |
| `fontSize: 18` | число без одиниці | `font-size:18px` |
| `drink.name` | читання поля | текст `Лате` |
| `` `Залишилось: ${drink.left}` `` | шаблонний рядок | `title="Залишилось: 3"` |
| `finalPrice(drink)` | `80 * 75 / 100` | число `60` |
| `drink.discount > 0 && <b>…</b>` | `25 > 0` дає `true`, результатом стає елемент | елемент `<b>` |

Ось розмітка для цього напою і для іншого, у якого знижки немає, а залишок нульовий. Тест імпортує компонент із
сусіднього файла `DrinkRow.tsx`:

Файл `spa/src/lab/f1-d02/drink-row.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d02/drink-row.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { renderToStaticMarkup } from 'react-dom/server'
import { test } from 'vitest'
import { DrinkRow } from './DrinkRow'

test('DrinkRow для двох напоїв', () => {
  console.log(renderToStaticMarkup(<DrinkRow drink={{ name: 'Лате', price: 80, discount: 25, left: 3 }} />))
  console.log(renderToStaticMarkup(<DrinkRow drink={{ name: 'Какао', price: 70, discount: 0, left: 0 }} />))
})
```

```text
<dt style="color:black;font-size:18px">Лате</dt><dd title="Залишилось: 3">60 грн<b> −25%</b></dd>
<dt style="color:gray;font-size:18px">Какао</dt><dd title="Залишилось: 0">70 грн</dd>
```

Для другого напою ліва частина `drink.discount > 0` дала `false`. Оператор `&&` повернув це ліве значення, а `false`
React не показує, тому тега `<b>` немає. Докладно про умовний рендер розповість день 3.

### Що React робить зі значенням у дужках

Вираз може дати що завгодно, і React кожен вид значень обробляє по-своєму. Цей код по черзі показує кожне значення в
абзаці й друкує результат або текст помилки:

Файл `spa/src/lab/f1-d02/child-values.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d02/child-values.test.tsx --disable-console-intercept`:

```tsx
// @ts-nocheck
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

test('значення у фігурних дужках', () => {
  const values = [
    'Кава', 25, 0, NaN, '', true, false, null, undefined,
    ['Кава', ' і ', 'чай'], { name: 'Кава' }, new Date(0),
  ]
  for (const value of values) {
    try {
      console.log(render(<p>{value}</p>).container.innerHTML)
    } catch (error) {
      console.log((error as Error).message)
    }
  }
})
```

Ось результат запису `<p>{значення}</p>`:

| Значення | Розмітка |
|----------|----------|
| `'Кава'` | `<p>Кава</p>` |
| `25` | `<p>25</p>` |
| `0` | `<p>0</p>` |
| `NaN` | `<p>NaN</p>`, і React додає попередження |
| `''` | `<p></p>` |
| `true`, `false` | `<p></p>` |
| `null`, `undefined` | `<p></p>` |
| `['Кава', ' і ', 'чай']` | `<p>Кава і чай</p>` |
| `{ name: 'Кава' }` | помилка `Objects are not valid as a React child` |
| `new Date(0)` | та сама помилка: `found: [object Date]` |

Для `NaN` React друкує в консоль ``Received NaN for the `children` attribute. If this is expected, cast the value to a
string.``, тобто радить перетворити значення на рядок, якщо `NaN` справді очікувано. Зазвичай `NaN` означає помилку в
обчисленні, наприклад множення на поле, якого в об'єкті немає: `80 * undefined` дає `NaN`.

Звідси випливають дві корисні речі. По-перше, `false` і `null` нічого не показують, тому `&&` і тернарний оператор
зручно ховають частину розмітки. По-друге, `0` показується: якщо ліва частина `&&` є числом, а не порівнянням, на
екрані може з'явитися нуль. Цю пастку докладно розбирає день 3.

## Текст від користувача

### Яку атаку це зупиняє

Уявіть, що на сайті кав'ярні є книга відгуків, і сторінка вставляє кожен відгук у документ як HTML через `innerHTML`.
Простежимо, що відбувається, крок за кроком.

1. Зловмисник залишає відгук, у якому замість слів стоїть рядок `<img src=x onerror=...>`, а після `onerror=` стоїть
   його код.
2. Сервер зберігає цей рядок як звичайний текст відгуку. Для сервера це лише знаки, і нічого не виконується.
3. Інший відвідувач відкриває сторінку відгуків. Код сторінки отримує відгук і записує його в `innerHTML`.
4. Браузер відвідувача розбирає рядок як HTML і створює елемент `<img>`. Атрибут `onerror` задає код, який браузер
   виконує, коли картинку не вдалося завантажити. Адреси `x` не існує, тому завантаження не вдається, і браузер
   виконує код зловмисника.
5. Цей код працює на сторінці кав'ярні з тими самими правами, що й код самого сайту.

Те, що `<img onerror>` справді виконує код через `innerHTML`, лекція «DOM і події» показала в Chrome, розділ «Що
відбувається із заміною `innerHTML`».

Така атака називається **XSS** (cross-site scripting), тобто впровадження чужого скрипту через дані. За описом MDN,
код зловмисника може читати й змінювати вміст сторінки, читати дані, які сайт зберіг у браузері, і надсилати запити
від імені відвідувача. Коли шкідливий рядок зберігається на сервері, він спрацьовує в кожного, хто відкриє сторінку.

### Що робить React

Ось той самий рядок із тегами, вставлений через фігурні дужки:

Файл `spa/src/lab/f1-d02/comment-escaping.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d02/comment-escaping.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { renderToStaticMarkup } from 'react-dom/server'
import { test } from 'vitest'

function Comment({ text }: { text: string }) {
  return <p>{text}</p>
}

test('рядок із тегами через {}', () => {
  const comment = '<b>Сашко</b> був тут'
  const p = render(<Comment text={comment} />).container.querySelector('p')!
  console.log('вузлів усередині <p>:', p.childNodes.length, p.firstChild?.nodeName)
  console.log('елементів <b>:', p.querySelectorAll('b').length)
  console.log('textContent:', p.textContent)
  console.log('innerHTML:', p.innerHTML)
  console.log('на сервері:', renderToStaticMarkup(<Comment text={comment} />))
  console.log('в атрибуті:', renderToStaticMarkup(<img alt={'"><b>Сашко</b>'} />))
})
```

```text
вузлів усередині <p>: 1 #text
елементів <b>: 0
textContent: <b>Сашко</b> був тут
innerHTML: &lt;b&gt;Сашко&lt;/b&gt; був тут
на сервері: <p>&lt;b&gt;Сашко&lt;/b&gt; був тут</p>
в атрибуті: <img alt="&quot;&gt;&lt;b&gt;Сашко&lt;/b&gt;"/>
```

Тут працюють два різні механізми, і обидва зазвичай називають одним словом «екранування». Перший — запис рядка в
документ одразу текстовим вузлом. Другий — **екранування** у власному значенні слова, тобто заміна особливих знаків
так, щоб парсер HTML прочитав їх як текст: знак `<` стає сутністю `&lt;`. Який механізм працює, залежить від того, що
React будує: вузли в документі чи рядок HTML.

**У браузері React нічого не екранує, бо екранувати нема чого.** Він записує рядок у документ як текст, і парсер HTML
у цьому взагалі не бере участі. Вивід це показує: усередині `<p>` лежить один текстовий вузол `#text`, а елемента
`<b>` немає. Запис `&lt;` у виводі `innerHTML` з'явився лише тому, що ця властивість на запит читання перетворила
текст назад на HTML.

**Для сервера React справді екранує.** Функція `renderToStaticMarkup` будує не вузли, а рядок HTML. Такий рядок сервер
надсилає браузеру, і браузер розбере його парсером HTML, тому знаки `<` у тексті треба заздалегідь замінити. Це видно
у виводі `на сервері` і `в атрибуті`. Лапка в атрибуті теж стала `&quot;`, тому значення не може вийти за межі
атрибута.

Отже, React не шукає в рядку небезпечного. Будь-який рядок із дужок стає текстом, нешкідливий `<b>` так само, як `<img
onerror>`. Захист полягає не у фільтрі, а в тому, що дані взагалі не потрапляють туди, де їх розбирають як HTML.

Практика дня бере рядок з `<img onerror>`, а не зі `<script>`, і причина важлива. MDN пояснює, що елемент `<script>`,
вставлений через `innerHTML`, не виконується, а код з `onerror` у тегу `<img>` виконується. Ми перевірили обидва
випадки в Chrome 158 без вікна. На сторінці стояв порожній `<div id="box">`, і скрипт сторінки записав у нього такий
рядок:

Уривок, окремо не запускається:

```js
document.getElementById('box').innerHTML =
  '<script>log("script виконано")<\/script><img src="x" onerror="log(\'onerror виконано\')">'
log('вставлено')
```

Тут `log` — наша функція, яка дописує рядок у текст на сторінці, а сторінку після завантаження ми прочитали з Chrome.
Запис `<\/script>` з косою рискою потрібен лише тому, що цей рядок сам стоїть усередині `<script>` сторінки. Без риски
парсер вирішив би, що скрипт сторінки закінчився тут. На сторінці виявилося таке:

```text
вставлено
onerror виконано
```

Рядка `script виконано` немає, хоча тег `<script>` у документі з'явився. Отже, думка «якщо в рядку немає `<script>`,
він безпечний» хибна. У практиці дня ви самі побачите в браузері захищений випадок: текст на екрані й жодного
діалогу.

## Три способи обійти захист

### `dangerouslySetInnerHTML`

Іноді HTML справді потрібен. Наприклад, текст статті записано у форматі Markdown, де `**слово**` означає жирне слово,
і бібліотека перетворила цей текст на розмітку. Для цього існує проп `dangerouslySetInnerHTML`. Він приймає об'єкт із
полем `__html` і записує значення цього поля у властивість `innerHTML` елемента, тобто саме туди, де браузер розбирає
рядок.

Незручна назва й обгортка з об'єкта потрібні для того, щоб цей запис не можна було написати випадково й легко було
знайти в коді. Рядок замість об'єкта React не прийме, а разом із дітьми цей проп не працює:

Файл `spa/src/lab/f1-d02/dangerous-html.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d02/dangerous-html.test.tsx --disable-console-intercept`:

```tsx
// @ts-nocheck
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

test('неправильні записи dangerouslySetInnerHTML', () => {
  const records = [
    <p dangerouslySetInnerHTML={'<b>a</b>'} />,
    <p dangerouslySetInnerHTML={{ __html: '…' }}>текст</p>,
  ]
  for (const record of records) {
    try {
      render(record)
    } catch (error) {
      console.log((error as Error).message)
    }
  }
})
```

| Запис | Помилка React |
|-------|---------------|
| `<p dangerouslySetInnerHTML={'<b>a</b>'} />` | `` `props.dangerouslySetInnerHTML` must be in the form `{__html: ...}`. `` |
| `<p dangerouslySetInnerHTML={{ __html: '…' }}>текст</p>` | ``Can only set one of `children` or `props.dangerouslySetInnerHTML`.`` |

Документація React вимагає давати цьому пропу лише довірені й очищені дані. **Очищення** (sanitization) означає, що
спеціальна бібліотека розбирає HTML і вилучає небезпечне: обробники на кшталт `onerror` і теги `<script>`. MDN радить
бібліотеку DOMPurify, бо написати таке очищення самому важко. Цієї бібліотеки немає в документації плану, і в
сьогоднішній практиці вона не потрібна: дані користувача показують через `{}`.

### Адреса в `href`

Рядок `javascript:alert(1)` не містить знаків, які треба екранувати, і є правильним значенням атрибута. Екранування
тут не допомагає, бо небезпека виникає пізніше: браузер, перейшовши за такою адресою, виконує написаний там код.

React 19.3 частину таких адрес підміняє сам. Цей код показує посилання з кожною адресою й читає атрибут, який реально
опинився в документі:

Файл `spa/src/lab/f1-d02/href-urls.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d02/href-urls.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

test('адреси в href', () => {
  const urls = [
    'javascript:alert(1)', ' JavaScript:alert(1)', 'java\tscript:alert(1)',
    'data:text/html,<b>x</b>', 'vbscript:x', 'https://a.ua',
  ]
  for (const url of urls) {
    const link = render(<a href={url}>Посилання</a>).container.querySelector('a')!
    console.log(link.getAttribute('href'))
  }
})
```

Ось що опиняється в `href` після показу під jsdom:

| Значення `href` | Що опинилося в атрибуті |
|-----------------|-------------------------|
| `javascript:alert(1)` | `javascript:throw new Error('React has blocked a javascript: URL as a security precaution.')` |
| ` JavaScript:alert(1)`, з пробілом попереду | те саме |
| `java` + табуляція + `script:alert(1)` | те саме |
| `data:text/html,<b>x</b>` | без змін |
| `vbscript:x` | без змін |
| `https://a.ua` | без змін |

Посилання при цьому лишається на сторінці. React не прибрав адресу, а поставив замість неї свій код, який кидає
помилку з поясненням. Під jsdom клацання цього не покаже, бо jsdom переходів не виконує. Тому ми перевірили клацання в
Chrome 158 без вікна: сторінка мала посилання з тим самим атрибутом `href`, який поставив React, і натискала його
методом `click()`. Обробник події `error` на `window` записав таке повідомлення, а сторінка лишилася та сама:

```text
error: Uncaught Error: React has blocked a javascript: URL as a security precaution.
```

Отже, замість чужого коду виконалася лише помилка. Покладатися на цю підміну все одно не можна, бо вона стосується
лише однієї схеми адрес, а в старіших версіях React її немає. Правило плану таке: посилання з даних пропускайте, лише
якщо адреса починається з `http:` або `https:`.

Чому перелічують дозволене, а не заборонене? Запис адреси може бути хитрішим, ніж здається. Ось як читає такі адреси
конструктор `URL`, а властивість `protocol` дає схему, яку він знайшов. Цей код ми запустили в Node і в Chrome 158 без
вікна, і вивід вийшов однаковим:

Файл `drills/f1-d02/url-protocol.js`, запуск `node drills/f1-d02/url-protocol.js`:

```js
for (const url of ['javascript:alert(1)', ' JavaScript:alert(1)', 'java\tscript:alert(1)']) {
  console.log(JSON.stringify(url), new URL(url).protocol)
}
```

```text
"javascript:alert(1)" javascript:
" JavaScript:alert(1)" javascript:
"java\tscript:alert(1)" javascript:
```

Усі три записи означають ту саму схему. Перевірка «рядок не починається з `javascript:`» пропустила б запис із
пробілом і запис із табуляцією, а список дозволеного їх не пропустить. Є ще одна межа, яку перевіряє практика:
дивитися треба саме на початок рядка, бо слово `http` може стояти й усередині шкідливої адреси.

### Розгортання об'єкта з даних

Запис `{...data}` у тегу передає всі поля об'єкта як пропси (див. лекцію «Компоненти й модулі», розділ «Файли:
компонент у своєму модулі», де так передано об'єкт `wind`). Докладно про нього розповість день 3. Якщо об'єкт прийшов
ззовні, серед його полів може бути будь-що:

Файл `spa/src/lab/f1-d02/spread-data.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d02/spread-data.test.tsx --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
import { renderToStaticMarkup } from 'react-dom/server'
import { test } from 'vitest'

test('розгортання даних у тег', () => {
  const data = JSON.parse('{"title":"Кава","dangerouslySetInnerHTML":{"__html":"<img src=x onerror=alert(1)>"}}')
  console.log(renderToStaticMarkup(<div {...data} />))
})
```

```text
<div title="Кава"><img src=x onerror=alert(1)></div>
```

Тому чужий об'єкт не розгортають у тег HTML, а передають окремі поля, які вам потрібні. `tsc` тут мовчить, бо
`JSON.parse` повертає тип `any`, який вимикає перевірку типів (див. лекцію «TypeScript: основи», розділ «`any`,
`unknown` і `as`: що робити з даними ззовні»).

Сам по собі об'єкт із даних елементом не стане. Елемент має поле `$$typeof`, значенням якого є символ, тобто особливе
просте значення з лекції «Значення й посилання», розділ «Два види значень». Формат JSON передати символ не може: у
ньому є лише рядки, числа, логічні значення, `null`, масиви й об'єкти. Спробуємо показати об'єкт, який прийшов як JSON
і схожий на елемент:

Файл `spa/src/lab/f1-d02/fake-element.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f1-d02/fake-element.test.tsx --disable-console-intercept`:

```tsx
// @ts-nocheck
// @vitest-environment jsdom
import { render } from '@testing-library/react'
import { test } from 'vitest'

test('дані з JSON, схожі на елемент', () => {
  console.log(typeof (<img />).$$typeof) // поле справжнього елемента
  const fake = JSON.parse('{"type":"img","props":{"src":"x"}}')
  try {
    render(<p>{fake}</p>)
  } catch (error) {
    console.log((error as Error).message)
  }
})
```

```text
symbol
Objects are not valid as a React child (found: object with keys {type, props}). If you meant to render a collection of children, use an array instead.
```

Перший рядок виводу показує, що поле `$$typeof` у справжнього елемента є символом. Другий рядок показує вже знайому
помилку: об'єкт `{ type: 'img', props: {…} }` React елементом не вважає. Отже, у фігурних дужках об'єкт із даних тегом
не стане.

## Розмітка після `return`

Цю помилку вже показав розбір читання дня «Компоненти й модулі», розділ «Defining a component»: якщо після `return`
стоїть кінець рядка, JavaScript сам ставить там крапку з комою, і функція повертає `undefined`. Сьогодні вона важлива,
бо розмітка стає довшою. Розмітка нижче `return` стає виразом, до якого виконання ніколи не дійде. Ось такий компонент
у файлі цілком, а за ним запуск тесту й запуск `tsc`:

Файл `spa/src/lab/f1-d02/menu.test.tsx`:

```tsx
// @vitest-environment jsdom
// файл src/lab/f1-d02/menu.test.tsx
import { render } from '@testing-library/react'
import { test } from 'vitest'

function Menu() {
  return // тут JavaScript сам ставить крапку з комою
  (
    <p>Кава</p>
  )
}

test('return і розмітка на різних рядках', () => {
  const { container } = render(<Menu />)
  console.log('у документі:', JSON.stringify(container.innerHTML))
})
```

```text
$ npx vitest run src/lab/f1-d02/menu.test.tsx --disable-console-intercept
у документі: ""

$ npx tsc -p tsconfig.app.json
src/lab/f1-d02/menu.test.tsx(14,33): error TS2786: 'Menu' cannot be used as a JSX component.
  Its type '() => void' is not a valid JSX element type.
    Type '() => void' is not assignable to type '(props: any) => ReactNode | Promise<ReactNode>'.
      Type 'void' is not assignable to type 'ReactNode | Promise<ReactNode>'.

$ npx tsc -p tsconfig.app.json --allowUnreachableCode false
src/lab/f1-d02/menu.test.tsx(8,3): error TS7027: Unreachable code detected.
src/lab/f1-d02/menu.test.tsx(14,33): error TS2786: 'Menu' cannot be used as a JSX component.
  Its type '() => void' is not a valid JSX element type.
    Type '() => void' is not assignable to type '(props: any) => ReactNode | Promise<ReactNode>'.
      Type 'void' is not assignable to type 'ReactNode | Promise<ReactNode>'.
```

Компілятор JSX цей код приймає, бо він правильний для мови. React теж мовчить і нічого не показує: у виводі тесту
документ порожній. Помилку знаходить `tsc` на рядку, де компонент ужито: `TS2786: … cannot be used as a JSX
component`. Він бачить, що функція `Menu` нічого не повертає, тобто її тип `() => void`, а компонент мусить повернути
те, що React уміє показати. Розмітку нижче `return` називають **недосяжним кодом**, бо виконання до неї ніколи не
дійде. За документацією TypeScript, про недосяжний код за замовчуванням лише підказує редактор, а `tsc` помилки не
видає, тому на самому рядку з розміткою він мовчить. Налаштування `allowUnreachableCode: false`, яке в другій команді
стоїть прапорцем, вмикає таку помилку: `TS7027: Unreachable code detected`. Правило просте: відкривна дужка стоїть на
одному рядку з `return`.

Файл `menu.test.tsx` потрібен лише для цих запусків, а помилка в ньому навмисна. Перевірка практики дня, команда
`npx tsc --noEmit -p tsconfig.app.json`, читає всю теку `spa/src` і мусить не надрукувати нічого. Тому після запусків
допишіть першим рядком цього файла коментар `// @ts-nocheck`, як у файлі `attribute-names.test.tsx` вище. Тоді `tsc`
цей файл пропускає, а тест і далі запускається й друкує той самий порожній документ.

## Хто яку помилку ловить

Таблиця нижче зібрана з окремих запусків, і кожен запуск можна повторити. Стовпець «Компілятор JSX» дає файл
`compile-error.mjs`, якщо підставити запис у рядок `source`. Стовпець «`tsc`» дає маленький файл із тим самим записом.
Ось такий файл для запису з `class`:

Файл `spa/src/lab/f1-d02/case.tsx`:

```tsx
// файл src/lab/f1-d02/case.tsx. Слово export потрібне, щоб tsc не скаржився на невжиту змінну.
export const bad = <p class="a" />
```

```text
$ npx tsc -p tsconfig.app.json
src/lab/f1-d02/case.tsx(2,23): error TS2322: Type '{ class: string; }' is not assignable to type 'DetailedHTMLProps<HTMLAttributes<HTMLParagraphElement>, HTMLParagraphElement>'.
  Property 'class' does not exist on type 'DetailedHTMLProps<HTMLAttributes<HTMLParagraphElement>, HTMLParagraphElement>'. Did you mean 'className'?
```

Запис `TS2322` є кодом помилки, і такі коди стоять у стовпці `tsc`. Другий рядок виводу навіть підказує правильну
назву. Стовпець «React під час роботи» ви вже бачили в прикладах вище. Коли закінчите досліди з файлом `case.tsx`,
допишіть першим рядком і в ньому коментар `// @ts-nocheck`, з тієї самої причини, що й у `menu.test.tsx`.

| Помилка | Компілятор JSX | `tsc` | React під час роботи |
|---------|----------------|-------|----------------------|
| два сусідні теги без обгортки | `Adjacent JSX elements…` | `TS2657` | до запуску не дійде |
| незакритий `<img>` у `<p><img src="x"></p>` | `Expected corresponding JSX closing tag…` | `TS17008` | до запуску не дійде |
| `if` у фігурних дужках | `Unexpected token` | `TS1109` | до запуску не дійде |
| `<p class="a" />` | пропускає | `TS2322` | попередження, сторінка працює |
| `<p style="color: red" />` | пропускає | `TS2559` | помилка, компонент не показано |
| `<p>{{ name: 'Кава' }}</p>` | пропускає | `TS2353` | помилка, компонент не показано |
| `return` і розмітка на різних рядках | пропускає | `TS2786` на місці вживання | мовчить, порожньо на екрані |
| `<a href="javascript:…">` | пропускає | мовчить | підміняє адресу, посилання лишається |
| `dangerouslySetInnerHTML` з даними | пропускає | мовчить | виконує те, що сказано |

Рядки про `javascript:` і `dangerouslySetInnerHTML` важливі. Жоден автоматичний інструмент не знає, чи можна довіряти
вашим даним, тому захист у цих випадках пишете ви самі й перевіряєте прикладами.

## Рецепт: приклад на кожну гілку

Кроки рецепта з книжки How to Design Programs для компонента розібрала лекція «Компоненти й модулі», розділ «Рецепт:
компонент проєктують як функцію». Сьогодні вони не змінюються, але в тілі компонента з'являються умови. Кожна умова
може піти двома шляхами, і такий шлях називають **гілкою**: частина розмітки або є, або її немає. Тому прикладів
потрібно щонайменше два, по одному на кожну гілку.

Перед прикладом потрібні два запити з Testing Library. Запит `getByRole('link')` шукає на сторінці посилання і кидає
помилку, якщо посилання немає. Запит `queryByRole('link')` шукає те саме, але, не знайшовши, повертає `null`. Тому
для гілки «посилання немає» беруть `queryByRole`. Докладно їхню різницю пояснює розбір читання дня 1 цієї фази, розділ
«`Types of Queries`». Ось файл `src/lab/f1-d02/cafe.test.tsx`, у якому поки стоїть заглушка й лише один приклад:

Файл `spa/src/lab/f1-d02/cafe.test.tsx`:

```tsx
// @vitest-environment jsdom
import { render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'

type Cafe = { name: string; site: string }

// Показує назву кав'ярні й посилання на її сайт, якщо сайт відомий.
function CafeLink({ cafe }: { cafe: Cafe }) {
  // Є: cafe.name, cafe.site.
  return null
}

test('CafeLink: без сайту посилання немає', () => {
  render(<CafeLink cafe={{ name: 'Зерно', site: '' }} />)
  expect(screen.queryByRole('link')).toBeNull()
})
```

```text
$ npx vitest run src/lab/f1-d02/cafe.test.tsx
      Tests  1 passed (1)
```

Тут друку немає, тому прапорець `--disable-console-intercept` не потрібен, а з виводу Vitest ми лишили рядок підсумку.
Цей приклад проходить уже на заглушці `return null`, бо на порожній сторінці посилання справді немає. Приклад не
збрехав, але він нічого не доводить, доки поруч немає прикладу для другої гілки, у якій посилання має бути. Так само
звичайна функція із заглушкою `return false` проходить приклади, які чекають `false`. Тому в заготовці дня частина
перевірок зелена ще до того, як ви щось написали, і це не ознака готовності.

У заглушці параметр `cafe` ніде не прочитано, тому `tsc` на цей файл скаржиться: `TS6133: 'cafe' is declared but its
value is never read`. Перевірка практики дня `npx tsc --noEmit -p tsconfig.app.json` мусить не надрукувати нічого,
тому після запуску допишіть першим рядком і цього файла коментар `// @ts-nocheck`, як у `menu.test.tsx`.

## Типові хибні уявлення

**«JSX — це HTML усередині JavaScript».** Це запис викликів функцій, який лише схожий на HTML. Тому HTML не можна
вставити без змін, і тому `<div />` у JSX означає порожній `<div>`, а в HTML — незакритий.

**«Якщо в рядку є теги, через `{}` вони стануть розміткою».** Значення зі `{}` лягає в проп `children`. Рядок у цьому
пропі React записує як текст, і парсер HTML його не читає.

**«React вирізає небезпечне з рядка».** React нічого не вирізає. Рядок показано знак у знак, разом із `<b>` і `<img>`.

**«Рядок стає текстом ще під час збірки».** Компілятор передає змінну як є і значення рядка не бачить. Рядок стає
текстом під час показу.

**«Немає `<script>`, отже безпечно».** Тег `<script>`, вставлений через `innerHTML`, якраз не виконується, а `onerror`
виконується, і це ми бачили в Chrome. За MDN, способів запустити код через HTML багато.

**«React блокує `javascript:`, отже перевірка зайва».** Він блокує одну схему, а посилання лишає на сторінці. Адреси
`data:` проходять без змін.

**«`style` рядком просто не застосується».** Такий запис зупиняє показ компонента помилкою.

## Як це проявиться далі в React

- **День 3, пропси й умовний рендер.** Поле `children`, яке ви сьогодні бачили у виводі компілятора, стане вашим
  інструментом, а записи `{...props}` і `&&` з числом отримають окремий розбір.
- **День 4, списки й ключі.** Масив у дужках уже працює, але React просить ключ: `Each child in a list should have a
  unique "key" prop`. Третій аргумент виклику `jsx` якраз і є цим ключем.
- **День 6, TypeScript у React.** Помилки `tsc` із цієї лекції стануть зрозумілішими, коли ви побачите типи пропсів
  тегів HTML і тип `ReactNode`.
- **День 7, події й стан.** Запис `onClick` отримає функцію, а поле вводу отримає `onChange` замість `readOnly`.

## Перевірте себе

**1. Запис `<li className="drink">{name}</li>` компілюється в який виклик і що він повертає?**

<details><summary>Відповідь</summary>

У виклик `_jsx("li", { className: "drink", children: name })`. Він повертає елемент, тобто простий об'єкт із полями
`type` і `props`. Вузла DOM у цю мить ще немає.

</details>

**2. Чому `if` у фігурних дужках не компілюється, а тернарний оператор компілюється?**

<details><summary>Відповідь</summary>

Вміст дужок стає значенням поля об'єкта або елементом масиву, тому там може стояти лише вираз, тобто запис, який дає
значення. Оператор `if` є інструкцією й значення не дає, а тернарний оператор значення дає.

</details>

**3. Для змінних `a = 'Чорна'` і `b = 'кава'` записи `{a}` і `{b}` стоять на двох сусідніх рядках коду. Що побачить
людина?**

<details><summary>Відповідь</summary>

`Чорнакава`. Між `{a}` і `{b}` стоять лише кінець рядка й відступ. Компілятор прибирає з такого тексту відступ, і від
нього нічого не лишається, тому цей текст викинуто, і пробілу між дітьми немає. Пробіл дає запис `{a} {b}` на одному
рядку або окремий вираз `{' '}`.

</details>

**4. Що покаже `<p>{value}</p>` для значень `0`, `false` і `{ a: 1 }`?**

<details><summary>Відповідь</summary>

Для `0` покаже `0`. Для `false` покаже порожній абзац. Для об'єкта React кине помилку `Objects are not valid as a
React child`.

</details>

**5. Рядок `<b>Сашко</b>` вставлено через `{}`. Чому в браузерному DOM React нічого не замінює на `&lt;`, а запис
`&lt;` при цьому можна побачити у властивості `innerHTML`?**

<details><summary>Відповідь</summary>

React записує рядок як текстовий вузол, і парсер HTML у цьому не бере участі. Властивість `innerHTML` на запит читання
перетворює дерево назад на HTML, і саме вона записує знак `<` у тексті як `&lt;`.

</details>

**6. Чому екранування не рятує від `href={site}`, де `site` дорівнює `javascript:alert(1)`?**

<details><summary>Відповідь</summary>

У цьому рядку немає особливих для HTML знаків, тому він є правильним значенням атрибута. Небезпека виникає, коли
браузер переходить за такою адресою й виконує код. Тому адресу перевіряють окремо, пропускаючи лише дозволені схеми.

</details>

**7. Приклад перевіряє `queryByRole('link')` на `null` і проходить на заглушці `return null`. Що це означає?**

<details><summary>Відповідь</summary>

На порожній сторінці посилання справді немає, тому цей приклад сам по собі нічого не доводить. Він набуває сенсу лише
поруч із прикладом, де посилання має бути й перевіряється запитом `getByRole`.

</details>

## Словничок лекції

| Слово | Що означає |
|-------|------------|
| JSX | запис розмітки всередині JavaScript, який компілятор перетворює на виклики функцій |
| компілятор | програма, яка перетворює текст програми на інший текст ще до запуску |
| `children` | проп, у якому лежить усе, що вкладено між тегами |
| фрагмент | запис `<>…</>`, який об'єднує елементи в один і в документі нічого не лишає |
| вираз | запис, який дає значення |
| інструкція | запис, який щось робить і значення не дає, наприклад `if` |
| camelCase | запис назви з кількох слів разом, де кожне слово, крім першого, починається з великої літери: `readOnly` |
| сутність HTML | запис від `&` до `;`, який позначає один знак, наприклад `&lt;` для `<` |
| екранування | заміна особливих знаків так, щоб парсер HTML прочитав їх як текст |
| XSS | атака, у якій чужий код потрапляє на сторінку через дані й виконується як частина сайту |
| очищення | вилучення небезпечного з рядка HTML спеціальною бібліотекою |

## Що читати далі

- [Розбір читання до цього дня](../reading/f1-d02-reading.md): що саме написано в матеріалах дня й де що шукати.
- Introducing the New JSX Transform: стаття команди React про те, чому компілятор тепер сам додає імпорт.
- Cross-site scripting (XSS): стаття MDN про атаку й захист від неї.
- Automatic Semicolon Insertion: розділ стандарту ECMAScript про правило, яке обриває `return`.

---

Лекцію написано для цього плану. Вона спирається на документацію React, блог React, сторінки MDN, стандарт ECMAScript,
документацію TypeScript і Vite та переказує рецепт із книжки How to Design Programs. Усе переказано своїми словами, а
права на ці тексти належать їхнім авторам.
