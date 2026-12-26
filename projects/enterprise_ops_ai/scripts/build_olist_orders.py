from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"


def build_orders() -> Path:
    """把 Olist 多张公开表整理成页面使用的订单分析表。"""
    orders = pd.read_csv(RAW / "olist_orders_dataset.csv")
    customers = pd.read_csv(RAW / "olist_customers_dataset.csv")
    payments = pd.read_csv(RAW / "olist_order_payments_dataset.csv")
    reviews = pd.read_csv(RAW / "olist_order_reviews_dataset.csv")

    payments_by_order = payments.groupby("order_id", as_index=False)["payment_value"].sum()
    reviews_by_order = reviews.groupby("order_id", as_index=False)["review_score"].mean()

    result = (
        orders[[
            "order_id",
            "customer_id",
            "order_status",
            "order_purchase_timestamp",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ]]
        .merge(customers[["customer_id", "customer_unique_id"]], on="customer_id", how="left")
        .merge(payments_by_order, on="order_id", how="left")
        .merge(reviews_by_order, on="order_id", how="left")
        .rename(
            columns={
                "order_purchase_timestamp": "order_date",
                "order_delivered_customer_date": "delivery_date",
                "order_estimated_delivery_date": "estimated_delivery_date",
                "payment_value": "order_value",
            }
        )
    )
    result["order_date"] = pd.to_datetime(result["order_date"], errors="coerce")
    result["delivery_date"] = pd.to_datetime(result["delivery_date"], errors="coerce")
    result["order_value"] = result["order_value"].fillna(0.0)
    result["review_score"] = result["review_score"].fillna(0.0)
    result = result.dropna(subset=["order_id", "customer_id", "order_date"])

    PROCESSED.mkdir(parents=True, exist_ok=True)
    output = PROCESSED / "orders.csv"
    result.to_csv(output, index=False, date_format="%Y-%m-%d %H:%M:%S")
    return output


if __name__ == "__main__":
    output_path = build_orders()
    print(f"已生成：{output_path}")
