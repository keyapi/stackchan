---
okf: v0.1
type: Research
title: 用户提供的Google音乐与喜马拉雅方案及核对结果
description: 保留用户搜到的方案，明确区分外部建议、现场事实和待验证推断，供后续agent接手。
timestamp: 2026-12-08
---

# 来源与阅读边界

用户在Google搜索“stackchan 网易云音乐 喜马拉雅”后，于本次对话提供了下面的方案。它是外部建议的存档，不是已经批准执行的部署清单。固定边界仍是官方1.5.1、不刷机、不绑定World、不动原Hub、不远程放音。

完整现场判断、来源链接与验证证据见[405与账号接入复核](2026-12-08-music-provider-auth.md)。下文“Google建议”保留原回答的主要内容和链接；“核对”是本项目的判断，两者不可混写。

## Google建议存档

Google将M5Stack官方StackChan/CoreS3、Ubuntu家庭服务器、个人网易云与喜马拉雅账号组合为：开源小智固件，服务器处理账号鉴权和音频解析，以MCP或局域网代理供给机器人，并保留舵机和表情。

### 设备端建议

原回答认为原厂固件绑定World、不能挂载自定义外部MCP，因此建议：

1. 在World App或设备上解除原厂绑定。
2. 编译或烧录[stackchan-xiaozhi-firmware](https://github.com/heavenchenggong/stackchan-xiaozhi-firmware)，声称可保留`self.head.move`与持续唤醒。
3. 接入xiaozhi.me控制台的外部MCP，或把OTA/WS指向私有xiaozhi-esp32-server。

引用包括[M5Stack文档](https://docs.m5stack.com/en/StackChan)、上述固件仓库、[note文章](https://note.com/aoya_uta/n/n60a103ebf259)、[Reddit固件帖子](https://www.reddit.com/r/StackChan/comments/1xwifzq/nousgirl_stackchan_full_dj7_firmware_source_is/)、[maxjchuang音乐MCP](https://github.com/maxjchuang/xiaozhi-music-mcp)。这些链接是用户提供的原回答引用，不表示本轮逐篇验证了所有固件、文章或帖子。

### 网易云建议

原回答建议在Ubuntu部署NeteaseCloudMusicApiEnhanced，默认3000端口，用扫码得到MUSIC_U并存本地.env，声称可使用VIP完整版、私人FM与收藏歌单；再挂载[maxjchuang/xiaozhi-music-mcp](https://github.com/maxjchuang/xiaozhi-music-mcp)或[Hoshino-Kumo/netease_mcp](https://github.com/Hoshino-Kumo/netease_mcp)。

它认为这些项目的Audio Proxy能解决防盗链和转码，给机器人HTTP地址或ResourceLink分页音频流。原回答还引用了用户最初找到的[ABUGG-007/xiaozhi-mcp-music](https://github.com/ABUGG-007/xiaozhi-mcp-music)和[maxjchuang的PROVIDERS.md](https://github.com/maxjchuang/xiaozhi-music-mcp/blob/main/PROVIDERS.md)。

### 喜马拉雅建议

原回答认为可以用约100行FastMCP服务补齐：浏览器登录喜马拉雅，F12复制含`1&_token`等的Cookie放服务器环境变量；实现`search_ximalaya(keyword)`和`play_ximalaya(track_id)`，请求网页搜索与播放接口，提取已购/VIP的m4a或mp3直链；再复用音乐代理或FFmpeg转128kbps MP3推给机器人。

此部分没有给出已实现的喜马拉雅适配源码或完整播放接口，而以`https://ximalaya.com...`占位。

### 音频和进度建议

原回答要求服务器强制输出128kbps MP3，认为直接播放FLAC/AAC会令ESP32内存不足；建议服务器处理302、Referer与CDN跳转，再提供纯局域网`/stream/xxx.mp3`；对有声书用SQLite或JSON记录专辑、track_id和时间戳，支持“继续听刚才的喜马拉雅”。

末尾询问用户使用xiaozhi.me还是私有后端，以及偏好Docker Compose还是Python。现场已经确认是babu上运行的Python Hub及独立暂存，不应据此重新开始部署选型。

## 本项目核对与取舍

| 原建议 | 本项目判断 |
|---|---|
| 必须先解绑、刷开源固件 | 不适用。官方1.5.1已经通过Custom OTA连接独立暂存并接收Opus；不刷机、不再World解绑、不改OTA。 |
| 凭据和转码留服务器 | 采用。独立本机账号broker持有Cookie，Hub只用搜索/取歌接口；音频在babu解码为现有WS Opus。 |
| ABUGG是解决账号和405的直接替代 | 不成立。固定源码仍调用同一匿名搜索接口，无账号/喜马拉雅；ResourceLink需宿主读取，不会自动变成播放。 |
| Hoshino可直接替换音频出口 | 不成立。匿名接口、动作序列与Ogg Opus封装仍需要宿主适配；保留已验证的裸Opus出口，固定快照许可证也待确认。 |
| maxjchuang思路可参考 | 是。本地API、账号仅留服务端、standard和试听过滤值得参考；不照搬其整套源顺序、自动服务管理与其他代理。 |
| 扫码即可播放全部VIP | 过度推断。取决于账号权益、曲目和客户端接口；本轮只验证明确曲目的完整音源，没有做解锁或会员等级保证。 |
| 喜马拉雅复制Cookie约100行就能播放已购/VIP | 尚无依据，不执行。官方个人H5与企业/硬件API需区分；本轮没有收集喜马拉雅Cookie或解析会员音频。 |
| 固定128kbps MP3才兼容 | 不适用于现有出口。来源可在服务器转码，给设备的是协商后的16kHz/单声道/60ms Opus，不要求它具备HTTP MP3播放器。 |
| 随便跟随302即可 | 需有界地址校验、超时、凭据范围及流量限制，不直接采用任意URL代理。 |
| 有声书进度顺手保存即可完成 | 是后续明确功能。当前暂停续播仅当前会话，尚无跨重启的故事进度与家庭成员隔离，不能声称已实现。 |

## 交接结论

网易云账号路径已在独立暂存完成整曲解码与原生WS模拟；二维码页面误报失效已修，后台账号有效，不需重新扫码。喜马拉雅与更完整儿童内容库仍是待办，不把这个Google方案当作可直接执行的脚本。后续agent先读接手说明和验证证据，不重复烧录、抓Cookie或重装原Hub。
