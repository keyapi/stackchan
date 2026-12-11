---
okf: v0.1
type: Log
title: 变更日志
timestamp: 2026-12-07
---

# 变更日志

## 2026-12-11

- **喇叭从默认 70 调到 100**：破音和卡顿基本消失后音量仍小。设备工具在 Hub 里以去点号的登记名保存，用带点原名调用会报工具不存在，功放停在 70。改用登记名设到 100，读回 before=70、after=100，用户确认变大。6 dB 余量和供帧修正保留。见[喇叭音量](research/2026-12-11-speaker-volume.md)。

## 2026-12-10

- **核对早晨你好无声**：08:18 暂存已识别「你好你好」并在服务器侧发完回复，物理输出仍被 `device_output_muted=true` 挡住。08:22 后设备 WebSocket 断开，ping 仍通但延迟约 280–480 毫秒。未解除静音、未远程播放、未改原 Hub 或账号。见[早晨无声检查](research/2026-12-10-morning-silence.md)。

## 2026-12-09

- **供帧与数字增益修正先在副本验证**：调研固定媒体时钟、有界缓冲和编码前浮点余量，新增候选、信号门禁与静音回退工具。本机147项回归（11跳过）通过；3dB真实方波仍削顶，6dB复测期间babu离线，尚未更新暂存或完成现场回归。原Hub/账号不动，不重扫或远程放音，见[音频候选与未验证项](research/2026-12-09-audio-pacing-headroom.md)。

- **按授权配置暂存自启并离线排查音频**：新增两个独立用户单元、前台监督/故障重启和boot_id进程记录；两次启动检查通过，账号原凭据恢复有效，原Hub及单元/代码不变。物理输出保持静音，没有播放、设备MCP或重扫。归档晚间未提交代码并以合成Opus/假WS测得数字增益衰减和供帧累计延迟，保留物理根因未知，见[自启与音频审计](research/2026-12-09-autostart-audio-audit.md)。

- **只读接续晚间音乐测试**：记录用户反馈的识别错误、声音小/破音及未复测状态；确认babu今晨重启、原Hub运行而两暂存端口关闭。保存未进Git的四模块至本机忽略目录，识别采样率取值、数字增益100与测试play自动硬件音量85等变化，不把它们当成已修复。更新[接续记录](research/2026-12-09-physical-audio-followup.md)，未启动/修改服务、未远程放音、未要求重扫。

## 2026-12-08

- **补充小宇宙调研核查与 Google 方案复核**: 逐项核实小宇宙公开 RSS 与社区逆向仓库——实测免登录免代理直连 Apple iTunes Search API 可获取小宇宙官方公开 RSS（如《忽左忽右》`https://feed.xyzfm.space/cv4bkgpuglwp`）；核查确认 `rrrrrredy/xiaoyuzhou-podcast` 实为转写 Skill、`MosesHe/xiaoyuzhoufm-mcp` 需短信登录、`ultrazg/xyz` 明确警告第三方登录有封号风控，故不走账号登录态。列出接入 1.5.1 管道的四个工程坑（`.m4a` 非 faststart `moov` 进 `pipe:0`、HTTP 302 重定向、50–150 MB 长音频上限、长播客强断点需求），确认与儿童内容合并纳入 Audiobookshelf（原生 iTunes/RSS 订阅与本地下载）可直接规避；仍保持暂缓部署，待回家物理实测后再决定。同步更新 [调研与设计](research/2026-12-08-children-catalog-and-progress.md)、[调研索引](research/index.md) 与接手说明。
- **更新**: 补充 babu 只读资源核查（Ubuntu 24.04.3 / 5.1 GiB 可用内存 / 90 GiB 磁盘 / 未装 Docker / 三进程 RSS 账单）、Audiobookshelf 定位取舍与暂缓部署决策、会话经验沉淀，以及新增后续调研项「小宇宙是否能合规接入」。同步更新 [调研与设计](research/2026-12-08-children-catalog-and-progress.md) 与接手说明；保持原 Hub 与运行暂存原样。

- **喜马拉雅核查与Audiobookshelf薄适配离线实现**: 只读复核babu原Hub(22781)/语音暂存(164423)/账号broker(163036)全部与交接基线一致；核实喜马拉雅开放平台个人不支持API与智能硬件、企业服务端API亦不再直接返回音频播放地址，短期不接喜马拉雅。对比小智内置play_music、刷机Navidrome、电子书TTS与Audiobookshelf后，选定Audiobookshelf做故事/古诗/英语及跨重启进度后端，并在私有代码库新分支 `codex/audiobookshelf-adapter`（提交 `0ef9143`）完成回环薄适配、ffmpeg `-ss` 定位、0-2岁低龄时长/音量护栏、访客隔离与确定性语音路由；本机122项Python测试（10跳过）与10项Node测试通过。未部署babu、未启动ABS、未放音。新增[调研与设计](research/2026-12-08-children-catalog-and-progress.md)。

