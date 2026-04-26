# FinMatrix 财务数据整合与分析 Agent

FinMatrix 是一个面向宠物电商经营场景的 AI Agent 演示项目。它把抖音、天猫和 ERP 成本/库存数据接入同一个分析流程中，让 Agent 可以通过工具调用完成经营异常归因、利润核算、库存预警和工单建议。

## 核心能力

- 经营驾驶舱：展示 GMV、净利润、退货率、库存周转、趋势图和渠道利润分布。
- 智能归因：通过自然语言向 Agent 提问，并实时展示工具调用过程。
- 数据预览：查看抖音 JSON 数据、天猫模拟数据和 ERP SQLite 数据。
- 人机协同：Agent 输出 `[CONFIRM_ACTION]` 后，前端渲染确认卡片，用户确认后再创建工单。
- 精确计算：利润核算由 `calculate_sku_net_profit` 工具完成，避免让模型心算。

## 技术栈

- 后端：Python、FastAPI、LangGraph、LangChain
- 前端：Vue 3、Vite、Chart.js、marked、lucide-vue-next
- 数据：SQLite、JSON
- 部署：Docker、Docker Compose、Nginx

## 目录结构

```text
.
├── app/
│   ├── main.py          # FastAPI 入口和 SSE 流式接口
│   ├── graph.py         # LangGraph Agent 编排和模型绑定
│   └── tools.py         # 数据查询、利润核算、工单创建等工具
├── data/
│   ├── douyin_data.json # 抖音渠道模拟数据，由脚本生成
│   ├── tmall_data.json  # 天猫渠道模拟数据，由脚本生成
│   └── erp.db           # ERP 成本和库存 SQLite 数据，由脚本生成
├── front/
│   ├── src/             # Vue 前端源码
│   ├── package.json
│   └── vite.config.js
├── app/pyproject.toml   # 后端 uv 项目配置
├── app/uv.lock          # 后端依赖锁文件
├── tests/
│   └── test_main.py
├── Dockerfile
├── docker-compose.yml
├── nginx.conf
└── README.md
```

## 环境变量

复制示例文件并填写模型 API Key：

```powershell
copy .env.example .env
```

示例：

```env
model_name=deepseek-v4-flash
openrouter_api_key=your_api_key
OPENAI_API_BASE=https://api.deepseek.com/v1
```

`.env` 已被 Git 和 Docker build context 排除，不要提交真实密钥。

## 初始化演示数据

项目运行依赖 `data/` 下的 JSON 和 SQLite 演示数据。首次启动前执行：

```powershell
python scripts\init_sample_data.py
```

如需覆盖已有数据：

```powershell
python scripts\init_sample_data.py --force
```

## 本地开发启动

### 1. 启动后端

```powershell
cd F:\code\petshop\pet-ecommerce-agent
python scripts\init_sample_data.py
cd app
uv sync --locked
uv run uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

后端接口文档：

```text
http://127.0.0.1:8001/docs
```

### 2. 启动前端

```powershell
cd F:\code\petshop\pet-ecommerce-agent\front
npm install
npm run dev
```

前端地址：

```text
http://127.0.0.1:5173
```

Vite 会把 `/api/*` 代理到 `http://127.0.0.1:8001`。

## Docker 启动

```powershell
cd F:\code\petshop\pet-ecommerce-agent
docker compose up -d --build
```

访问：

```text
http://localhost
```

API 文档：

```text
http://localhost/docs
```

Docker 构建会使用多阶段镜像：

- `frontend-builder`：安装前端依赖并执行 `npm run build`
- `frontend`：使用 Nginx 托管 Vue 构建产物
- `backend`：运行 FastAPI 服务

## 主要接口

| 接口 | 方法 | 说明 |
| --- | --- | --- |
| `/` | GET | 后端服务状态 |
| `/api/chat` | POST | Agent SSE 流式聊天接口 |
| `/api/scan-alerts` | GET | 扫描经营预警 |
| `/api/data-preview` | GET | 返回数据源预览 |

`/api/chat` 请求体示例：

```json
{
  "message": "检查一下Deep Sea Fish Oil Cat Food - Classic的库存情况，按目前的销量还能撑几天？",
  "thread_id": "default_thread"
}
```

## Agent 工具

后端在 `app/tools.py` 中提供 6 个核心工具：

- `get_tmall_sales_data`：查询天猫销售数据
- `get_douyin_campaign_data`：汇总抖音投流、销售、退货数据
- `list_available_skus`：列出 ERP 中可用 SKU
- `get_product_cost_structure`：查询单品成本、物流成本和库存
- `calculate_sku_net_profit`：执行净利润核算
- `create_feishu_ticket`：模拟创建企业工单

## 验证命令

后端语法检查：

```powershell
cd app
uv run python -m py_compile app\main.py app\graph.py app\tools.py
```

前端测试和构建：

```powershell
cd front
npm test
npm run build
```

Docker Compose 配置检查：

```powershell
docker compose config --quiet
```

## 常见问题

### 8000 端口无法启动

Windows 上如果 8000 被占用，可以换成本地回环地址和新端口：

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

### DeepSeek thinking mode 报 `reasoning_content`

项目在 `app/graph.py` 中通过 `extra_body={"thinking": {"type": "disabled"}}` 关闭 thinking mode，避免工具调用多轮对话时要求回传 DeepSeek 私有字段。

### Docker 访问不到前端

确认已经执行：

```powershell
docker compose up -d --build
```

前端由 Nginx 容器提供，后端由 FastAPI 容器提供，Nginx 会把 `/api/*` 代理到后端。
