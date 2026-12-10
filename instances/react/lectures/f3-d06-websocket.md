# Лекція. Фаза 3, день 6. WebSocket у браузері

Досі дані приходили на запит: сторінка просила, сервер відповідав. Ціни на біржі змінюються кілька разів на секунду, і
якщо питати сервер щосекунди, мережа й батарея витрачаються на запити, більшість яких нічого нового не приносить.
Сьогодні ви відкриєте з'єднання, через яке сервер сам надсилає новини, коли вони є. Це з'єднання називається
**WebSocket**. Лекція показує, як воно відкривається, які події отримує сторінка, як з'єднання закривається й
обривається і як тримати його в компоненті React так, щоб воно не множилося. Читання займе близько 70 хвилин.

Числа й вивід у лекції отримано на Node 24.22.0, Chrome 158 без вікна, React 19.3.1 і Vitest 5.1.0 із середовищем
jsdom 31.0.0. Середовище jsdom — це імітація документа браузера всередині Node, яка не малює і не має справжньої
мережі. Node 24, який стоїть у проєкті, має вбудований клас `WebSocket` з тим самим інтерфейсом, що й у браузері, бо
обидва написано за одним стандартом WHATWG. Тому частину дослідів ви запустите просто командою `node`, а там, де
Chrome поводиться інакше, лекція показує вивід Chrome окремо.

Практика дня додає в проєкт модуль «список монет»: людина веде власний список криптовалютних пар, тобто пар на зразок
`BTCUSDT` (біткоїн за долари USDT), а екран показує їхні живі ціни з біржі Binance. Щоб не показувати розв'язку,
лекція бере біржу лише для дослідів із самим протоколом, а компонент React пише для іншого об'єкта: домашньої
бібліотеки, яку ви вже бачили. Сторінка бібліотеки показуватиме, скільки вільних місць у читальних залах, і число
змінюватиметься наживо.

**Після лекції ви зможете пояснити:**

- навіщо WebSocket, коли є звичайні запити;
- як браузер відкриває з'єднання і що означає статус 101;
- що означають чотири події `open`, `message`, `error`, `close` і чотири значення `readyState`;
- які коди закриття можна передати в `close()`, а які ставить сам браузер, зокрема 1000, 1001 і 1006;
- чому подія `error` нічого не каже про причину;
- як Binance складає кілька потоків в одне з'єднання і що приходить у кожному повідомленні;
- чому пару, яку ввела людина, треба перевірити, перш ніж вписати її в адресу;
- як відкривати з'єднання в ефекті й закривати його в прибиранні;
- чому залежністю ефекту має бути рядок адреси, а не масив.

## Чому не питати сервер щосекунди

Звичайний запит HTTP складається з двох частин: браузер надсилає запит, сервер надсилає відповідь, і на цьому розмова
закінчується. Сервер не може сам написати браузеру, коли в нього з'явилася новина. Тому сторінка, якій потрібні свіжі
ціни, мусила б питати сервер знову і знову. Такий спосіб називають **опитуванням** (polling). Якщо людина стежить за
десятьма парами і сторінка питає про кожну щосекунди, за годину вона надішле 36 000 запитів. Кожен запит несе
заголовки на кілька сотень байтів, а більшість відповідей повторює те, що сторінка вже знає.

WebSocket розв'язує це інакше. Браузер один раз відкриває з'єднання, і далі воно лишається відкритим. Через нього
повідомлення ходять в обидва боки: сервер надсилає ціну, щойно вона змінилася, а браузер може надіслати серверу своє
повідомлення, не відкриваючи нового з'єднання. Для десяти пар потрібне одне з'єднання, а Binance сам надсилає зведення
по кожній парі приблизно раз на секунду.

## Файли дослідів

Кожен приклад коду в цій лекції є цілим файлом. Над кожним блоком коду написано, куди його покласти і як запустити.
Усі файли лежать у теці `spa/src/lab/f3-d06/`, тобто в теці дослідів сьогоднішнього дня у вашому проєкті `spa`.
Команди запускайте з теки `spa`. Файли з розширенням `.mjs` є модулями JavaScript для Node: їх запускає команда
`node`, і TypeScript їх не перевіряє.

Щоб побачити, як з'єднання відкривається і закривається, потрібен сервер, яким ми керуємо. Справжня біржа не вміє
обірвати з'єднання на наше прохання. Тому перший файл є найменшим сервером WebSocket, написаним на вбудованих модулях
Node. Розбирати кожен байт у ньому не обов'язково. Досить знати три речі. Після рукостискання дані по з'єднанню ходять
**кадрами**, тобто шматками з коротким заголовком і тілом. Заголовок каже, що в кадрі: текст (код операції 1) чи
закриття (код операції 8). Кадри від клієнта завжди **замасковані**: тіло зашифроване чотирма випадковими байтами
маски, і сервер мусить його розшифрувати.

Файл `spa/src/lab/f3-d06/ws-server.mjs`:

```js
// Найменший сервер WebSocket на вбудованих модулях Node. Він приймає рукостискання і вміє три речі, потрібні дослідам:
// надіслати текстове повідомлення, закрити з'єднання кадром закриття з кодом і просто обірвати TCP-з'єднання.
import { createHash } from 'node:crypto'
import { createServer } from 'node:net'

// Сталий рядок із RFC 6455: сервер додає його до ключа клієнта, щоб довести, що зрозумів запит WebSocket.
const GUID = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11'

// Кадр із коротким тілом, до 125 байтів: перший байт — «останній кадр» плюс код операції, другий — довжина тіла.
function frame(opcode, payload) {
  return Buffer.concat([Buffer.from([0x80 | opcode, payload.length]), payload])
}
export const textFrame = (text) => frame(0x1, Buffer.from(text))
export function closeFrame(code, reason = '') {
  const body = Buffer.alloc(2)
  body.writeUInt16BE(code)
  return frame(0x8, Buffer.concat([body, Buffer.from(reason)]))
}

// Кадр від клієнта завжди замаскований: чотири байти маски стоять перед тілом, і кожен байт тіла зашифровано XOR.
function readClientFrame(chunk) {
  const opcode = chunk[0] & 0x0f
  const length = chunk[1] & 0x7f
  const mask = chunk.subarray(2, 6)
  const body = Buffer.from(chunk.subarray(6, 6 + length).map((byte, i) => byte ^ mask[i % 4]))
  return { opcode, body }
}

// Запускає сервер на порту port, а без нього на будь-якому вільному. onConnection(socket, requestLines, onClientFrame)
// викликається після рукостискання; onClientFrame(fn) просить викликати fn для кожного кадру від клієнта.
export function startServer(onConnection, port = 0) {
  const server = createServer((socket) => {
    socket.once('data', (chunk) => {
      const requestLines = chunk.toString().split('\r\n').filter(Boolean)
      const keyLine = requestLines.find((line) => line.toLowerCase().startsWith('sec-websocket-key:'))
      const accept = createHash('sha1').update(keyLine.split(':')[1].trim() + GUID).digest('base64')
      socket.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${accept}\r\n\r\n`)
      const listeners = []
      socket.on('data', (data) => {
        const { opcode, body } = readClientFrame(data)
        if (opcode === 0x1) listeners.forEach((fn) => fn(`текст «${body.toString()}»`))
        if (opcode === 0x8) {
          const code = body.readUInt16BE(0)
          listeners.forEach((fn) => fn(`кадр закриття, код ${code}, причина «${body.subarray(2).toString()}»`))
          // Якщо закриття почав клієнт, сервер відповідає тим самим кодом, без причини, і закриває TCP.
          if (!socket.writableEnded) socket.end(closeFrame(code))
        }
      })
      onConnection(socket, requestLines, (fn) => listeners.push(fn))
    })
  })
  return new Promise((resolve) => server.listen(port, '127.0.0.1', () => resolve(server)))
}
```

Розберемо, що робить файл.

- Функція `startServer` запускає сервер TCP модулем `node:net`. TCP — це спосіб передавати байти між двома програмами
  в мережі надійно й по порядку. HTTP і WebSocket працюють поверх нього.
- Перші байти, які надсилає клієнт, є запитом HTTP. Сервер знаходить у ньому рядок `Sec-WebSocket-Key`, додає до
  ключа сталий рядок `GUID` з RFC 6455, рахує від результату хеш SHA-1 і записує його в заголовок
  `Sec-WebSocket-Accept`. RFC 6455 — це документ, який описує протокол WebSocket. Хеш доводить клієнту, що сервер
  справді зрозумів запит WebSocket, а не є звичайним сервером HTTP, який випадково відповів.
- Після рядка `HTTP/1.1 101 Switching Protocols` те саме TCP-з'єднання переходить на кадри WebSocket.
- Функція `textFrame` складає текстовий кадр, а `closeFrame` кадр закриття: два байти коду закриття і текст причини.
- Коли від клієнта приходить кадр закриття, сервер відповідає кадром закриття з тим самим кодом, але без причини, і
  закриває TCP. Так роблять багато серверів, і далі ви побачите, що з цього випливає.

## Як відкривається з'єднання

Перший дослід проводить одне з'єднання від початку до кінця. Сервер друкує запит, який отримав. Клієнт друкує
властивість `readyState`, тобто число, що каже, у якому стані з'єднання, і всі події, які отримав. Ще до відкриття
клієнт пробує надіслати повідомлення методом `send`, а після першого повідомлення від сервера закриває з'єднання
методом `close(1000, 'list changed')`. Перший аргумент є кодом закриття, другий причиною, тобто коротким текстом для
іншої сторони.

Файл `spa/src/lab/f3-d06/handshake.mjs`, запуск з теки `spa`: `node src/lab/f3-d06/handshake.mjs`:

```js
// Одне з'єднання від початку до кінця: рукостискання, стани readyState, повідомлення, закриття.
import { startServer, textFrame } from './ws-server.mjs'

