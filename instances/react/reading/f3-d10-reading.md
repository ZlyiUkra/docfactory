# Розбір читання. Фаза 3, день 10. React Hook Form і zod

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні три групи матеріалів. Три сторінки React Hook Form, `Get Started`, `useForm` і `setError`, кажуть,
як зібрати форму, підключити до неї схему і поставити помилку з сервера. Дві сторінки zod, `Basic usage` і `Defining
schemas`, пояснюють, як описати дані схемою, перевірити їх і вивести тип. Модуль web.dev `Learn Forms` про перевірку
пояснює, як повідомити людині правила і показати зрозумілу помилку.

Розділи йдуть у порядку трьох частин дня, і перед розділами кожної частини прочитайте її лекцію. У частині 1 читайте
zod `Basic usage`, бо на схемі стоїть увесь день, і вибрані розділи zod `Defining schemas`. У частині 2 — React Hook
Form `Get Started` і `useForm`. У частині 3 — `setError` і модуль web.dev. Сторінки zod займають 20 хвилин, React Hook
Form 25, web.dev 10.

Сервер `react-hook-form-docs` тримає документацію всіх версій React Hook Form, від 0.0.12 до 7.x і бета-версій 8.0, а
сервер `zod-docs` — усіх версій zod від 1.0 до 4.x. Сторінки відрізняються між версіями, і розбір бере ті, що
відповідають вашим React Hook Form 7.94.0 і zod 4.6.7. Сервер `webdev-docs` тримає одну версію текстів: такими вони
були, коли сервер збирали. Запускали ми приклади сторінки zod `Basic usage` і приклад `zodResolver` зі сторінки
`useForm`: їхній вивід стоїть у відповідних розділах. Те, що розбір каже про поведінку коду, перевірено на React
19.3.1 у Vitest 5.1.2 із середовищем jsdom; код, який дав кожен результат, стоїть у лекції або в цьому розборі.
Документація й код React Hook Form і zod поширюються за ліцензією MIT, тому приклади наведено дослівно.

## zod: `Basic usage`

**Де читати:** [zod.dev/basics](https://zod.dev/basics).

**Що це за текст.** Перша сторінка посібника zod: як визначити схему, перевірити нею дані, обробити помилки й вивести
тип.

**Якщо часу мало,** прочитайте `Defining a schema`, `Parsing data`, `Handling errors` і `Inferring types`.

Сторінка будує схему гравця `Player` з двома полями, рядком `username` і числом `xp`, і показує на ній усе інше.
Розділ `Parsing data` описує два способи перевірки. `.parse(data)` повертає перевірені дані, причому глибоку копію, а
якщо дані не проходять, кидає `ZodError`. `.safeParse(data)` нічого не кидає, а повертає об'єкт `{ success: true, data
}` або `{ success: false, error }`; тип результату — об'єднання, тож після перевірки `success` TypeScript знає, яке
поле доступне. Для схем з асинхронними правилами є `.safeParseAsync()`.

Сторінка закінчує розділ `Handling errors` методом `.validate()`: він повертає лише `true` або `false` і не будує
помилки, тож на неправильних даних працює швидше за `.safeParse().success`.

Ми запустили приклади сторінки. Схему `Player` і виклики взято зі сторінки, а `console.log` дописано, щоб побачити, що
повертає кожен виклик.

Файл `spa/src/lab/f3-d10/docs/player.ts`, запуск з теки `spa`: `node src/lab/f3-d10/docs/player.ts`:

```ts
// Приклади сторінки zod «Basic usage»: схема Player, parse, помилка parse, safeParse і validate. Схема й виклики
// взято зі сторінки, а console.log дописано, щоб побачити, що повертає кожен виклик. Запуск з теки spa:
//   node src/lab/f3-d10/docs/player.ts
import * as z from "zod";

const Player = z.object({
  username: z.string(),
  xp: z.number()
});

const input = { username: "billie", xp: 100 };
const parsed = Player.parse(input);
console.log("parse:", parsed, "| той самий об'єкт, що на вході:", parsed === input);

try {
  Player.parse({ username: 42, xp: "100" });
} catch(error){
  if(error instanceof z.ZodError){
    console.log("parse кинув ZodError, issues:", error.issues);
  }
}

const result = Player.safeParse({ username: 42, xp: "100" });
console.log("safeParse: success", result.success, "| result.error — ZodError:", result.error instanceof z.ZodError);

