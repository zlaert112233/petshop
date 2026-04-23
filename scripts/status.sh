#!/bin/bash
# ============================================================
# 部署状态查看器
# 用法: ./scripts/status.sh
# ============================================================

PROJECT_DIR="/opt/module/codes/agentdata"
LOG_FILE="/opt/module/logs/cicd.log"

echo "========================================"
echo "  📊 Pet E-commerce Agent 部署状态"
echo "========================================"
echo ""

# 1. 服务状态
echo "🖥️  服务状态"
echo "-------------"
if docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" 2>/dev/null | grep -q "pet"; then
    echo "✅ Docker 容器运行中"
    docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | grep "pet\|nginx"
else
    echo "⚠️  未检测到运行中的容器"
fi
echo ""

# 2. 最近的部署记录
echo "📋 最近部署记录"
echo "---------------"
if [ -f "$LOG_FILE" ]; then
    echo "最后 5 条部署日志:"
    grep -E "(阶段|SUCCESS|ERROR|部署完成)" "$LOG_FILE" | tail -5
else
    echo "暂无部署记录"
fi
echo ""

# 3. Git 状态
echo "📦 Git 状态"
echo "-----------"
cd "$PROJECT_DIR"
echo "分支: $(git branch --show-current)"
echo "最近提交: $(git log -1 --pretty=%h\ %s)"
echo "提交时间: $(git log -1 --pretty=%cd --date=format:'%Y-%m-%d %H:%M:%S')"

# 检查是否有未推送的提交
LOCAL=$(git rev-parse HEAD)
REMOTE=$(git rev-parse origin/main 2>/dev/null || echo "未设置")
if [ "$LOCAL" != "$REMOTE" ] && [ "$REMOTE" != "未设置" ]; then
    echo "⚠️  有未推送的提交"
fi
echo ""

# 4. 系统资源
echo "💾 系统资源"
echo "-----------"
echo "CPU 负载: $(uptime | awk -F'load average:' '{print $2}')"
echo "内存使用: $(free -h | awk '/^Mem:/ {print $3 "/" $2}')"
echo "磁盘使用: $(df -h / | awk 'NR==2 {print $3 "/" $2 " (" $5 ")"}')"
echo ""

# 5. 快捷操作
echo "🔧 快捷操作"
echo "-----------"
echo "手动部署:  ./scripts/cicd.sh"
echo "查看日志:  tail -f /opt/module/logs/cicd.log"
echo "强制部署:  ./scripts/cicd.sh --skip-test"
echo "仅构建:    ./scripts/cicd.sh --build-only"
echo ""
