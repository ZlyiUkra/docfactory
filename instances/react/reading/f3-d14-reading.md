# Розбір читання. Фаза 3, день 14. Наскрізні тести

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні п'ять сторінок документації Playwright: `Writing tests`, `Locators`, `Assertions`, `Web server` і
`Trace viewer`. До них розбір додає дві короткі сторінки, на які вони посилаються: `Auto-waiting` і `Timeouts`.

Читайте в такому порядку: спершу лекцію, потім `Writing tests` з цим розбором, потім `Locators` і `Assertions`, потім
`Web server`, а `Trace viewer` наостанок. `Writing tests` займає 10 хвилин, `Locators` і `Assertions` 20, `Web server`
5, `Trace viewer` 10.

Сервер `playwright-docs` тримає документацію Playwright для JavaScript, Python, Java і .NET; план дня каже, що без
названої версії відповідь буде для Playwright 1.63, а найновіша версія на сервері 1.64. У вашому `spa` `npm` поставив
1.66.0; сторінки, які ми розбираємо, від цього не змінилися. Приклади на сторінках часто стоять одразу чотирма мовами:
читайте блоки JavaScript, вони збігаються з TypeScript. Запускали ми перший приклад зі сторінки `Writing tests` і приклад
`Locate by role` зі сторінки `Locators`: їхній вивід стоїть у тих розділах. Твердження, біля яких стоять слова «наш запуск», перевірено на Playwright 1.66.0 з
Chromium 160; код, який дав кожен результат, стоїть у лекції або в цьому розборі. Документація Playwright поширюється
за ліцензією Apache 2.0, тому приклади наведено дослівно.

## Playwright: `Writing tests`

