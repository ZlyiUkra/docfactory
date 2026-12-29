# Лекція. Факультатив «Крипта», день К5. Транзакція: газ, nonce, статуси

Учора сторінка лише читала: адресу з гаманця й баланс із вузла. Сьогодні вона вперше змінює ланцюг, тобто надсилає ETH
з одного рахунку на інший. Скасувати таке не можна, і між клацанням та результатом минає час. Людина весь цей час має
розуміти, що сталося з її грошима: чи чекає на неї гаманець, чи переказ стоїть у черзі, чи він виконався, чи впав.
Читання займе близько 45 хвилин.

Числа й вивід у лекції отримано 28.12.2026 на React 19.3.1, wagmi 3.7.7, viem 2.57.2, TanStack Query 5.108.4, zod
4.6.7, React Hook Form 7.94.0, Foundry 1.8.4, Node 26.15.1 і Vitest 5.1.2 із середовищем jsdom, тобто з імітацією
документа браузера всередині Node. Справжнього розширення-гаманця в наших запусках не було. Його замінював об'єкт із
методом `request`, який передавав запити вузлу Anvil, а Anvil підписував власними тестовими рахунками.

Практика дня — форма переказу ETH. Щоб не показувати розв'язку, лекція робить внески для бібліотеки.

Кожен приклад коду в цій лекції є цілим файлом. Над кожним блоком коду написано, куди його покласти і як запустити.
Команди запускайте з теки `spa`. Усім дослідам, крім першого, потрібен ваш вузол: запустіть `anvil` без параметрів в
окремому терміналі й не закривайте його.

**Після лекції ви зможете пояснити:**

- як перевірити адресу й суму до того, як їх побачить гаманець;
- які стани проходить переказ і чому хеш ще не означає успіху;
- чим відмова людини відрізняється від помилки;
- що саме втрачає людина, коли транзакція впала;
- що таке газ, як порахувати плату і звірити баланс до останнього wei;
- що таке nonce і чому після перезапуску Anvil переказ може чекати без кінця.

**Правила безпеки цього дня.** Усі перекази йдуть лише локальним ланцюгом із номером 31337. Гаманець живе в окремому
профілі браузера без справжніх коштів. Приватний ключ і сід-фраза не потрапляють у код, у файли проєкту, у чат і на
знімки екрана. Перед кожною згодою в гаманці подивіться, яку мережу він показує.

## Частина 1 з 3. Форма переказу: адреса й сума

Ця частина перевіряє, що набрала людина. З дня з формами знадобляться схема zod і резолвер React Hook Form, а з
учорашнього дня — wei й `parseEther`.

## З чого складається переказ

**Транзакція** — підписане повідомлення, яке змінює стан блокчейну. Для простого переказу застосунок готує лише дві
речі:

- `to` — адреса, на яку йдуть гроші;
- `value` — сума у wei, тип `bigint`.

Решту додають інші: адресу відправника знає гаманець, а порядковий номер транзакції і ціну її виконання підбирають
гаманець або вузол. Номер і ціну пояснює третя частина. Від форми потрібні лише адреса й сума. Помилка в будь-якій із
них коштує грошей, і повернути їх нікому: у блокчейні немає служби підтримки.

## Адреса містить власну перевірку

Адреса `0x70997970C51812dc3A010C7d01b50e0d17dc79C8` має і великі, і малі літери. Регістр тут не випадковий: у ньому
заховано **контрольну суму**, тобто додаткову ознаку, за якою видно описку. Схоже працює остання цифра на номері
банківської картки. Функція `isAddress` з viem перевіряє довжину, символи й цей регістр. Якщо одну цифру змінити,
регістр решти літер перестає сходитися, і функція повертає `false`.

У перевірки є межа. Адреса, записана лише малими літерами, контрольної суми не має, і `isAddress` приймає її навіть з
опискою. Крім того, жодна перевірка не каже, чия це адреса. Функція ловить описку, а не чужого одержувача.

## Сума лишається рядком до перевірки

