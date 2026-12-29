# Лекція. Фаза 5, день 3. Метрики

План дня починається з речення про співбесіду: «сайт швидкий» нічого не означає, а «LCP був 3,1 с, став 1,8 с, ось що
я зробив» означає. Щоб так сказати, треба знати, що саме міряє кожне число, де його взяти і чому два інструменти дають
для тієї самої сторінки різні числа. Сьогодні ви навчитеся міряти три метрики, якими Google описує досвід людини на
сторінці: LCP, INP і CLS. Ви заміряєте їх двома способами: у лабораторії, тобто на своєму комп'ютері в заданих умовах,
і в полі, тобто в браузері, де сторінка справді працює. Читання займе близько 60 хвилин у двох частинах.

Числа й вивід у лекції отримано на React 19.3.1, Vite 8.3.6, web-vitals 6.2.3, Lighthouse 13.8.0, Playwright 1.66.0 і
Node 24.22.0. Сторінки ми відкривали в Chromium 160. Chromium — браузер з відкритим кодом, на якому зроблено Chrome;
цю його збірку поставив Playwright у лекції «Наскрізні тести». Браузер працював без вікна: ним керував скрипт, а
Lighthouse запускав той самий Chromium.

Практика дня — застосунок «Монети». Ви напишете функцію, що вмикає польові метрики, і функцію медіани за рецептом, а
потім заповните журнал вимірів для двох сторінок: три прогони Lighthouse, медіана LCP і CLS, INP типової дії і розмір
головного чанка. Чанк — це один файл JavaScript у збірці Vite, а головний чанк — той, з якого сторінка починає роботу:
браузер мусить завантажити його, перш ніж щось показати. Щоб не показувати розв'язку, лекція бере домашню бібліотеку з
попередніх днів.

**Після лекції ви зможете пояснити:**

- що міряють LCP, INP і CLS і які значення вважаються добрими;
- чому LCP може змінитися кілька разів під час завантаження і коли браузер перестає його шукати;
- з чого складається затримка взаємодії і чому INP — найгірша дія, а не перша;
- чому CLS — не сума всіх зсувів;
- як отримати ці числа в полі бібліотекою web-vitals і як у лабораторії Lighthouse;
- чому Lighthouse запускають у режимі mobile і беруть медіану трьох прогонів;
- чому лабораторні й польові числа розходяться і як цю різницю пояснити.

## Як читати цю лекцію

Лекція довга, тому її поділено на дві частини. Кожна частина розрахована на один підхід і містить досліди, які можна
запустити. Між частинами можна зупинитися на годину чи на день: друга частина починає з кількох речень про те, що з
першої для неї потрібне. Перша частина закінчується розділом «Що винести з частини 1» з кількома твердженнями, які
варто забрати з собою, і короткою зупинкою із запитаннями лише за цією частиною. Друга частина закінчується
запитаннями за всю лекцію.

Час у таблиці пораховано за обсягом тексту, по тисячі символів за хвилину, з округленням до п'яти хвилин угору. У час
першої частини входить вступ лекції і цей розділ, у час другої розділи від «Як перевірити самому» до кінця. Запуск
дослідів іде понад цей час.

| Частина | Назва | Про що вона | Час | Що ви вмієте після неї |
|---|---|---|---|---|
| 1 | Три метрики в полі | що таке LCP, INP і CLS і їхні пороги; дослідна сторінка з трьома вадами; бібліотека web-vitals; польові числа в Chrome при звичайному і сповільненому процесорі | 35 хвилин | пояснити кожну метрику і отримати її значення в консолі браузера |
| 2 | Lighthouse, журнал і розбіжності | лабораторні виміри Lighthouse; режими mobile і desktop; медіана трьох прогонів; TBT замість INP; чому лабораторія і поле розходяться; рядок журналу; запитання за всю лекцію | 25 хвилин | заповнити рядок журналу і пояснити, чому числа Lighthouse і консолі різні |

## Частина 1 з 2. Три метрики в полі

## Що й навіщо міряти

Швидкість сторінки людина відчуває в трьох місцях. Чи швидко з'явилось головне, заради чого вона прийшла. Чи швидко
сторінка відповіла, коли людина клацнула. І чи не стрибнуло щось під пальцем, коли вона вже читала чи збиралась
клацнути. Google описує ці три відчуття трьома метриками і називає їх Core Web Vitals, тобто головними показниками
сторінки. Стаття `Web Vitals` у примірнику `webdev` пояснює, що ці метрики міряють досвід людини, а не роботу сервера.

| Метрика | Що міряє | Добре | Треба покращити | Погано |
|---|---|---|---|---|
| LCP, Largest Contentful Paint | коли намальовано найбільший видимий елемент | до 2,5 с | від 2,5 до 4 с | понад 4 с |
| INP, Interaction to Next Paint | скільки минає від дії людини до наступного кадру, найгірша дія візиту | до 200 мс | від 200 до 500 мс | понад 500 мс |
| CLS, Cumulative Layout Shift | наскільки сильно зсувався макет без участі людини | до 0,1 | від 0,1 до 0,25 | понад 0,25 |

Пороги взято зі статей `Largest Contentful Paint (LCP)`, `Interaction to Next Paint (INP)` і `Cumulative Layout Shift
(CLS)`. Усі три статті радять дивитися на 75-й перцентиль. Перцентиль — це значення, нижче якого лежить задана частка
вимірів. 75-й перцентиль 2,1 с для LCP означає, що в трьох з чотирьох відвідувань LCP був не гірший за 2,1 с. Так
метрика описує досвід більшості людей, а не найщасливішого чи найневдалішого відвідування.

## LCP: найбільший елемент

LCP — момент, коли браузер намалював найбільший елемент, видимий на першому екрані. Найбільший означає з найбільшою
площею на екрані. Стаття `Largest Contentful Paint (LCP)` перелічує, які елементи беруть участь: зображення `<img>`,
зображення всередині SVG, постер відео, елемент з фоновим зображенням через `url()` і блок з текстом. Решту, наприклад
порожні блоки з кольором, браузер не рахує.

Найбільший елемент може змінюватися під час завантаження. Спершу з'являється заголовок, і він найбільший. Потім
приходить фото, воно більше, і LCP оновлюється. Браузер повідомляє про кожного нового кандидата, а остаточним стає
останній. Але шукати кандидатів він перестає, щойно людина клацнула чи прокрутила сторінку: те, що з'явилось після
дії, могло з'явитися через саму дію. Блоки теорії «Що стає LCP» і «LCP після першого клацання» показують обидва
випадки в Chromium.

## INP: від дії до кадру

Спершу два слова, без яких цей розділ не прочитати. Головний потік — це одна черга роботи сторінки: на ньому браузер
виконує ваш JavaScript, рахує положення елементів і малює їх, по одній справі за раз. Поки одна справа триває, решта
чекають. Кадр — одне намальоване зображення сторінки на екрані; браузер малює до шістдесяти кадрів на секунду, якщо
головний потік вільний.

