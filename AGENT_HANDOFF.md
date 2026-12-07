---
okf: v0.1
type: Reference
title: 接手说明
description: 回家后的 Agent 从这里接着做，不要重复烧录或改去 1.6.2。
timestamp: 2026-12-07
---

# 接手说明

## 最新接续：P1 部署准备，尚未启动

入口是[P1最小部署与回家步骤](docs/reference/p1-local-deployment.md)。已准备固定源码导出、单服务Compose、配置生成／离线预检、只读空固件目录与OTA检查工具。当前没有构建镜像、启动服务、连接设备或babu。先使用合成fixture与离线检查，真实启动／POST probe／设备接入按手册后续范围进行。

注意源码核查后的收窄：P1空工具闲聊先用 `nointent`，不是 `function_call + functions: []`；后者仍创建工具处理器。后续明确加只读工具时才讨论function_call。配置同时覆盖默认和自定义文件，避免递归合并继承默认插件；设备MCP握手可能仍存在，不代表工具交给了语音模型。

## 最新接续：P0 本地准备

整体调研和分阶段计划已保存。本地 P0 的入口是[公开版本基线](docs/reference/implementation-baseline.md)、[接口契约](docs/reference/interface-contracts.md)、[合成验收场景与离线校验](docs/reference/acceptance-scenarios.md)和[回家操作交接](docs/reference/home-handoff.md)。它们只固定公开来源和设计契约，没有部署家庭服务。旧文中“回家后的第一段任务”是以后获准操作时的方向，不是现在执行设备或服务器操作的授权。

下一步先核对电脑平台、模型／provider 与无升级 OTA 响应，再讨论 P1；不要直接拿浮动镜像或默认工具表连接机器人。Hermes 官方 Runs API 已找到公开候选，但 babu 版本、是否启用API和隔离方式未知，当前没有SSH，也不要求 P1 先接 Hermes。

## 现在停在哪

- 设备是 M5Stack 官方 StackChan，主控 ESP32-S3，16MB 闪存。当时那台 Windows 电脑上的串口是 `COM4`，MAC `dc:b4:d9:77:0c:cc`。
- 2026-12-07 已用 esptool v5.7.0 写入官方 `StackChan-UserDemo V1.5.1`，回读哈希通过。Wi-Fi 和 StackChan World 配对已被清空。
- 官方 1.6.0 / 1.6.2 源码明确关闭配网热点，并改走 App 蓝牙配网。不要为了「更新」刷这两版，否则填自定义 OTA 的网页入口没有了。
- 烧录用的 bin 和 esptool 留在当时那台电脑的 `Downloads\stackchan-fw`，不入库。

## 用户要的产品

客厅里的家庭助理，不是单人音箱。家里人包括本人、妻子、双方祖辈，以及可能在家的阿姨；外人默认是客人。快问要快，生活和孩子成长要长期记得，旅行、小红书、德语教研这种长任务交给 Hermes，以后才接智能家居。

完整边界、五层框架和可平行调研的分轨在 [家庭助理需求](docs/research/2026-12-07-family-assistant.md)。只读固件评估会漏掉这些。

反例仍然有效：问「北京通州现在交通情况」时，Hermes 去网页上逐页翻，超过 1 分钟没有回答。语音回合不能这样等。

## 不要做的事

- 不要刷官方 1.6.2，不要绑定 StackChan World。官方 App 和已联网的 AI Agent 会检查更新并升回去。
- 不要把会翻网页的 Hermes 放进语音回合的工具名单。
- 不要在还没跑通短问答之前，换 Hermes-StackChan 整套固件。那套默认 TTS 是日语 `sanoTTS-jp`，中文语音要另接。

## 回家后的第一段任务

1. 在和机器人同一个 2.4GHz 局域网的电脑上，用 Docker 只跑 `xiaozhi-esp32-server`。确认浏览器打开 `http://<电脑局域网IP>:8003/xiaozhi/ota/` 能看到接口正常，以及它下发的 WebSocket 是 `ws://<电脑局域网IP>:8000/xiaozhi/v1/`。Docker 日志里的地址经常是容器地址，以电脑的局域网 IP 为准，并写进 `data/.config.yaml` 的 `server.websocket`。
2. 机器人进 AI Agent。屏幕应出现 `Xiaozhi-xxxx`。手机连上后打开 `192.168.4.1`，Advanced 里填上面的 OTA 地址，不要填管理后台。Wi-Fi 只选 2.4GHz。保存 OTA 之前不要让它连上官方云，否则可能自己升到 1.6.x。
3. 首轮空工具闲聊 `Intent` 用 `nointent`，记忆用 `nomem`。闲聊通过、明确加只读工具的阶段才切 `function_call` 并重新核查工具表；不要放 `web_search` 或 Hermes 浏览器。系统提示要求短句。
4. 先只验证闲聊能在几秒内开口。通过之后再加两个工具：路况用一次地图 HTTP 接口；重活用「立刻返回、完成后补播」的委派，不要让语音模型干等 Hermes。

固件对比和评分在 [路线评估](docs/research/2026-12-07-route-evaluation.md)。产品需求和平行调研分轨在 [家庭助理](docs/research/2026-12-07-family-assistant.md)。平行调研从后一份文档开工，不要只根据固件评估猜需求。
