---
okf: v0.1
type: Reference
title: 接手说明
description: 回家后的 Agent 从这里接着做，不要重复烧录或改去 1.6.2。
timestamp: 2026-12-07
---

# 接手说明

## 最新现场：12月11日音量已到 100，静音保持关闭

先读[喇叭音量](docs/research/2026-12-11-speaker-volume.md)。用户已听过《大约在冬季》：破音和卡顿基本消失，功放从默认 70 设到 100 后音量变大。调用设备 MCP 必须用登记名（点号已换成下划线），不能用带点的原名。6 dB 余量和前 6 帧供帧留在语音暂存上。不要重新静音，不要刷固件，不要跑 `release_audio_staging.py`，不要用私有库 `codex/audio-pacing-headroom` 的已推送文件覆盖现场 `device_staging.py`（那里还没有登记名修复）。原 Hub 和账号 broker 不动。OTA 继续返回 1.5.1 和空固件地址。

## 历史：12月10日早晨你好无声，静音门当时关着

先读[早晨无声检查](docs/research/2026-12-10-morning-silence.md)。babu 于 08:16 重启后，原 Hub PID 1282、账号 broker PID 1321、语音暂存 PID 2655 都在。08:18 暂存听清「你好你好」并在服务器侧发完回复，但 `device_output_muted` 当时为 true，喇叭不会出声。08:22 后设备 WebSocket 断开，08:28 时未连上；设备地址仍可 ping，延迟约 280–480 毫秒。没有解除静音，没有远程播放。这段不是当前状态。

## 历史候选：12月9日供帧/增益修正，当天尚未更新暂存

先读[媒体时钟、缓冲与增益调研](docs/research/2026-12-09-audio-pacing-headroom.md)。私有代码独立分支codex/audio-pacing-headroom（基于6c8d551），147项本机Python回归、11跳过，文件恢复演练通过。固定60ms时钟、预填3/最多8包、浮点6dB候选余量与关闭自动补偿的limiter、取消自动硬件85、静音HTTP控制门禁均在副本。3dB方波真实Opus仍削顶而拒绝发布；6dB Linux结果未取回。

babu在验证期间离线，Tailscale最后在线约11:10、SSH超时；未完成候选真实编解码/账号整曲与更新后原生WS回归，未更新或重启暂存。不要说已修好或直接解除静音。连接恢复后按私有库docs/audio-pacing-headroom.md完成门禁，release_audio_staging.py只覆盖三个模块、只重启语音暂存、失败回退仍静音。原Hub/账号单元/凭据不动，不重扫，不整仓部署ABS，不远程播放。下方在线基线是掉线前历史状态。

## 历史：12月9日两暂存开机自启，当时保持物理静音

这段是 12 月 9 日。静音后来已按用户要求打开，音量以文首 12 月 11 日记录为准。用户授权自启且当时不远程放音。读[自启与音频离线排查](docs/research/2026-12-09-autostart-audio-audit.md)。`stackchan-account-staging.service`和`stackchan-voice-staging.service`均enabled/active，Linger本来已开启；启动和仅重启两服务均通过，账号验证true、原Cookie文件未变，不重扫。原Hub仍PID1299、启动时间及三文件/单元散列不变。新服务MainPID22093/22113为父启动器，可能随重启变化。补了网络等待、WS端口就绪检查、保存会话有限退避复核及后来点歌惰性复核，不走新二维码流程；13项Node含网络失败和退出竞态检查通过。

现在语音暂存device_output_muted=true，用户回家明确开始实测前不解除，不远程播放或调硬件音量。以后只用systemctl --user管理这两个新单元，不再用旧launcher --stop。未重启整机验证冷启动。

四份晚间模块已归档为私有代码库provenance/home-cursor-audio-20261208，不覆盖本地Audiobookshelf增量或现场模块。真实Opus离线合成检查：16/24k输入均能正确解码16k、无削顶；数字30/100编码前幅度比约0.3；模拟每包3ms发送延迟导致63ms间隔、1000包累计慢2.997秒，供帧节奏为候选原因而非物理定论。未启用自动硬件85修复。

上述无削顶指半幅合成信号；近满幅32000信号在增益100时出现解码削顶，80在本组无削顶，不可将80当通用修复。固定时钟候选仅在内存比较，3ms延迟下偏差降至-6ms，未部署。代码分支codex/staging-autostart-audio-audit，包含新单元、启动器、自启证据和离线审计。

私有代码已提交推送6c8d551；主文档也在同名分支，不合并或覆盖main。129项本地Python（10跳过）及13项本地/babu Node检查通过。Git中不含Cookie或私有配置，未提交原有Google Drive同步工作。

## 最新现场：12月9日重启后暂存未运行，物理音频验收未通过

