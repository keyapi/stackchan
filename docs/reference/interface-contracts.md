---
okf: v0.1
type: Reference
title: P0 家庭助理接口契约 v0
description: 语音入口、可信授权、记录、异步任务和播报的设计契约；含 Hermes 官方接口候选映射。
timestamp: 2026-12-07
---

# P0 家庭助理接口契约 v0

本页定义以后要实现的家庭服务，不表示这些 URL 现在存在。字段定义见 [JSON Schema](../../contracts/family-assistant-v0.schema.json)，正反例见[合成场景](../../tests/fixtures/p0/scenarios.json)。Schema 约束消息形状；持久化、授权、幂等与时间窗口是运行时义务，不能因 JSON 合法就宣称已经满足。

## 信任边界

`TurnInput` 是不可信的文字／ASR 输入，不能含 `role`、`owner_id`、`capabilities`、工具清单或模型配置。连接凭据只认证设备，不能认证说话者。家庭网关从已认证的私密界面及请求级确认生成 `TrustedContext`；它在内部通道传递，**不接受客户端提交同名对象**。guest 的 principal 为 null，最多只有 `public.ask`。

语音模型提出操作，家庭服务决定能否执行。服务端按可信主体构造 ACL，不接受模型指定任意成员、profile、工作路径或数据库过滤条件。`input_refs` 和 `storage_ref` 是服务端受控资源 ID，解析前逐项授权，不是文件路径或可转发 URL。初版所有私人内容通过私密界面交付，公开语音只承载公共答案和中性状态。

设计接口统一使用 UTF-8 JSON、HTTPS（设备到小智的现有局域网 WebSocket 另论），时间统一 RFC3339 UTC `Z`，业务日期按 Asia/Shanghai 解释。ID 是不可预测的服务端标识，不当作访问凭证；示例中的短 ID 仅供阅读。限长按字符计，实施时另设 HTTP 字节上限；P0 不开放端口。

## 家庭服务接口

下列 HTTP 状态与领域消息是 v0 的实现约定；查询返回的内容还必须经过当前 ACL 校验。JSON Schema 提供核心领域模型，不是完整 OpenAPI，也不生成服务端。

| 接口（设计） | 输入与可信上下文 | 成功／失败约定 |
| --- | --- | --- |
| `POST /v0/turns` | `TurnInput`；网关提供 `TrustedContext` | 200 `TurnOutput`，可回答／澄清／拒绝／不可用；非已授权私人请求不得读库 |
| `POST /v0/approval-decisions` | 已认证私密会话 + `ApprovalDecision`；服务端保有 `ApprovalBinding` | 200 登记决定，不提前消费业务执行权；相同决定可幂等返回，改决定／过期／会话不符为409；缺身份401，无授权403 |
| `POST /v0/memory-events` | `MemoryWrite` + 对应一次性确认 | 201 返回 `request_id,event_id,persisted:true,transcript_status`；相同请求同内容返回原事件200；冲突409；存储不可用503 |
| `GET /v0/memory-events` | 私密会话、指定查询范围；服务器取授权交集 | 200 返回授权事件和来源；不返回未授权摘要、附件或数量；首版最多20条，分页游标同样绑定主体 |
| `POST /v0/jobs` | `JobSubmit` + 请求级确认 | 202 `JobReceipt`；同键同内容重放仍返回原任务；同键异内容409；持久化失败503，不能口头称受理成功 |
| `GET /v0/jobs/{id}` | 当前 `job.read` 能力与资源 ACL | 200 `JobView`；不存在和无权资源统一404 `not_found` |
| `POST /v0/jobs/{id}/cancel` | 当前 `job.cancel` 能力 + 绑定取消操作的确认 | 202 状态 `cancelling`，不等于已停止；已终态则返回现态，不再执行取消副作用 |
| `GET /v0/artifacts/{id}` | 私密会话 + 当前资源 ACL | 200 合法内容流与类型；无权／不存在均404；不回传原始磁盘位置 |
| `POST /internal/v0/job-events` | 受限 worker 连接 + `WorkerEvent` | 按 event_id 去重；当前领取代次才可写状态；过期代次409 `stale_lease`；不得接受任意公网回调 |

记录删除、修订、外部动作的完整 HTTP 形态留到 P3／P6，P0 固定其确认和权限不变量，不提前提供真实发布接口。`Error` 定义错误码与可重试标记，错误消息不复制原始私密输入或凭据。401、403与对资源统一404分别处理，不能通过直接查附件绕过服务。

## 确认、原文与回合语义

确认记录绑定 principal、request、设备／会话／session_epoch、operation、resource、内容 SHA256、policy_version、expires_at 和单次 nonce。nonce 在真实系统至少128位随机，示例不代表生产熵要求。确认依靠私密会话认证及防 CSRF／重放措施，不靠把 nonce 大声念出来。登记 approve 只改变决定状态；对应业务提交与“执行权已消费”的登记必须在同一事务，防止确认被消费但工作丢失。当前授权仍有效时，相同请求和相同内容的网络重试返回已有业务回执；把同一确认用于不同请求／内容则拒绝，不能产生第二次业务效果。

