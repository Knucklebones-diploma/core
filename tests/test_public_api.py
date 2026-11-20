import pytest

from knuclebones_core import Column, Config, Game, GameErrors, GameWinners, PlayerField


def test_public_exports_are_the_original_classes():
    from knuclebones_core.column.column import Column as InternalColumn
    from knuclebones_core.player_field.player_field import PlayerField as InternalField

    assert Column is InternalColumn
    assert PlayerField is InternalField
    assert GameErrors.GameEnded.value == "Game already ended"
    assert GameWinners.Draw.value == "Draw"


@pytest.mark.parametrize("factory", [Game, lambda config: PlayerField(1, config=config)])
def test_config_is_public_and_read_only(factory):
    config = Config(field_columns=2, field_rows=3, dice_sides=4)
    instance = factory(config)

    assert instance.config is config
    with pytest.raises(AttributeError):
        instance.config = Config(field_columns=3, field_rows=3)
