---
okf: v0.1
type: Index
title: StackChan 技术路线评估
description: 这台官方 StackChan 的固件现状，以及几条自建语音与 Hermes 后台路线的对比。
timestamp: 2026-12-07
---

# StackChan

这台机器已经刷回官方固件 **1.5.1**。本仓库保存 2026-12-07 的路线评估，供回家后继续，不必从头调研。

先读 [接手说明](AGENT_HANDOFF.md)。产品需求在 [家庭助理](docs/research/2026-12-07-family-assistant.md)，固件路线在 [路线评估](docs/research/2026-12-07-route-evaluation.md)。

当前结论：这是客厅里给家里人和客人用的助理，不是单人的 Hermes 音箱。不要再刷机。1.5.1 已经把 OTA 指到 babu 上的小智 Hub，短句由小麦开口。快问不挂浏览器。天气走一次天气接口。生活记忆和孩子成长单独存放。旅行、发帖、教研这类长任务先口头答应，交给 Hermes，完成后再播报；现在的「爱马仕」只是把整段对话切过去，还不是这个形状。客人不能碰到这些记录和动作。在线点歌当晚没有接。
