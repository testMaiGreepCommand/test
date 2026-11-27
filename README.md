# Отчёт по лабораторной работе №1: Docker — контейнеризация приложений

**Образ на Docker Hub:** https://hub.docker.com/repository/docker/timmimrog/ai-remote-bot/

## Цель работы

Научиться создавать Docker-образы для собственных приложений, работать с Docker Hub и контейнеризировать существующие проекты.

### Часть 1. Основные команды Docker

| Команда | Что делает |
| --- | --- |
| `docker run` | создаёт и запускает новый контейнер из образа (`-d` фон, `-it` терминал, `--name` имя, `-p` порт, `-v` том, `-e` переменная, `--rm` автоудаление) |
| `docker ps` | список запущенных контейнеров (`-a` — все, включая остановленные) |
| `docker stop` / `docker start` | останавливает / снова запускает существующий контейнер |
| `docker exec` | выполняет команду внутри запущенного контейнера (`-it` — интерактивно) |
| `docker logs` | выводит логи контейнера (`-f` — в реальном времени) |
| `docker rm` / `docker rmi` | удаляет контейнер / образ |
| `docker images` | список локальных образов |
| `docker pull` | скачивает образ из registry |
| `docker build` | собирает образ из Dockerfile (`-t имя:тег`) |
| `docker attach` | подключается к основному процессу контейнера |
| `docker inspect` | подробная информация об объекте в JSON (`--format` — одно поле) |

#### Задание 1.1. Работа с командами

| Команда | Что делает | Где использовали в проекте |
| --- | --- | --- |
| `docker images` | показывает образы и их размер | проверили образы `ai-remote-bot` и `ai_remote-bot` (около 1,3 ГБ до `.dockerignore`) |
| `docker run -d --name my-bot --env-file .env --restart unless-stopped -v "$(pwd)/src:/app/src:ro" -v "$(pwd)/data:/app/data" -v hf_cache:/home/appuser/.cache/huggingface ai-remote-bot:1.0.0` | запускает контейнер с bind mount | основной способ запуска |
| `docker ps` | показывает статус контейнера | проверка, что `my-bot` в состоянии Up |
| `docker logs -f my-bot` | логи в реальном времени | в логах видно «Бот запущен» |
| `docker restart my-bot` | перезапускает контейнер | применить правки из `src/` без пересборки |
| `docker stop my-bot` / `docker rm my-bot` | останавливает и удаляет контейнер | перед перезапуском |
| `docker rm -f my-bot` | удаляет контейнер, даже запущенный | убрать старый контейнер |
| `docker rmi ai-remote-bot:1.0.0` | удаляет образ | убрать лишнюю копию образа |
| `docker system df`, `docker builder prune -f`, `wsl --shutdown` | показывает занятое место, чистит кэш сборки, перезапускает WSL | при ошибке `read-only file system` в Docker Desktop |
| `docker login`, `docker build`, `docker tag`, `docker push` | вход, сборка, тегирование, загрузка на Docker Hub | публикация образа |


### Часть 2. Создание Dockerfile

| Инструкция | Что делает |
| --- | --- |
| `FROM` | задаёт базовый образ |
| `WORKDIR` | рабочая директория внутри образа |
| `COPY` | копирует файлы с хоста в образ |
| `RUN` | выполняет команду при сборке (например, ставит зависимости) |
| `CMD` | команда по умолчанию при запуске, легко переопределяется |
| `ENTRYPOINT` | основная команда контейнера, аргументы запуска добавляются к ней |
| `EXPOSE` | документирует порт (публикует его только `-p`) |
| `ENV` | задаёт переменные окружения |

#### Задание 2.1.

Команды:

```
docker build -t my-first-app .
docker run my-first-app
```
Пример для простейшего приложения докера

`build` собирает образ из Dockerfile в текущей папке, `run` запускает контейнер, который печатает две строки.

#### Задание 2.2

```
docker build -t ai-remote-bot:1.0.0 .
```
порт не нужен, тк бот обращается к серверам

Если бы приложению нужен был порт, команды были бы такими (порт задаёт само приложение):
```
docker build -t flask-app .
docker run -d -p {порт}:{порт} flask-app
```
-d запускает в фоне, -p пробрасывает порт хоста в контейнер. Проверка: открыть http://localhost:{порт} в браузере.

**Мой Dockerfile:**
```
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd -m appuser \
    && mkdir -p /home/appuser/.cache/huggingface \
    && chown -R appuser:appuser /home/appuser/.cache

COPY --chown=appuser:appuser . .

USER appuser

CMD ["python", "main.py"]
```


### Часть 3. Отладка контейнеров

