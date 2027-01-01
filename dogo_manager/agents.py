"""DOGO MANAGER agents.

Three agents, ONE shared memory. What one agent learns, the others can use
without the artist repeating himself. Golden rule (learned from the boss):
nothing is published without his approval, and every decision leaves a trace.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Decision:
    agent: str
    action: str
    because: list[str]          # memories that justify the decision (trace)
    needs_approval: bool = True


@dataclass
class PromoDraft:
    text: str
    decision: Decision


class ReleaseAgent:
    """Remembers release dates, pitches, Canvas and per-platform to-dos."""

    name = "release-agent"

    def __init__(self, memory):
        self.memory = memory

    def learn(self, fact: str, tags: list[str] | None = None):
        return self.memory.add(fact, author=self.name, tags=["release"] + (tags or []))

    def pending(self, song: str) -> list[str]:
        hits = self.memory.search(f"{song} pendiente pitch canvas plataforma")
        return [h.text for h in hits]


class FanAgent:
    """Remembers what each fan/customer liked and what was already answered."""

    name = "fan-agent"

    def __init__(self, memory):
        self.memory = memory

    def learn(self, fact: str, tags: list[str] | None = None):
        return self.memory.add(fact, author=self.name, tags=["fan"] + (tags or []))

    def already_answered(self, fan: str, topic: str) -> bool:
        hits = self.memory.search(f"{fan} {topic}")
        return any(fan.lower() in h.text.lower() and topic.lower() in h.text.lower()
                   for h in hits)


class PromoAgent:
    """Builds the promo post from what the other two agents learned.

    It never publishes: it returns a draft plus the decision trace, and the
    boss approves (or not) before anything goes out.
    """

    name = "promo-agent"

    def __init__(self, memory):
        self.memory = memory

    def draft_post(self, artist: str, song: str) -> PromoDraft:
        release_hits = self.memory.search(f"{song} lanzamiento fecha plataforma")
        fan_hits = self.memory.search(f"{song} fans les gustó coro")
        because = list(dict.fromkeys(h.text for h in release_hits + fan_hits))

        hook = ""
        for hit in fan_hits:
            if "coro" in hit.text.lower():
                hook = " El coro es el que está pegando, escúchalo completo."
                break
        text = (f"🎶 {artist} — «{song}» ya está en plataformas.{hook} "
                f"Gracias por el apoyo, vamos por más 👽🦾")
        decision = Decision(
            agent=self.name,
            action=f"Draft promo post for «{song}» (NOT published)",
            because=because,
            needs_approval=True,
        )
        # The trace itself becomes shared memory: future agents can explain
        # why this draft exists and that it is still awaiting approval.
        self.memory.add(
            f"Promo draft for «{song}» created, awaiting boss approval. "
            f"Based on {len(because)} shared memories.",
            author=self.name, tags=["decision-trace", "promo"],
        )
        return PromoDraft(text=text, decision=decision)


@dataclass
class DogoManager:
    memory: object
    release: ReleaseAgent = field(init=False)
    fans: FanAgent = field(init=False)
    promo: PromoAgent = field(init=False)

    def __post_init__(self):
        self.release = ReleaseAgent(self.memory)
        self.fans = FanAgent(self.memory)
        self.promo = PromoAgent(self.memory)
