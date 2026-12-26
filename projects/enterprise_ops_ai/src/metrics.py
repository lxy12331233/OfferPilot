import pandas as pd


def _customer_key(orders: pd.DataFrame) -> str:
    """选择真实客户标识，示例数据没有唯一客户字段时回退到客户编号。"""
    return "customer_unique_id" if "customer_unique_id" in orders.columns else "customer_id"


def calculate_overview(orders: pd.DataFrame) -> dict[str, float | int]:
    """计算经营概览指标，所有结果直接来自输入订单明细。"""
    completed = orders.loc[orders["order_status"].eq("delivered")].copy()
    if completed.empty:
        raise ValueError("没有已完成订单，无法计算经营概览")

    delivery_days = (
        completed["delivery_date"] - completed["order_date"]
    ).dt.days
    customer_key = _customer_key(completed)
    reviewed_orders = completed.loc[completed["review_score"].gt(0), "review_score"]
    return {
        "revenue": float(completed["order_value"].sum()),
        "orders": int(completed["order_id"].nunique()),
        "customers": int(completed[customer_key].nunique()),
        "average_order_value": float(completed["order_value"].mean()),
        "average_delivery_days": float(delivery_days.mean()),
        "average_review_score": float(reviewed_orders.mean()) if not reviewed_orders.empty else 0.0,
    }


def monthly_revenue(orders: pd.DataFrame) -> pd.DataFrame:
    """按月份汇总已完成订单收入。"""
    completed = orders.loc[orders["order_status"].eq("delivered")].copy()
    completed["month"] = completed["order_date"].dt.to_period("M").astype(str)
    return (
        completed.groupby("month", as_index=False)["order_value"]
        .sum()
        .rename(columns={"order_value": "revenue"})
    )


def monthly_operating_metrics(orders: pd.DataFrame) -> pd.DataFrame:
    """按月生成收入、订单、履约和评价指标。"""
    completed = orders.loc[orders["order_status"].eq("delivered")].copy()
    completed["month"] = completed["order_date"].dt.to_period("M").astype(str)
    completed["delivery_days"] = (
        completed["delivery_date"] - completed["order_date"]
    ).dt.days
    metrics = (
        completed.groupby("month", as_index=False)
        .agg(
            revenue=("order_value", "sum"),
            orders=("order_id", "nunique"),
            average_delivery_days=("delivery_days", "mean"),
            average_review_score=("review_score", lambda values: values[values.gt(0)].mean()),
        )
        .sort_values("month")
    )
    metrics["average_order_value"] = metrics["revenue"] / metrics["orders"]
    metrics["revenue_change"] = metrics["revenue"].pct_change()
    metrics["is_revenue_drop"] = metrics["revenue_change"].le(-0.2)
    return metrics


def revenue_anomalies(orders: pd.DataFrame, min_orders: int = 30) -> pd.DataFrame:
    """返回收入环比下降至少 20% 且样本量足够的月份。"""
    metrics = monthly_operating_metrics(orders)
    previous_orders = metrics["orders"].shift(1)
    enough_orders = metrics["orders"].ge(min_orders) & previous_orders.ge(min_orders)
    return metrics.loc[metrics["is_revenue_drop"] & enough_orders].copy()


def anomaly_driver_summary(orders: pd.DataFrame, min_orders: int = 30) -> pd.DataFrame:
    """比较异常月份与上月的主要经营驱动指标。"""
    metrics = monthly_operating_metrics(orders).copy()
    anomaly_months = revenue_anomalies(orders, min_orders=min_orders)["month"]
    for column in (
        "revenue",
        "orders",
        "average_order_value",
        "average_delivery_days",
        "average_review_score",
    ):
        metrics[f"{column}_change"] = metrics[column].pct_change()
    return metrics.loc[
        metrics["month"].isin(anomaly_months),
        [
            "month",
            "revenue_change",
            "orders_change",
            "average_order_value_change",
            "average_delivery_days_change",
            "average_review_score_change",
        ],
    ].copy()


def customer_segments(orders: pd.DataFrame) -> pd.DataFrame:
    """按客户订单次数和消费金额形成可解释的客户分层。"""
    completed = orders.loc[orders["order_status"].eq("delivered")]
    customer_key = _customer_key(completed)
    segments = (
        completed.groupby(customer_key, as_index=False)
        .agg(order_count=("order_id", "nunique"), revenue=("order_value", "sum"))
    )
    if customer_key != "customer_id":
        segments = segments.rename(columns={customer_key: "customer_id"})
    segments["segment"] = "普通客户"
    segments.loc[segments["order_count"].ge(2), "segment"] = "复购客户"
    segments.loc[segments["revenue"].ge(250), "segment"] = "高价值客户"
    return segments.sort_values(["revenue", "order_count"], ascending=False)
