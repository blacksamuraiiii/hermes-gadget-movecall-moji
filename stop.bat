@echo off
setlocal
chcp 936 >nul
title 停止 Gadget 中继 (USB relay)
set "PWS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
set "PS1=%~dp0tools\relay_stop.ps1"

if not exist "%PWS%" (
  echo 找不到 powershell.exe: %PWS%
  pause
  goto END
)

echo ==========================================================
echo   停止 Gadget USB 中继
echo   影响: 中继结束后设备随即掉线, 直到再次执行 start.bat
echo   做法: 结束占用 COM5 的 usb_relay 进程 (未运行时不做改动)
echo ==========================================================
echo.
"%PWS%" -NoProfile -ExecutionPolicy Bypass -File "%PS1%"
if errorlevel 1 (
  echo.
  echo [失败] 停止未成功, 请看上面一行的提示。
) else (
  echo.
  echo [完成]
)
echo.
pause
:END
endlocal
