import json
from flask import Flask, request, jsonify
from sims4_agent.llm_handler import ask_sims4_question
from sims4_agent.feishu_handler import reply_with_card, log_to_bitable

app = Flask(__name__)


@app.route("/health", methods=["GET"])
def health_check():
    """健康检查接口，用于验证服务是否正常运行"""
    return jsonify({"status": "ok", "service": "sims4-feishu-agent", "version": "2.0.0"})


@app.route("/webhook", methods=["POST"])
def feishu_webhook():
    data = request.json

    # ── 步骤1：飞书 URL 验证（机器人首次配置时的握手）──────────────
    if data.get("type") == "url_verification":
        print("[INFO] 飞书 URL 验证通过")
        return jsonify({"challenge": data.get("challenge")})

    # ── 步骤2：解析事件类型 ──────────────────────────────────────
    header = data.get("header", {})
    event_type = header.get("event_type", "")

    # 只处理接收消息事件
    if event_type != "im.message.receive_v1":
        return jsonify({"status": "ignored", "reason": f"event_type={event_type}"})

    event = data.get("event", {})
    message = event.get("message", {})
    sender = event.get("sender", {})

    # 只处理文本类型消息
    if message.get("message_type") != "text":
        return jsonify({"status": "ignored", "reason": "non-text message"})

    # ── 步骤3：提取消息文本 ──────────────────────────────────────
    try:
        content = json.loads(message.get("content", "{}"))
        raw_text = content.get("text", "").strip()
        # 去除群聊中的 @提及 标记
        raw_text = " ".join(
            word for word in raw_text.split()
            if not word.startswith("@")
        ).strip()
    except Exception as e:
        print(f"[ERROR] 消息解析失败: {e}")
        return jsonify({"status": "parse_error"})

    if not raw_text:
        return jsonify({"status": "empty_message"})

    # ── 步骤4：确定回复目标 ──────────────────────────────────────
    chat_type = message.get("chat_type", "p2p")
    if chat_type == "p2p":
        # 私聊：回复给发送者的 open_id
        receive_id = sender.get("sender_id", {}).get("open_id")
        receive_id_type = "open_id"
    else:
        # 群聊：回复到对应 chat_id
        receive_id = message.get("chat_id")
        receive_id_type = "chat_id"

    user_open_id = sender.get("sender_id", {}).get("open_id", "unknown")

    print(f"[INFO] 收到问题: '{raw_text}' | 来自: {user_open_id} | 类型: {chat_type}")

    # ── 步骤5：调用 DeepSeek 获取回答 ───────────────────────────
    answer = ask_sims4_question(raw_text)
    print(f"[INFO] AI 回答生成完毕，长度: {len(answer)} 字")

    # ── 步骤6：发送消息卡片到飞书 ────────────────────────────────
    reply_with_card(receive_id, receive_id_type, raw_text, answer)

    # ── 步骤7：记录到多维表格（异步友好，失败不影响主流程）──────────
    log_to_bitable(raw_text, answer, user_open_id)

    return jsonify({"status": "success"})
