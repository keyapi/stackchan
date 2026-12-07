---
okf: v0.1
type: Research
title: 2026-12-07 晚上接通记录
description: 1.5.1 已指向 babu 上的小智 Hub。短问答、呼名、天气和点歌各自停在哪，以及下一手不要重做的事。
tags: [bringup, weather, call-names, music, handoff]
timestamp: 2026-12-07
---

# 2026-12-07 晚上接通记录

设备已经用官方 1.5.1 的配网热点连上 babu 上的小智 Hub，固件没有升到 1.6.2。短句大约 2 到 3 秒由「小麦」开口。查天气的插件已重新交给小麦，并在 babu 上查到通州实况。在线点歌没有接。

下一手从 [接手说明](../../AGENT_HANDOFF.md) 的「下一手」开始。本文是当晚证据。

## 下一手只要知道这些

- 语音服务在 babu（`192.168.31.100`），不是这台 Windows，也不是 Docker 的 `8003` / `8000`。OTA 是 `http://192.168.31.100:16688/xiaozhi/ota/`，WebSocket 是 `ws://192.168.31.100:16689/xiaozhi/v1/`。
- 机器人 MAC `dc:b4:d9:77:0c:cc`，当晚局域网地址 `192.168.31.80`。配网时发射功率选了 15 dBm，记住 BSSID 和睡眠模式都没勾。
- 默认嘴是小麦（`CustomOpenAILLM`，`deepseek-v4-flash`，`reasoning_effort: none`）。说「爱马仕」或「赫尔墨斯」会整段切到 Hermes，并且记住，直到再说「小麦」。
- Hermes 这条语音通路写死了「不要调用工具」。切过去之后问天气，它会口头说不能联网，不会去调 `get_weather`。
- 小麦的语音工具目前是 `get_lunar`、`get_weather`、`handle_exit_intent`，加上机器人自己上报的音量、屏幕、头、灯、提醒、相机。没有 `web_search`，没有新闻，没有 `play_music`。
- 在线点歌没有接。用户要求试社区的逆向音源或登录网易云 / Spotify。这一手没有装。原因写在下面的「放歌」。

## 配网

`192.168.4.1` 上 Wi-Fi 和高级选项是两个按钮。Wi-Fi 那个只提交名字和密码，提交后热点关掉，设备立刻用已经存好的 OTA 地址检查更新。高级选项那个只把 OTA、发射功率、BSSID、睡眠模式写入，热点还在。

上次先保存 Wi-Fi，出厂 OTA 仍是官方地址，设备自己升到 1.6.2，热点入口没了。这次先保存高级选项，再保存家里的 2.4 GHz。页面随后显示配置成功。

高级选项的取值：OTA `http://192.168.31.100:16688/xiaozhi/ota/`，发射功率 15 dBm，记住 BSSID 不勾，睡眠模式不勾。2 dBm 是芯片允许的最低档。20 dBm 是上限，和喇叭、舵机叠在一起更容易把供电拉垮。

## 接通证据

babu 上 Hub 日志（`/home/babu/xiaozhi-hub-server/main/xiaozhi-server/tmp/server.log`），时间是 CST。

- 23:10:05 OTA 请求，设备 `dc:b4:d9:77:0c:cc`，型号 `m5stack-stack-chan`，固件候选 0 个，日志写「固件已是最新: 1.5.1」。
- 23:11:19 WebSocket 从 `192.168.31.80` 连上 `16689`。设备 hello 里的 `serverInfo.version` 是 `1.5.1`。
- 23:12:03「No.」到 23:12:06 开口「好，那我不说了」。
- 23:12:13「那那啥」到 23:12:16「咋啦，想说啥慢慢说」。
- 23:12:26「今天通州下的雪好大」到 23:12:29「是吗，通州今天雪下得挺猛啊」。
- 23:15:11「你是谁」到 23:15:13「我叫小麦，就是这个小设备里的语音助手」。

小麦是 Hub 默认人设，不是唤醒词。唤醒词仍是固件里的「Hi, StackChan」。

同一段连接里，设备通过 MCP 上报了 11 个身体工具：状态、音量、亮度、主题、拍照、头的角度、转头、板载 LED、提醒的建立、查询和停止。这些是设备自己带来的，不在 Hub 的 `functions` 列表里。拍照要看图模型。`ChatGLMVLLM` 的密钥仍是占位符，所以「看看这是什么」还解释不了照片。

从 babu ping `192.168.31.80` 曾看到往返大约 550 毫秒。短句仍然在几秒内开口。没有因此改发射功率。

## 呼名

Hub 的呼名是粘性切换，不是只把这一句交给另一个模型。匹配成功后，`llm_router` 把这台设备的当前模型改掉，并写入 `data/agent_sessions.json`。重连后会沿用。

英语名几乎每次都被听错。日志里的原文：

| 时间 | 识别文本 | 结果 |
| --- | --- | --- |
| 23:17:39 | `Hi Hermus.` | 小麦答「我是小麦，不是 Hermus 啦」 |
| 23:20:23 | `Hi hammers 你是谁` | 小麦自报家门 |
| 23:20:36 | `Hi hermis 你是谁` | 小麦答「不是 Hermis」 |
| 23:21:14 | `亥赫尔墨斯` | 小麦闲聊，没有切换 |
| 23:21:48 | `Hi， Hermers.` | 小麦答「又被你叫成 Hermers 了」 |
| 23:22:00 | `Hi, hermis.` | 当时别名还没热更新完 |
| 23:25:10 | `爱马仕。` | 切到 `HermesCLI`，固定回复「我在」 |

23:25:10 之后的天气问题都进了 Hermes，见下一节。

当时改了两处，都只在 babu 的 Hub 树里，不在本仓库：

