"""Find Washington, D.C. neighborhoods that resemble a Chicago neighborhood.

Each neighborhood is described by its mix of place types: what share of its
places are cafes, parks, bookstores and so on. Two neighborhoods are similar
when those shares overlap. See docs/method.md for why shares, not raw counts.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# How much more a category counts once the user says they care about it.
ACTIVITY_WEIGHT = 3.0

# Below this many places, a neighborhood's mix is too noisy to trust.
MIN_RELIABLE_PLACES = 50


@dataclass(frozen=True)
class Match:
    neighborhood: str
    similarity: float
    place_count: int
    low_data: bool
    shared: list[dict]


def similarity_matrix(
    source: np.ndarray, target: np.ndarray, weights: np.ndarray | None = None
) -> np.ndarray:
    """Similarity from 0 (nothing in common) to 1 (same mix) for each pair of rows.

    With no weights this is the Bhattacharyya coefficient between the two mixes.
    Weights stretch the chosen categories before the rows are compared.
    """

    def unit_rows(counts: np.ndarray) -> np.ndarray:
        rows = np.sqrt(np.asarray(counts, dtype=float))
        if weights is not None:
            rows = rows * weights
        norms = np.linalg.norm(rows, axis=1, keepdims=True)
        return np.divide(rows, norms, out=np.zeros_like(rows), where=norms > 0)

    return unit_rows(source) @ unit_rows(target).T


class Recommender:
    def __init__(self, source: pd.DataFrame, target: pd.DataFrame, activities: list[str]):
        shared = [c for c in source.columns if c in target.columns]
        self.source = source[shared]
        self.target = target[shared]
        self.activities = sorted(a for a in activities if a in shared)

    @classmethod
    def from_files(cls, data_dir: Path = DATA_DIR) -> "Recommender":
        def counts(city: str) -> pd.DataFrame:
            return pd.read_csv(data_dir / f"{city}_counts.csv", index_col="Neighborhood")

        activities = json.loads((data_dir / "lifestyle_categories.json").read_text())
        return cls(counts("chicago"), counts("washingtondc"), activities)

    def _weights(self, activities: list[str]) -> np.ndarray:
        return np.where(self.source.columns.isin(activities), ACTIVITY_WEIGHT, 1.0)

    def score_all(self, neighborhood: str, activities: list[str] | None = None) -> pd.Series:
        """Similarity of every target neighborhood to one source neighborhood."""
        activities = activities or []
        if neighborhood not in self.source.index:
            raise ValueError(f"Unknown neighborhood: {neighborhood}")
        unknown = sorted(set(activities) - set(self.activities))
        if unknown:
            raise ValueError(f"Unknown activities: {', '.join(unknown)}")

        scores = similarity_matrix(
            self.source.loc[[neighborhood]].to_numpy(),
            self.target.to_numpy(),
            self._weights(activities),
        )[0]
        return pd.Series(scores, index=self.target.index).sort_values(
            ascending=False, kind="stable"
        )

    def recommend(
        self, neighborhood: str, activities: list[str] | None = None, k: int = 3
    ) -> list[Match]:
        activities = activities or []
        scores = self.score_all(neighborhood, activities)
        matches = []
        for name, score in scores.head(k).items():
            total = int(self.target.loc[name].sum())
            matches.append(
                Match(
                    neighborhood=name,
                    similarity=round(float(score), 4),
                    place_count=total,
                    low_data=total < MIN_RELIABLE_PLACES,
                    shared=self._explain(neighborhood, name, activities),
                )
            )
        return matches

    def _explain(self, source: str, target: str, activities: list[str], n: int = 5) -> list[dict]:
        """The user's chosen categories, or the ones that contribute most to the match."""
        a = self.source.loc[source] / self.source.loc[source].sum()
        b = self.target.loc[target] / self.target.loc[target].sum()
        if activities:
            chosen = activities
        else:
            overlap = np.sqrt(a[self.activities] * b[self.activities])
            chosen = overlap.sort_values(ascending=False).head(n).index
        return [
            {
                "category": c,
                "source_share": round(float(a[c]), 4),
                "target_share": round(float(b[c]), 4),
                "target_count": int(self.target.loc[target, c]),
            }
            for c in chosen
        ]
