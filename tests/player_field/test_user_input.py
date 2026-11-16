from textwrap import dedent

import pytest

from knuclebones_core.column.column import Column
from knuclebones_core.config.config import Config
from knuclebones_core.player_field.player_field import PlayerField


class TestPlayerFieldFromUserInput:
    """Тесты метода класса from_user_input."""

    def test_all_empty_cells(self):
        field_str = dedent("""\
            **
            **""")
        pf = PlayerField.from_user_input(1, field_str)
        config = Config(field_columns=2, field_rows=2)
        expected = PlayerField(1, config=config, columns=(
            Column(size=2),
            Column(size=2),
        ))
        assert pf == expected
        assert pf._config == config
        assert pf.owner == 1
        assert pf.size == 2

    @pytest.mark.parametrize("field_str", ["", " ", "\t", "\n \t\n", "\r\n  \r\n"])
    def test_rejects_empty_input(self, field_str):
        with pytest.raises(ValueError, match="field must not be empty"):
            PlayerField.from_user_input(1, field_str)

    @pytest.mark.parametrize("field_str", [None, 1, 1.5, True, [], b"1*\n*2"])
    def test_rejects_non_string_input(self, field_str):
        with pytest.raises(TypeError, match="field must be a string"):
            PlayerField.from_user_input(1, field_str)

    @pytest.mark.parametrize("field_str", ["12\n3", "1\n23", "12\n345", "123\n45", "**\n***"])
    def test_rejects_ragged_rows(self, field_str):
        with pytest.raises(ValueError, match="all field rows must have the same length"):
            PlayerField.from_user_input(1, field_str)

    @pytest.mark.parametrize("field_str", ["12\n\n34", "12\n  \n34", "12\n\t\n34"])
    def test_rejects_empty_rows_inside_field(self, field_str):
        with pytest.raises(ValueError, match="field must not contain empty rows"):
            PlayerField.from_user_input(1, field_str)

    @pytest.mark.parametrize(
        "field_str",
        ["x", "1x\n23", "1 \n23", "12\n3 ", "1\t\n23", "1.\n23", "1-\n23", "١", "１", "²", "\x00"],
    )
    def test_rejects_invalid_characters(self, field_str):
        with pytest.raises(ValueError, match="invalid field character"):
            PlayerField.from_user_input(1, field_str)

    @pytest.mark.parametrize("field_str", ["0", "7", "8", "9"])
    def test_rejects_dice_outside_default_range(self, field_str):
        with pytest.raises(ValueError, match="dice result must be between 1 and 6"):
            PlayerField.from_user_input(1, field_str)

    @pytest.mark.parametrize(
        "field_str",
        [
            "\n\n1*\n*2\n\n",
            " \n\t\n  1*\n  *2\n \t\n",
            "\r\n    1*\r\n    *2\r\n",
            "1*\r*2",
        ],
    )
    def test_normalizes_outer_blank_lines_indentation_and_line_endings(self, field_str):
        pf = PlayerField.from_user_input(1, field_str)

        assert pf._config == Config(field_columns=2, field_rows=2)
        assert tuple(column.cells for column in pf.field) == ((1,), (2,))

    @pytest.mark.parametrize(
        "field_str, columns, rows, expected_matrix",
        [
            ("1", 1, 1, [[1]]),
            ("1*2", 3, 1, [[1, 0, 2]]),
            ("1\n*\n2", 1, 3, [[1], [2], [0]]),
            ("1*2\n3*4", 3, 2, [[1, 0, 2], [3, 0, 4]]),
            ("12\n34\n56", 2, 3, [[1, 2], [3, 4], [5, 6]]),
        ],
    )
    def test_infers_dimensions_and_preserves_column_contents(
        self, field_str, columns, rows, expected_matrix,
    ):
        pf = PlayerField.from_user_input(1, field_str)

        assert pf._config == Config(field_columns=columns, field_rows=rows)
        assert pf.size == columns
        assert all(column.size == rows for column in pf.field)
        assert pf.to_matrix() == expected_matrix

    @pytest.mark.parametrize(
        "dice_sides, field_str, expected_cells",
        [
            (1, "1*\n*1", ((1,), (1,))),
            (2, "12\n**", ((1,), (2,))),
            (6, "16\n**", ((1,), (6,))),
            (9, "79\n*1", ((7,), (9, 1))),
            (20, "79\n*1", ((7,), (9, 1))),
        ],
    )
    def test_accepts_explicit_config(self, dice_sides, field_str, expected_cells):
        config = Config(field_columns=2, field_rows=2, dice_sides=dice_sides)

        pf = PlayerField.from_user_input(1, field_str, config=config)

        assert pf._config is config
        assert tuple(column.cells for column in pf.field) == expected_cells
        assert all(column.size == config.field_rows for column in pf.field)

    def test_explicit_none_config_infers_dimensions(self):
        pf = PlayerField.from_user_input(1, "1*\n*2", config=None)

        assert pf._config == Config(field_columns=2, field_rows=2)

    @pytest.mark.parametrize(
        "columns, rows, field_name",
        [(1, 2, "field_columns"), (3, 2, "field_columns"), (2, 1, "field_rows"), (2, 3, "field_rows")],
    )
    def test_rejects_config_dimensions_mismatch(self, columns, rows, field_name):
        config = Config(field_columns=columns, field_rows=rows)

        with pytest.raises(ValueError, match=field_name):
            PlayerField.from_user_input(1, "12\n34", config=config)

    @pytest.mark.parametrize("config", [False, 1, "config", {}])
    def test_rejects_invalid_config_type(self, config):
        with pytest.raises(TypeError, match="config must be a Config instance or None"):
            PlayerField.from_user_input(1, "1*\n*2", config=config)

    @pytest.mark.parametrize(
        "dice_sides, field_str",
        [(1, "2*\n**"), (2, "3*\n**"), (6, "7*\n**"), (8, "9*\n**"), (20, "0*\n**")],
    )
    def test_rejects_dice_outside_config_range(self, dice_sides, field_str):
        config = Config(field_columns=2, field_rows=2, dice_sides=dice_sides)

        with pytest.raises(ValueError, match="dice result must be between"):
            PlayerField.from_user_input(1, field_str, config=config)

    def test_parsed_field_preserves_custom_config_after_moves_and_removal(self):
        config = Config(field_columns=2, field_rows=2, dice_sides=20)
        pf = PlayerField.from_user_input(1, "79\n*1", config=config)

        updated = pf.make_move(20, 0)
        removed = updated.remove_same(20, 0)

        assert pf.field[0].cells == (7,)
        assert updated.field[0].cells == (7, 20)
        assert removed.field[0].cells == (7,)
        assert all(state._config is config for state in (pf, updated, removed))

    def test_validates_entire_input_before_creating_columns_or_field(self, monkeypatch):
        def reject_creation(*args, **kwargs):
            pytest.fail("columns and field must only be created after input validation")

        monkeypatch.setattr(Column, "__init__", reject_creation)
        monkeypatch.setattr(PlayerField, "__init__", reject_creation)

        with pytest.raises(ValueError, match="invalid field character"):
            PlayerField.from_user_input(1, "1*\n*x")

    def test_some_numbers_and_stars(self):
        field_str = dedent("""\
            1*
            23""")
        pf = PlayerField.from_user_input(1, field_str)
        config = Config(field_columns=2, field_rows=2)
        expected = PlayerField(1, config=config, columns=(
            Column(cells=(1, 2), size=2),  # столбец 0: строки '1', '2'
            Column(cells=(3,), size=2),  # столбец 1: строки '*', '3' -> только 3
        ))
        assert pf == expected
        assert pf._config == config

    def test_single_cell(self):
        field_str = "5"
        pf = PlayerField.from_user_input(2, field_str)
        config = Config(field_columns=1, field_rows=1)
        expected = PlayerField(2, config=config, columns=(
            Column(cells=(5,), size=1),
        ))
        assert pf == expected
        assert pf._config == config
        assert pf.size == 1

    def test_single_row(self):
        field_str = "1*2"
        pf = PlayerField.from_user_input(3, field_str)
        config = Config(field_columns=3, field_rows=1)
        expected = PlayerField(3, config=config, columns=(
            Column(cells=(1,), size=1),
            Column(size=1),  # полностью звёздочка
            Column(cells=(2,), size=1),
        ))
        assert pf == expected
        assert pf._config == config
        assert pf.size == 3

    def test_dedent_removes_leading_spaces(self):
        raw = """\
            1*
            *2"""
        pf = PlayerField.from_user_input(4, raw)
        config = Config(field_columns=2, field_rows=2)
        expected = PlayerField(4, config=config, columns=(
            Column(cells=(1,), size=2),  # столбец 0: "1", "*" -> только 1
            Column(cells=(2,), size=2),  # столбец 1: "*", "2" -> только 2
        ))
        assert pf == expected
        assert pf._config == config

    def test_dedent_with_tabs_and_spaces(self):
        raw = "\t1*\n\t*2"
        pf = PlayerField.from_user_input(5, raw)
        config = Config(field_columns=2, field_rows=2)
        expected = PlayerField(5, config=config, columns=(
            Column(cells=(1,), size=2),
            Column(cells=(2,), size=2),
        ))
        assert pf == expected
        assert pf._config == config

    def test_larger_field(self):
        field_str = dedent("""\
            1**
            *2*
            **3""")
        pf = PlayerField.from_user_input(6, field_str)
        config = Config(field_columns=3, field_rows=3)
        expected = PlayerField(6, config=config, columns=(
            Column(cells=(1,), size=3),  # столбец 0: '1','*','*'
            Column(cells=(2,), size=3),  # столбец 1: '*','2','*'
            Column(cells=(3,), size=3),  # столбец 2: '*','*','3'
        ))
        assert pf == expected
        assert pf._config == config
        assert pf.size == 3

    def test_player_number_passed_correctly(self):
        pf = PlayerField.from_user_input(42, "**\n**")
        assert pf.owner == 42
        assert pf._config == Config(field_columns=2, field_rows=2)

    def test_entire_column_ignored_if_all_stars(self):
        field_str = dedent("""\
            *1
            *2""")
        pf = PlayerField.from_user_input(7, field_str)
        config = Config(field_columns=2, field_rows=2)
        expected = PlayerField(7, config=config, columns=(
            Column(size=2),  # столбец 0: две '*'
            Column(cells=(1, 2), size=2),  # столбец 1: '1','2'
        ))
        assert pf == expected
        assert pf._config == config

    def test_columns_order_matches_text(self):
        field_str = dedent("""\
            12
            34""")
        pf = PlayerField.from_user_input(8, field_str)
        config = Config(field_columns=2, field_rows=2)
        expected = PlayerField(8, config=config, columns=(
            Column(cells=(1, 3), size=2),  # столбец 0: сверху вниз 1, 3
            Column(cells=(2, 4), size=2),  # столбец 1: 2, 4
        ))
        assert pf == expected
        assert pf._config == config
