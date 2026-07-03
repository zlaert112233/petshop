import os
import sys
import unittest

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient

from app import main as main_module
from app.main import app


class MainApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_root_returns_api_status(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "service": "FinMatrix Financial Agent API",
                "status": "ok",
                "docs": "/docs",
                "frontend": "Run the Vue app from ./front",
            },
        )

    def test_chat_rejects_irrelevant_question_before_agent_runs(self):
        original_astream_events = main_module.agent_app.astream_events

        async def fake_astream_events(*args, **kwargs):
            raise AssertionError("agent should not be called for irrelevant questions")
            yield

        main_module.agent_app.astream_events = fake_astream_events

        try:
            response = self.client.post(
                "/api/chat",
                json={"message": "今天天气怎么样？", "thread_id": "test-thread"},
            )
        finally:
            main_module.agent_app.astream_events = original_astream_events

        self.assertEqual(response.status_code, 200)
        self.assertIn("只回答与电商经营分析相关的问题", response.text)

    def test_chat_allows_domain_question_to_continue(self):
        original_astream_events = main_module.agent_app.astream_events

        async def fake_astream_events(*args, **kwargs):
            yield {
                "event": "on_chat_model_stream",
                "data": {"chunk": type("Chunk", (), {"content": "库存分析已开始"})()},
            }

        main_module.agent_app.astream_events = fake_astream_events

        try:
            response = self.client.post(
                "/api/chat",
                json={"message": "帮我分析一下当前库存风险", "thread_id": "test-thread"},
            )
        finally:
            main_module.agent_app.astream_events = original_astream_events

        self.assertEqual(response.status_code, 200)
        self.assertIn("库存分析已开始", response.text)


if __name__ == "__main__":
    unittest.main()
