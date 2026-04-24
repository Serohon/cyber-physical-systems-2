# Лабораторная работа 2: NLP

Задание на 4. Заказчик — провайдер сотовой связи. В рамках повышения удержания пользователей открыта инициатива исследования борьбы со спамом в СМС посредством LLM технологий. Ваша задача — предложить proof-of-concept прототип, иллюстрирующий применимость LLM к распознаванию спама.

## Требования к окружению

Для запуска решения нужен Docker. Дополнительно для проверки внешних скриптов потребуется Python 3.10+.

Убедитесь, что Docker установлен в вашей системе:

```bash
# Проверка версии Docker
docker --version
```

## Установка и запуск

### 1. Сборка и запуск контейнера

Запустите процесс сборки и старта контейнера:

```bash
docker compose up --build -d
```

Контейнер автоматически:
- запускает Ollama;
- подтягивает модель `qwen2.5:0.5b` при первом старте;
- поднимает FastAPI-сервис на порту `8000`.

### 2. Проверка, что сервис поднялся

```bash
docker compose ps
```

Сервис должен быть в статусе `Up`.

### 3. Проверка Ollama по HTTP

```bash
curl -X POST 'http://[::1]:11434/api/generate' \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen2.5:0.5b",
    "prompt": "Классифицируй сообщение как spam или ham: Вы выиграли приз, перейдите по ссылке.",
    "stream": false
  }'
```

В ответ должен прийти JSON с полями `model`, `response`, `done`.

Если на хосте установлен локальный Ollama, `127.0.0.1:11434` может указывать на него, а не на контейнер. В таком случае используйте адрес `http://[::1]:11434`.

### 4. Проверка FastAPI-обертки

```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen2.5:0.5b",
    "prompt": "Классифицируй сообщение как spam или ham: Срочно оплатите долг по ссылке.",
    "stream": false
  }'
```

FastAPI возвращает только полезные поля:
- `model`
- `response`
- `done`

### 5. Проверка внешними скриптами

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 scripts/test_ollama.py
python3 -m pip install requests
python3 scripts/test_fastapi.py
```

Скрипт [scripts/test_ollama.py](scripts/test_ollama.py) отправляет запрос напрямую в Ollama внутри контейнера. Скрипт [scripts/test_fastapi.py](scripts/test_fastapi.py) проверяет FastAPI-эндпоинт.

Если нужно запустить скрипт без активации venv:

```bash
python3 scripts/test_ollama.py
```

## Что реализовано

1. Docker-контейнер с проброшенными портами на сервер Ollama:
- `11434` для Ollama
- `8000` для FastAPI

2. Инференс `qwen2.5:0.5b` через HTTP:
- прямой endpoint Ollama: `POST http://[::1]:11434/api/generate`
- FastAPI-прокси: `POST http://localhost:8000/generate`

3. Скрипт вне контейнера, отправляющий запросы к Ollama:
- [scripts/test_ollama.py](scripts/test_ollama.py)

4. Docstring-документация всех функций:
- все функции в [app/main.py](app/main.py), [scripts/test_ollama.py](scripts/test_ollama.py), [scripts/test_fastapi.py](scripts/test_fastapi.py) снабжены docstring

## Состав репозитория

- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [app/main.py](app/main.py)
- [scripts/test_ollama.py](scripts/test_ollama.py)
- [scripts/test_fastapi.py](scripts/test_fastapi.py)
- [requirements.txt](requirements.txt)
- [README.md](README.md)

## Статус проверки

Проверки на текущем окружении выполнены успешно:
- контейнер собирается и запускается командой `docker compose up -d --build`;
- HTTP-запрос к Ollama (`/api/generate`) возвращает корректный JSON;
- скрипт [scripts/test_ollama.py](scripts/test_ollama.py) выполняется успешно (`exit code 0`);
- скрипт [scripts/test_fastapi.py](scripts/test_fastapi.py) выполняется успешно (`exit code 0`).

## Остановка

```bash
docker compose down
```

Чтобы удалить том с кэшем модели:

```bash
docker compose down -v
```
