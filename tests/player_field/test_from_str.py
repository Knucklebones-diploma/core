from collections import Counter
from itertools import product

import pytest

from knuclebones_core import Column, Config
from knuclebones_core.player_field.player_field import PlayerField


class TestFromStr:
    """Тесты для метода from_str класса PlayerField"""

    def test_from_str(self):
        config = Config(field_columns=3, field_rows=3, dice_sides=6)
        field = PlayerField.from_str('1**.***.2**', config=config)
        assert field == PlayerField.from_str(str(field), config=config)


@pytest.mark.parametrize(
    "text, cells, rows, dice_sides",
    [
        ("1", ((1,),), 1, 1),
        ("*", ((),), 1, 6),
        ("****", ((),), 4, 6),
        ("1.*.2.*", ((1,), (), (2,), ()), 1, 2),
        ("61*.2**", ((6, 1), (2,)), 3, 6),
        ("166.2**", ((1, 6, 6), (2,)), 3, 6),
        ("12.21.**", ((1, 2), (2, 1), ()), 2, 2),
        ("**.**", ((), ()), 2, 6),
    ],
)
def test_parsed_field_matches_independently_constructed_field(text, cells, rows, dice_sides):
    config = Config(field_columns=len(cells), field_rows=rows, dice_sides=dice_sides)
    expected = PlayerField(config=config, columns=tuple(Column(cells=column, size=rows) for column in cells))

    field = PlayerField.from_str(text, config)

    assert field == expected
    assert field.config is config
    assert field.size == len(cells)
    assert tuple(column.cells for column in field.field) == cells
    assert all(column.size == rows for column in field.field)
    assert str(field) == '.'.join(''.join(map(str, column)) + '*' * (rows - len(column)) for column in cells)
    assert field.to_sorted_str() == '.'.join(
        ''.join(map(str, sorted(column))) + '*' * (rows - len(column)) for column in cells
    )
    assert field.score() == sum(
        value * count ** 2 for column in cells for value, count in Counter(column).items()
    )
    assert field.available_moves() == [index for index, column in enumerate(cells) if len(column) < rows]


@pytest.mark.parametrize("value", [None, True, 1, 1.5, b"1*.**", ["1*", "**"], {}])
def test_rejects_non_string_fields(value):
    with pytest.raises(TypeError, match="field must be a string"):
        PlayerField.from_str(value, Config(field_columns=2, field_rows=2))


@pytest.mark.parametrize("config", [None, False, 1, "config", {}])
def test_rejects_invalid_config_types(config):
    with pytest.raises(TypeError, match="config must be a Config instance"):
        PlayerField.from_str("1*.**", config)


@pytest.mark.parametrize("text", ["", "**", "**.**.**", "*.**", "***.**", "**.*", ".**", "**.", "**..**"])
def test_rejects_empty_fields_and_dimensions_that_do_not_match_config(text):
    with pytest.raises(ValueError):
        PlayerField.from_str(text, Config(field_columns=2, field_rows=2))


@pytest.mark.parametrize("character", ["x", " ", "\t", "\n", "\r", "-", "+", "\x00", "١", "１", "²"])
def test_rejects_non_ascii_digits_and_other_invalid_characters(character):
    with pytest.raises(ValueError, match="invalid field character"):
        PlayerField.from_str(f"{character}*.**", Config(field_columns=2, field_rows=2))


@pytest.mark.parametrize("dice_sides, value", [(1, 2), (2, 3), (5, 6), (6, 7), (6, 8), (6, 9), (6, 0)])
def test_rejects_values_outside_configured_dice_range(dice_sides, value):
    config = Config(field_columns=1, field_rows=1, dice_sides=dice_sides)

    with pytest.raises(ValueError, match="dice result must be between"):
        PlayerField.from_str(str(value), config)


def test_validates_entire_input_before_creating_columns_or_field(monkeypatch):
    config = Config(field_columns=2, field_rows=2)

    def reject_creation(*args, **kwargs):
        pytest.fail("invalid input must be rejected before creating columns or field")

    monkeypatch.setattr(Column, "__init__", reject_creation)
    monkeypatch.setattr(PlayerField, "__init__", reject_creation)

    with pytest.raises(ValueError, match="invalid field character"):
        PlayerField.from_str("1*.x*", config)


def test_moves_after_parsing_preserve_config_and_original_field():
    config = Config(field_columns=2, field_rows=2, dice_sides=2)
    original = PlayerField.from_str("2*.**", config)

    updated = original.make_move(2, 0)
    cleared = updated.remove_same(2, 0)

    assert original.field[0].cells == (2,)
    assert updated.field[0].cells == (2, 2)
    assert updated.score() == 8
    assert updated.available_moves() == [1]
    assert cleared.field[0].cells == ()
    assert cleared.score() == 0
    assert cleared.available_moves() == [0, 1]
    assert all(field.config is config for field in (original, updated, cleared))


@pytest.mark.parametrize(
    "columns",
    list(product([(), (1,), (2,), (1, 1), (1, 2), (2, 1), (2, 2)], repeat=2)),
)
@pytest.mark.parametrize("sorted_string", [False, True], ids=["original-order", "sorted-order"])
def test_small_field_round_trips_preserve_column_order_counts_and_capacity(columns, sorted_string):
    config = Config(field_columns=2, field_rows=2, dice_sides=2)
    original = PlayerField(config=config, columns=tuple(Column(cells=cells, size=2) for cells in columns))
    text = original.to_sorted_str() if sorted_string else str(original)

    restored = PlayerField.from_str(text, config)

    expected_columns = tuple(tuple(sorted(cells)) for cells in columns) if sorted_string else columns
    assert tuple(column.cells for column in restored.field) == expected_columns
    assert restored.config is config
    assert restored.score() == original.score()
    assert restored.available_moves() == original.available_moves()
    assert restored.can_make_moves() == original.can_make_moves()
    assert [restored.count(value) for value in (1, 2)] == [original.count(value) for value in (1, 2)]
    assert str(restored) == text
    assert restored.to_sorted_str() == original.to_sorted_str()
    assert tuple(column.cells for column in original.field) == columns
    if not sorted_string:
        assert restored.to_matrix() == original.to_matrix()


def test_sorted_string_preserves_column_order_and_does_not_mutate_cells_or_matrix():
    config = Config(field_columns=2, field_rows=4)
    columns = (Column(cells=(6, 4, 6), size=4), Column(cells=(2, 1), size=4))
    field = PlayerField(config=config, columns=columns)
    original_matrix = [[6, 2], [4, 1], [6, 0], [0, 0]]

    assert str(field) == "646*.21**"
    assert field.to_sorted_str() == "466*.12**"
    assert field.to_sorted_str() == "466*.12**"
    assert field.field is columns
    assert tuple(column.cells for column in field.field) == ((6, 4, 6), (2, 1))
    assert field.to_matrix() == original_matrix
    assert str(field) == "646*.21**"

    restored = PlayerField.from_str(str(field), config)
    sorted_restored = PlayerField.from_str(field.to_sorted_str(), config)
    assert restored.to_matrix() == original_matrix
    assert sorted_restored == field
    assert sorted_restored.to_matrix() == [[4, 1], [6, 2], [6, 0], [0, 0]]


def test_from_str_preserves_field_subclass():
    class CustomField(PlayerField):
        pass

    config = Config(field_columns=1, field_rows=1)
    assert isinstance(CustomField.from_str("*", config), CustomField)