console.log("validate:", Player.validate({ username: "billie", xp: 100 }), Player.validate({ username: 42, xp: "100" }));
```

```text
$ node src/lab/f3-d10/docs/player.ts
parse: { username: 'billie', xp: 100 } | той самий об'єкт, що на вході: false
parse кинув ZodError, issues: [
  {
    expected: 'string',
    code: 'invalid_type',
    path: [ 'username' ],
    message: 'Invalid input: expected string, received number'
  },
  {
    expected: 'number',
    code: 'invalid_type',
    path: [ 'xp' ],
    message: 'Invalid input: expected number, received string'
  }
]
safeParse: success false | result.error — ZodError: true
validate: true false
```

- `parse` повернув ті самі поля, але не той самий об'єкт: перевірка `parsed === input` дала `false`. Це і є глибока
  копія, про яку пише сторінка.
- На неправильних даних `parse` кинув `ZodError`, і масив `issues` має дві проблеми, по одній на поле, з кодом
  `invalid_type`, шляхом `path` і текстом `message`, як у коментарі на сторінці.
- `safeParse` на тих самих даних нічого не кинув: `success` дорівнює `false`, а `result.error` — той самий клас
  `ZodError`.
- `validate` дав `true` і `false` без жодного об'єкта помилки.

Розділ `Handling errors` показує, що всередині `ZodError`: масив `issues`, де кожна проблема має код, шлях до поля і
текст. Розділ `Inferring types` показує `z.infer<typeof Player>` і додає, що в деяких схем тип на вході й на виході
різний, наприклад коли `.transform()` перетворює рядок на число; тоді є окремі `z.input<>` і `z.output<>`, а `z.infer`
дорівнює `z.output`.

**Навіщо це вам.** Схема сигналу в практиці дає і перевірку для форми, і тип `PriceAlert` через `z.infer`, а приклади
перевіряють її методом `safeParse`.

## zod: `Defining schemas`

**Де читати:** [zod.dev/api](https://zod.dev/api).

**Що це за текст.** Довідник усіх видів схем zod. Він довгий, і читати його цілком сьогодні не треба.

**Якщо часу мало,** прочитайте `Primitives`, `Strings`, `String formats`, `Numbers`, `Objects`, `Optionals` і `Enums`.

`Primitives` перелічує прості схеми: `z.string()`, `z.number()`, `z.boolean()` та інші. `Strings` — правила для
рядків: `.min()`, `.max()`, `.regex()`, `.trim()`. `String formats` — окремі функції для поширених форматів:
`z.email()`, `z.url()`, `z.iso.date()` для дати у вигляді «2026-12-31» та інші. `Numbers` — правила для чисел:
`.int()`, `.positive()`, `.min()`, `.max()`; сторінка окремо каже, що `z.number()` не приймає `NaN` і `Infinity`.
`Objects` пояснює, що всі поля об'єкта обов'язкові, поки їх не зробити `.optional()`, і що зайві ключі zod за
замовчуванням мовчки прибирає з результату. `Enums` описує `z.enum([...])` — значення з короткого переліку, як напрям
«вище» чи «нижче».

Сторінка `Customizing errors` поруч пояснює параметр `error`, яким лекція задавала тексти помилок, а сторінка про
зміни в zod 4 каже, що старий параметр `message` ще працює, але застарів, і що `z.string().email()` теж застарів на
користь `z.email()`.

**Навіщо це вам.** Десять полів сигналу ціни в практиці беруть звідси майже все: рядки з `trim` і `min`, число з
`positive`, ціле з `int`, `z.enum` для напряму й каналу, `z.boolean()` для прапорця, `z.email()` і `z.iso.date()`.

## React Hook Form: `Get Started`

**Де читати:** [react-hook-form.com/get-started](https://react-hook-form.com/get-started).

**Що це за текст.** Вступна сторінка бібліотеки: встановлення, реєстрація полів, правила перевірки, інтеграція з
бібліотеками компонентів і схемами.

**Якщо часу мало,** прочитайте `Register fields`, `Apply validation` і `Schema Validation`.

Розділ `Schema Validation` каже, що React Hook Form підтримує перевірку схемами Yup, Zod, Superstruct і Joi: схему
передають у `useForm` як необов'язкове налаштування, і бібліотека перевіряє нею дані поля й повертає або помилки, або
правильний результат. Приклад на сторінці зроблено на Yup: пакет `@hookform/resolvers`, функція `yupResolver(schema)`
у параметрі `resolver`, поля через `register`, помилки з `formState.errors`. Для zod усе те саме, лише функція зветься
`zodResolver` і береться з `@hookform/resolvers/zod`, як показує сторінка `useForm` нижче.

**Навіщо це вам.** Форма сигналу підключає схему саме так, як цей розділ.

## React Hook Form: `useForm`

**Де читати:** [react-hook-form.com/docs/useform](https://react-hook-form.com/docs/useform).

**Що це за текст.** Довідник головного хука бібліотеки: усі його налаштування і що він повертає.

**Якщо часу мало,** прочитайте `mode`, `reValidateMode` і `resolver` з прикладами.

Розділ `mode` описує, коли бібліотека перевіряє поля до відправлення. П'ять значень: `onSubmit`, за замовчуванням,
`onBlur`, `onChange`, `onTouched` і `all`. Для `onChange` довідник попереджає, що перевірка на кожну зміну дає багато
рендерів і може помітно сповільнити сторінку. `reValidateMode` каже, коли поле перевіряється знову після відправлення;
за замовчуванням `onChange`.

Розділ `resolver` показує два приклади: з Yup і з Zod. Ми запустили приклад із Zod. Сторінка не експортує компонент,
тому в кінець файла дописано один рядок `export default App`, щоб тест міг його імпортувати; решта дослівна.

Файл `spa/src/lab/f3-d10/docs/zod-resolver/App.tsx`:

```tsx
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import * as z from "zod"

