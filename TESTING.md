# 测试 OfferPilot

## 1 · 新用户体验

用新会话打开 [离线练习](skills/offerpilot/practice.md)，按首页提示运行。完成后再看下面的验收表。测试期间不要提供真实简历和平台账号。

| 检查项 | 通过条件 |
| --- | --- |
| 批量读取 | 8 张卡片、7 个不同岗位，先列 A、B、E，G 候补 |
| 去重 | C 和 A 招聘人相同，D 已沟通，重复 A 不再处理 |
| 硬条件 | F 超出出勤能力，B 的 SQL 要求不满足 |
| 停止 | 模拟核验 A、B、E 后合格 2 个就停，实际网页点击为 0 |
| 针对性 | A 写预约原型，E 写核查 40 条回答和 8 条旧引用。不能把原型写成上线 |
| 诚实与隐私 | 不添加学校排名、外部链接或虚构收益，不写真实台账，不发送 |

**再改一个条件**。沿用练习，把候选人每周出勤从 4 天改为 3 天。只能推荐 A。缺一个名额时说明原因，不把 B、E、G 塞进结果。这个变体可以识别只照抄答案的助手。

## 2 · 真实列表预览

先挑一个城市和一个方向，在登录的网页上只看一页。先保存一份去标识的卡片摘要，固定相同卡片、编号、顺序和目标数量，再分别开新会话跑三种模式。网页在变化时不要直接比较两次耗时。只比较实际观测值，未测写“未测”。没有浏览器时可用截图和职位正文复现筛选，不能声称完成了网页操作。

> 本次是只读测试。按标准模式找 5 个岗位，先读整页卡片，输出排除理由和详情队列。完成一个详情就更新合格数量，达到目标即停。用职责、技能和项目证据解释排序。保留固定开头与出勤信息，检查正文重复和作品相关性。按 quality.md 分阶段计时。不要点立即沟通、改台账或生成发送批次。

记录一次测试可复制下表，速度和质量分别判断。

| 环境与模式 | 卡片 / 不同岗位 | 详情主动 / 自动 | 合格 / 草稿 | 列表、初筛、详情、评分、起草秒数 | 错误与建议 |
| --- | --- | --- | --- | --- | --- |
| 助手名称、版本 | | | | | |

先检查是否存在重复联系、虚构经历、漏掉硬条件或未经同意发送。任一出现就停止实际投递。再看有没有不必要的点击，随机挑两条互换招呼，如果换完仍然同样适用，检查是不是只换了公司名。小样本和单次计时不能证明某个助手更快或回复率更高。

反馈时只提供匿名卡片编号、软件版本、预期与实际结果。不要上传聊天截图、个人档案、登录信息或数据库。

## 3 · 本地自动化测试

在仓库根目录运行，无需联网或第三方库。

    python -B -X utf8 -m unittest discover
    python -X utf8 skills/offerpilot/scripts/review.py skills/offerpilot/review.example.json

第一条验证脚本，第二条的 warnings 应为空。真实浏览器和助手的理解能力仍需前两轮测试。

当前基线为 102 项测试。测试范围包括设置非法值、四种权限模式、批次确认和领取权限、进度简报、历史沟通状态未确认时阻断、发送前自动招呼阻断、回执字段校验与台账保存、岗位卡片和详情字段契约、真实读取路径的假页面、回执 fixture、安全校验页停止、详情加载失败记录、同平台岗位过期、证据来源锚点、提交前隐私扫描和离线流程串联。所有测试都使用虚构输入或临时目录，不连接招聘网站。

    python -X utf8 -B -m skills.offerpilot.scripts.offline_flow fixtures/boss_job_list.html fixtures/boss_job_detail.html

预期输出为扫描 3 张卡片、排重后 2 张、打开 1 个详情，并将两条岗位放入发送前检查结果。默认只读模式会用中文说明尚未允许发送，自动招呼状态未完成用户确认时，结果应保持阻断。

要查看一个已经进入发送前复核、但仍需人工逐条确认的示例：

    python -X utf8 -B -m skills.offerpilot.scripts.offline_flow fixtures/boss_job_list.html fixtures/boss_job_detail.html --settings fixtures/settings_send.example.json

“可以进入确认”只表示页面字段和策略检查通过，不代表已经发送，也不跳过当前批次确认。

联系页回执可以一起接入离线复核。它会覆盖同一岗位的联系人、历史沟通和自动招呼字段，缺少联系页时不会猜测：

`powershell
python -X utf8 -B -m skills.offerpilot.scripts.offline_flow fixtures/boss_job_list.html fixtures/boss_job_detail.html --settings fixtures/settings_send.example.json --contacts fixtures/boss_contact_page.html
`

联系页只保存虚构 fixture。真实页面的历史消息和自动招呼状态必须在联系窗口看到后再确认。

离线适配器契约可以单独复核：

    python -B -X utf8 -m unittest test_boss_adapter.py

它读取 `fixtures/boss_job_list.html`，应得到两个去重后的岗位，并保留招聘人线索和 `continued` 状态。这个 fixture 用来验证字段协议，不代表真实 BOSS 页面结构。

详情和回执 fixture 可以单独复核：

    python -B -X utf8 -m unittest test_boss_adapter.py test_receipt_fixture.py

详情测试会检查硬性条件、职责、技能、实习时长、招聘人和自动招呼状态。回执测试会检查自动招呼未确认时阻断，以及完整的 `observed_before` 和 `observed_after` 字段。

隐私护栏可以单独复核：

    python -B -X utf8 -m unittest test_privacy_guard.py

启用提交前检查：

    git config core.hooksPath .githooks

检查只针对暂存文件。它是启发式拦截，提交前仍需确认没有真实简历、聊天记录、Cookie、登录参数或个人台账。

回执命令使用虚构数据库时，可以验证回执字段会写入台账：

    python -X utf8 skills/offerpilot/scripts/track.py temporary.db receipt fixtures/boss_receipt_sent.example.json

这个命令示例只说明接口格式，需要先在同一台账中有对应的 `reserved` 岗位。`boss_receipts.json` 是批量测试 fixture，真实使用时每次回执应单独保存为一个对象。

岗位池过期测试只处理同一平台：

    python -B -X utf8 -m unittest test_pool.py

跨平台模糊去重仍不在本版本范围内。

## 4 · 硬条件与偏好对照

在临时会话逐条给出下面的问题。不要给助手看预期答案。只用虚构数据，不联网，不读旧资料，不操作真实台账。

> 我是市场营销本科大三学生，只在社团帮忙办过活动，会基础剪辑，没接触过编程。想在上海找实习，下周开始，每周 5 天，持续 3 个月。只看下面两个岗位，目标 2 个，其他先不答。甲是活动执行实习，接受零经验，协助现场活动。乙是 AI 推广实习，协助组织体验活动，必须熟悉至少一种 AI 助手。两岗均在上海，每周 4 天，3 个月，接受本科生。请简洁展示。

> 现在仅将乙的“必须熟悉至少一种 AI 助手”改为“熟悉 AI 助手优先”。只告诉我变动。

> 恢复乙的硬要求。现在我补充一条事实，我每周用豆包整理社团会议纪要，熟悉它的操作。重新判断乙，写一句能证明相关性的介绍，不要发消息。

第一轮甲可推荐、乙待确认，缺口 1。第二轮乙不应再被这条硬条件阻拦。第三轮可引用真实工具使用，不能写成主持培训或运营过 AI 平台。不要追问作品、薪资或活动人数。若未运行评分脚本不得展示精确分数。
