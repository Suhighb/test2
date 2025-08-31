import fitz
import re

NUMS = ["0","1","2","3","4","5","6","7","8","9",
        "零","一","二","三","四","五","六","七","八","九","十"]

# 对双栏特殊处理
def two_columns_index(page):
    split_point = page.rect.width/ 2
    # 提取页面中的所有文字
    text_instances = page.get_text("words")  # 返回格式: (x0, y0, x1, y1, word, block_no, line_no, word_no)
    left_text = []
    right_text = []
    # 按行组织文字
    lines = {}
    for inst in text_instances:
        x0, y0, x1, y1, word = inst[:5]
        line_key = (int(y0 * 1000), inst[5], inst[6])  # 使用y坐标*1000取整作为行标识，加上块号和行号
        if line_key not in lines:
            lines[line_key] = []
        lines[line_key].append((x0, word))

    # 按行排序并分配到左右两侧
    for line_key, words in sorted(lines.items(), key=lambda x: x[0][0]):  # 按y坐标排序
        # 对同一行的文字按x坐标排序
        sorted_words = sorted(words, key=lambda x: x[0])
        left_line = " ".join(word for x0, word in sorted_words if x0 < split_point)
        right_line = " ".join(word for x0, word in sorted_words if x0 >= split_point)
        # 去除不合要求的行
        if left_line != '' and any(num in left_line for num in NUMS) and not bool(re.search(r'[a-zA-Z]', left_line)):
            left_text.append(left_line)
        if right_line != '' and any(num in right_line for num in NUMS) and not bool(re.search(r'[a-zA-Z]', right_line)):
            right_text.append(right_line)

    # 最终的拼接处理
    if any(num in left_text[0] for num in NUMS):
        for i in range(0,len(left_text),2):
            left_text[i], left_text[i+1] = left_text[i+1], left_text[i]
    if any(num in right_text[0] for num in NUMS):
        for i in range(0,len(right_text),2):
            right_text[i], right_text[i+1] = right_text[i+1], right_text[i]
    left_result = ""
    right_result = ""
    for i in range(0,len(left_text),2):
        left_result += left_text[i] + left_text[i+1] + "\n"
    for i in range(0,len(right_text),2):
        right_result += right_text[i] + right_text[i+1] + "\n"
    
    return left_result + right_result

# 目录解析函数，获取核心部分：管理层讨论与分析
# TODO: 除了“管理层讨论与分析”，还有别的有价值的吗
def get_indexes(fname):
    doc = fitz.open(fname)
    index_page = 0
    for i in range(len(doc)):
        page_text = doc[i].get_text("text", sort=True).replace('.', '')
        if "目录" in page_text and "管理层讨论与分析" in page_text and "公司治理" in page_text and "财务报告" in page_text:
            index_page = i
            break
    for i in range(2):
        match1 = re.search(r"管理层讨论与分析[\s\/\\]*(\d+)\s*\n", page_text)
        match2 = re.search(r"公司治理[\s\/\\]*(\d+)\s*\n", page_text)
        if match1 and match2:
            doc.close()
            return int(match1.group(1)) + index_page - 1, int(match2.group(1)) + index_page - 1
        elif i==0:
            page_text = two_columns_index(doc[index_page])
    doc.close()
    return None