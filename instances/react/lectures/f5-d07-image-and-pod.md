# Лекція. Фаза 5, день 7. Образ і под на своєму комп'ютері

Учора застосунок навчився правильно віддаватися з хостингу. Сьогодні він переїжджає туди, де житиме разом з бекендом
планів NestJS і Next.js, — у кластер Kubernetes. Кластер не запускає теку `dist`: він запускає образи. Ви запакуєте
застосунок в образ Docker разом з nginx і його правилами, запустите контейнер у себе, а потім два поди в маленькому
кластері k3d на своєму комп'ютері. Тут усе зламане лагодиться за хвилину і нічого не коштує, а завтра ті самі файли
поїдуть на сервер. Читання займе близько 45 хвилин у двох частинах.

Числа й вивід у лекції отримано на Docker Engine 29.10.1, k3d 5.9.0 з k3s 1.35.5, kubectl 1.37.0, nginx 1.30.9 з
образу `nginx:stable-alpine` і Node 26.15.0 з образу `node:lts-alpine`. Зверніть увагу: у назві тегу `lts-alpine`
номера версії немає. У нашому запуску він дав Node 26, тобто ту саму гілку, з якою ви працюєте локально. Такий тег
називають плаваючим: сьогодні він означає одну версію, завтра іншу; про це нижче.

Застосунок дослідів — полиця бібліотеки: маленький окремий проєкт Vite з тим самим `package.json`, `tsconfig` і
скриптом `build`, що й ваш `spa`. Окремий він тому, що в нашій дослідній теці `spa` лежать файли попередніх днів, які
навмисно показують помилки типів, і `npm run build` у ній падає на `tsc -b`, як показав день 63. У вашому `spa` збірка
має бути зеленою, і той самий Dockerfile запакує його.

Практика дня — ваш `spa`. У заготовці Dockerfile з одним етапом і `vite preview` замість nginx, `nginx.conf` з одним
правилом на все, `.dockerignore` лише з `node_modules`, а Deployment з однією копією, тегом `latest` і без перевірки
готовності. Ви все це виправите, напишете функцію, яка перетворює розмір з виводу Docker на мегабайти, і запишете в
журнал розмір свого образу.

**Після лекції ви зможете пояснити:**

- що таке образ, шар і контейнер і чому порядок інструкцій Dockerfile важить;
- навіщо збірка у два етапи і що потрапляє у фінальний образ;
- що робить кожен рядок `nginx.conf` для SPA і чому зниклий чанк має отримувати 404;
- що таке под, Deployment, ReplicaSet і Service і як вони знаходять одне одного за мітками;
- навіщо перевірка готовності і що означає `READY 1/1`;
- чому тег `latest` у Kubernetes ламає запуск локального образу.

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
| 1 | Образ | Dockerfile, шари і кеш; два етапи; `.dockerignore`; `nginx.conf`; збірка, розмір, запуск контейнера, `curl -I`; збірка під дві архітектури | 25 хвилин | зібрати образ SPA з nginx і перевірити його заголовки |
| 2 | Под у кластері | кластер k3d; под, Deployment, ReplicaSet, Service; імпорт образу і `kubectl apply`; перевірка готовності; заміна пода; пастка `latest`; запитання за всю лекцію | 20 хвилин | запустити два поди зі своїм образом і пояснити, що робить кожен маніфест |

## Частина 1 з 2. Образ

## Образ, шар, контейнер

Уявіть набір для приготування страви: усі продукти вже відміряні й запаковані, а зверху лежить картка «що робити».
Такий набір можна віддати будь-кому, і в будь-якій кухні страва вийде однаковою. Образ Docker — такий набір для
програми: запакована файлова система з усім потрібним, від операційної системи до ваших файлів, і команда, якою
програму запускати. Контейнер — запущений образ, ізольований від решти системи процес зі своєю файловою системою.
Готові образи лежать у реєстрі образів, тобто на сервері, звідки Docker їх качає; найбільший загальнодоступний реєстр
— Docker Hub, і саме з нього приходять офіційні образи `node` і `nginx`.

Образ збирають за рецептом — файлом `Dockerfile`. Кожна його інструкція змінює файлову систему і дає шар, знімок цієї
зміни. Docker зберігає шари і, коли збирає образ удруге, бере з кешу кожен шар, перед яким нічого не змінилося.

Рецепт для SPA дає план дня:

Файл `spa/src/lab/f5-d07/shelf/Dockerfile`, збірка з теки `shelf`: `docker build -t spa:0.1.0 .`:

```dockerfile
FROM --platform=$BUILDPLATFORM node:lts-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:stable-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
```

Рядок за рядком. `FROM … AS build` починає етап з офіційного образу Node і називає його `build`.
`--platform=$BUILDPLATFORM` каже виконувати цей етап на архітектурі вашої машини навіть тоді, коли фінальний образ
потрібен для іншої; результат етапу — статичні файли, однакові для будь-якого процесора. `WORKDIR /app` — тека
всередині образу, де виконуються наступні команди. Перший `COPY` бере лише `package.json` і `package-lock.json`, а
`RUN npm ci` ставить за ними залежності. `COPY . .` копіює решту проєкту, `RUN npm run build` збирає `dist`. Другий
`FROM` починає новий, чистий етап з nginx. `COPY nginx.conf …` кладе ваш конфіг на місце стандартного, а `COPY
--from=build /app/dist …` бере з першого етапу лише теку `dist`. Node, `node_modules` і вихідний код лишаються в
першому етапі, і у фінальний образ не потрапляють. Документація Docker, сторінка `Multi-stage builds`, описує це так:
можна вибірково скопіювати результати з одного етапу в інший, залишивши позаду все непотрібне.

