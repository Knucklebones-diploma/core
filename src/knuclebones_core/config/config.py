from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    field_columns: int
    field_rows: int
