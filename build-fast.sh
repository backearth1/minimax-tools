#!/bin/bash

echo "🚀 开始快速构建 MiniMax Tools..."

# 设置构建参数，使用多线程和缓存
export DOCKER_BUILDKIT=1
export COMPOSE_DOCKER_CLI_BUILD=1

# 使用国内镜像源构建
echo "📦 使用 BuildKit 和缓存进行快速构建..."

# 构建镜像
docker-compose build --build-arg BUILDKIT_INLINE_CACHE=1 --parallel

if [ $? -eq 0 ]; then
    echo "✅ 构建成功！"
    echo "🚀 启动服务..."
    docker-compose up -d
    
    echo "🔍 检查服务状态..."
    docker-compose ps
    
    echo "📋 服务已启动，访问地址："
    echo "   - 主服务: http://localhost:5213"
    echo "   - 查看日志: docker-compose logs -f"
else
    echo "❌ 构建失败，请检查错误信息"
    exit 1
fi