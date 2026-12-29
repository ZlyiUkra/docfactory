# Лекція. Фаза 5, день 9. HTTPS, нова версія й відкат

Учора застосунок відкрився за іменем сайту, але по HTTP. Браузер позначає такий сайт «Не захищено», а кука з прапорцем
`Secure` по ньому не ходить зовсім: цей прапорець дозволяє браузеру надсилати куку лише по HTTPS, де дорогою її
ніхто не прочитає. Сьогодні в кластера з'являється HTTPS із сертифікатом, який сам отримує і поновлює
cert-manager. Друга половина дня — навичка, про яку питають на кожній співбесіді: викотити нову версію так, щоб люди
нічого не помітили, і відкотити погану однією командою. Читання займе близько 40 хвилин у двох частинах.

Одне застереження, як і вчора. Лекція йде шляхом «без хмари», у кластері k3d. Let's Encrypt видає сертифікат, лише
коли може достукатися до вашого імені з інтернету, а до `app.localhost` на вашому комп'ютері він не достукається. Тому
сертифікат у лекції підписує сам себе: видавець `selfsigned` cert-manager. Усе інше — анотація воріт, слухач `https`,
перенаправлення, викот і відкат — те саме, що на сервері. Видавців Let's Encrypt описано за документацією і планом, і
вони позначені як неперевірені.

Числа й вивід у лекції отримано на k3d 5.9.0 з k3s 1.35.5, Traefik 3.6.13, cert-manager 1.21.2 і kubectl 1.37.0.
Кластер `learn` з дня 66 отримав ще один прокинутий порт: 8453 вашої машини веде на порт 443 кластера.

Практика дня — ваш `spa`. Ви допишете другого видавця, слухача `https`, переведете маршрут на HTTPS, додасте
перенаправлення, підготуєте Deployment до викоту без простою і напишете функцію, яка дістає з історії викотів останню
ревізію.

**Після лекції ви зможете пояснити:**

- що робить cert-manager і як анотація воріт просить його видати сертифікат;
- навіщо два видавці Let's Encrypt, тестовий і бойовий;
- як слухач `https` і маршрут `spa-redirect` переводять сайт на HTTPS;
- як Kubernetes замінює поди під час викоту і що стається, коли нова версія не стартує;
- чому без паузи перед зупинкою пода частина запитів під час викоту падає;
- як відкотитися і чому після відкату треба виправити файл у репозиторії.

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
| 1 | HTTPS | cert-manager; видавці Let's Encrypt і самопідписаний; слухач `https`; перенаправлення з HTTP; перевірка HTTP-01 | 20 хвилин | перевести сайт на HTTPS із сертифікатом, який поновлюється сам |
| 2 | Нова версія й відкат | поступове оновлення; зламана версія; пауза перед зупинкою пода; відкат і історія; файл у репозиторії; запитання за всю лекцію | 20 хвилин | викотити версію без простою і відкотити погану |

## Частина 1 з 2. HTTPS

## cert-manager

Для HTTPS серверу потрібен сертифікат — документ, підписаний центром сертифікації, який доводить браузеру, що сервер
справді володіє іменем сайту. Безкоштовні сертифікати видає Let's Encrypt, але кожен живе 90 днів, і поновлювати його
руками ніхто не встигає. cert-manager — програма в кластері, яка сама отримує сертифікати, кладе їх у Secret і
поновлює до закінчення строку. Такі програми в кластері звуть контролерами: контролер стежить за об'єктами свого виду
і робить усе, щоб стан кластера відповідав написаному в них. Сертифікати Let's Encrypt видає за протоколом ACME, і
cert-manager уміє говорити цим протоколом.

План ставить cert-manager чартом Helm з двома параметрами: `crds.enabled=true` ставить разом з ним його власні типи
об'єктів, а `config.gatewayAPI.enabled=true` вмикає роботу з воротами Gateway API. Документація cert-manager, сторінка
`HTTP01`, розділ `Configuring the HTTP-01 Gateway API solver`, дає саме такий параметр для версії 1.21. Helm у нас не
стоїть, тож ми поставили ту саму версію статичним маніфестом зі сторінки `Installation`, розділ `Default static
install`, і ввімкнули Gateway API прапорцем контролера. Вивід `apply` скорочено до трьох останніх рядків: маніфест
створює кілька десятків об'єктів, серед них вебхуки, тобто адреси, які кластер питає перед прийняттям об'єкта, щоб
cert-manager міг перевірити його. Команда `kubectl patch --type=json` змінює одне поле вже створеного об'єкта: тут
дописує в кінець списку аргументів контейнера, `args/-`, ще один прапорець.

