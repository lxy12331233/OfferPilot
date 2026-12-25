# 浏览器适配协议

OfferPilot 把浏览器操作分成“读取”和“执行”两层。助手可以使用 BOSS 直聘、实习僧或企业官网，只要把页面信息转换成统一字段。

## 列表阶段

一次读取当前页可见的所有岗位卡片，输出 JSON 数组。不要从第一张卡片开始逐个打开详情。

每张卡片至少包含 `job_id`、`company`、`title`、`city`、`salary`、`attendance`、`status`、`person_hint` 和 `url`。看不到的字段填空字符串，不要猜。

`status` 只允许 `new`、`continued`、`contacted`、`closed` 或 `unknown`。出现“继续沟通”、历史消息或同一招聘人的稳定标识时，在列表阶段排除。

## 详情阶段

根据 OfferPilot 生成的详情队列，依次打开岗位。每个详情返回 `required`、`responsibilities`、`skills`、`duration` 和 `raw_text`。`required` 必须逐字摘录硬性条件，无法确定时放入 `unknown`。

适配器也应尽量返回 `person_id`、`person_name`、`history`、`continued`、`auto_greeting_enabled`、`auto_greeting_confirmed` 和 `page_status`。这些字段只能来自当前可见页面，无法确认时使用空值或 `null`，不能猜测。仓库中的 `fixtures/boss_job_detail.html` 展示了离线契约格式。

每个岗位只能打开一次。页面加载失败记录 `load_failed`，不要自动重复点击。

## 发送阶段

浏览器适配层只负责执行已经确认的批次。发送前重新核对岗位编号、招聘人、页面状态和完整话术。页面出现旧消息、身份不一致、验证码或自动问候时立即停止。

执行结果必须包含 `status`、`job_id`、`person_id`、`message_hash` 和 `observed_at`。允许的状态有 `sent`、`default_only`、`blocked`、`failed` 和 `unknown`。

回执可以增加 `observed_before`、`observed_after`、`risk` 和 `verify`。`fixtures/boss_receipts.json` 覆盖自动招呼状态未确认时的阻断，以及无风险虚构页面的正常回执。fixture 只验证本地字段和阻断逻辑，不代表真实平台状态。

## 助手回报

每轮回报四个数字。读取了多少卡片、排重后剩多少、打开了多少详情、最终合格多少。没有实际读取或打开的内容，不得填写为已完成。