`parseEther` перетворює рядок на wei, але не перевіряє, чи має сума сенс. Рядок `-1` вона перетворює на від'ємну суму,
а з комою кидає помилку. Тому спершу працює схема, а `parseEther` отримує лише те, що схема пропустила. Дослід рахує
внесок кількох читачів.

Файл `spa/src/lab/k-d05/check-donation.ts`, запуск з теки `spa`: `node src/lab/k-d05/check-donation.ts`:

```ts
// Внесок бібліотеці: сума приходить з поля рядком, а схема вирішує, чи пускати його до parseEther.
import { formatEther, parseEther } from 'viem'
import * as z from 'zod'

const donation = z.object({
  readers: z.string().regex(/^\d{1,3}$/, { error: 'Читачів: число до 999' }),
  each: z.string().regex(/^\d+(\.\d{1,4})?$/, { error: 'Внесок: до чотирьох цифр після крапки' }),
})

for (const form of [{ readers: '3', each: '0.1' }, { readers: '3', each: '0,1' }, { readers: '-3', each: '0.1' }]) {
  const result = donation.safeParse(form)
  if (!result.success) console.log(JSON.stringify(form), '→', result.error.issues[0].message)
  else {
    const total = BigInt(result.data.readers) * parseEther(result.data.each)
    console.log(JSON.stringify(form), '→', total, 'wei =', formatEther(total), 'ETH')
  }
}
```

```text
$ node src/lab/k-d05/check-donation.ts
{"readers":"3","each":"0.1"} → 300000000000000000n wei = 0.3 ETH
{"readers":"3","each":"0,1"} → Внесок: до чотирьох цифр після крапки
{"readers":"-3","each":"0.1"} → Читачів: число до 999
```

- Перша форма пройшла, і три внески по 0,1 ETH дали рівно 0,3 ETH. Обидва множники тут `bigint`.
- У другій формі людина набрала кому, як звикла писати дроби. Схема зупинила рядок і пояснила правило.
- Третя форма з від'ємним числом теж не пройшла: вираз дозволяє лише цифри.

Зверніть увагу, чого в схемі немає: `z.number()` і `z.coerce.number()`. У дні з формами число було доречним, бо там
рахували штуки. Тут воно зіпсувало б суму. Рядок `0.123456789012345678` має вісімнадцять цифр після крапки, а `Number`
зберігає загалом близько шістнадцяти. Тому сума йде від поля до wei так: рядок, перевірений рядок, `bigint`.

Скільки цифр після крапки дозволити, вирішує одиниця. У wei поділу дрібнішого немає, тож для ETH це не більше ніж
вісімнадцять. Дев'ятнадцяту цифру `parseEther` округлює мовчки.

## Частина 2 з 3. Від підпису до квитанції

Перша частина віддала правильні `to` і `value`. Ця частина веде переказ далі й показує кожен його стан. Знадобляться
мутації TanStack Query і код відмови 4001 з учорашнього дня.

## Шлях переказу

1. Застосунок просить гаманець надіслати `to` і `value`.
2. Гаманець показує людині вікно. Вона погоджується або відмовляється.
3. Після згоди гаманець підписує транзакцію ключем і передає її вузлу. Застосунок отримує **хеш** — рядок `0x…`, за
   яким цю транзакцію можна знайти.
4. Транзакція стоїть у **черзі** вузла, разом з іншими, ще не виконаними.
5. Вузол, який складає черговий **блок**, бере транзакцію з черги й виконує її.
6. З'являється **квитанція**: запис про те, чим закінчилося виконання. У ній є статус, номер блока і витрачений газ,
   тобто скільки роботи виконала мережа. Докладно газ розбирає третя частина.

Хеш схожий на номер посилки. Він доводить, що посилку прийняли, але не те, що її отримали. Подивімося на цей проміжок
просто у вузлі. Автоматичні блоки дослід на час вимикає.

Файл `spa/src/lab/k-d05/life.ts`, запуск з теки `spa`: `node src/lab/k-d05/life.ts`:

