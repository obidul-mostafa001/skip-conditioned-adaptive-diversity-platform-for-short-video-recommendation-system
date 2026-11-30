"""
Reproducible offline artifact builder for Kwai26 (`kwai26_100k.csv`).
Replicates the exact cleaning, chronological split, Top-500 popularity pool,
and co-occurrence construction from `sadproject.ipynb` without mutating the dataset.

Usage:
    python scripts/build_kwai26_artifacts.py --csv /path/to/kwai26_100k.csv --out artifacts/kwai26_stats.json
"""

import argparse
from collections import defaultdict
import json
import pandas as pd


def build_artifacts(csv_path: str, out_path: str, top_k_candidates: int = 500) -> None:
    df = pd.read_csv(csv_path)
    data = df.dropna(subset=["user_id", "photo_id"]).drop_duplicates(subset=["user_id", "photo_id", "time_ms"])
    data = data[(data["duration_ms"] > 0) & (data["playing_time_ms"] >= 0)].copy()
    data = data.sort_values(by=["user_id", "time_ms"]).reset_index(drop=True)

    train_idx, val_idx, test_idx = [], [], []
    for _uid, grp in data.groupby("user_id", sort=False):
        idxs = grp.index.tolist()
        if len(idxs) >= 3:
            test_idx.append(idxs[-1])
            val_idx.append(idxs[-2])
            train_idx.extend(idxs[:-2])
        else:
            train_idx.extend(idxs)

    train_data = data.loc[train_idx]
    pop_series = train_data["photo_id"].value_counts()
    top_candidates = [int(x) for x in pop_series.head(top_k_candidates).index.tolist()]
    pop_map = {int(k): int(v) for k, v in pop_series.head(top_k_candidates).items()}
    video_to_tag = {
        int(k): int(v)
        for k, v in train_data.groupby("photo_id")["mmu_primary_tag_id"].first().items()
        if int(k) in pop_map
    }

    # Build restricted co-occurrence among Top-500 candidates for compact storage
    top_set = set(top_candidates)
    user_history = defaultdict(list)
    for row in train_data.itertuples():
        pid = int(row.photo_id)
        if pid in top_set:
            user_history[int(row.user_id)].append(pid)

    cooc = defaultdict(lambda: defaultdict(int))
    for _uid, items in user_history.items():
        uniq = list(set(items))
        for i in range(len(uniq)):
            for j in range(i + 1, len(uniq)):
                cooc[uniq[i]][uniq[j]] += 1
                cooc[uniq[j]][uniq[i]] += 1

    payload = {
        "cleaned_rows": int(len(data)),
        "train_rows": int(len(train_data)),
        "val_rows": int(len(val_idx)),
        "test_rows": int(len(test_idx)),
        "top_candidates": top_candidates,
        "pop_map": pop_map,
        "video_to_tag": video_to_tag,
        "cooccurrence_top500": {str(k): dict(v) for k, v in cooc.items()},
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f)
    print(f"Saved Kwai26 research artifacts to {out_path} ({len(top_candidates)} candidates)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True)
    parser.add_argument("--out", default="artifacts/kwai26_stats.json")
    args = parser.parse_args()
    build_artifacts(args.csv, args.out)
