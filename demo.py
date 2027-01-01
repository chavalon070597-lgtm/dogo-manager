#!/usr/bin/env python3
"""DOGO MANAGER demo — fictional artist, invented data only.

Run:
    python3 demo.py                 # local shared memory (no key needed)
    MEKO_API_KEY=... python3 demo.py --meko   # real Meko shared memory

Story: the release agent and the fan agent learn things separately; the
promo agent then writes a post using BOTH lessons, without the artist
repeating anything, and stops for the boss's approval.
"""
import argparse
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dogo_manager import DogoManager, LocalMemory, MekoMemory


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def main() -> int:
    parser = argparse.ArgumentParser(description="DOGO MANAGER demo")
    parser.add_argument("--meko", action="store_true",
                        help="use Meko shared memory (needs MEKO_API_KEY)")
    args = parser.parse_args()

    if args.meko:
        memory = MekoMemory()  # raises with a clear message if no key
        print("🧠 Shared memory: Meko (YugabyteDB) via MCP")
    else:
        path = os.path.join(tempfile.mkdtemp(prefix="dogo-"), "memory.json")
        memory = LocalMemory(path)
        print(f"🧠 Shared memory: local JSON ({path}) — set MEKO_API_KEY for Meko")

    dogo = DogoManager(memory)
    artist, song = "El Ficticio", "La Que Pega"

    print("\n1) Release agent learns the launch facts…")
    dogo.release.learn(f"«{song}» salió el viernes en Spotify, Apple Music y YouTube.")
    dogo.release.learn(f"«{song}»: pitch editorial enviado; Canvas pendiente en Spotify.")

    print("2) Fan agent learns what people actually liked…")
    dogo.fans.learn(f"A los fans de «{song}» les gustó el coro; lo piden en vivo.")
    dogo.fans.learn("Fan María ya preguntó por la fecha en vivo; ya se le contestó.")

    print("3) Fan agent avoids repeating an answer (shared memory check):")
    print("   ¿Ya se le contestó a María?", dogo.fans.already_answered("María", "fecha"))

    # Background noise: months of unrelated memories the promo agent
    # should NOT have to load. Retrieval picks only what matters.
    for i in range(40):
        dogo.fans.learn(f"Nota vieja {i}: apunte de otro mes, tema distinto, "
                        f"sin relación con el proyecto actual.")

    print("\n4) Promo agent drafts using BOTH agents' memories…")
    draft = dogo.promo.draft_post(artist, song)
    print("   DRAFT:", draft.text)
    print("   Decision trace (why):")
    for reason in draft.decision.because:
        print("    -", reason)
    print("   Needs boss approval before publishing:", draft.decision.needs_approval)

    print("\n5) Token efficiency: retrieved context vs. dumping everything")
    if isinstance(memory, LocalMemory):
        everything = " ".join(m.text for m in memory.all())
        retrieved = " ".join(draft.decision.because)
        print(f"   Full memory dump  ≈ {estimate_tokens(everything)} tokens")
        print(f"   Retrieved context ≈ {estimate_tokens(retrieved)} tokens")
    else:
        print("   (measure against your datapack once the key is connected)")

    print("\n✅ Demo complete. Nothing was published — the boss approves first.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
