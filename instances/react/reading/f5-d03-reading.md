# Розбір читання. Фаза 5, день 3. Метрики

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні шість текстів. П'ять статей з сайту web.dev, який веде команда Chrome: `Web Vitals`, `Largest
Contentful Paint (LCP)`, `Interaction to Next Paint (INP)`, `Cumulative Layout Shift (CLS)` і `Why lab and field data
can be different (and what to do about it)`. І README бібліотеки web-vitals. Читайте в такому порядку: спершу лекцію,
потім `Web Vitals`, потім три статті про метрики, потім README, а статтю про лабораторію і поле наостанок. `Web
Vitals` займе 10 хвилин, кожна стаття про метрику по 15, README 15, остання стаття 15.

Сервер `webdev-docs` тримає статті web.dev і README web-vitals 6.2.3. У нашому запуску стояли web-vitals 6.2.3 і
Lighthouse 13.8.0, а браузером був Chromium 160. Запускали ми два приклади README, дослівно, у Chromium: з розділу
`Basic usage` і з розділу `Send the results to an analytics endpoint`. Другий у дослівному вигляді не працює, і нижче
видно чому.

## web.dev: `Web Vitals`

**Де читати:** [web.dev/articles/vitals](https://web.dev/articles/vitals).

**Що це за текст.** Вступна стаття: що таке Web Vitals, які з них головні і чим їх міряти.

**Якщо часу мало,** прочитайте `Core Web Vitals` і `Tools to measure and report Core Web Vitals`.

Розділ `Core Web Vitals` називає три метрики, LCP, INP і CLS, і для кожної дає поріг «добре» та нагадування дивитися
на 75-й перцентиль. Підрозділ `Lifecycle` пояснює, що метрика проходить три стадії: експериментальна, очікувана і
стабільна. Усі три сьогоднішні метрики стабільні. INP став стабільним, замінивши стару метрику FID, яка міряла лише
затримку першої дії; тому в старих статтях ви ще побачите FID.

Розділ `Tools to measure and report Core Web Vitals` ділить інструменти на польові і лабораторні. Польові збирають
дані справжніх людей: звіт Chrome User Experience Report, PageSpeed Insights, звіт у Search Console. Лабораторні
працюють на вашому комп'ютері: Lighthouse і інструменти розробника Chrome. Таблиця там показує, що INP у лабораторії
не міряється, і саме тому план просить міряти його вручну.

## web.dev: `Largest Contentful Paint (LCP)`

**Де читати:** [web.dev/articles/lcp](https://web.dev/articles/lcp).

**Що це за текст.** Повний опис метрики: що вважається найбільшим елементом, коли LCP повідомляють і як його міряти.

**Якщо часу мало,** прочитайте `What is a good LCP score?`, `What elements are considered?` і `When is largest
contentful paint reported?`.

`What is a good LCP score?` дає пороги: до 2,5 с добре, понад 4 с погано. `What elements are considered?` перелічує,
що бере участь: зображення, зображення в SVG, постер відео, фонове зображення через `url()` і блоки з текстом. Нижче є
перелік того, що Chromium навмисно пропускає: невидимі елементи з прозорістю 0, елементи на весь екран, які схожі на
фон, і зображення-заглушки з малою ентропією, тобто майже без деталей.

`When is largest contentful paint reported?` пояснює, чому кандидатів буває кілька: браузер повідомляє нового
кандидата щоразу, коли намальовано більший елемент, і перестає, щойно людина клацнула, натиснула клавішу чи
прокрутила. Блоки теорії «Що стає LCP» і «LCP після першого клацання» показують обидва правила в Chromium.

## web.dev: `Interaction to Next Paint (INP)`

**Де читати:** [web.dev/articles/inp](https://web.dev/articles/inp).

**Що це за текст.** Опис метрики відгуку: які дії рахуються, як із них виходить одне число і як його міряти.

**Якщо часу мало,** прочитайте `What is INP?`, `What is a good INP score?` і `What's in an interaction?`.

