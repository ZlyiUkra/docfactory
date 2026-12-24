# Лекція. Фаза 3, день 10. React Hook Form і zod

Учора форма входу мала два поля, і перевірку ви написали рукою: регулярний вираз для логіна, довжина пароля, текст
помилки. Справжні форми частіше мають десять полів і більше: реєстрація, профіль, налаштування, замовлення. Писати для
кожного поля перевірку рукою довго, а ще довше тримати її однаковою у формі і на сервері: правило «індекс — п'ять
цифр» легко змінити в одному місці й забути в іншому. Сьогодні ви опишете правила один раз, у схемі бібліотеки zod,
отримаєте з тієї ж схеми тип TypeScript і підключите її до форми на бібліотеці React Hook Form, яка не рендерить усю
форму на кожну літеру. Наостанок покажете біля поля помилку, яку знає лише сервер. Читання займе близько 40 хвилин.

Числа й вивід у лекції отримано на React 19.3.1, React Hook Form 7.93.0, `@hookform/resolvers` 7.0.13, zod 4.6.7, Node
24.22.0 і Vitest 5.1.0 із середовищем jsdom 31.0.0, тобто з імітацією документа браузера всередині Node. Скрипти без
React запускає просто `node`: Node 24 сам прибирає з файлів `.ts` записи типів і виконує решту як JavaScript.

Практика дня — форма сигналу ціни для списку монет: десять полів, серед них назва сигналу, яку сервер може відхилити
як зайняту. Щоб не показувати розв'язку, лекція бере домашню бібліотеку з попередніх днів: форму реєстрації нового
читача.

**Після лекції ви зможете пояснити:**

- що таке схема zod і що повертають `safeParse` і `z.prettifyError`;
- як `z.infer` виводить тип зі схеми і чому зміна правила змінює і тип, і перевірку;
- навіщо React Hook Form тримає поля некерованими і скільки рендерів дає набір у полі;
- що повертає `register` і що робить `handleSubmit`;
- як резолвер `zodResolver` підключає схему до форми;
- чим різняться режими перевірки `onSubmit` і `onChange`;
- як показати біля поля помилку з сервера функцією `setError`;
- чому схема для клієнта й для сервера має бути одна.

## Частина 1 з 3. Схема zod: перевірка й тип без React

Ця частина описує правила форми схемою zod і перевіряє дані цією схемою без React: методом `safeParse` і типом,
виведеним через `z.infer`. Із попереднього дня знадобиться функція `validateLogin`: вона перевіряла поля кодом, а схема
описує такі самі правила як дані.

## Що таке схема

**Схема** — це опис того, якими мають бути дані: які поля є, якого вони типу і які правила для кожного. Бібліотека zod
будує схему з функцій: `z.string()` описує рядок, `z.number()` — число, `z.object({...})` — об'єкт із полями. До
кожної схеми можна дописати правила: `.min(2)` для рядка вимагає щонайменше двох символів, `.int()` для числа вимагає
цілого.

Порівняйте зі вчорашньою функцією `validateLogin`. Вона теж описувала правила, але кодом: «візьми поле, перевір
регулярним виразом, поверни текст». Схема описує те саме як дані, і з цього опису бібліотека вміє і перевірити об'єкт,
і пояснити, що з ним не так, і, як покаже наступний розділ, вивести тип.

## Файли дослідів

Кожен приклад коду в цій лекції є цілим файлом. Над кожним блоком коду написано, куди його покласти і як запустити.
Усі файли лежать у теці `spa/src/lab/f3-d10/`, тобто в теці дослідів сьогоднішнього дня у вашому проєкті `spa`.
Команди запускайте з теки `spa`. Сьогодні потрібні три нові пакети, і практика дня їх ставить:

Команди для термінала, з теки `spa`:

```bash
npm install react-hook-form @hookform/resolvers zod
```

У вашому `spa` пакет `zod` уже лежить у `node_modules`, бо ним користується `eslint-plugin-react-hooks`. Але
залежність чужого пакета може змінитися з його оновленням, тому свій код спирається лише на пакети, записані в
`package.json`.

## Схема реєстрації читача

Форма реєстрації має десять полів. Схема описує кожне.

Файл `spa/src/lab/f3-d10/reader-schema.ts`:

```ts
// Схема реєстрації читача бібліотеки: десять полів і правило для кожного. Схема лежить в окремому модулі, тож її
// можуть імпортувати і форма в браузері, і сервер. Тип Reader TypeScript виводить зі схеми, окремо його не пишуть.
import * as z from 'zod'

export const readerSchema = z.object({
  lastName: z.string().trim().min(2, { error: 'Прізвище: щонайменше 2 літери' }),
  firstName: z.string().trim().min(2, { error: "Ім'я: щонайменше 2 літери" }),
  email: z.email({ error: 'Пошта має вигляд name@example.com' }),
  phone: z.string().regex(/^\+380\d{9}$/, { error: 'Телефон: +380 і дев’ять цифр' }),
  birthYear: z
    .number({ error: 'Рік народження: число' })
    .int({ error: 'Рік народження: ціле число' })
    .min(1920, { error: 'Рік народження: не раніше 1920' })
    .max(2020, { error: 'Рік народження: не пізніше 2020' }),
  card: z.string().regex(/^A\d{4}$/, { error: 'Номер квитка: літера A і чотири цифри' }),
  city: z.string().trim().min(2, { error: 'Місто: щонайменше 2 літери' }),
  street: z.string().trim().min(3, { error: 'Вулиця й будинок: щонайменше 3 символи' }),
  postcode: z.string().regex(/^\d{5}$/, { error: 'Індекс: п’ять цифр' }),
  rulesAccepted: z.literal(true, { error: 'Потрібна згода з правилами бібліотеки' }),
})

export type Reader = z.infer<typeof readerSchema>
```

