@echo off
setlocal
chcp 936 >nul
title 重启 Gadget 中继 (USB relay)
set "PWS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
set "STOPPS=%~dp0tools\relay_stop.ps1"
set "STARTPS=%~dp0tools\relay_start.ps1"

if not exist "%PWS%" (
  echo 找不到 powershell.exe: %PWS%
  pause
  goto END
)

echo ==========================================================
echo   重启 Gadget USB 中继 (先停后起)
echo   用途: 设备掉线 / 拔插线缆 / 中继异常后重新拉起
echo   影响: 设备会瞬断数秒
echo   日志: tools\relay.log
echo ==========================================================
echo.
echo [1/2] 停止中继...
"%PWS%" -NoProfile -ExecutionPolicy Bypass -File "%STOPPS%"
echo.
echo [2/2] 启动中继...
"%PWS%" -NoProfile -ExecutionPolicy Bypass -File "%STARTPS%"
if errorlevel 1 (
  echo.
  echo [失败] 启动未成功, 请看 tools\relay.log 末尾几行。
) else (
  echo.
  echo [完成] 中继已重启。
)
echo.
pause
:END
endlocal
