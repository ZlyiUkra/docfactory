# Розбір читання. Фаза 5, день 7. Образ і под на своєму комп'ютері

Цей файл допомагає прочитати те, що задано на день. Лекція пояснює саму тему, а розбір показує, де на сторінках що
шукати, що означають незнайомі слова й навіщо це вашому проєкту. Усі тексти написано англійською, і розбір їх не
перекладає, а переказує своїми словами. Назви розділів лишено англійською, щоб ви легко їх знайшли.

Сьогодні в читанні багато текстів, але з кожного потрібні один-два розділи. З документації Docker — `Multi-stage
builds`, `Dockerfile reference` і `Multi-platform builds`. З документації Kubernetes — `Deployments`, `Service`,
`Configure Liveness, Readiness and Startup Probes`, а з документації k3d — `Overview` і `k3d cluster create`. З
документації nginx — `Serve Static Content` і два модулі: `ngx_http_core_module` і `ngx_http_headers_module`. З
документації Vite — `static-deploy`, яку ви читали вчора. Ще дві сторінки з переліку, `Build context` і
`Configuration Best Practices`, розібрано не тут, а в лекції, де йдеться про контекст збірки й тег `latest`. Читайте в
такому порядку: спершу лекцію, потім Docker, потім nginx, потім Kubernetes і k3d. Разом це близько години.

Сервер `docker-docs` тримає документацію Docker, сервер `kubernetes-docs` — документацію Kubernetes разом з k3s і k3d,
сервер `nginx-docs` — документацію nginx, сервер `vite-docs` — документацію Vite. У нашому запуску стояли Docker
Engine 29.10.1, k3d 5.9.0 з k3s 1.35.5 і kubectl 1.37.0. Запускали ми приклад Deployment з розділу `Creating a
Deployment` сторінки Kubernetes `Deployments`, дослівно, у кластері `learn`.

## Docker: `Multi-stage builds`

