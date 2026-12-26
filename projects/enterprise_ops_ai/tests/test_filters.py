from datetime import date

import pandas as pd
import pytest

from src.filters import filter_orders_by_date


def test_filter_orders_by_date_includes_both_boundaries() -> None:
    orders = pd.DataFrame(
        {
            "order_id": ["o1", "o2", "o3"],
            "order_date": pd.to_datetime(["2024-01-01 08:00", "2024-01-02 12:00", "2024-01-03 08:00"]),
        }
    )

    result = filter_orders_by_date(orders, date(2024, 1, 1), date(2024, 1, 2))

    assert result["order_id"].tolist() == ["o1", "o2"]


def test_filter_orders_by_date_rejects_empty_range() -> None:
    orders = pd.DataFrame(
        {"order_id": ["o1"], "order_date": pd.to_datetime(["2024-01-01"])}
    )

    with pytest.raises(ValueError, match="没有订单"):
        filter_orders_by_date(orders, date(2024, 2, 1), date(2024, 2, 2))
