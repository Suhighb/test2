import re

def ask_dummy(prompt):
    pattern = r'需要提取的指标：(.*?)段落：'
    match = re.search(pattern, prompt, re.DOTALL)
    indicators = match.group(1).strip()

    inds = indicators.split("\n")
    result = "["
    for i, ind in enumerate(inds):
        json_object = f"""{{
                "指标内容": "{ind}",
                "值": "0",
                "指标单位": "none",
                "去年同期值": "0",
                "前年同期值": "0",
                "年同比": "0",
                "年同比差值": "0",
                "溯源位置": {{"页码": 0, "段落": 0}}
            }}"""
        result += json_object
        if i < len(inds) - 1:
            result += ","
    result+="]"
    return result