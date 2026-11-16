import pytest

from knuclebones_core.column.column import Column, ColumnErrorCodes
from knuclebones_core.config.config import Config
from knuclebones_core.player_field.player_field import PlayerField


def _snapshot(field):
    return (
        field.owner,
        field._config,
        field.size,
        tuple((column.size, column.cells) for column in field.field),
        field.score(),
        tuple(field.available_moves()),
    )


@pytest.fixture
def field():
    config = Config(field_columns=3, field_rows=3)
    return PlayerField(1, config=config, columns=(
        Column(cells=(2, 2), size=3),
        Column(cells=(3,), size=3),
        Column(cells=(2, 2), size=3),
    ))


@pytest.mark.parametrize("method_name", ["make_move", "remove_same", "can_make_move"])
@pytest.mark.parametrize("column", [-1, -4, 3, 4])
def test_rejects_out_of_range_columns(field, method_name, column):
    before = _snapshot(field)
    method = getattr(field, method_name)

    with pytest.raises(ValueError, match="column index"):
        if method_name == "can_make_move":
            method(column)
        else:
            method(2, column)

    assert _snapshot(field) == before


@pytest.mark.parametrize("method_name", ["make_move", "remove_same", "can_make_move"])
@pytest.mark.parametrize("column", [True, False, 0.0, 1.5, "0", None])
def test_rejects_non_integer_columns(field, method_name, column):
    before = _snapshot(field)
    method = getattr(field, method_name)

    with pytest.raises(TypeError, match="column index must be an integer"):
        if method_name == "can_make_move":
            method(column)
        else:
            method(2, column)

    assert _snapshot(field) == before


@pytest.mark.parametrize("method_name", ["make_move", "remove_same"])
@pytest.mark.parametrize("dice_result", [0, -1, 7])
def test_rejects_out_of_range_dice_results(field, method_name, dice_result):
    before = _snapshot(field)

    with pytest.raises(ValueError, match="dice result"):
        getattr(field, method_name)(dice_result, 0)

    assert _snapshot(field) == before


@pytest.mark.parametrize("method_name", ["make_move", "remove_same"])
@pytest.mark.parametrize("dice_result", [True, False, 1.0, 1.5, "1", None])
def test_rejects_non_integer_dice_results(field, method_name, dice_result):
    before = _snapshot(field)

    with pytest.raises(TypeError, match="dice result must be an integer"):
        getattr(field, method_name)(dice_result, 0)

    assert _snapshot(field) == before


@pytest.mark.parametrize("column", [0, 2])
@pytest.mark.parametrize("dice_result", [1, 6])
def test_make_move_accepts_boundary_values(field, column, dice_result):
    before = _snapshot(field)

    updated = field.make_move(dice_result, column)

    assert updated._config is field._config
    assert updated.field[column].cells == field.field[column].cells + (dice_result,)
    assert not updated.can_make_move(column)
    assert field.can_make_move(column)
    assert updated.available_moves() == [index for index in range(3) if index != column]
    assert _snapshot(field) == before
    for index in range(3):
        if index != column:
            assert updated.field[index] is field.field[index]


@pytest.mark.parametrize("column", [0, 2])
def test_remove_same_removes_all_matching_dice_at_boundary_columns(field, column):
    before = _snapshot(field)

    updated = field.remove_same(2, column)

    assert updated._config is field._config
    assert updated.field[column].cells == ()
    assert updated.score() == field.score() - 8
    assert _snapshot(field) == before
    for index in range(3):
        if index != column:
            assert updated.field[index] is field.field[index]


def test_full_column_cannot_accept_a_move():
    config = Config(field_columns=2, field_rows=1)
    field = PlayerField(1, config=config, columns=(
        Column(cells=(2,), size=1), Column(size=1),
    ))
    before = _snapshot(field)
    assert not field.can_make_move(0)
    assert field.can_make_move(1)

    with pytest.raises(ValueError, match=ColumnErrorCodes.COLUMN_IS_FULL):
        field.make_move(1, 0)

    assert _snapshot(field) == before


@pytest.mark.parametrize(
    "dice_sides, dice_result",
    [(1, 1), (2, 1), (2, 2), (6, 6), (20, 1), (20, 10), (20, 20)],
)
def test_moves_and_removal_preserve_custom_dice_config(dice_sides, dice_result):
    config = Config(field_columns=2, field_rows=3, dice_sides=dice_sides)
    field = PlayerField(1, config=config)

    updated = field.make_move(dice_result, 1)
    removed = updated.remove_same(dice_result, 1)

    assert updated.field[1].cells == (dice_result,)
    assert updated.score() == dice_result
    assert removed.field[1].cells == ()
    assert removed.score() == 0
    assert field.field[1].cells == ()
    for state in (field, updated, removed):
        assert state._config is config
        assert state.size == config.field_columns
        assert all(column.size == config.field_rows for column in state.field)


@pytest.mark.parametrize("method_name", ["make_move", "remove_same"])
@pytest.mark.parametrize("dice_sides", [2, 6, 20])
def test_dice_upper_bound_comes_from_config(method_name, dice_sides):
    config = Config(field_columns=2, field_rows=3, dice_sides=dice_sides)
    field = PlayerField(1, config=config)
    before = _snapshot(field)

    with pytest.raises(ValueError, match="dice result"):
        getattr(field, method_name)(dice_sides + 1, 0)

    assert _snapshot(field) == before
