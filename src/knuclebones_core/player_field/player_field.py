from collections import Counter
from typing import Self

from ..config.config import Config
from ..column.column import Column
from textwrap import dedent


class PlayerField:
    def __init__(self, *, config: Config,
                 columns: tuple[Column, ...] | None = None):
        self._config = config

        if columns is None:
            self.size = config.field_columns

            self._field: tuple[Column, ...] = tuple([Column(size=config.field_rows) for _ in range(self.size)])
        else:
            if len(columns) != config.field_columns:
                raise ValueError('columns count must match config.field_columns')
            for index, column in enumerate(columns):
                if column.size != config.field_rows:
                    raise ValueError(f'column {index} size must match config.field_rows')

            self.size = len(columns)

            self._field = columns

    @property
    def config(self) -> Config:
        return self._config

    @property
    def field(self) -> tuple[Column, ...]:
        return self._field

    @classmethod
    def from_user_input(cls, field: str, *, config: Config | None = None) -> Self:
        """Разбирает поле из ASCII-цифр и '*', по одному символу на клетку."""
        if not isinstance(field, str):
            raise TypeError('field must be a string')
        if config is not None and not isinstance(config, Config):
            raise TypeError('config must be a Config instance or None')

        normalized_field = field.replace('\r\n', '\n').replace('\r', '\n')
        normalized_field = dedent(normalized_field).strip('\n')
        if not normalized_field.strip():
            raise ValueError('field must not be empty')

        handled_field = normalized_field.split('\n')
        if any(not row.strip() for row in handled_field):
            raise ValueError('field must not contain empty rows')

        rows_count = len(handled_field)
        columns_count = len(handled_field[0])
        if any(len(row) != columns_count for row in handled_field):
            raise ValueError('all field rows must have the same length')

        if config is None:
            config = Config(field_rows=rows_count, field_columns=columns_count)
        if columns_count != config.field_columns:
            raise ValueError('field width must match config.field_columns')
        if rows_count != config.field_rows:
            raise ValueError('field height must match config.field_rows')

        parsed_columns: list[list[int]] = [[] for _ in range(columns_count)]
        for row_index, row in enumerate(handled_field):
            for column_index, current_char in enumerate(row):
                if current_char == '*':
                    continue
                if current_char not in '0123456789':
                    raise ValueError(
                        f'invalid field character {current_char!r} '
                        f'at row {row_index + 1}, column {column_index + 1}'
                    )

                value = int(current_char)
                if not 1 <= value <= config.dice_sides:
                    raise ValueError(f'dice result must be between 1 and {config.dice_sides}')
                parsed_columns[column_index].append(value)

        columns = tuple(Column(cells=tuple(cells), size=rows_count) for cells in parsed_columns)
        return cls(columns=columns, config=config)

    @classmethod
    def from_str(cls, field: str, config: Config) -> Self:
        """Разбирает колонки, разделённые точками, без пробелов и переносов строк."""
        if not isinstance(field, str):
            raise TypeError('field must be a string')
        if not isinstance(config, Config):
            raise TypeError('config must be a Config instance')
        if not field:
            raise ValueError('field must not be empty')

        column_strings = field.split('.')
        if len(column_strings) != config.field_columns:
            raise ValueError('field width must match config.field_columns')
        if any(len(column) != config.field_rows for column in column_strings):
            raise ValueError('field height must match config.field_rows')

        for column in column_strings:
            for character in column:
                if character == '*':
                    continue
                if character not in '0123456789':
                    raise ValueError(f'invalid field character {character!r}')
                if not 1 <= int(character) <= config.dice_sides:
                    raise ValueError(f'dice result must be between 1 and {config.dice_sides}')

        columns = tuple(Column.from_str(column) for column in column_strings)
        return cls(columns=columns, config=config)

    def _validate_column_index(self, column: int) -> None:
        if isinstance(column, bool) or not isinstance(column, int):
            raise TypeError('column index must be an integer')
        if not 0 <= column < self.size:
            raise ValueError(f'column index must be between 0 and {self.size - 1}')

    def _validate_dice_result(self, dice_result: int) -> None:
        if isinstance(dice_result, bool) or not isinstance(dice_result, int):
            raise TypeError('dice result must be an integer')
        if not 1 <= dice_result <= self._config.dice_sides:
            raise ValueError(f'dice result must be between 1 and {self._config.dice_sides}')

    def make_move(self, dice_result: int, x: int) -> 'PlayerField':
        self._validate_column_index(x)
        self._validate_dice_result(dice_result)
        new_columns = list(self._field)
        new_columns[x] = self._field[x].add(dice_result)
        return PlayerField(columns=tuple(new_columns), config=self._config)

    def can_make_move(self, x: int) -> bool:
        self._validate_column_index(x)
        return self._field[x].can_add()

    def remove_same(self, dice_result: int, column: int) -> 'PlayerField':
        self._validate_column_index(column)
        self._validate_dice_result(dice_result)
        new_columns = list(self._field)
        new_columns[column] = self._field[column].remove_same(dice_result)
        return PlayerField(columns=tuple(new_columns), config=self._config)

    def can_make_moves(self):
        for s in range(self.size):
            if self.can_make_move(s):
                return True

        return False

    def score(self):
        sm = 0
        for s in range(self.size):
            sm += self._field[s].score()

        return sm

    def available_moves(self) -> list[int]:
        available_moves: list[int] = []
        for column_index in range(self.size):
            if not self._field[column_index].can_add():
                continue

            available_moves.append(column_index)
        return available_moves

    def __str__(self):
        return '.'.join(map(str, self._field))

    def to_sorted_str(self) -> str:
        return '.'.join(column.to_sorted_str() for column in self._field)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, PlayerField):
            return False

        if self.config != other.config:
            return False

        if self.size != other.size:
            return False

        for column_index in range(self.size):
            if self._field[column_index] != other._field[column_index]:
                return False

        if self.score() != other.score():
            return False

        return True

    def __repr__(self):
        return f'<PlayerField size={self.size}, field={self._field}>'

    def print(self) -> None:
        if not self._field:
            return
        rows = self._field[0].size  # количество строк
        for r in range(rows):
            line_chars = []
            for col in self._field:
                if r < len(col.cells):
                    line_chars.append(str(col.cells[r]))
                else:
                    line_chars.append('*')
            print(''.join(line_chars))

    def find_diff(self, other: Self) -> str | None:
        """Возвращает изменённый номинал как строку либо None.

        Порядок костей внутри колонки не учитывается. Несовместимые размеры
        или изменения нескольких номиналов вызывают ValueError.
        """
        if not isinstance(other, PlayerField):
            raise TypeError('other must be a PlayerField')
        if self.size != other.size or any(
            column.size != other_column.size
            for column, other_column in zip(self._field, other._field)
        ):
            raise ValueError('fields must have the same dimensions')

        changed_values: set[int] = set()
        for column, other_column in zip(self._field, other._field):
            counts = Counter(column.cells)
            other_counts = Counter(other_column.cells)
            for value in counts.keys() | other_counts.keys():
                if counts[value] != other_counts[value]:
                    changed_values.add(value)
            if len(changed_values) > 1:
                raise ValueError('fields differ in multiple dice values')

        return str(next(iter(changed_values))) if changed_values else None

    def count(self, dice_roll: int) -> int:
        amount = 0

        for column in self._field:
            amount += column.count(dice_roll)

        return amount

    def to_matrix(self) -> list[list[int]]:
        matrix: list[list[int]] = []
        for row in range(self._field[0].size):
            matrix.append([])
            for column_index in range(self.size):
                column = self._field[column_index]
                try:
                    column_value = column.cells[row]
                    matrix[row].append(column_value if column_value else 0)
                except IndexError:
                    matrix[row].append(0)

        return matrix
