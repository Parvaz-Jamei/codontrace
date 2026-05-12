"""Codon table and extensible action vocabulary."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from types import MappingProxyType
from typing import Final, TypeAlias

ActionName: TypeAlias = str


class Action(str, Enum):
    """Backward-compatible minimal Core Kernel action vocabulary."""

    WAIT = "WAIT"
    SENSE_RESOURCE = "SENSE_RESOURCE"
    SENSE_DANGER = "SENSE_DANGER"
    MOVE_NORTH = "MOVE_NORTH"
    MOVE_SOUTH = "MOVE_SOUTH"
    MOVE_EAST = "MOVE_EAST"
    MOVE_WEST = "MOVE_WEST"
    COLLECT_RESOURCE = "COLLECT_RESOURCE"


@dataclass(frozen=True, slots=True)
class Codon:
    """A three-bit codon mapped to an executable action name."""

    bits: str
    action: Action | str
    cost: float
    description: str = ""

    def __post_init__(self) -> None:
        if len(self.bits) != 3 or any(bit not in {"0", "1"} for bit in self.bits):
            msg = f"Invalid codon bits {self.bits!r}. Expected exactly three binary digits."
            raise ValueError(msg)
        if self.cost < 0:
            msg = "Action cost cannot be negative."
            raise ValueError(msg)
        if not self.action_name:
            msg = "Action name cannot be empty."
            raise ValueError(msg)

    @property
    def action_name(self) -> str:
        """Return the string action name for Enum and custom string actions."""

        return self.action.value if isinstance(self.action, Action) else self.action


class CodonTable:
    """Immutable decoder from three-bit codons to actions."""

    def __init__(self, codons: list[Codon] | tuple[Codon, ...]) -> None:
        if not codons:
            msg = "CodonTable requires at least one codon."
            raise ValueError(msg)
        mapping: dict[str, Codon] = {}
        for codon in codons:
            if codon.bits in mapping:
                msg = f"Duplicate codon {codon.bits!r}."
                raise ValueError(msg)
            mapping[codon.bits] = codon
        self._mapping = MappingProxyType(mapping)

    @classmethod
    def default_minimal(cls) -> CodonTable:
        """Return the complete minimal default codon table."""

        return cls(DEFAULT_MINIMAL_CODONS)

    def decode(self, bits: str) -> Codon:
        """Decode codon bits or fail clearly for unknown codons."""

        try:
            return self._mapping[bits]
        except KeyError as exc:
            msg = f"Unknown codon {bits!r}."
            raise KeyError(msg) from exc

    def extend(self, codon: Codon) -> CodonTable:
        """Return a new codon table with ``codon`` added.

        Fails when the codon already exists. Use ``replace()`` to customize a
        default codon while preserving immutability.
        """

        if codon.bits in self._mapping:
            msg = f"Codon {codon.bits!r} already exists. Use replace()."
            raise ValueError(msg)
        return CodonTable((*self.actions(), codon))

    def replace(self, codon: Codon) -> CodonTable:
        """Return a new codon table replacing an existing codon."""

        if codon.bits not in self._mapping:
            msg = f"Cannot replace unknown codon {codon.bits!r}. Use extend()."
            raise ValueError(msg)
        return CodonTable(
            tuple(codon if item.bits == codon.bits else item for item in self.actions())
        )

    def validate(self, bits: str) -> bool:
        """Return whether ``bits`` exists in this table."""

        return bits in self._mapping

    def actions(self) -> tuple[Codon, ...]:
        """Return codons in deterministic bit-string order."""

        return tuple(self._mapping[key] for key in sorted(self._mapping))


DEFAULT_MINIMAL_CODONS: Final[tuple[Codon, ...]] = (
    Codon("000", Action.WAIT, 0.1, "Wait for one tick."),
    Codon("001", Action.SENSE_RESOURCE, 0.4, "Sense nearby resources."),
    Codon("010", Action.SENSE_DANGER, 0.4, "Sense nearby walls."),
    Codon("011", Action.MOVE_NORTH, 1.0, "Move one cell north."),
    Codon("100", Action.MOVE_SOUTH, 1.0, "Move one cell south."),
    Codon("101", Action.MOVE_EAST, 1.0, "Move one cell east."),
    Codon("110", Action.MOVE_WEST, 1.0, "Move one cell west."),
    Codon("111", Action.COLLECT_RESOURCE, 0.8, "Collect a resource on the current cell."),
)