Коли людина клацає, браузер проходить три відрізки. Затримка вводу: подія чекає, поки головний потік закінчить
попередню роботу. Обробка: виконуються ваші обробники події, наприклад `onClick`. Показ: браузер перераховує макет,
тобто положення і розміри всіх елементів, і малює наступний кадр. Тривалість взаємодії — сума трьох відрізків, від
натискання до кадру, у якому людина побачила відповідь.

INP — найгірша взаємодія за весь візит на сторінці. Стаття `Interaction to Next Paint (INP)` уточнює: якщо взаємодій
багато, на кожні п'ятдесят відкидають одну найгіршу, щоб один випадковий збій не визначав усе. У більшості візитів
взаємодій менше п'ятдесяти, тож INP — справді найгірша. Звідси важливий наслідок для вимірів: перша дія з малою
затримкою не означає малого INP, якщо пізніше буде повільна. Блок теорії «Найгірша дія» це показує, а блок «Затримка
вводу» показує, як клацання по кнопці з миттєвим обробником отримує INP понад 300 мс, бо прийшло під час чужої довгої
роботи.

## CLS: найбільший сплеск зсувів

Зсув макета — це коли видимий елемент змінив положення між двома кадрами, хоча людина нічого не робила. Типова
причина: над текстом з'явився банер чи зображення без заданих розмірів, і текст поїхав униз. Для кожного зсуву браузер
рахує оцінку: частку екрана, яку зачепив зсув, помножену на частку екрана, на яку елемент посунувся.

Важлива деталь, у якій легко помилитися. CLS — не сума всіх зсувів за візит. Стаття `Cumulative Layout Shift (CLS)`
пояснює, що зсуви збирають у сплески: зсуви, між якими минуло менше секунди, і загалом не довше п'яти секунд. CLS —
сума оцінок у найбільшому сплеску. Раніше CLS справді був сумою всіх зсувів, і статті, написані до 2021 року, кажуть
саме так. Загадка теорії «Два оголошення на афіші» показує різницю на запуску.

## Дослідна сторінка

Щоб метрикам було що показати, домашня бібліотека отримала сторінку з трьома навмисними вадами. Обкладинка новинки
приходить від сервера із затримкою, і вона найбільший елемент, тож від неї залежить LCP. Банер «Новинки тижня»
з'являється над обкладинкою, коли приходять дані, і зсуває її. Кнопка «Сортувати» робить важку роботу просто в
обробнику клацання.

Файл `spa/src/lab/f5-d03/books.ts`:

```ts
// Каталог домашньої бібліотеки: 400 книжок з роком видання, щоб сортування мало що робити.
export type Book = { id: number; title: string; year: number };

export const BOOKS: Book[] = Array.from({ length: 400 }, (_, i) => ({
  id: i + 1,
  title: `Книжка ${i + 1}`,
  year: 1900 + ((i * 37) % 125),
}));
```

Файл `spa/src/lab/f5-d03/app/Home.tsx`:

```tsx
// Головна бібліотеки з трьома навмисними вадами, щоб метрикам було що показати:
//   обкладинка новинки приходить пізно — це найбільший елемент, від нього залежить LCP;
//   банер «Новинки тижня» з'являється над списком, коли прийшли дані, і зсуває список — CLS;
//   кнопка «Сортувати» робить важку синхронну роботу в обробнику клацання — INP.
import { useEffect, useState } from "react";
import { BOOKS, type Book } from "../books.ts";

// Навмисно повільне порівняння: щоразу заново рахує «вагу» назви, як погано написаний код.
function weight(book: Book) {
  let w = 0;
  for (let i = 0; i < 2000; i++) w += book.title.charCodeAt(i % book.title.length) * (i % 7);
  return w + book.year;
}

export function Home() {
  const [books, setBooks] = useState(BOOKS.slice(0, 40));
  const [news, setNews] = useState<string | null>(null);
  useEffect(() => {
    fetch("/api/news").then((r) => r.text()).then(setNews);
  }, []);
  return (
    <main>
      <h1>Книжки</h1>
      {news && <p className="banner">{news}</p>}
      <img className="cover" src="/cover.png" alt="Обкладинка новинки" />
      <button onClick={() => setBooks([...BOOKS].sort((a, b) => weight(a) - weight(b)).slice(0, 40))}>Сортувати</button>
      <ul>
        {books.map((b) => (
          <li key={b.id}>
            {b.title}, {b.year}
          </li>
        ))}
      </ul>
    </main>
  );
}
```

Функція `weight` навмисно повільна: перед кожним порівнянням вона двічі рахує «вагу» назви в циклі на дві тисячі
кроків. Сортування чотирьохсот книжок робить кілька тисяч порівнянь, тож обробник клацання займає десятки мілісекунд.
Ми заміряли ту саму роботу окремо в Node, без браузера. Функцію `weight` скрипт повторює, бо файл `.tsx` Node без
збирача не запускає. `performance.now()` повертає поточний час у мілісекундах з дробовою частиною, і різниця двох
викликів — тривалість роботи між ними.

Файл `spa/src/lab/f5-d03/sort-time.ts`, запуск з теки `spa`: `node src/lab/f5-d03/sort-time.ts`:

```ts
/// <reference types="node" />
// Скільки триває робота кнопки «Сортувати» без браузера: той самий каталог і та сама функція weight, що в Home.tsx
// (файл .tsx Node без збирача не запускає, тому функцію повторено тут). Друкує п'ять замірів підряд.
// Запуск з теки spa: node src/lab/f5-d03/sort-time.ts
import { BOOKS, type Book } from "./books.ts";

function weight(book: Book) {
  let w = 0;
  for (let i = 0; i < 2000; i++) w += book.title.charCodeAt(i % book.title.length) * (i % 7);
  return w + book.year;
}

for (let run = 1; run <= 5; run++) {
  const start = performance.now();
  [...BOOKS].sort((a, b) => weight(a) - weight(b)).slice(0, 40);
  console.log(`замір ${run}: ${Math.round(performance.now() - start)} мс`);
}
```

```text
$ node src/lab/f5-d03/sort-time.ts
замір 1: 65 мс
замір 2: 71 мс
замір 3: 72 мс
замір 4: 78 мс
замір 5: 69 мс
```

Близько 70 мс на швидкому комп'ютері. Від запуску до запуску числа трохи гуляють: в іншому запуску один замір дав
127 мс, бо комп'ютер у ту мить робив щось ще.

Польові виміри робить бібліотека web-vitals від команди Chrome. Її ставлять командою `npm install web-vitals`; у `spa`
вона стоїть з дня 37. Бібліотека має функцію на кожну метрику: `onLCP`, `onINP`, `onCLS`. Кожна приймає функцію, яку
бібліотека викликає з виміром, і необов'язкові налаштування.

Файл `spa/src/lab/f5-d03/app/vitals.ts`:

```ts
// Польові виміри: web-vitals викликає функцію щоразу, коли значення метрики змінилося
// (reportAllChanges), і ми друкуємо його в консоль. Кожну функцію викликаємо один раз на сторінку.
import { onCLS, onINP, onLCP, type Metric } from "web-vitals";

function print(metric: Metric) {
  const value = metric.name === "CLS" ? metric.value.toFixed(3) : `${Math.round(metric.value)} мс`;
  console.log(`${metric.name} ${value} (${metric.rating})`);
}

export function startVitals() {
  onLCP(print, { reportAllChanges: true });
  onINP(print, { reportAllChanges: true });
  onCLS(print, { reportAllChanges: true });
}
```

Об'єкт виміру `metric` має назву `name`, значення `value` і оцінку `rating`: `good`, `needs-improvement` чи `poor` за
порогами з таблиці вище. Налаштування `reportAllChanges: true` просить повідомляти про кожну зміну значення. Без нього
бібліотека повідомляє лише остаточне значення. LCP стає остаточним, коли людина вперше клацне, натисне клавішу чи
сховає вкладку, а INP і CLS — коли вона ховає вкладку або йде зі сторінки. Для журналу на сервері це правильно, а для
вимірів у консолі незручно: довелося б перемикати вкладки. Блок теорії «Остаточне значення» показує обидві поведінки.

README web-vitals попереджає ще про одне. Кожна функція `on…` ставить спостерігача на весь час життя сторінки.
Спостерігач — це об'єкт браузера `PerformanceObserver`, якому браузер передає записи про події продуктивності: нового
кандидата LCP, зсув макета, тривалість клацання. Спостерігач працює, поки сторінка відкрита, тож
викликати її треба один раз, а не, наприклад, у кожному рендері компонента. Тому `startVitals` викликається в
`main.tsx`, до React:

Файл `spa/src/lab/f5-d03/app/main.tsx`:

```tsx
import { createRoot } from "react-dom/client";
import { Home } from "./Home.tsx";
import { startVitals } from "./vitals.ts";

startVitals();
createRoot(document.getElementById("root")!).render(<Home />);
```

Файл `spa/src/lab/f5-d03/app/index.html`, сторінка, з якої Vite починає збірку:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Книжки</title>
    <style>
      body { font: 16px/1.4 system-ui, sans-serif; margin: 16px; }
      .banner { background: #ffe9a8; padding: 24px; font-size: 20px; }
      .cover { display: block; width: 100%; max-width: 480px; }
    </style>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="./main.tsx"></script>
  </body>
</html>
```

Файл `spa/src/lab/f5-d03/vite.config.ts`, налаштування збірки дослідної сторінки:

```ts
// Збірка дослідної сторінки дня. Запуск з теки spa: npx vite build --config src/lab/f5-d03/vite.config.ts
// Режим docs збирає приклад з README бібліотеки web-vitals (тека docs/) у dist-docs/ і віддає його
// командою vite preview на порту 5190.
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig(({ mode }) => {
  const docs = mode === "docs";
  return {
    root: `${import.meta.dirname}/${docs ? "docs" : "app"}`,
    plugins: [react()],
    build: { outDir: `${import.meta.dirname}/${docs ? "dist-docs" : "dist"}`, emptyOutDir: true },
    preview: { port: 5190, strictPort: true, host: "127.0.0.1" },
  };
});
```

Сервер віддає зібрану сторінку зі стисненням, обкладинку через 600 мс і новини через 300 мс. Обкладинка — картинка з
випадкових пікселів: як справжнє фото, вона має багато дрібних деталей і важить пів мегабайта.

Файл `spa/src/lab/f5-d03/server.ts`, запуск з теки `spa` після збірки: `node src/lab/f5-d03/server.ts`:

```ts
/// <reference types="node" />
// Сервер дослідів: віддає зібрану сторінку зі стисненням gzip, обкладинку із затримкою 600 мс
// і новини із затримкою 300 мс, як повільний сервер. Обкладинка — PNG 360×480 з випадковим «шумом»:
// справжнє фото теж має багато дрібних деталей і важить сотні кілобайтів.
// Запуск з теки spa після збірки: node src/lab/f5-d03/server.ts
import { existsSync, readFileSync } from "node:fs";
import { createServer } from "node:http";
import { extname, join } from "node:path";
import { crc32, deflateSync, gzipSync } from "node:zlib";

const root = join(import.meta.dirname, "dist");
const TYPES: Record<string, string> = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".png": "image/png" };

// PNG складається з підпису і шматків: IHDR (розміри), IDAT (стиснені пікселі), IEND (кінець).
function chunk(type: string, data: Buffer) {
  const body = Buffer.concat([Buffer.from(type), data]);
  const len = Buffer.alloc(4);
  len.writeUInt32BE(data.length);
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(body));
  return Buffer.concat([len, body, crc]);
}
function noisePng(w: number, h: number) {
  const head = Buffer.alloc(13);
  head.writeUInt32BE(w, 0);
  head.writeUInt32BE(h, 4);
  head[8] = 8; // 8 біт на канал
  head[9] = 2; // RGB
  const rows = Buffer.alloc((w * 3 + 1) * h);
  for (let i = 0; i < rows.length; i++) rows[i] = i % (w * 3 + 1) === 0 ? 0 : Math.floor(Math.random() * 256);
  const sig = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
  return Buffer.concat([sig, chunk("IHDR", head), chunk("IDAT", deflateSync(rows)), chunk("IEND", Buffer.alloc(0))]);
}
const COVER = noisePng(360, 480);

createServer((req, res) => {
  const url = new URL(req.url ?? "/", "http://localhost");
  const later = (ms: number, type: string, body: string | Buffer) =>
    setTimeout(() => res.writeHead(200, { "Content-Type": type, "Cache-Control": "no-store" }).end(body), ms);
  if (url.pathname === "/cover.png") return later(600, TYPES[".png"], COVER);
  if (url.pathname === "/api/news") return later(300, "text/plain; charset=utf-8", "Новинки тижня: три нові книжки на полиці");
  const file = join(root, url.pathname);
  const path = url.pathname !== "/" && existsSync(file) ? file : join(root, "index.html");
  const gzip = /\bgzip\b/.test(String(req.headers["accept-encoding"] ?? ""));
  res.writeHead(200, {
    "Content-Type": TYPES[extname(path)] ?? "application/octet-stream",
    "Cache-Control": "no-store",
    ...(gzip ? { "Content-Encoding": "gzip" } : {}),
  });
  res.end(gzip ? gzipSync(readFileSync(path)) : readFileSync(path));
}).listen(5189, "127.0.0.1", () => console.log("сторінка дослідів: http://127.0.0.1:5189/"));
```

Команди для термінала, з теки `spa`:

```bash
npx vite build --config src/lab/f5-d03/vite.config.ts
node src/lab/f5-d03/server.ts
```

```text
vite v8.3.6 building client environment for production...
transforming...
✓ 19 modules transformed.
rendering chunks...
computing gzip size...
src/lab/f5-d03/dist/index.html                  0.49 kB │ gzip:  0.36 kB
src/lab/f5-d03/dist/assets/index-BsznOQI8.js  228.50 kB │ gzip: 71.89 kB
✓ built in 199ms
```

Вивід збірки з'являється після першої команди, а сервер друкує свою адресу й чекає запитів, поки його не зупинять
клавішами Ctrl+C. Файл `index-BsznOQI8.js` і є головний чанк сторінки: 228,50 КБ як є і 71,89 КБ у стисненні gzip.
gzip — спосіб стиснення, яким сервер зменшує файл перед відправкою, а браузер розпаковує його після отримання; тому
мережею їде друге число. Повторна збірка дала ті самі файли й розміри, змінився лише час збирання, 205 мс.

У сервері є кілька речей, яких у браузерному коді не буває. Рядок `/// <reference types="node" />` каже TypeScript, що
файл працює в Node, і підключає описи типів Node; без нього перевірка типів не знала б `Buffer` чи
`import.meta.dirname`. `Buffer` — тип Node для шматка сирих байтів, з яких тут складається картинка.
`import.meta.dirname` — тека, у якій лежить сам файл сервера, тож збірку він шукає поруч із собою, звідки б його не
запустили. Функція `later` відповідає не одразу, а через задану кількість мілісекунд, як повільний сервер. Заголовок
`Cache-Control: no-store` забороняє браузеру класти відповідь у кеш, тож кожен замір завантажує все заново.

