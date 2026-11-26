from enum import Enum
from random import choice, randint
from typing import Self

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

    def __init__(self, config: Config, start_fields: list[PlayerField] | None = None, start_player: int = 1) -> None:
        if not isinstance(config, Config):
            raise TypeError('config must be a Config instance')
        if isinstance(start_player, bool) or not isinstance(start_player, int):
            raise TypeError('start_player must be an integer')
        if start_player not in (1, 2):
            raise ValueError('start_player must be 1 or 2')
        if start_fields is not None:
            if not isinstance(start_fields, list):
                raise TypeError('start_fields must be a list of PlayerField instances or None')
            if len(start_fields) != 2:
                raise ValueError('start_fields must contain exactly two fields')
            if any(not isinstance(field, PlayerField) for field in start_fields):
                raise TypeError('start_fields must contain PlayerField instances')
            if any(field.config != config for field in start_fields):
                raise ValueError('start fields must use the game config')

        self._config = config
        # Сохраняем вызов без аргументов для переопределений, например AiGame.
        self._initialize()
        if start_fields is not None:
            self.fields = list(start_fields)
        self._current_player = start_player
        self._game_over = self._is_game_ended()

    @classmethod
    def from_field_strs(cls, field1_str: str, field2_str: str, *, start_player: int | None = None,
                        config: Config) -> Self:
        field1 = PlayerField.from_str(field1_str, config)
        field2 = PlayerField.from_str(field2_str, config)

        return cls(
            config, start_fields=[field1, field2],
            start_player=1 if start_player is None else start_player,
        )

    @property
    def config(self) -> Config:
        return self._config

    def _initialize(self) -> None:
        self.fields = [PlayerField(config=self._config), PlayerField(config=self._config)]
        self._current_player = 1
        self._game_over = False

    @property
    def current_player(self) -> int:
        return self._current_player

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
        return any(not field.can_make_moves() for field in self.fields)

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

    def available_player_moves(self, player: int) -> list[int]:
        if self._game_over:
            return []
        return self.fields[player - 1].available_moves()

    def available_moves(self) -> list[int]:
       return self.available_player_moves(self._current_player)

    def restart(self):
        self._initialize()

    def print(self) -> None:
        self.fields[0].print()
        print('-----')
        self.fields[1].print()
        print()

    def roll_dice(self) -> int:
        return randint(1, self.config.dice_sides)