内容摘要定义为服务端生成的待确认业务字段快照：对象键递归按ASCII字典序排列，数组保留顺序，UTF-8、无多余空白、非ASCII字符不转义、不做Unicode归一化、不省略null；纳入操作目标、文本、范围、输入引用及日期，不纳入临时凭据。v0业务字段键限定ASCII，数字只允许整数，相当于 Python `json.dumps(snapshot, sort_keys=True, ensure_ascii=False, separators=(',', ':'))` 的字节约定。快照本身按需保存用于逐字段比对，不能仅凭客户端给出的 hash 通过校验。若以后引入浮点，先升级规范。Schema示例里的全零摘要仅作字段格式测试，不是任何示例内容的实际摘要。

`MemoryWrite` 的 subject 是记录主体，不是说话者；报告者从可信上下文取得。ASR 原文是待核对的转写假设，不是真实经历的证明。`pending_review` 可以持久化并确认“已保存待核对记录”，但不能产生 `memory_saved` 或已确认成长事实。`memory_saved` 要求条目确已提交且内容已核对；整理失败不影响原始层。身份未确认则不能写家庭记录。默认不保存原始录音。

公共答案的首次有意义播报目标 P95≤5秒；首个只读快问工具总预算2秒，无重试和搜索回退。接单接口目标1秒内返回持久化后的任务 ID；这些是未来验收目标，不是 P0 测量结果。private 输出禁止走 public_voice；`Notification` 的公开句仅允许 Schema 中两条固定中性提示。Schema 无法判断任意“public”文字是否实际泄密，运行时还需输出策略与场景测试。

## 家庭任务状态与恢复

正常路径为 `accepted → running → succeeded`；需要补充时 `needs_input`，授权继续后再执行；异常进入 `failed` 或 `recovery_required`。取消先进入 `cancelling`，确已停下才 `cancelled`。终态不能被重复或迟到事件重新打开。任务成功还要求成品满足 `Artifact` 契约、来源和版本可取，不以一句上游“completed”替代验收。

幂等键按可信 principal + 操作类别作用域保存，请求快照不一致即冲突。任务接单、确认消费和幂等记录要原子提交；结果与通知 outbox 要原子提交。worker 使用递增领取代次和租约续期，过期代次不可写入；同 event_id 的重复事件必须同内容，否则冲突。数据库租约解决本地竞争，不自动保证外部执行只有一次。

撤执行权时停止新输入／工具、协作取消或终止 worker，并隔离迟到结果；撤读取权时立即阻断任务、附件及播报，不能沿用投递队列里的旧授权。通知投递重试前检查有效期和当前权限，状态与任务分开保存。喇叭已播放而回执丢失时不能保证恰好一次，可去重并让用户在私密界面回看。

## Hermes 适配：固定公开候选，不探测 babu

来源是[固定提交中的官方 API 文档](https://github.com/NousResearch/hermes-agent/blob/9fde51f1e1fa4a4095cbb3fe376e5b927a007705/website/docs/user-guide/features/api-server.md)，版本与文件哈希在[基线锁](../../contracts/baseline.lock.json)。这是新核实的候选：无需依赖 Dashboard 私有路径。用户安装版本、是否启用 API、认证和隔离配置仍未知；不升级现有 Hermes 来强行匹配。

| 家庭执行器动作 | 官方候选接口 | 适配约定 |
| --- | --- | --- |
| 能力核对 | `GET /v1/capabilities` | 核对 auth 与 run_submission/run_status/run_stop 等能力和已声明路径，不靠 `/health` 推断可用 |
| 交付任务 | `POST /v1/runs` | Bearer 认证；服务器生成固定 `Idempotency-Key`；输入只含授权任务快照，使用全新任务环境／会话 |
| 观察状态 | `GET /v1/runs/{run_id}` | run_id 留在适配器映射表，家庭用户只能用家庭 job_id 查询 |
| 请求停止 | `POST /v1/runs/{run_id}/stop` | `stopping` 只映射 `cancelling`，等待实际停止；不当作撤销外部动作 |

该候选支持 run 幂等，但文档保留窗口为最后状态更新后24小时，profile／凭据变化也会影响作用域。家庭任务账本必须持久保存本地任务键、上游键、run_id、使用的认证代次与状态，不因凭据轮换或上游404就换键重提。超出窗口且无法确定是否执行时进入 `recovery_required`，不自动重放。

映射规则：上游 started/running 等在执行状态→家庭 running；completed→先验证成品再 succeeded；failed→failed；stopping→cancelling；cancelled→cancelled；interrupted/unknown/无法识别状态→recovery_required。等待人工输入可映射 needs_input，但不能自动批准上游工具权限。原始输入、状态和必要错误保留在私密任务详情，禁止直接播上游诊断。

首个旅行切片要求一个 run 完整交付。不能把“父 run 完成、子任务仍脱离执行”当作任务完成；若实际技能会这样委派，先禁用该路径或实现额外会话结果追踪后再验收。源码文档的重启幂等能力不等于任意技能／副作用都可自动恢复；P0 只准备 interrupted、unknown、响应丢失等合成故障。

家庭服务不把 Hermes 的 API key、profile 路由、模型／provider override、instructions 或终端能力直接暴露给语音模型。首个切片使用最小工具、审核过的技能、隔离进程与任务目录；长期记忆仍由家庭服务授权读取并显式形成输入快照。

## 协议版本和未实现部分

契约版本为 v0，允许在 P1/P2 代码实现前通过带说明的提交修订。新增身份来源、扩大能力、改变确认摘要或状态含义必须更新 Schema、正反例及验收场景。当前没有 HTTP 服务、身份认证、数据库、worker、音频桥或 Hermes 适配器；离线校验通过不能替代它们的运行时测试。
