import json
import requests
from datetime import datetime
from sims4_agent.config import Config


def get_tenant_access_token() -> str | None:
    """
    获取飞书 tenant_access_token，有效期约 2 小时。
    生产环境建议加缓存，此处每次请求以保持简洁。
    """
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    payload = {
        "app_id": Config.FEISHU_APP_ID,
        "app_secret": Config.FEISHU_APP_SECRET
    }
    try:
        res = requests.post(url, json=payload, timeout=5)
        token = res.json().get("tenant_access_token")
        if not token:
            print(f"[ERROR] 获取 Token 失败，响应：{res.json()}")
        return token
    except Exception as e:
        print(f"[ERROR] 获取飞书 Token 异常: {e}")
        return None


def reply_with_card(receive_id: str, receive_id_type: str, question: str, answer: str) -> bool:
    """
    向飞书发送消息卡片，展示问题和 AI 回答。
    receive_id_type: "open_id"（私聊）或 "chat_id"（群聊）
    """
    token = get_tenant_access_token()
    if not token:
        return False

    # 构建飞书消息卡片
    card = {
        "config": {"wide_screen_mode": True},
        "header": {
            "title": {"tag": "plain_text", "content": "🎮 模拟人生4 智能助手"},
            "template": "green"
        },
        "elements": [
            {
                "tag": "div",
                "text": {
                    "tag": "lark_md",
                    "content": f"**❓ 你的问题：**\n{question}"
                }
            },
            {"tag": "hr"},
            {
                "tag": "div",
                "text": {
                    "tag": "lark_md",
                    "content": f"**💡 解答：**\n{answer}"
                }
            },
            {
                "tag": "note",
                "elements": [
                    {
                        "tag": "plain_text",
                        "content": f"由 DeepSeek AI 生成 · {datetime.now().strftime('%m-%d %H:%M')}"
                    }
                ]
            }
        ]
    }

    url = "https://open.feishu.cn/open-apis/im/v1/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "receive_id": receive_id,
        "msg_type": "interactive",
        "content": json.dumps(card)
    }
    params = {"receive_id_type": receive_id_type}

    try:
        res = requests.post(url, headers=headers, json=payload, params=params, timeout=10)
        result = res.json()
        if result.get("code") == 0:
            print(f"[OK] 消息卡片发送成功 → {receive_id}")
            return True
        else:
            print(f"[ERROR] 消息发送失败: {result}")
            return False
    except Exception as e:
        print(f"[ERROR] 发送消息异常: {e}")
        return False


def log_to_bitable(question: str, answer: str, user_open_id: str) -> bool:
    """
    将每次问答记录写入飞书多维表格，用于后续分析高频问题。
    多维表格需提前创建以下字段：问题(文本)、AI回答(文本)、用户ID(文本)、时间(日期)
    """
    token = get_tenant_access_token()
    if not token:
        return False

    if not Config.BITABLE_APP_TOKEN or not Config.BITABLE_TABLE_ID:
        print("[WARN] 多维表格配置不完整（BITABLE_APP_TOKEN / BITABLE_TABLE_ID），跳过记录。")
        return False

    url = (
        f"https://open.feishu.cn/open-apis/bitable/v1/apps/"
        f"{Config.BITABLE_APP_TOKEN}/tables/{Config.BITABLE_TABLE_ID}/records"
    )
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    # 飞书多维表格日期字段接受毫秒级时间戳
    payload = {
        "fields": {
            "问题": question,
            "AI回答": answer,
            "用户ID": user_open_id,
            "时间": int(datetime.now().timestamp() * 1000)
        }
    }

    try:
        res = requests.post(url, headers=headers, json=payload, timeout=5)
        result = res.json()
        if result.get("code") == 0:
            print(f"[OK] 已记录到多维表格")
            return True
        else:
            print(f"[WARN] 多维表格写入失败: {result}")
            return False
    except Exception as e:
        print(f"[WARN] 多维表格写入异常: {e}")
        return False
