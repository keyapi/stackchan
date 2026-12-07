---
okf: v0.1
type: Reference
title: 接手说明
description: 回家后的 Agent 从这里接着做，不要重复烧录或改去 1.6.2。
timestamp: 2026-12-07
---

# 接手说明

## 现在停在哪

- 设备是 M5Stack 官方 StackChan，主控 ESP32-S3，16MB 闪存。当时那台 Windows 电脑上的串口是 `COM4`，MAC `dc:b4:d9:77:0c:cc`。
- 2026-12-07 已用 esptool v5.7.0 写入官方 `StackChan-UserDemo V1.5.1`，回读哈希通过。Wi-Fi 和 StackChan World 配对已被清空。
- 官方 1.6.0 / 1.6.2 源码明确关闭配网热点，并改走 App 蓝牙配网。不要为了「更新」刷这两版，否则填自定义 OTA 的网页入口没有了。
- 烧录用的 bin 和 esptool 留在当时那台电脑的 `Downloads\stackchan-fw`，不入库。

## 用户要的行为

- 普通问题要快，例如闲聊、短事实。
- 大任务仍要能做，后台是用户自己的 Hermes。
- 反例：问「北京通州现在交通情况」，Hermes 去网页上逐页翻，超过 1 分钟还没有回答。语音回合不能这样等。

## 不要做的事

- 不要刷官方 1.6.2，不要绑定 StackChan World。官方 App 和已联网的 AI Agent 会检查更新并升回去。
- 不要把会翻网页的 Hermes 放进语音回合的工具名单。
- 不要在还没跑通短问答之前，换 Hermes-StackChan 整套固件。那套默认 TTS 是日语 `sanoTTS-jp`，中文语音要另接。

## 回家后的第一段任务

1. 在和机器人同一个 2.4GHz 局域网的电脑上，用 Docker 只跑 `xiaozhi-esp32-server`。确认浏览器打开 `http://<电脑局域网IP>:8003/xiaozhi/ota/` 能看到接口正常，以及它下发的 WebSocket 是 `ws://<电脑局域网IP>:8000/xiaozhi/v1/`。Docker 日志里的地址经常是容器地址，以电脑的局域网 IP 为准，并写进 `data/.config.yaml` 的 `server.websocket`。
2. 机器人进 AI Agent。屏幕应出现 `Xiaozhi-xxxx`。手机连上后打开 `192.168.4.1`，Advanced 里填上面的 OTA 地址，不要填管理后台。Wi-Fi 只选 2.4GHz。保存 OTA 之前不要让它连上官方云，否则可能自己升到 1.6.x。
3. 服务端 `Intent` 用 `function_call`。语音工具名单里不要放 `web_search`，也不要放 Hermes 浏览器。系统提示要求短句。
4. 先只验证闲聊能在几秒内开口。通过之后再加两个工具：路况用一次地图 HTTP 接口；重活用「立刻返回、完成后补播」的委派，不要让语音模型干等 Hermes。

详细对比、评分和来源在 [路线评估](docs/research/2026-12-07-route-evaluation.md)。
