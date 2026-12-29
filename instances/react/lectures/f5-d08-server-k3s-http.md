# Лекція. Фаза 5, день 8. Сервер: Oracle Cloud, k3s і SPA за HTTP

Учора застосунок працював двома подами в кластері на вашому комп'ютері, і дістатися до нього можна було лише тунелем
`kubectl port-forward`. Сьогодні в кластера з'являються вхідні двері: запит з браузера за іменем сайту доходить до
вашого Service без жодних тунелів. За планом це відбувається на безкоштовній машині Oracle Cloud з k3s, і сайт
відкривається з телефона. Читання займе близько 35 хвилин у двох частинах.

Одне застереження про те, що ми могли перевірити. Машини в Oracle Cloud у нас немає, і доступу до вашого GitHub теж.
Тому лекція йде шляхом, який план називає «без хмари»: той самий k3s у кластері k3d на вашому комп'ютері, ті самі
маніфести, а ім'я сайту — `app.localhost` замість імені sslip.io. Усе, що стосується Oracle, SSH, тунелю до API
кластера, реєстру GHCR і токенів, описано за документацією і планом, і позначено як неперевірене. Реєстр GHCR замінює
місцевий реєстр образів, який створює k3d: шлях образу той самий, від `docker buildx build --push` до `image:` у
Deployment, лише без входу за токеном.

Числа й вивід у лекції отримано на k3d 5.9.0 з k3s 1.35.5, Traefik 3.6.13, kubectl 1.37.0 і Docker Engine 29.10.1.

Практика дня — ваш `spa`. Ви допишете HelmChartConfig, ворота, маршрут і Deployment з образом з GHCR, напишете
функцію, яка складає ім'я sslip.io з адреси машини, і запишете всі команди дня в `infra/README.md` без жодного токена.

**Після лекції ви зможете пояснити:**

- що таке k3s і що в ньому вже стоїть: Traefik і ServiceLB;
- як Gateway і HTTPRoute ведуть запит за іменем сайту до Service;
- чому слухач воріт у k3s має порт 8000, а сайт відкривається на 80;
- як прочитати стан маршруту і знайти, чому сайт відповідає 404 чи 500;
- як образ потрапляє в кластер через реєстр і навіщо Secret `ghcr`;
- чому API кластера не відкривають назовні і як `kubectl` ходить до нього тунелем SSH;
- навіщо ім'я sslip.io і чому воно лише для навчання.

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
| 1 | Кластер і образ з реєстру | сервер і k3s; доступ до API тунелем; кластер k3d з портом; реєстр і образ для двох архітектур; Secret для приватного реєстру | 15 хвилин | підняти кластер з k3s і запустити в ньому образ з реєстру |
| 2 | Вхідні двері | Traefik і HelmChartConfig; Gateway і HTTPRoute; стан маршруту; ім'я sslip.io; `infra/README.md`; пастки; запитання за всю лекцію | 20 хвилин | відкрити SPA за іменем сайту і знайти причину, коли вона не відкривається |

## Частина 1 з 2. Кластер і образ з реєстру

## Сервер і k3s

Кластер на ноутбуці зникає, щойно ноутбук закрили. Сайт для людей живе на машині, що працює цілодобово. План бере
безкоштовну машину Oracle Cloud: процесор ARM, 2 ядра, 12 ГБ пам'яті; точні межі безкоштовного тарифу сторінка
`Free Tier: Always Free Resources` у примірнику `oracle-cloud`. Машину створюють у консолі Oracle, вхід — лише ключем
SSH, а в списку безпеки мережі, Security List, відкривають вхідні порти 80 і 443. SSH — протокол, яким ви входите на
віддалену машину і працюєте в її терміналі; ключ SSH — пара файлів, яка замінює пароль. Порт 6443, на якому слухає API
кластера, не відкривають ніколи. Ці кроки ми не виконували: їх описують план дня і сторінки
`Compute: Creating an Instance`, `Compute: Connecting to a Linux Instance` і
`Networking: Updating Rules in a Security List`.

