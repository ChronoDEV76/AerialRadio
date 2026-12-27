import unittest
from render_review import selection, frames, chosen


class Screening(unittest.TestCase):
    def test_only_screened(self):
        self.assertEqual(set(selection()), {"1", "2", "17", "19"})

    def test_windows(self):
        for key, row in selection().items():
            fps = int(row["fps"].split("/")[0])
            span, step = frames(key, fps)
            self.assertLessEqual(span.stop, float(row["duration_s"]) * fps)
            selected = [i for i in span if chosen(i-span.start, step)]
            self.assertTrue(selected)
            self.assertEqual(selected[1::2][0] - selected[0], 1 if key == "1" else 3)
            self.assertEqual(selected[2] - selected[0], step)
            if key == "1":
                self.assertLess(selected[-1]/fps, 86.52)
            if key == "19":
                self.assertGreaterEqual(selected[0]/fps, 30)
