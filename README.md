# ZWRT 固件自动构建 · F7005MV3 和 G7615 V1

[![构建状态](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/actions/workflows/zwrt.yml/badge.svg)](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/actions/workflows/zwrt.yml)
[下载最新固件](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/releases/latest) · [历史版本](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/releases)

每天北京时间 **00:00**，GitHub Actions 从 [fxfall/ZWRT 的 master 分支](https://github.com/fxfall/ZWRT/tree/master) 读取最新提交号，与已正式发布的 ZWRT Release 说明中的完整提交号比对。**同一提交已有三套完整固件和校验清单时跳过编译和发布**，Actions 中只保留检查记录。

如果缺少任一版本，F7005MV3 普通版、G7615 V1 普通版和 G7615 V1 出差版会并行编译同一版源码，校验通过后一起发布。如果构建或发布失败，下次定时检查时仍会尝试构建当时的最新提交。

## 选择固件

| 机型 | 文件名中的标识 | 持久安装前确认 |
| --- | --- | --- |
| [中兴 ZXHN F7005MV3](https://github.com/fxfall/ZWRT/blob/master/docs/flashing/ttl-flash-f7005mv3.md) | `zx279133-zte_f7005mv3` | ZX279133，共享 UBI 分区布局 |
| [中兴 ZXHN G7615 V1](https://github.com/fxfall/ZWRT/blob/master/docs/flashing/ttl-flash-g7615.md) | `zx279132-zte_g7615` | ZX279132，需兼容的 Syzygy 双 UBI 引导，原厂引导不可直接刷入持久包 |

每次发布包含**六份固件和一份校验清单**。文件名标注工作流开始时的北京时间日期（`yyMMdd`）和 ZWRT 上游提交号前 8 位。以 2026 年 12 月 28 日的 `c5764c3e` 为例，三种内存版分别为

- `zwrt-zte-zx279133-zte_f7005mv3-261228-c5764c3e-initramfs.itb`
- `zwrt-zte-zx279132-zte_g7615-261228-c5764c3e-initramfs.itb`
- `zwrt-zte-zx279132-zte_g7615-travel-261228-c5764c3e-initramfs.itb`

**有 `-travel-` 的是 [G7615 V1 出差版](travel/README.md)**，专为酒店上网和异地组网配置，带 Prism、mihomo-zte、OpenClash、官方 Mihomo、EasyTier 和 Travelmate。LAN1 预设为 WAN，LAN2–4 接电脑，管理地址为 `192.168.88.1`。

F7005MV3 使用 `zte/zx279133`，G7615 V1 的两个版本均使用 `zte/zx279132`。请按**机型标识**选择。G7615 V1 与 G7615A、G7615 V2、G7615AV5 的固件不能混用。

- `*-initramfs.itb` 用于内存启动测试。
- `*-squashfs-sysupgrade.bin` 用于持久安装。先备份设备并核对引导、分区及校验值。自动构建未经实机验证。

下载全部附件后，在同一目录对本次清单执行校验，例如 `sha256sum -c SHA256SUMS-261228-c5764c3e.txt`。仅下载单个文件时可用 PowerShell 的 `Get-FileHash -Algorithm SHA256 -Path 文件名` 与清单逐项核对。

## 普通版默认软件包

F7005MV3 额外集成 [Carbon 主题](https://github.com/mrjoechen/luci-theme-carbon/tree/805c26bee28e42a3916072cd05ba140df5368d5c) 和简体中文包。构建时固定主题提交，保留上游的首次注册脚本。首次注册 Carbon 时可能自动切换主题，升级后请在 LuCI 中核对。

两个普通版均保留上游机型默认软件包，启用简体中文 LuCI，并为两款机型内置以下工具。

| 用途 | 软件包 | 说明 |
| --- | --- | --- |
| 网络诊断 | `tcpdump`、`iperf3` | 抓包和网络吞吐量测试 |
| 系统管理 | `htop`、`curl`、`nano` | 查看进程、请求网络资源和编辑文件 |
| 网页终端 | `luci-app-ttyd` 和简体中文语言包 | 上游默认使用 `@lan` 和 `/bin/login`，请先设置系统密码 |
| 系统监控 | `luci-app-statistics` 和简体中文语言包 | 通过 collectd 和 RRDTool 绘制 CPU、内存、负载和接口统计图表。数据默认保存在 `/tmp/rrd`，重启后清空 |

## 构建与发布

- 构建启用 initramfs 和 SquashFS，不需要设备备份、注册参数或拨号凭据。工作流先检查 `make defconfig` 生成的配置，再核对成品 `.manifest` 软件包清单，缺少指定软件包时停止发布。
- [工作流](.github/workflows/zwrt.yml) 在 Ubuntu 24.04 上编译。[校验脚本](scripts/collect.py) 对照上游生成的 `profiles.json` 检查机型、镜像大小与 SHA-256。发布前再次比对三份构建清单与六个镜像。任何机型缺失或校验失败都会中止发布。
- 每次发布用北京时间日期、上游短提交号和运行序号区分。Release 内附上游提交和构建日志。构建任务仅有仓库读取权限，发布任务使用 GitHub 内置令牌。
- 手动构建可进入 [Actions → ZWRT nightly](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/actions/workflows/zwrt.yml)，选择 `Run workflow` 和 `main`，即使已有相同版本也会重新构建和发布。推送工作流、脚本或出差版改动时只运行检查和三套配置验证，不发布固件。
- GitHub 可能暂停长期无活动的公开仓库定时任务。若出现暂停提示，请在 Actions 页面重新启用，详见 [GitHub 定时任务说明](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)。

## Release 更新清单

每次发布都以上一次正式发布的 ZWRT 固件为基准，跳过草稿和预发布版。工作流从上一版说明首行读取完整的上游提交号，并与本次实际编译的提交比较。生成的清单同时显示在 Actions 的运行摘要和 Release 详情中。

- **ZWRT 上游**列出源码变化。**本仓库构建与配置**比较上次发布标签和本次工作流提交，单独列出插件、打包和自动化等改动。
- 每条记录保留提交标题并链接到原始提交。修复与回退根据标题关键词及 `Fixes:` 标记自动归类。清单覆盖整个上游项目，可能包含其他机型的变化。
- 正文最多展示 80 条上游提交和 20 条本仓库提交，附完整对比链接。首次发布、相同源码重编、分叉或回退会分别说明。对比接口暂时不可用时，保留对比链接并继续发布。

## 构建缓存

每套构建单独缓存下载目录、已安装的主机工具与交叉编译工具链，以及 ccache 编译结果（每套上限 1200 MB）。工作流只在配置、工具源码和宿主环境指纹一致时恢复工具链。缓存命中情况见各个 Cache 步骤，ccache 统计见运行摘要。

首次运行需要生成缓存，之后的运行仍会重新打包和校验固件。手动运行时可勾选“跳过所有缓存，执行干净构建”来排查缓存问题。缓存不包含成品固件。

修改脚本后可运行 `python3 -m unittest discover -s scripts -v` 检查机型和摘要校验逻辑。