На машину ставлять k3s — Kubernetes в одному файлі для маленьких машин. Документація K3s, сторінка `Quick-Start
Guide`, дає установку однією командою; план додає прапорець, який шифрує Secret на диску:

Команди для термінала, з теки `spa`:

```bash
curl -sfL https://get.k3s.io | sh -s - --secrets-encryption
```

Разом із k3s ставляться ще дві речі, без яких сайт назовні не відкрився б. Traefik — проксі, що приймає вхідні запити
і передає їх у кластер. ServiceLB — маленький балансувальник, який відкриває порти Service типу `LoadBalancer` прямо
на адресі машини. Так порти 80 і 443 Traefik з'являються на публічній адресі сервера без платного балансувальника
хмари.

## Доступ до API кластера

`kubectl` на вашому комп'ютері говорить з API кластера. API — це вхід, через який програми керують кластером: сервер
Kubernetes приймає на ньому запити HTTPS «створи», «покажи», «видали». На сервері API слухає порт 6443, і відкривати
його в інтернет — усе одно що лишити ключ від серверної під килимком: хто достукається з адміністраторським файлом
налаштувань, керує всім кластером. Тому план веде `kubectl` тунелем SSH. Команда
`ssh -N -L 6443:127.0.0.1:6443 ubuntu@<адреса>` пересилає ваш локальний порт 6443 на порт 6443 самого сервера через
уже відкритий порт 22, а файл налаштувань з сервера, `/etc/rancher/k3s/k3s.yaml`, якраз вказує на
`https://127.0.0.1:6443`. Перед копіюванням цього файла план ставить `umask 077`, щоб файл з адміністраторським ключем
могли читати лише ви. Це теж кроки, які ми не виконували.

На k3d такого питання немає: API кластера слухає на вашому комп'ютері, і k3d сам пише файл налаштувань. Але звичка з
плану однаково знадобиться: після сьогоднішнього дня у вас будуть два кластери, і пастка дня — надіслати маніфест не в
той. Контекст `kubectl` — запис у файлі налаштувань, що каже, з яким кластером і від чийого імені говорити; поточний
контекст отримує всі команди. Перед кожним `kubectl apply` дивіться `kubectl config current-context`.

## Кластер k3d з портом

План для шляху без хмари створює кластер з прокинутим портом: `k3d cluster create learn -p "80:80@loadbalancer"`. Порт
80 вашої машини веде на балансувальник кластера, а той — на Traefik. На нашому комп'ютері порт 80 уже зайнятий іншою
програмою, тож ми взяли 8090. Якщо у вас 80 вільний, пишіть як у плані, і в адресах нижче прибирайте `:8090`.

Кластер `learn` з дня 65 був без прокинутого порту, тож ми його видалили і створили наново. Заразом створили місцевий
реєстр образів, щоб пройти шлях образу через реєстр, як з GHCR:

```text
$ k3d registry create learn-registry --port 5050
INFO Successfully created registry 'k3d-learn-registry' 
INFO Starting node 'k3d-learn-registry'           
INFO Successfully created registry 'k3d-learn-registry' 
```

```text
$ k3d cluster create learn -p "8090:80@loadbalancer" --registry-use k3d-learn-registry:5050
INFO Starting node 'k3d-learn-serverlb'           
INFO Injecting records for hostAliases (incl. host.k3d.internal) and for 3 network members into CoreDNS configmap... 
INFO Cluster 'learn' created successfully!        
INFO You can now use it like this:                
```

`k3d registry create` запускає реєстр в окремому контейнері. Ваша машина бачить його як `localhost:5050`, а вузли
кластера — як `k3d-learn-registry:5050`: прапорець `--registry-use` підключив його до кластера. Як і вчора, кластер ми
створювали з окремим файлом налаштувань, тож у вашому випадку команди ті самі без цих прапорців.

## Образ через реєстр

На сервері Oracle процесор ARM, тож образ мусить мати обидві платформи. Збираємо його з тегом-адресою реєстру і
надсилаємо туди прапорцем `--push`:

