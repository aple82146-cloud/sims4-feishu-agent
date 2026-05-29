import json
import pytest
from unittest.mock import patch
from sims4_agent.webhook_server import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


class TestHealthCheck:

    def test_health_returns_ok(self, client):
        """健康检查接口应返回 200 和 ok 状态"""
        res = client.get("/health")
        assert res.status_code == 200
        data = json.loads(res.data)
        assert data["status"] == "ok"
        assert "sims4" in data["service"]


class TestUrlVerification:

    def test_challenge_is_echoed(self, client):
        """飞书 URL 验证时应原样返回 challenge"""
        payload = {"type": "url_verification", "challenge": "abc123xyz"}
        res = client.post("/webhook", json=payload)
        assert res.status_code == 200
        data = json.loads(res.data)
        assert data["challenge"] == "abc123xyz"


class TestMessageHandling:

    def _make_text_event(self, text: str, chat_type: str = "p2p") -> dict:
        """构造飞书消息事件的标准格式"""
        return {
            "header": {"event_type": "im.message.receive_v1"},
            "event": {
                "sender": {
                    "sender_id": {"open_id": "ou_test_user_001"}
                },
                "message": {
                    "message_type": "text",
                    "chat_type": chat_type,
                    "chat_id": "oc_test_chat_001",
                    "content": json.dumps({"text": text})
                }
            }
        }

    def test_text_message_triggers_llm_and_reply(self, client):
        """收到文字消息时，应调用 LLM 并发送回复"""
        with patch("sims4_agent.webhook_server.ask_sims4_question", return_value="测试回答") as mock_llm, \
             patch("sims4_agent.webhook_server.reply_with_card", return_value=True) as mock_reply, \
             patch("sims4_agent.webhook_server.log_to_bitable", return_value=True):

            payload = self._make_text_event("CC 衣服显示格子怎么回事")
            res = client.post("/webhook", json=payload)

            assert res.status_code == 200
            assert json.loads(res.data)["status"] == "success"
            # 验证 LLM 被调用，且传入了正确的问题文本
            mock_llm.assert_called_once_with("CC 衣服显示格子怎么回事")
            # 验证回复函数被调用
            mock_reply.assert_called_once()

    def test_non_text_message_is_ignored(self, client):
        """非文本消息（如图片）应被忽略"""
        payload = {
            "header": {"event_type": "im.message.receive_v1"},
            "event": {
                "sender": {"sender_id": {"open_id": "ou_test"}},
                "message": {
                    "message_type": "image",
                    "chat_type": "p2p",
                    "content": "{}"
                }
            }
        }
        res = client.post("/webhook", json=payload)
        data = json.loads(res.data)
        assert data["status"] == "ignored"

    def test_other_event_type_is_ignored(self, client):
        """非消息事件应被忽略，不触发任何处理"""
        payload = {"header": {"event_type": "contact.user.updated_v3"}, "event": {}}
        res = client.post("/webhook", json=payload)
        data = json.loads(res.data)
        assert data["status"] == "ignored"

    def test_at_mention_is_stripped(self, client):
        """群聊中的 @ 提及标记应在传给 LLM 前被去除"""
        with patch("sims4_agent.webhook_server.ask_sims4_question", return_value="回答") as mock_llm, \
             patch("sims4_agent.webhook_server.reply_with_card", return_value=True), \
             patch("sims4_agent.webhook_server.log_to_bitable", return_value=True):

            payload = self._make_text_event("@助手 游戏无法启动", chat_type="group")
            client.post("/webhook", json=payload)

            # LLM 收到的应该是去除 @ 后的干净文本
            called_with = mock_llm.call_args[0][0]
            assert "@" not in called_with
            assert "游戏无法启动" in called_with
