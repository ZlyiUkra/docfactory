# Розбір читання. Фаза 5, день 4. Зображення, шрифти й підказки браузеру

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні дев'ять текстів з трьох джерел, але більшість короткі. З довідника React — сторінки `preload`,
`preconnect`, `prefetchDNS` і `<link>`. З довідника MDN — `HTMLImageElement: fetchPriority property` і `font-display
CSS at-rule descriptor`. З web.dev — статті `Optimize resource loading with the Fetch Priority API`, `The performance
effects of too much lazy loading` і `Best practices for fonts`. Читайте в такому порядку: спершу лекцію, потім статтю
про Fetch Priority і сторінку MDN про `fetchPriority`, потім статтю про ліниве завантаження, потім `font-display` на
MDN і статтю про шрифти, а чотири сторінки React наостанок. Статті web.dev займуть по 15 хвилин, сторінки MDN по 5,
сторінки React разом 20.

Сервер `react-docs` тримає довідник React 19.3, сервер `mdn-docs` — довідник MDN, сервер `webdev-docs` — статті
web.dev. У нашому запуску стояли React 19.3.1 і Playwright 1.66.0 з Chromium 160. Запускали ми приклад `@font-face` з
розділу про `font-display` статті `Best practices for fonts`, дослівно, у Chromium.

## web.dev: `Optimize resource loading with the Fetch Priority API`

