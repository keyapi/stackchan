---
okf: v0.1
type: Reference
title: 官方1.5.1独立暂存切换与回退
timestamp: 2026-12-08
---

# 独立暂存切换与回退

**无需Factory Reset或重新绑定。** 已保存OTA可以在Advanced反复修改，难点是再次进入配网热点。源码证据与限制见[接入核查](../research/2026-12-08-device-staging-access.md)。原Hub继续16688/16689；暂存独立16698/16699。

## 切换

1. 让家里Cursor打开`http://192.168.31.100:16698/health`确认ready=true。确认pcmini关闭2.4GHz后仍能访问路由器并恢复设置，再临时关闭2.4GHz，保留5GHz和有线。babu为网线，不受影响。
2. 机器人开机进入AI.AGENT，约60秒后提示Xiaozhi-xxxx热点。90秒还没有出现就停止，报屏幕状态，不reset。
3. 手机连该热点，访问`http://192.168.4.1`。等Advanced加载原配置，只将OTA改为`http://192.168.31.100:16698/xiaozhi/ota/`，点Advanced的Save，刷新核对。
4. 15dBm、BSSID不勾、睡眠不勾及已保存Wi-Fi均保持原样。不清空OTA，不必重新填Wi-Fi。
5. Cursor恢复2.4GHz；正常重启机器人、进入AI.AGENT。Codex确认暂存收到hello后再测，先不连续说指令。

手机切回家中Wi-Fi后，`http://192.168.31.100:16698/`提供状态及暂存音乐停止按钮；仅作用于暂存连接。

## 回退

重复进入热点，将完整OTA填回`http://192.168.31.100:16688/xiaozhi/ota/`，Advanced Save并刷新核对；恢复2.4GHz，正常重启，确认连接原16689。然后再停止暂存进程。**只停暂存不等于改回设备OTA。** 不访问官方OTA，不刷机，不Factory Reset，不绑定World。

原端口回退响应已经合成POST核查：1.5.1、升级URL为空、WebSocket指向16689。设备侧步骤仍需当场验证，不能把源码路径当作用户已经切换成功。
