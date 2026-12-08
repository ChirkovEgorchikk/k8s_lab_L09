# Лабораторная работа №9 — Kubernetes Basics

## Тема работы

Развёртывание многоконтейнерного приложения Flask + Redis в кластере Kubernetes с использованием Minikube.

## Цель работы

Изучить основные принципы работы Kubernetes, развернуть приложение со счётчиком посещений, настроить балансировку нагрузки между репликами и выполнить обновление приложения с использованием стратегии Rolling Update.

## 1. Архитектура приложения

В рамках лабораторной работы приложение Flask + Redis из лабораторной работы №8 переносится в кластер Kubernetes.

Архитектура включает следующие компоненты:

- Deployment Flask — пять реплик веб-приложения.
- Deployment Redis — одна реплика базы данных.
- Service LoadBalancer — распределение входящих запросов между репликами Flask.
- Service ClusterIP — предоставление доступа к Redis внутри кластера.

Все реплики Flask используют одну базу данных Redis, благодаря чему обеспечивается общий счётчик посещений независимо от того, какая реплика обрабатывает запрос.

## 2. Подготовка кластера Kubernetes

Для развёртывания локального кластера используется Minikube с Docker-драйвером.

Запуск кластера:

```bash
minikube start --driver=docker --cpus=2 --memory=3072
```

Проверка состояния кластера:

```bash
minikube status
kubectl get nodes
```

### Скриншот №1. Проверка состояния Minikube

<img width="1256" height="725" alt="Снимок экрана 2026-12-09 032257" src="https://github.com/user-attachments/assets/5eb7eb94-e729-4423-bcef-7d415462d5d4" />


## 3. Подготовка приложения Flask + Redis

В качестве основы используется приложение из лабораторной работы №8.

Приложение выполняет следующие функции:

- Увеличивает счётчик посещений при обращении к главной странице.
- Хранит значение счётчика в Redis.
- Отображает имя Pod, обработавшего запрос.
- Отображает текущую версию приложения.
- Предоставляет endpoint `/health` для проверки готовности приложения.

Исходный код приложения расположен в каталоге `flask_redis`.

## 4. Сборка и загрузка Docker-образов

Сборка образа первой версии приложения:

```bash
docker build -t flask:v1 flask_redis/
```

Получение образа Redis:

```bash
docker pull redis:7-alpine
```

Загрузка образов в Minikube:

```bash
minikube image load flask:v1
minikube image load redis:7-alpine
```

Проверка наличия образов внутри кластера:

```bash
minikube image ls | grep -E 'flask|redis'
```

### Скриншот №2. Образы приложения внутри Minikube

<img width="1256" height="80" alt="Снимок экрана 2026-12-09 034329" src="https://github.com/user-attachments/assets/f9c734dd-e00d-4815-a2de-845456714405" />


## 5. Создание манифестов Kubernetes

Конфигурационные файлы Kubernetes находятся в каталоге `flask_redis_k8s`.

| Файл | Назначение |
|---|---|
| `flask.yml` | Deployment Flask с пятью репликами |
| `flask-service.yml` | Service типа LoadBalancer |
| `redis.yml` | Deployment Redis |
| `redis-service.yml` | Service типа ClusterIP |

Для взаимодействия компонентов используются метки Labels и селекторы Selectors.

Flask подключается к Redis по DNS-имени `redis` на порту 6379.

## 6. Развёртывание приложения

Проверка синтаксиса манифестов:

```bash
kubectl apply --dry-run=client -f flask_redis_k8s/
```

Применение манифестов:

```bash
kubectl apply -f flask_redis_k8s/
```

Проверка состояния Pod:

```bash
kubectl get pods
```

В результате развёртываются пять реплик Flask и одна реплика Redis.

### Скриншот №3. Запущенные Pod

<img width="1245" height="646" alt="Снимок экрана 2026-12-09 042813" src="https://github.com/user-attachments/assets/aba5b054-e779-45d7-9588-f03ad4ee71a3" />


Проверка Deployment и ReplicaSet:

```bash
kubectl get deployments
kubectl get replicasets
```

Deployment обеспечивает поддержание заданного количества реплик приложения.

### Скриншот №4. Состояние Deployment и ReplicaSet

<img width="1078" height="291" alt="Снимок экрана 2026-12-09 035631" src="https://github.com/user-attachments/assets/957b12a1-82f1-4988-b126-499883d02891" />


## 7. Настройка сетевых сервисов

Для доступа к веб-приложению используется Service типа LoadBalancer.

Основные параметры сетевых сервисов:

| Сервис | Тип | Порт сервиса | Порт контейнера |
|---|---|---:|---:|
| service-devops | LoadBalancer | 8000 | 5000 |
| redis | ClusterIP | 6379 | 6379 |

Redis доступен только внутри кластера Kubernetes.

Для предоставления внешнего доступа к Flask запускается туннель Minikube
в отдельном терминале:

```bash
minikube tunnel
```

Проверка сетевых сервисов:

