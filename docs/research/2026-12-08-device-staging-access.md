---
okf: v0.1
type: Research
title: 已配网的官方1.5.1如何改OTA及独立暂存端点
timestamp: 2026-12-08
---

# 已配网的官方1.5.1如何改OTA及暂存接入

用户已醒，babu/Tailscale在线、机器人仍关机，授权安排独立暂存与回退，不动原Hub。用户补充确认昨晚Advanced已存OTA16688、15dBm、BSSID与睡眠不勾，只用家庭2.4GHz。不能把“首次配网记录”误当作“已配网后仍会自动显示热点”。

## 关于reset的结论

- 改OTA不要求恢复出厂。锁定依赖的`/advanced/submit`直接在wifi命名空间更新ota_url并commit，没有仅首次可写的限制，也不删除SSID。Advanced Save与Wi-Fi Connect是不同按钮；只改地址不必重填Wi-Fi。[保存实现](https://github.com/78/esp-wifi-connect/blob/a7b34167750f0188486b489240268d0f7c306caf/wifi_configuration_ap.cc#L589-L657)
- 但配网页只在配置热点期间提供。已存Wi-Fi可连上时，正常AI.AGENT启动不保证出现热点；不能让用户随便长按或按RST。StackChan板级回调没有启用通用EnterWifiConfigMode。[板级代码](https://github.com/m5stack/StackChan/blob/edfb00d/firmware/main/hal/board/stackchan.cc#L750-L757)
- 已确认的非重置入口是已存Wi-Fi暂时无法连接，约60秒超时后StopStation并StartConfigAp，保留SSID。用户选择让家中Cursor临时关闭2.4GHz；babu已通过SSH核查走enp1s0有线。pcmini也需保留可恢复路由设置的管理链路。仅禁互联网可能不触发Wi-Fi连接超时。[Wi-Fi状态机](https://github.com/78/xiaozhi-esp32/blob/v2.2.4/main/boards/common/wifi_board.cc#L89-L176)
- 不推荐Factory Reset、刷机、SETUP里另走App/World，也不切占原Hub16688来省掉设备配置。需要实测热点入口，若90秒无热点先停止并记录屏幕，不升级操作。

## 独立端点已验证

独立导出位于babu的`~/.local/share/stackchan-staging/20261208-device`，新进程监听192.168.31.100:16698/16699，原Hub仍PID22781及16688/16689。没有注册systemd或自启动，没有修改原代码/配置/模型；复用只读模型和依赖，新目录保存其余状态。

实际检查通过：16698合成OTA POST返回1.5.1、firmware.url空、WS16699；合成WS握手回显16kHz/单声道/60ms；无admin及固件下载路由。对原16688仅做一次只读回退响应检查，仍1.5.1、空升级URL和WS16689。测试使用显式synthetic client-id，机器人当时仍关机。

第一轮启用小麦短问答与匿名在线音乐，Hermes、长期记忆、网页搜索、粘性模型切换均关闭，初始数字增益30。CPU线程受限、进程nice10；新HTTP页面有状态和音乐停止后备按钮。临时凭据配置600且不入git，Landlock不允许写原目录。

完整步骤见[切换与回退手册](../reference/device-staging-cutover.md)。还未验证物理设备接入、首音、音质和语音打断；固件保持1.5.1。服务就绪不表示设备已切入，需收到真实hello再开始验收。