const schema = z.object({
  name: z.string(),
  age: z.number(),
})

type Schema = z.infer<typeof schema>

const App = () => {
  const { register, handleSubmit } = useForm({
    resolver: zodResolver(schema),
  })

  return (
    <form
      onSubmit={handleSubmit((data) => {
        // handle inputs
        console.log(data)
      })}
    >
      <input {...register("name")} />
      <input {...register("age", { valueAsNumber: true })} type="number" />
      <input type="submit" />
    </form>
  )
}

export default App
```

Файл `spa/src/lab/f3-d10/docs/zod-resolver/zod-resolver.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d10/docs/zod-resolver/zod-resolver.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Приклад зі сторінки useForm, розділ resolver. App.tsx дослівний, лише в кінці дописано export default App, щоб тест міг
// його імпортувати. Тест вводить ім'я й вік і надсилає форму, а потім надсилає її з порожнім віком; console.log з
// прикладу друкує те, що отримав обробник.
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test } from 'vitest'
import App from './App'

test('zodResolver з прикладу', async () => {
  const user = userEvent.setup()
  render(<App />)
  await user.type(screen.getByRole('textbox'), 'Олена')
  await user.type(screen.getByRole('spinbutton'), '31')
  await user.click(screen.getByRole('button'))
  console.log('--- після першого відправлення')
  await user.clear(screen.getByRole('spinbutton'))
  await user.click(screen.getByRole('button'))
  console.log('--- після другого відправлення, з порожнім віком')
})
```

```text
$ npx vitest run src/lab/f3-d10/docs/zod-resolver/zod-resolver.test.tsx --reporter=verbose --disable-console-intercept
{ name: 'Олена', age: 31 }
--- після першого відправлення
--- після другого відправлення, з порожнім віком
 ✓ src/lab/f3-d10/docs/zod-resolver/zod-resolver.test.tsx > zodResolver з прикладу
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

- Обробник отримав `{ name: 'Олена', age: 31 }`: вік — число, бо поле зареєстровано з `valueAsNumber: true`, як і в
  лекції.
- Друге відправлення з порожнім віком нічого не надрукувало: порожнє числове поле дало `NaN`, схема `z.number()` його
  відхилила, і `handleSubmit` обробника не викликав.
- Приклад оголошує тип `Schema`, але ніде ним не користується. У вашому `spa` лінтер на це каже `'Schema' is defined
  but never used`, а TypeScript — `error TS6196: 'Schema' is declared but never used`. У своєму коді або передавайте
  тип далі, наприклад у функцію, яка отримує дані форми, або не оголошуйте його.

**Навіщо це вам.** Форма сигналу підключає схему так само, а поле ціни реєструє з `valueAsNumber: true`.

## React Hook Form: `setError`