```text
$ docker buildx build --platform linux/amd64,linux/arm64 -t localhost:5050/spa:0.1.0 --push .
exporting manifest list sha256:e4fd685e35d3b4cd64436ce7fe0dac97d69b10c1a9b11fcaf7cb6e82d6620ea4 0.0s done
pushing layers
pushing layers 0.4s done
pushing manifest for localhost:5050/spa:0.1.0@sha256:e4fd685e35d3b4cd64436ce7fe0dac97d69b10c1a9b11fcaf7cb6e82d6620ea4
pushing manifest for localhost:5050/spa:0.1.0@sha256:e4fd685e35d3b4cd64436ce7fe0dac97d69b10c1a9b11fcaf7cb6e82d6620ea4 0.1s done
$ docker buildx imagetools inspect localhost:5050/spa:0.1.0
Name:      localhost:5050/spa:0.1.0
MediaType: application/vnd.oci.image.index.v1+json
Digest:    sha256:3621ea3d4140457dc1cae2c91956385fee69694ca43fcdc355d8ac7cf1fc82de
Manifests:
  Name:        localhost:5050/spa:0.1.0@sha256:41d0aa05345098f5e071a005cbe6c7df1cde3077876a75b3e212e107b9bb17b7
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    linux/amd64
  Name:        localhost:5050/spa:0.1.0@sha256:56656eb96a50ad90f24495e2e9db9a4ac6f3e20ac0cdfbadef0209e4aae4168a
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    linux/arm64
  Name:        localhost:5050/spa:0.1.0@sha256:4978624dfbd96c6a57df8315731a7948119655f44940593826b747a143a80c11
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    unknown/unknown
  Annotations:
    vnd.docker.reference.digest: sha256:41d0aa05345098f5e071a005cbe6c7df1cde3077876a75b3e212e107b9bb17b7
    vnd.docker.reference.type:   attestation-manifest
  Name:        localhost:5050/spa:0.1.0@sha256:7033fdc1e7713cee27fb61751058ec505e2655a7a6595025a45ec4efdddbc210
  MediaType:   application/vnd.oci.image.manifest.v1+json
  Platform:    unknown/unknown
  Annotations:
    vnd.docker.reference.digest: sha256:56656eb96a50ad90f24495e2e9db9a4ac6f3e20ac0cdfbadef0209e4aae4168a
    vnd.docker.reference.type:   attestation-manifest
```

Вивід `inspect` вище — з повторного запуску через два дні; вивід `--push` — з першого.
`docker buildx imagetools inspect` питає реєстр, що лежить за тегом. Маніфест образу — не те саме, що маніфест
Kubernetes: це короткий опис одного образу в реєстрі, які шари в нього входять і для якої платформи. За тегом
`spa:0.1.0` — список маніфестів: для `linux/amd64`, для `linux/arm64` і ще маніфести з платформою `unknown/unknown`. У
повторному запуску їх два, по одному на кожну платформу: поле `vnd.docker.reference.digest` каже, до якого образу
належить кожен. У першому запуску такий маніфест був один. Маніфести двох образів в обох запусках ті самі, `41d0aa…` і
`56656e…`. Маніфест з `unknown/unknown` — не образ, а атестація: запис BuildKit, збирача образів усередині Docker, про
те, як образ зібрано. Документація Docker, сторінка `Image attestation storage`, пояснює, що платформу
`unknown/unknown` їй ставлять навмисно, щоб жоден рушій контейнерів не спробував її запустити. Кластер на машині ARM
візьме з цього списку маніфест `linux/arm64`, а наш кластер на x86 — `linux/amd64`, за тим самим тегом.

