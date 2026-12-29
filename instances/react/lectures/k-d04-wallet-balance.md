# Лекція. Факультатив «Крипта», день К4. Гаманець: підключення й баланс

У попередні три дні сторінка показувала чужі гроші: ціни й заявки біржі. Сьогодні вона вперше покаже рахунок людини в
блокчейні. Для цього потрібні дві нові речі. Перша — вузол, тобто програма, яка зберігає копію ланцюга й відповідає на
запитання про нього. Друга — гаманець, тобто програма, яка зберігає ключі людини й питає її згоди. Обидві речі
сьогодні працюють на вашому комп'ютері, без справжніх грошей і без реєстрації. Читання займе близько 35 хвилин.

Числа й вивід у лекції отримано 28.12.2026 на React 19.3.1, wagmi 3.7.7, viem 2.57.2, TanStack Query 5.108.4, Foundry
1.8.4, Node 26.15.1 і Vitest 5.1.2 із середовищем jsdom, тобто з імітацією документа браузера всередині Node.
Справжнього розширення-гаманця в наших запусках не було: його замінював об'єкт із тим самим методом `request`. Де
розширення поводиться інакше, лекція каже про це окремо.

Практика дня — панель гаманця: адреса, мережа й баланс. Щоб не показувати розв'язку, лекція бере бібліотеку: у неї є
скринька для внесків і читачі, які входять гаманцем.

**Після лекції ви зможете пояснити:**

- що таке вузол і якими запитами з ним говорять;
- чому сума в блокчейні — `bigint` у wei і що губить `Number`;
- що робить гаманець, а чого сторінка від нього ніколи не отримує;
- що описує `createConfig` у wagmi і які хуки дають підключення, адресу й баланс;
- чому після перезавантаження сторінки гаманець підключений без клацання;
- чому `isConnected` під час відновлення ще не означає, що гаманець погодився.

**Правила безпеки цього дня.** Гаманець для вправ живе в окремому профілі браузера, у якому ніколи не було справжніх
коштів. Приватний ключ і сід-фраза, тобто слова, з яких виводяться всі ключі гаманця, не потрапляють у код, у файли
проєкту, у чат і на знімки екрана. Сьогоднішні тестові ключі опубліковані й однакові в усіх, тому на ці адреси ніколи
не надсилають нічого у справжній мережі.

## Частина 1 з 2. Ланцюг на вашому комп'ютері й гроші в `bigint`

Ця частина запускає власний ланцюг, питає його про баланс звичайним `fetch` і показує, чому суму не можна
перетворювати на число. З попередніх днів знадобиться правило «ціна з біржі лишається рядком»: тут у нього є близький
родич.

## Що таке вузол

**Вузол** — це програма, яка тримає копію блокчейну й відповідає на запити. Сторінка не читає ланцюг сама: вона питає
вузол, як у дні К1 питала сервер біржі. У справжній мережі вузлів тисячі. Для навчання вистачить одного, на вашому
комп'ютері, з власним порожнім ланцюгом.

Такий вузол дає **Anvil**, частина набору інструментів Foundry для розробки під Ethereum. Після запуску він створює
десять тестових рахунків по 10 000 ETH. **ETH** — власна монета мережі Ethereum. Ці ETH нічого не варті: вони існують
лише в пам'яті процесу й зникають, коли його зупинити.

Встановлює Foundry окрема програма `foundryup`. Сторінка документації `Installation` дає дві команди. На Windows
виконуйте їх у терміналі WSL: у PowerShell і в командному рядку Windows `foundryup` не працює.

Команди для термінала, з будь-якої теки:

```bash
curl -L https://getfoundry.sh/install | bash
# відкрийте новий термінал, щоб він побачив foundryup
foundryup
```

Перша команда завантажує й запускає чужий скрипт. Так пропонує офіційна документація, але звичка однакова для всіх
таких команд: перевірте адресу буква за буквою. У старіших текстах Foundry стоїть інша адреса,
`https://foundry.paradigm.xyz`: її досі наводить README самого `foundryup`. Ми для лекції брали той самий випуск 1.8.4
архівом, тож вивід самого `foundryup` тут не показуємо.

Далі в окремому терміналі працює вузол:

Команди для термінала, з будь-якої теки:

