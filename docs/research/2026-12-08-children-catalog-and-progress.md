---
okf: v0.1
type: Research
title: 喜马拉雅与小宇宙接入核查、儿童内容目录及跨重启进度设计
description: 核实喜马拉雅开放平台与小宇宙接入边界，对比社区开源方案，评估 babu 资源与内存账，形成 Audiobookshelf 薄适配离线实现与暂缓部署决策。
date: 2026-12-08
last_updated: 2026-12-08
applies_when:
  - "评估喜马拉雅、小宇宙或第三方音频/播客平台接入 StackChan 1.5.1 时"
  - "决定故事/古诗/英语目录、大人播客与跨重启续播要不要部署 Audiobookshelf 或 Docker 时"
  - "核对 babu 内存占用、双 Hub 暂存隔离、M4A 管道 moov 限制或 0-2 岁低龄音频边界时"
tags: [children-audio, audiobookshelf, ximalaya, xiaoyuzhou, podcast, progress, family-assistant, babu]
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

## 一（续）、小宇宙（Xiaoyuzhou FM）接入核查与 Google 方案复核

针对用户在 Google 调研得到的小宇宙接入建议（公开 RSS 路线 + 社区 API/MCP 路线），逐项核查了官方/公开接口和原仓库源码：

| 候选 / 说法 | 源码与接口实测核查结果 | 本项目取舍 |
|---|---|---|
| **Apple iTunes Search API → 公开 RSS** | **属实且最稳**。已实测直连 `https://itunes.apple.com/search?media=podcast&country=cn&term=忽左忽右`，免登录免代理返回小宇宙官方托管 RSS：`https://feed.xyzfm.space/cv4bkgpuglwp`（662 期，持续更新）。 | **首选路径**。零风控、零账号密码、标准播客协议；仅覆盖公开免费节目，付费/会员专享单集没有公开直链。 |
| 小宇宙网页 `og:audio` / `__NEXT_DATA__` | **属实但有硬上限**。单集分享页确实含 `media.xyzcdn.net` 的 `.m4a` 直链，但节目页**最多只公开最新 15 集**、无匿名分页（参考 [`Q1NgYuNn/xyz2rss`](https://github.com/Q1NgYuNn/xyz2rss)）；密集请求会触发 503，页面改版即失效。 | 仅作单集链接补充，不做主力目录。 |
| [`rrrrrredy/xiaoyuzhou-podcast`](https://github.com/rrrrrredy/xiaoyuzhou-podcast) | Google 将其当作播客播放方案引用，**实际定位有偏差**：它是 OpenClaw 的「iTunes→RSS 下载 + `faster-whisper` 离线转写总结」Skill，并非小智播放适配器。但其文档确认了 RSS `enclosure` 必须跟随 302 重定向。 | 不用于播放；吸取其 302 重定向经验。 |
| [`MosesHe/xiaoyuzhoufm-mcp`](https://github.com/MosesHe/xiaoyuzhoufm-mcp) | Go 写的 MCP 服务，**并非免登录**：README 明确要求首次用手机号 + 短信验证码登录并保存 `token.json`，且仅提供搜索/元数据工具，不负责推流播放。 | **不采用**（账号风控风险）。 |
| [`ultrazg/xyz`](https://github.com/ultrazg/xyz) | Go 逆向全量 API，README 顶部红框明确警告：**「通过第三方登录会使小宇宙账号遭到风控或封禁」**。 | **不采用账号登录态**。 |

### 接入我们现有 1.5.1 链路时的 4 个真实工程坑（Google 回答未覆盖）

本项目由 `babu` 上 Python 服务端用 `ffmpeg` 解码转 16kHz/单声道/60ms 裸 Opus 经 WS 推给官方 1.5.1（不给设备发 HTTP MP3 URL，不刷机）。若把小宇宙外链直接喂进现有网易云通道，会遇到四个具体问题：

1. **`.m4a` 进 `ffmpeg -i pipe:0` 的 `moov atom` 坑**：MP4/M4A 若非 faststart（`moov` 原子在文件末尾），不可 seek 的标准输入管道 `pipe:0` 会导致 `ffmpeg` 直接报错失败。
2. **HTTP 302 重定向**：播客 RSS 的统计跳转和音频 CDN 普遍走 302，而当前 `MediaHttp` 为防 SSRF 强制仅允许 HTTP 200；直连外链需要改为有界重定向（限 2–3 跳，每跳重验 HTTPS 与公网 IP）。
3. **时长与文件上限**：现有音乐硬上限为 `720 秒 / 32 MB`，小宇宙单集常为 40–120 分钟 / 50–150 MB，需按播客类别单独放宽。
4. **长播客把跨重启断点变成真刚需**：1 岁宝宝的 2 分钟短儿歌不急需秒级断点，但大人听 1 小时小宇宙播客必须要有跨重启续播。

### 对整体选型的影响

- **把「宝宝内容 + 大人小宇宙公开播客」合并考虑后，Audiobookshelf 的价值显著放大**：Audiobookshelf 原生内置 Apple iTunes 播客搜索、订阅 `feed.xyzfm.space` 等公开 RSS 并自动下载到本地磁盘；本地文件播放可彻底绕开 `.m4a` 管道 `moov` 坑与外链 302 坑，手机 App（通勤听）与客厅 StackChan 共享同一份断点进度，且**不必为小宇宙额外运行逆向 API 服务**（直接复用已有 `codex/audiobookshelf-adapter` 增加 `podcast` 书库即可）。
- 当前仍保持**先不部署**；回家完成音乐物理实测、看清故事机实物并确认家庭是否要把大人播客一并纳入后，再决定启动 Audiobookshelf。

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

## 五、babu 资源实测、内存账与暂缓部署决策

2026-12-08 对 `babu`（`100.82.117.47`，Ubuntu 24.04.3 LTS `x86_64`）只读检查结果：

| 项目 | 现场实测值 | 说明 |
|---|---|---|
| 总内存 / 当前可用 | 7.6 GiB / **5.1 GiB** | 余量充足，但仍应控制常驻进程数与维护面 |
| 磁盘可用空间 | **90 GiB**（`/` 116G，已用 19%） | 足够存放家庭音频或自托管库 |
| 当前三进程 RSS | 原 Hub `22781` 447 MB；语音暂存 `164423` 405 MB；网易云账号 broker `163036` 115 MB | 两份 Hub 只是暂存隔离期临时并存，正式切换后只留一份（~400–450 MB）；broker 为 Node/V8 常驻 |
| 容器与媒体工具 | **未装 Docker / Podman**；已有 `ffmpeg` / `ffprobe`（`~/.hermes/tools/ffmpeg-9.0.1-linux-x64/bin/`） | 端口 `13378` 空闲；若装 Audiobookshelf 可直接用官方 Ubuntu `amd64` 包（如 `v2.38.0`）或免 `sudo` `dpkg-deb -x` 解包，**不必单为它装 Docker**（Docker 引擎本身还会多占约 100–150 MB） |

**为什么先不部署 Audiobookshelf（明确决策）**：

1. **定位边界**：Audiobookshelf 本身不负责语音识别、网易云或推流到 1.5.1（这些全由 Hub / `assistant_bridge` 完成），它只负责「家长网页/手机 App 管理 + 播客 RSS 自动拉取 + 跨重启/跨设备续播进度」，常驻约 120–200 MB。
2. **低龄阶段现实需求**：0–2 岁阶段以 1–3 分钟短儿歌/古诗/哄睡音频为主，精确到秒的长篇断点并非眼下强刚需；若回家确认只是几十个本地文件且不需要手机 App 管理/同步，普通分目录即可（0 额外常驻进程）。
3. **单一变量原则**：回家首次音乐物理实测前，保持 `babu` 运行中的语音暂存（PID 164423）停在已模拟通过的 `codex/music-provider-auth`，不提前改代码或新增常驻服务，便于精准定位真实扬声器与拾音表现。

## 六、经验沉淀（供后续 Agent 避坑）

### Context
在网易云账号音乐完成 WS 模拟后，推进喜马拉雅正式接入核查、故事/古诗/英语目录及跨重启进度设计；期间用户及时追问「是否已有标准开源方案」「`babu` 内存账与 Audiobookshelf 的真正目的」，避免了盲目造轮子和提前过度部署。

### Guidance
- **先查现成标准开源方案，再决定自己写多少**：目录管理、RSS 订阅、多用户跨重启进度不要自己手写 JSON + SQLite 后台；但也要诚实区分「开源后端能替代什么」和「StackChan 1.5.1 裸 Opus 出口仍需要的薄胶水」。
- **部署前先只读核对目标机环境与内存账**：本次提前只读发现 `babu` 没装 Docker、已有 `ffmpeg/ffprobe`、可用内存 5.1 GiB 且双 Hub 只是临时隔离态，避免了按 Docker 假设直接下发命令。
- **不把喜马拉雅、Google 调研占位脚本或逆向 Cookie 当可行前提**：先查官方开放平台条款，确认个人不支持 API、企业 API 也不给裸音频地址后，果断止损。
- **先跑物理验收、看清家中故事机实物，再决定是否常驻新服务**。

### Why This Matters
既避免了重复造轮子，也避免了在还没摸清真实使用习惯（故事机文件量、是否用手机 App 管理、1.5.1 拾音实效）之前给 `babu` 堆砌额外常驻进程或 Docker 维护负担。

### When to Apply
后续评估任何新音频源（如**小宇宙**）、新媒体后端或准备在 `babu` 新增常驻服务前，均应先走「官方合规核查 → 社区标准方案对比 → `babu` 资源与变量隔离评估 → 离线验证」顺序。

## 七、本轮验证与后续待办

- **已验证（离线）**：私有代码库 `codex/audiobookshelf-adapter`（提交 `0ef9143`）上本机 `python -m unittest discover -s tests` 122 项通过（10 项按环境跳过，含新增 13 项 ABS 安全/定位/跨重启续播/低龄过滤/访客隔离/路由互斥测试）；`node --test tests/account_server.test.cjs` 10 项通过。
- **尚未执行 / 未验证**：
  - **已明确暂缓部署**：未在 `babu` 安装 Docker 或 Audiobookshelf，未修改运行中的语音暂存（PID 164423）、账号 broker（PID 163036）或原 Hub（PID 22781）。
  - 真实设备音乐物理实测（扬声器、播放中拾音、暂停续播、下一首、自然接歌）仍待用户在场执行。
  - 家中实体故事机品牌型号及是否具备合法数据线/TF 卡导出能力，待用户回家查看。
  - **小宇宙后续落地待确认**：公开 RSS 路径（iTunes Search API → `feed.xyzfm.space` 等）已完成首轮核查；待确认家庭常听节目哪些有公开 RSS、是否与宝宝音频统一纳入 Audiobookshelf（若启用，则在 `codex/audiobookshelf-adapter` 增加 `podcast` 分类并放宽播客单集时长/字节上限）。

