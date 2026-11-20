from enum import Enum

from ..config.config import Config
from ..player_field.player_field import PlayerField


class GameErrors(Enum):
    GameEnded = 'Game already ended'


class GameWinners(Enum):
    FirstPlayer = 'FirstPlayer'
    SecondPlayer = 'SecondPlayer'
    Draw = 'Draw'


class Game:
    fields: list[PlayerField]
    _current_player: int
    _game_over: bool
    _config: Config

    def __init__(self, config: Config) -> None:
        self._config = config
        self._initialize()

    @property
    def config(self) -> Config:
        return self._config

    def _initialize(self) -> None:
        self.fields: list[PlayerField] = [PlayerField(1, config=self._config), PlayerField(2, config=self._config)]
        self._current_player: int = 1
        self._game_over = False

    def _end_game(self) -> None:
        self._game_over = True

    def get_winner(self) -> GameWinners | None:
        """Возвращает итог партии или None, пока она не завершена."""
        if not self._game_over:
            return None

        score = self.score()

        if score[0] > score[1]:
            return GameWinners.FirstPlayer

        if score[1] > score[0]:
            return GameWinners.SecondPlayer

        if score[0] == score[1]:
            return GameWinners.Draw

        return None

    def _is_game_ended(self) -> bool:
        return not self.fields[self._current_player - 1].can_make_moves()

    def make_move(self, dice_result: int, x: int) -> None:
        if self._game_over:
            raise Exception(GameErrors.GameEnded.value)

        player_index = self._current_player - 1
        opponent_index = 1 - player_index
        updated_player = self.fields[player_index].make_move(dice_result, x)
        updated_opponent = self.fields[opponent_index].remove_same(dice_result, x)

        self.fields[player_index] = updated_player
        self.fields[opponent_index] = updated_opponent

        if self._is_game_ended():
            self._end_game()
            return

        self._current_player = 3 - self._current_player

    def score(self) -> tuple[int, int]:
        return tuple(map(lambda x: x.score(), self.fields))

    def available_moves(self) -> list[int]:
        return self.fields[self._current_player - 1].available_moves()

    def restart(self):
        self._initialize()

    def print(self) -> None:
        self.fields[0].print()
        print('-----')
        self.fields[1].print()
        print()


if __name__ == '__main__':
    config = Config(
        field_columns=3,
        field_rows=3
    )

    game = Game(config)
    game.make_move(1, 0)
    game.print()
    game.make_move(2, 0)
    game.print()

    game.make_move(2, 0)
    game.print()

    game.make_move(2, 1)
    game.print()

    game.make_move(1, 1)
    game.print()

    game.make_move(2, 1)
    game.print()

    game.make_move(2, 1)
    game.print()
