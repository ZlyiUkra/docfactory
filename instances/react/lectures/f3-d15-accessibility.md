# Лекція. Фаза 3, день 15. Доступність

Три попередні дні тести шукали кнопки за роллю й назвою, і щоразу лекції казали: так елемент знаходить людина з
екранним читачем. Сьогодні ця людина стає головною. **Доступність** — це властивість інтерфейсу, якою можуть
користуватися всі: людина, що не бачить екрана, людина, що не може тримати мишу, людина з тимчасово зламаною рукою,
людина на телефоні з яскравим сонцем на екрані. План дня називає інтерфейс, яким не користуються з клавіатури чи з
екранним читачем, бракованим. Сьогодні ви пройдете застосунок без миші, порахуєте проблеми автоматичним інструментом і
побачите, що він знаходить, а чого не знаходить. Скільки займає кожна частина, сказано в розділі «Як читати цю
лекцію».

Числа й вивід у лекції отримано на React 19.3.1, React Router 8.5.3, axe-core 4.14.1, Vitest 5.1.0 із середовищем
jsdom 31.0.0, user-event 14.6.8 і Node 24.22.0. Сторінки досліду ми відкривали ще й у Chrome 158 без вікна.

Практика дня — застосунок «Монети» з трьома екранами, у якому навмисно є помилки доступності: ви знаходите їх
клавіатурою й розширенням axe DevTools і лагодите. Щоб не показувати розв'язку, лекція бере домашню бібліотеку: панель
видачі книжок і дві сторінки читальної зали.

**Після лекції ви зможете пояснити:**

- що таке доступність і хто користується сайтом без миші чи без екрана;
- чому кнопка має бути `<button>`, посилання `<a>`, а поле мати `<label>`;
- як пройти сторінку клавіатурою і що має працювати;
- що знаходить автоматична перевірка axe, а чого не знаходить ніколи;
- навіщо рамка фокуса і чому `outline: none` ламає сторінку для людини з клавіатурою;
- куди переводити фокус після переходу між сторінками в SPA;
- навіщо `useId` і як зв'язати поле з підписом і з повідомленням про помилку;
- коли потрібні атрибути `aria-*`, а коли вони зайві.

## Як читати цю лекцію

Лекція довга, тому її поділено на дві частини. Кожна частина розрахована на один підхід і закінчується дослідом, який
можна запустити. Між частинами можна зупинитися на годину чи на день: друга починає з кількох речень про те, що з
першої для неї потрібне. Перша частина закінчується розділом «Що винести з частини» з кількома твердженнями, які варто
забрати з собою, і короткою зупинкою із запитаннями лише за цією частиною. Друга частина закінчується запитаннями за
всю лекцію.

Час у таблиці пораховано за обсягом тексту, по тисячі символів за хвилину, з округленням до п'яти хвилин угору. У час
першої частини входить вступ лекції і цей розділ, у час другої розділи від «Як перевірити самому» до кінця. Запуск
дослідів іде понад цей час.

| Частина | Назва | Про що вона | Час | Що ви вмієте після неї |
|---|---|---|---|---|
| 1 | Семантика, клавіатура й axe | хто ходить сайтом без миші; три опори; зламана й полагоджена панель; прохід Tab; що знаходить axe у jsdom | 20 хвилин | пройти сторінку клавіатурою, запустити axe і пояснити, чого він не бачить |
| 2 | Фокус, назви й ARIA | рамка фокуса і `:focus-visible`; порядок фокуса; фокус після переходу в SPA; панелі в Chrome; назви й описи; `useId`; ARIA лише там, де бракує HTML; готові компоненти; запитання за всю лекцію | 30 хвилин | керувати фокусом у SPA, прив'язати підпис і помилку до поля і не дописувати зайвої ARIA |

**Разом на всю лекцію:** 50 хвилин.

## Частина 1 з 2. Семантика, клавіатура й axe

Ця частина пояснює, хто користується сайтом без миші, на чому тримається доступність, і перевіряє дві панелі видачі
книжок двома способами: проходом клавіатурою й автоматичною перевіркою axe. З попередніх днів знадобляться роль і
доступна назва з дня «Тести компонентів» та `user.tab()` і `user.keyboard()` з того самого дня.

## Хто користується сайтом без миші

Сторінка `What is accessibility?` навчального розділу MDN пояснює доступність як практику робити сайт придатним для
якомога більшої кількості людей. Зазвичай про неї думають як про сайт для людей з інвалідністю, але та сама сторінка
нагадує, що доступність допомагає й іншим: людям з мобільними пристроями чи з повільною мережею. Курс `Learn
Accessibility` від web.dev у модулі `Keyboard focus` перелічує, хто ходить сайтом клавіатурою. Це люди, яким так
зручніше або швидше. Це люди з тимчасовими обмеженнями, як розтягнуте зап'ястя. Це люди з порушеннями дрібної
моторики. Це люди, які погано бачать або не бачать і поєднують клавіатуру зі збільшенням екрана чи з екранним читачем.
Для всіх них головне поняття — **фокус**, тобто елемент, який зараз отримує введення з клавіатури.

Стандарт, на який спираються вимоги до доступності, — **WCAG**, настанови W3C щодо доступності вебвмісту. Розділ `2
Operable` версії 2.2 починається з настанови 2.1: уся функціональність має бути доступна з клавіатури. Критерій 2.1.1
уточнює: кожну дію можна виконати з клавіатури без особливих вимог до часу натискань, за винятком дій, що за своєю
природою залежать від шляху руху, як малювання від руки. Цей критерій має рівень A, тобто найнижчий, обов'язковий.

## Три опори

Доступність інтерфейсу тримається на трьох речах.

**Семантика.** Кожен елемент означає те, чим він є: кнопка — це `<button>`, посилання — `<a>`, заголовок — `<h1>` чи
`<h2>`, поле — `<input>` з підписом `<label>`. Браузер знає, що означає кожен такий елемент, і сам дає йому роль,
місце в порядку Tab і поведінку на клавіатурі.

**Клавіатура.** Кожну дію можна зробити клавіатурою: Tab переходить до наступного елемента, Shift+Tab до попереднього,
Enter натискає кнопку чи посилання, пробіл натискає кнопку чи ставить прапорець, Esc закриває спливне вікно. Людина
бачить, на якому елементі фокус.

**Назви.** Кожен елемент, з яким щось роблять, має доступну назву, тобто те, як його назве екранний читач. День «Тести
компонентів» пояснив, звідки вона береться: з підпису, з тексту всередині, з `aria-label`.

