import pandas as pd


def status_funnel(orders: pd.DataFrame) -> pd.DataFrame:
    """统计各订单状态及其占比。"""
    funnel = (
        orders.groupby("order_status", as_index=False)["order_id"]
        .nunique()
        .rename(columns={"order_id": "orders"})
    )
    funnel["share"] = funnel["orders"] / funnel["orders"].sum()
    return funnel.sort_values("orders", ascending=False)


def delivery_sla(orders: pd.DataFrame) -> dict[str, float | int]:
    """计算已完成订单的准时交付率和延迟天数。"""
    if "estimated_delivery_date" not in orders.columns:
        raise ValueError("订单数据缺少 estimated_delivery_date，无法计算准时交付率")
    delivered = orders.loc[orders["order_status"].eq("delivered")].copy()
    delivered = delivered.dropna(subset=["delivery_date", "estimated_delivery_date"])
    if delivered.empty:
        raise ValueError("没有同时包含送达时间和预计送达时间的已完成订单")
    delivered["late_days"] = (
        delivered["delivery_date"] - delivered["estimated_delivery_date"]
    ).dt.days
    return {
        "orders": int(len(delivered)),
        "on_time_orders": int(delivered["late_days"].le(0).sum()),
        "on_time_rate": float(delivered["late_days"].le(0).mean()),
        "average_late_days": float(delivered.loc[delivered["late_days"].gt(0), "late_days"].mean())
        if delivered["late_days"].gt(0).any()
        else 0.0,
        "late_orders": int(delivered["late_days"].gt(0).sum()),
    }


def delayed_orders(orders: pd.DataFrame) -> pd.DataFrame:
    """返回延迟交付订单，供后续排查客户和卖家。"""
    if "estimated_delivery_date" not in orders.columns:
        raise ValueError("订单数据缺少 estimated_delivery_date，无法识别延迟订单")
    delivered = orders.loc[orders["order_status"].eq("delivered")].copy()
    delivered = delivered.dropna(subset=["delivery_date", "estimated_delivery_date"])
    delivered["late_days"] = (
        delivered["delivery_date"] - delivered["estimated_delivery_date"]
    ).dt.days
    return delivered.loc[delivered["late_days"].gt(0)].sort_values("late_days", ascending=False)
