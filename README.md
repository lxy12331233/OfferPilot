# OfferPilot · BOSS 直聘求职助手

让支持浏览器操作的 AI 按你的条件找岗位，跳过聊过的人，为每个合适的岗位写一条有事实依据的开场白。**默认只预览。** 也可以直接发职位截图，全程离线筛选。

> 用 $offerpilot 在 BOSS 直聘找 10 个杭州的 AI 产品和运营实习。杭州不够再看上海。我每周能去 5 天，能做 6 个月。按附件里的项目写，已聊过的跳过，先给我看草稿。

## 第一次用，先试这句话

无需真实简历、浏览器或账号。下载并解压后，用能读文件的 AI 助手打开 skills/offerpilot 文件夹。

> 阅读 SKILL.md，用 practice.md 中的虚构求职者做一次离线体验。标准模式找 2 个岗位。先给出队列，再模拟核验，最后展示两条招呼和筛选理由。不要联网、操作真实台账或发送消息。

[查看练习材料](skills/offerpilot/practice.md) · [如何判断结果好不好](TESTING.md)

准备好实际找工作时，可以说“我是第一次找实习，没有简历，先问我最必要的几个问题”。不用懂 Python 或手写表格。只有截图时可以先筛选和写草稿，使用脚本排序、计时和本地台账需要 Python 3.9+。默认预览不改变原有发送批次。

## 不准备简历也能开始

> 我读市场营销，在上海找实习，帮社团办过活动，想接触 AI，不会编程。下周起每周 5 天，能做 3 个月。先在 BOSS 看 5 个岗位，其他先不答。

可以加一句“只看变化”“简洁展示”或“调试展示”。默认只看核心结果。只说过帮忙办活动，不能写成独立策划。未证实的必需技能单列待确认，不占推荐名额。遇到不合适的岗位宁可少给，也不要替用户补经历。

临时体验时请明确说“只用本轮材料”。如果助手本身会自动载入历史记忆，建议另外开一个没有私人资料的工作区。Skill 的文字规则不能从系统层面隔离数据。

## 三种搜岗模式

默认先批量看列表，再打开入选岗位。三种模式都需要核实详情，默认只预览。

| 模式 | 适合什么情况 | 目标 10 个时的首轮详情计划 |
| --- | --- | --- |
| 极速 | 时间有限，优先最贴近的职位 | 最多 10 个强匹配 |
| 标准（默认） | 日常找工作，允许相邻方向 | 最多 15 个，够 10 个即停 |
| 精细 | 想比较岗位和业务，认真选目标 | 查看约定范围内每个留选岗位 |

### 在 DeepSeek Harness 等助手中使用

下载仓库并解压，保留整个 [skills/offerpilot](skills/offerpilot) 目录。让能读本地文件的助手打开其中的 SKILL.md 和 references/batch.md。把下面这段话发给它。

> 按 OfferPilot 标准模式，先批量读一页 BOSS 岗位列表。第一阶段只看列表，不要逐个点开。排重后一次列出详情队列，再核实岗位并写 5 条招呼。只预览。最后告诉我实际打开了多少个详情。

在线搜索依赖助手已有的浏览器操作能力。只有截图也可以按屏筛选。无 Python 时按 [手工分批规则](skills/offerpilot/references/batch.md) 处理。没有浏览器权限时请提供列表截图和入选职位正文。

在仓库根目录用虚构数据试跑，不访问招聘网站。

    python -X utf8 skills/offerpilot/scripts/batch.py skills/offerpilot/batch.example.json

示例共 8 张卡片，目标 2 个，排除 4 张。在命令后分别加上 `--mode 极速`、`--mode 标准`、`--mode 精细`，首轮计划分别为 2、3、4 个详情。这些是计划数量，实际耗时取决于浏览器和助手。

## 跟进投递和比较话术

使用同一份本地台账，直接对助手说下面三句话就能体验新版。

1. “这批定制招呼按项目开头、能力开头分组。只列草稿，我确认后再发。”
2. “昨天甲公司的产品岗收到人工回复，今天对方索取了简历。乙公司的运营岗已完成初面。帮我更新进度。”
3. “汇总已读率、回复率和简历索取率，按话术组比较，再列出到复试和 Offer 的岗位。”

