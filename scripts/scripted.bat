@echo off
pushd "%~dp0.."
call run.bat --vfs examples --script examples\config.txt
popd
