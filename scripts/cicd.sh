#!/bin/bash
# ============================================================
# 本地 CI/CD 自动化脚本
# 项目: Pet E-commerce Agent
# 功能: 测试 → 构建 → 部署
# ============================================================

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 配置
PROJECT_NAME="pet-ecommerce-agent"
PROJECT_DIR="/opt/module/codes/agentdata"
DOCKER_IMAGE="pet-ecommerce-agent"
DOCKER_TAG=$(date +%Y%m%d_%H%M%S)
LOG_FILE="/opt/module/logs/cicd.log"

# 创建日志目录
mkdir -p /opt/module/logs

# 日志函数
log() {
    echo -e "${BLUE}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $1" | tee -a "$LOG_FILE"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1" | tee -a "$LOG_FILE"
}

success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1" | tee -a "$LOG_FILE"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1" | tee -a "$LOG_FILE"
}

# ============================================================
# 阶段 1: 代码检查
# ============================================================
stage_check() {
    log "🔍 阶段 1: 代码检查"
    
    cd "$PROJECT_DIR"
    
    # 检查 uv 项目文件
    if [ ! -f "app/pyproject.toml" ] || [ ! -f "app/uv.lock" ]; then
        error "  ❌ app/pyproject.toml 或 app/uv.lock 不存在"
        exit 1
    fi
    success "  ✅ uv 依赖文件存在"

    # 检查 Python 语法
    log "  检查 Python 语法..."
    (cd app && uv run python -m py_compile app/main.py app/graph.py app/tools.py)
    success "  ✅ Python 语法检查通过"
    
    # 检查 Dockerfile 是否存在
    if [ ! -f "Dockerfile" ]; then
        error "  ❌ Dockerfile 不存在"
        exit 1
    fi
    success "  ✅ Dockerfile 存在"
    
    # 检查敏感信息（简单检查）
    log "  检查敏感信息..."
    if grep -r "sk-" app/ --include="*.py" 2>/dev/null | grep -v "example\|test"; then
        warning "  ⚠️  发现可能的 API Key，请确认是否安全"
    else
        success "  ✅ 未发现明显敏感信息"
    fi
}

# ============================================================
# 阶段 2: 运行测试
# ============================================================
stage_test() {
    log "🧪 阶段 2: 运行测试"
    
    cd "$PROJECT_DIR"
    
    # 检查是否有测试文件
    if [ -d "tests" ] && [ "$(ls -A tests/ 2>/dev/null)" ]; then
        log "  发现测试目录，运行测试..."
        
        # 运行测试（pytest 作为 CI 环境依赖提供，不写入运行时依赖）
        if (cd app && uv run --with pytest python -m pytest ../tests -v) 2>&1 | tee -a "$LOG_FILE"; then
            success "  ✅ 测试通过"
        else
            error "  ❌ 测试失败"
            exit 1
        fi
    else
        warning "  ⚠️  未发现测试文件，跳过测试阶段"
        warning "  💡 建议创建 tests/ 目录编写单元测试"
    fi

    if [ -f "front/package.json" ]; then
        log "  运行前端测试与构建..."
        (cd front && npm ci && npm test && npm run build) 2>&1 | tee -a "$LOG_FILE"
        success "  ✅ 前端测试与构建通过"
    else
        warning "  ⚠️  未发现 front/package.json，跳过前端测试"
    fi
}

# ============================================================
# 阶段 3: 构建 Docker 镜像
# ============================================================
stage_build() {
    log "🔨 阶段 3: 构建 Docker 镜像"
    
    cd "$PROJECT_DIR"

    log "  检查 Docker Compose 配置..."
    docker compose config --quiet
    success "  ✅ Docker Compose 配置检查通过"
    
    # 构建镜像
    log "  构建镜像: ${DOCKER_IMAGE}:${DOCKER_TAG}"
    if docker build -t "${DOCKER_IMAGE}:${DOCKER_TAG}" -t "${DOCKER_IMAGE}:latest" . 2>&1 | tee -a "$LOG_FILE"; then
        success "  ✅ Docker 镜像构建成功"
        log "  镜像标签: ${DOCKER_TAG}"
    else
        error "  ❌ Docker 镜像构建失败"
        exit 1
    fi
    
    # 查看镜像大小
    IMAGE_SIZE=$(docker images "${DOCKER_IMAGE}:${DOCKER_TAG}" --format "{{.Size}}")
    log "  镜像大小: ${IMAGE_SIZE}"
}

