"""Compare the course version's matching method with the current one.

Run with: python -m backend.evaluate
"""

import numpy as np

from backend.recommender import Recommender, similarity_matrix


def raw_count_similarity(source: np.ndarray, target: np.ndarray) -> np.ndarray:
    """The course version: min-max scale raw counts, then Euclidean distance."""
    both = np.vstack([source, target]).astype(float)
    low, span = both.min(axis=0), np.ptp(both, axis=0)
    span[span == 0] = 1
    a, b = (source - low) / span, (target - low) / span
    return -np.linalg.norm(a[:, None, :] - b[None, :, :], axis=2)


def top_pick_share(similarity: np.ndarray, k: int = 3) -> float:
    """Share of source neighborhoods whose top k includes the most-recommended one."""
    top = np.argsort(-similarity, axis=1, kind="stable")[:, :k]
    return np.bincount(top.ravel()).max() / len(similarity)


def split_half_accuracy(method, counts: np.ndarray, trials: int = 200, seed: int = 0) -> float:
    """Split each neighborhood's places in two at random. How often is the best
    match for one half the other half of the same neighborhood?"""
    rng = np.random.default_rng(seed)
    hits = []
    for _ in range(trials):
        half = rng.binomial(counts, 0.5)
        best = method(half, counts - half).argmax(axis=1)
        hits.append((best == np.arange(len(counts))).mean())
    return float(np.mean(hits))


def main() -> None:
    model = Recommender.from_files()
    chicago, dc = model.source.to_numpy(), model.target.to_numpy()
    print(f"{'':28}{'raw counts':>12}{'place mix':>12}{'chance':>9}")
    rows = [
        ("Most-recommended D.C. area", lambda m: top_pick_share(m(chicago, dc)), None),
        ("Split-half, Chicago", lambda m: split_half_accuracy(m, chicago), 1 / len(chicago)),
        ("Split-half, D.C.", lambda m: split_half_accuracy(m, dc), 1 / len(dc)),
    ]
    for label, measure, chance in rows:
        old, new = measure(raw_count_similarity), measure(similarity_matrix)
        print(f"{label:28}{old:>12.0%}{new:>12.0%}{'' if chance is None else f'{chance:.0%}':>9}")


if __name__ == "__main__":
    main()
