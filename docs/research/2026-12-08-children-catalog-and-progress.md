---
okf: v0.1
type: Research
title: 喜马拉雅正式接入核查、儿童内容目录与跨重启进度设计
description: 核实喜马拉雅开放平台接入边界，对比社区开源方案，采用 Audiobookshelf + 薄适配层实现故事/诗词/英语与跨重启续播。
tags: [children-audio, audiobookshelf, ximalaya, progress, family-assistant]
timestamp: 2026-12-08
---

# 结论与选型

1. **喜马拉雅短期不接**：官方开放平台对个人开发者不开放 API 与智能硬件接入；即便企业资质接入服务端 API，也已停止直接返回免费与已购付费音频播放地址，必须配合官方 SDK 播放器与三类数据回传。不执行复制浏览器 Cookie 抓取会员直链或为此刷机的方案。
2. **故事 / 古诗词 / 英语目录与跨重启进度不再手写造轮子**：采用成熟开源自托管后端 [**Audiobookshelf**](https://github.com/advplyr/audiobookshelf)（v2.26+ API Key，计划仅在 `babu` 本机 `127.0.0.1:13378` 独立运行），由它提供家长网页/手机 App 管理、书库分类、播客 RSS 订阅与多用户 SQLite 跨重启进度。
3. **本仓库配套代码只做薄适配层**：在私有代码库 `keyapi/stackchan-hub-patches` 新分支 `codex/audiobookshelf-adapter` 完成离线实现与单测，负责回环 REST 查库、拉流、`ffmpeg -ss` 定位转 16kHz/单声道/60ms 裸 Opus、60ms 帧精确计位回写与确定性语音路由。继续保留官方 1.5.1 固件，不动原 Hub 与运行中的语音暂存。

## 一、喜马拉雅开放平台正式接入核查

依据喜马拉雅开放平台官方文档：

| 核查项 | 官方规则 | 来源 |
|---|---|---|
| 个人开发者资质 | 仅支持免费内容的 H5 页面接入；**不支持 API 接入，不支持创建智能硬件应用**（需实名身份证）。 | [平台入驻说明](https://open.ximalaya.com/doc/detailQuickStart?articleId=44&categoryId=19) |
| 企业 / 智能硬件接入 | 需企业营业执照、专属商务对接、创建智能硬件应用及产品获取 SN，审核后由小雅运营中心下发 SDK。 | [智能硬件接入](https://open.ximalaya.com/dev-access/hareware-app) |
| 音频直链与播放 | **对外开放的服务端 API 已不再直接返回免费及已购付费声音的播放地址**，须配合官方 iOS / Android / JS SDK 播放器播放。 | [API 接入文档](https://open.ximalaya.com/doc/detailDev?articleId=21&categoryId=4) |
| 鉴权与审核要求 | OAuth2 授权码模式（`access_token` 约 2 小时、`refresh_token` 约 30 天）；服务端上线要求 IP 白名单、规范 `device_id` 及播放/浏览/曝光三类数据回传接口。 | [OAuth2 授权](https://open.ximalaya.com/doc/detailDev?articleId=72&categoryId=20) / [API 接入指南](https://open.ximalaya.com/doc/detailApi?articleId=70&categoryId=7) |

**判断**：个人家庭单台 StackChan 无法通过喜马拉雅官方 API 获取裸音频直链喂给 `babu` 转码管道。家里已购喜马拉雅内容继续在手机/平板/原生支持设备收听；除非未来以企业主体对接商务（`open.bd@ximalaya.com`）确认 Linux 硬件 SDK 与费用，否则不排入近期开发。

## 二、社区同类方案对比

调研了小智 / StackChan、ESP32 故事机与 Home Assistant 语音社区的四类真实做法：

| 方案 | 社区代表 | 优点 | 为什么选 / 不选 |
|---|---|---|---|
| 小智内置本地目录 | [`xiaozhi-esp32-server/play_music.py`](https://github.com/xinnan-tech/xiaozhi-esp32-server/blob/381f8ea5/main/xiaozhi-server/plugins_func/functions/play_music.py) | 直接读 `./music` 下 `.mp3/.wav/.p3`，最简单 | 无分类点播、无连播队列、无跨重启进度、无网页/手机管理界面；官方 [Issue #2394](https://github.com/xinnan-tech/xiaozhi-esp32-server/issues/2394) 明确不做在线音源。 |
| 刷机 + Navidrome / 音乐 MCP | [`maxjchuang/xiaozhi-music-mcp`](https://github.com/maxjchuang/xiaozhi-music-mcp) / [Navidrome MCP 桥接](https://www.hiozjl.fun/2026/05/05/%e8%ae%a9-esp32-%e8%af%ad%e9%9f%b3%e5%8a%a9%e6%89%8b%e6%92%ad%e6%94%be-nas-%e9%9f%b3%e4%b9%90%ef%bc%9anavidrome-mcp-%e6%a1%a5%e6%8e%a5%e5%ae%9e%e8%b7%b5/) | ESP32 直拉局域网 MP3 流，带歌词 | 依赖刷开源固件提供 `play_url`；且 [Navidrome](https://www.navidrome.org/docs/developers/subsonic-api/) 面向纯音乐，播客接口 501 未实现，自带网页不保存有声书断点。 |
| 电子书逐句 TTS MCP | [`Porfiry-Petrovich`](https://github.com/saabst/Porfiry-Petrovich-Xiaozhi-MCP-ESP32-S3-DeepSeek-API) | 支持 EPUB/TXT 书签断点 | 适合大人听文字书；对低龄幼儿，真人柔和音频远好于机械 TTS（仅可辅助古诗校对文本）。 |
| **Audiobookshelf + 薄适配层（选用）** | [`advplyr/audiobookshelf`](https://github.com/advplyr/audiobookshelf)（以及未来可接 [Music Assistant](https://www.music-assistant.io/music-providers/audiobookshelf/)） | 自带网页/手机 App、多书库分类、播客 RSS、多用户跨重启 SQLite 进度与标准 REST API；未来接 Home Assistant 无需迁移 | 现有 [`ni-c/audiobookshelf-mcp`](https://github.com/ni-c/audiobookshelf-mcp) 等只做查库不负责推流给 1.5.1，因此仍需在 `stackchan-hub-patches` 保留薄拉流/定位/语音路由胶水。 |

## 三、低龄阶段（0–2 岁，约 1 岁）内容边界与三类库规划

结合家庭现阶段处于低龄启蒙期（0–2 岁，约 1 岁），内容组织不追求「海量自动抓取」，而以**短时长、温和节奏、家长先抽听审核**为核心：

- **儿歌 / 音乐**：沿用现有独立网易云账号 broker（`127.0.0.1:16701`）。
- **中文故事（Audiobookshelf `story` 库）**：优先放入家长抽听过的短篇哄睡故事（1–5 分钟）或家人自录故事；后续回家确认家中实体故事机是否有正常数据线/TF 卡导出能力后再决定是否迁入（不拆机、不绕过加密）。
- **中文古诗词（Audiobookshelf `poem` 库）**：精选低龄启蒙短诗（如五言绝句），优先真人/家长朗读录音，或人工校对多音字与断句后的离线静态音频；不让在线 LLM 临场背诗。
- **英语启蒙（Audiobookshelf `english` 库）**：
  - 本次已实测确认两个公开来源的可用入口：
    1. **LibriVox 官方 JSON API**：`https://librivox.org/api/feed/audiobooks?genre=Children's Fiction&format=json` 与 `https://librivox.org/api/feed/audiotracks?project_id=353&format=json`（例如《伊索寓言》卷 1 返回 25 集，每集约 44–155 秒，可直接抽听筛选短篇）。
    2. **Storynory 官方播客 RSS**：`https://www.storynory.com/feeds/stories` 直接返回有效播客 XML（2026 年 11 月仍有更新，内含 4–6 分钟 `Small Stories` 及童诗）。
  - 对约 1 岁阶段，仍以极短、温和、重复感强的英语童谣/小短篇为主，通过 `max_duration_by_category` 过滤掉 15–20 分钟的大童长篇或惊悚题材。
- **音量与时长硬护栏**：在配置中为儿童库提供独立 `max_duration_by_category`（样例：`story: 300s`、`poem: 180s`、`english: 300s`）与 `max_volume`（样例：`60`）上限。

## 四、薄适配层与跨重启进度设计

实现位于私有代码库 `keyapi/stackchan-hub-patches` 分支 `codex/audiobookshelf-adapter`（离线，未部署到 `babu`）：

1. **回环隔离与零凭据落盘**：
   - `AudiobookshelfClient` 与 `LocalLoopbackMediaHttp` 强制只允许回环地址（`127.0.0.1` / `localhost` / `::1`），API Key 仅从环境变量 `STACKCHAN_ABS_API_KEY` 读取，不写入配置文件、Git、日志或 `repr()`。
   - `POST /api/items/:id/play` 返回的 `audioTracks[].contentUrl` 强制校验为同源相对路径（无 `..`、无查询串、无外链），杜绝 SSRF 与路径穿越。
2. **流式定位与 60ms 帧精确进度同步**：
   - `FfmpegFrames` 增加受检 `start_seconds`（输出侧 `-ss`，兼容管道流式输入）与可配置 `max_track_seconds` / `max_media_bytes`。
   - `AudiobookPlayer` 按每帧 60ms Opus 包精确累计 `currentTime`：每 15 秒（250 帧）节流 `POST /api/session/:id/sync`；暂停立即 `sync`；停止/换集/断线在 `finally` 保护块内必定执行 `POST /api/session/:id/close`；正常 EOF 或距结尾不足 5 秒时额外调用 `PATCH /api/me/progress/...` 标记 `isFinished=true`（弥补 ABS `/sync` 不会自动标完播的限制）。
   - 跨重启续播（`GET /api/me/items-in-progress` + `GET /api/me/progress/...`）自动回退 3 秒起播（`max(0, currentTime - 3)`），并支持多文件分段定位。
3. **确定性语音路由与访客隔离**：
   - `router.py` 新增故事/古诗/英语点播与「继续听上次的故事/古诗/英语」正则路由，不经 LLM 或 Hermes；与现有音乐/儿歌在单喇叭上严格互斥，暂停/续播/下一首/停止/音量自动转发给当前活动播放器。
   - 显式 `guest` 上下文禁止读取家庭收听进度（`guest_denied`），且播放时从 `0.0` 起播、不回写任何进度。建议在 Audiobookshelf 为客厅建立专用非管理员用户（如 `family_kids`），只开放儿童精选库。

## 五、本轮验证与尚未完成

- **已验证（离线）**：私有代码库 `codex/audiobookshelf-adapter` 上本机 `python -m unittest discover -s tests` 122 项通过（10 项按环境跳过，含新增 13 项 ABS 安全/定位/跨重启续播/低龄过滤/访客隔离/路由互斥测试）；`node --test tests/account_server.test.cjs` 10 项通过。
- **尚未验证**：
  - 尚未在 `babu` 安装或启动 Audiobookshelf，未修改运行中的语音暂存（PID 164423）、账号 broker（PID 163036）或原 Hub（PID 22781）。
  - 真实设备音乐物理实测（扬声器、播放中拾音、暂停续播、下一首、自然接歌）仍待用户在场执行。
  - 家中实体故事机品牌型号及是否具备合法数据导出能力，待用户回家查看后确认。