- `import * as z from 'zod'` бере все, що експортує zod, під одним ім'ям `z`. Так імпортують zod у його документації.
- `z.string().trim().min(2, ...)` спершу прибирає пробіли на початку й у кінці рядка, а потім вимагає щонайменше двох
  символів.
- Другий аргумент правила, `{ error: '...' }`, задає текст помилки. Сторінка документації zod про налаштування помилок
  каже, що майже кожна функція zod приймає такий текст, а в zod 4 параметр зветься `error`; старий `message` ще
  працює, але застарів.
- `z.email()` перевіряє адресу пошти. У zod 4 перевірки рядкових форматів, як пошта чи адреса сайту, стали окремими
  функціями `z.email()`, `z.url()` і так далі, а старий запис `z.string().email()` застарів.
- `.regex(...)` перевіряє рядок регулярним виразом, як учорашній `LOGIN_PATTERN`.
- `z.literal(true)` приймає лише одне значення, `true`: прапорець згоди має бути позначеним.
- Останній рядок виводить тип `Reader` зі схеми. Що це дає, пояснює наступний розділ.

## `safeParse`: перевірка без React

Схема перевіряє будь-який об'єкт методом `safeParse`. Сторінка zod `Basic usage`, розділ про `safeParse`, описує
результат: об'єкт `{ success: true, data }` з перевіреними даними або `{ success: false, error }` з помилкою
`ZodError`. Метод нічого не кидає, тож `try` і `catch` не потрібні.

Файл `spa/src/lab/f3-d10/parse.ts`, запуск з теки `spa`: `node src/lab/f3-d10/parse.ts`:

```ts
// Перевірка даних схемою без React: правильний читач і читач із трьома помилками. Запуск з теки spa:
//   node src/lab/f3-d10/parse.ts
import * as z from 'zod'
import { readerSchema } from './reader-schema.ts'

const good = {
  lastName: ' Шевченко ',
  firstName: 'Олена',
  email: 'olena@example.com',
  phone: '+380501234567',
  birthYear: 1994,
  card: 'A1234',
  city: 'Київ',
  street: 'Хрещатик, 1',
  postcode: '01001',
  rulesAccepted: true,
}
const ok = readerSchema.safeParse(good)
console.log('success:', ok.success, '| прізвище після trim:', JSON.stringify(ok.data?.lastName))

const bad = { ...good, email: 'olena', birthYear: 1890, rulesAccepted: false }
const failed = readerSchema.safeParse(bad)
console.log('success:', failed.success)
console.log(failed.error?.issues.map((issue) => `${issue.path.join('.')}: ${issue.code}`).join('\n'))
console.log(z.prettifyError(failed.error!))
```

```text
$ node src/lab/f3-d10/parse.ts
success: true | прізвище після trim: "Шевченко"
success: false
email: invalid_format
birthYear: too_small
rulesAccepted: invalid_value
✖ Пошта має вигляд name@example.com
  → at email
✖ Рік народження: не раніше 1920
  → at birthYear
✖ Потрібна згода з правилами бібліотеки
  → at rulesAccepted
```

- Перший читач правильний. Зверніть увагу на прізвище: на вході « Шевченко » з пробілами, а в `data` — «Шевченко».
  `safeParse` повертає не той самий об'єкт, а перевірені дані, і `trim` у схемі вже їх змінив.
- У другого три помилки. `error.issues` — масив **проблем**, по одній на кожне порушене правило. Кожна має шлях `path`
  до поля і код `code`: `invalid_format` для пошти, `too_small` для року, `invalid_value` для згоди.
- `z.prettifyError` перетворює помилку на текст для людини: повідомлення і поле під ним. Сторінка zod про форматування
  помилок описує саме цей вигляд.

## `z.infer`: тип зі схеми

Без zod форма з десятьма полями мала б і правила перевірки, і окремо тип TypeScript з тими самими полями. Два описи
одних даних рано чи пізно розходяться: хтось додає поле в тип і забуває про перевірку. Сторінка zod `Basic usage`,
розділ `Inferring types`, показує вихід: `z.infer<typeof schema>` виводить тип зі схеми. `typeof readerSchema` бере
тип самого об'єкта схеми, а `z.infer` перетворює його на тип даних, які схема пропускає. У `Reader` вийшло: дев'ять
рядків і число для року, а `rulesAccepted` має тип `true`.

Дослід міняє одне правило: друга версія схеми вимагає індекс числом. Метод `extend` будує нову схему зі старої,
замінюючи названі поля.

