from textwrap import dedent
from typing import Union


class ColumnErrorCodes:
    SIZE_MUST_BE_INTEGER = 'size must be an integer'
    SIZE_MUST_BE_POSITIVE = 'size must be greater than zero'
    CELLS_MUST_BE_LESS_OR_EQUAL_TO_SIZE = 'cells must be less or equal to size'
    COLUMN_IS_FULL = 'column is full'


class Column:
    _cells: tuple[int, ...]

    def __init__(self, *, cells: Union[tuple[int, ...], None] = None, size: int):
        if isinstance(size, bool) or not isinstance(size, int):
            raise TypeError(ColumnErrorCodes.SIZE_MUST_BE_INTEGER)
        if size <= 0:
            raise ValueError(ColumnErrorCodes.SIZE_MUST_BE_POSITIVE)

        if cells is not None:
            if size < len(cells):
                raise ValueError(ColumnErrorCodes.CELLS_MUST_BE_LESS_OR_EQUAL_TO_SIZE)
            if isinstance(cells, list):
                self._cells = tuple(cells)
            else:
                self._cells = cells
        else:
            self._cells: tuple[int] = ()

        self.size = size

    @property
    def cells(self):
        return self._cells

    @classmethod
    def from_user_input(cls, column: str):
        parsed_column = list(map(lambda x: x.strip(), dedent(column).strip().split('\n')))
        column_values = tuple(map(int, filter(lambda x: x != '*', parsed_column)))

        return cls(cells=column_values, size=len(parsed_column))

    def add(self, value: int) -> 'Column':
        if not self.can_add():
            raise ValueError(ColumnErrorCodes.COLUMN_IS_FULL)
        new_cells = self._cells + (value,)

        return Column(cells=new_cells, size=self.size)

    def can_add(self) -> bool:
        return len(self._cells) < self.size

    def __contains__(self, item):
        return item in self._cells

    def remove_same(self, dice_roll: int) -> 'Column':
        new_cells = tuple(filter(lambda cell: cell != dice_roll, self._cells))

        return Column(cells=new_cells, size=self.size)

    def score(self):
        if len(self._cells) == 0:
            return 0

        sum = 0

        for cell in self._cells:
            sum += cell * self._cells.count(cell)

        return sum

    def __str__(self):
        return ''.join(map(str, self._cells)) + '*' * (self.size - len(self._cells))

    def to_sorted_str(self) -> str:
        """Возвращает каноническую строку, не изменяя порядок хранимых костей"""
        return ''.join(map(str, sorted(self._cells))) + '*' * (self.size - len(self._cells))

    @classmethod
    def from_str(cls, column: str) -> 'Column':
        """Разбирает компактную строку ASCII-цифр и пустых клеток '*'."""
        if not isinstance(column, str):
            raise TypeError('column must be a string')
        if not column:
            raise ValueError('column must not be empty')
        for character in column:
            if character not in '0123456789*':
                raise ValueError(f'invalid column character {character!r}')

        cells = tuple(int(character) for character in column if character != '*')
        return cls(cells=cells, size=len(column))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Column):
            return False

        if len(self._cells) != len(other._cells):
            return False

        if sorted(self._cells) != sorted(other._cells):
            return False

        if self.size != other.size:
            return False

        if self.score() != other.score():
            return False

        return True

    def __repr__(self):
        return f'<Column size={self.size} cells={self._cells}>'

    def count(self, dice_roll: int) -> int:
        """Сколько костей с таким значением лежит в колонке."""
        return sum(1 for cell in self._cells if cell == dice_roll)