## Порядок інструкцій і кеш

Чому спершу копіюють лише два файли залежностей? Загадка теорії дня збирає маленький проєкт двома Dockerfile. Коли
`COPY . .` стоїть перед `npm ci`, зміна одного рядка в `src` робить заново `COPY . .`, `npm ci` і збірку: шар
копіювання змінився, і всі кроки після нього виконуються знову. Коли спершу копіюють лише `package.json` і
`package-lock.json`, `npm ci` іде з кешу, доки ці два файли ті самі. На справжньому проєкті `npm ci` — це хвилини і
сотні мегабайтів з мережі, тож різниця відчутна на кожній правці коду.

Поруч з Dockerfile лежить `.dockerignore`:

Файл `spa/src/lab/f5-d07/shelf/.dockerignore`:

```text
node_modules
dist
.git
.env*
```

Коли ви запускаєте `docker build … .`, крапка означає контекст збірки: усі файли поточної теки. Docker передає їх
збирачу цілком, ще до першої інструкції. Документація Docker, сторінка `Build context`, розділ `.dockerignore files`,
каже, що цей файл виключає теки й файли з контексту. Без нього `COPY . .` поклав би у збірку ваш `node_modules`,
зібраний для вашої системи, поверх того, що поставив `npm ci`, а заразом і `.env` з секретами. Блок теорії «Контекст
збірки без .dockerignore» показує контекст на 31,47 МБ без файла і на 221 байт з ним.

## Конфіг nginx

nginx — вебсервер, який у фінальному образі віддає файли з `dist`. Його поведінку задає `nginx.conf` з плану дня:

Файл `spa/src/lab/f5-d07/shelf/nginx.conf`:

```nginx
server {
  listen 80;
  root /usr/share/nginx/html;

  location /assets/ {
    add_header Cache-Control "public, max-age=31536000, immutable";
    try_files $uri =404;
  }
  location ~ \.map$ {
    return 404;
  }
  location / {
    add_header Cache-Control "no-cache";
    try_files $uri /index.html;
  }
}
```

`listen 80` — порт усередині контейнера. `root` — тека, звідки брати файли. Далі три блоки `location`, кожен для своїх
адрес. Як nginx вибирає блок, описує документація модуля `ngx_http_core_module`, директива `location`: спершу він
знаходить найдовший збіг серед звичайних префіксів, як `/assets/` і `/`, і запам'ятовує його; потім перевіряє
регулярні вирази, як `~ \.map$`, по черзі, і перший збіг перемагає. Тому запит `/assets/index-We3fmAcV.js.map`
потрапляє в блок карт коду, хоч і починається з `/assets/`.

- Блок `/assets/` — файли з хешем в імені: кеш на рік, а відсутній файл — 404. Директива `try_files` перевіряє файли
  по черзі, а останній параметр каже, що робити, коли нічого не знайдено: тут повернути код 404.
- Блок `\.map$` не віддає карти коду, як учили вчора.
- Блок `/` — усе інше: `index.html` з `no-cache`, а адреса, якої немає серед файлів, як `/items/2`, отримує
  `index.html`. Це правило SPA.

Чому зниклий файл з `assets/` не може отримувати `index.html`, показує блок теорії «Зниклий чанк і правило SPA»: з
одним правилом на все стара вкладка просить старий чанк і отримує HTML з кодом 200, а не 404. Блок «add_header у
location» показує ще одну пастку nginx: якщо в блоці `location` є хоч одна власна `add_header`, заголовки з рівня
`server` у ньому зникають.

## Збірка, розмір і запуск

Полиця — окремий проєкт з тими самими файлами, що в шаблоні Vite, і двома маршрутами: полиця і сторінка книжки
`/items/:id`, яку React Router вантажить ліниво. Файли `tsconfig.json`, `tsconfig.app.json` і `tsconfig.node.json` —
такі, як їх створює шаблон Vite, а решта проєкту ось:

Файл `spa/src/lab/f5-d07/shelf/package.json`:

```json
{
  "name": "shelf",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc -b && vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^19.3.1",
    "react-dom": "^19.3.1",
    "react-router": "^8.5.3"
  },
  "devDependencies": {
    "@types/node": "^24.19.2",
    "@types/react": "^19.3.0",
    "@types/react-dom": "^19.3.0",
    "@vitejs/plugin-react": "^6.1.2",
    "typescript": "~6.0.3",
    "vite": "^8.3.6"
  }
}
```

Файл `spa/src/lab/f5-d07/shelf/vite.config.ts`:

```ts
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({ plugins: [react()], build: { sourcemap: "hidden" } });
```

Файл `spa/src/lab/f5-d07/shelf/index.html`:

```html
<!doctype html>
<html lang="uk">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Полиця</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

Файл `spa/src/lab/f5-d07/shelf/src/books.ts`:

```ts
// Книжки полиці.
export const BOOKS = [
  { id: 1, title: "Кобзар" },
  { id: 2, title: "Тигролови" },
  { id: 3, title: "Місто" },
];
```

Файл `spa/src/lab/f5-d07/shelf/src/Shelf.tsx`:

```tsx
// Головна: список книжок з посиланнями на сторінку книжки.
import { Link } from "react-router";
import { BOOKS } from "./books";

export function Shelf() {
  return (
    <main>
      <h1>Полиця</h1>
      <ul>{BOOKS.map((b) => <li key={b.id}><Link to={`/items/${b.id}`}>{b.title}</Link></li>)}</ul>
    </main>
  );
}
```

Файл `spa/src/lab/f5-d07/shelf/src/Item.tsx`:

```tsx
// Сторінка книжки — окремий чанк, вантажиться ліниво.
import { Link, useParams } from "react-router";
import { BOOKS } from "./books";

export function Item() {
  const { id } = useParams();
  const book = BOOKS.find((b) => b.id === Number(id));
  return <main><h1>{book ? book.title : "Немає такої книжки"}</h1><Link to="/">До полиці</Link></main>;
}
```

Файл `spa/src/lab/f5-d07/shelf/src/routes.tsx`:

```tsx
// Маршрути: полиця і лінива сторінка книжки /items/:id.
import type { RouteObject } from "react-router";
import { Shelf } from "./Shelf";

export const routes: RouteObject[] = [
  { path: "/", Component: Shelf },
  { path: "/items/:id", lazy: () => import("./Item").then((m) => ({ Component: m.Item })), HydrateFallback: () => <p>Завантаження…</p> },
];
```

Файл `spa/src/lab/f5-d07/shelf/src/main.tsx`:

```tsx
// Вхід застосунку полиці.
import { createRoot } from "react-dom/client";
import { createBrowserRouter, RouterProvider } from "react-router";
import { routes } from "./routes";

