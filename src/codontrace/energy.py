"""Audit-ready ATP accounting with an immutable ledger."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from typing import Literal

LedgerKind = Literal["debit", "credit"]


@dataclass(frozen=True, slots=True)
class ATPLedgerEntry:
    """Immutable record for one ATP balance change."""

    entry_id: int
    tick: int
    agent_id: str
    codon: str
    action: str
    kind: LedgerKind
    amount: float
    balance_before: float
    balance_after: float
    reason: str

    def to_dict(self) -> dict[str, int | float | str]:
        """Return a JSON-friendly dictionary."""

        return asdict(self)


@dataclass(slots=True)
class ATPAccount:
    """ATP account whose balance changes are captured in an append-only ledger.

    codontrace uses the documented **attempt-cost model**: if an action has enough
    ATP to be attempted, its cost is debited before world effects are checked.
    A later wall/resource block does not refund that attempt cost. If ATP is
    insufficient, no debit entry is created and the action is blocked.
    """

    initial_atp: float
    current_atp: float = field(default=0.0, init=False)
    _ledger: list[ATPLedgerEntry] = field(default_factory=list, init=False)

    def __post_init__(self) -> None:
        if self.initial_atp < 0:
            msg = "Initial ATP cannot be negative."
            raise ValueError(msg)
        self.current_atp = float(self.initial_atp)

    @property
    def ledger(self) -> Sequence[ATPLedgerEntry]:
        """Return an immutable view of the ATP ledger."""

        return tuple(self._ledger)

    def can_pay(self, cost: float) -> bool:
        """Return whether this account can pay ``cost``."""

        self._validate_non_negative(cost, "cost")
        return self.current_atp >= cost

    def debit(
        self,
        cost: float,
        *,
        tick: int,
        agent_id: str,
        codon: str,
        action: str,
        reason: str,
    ) -> int | None:
        """Debit ATP and return the ledger entry id, or ``None`` if funds are insufficient."""

        self._validate_non_negative(cost, "cost")
        if not self.can_pay(cost):
            return None
        before = self.current_atp
        after = round(before - cost, 10)
        self.current_atp = after
        return self._append(
            kind="debit",
            amount=cost,
            tick=tick,
            agent_id=agent_id,
            codon=codon,
            action=action,
            balance_before=before,
            balance_after=after,
            reason=reason,
        )

    def credit(
        self,
        amount: float,
        *,
        tick: int,
        agent_id: str,
        codon: str,
        action: str,
        reason: str,
    ) -> int:
        """Credit ATP and return the ledger entry id."""

        self._validate_non_negative(amount, "amount")
        before = self.current_atp
        after = round(before + amount, 10)
        self.current_atp = after
        return self._append(
            kind="credit",
            amount=amount,
            tick=tick,
            agent_id=agent_id,
            codon=codon,
            action=action,
            balance_before=before,
            balance_after=after,
            reason=reason,
        )

    def ledger_digest(self) -> str:
        """Return a stable digest of the full ATP ledger content."""

        payload = [entry.to_dict() for entry in self._ledger]
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(encoded.encode("utf-8")).hexdigest()

    def snapshot(self) -> dict[str, float | int | str]:
        """Return a small serializable snapshot including ledger content digest."""

        return {
            "initial_atp": self.initial_atp,
            "current_atp": self.current_atp,
            "ledger_entries": len(self._ledger),
            "ledger_digest": self.ledger_digest(),
        }

    @classmethod
    def from_current(cls, current_atp: float) -> ATPAccount:
        """Create an account whose starting and current balance equal ``current_atp``."""

        return cls(current_atp)

    def is_depleted(self) -> bool:
        """Return whether ATP is depleted."""

        return self.current_atp <= 0

    def _append(
        self,
        *,
        kind: LedgerKind,
        amount: float,
        tick: int,
        agent_id: str,
        codon: str,
        action: str,
        balance_before: float,
        balance_after: float,
        reason: str,
    ) -> int:
        if balance_after < 0:
            msg = "ATP balance cannot become negative."
            raise ValueError(msg)
        entry = ATPLedgerEntry(
            entry_id=len(self._ledger),
            tick=tick,
            agent_id=agent_id,
            codon=codon,
            action=action,
            kind=kind,
            amount=amount,
            balance_before=balance_before,
            balance_after=balance_after,
            reason=reason,
        )
        self._ledger.append(entry)
        return entry.entry_id

    @staticmethod
    def _validate_non_negative(value: float, name: str) -> None:
        if value < 0:
            msg = f"{name} cannot be negative."
            raise ValueError(msg)


ATPBudget = ATPAccount
