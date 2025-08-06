#!/bin/bash

# MiniMax Tools 上传到 GitHub 脚本
# 使用方法：./upload-to-github.sh

echo "📦 准备上传 MiniMax Tools 到 GitHub..."

# 检查是否已经初始化Git
if [ ! -d ".git" ]; then
    echo "🔧 初始化 Git 仓库..."
    git init
    git branch -M main
fi

# 配置 Git 用户信息
echo "⚙️ 配置 Git 用户信息..."
git config user.name "minimax-tools"
git config user.email "minimax-tools@example.com"

# 添加所有文件
echo "📁 添加项目文件..."
git add .

# 提交代码
echo "💾 提交代码..."
git commit -m "初始提交：MiniMax Tools 完整功能版本

主要功能：
- 🎵 音乐生成：支持在线播放和下载
- 🖼️ 图片生成：支持多种宽高比和批量生成  
- 👁️ 图像分析：VLM视觉语言模型分析
- 🔊 语音设计：支持在线试听和Voice ID显示
- 📊 统一监控：实时使用统计和性能指标
- 🔒 数据安全：自动清理和限流保护
- 🐳 Docker部署：一键启动容器化服务

技术栈：
- 后端：FastAPI + Python
- 前端：HTML5 + JavaScript + CSS3
- 部署：Docker + Docker Compose
- API：MiniMax AI平台

特色功能：
✅ 音频/图片在线播放预览
✅ 多种输出格式支持
✅ 智能限流和数据清理
✅ 响应式用户界面
✅ 一键Docker部署"

# 添加远程仓库
echo "🔗 添加远程 GitHub 仓库..."
git remote remove origin 2>/dev/null || true
git remote add origin https://github.com/backearth1/minimax-tools.git

# 推送到GitHub
echo "🚀 推送代码到 GitHub..."
echo ""
echo "⚠️  注意：如果推送失败，请检查："
echo "   1. 网络连接是否正常"
echo "   2. GitHub仓库是否存在"
echo "   3. 是否有推送权限"
echo ""

# 尝试推送
if git push -u origin main; then
    echo ""
    echo "✅ 成功上传到 GitHub!"
    echo "🔗 仓库地址: https://github.com/backearth1/minimax-tools"
    echo ""
    echo "📋 后续步骤："
    echo "   1. 访问 GitHub 仓库查看代码"
    echo "   2. 设置仓库描述和标签"
    echo "   3. 添加 LICENSE 文件（推荐 MIT）"
    echo "   4. 完善 README.md 文档"
else
    echo ""
    echo "❌ 推送失败！"
    echo ""
    echo "🔧 手动上传方法："
    echo "   1. 创建代码包：tar -czf minimax-tools.tar.gz ."
    echo "   2. 访问：https://github.com/backearth1/minimax-tools"
    echo "   3. 点击 'uploading an existing file' 上传代码包"
    echo "   4. 或使用 GitHub Desktop 客户端上传"
fi

echo ""
echo "📊 项目统计："
echo "   - 文件总数：$(find . -type f | wc -l)"
echo "   - 代码行数：$(find . -name "*.py" -o -name "*.html" -o -name "*.js" | xargs wc -l | tail -1 | awk '{print $1}')"
echo "   - 项目大小：$(du -sh . | cut -f1)"