```ts
// Життя одного переказу. Автоматичні блоки вимкнено, тож між хешем і квитанцією є час подивитися. Наприкінці блоки знову
// автоматичні.
import { rpc } from './node.ts'

const [from, to] = (await rpc('eth_accounts')) as string[]
await rpc('evm_setAutomine', [false])

const hash = await rpc('eth_sendTransaction', [{ from, to, value: '0x6f05b59d3b20000' }])
console.log('хеш є:', typeof hash === 'string')
console.log('квитанція одразу:', await rpc('eth_getTransactionReceipt', [hash]))
console.log('у черзі:', await rpc('txpool_status'))

await rpc('anvil_mine')
const receipt = (await rpc('eth_getTransactionReceipt', [hash])) as { status: string; gasUsed: string }
console.log('квитанція після блока: статус', receipt.status, '| газ', BigInt(receipt.gasUsed))
console.log('у черзі:', await rpc('txpool_status'))
await rpc('evm_setAutomine', [true])
```

```text
$ node src/lab/k-d05/life.ts
хеш є: true
квитанція одразу: null
у черзі: { pending: '0x1', queued: '0x0' }
квитанція після блока: статус 0x1 | газ 21000n
у черзі: { pending: '0x0', queued: '0x0' }
```

Файл `node.ts` у цій теці такий самий, як учора:

Файл `spa/src/lab/k-d05/node.ts`:

```ts
// Один запит до вузла Ethereum. rpc надсилає POST із назвою методу і параметрами й повертає поле result відповіді. Якщо
// вузол повернув поле error, функція кидає помилку з його текстом і кодом.
export const NODE_URL = 'http://127.0.0.1:8545'

export async function rpc(method: string, params: unknown[] = []): Promise<unknown> {
  const response = await fetch(NODE_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ jsonrpc: '2.0', id: 1, method, params }),
  })
  const answer = (await response.json()) as { result?: unknown; error?: { code: number; message: string } }
  if (answer.error) throw Object.assign(new Error(answer.error.message), { code: answer.error.code })
  return answer.result
}
```

Числа вузол приймає шістнадцятковими рядками: `0x6f05b59d3b20000` — це 0,5 ETH у wei. Метод `evm_setAutomine` вимикає
і вмикає автоматичні блоки, `anvil_mine` просить зробити один блок, а `txpool_status` показує, скільки транзакцій у
черзі.

Хеш уже є, а квитанція дорівнює `null`: транзакція стоїть у черзі, `pending: '0x1'`. Після блока квитанція з'явилася
зі статусом `0x1`, а черга спорожніла. Статус у вузлі записано числом: `0x1` означає успіх, `0x0` — невдачу. viem
перетворює їх на слова `success` і `reverted`.

За замовчуванням Anvil робить блок одразу для кожної транзакції, і чергу не встигнути побачити. Команда `anvil
--block-time 12` робить блок раз на дванадцять секунд, приблизно як справжня мережа Ethereum. Саме з нею ви
проходитимете стани в браузері.

## Той самий шлях у wagmi

wagmi ділить шлях між двома хуками. `useSendTransaction` — мутація: вона просить гаманець і віддає хеш.
`useWaitForTransactionReceipt` — запит: він отримує хеш і чекає квитанцію. Поки хеша немає, запит вимкнено.

Файл `spa/src/lab/k-d05/Donation.tsx`:

```tsx
// Внесок бібліотеці: одна кнопка на 0.1 ETH. Під кнопкою видно, що знають хуки: чи думає гаманець, чи є хеш, чи є квитанція.
import { parseEther } from 'viem'
import { useSendTransaction, useWaitForTransactionReceipt } from 'wagmi'
import { foundry } from 'wagmi/chains'

const LIBRARY = '0x70997970C51812dc3A010C7d01b50e0d17dc79C8'

export function Donation() {
  const send = useSendTransaction()
  const receipt = useWaitForTransactionReceipt({ hash: send.data })
  const facts = [
    send.isPending ? 'гаманець думає' : 'гаманець вільний',
    send.data ? 'хеш є' : 'хеша немає',
    receipt.data ? `квитанція: ${receipt.data.status}` : 'квитанції немає',
  ].join(', ')
  return (
    <>
      <button onClick={() => send.mutate({ to: LIBRARY, value: parseEther('0.1'), chainId: foundry.id })}>Внести 0.1 ETH</button>
      <p role="status">{facts}</p>
    </>
  )
}
```