План надсилає образ у GHCR, реєстр GitHub: тег `ghcr.io/<логін>/spa:0.1.0`, вхід командою `docker login ghcr.io -u
<логін>` з класичним токеном лише з правом `write:packages`. Токен — довгий випадковий рядок, який GitHub видає замість
пароля, з переліком дозволених дій. Secret — об'єкт Kubernetes для таємних значень, як токени й паролі. Пакет
приватний, тож кластеру потрібен свій вхід: окремий токен лише з правом `read:packages`, покладений у Secret типу
`docker-registry` з ім'ям `ghcr`, і в Deployment — `imagePullSecrets` з цим ім'ям. Secret створюють командою, а не
файлом: токен у git — уже не секрет. Цих кроків ми не виконували; Deployment для GHCR є в розв'язку практики.

Наш Deployment відрізняється від учорашнього лише полем `image`:

Файл `spa/src/lab/f5-d08/k8s/deployment.yaml`:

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
          image: k3d-learn-registry:5050/spa:0.1.0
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

## Що винести з частини 1

- k3s ставиться однією командою і приносить Traefik, який приймає вхідні запити, і ServiceLB, який відкриває порти 80
  і 443 на адресі машини.
- API кластера, порт 6443, назовні не відкривають; `kubectl` ходить до нього тунелем SSH.
- Для шляху без хмари кластер k3d створюють з прокинутим портом; у нас 8090, бо 80 зайнятий.
- Образ іде в кластер через реєстр: `docker buildx build --platform linux/amd64,linux/arm64 … --push`, а за тегом
  лежить список маніфестів для кожної платформи.
- Приватний реєстр потребує Secret типу `docker-registry` і `imagePullSecrets` у Deployment.

## Зупинка після частини 1: перевірте себе

**1. Чому порт 6443 не відкривають у Security List, якщо `kubectl` однаково треба до нього достукатися?**

<details><summary>Відповідь</summary>

Бо це вхід до API кластера з адміністраторськими правами. `kubectl` ходить до нього тунелем SSH через порт 22, який і
так відкритий лише для входу ключем.

</details>

**2. Що лежить за тегом `spa:0.1.0` у реєстрі після збірки з `--platform linux/amd64,linux/arm64`?**

<details><summary>Відповідь</summary>

Список маніфестів: по одному на кожну платформу, і ще атестація з платформою `unknown/unknown`. Вузол бере маніфест
своєї платформи.

</details>

**3. Навіщо кластеру Secret `ghcr`, якщо ви вже виконали `docker login ghcr.io`?**

<details><summary>Відповідь</summary>

`docker login` дав вхід вашому Docker на вашій машині. Кластер тягне образ сам, на своїх вузлах, і йому потрібен свій
вхід — Secret, на який посилається `imagePullSecrets`.

</details>

## Частина 2 з 2. Вхідні двері

З першої частини тут потрібні три речі. У кластері працює Traefik, і порт кластера 80 прокинуто на порт 8090 вашої
машини. У просторі `app` працюють два поди `spa` з образом з реєстру і Service `spa` на порту 80. Перед кожним
`kubectl apply` перевіряють поточний контекст.

## Traefik і Gateway API

Запит з браузера приходить на порт 80 машини, і далі хтось мусить вирішити, якому Service його віддати. Це описують
об'єктами Gateway API — стандарту Kubernetes, що прийшов на зміну Ingress. Ворота, Gateway, описують вхідні двері: на
якому порту і яким протоколом приймати запити. Маршрут, HTTPRoute, описує, для якого імені сайту і якому Service їх
віддавати. Самі об'єкти нічого не роблять, їх виконує реалізація — у нас Traefik.

Traefik у k3s ставиться пакетом Helm, і його налаштування змінюють об'єктом HelmChartConfig. Helm — менеджер пакетів
для Kubernetes, як npm для JavaScript, а його пакет зветься чартом: набір шаблонів маніфестів зі значеннями, які можна
змінити. Документація K3s,
сторінка `Helm`, розділ `Customizing Packaged Components with HelmChartConfig`, каже, що `metadata.name` мусить
збігатися з іменем вбудованого чарта; для Traefik це `traefik` у просторі `kube-system`.

Файл `spa/src/lab/f5-d08/k8s/traefik-config.yaml`, запуск з теки `spa/src/lab/f5-d08`: `kubectl apply -f k8s/traefik-config.yaml`:

```yaml
apiVersion: helm.cattle.io/v1
kind: HelmChartConfig
metadata:
  name: traefik
  namespace: kube-system
spec:
  valuesContent: |-
    providers:
      kubernetesGateway:
        enabled: true
```

```text
$ kubectl apply -f k8s/traefik-config.yaml
helmchartconfig.helm.cattle.io/traefik created
$ kubectl get gatewayclass
NAME      CONTROLLER                      ACCEPTED   AGE
traefik   traefik.io/gateway-controller   True       13s
```

Через кілька секунд після `apply` k3s перевстановив Traefik з новим значенням, і з'явився клас воріт `traefik` з
`ACCEPTED True`. Окремо ставити визначення об'єктів Gateway API, CRD, не довелося. CRD, від custom resource
definition, — опис нового виду об'єктів, який додають у кластер; без нього кластер не знав би, що таке `Gateway` чи
`HTTPRoute`. У k3s 1.35 вони вже були в кластері, їх приносить чарт `traefik-crd`. План описує, що робити, якщо в
вашій версії їх немає.

Тепер ворота:

Файл `spa/src/lab/f5-d08/k8s/gateway.yaml`:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: web
  namespace: app
spec:
  gatewayClassName: traefik
  listeners:
    - name: http
      protocol: HTTP
      port: 8000
```

Порт слухача 8000 — не помилка. У Traefik порт слухача — це внутрішній порт його точки входу, і в k3s точка входу
`web` слухає саме 8000: у налаштуваннях подів Traefik стоїть `--entryPoints.web.address=:8000/tcp`, а Service Traefik
відкриває її назовні на порту 80. Блок теорії «Ворота на порту 80» показує, що буде з портом 80: слухача не прийнято з
причиною `PortUnavailable`.

І маршрут:

Файл `spa/src/lab/f5-d08/k8s/httproute.yaml`:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: spa
  namespace: app
spec:
  parentRefs:
    - name: web
      sectionName: http
  hostnames:
    - app.localhost
  rules:
    - backendRefs:
        - name: spa
          port: 80
```

`parentRefs` — до яких воріт і до якого слухача чіпляється маршрут. `hostnames` — для якого імені сайту: браузер
надсилає ім'я сайту в заголовку запиту `Host`, і саме його порівнюють з цим списком. `backendRefs`
— куди слати запит: Service `spa`, порт 80. Правило без умов ловить усі шляхи.

```text
$ kubectl create namespace app
namespace/app created
$ kubectl config set-context --current --namespace app
Context "k3d-learn" modified.
$ kubectl apply -f k8s/gateway.yaml -f k8s/deployment.yaml -f k8s/service.yaml -f k8s/httproute.yaml
gateway.gateway.networking.k8s.io/web created
deployment.apps/spa created
service/spa created
httproute.gateway.networking.k8s.io/spa created
$ kubectl get pods -o custom-columns=NAME:.metadata.name,READY:.status.containerStatuses[0].ready,IMAGE:.spec.containers[0].image
NAME                  READY   IMAGE
spa-b554d8bf4-dp6pk   true    k3d-learn-registry:5050/spa:0.1.0
spa-b554d8bf4-mz874   true    k3d-learn-registry:5050/spa:0.1.0
$ kubectl get gateway web
NAME   CLASS     ADDRESS      PROGRAMMED   AGE
web    traefik   172.22.0.3   True         7s
$ kubectl get httproute spa
NAME   HOSTNAMES           AGE
spa    ["app.localhost"]   7s
```

Повторний запуск через два дні дав ті самі рядки з іншими іменами подів і адресою воріт `172.22.0.2`. Реєстр і кластер
з прокинутим портом ми тоді не перестворювали, а взяли з першого запуску.

```text
$ curl -sI http://app.localhost:8090/items/2; echo "код виходу curl: $?"
код виходу curl: 6
$ curl -sI --resolve app.localhost:8090:127.0.0.1 http://app.localhost:8090/items/2
HTTP/1.1 200 OK
Cache-Control: no-cache
Content-Type: text/html
$ curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8090/
404
```

