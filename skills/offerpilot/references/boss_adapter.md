# 可运行的 BOSS 直聘适配器

`boss_adapter.py` 使用 Playwright 读取用户已登录的浏览器配置，输出 OfferPilot 的统一岗位 JSON。脚本只读取岗位，不点击“立即沟通”，也不会保存账号密码。

## 安装

```powershell
python -m pip install playwright
python -m playwright install chromium
```

## 读取岗位卡片

```powershell
python -X utf8 skills/offerpilot/scripts/boss_adapter.py --limit 50 --output browser_page.json
```

首次运行会打开独立的 OfferPilot 浏览器配置目录。请在这个窗口里手动登录 BOSS 直聘，再重新运行读取命令。

## 读取详情

```powershell
python -X utf8 skills/offerpilot/scripts/boss_adapter.py --details --detail-limit 10 --output browser_details.json
```

详情只会打开脚本选出的岗位，失败会记录 `load_failed`。发送动作仍由用户确认后的半自动流程执行。

## 页面变化

BOSS 页面结构变化时，优先修改 `CARD_SELECTORS`，然后用本地 HTML 或测试页面验证字段提取。不要把登录信息、Cookie 或个人简历放进仓库。
