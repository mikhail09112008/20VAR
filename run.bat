@echo off
pushd "%~dp0"
py -m src.main %*
set "rc=%errorlevel%"
popd
exit /b %rc%
