---
okf: v0.1
type: Reference
title: 这台设备
description: 2026-12-07 烧录后的硬件与固件事实。
timestamp: 2026-12-07
---

# 这台设备

| 项 | 值 |
| --- | --- |
| 产品 | M5Stack 官方 StackChan，CoreS3 / ESP32-S3 |
| 闪存 | 16MB，QIO，3.3V |
| MAC | `dc:b4:d9:77:0c:cc` |
| 烧录时的串口 | `COM4`（USB-Serial/JTAG，只对当时那台电脑有效） |
| 当前固件 | 官方 M5Burner `StackChan-UserDemo V1.5.1`，发布日 2026-07-31 |
| 烧录 | 2026-12-07，esptool v5.7.0，从 `0x0` 写入 12783792 字节，`Hash of data verified` |
| 烧录后状态 | Wi-Fi 与 StackChan World 配对已清空。舵机零点在舵机本体，这次写入不清 |

官方 `StackChan-UserDemo` 在 M5Burner 接口中，1.5.1 之后只有 1.6.0（2026-10-29）和 1.6.2（2026-11-03）。没有 1.6.1。烧录前的版本没有读到启动日志，无法追回。若当时已经用官方 App 联过网，自动更新的目标会是当时的最新版；2026-11-03 之后这个最新版是 1.6.2。

公开源码对照，仓库 `m5stack/StackChan`：

- 1.5.1 对应 `edfb00d`，`PROJECT_VER` 为 `1.5.1`。`sdkconfig.defaults` 没有关闭 `USE_HOTSPOT_WIFI_PROVISIONING`，Kconfig 默认是热点。`hal_network.cpp` 在进入配网时打印热点名和配置网址。
- 1.6.0（`94856a7`）和 1.6.2（`0808a47`）把 `CONFIG_USE_HOTSPOT_WIFI_PROVISIONING` 设为 `n`。`StartWifiConfigMode()` 的注释写明永远不要启动上游配网热点，实际调用 `requestAppSetup()`，也就是官方 App。
- 两版都有编译期地址：`CONFIG_OTA_URL` 默认 `https://api.tenclass.net/xiaozhi/ota/`，`CONFIG_STACKCHAN_SERVER_URL` 默认 `http://47.113.125.164:12800`。后者是 M5 账号和应用中心，不是语音大脑。公开源码里的登录令牌是占位字符串 `hi-stack-chan`，自己编译的固件过不了 StackChan World 的正式绑定。

1.6.2 提交说明里的「重复配网回调」不是把热点加回来。ESP-NOW 占用无线时，如果设备还停在配网模式，关掉热点会触发 `ConfigModeExit`，板级回调又会再去连接。处理方式是发现仍在配网模式就返回忙。
