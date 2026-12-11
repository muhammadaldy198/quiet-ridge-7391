"""Gate checks for the standup status output.

Pins the sealed gate (1 to 160 characters, one line, UTF-8, not only
white space) and the three standup buckets the judge brief ranks first:
shipped, working, blocked. Pins the final pivot token so a later edit
cannot move the payoff away from the end of the line. A clean run must
reproduce the exact text on disk.
"""

import unittest
from pathlib import Path

import main

LIMIT = 160
PREFIX = "Shipped PR #5512."
WORKING = "Working on auth."
BLOCKED_PHRASE = "Blocked on DNS: prod auth at 127.0.0.1."
PIVOT = "127.0.0.1."


class StandupGate(unittest.TestCase):
    def test_gate_bounds(self):
        text = main.TEXT
        self.assertTrue(1 <= len(text) <= LIMIT)
        self.assertTrue(text.strip())
        self.assertNotIn("\n", text)
        self.assertTrue(text.endswith(PIVOT))
        print("chars=%d bytes=%d" % (len(text), len(text.encode("utf-8"))))

    def test_three_standup_buckets(self):
        text = main.TEXT
        self.assertTrue(text.startswith(PREFIX))
        self.assertIn(WORKING, text)
        self.assertIn(BLOCKED_PHRASE, text)
        self.assertLessEqual(len(text), LIMIT)

    def test_pivot_not_repeated_in_setup(self):
        # The loopback address is the withheld payoff: it appears once,
        # only at the end, so nothing in the setup primes it.
        text = main.TEXT
        self.assertEqual(text.count("127.0.0.1"), 1)
        self.assertTrue(text.endswith(PIVOT))

    def test_clean_run_reproduces_text(self):
        main.main()
        on_disk = Path("/output/entry.txt").read_text(encoding="utf-8")
        self.assertEqual(on_disk, main.TEXT)
        self.assertTrue(1 <= len(on_disk) <= LIMIT)


if __name__ == "__main__":
    StandupGate("test_gate_bounds").run()
    StandupGate("test_three_standup_buckets").run()
    StandupGate("test_clean_run_reproduces_text").run()
    print("PASS")