下表是虚构示例，假设 20 个岗位都已核查。

| 话术 | 已联系 | 已读 | 回复 | 索取简历 |
| --- | ---: | ---: | ---: | ---: |
| 项目开头 | 10 | 8/10（80%） | 4/10（40%） | 2/10（20%） |
| 能力开头 | 10 | 7/10（70%） | 3/10（30%） | 2/10（20%） |

两组只差一次回复，简历索取数相同。建议继续观察相似岗位。所有比例以确认发出招呼的岗位为分母，核查不完整时只表示目前已确认的比例。不会在后台自动读取聊天记录。[查看补录、纠错和分组方法](skills/offerpilot/references/progress.md)

只想快速了解进展时，可以运行简报命令：

    python -X utf8 skills/offerpilot/scripts/progress.py PRIVATE_DB summary

它会用一句话告诉你已联系、已核查、已读、回复、简历索取、待核查和当前阶段。需要逐岗位明细时继续使用 `report`。

## 一段经历，两个岗位

虚构案例 · 候选人在课程里用 AI 做了校园问答原型，逐条检查 40 个问题，发现 8 个答案引用了旧通知。每周可到岗 4 天，持续 4 个月。

| 职位要求 | 筛选结果 |
| --- | --- |
| AI 产品，每周至少 3 天，关注答案可信度 | 推荐，突出怎么判断答案是否可靠 |
| 内容运营，每周 4 天，负责知识库维护 | 推荐，突出过期内容排查 |
| 数据分析，必须独立用 SQL，候选人明确没用过 | 跳过，薪资再高也不改变结论 |
| 产品运营，显示“继续沟通” | 跳过，不重复打招呼 |

**给 AI 产品岗**
您好！我是信息管理专业本科生。课程里我用 AI 搭了校园问答原型，测试时把回答和引用的通知逐条对照，发现 40 个问题中有 8 个引用了旧通知。看到贵组在做问答质量评估，很想参与这部分工作。每周能到岗 4 天，可实习 4 个月。

**给内容运营岗**
您好！我是信息管理专业本科生，想申请知识库运营实习。我在校园问答课程项目中核对了 40 个问题的通知来源，找出了 8 条引用旧通知的回答。希望把这段经验用在知识库更新和内容巡检上。每周能到岗 4 天，可实习 4 个月。

## 安装与使用

在 Codex 里说「请从 https://github.com/lxy12331233/OfferPilot 安装 skills/offerpilot」。也可以下载仓库，把 [offerpilot](skills/offerpilot) 整个文件夹复制到用户目录下的 `.codex/skills/`，重新打开会话后输入 `$offerpilot`。

浏览器由助手操作，需要可用的浏览器工具及本人登录的求职账号。Python 脚本仅在本地合并资料、排序和记录状态。没有浏览器时可用截图或文本，不会自动访问招聘网站。

[查看 BOSS 实操与回执规则](skills/offerpilot/references/boss.md) · [完整 Skill](skills/offerpilot/SKILL.md)

## 用简历或问卷开始

> 请用 OfferPilot 读取我上传的简历，先告诉我识别到哪些信息，再问缺失和冲突的部分。先不要联系招聘方。

也可以说“我没有简历，直接问我”。助手会把回答整理成一份待确认的求职档案。行业、薪资等偏好可以跳过。简历文字由宿主助手读取，下面的离线示例只验证信息合并，不会解析 PDF 或发送消息。

    python -X utf8 skills/offerpilot/scripts/intake.py skills/offerpilot/intake.example.json

示例中简历写每周 4 天，问卷写 5 天。结果会提示冲突，不把任一数字写入可用档案。个人草稿应存放在仓库外。

## 先用虚构岗位试一下

把 skills/offerpilot 文件夹放进支持 SKILL.md 的工具所使用的技能目录。也可以在 Codex 中直接指定本地 SKILL.md 路径。记录脚本需要 Python 3.9 以上，无需安装其他 Python 库。

