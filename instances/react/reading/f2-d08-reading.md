# Розбір читання. Фаза 2, день 8. `<Suspense>` і межі помилок

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні шість текстів. Чотири з них є сторінками довідника React: `<Suspense>`, `lazy`, `Component` і
`createRoot`. Два є сторінками документації Sentry, тобто сервісу, який збирає помилки з браузерів користувачів.
Sentry сьогодні лише читають: підключати збирач помилок ви навчитеся пізніше, у курсі Next.js, у дні 9 фази 7.

Читайте в такому порядку: спершу лекцію, потім `lazy`, бо вона найкоротша, потім `<Suspense>`, потім розділ про межі
помилок на сторінці `Component` разом із довідкою про два методи межі, потім розділ `Error logging in production`
сторінки `createRoot`. Сторінки Sentry залиште наостанок: вони показують, куди пізніше стане збирач помилок.
Специфікацій у сьогоднішньому читанні немає.

Приклади в документації React написано на JavaScript, а ваш проєкт написано на TypeScript. Чотири приклади зі сторінок
ми запустили у Vitest і показуємо поруч із ними, що вони надрукували: два приклади зі сторінки `<Suspense>`, межу
помилок зі сторінки `Component` і обробники помилок зі сторінки `createRoot`. Ці файли лежать у теці лабораторії
лекції, `spa/src/lab/f2-d08/`, і їхні назви починаються з `docs-`. Над кожним стоїть команда, яка його запускає, а в
коментарі на початку файла сказано, що ми змінили порівняно зі сторінкою. Теку лабораторії не видаляйте до практики
частини 4: її файли потрібні лекції й розбору читання всіх частин. Твердження, біля яких стоять слова «наш запуск»,
перевірено на React 19.3.1: частину у Vitest 5.1.0 із середовищем jsdom, тобто без справжнього браузера, частину в
`chrome-headless-shell` версії 158.0.8127.88, тобто в Chromium без вікна, у режимі розробки й у продакшн-збірці.
Об'єкт наших запусків описано в лекції: сторінка велосипедного маршруту зі списком зупинок, лінивим графіком висот і
кнопкою експорту. Код, який дав кожен результат, і справжній вивід стоять у лекції поруч із ним.

## `lazy`

