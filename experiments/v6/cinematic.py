# SPDX-License-Identifier: GPL-2.0-only
"""Scene selection for the private Kodi trial."""
from dataclasses import dataclass
import random


@dataclass(frozen=True)
class Scene:
    key: str
    label: str
    args: tuple[str, ...]


APPLE_SCENES_PER_LOCAL = 2


def rotation(apple, curated, blocked, rng=random):
    """Mix independently shuffled source rounds throughout the session."""
    pools = (tuple(apple), tuple(curated))
    bags = ([], [])
    recent = []
    apple_count = 0

    def take(source):
        bag = bags[source]
        bag[:] = [scene for scene in bag if scene.key not in blocked]
        if not bag:
            bag.extend(scene for scene in pools[source] if scene.key not in blocked)
            rng.shuffle(bag)
        if not bag:
            return None
        pick = next((scene for scene in bag if scene.label not in recent), bag[0])
        bag.remove(pick)
        return pick

    while True:
        preferred = int(apple_count >= APPLE_SCENES_PER_LOCAL)
        scene = take(preferred)
        if scene is None:
            preferred = 1 - preferred
            scene = take(preferred)
        if scene is None:
            return
        apple_count = min(APPLE_SCENES_PER_LOCAL, apple_count + 1) if preferred == 0 else 0
        recent = (recent + [scene.label])[-4:]
        yield scene