```bash
anvil
```

Він друкує адреси, ключі тестових рахунків, номер ланцюга 31337 і рядок `Listening on 127.0.0.1:8545`, тобто адресу,
на якій чекає запитів. Термінал лишіть відкритим: разом із ним закриється й ланцюг.

## Файли дослідів

Кожен приклад коду в цій лекції є цілим файлом. Над кожним блоком коду написано, куди його покласти і як запустити.
Усі файли лежать у теці `spa/src/lab/k-d04/`. Команди запускайте з теки `spa`. Сьогодні потрібні два нові пакети:

Команди для термінала, з теки `spa`:

```bash
npm install wagmi@3.7.7 viem@2.57.2
```

**viem** — бібліотека на TypeScript, яка говорить із вузлом. **wagmi** — хуки React поверх viem. Версії записано
точно, щоб ваш вивід збігся з лекцією; 28.12.2026 npm уже мав новіші, 3.7.12 і 2.58.15.

## Запитання до вузла: JSON-RPC

З вузлом говорять запитами **JSON-RPC**. Це домовленість про вигляд запиту: у тілі `POST` стоять назва методу `method`
і масив параметрів `params`, а у відповіді — або `result`, або `error`. Щоб побачити це без бібліотеки, вистачить
`fetch`.

Файл `spa/src/lab/k-d04/node.ts`:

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

Файл `spa/src/lab/k-d04/ask-node.ts`, запуск з теки `spa`: `node src/lab/k-d04/ask-node.ts`:

```ts
// Чотири запитання до свого Anvil без жодної бібліотеки. Спершу запустіть anvil в іншому терміналі.
import { rpc } from './node.ts'

console.log('номер ланцюга:', await rpc('eth_chainId'))
console.log('номер останнього блока:', await rpc('eth_blockNumber'))
const accounts = (await rpc('eth_accounts')) as string[]
console.log('рахунків:', accounts.length, '| перший:', accounts[0])
const answer = (await rpc('eth_getBalance', [accounts[0], 'latest'])) as string
console.log('баланс, як його прислав вузол:', answer)
console.log('той самий баланс як bigint:', BigInt(answer))
```

```text
$ node src/lab/k-d04/ask-node.ts
номер ланцюга: 0x7a69
номер останнього блока: 0x0
рахунків: 10 | перший: 0xf39fd6e51aad88f6f4ce6ab8827279cfffb92266
баланс, як його прислав вузол: 0x21e19e0c9bab2400000
той самий баланс як bigint: 10000000000000000000000n
```

- `eth_chainId` повертає **номер ланцюга**. За ним програми відрізняють одну мережу від іншої. `0x7a69` — це 31337,
  записане в шістнадцятковій системі, тобто цифрами від 0 до 9 і літерами від a до f. Префікс `0x` каже саме про це.
- `eth_accounts` повертає адреси рахунків, якими керує сам вузол. Так уміє лише тестовий вузол: справжній вузол чужих
  рахунків не має.
- **Адреса** — номер рахунку: `0x` і 40 шістнадцяткових символів. Її показують будь-кому, як номер картки для
  переказу. Далі та сама адреса трапиться і з великими літерами, `0xf39Fd6…`: це той самий рахунок. Що каже регістр
  літер, пояснить день К5.
- `eth_getBalance` повернув баланс рядком `0x21e19e0c9bab2400000`. `BigInt(...)` розуміє такий запис і дає
  10000000000000000000000. Це не помилка на багато нулів, а сума в найменших одиницях, про які наступний розділ.

## Wei: чому сума така довга

Найменша частка ETH зветься **wei**. Один ETH — це 10^18 wei, тобто одиниця з вісімнадцятьма нулями. Блокчейн рахує
лише цілі wei, дробів у ньому немає. Схоже працює каса, яка веде облік у копійках: 12,50 грн там записано як 1250, і
заокруглень не буває.

Людині показують ETH, а код рахує у wei. Переходи робить viem.

Файл `spa/src/lab/k-d04/wei.ts`, запуск з теки `spa`: `node src/lab/k-d04/wei.ts`:

