from random import Random

import pytest

from knuclebones_core import Config, Game, GameErrors, GameWinners


class TestFromStr:
    """Тесты для метода from_field_strs класса Game"""

    def test_from_field_strs(self):
        config = Config(field_columns=3, field_rows=3, dice_sides=6)

        field1 = '1**.***.***'
        field2 = '1**.4**.5**'

        game = Game.from_field_strs(field1, field2, start_player=1, config=config)

        assert game.current_player == 1
        assert game.config is config
        assert tuple(column.cells for column in game.fields[0].field) == ((1,), (), ())
        assert tuple(column.cells for column in game.fields[1].field) == ((1,), (4,), (5,))
        assert all(field.config is config for field in game.fields)


def _position(game, *, sorted_string=False):
    return (
        tuple(field.to_sorted_str() if sorted_string else str(field) for field in game.fields),
        game.current_player,
        game.score(),
        tuple(game.available_moves()),
        game.get_winner(),
        game._game_over,
    )


@pytest.mark.parametrize("start_player", [None, 1, 2])
def test_preserves_requested_player_or_defaults_to_first(start_player):
    config = Config(field_columns=2, field_rows=2)
    game = Game.from_field_strs("1*.**", "2*.**", start_player=start_player, config=config)

    assert game.current_player == (1 if start_player is None else start_player)
    assert game.get_winner() is None


def test_omitted_start_player_defaults_to_first():
    config = Config(field_columns=1, field_rows=2)

    assert Game.from_field_strs("1*", "2*", config=config).current_player == 1


@pytest.mark.parametrize("start_player, dice_roll, expected_cells", [
    (1, 2, ((1, 2), ())),
    (2, 1, ((), (2, 1))),
])
def test_first_move_updates_requested_player_and_destroys_opponents_dice(start_player, dice_roll, expected_cells):
    config = Config(field_columns=2, field_rows=2)
    game = Game.from_field_strs("1*.**", "2*.**", start_player=start_player, config=config)

    game.make_move(dice_roll, 0)

    assert tuple(field.field[0].cells for field in game.fields) == expected_cells
    assert game.current_player == 3 - start_player
    assert game.get_winner() is None


@pytest.mark.parametrize("start_player", [-1, 0, 3])
def test_rejects_invalid_start_player_values(start_player):
    with pytest.raises(ValueError, match="start_player must be 1 or 2"):
        Game.from_field_strs("**.**", "**.**", start_player=start_player, config=Config(2, 2))


@pytest.mark.parametrize("start_player", [True, False, 1.0, 1.5, "1", [], {}])
def test_rejects_non_integer_start_players(start_player):
    with pytest.raises(TypeError, match="start_player must be an integer"):
        Game.from_field_strs("**.**", "**.**", start_player=start_player, config=Config(2, 2))


@pytest.mark.parametrize("index", [0, 1])
@pytest.mark.parametrize("invalid", ["", "0*.**", "7*.**", "١*.**", "1*", "1.**", "1*..**", None, b"1*.**"])
def test_rejects_invalid_input_in_either_field(index, invalid):
    fields = ["**.**", "**.**"]
    fields[index] = invalid
    error = TypeError if not isinstance(invalid, str) else ValueError

    with pytest.raises(error):
        Game.from_field_strs(*fields, config=Config(2, 2))


@pytest.mark.parametrize("config", [None, False, 1, "config", {}])
def test_rejects_invalid_config(config):
    with pytest.raises(TypeError, match="config must be a Config instance"):
        Game.from_field_strs("**.**", "**.**", config=config)


@pytest.mark.parametrize("start_player", [1, 2])
@pytest.mark.parametrize("first, second, expected_score, winner", [
    ("1.2", "*.*", (3, 0), GameWinners.FirstPlayer),
    ("*.*", "1.2", (0, 3), GameWinners.SecondPlayer),
    ("1.2", "3.*", (3, 3), GameWinners.Draw),
    ("6.*", "1.2", (6, 3), GameWinners.FirstPlayer),
    ("1.2", "6.*", (3, 6), GameWinners.SecondPlayer),
    ("1.2", "2.1", (3, 3), GameWinners.Draw),
    ("1.1", "2.2", (2, 4), GameWinners.SecondPlayer),
])
def test_restored_terminal_position_has_winner_and_cannot_be_played(first, second, expected_score, winner, start_player):
    config = Config(field_columns=2, field_rows=1)
    game = Game.from_field_strs(first, second, start_player=start_player, config=config)

    assert game.current_player == start_player
    assert game._game_over
    assert game.score() == expected_score
    assert game.get_winner() == winner
    assert game.available_moves() == []
    before = _position(game)
    for dice_roll, column in ((1, 0), (0, -1)):
        with pytest.raises(Exception, match=GameErrors.GameEnded.value):
            game.make_move(dice_roll, column)
        assert _position(game) == before


def test_restart_after_restoring_terminal_position_starts_an_empty_game():
    config = Config(field_columns=2, field_rows=1)
    game = Game.from_field_strs("*.*", "1.2", start_player=2, config=config)
    previous_fields = tuple(game.fields)

    game.restart()

    assert game.config is config
    assert game.current_player == 1
    assert game.score() == (0, 0)
    assert game.get_winner() is None
    assert not game._game_over
    assert game.available_moves() == [0, 1]
    assert all(field.config is config for field in game.fields)
    assert all(all(column.cells == () for column in field.field) for field in game.fields)
    assert all(previous is not current for previous, current in zip(previous_fields, game.fields))
    assert str(previous_fields[1]) == "1.2"


@pytest.mark.parametrize("dice_sides", [1, 2, 6])
@pytest.mark.parametrize("seed", range(10))
@pytest.mark.parametrize("sorted_string", [False, True], ids=["original-order", "sorted-order"])
def test_restored_games_follow_identical_moves_through_to_terminal_positions(dice_sides, seed: int, sorted_string):
    config = Config(field_columns=2, field_rows=2, dice_sides=dice_sides)
    original = Game(config)
    rng = Random(seed)

    for _ in range(80):
        restored = Game.from_field_strs(
            *(field.to_sorted_str() if sorted_string else str(field) for field in original.fields),
            start_player=original.current_player, config=config,
        )
        assert _position(restored, sorted_string=sorted_string) == _position(original, sorted_string=sorted_string)
        assert all(field.config is config for field in restored.fields)
        if not sorted_string:
            assert [field.to_matrix() for field in restored.fields] == [field.to_matrix() for field in original.fields]
        if original._game_over:
            break
        dice_roll = rng.randint(1, dice_sides)
        column = rng.choice(original.available_moves())
        original.make_move(dice_roll, column)
        restored.make_move(dice_roll, column)
        assert _position(restored, sorted_string=sorted_string) == _position(original, sorted_string=sorted_string)
