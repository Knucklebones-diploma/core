import pytest

from knuclebones_core.column.column import Column


class TestColumnEquality:
    """Тесты для метода __eq__ класса Column."""

    # ------------------------------------------------------------------
    # Позитивные случаи (равенство)
    # ------------------------------------------------------------------
    @pytest.mark.parametrize(
        "col1, col2",
        [
            # Одинаковые cells и size
            (Column(cells=(1, 2, 3), size=3), Column(cells=(1, 2, 3), size=3)),
            # Пустые колонки (cells=[], size любое допустимое)
            (Column(cells=(), size=5), Column(cells=(), size=5)),
            # size отличается, но колонки разные (это негатив) – сюда не кладём
            # Создание через конструктор и через from_user_input
            (
                    Column(cells=(10, 20), size=2),
                    Column.from_user_input("10\n20"),
            ),
            # Колонка с size больше количества cells (из-за '*')
            (
                    Column(cells=(7, 8, 9), size=5),
                    Column(cells=(7, 8, 9), size=5),
            ),
            # Разный порядок элементов в cells (list упорядочен)
            (Column(cells=(1, 2), size=2), Column(cells=(2, 1), size=2)),
        ],
        ids=[
            "identical_filled",
            "identical_empty",
            "constructor_vs_from_user_input",
            "size_greater_than_cells",
            "different_order",
        ],
    )
    def test_equal_columns(self, col1, col2):
        """Объекты с одинаковыми атрибутами должны быть равны."""
        assert col1 == col2
        assert col2 == col1  # симметричность
        assert col1 == col1  # рефлексивность
        assert col2 == col2

    # ------------------------------------------------------------------
    # Негативные случаи (неравенство)
    # ------------------------------------------------------------------
    @pytest.mark.parametrize(
        "col1, col2",
        [
            # Разные cells
            (Column(cells=(1, 2), size=2), Column(cells=(1, 3), size=2)),
            # Разные size
            (Column(cells=(1, 2), size=2), Column(cells=(1, 2), size=3)),
            # Один пустой, другой нет
            (Column(cells=(), size=2), Column(cells=(1, ), size=2)),
            # Разные размеры при пустых cells (size разный)
            (Column(cells=(), size=2), Column(cells=(), size=5)),
        ],
        ids=[
            "different_cells",
            "different_size",
            "empty_vs_nonempty",
            "different_size_empty_cells",
        ],
    )
    def test_not_equal_columns(self, col1, col2):
        """Объекты с разными атрибутами не должны быть равны."""
        assert col1 != col2
        assert col2 != col1  # симметричность

    # ------------------------------------------------------------------
    # Сравнение с объектами других типов
    # ------------------------------------------------------------------
    @pytest.mark.parametrize(
        "other",
        [
            None,
            123,
            "string",
            [1, 2, 3],
            {"cells": [1], "size": 2},
            Column,  # сам класс
        ],
        ids=[
            "None",
            "int",
            "str",
            "list",
            "dict",
            "class",
        ],
    )
    def test_equality_with_non_column(self, other):
        """Сравнение с объектом не-Column должно возвращать NotImplemented или False.
        Проверяем оба допустимых варианта из типичной реализации.
        """
        col = Column(cells=(1, 2), size=2)
        # Если __eq__ возвращает NotImplemented, Python попытается вызвать __eq__ у other,
        # либо вернёт False при отсутствии подходящего метода. Мы проверяем, что результат
        # не вызывает TypeError и является False.
        result = col == other
        # При возврате NotImplemented это всё равно приведёт к False на уровне оператора ==
        assert result is False, f"Expected False, got {result}"
        # Также проверяем обратное сравнение (если у другого типа нет своего __eq__,
        # Python вызовет col.__eq__ с аргументом other)
        result_reverse = other == col
        assert result_reverse is False, f"Reverse comparison expected False, got {result_reverse}"

    def test_reflexivity_for_multiple_instances(self):
        """Рефлексивность: колонка всегда равна сама себе."""
        col = Column(cells=(5, 6, 7), size=3)
        assert col == col

    def test_equality_with_identical_from_user_input(self):
        """Две колонки, созданные через from_user_input с одинаковой строкой, должны быть равны."""
        col1 = Column.from_user_input("10\n*\n30")
        col2 = Column.from_user_input("10\n*\n30")
        assert col1 == col2
        # и с конструктором
        col3 = Column(cells=(10, 30), size=3)
        assert col1 == col3
