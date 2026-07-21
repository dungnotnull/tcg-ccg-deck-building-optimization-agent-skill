"""Built-in example card pools used by the CLI demos and the test scenarios.

These are small, hand-tuned MTG-style pools that exercise every archetype and
gate without requiring any external data. They are intentionally compact
rather than exhaustive; the engine scales to arbitrary pools.
"""
from __future__ import annotations

from typing import List, Tuple

from .models import Card


def _c(name: str, cmc: int, power: int, toughness: int,
       types=("creature",), tags=(), text: str = "") -> Card:
    return Card(name=name, cmc=cmc, power=power, toughness=toughness,
                types=types, tags=tags, text=text)


def red_aggro_pool() -> List[Card]:
    """A 20-card MTG-style red aggro pool."""
    pool = [
        _c("Raging Goblin", 1, 1, 1, tags=("goblin", "haste"), text="haste"),
        _c("Goblin Guide", 1, 2, 2, tags=("goblin", "haste", "evasion"), text="haste"),
        _c("Monastery Swiftspear", 1, 1, 2, tags=("haste", "prowess"), text="prowess"),
        _c("Lightning Bolt", 1, 0, 0, types=("instant",), tags=("removal", "burn", "instant"), text="3 damage"),
        _c("Goblin Chainwhirler", 3, 3, 3, tags=("goblin", "removal")),
        _c("Keldon Marauders", 2, 3, 3, tags=("burn")),
        _c("Boggart Ram-Gang", 3, 3, 3, tags=("haste")),
        _c("Ragavan", 1, 2, 1, tags=("haste", "evasion", "draw")),
        _c("Firedrinker Satyr", 1, 2, 1, tags=("aggro")),
        _c("Fanatic of Mogis", 3, 2, 2, tags=("burn", "wincon")),
        _c("Searing Blaze", 2, 0, 0, types=("instant",), tags=("removal", "burn")),
        _c("Skewer the Critics", 1, 0, 0, types=("instant",), tags=("removal", "burn")),
        _c("Burst Lightning", 1, 0, 0, types=("instant",), tags=("removal", "burn")),
        _c("Goblin Bushwhacker", 1, 1, 1, tags=("goblin", "pump")),
        _c("Legion Loyalist", 1, 1, 1, tags=("goblin", "haste")),
        _c("Earthshaker", 3, 3, 2, tags=("removal", "aggro")),
        _c("Mountain", 0, 0, 0, types=("land",), tags=("basic", "mountain")),
        _c("Ragavan Mirror", 3, 0, 0, types=("sorcery",), tags=("draw", "tutor")),
        _c("Guttersnipe", 3, 2, 2, tags=("burn", "wincon")),
        _c("Wizard's Lightning", 2, 0, 0, types=("instant",), tags=("removal", "burn")),
    ]
    # multiply mountains to give land candidates depth
    pool.extend([_c("Mountain", 0, 0, 0, types=("land",), tags=("basic", "mountain")) for _ in range(6)])
    return pool


def blue_control_pool() -> List[Card]:
    """A compact blue control pool."""
    pool = [
        _c("Counterspell", 2, 0, 0, types=("instant",), tags=("counter", "instant"), text="counter target spell"),
        _c("Memory Lapse", 1, 0, 0, types=("instant",), tags=("counter", "instant")),
        _c("Opt", 1, 0, 0, types=("instant",), tags=("draw", "instant")),
        _c("Fact or Fiction", 4, 0, 0, types=("instant",), tags=("draw", "instant")),
        _c("Teferi", 5, 3, 4, tags=("control", "draw", "wincon", "resilient")),
        _c("Wall of Omens", 2, 0, 4, tags=("blocker", "draw", "resilient")),
        _c("Wrath of God", 4, 0, 0, types=("sorcery",), tags=("sweeper", "removal")),
        _c("Supreme Verdict", 4, 0, 0, types=("sorcery",), tags=("sweeper", "removal", "unrefutable")),
        _c("Syncopate", 2, 0, 0, types=("instant",), tags=("counter", "removal", "instant")),
        _c("Absorb", 3, 0, 0, types=("instant",), tags=("counter", "lifelink", "instant")),
        _c("Azcanta", 2, 0, 0, tags=("draw", "tutor", "control")),
        _c("Shark Typhoon", 5, 0, 0, types=("enchantment",), tags=("wincon", "resilient")),
        _c("Castle Vantress", 0, 0, 0, types=("land",), tags=("utility_land", "control")),
        _c("Island", 0, 0, 0, types=("land",), tags=("basic", "island")),
        _c("Plains", 0, 0, 0, types=("land",), tags=("basic", "plains")),
        _c("Hallowed Fountain", 0, 0, 0, types=("land",), tags=("dual_land")),
        _c("Flooded Strand", 0, 0, 0, types=("land",), tags=("fetch")),
        _c("Swords to Plowshares", 1, 0, 0, types=("instant",), tags=("removal", "instant")),
        _c("Celestial Colonnade", 0, 0, 0, types=("land",), tags=("manland", "wincon")),
        _c("Dovin's Veto", 2, 0, 0, types=("instant",), tags=("counter", "unrefutable", "instant")),
    ]
    pool.extend([_c("Island", 0, 0, 0, types=("land",), tags=("basic", "island")) for _ in range(6)])
    return pool


def example_field():
    """Return a small metagame field for demos/tests."""
    from .models import MetaDeck, MetaField
    return MetaField(decks=(
        MetaDeck(name="Red Aggro", archetype="aggro", share=0.40),
        MetaDeck(name="Midrange Pile", archetype="midrange", share=0.30),
        MetaDeck(name="Azorius Control", archetype="control", share=0.20),
        MetaDeck(name="Combo Pioner", archetype="combo", share=0.10),
    ))


__all__ = ["red_aggro_pool", "blue_control_pool", "example_field"]