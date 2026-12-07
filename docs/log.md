---
okf: v0.1
type: Log
title: 变更日志
timestamp: 2026-12-07
---

# 变更日志

## 2026-12-07

- **准备P1最小语音部署**: 新增[单服务部署手册](reference/p1-local-deployment.md)、固定源码导出与配置预检、Compose／Dockerfile模板、模型文件清单与OTA离线／显式探测工具。源码确认function_call空数组仍会进入工具路径，因此P1空工具闲聊改用nointent，nomem保持无长期记忆；同一受限配置覆盖默认／自定义文件以防合并回默认插件，固件目录只读且必须完全为空。仅本地准备和离线／mock检查，没有构建镜像、启动服务、连接设备或babu。
- **完成P0本地准备**: 依照整体推荐固定公开小智／Hermes／1.5.1源码提交与11个来源文件SHA-256，记录镜像候选digest和未验证门槛；定义家庭接口v0与Hermes官方Runs候选映射，准备12项需求对应48个合成场景、26条消息正反例，以及离线校验工具和防误通过回归检查。新增[回家交接](reference/home-handoff.md)，特别要求连接设备前核查OTA POST不下发固件；没有操作设备、babu、Docker服务或真实账号。调研先提交推送至 `codex/family-assistant-p0`，P0产物独立保存。
- **整体架构与落地计划**: 新增[整体框架对比](research/2026-12-07-family-assistant-architecture.md)与[分阶段计划](plans/2026-12-07-family-assistant-rollout.md)，比较小智、Assist/Wyoming、LiveKit、Pipecat、Mem0、Letta、LangGraph、Temporal、n8n、Dify 与 Hermes 的适用边界。建议小智语音 + 家庭授权／原始事件库 + 隔离的 Hermes 异步执行；明确 profile 不构成租户安全边界、客厅播报另需授权、成长原文先持久化。补充请求级确认、恢复／去重、技能产物与阶段验收及未验证项。只更新文档，未改代码或配置、未操作设备或服务器，未提交、未推送。
- **调研快问接口**: 新增[快问轨](research/2026-12-07-quick-questions.md)，推荐和风实况／日预报二选一、高德有界交通查询，以及待整理审核的本地养育 FAQ。写明交通权限前置条件、通州覆盖范围澄清、超时短答、不推荐做法和本机未验证项；只更新文档，未接设备或服务器，未提交、未推送。
- **补上产品需求**: 写明客厅多人家庭助理、快问、孩子成长记忆、长程任务和以后的智能家居。给出可平行调研的分轨。此前仓库只有固件路线，平行 agent 看不出会有这些需求。
- **建立评估**: 记录官方 1.5.1 烧录结果，以及自建小智服务、stackchan-mcp、Hermes-StackChan、云端语音加本地委派四条路线的对比。结论是先不换固件，用 1.5.1 配网热点指向家里的 `xiaozhi-esp32-server`，并把 Hermes 的慢任务移出语音回合。
