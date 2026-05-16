@echo off
chcp 65001 >nul
title 智学化学 - Windows 一键打包工具
cls

echo ============================================================
echo    智学化学 - AI 化学智能辅导系统
echo    Windows 一键打包工具
echo ============================================================
echo.
echo 本工具将自动安装依赖并打包为 exe 可执行文件。
echo.

:: 获取脚本所在目录（项目根目录）
set "PROJECT_DIR=%~dp0"
cd /d "%PROJECT_DIR%"

echo [信息] 项目目录: %PROJECT_DIR%
echo.

:: ========================================
:: 步骤1：检查 Python
:: ========================================
echo [1/6] 检查 Python 安装...
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo ❌ 错误：未检测到 Python！
    echo.
    echo 请按以下步骤安装 Python：
    echo   1. 访问 https://www.python.org/downloads/
    echo   2. 下载 Python 3.10 或更高版本（推荐 3.12）
    echo   3. ⚠️ 安装时务必勾选 "Add Python to PATH"
    echo      （在第一个安装界面底部，勾选 "Add Python.exe to PATH"）
    echo   4. 安装完成后，关闭此窗口重新运行本脚本
    echo.
    pause
    exit /b 1
)
python --version
echo    ✅ Python 已安装
echo.

:: ========================================
:: 步骤2：检查 pip
:: ========================================
echo [2/6] 检查 pip...
python -m pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip 未安装！
    pause
    exit /b 1
)
echo    ✅ pip 已就绪
echo.

:: ========================================
:: 步骤3：安装依赖
:: ========================================
echo [3/6] 安装必要依赖...
echo    正在安装 PyInstaller、Pillow、requests...
echo    （如果已安装会自动跳过，请耐心等待...）
python -m pip install pyinstaller pillow requests -q
echo    ✅ 依赖安装完成
echo.

:: ========================================
:: 步骤4：验证项目结构
:: ========================================
echo [4/6] 验证项目结构...
if not exist "run.py" (
    echo ❌ 错误：找不到入口文件 run.py
    echo    请确保本脚本在项目的根目录中
    echo    （与 run.py 在同一文件夹）
    pause
    exit /b 1
)
if not exist "src\app.py" (
    echo ❌ 错误：找不到 src\app.py
    echo    请确认项目结构完整
    pause
    exit /b 1
)
if not exist "src\data\elements.json" (
    echo ⚠️ 警告：找不到数据文件
    echo    正在检查...
)
echo    ✅ 项目结构验证通过
echo.

:: ========================================
:: 步骤5：执行打包（先生成调试版）
:: ========================================
echo [5/6] 开始打包...
echo.
echo --------------------------------------------------------
echo  第一步：生成【调试版】exe（带控制台窗口）
echo  调试版可以看到错误信息，帮助排查问题
echo --------------------------------------------------------
echo.

python build.py --debug

if not exist "dist\ChemistryAI_Tutor_Debug.exe" (
    echo.
    echo ❌ 调试版打包失败！
    echo    请查看上方错误信息
    pause
    exit /b 1
)

echo.
echo ✅ 调试版已生成：dist\ChemistryAI_Tutor_Debug.exe
echo.

:: 提示用户测试调试版
echo --------------------------------------------------------
echo  💡 重要提示：
echo  调试版 exe 带有控制台窗口，如果程序有错误会显示出来。
echo  
echo  请先测试调试版：
echo    双击运行 dist\ChemistryAI_Tutor_Debug.exe
echo  
echo  1. 如果能正常运行 → 按任意键继续生成正式版
echo  2. 如果看到错误信息 → 请截图保存，方便排查
echo --------------------------------------------------------
echo.
pause

:: ========================================
:: 步骤6：生成正式版
:: ========================================
echo.
echo --------------------------------------------------------
echo  第二步：生成【正式版】exe（无控制台窗口）
echo --------------------------------------------------------
echo.

python build.py

if not exist "dist\ChemistryAI_Tutor.exe" (
    echo.
    echo ❌ 正式版打包失败！
    echo    调试版已可用：dist\ChemistryAI_Tutor_Debug.exe
echo.
    pause
    exit /b 1
)

:: ========================================
:: 完成
:: ========================================
echo.
echo ============================================================
echo    ✅✅✅ 打包全部完成！
echo ============================================================
echo.
echo 生成的文件：
echo    📁 dist\ChemistryAI_Tutor.exe         （正式版 - 无窗口）
echo    📁 dist\ChemistryAI_Tutor_Debug.exe   （调试版 - 有窗口）
echo.
echo 使用方法：
echo    1. 推荐使用【正式版】：双击 ChemistryAI_Tutor.exe
echo    2. 如果遇到问题，运行【调试版】查看错误信息
echo.
echo 常见问题：
echo    • 双击没反应 → 运行调试版看错误信息
echo    • 报毒 → 添加到杀毒软件白名单（误报）
echo    • 文件太大 → 正常现象（包含Python运行时，约30-50MB）
echo.
echo    按任意键打开 dist 文件夹...
echo ============================================================
pause >nul
start "" "dist"
