# Отчёт по DevOps-проекту «Task Manager»

**Выполнил:** Нелепин Григорий Михайлович  
**Группа:** M4111  
**Репозиторий:** [Imnotnorma1/TasksManeger](https://github.com/Imnotnorma1/TasksManeger)  
**Дата:** 30.12.2026  
**Итоговая версия приложения:** 2.0.0

## 1. Описание архитектуры приложения

### 1.1. Назначение

Task Manager — веб-приложение для управления личными задачами. Пользователь может создавать, просматривать, удалять задачи, изменять их статус выполнения, фильтровать по статусу и отслеживать прогресс. В версии 2.0.0 добавлен поиск задач по названию.

Приложение реализовано по клиент-серверной архитектуре: Frontend отображает интерфейс и обращается к REST API, Backend обрабатывает запросы и работает с PostgreSQL. Схема базы данных управляется миграциями Alembic.

### 1.2. Архитектурная схема

```mermaid
flowchart LR
    U["Браузер пользователя"] -->|"HTTP :30080"| F["Service frontend / NodePort"]
    F --> N1["Frontend / Nginx — 2 Pod"]
    N1 -->|"/api/*"| B["Service backend :8000"]
    B --> A["FastAPI — 2 Pod"]
    A -->|"SQL / asyncpg"| D["Service db :5432"]
    D --> DB[("PostgreSQL / StatefulSet")]
    DB <--> PVC["PVC 2 GiB / local-path"]
    M["Alembic Job"] -->|"Миграции"| D
    P["Prometheus"] -->|"/metrics"| A
    P --> NE["Node Exporter — 2 узла"]
    P --> KSM["kube-state-metrics / kubelet"]
    G["Grafana"] -->|"PromQL"| P
```

Nginx обслуживает собранный Frontend и перенаправляет запросы с префиксом `/api/` в Service Backend. Внутренние сервисы Backend и PostgreSQL имеют тип ClusterIP; с рабочих станций приложение доступно через NodePort Frontend.

### 1.3. Используемые технологии

| Уровень | Технологии | Назначение |
|---|---|---|
| Frontend | React 19.1.0, Vite 6.3.5, Nginx | Интерфейс, обработка пользовательских действий и проксирование API |
| Backend | Python 3.12, FastAPI 0.115.12, Uvicorn | Асинхронный REST API |
| Доступ к данным | SQLAlchemy 2.0.41, asyncpg 0.31.0 | ORM, асинхронные запросы к PostgreSQL |
| Настройки | Pydantic Settings 2.9.1 | Загрузка и валидация переменных окружения |
| База данных | PostgreSQL 16 | Хранение задач |
| Миграции | Alembic | Версионирование схемы базы данных |
| Контейнеризация | Docker, Docker Compose | Сборка образов и локальный запуск |
| Виртуализация | VirtualBox, Ubuntu Server 24.04.5 LTS | Две отдельные виртуальные машины |
| Оркестрация | K3s v1.36.5+k3s1, containerd | Запуск и управление контейнерами в Kubernetes |
| IaC | Terraform (конфигурация требует >= 1.10.0) | Проверка SSH и автоматизированная установка K3s |
| CI/CD | GitHub Actions, GHCR, Argo CD | Сборка, публикация образов и GitOps-развёртывание |
| Мониторинг | Helm, kube-prometheus-stack, Prometheus, Grafana, Node Exporter, kube-state-metrics | Сбор, хранение и визуализация метрик |

### 1.4. Backend и REST API

Backend содержит модули настроек, подключения к базе, ORM-моделей, Pydantic-схем, CRUD-операций и маршрутов FastAPI.

| Метод | Путь | Назначение |
|---|---|---|
| GET | /api/tasks | Получение списка задач |
| POST | /api/tasks | Создание задачи |
| PATCH | /api/tasks/{task_id} | Переключение статуса выполнения |
| DELETE | /api/tasks/{task_id} | Удаление задачи |
| GET | /api/info | Название и версия приложения |
| GET | /health | Проверка доступности Backend и базы данных |
| GET | /metrics | Метрики для Prometheus |

Таблица `tasks` хранит идентификатор, название, состояние выполнения и даты создания/обновления задач. Таблица `alembic_version` хранит текущую ревизию схемы.

Для формирования подключения к БД используются переменные `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER` и `POSTGRES_PASSWORD`.

Версия приложения передаётся через `APP_VERSION`. Файл `alembic.ini` генерируется при запуске контейнера миграций из `alembic.ini.example` и переменных окружения; конфигурация с паролем не включается в Git.

## 2. Git и репозиторий

Исходный код и инфраструктурные конфигурации размещены в публичном репозитории GitHub:

**[https://github.com/Imnotnorma1/TasksManeger](https://github.com/Imnotnorma1/TasksManeger)**

Основная ветка — `master`. В репозитории хранятся исходные коды приложения, Dockerfile, Compose, конфигурации Terraform, Kubernetes, Argo CD, мониторинга и CI/CD.

### 2.1. Структура репозитория (основные файлы)

```text
TasksManeger/
├── .github/workflows/build.yml
├── backend/
├── frontend/
├── alembic/
├── Dockerfile.alembic
├── alembic.ini.example
├── .env.example
├── docker-compose.yaml
├── VERSION
├── terraform/
│   ├── main.tf
│   ├── k3s.tf
│   ├── variables.tf
│   └── outputs.tf
├── k8s/
│   ├── 00-namespace.yaml
│   ├── 10-configmap.yaml
│   ├── 20-postgres.yaml
│   ├── 30-alembic.yaml
│   ├── 40-backend.yaml
│   ├── 50-nginx-config.yaml
│   └── 60-frontend.yaml
├── argocd/
│   ├── project.yaml
│   └── application.yaml
└── monitoring/
    ├── grafana/
    ├── prometheus/
    └── k8s/
        ├── values.yaml
        ├── backend-servicemonitor.yaml
        ├── build_dashboard.py
        └── dashboard/
            ├── kustomization.yaml
            └── task-manager-k8s.json
```

Секретные локальные файлы (`.env`, `alembic.ini`, `terraform.tfvars`, Terraform state, отдельные SSH-ключи) исключаются из Git с помощью `.gitignore`. В кластере пароль PostgreSQL и учётные данные Grafana передаются через объекты Kubernetes Secret.

## 3. Контейнеризация и развёртывание

### 3.1. Docker и Docker Compose

Для локальной разработки используется `docker-compose.yaml`. Он определяет PostgreSQL, Alembic, Backend, Frontend, Prometheus, Grafana и Node Exporter.

Три прикладных образа собираются из Dockerfile проекта: Backend, Frontend и Alembic. Для PostgreSQL и мониторинга используются готовые образы.

Команды локального запуска (после подготовки `.env` по примеру `.env.example`):

```powershell
docker compose up -d --build
docker compose ps
```

Frontend в локальном окружении доступен на `http://127.0.0.1:8080`. Backend — на `http://127.0.0.1:8000`, Grafana — на `http://127.0.0.1:3000`.

Локальный Compose и Kubernetes являются разными окружениями с отдельными экземплярами базы и мониторинга.

### 3.2. Инфраструктура и кластер Kubernetes

На компьютере с Windows в VirtualBox созданы две VM с Ubuntu Server 24.04.5 LTS:

| Узел | Роль | IP-адрес в Host-only сети |
|---|---|---|
| k3s-control | Control Plane / K3s Server | 192.168.56.10 |
| k3s-worker | Worker / K3s Agent | 192.168.56.11 |

Сеть VirtualBox:
- первый адаптер — NAT, необходимый для выхода в интернет, получения пакетов и контейнерных образов;
- второй адаптер — Host-only, сеть 192.168.56.0/24 для SSH из Windows и связи узлов;
- статические адреса узлов используются для подключения K3s Agent к API Server и обмена трафиком Flannel.

```mermaid
flowchart TB
    H["Windows / VirtualBox"] --> LAN["Host-only: 192.168.56.0/24"]
    LAN --> C["k3s-control: 192.168.56.10"]
    LAN --> W["k3s-worker: 192.168.56.11"]
    W -->|"K3s Agent → API :6443"| C
    C --> NAT1["Адаптер NAT"]
    W --> NAT2["Адаптер NAT"]
```

После развёртывания оба узла получили статус `Ready`.

Проверка:

```bash
sudo kubectl get nodes -o wide
```

![Рисунок 1. Два узла Kubernetes](screenshots/00b-k3s-nodes.png)

*Рисунок 1 — Два узла Kubernetes.*

### 3.3. Использование Terraform

Конфигурация в директории [terraform/](https://github.com/Imnotnorma1/TasksManeger/tree/master/terraform) применяется из Windows. Terraform автоматизирует установку и настройку K3s **на предварительно созданных вручную виртуальных машинах**; сами VM и адаптеры VirtualBox не создаются Terraform.

Используются ресурсы `terraform_data` с provisioner `remote-exec` и `file`:
1. Проверка доступности каждого узла через SSH с проверкой ключа сервера.
2. Установка K3s Server на Control Plane, настройка адреса и интерфейса кластера.
3. Передача токена для подключения Worker по SSH в защищённый файл.
4. Установка K3s Agent и подключение к API Server на 192.168.56.10:6443.
5. Проверка состояния сервисов и узлов.

Параметры передаются через переменные Terraform. Токен агента объявлен как sensitive и ephemeral. Приватный ключ SSH и фактические значения секретов хранятся локально.

```powershell
terraform init
terraform plan
terraform apply
```

При первоначальной настройке потребовалась диагностика SSH, авторизации K3s Agent и его запуска. После устранения ошибок итоговое применение Terraform завершилось успешно:

```text
Apply complete! Resources: 1 added, 0 changed, 1 destroyed.

Outputs:

control_ip = "192.168.56.10"
worker_ip = "192.168.56.11"
```

Дополнительная проверка выполнена из каталога `terraform`: команды `terraform state list` и `terraform output` подтвердили наличие четырёх ресурсов и адреса обоих узлов.

![Рисунок 2. Состояние Terraform и выходные значения](screenshots/00a-terraform-state.png)

*Рисунок 2 — Состояние Terraform и выходные значения.*

### 3.4. Развёртывание приложения в Kubernetes

Прикладные ресурсы размещены в namespace `task-manager`.

| Ресурс | Назначение |
|---|---|
| ConfigMap task-manager-config | Несекретные параметры Backend и базы |
| Secret postgres-secret | Пароль базы данных (создаётся отдельно) |
| StatefulSet db | Один экземпляр PostgreSQL, закреплённый за Worker |
| PersistentVolumeClaim postgres-data-db-0 | Постоянное хранилище PostgreSQL, 2 GiB, local-path |
| Service db / db-headless | Доступ к базе внутри кластера |
| Job alembic | Однократное применение миграций для конкретной ревизии |
| Deployment backend | Две реплики FastAPI |
| Service backend | Внутренний доступ к Backend на порту 8000 |
| ConfigMap nginx-config | Конфигурация Nginx для Frontend |
| Deployment frontend | Две реплики Frontend |
| Service frontend | NodePort 30080 для доступа с Windows |

У Backend и Frontend настроена стратегия RollingUpdate, проверки готовности и работоспособности, запросы и ограничения ресурсов. Для размещения реплик используются topology spread constraints с политикой ScheduleAnyway, поэтому распределение между узлами предпочтительно, но не гарантировано.

Миграции выполняются до обновления прикладных Deployment. PostgreSQL хранит данные на постоянном томе; обновление версий Frontend и Backend не требует пересоздания базы данных.

Проверка схемы БД:

```bash
sudo kubectl exec -n task-manager db-0 -- psql -U tasks -d tasks -c '\dt'
sudo kubectl exec -n task-manager db-0 -- psql -U tasks -d tasks -c "SELECT version_num FROM alembic_version;"
```

В базе подтверждены таблицы `tasks` и `alembic_version`, текущая ревизия миграции — `8dcfb25f746d`.

Фактический результат проверки:

```text
public | alembic_version | table | tasks
public | tasks           | table | tasks

 version_num
--------------
 8dcfb25f746d
(1 row)
```

PVC `postgres-data-db-0` был в состоянии `Bound` (2 GiB), а Pod `db-0` — `Running`.

### 3.5. CI/CD и автоматическое обновление приложения

#### Continuous Integration — GitHub Actions

Пайплайн описан в [build.yml](https://github.com/Imnotnorma1/TasksManeger/blob/master/.github/workflows/build.yml).

При изменении прикладного кода или файла VERSION в ветке master выполняется:
1. Получение исходного кода из Git.
2. Параллельная сборка Docker-образов Backend, Frontend и Alembic.
3. Авторизация и публикация образов в GitHub Container Registry (GHCR).
4. Проверка, что исходная ревизия master не изменилась во время сборки.
5. Изменение Kubernetes-манифестов с использованием тегов `sha-<commit>`, имени Job для миграций и значения APP_VERSION из файла VERSION.
6. Создание и отправка коммита с изменёнными манифестами в master.

Образы:

- `ghcr.io/imnotnorma1/tasksmaneger-backend`
- `ghcr.io/imnotnorma1/tasksmaneger-frontend`
- `ghcr.io/imnotnorma1/tasksmaneger-alembic`

Теги по SHA однозначно связывают используемый образ с исходным коммитом. При сборке Git-тега пайплайн также предусматривает публикацию одноимённого тега образа. Пайплайн сборки и публикации не содержит отдельного этапа автоматических тестов.

#### Continuous Delivery — Argo CD

Argo CD использует Git как источник желаемого состояния приложения. Конфигурация [Application](https://github.com/Imnotnorma1/TasksManeger/blob/master/argocd/application.yaml) указывает на ветку master и каталог `k8s`.

Включены:
- автоматическая синхронизация;
- selfHeal для восстановления состояния из Git;
- prune для удаления неактуальных управляемых объектов (StatefulSet базы имеет защитные настройки);
- порядок синхронизации: конфигурация и база (wave -2), Job Alembic (-1), приложение (0).

Первоначальное создание namespace и Secret выполняется отдельно; последующее обновление приложения происходит автоматически. Доступ к UI Argo CD организован через SSH-туннель и kubectl port-forward, без публикации отдельного внешнего административного порта.

```mermaid
flowchart LR
    A["Версия 1.0.0 в кластере"] --> B["Изменение кода + VERSION 2.0.0"]
    B --> C["git push в master"]
    C --> D["GitHub Actions"]
    D --> E["Сборка 3 образов"]
    E --> F["GHCR: sha-коммит"]
    F --> G["Автоматический коммит манифестов"]
    G --> H["Argo CD: auto-sync"]
    H --> I["Alembic Job + RollingUpdate"]
    I --> J["Версия 2.0.0 в кластере"]
```

### 3.6. Подтверждение первоначальной версии 1.0.0

На первом этапе приложение было развёрнуто с версией 1.0.0. Backend и Frontend запускались в двух репликах, PostgreSQL — в одной; Job Alembic успешно завершался. Проверена доступность приложения через NodePort 30080.

Успешный запуск CI базовой версии: [Build and Publish Images — v1.0.0](https://github.com/Imnotnorma1/TasksManeger/actions/runs/52550716010).

Исходная ревизия базовой сборки: `153f35725098280c7f625f10f97dbf9c8c9a02cd`.

![Рисунок 3. Интерфейс Task Manager v1.0.0](screenshots/01-app-v1.png)

*Рисунок 3 — Интерфейс Task Manager v1.0.0.*

![Рисунок 4. Две реплики Backend, две реплики Frontend, PostgreSQL и завершённый Job Alembic до обновления](screenshots/02-kubernetes-v1.png)

*Рисунок 4 — Две реплики Backend, две реплики Frontend, PostgreSQL и завершённый Job Alembic до обновления.*

![Рисунок 5. SHA-теги образов базовой версии и ответ API 1.0.0](screenshots/03-images-v1.png)

*Рисунок 5 — SHA-теги образов базовой версии и ответ API 1.0.0.*

![Рисунок 6. Argo CD до обновления](screenshots/04-argocd-v1.png)

*Рисунок 6 — Argo CD до обновления.*

![Рисунок 7. GitHub Actions: успешная сборка базовой версии и обновление манифестов за 39 с](screenshots/05-pipeline-v1.png)

*Рисунок 7 — GitHub Actions: успешная сборка базовой версии и обновление манифестов за 39 с.*

### 3.7. Обновление до версии 2.0.0 без ручного изменения кластера

Для демонстрации обновления в Frontend добавлен поиск задач по названию, обновлены стили и файл VERSION (с 1.0.0 на 2.0.0).

Исходный коммит: [e2a48223c33fa61498235f859635ec9796ba2a00](https://github.com/Imnotnorma1/TasksManeger/commit/e2a48223c33fa61498235f859635ec9796ba2a00).

После git push:
- GitHub Actions успешно собрал и опубликовал три образа с тегом исходного коммита.
- Job Update Kubernetes manifests автоматически обновил Git-манифесты.
- Argo CD обнаружил изменение манифестов и автоматически синхронизировал приложение.
- Новые экземпляры Backend и Frontend были развёрнуты без ручного изменения ресурсов приложения в Kubernetes.

[Успешный запуск CI/CD версии 2.0.0 — Release v2.0.0 - add task search](https://github.com/Imnotnorma1/TasksManeger/actions/runs/52554473960).

![Рисунок 8. GitHub Actions: успешный запуск Release v2.0.0 — add task search за 41 с](screenshots/07-pipeline-v2.png)

*Рисунок 8 — GitHub Actions: успешный запуск Release v2.0.0 — add task search за 41 с.*

Проверка актуального состояния:

```bash
sudo kubectl get pods -n task-manager -o wide
sudo kubectl get deployments -n task-manager -o custom-columns='NAME:.metadata.name,IMAGE:.spec.template.spec.containers[0].image'
sudo kubectl get jobs -n task-manager
sudo kubectl get applications -n argocd
```

В актуальных Git-манифестах Backend, Frontend и Alembic имеют тег `sha-e2a48223c33fa61498235f859635ec9796ba2a00`; APP_VERSION установлен в 2.0.0.

![Рисунок 9. Новые SHA-теги Backend и Frontend; работающие Pod и завершённый Job Alembic](screenshots/09-kubernetes-v2.png)

*Рисунок 9 — Новые SHA-теги Backend и Frontend; работающие Pod и завершённый Job Alembic.*

![Рисунок 10. Argo CD после релиза 2.0.0: Healthy, Synced и Sync OK](screenshots/10-argocd-v2.png)

*Рисунок 10 — Argo CD после релиза 2.0.0: Healthy, Synced и Sync OK.*

На снимке последнее успешное развёртывание содержит комментарий `Deploy 2.0.0` (ревизия манифестов `80b3274`). Текущая синхронизированная ревизия master — `02f88e8`, поскольку после релиза в репозиторий был добавлен дашборд мониторинга. Это не меняет версию приложения.

Окончательная проверка версии через API:

```bash
curl http://192.168.56.10:30080/api/info
```

Фактически полученный ответ:

```json
{"name":"Task Manager","version":"2.0.0"}
```

![Рисунок 11. Ответ API с версией 2.0.0](screenshots/12-api-v2.png)

*Рисунок 11 — Ответ API с версией 2.0.0.*

![Рисунок 12. Task Manager 2.0.0: результат поиска по запросу «уб»](screenshots/14-search-v2.png)

*Рисунок 12 — Task Manager 2.0.0: результат поиска по запросу «уб».*

В версии 2.0.0 поиск проверен на трёх ранее созданных задачах: при вводе «уб» в поле поиска отображается только задача «Убраться дома». В интерфейсе видна версия v2.0.0 и сохранённая статистика: всего три задачи, две в работе, одна выполнена. Данные, созданные до обновления, сохранились.

Таким образом, смена версии подтверждается исходным коммитом, историей пайплайна, обновлёнными манифестами и ответом API. Пользовательская версия хранится в VERSION, а развёртываемая ревизия образов — в SHA-тегах.

## 4. Мониторинг

### 4.1. Развёртывание централизованного мониторинга

В отдельном namespace `monitoring` установлен Helm-чарт `prometheus-community/kube-prometheus-stack` версии 96.11.1. Helm-клиент версии 4.3.3 установлен на Control Plane.

Файл конфигурации: [monitoring/k8s/values.yaml](https://github.com/Imnotnorma1/TasksManeger/blob/master/monitoring/k8s/values.yaml).

Команда установки после подготовки namespace, Secret Grafana и репозитория Helm:

```bash
sudo helm upgrade --install monitoring \
  prometheus-community/kube-prometheus-stack \
  --version 96.11.1 \
  --namespace monitoring \
  --values monitoring/k8s/values.yaml \
  --kubeconfig /etc/rancher/k3s/k3s.yaml \
  --wait=legacy \
  --timeout 15m
```

При первом запуске установка Helm была отменена на этапе ожидания. Повторный запуск с `--wait=legacy` привёл к запуску всех необходимых компонентов. В Kubernetes установлена одна общая система мониторинга; конфигурации Compose сохранены для локальной разработки.

| Компонент | Назначение | Наблюдавшееся состояние |
|---|---|---|
| Grafana | Дашборды и PromQL | 3/3 Running |
| Prometheus | Сбор метрик и TSDB | 2/2 Running |
| Prometheus Operator | Управление Prometheus и ServiceMonitor | 1/1 Running |
| kube-state-metrics | Состояние объектов Kubernetes | 1/1 Running |
| Node Exporter | Метрики ОС Control Plane и Worker | 2 Pod, каждый 1/1 Running |

Prometheus настроен на хранение данных до двух суток с ограничением retentionSize 2 GB. В конфигурации для Prometheus запрошен PVC 5 GiB, для Grafana — PVC 1 GiB (local-path). Сбор метрик выполняется каждые 30 секунд.

Проверка инфраструктуры мониторинга:

```bash
sudo helm list -n monitoring --kubeconfig /etc/rancher/k3s/k3s.yaml
sudo kubectl get pods -n monitoring -o wide
```

![Рисунок 13. Helm: monitoring, ревизия 2, статус deployed, чарт kube-prometheus-stack 96.11.1](screenshots/16-monitoring-helm.png)

*Рисунок 13 — Helm: monitoring, ревизия 2, статус deployed, чарт kube-prometheus-stack 96.11.1.*

![Рисунок 14. Шесть работающих Pod системы мониторинга, без перезапусков на момент проверки](screenshots/15-monitoring-pods.png)

*Рисунок 14 — Шесть работающих Pod системы мониторинга, без перезапусков на момент проверки.*

Grafana доступна с Windows по адресу `http://127.0.0.1:13000` через SSH-туннель PuTTY. На k3s-control запущен проброс:

```bash
sudo kubectl port-forward -n monitoring deployment/monitoring-grafana 3000:3000
```

### 4.2. Метрики кластера Kubernetes

Стандартные дашборды kube-prometheus-stack позволяют отслеживать ресурсы кластера, отдельные узлы, namespace и Pod.

Доступные стандартные дашборды:
- Kubernetes / Compute Resources / Cluster;
- Kubernetes / Compute Resources / Nodes Overview;
- Kubernetes / Compute Resources / Namespace (Pods), фильтр `task-manager`.

![Рисунок 15. Ресурсы всего кластера Kubernetes](screenshots/18-kubernetes-cluster.png)

*Рисунок 15 — Ресурсы всего кластера Kubernetes.*

![Рисунок 16. Ресурсы узлов Kubernetes](screenshots/19-kubernetes-nodes.png)

*Рисунок 16 — Ресурсы узлов Kubernetes.*

На момент фиксации общий дашборд показывал загрузку CPU 4,43% и использование памяти 25,4%. Nodes Overview отображал два узла Kubernetes и 24 Pod. Метрики приведены как снимок состояния учебного стенда, а не результат нагрузочного теста.

### 4.3. Метрики виртуальных машин

Node Exporter развёрнут как DaemonSet. По одному Pod работает на каждом узле: 192.168.56.10 (Control Plane) и 192.168.56.11 (Worker).

В Grafana доступны графики загрузки CPU, использования оперативной памяти и дискового пространства. Для каждого узла также доступны сетевые и дополнительные системные метрики.

Примеры PromQL-запросов:

**Загрузка процессора, %:**

```promql
100 * (1 - avg by(instance)(rate(node_cpu_seconds_total{mode="idle"}[5m])))
```

**Использование RAM, %:**

```promql
100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)
```

**Использование корневого диска, %:**

```promql
100 * (1 - node_filesystem_avail_bytes{mountpoint="/"} / node_filesystem_size_bytes{mountpoint="/"})
```

![Рисунок 17. CPU, RAM и диск k3s-control](screenshots/21-node-exporter-control.png)

*Рисунок 17 — CPU, RAM и диск k3s-control.*

Метрики Worker отображаются вместе с метриками Control Plane на собственном дашборде приложения (раздел 4.5).

### 4.4. Метрики приложения Task Manager

Backend предоставляет endpoint `/metrics` с помощью prometheus-fastapi-instrumentator.

Чтобы подключить его к кластерному Prometheus, создан [ServiceMonitor task-manager-backend](https://github.com/Imnotnorma1/TasksManeger/blob/master/monitoring/k8s/backend-servicemonitor.yaml) в namespace monitoring. Он выбирает Service с меткой app: backend в task-manager и собирает метрики с порта http по пути /metrics каждые 30 секунд.

Проверка:

```bash
sudo kubectl get servicemonitors -n monitoring
```

![Рисунок 18. ServiceMonitor task-manager-backend зарегистрирован в namespace monitoring](screenshots/23a-servicemonitor.png)

*Рисунок 18 — ServiceMonitor task-manager-backend зарегистрирован в namespace monitoring.*

Запрос в Grafana Explore:

```promql
up{namespace="task-manager", service="backend"}
```

При проверке получены две серии со значением 1:

| Instance на момент проверки | Значение up |
|---|---:|
| 10.42.0.17:8000 | 1 |
| 10.42.1.16:8000 | 1 |

Это подтверждает сбор метрик с обеих реплик Backend. Адреса Pod могут изменяться при обновлениях.

![Рисунок 19. Обе реплики Backend отдают метрики](screenshots/23-backend-metrics.png)

*Рисунок 19 — Обе реплики Backend отдают метрики.*

### 4.5. Собственный дашборд приложения

Для Kubernetes адаптирован исходный дашборд Docker Compose. Дашборд [Task Manager — Kubernetes](https://github.com/Imnotnorma1/TasksManeger/blob/master/monitoring/k8s/dashboard/task-manager-k8s.json) содержит 13 панелей:
- доступность метрик Backend;
- готовность Pod PostgreSQL (не отдельная SQL-проверка);
- доступные и требуемые реплики;
- использование CPU, RAM и корневого диска по узлам;
- частота HTTP-запросов, средняя задержка, ошибки HTTP 5xx.

Бизнес-метрики количества задач не включены, поскольку текущий Backend их не экспортирует. Используются фактически поддерживаемые HTTP-метрики Instrumentator и метрики Kubernetes/Node Exporter. Служебные запросы к /health, /metrics и /api/info исключены из статистики пользовательского API.

Дашборд хранится в Git и загружается декларативно через Kustomize, генерирующий ConfigMap с меткой grafana_dashboard. Helm-релиз предоставляет sidecar для автоматического обнаружения таких ConfigMap.

```bash
sudo kubectl apply -f monitoring/k8s/backend-servicemonitor.yaml
sudo kubectl apply -k monitoring/k8s/dashboard
sudo kubectl get configmap task-manager-dashboard -n monitoring
```

![Рисунок 20. Создание и проверка ConfigMap task-manager-dashboard с помощью Kustomize](screenshots/24a-dashboard-configmap.png)

*Рисунок 20 — Создание и проверка ConfigMap task-manager-dashboard с помощью Kustomize.*

![Рисунок 21. Собственный дашборд Task Manager — Kubernetes](screenshots/24-task-manager-dashboard.png)

*Рисунок 21 — Собственный дашборд Task Manager — Kubernetes.*

На момент проверки дашборд показывал доступность метрик Backend (`UP`), готовность Pod PostgreSQL (`UP`) и совпадение количества доступных и требуемых реплик Backend (2 из 2).

| Узел | CPU | RAM | Корневой диск |
|---|---:|---:|---:|
| k3s-control (192.168.56.10) | 16,0% | 33,0% | 53,1% |
| k3s-worker (192.168.56.11) | 13,4% | 19,0% | 48,0% |

Панели частоты запросов и средней задержки API также отображают собранные данные. Измерения относятся к моменту создания снимка, а не к длительному нагрузочному тестированию.

### 4.6. Алерты

Настройка Alertmanager и уведомлений не выполнялась, поскольку это дополнительное, а не обязательное требование ТЗ. В Kubernetes Alertmanager отключён. Стандартные правила Prometheus сохранены для работы готовых дашбордов, а существующие файлы локального Compose не удалялись.

## 5. Результаты и соответствие техническому заданию

| Требование | Реализация |
|---|---|
| Описание архитектуры | Frontend, Backend, PostgreSQL, REST API, схемы взаимодействия — раздел 1 |
| Git, исходный код, инфраструктурные манифесты | GitHub, ветка master |
| Контейнеризация | Docker, Docker Compose, образы Backend, Frontend и Alembic |
| Кластер из двух машин | K3s Control Plane и Worker |
| Terraform | Автоматизированное развёртывание K3s на подготовленных VM |
| CI/CD в Git | GitHub Actions, GHCR и Argo CD |
| Автоматическое обновление и версионирование | 1.0.0 → 2.0.0; SHA-теги образов; VERSION и GitOps |
| Метрики кластера | kube-state-metrics, kubelet, Prometheus и Grafana |
| Мониторинг CPU, RAM, диска | Node Exporter на двух узлах и дашборды Grafana |
| Дополнительно: мониторинг приложения | ServiceMonitor, PromQL и собственный дашборд |
| Дополнительно: алерты | Не настраивались |

Для учебного стенда реализована автоматическая доставка новой версии приложения от изменения кода до запуска в работающем Kubernetes-кластере. Система мониторинга собирает метрики обеих виртуальных машин, объектов Kubernetes и Backend.

Стенд не является отказоустойчивой production-инфраструктурой: используется один Control Plane и один экземпляр PostgreSQL с локальным томом. Terraform не создаёт виртуальные машины, а настраивает K3s на готовых VM; отдельный этап автоматических тестов в CI отсутствует. Мониторинг устанавливается через Helm и kubectl/Kustomize отдельно от Argo CD Application приложения.

Итоговый результат — работающее приложение Task Manager версии 2.0.0 с контейнеризацией, CI/CD, GitOps-развёртыванием и централизованным мониторингом.
