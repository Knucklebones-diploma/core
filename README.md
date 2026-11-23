# Knuclebones core

Библиотека правил Knucklebones. Требуется Python 3.11+.

## Восстановление позиции

`Config.dice_sides` задаёт число граней от 1 до 6. В компактном строковом формате
каждая цифра — отдельная кость, `*` — свободная клетка, `.` разделяет колонки.
Пробелы, переносы строк, Unicode-цифры и значения вне диапазона кубика не допускаются.

```python
from knuclebones_core import Config, Game, PlayerField

config = Config(field_columns=2, field_rows=3, dice_sides=6)
field = PlayerField.from_str("61*.2**", config)
assert str(field) == "61*.2**"
assert field.to_sorted_str() == "16*.2**"
game = Game.from_field_strs(str(field), "***.***", start_player=2, config=config)
```

`str()` сохраняет порядок костей, порядок колонок и вместимость; восстановление
через `from_str(str(field), config)` также сохраняет `cells` и `to_matrix()`.
`Column.to_sorted_str()` и `PlayerField.to_sorted_str()` сортируют кости
внутри каждой колонки, но не переставляют колонки и не изменяют исходные объекты.
Это представление предназначено для ключей эквивалентных игровых позиций.
Оба строковых представления можно разобрать через `from_str`.
При восстановлении нужно передать ту же конфигурацию. `start_player`
принимает 1 или 2; если он не указан или равен `None`, первым ходит игрок 1.

Если хотя бы одно восстановленное поле заполнено, партия уже завершена:
`get_winner()` возвращает победителя или ничью, `available_moves()` — пустой список,
а `make_move()` запрещён. `restart()` начинает новую пустую партию с игрока 1,
сохраняя конфигурацию. Переданный в `Game` список `start_fields` копируется.

## Установка для разработки

Из корня репозитория:

```bash
.venv/bin/python -m pip install -e .
```

Editable-установка позволяет запускать примеры без ручного `PYTHONPATH`.
Изменения исходников доступны сразу, переустановка после каждой правки не нужна.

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
