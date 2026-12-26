import pandas as pd

from src.data_quality import profile_orders, quality_issues


def test_quality_profile_detects_duplicate_and_negative_value() -> None:
    orders = pd.DataFrame(
        {
            "order_id": ["o1", "o1"],
            "order_status": ["delivered", "delivered"],
            "order_date": pd.to_datetime(["2024-01-01", "2024-01-02"]),
            "delivery_date": pd.to_datetime(["2024-01-03", None]),
            "estimated_delivery_date": pd.to_datetime(["2024-01-04", "2024-01-05"]),
            "order_value": [100.0, -10.0],
        }
    )

    result = profile_orders(orders)
    issues = quality_issues(orders)

    assert result.loc[result["check"].eq("重复订单编号"), "count"].iloc[0] == 1
    assert result.loc[result["check"].eq("负订单金额"), "count"].iloc[0] == 1
    assert len(issues) == 4
