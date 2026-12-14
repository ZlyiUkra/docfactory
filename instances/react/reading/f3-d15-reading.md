# Розбір читання. Фаза 3, день 15. Доступність

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні чотири групи матеріалів. Довідник React: сторінки `useId` і `Common components (e.g. <div>)`.
Навчальні тексти: розділ `Accessibility` MDN і модулі `Keyboard focus` та `JavaScript` курсу `Learn Accessibility` від
web.dev. Документи W3C і WAI: розділ 3 документа `ARIA in HTML`, сторінки `Developing a Keyboard Interface` і
`Providing Accessible Names and Descriptions` посібника WAI-ARIA Authoring Practices і розділ `2 Operable` WCAG 2.2.
Документація готових компонентів: сторінки `Accessibility` бібліотек Radix Primitives і React Aria.

Читайте в такому порядку: спершу лекцію, потім `useId` з цим розбором, потім MDN, потім web.dev, потім документи W3C і
WAI, а Radix і React Aria наостанок. `useId` і `Common components` займають 10 хвилин, MDN 10, web.dev 15, документи
W3C і WAI 25, Radix і React Aria 5.

Сервер `react-docs` тримає довідник React 19.3. Сервер `mdn-docs` тримає MDN, `webdev-docs` — web.dev,
`webstandards-docs` — специфікації W3C, WCAG 2.2 з поясненнями й техніками і посібник WAI-ARIA Authoring Practices,
`shadcn-docs` — документацію shadcn/ui, Radix Primitives, Base UI і React Aria. Розширення axe DevTools і бібліотеки
axe-core серед серверів плану немає: про них розбір і лекція кажуть лише те, що показали наші запуски. Запускали ми
приклади зі сторінки `useId` і зі сторінки MDN `HTML: A good basis for accessibility`: їхній вивід стоїть у тих
розділах. Твердження, біля яких стоять слова «наш запуск»,
перевірено в React 19.3.1, Vitest 5.1.0 із середовищем jsdom і axe-core 4.14.1. Документація React поширюється за
ліцензією CC BY 4.0, а код прикладів MDN — за ліцензією CC0, тому приклади наведено дослівно.

## React: `useId`

