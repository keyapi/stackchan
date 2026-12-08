---
okf: v0.1
type: Reference
title: babu SSH 首次只读核查
timestamp: 2026-12-07
---

# babu SSH 首次只读核查

用户已添加 fzhpc13 专用公钥，授权先测试和只读核查。SSH 目标为 `babu@100.82.117.47`，本机密钥路径为 `%USERPROFILE%\.ssh\id_ed25519_babu`；私钥不入库。首次连接记录了主机公钥，`hostname` 返回 `Babu`。设备继续接在 pcmini，无需移动 USB。

## 本次现场证据

- `/home/babu/xiaozhi-hub-server` 存在，不含 `.git`；代码根为 `main/xiaozhi-server`，其 pyproject 未提供 project 版本字段。顶层有 `hub-docs/`、`main/`、`scripts/`，尚未追出精确来源或归档版本。
- `xiaozhi-hub.service` 用户服务为 active/running，读取时 MainPID 为 22781，启动时间为 `Mon 2026-12-07 23:31:57 CST`。没有执行任何服务启停操作。
- Hermes 源码在 `/home/babu/.hermes/hermes-agent`，提交为 `a6d60eda2aa6d0bf59189a79647ca8e35600a141`，`git describe --tags --always` 返回 `v0.23.6`，已跟踪文件无修改。pyproject 的 `0.0.0` 不是可用发行版本依据。非交互 SSH PATH 没有 `hermes`，不能据此断言服务找不到 Hermes；服务环境和执行路径尚未核查。
- 三文件均通过 `ast.parse`，只解析文本，没有导入执行。Hermes adapter 包含 subprocess 和“不要调用工具”提示，未发现 `/v1/runs` 字符串；这支持当前仍是 CLI 聊天入口，但不替代完整调用链审查。

| 运行文件（相对代码根） | SHA-256 |
| --- | --- |
| `core/providers/llm/hermes_cli/hermes_cli.py` | `3d440b1b135f8c6443bee046e50a941329b0ff9baffe9d6c9bc78da7d915161e` |
| `core/agent/call_names.py` | `f27523a3970f7d959479d59a92a9e1d50fba926576dd1fce49730796ed9d7092` |
| `plugins_func/functions/get_weather.py` | `b60bf49681c11bed2d0cedea39fa974ace4135e1b2b2dd92cc64ae554f3e0ebf` |

这些散列只标识读取当时的运行文件，不等于已经脱敏归档，也不代表补丁适用基线。只检查了 home/Downloads/downloads 的直接子文件，没有找到名称含 hub/xiaozhi 的 zip/gz/tgz；这不是全盘不存在归档的证明。没有发现约定几个位置的独立归档仓库，仍需向家里 Cursor 核对进度。

## 边界与下一步

未读取秘密配置、私钥、环境变量或运行日志正文；未调用 Hermes、音乐、天气或设备接口；未发 OTA 请求；未写服务器文件、修改权限、启动进程服务或重启服务。下一步仍是来源确认、脱敏归档和代码审查，再准备副本实现；现有 SSH 授权不自动扩大为生产部署或设备操作授权。

关联：[代码归档步骤](cursor-hub-code-archive.md)、[异步委派与音乐方案](../research/2026-12-07-hub-delegation-and-music.md)。