| Приём | Команда | Что делает |
| --- | --- | --- |
| Логи | `docker logs -f <контейнер>` | показывает вывод приложения, в том числе причину падения |
| Вход в контейнер | `docker exec -it <контейнер> /bin/sh` | даёт терминал внутри работающего контейнера |
| Разовая команда | `docker exec <контейнер> <команда>` | запускает команду внутри и возвращает вывод |
| Информация | `docker inspect <контейнер>` | показывает конфигурацию, код выхода, примонтированные тома |
| Нагрузка | `docker stats` | показывает CPU и память в реальном времени |
| Упавший контейнер | `docker run -it --entrypoint /bin/sh <образ>` | запускает образ с оболочкой вместо основной команды |

### Часть 4. Docker Hub

| Задание | Команды | Что делает |
| --- | --- | --- |
| 6.1 Вход | `docker login`, `docker info`, `docker logout` | входит в Docker Hub, показывает текущего пользователя, выходит |
| 6.2 Теги | `docker tag исходный логин/имя:тег` | добавляет ещё одно имя и тег тому же образу |
| 6.3 Загрузка | `docker push логин/имя:тег` | отправляет образ на Docker Hub |
| 6.4 Скачивание | `docker pull логин/имя:тег` | скачивает образ из реестра |

#### Задание 4.5. Полный цикл

| Шаг | Команда | Что делает | Результат |
| --- | --- | --- | --- |
| 1 | `docker login` | входит в аккаунт |  |
| 2 | `docker build -t логин/hello-docker:1.0.0 .` | собирает образ с нужным именем |  |
| 3 | `docker tag логин/hello-docker:1.0.0 логин/hello-docker:latest` | создаёт второй тег |  |
| 4 | `docker push` для обоих тегов | загружает образ |  |
| 5 | `docker rmi` для обоих тегов | удаляет локальные копии |  |
| 6 | `docker pull логин/hello-docker:latest` | скачивает заново |  |
| 7 | `docker run логин/hello-docker:latest` | проверяет, что образ работает |  |


![img_3.png](img_3.png)

**Скриншот страницы репозитория:**

![img_4.png](img_4.png)

### Часть 5. Оптимизация образов

| Техника | Зачем |
| --- | --- |
| Базовый образ slim или alpine | меньше размер |
| Объединение команд `RUN` через `&&` | меньше слоёв, кэш чистится в том же слое |
| `pip install --no-cache-dir` | pip не хранит кэш внутри образа |
| `.dockerignore` | в образ не попадает лишнее |
| Порядок инструкций | зависимости раньше кода, поэтому слои кэшируются |

```
RUN useradd -m appuser \
    && mkdir -p /home/appuser/.cache/huggingface \
    && chown -R appuser:appuser /home/appuser/.cache
```
**dockerignore**
```
.git
.env
venv/
.venv/
env/
__pycache__/
*.pyc
data/
*.log
.idea/
.vscode/
```

### Часть 6. Bind mounts для разработки

| Аспект | Bind mount | Volume |
| --- | --- | --- |
| Где хранится | любая папка хоста | управляется Docker |
| Синтаксис | `-v /путь/на/хосте:/путь` | `-v имя:/путь` |
| Когда использовать | разработка, конфиги | продакшен, данные |

Запуск с bind mount через обычный `docker run`:

```bash
docker run -d \
  --name my-bot \
  --env-file .env \
  --restart unless-stopped \
  -v "$(pwd)/src:/app/src:ro" \
  -v "$(pwd)/data:/app/data" \
  -v hf_cache:/home/appuser/.cache/huggingface \
  ai-remote-bot:1.0.0
```
Эта команда позволяет запустить с подстановкой переменных окружения. Это нобходимо, тк env е смонтировоан в образ

![img_15.png](img_15.png)
Мы можемем меня файлы, которые переданы в bind mount, без нужды пересобирать образ
```python
async def setup():
    print("Some change, no rebuild need") # добавили строчку кода
    print("Setting up your agent")
    agent = await client.beta.agents.create(
        name="Coding Assistant",
        model="claude-opus-5-5",
        system=f"You are a helpful coding assistant. Write clean, well-documented code.\n"+"\n".join(sys_promts),
        tools=[
            {"type": "agent_toolset_20260401"},
        ],
    )
    print(f"Agent ID: {agent.id}, version: {agent.version}")
```

![img_16.png](img_16.png)
- `$(pwd)/src:/app/src:ro` и `$(pwd)/data:/app/data` — bind mount (код и данные с хоста)
- `hf_cache:/home/appuser/.cache/huggingface` — named volume (кэш моделей, чтобы не скачивать заново)

```python
```


### 1. Описание проекта

**Название и назначение:**
ai-remote-bot. Доступ к клоду через телеграмм

**Технологии (язык, основные библиотеки):**
Python, aiogram 3.0, anthropic 

**Структура проекта**

```
ai_remote/
├── main.py
├── src/
│   ├── bot.py
│   ├── conn.py
│   └── models.py
├── data/
├── requirements.txt
├── Dockerfile
├── .dockerignore
└── .env            (в образ и в репозиторий не попадает)
```