createRoot(document.getElementById("root")!).render(<RouterProvider router={createBrowserRouter(routes)} />);
```

Збираємо образ з тегом `spa:0.1.0`. Тег — це ім'я версії образу після двокрапки. Вивід нижче скорочено: Docker друкує
ще рядки про завантаження шарів і час кожного кроку, а тут лишено назви кроків і звіт Vite.

```text
$ docker build -t spa:0.1.0 .
[build 1/6] FROM docker.io/library/node:lts-alpine@sha256:86e5f875d14818ce8131f24a3e8936c20694140045b8
[stage-1 1/3] FROM docker.io/library/nginx:stable-alpine@sha256:f0727776f9401cbf050049551a438f4a5343b007
[stage-1 2/3] COPY nginx.conf /etc/nginx/conf.d/default.conf
[build 2/6] WORKDIR /app
[build 3/6] COPY package.json package-lock.json ./
[build 4/6] RUN npm ci
[build 5/6] COPY . .
[build 6/6] RUN npm run build
dist/index.html                  0.32 kB │ gzip:   0.24 kB
dist/assets/Item-CMdFC8zj.js     0.30 kB │ gzip:   0.26 kB │ map:     0.97 kB
dist/assets/index-We3fmAcV.js  317.22 kB │ gzip: 100.35 kB │ map: 1,621.96 kB
[stage-1 3/3] COPY --from=build /app/dist /usr/share/nginx/html
тривалість: 0m29.108s
```

Перша збірка зайняла 29 секунд, більшість з них — завантаження базових образів Node і nginx; `npm ci` іде 4,7 с,
збірка 3,0 с. Повторна збірка того самого коду через два дні взяла всі кроки з кешу і зайняла 1,5 секунди. Розмір
показує `docker image ls`:

```text
$ docker image ls spa
IMAGE       ID             DISK USAGE   CONTENT SIZE   EXTRA
spa:0.1.0   caee5c1ba7de        104MB           29MB        
```

Колонка ID у вас буде іншою: у нашому повторному запуску вона теж змінилася, а обидва розміри лишилися ті самі.
Docker 29 показує дві колонки. CONTENT SIZE — 29 МБ: стільки займає стиснений образ у реєстрі, і стільки качатиме
кластер. DISK USAGE — 104 МБ: стільки він займає на вашому диску в розпакованому вигляді разом зі стисненими шарами.
План просить «десятки мегабайтів» — це перша колонка. Для порівняння, сам базовий образ `node:lts-alpine`, ще без
`node_modules` і коду, займає 63,4 МБ у реєстрі і 252 МБ на диску: образ з одним етапом був би більшим за нього.

Тепер змінимо одну книжку в `src/books.ts` і зберемо образ ще раз:

```text
$ docker build -t spa:0.1.1 .
[build 1/6] FROM docker.io/library/node:lts-alpine — базовий образ
[build 2/6] WORKDIR /app — з кешу
[build 3/6] COPY package.json package-lock.json ./ — з кешу
[build 4/6] RUN npm ci — з кешу
[build 5/6] COPY . . — виконано
[build 6/6] RUN npm run build — виконано
[stage-1 1/3] FROM docker.io/library/nginx:stable-alpine — базовий образ
[stage-1 2/3] COPY nginx.conf /etc/nginx/conf.d/default.conf — з кешу
[stage-1 3/3] COPY --from=build /app/dist /usr/share/nginx/html — виконано
```

Кроки до `npm ci` включно взято з кешу, заново пішли лише `COPY . .`, збірка і копіювання `dist`. Саме для цього
`package.json` копіюють окремо. Після досліду ми повернули `books.ts` і прибрали образ `spa:0.1.1`.

Запускаємо контейнер і перевіряємо заголовки:

```text
$ docker run --rm -p 8080:80 spa:0.1.0
$ curl -sI http://localhost:8080/items/2
HTTP/1.1 200 OK
Content-Type: text/html
Cache-Control: no-cache
$ curl -sI http://localhost:8080/assets/index-We3fmAcV.js
HTTP/1.1 200 OK
Content-Type: application/javascript
Cache-Control: public, max-age=31536000, immutable
$ curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8080/assets/index-We3fmAcV.js.map
404
$ curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8080/assets/index-old.js
404
```

Прапорець `-p 8080:80` прокидає порт 8080 вашої машини на порт 80 контейнера, `--rm` прибирає контейнер після зупинки.
Маршрут `/items/2` отримав `index.html` з `no-cache`, чанк — `immutable`, карта коду і неіснуючий чанк — 404. Ті самі
правила, що вчора давала модель хостингу, тепер у вашому образі.

## Образ для двох архітектур

Сервер завтра може мати процесор ARM, як безкоштовні машини Oracle A1, а ваш комп'ютер — x86. ARM і x86 — дві
архітектури процесорів, тобто два різні набори машинних команд: програма, зібрана для однієї, на іншій без емуляції не
запуститься. Емуляція — це коли процесор однієї архітектури покроково імітує команди іншої, у багато разів повільніше.
У назвах платформ Docker x86 зветься `amd64`, а ARM — `arm64`. Образ для обох збирають одним запуском:

```text
$ docker buildx build --platform linux/amd64,linux/arm64 -t spa:multi .
[linux/amd64 stage-1 1/3] FROM docker.io/library/nginx:stable-alpine
[linux/amd64 build 1/6] FROM docker.io/library/node:lts-alpine
[linux/amd64 build 3/6] COPY package.json package-lock.json ./
[linux/amd64 build 4/6] RUN npm ci
[linux/amd64 build 5/6] COPY . .
[linux/amd64 build 2/6] WORKDIR /app
[linux/amd64 build 6/6] RUN npm run build
[linux/amd64 stage-1 2/3] COPY nginx.conf /etc/nginx/conf.d/default.conf
[linux/amd64 stage-1 3/3] COPY --from=build /app/dist /usr/share/nginx/html
[linux/arm64 stage-1 1/3] FROM docker.io/library/nginx:stable-alpine
[linux/arm64 stage-1 2/3] COPY nginx.conf /etc/nginx/conf.d/default.conf
[linux/arm64 stage-1 3/3] COPY --from=build /app/dist /usr/share/nginx/html
exporting manifest list sha256:815a4c1f6bd0ac693c88581a7c46a7ee161033d958e9e1245efde497f179b164 0.0s done
naming to docker.io/library/spa:multi
naming to docker.io/library/spa:multi done
real	0m6.984s
```

```text
$ docker image ls --tree spa:multi
IMAGE                ID             DISK USAGE   CONTENT SIZE   EXTRA
spa:multi            815a4c1f6bd0        133MB         58.2MB        
├─ linux/amd64       41d0aa053450        104MB           29MB        
└─ linux/arm64       56656eb96a50       29.2MB         29.2MB        
```

Збірка вдалася за 7 секунд, а повторна, коли всі кроки вже в кеші, — за секунду, з тими самими розмірами. Етап `build`
пройшов лише для `linux/amd64`, бо `--platform=$BUILDPLATFORM` прив'язує його до вашої машини, і до того ж узятий з
кешу першої збірки; для `linux/arm64` збирався лише етап nginx, у якому немає жодного `RUN`, тож емуляція чужого
процесора не знадобилася. Команда `docker image ls --tree` показує один образ з двома платформами.

Важлива відмінність від плану. План радить спершу `docker buildx create --use`, бо збирач за замовчуванням не вмів
кілька платформ. Документація Docker, сторінка `Multi-platform builds`, розділ `Prerequisites`, каже, що Docker Engine
29 і новіші за замовчуванням використовують сховище образів containerd, яке підтримує такі образи без додаткових
налаштувань. containerd — програма, яка всередині Docker зберігає образи й запускає контейнери. У нашому Docker
29.10.1 так і сталося. Якщо ваш Docker старіший або оновлювався зі старої версії і зберіг класичне сховище, команда з
плану знадобиться. Збирач `docker-container`, який вона створює, лишає результат у своєму кеші, а не серед ваших
образів, тож перевіряють лише, що збірка проходить.

## Що винести з частини 1

- Образ — запакована файлова система з командою запуску; кожна інструкція Dockerfile дає шар, і Docker бере шар з
  кешу, доки все до нього не змінилося.
- Спершу `package.json` і `package-lock.json`, потім `npm ci`, потім код: тоді правка коду не перевстановлює
  залежності.
- Два етапи: Node збирає `dist`, у фінальний образ іде лише nginx і `dist`. Наш образ — 29 МБ у реєстрі.
- `.dockerignore` прибирає з контексту збірки `node_modules`, `dist`, `.git`, `.env*`.
- У `nginx.conf` три блоки: `/assets/` з кешем на рік і чесним 404, `.map` — 404, `/` — `no-cache` і правило SPA.

## Зупинка після частини 1: перевірте себе

**1. Чому у Dockerfile `COPY package.json package-lock.json ./` стоїть окремо від `COPY . .`?**

<details><summary>Відповідь</summary>

Щоб шар з `npm ci` залежав лише від цих двох файлів. Тоді правка коду змінює лише шари після `COPY . .`, а залежності
беруться з кешу.

</details>

**2. Що потрапляє у фінальний образ з першого етапу?**

<details><summary>Відповідь</summary>

Лише тека `dist`, яку копіює `COPY --from=build`. Node, `node_modules` і вихідний код лишаються в етапі `build`.

</details>

**3. Що віддасть nginx на запит `/assets/index-Old999.js`, якого немає, і чому так треба?**

<details><summary>Відповідь</summary>

404, бо блок `/assets/` має `try_files $uri =404`. Інакше правило SPA віддало б `index.html`, і стара вкладка отримала
б HTML замість JavaScript.

</details>

## Частина 2 з 2. Под у кластері

З першої частини тут потрібні три речі. Образ `spa:0.1.0` зібрано, і він важить 29 МБ у стисненому вигляді. Усередині
працює nginx на порту 80 з правилами кешу і правилом SPA. Тег образу — версія, а не `latest`.

## Кластер на своєму комп'ютері

Kubernetes — система, яка запускає контейнери на кількох машинах і стежить, щоб працювало стільки копій, скільки ви
описали. Ви не кажете «запусти контейнер», ви описуєте бажаний стан у маніфесті, файлі YAML, і Kubernetes сам доводить
до нього кластер. Машини кластера звуться вузлами, англійською node.

k3d запускає справжній кластер k3s, легкий дистрибутив Kubernetes, у контейнерах Docker на вашому комп'ютері. Той
самий k3s завтра стоятиме на сервері, тож у маніфестах зміниться лише те, звідки кластер бере образ.

```text
$ k3d cluster create learn
INFO All agents already running.                  
INFO Starting helpers...                          
INFO Starting node 'k3d-learn-serverlb'           
INFO Injecting records for hostAliases (incl. host.k3d.internal) and for 2 network members into CoreDNS configmap... 
INFO Cluster 'learn' created successfully!        
INFO You can now use it like this:                
```

```text
$ kubectl get nodes
NAME                 STATUS   ROLES           AGE   VERSION
k3d-learn-server-0   Ready    control-plane   12s   v1.35.5+k3s1
```

`kubectl` — програма, якою ви говорите з кластером: надсилаєте маніфести і читаєте стан. Вузол один, і його роль
`control-plane` означає, що на ньому працює й керівна частина кластера, яка приймає маніфести і вирішує, де запускати
поди. CoreDNS з виводу `k3d` — служба імен усередині кластера: завдяки їй под знаходить Service за ім'ям.

Одна деталь саме нашого запуску. `k3d cluster create` за замовчуванням дописує кластер у ваш файл налаштувань
`kubectl`, `~/.kube/config`, і робить його поточним. Ми створювали кластер з прапорцями
`--kubeconfig-update-default=false` і `--kubeconfig-switch-context=false` і брали налаштування з окремого файла через
`k3d kubeconfig get learn`, бо на нашому комп'ютері поточним лишається інший кластер. Документація k3d, сторінка
`Handling Kubeconfigs`, описує обидва способи. У вас команда з плану без прапорців зробить `learn` поточним, і далі
все працює як написано.

Вивід створення кластера ми повторили через два дні на свіжому кластері з іншим іменем, `learn65`: рядки ті самі,
змінилося лише ім'я в назвах вузлів. На ньому ж повторено все, що нижче в цій частині.

Образ лежить серед образів вашого Docker, а кластер має власне сховище образів усередині своїх контейнерів. Реєстру
поки немає, тож образ кладуть у кластер напряму:

```text
$ k3d image import spa:0.1.0 -c learn
INFO Removing k3d-tools node...                   
INFO Successfully imported image(s)               
INFO Successfully imported 1 image(s) into 1 cluster(s) 
```

## Под, Deployment, Service

Под — найменша одиниця, яку запускає Kubernetes: один або кілька контейнерів зі спільною мережею. Поди смертні: вузол
перезапустився, контейнер упав — под зник. Тому поди руками не створюють. Deployment описує, які поди тримати і
скільки:

Файл `spa/src/lab/f5-d07/shelf/k8s/deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: spa
  namespace: app
