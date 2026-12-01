"""Sanity check rekomendasi pada 6 kueri buatan penyusun, bukan evaluasi lapangan.
Jalankan dari root: python tools/evaluate_ml.py
"""
from __future__ import annotations

import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core.data import load_locations
from core.recommender import ContentRecommender


def main():
    data = load_locations(ROOT / "data/lokasi.csv").data
    cases = json.loads((ROOT / "data/evaluation_queries.json").read_text(encoding="utf-8"))
    model = ContentRecommender.fit(data)
    results = []
    for case in cases:
        ranked = model.recommend(case["query"], tuple(case["origin"]), top_k=3, text_weight=0.75)
        ids = ranked["id"].tolist()
        relevant = set(case["relevant_ids"])
        ranks = [i + 1 for i, row_id in enumerate(ids) if row_id in relevant]
        results.append({
            **case, "predicted_top3": ids, "hit_at_3": int(bool(ranks)),
            "reciprocal_rank_at_3": 1 / min(ranks) if ranks else 0.0,
        })
    report = {
        "run_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
        "n_queries": len(cases), "text_weight": 0.75, "top_k": 3,
        "hit_at_3": sum(r["hit_at_3"] for r in results) / len(results),
        "mrr_at_3": sum(r["reciprocal_rank_at_3"] for r in results) / len(results),
        "caveat": "Kueri dan label buatan penyusun berdasarkan data sintetis yang sama. Ini sanity check tanpa holdout, bukan akurasi umum atau validasi pengguna.",
        "cases": results,
    }
    target = ROOT / "docs/evidence/ml_evaluation.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Kueri: {len(cases)} | Hit@3: {report['hit_at_3']:.3f} | MRR@3: {report['mrr_at_3']:.3f}")
    print(report["caveat"])
    print(f"Rincian: {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
