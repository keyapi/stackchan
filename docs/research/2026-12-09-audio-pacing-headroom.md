---
okf: v0.1
type: Research
title: 音乐供帧节奏、数字增益与静音候选验证
description: 对比成熟媒体时钟、有限缓冲和峰值余量方案；记录副本回归、发布门禁与尚未完成的Linux及设备验证。
timestamp: 2026-12-09
---

# 音频修正候选：本地通过，暂存尚未更新

2026-12-11 更正：下文是 12 月 9 日的候选记录。其中 6 dB 余量和固定媒体时钟后来已在语音暂存试听，破音和卡顿基本消失。音量不在这条数字链上，见[喇叭音量](2026-12-11-speaker-volume.md)。「尚未更新暂存」「不要抬硬件音量」只描述当天，不再作为当前操作。

官方1.5.1、原Hub、账号凭据与不远程放音的边界不变。本轮在独立副本实现修正；本机147项Python回归（11项环境跳过）通过，文件级备份恢复演练通过。Linux验证期间babu离线，Tailscale最后在线约今天11:10，SSH超时；6dB真实编解码结果未取回，**发布门禁未通过，未更新或重启现场暂存**。不能把候选回归当成声音小/破音已经解决。

## 成熟方案与取舍

| 路线 | 来源与适用性 | 本项目决定 |
| --- | --- | --- |
| 固定媒体时钟 | aiortc以媒体时间戳与起始时刻计算目标发送时间，发送耗时不重复加进每个周期。[源码](https://github.com/aiortc/aiortc/blob/main/src/aiortc/mediastreams.py) | 保持60ms Opus帧，改用单调时钟累计截止时间；长暂停或发送过慢重新定基，避免追帧突发。 |
| 有界生产消费缓冲 | LiveKit AudioSource以队列容量背压；GStreamer queue也以容量上限阻塞生产端。[LiveKit](https://docs.livekit.io/reference/python/livekit/rtc/audio_source.html)、[GStreamer](https://gstreamer.freedesktop.org/documentation/coreelements/queue.html) | 预填3包180ms、最多8包480ms；满时等待，欠载后重新预填，停止取消生产者并清队列。无需换整套媒体框架。 |
| 编码前浮点增益与限幅 | FFmpeg alimiter支持峰值限制、前视和延迟补偿；默认自动level会补回响度。[文档](https://ffmpeg.org/ffmpeg-filters.html#alimiter) | 浮点重采样后保留6dB候选余量，`level=0`关闭自动补偿、`latency=1`，再转s16与Opus。不把已经削顶的s16事后缩小当修复。 |
| 响度归一化 | loudnorm需区分线性双遍测量与动态处理。[文档](https://ffmpeg.org/ffmpeg-filters.html#loudnorm) | 暂不做整曲预下载/双遍分析，不加未校准的单遍自动增益；小声源可能仍小声，先定位硬件与录音电平。 |
| 解码后soft clipping与容器增益 | Opus soft clipping位于浮点解码输出；Ogg OpusHead增益属于容器。[Opus接口](https://github.com/xiph/opus/blob/main/include/opus.h)、[RFC7845](https://www.rfc-editor.org/rfc/rfc7845.html#section-5.1) | 当前直接发送raw Opus，不能指望Ogg头增益；不为解码端处理刷设备固件。 |

RFC6716支持60ms帧，但这不证明任何设备侧协商组合都正确，仍需本机实测。[RFC6716](https://www.rfc-editor.org/rfc/rfc6716.html#section-2.1.4)

## 推荐做法与本轮改动

1. 供帧节奏计入发送开销。旧路径每帧发送后再等60ms，假设发送3ms则实际63ms；此前1000帧模拟累计慢2.997秒。新回归要求100帧保持99×60ms间隔；阻塞、暂停恢复、取消后无迟到包另测。网络本身慢于实时仍会欠载，固定时钟不能消除它。
2. 编码队列有容量上限，保留EOF与错误传播，取消时关闭生产者和FFmpeg。已排队的数字音量变化可能滞后约540ms；暂停/停止走独立取消路径，不靠音量归零。
3. 数字100表示编码前不额外衰减，之后仍有固定6dB余量；30与100、设备硬件音量和源录音响度分别处理。保留晚间现场初始数字100，去掉自动硬件85行为；静音时HTTP play/resume/next/volume返回拒绝，pause/stop仍允许。
4. 暂存只覆盖music.py、hub.py、device_staging.py。现场晚间别名及采样率取值逻辑保留，不整仓部署，不带入未批准的Audiobookshelf/bootstrap/路由增量。

不推荐：把码率变化当作未经验证的小声根因；无限缓存或大批追帧；提高硬件音量来掩盖数字削顶；自动level补偿抵消峰值余量；跨过真实编解码门禁直接更新现场。

## 已验证与未验证

- 本机147项Python：136通过、11跳过；包含固定时钟、取消竞态、缓冲背压/欠载/EOF/错误、增益范围、静音控制、发布证明校验、临时目录备份恢复。跳过项包括Windows缺FFmpeg的真实滤镜检查，不能计作编解码成功。
- Linux上3dB候选的正弦检查通过，但16k方波Opus解码仍有6个削顶样本，故拒绝发布，改为6dB候选继续验证。6dB不是通用true-peak保证，尚未取回结果。
- 合成验证工具准备10组信号（低/高/越界正弦、方波、瞬态×16/24k），解码16k统计削顶；同时真实FFmpeg流测试预填/取消、100包丢弃式WS计时。信号不写音频文件、不连设备，证明绑定三文件SHA。
- 账号整曲工具支持指向候选目录，使用已有会话，以数字100/6dB余量解码《冬雨》《小兔子乖乖》，检查完整EOF和零削顶。**本轮候选账号整曲及更新后WS回归尚未运行完成**；历史通过不能代替本轮验证。不要求重新扫码。
- 自动部署/回退的真实systemd操作尚未执行，已演练文件恢复与静音门禁；设备音质、音乐/TTS音量一致性、播放中拾音、自然接歌与真实协商仍未验收。

## 发布、回退与回家实测

私有代码分支`codex/audio-pacing-headroom`基于6c8d551，详见其中`docs/audio-pacing-headroom.md`和`tools/release_audio_staging.py`。恢复SSH后先只读确认新基线、物理静音与旧账号，再完成候选真实编解码、Linux回归及已有账号整曲。全部成功后才备份三个模块和私有bridge.json，保持静音，仅重启stackchan-voice-staging.service；账号服务、原Hub不动。原生隔离WS回归失败则自动恢复备份并保持静音，成功才记录新SHA及发布状态。任何代码变化都使旧信号证明失效。

手工回退使用同一脚本的`rollback`，仅操作暂存，恢复私有配置时仍强制静音；备份和凭据不进Git。当前无新发布记录，不应提前运行回退。

用户回家且明确开始后再解除静音，先短语音，再同一歌曲版本，低硬件音量逐步比较音乐和TTS，最后暂停/续播/下一首与播放中拾音。若仍失真，记录数字与硬件音量、歌曲版本、TTS是否也破音，立即暂停；不远程自动抬音量或试播。
