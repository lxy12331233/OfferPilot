from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.category_ops import load_category_metrics, top_categories
from src.data_loader import load_olist_orders
from src.metrics import calculate_overview
from src.operations import delivery_sla
from src.retention import build_retention_features
from src.seller_ops import load_seller_metrics, seller_performance


REPORT = ROOT / "reports" / "current_summary.md"


def generate() -> Path:
    orders = load_olist_orders()
    overview = calculate_overview(orders)
    sla = delivery_sla(orders)
    retention = build_retention_features(orders)
    categories = top_categories(load_category_metrics(), limit=5)
    sellers = seller_performance(load_seller_metrics(), minimum_orders=20).head(5)
    lines = [
        "# 当前项目结果摘要",
        "",
        "## 经营概览",
        "",
        f"- 收入：¥{overview['revenue']:,.2f}",
        f"- 完成订单：{overview['orders']:,}",
        f"- 真实客户：{overview['customers']:,}",
        f"- 客单价：¥{overview['average_order_value']:,.2f}",
        f"- 平均履约天数：{overview['average_delivery_days']:.1f}",
        f"- 平均评价：{overview['average_review_score']:.2f}",
        "",
        "## 运营效率",
        "",
        f"- 准时交付率：{sla['on_time_rate']:.1%}",
        f"- 延迟订单：{sla['late_orders']:,}",
        f"- 平均延迟天数：{sla['average_late_days']:.1f}",
        "",
        "## 留存风险分层",
        "",
    ]
    lines.extend(f"- {name}：{count:,} 位" for name, count in retention["risk_tier"].value_counts().items())
    lines.extend(["", "## 收入最高的品类", "", "| 品类 | 订单 | 收入 |", "| --- | ---: | ---: |"])
    lines.extend(
        f"| {row.category_name} | {row.orders:,} | ¥{row.revenue:,.2f} |"
        for row in categories.itertuples()
    )
    lines.extend(["", "## 卖家绩效示例", "", "| 卖家 | 订单 | 商品收入 | 延迟率 |", "| --- | ---: | ---: | ---: |"])
    lines.extend(
        f"| {row.seller_id} | {row.orders:,} | ¥{row.item_revenue:,.2f} | {row.late_rate:.1%} |"
        for row in sellers.itertuples()
    )
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    return REPORT


if __name__ == "__main__":
    print(f"已生成：{generate()}")
