# 内核补丁与顺序

通用存储补丁放在 [patches](patches)，厂商兼容补丁放在对应设备目录。不要按文件名字典序或目录顺序应用。使用目标机型的 [device.json](../devices/xiaomi/dada/device.json) 核对基线和顺序。

```sh
python -B -m core.devices check xiaomi/dada
```

该命令只读取本地文件并检查摘要。P1 和 P10 是内核接口适配，P2 引入上游内联加密支持，P16-0001 处理设备 SELinux 兼容性，P16-0002 至 0005 处理存储元数据和容量反馈。容量保护实验使用 P16-0006 至 0008。完整来源见[架构文档](../docs/ARCHITECTURE.md)。

更换基线必须重新验证补丁上下文、模块依赖和完整构建。所有内核补丁的原作者和许可见 [NOTICE](../NOTICE)。
