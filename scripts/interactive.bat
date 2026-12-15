@echo off
pushd "%~dp0.."
call run.bat --vfs scripts --script examples\config.txt
popd
