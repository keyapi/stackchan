---
okf: v0.1
type: Research
title: Hub 来源核实、私有代码归档与副本最小实现
timestamp: 2026-12-08
---

# Hub 来源核实、私有代码归档与副本最小实现

用户授权通过 SSH 只读追溯、脱敏归档到独立私有库，并在副本准备 Hermes 异步委派和在线歌曲/儿歌；明确不动运行服务和设备。代码仓库为 [keyapi/stackchan-hub-patches](https://github.com/keyapi/stackchan-hub-patches)，GitHub visibility 已核实为 PRIVATE。本机为 `D:/stackchan-hub-patches`，不会把完整 Hub 运行目录塞入本仓库。

已推送分支 `codex/offline-minimal`：归档提交 `7e4d7ed`，副本实现提交 [ba6c0ba](https://github.com/keyapi/stackchan-hub-patches/commit/ba6c0bad3c979cbf80e44f6ae13c760619ddb682)。推送后远端 refs 散列与本地一致，独立代码库工作区干净。本次文档仓库改动留在本地，未混入已有 Google Drive 同步工作流改动。

## 来源与归档证据

现场 `hub-docs/guide.md`、`scripts/bootstrap.sh` 指向 [justhalfbit/xiaozhi-hub-server](https://github.com/justhalfbit/xiaozhi-hub-server)，上游 MIT 声明已保留。271 个现场存在的代码/元数据文件比对中，269 个相同，差异为 call_names.py、get_weather.py，另有新增 HermesCLI。

重建补丁基线选择 `4b6eec40fb8a8df1475b420e6830e454e715b8b2`。相同的未改文件也匹配 `0aecd60790e83dc1bf0a45fbcabd5edff3539397`、`373aa382dad06ef23f305b13420950433df8ebb6`，因此原始包精确提交、下载 URL 和 ZIP 散列仍未知；不能宣称唯一鉴定。manifest 与比对报告记录了覆盖范围、缺失文件和这一限制。

三个文件经白名单导出、凭据模式扫描和人工阅读，无需替换正文，运行/导出散列相同；没有导出 .config.yaml、会话、日志、模型、音频或账号资料。归档补丁在一次性副本通过 git apply --check，实际应用后与导出副本逐字节一致。归档提交为 `7e4d7ed`；后续实现单独提交，避免混淆已有修改与新行为。

## 已准备的最小实现

- **异步委派**：SQLite 持久任务、授权消费边界、主体范围查询、幂等冲突检测、取消中/已取消、租约和未知执行人工复核。worker 单独调用真实版本支持的 CLI stdin 接口，使用专用 HOME/profile/work 及 web 工具集；不在语音回合执行。这里只提供可信身份接口，不伪称已实现家庭身份识别。
- **前台路由**：明确“交给爱马仕……”才受理，要求可信请求确认并恢复小麦前台；普通呼名保留原义。私人结果不通过共享音箱播放。任务状态/结果界面、worker 调度和通知投递仍需接线，不能把登记成功等同于已经跑完或已经通知。
- **在线歌曲/儿歌**：网易云兼容 API 的搜索/解析 adapter、精确标题与歌手匹配、歧义提示、家长指定儿歌队列；不随机替歌。服务端有界取流，经 FFmpeg PCM 和 opuslib_next 编码形成 raw Opus，下行帧按节奏发送；支持暂停/恢复/停止/下一首及数字音量。
- **Hub 集成准备**：另一个可选补丁在粘性呼名和普通 abort 前接管明确命令，原生 abort/断线清理音乐；不 attach 时保持原行为。配置默认全关，未加入生产启动路径。

推荐先在暂存环境验证实际 Hermes 与一首在线歌曲，然后才申请生产变更窗口。音乐源和输出互相独立，先验证实际可播、正确匹配和音频出口，不为第一首歌立即部署整套 Music Assistant，也不更换固件。先前[委派与音乐调研](2026-12-07-hub-delegation-and-music.md)仍是产品依据。

## 离线检查与现场边界

已生成全新本地副本 `D:/stackchan-hub-staging-20261208-v3`，固定上游导出后应用两个补丁，271 个 Python 文件 AST 解析通过；没有复制生产配置或安装依赖。Windows 共61项测试，60通过/1项POSIX测试跳过；本机 WSL Ubuntu-22.04 Python3.10 全部61项通过，涵盖进程后代清理、持久性、授权、取消、迟到查询、音频仲裁和真实补丁入口顺序。

结束前只读复核：三个生产文件散列全部未变；Hub 仍 active/running，PID22781，启动时间仍为2026-12-07 23:31:57 CST。没有写远程文件、修改配置/权限/依赖、启动或重启服务、运行真实 Hermes、访问曲库或调用设备。官方1.5.1和设备所在pcmini保持不动。

## 未验证及不能推荐的捷径

- 精确原 ZIP 未找到，不能伪造版本确定性。重建基线与原包来源证据分别记载。
- 真实模型/研究工具、隔离账号、账号音乐API/登录、实际FFmpeg与Opus编解码尚未运行；音频测试使用假媒体/编解码接口。不能把假接口通过说成已能放歌。
- 服务端AEC会在指令识别前触发中断。当前最小sink明确拒绝AEC模式和非Opus/24kHz/单声道/60ms协商，不暗中关闭生产AEC，也不调整固件。真实播放中的语音拾音、按钮abort、续播和尾帧仍待验收。
- 身份确认、私密结果页面、实际通知和worker调度尚未连接；不用口头自称绕过授权，不把profile当OS沙箱。
- 当前音量为PCM增益，硬件音量和家长上限策略待接。儿歌曲目需家长确认，尚无自动推荐曲库。
- 不推荐解除现有同步Hermes提示限制冒充异步、不匹配随机换歌、将音乐MCP链接当已播放、直接覆盖运行目录或为省事刷机。

完整复现与验收记录保存在私有代码库 `docs/verification.md`、`docs/integration.md`。本仓库保留结论与代码库链接，不保存秘密配置。
