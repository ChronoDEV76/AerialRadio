# SPDX-License-Identifier: GPL-2.0-only
"""Load only bundled movie basenames. Shuffle without a repeat at the boundary."""
import json
import random
import re
from pathlib import Path


def catalog():
    rows = json.loads(Path(__file__).with_name("catalog.json").read_text(encoding="utf-8"))
    seen = set()
    for filename, label in rows:
        if not re.fullmatch(r"[A-Za-z0-9._-]+\.mov", filename) or filename in seen:
            raise ValueError("Invalid movie name or duplicate")
        if not isinstance(label, str) or not label.isprintable():
            raise ValueError("Invalid label")
        seen.add(filename)
    if not seen:
        raise ValueError("Empty catalog")
    return rows


def order(size, last=None):
    if size < 1:
        raise ValueError("Empty catalog")
    while True:
        bag = list(range(size))
        random.shuffle(bag)
        if size > 1 and bag[0] == last:
            bag[0], bag[-1] = bag[-1], bag[0]
        for last in bag:
            yield last
