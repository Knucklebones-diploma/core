from textwrap import dedent

import pytest

from knuclebones_core.column.column import Column


class TestFromUserInput:
    """Тесты для метода класса Column.from_user_input"""

    # ----- Успешные сценарии -----
    @pytest.mark.parametrize(
        "input_str, expected_cells, expected_size",
        [
            # Простой случай
            ("1\n2\n3", (1, 2, 3), 3),
            # С отступами – dedent удаляет общий отступ
            ("  1\n  2\n  3", (1, 2, 3), 3),
            # Смесь чисел и '*'
            ("1\n*\n3", (1, 3), 3),
            # Все строки – '*'
            ("*\n*\n*", (), 3),
            # Одна строка со звёздочкой
            ("*", (), 1),
            # Несколько чисел с разнородными пробелами (dedent + strip)
            (" 1\n   *\t\n  3  \n", (1, 3), 3),
            # В конце лишний перенос строки (strip убирает)
            ("10\n20\n", (10, 20), 2),
        ],
        ids=[
            "simple_numbers",
            "with_indentation",
            "mixed_numbers_and_stars",
            "all_stars",
            "single_star",
            "messy_whitespace",
            "trailing_newline",
        ],
    )
    def test_valid_input(self, input_str, expected_cells, expected_size):
        """Корректные строки должны создавать ожидаемую колонку."""
        col = Column.from_user_input(input_str)

        # Создаём эталонную колонку через конструктор
        expected_col = Column(cells=expected_cells, size=expected_size)

        # Сравниваем через __eq__
        assert col == expected_col
        # Для наглядности можно проверить и отдельные атрибуты (опционально)
        assert col.cells == expected_cells
        assert col.size == expected_size

    # ----- Сценарии с ожидаемыми ошибками -----
    @pytest.mark.parametrize(
        "input_str, expected_exception",
        [
            # Пустая строка -> после split одна пустая строка -> int('') -> ValueError
            ("", ValueError),
            # Нечисловая строка (не '*')
            ("abc", ValueError),
            # Смесь корректных чисел и нечислового значения
            ("1\nxyz\n3", ValueError),
        ],
        ids=[
            "empty_string",
            "non_numeric_string",
            "mixed_with_invalid",
        ],
    )
    def test_invalid_input_raises_error(self, input_str, expected_exception):
        """Некорректные строки должны вызывать ValueError при попытке преобразования в int."""
        with pytest.raises(expected_exception):
            Column.from_user_input(input_str)

    def test_size_greater_than_cells_due_to_stars(self):
        """Проверка, что при наличии '*' size больше, чем len(cells), и это допустимо."""
        col = Column.from_user_input("1\n*\n*\n2")
        assert col.cells == (1, 2)
        assert col.size == 4

    def test_dedent_removes_leading_spaces(self):
        """Убеждаемся, что строка с ведущими пробелами обрабатывается корректно."""
        # dedent уберёт общий отступ в 2 пробела
        input_str = dedent("""\
          10
          20
          30""")
        col = Column.from_user_input(input_str)
        assert col.cells == (10, 20, 30)
        assert col.size == 3

    def test_strip_handles_trailing_whitespace(self):
        """Завершающие пробелы и символы новой строки удаляются."""
        col = Column.from_user_input("  5\n  6  \n  *  \n")
        assert col.cells == (5, 6)
        assert col.size == 3
