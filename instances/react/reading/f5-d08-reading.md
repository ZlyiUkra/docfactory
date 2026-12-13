# Розбір читання. Фаза 5, день 8. Сервер: Oracle Cloud, k3s і SPA за HTTP

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні дві групи текстів. Про кластер — з документації K3s `Quick-Start Guide`, `Networking Services` і
`Secrets Encryption`, з документації Gateway API сторінки про HTTPRoute і ворота, з документації Traefik `Traefik
Kubernetes Gateway API Documentation`. Про сервер — з документації Oracle Cloud `Free Tier: Always Free Resources`,
`Compute: Creating an Instance`, `Compute: Connecting to a Linux Instance` і `Networking: Updating Rules in a Security
List`. Поза корпусом лишаються документація GitHub про реєстр «Working with the Container registry» і сайт Public
Suffix List. Читайте в такому порядку: спершу лекцію, потім K3s, потім Gateway API і Traefik, а Oracle Cloud — у день,
коли створюватимете машину. Разом це близько години.

Сервер `kubernetes-docs` тримає документацію Kubernetes разом з K3s, k3d, Gateway API і Traefik, сервер
`oracle-cloud-docs` — документацію Oracle Cloud. У нашому запуску стояли k3d 5.9.0 з k3s 1.35.5 і Traefik 3.6.13.
Запускали ми приклад воріт і маршруту зі сторінки Gateway API `HTTP routing`, дослівно, у кластері `learn`.

## K3s: `Quick-Start Guide`, `Networking Services`, `Secrets Encryption`

