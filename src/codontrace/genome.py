"""Semantic genome representation for executable three-bit codons."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import ClassVar

from codontrace.rng import RNGManager


@dataclass(frozen=True, slots=True, init=False)
class SemanticGenome:
    """Validated immutable genome made of three-bit codons.

    The public constructor accepts ``codons`` rather than exposing the private
    storage name. Prefer ``from_codons()`` and ``from_compact()`` for clarity.
    """

    _codons: tuple[str, ...] = field(repr=False)

    CODON_LENGTH: ClassVar[int] = 3
    VALID_SYMBOLS: ClassVar[frozenset[str]] = frozenset({"0", "1"})

    def __init__(self, codons: list[str] | tuple[str, ...]) -> None:
        object.__setattr__(self, "_codons", tuple(codons))
        self.__post_init__()

    def __post_init__(self) -> None:
        if not self._codons:
            msg = "Genome must contain at least one codon."
            raise ValueError(msg)
        for codon in self._codons:
            self._validate_codon(codon)

    @classmethod
    def from_codons(cls, codons: list[str] | tuple[str, ...]) -> SemanticGenome:
        """Build a genome from explicit codon strings."""

        return cls(tuple(codons))

    @classmethod
    def from_compact(cls, bits: str) -> SemanticGenome:
        """Build a genome from a compact bit string."""

        if not bits:
            msg = "Compact genome string must not be empty."
            raise ValueError(msg)
        if len(bits) % cls.CODON_LENGTH != 0:
            msg = "Compact genome length must be a multiple of 3."
            raise ValueError(msg)
        return cls(
            tuple(
                bits[index : index + cls.CODON_LENGTH]
                for index in range(0, len(bits), cls.CODON_LENGTH)
            )
        )

    @classmethod
    def random(
        cls,
        length: int,
        seed: int | None = None,
        rng: RNGManager | None = None,
    ) -> SemanticGenome:
        """Create a deterministic genome with ``length`` codons."""

        if length <= 0:
            msg = "Genome length must be positive."
            raise ValueError(msg)
        stream = rng if rng is not None else RNGManager(seed=seed).fork("genome")
        codons = tuple(
            "".join(stream.choice(("0", "1")) for _ in range(cls.CODON_LENGTH))
            for _ in range(length)
        )
        return cls(codons)

    def to_codons(self) -> tuple[str, ...]:
        """Return codons as an immutable tuple."""

        return self._codons

    def to_compact(self) -> str:
        """Return all codons as a compact bit string."""

        return "".join(self._codons)

    def pretty(self) -> str:
        """Return a human-readable codon sequence."""

        return " | ".join(self._codons)

    def digest(self) -> str:
        """Return a stable digest of this genome."""

        return hashlib.sha256(self.to_compact().encode("utf-8")).hexdigest()

    def __len__(self) -> int:
        return len(self._codons)

    @classmethod
    def _validate_codon(cls, codon: str) -> None:
        if len(codon) != cls.CODON_LENGTH:
            msg = f"Invalid codon {codon!r}: codons must contain exactly 3 bits."
            raise ValueError(msg)
        if any(symbol not in cls.VALID_SYMBOLS for symbol in codon):
            msg = f"Invalid codon {codon!r}: only '0' and '1' are allowed."
            raise ValueError(msg)


Genome = SemanticGenome
