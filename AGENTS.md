# Android-Ultimate-MultiBoot 协作说明

从 README.md、PORTING.md 和目标设备目录进入。先运行 `python -B -m core.devices list` 确认有哪些设备清单。不要把只有 README 的目录当作已支持的设备。

- 默认在主机上工作。没有用户对本轮具体操作的授权，不要连接、写入、重启手机或选择启动槽。
- 设备专属差异放在 devices/<vendor>/<codename>。不允许让未知设备回退到小米适配。保留认证、输入身份、失败拒绝和数据隔离检查。
- 文档用简体中文，重要入口同步 README_EN.md。新增依赖需保留来源与许可。禁止提交凭据、设备标识、原始日志、固件、虚拟磁盘和缓存。
- 正常改动执行 `python -B -X utf8 tests/host/run_ci.py --storage-protection`。完整测试和环境条件见 docs/testing.md。
- 分开报告离线测试、历史实测、本轮真机结果和未验证项。历史记录不授予新的操作权限。
- 通过自己的分支提交 PR。未经用户明确授权不要发布、推送或更改远程权限。
