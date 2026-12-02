@echo off
rem Compila el port RR3 con VS 2022 Build Tools. Uso: build.cmd [objetivo ...]   (por defecto rr3_pc)
rem Rutas relativas a este script: <WS>\RR3-Reconstruction\tools\port_build\build.cmd
rem   fuente: <WS>\reference\repos\Real-Racing-3-PC-Port\port
rem   salida: <WS>\workbench\port-build\out
rem Se puede forzar otro <WS> con la variable de entorno RR3_WS.
setlocal
if not defined RR3_WS for %%I in ("%~dp0..\..\..") do set "RR3_WS=%%~fI"
set "BT=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools"
set "SRC=%RR3_WS%\reference\repos\Real-Racing-3-PC-Port\port"
set "BLD=%RR3_WS%\workbench\port-build\out"
set "PATH=%PATH%;C:\Program Files (x86)\Microsoft Visual Studio\Installer"
call "%BT%\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 exit /b 1
set "CMAKE=%BT%\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe"
set "NINJA=%BT%\Common7\IDE\CommonExtensions\Microsoft\CMake\Ninja\ninja.exe"
if not exist "%BLD%\build.ninja" (
    "%CMAKE%" -S "%SRC%" -B "%BLD%" -G Ninja -DCMAKE_MAKE_PROGRAM="%NINJA%" -DCMAKE_BUILD_TYPE=RelWithDebInfo
    if errorlevel 1 exit /b 1
)
if "%~1"=="" (
    "%CMAKE%" --build "%BLD%" --target rr3_pc
) else (
    "%CMAKE%" --build "%BLD%" --target %*
)
exit /b %errorlevel%