## Польові числа в Chrome

Тепер подивимось, що друкує web-vitals у справжньому браузері. Скрипт для Chrome відкривав сторінку двічі: з
процесором на повній швидкості і сповільненим учетверо, як радить план. Сповільнення процесора імітує телефон: той
самий код на ньому виконується в кілька разів довше. Через 2,5 секунди скрипт прокручував сторінку до кнопки
«Сортувати» і клацав її справжньою подією миші. У Chrome з вікном те саме роблять так: інструменти розробника, вкладка
Performance, кнопка налаштувань запису `Capture Settings`, у полі `CPU` вибрати «4x slowdown», перезавантажити
сторінку і клацнути кнопку, дивлячись у консоль.

Скрипт `chrome-vitals.mjs` говорить із Chrome через протокол інструментів розробника, тобто через набір команд, якими
програма керує браузером: вимкнути кеш, сповільнити процесор, відкрити адресу, клацнути мишею, прочитати консоль.
Команди надсилає маленький клієнт `cdp.mjs`, той самий, що в лекції «Тести компонентів». Перед запуском мають
працювати Chrome з відкритим протоколом, наприклад `google-chrome --headless=new --remote-debugging-port=9222` (інший
порт передайте змінною `CDP_PORT`), і сервер дослідів `node src/lab/f5-d03/server.ts`.

Файл `spa/src/lab/f5-d03/cdp.mjs`:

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

Файл `spa/src/lab/f5-d03/chrome-vitals.mjs`, запуск з теки `spa`: `node src/lab/f5-d03/chrome-vitals.mjs http://127.0.0.1:5189/ 1 4`:

```js
// Польові виміри дослідної сторінки в Chrome: що друкує web-vitals у консоль, коли процесор працює на
// повну швидкість і коли сповільнений учетверо, а людина через 2,5 секунди клацає «Сортувати».
// Chrome з відкритим протоколом і сервер дослідів мають уже працювати.
// Запуск з теки spa: node src/lab/f5-d03/chrome-vitals.mjs http://127.0.0.1:5189/ 1 4
import { openPage } from "./cdp.mjs";

const [url, ...rates] = process.argv.slice(2);
for (const rate of rates.map(Number)) {
  const page = await openPage();
  const lines = [];
  // Кожен виклик console.log на сторінці приходить сюди подією Runtime.consoleAPICalled.
  page.on((m) => {
    if (m.method === "Runtime.consoleAPICalled") lines.push(m.params.args.map((a) => a.value).join(" "));
  });
  // Без кешу, як у першого відвідувача, і з процесором, сповільненим у rate разів.
  await page.send("Network.setCacheDisabled", { cacheDisabled: true });
  await page.send("Emulation.setCPUThrottlingRate", { rate });
  await page.goto(url);
  await page.sleep(2500);
  lines.push("— клацання «Сортувати»");
  // Прокручуємо кнопку на середину екрана й беремо її координати, щоб клацнути справжньою подією миші.
  const box = await page.evaluate(
    `(() => { const b = document.querySelector("button"); b.scrollIntoView({ block: "center" }); const r = b.getBoundingClientRect(); return [r.x + 5, r.y + 5]; })()`,
  );
  for (const type of ["mousePressed", "mouseReleased"])
    await page.send("Input.dispatchMouseEvent", { type, x: box[0], y: box[1], button: "left", clickCount: 1 });
  await page.sleep(1500);
  console.log(`процесор сповільнено в ${rate}×:`);
  for (const l of lines) console.log("  " + l);
  await page.close();
}
process.exit(0);
```

```text
$ node src/lab/f5-d03/chrome-vitals.mjs http://127.0.0.1:5189/ 1 4
процесор сповільнено в 1×:
  LCP 72 мс (good)
  CLS 0.000 (good)
  CLS 0.086 (good)
  LCP 372 мс (good)
  CLS 0.485 (poor)
  LCP 664 мс (good)
  — клацання «Сортувати»
  INP 80 мс (good)
процесор сповільнено в 4×:
  LCP 204 мс (good)
  CLS 0.000 (good)
  CLS 0.086 (good)
  LCP 528 мс (good)
  CLS 0.485 (poor)
  LCP 780 мс (good)
  — клацання «Сортувати»
  INP 16 мс (good)
  INP 336 мс (needs-improvement)
```

Розберемо рядки по черзі. LCP повідомлено тричі: спершу заголовок, потім банер, коли прийшли новини, і нарешті
обкладинка, коли прийшла вона. Остаточний LCP — 664 мс на повній швидкості і 780 мс зі сповільненим процесором.
Повторні запуски дали інші мілісекунди з тим самим порядком рядків і тими самими оцінками: остаточний LCP 688–700 мс і
784–852 мс, INP 88–136 мс і 288–320 мс.

Другий скрипт записав кандидатів LCP прямо зі спостерігача браузера, з площею кожного в пікселях. Код спостерігача він
вставляє командою `Page.addScriptToEvaluateOnNewDocument`, тобто до того, як сторінка почне завантажуватися, щоб не
пропустити першого кандидата. `buffered: true` просить віддати й записи, що з'явились до виклику `observe`.

Файл `spa/src/lab/f5-d03/chrome-lcp.mjs`, запуск з теки `spa`: `node src/lab/f5-d03/chrome-lcp.mjs http://127.0.0.1:5189/`:

```js
// Які елементи браузер по черзі вважав найбільшими: час, площа на екрані, тег і адреса зображення.
// Спостерігача PerformanceObserver скрипт ставить до того, як сторінка почне завантажуватися.
// Chrome з відкритим протоколом і сервер дослідів мають уже працювати.
// Запуск з теки spa: node src/lab/f5-d03/chrome-lcp.mjs http://127.0.0.1:5189/
import { openPage } from "./cdp.mjs";

const page = await openPage();
await page.send("Network.setCacheDisabled", { cacheDisabled: true });
await page.send("Page.addScriptToEvaluateOnNewDocument", {
  source: `window.__lcp = [];
