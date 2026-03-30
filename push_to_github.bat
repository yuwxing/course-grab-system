@echo off
cd /d "%~dp0"

echo 初始化 Git 仓库...
git init

echo 添加远程仓库...
git remote add origin https://github.com/yuwxing/radio-ai.git

echo 添加文件...
git add .

echo 提交更改...
git commit -m "Radio.AI with voice generation features"

echo 推送到 GitHub...
git push -u origin master

echo 完成！
pause
