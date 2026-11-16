import pytest

from knuclebones_core.config.config import Config
from knuclebones_core.game.game import Game, GameErrors, GameWinners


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
    assert game.available_moves() == list(range(columns))
    for owner, field in enumerate(game.fields, start=1):
        assert field.owner == owner
        assert field._config is config
        assert field.size == columns
        assert len(field.field) == columns
        assert all(col.size == rows and col.cells == () for col in field.field)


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
        game.make_move(dice_result, column)

    assert game._game_over
    assert game.score() == expected_score
    assert game.get_winner() == expected_winner
    assert game.available_moves() == []
    assert all(field._config is config for field in game.fields)

    with pytest.raises(Exception, match=GameErrors.GameEnded.value):
        game.make_move(1, 0)
    assert game.score() == expected_score


def test_restart_preserves_custom_config_and_resets_state():
    config = Config(field_columns=2, field_rows=1)
    game = Game(config)
    game.make_move(6, 0)
    game.make_move(1, 1)
    game.make_move(2, 1)
    assert game._game_over
    previous_fields = tuple(game.fields)

    game.restart()

    assert not game._game_over
    assert game._current_player == 1
    assert game.score() == (0, 0)
    assert game.available_moves() == [0, 1]
    for previous, field in zip(previous_fields, game.fields):
        assert field is not previous
        assert field.owner == previous.owner
        assert field._config is config
        assert field.size == config.field_columns
        assert len(field.field) == config.field_columns
        assert all(col.size == config.field_rows and col.cells == () for col in field.field)

    game.make_move(3, 1)
    assert game._current_player == 2
    assert game.fields[0].field[1].cells == (3,)
