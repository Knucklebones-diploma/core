import pytest

from knuclebones_core.column.column import Column


class TestColumnCount:
    """Тесты для метода count класса Column."""

    @pytest.mark.parametrize(
        "column, dice_roll, expected",
        [
            # Значения не повторяются
            (Column(cells=(2, 3), size=2), 2, 1),
            (Column(cells=(2, 3), size=2), 3, 1),
            # Значения нет в колонке
            (Column(cells=(2, 3), size=2), 1, 0),
            (Column(cells=(2, 3), size=2), 6, 0),
            # Пустая колонка
            (Column(cells=(), size=3), 4, 0),
            # Пара одинаковых
            (Column(cells=(4, 4), size=2), 4, 2),
            # Тройка одинаковых
            (Column(cells=(6, 6, 6), size=3), 6, 3),
            # Пара плюс лишняя кость
            (Column(cells=(1, 5, 1), size=3), 1, 2),
            (Column(cells=(1, 5, 1), size=3), 5, 1),
            # Колонка не заполнена до конца
            (Column(cells=(3,), size=3), 3, 1),
        ],
        ids=[
            "single_first",
            "single_second",
            "absent_low",
            "absent_high",
            "empty_column",
            "pair",
            "triple",
            "pair_among_others",
            "single_among_others",
            "partially_filled",
        ],
    )
    def test_count(self, column: Column, dice_roll: int, expected: int):
        assert column.count(dice_roll) == expected

    def test_count_matches_score(self):
        """Счёт колонки - это сумма значений, умноженных на их количество."""
        column = Column(cells=(4, 1, 4), size=3)

        assert column.count(4) == 2
        assert column.count(1) == 1
        # 4*2 + 1*1 + 4*2 = 17, пример из правил игры
        assert column.score() == 17

    def test_count_ignores_insertion_order(self):
        assert Column(cells=(1, 2), size=2).count(1) == Column(cells=(2, 1), size=2).count(1)
