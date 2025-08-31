import fitz
import re

# 指标内容预处理
# TODO
def get_synonyms(inds):
    if '(' in inds or ')' in inds:
        inds = re.sub(r'[\(\[].*?[\)\]]', '', inds)
    return inds

# 页面内容预处理
# TODO
def page_preprocessing(page_text):
    page_text = re.sub(r'\s+', '', page_text)
    page_text = page_text.replace('（', '(').replace('）', ')')
    page_text = page_text.replace('╱', '/').replace('－','-')
    page_text = re.sub(r'[\(\[].*?[\)\]]', '', page_text)
    return page_text

# 工具函数，细化到特定范围特定指标
def get_location_in_range(doc, sheet, range1, range2, not_strict=False):
    # range1：页面范围
    # range2：需要填充的指标范围
    for i in range1:    
        page_text = doc[i].get_text()
        # 预处理
        page_text = page_preprocessing(page_text)
        # 搜索
        for j in range2:
            # 保留原始指标
            raw_inds = sheet.df.loc[j, '指标内容'].split(":")
            # 先进行指标预处理
            synonym_inds = get_synonyms(sheet.df.loc[j, '指标内容']).split(":")
            have_all_inds = all(ind in page_text for ind in synonym_inds)
            if not_strict and len(synonym_inds) >= 3:
                have_all_inds = all(ind in page_text for ind in synonym_inds[1:])
            if have_all_inds:
                if sheet.df.loc[j, '页码'] != "":
                    sheet.df.loc[j, '页码'] += ","
                sheet.df.loc[j, '页码']+=str(i)

# 对指标在文本中的位置进行定位
# TODO: 需要对关键词去除多余词汇（如“预期值”）后再搜索
def text_locate(fname, sheet):
    doc = fitz.open(fname)
    # 优先处理一部分页面
    if sheet.priority_range:
        get_location_in_range(doc, sheet, range(sheet.priority_range[0],sheet.priority_range[1]), range(1,len(sheet.df)+1))
    # 在这部分页面中没找到的，降低要求再过一遍
    if sheet.priority_range and (sheet.df['页码'] == "").any():
        sliced_index = sheet.df[sheet.df['页码'] == ""].index
        get_location_in_range(doc, sheet, range(sheet.priority_range[0],sheet.priority_range[1]), sliced_index, True)
    # 仍未找到，就在全文档的范围中查找
    if (sheet.df['页码'] == "").any():
        sliced_index = sheet.df[sheet.df['页码'] == ""].index
        get_location_in_range(doc, sheet, range(len(doc)), sliced_index)
    doc.close()