new PerformanceObserver((list) => {
  for (const e of list.getEntries()) {
    const el = e.element ? e.element.tagName + (e.element.className ? "." + e.element.className : "") : "";
    window.__lcp.push([Math.round(e.startTime), e.size, el, e.url]);
  }
}).observe({ type: "largest-contentful-paint", buffered: true });`,
});
await page.goto(process.argv[2]);
await page.sleep(2500);
for (const [time, size, el, src] of JSON.parse(await page.evaluate("JSON.stringify(window.__lcp)")))
  console.log(`  ${String(time).padStart(5)} мс  площа ${String(size).padStart(6)}  ${el} ${src || ""}`);
await page.close();
process.exit(0);
```

```text
$ node src/lab/f5-d03/chrome-lcp.mjs http://127.0.0.1:5189/
     72 мс  площа   5586  H1 
    376 мс  площа  11040  P.banner 
    668 мс  площа  68310  IMG.cover http://127.0.0.1:5189/cover.png
```

Повторні запуски дали 60–68, 364 і 652 мс; площі ті самі.

CLS пройшов три стадії. Нуль на початку, потім 0,086, коли банер з'явився, і 0,485, коли обкладинка отримала свою
висоту і зсунула список. Обидва зсуви трапились у межах секунди, тож вони в одному сплеску, і їхні оцінки склалися.
0,485 — далеко за межею «погано». Зображення без заданих розмірів — найчастіша причина таких зсувів, і завтрашній день
її прибирає.

INP з'явився лише після клацання: до першої взаємодії його немає зовсім. На повній швидкості — 80 мс, «добре». Зі
сповільненим процесором — 336 мс, «треба покращити». Перед 336 мс стоїть ще рядок 16 мс, хоча скрипт клацнув один раз.
Код бібліотеки, файл `onINP.js` у пакеті, слухає два види записів браузера: `event` про кожну подію, довшу за 40 мс, і
`first-input` про першу дію людини, хоч би якою короткою вона була. Тому рядок 16 мс, найімовірніше, — запис
`first-input` про натискання кнопки миші, з якого почалося те саме клацання, а 336 мс — запис про подію `click` з
важким обробником. Такий проміжний рядок ми бачили не в кожному запуску; остаточне значення — останній рядок, бо з
`reportAllChanges` бібліотека повідомляє кожне нове, більше значення. Так виглядає типова картина: на вашому ноутбуці
дія здається миттєвою, а на телефоні людина чекає третину секунди.

## Що винести з частини 1

- LCP — коли намальовано найбільший видимий елемент; кандидатів може бути кілька, і після першої дії людини браузер їх
  уже не шукає.
- INP — найгірша взаємодія візиту: затримка вводу, обробка і показ наступного кадру разом.
- CLS — сума оцінок у найбільшому сплеску зсувів, а не за весь візит.
- web-vitals дає ці числа в полі; кожну функцію викликають один раз на сторінку, а `reportAllChanges` показує проміжні
  значення.
- Зі сповільненим учетверо процесором INP дослідної сторінки виріс з 80 до 336 мс.

## Зупинка після частини 1: перевірте себе

**1. Заголовок намальовано на 60-й мілісекунді, фото на 900-й, а людина клацнула на 500-й. Який LCP?**

<details><summary>Відповідь</summary>

60 мс, момент заголовка. Після клацання браузер більше не шукає кандидатів LCP, тож фото, яке з'явилось пізніше, вже
не враховано.

</details>

**2. Людина зробила три дії тривалістю 40, 260 і 70 мс. Який INP?**

<details><summary>Відповідь</summary>

260 мс: INP — найгірша взаємодія візиту, а при менш ніж п'ятдесяти взаємодіях жодну не відкидають.

</details>

**3. Чому web-vitals без `reportAllChanges` нічого не друкує, поки сторінка відкрита?**

<details><summary>Відповідь</summary>

Без цього налаштування бібліотека повідомляє лише остаточні значення. LCP стає остаточним, коли людина вперше клацне,
натисне клавішу чи сховає вкладку, а INP і CLS — коли вона ховає вкладку чи йде зі сторінки. Поки нічого з цього не
сталося, друкувати нічого.

</details>

## Частина 2 з 2. Lighthouse, журнал і розбіжності

З першої частини тут потрібні три речі. LCP, INP і CLS описують, коли з'явилось головне, як швидко сторінка відповіла
на дію і наскільки стрибав макет. web-vitals дає ці числа в браузері, де сторінка справді працює, і на дослідній
сторінці вони були такі: LCP 664 мс, CLS 0,485, INP 80 мс на повній швидкості і 336 мс зі сповільненим процесором.
Друга частина міряє ту саму сторінку в лабораторії і пояснює, чому числа виходять інші.

## Lighthouse: лабораторні виміри

Lighthouse — інструмент від Google, який відкриває сторінку в контрольованих умовах і пише звіт: метрики, оцінку і
поради. Він вбудований у Chrome: інструменти розробника, вкладка Lighthouse. Там вибирають режим Navigation, пристрій
Mobile і категорію Performance і натискають кнопку аналізу. Той самий Lighthouse є пакетом npm, і його можна запускати
зі скрипта. Режим Navigation означає, що Lighthouse сам відкриває сторінку з нуля і міряє її завантаження; інші режими
міряють уже відкриту сторінку, і сьогодні вони не потрібні. Поставте пакет командою `npm install -D lighthouse` з теки
`spa`; у практиці стоїть та сама команда, і вдруге її запускати не треба. Ми запускали версію 13.8.0. Скрипт нижче
робить три прогони поспіль, кожен у новому запуску Chrome без вікна, з холодним кешем. Холодний кеш — порожній кеш
браузера, як у людини, що відкриває сторінку вперше: кожен файл доводиться завантажувати мережею.

Файл `spa/src/lab/f5-d03/lighthouse.ts`, запуск з теки `spa`, поки працює сервер: `node src/lab/f5-d03/lighthouse.ts http://127.0.0.1:5189/ mobile`:

