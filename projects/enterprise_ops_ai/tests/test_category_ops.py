import pandas as pd
import pytest

from src.category_ops import load_category_metrics, top_categories


def test_top_categories_sorts_by_revenue() -> None:
    metrics = pd.DataFrame(
        {
            "category_name": ["a", "b"],
            "orders": [10, 20],
            "revenue": [100.0, 200.0],
        }
    )

    result = top_categories(metrics, limit=1)

    assert result["category_name"].tolist() == ["b"]


def test_load_category_metrics_rejects_missing_file(tmp_path) -> None:
    with pytest.raises(FileNotFoundError):
        load_category_metrics(tmp_path / "missing.csv")
