"""Identical ordered inputs for the printed controls and the worker."""

from itertools import combinations, permutations


def cases(keys):
    for k in keys:
        for level in range(1, 21):
            yield "singles", [(k, level)]
    for a, b in permutations(keys, 2):
        for n in range(2, 21):
            for i in range(1, n):
                yield "pairs", [(a, i), (b, n - i)]
    # Every remaining owner set at the minimum and at the overall cap.
    # Rotate the source receiving the additional levels.
    for n in range(3, len(keys) + 1):
        for group in combinations(keys, n):
            for high in (None, *group):
                yield "mixed", [(k, 21 - n if high == k else 1) for k in group]
