import pytest

from knuclebones_core.config.config import Config


class TestConfig:
    @pytest.mark.parametrize("columns, rows", [(1, 1), (3, 3), (4, 2), (2, 4)])
    def test_accepts_positive_integer_dimensions(self, columns, rows):
        config = Config(field_columns=columns, field_rows=rows)

        assert config.field_columns == columns
        assert config.field_rows == rows
        assert config.dice_sides == 6

    @pytest.mark.parametrize("dice_sides", range(1, 7))
    def test_accepts_custom_dice_sides(self, dice_sides):
        config = Config(field_columns=3, field_rows=3, dice_sides=dice_sides)

        assert config.dice_sides == dice_sides

    @pytest.mark.parametrize("dice_sides", [7, 9, 20, 234, 1000000])
    def test_rejects_more_than_six_dice_sides(self, dice_sides):
        with pytest.raises(ValueError, match="dice_sides must be less than or equal to 6"):
            Config(field_columns=3, field_rows=3, dice_sides=dice_sides)

    @pytest.mark.parametrize("field_name", ["field_columns", "field_rows", "dice_sides"])
    @pytest.mark.parametrize("value", [0, -1, -10])
    def test_rejects_non_positive_settings(self, field_name, value):
        settings = {"field_columns": 3, "field_rows": 3, field_name: value}

        with pytest.raises(ValueError, match=rf"^{field_name} must be greater than zero$"):
            Config(**settings)

    @pytest.mark.parametrize("field_name", ["field_columns", "field_rows", "dice_sides"])
    @pytest.mark.parametrize("value", [True, False, 1.5, 3.0, "3", None])
    def test_rejects_non_integer_settings(self, field_name, value):
        settings = {"field_columns": 3, "field_rows": 3, field_name: value}

        with pytest.raises(TypeError, match=rf"^{field_name} must be an integer$"):
            Config(**settings)
