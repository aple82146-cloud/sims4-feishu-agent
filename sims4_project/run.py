from sims4_agent import app

if __name__ == "__main__":
    print("=" * 55)
    print("  🎮 模拟人生4 飞书智能助手 v2.0")
    print("  📡 服务地址 : http://localhost:5000")
    print("  🔗 Webhook  : http://localhost:5000/webhook")
    print("  ❤️  健康检查 : http://localhost:5000/health")
    print("=" * 55)
    app.run(port=5000, debug=True)
