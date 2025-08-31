import re

def build_prompt(paragraph: str, company: str, indicator: str) -> str:
    return f"""
        你是财务分析助手。请从以下段落中提取与公司“{company}”相关的2024年经营指标的值、指标单位、去年同期值、前年同期值、年同比、年同比差值等信息。
        要求：
        1.对于未找到的值，留空即可。
        2.仅返回一个 JSON 数组，每个指标单独用一个 JSON 对象表示作为其中元素，最外层用方括号包裹。
        3.不要使用```json ... ```标记代码块。
        4.返回结果中 JSON 键的名称必须按照如下格式所示，不得随意修改
        
        返回结果示例：
        [{{
            "指标内容": "指标1",
            "值": "...",
            "指标单位": "...",
            "去年同期值": "...",
            "前年同期值": "...",
            "年同比": "...",
            "年同比差值": "...",
            "溯源位置": {{"页码": 0, "段落": 0}}
        }},
        {{
            "指标内容": "指标2",
            "值": "...",
            "指标单位": "...",
            "去年同期值": "...",
            "前年同期值": "...",
            "年同比": "...",
            "年同比差值": "...",
            "溯源位置": {{"页码": 1, "段落": 1}}
        }}]
        
        需要提取的指标：
        {indicator}

        段落：（其中每页都用“{{页码}}------------------------------------------------”标注出来了。）
        {paragraph}

    """

def get_page_content(text,page):
    pattern = r'^\{%d\}%s(.*?)(?=^\{\d+\}%s|\Z)' % (page, '-'*48, '-'*48)
    match = re.search(pattern, text, re.MULTILINE | re.DOTALL)
    if match:
        return match.group(0)
    else:
        return None

def general_asker(code, comp_name, pages, indicator, ask_func):
    # 基础的提问函数
    file = open("mds/"+code+".md", 'r', encoding='utf-8')
    file_text = file.read()
    paragraph = '\n'.join([get_page_content(file_text, int(page)) for page in pages.split(",")])
    file.close()

    question = build_prompt(paragraph, comp_name, indicator)
    answer = ask_func(question)
    # print(answer)
    return answer
