@echo off
chcp 65001 >nul
set "SRC=%~dp0"
set "DST=%USERPROFILE%\.gemini\config\plugins\hakimi-meme"
echo Installing hakimi-meme plugin to %DST% ...
if not exist "%DST%" mkdir "%DST%"
robocopy "%SRC%." "%DST%" /E /XD data /XF install.bat >nul
echo Done! Please enable hakimi-meme in Antigravity Customizations.
pause
