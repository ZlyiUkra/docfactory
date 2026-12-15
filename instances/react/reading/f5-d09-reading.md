# Розбір читання. Фаза 5, день 9. HTTPS, нова версія й відкат

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні дві групи текстів. Про HTTPS — з документації cert-manager `Helm`, `HTTP01` і `Annotated Gateway
resource`, з документації Let's Encrypt `Rate Limits` і `Staging Environment`, з документації Gateway API `HTTP path
redirects and rewrites`. Про викот — з документації Kubernetes сторінка `Deployments`, розділи `Updating a Deployment`
і `Rolling Back a Deployment`. Читайте в такому порядку: спершу лекцію, потім `Deployments`, потім cert-manager і
Let's Encrypt, а перенаправлення наостанок. Разом це близько години.

Сервер `kubernetes-docs` тримає документацію Kubernetes разом з cert-manager, Let's Encrypt і Gateway API. У нашому
запуску стояли k3s 1.35.5, Traefik 3.6.13 і cert-manager 1.21.2. Запускали ми приклад оновлення і відкату з розділів
`Updating a Deployment` і `Rolling Back a Deployment` сторінки `Deployments`, дослівно, у кластері `learn`.

## Kubernetes: `Deployments`, оновлення і відкат

**Де читати:**
[kubernetes.io/docs/concepts/workloads/controllers/deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/).

**Що це за текст.** Головна сторінка про Deployment; сьогодні потрібні розділи про оновлення і відкат.

**Якщо часу мало,** прочитайте `Updating a Deployment`, `Rolling Back a Deployment` і в розділі `Writing a Deployment
Spec` підрозділи `Max Unavailable` і `Max Surge`.

Сторінка веде один приклад від початку до кінця: Deployment `nginx-deployment` з трьома копіями nginx 1.14.2, з дня
65. `Updating a Deployment` міняє образ на `nginx:1.16.1` командою `kubectl set image` і показує, як новий ReplicaSet
росте, а старий зменшується до нуля. `Rolling Back a Deployment` навмисно робить помилку в тегу, `nginx:1.161`,
показує застряглий викот і відкочується. Ми пройшли обидва розділи дослівно в окремому просторі імен. Команди прикладу
не мають прапорця `-n`, тож спершу ми зробили простір `docs-example` поточним командою
`kubectl config set-context --current --namespace docs-example`, а наприкінці повернули поточним простір `app`. Без
цього кроку приклад потрапив би в той простір, який у вас поточний після дня 66, тобто в `app`, поруч з полицею:

Файл `spa/src/lab/f5-d09/docs/nginx-deployment.yaml`, приклад зі сторінки `Deployments` дослівно, запуск з теки `spa`, коли поточний простір імен — `docs-example`: `kubectl apply -f src/lab/f5-d09/docs/nginx-deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: nginx-deployment
  labels:
    app: nginx
spec:
  replicas: 3
  selector:
    matchLabels:
      app: nginx
  template:
    metadata:
      labels:
        app: nginx
    spec:
      containers:
      - name: nginx
        image: nginx:1.14.2
        ports:
        - containerPort: 80
```

```text
$ kubectl create namespace docs-example
namespace/docs-example created
$ kubectl config set-context --current --namespace docs-example
Context "k3d-learn" modified.
$ kubectl apply -f src/lab/f5-d09/docs/nginx-deployment.yaml
deployment.apps/nginx-deployment created
$ kubectl set image deployment/nginx-deployment nginx=nginx:1.16.1
deployment.apps/nginx-deployment image updated
$ kubectl rollout status deployment/nginx-deployment
Waiting for deployment "nginx-deployment" rollout to finish: 1 out of 3 new replicas have been updated...
Waiting for deployment "nginx-deployment" rollout to finish: 1 out of 3 new replicas have been updated...
Waiting for deployment "nginx-deployment" rollout to finish: 1 out of 3 new replicas have been updated...
Waiting for deployment "nginx-deployment" rollout to finish: 2 out of 3 new replicas have been updated...
Waiting for deployment "nginx-deployment" rollout to finish: 2 out of 3 new replicas have been updated...
Waiting for deployment "nginx-deployment" rollout to finish: 2 out of 3 new replicas have been updated...
Waiting for deployment "nginx-deployment" rollout to finish: 2 out of 3 new replicas have been updated...
Waiting for deployment "nginx-deployment" rollout to finish: 1 old replicas are pending termination...
Waiting for deployment "nginx-deployment" rollout to finish: 1 old replicas are pending termination...
Waiting for deployment "nginx-deployment" rollout to finish: 1 old replicas are pending termination...
deployment "nginx-deployment" successfully rolled out
$ kubectl get rs
NAME                          DESIRED   CURRENT   READY   AGE
nginx-deployment-57976869f5   3         3         3       4s
nginx-deployment-77bc6bd484   0         0         0       6s
$ kubectl set image deployment/nginx-deployment nginx=nginx:1.161
deployment.apps/nginx-deployment image updated
$ kubectl get rs
NAME                          DESIRED   CURRENT   READY   AGE
nginx-deployment-57976869f5   3         3         3       24s
nginx-deployment-6b98f775c7   1         1         0       20s
nginx-deployment-77bc6bd484   0         0         0       26s
$ kubectl get pods
NAME                                READY   STATUS             RESTARTS   AGE
nginx-deployment-57976869f5-c9l2j   1/1     Running            0          24s
nginx-deployment-57976869f5-hg6gv   1/1     Running            0          23s
nginx-deployment-57976869f5-x5b94   1/1     Running            0          22s
nginx-deployment-6b98f775c7-hvnq4   0/1     ImagePullBackOff   0          20s
$ kubectl rollout history deployment/nginx-deployment
deployment.apps/nginx-deployment 
REVISION  CHANGE-CAUSE
1         <none>
2         <none>
3         <none>

