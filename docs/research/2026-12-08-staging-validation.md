---
okf: v0.1
type: Research
title: AEC与音频协商核查、真实Hermes与在线音乐暂存验证
timestamp: 2026-12-08
---

# AEC与音频协商核查、真实暂存验证

用户睡前已关闭StackChan，保留babu在线，并授权在隔离暂存环境继续验证。本轮没有连接机器人、修改设备/OTA/固件、修改既有Hub文件或重启既有服务。下面“真实音频验证”指真实在线音源、编解码和模拟接收端，不是物理试听。

## 推荐路线的实际修正

1. **保持官方1.5.1，音乐按16kHz握手适配。** 最近多次历史hello均为Opus/16000Hz/单声道/60ms，features只含mcp，没有aec。Hub默认TTS为24kHz且hello回显没有同步内部输出rate。新sink此前硬编码24kHz会误拒绝设备；现在按协商结果支持16/24kHz，与每帧960/1440样本对应，不改既有TTS、预缓冲或固件。没有证据把过去卡顿归因于采样率，不重做上游已回退的猜测性hello改写。
2. **AEC不能凭名字判断。** Hub在WebSocket路径看到features.aec也会在ASR前触发VAD打断，但实际回声参考/抵消实现位于MQTT路径。官方源码还区分设备端和服务端AEC。当前历史握手没有声明server-AEC，下一次开机再确认；新sink保留对未适配模式的拒绝，不暗改家庭配置。
3. **最小在线音乐先用已实测的匿名曲目。** 新增显式可选netease_public后端，无需先架第三方API服务器。固定HTTPS源、精确歌名/歌手匹配、已知CDN同域HTTPS升级、拒绝预览和错曲。账号歌单和会员覆盖另验，保留兼容API/以后Music Assistant替换路线。
4. **Hermes CLI不是无后台进程。** v0.23.6的chat --oneshot仍启动独立gateway；只杀CLI进程组无法保证后台停止。适配器新增专用HOME排他锁、归属校验及pidfd退出确认；不碰既有gateway，退出不确定则人工复核，不能假报已取消。前台仍只持久受理并短答。

## 已实际通过

| 项目 | 证据 | 限制 |
| --- | --- | --- |
| Hermes真实模型 | 独立任务库受理，既有模型凭据仅暂存使用，后台返回指定计算标记；带生命周期guard的factory也成功 | 未接入家庭身份UI和真实语音 |
| 后台网页工具 | 只允许web工具集，实际web_extract读取example.com；暂存会话库有tool记录及页面标题，任务成功 | 不代表旅行/教研复杂任务质量已验收 |
| 在线歌曲 | 齐秦《冬雨》ID143466，16/24kHz各100帧、6秒非静音，真实FFmpeg/Opus/解码通过 | 没向设备发音频 |
| 在线儿歌 | 贝乐虎儿歌《两只老虎》ID1417892367，同样两采样率链路通过 | 不是自动儿歌推荐或儿童模式 |
| 整曲 | 以CPU速度完整转码到EOF：冬雨310.8秒、两只老虎67.2秒，与来源时长一致到帧精度；未保存音频文件 | 未测按真实时长的设备缓冲和房间听感 |
| 控制 | 真实在线流暂停后无帧、恢复、换曲、数字音量40、停止后无迟到帧通过 | 未测机器人播放中拾音与硬件音量 |

## 隔离与收尾

暂存目录为`/home/babu/.local/share/stackchan-staging/20261208`，没有新建systemd服务或安装系统依赖，复用只读依赖和Hermes自带FFmpeg。bwrap不可用时没有直接放开执行，改用babu内核支持的Landlock ABI8；真实测试证明现有Hub秘密配置不可读、暂存可写、/proc仅可列目录而environ不可读。DNS只额外放行/etc/resolv.conf指向的单个解析器文件，没有放开/run或/proc全文读取。[Landlock官方文档](https://docs.kernel.org/userspace-api/landlock.html)

暂存凭据文件600、finally删除，没有复制回电脑或提交。暂存gateway已停止，PID记录消失、ownership marker为空。生产三文件散列与归档manifest一致，原Hub仍PID22781、启动时间2026-12-07 23:31:57 CST；原Hermes已跟踪源码干净。

代码与脱敏JSON证据在私有库[stackchan-hub-patches](https://github.com/keyapi/stackchan-hub-patches)的`codex/staging-validation`分支，完整说明见该库`docs/staging-validation.md`。本项目保存结论，不保存凭据、完整对话日志或签名音源URL。

## 明确未验证

- StackChan实际扬声器、首音时延、真实时长整曲稳定性、房间回声、按钮/唤醒中断、播放中语音暂停续播；不得把模拟WS当物理播放。
- 下一次开机的hello/AEC标志、隔离暂存端点的设备接入与回退。当前设备仍指向原服务，新功能没有接入原Hub。
- 家庭可信身份/请求确认界面、私密结果界面、自动完成通知；这不是已上线家庭助理。
- 账号登录、会员曲目、私人歌单、家长硬件音量上限和更广曲库覆盖。两首匿名曲目可用不等于全曲库可用。
- 实际模型执行途中取消的所有外部副作用；本地Linux夹具验证进程清理，真实成功路径验证了guard，但不能推断所有网页操作都可撤销。

不推荐直接解除同步Hermes工具限制、不匹配随机换歌、为试音乐刷机或修改现有AEC。明早配合见[现场清单](../reference/morning-validation.md)。
