# 企业经营数据智能体

这是一个面向 ABI 人工智能与商业创新方向的个人项目。项目用 Python 分析公开电商数据，帮助管理者查看经营指标、发现异常，并把结论和数据依据放在同一个页面里。

## 当前阶段

第 1 天最低版本已经包含以下内容

- 可运行的 Streamlit 页面
- 一组可追溯的经营指标函数
- 用于启动和测试的示例订单数据
- 公开 Olist 数据的下载说明
- 后续 14 天和 21 天的交付路线
- 实习投递材料包，包含三种岗位版本和投递安排

## 为什么做这个项目

ABI 方向需要把技术能力放进企业管理场景。这个项目把问题限定在经营管理和内部决策支持，重点展示数据清洗、指标定义、分析流程、AI 协作边界和结果评测。

## 快速启动

在项目目录执行

```powershell
python -m pip install -r requirements.txt
streamlit run app.py
```

浏览器打开 Streamlit 显示的本地地址即可。

Windows 用户也可以双击或在 PowerShell 执行 `./start_app.ps1`。

安装开发依赖后，可以运行指标测试

```powershell
python -m pip install -r requirements-dev.txt
pytest -q
```

## 项目结构

```text
enterprise_ops_ai/
├─ app.py
├─ requirements.txt
├─ README.md
├─ data/
│  ├─ sample/orders_demo.csv
│  └─ README.md
├─ docs/
│  ├─ abi_interview_story.md
│  ├─ category_operations.md
│  ├─ data_dictionary.md
│  ├─ demo_script.md
│  ├─ video_shot_list.md
│  ├─ video_recording_guide.md
│  ├─ screenshot_checklist.md
│  ├─ interview_questions.md
│  ├─ metric_dictionary.md
│  ├─ mock_interview_rubric.md
│  ├─ prd.md
│  ├─ resume_versions.md
│  ├─ internship_application_pack.md
│  ├─ one_page_resume_template.md
│  ├─ retention_assumptions.md
│  └─ seller_operations.md
├─ eval/
│  └─ cases.csv
├─ reports/
│  ├─ acceptance.md
│  ├─ final_checklist.md
│  ├─ day1_data_profile.md
│  └─ eval_baseline.md
├─ scripts/
│  ├─ build_olist_orders.py
│  ├─ build_category_metrics.py
│  ├─ build_seller_metrics.py
│  ├─ create_sample_data.py
│  ├─ download_olist.py
│  ├─ generate_summary_report.py
│  ├─ profile_olist.py
│  └─ run_eval.py
└─ src/
   ├─ __init__.py
   ├─ data_loader.py
   ├─ knowledge_base.py
   ├─ category_ops.py
   ├─ data_quality.py
   ├─ filters.py
   ├─ metrics.py
   ├─ operations.py
   ├─ retention.py
   └─ seller_ops.py
```

## 数据说明

正式分析使用 Olist Brazilian E-Commerce 数据集。数据下载方式和许可说明写在 `data/README.md`。仓库只保留小型示例数据和处理脚本，不上传完整原始数据。

## 目前的边界

- 页面中的指标由 Python 函数计算
- 页面暂时不接入大模型，先用有限问题路由保证数据和指标可复现
- 复杂多智能体、模型微调、复杂知识图谱和因果 uplift 不在本项目范围内
- 后续会加入经营知识库、有限自然语言问答、客户留存分析和 20 个评测问题

## GitHub 参考

本项目优先借鉴成熟开源项目的边界和文档方式，不从零设计复杂框架。

- [LangGraph](https://github.com/langchain-ai/langgraph) 用于后续有限流程编排参考
- [Business Brain AI](https://github.com/gehad3sam/business-brain-ai) 用于商业问答产品结构参考
- [Metabase](https://github.com/metabase/metabase) 用于指标看板和数据探索参考
- [OpenAI Evals](https://github.com/openai/evals) 用于评测用例组织参考
- [Evidently](https://github.com/evidentlyai/evidently) 用于后续质量评测参考

## Olist 数据准备

公开数据下载后解压到 `data/raw/`，再执行 `python scripts/build_olist_orders.py` 生成分析表。正式页面接入分析表前，会先运行指标检查并记录数据行数、日期范围和缺失情况。

运行 `python scripts/profile_olist.py` 可以重新生成关键数据质量检查结果。

运行 `python scripts/run_eval.py` 可以执行 20 个自然语言问题的基线评测，并生成 `reports/eval_baseline.md`。

运行 `python scripts/generate_summary_report.py` 可以生成当前数据的项目结果摘要。

## 个人贡献

本项目由一人完成。个人负责问题定义、数据处理、指标设计、页面实现、评测和项目表达。

## 实习投递材料

- [实习投递材料包](docs/internship_application_pack.md)
- [一页简历模板](docs/one_page_resume_template.md)
