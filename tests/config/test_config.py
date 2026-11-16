import pytest

from knuclebones_core.config.config import Config


class TestConfig:
    @pytest.mark.parametrize("columns, rows", [(1, 1), (3, 3), (4, 2), (2, 4)])
    def test_accepts_positive_integer_dimensions(self, columns, rows):
        config = Config(field_columns=columns, field_rows=rows)

        assert config.field_columns == columns
        assert config.field_rows == rows

    @pytest.mark.parametrize("field_name", ["field_columns", "field_rows"])
    @pytest.mark.parametrize("value", [0, -1, -10])
    def test_rejects_non_positive_dimensions(self, field_name, value):
        dimensions = {"field_columns": 3, "field_rows": 3}
        dimensions[field_name] = value

        with pytest.raises(ValueError, match=rf"^{field_name} must be greater than zero$"):
            Config(**dimensions)

    @pytest.mark.parametrize("field_name", ["field_columns", "field_rows"])
    @pytest.mark.parametrize("value", [True, False, 1.5, 3.0, "3", None])
    def test_rejects_non_integer_dimensions(self, field_name, value):
        dimensions = {"field_columns": 3, "field_rows": 3}
        dimensions[field_name] = value

        with pytest.raises(TypeError, match=rf"^{field_name} must be an integer$"):
            Config(**dimensions)
