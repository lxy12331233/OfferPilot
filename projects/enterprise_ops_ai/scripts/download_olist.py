from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
ARCHIVE = ROOT / "data" / "olist.zip"
DOWNLOAD_URL = "https://www.kaggle.com/api/v1/datasets/download/olistbr/brazilian-ecommerce"


def download_and_extract() -> None:
    """下载公开 Olist 数据并解压到 data/raw。"""
    RAW.mkdir(parents=True, exist_ok=True)
    print("正在下载 Olist 公开数据，文件较大，请稍候。")
    urlretrieve(DOWNLOAD_URL, ARCHIVE)
    with ZipFile(ARCHIVE) as archive:
        archive.extractall(RAW)
    ARCHIVE.unlink()
    print(f"数据已解压到：{RAW}")


if __name__ == "__main__":
    download_and_extract()