- **网易云账号路径与405复核**: 相同匿名GET自行恢复200，不能认定HTTP方法错误；新增缓存、串行请求和405/429/-460/-7冷却。用户妻子扫码后后台登录有效，修二维码轮询误报失效；仅在独立账号broker保管Cookie，现有Hub改接有限本机接口。取歌weapi验证完整冬雨/小兔子音源，账号原生WS模拟点播/12首儿歌连播/控制/取消通过，全程无远程物理放音。最终暂存164423、账号broker163036，恢复此前出声偏好，原Hub22781及散列不变。新增[账号和内容源复核](research/2026-12-08-music-provider-auth.md)，对照Google提供三仓实际匿名/ResourceLink/音频封装前提；喜马拉雅等仍待正式接入，未导Cookie。

- **在线儿歌点播与动态连播**: 暂存改为在线标题搜索、儿童来源优先与替代可播版本、12首批次去重分页和自动换曲，补同WS搜歌取消、来源失败有界退出。100项本地测试（10跳过）、babu49项离线测试通过；真实在线模拟曾点播与短样本连播通过，随后匿名搜索持续code405，最新版本稳定性未验收。最终暂存149739恢复此前授权的出声偏好，无远程物理放音，原Hub22781及散列不变。新增[儿童内容调研](research/2026-12-08-children-audio.md)，区分正规内容平台、下载候选与实体故事机未知导出能力；未登录/下载曲库。

- **按授权解除暂存静音**: 用户仍在外，先检查无活动WS连接，再仅重启暂存到PID141653并确认device_audio_muted=false，未主动触发播放；原Hub/PID/启动时间及三文件SHA不变。开着AI.AGENT与当前WS通道在线不是同一观察项，不据此判断设备关机。新增[物理测试清单](reference/music-physical-test.md)，涵盖自然放歌澄清、冬雨、暂停续播、儿歌换版和页面停止后备。
- **更新暂存放歌修复并静音回归**: 用户授权外出时更新，旧暂存92943备份后仅替换四模块，新暂存122371启动；物理输出默认静音，受限独立模拟客户端五项原生WS用例通过，无内部标记朗读。原Hub22781、启动时间及三文件SHA不变。当前机器人未连接，与更新前一致；回家需先解除暂存静音再物理测试，不改OTA。见[部署记录](research/2026-12-08-staging-fix-deployment.md)。
- **确认真实暂存接入并定位放歌失败**: 08:38:32真实设备hello及当前在线状态证明已切到16698/16699；自然说法“能给我放个歌听吗”漏路由，普通模型的内部play_music标记被TTS朗读。副本补自然表达、无歌名澄清与跨chunk标记拦截回归；用户外出，未更新/重启运行暂存或远程放音。见[故障记录](research/2026-12-08-first-device-music-failure.md)。
- **准备独立设备暂存与可逆接入**: 核实已配网1.5.1的Advanced可反复改OTA，无须Factory Reset；连接超时进入热点保留SSID，用户选择临时关2.4GHz，babu已确认有线。独立16698/16699进程启动，固定无升级OTA合成POST、16kHzWS握手和原16688回退响应通过，未改原Hub。第一轮仅短问答和音乐，设备真实接入仍待用户完成。见[调研](research/2026-12-08-device-staging-access.md)与[回退手册](reference/device-staging-cutover.md)。
- **真实隔离验证Hermes与在线音乐**: 确认历史设备hello为16kHz/单声道/60ms、无aec声明；新音乐路径补齐16/24kHz适配。通过Landlock隔离的真实模型和web_extract、冬雨/两只老虎在线音源、两采样率编解码、完整曲目EOF及真实流控制检查；发现Hermes oneshot仍启独立gateway，补所有权锁和退出确认。暂存gateway与临时凭据已清理，原Hub文件散列/PID/启动时间未变，设备保持关闭。见[真实暂存验证](research/2026-12-08-staging-validation.md)和[晨间步骤](reference/morning-validation.md)。
- **归档 Hub 定制代码并准备副本实现**: 通过 SSH 只读确认上游为 justhalfbit/xiaozhi-hub-server，记录三候选提交的版本歧义，导出三文件至独立私有库 keyapi/stackchan-hub-patches；补丁预检及字节散列复现通过。副本准备持久 Hermes 任务/CLI worker、明确委派路由、网易云兼容在线点歌与家长儿歌队列、Opus 下行和可选 Hub 接口补丁。61项离线测试在WSL全部通过；真实身份/通知、在线账号、编解码与设备播放未验证。复核生产三文件散列、PID及启动时间未变，不动服务或设备。见[归档与实现记录](research/2026-12-08-hub-archive-and-offline-implementation.md)。

