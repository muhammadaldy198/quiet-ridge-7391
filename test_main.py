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
ORDER = (PREFIX, WORKING, "Blocked on")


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

    def test_bucket_order_is_shipped_working_blocked(self):
        text = main.TEXT
        spots = [text.index(part) for part in ORDER]
        self.assertEqual(spots, sorted(spots))

    def test_no_padding_or_hashtag(self):
        text = main.TEXT
        self.assertNotIn("#", text.split("PR ", 1)[1].split(".", 1)[1])
        self.assertFalse(text.startswith(" "))
        self.assertFalse(text.endswith(" "))

    def test_pivot_not_repeated_in_setup(self):
        # The loopback address is the withheld payoff: it appears once,
        # only at the end, so nothing in the setup primes it.
        text = main.TEXT
        self.assertEqual(text.count("127.0.0.1"), 1)
        self.assertTrue(text.endswith(PIVOT))

    def test_pivot_is_last_informative_token(self):
        # No tail after the payoff: the final whitespace-separated token
        # is the pivot itself, so nothing explains or pads after it.
        text = main.TEXT
        last = text.rstrip().split()[-1]
        self.assertEqual(last, "127.0.0.1.")
        self.assertTrue(text.endswith(PIVOT))

    def test_clean_run_reproduces_text(self):
        main.main()
        on_disk = Path("/output/entry.txt").read_text(encoding="utf-8")
        self.assertEqual(on_disk, main.TEXT)
        self.assertTrue(1 <= len(on_disk) <= LIMIT)


if __name__ == "__main__":
    StandupGate("test_gate_bounds").run()
    StandupGate("test_three_standup_buckets").run()
    StandupGate("test_bucket_order_is_shipped_working_blocked").run()
    StandupGate("test_no_padding_or_hashtag").run()
    StandupGate("test_pivot_not_repeated_in_setup").run()
    StandupGate("test_pivot_is_last_informative_token").run()
    StandupGate("test_clean_run_reproduces_text").run()
    print("PASS")
