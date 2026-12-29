# Розбір читання. Фаза 5, день 6. Викот статики як слід

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні п'ять текстів з трьох джерел. З документації Vite — `Deploying a Static Site` і розділ
`build.sourcemap` сторінки `Build Options`. З RFC 9111 — розділ 5 `Field Definitions`, а з нього підрозділ 5.2
`Cache-Control`. З web.dev — стаття `Prevent unnecessary network requests with the HTTP Cache` і практичне заняття
`Configuring HTTP caching behavior`. Читайте в такому порядку: спершу лекцію, потім статтю web.dev і практичне
заняття, потім RFC 9111 як довідник до них, а сторінки Vite наостанок. Стаття займе 20 хвилин, розділ RFC 15,
сторінки Vite по 5.

Сервер `vite-docs` тримає документацію Vite 8, сервер `webstandards-docs` — стандарти вебу, серед них RFC 9111, сервер
`webdev-docs` — статті web.dev. Для свого хостингу є ще сервери `cloudflare-docs`, `netlify-docs` і `vercel-docs`. У
нашому запуску стояли Vite 8.3.6 і Node 24.22.0. Запускали ми приклад з розділу `Configure caching headers for the
versioned URLs` практичного заняття web.dev `Configuring HTTP caching behavior`, правило заголовків для Express,
дослівно.

## web.dev: `Prevent unnecessary network requests with the HTTP Cache`