Файл `spa/src/lab/f3-d10/infer-types.ts`, запуск з теки `spa`: `node src/lab/f3-d10/infer-types.ts`:

```ts
// Одна зміна правила змінює і тип, і перевірку. Друга версія схеми вимагає індекс числом. Значення з індексом-рядком
// TypeScript не пропускає ще до запуску, а safeParse не пропускає під час запуску. Помилка типу тут навмисна.
// Запуск з теки spa: node src/lab/f3-d10/infer-types.ts, перевірка типів: npx tsc --noEmit -p tsconfig.app.json
import * as z from 'zod'
import { readerSchema } from './reader-schema.ts'

const readerSchemaV2 = readerSchema.extend({ postcode: z.number().int().min(10000).max(99999) })
type ReaderV2 = z.infer<typeof readerSchemaV2>

const reader: ReaderV2 = {
  lastName: 'Шевченко',
  firstName: 'Олена',
  email: 'olena@example.com',
  phone: '+380501234567',
  birthYear: 1994,
  card: 'A1234',
  city: 'Київ',
  street: 'Хрещатик, 1',
  postcode: '01001',
  rulesAccepted: true,
}

const result = readerSchemaV2.safeParse(reader)
console.log('success:', result.success, '|', result.error?.issues.map((issue) => `${issue.path.join('.')}: ${issue.message}`).join('; '))
```

```text
$ node src/lab/f3-d10/infer-types.ts
success: false | postcode: Invalid input: expected number, received string
```

Ось що на цей файл каже перевірка типів:

```text
$ npx tsc --noEmit -p tsconfig.app.json
src/lab/f3-d10/infer-types.ts(19,3): error TS2322: Type 'string' is not assignable to type 'number'.
```

Одна зміна в схемі змінила дві речі одразу. TypeScript ще до запуску не пропускає індекс-рядок у змінну типу
`ReaderV2`: рядок 19 файла — це рядок `postcode: '01001'`. А `safeParse` під час запуску відхиляє той самий об'єкт.
Тест типів і тест даних тут не можуть розійтися, бо обидва беруться з однієї схеми. Файл навмисно містить помилку
типу: `node` його запускає, бо лише прибирає типи, а не перевіряє їх.

## Частина 2 з 3. Форма на React Hook Form

Ця частина підключає схему до форми на бібліотеці React Hook Form і рахує, скільки рендерів дає набір у полі. Із першої
частини знадобляться схема `readerSchema` і тип `Reader`, а з попереднього дня — некеровані поля, які тримають значення
самі, у документі браузера.

## Навіщо окрема бібліотека для форм

Учорашня форма входу обійшлася засобами React: некеровані поля, `<form action>`, `useActionState`. Але вона перевіряла
поля лише під час відправлення і мала два поля. Форма на десять полів зазвичай хоче більшого: показати помилку біля
поля, щойно людина виправляє значення, знати, які поля вже змінено, заблокувати кнопку, поки триває запит. Якщо робити
це керованими полями, кожна літера в будь-якому полі рендерить усю форму.

Бібліотека **React Hook Form** робить усе це на некерованих полях. Вона сама слухає події полів і читає їхні значення
з документа, а компонент форми рендерить лише тоді, коли змінилося те, що він показує, наприклад з'явилася чи зникла
помилка.

## Поля для обох форм

Дві форми досліду, на React Hook Form і на керованих полях, малюють поля за одним переліком.

Файл `spa/src/lab/f3-d10/fields.ts`:

```ts
// Поля форми реєстрації: назва в схемі, підпис для людини й тип поля введення. Обидві форми дослідів малюють поля за
// цим переліком.
import type { Reader } from './reader-schema'

export const FIELDS: { name: Exclude<keyof Reader, 'rulesAccepted'>; label: string; type: string }[] = [
  { name: 'lastName', label: 'Прізвище', type: 'text' },
  { name: 'firstName', label: "Ім'я", type: 'text' },
  { name: 'email', label: 'Пошта', type: 'email' },
  { name: 'phone', label: 'Телефон', type: 'tel' },
  { name: 'birthYear', label: 'Рік народження', type: 'number' },
  { name: 'card', label: 'Номер квитка', type: 'text' },
  { name: 'city', label: 'Місто', type: 'text' },
  { name: 'street', label: 'Вулиця й будинок', type: 'text' },
  { name: 'postcode', label: 'Індекс', type: 'text' },
]
```

Тип `Exclude<keyof Reader, 'rulesAccepted'>` означає «будь-яка назва поля з `Reader`, крім `rulesAccepted`». `keyof
Reader` дає назви всіх полів, а `Exclude` прибирає з них прапорець згоди, бо його форма малює окремо. Так перелік не
може містити поля, якого немає в схемі.

## Форма з `useForm` і `zodResolver`

Файл `spa/src/lab/f3-d10/ReaderForm.tsx`:

```tsx
// Форма реєстрації читача на React Hook Form. Поля некеровані: register повертає name, ref, onChange і onBlur, і
// бібліотека читає значення з документа. Схему підключає резолвер zodResolver, тож правила живуть лише в схемі.
// onRender — необов'язкова функція, яку компонент форми викликає на кожен свій рендер; нею досліди рахують рендери.
import { zodResolver } from '@hookform/resolvers/zod'
import { useForm, type UseFormSetError } from 'react-hook-form'
import { FIELDS } from './fields'
import { readerSchema, type Reader } from './reader-schema'

type Props = {
  onSave: (reader: Reader, setError: UseFormSetError<Reader>) => void | Promise<void>
  onRender?: () => void
  mode?: 'onSubmit' | 'onChange'
}

export function ReaderForm({ onSave, onRender, mode = 'onSubmit' }: Props) {
  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm({ resolver: zodResolver(readerSchema), mode })
  onRender?.()
  return (
    <form onSubmit={handleSubmit((reader) => onSave(reader, setError))} noValidate>
      {FIELDS.map((field) => (
        <p key={field.name}>
          <label>
            {field.label}{' '}
            <input type={field.type} {...register(field.name, field.type === 'number' ? { valueAsNumber: true } : {})} />
          </label>
          {errors[field.name] && <span role="alert"> {errors[field.name]?.message}</span>}
        </p>
      ))}
      <p>
        <label>
          <input type="checkbox" {...register('rulesAccepted')} /> Погоджуюся з правилами бібліотеки
        </label>
        {errors.rulesAccepted && <span role="alert"> {errors.rulesAccepted.message}</span>}
      </p>
      <button type="submit" disabled={isSubmitting}>
        Зареєструвати
      </button>
    </form>
  )
}
```

- `useForm(...)` — головний хук бібліотеки. Він повертає функції й стан форми. Тут з нього беруть `register`,
  `handleSubmit`, `setError` і `formState`.
- `resolver: zodResolver(readerSchema)` підключає схему. **Резолвер** — функція, яка отримує значення всіх полів і
  повертає або перевірені дані, або помилки по полях. Сторінка React Hook Form `Get Started`, розділ `Schema
  Validation`, пояснює, що бібліотека підтримує перевірку схемами Yup, Zod, Superstruct і Joi через пакет
  `@hookform/resolvers`, а довідник `useForm`, розділ `resolver`, показує приклад саме з `zodResolver`.
- `register(field.name)` реєструє поле і повертає чотири речі: `name`, `ref`, `onChange` і `onBlur`. Розгортання
  `{...register(...)}` кладе їх у `<input>` як пропси. Через `ref` бібліотека дістає сам елемент документа і читає з
  нього значення.
- `{ valueAsNumber: true }` для поля року просить бібліотеку перетворити текст поля на число перед перевіркою.
  Довідник `register` каже, що це робиться до перевірки, а якщо перетворити не вдалося, виходить `NaN`. Без цього
  параметра поле року дало б рядок «1994», і схема `z.number()` його відхилила б.
- `handleSubmit(функція)` повертає обробник `onSubmit`. Довідник `handleSubmit` каже, що передана функція отримує дані
  форми, лише якщо перевірка пройшла. Інакше бібліотека кладе помилки у `formState.errors`, і функція не викликається.
- `errors[field.name]?.message` — текст помилки поля, той самий, що задано параметром `error` у схемі. Помилку
  показує елемент з `role="alert"`: так позначають важливе повідомлення, яке програма читання з екрана прочитає одразу,
  а тести знаходять помилки за цією роллю.
- `noValidate` на формі вимикає вбудовану перевірку браузера: у полі типу `email` браузер інакше показав би свою
  підказку раніше, ніж схема свою.
- `isSubmitting` за довідником `formState` дорівнює `true`, поки форма надсилається, тож кнопка не дасть надіслати
  форму двічі, як учорашня кнопка з `useFormStatus`.

## Порожня форма і правильна

Файл `spa/src/lab/f3-d10/submit.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d10/submit.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Відправлення порожньої форми і правильно заповненої. Резолвер перевіряє всі поля схемою; функція onSave отримує дані
// лише тоді, коли перевірка пройшла, і вже в тому вигляді, який дала схема.
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test } from 'vitest'
import type { Reader } from './reader-schema'
import { ReaderForm } from './ReaderForm'

test('порожня форма, потім правильна', async () => {
  const user = userEvent.setup()
  const saved: Reader[] = []
  render(<ReaderForm onSave={(reader) => void saved.push(reader)} />)
  await user.click(screen.getByRole('button', { name: 'Зареєструвати' }))
  const alerts = await screen.findAllByRole('alert')
  console.log(`порожня форма: помилок ${alerts.length}, onSave викликано ${saved.length} разів`)
  console.log(alerts.map((alert) => alert.textContent?.trim()).join('\n'))
  const fill: [string, string][] = [
    ['Прізвище', ' Шевченко '], ["Ім'я", 'Олена'], ['Пошта', 'olena@example.com'], ['Телефон', '+380501234567'],
    ['Рік народження', '1994'], ['Номер квитка', 'A1234'], ['Місто', 'Київ'], ['Вулиця й будинок', 'Хрещатик, 1'],
    ['Індекс', '01001'],
  ]
  for (const [label, value] of fill) await user.type(screen.getByLabelText(label), value)
  await user.click(screen.getByLabelText('Погоджуюся з правилами бібліотеки'))
  await user.click(screen.getByRole('button', { name: 'Зареєструвати' }))
  console.log(`правильна форма: помилок ${screen.queryAllByRole('alert').length}, onSave отримала:`)
  console.log(JSON.stringify(saved[0]))
  expect(saved).toHaveLength(1)
})
```

