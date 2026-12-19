# Xiaomi 15 · dada

这里是第一个参考适配。来源为 Xiaomi15-MultiOS 的双安卓验收代码。原机历史结果见[实测记录](../../../docs/VERIFICATION.md)，本次重构只在主机上复测。

| 项目 | 参考值 |
| --- | --- |
| 机型 | Xiaomi 15 国行，SM8750，512 GB |
| A / B | NexusHyper 4.1.2 / PixelOS 17.0-20261023-0709 |
| 数据 | 每侧独立 F2FS，共用 440 GiB 池，1 MiB 分配粒度 |
| 软件锁定 | [内核输入与顺序](device.json) · [ROM 和工具链摘要](../../../docs/ARCHITECTURE.md) |

## 设备专属内容

- [android_integration.py](android_integration.py)、[startup_payload.py](startup_payload.py) 与 [policy](policy) 绑定原机的 ROM、配置和策略。它们是离线适配组件。
- [bootcontrol_countrycode.py](bootcontrol_countrycode.py)、[stock_ab_reuse_policy.py](stock_ab_reuse_policy.py) 与 [gatekeeper_isolation_policy.py](gatekeeper_isolation_policy.py) 保留已核对版本的前置条件。更换 ROM 后需重新评估。
- [kernel](kernel) 存放厂商接口和 SELinux 兼容补丁。其他存储补丁在[通用补丁目录](../../../kernel/patches)，按清单交错排列。
- [ksu](ksu) 只存放这台设备的控制器、安装检查、模块元信息及系统名称相关界面。通用文件由[打包器](../../../manager/build_ksu_module.py)按清单组合。

不要将参考参数当作设备探测结果。不能仅通过修改代号、放宽校验或替换哈希来支持新硬件。
