import json
import os
import sys

import pandas as pd
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage

# Add project root to sys.path so we can import 'app' module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load env before importing graph which uses env vars
load_dotenv()

from app.graph import agent_app
from app.intent_guard import REJECTION_MESSAGE, classify_domain_message

app = FastAPI()

# Allow CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sse_event(payload: dict) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False, default=str)}\n\n"


@app.get("/")
async def read_root():
    return {
        "service": "FinMatrix Financial Agent API",
        "status": "ok",
        "docs": "/docs",
        "frontend": "Run the Vue app from ./front",
    }


@app.post("/api/chat")
async def chat_endpoint(request: Request):
    """
    Streaming endpoint with enhanced logging.
    Expects JSON: { "message": "user question", "thread_id": "123" }
    """
    data = await request.json()
    user_input = data.get("message")
    thread_id = data.get("thread_id", "default_thread")
    guard_result = classify_domain_message(user_input)

    print(f"\n{'=' * 60}")
    print(f"USER INPUT: {user_input}")
    print(f"{'=' * 60}\n")

    config = {
        "configurable": {"thread_id": thread_id},
        "recursion_limit": 50,
    }

    async def event_stream():
        if not guard_result.allowed:
            print("INTENT GUARD: rejected irrelevant question")
            yield sse_event({"type": "token", "content": REJECTION_MESSAGE})
            yield "data: [DONE]\n\n"
            return

        inputs = {"messages": [HumanMessage(content=user_input)]}

        try:
            print(
                f"INTENT GUARD: allow intent={guard_result.intent}, "
                f"matched={guard_result.matched_terms}"
            )
            print("Starting LangGraph stream...")
            event_count = 0
            ai_output_parts = []

            async for event in agent_app.astream_events(inputs, config=config, version="v1"):
                event_count += 1
                kind = event["event"]

                if event_count <= 20:
                    print(f"  Event #{event_count}: {kind}")

                if kind == "on_chat_model_stream":
                    content = event["data"]["chunk"].content
                    if content:
                        ai_output_parts.append(content)
                        yield sse_event({"type": "token", "content": content})

                elif kind == "on_tool_start":
                    tool_name = event["name"]
                    tool_inputs = event["data"].get("input")

                    print(f"TOOL CALL: {tool_name}")
                    print(f"   Params: {json.dumps(tool_inputs, ensure_ascii=False, indent=2)}")

                    yield sse_event(
                        {"type": "tool_start", "tool": tool_name, "input": tool_inputs}
                    )

                elif kind == "on_tool_end":
                    tool_output = event["data"].get("output")
                    tool_name = event.get("name", "unknown")

                    if hasattr(tool_output, "content"):
                        tool_output = tool_output.content

                    output_str = json.dumps(tool_output, ensure_ascii=False, default=str)
                    print(f"TOOL RESULT ({tool_name}):")
                    print(f"   {output_str[:500]}{'...' if len(output_str) > 500 else ''}\n")

                    yield sse_event(
                        {"type": "tool_end", "tool": tool_name, "output": tool_output}
                    )

            print(f"\nTotal events processed: {event_count}")
            full_ai_output = "".join(ai_output_parts)
            print("AI OUTPUT FULL:")
            print(full_ai_output if full_ai_output else "   <empty>")
            print(f"{'=' * 60}")
            print("RESPONSE COMPLETE")
            print(f"{'=' * 60}\n")

        except Exception as e:
            print(f"ERROR in event_stream: {type(e).__name__}: {e}")
            import traceback

            traceback.print_exc()
            yield sse_event({"type": "error", "message": str(e)})

        yield "data: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.get("/api/scan-alerts")
async def scan_alerts():
    """
    Scan data sources and generate alerts based on business rules.
    Returns a list of alerts with severity and suggested actions.
    """
    alerts = []

    json_path = os.path.join(current_dir, "data", "douyin_data.json")
    if os.path.exists(json_path):
        with open(json_path, "r") as f:
            data = json.load(f)

        for record in data[:3]:
            gmv = record.get("gmv", 0)
            refund = record.get("after_sales", {}).get("refund_amount", 0)
            ad_fee = record.get("cost_structure", {}).get("ad_traffic_fee", 0)

            ad_ratio = ad_fee / gmv if gmv > 0 else 0
            refund_ratio = refund / gmv if gmv > 0 else 0

            if ad_ratio > 0.25 or refund_ratio > 0.25:
                alerts.append(
                    {
                        "id": "alert_profit_001",
                        "severity": "high",
                        "title": "利润异常：抖音渠道费用占比过高",
                        "description": (
                            f"昨日抖音 GMV {gmv / 10000:.1f} 万，广告费占比 "
                            f"{ad_ratio * 100:.0f}%，退款率 {refund_ratio * 100:.0f}%，"
                            "预计净利率偏低。"
                        ),
                        "action": "分析抖音渠道亏损原因",
                        "query": "帮我分析一下为什么昨天抖音渠道 GMV 虽然高，但是显示亏损？具体数据是多少？",
                    }
                )
                break

    db_path = os.path.join(current_dir, "data", "erp.db")
    if os.path.exists(db_path):
        import sqlite3

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT sku_id, product_name, warehouse_stock "
            "FROM product_costs WHERE warehouse_stock < 60000"
        )
        rows = cursor.fetchall()
        conn.close()

        for row in rows[:1]:
            alerts.append(
                {
                    "id": "alert_stock_001",
                    "severity": "medium",
                    "title": f"库存预警：{row[1]} 即将缺货",
                    "description": f"当前库存 {row[2]} 件，按近 7 日均销量估算，仅能支撑约 3 天。",
                    "action": "检查库存周转情况",
                    "query": f"检查一下 {row[1]} 的库存情况，按目前的销量还能卖几天？",
                }
            )

    return {"alerts": alerts, "scan_time": pd.Timestamp.now().isoformat()}


@app.get("/api/data-preview")
async def data_preview():
    """
    Returns usage preview data for the frontend Data Hub.
    """
    previews = {}

    json_path = os.path.join(current_dir, "data", "douyin_data.json")
    if os.path.exists(json_path):
        with open(json_path, "r") as f:
            data = json.load(f)
            previews["douyin"] = data[:5]

    db_path = os.path.join(current_dir, "data", "erp.db")
    if os.path.exists(db_path):
        import sqlite3

        conn = sqlite3.connect(db_path)
        df = pd.read_sql_query("SELECT * FROM product_costs", conn)
        previews["erp"] = df.to_dict(orient="records")
        conn.close()

    return previews


if __name__ == "__main__":
    import signal
    import subprocess

    import uvicorn

    def kill_port(port):
        """Kill the process running on the given port (Mac/Linux specific)"""
        try:
            result = subprocess.check_output(f"lsof -t -i:{port}", shell=True)
            pids = result.decode().strip().split("\n")
            for pid in pids:
                if pid:
                    print(f"Port {port} is busy. Killing process {pid}...")
                    os.kill(int(pid), signal.SIGKILL)
        except subprocess.CalledProcessError:
            pass
        except Exception as e:
            print(f"Error killing port {port}: {e}")

    kill_port(8000)

    print("Starting Financial Agent Server...")
    print("Please open http://localhost:8000 to see the demo.")
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