```text
$ kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.21.2/cert-manager.yaml
deployment.apps/cert-manager-webhook created
mutatingwebhookconfiguration.admissionregistration.k8s.io/cert-manager-webhook created
validatingwebhookconfiguration.admissionregistration.k8s.io/cert-manager-webhook created
```

Команди для термінала, з теки `spa`:

```bash
kubectl -n cert-manager patch deployment cert-manager --type=json -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--enable-gateway-api"}]'
```

```text
$ kubectl get pods -n cert-manager
NAME                                     READY   STATUS      RESTARTS   AGE
cert-manager-7747597b65-nksrc            1/1     Running     0          2s
cert-manager-7dd5fd898d-km5sk            0/1     Completed   0          21s
cert-manager-cainjector-f555478d-d28n6   1/1     Running     0          21s
cert-manager-webhook-69d4696bcf-rsmfv    1/1     Running     0          21s
```

Після зміни прапорця контролер перезапустився, і в його журналі з'явився рядок `enabling the sig-network Gateway API
certificate-shim`. Та сама сторінка нагадує важливий порядок: визначення Gateway API мусять бути в кластері до старту
cert-manager, бо він перевіряє їх лише на старті. У k3s вони вже були, і перезапуск не знадобився.

## Видавці

Видавець, ClusterIssuer, каже cert-manager, де і як брати сертифікати. План дає два видавці Let's Encrypt:

Файл `spa/src/lab/f5-d09/k8s/letsencrypt-staging.yaml`, видавець з плану, у кластері на комп'ютері не застосовували:

```yaml
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-staging
spec:
  acme:
    server: https://acme-staging-v02.api.letsencrypt.org/directory
    email: you@example.com
    privateKeySecretRef:
      name: letsencrypt-staging-key
    solvers:
      - http01:
          gatewayHTTPRoute:
            parentRefs:
              - name: web
                namespace: app
                kind: Gateway
```

`server` — адреса тестового сервера Let's Encrypt. Його сертифікатам браузер не довіряє, зате ліміти в нього щедрі.
План називає ліміти бойового сервера на 02.10.2026: п'ять сертифікатів на той самий набір імен за сім днів і п'ять
невдалих перевірок на ім'я за годину. Вичерпали — тиждень без HTTPS. Тому спершу тестовий видавець, а коли все працює
— `letsencrypt-prod`, копія з адресою `https://acme-v02.api.letsencrypt.org/directory` і своїм ім'ям ключа. `solvers`
— як доводити, що ім'я ваше: перевіркою HTTP-01 через тимчасовий маршрут на воротах `web`.

Цих видавців ми не застосовували: реєстрація в Let's Encrypt — дія в зовнішньому сервісі, а перевірка до нашого
`app.localhost` однаково не дійшла б. Для кластера на комп'ютері ми взяли видавця, що підписує сертифікат сам:

Файл `spa/src/lab/f5-d09/k8s/selfsigned-issuer.yaml`, запуск з теки `spa/src/lab/f5-d09`: `kubectl apply -f k8s/selfsigned-issuer.yaml`:

```yaml
# Видавець для кластера на вашому комп'ютері: сертифікат, підписаний сам собою. Let's Encrypt до app.localhost
# достукатися не може, тож на шляху без хмари HTTPS роблять так; браузер такому сертифікату не довіряє.
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: selfsigned
spec:
  selfSigned: {}
```

## Слухач `https`

Ворота отримують анотацію і другого слухача:

Файл `spa/src/lab/f5-d09/k8s/gateway.yaml`:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: web
  namespace: app
  annotations:
    # На сервері тут letsencrypt-staging, а потім letsencrypt-prod.
    cert-manager.io/cluster-issuer: selfsigned
