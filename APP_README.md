# Запуск StreamStats в Docker

Команды выполняются в Ubuntu WSL (Bash) с работающим Docker. Выберите один вариант.

## 1. Сборка образа из исходников

Перейдите в папку проекта и соберите образ:

```bash
cd /yourpath/StreamStats
docker build -t streamstats:1.0 .
docker run --rm streamstats:1.0 --help
```

Если проект находится в домашней папке Ubuntu, используйте `cd "$HOME/StreamStats"`.

## 2. Загрузка готового образа с Docker Hub

Исходники и сборка не нужны:

```bash
docker pull malachit1/streamstats:1.0
docker run --rm malachit1/streamstats:1.0 --help
```

## Анализ файла — для обоих вариантов

Перейдите в папку с `good.csv` и выполните:

```bash
docker run --rm --mount "type=bind,source=$(pwd),target=/data" streamstats:1.0 analyze /data/good.csv --format csv --output /data/report.json
```

или сокращённая версия:

```bash
docker run --rm -v "$PWD:/data" streamstats:1.0 analyze /data/good.csv --format csv --output /data/report.json
```

Для образа с Docker Hub замените `streamstats:1.0` на `malachit1/streamstats:1.0`. Отчёт `report.json` появится рядом с `good.csv`; существующий отчёт будет перезаписан.


