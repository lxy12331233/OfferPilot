from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
ORDERS = ROOT / "data" / "processed" / "orders.csv"


def profile() -> dict[str, object]:
    """输出订单分析表的关键质量检查结果。"""
    orders = pd.read_csv(ORDERS, parse_dates=["order_date", "delivery_date"])
    delivered = orders.loc[orders["order_status"].eq("delivered")]
    return {
        "rows": len(orders),
        "date_start": orders["order_date"].min().date().isoformat(),
        "date_end": orders["order_date"].max().date().isoformat(),
        "delivered_orders": int(len(delivered)),
        "all_unique_customers": int(orders["customer_unique_id"].nunique()),
        "delivered_unique_customers": int(delivered["customer_unique_id"].nunique()),
        "delivered_missing_delivery_date": int(delivered["delivery_date"].isna().sum()),
        "order_customer_ids": int(orders["customer_id"].nunique()),
        "order_value_median": float(orders["order_value"].quantile(0.5)),
        "order_value_p90": float(orders["order_value"].quantile(0.9)),
        "order_value_p99": float(orders["order_value"].quantile(0.99)),
    }


if __name__ == "__main__":
    for key, value in profile().items():
        print(f"{key}={value}")
