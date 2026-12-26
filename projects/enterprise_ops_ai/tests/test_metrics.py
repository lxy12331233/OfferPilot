import pandas as pd
import pytest

from src.metrics import (
    anomaly_driver_summary,
    calculate_overview,
    customer_segments,
    monthly_operating_metrics,
    monthly_revenue,
    revenue_anomalies,
)


def test_overview_uses_delivered_orders_only() -> None:
    orders = pd.DataFrame(
        {
            "order_id": ["o1", "o2"],
            "customer_id": ["c1", "c2"],
            "order_status": ["delivered", "canceled"],
            "order_date": pd.to_datetime(["2024-01-01", "2024-01-02"]),
            "delivery_date": pd.to_datetime(["2024-01-03", "2024-01-04"]),
            "order_value": [100.0, 999.0],
            "review_score": [5.0, 1.0],
        }
    )

    result = calculate_overview(orders)

    assert result["revenue"] == 100.0
    assert result["orders"] == 1
    assert result["average_delivery_days"] == 2.0


def test_monthly_revenue_is_grouped_by_month() -> None:
    orders = pd.DataFrame(
        {
            "order_id": ["o1", "o2"],
            "order_status": ["delivered", "delivered"],
            "order_date": pd.to_datetime(["2024-01-01", "2024-01-20"]),
            "order_value": [100.0, 50.0],
        }
    )

    result = monthly_revenue(orders)

    assert result.to_dict("records") == [{"month": "2024-01", "revenue": 150.0}]


def test_overview_rejects_empty_delivered_orders() -> None:
    orders = pd.DataFrame(
        {
            "order_id": ["o1"],
            "customer_id": ["c1"],
            "order_status": ["canceled"],
            "order_date": pd.to_datetime(["2024-01-01"]),
            "delivery_date": pd.to_datetime(["2024-01-03"]),
            "order_value": [100.0],
            "review_score": [1.0],
        }
    )

    with pytest.raises(ValueError, match="没有已完成订单"):
        calculate_overview(orders)


def test_customer_segments_are_explainable() -> None:
    orders = pd.DataFrame(
        {
            "order_id": ["o1", "o2"],
            "customer_id": ["c1", "c1"],
            "order_status": ["delivered", "delivered"],
            "order_value": [140.0, 140.0],
        }
    )

    result = customer_segments(orders)

    assert result.iloc[0]["order_count"] == 2
    assert result.iloc[0]["segment"] == "高价值客户"


def test_overview_uses_unique_customer_id_when_available() -> None:
    orders = pd.DataFrame(
        {
            "order_id": ["o1", "o2"],
            "customer_id": ["order_customer_1", "order_customer_2"],
            "customer_unique_id": ["real_customer_1", "real_customer_1"],
            "order_status": ["delivered", "delivered"],
            "order_date": pd.to_datetime(["2024-01-01", "2024-01-02"]),
            "delivery_date": pd.to_datetime(["2024-01-03", "2024-01-04"]),
            "order_value": [100.0, 100.0],
            "review_score": [5.0, 5.0],
        }
    )

    result = calculate_overview(orders)

    assert result["customers"] == 1


def test_revenue_anomalies_flag_large_monthly_drop() -> None:
    orders = pd.DataFrame(
        {
            "order_id": ["o1", "o2", "o3"],
            "customer_id": ["c1", "c2", "c3"],
            "order_status": ["delivered", "delivered", "delivered"],
            "order_date": pd.to_datetime(["2024-01-01", "2024-01-15", "2024-02-01"]),
            "delivery_date": pd.to_datetime(["2024-01-03", "2024-01-17", "2024-02-03"]),
            "order_value": [100.0, 100.0, 50.0],
            "review_score": [5.0, 5.0, 4.0],
        }
    )

    metrics = monthly_operating_metrics(orders)
    anomalies = revenue_anomalies(orders, min_orders=1)

    assert metrics.iloc[-1]["revenue_change"] == -0.75
    assert anomalies["month"].tolist() == ["2024-02"]


def test_anomaly_driver_summary_compares_key_operating_metrics() -> None:
    orders = pd.DataFrame(
        {
            "order_id": ["o1", "o2", "o3", "o4"],
            "customer_id": ["c1", "c2", "c3", "c4"],
            "order_status": ["delivered"] * 4,
            "order_date": pd.to_datetime(
                ["2024-01-01", "2024-01-15", "2024-02-01", "2024-02-15"]
            ),
            "delivery_date": pd.to_datetime(
                ["2024-01-03", "2024-01-17", "2024-02-03", "2024-02-20"]
            ),
            "order_value": [100.0, 100.0, 50.0, 50.0],
            "review_score": [5.0, 5.0, 4.0, 4.0],
        }
    )

    result = anomaly_driver_summary(orders, min_orders=1)

    assert result["month"].tolist() == ["2024-02"]
    assert result.iloc[0]["orders_change"] == 0.0
