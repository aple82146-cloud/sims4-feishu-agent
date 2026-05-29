import requests
from sims4_agent.config import Config

# 系统提示词：定义 AI 的角色和回答风格
SYSTEM_PROMPT = """你是一位专业的《模拟人生4》游戏专家助手，专门帮助玩家解决游戏中遇到的各类问题。

你的知识涵盖：
- Mod 安装、冲突排查与管理
- CC（自定义内容）下载、安装与缺失 Mesh 修复
- 游戏崩溃、闪退、报错的排查步骤
- 游戏玩法技巧、任务攻略、隐藏彩蛋
- 资料片与季节包内容说明

回答规范：
1. 语言简洁，适合在飞书消息卡片中展示
2. 故障排查类问题，必须给出清晰的分步骤解决方案
3. 不确定的内容诚实说明，给出建议排查方向而非猜测
4. 回答控制在 200 字以内，避免冗长"""


def ask_sims4_question(question: str) -> str:
    """
    调用 DeepSeek API，以模拟人生4专家身份回答玩家问题。
    返回字符串类型的回答，所有异常情况均返回友好提示。
    """
    if not Config.DEEPSEEK_API_KEY:
        return "❌ 未配置 DEEPSEEK_API_KEY，请检查 .env 文件。"

    url = f"{Config.DEEPSEEK_BASE_URL}/chat/completions"
    headers = {
        "Authorization": f"Bearer {Config.DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": question}
        ],
        "temperature": 0.3,
        "max_tokens": 500
    }

    try:
        res = requests.post(url, headers=headers, json=payload, timeout=15)
        res.raise_for_status()
        return res.json()["choices"][0]["message"]["content"].strip()
    except requests.exceptions.Timeout:
        return "⏱️ AI 响应超时，请稍后重试。"
    except requests.exceptions.HTTPError as e:
        return f"❌ API 请求失败（{e.response.status_code}），请检查 API Key 是否有效。"
    except Exception as e:
        return f"❌ AI 调用出现异常：{str(e)}"
