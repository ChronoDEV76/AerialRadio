import itertools
import random
import unittest

from cinematic import Scene, rotation


class RotationTests(unittest.TestCase):
    def setUp(self):
        self.apple = [Scene(f"a{i}", label, (str(i),))
                      for i, label in enumerate(["Coast", "Coast", "City"])]
        self.curated = [Scene("b0", "Desert", ()), Scene("b1", "Space", ())]

    def test_local_scenes_return_before_apple_round_ends(self):
        apple = [Scene(f"a{i}", f"Apple {i}", ()) for i in range(114)]
        preview = list(itertools.islice(
            rotation(apple, self.curated, set(), random.Random(1)), 18))
        self.assertEqual([scene.key[0] for scene in preview], list("aab" * 6))
        apple_seen = [scene.key for scene in preview if scene.key.startswith("a")]
        local_seen = preview[2::3]
        self.assertEqual(len(set(apple_seen)), len(apple_seen))
        for start in range(0, len(local_seen), 2):
            self.assertEqual(set(local_seen[start:start + 2]), set(self.curated))
        self.assertTrue(all(a != b for a, b in zip(local_seen, local_seen[1:])))

    def test_failed_scene_is_skipped_for_rest_of_session(self):
        blocked = set()
        queue = rotation(self.apple, self.curated, blocked, random.Random(1))
        failed = next(queue)
        blocked.add(failed.key)
        self.assertNotIn(failed, itertools.islice(queue, 30))
        blocked.update(scene.key for scene in self.apple + self.curated)
        self.assertIsNone(next(queue, None))

    def test_empty_rotation_and_apple_only(self):
        self.assertEqual(list(rotation([], [], set())), [])
        queue = rotation(self.apple, [], set(), random.Random(0))
        self.assertEqual(set(itertools.islice(queue, 3)), set(self.apple))
