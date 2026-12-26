from pathlib import Path


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "data" / "sample" / "orders_demo.csv"
    if not path.exists():
        raise FileNotFoundError(f"示例数据不存在：{path}")
    print(f"示例数据已就绪：{path}")
