import requests

deepseek_api_key = "sk-8d36efbc6cc14211a3ac15e5289b66a5"

def ask_deepseek(prompt):
    # API端点
    url = "https://api.deepseek.com/v1/chat/completions"
    model="deepseek-chat"
    # 请求头
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {deepseek_api_key}"
    }
    # 请求体
    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7,
        "max_tokens": 2000
    }
    try:
        # 发送请求
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()  # 检查请求是否成功
        # 解析响应
        result = response.json()
        answer = result['choices'][0]['message']['content']
        return answer
    
    except requests.exceptions.RequestException as e:
        return f"请求错误: {e}"
    except KeyError as e:
        return f"解析响应时出错: {e}"
