#!/bin/bash

echo "🚀 启动 MiniMax Tools..."

# 创建必要的目录
mkdir -p tmp data

# 构建并启动服务
sudo docker compose up -d --build

echo "✅ 服务已启动！"
echo "📱 访问地址: http://localhost:5213"
echo ""
echo "📋 查看日志: sudo docker compose logs -f"
echo "🛑 停止服务: sudo docker compose down"