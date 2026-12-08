---
okf: v0.1
type: Reference
title: 给家里 Cursor 的 Hub 代码归档指令
timestamp: 2026-12-07
---

# 给家里 Cursor 的 Hub 代码归档指令

以下整段可直接发送。目的为保存当前实现与来源证据，不是部署或改造服务。

```text
请把 babu 上当前 Hub 的三个定制 Python 文件归档到独立 git 仓库，完成脱敏、来源追溯、补丁和接手说明。只做归档和离线检查，不改动运行中的服务。

先读 keyapi/stackchan main 的 AGENT_HANDOFF.md 和 docs/research/2026-12-07-evening-bringup.md，已知交接提交为 53e0ddb；如有更新，说明差异。现有 Hub 位于 /home/babu/xiaozhi-hub-server，代码根为其 main/xiaozhi-server，来自压缩包，运行目录不是 git 仓库。不要在运行目录 git init，不重新配网，不部署另一套 Docker，不启动、停止、重启、reload 服务，不改配置、依赖、文件权限、固件或设备。保持官方 1.5.1，不绑定 StackChan World。不要读取并输出 API Key、Cookie 或完整配置、进程环境、可能含凭据的启动参数。

1. 只读确认 Hub 来源：上游仓库 URL、分支/tag/提交或 release、下载归档文件名与来源链接、归档 SHA-256。优先查现有 README、版本元数据和已知归档，不扫整机。如果原归档已丢失或无法证明精确版本，明确写 unknown；目录散列不冒充 ZIP 散列，标准小智上游版本不冒充 Hub 版本。来源不明不妨碍先保存代码。

2. 在运行目录之外建立新独立仓库，例如 ~/src/stackchan-hub-patches；目标已存在先检查，不覆盖。仅导出以下三个文件，保留 main/xiaozhi-server/ 相对路径：
core/providers/llm/hermes_cli/hermes_cli.py
core/agent/call_names.py
plugins_func/functions/get_weather.py
复制前后分别核对原文件 SHA-256；若期间变化，重取一致快照并说明。不要复制整棵 Hub、data/.config.yaml、.env、agent_sessions.json、日志、音频、模型、缓存、账号凭据或密钥。只暂存明确白名单路径，禁止 git add .。

3. 建议目录：overlay/ 保存导出文件，baseline/ 保存同版本对应原文件，patches/ 保存以 Hub 根为基准的 unified diff，另有 manifest.json、README.md、HANDOFF.md、.gitignore。先确认精确 Hub 基线再制作补丁，记录 upstream URL、版本和每个原文件/导出文件的 SHA-256。只有确认基线不存在 HermesCLI 文件时才生成新增文件补丁。拿不到精确基线就先提交导出快照，标明 baseline/patch 待补；不要拿另一个版本生成看似可靠的补丁。

4. 导出物做密钥与个人信息检查，不把敏感匹配原文打印到日志。发现硬编码凭据只脱敏导出副本，绝不修改运行文件；分别记录运行文件散列与脱敏后散列、脱敏位置及需在部署时注入的变量名，不记录真实值。配置示例从安全字段白名单重新编写，不直接复制完整配置再遮几个 Key。记录上游许可证和来源，确认保留必要声明；不要把整个派生代码声称为原创。

5. 仅对副本做 ast.parse 等静态语法检查，不 import 运行模块，不调用 Hermes、天气或设备。若精确基线齐备，在一次性副本上执行 git apply --check；记录命令、结果和适用版本，不向运行目录应用补丁。说明这只是离线验证，没有证明运行兼容。

6. 接手文档必须写清：小麦默认模型；爱马仕目前是设备级粘性模型切换且提示禁止工具，尚无异步任务队列；call_names 呼名修改；天气 Open-Meteo 优先修改；已知端口 16688/16689 以只读现场证据核对；配置中需要哪些变量但不含值；如何在副本复现、未来如何部署与回退（本次不执行）；Hub/Hermes 版本、依赖和当前未验证项。无需读取秘密配置来填完整表，不知道就标未知。

7. 脱敏与白名单检查通过后，在这个独立仓库提交。若已有授权的 GitHub CLI 可用，创建 keyapi/stackchan-hub-patches 私有仓库并推送；如仓库已存在先确认用途，禁止强推。没有权限就保留本地提交并报告，不更改仓库为公开，不把代码混进 keyapi/stackchan 文档仓库。最后给我：本地路径/仓库 URL、提交 SHA、来源证据与未知项、三个文件散列、补丁校验与静态检查结果，并明确运行文件和服务未改动。不要顺手实现异步委派或音乐，等归档可审查后再做。
```