**Де читати:** [react.dev/reference/react/lazy](https://react.dev/reference/react/lazy).

**Що це за текст.** Це коротка сторінка довідника про одну функцію. Перше речення каже, що `lazy` дає змогу відкласти
завантаження коду компонента, доки його вперше не відрендерять.

**Якщо часу мало,** прочитайте `Reference` і розділ `Troubleshooting`.

### `Reference` › `lazy(load)`

Функцію `lazy` викликають поза компонентами, на верхньому рівні модуля. Вона повертає компонент React, який можна
рендерити як звичайний. Пункт `Returns` додає головне: поки код ще вантажиться, спроба відрендерити такий компонент
змушує його **призупинитися**, англійською suspend. Лекція перекладає це словом «чекати». Щоб показати щось на час
очікування, потрібна межа `<Suspense>`.

### `Parameters`

Параметр один, `load`. Це функція, яка повертає обіцянку або інший **thenable**, тобто об'єкт, схожий на обіцянку,
бо в нього є метод `then`. Сторінка каже чотири речі про те, як React поводиться з `load`.

| Що каже сторінка | Що це означає для вас |
|------------------|------------------------|
| React не викликає `load`, поки компонент уперше не спробують відрендерити | модуль не завантажиться, якщо людина до нього не дійшла |
| після першого виклику React чекає завершення й рендерить поле `.default` результату | модуль має експортувати компонент як `export default` |
| і обіцянку, і її результат React запам'ятовує | `load` викликається один раз; наш запуск показав рядок «React викликав load» лише при першому рендері |
| якщо обіцянка відхилена, React кидає причину найближчій межі помилок | збій завантаження ловить межа помилок, а не `<Suspense>`; наш запуск показав у стеку компонентів рядок `at Lazy` |

### `load` function › `Returns`

Тут уточнено, чим має завершитися обіцянка: об'єктом, у якого поле `.default` містить коректний тип компонента.
Сторінка називає три приклади такого типу: функцію, компонент у `memo` і компонент у `forwardRef`. Функцію
`forwardRef` ви не вивчали, і сьогодні вона не потрібна.

### `Usage` › `Lazy-loading components with Suspense`

Розділ показує заміну звичайного імпорту.

Уривок, окремо не запускається:

```js
// приклад зі сторінки lazy
import { lazy } from 'react';

const MarkdownPreview = lazy(() => import('./MarkdownPreview.js'));
```

Сторінка нагадує, що вираз `import()` є динамічним імпортом і може потребувати підтримки збирача. Vite його підтримує:
лекція показала, що збірка поклала лінивий модуль в окремий файл. Далі сторінка ставить лінивий компонент усередину
`<Suspense>`.

Уривок, окремо не запускається:

```js
<Suspense fallback={<Loading />}>
  <h2>Preview</h2>
  <MarkdownPreview />
</Suspense>
```

Зверніть увагу: заголовок `<h2>Preview</h2>` теж стоїть усередині межі. Тому поки попередній перегляд вантажиться,
запасний вміст заміщує і його. Повний приклад сторінки має прапорець «Show preview» і функцію `delayForDemo`, яка
штучно затримує завантаження на дві секунди, щоб запасний вміст було видно. У вашому застосунку такої затримки немає,
тому на швидкій мережі запасний вміст може промайнути непомітно. Наш запуск у продакшн-збірці з уповільненою мережею
показав запасний вміст через 11 мс після клацання, а графік через 538 мс.

### `Troubleshooting` › `My lazy component's state gets reset unexpectedly`

Єдиний розділ про типову проблему. Не оголошуйте ледачий компонент усередині іншого компонента. Тоді кожен рендер
батька створює новий виклик `lazy`, тобто новий тип компонента, і React, за словами сторінки, скидає весь стан
усередині. Оголошуйте його на верхньому рівні модуля. Наш запуск показав трохи іншу шкоду. На React 19.3.1 стан
лишився, але `load` викликався знову, а вже показаний вміст на цей час сховався за запасним. Цей дослід стоїть у
теорії частини 1 і називається «`lazy` у тілі компонента дає зайве завантаження».

## `<Suspense>`

### `Reference` › `<Suspense>` › `Props`

**Де читати:** [react.dev/reference/react/Suspense](https://react.dev/reference/react/Suspense).

**Що це за текст.** Це довга сторінка довідника з багатьма живими прикладами. Перше речення каже, що `<Suspense>`
показує запасний вміст, доки його діти не завантажаться. Більшість прикладів завантажує дані через функцію `use`, яку
ви сьогодні лише впізнаєте. Частина розділів стосується серверного рендеру, і до них ви повернетеся у фазі 4.

**Якщо часу мало,** у частині 1 прочитайте лише `Props`, а в частині 2 розділи `Caveats`, `What activates a Suspense
boundary`, `Displaying a fallback while content is loading`, `Revealing content together at once` і `Preventing
already revealed content from hiding`.

Сторінка описує пропси.

- `children` є справжнім вмістом. Якщо щось усередині чекає, межа перемикається на `fallback`.
- `fallback` є запасним вмістом. Сторінка радить робити його легким: значок завантаження чи **скелет**, тобто сірий
  макет майбутнього вмісту. Коли діти готові, межа сама повертається до них. Окреме речення каже, що коли чекає сам
  `fallback`, спрацьовує найближча межа вище.
- `defer` є необов'язковим логічним пропсом: з ним React може спершу показати запасний вміст і відрендерити дітей
  пізніше, навіть якщо ніщо в них не чекає. Сторінка радить його для вмісту, який дорого рендерити. У типах
  `@types/react` 19.3, які стоять у шаблоні проєкту, такого пропса немає, а є пропс `name`, який підписує межу в
  React Developer Tools. Ні того, ні іншого ми не перевіряли.

### `Caveats`

Застереження варто прочитати всі. Таблиця каже, що означає кожне і що ми бачили.

| Застереження | Що воно означає | Що ми бачили |
|--------------|-----------------|--------------|
| межа не помічає запитів з ефекту чи обробника події | дані з `useEffect` не вмикають запасного вмісту | наш запуск прикладу `EffectAlbums` нижче: одразу після клацання на сторінці стоїть лише заголовок, без «Loading...» |
| стан частини, яка почала чекати до першого показу, не зберігається | коли все готове, React рендерить її з нуля | не перевіряли |
| якщо показаний вміст знову почав чекати, межа покаже `fallback`, якщо оновлення не позначено `startTransition` чи `useDeferredValue` | термінове оновлення ховає показаний вміст | наш запуск: у переході стара вкладка лишилася, термінове оновлення й `flushSync` сховали її |
| React показує готовий вміст не частіше ніж раз на 300 мс, рахуючи від попереднього показу | межі, які стали готовими майже одночасно, з'являються разом, а запасний вміст однієї межі видно щонайменше близько 300 мс | сторінка практики в продакшн-збірці без уповільнення мережі: файл звіту прийшов через 15–28 мс після клацання, а таблиця з'явилася через 303–305 мс |
| коли показаний вміст ховається, React прибирає його ефекти `useLayoutEffect` і запускає знову при показі | код, що міряє розміри, не міряє схованого | не перевіряли; наш запуск показав, що схований вміст лишається в документі зі стилем `display: none !important` |
| серверний рендер частинами й вибіркова гідратація пов'язані з Suspense | про це фаза 4 | не перевіряли |

### `Reference` › `What activates a Suspense boundary`

Розділ перелічує, що змушує межу чекати. Ось кожен пункт своїми словами.

- **Код ледачого компонента**, завантажений через `lazy`.
- **Обіцянка, прочитана функцією `use`.** Сюди належать і дані, які надсилають серверні компоненти, і дані з бібліотек
  із підтримкою Suspense.
- **Таблиця стилів** у тезі `<link rel="stylesheet">` із пропсом `precedence`. React чекає її завантаження, але не
  довше за певний час.
- **HTML великої межі під час серверного рендеру частинами.** Пересилання займає час, тому межа з великим вмістом
  чекає навіть тоді, коли в ній ніщо не призупинилося.
- **Шрифти й зображення.** Типово межа їх не чекає. Але коли появу межі анімує компонент `<ViewTransition>`, React
  чекає нових шрифтів і видимих зображень до 500 мс.
- **Важкий рендер** усередині межі з пропсом `defer`.

Підрозділ `Suspense-enabled frameworks` пояснює слова «бібліотека, що вміє чекати разом із Suspense» з картки дня.
Така бібліотека тримає кеш обіцянок і всередині викликає `use`. Без бібліотеки можна викликати `use` самому, якщо
обіцянка лежить у кеші й на кожному рендері та сама.

### `Usage` › `Displaying a fallback while content is loading`

Перший приклад показує сторінку виконавця, де альбоми завантажуються через `use`. Межа показує «Loading...», поки дані
не прийдуть. Функція `fetchData` у файлі `data.js` тримає обіцянки в `Map`, а коментар над нею прямо каже, що
справжній спосіб завантаження залежить від бібліотеки чи фреймворку. Приклад показує механізм, а не те, як писати
запити у вашому застосунку.

Ми запустили цей приклад у Vitest. Файл `data.js` зі сторінки лежить у лабораторії без змін під назвою
`docs-data.js`. Функція `getAlbums` у ньому чекає три секунди через `setTimeout`, щоб очікування було помітним:

Файл `spa/src/lab/f2-d08/docs-data.js`:

```js
// Note: the way you would do data fetching depends on
// the framework that you use together with Suspense.
// Normally, the caching logic would be inside a framework.

let cache = new Map();

export function fetchData(url) {
  if (!cache.has(url)) {
    cache.set(url, getData(url));
  }
  return cache.get(url);
}

async function getData(url) {
  if (url === '/the-beatles/albums') {
    return await getAlbums();
  } else {
    throw Error('Not implemented');
  }
}

async function getAlbums() {
  // Add a fake delay to make waiting noticeable.
  await new Promise(resolve => {
    setTimeout(resolve, 3000);
  });

  return [{
    id: 13,
    title: 'Let It Be',
    year: 1970
  }, {
    id: 12,
    title: 'Abbey Road',
    year: 1969
  }, {
    id: 11,
    title: 'Yellow Submarine',
    year: 1969
  }, {
    id: 10,
    title: 'The Beatles',
    year: 1968
  }, {
    id: 9,
    title: 'Magical Mystery Tour',
    year: 1967
  }, {
    id: 8,
    title: 'Sgt. Pepper\'s Lonely Hearts Club Band',
    year: 1967
  }, {
    id: 7,
    title: 'Revolver',
    year: 1966
  }, {
    id: 6,
    title: 'Rubber Soul',
    year: 1965
  }, {
    id: 5,
    title: 'Help!',
    year: 1965
  }, {
    id: 4,
    title: 'Beatles For Sale',
    year: 1964
  }, {
    id: 3,
    title: 'A Hard Day\'s Night',
    year: 1964
  }, {
    id: 2,
    title: 'With The Beatles',
    year: 1963
  }, {
    id: 1,
    title: 'Please Please Me',
    year: 1963
  }];
}
```

Компоненти `App`, `ArtistPage` і `Albums` ми зібрали в один файл тесту. Тест клацає кнопку й друкує текст документа
і кількість пунктів списку в різні моменти:

Файл `spa/src/lab/f2-d08/docs-albums.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f2-d08/docs-albums.test.jsx --config src/lab/f2-d08/lab.config.ts --disable-console-intercept`:

```jsx
// Приклад зі сторінки <Suspense>, розділ «Displaying a fallback while content is loading»:
// App, ArtistPage й Albums зібрано в один файл, data.js лежить поруч як docs-data.js без змін.
// Додано лише тест: він клацає кнопку й друкує текст документа в різні моменти.
import { act, Suspense, use, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { test } from 'vitest';
import { fetchData } from './docs-data.js';

globalThis.IS_REACT_ACT_ENVIRONMENT = true;

function App() {
  const [show, setShow] = useState(false);
  if (show) {
    return (
      <ArtistPage
        artist={{
          id: 'the-beatles',
          name: 'The Beatles',
        }}
      />
    );
  } else {
    return (
      <button onClick={() => setShow(true)}>
        Open The Beatles artist page
      </button>
    );
  }
}

function ArtistPage({ artist }) {
  return (
    <>
      <h1>{artist.name}</h1>
      <Suspense fallback={<Loading />}>
        <Albums artistId={artist.id} />
      </Suspense>
    </>
  );
}

function Loading() {
  return <h2>🌀 Loading...</h2>;
}

function Albums({ artistId }) {
  const albums = use(fetchData(`/${artistId}/albums`));
  return (
    <ul>
      {albums.map(album => (
        <li key={album.id}>
          {album.title} ({album.year})
        </li>
      ))}
    </ul>
  );
}

test('Albums через use', async () => {
  const container = document.createElement('div');
  const root = createRoot(container);
  const show = (when) =>
    console.log(`${when}: ${container.textContent.slice(0, 60)} | пунктів списку: ${container.querySelectorAll('li').length}`);
  await act(async () => root.render(<App />));
  show('до клацання');
  await act(async () => container.querySelector('button').click());
  show('одразу після клацання');
  await act(async () => new Promise((r) => setTimeout(r, 3100)));
  show('через 3,1 с');
});
```

Тест надрукував:

```text
до клацання: Open The Beatles artist page | пунктів списку: 0
одразу після клацання: The Beatles🌀 Loading... | пунктів списку: 0
через 3,1 с: The BeatlesLet It Be (1970)Abbey Road (1969)Yellow Submarine | пунктів списку: 13
```

Одразу після клацання межа показала запасний вміст «🌀 Loading...» поруч із заголовком, бо `Albums` чекав на обіцянку
з `fetchData`. Через три секунди обіцянка завершилася, і на місці запасного вмісту з'явилися 13 альбомів.

Далі в тому самому розділі стоїть протилежний приклад, `EffectAlbums`. Той самий список вантажиться в `useEffect`, і
коментар у коді каже, що межа цього запиту не бачить і запасного вмісту не покаже. Список просто порожній, поки дані
не прийдуть. Це відповідає першому застереженню сторінки. Ми запустили й цей приклад тим самим способом:

Файл `spa/src/lab/f2-d08/docs-effect-albums.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f2-d08/docs-effect-albums.test.jsx --config src/lab/f2-d08/lab.config.ts --disable-console-intercept`:

```jsx
// Приклад зі сторінки <Suspense>, той самий розділ, варіант EffectAlbums: дані вантажаться в ефекті.
// App, ArtistPage й EffectAlbums зібрано в один файл, data.js лежить поруч як docs-data.js без змін.
// Додано лише тест: він клацає кнопку й друкує текст документа в різні моменти.
import { act, Suspense, useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { test } from 'vitest';
import { fetchData } from './docs-data.js';

globalThis.IS_REACT_ACT_ENVIRONMENT = true;

function App() {
  const [show, setShow] = useState(false);
  if (show) {
    return (
      <ArtistPage
        artist={{
          id: 'the-beatles',
          name: 'The Beatles',
        }}
      />
    );
  } else {
    return (
      <button onClick={() => setShow(true)}>
        Open The Beatles artist page
      </button>
    );
  }
}

function ArtistPage({ artist }) {
  return (
    <>
      <h1>{artist.name}</h1>
      <Suspense fallback={<Loading />}>
        <EffectAlbums artistId={artist.id} />
      </Suspense>
    </>
  );
}

function Loading() {
  return <h2>🌀 Loading...</h2>;
}

function EffectAlbums({ artistId }) {
  const [albums, setAlbums] = useState([]);

  useEffect(() => {
    let active = true;
    fetchData(`/${artistId}/albums`).then(result => {
      if (active) {
        setAlbums(result);
      }
    });
    return () => {
      active = false;
    };
  }, [artistId]);

  // Suspense can't see this fetch, so its fallback never
  // shows. The list stays empty until the data arrives.
  return (
    <ul>
      {albums.map(album => (
        <li key={album.id}>
          {album.title} ({album.year})
        </li>
      ))}
    </ul>
  );
}

test('EffectAlbums через ефект', async () => {
  const container = document.createElement('div');
  const root = createRoot(container);
  const show = (when) =>
    console.log(`${when}: ${container.textContent.slice(0, 60)} | пунктів списку: ${container.querySelectorAll('li').length}`);
  await act(async () => root.render(<App />));
  show('до клацання');
  await act(async () => container.querySelector('button').click());
  show('одразу після клацання');
  await act(async () => new Promise((r) => setTimeout(r, 3100)));
  show('через 3,1 с');
});
```

Тест надрукував:

```text
до клацання: Open The Beatles artist page | пунктів списку: 0
одразу після клацання: The Beatles | пунктів списку: 0
через 3,1 с: The BeatlesLet It Be (1970)Abbey Road (1969)Yellow Submarine | пунктів списку: 13
```

Одразу після клацання на сторінці стоїть лише заголовок: напису «Loading...» немає, а список має нуль пунктів. Список
заповнився лише тоді, коли ефект отримав дані.

Кінець розділу показує те саме під час серверного рендеру частинами. Цей приклад потрібен у фазі 4.

### `Usage` › `Revealing content together at once`

Усе всередині однієї межі React вважає одним цілим. Якщо чекає хоч один компонент, запасний вміст заміщує всіх, а коли
все готове, усе з'являється разом. Сторінка додає, що компоненти, які чекають, не мусять бути прямими дітьми межі:
якщо перенести їх у проміжний компонент `Details`, поведінка не зміниться, бо найближча межа та сама.

### `Usage` › `Revealing nested content as it loads`

Тут межі вкладено одна в одну. Сторінка розписує послідовність кроків: поки біографія не готова, зовнішній
`BigSpinner` закриває все; коли біографія готова, вона з'являється, а на місці альбомів стоїть внутрішній
`AlbumsGlimmer`; коли готові й альбоми, вони заміщують `AlbumsGlimmer`. Наприкінці стоїть порада: не ставте межу
навколо кожного компонента, а ставте там, де дизайн передбачає окремий стан завантаження.

### `Usage` › `Showing stale content while fresh content is loading`

Цей розділ ви вже бачили з іншого боку на сторінці `useDeferredValue`. Без хука кожна нова літера пошуку ховає старі
результати за запасним вмістом. З `useDeferredValue` межа лишає на екрані старі результати, а напівпрозорість показує,
що вони застарілі.

### `Usage` › `Preventing already revealed content from hiding`

Головний розділ для теми «показаний вміст». Сторінка спершу показує маршрутизатор, у якому натискання кнопки одразу
ховає всю сторінку за `BigSpinner`, бо нова сторінка чекає даних. Потім вона загортає навігацію в `startTransition`, і
стара сторінка лишається, поки нова не готова. Наш запуск зробив те саме з двома лінивими вкладками: у переході стара
вкладка лишилася на екрані, а звичайне оновлення сховало її.

### `Usage` › `Indicating that a Transition is happening`

Продовження попереднього розділу. Щоб людина бачила, що навігація триває, сторінка бере `useTransition` замість
окремої функції `startTransition` і змінює стиль шапки, поки `isPending` дорівнює `true`.

### `Usage` › `Resetting Suspense boundaries on navigation`

Іноді старого вмісту лишати не треба: людина перейшла до профілю іншої людини. Тоді межі або компоненту над нею дають
`key` з ідентифікатором профілю. Новий `key` змушує React вважати межу новою, і вона показує запасний вміст. Сторінка
додає, що маршрутизатори з підтримкою Suspense мають робити це самі.

### `Usage` › `Providing a fallback for server errors and client-only content`

Розділ про серверний рендер. Якщо компонент упав на сервері, React не зупиняє рендеру, а кладе в HTML запасний вміст
найближчої межі `<Suspense>` і пробує ще раз уже в браузері. Якщо в браузері знову помилка, її отримує найближча межа
помилок. Сьогодні досить знати, що такий зв'язок є, а потрібен він у фазі 4.

### `Troubleshooting` › `How do I prevent the UI from being replaced by a fallback during an update?`

Відповідь коротка: позначте оновлення як нетермінове через `startTransition`. Сторінка підкреслює, що React запобігає
небажаному запасному вмісту лише в нетермінових оновленнях, і термінового рендеру він не відкладає. Межі, які
з'явилися в цьому оновленні вперше, однаково покажуть свій запасний вміст одразу. Окреме речення каже, що
маршрутизатор із підтримкою Suspense має сам загортати свої оновлення в `startTransition`.

## `Component`, розділ `Catching rendering errors with an Error Boundary`

**Де читати:** [react.dev/reference/react/Component](https://react.dev/reference/react/Component), розділ [Catching
rendering errors with an Error
Boundary](https://react.dev/reference/react/Component#catching-rendering-errors-with-an-error-boundary).

**Що це за текст.** Це сторінка довідника про базовий клас `Component`, тобто про компоненти-класи. Сторінка
починається з перестороги: нові компоненти радять писати функціями, а класи React підтримує заради старого коду. Межа
помилок є винятком, тому сьогодні з цієї сторінки потрібні лише розділ про межі й довідка про два методи. Класів ви ще
не писали, тому корисно переглянути й розділ `Defining a class component`. Примітка в розділі про межі називає
відповідь на загадку «Два клацання в кінозалі» з теорії цієї частини, тому спершу запишіть свою відповідь.

**Якщо часу мало,** прочитайте розділ `Catching rendering errors with an Error Boundary` і довідку про
`static getDerivedStateFromError` та `componentDidCatch`.

### `Usage` › `Defining a class component`

Компонент-клас продовжує вбудований клас `Component` через `extends` і має метод `render`, який повертає JSX. Пропси
лежать у полі `this.props`, тому замість `name` пишуть `this.props.name`. Сторінка наголошує, що хуки в класах не
працюють. Синтаксис класу, тобто `class`, `extends`, `this`, поля й статичні методи, пояснює лекція в розділі «Клас у
JavaScript у потрібному обсязі».

### `Usage` › `Catching rendering errors with an Error Boundary`

Перший абзац пояснює проблему. Якщо під час рендеру виникла помилка, React за замовчуванням прибирає з екрана свій
інтерфейс. Наш запуск це підтвердив: після помилки в одному рядку списку документ став порожнім разом із заголовком.
**Межа помилок**, англійською Error Boundary, є особливим компонентом, який показує запасний інтерфейс замість
частини, що впала.

Під цим стоїть примітка про те, чого межа не ловить. Таблиця зводить її з нашими запусками.

| Що не ловить межа | Наш запуск |
|-------------------|------------|
| помилки в обробниках подій | помилка в `onClick` дійшла до події `error` вікна, межа нічого не показала, в обох збірках |
| помилки серверного рендеру | не перевіряли |
| помилки в самій межі, а не в її дітях | помилку запасного екрана зловила зовнішня межа, а початкова помилка не потрапила в журнал |
| асинхронний код, як-от `setTimeout` чи `requestAnimationFrame` | помилка в `setTimeout` дійшла до події `error` вікна, межа нічого не показала |
| виняток: помилки функції, переданої в `startTransition` з хука `useTransition`, межа ловить | межа показала запасний екран |

Далі сторінка пояснює, що межа потребує методу `static getDerivedStateFromError`, а метод `componentDidCatch` додають,
якщо треба записати помилку кудись, наприклад у сервіс аналітики. Останнє речення абзацу згадує функцію
`captureOwnerStack`, яка в режимі розробки додає стек власників.

Потім іде приклад класу `ErrorBoundary`. Лекція наводить його повністю й розбирає за частинами. Тут варто помітити три
речі.

- Коментар у `componentDidCatch` показує, як виглядає стек компонентів: рядки на кшталт «in ComponentThatThrows
  (created by App)». У React 19.3.1 наш запуск показав інший запис: рядки починаються словом `at`, а замість «created
  by» стоїть файл із номером рядка, якщо він відомий, наприклад `at Avatar (…/docs-error-boundary.test.jsx:53:8)`.
- Виклик `React.captureOwnerStack()` позначено коментарем-попередженням: у продакшн-збірці цієї функції немає. Якщо
  скопіювати приклад як є, продакшн-збірка кине `TypeError` уже під час обробки помилки. Лекція в розділі «Стек
  компонентів і стек власників» частини 4 перевіряє це скриптом: у продакшн-збірці пакета `react` 19.3.1 тип
  `captureOwnerStack` дорівнює `undefined`.
- `render` повертає `this.props.fallback`, тому запасний екран передають пропсом, як показує наступний фрагмент
  сторінки з `<ErrorBoundary fallback={<p>Something went wrong</p>}>`.

Ми запустили цей приклад у Vitest. Клас `ErrorBoundary` скопійовано без змін. Функції `logErrorToMyService` на
сторінці немає, тому ми написали власну, яка друкує свої три аргументи. Компонент `Profile` рендерить `Avatar`, а
`Avatar` кидає помилку:

Файл `spa/src/lab/f2-d08/docs-error-boundary.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f2-d08/docs-error-boundary.test.jsx --config src/lab/f2-d08/lab.config.ts --disable-console-intercept`:

```jsx
// Приклад зі сторінки Component, розділ «Catching rendering errors with an Error Boundary».
// Клас ErrorBoundary скопійовано без змін. Додано функцію logErrorToMyService, якої в прикладі немає:
// вона друкує свої три аргументи. Додано компонент Profile, який кидає помилку, і сам тест.
import * as React from 'react';
import { act } from 'react';
import { createRoot } from 'react-dom/client';
import { test } from 'vitest';

globalThis.IS_REACT_ACT_ENVIRONMENT = true;

function logErrorToMyService(error, componentStack, ownerStack) {
  const cut = (s) => s.replaceAll(process.cwd(), '…/spa');
  console.log(`error: ${String(error)}`);
  console.log(`componentStack:${cut(componentStack)}`);
  console.log(`ownerStack:${cut(ownerStack)}`);
}

class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(error) {
    // Update state so the next render will show the fallback UI.
    return { hasError: true };
  }

  componentDidCatch(error, info) {
    logErrorToMyService(
      error,
      // Example "componentStack":
      //   in ComponentThatThrows (created by App)
      //   in ErrorBoundary (created by App)
      //   in div (created by App)
      //   in App
      info.componentStack,
      // Warning: `captureOwnerStack` is not available in production.
      React.captureOwnerStack(),
    );
  }

  render() {
    if (this.state.hasError) {
      // You can render any custom fallback UI
      return this.props.fallback;
    }

    return this.props.children;
  }
}

function Avatar() {
  throw new Error('аватар не завантажився');
}

function Profile() {
  return (
    <div>
      <Avatar />
    </div>
  );
}

function App() {
  return (
    <ErrorBoundary fallback={<p>Something went wrong</p>}>
      <Profile />
    </ErrorBoundary>
  );
}

test('межа з прикладу Component', async () => {
  const container = document.createElement('div');
  const root = createRoot(container, { onCaughtError: () => {} }); // типовий console.error React тут не потрібен
  await act(async () => root.render(<App />));
  console.log(`документ: ${container.textContent}`);
});
```

Тест надрукував:

```text
error: Error: аватар не завантажився
componentStack:
    at Avatar (…/spa/src/lab/f2-d08/docs-error-boundary.test.jsx:53:8)
    at div (<anonymous>)
    at Profile (<anonymous>)
    at ErrorBoundary (…/spa/src/lab/f2-d08/docs-error-boundary.test.jsx:24:3)
    at App (<anonymous>)
ownerStack:
    at App (…/spa/src/lab/f2-d08/docs-error-boundary.test.jsx:67:57)
документ: Something went wrong
```

Тут видно обидва стеки. Стек компонентів іде від `Avatar`, що впав, через `div` і `Profile` до межі й `App`, тобто
показує, де `Avatar` стоїть у дереві. Стек власників має один рядок `at App`, бо JSX з `ErrorBoundary` і `Profile`
написано в компоненті `App`. Біля `Profile` і `App` у стеку компонентів стоїть `<anonymous>` замість файла. Чому React
знайшов місце в коді лише для частини компонентів, сторінка не пояснює, і ми цього не розбирали. Документ показав
запасний екран з пропса `fallback`.

Розділ закінчується порадою, де ставити межі. Огортати кожен компонент не треба. Межу ставлять там, де людині має сенс
побачити повідомлення про помилку: у програмі повідомлень навколо списку розмов і навколо кожного повідомлення, але не
навколо кожного аватара. Остання примітка каже, що функцією межу поки написати не можна, а замість власного класу
можна взяти пакет `react-error-boundary`. Практика дня просить власний клас.

### `Reference` › `static getDerivedStateFromError(error)`

Цей метод описано на тій самій сторінці, але в розділі `Reference`, далеко від прикладу. React викликає його, коли
дочірній компонент, хоч би як глибоко він стояв, кинув помилку під час рендеру. Метод має повернути стан, з яким межа
покаже повідомлення про помилку.

- **`Parameters`.** Метод отримує кинуте значення. Сторінка нагадує, що здебільшого це об'єкт `Error`, але JavaScript
  дозволяє кинути будь-що, навіть рядок чи `null`. Тому в TypeScript параметр має тип `unknown`.
- **`Returns`.** Метод повертає стан, який каже межі показати запасний екран.
- **`Caveats`.** Метод має бути чистою функцією. Для побічних дій, наприклад виклику аналітики, потрібен
  `componentDidCatch`. Наш запуск показав, чому чистота тут важлива: React викликав цей метод двічі на одну помилку,
  бо після невдалого рендеру робить ще одну синхронну спробу.

Примітка наприкінці каже, що відповідника цього методу для функцій поки немає, і повторює пораду про один спільний
клас межі або пакет `react-error-boundary`.

### `Reference` › `componentDidCatch(error, info)`

React викликає цей метод, коли дочірній компонент кинув помилку під час рендеру. Сторінка радить ним записувати
помилку в сервіс звітів у продакшн-збірці. Клас, який має обидва методи, сторінка й називає межею помилок.

- **`Parameters`.** Перший параметр той самий, що в `getDerivedStateFromError`. Другий, `info`, має поле
  `componentStack`, тобто стек компонентів: компонент, що кинув помилку, і всі його батьки з назвами та місцями у
  вихідному коді. Сторінка попереджає, що в продакшн-збірці назви стиснуті, і радить розшифровувати стек картами коду
  так само, як звичайні стеки помилок. Наш запуск у продакшн-збірці показав рядки `at ie`, `at S`, `at x` замість
  `StopRow`, `StopList` і межі.
- **`Returns`.** Метод нічого не повертає.
- **`Caveats`.** Тут два пункти. Перший каже, що раніше запасний екран показували, викликаючи `setState` усередині
  `componentDidCatch`, і що тепер для цього є `getDerivedStateFromError`. Другий каже, що в режимі розробки помилки,
  зловлені `componentDidCatch`, доходять до `window`, а в продакшн-збірці ні. Наш запуск на React 19.3.1 цього не
  підтвердив: зловлена помилка не дала події `error` вікна ні в режимі розробки, ні в продакшн-збірці. Посібник з
  переходу на React 19 пояснює, що React більше не кидає зловлену помилку вдруге, а друкує її через `console.error`.
  Схоже, що другий пункт описує поведінку старших версій.

## `createRoot`, розділ `Error logging in production`

**Де читати:**
[react.dev/reference/react-dom/client/createRoot](https://react.dev/reference/react-dom/client/createRoot), розділ
[Error logging in production](https://react.dev/reference/react-dom/client/createRoot#error-logging-in-production).

**Що це за текст.** Це сторінка довідника про функцію, яка створює корінь React у DOM-елементі. Ваш `main.tsx` уже
викликає її. Сьогодні з неї потрібні опис параметрів і розділ про журнал помилок.

**Якщо часу мало,** прочитайте `Parameters` і `Error logging in production`.

### `Reference` › `createRoot(domNode, options?)` › `Parameters`

Перший параметр, `domNode`, є DOM-елементом, у якому React малюватиме. Другий, `options`, є необов'язковим об'єктом
параметрів кореня. Три з них стосуються помилок, і всі три отримують помилку та об'єкт `errorInfo` з полем
`componentStack`.

| Параметр | Коли React його викликає | Наш запуск |
|----------|--------------------------|------------|
| `onCaughtError` | межа помилок зловила помилку | викликано один раз, перед `componentDidCatch` межі |
| `onUncaughtError` | помилку не зловила жодна межа | у браузері викликано, документ порожній; у Vitest під `act` не викликано, бо `act` кидає помилку сам; у Vitest без `act` викликано, як показує запуск прикладу нижче |
| `onRecoverableError` | React сам оговтався від помилки | компонент упав лише на першій спробі; React показав справжній вміст і передав власну помилку з початковою в полі `cause` |

Четвертий параметр, `identifierPrefix`, стосується хука `useId` і сьогодні не потрібен. Окремий розділ
`Troubleshooting` нагадує типову помилку: параметри передають у `createRoot`, а не другим аргументом у `root.render`.

### `Usage` › `Error logging in production`

Перше речення каже, що за замовчуванням React друкує всі помилки в консоль. Щоб зробити власний звіт, передають три
параметри з розділу вище. Перший приклад передає лише `onCaughtError`, який надсилає звіт функцією
`reportCaughtError`, крім помилки з текстом «Known error». Такий фільтр показує, що в обробнику можна відкинути
помилки, про які ви вже знаєте.

Другий приклад складається з двох файлів. Файл `reportError.js` має функцію `reportError`, яка друкує тип помилки,
саму помилку й стек компонентів через `console.error`, і три обробники, які її викликають. Коментар у ній каже, що
`console.error` стоїть тут лише для показу, а справжня реалізація залежить від вас. Файл з `createRoot` передає ці три
обробники в корінь. Над ними стоїть важливий коментар: у режимі розробки ці параметри варто прибрати, щоб лишалися
типові обробники React, або зробити власне вікно для помилок. У прикладі їх передано завжди лише для показу.

Наш запуск пояснює, навіщо цей коментар. Без ваших обробників React у режимі розробки друкує, у якому компоненті
сталася помилка і яка межа її зловила, а для помилки без межі ще й радить поставити межу. З вашими обробниками цих
повідомлень немає, бо ваш код заміняє типовий. Для помилки без межі зникає навіть подія `error` вікна, бо типовий
обробник передавав помилку функції `reportError`, а ваш цього не робить.

Третій файл прикладу, `App.js`, має компонент `Boom`, який падає, бо звертається до неіснуючої змінної, і дві кнопки:
одна показує `Boom` без межі, друга показує його всередині `ErrorBoundary`. Перша кнопка дає помилку без межі, друга
дає помилку, яку зловила межа. Практика дня робить те саме з помилкою, кинутою в рендері.

Ми запустили всі три файли прикладу одним тестом. Функції з `reportError.js` і компоненти з `App.js` скопійовано без
змін. Змінилися дві речі. Тест підміняє `console.error`, щоб той друкував кожен аргумент рядком і скорочував шлях до
теки проєкту, бо інакше кожна помилка друкувала б десятки рядків стека з `node_modules`. І тест працює без `act`,
тобто прапорець `IS_REACT_ACT_ENVIRONMENT` дорівнює `false`, а між кроками тест просто чекає 50 мс. Лекція в розділі
«Чому в тестах `onUncaughtError` мовчить» пояснює, чому під `act` цей обробник не викликався б:

Файл `spa/src/lab/f2-d08/docs-error-logging.test.jsx`, запуск з теки `spa`: `npx vitest run src/lab/f2-d08/docs-error-logging.test.jsx --config src/lab/f2-d08/lab.config.ts --disable-console-intercept`:

```jsx
// Приклад зі сторінки createRoot, розділ «Error logging in production»: три файли зібрано в один.
// Функції з reportError.js і компоненти з App.js скопійовано без змін. Змінено лише те, як друкується:
// console.error підмінено так, що він друкує кожен аргумент рядком і скорочує шлях до теки проєкту.
// Тест працює без act: інакше act сам кинув би помилку без межі, і onUncaughtError не викликався б.
import { Component, useState } from "react";
import { createRoot } from "react-dom/client";
import { test } from "vitest";

globalThis.IS_REACT_ACT_ENVIRONMENT = false;
console.error = (...args) =>
  console.log("console.error:", args.map((a) => String(a).replaceAll(process.cwd(), "…/spa")).join(" | "));

function reportError({ type, error, errorInfo }) {
  // The specific implementation is up to you.
  // `console.error()` is only used for demonstration purposes.
  console.error(type, error, "Component Stack: ");
  console.error("Component Stack: ", errorInfo.componentStack);
}

export function onCaughtErrorProd(error, errorInfo) {
  if (error.message !== "Known error") {
    reportError({ type: "Caught", error, errorInfo });
  }
}

export function onUncaughtErrorProd(error, errorInfo) {
  reportError({ type: "Uncaught", error, errorInfo });
}

export function onRecoverableErrorProd(error, errorInfo) {
  reportError({ type: "Recoverable", error, errorInfo });
}

function Boom() {
  foo.bar = "baz";
}

class ErrorBoundary extends Component {
  state = { hasError: false };

  static getDerivedStateFromError(error) {
    return { hasError: true };
  }

  render() {
    if (this.state.hasError) {
      return <h1>Something went wrong.</h1>;
    }
    return this.props.children;
  }
}

function App() {
  const [triggerUncaughtError, settriggerUncaughtError] = useState(false);
  const [triggerCaughtError, setTriggerCaughtError] = useState(false);

  return (
    <>
      <button onClick={() => settriggerUncaughtError(true)}>
        Trigger uncaught error
      </button>
      {triggerUncaughtError && <Boom />}
      <button onClick={() => setTriggerCaughtError(true)}>
        Trigger caught error
      </button>
      {triggerCaughtError && (
        <ErrorBoundary>
          <Boom />
        </ErrorBoundary>
      )}
    </>
  );
}

test("обробники з прикладу createRoot", async () => {
  const pause = (ms) => new Promise((r) => setTimeout(r, ms));
  const container = document.createElement("div");
  const root = createRoot(container, {
    // Keep in mind to remove these options in development to leverage
    // React's default handlers or implement your own overlay for development.
    // The handlers are only specified unconditionally here for demonstration purposes.
    onCaughtError: onCaughtErrorProd,
    onRecoverableError: onRecoverableErrorProd,
    onUncaughtError: onUncaughtErrorProd,
  });
  root.render(<App />);
  await pause(50);
  console.log(`документ: ${container.textContent}`);
  const button = (text) => [...container.querySelectorAll("button")].find((b) => b.textContent === text);
  button("Trigger caught error").click();
  await pause(50);
  console.log(`після «Trigger caught error»: ${container.textContent}`);
  button("Trigger uncaught error").click();
  await pause(50);
  console.log(`після «Trigger uncaught error»: "${container.textContent}"`);
});
```

Тест надрукував:

```text
документ: Trigger uncaught errorTrigger caught error
console.error: Caught | ReferenceError: foo is not defined | Component Stack: 
console.error: Component Stack:  | 
    at Boom (…/spa/src/lab/f2-d08/docs-error-logging.test.jsx:49:2)
    at ErrorBoundary (…/spa/src/lab/f2-d08/docs-error-logging.test.jsx:52:1)
    at App (…/spa/src/lab/f2-d08/docs-error-logging.test.jsx:69:92)
після «Trigger caught error»: Trigger uncaught errorTrigger caught errorSomething went wrong.
console.error: Uncaught | ReferenceError: foo is not defined | Component Stack: 
console.error: Component Stack:  | 
    at Boom (…/spa/src/lab/f2-d08/docs-error-logging.test.jsx:49:2)
    at App (…/spa/src/lab/f2-d08/docs-error-logging.test.jsx:69:92)
після «Trigger uncaught error»: ""
```

Спершу тест натиснув «Trigger caught error». Межа зловила `ReferenceError`, React викликав `onCaughtErrorProd`, і той
двічі надрукував через `console.error`: тип помилки з самою помилкою і стек компонентів. На місці `Boom` з'явився
заголовок «Something went wrong.». Потім тест натиснув «Trigger uncaught error». Цю помилку не зловила жодна межа,
тому React викликав `onUncaughtErrorProd` і прибрав з екрана весь інтерфейс кореня: документ став порожнім, зникли
навіть обидві кнопки.

## `Sentry for React`, розділ `Capture React Errors (React 19+)`

**Де читати:**
[docs.sentry.io/platforms/javascript/guides/react](https://docs.sentry.io/platforms/javascript/guides/react/).

**Що це за текст.** Це сторінка документації Sentry з першим підключенням SDK для React. **SDK**, тобто software
development kit, тут означає пакет `@sentry/react`, який ставлять у застосунок, щоб він надсилав помилки в Sentry.
Сторінка покрокова: встановити пакет, налаштувати, перевірити. Розбір переказує її своїми словами й не наводить коду,
бо умови цієї документації відрізняються від умов документації React.

**Якщо часу мало,** прочитайте лише `Capture React Errors (React 19+)`.

### `Install`

Пакет ставлять командою `npm install @sentry/react`. Сьогодні ви його не ставите.

### `Configure` › `Initialize the Sentry SDK` і `Apply Instrumentation to Your App`

Налаштування Sentry кладуть в окремий файл, у прикладі він називається `instrument.js`. Сторінка двічі наголошує, що
цей файл імпортують першим рядком у точці входу застосунку, ще до інших імпортів. Причини сторінка не пояснює.
Найпростіше пояснення таке: модулі виконуються в порядку імпортів, тому лише перший імпорт гарантує, що SDK почне
слухати помилки раніше за будь-який інший код. У вашому проєкті точкою входу є `main.tsx`.

### `Configure` › `Capture React Errors (React 19+)`

Розділ, заданий на сьогодні. Перше речення каже, що React 19 додав хуки помилок, які поєднуються з Sentry. Під хуками
тут мають на увазі не хуки React на кшталт `useState`, а три параметри `createRoot` з читання вище. Приклад передає в
кожен із них функцію `Sentry.reactErrorHandler()`. Для `onUncaughtError` вона ще отримує власну функцію, яка друкує
попередження з помилкою і стеком компонентів, тобто Sentry дає змогу і надіслати звіт, і додати свою дію.

Під прикладом стоїть згорнута примітка для React 18 і старших версій. Там хуків помилок немає, тому помилки рендеру
ловлять компонентом `Sentry.ErrorBoundary`, який і показує запасний екран, і надсилає звіт.

Навіщо це сьогодні. Ваш обробник `onCaughtError` з практики стоїть саме там, де пізніше стане
`Sentry.reactErrorHandler()`. Якщо ви колись підключите Sentry, міняти доведеться один рядок `createRoot`, а не межі.

### `Configure` › `Add Readable Stack Traces With Source Maps`

Сторінка називає карти коду обов'язковими для помилок з продакшн-збірки, бо без них стек вказує на стиснутий код. Наш
запуск показав, як це виглядає: `at ie` замість `at StopRow`. Налаштовують це майстром Sentry, і ви зробите це в курсі
Next.js.

### `Verify Your Setup`

Сторінка пропонує перевірити підключення кнопкою, яка кидає помилку в `onClick`, і окремо попереджає, що помилки,
викликані з консолі інструментів розробника, Sentry не бачить. Наш запуск показав, що помилку з `onClick` межа й
параметри кореня не отримують, вона доходить лише до події `error` вікна. Отже, таку помилку SDK може отримати лише
через загальний обробник вікна, а не через межу.

## `React Error Boundary`, розділ `Error Hooks vs ErrorBoundary`

**Де читати:**
[docs.sentry.io/platforms/javascript/guides/react/features/error-boundary](https://docs.sentry.io/platforms/javascript/guides/react/features/error-boundary/).

**Що це за текст.** Це сторінка документації Sentry про її власний компонент межі помилок і про те, коли брати його, а
коли параметри `createRoot`. Як і попередню, розбір її лише переказує.

**Якщо часу мало,** прочитайте `Quick Reference` і `Error Hooks vs ErrorBoundary`.

### `Quick Reference`

Таблиця з п'яти рядків: ситуація і рішення. Для React 19 загальний звіт про всі помилки дають параметри `createRoot` з
`reactErrorHandler()`. Обробку помилки в окремій частині сторінки із запасним екраном дає `Sentry.ErrorBoundary`.
Позначити, з якої частини застосунку прийшла помилка, допомагає пропс `beforeCapture`. Для власного класу межі є
функція `captureReactException`, яку викликають у `componentDidCatch`.

### `Basic Usage`

Компонент `Sentry.ErrorBoundary` огортає частину сторінки й отримує пропс `fallback`, як межа з довідника React.
Сторінка перелічує, що стається, коли всередині впала помилка: Sentry отримує помилку разом зі стеком компонентів,
замість частини з'являється запасний екран, а решта застосунку працює далі.

### `Error Hooks vs ErrorBoundary`

Розділ, заданий на сьогодні. Сторінка порівнює два підходи таблицею.

| Підхід | Що охоплює | Що робить |
|--------|------------|-----------|
| `reactErrorHandler()` у параметрах `createRoot`, React 19 і новіші | увесь застосунок | лише надсилає звіт, інтерфейсу не змінює |
| `Sentry.ErrorBoundary` | лише огорнуту частину | надсилає звіт і показує запасний екран для цієї частини |

Далі сторінка каже, що в React 19 ці підходи доповнюють один одного. Параметри кореня є загальною страховкою для
звітів, а межі дають запасні екрани для окремих частин. У React 18 і старших межа є головним інструментом і для
звітів, і для запасного екрана. Приклад під таблицею показує саме таку пару: три параметри кореня з
`reactErrorHandler()` і окрему межу навколо панелі `Dashboard`.

Для вашої практики висновок той самий, що й з довідника React. Межа відповідає за те, що людина бачить, коли частина
впала, а параметри кореня відповідають за те, куди піде повідомлення про помилку.

### `Multiple Boundaries`, `Custom Error Boundaries` і `Fallback UI Options`

Решту сторінки сьогодні досить переглянути.

- **`Multiple Boundaries`.** Окремі межі для бічної панелі й основного вмісту, щоб збій однієї частини не зачіпав
  іншої. Пропс `beforeCapture` додає до звіту позначку частини сторінки.
- **`Custom Error Boundaries`.** Власний клас межі, у якому `componentDidCatch` викликає
  `Sentry.captureReactException`. Сторінка окремо підкреслює, що власна межа мусить бути класом і що це вимога React,
  а не Sentry. Функція потребує SDK версії 9.8.0 чи новішої.
- **`Fallback UI Options`.** Пропс `fallback` може бути не лише елементом, а й функцією, яка отримує помилку, стек
  компонентів і функцію `resetError`. Остання скидає межу й пробує відрендерити вміст ще раз, тобто робить те, що в
  лекції описано як скидання стану межі.

## Запитання для перевірки

**1. Модуль ледачого компонента експортує його так: `export function Chart() {...}`. Що піде не так?**

<details><summary>Відповідь</summary>

Сторінка `lazy` вимагає, щоб обіцянка `load` завершилася об'єктом, у якого поле `.default` містить компонент.
Іменований експорт `Chart` не потрапляє в `.default`, тому React не знайде компонента. Модуль має експортувати
компонент як `export default`.

</details>

**2. Компонент завантажує дані в `useEffect`, а навколо стоїть `<Suspense>`. Чому запасний вміст не з'являється?**

<details><summary>Відповідь</summary>

Перше застереження сторінки `<Suspense>` каже, що межа не помічає запитів з ефектів і обробників. Компонент нічого не
чекає: він одразу рендериться з порожніми даними. Межу вмикають лише лінивий код, обіцянка, прочитана через `use`, і
кілька випадків серверного рендеру.

</details>

**3. Чому `getDerivedStateFromError` має бути чистим, а `componentDidCatch` ні?**

<details><summary>Відповідь</summary>

`getDerivedStateFromError` React викликає під час рендеру, щоб отримати новий стан межі, а рендер може повторюватися:
наш запуск показав два виклики на одну помилку. `componentDidCatch` React викликає, коли запасний екран уже показано,
і там дозволено побічні дії, наприклад звіт збирачу.

</details>

**4. Примітка на сторінці `Component` перелічує, чого межа не ловить. Назвіть пункти й виняток.**

<details><summary>Відповідь</summary>

Межа не ловить помилок в обробниках подій, під час серверного рендеру, у самій межі та в асинхронному коді на кшталт
`setTimeout`. Виняток стосується функції, переданої в `startTransition` з хука `useTransition`: її помилки межа
ловить.

</details>

**5. Чому приклад на сторінці `createRoot` радить прибрати власні обробники в режимі розробки?**

<details><summary>Відповідь</summary>

Власний обробник заміняє типовий. Типовий у режимі розробки друкує назву компонента, що впав, і назву межі, а для
помилки без межі радить її поставити. З власним обробником ці підказки зникають, тому для розробки або лишають типові
обробники, або роблять власне вікно для помилок.

</details>

**6. Документація Sentry для React 19 радить і параметри `createRoot`, і `Sentry.ErrorBoundary`. Навіщо обидва?**

<details><summary>Відповідь</summary>

Параметри кореня з `reactErrorHandler()` надсилають звіти про всі помилки застосунку, але інтерфейсу не змінюють. Межа
показує запасний екран для своєї частини сторінки й може позначити, з якої частини прийшла помилка. Одне відповідає за
звіт, друге за те, що бачить людина.

</details>

**7. Застереження до `componentDidCatch` каже, що в режимі розробки зловлені помилки доходять до `window`. Що показав
наш запуск і чим це пояснюється?**

<details><summary>Відповідь</summary>

На React 19.3.1 зловлена помилка не дала події `error` вікна ні в режимі розробки, ні в продакшн-збірці: React
надрукував її через `console.error`, і все. Посібник з переходу на React 19 каже, що React більше не кидає зловлену
помилку вдруге. Отже, застереження, схоже, описує старші версії.

</details>
