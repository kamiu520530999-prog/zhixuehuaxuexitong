"""
智学化学 - AI化学智能辅导系统
直接运行入口（用于开发调试）

使用方法：
    cd chemistry_ai_tutor
    python -m src.main

打包入口请使用项目根目录的 run.py
"""
import sys
import os

# 将项目根目录添加到 Python 路径
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import tkinter as tk

# 导入主应用（使用 src.app 或 app 都兼容）
try:
    from src.app import ChemistryAITutorApp
except ImportError:
    from app import ChemistryAITutorApp


def main():
    """主函数 - 启动应用"""
    root = tk.Tk()

    # 设置DPI感知（Windows高分辨率屏幕）
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

    # 设置应用图标
    try:
        icon_path = os.path.join(PROJECT_ROOT, "assets", "icon.ico")
        if os.path.exists(icon_path):
            root.iconbitmap(icon_path)
    except Exception:
        pass

    app = ChemistryAITutorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
