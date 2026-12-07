---
okf: v0.1
type: Research
title: 2026-12-07 技术路线评估
description: 官方 1.5.1、xiaozhi-esp32-server、stackchan-mcp、Hermes-StackChan 与云端委派的对比，以及针对 Hermes 翻网页过慢的结论。
tags: [stackchan, xiaozhi, hermes, firmware]
timestamp: 2026-12-07
---

# 2026-12-07 技术路线评估

## 结论

先走路线 A，不要再刷机。

这台机器已经是官方 1.5.1，配网热点还在。下一步是在家里电脑上跑 `xiaozhi-esp32-server`，用热点网页把 OTA 改到这台电脑。语音模型只做短回答。路况用一次地图接口。Hermes 只接受「立刻返回」的委派，查完再补播。

官方 1.6.2 不是「没阉割的更新版」。它把配网热点编译关了。Hermes-StackChan 最贴后台，但要换固件，而且默认语音是日语，不作为第一步。

## 目标

用户要两件事同时成立：

- 普通问题反应快。
- 大任务仍能做。后台是用户自己的 Hermes。

已经出现的失败形态：问「北京通州现在交通情况」，Hermes 到网页上逐页翻，超过 1 分钟没有回答。语音对话等不了这种工具。

这不是固件算力问题。语音回合把工具调用当成同步步骤。慢工具会占住这一轮，直到超时。`xiaozhi-esp32-server` 的默认超时是 30 秒，工具递归最多 5 层。Hermes 翻满一分钟时，机器人侧先听到失败，后台还在翻。

## 路线 A：官方 1.5.1 + 自建 xiaozhi-esp32-server

设备继续用现在的官方固件。进 AI Agent 后，没有保存的 Wi-Fi 时会放出 `Xiaozhi-xxxx`。手机打开 `192.168.4.1`，在 Advanced 里填写自定义 OTA。这是诺鸭那篇指南用的入口，也是 1.5.1 源码会走到的热点路径。

