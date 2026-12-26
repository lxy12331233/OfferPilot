import pandas as pd


def build_retention_features(orders: pd.DataFrame) -> pd.DataFrame:
    """生成客户留存风险特征和可解释分层。"""
    completed = orders.loc[orders["order_status"].eq("delivered")].copy()
    if completed.empty:
        raise ValueError("没有已完成订单，无法计算留存风险")
    customer_key = "customer_unique_id" if "customer_unique_id" in completed.columns else "customer_id"
    snapshot_date = completed["order_date"].max()
    completed["review_valid"] = completed["review_score"].where(completed["review_score"].gt(0))
    features = (
        completed.groupby(customer_key, as_index=False)
        .agg(
            last_order_date=("order_date", "max"),
            order_count=("order_id", "nunique"),
            revenue=("order_value", "sum"),
            average_order_value=("order_value", "mean"),
            average_review_score=("review_valid", "mean"),
        )
    )
    if customer_key != "customer_id":
        features = features.rename(columns={customer_key: "customer_id"})
    features["recency_days"] = (snapshot_date - features["last_order_date"]).dt.days
    features["risk_score"] = 0
    features.loc[features["recency_days"].ge(180), "risk_score"] += 2
    features.loc[features["recency_days"].ge(90), "risk_score"] += 1
    features.loc[features["order_count"].eq(1), "risk_score"] += 1
    features.loc[features["average_review_score"].lt(3.5), "risk_score"] += 1
    features["risk_tier"] = "低风险"
    features.loc[features["risk_score"].ge(2), "risk_tier"] = "中风险"
    features.loc[features["risk_score"].ge(3), "risk_tier"] = "高风险"
    features["recommended_action"] = "保持常规服务"
    features.loc[features["risk_tier"].eq("中风险"), "recommended_action"] = "发送回访和个性化推荐"
    features.loc[features["risk_tier"].eq("高风险"), "recommended_action"] = "优先回访并检查履约或体验问题"
    return features.sort_values(["risk_score", "revenue"], ascending=[False, False])


def retention_cost_scenarios(
    features: pd.DataFrame,
    contact_cost: float = 5.0,
    average_recovery_rate: float = 0.1,
) -> pd.DataFrame:
    """按风险层级生成触达成本和收入情景模拟。"""
    scenarios = (
        features.groupby("risk_tier", as_index=False)
        .agg(customers=("risk_tier", "size"), average_customer_value=("revenue", "mean"))
    )
    scenarios["contact_cost"] = scenarios["customers"] * contact_cost
    scenarios["assumed_recovered_revenue"] = (
        scenarios["customers"]
        * scenarios["average_customer_value"]
        * average_recovery_rate
    )
    scenarios["simulated_net_value"] = (
        scenarios["assumed_recovered_revenue"] - scenarios["contact_cost"]
    )
    return scenarios.sort_values("simulated_net_value", ascending=False)