```ts
// Перехід між сумою для людини і сумою у wei.
import { formatEther, formatUnits, parseEther, parseUnits } from 'viem'

console.log(parseEther('0.5'))
console.log(formatEther(500000000000000000n))
console.log(parseEther('0.1') + parseEther('0.2') === parseEther('0.3'), '| а з числами:', 0.1 + 0.2 === 0.3)
console.log('10 USDC, 6 цифр:', parseUnits('10', 6), '→', formatUnits(10000000n, 6))
```

```text
$ node src/lab/k-d04/wei.ts
500000000000000000n
0.5
true | а з числами: false
10 USDC, 6 цифр: 10000000n → 10
```

- `parseEther('0.5')` бере рядок і повертає `bigint`. Літера `n` наприкінці — запис `bigint` у JavaScript, тобто
  цілого числа без верхньої межі.
- `formatEther` робить зворотне: з `bigint` складає рядок для показу.
- Третій рядок порівнює суми. У wei 0,1 і 0,2 дають рівно 0,3. Зі звичайними числами JavaScript рівності немає, як ви
  бачили в дні К1.
- Не всі монети мають вісімнадцять цифр. Токен, тобто монета, яку веде програма всередині блокчейну, має власну
  кількість цифр `decimals`. Для USDC це шість, тому `parseUnits` і `formatUnits` приймають її другим аргументом.

## Що губить `Number`

`Number` у JavaScript точно зберігає цілі лише до 9 007 199 254 740 991, це трохи більше ніж 9 × 10^15. MDN називає цю
межу `Number.MAX_SAFE_INTEGER`. Один ETH у wei більший за неї в сто разів. Дослід віднімає від 10 000 ETH один wei.

Файл `spa/src/lab/k-d04/one-wei.ts`, запуск з теки `spa`: `node src/lab/k-d04/one-wei.ts`:

```ts
// Від балансу 10 000 ETH віднімаємо один wei двома шляхами: як bigint і через Number.
import { formatEther } from 'viem'

const balance = 10000000000000000000000n
console.log('bigint:', formatEther(balance - 1n))
console.log('Number:', (Number(balance) - 1) / 1e18)
console.log('межа точних цілих:', Number.MAX_SAFE_INTEGER)
```

```text
$ node src/lab/k-d04/one-wei.ts
bigint: 9999.999999999999999999
Number: 10000
межа точних цілих: 9007199254740991
```

`bigint` відняв один wei і показав усі вісімнадцять дев'яток. `Number` повернув рівно 10000: відняте зникло. Помилки в
консолі немає, типи сходяться, і на екрані гарне число. Саме тому ця втрата небезпечна: її не видно.

**Практичний висновок.** Суму в wei тримають у `bigint` від відповіді вузла до екрана. Рядок у ETH з'являється в
останню мить, для показу. `Number(balance)`, `parseFloat(formatEther(balance))` і `toFixed` у цьому шляху не потрібні.

## Те саме через viem

Писати `fetch` і розбирати `0x…` щоразу не треба. viem має **клієнт**: об'єкт, який знає мережу й адресу вузла та дає
методи з готовими типами.

Файл `spa/src/lab/k-d04/read-balance.ts`, запуск з теки `spa`: `node src/lab/k-d04/read-balance.ts`:

```ts
// Той самий баланс через viem: клієнт сам перетворює відповідь вузла на bigint.
import { createPublicClient, formatEther, http } from 'viem'
import { foundry } from 'viem/chains'

const client = createPublicClient({ chain: foundry, transport: http('http://127.0.0.1:8545') })
const balance = await client.getBalance({ address: '0x70997970C51812dc3A010C7d01b50e0d17dc79C8' })
console.log(balance, '→', formatEther(balance), 'ETH')
```

```text
$ node src/lab/k-d04/read-balance.ts
10000000000000000000000n → 10000 ETH
```

`foundry` — готовий опис локальної мережі у viem: номер 31337, назва, монета ETH і адреса `http://127.0.0.1:8545`.
`http(...)` зветься **транспортом**: це спосіб доставити запит до вузла. `getBalance` одразу повернув `bigint`, а
перетворення рядка `0x…` viem зробив сам.

Для читання балансу не знадобилися ні ключ, ні дозвіл. Дані блокчейну відкриті: баланс будь-якої адреси може прочитати
будь-хто.

## Частина 2 з 2. Гаманець і wagmi

