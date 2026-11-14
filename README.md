# Отчёт по лабораторной работе №2: Docker — контейнеризация приложений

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
| `docker run -d --name ai-remote-bot --env-file .env --restart unless-stopped ai-remote-bot:latest` | запускает контейнер вручную | первый запуск бота: `--env-file` передаёт токены, `--restart` поднимает бота после сбоя |
| `docker compose up -d --build` | собирает образ и запускает контейнер `my-bot` | основной способ запуска |
| `docker compose ps` | показывает статус контейнера | проверка, что `my-bot` в состоянии Up |
| `docker logs -f my-bot` (или `docker compose logs -f`) | логи в реальном времени | в логах видно «Бот запущен» |
| `docker compose restart` | перезапускает контейнер | применить правки из `src/` без пересборки |
| `docker compose down` | останавливает и удаляет контейнер | перед правкой compose-файла |
| `docker rm -f ai-remote-bot` | удаляет контейнер, даже запущенный | убрать ручной контейнер, чтобы два бота не опрашивали Telegram одновременно |
| `docker rmi ai_remote-bot:latest` | удаляет образ | убрать лишнюю копию образа |
| `docker run --rm --env-file .env -v ${PWD}/src:/app/src:ro ai-remote-bot` | запуск с bind mount | разработка без пересборки |
| `docker system df`, `docker builder prune -f`, `wsl --shutdown` | показывает занятое место, чистит кэш сборки, перезапускает WSL | при ошибке `read-only file system` в Docker Desktop |
| `docker login`, `docker compose build`, `docker compose push` | вход, сборка с нужным именем, загрузка на Docker Hub | публикация образа |

![img.png](img.png)
![img_1.png](img_1.png)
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
docker build -t ai-remote-bot .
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

ENV PYTHONUNBUFFERED=1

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

#### Задание 3.1. Отладка проблемного приложения

![img_2.png](img_2.png)
Сборка дошла до шага RUN и упала:
```bush
/bin/sh: 1: --chown: not found
```
Докер видит это как запуск программы с именем --chown. Внутри RUN нужна обычная утилита chown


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

**docker-compose.yaml**
```
...
    volumes:                      #volumes как раз служит для bind mount
      - ./data:/app/data 
      - ./src:/app/src:ro
      - hf_cache:/home/appuser/.cache/huggingface
...

volumes:
  hf_cache:
```
hf_cache также сохраняется в volumes это сделанно для того чтобы не скачивать каждый раз подпрограммку, которая нужна в проекте. Это nemed volumes
Тогда как   ```- ./data:/app/data - ./src:/app/src:ro``` это bind moubt

![img_5.png](img_5.png)
```python
 print(f"Agent ID: {agent.id}, version: {agent.version}", "Some change, no rebuild need")
    #Изменили код в src/conn
    environment = await client.beta.environments.create(
        name="quickstart-env",
        config={
            "type": "cloud",
            "networking": {"type": "limited", "allow_package_managers": True},
        },
    )
```
![img_6.png](img_6.png)
сделали новый compose, буквально за секунды, без пересборки образа целиком
![img_7.png](img_7.png)

![img_8.png](img_8.png)
Изменения применились, вот он bind mount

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
├── docker-compose.yaml
└── .env            (в образ и в репозиторий не попадает)
```

### 2. Dockerfile

**Содержимое:** 
```
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1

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

| Запись | Зачем |
| --- | --- |
| `.git` | история репозитория не нужна в образе |
| `.env` | секреты (токены) не должны попадать в образ |
| `venv/`, `.venv/` | локальное окружение собрано под другую ОС и версию Python |
| `__pycache__`, `*.pyc` | скомпилированный кэш |
| `data/` | данные подключаются томом, а не вшиваются в образ |
| `*.log`, `.idea/`, `.vscode/` | файлы разработки |

### 4. docker-compose.yaml
**Содержимое:** 
```
services:
  bot:
    build: .
    image: timmimrog/ai-remote-bot:1.0.0
    container_name: my-bot
    env_file: .env
    restart: unless-stopped
    volumes:
      - ./data:/app/data
      - ./src:/app/src:ro
      - hf_cache:/home/appuser/.cache/huggingface
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"

volumes:
  hf_cache:
```

| Блок                | Что делает |
|---------------------| --- |
| `build: .`          | собирает образ из Dockerfile в текущей папке |
| `image: timmimrog/ai-remote-bot:1.0.0` | задаёт имя образа для публикации |
| `container_name`    | имя контейнера |
| `env_file: .env`    | передаёт переменные окружения (токены) при запуске, в образе их нет |
| `restart: unless-stopped` | перезапускает бота после сбоя и перезагрузки Docker |
| `./data:/app/data`  | bind mount: данные бота хранятся на хосте |
| `./src:/app/src:ro` | bind mount для разработки: код берётся с хоста, только чтение |
| `hf_cache` (volume) | именованный том для кэша моделей, управляется Docker |
| `logging`           | ограничивает размер логов (3 файла по 10 МБ) |

**Чем сборка отличается от монтирования:**

|  | Dockerfile (build) | compose (mount) |
| --- | --- | --- |
| Когда выполняется | при `docker build` | при `docker compose up` |
| Где хранится | внутри образа | на диске хоста |
| Уходит на Docker Hub | да | нет |
| Изменение кода | нужна пересборка | достаточно перезапуска |

### 5. Запуск и проверка работы

```
docker compose up -d --build
docker compose ps
docker compose logs -f
```

| Проверка | Как проверял | Результат         |
| --- | --- |-------------------|
| Контейнер запущен (статус Up) | `docker compose ps` | ![img_11.png](img_11.png) |
| Бот стартовал без ошибок | `docker compose logs -f` | ![img_12.png](img_12.png) |



### 6. Bind mount для разработки

Через compose:

```
docker compose up -d
docker compose restart
docker compose logs -f
```

*`main.py` лежит вне смонтированной папки, поэтому его правки требуют пересборки.* 
Возможно спорное решение, но main.py это запускающая программа, которая крайне редко при этом требует переработки

### 7. Публикация на Docker Hub

```
docker login
docker compose build
docker compose push
docker pull timmimrog/ai-remote-bot:1.0.0
```

Ссылка на епозиторий в начале отчёта

## Выводы

**Что изучено:**
    Docker - контейнеры, сборка и монтирование образа, compose

**Что получилось:**
    образ, сборка, запуск, публикация

**Какие трудности возникли и как они решены:**
    Трудности возникли ссохранением дополнительных программ в volume, программки котоыре приложение скачивает дляс себя из дополнительных источников.
    
Добавил named volume hf_cache, чтобы модели не скачивались заново после пересоздания контейнера. Данные volume в образ и на Docker Hub не входят.
    
Возникла проблема с соединением. Контейнер запустился, всё чётко по логам, но ответа в телеграмме не было.
```
PS D:\ai_remote> docker compose exec bot python -c "import urllib.request; print(urllib.request.urlopen('https://api.telegram.org', timeout=10).status)"   
200
```
Запустил проверку -- плохое соеденение. Поменял впн, всё заработало

**Когда bind mount, когда volume:**
bind mount (./src, ./data) -- разработка и файлы на хосте; named volume (hf_cache) -- данные, которые должны пережить пересоздание контейнера, но не нужны в образе на Hub.

**Итог:**
Докер-контейнеры это офигенная технология, которая позволяет всё быстро и удобно запаковать в образ. Теперь этот образ можно просто развернуть на сервере.
Не совсем прсото конечно, т.к. там нужно будет ещё подключить ключи из окружения, но это уже мелочи.
