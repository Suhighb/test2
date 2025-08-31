import dashscope
from dashscope import Generation

# 设置您的API密钥
dashscope.api_key = "sk-80c8189c7a284757a9913a84758d6a55"

def ask_qwen(prompt):
    try:
        # 调用Qwen-3模型
        response = Generation.call(
            model='qwen-plus',  
            prompt=prompt
        )
        # 检查响应状态
        if response.status_code == 200:
            # 提取并返回模型的回答
            return response.output['text']
        else:
            return f"请求失败: {response.message}"
    except Exception as e:
        return f"发生错误: {str(e)}"
