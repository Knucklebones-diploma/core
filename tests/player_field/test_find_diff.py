import pytest

from knuclebones_core.column.column import Column
from knuclebones_core.config.config import Config
from knuclebones_core.game.game import Game
from knuclebones_core.player_field.player_field import PlayerField


def _make_field(columns, *, rows=3, dice_sides=6):
    config = Config(field_columns=len(columns), field_rows=rows, dice_sides=dice_sides)
    return PlayerField(1, config=config, columns=tuple(
        Column(cells=cells, size=rows) for cells in columns
    ))


def _snapshot(field):
    return (
        field.owner,
        field._config,
        field.size,
        tuple((id(column), column.size, column.cells) for column in field.field),
    )


def _assert_diff(before, after, expected):
    snapshots = (_snapshot(before), _snapshot(after))

    assert before.find_diff(after) == expected
    assert after.find_diff(before) == expected
    assert (_snapshot(before), _snapshot(after)) == snapshots


@pytest.mark.parametrize(
    "before_columns, after_columns",
    [
        (((),), ((),)),
        (((3, 6),), ((3, 6),)),
        (((3, 6),), ((6, 3),)),
        (((1, 4, 1),), ((4, 1, 1),)),
        (((1, 2), (3,)), ((2, 1), (3,))),
    ],
)
def test_identical_contents_and_reordered_dice_have_no_diff(before_columns, after_columns):
    before = _make_field(before_columns)
    after = _make_field(after_columns)

    assert before.find_diff(before) is None
    _assert_diff(before, after, None)


@pytest.mark.parametrize("column_index", [0, 1, 2])
@pytest.mark.parametrize("dice_result", [1, 6])
def test_detects_added_dice_in_any_column(column_index, dice_result):
    before = _make_field(((3, 6), (3, 6), (3, 6)))
    after = before.make_move(dice_result, column_index)

    _assert_diff(before, after, str(dice_result))


@pytest.mark.parametrize(
    "cells, dice_result",
    [((4, 2, 4), 4), ((4, 4, 4), 4), ((3, 6), 3), ((3, 6), 6), ((4, 4), 4)],
)
@pytest.mark.parametrize("column_index", [0, 1, 2])
def test_detects_removal_of_one_or_all_matching_dice(cells, dice_result, column_index):
    columns = [(1,), (1,), (1,)]
    columns[column_index] = cells
    before = _make_field(columns)
    after = before.remove_same(dice_result, column_index)

    _assert_diff(before, after, str(dice_result))


def test_detects_removal_of_only_one_duplicate():
    before = _make_field(((4, 4),))
    after = _make_field(((4,),))

    _assert_diff(before, after, "4")


@pytest.mark.parametrize("dice_result", [10, 20])
def test_returns_full_multi_digit_value(dice_result):
    before = _make_field(((3, 6),), dice_sides=20)
    after = before.make_move(dice_result, 0)

    _assert_diff(before, after, str(dice_result))


@pytest.mark.parametrize(
    "before_columns, after_columns",
    [(((3,), ()), ((), (3,))), (((3, 3), (3,)), ((3,), (3, 3)))],
)
def test_moving_same_value_between_columns_is_not_lost(before_columns, after_columns):
    before = _make_field(before_columns)
    after = _make_field(after_columns)
    assert before.count(3) == after.count(3)

    _assert_diff(before, after, "3")


def test_same_value_changed_in_multiple_columns_is_unambiguous():
    before = _make_field(((), ()))
    after = _make_field(((2,), (2,)))

    _assert_diff(before, after, "2")


@pytest.mark.parametrize(
    "before_columns, after_columns",
    [
        (((1,),), ((2,),)),
        (((1, 2),), ((),)),
        (((),), ((1, 2),)),
        (((1,), ()), ((1, 2), (3,))),
        (((1,), (2,)), ((2,), (1,))),
    ],
)
def test_rejects_changes_to_multiple_values(before_columns, after_columns):
    before = _make_field(before_columns)
    after = _make_field(after_columns)
    snapshots = (_snapshot(before), _snapshot(after))

    for left, right in ((before, after), (after, before)):
        with pytest.raises(ValueError, match="fields differ in multiple dice values"):
            left.find_diff(right)

    assert (_snapshot(before), _snapshot(after)) == snapshots


def test_identical_string_representations_do_not_hide_different_dice():
    before = _make_field(((1, 234),), rows=2, dice_sides=234)
    after = _make_field(((12, 34),), rows=2, dice_sides=234)
    assert str(before) == str(after)

    with pytest.raises(ValueError, match="fields differ in multiple dice values"):
        before.find_diff(after)


@pytest.mark.parametrize("columns, rows", [(1, 3), (3, 3), (2, 2), (2, 4), (3, 2)])
def test_rejects_incompatible_dimensions(columns, rows):
    before = _make_field(((), ()))
    after = _make_field(tuple(() for _ in range(columns)), rows=rows)
    snapshots = (_snapshot(before), _snapshot(after))

    for left, right in ((before, after), (after, before)):
        with pytest.raises(ValueError, match="fields must have the same dimensions"):
            left.find_diff(right)

    assert (_snapshot(before), _snapshot(after)) == snapshots


@pytest.mark.parametrize("other", [None, 1, True, "field", [], {}])
def test_rejects_non_field_argument(other):
    field = _make_field(((1,),))
    before = _snapshot(field)

    with pytest.raises(TypeError, match="other must be a PlayerField"):
        field.find_diff(other)

    assert _snapshot(field) == before


def test_actual_game_move_detects_placement_and_destruction_of_duplicates():
    game = Game(Config(field_columns=3, field_rows=3))
    game.make_move(4, 1)
    game.make_move(1, 0)
    game.make_move(4, 1)
    before = tuple(game.fields)
    assert before[0].field[1].cells == (4, 4)

    game.make_move(4, 1)

    assert game.fields[0].field[1].cells == ()
    assert game.fields[1].field[1].cells == (4,)
    for original, updated in zip(before, game.fields):
        _assert_diff(original, updated, "4")
