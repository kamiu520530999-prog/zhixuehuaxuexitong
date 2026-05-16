"""
智学化学 - PyInstaller 打包脚本
生成单文件 exe 可执行程序

使用方法:
    python build.py              # 生成正式版（无控制台窗口）
    python build.py --debug      # 生成调试版（有控制台窗口，可看到错误信息）
"""
import os
import sys
import subprocess
import platform


def get_project_root():
    """获取项目根目录"""
    return os.path.dirname(os.path.abspath(__file__))


def build(debug=False):
    """
    执行 PyInstaller 打包
    
    参数:
        debug: True=生成调试版(有控制台窗口，可查看错误信息)
               False=生成正式版(无控制台窗口)
    """
    project_root = get_project_root()
    src_dir = os.path.join(project_root, "src")
    data_dir = os.path.join(src_dir, "data")
    assets_dir = os.path.join(project_root, "assets")
    
    # 判断操作系统（决定路径分隔符）
    is_windows = platform.system() == "Windows"
    path_sep = ";" if is_windows else ":"
    
    # 确定打包模式
    if debug:
        console_mode = "--console"      # 调试版：有控制台窗口
        output_name = "ChemistryAI_Tutor_Debug"
        print("=" * 60)
        print("  智学化学 - PyInstaller 打包 [调试版]")
        print("  （带控制台窗口，可查看错误信息）")
        print("=" * 60)
    else:
        console_mode = "--windowed"     # 正式版：无控制台窗口
        output_name = "ChemistryAI_Tutor"
        print("=" * 60)
        print("  智学化学 - PyInstaller 打包 [正式版]")
        print("=" * 60)
    
    # 入口文件（项目根目录的 run.py）
    entry_script = os.path.join(project_root, "run.py")
    
    if not os.path.exists(entry_script):
        print(f"\n❌ 错误：找不到入口文件 {entry_script}")
        print("   请确保 run.py 在项目根目录中")
        sys.exit(1)
    
    # ============================================
    # 构建 PyInstaller 命令
    # ============================================
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",                    # 单文件模式
        console_mode,                   # 窗口/控制台模式
        f"--name={output_name}",        # 输出文件名
        f"--paths={src_dir}",           # 关键：添加 src 到 Python 路径
        "--clean",                      # 清理临时文件
        "--noconfirm",                  # 不确认覆盖
    ]
    
    # 数据文件（关键：打包后代码通过 sys._MEIPASS 访问）
    if os.path.isdir(data_dir):
        cmd.append(f"--add-data={data_dir}{path_sep}data")
    
    # 图标文件
    icon_path = os.path.join(assets_dir, "icon.ico")
    if os.path.exists(icon_path):
        cmd.append(f"--icon={icon_path}")
    
    # tkinter 隐藏导入（关键：确保 tkinter 被完整打包）
    hidden_imports = [
        "tkinter",
        "tkinter.ttk",
        "tkinter.messagebox",
        "tkinter.filedialog",
        "PIL",
        "PIL.Image",
        "PIL.ImageTk",
        "requests",
        "urllib.request",
        "urllib.error",
        "json",
        "random",
        "threading",
        "datetime",
        "collections",
    ]
    for imp in hidden_imports:
        cmd.append(f"--hidden-import={imp}")
    
    # 入口脚本
    cmd.append(entry_script)
    
    # 打印打包命令
    print(f"\n项目目录: {project_root}")
    print(f"入口文件: {entry_script}")
    print(f"数据目录: {data_dir}")
    print(f"操作系统: {platform.system()}")
    print(f"路径分隔: '{path_sep}'")
    print("\n打包命令:")
    print(" ".join(cmd))
    print("-" * 60)
    
    # ============================================
    # 执行打包
    # ============================================
    result = subprocess.run(cmd, cwd=project_root)
    
    # ============================================
    # 检查结果
    # ============================================
    dist_path = os.path.join(project_root, "dist", f"{output_name}.exe")
    
    if result.returncode == 0 and os.path.exists(dist_path):
        file_size = os.path.getsize(dist_path) / 1024 / 1024
        print("\n" + "=" * 60)
        print(f"  ✅ 打包成功！")
        print("=" * 60)
        print(f"  输出文件: {dist_path}")
        print(f"  文件大小: {file_size:.1f} MB")
        print(f"\n  使用方法:")
        print(f"  直接双击运行: dist\\{output_name}.exe")
        
        if debug:
            print(f"\n  💡 调试版会显示控制台窗口")
            print(f"     如果程序有错误，会在控制台中显示")
            print(f"     确认无误后，运行 'python build.py' 生成正式版")
        else:
            print(f"\n  💡 如果双击没反应，说明程序崩溃了")
            print(f"     请运行 'python build.py --debug' 生成调试版")
            print(f"     调试版会显示错误信息，帮助排查问题")
        
        print("=" * 60)
        return True
    else:
        print("\n" + "=" * 60)
        print("  ❌ 打包失败！")
        print("=" * 60)
        print("\n常见解决方法:")
        print("1. 确保已安装 PyInstaller: pip install pyinstaller")
        print("2. 确保已安装 Pillow: pip install pillow")
        print("3. 检查上方错误信息")
        print("4. 尝试运行 'python build.py --debug' 查看详细错误")
        print("=" * 60)
        return False


if __name__ == "__main__":
    debug_mode = "--debug" in sys.argv
    success = build(debug=debug_mode)
    sys.exit(0 if success else 1)
