# 从 Xiaomi15-MultiOS 到 Android-Ultimate-MultiBoot

[首页](../README.md) · [移植流程](../PORTING.md) · [历史真机记录](VERIFICATION.md)

这个仓库沿用原项目的自研代码、测试、第三方文件和历史验证记录。采用独立 Git 历史，在本地整理。没有引入原开发环境、用户数据、整套 ROM 或私人实验记录。

| 来源 | 起始版本 |
| --- | --- |
| 原工程双安卓历史验收节点 | `243f967d` |
| [Xiaomi15-MultiOS 首次公开版本](https://github.com/Blue-ISE/Xiaomi15-MultiOS/commit/7851c7398247550e952bc250b914abd60b83215f) | `7851c7398247550e952bc250b914abd60b83215f`，含容量保护实验 |

历史验收节点仅用于溯源。公开版本可通过上表链接核对。设备上的安装路径、模块 ID、就绪属性和用于验证输入的常量没有因项目改名而统一重命名。

## 旧目录对照

| 原有组件 | 当前入口 |
| --- | --- |
| MultiOS/deployment | [文件与事务](../core)、[元数据及布局](../storage)、[Android 策略](../android)和[小米专属变换](../devices/xiaomi/dada) |
| MultiOS/storage/native、MultiOS/recovery | [存储核心](../storage/native)、[维护环境公用源码](../storage/recovery) |
| MultiOS/data_manager | [共享池健康检查](../storage/health.py) |
| MultiOS/startup、MultiOS/storage/android | [就绪流程](../android/startup)、[Android 框架](../android/framework)、[设备策略](../devices/xiaomi/dada/policy) |
| MultiOS/slot_manager | [通用模块文件和打包器](../manager)、[小米机型控制器与界面差异](../devices/xiaomi/dada/ksu) |
| BuildSystem/build_os4/patches | [存储补丁](../kernel/patches)和[小米厂商兼容补丁](../devices/xiaomi/dada/kernel) |
| Tests/host | [主机测试](../tests/host) |

构建系统仍按 vendor/multios 源码树布局引用模块，Soong 可见性和 C 相对引用已经随目录更新。没有在本次整理中重新构建 Android 产品。历史工具对特定 ROM、A/B 拓扑、F2FS 和内核接口仍有依赖。放进公共目录的代码也需要新设备自己验证。

## 兼容性检查

参考适配的打包器按明确文件清单合并两处资源。迁移时在同一台主机、相同 Python 环境中，将原版与新版生成的切换模块 ZIP 逐字节比对，内容一致。该比较只覆盖模块封装，不涉及设备安装或启动。不同压缩库版本可能产生不同的压缩字节，复核时还应比较内部文件、权限和摘要。

额外增加的检查覆盖设备身份、路径范围、补丁摘要、错误设备拒绝、模块内机型校验以及新增提案的发现。内核补丁原文不因移动目录而重新生成。
