from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"


def build_seller_metrics() -> Path:
    """生成卖家经营和履约指标。"""
    items = pd.read_csv(RAW / "olist_order_items_dataset.csv")
    orders = pd.read_csv(RAW / "olist_orders_dataset.csv")
    item_summary = (
        items.assign(item_revenue=items["price"] + items["freight_value"])
        .groupby(["order_id", "seller_id"], as_index=False)
        .agg(item_revenue=("item_revenue", "sum"), item_count=("order_item_id", "count"))
    )
    order_dates = orders[
        [
            "order_id",
            "order_status",
            "order_purchase_timestamp",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ]
    ].copy()
    order_dates["order_date"] = pd.to_datetime(order_dates.pop("order_purchase_timestamp"), errors="coerce")
    order_dates["delivery_date"] = pd.to_datetime(
        order_dates.pop("order_delivered_customer_date"), errors="coerce"
    )
    order_dates["estimated_delivery_date"] = pd.to_datetime(
        order_dates["order_estimated_delivery_date"], errors="coerce"
    )
    merged = item_summary.merge(order_dates, on="order_id", how="left")
    merged["delivery_days"] = (merged["delivery_date"] - merged["order_date"]).dt.days
    merged["late_days"] = (merged["delivery_date"] - merged["estimated_delivery_date"]).dt.days
    delivered = merged.loc[merged["order_status"].eq("delivered")]
    seller_metrics = (
        merged.groupby("seller_id", as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            item_count=("item_count", "sum"),
            item_revenue=("item_revenue", "sum"),
            delivered_orders=("order_status", lambda values: values.eq("delivered").sum()),
        )
    )
    delivered_metrics = (
        delivered.groupby("seller_id", as_index=False)
        .agg(
            average_delivery_days=("delivery_days", "mean"),
            late_orders=("late_days", lambda values: values.gt(0).sum()),
        )
    )
    seller_metrics = seller_metrics.merge(delivered_metrics, on="seller_id", how="left")
    seller_metrics["late_rate"] = (
        seller_metrics["late_orders"] / seller_metrics["delivered_orders"]
    ).fillna(0.0)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    output = PROCESSED / "seller_metrics.csv"
    seller_metrics.to_csv(output, index=False)
    return output


if __name__ == "__main__":
    print(f"已生成：{build_seller_metrics()}")
