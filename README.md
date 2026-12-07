---
okf: v0.1
type: Index
title: StackChan 技术路线评估
description: 这台官方 StackChan 的固件现状，以及几条自建语音与 Hermes 后台路线的对比。
timestamp: 2026-12-07
---

# StackChan

这台机器已经刷回官方固件 **1.5.1**。本仓库保存 2026-12-07 的路线评估，供回家后继续，不必从头调研。

先读 [接手说明](AGENT_HANDOFF.md)，再读 [路线评估](docs/research/2026-12-07-route-evaluation.md)。

当前结论：先不要再刷机。用现有 1.5.1 的配网热点，把 OTA 指到家里电脑上的 `xiaozhi-esp32-server`。普通问答走短回答、不挂浏览器。路况走一次地图接口。要翻网页或读文件的重活，先口头答应，交给 Hermes 后台，空闲后再播报。
