import pytest

from knuclebones_core.column.column import Column
from knuclebones_core.config.config import Config
from knuclebones_core.player_field.player_field import PlayerField


class TestPlayerFieldInit:
    """Тесты инициализации класса PlayerField."""

    def test_init_with_config(self):
        """Размер пустого поля и его колонок задаётся конфигурацией."""
        config = Config(field_columns=3, field_rows=3)
        pf = PlayerField(config=config)
        assert pf._config is config
        assert pf.size == config.field_columns
        assert isinstance(pf.field, tuple)
        assert len(pf.field) == config.field_columns
        for col in pf.field:
            assert isinstance(col, Column)
            assert col == Column(size=config.field_rows)

    @pytest.mark.parametrize("columns, rows", [(1, 1), (4, 2), (1, 4), (2, 5)])
    def test_init_with_and_custom_config(self, columns, rows):
        """Число колонок и их высота независимо берутся из конфигурации."""
        config = Config(field_columns=columns, field_rows=rows)
        pf = PlayerField(config=config)
        assert pf.size == columns
        assert len(pf.field) == columns
        for col in pf.field:
            assert isinstance(col, Column)
            assert col == Column(size=rows)

    def test_init_with_columns_and_config(self):
        """Переданные колонки сохраняют содержимое и идентичность."""
        config = Config(field_columns=2, field_rows=2)
        col1 = Column(cells=(1, 2), size=2)
        col2 = Column(cells=(3, 4), size=2)
        columns = (col1, col2)
        pf = PlayerField(config=config, columns=columns)
        assert pf._config is config
        assert pf.size == 2
        assert pf.field is columns
        assert pf.field[0] is col1
        assert pf.field[1] is col2

    def test_init_with_columns_does_not_recreate_them(self):
        """Готовые колонки не заменяются пустыми колонками из конфигурации."""
        config = Config(field_columns=3, field_rows=3)
        columns = (Column(cells=(1,), size=3), Column(size=3), Column(cells=(2,), size=3))
        pf = PlayerField(config=config, columns=columns)
        assert pf.size == 3
        assert len(pf.field) == 3
        assert pf.field is columns
        assert pf.field[0].cells == (1,)
        assert pf.field[2].cells == (2,)

    def test_init_rejects_empty_columns(self):
        """Пустые колонки не соответствуют положительной ширине поля."""
        config = Config(field_columns=3, field_rows=3)

        with pytest.raises(ValueError, match=r"config\.field_columns"):
            PlayerField(config=config, columns=())

    @pytest.mark.parametrize("column_count", [1, 2, 4])
    def test_init_rejects_columns_count_mismatch(self, column_count):
        config = Config(field_columns=3, field_rows=2)
        columns = tuple(Column(size=2) for _ in range(column_count))

        with pytest.raises(ValueError, match=r"config\.field_columns"):
            PlayerField(config=config, columns=columns)

    @pytest.mark.parametrize("column_index", [0, 1])
    @pytest.mark.parametrize("rows", [2, 4])
    def test_init_rejects_column_height_mismatch(self, column_index, rows):
        config = Config(field_columns=2, field_rows=3)
        columns = [Column(size=3), Column(size=3)]
        columns[column_index] = Column(size=rows)

        with pytest.raises(ValueError, match=r"config\.field_rows"):
            PlayerField(config=config, columns=tuple(columns))

    def test_init_with_columns_none_explicit(self):
        """При columns=None пустые колонки создаются по конфигурации."""
        config = Config(field_columns=3, field_rows=2)
        pf = PlayerField(config=config, columns=None)
        assert pf.size == 3
        assert len(pf.field) == 3
        for col in pf.field:
            assert col == Column(size=config.field_rows)

    def test_equality_of_fields_with_same_initialization(self):
        """Два PlayerField, созданные одинаково, должны быть равны по __eq__."""
        config = Config(field_columns=2, field_rows=3)
        pf1 = PlayerField(config=config)
        pf2 = PlayerField(config=config)
        assert pf1 == pf2

        # С columns, созданные одинаково
        cols = (Column(cells=(1,), size=3), Column(cells=(2,), size=3))
        pf4 = PlayerField(config=config, columns=cols)
        pf5 = PlayerField(config=config, columns=(
            Column(cells=(1,), size=3), Column(cells=(2,), size=3),
        ))
        assert pf4 == pf5

    def test_inequality_different_field(self):
        """PlayerField с разным содержимым не должны быть равны."""
        pf1 = PlayerField(config=Config(field_columns=2, field_rows=3))
        pf2 = PlayerField(config=Config(field_columns=3, field_rows=3))
        assert pf1 != pf2

        cols = (Column(cells=(1,), size=3),)
        pf3 = PlayerField(config=Config(field_columns=1, field_rows=3), columns=cols)
        assert pf1 != pf3

    def test_make_move_preserves_config_and_original_field(self):
        config = Config(field_columns=2, field_rows=4)
        pf = PlayerField(config=config)

        updated = pf.make_move(4, 1)

        assert updated is not pf
        assert updated._config is config
        assert updated.size == config.field_columns
        assert all(col.size == config.field_rows for col in updated.field)
        assert updated.field[1].cells == (4,)
        assert pf.field[1].cells == ()
        assert updated.field[0] is pf.field[0]

    def test_remove_same_preserves_config_and_original_field(self):
        config = Config(field_columns=2, field_rows=4)
        columns = (Column(cells=(4, 2, 4), size=4), Column(size=4))
        pf = PlayerField(config=config, columns=columns)

        updated = pf.remove_same(4, 0)

        assert updated is not pf
        assert updated._config is config
        assert updated.size == config.field_columns
        assert all(col.size == config.field_rows for col in updated.field)
        assert updated.field[0].cells == (2,)
        assert pf.field[0].cells == (4, 2, 4)
        assert updated.field[1] is pf.field[1]
