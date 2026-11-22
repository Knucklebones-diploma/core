from collections import Counter
from itertools import product

import pytest

from knuclebones_core.column.column import Column


class TestFromStr:
    """Тесты для метода from_str класса Column"""

    def test_created_from_str_full_column_equals_to_original(self):
        column = Column(cells=(4, 1, 4), size=3)

        assert Column.from_str(str(column)) == column

    def test_created_from_str_not_full_column_equals_to_original(self):
        column = Column(cells=(3, ), size=3)

        assert Column.from_str(str(column)) == column


@pytest.mark.parametrize(
    "text, cells, size, score",
    [
        ("*", (), 1, 0),
        ("***", (), 3, 0),
        ("1", (1,), 1, 1),
        ("166", (1, 6, 6), 3, 25),
        ("1**", (1,), 3, 1),
        ("66*", (6, 6), 3, 24),
        ("21*", (2, 1), 3, 3),
        ("*1*", (1,), 3, 1),
    ],
)
def test_parsed_attributes_match_independent_expectations(text, cells, size, score):
    column = Column.from_str(text)

    assert column.cells == cells
    assert column.size == size
    assert column.score() == score
    assert column.can_add() == (len(cells) < size)
    assert str(column) == ''.join(map(str, sorted(cells))) + '*' * (size - len(cells))


@pytest.mark.parametrize("value", [None, True, False, 1, 1.5, b"123", ["1", "*"], ("1", "*"), {}])
def test_rejects_non_string_columns(value):
    with pytest.raises(TypeError, match="column must be a string"):
        Column.from_str(value)


@pytest.mark.parametrize("text", ["", ".", "1.2", "x", "-1", "+1", "1 2", "1\n2", "1\t2", "\x00", "١", "１", "²"])
def test_rejects_empty_columns_and_invalid_characters(text):
    with pytest.raises(ValueError):
        Column.from_str(text)


@pytest.mark.parametrize(
    "size, cells",
    [
        (size, cells)
        for size in range(1, 5)
        for length in range(size + 1)
        for cells in product((1, 2, 6), repeat=length)
    ],
)
def test_small_column_round_trips_preserve_all_game_properties(size, cells):
    original = Column(cells=cells, size=size)

    restored = Column.from_str(str(original))

    assert restored.cells == tuple(sorted(cells))
    assert restored.size == size
    assert restored.score() == sum(value * count ** 2 for value, count in Counter(cells).items())
    assert restored.can_add() == (len(cells) < size)
    assert str(restored) == str(original)


def test_parsed_column_can_be_filled_and_cleared_without_changing_original():
    original = Column.from_str("2**")
    full = original.add(6).add(6)

    assert full.cells == (2, 6, 6)
    assert full.score() == 26
    assert not full.can_add()
    with pytest.raises(ValueError, match="column is full"):
        full.add(1)

    cleared = full.remove_same(6)
    assert cleared.cells == original.cells == (2,)
    assert cleared.size == full.size == original.size == 3
    assert cleared.can_add()
    assert full.cells == (2, 6, 6)


def test_from_str_preserves_column_subclass():
    class CustomColumn(Column):
        pass

    assert isinstance(CustomColumn.from_str("1**"), CustomColumn)