```ts
/// <reference types="node" />
// Три прогони Lighthouse для однієї адреси: кожен у новому запуску Chrome без вікна, з холодним кешем.
// Друкує LCP, CLS і TBT кожного прогону і медіану.
// Запуск з теки spa: node src/lab/f5-d03/lighthouse.ts http://127.0.0.1:5189/ mobile
// Шлях до Chrome бере зі змінної CHROME_PATH; без неї chrome-launcher шукає встановлений Chrome сам.
import * as chromeLauncher from "chrome-launcher";
import lighthouse from "lighthouse";
import desktopConfig from "lighthouse/core/config/desktop-config.js";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

// Тимчасовий профіль Chrome для одного прогону. chrome-launcher під WSL вважає Chrome програмою Windows і передає
// йому шлях профілю у вигляді Windows; Chrome з Linux бачить у ньому ім'я теки й створює в поточній теці теки на
// кшталт «C:\Users\…\lighthouse.XXXX». Тому профіль у тимчасовій теці Linux скрипт створює сам і передає
// прапорцем, а launcher не підставляє свій: userDataDir: false, а makeTmpDir повертає ту саму теку для журналів Chrome.
async function startChrome() {
  const profile = mkdtempSync(join(tmpdir(), "lighthouse-"));
  class ProfileLauncher extends chromeLauncher.Launcher {
    makeTmpDir() {
      return profile;
    }
  }
  const chrome = new ProfileLauncher({
    userDataDir: false,
    chromeFlags: ["--headless=new", "--no-sandbox", `--user-data-dir=${profile}`],
  });
  await chrome.launch();
  return {
    port: chrome.port!,
    async kill() {
      chrome.kill();
      // Профіль створив цей самий прогін, і після нього він нікому не потрібен.
      rmSync(profile, { recursive: true, force: true });
    },
  };
}

const [url, formFactor = "mobile"] = process.argv.slice(2);
const median = (xs: number[]) => [...xs].sort((a, b) => a - b)[Math.floor(xs.length / 2)];
const rows: { lcp: number; cls: number; tbt: number }[] = [];

for (let run = 1; run <= 3; run++) {
  const chrome = await startChrome();
  // Без окремих налаштувань Lighthouse міряє як телефон: малий екран, сповільнені процесор і мережа.
  const result = await lighthouse(
    url,
    { port: chrome.port, onlyCategories: ["performance"], logLevel: "error" },
    formFactor === "desktop" ? desktopConfig : undefined,
  );
  await chrome.kill();
  const audits = result!.lhr.audits;
  rows.push({
    lcp: audits["largest-contentful-paint"].numericValue!,
    cls: audits["cumulative-layout-shift"].numericValue!,
    tbt: audits["total-blocking-time"].numericValue!,
  });
  const r = rows.at(-1)!;
  console.log(`прогін ${run} (${formFactor}): LCP ${Math.round(r.lcp)} мс, CLS ${r.cls.toFixed(3)}, TBT ${Math.round(r.tbt)} мс`);
}
console.log(
  `медіана: LCP ${Math.round(median(rows.map((r) => r.lcp)))} мс, CLS ${median(rows.map((r) => r.cls)).toFixed(3)}, ` +
    `TBT ${Math.round(median(rows.map((r) => r.tbt)))} мс`,
);
```

Функція `startChrome` запускає Chrome через `chrome-launcher` і повертає порт, на якому з ним можна говорити. Профіль
Chrome вона створює сама, у тимчасовій теці Linux, і після прогону видаляє: під WSL `chrome-launcher` вважає Chrome
програмою Windows і передає йому шлях профілю у вигляді Windows, а Chrome з Linux створював через це в теці `spa` теки
з іменами на кшталт `C:\Users\…\lighthouse.XXXX`. `lighthouse(url, налаштування, конфіг)` відкриває адресу і повертає
звіт, у полі `lhr.audits` якого лежать виміри. Без третього аргументу Lighthouse міряє як телефон, а з
`desktop-config.js` — як настільний комп'ютер. Змінна оточення `CHROME_PATH` каже, який саме Chrome запускати; без неї
бібліотека шукає встановлений Chrome сама. У нашому запуску це був Chromium 160 з Playwright.

Кілька рядків скрипта варто прочитати окремо. Клас `ProfileLauncher` успадковує все від класу `Launcher` бібліотеки і
замінює лише метод `makeTmpDir`, щоб журнали Chrome лягли в ту саму тимчасову теку профілю. `await` стоїть просто у
файлі, поза будь-якою функцією: так можна в модулях ES, і Node виконує прогони по черзі, чекаючи кожного. `lhr` —
скорочення від Lighthouse Result, тобто сам звіт. Знак оклику після `result`, `numericValue` і `rows.at(-1)` —
підказка TypeScript «тут точно не порожньо»: типи пакета допускають `undefined`, а ми знаємо, що прогін дав звіт.
`rows.at(-1)` бере останній елемент масиву, тобто щойно доданий прогін.

У мобільному режимі Lighthouse 13.8.0 імітує екран 412 на 823 точки, мережу з затримкою 150 мс і швидкістю близько 1,6
мегабіта на секунду і процесор, сповільнений учетверо. Ці числа ми взяли з коду встановленого пакета, з файлів
налаштувань `constants.js`. Важлива деталь: там же стоїть `throttlingMethod: 'simulate'`, тобто мережу й процесор
Lighthouse за замовчуванням не сповільнює по-справжньому, а відкриває сторінку на повній швидкості і потім обчислює,
скільки б усе тривало за заданих умов. Цей спосіб зветься імітованим сповільненням. Він дає стабільні числа від
прогону до прогону, але це розрахунок, а не замір.

Команди для термінала, з теки `spa`:

```bash
export CHROME_PATH=~/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome
node src/lab/f5-d03/lighthouse.ts http://127.0.0.1:5189/ mobile
node src/lab/f5-d03/lighthouse.ts http://127.0.0.1:5189/ desktop
```

```text
$ node src/lab/f5-d03/lighthouse.ts http://127.0.0.1:5189/ mobile
прогін 1 (mobile): LCP 3896 мс, CLS 0.517, TBT 0 мс
прогін 2 (mobile): LCP 3891 мс, CLS 0.517, TBT 0 мс
прогін 3 (mobile): LCP 3892 мс, CLS 0.517, TBT 0 мс
медіана: LCP 3892 мс, CLS 0.517, TBT 0 мс
```

```text
$ node src/lab/f5-d03/lighthouse.ts http://127.0.0.1:5189/ desktop
прогін 1 (desktop): LCP 772 мс, CLS 0.419, TBT 0 мс
прогін 2 (desktop): LCP 808 мс, CLS 0.419, TBT 0 мс
прогін 3 (desktop): LCP 779 мс, CLS 0.419, TBT 0 мс
медіана: LCP 779 мс, CLS 0.419, TBT 0 мс
```

Повторний запуск дав медіану LCP 3849 мс у mobile і 800 мс у desktop; CLS і TBT ті самі. Навіть імітоване
сповільнення, про яке нижче, не дає точно тих самих мілісекунд, бо Lighthouse рахує їх від справжнього завантаження.

## Медіана, а не середнє

План просить три прогони і медіану. Медіана — значення посередині, коли всі значення впорядковано за зростанням. Для
трьох прогонів це другий за величиною. Середнє тут гірше: один прогін, у який комп'ютер щось робив паралельно, може
дати вдвічі більше число і потягнути середнє вгору, а медіану не зрушить. Прогони 1000, 1100 і 5000 мс мають середнє
2367 мс, а медіану 1100 мс, і саме 1100 описує, що бачить людина зазвичай. У практиці функцію медіани ви напишете за
рецептом.

## Чому mobile