spec:
  replicas: 2
  selector:
    matchLabels:
      app: spa
  template:
    metadata:
      labels:
        app: spa
    spec:
      containers:
        - name: spa
          image: spa:0.1.0
          ports:
            - containerPort: 80
          readinessProbe:
            httpGet:
              path: /
              port: 80
          resources:
            requests:
              cpu: 10m
              memory: 32Mi
            limits:
              memory: 64Mi
```

План дня пояснює кожне поле, тут коротко. `replicas: 2` — дві копії. `selector.matchLabels` — за якою міткою
Deployment впізнає свої поди, а `template.metadata.labels` ставить цю мітку кожному новому поду; ці мітки мусять
збігатися, і блок теорії «Мітки, що не збігаються» показує, що сервер Kubernetes відмовляється прийняти Deployment, де
вони різні. `readinessProbe` — перевірка готовності: Kubernetes сам робить `GET /` у под і шле трафік лише після
успішної відповіді. `resources` — скільки процесора і пам'яті резервувати і де стеля пам'яті.

Сам Deployment подів не створює. Він створює ReplicaSet, об'єкт, який тримає задану кількість однакових подів, і при
кожній новій версії шаблону створює новий ReplicaSet. Це знадобиться в день 67, коли буде нова версія і відкат.

Поди приходять і йдуть, і в кожного своя адреса. Service дає їм одне стабільне ім'я і адресу всередині кластера і
розподіляє запити між подами з потрібною міткою:

Файл `spa/src/lab/f5-d07/shelf/k8s/service.yaml`:

```yaml
apiVersion: v1
kind: Service
metadata:
  name: spa
  namespace: app