**Де читати:** [docs.k3s.io/quick-start](https://docs.k3s.io/quick-start),
[docs.k3s.io/networking/networking-services](https://docs.k3s.io/networking/networking-services),
[docs.k3s.io/security/secrets-encryption](https://docs.k3s.io/security/secrets-encryption).

**Що це за тексти.** Установка k3s однією командою, вбудовані мережеві компоненти і шифрування Secret на диску.

**Якщо часу мало,** у першій сторінці прочитайте `Install Script`, у другій — `Traefik Ingress Controller` і `Service
Load Balancer`, у третій — перший абзац.

`Install Script` — та сама команда `curl -sfL https://get.k3s.io | sh -`, що в плані, і місце, де k3s кладе файл
налаштувань: `/etc/rancher/k3s/k3s.yaml`. `Traefik Ingress Controller` пояснює, що Traefik ставиться сам і що його
налаштування змінюють об'єктом HelmChartConfig; поля цього об'єкта описує сторінка `Helm`, розділ `Customizing
Packaged Components with HelmChartConfig`: `metadata.name` мусить збігатися з іменем вбудованого чарта. `Service Load
Balancer` описує ServiceLB: для кожного Service типу `LoadBalancer` він запускає на вузлах под, який відкриває порт на
адресі машини. У нашому кластері це под `svclb-traefik`. `Secrets Encryption` пояснює прапорець
`--secrets-encryption`: k3s шифрує Secret у своєму сховищі на диску машини.

## Gateway API: `HTTP routing`, `HTTPRoute`, `Gateway`

**Де читати:** [gateway-api.sigs.k8s.io/guides/http-routing](https://gateway-api.sigs.k8s.io/guides/http-routing/) і
сторінки API в розділі Reference.

**Що це за тексти.** Посібник з маршрутизації HTTP і опис полів об'єктів.

**Якщо часу мало,** прочитайте посібник `HTTP routing` до прикладу з `foo-route` і `bar-route`.

Посібник починається з воріт `example-gateway` і маршруту `example-route` для імені `example.com`. Одразу після
прикладу стоїть речення, яке пояснює загадку теорії: імена маршруту перевіряються раніше за будь-які інші умови.
Приклад ми запустили дослівно в окремому просторі імен:

Файл `spa/src/lab/f5-d08/docs/http-routing.yaml`, приклад зі сторінки Gateway API `HTTP routing` дослівно, запуск з теки `spa`: `kubectl -n docs-example apply -f src/lab/f5-d08/docs/http-routing.yaml`:

```yaml
#$ Used in:
#$ - site-src/guides/http-routing.md
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: example-gateway
spec:
  gatewayClassName: example-gateway-class
  listeners:
  - name: http
    protocol: HTTP
    port: 80
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: example-route
spec:
  parentRefs:
  - name: example-gateway
  hostnames:
  - "example.com"
  rules:
  - backendRefs:
    - name: example-svc
      port: 80
```

```text
$ kubectl create namespace docs-example
namespace/docs-example created
$ kubectl -n docs-example apply -f src/lab/f5-d08/docs/http-routing.yaml
gateway.gateway.networking.k8s.io/example-gateway created
httproute.gateway.networking.k8s.io/example-route created
$ kubectl -n docs-example get gateway,httproute
NAME                                                CLASS                   ADDRESS   PROGRAMMED   AGE
gateway.gateway.networking.k8s.io/example-gateway   example-gateway-class             Unknown      5s

NAME                                                HOSTNAMES         AGE
httproute.gateway.networking.k8s.io/example-route   ["example.com"]   5s
$ kubectl -n docs-example get gateway example-gateway -o jsonpath="{.status.conditions[*].reason}"
Pending Pending
$ kubectl get gatewayclass
NAME      CONTROLLER                      ACCEPTED   AGE
traefik   traefik.io/gateway-controller   True       5m55s
$ kubectl delete namespace docs-example
namespace "docs-example" deleted
```

Ворота з прикладу так і лишилися `PROGRAMMED Unknown` з причиною `Pending`: класу воріт `example-gateway-class` у
кластері немає, тож жодна реалізація за ці ворота не взялася. У нашому кластері клас один — `traefik`. Приклад —
шаблон, і щоб він запрацював у k3s, у ньому треба змінити дві речі: `gatewayClassName` на `traefik` і порт слухача з
80 на 8000, як показав блок теорії «Ворота на порту 80». Після досліду ми видалили простір імен разом з воротами й
маршрутом.

## Traefik: `Traefik Kubernetes Gateway API Documentation`

**Де читати:**
[doc.traefik.io/traefik/reference/install-configuration/providers/kubernetes/kubernetes-gateway](https://doc.traefik.io/traefik/reference/install-configuration/providers/kubernetes/kubernetes-gateway/).

**Що це за текст.** Як увімкнути в Traefik підтримку Gateway API і як він її виконує.

**Якщо часу мало,** прочитайте `Configuration Example` і розділ про точки входу.

`Configuration Example` показує те саме значення, що в нашому HelmChartConfig, у чотирьох формах; нам потрібна
остання, `Helm Chart Values`: `providers.kubernetesGateway.enabled: true`. Головне для порту 8000: Traefik зіставляє
порт слухача воріт з портом своєї точки входу. У k3s точка входу `web` слухає 8000, тож і слухач — 8000.

## Oracle Cloud: чотири сторінки

**Де читати:** сторінки `Free Tier: Always Free Resources`, `Compute: Creating an Instance`, `Compute: Connecting to a
Linux Instance` і `Networking: Updating Rules in a Security List` на docs.oracle.com.

**Що це за тексти.** Межі безкоштовного тарифу і три інструкції: створити машину, увійти на неї, відкрити порти.

**Якщо часу мало,** у першій сторінці прочитайте розділ про Ampere A1, а решту — коли робитимете відповідний крок.

Ці кроки ми не виконували, бо машини Oracle в нас немає. План дня звірив межі тарифу з цим примірником 12.10.2026 і
радить звірити їх ще раз перед створенням машини: безкоштовні тарифи змінюються, буває й без оголошення.

## Запитання для перевірки

**1. Де k3s кладе файл налаштувань `kubectl` і на яку адресу він вказує?**

<details><summary>Відповідь</summary>

`/etc/rancher/k3s/k3s.yaml`, на `https://127.0.0.1:6443`; з вашої машини до цієї адреси веде тунель SSH.

</details>

**2. Чому ворота з посібника `HTTP routing` у нашому кластері лишилися `Pending`?**

<details><summary>Відповідь</summary>

Класу `example-gateway-class` у кластері немає, тож жодна реалізація не взялася за ці ворота. У k3s клас — `traefik`.

</details>

**3. Що робить ServiceLB у k3s?**

<details><summary>Відповідь</summary>

Для кожного Service типу `LoadBalancer` запускає под, який відкриває його порт на адресі машини. Так Traefik стає
доступним на портах 80 і 443 без балансувальника хмари.

</details>

**4. Яке ім'я мусить мати HelmChartConfig, що змінює Traefik у k3s?**

<details><summary>Відповідь</summary>

`traefik` у просторі `kube-system`: `metadata.name` мусить збігатися з іменем вбудованого чарта.

</details>