Файл `spa/src/lab/k-d05/donation.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/k-d05/donation.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Один внесок від кнопки до квитанції. Гаманець вигаданий: він погоджується і передає запит вашому Anvil. Автоматичні
// блоки вимкнено, а блок з'являється через секунду після хеша, тому видно всі стани.
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { test, vi } from 'vitest'
import { createConfig, http, injected, WagmiProvider } from 'wagmi'
import { connect } from 'wagmi/actions'
import { foundry } from 'wagmi/chains'
import { Donation } from './Donation'
import { NODE_URL, rpc } from './node'

test('внесок', async () => {
  const request = async ({ method, params }: { method: string; params?: unknown[] }) => {
    if (method.startsWith('wallet_')) throw { code: 4200 }
    if (method === 'eth_requestAccounts') return ((await rpc('eth_accounts')) as string[]).slice(0, 1)
    return rpc(method, params)
  }
  vi.stubGlobal('ethereum', { request, on() {}, removeListener() {} })
  const config = createConfig({ chains: [foundry], connectors: [injected()], transports: { [foundry.id]: http(NODE_URL) } })
  await connect(config, { connector: config.connectors[0] })
  await rpc('evm_setAutomine', [false])

  render(
    <WagmiProvider config={config}>
      <QueryClientProvider client={new QueryClient()}>
        <Donation />
      </QueryClientProvider>
    </WagmiProvider>,
  )
  const status = screen.getByRole('status')
  const seen = [status.textContent]
  new MutationObserver(() => seen.push(status.textContent)).observe(status, { childList: true, characterData: true, subtree: true })
  await userEvent.click(screen.getByRole('button'))
  await screen.findByText(/хеш є/)
  setTimeout(() => rpc('anvil_mine'), 1000)
  await screen.findByText(/квитанція/, undefined, { timeout: 15_000 })
  await rpc('evm_setAutomine', [true])
  console.log(seen.join('\n'))
}, 20_000)
```

```text
$ npx vitest run src/lab/k-d05/donation.test.tsx --reporter=verbose --disable-console-intercept
гаманець вільний, хеша немає, квитанції немає
гаманець думає, хеша немає, квитанції немає
гаманець вільний, хеш є, квитанції немає
гаманець вільний, хеш є, квитанція: success
✓ src/lab/k-d05/donation.test.tsx > внесок
```

Рядки зібрав `MutationObserver`: він викликає функцію щоразу, коли текст абзацу змінився. Код 4200 у вигаданому
гаманці означає те саме, що вчора: такого методу він не підтримує.

Чотири рядки — чотири стани. Другий рядок означає, що вікно гаманця відкрите: `send.isPending` дорівнює `true`. У
третьому хеш уже є, і мутація успішна, її `isSuccess` дорівнює `true`. Але гроші ще не переказано. Лише четвертий
рядок має квитанцію зі статусом.

**Практичний висновок.** `isSuccess` хука `useSendTransaction` каже «гаманець надіслав», а не «переказ виконано».
Слово «Готово» показують тільки за статусом `success` у квитанції.

Сторінка дізнається про блок не миттєво. viem питає вузол раз на кілька секунд, за замовчуванням приблизно кожні
чотири. Тому тест тривав близько чотирьох секунд, хоча блок з'явився через одну.

## Відмова — це не помилка

Хеша може й не бути. Причин щонайменше дві: людина натиснула «Скасувати» або вузол відхилив запит. Для людини це різні
новини, тому й показують їх по-різному.

Файл `spa/src/lab/k-d05/refusal.ts`, запуск з теки `spa`: `node src/lab/k-d05/refusal.ts`:

```ts
// Дві причини, з яких хеша немає: людина відмовила в гаманці і на рахунку мало грошей. viem загортає обидві в однакову
// зовнішню помилку, а причину видно всередині.
import { BaseError, createWalletClient, custom, UserRejectedRequestError } from 'viem'
import { foundry } from 'viem/chains'
import { rpc } from './node.ts'

const [from, to] = (await rpc('eth_accounts')) as `0x${string}`[]
let agree = false
const wallet = createWalletClient({
  account: from,
  chain: foundry,
  transport: custom({
    async request({ method, params }: { method: string; params?: unknown[] }) {
      if (method === 'eth_sendTransaction' && !agree) throw { code: 4001, message: 'User rejected the request.' }
      return rpc(method, params)
    },
  }),
})

for (const [what, value] of [['відмова', 1n], ['мало грошей', 10n ** 24n]] as const) {
  try {
    await wallet.sendTransaction({ to, value })
  } catch (error) {
    const failure = error as BaseError
    const refused = failure.walk((cause) => cause instanceof UserRejectedRequestError)
    console.log(`${what}: ${failure.name} ← ${(failure.cause as Error).name}; людина відмовила: ${refused !== null}`)
  }
  agree = true
}
```

```text
$ node src/lab/k-d05/refusal.ts
відмова: TransactionExecutionError ← UserRejectedRequestError; людина відмовила: true
мало грошей: TransactionExecutionError ← InsufficientFundsError; людина відмовила: false
```

Зовнішня помилка в обох випадках однакова, `TransactionExecutionError`. Причина лежить усередині, у полі `cause`.
Помилки viem успадковують клас `BaseError`, а його метод `walk` проходить ланцюжком причин і повертає ту, що підходить
під умову. `UserRejectedRequestError` відповідає коду 4001.

Після відмови нічого не сталося: гроші на місці, плати немає, форму можна надіслати знову. Тому текст має бути
спокійним. Червоне «Помилка» змусило б людину шукати, що вона зламала.

## Транзакція, яка впала

Буває, що транзакція потрапила в блок, але її виконання скасовано. Тоді статус квитанції — `reverted`. Так буває, коли
одержувач — не людина, а програма в блокчейні, **смарт-контракт**, і вона відхиляє переказ. Щоб побачити це без
контракту, Anvil дозволяє покласти на адресу крихітний код, який відхиляє все. Поле `gas` у запиті задає межу, більше
за яку транзакція витратити не може: `0xc350` — це 50 000 одиниць газу.

Файл `spa/src/lab/k-d05/fallen.ts`, запуск з теки `spa`: `node src/lab/k-d05/fallen.ts`:

```ts
// Переказ на адресу з кодом, який усе відхиляє. Хеш є, блок є, а статус квитанції — reverted.
import { createPublicClient, formatEther, http, type Hash } from 'viem'
import { foundry } from 'viem/chains'
import { NODE_URL, rpc } from './node.ts'

const client = createPublicClient({ chain: foundry, transport: http(NODE_URL) })
const [from] = (await rpc('eth_accounts')) as `0x${string}`[]
const closed = '0x000000000000000000000000000000000000dEaD'
await rpc('anvil_setCode', [closed, '0x60006000fd'])

const before = await client.getBalance({ address: from })
const hash = (await rpc('eth_sendTransaction', [{ from, to: closed, value: '0x6f05b59d3b20000', gas: '0xc350' }])) as Hash
const receipt = await client.waitForTransactionReceipt({ hash })
const after = await client.getBalance({ address: from })
console.log('статус:', receipt.status, '| номер блока є:', receipt.blockNumber > 0n)
console.log('на закритій адресі:', formatEther(await client.getBalance({ address: closed })), 'ETH')
console.log('відправник утратив:', formatEther(before - after), 'ETH')
```

```text
$ node src/lab/k-d05/fallen.ts
статус: reverted | номер блока є: true
на закритій адресі: 0 ETH
відправник утратив: 0.000037095152488686 ETH
```

Блок є, статус `reverted`, на закритій адресі нуль. Відправник утратив не 0,5 ETH, а лише плату за газ. Вузол виконав
роботу й дійшов до відмови, тож роботу оплачено. Ваше число плати буде іншим: ціна газу залежить від попередніх
блоків, про це в наступній частині.

