import os
from dotenv import load_dotenv
from openai import OpenAI

# 加载 .env 中的密钥
load_dotenv()

# 1. 测试密钥是否存在
api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    print("未找到 DEEPSEEK_API_KEY，请检查 .env 文件")
    exit(1)
print("密钥加载成功")

# 2. 测试 API 连接
client = OpenAI(
    api_key=api_key,
    base_url="https://api.deepseek.com"
)

try:
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": "请回复'连接成功'"}],
        max_tokens=10
    )
    print(f"API 连接测试成功：{response.choices[0].message.content}")
except Exception as e:
    print(f"API 连接失败：{e}")