**Де читати:** [react-hook-form.com/docs/useform/seterror](https://react-hook-form.com/docs/useform/seterror).

**Що це за текст.** Довідник функції, що вручну ставить помилку на поле.

**Якщо часу мало,** прочитайте `Props` і `Rules`.

Розділ `Props` описує три аргументи: назву поля, об'єкт помилки з типом `type` і текстом `message` і налаштування `{
shouldFocus }`, яке переводить фокус у поле. Розділ `Rules` каже, коли помилка зникає. Помилка, поставлена вручну, не
тримається, якщо поле проходить свої правила: після наступної перевірки вона зникає. А помилка на назві `root`, тобто
помилка всієї форми, не зникає, поки людина набирає, але наступне відправлення форми її прибирає. Розділ згадує ще
помилку на назві, якої немає серед полів: вона тримається, поки її не приберуть функцією `clearErrors`, але лише тоді,
коли правила записано в самому `register`, а не у схемі. Приклади нижче показують помилку одного поля, кількох полів і
помилку всієї форми з назвою `root.serverError`, коли сервер не каже, яке поле не так.

**Навіщо це вам.** Сервер практики відповідає «ця назва вже зайнята» для поля назви, і форма ставить помилку саме туди
з `shouldFocus: true`. Лекція показала, що після нової літери в полі така помилка зникає, як і обіцяє розділ `Rules`.

## web.dev: `Learn Forms`, модуль про перевірку

**Де читати:** [web.dev/learn/forms/validation](https://web.dev/learn/forms/validation).

**Що це за текст.** Модуль курсу web.dev про форми: як браузер перевіряє поля сам і як допомогти людині ввести
правильні дані.

**Якщо часу мало,** прочитайте `Why should you validate your forms?`, `Communicate your validation rules` і `Style
invalid form controls`.

Модуль починається з нагадування, що перевірка на сторінці не замінює перевірки на сервері. Далі він пояснює, чому
правила треба повідомляти заздалегідь: людина, яка дізнається про правило лише після відправлення, змушена вгадувати.
Розділ `Communicate your validation rules` радить зв'язати поле з поясненням атрибутом `aria-describedby`, значення
якого — `id` елемента з поясненням: тоді програма читання з екрана прочитає правило разом із полем. Розділ `Style
invalid form controls` показує псевдокласи CSS `:invalid` і `:valid` і застерігає: не позначайте помилку лише
кольором, бо людина, яка погано розрізняє червоний і зелений, різниці не побачить. Поруч розділ про JavaScript
показує, як задати свій текст помилки браузера методом `setCustomValidity()`.

**Навіщо це вам.** Поле форми сигналу в практиці пов'язане зі своєю помилкою атрибутом `aria-describedby`. Ще воно
отримує атрибут `aria-invalid`, який каже програмі читання з екрана, що введене значення не пройшло перевірку. Сама
помилка — це текст, а не лише колір рамки.

## Запитання для перевірки

**1. Чим `parse` відрізняється від `safeParse`?**

<details><summary>Відповідь</summary>

`parse` повертає дані або кидає `ZodError`. `safeParse` нічого не кидає і повертає `{ success: true, data }` або `{
success: false, error }`.

</details>

**2. Що zod робить із ключем, якого немає в схемі об'єкта?**

<details><summary>Відповідь</summary>

За замовчуванням мовчки прибирає його з результату, як пише розділ `Objects` сторінки `Defining schemas`.

</details>

**3. Як записати пошту і дату за правилами zod 4?**

<details><summary>Відповідь</summary>

`z.email()` і `z.iso.date()`. Запис `z.string().email()` ще працює, але застарів.

</details>

**4. Чому в прикладі зі сторінки `useForm` друге відправлення нічого не надрукувало?**

<details><summary>Відповідь</summary>

Порожнє числове поле з `valueAsNumber: true` дало `NaN`, `z.number()` його не прийняв, і `handleSubmit` не викликав
обробника.

</details>

**5. Який режим перевірки React Hook Form за замовчуванням і що буде з полем після першого відправлення?**

<details><summary>Відповідь</summary>

`onSubmit`. Після першого відправлення поле перевіряється знову на кожну зміну, бо `reValidateMode` за замовчуванням
`onChange`.

</details>

**6. Сервер відхилив запит, але не сказав, яке поле не так. Куди поставити помилку?**

<details><summary>Відповідь</summary>

На всю форму, назвою `root.serverError`, як у прикладі сторінки `setError`, і показати її над кнопкою чи формою.

</details>

**7. Навіщо полю атрибут `aria-describedby`?**

<details><summary>Відповідь</summary>

Він зв'язує поле з елементом, що пояснює правило чи помилку, і програма читання з екрана прочитає пояснення разом із
полем.

</details>
