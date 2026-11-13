# Лабораторная работа по Docker: контейнеризация StreamStats

## Цель работы

Создать Docker-образ собственного Python-приложения, запустить его с внешними данными и проверить работу с bind mount. Опубликовать образ в Docker Hub.

В работе использован проект [StreamStats](https://github.com/malachitsus/StreamStats) — консольный потоковый анализатор логов в форматах CSV и JSONL. Он проверяет записи, подсчитывает события по уровням и источникам и сохраняет JSON-отчёт.

Все команды для воспроизведения работы рассчитаны на Linux, Bash и установленный Docker Desktop. Исходники приложения находятся в отдельном репозитории StreamStats; этот репозиторий содержит отчёт о лабораторной.

В примерах проект находится в `~/StreamStats`, а входные данные и отчёты — в `~/StreamStats/data`. Если репозиторий ещё не скачан, выполняется команда `git clone https://github.com/malachitsus/StreamStats.git ~/StreamStats`. Если проект находится в другом месте, в команде `cd` указывается соответствующий путь.

## 1. Подготовка проекта

Для контейнеризации использован существующий проект со следующей структурой:

```text
StreamStats/
├── Dockerfile
├── .dockerignore
├── pyproject.toml
├── src/
│   └── streamstats/
│       ├── __main__.py
│       ├── analysis.py
│       ├── constants.py
│       ├── errors.py
│       ├── models.py
│       ├── parsers.py
│       └── report.py
└── tests/
```

В `pyproject.toml` описана установка пакета из каталога `src`. Приложение требует Python 3.11 или новее и не имеет сторонних зависимостей, таких как библиотеки. Для контейнера выбран Python 3.12.

Обычный запуск вне Docker после установки пакета (`python3 -m pip install .`) из корня проекта имеет вид:

```bash
python3 -m streamstats analyze data/good.csv --format csv --output data/report.json
```

## 2. Создание Dockerfile

В корне StreamStats создан следующий Dockerfile:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml ./
COPY src/ ./src/

RUN pip install --no-cache-dir .

ENTRYPOINT ["python", "-m", "streamstats"]
```

Образ основан на Python 3.12. `WORKDIR /app` создаёт рабочую папку внутри образа; в неё копируются описание пакета и исходники. Затем `pip install .` устанавливает приложение, а `ENTRYPOINT` задаёт команду запуска `python -m streamstats`.

Dockerfile выполняется при сборке образа. После сборки основные пути выглядят так (системные и служебные файлы опущены):

```text
/
├── app/                                рабочий каталог
│   ├── pyproject.toml
│   └── src/streamstats/                скопированные исходники
└── usr/local/lib/python3.12/site-packages/
    └── streamstats/                    установленный пакет
```

Относительные пути в командах сборки отсчитываются от `/app`. При обычном запуске Python использует пакет из `site-packages`. README, тесты и сам Dockerfile в образ этими инструкциями не копируются.

### Установка сторонних зависимостей в Docker

В Dockerfile копируются только файлы, необходимые для установки приложения. В текущей версии StreamStats сторонние библиотеки не используются, однако при необходимости их можно установить с помощью файла `requirements.txt`.

Для примера рассматривается подключение библиотек **pandas** и **matplotlib** для анализа логов, обработки статистики и построения графиков.

Тогда в корне проекта создаётся файл `requirements.txt` со следующим содержимым:

```text
pandas
matplotlib
```

В таком случае Dockerfile будет выглядеть следующим образом:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Копируется список зависимостей
COPY requirements.txt ./

# Устанавливаются сторонние библиотеки по списку из requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY pyproject.toml ./
COPY src/ ./src/

RUN pip install --no-cache-dir .

ENTRYPOINT ["python", "-m", "streamstats"]
```

`pip install -r requirements.txt` устанавливает пакеты по списку из файла. Зависимости устанавливаются до копирования исходников.

Docker использует кеширование слоёв. Поэтому, если изменить исходный код StreamStats, но не менять `requirements.txt`, Docker сможет повторно использовать слой с установленными библиотеками. Это ускоряет последующие сборки.

Для сборки обновлённого образа используется команда:

```bash
docker build -t streamstats:2.0 .
```
Команда пересобирает образ с тегом `2.0`.

После сборки можно проверить установленные библиотеки:

```bash
docker run --rm --entrypoint python streamstats:2.0 -m pip list
```

В списке установленных пакетов должны появиться `pandas`, `matplotlib` и необходимые им зависимости.

Таким образом, Docker позволяет создавать воспроизводимое окружение приложения с заранее установленными библиотеками, независимо от того, какие Python-пакеты установлены на компьютере пользователя.
Аргументы после имени образа передаются в StreamStats. Например, `docker run --rm streamstats:1.0 --help` запускает `python -m streamstats --help`.

StreamStats является CLI-приложением и не поднимает сетевой сервер, поэтому `EXPOSE` и проброс портов для него не требуются.

## 3. Настройка .dockerignore

Создан файл `.dockerignore`:

```text
.git
.venv
venv
__pycache__
*.pyc
.pytest_cache
.ruff_cache
.coverage
htmlcov
tests
node_modules
build
dist
*.egg-info
*.csv
*.jsonl
```

Из контекста сборки исключены история Git, локальные виртуальные окружения, кэш, тесты, артефакты сборки и входные данные. CSV и JSONL передаются отдельно при запуске: для анализа нового файла пересобирать образ не нужно.

## 4. Сборка образа

Из каталога StreamStats выполнена сборка:

```bash
cd "$HOME/StreamStats"
docker build -t streamstats:1.0 .
```

Параметр `-t` задаёт имя и тег образа, а точка обозначает текущую папку как контекст сборки. Образ `streamstats:1.0` был успешно собран.

Для просмотра созданного образа и справки CLI можно использовать:

```bash
docker images streamstats
docker run --rm streamstats:1.0 --help
```

## 5. Пример работы

### 5.1. Обработка корректного файла good.csv

Для проверки использован файл `good.csv`. Создать каталог данных и файл в Linux можно так:

```bash
mkdir -p "$HOME/StreamStats/data"
cat > "$HOME/StreamStats/data/good.csv" <<'CSV'
timestamp,level,source,message
2026-11-01T10:00:00,INFO,app,Программа запущена
2026-11-01T10:01:00,ERROR,database,Ошибка подключения
2026-11-01T10:02:00,WARNING,app,Мало памяти
2026-11-01T10:03:00,CRITICAL,database,База данных недоступна
2026-11-01T10:04:00,DEBUG,auth,Проверка токена
2026-11-01T10:05:00,ERROR,auth,Неверный пароль
2026-11-01T10:06:00,INFO,app,Работа завершена
CSV
```

Входной файл находится на Linux-хосте, а приложение работает внутри контейнера. Для доступа к данным используется bind mount: каталог `~/StreamStats/data` подключается в контейнер как `/data`.

Следующая команда воспроизводит проверку:

```bash
docker run --rm --mount "type=bind,source=$HOME/StreamStats/data,target=/data" streamstats:1.0 analyze /data/good.csv --format csv --output /data/report.json
```

- `--rm` удаляет контейнер после завершения программы.
- `--mount` подключает каталог компьютера в файловую систему контейнера.
- `/data/good.csv` — путь к входному файлу внутри контейнера.
- `/data/report.json` — путь к результату в том же подключённом каталоге.

Результат сохраняется в `~/StreamStats/data/report.json` и остаётся доступным после удаления контейнера. Если записать отчёт только во внутреннюю файловую систему контейнера, он будет потерян при удалении контейнера.

**Результат обработки:**

После обработки `good.csv` получен файл `report.json`:

```json
{
  "total": 7,
  "by_level": {
    "INFO": 2,
    "ERROR": 2,
    "WARNING": 1,
    "CRITICAL": 1,
    "DEBUG": 1
  },
  "by_source": {
    "app": 3,
    "database": 2,
    "auth": 2
  },
  "top_errors": [
    {"source": "database", "count": 2},
    {"source": "auth", "count": 1}
  ],
  "first_timestamp": "2026-11-01T10:00:00",
  "last_timestamp": "2026-11-01T10:06:00",
  "skipped": 0
}
```

Обработаны все семь записей, невалидных строк нет. Распределение по уровням и источникам соответствует входным данным. В `top_errors` учитываются уровни `ERROR` и `CRITICAL`, поэтому у `database` две ошибки, а у `auth` одна.

Содержимое отчёта можно посмотреть в Bash:

```bash
cat "$HOME/StreamStats/data/report.json"
```

### 5.2. Обработка невалидного файла bad.csv

Проверка выполнена в Bash под WSL с опубликованным образом `malachit1/streamstats:1.0`. Файл `bad.csv` находится на рабочем столе, доступном в WSL по пути `/mnt/c/Users/Malachit/Desktop`.

Создать файл с невалидными записями можно следующей командой Bash:

```bash
cat > /mnt/c/Users/Malachit/Desktop/bad.csv <<'CSV'
timestamp,level,source,message
2024-01-15T10:00:00,ERROR,db,timeout
2024-01-15T10:00:01,SUPER_ERROR,db,timeout
2024-01-15T10:00:02,INFO,auth,login

2024-01-15T10:00:04,ERROR,db,disk full
2024-01-15T10:00:05,error,db,lowercase level
2024-01-15T10:00:06,WARNING,cache,cache miss
2024-01-15T10:00:07,ERROR,,empty source
2024-01-15T10:00:08,CRITICAL,db,disk full
2024-01-15T10:00:09,  INFO  ,web,spaces around level
2024-01-15T10:00:10,ERROR,api,500
2024-01-15T10:00:11,ERROR,db,timeout
2024-01-15T10:00:12,POTUZHNOST,db,timeout
2024-01-15T10:00:13,INFO,auth,login

2024-01-15T10:00:15,ERROR,api,500
2024-01-15T10:00:16,ERROR,db,timeout
2024-01-15T10:00:17,DEBUG,test,debug message
2024-01-15T10:00:18,ERROR,db,disk full
2024-01-15T10:00:19,12345,db,timeout
2024-01-15T10:00:20,INFO,web,page load
2024-01-15T10:00:21,WARNING,cache,miss
2024-01-15T10:00:22,ERROR,api,500
2024-01-15T10:00:23,CRITICAL,db,disk full
2024-01-15T10:00:24,ERROR,db,timeout
2024-01-15T10:00:25,INVALID_LEVEL,db,timeout
2024-01-15T10:00:26,INFO,auth,login
2024-01-15T10:00:27,ERROR,api,500
2024-01-15T10:00:28,ERROR,db,disk full
CSV
```

Из терминала выполнена команда:

```bash
docker run --rm \
  --mount "type=bind,source=/mnt/c/Users/Malachit/Desktop,target=/data" \
  malachit1/streamstats:1.0 \
  analyze /data/bad.csv --format csv --output /data/bad-report.json
```

Фактический вывод программы:

```text
/data/bad.csv, line 3: invalid level: 'SUPER_ERROR'
```

Приложение обнаружило недопустимый уровень логирования `SUPER_ERROR` в строке 3 и остановило обработку. Флаг `--skip-invalid` не задан, поэтому используется строгий режим: ошибка выводится с указанием файла, строки и некорректного значения. Проверка подтверждает работу валидации внутри контейнера на файле, подключённом через bind mount.

## 6. Bind mount для разработки

Bind mount подключает папку компьютера к контейнеру. Это позволяет проверять изменения исходников без пересборки образа.

### 6.1. Подключение исходников

В Ubuntu WSL (Bash) выполняется переход в папку проекта и запускается справка:

```bash
cd "$HOME/StreamStats"
docker run --rm --mount "type=bind,source=$(pwd)/src,target=/app/src,readonly" -e PYTHONPATH=/app/src streamstats:1.0 --help
```

`cd` открывает папку проекта; `$HOME` — домашняя папка Ubuntu. Для проекта на рабочем столе Windows первая строка заменяется на:

```bash
cd /mnt/c/Users/Malachit/Desktop/StreamStats
```

Команда `docker run` запускает контейнер из `streamstats:1.0`. Через `--mount` папка `src` текущего проекта (`$(pwd)/src`) подключается в `/app/src` только для чтения (`readonly`). Переменная окружения `PYTHONPATH`, переданная через `-e`, указывает Python искать пакет в подключённой папке. `--help` выводит справку, а `--rm` удаляет контейнер после завершения.

Во время запуска используется следующая схема:

```text
/
├── app/
│   ├── pyproject.toml                  из образа
│   └── src/streamstats/               подключённые исходники компьютера ← использует Python
└── usr/local/lib/python3.12/site-packages/
    └── streamstats/                   установленная копия остаётся без изменений
```

Подключение временно скрывает исходники образа в `/app/src`. Сам образ не меняется, рабочая папка остаётся `/app`.

### 6.2. Проверка изменения

В `src/streamstats/__main__.py` строка:

```python
parser = argparse.ArgumentParser(description="StreamStats log analyzer")
```

заменяется на:

```python
parser = argparse.ArgumentParser(description="StreamStats: bind mount works!")
```

Файл сохраняется, затем повторно выполняется команда с подключением исходников:

```bash
docker run --rm --mount "type=bind,source=$(pwd)/src,target=/app/src,readonly" -e PYTHONPATH=/app/src streamstats:1.0 --help
```

В справке появится `StreamStats: bind mount works!`. Папки остались прежними, изменилось только содержимое подключённого файла. Пересборка не потребовалась.

### 6.3. Сравнение с исходным образом

Запускается контейнер без подключения исходников:

```bash
docker run --rm streamstats:1.0 --help
```

Он использует установленный пакет из образа, поэтому показывает прежнее описание `StreamStats log analyzer`. После проверки в файле на компьютере восстанавливается исходная строка.

Bind mount не перезапускает приложение автоматически: изменения применяются при следующем запуске команды. Чтобы включить их в сам образ или изменить зависимости, образ нужно пересобрать.

## 7. Публикация в Docker Hub

После локальной сборки и проверки приложения образ опубликован в Docker Hub с помощью docker push. Для публикации используются авторизация, присвоение образу имени в пространстве пользователя и отправка в реестр.

Образ опубликован как `malachit1/streamstats:1.0`: [репозиторий на Docker Hub](https://hub.docker.com/r/malachit1/streamstats). Последовательность команд публикации:

```bash
docker login
docker tag streamstats:1.0 malachit1/streamstats:1.0
docker push malachit1/streamstats:1.0
```

Образ опубликован. Для загрузки и запуска из Docker Hub можно использовать следующие команды:

```bash
docker pull malachit1/streamstats:1.0
docker run --rm malachit1/streamstats:1.0 --help
```

В проекте StreamStats создан `APP_README.md` с короткими инструкциями сборки образа, загрузки с Docker Hub и анализа файла. Разработка с bind mount описана в разделе 6 этого отчёта.

## Результаты работы

| Этап | Результат |
| --- | --- |
| Dockerfile на базе `python:3.12-slim` | Создан |
| Исключение лишних файлов через `.dockerignore` | Выполнено |
| Сборка `streamstats:1.0` | Успешна |
| Запуск CLI в контейнере | Проверен |
| Анализ внешнего CSV и сохранение JSON | Проверены на семи записях |
| Изменение исходников через bind mount | Проверено без пересборки образа |
| Публикация в Docker Hub | Выполнена |
| Отдельный `APP_README.md` в StreamStats | Создан |

## Выводы

В ходе лабораторной работы я научился создавать Docker-образ собственного Python-приложения: выбирать базовый образ, описывать установку пакета в Dockerfile и задавать команду запуска через ENTRYPOINT.

Я разобрался в различии между образом и контейнером: образ содержит подготовленное окружение и приложение, а контейнер представляет собой его запущенный экземпляр. Я узнал, что данные, записанные только внутри контейнера, теряются при его удалении, поэтому входные файлы и результаты удобно хранить во внешнем каталоге, подключённом через bind mount.

На примере `good.csv` и `bad.csv` я проверил обработку данных и работу
приложения через запуск контейнера.

Я научился подключать исходники через bind mount и использовать `PYTHONPATH`, чтобы проверять изменения кода без пересборки образа. Также я освоил присвоение тегов и публикацию образа в Docker Hub. В результате образ `malachit1/streamstats:1.0` можно скачать и запустить с Docker без отдельной установки Python и приложения на хосте.

