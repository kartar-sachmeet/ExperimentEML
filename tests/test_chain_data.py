"""Independent checks on shuffled byte-chain generation and verification."""
from collections import Counter
import random
import unittest

from experiments.eml_lm_scaling.chain_data import execute, pairs, verify_pair


class ChainDataTests(unittest.TestCase):
    def test_seeded_pairs(self):
        state = random.getstate()
        for style in ("train", "test"):
            for hops in (1, 2, 3):
                with self.subTest(style=style, hops=hops):
                    rows = list(pairs(71, 128, hops, style))
                    self.assertEqual(len(rows), 128)
                    self.assertEqual(rows[:8], list(pairs(71, 8, hops, style)))
                    self.assertNotEqual(rows[:8], list(pairs(72, 8, hops, style)))
                    positions, cuts = set(), set()
                    for p, a, q, b in rows:
                        self.assertTrue(verify_pair((p, a, q, b), hops, style))
                        self.assertEqual(Counter(p), Counter(q))
                        self.assertEqual(sum(i != j for i, j in zip(p, q)), 2)
                        self.assertNotEqual(a[-1], b[-1])
                        self.assertEqual(p[-2:], q[-2:])
                        cuts.add(next(i for i in range(hops) if a[i] != b[i]))
                        for prompt, answer in ((p, a), (q, b)):
                            self.assertIsInstance(prompt, bytes)
                            self.assertIsInstance(answer, bytes)
                            self.assertLessEqual(len(prompt), 128)
                            self.assertTrue(prompt.endswith(b"?"))
                            self.assertEqual(len(answer), hops)
                            self.assertTrue(answer[-1:].isdigit())
                            self.assertEqual(execute(prompt, hops, style), answer)
                        if style == "train":
                            sources = [c[:1] for c in p.split(b";")[:-1]]
                        else:
                            sources = [c[-1:] for c in p.split(b" | ")[:-1]]
                        positions.add(sources.index(p[-2:-1]))
                    self.assertEqual(cuts, set(range(hops)))
                    self.assertEqual(positions, set(range(3 * hops)))
        self.assertEqual(state, random.getstate())

    def test_known_traces_and_swaps(self):
        p = b"B>7;C>D;A>B;F>0;E>F;D>3;A?"
        q = b"B>7;C>B;A>D;F>0;E>F;D>3;A?"
        self.assertTrue(verify_pair((p, b"B7", q, b"D3"), 2, "train"))
        held_out = b"7<-B | D<-C | B<-A | 0<-F | F<-E | 3<-D | from A?"
        self.assertEqual(execute(held_out, 2, "test"), b"B7")
        for bad in [(p, b"D7", q, b"D3"), (p, b"B7", q, b"D7"),
                    (p, b"B7", p, b"B7"), (p, b"B7", q[:-2] + b"E?", b"F0"),
                    (p, b"B7", q.replace(b"D>3", b"D>5"), b"D5")]:
            with self.assertRaises(ValueError):
                verify_pair(bad, 2, "train")
        with self.assertRaises(ValueError):
            execute(held_out, 2, "train")

    def test_invalid_graphs(self):
        for prompt in (b"A>1;A>2;C>3;A?", b"A>1;B>1;C>3;A?",
                       b"A>1;B>C;C>B;A?", b"A>1;B>2;C>3;X?",
                       b"A>1;B>2;C>3;A?\n", b"A>1;B>2;C>3;\xff?", b"x" * 129):
            with self.assertRaises(ValueError):
                execute(prompt, 1, "train")

    def test_arguments(self):
        self.assertEqual(list(pairs(42, 0, 3, "test")), [])
        for args in [(0, -1, 1, "train"), (0, 1, 0, "train"),
                     (0, 1, 4, "train"), (0, 1, 2, "eval")]:
            with self.assertRaises(ValueError):
                list(pairs(*args))


if __name__ == "__main__":
    unittest.main()