Вивід вище — з повторного запуску, і перша команда в ньому не спрацювала. Браузери, як Chrome, ведуть будь-яке ім'я,
що закінчується на `.localhost`, на ваш власний комп'ютер, тож ні домену, ні DNS не треба; план дня бере
`app.localhost` саме тому. `curl` у першому запуску теж знайшов це ім'я, а в повторному на тому самому комп'ютері
відповів кодом виходу 6, «не вдалося знайти адресу»: тут він покладається на службу імен системи. Прапорець
`--resolve app.localhost:8090:127.0.0.1` каже `curl` самому взяти для цього імені й порту адресу `127.0.0.1`, а в
заголовку `Host` лишається `app.localhost`. З ним запит за іменем дійшов до nginx у поді: маршрут застосунку
`/items/2` отримав `index.html` з `no-cache`. Chromium у тому самому повторному запуску відкрив
`http://app.localhost:8090/items/2` без жодних прапорців і показав сторінку книжки «Тигролови». Запит за адресою
`127.0.0.1:8090` отримав 404: загадка теорії пояснює чому.

## Стан маршруту

Найчастіше маніфест маршруту приймається без жодної помилки, а сайт однаково не відкривається. Тоді дивляться на стан
маршруту — що про нього сказали ворота: `kubectl get httproute spa -o yaml`, розділ `status`. Дві умови кажуть майже
все. `Accepted` — чи прийняли ворота маршрут. `ResolvedRefs` — чи знайшли Service, на який він веде. Блоки теорії
показують чотири типові випадки:

| Що не так | `Accepted` | `ResolvedRefs` | Відповідь на запит |
|---|---|---|---|
| порт у `backendRefs`, якого немає в Service | `True` | `False`, `BackendNotFound` | 500 |
| `sectionName` слухача, якого немає у воріт | `False`, `NoMatchingParent` | `True` | 404 |
| маршрут в іншому просторі імен, ніж ворота | `False`, `NotAllowedByListeners` | `False` | 404 |
| ім'я в `Host` не збігається з `hostnames` | `True` | `True` | 404 |

Для воріт те саме дає `kubectl get gateway web`: колонка `PROGRAMMED` має бути `True`.

## Ім'я сайту: sslip.io

На сервері ім'я `app.localhost` не годиться: телефон не знає, що це ваша машина. Купувати домен для навчального дня
план не радить і бере sslip.io: ім'я `app.203-0-113-10.sslip.io` сервіс DNS перетворює на адресу `203.0.113.10`,
записану в самому імені. Блок теорії «Ім'я з адресою всередині» перевіряє це справжнім запитом до DNS. У нашому
повторному запуску системний DNS цих імен не знайшов, а публічні сервери DNS 1.1.1.1 і 8.8.8.8 відповідали правильно;
подробиці — у тексті самого блоку. План попереджає про важливе обмеження: для браузера всі `*.sslip.io` — один сайт,
тож чужа сторінка на sslip.io може підкинути куки вашому застосунку. Тому sslip.io — лише для навчальних днів, а до
першого справжнього користувача — власний домен або піддомен DuckDNS. У практиці ім'я складає функція `sslipName` за
адресою вашої машини.

## Рецепт кластера: `infra/README.md`

Безкоштовну машину Oracle забирають, якщо вона довго бездіє, а між цим днем і планом NestJS минуть тижні. Тому план
просить записати кожну команду дня у файл `infra/README.md` вашого репозиторію: від ключа SSH до `kubectl apply -f
k8s/`, щоб будь-коли підняти кластер заново. Головна вимога — жодного токена і ключа у файлі: токени вводять у запит
пароля `docker login` або передають командою з пробілом на початку рядка, яку bash в Ubuntu не пише в історію.

## Пастки дня

