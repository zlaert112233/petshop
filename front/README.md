# FinMatrix Vue Frontend

Vue 3 + Vite 重构版前端，功能对应根目录的 `财务数据整合与分析Agent.html`。

## 启动

先启动后端：

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

再启动前端：

```powershell
cd front
npm install
npm run dev
```

访问：

```text
http://127.0.0.1:5173
```

Vite 会把 `/api/*` 代理到 `http://127.0.0.1:8001`。

## 脚本

```powershell
npm test
npm run build
```
