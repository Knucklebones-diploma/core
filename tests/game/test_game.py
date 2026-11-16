import pytest

from knuclebones_core.column.column import ColumnErrorCodes
from knuclebones_core.config.config import Config
from knuclebones_core.game.game import Game, GameErrors, GameWinners


def _snapshot(game):
    return (
        game._config,
        game._current_player,
        game._game_over,
        tuple(
            (
                id(field),
                field.owner,
                field._config,
                field.size,
                tuple((column.size, column.cells) for column in field.field),
            )
            for field in game.fields
        ),
        game.score(),
        tuple(game.available_moves()),
    )


@pytest.fixture(params=[1, 2], ids=["first_player", "second_player"])
def game_before_move(request):
    game = Game(Config(field_columns=3, field_rows=3))
    game.make_move(2, 0)
    if request.param == 1:
        game.make_move(3, 1)
    return game


def test_turns_alternate_between_players_one_and_two():
    game = Game(Config(field_columns=3, field_rows=3))

    assert game._current_player == 1
    game.make_move(4, 0)

    assert game._current_player == 2
    assert game.fields[0].field[0].cells == (4,)
    assert game.fields[1].field[0].cells == ()

    game.make_move(4, 0)

    assert game._current_player == 1
    assert game.fields[0].field[0].cells == ()
    assert game.fields[1].field[0].cells == (4,)

    game.make_move(2, 1)

    assert game._current_player == 2
    assert game.fields[0].field[1].cells == (2,)


@pytest.mark.parametrize("columns, rows", [(1, 1), (2, 4), (4, 2)])
def test_initial_fields_use_config(columns, rows):
    config = Config(field_columns=columns, field_rows=rows)

    game = Game(config)

    assert len(game.fields) == 2
    assert game._current_player == 1
    assert not game._game_over
    assert game.score() == (0, 0)
    assert game.get_winner() is None
    assert game.available_moves() == list(range(columns))
    for owner, field in enumerate(game.fields, start=1):
        assert field.owner == owner
        assert field._config is config
        assert field.size == columns
        assert len(field.field) == columns
        assert all(col.size == rows and col.cells == () for col in field.field)


@pytest.mark.parametrize(
    "moves, expected_score",
    [
        (((6, 0),), (6, 0)),
        (((1, 0), (6, 1)), (1, 6)),
        (((3, 0), (3, 1)), (3, 3)),
        (((3, 0), (3, 0)), (0, 3)),
    ],
    ids=["first_player_leads", "second_player_leads", "equal_nonzero_scores", "after_destruction"],
)
def test_winner_is_none_while_game_is_in_progress(moves, expected_score):
    game = Game(Config(field_columns=2, field_rows=2))
    for dice_result, column in moves:
        game.make_move(dice_result, column)

    assert not game._game_over
    assert game.score() == expected_score
    before = _snapshot(game)

    assert game.get_winner() is None

    assert _snapshot(game) == before


@pytest.mark.parametrize(
    "moves, expected_score, expected_winner",
    [
        (((6, 0), (1, 1), (2, 1)), (8, 1), GameWinners.FirstPlayer),
        (((1, 0), (6, 1), (2, 1)), (3, 6), GameWinners.SecondPlayer),
        (((1, 0), (3, 1), (2, 1)), (3, 3), GameWinners.Draw),
        (((1, 0), (1, 0), (2, 1), (3, 1)), (2, 4), GameWinners.SecondPlayer),
    ],
    ids=["first_player_wins", "second_player_wins", "draw", "second_player_fills_field"],
)
def test_game_ends_when_a_field_is_full(moves, expected_score, expected_winner):
    config = Config(field_columns=2, field_rows=1)
    game = Game(config)

    for dice_result, column in moves:
        assert not game._game_over
        assert game.get_winner() is None
        game.make_move(dice_result, column)

    assert game._game_over
    assert game.score() == expected_score
    assert game.get_winner() == expected_winner
    assert game.available_moves() == []
    assert all(field._config is config for field in game.fields)

    before = _snapshot(game)
    with pytest.raises(Exception, match=GameErrors.GameEnded.value):
        game.make_move(1, 0)
    assert _snapshot(game) == before


