import pandas as pd
import pytest

from src.retention import build_retention_features, retention_cost_scenarios


def test_retention_features_create_explainable_risk_tiers() -> None:
    orders = pd.DataFrame(
        {
            "order_id": ["o1", "o2", "o3"],
            "customer_id": ["c1", "c1", "c2"],
            "customer_unique_id": ["u1", "u1", "u2"],
            "order_status": ["delivered", "delivered", "delivered"],
            "order_date": pd.to_datetime(["2024-01-01", "2024-03-01", "2024-04-01"]),
            "order_value": [100.0, 100.0, 50.0],
            "review_score": [5.0, 5.0, 2.0],
        }
    )

    result = build_retention_features(orders)

    assert set(result["customer_id"]) == {"u1", "u2"}
    assert result.loc[result["customer_id"].eq("u2"), "risk_tier"].iloc[0] == "中风险"
    assert result.loc[result["customer_id"].eq("u2"), "recommended_action"].iloc[0] == "发送回访和个性化推荐"


def test_retention_cost_scenarios_use_explicit_assumptions() -> None:
    features = pd.DataFrame(
        {
            "risk_tier": ["高风险", "高风险", "低风险"],
            "revenue": [100.0, 200.0, 50.0],
        }
    )

    result = retention_cost_scenarios(features, contact_cost=5.0, average_recovery_rate=0.1)
    high_risk = result.loc[result["risk_tier"].eq("高风险")].iloc[0]

    assert high_risk["contact_cost"] == 10.0
    assert high_risk["assumed_recovered_revenue"] == 30.0


def test_retention_features_reject_empty_completed_orders() -> None:
    orders = pd.DataFrame(
        {
            "order_id": ["o1"],
            "customer_id": ["c1"],
            "order_status": ["canceled"],
            "order_date": pd.to_datetime(["2024-01-01"]),
            "order_value": [100.0],
            "review_score": [1.0],
        }
    )

    with pytest.raises(ValueError, match="没有已完成订单"):
        build_retention_features(orders)
