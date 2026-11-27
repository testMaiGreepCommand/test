# Лабораторная работа по Docker: контейнеризация StreamStats

## Цель работы

Создать Docker-образ собственного Python-приложения, запустить его с внешними данными и проверить работу с bind mount. Опубликовать образ в Docker Hub.

В работе использован проект [StreamStats](https://github.com/malachitsus/StreamStats) — консольный потоковый анализатор логов в форматах CSV и JSONL. Он проверяет записи, подсчитывает события по уровням и источникам и сохраняет JSON-отчёт.

Перед выполнением команд переходим в папку проекта: `cd /mnt/c/Users/Malachit/Desktop/docker-learning`. Далее используем относительные пути от этой папки; повторно скачивать StreamStats не нужно.

## 1. Подготовка проекта

Для контейнеризации использован существующий проект со следующей структурой:

```text
docker-learning/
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

## 2. Создание Dockerfile

В корне проекта находится следующий Dockerfile:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml ./
COPY src/ ./src/

RUN pip install --no-cache-dir .

ENTRYPOINT ["python", "-m", "streamstats"]
```
Берём облегчённую slim версию Python, создаем рабочую папку /app, копируем папку с ядром программы и паспорт, и затем устанавливаем пакет через pip install .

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

# Сначала копируется список зависимостей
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
*.egg-info
*.csv
*.jsonl
```

Из контекста сборки исключены история Git, локальные виртуальные окружения, кэш, egg. CSV и JSONL передаются отдельно при запуске: для анализа нового файла пересобирать образ не нужно.

## 4. Сборка образа

Из каталога StreamStats выполнена сборка:

```bash
cd /mnt/c/Users/Malachit/Desktop/docker-learning
docker build -t streamstats:1.0 .
```

Параметр `-t` задаёт имя и тег образа, а точка обозначает текущую папку как контекст сборки. Образ `streamstats:1.0` был успешно собран.

Для просмотра созданного образа и справки CLI можно использовать:

```bash
docker images streamstats
docker run --rm streamstats:1.0 --help
```

## 5. Пример работы без подключения папок

Используем файлы data/good.csv и data/bad.csv из проекта. Здесь передаём содержимое файлов через входной поток. Подключение папок разбираем в пункте 6.

### 5.1. Обработка корректного файла

Из папки проекта выполняем:

```bash
docker run --rm -i streamstats:1.0 analyze /dev/stdin --format csv --output /dev/stdout < data/good.csv > data/report.json
cat data/report.json
```

Через < передаём файл программе, через > сохраняем ответ в data/report.json. Флаг -i разрешает читать входные данные, --rm удаляет контейнер после завершения. /dev/stdin означает входной поток, /dev/stdout - выходной.

### 5.2. Обработка невалидного файла

```bash
docker run --rm -i streamstats:1.0 analyze /dev/stdin --format csv --output /tmp/report.json < data/bad.csv
```

Ожидаем сообщение:

```text
/app/bad.csv, line 3: invalid level: 'SUPER_ERROR'
```

Без --skip-invalid останавливаемся на первой неверной записи. Отчёт при этой ошибке не создаётся.

## 6. Bind mount для разработки

Bind mount подключает папку компьютера к контейнеру. Это позволяет проверять изменения исходников без пересборки образа.

### 6.1. Подключение исходников

В Ubuntu WSL (Bash) выполняется переход в папку проекта и запускается справка:

```bash
cd /mnt/c/Users/Malachit/Desktop/docker-learning
docker run --rm --mount "type=bind,source=$(pwd)/src,target=/app/src,readonly" -e PYTHONPATH=/app/src streamstats:1.0 --help
```

`cd` открывает папку проекта. Если она расположена в другом месте, указываем свой путь.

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

### 6.4. Короткий вариант запуска

Вместо длинного --mount можно использовать -v. Переходим в папку с good.csv и запускаем скачанный образ:

```bash
cd /mnt/c/Users/Malachit/Desktop/docker-learning/data
docker run --rm -v "$PWD:/data" malachit1/streamstats:1.0 analyze /data/good.csv --format csv --output /data/report.json
```

Через `-v "$PWD:/data"` подключаем текущую папку компьютера как /data внутри контейнера. Отчёт report.json появится рядом с good.csv, а существующий отчёт будет перезаписан. Для локально собранного образа заменяем malachit1/streamstats:1.0 на streamstats:1.0.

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

В этой папке находится `APP_README.md` с короткими инструкциями сборки образа, загрузки с Docker Hub и анализа файла. Разработка с bind mount описана в разделе 6 этого отчёта.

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