## Панель видачі книжок, зламана

Ось панель, написана так, як її часто пишуть, коли дивляться лише на екран. Вигляд у неї правильний: заголовок,
хрестик закриття, поле пошуку, підказка, обкладинка і кнопка «Видати».

Файл `spa/src/lab/f3-d15/BrokenDesk.tsx`:

```tsx
// Панель «Видача книжок», написана так, як її часто пишуть, коли дивляться лише на екран:
// поле без підпису, «кнопка» з <div>, хрестик без назви, обкладинка без опису.
type Props = { onIssue: (title: string) => void; onClose: () => void };

export function BrokenDesk({ onIssue, onClose }: Props) {
  return (
    <section className="desk">
      <div className="desk-title">Видача книжок</div>
      <button type="button" className="close" onClick={onClose}>
        <svg width="12" height="12" aria-hidden="true" />
      </button>
      <input placeholder="Пошук книжки" />
      <p className="hint">Видача до 18:00</p>
      <img src="/covers/kobzar.png" width="40" height="60" />
      <div className="action" onClick={() => onIssue("Кобзар")}>
        Видати «Кобзар»
      </div>
    </section>
  );
}
```

Кожен рядок тут має проблему, яку не видно оком. Заголовок — це `<div>`, а не заголовок, тож екранний читач не
запропонує перейти до нього. Хрестик — справжня кнопка, але без тексту й без `aria-label`, тож вона не має назви. Поле
має лише `placeholder`. Обкладинка не має опису `alt`. А «Видати» — `<div>` з обробником `onClick`.

## Та сама панель, полагоджена

Файл `spa/src/lab/f3-d15/FixedDesk.tsx`:

```tsx
// Та сама панель, полагоджена: заголовок, підпис поля через useId, справжня кнопка, назва
// хрестика, опис обкладинки.
import { useId } from "react";

type Props = { onIssue: (title: string) => void; onClose: () => void };

export function FixedDesk({ onIssue, onClose }: Props) {
  const searchId = useId();
  return (
    <section className="desk" aria-labelledby={`${searchId}-title`}>
      <h2 id={`${searchId}-title`}>Видача книжок</h2>
      <button type="button" className="close" aria-label="Закрити панель" onClick={onClose}>
        <svg width="12" height="12" aria-hidden="true" />
      </button>
      <label htmlFor={searchId}>Пошук книжки</label>
      <input id={searchId} />
      <p className="hint">Видача до 18:00</p>
      <img src="/covers/kobzar.png" width="40" height="60" alt="Обкладинка «Кобзаря»" />
      <button type="button" className="action" onClick={() => onIssue("Кобзар")}>
        Видати «Кобзар»
      </button>
    </section>
  );
}
```

Заголовок став `<h2>`, а розділ отримав назву від нього через `aria-labelledby`. Ідентифікатор заголовка складено з
того самого `searchId` і слова `-title`, щоб не викликати `useId` двічі. Хрестик отримав `aria-label` «Закрити
панель». Поле отримало `<label>`, пов'язаний з ним через ідентифікатор від `useId`, про який буде окремий розділ.
Обкладинка отримала `alt`. «Видати» став `<button>`. Жодних нових бібліотек: кожна правка — звичайний HTML.

## Прохід клавіатурою

Перший спосіб перевірити доступність найпростіший: відкласти мишу і пройти сторінку Tab. Дослід робить це в jsdom:
чотири рази тисне Tab, друкує, де фокус, і натискає Enter, якщо фокус на «Видати».

Файл `spa/src/lab/f3-d15/keyboard.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d15/keyboard.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Прохід панелей клавіатурою: куди йде фокус за Tab і що робить Enter.
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import type { ComponentType } from "react";
import { test, vi } from "vitest";
import { BrokenDesk } from "./BrokenDesk";
import { FixedDesk } from "./FixedDesk";

type Desk = ComponentType<{ onIssue: (title: string) => void; onClose: () => void }>;

// Що видно на елементі для людини: aria-label, підпис поля, текст або підказка placeholder.
function describe(el: HTMLElement): string {
  const input = el as HTMLInputElement;
  return (
    el.getAttribute("aria-label") ??
    input.labels?.[0]?.textContent ??
    (el.textContent?.trim() || (input.placeholder ? `лише placeholder «${input.placeholder}»` : ""))
  );
}

async function walk(label: string, Desk: Desk) {
  const user = userEvent.setup();
  const onIssue = vi.fn();
  const { unmount } = render(<Desk onIssue={onIssue} onClose={() => {}} />);
  const stops: string[] = [];
  for (let i = 0; i < 4; i++) {
    await user.tab();
    const el = document.activeElement as HTMLElement;
    stops.push(el === document.body ? "body" : `${el.tagName.toLowerCase()} «${describe(el)}»`);
    if (el.textContent?.includes("Видати")) await user.keyboard("{Enter}");
  }
  console.log(`${label}: Tab → ${stops.join(" → ")}`);
  console.log(`${label}: Enter на «Видати» спрацював: ${onIssue.mock.calls.length > 0}`);
  const named = screen.queryByRole("button", { name: /закрити/i });
  console.log(`${label}: кнопку «Закрити» за роллю й назвою знайдено: ${named !== null}`);
  unmount();
}

test("Tab і Enter на обох панелях", async () => {
  await walk("BrokenDesk", BrokenDesk);
  await walk("FixedDesk", FixedDesk);
});
```