- `userEvent.setup()` з бібліотеки `user-event` готує «людину», яка набирає текст (`user.type`) і клацає
  (`user.click`) з усіма подіями справжньої клавіатури й миші.
- `onSave={(reader) => void saved.push(reader)}` складає отримані дані в масив `saved`. Слово `void` каже, що функція
  нічого не повертає: `push` повертає нову довжину масиву, а формі вона не потрібна.
- `findAllByRole('alert')` чекає, поки з'являться елементи з цією роллю, і повертає всі. `queryAllByRole` шукає одразу
  і, якщо нічого немає, повертає порожній масив, тож ним зручно рахувати помилки, яких може й не бути.

```text
$ npx vitest run src/lab/f3-d10/submit.test.tsx --reporter=verbose --disable-console-intercept
порожня форма: помилок 10, onSave викликано 0 разів
Прізвище: щонайменше 2 літери
Ім'я: щонайменше 2 літери
Пошта має вигляд name@example.com
Телефон: +380 і дев’ять цифр
Рік народження: число
Номер квитка: літера A і чотири цифри
Місто: щонайменше 2 літери
Вулиця й будинок: щонайменше 3 символи
Індекс: п’ять цифр
Потрібна згода з правилами бібліотеки
правильна форма: помилок 0, onSave отримала:
{"lastName":"Шевченко","firstName":"Олена","email":"olena@example.com","phone":"+380501234567","birthYear":1994,"card":"A1234","city":"Київ","street":"Хрещатик, 1","postcode":"01001","rulesAccepted":true}
 ✓ src/lab/f3-d10/submit.test.tsx > порожня форма, потім правильна
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Порожня форма дала десять помилок, по одній на поле, і `onSave` не викликалася жодного разу. Для порожнього поля року
бібліотека отримала `NaN`, і схема відповіла своїм текстом «Рік народження: число». Після заповнення `onSave` отримала
об'єкт, уже перевірений і перетворений схемою: прізвище без пробілів, рік числом, згода — `true`. Цей об'єкт має тип
`Reader`, і TypeScript знає це без жодного ручного опису.

## Скільки рендерів дає набір

Тепер головне питання дня. Дослід набирає прізвище «Шевченко», вісім літер, у трьох формах: керованій, де всі десять
значень лежать в одному стані, і в двох формах React Hook Form з різними режимами перевірки.

Файл `spa/src/lab/f3-d10/ControlledReaderForm.tsx`:

```tsx
// Для порівняння: та сама форма з керованими полями. Значення всіх десяти полів лежать в одному об'єкті стану, тож кожна
// літера в будь-якому полі рендерить усю форму. Перевірки тут немає: дослід міряє лише рендери.
import { useState } from 'react'
import { FIELDS } from './fields'

export function ControlledReaderForm({ onRender }: { onRender?: () => void }) {
  const [values, setValues] = useState<Record<string, string>>({})
  onRender?.()
  return (
    <form>
      {FIELDS.map((field) => (
        <p key={field.name}>
          <label>
            {field.label}{' '}
            <input
              type={field.type}
              value={values[field.name] ?? ''}
              onChange={(event) => setValues({ ...values, [field.name]: event.target.value })}
            />
          </label>
        </p>
      ))}
    </form>
  )
}
```

Файл `spa/src/lab/f3-d10/renders.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d10/renders.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Скільки разів рендериться компонент форми, поки людина набирає прізвище з восьми літер: керована форма, форма React Hook
// Form з перевіркою під час відправлення (mode: 'onSubmit', це значення за замовчуванням) і з перевіркою під час набору
// (mode: 'onChange').
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test } from 'vitest'
import { ControlledReaderForm } from './ControlledReaderForm'
import { ReaderForm } from './ReaderForm'

for (const [label, show] of [
  ['керована форма', (onRender: () => void) => <ControlledReaderForm onRender={onRender} />],
  ["React Hook Form, mode 'onSubmit'", (onRender: () => void) => <ReaderForm onSave={() => {}} onRender={onRender} />],
  ["React Hook Form, mode 'onChange'", (onRender: () => void) => <ReaderForm onSave={() => {}} onRender={onRender} mode="onChange" />],
] as const) {
  test(label, async () => {
    const user = userEvent.setup()
    let renders = 0
    render(show(() => renders++))
    renders = 0
    await user.type(screen.getByLabelText('Прізвище'), 'Шевченко')
    console.log(`${label}: рендерів форми за 8 літер ${renders}, помилок на екрані ${screen.queryAllByRole('alert').length}`)
    expect(renders).toBeGreaterThanOrEqual(0)
  })
}
```

Тест запускається тричі, по разу на кожну пару з масиву: назва і функція, яка малює форму й передає їй лічильник
рендерів. Запис `as const` каже TypeScript, що масив не зміниться, тож у кожній парі перший елемент лишається рядком,
а другий функцією. Перевірка `toBeGreaterThanOrEqual(0)` нічого не обмежує: число рендерів тест друкує, а не
порівнює.

```text
$ npx vitest run src/lab/f3-d10/renders.test.tsx --reporter=verbose --disable-console-intercept
керована форма: рендерів форми за 8 літер 8, помилок на екрані 0
 ✓ src/lab/f3-d10/renders.test.tsx > керована форма