服务端用 [xinnan-tech/xiaozhi-esp32-server](https://github.com/xinnan-tech/xiaozhi-esp32-server)。最小部署是 Docker 只跑 Server：WebSocket `8000`，OTA 与视觉接口 `8003`。浏览器应能打开 `http://<局域网IP>:8003/xiaozhi/ota/`。`data/.config.yaml` 里的 `server.websocket` 必须写成电脑的局域网地址，例如 `ws://192.168.x.x:8000/xiaozhi/v1/`。Docker 日志里打印的地址经常不是这个地址。

`selected_module.Intent` 用 `function_call`。`intent_llm` 会在正式回答前再串一次模型。默认配置还会加载 `web_search`（秘塔、Tavily 等搜索接口）。语音名单里拿掉它。系统提示要求短句，禁止为了「现在」「最新」去搜索。

这条路线的身体控制没有证实。公开的 1.5.1 树里没有独立的 `hal_mcp.cpp`。日本一篇自建小智的记录用的是改过的 1.4.1，才能调用转头、灯和摄像头。不能把官方 1.5.1 当成已经具备 stackchan-mcp 那套工具。

官方固件还有一条会把自己毁掉的路径：连上官方云或绑定 StackChan World 之后，会检查更新并升到 1.6.x。升上去之后，热点入口没了，这条路线的配置方法也没了。所以配网时先写自己的 OTA，再连家里的 2.4GHz Wi-Fi，并且不要绑定官方 App。

Hermes 接在这条路线上的方式：写一个服务端插件。插件被调用时立刻返回「我去查，查到了再告诉你」，后台再调 Hermes。完成之后用服务端主动播报，或者学 Hermes-StackChan 的 `/internal/followup`，等这一轮空闲再念。不要把 Hermes 的浏览器技能注册成语音工具。

## 路线 B：stackchan-mcp

[kisaragi-mochi/stackchan-mcp](https://github.com/kisaragi-mochi/stackchan-mcp) 是一个仓库两截。

- `firmware/` 是小智固件的子树，板级在 `firmware/main/boards/stackchan/`。它替换官方固件。设备仍说小智的 WebSocket 协议，所以可以接到路线 A 的同一个 `xiaozhi-esp32-server`。固件里注册了转头、表情、灯、拍照、屏幕字幕这类设备工具。知乎《把 StackChan 变成家机的身体》选定的就是这种固件加自建 `xiaozhi-esp32-server`，不是官方固件。
- `gateway/` 是反方向：Claude Code 或其他 MCP 客户端通过 stdio 调用网关，网关再通过 WebSocket 驱动机器人。工具包括 `move_head`、`take_photo`、`set_volume`、`say`、`listen`。`say` / `listen` 是单次调用，不是连续对话。默认 TTS 示例是 VOICEVOX，默认 STT 是 faster-whisper。

知乎作者的实测和这条固件一致：把语音也塞进本地 Agent 的 gateway，多会话会抢，说完要等很久。他们改回用 `xiaozhi-esp32-server` 做语音编排（VAD、识别、模型、TTS），工具调用直接打到固件。复杂任务计划以后用插件委派，没有和语音回合绑在一起。

什么时候从 A 换到 B：短问答已经通，但官方 1.5.1 确实调不了头、灯、摄像头。在此之前不刷。

## 路线 C：Hermes-StackChan

[circlemouth/Hermes-StackChan](https://github.com/circlemouth/Hermes-StackChan) 把整条语音回路交给 Hermes。设备只留麦克风、喇叭、脸、舵机和灯。`ai-server` 把小智风格的 Opus WebSocket 接到 Hermes Dashboard。固件通过 SD 卡 `config.json` 的 `websocket_url` 指向 `ws://<电脑IP>:8765/ws`，不靠 1.5.1 的配网热点。

它已经做出用户需要的慢任务形状。`stackchan_ask_hermes_subagent` 立刻返回，前台先说短句。后台子代理完成后，向 `ai-server` 的 `/internal/followup` 投递，会话空闲时再念。子代理应使用已经开着的 Dashboard（`HERMES_CONNECT_MODE: dashboard_ws`），不要每问一次再拉起一套进程。

不把它当第一步，有三个原因：

- 必须换掉现在的 1.5.1。换完之后，官方配网热点和 M5Burner 这套回退方式都不再是主路径。
- 默认 TTS 是本地日语 `sanoTTS-jp`。中文要另接 TTS。仓库写明 Children 后端的实机语音回路尚未验证。
- 如果前台 Hermes 会话仍然带着浏览器技能，通州路况还是会去翻网页。换固件本身解决不了这个问题，要靠单独的语音会话配置：前台禁用浏览器，只允许短回答、地图接口和那个立刻返回的委派工具。

前台回合自己还有总时限。`STACKCHAN_TURN_TIMEOUT_MS` 默认 180 秒，覆盖识别、Hermes 和 TTS。这个时限是兜底，不是让语音去等爬虫。

## 路线 D：语音留在云端，重活丢给本机

两条现成实现，都不把 Hermes 放进语音的同步工具里。

[LucaZhang7784/stackchan-fusion](https://github.com/LucaZhang7784/stackchan-fusion) 让机器人语音继续走 xiaozhi.me。本机网关接收 MCP 调用，状态查询目标在 5 秒内，真正的任务打开 Codex、Claude 等可见窗口去做，完成后再用 MQTT 把短摘要推回机器人。作者后来停用了自建 `xiaozhi-esp32-server`。端到端语音大约 1.5–2.5 秒，代价是依赖小智云账号，而且主动播报不是打断式的。

[Dissipative-ATLAS/stackchan-grok-bridge](https://github.com/Dissipative-ATLAS/stackchan-grok-bridge) 留着原厂 AI Agent 的音色和设备控制。Mac 上的中转把明确转交的问题交给 Grok Bot。每次工具调用最多等约 4.5 秒，没完成就先播进度并留下续查凭据。一次记录是 173 秒的长任务、18 次续查、只提交 1 次，最后由机器人自己念出来。他们在固件 1.6.0 上跑通。1.6.0 没有配网热点，自定义服务器更难。这台机器是 1.5.1，若要学这个「短轮询加进度播报」的形状，更适合做在路线 A 的插件里，而不是为了这个去刷 1.6.0。

## 评分

见 [路线对照表](../reference/routes.md)。排序是 A，然后在身体工具不够时做 B。C 等中文 TTS 明确后再评估。D 作为不想自建语音链路时的备选。

## 语音工具名单

无论最后落在哪条路线，语音侧只放这三类：

| 类型 | 例子 | 允许的耗时 |
| --- | --- | --- |
| 直接回答 | 闲聊、时间、已在上下文里的记忆 | 模型本身的一两秒，不调用工具 |
| 一次查询 | 地图路况、天气接口 | 一次 HTTP，远小于 30 秒 |
| 立刻返回的委派 | 「帮我看那个文件」「把昨天的素材理一理」 | 工具马上返回；Hermes 在后台做；空闲后补播 |

明确不放进语音回合的：通用网页浏览、`web_search`、会自己决定再去翻五页的 Hermes 技能。

## 来源

- 这台设备的 USB 识别、esptool `flash-id` 和 1.5.1 写入校验，2026-12-07 在烧录那台电脑上完成。
- M5Burner 固件接口 `https://m5burner-api.m5stack.com/api/firmware`，条目 `StackChan-UserDemo`。
- `m5stack/StackChan` 提交 `edfb00d`（1.5.1）、`94856a7`（1.6.0）、`0808a47`（1.6.2）。热点开关和 `StartWifiConfigMode()` 以这三份源码为准。
- 诺鸭船长，[赛博义体 StackChan](https://x.com/noahduck283/article/2113948562354811274)，2026-10-24。1.6.0 删掉配网热点，刷回 1.5.1，且不要再绑定官方 App。
- 三饭姨，知乎《把 StackChan 变成家机的身体：我试过的三种玩法》，2026-09-12。官方原样、纯小智传话、stackchan-mcp 加自建服务端；语音和重任务分开。
- `xinnan-tech/xiaozhi-esp32-server` 的 `docs/Deployment.md`、`config.yaml`：端口、`function_call`、`tool_call_timeout: 30`、`web_search`。
- `kisaragi-mochi/stackchan-mcp` 的 README 与 `docs/architecture.md`。
- `circlemouth/Hermes-StackChan` 的 README：`stackchan_ask_hermes_subagent`、`/internal/followup`、`sanoTTS-jp`。
- `LucaZhang7784/stackchan-fusion`、`Dissipative-ATLAS/stackchan-grok-bridge`。

## 尚未在这台机器上验证

- 1.5.1 进 AI Agent 后，热点名是否按预期出现。烧录后没有用串口日志读到 `App version`。
- 官方 1.5.1 连上自建小智服务后，能否调用转头、灯、摄像头。
- 用户的 Hermes 具体有哪些技能、能不能单独开一个禁用浏览器的语音会话。评估只根据「路况题会逐页翻网页」这一行为。
