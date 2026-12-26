# 数据字典与表关系

## 原始表

| 文件 | 作用 | 关键字段 |
| --- | --- | --- |
| `olist_orders_dataset.csv` | 订单状态和时间 | `order_id`, `customer_id`, `order_status` |
| `olist_customers_dataset.csv` | 客户和地区 | `customer_id`, `customer_unique_id` |
| `olist_order_payments_dataset.csv` | 支付金额和方式 | `order_id`, `payment_value`, `payment_type` |
| `olist_order_reviews_dataset.csv` | 订单评价 | `order_id`, `review_score` |
| `olist_order_items_dataset.csv` | 订单商品和卖家 | `order_id`, `product_id`, `seller_id`, `price` |
| `olist_products_dataset.csv` | 商品信息 | `product_id`, `product_category_name` |
| `olist_sellers_dataset.csv` | 卖家信息 | `seller_id`, `seller_state` |

## 当前分析表

`data/processed/orders.csv` 是页面当前使用的宽表。它把订单、客户、支付和评价信息按订单合并。

| 字段 | 来源 | 说明 |
| --- | --- | --- |
| `order_id` | orders | 订单唯一标识 |
| `customer_id` | orders | 订单级客户标识 |
| `customer_unique_id` | customers | 真实客户唯一标识 |
| `order_status` | orders | 订单状态 |
| `order_date` | orders | 下单时间 |
| `delivery_date` | orders | 客户签收时间 |
| `estimated_delivery_date` | orders | 平台预计送达时间 |
| `order_value` | payments | 同一订单支付金额合计 |
| `review_score` | reviews | 同一订单评价均值 |

## 当前数据检查

- 订单记录数为 99,441
- 时间范围为 2016-09-04 至 2018-10-17
- 已完成订单为 96,478
- 已完成订单中有 8 条缺少送达时间，需要在履约分析中单独处理
- 同时有送达时间和预计送达时间的已完成订单为 96,470 条
- 准时交付率为 93.2%，延迟订单为 6,534 条
- 订单级客户编号和真实客户唯一编号不同，客户统计必须使用 `customer_unique_id`
