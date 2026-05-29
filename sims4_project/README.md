# 🎮 模拟人生4 飞书智能问答助手

> 一个面向《模拟人生4》玩家社群的 AI 智能体，接入飞书机器人，实时解答玩家在 Mod 安装、CC 管理、游戏报错等方面的问题，并将每次问答自动归档至飞书多维表格，沉淀为可复用的社群知识资产。

---

## 一、项目背景与问题发现

小红书已成为《模拟人生4》玩家分享游戏内容的核心平台，每天有大量笔记涉及 Mod 安装教程、CC 排雷经验和游戏崩溃解决方案。然而，这些信息高度碎片化——同一个"游戏闪退"问题，可能分散在数十篇不同博主的笔记里，玩家每次遇到问题都要重复搜索，运营团队也难以将优质解答沉淀下来。

**本项目的核心思路：**  
与其让每个玩家反复搜索，不如搭建一个飞书群内的实时问答机器人，由 AI 直接给出解答，同时将问答数据写入多维表格，帮助运营团队识别高频问题、持续迭代知识库。

---

## 二、功能说明

### 核心功能

| 功能 | 说明 |
|------|------|
| 🤖 实时问答 | 玩家在飞书群 @ 机器人或私聊，即可获得 AI 解答 |
| 🃏 消息卡片 | 回复以飞书消息卡片形式呈现，结构清晰、可读性高 |
| 📊 自动归档 | 每次问答自动写入飞书多维表格，便于运营分析高频问题 |
| 🔍 专家提示词 | DeepSeek 以模拟人生4专家身份回答，覆盖 Mod/CC/崩溃/玩法等方向 |
| ❤️ 健康检查 | 提供 `/health` 接口，便于监控服务运行状态 |

### 典型使用场景

```
玩家在飞书群发送：@助手 我的CC衣服显示红蓝格子是什么问题？

机器人回复消息卡片：
┌─────────────────────────────────────┐
│ 🎮 模拟人生4 智能助手               │
├─────────────────────────────────────┤
│ ❓ 你的问题：                        │
│ 我的CC衣服显示红蓝格子是什么问题？   │
│ ─────────────────────────────────── │
│ 💡 解答：                            │
│ 这是缺少前置网格文件（Mesh）导致的。 │
│ 解决步骤：                           │
│ 1. 返回下载该CC的原始页面            │
│ 2. 找到作者标注的「Mesh」或「前置」  │
│    链接并下载                        │
│ 3. 将文件放入 Mods 文件夹后重启游戏  │
├─────────────────────────────────────┤
│ 由 DeepSeek AI 生成 · 14:32         │
└─────────────────────────────────────┘
```

---

## 三、系统架构

### 项目结构

```
sims4_project/
├── run.py                        # 启动入口
├── requirements.txt              # 依赖列表
├── .env.example                  # 环境变量模板
├── .gitignore
├── README.md
├── sims4_agent/
│   ├── __init__.py               # 包入口，暴露 Flask app
│   ├── config.py                 # 环境变量统一管理
│   ├── llm_handler.py            # DeepSeek API 调用
│   ├── feishu_handler.py         # 飞书 Token / 发消息 / 写多维表格
│   └── webhook_server.py         # Flask 路由，处理飞书事件
└── tests/
    ├── test_llm.py               # LLM 模块单元测试
    └── test_webhook.py           # Webhook 路由集成测试
```

### 数据流

```
用户在飞书发送消息
        │
        ▼
飞书服务器 POST /webhook
        │
        ▼
webhook_server.py
  ├─ 类型判断：URL验证 / 消息事件 / 其他
  ├─ 提取文本，去除 @ 提及标记
        │
        ▼
llm_handler.py
  └─ 携带专家 System Prompt 调用 DeepSeek API
        │
        ▼
feishu_handler.py
  ├─ reply_with_card()   → 发送消息卡片到飞书
  └─ log_to_bitable()    → 写入飞书多维表格
```

### 模块职责说明

| 模块 | 类型 | 职责 |
|------|------|------|
| `webhook_server.py` | 工具层（Flask） | 接收飞书事件、路由分发、主流程编排 |
| `llm_handler.py` | 模型层（DeepSeek） | 理解用户问题，生成专业解答 |
| `feishu_handler.py` | 工具层（飞书API） | 鉴权、发送卡片消息、写入多维表格 |
| `config.py` | 配置层 | 统一读取环境变量，避免硬编码 |

---

## 四、本地运行指南

### 1. 克隆项目

```bash
git clone https://github.com/你的用户名/sims4-feishu-agent.git
cd sims4-feishu-agent
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的凭证：

```env
FEISHU_APP_ID=cli_xxxxxxxxxxxxxxxx
FEISHU_APP_SECRET=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
FEISHU_BITABLE_APP_TOKEN=xxxxxxxxxxxxxxxxxxxxxxxx
FEISHU_BITABLE_TABLE_ID=tblxxxxxxxxxxxxxxxx
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

> 各项配置获取方式见下方「配置说明」章节。

### 4. 启动服务

```bash
python run.py
```

控制台输出如下则表示启动成功：

```
=======================================================
  🎮 模拟人生4 飞书智能助手 v2.0
  📡 服务地址 : http://localhost:5000
  🔗 Webhook  : http://localhost:5000/webhook
  ❤️  健康检查 : http://localhost:5000/health
=======================================================
```

### 5. 内网穿透（连接飞书必需）

飞书需要通过公网访问你的本地服务，使用 ngrok 完成穿透：

```bash
# 另开一个终端
ngrok http 5000
```

获得类似 `https://xxxx.ngrok.io` 的公网地址，将 `https://xxxx.ngrok.io/webhook` 填入飞书机器人的「事件请求地址」。

---

## 五、飞书机器人配置步骤