@pytest.mark.parametrize("dice_sides", [2, 6, 20])
def test_restart_preserves_custom_config_and_resets_state(dice_sides):
    config = Config(field_columns=2, field_rows=1, dice_sides=dice_sides)
    game = Game(config)
    game.make_move(dice_sides, 0)
    game.make_move(1, 1)
    game.make_move(2, 1)
    assert game._game_over
    assert game.get_winner() == GameWinners.FirstPlayer
    previous_fields = tuple(game.fields)

    game.restart()

    assert not game._game_over
    assert game._current_player == 1
    assert game.score() == (0, 0)
    assert game.get_winner() is None
    assert game.available_moves() == [0, 1]
    for previous, field in zip(previous_fields, game.fields):
        assert field is not previous
        assert field.owner == previous.owner
        assert field._config is config
        assert field.size == config.field_columns
        assert len(field.field) == config.field_columns
        assert all(col.size == config.field_rows and col.cells == () for col in field.field)

    game.make_move(dice_sides, 1)
    assert game._current_player == 2
    assert game.fields[0].field[1].cells == (dice_sides,)
    assert game.get_winner() is None


@pytest.mark.parametrize("column", [-1, -4, 3, 4])
def test_invalid_column_does_not_change_game(game_before_move, column):
    game = game_before_move
    before = _snapshot(game)

    with pytest.raises(ValueError, match="column index"):
        game.make_move(2, column)

    assert _snapshot(game) == before


@pytest.mark.parametrize("column", [True, False, 0.0, 1.5, "0", None])
def test_non_integer_column_does_not_change_game(game_before_move, column):
    game = game_before_move
    before = _snapshot(game)

    with pytest.raises(TypeError, match="column index must be an integer"):
        game.make_move(2, column)

    assert _snapshot(game) == before


@pytest.mark.parametrize("dice_result", [0, -1, 7])
def test_invalid_dice_result_does_not_change_game(game_before_move, dice_result):
    game = game_before_move
    before = _snapshot(game)

    with pytest.raises(ValueError, match="dice result"):
        game.make_move(dice_result, 0)

    assert _snapshot(game) == before


@pytest.mark.parametrize("dice_result", [True, False, 1.0, 1.5, "1", None])
def test_non_integer_dice_result_does_not_change_game(game_before_move, dice_result):
    game = game_before_move
    before = _snapshot(game)

    with pytest.raises(TypeError, match="dice result must be an integer"):
        game.make_move(dice_result, 0)

    assert _snapshot(game) == before


@pytest.mark.parametrize("current_player", [1, 2])
def test_full_column_does_not_change_either_field(current_player):
    game = Game(Config(field_columns=3, field_rows=1))
    game.make_move(4, 0)
    game.make_move(5, 0)
    if current_player == 2:
        game.make_move(6, 1)
    opponent = game.fields[game._current_player % 2]
    dice_result = opponent.field[0].cells[0]
    before = _snapshot(game)

    with pytest.raises(ValueError, match=ColumnErrorCodes.COLUMN_IS_FULL):
        game.make_move(dice_result, 0)

    assert _snapshot(game) == before


def test_failed_opponent_update_does_not_commit_own_move(game_before_move, monkeypatch):
    game = game_before_move
    opponent = game.fields[game._current_player % 2]

    def reject_removal(dice_result, column):
        raise ValueError("opponent update failed")

    monkeypatch.setattr(opponent, "remove_same", reject_removal)
    before = _snapshot(game)

    with pytest.raises(ValueError, match="opponent update failed"):
        game.make_move(4, 2)

    assert _snapshot(game) == before


@pytest.mark.parametrize("column", [0, 2])
@pytest.mark.parametrize("dice_sides", [1, 2, 6, 20])
def test_custom_dice_moves_and_destruction_at_boundary_columns(column, dice_sides):
    config = Config(field_columns=3, field_rows=2, dice_sides=dice_sides)
    game = Game(config)

    game.make_move(dice_sides, column)

    assert game.fields[0].field[column].cells == (dice_sides,)
    assert game.score() == (dice_sides, 0)
    assert game._current_player == 2

    game.make_move(dice_sides, column)

    assert game.fields[0].field[column].cells == ()
    assert game.fields[1].field[column].cells == (dice_sides,)
    assert game.score() == (0, dice_sides)
    assert game._current_player == 1
    assert not game._game_over
    assert all(field._config is config for field in game.fields)