Перша частина читала чужий баланс без дозволу. Ця частина питає людину, яка адреса її. Знадобляться `bigint` і
`formatEther` з першої частини, а також ключі запитів і стани завантаження TanStack Query з фази 3.

## Що робить гаманець

**Приватний ключ** — секретне число, яким підписують перекази. Хто має ключ, той розпоряджається грошима. Тому ключ не
дають сайту. Його зберігає **гаманець**, найчастіше розширення браузера. Сайт просить гаманець про дію, гаманець
показує людині вікно, а людина погоджується або відмовляється. Сайт отримує лише результат: адресу або підписаний
переказ. Ключа він не бачить ніколи.

Розширення кладе на сторінку об'єкт `window.ethereum` з методом `request`. Вигляд цього об'єкта описує стандарт
EIP-1193. Скорочення EIP означає пропозицію для Ethereum, тобто документ зі спільними правилами. Ось маленький
гаманець, який поводиться за цими правилами.

Файл `spa/src/lab/k-d04/wallet-talk.ts`, запуск з теки `spa`: `node src/lab/k-d04/wallet-talk.ts`:

```ts
// Маленький гаманець з одним рахунком і методом request, як у розширення. Сторінка питає його тричі: чи знає він нас,
// просить доступ (людина спершу відмовляє, потім погоджується) і питає знову.
const account = '0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266'
let allowed = false
const answers = [false, true]

const ethereum = {
  async request({ method }: { method: string }) {
    if (method === 'eth_requestAccounts') {
      if (!answers.shift()) throw Object.assign(new Error('User rejected the request.'), { code: 4001 })
      allowed = true
    }
    return allowed ? [account] : []
  },
}

async function say(method: string) {
  try {
    console.log(method, '→', await ethereum.request({ method }))
  } catch (error) {
    const { code, message } = error as { code: number; message: string }
    console.log(method, '→ помилка', code, message)
  }
}

await say('eth_accounts')
await say('eth_requestAccounts')
await say('eth_requestAccounts')
await say('eth_accounts')
```

```text
$ node src/lab/k-d04/wallet-talk.ts
eth_accounts → []
eth_requestAccounts → помилка 4001 User rejected the request.
eth_requestAccounts → [ '0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266' ]
eth_accounts → [ '0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266' ]
```

- `eth_accounts` питає тихо: «чи знаєш ти цей сайт?» Вікна людина не бачить. Поки дозволу немає, відповідь — порожній
  масив.
- `eth_requestAccounts` просить дозвіл. Справжній гаманець відкриває тут вікно.
- Перша відповідь — помилка з кодом **4001**. Стандарт закріпив цей код за відмовою людини. Це не збій програми, а
  звичайна відповідь «ні».
- Після згоди `eth_accounts` уже повертає адресу, знову без вікна. На цьому тримається підключення після
  перезавантаження.

## `createConfig`: мережі, гаманці, вузли

wagmi збирає ці запити в хуки. Спершу йому треба описати три речі.

Файл `spa/src/lab/k-d04/config.ts`:

```ts
// Налаштування wagmi для дослідів: ваш Anvil і гаманець, що вбудувався в сторінку.
import { createConfig, http, injected } from 'wagmi'
import { foundry } from 'wagmi/chains'

export const makeLabConfig = () =>
  createConfig({
    chains: [foundry],
    connectors: [injected()],
    transports: { [foundry.id]: http('http://127.0.0.1:8545') },
  })
```

- `chains` — перелік мереж, з якими працює застосунок. Тут одна, локальна.
- `connectors` — перелік **з'єднувачів**. З'єднувач знає, як говорити з одним видом гаманця. `injected()` говорить з
  об'єктом `window.ethereum`, який розширення вбудувало в сторінку.
- `transports` — для кожної мережі адреса вузла, у якого сторінка читає дані сама, без гаманця. У квадратних дужках
  стоїть номер мережі.

Зверніть увагу: доріг до ланцюга дві. Баланс сторінка питає у вузла через транспорт. Згоду і підпис вона питає в
гаманця через з'єднувач. Тому баланс чужої адреси працює і без гаманця.

Функція `makeLabConfig` потрібна тут лише для тестів, щоб кожен починав із чистого стану. Застосунок створює
налаштування один раз, поза компонентами.