**Де читати:** [web.dev/articles/fetch-priority](https://web.dev/articles/fetch-priority).

**Що це за текст.** Стаття про те, як браузер розподіляє пріоритети завантаження і як атрибут `fetchpriority` їх
змінює.

**Якщо часу мало,** прочитайте `Summary`, `Resource priority` і `Increase the priority of the LCP image`.

`Summary` перелічує три випадки, де пріоритет допомагає: підняти зображення LCP, підняти скрипт з `async` і опустити
скрипти наприкінці сторінки. Скрипт з атрибутом `async` браузер вантажить паралельно з розбором HTML і виконує, щойно
той приїхав, не чекаючи решти сторінки. `Resource priority` пояснює, що браузер сам ставить кожному запиту пріоритет
за типом і місцем у сторінці, і зображення спершу отримують низький, доки браузер не побудує макет. Тому зображення
LCP без підказки чекає.

`Increase the priority of the LCP image` — розділ для дня: `fetchpriority="high"` на зображенні LCP і приклад Google
Flights, де LCP покращився з 2,6 до 1,9 с. Далі стаття радить не зловживати: пріоритет працює, лише поки є що підняти
над іншим. Блок теорії «Високий пріоритет» показує в Chromium, як фото зали переходить із сьомого місця в черзі на
друге.

## MDN: `HTMLImageElement: fetchPriority property`

**Де читати:**
[developer.mozilla.org/en-US/docs/Web/API/HTMLImageElement/fetchPriority](https://developer.mozilla.org/en-US/docs/Web/API/HTMLImageElement/fetchPriority).

**Що це за текст.** Коротка довідкова сторінка про властивість DOM, що відповідає атрибуту `fetchpriority`.

Значень три: `high`, `low` і `auto`, де `auto` — вибір браузера. Сторінка називає це підказкою: браузер може її
врахувати, а може й ні. У JSX атрибут пишуть як `fetchPriority` з великою P, як і інші атрибути з кількох слів, а в
HTML він виходить як `fetchpriority`; приховані перевірки практики читають саме його.

## web.dev: `The performance effects of too much lazy loading`

**Де читати:** [web.dev/articles/lcp-lazy-loading](https://web.dev/articles/lcp-lazy-loading).

**Що це за текст.** Дослідження на даних WordPress: як ліниве завантаження зображень впливає на LCP.

**Якщо часу мало,** прочитайте вступ, `Causal performance` і `Testing a fix`.

Вступ формулює висновок одразу: ліниве завантаження прибирає зайві байти, але надмірне шкодить, а найкраще — вантажити
одразу зображення першого екрана і ліниво решту. A/B-тест — це порівняння двох версій сайту на двох групах
відвідувачів, яким випадково показують одну чи іншу. `Causal performance` показує таблицю таких тестів, де вимкнення
лінивого завантаження на сторінках архіву покращувало LCP. Розділ `Testing a fix` пояснює причину: WordPress ставив
`loading="lazy"` і зображенням першого екрана, а виправлення, яке цього не робить, дало кращий LCP.

Сусідня стаття `Browser-level image lazy loading for the web` формулює це одним реченням: браузер не може відкласти
зображення, доки не знає, де воно на сторінці, тож ліниве зображення першого екрана вантажиться повільніше. Блок
теорії «Ліниве фото першого екрана» показує цю секунду очікування.

## MDN: `font-display CSS at-rule descriptor`

**Де читати:**
[developer.mozilla.org/en-US/docs/Web/CSS/@font-face/font-display](https://developer.mozilla.org/en-US/docs/Web/CSS/@font-face/font-display).

**Що це за текст.** Довідкова сторінка дескриптора `font-display`: значення і три періоди, через які проходить шрифт.

Розділ `Syntax` перелічує значення: `auto`, `block`, `swap`, `fallback`, `optional`. `Description` описує періоди.
Період блокування — текст невидимий. Період підміни — текст запасним шрифтом, і власний ще може його замінити. Період
відмови — власний уже не застосують. Кожне значення — це просто різна тривалість перших двох періодів: `swap` майже не
блокує і підміняє будь-коли, `block` блокує близько трьох секунд, `optional` майже не блокує і не підміняє зовсім, тож
шрифт застосовується, лише якщо встиг. Важливе слово в назві сторінки — descriptor: `font-display` пишуть усередині
`@font-face`.

## web.dev: `Best practices for fonts`

**Де читати:** [web.dev/articles/font-best-practices](https://web.dev/articles/font-best-practices).

**Що це за текст.** Довга стаття про шрифти: як їх вантажити, як показувати і як зменшувати.

**Якщо часу мало,** прочитайте `Font loading` і `Choose an appropriate font-display strategy`.

`Font loading` пояснює, чому шрифт приходить пізно: браузер дізнається про файл лише тоді, коли побачить у CSS
правило, яке його використовує. Звідси порада ставити підказку `preload` для шрифтів першого екрана і `preconnect` до
сервера шрифтів, якщо він окремий.

`Choose an appropriate font-display strategy` починається з прикладу `@font-face`, і в цьому прикладі є помилки. Після
`Sans-Serif` немає крапки з комою, а після `format('woff')` стоїть кома замість неї. Для браузера все від
`font-family` до першої крапки з комою — одна декларація, і вона неправильна. Ми запустили приклад дослівно і поруч
виправлену версію.

Скрипт робить усе сам, без окремого сервера й окремого Chrome. Для кожної версії правила він піднімає маленький
сервер на порту 0, тобто просить систему дати будь-який вільний порт, і дізнається цей порт з `server.address()`.
Потім відкриває сторінку в Chromium через Playwright, тією самою бібліотекою, що в лекції «Наскрізні тести».
`document.styleSheets[0].cssRules[0]` — перше правило першої таблиці стилів сторінки, а його поле `cssText` — те, що
браузер з нього зрозумів. `document.fonts` — набір шрифтів, які сторінка оголосила. Тип `CSSFontFaceRule` лише каже
TypeScript, що це правило саме `@font-face`.

Файл `spa/src/lab/f5-d04/docs/font-face.ts`, запуск з теки `spa`: `node src/lab/f5-d04/docs/font-face.ts`:

```ts
/// <reference types="node" />
// Приклад @font-face зі статті web.dev «Best practices for fonts», розділ про font-display, дослівно, і
// виправлена версія. Скрипт віддає обидві сторінки маленьким сервером, відкриває їх у Chromium з Playwright
// і друкує, що браузер зрозумів з правила і чи просив він файл шрифту.
// Запуск з теки spa: node src/lab/f5-d04/docs/font-face.ts
import { chromium } from "@playwright/test";
import { readFileSync } from "node:fs";
import { createServer } from "node:http";
import type { AddressInfo } from "node:net";

const FONT = readFileSync(new URL("../bookish.ttf", import.meta.url));

// Дослівно зі статті: після «Sans-Serif» немає крапки з комою, а після format('woff') стоїть кома.
const VERBATIM = `@font-face {
  font-family: Roboto, Sans-Serif
  src: url(/fonts/roboto.woff) format('woff'),
  font-display: swap;
}`;
// Виправлено: одна назва шрифту, кожен дескриптор закінчується крапкою з комою.
const FIXED = `@font-face {
  font-family: Roboto;
  src: url(/fonts/roboto.woff) format('woff');
  font-display: swap;
}`;

for (const [name, css] of [["дослівно", VERBATIM], ["виправлено", FIXED]]) {
  const requests: string[] = [];
  const server = createServer((req, res) => {
    requests.push(req.url ?? "");
    if (req.url === "/fonts/roboto.woff") return void res.writeHead(200, { "Content-Type": "font/woff" }).end(FONT);
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" })
      .end(`<!doctype html><style>${css}\nh1 { font-family: Roboto, serif; }</style><h1>Roboto</h1>`);
  });
  await new Promise<void>((r) => server.listen(0, "127.0.0.1", r));
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(`http://127.0.0.1:${(server.address() as AddressInfo).port}/`);
  await page.waitForTimeout(500);
  const rule = await page.evaluate(() => {
    const r = document.styleSheets[0].cssRules[0] as CSSFontFaceRule;
    return { cssText: r.cssText, fonts: document.fonts.size };
  });
  console.log(`${name}:\n  правило після розбору: ${rule.cssText}\n  шрифтів у document.fonts: ${rule.fonts}\n  запити: ${requests.join(", ")}`);
  await browser.close();
  server.close();
}
```

```text
$ node src/lab/f5-d04/docs/font-face.ts
дослівно:
  правило після розбору: @font-face { }
  шрифтів у document.fonts: 0
  запити: /
виправлено:
  правило після розбору: @font-face { font-family: Roboto; src: url("/fonts/roboto.woff") format("woff"); font-display: swap; }
  шрифтів у document.fonts: 1
  запити: /, /fonts/roboto.woff
```

Дослівний приклад браузер розібрав як порожнє правило `@font-face { }`: шрифтів у `document.fonts` нуль, і запиту на
файл шрифту сервер навіть не отримав. Виправлена версія дала один шрифт і запит `/fonts/roboto.woff`. Тож скопійоване
зі статті правило тихо не працює, без жодної помилки в консолі. Ідея розділу при цьому правильна. Таблиця під
прикладом показує тривалість періодів для кожного значення, а примітка нижче пояснює, що `swap` малює текст найшвидше,
хоча, як і `auto`, `block` та `fallback`, може дати зсув, коли шрифт підміниться.

## React: `preload`, `preconnect`, `prefetchDNS`

**Де читати:** [react.dev/reference/react-dom/preload](https://react.dev/reference/react-dom/preload),
[react.dev/reference/react-dom/preconnect](https://react.dev/reference/react-dom/preconnect),
[react.dev/reference/react-dom/prefetchDNS](https://react.dev/reference/react-dom/prefetchDNS).

**Що це за текст.** Три короткі довідкові сторінки функцій з `react-dom`, що дають браузеру підказки з компонента.

Усі три побудовано однаково: `Reference` з параметрами і застереженнями, потім `Usage` з прикладами виклику під час
рендеру, в обробнику події і в серверному рендерингу. `preload(href, options)` має обов'язкову опцію `as`, тип файла,
і необов'язкові `crossOrigin`, `type`, `fetchPriority`, `imageSrcSet`. Розділ `Preloading an image` показує, як з
`imageSrcSet` і `imageSizes` браузер вибирає розмір зображення під екран. Блок теорії «Підказки з компонента» показує,
що для шрифту React сам додає `crossorigin=""`.

Застереження на сторінках однакові й важливі. Повторні виклики з тією самою адресою нічого не додають. У браузері
функції можна викликати будь-де, а під час серверного рендерингу — лише під час рендеру компонента. Сторінка
`prefetchDNS` додає, що підказка для сервера, з якого віддано саму сторінку, нічого не дає, а `prefetchDNS` дешевший
за `preconnect`, коли серверів багато.

## React: `<link>`

**Де читати:** [react.dev/reference/react-dom/components/link](https://react.dev/reference/react-dom/components/link).

**Що це за текст.** Довідкова сторінка вбудованого компонента `<link>` і того, як React 19 переносить його в `<head>`.

Розділ `Special rendering behavior` каже, що `<link>`, відрендерений будь-де в дереві, React кладе в `<head>`.
Винятків три: таблиця стилів без пропа `precedence`, `<link>` з `itemProp` і `<link>` з обробниками `onLoad` чи
`onError`. Проп `precedence` каже React, у якому порядку ставити таблиці стилів у `<head>`, а `itemProp` — атрибут
мікророзмітки, якою сторінка описує свій вміст для пошукових систем; такий `<link>` належить до свого місця в тексті.
Розділ `Special behavior for stylesheets` пояснює, що компонент з таблицею стилів призупиняється, поки стилі
вантажаться, а однакові посилання React залишає в одному екземплярі. Для дня важливий перший розділ: підказку чи
значок сторінка може дати з власного компонента, і в DOM вона опиниться там, де їй місце.

## Запитання для перевірки

**1. Чому зображення LCP без `fetchpriority` може чекати?**

<details><summary>Відповідь</summary>

Браузер спершу дає зображенням низький пріоритет, доки не побудує макет і не дізнається, яке з них на першому екрані.

</details>

**2. Що знайшло дослідження WordPress про ліниве завантаження?**

<details><summary>Відповідь</summary>

`loading="lazy"` на зображеннях першого екрана погіршував LCP; виправлення, яке вантажить їх одразу, а ліниво лише
решту, дало кращий LCP.

</details>

**3. Чим `optional` відрізняється від `swap`?**

<details><summary>Відповідь</summary>

`swap` підміняє запасний шрифт власним будь-коли, щойно той приїде. `optional` не підміняє зовсім: власний шрифт
застосовується, лише якщо встиг майже одразу.

</details>

**4. Що сталося з прикладом `@font-face` зі статті `Best practices for fonts`, запущеним дослівно?**

<details><summary>Відповідь</summary>

Браузер розібрав його як порожнє правило, бо без крапок з комою вся декларація стала неправильною. Шрифту в
`document.fonts` не було, і файл навіть не запитали.

</details>

**5. Де опиниться `<link rel="icon">`, відрендерений усередині компонента сторінки?**

<details><summary>Відповідь</summary>

У `<head>`: React 19 переносить туди `<link>` з будь-якого місця дерева, крім трьох винятків з розділу `Special
rendering behavior`.

</details>

---

Розбір написано для цього плану. Він спирається на довідники React і MDN, статті web.dev і власний запуск прикладу
`@font-face`. Тексти переказано своїми словами, а права на них належать їхнім авторам.
