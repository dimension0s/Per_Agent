import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# 加载 .env 文件中的 API Key（稍后创建）
load_dotenv()

# 初始化客户端（以 DeepSeek 为例，你也可以换成其他兼容接口）
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY", "你的API密钥"),
    base_url="https://api.deepseek.com"
)


# 定义一个简单的工具
def get_current_weather(city: str) -> str:
    """模拟天气查询"""
    weather_db = {"北京": "晴天 25°C", "上海": "多云 28°C"}
    return weather_db.get(city, f"未找到{city}的天气数据")


# 工具描述（告诉模型该怎么调用）
tools_schema = [{
    "type": "function",
    "function": {
        "name": "get_current_weather",
        "description": "获取指定城市的当前天气",
        "parameters": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "description": "城市名称，如'北京'"}
            },
            "required": ["city"]
        }
    }
}]


def agent_loop(user_input: str):
    messages = [
        {"role": "system", "content": "你是一个能查询天气的智能助手"},
        {"role": "user", "content": user_input}
    ]

    # 第一次调用：模型决定是否调用工具
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        tools=tools_schema,
        tool_choice="auto"
    )

    assistant_msg = response.choices[0].message
    messages.append(assistant_msg)

    # 如果模型要求调用工具
    if assistant_msg.tool_calls:
        for tool_call in assistant_msg.tool_calls:
            tool_name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)
            print(f"调用工具: {tool_name}({args})")

            # 执行工具
            result = get_current_weather(**args)
            print(f"工具返回: {result}")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })

        # 第二次调用：根据工具结果生成最终回答
        final_response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages
        )
        return final_response.choices[0].message.content

    return assistant_msg.content


if __name__ == "__main__":
    print("Agent启动！")
    response = agent_loop("北京今天天气怎么样？")
    print(f"助手: {response}")