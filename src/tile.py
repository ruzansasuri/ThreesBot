from dataclasses import dataclass

from src.logs import Logs

logs = Logs()

VALID_VALUES = {0, 1, 2, 3, 6, 12, 24, 48, 96, 192, 384, 768, 1536, 3072, 6144, 12288,
                24576, 49152, 98304}

@dataclass(frozen=True)
class Tile:
    """A class representing a tile in Threes!."""
    _value: int = 0

    def __post_init__(self):
        if self._value not in VALID_VALUES:
            raise ValueError(f"Invalid tile value: {self._value}")

    def get_value(self):
        return self._value
    
    def can_merge(self, other):
        if self._value is None or other._value is None or self._value <= 0 or other._value <= 0 :
            return False
        if (self._value == 1 and other._value == 2) or (self._value == 2 and other._value == 1):
            return True
        if self._value < 3 or other._value < 3:
            return False
        if self._value >= 3 and other._value >=3 and self._value == other._value:
            return True
        return False
    
    def _merge(self, other: 'Tile'):
        newTile = Tile(self._value + other.get_value())
        return newTile
    
    def merge(self, other: 'Tile'):
        if not self.can_merge(other):
            logs.error("Tiles cannot be merged")
            return None
        return self._merge(other)
    
    def is_empty(self):
        if self._value is None:
            logs.warning("Tile value is None")
            return True
        return self._value == 0

    def __repr__(self):
        return f"{self._value}"


EMPTY = Tile(0)