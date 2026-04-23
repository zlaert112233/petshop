#!/bin/bash

# 财务数据分析 Agent - Docker 部署脚本
# 适用于没有 Docker Compose 的环境

echo "🐳 财务数据分析 Agent Docker 部署脚本"
echo "=================================="

# 检查 Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker 未安装，请先安装 Docker"
    exit 1
fi

echo "✅ Docker 版本: $(docker --version)"

# 构建镜像
echo ""
echo "🔨 构建 Docker 镜像..."
docker build -t financial-agent .

# 检查构建结果
if [ $? -ne 0 ]; then
    echo "❌ 镜像构建失败"
    exit 1
fi

echo "✅ 镜像构建成功"

# 运行容器
echo ""
echo "🚀 启动容器..."
docker run -d \
    --name financial-agent \
    -p 8000:8000 \
    -v $(pwd)/data:/app/data \
    -v $(pwd)/.env:/app/.env \
    --restart unless-stopped \
    financial-agent

# 检查运行状态
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ 部署成功！"
    echo ""
    echo "📱 访问地址:"
    echo "   - 前端界面: http://localhost:8000"
    echo "   - API 文档: http://localhost:8000/docs"
    echo ""
    echo "📊 容器状态:"
    docker ps | grep financial-agent
    echo ""
    echo "📝 查看日志:"
    echo "   docker logs -f financial-agent"
    echo ""
    echo "🛑 停止服务:"
    echo "   docker stop financial-agent"
    echo "   docker rm financial-agent"
else
    echo "❌ 容器启动失败"
    exit 1
fi