## 2026-12-07

- **连通 babu SSH 并只读核查基线**: 用户添加专用公钥后测试成功，主机名 Babu；确认 Hub 非 git 目录且服务 active/running，读取三文件 SHA-256 并静态解析，定位 Hermes `v0.23.6` / `a6d60ed`。保存[现场基线](reference/babu-ssh-baseline.md)，更新接手说明以免按过期手册重复部署。未读取秘密配置，未修改服务器、服务或设备，未运行 Hermes 或音乐。
- **跟进晚间 Hub 实机接通后的委派与音乐需求**: 新增[家里 Cursor 代码归档指令](reference/cursor-hub-code-archive.md)，要求独立仓库保存三文件、确认精确 Hub 基线、导出脱敏和副本补丁检查，不动运行服务；新增[异步委派与歌曲儿歌调研](research/2026-12-07-hub-delegation-and-music.md)，区分粘性模型切换与持久后台任务，核查 Hermes Runs/CLI、MCP 音乐资源协议、Music Assistant 和 WS Opus 出口。将在线点歌/儿歌及播放控制纳入近期验收，列明当前 Hub/1.5.1 的全部适配缺口。本轮仅研究与本地文档，无服务器、设备、账号或音乐播放操作。
- **准备P1最小语音部署**: 新增[单服务部署手册](reference/p1-local-deployment.md)、固定源码导出与配置预检、Compose／Dockerfile模板、模型文件清单与OTA离线／显式探测工具。源码确认function_call空数组仍会进入工具路径，因此P1空工具闲聊改用nointent，nomem保持无长期记忆；同一受限配置覆盖默认／自定义文件以防合并回默认插件，固件目录只读且必须完全为空。仅本地准备和离线／mock检查，没有构建镜像、启动服务、连接设备或babu。
- **完成P0本地准备**: 依照整体推荐固定公开小智／Hermes／1.5.1源码提交与11个来源文件SHA-256，记录镜像候选digest和未验证门槛；定义家庭接口v0与Hermes官方Runs候选映射，准备12项需求对应48个合成场景、26条消息正反例，以及离线校验工具和防误通过回归检查。新增[回家交接](reference/home-handoff.md)，特别要求连接设备前核查OTA POST不下发固件；没有操作设备、babu、Docker服务或真实账号。调研先提交推送至 `codex/family-assistant-p0`，P0产物独立保存。
- **整体架构与落地计划**: 新增[整体框架对比](research/2026-12-07-family-assistant-architecture.md)与[分阶段计划](plans/2026-12-07-family-assistant-rollout.md)，比较小智、Assist/Wyoming、LiveKit、Pipecat、Mem0、Letta、LangGraph、Temporal、n8n、Dify 与 Hermes 的适用边界。建议小智语音 + 家庭授权／原始事件库 + 隔离的 Hermes 异步执行；明确 profile 不构成租户安全边界、客厅播报另需授权、成长原文先持久化。补充请求级确认、恢复／去重、技能产物与阶段验收及未验证项。只更新文档，未改代码或配置、未操作设备或服务器，未提交、未推送。
- **调研快问接口**: 新增[快问轨](research/2026-12-07-quick-questions.md)，推荐和风实况／日预报二选一、高德有界交通查询，以及待整理审核的本地养育 FAQ。写明交通权限前置条件、通州覆盖范围澄清、超时短答、不推荐做法和本机未验证项；只更新文档，未接设备或服务器，未提交、未推送。
- **补上产品需求**: 写明客厅多人家庭助理、快问、孩子成长记忆、长程任务和以后的智能家居。给出可平行调研的分轨。此前仓库只有固件路线，平行 agent 看不出会有这些需求。
- **建立评估**: 记录官方 1.5.1 烧录结果，以及自建小智服务、stackchan-mcp、Hermes-StackChan、云端语音加本地委派四条路线的对比。结论是先不换固件，用 1.5.1 配网热点指向家里的 `xiaozhi-esp32-server`，并把 Hermes 的慢任务移出语音回合。