spec:
  selector:
    app: spa
  ports:
    - port: 80
      targetPort: 80
```

Простір імен, англійською namespace, — окрема «тека» кластера. Застосунки всіх трьох
планів, React, NestJS і Next.js, живуть в одному просторі `app`.

```text
$ kubectl create namespace app
namespace/app created
$ kubectl apply -f k8s/
deployment.apps/spa created
service/spa created
$ kubectl -n app rollout status deployment/spa
Waiting for deployment "spa" rollout to finish: 0 out of 2 new replicas have been updated...
Waiting for deployment "spa" rollout to finish: 0 of 2 updated replicas are available...
Waiting for deployment "spa" rollout to finish: 1 of 2 updated replicas are available...
deployment "spa" successfully rolled out
$ kubectl -n app get pods
NAME                   READY   STATUS    RESTARTS   AGE
spa-74d744d858-2zwlx   1/1     Running   0          3s
spa-74d744d858-pxvvj   1/1     Running   0          3s
```

Команда `kubectl apply -f k8s/` надіслала обидва файли теки, а `kubectl rollout status` чекала, доки Deployment дійде
до двох готових подів. Обидва поди `Running` з `READY 1/1`: контейнер працює і пройшов перевірку готовності. Різницю
між цими двома станами показує блок теорії «Под Running, але не готовий»: з перевіркою на не тому порту под `Running`,
але `READY 0/1`, і Service на нього трафік не шле.

## Подивитися і зламати

Service живе всередині кластера, і з вашої машини до нього не достукатися. `kubectl port-forward` прокидає порт вашої
машини на Service, поки команда працює:

```text
$ kubectl -n app port-forward svc/spa 8081:80
Forwarding from 127.0.0.1:8081 -> 80
Forwarding from [::1]:8081 -> 80
$ curl -sI http://localhost:8081/items/2
HTTP/1.1 200 OK
Cache-Control: no-cache
```

Тепер видалимо один под руками, як видалив би його збій вузла:

```text
$ kubectl -n app delete pod/spa-74d744d858-2zwlx
pod "spa-74d744d858-2zwlx" deleted from app namespace
$ kubectl -n app get pods
NAME                   READY   STATUS    RESTARTS   AGE
spa-74d744d858-pvvkb   1/1     Running   0          1s
spa-74d744d858-pxvvj   1/1     Running   0          20s
$ kubectl -n app get pods   # через 4 секунди
NAME                   READY   STATUS    RESTARTS   AGE
spa-74d744d858-pvvkb   1/1     Running   0          6s
spa-74d744d858-pxvvj   1/1     Running   0          25s
```

Под `…-2zwlx` зник, а на його місці вже працює `…-pvvkb`: ReplicaSet побачив, що подів один замість двох, і створив
новий. План чекає цього «за кілька секунд»; у нашому кластері заміна вже була `Running`, коли команда `delete`
повернула керування. У повторному запуску заміна в ту мить ще мала стан `ContainerCreating`, `0/1`, а через 4 секунди
була `Running`. Імена подів щоразу інші: їх кінець Kubernetes вибирає випадково.

## Пастка: тег `latest`

План дня попереджає про тег `latest`. Перевіримо. Позначимо той самий образ тегом `spa:latest`, покладемо його в
кластер так само, як `spa:0.1.0`, і створимо Deployment з ним:

```text
$ kubectl -n app create deployment spa-latest --image=spa:latest
deployment.apps/spa-latest created
$ kubectl -n app get pods -l app=spa-latest
NAME                          READY   STATUS             RESTARTS   AGE
spa-latest-6d465f8f5b-z9p4v   0/1     ImagePullBackOff   0          15s
$ kubectl -n app get deployment spa-latest -o jsonpath={..imagePullPolicy}
Always
$ kubectl -n app describe pod -l app=spa-latest | grep -E "Failed|Back-off"
Normal   BackOff    14s               kubelet            spec.containers{spa}: Back-off pulling image "spa:latest"
Warning  Failed     14s               kubelet            spec.containers{spa}: Error: ImagePullBackOff
Warning  Failed     1s (x2 over 14s)  kubelet            spec.containers{spa}: Failed to pull image "spa:latest": failed to pull and unpack image "docker.io/library/spa:latest": failed to resolve reference "docker.io/lib
Warning  Failed     1s (x2 over 14s)  kubelet            spec.containers{spa}: Error: ErrImagePull
```

Образ лежить у кластері, а под однаково не стартує: `ImagePullBackOff`, і в подіях — спроба завантажити
`docker.io/library/spa:latest` з Docker Hub. `ImagePullBackOff` означає, що спроби завантажити образ провалились і
кластер робить між ними дедалі довші паузи. Події пише kubelet — програма на кожному вузлі, яка запускає контейнери
подів. `-o jsonpath={..imagePullPolicy}` просить `kubectl` надрукувати з опису об'єкта лише поле `imagePullPolicy`,
де б воно не лежало. Пояснення дає документація Kubernetes, сторінка `Configuration Best
Practices`, розділ `Container Images`: коли поле `imagePullPolicy` не задано, а тег `latest` або його немає зовсім,
Kubernetes ставить `imagePullPolicy: Always` і щоразу питає реєстр. Для тегу-версії він ставить `IfNotPresent` і бере
образ, що вже є на вузлі. На сервері `latest` ще й не каже, яка версія зараз працює і на що відкочуватися. Тег —
завжди версія: `0.1.0`, `0.2.0` або хеш коміту. Після досліду ми видалили Deployment `spa-latest` і тег `spa:latest`.

Ще одне спостереження з повторного запуску. У кластері `learn`, який після дня 66 уже тягнув той самий образ з
місцевого реєстру, ми ще раз імпортували `spa:0.1.0` командою `k3d image import` і застосували маніфести цього дня.
Поди отримали `ImagePullBackOff`: kubelet пішов по `docker.io/library/spa:0.1.0` на Docker Hub, хоча образ лежав у
сховищі вузла, і перезапуск кластера не допоміг. На свіжому кластері ті самі команди дали два готові поди. Причину ми
не встановили. Практичний висновок: якщо ви повертаєтеся до цього дня після дня 66, беріть образ з реєстру, як
навчить день 66, або створіть для досліду окремий кластер.

Наприкінці дня кластер зупиняють командою `k3d cluster stop learn`: він не займає пам'ять, поки ви не вчитеся, і
завтра запускається командою `k3d cluster start learn` з усім, що в ньому було.

## Журнал

План дня просить записати розмір образу. Для полиці рядок був би такий: `spa:0.1.0`, у реєстрі 29 МБ, на диску 104 МБ.
У практиці ви перепишете обидві колонки свого образу в `journal.ts`, а функція `parseSize` перетворить їх на
мегабайти.

## Що виконалося де

| Що | Коли й де | Що з цього видно |
|---|---|---|
| етап `build` | у Docker на вашій машині, під час `docker build` | `npm ci` і `npm run build`; з кешу, доки шари до нього ті самі |
| етап nginx | там само | у фінальний образ іде лише `dist` і `nginx.conf` |
| `nginx.conf` | у контейнері, на кожен запит | `Cache-Control` і 404 для зниклих чанків і карт коду |
| `k3d image import` | на вашій машині, один раз на образ | образ з'являється у сховищі вузлів кластера |
| Deployment і ReplicaSet | у кластері, постійно | дві копії; зниклий под замінюється новим |
| `readinessProbe` | у кластері, кожні кілька секунд для кожного пода | `READY 1/1` і трафік через Service |
| `port-forward` | на вашій машині, поки працює команда | доступ до Service з браузера |

## Файли дослідів

Усі файли лекції лежать у теці `spa/src/lab/f5-d07/`. Тека `shelf` — окремий проєкт полиці з `package.json`,
`package-lock.json`, `tsconfig`, `vite.config.ts`, `index.html` і кодом у `src/`, а поруч `Dockerfile`,
`.dockerignore`, `nginx.conf` і маніфести в `k8s/`. Тека `docs` — приклад з розбору читання. Образ ми збирали в теці
`shelf`.

## Як перевірити самому

Команди для термінала, з теки `spa`:

```bash
cd src/lab/f5-d07/shelf
docker build -t spa:0.1.0 .
docker image ls spa
docker run --rm -p 8080:80 spa:0.1.0
curl -sI http://localhost:8080/items/2
docker buildx build --platform linux/amd64,linux/arm64 -t spa:multi .
k3d cluster create learn
k3d image import spa:0.1.0 -c learn
kubectl create namespace app
kubectl apply -f k8s/
kubectl -n app get pods -w
kubectl -n app port-forward svc/spa 8081:80
k3d cluster stop learn
```

Контейнер і `port-forward` працюють, поки ви їх не зупините клавішами Ctrl+C, тож `curl` запускайте в другому
терміналі. Команда `kubectl -n app get pods -w` стежить за подами наживо; у другому терміналі видаліть один под
командою `kubectl -n app delete pod <ім'я>` і дивіться, як з'являється заміна. Досліди теорії з Kubernetes працюють,
поки кластер `learn` запущено.

