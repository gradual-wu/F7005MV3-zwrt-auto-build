# G7615 V1 出差版

选择文件名含 `zte_g7615-travel-` 的固件。仅适用于 ZX279132 的 G7615 V1。原厂引导请先使用内存版，正式包要求兼容的 Syzygy 引导和分区。升级时保留的旧配置可能覆盖本页默认值。固件没有预置密码、订阅、家庭网段或组网密钥。

## 首次使用

1. 断开上联，将电脑接到 LAN2、3 或 4。自动获取地址，打开 [管理页面](http://192.168.88.1/)，先设置 root 密码。新配置默认关闭无线和代理。
2. 在私有 SSH 终端运行 `travel-wifi`，输入 `yes`，保存显示的两套随机 WPA2 密码。再次运行会轮换密码。按使用地设置国家码。
3. LAN1 通过 DHCP 连接酒店网线。无线中继在 Travelmate 选择 `wwan` 并启用。手机共享预设 `usbwan` 绑定 `usb0`，实际接口可能不同。三种上联的路由跃点分别是 10、20、30，不主动检测酒店认证是否过期。
4. `Travel_Main` 使用 192.168.88.0/24，可管理设备、使用代理或访问家庭网络。`Travel_Direct` 使用 192.168.89.0/24，独立防火墙区，预设绕过两套代理，方便酒店网页认证。若需要，先关闭代理再认证。

## 切换代理

在两个 LuCI 插件中分别导入、选择并保存可用配置。首次使用可先在各自页面单独试运行，关闭一个后再启动另一个。SSH 命令不会复制订阅或修改节点信息。

| 命令 | 用途 |
| --- | --- |
| `travel-proxy prism` | 启用 Prism 和内置的 [mihomo-zte v1.19.34-zxsec.5](https://github.com/v62p7w24s9-pixel/mihomo-zte/releases/tag/v1.19.34-zxsec.5)，使用独立路径 `/usr/bin/mihomo-zte` |
| `travel-proxy openclash` | 切换到 OpenClash 和 [官方 Mihomo v1.19.36](https://github.com/MetaCubeX/mihomo/releases/tag/v1.19.36)，使用 Meta 核心和默认存储位置 |
| `travel-proxy off` | 停止两个代理，便于认证或排障 |
| `travel-proxy status` | 查看两套服务的启用和运行状态 |
| `travel-status` | 查看上联、隧道和 NPU 计数 |

切换命令先检查目标配置文件和核心，确认另一套服务已退出才启动。若新服务启动失败，检查日志后手动切回。直接用 LuCI 启停时需自行保持互斥。服务进程运行不保证订阅可用，NPU 直通和硬件加密需分别实测。

## EasyTier 回家

在 LuCI 中设置 [EasyTier 2.6.4](https://github.com/EasyTier/EasyTier/releases/tag/v2.6.4) 的网络名、密钥、节点和独立虚拟地址。保留 `tun0` 和预置的防火墙区域。确认家中节点已发布家庭网段，避免与酒店、出差路由的网段冲突。

通过 SSH 运行 `travel-home 家庭网段 虚拟网段`，例如 `travel-home 192.168.50.0/24 10.20.30.0/24`，请换成自己的 IPv4 网段。命令同时设置主网访问权限和禁止这些目标经 WAN 转发的规则，并重载防火墙。运行 `travel-home` 查看设置，`travel-home off` 同时关闭这两条规则。先用 IP 测试家庭访问，启用代理后再复测分流。

## 构建说明

[prepare.sh](prepare.sh) 校验 [固定的 SHA-256 清单](sources.sha256)，将 EasyTier、两套 ARM64 代理核心、[EasyTier LuCI](https://github.com/EasyTier/luci-app-easytier/tree/v2.6.4) 和首启脚本装入独立构建目录。[出差版配置](seed.config) 保留中文 LuCI、PON、SQM、网络诊断及 USB 共享驱动，省去普通版额外添加的网页终端和统计图表。运行期无需另下代理核心，订阅和规则数据由用户自行配置。
