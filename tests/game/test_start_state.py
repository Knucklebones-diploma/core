import pytest

from knuclebones_core import Column, Config, Game, GameWinners, PlayerField


@pytest.mark.parametrize("start_player", [1, 2])
def test_constructor_preserves_fields_and_player_without_sharing_the_input_list(start_player):
    config = Config(field_columns=2, field_rows=2)
    fields = [
        PlayerField(config=config, columns=(Column(cells=(1,), size=2), Column(size=2))),
        PlayerField(config=config, columns=(Column(cells=(2,), size=2), Column(size=2))),
    ]
    originals = tuple(fields)

    game = Game(config, start_fields=fields, start_player=start_player)

    assert game.fields == fields
    assert game.fields is not fields
    assert game.current_player == start_player
    game.make_move(3, 1)
    assert tuple(fields) == originals
    assert all(field.field[1].cells == () for field in fields)
    fields.clear()
    assert len(game.fields) == 2


@pytest.mark.parametrize("count", [0, 1, 3])
def test_rejects_wrong_number_of_start_fields(count):
    config = Config(field_columns=2, field_rows=2)

    with pytest.raises(ValueError, match="start_fields must contain exactly two fields"):
        Game(config, start_fields=[PlayerField(config=config) for _ in range(count)])


@pytest.mark.parametrize("fields", [False, 1, "fields", {}, ()])
def test_rejects_non_list_start_fields(fields):
    with pytest.raises(TypeError, match="start_fields must be a list"):
        Game(Config(2, 2), start_fields=fields)


@pytest.mark.parametrize("index", [0, 1])
@pytest.mark.parametrize("invalid", [None, True, 1, "field", {}])
def test_rejects_start_fields_that_are_not_player_fields(index, invalid):
    config = Config(2, 2)
    fields = [PlayerField(config=config), PlayerField(config=config)]
    fields[index] = invalid

    with pytest.raises(TypeError, match="start_fields must contain PlayerField instances"):
        Game(config, start_fields=fields)


@pytest.mark.parametrize("index", [0, 1])
@pytest.mark.parametrize("wrong", [Config(1, 2), Config(2, 1), Config(2, 2, 2)])
def test_rejects_start_fields_with_different_dimensions_or_dice(index, wrong):
    config = Config(2, 2)
    fields = [PlayerField(config=config), PlayerField(config=config)]
    fields[index] = PlayerField(config=wrong)

    with pytest.raises(ValueError, match="start fields must use the game config"):
        Game(config, start_fields=fields)


def test_accepts_equal_config_instances_for_start_fields():
    config = Config(2, 2)
    other_config = Config(2, 2)
    fields = [PlayerField(config=other_config), PlayerField(config=other_config)]

    assert Game(config, start_fields=fields).config is config


@pytest.mark.parametrize("start_player", [-1, 0, 3])
def test_constructor_rejects_invalid_start_player_values(start_player):
    with pytest.raises(ValueError, match="start_player must be 1 or 2"):
        Game(Config(2, 2), start_player=start_player)


@pytest.mark.parametrize("start_player", [None, True, False, 1.0, 1.5, "1", [], {}])
def test_constructor_rejects_non_integer_start_players(start_player):
    with pytest.raises(TypeError, match="start_player must be an integer"):
        Game(Config(2, 2), start_player=start_player)


@pytest.mark.parametrize("config", [None, False, 1, "config", {}])
def test_constructor_rejects_invalid_config_types(config):
    with pytest.raises(TypeError, match="config must be a Config instance"):
        Game(config)


@pytest.mark.parametrize("start_player", [1, 2])
def test_constructor_detects_terminal_start_fields(start_player):
    config = Config(2, 1)
    fields = [
        PlayerField(config=config),
        PlayerField(config=config, columns=(Column(cells=(1,), size=1), Column(cells=(2,), size=1))),
    ]

    game = Game(config, start_fields=fields, start_player=start_player)

    assert game.get_winner() == GameWinners.SecondPlayer
    assert game.available_moves() == []


def test_no_argument_initialize_overrides_work_for_construction_and_restart():
    class CustomGame(Game):
        def _initialize(self):
            super()._initialize()
            self.initializations = getattr(self, "initializations", 0) + 1

    config = Config(2, 2)
    game = CustomGame.from_field_strs("1*.**", "2*.**", start_player=2, config=config)

    assert isinstance(game, CustomGame)
    assert game.initializations == 1
    assert game.current_player == 2
    assert game.score() == (1, 2)

    game.restart()

    assert game.initializations == 2
    assert game.current_player == 1
    assert game.score() == (0, 0)
    assert game.get_winner() is None
