---
okf: v0.1
type: Reference
title: 路线对照表
description: 四条路线的固件、入口、延迟形状和是否适合作为下一步。
timestamp: 2026-12-07
---

# 路线对照表

分数是相对这台机器、这个 Hermes 后台、以及「短问要快、长任务不能堵住嘴」这一目标。5 最好。未在这台设备上实测的项是估计。

| 路线 | 还要刷机 | 短问答 | 长任务 | 贴合 Hermes | 中文语音 | 控制舵机灯摄像头 | 下一步 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A. 官方 1.5.1 + `xiaozhi-esp32-server` | 否 | 5 | 3，要另做委派 | 3 | 4 | 2，公开 1.5.1 树没有独立 `hal_mcp.cpp`，身体工具未在这台机器上证实 | 先做 |
| B. `kisaragi-mochi/stackchan-mcp` 固件 + 同一个小智服务 | 是 | 4 | 3 | 3 | 4 | 5 | 身体工具证明确实缺了再做 |
| C. `circlemouth/Hermes-StackChan` | 是 | 4，前提是前台禁用浏览器 | 5 | 5 | 2，默认 `sanoTTS-jp` | 4 | 中文 TTS 有着落再做 |
| D. 语音留在小智云或原厂，重活委派到本机 | 否 | 4，云端大约 1.5–2.5 秒 | 4 | 3 | 4 | 取决于云端智能体能否调到设备工具 | 备选，依赖外网账号 |

## 共同的延迟形状

语音回合里，工具调用是同步的。`xiaozhi-esp32-server` 默认 `tool_call_timeout` 为 30 秒，工具递归最多 5 层。Hermes 翻网页超过 1 分钟时，语音侧会先超时失败，后台却还在翻。

所以慢工具必须立刻返回一句「我去查，查到了再告诉你」，完成后用另一条通道补播。Hermes-StackChan 的 `stackchan_ask_hermes_subagent` 和 `/internal/followup` 就是这个形状。`Dissipative-ATLAS/stackchan-grok-bridge` 用不超过约 4.5 秒的短轮询，中间播进度，也是这个形状。

路况不是研究任务。地图厂商的路况接口一次 HTTP 就能回到一句话，不要交给浏览器。
