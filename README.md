# ZWRT 固件自动构建 · F7005MV3 和 G7615 V1

[![构建状态](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/actions/workflows/zwrt.yml/badge.svg)](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/actions/workflows/zwrt.yml)
[下载最新固件](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/releases/latest) · [历史版本](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/releases)

每天北京时间 **00:00**，GitHub Actions 从 [fxfall/ZWRT 的 next 分支](https://github.com/fxfall/ZWRT/tree/next) 读取最新提交号，与已正式发布的 ZWRT Release 说明中的完整提交号比对。**已发布的提交跳过编译和发布**，Actions 中只保留检查记录。

如果当前提交尚未发布，两款机型会并行编译同一版源码，校验通过后一起发布。如果构建或发布失败，下次定时检查时仍会尝试构建当时的最新提交。

## 选择固件

| 机型 | 文件名中的标识 | 持久安装前确认 |
| --- | --- | --- |
| [中兴 ZXHN F7005MV3](https://github.com/fxfall/ZWRT/blob/next/docs/flashing/ttl-flash-f7005mv3.md) | `zx279133-zte_f7005mv3` | ZX279133，共享 UBI 分区布局 |
| [中兴 ZXHN G7615 V1](https://github.com/fxfall/ZWRT/blob/next/docs/flashing/ttl-flash-g7615.md) | `zx279132-zte_g7615` | ZX279132，需兼容的 Syzygy 双 UBI 引导，原厂引导不可直接刷入持久包 |

新版 Release 包含四份固件、两个机型各自的 APK 源压缩包和 `SHA256SUMS.txt`。两款机型共用上游 `zte/zx279133` 编译目录，文件名按各自的芯片区分。请按**机型标识**选择。G7615 V1 与 G7615A、G7615 V2、G7615AV5 的固件不能混用。

- `*-initramfs.itb` 用于内存启动测试。
- `*-squashfs-sysupgrade.bin` 用于持久安装。先备份设备并核对引导、分区及校验值。自动构建未经实机验证。

下载全部附件后，在同一目录运行 `sha256sum -c SHA256SUMS.txt`。仅下载单个文件时可用 PowerShell 的 `Get-FileHash -Algorithm SHA256 -Path 文件名` 与清单逐项核对。

## 默认软件包

定时和手动构建均保留上游机型默认软件包，启用简体中文 LuCI，并为两款机型内置以下工具。

| 用途 | 软件包 | 说明 |
| --- | --- | --- |
| 网络诊断 | `tcpdump`、`iperf3` | 抓包和网络吞吐量测试 |
| 系统管理 | `htop`、`curl`、`nano` | 查看进程、请求网络资源和编辑文件 |
| 网页终端 | `luci-app-ttyd` 和简体中文语言包 | 上游默认使用 `@lan` 和 `/bin/login`，请先设置系统密码 |
| 系统监控 | `luci-app-statistics` 和简体中文语言包 | 通过 collectd 和 RRDTool 绘制 CPU、内存、负载和接口统计图表。数据默认保存在 `/tmp/rrd`，重启后清空 |
| OpenClash | `luci-app-openclash` | 使用 ZWRT 锁定的 LuCI 软件源版本和依赖，默认关闭。未预装代理核心、订阅或个人配置 |

OpenClash 版本随 ZWRT 的 `feeds.conf.default` 更新。使用前在 LuCI 中下载匹配的核心并配置订阅。光猫只做二层桥接时，安装插件不会自动代理主路由的拨号流量。

## 专属 kmod 软件源

参考 [ZWRT 教程第 7 节](https://github.com/fxfall/ZWRT/issues/269)。每次正式编译使用各机型本次生成的签名索引与软件包，保留原来的系统源和 `customfeeds.list`。固件内的 `/etc/apk/repositories.d/zwrt-kmods.list` 指向本机型、本次构建的 [GitHub Pages 目录](https://gradual-wu.github.io/F7005MV3-zwrt-auto-build/)。无需手工添加公钥或关闭签名检查。

定时构建和手动构建默认启用 `CONFIG_ALL_KMODS=y`。可选模块编译成独立 APK，固件仍内置机型和插件所需的模块。手动运行时取消 `all_kmods` 可仅发布该配置实际编译的软件包。包含完整模块的构建需要更长时间和更多磁盘空间。

设备可以联网且 Pages 部署成功后，在光猫终端运行以下命令。最后一行以 USB 网卡驱动为例，仅在需要时执行。

```sh
cat /etc/apk/repositories.d/zwrt-kmods.list
apk update
apk search 'kmod-usb-net-*'
apk add kmod-usb-net-rtl8152
```

- 工作流核对固件内的公钥与源地址，验证 `packages.adb` 签名，并通过该索引读取 `kmod-tun`。Release 里的 `kmods-机型-运行ID-重试序号.tar.zst` 包含 `packages/`，和对应固件一起列入 SHA-256 清单。不同机型、不同构建批次的模块不能混用。
- [Pages 工作流](.github/workflows/pages.yml) 在发布成功后自动部署，最多保留最近 3 批完整软件源，总文件大小限制为 850 MiB。需要重建站点时，可单独运行 `ZWRT kmod feeds`，无需重编固件。首次使用或 Fork 时，需把仓库 Settings → Pages → Source 设为 GitHub Actions。
- 旧版源下线或光猫无法访问 GitHub 时，在局域网电脑下载对应 Release 的压缩包并核对校验值，运行 `tar --zstd -xf 文件名.tar.zst`，然后用 `python3 -m http.server 8000 --directory packages` 提供文件。将光猫 `zwrt-kmods.list` 中的地址换成 `http://电脑的局域网地址:8000/packages.adb` 后执行 `apk update`。仅在可信局域网临时使用，操作完成后停止文件服务。

## 构建与发布

- 构建启用 initramfs 和 SquashFS，不需要设备备份、注册参数或拨号凭据。工作流先检查 `make defconfig` 生成的配置，再核对成品 `.manifest` 软件包清单，缺少指定软件包时停止发布。
- [工作流](.github/workflows/zwrt.yml) 在 Ubuntu 24.04 上编译。[校验脚本](scripts/collect.py) 对照上游生成的 `profiles.json` 检查机型、镜像大小与 SHA-256。发布前再次比对两份构建清单与四个附件。任何机型缺失或校验失败都会中止发布。
- 每次发布用北京时间日期、上游短提交号和运行序号区分。Release 内附上游提交和构建日志。构建任务仅有仓库读取权限，发布任务使用 GitHub 内置令牌。
- 手动构建可进入 [Actions → ZWRT nightly](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/actions/workflows/zwrt.yml)，选择 `Run workflow` 和 `main`，即使已有相同版本也会重新构建和发布。推送工作流或脚本改动只检查发布记录和双机型配置。
- GitHub 可能暂停长期无活动的公开仓库定时任务。若出现暂停提示，请在 Actions 页面重新启用，详见 [GitHub 定时任务说明](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)。

## Release 更新清单

每次发布都以上一次正式发布的 ZWRT 固件为基准，跳过草稿和预发布版。工作流从上一版说明首行读取完整的上游提交号，并与本次实际编译的提交比较。生成的清单同时显示在 Actions 的运行摘要和 Release 详情中。

- **ZWRT 上游**列出源码变化。**本仓库构建与配置**比较上次发布标签和本次工作流提交，单独列出插件、打包和自动化等改动。
- 每条记录保留提交标题并链接到原始提交。修复与回退根据标题关键词及 `Fixes:` 标记自动归类。清单覆盖整个上游项目，可能包含其他机型的变化。
- 正文最多展示 80 条上游提交和 20 条本仓库提交，附完整对比链接。首次发布、相同源码重编、分叉或回退会分别说明。对比接口暂时不可用时，保留对比链接并继续发布。

## 构建缓存

每个机型单独缓存下载目录、已安装的主机工具与交叉编译工具链，以及 ccache 编译结果（每款上限 1200 MB）。工作流只在配置、工具源码和宿主环境指纹一致时恢复工具链。缓存命中情况见各个 Cache 步骤，ccache 统计见运行摘要。

首次运行需要生成缓存，之后的运行仍会重新打包和校验固件。手动运行时可勾选“跳过所有缓存，执行干净构建”来排查缓存问题。缓存不包含成品固件。

修改脚本后可运行 `python3 -m unittest discover -s scripts -v` 检查机型和摘要校验逻辑。