У режимі desktop медіана LCP — 779 мс, у режимі mobile — 3892 мс. Та сама сторінка, той самий комп'ютер, різниця
вп'ятеро. Мобільний режим імітує повільну мережу, і обкладинка на пів мегабайта їде по ній кілька секунд. План називає
це пасткою дня: Lighthouse у режимі desktop на швидкому ноутбуці дає гарні числа, а користувачі сидять з телефонів.
Якщо ваша сторінка добра в режимі mobile, вона добра для всіх; навпаки це не працює.

CLS теж відрізняється: 0,517 у mobile, 0,419 у desktop. Оцінка зсуву залежить від того, яку частку екрана він зачепив,
а екрани в режимах різні: вузький і високий у телефона, широкий у комп'ютера.

## TBT замість INP

У звіті Lighthouse немає INP. Lighthouse у режимі Navigation відкриває сторінку і нічого на ній не клацає, а INP без
взаємодії не буває. Замість нього звіт дає TBT, Total Blocking Time: суму того, наскільки довгі завдання головного
потоку перевищили 50 мс за час завантаження. Довге завдання — це будь-яка робота головного потоку, що триває понад 50
мс. Стаття `Total Blocking Time (TBT)` пояснює, що TBT корисний як підказка про можливі проблеми з INP у лабораторії,
але не замінює його.

На дослідній сторінці TBT — нуль, хоча INP зі сповільненим процесором 336 мс. Під час завантаження головний потік
вільний, а важка робота починається лише після клацання, якого Lighthouse не робить. Стаття `Why lab and field data
can be different` пише саме про це: TBT не враховує поведінки людини. Тому INP для журналу міряють самі: сповільнюють
процесор учетверо, роблять типову дію і читають значення з консолі.

## Чому лабораторія і поле розходяться

Порівняємо числа дослідної сторінки:

| Звідки | LCP | CLS | INP чи TBT |
|---|---|---|---|
| Lighthouse, mobile, медіана | 3892 мс | 0,517 | TBT 0 мс |
| Lighthouse, desktop, медіана | 779 мс | 0,419 | TBT 0 мс |
| web-vitals у Chromium, процесор 1× | 664 мс | 0,485 | INP 80 мс |
| web-vitals у Chromium, процесор 4× | 780 мс | 0,485 | INP 336 мс |

Стаття `Why lab and field data can be different (and what to do about it)` перелічує причини, і майже кожна видна в
таблиці. Умови мережі: Lighthouse у mobile імітує повільну мережу, а польовий замір ішов з того самого комп'ютера без
сповільнення мережі, тож обкладинка приїхала за долі секунди. Сповільнення процесора на LCP цієї сторінки впливає
мало, бо її LCP чекає мережі, а не коду. Розмір екрана: оцінка зсуву залежить від нього, тож CLS у трьох рядках
різний. Взаємодія: LCP у полі перестає оновлюватися після першої дії людини, а Lighthouse чекає повного завантаження.
Кеш: Lighthouse завжди починає з порожнього кешу, а людина, яка повертається, частину файлів уже має.

План просить, щоб лабораторні й польові числа були одного порядку, а різницю ви пояснювали. «Одного порядку» тут
означає, що вони не відрізняються в десятки разів без причини. Різниця 3892 і 664 мс пояснюється однією причиною,
мережею, і цю причину можна перевірити: якщо в польовому вимірі сповільнити й мережу, числа зблизяться. Різниця, яку
не вдається пояснити, — привід шукати помилку у вимірі.

## Рядок журналу

Журнал вимірів — це таблиця, куди ви записуєте числа кожної сторінки до змін і після. План дня просить повний рядок
для двох головних сторінок. У рядку стоять:

- сторінка й режим: адреса і `mobile`;
- LCP трьох прогонів Lighthouse і їхня медіана;
- CLS трьох прогонів і медіана;
- INP вашої типової дії з консолі, з процесором, сповільненим учетверо, і назва дії;
- LCP з консолі в тому самому польовому вимірі, щоб було з чим порівнювати;
- розмір головного чанка в КБ gzip зі звіту `vite build`.

Для дослідної сторінки бібліотеки рядок виглядав би так: `/`, mobile, LCP 3896, 3891, 3892, медіана 3892 мс; CLS 0,517
у всіх трьох прогонах; INP 336 мс для клацання «Сортувати» з процесором 4×; польовий LCP 780 мс; головний чанк 71,89
КБ gzip. Наступні дні фази повертаються до цього журналу: день 62 міняє зображення і шрифти і дописує рядок «після»,
день 67 додає рядок для кластера.

## Польові числа на викоченій версії

Коли застосунок лежатиме на хостингу, ті самі `onLCP`, `onINP` і `onCLS` варто подивитися в консолі й на викоченій
версії, тобто на тій, яку відкривають люди. На своєму комп'ютері ви бачите сторінку з локального сервера, де мережа
миттєва. На хостингу файли їдуть справжньою мережею, і польові числа ближчі до того, що бачать люди. У справжньому
застосунку виміри відправляють не в консоль, а на сервер, і там рахують 75-й перцентиль по всіх відвідуваннях. README
web-vitals має для цього розділ про відправку результатів; сьогоднішній день обмежується консоллю.

## Що виконалося де

| Що | Коли й де | Що з цього видно |
|---|---|---|
| web-vitals `onLCP`, `onINP`, `onCLS` | у браузері відвідувача, весь час життя сторінки | польові значення в консолі чи на сервері |
| Lighthouse | на вашому комп'ютері, у новому Chrome з порожнім кешем | лабораторні LCP, CLS і TBT за імітованих умов |
| імітоване сповільнення | після завантаження, розрахунком у Lighthouse | стабільні, але розраховані числа |
| сповільнення процесора 4× у Performance | у вашому Chrome, наживо | INP, близький до телефонного |
| розмір головного чанка | на збірці, у звіті `vite build` | КБ gzip для журналу |

## Файли дослідів

Усі файли лекції лежать у теці `spa/src/lab/f5-d03/`. Сторінка лежить у `app/`, збірка — у `dist/`. Сервер `server.ts`
віддає її на порту 5189, а `lighthouse.ts` робить три прогони Lighthouse для будь-якої адреси.

## Як перевірити самому

Команди для термінала, з теки `spa`:

```bash
npx vite build --config src/lab/f5-d03/vite.config.ts
node src/lab/f5-d03/server.ts
node src/lab/f5-d03/lighthouse.ts http://127.0.0.1:5189/ mobile
node src/lab/f5-d03/lighthouse.ts http://127.0.0.1:5189/ desktop
node src/lab/f5-d03/chrome-vitals.mjs http://127.0.0.1:5189/ 1 4
node src/lab/f5-d03/chrome-lcp.mjs http://127.0.0.1:5189/
node src/lab/f5-d03/sort-time.ts
npx tsc --noEmit -p tsconfig.app.json
npx eslint src/lab/f5-d03
```