## Типові хибні уявлення

**«Шари — це внутрішня кухня Docker, порядок інструкцій не важить».** Порядок вирішує, що Docker візьме з кешу. `COPY
. .` перед `npm ci` перевстановлює залежності після кожної правки коду.

**«`npm ci` однаково все поставить, `.dockerignore` не потрібен».** Без нього ваш `node_modules` і `.env` їдуть у
контекст збірки, а `COPY . .` кладе їх в образ.

**«Одного правила `try_files $uri /index.html` досить для всього».** Для маршрутів так, для файлів з хешем ні: зниклий
чанк має отримати 404.

**«Под `Running` — отже, працює».** Трафік він отримує лише з `READY 1/1`, коли пройшов перевірку готовності.

**«Образ лежить у кластері, отже, тег не важить».** З тегом `latest` Kubernetes однаково йде в реєстр.

## Як це проявиться далі

Завтра той самий образ і майже ті самі маніфести поїдуть у кластер k3s на сервері. Зміниться лише те, звідки кластер
бере образ: він лежатиме в реєстрі GHCR, а не імпортуватиметься руками. Додадуться ще два об'єкти, ворота Gateway і
маршрут HTTPRoute: через них сайт відкривається ззовні за ім'ям. У день 67 зміниться тег на `0.2.0`, Deployment
створить новий ReplicaSet, і ви відкотитеся на попередній.