spec:
  gatewayClassName: traefik
  listeners:
    - name: http
      protocol: HTTP
      port: 8000
    - name: https
      protocol: HTTPS
      port: 8443
      hostname: app.localhost
      tls:
        mode: Terminate
        certificateRefs:
          - name: app-tls
```

Анотація — пара «ключ: значення» в `metadata`, яку Kubernetes не тлумачить сам, а лишає для інших програм. Анотація
`cert-manager.io/cluster-issuer` просить cert-manager видати сертифікат для кожного слухача з іменем і блоком
`tls`. Порт 8443 — внутрішній порт точки входу Traefik `websecure`, яку Service Traefik відкриває назовні на 443; це
той самий зв'язок, що 8000 і 80 учора. `tls.mode: Terminate` — HTTPS закінчується на воротах, а в под іде звичайний
HTTP. `certificateRefs` — у якому Secret лежить сертифікат; цей Secret створить cert-manager.

```text
$ kubectl apply -f k8s/selfsigned-issuer.yaml
clusterissuer.cert-manager.io/selfsigned created
$ kubectl apply -f k8s/gateway.yaml
gateway.gateway.networking.k8s.io/web configured
$ kubectl get certificate
NAME      READY   SECRET    AGE
app-tls   True    app-tls   12s
$ kubectl get gateway web
NAME   CLASS     ADDRESS      PROGRAMMED   AGE
web    traefik   172.22.0.3   True         12m
```

За 12 секунд cert-manager створив Certificate `app-tls` з `READY True`; у повторному запуску через два дні — за 2
секунди, бо видавець `selfsigned` і cert-manager уже були в кластері. Блок теорії «Сертифікат лише для слухача з
ім'ям» показує, що слухач без `hostname` cert-manager пропускає: сертифікат видають на ім'я.

## Маршрут на HTTPS і перенаправлення

Маршрут `spa` переходить на слухача `https` і лишається там і в планах NestJS та Next.js:

Файл `spa/src/lab/f5-d09/k8s/httproute.yaml`:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: spa
  namespace: app
spec:
  parentRefs:
    - name: web
      sectionName: https
  hostnames:
    - app.localhost
  rules:
    - backendRefs:
        - name: spa
          port: 80
```

Слухач `http` дістається другому маршруту, `spa-redirect`. Замість `backendRefs` у нього фільтр: на будь-який запит
відповісти перенаправленням на ту саму адресу з `https`.

Файл `spa/src/lab/f5-d09/k8s/httproute-redirect.yaml`:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: spa-redirect
  namespace: app
spec:
  parentRefs:
    - name: web
      sectionName: http
  hostnames:
    - app.localhost
  rules:
    - filters:
        - type: RequestRedirect
          requestRedirect:
            scheme: https
            statusCode: 301
```

```text
$ kubectl apply -f k8s/httproute.yaml -f k8s/httproute-redirect.yaml
httproute.gateway.networking.k8s.io/spa configured
httproute.gateway.networking.k8s.io/spa-redirect created
$ curl -skI https://app.localhost:8453/items/2
HTTP/2 200 
cache-control: no-cache
$ curl -sI http://app.localhost:8090/items/2
HTTP/1.1 301 Moved Permanently
Location: https://app.localhost/items/2
$ curl -sSI https://app.localhost:8453/   # без -k
curl: (60) SSL certificate problem: self-signed certificate
More details here: https://curl.se/docs/sslcerts.html

curl failed to verify the legitimacy of the server and therefore could not
establish a secure connection to it. To learn more about this situation and
how to fix it, please visit the web page mentioned above.
код виходу curl: 60
$ openssl s_client -connect 127.0.0.1:8453 -servername app.localhost </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -ext subjectAltName
subject=
issuer=
X509v3 Subject Alternative Name: critical
    DNS:app.localhost