**Де читати:** [playwright.dev/docs/writing-tests](https://playwright.dev/docs/writing-tests).

**Що це за текст.** Перша сторінка про те, як написати тест: дії, перевірки, ізоляція, хуки.

**Якщо часу мало,** прочитайте вступ, `First test`, `Actions` і `Test Isolation`.

Вступ формулює всю ідею в одному реченні: тести Playwright діють і перевіряють стан. Далі сказано, що Playwright сам
чекає перевірок придатності перед кожною дією, тож ручні паузи й боротьба з перегонами не потрібні, а перевірки
Playwright описують очікування, які згодом виконаються, і тому не потребують пауз і не залежать від того, хто кого
випередив.

`First test` дає два тести для сайту playwright.dev. Ми запустили їх дослівно. Файл у документації зветься
`example.spec.ts`, як його створює команда початкового налаштування Playwright, але в нашому `spa` таку назву підхопив
би й Vitest, як показала лекція в розділі «Vitest і Playwright в одному проєкті». Тому код лежить у файлі
`example.e2e.ts`, а найменші налаштування шукають саме такі файли.

Файл `spa/src/lab/f3-d14/docs/example.e2e.ts`:

```ts
import { test, expect } from '@playwright/test';

test('has title', async ({ page }) => {
  await page.goto('https://playwright.dev/');

  // Expect a title "to contain" a substring.
  await expect(page).toHaveTitle(/Playwright/);
});

test('get started link', async ({ page }) => {
  await page.goto('https://playwright.dev/');

  // Click the get started link.
  await page.getByRole('link', { name: 'Get started' }).click();

  // Expects page to have a heading with the name of Installation.
  await expect(page.getByRole('heading', { name: 'Installation' })).toBeVisible();
});
```

Файл `spa/src/lab/f3-d14/docs/playwright.config.ts`:

```ts
// Найменші налаштування для дослівного прикладу зі сторінки Playwright «Writing tests»: тека з
// тестом, файли *.e2e.ts і звіт рядками. Приклад відкриває справжній сайт playwright.dev, тож потрібна мережа.
import { defineConfig } from "@playwright/test";

export default defineConfig({ testDir: ".", testMatch: "*.e2e.ts", reporter: "list" });
```

```text
$ npx playwright test --config src/lab/f3-d14/docs/playwright.config.ts example
Running 2 tests using 1 worker

  ✓  1 src/lab/f3-d14/docs/example.e2e.ts:3:1 › has title (1.4s)
  ✓  2 src/lab/f3-d14/docs/example.e2e.ts:10:1 › get started link (1.2s)

  2 passed (3.5s)
```

Наш запуск дав два зелені тести проти справжнього сайту, тож для цього прикладу потрібна мережа. Слово `example`
наприкінці команди запускає лише цей файл: у теці `docs` лежить ще приклад зі сторінки `Locators`. Що в ньому видно:

- `await page.goto(...)` відкриває сторінку. Розділ `Navigation` додає, що Playwright чекає, доки сторінка
  завантажиться, і лише потім іде далі.
- `await expect(page).toHaveTitle(/Playwright/)` перевіряє заголовок регулярним виразом, тобто «містить слово
  Playwright».
- Другий тест клацає посилання «Get started», знайдене за роллю й назвою, і перевіряє, що на новій сторінці видно
  заголовок «Installation». Жодної паузи між клацанням і перевіркою немає: перевірка сама дочекалася нової сторінки.

Розділ `Basic actions` має таблицю найчастіших дій: `check`, `click`, `uncheck`, `hover`, `fill`, `focus`, `press`,
`setInputFiles`, `selectOption`. Розділ `Test Isolation` пояснює, що сторінку `page` кожен тест отримує в окремому
контексті браузера, рівнозначному новому профілю, тож тести не бачать нічого один від одного.

**Навіщо це вам.** Тести практики будуються так само: дія, перевірка, що чекає сама, наступна дія.

## Playwright: `Locators`

**Де читати:** [playwright.dev/docs/locators](https://playwright.dev/docs/locators).

**Що це за текст.** Як знаходити елементи на сторінці.

**Якщо часу мало,** прочитайте `Quick Guide`, `Locate by role`, `Locate by label` і `Strictness`.

`Quick Guide` перелічує сім рекомендованих локаторів, від `getByRole` до `getByTestId`, і показує приклад входу:
заповнити поля за підписами «User Name» і «Password», клацнути кнопку «Sign in» за роллю і перевірити привітання за
текстом. Порівняйте з розділом `Priority` документації Testing Library з дня «Тести компонентів»: порядок і причини ті
самі.

`Locate by role` пояснює, що пошук за роллю відображає, як сторінку сприймають люди і допоміжні технології, наприклад
що елемент кнопка чи прапорець, і що до ролі зазвичай додають доступну назву. Примітка нижче важлива: локатори за
роллю не замінюють перевірки доступності, але дають ранній сигнал про відхилення від правил ARIA. Розділ закінчується
порадою ставити пошук за роллю першим. `Locate by label` радить `getByLabel` для полів форми.

`Strictness` пояснює, що локатори суворі: дія над локатором, що знайшов кілька елементів, кидає помилку.

Ми запустили приклад із розділу `Locate by role`: розмітку сторінки й три рядки коду дослівно. Сторінки на сервері
тут немає: тест сам ставить розмітку методом `page.setContent`, тож запуск не потребує ні мережі, ні сервера. Другий
тест додає другу кнопку, «Submit later», назва якої теж підходить під регулярний вираз `/submit/i`, і показує, що
каже розділ `Strictness` на ділі. Параметр `{ timeout: 1000 }` скорочує очікування клацання до однієї секунди.

Файл `spa/src/lab/f3-d14/docs/by-role.e2e.ts`, запуск з теки `spa`: `npx playwright test --config src/lab/f3-d14/docs/playwright.config.ts by-role`:

```ts
// Приклад із розділу «Locate by role» сторінки Playwright «Locators»: розмітка й три рядки коду стоять дослівно.
// Розмітку тест ставить сам через page.setContent, тож ні мережа, ні сервер не потрібні. Другий тест додає другу
// кнопку, назва якої теж підходить під /submit/i, і показує суворість локаторів з розділу «Strictness».
import { test, expect } from '@playwright/test';

const html = `<h3>Sign up</h3>
<label>
  <input type="checkbox" /> Subscribe
</label>
<br/>
<button>Submit</button>`;

test('locate by role', async ({ page }) => {
  await page.setContent(html);

  await expect(page.getByRole('heading', { name: 'Sign up' })).toBeVisible();

  await page.getByRole('checkbox', { name: 'Subscribe' }).check();

  await page.getByRole('button', { name: /submit/i }).click();

  console.log('прапорець «Subscribe» позначено:', await page.getByRole('checkbox', { name: 'Subscribe' }).isChecked());
});

test('дві кнопки під /submit/i', async ({ page }) => {
  await page.setContent(html + '<button>Submit later</button>');
  try {
    await page.getByRole('button', { name: /submit/i }).click({ timeout: 1000 });
  } catch (error) {
    console.log((error as Error).message.split('\n').slice(0, 4).join('\n'));
  }
});
```

```text
$ npx playwright test --config src/lab/f3-d14/docs/playwright.config.ts by-role
Running 2 tests using 1 worker

прапорець «Subscribe» позначено: true
  ✓  1 src/lab/f3-d14/docs/by-role.e2e.ts:13:1 › locate by role (165ms)
locator.click: Error: strict mode violation: getByRole('button', { name: /submit/i }) resolved to 2 elements:
    1) <button>Submit</button> aka getByRole('button', { name: 'Submit', exact: true })
    2) <button>Submit later</button> aka getByRole('button', { name: 'Submit later' })

  ✓  2 src/lab/f3-d14/docs/by-role.e2e.ts:25:1 › дві кнопки під /submit/i (63ms)

  2 passed (782ms)
```

Перший тест пройшов: заголовок знайдено за роллю `heading`, прапорець за роллю `checkbox` і підписом «Subscribe», а
кнопку за регулярним виразом. Жоден елемент не має атрибута `role`: ролі тут неявні, їх дає сам тег, як пише сторінка.
Прапорець знайшовся за назвою «Subscribe», бо `<input>` лежить усередині `<label>` з цим текстом, і підпис дає йому
назву.

У другому тесті клацання впало з «strict mode violation»: локатор знайшов два елементи. Playwright не вибрав першого
навмання, а перелічив обидва й підказав для кожного точніший локатор. Для першої кнопки він дописав `exact: true`, бо
назва «Submit» без цього параметра збігалася б і з «Submit later»: рядок без `exact` порівнюється без урахування
регістру і як частина назви.

**Навіщо це вам.** Функція `logIn` у практиці шукає поля через `getByLabel`, а кнопку через `getByRole`, і рецепт не
пускає CSS-селекторів.

## Playwright: `Assertions`, `Auto-waiting` і `Timeouts`

**Де читати:** [playwright.dev/docs/test-assertions](https://playwright.dev/docs/test-assertions),
[playwright.dev/docs/actionability](https://playwright.dev/docs/actionability) і
[playwright.dev/docs/test-timeouts](https://playwright.dev/docs/test-timeouts).

**Що це за текст.** Які перевірки є, як вони чекають і скільки.

**Якщо часу мало,** прочитайте на `Assertions` розділи `Auto-retrying assertions` і `Non-retrying assertions`, на
`Auto-waiting` вступ, на `Timeouts` першу таблицю.

`Auto-retrying assertions` починається з двох речень, які варто запам'ятати: ці перевірки повторюються, доки не
пройдуть або не мине час перевірки, і вони асинхронні, тож перед ними обов'язково `await`. Далі таблиця з трьох
десятків перевірок, від `toBeVisible` до `toHaveURL`. Лекція вибрала з неї найпотрібніші. `Non-retrying assertions`
попереджає, що сторінки здебільшого показують інформацію асинхронно, тож перевірки, які не повторюються, роблять тест
нестабільним.

Сторінка `Auto-waiting` перелічує перевірки придатності: перед `click` Playwright переконується, що локатор знаходить
рівно один елемент, що елемент видно, що він нерухомий, що він отримує події, тобто не перекритий, і що він
увімкнений. Якщо умови не виконалися за відведений час, дія падає з `TimeoutError`.

Таблиця на сторінці `Timeouts` дає два головні числа: тест має 30 000 мс, перевірка 5 000 мс, і обидва змінюються в
налаштуваннях. Окремий час дії довідка `actionTimeout` задає за замовчуванням 0, тобто без обмеження: дія чекає, доки
не скінчиться час тесту. Саме тому в лекції тест зі зламаним маршрутом чекав поле 30 секунд.

Довідка `page.waitForTimeout` позначена як небажана: не чекайте часу в справжніх тестах, такі тести нестабільні за
своєю природою, метод лише для налагодження.

**Навіщо це вам.** Пастка дня — саме `waitForTimeout`, а прихована перевірка практики проганяє ваш тест на сервері,
який зберігає нотатку 2,5 секунди.

## Playwright: `Web server`

**Де читати:** [playwright.dev/docs/test-webserver](https://playwright.dev/docs/test-webserver).

**Що це за текст.** Як запустити сервер застосунку перед тестами.

**Якщо часу мало,** прочитайте `Configuring a web server` і таблицю полів.

Вступ каже, що `webServer` запускає локальний сервер перед тестами, і це зручно, коли пишете тести під час розробки.
Приклад запускає `npm run start` і чекає адресу `http://localhost:3000` з `reuseExistingServer: !process.env.CI`: на
своєму комп'ютері тест візьме вже запущений сервер, а на CI, де змінна `CI` стоїть, завжди запускає свій. Таблиця
полів пояснює кожне: `command`, `cwd` з текою файла налаштувань за замовчуванням, `env`, у який Playwright сам додає
`PLAYWRIGHT_TEST=1`, `reuseExistingServer`, `stdout` і `stderr`, `timeout` на запуск, за замовчуванням 60 000 мс, і
`url`, який має відповісти статусом 2xx, 3xx чи одним із 400, 401, 402, 403, щоб Playwright вважав сервер готовим.

Приклад на сторінці має `localhost`. Наш запуск показав, що для сервера `vite preview`, який слухає лише IPv4, з
`localhost` запуск тривав 24,1 с замість 5,7 с, тому в налаштуваннях лекції й практики стоїть `127.0.0.1`.

**Навіщо це вам.** Налаштування практики збирають застосунок і запускають `vite preview` в одній команді `webServer`,
а `reuseExistingServer: !process.env.CI` взято з цієї сторінки.

## Playwright: `Trace viewer`

**Де читати:** [playwright.dev/docs/trace-viewer-intro](https://playwright.dev/docs/trace-viewer-intro),
[playwright.dev/docs/trace-viewer](https://playwright.dev/docs/trace-viewer) і таблиця режимів на
[playwright.dev/docs/test-use-options](https://playwright.dev/docs/test-use-options).

**Що це за текст.** Як записати трасування і як його відкрити.

**Якщо часу мало,** прочитайте `Opening the trace`, `Opening Trace Viewer` і таблицю `Trace modes`.

Вступна сторінка пояснює, що трасування відкривають зі звіту HTML: значок трасування поруч із назвою тесту або вкладка
`Traces` у подробицях тесту. Повна сторінка `Trace viewer` додає два інші способи: командою `npx playwright
show-trace` з шляхом до `trace.zip` або в браузері на сайті `trace.playwright.dev`. Сторінка нагадує вказати повний
шлях до файла `trace.zip`. Таблиця `Trace modes` перелічує сім режимів запису, і друга таблиця під нею показує, які
трасування лишаться при `retries: 2` у трьох сценаріях: тест пройшов одразу, упав і пройшов на повторі, упав на всіх
спробах.

Наш запуск відкрив трасування зламаного тесту командою `show-trace` у Chrome без вікна. Ліва панель показала кожен
крок з часом, і крок `Fill "Кобзар"` тривав 29,6 с, а вкладки внизу дали помилку, консоль, мережу і код тесту. Довідка
команди `show-trace` пише, що з параметрами `--host` і `--port` переглядач слухає вказану адресу і відкривається у
вкладці браузера. У нашому середовищі без вікон вкладка не відкрилася, і ми зайшли на адресу `http://127.0.0.1:9400`
своїм Chrome.

**Навіщо це вам.** Третій крок практики — відкрити трасування тесту, що впав після зламаного маршруту, і знайти крок,
на якому він застряг.

## Запитання для перевірки

**1. Чому приклад зі сторінки `Writing tests` у нашому `spa` лежить у файлі `example.e2e.ts`, а не
`example.spec.ts`?**

<details><summary>Відповідь</summary>

Файли `*.spec.ts` шукає і Vitest і падає на них, бо функцію `test` з `@playwright/test` можна кликати лише в запускачі
Playwright. Найменші налаштування прикладу шукають файли `*.e2e.ts`.

</details>

**2. Що, за сторінкою `Locators`, локатори за роллю дають для доступності і чого не дають?**

<details><summary>Відповідь</summary>

Дають ранній сигнал, що сторінка відхиляється від правил ARIA, бо шукають так, як сприймає сторінку допоміжна
технологія. Не замінюють перевірок доступності.

</details>

**3. Які два речення на початку `Auto-retrying assertions` найважливіші?**

<details><summary>Відповідь</summary>

Перевірки повторюються, доки не пройдуть або не мине час перевірки; вони асинхронні, тож перед ними потрібен `await`.

</details>

**4. Скільки часу за замовчуванням мають тест, перевірка і дія?**

<details><summary>Відповідь</summary>

Тест 30 000 мс, перевірка 5 000 мс, дія без окремого обмеження: `actionTimeout` дорівнює 0, і дія чекає до кінця часу
тесту.

</details>

**5. Навіщо в прикладі `Web server` поле `reuseExistingServer: !process.env.CI`?**

<details><summary>Відповідь</summary>

На своєму комп'ютері тест бере вже запущений сервер, якщо він є, а на CI, де стоїть змінна `CI`, завжди запускає свій.

</details>

**6. Якими трьома способами можна відкрити трасування?**

<details><summary>Відповідь</summary>

Зі звіту HTML, командою `npx playwright show-trace шлях/до/trace.zip` або на сайті `trace.playwright.dev`.

</details>
