"""
Item-to-Item Co-occurrence Collaborative Filtering scorer matching sadproject.ipynb (cell 4469505b).
"""

from collections import defaultdict
from typing import Dict, Iterable, Mapping, Sequence


class CooccurrenceCFModel:
    """
    Stores symmetric item-to-item co-occurrence counts and computes:
        cf_score(u, v) = sum(cooccurrence[h][v] for h in history) / len(history)
    """

    def __init__(self, cooccurrence: Mapping[int, Mapping[int, float]] | None = None):
        self._matrix: Dict[int, Dict[int, float]] = defaultdict(lambda: defaultdict(float))
        if cooccurrence:
            for item_i, neighbors in cooccurrence.items():
                for item_j, count in neighbors.items():
                    self._matrix[int(item_i)][int(item_j)] = float(count)

    @classmethod
    def fit_from_user_histories(cls, user_histories: Mapping[int, Iterable[int]]) -> "CooccurrenceCFModel":
        """Build co-occurrence matrix strictly from training histories (exact parity with notebook)."""
        matrix: Dict[int, Dict[int, float]] = defaultdict(lambda: defaultdict(float))
        for _user_id, items in user_histories.items():
            unique_items = list(set(int(x) for x in items))
            n = len(unique_items)
            for i in range(n):
                item_i = unique_items[i]
                for j in range(i + 1, n):
                    item_j = unique_items[j]
                    matrix[item_i][item_j] += 1.0
                    matrix[item_j][item_i] += 1.0
        return cls(matrix)

    def score_candidate(self, user_history_ids: Sequence[int], candidate_id: int) -> float:
        """Compute mean co-occurrence score across the user's watched history."""
        if not user_history_ids:
            return 0.0
        cid = int(candidate_id)
        total = 0.0
        for hist_item in user_history_ids:
            neighbors = self._matrix.get(int(hist_item))
            if neighbors:
                total += neighbors.get(cid, 0.0)
        return total / float(len(user_history_ids))

    def to_dict(self) -> Dict[int, Dict[int, float]]:
        return {k: dict(v) for k, v in self._matrix.items()}