const server = await startServer((socket, requestLines, onClientFrame) => {
  console.log('сервер отримав запит:')
  for (const line of requestLines) console.log('  ' + line)
  console.log('сервер відповів: HTTP/1.1 101 Switching Protocols')
  onClientFrame((what) => console.log(`сервер отримав ${what}`))
  setTimeout(() => socket.write(textFrame('BTCUSDT 47535.40')), 100)
})

const ws = new WebSocket(`ws://127.0.0.1:${server.address().port}/prices`)
console.log(`одразу після new WebSocket: readyState ${ws.readyState}`)
try {
  ws.send('привіт')
} catch (error) {
  console.log(`send до open: ${error.name}`)
}
ws.addEventListener('open', () => {
  console.log(`подія open: readyState ${ws.readyState}`)
  ws.send('привіт')
})
ws.addEventListener('message', (event) => {
  console.log(`подія message: event.data = «${event.data}», тип ${typeof event.data}`)
  ws.close(1000, 'list changed')
  console.log(`одразу після close(): readyState ${ws.readyState}`)
})
ws.addEventListener('close', (event) => {
  console.log(`подія close: code ${event.code}, reason «${event.reason}», wasClean ${event.wasClean}, readyState ${ws.readyState}`)
  server.close()
})
```

```text
$ node src/lab/f3-d06/handshake.mjs
одразу після new WebSocket: readyState 0
send до open: InvalidStateError
сервер отримав запит:
  GET /prices HTTP/1.1
  host: 127.0.0.1:35795
  connection: upgrade
  upgrade: websocket
  sec-websocket-key: 1Km5rwvzTpO/g5TjOJlCNQ==
  sec-websocket-version: 13
  sec-websocket-extensions: permessage-deflate; client_max_window_bits
  accept: */*
  accept-language: *
  sec-fetch-mode: websocket
  user-agent: node
  pragma: no-cache
  cache-control: no-cache
  accept-encoding: gzip, deflate
сервер відповів: HTTP/1.1 101 Switching Protocols
подія open: readyState 1
сервер отримав текст «привіт»
подія message: event.data = «BTCUSDT 47535.40», тип string
одразу після close(): readyState 2
сервер отримав кадр закриття, код 1000, причина «list changed»
подія close: code 1000, reason «», wasClean true, readyState 3
```

Номер порту в рядку `host` у вашому запуску буде інший: сервер щоразу бере вільний порт.

**Рукостискання.** Рукостисканням називають обмін, який перетворює звичайне з'єднання на з'єднання WebSocket. Запит
клієнта є звичайним запитом GET. Його відрізняють заголовки `upgrade: websocket` і `connection: upgrade`: ними клієнт
просить сервер перейти на інший протокол. Заголовок `sec-websocket-version: 13` називає версію протоколу з RFC 6455, а
`sec-websocket-key` несе випадковий ключ для перевірки, про яку йшлося вище. Сервер погоджується статусом 101
`Switching Protocols`, тобто «перемикаю протокол». Статус 101 ви побачите у вкладці «Мережа» біля кожного
з'єднання WebSocket. Решту заголовків Node додає сам; браузер надсилає ще й `Origin`, тобто адресу сторінки, з якої
відкрито з'єднання.

**Схема адреси.** Адреса з'єднання починається з `ws://`, а для шифрованого з'єднання з `wss://`. Це те саме, що
`http://` і `https://`: літера `s` означає, що байти йдуть через TLS, тобто зашифровані. Справжні біржі приймають лише
`wss://`. Наш дослідний сервер працює на вашому комп'ютері, тому йому вистачає `ws://`.

**Чотири стани.** Вивід показує всі чотири значення `readyState`, які визначає стандарт WHATWG:

| Значення | Назва | Що означає |
|---|---|---|
| 0 | `CONNECTING` | об'єкт створено, рукостискання ще триває |
| 1 | `OPEN` | рукостискання закінчилося, можна надсилати повідомлення |
| 2 | `CLOSING` | хтось почав закриття, відповідь іншої сторони ще не прийшла |
| 3 | `CLOSED` | з'єднання закрите або так і не відкрилося |

Одразу після `new WebSocket(...)` стан дорівнює 0: конструктор лише починає з'єднання і не чекає на нього. Тому виклик
`send` у цю мить кидає помилку `InvalidStateError`. Надсилати можна лише після події `open`. Після виклику `close()`
стан одразу стає 2, а 3 він стає лише тоді, коли прийшла відповідь сервера.

**Повідомлення.** Подія `message` несе дані в полі `event.data`. Текстовий кадр приходить рядком, тип `string`. Що
саме в рядку, вирішує сервер: Binance надсилає JSON, і його треба розібрати функцією `JSON.parse`.

**Причина зникла.** Подивіться на останній рядок. Клієнт закрив з'єднання з причиною `list changed`, сервер її
отримав, а подія `close` показує порожню причину. Стандарт WebSockets у розділі про інтерфейс `CloseEvent` пояснює
чому: поля `code` і `reason` події містять код і причину, **які надав сервер** у своєму кадрі закриття. Наш сервер
повторив код 1000 без причини. Binance робить так само: у наших запусках з'єднання, закрите з причиною, отримувало
подію з порожнім `reason`. Отже, причина в `close()` призначена іншій стороні, наприклад для журналу сервера, а
подія `close` розповідає, що відповіли вам.

## Чотири події

Подія `open` означає, що рукостискання закінчилося і можна надсилати. Подія `message` приносить одне повідомлення від
сервера. Подія `close` приходить один раз наприкінці життя з'єднання, хоч би хто його закрив, і несе три поля: `code`,
`reason` і `wasClean`. Поле `wasClean` дорівнює `true`, коли обидві сторони обмінялися кадрами закриття, і `false`,
коли з'єднання просто обірвалося. Подія `error` каже лише, що сталася помилка, і нічого не пояснює. Чому так, показує
розділ «Те саме в Chrome».

Слухати події можна двома способами: методом `addEventListener('message', ...)` або властивістю `onmessage`. Різниця
та сама, що для кнопок: властивість тримає лише один обробник, а `addEventListener` дає додати кілька. Досліди Node
користуються першим способом, сторінка в Chrome другим, і поводяться вони однаково.

## Як з'єднання закривається

Другий дослід перевіряє три випадки. У першому клієнт пробує закрити з'єднання недозволеними кодами, а потім
дозволеним кодом 4000. У другому сервер сам закриває з'єднання кодом 1001 з причиною `server restart`. У третьому
сервер просто обриває TCP-з'єднання, не надіславши кадру закриття. Так буває, коли зникла мережа або впав процес
сервера.

Файл `spa/src/lab/f3-d06/close-codes.mjs`, запуск з теки `spa`: `node src/lab/f3-d06/close-codes.mjs`:

```js
// Хто закриває з'єднання і що бачить подія close: недозволені коди, закриття сервером і обрив без кадру закриття.
import { closeFrame, startServer } from './ws-server.mjs'

// Що зробить сервер із наступним з'єднанням: задає кожен крок досліду перед тим, як відкрити з'єднання.
let serverPlan = () => {}
const server = await startServer((socket, requestLines, onClientFrame) => {
  onClientFrame((what) => console.log(`  сервер отримав ${what}`))
  serverPlan(socket)
})
const url = `ws://127.0.0.1:${server.address().port}/prices`

// Відкриває з'єднання, виконує act після open і чекає на подію close. Друкує error і close.
function connect(title, act) {
  console.log(title)
  return new Promise((resolve) => {
    const ws = new WebSocket(url)
    ws.addEventListener('open', () => act(ws))
    ws.addEventListener('error', (event) => console.log(`  подія error: тип ${event.type}`))
    ws.addEventListener('close', (event) => {
      console.log(`  подія close: code ${event.code}, reason «${event.reason}», wasClean ${event.wasClean}`)
      resolve()
    })
  })
}

await connect('1. клієнт закриває сам:', (ws) => {
  for (const [code, reason] of [[1001, ''], [1006, ''], [4000, 'x'.repeat(124)]]) {
    try {
      ws.close(code, reason)
    } catch (error) {
      console.log(`  close(${code}, причина ${new TextEncoder().encode(reason).length} байтів): ${error.name}`)
    }
  }
  ws.close(4000, 'pair removed')
})

serverPlan = (socket) => setTimeout(() => socket.end(closeFrame(1001, 'server restart')), 50)
await connect('2. сервер закриває кодом 1001:', () => {})

serverPlan = (socket) => setTimeout(() => socket.destroy(), 50)
await connect('3. сервер обриває TCP без кадру закриття:', () => {})

server.close()
```

```text
$ node src/lab/f3-d06/close-codes.mjs
1. клієнт закриває сам:
  close(1001, причина 0 байтів): InvalidAccessError
  close(1006, причина 0 байтів): InvalidAccessError
  close(4000, причина 124 байтів): SyntaxError
  сервер отримав кадр закриття, код 4000, причина «pair removed»
  подія close: code 4000, reason «», wasClean true
2. сервер закриває кодом 1001:
  сервер отримав кадр закриття, код 1001, причина «»
  подія close: code 1001, reason «server restart», wasClean true
3. сервер обриває TCP без кадру закриття:
  подія error: тип error
  подія close: code 1006, reason «», wasClean false
```

**Які коди може передати сторінка.** Сторінка MDN про метод `close()` у розділі `Exceptions` пише, що код має
дорівнювати 1000 або лежати в діапазоні 3000–4999. Інший код дає помилку `InvalidAccessError`, і з'єднання лишається
відкритим: у досліді після трьох помилок закриття кодом 4000 спрацювало. Причина в кодуванні UTF-8 не може бути довшою
за 123 байти, інакше буде `SyntaxError`. Латинська літера займає в UTF-8 один байт, а українська два, тож українською
в причину влізе не більше 61 літери.

**Що означають діапазони.** RFC 6455 у розділі 7.4 ділить коди так. Коди 1000–2999 визначає сам протокол. Коди
3000–3999 реєструють бібліотеки й фреймворки в IANA, тобто в організації, яка веде реєстри номерів для інтернет-
протоколів. Коди 4000–4999 залишено для приватного вжитку: їх ніхто не реєструє, і ваш застосунок може домовитися зі
своїм сервером, що, наприклад, 4001 означає «пару вилучено». Отже, власні коди застосунку беруть з 4000–4999.

**Три коди, які треба знати напам'ять.**

- **1000** означає нормальне закриття: з'єднання зробило те, для чого його відкривали. Цим кодом закривають з'єднання,
  яке більше не потрібне.
-  **1001** означає, що сторона «йде». RFC 6455 наводить два приклади: сервер вимикається або браузер переходить зі
  сторінки на іншу. Сторінка не може передати 1001 у `close()`, але браузер сам надсилає його серверу, коли людина йде
  зі сторінки: у нашому запуску Chrome перейшов з `events.html` на іншу адресу, і сервер отримав кадр закриття з кодом
  1001. Сервер теж може закрити з'єднання кодом 1001, як у другому випадку досліду, і тоді причина від сервера дійшла
  до події: `server restart`.
- **1006** означає, що з'єднання закрилося без кадру закриття. RFC 6455 забороняє будь-кому надсилати цей код у кадрі:
  його ставить сам клієнт, коли кадру закриття не було. Тому в третьому випадку `wasClean` дорівнює `false`.

У Node третій випадок дав ще й подію `error` перед `close`. Стандарт WebSockets у розділі «Feedback from the protocol»
каже: подію `error` треба надіслати, якщо з'єднання довелося **провалити** (fail), тобто закрити через порушення
протоколу чи помилку встановлення. Чи вважати обрив після відкриття провалом, браузери вирішують по-своєму, і
наступний розділ показує, що Chrome вирішив інакше, ніж Node.

## Те саме в Chrome

Сторінка `events.html` проходить ті самі випадки в браузері й додає четвертий: з'єднання з портом, на якому ніхто не
слухає. Для неї потрібен сервер, який вирішує, що робити, за адресою з'єднання.

Файл `spa/src/lab/f3-d06/scenario-server.mjs`, запуск з теки `spa`: `node src/lab/f3-d06/scenario-server.mjs`:

```js
// Сервер для сторінки events.html. Що він робить із з'єднанням, залежить від адреси:
//   /message       надсилає одне повідомлення й чекає, поки сторінка закриє з'єднання;
//   /server-close  закриває з'єднання сам, кадром закриття з кодом 1001;
//   /drop          обриває TCP-з'єднання без кадру закриття, ніби зникла мережа.
import { closeFrame, startServer, textFrame } from './ws-server.mjs'

const PORT = 8787
await startServer((socket, requestLines, onClientFrame) => {
  const path = requestLines[0].split(' ')[1]
  console.log(`з'єднання ${path}`)
  onClientFrame((what) => console.log(`  ${path}: отримав ${what}`))
  if (path === '/message') setTimeout(() => socket.write(textFrame('BTCUSDT 47535.40')), 50)
  if (path === '/server-close') setTimeout(() => socket.end(closeFrame(1001, 'server restart')), 50)
  if (path === '/drop') setTimeout(() => socket.destroy(), 50)
}, PORT)
console.log(`сервер слухає ws://127.0.0.1:${PORT}, зупинка — Ctrl+C`)
```

Файл `spa/src/lab/f3-d06/events.html`, відкрийте його в браузері за адресою `http://localhost:5173/src/lab/f3-d06/events.html`:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="utf-8" />
    <title>Події WebSocket у браузері</title>
  </head>
  <body>
    <h1>Події WebSocket у браузері</h1>
    <p>Перед відкриттям сторінки запустіть сервер: <code>node src/lab/f3-d06/scenario-server.mjs</code>.</p>
    <pre id="log"></pre>
    <script type="module">
      const out = document.getElementById('log')
      const print = (line) => (out.textContent += line + '\n')

      // Відкриває з'єднання за адресою, друкує всі події і чекає на close. afterMessage виконується після message.
      function scenario(title, url, afterMessage = () => {}) {
        print(title)
        return new Promise((resolve) => {
          const ws = new WebSocket(url)
          try {
            ws.send('x')
          } catch (error) {
            print(`  send до open: ${error.name}`)
          }
          ws.onopen = () => print('  open')
          ws.onmessage = (event) => {
            print(`  message ${event.data}`)
            afterMessage(ws)
          }
          ws.onerror = (event) => print(`  error: ${event.constructor.name}, власні поля ${JSON.stringify(Object.keys(event))}`)
          ws.onclose = (event) => {
            print(`  close: code ${event.code}, reason «${event.reason}», wasClean ${event.wasClean}`)
            resolve()
          }
        })
      }

      await scenario('1. повідомлення, потім закриття зі сторінки', 'ws://127.0.0.1:8787/message', (ws) => {
        try {
          ws.close(1001)
        } catch (error) {
          print(`  close(1001): ${error.name}`)
        }
        ws.close(1000, 'list changed')
      })
      await scenario('2. сервер закриває кодом 1001', 'ws://127.0.0.1:8787/server-close')
      await scenario('3. сервер обриває TCP', 'ws://127.0.0.1:8787/drop')
      await scenario('4. на порту 8788 нікого немає', 'ws://127.0.0.1:8788/prices')
      print('готово')
    </script>
  </body>
</html>
```

Запустіть сервер в одному терміналі командою `node src/lab/f3-d06/scenario-server.mjs`, а в другому сервер розробки
Vite командою `npx vite`. Vite віддає будь-який файл із теки проєкту, тому сторінку відкриває адреса
`http://localhost:5173/src/lab/f3-d06/events.html`. Відкрийте інструменти розробника, вкладку «Мережа» (Network), і
поставте фільтр «WS»: тоді в переліку лишаються тільки з'єднання WebSocket. Ми відкрили сторінку в Chrome 158 без
вікна і прочитали журнал сторінки та події вкладки «Мережа» через протокол інструментів розробника. Наш сервер Vite
працював на порту 5179, тому в адресах стоїть 5179, а у вас буде 5173.

```text
Chrome: HeadlessChrome/158.0.8127.88
Журнал сторінки:
1. повідомлення, потім закриття зі сторінки
  send до open: InvalidStateError
  open
  message BTCUSDT 47535.40
  close(1001): InvalidAccessError
  close: code 1000, reason «», wasClean true
2. сервер закриває кодом 1001
  send до open: InvalidStateError
  open
  close: code 1001, reason «server restart», wasClean true
3. сервер обриває TCP
  send до open: InvalidStateError
  open
  close: code 1006, reason «», wasClean false
4. на порту 8788 нікого немає
  send до open: InvalidStateError
  error: Event, власні поля ["isTrusted"]
  close: code 1006, reason «», wasClean false
готово
Вкладка «Мережа», фільтр «WS»:
створено ws://localhost:5179/?token=pcIDrEd09-mM
створено ws://127.0.0.1:8787/message
  запит: Upgrade: websocket; Connection: Upgrade; Sec-WebSocket-Version: 13; Origin: http://localhost:5179
  запит: Upgrade: websocket; Connection: Upgrade; Sec-WebSocket-Version: 13; Origin: http://localhost:5179
  відповідь: 101 Switching Protocols
  відповідь: 101 Switching Protocols
  кадр від сервера: «{"type":"connected"}»
  кадр від сервера: «BTCUSDT 47535.40»
  закрито
створено ws://127.0.0.1:8787/server-close
  запит: Upgrade: websocket; Connection: Upgrade; Sec-WebSocket-Version: 13; Origin: http://localhost:5179
  відповідь: 101 Switching Protocols
  закрито
створено ws://127.0.0.1:8787/drop
  запит: Upgrade: websocket; Connection: Upgrade; Sec-WebSocket-Version: 13; Origin: http://localhost:5179
  відповідь: 101 Switching Protocols
  закрито
створено ws://127.0.0.1:8788/prices
  помилка: Error in connection establishment: net::ERR_CONNECTION_REFUSED
  закрито
```

Що тут відрізняється від Node.

- **Обрив після відкриття.** У третьому випадку Chrome не надіслав події `error`, лише `close` з кодом 1006 і
  `wasClean false`. Тому не покладайтеся на `error`, щоб помітити обрив: дивіться на подію `close` і її код.
- **Подія `error` порожня.** У четвертому випадку сторінка отримала `error`, але це звичайний об'єкт `Event` з єдиним
  власним полем `isTrusted`, яке лише каже, що подію надіслав браузер, а не скрипт. Чому не вдалося, сторінка не
  дізнається. Вкладка «Мережа» показує причину `net::ERR_CONNECTION_REFUSED`, тобто «у з'єднанні відмовлено», але
  це повідомлення бачить людина в інструментах розробника, а не код сторінки.
- **Чому так задумано.** Стандарт WebSockets у тому самому розділі вимагає, щоб скрипт не міг відрізнити три випадки:
  ім'я сервера не знайдено, пакети не дійшли, сервер відмовив у з'єднанні на цьому порту. Якби скрипт міг їх
  відрізнити, будь-яка сторінка в інтернеті могла б тихо перебрати адреси й порти вашої домашньої чи робочої мережі й
  дізнатися, які комп'ютери й служби там є. Таке перебирання називають скануванням портів.
- **З'єднання Vite.** У переліку з фільтром «WS» є ще одне з'єднання, до `ws://localhost:5179/?token=...`, і
  повідомлення `{"type":"connected"}` у ньому. Це сервер розробки Vite: він тримає власне з'єднання WebSocket, щоб
  оновлювати сторінку, коли ви зберігаєте файл. До вашого коду воно не має стосунку. У продакшн-збірці його немає.
- **Причина від Chrome.** Сервер у другому випадку отримав відповідь Chrome з кодом 1001 і причиною `server restart`:
  Chrome повторив серверу і код, і причину. Наш сервер повторював лише код. Обидва способи дозволені.

## Binance: одна адреса на кілька потоків

Тепер справжнє джерело. Binance дає ринкові дані без ключа й без реєстрації за адресою
`wss://data-stream.binance.vision`. Документація Binance, сторінка `Market Data Only URLs`, пише, що через цю адресу
доступні лише ринкові дані, ті самі потоки, що описано в `WebSocket Streams for Binance`. **Потік** (stream) — це
послідовність повідомлень одного виду про одну пару, наприклад `btcusdt@miniTicker`: зведення по парі BTCUSDT раз на
секунду. Кілька потоків можна отримати одним з'єднанням: адреса `/stream?streams=<потік1>/<потік2>` складає їх
разом, а кожне повідомлення приходить загорнутим в об'єкт `{"stream": "<назва потоку>", "data": <дані>}`. Назви пар у
потоках пишуть малими літерами.

Файл `spa/src/lab/f3-d06/binance.mjs`, запуск з теки `spa`: `node src/lab/f3-d06/binance.mjs`:

```js
// Живий стрім Binance: одне з'єднання на дві пари, потоки @miniTicker. Дослід слухає 5 секунд і закриває з'єднання.
const pairs = ['ETHUSDT', 'BTCUSDT']
const streams = pairs.map((pair) => `${pair.toLowerCase()}@miniTicker`).sort().join('/')
const url = `wss://data-stream.binance.vision/stream?streams=${streams}`
console.log(url)

const t0 = Date.now()
const ms = () => String(Date.now() - t0).padStart(5) + ' мс'
const count = {}
const ws = new WebSocket(url)
ws.addEventListener('open', () => console.log(`${ms()}: open`))
ws.addEventListener('message', (event) => {
  const { stream, data } = JSON.parse(event.data)
  count[stream] = (count[stream] ?? 0) + 1
  if (count[stream] <= 2) console.log(`${ms()}: ${stream} s=${data.s} c=${JSON.stringify(data.c)} E=${data.E}`)
})
ws.addEventListener('close', (event) => {
  console.log(`${ms()}: close ${event.code}, повідомлень за потоками ${JSON.stringify(count)}`)
})
setTimeout(() => {
  ws.close(1000, 'done')
  console.log(`${ms()}: викликано close(), readyState ${ws.readyState}`)
}, 5000)
```

```text
$ node src/lab/f3-d06/binance.mjs
wss://data-stream.binance.vision/stream?streams=btcusdt@miniTicker/ethusdt@miniTicker
 1766 мс: open
 2442 мс: btcusdt@miniTicker s=BTCUSDT c="47462.04000000" E=1796927673018
 3424 мс: btcusdt@miniTicker s=BTCUSDT c="47457.56000000" E=1796927674014
 3428 мс: ethusdt@miniTicker s=ETHUSDT c="1463.18000000" E=1796927674017
 5126 мс: викликано close(), readyState 2
12154 мс: close 1000, повідомлень за потоками {"btcusdt@miniTicker":3,"ethusdt@miniTicker":1}
```

Ціни й час у вашому запуску будуть інші, бо це живі дані. Розберемо, що видно.

- **Відкриття забирає час.** Подія `open` прийшла через 1,8 секунди. За цей час клієнт знайшов адресу сервера,
  установив TCP-з'єднання, домовився про шифрування TLS і пройшов рукостискання.
- **Поля потоку `@miniTicker`.** Розділ `Individual Symbol Mini Ticker Stream` описує поля: `s` — пара, `c` — остання
  ціна, `o`, `h`, `l` — ціна відкриття, найвища й найнижча за останні 24 години, `v` і `q` — обсяги торгів, `E` — час
  події в мілісекундах від 1 січня 1970 року. Оновлення приходять раз на 1000 мс.
- **Ціни приходять рядками.** У полі `c` стоїть `"47462.04000000"` у лапках. Рядок зберігає всі цифри точно, а число
  JavaScript зберігає дробові значення наближено. Для показу на екрані рядок підходить як є. Рахувати з цінами ви
  навчитеся пізніше, а сьогодні показуйте рядок.
- **Не кожну секунду.** За 3,4 секунди відкритого з'єднання прийшло три повідомлення по BTCUSDT і одне по ETHUSDT.
  Документація каже лише про частоту оновлення 1000 мс, а скільки повідомлень прийде насправді, залежить від біржі. У
  Chrome за 8,8 секунди відкритого з'єднання прийшло по 8 повідомлень на кожну пару, тобто трохи менше одного на
  секунду.
- **Закриття теж забирає час.** Після `close()` стан став 2, а подія `close` прийшла лише через 7 секунд. Весь цей час
  клієнт чекав, поки сервер закінчить закриття. У Chrome той самий обмін тривав 2,4 секунди. Тому не чекайте події
  `close`, щоб відкрити нове з'єднання: стара адреса їй не завадить.

Документація Binance, розділи `General WSS information` і `WebSocket Limits`, додає правила, які стосуються вашого
коду.

- **24 години.** З'єднання з `stream.binance.com` живе не довше 24 годин, далі сервер його закриває. Про
  `data-stream.binance.vision` окремо не сказано, тож розраховуйте на те саме.
- **Ping і pong.** Сервер надсилає кадр ping кожні 20 секунд і чекає на відповідь pong протягом хвилини. Браузер
  відповідає на ping сам, а код сторінки цих кадрів навіть не бачить.
-  **5 повідомлень на секунду.** Клієнт може надіслати в одне з'єднання не більше п'яти повідомлень на секунду.
  З'єднання, яке перевищило ліміт, розривають, а адресу, яку розривають раз у раз, можуть заблокувати.
- **300 з'єднань за 5 хвилин.** З однієї адреси IP можна відкрити не більше 300 нових з'єднань за п'ять хвилин. Що
  буває після цього, документація не пише. Далі в лекції ви побачите код, який легко доходить до цього ліміту.
- **1024 потоки.** Одне з'єднання може слухати не більше 1024 потоків.
-  **`serverShutdown`.** Перед вимкненням сервер надсилає подію `serverShutdown`, і з'єднання радять відкрити наново
  якомога швидше. Повторне з'єднання вчить наступний день.

**Перевірте, що стрім відповідає з вашої мережі.** Binance обмежує доступ із деяких країн, а про `*.binance.vision`
документація в цьому сенсі нічого не каже. Запустіть `binance.mjs`. Якщо подія `open` не приходить або одразу
приходить `close` з кодом 1006, візьміть запасне джерело, біржу Kraken. Її сторінка `Spot WebSocket Introduction`,
розділ `Connection Details`, дає адресу публічних даних `wss://ws.kraken.com/v2`. Там адреса не містить пар: після
`open` сторінка надсилає повідомлення підписки
`{"method":"subscribe","params":{"channel":"ticker","symbol":["BTC/USD"]}}`, як описує сторінка
`WebSocket v2: Ticker`. Ціни Kraken приходять числами JSON, тому одразу перетворюйте їх на рядки. У нашому запуску
Binance відповів, тож практика написана для нього.

## Рядок від людини не має права дописувати адресу

Пари в практиці вводить людина. Адресу потоку код збирає з цих рядків. Що буде, якщо людина введе не пару, а рядок із
символами `@` і `/`? Дослід бере дві «пари»: справжню й таку, що містить шматок адреси. Перевірку регулярним виразом
він друкує, але адресу збирає без неї.

Файл `spa/src/lab/f3-d06/injection.mjs`, запуск з теки `spa`: `node src/lab/f3-d06/injection.mjs`:

```js
// Що буде, якщо рядок, який увела людина, вписати в адресу потоку без перевірки.
const PAIR = /^[A-Z0-9]{5,20}$/
const fromUser = ['ETHUSDT', 'BTCUSDT@DEPTH/SOLUSDT']

for (const text of fromUser) console.log(`«${text}»: ${PAIR.test(text) ? 'схоже на пару' : 'не пара'}`)

const streams = fromUser.map((pair) => `${pair.toLowerCase()}@miniTicker`).join('/')
const url = `wss://data-stream.binance.vision/stream?streams=${streams}`
console.log(url)

// Слухаємо 6 секунд і рахуємо, скільки повідомлень і символів прийшло з кожного потоку.
const count = {}
const chars = {}
const ws = new WebSocket(url)
ws.addEventListener('message', (event) => {
  const { stream } = JSON.parse(event.data)
  count[stream] = (count[stream] ?? 0) + 1
  chars[stream] = (chars[stream] ?? 0) + event.data.length
})
setTimeout(() => {
  for (const stream of Object.keys(count)) console.log(`${stream}: повідомлень ${count[stream]}, символів ${chars[stream]}`)
  ws.close(1000, 'done')
}, 6000)
```

```text
$ node src/lab/f3-d06/injection.mjs
«ETHUSDT»: схоже на пару
«BTCUSDT@DEPTH/SOLUSDT»: не пара
wss://data-stream.binance.vision/stream?streams=ethusdt@miniTicker/btcusdt@depth/solusdt@miniTicker
solusdt@miniTicker: повідомлень 4, символів 852
btcusdt@depth: повідомлень 4, символів 30924
ethusdt@miniTicker: повідомлень 4, символів 880
```

Рядок `BTCUSDT@DEPTH/SOLUSDT` після перетворення на малі літери й додавання `@miniTicker` дав два потоки замість
одного: `btcusdt@depth` і `solusdt@miniTicker`. Потік `@depth` надсилає зміни книги заявок, тобто переліку цін, за
якими люди хочуть купити й продати, і його повідомлення в нашому запуску були в 35 разів довші. Так чужий рядок змусив
сторінку слухати те, чого вона не просила. З іншими символами рядок міг би додати сотні потоків або параметри адреси.

Тому кожну пару перевіряють **до того**, як вона потрапить в адресу. Вираз `^[A-Z0-9]{5,20}$` читається так: `^` —
початок рядка, `[A-Z0-9]` — велика латинська літера або цифра, `{5,20}` — від 5 до 20 таких символів підряд, `$` —
кінець рядка. Символи `@`, `/`, `?` і малі літери під нього не підходять. Пара, яка не пройшла перевірки, в адресу не
йде. Метод `test` регулярного виразу повертає `true` або `false`, як у рядках «схоже на пару» й «не пара» у виводі.

## З'єднання в ефекті

Тепер з'єднання треба тримати в компоненті React. Для React відкрите з'єднання є **зовнішньою системою**, тобто
чимось поза React, що треба синхронізувати зі станом компонента. Посібник React `Synchronizing with Effects` розбирає
саме такий випадок на прикладі кімнати чату. З'єднання відкривають в ефекті, тобто у функції, яку React викликає після
того, як показав компонент на екрані. Ефект повертає функцію **прибирання**, і React викликає її, перш ніж запустити
ефект знову або коли компонент зникає. У прибиранні з'єднання закривають. Залежністю ефекту ставлять те, до чого
підключаєтесь: коли воно змінилося, старе з'єднання треба закрити й відкрити нове.

Сторінка бібліотеки показує вільні місця в кількох читальних залах. Сервер бібліотеки шле повідомлення
`{"hall":1,"free":12}`, щойно в залі змінилася кількість вільних місць. Адресу збирає окрема функція.

Файл `spa/src/lab/f3-d06/seats.ts`:

```ts
// Адреса потоку вільних місць у читальних залах і розбір одного повідомлення. Сервер шле JSON {"hall":1,"free":12}.
export type Seats = { hall: number; free: number }

// Однаковий набір зал дає однаковий рядок адреси, хоч би в якому порядку їх передали.
export function seatsUrl(halls: number[]): string {
  const sorted = [...halls].sort((a, b) => a - b)
  return `ws://127.0.0.1:8787/seats?halls=${sorted.join(',')}`
}

export function parseSeats(data: string): Seats {
  return JSON.parse(data) as Seats
}
```

Функція `seatsUrl` сортує номери зал, тому зали `[3, 1]` і `[1, 3]` дають той самий рядок
`ws://127.0.0.1:8787/seats?halls=1,3`. Номери зал мають тип `number`, тому людина не може вписати в них шматок
адреси, і перевірки, як для пар, тут не треба.

Компонент відкриває одне з'єднання на всі вибрані зали.

Файл `spa/src/lab/f3-d06/FreeSeats.tsx`:

```tsx
// Вільні місця у вибраних читальних залах наживо: одне з'єднання на весь список зал.
import { useEffect, useState } from 'react'
import { parseSeats, seatsUrl } from './seats'

export function FreeSeats({ halls }: { halls: number[] }) {
  const [free, setFree] = useState<Record<number, number>>({})
  // Рядок адреси, а не масив: новий масив з тими самими залами дає той самий рядок.
  const url = seatsUrl(halls)

  useEffect(() => {
    const ws = new WebSocket(url)
    ws.addEventListener('open', () => console.log('   подія open'))
    ws.addEventListener('message', (event) => {
      const seats = parseSeats(event.data)
      setFree((old) => ({ ...old, [seats.hall]: seats.free }))
    })
    ws.addEventListener('close', (event) => console.log(`   подія close, код ${event.code}`))
    return () => ws.close(1000, 'halls changed')
  }, [url])

  return (
    <ul>
      {Object.entries(free).map(([hall, count]) => (
        <li key={hall}>
          Зала {hall}: вільних місць {count}.{' '}
        </li>
      ))}
    </ul>
  )
}
```

Розберемо компонент.

- Під час рендеру компонент лише обчислює рядок `url`. З'єднання він не відкриває: рендер має бути чистим, тобто
  лише обчислювати розмітку, як пояснювала лекція «Чистота й дерево» у фазі 1.
- Ефект створює `WebSocket`, додає обробники подій і повертає прибирання `() => ws.close(1000, 'halls changed')`. Код
  1000 означає нормальне закриття, а причина пояснює серверу, чому клієнт пішов.
- Обробник `message` розбирає JSON і кладе кількість у стан функцією, яка отримує старий об'єкт і повертає новий. Так
  повідомлення не губляться, навіть коли кілька приходять між двома рендерами.
- Залежністю стоїть `url`. Масив `[url]` React порівнює з попереднім за кожним елементом функцією `Object.is`, а для
  рядків вона порівнює вміст.

У jsdom немає сервера, тому дослід підміняє клас `WebSocket` власним класом через `vi.stubGlobal`, функцію Vitest, яка
на час тесту замінює глобальне значення. Підмінений клас друкує, коли з'єднання створено й закрито, а тест сам
вирішує, коли «відповів сервер».

Файл `spa/src/lab/f3-d06/fake-socket.ts`:

```ts
// Підмінений WebSocket для дослідів у jsdom: справжньої мережі там немає. Кожен об'єкт друкує, коли його створили й
// закрили, а тест сам вирішує, коли «відповів сервер»: викликає serverOpen і serverSend.
export const sockets: FakeWebSocket[] = []

export class FakeWebSocket extends EventTarget {
  readyState = 0
  readonly url: string
  readonly number: number

  constructor(url: string) {
    super()
    this.url = url
    sockets.push(this)
    this.number = sockets.length
    console.log(`   з'єднання ${this.number}: створено ${url}`)
  }

  // Сервер відповів статусом 101: з'єднання відкрите.
  serverOpen() {
    this.readyState = 1
    this.dispatchEvent(new Event('open'))
  }

  // Сервер надіслав текстове повідомлення.
  serverSend(data: string) {
    this.dispatchEvent(new MessageEvent('message', { data }))
  }

  // Справжній браузер надіслав би кадр закриття і дочекався відповіді сервера. Підміна закривається одразу.
  close(code?: number, reason?: string) {
    console.log(`   з'єднання ${this.number}: close(${code}, «${reason}»)`)
    this.readyState = 3
    this.dispatchEvent(new CloseEvent('close', { code, wasClean: true }))
  }
}
```

Дослід показує компонент у режимі `StrictMode`, потім двічі показує його з новими масивами зал і нарешті прибирає
зі сторінки.

Файл `spa/src/lab/f3-d06/free-seats.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d06/free-seats.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// FreeSeats у StrictMode: скільки з'єднань відкриває ефект, коли прийшов новий масив з тими самими залами, коли
// додали залу і коли компонент зник.
import { act, render, screen } from '@testing-library/react'
import { StrictMode } from 'react'
import { test, vi } from 'vitest'
import { FakeWebSocket, sockets } from './fake-socket'
import { FreeSeats } from './FreeSeats'

test('одне з’єднання на список зал', () => {
  vi.stubGlobal('WebSocket', FakeWebSocket)
  console.log('1. перший рендер, зали [3, 1]')
  const view = render(
    <StrictMode>
      <FreeSeats halls={[3, 1]} />
    </StrictMode>,
  )
  act(() => sockets.at(-1)!.serverOpen())
  console.log('2. два повідомлення від сервера')
  act(() => sockets.at(-1)!.serverSend('{"hall":1,"free":12}'))
  act(() => sockets.at(-1)!.serverSend('{"hall":3,"free":4}'))
  console.log(`   на екрані: ${screen.getByRole('list').textContent}`)
  console.log('3. новий масив з тими самими залами [1, 3]')
  view.rerender(
    <StrictMode>
      <FreeSeats halls={[1, 3]} />
    </StrictMode>,
  )
  console.log('4. додали залу 2')
  view.rerender(
    <StrictMode>
      <FreeSeats halls={[1, 3, 2]} />
    </StrictMode>,
  )
  console.log('5. компонент зник зі сторінки')
  view.unmount()
  console.log(`усього створено з'єднань: ${sockets.length}`)
  vi.unstubAllGlobals()
})
```

```text
$ npx vitest run src/lab/f3-d06/free-seats.test.tsx --reporter=verbose --disable-console-intercept
1. перший рендер, зали [3, 1]
   з'єднання 1: створено ws://127.0.0.1:8787/seats?halls=1,3
   з'єднання 1: close(1000, «halls changed»)
   подія close, код 1000
   з'єднання 2: створено ws://127.0.0.1:8787/seats?halls=1,3
   подія open
2. два повідомлення від сервера
   на екрані: Зала 1: вільних місць 12. Зала 3: вільних місць 4.
3. новий масив з тими самими залами [1, 3]
4. додали залу 2
   з'єднання 2: close(1000, «halls changed»)
   подія close, код 1000
   з'єднання 3: створено ws://127.0.0.1:8787/seats?halls=1,2,3
5. компонент зник зі сторінки
   з'єднання 3: close(1000, «halls changed»)
   подія close, код 1000
усього створено з'єднань: 3
 ✓ src/lab/f3-d06/free-seats.test.tsx > одне з’єднання на список зал
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Розберемо вивід крок за кроком.

1. **Перший рендер.** З'єднання 1 створено й одразу закрито, а потім створено з'єднання 2. Це робота `StrictMode`:
   під час розробки React запускає кожен ефект, одразу викликає його прибирання і запускає ефект знову. Посібник
   `Synchronizing with Effects`, розділ `How to handle the Effect firing twice in development?`, пояснює навіщо: так
   помилка «забули закрити» видна одразу. Якщо прибирання закриває з'єднання, живим лишається одне з'єднання, як у
   продакшн-збірці, де ефект запускається один раз. Подія `open` прийшла лише в з'єднання 2, бо тест «відкрив» лише
   останнє з'єднання.
2. **Повідомлення.** Обидва повідомлення лягли в стан, і на екрані дві зали.
3. **Ті самі зали в новому масиві.** Компонент отримав новий масив `[1, 3]`, але рядок `url` не змінився. React
   порівняв залежності, побачив той самий рядок і ефект не перезапускав. Жодного нового з'єднання.
4. **Нова зала.** Рядок `url` змінився, тому React спершу викликав прибирання старого ефекту, тобто закрив
   з'єднання 2 кодом 1000, а потім запустив ефект з новою адресою.
5. **Компонент зник.** React викликав прибирання, і з'єднання 3 закрилося. Живих з'єднань не лишилося.

Підміна надсилає подію `close` одразу після `close()`. Справжній браузер надішле її пізніше, коли відповість сервер,
як показав дослід із Binance. Компонент на неї не чекає, і це правильно: відкривати нове з'єднання можна, не чекаючи,
поки закриється старе.

## Масив у залежностях

Що буде, якщо залежністю поставити не рядок, а масив, який компонент будує під час рендеру? Дослід нижче відрізняється
від попереднього одним місцем: компонент сортує зали в новий масив `sorted` і ставить його в залежності.

Файл `spa/src/lab/f3-d06/array-dep.test.tsx`, запуск з теки `spa`: `npx vitest run src/lab/f3-d06/array-dep.test.tsx --reporter=verbose --disable-console-intercept`:

```tsx
// @vitest-environment jsdom
// Та сама сторінка вільних місць, але залежністю ефекту стоїть масив, який компонент будує під час рендеру.
import { act, render } from '@testing-library/react'
import { useEffect, useState } from 'react'
import { test, vi } from 'vitest'
import { FakeWebSocket, sockets } from './fake-socket'
import { parseSeats } from './seats'

function FreeSeatsArrayDep({ halls }: { halls: number[] }) {
  const [free, setFree] = useState<Record<number, number>>({})
  // Новий масив на кожен рендер, навіть якщо зали ті самі.
  const sorted = [...halls].sort((a, b) => a - b)

  useEffect(() => {
    const ws = new WebSocket(`ws://127.0.0.1:8787/seats?halls=${sorted.join(',')}`)
    ws.addEventListener('message', (event) => {
      const seats = parseSeats(event.data)
      setFree((old) => ({ ...old, [seats.hall]: seats.free }))
    })
    return () => ws.close(1000, 'halls changed')
  }, [sorted])

  return <p>Вільних місць у залі 1: {free[1] ?? '—'}</p>
}

test('залежність — масив із рендеру', () => {
  vi.stubGlobal('WebSocket', FakeWebSocket)
  console.log('1. перший рендер, зали [3, 1]')
  render(<FreeSeatsArrayDep halls={[3, 1]} />)
  for (const free of [12, 11, 10]) {
    console.log(`повідомлення {"hall":1,"free":${free}} у з'єднання ${sockets.at(-1)!.number}`)
    act(() => sockets.at(-1)!.serverSend(`{"hall":1,"free":${free}}`))
  }
  console.log(`усього створено з'єднань: ${sockets.length}`)
  vi.unstubAllGlobals()
})
```

```text
$ npx vitest run src/lab/f3-d06/array-dep.test.tsx --reporter=verbose --disable-console-intercept
1. перший рендер, зали [3, 1]
   з'єднання 1: створено ws://127.0.0.1:8787/seats?halls=1,3
повідомлення {"hall":1,"free":12} у з'єднання 1
   з'єднання 1: close(1000, «halls changed»)
   з'єднання 2: створено ws://127.0.0.1:8787/seats?halls=1,3
повідомлення {"hall":1,"free":11} у з'єднання 2
   з'єднання 2: close(1000, «halls changed»)
   з'єднання 3: створено ws://127.0.0.1:8787/seats?halls=1,3
повідомлення {"hall":1,"free":10} у з'єднання 3
   з'єднання 3: close(1000, «halls changed»)
   з'єднання 4: створено ws://127.0.0.1:8787/seats?halls=1,3
усього створено з'єднань: 4
   з'єднання 4: close(1000, «halls changed»)
 ✓ src/lab/f3-d06/array-dep.test.tsx > залежність — масив із рендеру
 Test Files  1 passed (1)
      Tests  1 passed (1)
```

Кожне повідомлення дало нове з'єднання. Ланцюжок такий. Повідомлення змінює стан. Новий стан дає новий рендер. Рендер
будує новий масив `sorted`, і хоча числа в ньому ті самі, це інший об'єкт. Функція `Object.is` порівнює масиви не за
вмістом, а за тим, чи це той самий об'єкт, тому React вважає, що залежність змінилася, закриває з'єднання і відкриває
нове. Останній рядок `close` після підсумку дала бібліотека Testing Library: після тесту вона сама прибирає компонент
зі сторінки.

На справжній біржі кожне коло таке: нове з'єднання близько двох секунд відкривається, як показав дослід із Binance,
перше ж повідомлення змінює стан, і компонент перепідключається знову. Отже, ціни на екрані оновлюються раз на кілька
секунд, хоча біржа надсилає їх щосекунди, а за п'ять хвилин одна вкладка відкриває близько 150 з'єднань. Це половина
ліміту Binance у 300 нових з'єднань за п'ять хвилин з однієї адреси, і дві відкриті вкладки його вичерпають.

Посібник React `Removing Effect Dependencies`, розділ `Does some reactive value change unintentionally?`, описує
саме цю пастку для об'єктів і функцій, створених під час рендеру, і радить ставити в залежності примітивні значення,
тобто рядки й числа. Рядок адреси і є таким значенням: він однаковий, доки однаковий набір пар.

## Пастка: з'єднання без закриття

Найгірший варіант дня — відкривати з'єднання в рендері або в обробнику події й ніколи його не закривати. Тоді кожен
рендер чи кожне клацання додає ще одне живе з'єднання. Якщо людина переходить між сторінками, з'єднання старої
сторінки лишається живим, бо ніхто не викликав `close()`. Повідомлення з усіх цих з'єднань далі приходять, обробники
далі змінюють стан, а Binance рахує всі ці з'єднання у свій ліміт.

Посібник `Synchronizing with Effects`, розділ `Don't use refs to prevent Effects from firing`, попереджає й про спробу
«полагодити» подвійний запуск ефекту в `StrictMode` через `useRef`, щоб з'єднання відкривалося лише раз. Так видно
одне повідомлення «Connecting...», але закриття все одно немає: коли людина піде зі сторінки й повернеться, з'єднання
множитимуться, як і без цієї «латки». Правильний розв'язок один: прибирання, яке закриває з'єднання.

## Як перевірити самому

Усі досліди запускаються з теки `spa`.

Команди для термінала, з теки `spa`:

```bash
node src/lab/f3-d06/handshake.mjs
node src/lab/f3-d06/close-codes.mjs
node src/lab/f3-d06/binance.mjs
node src/lab/f3-d06/injection.mjs
npx vitest run src/lab/f3-d06 --reporter=verbose --disable-console-intercept
```

Перші дві команди працюють без інтернету. Третя й четверта ходять на Binance, і ціни, час і кількість повідомлень у
вашому запуску будуть інші. Остання команда запускає обидва досліди з компонентами. Прапорець
`--disable-console-intercept` просить Vitest друкувати `console.log` тестів просто в термінал, як пояснювала лекція
«Компоненти й модулі» у фазі 1.

Для сторінки `events.html` потрібні два термінали: у першому `node src/lab/f3-d06/scenario-server.mjs`, у другому
`npx vite`. Зупиняє кожен із них комбінація Ctrl+C.

## Типові хибні уявлення

**«Подія `close` покаже причину, яку я передав у `close()`».** Подія показує код і причину, які надав сервер у своєму
кадрі закриття. Наш дослідний сервер і Binance повертали код без причини, тож поле `reason` було порожнім.

**«Подія `error` пояснить, що сталося».** Вона не несе жодних подробиць, і стандарт так задумав, щоб сторінка не могла
сканувати чужу мережу. Причину видно лише людині у вкладці «Мережа». А при обриві вже відкритого з'єднання Chrome
`error` навіть не надсилає.

**«Код 1006 можна надіслати, щоб сказати про збій».** Код 1006 ніколи не стоїть у кадрі. Його ставить клієнт, коли
з'єднання закінчилося без кадру закриття, а `close(1006)` кидає `InvalidAccessError`. Для своїх причин беріть коди
4000–4999.

**«`StrictMode` відкриває два з'єднання одночасно».** Він відкриває, закриває й відкриває знову. Якщо прибирання
закриває з'єднання, живим лишається одне. Два живі з'єднання означають, що прибирання немає.

**«Ціну краще одразу перетворити на число».** Binance надсилає ціни рядками, щоб зберегти всі цифри точно. Для показу
рядок підходить як є.

**«Масив у залежностях нічим не гірший за рядок».** Масив, створений під час рендеру, щоразу новий, і ефект
перезапускається після кожного рендеру. Для з'єднання це означає нове рукостискання після кожного повідомлення.

## Як це проявиться далі

Сьогоднішній компонент після обриву з кодом 1006 так і лишається без з'єднання. Наступний день, «Стор поза React і
перепідключення», винесе з'єднання з компонента в окремий модуль, тобто **стор**, з якого компоненти читатимуть ціни
хуком `useSyncExternalStore`, і навчить відкривати з'єднання знову після обриву з дедалі довшими паузами. День після
нього, «Сотні повідомлень на секунду», покаже, що робити, коли повідомлення приходять швидше, ніж React встигає
малювати. У плані NestJS, фаза 7, з'єднання з біржею переїде на ваш сервер, а сторінка слухатиме вже його. Тому
адресу біржі й розбір її повідомлень тримайте в одному модулі: тоді заміниться лише він.

## Перевірте себе

**1. Що повертає `readyState` одразу після `new WebSocket(url)` і що буде, якщо в цю мить викликати `send`?**

<details><summary>Відповідь</summary>

`readyState` дорівнює 0, тобто `CONNECTING`: конструктор лише починає з'єднання. `send` кидає помилку
`InvalidStateError`. Надсилати можна після події `open`.

</details>

**2. Сторінка викликала `ws.close(1000, 'list changed')`, а сервер відповів кадром закриття з кодом 1000 без причини.
Що буде в полях `code` і `reason` події `close`?**

<details><summary>Відповідь</summary>

`code` дорівнює 1000, а `reason` порожній. Подія показує код і причину з кадру закриття сервера, а не те, що передала
сторінка.

</details>

**3. Чому `ws.close(1001)` кидає помилку, хоча код 1001 існує?**

<details><summary>Відповідь</summary>

Сторінка може передати лише 1000 або код з діапазону 3000–4999, інакше `close()` кидає `InvalidAccessError`. Код 1001
надсилає сам браузер, коли сторінку закривають, або сервер, коли він вимикається.

</details>

**4. Зникла мережа, і з'єднання обірвалося без кадру закриття. Що отримає сторінка в Chrome?**

<details><summary>Відповідь</summary>

Подію `close` з кодом 1006 і `wasClean` рівним `false`. У нашому запуску Chrome не надіслав події `error` при обриві
вже відкритого з'єднання. Помічає обрив браузер не завжди одразу.

</details>

**5. Чому подія `error` не каже, чи сервер відмовив, чи ім'я сервера не знайдено?**

<details><summary>Відповідь</summary>

Стандарт WebSockets забороняє давати скрипту таку інформацію. Інакше сторінка могла б перебирати адреси й порти
мережі людини й дізнаватися, які служби там працюють.

</details>

**6. Людина ввела пару `BTCUSDT@DEPTH/SOLUSDT`. Що станеться, якщо вписати її в адресу без перевірки, і який вираз
цьому заважає?**

<details><summary>Відповідь</summary>

Адреса отримає два потоки замість одного, `btcusdt@depth` і `solusdt@miniTicker`, і сторінка слухатиме важкий потік
книги заявок. Вираз `^[A-Z0-9]{5,20}$` пропускає лише великі латинські літери й цифри, тож цей рядок не пройде і в
адресу не потрапить.

</details>

**7. У компоненті `const pairs = list.map((item) => item.pair)`, а ефект відкриває з'єднання і має залежність
`[pairs]`. Список пар не змінюється. Що станеться після кожного повідомлення з ціною?**

<details><summary>Відповідь</summary>

Компонент закриє з'єднання й відкриє нове. Повідомлення змінює стан, рендер будує новий масив `pairs`, `Object.is`
вважає його іншою залежністю, і React запускає прибирання та ефект знову. Залежністю має бути рядок адреси, який не
змінюється, доки не змінився набір пар.

</details>

## Словничок лекції

| Термін | Що означає |
|---|---|
| WebSocket | з'єднання, яке лишається відкритим і через яке повідомлення ходять в обидва боки |
| опитування (polling) | спосіб отримувати новини, коли сторінка раз у раз питає сервер звичайними запитами |
| рукостискання | запит GET із заголовком `Upgrade: websocket` і відповідь 101, після яких з'єднання переходить на кадри |
| статус 101 `Switching Protocols` | відповідь сервера «перемикаю протокол»; її показує вкладка «Мережа» біля з'єднання WebSocket |
| кадр | шматок даних WebSocket із коротким заголовком: текст, закриття, ping чи pong |
| `readyState` | стан з'єднання: 0 `CONNECTING`, 1 `OPEN`, 2 `CLOSING`, 3 `CLOSED` |
| код закриття | число в кадрі закриття; сторінка може передати 1000 або 3000–4999 |
| 1000 | нормальне закриття |
| 1001 | сторона йде: сервер вимикається або сторінку закрили |
| 1006 | з'єднання закрилося без кадру закриття; цей код ставить клієнт, у кадрі його не буває |
| `wasClean` | чи обмінялися сторони кадрами закриття |
| потік (stream) | послідовність повідомлень одного виду про одну пару, наприклад `btcusdt@miniTicker` |
| комбінований потік | кілька потоків в одному з'єднанні за адресою `/stream?streams=...`; кожне повідомлення має вигляд `{ stream, data }` |
| ping і pong | службові кадри, якими сервер перевіряє, що клієнт живий; браузер відповідає на них сам |
| прибирання ефекту | функція, яку повертає ефект; React викликає її перед повторним запуском ефекту й коли компонент зникає |
| сканування портів | перебирання адрес і портів, щоб дізнатися, які служби працюють у мережі |

## Що читати далі

- [Розбір читання до цього дня](../reading/f3-d06-reading.md): що саме написано на сторінках React, MDN, Binance,
  Kraken і в стандартах.
- `WebSocketStream` на MDN: новіший інтерфейс, який уміє притримувати повідомлення, коли сторінка не встигає їх
  обробляти. Його підтримують не всі браузери, і в плані його немає.
- RFC 6455, розділ 5 «Data Framing»: як будуються кадри, якщо хочеться розібрати `ws-server.mjs` до байта.

---

Лекцію написано для цього плану. Вона спирається на документацію React 19.3, сторінки MDN про `WebSocket` і
`CloseEvent`, стандарт WebSockets WHATWG, RFC 6455, документацію Binance Spot API і Kraken та на власні запуски,
описані поруч із кожним результатом. Тексти переказано своїми словами, а права на них належать їхнім авторам.