## Перевірте себе

**1. Ви змінили лише CSS. Які кроки Dockerfile з плану Docker виконає заново?**

<details><summary>Відповідь</summary>

`COPY . .`, `RUN npm run build` і `COPY --from=build` у другому етапі. `npm ci` і все до нього — з кешу.

</details>

**2. Що означають колонки DISK USAGE і CONTENT SIZE у `docker image ls`?**

<details><summary>Відповідь</summary>

CONTENT SIZE — розмір стисненого образу, який зберігає реєстр і качає кластер. DISK USAGE — скільки образ займає на
вашому диску, розпакований разом зі стисненими шарами.

</details>

**3. Як Deployment знаходить свої поди, а Service — поди, на які слати запити?**

<details><summary>Відповідь</summary>

За мітками: Deployment — за `selector.matchLabels`, який мусить збігатися з мітками шаблону, Service — за своїм
`selector`.

</details>

**4. Под видалили руками. Хто і чому створив новий?**

<details><summary>Відповідь</summary>

ReplicaSet, який створив Deployment: він тримає задану кількість подів і, побачивши один замість двох, створює новий.

</details>

**5. Чому `spa:latest` у кластері дає `ImagePullBackOff`, хоча образ імпортовано?**

<details><summary>Відповідь</summary>

Для тегу `latest` без явного `imagePullPolicy` Kubernetes ставить `Always` і щоразу питає реєстр, а на Docker Hub
такого образу немає.

</details>

**6. Навіщо `--platform=$BUILDPLATFORM` у першому етапі?**

<details><summary>Відповідь</summary>

Щоб етап збірки йшов на архітектурі вашої машини навіть для образу під іншу. Його результат — статичні файли, однакові
для будь-якого процесора, а емуляція чужого процесора зробила б `npm ci` в рази повільнішим.

</details>

## Словничок лекції

| Термін | Що це |
|---|---|
| образ | запакована файлова система з командою запуску |
| шар | знімок змін від однієї інструкції Dockerfile |
| контейнер | запущений образ, ізольований процес |
| контекст збірки | файли теки, які Docker передає збирачу |
| етап збірки | частина Dockerfile від одного `FROM` до наступного |
| кластер | машини, на яких Kubernetes запускає контейнери |
| вузол, node | одна машина кластера |
| под, pod | найменша одиниця запуску: один або кілька контейнерів |
| Deployment | опис, які поди тримати і скільки |
| ReplicaSet | об'єкт, що тримає задану кількість однакових подів |
| Service | стабільне ім'я й адреса для групи подів |
| мітка, label | пара «ключ: значення» на об'єкті, за якою його знаходять інші |
| перевірка готовності | запит, після успіху якого под отримує трафік |
| простір імен | окрема «тека» об'єктів кластера |
| реєстр образів | сервер, з якого Docker качає образи; найбільший — Docker Hub |
| тег образу | ім'я версії образу після двокрапки, як `0.1.0` |
| архітектура процесора | набір машинних команд: `amd64` (x86) чи `arm64` (ARM) |
| `kubectl` | програма, якою надсилають маніфести в кластер і читають його стан |
| kubelet | програма на кожному вузлі, що запускає контейнери подів |

## Що читати далі

У примірнику `docker`: `Multi-stage builds`, `Dockerfile reference`, `Multi-platform builds`, `Build context`. У
примірнику `kubernetes`: `Deployments`, `Service`, `Configure Liveness, Readiness and Startup Probes`, `Configuration
Best Practices` (розділ `Container Images`), `k3d: Overview`, `k3d: k3d cluster create`, `k3d: Handling Kubeconfigs`.
У примірнику `nginx`: `Serve Static Content`, `Module ngx_http_core_module` (директиви `location`, `root`,
`try_files`), `Module ngx_http_headers_module` (директива `add_header`). У примірнику `vite`: `static-deploy`.