## Підключення: чотири хуки

Файл `spa/src/lab/k-d04/Reader.tsx`:

```tsx
// Картка читача бібліотеки з гаманцем: статус підключення словом, кнопка входу і виходу. onStatus отримує статус на
// кожен рендер, ним дослід записує послідовність.
import { useConnect, useConnection, useConnectors, useDisconnect } from 'wagmi'

export function Reader({ onStatus }: { onStatus?: (status: string) => void }) {
  const { address, status } = useConnection()
  const [connector] = useConnectors()
  const connect = useConnect()
  const disconnect = useDisconnect()
  onStatus?.(status)
  return (
    <section>
      <p>
        {status} {address}
      </p>
      {status === 'connected' ? (
        <button onClick={() => disconnect.mutate()}>Вийти</button>
      ) : (
        <button onClick={() => connect.mutate({ connector })}>Увійти гаманцем</button>
      )}
    </section>
  )
}
```

- `useConnection()` дає адресу `address`, номер мережі гаманця `chainId`, статус `status` і прапорець `isConnected`. У
  wagmi 2 цей хук звався `useAccount`, і в чужих прикладах ви ще зустрінете стару назву. Сторінка `Migrate from v2 to
  v3`, розділ `Renamed Account Hooks`, перелічує всі перейменування.
- `useConnectors()` дає перелік з'єднувачів. У wagmi 2 його брали з `useConnect().connectors`, у версії 3 так уже не
  можна.
- `useConnect()` і `useDisconnect()` — мутації TanStack Query, як у фазі 3. Тому дію запускає `mutate`, а поруч є
  `isPending` і `error`.
- `mutate({ connector })` стоїть в обробнику кнопки. Вікно гаманця має з'являтися лише у відповідь на дію людини.

Хуки працюють усередині двох провайдерів. Документація `Getting Started` кладе `WagmiProvider` зовні, а
`QueryClientProvider` всередину нього. Обидва видно в наступному досліді.

## Перше і друге відкриття сторінки

Дослід відкриває сторінку двічі. Перший раз читач входить кнопкою. Другий раз він просто перезавантажив сторінку. Тест
записує статуси й методи, про які питали гаманець.

Файл `spa/src/lab/k-d04/status.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/k-d04/status.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// Статуси підключення: перше відкриття сторінки, вхід і повторне відкриття. Гаманець вигаданий і завжди погоджується.
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, test, vi } from 'vitest'
import { WagmiProvider } from 'wagmi'
import { makeLabConfig } from './config'
import { Reader } from './Reader'

afterEach(() => vi.unstubAllGlobals())

async function open(statuses: string[]) {
  const config = makeLabConfig()
  await new Promise((resolve) => setTimeout(resolve)) // wagmi дочитує localStorage; у браузері React малює теж після цього
  render(
    <WagmiProvider config={config}>
      <QueryClientProvider client={new QueryClient()}>
        <Reader onStatus={(status) => statuses.at(-1) !== status && statuses.push(status)} />
      </QueryClientProvider>
    </WagmiProvider>,
  )
}

test('статуси підключення', async () => {
  const asked: string[] = []
  const request = async ({ method }: { method: string }) => {
    asked.push(method)
    if (method === 'eth_chainId') return '0x7a69'
    if (method.startsWith('wallet_')) throw { code: 4200 }
    return ['0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266']
  }
  vi.stubGlobal('ethereum', { request, on() {}, removeListener() {} })

  const first: string[] = []
  await open(first)
  await screen.findByText(/^disconnected/)
  await userEvent.click(screen.getByRole('button'))
  await screen.findByText(/^connected 0x/)
  console.log('перше відкриття:', first.join(' → '))
  console.log('гаманець питали:', asked.join(', '))

  cleanup()
  asked.length = 0
  const second: string[] = []
  await open(second)
  await screen.findByText(/^connected 0x/)
  console.log('друге відкриття:', second.join(' → '))
  console.log('гаманець питали:', asked.join(', '))
  console.log('у localStorage:', Object.keys(localStorage).join(', '))
})
```