```

`openssl s_client` відкриває з'єднання TLS, як браузер, а `openssl x509` друкує поля сертифіката, який надіслав
сервер: кому видано, хто видав і на які імена. Порожні `subject` і `issuer` — особливість самопідписаного видавця
cert-manager: ім'я сайту стоїть лише в полі `Subject Alternative Name`, і браузери саме його й перевіряють.

Повторний запуск дав ті самі рядки, але, як і в дні 66, `curl` цього разу не знайшов ім'я `app.localhost` сам, тож
до кожної команди ми додали `--resolve app.localhost:8453:127.0.0.1 --resolve app.localhost:8090:127.0.0.1`. Якщо у
вас перша команда відповідає кодом виходу 6, додайте ці прапорці й ви.

HTTPS відповів 200 з `no-cache`, HTTP — 301 на `https`. Без прапорця `-k` `curl` відмовився з'єднуватися: сертифікат
підписав сам себе, і жоден центр сертифікації за нього не ручається. Так само поведеться сертифікат тестового сервера
Let's Encrypt, тому план радить `curl -kI` для нього. З `letsencrypt-prod` прапорець уже не потрібен. Зверніть увагу
на адресу перенаправлення: `https://app.localhost/items/2` без порту, тобто на 443. У нас 443 прокинуто як 8453, тож у
браузері такий перехід не відкриється; на сервері з портами 80 і 443 усе збігається.

## Перевірка HTTP-01 і перенаправлення

Перевірка HTTP-01 — це Let's Encrypt просить файл за адресою `http://<ім'я>/.well-known/acme-challenge/<токен>`, і
cert-manager на час перевірки віддає його власним тимчасовим маршрутом. Але ж на слухачі `http` усі запити тепер
перенаправляються на HTTPS. План пояснює, чому це не заважає: тимчасовий маршрут має точний шлях, а точний шлях у
Gateway API важить більше за правило без умов. Блок теорії «Перенаправлення і точний шлях» перевіряє це: запит
перевірки до маршруту з точним шляхом отримав 301, після нього — 200, а решта адрес і далі перенаправляються.

## Що винести з частини 1

- cert-manager сам отримує сертифікати і поновлює їх; анотація воріт просить сертифікат для кожного слухача з ім'ям і
  блоком `tls`.
- Спершу тестовий видавець Let's Encrypt, потім бойовий: у бойового жорсткі ліміти.
- Слухач `https` у k3s — порт 8443, назовні 443; `tls.mode: Terminate` закінчує HTTPS на воротах.
- Маршрут `spa` — на `https`, маршрут `spa-redirect` на `http` перенаправляє кодом 301.
- Тимчасовий маршрут перевірки HTTP-01 має точний шлях і перемагає перенаправлення.

## Зупинка після частини 1: перевірте себе

**1. Чому спершу `letsencrypt-staging`, а не одразу `letsencrypt-prod`?**

<details><summary>Відповідь</summary>

У бойового сервера жорсткі ліміти: кілька невдалих спроб — і тиждень без сертифіката. Тестовий дозволяє налагодити все
без ризику, а його сертифікат браузер лише не визнає довіреним.

</details>

**2. Слухач `https` має `hostname`, `tls.mode: Terminate` і `certificateRefs: app-tls`. Хто створить Secret
`app-tls`?**

<details><summary>Відповідь</summary>

cert-manager, побачивши анотацію `cert-manager.io/cluster-issuer` на воротах.

</details>

**3. Чому `curl -I https://…` без `-k` відмовляється працювати з тестовим сертифікатом?**

<details><summary>Відповідь</summary>

Його не підписав центр сертифікації, якому довіряє система. `-k` каже `curl` не перевіряти підпис.

</details>

## Частина 2 з 2. Нова версія й відкат

З першої частини тут потрібні дві речі. Сайт відкривається за `https://app.localhost:8453/`, і цикл `curl` з прапорцем
`-k` може питати його раз на 0,2 секунди. Образи полиці лежать у місцевому реєстрі k3d з тегами-версіями.

## Поступове оновлення

Нова версія — це новий тег образу в Deployment. Для досліду ми взяли полицю з дня 65 і змінили заголовок на «Полиця
бібліотеки»; це версія 0.2.0. Kubernetes оновлює поди поступово, за стандартною стратегією `RollingUpdate`.
Документація Kubernetes, сторінка `Deployments`, розділ `Max Unavailable`, каже, що за замовчуванням недоступними може
бути 25 % подів, і відсоток перераховують у кількість округленням униз; для двох копій це нуль. Тому Kubernetes спершу
створює новий под, чекає, доки той пройде перевірку готовності, і лише потім гасить старий.

