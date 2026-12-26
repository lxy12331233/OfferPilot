from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"


def build_category_metrics() -> Path:
    """生成商品品类的订单、收入和件数指标。"""
    items = pd.read_csv(RAW / "olist_order_items_dataset.csv")
    products = pd.read_csv(RAW / "olist_products_dataset.csv")
    translation = pd.read_csv(RAW / "product_category_name_translation.csv")
    order_status = pd.read_csv(RAW / "olist_orders_dataset.csv", usecols=["order_id", "order_status"])
    merged = (
        items.merge(products[["product_id", "product_category_name"]], on="product_id", how="left")
        .merge(translation, on="product_category_name", how="left")
        .merge(order_status, on="order_id", how="left")
    )
    merged["category_name"] = merged["product_category_name_english"].fillna(
        merged["product_category_name"]
    ).fillna("unknown")
    delivered = merged.loc[merged["order_status"].eq("delivered")].copy()
    delivered["item_revenue"] = delivered["price"] + delivered["freight_value"]
    category_metrics = (
        delivered.groupby("category_name", as_index=False)
        .agg(
            orders=("order_id", "nunique"),
            item_count=("order_item_id", "count"),
            revenue=("item_revenue", "sum"),
            average_item_price=("price", "mean"),
        )
        .sort_values("revenue", ascending=False)
    )
    PROCESSED.mkdir(parents=True, exist_ok=True)
    output = PROCESSED / "category_metrics.csv"
    category_metrics.to_csv(output, index=False)
    return output


if __name__ == "__main__":
    print(f"已生成：{build_category_metrics()}")