```bash
kubectl get services
```

### Скриншот №5. LoadBalancer и ClusterIP

<img width="874" height="156" alt="Снимок экрана 2026-12-09 035858" src="https://github.com/user-attachments/assets/e229d71d-6472-4798-bf23-b2c0701a6a69" />


## 8. Проверка балансировки нагрузки

Получение внешнего IP-адреса приложения:

```bash
EXTERNAL_IP=$(kubectl get svc service-devops -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
```

Выполнение нескольких HTTP-запросов:

```bash
for i in $(seq 1 10); do
    curl -s "http://${EXTERNAL_IP}:8000/"
    echo "-------------------------"
done
```

При выполнении запросов отображаются:

- Текущее количество посещений.
- Имя Pod, обработавшего запрос.
- Версия приложения.

Общий счётчик посещений хранится в Redis. Благодаря этому его значение увеличивается при обращении к различным репликам Flask.

### Скриншот №6. Проверка распределения запросов между репликами

<img width="1266" height="891" alt="Снимок экрана 2026-12-09 040648" src="https://github.com/user-attachments/assets/d1ee9c2a-9128-430c-bd9e-ccb57629fffc" />
<img width="1259" height="284" alt="Снимок экрана 2026-12-09 040659" src="https://github.com/user-attachments/assets/881da11c-d0c5-4a0d-8d09-3a22bda14b8d" />


Проверка значения счётчика непосредственно в Redis:

```bash
kubectl exec deployment/redis -- redis-cli GET hits
```

## 9. Проверка первой версии приложения

Первая версия приложения использует Docker-образ `flask:v1`.

Приложение отображает приветствие, количество посещений, имя текущего Pod и версию приложения.

Адрес для доступа:

```text
http://EXTERNAL_IP:8000
```

Вместо EXTERNAL_IP используется адрес, назначенный сервису LoadBalancer.

## 10. Обновление приложения — Rolling Update

Для демонстрации обновления приложения в исходном коде Flask изменяется версия приложения с v1 на v2.

Первая версия:

```python
APP_VERSION = "v1"
```

Вторая версия:

```python
APP_VERSION = "v2"
```

Выполняется сборка нового Docker-образа:

```bash
docker build -t flask:v2 flask_redis/
```

Новая версия загружается в Minikube:

```bash
minikube image load flask:v2
```

Проверка наличия обеих версий:

```bash
minikube image ls | grep flask
```

### Скриншот №8. Образы Flask версий v1 и v2

<img width="1213" height="79" alt="Снимок экрана 2026-12-09 042040" src="https://github.com/user-attachments/assets/90466e24-8977-4b33-9df6-6a5ad0617835" />


Обновление Deployment:

```bash
kubectl set image deployment/flask-app flask=flask:v2
```

Проверка процесса обновления:

```bash
kubectl rollout status deployment/flask-app
```

Проверка состояния новых Pod:

```bash
kubectl get pods
kubectl get replicasets
```

При использовании Rolling Update Kubernetes постепенно заменяет старые реплики приложения новыми.

### Скриншот №9. Результат выполнения Rolling Update

<img width="1245" height="646" alt="Снимок экрана 2026-12-09 042813" src="https://github.com/user-attachments/assets/f3dc768a-e948-4209-9382-a718db1be0d5" />


## 11. Проверка обновлённого приложения

После завершения Rolling Update выполняется повторное обращение к веб-приложению:

```bash
curl "http://${EXTERNAL_IP}:8000/"
```

Обновлённое приложение отображает версию v2 и имя нового Pod.

При обновлении Flask база данных Redis не пересоздаётся, благодаря чему значение счётчика посещений сохраняется.

### Скриншот №10. Работа приложения версии v2

<img width="1231" height="106" alt="Снимок экрана 2026-12-09 042915" src="https://github.com/user-attachments/assets/285b0b6b-ed96-42ee-8d35-17f642348e0a" />


## 12. Структура проекта

```text
k8s_lab_L09/
├── flask_redis/
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
├── flask_redis_k8s/
│   ├── flask.yml
│   ├── flask-service.yml
│   ├── redis.yml
│   └── redis-service.yml
├── screenshots/
└── README.md
```

## 13. Повторный запуск приложения

В репозитории представлена итоговая версия приложения v2.

Для развёртывания итоговой версии необходимо выполнить:

```bash
minikube start
docker build -t flask:v2 flask_redis/
docker pull redis:7-alpine
minikube image load flask:v2
minikube image load redis:7-alpine
kubectl apply -f flask_redis_k8s/
```

В отдельном терминале:

```bash
minikube tunnel
```

Проверка состояния ресурсов:

```bash
kubectl get pods
kubectl get deployments
kubectl get services
```

## 14. Остановка кластера

Для остановки Minikube с сохранением ресурсов кластера:

```bash
minikube stop
```

## Вывод

В ходе лабораторной работы были изучены основные принципы контейнерной оркестрации с использованием Kubernetes.