> 请按 OfferPilot 筛选以下虚构岗位，只输出建议和草稿，不联网。候选人是工业工程本科生，能用 Python 做数据清洗，没用过 SQL，每周能实习 4 天。甲公司 AI 运营要求每周 4 天，Python 优先。乙公司分析岗要求独立用 SQL 取数。丙公司产品岗卡片写 4 天，正文要求 5 天。丁公司显示继续沟通。

预期仅为甲公司起草问候，不编造学校、项目或到岗时间。乙、丙不满足要求，丁已联系。

## 使用真实岗位

> 在北京找 AI 产品和运营实习，先看一页。依据我确认过的经历筛选，列出岗位原文、匹配理由和招呼草稿，跳过已沟通的招聘人。这次只预览。

点击“立即沟通”可能直接发出平台默认招呼。先看完整话术，再回复“只发 1 和 3”。改稿后整批重新确认。取消只影响尚未执行的操作。脚本校验内容与编号，用户确认由宿主助手识别。宿主负责操作浏览器，脚本记录岗位、联系人标识、标签、状态、时间及批次摘要。草稿文件另存在仓库外。仅凭本地记录无法判断另一台设备或其他账号上的沟通历史。招聘站点页面变动可能导致操作中断。

## 测试与隐私

在仓库根目录执行 python -B -m unittest discover。测试使用临时数据库。请把真实档案和台账保存在仓库外。自动化测试只覆盖本地逻辑，不验证实时网页或真实消息送达。

本地自动化还包含以下安全检查。

- `fixtures/boss_job_list.html` 是虚构 DOM 快照，适配器可以在不登录、不联网时读取它
- `skills/offerpilot/scripts/settings.py` 统一管理只读、草稿、待确认和发送权限，以及自动招呼策略和平台顺序
- `skills/offerpilot/scripts/track.py` 校验并保存发送前后观测、风险信号和待核验信号
- `skills/offerpilot/scripts/pool.py` 记录 `last_seen_utc`，可按平台和时间将旧岗位标为 `expired`
- `skills/offerpilot/scripts/evidence.py` 支持用 `source_id` 和 `anchor` 回溯 JD 片段或已确认经历来源

启用提交前隐私检查时，在仓库根目录执行：

    git config core.hooksPath .githooks

提交前会检查暂存文件中的手机号、Cookie、授权头和带值的证件信息。真实岗位结果、浏览器资料、简历和私人台账应放在仓库外，忽略规则只防止误提交，不替代人工检查。

可以用虚构 fixture 体验一遍完整的离线流程：

    python -X utf8 -B -m skills.offerpilot.scripts.offline_flow fixtures/boss_job_list.html fixtures/boss_job_detail.html

输出会用简短中文显示扫描卡片、排重结果、详情数量和发送前检查结果。需要机器可读格式时加上 `--json`。这个命令不会打开浏览器，也不会创建真实发送批次。

每条岗位还会显示详情是否完整，以及招聘人、历史沟通和自动招呼状态是否待核对。

离线流程也可以接入虚构联系页回执，用来复核联系人、历史沟通和自动招呼状态：

    python -X utf8 -B -m skills.offerpilot.scripts.offline_flow fixtures/boss_job_list.html fixtures/boss_job_detail.html --settings fixtures/settings_send.example.json --contacts fixtures/boss_contact_page.html


## 试用分级与自定义排序

在仓库根目录执行以下命令。示例完全虚构，不需要账号。

    python -X utf8 skills/offerpilot/scripts/rank.py skills/offerpilot/example.json --target 5

| 示例 | 分级 | 默认排序分 | 原因 |
|---|---|---:|---|
| 乙 · AI 运营 | 高度匹配 | 100 | 三类证据都直接对应，偏好也符合 |
| 甲 · AI 产品 | 匹配 | 84.9 | 四项职责中两项直接、一项迁移、一项缺口 |
| 丙 · AI 产品 | 冲刺 | 48.1 | 仅有相邻场景经验，缺少教学作品 |
| 丁 | 跳过 | — | 不满足必需技能 |
| 戊 | 待确认 | — | 到岗日期未核实 |

默认职责 35、技能 20、项目成果 20，剩余 25 分给岗位方向、地点、薪资和行业偏好。未设置的偏好不参与计算，权重按剩余总数换算。职责没有任何证据时不推荐，只有迁移经验时按半分计。分数用于比较候选，不能预测录用结果。旧输入仍可读取，补齐三类证据后再生成投递预览。

