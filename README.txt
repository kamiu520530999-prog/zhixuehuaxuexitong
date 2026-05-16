===============================================
智学化学 - AI化学智能辅导系统
配套资源包
===============================================

【系统要求】
  • Windows 7 / 8 / 10 / 11
  • Python 3.10 或更高版本（用于打包/运行源码）
  • 2GB 内存
  • 100MB 磁盘空间

【目录结构】
  📁 源代码/          完整 Python 源码
    ├── run.py        ← 打包入口文件（推荐）
    ├── build.py      ← PyInstaller 打包脚本
    ├── Windows一键打包.bat  ← Windows 一键打包工具
    ├── src/          ← 源码目录
    │   ├── main.py   ← 源码直接运行入口
    │   ├── app.py    ← 主应用框架
    │   ├── modules/  ← 五大功能模块
    │   ├── utils/    ← 工具函数
    │   └── data/     ← 数据文件
    └── assets/       ← 图标资源

【快速开始 - 方法一：一键打包exe（推荐）】

  步骤1：安装 Python
    • 访问 https://www.python.org/downloads/
    • 下载 Python 3.10+（64位）
    • ⚠️ 安装时务必勾选 "Add Python to PATH"

  步骤2：双击运行
    源代码/Windows一键打包.bat

  步骤3：等待打包完成
    • 会自动安装 PyInstaller、Pillow 等依赖
    • 会自动生成调试版和正式版两个 exe 文件

  步骤4：运行程序
    • 正式版（无窗口）：dist/ChemistryAI_Tutor.exe
    • 调试版（有窗口）：dist/ChemistryAI_Tutor_Debug.exe

  💡 建议先测试调试版，确认无误后再使用正式版

【快速开始 - 方法二：Python直接运行源码】

  步骤1：安装 Python（同上）

  步骤2：安装依赖
    pip install pillow requests

  步骤3：运行程序
    cd 源代码
    python run.py

    或

    cd 源代码
    python -m src.main

【常见问题】
  Q: 双击exe没反应？
  A: 运行调试版（ChemistryAI_Tutor_Debug.exe），可以看到错误信息

  Q: 报毒怎么办？
  A: 这是 PyInstaller 的已知误报，添加信任即可

  Q: 如何配置AI问答？
  A: 访问 https://platform.deepseek.com/ 获取免费API密钥

===============================================
