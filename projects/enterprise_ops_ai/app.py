from pathlib import Path

import streamlit as st

from src.data_loader import OLIST_DATA_PATH, SAMPLE_DATA_PATH, load_orders
from src.metrics import (
    calculate_overview,
    customer_segments,
    anomaly_driver_summary,
    monthly_operating_metrics,
    monthly_revenue,
    revenue_anomalies,
)
from src.retention import build_retention_features, retention_cost_scenarios
from src.question_router import answer_question
from src.operations import delivery_sla, delayed_orders, status_funnel
from src.seller_ops import SELLER_METRICS_PATH, load_seller_metrics, seller_performance
from src.category_ops import CATEGORY_METRICS_PATH, load_category_metrics, top_categories
from src.data_quality import profile_orders, quality_issues
from src.filters import filter_orders_by_date


st.set_page_config(page_title="企业经营数据智能体", layout="wide")
st.title("企业经营数据智能体")
st.caption("ABI 项目可交付版本｜指标由 Python 函数计算，结果可追溯")


def format_currency(value: float) -> str:
    if value >= 100_000_000:
        return f"¥{value / 100_000_000:.2f}亿"
    if value >= 10_000:
        return f"¥{value / 10_000:.0f}万"
    return f"¥{value:,.2f}"


@st.cache_data(show_spinner=False)
def load_app_orders(path: str):
    return load_orders(Path(path))


data_path = OLIST_DATA_PATH if OLIST_DATA_PATH.exists() else SAMPLE_DATA_PATH
orders_all = load_app_orders(str(data_path))
selected_dates = st.sidebar.date_input(
    "分析日期范围",
    value=(orders_all["order_date"].min().date(), orders_all["order_date"].max().date()),
)
if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
    try:
        orders = filter_orders_by_date(orders_all, selected_dates[0], selected_dates[1])
    except ValueError as error:
        st.error(str(error))
        st.stop()
else:
    orders = orders_all
if orders.loc[orders["order_status"].eq("delivered")].empty:
    st.error("所选日期范围没有已完成订单，无法计算经营指标。")
    st.stop()
overview = calculate_overview(orders)

st.sidebar.header("数据范围")
st.sidebar.write("数据源：Olist 公开数据" if data_path == OLIST_DATA_PATH else "数据源：示例数据")
st.sidebar.write(f"订单明细：{len(orders):,} 行")
st.sidebar.write(f"起始日期：{orders['order_date'].min().date()}")
st.sidebar.write(f"结束日期：{orders['order_date'].max().date()}")
quality = quality_issues(orders)
st.sidebar.write(f"数据质量问题：{len(quality)} 项")

st.subheader("经营概览")
metric_columns = st.columns(6)
metric_columns[0].metric("收入", format_currency(overview["revenue"]))
metric_columns[1].metric("完成订单", f"{overview['orders']:,}")
metric_columns[2].metric("客户数", f"{overview['customers']:,}")
metric_columns[3].metric("客单价", format_currency(overview["average_order_value"]))
metric_columns[4].metric("平均履约天数", f"{overview['average_delivery_days']:.1f}")
metric_columns[5].metric("平均评价", f"{overview['average_review_score']:.1f}")

st.subheader("运营效率")
sla = delivery_sla(orders)
efficiency_columns = st.columns(4)
efficiency_columns[0].metric("准时交付率", f"{sla['on_time_rate']:.1%}")
efficiency_columns[1].metric("延迟订单", f"{sla['late_orders']:,}")
efficiency_columns[2].metric("平均延迟天数", f"{sla['average_late_days']:.1f}")
efficiency_columns[3].metric("订单状态数", f"{len(status_funnel(orders))}")
st.dataframe(
    status_funnel(orders)
    .assign(share=lambda frame: frame["share"].map(lambda value: f"{value:.1%}"))
    .rename(columns={"order_status": "订单状态", "orders": "订单数", "share": "占比"}),
    width="stretch",
    hide_index=True,
)
st.caption("延迟订单示例")
st.dataframe(
    delayed_orders(orders)[
        ["order_id", "order_status", "order_date", "delivery_date", "estimated_delivery_date", "late_days"]
    ].head(20).assign(late_days=lambda frame: frame["late_days"].round().astype(int)).rename(
        columns={
            "order_id": "订单编号",
            "order_status": "订单状态",
            "order_date": "下单时间",
            "delivery_date": "送达时间",
            "estimated_delivery_date": "预计送达时间",
            "late_days": "延迟天数",
        }
    ),
    width="stretch",
    hide_index=True,
)