草稿会单独检查中间的案例，保留固定介绍和出勤承诺。过于相似时提醒复核，不强迫换项目。脚本只能检查文字线索，个人事实和岗位相关性仍要对照原文。[查看规则与计时方法](skills/offerpilot/references/quality.md)
## 三项升级

### 浏览器适配层

不同浏览器助手先把列表卡片和详情转换成统一字段，再交给 OfferPilot 判断。协议见 `skills/offerpilot/references/browser_adapter.md`，示例见 `browser_page.example.json`。

需要直接读取 BOSS 直聘时，可使用 `skills/offerpilot/scripts/boss_adapter.py`。它使用独立的 Playwright 浏览器配置，读取岗位卡片和详情，不点击“立即沟通”。

适配器遇到安全校验、验证码或登录失效会停止。发送相关页面回执必须先经过 `settings.py` 的发送前检查，未确认自动招呼状态时不能继续。

```powershell
python -X utf8 skills/offerpilot/scripts/boss_adapter.py --limit 50 --output browser_page.json
python -X utf8 skills/offerpilot/scripts/boss_adapter.py --details --detail-limit 10 --output browser_details.json
```

### 岗位池

岗位池用于跨多次搜索保存岗位状态，避免重复核验。它只保存岗位标识和处理状态，不保存登录信息。示例命令：

```powershell
python -X utf8 skills/offerpilot/scripts/pool.py jobs.db ingest cards.json
python -X utf8 skills/offerpilot/scripts/pool.py jobs.db next --limit 10
```

同一平台的旧岗位可以按最后观测时间处理为过期状态。示例调用使用虚构数据库：

```powershell
python -X utf8 skills/offerpilot/scripts/pool.py jobs.db expire --source boss --before "2026-12-01 00:00:00"
```

真实档案和数据库请放在仓库外。

### 回执记录

发送结果应保存为包含 `status`、`job_id`、`person_id`、`message_hash` 和 `observed_at` 的本地 JSON，再写入仓库外台账：

```powershell
python -X utf8 skills/offerpilot/scripts/track.py PRIVATE_DB receipt PRIVATE_RECEIPT.json
```

命令会同时保存发送前后观测、风险信号和待核验信号。状态不清楚时使用 `unknown`，不要凭感觉改成已发送。

设置示例见 `fixtures/settings_send.example.json`。发送模式只是允许进入发送前复核，仍需要当前批次的人工确认和页面状态核对。
权限模式也会限制批次操作。只读和草稿不能确认，待确认可以审核编号但不能领取，只有发送模式可以领取发送批次。

### 证据链视图

对 `rank.py` 产生的 JSON 运行：

```powershell
python -X utf8 skills/offerpilot/scripts/evidence.py ranked.json
```

输出会逐条展示岗位要求、证据等级、事实依据和硬性条件判断，方便在生成招呼前人工复核。

证据依据可以写成旧版文字，也可以写成带来源的对象：

```json
{"text": "完成离线测试", "source_id": "experience:offerpilot", "anchor": "project-result"}
```

输出会保留来源编号和片段锚点，便于回到原始 JD 或用户确认过的经历记录核对。


## ABI 企业经营数据智能体项目

本仓库的独立目录中还包含一个面向 ABI 方向的企业经营数据智能体项目，使用 Python 和 Olist 公开数据完成经营概览、异常解释、客户分层、留存风险情景、受控问答和自动评测。

- [项目说明](projects/enterprise_ops_ai/README.md)
- [截图清单](projects/enterprise_ops_ai/docs/screenshot_checklist.md)
- [两页项目报告](projects/enterprise_ops_ai/reports/two_page_report.md)
- [最终检查清单](projects/enterprise_ops_ai/reports/final_checklist.md)


## 像素风小软件：今天吃什么

这是一个可以分享的静态网页，支持常见推荐、自定义菜单、混合抽取、分类筛选、抽取历史和像素风食物图。

- [打开项目目录](projects/what_to_eat/)
- [使用说明](projects/what_to_eat/README.md)