Поки йде викот, в окремому терміналі працює цикл: запит раз на 0,2 секунди, друкує лише код відповіді.

```text
$ docker buildx build --platform linux/amd64,linux/arm64 -t localhost:5050/spa:0.2.0 --push .
pushing manifest for localhost:5050/spa:0.2.0@sha256:17d22fcfffc5d36e913a89ad512cfbbc0f89cfe9b7ddfa80b30aa36a54025a66
pushing manifest for localhost:5050/spa:0.2.0@sha256:17d22fcfffc5d36e913a89ad512cfbbc0f89cfe9b7ddfa80b30aa36a54025a66 0.1s done
```

```text
$ kubectl apply -f k8s/deployment.yaml
deployment.apps/spa configured
$ kubectl annotate deployment/spa kubernetes.io/change-cause="0.2.0: новий заголовок"
deployment.apps/spa annotated
$ kubectl rollout status deployment/spa
Waiting for deployment "spa" rollout to finish: 1 out of 2 new replicas have been updated...
Waiting for deployment "spa" rollout to finish: 1 out of 2 new replicas have been updated...
Waiting for deployment "spa" rollout to finish: 1 out of 2 new replicas have been updated...
Waiting for deployment "spa" rollout to finish: 1 old replicas are pending termination...
Waiting for deployment "spa" rollout to finish: 1 old replicas are pending termination...
Waiting for deployment "spa" rollout to finish: 1 old replicas are pending termination...
deployment "spa" successfully rolled out
```

Анотація `kubernetes.io/change-cause` записує опис версії: його покаже історія викотів. Цикл за цей час отримав 200 на
вісім запитів, але один запит не отримав відповіді за 2 секунди. Про нього — розділ «Пауза перед зупинкою пода».

## Зламана версія

План просить навмисно зламати `nginx.conf` і викотити 0.3.0. Ми додали зайву дужку:

```text
$ diff src/lab/f5-d09/shelf/nginx.conf <тимчасова копія>/nginx.conf
11c11
<   }
---
>   }}
```

```text
$ kubectl apply -f k8s/deployment.yaml
deployment.apps/spa configured
$ kubectl annotate deployment/spa kubernetes.io/change-cause="0.3.0: зламаний nginx.conf"
deployment.apps/spa annotated
$ kubectl rollout status deployment/spa   # чекали 60 секунд, потім Ctrl+C
Waiting for deployment "spa" rollout to finish: 1 out of 2 new replicas have been updated...
$ kubectl get pods
NAME                   READY   STATUS             RESTARTS      AGE
spa-58bb69cd65-2d69q   1/1     Running            0             80s
spa-58bb69cd65-wknxr   1/1     Running            0             81s
spa-6584b55f7b-br8vl   0/1     CrashLoopBackOff   3 (24s ago)   60s
$ kubectl logs spa-6584b55f7b-br8vl
2026/12/13 03:41:53 [emerg] 1#1: "location" directive is not allowed here in /etc/nginx/conf.d/default.conf:12
nginx: [emerg] "location" directive is not allowed here in /etc/nginx/conf.d/default.conf:12
```

`rollout status` за 60 секунд так і не дочекався: новий под у `CrashLoopBackOff`, тобто контейнер падає, і Kubernetes
перезапускає його з дедалі довшими паузами. Журнал пода каже чому: зайва дужка закрила блок `server`, і nginx не
приймає `location` поза ним. Тут показано лише два останні рядки журналу; перед ними образ nginx друкує рядки свого
стартового скрипта `docker-entrypoint.sh`. Два старі поди 0.2.0 тим часом працюють: стратегія не прибирає старий под,
доки новий не готовий. Загадка теорії дня розбирає цю арифметику, а її перевірка показує, що з чотирма копіями один
старий под прибирається одразу.

Цикл `curl` усі 228 запитів цього етапу отримав 200. Повторний запуск через два дні дав майже ті самі числа: під час
викоту 0.2.0 11 відповідей 200 і знову один запит без відповіді, під час зламаного 0.3.0 усі 283 запити — 200, під час
відкату всі 11 — 200. Історія ревізій і `kubectl diff` збіглися рядок у рядок.