Тут у wagmi є пастка. Сторінка `useWaitForTransactionReceipt` попереджає: якщо транзакція впала, хук повертає
**помилку**, а не квитанцію зі статусом `reverted`. З цього випливають дві незручності:

- У `data` ніколи не буде `reverted`. Статус читає інший хук, `useTransactionReceipt`: він просто повертає квитанцію,
  якою б вона не була.
- Помилка запиту в TanStack Query викликає три повтори. Сім секунд сторінка ще каже «чекаємо», хоча відповідь уже є.
  Повтори для цього запиту вимикає `query: { retry: false }`.

Обидві незручності видно в теорії дня з кодом і секундами.

| Що знає сторінка | Стан | Що сказати людині |
|---|---|---|
| гаманець ще не відповів | підпис | «Чекаємо підпису в гаманці» |
| помилка, всередині код 4001 | відмова | «Відхилено», без слова «помилка» |
| інша помилка, хеша немає | не надіслано | чому, якщо відомо |
| хеш є, квитанції немає | черга | «Чекаємо блока» |
| квитанція `success` | виконано | «Готово» |
| квитанція `reverted` | впала | гроші не пішли, плату списано |

## Частина 3 з 3. Газ, nonce і точний рахунок

Друга частина довела переказ до квитанції. Ця частина рахує, скільки він коштував, і розбирає номер, який має кожна
транзакція. Знадобиться арифметика `bigint` з учорашнього дня.

## Газ і плата

**Газ** — одиниця роботи, яку виконує мережа. Простий переказ ETH коштує 21 000 одиниць, а складніша дія — більше.
Плата рахується як на заправці: літри множать на ціну літра. Тут витрачений газ множать на ціну одиниці. Ціну зазвичай
пишуть у **gwei**: один gwei — це мільярд wei.

Обидва числа є в квитанції. `gasUsed` — скільки газу витрачено насправді, `effectiveGasPrice` — фактична ціна одиниці
у wei.

Файл `spa/src/lab/k-d05/bill.ts`, запуск з теки `spa`: `node src/lab/k-d05/bill.ts`:

```ts
// Рахунок за один переказ: газ, ціна газу, плата і баланс до й після, усе у bigint.
import { createPublicClient, formatEther, formatGwei, http, parseEther, toHex, type Hash } from 'viem'
import { foundry } from 'viem/chains'
import { NODE_URL, rpc } from './node.ts'

const client = createPublicClient({ chain: foundry, transport: http(NODE_URL) })
const [from, to] = (await rpc('eth_accounts')) as `0x${string}`[]
const value = parseEther('0.5')

const before = await client.getBalance({ address: from })
const hash = (await rpc('eth_sendTransaction', [{ from, to, value: toHex(value) }])) as Hash
const { gasUsed, effectiveGasPrice } = await client.waitForTransactionReceipt({ hash })
const after = await client.getBalance({ address: from })

const fee = gasUsed * effectiveGasPrice
console.log('газ:', gasUsed, '| ціна одиниці:', formatGwei(effectiveGasPrice), 'gwei')
console.log('плата:', formatEther(fee), 'ETH')
console.log('різниця балансів:', formatEther(before - after), 'ETH')
console.log('сходиться до wei:', before - after === value + fee)
```

```text
$ node src/lab/k-d05/bill.ts
газ: 21000n | ціна одиниці: 1.670323948 gwei
плата: 0.000035076802908 ETH
різниця балансів: 0.500035076802908 ETH
сходиться до wei: true
```

- Плата дорівнює 21000 × 1,670323948 gwei, тобто 0,000035076802908 ETH.
- З балансу зникло 0,500035076802908 ETH. Це внесок 0,5 і плата.
- Останній рядок порівнює два `bigint` через `===`. Рівність точна, до останнього wei. Із `Number` таку перевірку
  зробити не можна: баланс близько 10 000 ETH він округлює до мільйонів wei.

