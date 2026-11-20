import pytest

from knuclebones_core.column.column import Column, ColumnErrorCodes


class TestCreateByKwargs:
    """Проверка эквивалентности колонок, созданных через kwarg cells и через add."""

    @pytest.mark.parametrize(
        "cells_arg, expected_cells, size",
        [
            # cells передан как кортеж
            ((10, 20), (10, 20), 5),  # size указан явно
            ((), (), 2),  # пустой кортеж cells
            (None, (), 2),  # cells=None – должно дать пустой кортеж
            ((1, 2, 3), (1, 2, 3), 3),  # длина cells равна size
            ([1, 2], (1, 2), 3),
        ],
        ids=[
            "custom_size",
            "empty_cells",
            "cells_is_none",
            "cells_count_equal_to_size",
            "list_cells"
        ]
    )
    def test_column_created_via_cells_equals_via_add(self, cells_arg, expected_cells, size):
        """Колонка, созданная через cells, должна быть идентична колонке, заполненной через add."""

        # Размер колонки всегда задаётся явно
        col_from_cells = Column(cells=cells_arg, size=size)

        # Создаём колонку без cells, затем добавляем элементы по одному
        col_from_add = Column(size=size)

        for value in expected_cells:
            col_from_add = col_from_add.add(value)

        # колонки должны совпадать
        assert col_from_cells == col_from_add

        # Сравниваем атрибуты
        assert col_from_cells._cells == col_from_add._cells == expected_cells
        # size должен сохраняться одинаково при обоих способах создания
        assert col_from_cells.size == col_from_add.size == size

    @pytest.mark.parametrize("cells", [None, (), (1,)])
    @pytest.mark.parametrize("size", [0, -1, -10])
    def test_rejects_non_positive_size(self, size, cells):
        with pytest.raises(ValueError, match="^size must be greater than zero$"):
            Column(cells=cells, size=size)

    @pytest.mark.parametrize("cells", [None, (), (1,)])
    @pytest.mark.parametrize("size", [True, False, 1.5, 3.0, "3", None])
    def test_rejects_non_integer_size(self, size, cells):
        with pytest.raises(TypeError, match="^size must be an integer$"):
            Column(cells=cells, size=size)

    def test_size_smaller_than_passed_cells(self):
        """Колонка не должна включать в себя больше клеток чем ее size"""
        cells = (1, 2, 3)
        size = 2

        # передача cells при инициализации
        with pytest.raises(ValueError, match=ColumnErrorCodes.CELLS_MUST_BE_LESS_OR_EQUAL_TO_SIZE):
            Column(cells=cells, size=size)

        col_from_add = Column(size=size)

        # заполнение cells выше size
        with pytest.raises(ValueError, match=ColumnErrorCodes.COLUMN_IS_FULL):
            for cell in cells:
                col_from_add = col_from_add.add(cell)