- `core/agent/call_names.py`：招呼前缀加上「亥」「海」；招呼前缀改为可省略，句首就是「爱马仕」或「赫尔墨斯」也能中。
- 呼名别名：Hermes 是 `hermes`、`hermus`、`hermis`、`hermers`、`hammers`、`赫尔墨斯`、`爱马仕`、`爱玛仕`。小麦是 `小麦`、`xiaomai`。Claude 的原有别名保留。

只喊名字、后面不跟问题时，回复是配置里的「我在」，不会把这句话发给模型。`嗨爱马仕你是谁` 会把「你是谁」交给 Hermes。

23:32 前后把 `agent_sessions.json` 里这台设备的模型改回 `CustomOpenAILLM`，并重启了 Hub。23:32:21 的新连接提示词是小麦，工具列表里有 `get_weather`。用户还没有在这次重连之后再问过天气。

## 天气

上游 `xiaozhi-esp32-server` 的标准插件是和风天气，要 API Key 和 API Host。这套 Hub 改成 Open-Meteo，不用 Key。地名原先先问 OpenStreetMap Nominatim，失败再问 Open-Meteo 的地理编码。

23:12:40 用户说「好」。23:12:41 调用 `get_weather`，参数 `通州`。23:12:45 Nominatim 超时。随后小麦说出的「中雪、零下四度、体感零下八度、明天零下六到零下二」和后来从 Open-Meteo 查到的实况一致。当晚先把这组数字当成模型编的，是错的。慢和风险在 Nominatim，不在预报本身。

23:31 在 babu 上直接调用插件，Open-Meteo 地理编码先返回「通州（北京市）」`39.90395, 116.66183`，预报大约 3 秒回到：

- 现在（23:30）：阴，-4°C，体感 -8°C，湿度 73%，北风 2 级，空气质量优（PM2.5 31）
- 12 月 7 日：中雪，-4～1°C
- 12 月 8 日：阴，-6～-2°C

Nominatim 从 babu 单独请求 8 秒超时。因此 `find_place` 已改成先 Open-Meteo、后 Nominatim。`data/.config.yaml` 里 `plugins.get_weather.location` 写成「北京通州」，`Intent.function_call.functions` 只留 `get_weather`。`handle_exit_intent` 和 `get_lunar` 是执行器里写死的，不在这个列表里也会加载。

和风可以换上去，但当前这条链路已经能从家里的机器查到通州，不必为了「别人用和风」再申请一把 Key。没有为天气接 MCP。

## 放歌

Hub 自带的 `play_music` 只扫描服务端 `music` 目录。当晚目录里有 `廉波老矣，尚能饭否.mp3`、`一念千年_国风版.mp3`、`中秋月.mp3`，没有齐秦《冬雨》。指定歌名却对不上时，这段代码会落到随机播放，所以没有把 `play_music` 加回工具名单。

用户明确不要「把 mp3 放进目录」，要求找能搜索并播放的做法，并同意试社区的逆向接口，或者登录网易云、Spotify。

查到的做法：

- 上游仓库的在线播放讨论里，维护者写明平台不提供音源，现成点歌是逆向接口，官方因此不加。
- 社区项目 `ABUGG-007/xiaozhi-mcp-music` 聚合酷我、网易云等公开接口，搜到后拿播放地址。它声明仅供学习，版权归权利人。它接的是小智云端那套 MCP 音频流，不是这块 1.5.1 加当前 Hub 已经走通的 WebSocket。
- 登录网易云的社区方案仍是同一类逆向接口，不是网易云发给第三方硬件的播放授权。
- Spotify 正式接口不向第三方设备提供一首歌的音频地址。浏览器播放留在 Spotify 自己的客户端里。

这一手没有安装上述点歌服务，也没有用它试播《冬雨》。用户对此不满意，并要求把记录交给下一手。下一手如果要做点歌，先看用户这句话，再自己决定，不要把「目录里放 mp3」当成已经接受的方案。

## babu 上的改动

这些文件不在本 git 仓库。Hub 目录 `/home/babu/xiaozhi-hub-server` 当时也不是 git 克隆，不能靠本仓库的提交还原。

- `main/xiaozhi-server/core/agent/call_names.py`：招呼前缀和可选前缀，见上文。
- `main/xiaozhi-server/plugins_func/functions/get_weather.py`：地名查询顺序改为 Open-Meteo 优先。
- `main/xiaozhi-server/data/.config.yaml`：呼名别名、`functions: [get_weather]`、`plugins.get_weather.location: 北京通州`。此文件含 API Key，不要提交，不要打印。
- `main/xiaozhi-server/data/agent_sessions.json`：该 MAC 的 `last_model` 改回 `CustomOpenAILLM`。
- `main/xiaozhi-server/core/providers/llm/hermes_cli/hermes_cli.py`：仍强制「不要调用工具，直接回答。」这是更早一次加上的，当晚没有改。

Hub 由用户级 systemd `xiaozhi-hub.service` 拉起，重启会断语音连接，设备随后会自己再连。管理后台改呼名会热更新并重载语音识别，不必为此整进程重启。改 Python 源码必须重启进程才生效。

## 不要重做

- 不要再刷机，不要绑 StackChan World，不要为了点歌或天气改去 1.6.2。
- 不要在 Windows 上再装一套 Hub。
- 不要再起一份 Docker 版 `xiaozhi-esp32-server` 去占 `8000` / `8003`，除非决定放弃已经在听的 `16688` / `16689`。
- 不要把 `web_search` 放回小麦的工具名单。
- 不要在 Hermes 语音通路上放开浏览器。通州交通那个反例仍然有效。
- 配网时若必须重进热点，先保存高级选项里的自家 OTA，再保存 Wi-Fi。