**Де читати:** [react.dev/reference/react/useId](https://react.dev/reference/react/useId).

**Що це за текст.** Довідкова сторінка хука, що генерує унікальні ідентифікатори.

**Якщо часу мало,** прочитайте вступ і `Generating unique IDs for accessibility attributes`.

Вступ одним реченням: `useId` — хук для генерації унікальних ідентифікаторів, які передають атрибутам доступності.
Розділ `Generating unique IDs for accessibility attributes` спершу показує звичайний HTML: поле пароля з
`aria-describedby="password-hint"` і абзац з `id="password-hint"`. Потім пояснює, чому так не можна в React: компонент
можуть показати на сторінці кілька разів, а ідентифікатори мають бути унікальними. І показує той самий компонент з
`useId`, разом із застосунком, що показує його двічі.

Ми запустили цей приклад дослівно. Код сторінки лежить у файлі `src/lab/f3-d15/docs/password/App.jsx`; тесту сторінка
не дає, тож ми дописали свій, який для кожного поля друкує ідентифікатор опису й текст опису, а потім запускає axe.

Файл `spa/src/lab/f3-d15/docs/password/App.jsx`:

```jsx
import { useId } from 'react';

function PasswordField() {
  const passwordHintId = useId();
  return (
    <>
      <label>
        Password:
        <input
          type="password"
          aria-describedby={passwordHintId}
        />
      </label>
      <p id={passwordHintId}>
        The password should contain at least 18 characters
      </p>
    </>
  );
}

export default function App() {
  return (
    <>
      <h2>Choose password</h2>
      <PasswordField />
      <h2>Confirm password</h2>
      <PasswordField />
    </>
  );
}
```

Файл `spa/src/lab/f3-d15/docs/password/password.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d15/docs/password/password.test.jsx --reporter=verbose --disable-console-intercept`:

```jsx
// Наш тест до прикладу зі сторінки useId: два поля пароля, у кожного свій опис.
import { render, screen } from "@testing-library/react";
import axe from "axe-core";
import { expect, test } from "vitest";
import App from "./App";

test("два PasswordField на одній сторінці", async () => {
  const { container } = render(<App />);
  const inputs = screen.getAllByLabelText("Password:");
  for (const input of inputs) {
    const id = input.getAttribute("aria-describedby");
    console.log(`aria-describedby="${id}" → опис «${document.getElementById(id).textContent}»`);
    expect(input).toHaveAccessibleDescription("The password should contain at least 18 characters");
  }
  const result = await axe.run(container, { rules: { "color-contrast": { enabled: false } } });
  console.log("axe: проблем", result.violations.length, result.violations.map((v) => v.id));
});
```

```text
$ npx vitest run src/lab/f3-d15/docs/password/password.test.jsx --reporter=verbose --disable-console-intercept
aria-describedby="_r_0_" → опис «The password should contain at least 18 characters»
aria-describedby="_r_1_" → опис «The password should contain at least 18 characters»
axe: проблем 0 []
 ✓ src/lab/f3-d15/docs/password/password.test.jsx > два PasswordField на одній сторінці
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Наш запуск показав два різні ідентифікатори, `_r_0_` і `_r_1_`, і в кожного поля свій опис. Перевірка
`toHaveAccessibleDescription` пройшла для обох, а axe не знайшов проблем. Ще дві подробиці з прикладу. Поле лежить
усередині `<label>`, тож назву «Password:» воно отримує без ідентифікатора, як у блоці теорії «Підпис-обгортка без
`id`». А `useId` знадобився для опису, бо `aria-describedby` посилається на інший елемент.

Під прикладом стоїть застереження: з рендером на сервері `useId` вимагає однакового дерева компонентів на сервері й у
браузері. Нижче на сторінці стоїть розділ `Why is useId better than an incrementing counter?`, а в розділі `Caveats`
довідки — порада не брати `useId` для ключів у списку.

**Навіщо це вам.** Форма сигналу в практиці бере ідентифікатори для підписів і помилки з `useId`.

## React: `Common components (e.g. <div>)`

**Де читати:**
[react.dev/reference/react-dom/components/common](https://react.dev/reference/react-dom/components/common).

**Що це за текст.** Перелік пропсів, які мають усі вбудовані елементи браузера в React.

**Якщо часу мало,** знайдіть у розділі `Props` рядки `aria-*` і `role`.

Рядок `aria-*` каже, що атрибути ARIA задають інформацію для дерева доступності і що в React їхні назви точно такі
самі, як у HTML: `aria-label`, `aria-describedby`, `aria-pressed`, з дефісом, а не в записі `ariaLabel`. Рядок `role`
каже, що цей пропс явно задає роль елемента для допоміжних технологій. Більше нічого про них сторінка не пише: як ними
користуватися правильно, пояснюють документи W3C нижче.

**Навіщо це вам.** Зірочка в практиці має `aria-label` і `aria-pressed`, записані саме так.

## MDN: `Accessibility`

**Де читати:**
[developer.mozilla.org/en-US/docs/Learn_web_development/Core/Accessibility](https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Accessibility),
сторінки `What is accessibility?` і `HTML: A good basis for accessibility`.

**Що це за текст.** Навчальний модуль MDN про доступність, з якого варто почати.

**Якщо часу мало,** прочитайте розділ `So what is accessibility?` першої сторінки і `Use semantic UI controls where
possible` другої.

Перша сторінка визначає доступність як практику робити сайти придатними для якомога більшої кількості людей і нагадує,
що вона допомагає не лише людям з інвалідністю, а й людям з мобільними пристроями чи з повільною мережею. Далі вона
пояснює, що доступний сайт — правильна річ, у деяких країнах вимога закону, а семантичний HTML ще й допомагає
пошуковим системам.

Друга сторінка — найближча до практики. Розділ `Use semantic UI controls where possible` радить ставити посилання,
кнопки, елементи форм і підписи `<label>` там, де вони потрібні, і показує «кнопки» з `<div>`. Сторінка пише, що з
ними одразу втрачається доступність з клавіатури, яку дав би `<button>`, і стилі кнопки за замовчуванням. А в
рідкісному випадку, коли без іншого елемента не обійтися, треба дати роль `button` і самому написати всю поведінку
кнопки, разом із клавіатурою. Один із неправильних варіантів практики показує, що буває, коли написано лише роль і
`tabIndex`.

Підрозділ `Building keyboard accessibility back in` показує, скільки роботи це забирає. Три «кнопки» з `<div>`
отримують `tabindex="0"`, щоб стати в порядок Tab, і `role="button"`, щоб екранний читач знав, що це кнопки. А щоб
їх можна було натиснути клавішею Enter, сторінка додає обробник `document.onkeydown`, який на Enter клацає елемент у
фокусі. Ми запустили розмітку й обробник дослівно, кожен у своєму файлі. На сторінці кожна «кнопка» показує своє
повідомлення `data-message`; наш тест замість цього записує повідомлення в масив, а потім проходить кнопки клавішею
Tab, тисне Enter і пробіл і запускає axe.

Файл `spa/src/lab/f3-d15/docs/fake-buttons/fake-buttons.html`:

```html
<div data-message="This is from the first button" tabindex="0" role="button">
  Click me!
</div>
<div data-message="This is from the second button" tabindex="0" role="button">
  Click me too!
</div>
<div data-message="This is from the third button" tabindex="0" role="button">
  And me!
</div>
```

Файл `spa/src/lab/f3-d15/docs/fake-buttons/enter-key.js`:

```js
document.onkeydown = (e) => {
  // The Enter/Return key
  if (e.key === "Enter") {
    document.activeElement.click();
  }
};
```

Файл `spa/src/lab/f3-d15/docs/fake-buttons/fake-buttons.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d15/docs/fake-buttons/fake-buttons.test.jsx --reporter=verbose --disable-console-intercept`:

```jsx
// Приклад із розділу «Building keyboard accessibility back in» сторінки MDN «HTML: A good basis for accessibility»:
// розмітка трьох несправжніх кнопок і обробник клавіші Enter лежать у файлах fake-buttons.html і enter-key.js
// дослівно. Обробник клацання, який на сторінці показує повідомлення, тут записує data-message у масив. Тест
// проходить кнопки клавішею Tab, тисне Enter і пробіл, а потім запускає axe.
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import axe from "axe-core";
import { test } from "vitest";
import html from "./fake-buttons.html?raw";
import "./enter-key.js";

test("несправжні кнопки з tabindex і role", async () => {
  const user = userEvent.setup();
  const { container } = render(<div dangerouslySetInnerHTML={{ __html: html }} />);
  const clicks = [];
  for (const div of container.querySelectorAll("[data-message]")) {
    div.addEventListener("click", () => clicks.push(div.dataset.message));
  }

  await user.tab();
  console.log("після Tab фокус на:", document.activeElement.textContent.trim());
  await user.keyboard("{Enter}");
  console.log("Enter дав клацань:", clicks.length, clicks);

  await user.tab();
  console.log("після другого Tab фокус на:", document.activeElement.textContent.trim());
  await user.keyboard(" ");
  console.log("пробіл дав нових клацань:", clicks.length - 1);

  console.log("кнопок за роллю:", screen.getAllByRole("button").map((b) => b.textContent.trim()));
  // Контраст кольорів jsdom порахувати не може, тож це правило вимкнено, як у лекції.
  const result = await axe.run(container, { rules: { "color-contrast": { enabled: false } } });
  console.log("axe: проблем", result.violations.length);
});
```

```text
$ npx vitest run src/lab/f3-d15/docs/fake-buttons/fake-buttons.test.jsx --reporter=verbose --disable-console-intercept
після Tab фокус на: Click me!
Enter дав клацань: 1 [ 'This is from the first button' ]
після другого Tab фокус на: Click me too!
пробіл дав нових клацань: 0
кнопок за роллю: [ 'Click me!', 'Click me too!', 'And me!' ]
axe: проблем 0
 ✓ src/lab/f3-d15/docs/fake-buttons/fake-buttons.test.jsx > несправжні кнопки з tabindex і role
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Tab дійшов до першої «кнопки», і Enter її натиснув: `tabindex` і обробник працюють. Пробіл на другій «кнопці» не дав
нічого, хоча справжню кнопку натискають і пробілом: обробник сторінки знає лише Enter. Сама сторінка під прикладом
пише, що так повертати поведінку — зайвий клопіт, і проблем однаково лишиться багато. Наш запуск показав одну з них, а
axe не знайшов жодної: роль `button` і текст на місці, а того, що пробіл не працює, він перевірити не може. Тест
імпортує розмітку із запитом `?raw`: так Vite віддає вміст файла рядком, а `dangerouslySetInnerHTML` вставляє цей
рядок у сторінку як HTML.

**Навіщо це вам.** Це пастка дня, сформульована словами MDN.

## web.dev: `Keyboard focus` і `JavaScript`

**Де читати:** [web.dev/learn/accessibility/focus](https://web.dev/learn/accessibility/focus) і
[web.dev/learn/accessibility/javascript](https://web.dev/learn/accessibility/javascript).

**Що це за текст.** Два модулі курсу `Learn Accessibility`: про фокус у HTML і CSS і про керування фокусом із
JavaScript.

**Якщо часу мало,** прочитайте вступ і `Focus order` першого модуля і `Focus management › Page level` другого.

Вступ першого модуля перелічує, хто ходить сайтом клавіатурою, і визначає фокус як елемент, що зараз отримує введення
з клавіатури. Розділ `Focus order` вимагає, щоб порядок фокуса був логічним, зрозумілим і збігався з порядком на
екрані, і пояснює, що за замовчуванням у ньому стоять елементи, які отримують фокус самі.

Примітка в кінці розділу `Focus order` каже, що Tab переводить фокус «вгору» розміткою, а Shift+Tab «вниз». Наші
досліди в jsdom і в Chrome показали зворотне: Tab іде від першого елемента розмітки до наступних, тобто вниз. Лекція
згадує це в розділі «Порядок фокуса».

Розділ `Focus management › Page level` другого модуля пише, що в SPA, де сторінка не перезавантажується, команда сама
вирішує, куди йде фокус після переходу, і пропонує три способи: головний контейнер з оголошенням `aria-live`,
посилання «перейти до головного вмісту» або заголовок нової сторінки. Практика робить третє.

**Навіщо це вам.** Хук `useRouteFocus` у практиці переносить фокус на заголовок після переходу.

## W3C і WAI: ARIA, клавіатура, назви, WCAG

**Де читати:** [w3.org/TR/html-aria](https://www.w3.org/TR/html-aria/), розділ 3;
[w3.org/WAI/ARIA/apg/practices/keyboard-interface](https://www.w3.org/WAI/ARIA/apg/practices/keyboard-interface/);
[w3.org/WAI/ARIA/apg/practices/names-and-descriptions](https://www.w3.org/WAI/ARIA/apg/practices/names-and-descriptions/);
[w3.org/TR/WCAG22](https://www.w3.org/TR/WCAG22/), розділ `2 Operable`.

**Що це за текст.** Чотири документи W3C: як не зашкодити ARIA, як має працювати клавіатура, як давати назви й описи і
які вимоги ставить стандарт.

**Якщо часу мало,** прочитайте `3.2 Avoid specifying redundant roles` документа `ARIA in HTML`, `Discernible and
Predictable Keyboard Focus` і `Focusability of disabled controls` другого документа, вступ третього і критерії 2.1.1,
2.4.3 і 2.4.7 четвертого.

Розділ 3 документа `ARIA in HTML` показує три види шкоди. `3.2` — зайві ролі, які елемент і так має, як `<button
role="button">`. `3.4` — абстрактні ролі, не призначені для авторів, і роль `generic` замість `<div>`. `3.5` — ARIA не
змінює правил HTML: `<div role="link">` усередині `<p>` браузер винесе з абзацу.

`Developing a Keyboard Interface` у розділі `Discernible and Predictable Keyboard Focus` пояснює, навіщо рамка фокуса:
людина з клавіатурою тисне клавішу й дивиться, що зрушило. Розділ `Focusability of disabled controls` пояснює вибір
між `disabled` і `aria-disabled`: перший прибирає кнопку з порядку Tab, і це економить натискання, але людина з
екранним читачем знаходить елементи саме рухом фокуса і може не дізнатися про кнопку взагалі.

`Providing Accessible Names and Descriptions` у вступі називає назви й описи одним із найважливіших обов'язків автора
і перелічує способи: текст усередині, `aria-label`, `aria-labelledby`, `<label>`, `<legend>`, `<caption>`, а запасними
— `title` і `placeholder`. Описи — через `aria-describedby`.

`WCAG 2.2: 2 Operable` формулює вимоги. Настанова 2.1: уся функціональність доступна з клавіатури. Критерій 2.1.1,
рівень A: кожну дію можна виконати з клавіатури без вимог до часу натискань. Критерій 2.4.3, рівень A: порядок фокуса
зберігає зміст і роботу сторінки. Критерій 2.4.7, рівень AA: є режим, у якому рамку фокуса видно. Техніка C45 до нього
пояснює `:focus-visible`.

**Навіщо це вам.** Кожна правка практики відповідає одному з цих пунктів, і приховані перевірки перевіряють саме їх.

## Radix Primitives і React Aria: `Accessibility`

**Де читати:**
[radix-ui.com/primitives/docs/overview/accessibility](https://www.radix-ui.com/primitives/docs/overview/accessibility)
і
[react-spectrum.adobe.com/react-aria/accessibility.html](https://react-spectrum.adobe.com/react-aria/accessibility.html).

**Що це за текст.** Короткі сторінки про те, що бібліотеки готових компонентів беруть на себе.

**Якщо часу мало,** прочитайте перші абзаци обох.

Radix пише, що його компоненти йдуть за посібником WAI-ARIA Authoring Practices, перевірені в сучасних браузерах і з
поширеними допоміжними технологіями, і беруть на себе атрибути `aria` і `role`, керування фокусом і клавіатуру. React
Aria обіцяє доступність «з коробки», разом із підтримкою екранних читачів і клавіатури.

**Навіщо це вам.** Для діалогів, меню й вкладок, яких немає в HTML, беруть готові компоненти, а не пишуть ARIA самі.

## Запитання для перевірки

**1. Чому, за сторінкою `useId`, сталий ідентифікатор у компоненті — погана практика?**

<details><summary>Відповідь</summary>

Компонент можуть показати на сторінці кілька разів, а ідентифікатори мають бути унікальними. `useId` дає кожному
екземпляру свій.

</details>

**2. Як у React записують атрибут `aria-label`, за сторінкою `Common components`?**

<details><summary>Відповідь</summary>

Так само, як у HTML, з дефісом: назви атрибутів ARIA в React точно такі самі.

</details>

**3. Що, за MDN, втрачається, коли кнопку роблять із `<div>`?**

<details><summary>Відповідь</summary>

Доступність з клавіатури, яку дав би `<button>`, і стилі кнопки за замовчуванням. Якщо без іншого елемента не
обійтися, треба дати роль `button` і самому написати всю поведінку кнопки, разом із клавіатурою.

</details>

**4. Які три способи керувати фокусом після переходу в SPA пропонує web.dev?**

<details><summary>Відповідь</summary>

Перевести фокус на головний контейнер з оголошенням `aria-live`, на посилання «перейти до головного вмісту» або на
заголовок нової сторінки.

</details>

**5. Що вимагають критерії WCAG 2.1.1, 2.4.3 і 2.4.7?**

<details><summary>Відповідь</summary>

2.1.1: кожну дію можна виконати з клавіатури. 2.4.3: порядок фокуса зберігає зміст і роботу сторінки. 2.4.7: є режим,
у якому рамку фокуса видно.

</details>

**6. Що бібліотеки на кшталт Radix беруть на себе, за їхньою сторінкою `Accessibility`?**

<details><summary>Відповідь</summary>

Атрибути `aria` і `role`, керування фокусом і клавіатурну навігацію, за посібником WAI-ARIA Authoring Practices.

</details>
