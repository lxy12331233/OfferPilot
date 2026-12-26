import pandas as pd

from src.metrics import anomaly_driver_summary, calculate_overview, customer_segments, revenue_anomalies
from src.knowledge_base import retrieve_knowledge
from src.operations import delivery_sla
from src.category_ops import CATEGORY_METRICS_PATH, load_category_metrics, top_categories
from src.retention import build_retention_features


SUPPORTED_QUESTIONS = "收入概览、经营异常、客户分层、客户留存风险和指标口径"


def classify_question(question: str) -> str:
    """把有限的中文问题映射到固定分析类型。"""
    normalized = question.strip().lower()
    if "因果提升率" in normalized or "最优" in normalized:
        return "unsupported"
    if any(keyword in normalized for keyword in ("定义", "口径", "字段", "怎么算", "如何计算", "因果")):
        return "knowledge"
    if any(keyword in normalized for keyword in ("准时", "延迟订单", "订单状态", "运营效率")):
        return "operations"
    if any(keyword in normalized for keyword in ("品类", "商品", "类目")):
        return "category"
    if any(keyword in normalized for keyword in ("流失", "留存", "复购", "风险")):
        return "retention"
    if any(keyword in normalized for keyword in ("异常", "下降", "环比")):
        return "anomaly"
    if any(keyword in normalized for keyword in ("分层", "客户群", "高价值")):
        return "segment"
    if any(keyword in normalized for keyword in ("收入", "订单", "客单", "履约", "概览", "经营")):
        return "overview"
    return "unsupported"


def answer_question(question: str, orders: pd.DataFrame) -> dict[str, str]:
    """用固定分析函数回答支持范围内的问题。"""
    category = classify_question(question)
    if category == "overview":
        overview = calculate_overview(orders)
        answer = (
            f"已完成订单收入为 ¥{overview['revenue']:,.2f}，完成订单 {overview['orders']:,} 个，"
            f"真实客户 {overview['customers']:,} 位，客单价 ¥{overview['average_order_value']:,.2f}。"
        )
        evidence = "来源：calculate_overview，范围：order_status = delivered。"
    elif category == "anomaly":
        anomalies = revenue_anomalies(orders)
        if anomalies.empty:
            answer = "当前没有发现满足样本量门槛且收入环比下降 20% 以上的月份。"
        else:
            latest = anomalies.iloc[-1]
            drivers = anomaly_driver_summary(orders)
            latest_driver = drivers.loc[drivers["month"].eq(latest["month"])].iloc[0]
            answer = (
                f"{latest['month']} 收入环比下降 {abs(latest['revenue_change']):.1%}，"
                f"订单量变化 {latest_driver['orders_change']:.1%}，"
                f"客单价变化 {latest_driver['average_order_value_change']:.1%}。"
            )
        evidence = "来源：revenue_anomalies，门槛：连续月份订单量至少 30 且收入环比下降至少 20%。"
    elif category == "segment":
        segments = customer_segments(orders)
        summary = segments["segment"].value_counts().to_dict()
        answer = "客户分层数量为：" + "，".join(f"{name} {count:,} 位" for name, count in summary.items()) + "。"
        evidence = "来源：customer_segments，分层依据为完成订单次数和消费金额。"
    elif category == "retention":
        retention = build_retention_features(orders)
        summary = retention["risk_tier"].value_counts().to_dict()
        answer = "留存风险分层为：" + "，".join(f"{name} {count:,} 位" for name, count in summary.items()) + "。"
        evidence = "来源：build_retention_features，规则见 docs/retention_assumptions.md。"
    elif category == "operations":
        sla = delivery_sla(orders)
        answer = (
            f"准时交付率为 {sla['on_time_rate']:.1%}，延迟订单 {sla['late_orders']:,} 个，"
            f"平均延迟 {sla['average_late_days']:.1f} 天。"
        )
        evidence = "来源：delivery_sla，范围：同时有送达时间和预计送达时间的已完成订单。"
    elif category == "category":
        if not CATEGORY_METRICS_PATH.exists():
            answer = "品类指标表还没有生成，请先运行 python scripts/build_category_metrics.py。"
            evidence = "缺少 category_metrics.csv，系统没有生成品类数字。"
        else:
            categories = top_categories(load_category_metrics(), limit=5)
            answer = "收入最高的品类为：" + "，".join(
                f"{row.category_name} ¥{row.revenue:,.2f}" for row in categories.itertuples()
            ) + "。"
            evidence = "来源：category_metrics.csv，范围：完整 Olist 数据中的已完成订单商品明细。"
    elif category == "knowledge":
        items = retrieve_knowledge(question)
        if not items:
            answer = "当前知识库没有找到对应的指标或业务规则。"
            evidence = "系统没有生成未经检索支持的定义。"
        else:
            answer = "；".join(f"{item['title']}：{item['content']}" for item in items)
            evidence = "来源：src/knowledge_base.py，与 docs/metric_dictionary.md 保持一致。"
    else:
        answer = f"当前版本只支持{SUPPORTED_QUESTIONS}，无法根据现有数据回答这个问题。"
        evidence = "系统拒答，没有生成未经计算的数字。"
    return {"category": category, "answer": answer, "evidence": evidence}
