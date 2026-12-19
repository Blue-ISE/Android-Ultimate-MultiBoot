# Android-Ultimate-MultiBoot

> **容量保护实验** · [进展和实验边界](docs/storage-protection.md)。此处包含 11 个补丁。异步增长仍未完成端到端验证。

**MultiOS** 是一个面向 Android 多系统的开源研究框架。目标是在同一台手机上运行相互独立的系统，让它们按需使用同一块存储的空闲容量。

[English](README_EN.md) · [移植新设备](PORTING.md) · [研发历程](docs/DEVELOPMENT.md) · [真机实测](docs/VERIFICATION.md) · [架构与上游](docs/ARCHITECTURE.md) · [复现指南](docs/testing.md)

## 两套系统，一份空闲空间

假设你今天在 A 上装了一个游戏。明天切到 B，B 应当看到剩余空间减少，同时保留自己的应用、设置和密码。小米 15 参考实现让两个独立的 F2FS 卷从同一个 dm-thin 池获得物理块。两套系统交替启动。

```text
      系统 A                    系统 B
  独立数据与凭据             独立数据与凭据
         │                        │
       thin A                   thin B
         └───────────┬────────────┘
                共享物理存储池
```

**当前是源码研究版，不能直接刷机。** 共享池的实际余量已经能反馈给应用。池满时的安全写回、回收与持续增长仍在研究。单独安装切换模块无法创建双系统。请勿在存有唯一数据副本的手机上实验。

## 设备进度

| 设备 | 状态 | 已有证据 |
| --- | --- | --- |
| [Xiaomi 15 · dada](devices/xiaomi/dada/README.md) | 首个参考实现 | 原工程一台 512 GB 设备曾完成双向切换、各自解锁进入桌面及容量反馈验收。移入此框架后仅做主机复测 |
| [OnePlus](devices/oneplus/README.md) | 待贡献 | 暂无适配机型 |
| [Google](devices/google/README.md) | 待贡献 | 暂无适配机型。小米 15 上使用的 PixelOS 是 ROM 名称 |

历史实验中，两个方向都出现过对方无法启动的情况，随后先后重建过 A、B 数据环境。不能由此推断支持无损迁移、任意 ROM 或 OTA 更新。见[故障和对照记录](docs/VERIFICATION.md)。

## 从本地开始

在仓库根目录使用 Python 3.11 或更高版本。以下命令只读取仓库中的文件，无需手机、联网或管理员权限。

```sh
python -B -m core.devices list
python -B -m core.devices check xiaomi/dada
python -B -m core.devices check xiaomi/dada --json
```

第一条列出已登记设备。第二条核对身份、补丁路径和 SHA-256，并按清单顺序列出内核补丁。第三条给自动化工具或 AI 返回相同的结构化输入。检查通过只说明本地资料一致，不能证明补丁可应用或手机能正常启动。

准备好 GCC、Bash 和 Node.js 22 及以上后，可运行离线必测项。详细依赖见[测试说明](docs/testing.md)。

```sh
python -B -X utf8 tests/host/run_ci.py --storage-protection
```

## 代码地图

| 目录 | 负责什么 |
| --- | --- |
| [core](core) | 设备清单、文件校验、维护事务和通用解析 |
| [kernel](kernel) | dm-thin、F2FS 等存储补丁。厂商内核接口补丁跟随具体设备 |
| [storage](storage) | 存储激活、映射检查、元数据、容量计算和离线布局工具 |
| [android](android) | Android 启动就绪、挂载、框架容量反馈与初始化策略 |
| [manager](manager) | 切换界面公共资源、上游 SDK、模块打包。设备控制器由适配目录提供 |
| [devices](devices) | 按厂商与代号隔离 ROM、策略、控制器、厂商补丁和设备清单 |
| [tests](tests/host) | 模拟切槽、WebUI、原生 C、清单和错误路径测试 |
| [docs](docs) | 研发历程、架构、复现、实测和后续计划 |

## 代码范围与贡献

- `main` 提供双安卓参考实现与通用框架。小米 15 清单含 11 个内核补丁。
- 其中 8 个补丁构成双安卓基线，另外 3 个补丁及配套测试用于容量保护实验。异步增长仍缺少完整运行验证。

新机型请先阅读[移植指南](PORTING.md)。欢迎从自己的 Fork 提交 PR，由维护者审核。请参阅[贡献指南](CONTRIBUTING.md)、[安全报告](SECURITY.md)和[路线图](docs/ROADMAP.md)。

## 来源与许可

本项目从 **Xiaomi15-MultiOS** 的独立双安卓源码仓库演进而来。[迁移记录](docs/MIGRATION.md)列出来源提交和新旧路径。保留原项目及上游作者的署名与许可。

项目发起人及维护者 [@Blue-ISE](https://github.com/Blue-ISE) · [项目主页](https://github.com/Blue-ISE/Android-Ultimate-MultiBoot) · [署名与联系](AUTHORS.md)

Copyright 2026 Xiaomi15-MultiOS Contributors

[Apache-2.0](LICENSE) · [GPL-2.0-only](LICENSES/GPL-2.0-only.txt) · [许可范围与署名](NOTICE) · [第三方来源](manager/ksu/third_party/NOTICE.md)
