@echo off
rem Genera los archivos para abrir el port en un IDE:
rem   out\compile_commands.json  -> VS Code (clangd / C++), CLion, etc.
rem   vs\rr3_pc.sln              -> Visual Studio (C++)
rem Rutas relativas a este script (ver build.cmd). Variable opcional: RR3_REPO.
setlocal
if not defined RR3_REPO for %%I in ("%~dp0..\..") do set "RR3_REPO=%%~fI"
set "BT=C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools"
set "SRC=%RR3_REPO%\reference\repos\Real-Racing-3-PC-Port\port"
set "ROOT=%RR3_REPO%\build\port-build"
call "%BT%\VC\Auxiliary\Build\vcvars64.bat" >nul
set "CMAKE=%BT%\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe"
set "NINJA=%BT%\Common7\IDE\CommonExtensions\Microsoft\CMake\Ninja\ninja.exe"

echo == compile_commands.json
"%CMAKE%" -S "%SRC%" -B "%ROOT%\out" -G Ninja -DCMAKE_MAKE_PROGRAM="%NINJA%" -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
if errorlevel 1 exit /b 1

echo == solucion de Visual Studio
"%CMAKE%" -S "%SRC%" -B "%ROOT%\vs" -G "Visual Studio 17 2022" -A x64 -DCMAKE_GENERATOR_INSTANCE="%BT%"
exit /b %errorlevel%
