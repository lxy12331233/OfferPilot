from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SAMPLE_DATA_PATH = PROJECT_ROOT / "data" / "sample" / "orders_demo.csv"
OLIST_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "orders.csv"


def load_orders(path: Path = SAMPLE_DATA_PATH) -> pd.DataFrame:
    """读取订单明细，并校验页面所需的最小字段。"""
    if not path.exists():
        raise FileNotFoundError(f"找不到订单数据文件：{path}")

    date_columns = [
        column
        for column in ("order_date", "delivery_date", "estimated_delivery_date")
        if column in pd.read_csv(path, nrows=0).columns
    ]
    orders = pd.read_csv(path, parse_dates=date_columns)
    required_columns = {
        "order_id",
        "customer_id",
        "order_date",
        "delivery_date",
        "order_status",
        "order_value",
        "review_score",
    }
    missing_columns = sorted(required_columns.difference(orders.columns))
    if missing_columns:
        raise ValueError(f"订单数据缺少字段：{', '.join(missing_columns)}")
    return orders


def load_olist_orders(path: Path = OLIST_DATA_PATH) -> pd.DataFrame:
    """读取由 build_olist_orders.py 生成的 Olist 分析表。"""
    return load_orders(path)
