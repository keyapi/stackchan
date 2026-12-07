---
okf: v0.1
type: Reference
title: P0 公开实现基线
description: 公开源码、镜像候选与依赖证据的锁定记录；不代表设备部署已验证。
timestamp: 2026-12-07
---

# P0 公开实现基线

本页与 [`contracts/baseline.lock.json`](../../contracts/baseline.lock.json) 记录公开版本锚点和证据。这里的 `deployment_verified: false` 表示只建立了公开来源基线，没有据此推断任何服务器、容器或设备正在运行这些版本。

## 组件基线

| 组件 | 固定来源 | 运行时 / 角色 | 状态 |
| --- | --- | --- | --- |
| `xiaozhi-esp32-server` | `xinnan-tech/xiaozhi-esp32-server`，commit `40959930187bc8de738ce240eda635981332f70e` | Dockerfile base 使用 Python 3.10；语音设备后端候选 | 未验证部署 |
| `hermes-agent` | `NousResearch/hermes-agent`，commit `9fde51f1e1fa4a4095cbb3fe376e5b927a007705` | 上游 pyproject 注释说明仅支持 Python 3.14；长任务后台候选 | 未验证部署 |
| StackChan 固件源码 | `m5stack/StackChan`，commit `edfb00d39b4c95918226c70885ee2239a5685e49` | 1.5.1 的公开源码参照 | 不是设备 binhash |

小智 requirements 注释也推荐 Python 3.10。Hermes 的 `requires-python` 声明范围较宽，是为了让旧版安装在升级过渡时通过检查；其 pyproject 注释说明当前只支持 Python 3.14。因此两者须使用分离的 Python 环境，不能共用 venv。证据文件的精确 URL 与 SHA-256 均列在 JSON 锁文件中；哈希针对下载到内存中的原始文件字节计算，没有把第三方源码复制进仓库。

## 小智公开镜像候选

`ghcr.io/xinnan-tech/xiaozhi-esp32-server:server-base` 是可变 tag。只读 registry manifest 记录的候选 index digest 为 `sha256:c94ab84085f843a2c329019ff77cffca7bc3832e4cf55878ef8cb613985d4f37`，其 `linux/amd64` digest 为 `sha256:ef942075b16486a88ce4d61a066ca8ab964792da4617a58ad03bba18945db5e3`，`linux/arm64` digest 为 `sha256:7518ddc2eadd141e07928d98eef677e1a042e1f11647ad083d07292e13f2b947`。这些是镜像候选标识；未证明其与上述源码 commit 相符，也未验证部署。

## OTA 行为与设备连接门槛

同一小智源码 commit 的 `main/xiaozhi-server/core/api/ota_handler.py` 已纳入锁文件并记录原始字节 SHA-256。源码中，POST 默认以设备上报的当前固件版本填充 `firmware.version`，初始 `firmware.url` 为空；随后会检查 `data/bin`。若目录中存在该设备型号的更高版本 `.bin`，响应会改为该版本并给出下载 URL。因此，GET 返回“接口运行正常”不代表 POST 不会下发固件。

后续 P1 必须保持 `data/bin` 内无固件。连接设备前，先用合成 POST 核查 `firmware.version=1.5.1`、`firmware.url=''` 且 WebSocket 地址正确；任一项不符或核查未通过，都禁止连接设备。本轮只读公开源码，没有执行 POST。

## Hermes API 接入候选

后续若需让小智委派长任务，优先评估 Hermes 官方 API 文档所述 `/v1/capabilities`、`/v1/runs`、`/v1/runs/{id}` 和 `/v1/runs/{id}/stop`。它们只是候选接口，仍须按选定 Hermes 版本验证。当前用户安装的 Hermes 版本未知；不把私有 Dashboard 路径作为接入基线。

## 尚未锁定的内容与后续门槛

- 模型权重（包括 SenseVoice 等）还没有可核验的哈希。
- 云服务没有可由本地版本锁文件固定的二进制。
- StackChan 源码 commit 不是设备固件 binhash；设备二进制哈希未知。
- Family API 与 PostgreSQL 尚未实现，保持 deferred，不提前指定版本。
- 后续部署前需确认小智镜像 digest 与源码构建的对应关系、实际运行平台，以及 Hermes 官方 API 的版本、访问控制和停止语义。