```text
$ npx vitest run src/lab/f3-d15/keyboard.test.tsx --reporter=verbose --disable-console-intercept
BrokenDesk: Tab → button «» → input «лише placeholder «Пошук книжки»» → body → button «»
BrokenDesk: Enter на «Видати» спрацював: false
BrokenDesk: кнопку «Закрити» за роллю й назвою знайдено: false
FixedDesk: Tab → button «Закрити панель» → input «Пошук книжки» → button «Видати «Кобзар»» → body
FixedDesk: Enter на «Видати» спрацював: true
FixedDesk: кнопку «Закрити» за роллю й назвою знайдено: true
 ✓ src/lab/f3-d15/keyboard.test.tsx > Tab і Enter на обох панелях
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

У тесті функція `describe` збирає те, що людина знає про елемент: спершу `aria-label`, потім підпис поля зі списку
`labels`, потім текст, а якщо тексту немає, то підказку `placeholder`. Оператор `??` бере праве значення, лише коли
ліве `null` чи `undefined`, а `||` бере його ще й тоді, коли ліве — порожній рядок. Тип `ComponentType` описує
будь-який компонент із такими пропсами, тож `walk` приймає обидві панелі. `unmount` прибирає панель зі сторінки, щоб
друга почала з чистого документа.

У зламаній панелі Tab пройшов хрестик без назви, поле, про яке відомо лише з підказки, і пішов на `body`: `<div>`
«Видати» у порядку Tab немає, і Enter його не натиснув. Людина з клавіатурою не може видати книжку взагалі. Тест не
знайшов кнопку «Закрити» за роллю й назвою, бо назви в неї немає. У полагодженій панелі Tab пройшов кнопку «Закрити
панель», поле «Пошук книжки» і кнопку «Видати «Кобзар»», і Enter спрацював.

Чому `<button>` працює, а `<div onClick>` ні? Бо браузер дає кнопці три речі сам: місце в порядку Tab, натискання
клавішами Enter і пробіл, і роль `button` у дереві доступності. `<div>` не має жодної з трьох. Обробник `onClick` на
ньому спрацьовує лише від миші. Це і є пастка дня з плану.

## Що знаходить автоматична перевірка

Другий спосіб — автоматична перевірка. Найпоширеніший рушій для неї — **axe-core**. На ньому працює розширення
браузера axe DevTools, яке план радить запускати на головних екранах. Документації axe немає серед серверів плану, тож
розширення й бібліотеку описуємо лише за нашими запусками. Бібліотеку ставлять у проєкт як залежність розробки:

Команди для термінала, з теки `spa`:

```bash
npm install --save-dev axe-core
```

У нашому запуску стала версія 4.14.1. Дослід запускає axe на обох панелях у jsdom. Перевірку контрасту кольорів
вимкнено: jsdom нічого не малює і не може порахувати кольори, її покаже Chrome.

Файл `spa/src/lab/f3-d15/axe.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d15/axe.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// axe-core, той самий рушій, що в розширенні axe DevTools, перевіряє обидві панелі в jsdom.
import { render } from "@testing-library/react";
import axe from "axe-core";
import { test } from "vitest";
import { BrokenDesk } from "./BrokenDesk";
import { FixedDesk } from "./FixedDesk";

async function report(label: string, ui: React.ReactElement) {
  const { container, unmount } = render(ui);
  // Контраст кольорів jsdom порахувати не може, бо нічого не малює; його перевіряє Chrome.
  const result = await axe.run(container, { rules: { "color-contrast": { enabled: false } } });
  console.log(`${label}: проблем ${result.violations.length}`);
  for (const violation of result.violations) {
    console.log(`  ${violation.id} (${violation.impact}): ${violation.help}; елементів ${violation.nodes.length}`);
  }
  unmount();
}

test("axe на зламаній і полагодженій панелі", async () => {
  await report("BrokenDesk", <BrokenDesk onIssue={() => {}} onClose={() => {}} />);
  await report("FixedDesk", <FixedDesk onIssue={() => {}} onClose={() => {}} />);
});
```

```text
$ npx vitest run src/lab/f3-d15/axe.test.tsx --reporter=verbose --disable-console-intercept
BrokenDesk: проблем 2
  button-name (critical): Buttons must have discernible text; елементів 1
  image-alt (critical): Images must have alternative text; елементів 1
FixedDesk: проблем 0
 ✓ src/lab/f3-d15/axe.test.tsx > axe на зламаній і полагодженій панелі
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

`axe.run(container, налаштування)` перевіряє все всередині блоку й повертає обіцянку зі звітом. У звіті масив
`violations` містить порушені правила: `id` — назва правила, `impact` — вага проблеми, `help` — короткий опис, а
`nodes` — елементи, на яких правило порушено.

axe знайшов у зламаній панелі дві проблеми, обидві з позначкою `critical`: кнопку без назви (`button-name`) і
зображення без опису (`image-alt`). У полагодженій нуль.

А тепер порівняйте з проходом клавіатурою. axe не помітив `<div>` «Видати», до якого не дістатися Tab: він не знає, що
на `<div>` висить обробник клацання, бо обробники React не видно в розмітці. axe не помітив і поля, що тримається на
`placeholder`: його правило для підписів приймає `placeholder` як назву, хоча підказка зникає, щойно людина почала
набирати. Отже, автоматична перевірка знаходить частину проблем, а нуль від неї не означає «доступно». Сторінка
`Locators` документації Playwright з учорашнього дня каже те саме про пошук за роллю: він не замінює перевірок
доступності. Тому план дня ставить обидва кроки поруч: спершу пройти застосунок без миші, потім axe.

## Файли дослідів

Кожен приклад коду в цій лекції є цілим файлом. Над кожним блоком коду написано, куди його покласти і як запустити.
Усі файли лежать у теці `spa/src/lab/f3-d15/`, тобто в теці дослідів сьогоднішнього дня у вашому проєкті `spa`.
Команди запускайте з теки `spa`. Досліди потребують пакета `axe-core`, який ставить команда з розділу «Що знаходить
автоматична перевірка». Решта пакетів стоїть у проєкті з попередніх днів.

## Що винести з частини 1

- Доступність потрібна не лише людям, які не бачать: клавіатурою ходять люди з травмами, з порушеннями моторики і ті,
  кому так швидше.
- Вона тримається на семантиці, клавіатурі й назвах; правильний елемент HTML дає всі три сам.
- `<div onClick>` не стоїть у порядку Tab, не натискається клавішами і не має ролі кнопки.
- axe знаходить лише частину проблем: обробника на `<div>` і поля з самим `placeholder` він не бачить, тож прохід
  клавіатурою обов'язковий.

## Зупинка після частини 1: перевірте себе

**1. Чому `<div onClick>` не можна натиснути з клавіатури, а `<button>` можна?**

<details><summary>Відповідь</summary>

Браузер дає кнопці місце в порядку Tab, натискання клавішами Enter і пробіл і роль `button`. `<div>` не має жодної з
цих трьох речей, а його `onClick` спрацьовує лише від миші.

</details>

**2. axe у jsdom знайшов у зламаній панелі дві проблеми. Яких проблем він не помітив і чому?**

<details><summary>Відповідь</summary>

`<div>` «Видати», бо обробників React не видно в розмітці, і поля з самим `placeholder`, бо правило для підписів
приймає підказку за назву. Контраст кольорів у jsdom вимкнено, бо jsdom нічого не малює.