Ціна одиниці складається з двох доданків. Базову ціну мережа встановлює для кожного блока окремо: коли блоки майже
порожні, вона зменшується, коли повні — зростає. Надбавку пропонує відправник тому, хто складає блок. Саме тому ваша
плата відрізнятиметься від нашої: вона залежить від того, скільки блоків уже було. Правило «газ × ціна» від цього не
змінюється.

## Nonce: номер транзакції

**Nonce** — порядковий номер транзакції для своєї адреси: 0, 1, 2 і далі. Він робить дві речі. По-перше, задає
порядок. По-друге, не дає виконати ту саму підписану транзакцію двічі: використаний номер удруге не приймуть. Метод
`eth_getTransactionCount` каже, який номер ланцюг чекає від адреси. Дослід спершу викликає `anvil_reset`: цей метод
починає ланцюг спочатку, тож і номери йдуть із нуля.

Файл `spa/src/lab/k-d05/numbers.ts`, запуск з теки `spa`: `node src/lab/k-d05/numbers.ts`:

```ts
// Номери транзакцій. Перша отримує наступний номер сама. Друга несе вже використаний номер, третя забігає наперед.
import { rpc } from './node.ts'

const [from, to] = (await rpc('eth_accounts')) as string[]
const pause = () => new Promise((resolve) => setTimeout(resolve, 300)) // anvil робить блок не миттєво
const next = async () => Number(await rpc('eth_getTransactionCount', [from, 'latest']))
const send = async (nonce?: number) => {
  const own = nonce === undefined ? {} : { nonce: `0x${nonce.toString(16)}` }
  try {
    const hash = await rpc('eth_sendTransaction', [{ from, to, value: '0x1', ...own }])
    await pause()
    return (await rpc('eth_getTransactionReceipt', [hash])) ? 'у блоці' : 'хеш є, квитанції немає'
  } catch (error) {
    return `помилка: ${(error as Error).message}`
  }
}

await rpc('anvil_reset')
console.log('чекають номер', await next())
console.log('звичайна:', await send(), '| тепер чекають', await next())
console.log('номер 0 удруге:', await send(0))
console.log('номер 2 замість 1:', await send(2), '| тепер чекають', await next())
console.log('черга:', await rpc('txpool_status'))
console.log('пропущений номер 1:', await send(1), '| тепер чекають', await next())
console.log('черга:', await rpc('txpool_status'))
```

```text
$ node src/lab/k-d05/numbers.ts
чекають номер 0
звичайна: у блоці | тепер чекають 1
номер 0 удруге: помилка: nonce too low
номер 2 замість 1: хеш є, квитанції немає | тепер чекають 1
черга: { pending: '0x0', queued: '0x1' }
пропущений номер 1: у блоці | тепер чекають 3
черга: { pending: '0x0', queued: '0x0' }
```

1. Звичайна транзакція отримала номер 0 сама, і тепер ланцюг чекає 1.
2. Номер 0 удруге відхилено одразу: `nonce too low`. Хеша немає.
3. Номер 2, коли чекають 1, поводиться інакше. Помилки немає, хеш є, а квитанції немає. Транзакція лежить у черзі
   `queued`, тобто серед тих, яким бракує попередніх номерів.
4. Щойно з'явився номер 1, у блок потрапили обидві транзакції, і тепер чекають 3.

Зазвичай номером опікується гаманець, і поле `nonce` у вашому коді не потрібне. Але знати про нього треба, бо інакше
третій випадок виглядає загадкою.

Транзакція, що впала, теж використовує свій номер: вона побувала в блоці. А відмова в гаманці номера не використовує,
бо транзакції не було.

## Перезапуск Anvil і пам'ять гаманця

Anvil тримає ланцюг у пам'яті. Після перезапуску ланцюг порожній, і від кожної адреси він знову чекає номер 0. Якщо
гаманець пам'ятає, що далі йде номер 3, переказ отримає хеш і чекатиме номерів 0, 1 і 2, яких ніхто не надішле. На
сторінці безкінечно стоятиме «Чекаємо блока», і жодної помилки не буде.