```text
$ while true; do curl -sk -o /dev/null -w '%{http_code}\n' https://app.localhost:8453/; sleep 0.2; done
усього запитів: 368; коди: {'200': 367, '000': 1}
під час викоту 0.2.0: {'200': 8, '000': 1}
під час викоту зламаного 0.3.0: {'200': 228}
під час відкату: {'200': 4}
```

## Відкат і історія

```text
$ kubectl rollout undo deployment/spa
Warning: resource deployments/spa was previously managed with 'kubectl apply'. Rolling back will not update the kubectl.kubernetes.io/last-applied-configuration annotation, which may cause unexpected behavior on future 'kubectl apply' operations. Consider using 'kubectl apply' with your previous configuration file instead.
deployment.apps/spa rolled back
$ kubectl rollout status deployment/spa
deployment "spa" successfully rolled out
$ kubectl rollout history deployment/spa
deployment.apps/spa 
REVISION  CHANGE-CAUSE
1         0.1.0: перша версія
3         0.3.0: зламаний nginx.conf
4         0.2.0: новий заголовок

$ kubectl get pods
NAME                   READY   STATUS    RESTARTS   AGE
spa-58bb69cd65-2d69q   1/1     Running   0          82s
spa-58bb69cd65-wknxr   1/1     Running   0          83s
```

`kubectl rollout undo` повернув попередню ревізію, і поди 0.2.0 знову єдині. В історії видно описи версій. Номерів 2
немає: відкат повернув шаблон 0.2.0, і він отримав наступний номер, 4. Блок теорії «Номери ревізій після відкату»
показує це окремо; висновок — орієнтуватися за описами, а не за номерами.

Над відкатом kubectl 1.37 надрукував попередження: Deployment керували через `kubectl apply`, а відкат не оновлює
записану ним конфігурацію, тож майбутні `kubectl apply` можуть повестися несподівано. Це і є пастка плану дня. У
кластері працює 0.2.0, а у файлі `k8s/deployment.yaml` досі 0.3.0:

```text
$ grep image k8s/deployment.yaml
          image: k3d-learn-registry:5050/spa:0.3.0
$ kubectl diff -f k8s/deployment.yaml
-      - image: k3d-learn-registry:5050/spa:0.2.0
+      - image: k3d-learn-registry:5050/spa:0.3.0
$ kubectl diff -f k8s/deployment.yaml   # після виправлення файла
рядків з image у різниці: 0
```

`kubectl diff` показує, що зробить `kubectl apply` з цим файлом: поверне зламану 0.3.0. Блок теорії «Відкат командою і
файл у репозиторії» проходить це до кінця: після `apply` зламаний под з'являється знову. Тому джерело правди — файли в
git, а відкат командою — лише швидка допомога, після якої виправляють файл і комітять.

## Пауза перед зупинкою пода

План обіцяє, що під час викоту цикл `curl` друкує лише 200. У нашому першому викоті один запит з дев'яти не отримав
відповіді. Ми перевірили, чи це випадковість: чотири викоти підряд між 0.1.0 і 0.2.0, запит кожні 0,1 секунди.

| Deployment | Запитів | Не 200 |
|---|---|---|
| без паузи перед зупинкою | 84 | 7: чотири без відповіді за 2 с і три 502 |
| з паузою `sleep 5` | 114 | 1 без відповіді |
| з паузою `sleep 10` | 141 | 0 |

Документація Kubernetes, сторінка `Pod Lifecycle`, розділ `Termination of Pods`, пояснює причину. Коли под починає
зупинятися, кластер одночасно прибирає його з адрес Service. Traefik дізнається про це трохи пізніше і ще встигає
надіслати запит у под, де nginx уже зупиняється. Хук `preStop` виконується до сигналу зупинки: поки він спить, под ще
відповідає, а Traefik за цей час перестає слати на нього запити.

Файл `spa/src/lab/f5-d09/k8s/deployment-prestop.yaml`:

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
          image: k3d-learn-registry:5050/spa:0.2.0
          ports:
            - containerPort: 80
          # Перед зупинкою под ще 10 секунд відповідає: за цей час Traefik перестає слати на нього запити.
          lifecycle:
            preStop:
              exec:
                command: ["sleep", "10"]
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