### 2. Dockerfile

**Содержимое:** 
```
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd -m appuser \
    && mkdir -p /home/appuser/.cache/huggingface \
    && chown -R appuser:appuser /home/appuser/.cache

COPY --chown=appuser:appuser . .

USER appuser

CMD ["python", "main.py"]

```

| Инструкция | Зачем она здесь |
| --- | --- |
| `FROM python:3.12-slim` | лёгкий базовый образ, конкретная версия вместо latest |
| `ENV PYTHONUNBUFFERED=1` | логи сразу попадают в `docker logs` |
| `WORKDIR /app` | рабочая папка приложения |
| `COPY requirements.txt` и `RUN pip install --no-cache-dir` | зависимости ставятся до копирования кода, слой кэшируется, pip не хранит кэш |
| `RUN useradd ... chown` | непривилегированный пользователь и папка кэша для моделей Hugging Face |
| `COPY --chown=appuser:appuser . .` | код копируется последним, права сразу выдаются нужному пользователю |
| `USER appuser` | процесс работает не от root |
| `CMD` в JSON-формате | запуск `main.py`, сигналы остановки доходят до приложения |


### 3. .dockerignore

**Содержимое:** 
```
.git
.gitignore
.env
venv/
.venv/
env/
__pycache__/
*.pyc
data/
*.log
.idea/
.vscode/
tests/
test_*.py
.pytest_cache/
*.md
*.png
debug.txt
pulling
transferring
uv.lock
pyproject.toml
```
В сборочную версию добавил отсев всякого мусора, который возник при написание лабы и работе с docker.
Изначально этого не было, не потом

| Запись | Зачем |
| --- | --- |
| `.git` | история репозитория не нужна в образе |
| `.env` | секреты (токены) не должны попадать в образ |
| `venv/`, `.venv/` | локальное окружение собрано под другую ОС и версию Python |
| `__pycache__`, `*.pyc` | скомпилированный кэш |
| `data/` | данные подключаются томом, а не вшиваются в образ |
| `*.log`, `.idea/`, `.vscode/` | файлы разработки |

### 4. Запуск и проверка работы
```bash
docker build -t ai-remote-bot:1.0.0 

docker run -d \
  --name my-bot \
  --env-file .env \
  --restart unless-stopped \
  -v "$(pwd)/src:/app/src:ro" \
  -v "$(pwd)/data:/app/data" \
  -v hf_cache:/home/appuser/.cache/huggingface \
  ai-remote-bot:1.0.0

docker ps
docker logs -f my-bot
```

| Проверка | Как проверял | Результат         |
| --- | --- |-------------------|
| Контейнер запущен (статус Up) | `docker ps` | ![img_17.png](img_17.png) |
| Бот стартовал без ошибок | `docker logs -f my-bot` | ![img_19.png](img_19.png) |



### 5. Bind mount для разработки

```bash
# после правок в src/
docker restart my-bot или rm -> run
docker logs -f my-bot
```

*`main.py` лежит вне смонтированной папки, поэтому его правки требуют пересборки.* 
Возможно спорное решение, но main.py это запускающая программа, которая крайне редко при этом требует переработки

### 6. Публикация на Docker Hub
Перед сборкой настраиваем buildx. Чтобы образ в последсвие запускаалсся везде
![img_13.png](img_13.png)



```bash
docker login
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t timmimrog/ai-remote-bot:1.0.0 \
  --push .
```
![img_14.png](img_14.png)

Ссылка на репозиторий в начале отчёта.
У меня всё загружается корректнно. Скачивал в другой проект, для чистоты эксперемента.
![img_20.png](img_20.png)

## Выводы

**Что изучено:**
    Docker - контейнеры, сборка и монтирование образа

**Что получилось:**
    образ, сборка, запуск, публикация

**Какие трудности возникли и как они решены:**
  Трудности возникли с buildx. Штука ёмкая, как оказлось у меня место на дсиуке закончилось во время сборки, это пустяк,
но это честтная трудность, которая мне нервы потрепала. А потом скаченный образ не хотел запускаться, из-за ошибок с библеотеками.
По какой-то причине стандартное скачивание из requirments содержало что-то сломанное, и это проблема не решалась ничем. Нейронки надоумиле меня вписать в докерфайл принудительную устанвоку этих библеотек.
Однако в последсвие, я переделовал сборку, и пробллема пропала. А потом понял, что это всё вызывалось из-за забитого диска.
Место заканчивалось, диск уходил в чтение, и образ не запускался.
Проще говоря проблемы возникали только там, где я их себе создавал

**Итог:**
Докер-контейнеры это офигенная технология, которая позволяет всё быстро и удобно запаковать в образ. Теперь этот образ можно просто развернуть на сервере.
Не совсем просто конечно, т.к. там нужно будет ещё подключить ключи из окружения, но это уже мелочи.
