# 企业级财务数据整合与分析 Agent - Docker 部署

## 📋 项目概述

使用 Docker 和 Docker Compose 部署完整的财务数据分析 Agent 系统。

## 🏗️ 架构

```
┌─────────────────────────────────────────┐
│           Docker Network                │
│                                         │
│  ┌──────────────┐    ┌──────────────┐  │
│  │   FastAPI    │    │   Nginx      │  │
│  │   Backend    │◄───│   (Proxy)    │  │
│  │   :8000      │    │   :80        │  │
│  └──────────────┘    └──────────────┘  │
│         │                               │
│         ▼                               │
│  ┌──────────────┐                      │
│  │   SQLite     │                      │
│  │   (Volume)   │                      │
│  └──────────────┘                      │
│                                         │
└─────────────────────────────────────────┘
```

---

## 🚀 快速开始

### 1. 环境准备

确保已安装：
- Docker 20.10+
- Docker Compose 2.0+

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 API Key
```

### 3. 构建并启动

```bash
docker compose up -d
```

### 4. 访问服务

- 前端界面：http://localhost
- API 文档：http://localhost/docs

---

## 📁 文件说明

| 文件 | 说明 |
|------|------|
| `Dockerfile` | 构建 Vue 前端并打包 Python 后端 |
| `docker-compose.yml` | 多服务编排 |
| `.dockerignore` | 排除不需要的文件 |
| `nginx.conf` | Nginx 反向代理配置 |

---

## 🔧 常用命令

```bash
# 启动服务
docker compose up -d

# 查看日志
docker compose logs -f

# 停止服务
docker compose down

# 重建镜像
docker compose up -d --build

# 进入容器
docker compose exec app bash
```

---

## 📝 注意事项

1. **API Key 安全**：请勿将 `.env` 文件提交到 Git
2. **数据持久化**：SQLite 数据库通过 Volume 持久化
3. **端口占用**：确保 80 端口未被占用

---

## 🔍 故障排查

### 容器无法启动
```bash
docker compose logs app
```

### 端口冲突
修改 `docker-compose.yml` 中的端口映射：
```yaml
ports:
  - "8080:80"  # 改为 8080 端口
```

### 权限问题
```bash
sudo chown -R $USER:$USER .
```
