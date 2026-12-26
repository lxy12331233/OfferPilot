import pandas as pd
import pytest

from src.operations import delayed_orders, delivery_sla, status_funnel


def sample_orders() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "order_id": ["o1", "o2", "o3"],
            "order_status": ["delivered", "delivered", "canceled"],
            "order_date": pd.to_datetime(["2024-01-01", "2024-01-02", "2024-01-03"]),
            "delivery_date": pd.to_datetime(["2024-01-04", "2024-01-04", None]),
            "estimated_delivery_date": pd.to_datetime(["2024-01-05", "2024-01-03", "2024-01-06"]),
        }
    )


def test_status_funnel_counts_order_states() -> None:
    result = status_funnel(sample_orders())

    assert result.iloc[0]["order_status"] == "delivered"
    assert result.iloc[0]["orders"] == 2
    assert result["share"].sum() == 1.0


def test_delivery_sla_calculates_on_time_rate() -> None:
    result = delivery_sla(sample_orders())

    assert result["orders"] == 2
    assert result["on_time_orders"] == 1
    assert result["on_time_rate"] == 0.5
    assert result["late_orders"] == 1


def test_delayed_orders_requires_sla_fields() -> None:
    orders = sample_orders().drop(columns=["estimated_delivery_date"])

    with pytest.raises(ValueError, match="缺少 estimated_delivery_date"):
        delayed_orders(orders)
