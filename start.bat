@echo off
setlocal
chcp 936 >nul
title 启动 Gadget 中继 (USB relay)
set "PWS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
set "PS1=%~dp0tools\relay_start.ps1"

if not exist "%PWS%" (
  echo 找不到 powershell.exe: %PWS%
  pause
  goto END
)

echo ==========================================================
echo   启动 Gadget USB 中继 (占用 COM5)
echo   作用: 设备经此中继连到 Hermes 网关 ws://127.0.0.1:8765/gadget
echo   进程无窗口后台运行, 关闭本窗口不影响; 停止请双击 stop.bat
echo   日志: tools\relay.log
echo ==========================================================
echo.
echo [提示] 中继已在运行时本脚本不做改动, 不会重复拉起。
echo.
"%PWS%" -NoProfile -ExecutionPolicy Bypass -File "%PS1%"
if errorlevel 1 (
  echo.
  echo [失败] 启动未成功, 请看 tools\relay.log 末尾几行。
) else (
  echo.
  echo [完成] 中继已运行, 设备链路保持到执行 stop.bat 为止。
)
echo.
pause
:END
endlocal
