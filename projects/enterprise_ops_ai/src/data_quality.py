import pandas as pd


def profile_orders(orders: pd.DataFrame) -> pd.DataFrame:
    """返回订单表的关键质量检查结果。"""
    checks = [
        ("订单总行数", len(orders), "info"),
        ("重复订单编号", int(orders["order_id"].duplicated().sum()), "warning"),
        ("缺少订单日期", int(orders["order_date"].isna().sum()), "warning"),
        ("负订单金额", int(orders["order_value"].lt(0).sum()), "warning"),
        (
            "已完成订单缺少送达时间",
            int(orders.loc[orders["order_status"].eq("delivered"), "delivery_date"].isna().sum()),
            "warning",
        ),
    ]
    if "estimated_delivery_date" in orders.columns:
        checks.append(
            (
                "已完成订单缺少预计送达时间",
                int(
                    orders.loc[
                        orders["order_status"].eq("delivered"), "estimated_delivery_date"
                    ].isna().sum()
                ),
                "warning",
            )
        )
    return pd.DataFrame(checks, columns=["check", "count", "level"])


def quality_issues(orders: pd.DataFrame) -> pd.DataFrame:
    """只返回需要后续处理的质量问题。"""
    return profile_orders(orders).loc[lambda frame: frame["count"].gt(0)].copy()