Пауза має бути меншою за `terminationGracePeriodSeconds`, час, який Kubernetes дає подові на зупинку; за замовчуванням
це 30 секунд. Блок теорії «Пауза перед зупинкою пода» повторює вимір на окремій залі: без паузи 7 з 40 запитів не
отримали 200, з паузою 10 секунд — жоден з 120; повторний вимір дав без паузи 5 з 40, з паузою знову 0 з 120. Ми
додали цю паузу в розв'язок практики і в текст плану.

## Журнал

План дня просить рядок журналу «кластер»: Lighthouse mobile на новій адресі, щоб порівняти статичний хостинг і
кластер. На k3d адреса — ваш комп'ютер, і таке порівняння нічого не скаже про сервер, тож цей рядок лишається вашою
перевіркою на справжній машині. У практиці журнал дня — вивід `kubectl rollout history` після відкату, а функція
`latestRevision` дістає з нього ревізію, що працює зараз.

## Що виконалося де

| Що | Коли й де | Що з цього видно |
|---|---|---|
| cert-manager | у кластері, коли бачить анотацію воріт | Certificate `READY True` і Secret із сертифікатом |
| перевірка HTTP-01 | у Let's Encrypt і в кластері, під час видачі | тимчасовий маршрут з точним шляхом |
| слухач `https` | у Traefik, на кожен запит | HTTPS закінчується на воротах |
| `spa-redirect` | у Traefik, на кожен запит по HTTP | 301 на `https` |
| `RollingUpdate` | у кластері, під час викоту | новий под, потім зупинка старого |
| `preStop` | у поді, перед сигналом зупинки | под ще відповідає, поки Traefik перестає слати запити |
| `rollout undo` | у кластері, одразу | попередня ревізія з новим номером |

## Файли дослідів

Усі файли лекції лежать у теці `spa/src/lab/f5-d09/`. Тека `shelf` — полиця з дня 65 із заголовком «Полиця
бібліотеки», з неї зібрано 0.2.0. Версію 0.3.0 ми збирали з тимчасової копії зі зламаним `nginx.conf`; у теці його
немає. Тека `k8s` — видавці, ворота з HTTPS, два маршрути, Deployment, Service і Deployment з паузою `preStop`.

## Як перевірити самому

Команди для термінала, з теки `spa/src/lab/f5-d09`:

```bash
k3d cluster edit learn --port-add "8453:443@loadbalancer"
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.21.2/cert-manager.yaml
kubectl apply -f k8s/selfsigned-issuer.yaml -f k8s/gateway.yaml
kubectl get certificate
kubectl apply -f k8s/httproute.yaml -f k8s/httproute-redirect.yaml
curl -skI https://app.localhost:8453/items/2
curl -sI http://app.localhost:8090/items/2
while true; do curl -sk -o /dev/null -w '%{http_code}\n' https://app.localhost:8453/; sleep 0.2; done
kubectl set image deployment/spa spa=k3d-learn-registry:5050/spa:0.2.0
kubectl rollout status deployment/spa
kubectl rollout undo deployment/spa
kubectl rollout history deployment/spa
```

