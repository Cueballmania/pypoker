import random
from dataclasses import dataclass, field
from enum import Enum

class Suit(Enum):
    # Suit enumeration, string rep and int rep
    CLUBS    = ("C", 1 << 12) # 4096
    DIAMONDS = ("D", 1 << 13) # 8192
    HEARTS   = ("H", 1 << 14) # 16384
    SPADES   = ("S", 1 << 15) # 32768

    def __init__(self, str_rep, int_val) -> None:
        self.str_rep = str_rep
        self.int_val = int_val

    def __str__(self) -> str:
        return self.str_rep

class Rank(Enum):
    # Rank enumeration, string rep and integer rep
    # Integer is made up of two bit shifted values and a prime
    # The first bitshift is an index shifted by a byte
    # The second bitshift is an indicator shifted by two
    # bytes PLUS an the index
    TWO   = ("2", (0 << 8) + (1 << 16) + 2)
    THREE = ("3", (1 << 8) + (1 << 17) + 3)
    FOUR  = ("4", (2 << 8) + (1 << 18) + 5)
    FIVE  = ("5", (3 << 8) + (1 << 19) + 7)
    SIX   = ("6", (4 << 8) + (1 << 20) + 9)
    SEVEN = ("7", (5 << 8) + (1 << 21) + 11)
    EIGHT = ("8", (6 << 8) + (1 << 22) + 13)
    NINE  = ("9", (7 << 8) + (1 << 23) + 17)
    TEN   = ("T", (8 << 8) + (1 << 24) + 23)
    JACK  = ("J", (9 << 8) + (1 << 25) + 29)
    QUEEN = ("Q", (10 << 8) + (1 << 26) + 31)
    KING  = ("K", (11 << 8) + (1 << 27) + 37)
    ACE   = ("A", (12 << 8) + (1 << 28) + 41)

    def __init__(self, str_rep, int_val) -> None:
        self.str_rep = str_rep
        self.int_val = int_val

    def __str__(self) -> str:
        return self.str_rep

@dataclass(frozen=True)
class Card:
    suit: Suit
    rank: Rank
    integer: int = field(init=False)

    def __post_init__(self):
        card_int = self.suit.int_val + self.rank.int_val
        object.__setattr__(self, 'integer', card_int)

    def __repr__(self) -> str:
        return f"Card(rank = {self.rank.name}, suit = {self.suit.name})"

    def __str__(self) -> str:
        return f"{self.rank}{self.suit}"

_COMPLETE_DECK = [Card(s, r) for s in Suit for r in Rank]

class Deck:
    def __init__(self) -> None:
        self.deck = _COMPLETE_DECK.copy()
        self.shuffle()

    def shuffle(self) -> None:
        random.SystemRandom().shuffle(self.deck)

    def deal(self, count: int = 1) -> list[Card]:
        """Remove and return `count` cards from the top of the deck."""
        return [self.deck.pop(0) for _ in range(count)]

    def draw(self) -> list[Card]:
        """Draw a single card from the top."""
        return [self.deck.pop(0)]

    def __len__(self) -> int:
        return len(self.deck)

    def __iter__(self):
        return iter(self.deck)
