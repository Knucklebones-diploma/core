from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    field_columns: int
    field_rows: int
    dice_sides: int = 6

    def __post_init__(self) -> None:
        for field_name in ('field_columns', 'field_rows', 'dice_sides'):
            value = getattr(self, field_name)
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f'{field_name} must be an integer')
            if value <= 0:
                raise ValueError(f'{field_name} must be greater than zero')

        if self.dice_sides > 6:
            raise ValueError('dice_sides must be less than or equal to 6')