Команди йдуть з теки `spa/src/lab/f5-d09`. Перед ними — прапорець Gateway API для cert-manager, команда вище, у
розділі «cert-manager». Цикл `curl` запускайте в окремому терміналі і зупиняйте клавішами Ctrl+C. Якщо `curl`
відповідає кодом виходу 6, бо не знаходить ім'я `app.localhost`, додайте до команд `--resolve
app.localhost:8453:127.0.0.1 --resolve app.localhost:8090:127.0.0.1`, як у розділі про перенаправлення. Наприкінці дня
`k3d cluster stop learn`.

## Типові хибні уявлення

**«HTTPS — це просто інший порт».** Потрібен сертифікат на ім'я сайту, і слухач без `hostname` його не отримає.

**«Перенаправлення на HTTPS зламає перевірку Let's Encrypt».** Тимчасовий маршрут з точним шляхом перемагає правило
без умов.

**«Kubernetes помітить, що версія погана, і зупинить викот».** Він нічого не оцінює: новий под просто не стає готовим,
і викот чекає. Старі поди працюють завдяки стратегії.

**«Поступове оновлення — це вже без простою».** Без паузи перед зупинкою пода частина запитів падає на поди, які вже
зупиняються.

**«Відкотився — справу зроблено».** Файл у репозиторії досі зі зламаною версією, і наступний `kubectl apply` її
поверне.

## Як це проявиться далі

На цьому шлях мідла плану React закінчується: зміна сама перевіряється в CI, а SPA живе у власному кластері за HTTPS,
з викотом без простою і відкатом. План NestJS додасть у той самий простір `app` бекенд, базу й Redis і причепить свій
маршрут до тих самих воріт `web`, а план Next.js замінить под SPA подом Next.js. Пауза `preStop` знадобиться кожному
Deployment і в тих планах.

## Перевірте себе

**1. Що потрібно, щоб cert-manager видав сертифікат для слухача воріт?**

<details><summary>Відповідь</summary>

Анотація з видавцем на воротах, а в слухача — `hostname` і блок `tls` з `certificateRefs`.

</details>

**2. Скільки подів працює під час викоту зламаної версії Deployment з двома копіями і стандартною стратегією?**

<details><summary>Відповідь</summary>

Два старі, готові, і один новий, що не стартує. `maxUnavailable` 25 % від двох округлюється до нуля, тож старі не
прибираються.

</details>

**3. Чому під час викоту можуть з'являтися 502, хоча новий под готовий?**

<details><summary>Відповідь</summary>

Старий под зупиняється одночасно з тим, як його прибирають з адрес Service, і Traefik ще шле на нього запити. Пауза
`preStop` дає час перестати.

</details>

**4. Що показує `kubectl rollout history` і навіщо анотація `kubernetes.io/change-cause`?**

<details><summary>Відповідь</summary>

Ревізії Deployment. Без анотації колонка `CHANGE-CAUSE` порожня, з анотацією в ній опис версії.

</details>

**5. Ви відкотилися командою. Що покаже `kubectl diff -f k8s/deployment.yaml`, якщо файл не виправили?**

<details><summary>Відповідь</summary>

Що `apply` поверне тег зламаної версії.

</details>

**6. Чим сертифікат тестового сервера Let's Encrypt відрізняється від бойового?**

<details><summary>Відповідь</summary>

Браузер і `curl` йому не довіряють, зате ліміти тестового сервера щедрі.

</details>

## Словничок лекції

| Термін | Що це |
|---|---|
| сертифікат | документ, що доводить браузеру: сервер володіє іменем сайту |
| центр сертифікації | організація, що підписує сертифікати; тут Let's Encrypt |
| cert-manager | програма в кластері, що отримує й поновлює сертифікати |
| ClusterIssuer | опис, де і як брати сертифікати |
| перевірка HTTP-01 | Let's Encrypt просить файл за адресою на вашому імені |
| перенаправлення 301 | відповідь «цей ресурс тепер за іншою адресою» |
| `RollingUpdate` | стратегія поступової заміни подів |
| `maxSurge`, `maxUnavailable` | скільки подів можна додати понад потрібні і скільки може бути неготовими |
| `CrashLoopBackOff` | контейнер падає, і Kubernetes перезапускає його з дедалі довшими паузами |
| ревізія | версія шаблону подів у Deployment |
| `preStop` | команда, яку Kubernetes виконує в контейнері перед сигналом зупинки |
| відкат | повернення попередньої ревізії |
| контролер | програма в кластері, що доводить стан до написаного в об'єктах свого виду |
| анотація | пара «ключ: значення» в `metadata` для інших програм |
| прапорець куки `Secure` | дозвіл надсилати куку лише по HTTPS |

## Що читати далі

У примірнику `kubernetes`: `cert-manager: Helm`, `cert-manager: HTTP01`, `cert-manager: Annotated Gateway resource`,
`cert-manager: Installation`, `Let's Encrypt: Rate Limits`, `Let's Encrypt: Staging Environment`, `Deployments`
(розділи `Updating a Deployment`, `Rolling Back a Deployment`, `Max Unavailable`), `Pod Lifecycle` (розділ
`Termination of Pods`), `Gateway API: HTTP path redirects and rewrites`. У примірнику `vite`: `static-deploy`.