`What is INP?` каже, що INP спостерігає всі клацання, дотики й натискання клавіш за весь візит і повідомляє найгіршу
взаємодію, відкидаючи по одній найгіршій на кожні п'ятдесят. Прокрутка і наведення миші сюди не входять. `What is a
good INP score?` дає пороги: до 200 мс добре, понад 500 мс погано.

`What's in an interaction?` розбирає три відрізки взаємодії: затримку вводу, обробку і показ. На схемі видно, що
відрізки йдуть один за одним, і довгий будь-який з них робить дію повільною. Блок теорії «Затримка вводу» показує
перший відрізок окремо: обробник миттєвий, а INP понад 300 мс. Розділ `How to measure INP` пояснює, що в лабораторії
INP залежить від того, які дії ви зробили під час заміру, і радить спершу знайти повільні дії в польових даних.

## web.dev: `Cumulative Layout Shift (CLS)`

**Де читати:** [web.dev/articles/cls](https://web.dev/articles/cls).

**Що це за текст.** Опис метрики стабільності макета: що таке зсув, як рахується його оцінка і як зсуви складаються в
CLS.

**Якщо часу мало,** прочитайте `What is CLS?`, `What is a good CLS score?` і `Layout shifts in detail`.

`What is CLS?` — найважливіший абзац для дня. CLS — найбільший сплеск оцінок зсувів, де сплеск — це зсуви з паузами
менше секунди, загалом до п'яти секунд. Врізка `Caution` нагадує, що раніше CLS був сумою всіх зсувів за життя
сторінки. Тому план дня в першій редакції писав «сума несподіваних зсувів»; лекція і загадка теорії показують, як воно
є зараз.

`Layout shifts in detail` пояснює формулу оцінки: частка впливу, помножена на частку відстані. Частка впливу — яку
частину екрана займали елементи, що зсунулися, до і після зсуву разом. Частка відстані — на яку частину більшого
розміру екрана вони посунулися. Підрозділ `Expected versus unexpected layout shifts` уточнює, що зсуви протягом
півсекунди після дії людини не рахуються: людина сама їх спричинила.

## README `web-vitals`

**Де читати:** [github.com/GoogleChrome/web-vitals](https://github.com/GoogleChrome/web-vitals).

**Що це за текст.** Опис бібліотеки: як поставити, як викликати функції метрик, які налаштування є і як відправити
виміри на сервер.

**Якщо часу мало,** прочитайте `Basic usage`, `Report the value on every change` і `Send the results to an analytics
endpoint`.

`Basic usage` дає найкоротший приклад: три виклики з `console.log`. Ми запустили його дослівно. Сторінки README не
показує, тож ми додали найпростішу, з кнопкою, щоб було що клацнути:

Файл `spa/src/lab/f5-d03/docs/main.js`:

```js
import {onCLS, onINP, onLCP} from 'web-vitals';

onCLS(console.log);
onINP(console.log);
onLCP(console.log);
```

Файл `spa/src/lab/f5-d03/docs/index.html`, відкрийте його в браузері за адресою `http://localhost:5173/src/lab/f5-d03/docs/index.html`:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <title>Basic usage</title>
  </head>
  <body>
    <h1>Приклад з README web-vitals</h1>
    <button>Клацніть мене</button>
    <script type="module" src="./main.js"></script>
  </body>
</html>
```

Команди для термінала, з теки `spa`:

```bash
npx vite build --config src/lab/f5-d03/vite.config.ts --mode docs
npx vite preview --config src/lab/f5-d03/vite.config.ts --mode docs
```

Перша команда збирає сторінку в теку `dist-docs`, друга віддає збірку на `http://127.0.0.1:5190/`. Скрипт для
Chromium відкрив цю адресу, почекав, клацнув кнопку і потім сховав вкладку так, як це робить браузер, коли людина
перемикається на іншу: властивість `document.visibilityState` стає `hidden`, і приходить подія `visibilitychange`.
`console.log` друкує цілий об'єкт виміру, тож скрипт показує лише три поля. Скрипт говорить із Chromium через протокол
інструментів розробника тим самим клієнтом `cdp.mjs`, що й скрипти лекції; перед запуском мають працювати Chrome з
відкритим протоколом і `vite preview`.

Файл `spa/src/lab/f5-d03/docs/chrome-readme.mjs`, запуск з теки `spa`: `node src/lab/f5-d03/docs/chrome-readme.mjs http://127.0.0.1:5190/`:

```js
// Приклад Basic usage з README web-vitals у Chrome: що з'являється в консолі одразу, після клацання і після того,
// як вкладку сховали. console.log друкує цілий об'єкт виміру, а скрипт показує з нього лише три поля.
// Chrome з відкритим протоколом і vite preview на порту 5190 мають уже працювати.
// Запуск з теки spa: node src/lab/f5-d03/docs/chrome-readme.mjs http://127.0.0.1:5190/
import { openPage } from "../cdp.mjs";

const page = await openPage();
const lines = [];
page.on((m) => {
  if (m.method !== "Runtime.consoleAPICalled") return;
  // Об'єкт з консолі приходить як короткий опис його полів: preview.properties.
  const props = m.params.args[0]?.preview?.properties ?? [];
  const get = (k) => props.find((x) => x.name === k)?.value;
  lines.push(`console.log: {name: ${get("name")}, value: ${get("value")}, rating: ${get("rating")}, …}`);
});
await page.goto(process.argv[2]);
await page.sleep(1500);
console.log(`через 1500 мс рядків у консолі: ${lines.length}`);
const box = await page.evaluate(
  `(() => { const r = document.querySelector("button").getBoundingClientRect(); return [r.x + 5, r.y + 5]; })()`,
);
for (const type of ["mousePressed", "mouseReleased"])
  await page.send("Input.dispatchMouseEvent", { type, x: box[0], y: box[1], button: "left", clickCount: 1 });
await page.sleep(1500);
console.log(`після клацання: ${lines.length}`);
for (const l of lines) console.log("  " + l);
const before = lines.length;
// Так сторінка бачить перемикання на іншу вкладку: visibilityState стає hidden і приходить подія visibilitychange.
await page.evaluate(
  `Object.defineProperty(document, "visibilityState", { value: "hidden", configurable: true }); document.dispatchEvent(new Event("visibilitychange"))`,
);
await page.sleep(500);
console.log("після того, як вкладку сховали:");
for (const l of lines.slice(before)) console.log("  " + l);
await page.close();
process.exit(0);
```

```text
$ node src/lab/f5-d03/docs/chrome-readme.mjs http://127.0.0.1:5190/
через 1500 мс рядків у консолі: 0
після клацання: 1
  console.log: {name: LCP, value: 40, rating: good, …}
після того, як вкладку сховали:
  console.log: {name: INP, value: 0, rating: good, …}
  console.log: {name: CLS, value: 0, rating: good, …}
```

Повторні запуски дали INP 8 і 16 замість 0, а решта рядків збіглася. Значення INP тут — тривалість єдиного короткого
клацання, і вона від запуску до запуску різна.

Усе відбулося так, як описує абзац під прикладом. Поки сторінка просто відкрита, у консолі нічого немає. Після
клацання прийшов LCP: людина взаємодіяла, тож кандидатів більше не буде, і значення стало остаточним. INP і CLS
прийшли, коли вкладку сховали. Абзац у README радить саме це: якщо значень у консолі немає, перемкнути вкладку і
повернутися. Друга частина розділу каже, що виклик може статися більше одного разу, наприклад після повернення на
сторінку кнопкою «Назад».

Там само стоїть попередження, яке повторює лекція: не викликайте функції метрик повторно на одній сторінці без
причини, бо кожна ставить спостерігача на весь час її життя. Пастка практики показує, що буває, коли виклик опиняється
в ефекті компонента.

`Report the value on every change` описує налаштування `reportAllChanges: true`, яке бере лекція для консолі. Врізка
під ним уточнює, що бібліотека повідомляє лише тоді, коли значення метрики змінилося: новий зсув, що не збільшив CLS,
повідомлення не дасть. Саме тому в загадці теорії другий, менший сплеск не дав нового рядка CLS.

`Send the results to an analytics endpoint` показує, як відправляти виміри на сервер через `navigator.sendBeacon`.
Цей метод браузера надсилає невеликий запит POST і працює навіть тоді, коли сторінку закривають. Сьогодні це не
потрібно, але саме так польові дані збирають у справжніх застосунках. Ми запустили і цей приклад дослівно.

Файл `spa/src/lab/f5-d03/docs/analytics/main.js`:

```js
import {onCLS, onINP, onLCP} from 'web-vitals';

function sendToAnalytics(metric) {
  const body = JSON.stringify({
    name: metric.name,
    value: metric.value,
    id: metric.id,

    // Override the page location for soft nav support
    page_location: navigationURL,

    // Include additional data as needed...
  });

  // Use `navigator.sendBeacon()` to send the data, which supports
  // sending while the page is unloading.
  navigator.sendBeacon('/analytics', body);
}

onCLS(sendToAnalytics);
onINP(sendToAnalytics);
onLCP(sendToAnalytics);
```

Змінна `navigationURL` у прикладі ніде не оголошена. Абзац README про переходи без перезавантаження сторінки,
`Report metrics for soft navigations`, пояснює, що адреса, до якої належить вимір, лежить у полі `navigationURL`
самого виміру, тобто в `metric.navigationURL`. Щоб перевірити саме це, ми зробили копію прикладу, де змінено лише один
рядок:

Файл `spa/src/lab/f5-d03/docs/analytics/fixed.js`, той самий приклад з `metric.navigationURL`:

```js
import {onCLS, onINP, onLCP} from 'web-vitals';

function sendToAnalytics(metric) {
  const body = JSON.stringify({
    name: metric.name,
    value: metric.value,
    id: metric.id,

    // Override the page location for soft nav support
    page_location: metric.navigationURL,

    // Include additional data as needed...
  });

  // Use `navigator.sendBeacon()` to send the data, which supports
  // sending while the page is unloading.
  navigator.sendBeacon('/analytics', body);
}

onCLS(sendToAnalytics);
onINP(sendToAnalytics);
onLCP(sendToAnalytics);
```

Сторінки до обох варіантів однакові, різняться лише заголовком і файлом скрипта.

Файл `spa/src/lab/f5-d03/docs/analytics/index.html`:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <title>Send the results to an analytics endpoint</title>
  </head>
  <body>
    <h1>Приклад з README дослівно</h1>
    <button>Клацніть мене</button>
    <script type="module" src="./main.js"></script>
  </body>
</html>
```

Файл `spa/src/lab/f5-d03/docs/analytics/fixed.html`:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <title>Send the results to an analytics endpoint</title>
  </head>
  <body>
    <h1>Приклад з README з metric.navigationURL</h1>
    <button>Клацніть мене</button>
    <script type="module" src="./fixed.js"></script>
  </body>
</html>
```

Сервера, який приймає `/analytics`, у прикладі немає, і він не потрібен: скрипт для Chromium дивиться не на відповідь,
а на сам запит. Кожен запит сторінки браузер описує подією `Network.requestWillBeSent`, а тіло запиту лежить у її полі
`postData`. Помилку, яку ніхто не перехопив, браузер повідомляє подією `Runtime.exceptionThrown`. Сторінки віддає
сервер розробки Vite: команда `npx vite` з теки `spa` відкриває його на `http://localhost:5173/`, і він сам знаходить
пакет `web-vitals` за коротким іменем з `import`.

Файл `spa/src/lab/f5-d03/docs/analytics/chrome-beacon.mjs`, запуск з теки `spa`: `node src/lab/f5-d03/docs/analytics/chrome-beacon.mjs http://localhost:5173/src/lab/f5-d03/docs/analytics/index.html`:

```js
// Приклад Send the results to an analytics endpoint з README web-vitals у Chrome: які запити на /analytics
// пішли з тілом і які помилки впали на сторінці. Скрипт клацає кнопку і ховає вкладку, як людина, що пішла.
// Chrome з відкритим протоколом і сервер розробки Vite (npx vite, порт 5173) мають уже працювати.
// Запуск з теки spa: node src/lab/f5-d03/docs/analytics/chrome-beacon.mjs http://localhost:5173/src/lab/f5-d03/docs/analytics/index.html
import { openPage } from "../../cdp.mjs";

const page = await openPage();
const lines = [];
page.on((m) => {
  // Кожен запит сторінки браузер описує подією Network.requestWillBeSent; тіло POST лежить у postData.
  if (m.method === "Network.requestWillBeSent" && m.params.request.url.endsWith("/analytics"))
    lines.push(`запит ${m.params.request.method} /analytics: ${m.params.request.postData}`);
  // Помилку, яку ніхто не перехопив, браузер повідомляє подією Runtime.exceptionThrown.
  if (m.method === "Runtime.exceptionThrown")
    lines.push(`помилка: ${m.params.exceptionDetails.exception?.description?.split("\n")[0]}`);
});
await page.goto(process.argv[2]);
await page.sleep(1500);
const box = await page.evaluate(
  `(() => { const r = document.querySelector("button").getBoundingClientRect(); return [r.x + 5, r.y + 5]; })()`,
);
for (const type of ["mousePressed", "mouseReleased"])
  await page.send("Input.dispatchMouseEvent", { type, x: box[0], y: box[1], button: "left", clickCount: 1 });
await page.sleep(1500);
await page.evaluate(
  `Object.defineProperty(document, "visibilityState", { value: "hidden", configurable: true }); document.dispatchEvent(new Event("visibilitychange"))`,
);
await page.sleep(1000);
for (const l of lines) console.log(l);
console.log(`усього рядків: ${lines.length}`);
await page.close();
process.exit(0);
```

```text
$ node src/lab/f5-d03/docs/analytics/chrome-beacon.mjs http://localhost:5173/src/lab/f5-d03/docs/analytics/index.html
помилка: ReferenceError: navigationURL is not defined
помилка: ReferenceError: navigationURL is not defined
усього рядків: 2
```

Дослівний приклад не відправив нічого. Кожен вимір, який бібліотека встигла повідомити, закінчився тією самою
помилкою ще до виклику `sendBeacon`. Помилка не видна, поки не відкрити консоль, тож на справжньому сайті такий код
мовчки не збирав би жодного виміру.

Той самий файл `chrome-beacon.mjs` з адресою копії, запуск з теки `spa`: `node src/lab/f5-d03/docs/analytics/chrome-beacon.mjs http://localhost:5173/src/lab/f5-d03/docs/analytics/fixed.html`:

```text
$ node src/lab/f5-d03/docs/analytics/chrome-beacon.mjs http://localhost:5173/src/lab/f5-d03/docs/analytics/fixed.html
запит POST /analytics: {"name":"LCP","value":32,"id":"v6-1797307256842-1054188067981","page_location":"http://localhost:5173/src/lab/f5-d03/docs/analytics/fixed.html"}
запит POST /analytics: {"name":"INP","value":16,"id":"v6-1797307256841-9603547626000","page_location":"http://localhost:5173/src/lab/f5-d03/docs/analytics/fixed.html"}
запит POST /analytics: {"name":"CLS","value":0,"id":"v6-1797307256851-4995482634422","page_location":"http://localhost:5173/src/lab/f5-d03/docs/analytics/fixed.html"}
усього рядків: 3
```

З `metric.navigationURL` пішли три запити, по одному на метрику, з адресою сторінки в полі `page_location`. LCP пішов
після клацання, INP і CLS — коли вкладку сховали. Поле `id` від запуску до запуску інше: бібліотека дає кожному
виміру нове ім'я, щоб сервер міг відрізнити повторні повідомлення того самого виміру від нових. Значення теж різні,
як і в першому прикладі. Скрипт чекає півтори секунди після клацання: з паузою в одну секунду запис про клацання ще не
встигав дійти до бібліотеки, і запиту з INP не було.

## web.dev: `Why lab and field data can be different (and what to do about it)`

**Де читати:**
[web.dev/articles/lab-and-field-data-differences](https://web.dev/articles/lab-and-field-data-differences).

**Що це за текст.** Стаття про те, чому Lighthouse і польові дані дають для тієї самої сторінки різні числа, з
причинами для кожної метрики.

**Якщо часу мало,** прочитайте `Lab data versus field data` і `Why lab and field data are different`.

`Lab data versus field data` дає означення. Лабораторні дані — виміри в контрольованих умовах із заданими мережею і
пристроєм; їх мета — повторюваність. Польові дані — виміри справжніх людей на їхніх пристроях; їх мета — показати, як
було насправді. Обидва види потрібні: лабораторія допомагає знайти і виправити причину, поле — переконатися, що людям
стало краще.

`Why lab and field data are different` іде по метриках. Для LCP: інші мережа і пристрій, кеш, розмір екрана,
персоналізований вміст і те, що в полі LCP зупиняється на першій дії людини. Для INP: у лабораторії взаємодій часто
немає зовсім, а TBT, яким Lighthouse його замінює, не враховує поведінки людини. Для CLS: у полі зсуви трапляються під
час прокрутки і пізніше за завантаження, а в лабораторії Lighthouse дивиться лише на завантаження. Таблиця в лекції,
де Lighthouse дає LCP 3892 мс, а консоль 664 мс, — приклад першої причини.

Останній розділ, `What to do when the results are different`, радить вважати польові дані головними, а лабораторні —
способом відтворити й налагодити проблему.

## Запитання для перевірки

**1. Яка метрика замінила FID і чим вона відрізняється?**

<details><summary>Відповідь</summary>

INP. FID міряв лише затримку першої дії, а INP — повну тривалість усіх дій візиту і повідомляє найгіршу.

</details>

**2. Чому браузер перестає шукати кандидатів LCP після клацання?**

<details><summary>Відповідь</summary>

Те, що з'явилось після дії людини, могло з'явитися через саму дію. LCP має описувати завантаження, а не відповідь на
дію.

</details>

**3. Що увійде в CLS: зсув через 200 мс після клацання людини чи зсув, коли прийшов банер?**

<details><summary>Відповідь</summary>

Лише зсув через банер. Зсуви протягом півсекунди після дії людини вважаються очікуваними і в CLS не входять.

</details>

**4. Чому приклад `Basic usage` нічого не друкує, поки сторінка просто відкрита?**

<details><summary>Відповідь</summary>

Без `reportAllChanges` бібліотека повідомляє лише остаточні значення. LCP стає остаточним після першої дії людини, а
INP і CLS — коли вкладку ховають.

</details>

**5. Чому дослівний приклад `Send the results to an analytics endpoint` нічого не відправляє?**

<details><summary>Відповідь</summary>

Він звертається до змінної `navigationURL`, якої ніде немає, і падає з `ReferenceError` ще до `sendBeacon`. Адреса
виміру лежить у полі `metric.navigationURL`; з ним приклад відправляє три запити.

</details>

**6. Що радить стаття про лабораторію і поле, коли числа розходяться?**

<details><summary>Відповідь</summary>

Вважати польові дані головними, бо вони описують справжніх людей, а лабораторію використовувати, щоб відтворити
проблему і перевірити виправлення.

</details>

---

Розбір написано для цього плану. Він спирається на статті web.dev, README бібліотеки web-vitals і власний запуск
прикладу з README. Тексти переказано своїми словами, а права на них належать їхнім авторам.
