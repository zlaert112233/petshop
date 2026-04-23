# 本地 CI/CD 自动化配置指南

## 🎉 已完成配置

你的项目现在拥有完整的本地 CI/CD 自动化流程！

---

## 📁 新增文件

| 文件 | 功能 | 位置 |
|------|------|------|
| `cicd.sh` | 主 CI/CD 流水线脚本 | `scripts/cicd.sh` |
| `auto_deploy.sh` | 自动监控部署 | `scripts/auto_deploy.sh` |
| `status.sh` | 状态查看器 | `scripts/status.sh` |
| `post-commit` | Git 提交后自动触发 | `.git/hooks/post-commit` |

---

## 🚀 使用方式

### 1. 手动部署（完整流程）

```bash
cd /opt/module/codes/agentdata
./scripts/cicd.sh
```

执行流程：
1. ✅ 代码检查（语法、依赖、敏感信息）
2. ✅ 运行测试（如果有 tests/ 目录）
3. ✅ 构建 Docker 镜像
4. ✅ 部署容器
5. ✅ 推送到 Gitee

### 2. 快速部署（跳过测试）

```bash
./scripts/cicd.sh --skip-test
```

### 3. 仅构建镜像

```bash
./scripts/cicd.sh --build-only
```

### 4. 查看部署状态

```bash
./scripts/status.sh
```

---

## 🔄 自动触发方式

### 方式一：Git 提交后自动部署

每次执行 `git commit` 后，会自动触发 CI/CD（后台运行）：

```bash
git add .
git commit -m "你的提交信息"
# 自动触发部署...
```

**跳过自动部署**：在提交信息中添加 `[no-cicd]`

```bash
git commit -m "修复 bug [no-cicd]"
```

### 方式二：定时自动检查远程更新

添加定时任务（每 5 分钟检查一次）：

```bash
crontab -e
```

添加以下行：

```bash
# 每 5 分钟检查远程更新并自动部署
*/5 * * * * /opt/module/codes/agentdata/scripts/auto_deploy.sh

# 或者每小时检查一次
0 * * * * /opt/module/codes/agentdata/scripts/auto_deploy.sh
```

---

## 📊 监控和日志

### 查看实时日志

```bash
# CI/CD 日志
tail -f /opt/module/logs/cicd.log

# 自动部署日志
tail -f /opt/module/logs/auto_deploy.log

# Docker 容器日志
docker logs -f financial-agent-app
```

### 查看部署状态

```bash
./scripts/status.sh
```

---

## 🔧 进阶配置

### 添加测试

创建测试目录：

```bash
mkdir tests
touch tests/__init__.py
```

编写测试：

```python
# tests/test_graph.py
import pytest
from app.graph import graph

def test_graph_exists():
    assert graph is not None

def test_graph_nodes():
    nodes = list(graph.nodes.keys())
    assert "agent" in nodes
```

### 配置通知（可选）

编辑 `scripts/cicd.sh` 中的 `send_notification` 函数：

```bash
# 企业微信通知示例
curl -X POST "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"msgtype\":\"text\",\"text\":{\"content\":\"部署${status}: ${message}\"}}"
```

---

## 📝 提交信息规范

| 标记 | 效果 |
|------|------|
| `[no-cicd]` | 跳过自动部署 |
| `feat:` | 新功能 |
| `fix:` | 修复 bug |
| `docs:` | 文档更新 |
| `refactor:` | 重构 |

---

## 🎯 工作流示例

### 日常开发流程

```bash
# 1. 修改代码
vim app/main.py

# 2. 提交（自动触发 CI/CD）
git add .
git commit -m "feat: 添加新功能"

# 3. 查看状态
./scripts/status.sh

# 4. 查看日志
tail -f /opt/module/logs/cicd.log
```

### 紧急修复流程

```bash
# 快速部署，跳过测试
git add .
git commit -m "fix: 紧急修复 [no-cicd]"  # 跳过自动部署
./scripts/cicd.sh --skip-test              # 手动快速部署
```

---

## ⚠️ 注意事项

1. **Docker 权限**：当前用户已添加到 docker 组，需要重新登录生效
2. **端口占用**：确保 80 和 8000 端口未被占用
3. **磁盘空间**：定期清理旧镜像：`docker image prune`
4. **内存使用**：监控内存，避免同时运行过多容器

---

## 🔗 相关链接

- 仓库地址：https://gitee.com/zlaert/pet-ecommerce-agent
- 本地服务：http://192.168.6.128:8000
- API 文档：http://192.168.6.128:8000/docs

---

## 🎊 总结

你现在拥有：

- ✅ 代码提交后自动构建部署
- ✅ 定时检查远程更新
- ✅ 完整的日志记录
- ✅ 一键查看状态
- ✅ 灵活的配置选项

享受自动化带来的便利吧！🚀
