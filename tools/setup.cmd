@echo off
rem Installs what one needs to work on Sym and Vima on Windows. What is here already is left alone.
rem
rem     tools\setup.cmd          everything: Godot, and Blender and Python for models, pictures and music
rem     tools\setup.cmd godot    only what is needed to play, and to change the story or the code
setlocal
cd /d "%~dp0.."
where winget >nul 2>nul
if errorlevel 1 (
    echo This needs winget. It comes with Windows 10 and 11 as "App Installer" in the Microsoft Store.
    exit /b 1
)
call :get GodotEngine.GodotEngine 4.8 || exit /b 1
if /i "%~1"=="godot" goto :done
call :get BlenderFoundation.Blender 5.3.1 || exit /b 1
where py >nul 2>nul || call :get Python.Python.3.14 || exit /b 1
set "PY=py"
where py >nul 2>nul || set "PY=%LOCALAPPDATA%\Programs\Python\Python314\python.exe"
"%PY%" -c "import numpy, PIL" >nul 2>nul || "%PY%" -m pip install numpy Pillow || exit /b 1
echo.
echo Reading all the pictures, models and music. That takes a few minutes, once.
"%PY%" tools\dev.py import || exit /b 1
:done
echo.
echo Ready. Open project.godot in Godot and press F5 to play.
exit /b 0

rem :get package version   installs that version, or the newest one if there is no such version any more
:get
winget list --id %1 -e >nul 2>nul && (
    echo %1 is here already.
    exit /b 0
)
if not "%2"=="" winget install --id %1 -e --version %2 && exit /b 0
winget install --id %1 -e
exit /b %errorlevel%
