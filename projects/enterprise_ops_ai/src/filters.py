from datetime import date

import pandas as pd


def filter_orders_by_date(orders: pd.DataFrame, start_date: date, end_date: date) -> pd.DataFrame:
    """按下单日期筛选订单，包含起止日期。"""
    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date) + pd.Timedelta(days=1)
    filtered = orders.loc[
        orders["order_date"].ge(start) & orders["order_date"].lt(end)
    ].copy()
    if filtered.empty:
        raise ValueError("所选日期范围没有订单")
    return filtered
