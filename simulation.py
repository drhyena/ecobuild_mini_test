"""Small shared data contracts for future staged simulation work.

This module defines records only. It does not execute actions, choose goals,
or implement a training method.
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Goal:
    """A named destination or objective, with optional lightweight metadata."""

    kind: str
    target: tuple[int, int] | None = None
    data: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Observation:
    """State supplied to a future decision system."""

    position: tuple[int, int]
    hunger: float
    goal: Goal | None = None
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Transition:
    """One recorded step, independent of how an action was selected."""

    observation: Observation
    action: Any
    reward: float
    next_observation: Observation | None
    done: bool = False
    info: dict[str, Any] = field(default_factory=dict)


@dataclass
class Episode:
    """Ordered transitions and metadata for one future simulation run."""

    stage: str
    seed: int | None = None
    transitions: list[Transition] = field(default_factory=list)
    info: dict[str, Any] = field(default_factory=dict)

    def record(self, transition: Transition) -> None:
        self.transitions.append(transition)
