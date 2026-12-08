---
okf: v0.1
type: Research
title: 网易云405、账号接入与音乐儿童内容源复核
description: 核对匿名接口拒绝、账号路径与Google候选项目，保持官方1.5.1及现有Opus出口。
timestamp: 2026-12-08
---

# 推荐与当前结论

先用用户已授权的网易云账号作为暂存主音乐源，保持官方1.5.1、现有Python Hub语音与Opus下行；账号鉴权放在仅监听127.0.0.1:16701的独立进程，Hub只调用有限的搜索和取歌接口，不拿Cookie、不把搜歌交给Hermes或LLM。匿名路径保留作诊断对照，不再作为唯一基础。

用户明确家里有网易云与喜马拉雅，实际由妻子扫码授权。这个音乐会话不用于家庭身份识别，也不代表已核实会员等级或获得全部VIP内容权限。本轮没有读取私人歌单、收藏或私人FM。

## 405调查：已证实与未证实

1. 上轮匿名`/api/search/get/web`连续返回JSON code405；没有保留当时的完整响应正文，不能事后补写“确定限流”。
2. 本轮在babu使用同一GET、同一请求头、无Cookie、无代理环境恢复到HTTP200/JSON200，返回30个搜索结果。未改方法、未换IP、未登录就恢复，说明不能将这个JSON405解释为已确认的HTTP Method Not Allowed。
3. 固定版API Enhanced的eapi搜索在未登录时返回status400、JSON -460；扫码后同路径搜索返回200。
4. 已登录账号的`/song/url/v1`走eapi仍返回-460；同一账号、同一曲目切到该库支持的weapi返回200、完整地址且无试听标记。不是改歌名、跨源换歌或解锁付费限制。最新版默认xeapi还依赖启动密钥初始化，不能将模块裸调用视为完整服务启动；本轮密钥初始化未通过，因此没有把默认xeapi当作已验证路径。
5. 因此当前固定兼容参数为：二维码、账号状态和cloudsearch走已验证的eapi，取歌走已验证的weapi；仍依赖社区接口，不能保证长期无风控。

真正触发早期405的服务端条件仍未知。没有通过压力测试、伪造地区IP或轮换代理来“证明”限额。改进是在客户端控制请求，而不是不断换匿名镜像。

## 已部署的请求保护与账号边界

