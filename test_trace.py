import unittest
from trace import read, compare


class Traces(unittest.TestCase):
    def test_probes(self):
        self.assertEqual(compare(read("probe.csv"), read("deferred.csv")),
                         "clock: expected ready, saw -517")

    def test_resume(self):
        self.assertEqual(compare(read("resume.csv"), read("slow.csv")),
                         "bridge_lock: interval grew by 41 ms")

    def test_boundaries(self):
        r = read("resume.csv")
        self.assertEqual(compare(r, r), "within tolerance")
        self.assertIn("ends before", compare(r, r[:-1]))
        self.assertIn("unexpected", compare(r, r + [r[-1]]))
        self.assertIn("expected", compare(r, r[1:]))
        self.assertEqual(compare(r, [(ms + 10, e, s) for ms, e, s in r]),
                         "within tolerance")