先读[晚间物理测试与未归档音频修改](docs/research/2026-12-09-physical-audio-followup.md)。用户反馈识别错误、音乐声音小且破音，未继续复测；机器人已关闭。babu今天07:36重启，原Hub active/PID1299、16688/16689；旧语音暂存190942及账号broker163036均不存在，16698/16699/16701无监听。账号凭据文件仍在、600权限，尚未重验，不要求重扫。

现场四模块有未进Git的晚间修改，已只读备份至私有代码库忽略目录private/recovered-20261209，不能用本机Audiobookshelf分支直接覆盖：新增别名/点歌句式、采样率取值调整、数字增益100，以及测试play前自动将较低硬件音量调到85的逻辑。不要远程触发play或直接恢复这些高音量设置；先审查补丁和测试记录，再决定离线排查。此轮没有修改或启动任何服务、没有远程放音。下方旧PID和模拟通过是历史记录，不是物理验收通过。

## 最新离线增量：喜马拉雅核查、Audiobookshelf 薄适配与跨重启进度（未部署）

本次接手先对 `babu` 完成只读复核：原 Hub（PID 22781 及三文件 SHA）、语音暂存（PID 164423，16698/16699，`device_audio_muted=false`）、网易云账号 broker（PID 163036，127.0.0.1:16701，`authenticated=true`）与本地 SSH 转发（PID 17136）均与交接一致，未修改服务器、未远程放音、未重扫。