```text
$ npx vitest run src/lab/k-d04/status.test.tsx --reporter=verbose --disable-console-intercept
перше відкриття: connecting → disconnected → connecting → connected
гаманець питали: wallet_requestPermissions, eth_requestAccounts, eth_chainId
друге відкриття: reconnecting → connected
гаманець питали: eth_accounts, eth_accounts, eth_chainId
у localStorage: wagmi.store, wagmi.injected.connected, wagmi.recentConnectorId
✓ src/lab/k-d04/status.test.tsx > статуси підключення
```

- Перше відкриття починається зі статусу `connecting`: wagmi перевіряє, чи не підключений хтось. Нікого немає, тож
  статус стає `disconnected`. Після клацання йдуть `connecting` і `connected`.
- Під час входу wagmi питає спершу `wallet_requestPermissions`, а якщо гаманець такого методу не знає, —
  `eth_requestAccounts`. Обидва методи показують вікно. Наш вигаданий гаманець першого методу не знає й відхиляє його
  з кодом 4200: так EIP-1193 позначає метод, якого гаманець не підтримує. Порожні `on` і `removeListener` потрібні
  wagmi, щоб підписатися на події гаманця, а подій у досліді немає.
- Друге відкриття починається з `reconnecting` і доходить до `connected` без жодного клацання. Гаманець питали лише
  методами `eth_accounts` і `eth_chainId`: жодного з двох методів, які показують вікно, у переліку немає. За це
  відповідає властивість `reconnectOnMount` у `WagmiProvider`, увімкнена за замовчуванням.
- Останній рядок показує, що wagmi запам'ятав у `localStorage`. Там адреса, номер мережі й назва з'єднувача. Ключа там
  немає: wagmi його ніколи не мав.

## Статус `reconnecting`: ще не «так»

Адресу для статусу `reconnecting` wagmi бере зі свого запису в `localStorage`, а гаманець на цю мить ще мовчить.
Людина могла забрати дозвіл у самому гаманці, поки сторінка була закрита. Прапорець `isConnected` тоді певний час
дорівнює `true`, хоча доступу вже немає.

| Статус | Що відомо | Що показати |
|---|---|---|
| `disconnected` | гаманець не підключено | кнопку входу |
| `connecting` | гаманець думає або wagmi перевіряє перше відкриття | кнопку, заблоковану під час входу |
| `reconnecting` | адреса є в `localStorage`, гаманець ще не відповів | «Відновлюю підключення…» |
| `connected` | гаманець назвав адресу | адресу, мережу, баланс |

**Практичний висновок.** Панель перевіряє `status === 'reconnecting'` раніше за `isConnected`. Теорія дня показує, що
бачить людина, коли цього не зробити.

## Кілька гаманців в одному браузері

Якщо людина має два розширення, обидва хочуть стати `window.ethereum`, і перемагає одне. Новіший стандарт EIP-6963
прибирає цю суперечку: кожен гаманець оголошує себе подією з назвою і значком. wagmi слухає ці події сам.

Файл `spa/src/lab/k-d04/two-wallets.test.ts`, запуск з теки `spa`: `npx vitest run src/lab/k-d04/two-wallets.test.ts --reporter=verbose --disable-console-intercept`:

```ts
// Гаманець оголошує себе подією EIP-6963, і wagmi додає його до з'єднувачів поруч із injected.
import { expect, test } from 'vitest'
import { makeLabConfig } from './config'

test('оголошений гаманець', async () => {
  const config = makeLabConfig()
  await new Promise((resolve) => setTimeout(resolve)) // wagmi дочитує localStorage
  const names = () => config.connectors.map((connector) => connector.name).join(', ')
  console.log('до оголошення:', names())
  const info = { uuid: '1', name: 'Гаманець музею', icon: 'data:,', rdns: 'ua.museum' }
  const provider = { request: async () => [], on() {}, removeListener() {} }
  window.dispatchEvent(new CustomEvent('eip6963:announceProvider', { detail: Object.freeze({ info, provider }) }))
  console.log('після оголошення:', names())
  expect(config.connectors).toHaveLength(2)
})
```

```text
$ npx vitest run src/lab/k-d04/two-wallets.test.ts --reporter=verbose --disable-console-intercept
до оголошення: Injected
після оголошення: Injected, Гаманець музею
✓ src/lab/k-d04/two-wallets.test.ts > оголошений гаманець
```

