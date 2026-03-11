#!/bin/bash
# Sitemap Monitor - 快速开始脚本

echo "======================================"
echo "  Sitemap Monitor"
echo "======================================"

# 检查依赖
echo "检查依赖..."
python3 -c "import requests, bs4, flask" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "安装依赖..."
    pip3 install -r requirements.txt
fi

# 运行
echo ""
echo "运行监控..."
python3 main.py "$@"
