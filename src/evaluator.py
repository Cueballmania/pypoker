from functools import reduce
from itertools import combinations
from collections import defaultdict
import pickle
import typing
from enum import Enum
from src.cards import Card, Suit
from pathlib import Path

class HandClass(Enum):
    STRAIGHT_FLUSH = "Straight Flush"
    QUADS = "Quads"
    FULL_HOUSE = "Full House"
    FLUSH = "Flush"
    STRAIGHT = "Straight"
    TRIPS = "Trips"
    TWO_PAIR = "Two Pair"
    PAIR = "Pair"
    HIGH_CARD = "High Card"

class HandEvaluator:
    """
    Evaluates poker hands using precomputed lookup tables for speed.

    Supports both:
    - 5-card hands (traditional evaluation)
    - 7-card hands (choosing the best 5 out of 7)

    Lookup tables must be pre-generated and stored as pickle files.
    """
    STRAIGHT_FLUSH_MAX = 10
    QUADS_MAX = 166
    FULL_HOUSE_MAX = 322
    FLUSH_MAX = 1599
    STRAIGHT_MAX = 1609
    TRIPS_MAX = 2467
    TWO_PAIR_MAX = 3325
    PAIR_MAX = 6185

    _PERFECT_HASH_CACHE = None
    
    def __init__(self, seven = False) -> None:
        """
        Initialize the evaluator and load lookup dictionaries.

        Args:
            seven: If True, evaluates 7-card hands. Otherwise, evaluates 5-card hands.

        Raises:
            ValueError: If lookup dictionaries cannot be loaded.
        """
        self.seven = seven
        self.five = not seven

        if self.five:
            try:
                flush_path = self._data_path("flush_dict.pkl")
                prime_path = self._data_path("prime_dict.pkl")

                self.flush_dict = pickle.loads(flush_path.read_bytes())
                self.prime_dict = pickle.loads(prime_path.read_bytes())

            except (FileNotFoundError, pickle.UnpicklingError) as e:
                    raise ValueError("Failed loading lookup dicts") from e
        else:
            if HandEvaluator._PERFECT_HASH_CACHE is None:
                HandEvaluator._PERFECT_HASH_CACHE = self._create_perfect_hash7()
            self.perfect_hash = HandEvaluator._PERFECT_HASH_CACHE

            try:
                flush_path = self._data_path("flush_dict.pkl")
                seven_path = self._data_path("seven_dict.pkl")

                self.flush_dict = pickle.loads(flush_path.read_bytes())
                self.seven_dict = pickle.loads(seven_path.read_bytes())

            except (FileNotFoundError, pickle.UnpicklingError) as e:
                raise ValueError("Failed loading lookup dicts") from e

    def eval(self, hand: list[Card]) -> int:
        """
        Evaluate a hand and return its rank value.

        Args:
            hand: A list of Card objects.

        Returns:
            An integer hand rank (lower is better).

        Raises:
            ValueError: If the number of cards does not match the evaluator type.
        """
        num_cards = len(hand)

        if (self.seven and num_cards == 7):
            return self._eval7(hand)
        elif (self.five and num_cards == 5):
            return self._eval5(hand)
        else:
            raise ValueError(f"Expected {'7' if self.seven else '5'} \
                                cards, got {num_cards}")

    def eval_class(self, hand: list[Card]) -> HandClass:
        """
        Evaluate a hand and returns its hand class.
        
        Args:
            hand: A list of Card objects.

        Returns:
            A HandClass value

        Raises:
            ValueError from self.eval.
        """
        value = self.eval(hand)
        return self.hand_class(value)

    def _eval5(self, hand: list[Card]) -> int:
        """
        Evaluate a 5-card hand using lookup dictionaries.

        Returns:
            Integer rank value.
        """
        same_suit = self._flush5(hand)

        if same_suit:
            index = self._unique(hand)
            return self.flush_dict[index]
        else:
            index = self._primes(hand)
            return self.prime_dict[index]

    def _flush5(self, hand: list[Card]) -> bool:
        """
        Check if all cards are the same suit.

        Returns:
            True if flush, False otherwise.
        """

        flush_and = reduce(lambda x, y: x & y, [h.integer for h in hand])
        return (flush_and & 0xF000) != 0

    def _unique(self, hand: list[Card]) -> int:
        """
        Compute a bitmask index representing unique card ranks in the hand.

        Returns:
            Integer index for flush dictionary lookup.
        """

        card_ors = reduce(lambda x, y: x | y, [h.integer for h in hand])
        return card_ors >> 16

    def _primes(self, hand: list[Card]) -> int:
        """
        Compute the product of prime rank values for a hand.

        Returns:
            Integer product used for non-flush hand lookup.
        """
        card_primes = [(h.integer & 0xFF) for h in hand]
        return reduce(lambda x, y: x * y, card_primes)

    def _eval7(self, hand: list[Card]) -> int:
        """
        Evaluate a 7-card hand using flush and 7-card lookup dictionaries.

        Returns:
            Integer rank value.
        """
        cards_by_suit = defaultdict(list)
        for card in hand:
            cards_by_suit[card.suit.name].append(card)

        for suit_group in cards_by_suit.values():
            if len(suit_group) >= 5:
                index = self._unique(suit_group)
                return self.flush_dict[index]

        hand_indicators = self._hand_to_indexlist(hand)
        return self.seven_dict[self._7card_lookup(hand_indicators)]

    def _create_perfect_hash7(self) -> None:
        """
        Create the perfect hash table for 7-card non-flush hands.

        Returns:
            A 2D list used for 7-card lookup index calculation.
        """
        c = [[0] * 8 for _ in range(14)]
        c[0][0] = 1

        for pos in range(1, 14):
            for rem in range(8):
                total = 0
                for k in range(0, min(4,rem) + 1):
                    total += c[pos-1][rem-k]
                c[pos][rem] = total
        
        return c

    def _7card_lookup(self, x: list[int]) -> int:
        """
        Convert a 7-card rank count list into a perfect hash index.

        Args:
            x: List of rank counts (length 13).

        Returns:
            Integer index for 7-card dictionary lookup.
        """
        remaining = 7
        idx = 0
        for i in range(13):
            r_remaining = 13 - (i+1)
            for v in range(0, x[i]):
                if remaining - v < 0:
                    break
                idx += self.perfect_hash[r_remaining][remaining - v]
            remaining -= x[i]
        return idx

    def _hand_to_indexlist(self, hand: list[Card]) -> list[int]:
        """
        Convert a hand into a list of counts per rank (0–12).

        Returns:
            List of integers representing count of each rank.
        """
        bit_counts = [0] * 13
        
        for card in hand:
            num = card.integer >> 16
            assert num != 0 and num & (num - 1) == 0, "Expected a single bit"
            bit_pos = num.bit_length() - 1  # position of the single '1'
            bit_counts[bit_pos] += 1
        return bit_counts

    def _data_path(self, filename: str) -> Path:
        """Creates the data path for the data files"""
        project_root = Path(__file__).parent.parent
        return project_root / "data" / filename


    def hand_class(self, hand_val: int) -> HandClass:
        """
        Convert a hand rank value to its class name.

        Args:
            hand_val: Integer rank from evaluator.

        Returns:
            A string such as 'Full House', 'Pair', etc.

        Raises:
            AssertionError: If value is out of valid range.
        """
        assert hand_val > 0 and hand_val < 7463, "Hand Value Out of Range"

        if hand_val <= self.STRAIGHT_FLUSH_MAX:
            return HandClass.STRAIGHT_FLUSH
        elif hand_val <= self.QUADS_MAX:
            return HandClass.QUADS
        elif hand_val <= self.FULL_HOUSE_MAX:
            return HandClass.FULL_HOUSE
        elif hand_val <= self.FLUSH_MAX:
            return HandClass.FLUSH
        elif hand_val <= self.STRAIGHT_MAX:
            return HandClass.STRAIGHT
        elif hand_val <= self.TRIPS_MAX:
            return HandClass.TRIPS
        elif hand_val <= self.TWO_PAIR_MAX:
            return HandClass.TWO_PAIR
        elif hand_val <= self.PAIR_MAX:
            return HandClass.PAIR
        else:
            return HandClass.HIGH_CARD
