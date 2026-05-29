import pytest
from unittest.mock import patch, MagicMock
import requests as req

from sims4_agent.llm_handler import ask_sims4_question


class TestAskSims4Question:

    def test_returns_string_on_success(self):
        """正常情况下应返回 AI 回答字符串"""
        mock_res = MagicMock()
        mock_res.json.return_value = {
            "choices": [{"message": {"content": "  清除缓存文件可以解决大多数闪退问题。  "}}]
        }
        mock_res.raise_for_status = MagicMock()

        with patch("sims4_agent.llm_handler.Config.DEEPSEEK_API_KEY", "test-key"), \
             patch("requests.post", return_value=mock_res):
            result = ask_sims4_question("游戏闪退怎么办")

        assert isinstance(result, str)
        # 应该去除首尾空格
        assert result == "清除缓存文件可以解决大多数闪退问题。"

    def test_no_api_key_returns_hint(self):
        """未配置 API Key 时应立即返回提示，不发起网络请求"""
        with patch("sims4_agent.llm_handler.Config.DEEPSEEK_API_KEY", None):
            result = ask_sims4_question("任意问题")

        assert "DEEPSEEK_API_KEY" in result

    def test_timeout_returns_friendly_message(self):
        """请求超时时应返回友好提示"""
        with patch("sims4_agent.llm_handler.Config.DEEPSEEK_API_KEY", "test-key"), \
             patch("requests.post", side_effect=req.exceptions.Timeout):
            result = ask_sims4_question("游戏崩溃怎么办")

        assert "超时" in result

    def test_http_error_returns_friendly_message(self):
        """HTTP 错误（如 401 无效Key）时应返回友好提示"""
        mock_res = MagicMock()
        mock_res.status_code = 401
        http_error = req.exceptions.HTTPError(response=mock_res)

        with patch("sims4_agent.llm_handler.Config.DEEPSEEK_API_KEY", "invalid-key"), \
             patch("requests.post", side_effect=http_error):
            result = ask_sims4_question("Mod 安装后无效")

        assert "API 请求失败" in result or "❌" in result
