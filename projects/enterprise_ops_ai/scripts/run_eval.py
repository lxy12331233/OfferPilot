import csv
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.data_loader import load_olist_orders
from src.question_router import answer_question


CASES = ROOT / "eval" / "cases.csv"
REPORT = ROOT / "reports" / "eval_baseline.md"


def run_eval() -> tuple[int, int, list[dict[str, str]]]:
    orders = load_olist_orders()
    results: list[dict[str, str]] = []
    with CASES.open(encoding="utf-8-sig", newline="") as file:
        for case in csv.DictReader(file):
            started = time.perf_counter()
            response = answer_question(case["question"], orders)
            runtime_ms = (time.perf_counter() - started) * 1000
            passed = response["category"] == case["expected_category"]
            evidence_present = bool(response["evidence"].strip())
            refusal_correct = ("拒答" in case["expected_behavior"]) == ("拒答" in response["evidence"])
            results.append(
                {
                    **case,
                    "actual_category": response["category"],
                    "passed": "是" if passed else "否",
                    "evidence_present": "是" if evidence_present else "否",
                    "refusal_correct": "是" if refusal_correct else "否",
                    "runtime_ms": f"{runtime_ms:.2f}",
                    "answer": response["answer"],
                    "evidence": response["evidence"],
                }
            )
    passed_count = sum(result["passed"] == "是" for result in results)
    return passed_count, len(results), results


def write_report(passed_count: int, total: int, results: list[dict[str, str]]) -> None:
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# 自然语言入口基线评测",
        "",
        f"通过 {passed_count}/{total}，准确率 {passed_count / total:.1%}。",
        f"证据覆盖率 {sum(result['evidence_present'] == '是' for result in results) / total:.1%}。",
        f"拒答边界通过率 {sum(result['refusal_correct'] == '是' for result in results) / total:.1%}。",
        f"平均响应耗时 {sum(float(result['runtime_ms']) for result in results) / total:.2f} ms。",
        "",
        "这份评测只检查问题分类和回答边界。核心数字仍由 Python 指标函数计算，不能把分类通过率等同于业务正确率。",
        "",
        "| 编号 | 问题 | 预期分类 | 实际分类 | 通过 | 证据 | 拒答边界 | 耗时 ms |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    lines.extend(
        f"| {result['id']} | {result['question']} | {result['expected_category']} | {result['actual_category']} | {result['passed']} | {result['evidence_present']} | {result['refusal_correct']} | {result['runtime_ms']} |"
        for result in results
    )
    lines.extend(["", "## 回答记录", ""])
    for result in results:
        lines.extend(
            [
                f"### {result['id']} {result['question']}",
                "",
                f"回答：{result['answer']}",
                "",
                f"证据：{result['evidence']}",
                "",
            ]
        )
    REPORT.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    passed, total, results = run_eval()
    write_report(passed, total, results)
    print(f"通过 {passed}/{total}，准确率 {passed / total:.1%}")