Перелік з'єднувачів виріс без зміни налаштувань. Тому зі справжнім розширенням ви, найімовірніше, побачите дві кнопки:
`Injected` і назву розширення. Обидві ведуть до того самого гаманця. Вимикає пошук параметр
`multiInjectedProviderDiscovery: false` у `createConfig`.

## Баланс через хук

`useBalance({ address, chainId })` — це запит TanStack Query. Він має `data`, `isPending`, `isError` і кеш. У `data`
лежать `value` типу `bigint`, `decimals` і `symbol`. Поля `formatted`, яке було у wagmi 1 і 2, більше немає: рядок ви
складаєте самі через `formatUnits` або `formatEther`.

Дві звички, пов'язані з мережею:

- Передавайте `chainId` мережі, з якої читаєте. Гаманець може стояти в іншій мережі, а баланс вам потрібен саме з
  цієї.
- Порівнюйте `useConnection().chainId` з номером своєї мережі й показуйте попередження. Та сама адреса існує в кожній
  мережі Ethereum, а гроші на ній різні.

Баланс сам не оновлюється з кожним блоком. Коли він змінився, запит позначають застарілим через `invalidateQueries`.
Цим займеться день К5.

## Тестова мережа: лише за бажанням

Крім локального ланцюга, є публічні тестові мережі зі справжніми чужими вузлами. Для вправ вони не потрібні. Щоб
під'єднати таку мережу, до `chains` і `transports` додають ще один запис, решта коду лишається. Яка тестова мережа
зараз підтримується, змінюється: план згадує, що завершення Sepolia вже оголошували. Документація wagmi і Foundry, з
якою ми звіряли лекцію, наводить Sepolia в прикладах, але не каже, скільки вона працюватиме. Перед використанням
перевірте це в блозі Ethereum Foundation.

## Типові помилки

- **`Number(balance)` «для порівняння».** `bigint` порівнюється звичайними `>`, `<` і `===`. Перетворення не потрібне.
- **`JSON.stringify` з `bigint` усередині.** Він кидає `TypeError`. Для журналу чи `localStorage` суму перетворюють на
  рядок через `String(wei)`.
- **Вхід в ефекті.** Вікно гаманця вискакує без дії людини, а в розробці зі `<StrictMode>` — двічі.
- **Поле «введіть приватний ключ».** Такого поля в застосунку не буває. Сайт, який його має, краде гроші.
- **`createConfig` у тілі компонента.** Кожен рендер створює нові налаштування, і підключення починається спочатку.

## Перевірте себе

**1. Вузол повернув `0xde0b6b3a7640000`. Скільки це ETH і як дізнатися кодом?**

<details><summary>Відповідь</summary>

`BigInt('0xde0b6b3a7640000')` дає 1000000000000000000n, а `formatEther` від нього — `1`. Це один ETH.

</details>

**2. Чому для балансу чужої адреси не потрібен гаманець?**

<details><summary>Відповідь</summary>

Дані блокчейну відкриті, і сторінка читає їх у вузла через транспорт. Гаманець потрібен, щоб дізнатися адресу людини й
отримати її підпис.

</details>

**3. Людина натиснула «Скасувати» у вікні гаманця. Який код отримає сторінка і чи це збій?**

<details><summary>Відповідь</summary>

Код 4001. Це звичайна відповідь «ні», і сторінка показує її спокійно, з можливістю спробувати знову.

</details>

**4. Сторінку перезавантажено, статус `reconnecting`, `isConnected` дорівнює `true`. Чи погодився гаманець?**

<details><summary>Відповідь</summary>

Ще невідомо. Адреса поки що взята з `localStorage`, а гаманець відповість за мить.

</details>

## Підсумок

- Сторінка говорить із вузлом запитами JSON-RPC, а Anvil дає такий вузол на вашому комп'ютері.
- Сума в блокчейні — `bigint` у wei. `Number` губить wei мовчки, тому рядок роблять лише для показу.
- Гаманець зберігає ключ і питає згоди. Сторінка отримує адресу або відмову з кодом 4001.
- wagmi описують мережами, з'єднувачами й транспортами, а стани підключення дає `useConnection`.
- Після перезавантаження підключення відновлюється тихо, а до відповіді гаманця статус дорівнює `reconnecting`.