React Hook Form, mode 'onSubmit': рендерів форми за 8 літер 0, помилок на екрані 0
React Hook Form, mode 'onChange': рендерів форми за 8 літер 2, помилок на екрані 0
 ✓ src/lab/f3-d10/renders.test.tsx > React Hook Form, mode 'onSubmit'
 ✓ src/lab/f3-d10/renders.test.tsx > React Hook Form, mode 'onChange'
 Test Files  1 passed (1)
      Tests  3 passed (3)
```

- Керована форма рендерилася вісім разів, по разу на літеру, і разом із нею кожне з десяти полів.
- Форма React Hook Form у режимі `onSubmit` не рендерилася жодного разу: значення лежить у документі, а бібліотека
  нічого не міняла в тому, що компонент показує.
- У режимі `onChange` форма рендерилася двічі. Перша літера «Ш» коротша за дві, і з'явилася помилка; друга літера
  зробила прізвище правильним, і помилка зникла. Решта шість літер нічого не змінили на екрані, тож і рендерів не
  було.

Режим задає параметр `mode` хука `useForm`. Довідник `useForm` перелічує п'ять значень. `onSubmit`, за замовчуванням:
перевірка під час відправлення, а після неї поле перевіряє себе знову на кожну зміну. `onBlur`: перевірка, коли поле
втрачає фокус. `onChange`: перевірка на кожну зміну, і довідник попереджає, що це дає багато рендерів і може помітно
сповільнити сторінку. `onTouched`: перша перевірка, коли поле вперше втратило фокус, а далі на кожну зміну. `all`:
перевірка і на втрату фокуса, і на кожну зміну.

Режим `onChange` дав лише два рендери, бо схема вирішує, чи є помилка, а бібліотека рендерить форму тільки тоді, коли
змінився її стан, який компонент читає. Довідник `formState` пояснює, як бібліотека знає, що компонент читає:
`formState` загорнуто в **проксі**, тобто об'єкт, що помічає, які його поля прочитали, і бібліотека рендерить
компонент лише через зміну прочитаних полів. Тому поля `formState` читають на початку компонента, а не всередині умов.

## Частина 3 з 3. Помилка з сервера й одна схема

Ця частина показує біля поля помилку, яку знає лише сервер, і пояснює, чому форма й сервер мають брати одну схему. Із
другої частини знадобиться форма `ReaderForm`, яка передає функцію `setError` у `onSave`.

## Помилка, яку знає лише сервер

Схема перевіряє формат: пошта має вигляд адреси, індекс — п'ять цифр. Але чи зареєстровано вже цю пошту, знає лише
сервер, бо лише в нього є перелік читачів. Така перевірка йде після відправлення: сервер відповідає «цю пошту вже
зареєстровано», і форма має показати це біля поля пошти, так само, як свої помилки.

Для цього є функція `setError`. Довідник `setError` каже, що вона дозволяє вручну поставити одну чи кілька помилок.
Вона отримує назву поля, об'єкт помилки з типом `type` і текстом `message` і необов'язкові налаштування: `{
shouldFocus: true }` просить перевести фокус у це поле.

Файл `spa/src/lab/f3-d10/set-error.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d10/set-error.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Помилка, яку знає лише сервер: пошту вже зареєстровано. Схема її не перевірить, тож після відповіді сервера форма
// ставить помилку біля поля функцією setError і переводить туди фокус. Потім людина дописує в поле одну літеру.
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { expect, test } from 'vitest'
import type { Reader } from './reader-schema'
import { ReaderForm } from './ReaderForm'

// Вигаданий сервер: адресу taken@example.com уже зареєстровано.
async function register(reader: Reader): Promise<{ ok: true } | { ok: false; field: 'email'; message: string }> {
  await new Promise((resolve) => setTimeout(resolve, 100))
  return reader.email === 'taken@example.com' ? { ok: false, field: 'email', message: 'Цю пошту вже зареєстровано' } : { ok: true }
}