读[喜马拉雅接入核查、儿童目录与跨重启进度设计](docs/research/2026-12-08-children-catalog-and-progress.md)：
- **喜马拉雅官方路径核实**：个人开发者不支持 API 与智能硬件；企业服务端 API 也不再直接返回音频播放地址，须用官方 SDK + 数据回传。短期不接喜马拉雅，不执行复制 Cookie 或刷机方案。
- **小宇宙接入核实**：**可合规接入公开节目，且比喜马拉雅容易得多**。已实测直连 Apple iTunes Search API（免登录免代理）可拿到小宇宙官方公开 RSS（如《忽左忽右》`https://feed.xyzfm.space/cv4bkgpuglwp`）；**不采用** Google 提到的逆向登录方案（`MosesHe/xiaoyuzhoufm-mcp` 需短信登录、`ultrazg/xyz` 明确警告第三方登录有封号风控；`rrrrrredy/xiaoyuzhou-podcast` 实为转写 Skill）。直连 `.m4a` 外链存在管道 `moov atom`、302 重定向、50–150 MB/长时长上限与断点续播刚需；若与宝宝内容一并纳入 Audiobookshelf（原生支持 iTunes 搜播客 + RSS 下载本地 + 手机/客厅共享断点），可顺带一并解决，无需再跑单独的小宇宙服务。
- **标准开源选型**：故事/古诗/英语目录、大人公开播客与跨重启断点续播采用自托管 [Audiobookshelf](https://github.com/advplyr/audiobookshelf)（网页/手机管理 + RSS + 多用户 SQLite 进度），结合家庭低龄启蒙阶段（0–2 岁）设置短时长与音量上限。
- **离线代码已落新分支（已决定暂缓部署到 babu）**：私有代码库 `keyapi/stackchan-hub-patches` 分支 `codex/audiobookshelf-adapter`（PR #1，最新 `e1f29d1`，基于 `codex/music-provider-auth` @ `fa745cb`）新增回环 Audiobookshelf 薄适配、`FfmpegFrames` 定位（`-ss`）、故事/古诗/英语/续播确定性路由及访客隔离；本机 122 项 Python 测试（10 跳过）、10 项 Node 测试通过。文档分支 `codex/children-catalog-progress`（PR #2，基于 `codex/music-account-handoff` @ `1a467ed`），未合并 `main`，保留远端 `main` 的 `53e0ddb` 与工作区未提交的 Google Drive 同步文件。
- **`babu` 资源只读复核与暂缓部署结论**：`babu` 为 Ubuntu 24.04.3 LTS (`x86_64`)，可用内存 5.1 GiB / 磁盘 90 GiB 空闲，**未装 Docker/Podman**（已有 `ffmpeg/ffprobe`，端口 `13378` 空闲）；当前原 Hub 447 MB + 语音暂存 405 MB（暂存隔离期临时双份）+ 账号 broker 115 MB。**明确暂不部署 Audiobookshelf、不装 Docker**，先保持现网与暂存原样。
- **下一步**：① 用户回家在机器人旁按[音乐实测清单](docs/reference/music-physical-test.md)验收真实扬声器与播放中拾音；② 查看家中实体故事机型号及是否有合法导出接口，并结合是否把小宇宙公开播客（40–120 分钟强断点需求）一并纳入，再决定走 Audiobookshelf（Ubuntu 原生包，不必装 Docker）还是极简本地分目录。

## 额度收尾交接：先读这里，不继续扩展部署

用户要求额度耗尽前Git提交、包含Google调研与本项目判断，供其他agent接手。[Google方案存档和逐项核对](docs/research/2026-12-08-google-music-proposal.md)与[账号接入复核](docs/research/2026-12-08-music-provider-auth.md)是本轮入口。下方账号与暂存状态为最新已验证事实，后面的匿名405等为历史阶段。

私有代码已推送 `keyapi/stackchan-hub-patches` 的 `codex/music-provider-auth`，最新 `fa745cb`（实现提交 `88ad54f`）。主文档交接在 `codex/music-account-handoff`，未合并main；远端main为家里Cursor的`53e0ddb`，不要覆盖它，后续合并需保留现场记录。

下一位agent只需：检出私有代码库codex/music-provider-auth；先只读确认原Hub22781、语音暂存164423和账号broker163036；保留官方1.5.1与16698。用户/妻子已扫码且后台有效，不索取Cookie、不要求重扫。只有用户回家在机器人旁并明确开始实测时，才验证扬声器、播放中拾音、暂停续播、下一首及自然接歌；此前不远程放音。跨天稳定性、喜马拉雅正式接口、故事/诗词/英语目录和持久进度是后续任务，不是本轮已经完成。

主文档工作区另有未完成的Google Drive同步文件（.github、gdrive-sync.md及相关索引/日志内容），不应混入本轮代码提交；保留它们。独立账号Cookie、运行配置与日志只在babu，不能归档到Git。两个暂存launcher没有加入系统自启动；babu重启后先账号、后语音，原Hub保持原样。

## 最新接续：网易云账号暂存已通过整曲与WS模拟

读[405与账号接入、Google项目复核](docs/research/2026-12-08-music-provider-auth.md)。用户在fzhpc13操作、妻子扫码的网易云登录后台已验证；“又显示失效”是二维码轮询状态问题，已修，不要要求重新扫码或传Cookie。账号broker独立PID163036，只监听127.0.0.1:16701；私有Cookie600权限，不在Hub配置或Git，重启broker可验证并恢复。fzhpc13隐藏SSH隧道本地PID17136转发16701，记录仅在私有代码库忽略目录runtime/account-tunnel.json，关网页不注销。

当前语音暂存PID164423，16698/16699，backend=netease_compatible指向本机账号broker，device_audio_muted=false恢复此前授权偏好；恢复后未主动播放，检查无设备活动WS。原Hub22781、启动时间及三文件SHA未变，固件仍1.5.1、OTA不升级、Hermes/长期记忆/网页工具关闭。

匿名GET本轮无改动恢复200，早期405触发原因仍未知。新版API未登录搜索-460，登录后200；取歌eapi仍-460，weapi已过完整音源。真实账号《冬雨》310.8秒、《小兔子乖乖》108.54秒完整EOF解码，账号原生模拟WS点播/儿歌动态12首/暂停续播/下一首/取消通过，均在物理静音隔离下，无音频文件落盘。109项本机Python（10跳过）、10项Node及babu46音乐/10 Node测试通过。跨天凭据、全部VIP和物理拾音/扬声器仍未验收。

独立私有代码分支codex/music-provider-auth。babu重启后这两个暂存进程不会自动拉起；先运行tools/launch_account_staging.py，再运行tools/launch_device_staging.py。它们只操作各自暂存，不用systemctl停原Hub。喜马拉雅只做正式内容源对比，尚未登录、复制Cookie或解析会员内容；Google“刷机+约100行VIP解析”不可直接执行。

## 最新接续：在线儿童队列已部署，匿名搜索405仍未解决

读[儿童内容路线与验证](docs/research/2026-12-08-children-audio.md)。独立私有代码库`codex/children-audio`实现在线标题点播、12首动态儿歌队列、分页补充去重、自动接歌及儿童来源/编辑版筛选。100项本机测试（10跳过）、babu37音乐+12路由通过；较早真实在线模拟已点播小兔子/小星星并自动短样本换四首，随后匿名搜索持续JSON code405，原因未判定。最新代码仅补过不可用短答与同WS取消模拟，不能把早期成功证明当最新完整音源验收。

当前暂存PID149739、16698/16699、出声偏好已恢复false静音标志，未远程放音；检查无活动设备WS。原Hub22781及散列/启动时间未变。先解决在线来源稳定性，再回家物理实测，不改OTA/reset/固件。故事机品牌型号尚未回复；未下载实体播放器内容，未接故事/诗词/英语点播。不要误报已达到普通音箱体验。

## 最新接续：用户授权解除暂存静音，等待回家实测

已仅重启暂存至PID141653，device_audio_muted=false、服务就绪；检查时无活动设备WS连接，不能据此判断机器人电源状态。原Hub22781、启动时间和三文件SHA未变，未主动触发播放。下一步按[音乐实测清单](docs/reference/music-physical-test.md)做自然放歌、冬雨、暂停续播和儿歌换版；无须改OTA或reset。此前静音记录为历史阶段，不要又要求用户解除一次。

## 最新接续：用户已授权更新，暂存修复上线但物理静音

见[部署与静音模拟回归](docs/research/2026-12-08-staging-fix-deployment.md)。新暂存PID122371、16698/16699；旧92943已停止并备份。设备输出device_output_muted=true，独立本机token模拟客户端五项原生WS回归通过，测试音频未送机器人。原Hub22781及散列/启动时间未变。当前物理设备未连接（更新前已如此）；回家用户在场后再解除暂存私有配置静音并仅重启暂存，重连试听。不要让用户再次改OTA或reset，也不要把模拟通过说成物理通过。

## 最新接续：真实设备已连暂存，首次放歌漏路由；用户已外出

读[首次物理回合故障](docs/research/2026-12-08-first-device-music-failure.md)。真实hello时间08:38:32，16k/60ms、无server-AEC，查询时仍连暂存。自然请求漏音乐路由，模型内部play_music标记被朗读；副本已补回归和流式保护，尚未上线。用户不在家，当前没有重启/更新暂存或远程播放；继续保留运行版本，不把本地修复说成已通过设备测试。回家后仅需暂存更新与重连，不必再改OTA/reset。

## 最新接续：独立设备暂存已启动，等待用户完成切换

见[切换与回退](docs/reference/device-staging-cutover.md)、[无reset路径调研](docs/research/2026-12-08-device-staging-access.md)。babu暂存位于`~/.local/share/stackchan-staging/20261208-device`，独立进程PID92943，HTTP16698、WS16699；原Hub仍PID22781及16688/16689。固定无升级OTA、原端口回退响应与16kHz合成握手已实际通过。用户准备让家里Cursor临时关闭2.4GHz以触发配网热点，babu已确认enp1s0有线；已明确不reset、不清Wi-Fi，只改Advanced OTA端口，恢复2.4后重启。尚未收到真实设备hello，不要声称物理播放通过；也不要在用户仍指向16698时擅自停止暂存。第一轮只短问答和音乐，Hermes/长期记忆/网页工具关闭。

## 最新接续：12月8日凌晨，真实暂存验证通过，设备仍关闭

先读[AEC/音频协商与真实验证](docs/research/2026-12-08-staging-validation.md)、[晨间清单](docs/reference/morning-validation.md)。私有代码库`codex/staging-validation`已补16/24kHz、自带匿名在线曲库和Hermes gateway生命周期保护。真实模型、web_extract、冬雨/两只老虎完整转码及模拟WS控制已验证；没有向机器人送音频，也没有修改原运行Hub。下一步是用户醒后安排独立暂存端点和设备接入回退，不要直接部署原服务。两首免费曲目暂不需登录。家庭身份UI、自动完成通知、实际扬声器/拾音与账号歌单仍未验证。用户已关StackChan，暂存工作收尾后babu也可正常关机，不自动执行关机。

## 最新接续：2026-12-08 已归档私有代码库，副本实现未部署

入口为[来源与实现记录](docs/research/2026-12-08-hub-archive-and-offline-implementation.md)，代码在私有库 [keyapi/stackchan-hub-patches](https://github.com/keyapi/stackchan-hub-patches)；本机 `D:/stackchan-hub-patches`，新建暂存副本 `D:/stackchan-hub-staging-20261208-v3`。Hub 上游已确认 justhalfbit，原 ZIP 精确提交仍未知，重建基线4b6eec40并非唯一鉴定。异步任务与在线音乐已做最小副本实现和61项离线测试，但身份/通知/worker调度、真实曲库与设备尚未接线。全部默认关闭，当前不部署。生产三文件散列及服务PID/启动时间复核未变。继续先在隔离暂存环境核对实际音频协商、AEC与账号，再讨论变更窗口；不沿历史P1步骤重装一套。

## 最新接续：babu SSH 已连通，现场仍运行 Hub

用户已授权从 fzhpc13 经 Tailscale SSH 到 `babu@100.82.117.47`，首次只读核查见 [SSH 基线](docs/reference/babu-ssh-baseline.md)。现场是压缩包解出的 Hub，不能照下方历史准备记录再部署一套。Hub 正在运行，Hermes 源码为 `v0.23.6` / `a6d60eda2aa6d0bf59189a79647ca8e35600a141`，Hub 精确版本仍未知。已准备[独立归档指令](docs/reference/cursor-hub-code-archive.md)和[异步委派、在线歌曲儿歌方案](docs/research/2026-12-07-hub-delegation-and-music.md)。本次没有改动服务器或设备；后续先核对家里 Cursor 的归档进度。下方“尚未启动”“当前没有 SSH”等为此前阶段记录，不代表最新现场。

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
