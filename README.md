# Knuclebones core

Библиотека правил Knucklebones. Требуется Python 3.11+.

## Установка для разработки

Из корня репозитория:

```bash
.venv/bin/python -m pip install -e .
```

Editable-установка позволяет запускать примеры без ручного `PYTHONPATH`.
Изменения исходников доступны сразу, переустановка после каждой правки не нужна.

## Запуск примера

```bash
.venv/bin/python examples/play_game.py
```

В PyCharm выбери интерпретатор `.venv/bin/python`, открой
`examples/play_game.py` и нажми Run. Для Sources Root достаточно каталога `src`:
вложенный `src/knuclebones_core` отмечать не нужно.

Внутренние файлы `src/knuclebones_core/` предназначены для импорта как часть
пакета, а не для непосредственного запуска. Примеры используют публичные импорты
`from knuclebones_core import Config, Game`.

## Тесты

```bash
.venv/bin/python -m pip install --group test
.venv/bin/python -m pytest -q
```