**Де читати:** [web.dev/articles/http-cache](https://web.dev/articles/http-cache).

**Що це за текст.** Стаття про кеш браузера: які заголовки є, як браузер їх читає і які значення ставити різним
файлам.

**Якщо часу мало,** прочитайте `Which response header values should you use?` з двома підрозділами: `Long-lived
caching for versioned URLs` і `Server revalidation for unversioned URLs`.

`Long-lived caching for versioned URLs` — про файли з відбитком або версією в адресі: їм ставлять `max-age=31536000`,
і стаття називає рік найбільшим значенням, яке має сенс. Тут же примітка про `immutable`: додаткова оптимізація, яку
деякі браузери ігнорують. `Server revalidation for unversioned URLs` — про HTML і все, що не має версії в адресі.
Стаття прямо каже, що для таких адрес одного HTTP-кешу мало, і перелічує `no-cache`, `no-store`, `private`, `public`.
Головне речення про `no-cache`: браузер мусить перевіряти копію в сервера щоразу, перш ніж її використати. Далі стаття
пояснює `ETag` і `Last-Modified`, тобто чим браузер перевіряє копію. Розділ `Flowchart` наприкінці збирає все в одне
дерево рішень.

Стаття пише про webpack як про інструмент, що додає відбитки в імена файлів. У нашому проєкті те саме робить Vite: усе
в `dist/assets/` має хеш в імені.

## web.dev, практичне заняття: `Configuring HTTP caching behavior`

**Де читати:** [web.dev/articles/codelab-http-cache](https://web.dev/articles/codelab-http-cache).

**Що це за текст.** Практичне заняття до статті: сервер на Express віддає сторінку й файли, а ви додаєте правила кешу.
Express — поширена бібліотека для вебсерверів на Node; `express.static` у ній віддає файли з теки.

**Якщо часу мало,** прочитайте `Configure caching headers for the versioned URLs`.

Розділ показує одне правило на два випадки: файлам, що закінчуються на `.html`, — `no-cache`, файлам, в імені яких
регулярний вираз знаходить вісім шістнадцяткових символів між крапками, — `max-age=31536000`. Шістнадцяткові символи —
цифри від 0 до 9 і літери від a до f, якими записують хеші. Цей код ми запустили дослівно на нашій збірці. Express у
`spa` немає, і ставити його заради одного прикладу ми не стали: функцію `setHeaders` з прикладу скрипт викликає
напряму, з відповіддю-заглушкою, для кожного файла теки `dist` бібліотеки. Заглушка — маленький об'єкт, що вдає
справжній: тут у нього є лише метод `setHeader`, який записує заголовок у звичайний об'єкт. Теку `dist` скрипт читає
ту, що лишилася після останньої збірки; після `old-tab.ts` з лекції це версія 2.

Файл `spa/src/lab/f5-d06/docs/codelab-rule.ts`, запуск з теки `spa` після збірки бібліотеки: `node src/lab/f5-d06/docs/codelab-rule.ts`:

```ts
// Дослівний приклад з практичного заняття web.dev «Configuring HTTP caching behavior», розділ «Configure caching
// headers for the versioned URLs». Express у spa немає, тож перед прикладом стоять дві заглушки: express.static
// лише повертає свої налаштування, а app.use їх зберігає. Після прикладу скрипт викликає setHeaders з прикладу для
// кожного файла теки dist бібліотеки і друкує, який Cache-Control отримав файл.
// Запуск з теки spa після збірки бібліотеки: node src/lab/f5-d06/docs/codelab-rule.ts
import { readdirSync } from "node:fs";
import { join, relative } from "node:path";

type Options = { etag: boolean; lastModified: boolean; setHeaders: (res: { setHeader(k: string, v: string): void }, path: string) => void };
let captured: Options | undefined;
const express = { static: (dir: string, options: Options) => (void dir, options) };
const app = { use: (options: Options) => { captured = options; } };

// Приклад web.dev, дослівно:
app.use(express.static('public', {
  etag: true, // Just being explicit about the default.
  lastModified: true,  // Just being explicit about the default.
  setHeaders: (res, path) => {
    const hashRegExp = new RegExp('\\.[0-9a-f]{8}\\.');

    if (path.endsWith('.html')) {
      // All of the project's HTML files end in .html
      res.setHeader('Cache-Control', 'no-cache');
    } else if (hashRegExp.test(path)) {
      // If the RegExp matched, then we have a versioned URL.
      res.setHeader('Cache-Control', 'max-age=31536000');
    }
  },
}));

// Кінець прикладу.

const dist = join(import.meta.dirname, "../app/dist");
const walk = (d: string): string[] => readdirSync(d, { withFileTypes: true })
  .flatMap((e) => (e.isDirectory() ? walk(join(d, e.name)) : [join(d, e.name)]));
for (const file of walk(dist)) {
  const headers: Record<string, string> = {};
  captured!.setHeaders({ setHeader: (k, v) => { headers[k] = v; } }, file);
  console.log(`${relative(dist, file)} → ${headers["Cache-Control"] ?? "Cache-Control не задано"}`);
}
```

```text
$ node src/lab/f5-d06/docs/codelab-rule.ts
assets/About-PJvpYz7U.js → Cache-Control не задано
assets/About-PJvpYz7U.js.map → Cache-Control не задано
assets/index-CWMicxrg.js → Cache-Control не задано
assets/index-CWMicxrg.js.map → Cache-Control не задано
index.html → no-cache
```

Правило впізнало лише `index.html`. Жоден файл з `assets/` не отримав `Cache-Control`: Vite ставить хеш через дефіс,
`About-PJvpYz7U.js`, і в ньому є великі літери, а регулярний вираз з прикладу шукає вісім малих шістнадцяткових
символів між двома крапками, як у webpack. Файли без `Cache-Control` браузер кешуватиме за власною евристикою, тобто
за наближеним правилом, яке сам виводить з інших заголовків, як у блоці теорії «Без заголовка — теж кеш». Висновок:
правило пишуть під свою збірку, і для Vite найпростіше розпізнавати файли з хешем за текою `assets/`, як `rules.ts` у
лекції.

## RFC 9111: `5. Field Definitions`, розділ 5.2 `Cache-Control`

**Де читати:** [rfc-editor.org/rfc/rfc9111#section-5.2](https://www.rfc-editor.org/rfc/rfc9111#section-5.2).

**Що це за текст.** Стандарт кешування HTTP. Розділ 5.2 перелічує директиви `Cache-Control` для запитів і для
відповідей.

**Якщо часу мало,** прочитайте у 5.2.2, директивах відповіді, підрозділи `max-age`, `no-cache`, `no-store` і `public`.

Мова стандарту суха, але кожна директива займає абзац. `max-age`: відповідь стає несвіжою, коли її вік перевищує число
секунд; число пишуть без лапок. `no-cache`: відповідь не можна використати для іншого запиту, не перевіривши її в
сервера, — саме це показує загадка теорії. `no-store`: не зберігати взагалі. `public`: кешувати можуть будь-які кеші,
навіть там, де інакше заборонено; стандарт окремо каже, що для звичайної відповіді ця директива нічого не додає. Для
випадку без `Cache-Control` зазирніть ще в розділ 4.2.2 `Calculating Heuristic Freshness`: кеш може сам призначити
термін свіжості, наприклад за `Last-Modified`. Директиви `immutable` у RFC 9111 немає: її визначає окремий документ, а
розділ 5.2.3 `Extension Directives` пояснює, що кеш ігнорує директиви, яких не знає.

## Vite: `Deploying a Static Site`

**Де читати:** [vite.dev/guide/static-deploy](https://vite.dev/guide/static-deploy).

**Що це за текст.** Інструкція, як зібрати застосунок і викласти теку `dist` на різні хостинги.

**Якщо часу мало,** прочитайте `Building the App` і `Testing the App Locally`, а далі лише розділ свого хостингу.

`Building the App` нагадує, що `vite build` кладе все в `dist`, і саме цю теку викладають. `Testing the App Locally`
пояснює `vite preview`: сервер для перевірки збірки у себе, а не для людей. Розділи хостингів показують, як підключити
репозиторій; про заголовки кешу сторінка не пише, їх беруть з документації хостингу. Для Cloudflare, Netlify і Vercel
лекція показує по прикладу.

## Vite: `Build Options`, розділ `build.sourcemap`

**Де читати:** [vite.dev/config/build-options#build-sourcemap](https://vite.dev/config/build-options#build-sourcemap).

**Що це за текст.** Довідник параметрів збірки Vite; нам потрібен один абзац.

**Якщо часу мало,** прочитайте лише `build.sourcemap`.

Значення: `false` за замовчуванням, `true`, `"inline"` і `"hidden"`. З `true` поруч з кожним файлом коду з'являється
окремий `.map`. З `"inline"` карта вбудовується в сам файл коду як `data:`-адреса, тобто потрапляє до кожного
відвідувача; для продакшну це найгірший варіант. `"hidden"` працює як `true`, але прибирає з файлів коду коментарі, що
вказують на карти. Блок теорії «Карти коду» показує всі три головні значення на одній збірці.

## Запитання для перевірки

**1. Що каже директива `no-cache` у відповіді, за RFC 9111?**

<details><summary>Відповідь</summary>

Що збережену відповідь не можна використати для іншого запиту без перевірки в сервера. Зберігати її можна.

</details>

**2. Чому web.dev ставить HTML інше правило, ніж файлам з відбитком в імені?**

<details><summary>Відповідь</summary>

Адреса HTML не має версії і не змінюється між випусками, тож браузер мусить щоразу перевіряти, чи вміст той самий.
Файл з відбитком під тим самим ім'ям не зміниться ніколи.

</details>

**3. Чому правило з практичного заняття web.dev не впізнало жодного файла з `assets/` нашої збірки?**

<details><summary>Відповідь</summary>

Воно шукає вісім шістнадцяткових символів між крапками, а Vite ставить хеш через дефіс, і в хеші є великі літери, `-`
і `_`. Правило треба писати під свою збірку; найпростіше — за текою `assets/`.

</details>

**4. Чим `build.sourcemap: "inline"` гірший за `"hidden"` для продакшну?**

<details><summary>Відповідь</summary>

`"inline"` вбудовує карту в сам файл коду, тож її отримує кожен відвідувач, і прибрати її з викоту окремо не можна.

</details>