</details>

**3. Що, крім заміни `<div>` на `<button>`, змінилося в полагодженій панелі?**

<details><summary>Відповідь</summary>

Заголовок став `<h2>` і дав назву розділу, хрестик отримав `aria-label`, поле — `<label>` через `useId`, обкладинка —
`alt`.

</details>


## Частина 2 з 2. Фокус, назви й ARIA

Ця частина про те, що бачить людина з клавіатурою: рамку фокуса, порядок фокуса і місце фокуса після переходу між
сторінками. Потім вона розбирає назви й описи, `useId` і те, коли потрібна ARIA. З першої частини знадобляться обидві
панелі видачі, прохід Tab і axe.

## Рамка фокуса

Людина з мишею бачить курсор. Людина з клавіатурою бачить **рамку фокуса**: обведення навколо елемента, на якому зараз
фокус. Браузер малює її сам. Критерій 2.4.7 WCAG 2.2 `Focus Visible`, рівень AA, вимагає, щоб інтерфейс, яким можна
керувати з клавіатури, мав режим, у якому рамку фокуса видно. Розділ `Discernible and Predictable Keyboard Focus`
посібника WAI-ARIA Authoring Practices пояснює навіщо: як людина з мишею ворушить мишею, щоб знайти курсор, людина з
клавіатурою тисне клавішу і дивиться, що зрушило. Якщо рамки не видно, шукати нічого.

Найчастіше рамку прибирає рядок CSS `button:focus { outline: none; }`, дописаний тому, що рамка «псує дизайн» після
клацання мишею. Для миші це правда: після клацання фокус лишається на кнопці, і рамка видно. Правильний розв'язок —
псевдоклас `:focus-visible`. Техніка C45 до WCAG пояснює різницю: стилі `:focus` діють щоразу, як елемент має фокус,
хоч би як він його отримав, а `:focus-visible` браузер вмикає за власними правилами. Під час руху клавіатурою він
показує їх завжди, а після клацання мишею зазвичай ні, крім полів, куди набирають текст. У полагодженій панелі стоїть
саме він:

Файл `spa/src/lab/f3-d15/desk.css`:

```css
/* Оформлення обох панелей. У зламаній підказка світло-сіра на білому, а рамку фокуса хрестика
   прибрано; у полагодженій підказка темніша, а рамку фокуса видно лише при роботі з клавіатури. */
.desk { border: 1px solid #ccc; padding: 12px; margin: 12px; background: #fff; color: #222; }
.broken .hint { color: #bbb; }
.broken .close:focus { outline: none; }
.fixed .hint { color: #555; }
.fixed .close:focus-visible { outline: 3px solid #1a5fb4; outline-offset: 2px; }
```

У зламаній панелі рамку хрестика прибрано, а підказка «Видача до 18:00» світло-сіра на білому. Колір перевіримо в
Chrome.

## Порядок фокуса

Модуль `Keyboard focus` курсу web.dev пояснює **порядок фокуса**: порядок, у якому елементи отримують фокус за Tab.
Він має бути логічним, зрозумілим і збігатися з порядком на екрані; для більшості мов це згори вниз і зліва направо.
За замовчуванням у ньому стоять елементи, що отримують фокус самі: посилання, поля, кнопки, прапорці. Критерій 2.4.3
WCAG `Focus Order` вимагає, щоб порядок зберігав зміст і роботу сторінки.

Порядок Tab браузер бере з порядку елементів у розмітці. Тому найпростіший спосіб мати правильний порядок — щоб
розмітка йшла в тому самому порядку, що й екран. Атрибут `tabIndex` змінює це. Значення `0` ставить елемент у
звичайний порядок, як кнопку. Значення `-1` дозволяє дати елементу фокус з коду, але не ставить його в порядок Tab;
ним скористається наступний розділ. Додатне значення, наприклад `tabIndex={1}`, ставить елемент перед усіма іншими. Це
майже завжди ламає порядок, і axe позначає його правилом `tabindex`, як покаже практика.

Одна обмовка до тексту web.dev. У примітці модуля сказано, що Tab переводить фокус «вгору» розміткою, а Shift+Tab
«вниз». У наших дослідах і в Chrome Tab ішов від першого елемента розмітки до наступного, тобто вниз, а Shift+Tab
назад. Читайте примітку з цією поправкою.

## Фокус після переходу в SPA

У звичайному сайті перехід за посиланням завантажує нову сторінку, і фокус починає з її початку. Екранний читач
оголошує назву нової сторінки. SPA сторінки не перезавантажує: React Router лише міняє вміст. Розділ `Focus management
› Page level` модуля `JavaScript` курсу web.dev пише, що в SPA команда має сама вирішити, куди йде фокус після
переходу, і пропонує три способи: перевести фокус на головний контейнер з оголошенням через `aria-live`, повернути
фокус на посилання «перейти до головного вмісту» або перевести фокус на заголовок нової сторінки. План дня обирає
третій.

Дослід бере дві сторінки читальної зали і дві оболонки з навігацією: без перенесення фокуса і з ним.

Файл `spa/src/lab/f3-d15/use-heading-focus.ts`:

```ts
// Після переходу на іншу сторінку переводить фокус на її заголовок <h1>, щоб людина з
// клавіатурою почала з початку нової сторінки, а екранний читач оголосив, куди вона потрапила.
// Хук живе в оболонці, яка не зникає між сторінками, і пам'ятає попередню адресу: під час
// першого показу фокус не чіпає.
import { useEffect, useRef } from "react";
import { useLocation } from "react-router";

export function useHeadingFocus(): void {
  const { pathname } = useLocation();
  const previous = useRef(pathname);
  useEffect(() => {
    if (previous.current === pathname) return;
    previous.current = pathname;
    document.querySelector<HTMLElement>("main h1")?.focus();
  }, [pathname]);
}
```

`useRef` тримає попередню адресу між рендерами, не викликаючи нового рендеру. `querySelector<HTMLElement>("main h1")`
шукає заголовок усередині `<main>`, а `?.focus()` ставить на нього фокус, якщо заголовок знайдено.

Файл `spa/src/lab/f3-d15/RoomPages.tsx`:

```tsx
// Дві сторінки читальної зали і дві оболонки з навігацією: без перенесення фокуса і з ним.
// tabIndex={-1} дозволяє заголовку отримати фокус з коду, не додаючи його в порядок Tab.
import { Link, Outlet } from "react-router";
import { useHeadingFocus } from "./use-heading-focus";

function Nav() {
  return (
    <nav aria-label="Розділи">
      <Link to="/">Каталог</Link> <Link to="/rules">Правила зали</Link>
    </nav>
  );
}

export function ShellPlain() {
  return (
    <>
      <Nav />
      <Outlet />
    </>
  );
}

export function ShellWithFocus() {
  useHeadingFocus();
  return (
    <>
      <Nav />
      <Outlet />
    </>
  );
}

function Page({ title }: { title: string }) {
  return (
    <main>
      <h1 tabIndex={-1}>{title}</h1>
      <p>Текст сторінки «{title}».</p>
    </main>
  );
}

export const CatalogPage = () => <Page title="Каталог" />;
export const RulesPage = () => <Page title="Правила зали" />;
```

Файл `spa/src/lab/f3-d15/focus.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d15/focus.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Куди дівається фокус після переходу посиланням у SPA: оболонка без перенесення і з ним.
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import type { ComponentType } from "react";
import { createMemoryRouter } from "react-router";
import { RouterProvider } from "react-router/dom";
import { test } from "vitest";
import { CatalogPage, RulesPage, ShellPlain, ShellWithFocus } from "./RoomPages";

function where() {
  const el = document.activeElement as HTMLElement;
  return el === document.body ? "body" : `${el.tagName.toLowerCase()} «${el.textContent}»`;
}

async function visitRules(label: string, Shell: ComponentType) {
  const user = userEvent.setup();
  const router = createMemoryRouter([
    { Component: Shell, children: [{ path: "/", Component: CatalogPage }, { path: "/rules", Component: RulesPage }] },
  ]);
  const { unmount } = render(<RouterProvider router={router} />);
  await screen.findByRole("heading", { name: "Каталог" });
  console.log(`${label}: після першого показу фокус на ${where()}`);
  await user.click(screen.getByRole("link", { name: "Правила зали" }));
  await screen.findByRole("heading", { name: "Правила зали" });
  console.log(`${label}: після переходу фокус на ${where()}`);
  unmount();
}

test("фокус після переходу на «Правила зали»", async () => {
  await visitRules("без перенесення", ShellPlain);
  await visitRules("з перенесенням", ShellWithFocus);
});
```

```text
$ npx vitest run src/lab/f3-d15/focus.test.tsx --reporter=verbose --disable-console-intercept
без перенесення: після першого показу фокус на body
без перенесення: після переходу фокус на a «Правила зали»
з перенесенням: після першого показу фокус на body
з перенесенням: після переходу фокус на h1 «Правила зали»
 ✓ src/lab/f3-d15/focus.test.tsx > фокус після переходу на «Правила зали»
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Тест бере `createMemoryRouter`: маршрутизатор, який тримає адресу в пам'яті, а не в рядку браузера, і починає з
`/`. Для тестів він зручний, бо кожен тест отримує свою історію переходів.

Без перенесення фокус після переходу лишився на посиланні «Правила зали» в навігації. Сторінка змінилася, а людина з
екранним читачем про це не дізналася: фокус не зрушив, і читати нічого нового. З перенесенням фокус став на заголовку
«Правила зали», і екранний читач оголосить його.

Три подробиці хука. Заголовок має `tabIndex={-1}`: без нього `<h1>` не може отримати фокус, а з `0` він став би зайвою
зупинкою для Tab. Хук живе в оболонці, яка не зникає між сторінками, і порівнює адресу з попередньою: під час першого
показу фокус лишається на початку сторінки, як показав перший рядок виводу. А порівняння з адресою, а не прапорець «це
перший рендер», потрібне через `StrictMode`: у режимі розробки React виконує ефект під час монтування двічі, як
пояснював день «Синхронізація ефектами» фази 1, і прапорець збився б на другому виконанні.

## Те саме в Chrome

Ми відкрили обидві панелі на одній сторінці в Chrome 158 без вікна, вставили в неї `axe-core` і запустили його на
кожній панелі окремо, потім шість разів натиснули Tab і для кожного елемента записали, чи видно рамку фокуса. Сторінку
відкрито командою `npx vite` з теки `spa` за адресою `http://localhost:5173/src/lab/f3-d15/index.html`.

Файл `spa/src/lab/f3-d15/main.tsx`:

```tsx
// Сторінка досліду: зламана і полагоджена панелі поруч, кожна у своєму блоці, щоб axe в
// Chrome перевірив їх окремо.
import { createRoot } from "react-dom/client";
import { BrokenDesk } from "./BrokenDesk";
import "./desk.css";
import { FixedDesk } from "./FixedDesk";

const log = (text: string) => console.log(text);

createRoot(document.getElementById("root")!).render(
  <main>
    <h1>Видача книжок</h1>
    <div className="broken">
      <BrokenDesk onIssue={(title) => log(`видано ${title}`)} onClose={() => log("закрито")} />
    </div>
    <div className="fixed">
      <FixedDesk onIssue={(title) => log(`видано ${title}`)} onClose={() => log("закрито")} />
    </div>
  </main>,
);
```

Обидві панелі в Chrome перевіряв скрипт `chrome-a11y.mjs`. Він говорить із Chrome через протокол інструментів
розробника, тобто через набір команд, якими програма керує браузером, і користується маленьким клієнтом `cdp.mjs`, тим
самим, що в лекції «Тести компонентів». Скрипт читає файл `axe.min.js` з пакета `axe-core`, вставляє його в сторінку і
запускає `axe.run` на кожній панелі. Перед запуском мають працювати дві програми. Перша — Chrome з відкритим
протоколом, наприклад `google-chrome --headless=new --remote-debugging-port=9222`; інший порт передайте змінною
`CDP_PORT`. Друга — сервер розробки `npx vite` в іншому терміналі.

Файл `spa/src/lab/f3-d15/cdp.mjs`:

```js
// Мінімальний клієнт протоколу інструментів розробника Chrome для скриптів цієї лабораторії.
// Chrome треба запустити заздалегідь, наприклад: google-chrome --headless=new --remote-debugging-port=9222
const port = process.env.CDP_PORT ?? '9222'

// Відкриває нову порожню вкладку й повертає функції для роботи з нею.
export async function openPage() {
  const res = await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })
  const target = await res.json()
  const ws = new WebSocket(target.webSocketDebuggerUrl)
  await new Promise((r) => ws.addEventListener('open', r, { once: true }))
  let id = 0
  const pending = new Map()
  const listeners = []
  // Відповідь на нашу команду має номер id, а подія браузера має назву method.
  ws.addEventListener('message', (e) => {
    const msg = JSON.parse(e.data)
    if (msg.id && pending.has(msg.id)) {
      pending.get(msg.id)(msg)
      pending.delete(msg.id)
    } else if (msg.method) listeners.forEach((f) => f(msg))
  })
  // send надсилає браузеру команду протоколу й чекає відповіді.
  const send = (method, params = {}) =>
    new Promise((resolve) => {
      const n = ++id
      pending.set(n, resolve)
      ws.send(JSON.stringify({ id: n, method, params }))
    })
  // evaluate виконує рядок коду на сторінці й повертає результат.
  const evaluate = async (expression) => {
    const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })
    return r.result?.result?.value ?? r.result?.exceptionDetails?.exception?.description
  }
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms))
  // goto відкриває адресу й дає сторінці 800 мс, щоб завантажитися й відрендеритися.
  const goto = async (url) => {
    await send('Page.navigate', { url })
    await sleep(800)
  }
  const close = async () => {
    ws.close()
    await fetch(`http://127.0.0.1:${port}/json/close/${target.id}`)
  }
  await send('Page.enable')
  await send('Runtime.enable')
  await send('Network.enable')
  return { send, evaluate, goto, sleep, close, on: (f) => listeners.push(f) }
}
```

Файл `spa/src/lab/f3-d15/chrome-a11y.mjs`, запуск з теки `spa`: `node src/lab/f3-d15/chrome-a11y.mjs`:

```js
// Сторінка досліду в справжньому Chrome: axe-core на кожній панелі окремо, разом із контрастом кольорів, якого jsdom
// не бачить, а потім шість натискань Tab і рамка фокуса на кожному елементі. Перед запуском мають працювати Chrome з
// відкритим протоколом інструментів розробника і сервер розробки `npx vite`. Запускати з теки spa: скрипт читає
// axe-core з node_modules і вставляє його в сторінку.
import { readFileSync } from 'node:fs'
import { openPage } from './cdp.mjs'

const AXE = readFileSync('node_modules/axe-core/axe.min.js', 'utf8')
const page = await openPage()
await page.goto('http://localhost:5173/src/lab/f3-d15/index.html')
await page.sleep(2500)
await page.send('Runtime.evaluate', { expression: AXE })
// axe.run повертає обіцянку зі звітом; з violations беремо назву правила, вагу й кількість елементів.
for (const block of ['.broken', '.fixed']) {
  const out = JSON.parse(await page.evaluate(`axe.run(document.querySelector('${block}')).then((r) => JSON.stringify(r.violations.map((v) => [v.id, v.impact, v.nodes.length])))`))
  console.log(`axe у Chrome, ${block === '.broken' ? 'BrokenDesk' : 'FixedDesk'}: проблем ${out.length}`)
  for (const [id, impact, nodes] of out) console.log(`  ${id} (${impact}); елементів ${nodes}`)
}
const tab = async () => {
  await page.send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 })
  await page.send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 })
  await page.sleep(80)
}
// Для кожної зупинки Tab: де фокус, як елемент названо і чи видно рамку фокуса (outline).
const stops = []
for (let i = 0; i < 6; i++) {
  await tab()
  stops.push(await page.evaluate(`(() => { const a = document.activeElement; if (a === document.body) return 'body'; const where = a.closest('.broken') ? 'зламана' : 'полагоджена'; const name = a.getAttribute('aria-label') || a.labels?.[0]?.textContent || a.textContent.trim() || (a.placeholder ? 'лише placeholder ' + a.placeholder : ''); const o = getComputedStyle(a); return where + ': ' + a.tagName.toLowerCase() + ' «' + name + '», рамка ' + (o.outlineStyle === 'none' ? 'немає' : o.outlineStyle + ' ' + o.outlineWidth) })()`))
}
console.log('Tab по сторінці:')
for (const s of stops) console.log('  ' + s)
await page.close()
```

```text
$ node src/lab/f3-d15/chrome-a11y.mjs
axe у Chrome, BrokenDesk: проблем 3
  button-name (critical); елементів 1
  color-contrast (serious); елементів 1
  image-alt (critical); елементів 1
axe у Chrome, FixedDesk: проблем 0
Tab по сторінці:
  зламана: button «», рамка немає
  зламана: input «лише placeholder Пошук книжки», рамка auto 1px
  полагоджена: button «Закрити панель», рамка solid 3px
  полагоджена: input «Пошук книжки», рамка auto 1px
  полагоджена: button «Видати «Кобзар»», рамка auto 1px
  body
```

У Chrome axe знайшов у зламаній панелі три проблеми, а не дві: додався `color-contrast`, тобто підказка «Видача до
18:00» надто бліда на білому тлі. У jsdom цю перевірку довелося вимкнути, бо jsdom не малює. Тож axe у браузері
знаходить більше, ніж у тестах, і план тому радить розширення axe DevTools у справжньому браузері.

Прохід Tab показав решту. Хрестик зламаної панелі отримав фокус, але рамки немає: її прибрав `outline: none`. Поле
зламаної панелі називається лише підказкою. `<div>` «Видати» Tab пропустив. У полагодженій панелі хрестик має рамку 3
пікселі з `:focus-visible`, а кнопка «Видати» отримала фокус.

## Назви й описи

Сторінка `Providing Accessible Names and Descriptions` посібника WAI-ARIA Authoring Practices називає назви й описи
одним із найважливіших обов'язків автора доступної сторінки і перелічує способи їх дати. Назву дають текстом усередині
елемента, атрибутом `aria-label`, посиланням на інший елемент через `aria-labelledby`, підписом `<label>` для поля
форми, `<legend>` для групи полів і підписом `<caption>` для таблиці. Останнім, запасним джерелом сторінка називає
`title` і `placeholder`. Опис дають посиланням на інший елемент через `aria-describedby`.

Різниця між назвою й описом важлива для форм. Назва каже, що це за поле: «Ціна, USDT». Опис додає подробиці, які
екранний читач прочитає після назви: «Вкажіть ціну сигналу». Тому повідомлення про помилку прив'язують до поля як
опис, як це робила форма книжки в дні «Тести компонентів».

## Чому не сталий `id`

`<label htmlFor="...">` і `aria-describedby="..."` посилаються на ідентифікатор іншого елемента. Ідентифікатор має
бути унікальним на всій сторінці. Компонент, у якому `id` написано рядком, ламається, щойно його показують двічі.
Дослід бере поле з підписом у двох варіантах: зі сталим `id="field"` і з `useId`, показує по два поля на формі й
клацає підпис «Автор».

Файл `spa/src/lab/f3-d15/Field.tsx`:

```tsx
// Поле з підписом. Перший варіант має сталий id, другий бере його з useId.
import { useId } from "react";

