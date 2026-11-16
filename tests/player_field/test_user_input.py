from textwrap import dedent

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
