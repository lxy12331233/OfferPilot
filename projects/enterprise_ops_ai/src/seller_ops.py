from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SELLER_METRICS_PATH = PROJECT_ROOT / "data" / "processed" / "seller_metrics.csv"


def load_seller_metrics(path: Path = SELLER_METRICS_PATH) -> pd.DataFrame:
    """读取卖家指标表并检查关键字段。"""
    if not path.exists():
        raise FileNotFoundError(f"找不到卖家指标文件：{path}")
    metrics = pd.read_csv(path)
    required = {"seller_id", "orders", "item_revenue", "late_rate"}
    missing = sorted(required.difference(metrics.columns))
    if missing:
        raise ValueError(f"卖家指标缺少字段：{', '.join(missing)}")
    return metrics


def seller_performance(metrics: pd.DataFrame, minimum_orders: int = 20) -> pd.DataFrame:
    """返回订单量达到门槛且按收入排序的卖家绩效。"""
    eligible = metrics.loc[metrics["orders"].ge(minimum_orders)].copy()
    return eligible.sort_values(["item_revenue", "late_rate"], ascending=[False, True])