export function FieldFixedId({ label }: { label: string }) {
  return (
    <p>
      <label htmlFor="field">{label}</label>
      <input id="field" />
    </p>
  );
}

export function FieldUseId({ label }: { label: string }) {
  const id = useId();
  return (
    <p>
      <label htmlFor={id}>{label}</label>
      <input id={id} />
    </p>
  );
}
```

Файл `spa/src/lab/f3-d15/useid.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d15/useid.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Два поля на одній формі: сталий id дає два однакові ідентифікатори, useId — різні.
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { test } from "vitest";
import { FieldFixedId, FieldUseId } from "./Field";

test("клацання підпису «Автор»", async () => {
  const user = userEvent.setup();
  const fixed = render(
    <form aria-label="сталий id">
      <FieldFixedId label="Назва" />
      <FieldFixedId label="Автор" />
    </form>,
  );
  await user.click(screen.getByText("Автор"));
  const inputs = [...document.querySelectorAll("input")];
  console.log("сталий id: ідентифікатори", inputs.map((input) => input.id), "| фокус у полі №", inputs.indexOf(document.activeElement as HTMLInputElement) + 1);
  fixed.unmount();

  render(
    <form aria-label="useId">
      <FieldUseId label="Назва" />
      <FieldUseId label="Автор" />
    </form>,
  );
  await user.click(screen.getByText("Автор"));
  const next = [...document.querySelectorAll("input")];
  console.log("useId: ідентифікатори", next.map((input) => input.id), "| фокус у полі №", next.indexOf(document.activeElement as HTMLInputElement) + 1);
});
```

```text
$ npx vitest run src/lab/f3-d15/useid.test.tsx --reporter=verbose --disable-console-intercept
сталий id: ідентифікатори [ 'field', 'field' ] | фокус у полі № 1
useId: ідентифікатори [ '_r_0_', '_r_1_' ] | фокус у полі № 2
 ✓ src/lab/f3-d15/useid.test.tsx > клацання підпису «Автор»
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Запис `[...document.querySelectorAll("input")]` перекладає знайдені поля у звичайний масив, а `indexOf(...) + 1` дає
номер поля у фокусі, рахуючи з одиниці.

Зі сталим `id` обидва поля мають ідентифікатор `field`, і клацання підпису «Автор» поставило фокус у перше поле,
«Назва»: підпис шукає перший елемент з таким `id`. Екранний читач так само прочитає для другого поля чужий підпис. З
`useId` ідентифікатори різні, і клацання поставило фокус у друге поле.

Сторінка `useId` довідника React описує цей хук як хук, що генерує унікальні ідентифікатори для атрибутів доступності,
і показує той самий випадок на полі пароля з підказкою через `aria-describedby`. Застереження з тієї самої сторінки:
якщо застосунок рендериться на сервері, `useId` вимагає однакового дерева компонентів на сервері й у браузері. До
цього дійде фаза «Сервер». Розбір читання запускає приклад зі сторінки дослівно.

## ARIA лише там, де HTML забракло

Атрибути `aria-*` і `role` змінюють те, як елемент бачать допоміжні технології. План дня каже: вони потрібні лише там,
де семантики HTML забракло. Документ W3C `ARIA in HTML` у розділі `3 Author guidance to avoid incorrect use of ARIA`
показує, як ARIA шкодить.

Розділ `3.2 Avoid specifying redundant roles` просить не писати ролі, які елемент і так має: `<button role="button">`,
`<main role="main">`, `<fieldset role="group">`. Розділ `3.4 Adhere to the rules of ARIA` нагадує, що частина ролей
специфікації ARIA абстрактна і не призначена для авторів, як `role="select"`. Розділ `3.5 Adhere to the rules of HTML`
показує, що ARIA не змінює правил HTML: `<div role="link">` усередині `<p>` браузер усе одно винесе з абзацу при
розборі, бо `<div>` не може стояти в `<p>`.

Головне ж ось що. `role="button"` на `<div>` дає йому роль для екранного читача, але не дає ні місця в порядку Tab, ні
натискання з клавіатури: їх доведеться дописати самому через `tabIndex={0}` і обробник клавіш. Один із неправильних
варіантів практики показує, що буває, коли дописано лише частину. `<button>` має все одразу.

Полагоджена панель видачі має рівно два атрибути ARIA: `aria-label` на хрестику, бо в ньому немає тексту, і
`aria-labelledby` на розділі, щоб дати йому назву від заголовка. Усе інше зробили звичайні елементи HTML.

## Готові компоненти

Деякі елементи інтерфейсу HTML не має зовсім: спадне меню, діалог з пасткою фокуса, вкладки, комбіноване поле з
підказками. Для них посібник WAI-ARIA Authoring Practices описує, які ролі, стани й клавіші потрібні, і писати це
самому довго. Сторінка `Accessibility` бібліотеки Radix Primitives пише, що її компоненти йдуть за цим посібником і
беруть на себе ролі, атрибути `aria`, керування фокусом і клавіатуру. Сторінка `Accessibility` бібліотеки React Aria
обіцяє те саме, разом із підтримкою екранних читачів. На Radix побудовано shadcn/ui. Тож для складних елементів беруть
готові компоненти, а для простих — звичайний HTML.

## Як перевірити самому

Усі досліди запускаються з теки `spa`.

Команди для термінала, з теки `spa`:

```bash
npm install --save-dev axe-core
npx vitest run src/lab/f3-d15 --reporter=verbose --disable-console-intercept
npx tsc --noEmit -p tsconfig.app.json
npx eslint src/lab/f3-d15
npx vite
node src/lab/f3-d15/chrome-a11y.mjs
```

