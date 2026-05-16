@echo off
chcp 65001 >nul
title 智学化学 - 演示视频生成工具
echo ============================================================
echo    智学化学 - AI化学智能辅导系统
echo    演示视频自动生成工具
echo ============================================================
echo.
echo 本工具将自动合成符合比赛要求的演示视频。
echo.

:: 检查ffmpeg
where ffmpeg >nul 2>&1
if errorlevel 1 (
    echo [1/4] 正在下载ffmpeg...
    echo.
    :: 创建临时目录
    if not exist "%TEMP%\ffmpeg_dl" mkdir "%TEMP%\ffmpeg_dl"
    
    :: 使用PowerShell下载ffmpeg
    powershell -Command "Invoke-WebRequest -Uri 'https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip' -OutFile '%TEMP%\ffmpeg_dl\ffmpeg.zip'" 2>nul
    
    if exist "%TEMP%\ffmpeg_dl\ffmpeg.zip" (
        echo     下载完成，正在解压...
        powershell -Command "Expand-Archive -Path '%TEMP%\ffmpeg_dl\ffmpeg.zip' -DestinationPath '%TEMP%\ffmpeg_dl' -Force"
        
        :: 查找ffmpeg.exe并添加到PATH
        for /d %%D in ("%TEMP%\ffmpeg_dl\ffmpeg-*") do (
            set "FFMPEG_DIR=%%D\bin"
        )
        set "PATH=%FFMPEG_DIR%;%PATH%"
        echo     ffmpeg已准备就绪
    ) else (
        echo [错误] 自动下载失败，请手动安装ffmpeg：
        echo     1. 访问 https://www.gyan.dev/ffmpeg/builds/
        echo     2. 下载 ffmpeg-release-essentials.zip
        echo     3. 解压并将bin目录添加到PATH
        echo.
        pause
        exit /b 1
    )
) else (
    echo [1/4] ffmpeg已安装 ✅
)
echo.

:: 设置路径
set "SCRIPT_DIR=%~dp0"
set "VIDEO_DIR=%SCRIPT_DIR%..\视频素材"
set "OUTPUT=%SCRIPT_DIR%..\演示视频.mp4"

echo [2/4] 检查视频素材...
if not exist "%VIDEO_DIR%\PPT截图" (
    echo [错误] 未找到PPT截图素材文件夹！
    echo     期望路径: %VIDEO_DIR%\PPT截图
    pause
    exit /b 1
)
if not exist "%VIDEO_DIR%\界面截图" (
    echo [错误] 未找到界面截图素材文件夹！
    echo     期望路径: %VIDEO_DIR%\界面截图
    pause
    exit /b 1
)
if not exist "%VIDEO_DIR%\解说音频" (
    echo [警告] 未找到解说音频，将生成无声视频
)
echo     素材检查通过 ✅
echo.

echo [3/4] 生成视频片段...
echo     正在将PPT截图转换为视频片段...
echo.

:: 创建临时目录
if not exist "%TEMP%\chem_video" mkdir "%TEMP%\chem_video"

:: 生成案例概述部分（60秒 = 2页PPT各30秒）
ffmpeg -y -loop 1 -i "%VIDEO_DIR%\PPT截图\slide_01.png" -vf "scale=1920:1080,format=yuv420p,zoompan=z='min(zoom+0.001,1.1)':d=750:s=1920x1080:fps=25" -c:v libx264 -t 30 -pix_fmt yuv420p -preset fast "%TEMP%\chem_video\part1a.mp4" 2>nul
ffmpeg -y -loop 1 -i "%VIDEO_DIR%\PPT截图\slide_02.png" -vf "scale=1920:1080,format=yuv420p,zoompan=z='min(zoom+0.001,1.1)':d=750:s=1920x1080:fps=25" -c:v libx264 -t 30 -pix_fmt yuv420p -preset fast "%TEMP%\chem_video\part1b.mp4" 2>nul

echo     正在将界面截图转换为视频片段...
:: 实现功能部分（90秒 = 6个界面各15秒）
set /a idx=1
for %%I in ("%VIDEO_DIR%\界面截图\*.png") do (
    ffmpeg -y -loop 1 -i "%%I" -vf "scale=1920:1080,format=yuv420p,zoompan=z='min(zoom+0.002,1.15)':d=375:s=1920x1080:fps=25" -c:v libx264 -t 15 -pix_fmt yuv420p -preset fast "%TEMP%\chem_video\ui_!idx!.mp4" 2>nul
    set /a idx+=1
)

echo     正在生成应用情况部分...
:: 应用情况部分（30秒 = 1页PPT 30秒）
ffmpeg -y -loop 1 -i "%VIDEO_DIR%\PPT截图\slide_07.png" -vf "scale=1920:1080,format=yuv420p,zoompan=z='min(zoom+0.001,1.1)':d=750:s=1920x1080:fps=25" -c:v libx264 -t 30 -pix_fmt yuv420p -preset fast "%TEMP%\chem_video\part3a.mp4" 2>nul

echo.
echo [4/4] 合并所有片段...
echo.

:: 创建concat列表
echo ffconcat version 1.0 > "%TEMP%\chem_video\concat.txt"
for %%I in ("%TEMP%\chem_video\part*.mp4") do (
    echo file '%%I' >> "%TEMP%\chem_video\concat.txt"
)
for %%I in ("%TEMP%\chem_video\ui_*.mp4") do (
    echo file '%%I' >> "%TEMP%\chem_video\concat.txt"
)

:: 合并视频片段（无声）
ffmpeg -y -f concat -safe 0 -i "%TEMP%\chem_video\concat.txt" -c copy "%TEMP%\chem_video\video_merged.mp4" 2>nul

:: 添加音频（如果有）并编码为最终视频
if exist "%VIDEO_DIR%\解说音频\combined.mp3" (
    ffmpeg -y -i "%TEMP%\chem_video\video_merged.mp4" -i "%VIDEO_DIR%\解说音频\combined.mp3" -c:v libx264 -b:v 8M -minrate 8M -maxrate 8M -bufsize 16M -preset fast -c:a aac -b:a 128k -ar 44100 -shortest -movflags +faststart "%OUTPUT%" 2>nul
) else (
    ffmpeg -y -i "%TEMP%\chem_video\video_merged.mp4" -f lavfi -i anullsrc=r=44100:cl=mono -c:v libx264 -b:v 8M -minrate 8M -maxrate 8M -bufsize 16M -preset fast -c:a aac -b:a 128k -shortest -t 180 -movflags +faststart "%OUTPUT%" 2>nul
)

:: 检查结果
if exist "%OUTPUT%" (
    echo ============================================================
    echo    ✅ 演示视频生成成功！
    echo ============================================================
    echo    输出文件: %OUTPUT%
    for %%I in ("%OUTPUT%") do (
        echo    文件大小: %%~zI 字节
    )
    echo.
    echo    技术参数：
    echo    - 分辨率: 1920x1080
    echo    - 帧率: 25fps
    echo    - 视频码率: 8Mbps (CBR)
    echo    - 音频码率: 128kbps AAC
    echo    - 时长: 约3分钟
    echo.
    echo    您可以使用FFmpeg验证码率：
    echo    ffmpeg -i 演示视频.mp4
    echo.
    pause
) else (
    echo ❌ 视频生成失败，请检查上方错误信息
    pause
)

:: 清理临时文件
rmdir /s /q "%TEMP%\chem_video" 2>nul