test('помилка з сервера біля поля', async () => {
  const user = userEvent.setup()
  render(
    <ReaderForm
      onSave={async (reader, setError) => {
        const answer = await register(reader)
        if (!answer.ok) setError(answer.field, { type: 'server', message: answer.message }, { shouldFocus: true })
      }}
    />,
  )
  const fill: [string, string][] = [
    ['Прізвище', 'Шевченко'], ["Ім'я", 'Олена'], ['Пошта', 'taken@example.com'], ['Телефон', '+380501234567'],
    ['Рік народження', '1994'], ['Номер квитка', 'A1234'], ['Місто', 'Київ'], ['Вулиця й будинок', 'Хрещатик, 1'],
    ['Індекс', '01001'],
  ]
  for (const [label, value] of fill) await user.type(screen.getByLabelText(label), value)
  await user.click(screen.getByLabelText('Погоджуюся з правилами бібліотеки'))
  await user.click(screen.getByRole('button', { name: 'Зареєструвати' }))
  const alert = await screen.findByRole('alert')
  console.log(`після відповіді: «${alert.textContent?.trim()}», фокус у полі «${(document.activeElement as HTMLInputElement).name}»`)
  await user.type(screen.getByLabelText('Пошта'), 'm')
  console.log(`після ще однієї літери: помилок ${screen.queryAllByRole('alert').length}`)
  expect(alert).toBeTruthy()
})
```

- `register` тут — вигаданий сервер: адресу `taken@example.com` уже зареєстровано, і він відповідає, яке поле і з яким
  текстом відхилено. Справжній сервер повертатиме те саме з кодом стану, наприклад 409, тобто «конфлікт».
- `onSave` отримує перевірені дані і функцію `setError`, яку `ReaderForm` передає з `useForm`. Якщо сервер відхилив
  поле, `onSave` ставить помилку на нього.
- `type: 'server'` — довільна позначка, звідки помилка. Схема ставить свої типи, а цей допоможе відрізнити помилку
  сервера, якщо її треба показати інакше.
- `document.activeElement` — елемент документа, у якому зараз фокус. Тест читає його атрибут `name`, щоб побачити,
  куди перейшов фокус.

```text
$ npx vitest run src/lab/f3-d10/set-error.test.tsx --reporter=verbose --disable-console-intercept
після відповіді: «Цю пошту вже зареєстровано», фокус у полі «email»
після ще однієї літери: помилок 0
 ✓ src/lab/f3-d10/set-error.test.tsx > помилка з сервера біля поля
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Помилка з'явилася біля поля пошти тим самим елементом, що й помилки схеми, а фокус перейшов у поле, тож людина одразу
може виправити адресу. Після ще однієї літери помилка зникла. Розділ `Rules` довідника `setError` пояснює чому:
помилка, поставлена вручну, не тримається, якщо поле проходить свої правила. Після першого відправлення форма
перевіряє поле на кожну зміну, як режим `onSubmit` і обіцяв, схема вважає нову адресу правильною, і ручна помилка
зникає. Якщо адреса й далі зайнята, сервер скаже це знову під час наступного відправлення.

## Помилки, які людина розуміє

Стаття web.dev `Learn Forms`, модуль про перевірку, починає з того, що заповнювати форму, не знаючи правил, неприємно:
людина вводить ім'я користувача, надсилає форму і лише тоді дізнається, що ім'я має бути з восьми символів. Тому
правила повідомляють заздалегідь і пояснюють помилку так, щоб було ясно, що виправити.

Схема в цьому допомагає: текст помилки стоїть поруч із правилом, і він описує правило, а не просто каже «невірно».
«Індекс: п'ять цифр» підказує, що робити, а «Invalid input» — ні. Той самий модуль web.dev радить зв'язати поле з
елементом, що пояснює правило, атрибутом `aria-describedby`, щоб програма читання з екрана прочитала пояснення разом
із полем, і не позначати помилку лише кольором, бо людина, яка погано розрізняє кольори, її не побачить. Форма
практики так і робить.

## Одна схема для форми і для сервера

Сервер однаково мусить перевіряти дані сам: форму можна обійти, надіславши запит напряму. Стаття web.dev про перевірку
нагадує про це на самому початку: модуль про перевірку на сторінці, а дані треба перевіряти й на сервері, перш ніж
зберегти чи передати їх далі.

Якщо в сервера своя схема, а у форми своя, вони розійдуться. Хтось додасть у серверну схему правило «індекс не може
починатися з нуля», а форма й далі пропускатиме «01001». Людина заповнить форму без жодної помилки, а сервер
відповість загальною відмовою, яку форма не зможе показати біля поля. План називає це пасткою дня: дві схеми
розійдуться за тиждень.

Тому схему кладуть в окремий модуль без React, як `reader-schema.ts` у лекції: його може імпортувати і форма, і
сервер. Сторінка zod про пакет `zod/v4/core` пише, що zod реалізує **Standard Schema**, тобто спільний опис того, як
бібліотека схем перевіряє дані й віддає виведені типи, однаковий для різних бібліотек. План пише, що NestJS 12 приймає
схеми zod саме через Standard Schema, і в плані NestJS, фаза 2, день 1, та сама схема стане перевіркою даних на
сервері.

## Як перевірити самому

Усі досліди запускаються з теки `spa`.

Команди для термінала, з теки `spa`:

```bash
node src/lab/f3-d10/parse.ts
node src/lab/f3-d10/infer-types.ts
npx tsc --noEmit -p tsconfig.app.json
npx vitest run src/lab/f3-d10 --reporter=verbose --disable-console-intercept
```

Перші дві команди перевіряють схему без React. Третя покаже навмисну помилку типу з `infer-types.ts` і ще одну,
`'Schema' is declared but never used`, з прикладу документації `docs/zod-resolver/App.tsx`, про який пише розбір
читання; помилки з файлів інших днів теж видно. Остання запускає досліди з формами. Прапорець
`--disable-console-intercept` просить Vitest друкувати `console.log` тестів просто в термінал.

## Типові хибні уявлення

**«Тип форми треба описати окремо, поруч зі схемою».** Окремий тип розійдеться зі схемою. Тип виводять зі схеми через
`z.infer`, і зміна правила змінює його сама.

