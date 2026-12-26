import pandas as pd

from src.question_router import answer_question, classify_question


def sample_orders() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "order_id": ["o1", "o2"],
            "customer_id": ["c1", "c2"],
            "order_status": ["delivered", "delivered"],
            "order_date": pd.to_datetime(["2024-01-01", "2024-01-02"]),
            "delivery_date": pd.to_datetime(["2024-01-03", "2024-01-04"]),
            "order_value": [100.0, 50.0],
            "review_score": [5.0, 4.0],
        }
    )


def test_classify_question_keeps_scope_small() -> None:
    assert classify_question("请看收入概览") == "overview"
    assert classify_question("哪个月份收入异常") == "anomaly"
    assert classify_question("客户分层怎么分") == "segment"
    assert classify_question("客户流失风险") == "retention"
    assert classify_question("请预测明年利润") == "unsupported"
    assert classify_question("真实客户数的口径是什么") == "knowledge"
    assert classify_question("准时交付率是多少") == "operations"
    assert classify_question("哪个品类收入最高") == "category"


def test_answer_question_refuses_unsupported_question() -> None:
    result = answer_question("请预测明年利润", sample_orders())

    assert result["category"] == "unsupported"
    assert "无法根据现有数据回答" in result["answer"]
    assert "没有生成未经计算的数字" in result["evidence"]


def test_answer_question_retrieves_metric_definition() -> None:
    result = answer_question("真实客户数的口径是什么", sample_orders())

    assert result["category"] == "knowledge"
    assert "customer_unique_id" in result["answer"]
    assert "knowledge_base.py" in result["evidence"]


def test_answer_question_returns_operations_sla() -> None:
    orders = sample_orders().assign(
        estimated_delivery_date=pd.to_datetime(["2024-01-05", "2024-01-03"])
    )

    result = answer_question("准时交付率是多少", orders)

    assert result["category"] == "operations"
    assert "准时交付率" in result["answer"]


def test_answer_question_explains_missing_category_table(monkeypatch, tmp_path) -> None:
    import src.question_router as router

    monkeypatch.setattr(router, "CATEGORY_METRICS_PATH", tmp_path / "missing.csv")
    result = router.answer_question("哪个品类收入最高", sample_orders())

    assert result["category"] == "category"
    assert "build_category_metrics.py" in result["answer"]
    assert "没有生成品类数字" in result["evidence"]
