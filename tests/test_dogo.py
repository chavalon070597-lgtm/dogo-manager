import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dogo_manager import DogoManager, LocalMemory, MekoMemory


class TestSharedMemory(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "memory.json")
        self.dogo = DogoManager(LocalMemory(self.path))

    def test_promo_uses_other_agents_memories(self):
        self.dogo.release.learn("«La Que Pega» salió el viernes en Spotify.")
        self.dogo.fans.learn("A los fans les gustó el coro de «La Que Pega».")
        draft = self.dogo.promo.draft_post("El Ficticio", "La Que Pega")
        self.assertIn("coro", draft.text.lower())
        self.assertTrue(draft.decision.needs_approval)
        self.assertGreaterEqual(len(draft.decision.because), 2)

    def test_no_repeat_answers(self):
        self.dogo.fans.learn("Fan María ya preguntó por la fecha; ya se le contestó.")
        self.assertTrue(self.dogo.fans.already_answered("María", "fecha"))
        self.assertFalse(self.dogo.fans.already_answered("Pedro", "fecha"))

    def test_memory_persists(self):
        self.dogo.release.learn("Canvas pendiente en Spotify.")
        reopened = LocalMemory(self.path)
        self.assertTrue(reopened.search("Canvas Spotify"))

    def test_meko_requires_key(self):
        old = os.environ.pop("MEKO_API_KEY", None)
        try:
            with self.assertRaises(RuntimeError):
                MekoMemory()
        finally:
            if old:
                os.environ["MEKO_API_KEY"] = old


if __name__ == "__main__":
    unittest.main()
