"""
智学化学 - AI化学智能辅导系统
打包入口文件（项目根目录）

这个文件是PyInstaller打包的入口点。
它确保src包能被正确导入，并且数据文件路径在打包后也能正常工作。
"""
import sys
import os

# ============================================
# 关键：确保 src 包在 Python 导入路径中
# ============================================

# 获取本文件所在目录（项目根目录）
if getattr(sys, 'frozen', False):
    # PyInstaller 打包后的运行环境
    # sys.executable 指向 exe 文件路径
    PROJECT_ROOT = os.path.dirname(sys.executable)
else:
    # 直接运行 Python 源码
    PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# 将项目根目录添加到 Python 路径的最前面
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# 将 src 目录也添加到路径（PyInstaller 需要）
SRC_DIR = os.path.join(PROJECT_ROOT, 'src')
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

# ============================================
# 导入并启动应用
# ============================================
import tkinter as tk

# 从 src.app 导入（现在路径已正确设置）
try:
    from app import ChemistryAITutorApp
except ImportError:
    # 如果上面的导入失败，尝试另一种方式
    from src.app import ChemistryAITutorApp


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

    # 启动应用
    app = ChemistryAITutorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