Сервер працює на `http://127.0.0.1:5189/`. Скрипт Lighthouse запускайте в другому терміналі, поки сервер працює. Якщо
Chrome не знайдено, задайте `CHROME_PATH`, як у розділі про Lighthouse, або поставте Chromium командою `npx playwright
install chromium`. У Chrome з вікном відкрийте сторінку з консоллю, у вкладці Performance виберіть сповільнення
процесора 4× і клацніть «Сортувати». Вкладка Lighthouse дасть ті самі виміри, що й скрипт; числа можуть трохи
відрізнятися від наших, бо залежать від комп'ютера. Скрипти `chrome-vitals.mjs` і `chrome-lcp.mjs` повторюють
польові виміри без рук, поки працюють сервер і Chrome з відкритим протоколом.

Команда `tsc` перевіряє типи всього `spa/src`, тож помилки з файлів інших днів у її виводі теж будуть: `--noEmit`
просить лише перевірити, нічого не записуючи на диск, а `-p tsconfig.app.json` каже, яким файлом налаштувань
користуватися. Команда `eslint` запускає лінтер, тобто програму, що шукає в коді типові помилки й порушення правил.

## Типові хибні уявлення

**«CLS — сума всіх зсувів».** З 2021 року CLS — сума в найбільшому сплеску зсувів, тобто серед зсувів, що йшли один за
одним з паузами менше секунди. Два зсуви з паузою в три секунди не складаються.

**«Lighthouse показав 100 балів — сайт швидкий».** Це лабораторна оцінка за імітованих умов і без взаємодії. Польові
числа можуть бути гіршими, і INP Lighthouse не міряє зовсім.

**«Desktop — чесніший режим, у мене ж комп'ютер».** Користувачі сидять з телефонів з повільнішим процесором і мережею.
Режим mobile ближчий до них, і саме його план просить для журналу.

**«Один прогін достатньо».** Числа гуляють від прогону до прогону. Медіана трьох прогонів не дає одному невдалому
прогону визначити рядок журналу.

**«Перша дія швидка, отже, INP малий».** INP — найгірша дія візиту, і повільна дія пізніше підніме його.

**«`onLCP` треба викликати в компоненті, який показує зображення».** Кожна функція web-vitals ставить спостерігача на
весь час життя сторінки. Її викликають один раз, на початку, як у `main.tsx`.

## Як це проявиться далі

День 4 прибирає вади дослідної сторінки, які сьогодні дали погані числа: розміри зображень зменшують CLS, а пріоритет
завантаження зображення LCP зменшує LCP. Він же просить дві пари чисел LCP і CLS у журналі, до й після. День 5
запускає перевірки на кожен запит на злиття, і звіт збірки з розміром головного чанка стане частиною цих перевірок.
День 9 додає в журнал рядок «кластер» з Lighthouse mobile на новій адресі.

## Перевірте себе

**1. LCP сторінки — 2,8 с. Це добре?**

<details><summary>Відповідь</summary>

Ні, це «треба покращити»: добре — до 2,5 с, погано — понад 4 с. І дивитися треба на 75-й перцентиль польових вимірів,
а не на один замір.

</details>

**2. Чому в звіті Lighthouse немає INP?**

<details><summary>Відповідь</summary>

Lighthouse у режимі Navigation відкриває сторінку і нічого не клацає, а INP без взаємодії не буває. Замість нього звіт
показує TBT, але це лише підказка.

</details>

**3. Lighthouse у mobile дав LCP 3892 мс, а консоль 664 мс. Хто бреше?**

<details><summary>Відповідь</summary>

Ніхто. Lighthouse імітує повільну мобільну мережу, а консоль міряла сторінку з локального сервера без сповільнення
мережі. Різницю пояснює мережа, і її можна перевірити, сповільнивши мережу в польовому вимірі.

</details>

**4. Три прогони дали LCP 1700, 1820 і 4100 мс. Що писати в журнал?**

<details><summary>Відповідь</summary>

Медіану, 1820 мс. Середнє, 2540 мс, потягнув угору один невдалий прогін.

</details>

**5. Оголошення над текстом з'явилось на 300-й мілісекунді, друге на 3300-й, оцінки 0,147 і 0,096. Який CLS?**

<details><summary>Відповідь</summary>

0,147. Між зсувами понад секунда, тож вони в різних сплесках, а CLS — найбільший сплеск.

</details>

**6. Клацання по кнопці з миттєвим обробником дало INP 320 мс. Як таке можливо?**

<details><summary>Відповідь</summary>

Клацання прийшло, коли головний потік виконував чуже довге завдання, і подія чекала, поки воно закінчиться. Затримка
вводу входить у тривалість взаємодії, як у блоці теорії «Затримка вводу».

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| Core Web Vitals | три головні метрики досвіду на сторінці: LCP, INP і CLS |
| головний потік | одна черга роботи сторінки: JavaScript, розрахунок макета і малювання по черзі |
| кадр | одне намальоване зображення сторінки на екрані |
| чанк | один файл JavaScript у збірці; головний чанк сторінка завантажує першим |
| gzip | стиснення, яким сервер зменшує файл перед відправкою мережею |
| спостерігач | об'єкт `PerformanceObserver`, що отримує записи браузера про продуктивність |
| LCP | момент, коли намальовано найбільший видимий елемент |
| кандидат LCP | елемент, що на якусь мить був найбільшим; остаточним стає останній |
| INP | найгірша взаємодія візиту, від дії до наступного кадру |
| затримка вводу | час, поки подія чекає вільного головного потоку |
| CLS | сума оцінок зсувів у найбільшому сплеску |
| сплеск зсувів | зсуви з паузами менше секунди, загалом до п'яти секунд |
| перцентиль | значення, нижче якого лежить задана частка вимірів |
| лабораторні дані | виміри в контрольованих умовах на вашому комп'ютері |
| польові дані | виміри в браузерах людей, які справді відкривають сторінку |
| Lighthouse | інструмент лабораторних вимірів і порад, вбудований у Chrome |
| холодний кеш | порожній кеш браузера, як при першому відвідуванні |
| імітоване сповільнення | Lighthouse обчислює, скільки тривало б завантаження за повільних умов |
| TBT | сума перевищень 50 мс довгими завданнями під час завантаження |
| довге завдання | робота головного потоку довша за 50 мс |
| медіана | середнє за порядком значення серед упорядкованих |
| web-vitals | бібліотека, що міряє LCP, INP і CLS у браузері |

## Що читати далі

- [Розбір читання до цього дня](../reading/f5-d03-reading.md): що саме написано в статтях `Web Vitals`, `Largest
  Contentful Paint (LCP)`, `Interaction to Next Paint (INP)`, `Cumulative Layout Shift (CLS)` і `Why lab and field
  data can be different (and what to do about it)` примірника `webdev` і в README бібліотеки web-vitals, з дослівним
  запуском двох прикладів з README.

---

Лекцію написано для цього плану. Вона спирається на статті web.dev, README бібліотеки web-vitals і код пакета
Lighthouse та на власні запуски, описані поруч із кожним результатом. Тексти переказано своїми словами, а права на них
належать їхнім авторам.