**Не той кластер.** Після сьогоднішнього дня у вас два контексти `kubectl`: k3d і сервер. Маніфест, призначений для
одного, тихо поїде в інший. Перед кожним `kubectl apply` — `kubectl config current-context`.

**«Тимчасово» відкрити 6443.** Двері до API кластера з адміністраторськими правами, і тимчасові дозволи мають звичку
лишатися.

**Порт 80 у слухачі воріт.** Здається логічним, бо сайт відкривається на 80, але Traefik у k3s такого слухача не
прийме.

## Що виконалося де

| Що | Коли й де | Що з цього видно |
|---|---|---|
| `docker buildx build … --push` | на вашій машині | у реєстрі список маніфестів для двох платформ |
| HelmChartConfig | у кластері, k3s перевстановлює Traefik | клас воріт `traefik` з `ACCEPTED True` |
| Gateway `web` | у кластері, Traefik читає його | `PROGRAMMED True`, слухач на точці входу 8000 |
| HTTPRoute `spa` | у кластері, на кожен запит | запит з потрібним `Host` іде на Service `spa` |
| ServiceLB або порт k3d | на машині кластера чи на вашій | порт 80 (у нас 8090) веде на Traefik |
| `imagePullSecrets` | на вузлі кластера, коли він тягне образ | приватний образ з GHCR завантажується |

## Файли дослідів

Усі файли лекції лежать у теці `spa/src/lab/f5-d08/`. Тека `k8s` — HelmChartConfig, ворота, Deployment з образом з
місцевого реєстру, Service і маршрут з ім'ям `app.localhost`. Тека `docs` — приклад з розбору читання. Образ ми
збирали з теки полиці дня 65, `spa/src/lab/f5-d07/shelf`.

## Як перевірити самому

Команди для термінала, з теки `spa`:

```bash
k3d registry create learn-registry --port 5050
k3d cluster create learn -p "8090:80@loadbalancer" --registry-use k3d-learn-registry:5050
cd src/lab/f5-d07/shelf
docker buildx build --platform linux/amd64,linux/arm64 -t localhost:5050/spa:0.1.0 --push .
docker buildx imagetools inspect localhost:5050/spa:0.1.0
cd ../../f5-d08
kubectl apply -f k8s/traefik-config.yaml
kubectl get gatewayclass
kubectl create namespace app
kubectl config set-context --current --namespace app
kubectl apply -f k8s/gateway.yaml -f k8s/deployment.yaml -f k8s/service.yaml -f k8s/httproute.yaml
kubectl get gateway,httproute
curl -sI http://app.localhost:8090/items/2
curl -sI --resolve app.localhost:8090:127.0.0.1 http://app.localhost:8090/items/2
```

Друга команда `curl` потрібна, якщо перша відповідає порожньо з кодом виходу 6: тоді ваша система не знає імені
`app.localhost`, і `--resolve` підставляє адресу сама.

Якщо кластер `learn` з дня 65 існує, спершу `k3d cluster delete learn`: порт додають під час створення. Якщо порт 80 у
вас вільний, пишіть `-p "80:80@loadbalancer"` і адресу без `:8090`. Досліди теорії працюють у цьому кластері.

## Типові хибні уявлення

**«Ворота слухають порт, отже, будь-який запит на нього дійде».** Запит доходить, лише якщо його `Host` збігається з
іменем маршруту.

**«`kubectl apply` без помилок — отже, маршрут працює».** Помилки маршруту видно лише в його стані: `Accepted` і
`ResolvedRefs`.

**«Слухач воріт — це порт, на якому відкривається сайт».** У Traefik це внутрішній порт точки входу: у k3s — 8000.

**«`docker login` на моїй машині дає доступ і кластеру».** Кластер тягне образи сам, і для приватного реєстру йому
потрібен Secret і `imagePullSecrets`.

**«Тег у реєстрі — один образ».** За тегом може лежати список образів для різних платформ.

## Як це проявиться далі

