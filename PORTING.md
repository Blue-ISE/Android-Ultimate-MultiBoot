# 移植到另一台 Android 手机

[项目首页](README.md) · [设备模板](devices/device.example.json) · [小米 15 参考清单](devices/xiaomi/dada/device.json) · [贡献流程](CONTRIBUTING.md)

先回答一个问题：这台设备是否具备两套系统可以独立使用的启动、存储、凭据和恢复路径？不要仅按处理器或品牌判断兼容性。本指南覆盖离线评估、代码接入和验证标准，不提供通用刷机命令。

## 1. 先做差异表

在自己的工作分支为新设备准备 README，使用通用型号、代号、公开版本和非敏感的对照结论。没有证据的项目写“未知”。

| 检查项 | 需要记录的事实 | 何时停止沿用已有方案 |
| --- | --- | --- |
| 启动与恢复 | 两个系统的版本、启动镜像组合、BootControl 接口、独立恢复条件 | 无法确认可恢复，或把 OTA 槽误当作两套独立系统 |
| 分区与更新 | 实际 A/B 覆盖范围、动态分区、快照合并和备用槽复用行为 | 任一系统仍可能把对方当作可回收空间 |
| 内核与模块 | 内核基线、页大小、工具链、KMI、厂商模块、dm-thin、F2FS 和加密依赖 | 符号、模块加载、加密或存储能力尚未通过检查 |
| 存储 | 物理预算、映射元数据、分配粒度、独立逻辑卷和冷态一致性 | 需要套用其他设备的偏移、身份或几何才能继续 |
| 用户凭据 | Android metadata、FBE、KeyMint、GateKeeper 的用户编号及初始化范围 | 初始化可能清理另一系统的用户或密钥 |
| 容量反馈 | 文件系统、FUSE、内部卷接口和设置页是否使用同一预算 | 只拿到锁屏占位结果或仅看到设置页数字 |

可对照 [AOSP Virtual A/B](https://source.android.com/docs/core/ota/virtual_ab)、[KMI](https://source.android.com/docs/core/architecture/kernel/stable-kmi) 和[元数据加密](https://source.android.com/docs/security/features/encryption/metadata)。虚拟 A/B 使用快照的安排不能直接当作长期共存的两套系统。

## 2. 登记一个离线提案

把 [device.example.json](devices/device.example.json) 复制到 `devices/<vendor>/<codename>/device.json`，例如 `devices/example/demo/device.json`。样例仅供本地练习，不要把演示设备作为真实支持提交。厂商和代号均用小写字母开头，可含小写字母、数字、下划线和连字符。

| 字段 | 内容 |
| --- | --- |
| schema | 整数 1 |
| device | 与目录完全一致的 vendor/codename |
| model、soc | 公开型号与平台 |
| status | 起步为 proposal。reference 用于维护者已审阅并具有独立证据的参考实现 |
| slots | a、b 两个系统的版本描述 |
| kernel_base | 对应内核源码版本，未知时明确写 unknown |
| patches | 有序列表。每项只含 path 和 sha256。proposal 可为空，reference 必须列出补丁 |

允许的补丁目录只有 `kernel/patches/` 和该机型自己的 `devices/<vendor>/<codename>/kernel/`。使用仓库根目录相对路径、正斜杠和 LF 换行。校验值应来自独立复核过的输入。路径不能越界、重复或跳到其他机型目录。

```sh
python -B -m core.devices list
python -B -m core.devices check example/demo --json
```

清单只描述公开输入。它不包含本机分区表、真实用户数据、密钥或写入指令。增加清单不会开启打包权限。检查器不验证厂商签名、补丁语义和硬件兼容性。

## 3. 按设备边界提交实现

1. 优先复用通用层。专属的系统输入校验、策略、内核兼容补丁和切换控制器留在新设备目录。保留来源、许可和精确版本。
2. 参考 [dada](devices/xiaomi/dada/README.md) 分析差异。小米特有的备用槽复用、厂商二进制版本和凭据处理不应直接带到另一台设备。
3. 为新机型增加独立的正常与失败测试，至少覆盖错误目标、错误输入、重复请求、异常读回、另一侧数据标记和未完成的更新。使用模拟服务和普通文件。
4. 模块打包器目前只认可 xiaomi/dada。新的设备控制器、安装检查、元数据和界面适配需要独立审阅和测试。更改代号或状态不能代替这一步。不要向公共代码加入某台设备的回退默认值。

## 4. 按证据分阶段验收

- **主机**：运行 `python -B -X utf8 tests/host/run_ci.py --storage-protection`。新提案要通过清单检查。
- **内核与隔离环境**：分开记录补丁应用、目标文件编译、完整内核及模块构建、普通文件虚拟后端实验。检查双 ID、写回、回收、异常退出与冷态重挂。不得用一项成功替代下一项。
- **真机**：只有在机主授权、备份与恢复条件齐备时才安排。分别记录两个方向的启动、可操作桌面、各自解锁与数据标记，再比对容量。不要把实验机写满，也不要用一台设备的结果推断整个系列。
- **提交 PR**：写明已做和未做的验证、失败前提、依赖和复现方式。只提交脱敏结论。参考[历史证据的写法](docs/VERIFICATION.md)。
