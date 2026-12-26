import pandas as pd
import pytest

from src.seller_ops import load_seller_metrics, seller_performance


def test_seller_performance_applies_order_threshold() -> None:
    metrics = pd.DataFrame(
        {
            "seller_id": ["s1", "s2"],
            "orders": [20, 19],
            "item_revenue": [1000.0, 2000.0],
            "late_rate": [0.1, 0.0],
        }
    )

    result = seller_performance(metrics, minimum_orders=20)

    assert result["seller_id"].tolist() == ["s1"]


def test_load_seller_metrics_rejects_missing_file(tmp_path) -> None:
    with pytest.raises(FileNotFoundError):
        load_seller_metrics(tmp_path / "missing.csv")