**«React Hook Form — це ще одна обгортка над `useState`».** Бібліотека тримає поля некерованими і читає значення з
документа; набір у полі не рендерить форму, поки не змінюється те, що вона показує.

**«Режим `onChange` найкращий, бо помилку видно одразу».** Довідник `useForm` попереджає, що він дає багато рендерів.
Типовий `onSubmit` теж перевіряє поле на кожну зміну, але лише після першого відправлення, коли людина вже бачила
помилки.

**«Поле `type="number"` дає число».** Поле віддає текст. Число дає `register` з `valueAsNumber: true`.

**«Помилку з сервера треба показати окремим повідомленням над формою».** Якщо сервер каже, яке поле відхилено,
`setError` ставить помилку біля цього поля і може перевести туди фокус.

**«Перевірки у формі досить, сервер може довіряти даним».** Форму можна обійти. Сервер перевіряє дані тією самою
схемою.

## Як це проявиться далі

Наступний день, «Глобальний стан», розкладе стан застосунку за видами, і стан форми буде одним із них: його тримає
React Hook Form, а не спільне сховище. День «Тести компонентів» перевірятиме таку форму так, як її бачить людина: за
підписами полів і текстами помилок. А в плані NestJS, фаза 2, день 1, схема з практики стане перевіркою даних на
вашому сервері.

## Перевірте себе

**1. Що повертає `safeParse`, якщо дані правильні, і чим ці дані можуть відрізнятися від вхідних?**

<details><summary>Відповідь</summary>

`{ success: true, data }`. `data` — перевірені дані, уже перетворені схемою: наприклад, `trim` прибрав пробіли з
прізвища.

</details>

**2. Як отримати тип даних форми, не описуючи його вручну?**

<details><summary>Відповідь</summary>

`type Reader = z.infer<typeof readerSchema>`. Тип виводиться зі схеми і змінюється разом із нею.

</details>

**3. Скільки рендерів форми React Hook Form у режимі `onSubmit` дає набір прізвища з восьми літер і скільки керована
форма?**

<details><summary>Відповідь</summary>

Нуль і вісім, як показав дослід. Некероване поле тримає значення в документі, і бібліотеці нічого рендерити.

</details>

**4. Коли функція, передана в `handleSubmit`, отримує дані?**

<details><summary>Відповідь</summary>

Лише тоді, коли всі поля пройшли схему. Інакше бібліотека кладе помилки у `formState.errors`, і функція не
викликається.

</details>

**5. Сервер відповів, що назва вже зайнята. Як показати це біля поля назви і перевести туди фокус?**

<details><summary>Відповідь</summary>

`setError('name', { type: 'server', message: 'Ця назва вже зайнята' }, { shouldFocus: true })`.

</details>

**6. Чому помилка з сервера зникла, щойно людина дописала літеру?**

<details><summary>Відповідь</summary>

Після першого відправлення форма перевіряє поле на кожну зміну, а помилка, поставлена через `setError`, не тримається,
якщо поле проходить свої правила. Сервер повторить її під час наступного відправлення, якщо значення й далі зайняте.

</details>

**7. Чому схему кладуть в окремий модуль без React?**

<details><summary>Відповідь</summary>

Щоб ту саму схему імпортували і форма, і сервер. Дві окремі схеми розходяться, і тоді форма пропускає те, що сервер
відхиляє.

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| схема | опис полів, їхніх типів і правил, з якого бібліотека перевіряє дані й виводить тип |
| zod | бібліотека схем для TypeScript |
| `safeParse` | метод схеми, що перевіряє дані й повертає `success` з даними або з помилкою, нічого не кидаючи |
| проблема (issue) | один запис у `error.issues`: шлях до поля, код і текст порушеного правила |
| `z.infer` | вбудований у zod спосіб вивести тип даних зі схеми |
| React Hook Form | бібліотека форм на некерованих полях, що рендерить форму лише тоді, коли змінюється показане |
| `register` | функція, що реєструє поле і дає йому `name`, `ref`, `onChange` і `onBlur` |
| резолвер | функція, що перевіряє значення всіх полів схемою і повертає дані або помилки по полях |
| `handleSubmit` | обробник відправлення, що кличе вашу функцію лише з перевіреними даними |
| режим перевірки | коли бібліотека перевіряє поля: під час відправлення, втрати фокуса чи кожної зміни |
| проксі | об'єкт, що помічає, які його поля прочитали |
| `setError` | функція, що вручну ставить помилку на поле, наприклад помилку з сервера |
| Standard Schema | спільний опис того, як бібліотека схем перевіряє дані й віддає типи |

## Що читати далі

- [Розбір читання до цього дня](../reading/f3-d10-reading.md): що саме написано на сторінках React Hook Form `Get
  Started`, `useForm` і `setError`, на сторінках zod `Basic usage` і `Defining schemas` і в модулі web.dev `Learn
  Forms`.

---

Лекцію написано для цього плану. Вона спирається на документацію React Hook Form 7, zod 4 і статті web.dev `Learn
Forms` та на власні запуски, описані поруч із кожним результатом. Тексти переказано своїми словами, а права на них
належать їхнім авторам.