- 搜索元数据仅在内存缓存10分钟、最多64项，相同并发请求合并；媒体地址和账号会话不进入这个缓存。真实上游串行且至少间隔1秒。
- HTTP429、JSON405/429/-460/-7触发60秒冷却，不自动重试；冷却期间可以使用仍有效的搜索缓存。账号进程自身也有串行、冷却与有界队列，不能靠直接调用它绕过保护。
- 账号进程复用[API Enhanced固定提交4a7d557](https://github.com/neteasecloudmusicapienhanced/api-enhanced/tree/4a7d557326d16d2f1e5172ee69c9471eb3a50173)的模块，没有启动其全接口服务。Node运行时与依赖仅安装在暂存自己的目录，禁用依赖安装脚本，保存生成的依赖锁及散列。原Hub虚拟环境和系统Node未改。
- 登录通过fzhpc13到babu的SSH本机端口转发完成。Cookie只写账号目录的600权限文件，不回传页面、聊天、设备、Hub配置或Git；公开页面只显示验证结果。日志不输出上游响应或凭据。页面检查Host/Origin，音乐GET拒绝跨站浏览器请求。
- 只开放二维码、验证、移除本地登录、搜索及standard取歌；不开放任意代理、通用上游请求或解锁接口。`unblock=false`固定，试听地址被拒绝，账号退出后排队请求也会失效。
- “登录成功后又显示失效”已核实是页面轮询状态问题：后台登录仍有效，搜索成功。已补成功后重复检查的幂等结果及前端代次，不必重新扫码。

## Google回答与三个候选项目的源码复核

Google回答中“服务器保管凭据并转码”的方向可用；刷机前提、直接MP3播放和喜马拉雅会员解析等结论不适用于已验证现场。

| 候选 | 实际源码与适配结论 |
|---|---|
| [ABUGG-007/xiaozhi-mcp-music，c997208](https://github.com/ABUGG-007/xiaozhi-mcp-music/tree/c99720807755049ff9e174631594972cc9ecdff5) | 网易云仍匿名GET同一个`/api/search/get/web`，播放走公开外链；无账号和喜马拉雅适配。MIT许可下可参考音源抽象，但失败后尝试其他候选可能替换用户点的版本；不采用其任意HTTP(S)分页代理。 |
| [maxjchuang/xiaozhi-music-mcp](https://github.com/maxjchuang/xiaozhi-music-mcp/blob/main/PROVIDERS.md) | 文档的网易云受限模式使用本地API、cloudsearch、standard、过滤试听、不发送unblock。这个鉴权分层思路与当前推荐相近。但整仓还有Navidrome/Fangpi/第三方源和HTTP媒体代理；不照搬默认源顺序，也不迁入其自动服务管理脚本。文档未提供喜马拉雅现成适配。 |
| [Hoshino-Kumo/netease_mcp，042b6ba](https://github.com/Hoshino-Kumo/netease_mcp/tree/042b6ba9f02642418c80598d4170b11a2221ac07) | 匿名cloudsearch与公开取歌，无账号/喜马拉雅；返回`play_audio`动作和Ogg Opus代理，仍需宿主适配。固定快照未见许可证，不复制实现。保留我们已验证的裸Opus与精确曲目、试听及公网地址检查。 |

ABUGG的[ResourceLink实现](https://github.com/ABUGG-007/xiaozhi-mcp-music/blob/c99720807755049ff9e174631594972cc9ecdff5/music_mcp/app.py)要求宿主`resources/read`消费，不能把工具返回链接当作已经播放。当前固定Hub源码未找到`resource_link/read_from_http/resources/read`消费实现。现有设备已能接收协商后的16kHz/单声道/60ms裸Opus，不需要先刷开源固件，也不必强行给ESP32提供128kbps MP3；源FLAC/AAC可在babu解码后送Opus。不要按Google段落重新解绑、刷机或绑定官方云。

## 可替代音乐和儿童内容源

| 来源/框架 | 证据与取舍 | 本轮验证状态 |
|---|---|---|
| [Music Assistant网易云](https://www.music-assistant.io/music-providers/netease-cloud-music/) | 支持账号扫码，但仍需本地网易云API；不是一个独立版权曲库，换框架不自动解决同一上游故障。当前已有Python音频出口，先不部署整套MA。 | 文档核查，未部署MA。 |
| [Music Assistant QQ Music](https://www.music-assistant.io/music-providers/qqmusic/) | 可用QQ音乐App扫码，按账号权益播放，是中文音乐第二候选；仍属社区适配。用户现有账号为网易云/喜马拉雅，不先要求新购会员。 | 未登录或联调QQ，不能称更稳定。 |
| [Spotify](https://www.music-assistant.io/music-providers/spotify/) / [YouTube Music](https://www.music-assistant.io/music-providers/youtube-music/) | 前者需要Premium及对应引擎条件；后者有登录Cookie、PO Token及网络维护成本。曲库和家庭既有账号不匹配，列后备。 | 未验证；Spotify Web API设备控制不是音频直链API。 |
| [喜马拉雅开放平台](https://open.ximalaya.com/) | 个人免费内容是H5，企业/硬件另有API和合作流程。现有会员登录不自动赋予音频API；不采用“复制Cookie约100行就能播全部已购/VIP”的假设。 | 只核查官方入口，没有复制Cookie、下载或解析会员内容。 |
| [蜻蜓FM官方接入](https://qingting-fm.apifox.cn/doc-1076100) | 有正式点播API，需要商务合作和应用审核；比匿名网页抓取更适合正式设备，但个人家庭接入资格和费用待确认。 | 未申请或付费。 |
| [口袋故事](https://open.idaddy.cn/index/anli/) | 有儿童终端API/SDK合作案例，定位企业/设备合作；不是已确认个人自助API。 | 未申请或联调。 |
| [宝宝巴士小布咕](https://apps.apple.com/cn/app/id1444995576) / [凯叔](https://apps.apple.com/cn/app/id998790080) | 可确认App及配套硬件的内容/离线功能；不能等同于可导出MP3、公共RSS或设备API。 | 家里实体播放器型号仍未知。 |
| [Storynory官方播客](https://www.storynory.com/podcast/)及直接下载节目 | 公开英语故事可作为教育内容补充。官方页面的RSS链接在本次抽取中跳到托管商首页，当前有效feed尚未证实；不把“页面有RSS按钮”记为已接通。 | 没有接入语音目录，也没有下载内容库。 |

近期顺序：网易云账号主路径 → 有界缓存与故障短答 → 小规模物理试听/稳定性观察 → 独立故事/诗词/英语目录。中文专业儿童库优先确认喜马拉雅正式设备接入资格，必要时评估蜻蜓或口袋故事合作。公开节目和用户有权导出的本地文件可补充，不能以两个测试文件替代在线点播。

## 本轮验证与尚未完成

本机109项Python测试执行完成（10项因环境跳过）、10项Node账号代理测试通过；babu46项音乐测试通过。真实账号验证包括重启恢复登录、搜索、完整地址、无试听标记，以及《冬雨》310.733秒→解码310.8秒、《小兔子乖乖》108.494秒→解码108.54秒，两首完整EOF。音频只经内存/管道进入丢弃式解码器，无音频文件落盘，没有向机器人送音频。

账号路径原生WS模拟通过：初始12首在线队列，分页出现新ID，短样本自动经过四首不同儿歌；点播小兔子/小星星、放儿歌后的暂停/续播/下一首以及同WS搜歌立即abort无迟到音频。最新静音测试PID163511，最终暂存PID164423已恢复此前授权的出声偏好，恢复后未发播放指令；账号broker PID163036。原Hub仍PID22781，启动时间及三文件SHA一致。当前无活动物理设备WS，不能据此推断电源状态。

回退音乐来源可恢复私有备份`rollback/children-online-1796716462/bridge.json`并只重启语音暂存；完整代码回退用同备份的assistant_bridge。不要把备份配置入Git，不停原Hub。babu重启后先运行账号launcher再启动语音暂存，目前没有新增systemd或自动启动服务。

尚未验证真实扬声器、播放中拾音、跨天凭据有效性、全部会员曲目、私人FM/歌单、喜马拉雅直出、故事进度持久化。当前暂停续播仅当前会话，不声称支持重启后的有声书断点。
