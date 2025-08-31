import os
import sys
import json
import pandas as pd
import multiprocessing
import concurrent.futures

from text_locater import text_analysis
from text_locater import group_analysis
from text_locater import index_analysis
from pdf_reader import downloader
from pdf_reader import extractor
from llm_caller import llm
from llm_caller import dummy
from llm_caller import deepseek
from llm_caller import qwen

DF_HEADER = ['公司名称','股票代码','指标内容', '值', '去年同期值', '前年同期值', '年同比', '年同比差值', '指标单位', '组别', '页码', '段落']

class AnswerSheet:
    def __init__(self, df, comp_name):
        # 初始化公司名和代码
        self.comp_name = comp_name
        self.code = str(set(df[df['所属上市公司名称'] == comp_name]['股票代码']).pop())
        # 需提取: '值', '去年同期值', '前年同期值', '年同比', '年同比差值', '指标单位'
        # 支持溯源：'页码', '段落'
        indicator_df = df[df['所属上市公司名称'] == comp_name]['指标内容']
        result_df = pd.DataFrame(columns=DF_HEADER)
        for i,indicator in zip(range(1,len(indicator_df)+1),indicator_df):
            result_df.loc[i] =  [self.comp_name,self.code,indicator, '', '', '', '', '', '', '', '', '']
        self.df = result_df
        # 需要处理的页面范围
        self.priority_range = None
        self.final_page_range = None
    
    def get_page_range(self, fname):
        # 确定优先范围
        sheet.priority_range = index_analysis.get_indexes(fname)
        # 定位指标所在页码
        text_analysis.text_locate(fname, sheet)
        # 分组并共享页码
        group_analysis.inds_grouping(sheet)
        group_analysis.get_group_pages(sheet)  # 调试时可去除
        # 最终整合
        page_set = set()
        for i in range(1,len(self.df)+1):
            page_list = self.df.loc[i, '页码'].split(',')
            page_set.update(page_list)
        page_set.discard('')
        sorted_page_list = sorted([int(x) for x in list(page_set)])
        self.final_page_range = ','.join([str(x) for x in sorted_page_list])

    def extract_page_as_markdown(self, forced=False):
        # 检查文件是否存在，也可强制提取
        target_path = os.path.join(os.getcwd(), "mds/"+self.code+".md")
        if not (os.path.exists(target_path) and os.path.isfile(target_path)) or forced:  
            extractor.extract_pages(self.final_page_range, self.code)

def request_by_indexes(sheet, df, indexes,pages,llm_func):
    group_inds = "\n".join(df.loc[indexes, "指标内容"])
    json_result = llm.general_asker(sheet.code, sheet.comp_name, pages, group_inds, llm_func)
    # 读取返回的json
    try:
        answer_list = json.loads(json_result)
    except:
        raise RuntimeError("请求失败")
    if isinstance(answer_list, dict):
        answer_list = [answer_list]
    for answer in answer_list:
        answer_index = df[df["指标内容"] == answer["指标内容"]].index[0]
        for column_name in ["值","指标单位","去年同期值","前年同期值","年同比","年同比差值"]:
            df.at[answer_index, column_name] = answer[column_name]
        df.at[answer_index, "页码"] = answer["溯源位置"]["页码"]
        df.at[answer_index, "段落"] = answer["溯源位置"]["段落"]

def get_answers_by_batch(sheet, df, batch_size, llm_name, llm_func):
    # 分批次提取
    group_count = df.loc[len(df), '组别']+1
    for i in range(group_count):
        group_indexes = df[df['组别'] == i].index
        group_pages = df.loc[group_indexes[0], '页码']
        if group_pages == "":
            continue
        for batch in [group_indexes[i:i+batch_size] for i in range(0, len(group_indexes), batch_size)]:
            request_by_indexes(sheet, df, batch, group_pages, llm_func)
    # 输出到xlsx文件
    csv_path = "./results/"+llm_name+".csv"
    df.to_csv(csv_path, mode='a', header=False, index=False, encoding='utf-8-sig')
    return csv_path

if __name__ == '__main__':
    multiprocessing.freeze_support()
    # 读取输入
    if not os.path.isfile('input.xlsx'):
        print("请将输入命名为input.xlsx并放在代码所在目录下！")
        sys.exit(1)

    # 下载年报
    folder_path = os.path.join(os.getcwd(), "reports")
    if not (os.path.exists(folder_path) and os.path.isdir(folder_path)):
        print("正在下载年报...")
        os.makedirs("./reports", exist_ok=True)
        downloader.download_by_excel()
    
    # 初始化文件夹
    os.makedirs("./mds", exist_ok=True)
    os.makedirs("./results", exist_ok=True)

    # 开始分析年报
    print("依次分析年报中...")
    df2 = pd.read_excel('input.xlsx',sheet_name='经营指标')

    models = {
        "dummy": dummy.ask_dummy, 
        "deepseek": deepseek.ask_deepseek, 
        "qwen": qwen.ask_qwen
    }

    # 初始化Excel输出结果
    empty_df = pd.DataFrame(columns=DF_HEADER)
    for llm_name, llm_func in models.items():        
        csv_path = "./results/"+llm_name+".csv"
        empty_df.to_csv(csv_path, index=False, encoding='utf-8-sig')

    # 开始提取
    batch_size = 16
    for comp_name in list(dict.fromkeys(list(df2['所属上市公司名称']))):
        if comp_name not in ["南方航空"]:
            continue
        sheet = AnswerSheet(df2, comp_name)
        
        print("正在处理：", comp_name)
        # 指标页面定位，确定页面范围
        sheet.get_page_range("./reports/" + sheet.code + ".pdf")
        # PDF转换为markdown
        sheet.extract_page_as_markdown(False)
        # 多线程进行大模型询问
        csv_paths = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=len(models)) as executor:
            # 为每个模型提交任务
            future_to_model = {}
            for model_name, model_func in models.items():
                future = executor.submit(get_answers_by_batch, sheet, sheet.df.copy(), batch_size, model_name, dummy.ask_dummy)
                future_to_model[future] = model_name
            for future in concurrent.futures.as_completed(future_to_model):
                result = future.result()
                csv_paths.append(result)
        # 聚合得出结果
        # TODO
