# ZWRT 每日固件 · F7005MV3 和 G7615 V1

[![构建状态](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/actions/workflows/zwrt.yml/badge.svg)](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/actions/workflows/zwrt.yml)
[下载最新固件](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/releases/latest) · [历史版本](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/releases)

每天北京时间 **00:00**，GitHub Actions 从 [fxfall/ZWRT 的 next 分支](https://github.com/fxfall/ZWRT/tree/next) 取一次提交号，两台机型并行编译同一版源码。即使上游没有新提交，仍会按日构建。定时任务可能排队，固件在编译和校验完成后发布。

## 选择固件

| 机型 | 文件名中的标识 | 持久安装前确认 |
| --- | --- | --- |
| [中兴 ZXHN F7005MV3](https://github.com/fxfall/ZWRT/blob/next/docs/flashing/ttl-flash-f7005mv3.md) | `zte_f7005mv3` | ZX279133，共享 UBI 分区布局 |
| [中兴 ZXHN G7615 V1](https://github.com/fxfall/ZWRT/blob/next/docs/flashing/ttl-flash-g7615.md) | `zte_g7615` | ZX279132，需兼容的 Syzygy 双 UBI 引导，原厂引导不可直接刷入持久包 |

每个 Release 包含四份固件和 `SHA256SUMS.txt`。两款机型共用上游 `zte/zx279133` 编译目标，请按**机型标识**选择。G7615 V1 与 G7615A、G7615 V2、G7615AV5 的固件不能混用。

- `*-initramfs.itb` 用于内存启动测试。
- `*-squashfs-sysupgrade.bin` 用于持久安装。先备份设备并核对引导、分区及校验值。自动构建未经实机验证。

下载全部附件后，在同一目录运行 `sha256sum -c SHA256SUMS.txt`。仅下载单个文件时可用 PowerShell 的 `Get-FileHash -Algorithm SHA256 -Path 文件名` 与清单逐项核对。

## 构建与发布

- 使用上游机型默认软件包，启用简体中文 LuCI、initramfs 和 SquashFS。构建不需要设备备份、注册参数或拨号凭据。
- [工作流](.github/workflows/zwrt.yml) 在 Ubuntu 24.04 上编译。[校验脚本](scripts/collect.py) 对照上游生成的 `profiles.json` 检查机型、镜像大小与 SHA-256。任何一款失败都不会发布不完整的版本。
- 每次发布用北京时间日期、上游短提交号和运行序号区分。Release 内附上游提交和构建日志。构建任务仅有仓库读取权限，发布任务使用 GitHub 内置令牌。
- 手动构建可进入 [Actions → ZWRT nightly](https://github.com/gradual-wu/F7005MV3-zwrt-auto-build/actions/workflows/zwrt.yml)，选择 `Run workflow` 和 `main`。推送工作流或脚本改动只执行双机型配置检查。
- GitHub 可能暂停长期无活动的公开仓库定时任务。若出现暂停提示，请在 Actions 页面重新启用，详见 [GitHub 定时任务说明](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)。
