# 切换模块打包

从仓库根目录执行。只打包已经审阅的设备适配，命令不会连接设备。

```sh
python -B -m manager.build_ksu_module --device xiaomi/dada
```

生成 `out/ksu/xiaomi/dada/switch.zip` 和同目录的 `package.json`。若重复运行，会替换这个输出目录中的同名生成文件。请保留 LF 换行。

打包器只选择明确列出的文件。公共脚本、页面资源、KernelSU SDK 和 AIDL 来自 [ksu](ksu)，小米专用的安装检查、控制器、模块信息和前端逻辑来自 [dada/ksu](../devices/xiaomi/dada/ksu)。这四个文件必须按目标机型独立评估。清单提案不会自动取得打包能力。

模块适用于原工程已配对的双系统实验环境。它不会创建第二个系统或修正未适配的固件。