**第一步：创建应用**  
访问 [open.feishu.cn](https://open.feishu.cn) → 「开发者后台」→「创建企业自建应用」

**第二步：开启机器人能力**  
应用详情页 → 「添加应用能力」→ 勾选「机器人」

**第三步：申请权限**  
「权限管理」中申请以下权限：
- `im:message` 获取与发送消息
- `im:message.group_at_msg` 接收群组 @ 消息
- `bitable:app` 读写多维表格（可选）

**第四步：配置事件订阅**  
「事件订阅」→ 请求地址填入 ngrok 地址 → 添加事件 `im.message.receive_v1`

**第五步：发布应用**  
「版本管理与发布」→ 创建版本 → 申请发布（或直接在测试环境使用）

---

## 六、配置说明

| 环境变量 | 必填 | 获取方式 |
|----------|------|----------|
| `FEISHU_APP_ID` | ✅ | 飞书开放平台 → 应用详情 → 凭证与基础信息 |
| `FEISHU_APP_SECRET` | ✅ | 同上 |
| `DEEPSEEK_API_KEY` | ✅ | [platform.deepseek.com](https://platform.deepseek.com) → API Keys |
| `FEISHU_BITABLE_APP_TOKEN` | ⬜ 可选 | 多维表格 URL 中 `/base/` 后面的字符串 |
| `FEISHU_BITABLE_TABLE_ID` | ⬜ 可选 | 多维表格 URL 中 `table=` 后面的字符串 |

> 多维表格为可选项，不配置时问答功能正常工作，仅跳过归档步骤。
> 如需启用，请提前在多维表格中创建以下字段：`问题`（文本）、`AI回答`（文本）、`用户ID`（文本）、`时间`（日期）。

---

## 七、接口测试

### 健康检查

```bash
curl http://localhost:5000/health
# 返回：{"service": "sims4-feishu-agent", "status": "ok", "version": "2.0.0"}
```

### 模拟飞书 URL 验证

```bash
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{"type": "url_verification", "challenge": "test123"}'
# 返回：{"challenge": "test123"}
```

### 模拟用户发送消息

```bash
curl -X POST http://localhost:5000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "header": {"event_type": "im.message.receive_v1"},
    "event": {
      "sender": {"sender_id": {"open_id": "ou_test001"}},
      "message": {
        "message_type": "text",
        "chat_type": "p2p",
        "content": "{\"text\": \"游戏闪退怎么办\"}"
      }
    }
  }'
```

---

## 八、运行测试

```bash
python -m pytest tests/ -v
```

测试覆盖范围：

| 测试用例 | 说明 |
|----------|------|
| `test_returns_string_on_success` | LLM 正常返回并去除首尾空格 |
| `test_no_api_key_returns_hint` | 未配置 Key 时立即返回提示，不发起网络请求 |
| `test_timeout_returns_friendly_message` | 请求超时时返回友好提示 |
| `test_http_error_returns_friendly_message` | HTTP 错误时返回友好提示 |
| `test_health_returns_ok` | 健康检查接口返回正确格式 |
| `test_challenge_is_echoed` | URL 验证原样返回 challenge |
| `test_text_message_triggers_llm_and_reply` | 文字消息触发 LLM 调用和飞书回复 |
| `test_non_text_message_is_ignored` | 图片等非文字消息被忽略 |
| `test_other_event_type_is_ignored` | 非消息事件被忽略 |
| `test_at_mention_is_stripped` | 群聊 @ 标记在传给 LLM 前被清除 |

---

## 九、异常处理说明

| 异常情况 | 处理方式 |
|----------|----------|
| 未配置 `DEEPSEEK_API_KEY` | 立即返回配置提示，不发起请求 |
| DeepSeek API 超时（>15秒） | 返回"响应超时，请重试"提示 |
| DeepSeek 返回 HTTP 错误 | 返回包含状态码的错误提示 |
| 飞书 Token 获取失败 | 打印错误日志，跳过回复步骤，主服务不崩溃 |
| 多维表格写入失败 | 打印警告日志，不影响消息回复的主流程 |
| 收到非文本消息 | 返回 `ignored`，不处理 |
| 消息内容解析失败 | 返回 `parse_error`，记录日志 |

---

## 十、项目反思

**做得比较好的地方**

- 完整跑通了"接收消息 → AI 回答 → 发送卡片 → 归档记录"的端到端流程，每个环节都有真实的 API 调用，没有用假数据占位。
- 异常处理做到了分层隔离，多维表格写入失败不会影响消息回复，任何单点故障都不会导致整个服务崩溃。
- 测试用例使用 mock 模拟外部依赖，可以在没有任何 API Key 的情况下本地完整运行。

**还可以改进的地方**

- `get_tenant_access_token()` 每次请求都重新获取，生产环境应加本地缓存（Token 有效期约 2 小时）。
- DeepSeek 的调用是同步阻塞的，并发量大时会出现排队。可以考虑用 `threading` 或异步框架改造。
- 目前知识完全依赖 DeepSeek 的预训练知识，未来可以接入真实的小红书笔记内容，通过 RAG（检索增强生成）提升回答的准确性和时效性。
- 多维表格目前只做了写入，可以增加读取功能，让机器人能回答"最近大家都在问什么问题"这类统计类问题。

---

## 十一、技术栈

| 技术 | 用途 |
|------|------|
| Python 3.12 | 主开发语言 |
| Flask 3.0 | Webhook HTTP 服务 |
| DeepSeek API | 大模型问答能力 |
| 飞书开放平台 API | 机器人消息收发 |
| 飞书多维表格 API | 问答数据归档 |
| pytest | 单元测试与集成测试 |
| python-dotenv | 环境变量管理 |
| ngrok | 本地开发内网穿透 |