st.subheader("数据质量")
st.dataframe(
    profile_orders(orders).rename(columns={"check": "检查项", "count": "数量", "level": "级别"}),
    width="stretch",
    hide_index=True,
)

if SELLER_METRICS_PATH.exists():
    st.subheader("卖家绩效")
    seller_metrics = load_seller_metrics()
    seller_preview = seller_performance(seller_metrics).head(20)
    st.caption("基于完整 Olist 数据，只展示订单量至少 20 的卖家，避免小样本误判。")
    st.dataframe(
        seller_preview.assign(
            item_revenue=lambda frame: frame["item_revenue"].map(lambda value: f"{value:,.0f}"),
            average_delivery_days=lambda frame: frame["average_delivery_days"].map(lambda value: f"{value:.1f}"),
            late_rate=lambda frame: frame["late_rate"].map(lambda value: f"{value:.1%}"),
        ).rename(
            columns={
                "seller_id": "卖家编号",
                "orders": "订单数",
                "item_count": "商品件数",
                "item_revenue": "商品收入",
                "delivered_orders": "完成订单",
                "average_delivery_days": "平均履约天数",
                "late_orders": "延迟订单",
                "late_rate": "延迟率",
            }
        ),
        width="stretch",
        hide_index=True,
    )

if CATEGORY_METRICS_PATH.exists():
    st.subheader("品类表现")
    category_preview = top_categories(load_category_metrics())
    st.caption("品类汇总基于完整 Olist 数据，不随日期筛选变化。")
    st.dataframe(
        category_preview.assign(
            revenue=lambda frame: frame["revenue"].map(lambda value: f"{value:,.0f}"),
            average_item_price=lambda frame: frame["average_item_price"].map(lambda value: f"{value:.1f}"),
        ).rename(
            columns={
                "category_name": "品类",
                "orders": "订单数",
                "item_count": "商品件数",
                "revenue": "收入",
                "average_item_price": "平均商品价格",
            }
        ),
        width="stretch",
        hide_index=True,
    )

left, right = st.columns(2)
with left:
    st.subheader("月度收入")
    st.line_chart(monthly_revenue(orders).set_index("month"))

with right:
    st.subheader("客户分层")
    segments = customer_segments(orders)
    segment_summary = segments.groupby("segment", as_index=False)["customer_id"].count()
    segment_summary = segment_summary.rename(columns={"customer_id": "customers"})
    st.bar_chart(segment_summary.set_index("segment"))

st.subheader("经营异常")
anomalies = revenue_anomalies(orders)
if anomalies.empty:
    st.success("当前数据没有发现收入环比下降 20% 以上的月份。")
else:
    latest_anomaly = anomalies.iloc[-1]
    st.warning(
        f"{latest_anomaly['month']} 收入环比下降 "
        f"{abs(latest_anomaly['revenue_change']):.1%}，建议结合订单量、履约和评价继续检查。"
    )
    st.dataframe(
        anomalies[
            [
                "month",
                "revenue",
                "orders",
                "average_delivery_days",
                "average_review_score",
                "revenue_change",
            ]
        ].assign(
            revenue=lambda frame: frame["revenue"].map(lambda value: f"{value:,.0f}"),
            average_delivery_days=lambda frame: frame["average_delivery_days"].map(lambda value: f"{value:.1f}"),
            average_review_score=lambda frame: frame["average_review_score"].map(lambda value: f"{value:.1f}"),
            revenue_change=lambda frame: frame["revenue_change"].map(lambda value: f"{value:.1%}"),
        ).rename(
            columns={
                "month": "月份",
                "revenue": "收入",
                "orders": "订单数",
                "average_delivery_days": "平均履约天数",
                "average_review_score": "平均评价",
                "revenue_change": "收入环比变化",
            }
        ),
        width="stretch",
        hide_index=True,
    )
    st.caption("异常月份驱动拆解")
    st.dataframe(
        anomaly_driver_summary(orders)
        .assign(
            revenue_change=lambda frame: frame["revenue_change"].map(lambda value: f"{value:.1%}"),
            orders_change=lambda frame: frame["orders_change"].map(lambda value: f"{value:.1%}"),
            average_order_value_change=lambda frame: frame["average_order_value_change"].map(lambda value: f"{value:.1%}"),
            average_delivery_days_change=lambda frame: frame["average_delivery_days_change"].map(lambda value: f"{value:.1%}"),
            average_review_score_change=lambda frame: frame["average_review_score_change"].map(lambda value: f"{value:.1%}"),
        )
        .rename(
            columns={
                "month": "月份",
                "revenue_change": "收入变化",
                "orders_change": "订单量变化",
                "average_order_value_change": "客单价变化",
                "average_delivery_days_change": "履约天数变化",
                "average_review_score_change": "评价变化",
            }
        ),
        width="stretch",
        hide_index=True,
    )

