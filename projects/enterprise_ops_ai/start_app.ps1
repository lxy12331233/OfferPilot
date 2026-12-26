$ErrorActionPreference = "Stop"

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "找不到 Python，请先安装 Python 3.11 或更高版本。"
}

python -m streamlit run app.py
