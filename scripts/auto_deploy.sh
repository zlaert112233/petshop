#!/bin/bash
# ============================================================
# 自动监控部署脚本
# 功能: 定时检查远程仓库更新，自动拉取并部署
# 用法: 添加到 crontab 定时执行
# ============================================================

PROJECT_DIR="/opt/module/codes/agentdata"
CICD_SCRIPT="${PROJECT_DIR}/scripts/cicd.sh"
LOCK_FILE="/tmp/auto_deploy.lock"
LOG_FILE="/opt/module/logs/auto_deploy.log"

# 创建日志目录
mkdir -p /opt/module/logs

# 防止重复运行
if [ -f "$LOCK_FILE" ]; then
    PID=$(cat "$LOCK_FILE")
    if ps -p "$PID" > /dev/null 2>&1; then
        echo "[$(date)] 另一个部署进程正在运行 (PID: $PID)，跳过" >> "$LOG_FILE"
        exit 0
    fi
fi

echo $$ > "$LOCK_FILE"

# 清理锁文件（退出时）
trap 'rm -f "$LOCK_FILE"' EXIT

cd "$PROJECT_DIR"

# 获取当前分支
CURRENT_BRANCH=$(git rev-parse --abbrev-ref HEAD)

# 获取远程最新提交
git fetch origin "$CURRENT_BRANCH" 2>/dev/null

# 比较本地和远程
LOCAL=$(git rev-parse HEAD)
REMOTE=$(git rev-parse origin/$CURRENT_BRANCH 2>/dev/null || echo "$LOCAL")

if [ "$LOCAL" != "$REMOTE" ]; then
    echo "[$(date)] 🔔 检测到远程更新，开始自动部署..." >> "$LOG_FILE"
    echo "  本地: ${LOCAL:0:7} -> 远程: ${REMOTE:0:7}" >> "$LOG_FILE"
    
    # 拉取最新代码
    if git pull origin "$CURRENT_BRANCH" >> "$LOG_FILE" 2>&1; then
        echo "  ✅ 代码拉取成功" >> "$LOG_FILE"
        
        # 运行 CI/CD
        "$CICD_SCRIPT" --skip-push >> "$LOG_FILE" 2>&1
        
        echo "[$(date)] 🎉 自动部署完成" >> "$LOG_FILE"
    else
        echo "[$(date)] ❌ 代码拉取失败" >> "$LOG_FILE"
    fi
else
    echo "[$(date)] ✅ 已是最新版本，无需部署" >> "$LOG_FILE"
fi

echo "---" >> "$LOG_FILE"
