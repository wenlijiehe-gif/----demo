#!/bin/bash

echo "🚀 智能发票/文档归档助手 - 一键安装和启动"
echo

echo "📦 正在安装Python依赖..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ 依赖安装失败"
    exit 1
fi

echo "✅ 依赖安装完成"
echo

echo "🔧 正在检查配置..."
python test_components.py
echo

echo "🎯 正在启动应用..."
python run.py