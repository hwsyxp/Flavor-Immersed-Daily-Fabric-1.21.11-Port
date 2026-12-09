# 烟火凡人心烹饪模块 · Fabric 1.21.11 移植

原作者 HaoZ_DAHA，原作 Flavor Immersed Daily，MIT。此仓库发布第三方移植的烹饪模块。源码和素材取自同一固定提交，保留作者署名和许可证。[作者源码](https://github.com/HaoZDAHA/Flavor-Immersed-Daily/tree/026678b4a2ef8bcc7b1a25e2cdf92fc6bc412a18)

## 安装与范围

目标为 Minecraft 1.21.11、Fabric Loader 0.20.1、Fabric API、Java 21。实验 JAR 使用独立 ID `fid_cooking_port`，与同名空间的完整原作及 fidworkblock 互斥。包含烹饪配方类型、419 个食材及基础物品、9 种东篱联动厨具、烘干机、摆盘和相应菜单。可单独测试，也可与东篱南山居的目标移植同用。请先在单独的测试实例验收。

## 核验范围

从发行 JAR 在隔离注册表中读取 170 份原作配方，并逐份核对东篱南山居的 108 份联动配方（95 份厨具、13 份工作台无序合成）。逐份比较原料匹配、产物与数量、配方网络往返。10 种设备的库存均通过保存和再载入。实验未启动游戏或服务器。作物生长、完整获取链、原作全部特殊物品、调味效果、完整摆盘与手部动画、多人交互等仍待后续移植或实机验收。

## 从源码构建

解压本仓库全部文件，保留目录结构。在 Windows 准备 Python 3.11+、JDK 21 和 curl，在仓库根目录执行下列命令。首次构建从依赖锁中的公开来源下载并核对 SHA-256。已缓存所需依赖时可加 `--offline`。

```powershell
python -X utf8 ".\构建Fabric版.py" --jdk "C:\工具\jdk-21"
```

构建工具从《Fabric移植源码.zip》提取 48 份 Java 源码及目标资源，编译后重映射到 Fabric 运行命名，再逐字节校验输出。`SHA256SUMS` 列出公开文件校验值。
