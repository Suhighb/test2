import pandas as pd
import os
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

# 创建一个Session对象， 使用Session对象来保持连接，减少每次请求时建立和断开连接的开销。
session = requests.Session()

url = 'http://www.cninfo.com.cn/new/hisAnnouncement/query'

# 自动生成的文件头信息
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
    # 其他必要的headers...
}

# 生成请求数据的函数
def generate_request_data(stockid):
    stockid = str(stockid)
    if len(stockid) < 6:
        stockid = '0'*(6-len(stockid)) + stockid
    return {
        "pageNum": "1",
        "pageSize": "30",
        "column": "szse",
        "tabName": "fulltext",
        "plate": "",
        "stock": "",
        "searchkey": stockid,
        "secid": "",
        "category": "category_ndbg_szsh",
        "trade": "",
        "seDate": "2025-01-01~2025-06-30",
        "sortName": "",
        "sortType": "",
        "isHLtitle": "true"
    }

# 定义下载文件的函数
def download_file(file_url, file_name, headers):
    response = session.get(file_url, headers=headers)
    response.raise_for_status()  # 确保请求成功
    os.makedirs("./reports", exist_ok=True)
    file_path = os.path.join("./reports", file_name)  # 使用os.path.join来拼接文件路径，这样可以确保跨平台兼容性。
    # 使用with语句确保文件正确关闭。
    with open(file_path, 'wb') as file:
        file.write(response.content)
    return file_path

# 读取输入
def download_by_excel():
    df1 = pd.read_excel('input.xlsx',sheet_name='公司列表')
    with ThreadPoolExecutor(max_workers=5) as executor:  # 使用线程池执行多线程下载
        futures = []
        for i in range(len(df1)):
            data = generate_request_data(df1.loc[i,'交易代码'])
            response = session.post(url, headers=headers, data=data)
            response.raise_for_status()  # 确保请求成功，抛出异常。
            for item in response.json()['announcements']:
                file_url = 'https://static.cninfo.com.cn/' + item['adjunctUrl']
                tileSecName = item['tileSecName'].replace('<em>' ,'').replace('</em>' ,'')
                if tileSecName != df1.loc[i,'公司名称']:
                    continue
                shortTitle = item['shortTitle'].replace('<em>' ,'').replace('</em>' ,'')
                # 偷懒，仅选取报告摘要
                if "摘要" in shortTitle or "H股" in shortTitle:
                    continue
                # 生成报告名，这里偷懒用交易代码
                report_name = str(df1.loc[i,'交易代码'])
                # report_name = str(tileSecName) + '：' + str(shortTitle)
                file_name = f"{report_name}.pdf"
                future = executor.submit(download_file, file_url, file_name, headers)
                futures.append(future)

        # 等待所有任务完成并打印结果
        for future in as_completed(futures):
            try:
                print(future.result())
            except Exception as exc:
                print(f"Generated an exception: {exc}")
