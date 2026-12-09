---
okf: v0.1
type: Index
title: StackChan 技术路线评估
description: 这台官方 StackChan 的固件现状，以及几条自建语音与 Hermes 后台路线的对比。
timestamp: 2026-12-07
---

# StackChan

2026-12-09：[两暂存开机自启与离线音频排查](docs/research/2026-12-09-autostart-audio-audit.md)。账号有效、不需重扫，物理输出保持静音；原Hub未改，声音问题仍待用户在场验收。

2026-12-08最新进展：[网易云账号暂存与验证](docs/research/2026-12-08-music-provider-auth.md)、[用户Google方案存档及判断](docs/research/2026-12-08-google-music-proposal.md)。官方1.5.1已接独立暂存，账号整曲及WS模拟通过；原Hub不变，真实扬声器/播放中拾音待用户在场验收。继续先读接手说明，下方P0/P1“尚未连接”等是早期记录。

这台机器已经刷回官方固件 **1.5.1**。本仓库保存 2026-12-07 的路线评估，供回家后继续，不必从头调研。

先读 [接手说明](AGENT_HANDOFF.md)。产品需求在 [家庭助理](docs/research/2026-12-07-family-assistant.md)，固件路线在 [路线评估](docs/research/2026-12-07-route-evaluation.md)。

整体推荐见[架构与框架对比](docs/research/2026-12-07-family-assistant-architecture.md)，实施顺序见[分阶段计划](docs/plans/2026-12-07-family-assistant-rollout.md)。P0 已提供[公开版本基线](docs/reference/implementation-baseline.md)、[接口契约](docs/reference/interface-contracts.md)和[合成验收集](docs/reference/acceptance-scenarios.md)；回家后从[操作交接](docs/reference/home-handoff.md)继续。P0 的离线校验不代表设备、家庭服务或 Hermes 已接通。

P1的[最小语音部署模板与回家步骤](docs/reference/p1-local-deployment.md)已准备：先以nointent／nomem做公共闲聊，默认关闭工具和长期记忆，连接设备前必须通过无升级OTA检查；目前仅做本地准备，尚未构建、启动或接入设备。

当前结论：这是客厅里给家里人和客人用的助理，不是单人的 Hermes 音箱。先不要再刷机。用现有 1.5.1 的配网热点，把 OTA 指到家里电脑上的 `xiaozhi-esp32-server`。快问不挂浏览器。生活记忆和孩子成长单独存放。旅行、发帖、教研这类长任务先口头答应，交给 Hermes，完成后再播报。客人不能碰到这些记录和动作。