Завтра до воріт додасться слухач `https` із сертифікатом Let's Encrypt, маршрут HTTP почне перенаправляти на HTTPS, а
образ `0.2.0` замінить `0.1.0` з можливістю відкату. У плані NestJS до тих самих воріт `web` причепиться маршрут API,
а в плані Next.js — маршрут `web-next`.

## Перевірте себе

**1. Ви відкриваєте `http://127.0.0.1:8090/`, а маршрут має `hostnames: [app.localhost]`. Що отримаєте і чому?**

<details><summary>Відповідь</summary>

404: у заголовку `Host` адреса, а маршрут чекає ім'я `app.localhost`, і іншого маршруту для цього імені немає.

</details>

**2. Навіщо HelmChartConfig з ім'ям саме `traefik` у просторі `kube-system`?**

<details><summary>Відповідь</summary>

Так k3s знає, до якого вбудованого чарта застосувати значення. З іншим ім'ям k3s не змінить Traefik.

</details>

**3. Сайт відповідає 500. Що покаже стан маршруту, якщо в `backendRefs` не той порт?**

<details><summary>Відповідь</summary>

`Accepted=True`, але `ResolvedRefs=False` з причиною `BackendNotFound`.

</details>

**4. Що таке `unknown/unknown` у списку маніфестів образу?**

<details><summary>Відповідь</summary>

Атестація — запис BuildKit про те, як образ зібрано. Вона лежить поруч з образами платформ і нічого не запускає.

</details>

**5. Чому sslip.io не годиться для сайту зі справжніми користувачами?**

<details><summary>Відповідь</summary>

Для браузера всі `*.sslip.io` — один сайт, і чужа сторінка на sslip.io може підкинути куки вашому застосунку.

</details>

**6. Що має бути в `infra/README.md`, а чого там бути не може?**

<details><summary>Відповідь</summary>

Кожна команда дня від ключа SSH до `kubectl apply`. Токенів і ключів там бути не може: файл лежить у репозиторії.

</details>

## Словничок лекції

| Термін | Що це |
|---|---|
| k3s | легкий Kubernetes в одному файлі для маленьких машин |
| Traefik | проксі, що приймає вхідні запити і передає їх у кластер |
| ServiceLB | балансувальник k3s, що відкриває порти Service на адресі машини |
| Gateway API | стандарт Kubernetes для вхідного трафіку |
| ворота, Gateway | вхідні двері: порт, протокол, слухачі |
| слухач, listener | один вхід воріт з іменем, портом і протоколом |
| маршрут, HTTPRoute | правило: яке ім'я сайту до якого Service |
| HelmChartConfig | об'єкт k3s, що змінює значення вбудованого чарта |
| реєстр образів | сервер, що зберігає образи за тегами |
| `imagePullSecrets` | вхід, з яким вузол тягне приватний образ |
| тунель SSH | пересилання локального порту на порт сервера через SSH |
| sslip.io | DNS, що читає адресу з самого імені |
| API кластера | вхід HTTPS, через який програми керують кластером |
| SSH | протокол входу на віддалену машину; ключ SSH замінює пароль |
| контекст `kubectl` | запис: з яким кластером і від чийого імені говорити |
| Helm, чарт | менеджер пакетів Kubernetes і його пакет |
| CRD | опис нового виду об'єктів, доданого в кластер |
| маніфест образу | опис одного образу в реєстрі: шари і платформа |
| Secret | об'єкт Kubernetes для таємних значень |

## Що читати далі

У примірнику `kubernetes`: `K3s: Quick-Start Guide`, `K3s: Networking Services`, `K3s: Helm`, `K3s: Secrets
Encryption`, `Gateway API` (сторінки `HTTP routing`, `HTTPRoute`, `Gateway`), `Traefik: Traefik Kubernetes Gateway API
Documentation`. У примірнику `oracle-cloud`: `Free Tier: Always Free Resources`, `Compute: Creating an Instance`,
`Compute: Connecting to a Linux Instance`, `Networking: Updating Rules in a Security List`. Лише в браузері:
документація GitHub «Working with the Container registry» і сайт Public Suffix List.
