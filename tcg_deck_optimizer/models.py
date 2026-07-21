"""Typed data models for cards, decks, and the metagame field.

Implemented with :mod:`dataclasses` so the package has no hard third-party
dependency. All models are immutable where practical (frozen dataclasses) and
validate their invariants in ``__post_init__``.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .config import DEFAULT_DECK_SIZE, DEFAULT_MAX_COPIES, OPENING_HAND_SIZE


@dataclass(frozen=True)
class Card:
    """A single card definition.

    ``cmc`` is the converted mana cost. ``power`` and ``toughness`` are the
    printed stats (0 for non-creature cards). ``tags`` is a free-form set of
    synergy keywords (e.g. ``{"goblin", "tribal", "draw"}``). ``types`` are the
    card types (e.g. ``["creature", "land"]``).
    """

    name: str
    cmc: int = 0
    power: int = 0
    toughness: int = 0
    types: Tuple[str, ...] = ()
    tags: Tuple[str, ...] = ()
    text: str = ""

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("Card.name must be non-empty")
        if self.cmc < 0:
            raise ValueError(f"Card.cmc must be >= 0, got {self.cmc} for {self.name!r}")
        if self.types and not isinstance(self.types, tuple):
            object.__setattr__(self, "types", tuple(self.types))
        if self.tags and not isinstance(self.tags, tuple):
            object.__setattr__(self, "tags", tuple(self.tags))

    @property
    def stats_total(self) -> int:
        """Sum of power + toughness (the vanilla-test numerator)."""
        return self.power + self.toughness

    @property
    def is_land(self) -> bool:
        return "land" in {t.lower() for t in self.types}

    @property
    def is_creature(self) -> bool:
        return "creature" in {t.lower() for t in self.types}

    def tag_set(self) -> set:
        return {t.lower() for t in self.tags}


@dataclass
class Deck:
    """An ordered deck list: a multiset of :class:`Card` references.

    The ``cards`` list holds one entry per physical copy. Helper accessors keep
    the model ergonomic for the engine.
    """

    name: str
    cards: List[Card] = field(default_factory=list)
    sideboard: List[Card] = field(default_factory=list)
    archetype: Optional[str] = None

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("Deck.name must be non-empty")

    # ---- accessors --------------------------------------------------------
    @property
    def size(self) -> int:
        return len(self.cards)

    @property
    def nonland_size(self) -> int:
        return sum(1 for c in self.cards if not c.is_land)

    @property
    def land_count(self) -> int:
        return sum(1 for c in self.cards if c.is_land)

    def copies_of(self, card_name: str) -> int:
        return sum(1 for c in self.cards if c.name == card_name)

    def card_counts(self) -> Dict[str, int]:
        """Return ``{card_name: copy_count}``."""
        counts: Dict[str, int] = {}
        for c in self.cards:
            counts[c.name] = counts.get(c.name, 0) + 1
        return counts

    def tag_counts(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for c in self.cards:
            for tag in c.tag_set():
                counts[tag] = counts.get(tag, 0) + 1
        return counts

    def mana_curve(self) -> Dict[int, int]:
        """Return ``{cmc_bucket: nonland_card_count}`` bucketing >=6 to 6."""
        curve: Dict[int, int] = {i: 0 for i in (1, 2, 3, 4, 5, 6)}
        for c in self.cards:
            if c.is_land:
                continue
            bucket = min(max(c.cmc, 1), 6)
            curve[bucket] += 1
        return curve

    def validate(self, deck_size: int = DEFAULT_DECK_SIZE,
                 max_copies: int = DEFAULT_MAX_COPIES) -> List[str]:
        """Return a list of validation errors (empty == valid).

        Basic lands (tagged `basic`) are exempt from the per-card copy cap,
        mirroring constructed-deck legality for every major TCG/CCG.
        """
        errors: List[str] = []
        if self.size < deck_size:
            errors.append(f"deck size {self.size} < required {deck_size}")
        counts = self.card_counts()
        name_to_card = {c.name: c for c in self.cards}
        for name, n in counts.items():
            card = name_to_card.get(name)
            if card is not None and "basic" in {t.lower() for t in card.tags}:
                continue
            if n > max_copies:
                errors.append(f"{name!r} has {n} copies > max {max_copies}")
        if self.land_count == 0:
            errors.append("deck contains no lands")
        return errors


@dataclass(frozen=True)
class MetaDeck:
    """A competitor deck in the metagame field, with its metagame share."""

    name: str
    archetype: str
    share: float  # 0..1 fraction of the field

    def __post_init__(self) -> None:
        if not self.name:
            raise ValueError("MetaDeck.name must be non-empty")
        if not 0.0 <= self.share <= 1.0:
            raise ValueError(f"MetaDeck.share must be 0..1, got {self.share}")


@dataclass(frozen=True)
class MetaField:
    """A metagame: a normalized list of competing decks with their shares."""

    decks: Tuple[MetaDeck, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        total = sum(d.share for d in self.decks)
        if self.decks and abs(total - 1.0) > 1e-3:
            # Auto-normalize rather than reject; record the deviation.
            scale = 1.0 / total if total > 0 else 1.0
            object.__setattr__(
                self,
                "decks",
                tuple(
                    MetaDeck(name=d.name, archetype=d.archetype, share=round(d.share * scale, 6))
                    for d in self.decks
                ),
            )

    @property
    def is_empty(self) -> bool:
        return len(self.decks) == 0

    def archetype_shares(self) -> Dict[str, float]:
        shares: Dict[str, float] = {}
        for d in self.decks:
            shares[d.archetype] = shares.get(d.archetype, 0.0) + d.share
        return shares


@dataclass(frozen=True)
class MulliganConfig:
    """Parameters for the mulligan decision solver."""

    opening_hand_size: int = OPENING_HAND_SIZE
    min_keep_lands: int = 2
    max_keep_lands: int = 5
    allow_scry_after_mulligan: bool = True
    cost_per_mulligan: float = 0.05  # expected win-rate penalty per mulligan


__all__ = [
    "Card", "Deck", "MetaDeck", "MetaField", "MulliganConfig",
]