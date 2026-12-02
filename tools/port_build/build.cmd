@echo off
rem Compila el port RR3 con VS 2022 Build Tools. Uso: build.cmd [objetivo ...]   (por defecto rr3_pc)
rem Rutas relativas a este script: <repo>\tools\port_build\build.cmd
rem   fuente: <repo>\reference\repos\Real-Racing-3-PC-Port\port
rem   salida: <repo>\build\port-build\out
rem Se puede forzar otra raiz con la variable de entorno RR3_REPO.
setlocal
if not defined RR3_REPO for %%I in ("%~dp0..\..") do set "RR3_REPO=%%~fI"
set "BT=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools"
set "SRC=%RR3_REPO%\reference\repos\Real-Racing-3-PC-Port\port"
set "BLD=%RR3_REPO%\build\port-build\out"
set "PATH=%PATH%;C:\Program Files (x86)\Microsoft Visual Studio\Installer"
call "%BT%\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 exit /b 1
set "CMAKE=%BT%\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe"
set "NINJA=%BT%\Common7\IDE\CommonExtensions\Microsoft\CMake\Ninja\ninja.exe"
if not exist "%BLD%\build.ninja" (
    "%CMAKE%" -S "%SRC%" -B "%BLD%" -G Ninja -DCMAKE_MAKE_PROGRAM="%NINJA%" -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
    if errorlevel 1 exit /b 1
)
if "%~1"=="" (
    "%CMAKE%" --build "%BLD%" --target rr3_pc
) else (
    "%CMAKE%" --build "%BLD%" --target %*
)
exit /b %errorlevel%