$ kubectl rollout undo deployment/nginx-deployment
Warning: resource deployments/nginx-deployment was previously managed with 'kubectl apply'. Rolling back will not update the kubectl.kubernetes.io/last-applied-configuration annotation, which may cause unexpected behavior on future 'kubectl apply' operations. Consider using 'kubectl apply' with your previous configuration file instead.
deployment.apps/nginx-deployment rolled back
$ kubectl get deployment nginx-deployment
NAME               READY   UP-TO-DATE   AVAILABLE   AGE
nginx-deployment   3/3     3            3           27s
$ kubectl config set-context --current --namespace app
Context "k3d-learn" modified.
$ kubectl delete namespace docs-example
namespace "docs-example" deleted
```

Вивід вище — з повторного запуску через два дні; від першого він відрізняється лише іменами подів і числом рядків
`Waiting`, а `kubectl rollout undo` тепер друкує те саме попередження, що в лекції. Усе, як на сторінці. Після
оновлення старий ReplicaSet `…-77bc6bd484` має нуль подів, новий `…-57976869f5` — три. Тег
з помилкою дав новий ReplicaSet з одним подом в `ImagePullBackOff`, а три поди 1.16.1 працюють далі: з трьома копіями
25 % недоступних — нуль після округлення вниз, як пояснює `Max Unavailable`. В історії три ревізії з порожньою
колонкою `CHANGE-CAUSE`: сторінка радить заповнювати її анотацією `kubernetes.io/change-cause`, і лекція так і робить.
Відкат повернув `3/3`. Після досліду ми видалили простір імен.

## cert-manager: `Helm`, `HTTP01`, `Annotated Gateway resource`

**Де читати:** [cert-manager.io/docs/installation/helm](https://cert-manager.io/docs/installation/helm/),
[cert-manager.io/docs/configuration/acme/http01](https://cert-manager.io/docs/configuration/acme/http01/),
[cert-manager.io/docs/usage/gateway](https://cert-manager.io/docs/usage/gateway/).

**Що це за тексти.** Установка, перевірка HTTP-01 і видача сертифікатів за анотацією воріт.

**Якщо часу мало,** у `HTTP01` прочитайте `Configuring the HTTP-01 Gateway API solver`, у `Annotated Gateway resource`
— приклад `Generate TLS certs for selected TLS blocks`.

`Configuring the HTTP-01 Gateway API solver` дає параметр Helm `config.gatewayAPI.enabled=true`, той самий, що в
плані, і нагадує про порядок: визначення Gateway API мусять бути в кластері до старту cert-manager, інакше його треба
перезапустити. Там же сказано, що тимчасовий маршрут перевірки чіпляється до воріт зі слухачем на порту 80. Приклад
`Generate TLS certs for selected TLS blocks` показує, які слухачі cert-manager пропускає: без блока `tls`, без
`hostname` і з `mode: Passthrough`. Блок теорії «Сертифікат лише для слухача з ім'ям» перевіряє другий випадок.

## Let's Encrypt: `Rate Limits` і `Staging Environment`

**Де читати:** [letsencrypt.org/docs/rate-limits](https://letsencrypt.org/docs/rate-limits/) і
[letsencrypt.org/docs/staging-environment](https://letsencrypt.org/docs/staging-environment/).

**Що це за тексти.** Ліміти бойового сервера і опис тестового.

**Якщо часу мало,** прочитайте в `Rate Limits` розділи про сертифікати на той самий набір імен і про невдалі
перевірки, а `Staging Environment` цілком: вона коротка.

Ліміти — головна причина починати з тестового сервера: вичерпали — чекаєте тиждень. Сторінка тестового сервера
пояснює, що його сертифікати підписує корінь, якому браузери не довіряють, тож `curl` без `-k` до сайту з ним не
під'єднається. Ці сторінки ми не перевіряли запитами до Let's Encrypt: до `app.localhost` перевірка не дійде.

## Gateway API: `HTTP path redirects and rewrites`

**Де читати:**
[gateway-api.sigs.k8s.io/guides/http-redirect-rewrite](https://gateway-api.sigs.k8s.io/guides/http-redirect-rewrite/).

**Що це за текст.** Як маршрут перенаправляє чи переписує запити фільтрами замість `backendRefs`.

**Якщо часу мало,** прочитайте розділ про перенаправлення на HTTPS.

Фільтр `RequestRedirect` з `scheme: https` і `statusCode: 301` — те саме, що в нашому `spa-redirect`. Сторінка починає
з того, що для такого перенаправлення воротам потрібні два слухачі, HTTP і HTTPS, і чіпляє маршрут перенаправлення до
слухача HTTP через `sectionName`. На слухачі HTTPS перенаправлення на HTTPS вело б запит туди ж, по колу.

## Запитання для перевірки

**1. Що показує `kubectl get rs` після вдалого оновлення?**

<details><summary>Відповідь</summary>

Два ReplicaSet: новий з усіма подами і старий з нулем. Старий лишається для відкату.

</details>

**2. Скільки подів 1.16.1 лишилося працювати, коли тег з помилкою не завантажився, і чому?**

<details><summary>Відповідь</summary>

Усі три: 25 % від трьох округлюється вниз до нуля, тож старі поди не прибираються, доки нові не готові.

</details>

**3. Які слухачі воріт cert-manager пропускає?**

<details><summary>Відповідь</summary>

Без блока `tls`, без `hostname` і з `mode: Passthrough`.

</details>

**4. Чому перенаправлення на HTTPS чіпляють до слухача HTTP, а не HTTPS?**

<details><summary>Відповідь</summary>

На слухачі HTTPS воно перенаправляло б запити туди ж, по колу.

</details>