# ============================================================
# 阶段 4: 部署
# ============================================================
stage_deploy() {
    log "🚀 阶段 4: 部署"
    
    cd "$PROJECT_DIR"
    
    # 停止旧容器
    log "  停止旧容器..."
    docker compose down 2>/dev/null || true
    
    # 清理旧镜像（保留最近3个）
    log "  清理旧镜像..."
    docker images "${DOCKER_IMAGE}" --format "{{.Tag}}" | 
        grep -v "latest" | 
        sort -r | 
        tail -n +4 | 
        xargs -I {} docker rmi "${DOCKER_IMAGE}:{}" 2>/dev/null || true
    
    # 启动新容器
    log "  启动新容器..."
    if docker compose up -d 2>&1 | tee -a "$LOG_FILE"; then
        success "  ✅ 部署成功"
    else
        error "  ❌ 部署失败"
        exit 1
    fi
    
    # 健康检查
    log "  健康检查..."
    sleep 3
    if curl -s http://localhost:8000/health > /dev/null 2>&1 || \
       curl -s http://localhost:8000/docs > /dev/null 2>&1; then
        success "  ✅ 服务健康检查通过"
    else
        warning "  ⚠️  健康检查未通过，请手动检查服务状态"
    fi
}

# ============================================================
# 阶段 5: 推送代码到远程
# ============================================================
stage_push() {
    log "📤 阶段 5: 推送到远程仓库"
    
    cd "$PROJECT_DIR"
    
    # 检查是否有未提交的更改
    if [ -n "$(git status --porcelain)" ]; then
        log "  发现未提交的更改"
        
        # 显示更改的文件
        git status --short
        
        # 自动提交（使用默认消息）
        git add .
        git commit -m "auto: 本地自动化部署 $(date '+%Y-%m-%d %H:%M:%S')"
        
        # 推送到远程
        if git push origin main 2>&1 | tee -a "$LOG_FILE"; then
            success "  ✅ 代码推送成功"
        else
            error "  ❌ 代码推送失败"
            exit 1
        fi
    else
        log "  没有未提交的更改，跳过推送"
    fi
}

# ============================================================
# 通知功能（可选）
# ============================================================
send_notification() {
    local status=$1
    local message=$2
    
    # 可以扩展为发送邮件、钉钉、企业微信等
    log "📢 部署状态: ${status}"
    log "   消息: ${message}"
    
    # 示例：写入状态文件
    echo "{\"time\":\"$(date -Iseconds)\",\"status\":\"${status}\",\"message\":\"${message}\",\"tag\":\"${DOCKER_TAG}\"}" > /opt/module/logs/last_deploy.json
}

# ============================================================
# 主流程
# ============================================================
main() {
    echo "========================================"
    echo "  🐾 Pet E-commerce Agent CI/CD"
    echo "========================================"
    echo ""
    
    # 解析参数
    SKIP_TEST=false
    SKIP_PUSH=false
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            --skip-test)
                SKIP_TEST=true
                shift
                ;;
            --skip-push)
                SKIP_PUSH=true
                shift
                ;;
            --build-only)
                SKIP_TEST=true
                SKIP_PUSH=true
                shift
                ;;
            --help)
                echo "用法: $0 [选项]"
                echo ""
                echo "选项:"
                echo "  --skip-test     跳过测试阶段"
                echo "  --skip-push     跳过推送阶段"
                echo "  --build-only    仅构建，不测试不推送"
                echo "  --help          显示帮助"
                exit 0
                ;;
            *)
                error "未知选项: $1"
                exit 1
                ;;
        esac
    done
    
    # 记录开始时间
    START_TIME=$(date +%s)
    
    # 执行阶段
    stage_check
    
    if [ "$SKIP_TEST" = false ]; then
        stage_test
    else
        warning "⏭️  跳过测试阶段"
    fi
    
    stage_build
    stage_deploy
    
    if [ "$SKIP_PUSH" = false ]; then
        stage_push
    else
        warning "⏭️  跳过推送阶段"
    fi
    
    # 计算耗时
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))
    
    # 发送成功通知
    send_notification "success" "部署成功，耗时 ${DURATION} 秒"
    
    echo ""
    echo "========================================"
    success "🎉 部署完成！"
    log "⏱️  总耗时: ${DURATION} 秒"
    log "🏷️  镜像标签: ${DOCKER_TAG}"
    log "📋 日志文件: ${LOG_FILE}"
    echo "========================================"
}

# 捕获错误
trap 'error "部署过程中发生错误，退出代码: $?"; send_notification "failed" "部署失败"' ERR

# 运行主流程
main "$@"