Ми перевірили це на справжньому перезапуску. Ланцюг дійшов до номера 3, Anvil зупинили й запустили знову, і переказ із
номером 3 опинився в черзі `queued` без квитанції. Гаманцем тут був наш об'єкт, який номер передавав сам. Чи пам'ятає
номер саме ваше розширення і як воно поводиться, ми не перевіряли. Якщо переказ після перезапуску Anvil не доходить до
блока, пошукайте в налаштуваннях розширення очищення історії або активності для цього рахунку. Йдеться саме про
історію, а не про видалення рахунку.

## Баланс після переказу

Учорашній `useBalance` тримає старе число в кеші, бо не знає про переказ. Коли з'явилася квитанція, запит балансу
позначають застарілим через `queryClient.invalidateQueries`, як у дні з мутаціями. Робити це за хешем зарано: блока ще
немає, і вузол поверне старий баланс. Транзакція, що впала, теж змінює баланс, бо плату списано.

Ключ запиту балансу у wagmi починається з рядка `balance`. Його можна передати як `queryKey: ['balance']`, і TanStack
Query знайде всі запити, ключ яких так починається.

## Скільки чекати підтверджень

Квитанція означає, що транзакція в блоці. Кожен наступний блок зверху зветься **підтвердженням**: що більше блоків, то
важче змінити історію. Параметр `confirmations` хука `useWaitForTransactionReceipt` каже, скільки їх чекати, і за
замовчуванням дорівнює одному. На локальному ланцюгу більшого не потрібно. Скільки чекати для справжніх сум, вирішує
застосунок, і лекція цього числа не називає.

## Типові помилки

- **«Готово» за хешем.** Транзакція ще в черзі й може впасти. Людина вже закрила сторінку з певністю, що заплатила.
- **Кнопка активна, поки переказ у черзі.** Друге клацання — другий переказ із новим номером, і гроші підуть двічі.
- **Відмова показана як збій.** Людина сама натиснула «Скасувати» і бачить червону помилку.
- **Плата рахується через `Number`.** Добуток виходить приблизним, а перевірка `===` перестає щось доводити.
- **Сума з поля через `parseFloat`.** Довгі дроби губляться, а рядок `0,5` стає нулем.

## Перевірте себе

**1. `useSendTransaction` повернув `isSuccess: true`. Чи отримав одержувач гроші?**

<details><summary>Відповідь</summary>

Невідомо. Є лише хеш, тобто гаманець надіслав транзакцію. Відповідь дасть статус квитанції.

</details>

**2. Переказ 1 ETH упав. Скільки втратив відправник?**

<details><summary>Відповідь</summary>

Лише плату за газ. Сама сума лишилася в нього.

</details>

**3. Ланцюг чекає номер 5, а транзакція має номер 7. Що побачить людина?**

<details><summary>Відповідь</summary>

Хеш і безкінечне очікування. Транзакція стоїть у черзі `queued`, поки не з'являться номери 5 і 6.

</details>

**4. До переказу на балансі було 1000 wei, після — 393, переказано 500, плата 107. Чи зійшовся рахунок?**

<details><summary>Відповідь</summary>

Так: 1000 − 393 = 607, і 500 + 107 = 607. Непояснених wei немає.

</details>

**5. Чому форма не перетворює суму через `z.coerce.number()`?**

<details><summary>Відповідь</summary>

Бо `Number` тримає близько шістнадцяти цифр, а сума в ETH може мати вісімнадцять лише після крапки. Рядок одразу стає
`bigint` через `parseEther`.

</details>

## Підсумок

- Форма перевіряє адресу через `isAddress`, а суму — рядком, і лише потім `parseEther` робить wei.
- Хеш означає «надіслано», а успіх доводить тільки квитанція зі статусом `success`.
- Відмова в гаманці — окремий спокійний стан, а не помилка.
- Транзакція, що впала, коштує плати за газ і використовує номер.
- Плата — `gasUsed` × `effectiveGasPrice`, і рахунок сходиться до wei лише в `bigint`.
- Більший за очікуваний nonce не дає помилки: транзакція мовчки чекає пропущених номерів.
