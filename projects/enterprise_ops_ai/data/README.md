# 数据说明

正式项目使用公开的 [Olist Brazilian E-Commerce 数据集](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)。

在项目目录执行 `python scripts/download_olist.py`，脚本会下载并解压到 `data/raw/`。完整原始数据不提交到 GitHub。后续脚本会把它们清洗成项目需要的分析表。

使用数据前请以 Kaggle 数据集页面公布的许可证和条款为准。本仓库不重新分发完整原始数据，只保留下载脚本、字段说明和小型示例数据。

当前仓库的 `sample/orders_demo.csv` 只用于启动页面和测试指标函数，不代表正式分析结论。

## 生成分析表

把 Olist 压缩包解压到 `data/raw/` 后，在项目目录执行

```powershell
python scripts/build_olist_orders.py
```

脚本会把订单、客户、支付和评价表合并成 `data/processed/orders.csv`。该文件由脚本生成，也不会提交到 GitHub。

如需卖家绩效分析，再执行 `python scripts/build_seller_metrics.py`，生成 `data/processed/seller_metrics.csv`。

如需品类表现分析，再执行 `python scripts/build_category_metrics.py`，生成 `data/processed/category_metrics.csv`。
