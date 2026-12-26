from typing import TypedDict


class KnowledgeItem(TypedDict):
    id: str
    title: str
    keywords: tuple[str, ...]
    content: str


KNOWLEDGE_BASE: tuple[KnowledgeItem, ...] = (
    {
        "id": "metric_revenue",
        "title": "收入口径",
        "keywords": ("收入", "营收"),
        "content": "收入定义为已完成订单的 order_value 合计。它是支付金额，不等同于利润。",
    },
    {
        "id": "metric_customer",
        "title": "客户数口径",
        "keywords": ("客户数", "真实客户", "客户唯一"),
        "content": "客户数使用 customer_unique_id 去重。customer_id 是订单级编号，不能直接代表真实客户。",
    },
    {
        "id": "metric_delivery",
        "title": "履约时长口径",
        "keywords": ("履约", "配送", "送达"),
        "content": "履约天数使用 delivery_date 减去 order_date。缺少送达时间的订单不进入平均履约天数。",
    },
    {
        "id": "metric_review",
        "title": "评价口径",
        "keywords": ("评价", "评分"),
        "content": "平均评价只统计 review_score 大于 0 的有效评价，评价缺失不会当作低分。",
    },
    {
        "id": "retention_boundary",
        "title": "留存模块边界",
        "keywords": ("留存", "流失", "因果"),
        "content": "留存模块是规则风险分层和成本情景模拟。公开数据没有随机触达实验，不能直接证明因果提升。",
    },
)


def retrieve_knowledge(query: str, limit: int = 3) -> list[KnowledgeItem]:
    """按关键词检索指标和业务规则说明。"""
    normalized = query.strip().lower()
    matched = [
        item
        for item in KNOWLEDGE_BASE
        if any(keyword in normalized for keyword in item["keywords"])
    ]
    return matched[:limit]