**Де читати:** [docs.docker.com/build/building/multi-stage](https://docs.docker.com/build/building/multi-stage/).

**Що це за текст.** Пояснення збірки в кілька етапів з прикладами.

**Якщо часу мало,** прочитайте `Use multi-stage builds` і `Name your build stages`.

`Use multi-stage builds` каже головне: кожен `FROM` починає новий етап, і з одного етапу в інший можна скопіювати лише
потрібне, залишивши решту позаду. Приклад там на Go: перший етап компілює програму, другий бере тільки готовий файл.
Наш Dockerfile робить те саме, тільки замість програми — тека `dist`. `Name your build stages` пояснює `AS build`: без
імені етап доводиться називати номером, `--from=0`, і номер зламається, коли ви додасте етап на початок.

## Docker: `Dockerfile reference`

**Де читати:** [docs.docker.com/reference/dockerfile](https://docs.docker.com/reference/dockerfile/).

**Що це за текст.** Довідник усіх інструкцій Dockerfile. Він великий, і читати його цілим не треба.

**Якщо часу мало,** прочитайте `FROM`, `COPY` (розділ `COPY --from`), `WORKDIR` і `Automatic platform ARGs in the
global scope`.

Останній розділ пояснює змінну `BUILDPLATFORM`: Docker сам задає її як платформу машини, що збирає образ, а
`TARGETPLATFORM` — як платформу, для якої образ. Саме тому `FROM --platform=$BUILDPLATFORM` у першому етапі запускає
Node на вашій машині навіть для образу під ARM. Розділ `.dockerignore file` пояснює формат файла: один шаблон на
рядок, як у `.gitignore`.

## Docker: `Multi-platform builds`

**Де читати:**
[docs.docker.com/build/building/multi-platform](https://docs.docker.com/build/building/multi-platform/).

**Що це за текст.** Як зібрати один образ для кількох архітектур процесора.

**Якщо часу мало,** прочитайте `Prerequisites` і `Strategies`.

`Prerequisites` — найважливіше для вас: Docker Engine 29 і новіші за замовчуванням використовують сховище образів
containerd, і воно підтримує образи для кількох платформ без жодного налаштування. Лише для старішого Docker потрібен
окремий збирач з драйвером `docker-container`, про який пише план; результат такого збирача не потрапляє до ваших
образів. `Strategies` перелічує три способи: емуляція чужого процесора через QEMU, програму, що покроково імітує інший
процесор, кілька машин різних архітектур і крос-компіляція, тобто збірка на своєму процесорі програми для чужого. Наш
Dockerfile — третій випадок у найпростішій формі: етап збірки біжить на вашій машині, а для ARM лише копіюються готові
файли.

## nginx: `Serve Static Content` і два модулі

**Де читати:**
[docs.nginx.com/nginx/admin-guide/web-server/serving-static-content](https://docs.nginx.com/nginx/admin-guide/web-server/serving-static-content/),
[nginx.org/en/docs/http/ngx_http_core_module.html](https://nginx.org/en/docs/http/ngx_http_core_module.html),
[nginx.org/en/docs/http/ngx_http_headers_module.html](https://nginx.org/en/docs/http/ngx_http_headers_module.html).

**Що це за тексти.** Посібник про віддачу статичних файлів і довідник директив.

**Якщо часу мало,** у посібнику прочитайте `Root Directory and Index Files` і `Trying Several Options`, у довіднику
модуля `ngx_http_core_module` — директиви `location` і `try_files`, у модулі `ngx_http_headers_module` — директиву
`add_header`.

`Trying Several Options` показує `try_files` на прикладах: перевірити файл, теку, а якщо нічого немає — віддати
запасний файл або код. Директива `location` у довіднику описує порядок вибору блока: спершу найдовший збіг серед
префіксів, потім регулярні вирази по черзі, і перший збіг регулярного виразу перемагає. Звідси наш блок `~ \.map$`
спрацьовує навіть для адрес усередині `/assets/`. Директива `add_header` має два важливі речення: заголовок додається
лише до відповідей з кодами 200, 201, 204, 206, 301, 302, 303, 304, 307 і 308, а директиви успадковуються з
попереднього рівня, лише коли на поточному рівні їх немає. Друге речення пояснює блок теорії «add_header у location».

## Kubernetes: `Deployments`

**Де читати:**
[kubernetes.io/docs/concepts/workloads/controllers/deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/).

**Що це за текст.** Головна сторінка про Deployment: як створити, оновити, відкотити.

**Якщо часу мало,** прочитайте `Creating a Deployment`. Розділи про оновлення і відкат знадобляться в день 67.

Розділ починається з прикладу: Deployment `nginx-deployment` з трьома копіями nginx 1.14.2. Його ми запустили дослівно
в кластері `learn`:

Файл `spa/src/lab/f5-d07/docs/nginx-deployment.yaml`, приклад зі сторінки `Deployments` дослівно, запуск з теки `spa`: `kubectl apply -f src/lab/f5-d07/docs/nginx-deployment.yaml`:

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
$ kubectl apply -f src/lab/f5-d07/docs/nginx-deployment.yaml
deployment.apps/nginx-deployment created
$ kubectl get deployments
NAME               READY   UP-TO-DATE   AVAILABLE   AGE
nginx-deployment   0/3     0            0           0s
$ kubectl rollout status deployment/nginx-deployment
Waiting for deployment "nginx-deployment" rollout to finish: 0 of 3 updated replicas are available...
Waiting for deployment "nginx-deployment" rollout to finish: 1 of 3 updated replicas are available...
Waiting for deployment "nginx-deployment" rollout to finish: 2 of 3 updated replicas are available...
deployment "nginx-deployment" successfully rolled out
$ kubectl get deployments
NAME               READY   UP-TO-DATE   AVAILABLE   AGE
nginx-deployment   3/3     3            3           12s
$ kubectl get rs
NAME                          DESIRED   CURRENT   READY   AGE
nginx-deployment-77bc6bd484   3         3         3       13s
$ kubectl get pods --show-labels
NAME                                READY   STATUS    RESTARTS   AGE   LABELS
nginx-deployment-77bc6bd484-f7grj   1/1     Running   0          13s   app=nginx,pod-template-hash=77bc6bd484
nginx-deployment-77bc6bd484-jslxn   1/1     Running   0          13s   app=nginx,pod-template-hash=77bc6bd484
nginx-deployment-77bc6bd484-t94vz   1/1     Running   0          13s   app=nginx,pod-template-hash=77bc6bd484
```

Приклад працює так, як описано. Одразу після `apply` Deployment мав `READY 0/3`: образ ще качався з Docker Hub.
Команди без `-n` працюють у просторі імен `default`, тож цей Deployment не змішався з полицею в просторі `app`. Через
12 секунд — `3/3`. Команда `kubectl get rs` показала ReplicaSet `nginx-deployment-77bc6bd484`, а мітки подів — ще
одну, якої в маніфесті немає: `pod-template-hash=77bc6bd484`. Сторінка пояснює її в тому самому розділі: Deployment
додає цю мітку сам, щоб ReplicaSet різних версій шаблону не плутали поди одне одного. Після досліду ми видалили
Deployment командою `kubectl delete -f`. Повторний запуск через два дні, на свіжому кластері, дав ті самі рядки з
іншими кінцями імен подів; лише колонка `UP-TO-DATE` одразу після `apply` показала 3 замість 0, бо Deployment уже
встиг створити поди, хоч жоден ще не був готовий.

## Kubernetes: `Service` і `Configure Liveness, Readiness and Startup Probes`

**Де читати:**
[kubernetes.io/docs/concepts/services-networking/service](https://kubernetes.io/docs/concepts/services-networking/service/),
[kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/).

**Що це за тексти.** Перший — про Service, стабільну адресу для групи подів. Другий — інструкція з трьох видів
перевірок пода.

**Якщо часу мало,** у першому прочитайте `Defining a Service`, у другому — `Define readiness probes`.

`Defining a Service` показує той самий маніфест, що в нас: `selector` за міткою і `port` з `targetPort`. `Define
readiness probes` пояснює різницю з перевіркою живучості, liveness: невдала перевірка готовності не перезапускає
контейнер, а лише прибирає под з Service, доки він знову не відповість. Блок теорії «Под Running, але не готовий»
показує саме це.

## k3d: `Overview` і `k3d cluster create`

**Де читати:** [k3d.io](https://k3d.io/) і
[k3d.io/stable/usage/commands/k3d_cluster_create](https://k3d.io/stable/usage/commands/k3d_cluster_create/).

**Що це за тексти.** Опис k3d і довідник команди створення кластера.

**Якщо часу мало,** з довідника прочитайте прапорці `-p, --port`, `--kubeconfig-update-default` і
`--kubeconfig-switch-context`.

`--port` знадобиться в день 66: він прокидає порт вашої машини на балансувальник кластера, окремий контейнер k3d,
який приймає запити ззовні і передає їх вузлам. Два прапорці про kubeconfig
керують тим, чи дописує k3d кластер у ваш `~/.kube/config` і чи робить його поточним; за замовчуванням обидва
ввімкнені. Сторінка `Handling Kubeconfigs` показує ще команду `k3d kubeconfig get`, яка друкує налаштування одного
кластера.

## Запитання для перевірки

**1. Яку змінну задає Docker як платформу машини, що збирає образ, і навіщо вона в першому `FROM`?**

<details><summary>Відповідь</summary>

`BUILDPLATFORM`. З нею етап збірки йде на вашій машині навіть для образу під іншу архітектуру.

</details>

**2. Що потрібно, щоб зібрати образ для `linux/arm64` на Docker Engine 29?**

<details><summary>Відповідь</summary>

Нічого додатково: сховище containerd за замовчуванням підтримує образи для кількох платформ. Збирач `docker-container`
потрібен лише для старішого Docker.

</details>

**3. Чому блок `location ~ \.map$` спрацьовує для `/assets/index-We3fmAcV.js.map`, хоча є блок `/assets/`?**

<details><summary>Відповідь</summary>

nginx спершу запам'ятовує найдовший префікс, а потім перевіряє регулярні вирази, і перший збіг регулярного виразу
перемагає.

</details>

**4. Звідки в подів прикладу мітка `pod-template-hash`, якої немає в маніфесті?**

<details><summary>Відповідь</summary>

Її додає Deployment, щоб ReplicaSet різних версій шаблону не плутали поди.

</details>

**5. Що робить невдала перевірка готовності, а що невдала перевірка живучості?**

<details><summary>Відповідь</summary>

Перевірка готовності прибирає под з Service, не перезапускаючи. Перевірка живучості перезапускає контейнер.

</details>
