from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CATEGORY_METRICS_PATH = PROJECT_ROOT / "data" / "processed" / "category_metrics.csv"


def load_category_metrics(path: Path = CATEGORY_METRICS_PATH) -> pd.DataFrame:
    """读取品类指标表。"""
    if not path.exists():
        raise FileNotFoundError(f"找不到品类指标文件：{path}")
    metrics = pd.read_csv(path)
    required = {"category_name", "orders", "revenue"}
    missing = sorted(required.difference(metrics.columns))
    if missing:
        raise ValueError(f"品类指标缺少字段：{', '.join(missing)}")
    return metrics


def top_categories(metrics: pd.DataFrame, limit: int = 20) -> pd.DataFrame:
    """返回按收入排序的主要品类。"""
    return metrics.sort_values("revenue", ascending=False).head(limit)