Перша команда ставить axe-core. Друга запускає всі досліди лекції, разом із прикладами зі сторінки `useId` і з
навчального розділу MDN, які розбирає розбір читання. Третя перевіряє типи всього `spa/src`: `--noEmit` просить лише
перевірити, нічого не записуючи на диск, а `-p tsconfig.app.json` каже, яким файлом налаштувань користуватися.
Четверта запускає ESLint, тобто лінтер: програму, що шукає в коді типові помилки й порушення правил. П'ята запускає
сервер розробки: сторінка досліду з обома панелями відкривається за адресою
`http://localhost:5173/src/lab/f3-d15/index.html`. Відкладіть мишу і пройдіть її Tab, а потім запустіть на ній
розширення axe DevTools. Шоста, поки працюють сервер розробки й Chrome з відкритим протоколом, повторює перевірку
обох панелей у Chrome.

## Типові хибні уявлення

**«Доступність потрібна лише людям, які не бачать».** Клавіатурою користуються люди з травмами, з порушеннями
моторики, досвідчені користувачі, а контраст потрібен кожному на сонці.

**«`<div onClick>` — та сама кнопка, тільки зручніше стилізувати».** До нього не дістатися Tab, його не натиснути
Enter, і екранний читач не знає, що це кнопка.

**«axe показав нуль, отже, все доступно».** axe не бачить обробників на `<div>` і приймає `placeholder` за назву.
Прохід клавіатурою обов'язковий.

**«Рамка фокуса — просто стандартний стиль браузера, її можна прибрати».** Без неї людина з клавіатурою не бачить, де
вона. Прибрати можна лише разом із заміною, наприклад через `:focus-visible`.

**«Більше ARIA — доступніше».** Зайва роль нічого не дає, а неправильна шкодить. ARIA потрібна лише там, де HTML не
має потрібного елемента.

**«`id` у компоненті можна написати рядком».** Компонент, показаний двічі, отримає два однакові ідентифікатори, і
підпис прив'яжеться не до того поля. Для цього є `useId`.

## Як це проявиться далі

Цим днем закінчується фаза «Екосистема»: дані, форми, стан, тести і доступність. Тести трьох рівнів, які ви написали
за останні чотири дні, шукають елементи за роллю й назвою, тож кожна правка доступності робить їх простішими. Фаза
«Сервер» покаже рендер на сервері, і там знадобиться застереження зі сторінки `useId` про однакове дерево компонентів.
А фаза «Продакшн» у днях «Метрики» і «CI» запускатиме перевірки автоматично на кожну зміну.

## Перевірте себе

**1. Які три опори доступності розбирає лекція і що кожна означає?**

<details><summary>Відповідь</summary>

Семантика: кожен елемент є тим, чим виглядає, кнопка — `<button>`, поле — з `<label>`. Клавіатура: кожну дію можна
зробити клавішами, і видно, де фокус. Назви: кожен елемент, з яким щось роблять, має доступну назву.

</details>

**2. Що axe знайшов у зламаній панелі, а що пропустив?**

<details><summary>Відповідь</summary>

Знайшов кнопку без назви і зображення без опису, у Chrome ще й слабкий контраст. Пропустив `<div>` «Видати», до якого
не дістатися з клавіатури, і поле з самим `placeholder`.

</details>

**3. Що вимагає критерій WCAG 2.1.1 і що 2.4.7?**

<details><summary>Відповідь</summary>

2.1.1 Keyboard: уся функціональність доступна з клавіатури. 2.4.7 Focus Visible: є режим, у якому рамку фокуса видно.

</details>

**4. Куди перевести фокус після переходу між сторінками в SPA і як?**

<details><summary>Відповідь</summary>

На заголовок нової сторінки: `<h1 tabIndex={-1}>` і `focus()` після зміни адреси, але не під час першого показу.
web.dev називає ще два способи: головний контейнер з оголошенням `aria-live` або посилання «перейти до головного
вмісту».

</details>

**5. Чому підпис «Автор» поставив фокус у поле «Назва» в досліді зі сталим `id`?**

<details><summary>Відповідь</summary>

Обидва поля мали `id="field"`, а `<label htmlFor="field">` знаходить перший елемент з таким ідентифікатором. `useId`
дає кожному полю свій.

</details>

**6. Чим назва поля відрізняється від його опису, і через що прив'язують помилку?**

<details><summary>Відповідь</summary>

Назва каже, що це за поле, опис додає подробиці після назви. Помилку прив'язують як опис через `aria-describedby`.

</details>

**7. Що дає `role="button"` на `<div>` і чого не дає?**

<details><summary>Відповідь</summary>

Дає роль для екранного читача. Не дає місця в порядку Tab і натискання клавішами: їх треба дописувати самому.
`<button>` має все одразу.

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| доступність | придатність інтерфейсу для якомога більшої кількості людей, зокрема з клавіатурою й екранним читачем |
| WCAG | настанови W3C щодо доступності вебвмісту з критеріями рівнів A, AA, AAA |
| фокус | елемент, який зараз отримує введення з клавіатури |
| рамка фокуса | обведення елемента у фокусі, яке малює браузер |
| `:focus-visible` | псевдоклас CSS, який браузер вмикає, коли рамку варто показати, зокрема після Tab |
| порядок фокуса | порядок, у якому елементи отримують фокус за Tab; іде за розміткою |
| `tabIndex={-1}` | елемент можна сфокусувати з коду, але Tab його пропускає |
| axe-core | рушій автоматичної перевірки доступності, на якому працює axe DevTools |
| контраст | різниця яскравості тексту й тла; замала робить текст нечитабельним |
| доступна назва | як екранний читач назве елемент |
| доступний опис | подробиці, які екранний читач прочитає після назви |
| `useId` | хук React, що генерує унікальні ідентифікатори для атрибутів доступності |
| ARIA | атрибути `role` і `aria-*`, що змінюють те, як елемент бачать допоміжні технології |

## Що читати далі

- [Розбір читання до цього дня](../reading/f3-d15-reading.md): що саме написано на сторінках `useId` і `Common
  components` довідника React, у розділі `Accessibility` MDN, у модулях `Keyboard focus` і `JavaScript` курсу web.dev,
  у документах `ARIA in HTML`, `Developing a Keyboard Interface`, `Providing Accessible Names and Descriptions` і
  `WCAG 2.2: 2 Operable`, на сторінках `Accessibility` Radix і React Aria, з дослівним запуском прикладу зі сторінки
  `useId`.

---

Лекцію написано для цього плану. Вона спирається на документацію React 19, MDN, web.dev, W3C і WAI, Radix і React Aria
та на власні запуски, описані поруч із кожним результатом. Тексти переказано своїми словами, а права на них належать
їхнім авторам.
