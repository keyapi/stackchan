---
okf: v0.1
type: Reference
title: P1 最小语音部署准备与回家步骤
description: 固定源码的空工具语音配置、离线预检、只读固件目录及未来显式OTA探测步骤；本轮未运行服务。
timestamp: 2026-12-07
---

# P1 最小语音部署准备与回家步骤

本页承接[主计划P1](../plans/2026-12-07-family-assistant-rollout.md#p1公共语音闭环)。**目前只准备了部署文件与离线检查，未构建镜像、启动服务、连接设备或babu。** 后文的下载、构建、启动和网络探测步骤，是以后获准实际操作时的手册，本轮没有执行。

## 准备了什么

| 文件 | 用途与边界 |
| --- | --- |
| [Compose](../../deploy/voice/compose.yaml) | 仅一个语音服务；端口默认127.0.0.1；不包含Hermes、数据库、管理后台或家居 |
| [Dockerfile](../../deploy/voice/Dockerfile) | 固定P0基础镜像digest，加固定提交导出的应用；没有使用latest，也没有安装／升级服务依赖的命令 |
| [设置样例](../../deploy/voice/settings.example.json) | 只要求电脑LAN IPv4、直接LLM接口、模型和密钥；占位内容不能生成可用运行包 |
| [Compose环境样例](../../deploy/voice/compose.env.example) | 填绝对本地路径；先保持回环绑定，不会默认暴露到局域网 |
| [准备工具](../../tools/p1_prepare.py) | 从本地固定Git提交导出、生成配置、锁模型文件、离线预检；不自动下载、不调用Docker、不含服务启动子命令 |
| [OTA工具](../../tools/p1_ota.py) | `verify`只检查本地响应；`probe`是以后显式执行的一次HTTP POST，当前没有运行 |

`prepare`把源码与运行配置分开：源码进入 `data/p1/build/`，密钥只进入被Git忽略的 `data/p1/runtime/config.json`。构建上下文用 [.dockerignore](../../.dockerignore) 白名单排除runtime与设置文件。上游工作区中的未提交文件、`.env`、临时数据和模型不会经 `git archive` 进入应用镜像。

## 实际生效的默认策略

配置由固定提交的默认配置生成后收窄，不让用户用额外设置字段扩大能力。生成后的同一份JSON（也是合法YAML）同时只读挂载为根 `config.yaml` 和 `data/.config.yaml`。这是有意安排：上游递归合并字典，若只在自定义文件写 `plugins: {}`，默认插件会保留下来。

| 项目 | P1值／策略 |
| --- | --- |
| 固件 | 继续官方1.5.1；没有固件文件、烧录或更新命令 |
| Intent | **nointent**：空工具闲聊走普通LLM接口；不是 function_call + 空数组 |
| 搜索／Hermes／发布／家居 | 无插件、无外部MCP endpoint、无后台配置API、无这些服务或凭据 |
| 长期记忆 | 仅nomem，summaryMemory为空；聊天记录上报关闭；不读取成长库 |
| ASR／VAD | 本地FunASR/SenseVoiceSmall，中文；本地Silero ONNX；只读模型目录 |
| LLM | 一个直接OpenAI兼容聊天接口，短回答、120 token上限；不接Hermes/Dify等Agent代理 |
| TTS | EdgeTTS中文诊断音色；会联网，不是全本地系统，也不承诺长期可用性 |
| 动态提示词 | 单一 `{{ base_prompt }}` 模板，不含自动定位、天气或动态上下文占位符 |
| 身份／视觉 | 不做声纹身份、不启用VLLM；不要求转头、灯或摄像头 |
| OTA | 独立空目录只读挂载到data/bin，启动前检查完全为空；之后还必须实际POST核查 |
| 可写数据 | tmpfs中的临时音频／运行数据；delete_audio开启；不等于供应商或日志没有记录 |

为什么这次先用nointent：固定源码的function_call路径会创建统一工具处理器，且首层还会加入虚拟工具；空functions不等于禁工具。之前路线文档中的function_call留给闲聊通过后、明确加入只读工具的阶段。该阶段需要另行核查工具清单，不直接恢复默认表。

设备若在hello声明MCP，服务端可能仍做initialize/tools-list发现；固定源码未找到关闭这条设备握手的配置。nointent关闭的是语音模型的工具调用路径，不能宣称所有MCP协议消息都消失。P1不调用这些设备工具，也不改固件来消除握手。

源码依据包括配置合并、connection工具路径、prompt manager、模型加载与hello路径；固定提交URL及8个补充文件的SHA-256在[源码证据](../../contracts/p1-source-evidence.json)。P0的配置／OTA handler来源锁继续见[公开基线](implementation-baseline.md)。

## 现在可以做的纯离线检查

安装工具依赖是本地环境准备，首次可能访问包仓库；下列测试、verify和文件预检本身不连接服务。在仓库根目录执行：

```powershell
.venv/Scripts/python.exe -m pip install -r requirements-p1.lock
.venv/Scripts/python.exe -m unittest discover -s tests -p "test_p1_*.py" -v
.venv/Scripts/python.exe tools/p1_ota.py verify --response tests/fixtures/p1/ota/valid.json --lan-ip 192.168.1.42
```

其中192.168.1.42仅是合成fixture里的地址，不是家中电脑地址。通过只证明检查器能识别该样例，**不能当作真实OTA服务通过**。不要把fixture改名当真实探测记录。

本轮实际结果见[离线验证记录](../validation/2026-12-07-p1-offline.md)：全部本地28项测试通过，包含P0回归；真实服务和设备测试尚未执行。

## 回家准备输入：尚不启动服务

1. 选与机器人同局域网的电脑，确认系统／架构、内存、Docker可用性、空闲端口8000与8003。P1不依赖babu或SSH。准备时机器人不连接官方云／World。
2. 在已授权的公开下载阶段取得完整上游Git对象，不使用会隐式下载blob的partial clone。固定提交仍为 `40959930187bc8de738ce240eda635981332f70e`。例如在确认目标目录不存在后：

```powershell
git init data/p1-upstream
git -C data/p1-upstream remote add origin https://github.com/xinnan-tech/xiaozhi-esp32-server.git
git -C data/p1-upstream fetch --depth 1 origin 40959930187bc8de738ce240eda635981332f70e
git -C data/p1-upstream checkout --detach FETCH_HEAD
```

3. 将设置样例复制到私有的 `data/p1-settings.json`，填真实电脑RFC1918 IPv4、**直接聊天模型**的HTTPS API地址、可用的快速模型名及密钥。模型可用性与额度要另行确认，不假定示例模型存在；不要把密钥贴到聊天、日志或仓库。
4. 准备完整且来源可追溯的模型目录 `data/p1-models/`，其中包含 `SenseVoiceSmall/` 和 `snakers4_silero-vad/`。至少需要SenseVoice的model.pt与config.yaml，以及Silero的 `src/silero_vad/data/silero_vad.onnx`；**最少文件存在不证明模型完整或兼容**，SenseVoice还要完整配置／分词资源。下载时记录真实仓库、revision与许可，再对实际文件做本地清单；本轮没有下载模型。

```powershell
.venv/Scripts/python.exe tools/p1_prepare.py lock-models --models data/p1-models --source-note "填写实际模型来源、固定revision及许可核对记录"
.venv/Scripts/python.exe tools/p1_prepare.py prepare --upstream data/p1-upstream --settings data/p1-settings.json
.venv/Scripts/python.exe tools/p1_prepare.py check --bundle data/p1 --models data/p1-models
```

`lock-models`不会判断来源说明真假，也不验证推理质量；它仅固定本地完整文件清单与字节哈希。模型挂载只读并设置HF离线标志，缺资产时应停止，不能假定模型库绝不尝试联网。`prepare`只导出已存在的固定提交，禁止Git网络协议和懒抓取；输入不全就失败，不自动fetch。输出已存在也会拒绝，不自动删除、覆盖密钥或旧包。提供的Dockerfile固定使用 `data/p1/build/`，不要把任意 `--output` 路径当作可直接部署的包。

本地固定源码和模型只能证明文件一致性，不能证明镜像依赖、CPU架构与模型推理相容。P0的base镜像digest仍是候选，不是已实测环境。真正构建／运行必须留下一轮独立验证；如果依赖不匹配，停止并制定新的固定基线，不在运行中临时pip升级。

## 以后获准启动时：先回环检查，再允许设备

下面会构建／启动服务及发HTTP请求，**不属于本轮已执行内容**。

先从环境样例建立私有 `data/p1-compose.env`，填写 `P1_BUNDLE_DIR` 和 `P1_MODELS_DIR` 的绝对路径（Windows用正斜杠），`P1_BIND_IP`保持127.0.0.1。独立的[镜像入口](../../deploy/voice/container_entry.py)会再次验证配置、两份配置挂载是否一致、源码文件清单、模型哈希及空固件目录，再执行上游app；宿主准备工具不提供启动子命令。入口的Docker标记检查仅防误用，不是安全边界；隔离依靠Docker和只读挂载。不能手工绕过入口运行app。

```powershell
docker compose --env-file data/p1-compose.env -f deploy/voice/compose.yaml config --quiet
docker compose --env-file data/p1-compose.env -f deploy/voice/compose.yaml build
docker compose --env-file data/p1-compose.env -f deploy/voice/compose.yaml up --no-build
```

这组命令不会启动Hermes或管理后台，但会联网拉取固定基础镜像，并在真实运行时调用所选LLM和EdgeTTS。Compose语法、本机Docker挂载和模型推理尚未实测；read-only/tmpfs等若不兼容应停止，不取消安全挂载来凑通。

服务确认启动后，使用**另一终端**，把LAN地址换成设置文件中的真实电脑IPv4；下面例子的192.168.1.42仍是示意：

```powershell
.venv/Scripts/python.exe tools/p1_ota.py probe --url http://127.0.0.1:8003/xiaozhi/ota/ --lan-ip 192.168.1.42 --output data/p1-ota-loopback.json
```

该工具只发送一次合成POST，固定假device-id/client-id，不使用真实MAC；禁代理、禁重定向、3秒超时、64KiB上限，不重试也不跟随下载URL。只接受版本1.5.1、空固件URL和准确LAN WebSocket地址；发现未知固件字段或MQTT／UDP路由也拒绝。原响应可能含设备token，只存到被Git忽略的本地文件，不打印正文，不上传。

回环POST通过后、**确已获准连接设备**时，停止服务，将 `P1_BIND_IP` 改成同一个电脑LAN IPv4，按需要限定本机防火墙到该局域网，再用同一Compose配置启动。重启会丢掉tmpfs中的临时数据，P1无家庭数据。必须再针对 `http://<电脑LAN-IP>:8003/xiaozhi/ota/` 做一次probe，输出新文件，例如 `data/p1-ota-lan.json`；确认手机从同局域网能访问OTA GET。不能只凭回环结果断言LAN可达。

两次真实POST都通过、固件目录持续为空，才在官方1.5.1的AI Agent热点页填自己的OTA：`http://<电脑LAN-IP>:8003/xiaozhi/ota/`。先保存OTA，再连接2.4GHz Wi-Fi；不绑定World，不用官方OTA作对照，不烧录。实际热点、表单、token兼容性及固件版本均需当场确认。

## 闲聊验收、停止和回退

先只做30个公共短回合，安静／电视噪声分组，记录用户说完到第一句有意义播报的时间、识别错误、首字／TTS延迟与停止表现。P95≤5秒是目标，不是这份配置已经达到的成绩。不要用家庭隐私、孩子真实经历测试，也不测试实时搜索、长任务或身体控制。

若工具出现在LLM请求、后台API覆盖本地配置、固件目录非空、OTA URL非空／版本不符、模型文件变化、构建依赖冲突或配置检查不通过，停止该步。回退用同一env文件和Compose的 `stop`，保留本地包和记录，不删除数据、不刷新固件、不接回官方云。手工修改配置后不能只重算hash绕过预检，应回到准备流程审阅并重新生成。

以后若提供babu SSH，仍先按[SSH交接范围](home-handoff.md#以后提供-babu-ssh-时)只读盘点；不能因为有SSH就把本模板部署过去。P1的目标是证明当前身体的公共语音闭环，授权、家庭记忆与Hermes留给后续阶段。