st.subheader("客户明细")
st.caption("页面展示按消费金额排序的前 1,000 位客户，完整结果由 Python 函数生成。")
segment_preview = segments.head(1000)
st.dataframe(
    segment_preview.assign(revenue=lambda frame: frame["revenue"].map(lambda value: f"{value:,.0f}")).rename(
        columns={
            "customer_id": "客户编号",
            "order_count": "订单数",
            "revenue": "收入",
            "segment": "客户分层",
        }
    ),
    width="stretch",
    hide_index=True,
)
st.download_button(
    "下载客户分层结果",
    segment_preview.to_csv(index=False).encode("utf-8-sig"),
    file_name="customer_segments.csv",
    mime="text/csv",
)

st.subheader("客户留存风险")
retention_features = build_retention_features(orders)
retention_counts = (
    retention_features.groupby("risk_tier", as_index=False)["customer_id"]
    .count()
    .rename(columns={"customer_id": "customers"})
)
st.dataframe(
    retention_counts.rename(columns={"risk_tier": "风险层级", "customers": "客户数"}),
    width="stretch",
    hide_index=True,
)
st.caption("以下是基于公开数据的风险分层和成本情景，不代表已经证明的因果提升。")
st.dataframe(
    retention_cost_scenarios(retention_features)
    .assign(
        average_customer_value=lambda frame: frame["average_customer_value"].map(lambda value: f"{value:,.0f}"),
        contact_cost=lambda frame: frame["contact_cost"].map(lambda value: f"{value:,.0f}"),
        assumed_recovered_revenue=lambda frame: frame["assumed_recovered_revenue"].map(lambda value: f"{value:,.0f}"),
        simulated_net_value=lambda frame: frame["simulated_net_value"].map(lambda value: f"{value:,.0f}"),
    )
    .rename(
        columns={
            "risk_tier": "风险层级",
            "customers": "客户数",
            "average_customer_value": "平均客户收入",
            "contact_cost": "触达成本",
            "assumed_recovered_revenue": "假设挽回收入",
            "simulated_net_value": "模拟净值",
        }
    ),
    width="stretch",
    hide_index=True,
)

st.dataframe(
    retention_features[
        [
            "customer_id",
            "order_count",
            "revenue",
            "recency_days",
            "average_review_score",
            "risk_tier",
            "recommended_action",
        ]
    ].head(20).assign(
        revenue=lambda frame: frame["revenue"].map(lambda value: f"{value:,.0f}"),
        recency_days=lambda frame: frame["recency_days"].round().astype(int),
        average_review_score=lambda frame: frame["average_review_score"].map(lambda value: f"{value:.1f}"),
    ).rename(
        columns={
            "customer_id": "客户编号",
            "order_count": "订单数",
            "revenue": "收入",
            "recency_days": "距最近购买天数",
            "average_review_score": "平均评价",
            "risk_tier": "风险层级",
            "recommended_action": "建议动作",
        }
    ),
    width="stretch",
    hide_index=True,
)
st.download_button(
    "下载客户留存风险结果",
    retention_features.to_csv(index=False).encode("utf-8-sig"),
    file_name="retention_risk.csv",
    mime="text/csv",
)

st.subheader("经营问题试问")
question = st.text_input(
    "输入一个经营问题",
    placeholder="例如：最近哪个月份收入出现异常？",
)
if question:
    result = answer_question(question, orders)
    st.write(result["answer"])
    st.caption(result["evidence"])

st.info(
    "当前版本已包含异常解释、经营知识库、客户留存和受控自然语言问题。核心数字均由 Python 函数计算。"
)
